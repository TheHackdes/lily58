"""Rendu Blender (EEVEE). blender -b --factory-startup -P scene.py -- eclate|cale début fin pas largeur hauteur dossier"""
import bpy, bmesh, json, math, os, pathlib, sys
import numpy as np
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
ICI = pathlib.Path(__file__).resolve().parent
anim, i0, i1, pas, W, H, sortie = sys.argv[sys.argv.index("--") + 1:]; i0, i1, pas, W, H = map(int, (i0, i1, pas, W, H))
D = np.load(ICI / ".cache" / "assemblage.npz"); S = bpy.context.scene; E = .01
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

def mat(nom, hexa, rug=.5, metal=0.0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    c = [int(hexa[i:i+2], 16)/255 for i in (1, 3, 5)]; c = [x/12.92 if x < .04045 else ((x + .055)/1.055)**2.4 for x in c]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal; return m
PLA, CLAIR, GRIS, ACCENT = mat("pla", "#F07A35", .55), mat("clair", "#ECE8DF", .6), mat("gris", "#4A515C", .6), mat("accent", "#F07A35", .6)
NOIR, PCB, OR, LAITON, ACIER, ROUGE = mat("noir", "#1C1E22", .45), mat("pcb", "#12473A", .4), mat("or", "#E5B84B", .3, 1), mat("laiton", "#D9A441", .3, 1), mat("acier", "#C4C8CE", .25, 1), mat("tige", "#B5473A", .5)

def maillage(nom, materiau, reduction=None):
    me = bpy.data.meshes.new(nom); me.from_pydata(D[nom + "_v"].tolist(), [], D[nom + "_f"].tolist()); me.materials.append(materiau)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if reduction:
        o = bpy.data.objects.new("tmp", me); S.collection.objects.link(o); d = o.modifiers.new("d", "DECIMATE"); d.ratio = reduction
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(32)); return me
def objet(nom, me, parent, pos=(0, 0, 0), rz=0):
    o = bpy.data.objects.new(nom, me); S.collection.objects.link(o); o.parent = parent; o.location = pos; o.rotation_euler.z = math.radians(rz); return o
def vide(nom, parent=None):
    o = bpy.data.objects.new(nom, None); S.collection.objects.link(o); o.parent = parent; return o

FIXES = {"dessus": PLA, "dessous": PLA, "cale": PLA, "pcb": PCB, "or": OR, "entretoises": LAITON, "vis_haut": ACIER, "vis_bas": ACIER, "patins": NOIR, "patins_cale": NOIR, "supports": NOIR, "carte": NOIR, "puces": NOIR, "metal": ACIER}
ME = {n: maillage(n, m) for n, m in FIXES.items()}; ME["switch"], ME["tige"] = maillage("switch", NOIR), maillage("tige", ROUGE)
codes = [str(c) for c in D["codes"]]; CAPS = {}
for c in codes:
    CAPS[c] = maillage("cap_" + c, {"G": ACCENT, "P": GRIS, "D": GRIS, "D7": GRIS}.get(c, CLAIR), .12)
ZS, PIV = float(D["z_switch"]), float(D["pivot"]); ECART = 24
moities = []
for sens in (1, -1):
    base = vide("base"); base.scale = (sens*E, E, E); incl = vide("incl", base)       # incl : pivote autour du bord extérieur
    incl.location = (ECART - 83 + PIV, 90, 0); corps = vide("corps", incl); corps.location = (-PIV, 0, 0)
    fix = {n: objet(n, ME[n], corps) for n in FIXES}; touches = []
    for x, y, k, r in D["touches"]:
        c = codes[int(k)]; esc = abs(x - 215.7) < .1 and abs(y + 53.9) < .1
        cap = CAPS[c]
        if esc: cap = CAPS[c].copy(); cap.materials.clear(); cap.materials.append(ACCENT)
        touches.append((x, y, objet("sw", ME["switch"], corps, (x, y, ZS), r), objet("ti", ME["tige"], corps, (x, y, ZS), r), objet("cap", cap, corps, (x, y, ZS + 6.8), r)))
    moities.append((sens, base, incl, corps, fix, touches))

doux = lambda t: (lambda u: u*u*u*(u*(6*u - 15) + 10))(min(1, max(0, t)))
fen = lambda t, a, b: doux((t - a)/(b - a))
def ouverture(t, d, f, retard):   # ouverture entre d et f, fermeture symétrique
    return fen(t, d + retard, f + retard)*(1 - fen(t, .66 + retard*.6, .86 + retard*.6))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.sensor_width = 36
def viser(az, el, dist, cible, focale):
    a, e = math.radians(az), math.radians(el); p = Vector(cible) + dist*Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    cam.location = p; cam.rotation_euler = (Vector(cible) - p).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = focale
