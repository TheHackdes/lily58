#!/usr/bin/env python3
"""base.conf + macros.txt -> default.conf (texte traduit en positions de touches via le fichier xkb Optimot)."""
import ctypes, os, re, subprocess, sys
D = os.path.dirname(os.path.realpath(__file__))
XKB = os.path.expanduser("~/.config/xkb/optimot/optimot_iso_18_pc.xkb")
N = {"TLDE": "grave", "BKSL": "backslash", "LSGT": "102nd", "SPCE": "space"}
def row(p, names): N.update({f"{p}{i:02}": n for i, n in enumerate(names.split(), 1)})
row("AE", "1 2 3 4 5 6 7 8 9 0 minus equal")
row("AD", "q w e r t y u i o p leftbrace rightbrace")
row("AC", "a s d f g h j k l semicolon apostrophe")
row("AB", "z x c v b n m comma dot slash")
x = ctypes.CDLL("libxkbcommon.so.0")
def char(sym):
    k = x.xkb_keysym_from_name(sym.encode(), 0)
    return chr(c) if (c := x.xkb_keysym_to_utf32(k)) >= 32 else None
C = {"\n": "enter", "\t": "tab"}; base = {}
levels = {}; S = {}
for m in re.finditer(r"key <(\w+)> \{[^\[]*\[group1\][^\[]*\[([^\]]*)\]", open(XKB).read()):
    if m[1] in N: levels[N[m[1]]] = [s.strip() for s in m[2].split(",")]
for lvl, pre in enumerate(("", "S-", "G-")):
    for key, syms in levels.items():
        S.setdefault(x.xkb_keysym_from_name(syms[lvl].encode(), 0), pre + key)
        c = char(syms[lvl])
        if c:
            C.setdefault(c, pre + key)
            if lvl == 0: base.setdefault(c, key)
# caracteres sans touche directe (~, ^, e circonflexe...) : touche morte + touche, via ~/.XCompose
for a, b, c in re.findall(r'^<(dead_\w+)> <(\w+)> :\s+"(.)"', subprocess.run(["xkbcli", "compile-compose"], capture_output=True, text=True).stdout, re.M):
    ka, kb = (S.get(x.xkb_keysym_from_name(v.encode(), 0)) for v in (a, b))
    if ka and kb: C.setdefault(c, f"{ka} {kb}")
def die(n, msg): sys.exit(f"macros.txt ligne {n} : {msg}")
out, seen = [], set()
for n, line in enumerate(open(f"{D}/macros.txt", encoding="utf-8"), 1):
    line = line.strip()
    if not line or line.startswith("#"): continue
    m = re.fullmatch(r'(\S)\s*=\s*"(.+)"', line)
    if not m: die(n, 'format attendu : touche = "texte"')
    t, txt = m[1], m[2].replace("\\n", "\n").replace("\\t", "\t")
    if t not in base: die(n, f"touche {t!r} non utilisable")
    if t in seen: die(n, f"touche {t!r} deja prise")
    bad = [c for c in txt if c not in C]
    if bad: die(n, f"caractere(s) introuvable(s) en Optimot : {bad}")
    seen.add(t)
    out.append(f"# {t} = {line.split('=', 1)[1].strip()}\n{base[t]} = macro({' '.join(C[c] for c in txt)})")
conf = "# GENERE par build.py : modifier base.conf ou macros.txt\n" + open(f"{D}/base.conf").read().rstrip() + "\n\n[macros:A]\nesc = noop\n" + "\n".join(out) + "\n"
open(f"{D}/default.conf", "w").write(conf)
print(f"{len(out)} macros")
