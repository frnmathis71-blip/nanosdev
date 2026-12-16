"""Sous-sols de l'école : pavillon d'accès, escalier, couloir, morgue, caves, salle de confinement
couverte de talismans, chambre scellée des objets maudits.

Pivot : centre du pavillon d'accès, au niveau du sol (Z = 0). Tout le réseau est enterré
(sol des sous-sols à Z = -6 m, dalle de couverture à Z = -2,4 m) et s'étend vers +X (nord).
Dans Unreal : creuser un trou dans le Landscape au droit du pavillon (outil Visibility / Landscape Hole).
"""
import math
import numpy as np
from kit.core import Mesh, T, Rz, chain
from kit import archi as A
from kit.registry import asset
from . import furniture as F
from . import props as P

W = 'Wood_Dark'
S = 'Stone_Clean'
FL = -6.0          # sol des sous-sols
CL = -2.8          # sous-face de la couverture
ST_X0, ST_X1, ST_W = -1.6, 9.4, 2.6   # escalier : haut en x0 (z 0,3), bas en x1 (FL)
COR = (9.0, 46.0, -2.0, 2.0)
ROOMS = {
    'Morgue': (12.0, 25.0, -12.5, -2.0),
    'Caves': (12.0, 25.0, 2.0, 12.5),
    'Salle de confinement': (28.0, 38.0, -10.5, -2.0),
    'Chambre scellée': (28.0, 38.0, 2.0, 10.5),
}


def _room_shell(m, x0, x1, y0, y1, door_side=None, door_u=None, door_w=1.8):
    """Pièce enterrée fermée : 4 murs pierre (t 0,5), sol, couverture."""
    t = 0.5
    walls = A.footprint_walls(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2)
    for sd, (a, b) in walls.items():
        ops = []
        if door_side == sd:
            ops.append(dict(u0=door_u, u1=door_u + door_w, z0=FL, z1=FL + 2.4, kind='open'))
        A.wall(m, a, b, FL, CL, t=t, openings=ops, frame=False, mat=S)
        for o in ops:
            M, L = A._frame(a, b)
            m.box((o['u0'] - 0.15, -t / 2 - 0.02, FL + 2.4), (o['u1'] + 0.15, t / 2 + 0.02, FL + 2.75), W, M=M, bevel=0.02)
            for u in (o['u0'] - 0.15, o['u1']):
                m.box((u, -t / 2 - 0.02, FL), (u + 0.15, t / 2 + 0.02, FL + 2.4), W, M=M, grain=2)


