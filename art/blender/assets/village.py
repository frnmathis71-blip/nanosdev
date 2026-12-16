"""Village : maisons, auberge, stand de ramen, étals, ponts, torii, portique, sanctuaire."""
import math
import numpy as np
from kit.core import Mesh, T, Rz, chain, apply
from kit import archi as A
from kit.archi import door, win
from kit.registry import asset
from . import props as P

W = 'Wood_Dark'


# ====================================================================== maisons
@asset('SM_Village_House_A', 'village', 'Maison 8 × 6,5 m, toit ardoise, 2 fenêtres rondes, tuyau métallique, jarres')
def house_a():
    m = Mesh('SM_Village_House_A')
    DX, DY = 6.5, 8.0
    ops = {
        'S': [win(0.9, 1.1, 0.9, 1.1, 'round'), door(3.2, 1.6), win(5.6, 1.1, 0.9, 1.1, 'round')],
        'E': [win(2.4, 1.6, 0.9, 1.0)],
        'N': [win(1.2, 1.4, 1.0, 0.9, 'bars'), win(5.2, 1.4, 1.0, 0.9, 'bars')],
        'W': [door(2.6, 1.5)],
    }
    z1, top = A.house(m, DX, DY, 3.0, openings=ops, roof='gable', roof_axis='y', roof_mat='Roof_Slate')
    A.drainpipe(m, -DX / 2 - 0.12, DY / 2 - 0.25, z1 + 0.05)
    for i, (x, y) in enumerate([(-DX / 2 - 0.9, 2.6), (-DX / 2 - 1.0, 3.3), (-DX / 2 - 0.75, 3.85)]):
        P.jar(m, x, y, 0, h=0.55 + 0.1 * (i % 2), r=0.24)
    return m


@asset('SM_Village_House_B', 'village', 'Maison 9 × 7 m, toit terre cuite, tuyau et boîtier mural')
def house_b():
    m = Mesh('SM_Village_House_B')
    DX, DY = 7.0, 9.0
    ops = {
        'S': [win(0.8, 1.8, 0.9, 1.1, 'window'), door(3.6, 1.6), win(6.3, 1.8, 0.9, 1.1, 'window')],
        'E': [win(1.5, 1.2, 1.0, 1.0, 'bars'), win(4.2, 1.2, 1.0, 1.0, 'bars')],
        'N': [door(3.4, 1.5), win(6.0, 1.6, 1.0, 1.0)],
        'W': [win(2.6, 1.8, 0.9, 1.1)],
    }
    z1, top = A.house(m, DX, DY, 3.1, openings=ops, roof='gable', roof_axis='y', roof_mat='Roof_Terracotta', pitch=25)
    x = -DX / 2 - 0.12
    A.drainpipe(m, x, -DY / 2 + 0.3, z1 + 0.05)
    # boîtier mural métallique sur le tuyau (signature du village)
    m.box((x - 0.12, -DY / 2 + 0.55, 1.6), (x + 0.05, -DY / 2 + 0.95, 2.1), 'Metal_Dark', bevel=0.01)
    m.box((x + 0.05, -DY / 2 + 0.6, 1.65), (x + 0.09, -DY / 2 + 0.9, 2.05), 'Metal_Dark')
    # massif devant la clôture : bac en planches
    m.box((-DX / 2 - 1.6, 1.0, 0), (-DX / 2 - 1.1, 3.0, 0.35), 'Wood_Raw', bevel=0.01)
    m.box((-DX / 2 - 1.55, 1.05, 0.3), (-DX / 2 - 1.15, 2.95, 0.38), 'Earth')
    return m


@asset('SM_Village_House_C', 'village', 'Maison 8 × 6 m à pignon sur rue, toit ardoise, fenêtre ronde haute')
def house_c():
    m = Mesh('SM_Village_House_C')
    DX, DY = 8.0, 6.0
    ops = {
        'S': [door(0.7, 1.6), win(3.4, 1.2, 1.9, 1.2, 'round')],
        'E': [win(1.0, 1.6, 0.9, 1.0), win(4.5, 1.6, 0.9, 1.0, 'bars')],
        'N': [win(2.2, 1.6, 1.0, 1.0)],
        'W': [win(1.4, 1.4, 1.0, 1.0, 'bars'), door(5.2, 1.6)],
    }
    z1, top = A.house(m, DX, DY, 3.3, openings=ops, roof='gable', roof_axis='x', roof_mat='Roof_Slate', pitch=30)
    A.drainpipe(m, DX / 2 - 0.25, DY / 2 + 0.12, z1 + 0.05)
    return m


