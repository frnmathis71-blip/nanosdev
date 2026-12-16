"""Pose des portes coulissantes dans le niveau ouvert (Unreal Engine 5.7, éditeur, Python).

À lancer APRÈS import_jjk_assets.py, une fois les bâtiments placés dans le niveau :
  Tools > Execute Python Script... > ce fichier

Pour chaque acteur du niveau dont le mesh figure dans art/doors/doors.json, le script pose les deux vantaux
(SM_Door_Shoji_* pour les cloisons intérieures, SM_Door_Wood_* pour les portes extérieures) fermés dans
l'ouverture, en Movable, attachés au bâtiment et tagués :
  JJK_Door                        (tous les vantaux)
  JJK_DoorSlide=<x>,<y>,<z>       course d'ouverture en cm, repère du bâtiment (à appliquer en local)
Les vantaux déjà posés par une exécution précédente (tag JJK_Door, même parent) sont supprimés puis reposés :
relancer le script après avoir déplacé un bâtiment remet les portes en place.

Côté gameplay (nanos world / Lua) : faire glisser le vantail de slide_cm (local) pour l'ouvrir ; les deux vantaux
d'une même porte s'ouvrent en sens opposés.
"""
import json
import os

import unreal

ART = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ROOT = '/Game/JJK/Meshes/doors'

eal = unreal.EditorAssetLibrary
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def main():
    data = json.load(open(os.path.join(ART, 'doors', 'doors.json'), encoding='utf-8'))
    world_actors = actors_sub.get_all_level_actors()
    # nettoyage des vantaux posés précédemment
    old = [a for a in world_actors if a.actor_has_tag('JJK_Door')]
    for a in old:
        actors_sub.destroy_actor(a)
    meshes = {}
    placed = 0
    buildings = 0
    for a in actors_sub.get_all_level_actors():
        if not isinstance(a, unreal.StaticMeshActor):
            continue
        sm = a.static_mesh_component.static_mesh
        if not sm or sm.get_name() not in data:
            continue
        # uniquement les modèles importés (/Game/JJK) et visibles : les acteurs de blockout cachés qui portent le même
        # nom de mesh sont ignorés (sinon les portes sont posées deux fois)
        if not sm.get_path_name().startswith('/Game/JJK/'):
            continue
        if a.is_hidden_ed() or a.is_temporarily_hidden_in_editor() or a.get_editor_property('hidden'):
            continue
        buildings += 1
        bt = a.get_actor_transform()
        for row in data[sm.get_name()]:
            leaf = row['leaf']
            if leaf not in meshes:
                meshes[leaf] = eal.load_asset(f'{ROOT}/{leaf}')
                if not meshes[leaf]:
                    unreal.log_warning(f'[JJK] vantail manquant : {ROOT}/{leaf} (relancer import_jjk_assets.py)')
            if not meshes[leaf]:
                continue
            local = unreal.Transform(unreal.Vector(*row['loc_cm']), unreal.Rotator(0.0, 0.0, row['yaw']), unreal.Vector(1, 1, 1))
            world = local.multiply(bt)          # local puis bâtiment
            d = actors_sub.spawn_actor_from_class(unreal.StaticMeshActor, world.translation, world.rotation.rotator())
            d.set_actor_scale3d(world.scale3d)
            c = d.static_mesh_component
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_static_mesh(meshes[leaf])
            d.set_actor_label(f'{a.get_actor_label()}_{leaf}_{placed:04d}')
            d.set_folder_path(f'JJK/Portes/{a.get_actor_label()}')
            s = row['slide_cm']
            d.tags = [unreal.Name('JJK_Door'), unreal.Name(f'JJK_DoorSlide={s[0]},{s[1]},{s[2]}')]
            d.attach_to_actor(a, unreal.Name(''), unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                              unreal.AttachmentRule.KEEP_WORLD, False)
            placed += 1
    unreal.log(f'[JJK] portes : {placed} vantaux posés sur {buildings} bâtiments ({len(old)} anciens supprimés)')


main()
