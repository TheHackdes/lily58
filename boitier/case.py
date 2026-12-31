"""Case Lily58 Pro (MX) : dessus, dessous et cales à clip. Unités : mm.
Repère : celui du PCB officiel (moitié droite vue de dessus), z = 0 sous la plaque du dessous.
Le dessous est plat côté table, têtes de vis noyées, avec un trou simple pour le clip. La cale est un profil (y, z) extrudé, à deux bras souples :
elle s'imprime couchée, sans support, et la même va à gauche et à droite.
Lancer : python case.py"""
import math, pathlib, re, numpy as np, trimesh, shapely, shapely.affinity as A
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import polygonize, unary_union

ICI = pathlib.Path(__file__).resolve().parent
ANGLES = [5, 10, 15]
# --- empilement
FOND = 5.4                     # dessous, au niveau des plots de vis (prise des vis M2x5)
BASE = 4.2                     # dessous, partout ailleurs (bord visible)
TETE, TETE_D = 2.0, 4.6        # logement des têtes de vis : profondeur, diamètre
ECART = 0.3                     # plaque -> dessous du PCB
PCB_EP, PLAQUE = 1.6, 1.5        # PCB ; plaque du dessus au bord des trous (clips MX)
SUR_EP, DEGAGE = 1.5, 1.1        # surépaisseur sous le dessus, marge autour des switchs
ENTRETOISE = 6.0                # M2 femelle-femelle
LOGE = 5.2                      # logement d'entretoise dans le dessus (diamètre)
Z_PCB = FOND + ECART
Z_HAUT = Z_PCB + PCB_EP + 3.5  # dessous de la plaque du dessus (MX : 5 mm entre son dessus et le PCB)
Z_ENTR = Z_HAUT - ENTRETOISE   # appui des entretoises
TROU = 14.05                      # trou de switch
SOL, SOL_CARTE, BORD = 2.8, 2.2, 1.6  # épaisseur sous les composants ; sous la carte ; largeur du rebord
# --- clip
XC, YC = 97.0, -82.8                # centre du clip (zone sans composant)
Z_LANG = 2.2                    # épaisseur de la plaque autour du trou
DEMI = 4.3                      # demi-largeur du trou (y)
CX0, CX1, JX = 90.0, 104.0, 0.12      # largeur de la cale et du clip (x), jeu de chaque côté
BRAS, FENTE = 1.2, 1.2           # épaisseur des bras, fente derrière
CROCHET, PRE = 0.42, 0.06          # saillie des crochets ; serrage au repos (par bras)
JY = 0.15                        # jeu du cou, par côté
DEMI_L = 29.5                    # demi-longueur de la cale
OLED_VIS = [(86, -85), (108, -85)]
# --- patins antidérapants ronds, 10 x 3 mm
PATIN_D, PATIN_P = 10.5, 1.0   # logement : diamètre, profondeur
PATINS = [(219, -52), (219, -110), (117, -44), (113, -129)]  # sous la plaque
PATIN_Y = 16.5                 # sous la cale : écart au centre

# --- lecture du PCB
def sexp(s):
    st=[[]]
    for m in re.finditer(r'"((?:\\.|[^"\\])*)"|([()])|([^\s()"]+)',s):
        q,p,a=m.groups()
        if p=='(' : st.append([])
        elif p==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(q if q is not None else a)
    return st[0][0]
def sub(n,k): return [x for x in n if isinstance(x,list) and x and x[0]==k]
def one(n,k): r=sub(n,k); return r[0][1:] if r else None
def f(v): return [float(x) for x in v if re.fullmatch(r'-?[\d.]+(e-?\d+)?',x)]
def charger(p):
    t=sexp(open(p,encoding='utf8').read()); mods=[]; edges=[]
    for m in sub(t,'module')+sub(t,'footprint'):
        at=f(one(m,'at')); x,y=at[:2]; r=math.radians(at[2] if len(at)>2 else 0)
        g=lambda a,b:(x+a*math.cos(r)+b*math.sin(r), -(y-a*math.sin(r)+b*math.cos(r)))
        ref=next((z[2] for z in sub(m,'fp_text') if z[1]=='reference'),'?')
        pads=[]
        for q in sub(m,'pad'):
            a=f(one(q,'at')); d=one(q,'drill'); pads.append((q[1],q[2],g(*a[:2]),f(one(q,'size')),d and f(d)))
        mods.append(dict(nom=m[1],ref=ref,pos=(x,-y),rot=at[2] if len(at)>2 else 0,couche=one(m,'layer')[0],pads=pads))
    for k in('gr_line','gr_arc','gr_circle'):
        for l in sub(t,k):
            if one(l,'layer')[0]=='Edge.Cuts': edges.append((k,l))
    return mods,edges,t

