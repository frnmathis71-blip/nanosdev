"""École d'exorcisme : Grand Hall (bâtiment principal démesuré).

Silhouette : socle de pierre (ishigaki) 4 m -> forêt de piliers en bois 9 m -> corps du bâtiment
sur 3 grands niveaux de 5,5 m -> grand toit irimoya (faîtage ≈ 42 m). Terrasse (butai) en façade
sud sur pilotis, escalier monumental en pierre depuis le parvis.

Programme (voulu par Mathis : peu de pièces mais immenses) :
  Niveau 1 (z 13,2) : grand hall + escalier, salle des professeurs (SO), infirmerie (NO), grande salle de réunion (E)
  Niveau 2 (z 18,7) : salles de cours 1 (SO), 2 (NO), 3 (SE), laboratoire (NE)
  Niveau 3 (z 24,2) : archives / bibliothèque (O), bureau du directeur (SE, tatamis), salle des poupées (NE)
"""
import math
import numpy as np
from kit.core import Mesh, T, Rz, chain
from kit import archi as A
from kit.archi import win
from kit.registry import asset
from . import furniture as F
from . import props as P

W = 'Wood_Dark'
BX0, BX1, BY0, BY1 = -20.0, 20.0, -32.0, 32.0      # corps du bâtiment
VER = 3.0                                          # véranda périphérique (niveau 1)
BUTAI_X0 = -32.0                                   # avant de la terrasse sud
BUTAI_Y = 20.0                                     # demi-largeur de la terrasse
Z_BASE = 4.0                                       # dessus du socle de pierre
Z1 = 13.2                                          # plancher du niveau 1
FH = 5.5                                           # hauteur d'étage
Z2, Z3 = Z1 + FH, Z1 + 2 * FH
ZTOP = Z1 + 3 * FH                                 # haut des murs
SLAB = 0.45
HALL_Y = 10.0                                      # demi-largeur du hall central
WALL_T = 0.32
SOCLE = (-36.0, 27.0, -39.0, 39.0)
# escalier monumental
ST_W = 10.0
ST_FLIGHT = 7.2
ST_LAND = 3.0
ST_X0 = BUTAI_X0 - 3 * ST_FLIGHT - 2 * ST_LAND     # pied de l'escalier (≈ -59,6)

ROOMS = {
    1: [('Salle des professeurs', (BX0, 0, BY0, -HALL_Y)), ('Infirmerie', (0, BX1, BY0, -HALL_Y)),
        ('Grande salle de réunion', (BX0, BX1, HALL_Y, BY1))],
    2: [('Salle de cours 1', (BX0, 0, BY0, -HALL_Y)), ('Salle de cours 2', (0, BX1, BY0, -HALL_Y)),
        ('Salle de cours 3', (BX0, 0, HALL_Y, BY1)), ('Laboratoire', (0, BX1, HALL_Y, BY1))],
    3: [('Archives et bibliothèque', (BX0, BX1, BY0, -HALL_Y)), ('Bureau du directeur', (BX0, 0, HALL_Y, BY1)),
        ('Salle des poupées', (0, BX1, HALL_Y, BY1))],
}
STAIR1 = (-4.0, 7.0, -8.0, -3.0)   # niveau 1 -> 2 (monte vers +X)
STAIR2 = (-4.0, 7.0, 3.0, 8.0)     # niveau 2 -> 3 (monte vers -X)


def _socle(m):
    x0, x1, y0, y1 = SOCLE
    # âme pleine + parements en blocs (talus léger)
    m.box((x0 + 0.4, y0 + 0.4, 0), (x1 - 0.4, y1 - 0.4, Z_BASE), 'Stone')
    m.collision_box(((x0 + x1) / 2, (y0 + y1) / 2, Z_BASE / 2), (x1 - x0, y1 - y0, Z_BASE))
    for a, b in (((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0))):
        A.stone_wall(m, a, b, 0, Z_BASE, t=0.8, block=(1.1, 0.55), faces=(1,), batter=0.25, col=False, seed=11)
    # dallage du dessus
    m.box((x0 + 0.05, y0 + 0.05, Z_BASE), (x1 - 0.05, y1 - 0.05, Z_BASE + 0.12), 'Stone_Clean', bevel=0.03)


