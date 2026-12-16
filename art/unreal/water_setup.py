"""Eau du village avec le plugin Water d'Epic (Unreal Engine 5.7, éditeur, Python).

Prérequis (une seule fois) : Edit > Plugins > cocher « Water » (et « Water Extras » pour les exemples), redémarrer l'éditeur.
Puis : Tools > Execute Python Script... > ce fichier, avec le niveau de la map ouvert.

Ce que fait le script (relançable : il supprime d'abord les Water Bodies qu'il a créés, tag JJK_Water) :
 - une Water Zone qui couvre la map si le niveau n'en a pas ;
 - WaterBodyRiver « JJK_Riviere » : rivière principale (MAP_SPEC §4.1), du nord au sud-est sous le Pont Rouge,
   10 m de large, surface à Z = -180 cm ;
 - WaterBodyRiver « JJK_Canal » : canal ouest (§4.2), 3 m de large, 80 cm de fond ;
 - WaterBodyRiver « JJK_Torrent » : torrent de montagne sous le pont de pierre (SCHOOL_AND_PATH_SPEC), 5 m de large,
   plus rapide, qui rejoint la rivière en aval.
Les tracés suivent les coordonnées des specs : ils sont approximatifs. Ajuster ensuite les points de spline au relief
(sélectionner le Water Body, déplacer les points ; largeur, profondeur et vitesse se règlent point par point dans
Details > Water Spline Metadata). Le plugin creuse lui-même le lit dans le Landscape (Terrain Carving).

Matériau : celui d'Epic par défaut (transparence, réfraction, écume, vagues). Les plans d'eau statiques SM_Water_*
et les cascades gardent les matériaux JJK posés par environment_setup.py.
Cascade : le plugin n'en fournit pas ; poser SM_Water_Fall_A ou B (nom contenant « cascade ») au pied de la falaise.
"""
import unreal

TAG = 'JJK_Water'
LOG = []

# (label, largeur cm, profondeur cm, vitesse cm/s, points (X, Y, Z) en cm, repère MAP_SPEC : +X nord, +Y est)
BODIES = [
    ('JJK_Riviere', 1000, 250, 90, [
        (7000, 500, -150), (4500, 350, -165), (2200, -150, -175), (0, 0, -180),
        (-1800, 600, -185), (-3600, 1400, -195), (-6000, 2300, -220)]),
    ('JJK_Canal', 300, 80, 50, [
        (3300, -300, -165), (2800, -1500, -170), (1200, -1800, -175), (-1500, -2000, -180),
        (-3500, -2200, -185), (-5200, -1600, -195)]),
    ('JJK_Torrent', 500, 120, 220, [
        (600, 6200, 450), (-400, 5300, 150), (-1100, 4800, -80), (-1900, 3800, -150),
        (-2800, 2600, -180), (-3500, 1550, -195)]),
]
ZONE_EXTENT = (24000.0, 24000.0)   # cm, centrée sur le Pont Rouge


def log(msg):
    LOG.append(msg)
    unreal.log(f'[JJK] {msg}')


def try_set(obj, prop, value):
    try:
        obj.set_editor_property(prop, value)
        return True
    except Exception as e:  # noqa: BLE001
        log(f'  (réglage {prop} ignoré : {e})')
        return False


def main():
    if not hasattr(unreal, 'WaterBodyRiver'):
        unreal.log_error('[JJK] Plugin Water inactif : Edit > Plugins > Water, cocher, redémarrer l\'éditeur, relancer.')
        return
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = eas.get_all_level_actors()
    old = [a for a in actors if TAG in [str(t) for t in a.tags]]
    for a in old:
        eas.destroy_actor(a)
    if old:
        log(f'{len(old)} anciens Water Bodies JJK supprimés')

    if not any(a.get_class().get_name() == 'WaterZone' for a in eas.get_all_level_actors()):
        z = eas.spawn_actor_from_class(unreal.WaterZone, unreal.Vector(0, 0, 0))
        z.set_actor_label('JJK_WaterZone')
        try_set(z, 'zone_extent', unreal.Vector2D(*ZONE_EXTENT))
        z.tags = [unreal.Name(TAG)]
        log('Water Zone créée')

    for label, width, depth, vel, pts in BODIES:
        a = eas.spawn_actor_from_class(unreal.WaterBodyRiver, unreal.Vector(*pts[0]))
        a.set_actor_label(label)
        a.tags = [unreal.Name(TAG)]
        a.set_folder_path(unreal.Name('JJK/Eau'))
        sp = a.get_water_spline()
        dflt = None
        try:
            dflt = sp.get_editor_property('water_spline_defaults')
            dflt.set_editor_property('default_width', float(width))
            dflt.set_editor_property('default_depth', float(depth))
            dflt.set_editor_property('default_velocity', float(vel))
            try_set(sp, 'water_spline_defaults', dflt)
        except Exception as e:  # noqa: BLE001
            log(f'  {label} : largeur et profondeur par défaut non réglables ({e}), à régler dans Details')
        sp.set_spline_points([unreal.Vector(*p) for p in pts], unreal.SplineCoordinateSpace.WORLD, True)
        try:
            sp.k2_synchronize_and_broadcast_data_change()   # métadonnées des nouveaux points + reconstruction
        except Exception:  # noqa: BLE001
            if dflt is not None:
                try_set(sp, 'water_spline_defaults', dflt)
        a.set_actor_location(unreal.Vector(*pts[0]), False, False)
        log(f'{label} : {len(pts)} points, {width / 100:g} m de large, {depth / 100:g} m de fond')
    unreal.log('[JJK] ' + ' | '.join(LOG))


main()
