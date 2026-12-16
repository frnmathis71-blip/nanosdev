"""Aménagement des pièces de l'école (fonctions réutilisables, pas d'asset ici).

Chaque fonction reçoit le rectangle intérieur de la pièce (x0, x1, y0, y1), le niveau du sol z
et, si besoin, la sous-face du plafond zc. Repère Unreal, mètres.
"""
import math
import numpy as np
from kit import archi as A
from . import furniture as F
from . import props as P
from . import props_ext as P_ext
from . import decor as D

W = 'Wood_Dark'


def lanterns(m, x0, x1, y0, y1, zc, step=6.0, s=0.36, h=0.5):
    nx = max(1, int((x1 - x0) / step))
    ny = max(1, int((y1 - y0) / step))
    for i in range(nx):
        for j in range(ny):
            A.hanging_lantern_box(m, x0 + (i + 0.5) * (x1 - x0) / nx, y0 + (j + 0.5) * (y1 - y0) / ny, zc, s=s, h=h)


# ---------------------------------------------------------------- contexte d'une pièce
class Room:
    """Rectangle intérieur d'une pièce (déjà en retrait de 0,3 m des murs) + portes de ses murs.

    doors : [(axe, c, u, demi-largeur)] — axe 'x' : mur en x = c (porte centrée en y = u) ; axe 'y' : mur en y = c.
    Côtés : 'x0', 'x1', 'y0', 'y1'. Les objets muraux se posent sur la face du mur (rectangle ± 0,3 m).
    """
    INSET = 0.3

    def __init__(self, x0, x1, y0, y1, z, doors=(), zc=None, hall=None, windows=()):
        self.x0, self.x1, self.y0, self.y1, self.z = x0, x1, y0, y1, z
        self.doors = list(doors)
        self.windows = list(windows)
        self.zc = zc
        self.hall = hall
        self.gallery = D.Gallery(int(abs(x0) * 37 + abs(y0) * 11 + z * 5 + (x1 - x0) * 3))
        self.rng = self.gallery.rng
        self.cx, self.cy = (x0 + x1) / 2, (y0 + y1) / 2

    def face(self, sd):
        return {'x0': self.x0 - self.INSET, 'x1': self.x1 + self.INSET, 'y0': self.y0 - self.INSET, 'y1': self.y1 + self.INSET}[sd]

    @staticmethod
    def axis(sd):
        return sd[0]

    @staticmethod
    def inward(sd):
        return 1 if sd[1] == '0' else -1

    @staticmethod
    def rot(sd):
        return {'x0': 0.0, 'x1': 180.0, 'y0': 90.0, 'y1': -90.0}[sd]

    def span(self, sd):
        return (self.y0, self.y1) if sd[0] == 'x' else (self.x0, self.x1)

    def wall_doors(self, sd, windows=False):
        f = self.face(sd)
        lst = self.doors + (self.windows if windows else [])
        return [(u, hw) for (a, c, u, hw) in lst if a == sd[0] and abs(c - f) < 0.8]

    def clear(self, sd, u, hw, margin=0.45, windows=False):
        return all(abs(u - du) > hw + dhw + margin for du, dhw in self.wall_doors(sd, windows))

    def at(self, sd, u, d):
        """Point à la distance d de la face du mur sd, à l'abscisse u le long du mur."""
        f = self.face(sd) + self.inward(sd) * d
        return (f, u) if sd[0] == 'x' else (u, f)

    def along(self, sd, w, step, margin=0.45, a0=None, a1=None, tall=False):
        """Abscisses le long du mur pour des meubles de largeur w, en évitant les portes (et les fenêtres si tall)."""
        s0, s1 = self.span(sd)
        u = (a0 if a0 is not None else s0) + w / 2
        end = (a1 if a1 is not None else s1) - w / 2
        out = []
        while u <= end + 1e-6:
            if self.clear(sd, u, w / 2, margin if not tall else 0.1, windows=tall):
                out.append(u)
                u += step
            else:
                u += 0.25
        return out

    def hang(self, m, sd, items, extra=(), gap=0.6, a0=None, a1=None, skip=0.12):
        """Objets muraux le long du mur sd (portes et fenêtres évitées) ; extra = [(centre, demi-largeur)] déjà occupés.
        items : types tirés dans la galerie de la pièce ('frame', 'scroll', 'banner', 'clock', 'kamidana')."""
        s0, s1 = self.span(sd)
        av = [(u, hw + 0.25) for u, hw in self.wall_doors(sd, windows=True)] + list(extra)
        fac = [(lambda k=k: self.gallery.item(k)) for k in items]
        return D.wall_row(m, (sd[0], self.face(sd)), a0 if a0 is not None else s0, a1 if a1 is not None else s1, self.z,
                          fac, avoid=av, gap=gap, side=self.inward(sd), rng=self.rng, skip=skip)

    def put(self, sd, u, d, fn, *a, **kw):
        x, y = self.at(sd, u, d)
        return fn(x, y, *a, **kw)


