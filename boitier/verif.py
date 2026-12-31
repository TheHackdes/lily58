"""Contrôles : collisions, vis, clip, stabilité, surplombs, épaisseurs."""
from case import *
I = lambda *m: trimesh.boolean.intersection(list(m), engine="manifold").volume
b = dessous(); print("collision PCB", round(I(b, ext(CONTOUR, Z_PCB, Z_PCB + PCB_EP)), 3)); tot = 0; pl = trimesh.boolean.intersection([cale(5), trimesh.creation.box(bounds=[[80, -100, 0.001], [115, -60, 9]])], engine="manifold"); tp = 0
for m in mods:
    if not m["pads"] or "HOLE" in m["nom"]: continue
    ep = 2.0 if m["ref"][0] in "SD" else 2.4 if m["ref"] in ("U1", "J2", "RSW1", "R1", "R2") else 1.6
    L = [disque(*q[2], 2.0, Z_PCB-ep, Z_PCB) for q in m["pads"]] if m["ref"] in ("U1", "J2") else [ext(pastilles(m).intersection(CONTOUR), Z_PCB-ep, Z_PCB)]
    k = sum(I(b, q) for q in L); tot += k; tp += sum(I(pl, q) for q in L)
    if k > .01: print("  COLLISION", m["ref"], round(k, 2))
print("collision composants : plaque", round(tot, 2), "| plug", round(tp, 2), "| plug/PCB", round(I(pl, ext(CONTOUR, Z_PCB, Z_PCB + 1)), 3), "| têtes vis OLED", round(sum(I(b, disque(x, y, 4, Z_PCB-1.6, Z_PCB)) for x, y in OLED_VIS), 2))
for x, y in VIS:
    an = ext(Point(x, y).buffer(2).difference(Point(x, y).buffer(1.75)), TETE + .4, Z_ENTR); print("  vis", (x, y), "matière", round(100*I(b, an)/an.volume), "%", end="")
web = Z_ENTR - TETE; print(f"\nvis M2x5 : prise bas {5 - web:.1f}, haut {5 - PLAQUE:.1f}, reste {ENTRETOISE - 10 + web + PLAQUE:.1f} mm entre les bouts")
for nom, dia, ht in (("bombée", 4.0, 1.6), ("cylindrique", 3.8, 2.0)):
    print(f"tête {nom} {dia} x {ht} : dépasse de {max(0, ht - TETE):.1f} mm, contact {sum(I(b, disque(x, y, dia, TETE - ht, TETE)) for x, y in VIS):.2f} mm3")
an = min(I(b, ext(Point(q).buffer(2.45).difference(Point(q).buffer(2.3)), 0, FOND))/ext(Point(q).buffer(2.45).difference(Point(q).buffer(2.3)), 0, 1).volume for q in VIS); print(f"matière au-dessus du bord des logements : {an - TETE:.1f} mm au moins")
t5 = math.tan(math.radians(5)); fd = -(X_PIVOT - CX1)*t5 + 3.6; Lb = Z_LANG - max(fd, -10); k = 3000*(CX1 - CX0)*BRAS**3/(4*Lb**3)
print(f"bras (cale 5 deg) : longueur {Lb:.1f}, flexion {CROCHET:.2f} mm, déformation {150*CROCHET*BRAS/Lb**2:.2f} %, {k*CROCHET:.0f} N par bras")
tetes = [disque(x, y, 4.2, 0, TETE) for x, y in VIS]; pat = [disque(x, y, 10, PATIN_P - 3, PATIN_P) for x, y in PATINS]
for a in ANGLES:
    c = cale(a); t = math.radians(a); w = np.r_[c.vertices, b.vertices]; h = w[:, 2]*math.cos(t) + (X_PIVOT - w[:, 0])*math.sin(t); r = []
    for dz in (.1, .2, .3, .6):
        v = []
        for dy in np.arange(-.3, .31, .05):
            q = c.copy(); q.apply_translation([0, dy, -dz]); v.append(I(b, q))
        r.append(round(float(min(v)), 2))
    s = c.copy(); s.vertices[:, 1] = 2*YC - s.vertices[:, 1]; s.invert()     # la même pièce vue dans l'autre moitié
    print(f"{a:2} deg : collision {I(b, c):.3f} | têtes de vis {sum(I(c, q) for q in tetes):.2f} patins {sum(I(c, q) for q in pat):.2f} | sol min {h.min():.3f} | contact si tirée de 0,1/0,2/0,3/0,6 mm {r} | symétrie, écart {abs(c.volume - I(c, s)):.3f} mm3 | relevé {(X_PIVOT-83)*math.sin(t):.0f} mm")
