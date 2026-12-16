"""Arbres et sous-bois de la forêt (map/forest/FOREST_AND_TREES_SPEC.md) : 6 espèces, 2 à 3 variantes chacune.

Construction : tronc et branches en cylindres effilés (écorce PBR), couronne en touffes = noyau de feuillage opaque
+ cartes de feuillage à masque alpha (matériau M_JJK_Foliage : masqué, deux faces, vent léger).
Collision : capsule simple sur le tronc (et sur les grosses branches horizontales des chênes, praticables) ; aucune sur
le feuillage, les fougères et les petits bambous. Pivot au pied, Z = 0 au sol (les racines s'enfoncent de 30 cm).
Placement conseillé : rotation 0–360°, échelle 0,85–1,25 (spec §3), filtres de pente §4.
"""
import math
import numpy as np
from kit.core import Mesh, T, Rz, Ry, Rx, S, chain
from kit.registry import asset


# ---------------------------------------------------------------- briques
def tube(m, pts, radii, mat, seg=10):
    pts = [np.asarray(p, float) for p in pts]
    for i in range(len(pts) - 1):
        m.cyl(pts[i], pts[i + 1], radii[i], mat, seg=seg, r1=radii[i + 1])


def path(p0, d, L, n, rng, wobble=0.08, gravity=0.0, up=0.0):
    """Polyligne de n segments partant de p0 dans la direction d (courbure aléatoire, chute ou redressement)."""
    p = np.asarray(p0, float)
    d = np.asarray(d, float) / np.linalg.norm(d)
    out = [p.copy()]
    for i in range(n):
        d = d + rng.normal(0, wobble, 3) + np.array([0, 0, up - gravity]) / n
        d /= np.linalg.norm(d)
        p = p + d * L / n
        out.append(p.copy())
    return out


def capsule(m, p0, p1, r, k=8):
    """Enveloppe de collision : deux octogones (tronc, grosse branche)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ax = p1 - p0
    ax /= np.linalg.norm(ax)
    a = np.cross(ax, [0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.cross(ax, [1.0, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(ax, a)
    pts = []
    for c in (p0, p1):
        for i in range(k):
            t = 2 * math.pi * i / k
            pts.append(c + r * (math.cos(t) * a + math.sin(t) * b))
    m.collision_hull(pts)


def card(m, c, yaw, pitch, w, h, mat, hang=False):
    """Carte de feuillage (texture entière sur les deux faces), base au point c, penchée de `pitch` vers `yaw`."""
    M = chain(T(*c), Rz(yaw), Ry(pitch))
    if hang:
        M = chain(M, Rx(180))
    m.box((-0.002, 0.0, 0.0), (0.002, 1.0, 1.0), mat, M=chain(M, T(0, -w / 2, 0), S(1.0, w, h)), grain=1)


def clump(m, c, r, core, cmat, rng, n=10, size=(1.2, 1.8), flat=0.7, pitch=(20, 75), hang=False):
    """Touffe : noyau opaque irrégulier + n cartes de feuillage en éventail vers l'extérieur."""
    c = np.asarray(c, float)
    n = int(n * 1.7)
    size = (size[0] * 1.2, size[1] * 1.25)
    m.sphere(c, r * (0.3 if hang else 0.6), core, seg=10, rings=6, sz=flat)
    v = m.V[-1]
    d = v - c
    v += d * rng.uniform(-0.18, 0.18, (len(v), 1))
    for i in range(n):
        yaw = rng.uniform(0, 360)
        p = rng.uniform(*pitch)
        a = math.radians(yaw)
        rr = r * rng.uniform(0.0, 0.45)
        off = np.array([math.cos(a), math.sin(a), 0.0]) * rr + np.array([0, 0, rng.uniform(-0.25, 0.3) * r * flat])
        s = rng.uniform(*size)
        if hang and i % 4 == 3:
            card(m, c + off * 0.5, yaw, rng.uniform(50, 85), s * 0.6, s * 0.6, cmat)
        elif hang:
            card(m, c + off + np.array([0, 0, r * flat * 0.3]), yaw, rng.uniform(-12, 12), s * 0.35, s, cmat, hang=True)
        else:
            card(m, c + off, yaw, p, s, s, cmat)