@asset('SM_Village_Shed', 'village', 'Cabanon en planches 2,6 × 2,2 m')
def shed():
    m = Mesh('SM_Village_Shed')
    DX, DY = 2.2, 2.6
    m.box((-DX / 2, -DY / 2, 0), (DX / 2, DY / 2, 0.12), 'Stone', bevel=0.02)
    walls = A.footprint_walls(DX, DY)
    for sd, (a, b) in walls.items():
        ops = [dict(u0=0.6, u1=1.6, z0=0.12, z1=1.95, kind='open')] if sd == 'S' else []
        A.wall(m, a, b, 0.12, 2.1, t=0.06, openings=ops, mat='Wood_Raw', fmat=W, step=1.2, rails=False)
    # porte battante entrouverte
    m.box((-DX / 2 - 0.05, -DY / 2 + 0.6, 0.15), (-DX / 2 - 0.02, -DY / 2 + 1.0, 1.9), 'Wood_Raw')
    A.ceiling(m, -DX / 2 + 0.03, DX / 2 - 0.03, -DY / 2 + 0.03, DY / 2 - 0.03, 1.92, beams=9)
    A.gable_roof(m, 0, 0, 2.1, DY, DX, pitch_deg=22, over=0.35, over_end=0.25, mat='Wood_Shingle', axis='y',
                 wall_t=0.06, gable_mat='Wood_Raw', tiles=False, rafters=0.5)
    return m


# ====================================================================== auberge
@asset('SM_Village_Inn', 'village', 'Auberge 2 étages 12 × 9 m, h ≈ 8,5 m, intérieur tatami, noren, balcon, lanternes')
def inn():
    m = Mesh('SM_Village_Inn')
    DX, DY = 9.0, 12.0
    zf = 0.35
    h0 = 3.2
    ops0 = {
        'S': [win(0.5, 2.6, 0.8, 1.4, 'shoji'), dict(u0=3.6, u1=7.4, z0=0.0, z1=2.4, kind='open'),
              win(8.6, 2.8, 0.8, 1.4, 'shoji')],
        'E': [win(1.0, 2.2, 0.8, 1.3), door(5.0, 1.6), win(7.2, 1.2, 1.0, 1.0, 'bars')],
        'N': [win(1.0, 2.0, 0.9, 1.2), win(5.0, 2.0, 0.9, 1.2), win(9.0, 2.0, 0.9, 1.2)],
        'W': [door(1.5, 1.6), win(4.5, 2.4, 0.8, 1.3)],
    }
    z1, _ = A.house(m, DX, DY, h0, z_floor=zf, openings=ops0, roof=None, floor_mat='Tatami', ceiling_z=zf + h0 - 0.22,
                    wainscot=0.9)
    # marche d'entrée large devant l'ouverture
    m.box((-DX / 2 - 0.9, -2.4, 0), (-DX / 2 + 0.08, 1.4, zf - 0.04), 'Stone', bevel=0.03, col=True)
    # noren bleu indigo (bandes suspendues au linteau de l'entrée)
    y0, y1 = -DY / 2 + 3.6, -DY / 2 + 7.4
    nb = 5
    for i in range(nb):
        a = y0 + (y1 - y0) * i / nb + 0.02
        b = y0 + (y1 - y0) * (i + 1) / nb - 0.02
        m.box((-DX / 2 - 0.14, a, zf + 1.55), (-DX / 2 - 0.12, b, zf + 2.4), 'Cloth_Indigo')
    m.cyl((-DX / 2 - 0.13, y0 - 0.1, zf + 2.38), (-DX / 2 - 0.13, y1 + 0.1, zf + 2.38), 0.02, W)
    for y in (y0 - 0.08, y1 + 0.08):
        m.box((-DX / 2 - 0.15, y - 0.02, zf + 2.3), (-DX / 2 - 0.08, y + 0.02, zf + 2.42), W)
    # intérieur : tables basses, jarres, caisses, affiche
    for (x, y) in [(-2.0, -2.0), (-2.0, 1.2), (1.2, -0.5)]:
        m.box((x - 0.55, y - 0.4, zf + 0.30), (x + 0.55, y + 0.4, zf + 0.36), W, bevel=0.01)
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.box((x + sx * 0.45 - 0.03, y + sy * 0.3 - 0.03, zf), (x + sx * 0.45 + 0.03, y + sy * 0.3 + 0.03, zf + 0.30), W)
        for sy in (-1, 1):
            m.box((x - 0.25, y + sy * 0.75 - 0.25, zf), (x + 0.25, y + sy * 0.75 + 0.25, zf + 0.07), 'Cloth_Indigo', bevel=0.02)
    P.jar(m, -DX / 2 - 0.7, -DY / 2 + 2.8, 0, 0.75, 0.3)
    P.jar(m, -DX / 2 - 0.65, DY / 2 - 3.2, 0, 0.65, 0.26)
    P.crate(m, -DX / 2 - 0.6, DY / 2 - 1.6, 0)
    P.crate(m, -DX / 2 - 0.6, DY / 2 - 1.6, 0.4, s=(0.5, 0.4, 0.35))
    m.box((DX / 2 - 0.1, -1.0, zf + 1.3), (DX / 2 - 0.08, -0.4, zf + 2.0), 'Paper')  # affiche murale
    # ---- étage : plancher posé sur les murs du RDC
    zs = z1
    m.box((-DX / 2 - 0.05, -DY / 2 - 0.05, zs), (DX / 2 + 0.05, DY / 2 + 0.05, zs + 0.14), W, col=True)
    z2 = zs + 0.14
    h1 = 2.9
    ops1 = {
        'S': [win(0.8, 3.0, 0.15, 1.9, 'shoji'), win(4.5, 3.0, 0.15, 1.9, 'shoji'), win(8.2, 3.0, 0.15, 1.9, 'shoji')],
        'E': [win(1.0, 2.6, 0.7, 1.3), win(5.4, 2.6, 0.7, 1.3)],
        'N': [win(1.5, 2.0, 0.9, 1.1), win(5.0, 2.0, 0.9, 1.1), win(8.5, 2.0, 0.9, 1.1)],
        'W': [win(1.0, 2.6, 0.7, 1.3), win(5.4, 2.6, 0.7, 1.3)],
    }
    walls = A.footprint_walls(DX, DY)
    for sd in A.SIDES:
        a, b = walls[sd]
        ops = []
        for o in ops1[sd]:
            o = dict(o); o['z0'] += z2; o['z1'] += z2; ops.append(o)
        A.wall(m, a, b, z2, z2 + h1, openings=ops)
    m.box((-DX / 2 + 0.08, -DY / 2 + 0.08, z2), (DX / 2 - 0.08, DY / 2 - 0.08, z2 + 0.03), 'Tatami')
    A.ceiling(m, -DX / 2 + 0.08, DX / 2 - 0.08, -DY / 2 + 0.08, DY / 2 - 0.08, z2 + h1 - 0.2)
    # balcon filant au sud, porté par des consoles qui sortent du plancher
    bd = 1.05
    for y in np.linspace(-DY / 2 + 0.3, DY / 2 - 0.3, 7):
        m.box((-DX / 2 - bd, y - 0.07, zs - 0.12), (-DX / 2 + 0.3, y + 0.07, zs + 0.02), W, bevel=0.01)
    m.box((-DX / 2 - bd, -DY / 2 - 0.05, zs + 0.02), (-DX / 2, DY / 2 + 0.05, zs + 0.10), 'Wood_Floor', col=True)
    A.railing(m, [(-DX / 2 - bd + 0.06, -DY / 2 + 0.02), (-DX / 2 - bd + 0.06, DY / 2 - 0.02)], zs + 0.10, h=0.85, step=1.5)
    for y in (-DY / 2 + 0.02, DY / 2 - 0.02):
        A.railing(m, [(-DX / 2 - bd + 0.06, y), (-DX / 2 + 0.05, y)], zs + 0.10, h=0.85, step=1.5)
    # auvent (hisashi) du RDC côté sud, sous le balcon : appentis tuilé
    tan = math.tan(math.radians(22))
    Dh = 1.5
    A.roof_plane(m, (-DX / 2 - Dh, 0, zs - 0.40 - Dh * tan), (0, 1), (1, 0), Dh, Dh * tan,
                 lambda v: -DY / 2 - 0.4, lambda v: DY / 2 + 0.4, mat='Roof_Slate', rafters=0.45, wall_d=Dh)
    # auvents latéraux et nord plus courts
    for sd in ('E', 'W', 'N'):
        if sd == 'N':
            A.roof_plane(m, (DX / 2 + 0.9, 0, zs - 0.15 - 0.9 * tan), (0, -1), (-1, 0), 0.9, 0.9 * tan,
                         lambda v: -DY / 2 - 0.4, lambda v: DY / 2 + 0.4, mat='Roof_Slate')
        else:
            s = 1 if sd == 'E' else -1
            A.roof_plane(m, (0, s * (DY / 2 + 0.9), zs - 0.15 - 0.9 * tan), (s, 0), (0, -s), 0.9, 0.9 * tan,
                         lambda v: -DX / 2, lambda v: DX / 2, mat='Roof_Slate')
    # toit principal irimoya
    top = A.hip_roof(Mesh('tmp'), 0, 0, 0, 1, 1)  # (amorce pour les imports paresseux)
    sub = Mesh('sub')
    A.hip_roof(sub, 0, 0, z2 + h1, DY, DX, pitch_deg=27, over=1.1, mat='Roof_Slate', irimoya=0.5, upturn=0.18)
    m.merge(sub, M=Rz(90))
    # 3 lanternes en papier sous l'avant-toit de l'étage (accrochées aux chevrons)
    for y in (-3.8, 0.0, 3.8):
        A.paper_lantern(m, -DX / 2 - 0.75, y, z2 + h1 - 0.36)
    # lanternes de part et d'autre de l'entrée (sous l'auvent)
    for y in (y0 - 0.5, y1 + 0.5):
        A.paper_lantern(m, -DX / 2 - 0.55, y, zs - 0.40 - 0.95 * tan + 0.02, r=0.17, h=0.34)
    return m


