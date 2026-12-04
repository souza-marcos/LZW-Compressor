from contextlib import redirect_stderr
from io import StringIO
import os
import stat
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest

from lzw import LZWCompressor, LZWMode


class LZWTests(unittest.TestCase):
    def test_output_symlink_and_existing_access_mode_are_preserved(self):
        with TemporaryDirectory() as directory, redirect_stderr(StringIO()):
            original = Path(directory) / "original"
            archive = Path(directory) / "archive"
            restored = Path(directory) / "restored"
            symlink = Path(directory) / "link"
            original.write_bytes(b"ABC")
            archive.touch()
            archive.chmod(0o640)
            symlink.symlink_to(archive)

            codec = LZWCompressor()
            codec.compress(original, symlink)
            codec.decompress(archive, restored)
            self.assertTrue(symlink.is_symlink())
            self.assertEqual(stat.S_IMODE(archive.stat().st_mode), 0o640)
            self.assertEqual(restored.read_bytes(), b"ABC")
            self.assertEqual(stat.S_IMODE(restored.stat().st_mode), stat.S_IMODE(original.stat().st_mode))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires FIFOs")
    def test_output_refuses_to_replace_a_special_file(self):
        with TemporaryDirectory() as directory:
            original = Path(directory) / "original"
            pipe = Path(directory) / "pipe"
            original.write_bytes(b"ABC")
            os.mkfifo(pipe)

            with self.assertRaisesRegex(ValueError, "arquivo regular"):
                LZWCompressor().compress(original, pipe)
            self.assertTrue(stat.S_ISFIFO(pipe.stat().st_mode))

    def test_progress_reaches_100_percent_for_a_single_byte(self):
        with TemporaryDirectory() as directory:
            original = Path(directory) / "original"
            archive = Path(directory) / "archive"
            restored = Path(directory) / "restored"
            original.write_bytes(b"A")
            codec = LZWCompressor()

            messages = StringIO()
            with redirect_stderr(messages):
                codec.compress(original, archive)
                codec.decompress(archive, restored)
            self.assertIn("Compressing... 100%", messages.getvalue().splitlines())
            self.assertIn("Decompressing... 100%", messages.getvalue().splitlines())

    def test_dictionary_stats_capture_the_peak_before_a_reset(self):
        with TemporaryDirectory() as directory, redirect_stderr(StringIO()):
            original = Path(directory) / "original"
            archive = Path(directory) / "archive"
            codec = LZWCompressor(limSizeCode=9)
            original.write_bytes(bytes(range(256)))
            codec.compress(original, archive)

            self.assertEqual(codec.dictionary.manyWords, 256)
            self.assertGreater(codec.memoryDict, codec.dictionary.memorySize())

    def test_reusing_a_codec_does_not_count_words_from_earlier_operations(self):
        with TemporaryDirectory() as directory, redirect_stderr(StringIO()):
            original = Path(directory) / "original"
            archive = Path(directory) / "archive"
            restored = Path(directory) / "restored"
            codec = LZWCompressor(limSizeCode=9)

            for data, expectedWords in ((bytes(range(256)), 767), (b"", 256), (b"A", 256)):
                with self.subTest(length=len(data)):
                    original.write_bytes(data)
                    codec.compress(original, archive)
                    self.assertEqual(codec.wordsAdded, expectedWords)
                    codec.decompress(archive, restored)
                    self.assertEqual(codec.wordsAdded, expectedWords)

    def test_same_file_is_rejected_without_truncating_it(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            alias = Path(directory) / "alias"
            source.write_bytes(b"ABC")
            os.link(source, alias)

            codec = LZWCompressor()
            for operation in (codec.compress, codec.decompress):
                for destination in (source, alias):
                    with self.subTest(operation=operation.__name__, destination=destination):
                        with self.assertRaises(ValueError):
                            operation(source, destination)
                        self.assertEqual(source.read_bytes(), b"ABC")

    def test_failed_decompression_keeps_destination(self):
        with TemporaryDirectory() as directory, redirect_stderr(StringIO()):
            archive = Path(directory) / "invalid"
            destination = Path(directory) / "existing"
            archive.write_bytes(b"\xff\x00")
            destination.write_bytes(b"existing data")

            with self.assertRaisesRegex(Exception, "Invalid code"):
                LZWCompressor().decompress(archive, destination)
            self.assertEqual(destination.read_bytes(), b"existing data")
            self.assertEqual(set(Path(directory).iterdir()), {archive, destination})

    def test_round_trip(self):
        with TemporaryDirectory() as directory, redirect_stderr(StringIO()):
            original = Path(directory) / "original"
            compressed = Path(directory) / "compressed"
            restored = Path(directory) / "restored"
            original.write_bytes(b"A")
            codec = LZWCompressor(LZWMode.VARIABLE, 14)
            codec.compress(original, compressed)
            codec.decompress(compressed, restored)
            self.assertEqual(restored.read_bytes(), original.read_bytes())

    def test_round_trips_preserve_exact_length_and_trailing_zeroes(self):
        with TemporaryDirectory() as directory, redirect_stderr(StringIO()):
            original = Path(directory) / "original"
            compressed = Path(directory) / "compressed"
            restored = Path(directory) / "restored"
            cases = (b"", b"AB", b"AB\x00", b"ABC", b"ABC\x00", bytes(range(256)), Random(0).randbytes(5000))
            for mode in LZWMode:
                for bits in (9, 12, 16):
                    codec = LZWCompressor(mode, bits)
                    for data in cases:
                        with self.subTest(mode=mode, bits=bits, length=len(data)):
                            original.write_bytes(data)
                            codec.compress(original, compressed)
                            codec.decompress(compressed, restored)
                            self.assertEqual(restored.read_bytes(), data)

    def test_truncated_or_damaged_archive_is_rejected(self):
        with TemporaryDirectory() as directory, redirect_stderr(StringIO()):
            original = Path(directory) / "original"
            archive = Path(directory) / "archive"
            restored = Path(directory) / "restored"
            original.write_bytes(b"ABC")
            codec = LZWCompressor(limSizeCode=16)
            codec.compress(original, archive)
            encoded = archive.read_bytes()
            restored.write_bytes(b"existing data")

            for damaged in (encoded[:10], encoded[:-1], encoded[:-2], encoded[:-1] + b"D"):
                with self.subTest(size=len(damaged)):
                    archive.write_bytes(damaged)
                    with self.assertRaises(ValueError):
                        codec.decompress(archive, restored)
                    self.assertEqual(restored.read_bytes(), b"existing data")

    def test_decoder_rejects_codes_beyond_the_next_dictionary_entry(self):
        with TemporaryDirectory() as directory, redirect_stderr(StringIO()):
            archive = Path(directory) / "archive"
            restored = Path(directory) / "restored"
            codec = LZWCompressor(limSizeCode=16)

            archive.write_bytes(b"\x00A" + (256).to_bytes(2, "big"))
            codec.decompress(archive, restored)
            self.assertEqual(restored.read_bytes(), b"AAA")

            archive.write_bytes(b"\x00A" + (257).to_bytes(2, "big"))
            with self.assertRaisesRegex(ValueError, "Invalid code: 257"):
                codec.decompress(archive, restored)


if __name__ == "__main__":
    unittest.main()
