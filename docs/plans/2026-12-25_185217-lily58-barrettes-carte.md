# Lily58 : ajouter les barrettes 1×12 de la carte

## Goal

Ajouter à la page d'achats les 4 barrettes de 12 broches qui relient les 2 cartes aux 2 PCB, et agrandir les trous des Gerbers pour qu'elles y entrent.

## Current context / assumptions

Projet : `/home/thehackdes/Projects/lily58-achat/` (git local, branche `master`, aucun push). Arbre propre au commit `2484a7b`.

| Fichier | Rôle |
|---|---|
| `bom.json` | seule source des articles et des prix |
| `calc.js` | calcul des totaux (ne change pas ici) |
| `template.html` | page ; `build.py` y injecte `calc.js` et `bom.json` |
| `index.html` | **généré**, ne jamais l'éditer à la main |
| `make_gerbers.py` | exporte `gerbers/*.zip` depuis `hardware/*.kicad_pcb` |

Champ `role` d'un article : clé de sa case à cocher. Deux articles de même `role` se cochent ensemble. Sans `role`, la clé est l'`id`.

### Faits vérifiés le 25/12/2026

- **Quantité.** L'empreinte `ProMicro_rev2` a 48 trous car le PCB est réversible. Une carte en utilise 24, soit 2 barrettes de 12. Pour 2 cartes : **4 barrettes**.
- **Scénario LCSC.** `C2840012` (XFCN PZ254V-11-12P), 1×12, pas 2,54 mm, 29 535 en stock, minimum 5, 0,0822 $ pièce. Même catégorie douanière que le jack (`8536.69`), donc pas de frais en plus.
- **Scénario kit UE.** Les barrettes sont **offertes** avec le Frood : option « Include Standard Header Pins » à 0 € sur sa fiche. La photo de l'option montre 2 barrettes de 12 et une de 5 par carte. La case n'est pas cochée par défaut.
- **Trous trop petits dans nos Gerbers.** La fiche technique de `C2840012` indique une broche carrée de 0,64 mm (0,905 mm en diagonale) et un trou conseillé de 1,02 mm. Le PCB d'origine a des trous de 0,8128 mm, prévus pour des broches à ressort. Le guide de montage dit d'ailleurs de ne pas utiliser la barrette fournie avec la carte.
- **Agrandir à 1,0 mm est faisable.** Tolérance JLCPCB +0,13/−0,08 mm, donc 0,92 mm au pire, plus que 0,905 mm. Distance minimale entre deux trous : 0,77 mm (JLCPCB demande 0,45 mm).
- **13 trous sur la carte Keycapsss.** La carte KC10264 du scénario LCSC a 13 trous par côté, contre 12 sur le PCB. La rangée en trop est celle du côté USB, marquée `10` et `11`. Elle doit rester vide, sinon toute la carte est décalée d'un cran.

### Hypothèse retenue

« Les pins » = barrettes mâles droites, soudées. Une carte démontable demanderait des supports et des broches fines : voir les questions ouvertes.

## Architecture / proposed approach

Deux lignes dans `bom.json` : une payante pour le scénario LCSC, une à 0 € pour le kit UE. Une fonction dans `make_gerbers.py` porte les trous de 0,813 mm à 1,0 mm au moment de l'export ; le fichier KiCad d'origine reste intact. Trois consignes de montage sont ajoutées dans `template.html`.

La ligne à 0 € reçoit `"role": "mcu"` : elle se décoche avec le contrôleur. Sans cela, elle pourrait rester seule cochée et faire payer le port de 42. Keebs pour un article offert.

## Step-by-step tasks

Toutes les commandes partent de :

```bash
cd ~/Projects/lily58-achat
```

### Tâche 1 : tests des barrettes (doivent échouer)

Dans `tests/test_bom.py`, insérer ce bloc juste **avant** la ligne `    def test_no_missing_price(self):` :

```python
    def test_controller_pins(self):
        # 2 rangées de 12 par carte, 2 cartes
        strips = 2 * 2 * footprints("ProMicro_rev2")
        self.assertEqual(strips, 4)
        for item_id, scenario in (("pins", "lcsc"), ("pins-ue", "ue")):
            item = self.items[item_id]
            self.assertEqual(item["need"], strips, item_id)
            self.assertGreaterEqual(item["qty"], strips, item_id)
            self.assertEqual(item["scenarios"], [scenario])

    def test_free_pins_follow_the_controller(self):
        self.assertEqual(self.items["pins-ue"]["price"], 0)
        self.assertEqual(self.items["pins-ue"]["role"], self.items["mcu-ue"]["role"])

```

Vérifier l'échec :

```bash
python3 -m unittest tests.test_bom 2>&1 | grep -E "^(ERROR|FAIL|KeyError|FAILED)"
```

Attendu : deux `ERROR`, avec `KeyError: 'pins'` et `KeyError: 'pins-ue'`, puis `FAILED (errors=2)`.

### Tâche 2 : ajouter les deux articles

Lancer une seule fois :

