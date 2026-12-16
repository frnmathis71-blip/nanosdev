"""École d'exorcisme : bâtiment principal SM_School_Main, grand temple massif sur pilotis
(demande de Mathis : « grand temple japonais sur pilotis, réellement géant »).

Silhouette : soubassement en pierre (rez-de-chaussée, 54 × 78 m) -> 4 niveaux en retrait (48 × 72 m)
entourés de galeries ouvertes derrière une forêt de piliers -> niveau de couronnement à l'aplomb des
piliers avec balcon périphérique (butai) -> immense toit irimoya à deux pignons avant (chidori-hafu).

Pivot : centre de l'emprise, Z = 0 au sol du rez-de-chaussée (monde 22000, 23000, 6950 ;
la terrasse est à −0,50 m local). Façade d'entrée vers −X (sud).
  rez-de-chaussée          X ±27, Y ±39, murs de pierre, sol 0
  niveaux 1 à 4            planchers 4,2 / 8,4 / 12,6 / 16,8 ; murs en X ±24, Y ±36 ; galeries jusqu'aux piliers (±27 / ±39)
  niveau 5 (couronnement)  plancher 21,0, murs en X ±27, Y ±39, balcon jusqu'à X ±29,5, Y ±41,5
  sous-sols                −1 (sol −4,2) et −2 (sol −8,4) sous X ±24, Y ±36
Hall central (Y −6..6) sur toute la profondeur à chaque niveau ; deux volées droites superposées
de 6,72 m (X −3,36..3,36) : couloir Y −5,6..−2,1 (monte vers +X) et couloir Y 2,1..5,6 (monte vers −X),
du −2 au niveau 5.
"""
import math
import numpy as np
from kit.core import Mesh, Rz
from kit import archi as A
from kit.registry import asset
from . import school_rooms as R
from . import decor as D
from . import furniture as F
from . import props as P
from . import props_ext as PX

W = 'Wood_Dark'
SC = 'Stone_Clean'
FH = 4.2
NL = 6                                   # niveaux hors sol (0..5)
LV = [k * FH for k in range(NL)]
ZTOP = NL * FH                           # 25,2 : haut des murs du couronnement
SLAB = 0.4
GX, GY = 27.0, 39.0                      # ligne des piliers / murs du RDC et du couronnement
BXh, BYh = 24.0, 36.0                    # corps en retrait (niveaux 1 à 4)
BAL = 2.5                                # balcon du couronnement
SX = 3.36                                # demi-longueur des volées
LANES = [(-5.6, -2.1, 1), (2.1, 5.6, -1)]  # (y0, y1, sens de montée en X)
HALL = 6.0
BL = ((-8.4, -4.65), (-4.2, -1.2))       # (sol, sous-face du plafond) des sous-sols −2 et −1
B_ROOF = (-1.2, -0.6)


def holes():
    return [(-SX, SX, y0, y1) for (y0, y1, _) in LANES]


def _openings(L, z0, doors, sill=0.9, h=2.3, w=2.8, step=4.6, kind='shoji'):
    ops = []
    u = 2.2
    while u + w < L - 1.8:
        if not any(d['u0'] - 0.8 < u + w and u < d['u1'] + 0.8 for d in doors):
            ops.append(dict(u0=u, u1=u + w, z0=z0 + sill, z1=z0 + sill + h, kind=kind))
        u += step
    return sorted(ops + doors, key=lambda o: o['u0'])


def _rect_walls(m, hx, hy, z0, z1, t, doors, wkind='shoji', sill=0.9, wh=2.3, **kw):
    """Murs extérieurs d'un rectangle ; doors : {côté: [(centre le long du mur, en coordonnée monde, largeur, kind, h)]}."""
    for sd, (a, b) in A.footprint_walls(2 * hx, 2 * hy).items():
        L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        ds = []
        for (c, w, kind, h) in doors.get(sd, []):
            u = {'S': c + hy, 'E': c + hx, 'N': hy - c, 'W': hx - c}[sd]
            ds.append(dict(u0=u - w / 2, u1=u + w / 2, z0=z0, z1=z0 + h, kind=kind, leaf_side=1))
        ops = _openings(L, z0, ds, kind=wkind, sill=sill, h=wh)
        A.wall(m, a, b, z0, z1, t=t, openings=ops, **kw)


