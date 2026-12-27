"""Durées et poids avec les réglages du README, calculés par ElegooSlicer (profils lus dans ~/.config/ElegooSlicer)."""
import json, glob, os, subprocess, pathlib, re, zipfile
B = os.path.expanduser('~/.config/ElegooSlicer/system/Elegoo/'); idx = {}
for f in glob.glob(B+'**/*.json', recursive=True):
    try: j = json.load(open(f)); idx[(j.get('type'), j.get('name'))] = j
    except Exception: pass
def res(t, n):
    j = idx[(t, n)]; h = j.get('inherits'); return {**(res(t, h) if h and (t, h) in idx else {}), **j}
T = pathlib.Path('tranche'); T.mkdir(exist_ok=True)
M = [n for t, n in idx if t == 'machine' and re.search(r'Centauri Carbon 2.*0\.4', n or '')]; P = [n for t, n in idx if t == 'process' and re.search(r'0\.20mm Standard.*CC2 0\.4', n or '')]; F = [n for t, n in idx if t == 'filament' and re.match(r'Elegoo PLA @.*CC2', n or '')]
print(M, P, F)
def ecr(t, n, **k):
    d = res(t, n); d.pop('inherits', None); d.update(k); p = T/f'{t}.json'; p.write_text(json.dumps(d)); return str(p)
COMMUN = dict(enable_support='0', brim_type='no_brim', wall_generator='arachne', seam_position='aligned')
FIN = dict(layer_height='0.15', initial_layer_print_height='0.15', wall_loops='3', top_shell_layers='6', bottom_shell_layers='6', sparse_infill_density='100%', sparse_infill_pattern='zig-zag')
CLIP = dict(layer_height='0.2', initial_layer_print_height='0.2', wall_loops='3', top_shell_layers='4', bottom_shell_layers='4', sparse_infill_pattern='zig-zag', sparse_infill_density='100%')
CALE = dict(CLIP, sparse_infill_density='15%', sparse_infill_pattern='gyroid')
REGLAGES = {'0_essai_switch': FIN, '0_essai_clip': CLIP, 'dessous': CLIP, 'dessus': FIN, 'cale_05deg': CALE, 'cale_10deg': CALE, 'cale_15deg': CALE}
VU = ('layer_height', 'initial_layer_print_height', 'wall_loops', 'top_shell_layers', 'bottom_shell_layers', 'sparse_infill_density', 'sparse_infill_pattern', 'enable_support', 'brim_type', 'elefant_foot_compensation', 'nozzle_temperature', 'textured_plate_temp', 'hot_plate_temp', 'outer_wall_speed')
m, f = ecr('machine', M[0]), ecr('filament', F[0])
for s, k in REGLAGES.items():
    p = ecr('process', P[0], **COMMUN, **k); o = T/f"{s.split('/')[-1]}.3mf"; o.unlink(missing_ok=True)
    r = subprocess.run(['/opt/elegoo-slicer/AppRun', '--load-settings', f'{m};{p}', '--load-filaments', f, '--slice', '0', '--export-3mf', str(o.resolve()), f'stl/{s}.stl'], capture_output=True, text=True, timeout=250)
    print(s, 'code', r.returncode, (r.stdout + r.stderr)[-400:] if r.returncode else '')
    if o.exists():
        z = zipfile.ZipFile(o); g = next(z.read(n).decode(errors='ignore') for n in z.namelist() if n.endswith('.gcode')).splitlines()
        print('  ', [l[2:] for l in g if re.search(r'estimated printing time|total filament used .g.|total layer number', l)][:3])
        print('  ', {c: l.split('=', 1)[1].strip() for c in VU for l in g if l.startswith(f'; {c} =')})