```bash
python3 - <<'E'
import json
from pathlib import Path

path = Path("bom.json")
data = json.loads(path.read_text())
items = data["items"]


def insert_after(item_id, new):
    assert all(i["id"] != new["id"] for i in items), new["id"] + " existe déjà"
    items.insert([i["id"] for i in items].index(item_id) + 1, new)


insert_after("reset", {
    "id": "pins", "vendor": "lcsc", "lcsc": "C2840012",
    "name": "Barrette mâle 1×12 pour la carte",
    "ref": "PZ254V-11-12P C2840012",
    "url": "https://www.lcsc.com/product-detail/C2840012.html",
    "need": 4, "qty": 5, "price": 0.0822, "currency": "USD", "group": "8536.69",
    "scenarios": ["lcsc"], "verified": True,
    "note": "2 par carte, minimum 5",
})
insert_after("mcu-ue", {
    "id": "pins-ue", "vendor": "k42",
    "name": "Barrette mâle 1×12 pour la carte",
    "ref": "Offerte avec le Frood",
    "url": "https://42keebs.eu/shop/parts/controllers/frood-rp2040-pro-micro-controller/",
    "need": 4, "qty": 4, "price": 0, "currency": "EUR",
    "scenarios": ["ue"], "verified": True,
    "note": "2 par carte. Cocher « Include Standard Header Pins » sur la fiche",
    "role": "mcu",
})
path.write_text(json.dumps(data, ensure_ascii=False, indent=2))
E
python3 -m unittest tests.test_bom 2>&1 | tail -1
```

Attendu : `OK`.

Contrôler les totaux :

```bash
node -e "
const {compute}=require('./calc.js'), d=require('./bom.json');
for (const scenario of ['lcsc','ue']) console.log(scenario, compute(d,{scenario,case:'sine',printMode:'filament',switches:'tactile',oled:false,shipping:{}}).total.toFixed(2));"
```

Attendu : `lcsc 147.04` (avant : 146,58) et `ue 173.23` (inchangé).

Commit :

```bash
N=$(git log -1 --format=%an); E=$(git log -1 --format=%ae)
python3 build.py
git add bom.json index.html tests/test_bom.py
git -c user.name="$N" -c user.email="$E" commit -qm "Barrettes 1x12 pour les cartes"
```

L'identité est reprise du commit précédent, car git n'a pas d'identité globale sur cette machine. Ne pas modifier la configuration git.

### Tâche 3 : tests des perçages (doivent échouer)

Créer `tests/test_gerbers.py` :

```python
import re
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

PIN_DIAGONAL = 0.64 * 2 ** 0.5  # broche carrée de 0,64 mm
JLC_MINUS = 0.08  # tolérance basse d'un trou métallisé


def drill_file():
    with zipfile.ZipFile(ROOT / "gerbers" / "Lily58_Pro.zip") as archive:
        return archive.read("Lily58_Pro.drl").decode()


class DrillTest(unittest.TestCase):
    def test_only_header_holes_are_widened(self):
        from make_gerbers import widen_header_holes
        self.assertEqual(widen_header_holes("T1C0.300\nT4C0.813\nT5C1.000\n"),
                         "T1C0.300\nT4C1.000\nT5C1.000\n")

    def test_square_pins_fit_in_exported_board(self):
        text = drill_file()
        size = float(re.search(r"^T4C([\d.]+)$", text, re.M).group(1))
        self.assertGreater(size - JLC_MINUS, PIN_DIAGONAL)
        holes = re.search(r"^T4\n((?:X.*\n)+)", text, re.M).group(1).splitlines()
        self.assertEqual(len(holes), 58)  # 48 carte, 4 OLED, 6 divers


if __name__ == "__main__":
    unittest.main()
```

Vérifier l'échec :

```bash
python3 -m unittest tests.test_gerbers 2>&1 | grep -E "^(ERROR|FAIL|ImportError|AssertionError|FAILED)"
```

Attendu : une `ImportError` sur `widen_header_holes`, une `AssertionError` (`0.733 not greater than 0.905...`), puis `FAILED (failures=1, errors=1)`.

### Tâche 4 : agrandir les trous à l'export

Dans `make_gerbers.py`, insérer juste **avant** `def export(board):` :

```python
def widen_header_holes(text):
    """Porte les trous de 0,81 mm à 1,0 mm : une broche carrée de 0,64 mm fait 0,905 mm en diagonale."""
    return re.sub(r"^(T\d+)C0\.813$", r"\1C1.000", text, flags=re.M)


```

Puis remplacer :

```python
        drill.write_text(drop_micro_holes(drill.read_text()))
```

par :

```python
        drill.write_text(widen_header_holes(drop_micro_holes(drill.read_text())))
```

Régénérer et vérifier :

```bash
python3 make_gerbers.py
unzip -p gerbers/Lily58_Pro.zip '*.drl' | grep -E '^T[0-9]+C' | tr '\n' ' '; echo
python3 -m unittest tests.test_gerbers 2>&1 | tail -1
```

Attendu :