def _stilts(m):
    """Forêt de piliers sous le plancher du niveau 1 (corps + véranda + butai)."""
    zb = Z_BASE + 0.12
    xs = np.arange(BUTAI_X0, BX1 + VER + 0.01, 4.0)
    ys = np.linspace(BY0 - VER, BY1 + VER, 17)

    def under(x, y):
        in_body = (BX0 - VER - 0.1 <= x <= BX1 + VER + 0.1) and (BY0 - VER - 0.1 <= y <= BY1 + VER + 0.1)
        in_butai = (BUTAI_X0 - 0.1 <= x <= BX0) and abs(y) <= BUTAI_Y + 0.1
        return in_body or in_butai
    pts = [(x, y) for x in xs for y in ys if under(x, y)]
    zt = Z1 - 1.05
    for x, y in pts:
        m.box((x - 0.75, y - 0.75, zb), (x + 0.75, y + 0.75, zb + 0.45), 'Stone', bevel=0.06)
        m.cyl((x, y, zb + 0.45), (x, y, zt), 0.42, W, seg=16)
    m.collision_hull  # (les piliers ont une collision auto côté Unreal si besoin)
    for (x, y) in pts:
        m.collision_box((x, y, (zb + zt) / 2), (0.84, 0.84, zt - zb))
    # nuki : traverses horizontales dans les deux directions (2 niveaux)
    S = set(pts)
    for zz in (Z_BASE + 3.2, Z_BASE + 6.0):
        for x in xs:
            col = sorted(y for (xx, y) in pts if abs(xx - x) < 1e-6)
            for a, b in zip(col, col[1:]):
                if b - a < 5.0:
                    m.box((x - 0.14, a, zz), (x + 0.14, b, zz + 0.42), W, bevel=0.02)
        for y in ys:
            row = sorted(x for (x, yy) in pts if abs(yy - y) < 1e-6)
            for a, b in zip(row, row[1:]):
                if b - a < 4.5:
                    m.box((a, y - 0.13, zz + 0.45), (b, y + 0.13, zz + 0.85), W, bevel=0.02)
    # poutres maîtresses (selon X) + solives (selon Y) + plancher
    for y in ys:
        row = sorted(x for (x, yy) in pts if abs(yy - y) < 1e-6)
        if row:
            m.box((row[0] - 0.6, y - 0.3, zt), (row[-1] + 0.6, y + 0.3, zt + 0.7), W, bevel=0.03)
    x0, x1 = BUTAI_X0 - 0.6, BX1 + VER + 0.6
    for x in np.arange(x0 + 0.5, x1, 1.2):
        if x < BX0 - VER:
            y0, y1 = -BUTAI_Y - 0.6, BUTAI_Y + 0.6
        else:
            y0, y1 = BY0 - VER - 0.6, BY1 + VER + 0.6
        m.box((x - 0.12, y0, zt + 0.7), (x + 0.12, y1, zt + 0.92), W)
    # platelage du niveau 1 (véranda + butai) ; le corps a son propre plancher
    zf0 = zt + 0.92
    m.box((BX0 - VER - 0.6, BY0 - VER - 0.6, zf0), (BX1 + VER + 0.6, BY1 + VER + 0.6, Z1), 'Wood_Floor', col=True)
    m.box((BUTAI_X0 - 0.6, -BUTAI_Y - 0.6, zf0), (BX0 - VER - 0.6, BUTAI_Y + 0.6, Z1), 'Wood_Floor', col=True)
    # garde-corps du butai et de la véranda (ouvert en haut de l'escalier)
    e = 0.45
    xa = BUTAI_X0 - 0.6 + e
    yb = BUTAI_Y + 0.6 - e
    xv = BX0 - VER - 0.6 + e
    yv = BY1 + VER + 0.6 - e
    xn = BX1 + VER + 0.6 - e
    A.railing(m, [(xa, -ST_W / 2 - 0.3), (xa, -yb), (xv, -yb), (xv, -yv), (xn, -yv), (xn, yv), (xv, yv), (xv, yb),
                  (xa, yb), (xa, ST_W / 2 + 0.3)], Z1, h=1.15, post=0.16, step=2.2, rails=3)
    for y in (-yv, yv):
        m.collision_box(((xv + xn) / 2, y, Z1 + 0.6), (xn - xv, 0.2, 1.2))
    for x in (xn,):
        m.collision_box((x, 0, Z1 + 0.6), (0.2, 2 * yv, 1.2))


