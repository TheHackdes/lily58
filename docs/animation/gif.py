"""Ajoute fond et légendes aux images de Blender, puis assemble les GIF.  python gif.py eclate|cale dossier_images sortie.gif"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
anim, src, sortie = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
FOND, TEXTE, SECOND, ACCENT = (20, 23, 28), (236, 232, 223), (150, 157, 168), (240, 122, 53)
gras = lambda t: ImageFont.truetype("/usr/share/fonts/noto/NotoSans-Bold.ttf", t); fin = lambda t: ImageFont.truetype("/usr/share/fonts/noto/NotoSans-Regular.ttf", t)
doux = lambda u: (lambda v: v*v*(3 - 2*v))(min(1, max(0, u))); fen = lambda t, a, b, c, d: doux((t - a)/(b - a))*(1 - doux((t - c)/(d - c)))
images = sorted(src.glob("0*.png")); pts = json.load(open(src / "ancres_0.json")); tmp = src / "final"; tmp.mkdir(exist_ok=True)
CADRE = {"eclate": "crop=960:468:0:8", "cale": "crop=960:440:0:20"}
COUCHES = [("cap", "Capuchons", "CLP"), ("sw", "Switchs", "MX"), ("dessus", "Dessus", "3 mm"), ("pcb", "PCB", "Lily58 Pro"), ("dessous", "Dessous", "5,6 mm"), ("cale", "Cale", "5°")]
ETAPES = [("Clavier à plat", "sans cale", 0, .01, .07, .11), ("Clipser la cale", "sans outil", .20, .24, .46, .50), ("Incliné de 5°", "cales de 10° et 15° aussi", .55, .59, .68, .72), ("Changer d'angle", "tirer droit, clipser une autre cale", .76, .79, .92, .96)]
for n, f in enumerate(images):
    t = n/len(images); im = Image.new("RGBA", Image.open(f).size, FOND + (255,)); im.alpha_composite(Image.open(f).convert("RGBA")); c = Image.new("RGBA", im.size); d = ImageDraw.Draw(c); W, H = im.size
    if anim == "eclate":
        for k, (cle, nom, det) in enumerate(COUCHES):
            a = fen(t, .33 + k*.012, .39 + k*.012, .62, .665); 
            if a <= 0: continue
            g, r = pts[str(n)][cle + "g"], pts[str(n)][cle + "d"]; x, y = (g[0] + r[0])/2, (g[1] + r[1])/2; A = int(255*a)
            l1, l2 = d.textlength(nom, gras(15)), d.textlength(det, fin(13)); l = max(l1, l2)/2 + 9
            for p, s in ((g, -1), (r, 1)):
                if abs(p[0] - x) - l > 6: d.line([p[0], p[1], x + s*l, y], fill=SECOND + (int(A*.55),), width=1)
                d.ellipse([p[0]-2.5, p[1]-2.5, p[0]+2.5, p[1]+2.5], fill=ACCENT + (A,))
            d.text((x, y - 1), nom, font=gras(15), fill=TEXTE + (A,), anchor="ms"); d.text((x, y + 14), det, font=fin(13), fill=SECOND + (A,), anchor="ms")
    else:
        for nom, det, *q in ETAPES:
            a = int(255*(1 - doux((t - q[2])/(q[3] - q[2])) if q[0] == 0 else fen(t, *q)))
            if a: d.rectangle([36, H - 78, 39, H - 34], fill=ACCENT + (a,)); d.text((52, H - 56), nom, font=gras(22), fill=TEXTE + (a,), anchor="ls"); d.text((52, H - 35), det, font=fin(15), fill=(178, 184, 194, a), anchor="ls")
    im.alpha_composite(c); im.convert("RGB").save(tmp / f"{n:04d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "20", "-i", str(tmp / "%04d.png"), "-filter_complex", CADRE[anim] + ",scale=820:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=112:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle", "-loop", "0", sortie], check=True)
print(sortie, round(pathlib.Path(sortie).stat().st_size/1e6, 2), "Mo")
