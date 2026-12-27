import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def footprints(name):
    pcb = (ROOT / "hardware" / "Lily58_Pro.kicad_pcb").read_text()
    return len(re.findall(r'\(module\s+"?Lily58-footprint:%s"?\s' % re.escape(name), pcb))


class BomTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "bom.json").read_text())
        self.items = {i["id"]: i for i in self.data["items"]}

    def test_quantities_match_two_halves_of_pcb(self):
        expected = {
            "diode": "Diode_SOD123",
            "socket": "CherryMX_KailhLowProfile_Hotswap_edge",
            "switch-tactile": "CherryMX_KailhLowProfile_Hotswap_edge",
            "switch": "CherryMX_KailhLowProfile_Hotswap_edge",
            "jack": "MJ-4PP-9",
            "reset": "TACT_SWITCH_TVBP06",
            "oled": "OLED_4Pin",
        }
        for item_id, footprint in expected.items():
            item = self.items[item_id]
            self.assertEqual(item["need"], 2 * footprints(footprint), item_id)
            self.assertGreaterEqual(item["qty"], item["need"], item_id)

    def test_controller_pins(self):
        # 2 rangées de 12 par carte, 2 cartes
        strips = 2 * 2 * footprints("ProMicro_rev2")
        self.assertEqual(strips, 4)
        for item_id, scenario in (("pins", "lcsc"), ("pins-ue", "ue")):
            item = self.items[item_id]
            self.assertEqual(item["need"], strips, item_id)
            self.assertGreaterEqual(item["qty"], strips, item_id)
            self.assertEqual(item["scenarios"], [scenario])

    def test_free_pins_follow_the_controller(self):
        self.assertEqual(self.items["pins-ue"]["price"], 0)
        self.assertEqual(self.items["pins-ue"]["role"], self.items["mcu-ue"]["role"])

    def test_low_profile_sockets(self):
        strips = 2 * 2 * footprints("ProMicro_rev2")
        self.assertEqual(self.items["sockets"]["need"], strips)
        self.assertGreaterEqual(self.items["sockets"]["qty"], strips)
        # sachets de 24 broches Mill-Max, une broche par trou
        self.assertEqual(self.items["millmax"]["qty"] * 24, strips * 12)
        self.assertNotIn("legs", self.items)
        for item_id in ("sockets", "millmax", "sockets-ue"):
            self.assertEqual(self.items[item_id]["mount"], "demontable")
            self.assertEqual(self.items[item_id]["role"], "sockets")
        for item_id in ("pins", "pins-ue"):
            self.assertEqual(self.items[item_id]["mount"], "soudee")

    def test_lcsc_pair_only_without_oled(self):
        # paire LCSC : dessus de la carte à 7,6 mm, écran à 7,5 mm, donc incompatible avec l'écran
        strips = 2 * 2 * footprints("ProMicro_rev2")
        for item_id in ("pair-female", "pair-male"):
            item = self.items[item_id]
            self.assertGreaterEqual(item["qty"] * (40 // 12), strips)
            self.assertEqual((item["without"], item["mount"], item["role"]), ("oled", "demontable", "sockets"))
            self.assertEqual(item["vendor"], "lcsc")
        for item_id in ("sockets", "millmax"):
            self.assertEqual(self.items[item_id]["option"], "oled")

    def test_oled_sits_above_the_controller(self):
        self.assertEqual(self.items["oledsocket"]["need"], 2 * footprints("OLED_4Pin"))
        self.assertEqual(self.items["oledsocket"]["option"], "oled")

    def test_no_tall_socket(self):
        text = json.dumps(self.data)
        for code in ("C46595976", "C2897375", "C2905419", "H85", "-8.5"):
            self.assertNotIn(code, text)

    def test_no_missing_price(self):
        self.assertEqual([i["id"] for i in self.data["items"] if i["price"] is None], [])

    def test_every_item_has_vendor_and_https_link(self):
        for item in self.data["items"]:
            self.assertIn(item["vendor"], self.data["vendors"], item["id"])
            self.assertTrue(item["url"].startswith("https://"), item["id"])


class TierTest(unittest.TestCase):
    def test_price_of_highest_reached_tier(self):
        from refresh import tier_price
        tiers = [{"ladder": 5, "usdPrice": 0.114}, {"ladder": 50, "usdPrice": 0.0919}]
        self.assertEqual(tier_price(tiers, 60), 0.0919)
        self.assertEqual(tier_price(tiers, 10), 0.114)
        with self.assertRaises(ValueError):
            tier_price(tiers, 2)


if __name__ == "__main__":
    unittest.main()
