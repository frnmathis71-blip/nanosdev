"""École : pagode, halls, dortoirs, réserve, portail, enceinte, galeries, pont couvert, bassin,
estrade, pavillon dojo, arène."""
import math
import numpy as np
from kit.core import Mesh, T, Rz, Rx, chain
from kit import archi as A
from kit.archi import win, door
from kit.registry import asset
from . import furniture as F
from . import props as P
from . import props_ext as PX
from . import decor as D
from .village import arch_bridge_wood

W = 'Wood_Dark'


def _rot_merge(m, fn, M):
    sub = Mesh('sub')
    r = fn(sub)
    m.merge(sub, M=M)
    return r


# ====================================================================== pagode
@asset('SM_School_Pagoda', 'school', 'Pagode à 5 étages (~38 m), socle de pierre, rez-de-chaussée visitable')
def pagoda():
    m = Mesh('SM_School_Pagoda')
    m.box((-7.5, -7.5, 0), (7.5, 7.5, 1.2), 'Stone_Clean', bevel=0.05, col=True)
    for s in (-1, 1):
        pass
    A.stone_steps(m, -7.5 - 2.4, 0, 0, 1.2, 3.0, 2.4, axis='x', sign=1, cheek=False)
    z = 1.2
    size = 10.0
    hts = [4.6, 3.8, 3.6, 3.4, 3.2]
    for i, h in enumerate(hts):
        s = size * (1 - 0.09 * i)
        hs = s / 2
        ops = {}
        if i == 0:
            ops = {'S': [door(hs - 1.6, 3.2, 3.0)], 'E': [win(hs - 1.2, 2.4, 1.0, 1.8, 'bars')],
                   'W': [win(hs - 1.2, 2.4, 1.0, 1.8, 'bars')], 'N': [win(hs - 1.2, 2.4, 1.0, 1.8, 'bars')]}
        else:
            ops = {sd: [win(hs - 1.0, 2.0, 0.8, 1.6, 'bars')] for sd in A.SIDES}
        walls = A.footprint_walls(s, s)
        if i == 0:
            m.box((-hs + 0.1, -hs + 0.1, z), (hs - 0.1, hs - 0.1, z + 0.1), 'Wood_Floor', col=True)
        else:
            # balcon (plancher débordant) posé sur le toit du dessous via la tour
            m.box((-hs - 0.8, -hs - 0.8, z), (hs + 0.8, hs + 0.8, z + 0.18), 'Wood_Floor')
            A.railing(m, [(-hs - 0.7, -hs - 0.7), (-hs - 0.7, hs + 0.7), (hs + 0.7, hs + 0.7), (hs + 0.7, -hs - 0.7), (-hs - 0.7, -hs - 0.7)],
                      z + 0.18, h=0.7, step=1.6, post=0.08)
        zw = z + (0.1 if i == 0 else 0.18)
        for sd in A.SIDES:
            a, b = walls[sd]
            o = []
            for x in ops[sd]:
                x = dict(x); x['z0'] += zw; x['z1'] += zw; o.append(x)
            A.wall(m, a, b, zw, zw + h, t=0.2, openings=o, mat='Plaster' if i == 0 else W, post=0.26, step=2.0)
        A.ceiling(m, -hs + 0.1, hs - 0.1, -hs + 0.1, hs - 0.1, zw + h - 0.25, beams=2.0)
        # consoles (tokyō) sous l'avant-toit
        for k in range(-2, 3):
            for sd in range(4):
                M = Rz(90 * sd)
                p = np.array([hs, k * hs / 2.5, zw + h - 0.55])
                q = np.array([hs + 0.8, k * hs / 2.5, zw + h - 0.3])
                pp = M[:3, :3] @ p
                qq = M[:3, :3] @ q
                m.beam(pp, qq, 0.2, 0.22, W, bevel=0.02)
        top = A.hip_roof(m, 0, 0, zw + h, s, s, pitch_deg=24, over=2.4 - 0.15 * i, irimoya=0, upturn=0.55,
                         tiles='ribs', rafters=0.5)
        # tour centrale qui relie au niveau supérieur (traverse le toit)
        z = zw + h + 0.9
        if i < len(hts) - 1:
            s2 = size * (1 - 0.09 * (i + 1)) / 2 - 0.3
            m.box((-s2, -s2, zw + h - 0.2), (s2, s2, z), W)
    # flèche (sōrin) : mât métallique à 9 anneaux
    zt = top
    m.box((-0.6, -0.6, zt - 0.6), (0.6, 0.6, zt + 0.5), 'Roof_Slate', bevel=0.08)
    m.cyl((0, 0, zt + 0.5), (0, 0, zt + 9.0), 0.18, 'Metal_Dark', seg=12)
    for k in range(9):
        zz = zt + 1.4 + k * 0.75
        m.cyl((0, 0, zz), (0, 0, zz + 0.12), 0.55 - 0.02 * k, 'Metal_Dark', seg=16)
    m.sphere((0, 0, zt + 9.2), 0.35, 'Metal_Dark')
    return m


# ====================================================================== hall générique
HALL_T = 0.24


