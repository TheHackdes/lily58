<div align="center">

# Lily58

**Une case simple, fine, inclinée et modulaire pour le Lily58 Pro.**

À imprimer en 3D sans support, avec le firmware Vial et les capuchons qui vont avec.

![58 touches](https://img.shields.io/badge/touches-58-F07A35?style=flat-square)
![Vial](https://img.shields.io/badge/firmware-Vial-12473A?style=flat-square)
![RP2040](https://img.shields.io/badge/carte-Helios%20RP2040-4A515C?style=flat-square)
![Optimot](https://img.shields.io/badge/disposition-Optimot%20ISO-4A515C?style=flat-square)
![PLA sans support](https://img.shields.io/badge/impression-PLA%2C%20sans%20support-F07A35?style=flat-square)

<img src="docs/images/lily58-eclate.gif" width="820" alt="Vue éclatée animée du Lily58 : capuchons, switchs, plaque du dessus, PCB, plaque du dessous et cale se séparent puis se réassemblent">

<sub>Rendu 3D fait avec les STL de ce dépôt. Switchs, visserie et carte simplifiés.</sub>

[Imprimer](#imprimer-le-boîtier) · [Monter](#monter-une-moitié) · [Flasher](#flasher) · [Vial](#régler-les-touches-avec-vial) · [Fichiers](#dans-ce-dépôt) · [Modifier](#modifier-le-projet)

</div>

## La case

- **Simple** : deux plaques et une cale par moitié, sans murs ni support d'impression. Les vis sont noyées sous la plaque.
- **Fine** : 12,3 mm d'épaisseur sans switchs ni patins, avec le PCB visible sur la tranche.
- **Inclinée** : 5, 10 ou 15°, côté intérieur relevé.
- **Modulaire** : la cale se clipse et se retire sans outil. On change d'angle en changeant de cale, et la même va à gauche et à droite.

| | |
|---|---|
| **Impression** | 3 pièces par moitié, environ 2 h 25 et 72 g de PLA avec la cale de 5° |
| **Firmware** | Vial, 6 couches, touches modifiables dans le navigateur sans reflasher |
| **Capuchons** | CLP, inclinés à 7° et 14° selon la rangée |

## Imprimer le boîtier

Les fichiers sont pour la moitié **gauche**. Pour la droite, les mêmes en miroir sur l'axe **X** dans le trancheur, sauf la cale, identique des deux côtés.

| Pièce | Couche | Parois | Remplissage | Durée | Poids |
|---|---|---|---|---|---|
| [`dessus.stl`](boitier/stl/dessus.stl) | 0,15 mm | 3 | 100 % | 1 h 00 | 18 g |
| [`dessous.stl`](boitier/stl/dessous.stl) | 0,20 mm | 4 | 100 % | 58 min | 45 g |
| [`cale_05deg.stl`](boitier/stl/cale_05deg.stl) | 0,20 mm | 4 | 25 % | 27 min | 9 g |
| [`cale_10deg.stl`](boitier/stl/cale_10deg.stl) | 0,20 mm | 4 | 25 % | 37 min | 14 g |
| [`cale_15deg.stl`](boitier/stl/cale_15deg.stl) | 0,20 mm | 4 | 25 % | 47 min | 19 g |

Commencer par les deux essais : [`0_essai_switch.stl`](boitier/stl/0_essai_switch.stl) (3 min) pour les trous des switchs, [`0_essai_clip.stl`](boitier/stl/0_essai_clip.stl) (14 min) pour le clip de la cale. Durées pour une Elegoo Centauri Carbon 2, buse 0,4. Tous les réglages : [réglages d'impression](boitier/stl/README.md).

## Monter une moitié

**Matériel** : 5 entretoises M2 femelle-femelle de 6 mm, 10 vis M2 × 5 mm, 29 switchs MX, 6 patins antidérapants.

**Patins à acheter** : disques adhésifs **à dessus plat, pas bombé**, **10 mm de diamètre × 3 mm d'épaisseur**.

| | Par moitié | Clavier complet |
|---|---|---|
| Sous la plaque | 4 | 8 |
| Sous la cale | 2 | 4 |
| **Total** | **6** | **12** |

Prévoir 2 patins de plus par cale supplémentaire. Exemple : [RS PRO 173-5951](https://fr.rs-online.com/web/p/patins-antiderapants/1735951), plats, 9,5 × 3,2 mm, sachet de 75. Les logements font 10,5 mm de diamètre et 1 mm de profondeur : ne pas prendre plus large que 10 mm.

1. Visser les entretoises sous la plaque du dessus.
2. Clipser un switch dans chaque coin, puis enfoncer l'ensemble dans le PCB en soutenant les supports.
3. Visser la plaque du dessous, creux vers le PCB.
4. Poser le clavier à plat et enfoncer les autres switchs. Tester toutes les touches.
5. Coller les patins dans leurs logements : 4 sous la plaque, 2 sous la cale.
6. Clipser la cale, côté le plus haut vers l'autre moitié. Pour la retirer, tirer droit.

<div align="center">
<img src="docs/images/lily58-cale.gif" width="820" alt="Animation : la cale de 5 degrés se clipse sous la moitié droite, le clavier se pose incliné, puis la cale se retire">
</div>

## Flasher

> [!WARNING]
> Ne jamais brancher ni débrancher le câble TRRS quand le clavier est alimenté.

TRRS débranché, une moitié à la fois :

1. Brancher l'USB en maintenant **BOOT** : le lecteur `RPI-RP2` apparaît.
2. Y copier [`lily58_vial_gauche.uf2`](firmware/uf2/lily58_vial_gauche.uf2) ou [`lily58_vial_droite.uf2`](firmware/uf2/lily58_vial_droite.uf2), selon la moitié.
3. Une fois les deux moitiés flashées, relier le TRRS, **puis** l'USB à gauche.

LED bleue fixe côté USB : les deux moitiés communiquent.

## Régler les touches avec Vial

Sous Linux, autoriser d'abord le navigateur à accéder au clavier (une seule fois) :

```bash
sudo install -m 644 pc/59-vial-lily58.rules /etc/udev/rules.d/
sudo udevadm control --reload
```

Rebrancher le clavier, puis ouvrir [vial.rocks](https://vial.rocks) dans Chromium. Pour retrouver mes touches : **File > Load**, fichier [`disposition.vil`](firmware/vial/disposition.vil).

- **Garder l'USB à gauche** : les changements ne sont enregistrés que dans la moitié branchée.
- **Déverrouillage** : maintenir ESPACE + ENTRÉE.
- **Couche 3** : seulement avec LOWER + RAISE maintenus. `MO(3)` seul ne marche pas.
- **Noms affichés** : ceux du QWERTY, pas de l'Optimot.

Tester les 58 touches (coupe `keyd` pendant le test) :

```bash
sudo python3 outils/lily58_test_touches.py
```

## Dans ce dépôt

| Dossier | Contenu |
|---|---|
| [`boitier/`](boitier) | Modèle paramétrique en Python, STL et contrôles |
| [`firmware/`](firmware) | Firmwares prêts à flasher, keymap Vial, ancienne keymap QMK, outils de diagnostic TRRS |
| [`keycaps/`](keycaps) | Page `index.html` : quel capuchon CLP sur chaque touche |
| [`achats/`](achats) | Page `index.html` : liste d'achats, fichiers PCB et Gerbers |
| [`pc/`](pc) | Règle udev pour Vial, configuration `keyd` |
| [`outils/`](outils) | Test des touches |
| [`docs/`](docs) | Plans de travail, dernier test, sources des animations |

## Modifier le projet

<details>
<summary><b>Régénérer les STL</b></summary>

Les cotes sont en haut de `case.py`.

```bash
cd boitier
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python case.py && .venv/bin/python verif.py
```
</details>

<details>
<summary><b>Recompiler le firmware</b></summary>

Base : [vial-qmk](https://github.com/vial-kb/vial-qmk), commit `dd43959ae5c08d8a28d38a1acf7b04e86b14a344`. Copier `firmware/vial/` (sans `disposition.vil`) dans `keyboards/lily58/keymaps/guillaume/`, puis :

```bash
make lily58/rev1:guillaume:uf2-split-left   # ou uf2-split-right
```

Ancienne version et diagnostics : [qmk_firmware](https://github.com/qmk/qmk_firmware), commit `f5db962110615fd263c3ebf9f0402e7c2b08fbe4`.
</details>

<details>
<summary><b>Refaire les animations</b></summary>

Avec Blender 5, ffmpeg et l'environnement Python du boîtier :

```bash
docs/animation/rendre.sh
```
</details>

<details>
<summary><b>Réparation de la moitié gauche</b></summary>

Sur mon PCB, la piste DATA est coupée entre le jack TRRS et RX (GP1). Un fil relie la patte DATA du jack à RX, sous la carte. Il faut le plaquer contre le PCB avant de fermer.
</details>

## Crédits et licences

- [Lily58](https://github.com/kata0510/Lily58) de kata0510 : PCB et contours (MIT)
- [lily58-3d](https://github.com/serverwentdown/lily58-3d) de serverwentdown : principe du boîtier (MIT)
- [QMK](https://github.com/qmk/qmk_firmware) et [Vial](https://get.vial.today) : firmware (GPL-2.0 ou ultérieure)
- [CLP](https://github.com/vvhg1/clp-keycaps) de vvhg1 : capuchons (GPL-3.0). Leurs STL ne sont pas inclus.
