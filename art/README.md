# Modèles 3D du village et de l'École d'exorcisme

Tous les modèles sont **créés de zéro par script** (Python + Blender, aucun pack d'assets) et exportés en **FBX prêts pour Unreal 5.7**.
Le catalogue complet, avec dimensions, nombre de triangles, résultat des contrôles et un aperçu de chaque modèle, est dans [`CATALOGUE.md`](./CATALOGUE.md).

## Ce qui est garanti sur chaque modèle

- **Fermé sur toutes ses faces** : chaque pièce (mur, poteau, tuile, marche, planche…) est un solide fermé. Arrières, dessous, intérieurs des toits, pignons et plafonds sont modélisés : on ne voit jamais le ciel entre un mur et un toit.
- **Rien ne flotte** : chaque pièce touche le sol ou une pièce qui le touche (toits posés sur les sablières par les chevrons, étages posés sur les murs du dessous, lanternes accrochées par une tige…). Un contrôle automatique le vérifie à chaque génération (colonne « Fermé / posé » du catalogue).
- **Matériaux crédibles, pas de plastique** : 44 matériaux PBR (dont 18 images peintes : rouleaux, peintures, calligraphies, talismans, noren, enseignes) (couleur, normal map, rugosité) générés de zéro : bois sombre, plancher, bois brut, bardeaux, crépi, tuiles ardoise et terre cuite, pierre moussue et propre, dallage, laque rouge, tatami, papier shoji, terre, métal, toile, corde, tissu indigo, tableau noir, céramique, craie, écorce. Le relief vient surtout de la vraie géométrie : tuiles rondes en rangées, colombages en saillie, chevrons sous les avant-toits, croisillons des shoji, blocs de pierre irréguliers.
- **Densité de texture constante** (UV en mètres) et fil du bois toujours dans le sens de la pièce.
- **Collisions** : volumes `UCX_` fournis pour les murs, planchers, toits, rampes lisses sur **tous** les escaliers (pas de tremblement de caméra), portes ≥ 150 × 220 cm, garde-corps et murets franchissables entre 80 et 150 cm (cf. `docs/MOVEMENT_SPEC.md`).

## Conventions

- 1 unité Unreal = 1 cm (le FBX est en mètres, l'import le convertit).
- **Pivot** : centre de l'emprise, au niveau du sol (Z = 0). Pour la pièce d'eau et les sous-sols, voir les notes ci-dessous.
- **Orientation** : façade / entrée principale vers **−X** (le sud de la map). Les ponts franchissent selon **Y** (est-ouest), comme le Pont Rouge de `MAP_SPEC.md`.
- Les fichiers `*_Furniture.fbx` contiennent le mobilier intérieur d'un bâtiment : ils se posent **au même endroit et avec la même rotation** que le bâtiment.

## Importer dans Unreal (projet NanosWorldADK, UE 5.7)

1. Récupérer le dossier `art/` du dépôt (branche de ce travail).
2. Dans l'éditeur : **Tools > Execute Python Script…** et choisir `art/unreal/import_jjk_assets.py`
   (le plugin *Python Editor Script Plugin* doit être activé).
3. Le script force l'importeur FBX classique (Interchange, actif par défaut depuis UE 5.5, ignore les collisions `UCX_`), puis importe les textures dans `/Game/JJK/Textures`, crée le matériau maître `M_JJK_Master` et une instance `MI_<Nom>` par matériau, importe tous les FBX dans `/Game/JJK/Meshes/<village|path|school|kit|props>` avec leurs collisions, active Nanite sur les gros modèles et branche les bons matériaux.
4. Glisser les modèles dans la map. Relancer le script après une régénération met tout à jour.
5. **Portes coulissantes** : une fois les bâtiments placés, lancer `art/unreal/place_doors.py`. Pour chaque bâtiment du niveau listé dans `art/doors/doors.json`, il pose les deux vantaux fermés dans chaque ouverture (`SM_Door_Shoji_*` pour les cloisons intérieures, `SM_Door_Wood_*` pour les portes extérieures), en *Movable*, attachés au bâtiment, rangés dans `JJK/Portes/<bâtiment>` et tagués `JJK_Door` et `JJK_DoorSlide=x,y,z` (course d'ouverture en cm, repère local : faire glisser le vantail de cette valeur pour ouvrir, les deux vantaux partent en sens opposés). Relancer le script après avoir déplacé un bâtiment remet les portes en place.

6. **Terrain, eau et feuillage** : lancer ensuite `art/unreal/environment_setup.py`. Il crée et branche :
   - `M_JJK_Landscape` sur tous les Landscape du niveau : herbe à deux échelles (plus de motif répété), couches peintes `Dirt`, `Forest`, `Gravel`, `Moss` et `Rock`, et **roche en projection triplanaire automatique sur les pentes** (plus de texture étirée sur les montagnes ; seuil réglable par `SlopeStart` / `SlopeSharpness` dans une instance), plus une variation de teinte à 40 m. Une seule fois, en mode **Landscape > Paint**, cliquer le **+** de chaque couche et choisir *Weight-Blended Layer (normal)* pour créer ses Layer Info, puis peindre (sans couche peinte, le terrain est en herbe avec roche sur les pentes).
   - `M_JJK_Terrain` et son instance `MI_JJK_Terrain` sur les terrains en **static meshes** (`SM_ExtTerrain_*`, `SM_Terrain_*`) : même rendu sans couches peintes, tout suit la pente (herbe et plaques de sol forestier sur le plat, mousse sur les pentes moyennes, roche triplanaire sur les fortes pentes). Pour n'appliquer que celui-là : `art/unreal/terrain_setup.py`.
   - `M_JJK_Water` (Single Layer Water : transparence selon la profondeur, réflexions, rides qui suivent `FlowDir`, écume au bord des rives et des rochers) sur nos plans d'eau `SM_Water_Plane_20m` ; `M_JJK_Waterfall` (nappe translucide, écume qui défile) sur nos cascades `SM_Water_Fall_A/B`. Seuls les meshes de `/Game/JJK/Meshes/nature/` sont touchés : l'écume, la brume et les cascades du blockout gardent leurs matériaux.
   - `M_JJK_Foliage` (masqué, deux faces, translucidité des feuilles, léger vent) : parent de toutes les instances `MI_Foliage_*` des arbres.
   Le script peut être relancé sans risque ; une réimportation garde le bon parent pour les instances d'eau et de feuillage. Les Water Bodies d'Epic gardent leur propre matériau (réglage `OVERRIDE_WATERBODY`).
7. **Rivière, canal et torrent** (plugin Water d'Epic, gratuit) : activer *Edit > Plugins > Water*, redémarrer, puis lancer `art/unreal/water_setup.py`. Il crée une Water Zone et trois `WaterBodyRiver` (`JJK_Riviere` 10 m, `JJK_Canal` 3 m, `JJK_Torrent` 5 m) le long des tracés de `MAP_SPEC.md` et de la spec du chemin, rangés dans `JJK/Eau`. Les tracés sont approximatifs : ajuster les points de spline au relief ; largeur, profondeur et vitesse se règlent par point dans *Water Spline Metadata*. Le plugin n'a pas de cascade : poser `SM_Water_Fall_A/B`.

Réglages utiles : instance `MI_Paper`, paramètre `EmissiveStrength` (0,15 par défaut) à monter la nuit pour faire luire lanternes et shoji ; paramètre `Tint` pour varier les teintes d'une maison à l'autre.

## Notes de placement

- **Village** (coordonnées `MAP_SPEC.md`, en cm) : auberge `(-300, 2400)`, stand de ramen `(900, 2100)`, étals `(1400, 1500)` et `(900, 900)`, Pont Rouge `(0, 0)`, passerelles `X ≈ -1500 / 300 / 2100` sur le canal, torii `(2600, 1450)`, sanctuaire `(4500, 2200, 700)`, annexe `(4600, 1100, 680)`, portique sud `(-2800, -700)`, maisons A/B/C à `(-900, -2700)`, `(800, -2700)`, `(2600, -2400)` (tourner de 90° pour qu'elles fassent face au canal), maisons en retrait : réutiliser A et B tournées.
- **École** : positions, pivots et dimensions de chaque bâtiment dans [`DIMENSIONS_ECOLE.md`](DIMENSIONS_ECOLE.md) (référence pour le blockout). Le bâtiment principal `SM_School_Main` est un temple sur pilotis de 54 × 78 m (6 niveaux de 4,2 m, 2 sous-sols) ; son mobilier est dans `SM_School_Main_Furniture` (même pivot).
- **Bassin** : poser l'eau (Water Body Custom ou plan d'eau) à Z = −0,3 m par rapport au pivot.
- **Décor** : les objets `SM_Decor_*` (rouleaux, peintures, paravents, commodes, autels, horloges…) ont la façade vers −X, dos au mur en X = 0 : les poser contre un mur pour habiller les maisons du village ou d'autres intérieurs. Les intérieurs de l'école en sont déjà garnis dans les `*_Furniture` (images tirées au hasard, chaque image au plus deux fois par pièce ou par couloir). Un contrôle automatique vérifie qu'aucun meuble ne bloque une porte.
- **Arbres** (`SM_Tree_*`, spec `map/forest/FOREST_AND_TREES_SPEC.md`) : pivot au pied, racines enfoncées de 30 cm ; tourner de 0 à 360° et mettre à l'échelle 0,85 à 1,25 (Foliage Mode : cocher *Random Yaw*, Scale 0,85–1,25, *Align to Normal* désactivé pour les arbres, activé pour fougères et rochers). Collision sur les troncs (et les grosses branches des chênes) seulement. Cèdres pour les forêts denses autour de l'école, érables rouges près des sanctuaires, pins inclinés sur les falaises, saules et bambous en bord de rivière.
- **Eau** : `SM_Water_Plane_20m` (surface à Z = 0, mettre à l'échelle en X/Y pour une rivière ou un bassin), `SM_Water_Fall_A/B` (cascades, la chute part vers +X, pied à Z = 0).
- **Arène** : `SM_School_ArenaMarkings` est un marquage à la chaux de 1 cm d'épaisseur à poser sur le sol du terrain d'entraînement.

## Régénérer ou modifier les modèles

```
pip install bpy==5.3.1 numpy pillow     # ou utiliser Blender 4.2+ : blender -b -P art/blender/build_all.py -- <noms>
cd art/blender
python3 build_all.py                    # tout : contrôle, FBX, aperçus, rapport
python3 build_all.py SM_Village_Inn     # un seul modèle
python3 make_catalogue.py               # met à jour CATALOGUE.md
```

- `kit/textures.py` : textures procédurales ; `kit/core.py` : solides fermés, UV, contrôle « fermé / posé » ;
  `kit/archi.py` : murs à colombages, fenêtres, toits tuilés (croupe, irimoya, pignon), escaliers, garde-corps, murs de pierre ;
  `kit/bio.py` : création Blender, collisions UCX, export FBX, rendus.
- `assets/village.py`, `assets/path.py`, `assets/school_main.py` (bâtiment principal), `assets/school_misc.py` (autres bâtiments), `assets/school_rooms.py` (aménagement des pièces), `assets/furniture.py`, `assets/props.py`, `assets/props_ext.py` (habillage extérieur), `assets/decor.py` (décor intérieur), `assets/doors.py` (vantaux coulissants) : un modèle = une fonction, les dimensions sont des constantes en tête de fonction.
