"""Décor intérieur (lot 2) : ce qui fait qu'une pièce paraît habitée.

Objets muraux : dos contre le mur au point (x, y), face vers +X local (rot = 0 : mur en x, pièce vers +x ;
rot = 180 : pièce vers −x ; rot = 90 : mur en y, pièce vers +y ; rot = −90 : pièce vers −y).
Objets posés : pivot au pied, au centre. Hauteurs en m au-dessus du sol z.
Assets seuls (SM_Decor_*) : façade vers −X comme les autres props, dos au mur en x = 0.
Les fonctions sont utilisées dans le mobilier des bâtiments ; chaque objet existe aussi en asset seul (groupe decor).
"""
import math
import numpy as np
from kit.core import Mesh, T, Rz, S, chain
from kit import archi as A
from kit.registry import asset
from .furniture import apply_pt as _p
from .props_ext import picture, potted_plant

W = 'Wood_Dark'
WR = 'Wood_Raw'

PAINTINGS = ('Painting_Waves', 'Painting_Gold', 'Painting_Crane', 'Painting_Fuji', 'Painting_Koi', 'Painting_Sakura',
             'Painting_Moon', 'Painting_Enso', 'Painting_Autumn')
SCROLLS = ('Scroll_Ink', 'Calligraphy', 'Calligraphy_2', 'Calligraphy_3', 'Scroll_Bamboo', 'Scroll_Plum', 'Ofuda')
WALL_OFF = 0.04          # décollement du mur : passe devant les lisses et poteaux apparents (saillie 2,5 cm)


class Gallery:
    """Tirage des images d'un même espace (couloir, pièce) : chaque image au plus `limit` fois, ordre aléatoire."""

    def __init__(self, seed, limit=2):
        self.rng = np.random.default_rng(abs(int(seed)))
        self.limit = limit
        self.count = {}

    def take(self, pool):
        free = [p for p in pool if self.count.get(p, 0) < self.limit]
        if not free:
            free = list(pool)
        low = min(self.count.get(p, 0) for p in free)
        best = [p for p in free if self.count.get(p, 0) == low]
        mat = best[int(self.rng.integers(len(best)))]
        self.count[mat] = self.count.get(mat, 0) + 1
        return mat

    def item(self, kind):
        """(largeur, fonction murale) pour un type d'objet, avec taille et hauteur variées."""
        r = self.rng
        if kind == 'frame':
            mat = self.take(PAINTINGS)
            h = float(r.choice((0.7, 0.8, 0.9, 1.0)))
            w = round(h * float(r.uniform(1.3, 2.1)), 2)
            zc = 2.15 - h / 2 - float(r.uniform(0.0, 0.15))
            return w + 0.12, lambda m, x, y, z, rot: framed(m, x, y, z, rot, w=w, h=h, mat=mat, zc=zc)
        if kind == 'scroll':
            mat = self.take(SCROLLS)
            w = float(r.choice((0.5, 0.6, 0.7)))
            h = round(w * float(r.uniform(2.4, 3.0)), 2)
            top = float(r.uniform(2.5, 2.8))
            return w + 0.2, lambda m, x, y, z, rot: kakejiku(m, x, y, z, rot, w=w, h=h, mat=mat, top=top)
        if kind == 'banner':
            mat = self.take(SCROLLS)
            w = float(r.choice((0.8, 0.9, 1.0)))
            h = float(r.uniform(2.0, 2.6))
            return w + 0.3, lambda m, x, y, z, rot: banner(m, x, y, z, rot, w=w, h=h, mat=mat, top=h + 1.0)
        if kind == 'clock':
            return 0.5, lambda m, x, y, z, rot: wall_clock(m, x, y, z, rot)
        if kind == 'kamidana':
            return 1.5, lambda m, x, y, z, rot: kamidana(m, x, y, z, rot)
        raise ValueError(kind)