def hall_openings(DX, DY, h, zf=1.0):
    """Ouvertures des murs d'un hall : {côté: [dict(u0, u1, z0, z1, kind)]}.
    Porte de 3,6 m au milieu des côtés S, E, W ; baies shoji de 2,4 m (trumeaux de 2 m pour accrocher le décor) ;
    impostes à croisillons au-dessus de chaque baie et de chaque porte (étage haut : au-dessus de la galerie si h ≥ 8)."""
    out = {}
    zh0 = zf + (5.4 if h >= 8.0 else 4.0)
    zh1 = zf + h - 0.8
    for sd, (a, b) in A.footprint_walls(DX, DY).items():
        L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        o = []
        door = sd != 'N'
        if door:
            o.append(dict(u0=L / 2 - 1.8, u1=L / 2 + 1.8, z0=zf, z1=zf + 3.4, kind='door', leaf_side=1))
        n = int((L - 2.0 + 2.0) // 4.4)
        u0 = (L - (n * 4.4 - 2.0)) / 2
        for i in range(n):
            u = u0 + i * 4.4
            if door and u < L / 2 + 1.8 + 1.0 and u + 2.4 > L / 2 - 1.8 - 1.0:
                continue
            o.append(dict(u0=u, u1=u + 2.4, z0=zf + 0.9, z1=zf + 3.4, kind='shoji'))
        if zh1 - zh0 >= 0.9:
            o += [dict(u0=x['u0'], u1=x['u1'], z0=zh0, z1=zh1, kind='window') for x in list(o)]
        out[sd] = sorted(o, key=lambda x: (x['u0'], x['z0']))
    return out


def hall_room(DX, DY, h, zf=1.0, inset=0.3):
    """Contexte Room (portes et baies, faces intérieures) pour habiller un hall."""
    from . import school_rooms as R
    f = HALL_T / 2
    doors, wins = [], []
    for sd, ops in hall_openings(DX, DY, h, zf).items():
        L = DY if sd in ('S', 'N') else DX
        for o in ops:
            if o['z0'] > zf + 3.5:
                continue
            um, hw = (o['u0'] + o['u1']) / 2, (o['u1'] - o['u0']) / 2
            row = {'S': ('x', -DX / 2 + f, -DY / 2 + um), 'E': ('y', DY / 2 - f, -DX / 2 + um),
                   'N': ('x', DX / 2 - f, DY / 2 - um), 'W': ('y', -DY / 2 + f, DX / 2 - um)}[sd]
            (doors if o['kind'] == 'door' else wins).append(row + (hw,))
    e = f + inset
    return R.Room(-DX / 2 + e, DX / 2 - e, -DY / 2 + e, DY / 2 - e, zf, doors=doors, windows=wins)


def hall(name, DX, DY, h=6.0, interior=None, roof_mat='Roof_Slate'):
    m = Mesh(name)
    zf = 1.0
    ev = 1.5
    # socle de pierre + véranda (engawa) tout autour
    m.box((-DX / 2 - ev - 0.6, -DY / 2 - ev - 0.6, 0), (DX / 2 + ev + 0.6, DY / 2 + ev + 0.6, 0.45), 'Stone_Clean', bevel=0.05, col=True)
    for x in np.linspace(-DX / 2 - ev, DX / 2 + ev, max(3, int((DX + 2 * ev) / 3)) + 1):
        for y in (-DY / 2 - ev, DY / 2 + ev):
            m.box((x - 0.1, y - 0.1, 0.45), (x + 0.1, y + 0.1, zf - 0.1), W, grain=2)
    for y in np.linspace(-DY / 2 - ev, DY / 2 + ev, max(3, int((DY + 2 * ev) / 3)) + 1):
        for x in (-DX / 2 - ev, DX / 2 + ev):
            m.box((x - 0.1, y - 0.1, 0.45), (x + 0.1, y + 0.1, zf - 0.1), W, grain=2)
    m.box((-DX / 2 - ev - 0.15, -DY / 2 - ev - 0.15, zf - 0.1), (DX / 2 + ev + 0.15, DY / 2 + ev + 0.15, zf), 'Wood_Floor', col=True)
    # murs : baies shoji en bas, impostes (ranma) à croisillons en haut
    walls = A.footprint_walls(DX, DY)
    for sd, (a, b) in walls.items():
        A.wall(m, a, b, zf, zf + h, t=0.24, openings=hall_openings(DX, DY, h, zf)[sd], post=0.28, step=2.6, wainscot=1.0)
    A.ceiling(m, -DX / 2 + 0.12, DX / 2 - 0.12, -DY / 2 + 0.12, DY / 2 - 0.12, zf + h - 0.3, beams=2.4)
    # poteaux de véranda + sablière extérieure
    e = ev - 0.05
    for x in np.linspace(-DX / 2 - e, DX / 2 + e, max(3, int((DX + 2 * e) / 3.5)) + 1):
        for y in (-DY / 2 - e, DY / 2 + e):
            m.cyl((x, y, zf), (x, y, zf + h + 0.2), 0.14, W, seg=12)
    for y in np.linspace(-DY / 2 - e, DY / 2 + e, max(3, int((DY + 2 * e) / 3.5)) + 1):
        for x in (-DX / 2 - e, DX / 2 + e):
            m.cyl((x, y, zf), (x, y, zf + h + 0.2), 0.14, W, seg=12)
    m.box((-DX / 2 - e - 0.15, -DY / 2 - e - 0.15, zf + h + 0.2), (DX / 2 + e + 0.15, DY / 2 + e + 0.15, zf + h + 0.42), W) if False else None
    for x in (-DX / 2 - e, DX / 2 + e):
        m.box((x - 0.16, -DY / 2 - e - 0.16, zf + h + 0.2), (x + 0.16, DY / 2 + e + 0.16, zf + h + 0.42), W, bevel=0.015)
    for y in (-DY / 2 - e, DY / 2 + e):
        m.box((-DX / 2 - e + 0.16, y - 0.16, zf + h + 0.2), (DX / 2 + e - 0.16, y + 0.16, zf + h + 0.42), W, bevel=0.015)
    # poutres reliant la sablière extérieure au mur
    for y in np.linspace(-DY / 2, DY / 2, max(2, int(DY / 3.5)) + 1):
        for s in (-1, 1):
            m.box((min(s * DX / 2, s * (DX / 2 + e)), y - 0.1, zf + h + 0.0), (max(s * DX / 2, s * (DX / 2 + e)), y + 0.1, zf + h + 0.22), W)
    # toit irimoya sur l'ensemble véranda comprise
    big = DX > 20 or DY > 20
    if DY >= DX:
        _rot_merge(m, lambda s: A.hip_roof(s, 0, 0, zf + h + 0.42, DY + 2 * e, DX + 2 * e, pitch_deg=29, over=1.8,
                                            mat=roof_mat, irimoya=0.55, upturn=0.5, tiles='ribs' if big else True), Rz(90))
    else:
        A.hip_roof(m, 0, 0, zf + h + 0.42, DX + 2 * e, DY + 2 * e, pitch_deg=29, over=1.8, mat=roof_mat, irimoya=0.55,
                   upturn=0.5, tiles='ribs' if big else True)
    # escaliers d'accès (sud et nord) + garde-corps de véranda
    A.stairs(m, -DX / 2 - ev - 0.15 - 1.6, 0, 0.45, zf, 4.0, 1.6, axis='x', sign=1, mat='Wood_Raw')
    A.stone_steps(m, -DX / 2 - ev - 0.6 - 1.4 - 1.6 + 0.0, 0, 0, 0.45, 4.4, 1.4, cheek=False) if False else None
    m.box((-DX / 2 - ev - 0.6 - 2.4, -2.6, 0), (-DX / 2 - ev - 0.6, 2.6, 0.45), 'Stone_Clean', bevel=0.04, col=True) if False else None
    return m, zf


@asset('SM_School_Refectory', 'school', 'Réfectoire 20 × 36 m (h 6 m) : salle, cuisine, véranda')
def refectory():
    m, zf = hall('SM_School_Refectory', 20.0, 36.0, h=6.0)
    return m


@asset('SM_School_Refectory_Furniture', 'school', 'Mobilier du réfectoire (même pivot)')
def refectory_f():
    m = Mesh('SM_School_Refectory_Furniture')
    z = 1.0
    for x in (-6.0, -1.0):
        for y in (-10.5, 0.0, 10.5):
            F.long_table(m, x, y, z, L=8.0, wd=1.2, rot=0)
    # cuisine au nord : plans de travail, fourneaux en pierre, jarres, tonneaux
    m.box((7.5, -16.0, z), (9.6, 16.0, z + 0.9), 'Wood_Raw', bevel=0.01)
    for y in (-12.0, -6.0, 6.0, 12.0):
        m.box((6.0, y - 1.2, z), (7.2, y + 1.2, z + 0.85), 'Stone', bevel=0.04)
        m.cyl((6.6, y, z + 0.85), (6.6, y, z + 1.1), 0.45, 'Metal_Dark', seg=16)
    for y in np.linspace(-15, 15, 9):
        P.jar(m, 9.2, y, z + 0.9, 0.5, 0.2)
    for y in (-3.0, -1.8, 1.8, 3.0):
        P.barrel(m, 8.8, y, z)
    for x in (-8.0, -3.0, 2.0):
        for y in (-13.0, 0.0, 13.0):
            A.hanging_lantern_box(m, x, y, z + 6.0 - 0.3 - 0.22, s=0.4, h=0.6)
    # décor : rouleaux, bannières et horloge sur les trumeaux entre les baies (tirés au hasard)
    r = hall_room(20.0, 36.0, 6.0)
    for sd in ('x0', 'y0', 'y1'):
        r.hang(m, sd, ['scroll', 'scroll', 'banner', 'clock'], gap=0.3, skip=0.2, a1=5.5 if sd != 'x0' else None)
    for i, x in enumerate((-6.0, -1.0)):
        for j, y in enumerate((-10.5, 0.0, 10.5)):
            if (i + j) % 2:
                D.tea_set(m, x, y - 1.5, z + 0.78, rot=0)
            else:
                D.ikebana(m, x, y + 1.5, z + 0.78, s=0.45)
    for (x, y) in ((-9.3, -17.3), (-9.3, 17.3), (5.0, -17.3), (5.0, 17.3)):
        PX.potted_plant(m, x, y, z, 'pine' if x < 0 else 'bamboo', s=0.9)
    D.umbrella_stand(m, -9.4, 2.6, z)
    D.umbrella_stand(m, -9.4, -2.6, z)
    m.tags = ['free'] * len(m.V)
    return m


@asset('SM_School_Gym', 'school', 'Gymnase / dojo couvert 26 × 36 m (h 8,2 m) : parquet, râteliers, makiwara, kamiza')
def gym():
    m, zf = hall('SM_School_Gym', 26.0, 36.0, h=8.2)
    z = zf
    for y in (-12.0, -4.0, 4.0, 12.0):
        F.weapon_rack(m, 12.5, y, z, rot=180, L=3.0)
    for y in (-16.0, -13.0, 13.0, 16.0):
        F.makiwara(m, 10.0, y, z)
    for x in (-9.0, -5.0, -1.0, 3.0):
        F.makiwara(m, x, -17.2, z)
        F.makiwara(m, x, 17.2, z)
    # aire de combat tracée au sol
    for (x0, x1, y0, y1) in ((-8.0, 6.0, -7.0, -6.92), (-8.0, 6.0, 6.92, 7.0), (-8.0, -7.92, -7.0, 7.0), (5.92, 6.0, -7.0, 7.0)):
        m.box((x0, y0, z), (x1, y1, z + 0.006), 'Chalk')
    # kamiza : estrade d'honneur au nord
    m.box((11.0, -4.0, z), (12.85, 4.0, z + 0.3), W, bevel=0.02)
    m.box((12.8, -1.0, z + 1.2), (12.85, 1.0, z + 3.4), 'Paper')
    return m


LIB_DX, LIB_DY, LIB_GAL = 22.0, 30.0, 4.0


@asset('SM_School_Library', 'school', 'Bibliothèque 22 × 30 m sur 2 niveaux de 4,5 m : galerie en mezzanine autour d\'un vide central')
def library():
    m, zf = hall('SM_School_Library', LIB_DX, LIB_DY, h=9.0)
    hx, hy, g = LIB_DX / 2 - 0.12, LIB_DY / 2 - 0.12, LIB_GAL
    z1 = zf + 4.5
    # galerie : plancher en couronne, vide central, garde-corps, poteaux
    A.slab(m, -hx, hx, -hy, hy, z1 - 0.35, z1, 'Wood_Floor', holes=[(-hx + g, hx - g, -hy + g, hy - g)], under='Wood_Raw')
    X, Y = hx - g - 0.1, hy - g - 0.1
    A.railing(m, [(-X, -4.0), (-X, -Y), (X, -Y), (X, Y), (-X, Y), (-X, -2.0)], z1, h=1.05)
    for (y0, y1) in ((-Y, -4.0), (-2.0, Y)):
        m.collision_box((-X, (y0 + y1) / 2, z1 + 0.55), (0.15, y1 - y0, 1.1))
    for (x0, x1, y0, y1) in ((-hx + g, hx - g, -hy + g + 0.1, -hy + g + 0.1), (-hx + g, hx - g, hy - g - 0.1, hy - g - 0.1),
                             (hx - g - 0.1, hx - g - 0.1, -hy + g, hy - g)):
        m.collision_box(((x0 + x1) / 2, (y0 + y1) / 2, z1 + 0.55), (max(0.15, x1 - x0), max(0.15, y1 - y0), 1.1))
    for x in (-hx + g, hx - g):
        for y in np.linspace(-hy + g, hy - g, 4):
            m.cyl((x, y, zf), (x, y, z1 - 0.35), 0.22, W, seg=14)
            m.collision_box((x, y, zf + 1.9), (0.44, 0.44, 3.8))
    # escalier droit dans le vide central, débouche sur la galerie ouest (ouverture du garde-corps)
    A.stairs(m, -hx + g + 7.6, -3.0, zf, z1, 1.8, 7.6, axis='x', sign=-1, mat=W)
    return m


@asset('SM_School_Library_Furniture', 'school', 'Mobilier de la bibliothèque (même pivot)')
def library_f():
    m = Mesh('SM_School_Library_Furniture')
    hx, hy, g = LIB_DX / 2 - 0.12, LIB_DY / 2 - 0.12, LIB_GAL
    for z, hh in ((1.0, 3.4), (5.5, 2.6)):
        # rayonnages en épis dans la couronne (galerie) et contre les murs
        for i, y in enumerate(np.arange(-hy + 2.5, hy - 1.5, 2.6)):
            for s in (-1, 1):
                F.shelf(m, s * (hx - 2.2), y, z, rot=0, w=3.0, h=hh, d=0.5, seed=i * 2 + (s > 0) + int(z),
                        kind='books' if i % 3 else 'scrolls')
        for i, x in enumerate(np.arange(-hx + g + 1.5, hx - g - 1.0, 2.6)):
            for s in (-1, 1):
                F.shelf(m, x, s * (hy - 2.2), z, rot=90, w=2.4, h=hh, d=0.5, seed=40 + i * 2 + (s > 0) + int(z),
                        kind='books' if i % 3 else 'scrolls')
    # tables de lecture au rez-de-chaussée, sous le vide central
    for i, x in enumerate((-1.5, 3.5)):
        for j, y in enumerate((-6.0, 1.0, 7.0)):
            F.long_table(m, x, y, 1.0, L=4.0, wd=1.2, rot=0)
            if (i + j) % 2:
                D.ikebana(m, x, y, 1.78, s=0.4)
            else:
                D.tea_set(m, x, y + 1.0, 1.78)
    for (x, y) in ((-1.5, -11.0), (3.5, -11.0), (-1.5, 11.0), (3.5, 11.0)):
        PX.potted_plant(m, x, y, 1.0, 'ball', s=0.9)
    for x in (-4.0, 0.0, 4.0):
        for y in (-7.0, 0.0, 7.0):
            A.hanging_lantern_box(m, x, y, 1.0 + 9.0 - 0.3 - 0.22 - 2.5, s=0.45, h=0.7)
    m.tags = ['free'] * len(m.V)
    return m


# ====================================================================== dortoirs
DORM = dict(DX=16.0, DY=44.0, fh=4.2, RW=4.0)
TEACH = dict(DX=14.0, DY=26.0, fh=4.2, RW=6.0)


@asset('SM_School_Dorm', 'school', 'Dortoir 16 × 44 m, 2 niveaux de 4,2 m : 36 chambres, couloir central, 2 escaliers (garçons et filles)')
def dorm():
    return _dorm('SM_School_Dorm', **DORM)


@asset('SM_School_TeacherHouse', 'school', 'Logements des professeurs 14 × 26 m, 2 niveaux de 4,2 m : 12 appartements de 6 m')
def teacher_house():
    return _dorm('SM_School_TeacherHouse', **TEACH)


def _dorm(name, DX, DY, fh, RW):
    m = Mesh(name)
    ROOM_W = RW
    zf = 0.6
    m.box((-DX / 2 - 0.3, -DY / 2 - 0.3, 0), (DX / 2 + 0.3, DY / 2 + 0.3, zf - 0.05), 'Stone', bevel=0.04, col=True)
    walls = A.footprint_walls(DX, DY)
    nrooms = int((DY - 8.0) / ROOM_W)   # 2 cages d'escalier de 4 m aux extrémités
    corr = 2.4
    for lvl in range(2):
        z0 = zf + lvl * fh
        z1 = z0 + fh - (0.3 if lvl == 0 else 0.0)
        for sd in A.SIDES:
            a, b = walls[sd]
            L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            o = []
            if sd in ('S', 'N'):
                # une fenêtre par chambre
                for i in range(nrooms):
                    u = 4.0 + i * ROOM_W + 1.0
                    o.append(dict(u0=u, u1=u + 2.0, z0=z0 + 0.9, z1=z0 + 2.3, kind='window'))
                if sd == 'S' and lvl == 0:
                    pass
            else:
                if lvl == 0:
                    o.append(dict(u0=L / 2 - 1.0, u1=L / 2 + 1.0, z0=z0, z1=z0 + 2.3, kind='door', leaf_side=1))
                else:
                    o.append(dict(u0=L / 2 - 1.0, u1=L / 2 + 1.0, z0=z0 + 1.0, z1=z0 + 2.3, kind='window'))
            A.wall(m, a, b, z0, z1, t=0.2, openings=o, step=2.0)
        # plancher
        if lvl == 0:
            m.box((-DX / 2 + 0.1, -DY / 2 + 0.1, z0 - 0.05), (DX / 2 - 0.1, DY / 2 - 0.1, z0), 'Wood_Floor', col=True)
        else:
            holes = [(-corr / 2 - 0.05, corr / 2 + 0.05 + 0.0, -DY / 2 + 0.1, -DY / 2 + 4.0 - 0.1) if False else
                     (-DX / 2 + 0.1, -corr / 2, -DY / 2 + 0.6, -DY / 2 + 3.6),
                     (corr / 2, DX / 2 - 0.1, DY / 2 - 3.6, DY / 2 - 0.6)]
            A.slab(m, -DX / 2 + 0.1, DX / 2 - 0.1, -DY / 2 + 0.1, DY / 2 - 0.1, z0 - 0.3, z0, 'Wood_Floor', holes=holes, under='Wood_Raw')
        # cloisons de couloir (x = ±corr/2) avec une porte par chambre
        for s in (-1, 1):
            x = s * corr / 2
            o = []
            for i in range(nrooms):
                yy = -DY / 2 + 4.0 + i * ROOM_W
                u = (yy - (-DY / 2 + 4.0)) + 1.2
                o.append(dict(u0=u, u1=u + 1.5, z0=z0, z1=z0 + 2.25, kind='door', leaf_side=1 if s > 0 else -1))
            a, b = (x, -DY / 2 + 4.0), (x, DY / 2 - 4.0)
            if s < 0:
                A.wall(m, b, a, z0, z1, t=0.14, openings=[dict(oo, u0=(DY - 8.0) - oo['u1'], u1=(DY - 8.0) - oo['u0']) for oo in o],
                       post=0.14, step=2.0, rails=False)
            else:
                A.wall(m, a, b, z0, z1, t=0.14, openings=o, post=0.14, step=2.0, rails=False)
            # cloisons entre chambres
            for i in range(nrooms + 1):
                yy = -DY / 2 + 4.0 + i * ROOM_W
                xa, xb = (corr / 2 + 0.07, DX / 2 - 0.1) if s > 0 else (-DX / 2 + 0.1, -corr / 2 - 0.07)
                m.box((xa, yy - 0.06, z0), (xb, yy + 0.06, z1), 'Plaster')
                m.collision_box(((xa + xb) / 2, yy, (z0 + z1) / 2), (xb - xa, 0.12, z1 - z0))
        # escaliers dans les cages (extrémités)
        if lvl == 0:
            A.stairs(m, -DX / 2 + 0.6 + 0.0, -DY / 2 + 2.1, z0, z0 + fh, 2.6, 5.6, axis='x', sign=1, mat=W) if False else None
            A.stairs(m, -corr / 2 - 5.2, -DY / 2 + 2.1, z0, z0 + fh, 2.8, 5.0, axis='x', sign=1, mat=W)
            A.stairs(m, corr / 2 + 5.2, DY / 2 - 2.1, z0, z0 + fh, 2.8, 5.0, axis='x', sign=-1, mat=W)
    A.ceiling(m, -DX / 2 + 0.1, DX / 2 - 0.1, -DY / 2 + 0.1, DY / 2 - 0.1, zf + 2 * fh - 0.55, beams=2.0)
    ztop = zf + 2 * fh - 0.3
    _rot_merge(m, lambda s: A.hip_roof(s, 0, 0, ztop, DY, DX, pitch_deg=27, over=1.4, mat='Roof_Slate', irimoya=0.6,
                                        upturn=0.3, tiles='ribs'), Rz(90))
    # auvent du rez-de-chaussée (côtés longs)
    tan = math.tan(math.radians(22))
    for s in (-1, 1):
        A.roof_plane(m, (s * (DX / 2 + 1.2), 0, zf + fh - 0.5 - 1.2 * tan), (0, 1), (-s, 0), 1.2, 1.2 * tan,
                     lambda v: -DY / 2 - 0.3, lambda v: DY / 2 + 0.3, mat='Roof_Slate', tiles='ribs', rafters=0.6, wall_d=1.2)
    for s in (-1, 1):
        m.box((s * DX / 2 - 0.4 * (s < 0) + 0.0, -0.9, 0), (s * DX / 2 + 0.4 * (s > 0), 0.9, zf - 0.2), 'Stone', bevel=0.03) if False else None
        m.box((min(s * DX / 2, s * (DX / 2 + 0.7)), -1.2, 0) if False else (-0.0, 0, 0), (0, 0, 0), 'Stone') if False else None
    for y in (-1.3, 1.3):
        pass
    # marches devant les portes des pignons
    for s in (-1, 1):
        y0, y1 = sorted((s * DY / 2, s * (DY / 2 + 0.8)))
        m.box((-1.2, y0, 0), (1.2, y1, zf - 0.2), 'Stone', bevel=0.03, col=True)
    return m


@asset('SM_School_Dorm_Furniture', 'school', 'Mobilier des 36 chambres du dortoir (même pivot)')
def dorm_f():
    return _dorm_f('SM_School_Dorm_Furniture', **DORM)


@asset('SM_School_TeacherHouse_Furniture', 'school', 'Mobilier des appartements des professeurs (même pivot)')
def teacher_f():
    return _dorm_f('SM_School_TeacherHouse_Furniture', **TEACH)


def _dorm_f(name, DX, DY, fh, RW):
    m = Mesh(name)
    ROOM_W = RW
    nrooms = int((DY - 8.0) / ROOM_W)
    for lvl in range(2):
        z = 0.6 + lvl * fh
        for s in (-1, 1):
            for i in range(nrooms):
                yy = -DY / 2 + 4.0 + i * ROOM_W + ROOM_W / 2
                xo = s * (DX / 2 - 0.4)
                F.tatami_floor(m, min(s * 1.4, s * (DX / 2 - 0.15)), max(s * 1.4, s * (DX / 2 - 0.15)), yy - ROOM_W / 2 + 0.1, yy + ROOM_W / 2 - 0.1, z)
                F.futon(m, s * (DX / 2 - 1.8), yy - 0.9, z + 0.05, rot=0)
                F.desk(m, s * (DX / 2 - 0.55), yy + 1.0, z + 0.05, rot=180 if s > 0 else 0, w=1.0, d=0.6)
                F.chair(m, s * (DX / 2 - 1.2), yy + 1.0, z + 0.05, rot=0 if s > 0 else 180)
                F.shelf(m, s * 1.9, yy + 1.45, z + 0.05, rot=-90 if s > 0 else 90, w=0.9, h=1.8, d=0.35, seed=i + lvl * 50)
                # touche personnelle : rouleau au-dessus du futon, coussins, petite commode ou plante
                D.kakejiku(m, s * (DX / 2 - 1.8), yy - ROOM_W / 2 + 0.06, z + 0.05, 90.0, w=0.45, h=1.1,
                           mat=('Scroll_Ink', 'Calligraphy')[(i + lvl) % 2], top=2.3)
                D.zabuton(m, s * (DX / 2 - 4.0), yy + 0.1, z + 0.05, mat=('Cloth_Indigo', 'Lacquer_Red')[i % 2])
                if (i + lvl) % 3 == 0:
                    PX.potted_plant(m, s * (DX / 2 - 0.45), yy - ROOM_W / 2 + 0.45, z + 0.05, 'ball', s=0.55)
                elif (i + lvl) % 3 == 1:
                    D.tansu(m, s * (DX / 2 - 0.12), yy + 0.05, z + 0.05, 180.0 if s > 0 else 0.0, w=0.6, h=0.6, d=0.35, seed=i)
                A.hanging_lantern_box(m, s * (DX / 2 - 2.6), yy, z + fh - 0.3 - (0.3 if lvl == 0 else 0.55) - 0.05, s=0.3, h=0.4)
    m.tags = ['free'] * len(m.V)
    return m


# ====================================================================== réserve d'armes maudites (kura)
@asset('SM_School_Storehouse', 'school', 'Entrepôt kura 10 × 12 m (réserve d\'armes maudites, archives scellées) : murs épais, porte blindée, talismans')
def storehouse():
    m = Mesh('SM_School_Storehouse')
    DX, DY = 10.0, 12.0
    m.box((-DX / 2 - 0.4, -DY / 2 - 0.4, 0), (DX / 2 + 0.4, DY / 2 + 0.4, 0.9), 'Stone', bevel=0.05, col=True)
    walls = A.footprint_walls(DX, DY)
    z0, h = 0.9, 7.0
    for sd, (a, b) in walls.items():
        L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        o = []
        if sd == 'S':
            o.append(dict(u0=L / 2 - 1.0, u1=L / 2 + 1.0, z0=z0, z1=z0 + 2.4, kind='open'))
        for u in (L / 4 - 0.4, 3 * L / 4 - 0.4):
            o.append(dict(u0=u, u1=u + 0.8, z0=z0 + 4.4, z1=z0 + 5.2, kind='bars'))
        A.wall(m, a, b, z0, z0 + h, t=0.5, openings=o, frame=False, mat='Plaster', wainscot=1.8, wmat='Wood_Dark')
    # bandeau en pierre (namako) en pied de mur et cordon
    for sd, (a, b) in walls.items():
        M, L = A._frame(a, b)
        m.box((-0.1, 0.25, z0 + 3.4), (L + 0.1, 0.36, z0 + 3.55), 'Plaster', M=M)
    # porte blindée (deux battants épais ouverts) + encadrement
    m.box((-DX / 2 - 0.45, -1.3, z0), (-DX / 2 - 0.25, 1.3, z0 + 0.1), 'Stone_Clean')
    for s in (-1, 1):
        m.box((-DX / 2 - 0.55, s * 1.0 - 0.2 * (s > 0) + (0.0 if s > 0 else -0.0), z0), (-DX / 2 - 0.25, s * 1.0 + 0.2 * (s < 0) * 0 + (0.2 if s > 0 else 0.0) - (0.0), z0 + 2.6), W) if False else None
        m.box((-DX / 2 - 0.6, min(s * 1.0, s * 1.25), z0), (-DX / 2 - 0.25, max(s * 1.0, s * 1.25), z0 + 2.6), W, bevel=0.02)
        # battant ouvert à 90°, plaqué contre la façade
        m.box((-DX / 2 - 0.62 - 0.16, min(s * 1.25, s * 2.25), z0 + 0.02), (-DX / 2 - 0.62, max(s * 1.25, s * 2.25), z0 + 2.4), 'Plaster', bevel=0.03)
        for zz in (z0 + 0.5, z0 + 1.2, z0 + 1.9):
            m.box((-DX / 2 - 0.8, min(s * 1.3, s * 2.2), zz), (-DX / 2 - 0.77, max(s * 1.3, s * 2.2), zz + 0.06), 'Metal_Dark')
    m.box((-DX / 2 - 0.6, -1.25, z0 + 2.6), (-DX / 2 - 0.25, 1.25, z0 + 2.9), W, bevel=0.02)
    # talismans (ofuda) collés autour de la porte
    rng = np.random.default_rng(13)
    for i in range(14):
        y = rng.uniform(-2.5, 2.5)
        zz = rng.uniform(z0 + 0.4, z0 + 3.2)
        if abs(y) < 1.3 and zz < z0 + 2.9:
            continue
        m.box((-DX / 2 - 0.27, y - 0.05, zz - 0.18), (-DX / 2 - 0.255, y + 0.05, zz + 0.18), 'Paper')
    # plancher intérieur + étage
    m.box((-DX / 2 + 0.25, -DY / 2 + 0.25, z0), (DX / 2 - 0.25, DY / 2 - 0.25, z0 + 0.06), 'Wood_Floor', col=True)
    A.slab(m, -DX / 2 + 0.25, DX / 2 - 0.25, -DY / 2 + 0.25, DY / 2 - 0.25, z0 + 3.3, z0 + 3.55, 'Wood_Floor',
           holes=[(0.5, DX / 2 - 0.25, DY / 2 - 1.6, DY / 2 - 0.25)], under='Wood_Raw')
    A.stairs(m, 0.5, DY / 2 - 0.95, z0 + 0.06, z0 + 3.55, 1.2, 3.2, axis='x', sign=1, mat=W)
    for zz in (z0 + 0.06, z0 + 3.55):
        F.weapon_rack(m, DX / 2 - 0.6, -3.0, zz, rot=180, L=3.0)
        F.weapon_rack(m, -DX / 2 + 0.6, 2.5, zz, rot=0, L=3.0)
        for y in (-4.5, -1.5, 1.0):
            m.box((-0.6, y - 0.45, zz), (0.6, y + 0.45, zz + 0.7), 'Lacquer_Red', bevel=0.03)  # coffres laqués scellés
            m.box((-0.62, y - 0.05, zz), (0.62, y + 0.05, zz + 0.72), 'Paper')
    A.ceiling(m, -DX / 2 + 0.25, DX / 2 - 0.25, -DY / 2 + 0.25, DY / 2 - 0.25, z0 + h - 0.3, beams=1.5)
    A.gable_roof(m, 0, 0, z0 + h, DY, DX, pitch_deg=28, over=0.9, over_end=0.7, mat='Roof_Slate', axis='y', wall_t=0.5,
                 upturn=0.0)
    return m


# ====================================================================== portail, enceinte, galeries
@asset('SM_School_MainGate', 'school', 'Portail principal couvert (passage 6 m), battants ouverts, toit irimoya, murets crépis')
def main_gate():
    m = Mesh('SM_School_MainGate')
    span, H = 6.4, 5.6
    for s in (-1, 1):
        for x in (-1.6, 1.6):
            m.box((x - 0.5, s * span / 2 - 0.5, 0), (x + 0.5, s * span / 2 + 0.5, 0.4), 'Stone', bevel=0.05)
            m.cyl((x, s * span / 2, 0.4), (x, s * span / 2, H), 0.3, W, seg=16)
        # battants ouverts (plaqués vers l'intérieur)
        y0 = s * (span / 2 - 0.35)
        m.box((0.4, min(y0, y0 - s * 2.9), 0.05), (0.55, max(y0, y0 - s * 2.9), 4.2), W, bevel=0.02) if False else None
        m.box((-1.25, min(s * span / 2 - s * 0.32, s * span / 2 - s * 0.47), 0.05), (1.8, max(s * span / 2 - s * 0.32, s * span / 2 - s * 0.47), 4.3), W, bevel=0.02)
        for zz in (0.6, 2.2, 3.8):
            m.box((-1.25, min(s * span / 2 - s * 0.47, s * span / 2 - s * 0.52), zz), (1.8, max(s * span / 2 - s * 0.47, s * span / 2 - s * 0.52), zz + 0.12), 'Metal_Dark')
        # murets crépis de part et d'autre, chaperon tuilé
        yw0, yw1 = sorted((s * (span / 2 + 0.3), s * (span / 2 + 6.0)))
        m.box((-0.6, yw0, 0), (0.6, yw1, 0.9), 'Stone', bevel=0.04)
        m.box((-0.45, yw0, 0.9), (0.45, yw1, 2.8), 'Plaster', col=True)
        A.gable_roof(m, 0, (yw0 + yw1) / 2, 2.8, yw1 - yw0, 0.9, pitch_deg=30, over=0.35, over_end=0.0, mat='Roof_Slate',
                     axis='y', gable=False, rafters=0)
    for x in (-1.6, 1.6):
        m.box((x - 0.25, -span / 2 - 0.6, H - 1.6), (x + 0.25, span / 2 + 0.6, H - 1.1), W, bevel=0.02)
        m.box((x - 0.3, -span / 2 - 0.9, H), (x + 0.3, span / 2 + 0.9, H + 0.4), W, bevel=0.02)
    for s in (-1, 1):
        m.box((-2.2, s * span / 2 - 0.3, H - 0.3), (2.2, s * span / 2 + 0.3, H), W, bevel=0.02)
    # plaque (nom de l'école) au-dessus du passage
    m.box((1.85, -1.0, H - 1.05), (1.95, 1.0, H - 0.25), W)
    _rot_merge(m, lambda s: A.hip_roof(s, 0, 0, H + 0.4, span + 1.8, 3.8, pitch_deg=32, over=1.4, mat='Roof_Slate',
                                        irimoya=0.55, upturn=0.45), Rz(90))
    for s in (-1, 1):
        for x in (-1.6, 1.6):
            m.collision_box((x, s * span / 2, H / 2), (0.6, 0.6, H))
    return m


@asset('SM_School_EnclosureWall_8m', 'kit', 'Mur d\'enceinte 8 m : soubassement pierre, crépi, chaperon de tuiles (h 3,6 m)')
def enclosure_wall():
    m = Mesh('SM_School_EnclosureWall_8m')
    A.stone_wall(m, (0, -4.0), (0, 4.0), 0, 1.4, t=1.0, seed=5)
    m.box((-0.35, -4.0, 1.4), (0.35, 4.0, 3.1), 'Plaster', col=True)
    for y in np.arange(-3.6, 4.0, 1.8):
        m.box((-0.38, y - 0.08, 1.4), (0.38, y + 0.08, 3.1), W)
    m.box((-0.38, -4.0, 1.4), (0.38, 4.0, 1.5), W)
    A.gable_roof(m, 0, 0, 3.1, 8.0, 0.7, pitch_deg=30, over=0.4, over_end=0.0, mat='Roof_Slate', axis='y', gable=False,
                 rafters=0.0)
    m.box((-0.35, -4.0, 3.05), (0.35, 4.0, 3.25), 'Plaster')
    return m


@asset('SM_School_RetainingWall_8m', 'kit', 'Mur de soutènement en blocs (ishigaki) 8 m × 4 m, léger fruit')
def retaining_wall():
    m = Mesh('SM_School_RetainingWall_8m')
    A.stone_wall(m, (0, -4.0), (0, 4.0), 0, 4.0, t=1.2, block=(1.0, 0.5), batter=0.3, seed=8)
    return m


@asset('SM_School_CoveredWalkway_8m', 'kit', 'Galerie couverte (kairō) 8 m : plancher surélevé, poteaux, toit tuilé')
def walkway():
    m = Mesh('SM_School_CoveredWalkway_8m')
    L, Wd = 8.0, 3.2
    for y in (-L / 2, 0.0, L / 2):
        for x in (-Wd / 2, Wd / 2):
            m.box((x - 0.3, y - 0.3, 0), (x + 0.3, y + 0.3, 0.3), 'Stone', bevel=0.03)
            m.cyl((x, y, 0.3), (x, y, 3.3), 0.13, W, seg=12)
    m.box((-Wd / 2 - 0.1, -L / 2, 0.3), (Wd / 2 + 0.1, L / 2, 0.45), 'Wood_Floor', col=True)
    for x in (-Wd / 2, Wd / 2):
        m.box((x - 0.15, -L / 2, 3.3), (x + 0.15, L / 2, 3.55), W)
        m.box((x - 0.06, -L / 2, 0.45), (x + 0.06, L / 2, 0.55), W)
    for y in (-L / 2 + 0.15, 0.0, L / 2 - 0.15):
        m.box((-Wd / 2, y - 0.1, 3.3), (Wd / 2, y + 0.1, 3.55), W)
    A.gable_roof(m, 0, 0, 3.55, L, Wd, pitch_deg=26, over=0.9, over_end=0.0, mat='Roof_Slate', axis='y', gable=False,
                 rafters=0.5)
    return m


@asset('SM_School_CoveredBridge', 'school', 'Pont de bois couvert, portée 20 m × 4 m, toit tuilé')
def covered_bridge():
    m = Mesh('SM_School_CoveredBridge')
    L, Wd, rise = 20.0, 4.0, 1.0
    arch_bridge_wood(m, L, Wd, rise, 'Wood_Floor', W, W, pier_depth=4.0, n_posts=9)

    def z(y):
        return rise * (1 - (2 * y / L) ** 2)
    # poteaux de toiture le long des garde-corps
    for gx in (-Wd / 2 + 0.06, Wd / 2 - 0.06):
        for y in np.linspace(-L / 2 + 0.1, L / 2 - 0.1, 9):
            m.box((gx - 0.08, y - 0.08, z(y) + 1.0), (gx + 0.08, y + 0.08, rise + 3.0), W, grain=2)
        m.box((gx - 0.14, -L / 2, rise + 3.0), (gx + 0.14, L / 2, rise + 3.25), W)
    for y in np.linspace(-L / 2 + 0.1, L / 2 - 0.1, 9):
        m.box((-Wd / 2, y - 0.1, rise + 3.0), (Wd / 2, y + 0.1, rise + 3.25), W)
    A.gable_roof(m, 0, 0, rise + 3.25, L, Wd, pitch_deg=28, over=0.8, over_end=0.6, mat='Roof_Slate', axis='y',
                 gable=False, rafters=0.5, upturn=0.0)
    return m


@asset('SM_School_Pond', 'school', 'Bassin 22 × 12 m : bordure de rochers, fond (l\'eau se pose dans Unreal à z = -0,3 m)')
def pond():
    m = Mesh('SM_School_Pond')
    a, b = 11.0, 6.0
    n = 48
    rng = np.random.default_rng(21)
    # fond
    poly = [(a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n)) for i in range(n)]
    m.prism(poly, -1.1, -0.9, 'Earth')
    # berge : anneau de blocs + rochers
    for i in range(n):
        t0 = 2 * math.pi * i / n
        t1 = 2 * math.pi * (i + 1) / n
        pin = [(a * math.cos(t), b * math.sin(t)) for t in (t0, t1)]
        pout = [((a + 1.2) * math.cos(t), (b + 1.2) * math.sin(t)) for t in (t1, t0)]
        m.prism(pin + pout, -1.1, 0.05, 'Stone')
        if i % 2 == 0:
            r = 0.4 + rng.random() * 0.5
            tm = (t0 + t1) / 2
            c = ((a + 0.5) * math.cos(tm), (b + 0.5) * math.sin(tm), 0.0)
            m.sphere(c, r, 'Stone', seg=9, rings=6, sz=0.55)
    m.collision_box((0, 0, -1.0), (2 * a, 2 * b, 0.2))
    return m