# ====================================================================== stand de ramen & étals
@asset('SM_Village_RamenStand', 'village', 'Stand de ramen 6 × 3,5 m : comptoir, 4 tabourets, noren, 2 lanternes, tonneaux')
def ramen():
    m = Mesh('SM_Village_RamenStand')
    DX, DY = 3.5, 6.0
    m.box((-DX / 2, -DY / 2, 0), (DX / 2, DY / 2, 0.1), 'Stone', bevel=0.02, col=True)
    m.box((-DX / 2 + 0.05, -DY / 2 + 0.05, 0.1), (DX / 2 - 0.05, DY / 2 - 0.05, 0.13), 'Wood_Floor')
    # mur arrière (nord) et murs latéraux bas en planches
    A.wall(m, (DX / 2, DY / 2), (DX / 2, -DY / 2), 0.13, 2.5, t=0.08, mat='Wood_Raw', step=1.5, rails=False)
    for s in (-1, 1):
        y = s * DY / 2
        a, b = ((-DX / 2 + 0.9, y), (DX / 2, y)) if s > 0 else ((DX / 2, y), (-DX / 2 + 0.9, y))
        A.wall(m, a, b, 0.13, 2.5, t=0.08, mat='Wood_Raw', step=1.3, rails=False)
    # poteaux avant
    for y in (-DY / 2 + 0.1, -DY / 6, DY / 6, DY / 2 - 0.1):
        m.box((-DX / 2 - 0.05, y - 0.07, 0.1), (-DX / 2 + 0.09, y + 0.07, 2.62), W, bevel=0.012, grain=2)
    m.box((-DX / 2 - 0.06, -DY / 2, 2.48), (-DX / 2 + 0.1, DY / 2, 2.64), W, bevel=0.01)
    # sablière arrière
    m.box((DX / 2 - 0.1, -DY / 2, 2.5), (DX / 2 + 0.06, DY / 2, 2.62), W)
    for y in np.linspace(-DY / 2 + 0.1, DY / 2 - 0.1, 4):
        m.box((-DX / 2, y - 0.06, 2.5), (DX / 2, y + 0.06, 2.62), W)
    # comptoir
    cx = -DX / 2 + 0.75
    m.box((cx - 0.25, -DY / 2 + 0.5, 0.13), (cx + 0.25, DY / 2 - 0.5, 1.0), 'Wood_Raw', bevel=0.01, col=True)
    m.box((cx - 0.42, -DY / 2 + 0.45, 1.0), (cx + 0.32, DY / 2 - 0.45, 1.07), W, bevel=0.012)
    for i, y in enumerate(np.linspace(-1.8, 1.8, 6)):
        m.lathe([(0.06, 0.0), (0.09, 0.03), (0.11, 0.09)], (cx - 0.22, y, 1.07), 'Ceramic', seg=12)
    # plan de travail et étagères arrière
    m.box((DX / 2 - 0.7, -DY / 2 + 0.4, 0.13), (DX / 2 - 0.08, DY / 2 - 0.4, 0.9), W, bevel=0.01)
    for z in (1.5, 1.95):
        m.box((DX / 2 - 0.35, -DY / 2 + 0.4, z), (DX / 2 - 0.04, DY / 2 - 0.4, z + 0.04), 'Wood_Raw')
    P.barrel(m, DX / 2 - 0.4, -DY / 2 + 0.25 + 0.3, 0.13, r=0.25, h=0.7)
    # tabourets
    for y in (-1.8, -0.6, 0.6, 1.8):
        P.stool(m, -DX / 2 - 0.55, y)
    # tonneaux dehors
    P.barrel(m, -DX / 2 + 0.2, DY / 2 + 0.55, 0)
    P.barrel(m, 0.4, DY / 2 + 0.5, 0, r=0.28, h=0.7)
    # toit en appentis (bardeaux)
    tan = math.tan(math.radians(14))
    A.roof_plane(m, (-DX / 2 - 0.8, 0, 2.64 - 0.8 * tan), (0, 1), (1, 0), DX + 1.1, (DX + 1.1) * tan,
                 lambda v: -DY / 2 - 0.35, lambda v: DY / 2 + 0.35, mat='Wood_Shingle', tiles=True, corrugate=False, row=0.22, amp=0.05, rafters=0.5,
                 wall_d=0.8)
    # noren (6 bandes) sous la poutre avant
    for i in range(6):
        a = -DY / 2 + 0.25 + i * (DY - 0.5) / 6 + 0.02
        b = a + (DY - 0.5) / 6 - 0.04
        m.box((-DX / 2 - 0.09, a, 1.9), (-DX / 2 - 0.07, b, 2.48), 'Cloth_Indigo')
    for y in (-DY / 2 + 0.1, DY / 2 - 0.1):
        A.paper_lantern(m, -DX / 2 - 0.35, y, 2.64 - 0.35 * tan + 0.05, r=0.2, h=0.42)
    return m