# ---------------------------------------------------------------- sous-sols
def _basement(m):
    A.slab(m, -BXh - 0.6, BXh + 0.6, -BYh - 0.6, BYh + 0.6, -8.8, -8.4, 'Paving')
    A.slab(m, -BXh, BXh, -BYh, BYh, -4.65, -4.2, 'Paving', holes=holes(), under='Stone')
    A.slab(m, -BXh - 0.6, BXh + 0.6, -BYh - 0.6, BYh + 0.6, B_ROOF[0], B_ROOF[1], 'Stone', holes=holes())
    for sd, (a, b) in A.footprint_walls(2 * BXh + 0.6, 2 * BYh + 0.6).items():
        A.wall(m, a, b, -8.4, B_ROOF[0], t=0.6, frame=False, mat=SC)
    for lvl, (zf, zc) in zip((-2, -1), BL):
        def door(u, w=2.4):
            return dict(u0=u - w / 2, u1=u + w / 2, z0=zf, z1=zf + 2.5, kind='open')

        def sw(a, b, ops=()):
            A.wall(m, a, b, zf, zc, t=0.4, openings=sorted(ops, key=lambda o: o['u0']), frame=False, mat=SC)
        # murs du couloir central (y = ±6), portes vers les pièces
        if lvl == -1:
            dw = [door(c + BXh) for c in (-18.0, -6.0, 6.0, 18.0)]
            de = [door(c + BXh) for c in (-16.0, 0.0, 16.0)]
        else:
            dw = [door(c + BXh) for c in (-18.0, -6.0)] + [door(13.0 + BXh, 1.8)]
            de = [door(c + BXh) for c in (-18.0, -6.0, 6.0, 18.0)]
        sw((-BXh, -HALL), (BXh, -HALL), dw)
        sw((-BXh, HALL), (BXh, HALL), de)
        # cloisons
        sw((0.0, -BYh), (0.0, -HALL - 0.2))
        if lvl == -2:
            sw((0.0, HALL + 0.2), (0.0, BYh))
            # salle de confinement (x 6..20, y −22..−6), porte lourde sur le couloir central
            sw((6.0, -22.0), (6.0, -HALL - 0.2))
            sw((20.0, -22.0), (20.0, -HALL - 0.2))
            sw((5.8, -22.0), (20.2, -22.0))
        # poutres de plafond et poteaux
        for x in np.arange(-22.5, 23.0, 3.5):
            m.box((x - 0.14, -BYh, zc - 0.28), (x + 0.14, BYh, zc), W, bevel=0.02)
        for x in (-16.0, -8.0, 8.0, 16.0):
            for y in (-21.0, 21.0):
                if lvl == -2 and 5.5 < x < 20.5 and y < 0:
                    continue
                m.box((x - 0.25, y - 0.25, zf), (x + 0.25, y + 0.25, zc - 0.28), W, bevel=0.03, col=True)


# ---------------------------------------------------------------- escaliers du hall central
def _stairs(m):
    levels = [-8.4, -4.2] + LV
    for (y0, y1, sgn) in LANES:
        yc = (y0 + y1) / 2
        x0 = -SX if sgn > 0 else SX
        for z0, z1 in zip(levels, levels[1:]):
            A.stairs(m, x0, yc, z0, z1, 3.4, 2 * SX, axis='x', sign=sgn, mat=W, solid=False, stringer=False)
            for yr in (y0 + 0.05, y1 - 0.05):
                m.beam((x0, yr, z0 + 1.0), (-x0, yr, z1 + 1.0), 0.07, 0.09, W)
        # garde-corps le long des trémies, à chaque niveau desservi par en dessous
        for z in [-4.2] + LV:
            for yr in (y0 - 0.06, y1 + 0.06):
                A.railing(m, [(-SX, yr), (SX, yr)], z, h=1.05)
                m.collision_box((0, yr, z + 0.55), (2 * SX, 0.12, 1.1))
        # dernier niveau : fermeture du départ (plus de volée au-dessus)
        xe = -SX - 0.06 if sgn > 0 else SX + 0.06
        A.railing(m, [(xe, y0), (xe, y1)], LV[-1], h=1.05)
        m.collision_box((xe, yc, LV[-1] + 0.55), (0.12, y1 - y0, 1.1))