mods, bords, _ = charger(ICI / "ref/Lily58/Pro/PCB/Lily58_Pro.kicad_pcb")
seg = []
for k, l in bords:
    a, b = f(one(l, "start")), f(one(l, "end")); seg.append(LineString([(a[0], -a[1]), (b[0], -b[1])]))
CONTOUR = max(polygonize(shapely.set_precision(unary_union(seg), .01)), key=lambda p: p.area)
VIS = [m["pos"] for m in mods if m["nom"].endswith("HOLE_M2_TH")]
X_PIVOT = CONTOUR.bounds[2]

def ext(p, z0, z1):
    m = trimesh.creation.extrude_polygon(p, z1 - z0); m.apply_translation([0, 0, z0]); return m
def disque(x, y, d, z0, z1): return ext(Point(x, y).buffer(d / 2, 32), z0, z1)
def union(*m): return trimesh.boolean.union(list(m), engine="manifold")
def moins(a, *b): return trimesh.boolean.difference([a, *b], engine="manifold")
def le_long_de_y(profil, y0, y1):
    """Extrude un profil (x, z) de y0 à y1."""
    m = trimesh.creation.extrude_polygon(profil, y1 - y0); v = m.vertices.copy()
    m.vertices = np.c_[v[:, 0], y0 + v[:, 2], v[:, 1]]; m.invert() if m.volume < 0 else None; return m
def le_long_de_x(profil, x0, x1):
    """Extrude un profil (y, z) de x0 à x1."""
    m = trimesh.creation.extrude_polygon(profil, x1 - x0); v = m.vertices.copy()
    m.vertices = np.c_[x0 + v[:, 2], v[:, 0], v[:, 1]]; m.invert() if m.volume < 0 else None; return m

def pastilles(m):
    """Emprise réelle du composant : enveloppe de ses pastilles et trous."""
    return unary_union([Point(p[2]).buffer(max(p[3]) / 2) for p in m["pads"]]).convex_hull

def contour_dessus():
    """Contour officiel de la plaque du dessus (dégagée au-dessus du contrôleur), recalé sur le PCB."""
    _, e, _ = charger(ICI / "ref/Lily58/Pro/Case/Lily58_Pro_TOP.kicad_pcb")
    S = [tuple((f(one(l, c))[0], -f(one(l, c))[1] - 1.9) for c in ("start", "end")) for _, l in e]
    chaines = []
    while S:
        c = list(S.pop()); suite = True
        while suite:
            suite = False
            for i, (a, b) in enumerate(S):
                if math.dist(c[-1], a) < .15: c.append(b)
                elif math.dist(c[-1], b) < .15: c.append(a)
                else: continue
                S.pop(i); suite = True; break
        chaines.append(c)
    return Polygon(max(chaines, key=len)).buffer(0)

def trous_switch():
    return [A.translate(A.rotate(box(-TROU/2, -TROU/2, TROU/2, TROU/2), m["rot"], origin=(0, 0)), *m["pos"])
            for m in mods if m["ref"].startswith("SW")]

def zone_epaisse():
    z = contour_dessus().difference(unary_union([t.buffer(DEGAGE, join_style=2) for t in trous_switch()]))
    z = z.difference(unary_union([Point(v).buffer(LOGE/2, 32) for v in VIS]))
    z = shapely.set_precision(z.buffer(-.4).buffer(.4).simplify(.01), .001)        # rien de plus fin que deux passages de buse
    return [g for g in getattr(z, "geoms", [z]) if g.area > 4]

def dessus():
    """1,5 mm au bord des trous (clips MX), 3 mm ailleurs. z = 0 : dessous du bord des trous."""
    p = contour_dessus().difference(unary_union(trous_switch())).difference(unary_union([Point(v).buffer(1.2, 32) for v in VIS]))
    return union(ext(p, 0, PLAQUE), *[ext(g, -SUR_EP, .3) for g in zone_epaisse()])