@asset('SM_Village_Stall_Produce', 'village', 'Étal de produits 3,5 × 2,5 m, auvent toile, paniers, caisses')
def stall_produce():
    m = Mesh('SM_Village_Stall_Produce')
    DX, DY = 2.5, 3.5
    for x, h in ((-DX / 2, 2.3), (DX / 2, 2.0)):
        for y in (-DY / 2, DY / 2):
            m.box((x - 0.06, y - 0.06, 0), (x + 0.06, y + 0.06, h + 0.05), 'Wood_Raw', bevel=0.01, grain=2)
    m.box((-DX / 2 + 0.1, -DY / 2 + 0.1, 0.75), (DX / 2 - 0.4, DY / 2 - 0.1, 0.82), 'Wood_Raw', bevel=0.01)
    for x in (-DX / 2 + 0.2, DX / 2 - 0.5):
        for y in (-DY / 2 + 0.2, DY / 2 - 0.2):
            m.box((x - 0.04, y - 0.04, 0), (x + 0.04, y + 0.04, 0.75), W)
    # auvent en toile incliné entre les poteaux (avant haut, arrière bas) avec bords pendants
    tan = 0.3 / DX
    A.roof_plane(m, (-DX / 2 - 0.35, 0, 2.35 + 0.35 * tan * 0), (0, 1), (1, 0), DX + 0.7, -0.3 * (DX + 0.7) / DX,
                 lambda v: -DY / 2 - 0.25, lambda v: DY / 2 + 0.25, mat='Canvas', tiles=False, sheath=False, thick=0.02)
    m.box((-DX / 2 - 0.37, -DY / 2 - 0.25, 2.1), (-DX / 2 - 0.35, DY / 2 + 0.25, 2.36), 'Canvas')
    for i, y in enumerate(np.linspace(-1.2, 1.2, 4)):
        P.basket(m, -0.5, y, 0.82)
    P.crate(m, 0.9, -1.0, 0)
    P.crate(m, 0.9, 0.0, 0)
    P.crate(m, 0.9, -0.5, 0.4, s=(0.5, 0.4, 0.35))
    P.basket(m, -1.7, 1.0, 0, fruit=True)
    return m