# ---------------------------------------------------------------- soubassement et RDC
GF_DOORS = {'S': [(0.0, 6.0, 'open', 3.6), (-20.0, 3.0, 'door', 3.0), (20.0, 3.0, 'door', 3.0)],
            'N': [(0.0, 3.0, 'door', 3.0)], 'E': [(-13.0, 3.0, 'door', 3.0)], 'W': [(-13.0, 3.0, 'door', 3.0)]}


def _base(m):
    E = 1.2
    A.slab(m, -GX - E, GX + E, -GY - E, GY + E, -0.6, -0.04, 'Stone', holes=holes())
    A.slab(m, -GX + 0.4, GX - 0.4, -GY + 0.4, GY - 0.4, -0.04, 0.0, 'Wood_Floor', holes=holes(), col=False)
    _rect_walls(m, GX, GY, -0.04, FH - SLAB, 0.8, GF_DOORS, wkind='glazed', sill=0.94, wh=2.0, frame=False, mat='Stone')
    # encadrement monumental de l'entrée principale
    for s in (-1, 1):
        m.box((-GX - 0.75, s * 3.45 - 0.45, -0.04), (-GX + 0.45, s * 3.45 + 0.45, FH - SLAB), W, bevel=0.03)
    m.box((-GX - 0.8, -3.9, 3.56), (-GX + 0.45, 3.9, FH - SLAB), W, bevel=0.03)
    # marches devant les portes (terrasse à −0,5)
    d0 = E + 0.05
    for sd, lst in GF_DOORS.items():
        for (c, w, _k, _h) in lst:
            hw = w / 2 + 0.8
            if sd == 'S':
                box = ((-GX - d0 - 0.8, c - hw), (-GX - d0, c + hw))
            elif sd == 'N':
                box = ((GX + d0, c - hw), (GX + d0 + 0.8, c + hw))
            elif sd == 'E':
                box = ((c - hw, GY + d0), (c + hw, GY + d0 + 0.8))
            else:
                box = ((c - hw, -GY - d0 - 0.8), (c + hw, -GY - d0))
            m.box((box[0][0], box[0][1], -0.6), (box[1][0], box[1][1], -0.28), SC, bevel=0.03, col=True)
    # corniche de pierre taillée en tête du soubassement
    for sd, (a, b) in A.footprint_walls(2 * GX, 2 * GY).items():
        M, L = A._frame(a, b)
        m.box((-0.6, 0.4, FH - SLAB - 0.45), (L + 0.6, 0.65, FH - SLAB), SC, M=M)


# ---------------------------------------------------------------- niveaux 1 à 5
def _ring():
    xs = np.linspace(-GX, GX, 13)
    ys = np.linspace(-GY, GY, 19)
    return [(x, -GY) for x in xs] + [(x, GY) for x in xs] + [(-GX, y) for y in ys[1:-1]] + [(GX, y) for y in ys[1:-1]]


