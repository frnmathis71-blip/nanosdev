"""Terrain, eau et feuillage (Unreal Engine 5.7, éditeur, Python).

À lancer APRÈS import_jjk_assets.py :  Tools > Execute Python Script... > ce fichier

Ce que fait le script :
 1. M_JJK_Landscape : matériau de terrain à couches peintes (Grass, Dirt, Forest, Gravel, Moss, Rock).
    L'herbe est la base : un terrain non peint est déjà herbeux. Toutes les textures sont projetées en coordonnées monde
    (pas d'UV du Landscape) ; la roche des pentes est AUTOMATIQUE et en projection TRIPLANAIRE : plus aucune texture
    étirée sur les montagnes. Variation à grande échelle (anti-répétition) et densités réglables par paramètres.
 2. M_JJK_Water (Single Layer Water) : transparence, réfraction, absorption turquoise, deux normal maps animées dans le
    sens du courant (FlowDir), écume autour des rochers et des berges (Distance Fields) ; MI_Water.
 3. M_JJK_Waterfall : rideau de cascade translucide animé (stries d'écume qui descendent) ; MI_Waterfall.
 4. M_JJK_Foliage : feuillage masqué deux faces (translucidité des feuilles en contre-jour) + vent léger ; MI_Foliage_*.
 5. M_JJK_Terrain (+ MI_JJK_Terrain) : même rendu pour un terrain en STATIC MESHES (SM_ExtTerrain_*, SM_Terrain_*) :
    triplanaire monde pur, herbe sur le plat, mousse sur les pentes moyennes, roche sur les fortes pentes.
 6. Application au niveau ouvert : M_JJK_Landscape sur les Landscape, MI_JJK_Terrain sur les SM_ExtTerrain_* /
    SM_Terrain_*, MI_Water / MI_Waterfall UNIQUEMENT sur nos meshes /Game/JJK/Meshes/nature/SM_Water_* (l'écume, la
    brume et les cascades du blockout ne sont jamais touchées). Les Water Bodies d'Epic gardent leur matériau
    (voir OVERRIDE_WATERBODY). Pour n'appliquer que le terrain : terrain_setup.py.
    Le récapitulatif s'affiche dans le journal (Output Log, catégorie [JJK]).

Après l'application : mode Landscape > Paint > pour chaque couche (Grass, Dirt, Forest, Gravel, Moss, Rock) cliquer « + »
puis « Weight-Blended Layer (normal) » pour créer son Layer Info, puis peindre. Sans peinture : herbe + roche auto.
"""
import unreal

ROOT = '/Game/JJK'
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
LOG = []
# Les Water Bodies du plugin Water d'Epic (rivière, canal, torrent posés par water_setup.py) gardent le matériau d'eau
# d'Epic. Passer à True pour leur appliquer M_JJK_Water à la place.
OVERRIDE_WATERBODY = False


def log(msg):
    LOG.append(msg)
    unreal.log(f'[JJK] {msg}')


def tex(name):
    return eal.load_asset(f'{ROOT}/Textures/{name}')