def _grand_stairs(m):
    """Escalier monumental en pierre : 3 volées + 2 paliers, massif jusqu'au sol, joues et tōrō."""
    H = Z1
    n_f = 3
    rise = H / n_f
    nst = round(rise / 0.18)
    rh = rise / nst
    tr = ST_FLIGHT / nst
    poly = [(0.0, 0.0)]
    x = 0.0
    z = 0.0
    for f in range(n_f):
        for i in range(nst):
            z += rh
            poly.append((x, z))
            x += tr
            poly.append((x, z))
        if f < n_f - 1:
            x += ST_LAND
            poly.append((x, z))
    poly.append((x + 0.6, z))
    poly.append((x + 0.6, 0.0))
    M = T(ST_X0, 0, 0)
    m.prism(poly, -ST_W / 2, ST_W / 2, 'Stone', M=chain(M, A._UZ), grain=0)
    # joues latérales (dessus en pente + paliers)
    for s in (-1, 1):
        cheek = [(-0.4, 0.0), (-0.4, 0.9)]
        xx = 0.0
        zz = 0.0
        for f in range(n_f):
            cheek.append((xx + ST_FLIGHT, zz + rise + 0.9))
            xx += ST_FLIGHT
            zz += rise
            if f < n_f - 1:
                cheek.append((xx + ST_LAND, zz + 0.9))
                xx += ST_LAND
        cheek += [(xx + 0.6, zz + 0.9), (xx + 0.6, 0.0)]
        y0 = s * ST_W / 2
        y1 = s * (ST_W / 2 + 0.9)
        m.prism(cheek, min(y0, y1), max(y0, y1), 'Stone_Clean', M=chain(M, A._UZ))
    # tōrō au pied et sur les paliers
    for s in (-1, 1):
        A.toro(m, ST_X0 - 1.5, s * (ST_W / 2 + 1.5), 0.0, s=1.3)
    # collision : rampes lisses par volée + paliers
    xx, zz = 0.0, 0.0
    for f in range(n_f):
        pts = []
        for (px, pz) in ((xx, zz), (xx + ST_FLIGHT, zz + rise)):
            for py in (-ST_W / 2 - 0.9, ST_W / 2 + 0.9):
                pts += [(ST_X0 + px, py, pz), (ST_X0 + px, py, 0.0)]
        m.collision_hull(pts)
        xx += ST_FLIGHT
        zz += rise
        if f < n_f - 1:
            m.collision_box((ST_X0 + xx + ST_LAND / 2, 0, zz / 2), (ST_LAND, ST_W + 1.8, zz))
            xx += ST_LAND


def _openings_ext(L, z0, kind_main='shoji', doors=(), step=6.0, w=4.0, sill=1.0, h=3.2):
    ops = []
    u = 2.5
    while u + w < L - 2.0:
        if not any(d['u0'] - 0.6 < u + w and u < d['u1'] + 0.6 for d in doors):
            ops.append(dict(u0=u, u1=u + w, z0=z0 + sill, z1=z0 + sill + h, kind=kind_main))
        u += step
    return sorted(ops + list(doors), key=lambda o: o['u0'])


