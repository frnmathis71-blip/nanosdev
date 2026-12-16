"""Kit d'habillage extérieur (village, chemin, campus) : objets qui rendent la map vivante.

Chaque objet : pivot au pied, au centre, Z = 0 au sol ; face avant vers −X sauf mention.
Les fonctions sont réutilisables dans les autres modèles (m, x, y, z, rot).
"""
import math
import numpy as np
from kit.core import Mesh, T, Rz, S, chain
from kit import archi as A
from kit.registry import asset
from . import props as P

W = 'Wood_Dark'
WR = 'Wood_Raw'


def picture(m, M, w, h, mat, d=0.02):
    """Panneau peint : la texture couvre exactement la face avant (+X local), w le long de Y, h en Z.
    M place le coin bas-centre du panneau."""
    m.box((0.0, 0.0, 0.0), (d, 1.0, 1.0), mat, M=chain(M, T(0, -w / 2, 0), S(1.0, w, h)), grain=1)


# ---------------------------------------------------------------- objets
def cart(m, x, y, z=0.0, rot=0.0):
    """Charrette à bras à deux roues, chargée de sacs de riz et d'une caisse."""
    M = chain(T(x, y, z), Rz(rot))
    r = 0.55
    for s in (-1, 1):
        c = (0.0, s * 0.72, r)
        # roue : jante, moyeu, rayons
        m.cyl(_p(M, (0, s * 0.68, r)), _p(M, (0, s * 0.78, r)), 0.12, W, seg=12)
        n = 16
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p0 = (r * math.cos(a0), s * 0.73, r + r * math.sin(a0))
            p1 = (r * math.cos(a1), s * 0.73, r + r * math.sin(a1))
            m.beam(_p(M, p0), _p(M, p1), 0.07, 0.06, W, up=_d(M, (0, 1, 0)), ext=0.02)
        for i in range(8):
            a = 2 * math.pi * i / 8
            m.beam(_p(M, (0.1 * math.cos(a), s * 0.73, r + 0.1 * math.sin(a))),
                   _p(M, ((r - 0.04) * math.cos(a), s * 0.73, r + (r - 0.04) * math.sin(a))), 0.035, 0.035, W)
    m.cyl(_p(M, (0, -0.68, r)), _p(M, (0, 0.68, r)), 0.045, 'Metal_Dark', seg=8)
    # plateau et brancards
    m.box((-0.9, -0.62, r + 0.05), (0.9, 0.62, r + 0.12), WR, M=M, bevel=0.01)
    for s in (-1, 1):
        m.box((-0.9, s * 0.62 - 0.03, r + 0.12), (0.9, s * 0.62 + 0.03, r + 0.42), WR, M=M)
        m.beam(_p(M, (0.9, s * 0.5, r + 0.08)), _p(M, (2.4, s * 0.5, 0.35)), 0.07, 0.08, W)
    m.box((2.3, -0.5, 0.0), (2.42, 0.5, 0.38), W, M=M)                         # béquille / traverse au sol
    for s in (-1, 1):
        m.box((-0.9, s * 0.5 - 0.04, 0.0), (-0.82, s * 0.5 + 0.04, r + 0.05), W, M=M)   # pieds arrière
    for i, (px, py) in enumerate(((-0.45, -0.25), (-0.45, 0.25), (0.15, 0.0))):
        m.lathe([(0.0, 0.0), (0.2, 0.02), (0.24, 0.2), (0.2, 0.38), (0.0, 0.4)], _p(M, (px, py, r + 0.12)), 'Canvas', seg=10,
                M=None)
    P.crate(m, *_p(M, (0.55, 0.0, r + 0.12)), s=(0.5, 0.45, 0.35), rot=rot)


def _p(M, p):
    return tuple((M[:3, :3] @ np.asarray(p, float) + M[:3, 3]).tolist())


def _d(M, v):
    return tuple((M[:3, :3] @ np.asarray(v, float)).tolist())