def _scroll(*a, **kw):
    return 'scroll'


def _frame(*a, **kw):
    return 'frame'


def _banner(*a, **kw):
    return 'banner'


CLOCK = 'clock'
KAMIDANA = 'kamidana'


def _corners(m, r, kinds=('pine', 'ball'), s=0.8, d=0.55, skip=()):
    """Plantes en pot dans les angles libres de la pièce."""
    k = 0
    for sx in ('x0', 'x1'):
        for sy in ('y0', 'y1'):
            if (sx, sy) in skip:
                continue
            u = r.face(sy) + r.inward(sy) * d
            v = r.face(sx) + r.inward(sx) * d
            if r.clear(sx, u, 0.4) and r.clear(sy, v, 0.4):
                P_ext.potted_plant(m, v, u, r.z, kinds[k % len(kinds)], s=s)
                k += 1


# ---------------------------------------------------------------- rez-de-chaussée et étages
def classroom(m, r, front):
    """Salle de cours : tableau et estrade contre le mur `front` ('y0' ou 'y1', côté couloir), élèves face au tableau."""
    sg = r.inward(front)
    back = 'y1' if front == 'y0' else 'y0'
    yf = r.face(front)
    rf = r.rot(front)
    bx = r.cx
    F.blackboard(m, bx, yf, r.z, rot=rf, w=7.0, h=1.9)
    m.box((bx - 4.2, min(yf, yf + sg * 2.55), r.z), (bx + 4.2, max(yf, yf + sg * 2.55), r.z + 0.22), W, bevel=0.02)
    F.desk(m, bx, yf + sg * 2.0, r.z + 0.22, rot=rf, w=1.8, d=0.8)
    F.chair(m, bx, yf + sg * 1.3, r.z + 0.22, rot=rf + 180)
    D.ikebana(m, bx + 0.6, yf + sg * 2.0, r.z + 0.22 + 0.74, s=0.45)
    nx = max(4, min(7, int((r.x1 - r.x0 - 2.8) / 2.6) + 1))
    for i in range(nx):
        xx = r.x0 + 1.4 + i * (r.x1 - r.x0 - 2.8) / (nx - 1)
        for j in range(9):
            yy = yf + sg * (5.8 + j * 2.6)
            if sg * (r.face(back) - yy) < 4.3:
                continue
            F.desk(m, xx, yy, r.z, rot=rf, book=(i + j) % 3 == 0)
            F.chair(m, xx, yy + sg * 0.6, r.z, rot=rf)
    # mur du fond : étagères et commodes entre les portes
    for k, u in enumerate(r.along(back, 2.0, 2.3, tall=True)):
        if k >= 6:
            break
        p = r.at(back, u, 0.2)
        if k % 3 == 2:
            q = r.at(back, u, 0.0)
            D.tansu(m, q[0], q[1], r.z, r.rot(back), w=1.6, h=0.85, seed=k)
        else:
            F.shelf(m, p[0], p[1], r.z, rot=r.rot(back), kind='books' if k % 3 == 0 else 'scrolls', seed=k + int(abs(r.y0)))
    # mur du couloir : horloge et autel de part et d'autre du tableau
    r.hang(m, front, [CLOCK], a0=bx + 4.3, a1=bx + 6.0)
    r.hang(m, front, [KAMIDANA], a0=bx - 6.6, a1=bx - 4.3)
    # mur latéral : panneau d'affichage, peintures, rouleaux
    for sd in ('x0', 'x1'):
        ub = r.face(back) - sg * 4.0
        if r.clear(sd, ub, 1.0):
            x, y = r.at(sd, ub, 0.0)
            F.notice_board(m, x + r.inward(sd) * 0.06, y, r.z, rot=r.rot(sd))
            ex = [(ub, 1.2)]
        else:
            ex = []
        r.hang(m, sd, [_scroll('Calligraphy'), _frame('Painting_Waves'), _scroll(), _frame('Painting_Gold', 1.4, 0.9)],
               extra=ex, gap=1.2)
    _corners(m, r, kinds=('ball', 'pine'))