@asset('SM_School_Underground', 'school', 'Sous-sols : pavillon d\'accès, escalier -6 m, couloir 37 m, morgue, caves, salle de confinement, chambre scellée')
def underground():
    m = Mesh('SM_School_Underground')
    t = 0.5
    # ---------------- pavillon d'accès (au sol)
    PD = 3.2
    m.box((-PD - 0.3, -PD - 0.3, 0), (PD + 0.3, PD + 0.3, 0.3), 'Stone', bevel=0.04)
    A.slab(m, -PD - 0.3, PD + 0.3, -PD - 0.3, PD + 0.3, 0.0, 0.3, 'Stone', holes=[(ST_X0, PD + 0.3, -ST_W / 2 - 0.3, ST_W / 2 + 0.3)]) if False else None
    for x in (-PD, PD):
        for y in (-PD, PD):
            m.cyl((x, y, 0.3), (x, y, 3.4), 0.16, W, seg=12)
    for sd, (a, b) in A.footprint_walls(2 * PD, 2 * PD).items():
        if sd == 'S':
            continue
        A.wall(m, a, b, 0.3, 3.4, t=0.16, openings=[], step=1.6, wainscot=0.9)
    m.box((-PD - 0.1, -PD - 0.1, 3.4), (-PD + 0.1, PD + 0.1, 3.6), W)
    A.gable_roof(m, 0, 0, 3.4, 2 * PD, 2 * PD, pitch_deg=28, over=0.8, over_end=0.7, mat='Roof_Slate', axis='y',
                 upturn=0.15, gable_mat='Wood_Raw')
    A.paper_lantern(m, -PD - 0.3, 0, 3.4 + 0.12 - 0.3 * math.tan(math.radians(28)) - 0.1)
    # ---------------- cage d'escalier enterrée
    for s in (-1, 1):
        y = s * (ST_W / 2 + t / 2)
        m.box((ST_X0 - 0.3, y - t / 2, FL - 0.4), (COR[0] + 0.5, y + t / 2, 0.3 if True else 0), S, col=True)
    m.box((ST_X0 - 0.8, -ST_W / 2 - t, FL - 0.4), (ST_X0 - 0.3, ST_W / 2 + t, 0.3), S, col=True)
    # garde-corps autour de la trémie dans le pavillon
    A.railing(m, [(PD - 0.2, -ST_W / 2 - 0.25), (ST_X0 - 0.5, -ST_W / 2 - 0.25), (ST_X0 - 0.5, ST_W / 2 + 0.25), (PD - 0.2, ST_W / 2 + 0.25)], 0.3, h=0.95)
    # couverture de la cage au-delà du pavillon
    m.box((PD + 0.3, -ST_W / 2 - t, -0.4), (COR[0] + 0.5, ST_W / 2 + t, 0.0), 'Stone', col=True)
    A.stairs(m, ST_X0, 0, FL, 0.3, ST_W, ST_X1 - ST_X0, axis='x', sign=1, mat='Stone', stringer=False) if False else None
    # escalier : descend vers +X (on le construit montant vers -X depuis le bas)
    A.stairs(m, ST_X1, 0, FL, 0.3, ST_W, ST_X1 - ST_X0, axis='x', sign=-1, mat='Stone', stringer=False)
    # ---------------- couloir
    x0, x1, y0, y1 = COR
    A.slab(m, x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5, FL - 0.4, FL, 'Paving')
    A.slab(m, x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5, CL, CL + 0.4, 'Stone')
    for s in (-1, 1):
        y = s * (y1 + t / 2)
        doors = []
        for (nm, (rx0, rx1, ry0, ry1)) in ROOMS.items():
            if (ry0 < 0) == (s < 0):
                c = (rx0 + rx1) / 2 - x0
                doors.append(dict(u0=c - 0.9, u1=c + 0.9, z0=FL, z1=FL + 2.4, kind='open'))
        a, b = ((x0, y), (x1, y)) if s < 0 else ((x1, y), (x0, y))
        if s > 0:
            L = x1 - x0
            doors = [dict(d, u0=L - d['u1'], u1=L - d['u0']) for d in doors]
        A.wall(m, a, b, FL, CL, t=t, openings=doors, frame=False, mat=S)
    # mur du fond (nord) ; au sud la cage d'escalier débouche
    A.wall(m, (x1 + t / 2, y1), (x1 + t / 2, y0), FL, CL, t=t, frame=False, mat=S)
    for x in np.arange(x0 + 2.0, x1, 3.0):
        m.box((x - 0.15, y0, CL - 0.3), (x + 0.15, y1, CL), W, bevel=0.02)
        A.hanging_lantern_box(m, x, 0, CL - 0.3, s=0.3, h=0.42)
    # ---------------- pièces
    for (nm, (rx0, rx1, ry0, ry1)) in ROOMS.items():
        side = 'W' if ry0 < 0 else 'E'
        side = 'E' if ry0 < 0 else 'W'   # mur côté couloir
        c = (rx0 + rx1) / 2
        # u le long du mur côté couloir
        L = rx1 - rx0
        u = (c - rx0) - 0.9 if side == 'E' else (rx1 - c) - 0.9
        _room_shell(m, rx0, rx1, ry0, ry1, door_side=side, door_u=u)
        A.slab(m, rx0 - 0.25, rx1 + 0.25, ry0 - 0.25, ry1 + 0.25, FL - 0.4, FL, 'Paving')
        A.slab(m, rx0 - 0.25, rx1 + 0.25, ry0 - 0.25, ry1 + 0.25, CL, CL + 0.4, 'Stone')
        for x in np.arange(rx0 + 1.5, rx1 - 0.5, 2.5):
            m.box((x - 0.12, ry0 + 0.25, CL - 0.25), (x + 0.12, ry1 - 0.25, CL), W, bevel=0.02)
    _morgue(m, *ROOMS['Morgue'])
    _caves(m, *ROOMS['Caves'])
    _confinement(m, *ROOMS['Salle de confinement'])
    _sealed(m, *ROOMS['Chambre scellée'])
    return m


