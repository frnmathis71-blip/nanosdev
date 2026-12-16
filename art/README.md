# Modèles 3D du village et de l'École d'exorcisme

Tous les modèles sont **créés de zéro par script** (Python + Blender, aucun pack d'assets) et exportés en **FBX prêts pour Unreal 5.7**.
Le catalogue complet, avec dimensions, nombre de triangles, résultat des contrôles et un aperçu de chaque modèle, est dans [`CATALOGUE.md`](./CATALOGUE.md).

## Ce qui est garanti sur chaque modèle

- **Fermé sur toutes ses faces** : chaque pièce (mur, poteau, tuile, marche, planche…) est un solide fermé. Arrières, dessous, intérieurs des toits, pignons et plafonds sont modélisés : on ne voit jamais le ciel entre un mur et un toit.
- **Rien ne flotte** : chaque pièce touche le sol ou une pièce qui le touche (toits posés sur les sablières par les chevrons, étages posés sur les murs du dessous, lanternes accrochées par une tige…). Un contrôle automatique le vérifie à chaque génération (colonne « Fermé / posé » du catalogue).
- **Matériaux crédibles, pas de plastique** : 23 matériaux PBR (couleur, normal map, rugosité) générés de zéro : bois sombre, plancher, bois brut, bardeaux, crépi, tuiles ardoise et terre cuite, pierre moussue et propre, dallage, laque rouge, tatami, papier shoji, terre, métal, toile, corde, tissu indigo, tableau noir, céramique, craie, écorce. Le relief vient surtout de la vraie géométrie : tuiles rondes en rangées, colombages en saillie, chevrons sous les avant-toits, croisillons des shoji, blocs de pierre irréguliers.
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
3. Le script importe les textures dans `/Game/JJK/Textures`, crée le matériau maître `M_JJK_Master` et une instance `MI_<Nom>` par matériau, importe tous les FBX dans `/Game/JJK/Meshes/<village|path|school|kit|props>` avec leurs collisions, active Nanite sur les gros modèles et branche les bons matériaux.
4. Glisser les modèles dans la map. Relancer le script après une régénération met tout à jour.

Réglages utiles : instance `MI_Paper`, paramètre `EmissiveStrength` (0,15 par défaut) à monter la nuit pour faire luire lanternes et shoji ; paramètre `Tint` pour varier les teintes d'une maison à l'autre.

## Notes de placement

- **Village** (coordonnées `MAP_SPEC.md`, en cm) : auberge `(-300, 2400)`, stand de ramen `(900, 2100)`, étals `(1400, 1500)` et `(900, 900)`, Pont Rouge `(0, 0)`, passerelles `X ≈ -1500 / 300 / 2100` sur le canal, torii `(2600, 1450)`, sanctuaire `(4500, 2200, 700)`, annexe `(4600, 1100, 680)`, portique sud `(-2800, -700)`, maisons A/B/C à `(-900, -2700)`, `(800, -2700)`, `(2600, -2400)` (tourner de 90° pour qu'elles fassent face au canal), maisons en retrait : réutiliser A et B tournées.
- **Grand Hall** : emprise totale 63 × 78 m (socle) + escalier monumental de 28 m vers le sud ; plancher du niveau 1 à **13,2 m**, niveaux 2 et 3 à 18,7 et 24,2 m, faîtage ≈ 42 m. Le prévoir sur une terrasse plane d'au moins 100 × 90 m.
- **Sous-sols** (`SM_School_Underground`) : pivot au centre du pavillon d'accès, au sol. Le réseau est enterré (sol à −6 m, couverture à −2,4 m) et s'étend sur ~50 m vers +X : creuser un trou dans le Landscape au droit du pavillon (*Landscape Hole* / visibilité) et garder le terrain au-dessus du reste.
- **Bassin** : poser l'eau (Water Body Custom ou plan d'eau) à Z = −0,3 m par rapport au pivot.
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
- `assets/village.py`, `assets/path.py`, `assets/school_main.py` (Grand Hall), `assets/school_misc.py`, `assets/school_under.py`, `assets/furniture.py`, `assets/props.py` : un modèle = une fonction, les dimensions sont des constantes en tête de fonction.