def laundry(m, x, y, z=0.0, rot=0.0, L=4.0):
    """Étendoir à linge : deux perches, corde, draps et kimonos suspendus."""
    M = chain(T(x, y, z), Rz(rot))
    for s in (-1, 1):
        m.cyl(_p(M, (0, s * L / 2, 0)), _p(M, (0, s * L / 2, 2.1)), 0.05, WR, seg=8)
        m.box((-0.25, s * L / 2 - 0.25, 0), (0.25, s * L / 2 + 0.25, 0.08), 'Stone', M=M, bevel=0.02)
    m.cyl(_p(M, (0, -L / 2, 2.0)), _p(M, (0, L / 2, 2.0)), 0.025, W, seg=8)
    mats = ['Cloth_White', 'Cloth_Indigo', 'Cloth_White', 'Noren', 'Cloth_White']
    u = -L / 2 + 0.25
    i = 0
    while u < L / 2 - 0.6:
        w = 0.5 + 0.25 * ((i * 7) % 3)
        h = 0.9 + 0.2 * (i % 2)
        m.box((-0.015, u, 2.0 - h), (0.015, u + w, 1.99), mats[i % len(mats)], M=M)
        for k in (0.08, w - 0.08):
            m.box((-0.03, u + k - 0.015, 1.97), (0.03, u + k + 0.015, 2.04), W, M=M)
        u += w + 0.12
        i += 1


def a_sign(m, x, y, z=0.0, rot=0.0):
    """Enseigne posée (kanban en A) devant une boutique."""
    M = chain(T(x, y, z), Rz(rot))
    ang = math.radians(12)
    for s in (-1, 1):
        Mp = chain(M, T(s * 0.02, 0, 0), _Ry(-s * 12))
        picture(m, chain(Mp, T(-0.01 if s < 0 else 0.0, 0, 0.05)), 0.6, 1.1, 'Signboard', d=0.03)
    m.box((-0.25, -0.33, 0.0), (0.25, -0.29, 0.05), W, M=M)
    m.box((-0.25, 0.29, 0.0), (0.25, 0.33, 0.05), W, M=M)


def _Ry(deg):
    from kit.core import Ry
    return Ry(deg)


def post_sign(m, x, y, z=0.0, rot=0.0):
    """Enseigne verticale sur poteau (rue commerçante)."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.3, -0.3, 0), (0.3, 0.3, 0.25), 'Stone', M=M, bevel=0.03)
    m.box((-0.08, -0.08, 0.25), (0.08, 0.08, 3.0), W, M=M)
    m.box((-0.12, -0.5, 2.85), (0.12, 0.5, 2.95), W, M=M)
    for s in (-1, 1):
        picture(m, chain(M, T(s * 0.03 if s > 0 else -0.06, 0, 0.6), Rz(0 if s > 0 else 180)), 0.45, 2.1, 'Signboard', d=0.03)
    m.box((-0.06, -0.24, 0.55), (0.06, 0.24, 0.6), W, M=M)


def noren(m, x, y, z, rot=0.0, w=1.8, h=0.9, n=3):
    """Rideau d'entrée : tringle + n pans (z = hauteur de la tringle). Se pose sur un linteau."""
    M = chain(T(x, y, z), Rz(rot))
    m.cyl(_p(M, (0, -w / 2 - 0.08, 0)), _p(M, (0, w / 2 + 0.08, 0)), 0.02, W, seg=8)
    pw = (w - (n - 1) * 0.03) / n
    for i in range(n):
        u = -w / 2 + i * (pw + 0.03)
        picture(m, chain(M, T(-0.01, u + pw / 2, -h)), pw, h - 0.02, 'Noren', d=0.012)


def potted_plant(m, x, y, z=0.0, kind='pine', s=1.0):
    """Plante en pot : pin taillé (niwaki), buis boule ou bambou."""
    rng = np.random.default_rng(abs(int(x * 31 + y * 17)) + len(kind))
    pr, ph = 0.28 * s, 0.38 * s
    m.lathe([(pr * 0.75, 0.0), (pr, ph * 0.85), (pr * 1.08, ph)], (x, y, z), 'Ceramic', seg=16)
    m.cyl((x, y, z + ph - 0.05 * s), (x, y, z + ph - 0.02 * s), pr * 0.98, 'Earth', seg=16)
    zt = z + ph - 0.02 * s
    if kind == 'bamboo':
        for i in range(5):
            a = rng.uniform(0, 6.28)
            rr = rng.uniform(0.02, 0.15) * s
            px, py = x + rr * math.cos(a), y + rr * math.sin(a)
            hh = rng.uniform(1.4, 2.0) * s
            m.cyl((px, py, zt), (px + 0.05 * math.cos(a), py + 0.05 * math.sin(a), zt + hh), 0.025 * s, 'Bamboo', seg=6)
            for k in range(3):
                m.sphere((px + 0.12 * math.cos(a + k), py + 0.12 * math.sin(a + k), zt + hh * (0.6 + 0.15 * k)), 0.18 * s, 'Leaves', seg=8, rings=5, sz=0.5)
    elif kind == 'ball':
        m.cyl((x, y, zt), (x, y, zt + 0.25 * s), 0.04 * s, 'Bark', seg=6)
        m.sphere((x, y, zt + 0.55 * s), 0.42 * s, 'Leaves', seg=12, rings=8, sz=0.9)
    else:
        # pin taillé : tronc tordu + plateaux de feuillage
        pts = [(x, y, zt)]
        for k in range(4):
            px, py, pz = pts[-1]
            pts.append((px + rng.uniform(-0.12, 0.12) * s, py + rng.uniform(-0.12, 0.12) * s, pz + 0.32 * s))
        for p, q in zip(pts, pts[1:]):
            m.cyl(p, q, 0.05 * s, 'Bark', seg=8)
        for k, p in enumerate(pts[2:]):
            rr = (0.38 - 0.07 * k) * s
            m.sphere((p[0] + rng.uniform(-0.1, 0.1) * s, p[1] + rng.uniform(-0.1, 0.1) * s, p[2] + 0.05), rr, 'Leaves', seg=12, rings=6, sz=0.38)