# ---------------------------------------------------------------- muraux
def kakejiku(m, x, y, z, rot=0.0, w=0.62, h=1.7, mat='Scroll_Ink', top=2.6):
    """Rouleau suspendu : monture en tissu, peinture, baguette haute, rouleau bas à embouts, cordon."""
    M = chain(T(x, y, z), Rz(rot), T(WALL_OFF, 0, 0))
    zb = top - h
    m.box((0.0, -w / 2 - 0.05, zb), (0.008, w / 2 + 0.05, top), 'Cloth_Indigo', M=M, grain=2)
    picture(m, chain(M, T(0.008, 0, zb + 0.28)), w, h - 0.55, mat, d=0.004)
    m.box((0.004, -w / 2 - 0.06, top - 0.03), (0.024, w / 2 + 0.06, top + 0.01), W, M=M)
    m.cyl(_p(M, (0.022, -w / 2 - 0.1, zb)), _p(M, (0.022, w / 2 + 0.1, zb)), 0.02, W, seg=8)
    for s in (-1, 1):
        m.cyl(_p(M, (0.022, s * (w / 2 + 0.1), zb)), _p(M, (0.022, s * (w / 2 + 0.13), zb)), 0.028, 'Ceramic', seg=8)
        m.beam(_p(M, (0.01, s * (w / 2 - 0.02), top + 0.01)), _p(M, (0.01, 0.0, top + 0.22)), 0.008, 0.008, 'Rope', bevel=0)
    m.box((0.0, -0.02, top + 0.2), (0.03, 0.02, top + 0.25), 'Metal_Dark', M=M)


def framed(m, x, y, z, rot=0.0, w=1.6, h=1.0, mat='Painting_Waves', zc=1.75, fr=0.06):
    """Peinture encadrée (cadre en bois sombre, marie-louise en papier)."""
    M = chain(T(x, y, z), Rz(rot), T(WALL_OFF, 0, 0))
    z0, z1 = zc - h / 2, zc + h / 2
    m.box((0.0, -w / 2, z0), (0.01, w / 2, z1), 'Paper', M=M)
    picture(m, chain(M, T(0.01, 0, z0 + 0.06)), w - 0.12, h - 0.12, mat, d=0.004)
    for (a, b, c, d) in ((-w / 2 - fr, -w / 2, z0 - fr, z1 + fr), (w / 2, w / 2 + fr, z0 - fr, z1 + fr),
                         (-w / 2, w / 2, z0 - fr, z0), (-w / 2, w / 2, z1, z1 + fr)):
        m.box((0.0, a, c), (0.045, b, d), W, M=M, bevel=0.008)


def banner(m, x, y, z, rot=0.0, w=0.9, h=2.6, mat='Calligraphy', top=3.6):
    """Grande bannière de tissu sur hampe (salles de cérémonie, dojo, réfectoire)."""
    M = chain(T(x, y, z), Rz(rot))
    m.cyl(_p(M, (0.06, -w / 2 - 0.12, top)), _p(M, (0.06, w / 2 + 0.12, top)), 0.025, W, seg=8)
    for s in (-1, 1):
        m.sphere(_p(M, (0.06, s * (w / 2 + 0.14), top)), 0.04, 'Lacquer_Red', seg=8, rings=5)
        m.box((0.0, s * (w / 2 + 0.06) - 0.03, top - 0.04), (0.06, s * (w / 2 + 0.06) + 0.03, top + 0.04), 'Metal_Dark', M=M)
    m.box((0.05, -w / 2 - 0.02, top - h - 0.04), (0.058, w / 2 + 0.02, top - 0.02), 'Lacquer_Red', M=M, grain=2)
    picture(m, chain(M, T(0.058, 0, top - h + 0.08)), w - 0.12, h - 0.3, mat, d=0.004)
    m.cyl(_p(M, (0.06, -w / 2 - 0.04, top - h - 0.04)), _p(M, (0.06, w / 2 + 0.04, top - h - 0.04)), 0.018, W, seg=8)