# ====================================================================== terrain d'entraînement & place
@asset('SM_School_Estrade', 'school', 'Estrade cérémonielle 9,5 × 6,5 m (+1,15 m), 3 escaliers, pupitre, auvent tuilé sur 4 piliers')
def estrade():
    m = Mesh('SM_School_Estrade')
    DX, DY, H = 6.5, 9.5, 1.15
    # plateforme : soubassement bois massif
    m.box((-DX / 2, -DY / 2, 0), (DX / 2, DY / 2, H - 0.1), W, col=True)
    for x in np.linspace(-DX / 2, DX / 2, 5):
        for y in (-DY / 2, DY / 2):
            m.box((x - 0.1, y - 0.1, 0), (x + 0.1, y + 0.1, H - 0.1), 'Wood_Raw', grain=2)
    m.box((-DX / 2 - 0.05, -DY / 2 - 0.05, H - 0.1), (DX / 2 + 0.05, DY / 2 + 0.05, H), 'Wood_Floor')
    # escaliers : frontal (sud) + latéraux
    A.stairs(m, -DX / 2 - 1.6, 0, 0, H, 3.0, 1.6, axis='x', sign=1, mat='Wood_Raw')
    for s in (-1, 1):
        A.stairs(m, -1.5, s * (DY / 2 + 1.6), 0, H, 1.4, 1.6, axis='y', sign=-s, mat='Wood_Raw')
    # garde-corps moulurés (ouverts aux escaliers)
    zz = H
    e = 0.12
    A.railing(m, [(-DX / 2 + e, -1.6), (-DX / 2 + e, -DY / 2 + e), (-2.3, -DY / 2 + e)], zz, h=0.9, step=1.2)
    A.railing(m, [(-DX / 2 + e, 1.6), (-DX / 2 + e, DY / 2 - e), (-2.3, DY / 2 - e)], zz, h=0.9, step=1.2)
    A.railing(m, [(-0.7, -DY / 2 + e), (DX / 2 - e, -DY / 2 + e), (DX / 2 - e, DY / 2 - e), (-0.7, DY / 2 - e)], zz, h=0.9, step=1.2)
    # pupitre
    m.box((-DX / 2 + 0.8, -0.45, H), (-DX / 2 + 1.4, 0.45, H + 1.05), W, bevel=0.02)
    m.beam((-DX / 2 + 0.7, -0.55, H + 1.05), (-DX / 2 + 1.5, -0.55, H + 1.2), 0.0001 + 1.1, 0.05, W) if False else None
    m.box((-DX / 2 + 0.7, -0.55, H + 1.05), (-DX / 2 + 1.5, 0.55, H + 1.12), W, bevel=0.01)
    # auvent : 4 piliers + fond en boiserie + toit à pignon sur la moitié arrière
    xb0 = 0.0
    for x in (xb0, DX / 2 - 0.2):
        for y in (-DY / 2 + 0.3, DY / 2 - 0.3):
            m.cyl((x, y, H), (x, y, H + 3.6), 0.17, W, seg=14)
    m.box((DX / 2 - 0.35, -DY / 2 + 0.3, H), (DX / 2 - 0.2, DY / 2 - 0.3, H + 3.4), 'Wood_Raw')
    for x in (xb0, DX / 2 - 0.2):
        m.box((x - 0.15, -DY / 2 - 0.2, H + 3.6), (x + 0.15, DY / 2 + 0.2, H + 3.85), W, bevel=0.015)
    for y in (-DY / 2 + 0.3, DY / 2 - 0.3):
        m.box((xb0 - 0.2, y - 0.14, H + 3.6), (DX / 2, y + 0.14, H + 3.85), W, bevel=0.015)
    A.gable_roof(m, (xb0 + DX / 2 - 0.2) / 2, 0, H + 3.85, DY - 0.6, DX / 2 - 0.2, pitch_deg=30, over=1.0, over_end=0.9,
                 mat='Roof_Slate', axis='y', gable_mat='Wood_Raw', upturn=0.15)
    return m