```
Lily58_Pro.zip 11 fichiers
Lily58_Pro_TOP.zip 11 fichiers
T1C0.300 T2C0.400 T3C0.500 T4C1.000 T5C1.000 T6C1.300 T7C2.400 T8C4.700 T10C1.200 T11C1.700 T12C1.900 T13C3.000 T14C4.000
OK
```

T4 et T5 ont désormais le même diamètre : c'est valide. Ne pas les fusionner.

```bash
N=$(git log -1 --format=%an); E=$(git log -1 --format=%ae)
git add make_gerbers.py gerbers tests/test_gerbers.py
git -c user.name="$N" -c user.email="$E" commit -qm "Trous de 1,0 mm pour les barrettes de la carte"
```

### Tâche 5 : consignes dans la page

Dans `template.html`, section « Avant de commander », insérer juste **avant** la ligne qui commence par `    <li>Ne jamais brancher ou débrancher le câble TRRS` :

```html
    <li>Barrettes de la carte : les souder dans les trous encadrés sur le PCB. Le cadre n'est pas du même côté à gauche et à droite (<a href="https://github.com/kata0510/Lily58/blob/master/Pro/Doc/buildguide_en.md#install-pro-micro">guide de montage</a>).</li>
    <li>Carte Keycapsss RP2040 : elle a 13 trous par côté, le PCB en a 12. Laisser vide la rangée côté USB, marquée 10 et 11.</li>
    <li>PCB du scénario LCSC : les fichiers du dossier gerbers ont des trous agrandis à 1,0 mm pour ces barrettes. Ils ne conviennent plus aux broches à ressort (con-through).</li>
```

Ne rien changer d'autre : ni CSS, ni nouvelle carte, ni nouveau réglage.

```bash
python3 build.py
grep -c "13 trous par côté" index.html
grep -c "C2840012" index.html
python3 -m unittest discover -s tests 2>&1 | tail -3
node --test tests/calc.test.js 2>&1 | grep -E "^. (pass|fail) "
```

Attendu : `1`, `1`, puis `Ran 9 tests` et `OK`, puis `pass 12` et `fail 0`.

### Tâche 6 : contrôle dans le navigateur, puis commit

Ouvrir `file:///home/thehackdes/Projects/lily58-achat/index.html`, vider les choix mémorisés (`localStorage.clear()` dans la console) et recharger.

1. Total affiché : `147,04 €` pour LCSC et `173,23 €` pour le kit UE.
2. Bloc LCSC : ligne « Barrette mâle 1×12 pour la carte », quantité 5, TTC `0,46 €`.
3. Décocher cette ligne : le total LCSC revient à `146,58 €`.
4. Onglet « Kit UE » : la même ligne affiche `0,00 €`.
5. Décocher « Contrôleur Frood RP2040 » : la ligne des barrettes se décoche aussi.
6. En largeur 390 px, `document.documentElement.scrollWidth` vaut `390`.
7. Aucune erreur dans la console. Vider de nouveau `localStorage`.

```bash
N=$(git log -1 --format=%an); E=$(git log -1 --format=%ae)
git add template.html index.html
git -c user.name="$N" -c user.email="$E" commit -qm "Consignes de montage des barrettes"
git status --short | wc -l
```

Attendu : `0`. Ne pas pousser.

## Tests / validation

| Vérification | Commande | Attendu |
|---|---|---|
| Articles, perçages, page | `python3 -m unittest discover -s tests` | 9 tests, `OK` |
| Calculs | `node --test tests/calc.test.js` | 12 réussis, 0 échec |
| Stock et prix LCSC | `python3 refresh.py` | une ligne `C2840012`, pas de `STOCK INSUFFISANT` |

`refresh.py` réécrit les prix dans `bom.json`. Si un prix a bougé, relancer `build.py` ; les totaux attendus plus haut peuvent alors changer de quelques centimes.

## Risks, tradeoffs, and open questions

- **PCB jamais fabriqué avec ces trous.** Le calcul est bon, mais aucun exemplaire n'a été testé. Contrôler l'aperçu JLCPCB avant de payer.
- **Anneau de cuivre plus fin.** 0,26 mm sur les trous de la carte, 0,20 mm sur ceux de l'OLED. JLCPCB conseille 0,25 mm et refuse sous 0,18 mm. L'OLED utilise les mêmes broches carrées, donc ses trous doivent aussi être agrandis.
- **PCB du kit UE.** Le diamètre de ses trous n'est pas publié. 42. Keebs propose ces barrettes avec le Frood, mais l'ajustement sur ce PCB n'est pas vérifié. À essayer avant de souder.
- **Barrettes sans doute déjà fournies par Keycapsss.** La photo de la carte KC10264 en montre, avec 13 broches, mais le texte ne les promet pas. On achète donc celles de LCSC, pour 0,46 €.
- **Question ouverte : carte soudée ou démontable ?** Le plan retient soudée. En démontable, 42. Keebs vend un lot de supports et broches fines à 4,80 € par carte (« Medium Profile Sockets + Pins (25) »), soit 9,60 € pour les deux. Il faudrait alors un réglage « Carte : soudée / démontable » et un équivalent côté LCSC, non cherché ici.
