from pathlib import Path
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