def _morgue(m, x0, x1, y0, y1):
    z = FL
    # mur de casiers réfrigérés (3 × 6), contre le mur ouest (y min)
    for i in range(6):
        for j in range(3):
            xx = x0 + 1.2 + i * 1.0
            zz = z + 0.2 + j * 0.8
            m.box((xx, y0 + 0.25, zz), (xx + 0.95, y0 + 1.15, zz + 0.75), 'Metal_Dark', bevel=0.02)
            m.box((xx + 0.35, y0 + 1.15, zz + 0.33), (xx + 0.6, y0 + 1.2, zz + 0.42), 'Stone_Clean')
    m.box((x0 + 1.1, y0 + 0.25, z), (x0 + 7.3, y0 + 1.2, z + 0.2), 'Metal_Dark')
    # 3 tables d'autopsie en pierre + lampes
    for k in range(3):
        cx = x0 + 3.0 + k * 3.6
        cy = (y0 + y1) / 2 + 1.0
        m.box((cx - 0.3, cy - 0.3, z), (cx + 0.3, cy + 0.3, z + 0.8), 'Stone_Clean', bevel=0.03)
        m.box((cx - 1.1, cy - 0.45, z + 0.8), (cx + 1.1, cy + 0.45, z + 0.92), 'Stone_Clean', bevel=0.03)
        m.box((cx - 0.85, cy - 0.35, z + 0.92), (cx + 0.85, cy + 0.35, z + 1.05), 'Canvas', bevel=0.05)
        A.hanging_lantern_box(m, cx, cy, CL - 0.25, s=0.36, h=0.5)
    # paillasse et armoire à bocaux
    m.box((x1 - 1.0, y0 + 2.0, z), (x1 - 0.25, y1 - 1.0, z + 0.9), W, bevel=0.01)
    m.box((x1 - 1.05, y0 + 1.95, z + 0.9), (x1 - 0.25, y1 - 0.95, z + 0.96), 'Stone_Clean')
    for k in range(3):
        F.shelf(m, x1 - 0.45, y0 + 3.0 + k * 2.0, z + 0.96, rot=180, h=1.5, d=0.35, kind='jars', seed=40 + k)
    F.desk(m, x0 + 1.5, y1 - 1.5, z, rot=0, w=1.4, d=0.8)
    F.chair(m, x0 + 0.9, y1 - 1.5, z, rot=0)