@asset('SM_Village_Stall_Tarp', 'village', 'Étal marchand à bâche 3 × 2,5 m')
def stall_tarp():
    m = Mesh('SM_Village_Stall_Tarp')
    DX, DY = 2.5, 3.0
    for x in (-DX / 2, DX / 2):
        for y in (-DY / 2, DY / 2):
            m.box((x - 0.05, y - 0.05, 0), (x + 0.05, y + 0.05, 2.05), 'Wood_Raw', grain=2)
    m.box((-0.05, -DY / 2 - 0.05, 2.4), (0.05, DY / 2 + 0.05, 2.5), 'Wood_Raw')
    for y in (-DY / 2, DY / 2):
        m.box((-0.05, y - 0.05, 2.05), (0.05, y + 0.05, 2.45), 'Wood_Raw', grain=2)
        m.box((-DX / 2, y - 0.05, 1.98), (DX / 2, y + 0.05, 2.06), 'Wood_Raw')
    A.gable_roof(m, 0, 0, 2.0, DY, DX, pitch_deg=17, over=0.25, over_end=0.2, mat='Canvas', axis='y', tiles=False,
                 gable=False, ridge=False, rafters=0)
    m.box((-DX / 2 + 0.15, -DY / 2 + 0.15, 0.8), (DX / 2 - 0.15, DY / 2 - 0.15, 0.86), 'Wood_Raw', bevel=0.01)
    m.box((-DX / 2 + 0.2, -DY / 2 + 0.2, 0), (DX / 2 - 0.2, DY / 2 - 0.2, 0.8), 'Canvas')
    for y in (-0.8, 0.0, 0.8):
        P.crate(m, 0.0, y, 0.86, s=(0.5, 0.4, 0.2))
    return m


# ====================================================================== ponts
def arch_bridge_wood(m, L, Wd, rise, deck_mat, rail_mat, post_mat, pier_depth=2.6, giboshi=False, n_posts=5):
    """Pont arqué en bois selon Y. Tablier en planches transversales posées sur des poutres."""
    def z(y):
        return rise * (1 - (2 * y / L) ** 2)

    def dz(y):
        return -8 * rise * y / L ** 2
    # poutres maîtresses (segments) + traverses
    seg = 12
    ys = np.linspace(-L / 2, L / 2, seg + 1)
    for gx in (-Wd / 2 + 0.25, 0.0, Wd / 2 - 0.25):
        for a, b in zip(ys, ys[1:]):
            m.beam((gx, a, z(a) - 0.22), (gx, b, z(b) - 0.22), 0.2, 0.3, post_mat, bevel=0.015, ext=0.02)
    # planches
    npl = int(L / 0.24)
    for i in range(npl):
        y0 = -L / 2 + i * L / npl + 0.008
        y1 = -L / 2 + (i + 1) * L / npl - 0.008
        yc = (y0 + y1) / 2
        ang = math.degrees(math.atan(dz(yc)))
        M = chain(T(0, yc, z(yc) - 0.07), Rx(-ang) if False else _rx(ang))
        m.box((-Wd / 2, -(y1 - y0) / 2, 0.0), (Wd / 2, (y1 - y0) / 2, 0.07), deck_mat, M=M, bevel=0.006, grain=0)
    # piles dans l'eau
    for yp in (-L / 4, L / 4):
        for gx in (-Wd / 2 + 0.25, Wd / 2 - 0.25):
            m.cyl((gx, yp, -pier_depth), (gx, yp, z(yp) - 0.37), 0.16, post_mat, seg=12)
        m.box((-Wd / 2 + 0.1, yp - 0.1, z(yp) - 0.65), (Wd / 2 - 0.1, yp + 0.1, z(yp) - 0.37), post_mat)
    # garde-corps
    for gx in (-Wd / 2 + 0.06, Wd / 2 - 0.06):
        yp = np.linspace(-L / 2 + 0.1, L / 2 - 0.1, n_posts)
        for y in yp:
            m.box((gx - 0.07, y - 0.07, z(y) - 0.05), (gx + 0.07, y + 0.07, z(y) + 1.05), rail_mat, bevel=0.012, grain=2)
            if giboshi:
                m.lathe([(0.075, 0), (0.09, 0.06), (0.06, 0.12), (0.075, 0.2), (0.03, 0.3)], (gx, y, z(y) + 1.05), 'Metal_Dark', seg=12)
        for hz, th in ((0.95, 0.1), (0.45, 0.07)):
            for a, b in zip(ys, ys[1:]):
                a2 = max(a, -L / 2 + 0.1)
                b2 = min(b, L / 2 - 0.1)
                m.beam((gx, a2, z(a2) + hz), (gx, b2, z(b2) + hz), 0.09, th, rail_mat, ext=0.02)
    # culées en pierre aux deux extrémités (le tablier y repose)
    for s in (-1, 1):
        m.box((-Wd / 2 - 0.2, s * L / 2 - 0.6 * (s > 0) - 0.0 * (s < 0) + (-0.0 if s > 0 else 0.0) - (0 if s > 0 else 0), -1.6),
              (Wd / 2 + 0.2, s * L / 2 + 0.6 * (s < 0) * 0 + (0.0 if s > 0 else 0.6), -0.2), 'Stone', bevel=0.04) if False else None
        y_in = s * (L / 2 - 0.5)
        y_out = s * (L / 2 + 0.3)
        m.box((-Wd / 2 - 0.25, min(y_in, y_out), -1.8), (Wd / 2 + 0.25, max(y_in, y_out), z(s * (L / 2 - 0.5)) - 0.37), 'Stone', bevel=0.04, col=True)
    # collision du tablier : segments convexes
    for a, b in zip(ys, ys[1:]):
        m.collision_hull([(-Wd / 2, a, z(a) - 0.1), (Wd / 2, a, z(a) - 0.1), (-Wd / 2, b, z(b) - 0.1), (Wd / 2, b, z(b) - 0.1),
                          (-Wd / 2, a, z(a)), (Wd / 2, a, z(a)), (-Wd / 2, b, z(b)), (Wd / 2, b, z(b))])
    for gx in (-Wd / 2 + 0.06, Wd / 2 - 0.06):
        for a, b in zip(ys[::3], ys[3::3]):
            m.collision_hull([(gx - 0.06, a, z(a)), (gx + 0.06, a, z(a)), (gx - 0.06, b, z(b)), (gx + 0.06, b, z(b)),
                              (gx - 0.06, a, z(a) + 1.0), (gx + 0.06, a, z(a) + 1.0), (gx - 0.06, b, z(b) + 1.0), (gx + 0.06, b, z(b) + 1.0)])