def logement_vis(x, y):
    """Trou de vis avec logement de tête. Le plafond se referme en deux ponts droits : aucun support."""
    c = Point(x, y); tete = c.buffer(TETE_D/2, 32); e = .2
    pont1 = tete.intersection(box(x - 5, y - 1.2, x + 5, y + 1.2)); pont2 = box(x - 1.2, y - 1.2, x + 1.2, y + 1.2)
    return [ext(tete.buffer(.2), -1, .2), ext(tete, -1, TETE), ext(pont1, TETE - .1, TETE + e), ext(pont2, TETE, TETE + 2*e), ext(c.buffer(1.2, 32), TETE, FOND + 1)]

def appuis_pcb():
    """Petits plots qui soutiennent le PCB près des bords, là où il n'y a aucun composant."""
    comp = unary_union([pastilles(m).buffer(.4) for m in mods if m["pads"]]); libre = CONTOUR.buffer(-3.2).difference(comp.buffer(2.5))
    x0, y0, x1, y1 = CONTOUR.bounds
    P = [Point(x, y) for x in np.arange(x0, x1, .5) for y in np.arange(y0, y1, .5) if libre.contains(Point(x, y))]
    return [min(P, key=lambda p: p.distance(Point(c))) for c in ((x1, -45), (x1, -112), (167, y1), (167, -118), (113, y0))]

def dessous():
    trou = box(CX0 - JX, YC - DEMI, CX1 + JX, YC + DEMI)
    plein = box(80, YC - DEMI - 2.2, 110, YC + DEMI + 2.2); zone = trou.buffer(1.0, join_style=2)
    plots = unary_union([Point(v).buffer(4.2) for v in VIS]); appuis = unary_union([Point(v).buffer(2.5) for v in VIS])
    comp = unary_union([pastilles(m).buffer(.4) for m in mods if m["pads"] and "HOLE" not in m["nom"]])
    petits = unary_union([p.buffer(2.5) for p in appuis_pcb()])
    creux = CONTOUR.buffer(-BORD).difference(plots).difference(plein).difference(petits).union(comp).difference(appuis)
    def tailler(p, z): return [ext(g, z, FOND + 1) for g in getattr(p, "geoms", [p]) if g.area > .5]
    coupe = tailler(creux, SOL) + tailler(box(82, -75.5, 110, -38.2).difference(petits), SOL_CARTE) + [ext(zone, Z_LANG, FOND + 1), ext(trou, -1, FOND + 1)]
    coupe += [ext(trou.buffer(d, join_style=2), -1, z) for d, z in ((.3, .2), (.15, .4))]
    for x, y in VIS: coupe += [*logement_vis(x, y), disque(x, y, 5.0, Z_ENTR, FOND + 1)]
    coupe += [disque(x, y, 5.5, Z_PCB - 1.9, FOND + 1) for x, y in OLED_VIS]
    for x, y in PATINS: coupe += [disque(x, y, PATIN_D, -1, PATIN_P), disque(x, y, PATIN_D + .4, -1, .2)]
    hauts = plots.union(petits).intersection(CONTOUR)
    return moins(union(ext(CONTOUR, 0, BASE), *[ext(g, BASE - .5, FOND) for g in getattr(hauts, "geoms", [hauts])]), *coupe)

def profil_cale(bas, sil=None):
    """Profil (y, z) de la cale, y = 0 au centre du clip ; bas = z le plus haut de la semelle ; sil = silhouette."""
    fond = max(bas + 3.6, -10.0)                       # fond des fentes
    n, zc = DEMI - JY, Z_LANG - (PRE + JY); c = DEMI + CROCHET
    dehors = [(n, -1), (n, zc), (c, zc + c - n), (c, zc + c - n + .3), (n - .5, 3.8)]
    bras = Polygon(dehors + [(n - BRAS, 3.8), (n - BRAS, fond), (n, fond)]); i = n - BRAS - FENTE
    noyau = Polygon([(-i, fond - 1), (i, fond - 1), (i, 3.2), (i - .5, 3.7), (.5 - i, 3.7), (-i, 3.2)])
    corps = box(-DEMI_L, -90, DEMI_L, 0)
    fentes = unary_union([box(i, fond, n - BRAS, 5), box(n - BRAS - FENTE, fond, n - BRAS, 5), box(n, fond, n + .9, 5)]).buffer(-.3).buffer(.3)
    miroir_y = lambda p: A.scale(p, -1, 1, origin=(0, 0))
    p = corps.difference(fentes).difference(miroir_y(fentes)).union(bras).union(miroir_y(bras)).union(noyau)
    # lamelles à 45 degrés, symétriques
    zb, zh = bas + 3.0, -3.0; h = zh - zb; L = []
    if h > 2.5:
        y = n + 3.5
        cadre = box(n + 3.5, zb, DEMI_L - 3.5, zh)
        if sil is not None: cadre = cadre.intersection(sil.buffer(-3.2))
        k = y - h
        while k < DEMI_L:
            q = Polygon([(k, zb), (k + 6, zb), (k + 6 + h, zh), (k + h, zh)]).intersection(cadre).buffer(-.8).buffer(.8)
            L += [g for g in getattr(q, "geoms", [q]) if g.area > 5]; k += 9.5
    return p.difference(unary_union(L + [miroir_y(g) for g in L])) if L else p

