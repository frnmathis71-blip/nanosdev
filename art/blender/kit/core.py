"""Noyau de génération : accumule des solides fermés (numpy) puis crée UN maillage Blender.

Conventions
-----------
* On décrit tout en coordonnées UNREAL, en mètres : +X = Nord, +Y = Est, +Z = Haut.
  La conversion vers Blender (Y inversé) est faite à la création du maillage, si bien
  qu'après export FBX / import Unreal, le nord du modèle pointe vers +X d'Unreal.
* Pivot de chaque modèle : centre de l'emprise, au niveau du sol (Z = 0).
* Chaque primitive est un solide FERMÉ (aucune arête ouverte) : murs, toits, marches,
  planches… Le contrôle `check()` le vérifie et contrôle aussi que rien ne flotte.
* Les UV sont en mètres / taille de répétition du matériau : densité de texture constante
  sur tous les modèles. Le fil du bois suit toujours la plus grande dimension de la pièce.
"""
import math
import numpy as np

from . import textures as _tex

TILE = {k: v[1] for k, v in _tex.MATERIALS.items()}
TILE['Collision'] = 1.0


# ------------------------------------------------------------------ transformations
def T(x=0.0, y=0.0, z=0.0):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def Rz(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    m[0, 0], m[0, 1], m[1, 0], m[1, 1] = c, -s, s, c
    return m


def Rx(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    m[1, 1], m[1, 2], m[2, 1], m[2, 2] = c, -s, s, c
    return m


def Ry(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
    return m


def S(x, y=None, z=None):
    m = np.eye(4)
    m[0, 0], m[1, 1], m[2, 2] = x, (x if y is None else y), (x if z is None else z)
    return m


def chain(*ms):
    r = np.eye(4)
    for m in ms:
        r = r @ m
    return r


def apply(M, v):
    v = np.asarray(v, float)
    return v @ M[:3, :3].T + M[:3, 3]


# ------------------------------------------------------------------ outils 2D
def triangulate(poly):
    """Découpe en oreilles d'un polygone simple (liste de (x, y), sens quelconque)."""
    pts = [tuple(p) for p in poly]
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    idx = list(range(n)) if area > 0 else list(range(n))[::-1]
    tris = []

    def inside(p, a, b, c):
        def cr(o, u, v):
            return (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0])
        return cr(a, b, p) > 1e-12 and cr(b, c, p) > 1e-12 and cr(c, a, p) > 1e-12

    guard = 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        found = False
        for relax in (False, True):
            for k in range(len(idx)):
                i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
                a, b, c = pts[i0], pts[i1], pts[i2]
                cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                if cr <= 1e-12 and not (relax and cr > -1e-9):
                    continue
                if any(inside(pts[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                    continue
                tris.append((i0, i1, i2))
                idx.pop(k)
                found = True
                break
            if found:
                break
        if not found:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def rect_minus(x0, x1, y0, y1, holes):
    """Rectangle moins des trous rectangulaires -> liste de rectangles (x0,x1,y0,y1)."""
    holes = [h for h in holes if h[1] > x0 and h[0] < x1 and h[3] > y0 and h[2] < y1]
    xs = sorted({x0, x1, *[min(max(h[0], x0), x1) for h in holes], *[min(max(h[1], x0), x1) for h in holes]})
    ys = sorted({y0, y1, *[min(max(h[2], y0), y1) for h in holes], *[min(max(h[3], y0), y1) for h in holes]})
    rows = []
    for j in range(len(ys) - 1):
        cy = (ys[j] + ys[j + 1]) / 2
        runs, start = [], None
        for i in range(len(xs) - 1):
            cx = (xs[i] + xs[i + 1]) / 2
            full = not any(h[0] < cx < h[1] and h[2] < cy < h[3] for h in holes)
            if full and start is None:
                start = i
            if not full and start is not None:
                runs.append((xs[start], xs[i]))
                start = None
        if start is not None:
            runs.append((xs[start], xs[-1]))
        rows.append(runs)
    out, open_ = [], {}
    for j, runs in enumerate(rows):
        nxt = {}
        for r in runs:
            if r in open_:
                nxt[r] = open_.pop(r)
            else:
                nxt[r] = ys[j]
        for r, ystart in open_.items():
            out.append((r[0], r[1], ystart, ys[j]))
        open_ = nxt
    for r, ystart in open_.items():
        out.append((r[0], r[1], ystart, ys[-1]))
    return out


def check(mesh, ground=0.0, tol=0.03, free_tags=('free',)):
    """Contrôle qualité. Renvoie un dict :
    open_shells : primitives qui ne sont pas des solides fermés (arête non partagée 2 fois)
    floating    : primitives sans contact (même indirect) avec le sol
    """
    bad = []
    for k, faces in enumerate(mesh.F):
        cnt = {}
        for f in faces:
            for a, b in zip(f, f[1:] + f[:1]):
                e = (a, b) if a < b else (b, a)
                cnt[e] = cnt.get(e, 0) + 1
        if any(c != 2 for c in cnt.values()):
            bad.append(k)
    n = len(mesh.V)
    mn = np.array([v.min(0) for v in mesh.V])
    mx = np.array([v.max(0) for v in mesh.V])
    grounded = (mn[:, 2] <= ground + tol) | np.array([t in free_tags for t in mesh.tags])
    # graphe de contact par boîtes englobantes (balayage sur x)
    order = np.argsort(mn[:, 0])
    adj = [[] for _ in range(n)]
    for a_i, a in enumerate(order):
        ax1 = mx[a, 0] + tol
        for b in order[a_i + 1:]:
            if mn[b, 0] > ax1:
                break
            if np.all(mn[b] <= mx[a] + tol) and np.all(mn[a] <= mx[b] + tol):
                adj[a].append(b)
                adj[b].append(a)
    seen = set(np.nonzero(grounded)[0].tolist())
    stack = list(seen)
    while stack:
        a = stack.pop()
        for b in adj[a]:
            if b not in seen:
                seen.add(b)
                stack.append(b)
    floating = [k for k in range(n) if k not in seen]
    return dict(open_shells=bad, floating=floating)


# ------------------------------------------------------------------ maillage
class Mesh:
    def __init__(self, name):
        self.name = name
        self.V = []        # liste de tableaux (n,3)
        self.F = []        # liste de listes de faces (indices locaux)
        self.UV = []       # liste de listes d'UV par face (liste de (u,v))
        self.M = []        # matériau de chaque primitive
        self.col = []      # sommets des enveloppes convexes de collision (UCX)
        self.tags = []     # étiquette libre (pour le contrôle "flottant")
        self.sockets = []  # points d'intérêt (nom, position)
        self.doors = []    # ouvertures de portes (pose des vantaux coulissants)

    # -------------------------------------------------------------- bas niveau
    def add(self, verts, faces, mat, M=None, uvmode='box', grain=None, tag='', col=False):
        v = np.asarray(verts, float)
        tile = TILE.get(mat, 2.0)
        uvs = []
        loc = v
        if grain is None:
            ext = loc.max(0) - loc.min(0)
            grain = int(np.argmax(ext))
        for f in faces:
            p = loc[list(f)]
            if uvmode == 'box':
                nrm = np.cross(p[1] - p[0], p[2] - p[0])
                if len(f) > 3:
                    nrm = nrm + np.cross(p[2] - p[0], p[3] - p[0])
                ax = int(np.argmax(np.abs(nrm)))
                others = [a for a in (0, 1, 2) if a != ax]
                if grain in others:
                    ua = grain
                    va = others[0] if others[1] == grain else others[1]
                else:
                    ua, va = others
                uvs.append([(q[ua] / tile, q[va] / tile) for q in p])
            else:  # uvmode = fonction(f_points) -> liste d'uv
                uvs.append(uvmode(p, tile))
        if M is not None:
            v = apply(M, v)
        self.V.append(v)
        self.F.append([tuple(f) for f in faces])
        self.UV.append(uvs)
        self.M.append(mat)
        self.tags.append(tag)
        if col:
            self.col.append(v.copy())
        return len(self.V) - 1

    def collision_box(self, center, size, M=None):
        """Volume de collision seul (UCX), invisible."""
        cx, cy, cz = center
        sx, sy, sz = (s / 2 for s in size)
        v = np.array([[cx + a * sx, cy + b * sy, cz + c * sz] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)])
        if M is not None:
            v = apply(M, v)
        self.col.append(v)

    def collision_hull(self, pts, M=None):
        v = np.asarray(pts, float)
        if M is not None:
            v = apply(M, v)
        self.col.append(v)

    # -------------------------------------------------------------- primitives fermées
    def box(self, mn, mx, mat, M=None, bevel=0.0, col=False, tag='', grain=None):
        mn = np.asarray(mn, float)
        mx = np.asarray(mx, float)
        size = mx - mn
        if np.any(size <= 1e-5):
            return None
        b = min(bevel, float(size.min()) * 0.3)
        c = (mn + mx) / 2
        h = size / 2
        if b <= 1e-4:
            v = [(c[0] + sx * h[0], c[1] + sy * h[1], c[2] + sz * h[2])
                 for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        else:
            v, f = _chamfer_box(c, h, b)
        if grain is None:
            grain = int(np.argmax(size))
        return self.add(v, f, mat, M, grain=grain, tag=tag, col=col)

    def boxc(self, center, size, mat, **kw):
        c = np.asarray(center, float)
        s = np.asarray(size, float) / 2
        return self.box(c - s, c + s, mat, **kw)

    def beam(self, p0, p1, w, h, mat, up=(0, 0, 1), bevel=0.01, col=False, tag='', ext=0.0):
        """Poutre de section w×h entre deux points (orientée librement)."""
        p0 = np.asarray(p0, float)
        p1 = np.asarray(p1, float)
        d = p1 - p0
        L = np.linalg.norm(d)
        if L < 1e-6:
            return None
        x = d / L
        upv = np.asarray(up, float)
        if abs(np.dot(upv, x)) > 0.99:
            upv = np.array([1.0, 0, 0]) if abs(x[0]) < 0.9 else np.array([0, 1.0, 0])
        y = np.cross(upv, x)
        y /= np.linalg.norm(y)
        z = np.cross(x, y)
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2] = x, y, z
        M[:3, 3] = p0
        return self.box((-ext, -w / 2, -h / 2), (L + ext, w / 2, h / 2), mat, M=M, bevel=bevel, col=col, tag=tag, grain=0)

    def cyl(self, p0, p1, r, mat, seg=12, r1=None, col=False, tag='', cap=True):
        p0 = np.asarray(p0, float)
        p1 = np.asarray(p1, float)
        d = p1 - p0
        L = np.linalg.norm(d)
        if L < 1e-6:
            return None
        z = d / L
        a = np.array([1.0, 0, 0]) if abs(z[0]) < 0.9 else np.array([0, 1.0, 0])
        x = np.cross(a, z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        r1 = r if r1 is None else r1
        v = []
        for i in range(seg):
            t = 2 * math.pi * i / seg
            v.append(p0 + r * (math.cos(t) * x + math.sin(t) * y))
        for i in range(seg):
            t = 2 * math.pi * i / seg
            v.append(p1 + r1 * (math.cos(t) * x + math.sin(t) * y))
        v.append(p0)
        v.append(p1)
        f = []
        for i in range(seg):
            j = (i + 1) % seg
            f.append((i, j, seg + j, seg + i))
            f.append((2 * seg, j, i))
            f.append((2 * seg + 1, seg + i, seg + j))
        circ = 2 * math.pi * max(r, r1)

        def uvf(pts, tile, _p0=p0, _z=z, _x=x, _y=y):
            out = []
            for q in pts:
                rel = q - _p0
                along = np.dot(rel, _z)
                ang = math.atan2(np.dot(rel, _y), np.dot(rel, _x))
                out.append((along / tile, (ang / (2 * math.pi)) * circ / tile))
            # couture : éviter un saut d'UV sur une même face
            us = [o[1] for o in out]
            if max(us) - min(us) > circ / tile * 0.5:
                out = [(o[0], o[1] + (circ / tile if o[1] < 0 else 0)) for o in out]
            return out
        return self.add(v, f, mat, uvmode=uvf, tag=tag, col=col)

    def prism(self, poly, z0, z1, mat, M=None, col=False, tag='', grain=None):
        """Extrusion verticale d'un polygone 2D simple (concave accepté)."""
        clean = []
        for p in poly:
            p = (float(p[0]), float(p[1]))
            if not clean or abs(p[0] - clean[-1][0]) + abs(p[1] - clean[-1][1]) > 1e-5:
                clean.append(p)
        while len(clean) > 2 and abs(clean[0][0] - clean[-1][0]) + abs(clean[0][1] - clean[-1][1]) <= 1e-5:
            clean.pop()
        poly = clean
        n = len(poly)
        if n < 3:
            return None
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) / 2
        if abs(area) < 1e-6:
            return None
        v = [(p[0], p[1], z0) for p in poly] + [(p[0], p[1], z1) for p in poly]
        tris = triangulate(poly)
        f = []
        for a, b, c in tris:
            f.append((a, c, b))
            f.append((n + a, n + b, n + c))
        for i in range(n):
            j = (i + 1) % n
            f.append((i, j, n + j, n + i))
        return self.add(v, f, mat, M, tag=tag, col=col, grain=grain)

    def heightfield(self, us, vs, top, base, mat, tag='', grain=None, uvmode='box'):
        """Solide fermé à dessus détaillé et dessous plan.

        us, vs : listes croissantes de paramètres dans [0,1] (grille du dessus) ;
        top(u, v) -> xyz du dessus ; base(u, v) -> xyz du dessous (évalué sur le seul contour).
        Le dessous est un unique polygone convexe (le contour), ce qui allège beaucoup le maillage.
        """
        nu, nv = len(us), len(vs)
        v = [top(u, w) for w in vs for u in us]

        def id_(i, j):
            return j * nu + i
        f = []
        for j in range(nv - 1):
            for i in range(nu - 1):
                f.append((id_(i, j), id_(i + 1, j), id_(i + 1, j + 1), id_(i, j + 1)))
        # contour (sens : j=0 de gauche à droite, i=nu-1 montant, j=nv-1 retour, i=0 descendant)
        ring = [(i, 0) for i in range(nu - 1)] + [(nu - 1, j) for j in range(nv - 1)] + \
               [(i, nv - 1) for i in range(nu - 1, 0, -1)] + [(0, j) for j in range(nv - 1, 0, -1)]
        b0 = len(v)
        for (i, j) in ring:
            v.append(base(us[i], vs[j]))
        n = len(ring)
        for k in range(n):
            a, b = ring[k], ring[(k + 1) % n]
            f.append((id_(*b), id_(*a), b0 + k, b0 + (k + 1) % n))
        f.append(tuple(b0 + k for k in range(n - 1, -1, -1)))
        return self.add(v, f, mat, uvmode=uvmode, tag=tag, grain=grain)

    def sphere(self, c, r, mat, seg=12, rings=8, sz=1.0, tag=''):
        c = np.asarray(c, float)
        v = [c + (0, 0, -r * sz)]
        for k in range(1, rings):
            phi = -math.pi / 2 + math.pi * k / rings
            for i in range(seg):
                t = 2 * math.pi * i / seg
                v.append(c + (r * math.cos(phi) * math.cos(t), r * math.cos(phi) * math.sin(t), r * sz * math.sin(phi)))
        v.append(c + (0, 0, r * sz))
        f = []
        top = len(v) - 1
        for i in range(seg):
            j = (i + 1) % seg
            f.append((0, 1 + j, 1 + i))
            f.append((top, 1 + (rings - 2) * seg + i, 1 + (rings - 2) * seg + j))
        for k in range(rings - 2):
            for i in range(seg):
                j = (i + 1) % seg
                a = 1 + k * seg
                b = 1 + (k + 1) * seg
                f.append((a + i, a + j, b + j, b + i))
        return self.add(v, f, mat, tag=tag)

    def lathe(self, profile, c, mat, seg=16, tag='', M=None):
        """Révolution d'un profil [(r, z), ...] du bas vers le haut ; fermé par deux pôles."""
        c = np.asarray(c, float)
        prof = [(max(r, 0.0), z) for r, z in profile]
        v = [c + (0, 0, prof[0][1])]
        for r, z in prof:
            for i in range(seg):
                t = 2 * math.pi * i / seg
                v.append(c + (r * math.cos(t), r * math.sin(t), z))
        v.append(c + (0, 0, prof[-1][1]))
        f = []
        n = len(prof)
        top = len(v) - 1
        for i in range(seg):
            j = (i + 1) % seg
            f.append((0, 1 + j, 1 + i))
            f.append((top, 1 + (n - 1) * seg + i, 1 + (n - 1) * seg + j))
        for k in range(n - 1):
            for i in range(seg):
                j = (i + 1) % seg
                a = 1 + k * seg
                b = 1 + (k + 1) * seg
                f.append((a + i, a + j, b + j, b + i))
        return self.add(v, f, mat, M=M, tag=tag)

    # -------------------------------------------------------------- fusion d'un autre modèle
    def merge(self, other, M=None, col=True):
        for v, f, uv, m, t in zip(other.V, other.F, other.UV, other.M, other.tags):
            vv = apply(M, v) if M is not None else v.copy()
            self.V.append(vv)
            self.F.append(f)
            self.UV.append(uv)
            self.M.append(m)
            self.tags.append(t)
        if col:
            for c in other.col:
                self.col.append(apply(M, c) if M is not None else c.copy())

    def stats(self):
        nf = sum(len(f) for f in self.F)
        nt = sum(len(x) - 2 for f in self.F for x in f)
        return dict(shells=len(self.V), faces=nf, tris=nt, ucx=len(self.col),
                    mats=sorted(set(self.M)))

    def bounds(self):
        allv = np.vstack(self.V)
        return allv.min(0), allv.max(0)


def _chamfer_box(c, h, b):
    """Boîte chanfreinée (26 faces), solide fermé."""
    corners = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    idx = {}
    v = []
    for cs in corners:
        for k in range(3):
            p = [0.0, 0.0, 0.0]
            for a in range(3):
                p[a] = c[a] + cs[a] * (h[a] if a == k else h[a] - b)
            idx[(cs, k)] = len(v)
            v.append(tuple(p))
    f = []
    # 6 faces principales
    for k in range(3):
        for s in (-1, 1):
            cs = [cc for cc in corners if cc[k] == s]
            o = [a for a in range(3) if a != k]
            cs.sort(key=lambda cc: math.atan2(cc[o[1]], cc[o[0]]))
            f.append(tuple(idx[(cc, k)] for cc in cs))
    # 12 faces d'arête
    for k in range(3):  # arête parallèle à l'axe k
        o = [a for a in range(3) if a != k]
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                ends = []
                for sk in (-1, 1):
                    cc = [0, 0, 0]
                    cc[k], cc[o[0]], cc[o[1]] = sk, s1, s2
                    ends.append(tuple(cc))
                f.append((idx[(ends[0], o[0])], idx[(ends[1], o[0])], idx[(ends[1], o[1])], idx[(ends[0], o[1])]))
    # 8 coins
    for cc in corners:
        f.append((idx[(cc, 0)], idx[(cc, 1)], idx[(cc, 2)]))
    return v, f