def wall_clock(m, x, y, z, rot=0.0, zc=2.55):
    """Horloge murale d'école à balancier."""
    M = chain(T(x, y, z), Rz(rot), T(WALL_OFF, 0, 0))
    m.box((0.0, -0.22, zc - 0.75), (0.12, 0.22, zc + 0.25), W, M=M, bevel=0.015)
    m.box((0.12, -0.16, zc - 0.68), (0.125, 0.16, zc - 0.22), 'Paper', M=M)
    m.cyl(_p(M, (0.12, 0, zc)), _p(M, (0.135, 0, zc)), 0.19, 'Paper', seg=20)
    m.cyl(_p(M, (0.118, 0, zc)), _p(M, (0.13, 0, zc)), 0.215, W, seg=20)
    m.beam(_p(M, (0.137, 0, zc)), _p(M, (0.137, 0.06, zc + 0.1)), 0.012, 0.006, 'Metal_Dark', bevel=0, up=_d(M, (1, 0, 0)))
    m.beam(_p(M, (0.139, 0, zc)), _p(M, (0.139, -0.12, zc + 0.04)), 0.008, 0.005, 'Metal_Dark', bevel=0, up=_d(M, (1, 0, 0)))
    m.beam(_p(M, (0.127, 0, zc - 0.24)), _p(M, (0.127, 0, zc - 0.55)), 0.01, 0.004, 'Metal_Dark', bevel=0, up=_d(M, (1, 0, 0)))
    m.cyl(_p(M, (0.126, 0, zc - 0.58)), _p(M, (0.132, 0, zc - 0.58)), 0.05, 'Metal_Dark', seg=12)


def kamidana(m, x, y, z, rot=0.0, zc=2.4, w=1.4):
    """Autel shintō mural : étagère, petit sanctuaire, vases de sakaki, shimenawa et shide."""
    M = chain(T(x, y, z), Rz(rot), T(WALL_OFF, 0, 0))
    m.box((0.0, -w / 2, zc - 0.05), (0.42, w / 2, zc), WR, M=M, bevel=0.01)
    for s in (-1, 1):
        m.box((0.0, s * (w / 2 - 0.12) - 0.03, zc - 0.32), (0.3, s * (w / 2 - 0.12) + 0.03, zc - 0.05), WR, M=M)
    # sanctuaire miniature
    m.box((0.08, -0.25, zc), (0.34, 0.25, zc + 0.08), WR, M=M)
    m.box((0.1, -0.18, zc + 0.08), (0.3, 0.18, zc + 0.36), WR, M=M)
    m.box((0.3, -0.06, zc + 0.12), (0.305, 0.06, zc + 0.3), 'Metal_Dark', M=M)
    for xe in (-0.02, 0.42):
        m.beam(_p(M, (xe, 0, zc + 0.34)), _p(M, (0.2, 0, zc + 0.5)), 0.6, 0.03, 'Wood_Shingle', up=_d(M, (0, 0, 1)), ext=0.02)
    m.cyl(_p(M, (0.2, -0.3, zc + 0.51)), _p(M, (0.2, 0.3, zc + 0.51)), 0.025, W, seg=8)
    for s in (-1, 1):
        c = _p(M, (0.2, s * 0.45, zc))
        m.lathe([(0.04, 0), (0.05, 0.06), (0.025, 0.14)], c, 'Ceramic', seg=10)
        for k in range(3):
            a = k * 2.1 + s
            m.sphere(c + (0.05 * math.cos(a), 0.05 * math.sin(a), 0.24 + 0.04 * k), 0.07, 'Leaves', seg=8, rings=5, sz=0.7)
    # shimenawa + shide
    m.cyl(_p(M, (0.44, -w / 2, zc + 0.02)), _p(M, (0.44, w / 2, zc + 0.02)), 0.035, 'Rope', seg=8)
    for u in np.linspace(-w / 2 + 0.2, w / 2 - 0.2, 4):
        m.box((0.445, u - 0.03, zc - 0.2), (0.45, u + 0.03, zc), 'Paper', M=M)