def lampe(pos, taille, watts, teinte=(1, 1, 1)):
    l = bpy.data.lights.new("l", "AREA"); l.size = taille; l.energy = watts; l.color = teinte; o = bpy.data.objects.new("l", l); S.collection.objects.link(o)
    o.location = pos; o.rotation_euler = (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
lampe((-3.5, -3, 5), 3, 230, (1, .97, .93)); lampe((4.5, -1.5, 3), 2.5, 110, (.86, .92, 1)); lampe((0, 5, 3.5), 3, 190); lampe((0, -4, -3), 3, 45, (.9, .93, 1))
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .55, .62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .35
S.render.engine = "BLENDER_EEVEE"; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100; S.render.film_transparent = True
S.eevee.taa_render_samples = 40; S.view_settings.view_transform = "Standard"; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"

def poser_eclate(t):
    for sens, base, incl, corps, fix, touches in moities:
        o = {k: ouverture(t, .14, .34, r) for k, r in (("cap", 0), ("sw", .02), ("haut", .04), ("ent", .05), ("bas", .03), ("cale", .01))}
        for x, y, sw, ti, cap in touches:
            r = (225 - x)/143*.05; a, b = ouverture(t, .12, .32, r), ouverture(t, .14, .34, r*.6)
            cap.location.z = ZS + 6.8 + 92*a; sw.location.z = ti.location.z = ZS + 56*b
        fix["vis_haut"].location.z = 47*o["haut"]; fix["dessus"].location.z = 27*o["haut"]; fix["entretoises"].location.z = 11*o["ent"]
        fix["supports"].location.z = 0
        for n in ("dessous", "patins"): fix[n].location.z = -27*o["bas"]
        fix["vis_bas"].location.z = -40*o["bas"]
        for n in ("cale", "patins_cale"): fix[n].location.z = -50*o["cale"]
        incl.rotation_euler.y = math.radians(5)
        incl.location.x = ECART + 20*o["haut"] - 83 + PIV
    z = ouverture(t, .10, .34, 0); viser(8*math.sin(2*math.pi*t), 33 - 6*z, 8.1 + 1.9*z, (0, .02, .06 + .13*z), 78)
def poser_cale(t):
    leve = fen(t, .05, .18)*(1 - fen(t, .50, .64)) + fen(t, .70, .78)*(1 - fen(t, .93, 1)); vient = fen(t, .16, .34)*(1 - fen(t, .86, .95))
    clip = fen(t, .36, .44)*(1 - fen(t, .79, .85)); pente = fen(t, .48, .64)*(1 - fen(t, .70, .80))
    for sens, base, incl, corps, fix, touches in moities:
        incl.rotation_euler.y = math.radians(5*pente); incl.location.z = 3 + 42*leve
        for n in ("cale", "patins_cale"):
            fix[n].location.x = -150*(1 - vient); fix[n].location.z = -22*(1 - clip)
            if sens > 0: fix[n].hide_render = vient < .001
    viser(-38 + 5*math.sin(2*math.pi*t), 9, 9.0, (.80, .02, .26), 120)
(poser := {"eclate": poser_eclate, "cale": poser_cale}[anim])
if anim == "cale":
    for o in S.objects:
        q = o
        while q.parent: q = q.parent
        if q == moities[1][1]: o.hide_render = True
    bpy.ops.mesh.primitive_plane_add(size=30); sol = bpy.context.object; sol.is_shadow_catcher = False; sol.data.materials.append(mat("sol", "#20242B", .9)); sol.location.z = 0

ANCRES = {"dessus": (84, -92, 10.9), "pcb": (83, -84, 5), "dessous": (83, -78, 2), "cale": (91, -80, -6)}   # bord intérieur
os.makedirs(sortie, exist_ok=True); pts = {}
total = int(os.environ.get("TOTAL", "150"))
for f in range(i0, i1, pas):
    poser(f/total); bpy.context.view_layer.update()
    q = {}
    for sens, base, incl, corps, fix, touches in moities:
        x, y, sw, ti, cap = next(k for k in touches if abs(k[0] - 101.4) < .2 and abs(k[1] + 97.5) < .2)
        L = [("cap", cap, (-9, 0, 2)), ("sw", sw, (-7, 0, 3))] + [(n, fix[n], a) for n, a in ANCRES.items()]
        for n, o, a in L:
            p = world_to_camera_view(S, cam, o.matrix_world @ Vector(a)); q[f"{n}{'d' if sens > 0 else 'g'}"] = (p.x*W, (1 - p.y)*H)
    pts[f] = q; S.render.filepath = f"{sortie}/{f:04d}.png"; bpy.ops.render.render(write_still=True)
json.dump(pts, open(f"{sortie}/ancres_{i0}.json", "w"))
