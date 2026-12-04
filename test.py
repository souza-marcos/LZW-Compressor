from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lzw import LZWCompressor, LZWMode


class LZWTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
