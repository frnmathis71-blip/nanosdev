"""Éléments d'architecture japonaise traditionnelle, tous construits en solides fermés.

Unités : mètres, repère Unreal (+X nord, +Y est, +Z haut).
"""
import math
import numpy as np

from .core import Mesh, rect_minus, T, Rz, chain, apply

WOOD = 'Wood_Dark'
PLASTER = 'Plaster'


def _frame(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    d = b - a
    L = float(np.hypot(d[0], d[1]))
    ux = d / L
    M = chain(T(a[0], a[1], 0), Rz(math.degrees(math.atan2(d[1], d[0]))))
    return M, L


# ====================================================================== murs
def wall(m, a, b, z0, z1, t=0.16, openings=(), frame=True, mat=PLASTER, fmat=WOOD,
         post=0.18, step=1.9, wainscot=0.0, wmat=WOOD, rails=True, col=True, plinth=0.0):
    """Mur à colombages entre les points 2D a et b.

    openings : liste de dict(u0, u1, z0, z1, kind) en coordonnées locales
      (u = distance depuis a, z = hauteur absolue).
      kind : 'door' (passage libre + vantail coulissant rangé), 'window' (croisillons + papier),
             'shoji' (grande baie à croisillons, non franchissable), 'round' (fenêtre ronde),
             'bars' (barreaux bois), 'open' (simple trou).
    Le côté +v local (gauche en allant de a vers b) est considéré comme l'extérieur.
    """
    M, L = _frame(a, b)
    holes = [(o['u0'], o['u1'], o['z0'], o['z1']) for o in openings]
    ft = t + 0.05 if frame else t
    # remplissage
    for (u0, u1, v0, v1) in rect_minus(0, L, z0, z1, holes):
        if wainscot > 0 and v0 < z0 + wainscot:
            vw = min(v1, z0 + wainscot)
            m.box((u0, -t / 2, v0), (u1, t / 2, vw), wmat, M=M)
            if v1 > vw:
                m.box((u0, -t / 2, vw), (u1, t / 2, v1), mat, M=M)
        else:
            m.box((u0, -t / 2, v0), (u1, t / 2, v1), mat, M=M)
    if col:
        for (u0, u1, v0, v1) in rect_minus(0, L, z0, z1, holes):
            if (u1 - u0) > 0.05 and (v1 - v0) > 0.05:
                m.collision_box(((u0 + u1) / 2, 0, (v0 + v1) / 2), (u1 - u0, ft, v1 - v0), M=M)
    if plinth > 0:
        m.box((-0.02, -ft / 2 - 0.03, z0), (L + 0.02, ft / 2 + 0.03, z0 + plinth), 'Stone', M=M, bevel=0.02)
    if frame:
        ps = post
        # poteaux : extrémités + bords d'ouvertures + intermédiaires
        cand = {0.0 + ps / 2, L - ps / 2}
        for o in openings:
            cand.add(o['u0'] - ps / 2)
            cand.add(o['u1'] + ps / 2)
        cand = sorted(c for c in cand if ps / 2 - 1e-6 <= c <= L - ps / 2 + 1e-6)

        def blocked(u):
            return any(o['u0'] - ps / 2 < u < o['u1'] + ps / 2 for o in openings)
        allp = list(cand)
        for i in range(len(cand) - 1):
            g = cand[i + 1] - cand[i]
            n = int(g // step)
            for k in range(1, n + 1):
                u = cand[i] + g * k / (n + 1)
                if not blocked(u):
                    allp.append(u)
        for u in sorted(set(round(x, 4) for x in allp)):
            if blocked(u) and not any(abs(u - (o['u0'] - ps / 2)) < 1e-3 or abs(u - (o['u1'] + ps / 2)) < 1e-3 for o in openings):
                continue
            m.box((u - ps / 2, -ft / 2, z0), (u + ps / 2, ft / 2, z1), fmat, M=M, bevel=0.012, grain=2)
        # lisses basse et haute, nuki intermédiaire
        doors_h = [(o['u0'], o['u1'], z0 - 1, z0 + 1) for o in openings if o.get('kind') in ('door', 'open') and o['z0'] <= z0 + 0.05]
        for (u0, u1, v0, v1) in rect_minus(0, L, z0, z0 + 0.14, doors_h):
            m.box((u0, -ft / 2, v0), (u1, ft / 2, v1), fmat, M=M, bevel=0.012)
        m.box((0, -ft / 2, z1 - 0.16), (L, ft / 2, z1), fmat, M=M, bevel=0.012)
        if rails and z1 - z0 > 2.6:
            zr = z0 + 2.25
            for (u0, u1, v0, v1) in rect_minus(0, L, zr, zr + 0.1, holes):
                m.box((u0, -ft / 2 + 0.01, v0), (u1, ft / 2 - 0.01, v1), fmat, M=M, bevel=0.01)
    for o in openings:
        _fill_opening(m, M, o, t, ft, fmat)
        if o.get('kind') == 'door':
            _record_door(m, M, o, t)
    return M, L


def _record_door(m, M, o, t):
    """Mémorise l'ouverture pour la pose des vantaux coulissants (art/doors/doors.json)."""
    w = o['u1'] - o['u0']
    h = o['z1'] - o['z0']
    style = o.get('door_style') or ('Wood' if t >= 0.2 else 'Shoji')
    c = apply(M, np.array([[(o['u0'] + o['u1']) / 2, 0.0, o['z0']]]))[0]
    d = M[:3, 0]
    yaw = math.degrees(math.atan2(d[1], d[0]))
    if not hasattr(m, 'doors'):
        m.doors = []
    m.doors.append(dict(x=float(c[0]), y=float(c[1]), z=float(c[2]), yaw=float(yaw), w=round(float(w), 3), h=round(float(h), 3),
                        style=style))


def _fill_opening(m, M, o, t, ft, fmat):
    u0, u1, v0, v1, k = o['u0'], o['u1'], o['z0'], o['z1'], o.get('kind', 'open')
    w = u1 - u0
    # linteau et appui sur toute la largeur (portent le mur au-dessus)
    m.box((u0 - 0.02, -ft / 2, v1), (u1 + 0.02, ft / 2, v1 + 0.10), fmat, M=M, bevel=0.01)
    if k in ('window', 'shoji', 'bars', 'round', 'glazed'):
        m.box((u0 - 0.02, -ft / 2 - 0.02, v0 - 0.08), (u1 + 0.02, ft / 2 + 0.02, v0), fmat, M=M, bevel=0.01)
    if k == 'window' or k == 'shoji':
        _lattice(m, M, u0, u1, v0, v1, 0.0, fmat, pane=True, cell=0.28 if k == 'window' else 0.33)
    elif k == 'bars':
        n = max(2, int(w / 0.12))
        for i in range(1, n):
            u = u0 + w * i / n
            m.box((u - 0.022, -0.03, v0), (u + 0.022, 0.03, v1), fmat, M=M, grain=2)
        m.box((u0, -t / 2 + 0.01, v0), (u1, -t / 2 + 0.02, v1), 'Paper', M=M)
    elif k == 'round':
        _round_window(m, M, u0, u1, v0, v1, t, fmat)
    elif k == 'glazed':
        _glazed(m, M, o, t, fmat)
    elif k == 'door':
        # rails du haut (kamoi) : les vantaux coulissants sont des modèles séparés (SM_Door_*)
        m.box((u0 - 0.02, -ft / 2 + 0.01, v1 - 0.05), (u1 + 0.02, ft / 2 - 0.01, v1), fmat, M=M)
        # seuil
        m.box((u0, -ft / 2, v0), (u1, ft / 2, v0 + 0.025), fmat, M=M)


def _glazed(m, M, o, t, fmat):
    """Fenêtre vitrée à deux châssis coulissants (garasu-do) + store de bambou (sudare) côté intérieur,
    descendu à mi-hauteur ou au quart de la fenêtre (o['blind'] = 0.5 / 0.25, sinon tiré au hasard)."""
    u0, u1, v0, v1 = o['u0'], o['u1'], o['z0'], o['z1']
    w, h = u1 - u0, v1 - v0
    um = (u0 + u1) / 2
    for (a, b, off) in ((u0, um + 0.03, 0.025), (um - 0.03, u1, -0.025)):
        fr = 0.05
        m.box((a, off - 0.02, v0), (a + fr, off + 0.02, v1), fmat, M=M, grain=2)
        m.box((b - fr, off - 0.02, v0), (b, off + 0.02, v1), fmat, M=M, grain=2)
        m.box((a + fr, off - 0.02, v0), (b - fr, off + 0.02, v0 + 0.08), fmat, M=M)
        m.box((a + fr, off - 0.02, v1 - fr), (b - fr, off + 0.02, v1), fmat, M=M)
        m.box((a + fr, off - 0.003, v0 + 0.08), (b - fr, off + 0.003, v1 - fr), 'Glass', M=M)
        # petits bois : traverse au tiers, montant au milieu de la partie haute
        zt = v0 + h * 0.36
        m.box((a + fr, off - 0.012, zt), (b - fr, off + 0.012, zt + 0.03), fmat, M=M)
        m.box(((a + b) / 2 - 0.012, off - 0.012, zt + 0.03), ((a + b) / 2 + 0.012, off + 0.012, v1 - fr), fmat, M=M, grain=2)
    m.collision_box((um, 0.0, (v0 + v1) / 2), (w, 0.1, h), M=M)
    f = o.get('blind')
    if f is None:
        rng = np.random.default_rng(int(abs(u0) * 1013 + abs(v0) * 97 + abs(M[0, 3]) * 31 + abs(M[1, 3]) * 17))
        f = 0.5 if rng.random() < 0.5 else 0.25
    vi = -t / 2 - 0.035
    zh = v1 - 0.09
    m.box((u0 - 0.06, vi - 0.03, zh), (u1 + 0.06, vi + 0.035, v1 + 0.02), fmat, M=M, bevel=0.008)
    zb = v1 - 0.09 - f * h
    m.box((u0 - 0.03, vi - 0.005, zb), (u1 + 0.03, vi + 0.005, zh), 'Sudare', M=M, grain=1)
    m.box((u0 - 0.04, vi - 0.015, zb - 0.03), (u1 + 0.04, vi + 0.015, zb), 'Bamboo', M=M, grain=0)
    for uc in (u0 + 0.3, u1 - 0.3):
        m.box((uc - 0.006, vi - 0.02, zb - 0.03), (uc + 0.006, vi - 0.008, zh), 'Rope', M=M, grain=2)
        m.box((uc - 0.015, vi - 0.03, zb - 0.16), (uc + 0.015, vi - 0.008, zb - 0.03), 'Lacquer_Red', M=M)


def _lattice(m, M, u0, u1, v0, v1, yc, fmat, pane=True, cell=0.3, depth=0.05, bar=0.025):
    w, h = u1 - u0, v1 - v0
    # cadre
    m.box((u0, yc - depth / 2, v0), (u0 + 0.05, yc + depth / 2, v1), fmat, M=M, grain=2)
    m.box((u1 - 0.05, yc - depth / 2, v0), (u1, yc + depth / 2, v1), fmat, M=M, grain=2)
    m.box((u0 + 0.05, yc - depth / 2, v0), (u1 - 0.05, yc + depth / 2, v0 + 0.05), fmat, M=M)
    m.box((u0 + 0.05, yc - depth / 2, v1 - 0.05), (u1 - 0.05, yc + depth / 2, v1), fmat, M=M)
    nu = max(1, round((w - 0.1) / cell))
    nv = max(1, round((h - 0.1) / cell))
    for i in range(1, nu):
        u = u0 + 0.05 + (w - 0.1) * i / nu
        m.box((u - bar / 2, yc - depth / 2 + 0.005, v0 + 0.05), (u + bar / 2, yc + depth / 2 - 0.005, v1 - 0.05), fmat, M=M, grain=2)
    for j in range(1, nv):
        v = v0 + 0.05 + (h - 0.1) * j / nv
        m.box((u0 + 0.05, yc - depth / 2 + 0.006, v - bar / 2), (u1 - 0.05, yc + depth / 2 - 0.006, v + bar / 2), fmat, M=M)
    if pane:
        m.box((u0 + 0.05, yc - 0.004, v0 + 0.05), (u1 - 0.05, yc + 0.004, v1 - 0.05), 'Paper', M=M)


def _round_window(m, M, u0, u1, v0, v1, t, fmat):
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    R = min(u1 - u0, v1 - v0) / 2
    r = R - 0.06
    n = 24
    # bouchons de plâtre aux 4 coins (secteurs carré -> cercle), anneau bois, croisillons
    for i in range(n):
        a0 = 2 * math.pi * i / n
        a1 = 2 * math.pi * (i + 1) / n
        def sq(a):
            c, s = math.cos(a), math.sin(a)
            k = R / max(abs(c), abs(s))
            return (cu + k * c, cv + k * s)
        p_out0, p_out1 = sq(a0), sq(a1)
        p_in0 = (cu + R * math.cos(a0), cv + R * math.sin(a0))
        p_in1 = (cu + R * math.cos(a1), cv + R * math.sin(a1))
        poly = [p_in0, p_out0]
        # coin du carré entre a0 et a1 éventuel
        for ca in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
            if a0 < ca < a1:
                poly.append(sq(ca))
        poly += [p_out1, p_in1]
        _prism_uv(m, M, poly, -t / 2, t / 2, PLASTER)
        ring = [(cu + R * math.cos(a0), cv + R * math.sin(a0)), (cu + R * math.cos(a1), cv + R * math.sin(a1)),
                (cu + r * math.cos(a1), cv + r * math.sin(a1)), (cu + r * math.cos(a0), cv + r * math.sin(a0))]
        _prism_uv(m, M, ring, -t / 2 - 0.025, t / 2 + 0.025, fmat)
    k = 4
    for i in range(1, k):
        u = cu - r + 2 * r * i / k
        hh = math.sqrt(max(r * r - (u - cu) ** 2, 0)) + 0.01
        m.box((u - 0.015, -0.02, cv - hh), (u + 0.015, 0.02, cv + hh), fmat, M=M, grain=2)
        v = cv - r + 2 * r * i / k
        ww = math.sqrt(max(r * r - (v - cv) ** 2, 0)) + 0.01
        m.box((cu - ww, -0.018, v - 0.015), (cu + ww, 0.018, v + 0.015), fmat, M=M)
    # papier (disque) au centre
    poly = [(cu + (r + 0.01) * math.cos(2 * math.pi * i / 24), cv + (r + 0.01) * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    _prism_uv(m, M, poly, -0.004, 0.004, 'Paper')


def _prism_uv(m, M, poly_uz, y0, y1, mat):
    """Prisme dont le polygone est dans le plan (u, z) du mur, épaisseur selon v."""
    P = chain(M, np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float).T)
    # repère : x=u, y=z, z=-v  => on extrude entre -y1 et -y0
    m.prism(poly_uz, -y1, -y0, mat, M=chain(M, _UZ))


_UZ = np.array([[1, 0, 0, 0],
                [0, 0, -1, 0],
                [0, 1, 0, 0],
                [0, 0, 0, 1]], float)


# ====================================================================== sols
def slab(m, x0, x1, y0, y1, z0, z1, mat='Wood_Floor', holes=(), col=True, under=None):
    """Dalle horizontale (plancher) avec trémies rectangulaires (x0,x1,y0,y1)."""
    for (a, b, c, d) in rect_minus(x0, x1, y0, y1, list(holes)):
        if under:
            m.box((a, c, z0), (b, d, z1 - 0.03), under)
            m.box((a, c, z1 - 0.03), (b, d, z1), mat)
        else:
            m.box((a, c, z0), (b, d, z1), mat)
        if col:
            m.collision_box(((a + b) / 2, (c + d) / 2, (z0 + z1) / 2), (b - a, d - c, z1 - z0))


# ====================================================================== toitures
def roof_plane(m, O, ax, sx, D, rise, xl, xr, mat='Roof_Slate', thick=0.09, amp=0.045, pitch=0.30,
               row=0.32, upturn=0.0, sheath=True, rafters=0.0, rafter_mat=WOOD, wall_d=None, tiles=True, corrugate=True, col=True):
    """Pan de toiture tuilé.

    O : point (3D) au milieu de la ligne d'égout, à la face inférieure du voligeage.
    ax : direction (2D) le long de l'égout ; sx : direction horizontale vers le faîtage.
    D : projection horizontale égout -> haut du pan ; rise : dénivelé correspondant.
    xl(v), xr(v) : bornes du pan le long de ax, v∈[0,1] (fonctions).
    wall_d : distance horizontale égout -> nu du mur (pour poser les chevrons sur la sablière).
    """
    O = np.asarray(O, float)
    ax = np.array([ax[0], ax[1], 0.0]) / np.hypot(*ax)
    sx = np.array([sx[0], sx[1], 0.0]) / np.hypot(*sx)
    up = np.array([0, 0, 1.0])
    slope = np.array(sx * D + up * rise)
    Ls = float(np.linalg.norm(slope))
    n = np.cross(ax, slope / Ls)
    if n[2] < 0:
        n = -n
    sh = 0.035 if sheath else 0.0

    def P(u, v, lift=0.0):
        a = xl(v) + u * (xr(v) - xl(v))
        p = O + ax * a + sx * (v * D) + up * (v * rise)
        if upturn:
            e = 2 * abs(u - 0.5)
            p = p + up * (upturn * e ** 4 * (1 - v) ** 2)
        return p + n * lift

    width0 = xr(0) - xl(0)
    waves = max(2, round(width0 / pitch))
    rows = max(1, round(Ls / row))
    UU = np.linspace(0, 1, 25).tolist() if upturn else [0.0, 1.0]
    if col:
        # collision du pan (convexe) : on peut marcher / atterrir sur les toits
        cps = []
        for (u, v) in ((0, 0), (1, 0), (0, 1), (1, 1), (0, 0.5), (1, 0.5)):
            cps.append(P(u, v, 0.0))
            cps.append(P(u, v, sh + 0.1))
        m.collision_hull(cps)
    if tiles == 'ribs':
        # grands toits : tuiles plates (texture à rangées) + couvre-joints ronds en relief
        m.heightfield(UU, np.linspace(0, 1, 9).tolist(), lambda u, v: P(u, v, sh + 0.06), lambda u, v: P(u, v, sh),
                      'Roof_Slate_Pan' if mat == 'Roof_Slate' else mat, tag='roof')
        x0, x1 = xl(0), xr(0)
        k0 = int(math.ceil(x0 / pitch))
        k1 = int(math.floor(x1 / pitch))
        for k in range(k0, k1 + 1):
            a = k * pitch
            lo, hi = 0.0, 1.0
            if not (xl(1.0) <= a <= xr(1.0)):
                for _ in range(22):
                    mid = (lo + hi) / 2
                    if xl(mid) <= a <= xr(mid):
                        lo = mid
                    else:
                        hi = mid
                hi = lo
            if hi < 0.02:
                continue
            ua = (a - x0) / (x1 - x0)
            uh = (a - xl(hi)) / max(xr(hi) - xl(hi), 1e-6)
            p0 = P(ua, 0.0, sh + 0.075)
            p1 = P(uh, hi, sh + 0.075)
            m.cyl(p0 - slope / Ls * 0.04, p1, 0.07, mat, seg=7, tag='roof')
    elif tiles:
        us = np.linspace(0, 1, waves * 4 + 1).tolist() if corrugate else UU
        vs = []
        for k in range(rows):
            vs.append(k / rows)
            vs.append((k + 1) / rows - 0.25 / rows / max(1, Ls / row) * 0.2)
        vs.append(1.0)
        vs = sorted(set(round(x, 6) for x in vs))

        def top(u, v):
            a = xl(v) + u * (xr(v) - xl(v))
            cor = amp * abs(math.sin(math.pi * a / pitch)) if corrugate else 0.0
            frac = (v * rows) % 1.0 if v < 1 else 0.999
            step = amp * 0.7 * (1 - frac)
            return P(u, v, sh + 0.02 + cor + step)

        def base(u, v):
            return P(u, v, sh)
        m.heightfield(us, vs, top, base, mat, tag='roof', grain=0)
    else:
        m.heightfield(UU, np.linspace(0, 1, 9).tolist(), lambda u, v: P(u, v, sh + thick), lambda u, v: P(u, v, sh), mat, tag='roof')
    if sheath:
        m.heightfield(UU, np.linspace(0, 1, 9).tolist(), lambda u, v: P(u, v, sh - 0.002), lambda u, v: P(u, v, 0.0),
                      'Wood_Raw', tag='roof')
        # planche de rive (bord d'égout), en segments pour suivre le relevé des angles
        for ua, ub in zip(UU, UU[1:]):
            m.beam(P(ua, 0, -0.06), P(ub, 0, -0.06), 0.06, 0.14, WOOD, up=n, bevel=0.0, ext=0.003)
    if rafters and wall_d is not None:
        # chevrons apparents sous l'avant-toit, posés sur la sablière
        vw = (wall_d + 0.35) / D
        x0, x1 = xl(0), xr(0)
        cnt = int((x1 - x0) / rafters)
        for i in range(cnt + 1):
            uu = (i + 0.5) / (cnt + 1)
            p0 = P(uu, 0.0, -0.06)
            p1 = P(uu, min(vw, 1.0), -0.06)
            m.beam(p0, p1, 0.07, 0.10, rafter_mat, up=n, bevel=0.01)
    return P, n


def gable_roof(m, cx, cy, z, L, W, pitch_deg=26, over=0.9, over_end=0.7, mat='Roof_Slate', axis='x',
               gable_mat=PLASTER, wall_t=0.16, upturn=0.0, ridge=True, rafters=0.45, gable=True, tiles=True):
    """Toit à deux pans posé sur des murs de L (selon axis) × W, sablière à la hauteur z.
    Retourne la hauteur du faîtage."""
    tan = math.tan(math.radians(pitch_deg))
    half = W / 2 + over
    D = half
    rise = D * tan
    zr = z + 0.12 - over * tan  # sous-face du voligeage à l'égout (passe 12 cm au-dessus de la sablière au droit du mur)
    hl = L / 2 + over_end
    xl = lambda v: -hl
    xr = lambda v: hl
    if axis == 'x':
        ax = (1, 0)
        sides = [((cx, cy - half), (0, 1)), ((cx, cy + half), (0, -1))]
    else:
        ax = (0, 1)
        sides = [((cx - half, cy), (1, 0)), ((cx + half, cy), (-1, 0))]
    top_z = zr + rise
    for (ox, oy), sdir in sides:
        a = (ax[0], ax[1])
        # orientation de ax pour que le repère soit cohérent
        roof_plane(m, (ox, oy, zr), a, sdir, D, rise, xl, xr, mat=mat, upturn=upturn,
                   rafters=rafters, wall_d=over, tiles=tiles)
    zr_ridge = top_z
    if ridge:
        _ridge(m, cx, cy, zr_ridge + 0.05, hl, axis, mat)
    if gable:
        # pignons fermés (triangles) entre sablière et voligeage
        for s in (-1, 1):
            if axis == 'x':
                a_ = (cx + s * L / 2, cy)
            else:
                a_ = (cx, cy + s * L / 2)
            h_wall = (W / 2) * tan
            # triangle : base sur la sablière (z), sommet sous le faîtage
            poly = [(-W / 2, z), (W / 2, z), (0.0, z + 0.12 + h_wall)]
            ang = 90 if axis == 'x' else 0
            M = chain(T(a_[0], a_[1], 0), Rz(ang))
            m.prism(poly, -wall_t / 2, wall_t / 2, gable_mat, M=chain(M, _UZ), col=False)
            # planches de rive (bargeboards) le long des rampants
            for sgn in (-1, 1):
                p0 = apply(M, np.array([sgn * (half), 0.0, zr - 0.05]))
                p1 = apply(M, np.array([0.0, 0.0, top_z - 0.02]))
                off = np.array([0, 0, 0.0])
                d = np.array([1.0, 0, 0]) if axis == 'x' else np.array([0, 1.0, 0])
                p0o = p0 + d * s * (over_end + 0.03)
                p1o = p1 + d * s * (over_end + 0.03)
                m.beam(p0o, p1o, 0.07, 0.30, WOOD, up=(0, 0, 1), bevel=0.012)
    return top_z


def _ridge(m, cx, cy, z, hl, axis, mat):
    if axis == 'x':
        p0, p1 = (cx - hl - 0.05, cy, z), (cx + hl + 0.05, cy, z)
    else:
        p0, p1 = (cx, cy - hl - 0.05, z), (cx, cy + hl + 0.05, z)
    # faîtage : pile de tuiles (boîte) + tuile ronde
    if axis == 'x':
        m.box((cx - hl, cy - 0.16, z - 0.25), (cx + hl, cy + 0.16, z + 0.12), mat, bevel=0.02)
    else:
        m.box((cx - 0.16, cy - hl, z - 0.25), (cx + 0.16, cy + hl, z + 0.12), mat, bevel=0.02)
    pa = np.array(p0, float) + (0, 0, 0.14)
    pb = np.array(p1, float) + (0, 0, 0.14)
    m.cyl(pa, pb, 0.11, mat, seg=10)
    # onigawara (tuiles d'about)
    for p in (p0, p1):
        p = np.array(p, float)
        if axis == 'x':
            m.box((p[0] - 0.08, p[1] - 0.24, p[2] - 0.28), (p[0] + 0.08, p[1] + 0.24, p[2] + 0.42), mat, bevel=0.04)
        else:
            m.box((p[0] - 0.24, p[1] - 0.08, p[2] - 0.28), (p[0] + 0.24, p[1] + 0.08, p[2] + 0.42), mat, bevel=0.04)


def hip_roof(m, cx, cy, z, L, W, pitch_deg=26, over=1.0, mat='Roof_Slate', irimoya=0.55, upturn=0.25,
             rafters=0.45, tiles=True, gable_mat=WOOD):
    """Toit en croupe (irimoya=0) ou irimoya (croupe basse + pignon haut), long pan selon X.
    Les arêtiers sont à 45° en plan. Retourne la hauteur du faîtage."""
    tan = math.tan(math.radians(pitch_deg))
    hx = L / 2 + over
    hy = W / 2 + over
    zr = z + 0.12 - over * tan
    D = hy
    rise = D * tan
    f = irimoya if irimoya else 1.0
    # pans longs (nord et sud)
    def xl_long(v):
        return -hx + min(v, f) * hy if irimoya else -hx + v * hy
    def xr_long(v):
        return -xl_long(v)
    ridge_half = hx - (f if irimoya else 1.0) * hy
    if ridge_half < 0.3:
        ridge_half = 0.3
    for oy, sdir in ((cy - hy, (0, 1)), (cy + hy, (0, -1))):
        roof_plane(m, (cx, oy, zr), (1, 0), sdir, D, rise, xl_long, xr_long, mat=mat, upturn=upturn,
                   rafters=rafters, wall_d=over, tiles=tiles)
    # croupes (est et ouest)
    Dh = hy * f if irimoya else hy
    rise_h = Dh * tan
    for ox, sdir in ((cx - hx, (1, 0)), (cx + hx, (-1, 0))):
        xl_h = lambda v, Dh=Dh: -hy + v * Dh
        xr_h = lambda v, Dh=Dh: hy - v * Dh
        roof_plane(m, (ox, cy, zr), (0, 1), sdir, Dh, rise_h, xl_h, xr_h, mat=mat, upturn=upturn,
                   rafters=rafters, wall_d=over, tiles=tiles)
    top = zr + rise
    # faîtage
    _ridge(m, cx, cy, top + 0.05, ridge_half + 0.1, 'x', mat)
    # arêtiers (tuiles rondes le long des arêtes)
    zh = zr + rise_h
    for sxs in (-1, 1):
        for sys_ in (-1, 1):
            p0 = np.array([cx + sxs * hx, cy + sys_ * hy, zr + 0.2 + upturn])
            p1 = np.array([cx + sxs * (hx - Dh), cy + sys_ * (hy - Dh), zh + 0.22])
            m.cyl(p0, p1, 0.1, mat, seg=8)
            m.beam(p0 - (0, 0, 0.12), p1 - (0, 0, 0.12), 0.18, 0.18, mat, bevel=0.02)
    if irimoya:
        # pignons verticaux au-dessus des croupes (bois sombre à lattes)
        for s in (-1, 1):
            xg = cx + s * (hx - Dh) - s * 0.05
            hw = hy - Dh
            poly = [(-hw, zh + 0.02), (hw, zh + 0.02), (0.0, top + 0.02)]
            M = chain(T(xg, cy, 0), Rz(90))
            m.prism(poly, -0.06, 0.06, gable_mat, M=chain(M, _UZ))
            # lattes verticales
            for k in range(-int(hw / 0.35), int(hw / 0.35) + 1):
                yy = k * 0.35
                ztop = zh + 0.02 + (top - zh) * (1 - abs(yy) / hw) - 0.08
                if ztop > zh + 0.15:
                    m.box((xg - s * 0.03 - 0.03, cy + yy - 0.03, zh + 0.02), (xg - s * 0.03 + 0.03, cy + yy + 0.03, ztop), WOOD, grain=2)
            # planches de rive en V (hafu)
            for sg in (-1, 1):
                m.beam((xg + s * 0.08, cy + sg * (hw + 0.25), zh - 0.05), (xg + s * 0.08, cy, top + 0.12), 0.08, 0.32, WOOD, bevel=0.015)
    return top


def ceiling(m, x0, x1, y0, y1, z, mat='Wood_Raw', beams=1.8, beam_mat=WOOD):
    """Plafond fermé (sous les combles) avec poutres apparentes."""
    m.box((x0, y0, z), (x1, y1, z + 0.04), mat)
    n = int((x1 - x0) / beams)
    for i in range(1, n + 1):
        x = x0 + (x1 - x0) * i / (n + 1)
        m.box((x - 0.09, y0, z - 0.22), (x + 0.09, y1, z), beam_mat, bevel=0.015)


# ====================================================================== escaliers, garde-corps
def stairs(m, x, y, z0, z1, width, run, axis='x', sign=1, mat=WOOD, stringer=True, solid=True,
           col=True, nosing=0.02):
    """Escalier droit massif (profil en dents de scie extrudé), du point bas (x,y,z0) vers +axis*sign.
    Ajoute une rampe de collision lisse (UCX)."""
    H = z1 - z0
    n = max(1, round(H / 0.18))
    rh = H / n
    tr = run / n
    poly = [(0.0, 0.0)]
    for i in range(n):
        poly.append((i * tr, (i + 1) * rh))
        poly.append(((i + 1) * tr, (i + 1) * rh))
    poly.append((run, 0.0))
    if not solid:
        # escalier intérieur : paillasse inclinée (dessous libre) pour pouvoir superposer les volées
        d = 0.35
        poly = poly[:-1] + [(run, H - d), (d * run / H, 0.0)]
    # repère : u le long de l'escalier, z vertical, épaisseur = largeur
    ang = {('x', 1): 0, ('x', -1): 180, ('y', 1): 90, ('y', -1): -90}[(axis, sign)]
    M = chain(T(x, y, z0), Rz(ang))
    m.prism(poly, -width / 2, width / 2, mat, M=chain(M, _UZ), grain=0)
    if stringer:
        for s in (-1, 1):
            m.prism([(-0.05, 0.0), (run + 0.05, H - 0.02), (run + 0.05, H + 0.2), (-0.05, 0.25)] if False else
                    [(0.0, 0.0), (run, 0.0), (run, H + 0.12), (0.0, 0.25)],
                    s * width / 2, s * width / 2 + s * 0.06, WOOD, M=chain(M, _UZ)) if s > 0 else \
                m.prism([(0.0, 0.0), (run, 0.0), (run, H + 0.12), (0.0, 0.25)], -width / 2 - 0.06, -width / 2, WOOD,
                        M=chain(M, _UZ))
    if col:
        hw = width / 2 + 0.06
        pts = [(0, -hw, 0), (0, hw, 0), (run, -hw, 0), (run, hw, 0), (run, -hw, H), (run, hw, H),
               (-0.05, -hw, 0.0), (-0.05, hw, 0.0)]
        if not solid:
            # rampe inclinée seule : laisse libre l'échappée de la volée du dessous
            d = 0.35
            pts = [(-0.05, -hw, 0.0), (-0.05, hw, 0.0), (run, -hw, H), (run, hw, H),
                   (run, -hw, H - d), (run, hw, H - d), (d * run / H, -hw, 0.0), (d * run / H, hw, 0.0)]
        m.collision_hull(pts, M=M)
    return M


def railing(m, pts, z, h=0.9, post=0.10, step=1.8, mat=WOOD, rails=2, ground_posts=None):
    """Garde-corps le long d'une polyligne 2D posée à la hauteur z (poteaux reposant sur z)."""
    pts = [np.asarray(p, float) for p in pts]
    for a, b in zip(pts, pts[1:]):
        d = b - a
        L = float(np.hypot(*d))
        n = max(1, int(math.ceil(L / step)))
        for i in range(n + 1):
            p = a + d * i / n
            zb = z if ground_posts is None else ground_posts
            m.box((p[0] - post / 2, p[1] - post / 2, zb), (p[0] + post / 2, p[1] + post / 2, z + h + 0.04), mat, bevel=0.012, grain=2)
        m.beam((a[0], a[1], z + h), (b[0], b[1], z + h), 0.09, 0.07, mat, ext=0.04)
        for r in range(1, rails):
            zz = z + h * r / rails - 0.05
            m.beam((a[0], a[1], zz), (b[0], b[1], zz), 0.05, 0.06, mat, ext=0.0)


def ladder_floor(m, *a, **k):
    pass


# ====================================================================== petits éléments
def paper_lantern(m, x, y, ztop, r=0.22, h=0.45, mat='Paper'):
    """Lanterne en papier suspendue : tige accrochée à ztop (doit toucher une pièce au-dessus)."""
    zc = ztop - 0.12 - h / 2
    m.cyl((x, y, ztop), (x, y, zc + h / 2 - 0.02), 0.012, 'Metal_Dark', seg=6)
    prof = [(0.0, -h / 2), (r * 0.55, -h / 2), (r * 0.9, -h / 4), (r, 0.0), (r * 0.9, h / 4), (r * 0.55, h / 2), (0.0, h / 2)]
    m.lathe([(rr, zz) for rr, zz in prof[1:-1]], (x, y, zc), mat, seg=16)
    m.cyl((x, y, zc - h / 2 - 0.03), (x, y, zc - h / 2 + 0.03), r * 0.56, WOOD, seg=12)
    m.cyl((x, y, zc + h / 2 - 0.03), (x, y, zc + h / 2 + 0.03), r * 0.56, WOOD, seg=12)


def hanging_lantern_box(m, x, y, ztop, s=0.28, h=0.42):
    """Lanterne bois carrée (intérieurs de l'école)."""
    zc = ztop - 0.25 - h / 2
    m.cyl((x, y, ztop), (x, y, zc + h / 2), 0.01, 'Metal_Dark', seg=6)
    m.boxc((x, y, zc + h / 2 + 0.02), (s + 0.06, s + 0.06, 0.04), WOOD)
    m.boxc((x, y, zc - h / 2 - 0.02), (s + 0.06, s + 0.06, 0.04), WOOD)
    m.boxc((x, y, zc), (s - 0.02, s - 0.02, h), 'Paper')
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.boxc((x + sx * s / 2, y + sy * s / 2, zc), (0.03, 0.03, h), WOOD)


def toro(m, x, y, z=0.0, s=1.0, mat='Stone'):
    """Lanterne de pierre (tōrō), hauteur ~1.9 m × s."""
    k = s
    m.box((x - 0.35 * k, y - 0.35 * k, z), (x + 0.35 * k, y + 0.35 * k, z + 0.18 * k), mat, bevel=0.03)
    m.cyl((x, y, z + 0.18 * k), (x, y, z + 0.95 * k), 0.12 * k, mat, seg=12)
    m.box((x - 0.28 * k, y - 0.28 * k, z + 0.95 * k), (x + 0.28 * k, y + 0.28 * k, z + 1.08 * k), mat, bevel=0.02)
    m.box((x - 0.22 * k, y - 0.22 * k, z + 1.08 * k), (x + 0.22 * k, y + 0.22 * k, z + 1.42 * k), mat, bevel=0.02)
    m.box((x - 0.12 * k, y - 0.23 * k, z + 1.16 * k), (x + 0.12 * k, y + 0.23 * k, z + 1.34 * k), 'Paper')
    m.box((x - 0.23 * k, y - 0.12 * k, z + 1.16 * k), (x + 0.23 * k, y + 0.12 * k, z + 1.34 * k), 'Paper')
    m.lathe([(0.5 * k, 0.0), (0.42 * k, 0.12 * k), (0.12 * k, 0.32 * k)], (x, y, z + 1.42 * k), mat, seg=8)
    m.sphere((x, y, z + 1.80 * k), 0.08 * k, mat, seg=8, rings=6)


# ====================================================================== maison type
SIDES = ('S', 'E', 'N', 'W')


def footprint_walls(DX, DY, cx=0.0, cy=0.0):
    """Murs dans le sens horaire (extérieur à gauche) : S (x min), E (y max), N (x max), W (y min)."""
    x0, x1, y0, y1 = cx - DX / 2, cx + DX / 2, cy - DY / 2, cy + DY / 2
    return {'S': ((x0, y0), (x0, y1)), 'E': ((x0, y1), (x1, y1)),
            'N': ((x1, y1), (x1, y0)), 'W': ((x1, y0), (x0, y0))}


def house(m, DX, DY, h_wall, z_floor=0.45, openings=None, roof='gable', roof_axis='y', roof_mat='Roof_Slate',
          pitch=27, over=0.85, over_end=0.6, wall_t=0.16, floor_mat='Wood_Floor', cx=0.0, cy=0.0,
          plinth_mat='Stone', tiles=True, irimoya=0.55, upturn=0.0, ceiling_z=None, steps=True, interior_mat=None,
          wainscot=0.0, base=0.0):
    """Maison d'un niveau, fermée : soubassement pierre, plancher, 4 murs, plafond, toit.
    openings : {'S': [dict(u0,u1,z0,z1,kind)], ...} avec z relatifs au plancher.
    Retourne (z_haut_des_murs, z_faîtage)."""
    openings = openings or {}
    z0 = base + z_floor
    z1 = z0 + h_wall
    # soubassement en pierre (touche le sol) + plancher
    if z_floor > 0:
        m.box((cx - DX / 2 - 0.08, cy - DY / 2 - 0.08, base), (cx + DX / 2 + 0.08, cy + DY / 2 + 0.08, z0 - 0.04), plinth_mat, bevel=0.03, col=True)
    m.box((cx - DX / 2 + wall_t / 2, cy - DY / 2 + wall_t / 2, max(z0 - 0.04, base)), (cx + DX / 2 - wall_t / 2, cy + DY / 2 - wall_t / 2, z0), floor_mat, col=True)
    walls = footprint_walls(DX, DY, cx, cy)
    for sd in SIDES:
        a, b = walls[sd]
        ops = []
        for o in openings.get(sd, []):
            o = dict(o)
            o['z0'] += z0
            o['z1'] += z0
            ops.append(o)
            if steps and o.get('kind') == 'door' and z_floor > 0.2:
                # marche de pierre devant la porte, posée au sol
                M, L = _frame(a, b)
                m.box((o['u0'] - 0.1, 0.1, base), (o['u1'] + 0.1, 0.75, z0 - 0.2), 'Stone', M=M, bevel=0.03, col=True)
        wall(m, a, b, z0, z1, t=wall_t, openings=ops, wainscot=wainscot)
    # plafond fermé
    ceiling(m, cx - DX / 2 + wall_t / 2, cx + DX / 2 - wall_t / 2, cy - DY / 2 + wall_t / 2, cy + DY / 2 - wall_t / 2,
            z1 - 0.20 if ceiling_z is None else ceiling_z)
    if roof == 'gable':
        if roof_axis == 'y':
            top = gable_roof(m, cx, cy, z1, DY, DX, pitch_deg=pitch, over=over, over_end=over_end, mat=roof_mat,
                             axis='y', wall_t=wall_t, upturn=upturn, tiles=tiles)
        else:
            top = gable_roof(m, cx, cy, z1, DX, DY, pitch_deg=pitch, over=over, over_end=over_end, mat=roof_mat,
                             axis='x', wall_t=wall_t, upturn=upturn, tiles=tiles)
    elif roof in ('hip', 'irimoya'):
        if roof_axis == 'x':
            top = hip_roof(m, cx, cy, z1, DX, DY, pitch_deg=pitch, over=over, mat=roof_mat,
                           irimoya=irimoya if roof == 'irimoya' else 0, upturn=upturn, tiles=tiles)
        else:
            sub = Mesh('sub')
            top = hip_roof(sub, 0, 0, z1, DY, DX, pitch_deg=pitch, over=over, mat=roof_mat,
                           irimoya=irimoya if roof == 'irimoya' else 0, upturn=upturn, tiles=tiles)
            m.merge(sub, M=chain(T(cx, cy, 0), Rz(90)))
    else:
        top = z1
    return z1, top


def door(u0, w=1.6, h=2.2, side=1):
    return dict(u0=u0, u1=u0 + w, z0=0.0, z1=h, kind='door', leaf_side=side)


def win(u0, w=1.4, z0=0.9, h=1.1, kind='window'):
    return dict(u0=u0, u1=u0 + w, z0=z0, z1=z0 + h, kind=kind)


def drainpipe(m, x, y, z_top, out=(0, 0)):
    """Tuyau de descente métallique (signature des maisons du village) : du sol à l'égout."""
    m.cyl((x, y, 0.0), (x, y, z_top), 0.055, 'Metal_Dark', seg=10)
    m.cyl((x, y, -0.0), (x, y, 0.12), 0.08, 'Metal_Dark', seg=10)
    for z in np.arange(0.8, z_top - 0.2, 1.2):
        m.box((x - 0.07, y - 0.07, z), (x + 0.07, y + 0.07, z + 0.04), 'Metal_Dark')


def fence(m, pts, h=1.25, mat='Wood_Raw', plank=0.14, gap=0.015, step=2.0):
    """Clôture en planches verticales (posée au sol)."""
    pts = [np.asarray(p, float) for p in pts]
    for a, b in zip(pts, pts[1:]):
        d = b - a
        L = float(np.hypot(*d))
        M, _ = _frame(a, b)
        n = max(1, int(math.ceil(L / step)))
        for i in range(n + 1):
            u = L * i / n
            m.box((u - 0.06, -0.06, 0.0), (u + 0.06, 0.06, h + 0.1), WOOD, M=M, bevel=0.012, grain=2)
        for zz in (0.25, h - 0.25):
            m.box((0, -0.12, zz - 0.04), (L, -0.06, zz + 0.04), mat, M=M, bevel=0.008)
        k = int(L / (plank + gap))
        rng = np.random.default_rng(int(L * 100))
        for i in range(k):
            u0 = i * (plank + gap) + 0.01
            hh = h - rng.random() * 0.08
            top_cut = 0.04 if i % 2 else 0.0
            m.box((u0, -0.145, 0.02), (u0 + plank, -0.12, hh - top_cut), mat, M=M, grain=2)


def stone_wall(m, a, b, z0, h, t=0.6, block=(0.62, 0.34), mat='Stone', cap=None, seed=0, col=True, batter=0.0,
               faces=(1, -1)):
    """Mur en blocs de pierre : âme pleine + blocs chanfreinés irréguliers sur les parements."""
    M, L = _frame(a, b)
    rng = np.random.default_rng(seed + int(L * 37) + int(h * 101))
    m.box((0, -t / 2 + 0.03, z0), (L, t / 2 - 0.03, z0 + h), mat, M=M)
    if col:
        m.collision_box((L / 2, 0, z0 + h / 2), (L, t, h), M=M)
    bw, bh = block
    for side in faces:
        z = z0
        row = 0
        while z < z0 + h - 0.05:
            hh = min(bh * (0.75 + 0.5 * rng.random()), z0 + h - z)
            u = -rng.random() * bw * 0.5 if row % 2 else 0.0
            u = max(u, 0.0)
            while u < L - 0.02:
                ww = min(bw * (0.6 + 0.8 * rng.random()), L - u)
                d = 0.05 + 0.04 * rng.random()
                inset = (1 - (z - z0) / max(h, 0.01)) * batter
                y_in = t / 2 - 0.035
                if side > 0:
                    m.box((u + 0.008, y_in, z + 0.008), (u + ww - 0.008, y_in + d + inset, z + hh - 0.008), mat, M=M, bevel=0.035)
                else:
                    m.box((u + 0.008, -y_in - d - inset, z + 0.008), (u + ww - 0.008, -y_in, z + hh - 0.008), mat, M=M, bevel=0.035)
                u += ww
            z += hh
            row += 1
    if cap:
        m.box((-0.02, -t / 2 - 0.06, z0 + h), (L + 0.02, t / 2 + 0.06, z0 + h + 0.14), cap, M=M, bevel=0.03)
    return M, L


def stone_steps(m, x, y, z0, z1, width, run, axis='x', sign=1, mat='Stone', cheek=True, col=True, seed=0):
    """Escalier extérieur en blocs de pierre posés au sol (chaque marche est un bloc plein jusqu'au sol)."""
    H = z1 - z0
    n = max(1, round(H / 0.17))
    rh = H / n
    tr = run / n
    ang = {('x', 1): 0, ('x', -1): 180, ('y', 1): 90, ('y', -1): -90}[(axis, sign)]
    M = chain(T(x, y, z0), Rz(ang))
    rng = np.random.default_rng(seed + n)
    for i in range(n):
        # chaque marche en 1 à 3 dalles
        k = 1 if width < 1.6 else int(rng.integers(2, 4))
        cuts = sorted([-width / 2, width / 2] + list(rng.uniform(-width / 2 + 0.4, width / 2 - 0.4, k - 1)))
        for c0, c1 in zip(cuts, cuts[1:]):
            m.box((i * tr - 0.03, c0 + 0.006, 0.0), (run + 0.0 if i == n - 1 else (i + 1) * tr + 0.04, c1 - 0.006,
                  (i + 1) * rh - rng.random() * 0.015), mat, M=M, bevel=0.03)
    if cheek:
        for s in (-1, 1):
            yy = s * (width / 2 + 0.2)
            m.prism([(-0.1, 0.0), (run + 0.1, 0.0), (run + 0.1, H + 0.3), (-0.1, 0.35)], yy - 0.2, yy + 0.2, mat,
                    M=chain(M, _UZ))
    if col:
        hw = width / 2 + (0.4 if cheek else 0)
        m.collision_hull([(0, -hw, 0), (0, hw, 0), (run, -hw, 0), (run, hw, 0), (run, -hw, H), (run, hw, H),
                          (-0.1, -hw, 0), (-0.1, hw, 0)], M=M)
    return M