def roots(m, r0, mat, rng, n=5, reach=1.6):
    m.lathe([(r0 * 1.7, -0.3), (r0 * 1.55, 0.0), (r0 * 1.25, 0.35), (r0 * 1.06, 0.9), (r0, 1.5)], (0, 0, 0), mat, seg=14)
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / n
        p0 = (r0 * 0.6 * math.cos(a), r0 * 0.6 * math.sin(a), 0.9)
        p1 = ((r0 + reach * rng.uniform(0.7, 1.2)) * math.cos(a), (r0 + reach * rng.uniform(0.7, 1.2)) * math.sin(a), -0.3)
        m.cyl(p0, p1, r0 * 0.35, mat, seg=8, r1=r0 * 0.1)


def trunk_pts(H, n, rng, lean=0.0, lean_dir=0.0, wobble=0.015, bend_up=0.0):
    pts = []
    for i in range(n + 1):
        t = i / n
        k = math.sin(math.radians(lean)) * H * (t - bend_up * t * t * 0.5)
        pts.append(np.array([k * math.cos(lean_dir), k * math.sin(lean_dir), t * H * math.cos(math.radians(lean) * (1 - bend_up * t))])
                   + rng.normal(0, wobble * H, 3) * (t > 0) * np.array([1, 1, 0.2]))
    pts[0] = np.array([0.0, 0.0, 0.0])
    return pts


def _at(pts, t):
    f = t * (len(pts) - 1)
    i = min(int(f), len(pts) - 2)
    return pts[i] + (pts[i + 1] - pts[i]) * (f - i)


# ---------------------------------------------------------------- espèces
def cedar(m, v, rng):
    """Cèdre du Japon (sugi) : fût droit monumental dénudé au tiers inférieur, couronne conique en plateaux."""
    H = (26.0, 33.0, 40.0)[v]
    r0 = (0.7, 0.95, 1.2)[v]
    pts = trunk_pts(H, 8, rng, lean=(0, 3, 6)[v], lean_dir=rng.uniform(0, 6.28), wobble=0.004)
    roots(m, r0, 'Bark_Cedar', rng, n=6, reach=1.4 + v * 0.4)
    tube(m, [p + np.array([0, 0, 1.4]) * (i == 0) for i, p in enumerate(pts)], [r0 * (1 - 0.92 * i / 8) for i in range(9)], 'Bark_Cedar', seg=14)
    capsule(m, (0, 0, 0), pts[3], r0 * 1.05)
    z0 = 0.36 * H
    z = z0
    k = 0
    while z < H * 0.95:
        t = z / H
        c = _at(pts, t)
        L = min(6.5, 0.6 + (H - z) * 0.21)
        for j in range(2):
            a = rng.uniform(0, 2 * math.pi) if j == 0 else a + math.pi + rng.uniform(-0.8, 0.8)
            d = (math.cos(a), math.sin(a), rng.uniform(-0.15, 0.25))
            bp = path(c, d, L, 3, rng, wobble=0.1, gravity=0.25, up=0.35)
            rb = r0 * (1 - t) * 0.35 + 0.05
            tube(m, bp, [rb, rb * 0.7, rb * 0.45, rb * 0.25], 'Bark_Cedar', seg=7)
            clump(m, bp[-1], 0.55 + L * 0.28, 'Leaves_Dark', 'Foliage_Cedar', rng, n=int(6 + L * 1.4),
                  size=(1.2, 1.9), flat=0.55, pitch=(40, 85))
            if L > 3.0:
                clump(m, bp[1] + (0, 0, 0.2), 0.5 + L * 0.15, 'Leaves_Dark', 'Foliage_Cedar', rng, n=5, size=(1.0, 1.5),
                      flat=0.5, pitch=(50, 85))
        z += rng.uniform(0.9, 1.5)
        k += 1
    clump(m, pts[-1] + (0, 0, -0.3), 1.0, 'Leaves_Dark', 'Foliage_Cedar', rng, n=8, size=(1.2, 1.8), flat=1.8, pitch=(5, 30))