def _body(m):
    walls = A.footprint_walls(BX1 - BX0, BY1 - BY0)
    for lvl, z0 in ((1, Z1), (2, Z2), (3, Z3)):
        z1 = (z0 + FH - SLAB) if lvl < 3 else ZTOP
        for sd in A.SIDES:
            a, b = walls[sd]
            L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            doors = []
            if sd == 'S' and lvl == 1:
                # 3 grandes portes du hall (sur le butai)
                for c in (-6.0, 0.0, 6.0):
                    u = (c - BY0) - 1.8
                    doors.append(dict(u0=u, u1=u + 3.6, z0=z0, z1=z0 + 3.8, kind='door', leaf_side=1))
            if sd in ('E', 'W') and lvl == 1:
                u = L / 2 - 1.6
                doors.append(dict(u0=u, u1=u + 3.2, z0=z0, z1=z0 + 3.4, kind='door', leaf_side=1))
            if sd == 'N' and lvl == 1:
                for c in (-HALL_Y + 3.0, HALL_Y - 3.0):
                    u = (BY1 - c) - 1.6
                    doors.append(dict(u0=u, u1=u + 3.2, z0=z0, z1=z0 + 3.4, kind='door', leaf_side=1))
            ops = _openings_ext(L, z0, doors=doors, h=min(3.2, z1 - z0 - 1.4))
            A.wall(m, a, b, z0, z1, t=WALL_T, openings=ops, post=0.34, step=3.0, wainscot=1.0)
        # planchers (niveaux 2 et 3) entre les murs, avec trémies d'escalier
        if lvl == 1:
            A.slab(m, BX0 + WALL_T / 2, BX1 - WALL_T / 2, BY0 + WALL_T / 2, BY1 - WALL_T / 2, Z1 - 0.06, Z1 + 0.02, 'Wood_Floor')
        else:
            hole = STAIR1 if lvl == 2 else STAIR2
            hx0, hx1, hy0, hy1 = hole
            A.slab(m, BX0 + WALL_T / 2, BX1 - WALL_T / 2, BY0 + WALL_T / 2, BY1 - WALL_T / 2, z0 - SLAB, z0,
                   'Wood_Floor', holes=[(hx0 - 0.3, hx1 + 0.3, hy0, hy1)], under='Wood_Raw')
            # garde-corps autour de la trémie
            if lvl == 2:
                A.railing(m, [(hx0 - 0.25, hy0 + 0.05), (hx0 - 0.25, hy1 - 0.05), (hx1 + 0.25, hy1 - 0.05)], z0, h=1.05)
                A.railing(m, [(hx0 - 0.25, hy0 + 0.05), (hx1 - 2.0, hy0 + 0.05)], z0, h=1.05)
            else:
                A.railing(m, [(hx1 + 0.25, hy1 - 0.05), (hx1 + 0.25, hy0 + 0.05), (hx0 - 0.25, hy0 + 0.05)], z0, h=1.05)
                A.railing(m, [(hx1 + 0.25, hy1 - 0.05), (hx0 + 2.0, hy1 - 0.05)], z0, h=1.05)
            # poutres de rive sous le plancher (visibles depuis l'étage du dessous)
            for y in np.arange(BY0 + 4, BY1 - 1, 4.0):
                if not (hy0 - 0.5 < y < hy1 + 0.5):
                    m.box((BX0 + WALL_T / 2, y - 0.2, z0 - SLAB - 0.5), (BX1 - WALL_T / 2, y + 0.2, z0 - SLAB), W, bevel=0.02)
        # cloisons intérieures
        zc0 = z0 + (0.02 if lvl == 1 else 0.0)
        zc1 = z1
        _partitions(m, lvl, zc0, zc1)
        # piliers intérieurs dans les grandes salles
        for (name, (x0, x1, y0, y1)) in ROOMS[lvl]:
            for px in np.arange(x0 + 7.0, x1 - 3.0, 7.0):
                for py in np.arange(y0 + 7.0, y1 - 3.0, 7.5):
                    m.cyl((px, py, zc0), (px, py, zc1), 0.32, W, seg=16)
                    m.collision_box((px, py, (zc0 + zc1) / 2), (0.64, 0.64, zc1 - zc0))
    # plafond fermé sous le toit
    A.ceiling(m, BX0 + WALL_T / 2, BX1 - WALL_T / 2, BY0 + WALL_T / 2, BY1 - WALL_T / 2, ZTOP - 0.3, beams=3.0)
    # escaliers intérieurs monumentaux du hall
    hx0, hx1, hy0, hy1 = STAIR1
    A.stairs(m, hx0, (hy0 + hy1) / 2, Z1 + 0.02, Z2, hy1 - hy0 - 0.12, hx1 - hx0, axis='x', sign=1, mat=W)
    hx0, hx1, hy0, hy1 = STAIR2
    A.stairs(m, hx1, (hy0 + hy1) / 2, Z2, Z3, hy1 - hy0 - 0.12, hx1 - hx0, axis='x', sign=-1, mat=W)
    # rampes des escaliers
    for (hx0, hx1, hy0, hy1), zlo, s in ((STAIR1, Z1, 1), (STAIR2, Z2, -1)):
        for y in (hy0 - 0.02, hy1 + 0.02):
            xa, xb = (hx0, hx1) if s > 0 else (hx1, hx0)
            m.beam((xa, y, zlo + 1.0), (xb, y, zlo + FH + 1.0), 0.08, 0.1, W)
            for k in range(1, 6):
                t = k / 6
                xx = xa + (xb - xa) * t
                zz = zlo + FH * t
                m.box((xx - 0.04, y - 0.04, zz - 0.3), (xx + 0.04, y + 0.04, zz + 1.0), W)