def _levels(m):
    for k in range(1, NL):
        z0 = LV[k]
        top = k == NL - 1
        ext = BAL if top else 0.3
        A.slab(m, -GX - ext, GX + ext, -GY - ext, GY + ext, z0 - SLAB, z0, 'Wood_Floor', holes=holes(), under='Wood_Raw')
        if top:
            _rect_walls(m, GX, GY, z0, ZTOP, 0.32, LEVEL_DOORS['TOP'], post=0.34, step=2.3, wainscot=1.0)
        else:
            _rect_walls(m, BXh, BYh, z0, z0 + FH - SLAB, 0.28, LEVEL_DOORS['BODY'], post=0.32, step=2.3, wainscot=0.9)
        # solives apparentes sous le plancher
        for x in np.arange(-24.0, 24.5, 4.0):
            if abs(x) < SX + 0.5:
                continue
            m.box((x - 0.15, -GY + 0.2, z0 - SLAB - 0.35), (x + 0.15, GY - 0.2, z0 - SLAB), W, bevel=0.02)
    ring = _ring()
    # piliers, poutres de rive, nuki et garde-corps des galeries (niveaux 1 à 4)
    for k in range(1, NL - 1):
        z0, z1 = LV[k], LV[k + 1] - SLAB
        for (x, y) in ring:
            m.cyl((x, y, z0), (x, y, z1), 0.42, W, seg=16)
            m.collision_box((x, y, (z0 + z1) / 2), (0.84, 0.84, z1 - z0))
        for zz, h in ((z1 - 0.55, 0.55), (z0 + 2.4, 0.3)):
            m.box((-GX - 0.2, -GY - 0.2, zz), (GX + 0.2, -GY + 0.2, zz + h), W, bevel=0.02)
            m.box((-GX - 0.2, GY - 0.2, zz), (GX + 0.2, GY + 0.2, zz + h), W, bevel=0.02)
            m.box((-GX - 0.2, -GY + 0.2, zz), (-GX + 0.2, GY - 0.2, zz + h), W, bevel=0.02)
            m.box((GX - 0.2, -GY + 0.2, zz), (GX + 0.2, GY - 0.2, zz + h), W, bevel=0.02)
        e, f = GX - 0.7, GY - 0.7
        A.railing(m, [(-e, -f), (-e, f), (e, f), (e, -f), (-e, -f)], z0, h=1.1, post=0.12, step=2.2, rails=3)
        for (cx, cy, sx, sy) in ((-e, 0, 0.15, 2 * f), (e, 0, 0.15, 2 * f), (0, -f, 2 * e, 0.15), (0, f, 2 * e, 0.15)):
            m.collision_box((cx, cy, z0 + 0.55), (sx, sy, 1.1))
    # consoles du balcon de couronnement
    zb = LV[-1] - SLAB
    for (x, y) in ring:
        dx = float(np.sign(x)) if abs(abs(x) - GX) < 0.01 else 0.0
        dy = float(np.sign(y)) if abs(abs(y) - GY) < 0.01 else 0.0
        if dx and dy:
            continue
        m.beam((x, y, zb - 1.6), (x + dx * (BAL - 0.3), y + dy * (BAL - 0.3), zb - 0.12), 0.24, 0.3, W)
    e, f = GX + BAL - 0.25, GY + BAL - 0.25
    A.railing(m, [(-e, -f), (-e, f), (e, f), (e, -f), (-e, -f)], LV[-1], h=1.1, post=0.16, step=2.0, rails=3)
    for (cx, cy, sx, sy) in ((-e, 0, 0.18, 2 * f), (e, 0, 0.18, 2 * f), (0, -f, 2 * e, 0.18), (0, f, 2 * e, 0.18)):
        m.collision_box((cx, cy, LV[-1] + 0.55), (sx, sy, 1.1))
    A.ceiling(m, -GX + 0.16, GX - 0.16, -GY + 0.16, GY - 0.16, ZTOP - 0.3, beams=3.0)


SPLIT = {0: True, 1: True, 2: True, 3: False}


def _inner(k):
    if k in (0, NL - 1):
        return GX - 0.4, GY - 0.4
    return BXh - 0.14, BYh - 0.14


def _partitions(m):
    """Cloisons : hall central (y = ±6) et séparation des salles (x = 0) selon le niveau."""
    for k in range(0, 4):
        z0 = LV[k]
        z1 = z0 + FH - SLAB
        hx, hy = _inner(k)
        D = dict(z0=z0, z1=z0 + 3.0, kind='door', leaf_side=1)
        cs = (-hx + 5.0, -5.0, 5.0, hx - 5.0) if SPLIT[k] else (-hx + 5.0, -8.0, 8.0, hx - 5.0)
        for y in (-HALL, HALL):
            ops = [dict(D, u0=c + hx - 1.3, u1=c + hx + 1.3) for c in cs]
            A.wall(m, (-hx, y), (hx, y), z0, z1, t=0.22, openings=ops, post=0.24, step=2.4, wainscot=1.0)
        if SPLIT[k]:
            for s in (-1, 1):
                ya, yb = sorted((s * (HALL + 0.11), s * hy))
                L = yb - ya
                A.wall(m, (0.0, ya), (0.0, yb), z0, z1, t=0.22, openings=[dict(D, u0=L / 2 - 1.3, u1=L / 2 + 1.3)],
                       post=0.24, step=2.4, wainscot=1.0)
    # poteaux intérieurs des grands volumes (niveaux 4 et 5)
    for k in (4, 5):
        z0 = LV[k]
        z1 = (z0 + FH - SLAB) if k < NL - 1 else ZTOP - 0.3
        hx = BXh if k < NL - 1 else GX
        for x in np.arange(-hx + 6.0, hx - 3.0, 6.0):
            for y in (-21.0, -12.0, 12.0, 21.0):
                m.cyl((x, y, z0), (x, y, z1), 0.32, W, seg=16)
                m.collision_box((x, y, (z0 + z1) / 2), (0.64, 0.64, z1 - z0))