def oak(m, v, rng):
    """Grand feuillu ancien : tronc trapu noueux, grosses branches maîtresses presque horizontales (praticables)."""
    H = (13.0, 17.0, 21.0)[v]
    r0 = (0.55, 0.7, 0.85)[v]
    hs = (3.2, 3.8, 4.4)[v]
    roots(m, r0, 'Bark_Oak', rng, n=5, reach=1.5)
    tp = path((0, 0, 1.4), (rng.normal(0, 0.1), rng.normal(0, 0.1), 1), hs - 1.4, 3, rng, wobble=0.06)
    tube(m, tp, [r0, r0 * 0.96, r0 * 0.92, r0 * 0.88], 'Bark_Oak', seg=14)
    capsule(m, (0, 0, 0), tp[-1], r0)
    nl = (3, 4, 4)[v]
    a0 = rng.uniform(0, 2 * math.pi)
    for i in range(nl):
        a = a0 + 2 * math.pi * i / nl + rng.uniform(-0.3, 0.3)
        Lm = H * rng.uniform(0.38, 0.5)
        horiz = i % 2 == 0
        d = (math.cos(a), math.sin(a), rng.uniform(0.15, 0.3) if horiz else rng.uniform(0.6, 1.0))
        lp = path(tp[-1], d, Lm, 4, rng, wobble=0.08, gravity=0.1 if horiz else 0.0, up=0.25)
        rl = r0 * 0.6
        tube(m, lp, [rl, rl * 0.82, rl * 0.64, rl * 0.48, rl * 0.3], 'Bark_Oak', seg=10)
        if horiz:
            capsule(m, lp[0], lp[2], rl * 0.85, k=6)
        for j, p in enumerate(lp[2:]):
            for s in range(3):
                bd = (math.cos(a + rng.uniform(-1.2, 1.2)), math.sin(a + rng.uniform(-1.2, 1.2)), rng.uniform(0.4, 1.0))
                bp = path(p, bd, rng.uniform(2.0, 3.5), 2, rng, wobble=0.15, up=0.3)
                tube(m, bp, [rl * 0.3, rl * 0.18, rl * 0.08], 'Bark_Oak', seg=6)
                clump(m, bp[-1], rng.uniform(2.0, 2.9), 'Leaves_Dark', 'Foliage_Oak', rng, n=12, size=(1.6, 2.4), flat=0.75)
    clump(m, tp[-1] + (0, 0, H * 0.45), 2.6, 'Leaves_Dark', 'Foliage_Oak', rng, n=14, size=(1.6, 2.4), flat=0.75)
    m.cyl(tp[-1], tp[-1] + (0, 0, H * 0.45), r0 * 0.35, 'Bark_Oak', seg=8, r1=0.08)


def maple(m, v, rng):
    """Érable du Japon (momiji) : tiges fines et sinueuses, étages de feuillage rouge vermillon / ambre."""
    H = (6.0, 8.0, 10.0)[v]
    stems = (1, 2, 3)[v]
    r0 = (0.16, 0.18, 0.2)[v]
    m.lathe([(r0 * 2.2, -0.3), (r0 * 2.0, 0.0), (r0 * 1.3, 0.3), (r0 * 1.0, 0.6)], (0, 0, 0), 'Bark_Maple', seg=10)
    for s in range(stems):
        a = rng.uniform(0, 2 * math.pi)
        d = (math.cos(a) * (0.35 if stems > 1 else 0.12), math.sin(a) * (0.35 if stems > 1 else 0.12), 1)
        sp = path((0, 0, 0.5), d, H * rng.uniform(0.6, 0.75), 5, rng, wobble=0.12, up=0.2)
        tube(m, sp, [r0 * (1 - 0.75 * i / 5) for i in range(6)], 'Bark_Maple', seg=8)
        if s == 0:
            capsule(m, (0, 0, 0), sp[2], r0 * 1.2, k=6)
        for j, p in enumerate(sp[2:]):
            for q in range(2):
                ba = rng.uniform(0, 2 * math.pi)
                bp = path(p, (math.cos(ba), math.sin(ba), rng.uniform(0.0, 0.4)), H * rng.uniform(0.18, 0.3), 2, rng, wobble=0.12, up=0.15)
                tube(m, bp, [r0 * 0.35, r0 * 0.2, r0 * 0.08], 'Bark_Maple', seg=6)
                clump(m, bp[-1], rng.uniform(0.9, 1.4), 'Leaves_Red', 'Foliage_Maple', rng, n=9, size=(1.0, 1.5), flat=0.5,
                      pitch=(45, 85))
        clump(m, sp[-1], 1.3, 'Leaves_Red', 'Foliage_Maple', rng, n=9, size=(1.0, 1.5), flat=0.6)