def _d(M, v):
    return np.asarray(M)[:3, :3] @ np.asarray(v, float)


# ---------------------------------------------------------------- posés
def byobu(m, x, y, z, rot=0.0, panels=6, pw=0.55, ph=1.7, mat='Painting_Gold', ang=22.0):
    """Paravent peint en zigzag : la peinture se lit d'un bout à l'autre (face +X local)."""
    M = chain(T(x, y, z), Rz(rot))
    th = math.radians(ang)
    yy = -panels * pw * math.cos(th) / 2
    for i in range(panels):
        a = -ang if i % 2 == 0 else ang
        dy = math.cos(math.radians(a))
        Mi = chain(M, T(math.sin(th) * pw / 2, yy + dy * pw / 2, 0.0), Rz(a))
        m.box((-0.018, -pw / 2, 0.04), (0.0, pw / 2, ph), 'Lacquer_Red', M=Mi)
        _panel(m, Mi, i, panels, pw, ph, mat)
        yy += dy * pw


def _panel(m, Mi, i, n, pw, ph, mat):
    """Panneau i sur n d'une peinture continue : UV = tranche [i/n, (i+1)/n] de la texture."""
    w = pw - 0.06
    h = ph - 0.18
    Mp = chain(Mi, T(0.0, -pw / 2 + 0.03 - i * w, 0.11), S(1.0, n * w, h))
    m.box((0.0, i / n, 0.0), (0.004, (i + 1) / n, 1.0), mat, M=Mp, grain=1)
    for s in (-1, 1):
        m.box((0.0, s * pw / 2 - (0.03 if s > 0 else 0.0), 0.04), (0.012, s * pw / 2 + (0.03 if s < 0 else 0.0), ph), W, M=Mi)
    m.box((0.0, -pw / 2 + 0.03, ph - 0.07), (0.012, pw / 2 - 0.03, ph), W, M=Mi)
    m.box((0.0, -pw / 2 + 0.03, 0.04), (0.012, pw / 2 - 0.03, 0.11), W, M=Mi)


