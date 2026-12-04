from pathlib import Path
import math
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class CLITests(unittest.TestCase):
    def run_cli(self, directory, *arguments):
        main = Path(__file__).with_name("main.py").resolve()
        return subprocess.run(
            [sys.executable, str(main), *arguments], cwd=directory, capture_output=True, text=True
        )

    def test_missing_input_is_an_error(self):
        with TemporaryDirectory() as directory:
            result = self.run_cli(directory, "--mode", "compress", "missing.txt", "archive.lzw")

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing.txt", result.stderr)
            self.assertFalse((Path(directory) / "archive.lzw").exists())

    def test_explicit_zero_bits_is_rejected(self):
        with TemporaryDirectory() as directory:
            (Path(directory) / "input.txt").write_bytes(b"ABC")
            for mode in ("compress", "decompress"):
                with self.subTest(mode=mode):
                    result = self.run_cli(directory, "--mode", mode, "--maxbits", "0", "input.txt", "output")
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("--maxbits", result.stderr)
                    self.assertFalse((Path(directory) / "output").exists())

    def test_stats_path_cannot_also_be_an_input_or_output(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "input.txt").write_bytes(b"ABC")
            for mode in ("compress", "decompress"):
                with self.subTest(mode=mode):
                    result = self.run_cli(directory, "--mode", mode, "--stats", "input.txt", "stats.txt")
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse((root / "stats.txt").exists())

            stats = root / "stats.txt"
            stats.write_bytes(b"existing statistics")
            (root / "alias").hardlink_to(stats)
            result = self.run_cli(directory, "--mode", "compress", "--stats", "alias", "archive.lzw")
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(stats.read_bytes(), b"existing statistics")
            self.assertFalse((root / "archive.lzw").exists())

    def test_empty_input_records_an_undefined_ratio(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "empty").touch()
            result = self.run_cli(directory, "--mode", "compress", "--stats", "empty", "archive.lzw")
            self.assertEqual(result.returncode, 0, result.stderr)

            fields = (root / "stats.txt").read_text().split()
            self.assertEqual(len(fields), 9)
            self.assertEqual(int(fields[6]), 0)
            self.assertEqual(int(fields[7]), (root / "archive.lzw").stat().st_size)
            self.assertTrue(math.isnan(float(fields[8])))