def pine(m, v, rng):
    """Pin noir tortueux de falaise (matsu) : tronc incliné et tordu, plateaux d'aiguilles asymétriques."""
    H = (8.0, 11.0, 14.0)[v]
    lean = (25.0, 38.0, 52.0)[v]
    r0 = (0.3, 0.38, 0.45)[v]
    ld = rng.uniform(0, 2 * math.pi)
    roots(m, r0, 'Bark_Pine', rng, n=5, reach=1.8)
    pts = trunk_pts(H, 7, rng, lean=lean, lean_dir=ld, wobble=0.035, bend_up=0.9)
    pts = [p + np.array([0, 0, 1.3]) * (i == 0) for i, p in enumerate(pts)]
    tube(m, pts, [r0 * (1 - 0.8 * i / 7) for i in range(8)], 'Bark_Pine', seg=10)
    capsule(m, (0, 0, 0), pts[3], r0 * 1.05, k=6)
    for j in range(3, 8):
        p = pts[j]
        for q in range(2 if j < 7 else 1):
            ba = ld + rng.uniform(-1.6, 1.6) + (math.pi if q else 0.0) * 0.6
            L = rng.uniform(1.6, 3.2) * (1.15 - j / 10)
            bp = path(p, (math.cos(ba), math.sin(ba), rng.uniform(-0.1, 0.25)), L, 3, rng, wobble=0.18, gravity=0.1, up=0.2)
            tube(m, bp, [r0 * 0.3, r0 * 0.2, r0 * 0.12, r0 * 0.06], 'Bark_Pine', seg=6)
            clump(m, bp[-1] + (0, 0, 0.2), rng.uniform(1.2, 2.0), 'Leaves_Dark', 'Foliage_Pine', rng, n=10, size=(1.1, 1.6),
                  flat=0.32, pitch=(65, 90))


def willow(m, v, rng):
    """Saule pleureur de berge (yanagi) : tronc penché vers l'eau, longs rameaux retombants."""
    H = (10.0, 13.0)[v]
    r0 = (0.45, 0.6)[v]
    roots(m, r0, 'Bark_Oak', rng, n=5, reach=1.3)
    pts = trunk_pts(H * 0.45, 4, rng, lean=12, lean_dir=rng.uniform(0, 6.28), wobble=0.03)
    pts = [p + np.array([0, 0, 1.4]) * (i == 0) for i, p in enumerate(pts)]
    tube(m, pts, [r0 * (1 - 0.35 * i / 4) for i in range(5)], 'Bark_Oak', seg=12)
    capsule(m, (0, 0, 0), pts[-1], r0, k=6)
    top = pts[-1]
    for i in range(9):
        a = 2 * math.pi * i / 9 + rng.uniform(-0.3, 0.3)
        bp = path(top, (math.cos(a) * 0.6, math.sin(a) * 0.6, 1.0), H * rng.uniform(0.42, 0.55), 4, rng, wobble=0.1, gravity=0.8)
        tube(m, bp, [r0 * 0.35, r0 * 0.25, r0 * 0.16, r0 * 0.1, r0 * 0.05], 'Bark_Oak', seg=6)
        for p in bp[2:]:
            clump(m, p, rng.uniform(0.9, 1.3), 'Leaves_Dark', 'Foliage_Willow', rng, n=8,
                  size=(1.6, min(3.2, max(1.8, p[2] - 1.2))), flat=0.6, hang=True)


