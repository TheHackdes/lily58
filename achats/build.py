#!/usr/bin/env python3
"""Assemble template.html + calc.js + bom.json en un index.html autonome."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build():
    data = json.loads((ROOT / "bom.json").read_text())
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = (ROOT / "template.html").read_text()
    html = html.replace("/*__CALC__*/", (ROOT / "calc.js").read_text())
    html = html.replace("/*__DATA__*/null", payload)
    (ROOT / "index.html").write_text(html)


if __name__ == "__main__":
    build()
