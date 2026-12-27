import re
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

PIN_DIAGONAL = 0.64 * 2 ** 0.5  # broche carrée de 0,64 mm
JLC_MINUS = 0.08  # tolérance basse d'un trou métallisé


def drill_file():
    with zipfile.ZipFile(ROOT / "gerbers" / "Lily58_Pro.zip") as archive:
        return archive.read("Lily58_Pro.drl").decode()


class DrillTest(unittest.TestCase):
    def test_only_header_holes_are_widened(self):
        from make_gerbers import widen_header_holes
        self.assertEqual(widen_header_holes("T1C0.300\nT4C0.813\nT5C1.000\n"),
                         "T1C0.300\nT4C1.000\nT5C1.000\n")

    def test_square_pins_fit_in_exported_board(self):
        text = drill_file()
        size = float(re.search(r"^T4C([\d.]+)$", text, re.M).group(1))
        self.assertGreater(size - JLC_MINUS, PIN_DIAGONAL)
        holes = re.search(r"^T4\n((?:X.*\n)+)", text, re.M).group(1).splitlines()
        self.assertEqual(len(holes), 58)  # 48 carte, 4 OLED, 6 divers


if __name__ == "__main__":
    unittest.main()
