from contextlib import redirect_stderr
from io import StringIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lzw import LZWCompressor, LZWMode


class LZWTests(unittest.TestCase):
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
