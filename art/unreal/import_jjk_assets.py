"""Import des modèles du village et de l'école dans Unreal Engine 5.7 (éditeur, Python).

Dans l'éditeur : Tools > Execute Python Script... > ce fichier
(ou, console Python : exec(open(r"C:/.../art/unreal/import_jjk_assets.py").read())).

Ce que fait le script :
 1. importe les textures art/textures/*.png dans /Game/JJK/Textures (normal maps et rugosité en linéaire) ;
 2. crée le matériau maître /Game/JJK/Materials/M_JJK_Master (BaseColor, Normal, Roughness, teinte, émissif) ;
 3. crée une instance MI_<Nom> par matériau (bois, pierre, tuiles, crépi, tatami, papier…) ;
 4. importe tous les FBX de art/fbx/** dans /Game/JJK/Meshes/<groupe>/ (collisions UCX incluses, Nanite activé
    sur les gros bâtiments) et branche les instances de matériau sur les emplacements M_<Nom>.
Relancer le script met à jour les assets existants (réimport).
"""
import glob
import os

import unreal

ART = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ROOT = '/Game/JJK'
NANITE_MIN_TRIS = 20000

at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def import_textures():
    tasks = []
    for p in sorted(glob.glob(os.path.join(ART, 'textures', 'T_*.png'))):
        t = unreal.AssetImportTask()
        t.filename = p
        t.destination_path = ROOT + '/Textures'
        t.automated = True
        t.replace_existing = True
        t.save = False
        tasks.append(t)
    at.import_asset_tasks(tasks)
    for p in glob.glob(os.path.join(ART, 'textures', 'T_*.png')):
        name = os.path.splitext(os.path.basename(p))[0]
        tex = eal.load_asset(f'{ROOT}/Textures/{name}')
        if not tex:
            continue
        if name.endswith('_N'):
            tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property('srgb', False)
        elif name.endswith('_R'):
            tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_GRAYSCALE)
            tex.set_editor_property('srgb', False)
        eal.save_loaded_asset(tex)


def master_material():
    path = ROOT + '/Materials/M_JJK_Master'
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    mat = at.create_asset('M_JJK_Master', ROOT + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    bc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -600, -200)
    bc.set_editor_property('parameter_name', 'BaseColor')
    nm = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -600, 100)
    nm.set_editor_property('parameter_name', 'Normal')
    nm.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    rg = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -600, 400)
    rg.set_editor_property('parameter_name', 'Roughness')
    rg.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
    tint = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, -450)
    tint.set_editor_property('parameter_name', 'Tint')
    tint.set_editor_property('default_value', unreal.LinearColor(1, 1, 1, 1))
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -300, -250)
    mel.connect_material_expressions(bc, 'RGB', mul, 'A')
    mel.connect_material_expressions(tint, '', mul, 'B')
    em = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 650)
    em.set_editor_property('parameter_name', 'EmissiveStrength')
    em.set_editor_property('default_value', 0.0)
    emul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -300, 600)
    mel.connect_material_expressions(mul, '', emul, 'A')
    mel.connect_material_expressions(em, '', emul, 'B')
    rmul = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 550)
    rmul.set_editor_property('parameter_name', 'RoughnessScale')
    rmul.set_editor_property('default_value', 1.0)
    rm = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -300, 400)
    mel.connect_material_expressions(rg, 'R', rm, 'A')
    mel.connect_material_expressions(rmul, '', rm, 'B')
    mel.connect_material_property(mul, '', unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(nm, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(rm, '', unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(emul, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def material_instances(master):
    names = sorted({os.path.basename(p)[2:-6] for p in glob.glob(os.path.join(ART, 'textures', 'T_*_BC.png'))})
    out = {}
    for n in names:
        path = f'{ROOT}/Materials/MI_{n}'
        mi = eal.load_asset(path) if eal.does_asset_exist(path) else \
            at.create_asset(f'MI_{n}', ROOT + '/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, master)
        for slot, suf in (('BaseColor', 'BC'), ('Normal', 'N'), ('Roughness', 'R')):
            tex = eal.load_asset(f'{ROOT}/Textures/T_{n}_{suf}')
            if tex:
                mel.set_material_instance_texture_parameter_value(mi, slot, tex)
        if n == 'Paper':
            # papier des lanternes et shoji : légère lueur (à monter la nuit, ex. 2 à 6)
            mel.set_material_instance_scalar_parameter_value(mi, 'EmissiveStrength', 0.15)
        eal.save_loaded_asset(mi)
        out['M_' + n] = mi
    return out


def import_meshes(mis):
    files = sorted(glob.glob(os.path.join(ART, 'fbx', '**', '*.fbx'), recursive=True))
    for f in files:
        group = os.path.basename(os.path.dirname(f))
        name = os.path.splitext(os.path.basename(f))[0]
        dest = f'{ROOT}/Meshes/{group}'
        t = unreal.AssetImportTask()
        t.filename = f
        t.destination_path = dest
        t.destination_name = name
        t.automated = True
        t.replace_existing = True
        t.save = False
        ui = unreal.FbxImportUI()
        ui.import_mesh = True
        ui.import_as_skeletal = False
        ui.import_materials = False
        ui.import_textures = False
        ui.import_animations = False
        ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
        sm = ui.static_mesh_import_data
        sm.combine_meshes = True
        sm.auto_generate_collision = False      # collisions UCX fournies dans le FBX
        sm.generate_lightmap_u_vs = True
        sm.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        sm.import_uniform_scale = 1.0
        ui.set_editor_property('static_mesh_import_data', sm)
        t.options = ui
        at.import_asset_tasks([t])
        mesh = eal.load_asset(f'{dest}/{name}')
        if not isinstance(mesh, unreal.StaticMesh):
            unreal.log_warning(f'[JJK] import impossible : {f}')
            continue
        # matériaux par nom d'emplacement (M_Wood_Dark -> MI_Wood_Dark)
        mats = mesh.get_editor_property('static_materials')
        for i, sm_ in enumerate(mats):
            slot = str(sm_.get_editor_property('material_slot_name'))
            key = slot if slot in mis else 'M_' + slot.split('M_')[-1]
            if key in mis:
                mesh.set_material(i, mis[key])
        # Nanite sur les gros modèles
        try:
            tris = mesh.get_num_triangles(0)
            if tris >= NANITE_MIN_TRIS:
                ns = mesh.get_editor_property('nanite_settings')
                ns.enabled = True
                mesh.set_editor_property('nanite_settings', ns)
        except Exception:
            pass
        eal.save_loaded_asset(mesh)
        unreal.log(f'[JJK] {name} importé dans {dest}')


def main():
    with unreal.ScopedSlowTask(4, 'Import JJK (village + école)') as task:
        task.make_dialog(True)
        task.enter_progress_frame(1, 'Textures')
        import_textures()
        task.enter_progress_frame(1, 'Matériau maître')
        master = master_material()
        task.enter_progress_frame(1, 'Instances de matériau')
        mis = material_instances(master)
        task.enter_progress_frame(1, 'Modèles FBX')
        import_meshes(mis)


main()