def tansu(m, x, y, z, rot=0.0, w=1.2, d=0.45, h=1.0, seed=0):
    """Commode à tiroirs (dos au mur, façade vers +X) : ferrures et poignées en métal noir."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((0.0, -w / 2, 0.0), (d, w / 2, h), W, M=M, bevel=0.01)
    rng = np.random.default_rng(abs(int(seed)) + 7)
    rows = max(2, int(h / 0.24))
    zz = 0.06
    for r in range(rows):
        hh = (h - 0.12) / rows
        cols = 1 if r % 2 == 0 or w < 0.8 else 2
        if rng.random() < 0.3 and w >= 0.9:
            cols = 3 if cols == 1 else 2
        for c in range(cols):
            u0 = -w / 2 + 0.04 + (w - 0.08) * c / cols
            u1 = -w / 2 + 0.04 + (w - 0.08) * (c + 1) / cols - 0.012
            m.box((d, u0, zz), (d + 0.012, u1, zz + hh - 0.012), WR, M=M, grain=1)
            uc = (u0 + u1) / 2
            m.box((d + 0.012, uc - 0.06, zz + hh / 2 - 0.03), (d + 0.016, uc + 0.06, zz + hh / 2 + 0.03), 'Metal_Dark', M=M)
            m.box((d + 0.016, uc - 0.05, zz + hh / 2 - 0.006), (d + 0.03, uc + 0.05, zz + hh / 2 + 0.006), 'Metal_Dark', M=M)
        zz += hh
    for sy in (-1, 1):
        for sz in (0.0, h - 0.08):
            m.box((d - 0.02, sy * w / 2 - (0.08 if sy > 0 else 0.0) + (0.0 if sy > 0 else -0.004),
                   sz), (d + 0.004, sy * w / 2 + (0.004 if sy > 0 else 0.0) + (0.08 if sy < 0 else 0.0), sz + 0.08),
                  'Metal_Dark', M=M)


def ikebana(m, x, y, z, s=1.0, flower='Lacquer_Red', seed=0):
    """Composition florale : vase en céramique, branches, fleurs et feuillage."""
    rng = np.random.default_rng(abs(int(x * 13 + y * 7)) + seed)
    m.lathe([(0.07 * s, 0), (0.12 * s, 0.1 * s), (0.08 * s, 0.26 * s), (0.05 * s, 0.32 * s), (0.07 * s, 0.36 * s)],
            (x, y, z), 'Ceramic', seg=14)
    zt = z + 0.34 * s
    for k in range(3):
        a = rng.uniform(0, 6.28)
        L = (0.7 - 0.18 * k) * s
        tip = (x + 0.35 * L * math.cos(a), y + 0.35 * L * math.sin(a), zt + L)
        m.cyl((x, y, zt - 0.05), tip, 0.012 * s, 'Bark', seg=5)
        for j in range(3):
            t = 0.5 + 0.25 * j
            c = (x + (tip[0] - x) * t, y + (tip[1] - y) * t, zt + (tip[2] - zt) * t)
            m.sphere(c, (0.05 + 0.015 * j) * s, flower if (k + j) % 2 else 'Cloth_White', seg=8, rings=5)
    m.sphere((x, y, zt + 0.05 * s), 0.13 * s, 'Leaves', seg=10, rings=6, sz=0.6)


def tea_set(m, x, y, z, rot=0.0):
    """Plateau à thé : théière en fonte, 4 tasses (à poser sur une table basse, z = dessus de la table)."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.2, -0.3, 0.0), (0.2, 0.3, 0.02), 'Lacquer_Red', M=M, bevel=0.005)
    c = _p(M, (0.0, -0.12, 0.02))
    m.lathe([(0.06, 0), (0.1, 0.05), (0.08, 0.11), (0.03, 0.13), (0.015, 0.16)], c, 'Metal_Dark', seg=12)
    m.cyl(c + _d(M, (0.07, 0, 0.06)), c + _d(M, (0.14, 0, 0.11)), 0.012, 'Metal_Dark', seg=6)
    for k in range(4):
        q = _p(M, ((k % 2 - 0.5) * 0.18, 0.1 + (k // 2) * 0.12, 0.02))
        m.lathe([(0.025, 0), (0.035, 0.05), (0.036, 0.06)], q, 'Ceramic', seg=10)


def hibachi(m, x, y, z):
    """Brasero en céramique : cendres, trépied, bouilloire en fonte."""
    m.lathe([(0.24, 0), (0.32, 0.08), (0.33, 0.36), (0.3, 0.4)], (x, y, z), 'Ceramic', seg=18)
    m.cyl((x, y, z + 0.34), (x, y, z + 0.4), 0.28, 'Earth', seg=18)
    for k in range(3):
        a = k * 2.094
        m.cyl((x + 0.16 * math.cos(a), y + 0.16 * math.sin(a), z + 0.38), (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), z + 0.5),
              0.012, 'Metal_Dark', seg=5)
    m.lathe([(0.08, 0), (0.14, 0.06), (0.12, 0.16), (0.05, 0.19), (0.03, 0.23)], (x, y, z + 0.48), 'Metal_Dark', seg=14)
    m.beam((x - 0.1, y, z + 0.66), (x + 0.1, y, z + 0.66), 0.012, 0.012, 'Metal_Dark', bevel=0)
    m.box((x - 0.11, y - 0.006, z + 0.63), (x + 0.11, y + 0.006, z + 0.67), 'Metal_Dark')


def zabuton(m, x, y, z, rot=0.0, mat='Cloth_Indigo'):
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.28, -0.3, 0.0), (0.28, 0.3, 0.09), mat, M=M, bevel=0.035)
    m.box((-0.03, -0.03, 0.09), (0.03, 0.03, 0.1), 'Rope', M=M)