# ---------------------------------------------------------------- toitures
PITCH, OVER = 28, 3.6


def _roofs(m):
    m.box((-GX - 0.3, -GY - 0.3, ZTOP - 0.05), (GX + 0.3, GY + 0.3, ZTOP + 0.12), W)
    sub = Mesh('r')
    A.hip_roof(sub, 0.0, 0.0, ZTOP, 2 * GY, 2 * GX, pitch_deg=PITCH, over=OVER, mat='Roof_Slate', irimoya=0.5,
               upturn=1.1, tiles='ribs', rafters=0.6)
    m.merge(sub, M=Rz(90))
    # deux pignons avant (chidori-hafu) posés sur le pan sud
    tan = math.tan(math.radians(PITCH))
    for yc in (-20.0, 20.0):
        xf = -GX + 0.5
        zb = ZTOP + 0.12 + (xf + GX) * tan + 0.3
        A.gable_roof(m, xf + 7.0, yc, zb, 14.0, 15.0, pitch_deg=38, over=0.9, over_end=1.0, mat='Roof_Slate',
                     axis='x', gable_mat='Wood_Raw', upturn=0.3, tiles='ribs')


def _skirt(m, poly, H, za, D, tan):
    """Appentis tuilé autour d'un contour rectangulaire (sens horaire, extérieur à gauche), arêtiers aux angles."""
    n = len(poly)
    P = [np.array(p, float) for p in poly]
    zo = za - D * tan
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        d = b - a
        L = float(np.hypot(*d))
        ux = d / L
        nout = np.array([-ux[1], ux[0]])
        mid = (a + b) / 2 + nout * (H + D)
        Le = L / 2 + H
        A.roof_plane(m, (mid[0], mid[1], zo), tuple(ux), tuple(-nout), D, D * tan,
                     lambda v, Le=Le: -Le - D + v * D, lambda v, Le=Le: Le + D - v * D, mat='Roof_Slate',
                     tiles='ribs', rafters=0.6, wall_d=D)
        for u in np.arange(2.0, L - 1.0, 4.5):
            p = a + ux * u
            q = p + nout * (H + D - 0.35)
            p2 = p + nout * H
            m.beam((p2[0], p2[1], za - 0.6), (q[0], q[1], zo + 0.35 * tan - 0.16), 0.16, 0.2, W)
    for i in range(n):
        prev = P[i] - P[i - 1]
        nxt = P[(i + 1) % n] - P[i]
        n1 = np.array([-prev[1], prev[0]]) / np.hypot(*prev)
        n2 = np.array([-nxt[1], nxt[0]]) / np.hypot(*nxt)
        c0 = P[i] + (n1 + n2) * H
        c1 = P[i] + (n1 + n2) * (H + D)
        m.cyl((c1[0], c1[1], zo + 0.15), (c0[0], c0[1], za + 0.12), 0.09, 'Roof_Slate', seg=8)


@asset('SM_School_Main', 'school', 'Bâtiment principal : grand temple sur pilotis 54 × 78 m, 6 niveaux de 4,2 m, '
       'galeries derrière une forêt de piliers, balcon de couronnement, toit irimoya, 2 sous-sols')
def school_main():
    m = Mesh('SM_School_Main')
    _basement(m)
    _base(m)
    _stairs(m)
    _levels(m)
    _partitions(m)
    _roofs(m)
    return m


