"""Exporte l'assemblage complet (repère du PCB, moitié droite, mm) vers .cache/assemblage.npz pour Blender.
Boîtier, PCB et capuchons : géométrie réelle. Switchs, vis, entretoises, carte et prise jack : modèles simplifiés."""
import importlib.util, os, pathlib, sys
DOSSIER = pathlib.Path(__file__).resolve().parent; RACINE = DOSSIER.parents[1]
os.chdir(RACINE / "boitier"); sys.path.insert(0, str(RACINE / "boitier"))
from case import *
sp = importlib.util.spec_from_file_location("capuchons", RACINE / "keycaps" / "build.py"); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)

def boite(x0, x1, y0, y1, z0, z1): return trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])
def tronc(a, b, z0, z1):
    p = [(s*a/2, t*a/2, z0) for s in (-1, 1) for t in (-1, 1)] + [(s*b/2, t*b/2, z1) for s in (-1, 1) for t in (-1, 1)]
    return trimesh.convex.convex_hull(np.array(p))
def hexa(x, y, plat, z0, z1): return ext(Polygon([(x + plat/math.sqrt(3)*math.cos(k*math.pi/3), y + plat/math.sqrt(3)*math.sin(k*math.pi/3)) for k in range(6)]), z0, z1)
def colle(*m): return trimesh.util.concatenate(list(m))
def vis(x, y, z, sens):
    """sens = 1 : tête au-dessus de z ; -1 : tête en dessous."""
    a, b = sorted((z, z + sens*1.6)); c, d = sorted((z, z - sens*5))
    tete = moins(disque(x, y, 3.8, a, b), hexa(x, y, 1.5, *sorted((z + sens*.7, z + sens*3)))); return colle(tete, disque(x, y, 2.0, c, d))

def patins_cale():
    t = math.radians(5); xm = (CX0 + CX1)/2; L = []
    for y in (YC - 22, YC + 22):
        c = trimesh.creation.cylinder(5, 3, sections=48); c.apply_translation([0, 0, -1.5]); c.apply_transform(trimesh.transformations.rotation_matrix(-t, [0, 1, 0]))
        c.apply_translation([xm, y, -(X_PIVOT - xm)*math.tan(t)]); L.append(c)
    return colle(*L)

SW = [m for m in mods if m["ref"].startswith("SW")]
perces = [Point(p[2]).buffer(max(p[4])/2, 12) for m in mods for p in m["pads"] if p[4]]
pcb = ext(shapely.set_precision(CONTOUR.difference(unary_union(perces)), .001), Z_PCB, Z_PCB + PCB_EP)
or_ = []
for m in mods:
    for p in m["pads"]:
        if not p[4] or max(p[3]) <= max(p[4]) + .1: continue
        a = Point(p[2]).buffer(max(p[3])/2, 12).difference(Point(p[2]).buffer(max(p[4])/2, 12)).intersection(CONTOUR)
        if a.geom_type == "Polygon": or_ += [ext(a, Z_PCB + PCB_EP, Z_PCB + PCB_EP + .04), ext(a, Z_PCB - .04, Z_PCB)]
zc = Z_PCB + PCB_EP + 2.6
P = {
    "dessus": (dessus(), Z_HAUT), "dessous": (dessous(), 0), "cale": (cale(5), 0), "pcb": (pcb, 0), "or": (colle(*or_), 0),
    "entretoises": (colle(*[moins(hexa(x, y, 3.9, Z_ENTR, Z_HAUT), disque(x, y, 1.7, 0, 20)) for x, y in VIS]), 0),
    "vis_haut": (colle(*[vis(x, y, Z_HAUT + PLAQUE, 1) for x, y in VIS]), 0), "vis_bas": (colle(*[vis(x, y, TETE, -1) for x, y in VIS]), 0),
    "patins": (colle(*[disque(x, y, 10, -3, 0) for x, y in PATINS]), 0), "patins_cale": (patins_cale(), 0),
    "supports": (colle(*[boite(-7.5, 6.5, 1, 7, 0, 1.85).apply_transform(trimesh.transformations.rotation_matrix(math.radians(m["rot"]), [0, 0, 1])).apply_translation([*m["pos"], Z_PCB - 1.85]) for m in SW]), 0),
    "carte": (colle(boite(92, 110, -72.5, -39.5, zc, zc + 1)), 0),
    "puces": (colle(boite(97.5, 104.5, -59.5, -52.5, zc + 1, zc + 1.9), boite(98, 102, -66.5, -63, zc + 1, zc + 1.8), boite(92, 94.6, -71, -41, zc - 2.6, zc), boite(107.4, 110, -71, -41, zc - 2.6, zc), boite(85, 91, -51.5, -39, Z_PCB + PCB_EP, Z_PCB + PCB_EP + 5), boite(82.5, 87.5, -70.5, -65, Z_PCB + PCB_EP, Z_PCB + PCB_EP + 3.5)), 0),
    "metal": (colle(boite(96.5, 105.5, -46.5, -38.5, zc + 1, zc + 4.2), disque(88, -39, 5, 0, .1).apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0], [88, -39, 0])).apply_translation([0, 0, Z_PCB + PCB_EP + 2.5])), 0),
}
sorties = {}
for n, (m, dz) in P.items(): sorties[n + "_v"], sorties[n + "_f"] = m.vertices + [0, 0, dz], m.faces
corps = colle(tronc(13.9, 14, -5, 0), tronc(15.6, 15.6, 0, 1), tronc(14.8, 10.8, 1, 6.6)); tige = colle(tronc(6.6, 6.2, 6.4, 7.4), boite(-2, 2, -.6, .6, 7, 10.2), boite(-.6, .6, -2, 2, 7, 10.2))
for n, m in (("switch", corps), ("tige", tige)): sorties[n + "_v"], sorties[n + "_f"] = m.vertices, m.faces
for c in K.MODELES:
    t = K.lire_stl(c); m = trimesh.Trimesh(t.reshape(-1, 3), np.arange(len(t)*3).reshape(-1, 3)); m.merge_vertices(); sorties[f"cap_{c}_v"], sorties[f"cap_{c}_f"] = m.vertices, m.faces
angle = {tuple(np.round(m["pos"], 0)): m["rot"] for m in SW}
sorties["touches"] = np.array([(x, -y, list(K.MODELES).index(c), 30 if c == "G" else 180*i) for x, y, c, i, *_ in K.TOUCHES], float)
sorties["codes"] = np.array(list(K.MODELES)); sorties["z_switch"] = Z_HAUT + PLAQUE; sorties["pivot"] = X_PIVOT
(DOSSIER / ".cache").mkdir(exist_ok=True); np.savez_compressed(DOSSIER / ".cache" / "assemblage.npz", **sorties); print("OK", len(sorties["touches"]), "touches,", len(or_), "pastilles")