def rug(m, x0, x1, y0, y1, z, mat='Cloth_Indigo', border='Lacquer_Red'):
    m.box((x0, y0, z), (x1, y1, z + 0.012), border)
    m.box((x0 + 0.12, y0 + 0.12, z + 0.012), (x1 - 0.12, y1 - 0.12, z + 0.016), mat)


def katana_kake(m, x, y, z, rot=0.0):
    """Présentoir à sabres (3 katana dans leur fourreau) — bureau du directeur, dojo."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.15, -0.4, 0.0), (0.15, 0.4, 0.05), 'Lacquer_Red', M=M, bevel=0.01)
    for s in (-1, 1):
        m.box((-0.05, s * 0.3 - 0.025, 0.05), (0.05, s * 0.3 + 0.025, 0.55), 'Lacquer_Red', M=M, bevel=0.005)
    for k, zz in enumerate((0.2, 0.33, 0.46)):
        a, b = _p(M, (0.0, -0.5, zz)), _p(M, (0.0, 0.5, zz + 0.03))
        m.cyl(a, b, 0.017, W if k != 1 else 'Lacquer_Red', seg=8)
        m.cyl(b, _p(M, (0.0, 0.75, zz + 0.04)), 0.016, 'Cloth_Indigo', seg=8)
        m.cyl(_p(M, (0.0, 0.49, zz + 0.03)), _p(M, (0.0, 0.51, zz + 0.03)), 0.04, 'Metal_Dark', seg=10)


def floor_vase(m, x, y, z, s=1.0, branch=True):
    """Grande jarre décorative (tsubo) avec branches sèches."""
    m.lathe([(0.12 * s, 0), (0.26 * s, 0.25 * s), (0.27 * s, 0.4 * s), (0.12 * s, 0.62 * s), (0.1 * s, 0.68 * s),
             (0.13 * s, 0.72 * s)], (x, y, z), 'Ceramic', seg=18)
    if branch:
        for k in range(4):
            a = 1.3 * k
            m.cyl((x, y, z + 0.6 * s), (x + 0.3 * s * math.cos(a), y + 0.3 * s * math.sin(a), z + (1.4 + 0.15 * k) * s),
                  0.012 * s, 'Bark', seg=5)


def umbrella_stand(m, x, y, z):
    m.lathe([(0.16, 0), (0.17, 0.5), (0.18, 0.55)], (x, y, z), 'Ceramic', seg=14)
    for k, mat in enumerate(('Lacquer_Red', 'Cloth_Indigo', 'Paper')):
        a = k * 2.1
        b = (x + 0.06 * math.cos(a), y + 0.06 * math.sin(a), z + 0.05)
        t = (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), z + 0.95)
        m.cyl(b, t, 0.045, mat, seg=8, r1=0.02)
        m.cyl(t, (t[0], t[1], t[2] + 0.12), 0.01, W, seg=5)


def scroll_table(m, x, y, z, rot=0.0):
    """Écritoire basse (bundai) avec pinceaux, encrier et feuilles."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.25, -0.45, 0.26), (0.25, 0.45, 0.3), W, M=M, bevel=0.008)
    for s in (-1, 1):
        m.box((-0.24, s * 0.4 - 0.03, 0.0), (0.24, s * 0.4 + 0.03, 0.26), W, M=M)
    m.box((-0.15, -0.3, 0.3), (0.15, 0.05, 0.304), 'Paper', M=M)
    m.box((-0.06, 0.15, 0.3), (0.06, 0.32, 0.33), 'Stone', M=M, bevel=0.005)
    for k in range(3):
        m.cyl(_p(M, (0.15 + 0.03 * k, -0.2, 0.31)), _p(M, (0.15 + 0.03 * k, 0.1, 0.31)), 0.008, 'Bamboo', seg=5)


