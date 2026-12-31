# Case Lily58 : réglages d'impression

Même principe que les snaps des panneaux modulaires : un trou simple dans la plaque, un clip souple sur la cale.
Elegoo Centauri Carbon 2, buse 0,4, PLA (210 °C / 55 °C), profil `0.20mm Standard @Elegoo CC2 0.4 nozzle`.
**Enable support : non. Brim : non. Ne pas tourner les pièces** (la cale s'imprime couchée : c'est ce qui rend les bras solides).

| Pièce | Quantité | Couche | Wall loops | Top / bottom | Infill | Durée | Poids |
|---|---|---|---|---|---|---|---|
| `0_essai_switch` | 1 | **0,15** | 3 | 6 / 6 | 100 % Rectilinear | 3 min | 1 g |
| `0_essai_clip` | 1 | 0,20 | 4 | 4 / 4 | 100 % Rectilinear | 14 min | 4 g |
| `dessous` | 1 + 1 en miroir | 0,20 | 4 | 4 / 4 | 100 % Rectilinear | 58 min | 45 g |
| `dessus` | 1 + 1 en miroir | **0,15** | 3 | 6 / 6 | 100 % Rectilinear | 1 h 00 | 18 g |
| `cale_05deg` | 2 identiques | 0,20 | 4 | 4 / 4 | 25 % Gyroid | 27 min | 9 g |
| `cale_10deg` | 2 identiques | 0,20 | 4 | 4 / 4 | 25 % Gyroid | 37 min | 14 g |
| `cale_15deg` | 2 identiques | 0,20 | 4 | 4 / 4 | 25 % Gyroid | 47 min | 19 g |

Réglages choisis pour la solidité. Si les couches se décollent, monter la buse à 215-220 °C.

- Fichiers pour la moitié gauche. Miroir sur l'axe X pour la droite, **sauf les cales** : la même pièce va des deux côtés.
- Mettre : côté le plus haut de la cale vers l'autre moitié, appuyer jusqu'au clic. Retirer : tirer droit.

## Matériel, par moitié

5 entretoises M2 F-F de 6 mm, 10 vis M2 x 5 mm, 6 patins adhésifs plats (pas bombés) de **10 mm de diamètre x 3 mm d'épaisseur** : 4 sous la plaque, 2 sous la cale. Soit 12 pour le clavier complet (exemple : RS PRO 173-5951, 9,5 x 3,2 mm, sachet de 75).
Logements des patins : 10,5 mm de diamètre, 1 mm de profondeur, les patins dépassent donc de 2 mm. Autre taille : `PATIN_D` et `PATIN_P` dans `case.py`.
La plaque fait 4,2 mm, et 5,4 mm aux plots de vis, cachés sous le PCB.
Les têtes de vis se logent dans la plaque (2 mm de profondeur, 4,6 mm de diamètre).

## Régler le clip (`case.py`)

| Problème | Réglage |
|---|---|
| Trop dur à clipser | `CROCHET` 0,42 -> 0,32 |
| Jeu en hauteur | `PRE` 0,06 -> 0,12 |
| Jeu dans la longueur du trou | `JX` 0,12 -> 0,07 |

Puis relancer `case.py` et `verif.py`. Durées calculées par ElegooSlicer (`trancher.py`).
