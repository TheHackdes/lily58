# Plan — Keycaps KLP Lamé pour le Lily58 de Bart

## Objectif
Équiper les 58 touches du Lily58 avec le bon modèle KLP Lamé à chaque position, avec une grande touche 1.5U pour ESPACE et ENTRÉE.

## Contexte vérifié
- Source : https://github.com/braindefender/KLP-Lame-Keycaps (CC BY-SA 4.0 : citer l'auteur en cas de partage ou de vente). Capuchons sans lettres.
- Clavier : Lily58 Pro, disposition Optimot ISO. Repos des doigts : `A I E U` à gauche, `T S R N` à droite.
- Taille : **« MX Size »** (18 × 18 mm). Les touches du PCB sont espacées de 19 mm environ ; en « Choc Size » (17,5 × 16,5 mm) il y aurait de grands jours.
- Mesuré sur les STL et le PCB : le capuchon 1.5U (27 × 18 mm) tient sur la touche de pouce intérieure, avec 1,5 mm de jour vers LOWER/RAISE et 2,1 mm vers la rangée du bas. **C'est la seule position où un 1.5U tient** : sur LOWER ou RAISE il touche les voisines.
- Cette touche est tournée de 30° sur le PCB. Le fichier `1.5U_Thumb_V` normal va dans ce sens. **Ne pas prendre `..._90deg`** : il se monterait en travers et toucherait les voisines.

### Inconnu : le type de switch
Le PCB accepte MX et Choc. Regarder la tige du switch :
- une croix **+** : `mx` (valable aussi pour Choc v2)
- deux fentes parallèles : `choc` (Choc v1)

## Principe de la disposition
| Zone | Modèle | Pourquoi |
|---|---|---|
| Lettres du repos | Saddle | plat, creusé devant et derrière : le doigt glisse vers les autres rangées |
| U et T | Saddle Homing | 3 points pour retrouver le repos sans regarder |
| Lettres au-dessus et en dessous | Saddle Tilted | inclinées vers le repos, bord bas du côté du doigt |
| Rangée du haut (ESC, symboles) | Normal Tilted | inclinée vers la main, bord différent : on sent qu'on a quitté les lettres |
| Colonnes extérieures (TAB, CTRL, SHIFT, @, ^) | Normal / Normal Tilted | même raison, pour l'auriculaire |
| Pouces 1U | Thumb | un seul bord creusé, côté utilisateur |
| ESPACE, ENTRÉE | 1.5U Thumb V | le pouce se pose dans la longueur, bout bas vers la paume |

## Disposition finale
```
NT = Normal Tilted   ST = Saddle Tilted   S = Saddle   H = Saddle Homing
N  = Normal          P  = Thumb           G = 1.5U Thumb V (grande)
^ = bord haut vers l'écran     v = bord haut vers toi (tourné de 180°)

GAUCHE                                          DROITE
ESC   «    »    "    -    +                *    /    =    (    )    $
NT^  NT^  NT^  NT^  NT^  NT^              NT^  NT^  NT^  NT^  NT^  NT^

TAB   à    J    O    é    B                F    D    L    '    Q    @
NT^  ST^  ST^  ST^  ST^  ST^              ST^  ST^  ST^  ST^  ST^  NT^

CTRL  A    I    E    U    ,                P    T    S    R    N    ^
N     S    S    S    H    S                S    H    S    S    S    N

SHIFT Y    è    .    W  RETARR  X      Z   G    C    M    H    V   SHIFT
NTv  STv  STv  STv  STv  STv    S      S  STv  STv  STv  STv  STv  NTv

          ALT  GUI  LOWER ESPACE        ENTRÉE RAISE RETARR GUI
           P    P    P     G              G     P     P     P
```
- Les Thumb : bord creusé vers toi.
- Les deux G : bout le plus bas vers la paume (en bas), bout haut vers l'écran.
- Si RETARR gauche devient K, le capuchon ne change pas.

## Quantités
| Fichier (`*` = `MX_Stem_MX_Size` ou `Choc_Stem_MX_Size`) | Nombre |
|---|---|
| `*_Normal_Tilted` | 16 |
| `*_Saddle_Tilted` | 20 |
| `*_Saddle` | 10 |
| `*_Saddle_Homing` | 2 |
| `*_Normal` | 2 |
| `*_Thumb` | 6 |
| `*_1.5U_Thumb_V` | 2 |
| **Total** | **58** |

Matière : environ 55 cm³, soit 70 g en PETG, sans supports ni ratés. Prévoir 2 Saddle Tilted et 1 grande en rechange.

---

## Tâche 1 — Déterminer la tige
Bart retire un capuchon ou un switch et regarde : croix = `mx`, deux fentes = `choc`. Ne rien imprimer avant cette réponse.

