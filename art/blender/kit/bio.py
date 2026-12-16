"""Pont vers Blender : création des objets, matériaux, collisions UCX, export FBX, aperçus."""
import math
import os
import numpy as np
import bpy
import bmesh
from mathutils import Vector

from . import core

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, '..', '..'))
TEX = os.path.join(ART, 'textures')

EMISSIVE = {'Paper': 0.0}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0


def material(name):
    mname = 'M_' + name
    m = bpy.data.materials.get(mname)
    if m:
        return m
    m = bpy.data.materials.new(mname)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    def img(suffix, color=True):
        p = os.path.join(TEX, f'T_{name}_{suffix}.png')
        if not os.path.exists(p):
            return None
        im = bpy.images.load(p, check_existing=True) if hasattr(bpy, 'images') else bpy.data.images.load(p, check_existing=True)
        if not color:
            im.colorspace_settings.name = 'Non-Color'
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = im
        return n
    bc = img('BC')
    if bc:
        nt.links.new(bc.outputs['Color'], bsdf.inputs['Base Color'])
    r = img('R', False)
    if r:
        nt.links.new(r.outputs['Color'], bsdf.inputs['Roughness'])
    nm = img('N', False)
    if nm:
        # la normal map est en convention DirectX (Unreal) : on inverse G pour l'aperçu Blender
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        com = nt.nodes.new('ShaderNodeCombineColor')
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(nm.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Red'], com.inputs['Red'])
        nt.links.new(sep.outputs['Green'], inv.inputs[1])
        nt.links.new(inv.outputs[0], com.inputs['Green'])
        nt.links.new(sep.outputs['Blue'], com.inputs['Blue'])
        nt.links.new(com.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    if name == 'Paper':
        bsdf.inputs['Transmission Weight'].default_value = 0.3
    if name.startswith('Foliage_') and bc:
        nt.links.new(bc.outputs['Alpha'], bsdf.inputs['Alpha'])
    if name == 'Glass':
        bsdf.inputs['Transmission Weight'].default_value = 1.0
        bsdf.inputs['IOR'].default_value = 1.05
    return m


def to_blender(mesh, link=True):
    """Crée l'objet Blender (Y inversé : coordonnées Unreal -> Blender)."""
    verts, faces, uvs, mats = [], [], [], []
    mat_names = sorted(set(mesh.M))
    mi = {m: i for i, m in enumerate(mat_names)}
    off = 0
    for V, F, UV, M in zip(mesh.V, mesh.F, mesh.UV, mesh.M):
        vv = V.copy()
        vv[:, 1] *= -1
        verts.append(vv)
        for f, uv in zip(F, UV):
            # inversion de Y => on inverse l'ordre des sommets pour garder les normales sortantes
            faces.append(tuple(off + i for i in reversed(f)))
            uvs.append(list(reversed(uv)))
            mats.append(mi[M])
        off += len(V)
    allv = np.vstack(verts)
    me = bpy.data.meshes.new(mesh.name)
    me.from_pydata(allv.tolist(), [], faces)
    uvl = me.uv_layers.new(name='UVMap')
    flat = [c for uv in uvs for q in uv for c in q]
    uvl.data.foreach_set('uv', flat)
    me.polygons.foreach_set('material_index', mats)
    for m in mat_names:
        me.materials.append(material(m))
    # normales sortantes garanties par solide fermé
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    big = [f for f in bm.faces if len(f.verts) > 4]
    if big:
        bmesh.ops.triangulate(bm, faces=big, quad_method='BEAUTY', ngon_method='EAR_CLIP')
    bm.to_mesh(me)
    bm.free()
    # lissage par angle : cylindres et tuiles arrondis, arêtes vives conservées (> 35°)
    try:
        me.set_sharp_from_angle(angle=math.radians(35))
    except Exception:
        for p in me.polygons:
            p.use_smooth = False
    me.update()
    ob = bpy.data.objects.new(mesh.name, me)
    if link:
        bpy.context.scene.collection.objects.link(ob)
    return ob


def ucx_objects(mesh):
    obs = []
    for k, pts in enumerate(mesh.col):
        p = np.asarray(pts, float).copy()
        p[:, 1] *= -1
        bm = bmesh.new()
        for q in p:
            bm.verts.new(q.tolist())
        bmesh.ops.convex_hull(bm, input=bm.verts)
        # supprime les sommets intérieurs éventuels
        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context='VERTS')
        me = bpy.data.meshes.new(f'UCX_{mesh.name}_{k:02d}')
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
    return obs


def export_fbx(mesh, path, with_collision=True):
    reset()
    ob = to_blender(mesh)
    sel = [ob]
    if with_collision and mesh.col:
        sel += ucx_objects(mesh)
    for s in mesh.sockets:
        name, pos = s
        e = bpy.data.objects.new('SOCKET_' + name, None)
        e.location = (pos[0], -pos[1], pos[2])
        bpy.context.scene.collection.objects.link(e)
        e.parent = ob
        sel.append(e)
    bpy.ops.object.select_all(action='DESELECT')
    for o in sel:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ob
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'},
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE',
        axis_forward='-Z', axis_up='Y', mesh_smooth_type='OFF',
        use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False,
        path_mode='STRIP', embed_textures=False, use_tspace=True)
    return ob