@asset('SM_School_DojoPavilion', 'school', 'Pavillon dojo ouvert 11 × 5,5 m sur plateforme +0,6 m, toit ardoise')
def dojo_pavilion():
    m = Mesh('SM_School_DojoPavilion')
    DX, DY = 5.5, 11.0
    m.box((-DX / 2, -DY / 2, 0), (DX / 2, DY / 2, 0.5), 'Stone', bevel=0.04, col=True)
    m.box((-DX / 2 + 0.05, -DY / 2 + 0.05, 0.5), (DX / 2 - 0.05, DY / 2 - 0.05, 0.6), 'Wood_Floor', col=True)
    for x in (-DX / 2 + 0.2, DX / 2 - 0.2):
        for y in np.linspace(-DY / 2 + 0.2, DY / 2 - 0.2, 5):
            m.box((x - 0.12, y - 0.12, 0.6), (x + 0.12, y + 0.12, 3.6), W, bevel=0.015, grain=2)
    for x in (-DX / 2 + 0.2, DX / 2 - 0.2):
        m.box((x - 0.14, -DY / 2, 3.6), (x + 0.14, DY / 2, 3.85), W)
    for y in np.linspace(-DY / 2 + 0.2, DY / 2 - 0.2, 5):
        m.box((-DX / 2, y - 0.12, 3.6), (DX / 2, y + 0.12, 3.85), W)
    # mur de fond (nord) en planches + râtelier
    A.wall(m, (DX / 2 - 0.2, DY / 2 - 0.2), (DX / 2 - 0.2, -DY / 2 + 0.2), 0.6, 3.6, t=0.08, mat='Wood_Raw', rails=False)
    A.railing(m, [(-DX / 2 + 0.2, -DY / 2 + 0.2), (DX / 2 - 0.4, -DY / 2 + 0.2)], 0.6, h=0.7)
    A.railing(m, [(-DX / 2 + 0.2, DY / 2 - 0.2), (DX / 2 - 0.4, DY / 2 - 0.2)], 0.6, h=0.7)
    A.ceiling(m, -DX / 2 + 0.3, DX / 2 - 0.3, -DY / 2 + 0.3, DY / 2 - 0.3, 3.6, beams=1.8) if False else None
    A.gable_roof(m, 0, 0, 3.85, DY, DX, pitch_deg=26, over=0.9, over_end=0.7, mat='Roof_Slate', axis='y',
                 gable_mat='Wood_Raw', upturn=0.1)
    A.stairs(m, -DX / 2 - 0.8, 0, 0, 0.6, 2.4, 0.8, mat='Wood_Raw')
    F.weapon_rack(m, DX / 2 - 0.6, -2.5, 0.6, rot=180, L=2.4)
    F.weapon_rack(m, DX / 2 - 0.6, 2.5, 0.6, rot=180, L=2.4)
    return m


