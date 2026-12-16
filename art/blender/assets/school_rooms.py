"""Aménagement des pièces de l'école (fonctions réutilisables, pas d'asset ici).

Chaque fonction reçoit le rectangle intérieur de la pièce (x0, x1, y0, y1), le niveau du sol z
et, si besoin, la sous-face du plafond zc. Repère Unreal, mètres.
"""
import math
import numpy as np
from kit import archi as A
from . import furniture as F
from . import props as P

W = 'Wood_Dark'


def lanterns(m, x0, x1, y0, y1, zc, step=6.0, s=0.36, h=0.5):
    nx = max(1, int((x1 - x0) / step))
    ny = max(1, int((y1 - y0) / step))
    for i in range(nx):
        for j in range(ny):
            A.hanging_lantern_box(m, x0 + (i + 0.5) * (x1 - x0) / nx, y0 + (j + 0.5) * (y1 - y0) / ny, zc, s=s, h=h)


# ---------------------------------------------------------------- rez-de-chaussée et étages
def classroom(m, x0, x1, y0, y1, z):
    """Salle de cours allongée selon Y : tableau sur le mur y0, élèves tournés vers -Y."""
    cx = (x0 + x1) / 2
    F.blackboard(m, cx, y0 + 0.02, z, rot=90, w=7.0, h=1.9)
    m.box((x0 + 1.0, y0 + 0.05, z), (x1 - 1.0, y0 + 2.6, z + 0.22), W, bevel=0.02)          # estrade
    F.desk(m, cx, y0 + 1.7, z + 0.22, rot=90, w=1.8, d=0.8)
    F.chair(m, cx, y0 + 1.0, z + 0.22, rot=-90)
    nx = max(4, min(7, int((x1 - x0 - 2.8) / 2.6) + 1))
    for i in range(nx):
        for j in range(9):
            xx = x0 + 1.4 + i * (x1 - x0 - 2.8) / (nx - 1)
            yy = y0 + 5.5 + j * 2.6
            if yy > y1 - 4.0:
                continue
            F.desk(m, xx, yy, z, rot=90, book=(i + j) % 3 == 0)
            F.chair(m, xx, yy + 0.6, z, rot=90)
    for k in range(3):
        F.shelf(m, x0 + 2.0 + k * 2.1, y1 - 0.25, z, rot=-90, kind='books' if k != 1 else 'scrolls', seed=k + int(y0))
    F.notice_board(m, x1 - 0.05, y1 - 4.0, z, rot=180)


def staff_room(m, x0, x1, y0, y1, z):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for gx in np.arange(x0 + 4.0, x1 - 3.0, 4.5):
        for s in (-1, 1):
            for k in range(2):
                yy = cy + (k - 0.5) * 1.6
                F.desk(m, gx + s * 0.45, yy, z, rot=0 if s > 0 else 180, w=1.4, d=0.9)
                F.chair(m, gx + s * 1.25, yy, z, rot=0 if s > 0 else 180)
    for k in range(int((x1 - x0 - 2) / 2.2)):
        F.shelf(m, x0 + 1.2 + k * 2.2, y0 + 0.25, z, rot=90, w=2.0, kind='books' if k % 2 else 'scrolls', seed=k)
    F.notice_board(m, x0 + 0.05, cy, z, rot=0)


def laboratory(m, x0, x1, y0, y1, z):
    cy = (y0 + y1) / 2
    for i, x in enumerate(np.arange(x0 + 4.0, x1 - 3.0, 5.5)):
        F.lab_table(m, x, cy, z, rot=90, L=4.0, seed=i)
    for k in range(int((x1 - x0 - 2) / 2.4)):
        F.shelf(m, x0 + 1.4 + k * 2.4, y0 + 0.25, z, rot=90, kind='jars', seed=k)
    F.blackboard(m, x0 + 0.02, cy, z, rot=0, w=5.0)