# ------------------------------------------------------------------ aperçus
def _world():
    w = bpy.data.worlds.new('W')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    sky = w.node_tree.nodes.new('ShaderNodeTexSky')
    try:
        sky.sky_type = 'MULTIPLE_SCATTERING'
    except Exception:
        try:
            sky.sky_type = 'NISHITA'
        except Exception:
            pass
    try:
        sky.sun_elevation = math.radians(30)
        sky.sun_rotation = math.radians(210)
    except Exception:
        pass
    w.node_tree.links.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.22


def render(mesh, path, views=(('3q', 35, 30),), res=(960, 540), samples=24, ground=True, extra=None, lamps=()):
    """Rend des aperçus Cycles. views = [(nom, azimut°, élévation°)]. Azimut 0 = regard depuis le sud."""
    reset()
    ob = to_blender(mesh)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    _world()
    sun = bpy.data.lights.new('Sun', 'SUN')
    sun.energy = 3.2
    sc.view_settings.exposure = -1.0
    sun.angle = math.radians(2)
    so = bpy.data.objects.new('Sun', sun)
    so.rotation_euler = (math.radians(55), 0, math.radians(-140))
    sc.collection.objects.link(so)
    for i, p in enumerate(lamps):
        L = bpy.data.lights.new(f'L{i}', 'POINT')
        L.energy = 260
        L.color = (1.0, 0.78, 0.5)
        L.shadow_soft_size = 0.3
        lo = bpy.data.objects.new(f'L{i}', L)
        lo.location = (p[0], -p[1], p[2])
        sc.collection.objects.link(lo)
    mn, mx = mesh.bounds()
    mnb = Vector((mn[0], -mx[1], mn[2]))
    mxb = Vector((mx[0], -mn[1], mx[2]))
    c = (mnb + mxb) / 2
    rad = (mxb - mnb).length / 2
    if ground:
        gm = core.Mesh('ground')
        R = max(rad * 3, 10)
        gm.box((c.x - R, -c.y - R, -0.2), (c.x + R, -c.y + R, 0.0), 'Earth')
        to_blender(gm)
    cam = bpy.data.cameras.new('Cam')
    cam.lens = 35
    co = bpy.data.objects.new('Cam', cam)
    sc.collection.objects.link(co)
    sc.camera = co
    outs = []
    for name, az, el in views:
        if isinstance(name, tuple):
            continue
        a = math.radians(az)
        e = math.radians(el)
        # azimut 0 : caméra au sud (−X) regardant vers le nord
        d = Vector((-math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        dist = rad * 2.9
        co.location = c + d * dist
        co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.clip_end = dist * 4
        p = path.replace('.png', f'_{name}.png')
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        outs.append(p)
    if extra:
        for name, loc, look, lens in extra:
            co.location = Vector((loc[0], -loc[1], loc[2]))
            d = Vector((look[0], -look[1], look[2])) - co.location
            co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
            cam.lens = lens
            p = path.replace('.png', f'_{name}.png')
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            outs.append(p)
            cam.lens = 35
    return outs