def _caves(m, x0, x1, y0, y1):
    z = FL
    for k in range(5):
        F.shelf(m, x0 + 2.0 + k * 2.4, y1 - 0.5, z, rot=-90, w=2.0, h=2.4, kind='jars', seed=60 + k)
    rng = np.random.default_rng(5)
    for i in range(10):
        P.barrel(m, x0 + 1.2 + (i % 5) * 1.6, y0 + 1.2 + (i // 5) * 1.0, z)
    for i in range(6):
        P.crate(m, x1 - 1.5, y0 + 1.5 + i * 0.9, z)
        if i % 2 == 0:
            P.crate(m, x1 - 1.5, y0 + 1.5 + i * 0.9, z + 0.4, s=(0.5, 0.4, 0.35))


def _confinement(m, x0, x1, y0, y1):
    """Cellule de confinement : murs et plafond couverts de talismans, chaise au centre, porte lourde."""
    z = FL
    t = 0.5
    rng = np.random.default_rng(77)
    xi0, xi1, yi0, yi1 = x0 + t / 2, x1 - t / 2, y0 + t / 2, y1 - t / 2
    # talismans (bandes de papier) sur les 4 murs, en rangées serrées et légèrement de travers
    def strips_wall(axis_fixed, fixed, a0, a1, inward):
        u = a0 + 0.08
        while u < a1 - 0.12:
            for row in range(5):
                zz = z + 0.3 + row * 0.55 + rng.uniform(-0.06, 0.06)
                w = 0.09
                h = 0.42
                if axis_fixed == 'x':
                    xx = fixed + inward * 0.012
                    if abs(u - (y1 - 0.0)) < 0:  # (placeholder)
                        pass
                    m.box((min(fixed, xx), u, zz), (max(fixed, xx) + 0.0001, u + w, zz + h), 'Paper')
                else:
                    yy = fixed + inward * 0.012
                    m.box((u, min(fixed, yy), zz), (u + w, max(fixed, yy) + 0.0001, zz + h), 'Paper')
            u += 0.14 + rng.uniform(0, 0.05)
    strips_wall('x', xi0, yi0, yi1, 1)
    strips_wall('x', xi1, yi0, yi1, -1)
    strips_wall('y', yi0, xi0, xi1, 1)
    # mur côté couloir (y max) : talismans autour de la porte seulement
    c = (x0 + x1) / 2
    for (a0, a1) in ((xi0, c - 1.1), (c + 1.1, xi1)):
        strips_wall('y', yi1, a0, a1, -1)
    # plafond : talismans entre les poutres
    for i in range(90):
        xx = rng.uniform(xi0 + 0.2, xi1 - 0.3)
        yy = rng.uniform(yi0 + 0.2, yi1 - 0.3)
        m.box((xx, yy, CL - 0.012), (xx + 0.1, yy + 0.42, CL), 'Paper')
    # cordes sacrées (shimenawa) tendues sur les murs
    for (p0, p1) in (((xi0 + 0.05, yi0 + 0.3), (xi0 + 0.05, yi1 - 0.3)), ((xi1 - 0.05, yi0 + 0.3), (xi1 - 0.05, yi1 - 0.3))):
        m.cyl((p0[0], p0[1], z + 3.0), (p1[0], p1[1], z + 3.0), 0.06, 'Rope', seg=8)
    # chaise au centre, cercle de sceau tracé au sol
    cy = (y0 + y1) / 2
    F.chair(m, c, cy, z, rot=90)
    n = 48
    for r in (1.6, 1.75):
        for i in range(n):
            a0 = 2 * math.pi * i / n
            a1 = 2 * math.pi * (i + 1) / n
            m.prism([(c + (r - 0.03) * math.cos(a0), cy + (r - 0.03) * math.sin(a0)), (c + (r + 0.03) * math.cos(a0), cy + (r + 0.03) * math.sin(a0)),
                     (c + (r + 0.03) * math.cos(a1), cy + (r + 0.03) * math.sin(a1)), (c + (r - 0.03) * math.cos(a1), cy + (r - 0.03) * math.sin(a1))],
                    z, z + 0.008, 'Chalk')
    A.hanging_lantern_box(m, c, cy, CL - 0.25, s=0.3, h=0.42)
    # porte lourde : deux battants épais bardés de fer, ouverts vers le couloir
    for s in (-1, 1):
        ya = y1 + t / 2
        m.box((min(c + s * 0.9, c + s * 0.95), ya, z), (max(c + s * 0.9, c + s * 0.95) + 0.0, ya + 0.04, z + 2.4), 'Metal_Dark') if False else None
        xa, xb = sorted((c + s * 0.9, c + s * 1.05))
        m.box((xa, ya, z + 0.02), (xb, ya + 0.95, z + 2.35), W, bevel=0.01)
        for zz in (z + 0.4, z + 1.2, z + 2.0):
            m.box((xa - 0.01, ya + 0.02, zz), (xb + 0.01, ya + 0.93, zz + 0.08), 'Metal_Dark')
        m.box((xa - 0.012, ya + 0.3, z + 1.0), (xb + 0.012, ya + 0.36, z + 1.3), 'Paper')


def _sealed(m, x0, x1, y0, y1):
    """Chambre scellée : piédestaux, coffrets laqués scellés, shimenawa."""
    z = FL
    c = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    for i in range(3):
        for j in range(2):
            px = x0 + 2.0 + i * 3.0
            py = cy - 1.6 + j * 3.2
            m.box((px - 0.5, py - 0.5, z), (px + 0.5, py + 0.5, z + 0.9), 'Stone_Clean', bevel=0.04)
            m.box((px - 0.3, py - 0.25, z + 0.9), (px + 0.3, py + 0.25, z + 1.25), 'Lacquer_Red', bevel=0.02)
            m.box((px - 0.32, py - 0.04, z + 0.9), (px + 0.32, py + 0.04, z + 1.27), 'Paper')
            m.box((px - 0.04, py - 0.27, z + 0.9), (px + 0.04, py + 0.27, z + 1.27), 'Paper')
    # shimenawa au-dessus de l'entrée et autel au fond
    m.cyl((x0 + 0.6, y0 + 0.4, CL - 0.6), (x1 - 0.6, y0 + 0.4, CL - 0.6), 0.1, 'Rope', seg=10)
    for k in range(5):
        xx = x0 + 1.5 + k * (x1 - x0 - 3) / 4
        m.box((xx - 0.08, y0 + 0.37, CL - 1.1), (xx + 0.08, y0 + 0.43, CL - 0.7), 'Paper')
    m.box((x1 - 1.2, cy - 1.5, z), (x1 - 0.25, cy + 1.5, z + 1.0), W, bevel=0.02)
    for y in (cy - 1.0, cy + 1.0):
        F.andon(m, x1 - 0.7, y, z + 1.0)
    A.hanging_lantern_box(m, c, cy, CL - 0.25, s=0.3, h=0.42)
