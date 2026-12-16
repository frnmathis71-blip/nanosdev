"""Vantaux de portes coulissantes (deux par ouverture), aux dimensions des ouvertures des bâtiments.

Un asset = UN vantail. Nom : SM_Door_<Style>_<largeur>x<hauteur> où largeur × hauteur est l'ouverture (cm).
  Shoji : cloisons intérieures (cadre fin, croisillons, papier, soubassement en bois)
  Wood  : portes extérieures (itado : planches verticales, imposte à croisillons)
Pivot : centre du bas du vantail, épaisseur selon X, largeur selon Y, hauteur selon Z.
La pose (positions fermées et course d'ouverture) est dans art/doors/doors.json, généré par build_all.py.
"""
import math
from kit.core import Mesh, T, chain
from kit import archi as A
from kit.registry import asset

W = 'Wood_Dark'
OVERLAP = 0.04          # recouvrement des deux vantaux au centre
SILL = 0.03             # jeu au-dessus du seuil
# ouvertures de porte des bâtiments (largeur, hauteur) en m — voir build_all.py pour le contrôle
DOOR_SIZES = [(1.5, 2.2), (1.6, 2.2), (1.5, 2.25), (2.0, 2.3), (2.6, 2.8), (2.6, 3.0), (3.0, 3.0), (3.2, 3.0), (3.6, 3.4)]


def leaf_dims(w, h):
    return w / 2 + OVERLAP, h - SILL - 0.05


def leaf(m, w, h, style, x=0.0, y=0.0, z=0.0):
    lw, lh = leaf_dims(w, h)
    d = 0.035
    M = T(x, y, z + SILL)
    f = 0.05 if style == 'Shoji' else 0.07
    # cadre
    m.box((-d / 2, -lw / 2, 0.0), (d / 2, -lw / 2 + f, lh), W, M=M, grain=2)
    m.box((-d / 2, lw / 2 - f, 0.0), (d / 2, lw / 2, lh), W, M=M, grain=2)
    m.box((-d / 2, -lw / 2 + f, 0.0), (d / 2, lw / 2 - f, f + 0.02), W, M=M)
    m.box((-d / 2, -lw / 2 + f, lh - f), (d / 2, lw / 2 - f, lh), W, M=M)
    if style == 'Shoji':
        zk = 0.3
        m.box((-d / 2 + 0.005, -lw / 2 + f, f + 0.02), (d / 2 - 0.005, lw / 2 - f, zk), 'Wood_Raw', M=M)
        m.box((-d / 2, -lw / 2 + f, zk), (d / 2, lw / 2 - f, zk + 0.035), W, M=M)
        A._lattice(m, chain(M, _rot()), -lw / 2 + f, lw / 2 - f, zk + 0.035, lh - f, 0.0, W, pane=True,
                   cell=0.3, depth=0.03, bar=0.018)
    else:
        zi = lh * 0.68
        n = max(3, int((lw - 2 * f) / 0.15))
        for i in range(n):
            y0 = -lw / 2 + f + (lw - 2 * f) * i / n
            y1 = -lw / 2 + f + (lw - 2 * f) * (i + 1) / n - 0.004
            m.box((-d / 2 + 0.004, y0, f + 0.02), (d / 2 - 0.004, y1, zi), 'Wood_Raw', M=M, grain=2)
        for zz in (0.35, zi * 0.5):     # traverses (battens) des deux côtés
            m.box((-d / 2 - 0.012, -lw / 2 + f, zz), (d / 2 + 0.012, lw / 2 - f, zz + 0.06), W, M=M)
        m.box((-d / 2, -lw / 2 + f, zi), (d / 2, lw / 2 - f, zi + 0.05), W, M=M)
        A._lattice(m, chain(M, _rot()), -lw / 2 + f, lw / 2 - f, zi + 0.05, lh - f, 0.0, W, pane=True, cell=0.22,
                   depth=0.03, bar=0.02)
    # poignées encastrées (hikite) des deux côtés
    for s in (-1, 1):
        m.cyl((s * (d / 2 + 0.004), lw / 2 - f - 0.12, 0.95), (s * d / 2 * 0.5, lw / 2 - f - 0.12, 0.95), 0.035, 'Metal_Dark', seg=10)
        m.cyl((s * (d / 2 + 0.004), -lw / 2 + f + 0.12, 0.95), (s * d / 2 * 0.5, -lw / 2 + f + 0.12, 0.95), 0.035, 'Metal_Dark', seg=10)


def _rot():
    """_lattice travaille dans le repère d'un mur (u le long, v normal) : u = Y du vantail, normale = X."""
    from kit.core import Rz
    return Rz(90)


def _name(style, w, h):
    return f'SM_Door_{style}_{round(w * 100):03d}x{round(h * 100):03d}'


def _register(style, w, h):
    name = _name(style, w, h)
    lw, lh = leaf_dims(w, h)

    def fn():
        m = Mesh(name)
        leaf(m, w, h, style)
        m.collision_box((0, 0, SILL + lh / 2), (0.04, lw, lh))
        m.tags = ['free'] * len(m.V)
        return m
    desc = f'Vantail coulissant {style} pour ouverture {w:.2f} × {h:.2f} m (deux par porte, pose : art/doors/doors.json)'
    asset(name, 'doors', desc)(fn)


for _st in ('Shoji', 'Wood'):
    for (_w, _h) in DOOR_SIZES:
        _register(_st, _w, _h)


def placements(door):
    """Deux vantaux fermés pour une ouverture : positions (repère du bâtiment, m), lacet (°), course d'ouverture (m)."""
    w, h = door['w'], door['h']
    lw, lh = leaf_dims(w, h)
    yaw = math.radians(door['yaw'])
    ux, uy = math.cos(yaw), math.sin(yaw)          # direction du mur
    nx, ny = -uy, ux                                # normale (extérieur)
    out = []
    for side, off_u, off_v in ((-1, -(w / 2) + lw / 2 - OVERLAP / 2, 0.022), (1, (w / 2) - lw / 2 + OVERLAP / 2, -0.022)):
        out.append(dict(leaf=_name(door['style'], w, h),
                        x=door['x'] + ux * off_u + nx * off_v, y=door['y'] + uy * off_u + ny * off_v, z=door['z'],
                        yaw=door['yaw'] - 90.0,
                        slide=[ux * side * (lw - 0.05), uy * side * (lw - 0.05), 0.0]))
    return out