def staff_room(m, r):
    cy = r.cy
    for gx in np.arange(r.x0 + 4.0, r.x1 - 3.0, 4.5):
        for s in (-1, 1):
            for k in range(2):
                yy = cy + (k - 0.5) * 1.6
                F.desk(m, gx + s * 0.45, yy, r.z, rot=0 if s > 0 else 180, w=1.4, d=0.9, book=(k + s) % 2 == 0)
                F.chair(m, gx + s * 1.25, yy, r.z, rot=0 if s > 0 else 180)
    ext = 'y0' if r.hall == 'y1' else 'y1'
    for k, u in enumerate(r.along(ext, 2.0, 2.2, tall=True)):
        x, y = r.at(ext, u, 0.2)
        F.shelf(m, x, y, r.z, rot=r.rot(ext), w=2.0, kind='books' if k % 2 else 'scrolls', seed=k)
    x, y = r.at('x0', cy, 0.06)
    if r.clear('x0', cy, 1.0):
        F.notice_board(m, x, y, r.z, rot=0)
    # mur du couloir : commodes, rouleaux, horloge ; cloison : autel et peintures
    for k, u in enumerate(r.along(r.hall, 1.4, 4.0)):
        x, y = r.at(r.hall, u, 0.0)
        D.tansu(m, x, y, r.z, r.rot(r.hall), w=1.2, h=0.9, seed=k)
        if k % 2 == 0:
            q = r.at(r.hall, u, 0.22)
            D.ikebana(m, q[0], q[1], r.z + 0.9, s=0.45)
    r.hang(m, r.hall, [CLOCK, _scroll('Calligraphy', top=2.9), _frame('Painting_Waves', 1.4, 0.8, zc=2.3)], gap=1.5)
    r.hang(m, 'x1', [KAMIDANA, _frame('Painting_Gold'), _scroll()], gap=1.4)
    # coin thé : table basse, brasero
    F.low_table(m, r.x1 - 2.5, r.y0 + 2.5 if r.hall == 'y1' else r.y1 - 2.5, r.z)
    D.tea_set(m, r.x1 - 2.5, r.y0 + 2.5 if r.hall == 'y1' else r.y1 - 2.5, r.z + 0.36)
    D.hibachi(m, r.x1 - 4.2, r.y0 + 2.5 if r.hall == 'y1' else r.y1 - 2.5, r.z)
    _corners(m, r)


def laboratory(m, r):
    cy = r.cy
    for i, x in enumerate(np.arange(r.x0 + 4.0, r.x1 - 3.0, 5.5)):
        F.lab_table(m, x, cy, r.z, rot=90, L=4.0, seed=i)
    for k, u in enumerate(r.along(r.hall, 1.8, 2.4)):
        x, y = r.at(r.hall, u, 0.2)
        F.shelf(m, x, y, r.z, rot=r.rot(r.hall), kind='jars', seed=k)
    # tableau sur la cloison, décalé de la porte
    bu = [u for u in (cy + 7.0, cy - 7.0) if r.clear('x0', u, 2.8)]
    if bu:
        F.blackboard(m, r.face('x0'), bu[0], r.z, rot=0, w=5.0)
        r.hang(m, 'x0', [_frame('Painting_Waves', 1.2, 0.9), _scroll()], extra=[(bu[0], 2.8)], gap=1.2)
    ext = 'y1' if r.hall == 'y0' else 'y0'
    for k, u in enumerate(r.along(ext, 1.2, 3.5)):
        x, y = r.at(ext, u, 0.0)
        D.tansu(m, x, y, r.z, r.rot(ext), w=1.2, h=0.85, seed=20 + k)
    _corners(m, r, kinds=('bamboo',))