# ---------------------------------------------------------------- petit constructeur de graphes
class G:
    def __init__(self, name):
        path = f'{ROOT}/Materials/{name}'
        if eal.does_asset_exist(path):
            self.mat = eal.load_asset(path)
            mel.delete_all_material_expressions(self.mat)
        else:
            self.mat = at.create_asset(name, ROOT + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
        self.x, self.y = -2400, -1200

    def n(self, cls, **props):
        e = mel.create_material_expression(self.mat, cls, self.x, self.y)
        self.y += 90
        if self.y > 2400:
            self.y, self.x = -1200, self.x + 320
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    def link(self, a, b, b_in='', a_out=''):
        if isinstance(b_in, (list, tuple)):
            for name in b_in:
                if mel.connect_material_expressions(a, a_out, b, name):
                    return True
            log(f'  liaison impossible vers {b_in} ({self.mat.get_name()})')
            return False
        return mel.connect_material_expressions(a, a_out, b, b_in)

    def const(self, v):
        return self.n(unreal.MaterialExpressionConstant, r=float(v))

    def vconst(self, r, g, b):
        return self.n(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(r, g, b, 1))

    def scalar(self, name, v, group='JJK'):
        return self.n(unreal.MaterialExpressionScalarParameter, parameter_name=name, default_value=float(v), group=group)

    def vec(self, name, rgb, group='JJK'):
        return self.n(unreal.MaterialExpressionVectorParameter, parameter_name=name,
                      default_value=unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1), group=group)

    def op(self, cls, a, b, a_out='', b_out=''):
        e = self.n(cls)
        self.link(a, e, 'A', a_out)
        self.link(b, e, 'B', b_out)
        return e

    def mul(self, a, b, a_out='', b_out=''):
        return self.op(unreal.MaterialExpressionMultiply, a, b, a_out, b_out)

    def add(self, a, b, a_out='', b_out=''):
        return self.op(unreal.MaterialExpressionAdd, a, b, a_out, b_out)

    def sub(self, a, b, a_out='', b_out=''):
        return self.op(unreal.MaterialExpressionSubtract, a, b, a_out, b_out)

    def div(self, a, b, a_out='', b_out=''):
        return self.op(unreal.MaterialExpressionDivide, a, b, a_out, b_out)

    def max(self, a, b, a_out='', b_out=''):
        return self.op(unreal.MaterialExpressionMax, a, b, a_out, b_out)

    def lerp(self, a, b, t, a_out='', b_out='', t_out=''):
        e = self.n(unreal.MaterialExpressionLinearInterpolate)
        self.link(a, e, 'A', a_out)
        self.link(b, e, 'B', b_out)
        self.link(t, e, 'Alpha', t_out)
        return e

    def mask(self, a, r=False, g=False, b=False, al=False, a_out=''):
        e = self.n(unreal.MaterialExpressionComponentMask, r=r, g=g, b=b, a=al)
        self.link(a, e, '', a_out)
        return e

    def sat(self, a, a_out=''):
        e = self.n(unreal.MaterialExpressionSaturate)
        self.link(a, e, '', a_out)
        return e

    def one(self, cls, a, a_out=''):
        e = self.n(cls)
        self.link(a, e, '', a_out)
        return e

    def tex(self, pname, t, uv=None, kind='color'):
        st = {'color': unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, 'normal': unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,
              'gray': unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE}[kind]
        e = self.n(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name=pname, sampler_type=st)
        if t:
            e.set_editor_property('texture', t)
        try:
            e.set_editor_property('sampler_source', unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        except Exception:
            pass
        if uv is not None:
            self.link(uv, e, 'UVs')
        return e

    def out(self, prop, a, a_out=''):
        return mel.connect_material_property(a, a_out, prop)

    def done(self):
        mel.recompile_material(self.mat)
        eal.save_loaded_asset(self.mat)
        return self.mat


def world_uv(g, axes, tile_param, tile_m):
    """Coordonnées monde / taille de tuile (cm) : axes 'xy' (sol), 'yz', 'xz' (parois)."""
    wp = g.n(unreal.MaterialExpressionWorldPosition)
    m = g.mask(wp, r='x' in axes, g='y' in axes, b='z' in axes)
    t = tile_param if not isinstance(tile_param, str) else g.scalar(tile_param, tile_m * 100.0, 'Tuiles (cm)')
    return g.div(m, t), t


def triplanar(g, nws, name, tname, tile_m):
    """Échantillonnage triplanaire en coordonnées monde (3 projections pondérées par la normale^4) : aucune
    texture étirée, quelle que soit la pente. Retourne (couleur, normale, rugosité)."""
    rt = g.scalar(f'Tile_{name}', tile_m * 100.0, 'Tuiles (cm)')
    an = g.one(unreal.MaterialExpressionAbs, nws)
    p4 = g.n(unreal.MaterialExpressionPower)
    g.link(an, p4, 'Base')
    g.link(g.const(4.0), p4, 'Exp')
    sm = g.n(unreal.MaterialExpressionDotProduct)
    g.link(p4, sm, 'A')
    g.link(g.vconst(1, 1, 1), sm, 'B')
    wts = g.div(p4, sm)
    w = (g.mask(wts, r=True), g.mask(wts, g=True), g.mask(wts, b=True))
    planes = []
    for axes in ('yz', 'xz', 'xy'):
        uv, _ = world_uv(g, axes, rt, tile_m)
        planes.append((g.tex(f'{name}_BC_{axes}', tex(f'T_{tname}_BC'), uv),
                       g.tex(f'{name}_N_{axes}', tex(f'T_{tname}_N'), uv, 'normal'),
                       g.tex(f'{name}_R_{axes}', tex(f'T_{tname}_R'), uv, 'gray')))

    def tri(k, o):
        return g.add(g.add(g.mul(planes[0][k], w[0], o), g.mul(planes[1][k], w[1], o)), g.mul(planes[2][k], w[2], o))
    return tri(0, 'RGB'), tri(1, 'RGB'), tri(2, 'R')


# ---------------------------------------------------------------- 1. terrain
LAYERS = [('Dirt', 'Ground_Dirt', 3.0), ('Forest', 'Ground_Forest', 3.0), ('Gravel', 'Ground_Gravel', 2.0),
          ('Moss', 'Ground_Moss', 2.5)]


def landscape_material():
    g = G('M_JJK_Landscape')

    def layer_set(name, tname, tile):
        uv, _ = world_uv(g, 'xy', f'Tile_{name}', tile)
        return (g.tex(f'{name}_BC', tex(f'T_{tname}_BC'), uv), g.tex(f'{name}_N', tex(f'T_{tname}_N'), uv, 'normal'),
                g.tex(f'{name}_R', tex(f'T_{tname}_R'), uv, 'gray'))

    # base : herbe (deux échelles mélangées contre la répétition)
    gbc, gn, gr = layer_set('Grass', 'Ground_Grass', 3.0)
    uv2, _ = world_uv(g, 'xy', 'Tile_GrassFar', 11.0)
    gbc2 = g.tex('Grass_BC_Far', tex('T_Ground_Grass_BC'), uv2)
    col = g.lerp(gbc, gbc2, g.const(0.35), 'RGB', 'RGB')
    nrm, rgh = gn, gr
    nrm_out, rgh_out = 'RGB', 'R'
    for (name, tname, tile) in LAYERS:
        w = g.n(unreal.MaterialExpressionLandscapeLayerSample, parameter_name=name, preview_weight=0.0)
        bc, n, r = layer_set(name, tname, tile)
        col = g.lerp(col, bc, w, '', 'RGB')
        nrm = g.lerp(nrm, n, w, nrm_out, 'RGB')
        rgh = g.lerp(rgh, r, w, rgh_out, 'R')
        nrm_out = rgh_out = ''
    # roche : couche peinte + pentes automatiques, projection triplanaire
    nws = g.n(unreal.MaterialExpressionVertexNormalWS)
    rbc, rn, rr = triplanar(g, nws, 'Rock', 'Ground_Rock', 4.0)
    nz = g.mask(nws, b=True)
    slope = g.sat(g.mul(g.sub(g.scalar('SlopeStart', 0.8, 'Pentes'), nz), g.scalar('SlopeSharpness', 7.0, 'Pentes')))
    wrock = g.max(slope, g.n(unreal.MaterialExpressionLandscapeLayerSample, parameter_name='Rock', preview_weight=0.0))
    col = g.lerp(col, rbc, wrock)
    nrm = g.lerp(nrm, rn, wrock)
    rgh = g.lerp(rgh, rr, wrock)
    # variation à grande échelle
    uvm, _ = world_uv(g, 'xy', 'Tile_Macro', 40.0)
    mac = g.tex('Macro', tex('T_Ground_Macro_BC'), uvm)
    mv = g.lerp(g.scalar('MacroMin', 0.8, 'Variation'), g.scalar('MacroMax', 1.2, 'Variation'), mac, '', '', 'R')
    col = g.mul(col, mv)
    g.out(unreal.MaterialProperty.MP_BASE_COLOR, col)
    g.out(unreal.MaterialProperty.MP_NORMAL, nrm)
    g.out(unreal.MaterialProperty.MP_ROUGHNESS, rgh)
    return g.done()


def terrain_material():
    """M_JJK_Terrain : même rendu que M_JJK_Landscape pour un terrain en static meshes (SM_ExtTerrain_*, SM_Terrain_*).
    Pas de couches peintes : tout dépend de la normale monde. Plat = herbe (deux échelles) avec plaques de sol forestier,
    pentes moyennes = mousse, pentes fortes et falaises = roche. Herbe et sol forestier projetés d'en haut (ils ne
    couvrent que le plat), mousse et roche en triplanaire : les UV du mesh ne servent pas, donc plus rien n'est étiré."""
    g = G('M_JJK_Terrain')
    nws = g.n(unreal.MaterialExpressionVertexNormalWS)
    nz = g.mask(nws, b=True)
    gbc, gn, gr = planar(g, 'Grass', 'Ground_Grass', 3.0)   # le plat seulement : les pentes passent en mousse/roche
    uv2, _ = world_uv(g, 'xy', 'Tile_GrassFar', 11.0)
    gbc2 = g.tex('Grass_BC_Far', tex('T_Ground_Grass_BC'), uv2)
    col = g.lerp(gbc, gbc2, g.const(0.35), 'RGB', 'RGB')
    nrm, rgh = gn, gr
    # plaques de sol forestier pilotées par la texture macro
    uvm, _ = world_uv(g, 'xy', 'Tile_Macro', 40.0)
    mac = g.tex('Macro', tex('T_Ground_Macro_BC'), uvm)
    wf = g.sat(g.mul(g.sub(g.mask(mac, r=True), g.scalar('ForestPatches', 0.55, 'Mélange')), g.const(6.0)))
    fbc, fn, fr = planar(g, 'Forest', 'Ground_Forest', 3.0)
    col, nrm, rgh = g.lerp(col, fbc, wf, '', 'RGB'), g.lerp(nrm, fn, wf, 'RGB', 'RGB'), g.lerp(rgh, fr, wf, 'R', 'R')
    # mousse sur les pentes moyennes, roche sur les pentes fortes
    wm = g.sat(g.mul(g.sub(g.scalar('MossStart', 0.9, 'Pentes'), nz), g.scalar('MossSharpness', 6.0, 'Pentes')))
    mbc, mn, mr = triplanar(g, nws, 'Moss', 'Ground_Moss', 2.5)
    col, nrm, rgh = g.lerp(col, mbc, wm), g.lerp(nrm, mn, wm), g.lerp(rgh, mr, wm)
    wr = g.sat(g.mul(g.sub(g.scalar('SlopeStart', 0.75, 'Pentes'), nz), g.scalar('SlopeSharpness', 7.0, 'Pentes')))
    rbc, rn, rr = triplanar(g, nws, 'Rock', 'Ground_Rock', 4.0)
    rbc = g.mul(rbc, g.vec('RockTint', (1, 1, 1), 'Couleur'))
    col, nrm, rgh = g.lerp(col, rbc, wr), g.lerp(nrm, rn, wr), g.lerp(rgh, rr, wr)
    # variation à grande échelle ; relief atténué (normales en projection monde sur des UV de mesh arbitraires)
    col = g.mul(col, g.lerp(g.scalar('MacroMin', 0.8, 'Variation'), g.scalar('MacroMax', 1.2, 'Variation'), mac, '', '', 'R'))
    col = g.mul(col, g.vec('Tint', (1, 1, 1), 'Couleur'))
    nrm = g.lerp(g.vconst(0, 0, 1), nrm, g.scalar('NormalStrength', 0.6, 'Relief'))
    g.out(unreal.MaterialProperty.MP_BASE_COLOR, col)
    g.out(unreal.MaterialProperty.MP_NORMAL, nrm)
    g.out(unreal.MaterialProperty.MP_ROUGHNESS, rgh)
    return g.done()


def planar(g, name, tname, tile_m):
    uv, _ = world_uv(g, 'xy', f'Tile_{name}', tile_m)
    return (g.tex(f'{name}_BC', tex(f'T_{tname}_BC'), uv), g.tex(f'{name}_N', tex(f'T_{tname}_N'), uv, 'normal'),
            g.tex(f'{name}_R', tex(f'T_{tname}_R'), uv, 'gray'))


def material_instance(name, parent):
    path = f'{ROOT}/Materials/{name}'
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else \
        at.create_asset(name, ROOT + '/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    eal.save_loaded_asset(mi)
    return mi


# ---------------------------------------------------------------- 2. eau
def water_material():
    g = G('M_JJK_Water')
    m = g.mat
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    try:
        m.set_editor_property('refraction_method', unreal.RefractionMode.RM_INDEX_OF_REFRACTION)
    except Exception:
        pass
    flow = g.vec('FlowDir', (0.04, 0.0, 0.0), 'Courant')
    uv, _ = world_uv(g, 'xy', 'Tile_Ripples', 4.0)
    t = g.n(unreal.MaterialExpressionTime)
    off1 = g.mul(g.mask(flow, r=True, g=True), t)
    uv1 = g.add(uv, off1)
    uv2 = g.add(g.mul(uv, g.const(0.47)), g.mul(off1, g.const(-0.6)))
    n1 = g.tex('Normal', tex('T_Water_N'), uv1, 'normal')
    n2 = g.tex('Normal2', tex('T_Water_N'), uv2, 'normal')
    nb = g.lerp(n1, n2, g.const(0.5), 'RGB', 'RGB')
    nrm = g.lerp(g.vconst(0, 0, 1), nb, g.scalar('NormalStrength', 0.55, 'Surface'))
    # écume : près des rochers / berges (Distance Fields) + texture animée
    d = g.n(unreal.MaterialExpressionDistanceToNearestSurface)
    near = g.sat(g.sub(g.const(1.0), g.div(d, g.scalar('FoamDistance', 60.0, 'Écume'))))
    fuv = g.add(g.mul(uv, g.const(0.8)), g.mul(off1, g.const(1.3)))
    ft = g.tex('FoamTex', tex('T_Foam_BC'), fuv)
    foam = g.sat(g.mul(g.mul(near, ft, '', 'R'), g.scalar('FoamAmount', 1.5, 'Écume')))
    g.out(unreal.MaterialProperty.MP_BASE_COLOR, g.vconst(0.9, 0.93, 0.95))
    g.out(unreal.MaterialProperty.MP_ROUGHNESS, g.lerp(g.scalar('Roughness', 0.03, 'Surface'), g.const(0.6), foam))
    g.out(unreal.MaterialProperty.MP_NORMAL, nrm)
    g.out(unreal.MaterialProperty.MP_OPACITY, g.sub(g.const(1.0), g.mul(foam, g.const(0.9))))
    try:
        g.out(unreal.MaterialProperty.MP_SPECULAR, g.const(0.5))
    except Exception:
        pass
    o = g.n(unreal.MaterialExpressionSingleLayerWaterMaterialOutput)
    g.link(g.vec('Scattering', (0.04, 0.16, 0.15), 'Couleur'), o, ['Scattering Coefficients (Albedo)', 'Scattering Coefficients',
                                                                    'ScatteringCoefficients'])
    g.link(g.vec('Absorption', (0.35, 0.065, 0.045), 'Couleur'), o, ['Absorption Coefficients', 'AbsorptionCoefficients'])
    g.link(g.scalar('PhaseG', 0.1, 'Couleur'), o, ['Phase G', 'PhaseG'])
    return g.done()


def waterfall_material():
    g = G('M_JJK_Waterfall')
    m = g.mat
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('two_sided', True)
    try:
        m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE)
    except Exception:
        pass
    tc = g.n(unreal.MaterialExpressionTextureCoordinate)
    t = g.n(unreal.MaterialExpressionTime)
    spd = g.scalar('FallSpeed', 0.9, 'Courant')
    uv1 = g.add(tc, g.mul(g.mul(t, spd), g.n(unreal.MaterialExpressionConstant2Vector, r=0.0, g=1.0)))
    uv2 = g.add(g.mul(tc, g.const(0.6)), g.mul(g.mul(t, spd), g.n(unreal.MaterialExpressionConstant2Vector, r=0.05, g=0.7)))
    s1 = g.tex('BaseColor', tex('T_Waterfall_BC'), uv1)
    s2 = g.tex('Streaks2', tex('T_Waterfall_BC'), uv2)
    streak = g.max(s1, s2, 'R', 'R')
    col = g.lerp(g.vec('WaterTint', (0.25, 0.45, 0.45), 'Couleur'), g.vconst(0.95, 0.97, 1.0), streak)
    g.out(unreal.MaterialProperty.MP_BASE_COLOR, col)
    g.out(unreal.MaterialProperty.MP_OPACITY, g.sat(g.add(g.scalar('MinOpacity', 0.35, 'Couleur'), g.mul(streak, g.const(0.65)))))
    g.out(unreal.MaterialProperty.MP_ROUGHNESS, g.const(0.15))
    n = g.tex('Normal', tex('T_Water_N'), uv1, 'normal')
    g.out(unreal.MaterialProperty.MP_NORMAL, n, 'RGB')
    return g.done()


# ---------------------------------------------------------------- 4. feuillage
def foliage_material():
    g = G('M_JJK_Foliage')
    m = g.mat
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    try:
        m.set_editor_property('opacity_mask_clip_value', 0.4)
    except Exception:
        pass
    bc = g.tex('BaseColor', tex('T_Foliage_Oak_BC'))
    nm = g.tex('Normal', tex('T_Foliage_Oak_N'), kind='normal')
    rg = g.tex('Roughness', tex('T_Foliage_Oak_R'), kind='gray')
    tint = g.vec('Tint', (1, 1, 1))
    col = g.mul(bc, tint, 'RGB')
    g.out(unreal.MaterialProperty.MP_BASE_COLOR, col)
    g.out(unreal.MaterialProperty.MP_OPACITY_MASK, bc, 'A')
    g.out(unreal.MaterialProperty.MP_NORMAL, nm, 'RGB')
    g.out(unreal.MaterialProperty.MP_ROUGHNESS, rg, 'R')
    g.out(unreal.MaterialProperty.MP_SUBSURFACE_COLOR, g.mul(col, g.scalar('Translucency', 0.6, 'Feuilles')))
    # vent : balancement proportionnel à la hauteur au-dessus du pied de l'arbre
    wp = g.n(unreal.MaterialExpressionWorldPosition)
    op = g.n(unreal.MaterialExpressionObjectPositionWS)
    hgt = g.sat(g.div(g.mask(g.sub(wp, op), b=True), g.scalar('WindHeight', 1500.0, 'Vent')))
    t = g.n(unreal.MaterialExpressionTime)
    ph = g.div(g.add(g.mask(wp, r=True), g.mask(wp, g=True)), g.const(350.0))
    sx = g.one(unreal.MaterialExpressionSine, g.add(g.mul(t, g.scalar('WindSpeed', 1.3, 'Vent')), ph))
    sy = g.one(unreal.MaterialExpressionCosine, g.add(g.mul(t, g.const(1.07)), g.mul(ph, g.const(1.3))))
    ap = g.n(unreal.MaterialExpressionAppendVector)
    g.link(sx, ap, 'A')
    g.link(sy, ap, 'B')
    ap3 = g.n(unreal.MaterialExpressionAppendVector)
    g.link(ap, ap3, 'A')
    g.link(g.const(0.0), ap3, 'B')
    wpo = g.mul(g.mul(ap3, hgt), g.scalar('WindAmplitude', 6.0, 'Vent'))
    g.out(unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET, wpo)
    return g.done()


# ---------------------------------------------------------------- instances et application
def reparent(prefixes, parent):
    n = 0
    for p in eal.list_assets(ROOT + '/Materials', recursive=False):
        name = p.split('/')[-1].split('.')[0]
        if any(name == f'MI_{x}' or (x.endswith('_') and name.startswith(f'MI_{x}')) for x in prefixes):
            mi = eal.load_asset(p)
            mel.set_material_instance_parent(mi, parent)
            eal.save_loaded_asset(mi)
            n += 1
    return n


TERRAIN_PREFIXES = ('SM_ExtTerrain_', 'SM_Terrain_')
JJK_WATER = ROOT + '/Meshes/nature/SM_Water_'   # seuls NOS plans d'eau et cascades reçoivent MI_Water / MI_Waterfall


def mesh_of(a):
    if not isinstance(a, unreal.StaticMeshActor):
        return None
    return a.static_mesh_component.static_mesh


def set_all(comp, mi):
    for i in range(comp.get_num_materials()):
        comp.set_material(i, mi)


def apply_terrain(mi):
    """M_JJK_Terrain (via MI_JJK_Terrain) sur les acteurs dont le mesh s'appelle SM_ExtTerrain_* ou SM_Terrain_*."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for a in eas.get_all_level_actors():
        sm = mesh_of(a)
        if sm and sm.get_name().startswith(TERRAIN_PREFIXES):
            set_all(a.static_mesh_component, mi)
            n += 1
    log(f'terrain en static meshes : {n} acteurs')
    return n


def apply_level(land, water_mi, fall_mi):
    """Landscape éventuels + NOS plans d'eau / cascades (mesh /Game/JJK/Meshes/nature/SM_Water_*). Les autres meshes
    (écume, brume, cascades et plans d'eau du blockout) ne sont jamais touchés, quel que soit leur nom."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    nl = nw = nf = 0
    for a in eas.get_all_level_actors():
        cls = a.get_class().get_name()
        if isinstance(a, unreal.LandscapeProxy):
            a.set_editor_property('landscape_material', land)
            nl += 1
            continue
        if 'WaterBody' in cls:
            if not (OVERRIDE_WATERBODY and water_mi):
                continue
            for c in a.get_components_by_class(unreal.ActorComponent):
                try:
                    c.set_editor_property('water_material', water_mi)
                    nw += 1
                    break
                except Exception:
                    continue
            continue
        sm = mesh_of(a)
        if not sm or not sm.get_path_name().startswith(JJK_WATER):
            continue
        fall = sm.get_name().startswith('SM_Water_Fall')
        mi = fall_mi if fall else water_mi
        if mi:
            set_all(a.static_mesh_component, mi)
            nf += fall
            nw += not fall
    log(f'Landscape : {nl} ; plans d\'eau JJK : {nw} ; cascades JJK : {nf}')


def main():
    land = landscape_material()
    terr = terrain_material()
    terr_mi = material_instance('MI_JJK_Terrain', terr)
    log('M_JJK_Landscape, M_JJK_Terrain et MI_JJK_Terrain créés')
    water = water_material()
    fall = waterfall_material()
    fol = foliage_material()
    log('M_JJK_Water, M_JJK_Waterfall, M_JJK_Foliage créés')
    log(f'instances : {reparent(["Water"], water)} eau, {reparent(["Waterfall"], fall)} cascade, '
        f'{reparent(["Foliage_"], fol)} feuillages reparentées')
    water_mi = eal.load_asset(ROOT + '/Materials/MI_Water')
    fall_mi = eal.load_asset(ROOT + '/Materials/MI_Waterfall')
    apply_terrain(terr_mi)
    apply_level(land, water_mi, fall_mi)
    unreal.log('[JJK] ' + ' | '.join(LOG))


# Exécuté directement (Execute Python Script) : tout. Importé par terrain_setup.py : rien d'automatique.
if __name__ != 'environment_setup':
    main()
