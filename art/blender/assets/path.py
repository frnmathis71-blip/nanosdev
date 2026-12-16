"""Chemin de montagne : pont de pierre arqué, escaliers, torii sombre, garde-corps."""
import math
import numpy as np
from kit.core import Mesh, T, Rz, Rx, chain
from kit import archi as A
from kit.registry import asset
from .village import torii


@asset('SM_Path_StoneBridge', 'path', 'Pont arqué en pierre moussue, portée 9 m, largeur 4 m, parapets, 4 tōrō')
def stone_bridge():
    m = Mesh('SM_Path_StoneBridge')
    span, Wd, L = 9.0, 4.0, 15.0  # L : longueur totale culées comprises (selon Y)
    z_spring, crown = -2.6, 0.05  # naissances et clé de l'arche (intrados)
    hump = 0.8

    def zd(y):  # dessus du tablier
        return hump * max(0.0, 1 - (2 * y / L) ** 2)
    R = ((span / 2) ** 2 + (crown - z_spring) ** 2) / (2 * (crown - z_spring))
    zc = crown - R

    def za(y):  # intrados
        return zc + math.sqrt(max(R * R - y * y, 0.0))
    base = -3.4
    prof = []
    ys = np.linspace(-L / 2, L / 2, 31)
    prof += [(y, zd(y)) for y in ys]
    prof += [(L / 2, base), (span / 2, base)]
    yi = np.linspace(span / 2, -span / 2, 25)
    prof += [(y, za(y)) for y in yi]
    prof += [(-span / 2, base), (-L / 2, base)]
    # corps du pont : profil extrudé sur la largeur (plan y,z ; épaisseur selon x)
    M = chain(Rz(90))
    m.prism(prof, -Wd / 2, Wd / 2, 'Stone', M=chain(M, A._UZ))
    # voussoirs en relief sur les deux têtes
    nv = 17
    for s in (-1, 1):
        x = s * (Wd / 2)
        for i in range(nv):
            a0 = math.acos(max(-1, min(1, (-span / 2 + span * i / nv) / R)))
            a1 = math.acos(max(-1, min(1, (-span / 2 + span * (i + 1) / nv) / R)))
            pts = []
            for a in (a0, a1):
                pts.append((R * math.cos(a), zc + R * math.sin(a)))
            for a in (a1, a0):
                pts.append(((R + 0.55) * math.cos(a), zc + (R + 0.55) * math.sin(a)))
            pts = [(p[0] + (0.01 if k in (0, 3) else -0.01), p[1]) for k, p in enumerate(pts)]
            m.prism(pts, x - 0.04 if s > 0 else x - 0.0 - 0.0, x + 0.0 if s < 0 else x + 0.04, 'Stone', M=chain(Rz(90), A._UZ)) if False else \
                m.prism(pts, (x if s > 0 else x - 0.05), (x + 0.05 if s > 0 else x), 'Stone', M=chain(M, A._UZ))
        # cordon sous le parapet
        for a, b in zip(ys, ys[1:]):
            m.beam((x + s * 0.03, a, zd(a) - 0.12), (x + s * 0.03, b, zd(b) - 0.12), 0.18, 0.2, 'Stone', bevel=0.02, ext=0.02)
    # dallage du tablier
    for a, b in zip(ys, ys[1:]):
        for k in range(3):
            x0 = -Wd / 2 + 0.35 + k * (Wd - 0.7) / 3 + 0.01
            x1 = -Wd / 2 + 0.35 + (k + 1) * (Wd - 0.7) / 3 - 0.01
            ang = math.degrees(math.atan2(zd(b) - zd(a), b - a))
            yc = (a + b) / 2
            m.box((x0, -(b - a) / 2 + 0.008, -0.04), (x1, (b - a) / 2 - 0.008, 0.04), 'Paving',
                  M=chain(T(0, yc, (zd(a) + zd(b)) / 2), Rx(ang)), bevel=0.01)
    # parapets
    for s in (-1, 1):
        x = s * (Wd / 2 - 0.18)
        for a, b in zip(ys[1:-1:2], ys[3::2]):
            m.beam((x, a, zd(a) - 0.02), (x, b, zd(b) - 0.02), 0.36, 0.0001 + 0.0, 'Stone') if False else None
            m.beam((x, a, zd(a) + 0.33), (x, b, zd(b) + 0.33), 0.34, 0.7, 'Stone', bevel=0.03, ext=0.01)
            m.beam((x, a, zd(a) + 0.74), (x, b, zd(b) + 0.74), 0.42, 0.12, 'Stone_Clean', bevel=0.03, ext=0.02)
    for s in (-1, 1):
        for e in (-1, 1):
            A.toro(m, s * (Wd / 2 + 0.6), e * (L / 2 - 0.4), 0.0, s=0.9)
    # collisions : tablier + parapets
    for a, b in zip(ys[::3], ys[3::3]):
        m.collision_hull([(-Wd / 2, a, zd(a) - 0.3), (Wd / 2, a, zd(a) - 0.3), (-Wd / 2, b, zd(b) - 0.3), (Wd / 2, b, zd(b) - 0.3),
                          (-Wd / 2, a, zd(a) + 0.04), (Wd / 2, a, zd(a) + 0.04), (-Wd / 2, b, zd(b) + 0.04), (Wd / 2, b, zd(b) + 0.04)])
        for s in (-1, 1):
            x0, x1 = sorted((s * (Wd / 2 - 0.4), s * (Wd / 2)))
            m.collision_hull([(x0, a, zd(a)), (x1, a, zd(a)), (x0, b, zd(b)), (x1, b, zd(b)),
                              (x0, a, zd(a) + 0.82), (x1, a, zd(a) + 0.82), (x0, b, zd(b) + 0.82), (x1, b, zd(b) + 0.82)])
    return m


