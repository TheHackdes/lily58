#!/usr/bin/env python3
"""Met à jour les prix LCSC de bom.json et signale les stocks insuffisants."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode="
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140 Safari/537.36"


def tier_price(tiers, qty):
    reached = [t for t in tiers if qty >= t["ladder"]]
    if not reached:
        raise ValueError(f"quantité {qty} sous le minimum")
    return max(reached, key=lambda t: t["ladder"])["usdPrice"]


def fetch(code):
    out = subprocess.run(["curl", "-sS", "-m", "30", "-A", UA, URL + code],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)["result"]


def main():
    path = ROOT / "bom.json"
    data = json.loads(path.read_text())
    problems = 0
    for item in data["items"]:
        if "lcsc" not in item:
            continue
        product = fetch(item["lcsc"])
        stock = product["stockNumber"]
        price = tier_price(product["productPriceList"], item["qty"])
        print(f"{item['lcsc']:>10} {item['price']} -> {price}  stock {stock}")
        item["price"] = price
        if stock < item["qty"]:
            print(f"  STOCK INSUFFISANT pour {item['name']}")
            problems += 1
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