@asset('SM_School_ArenaMarkings', 'school', 'Marquage à la chaux de l\'arène : carré 13 × 13 m double bordure + cercle Ø 4,5 m (à poser sur le sol)')
def arena():
    m = Mesh('SM_School_ArenaMarkings')
    t = 0.012
    for half, w in ((6.5, 0.1), (6.1, 0.06)):
        m.box((-half, -half, 0), (half, -half + w, t), 'Chalk')
        m.box((-half, half - w, 0), (half, half, t), 'Chalk')
        m.box((-half, -half + w, 0), (-half + w, half - w, t), 'Chalk')
        m.box((half - w, -half + w, 0), (half, half - w, t), 'Chalk')
    n = 64
    r0, r1 = 2.25 - 0.05, 2.25 + 0.05
    for i in range(n):
        a0 = 2 * math.pi * i / n
        a1 = 2 * math.pi * (i + 1) / n
        m.prism([(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)),
                 (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))], 0, t, 'Chalk')
    return m


# ====================================================================== plateforme sur piliers (butai)
@asset('SM_School_Butai', 'school', 'Plateforme sur piliers 32 × 140 m (plancher à +9 m), 7 × 15 piliers, nuki, garde-corps')
def butai():
    """Pivot : centre de l'emprise au pied des piliers (monde 17400, 23000, 6000). Le côté +X (nord)
    vient contre le mur de soutènement de la terrasse (plancher au niveau de la terrasse, 6900)."""
    m = Mesh('SM_School_Butai')
    HX, HY, ZD = 16.0, 70.0, 9.0
    xs = np.linspace(-HX + 0.6, HX - 0.6, 7)
    ys = np.linspace(-HY + 0.6, HY - 0.6, 15)
    zb = 0.6
    zt = ZD - 1.3
    for x in xs:
        for y in ys:
            m.box((x - 0.9, y - 0.9, -0.1), (x + 0.9, y + 0.9, zb), 'Stone', bevel=0.06)
            m.cyl((x, y, zb), (x, y, zt), 0.5, W, seg=20)
            m.collision_box((x, y, (zb + zt) / 2), (1.0, 1.0, zt - zb))
    # nuki : traverses dans les deux directions, 3 niveaux
    for k, zz in enumerate((2.6, 4.8, 6.6)):
        for x in xs:
            m.box((x - 0.16, ys[0] - 0.5, zz), (x + 0.16, ys[-1] + 0.5, zz + 0.45), W, bevel=0.02)
        for y in ys:
            m.box((xs[0] - 0.5, y - 0.15, zz + 0.47), (xs[-1] + 0.5, y + 0.15, zz + 0.9), W, bevel=0.02)
    # poutres maîtresses (selon X), longrines (selon Y), solives, plancher
    for y in ys:
        m.box((-HX, y - 0.35, zt), (HX, y + 0.35, zt + 0.7), W, bevel=0.03)
    for x in xs:
        m.box((x - 0.3, -HY, zt + 0.7), (x + 0.3, HY, zt + 1.05), W, bevel=0.02)
    for y in np.arange(-HY + 0.5, HY, 1.1):
        m.box((-HX, y - 0.1, zt + 1.05), (HX, y + 0.1, ZD - 0.08), 'Wood_Raw')
    m.box((-HX, -HY, ZD - 0.08), (HX, HY, ZD), 'Wood_Floor', col=True)
    m.box((-HX - 0.05, -HY - 0.05, ZD - 0.4), (-HX + 0.25, HY + 0.05, ZD - 0.08), W)   # planche de rive
    for s in (-1, 1):
        y0, y1 = sorted((s * HY, s * (HY - 0.3)))
        m.box((-HX + 0.25, y0 - 0.05 * (s < 0), ZD - 0.4), (HX, y1 + 0.05 * (s > 0), ZD - 0.08), W)
    # garde-corps sur les trois côtés libres (le côté +X donne sur la terrasse)
    e = 0.25
    A.railing(m, [(HX - 0.3, -HY + e), (-HX + e, -HY + e), (-HX + e, HY - e), (HX - 0.3, HY - e)], ZD, h=1.1, post=0.16,
              step=2.0, rails=3)
    m.collision_box((-HX + e, 0, ZD + 0.55), (0.2, 2 * HY, 1.1))
    for s in (-1, 1):
        m.collision_box((0, s * (HY - e), ZD + 0.55), (2 * HX, 0.2, 1.1))
    return m


