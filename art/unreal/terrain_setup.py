"""Applique UNIQUEMENT le matériau de terrain triplanaire aux montagnes et sols en static meshes.

Tools > Execute Python Script... > ce fichier (après import_jjk_assets.py, niveau de la map ouvert).
Crée ou met à jour M_JJK_Terrain et son instance MI_JJK_Terrain, puis les pose sur tous les acteurs dont le mesh
s'appelle SM_ExtTerrain_* ou SM_Terrain_*. Rien d'autre n'est touché (eau, écume, brume, bâtiments, feuillage).
Les textures sont projetées en coordonnées monde sur trois axes : plus aucun étirement sur les pentes.
Réglages dans MI_JJK_Terrain : SlopeStart / SlopeSharpness (où commence la roche), MossStart, ForestPatches,
Tile_* (taille des tuiles en cm), RockTint, Tint, NormalStrength.
"""
import os
import sys

import unreal

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:   # certains lanceurs n'exposent pas __file__
    HERE = os.path.join(unreal.Paths.project_dir(), 'art', 'unreal')
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import importlib  # noqa: E402
import environment_setup as env  # noqa: E402  (n'exécute rien à l'import)
env = importlib.reload(env)      # prend la version du disque si le module était déjà chargé

mi = env.material_instance('MI_JJK_Terrain', env.terrain_material())
n = env.apply_terrain(mi)
unreal.log(f'[JJK] M_JJK_Terrain appliqué à {n} acteurs SM_ExtTerrain_* / SM_Terrain_*')
if n == 0:
    unreal.log_warning('[JJK] Aucun acteur SM_ExtTerrain_* / SM_Terrain_* dans le niveau ouvert.')
