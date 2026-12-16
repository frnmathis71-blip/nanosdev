"""Surfaces d'eau statiques pour les rivières, bassins et cascades.

Les plans d'eau reçoivent MI_Water (M_JJK_Water, Single Layer Water), les cascades MI_Waterfall (M_JJK_Waterfall,
translucide, écume qui défile). Aucune collision : les joueurs traversent l'eau. Les WaterBody du plugin Water, s'il est
actif, reçoivent automatiquement le même matériau via unreal/environment_setup.py.
"""
import numpy as np
from kit.core import Mesh
from kit.registry import asset


@asset('SM_Water_Plane_20m', 'nature', 'Plan d\'eau 20 × 20 m (surface à Z = 0, à mettre à l\'échelle pour rivières et bassins)')
def water_plane():
    m = Mesh('SM_Water_Plane_20m')
    m.box((-10, -10, -0.05), (10, 10, 0.0), 'Water', grain=0)
    return m


def _sheet(m, p0, p1, w, t, ext):
    """Pan de nappe entre p0 et p1 (épaisseur t le long de X), U sur la largeur et V dans le sens de la chute."""
    d = p1 - p0
    L = np.linalg.norm(d)
    z = d / L
    y = np.array([0.0, 1.0, 0.0])
    x = np.cross(y, z)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, p0
    m.box((-t / 2, -w / 2, -ext), (t / 2, w / 2, L + ext), 'Waterfall', M=M, grain=1)


def _fall(name, w, h, lip):
    m = Mesh(name)
    # nappe principale légèrement inclinée vers l'avant (+X), en trois pans pour suivre la courbe de chute
    zs = [0.0, h * 0.45, h * 0.8, h]
    xs = [lip * 1.0, lip * 0.55, lip * 0.15, 0.0]
    for i in range(3):
        p0 = np.array([xs[i], 0, zs[i]])
        p1 = np.array([xs[i + 1], 0, zs[i + 1]])
        _sheet(m, p0, p1, w * (1 - 0.06 * i), 0.12, 0.06)
    # lèvre au sommet (eau qui bascule) et nappe d'écume au pied
    m.box((-1.2, -w / 2, h - 0.15), (0.06, w / 2, h), 'Water')
    m.box((lip - 1.5, -w / 2 - 0.8, -0.05), (lip + 2.5, w / 2 + 0.8, 0.08), 'Water')
    return m


asset('SM_Water_Fall_A', 'nature', 'Cascade 6 m de large, 12 m de haut (pied à Z = 0, chute vers +X)')(
    lambda: _fall('SM_Water_Fall_A', 6.0, 12.0, 1.2))
asset('SM_Water_Fall_B', 'nature', 'Cascade étroite de falaise, 3 m de large, 25 m de haut')(
    lambda: _fall('SM_Water_Fall_B', 3.0, 25.0, 2.5))