# ---------------------------------------------------------------- composés
def tokonoma(m, x, y, z, rot=0.0, w=2.2, d=0.8, mat='Scroll_Ink', flower='Lacquer_Red'):
    """Alcôve : estrade en bois, rouleau suspendu, ikebana et brûle-parfum (dos au mur en x, vers +X)."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((0.0, -w / 2, 0.0), (d, w / 2, 0.16), W, M=M, bevel=0.01)
    m.box((d - 0.06, -w / 2, 0.0), (d, w / 2, 0.17), 'Lacquer_Red', M=M)
    p = _p(M, (0.0, 0.0, 0.0))
    kakejiku(m, p[0], p[1], z, rot, w=0.62, h=1.75, mat=mat, top=2.65)
    q = _p(M, (d * 0.5, -w * 0.25, 0.16))
    ikebana(m, q[0], q[1], q[2], s=0.9, flower=flower)
    r = _p(M, (d * 0.5, w * 0.28, 0.16))
    m.lathe([(0.06, 0), (0.08, 0.06), (0.07, 0.1)], r, 'Metal_Dark', seg=10)
    m.cyl(r + (0, 0, 0.1), r + (0, 0, 0.3), 0.004, 'Bamboo', seg=4)


def wall_row(m, wall, a0, a1, z, items, avoid=(), gap=0.6, side=1, rng=None, skip=0.0):
    """Pose des objets muraux le long d'un mur.

    wall = ('x', x_face) ou ('y', y_face) ; side = +1 si la pièce est du côté croissant ; [a0, a1] l'intervalle libre
    le long du mur ; items = liste de (largeur, fonction(m, x, y, z, rot)) ou de fonctions sans argument qui renvoient
    ce couple (tirage à chaque emplacement) ; avoid = [(centre, demi-largeur)] (portes, fenêtres, meubles).
    Avec rng : objet tiré au hasard, écarts irréguliers, emplacements parfois laissés vides (skip).
    """
    axis, c = wall
    rot = (0.0 if side > 0 else 180.0) if axis == 'x' else (90.0 if side > 0 else -90.0)
    u = a0 + gap * (1.0 if rng is None else float(rng.uniform(0.5, 2.5)))
    k = 0
    placed = 0
    nxt = None
    for _ in range(400):
        if nxt is None:
            it = items[k % len(items)] if rng is None else items[int(rng.integers(len(items)))]
            nxt = it() if callable(it) else it
        w, fn = nxt
        if u + w > a1 - gap:
            break
        if any(u - gap < ac + ah and u + w + gap > ac - ah for ac, ah in avoid):
            u += 0.3
            continue
        if rng is not None and rng.random() < skip:
            u += w + gap * float(rng.uniform(1.0, 3.0))
            continue
        uc = u + w / 2
        x, y = (c, uc) if axis == 'x' else (uc, c)
        fn(m, x, y, z, rot)
        placed += 1
        u += w + gap * (2.5 if rng is None else float(rng.uniform(1.2, 4.5)))
        k += 1
        nxt = None
    return placed


# ---------------------------------------------------------------- assets seuls
def _mk(name, fn, col=None):
    """Asset seul : façade tournée vers −X, comme les autres props (pivot au pied / au mur)."""
    m = Mesh(name)
    sub = Mesh('s')
    fn(sub)
    m.merge(sub, M=Rz(180))
    for c, s in (col or ()):
        m.collision_box(c, s, M=Rz(180))
    m.tags = ['free'] * len(m.V)
    return m


_A = [
    ('SM_Decor_Kakejiku_Ink', 'Rouleau suspendu, lavis de montagne (mural, sommet à 2,6 m)',
     lambda m: kakejiku(m, 0, 0, 0, mat='Scroll_Ink'), None),
    ('SM_Decor_Kakejiku_Calligraphy', 'Rouleau suspendu, calligraphie (mural)',
     lambda m: kakejiku(m, 0, 0, 0, mat='Calligraphy'), None),
    ('SM_Decor_Painting_Waves', 'Peinture encadrée 1,6 × 1 m, vagues (mural, centre à 1,75 m)',
     lambda m: framed(m, 0, 0, 0, mat='Painting_Waves'), None),
    ('SM_Decor_Painting_Gold', 'Peinture encadrée 1,6 × 1 m, fond or (mural)',
     lambda m: framed(m, 0, 0, 0, mat='Painting_Gold'), None),
    ('SM_Decor_Banner', 'Bannière calligraphiée 0,9 × 2,6 m sur hampe (murale, hampe à 3,6 m)',
     lambda m: banner(m, 0, 0, 0), None),
    ('SM_Decor_WallClock', 'Horloge murale à balancier', lambda m: wall_clock(m, 0, 0, 0), None),
    ('SM_Decor_Kamidana', 'Autel shintō mural (étagère à 2,4 m)', lambda m: kamidana(m, 0, 0, 0),
     [((0.27, 0, 2.55), (0.5, 1.4, 0.7))]),
    ('SM_Decor_Byobu', 'Paravent peint à 6 panneaux, fond or', lambda m: byobu(m, 0, 0, 0),
     [((0.12, 0, 0.85), (0.3, 3.1, 1.7))]),
    ('SM_Decor_Byobu_Waves', 'Paravent peint à 6 panneaux, vagues', lambda m: byobu(m, 0, 0, 0, mat='Painting_Waves'),
     [((0.12, 0, 0.85), (0.3, 3.1, 1.7))]),
    ('SM_Decor_Tansu', 'Commode à tiroirs 1,2 × 1 m (dos au mur)', lambda m: tansu(m, 0, 0, 0),
     [((0.23, 0, 0.5), (0.47, 1.2, 1.0))]),
    ('SM_Decor_TansuTall', 'Grande commode 0,9 × 1,6 m', lambda m: tansu(m, 0, 0, 0, w=0.9, h=1.6, seed=3),
     [((0.23, 0, 0.8), (0.47, 0.9, 1.6))]),
    ('SM_Decor_Ikebana', 'Composition florale (camélias rouges)', lambda m: ikebana(m, 0, 0, 0), None),
    ('SM_Decor_TeaSet', 'Plateau à thé : théière en fonte et tasses', lambda m: tea_set(m, 0, 0, 0), None),
    ('SM_Decor_Hibachi', 'Brasero en céramique avec bouilloire', lambda m: hibachi(m, 0, 0, 0),
     [((0, 0, 0.3), (0.66, 0.66, 0.6))]),
    ('SM_Decor_Zabuton', 'Coussin de sol', lambda m: zabuton(m, 0, 0, 0), None),
    ('SM_Decor_KatanaStand', 'Présentoir à 3 sabres', lambda m: katana_kake(m, 0, 0, 0), [((0, 0.1, 0.3), (0.3, 1.3, 0.6))]),
    ('SM_Decor_FloorVase', 'Grande jarre décorative avec branches sèches', lambda m: floor_vase(m, 0, 0, 0),
     [((0, 0, 0.36), (0.54, 0.54, 0.72))]),
    ('SM_Decor_UmbrellaStand', 'Porte-parapluies et 3 wagasa roulés', lambda m: umbrella_stand(m, 0, 0, 0), [((0, 0, 0.55), (0.4, 0.4, 1.1))]),
    ('SM_Decor_WritingDesk', 'Écritoire basse avec pinceaux et encrier', lambda m: scroll_table(m, 0, 0, 0), [((0, 0, 0.17), (0.5, 0.9, 0.34))]),
    ('SM_Decor_Tokonoma', 'Alcôve : estrade, rouleau, ikebana, brûle-parfum (dos au mur)',
     lambda m: tokonoma(m, 0, 0, 0), [((0.4, 0, 0.08), (0.8, 2.2, 0.16))]),
    ('SM_Decor_PlantPine_Small', 'Bonsaï / petit pin en pot (intérieur)', lambda m: potted_plant(m, 0, 0, 0, 'pine', s=0.6), None),
]
for _n, _desc, _fn, _col in _A:
    asset(_n, 'decor', _desc)(lambda _n=_n, _fn=_fn, _col=_col: _mk(_n, _fn, _col))