## Tâche 2 — Préparer les fichiers
Créer `~/Projects/lily58-keycaps/prepare.py` :
```python
#!/usr/bin/env python3
"""Télécharge les STL KLP Lamé du Lily58. Usage : python3 prepare.py mx|choc"""
import pathlib
import struct
import sys
import urllib.parse
import urllib.request

BASE = "https://raw.githubusercontent.com/braindefender/KLP-Lame-Keycaps/master/STL/"
TIGES = {"mx": "MX", "choc": "Choc"}
# modèle : (nombre, longueur mm, largeur mm)
JEU = {
    "Normal_Tilted": (16, 18, 18),
    "Saddle_Tilted": (20, 18, 18),
    "Saddle": (10, 18, 18),
    "Saddle_Homing": (2, 18, 18),
    "Normal": (2, 18, 18),
    "Thumb": (6, 18, 18),
    "1.5U_Thumb_V": (2, 27, 18),
}


def dimensions(stl):
    n = struct.unpack_from("<I", stl, 80)[0]
    assert len(stl) == 84 + 50 * n, "STL tronqué"
    pts = [struct.unpack_from("<3f", stl, 84 + 50 * i + 12 * s) for i in range(n) for s in (1, 2, 3)]
    return [max(p[a] for p in pts) - min(p[a] for p in pts) for a in range(3)]


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in TIGES:
        sys.exit(__doc__)
    tige = TIGES[sys.argv[1]]
    assert sum(n for n, *_ in JEU.values()) == 58
    dossier = pathlib.Path(__file__).parent / f"stl-{sys.argv[1]}"
    dossier.mkdir(exist_ok=True)
    for modele, (nombre, long, larg) in JEU.items():
        nom = f"{tige}_Stem_MX_Size_{modele}.stl"
        url = BASE + urllib.parse.quote(f"{tige} Stem + MX Size/{nom}")
        stl = urllib.request.urlopen(url, timeout=60).read()
        x, y, z = dimensions(stl)
        assert abs(x - long) < 0.1 and abs(y - larg) < 0.1, f"{nom} : {x:.1f} x {y:.1f}"
        (dossier / f"x{nombre:02d}_{nom}").write_bytes(stl)
        print(f"x{nombre:<3}{modele:<15}{x:5.1f} x {y:4.1f} x {z:4.1f} mm")
    print(f"58 touches, fichiers dans {dossier}")


if __name__ == "__main__":
    main()
```
Lancer (remplacer `mx` par `choc` selon la tâche 1) :
```bash
cd ~/Projects/lily58-keycaps && python3 prepare.py mx && ls stl-mx | wc -l
```
Attendu : 7 lignes, dont `x2  1.5U_Thumb_V    27.0 x 18.0 x  5.7 mm`, puis `58 touches, ...`, puis `7`.
```bash
git init -q && printf 'stl-*/\n' > .gitignore && git add prepare.py .gitignore && git commit -m "Jeu KLP Lamé pour Lily58"
```

## Tâche 3 — Imprimer un jeu d'essai de 7 capuchons
1 de chaque modèle. Réglages :
- **Résine** : recommandée par l'auteur, meilleure surface.
- **FDM** : buse 0,4, couches de 0,12 mm, 3 parois, PETG, capuchon incliné de 45 à 75° avec supports. À plat, on sent les couches sous le doigt.
- **Service** (JLC3DP ou autre) : envoyer les 7 fichiers, résine ou nylon.

Ne pas redimensionner les fichiers : la tige ne s'emboîterait plus.

## Tâche 4 — Valider l'essai sur le clavier
Monter sur la moitié gauche : Normal Tilted sur `-`, Saddle Tilted sur `é`, Homing sur `U`, Saddle sur `E`, Normal sur `CTRL`, Thumb sur `LOWER`, grande sur `ESPACE`.
1. Chaque capuchon entre sans forcer et ne tombe pas, clavier retourné. Ne jamais forcer : la tige du switch casse.
2. `ESPACE` et `LOWER` pressées ensemble : aucun frottement entre elles, ni contre le boîtier.
3. `sudo python3 ~/lily58_test_touches.py gauche` : les 7 touches passent en vert et remontent bien.
4. Aller-retour U → é → `-` les yeux fermés, 20 fois.

| Problème | Correction |
|---|---|
| Trop serré ou trop lâche | ajuster la compensation horizontale du trancheur par pas de 0,05 mm, pas l'échelle |
| Rangée du haut difficile à atteindre | y mettre `Normal` (plat) au lieu de `Normal Tilted` |
| Creux des Saddle désagréable | remplacer Saddle par Normal, Saddle Tilted par Normal Tilted, Homing par `Normal_Homing` |
| La grande touche frotte sur le boîtier | utiliser `Thumb` 1U à cet endroit |

## Tâche 5 — Imprimer et monter le jeu complet
Imprimer les 51 restants (quantité = préfixe `xNN` du fichier, moins 1), plus les rechanges. Monter en suivant le schéma, rangée par rangée. Tourner de 180° toute la rangée du bas (`v`), sauf X et Z.

## Validation finale
- 58 capuchons posés, aucun ne touche son voisin au repos.
- `sudo python3 ~/lily58_test_touches.py` : `Répondent : 58/58`.
- Yeux fermés, les deux index retrouvent U et T aux 3 points.

## Risques et choix
- La famille Saddle est une question de goût ; la tâche 4 sert à le savoir avant d'imprimer 58 pièces.
- Le jour de 1,5 mm vient du PCB et des STL. Le boîtier de Bart n'a pas été contrôlé : voir tâche 4, point 2.
- Pas de stabilisateur pour le 1.5U : le PCB n'en prévoit pas et cette taille s'en passe normalement.
- Le script n'a pas encore été exécuté ; les dimensions attendues ont été mesurées sur les vrais fichiers.
