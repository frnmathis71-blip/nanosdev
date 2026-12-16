"""Mobilier de l'école (posé sur un sol à la hauteur z)."""
import math
import numpy as np
from kit.core import Mesh, T, Rz, chain
from kit import archi as A
from kit.registry import asset
from . import props as P

W = 'Wood_Dark'
R = 'Wood_Raw'


def desk(m, x, y, z, rot=0.0, w=1.2, d=0.6, h=0.74, book=False):
    M = chain(T(x, y, z), Rz(rot))
    m.box((-d / 2, -w / 2, h - 0.04), (d / 2, w / 2, h), R, M=M, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box((sx * (d / 2 - 0.05) - 0.025, sy * (w / 2 - 0.05) - 0.025, 0), (sx * (d / 2 - 0.05) + 0.025, sy * (w / 2 - 0.05) + 0.025, h - 0.04), W, M=M, grain=2)
    m.box((-d / 2 + 0.06, -w / 2 + 0.05, h - 0.2), (d / 2 - 0.15, w / 2 - 0.05, h - 0.17), R, M=M)
    m.box((d / 2 - 0.08, -w / 2 + 0.05, h - 0.2), (d / 2 - 0.05, w / 2 - 0.05, h - 0.04), W, M=M)
    if book:
        m.box((-0.12, -0.15, h), (0.12, 0.05, h + 0.03), 'Cloth_Indigo', M=M, bevel=0.003)
        m.box((-0.1, 0.1, h), (0.12, 0.3, h + 0.008), 'Paper', M=M)


def chair(m, x, y, z, rot=0.0):
    """Chaise : assis face à +X local (dossier côté −X)."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.21, -0.21, 0.42), (0.21, 0.21, 0.46), R, M=M, bevel=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box((sx * 0.17 - 0.02, sy * 0.17 - 0.02, 0), (sx * 0.17 + 0.02, sy * 0.17 + 0.02, 0.42), W, M=M, grain=2)
    for sy in (-1, 1):
        m.box((-0.21, sy * 0.17 - 0.02, 0.46), (-0.17, sy * 0.17 + 0.02, 0.9), W, M=M, grain=2)
    m.box((-0.215, -0.19, 0.7), (-0.17, 0.19, 0.88), R, M=M)


def shelf(m, x, y, z, rot=0.0, w=1.8, d=0.4, h=2.2, fill=True, seed=0, kind='books'):
    M = chain(T(x, y, z), Rz(rot))
    m.box((-d / 2, -w / 2, 0), (d / 2, -w / 2 + 0.04, h), W, M=M, grain=2)
    m.box((-d / 2, w / 2 - 0.04, 0), (d / 2, w / 2, h), W, M=M, grain=2)
    m.box((d / 2 - 0.02, -w / 2 + 0.04, 0), (d / 2, w / 2 - 0.04, h), W, M=M)
    n = 5
    rng = np.random.default_rng(abs(int(seed)) + int(abs(x) * 10 + abs(y)))
    for i in range(n + 1):
        zz = 0.08 + (h - 0.12) * i / n
        m.box((-d / 2, -w / 2 + 0.04, zz - 0.03), (d / 2 - 0.02, w / 2 - 0.04, zz), W, M=M)
        if fill and i < n:
            u = -w / 2 + 0.06
            while u < w / 2 - 0.12:
                if kind == 'books':
                    bw = 0.03 + rng.random() * 0.05
                    bh = 0.22 + rng.random() * 0.12
                    mat = ['Cloth_Indigo', 'Lacquer_Red', 'Wood_Raw', 'Canvas', 'Paper'][int(rng.integers(0, 5))]
                    if rng.random() < 0.12:
                        u += 0.12
                        continue
                    m.box((-d / 2 + 0.05, u, zz), (d / 2 - 0.06, u + bw - 0.004, zz + bh), mat, M=M)
                    u += bw
                elif kind == 'scrolls':
                    m.cyl(apply_pt(M, (-d / 2 + 0.03, u + 0.04, zz + 0.045)), apply_pt(M, (d / 2 - 0.05, u + 0.04, zz + 0.045)), 0.04, 'Paper', seg=8)
                    u += 0.1
                elif kind == 'jars':
                    hh = 0.12 + rng.random() * 0.14
                    m.lathe([(0.05, 0.0), (0.07, hh * 0.6), (0.035, hh)], apply_pt(M, (0.0, u + 0.08, zz)), 'Ceramic', seg=10)
                    u += 0.2
                elif kind == 'dolls':
                    c = apply_pt(M, (0.0, u + 0.09, zz))
                    m.cyl(c, c + (0, 0, 0.14), 0.055, ['Canvas', 'Cloth_Indigo', 'Lacquer_Red'][int(rng.integers(0, 3))], seg=8)
                    m.sphere(c + (0, 0, 0.2), 0.06, 'Canvas', seg=8, rings=6)
                    u += 0.22


def apply_pt(M, p):
    return M[:3, :3] @ np.asarray(p, float) + M[:3, 3]


def blackboard(m, x, y, z, rot=0.0, w=6.0, h=1.6):
    """Tableau noir mural (dos contre le mur au point x,y ; face vers +x local)."""
    M = chain(T(x, y, z), Rz(rot))
    m.box((0.0, -w / 2 - 0.08, 0.9), (0.06, w / 2 + 0.08, 0.9 + h + 0.16), W, M=M)
    m.box((0.06, -w / 2, 0.98), (0.075, w / 2, 0.98 + h), 'Blackboard', M=M)
    m.box((0.06, -w / 2, 0.92), (0.16, w / 2, 0.96), W, M=M)
    # traits de craie (cercles de barrière stylisés : segments)
    for k, (cy, cz, r) in enumerate(((-1.5, 1.8, 0.45), (0.6, 1.7, 0.6), (2.0, 1.9, 0.3))):
        for i in range(16):
            a0 = 2 * math.pi * i / 16
            a1 = 2 * math.pi * (i + 1) / 16
            p0 = (0.078, cy + r * math.cos(a0), cz + r * math.sin(a0))
            p1 = (0.078, cy + r * math.cos(a1), cz + r * math.sin(a1))
            m.beam(apply_pt(M, p0), apply_pt(M, p1), 0.006, 0.012, 'Chalk', up=(1, 0, 0), bevel=0)


def bed(m, x, y, z, rot=0.0):
    M = chain(T(x, y, z), Rz(rot))
    m.box((-1.0, -0.48, 0.3), (1.0, 0.48, 0.38), R, M=M, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box((sx * 0.95 - 0.03, sy * 0.43 - 0.03, 0), (sx * 0.95 + 0.03, sy * 0.43 + 0.03, 0.3 if sx > 0 else 0.75), W, M=M, grain=2)
    m.box((-0.98, -0.45, 0.6), (-0.94, 0.45, 0.75), W, M=M)
    m.box((-0.95, -0.44, 0.38), (0.97, 0.44, 0.52), 'Canvas', M=M, bevel=0.04)
    m.box((-0.88, -0.25, 0.52), (-0.6, 0.25, 0.62), 'Paper', M=M, bevel=0.04)
    m.box((-0.45, -0.46, 0.52), (0.97, 0.46, 0.56), 'Cloth_Indigo', M=M, bevel=0.015)


def futon(m, x, y, z, rot=0.0):
    M = chain(T(x, y, z), Rz(rot))
    m.box((-1.0, -0.5, 0), (1.0, 0.5, 0.1), 'Canvas', M=M, bevel=0.03)
    m.box((-0.95, -0.25, 0.1), (-0.7, 0.25, 0.2), 'Paper', M=M, bevel=0.03)
    m.box((-0.5, -0.52, 0.1), (1.0, 0.52, 0.14), 'Cloth_Indigo', M=M, bevel=0.015)


def screen(m, x, y, z, rot=0.0, panels=3):
    M = chain(T(x, y, z), Rz(rot))
    for i in range(panels):
        a = math.radians(20 if i % 2 else -20)
        Mi = chain(M, T(0, (i - (panels - 1) / 2) * 0.58, 0), Rz(math.degrees(a)))
        m.box((-0.02, -0.28, 0.02), (0.02, 0.28, 1.7), W, M=Mi)
        A._lattice(m, chain(Mi, Rz(90)), -0.25, 0.25, 0.08, 1.65, 0.0, W, cell=0.25, depth=0.03)


def long_table(m, x, y, z, L=8.0, wd=1.2, rot=0.0, chairs=True):
    M = chain(T(x, y, z), Rz(rot))
    m.box((-wd / 2, -L / 2, 0.72), (wd / 2, L / 2, 0.78), W, M=M, bevel=0.012)
    n = max(2, int(L / 2.0))
    for i in range(n + 1):
        yy = -L / 2 + 0.2 + (L - 0.4) * i / n
        m.box((-wd / 2 + 0.08, yy - 0.05, 0), (wd / 2 - 0.08, yy + 0.05, 0.72), W, M=M)
    if chairs:
        k = int(L / 0.9)
        for i in range(k):
            yy = -L / 2 + 0.45 + (L - 0.9) * i / max(k - 1, 1)
            for s in (-1, 1):
                p = apply_pt(M, (s * (wd / 2 + 0.35), yy, 0))
                chair(m, p[0], p[1], z, rot=rot + (180 if s > 0 else 0))


def low_table(m, x, y, z, rot=0.0, L=1.4, wd=0.8, cushions=True):
    M = chain(T(x, y, z), Rz(rot))
    m.box((-wd / 2, -L / 2, 0.3), (wd / 2, L / 2, 0.36), W, M=M, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box((sx * (wd / 2 - 0.08) - 0.03, sy * (L / 2 - 0.08) - 0.03, 0), (sx * (wd / 2 - 0.08) + 0.03, sy * (L / 2 - 0.08) + 0.03, 0.3), W, M=M)
    if cushions:
        for (cx, cy) in ((-wd / 2 - 0.45, -0.3), (-wd / 2 - 0.45, 0.3), (wd / 2 + 0.45, -0.3), (wd / 2 + 0.45, 0.3)):
            m.box((cx - 0.27, cy - 0.27, 0), (cx + 0.27, cy + 0.27, 0.08), 'Cloth_Indigo', M=M, bevel=0.03)
    m.lathe([(0.06, 0), (0.08, 0.05), (0.03, 0.12)], apply_pt(M, (0, 0.2, 0.36)), 'Ceramic', seg=10)


def andon(m, x, y, z):
    m.box((x - 0.18, y - 0.18, z), (x + 0.18, y + 0.18, z + 0.05), W)
    m.boxc((x, y, z + 0.42), (0.3, 0.3, 0.7), 'Paper')
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box((x + sx * 0.16 - 0.02, y + sy * 0.16 - 0.02, z + 0.05), (x + sx * 0.16 + 0.02, y + sy * 0.16 + 0.02, z + 0.82), W)
    m.box((x - 0.18, y - 0.18, z + 0.78), (x + 0.18, y + 0.18, z + 0.82), W)


def lab_table(m, x, y, z, rot=0.0, L=4.0, seed=0):
    M = chain(T(x, y, z), Rz(rot))
    m.box((-0.6, -L / 2, 0), (0.6, L / 2, 0.85), W, M=M, bevel=0.01)
    m.box((-0.65, -L / 2 - 0.05, 0.85), (0.65, L / 2 + 0.05, 0.92), 'Stone_Clean', M=M, bevel=0.01)
    rng = np.random.default_rng(seed)
    for i in range(8):
        p = apply_pt(M, ((rng.random() - 0.5) * 0.9, (rng.random() - 0.5) * (L - 0.4), 0.92))
        hh = 0.1 + rng.random() * 0.2
        m.lathe([(0.04 + rng.random() * 0.05, 0), (0.06, hh * 0.5), (0.02, hh)], p, 'Ceramic' if i % 3 else 'Paper', seg=10)
    m.box((-0.3, -0.4, 0.92), (0.3, 0.2, 0.93), 'Paper', M=M)


def tatami_floor(m, x0, x1, y0, y1, z):
    """Tatamis (180 × 90) avec bordures indigo."""
    nx = max(1, int((x1 - x0) / 1.8))
    ny = max(1, int((y1 - y0) / 0.9))
    sx = (x1 - x0) / nx
    sy = (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + i * sx, x0 + (i + 1) * sx
            c, d = y0 + j * sy, y0 + (j + 1) * sy
            m.box((a + 0.03, c + 0.015, z), (b - 0.03, d - 0.015, z + 0.05), 'Tatami')
            m.box((a, c, z), (a + 0.03, d, z + 0.052), 'Cloth_Indigo')
            m.box((b - 0.03, c, z), (b, d, z + 0.052), 'Cloth_Indigo')
            m.box((a + 0.03, c, z), (b - 0.03, c + 0.015, z + 0.051), 'Cloth_Indigo')
            m.box((a + 0.03, d - 0.015, z), (b - 0.03, d, z + 0.051), 'Cloth_Indigo')


def weapon_rack(m, x, y, z=0.0, rot=0.0, L=2.4):
    M = chain(T(x, y, z), Rz(rot))
    for s in (-1, 1):
        m.box((-0.25, s * L / 2 - 0.06, 0), (0.25, s * L / 2 + 0.06, 0.1), W, M=M)
        m.box((-0.05, s * L / 2 - 0.05, 0.1), (0.05, s * L / 2 + 0.05, 1.7), W, M=M, grain=2)
    for zz in (0.55, 1.45):
        m.box((-0.06, -L / 2, zz), (0.06, L / 2, zz + 0.06), W, M=M)
    m.box((-0.25, -L / 2, 0.1), (0.25, L / 2, 0.14), R, M=M)
    n = int(L / 0.25)
    for i in range(1, n):
        yy = -L / 2 + L * i / n
        kind = i % 3
        if kind == 0:   # bō
            m.cyl(apply_pt(M, (0.12, yy, 0.14)), apply_pt(M, (0.0, yy, 1.85)), 0.016, R, seg=6)
        elif kind == 1:  # bokken
            m.box((0.08, yy - 0.015, 0.14), (0.12, yy + 0.015, 1.15), W, M=M, grain=2)
        else:            # naginata d'entraînement
            m.cyl(apply_pt(M, (0.12, yy, 0.14)), apply_pt(M, (0.0, yy, 1.6)), 0.016, R, seg=6)
            m.box((-0.02, yy - 0.025, 1.6), (0.02, yy + 0.025, 2.0), 'Wood_Raw', M=M, grain=2)


def makiwara(m, x, y, z=0.0):
    m.box((x - 0.35, y - 0.35, z), (x + 0.35, y + 0.35, z + 0.12), 'Stone', bevel=0.03)
    m.box((x - 0.09, y - 0.09, z + 0.12), (x + 0.09, y + 0.09, z + 1.7), R, bevel=0.015, grain=2)
    m.cyl((x, y, z + 1.0), (x, y, z + 1.45), 0.14, 'Rope', seg=10)
    m.cyl((x, y, z + 0.45), (x, y, z + 0.6), 0.13, 'Rope', seg=10)


def notice_board(m, x, y, z=0.0, rot=0.0):
    M = chain(T(x, y, z), Rz(rot))
    for s in (-1, 1):
        m.box((-0.06, s * 0.9 - 0.06, 0), (0.06, s * 0.9 + 0.06, 2.3), W, M=M, grain=2)
    m.box((-0.03, -0.85, 0.9), (0.03, 0.85, 1.9), R, M=M)
    for i, (a, b) in enumerate(((-0.7, -0.2), (-0.05, 0.5), (0.55, 0.8))):
        m.box((0.03, a, 1.2 - 0.1 * i), (0.035, b, 1.75 - 0.05 * i), 'Paper', M=M)
    from kit.core import Mesh as _M
    sub = _M('r')
    A.gable_roof(sub, 0, 0, 2.3, 2.0, 0.24, pitch_deg=30, over=0.25, over_end=0.15, mat='Wood_Shingle', axis='y',
                 tiles=False, gable=False, rafters=0)
    m.merge(sub, M=M)


# ---------------------------------------------------------------- exports
def _mk(name, fn, col=None):
    m = Mesh(name)
    fn(m)
    if col:
        m.collision_box(*col)
    return m


asset('SM_Prop_SchoolDesk', 'props', 'Bureau d\'élève en bois')(lambda: _mk('SM_Prop_SchoolDesk', lambda m: desk(m, 0, 0, 0, book=True), ((0, 0, 0.37), (0.6, 1.2, 0.74))))
asset('SM_Prop_SchoolChair', 'props', 'Chaise en bois')(lambda: _mk('SM_Prop_SchoolChair', lambda m: chair(m, 0, 0, 0)))
asset('SM_Prop_Bookshelf', 'props', 'Bibliothèque garnie 1,8 × 2,2 m')(lambda: _mk('SM_Prop_Bookshelf', lambda m: shelf(m, 0, 0, 0), ((0, 0, 1.1), (0.4, 1.8, 2.2))))
asset('SM_Prop_Bed', 'props', 'Lit d\'infirmerie')(lambda: _mk('SM_Prop_Bed', lambda m: bed(m, 0, 0, 0), ((0, 0, 0.3), (2.0, 0.96, 0.6))))
asset('SM_Prop_Futon', 'props', 'Futon (dortoirs)')(lambda: _mk('SM_Prop_Futon', lambda m: futon(m, 0, 0, 0)))
asset('SM_Prop_LowTable', 'props', 'Table basse + 4 zabuton')(lambda: _mk('SM_Prop_LowTable', lambda m: low_table(m, 0, 0, 0)))
asset('SM_Prop_Andon', 'props', 'Lanterne de sol andon')(lambda: _mk('SM_Prop_Andon', lambda m: andon(m, 0, 0, 0)))
asset('SM_Prop_WeaponRack', 'props', 'Râtelier : bō, bokken, naginata d\'entraînement')(lambda: _mk('SM_Prop_WeaponRack', lambda m: weapon_rack(m, 0, 0), ((0, 0, 0.9), (0.5, 2.5, 1.8))))
asset('SM_Prop_Makiwara', 'props', 'Poteau de frappe cerclé de corde')(lambda: _mk('SM_Prop_Makiwara', lambda m: makiwara(m, 0, 0), ((0, 0, 0.85), (0.3, 0.3, 1.7))))
asset('SM_Prop_NoticeBoard', 'props', 'Panneau d\'affichage à auvent')(lambda: _mk('SM_Prop_NoticeBoard', lambda m: notice_board(m, 0, 0), ((0, 0, 1.2), (0.3, 2.0, 2.4))))
asset('SM_Prop_FoldingScreen', 'props', 'Paravent à 3 panneaux')(lambda: _mk('SM_Prop_FoldingScreen', lambda m: screen(m, 0, 0, 0)))
asset('SM_Prop_LabTable', 'props', 'Table de laboratoire avec bocaux')(lambda: _mk('SM_Prop_LabTable', lambda m: lab_table(m, 0, 0, 0), ((0, 0, 0.46), (1.3, 4.1, 0.92))))