def bamboo_fence(m, a, b, h=1.6):
    """Clôture de bambou (yotsume-gaki) entre deux points."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.hypot(*(b - a)))
    ux = (b - a) / L
    n = max(1, int(math.ceil(L / 1.8)))
    for i in range(n + 1):
        p = a + (b - a) * i / n
        m.cyl((p[0], p[1], 0), (p[0], p[1], h + 0.05), 0.045, 'Bamboo', seg=8)
    for zz in (0.35, 0.8, 1.25):
        if zz < h:
            m.cyl((a[0], a[1], zz), (b[0], b[1], zz), 0.02, 'Bamboo', seg=6)
    nv = max(2, int(L / 0.3))
    nrm = np.array([-ux[1], ux[0]]) * 0.05
    for i in range(1, nv):
        p = a + (b - a) * i / nv + nrm
        m.cyl((p[0], p[1], 0.0), (p[0], p[1], h - 0.15), 0.018, 'Bamboo', seg=6)
    for zz in (0.35, 0.8, 1.25):
        if zz < h:
            for i in range(0, nv + 1, 2):
                p = a + (b - a) * i / nv
                m.box((p[0] - 0.03, p[1] - 0.03, zz - 0.03), (p[0] + 0.03, p[1] + 0.03, zz + 0.03), 'Rope')


def well(m, x, y, z=0.0):
    """Puits : margelle de pierre, toit à deux pans sur poteaux, poulie, seau et corde."""
    r = 0.75
    m.lathe([(r, 0.0), (r, 0.75)], (x, y, z), 'Stone', seg=20)
    m.cyl((x, y, z + 0.72), (x, y, z + 0.76), r * 0.82, 'Earth', seg=20)       # eau sombre au fond (vue de dessus)
    m.cyl((x, y, z + 0.75), (x, y, z + 0.85), r + 0.06, 'Stone_Clean', seg=20)
    for s in (-1, 1):
        m.box((x - 0.07, y + s * (r + 0.15) - 0.07, z), (x + 0.07, y + s * (r + 0.15) + 0.07, z + 2.4), W)
    m.box((x - 0.08, y - r - 0.3, z + 2.3), (x + 0.08, y + r + 0.3, z + 2.42), W)
    m.cyl((x, y - 0.12, z + 2.1), (x, y + 0.12, z + 2.1), 0.12, W, seg=12)
    m.box((x - 0.03, y - 0.13, z + 2.1), (x + 0.03, y + 0.13, z + 2.3), W)
    m.cyl((x - 0.12, y, z + 2.1), (x - 0.12, y, z + 1.2), 0.012, 'Rope', seg=6)
    P.bucket(m, x - 0.12 - 0.0, y, z + 0.85) if False else None
    m.lathe([(0.14, 0.0), (0.17, 0.25)], (x - 0.12, y, z + 0.95), WR, seg=12)
    m.cyl((x - 0.12, y, z + 1.2), (x - 0.12, y, z + 1.21), 0.01, 'Rope', seg=4) if False else None
    m.cyl((x - 0.12, y, z + 1.2), (x - 0.12, y, z + 0.95 + 0.25), 0.01, 'Rope', seg=4) if False else None
    A.gable_roof(m, x, y, z + 2.42, 2.0, 1.2, pitch_deg=30, over=0.35, over_end=0.25, mat='Roof_Slate', axis='y',
                 gable=False, rafters=0)
    P.bucket(m, x + 1.1, y + 0.4, z)


def lantern_string(m, x, y, z=0.0, rot=0.0, L=6.0, n=6):
    """Guirlande de lanternes rouges (chōchin) entre deux poteaux."""
    M = chain(T(x, y, z), Rz(rot))
    H = 3.0
    for s in (-1, 1):
        m.box((-0.07, s * L / 2 - 0.07, 0), (0.07, s * L / 2 + 0.07, H + 0.15), W, M=M)
        m.box((-0.2, s * L / 2 - 0.2, 0), (0.2, s * L / 2 + 0.2, 0.15), 'Stone', M=M, bevel=0.02)
    pts = [(0.0, -L / 2 + L * i / 8, H - 0.25 * math.sin(math.pi * i / 8)) for i in range(9)]
    for p, q in zip(pts, pts[1:]):
        m.cyl(_p(M, p), _p(M, q), 0.012, 'Rope', seg=5)
    for i in range(n):
        t = (i + 0.5) / n
        u = -L / 2 + L * t
        zz = H - 0.25 * math.sin(math.pi * t)
        c = _p(M, (0.0, u, zz))
        A.paper_lantern(m, c[0], c[1], c[2], r=0.18, h=0.36, mat='Lacquer_Red')


def lantern_post(m, x, y, z=0.0):
    """Poteau de bois portant une lanterne en papier (allées, abords des bâtiments)."""
    m.box((x - 0.2, y - 0.2, z), (x + 0.2, y + 0.2, z + 0.12), 'Stone', bevel=0.02)
    m.box((x - 0.06, y - 0.06, z + 0.12), (x + 0.06, y + 0.06, z + 2.4), W)
    m.box((x - 0.04, y - 0.04, z + 2.3), (x + 0.6, y + 0.04, z + 2.38), W)
    A.paper_lantern(m, x + 0.5, y, z + 2.3, r=0.2, h=0.42)


def jizo(m, x, y, z=0.0):
    """Statue de Jizō : socle, corps arrondi, bavoir rouge, petit bonnet."""
    m.box((x - 0.3, y - 0.3, z), (x + 0.3, y + 0.3, z + 0.3), 'Stone', bevel=0.04)
    m.lathe([(0.16, 0.0), (0.2, 0.25), (0.17, 0.55), (0.1, 0.62)], (x, y, z + 0.3), 'Stone_Clean', seg=14)
    m.sphere((x, y, z + 1.03), 0.14, 'Stone_Clean', seg=12, rings=8)
    m.lathe([(0.205, 0.0), (0.18, 0.18), (0.1, 0.22)], (x, y, z + 0.66), 'Lacquer_Red', seg=14)
    m.lathe([(0.15, 0.0), (0.06, 0.12)], (x, y, z + 1.1), 'Lacquer_Red', seg=12)
    m.box((x - 0.3, y - 0.45, z), (x - 0.18, y - 0.3, z + 0.08), 'Ceramic') if False else None
    m.lathe([(0.05, 0.0), (0.07, 0.06)], (x - 0.38, y, z), 'Ceramic', seg=10)


def guardian(m, x, y, z=0.0, rot=0.0):
    """Gardien de pierre stylisé (komainu) assis sur un socle."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.5, -0.4, 0), (0.5, 0.4, 0.7), 'Stone', M=M, bevel=0.05)
    m.box((-0.45, -0.35, 0.7), (0.45, 0.35, 0.8), 'Stone_Clean', M=M, bevel=0.03)
    k = 'Stone_Clean'
    m.sphere(_p(M, (0.1, 0, 1.15)), 0.32, k, seg=12, rings=8, sz=1.2)       # corps
    m.sphere(_p(M, (-0.15, 0, 1.55)), 0.24, k, seg=12, rings=8)              # tête
    m.sphere(_p(M, (-0.3, 0, 1.5)), 0.12, k, seg=10, rings=6)                # museau
    for s in (-1, 1):
        m.cyl(_p(M, (-0.15, s * 0.15, 0.8)), _p(M, (-0.12, s * 0.15, 1.15)), 0.08, k, seg=8)   # pattes avant
        m.sphere(_p(M, (-0.1, s * 0.2, 1.7)), 0.07, k, seg=8, rings=5)                    # oreilles / crinière
    m.sphere(_p(M, (0.4, 0, 1.35)), 0.15, k, seg=10, rings=6, sz=1.4)        # queue en flamme