# ====================================================================== salle du conseil, sanctuaire des barrières
@asset('SM_School_Council', 'school', 'Salle du conseil 20 × 28 m (h 6,5 m) : estrade des anciens, tables en U, paravents')
def council():
    m, zf = hall('SM_School_Council', 20.0, 28.0, h=6.5)
    z = zf
    F.tatami_floor(m, -9.0, 9.0, -12.0, 12.0, z)
    zt = z + 0.05
    m.box((5.5, -9.0, zt), (9.5, 9.0, zt + 0.4), W, bevel=0.03)             # estrade des anciens (nord)
    for y in np.linspace(-6.0, 6.0, 5):
        F.low_table(m, 7.5, y, zt + 0.4, rot=90)
    for s in (-1, 1):
        F.long_table(m, -1.5, s * 6.0, zt, L=12.0, wd=1.0, rot=90)
        F.screen(m, 8.3, s * 10.5, zt, rot=90)
    F.long_table(m, -7.5, 0.0, zt, L=9.0, wd=1.0, rot=0)
    for y in (-11.0, -4.0, 4.0, 11.0):
        F.andon(m, 9.2, y, zt)
    m.box((9.85, -2.0, z + 1.6), (9.88, 2.0, z + 4.4), 'Paper')               # grand rouleau calligraphié
    return m