def principal_office(m, r):
    """Bureau du directeur : tatamis, estrade, grand bureau, tokonoma, paravent, sabres, poupées maudites."""
    cy = r.cy
    F.tatami_floor(m, r.x0, r.x1, r.y0, r.y1, r.z)
    zt = r.z + 0.05
    zj = zt + 0.18
    # la cloison x0 porte une porte en son milieu : estrade et bureau d'un côté, tokonoma de l'autre
    dy = 6.0
    yd = r.cy - dy if r.clear('x0', r.cy - dy, 2.0) else r.cy + dy
    ea, eb = (r.y0, r.cy - 1.8) if yd < r.cy else (r.cy + 1.8, r.y1)
    m.box((r.x0, ea, zt), (r.x0 + 5.0, eb, zj), 'Wood_Floor')
    F.desk(m, r.x0 + 2.6, yd, zj, rot=0, w=3.0, d=1.2, h=0.8)
    m.box((r.x0 + 1.2, yd - 0.45, zj), (r.x0 + 1.9, yd + 0.45, zj + 0.5), 'Cloth_Indigo', bevel=0.05)
    m.box((r.x0 + 1.2, yd - 0.45, zj + 0.5), (r.x0 + 1.35, yd + 0.45, zj + 1.5), 'Cloth_Indigo', bevel=0.04)
    D.tea_set(m, r.x0 + 2.6, yd + 0.9, zj + 0.8, rot=0)
    D.kakejiku(m, r.face('x0'), yd, zj, 0.0, w=0.9, h=2.0, mat='Calligraphy', top=3.0)
    for s in (-1, 1):
        D.floor_vase(m, r.x0 + 0.5, yd + s * 1.8, zj, s=0.9)
    yt = 2 * cy - yd
    D.tokonoma(m, r.face('x0'), yt, zt, 0.0, w=2.4, mat='Scroll_Ink')
    D.byobu(m, r.x0 + 5.6, yd - 3.2 if yd < cy else yd + 3.2, zt, rot=0, panels=6)
    D.katana_kake(m, r.x0 + 4.0, yt + 2.6 if yt > cy else yt - 2.6, zt, rot=0)
    for k, u in enumerate(r.along(r.hall, 1.8, 2.3, a0=r.x0 + 5.4)):
        x, y = r.at(r.hall, u, 0.2)
        F.shelf(m, x, y, zt, rot=r.rot(r.hall), kind='dolls', seed=30 + k)
    F.low_table(m, r.x1 - 4.0, cy, zt)
    D.tea_set(m, r.x1 - 4.0, cy, zt + 0.36)
    D.hibachi(m, r.x1 - 5.6, cy + 1.6, zt)
    for (ax, ay) in ((r.x1 - 0.6, r.y0 + 0.6), (r.x1 - 0.6, r.y1 - 0.6), (r.x0 + 5.6, r.y0 + 0.6)):
        F.andon(m, ax, ay, zt)
    ext = 'y0' if r.hall == 'y1' else 'y1'
    r.hang(m, ext, [_frame('Painting_Gold', 2.0, 1.2, zc=2.0), _scroll('Scroll_Ink')], gap=1.5, a0=r.x0 + 5.5)
    for k, u in enumerate(r.along(ext, 1.2, 4.0, a0=r.x0 + 6.0)):
        x, y = r.at(ext, u, 0.0)
        D.tansu(m, x, y, zt, r.rot(ext), w=1.2, h=0.8, seed=40 + k)


