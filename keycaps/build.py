#!/usr/bin/env python3
"""Génère index.html : quel capuchon CLP poser sur chaque touche du Lily58.

    python3 build.py        (numpy et Pillow requis, STL gardés dans .cache/)
"""
import base64
import collections
import io
import json
import pathlib
import urllib.parse
import urllib.request

import numpy as np
from PIL import Image

ICI = pathlib.Path(__file__).parent
CACHE = ICI / ".cache"
DEPOT = "https://github.com/vvhg1/clp-keycaps/blob/main/"
BRUT = "https://raw.githubusercontent.com/vvhg1/clp-keycaps/main/"

# code : (fichier, nom, angle, rôle, pose)
MODELES = {
    "R4": ("CLP_Dished_Tilt14_R4 v8", "Tilted 14° Dished R4", 14, "Rangée du haut. La plus haute et la plus inclinée.",
           "Bord haut vers l'écran."),
    "T7": ("CLP_Tilt7 v8", "Tilted 7°", 7, "Lettres au-dessus et en dessous du repos. Inclinée vers le repos.",
           "Bord haut vers l'écran. Rangée du bas : tournée de 180°."),
    "S": ("CLP_Saddle v2", "Saddle", 0, "Lettres du repos, plus X et Z. Creusée devant et derrière, le doigt glisse.", "Pas de sens."),
    "H": ("CLP_Saddle_Homing v2", "Saddle Homing", 0, "Trois points sous les index pour retrouver le repos.", "Pas de sens."),
    "D7": ("CLP_Dished_Tilt7 v3", "Tilted 7° Dished", 7, "TAB, @ et les deux SHIFT. Bord plein pour l'auriculaire.",
           "Bord haut vers l'écran. Les deux SHIFT : tournées de 180°."),
    "D": ("CLP_Dished v3", "Dished", 0, "CTRL et ^. Plate, bord plein.", "Pas de sens."),
    "P": ("CLP_Thumb v8", "Thumb", 0, "Pouces. Bord abaissé d'un côté.", "Bord abaissé vers toi."),
    "G": ("CLP_Tilt7_1_5u v13", "Tilted 7° 1.5u", 7, "La grande touche, 27,5 × 18 mm.",
          "Dans la longueur de l'emplacement, bout le plus bas vers la paume."),
}

# Touche du PCB : (x, y, modèle, tournée de 180°, lettre gauche, lettre droite), positions en mm lues dans Lily58_Pro.kicad_pcb
TOUCHES = [
    (120.5, 50.0, "R4", 0, "+", "*"), (139.5, 47.6, "R4", 0, "-", "/"), (158.6, 46.21, "R4", 0, '"', "="),
    (177.6, 47.6, "R4", 0, "»", "("), (196.7, 52.4, "R4", 0, "«", ")"), (215.7, 53.9, "R4", 0, "ESC", "$"),
    (120.5, 69.1, "T7", 0, "B", "F"), (139.5, 66.7, "T7", 0, "é", "D"), (158.6, 65.3, "T7", 0, "O", "L"),
    (177.6, 66.6, "T7", 0, "J", "'"), (196.7, 71.3, "T7", 0, "à", "Q"), (215.7, 72.8, "D7", 0, "TAB", "@"),
    (120.5, 88.1, "S", 0, ",", "P"), (139.5, 85.7, "H", 0, "U", "T"), (158.6, 84.4, "S", 0, "E", "S"),
    (177.6, 85.7, "S", 0, "I", "R"), (196.7, 90.5, "S", 0, "A", "N"), (215.7, 92.0, "D", 0, "CTRL", "^"),
    (120.5, 107.1, "T7", 1, "RETARR", "G"), (139.5, 104.8, "T7", 1, "W", "C"), (158.6, 103.4, "T7", 1, ".", "M"),
    (177.6, 104.8, "T7", 1, "è", "H"), (196.7, 109.5, "T7", 1, "Y", "V"), (215.75, 111.0, "D7", 1, "SHIFT", "SHIFT"),
    (101.4, 97.5, "S", 0, "X", "Z"), (105.0, 127.0, "G", 0, "ESPACE", "ENTRÉE"), (130.0, 126.0, "P", 0, "LOWER", "RAISE"),
    (149.0, 123.75, "P", 0, "GUI", "RETARR"), (168.1, 123.75, "P", 0, "ALT", "GUI"),
]
X0, Y0, LARG, HAUT = 87, 35, 141, 110  # cadre d'une moitié, en mm


def chemin(code):
    return urllib.parse.quote(f"stl/{MODELES[code][0]}.stl")