def principal_office(m, x0, x1, y0, y1, z):
    """Bureau du directeur : tatamis, estrade, grand bureau, poupées maudites en rayonnage."""
    cy = (y0 + y1) / 2
    F.tatami_floor(m, x0, x1, y0, y1, z)
    zt = z + 0.05
    m.box((x0, y0, zt), (x0 + 5.0, y1, zt + 0.18), 'Wood_Floor')
    zj = zt + 0.18
    F.desk(m, x0 + 2.6, cy, zj, rot=0, w=3.0, d=1.2, h=0.8)
    m.box((x0 + 1.2, cy - 0.45, zj), (x0 + 1.9, cy + 0.45, zj + 0.5), 'Cloth_Indigo', bevel=0.05)
    m.box((x0 + 1.2, cy - 0.45, zj + 0.5), (x0 + 1.35, cy + 0.45, zj + 1.5), 'Cloth_Indigo', bevel=0.04)
    # tokonoma : rouleau et bonsaï
    m.box((x0 + 0.02, cy + 2.4, zj), (x0 + 0.9, cy + 4.0, zj + 0.18), W)
    m.box((x0 + 0.02, cy + 2.8, zj + 1.0), (x0 + 0.05, cy + 3.6, zj + 2.6), 'Paper')
    m.lathe([(0.15, 0), (0.22, 0.25), (0.12, 0.3)], (x0 + 0.5, cy + 3.2, zj + 0.18), 'Ceramic', seg=12)
    m.sphere((x0 + 0.5, cy + 3.2, zj + 0.75), 0.3, 'Bark', sz=0.6)
    m.cyl((x0 + 0.5, cy + 3.2, zj + 0.45), (x0 + 0.5, cy + 3.2, zj + 0.6), 0.05, 'Bark')
    for k in range(int((x1 - x0 - 7) / 2.3)):
        F.shelf(m, x0 + 6.0 + k * 2.3, y1 - 0.25, zt, rot=-90, kind='dolls', seed=30 + k)
    F.low_table(m, x1 - 4.0, cy, zt)
    for (ax, ay) in ((x1 - 0.6, y0 + 0.6), (x1 - 0.6, y1 - 0.6), (x0 + 5.6, y0 + 0.6)):
        F.andon(m, ax, ay, zt)
    F.screen(m, x0 + 5.8, cy - 2.5, zt, rot=90)


def infirmary(m, x0, x1, y0, y1, z):
    for i, x in enumerate(np.arange(x0 + 2.0, x1 - 4.0, 3.2)):
        F.bed(m, x, y0 + 1.4, z, rot=90)
        F.screen(m, x + 1.5, y0 + 1.6, z, rot=0)
    F.desk(m, x1 - 2.0, y1 - 1.6, z, w=1.6, d=0.8)
    F.chair(m, x1 - 1.3, y1 - 1.6, z, rot=180)
    for k in range(3):
        F.shelf(m, x1 - 0.25, y0 + 1.5 + k * 2.2, z, rot=180, kind='jars', seed=10 + k)
    F.long_table(m, (x0 + x1) / 2 - 2, y1 - 2.0, z, L=4.0, wd=1.0, rot=90, chairs=False)


def archives(m, x0, x1, y0, y1, z, kind_mod=3, avoid=()):
    """Rayonnages en épis (perpendiculaires au grand côté) ; avoid : abscisses (ou ordonnées) à éviter (poteaux)."""
    if (x1 - x0) >= (y1 - y0):
        for i, x in enumerate(np.arange(x0 + 2.5, x1 - 2.0, 3.0)):
            if any(abs(x - a) < 0.8 for a in avoid):
                continue
            F.shelf(m, x, (y0 + y1) / 2, z, rot=0, w=min(6.0, y1 - y0 - 4.5), h=3.0, d=0.5,
                    kind='books' if i % kind_mod else 'scrolls', seed=i * 3)
    else:
        for i, y in enumerate(np.arange(y0 + 2.5, y1 - 2.0, 3.0)):
            if any(abs(y - a) < 0.8 for a in avoid):
                continue
            F.shelf(m, (x0 + x1) / 2, y, z, rot=90, w=min(6.0, x1 - x0 - 4.5), h=3.0, d=0.5,
                    kind='books' if i % kind_mod else 'scrolls', seed=i * 3)


def dolls_room(m, x0, x1, y0, y1, z):
    for k in range(int((x1 - x0 - 2) / 2.4)):
        F.shelf(m, x0 + 1.4 + k * 2.4, y0 + 0.25, z, rot=90, kind='dolls', seed=50 + k)
        F.shelf(m, x0 + 1.4 + k * 2.4, y1 - 0.25, z, rot=-90, kind='dolls', seed=80 + k)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    F.long_table(m, cx, cy + 2.5, z, L=10.0, wd=1.6, rot=90, chairs=False)
    for i in range(6):
        F.chair(m, cx - 4 + i * 1.6, cy + 1.3, z, rot=90)