# ---------------------------------------------------------------- mobilier
ROOMS = {
    0: [('Salle de cours 1', 'W', 0), ('Salle de cours 2', 'W', 1), ('Salle de cours 3', 'E', 0), ('Laboratoire', 'E', 1)],
    1: [('Salle des professeurs', 'W', 0), ('Bureau du directeur', 'W', 1), ('Infirmerie', 'E', 0), ('Salle de réunion', 'E', 1)],
    2: [('Archives', 'W', 0), ('Salle des poupées', 'W', 1), ('Bibliothèque des techniques', 'E', 0), ('Salle de méditation', 'E', 1)],
    3: [('Dojo intérieur', 'W', None), ("Salle d'entraînement", 'E', None)],
    4: [('Grande salle (libre)', 'A', None)],
    5: [('Salle de cérémonie', 'A', None)],
}


def room_rect(k, side, half):
    hx, hy = _inner(k)
    if side == 'A':
        return (-hx, hx, -hy, hy)
    y0, y1 = (-hy, -HALL - 0.11) if side == 'W' else (HALL + 0.11, hy)
    if half is None:
        return (-hx, hx, y0, y1)
    return (-hx, -0.11, y0, y1) if half == 0 else (0.11, hx, y0, y1)


def _hall_decor(m, k, doors):
    """Couloir central : tableaux, rouleaux et bannières tirés au hasard (chaque image au plus deux fois par couloir),
    écarts irréguliers, bancs / plantes / jarres / commodes posés librement : rien n'est symétrique."""
    hx, _ = _inner(k)
    gal = D.Gallery(1000 + 17 * k)
    rng = gal.rng
    for sgn in (-1, 1):
        r = R.Room(-hx + 0.3, hx - 0.3, -HALL + 0.41, HALL - 0.41, LV[k],
                   doors=[('y', sgn * (HALL - 0.11), u, hw) for (a, c, u, hw) in doors if a == 'y' and abs(abs(c) - HALL - 0.11) < 0.01])
        r.gallery, r.rng = gal, rng
        sd = 'y1' if sgn > 0 else 'y0'
        kinds = ['frame', 'frame', 'scroll', 'banner'] + (['clock'] if sgn * (k % 2 * 2 - 1) > 0 else ['kamidana'])
        for a0, a1 in ((-hx + 0.3, -SX - 1.2), (SX + 1.2, hx - 0.3)):
            r.hang(m, sd, kinds, a0=a0, a1=a1, gap=0.7, skip=0.18)
            u = a0 + float(rng.uniform(0.8, 3.5))
            while u < a1 - 1.2:
                if not r.clear(sd, u, 1.0):
                    u += 0.5
                    continue
                c = int(rng.integers(7))
                d = float(rng.uniform(0.35, 0.6))
                x, yy = r.at(sd, u, d)
                if c in (0, 1):
                    P.bench(m, x, yy, LV[k], L=float(rng.choice((1.4, 1.8, 2.2))), rot=0)
                elif c == 2:
                    PX.potted_plant(m, x, yy, LV[k], ('pine', 'ball', 'bamboo')[int(rng.integers(3))], s=float(rng.uniform(0.7, 1.0)))
                elif c == 3:
                    D.floor_vase(m, x, yy, LV[k], s=float(rng.uniform(0.8, 1.2)), branch=bool(rng.random() < 0.6))
                elif c == 4:
                    w = r.at(sd, u, 0.0)
                    D.tansu(m, w[0], w[1], LV[k], r.rot(sd), w=1.1, h=0.8, seed=int(u * 10))
                    q = r.at(sd, u, 0.22)
                    D.ikebana(m, q[0], q[1], LV[k] + 0.8, s=0.45, seed=int(u))
                elif c == 5:
                    D.umbrella_stand(m, x, yy, LV[k])
                u += float(rng.uniform(3.0, 8.0))