def _partitions(m, lvl, z0, z1):
    D = dict(z0=z0, z1=z0 + 3.4, kind='door', leaf_side=1)

    def dd(u):
        o = dict(D)
        o['u0'] = u
        o['u1'] = u + 3.0
        return o
    # cloisons hall / ailes (y = ±HALL_Y), de BX0 à BX1 ; portes vers chaque salle
    for s in (-1, 1):
        y = s * HALL_Y
        rooms = [r for r in ROOMS[lvl] if (r[1][2] < 0) == (s < 0)]
        doors = []
        for (name, (x0, x1, y0, y1)) in rooms:
            if x1 - x0 > 30:
                doors += [dd(4.0), dd(BX1 - BX0 - 7.0)]
            else:
                doors.append(dd((x0 + x1) / 2 - BX0 - 1.5))
        a, b = ((BX0 + WALL_T / 2, y), (BX1 - WALL_T / 2, y))
        A.wall(m, a, b, z0, z1, t=0.22, openings=doors, post=0.26, step=3.0, wainscot=1.0)
    # cloisons entre salles d'une même aile (x = 0)
    for s in (-1, 1):
        rooms = [r for r in ROOMS[lvl] if (r[1][2] < 0) == (s < 0)]
        if len(rooms) == 2:
            ya, yb = (BY0 + WALL_T / 2, -HALL_Y - 0.11) if s < 0 else (HALL_Y + 0.11, BY1 - WALL_T / 2)
            A.wall(m, (0.0, ya), (0.0, yb), z0, z1, t=0.22, openings=[dd(abs(yb - ya) - 6.0)], post=0.26, step=3.0, wainscot=1.0)


