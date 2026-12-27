#!/usr/bin/env python3
"""Exporte les Gerbers du PCB et de la plaque, prêts pour JLCPCB."""
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAYERS = "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"


def drop_micro_holes(text):
    """Retire les repères de 0,1 mm, déjà situés dans les trous de 3 mm."""
    tools = re.findall(r"^T(\d+)C0\.100$", text, re.M)
    for tool in tools:
        text = re.sub(rf"^T{tool}C0\.100\n", "", text, flags=re.M)
        text = re.sub(rf"^T{tool}\n(?:[XYG].*\n)*", "", text, flags=re.M)
    return text


def widen_header_holes(text):
    """Porte les trous de 0,81 mm à 1,0 mm : une broche carrée de 0,64 mm fait 0,905 mm en diagonale."""
    return re.sub(r"^(T\d+)C0\.813$", r"\1C1.000", text, flags=re.M)


def export(board):
    source = ROOT / "hardware" / f"{board}.kicad_pcb"
    with tempfile.TemporaryDirectory() as tmp:
        for kind in (["gerbers", "--layers", LAYERS], ["drill"]):
            subprocess.run(["kicad-cli", "pcb", "export", *kind, "--output", tmp + "/", str(source)],
                           check=True, capture_output=True)
        drill = Path(tmp) / f"{board}.drl"
        drill.write_text(widen_header_holes(drop_micro_holes(drill.read_text())))
        target = ROOT / "gerbers" / f"{board}.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(Path(tmp).iterdir()):
                archive.write(path, path.name)
        print(target.name, len(archive.namelist()), "fichiers")


if __name__ == "__main__":
    shutil.rmtree(ROOT / "gerbers", ignore_errors=True)
    (ROOT / "gerbers").mkdir()
    for name in ("Lily58_Pro", "Lily58_Pro_TOP"):
        export(name)