def _rx(deg):
    from kit.core import Rx
    return Rx(deg)


@asset('SM_Village_Bridge_Red', 'village', 'Pont rouge central 11 × 4 m, arche +1,2 m, tablier en planches, giboshi')
def bridge_red():
    m = Mesh('SM_Village_Bridge_Red')
    arch_bridge_wood(m, 11.0, 4.0, 1.2, 'Wood_Raw', 'Lacquer_Red', 'Lacquer_Red', giboshi=True, n_posts=6)
    return m


@asset('SM_Village_Bridge_Canal', 'village', 'Passerelle en bois naturel 4,5 × 1,8 m')
def bridge_canal():
    m = Mesh('SM_Village_Bridge_Canal')
    arch_bridge_wood(m, 4.5, 1.8, 0.4, 'Wood_Raw', 'Wood_Raw', 'Wood_Dark', pier_depth=0.9, n_posts=3)
    return m


# ====================================================================== torii & portique
def torii(m, H=5.5, span=4.2, mat='Lacquer_Red', top_mat=W, r=0.26):
    for s in (-1, 1):
        y = s * span / 2
        m.cyl((0, y, 0.0), (0, y, H - 0.55), r, mat, seg=20, r1=r * 0.88)
        m.lathe([(r + 0.12, 0.0), (r + 0.10, 0.25), (r + 0.02, 0.45)], (0, y, 0.0), 'Stone', seg=20)
        m.cyl((0, y, 0.45), (0, y, 0.62), r + 0.025, 'Metal_Dark', seg=20)
    # nuki (traverse basse qui traverse les poteaux)
    zn = H - 1.35
    m.box((-0.12, -span / 2 - 0.65, zn), (0.12, span / 2 + 0.65, zn + 0.3), mat, bevel=0.015)
    # gakuzuka (montant central)
    m.box((-0.1, -0.2, zn + 0.3), (0.1, 0.2, H - 0.55), mat, bevel=0.01)
    # shimaki + kasagi (linteau supérieur aux extrémités relevées)
    hl = span / 2 + 1.0
    m.box((-0.2, -hl + 0.15, H - 0.55), (0.2, hl - 0.15, H - 0.25), mat, bevel=0.015)
    pts = [(-hl - 0.15, 0.32), (-hl * 0.55, 0.06), (0.0, 0.0), (hl * 0.55, 0.06), (hl + 0.15, 0.32)]
    for (ya, za), (yb, zb) in zip(pts, pts[1:]):
        m.beam((0, ya, H - 0.25 + za + 0.12), (0, yb, H - 0.25 + zb + 0.12), 0.5, 0.26, top_mat, bevel=0.02, ext=0.06)