def _roofs(m):
    # grand toit irimoya (tuiles plates + couvre-joints en relief)
    sub = Mesh('r')
    A.hip_roof(sub, 0, 0, ZTOP, BY1 - BY0, BX1 - BX0, pitch_deg=31, over=4.2, mat='Roof_Slate', irimoya=0.55,
               upturn=0.9, tiles='ribs', rafters=0.6)
    m.merge(sub, M=Rz(90))
    # sablière périphérique sur le haut des murs
    m.box((BX0 - 0.3, BY0 - 0.3, ZTOP - 0.05), (BX1 + 0.3, BY1 + 0.3, ZTOP + 0.12), W)
    # auvents intermédiaires (mokoshi) au droit des planchers 2 et 3, et auvent de véranda au niveau 1
    tan = math.tan(math.radians(24))
    for zl, D in ((Z2 - 0.6, 2.6), (Z3 - 0.6, 2.2)):
        _skirt(m, zl, D, tan)
    _skirt(m, Z1 + 4.6, VER + 0.6, tan)


def _skirt(m, z_attach, D, tan):
    """Appentis tuilé tout autour du corps, accroché au mur à z_attach (arêtiers à 45°)."""
    hx = (BX1 - BX0) / 2
    hy = (BY1 - BY0) / 2
    zo = z_attach - D * tan
    for oy, sdir, ax in ((-hy - D, (0, 1), (1, 0)), (hy + D, (0, -1), (1, 0))):
        A.roof_plane(m, (0, oy, zo), ax, sdir, D, D * tan, lambda v, D=D: -hx - D + v * D, lambda v, D=D: hx + D - v * D,
                     mat='Roof_Slate', tiles='ribs', rafters=0.6, wall_d=D)
    for ox, sdir, ax in ((-hx - D, (1, 0), (0, 1)), (hx + D, (-1, 0), (0, 1))):
        A.roof_plane(m, (ox, 0, zo), ax, sdir, D, D * tan, lambda v, D=D: -hy - D + v * D, lambda v, D=D: hy + D - v * D,
                     mat='Roof_Slate', tiles='ribs', rafters=0.6, wall_d=D)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.cyl((sx * (hx + D), sy * (hy + D), zo + 0.15), (sx * hx, sy * hy, z_attach + 0.12), 0.09, 'Roof_Slate', seg=8)
    # consoles (bras) sous l'appentis, ancrées dans le mur
    for x in np.arange(-hx + 1.5, hx, 3.0):
        for s in (-1, 1):
            m.beam((x, s * hy, z_attach - 0.55), (x, s * (hy + D - 0.3), zo + 0.25 - 0.55 * 0 - 0.12), 0.16, 0.22, W)
    for y in np.arange(-hy + 1.5, hy, 3.0):
        for s in (-1, 1):
            m.beam((s * hx, y, z_attach - 0.55), (s * (hx + D - 0.3), y, zo + 0.13), 0.16, 0.22, W)


@asset('SM_School_GrandHall', 'school', 'Grand Hall : socle de pierre, forêt de piliers, 3 niveaux de 5,5 m, butai, escalier monumental, toit irimoya (~42 m)')
def grand_hall():
    m = Mesh('SM_School_GrandHall')
    _socle(m)
    _stilts(m)
    _grand_stairs(m)
    _body(m)
    _roofs(m)
    return m