def offering_box(m, x, y, z=0.0, rot=0.0):
    """Tronc à offrandes (saisen-bako) à lattes, cloche et corde de prière."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.45, -0.75, 0), (0.45, 0.75, 0.55), W, M=M, bevel=0.02)
    for i in range(9):
        u = -0.65 + i * 0.16
        m.box((-0.42, u, 0.55), (0.42, u + 0.06, 0.62), WR, M=M)
    m.box((-0.47, -0.77, 0.62), (0.47, 0.77, 0.66), W, M=M)
    m.box((0.38, -0.05, 0.66), (0.44, 0.05, 2.6), W, M=M)                    # potence
    m.box((0.1, -0.05, 2.55), (0.44, 0.05, 2.62), W, M=M)
    m.sphere(_p(M, (0.15, 0, 2.38)), 0.14, 'Metal_Dark', seg=12, rings=8)    # grelot (suzu)
    m.cyl(_p(M, (0.15, 0, 2.55)), _p(M, (0.15, 0, 2.5)), 0.02, 'Rope', seg=6)
    for s in (-1, 1):
        m.cyl(_p(M, (0.15 + 0.03 * s, 0, 2.25)), _p(M, (0.12 + 0.05 * s, 0, 0.75)), 0.035, 'Rope', seg=8)
    m.box((-0.47, -0.4, 0.66), (-0.45, 0.4, 0.88), 'Calligraphy', M=M) if False else None


def sake_barrels(m, x, y, z=0.0, rot=0.0):
    """Mur de tonneaux de saké offerts (kazaridaru), 3 rangs."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.4, -2.0, 0), (0.4, 2.0, 0.3), W, M=M)
    r, h = 0.3, 0.62
    rows = [(5, 0.3), (4, 0.3 + h), (3, 0.3 + 2 * h)]
    for n, zz in rows:
        for i in range(n):
            u = (i - (n - 1) / 2) * 0.66
            c = _p(M, (0.0, u, zz))
            m.cyl(c, (c[0], c[1], c[2] + h), r, 'Cloth_White', seg=16)
            m.cyl((c[0], c[1], c[2] + h * 0.25), (c[0], c[1], c[2] + h * 0.75), r + 0.01, 'Signboard', seg=16)
            for k in (0.05, h - 0.08):
                m.cyl((c[0], c[1], c[2] + k), (c[0], c[1], c[2] + k + 0.03), r + 0.015, 'Rope', seg=16)
    m.box((-0.35, -1.0, 0.3 + 3 * h), (0.35, 1.0, 0.3 + 3 * h + 0.06), W, M=M) if False else None