@asset('SM_Village_Torii_Red', 'village', 'Torii rouge laqué patiné, h 5,5 m')
def torii_red():
    m = Mesh('SM_Village_Torii_Red')
    torii(m)
    for s in (-1, 1):
        m.collision_box((0, s * 2.1, 2.5), (0.6, 0.6, 5.0))
    return m


@asset('SM_Village_Gate_South', 'village', 'Portique d\'entrée sud en bois brut, passage 4,5 m')
def gate_south():
    m = Mesh('SM_Village_Gate_South')
    span, H = 4.8, 4.0
    for s in (-1, 1):
        m.box((-0.13, s * span / 2 - 0.13, 0), (0.13, s * span / 2 + 0.13, H), 'Wood_Raw', bevel=0.02, grain=2)
        m.box((-0.3, s * span / 2 - 0.3, 0), (0.3, s * span / 2 + 0.3, 0.3), 'Stone', bevel=0.04)
        # jambes de force
        m.beam((0, s * span / 2, H - 1.3), (0, s * (span / 2 - 0.8), H - 0.35), 0.1, 0.1, 'Wood_Raw')
    m.box((-0.12, -span / 2 - 0.8, H - 0.35), (0.12, span / 2 + 0.8, H), 'Wood_Raw', bevel=0.02)
    m.box((-0.1, -span / 2 - 0.4, H - 1.4), (0.1, span / 2 + 0.4, H - 1.2), 'Wood_Raw', bevel=0.02)
    # petit chapeau en bardeaux
    A.gable_roof(m, 0, 0, H, span + 1.6, 0.24, pitch_deg=30, over=0.45, over_end=0.2, mat='Wood_Shingle', axis='y',
                 tiles=False, gable=False, rafters=0, ridge=True)
    for s in (-1, 1):
        m.collision_box((0, s * span / 2, H / 2), (0.3, 0.3, H))
    return m


# ====================================================================== sanctuaire
@asset('SM_Village_Shrine_Main', 'village', 'Pavillon principal du sanctuaire 11 × 8 m sur terrasse, véranda, toit irimoya')
def shrine_main():
    m = Mesh('SM_Village_Shrine_Main')
    DX, DY = 8.0, 11.0
    # terrasse en dalles (socle) : 1,4 m de débord, 0,5 m de haut
    m.box((-DX / 2 - 2.6, -DY / 2 - 1.6, 0), (DX / 2 + 1.6, DY / 2 + 1.6, 0.5), 'Stone_Clean', bevel=0.05, col=True)
    zf = 1.5  # plancher surélevé
    # pilotis et véranda (engawa) tout autour
    ev = 1.3
    xs = np.linspace(-DX / 2 - ev, DX / 2 + ev, 6)
    ys = np.linspace(-DY / 2 - ev, DY / 2 + ev, 7)
    for x in xs:
        for y in ys:
            if abs(x) < DX / 2 - 0.3 and abs(y) < DY / 2 - 0.3:
                continue
            m.box((x - 0.12, y - 0.12, 0.5), (x + 0.12, y + 0.12, zf - 0.12), W, bevel=0.015, grain=2)
            m.box((x - 0.2, y - 0.2, 0.5), (x + 0.2, y + 0.2, 0.62), 'Stone', bevel=0.03)
    m.box((-DX / 2 - ev - 0.1, -DY / 2 - ev - 0.1, zf - 0.12), (DX / 2 + ev + 0.1, DY / 2 + ev + 0.1, zf), 'Wood_Floor', col=True)
    # poutres de rive du plancher
    for x in (-DX / 2 - ev - 0.1, DX / 2 + ev + 0.1):
        m.box((x - 0.08, -DY / 2 - ev - 0.18, zf - 0.32), (x + 0.08, DY / 2 + ev + 0.18, zf - 0.1), W)
    for y in (-DY / 2 - ev - 0.1, DY / 2 + ev + 0.1):
        m.box((-DX / 2 - ev - 0.18, y - 0.08, zf - 0.32), (DX / 2 + ev + 0.18, y + 0.08, zf - 0.1), W)
    # garde-corps de véranda (ouvert devant l'escalier)
    e = ev - 0.05
    A.railing(m, [(-DX / 2 - e, -1.6), (-DX / 2 - e, -DY / 2 - e), (DX / 2 + e, -DY / 2 - e), (DX / 2 + e, DY / 2 + e),
                  (-DX / 2 - e, DY / 2 + e), (-DX / 2 - e, 1.6)], zf, h=0.8, step=1.6)
    # murs : façade sud en portes à croisillons, côtés et arrière en planches
    walls = A.footprint_walls(DX, DY)
    h = 3.4
    ops = {'S': [dict(u0=0.6 + i * 2.5, u1=0.6 + i * 2.5 + 2.2, z0=zf + 0.1, z1=zf + 2.6, kind='shoji') for i in range(4)],
           'E': [win(2.0, 2.2, 1.0, 1.2, 'bars')], 'W': [win(3.8, 2.2, 1.0, 1.2, 'bars')], 'N': []}
    for sd in A.SIDES:
        a, b = walls[sd]
        o = []
        for x in ops[sd]:
            x = dict(x)
            if sd != 'S':
                x['z0'] += zf; x['z1'] += zf
            o.append(x)
        A.wall(m, a, b, zf, zf + h, t=0.18, openings=o, mat='Plaster' if sd == 'S' else 'Wood_Raw', post=0.24, step=2.4)
    A.ceiling(m, -DX / 2 + 0.09, DX / 2 - 0.09, -DY / 2 + 0.09, DY / 2 - 0.09, zf + h - 0.25)
    # poteaux de véranda portant l'avant-toit (aux angles et au droit des chevrons)
    for x in (-DX / 2 - e + 0.05, DX / 2 + e - 0.05):
        for y in np.linspace(-DY / 2 - e + 0.05, DY / 2 + e - 0.05, 5):
            m.cyl((x, y, zf), (x, y, zf + h + 0.35), 0.11, W, seg=12)
    # sablière extérieure qui reçoit les poteaux et le toit
    for x in (-DX / 2 - e + 0.05, DX / 2 + e - 0.05):
        m.box((x - 0.12, -DY / 2 - e - 0.1, zf + h + 0.18), (x + 0.12, DY / 2 + e + 0.1, zf + h + 0.38), W, bevel=0.015)
    for y in (-DY / 2 - e - 0.05, DY / 2 + e - 0.05):
        m.box((-DX / 2 - e - 0.1, y - 0.07, zf + h + 0.18), (DX / 2 + e + 0.1, y + 0.17, zf + h + 0.38), W, bevel=0.015)
    # toit irimoya : sablière au niveau de la véranda
    sub = Mesh('sub')
    A.hip_roof(sub, 0, 0, zf + h + 0.38, DY + 2 * e, DX + 2 * e, pitch_deg=30, over=1.3, mat='Roof_Slate',
               irimoya=0.5, upturn=0.45)
    m.merge(sub, M=Rz(90))
    # escalier central (bois) de la terrasse à la véranda
    A.stairs(m, -DX / 2 - ev - 0.1 - 1.9, 0, 0.5, zf, 2.6, 1.9, axis='x', sign=1, mat='Wood_Raw')
    # tronc à offrandes (saisen-bako) et cloche
    m.box((-DX / 2 - 0.9, -0.8, zf), (-DX / 2 - 0.3, 0.8, zf + 0.75), W, bevel=0.02)
    m.cyl((-DX / 2 - 0.55, 0, zf + h + 0.18), (-DX / 2 - 0.55, 0, zf + 1.4), 0.03, 'Rope', seg=6)
    m.sphere((-DX / 2 - 0.55, 0, zf + h + 0.05), 0.15, 'Metal_Dark')
    for s in (-1, 1):
        A.toro(m, -DX / 2 - 2.2, s * 2.4, 0.5)
    return m