def infirmary(m, r):
    yb = r.hall                                         # lits contre le mur du couloir, entre les portes
    for k, u in enumerate(r.along(yb, 1.4, 3.2, a0=r.x0 + 1.2, a1=r.x1 - 4.0)):
        x, y = r.at(yb, u, 1.1)
        F.bed(m, x, y, r.z, rot=90)
        if r.clear(yb, u + 1.5, 0.9):
            q = r.at(yb, u + 1.5, 1.3)
            F.screen(m, q[0], q[1], r.z, rot=0)
        w = r.at(yb, u, 0.05)
        if k % 2 == 0:
            D.framed(m, w[0], w[1], r.z, r.rot(yb), w=0.9, h=0.6, mat='Painting_Waves', zc=1.6)
    ext = 'y1' if r.hall == 'y0' else 'y0'
    yd = r.at(ext, 0, 1.6)[1]
    F.desk(m, r.x1 - 2.0, yd, r.z, w=1.6, d=0.8, book=True)
    F.chair(m, r.x1 - 1.3, yd, r.z, rot=180)
    for k, u in enumerate(r.along('x1', 2.0, 2.2, a0=r.y0 + 0.5, a1=r.y0 + 7.5)):
        x, y = r.at('x1', u, 0.25)
        F.shelf(m, x, y, r.z, rot=180, kind='jars', seed=10 + k)
    xt = [u for u in np.arange(r.cx - 6.0, r.x0 + 2.0, -1.0) if r.clear(ext, u, 3.0)]
    if xt:
        F.long_table(m, xt[0], r.at(ext, 0, 1.7)[1], r.z, L=4.0, wd=1.0, rot=90, chairs=False)
    r.hang(m, 'x1', [CLOCK, _scroll('Calligraphy')], a0=r.y0 + 8.0, gap=1.5)
    for k, u in enumerate(r.along(ext, 1.2, 5.0, a0=r.x0 + 1.0, a1=r.cx - 8.0)):
        x, y = r.at(ext, u, 0.0)
        D.tansu(m, x, y, r.z, r.rot(ext), w=1.2, h=0.85, seed=60 + k)
    _corners(m, r, kinds=('ball', 'bamboo'))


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


def archives_room(m, r, kind_mod=3):
    archives(m, r.x0, r.x1, r.y0, r.y1, r.z, kind_mod=kind_mod)
    # écritoires et lanternes de lecture dans les allées latérales, rouleaux aux murs
    for sd in ('x0', 'x1'):
        for k, u in enumerate(r.along(sd, 1.0, 5.0, a0=r.y0 + 1.5, a1=r.y1 - 1.5)):
            x, y = r.at(sd, u, 0.9)
            D.scroll_table(m, x, y, r.z, rot=r.rot(sd))
            D.zabuton(m, x + r.inward(sd) * 0.6, y, r.z)
        r.hang(m, sd, [_scroll('Calligraphy'), _scroll('Scroll_Ink')], gap=1.6)
    _corners(m, r, kinds=('bamboo',))


def dolls_room(m, r):
    for sd in ('y0', 'y1'):
        for k, u in enumerate(r.along(sd, 1.8, 2.4, tall=(sd != r.hall))):
            x, y = r.at(sd, u, 0.2)
            F.shelf(m, x, y, r.z, rot=r.rot(sd), kind='dolls', seed=50 + k + (30 if sd == 'y1' else 0))
    F.long_table(m, r.cx, r.cy + 2.5, r.z, L=10.0, wd=1.6, rot=90, chairs=False)
    for i in range(6):
        F.chair(m, r.cx - 4 + i * 1.6, r.cy + 1.3, r.z, rot=90)
    r.hang(m, 'x1', [_scroll('Scroll_Ink'), KAMIDANA, _scroll('Calligraphy')], gap=1.5)
    r.hang(m, 'x0', [_frame('Painting_Gold', 1.4, 0.9)], gap=2.5)