def basin(m, x, y, z=0.0, rot=0.0):
    """Bassin d'ablutions (chōzubachi) en pierre, déversoir de bambou, louches."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.5, -0.9, 0), (0.5, 0.9, 0.55), 'Stone', M=M, bevel=0.06)
    m.box((-0.4, -0.8, 0.5), (0.4, 0.8, 0.52), 'Paving', M=M) if False else None
    m.box((-0.38, -0.78, 0.55), (0.38, 0.78, 0.57), 'Metal_Dark', M=M)       # eau (plan sombre légèrement au-dessus)
    m.box((0.5, -0.05, 0), (0.62, 0.05, 1.0), 'Bamboo', M=M)
    m.cyl(_p(M, (0.6, 0, 0.95)), _p(M, (0.2, 0, 0.8)), 0.04, 'Bamboo', seg=8)
    for i in range(3):
        u = -0.5 + i * 0.35
        m.cyl(_p(M, (-0.42, u, 0.57)), _p(M, (0.1, u, 0.62)), 0.012, 'Bamboo', seg=5)
        m.cyl(_p(M, (-0.42, u, 0.57)), _p(M, (-0.42, u, 0.65)), 0.05, 'Bamboo', seg=8)


def ema_rack(m, x, y, z=0.0, rot=0.0, L=2.0):
    """Présentoir à plaquettes votives (ema) sous un petit toit."""
    M = chain(T(x, y, z), Rz(rot))
    for s in (-1, 1):
        m.box((-0.05, s * L / 2 - 0.05, 0), (0.05, s * L / 2 + 0.05, 1.9), W, M=M)
    rng = np.random.default_rng(3)
    for zz in (0.9, 1.25, 1.6):
        m.box((-0.03, -L / 2, zz), (0.03, L / 2, zz + 0.04), W, M=M)
        u = -L / 2 + 0.08
        while u < L / 2 - 0.18:
            m.box((-0.06, u, zz - 0.17), (-0.045, u + 0.15, zz - 0.02), WR,
                  M=chain(M, T(0, u + 0.075, zz), Rz(rng.uniform(-4, 4)), T(0, -u - 0.075, -zz)))
            u += 0.17
    A.gable_roof(m, x, y, z + 1.9, L + 0.2, 0.3, pitch_deg=30, over=0.2, over_end=0.15, mat='Roof_Slate', axis='y' if
                 abs(math.cos(math.radians(rot))) > 0.5 else 'x', gable=False, rafters=0)


def woodpile(m, x, y, z=0.0, rot=0.0):
    """Tas de bûches sous un auvent contre un mur."""
    M = chain(T(x, y, z), Rz(rot))
    for row in range(5):
        n = 8 - (row % 2)
        for i in range(n):
            u = -0.9 + i * 0.24 + (0.12 if row % 2 else 0)
            zz = 0.11 + row * 0.2
            m.cyl(_p(M, (-0.3, u, zz)), _p(M, (0.3, u, zz)), 0.1, 'Bark', seg=8)
    m.box((-0.4, -1.05, 0), (0.4, 1.05, 0.02), W, M=M)


def wagasa(m, x, y, z=0.0, color='Lacquer_Red'):
    """Ombrelle de papier ouverte sur son pied (devant les maisons de thé)."""
    m.box((x - 0.25, y - 0.25, z), (x + 0.25, y + 0.25, z + 0.3), 'Stone', bevel=0.03)
    m.cyl((x, y, z + 0.3), (x, y, z + 2.5), 0.03, 'Bamboo', seg=8)
    m.lathe([(1.2, 0.0), (0.6, 0.25), (0.05, 0.4)], (x, y, z + 2.1), color, seg=24)
    for i in range(16):
        a = 2 * math.pi * i / 16
        m.cyl((x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), z + 1.8), (x + 0.9 * math.cos(a), y + 0.9 * math.sin(a), z + 2.17), 0.008, 'Bamboo', seg=4)


def signpost(m, x, y, z=0.0):
    """Poteau indicateur à flèches de bois."""
    m.box((x - 0.06, y - 0.06, z), (x + 0.06, y + 0.06, z + 2.3), W)
    for k, (ang, zz) in enumerate(((20, 1.9), (140, 1.6), (260, 1.3))):
        M = chain(T(x, y, z + zz), Rz(ang - 90))
        picture(m, chain(M, T(-0.015, 0.45, 0)), 0.8, 0.2, 'Signboard', d=0.03)


def stone_bench(m, x, y, z=0.0, rot=0.0, L=1.8):
    M = chain(T(x, y, z), Rz(rot))
    for s in (-1, 1):
        m.box((-0.2, s * (L / 2 - 0.25) - 0.15, 0), (0.2, s * (L / 2 - 0.25) + 0.15, 0.38), 'Stone', M=M, bevel=0.03)
    m.box((-0.25, -L / 2, 0.38), (0.25, L / 2, 0.48), 'Stone_Clean', M=M, bevel=0.03)


def planter(m, x, y, z=0.0, rot=0.0, L=1.6):
    """Jardinière en bois garnie d'arbustes."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.3, -L / 2, 0), (0.3, L / 2, 0.45), WR, M=M, bevel=0.01)
    m.box((-0.26, -L / 2 + 0.04, 0.42), (0.26, L / 2 - 0.04, 0.44), 'Earth', M=M)
    for i in range(int(L / 0.45)):
        c = _p(M, (0.0, -L / 2 + 0.25 + i * 0.45, 0.6))
        m.sphere(c, 0.28, 'Leaves', seg=10, rings=6, sz=0.8)