def _ceremony(m, r, x0, x1):
    z = r.z
    m.box((x1 - 6.0, -10.0, z), (x1 - 0.3, 10.0, z + 0.45), W, bevel=0.03)
    m.box((x1 - 0.35, -3.0, z + 1.6), (x1 - 0.3, 3.0, z + 3.8), 'Paper')
    for x in np.arange(x0 + 6.0, x1 - 9.0, 3.0):
        for y in np.arange(-20.0, 20.5, 2.5):
            if abs(y) < 7.0 or any(abs(y - c) < 0.8 for c in (-21.0, -12.0, 12.0, 21.0)):
                continue
            D.zabuton(m, x, y, z, rot=0)
    # fond de l'estrade : paravents dorés, bannières, autel, sabres
    zt = z + 0.45
    for s in (-1, 1):
        D.byobu(m, x1 - 0.7, s * 6.5, zt, rot=180, panels=6, ph=2.0, pw=0.6)
        D.floor_vase(m, x1 - 1.0, s * 3.8, zt, s=1.2)
        D.banner(m, x1 - 0.3, s * 9.2, zt, 180.0, w=1.0, h=3.2, mat='Calligraphy', top=4.4)
    D.katana_kake(m, x1 - 2.2, 0.0, zt, rot=180)
    for s in (-1, 1):
        D.hibachi(m, x1 - 4.5, s * 2.0, zt)
    # bannières le long des murs latéraux, entre les portes et les fenêtres
    for sd in ('y0', 'y1'):
        r.hang(m, sd, [R._banner('Calligraphy', h=2.6, top=3.8)], gap=2.0)