@asset('SM_Village_Shrine_Annex', 'village', 'Petit pavillon annexe / autel 4 × 3,5 m')
def shrine_annex():
    m = Mesh('SM_Village_Shrine_Annex')
    DX, DY = 3.5, 4.0
    m.box((-DX / 2 - 0.8, -DY / 2 - 0.5, 0), (DX / 2 + 0.5, DY / 2 + 0.5, 0.3), 'Stone_Clean', bevel=0.04, col=True)
    zf = 0.9
    for x in (-DX / 2 + 0.1, DX / 2 - 0.1):
        for y in (-DY / 2 + 0.1, 0, DY / 2 - 0.1):
            m.box((x - 0.1, y - 0.1, 0.3), (x + 0.1, y + 0.1, zf - 0.1), W, grain=2)
    m.box((-DX / 2 - 0.3, -DY / 2 - 0.3, zf - 0.1), (DX / 2 + 0.1, DY / 2 + 0.1, zf), 'Wood_Floor', col=True)
    walls = A.footprint_walls(DX, DY)
    for sd, (a, b) in walls.items():
        ops = [dict(u0=0.8, u1=3.2, z0=zf + 0.05, z1=zf + 2.0, kind='shoji')] if sd == 'S' else []
        A.wall(m, a, b, zf, zf + 2.4, t=0.12, openings=ops, mat='Wood_Raw', step=1.6)
    A.ceiling(m, -DX / 2 + 0.06, DX / 2 - 0.06, -DY / 2 + 0.06, DY / 2 - 0.06, zf + 2.2, beams=1.2)
    A.gable_roof(m, 0, 0, zf + 2.4, DY, DX, pitch_deg=28, over=0.8, over_end=0.6, mat='Roof_Slate', axis='y',
                 gable_mat='Wood_Raw', wall_t=0.12, upturn=0.12)
    A.stairs(m, -DX / 2 - 0.3 - 0.9, 0, 0.3, zf, 1.4, 0.9, mat='Wood_Raw')
    return m


@asset('SM_Kit_StoneStairs_3m', 'kit', 'Volée d\'escalier en pierre 3 m de large, +1,8 m sur 3,6 m, joues latérales')
def kit_stairs():
    m = Mesh('SM_Kit_StoneStairs_3m')
    A.stone_steps(m, -1.8, 0, 0, 1.8, 3.0, 3.6)
    return m


@asset('SM_Kit_StoneWall_6m', 'kit', 'Muret / quai en blocs de pierre moussus, 6 m × 1,6 m')
def kit_wall():
    m = Mesh('SM_Kit_StoneWall_6m')
    A.stone_wall(m, (0, -3), (0, 3), 0, 1.6, t=0.7, seed=3)
    return m