def meeting_hall(m, x0, x1, y0, y1, z):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    F.long_table(m, cx, cy, z, L=min(24.0, y1 - y0 - 8), wd=2.0, rot=0)
    for y in np.linspace(y0 + 2, y1 - 2, 5):
        F.andon(m, x1 - 0.5, y, z)


def dojo(m, x0, x1, y0, y1, z):
    F.tatami_floor(m, x0 + 1.0, x1 - 1.0, y0 + 2.0, y1 - 2.0, z)
    for y in np.arange(y0 + 3.0, y1 - 3.0, 6.0):
        F.weapon_rack(m, x1 - 0.5, y, z, rot=180, L=3.0)
    for y in (y0 + 0.9, y1 - 0.9):
        for x in np.arange(x0 + 2.0, x1 - 1.0, 2.5):
            F.makiwara(m, x, y, z)


def meditation(m, x0, x1, y0, y1, z):
    for i, x in enumerate(np.arange(x0 + 3.0, x1 - 2.0, 5.0)):
        F.low_table(m, x, (y0 + y1) / 2 + 2.5, z, rot=0)
    for x in np.arange(x0 + 2.0, x1 - 1.0, 6.0):
        F.andon(m, x, y0 + 0.5, z)
        F.andon(m, x, y1 - 0.5, z)