def _free_hall(m, r):
    """Grande salle libre (RP) : quelques coins aménagés sans encombrer le centre."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (r.x1 - 4.0), sy * (r.y1 - 6.0)
            D.rug(m, cx - 2.0, cx + 2.0, cy - 2.6, cy + 2.6, r.z)
            F.low_table(m, cx, cy, r.z + 0.016)
            if (sx + sy) % 4 == 0:
                D.tea_set(m, cx, cy, r.z + 0.376)
            else:
                D.ikebana(m, cx, cy, r.z + 0.376, s=0.5)
    for sd in ('x0', 'x1', 'y0', 'y1'):
        for k, u in enumerate(r.along(sd, 1.2, 6.0)):
            x, y = r.at(sd, u, 0.0)
            D.tansu(m, x, y, r.z, r.rot(sd), w=1.2, h=0.85, seed=k + len(sd))
            if k % 2:
                q = r.at(sd, u, 0.22)
                D.floor_vase(m, q[0], q[1], r.z + 0.85, s=0.45, branch=False)


LEVEL_DOORS = {
    'GF': {sd: [(c, w, k, h) for (c, w, k, h) in lst] for sd, lst in GF_DOORS.items()},
    'TOP': {sd: [(c, 3.0, 'door', 3.0) for c in cs] for sd, cs in
            (('S', (-24.0, 0.0, 24.0)), ('N', (-24.0, 24.0)), ('E', (-15.0, 15.0)), ('W', (-15.0, 15.0)))},
    'BODY': {sd: [(c, 2.6, 'door', 2.8) for c in cs] for sd, cs in
             (('S', (-18.0, 0.0, 18.0)), ('N', (-18.0, 0.0, 18.0)), ('E', (-12.0, 12.0)), ('W', (-12.0, 12.0)))},
}


def level_openings(k):
    """Portes et fenêtres des murs du niveau k au format Room : [(axe, c, u, demi-largeur)] (faces intérieures)."""
    if k == 0:
        hx, hy, t, dd, sill, wh = GX, GY, 0.8, LEVEL_DOORS['GF'], 0.94, 2.0
    elif k == NL - 1:
        hx, hy, t, dd, sill, wh = GX, GY, 0.32, LEVEL_DOORS['TOP'], 0.9, 2.3
    else:
        hx, hy, t, dd, sill, wh = BXh, BYh, 0.28, LEVEL_DOORS['BODY'], 0.9, 2.3
    fx, fy = hx - t / 2, hy - t / 2
    doors, wins = [], []
    for sd, (a, b) in A.footprint_walls(2 * hx, 2 * hy).items():
        L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        ds = []
        for (c, w, kind, h) in dd.get(sd, []):
            u = {'S': c + hy, 'E': c + hx, 'N': hy - c, 'W': hx - c}[sd]
            ds.append(dict(u0=u - w / 2, u1=u + w / 2, kind=kind))
        for o in _openings(L, 0.0, ds, sill=sill, h=wh):
            um = (o['u0'] + o['u1']) / 2
            hw = (o['u1'] - o['u0']) / 2
            row = {'S': ('x', -fx, um - hy), 'E': ('y', fy, um - hx), 'N': ('x', fx, hy - um), 'W': ('y', -fy, hx - um)}[sd]
            (doors if o['kind'] in ('door', 'open') else wins).append(row + (hw,))
    # cloisons du couloir et de séparation (niveaux 0 à 3)
    if k < 4:
        ihx, ihy = _inner(k)
        cs = (-ihx + 5.0, -5.0, 5.0, ihx - 5.0) if SPLIT[k] else (-ihx + 5.0, -8.0, 8.0, ihx - 5.0)
        for y in (-HALL - 0.11, HALL + 0.11):
            doors += [('y', y, c, 1.3) for c in cs]
        if SPLIT[k]:
            for sgn in (-1, 1):
                yc = sgn * (HALL + 0.11 + ihy) / 2
                doors += [('x', -0.11, yc, 1.3), ('x', 0.11, yc, 1.3)]
    return doors, wins


@asset('SM_School_Main_Furniture', 'school', 'Mobilier, décor et éclairage du bâtiment principal (même pivot que SM_School_Main)')
def school_main_furniture():
    m = Mesh('SM_School_Main_Furniture')
    fn = {'Laboratoire': R.laboratory, 'Salle des professeurs': R.staff_room, 'Bureau du directeur': R.principal_office,
          'Infirmerie': R.infirmary, 'Salle des poupées': R.dolls_room, 'Salle de réunion': R.meeting_hall,
          'Salle de méditation': R.meditation, 'Dojo intérieur': R.dojo}
    for k, rooms in ROOMS.items():
        z = LV[k]
        zc = (z + FH - SLAB - 0.35) if k < NL - 1 else ZTOP - 0.52
        doors, wins = level_openings(k)
        for nm, side, half in rooms:
            x0, x1, y0, y1 = room_rect(k, side, half)
            hall = None if side == 'A' else ('y1' if side == 'W' else 'y0')
            r = R.Room(x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, z, doors=doors, windows=wins, zc=zc, hall=hall)
            if nm.startswith('Salle de cours'):
                R.classroom(m, r, front=hall)
            elif nm in ('Archives', 'Bibliothèque des techniques'):
                R.archives_room(m, r, kind_mod=3 if nm == 'Archives' else 2)
            elif nm == "Salle d'entraînement":
                R.training_room(m, r)
            elif nm == 'Salle de cérémonie':
                _ceremony(m, r, x0, x1)
            elif nm == 'Grande salle (libre)':
                _free_hall(m, r)
            elif nm in fn:
                fn[nm](m, r)
            R.lanterns(m, x0, x1, y0, y1, zc, step=7.0)
        if k < NL - 1:
            hx, _ = _inner(k)
            for x in np.arange(-hx + 4.0, hx - 2.0, 7.0):
                if abs(x) < SX + 1.0:
                    continue
                A.hanging_lantern_box(m, x, 0.0, zc, s=0.4, h=0.6)
        if k < 4:
            _hall_decor(m, k, doors)
    # sous-sols
    for lvl, (zf, zc) in zip((-2, -1), BL):
        zl = zc - 0.28
        if lvl == -1:
            R.caves(m, -BXh + 0.3, -0.5, -BYh + 0.5, -HALL - 0.5, zf)
            R.sealed_chamber(m, 0.5, BXh - 0.3, -BYh + 0.5, -HALL - 0.5, zf, zl)
            R.training_under(m, -BXh + 0.5, BXh - 0.5, HALL + 0.5, BYh - 0.5, zf)
        else:
            R.morgue(m, -BXh + 0.3, -0.5, -BYh + 0.5, -HALL - 0.5, zf, zl)
            R.confinement(m, 6.2, 19.8, -21.8, -HALL - 0.2, zf, zl, 13.0, 0.4, door_side='y1')
            R.cells(m, -BXh, -0.5, HALL + 0.4, BYh, zf, zl)
            R.ritual(m, 6.0, 18.0, 15.0, 27.0, zf)
        R.lanterns(m, -BXh, BXh, -BYh, BYh, zl, step=8.0, s=0.3, h=0.42)
    m.tags = ['free'] * len(m.V)
    return m