@asset('SM_School_BarrierShrine', 'school', 'Sanctuaire des barrières 14 × 18 m (h 6 m) : pilier de barrière ceint de shimenawa, autel, offrandes')
def barrier_shrine():
    m, zf = hall('SM_School_BarrierShrine', 14.0, 18.0, h=6.0, roof_mat='Roof_Slate')
    z = zf
    # pilier de barrière au centre, cercle de pierre, shimenawa et shide
    m.cyl((0, 0, z), (0, 0, z + 0.3), 2.2, 'Stone_Clean', seg=32)
    m.cyl((0, 0, z + 0.3), (0, 0, z + 5.7), 0.9, 'Wood_Raw', seg=24)
    m.cyl((0, 0, z + 0.3), (0, 0, z + 0.36), 1.9, 'Chalk', seg=32)
    for zz in (z + 3.2, z + 3.45):
        m.cyl((0, 0, zz), (0, 0, zz + 0.22), 1.08, 'Rope', seg=24)
    for k in range(8):
        a = 2 * math.pi * k / 8
        x, y = 1.12 * math.cos(a), 1.12 * math.sin(a)
        m.box((x - 0.06, y - 0.06, z + 2.6), (x + 0.06, y + 0.06, z + 3.2), 'Paper')
    # autel au nord et offrandes
    m.box((4.8, -3.0, z), (6.8, 3.0, z + 1.0), 'Lacquer_Red', bevel=0.03)
    m.box((4.7, -3.1, z + 1.0), (6.9, 3.1, z + 1.08), W)
    for y in (-2.0, 0.0, 2.0):
        m.box((5.5, y - 0.25, z + 1.08), (6.0, y + 0.25, z + 1.4), 'Wood_Raw', bevel=0.02)
    for y in (-2.4, 2.4):
        F.andon(m, 6.3, y + (0.6 if y > 0 else -0.6), z)
    for (x, y) in ((-4.5, -6.5), (-4.5, 6.5), (4.5, -6.5), (4.5, 6.5)):
        A.toro(m, x, y, z, s=0.8)
    return m