def bamboo(m, v, rng):
    """Bosquet de bambous géants (mōsō) : 6 à 12 chaumes de 10 à 18 m, feuillage dans le tiers supérieur."""
    n = (6, 9, 12)[v]
    R = (0.9, 1.3, 1.7)[v]
    for i in range(n):
        a, rr = rng.uniform(0, 2 * math.pi), R * math.sqrt(rng.random())
        base = np.array([rr * math.cos(a), rr * math.sin(a), -0.2])
        H = rng.uniform(10.0, 18.0)
        r = rng.uniform(0.05, 0.09)
        la = rng.uniform(0, 2 * math.pi)
        sp = path(base, (math.cos(la) * 0.06, math.sin(la) * 0.06, 1), H, 6, rng, wobble=0.015, gravity=0.0)
        tube(m, sp, [r * (1 - 0.45 * k / 6) for k in range(7)], 'Bamboo', seg=8)
        for k in range(1, 6):
            for f in (0.33, 0.66):
                p = sp[k] + (sp[k + 1] - sp[k]) * f
                rr_ = r * (1 - 0.45 * (k + f) / 6) * 1.12
                m.cyl(p - (0, 0, 0.02), p + (0, 0, 0.02), rr_, 'Bamboo', seg=8)
        for k in range(4, 7):
            p = sp[k]
            for q in range(2):
                ba = rng.uniform(0, 2 * math.pi)
                tp = p + np.array([math.cos(ba), math.sin(ba), 0.3]) * rng.uniform(0.6, 1.1)
                m.cyl(p, tp, 0.012, 'Bamboo', seg=4)
                for c in range(5):
                    card(m, tp + rng.normal(0, 0.15, 3), rng.uniform(0, 360), rng.uniform(30, 80), rng.uniform(1.0, 1.5),
                         rng.uniform(1.0, 1.5), 'Foliage_Bamboo')
    capsule(m, (0, 0, 0), (0, 0, 3.0), R * 0.8)


# ---------------------------------------------------------------- sous-bois et rochers
def fern(m, rng, s=1.0):
    m.sphere((0, 0, 0.05), 0.18 * s, 'Leaves', seg=8, rings=4, sz=0.6)
    for i in range(12):
        card(m, (rng.normal(0, 0.05), rng.normal(0, 0.05), 0.0), i * 30 + rng.uniform(-10, 10), rng.uniform(35, 70),
             rng.uniform(0.7, 1.1) * s, rng.uniform(0.8, 1.2) * s, 'Foliage_Fern')


def bush(m, rng, s=1.0):
    for i in range(3):
        a = rng.uniform(0, 6.28)
        c = (0.5 * s * math.cos(a) * (i > 0), 0.5 * s * math.sin(a) * (i > 0), 0.55 * s)
        clump(m, c, rng.uniform(0.55, 0.8) * s, 'Leaves_Dark', 'Foliage_Bush', rng, n=10, size=(0.9 * s, 1.3 * s), flat=0.85,
              pitch=(15, 75))
        m.cyl((c[0] * 0.5, c[1] * 0.5, 0), c, 0.04, 'Bark_Maple', seg=5)
    m.collision_box((0, 0, 0.55 * s), (1.6 * s, 1.6 * s, 1.1 * s))


def stump(m, rng):
    roots(m, 0.45, 'Bark_Oak', rng, n=5, reach=0.9)
    m.cyl((0, 0, 1.4), (0, 0, 1.55), 0.42, 'Wood_Raw', seg=14)
    m.cyl((0, 0, 1.55), (0, 0, 1.6), 0.3, 'Ground_Moss', seg=12)
    capsule(m, (0, 0, 0), (0, 0, 1.55), 0.55)