def meeting_hall(m, r):
    F.long_table(m, r.cx, r.cy, r.z, L=min(24.0, r.y1 - r.y0 - 8), wd=2.0, rot=0)
    for y in np.linspace(r.y0 + 2, r.y1 - 2, 5):
        if r.clear('x1', y, 0.5):
            F.andon(m, r.x1 - 0.5, y, r.z)
    # bout de table : paravent doré et rouleau
    D.byobu(m, r.x0 + 0.25, r.cy - 7.5 if r.clear('x0', r.cy - 7.5, 2.0) else r.cy + 7.5, r.z, rot=0, panels=6)
    r.hang(m, r.hall, [_frame('Painting_Waves', 2.2, 1.2, zc=2.0), _banner('Calligraphy', top=3.4, h=2.3),
                       _frame('Painting_Gold', 2.2, 1.2, zc=2.0)], gap=1.2)
    ext = 'y1' if r.hall == 'y0' else 'y0'
    for k, u in enumerate(r.along(ext, 1.2, 4.5)):
        x, y = r.at(ext, u, 0.0)
        D.tansu(m, x, y, r.z, r.rot(ext), w=1.2, h=0.85, seed=70 + k)
    _corners(m, r, kinds=('pine',), s=1.0)


def dojo(m, r):
    F.tatami_floor(m, r.x0 + 1.0, r.x1 - 1.0, r.y0 + 2.0, r.y1 - 2.0, r.z)
    for y in np.arange(r.y0 + 3.0, r.y1 - 3.0, 6.0):
        if r.clear('x1', y, 1.8):
            F.weapon_rack(m, r.x1 - 0.5, y, r.z, rot=180, L=3.0)
    for sd in ('y0', 'y1'):
        for u in r.along(sd, 0.4, 2.5, a0=r.x0 + 1.5, a1=r.x1 - 1.0):
            x, y = r.at(sd, u, 0.6)
            F.makiwara(m, x, y, r.z)
    # kamiza (mur x0) : autel, bannières, sabres
    r.hang(m, 'x0', [_banner('Calligraphy', h=2.4, top=3.5), KAMIDANA, _banner('Scroll_Ink', h=2.4, top=3.5)], gap=1.0,
           a0=r.cy - 5.0, a1=r.cy + 5.0)
    D.katana_kake(m, r.x0 + 0.5, r.cy, r.z, rot=0)


def meditation(m, r):
    for i, x in enumerate(np.arange(r.x0 + 3.0, r.x1 - 2.0, 5.0)):
        F.low_table(m, x, r.cy + 2.5, r.z, rot=0)
        D.tea_set(m, x, r.cy + 2.5, r.z + 0.36) if i % 2 == 0 else D.ikebana(m, x, r.cy + 2.5, r.z + 0.36, s=0.5)
    for x in np.arange(r.x0 + 2.0, r.x1 - 1.0, 6.0):
        for sd in ('y0', 'y1'):
            if r.clear(sd, x, 0.4):
                p = r.at(sd, x, 0.2)
                F.andon(m, p[0], p[1], r.z)
    # rangée de zabuton face à la cloison, tokonoma
    for x in np.arange(r.x0 + 2.0, r.x1 - 2.0, 1.2):
        D.zabuton(m, x, r.cy - 3.0, r.z)
    sd = 'x1'
    D.tokonoma(m, r.face(sd), r.cy + 5.0 if r.clear(sd, r.cy + 5.0, 1.6) else r.cy - 5.0, r.z, 180.0, w=2.4)
    r.hang(m, r.hall, [_scroll('Scroll_Ink'), _scroll('Calligraphy')], gap=2.0)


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


def training_room(m, r):
    for y in np.arange(r.y0 + 3.0, r.y1 - 3.0, 8.0):
        for dy in (0.0, 2.5):
            if r.clear('x0', y + dy, 0.4):
                F.makiwara(m, r.x0 + 1.2, y + dy, r.z)
        if r.clear('x1', y + 1.2, 1.6):
            F.weapon_rack(m, r.x1 - 0.5, y + 1.2, r.z, rot=180, L=3.0)
    r.hang(m, 'x0', [_banner('Calligraphy', h=2.4, top=3.5)], gap=3.0)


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