def rice_sacks(m, x, y, z=0.0, rot=0.0):
    """Pile de sacs de riz en paille et de caisses."""
    M = chain(T(x, y, z), Rz(rot))
    for i, (px, py, pz) in enumerate(((0, -0.35, 0), (0, 0.35, 0), (0, 0, 0.36))):
        m.lathe([(0.0, 0.0), (0.24, 0.03), (0.28, 0.18), (0.24, 0.34), (0.0, 0.37)], _p(M, (px, py, pz)), 'Rope', seg=12)
    P.crate(m, *_p(M, (0.0, 1.0, 0.0)), rot=rot)
    P.crate(m, *_p(M, (0.0, 1.0, 0.4)), s=(0.5, 0.4, 0.35), rot=rot + 10)


def hokora(m, x, y, z=0.0, rot=0.0):
    """Petit oratoire de bord de chemin : socle de pierre, niche en bois, toit, offrandes."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.5, -0.5, 0), (0.5, 0.5, 0.6), 'Stone', M=M, bevel=0.04)
    m.box((-0.35, -0.35, 0.6), (0.35, 0.35, 1.3), W, M=M, bevel=0.01)
    m.box((-0.36, -0.2, 0.7), (-0.35, 0.2, 1.15), 'Lacquer_Red', M=M)
    m.box((-0.36, -0.03, 0.7), (-0.355, 0.03, 1.15), 'Metal_Dark', M=M)
    A.gable_roof(m, x, y, z + 1.3, 0.7, 0.7, pitch_deg=32, over=0.2, over_end=0.15, mat='Wood_Shingle',
                 axis='x' if abs(math.sin(math.radians(rot))) > 0.5 else 'y', rafters=0, gable_mat=W)
    c = _p(M, (-0.42, -0.25, 0.6))
    m.lathe([(0.05, 0.0), (0.07, 0.1)], c, 'Ceramic', seg=10)
    c = _p(M, (-0.42, 0.25, 0.6))
    m.lathe([(0.04, 0.0), (0.06, 0.05), (0.03, 0.14)], c, 'Ceramic', seg=10)


# ---------------------------------------------------------------- exports
def _mk(name, fn, col=None, free=False):
    m = Mesh(name)
    fn(m)
    if col:
        for c, s in col:
            m.collision_box(c, s)
    if free:
        m.tags = ['free'] * len(m.V)
    return m


@asset('SM_Prop_Cart', 'props', 'Charrette à bras (2 roues) chargée de sacs de riz')
def _cart():
    return _mk('SM_Prop_Cart', lambda m: cart(m, 0, 0), col=[((0.7, 0, 0.6), (3.3, 1.6, 1.2))])


@asset('SM_Prop_Laundry_4m', 'props', 'Étendoir à linge 4 m : perches, draps et kimonos')
def _laundry():
    return _mk('SM_Prop_Laundry_4m', lambda m: laundry(m, 0, 0), col=[((0, s * 2, 1.05), (0.15, 0.15, 2.1)) for s in (-1, 1)])


@asset('SM_Prop_SignStand', 'props', 'Enseigne posée en A (kanban) devant une boutique')
def _asign():
    return _mk('SM_Prop_SignStand', lambda m: a_sign(m, 0, 0), col=[((0, 0, 0.6), (0.5, 0.7, 1.2))])


@asset('SM_Prop_SignPost', 'props', 'Enseigne verticale sur poteau (3 m)')
def _psign():
    return _mk('SM_Prop_SignPost', lambda m: post_sign(m, 0, 0), col=[((0, 0, 1.5), (0.3, 0.6, 3.0))])


@asset('SM_Prop_Noren', 'props', 'Rideau d\'entrée (noren) 1,8 m, 3 pans ; pivot = tringle (à poser sous un linteau)')
def _noren():
    return _mk('SM_Prop_Noren', lambda m: noren(m, 0, 0, 0.0), free=True)


@asset('SM_Prop_PlantPine', 'props', 'Pin taillé en pot')
def _pine():
    return _mk('SM_Prop_PlantPine', lambda m: potted_plant(m, 0, 0, kind='pine'), col=[((0, 0, 0.2), (0.6, 0.6, 0.4))])


@asset('SM_Prop_PlantBall', 'props', 'Buis boule en pot')
def _ball():
    return _mk('SM_Prop_PlantBall', lambda m: potted_plant(m, 0, 0, kind='ball'), col=[((0, 0, 0.2), (0.6, 0.6, 0.4))])


@asset('SM_Prop_PlantBamboo', 'props', 'Bambous en pot (~2 m)')
def _bamb():
    return _mk('SM_Prop_PlantBamboo', lambda m: potted_plant(m, 0, 0, kind='bamboo'), col=[((0, 0, 0.2), (0.6, 0.6, 0.4))])


@asset('SM_Fence_Bamboo_4m', 'kit', 'Clôture de bambou (yotsume-gaki), 4 m × 1,6 m')
def _bfence():
    return _mk('SM_Fence_Bamboo_4m', lambda m: bamboo_fence(m, (0, -2), (0, 2)), col=[((0, 0, 0.8), (0.15, 4.0, 1.6))])


@asset('SM_Prop_Well', 'props', 'Puits : margelle de pierre, toit, poulie, seaux')
def _well():
    return _mk('SM_Prop_Well', lambda m: well(m, 0, 0), col=[((0, 0, 0.42), (1.6, 1.6, 0.85))])


@asset('SM_Prop_LanternString_6m', 'props', 'Guirlande de 6 lanternes rouges entre deux poteaux (6 m, h 3 m)')
def _lstring():
    return _mk('SM_Prop_LanternString_6m', lambda m: lantern_string(m, 0, 0), col=[((0, s * 3, 1.5), (0.2, 0.2, 3.0)) for s in (-1, 1)])


@asset('SM_Prop_LanternPost', 'props', 'Poteau de bois avec lanterne en papier (2,4 m)')
def _lpost():
    return _mk('SM_Prop_LanternPost', lambda m: lantern_post(m, 0, 0), col=[((0, 0, 1.2), (0.2, 0.2, 2.4))])


@asset('SM_Prop_Jizo', 'props', 'Statue de Jizō au bavoir rouge')
def _jizo():
    return _mk('SM_Prop_Jizo', lambda m: jizo(m, 0, 0), col=[((0, 0, 0.6), (0.6, 0.6, 1.2))])


@asset('SM_Prop_Guardian', 'props', 'Gardien de pierre (komainu) sur socle, à poser par paire (miroir)')
def _guard():
    return _mk('SM_Prop_Guardian', lambda m: guardian(m, 0, 0), col=[((0, 0, 0.9), (1.0, 0.8, 1.8))])


@asset('SM_Prop_OfferingBox', 'props', 'Tronc à offrandes avec grelot et corde de prière')
def _obox():
    return _mk('SM_Prop_OfferingBox', lambda m: offering_box(m, 0, 0), col=[((0, 0, 0.35), (0.95, 1.55, 0.7))])


@asset('SM_Prop_SakeBarrels', 'props', 'Mur de tonneaux de saké offerts (3 rangs, 4 m)')
def _sake():
    return _mk('SM_Prop_SakeBarrels', lambda m: sake_barrels(m, 0, 0), col=[((0, 0, 1.1), (0.8, 4.0, 2.2))])


@asset('SM_Prop_Basin', 'props', 'Bassin d\'ablutions (chōzubachi) avec déversoir de bambou et louches')
def _basin():
    return _mk('SM_Prop_Basin', lambda m: basin(m, 0, 0), col=[((0, 0, 0.3), (1.0, 1.8, 0.6))])


@asset('SM_Prop_EmaRack', 'props', 'Présentoir à plaquettes votives (ema), 2 m')
def _ema():
    return _mk('SM_Prop_EmaRack', lambda m: ema_rack(m, 0, 0), col=[((0, 0, 1.0), (0.2, 2.1, 2.0))])


@asset('SM_Prop_Woodpile', 'props', 'Tas de bûches (2 m)')
def _wood():
    return _mk('SM_Prop_Woodpile', lambda m: woodpile(m, 0, 0), col=[((0, 0, 0.5), (0.6, 2.1, 1.0))])


@asset('SM_Prop_Wagasa', 'props', 'Ombrelle de papier rouge sur pied (2,5 m)')
def _wagasa():
    return _mk('SM_Prop_Wagasa', lambda m: wagasa(m, 0, 0), col=[((0, 0, 1.2), (0.3, 0.3, 2.4))])


@asset('SM_Prop_Signpost', 'props', 'Poteau indicateur à trois flèches')
def _spost():
    return _mk('SM_Prop_Signpost', lambda m: signpost(m, 0, 0), col=[((0, 0, 1.15), (0.15, 0.15, 2.3))])


@asset('SM_Prop_StoneBench', 'props', 'Banc de pierre 1,8 m')
def _sbench():
    return _mk('SM_Prop_StoneBench', lambda m: stone_bench(m, 0, 0), col=[((0, 0, 0.24), (0.5, 1.8, 0.48))])


@asset('SM_Prop_Planter', 'props', 'Jardinière en bois garnie d\'arbustes, 1,6 m')
def _planter():
    return _mk('SM_Prop_Planter', lambda m: planter(m, 0, 0), col=[((0, 0, 0.3), (0.6, 1.6, 0.6))])


@asset('SM_Prop_RiceSacks', 'props', 'Sacs de riz en paille et caisses empilés')
def _rice():
    return _mk('SM_Prop_RiceSacks', lambda m: rice_sacks(m, 0, 0), col=[((0, 0.3, 0.4), (0.7, 1.9, 0.8))])


@asset('SM_Prop_Hokora', 'props', 'Petit oratoire de bord de chemin avec offrandes')
def _hokora():
    return _mk('SM_Prop_Hokora', lambda m: hokora(m, 0, 0), col=[((0, 0, 0.7), (1.0, 1.0, 1.4))])