@asset('SM_School_GrandHall_Furniture', 'school', 'Mobilier du Grand Hall (même pivot que SM_School_GrandHall)')
def grand_hall_furniture():
    m = Mesh('SM_School_GrandHall_Furniture')
    for lvl, z in ((1, Z1 + 0.02), (2, Z2), (3, Z3)):
        for (name, (x0, x1, y0, y1)) in ROOMS[lvl]:
            x0i, x1i = x0 + 0.4, x1 - 0.4
            y0i, y1i = y0 + 0.4, y1 - 0.4
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if name.startswith('Salle de cours'):
                # tableau sur le mur nord ou sud selon l'aile ; élèves face au tableau
                bx = x1i if x1 > 1 else x0i
                rot = 180 if x1 > 1 else 0
                F.blackboard(m, bx, cy, z, rot=rot, w=8.0, h=2.0)
                m.box((bx - (3.0 if rot == 180 else 0.0), cy - 6, z), (bx + (0.0 if rot == 180 else 3.0), cy + 6, z + 0.25), W)
                F.desk(m, bx + (-1.8 if rot == 180 else 1.8), cy, z + 0.25, rot=rot, w=1.8, d=0.8)
                F.chair(m, bx + (-1.0 if rot == 180 else 1.0), cy, z + 0.25, rot=rot)
                d = -1 if rot == 180 else 1
                for i in range(4):
                    for j in range(4):
                        xx = bx + d * (6.0 + i * 2.6)
                        yy = cy - 6.0 + j * 4.0
                        F.desk(m, xx, yy, z, rot=rot, book=(i + j) % 3 == 0)
                        F.chair(m, xx + d * 0.6, yy, z, rot=rot)
                F.shelf(m, cx, y0i + 0.25 if y0 > 0 else y1i - 0.25, z, rot=90, w=6.0)
            elif name == 'Salle des professeurs':
                for gx in (cx - 4.5, cx + 4.5):
                    for i in range(3):
                        for s in (-1, 1):
                            F.desk(m, gx + s * 0.45, cy - 3 + i * 3, z, rot=90 if s > 0 else -90, w=1.4, d=0.9)
                            F.chair(m, gx + s * 1.2, cy - 3 + i * 3, z, rot=180 if s > 0 else 0)
                for k in range(5):
                    F.shelf(m, x0i + 0.25, y0i + 3 + k * 2.2, z, rot=0, w=2.0, kind='books' if k % 2 else 'scrolls')
                F.low_table(m, x1i - 3, y0i + 4, z)
            elif name == 'Infirmerie':
                for i in range(4):
                    for s in (-1, 1):
                        F.bed(m, cx + (-6 + i * 4), cy + s * 6.5, z, rot=90 if s < 0 else -90)
                        F.screen(m, cx + (-6 + i * 4) + 1.6, cy + s * 6.0, z, rot=0)
                F.desk(m, x1i - 2, cy, z, w=1.6, d=0.8)
                F.chair(m, x1i - 1.3, cy, z, rot=180)
                for k in range(3):
                    F.shelf(m, x1i - 0.25, y1i - 2 - k * 2.2, z, rot=180, kind='jars')
            elif name == 'Grande salle de réunion':
                F.long_table(m, cx, cy, z, L=24.0, wd=2.0, rot=0)
                F.shelf(m, x1i - 0.25, cy - 4, z, rot=180, kind='scrolls')
                F.shelf(m, x1i - 0.25, cy + 4, z, rot=180, kind='scrolls')
                for x in np.linspace(x0i + 2, x1i - 2, 5):
                    F.andon(m, x, y1i - 0.4, z)
            elif name == 'Laboratoire':
                for i in range(2):
                    for j in range(3):
                        F.lab_table(m, cx - 4 + i * 8, cy - 6 + j * 6, z, rot=0, seed=i * 3 + j)
                for k in range(7):
                    F.shelf(m, x1i - 0.25, y0i + 2 + k * 2.4, z, rot=180, kind='jars', seed=k)
            elif name == 'Archives et bibliothèque':
                for i in range(6):
                    for j in range(5):
                        F.shelf(m, x0i + 4 + i * 5.4, y0i + 3 + j * 3.4, z, rot=90, w=4.0, h=3.2, d=0.5,
                                kind='books' if (i + j) % 3 else 'scrolls', seed=i * 7 + j)
                F.long_table(m, cx, y1i - 2.5, z, L=10.0, wd=1.4, rot=90)
            elif name == 'Bureau du directeur':
                F.tatami_floor(m, x0i, x1i, y0i, y1i, z)
                zt = z + 0.05
                # jōdan (estrade basse) au fond (côté ouest de la salle : x min)
                m.box((x0i, y0i, zt), (x0i + 5.0, y1i, zt + 0.18), 'Wood_Floor')
                zj = zt + 0.18
                F.desk(m, x0i + 2.6, cy, zj, rot=0, w=3.0, d=1.2, h=0.8)
                m.box((x0i + 1.2, cy - 0.45, zj), (x0i + 1.9, cy + 0.45, zj + 0.5), 'Cloth_Indigo', bevel=0.05)
                m.box((x0i + 1.2, cy - 0.45, zj + 0.5), (x0i + 1.35, cy + 0.45, zj + 1.5), 'Cloth_Indigo', bevel=0.04)
                # tokonoma : alcôve avec rouleau et bonsaï
                m.box((x0i + 0.02, cy + 3.0, zj), (x0i + 0.9, cy + 5.4, zj + 0.18), W)
                m.box((x0i + 0.02, cy + 3.8, zj + 1.0), (x0i + 0.05, cy + 4.6, zj + 2.6), 'Paper')
                m.lathe([(0.15, 0), (0.22, 0.25), (0.12, 0.3)], (x0i + 0.5, cy + 3.5, zj + 0.18), 'Ceramic', seg=12)
                m.sphere((x0i + 0.5, cy + 3.5, zj + 0.75), 0.3, 'Bark', sz=0.6)
                m.cyl((x0i + 0.5, cy + 3.5, zj + 0.45), (x0i + 0.5, cy + 3.5, zj + 0.6), 0.05, 'Bark')
                for k in range(3):
                    F.shelf(m, x0i + 6 + k * 2.2, y1i - 0.25, zt, rot=-90, kind='books' if k != 1 else 'scrolls')
                F.low_table(m, x1i - 4, cy - 4, zt)
                for (ax, ay) in ((x1i - 0.6, y0i + 0.6), (x1i - 0.6, y1i - 0.6), (x0i + 5.6, y0i + 0.6)):
                    F.andon(m, ax, ay, zt)
                F.screen(m, x0i + 5.8, cy - 3.5, zt, rot=90)
            elif name == 'Salle des poupées':
                for k in range(8):
                    F.shelf(m, x1i - 0.25, y0i + 1.5 + k * 2.4, z, rot=180, kind='dolls', seed=k)
                for k in range(4):
                    F.shelf(m, x0i + 4 + k * 3.6, y1i - 0.25, z, rot=-90, kind='dolls', seed=20 + k)
                F.long_table(m, cx, cy, z, L=8.0, wd=1.6, rot=90, chairs=False)
                for i in range(6):
                    F.chair(m, cx - 1.2, cy - 3 + i * 1.2, z, rot=0)
        # lanternes suspendues au plafond de chaque salle et du hall
        zc = (z - 0.02 + FH - SLAB) if lvl < 3 else ZTOP - 0.3 - 0.22
        if lvl == 1:
            zc = Z2 - SLAB
        for (name, (x0, x1, y0, y1)) in ROOMS[lvl] + [('hall', (BX0, BX1, -HALL_Y, HALL_Y))]:
            for px in np.arange(x0 + 3.5, x1 - 2.0, 7.0):
                for py in np.arange(y0 + 3.75, y1 - 2.0, 7.5):
                    if name == 'hall' and STAIR1[0] - 1 < px < STAIR1[1] + 1:
                        continue
                    A.hanging_lantern_box(m, px, py, zc - (0.5 if lvl < 3 else 0.0), s=0.4, h=0.6)
    # lanternes de sol au pied des escaliers du hall
    for y in (-9.0, -2.0):
        F.andon(m, STAIR1[0] - 1.0, y, Z1 + 0.02)
    for t in m.tags:
        pass
    m.tags = ['free'] * len(m.V)   # le mobilier repose sur les planchers du bâtiment (fichier séparé)
    return m