# ---------------------------------------------------------------- sous-sols
def caves(m, x0, x1, y0, y1, z):
    for k in range(int((y1 - y0 - 3) / 2.4)):
        F.shelf(m, x0 + 0.5, y0 + 1.5 + k * 2.4, z, rot=0, w=2.0, h=2.4, kind='jars', seed=60 + k)
    for i in range(int((y1 - y0 - 4) / 1.6)):
        for j in range(2):
            P.barrel(m, x1 - 1.0 - j * 0.8, y0 + 1.5 + i * 1.6, z)
    for i in range(10):
        P.crate(m, (x0 + x1) / 2 + (i % 2) * 0.7, y0 + 3 + (i // 2) * 1.0, z)
        if i % 3 == 0:
            P.crate(m, (x0 + x1) / 2 + (i % 2) * 0.7, y0 + 3 + (i // 2) * 1.0, z + 0.4, s=(0.5, 0.4, 0.35))


def sealed_chamber(m, x0, x1, y0, y1, z, zc):
    """Chambre scellée : piédestaux, coffrets laqués scellés, shimenawa, autel au fond."""
    cx = (x0 + x1) / 2
    for i, py in enumerate(np.arange(y0 + 3.0, y1 - 4.0, 3.2)):
        for px in (x0 + 3.0, x1 - 4.0):
            m.box((px - 0.5, py - 0.5, z), (px + 0.5, py + 0.5, z + 0.9), 'Stone_Clean', bevel=0.04)
            m.box((px - 0.25, py - 0.3, z + 0.9), (px + 0.25, py + 0.3, z + 1.25), 'Lacquer_Red', bevel=0.02)
            m.box((px - 0.04, py - 0.32, z + 0.9), (px + 0.04, py + 0.32, z + 1.27), 'Paper')
            m.box((px - 0.27, py - 0.04, z + 0.9), (px + 0.27, py + 0.04, z + 1.27), 'Paper')
    m.cyl((x0 + 0.4, y1 - 1.2, zc - 0.6), (x1 - 0.4, y1 - 1.2, zc - 0.6), 0.1, 'Rope', seg=10)
    for k in range(5):
        xx = x0 + 1.5 + k * (x1 - x0 - 3) / 4
        m.box((xx - 0.08, y1 - 1.23, zc - 1.1), (xx + 0.08, y1 - 1.17, zc - 0.7), 'Paper')
    m.box((cx - 1.5, y1 - 1.0, z), (cx + 1.5, y1 - 0.2, z + 1.0), W, bevel=0.02)
    for x in (cx - 1.0, cx + 1.0):
        F.andon(m, x, y1 - 0.6, z + 1.0)


def training_under(m, x0, x1, y0, y1, z):
    for y in np.arange(y0 + 3.0, y1 - 3.0, 8.0):
        F.makiwara(m, x0 + 1.2, y, z)
        F.makiwara(m, x0 + 1.2, y + 2.5, z)
        F.weapon_rack(m, x1 - 0.5, y + 1.2, z, rot=180, L=3.0)


def morgue(m, x0, x1, y0, y1, z, zc):
    # mur de casiers réfrigérés contre le mur x0 (colonnes le long de Y)
    for i in range(int((y1 - y0 - 4) / 1.0)):
        yy = y0 + 1.2 + i * 1.0
        for j in range(3):
            zz = z + 0.2 + j * 0.8
            m.box((x0 + 0.05, yy, zz), (x0 + 0.95, yy + 0.95, zz + 0.75), 'Metal_Dark', bevel=0.02)
            m.box((x0 + 0.95, yy + 0.35, zz + 0.33), (x0 + 1.0, yy + 0.6, zz + 0.42), 'Stone_Clean')
    m.box((x0 + 0.05, y0 + 1.1, z), (x0 + 1.0, y0 + 1.2 + int((y1 - y0 - 4) / 1.0) * 1.0, z + 0.2), 'Metal_Dark')
    cx = (x0 + x1) / 2 + 1.0
    for cy in np.arange(y0 + 3.0, y1 - 2.0, 4.0):
        m.box((cx - 0.3, cy - 0.3, z), (cx + 0.3, cy + 0.3, z + 0.8), 'Stone_Clean', bevel=0.03)
        m.box((cx - 0.45, cy - 1.1, z + 0.8), (cx + 0.45, cy + 1.1, z + 0.92), 'Stone_Clean', bevel=0.03)
        m.box((cx - 0.35, cy - 0.85, z + 0.92), (cx + 0.35, cy + 0.85, z + 1.05), 'Canvas', bevel=0.05)
    m.box((x1 - 1.0, y0 + 1.0, z), (x1 - 0.05, y0 + 7.0, z + 0.9), W, bevel=0.01)
    m.box((x1 - 1.05, y0 + 0.95, z + 0.9), (x1 - 0.05, y0 + 7.05, z + 0.96), 'Stone_Clean')
    for k in range(3):
        F.shelf(m, x1 - 0.3, y0 + 2.0 + k * 2.0, z + 0.96, rot=180, h=1.5, d=0.35, kind='jars', seed=40 + k)
    F.desk(m, x1 - 1.5, y1 - 1.5, z, rot=0, w=1.4, d=0.8)
    F.chair(m, x1 - 2.2, y1 - 1.5, z, rot=0)


def _strips(m, rng, axis, fixed, inward, a0, a1, z, rows=6):
    """Talismans en bandes de papier sur une face de mur (axis 'x' : mur à x = fixed)."""
    u = a0 + 0.08
    while u < a1 - 0.12:
        for row in range(rows):
            zz = z + 0.3 + row * 0.5 + rng.uniform(-0.06, 0.06)
            lo, hi = sorted((fixed, fixed + inward * 0.012))
            if axis == 'x':
                m.box((lo, u, zz), (hi, u + 0.09, zz + 0.4), 'Paper')
            else:
                m.box((u, lo, zz), (u + 0.09, hi, zz + 0.4), 'Paper')
        u += 0.14 + rng.uniform(0, 0.05)


def confinement(m, x0, x1, y0, y1, z, zc, door_c, wall_t, door_side='x1'):
    """Salle de confinement : murs et plafond couverts de talismans, chaise au centre,
    cercle de sceau à la craie, porte lourde à deux battants sur le mur x1 ou y1 (centrée sur door_c)."""
    rng = np.random.default_rng(77)
    _strips(m, rng, 'x', x0, 1, y0, y1, z)
    _strips(m, rng, 'y', y0, 1, x0, x1, z)
    if door_side == 'x1':
        _strips(m, rng, 'y', y1, -1, x0, x1, z)
        for (a0, a1) in ((y0, door_c - 1.2), (door_c + 1.2, y1)):
            _strips(m, rng, 'x', x1, -1, a0, a1, z)
    else:
        _strips(m, rng, 'x', x1, -1, y0, y1, z)
        for (a0, a1) in ((x0, door_c - 1.2), (door_c + 1.2, x1)):
            _strips(m, rng, 'y', y1, -1, a0, a1, z)
    for i in range(160):
        xx = rng.uniform(x0 + 0.2, x1 - 0.3)
        yy = rng.uniform(y0 + 0.2, y1 - 0.5)
        m.box((xx, yy, zc - 0.012), (xx + 0.1, yy + 0.42, zc), 'Paper')
    for (p0, p1) in (((x0 + 0.05, y0 + 0.3), (x0 + 0.05, y1 - 0.3)), ((x0 + 0.3, y0 + 0.05), (x1 - 0.3, y0 + 0.05))):
        m.cyl((p0[0], p0[1], z + 3.2), (p1[0], p1[1], z + 3.2), 0.06, 'Rope', seg=8)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    F.chair(m, cx, cy, z, rot=0)
    n = 48
    for r in (1.6, 1.75, 2.6):
        for i in range(n):
            a0 = 2 * math.pi * i / n
            a1 = 2 * math.pi * (i + 1) / n
            m.prism([(cx + (r - 0.03) * math.cos(a0), cy + (r - 0.03) * math.sin(a0)),
                     (cx + (r + 0.03) * math.cos(a0), cy + (r + 0.03) * math.sin(a0)),
                     (cx + (r + 0.03) * math.cos(a1), cy + (r + 0.03) * math.sin(a1)),
                     (cx + (r - 0.03) * math.cos(a1), cy + (r - 0.03) * math.sin(a1))], z, z + 0.008, 'Chalk')
    A.hanging_lantern_box(m, cx, cy, zc, s=0.3, h=0.42)
    # porte lourde : battants épais bardés de fer, ouverts à 90° côté couloir
    for s in (-1, 1):
        a, b = sorted((door_c + s * 0.9, door_c + s * 1.05))
        if door_side == 'x1':
            xa = x1 + wall_t
            m.box((xa, a, z + 0.02), (xa + 0.95, b, z + 2.35), W, bevel=0.01)
            for zz in (z + 0.4, z + 1.2, z + 2.0):
                m.box((xa + 0.02, a - 0.01, zz), (xa + 0.93, b + 0.01, zz + 0.08), 'Metal_Dark')
            m.box((xa + 0.3, a - 0.012, z + 1.0), (xa + 0.36, b + 0.012, z + 1.3), 'Paper')
        else:
            ya = y1 + wall_t
            m.box((a, ya, z + 0.02), (b, ya + 0.95, z + 2.35), W, bevel=0.01)
            for zz in (z + 0.4, z + 1.2, z + 2.0):
                m.box((a - 0.01, ya + 0.02, zz), (b + 0.01, ya + 0.93, zz + 0.08), 'Metal_Dark')
            m.box((a - 0.012, ya + 0.3, z + 1.0), (b + 0.012, ya + 0.36, z + 1.3), 'Paper')


def cells(m, x0, x1, y0, y1, z, zc):
    """Cachots : rangée de cellules à barreaux de bois le long du mur x0."""
    d = 3.0
    xb = x0 + d
    for y in np.arange(y0, y1 - 2.9, 3.0):
        m.box((x0, y - 0.1 if y > y0 else y, z), (xb, y + 0.1 if y > y0 else y + 0.1, zc), 'Stone_Clean')
        for k in range(12):
            yy = y + 0.3 + k * 0.22
            if abs(yy - (y + 1.5)) < 0.5:
                continue
            m.box((xb - 0.05, yy - 0.04, z), (xb + 0.05, yy + 0.04, zc), W)
        m.box((xb - 0.08, y + 0.1, zc - 0.25), (xb + 0.08, y + 2.9, zc), W)
        m.box((xb - 0.08, y + 0.1, z), (xb + 0.08, y + 2.9, z + 0.12), W)
        m.box((x0 + 0.3, y + 0.5, z), (x0 + 2.2, y + 1.3, z + 0.25), 'Wood_Raw')
        P.bucket(m, x0 + 2.4, y + 2.3, z)


def ritual(m, x0, x1, y0, y1, z):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    n = 64
    for r in (3.0, 3.2, 4.2):
        for i in range(n):
            a0 = 2 * math.pi * i / n
            a1 = 2 * math.pi * (i + 1) / n
            m.prism([(cx + (r - 0.03) * math.cos(a0), cy + (r - 0.03) * math.sin(a0)),
                     (cx + (r + 0.03) * math.cos(a0), cy + (r + 0.03) * math.sin(a0)),
                     (cx + (r + 0.03) * math.cos(a1), cy + (r + 0.03) * math.sin(a1)),
                     (cx + (r - 0.03) * math.cos(a1), cy + (r - 0.03) * math.sin(a1))], z, z + 0.008, 'Chalk')
    for k in range(8):
        a = 2 * math.pi * k / 8
        A.toro(m, cx + 4.8 * math.cos(a), cy + 4.8 * math.sin(a), z, s=0.6)
    m.box((cx - 0.6, cy - 0.6, z), (cx + 0.6, cy + 0.6, z + 0.5), 'Stone_Clean', bevel=0.04)