def sous_semelle(angle, y, d, z0, z1):
    """Disque perpendiculaire à la semelle de la cale ; z compté depuis la semelle, vers le haut."""
    t = math.radians(angle); xm = (CX0 + CX1)/2
    c = disque(0, 0, d, z0, z1); c.apply_transform(trimesh.transformations.rotation_matrix(-t, [0, 1, 0])); c.apply_translation([xm, YC + y, -(X_PIVOT - xm)*math.tan(t)]); return c

def cale(angle):
    t = math.tan(math.radians(angle)); sol = lambda x: -(X_PIVOT - x)*t; H = -sol(CX0)
    R = min(6.0, .45*H); U = np.linspace(0, 1, 25); q = [(R*(1 - math.cos(math.pi/2*u)), -1.5 + (1.5 - H)*u) for u in U]
    a, b = -DEMI_L, DEMI_L
    sil = Polygon([(a, 9)] + [(a + d, z) for d, z in q] + [(b - d, z) for d, z in q[::-1]] + [(b, 9)])
    p = profil_cale(sol(CX1), sil).intersection(sil).buffer(0); assert p.geom_type == "Polygon", p.geom_type
    p = A.translate(p, YC, 0); a, b = a + YC, b + YC
    m = le_long_de_x(shapely.set_precision(p.simplify(.005), .001), CX0, CX1)
    sous = le_long_de_y(Polygon([(CX0 - 5, sol(CX0 - 5) - 60), (CX1 + 5, sol(CX1 + 5) - 60), (CX1 + 5, sol(CX1 + 5)), (CX0 - 5, sol(CX0 - 5))]), a - 5, b + 5)
    return moins(m, sous, *[sous_semelle(angle, y, PATIN_D, -1, PATIN_P) for y in (-PATIN_Y, PATIN_Y)])

def miroir(m):
    m = m.copy(); m.vertices[:, 0] *= -1; m.invert(); return m

def poser(m):
    m = m.copy(); m.apply_translation(-m.bounds.mean(0) * [1, 1, 0] - [0, 0, m.bounds[0][2]]); return m

def couchee(m, sens=1):  # flanc X0 sur le plateau (sens = -1 pour la moitié gauche)
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(-sens*math.pi/2, [0, 1, 0])); return poser(m)

def retournee(m):
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 1, 0])); return poser(m)

def essai_clip():
    b = trimesh.boolean.intersection([dessous(), trimesh.creation.box(bounds=[[84, YC - 7, -1], [110, YC + 7, 9]])], engine="manifold")
    p = profil_cale(-11.0).intersection(box(-9, -11, 9, 9)); c = le_long_de_x(A.translate(p, YC, 0), CX0, CX1); a, c = poser(b), couchee(c); c.apply_translation([25, 0, 0])
    return trimesh.util.concatenate([a, c])

def pieces():
    """Moitié gauche, chaque pièce dans son sens d'impression."""
    S = {"0_essai_switch": ext(box(-10, -10, 10, 10).difference(box(-TROU/2, -TROU/2, TROU/2, TROU/2)), 0, PLAQUE), "0_essai_clip": essai_clip(),
         "dessus": retournee(miroir(dessus())), "dessous": poser(miroir(dessous()))}
    for a in ANGLES: S[f"cale_{a:02d}deg"] = couchee(cale(a))
    return S

if __name__ == "__main__":
    out = ICI / "stl"; out.mkdir(exist_ok=True)
    for n, m in pieces().items():
        m.export(out / f"{n}.stl"); r = trimesh.load(out / f"{n}.stl")
        print(f"{n:15} étanche={r.is_watertight} corps={r.body_count} dim={np.round(r.extents, 1)} vol={r.volume/1000:.1f} cm3")
