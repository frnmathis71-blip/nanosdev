"""Petits objets réutilisés partout (aussi exportés seuls)."""
import math
import numpy as np
from kit.core import Mesh, T, Rz, chain
from kit import archi as A
from kit.registry import asset

W = 'Wood_Dark'


def barrel(m, x, y, z=0.0, r=0.32, h=0.8):
    prof = [(r * 0.86, 0.0), (r, h * 0.3), (r * 1.04, h * 0.5), (r, h * 0.7), (r * 0.86, h)]
    m.lathe(prof, (x, y, z), 'Wood_Raw', seg=18)
    for zz in (0.12, h - 0.12):
        rr = np.interp(zz, [p[1] for p in prof], [p[0] for p in prof]) + 0.012
        m.cyl((x, y, z + zz - 0.03), (x, y, z + zz + 0.03), rr, 'Metal_Dark', seg=18)


def crate(m, x, y, z=0.0, s=(0.6, 0.45, 0.4), rot=0.0):
    M = chain(T(x, y, z), Rz(rot))
    sx, sy, sz = s
    m.box((-sx / 2, -sy / 2, 0), (sx / 2, sy / 2, sz), 'Wood_Raw', M=M, bevel=0.01)
    for zz in (0.04, sz - 0.08):
        m.box((-sx / 2 - 0.012, -sy / 2 - 0.012, zz), (sx / 2 + 0.012, sy / 2 + 0.012, zz + 0.05), W, M=M)


def jar(m, x, y, z=0.0, h=0.7, r=0.28):
    prof = [(r * 0.55, 0.0), (r * 0.9, h * 0.25), (r, h * 0.5), (r * 0.8, h * 0.8), (r * 0.45, h * 0.92), (r * 0.5, h)]
    m.lathe(prof, (x, y, z), 'Ceramic', seg=18)


def stool(m, x, y, z=0.0, h=0.62, r=0.19):
    m.cyl((x, y, z + h - 0.06), (x, y, z + h), r, 'Wood_Raw', seg=14)
    for i in range(3):
        a = 2 * math.pi * i / 3
        m.cyl((x + 0.6 * r * math.cos(a), y + 0.6 * r * math.sin(a), z), (x + 0.45 * r * math.cos(a), y + 0.45 * r * math.sin(a), z + h - 0.06), 0.025, W, seg=6)


def basket(m, x, y, z=0.0, r=0.25, h=0.22, fruit=True):
    m.lathe([(r * 0.75, 0.0), (r, h)], (x, y, z), 'Rope', seg=14)
    if fruit:
        rng = np.random.default_rng(abs(int(x * 100 + y * 7)))
        for i in range(5):
            a = rng.random() * 6.28
            rr = rng.random() * r * 0.5
            m.sphere((x + rr * math.cos(a), y + rr * math.sin(a), z + h + 0.02), 0.07, 'Lacquer_Red' if i % 2 else 'Roof_Terracotta', seg=8, rings=6)


def bucket(m, x, y, z=0.0):
    m.lathe([(0.22, 0.0), (0.27, 0.32)], (x, y, z), 'Wood_Raw', seg=16)
    m.cyl((x, y, z + 0.06), (x, y, z + 0.1), 0.235, 'Metal_Dark', seg=16)
    m.cyl((x, y, z + 0.24), (x, y, z + 0.28), 0.262, 'Metal_Dark', seg=16)


def bench(m, x, y, z=0.0, L=1.8, rot=0.0):
    M = chain(T(x, y, z), Rz(rot))
    m.box((-L / 2, -0.18, 0.42), (L / 2, 0.18, 0.47), 'Wood_Raw', M=M, bevel=0.01)
    for s in (-1, 1):
        m.box((s * (L / 2 - 0.15) - 0.05, -0.16, 0), (s * (L / 2 - 0.15) + 0.05, 0.16, 0.42), W, M=M, grain=2)


def rope_fence(m, a, b, h=0.85):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    L = float(np.hypot(*(b - a)))
    n = max(1, int(math.ceil(L / 2.0)))
    pts = [a + (b - a) * i / n for i in range(n + 1)]
    for p in pts:
        m.cyl((p[0], p[1], 0), (p[0], p[1], h + 0.08), 0.07, 'Wood_Raw', seg=8)
    for p, q in zip(pts, pts[1:]):
        # corde légèrement pendante (3 segments)
        mids = [p + (q - p) * t for t in (0, 0.33, 0.66, 1.0)]
        zs = [h, h - 0.08, h - 0.08, h]
        for k in range(3):
            m.cyl((mids[k][0], mids[k][1], zs[k]), (mids[k + 1][0], mids[k + 1][1], zs[k + 1]), 0.02, 'Rope', seg=6)


# ---------------------------------------------------------------- exports seuls
@asset('SM_Prop_Barrel', 'props', 'Tonneau en bois cerclé')
def _barrel():
    m = Mesh('SM_Prop_Barrel'); barrel(m, 0, 0); m.collision_box((0, 0, 0.4), (0.66, 0.66, 0.8)); return m


@asset('SM_Prop_Crate', 'props', 'Caisse en bois')
def _crate():
    m = Mesh('SM_Prop_Crate'); crate(m, 0, 0); m.collision_box((0, 0, 0.2), (0.62, 0.47, 0.4)); return m


@asset('SM_Prop_Jar', 'props', 'Jarre en céramique')
def _jar():
    m = Mesh('SM_Prop_Jar'); jar(m, 0, 0); m.collision_box((0, 0, 0.35), (0.56, 0.56, 0.7)); return m


@asset('SM_Prop_Stool', 'props', 'Tabouret rond (stand de ramen)')
def _stool():
    m = Mesh('SM_Prop_Stool'); stool(m, 0, 0); return m


@asset('SM_Prop_Basket', 'props', 'Panier de fruits')
def _basket():
    m = Mesh('SM_Prop_Basket'); basket(m, 0, 0); return m


@asset('SM_Prop_Bucket', 'props', 'Baquet en bois')
def _bucket():
    m = Mesh('SM_Prop_Bucket'); bucket(m, 0, 0); return m


@asset('SM_Prop_Bench', 'props', 'Banc en bois 1,8 m')
def _bench():
    m = Mesh('SM_Prop_Bench'); bench(m, 0, 0); m.collision_box((0, 0, 0.235), (1.8, 0.36, 0.47)); return m


@asset('SM_Prop_StoneLantern', 'props', 'Lanterne de pierre (tōrō) 1,9 m')
def _toro():
    m = Mesh('SM_Prop_StoneLantern'); A.toro(m, 0, 0); m.collision_box((0, 0, 0.95), (0.7, 0.7, 1.9)); return m


@asset('SM_Prop_PaperLantern', 'props', 'Lanterne en papier suspendue (pivot = point d\'accroche)')
def _pl():
    m = Mesh('SM_Prop_PaperLantern'); A.paper_lantern(m, 0, 0, 0.0); m.tags = ['free'] * len(m.V); return m


@asset('SM_Fence_Plank_4m', 'kit', 'Clôture en planches verticales, 4 m')
def _fence():
    m = Mesh('SM_Fence_Plank_4m'); A.fence(m, [(0, -2), (0, 2)]); m.collision_box((0, 0, 0.65), (0.3, 4.0, 1.3)); return m


@asset('SM_Fence_Rope_4m', 'kit', 'Barrière poteaux et corde, 4 m')
def _rope():
    m = Mesh('SM_Fence_Rope_4m'); rope_fence(m, (0, -2), (0, 2)); m.collision_box((0, 0, 0.45), (0.15, 4.0, 0.9)); return m