def lire_stl(code):
    CACHE.mkdir(exist_ok=True)
    fichier = CACHE / f"{MODELES[code][0]}.stl"
    if not fichier.exists():
        fichier.write_bytes(urllib.request.urlopen(BRUT + chemin(code), timeout=60).read())
    brut = fichier.read_bytes()
    t = np.frombuffer(brut, np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), offset=84)
    return t["v"].reshape(-1, 3, 3).astype(float)


def rendu(code, ech=13, sur=2):
    """Vue de trois quarts, bord du bas vers le lecteur. PNG transparent en data URI."""
    tri = lire_stl(code)
    if code == "G":  # longue en Y dans le fichier : couchée pour l'image
        tri = np.stack([-tri[..., 1], tri[..., 0], tri[..., 2]], -1)
    a, e = np.radians(-28), np.radians(38)
    rot = np.array([[1, 0, 0], [0, np.sin(e), np.cos(e)], [0, -np.cos(e), np.sin(e)]]) @ np.array(
        [[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    p = tri @ rot.T
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    norme = np.linalg.norm(n, axis=1)
    garde = (norme > 1e-9) & (n[:, 2] > 0)
    p, n = p[garde], n[garde] / norme[garde, None]
    lum = np.array([-0.55, 0.45, 0.7])
    ton = 70 + 165 * np.clip(n @ (lum / np.linalg.norm(lum)), 0, 1)
    larg, haut = int(34 * ech * sur / 2) * 2, int(26 * ech * sur / 2) * 2
    p = p - (p.reshape(-1, 3).min(0) + p.reshape(-1, 3).max(0)) / 2
    q = np.stack([p[..., 0] * ech * sur + larg / 2, haut / 2 - p[..., 1] * ech * sur, p[..., 2]], -1)
    prof, img = np.full((haut, larg), -1e9), np.zeros((haut, larg, 4), np.uint8)
    for (A, B, C), c in zip(q, ton):
        x1, x2 = int(min(A[0], B[0], C[0])), int(max(A[0], B[0], C[0])) + 2
        y1, y2 = int(min(A[1], B[1], C[1])), int(max(A[1], B[1], C[1])) + 2
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-9:
            continue
        yy, xx = np.mgrid[y1:y2, x1:x2]
        u = ((B[1] - C[1]) * (xx - C[0]) + (C[0] - B[0]) * (yy - C[1])) / d
        v = ((C[1] - A[1]) * (xx - C[0]) + (A[0] - C[0]) * (yy - C[1])) / d
        z = u * A[2] + v * B[2] + (1 - u - v) * C[2]
        vu = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (z > prof[y1:y2, x1:x2])
        prof[y1:y2, x1:x2][vu] = z[vu]
        img[y1:y2, x1:x2][vu] = (c, c, min(255, c * 1.03), 255)
    sortie = io.BytesIO()
    Image.fromarray(img).resize((larg // sur, haut // sur), Image.LANCZOS).save(sortie, "WEBP", quality=88)
    return "data:image/webp;base64," + base64.b64encode(sortie.getvalue()).decode()


def donnees():
    touches = []
    for x, y, code, inverse, gauche, droite in TOUCHES:
        for cote, lettre in (("g", gauche), ("d", droite)):
            touches.append({"c": cote, "x": round(LARG - (x - X0) if cote == "g" else x - X0, 2), "y": round(y - Y0, 2),
                            "m": code, "i": inverse, "l": lettre})
    compte = collections.Counter(t["m"] for t in touches)
    assert len(touches) == 58 and compte == {"R4": 12, "T7": 20, "S": 10, "H": 2, "D7": 4, "D": 2, "P": 6, "G": 2}, compte
    # ordre de lecture pour le clavier et la liste : gauche puis droite, de haut en bas et de gauche à droite
    rang = {id(t): n for n, t in enumerate(touches)}
    touches.sort(key=lambda t: (t["c"] == "d", min(rang[id(t)] // 12, 3 + (rang[id(t)] >= 50)), t["x"]))
    modeles = {}
    for code, (_, nom, angle, role, pose) in MODELES.items():
        modeles[code] = {"nom": nom, "role": role, "pose": pose, "nombre": compte[code], "angle": angle, "image": rendu(code),
                         "url": DEPOT + chemin(code), "stl": BRUT + chemin(code)}
    return {"modeles": modeles, "touches": touches, "cadre": [LARG, HAUT]}


if __name__ == "__main__":
    html = (ICI / "template.html").read_text()
    assert html.count("/*__DATA__*/null") == 1
    page = html.replace("/*__DATA__*/null", json.dumps(donnees(), ensure_ascii=False).replace(" : ", "\u00a0: ").replace("</", "<\\/"))
    (ICI / "index.html").write_text(page)
    print(f"{ICI / 'index.html'} : {len(page) // 1024} Ko")