def log(m, rng, L=7.0):
    r = 0.45
    p = path((-L / 2, 0, r - 0.1), (1, 0, 0), L, 4, rng, wobble=0.03)
    tube(m, p, [r, r * 0.95, r * 0.9, r * 0.85, r * 0.8], 'Bark_Oak', seg=12)
    m.cyl(p[0] - (0.02, 0, 0), p[0] + (0.02, 0, 0), r * 0.92, 'Wood_Raw', seg=12)
    for k in (1, 3):
        m.box(p[k] + (-0.6, -0.35, r * 0.55), p[k] + (0.6, 0.35, r * 0.95), 'Ground_Moss', bevel=0.1)
    for k in (1, 2):
        bp = path(p[k], (rng.normal(0, 0.3), rng.choice((-1, 1)), 0.6), 1.6, 2, rng, wobble=0.2)
        tube(m, bp, [0.09, 0.06, 0.02], 'Bark_Oak', seg=6)
    capsule(m, p[0], p[-1], r)


def rock(m, rng, s=1.0):
    m.sphere((0, 0, 0.25 * s), 1.0 * s, 'Ground_Rock', seg=28, rings=16, sz=0.62)
    v = m.V[-1]
    c = np.array([0, 0, 0.25 * s])
    d = v - c
    rr = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    k = 1 + 0.22 * np.sin(d[:, :1] * 3.1 / s + 1.3) * np.cos(d[:, 1:2] * 2.3 / s) + rng.uniform(-0.08, 0.08, (len(v), 1))
    v[:] = c + d * k
    v[:, 2] = np.maximum(v[:, 2], -0.3 * s)
    m.collision_hull(v[::7].copy())


# ---------------------------------------------------------------- assets
def _mk(name, fn, seed, *a):
    m = Mesh(name)
    fn(m, *a, np.random.default_rng(seed)) if a else fn(m, np.random.default_rng(seed))
    return m


SPECIES = [
    ('Cedar', cedar, 3, 'Cèdre du Japon (sugi), h {h}', (26, 33, 40)),
    ('Oak', oak, 3, 'Grand feuillu ancien (konara), h {h}, branches maîtresses praticables', (13, 17, 21)),
    ('Maple', maple, 3, 'Érable du Japon rouge (momiji), h {h}', (6, 8, 10)),
    ('Pine', pine, 3, 'Pin tortueux de falaise (matsu), h {h}, incliné', (8, 11, 14)),
    ('Willow', willow, 2, 'Saule pleureur de berge (yanagi), h {h}', (10, 13)),
    ('Bamboo', bamboo, 3, 'Bosquet de bambous géants (mōsō), {h} chaumes de 10 à 18 m', (6, 9, 12)),
]
for _sp, _fn, _nv, _desc, _hs in SPECIES:
    for _v in range(_nv):
        _n = f'SM_Tree_{_sp}_{"ABC"[_v]}'
        asset(_n, 'nature', _desc.format(h=f'{_hs[_v]} m' if _sp != 'Bamboo' else _hs[_v]))(
            lambda _n=_n, _fn=_fn, _v=_v: _mk(_n, _fn, 500 + _v * 31 + len(_n), _v))

for _n, _desc, _f in (
        ('SM_Nature_Fern', 'Fougère (touffe de 12 frondes), sans collision', lambda m, r: fern(m, r)),
        ('SM_Nature_Fern_Large', 'Grande fougère des sous-bois humides', lambda m, r: fern(m, r, 1.6)),
        ('SM_Nature_Bush_A', 'Buisson de camélias sauvages en fleurs', lambda m, r: bush(m, r)),
        ('SM_Nature_Bush_B', 'Grand buisson d\'azalées', lambda m, r: bush(m, r, 1.5)),
        ('SM_Nature_Stump', 'Souche moussue', lambda m, r: stump(m, r)),
        ('SM_Nature_Log', 'Tronc mort couché (7 m), mousse', lambda m, r: log(m, r)),
        ('SM_Nature_Rock_S', 'Rocher de granit 1,6 m', lambda m, r: rock(m, r, 0.8)),
        ('SM_Nature_Rock_M', 'Rocher de granit 3 m', lambda m, r: rock(m, r, 1.5)),
        ('SM_Nature_Rock_L', 'Gros bloc de granit 6 m', lambda m, r: rock(m, r, 3.0)),
):
    asset(_n, 'nature', _desc)(lambda _n=_n, _f=_f: _mk(_n, _f, 900 + len(_n)))