print("impression (STL exportés) :")
for f_ in sorted((ICI / "stl").glob("*.stl")):
    m = trimesh.load(f_); n, s, z = m.face_normals, m.area_faces, m.triangles_center[:, 2]
    print(f"  {f_.stem:15} plateau {s[(n[:, 2] < -.99) & (z < .02)].sum():.0f} mm2 | plafonds (> 50 deg) au-dessus de 0,5 mm : {s[(n[:, 2] < -.77) & (z > .5)].sum():.1f} mm2 | hauteur {m.extents[2]:.1f}")
print("matière mini de la cale (érosion du profil, hors bras) :")
for a in ANGLES:
    p = cale(a).section(plane_origin=[(CX0 + CX1)/2, 0, 0], plane_normal=[1, 0, 0]); g = Polygon()
    for q in sorted((Polygon(q[:, [1, 2]]).buffer(0) for q in p.discrete), key=lambda q: -q.area): g = g.symmetric_difference(q)
    for nom, z in (("bout gauche", box(-125, -60, YC - 6.5, 1)), ("bout droit", box(YC + 6.5, -60, 0, 1))):
        k = g.intersection(z); n0 = len(getattr(k, "geoms", [k])); t0 = len(k.interiors) if k.geom_type == "Polygon" else 0; e = 0
        while e < 6:
            w = k.buffer(-(e + .1)/2)
            if w.geom_type != "Polygon" or len(w.interiors) != t0: break
            e += .1
        print(f"  {a:2} deg {nom} : {e:.1f} mm, {t0} fenêtres, {n0} morceau")
print("patins sous la plaque :")
for x, y in PATINS:
    p = Point(x, y); tr = box(CX0 - JX, YC - DEMI, CX1 + JX, YC + DEMI)
    haut = min(I(b, disque(x + dx, y + dy, .4, 0, FOND))/disque(0, 0, .4, 0, 1).volume for dx in np.arange(-5, 5.1, 1) for dy in np.arange(-5, 5.1, 1) if math.hypot(dx, dy) < 5.05)
    print(f"  ({x}, {y}) bord {CONTOUR.exterior.distance(p) - PATIN_D/2:.1f} mm dedans={CONTOUR.contains(p)}, vis {min(p.distance(Point(q)) for q in VIS) - PATIN_D/2 - TETE_D/2:.1f} mm, trou du clip {p.distance(tr) - PATIN_D/2:.1f} mm, matière au-dessus {haut:.1f} mm, contact {I(b, disque(x, y, 10, PATIN_P - 3, PATIN_P)):.2f}")
print("patins sous les cales :")
for a in ANGLES:
    c = cale(a)
    for y in (-PATIN_Y, PATIN_Y):
        plein = sous_semelle(a, y, PATIN_D + 1.2, .05, PATIN_P + 1.5); anneau = moins(plein, sous_semelle(a, y, PATIN_D, -1, PATIN_P))
        print(f"  {a:2} deg y {y:+} : matière autour (0,6 mm) et au-dessus (1,5 mm) {100*I(c, anneau)/anneau.volume:.1f} %, contact {I(c, sous_semelle(a, y, 10, PATIN_P - 3, PATIN_P)):.2f}")
print("appuis PCB :", [(p.x, p.y) for p in appuis_pcb()], "| volume total dépassant de BASE sous le PCB", round(I(b, ext(CONTOUR.buffer(1), BASE, FOND + 1)), 1))
