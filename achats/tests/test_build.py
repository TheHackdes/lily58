import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class BuildTest(unittest.TestCase):
    def test_index_is_self_contained(self):
        subprocess.run([sys.executable, str(ROOT / "build.py")], check=True)
        html = (ROOT / "index.html").read_text()
        self.assertNotIn("__DATA__", html)
        self.assertNotIn("__CALC__", html)
        self.assertIn("C41430893", html)
        self.assertIn("function compute", html)
        self.assertNotIn("<script src=", html)


if __name__ == "__main__":
    unittest.main()