@asset('SM_Path_Torii_Dark', 'path', 'Torii en bois sombre vieilli, h 5,2 m (frontière du domaine de l\'école)')
def torii_dark():
    m = Mesh('SM_Path_Torii_Dark')
    torii(m, H=5.2, span=3.8, mat='Wood_Dark', top_mat='Wood_Dark', r=0.24)
    for s in (-1, 1):
        m.collision_box((0, s * 1.9, 2.5), (0.55, 0.55, 5.0))
    return m


@asset('SM_Path_Guardrail_4m', 'path', 'Garde-corps rustique en bois brut, 4 m (falaise / lacets)')
def guardrail():
    m = Mesh('SM_Path_Guardrail_4m')
    rng = np.random.default_rng(4)
    ys = [-2.0, 0.0, 2.0]
    for y in ys:
        m.cyl((0, y, -0.3), (0.0, y, 1.1 + rng.random() * 0.05), 0.075, 'Wood_Raw', seg=9, r1=0.065)
    for z in (0.55, 1.0):
        for a, b in zip(ys, ys[1:]):
            m.cyl((0.0, a, z), (0.0, b, z + (rng.random() - 0.5) * 0.04), 0.05, 'Wood_Raw', seg=8)
    m.collision_box((0, 0, 0.55), (0.2, 4.0, 1.1))
    return m


@asset('SM_Path_StoneStairs_4m', 'path', 'Volée droite de marches en pierre usée, 4 m de large, +2 m sur 4,4 m')
def stairs_straight():
    m = Mesh('SM_Path_StoneStairs_4m')
    A.stone_steps(m, -2.2, 0, 0, 2.0, 4.0, 4.4, cheek=False, seed=2)
    return m


@asset('SM_Path_StoneStairs_Curve', 'path', 'Volée courbe (45°, rayon 8 m) de marches en pierre, 4 m de large, +2,2 m')
def stairs_curve():
    m = Mesh('SM_Path_StoneStairs_Curve')
    R, w, ang, H = 8.0, 4.0, 45.0, 2.2
    n = round(H / 0.17)
    rh = H / n
    rng = np.random.default_rng(9)
    for i in range(n):
        a0 = math.radians(ang * i / n) - 0.003
        a1 = math.radians(ang * (i + 1) / n) + (0.02 if i < n - 1 else 0.0)
        pts = []
        k = 6
        for j in range(k + 1):
            a = a0 + (a1 - a0) * j / k
            pts.append(((R + w / 2) * math.sin(a), R - (R + w / 2) * math.cos(a)))
        for j in range(k, -1, -1):
            a = a0 + (a1 - a0) * j / k
            pts.append(((R - w / 2) * math.sin(a), R - (R - w / 2) * math.cos(a)))
        m.prism(pts, 0.0, (i + 1) * rh - rng.random() * 0.015, 'Stone')
    # collision lisse : segments de rampe
    for i in range(0, n, 3):
        j = min(n, i + 3)
        pts = []
        for idx, (aa, zz) in enumerate(((ang * i / n, rh * i), (ang * j / n, rh * j))):
            a = math.radians(aa)
            for r in (R - w / 2, R + w / 2):
                x, y = r * math.sin(a), R - r * math.cos(a)
                pts += [(x, y, 0.0), (x, y, zz + 0.0)]
        m.collision_hull(pts)
    return m
