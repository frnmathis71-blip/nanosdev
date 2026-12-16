"""Génération procédurale des textures PBR (tuilables) utilisées par tous les modèles.

Aucune image externe : tout est calculé ici avec numpy + Pillow.
Pour chaque matériau on écrit 3 fichiers 1024x1024 dans art/textures/ :
  T_<Nom>_BC.png  couleur de base (sRGB)
  T_<Nom>_N.png   normal map (convention DirectX/Unreal, Y-)
  T_<Nom>_R.png   rugosité (linéaire, niveaux de gris)

Usage :  python3 art/blender/kit/textures.py   (ou importé par build_all.py)
"""
import os
import numpy as np
from PIL import Image

S = 1024
RNG = np.random.default_rng(1234)


# ---------------------------------------------------------------- bruit tuilable
def blur(a, sigma):
    """Flou gaussien périodique (FFT) : garde la texture tuilable."""
    fy = np.fft.fftfreq(a.shape[0])[:, None]
    fx = np.fft.fftfreq(a.shape[1])[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def norm01(a):
    a = a - a.min()
    m = a.max()
    return a / m if m > 0 else a


def fbm(octaves=6, base=64.0, persist=0.55, shape=(S, S), aniso=(1.0, 1.0)):
    out = np.zeros(shape)
    amp, sig, tot = 1.0, base, 0.0
    for _ in range(octaves):
        n = RNG.standard_normal(shape)
        if aniso != (1.0, 1.0):
            # bruit étiré (fibres de bois) : flou différent par axe
            fy = np.fft.fftfreq(shape[0])[:, None]
            fx = np.fft.fftfreq(shape[1])[None, :]
            g = np.exp(-2 * np.pi ** 2 * ((sig * aniso[0] * fx) ** 2 + (sig * aniso[1] * fy) ** 2))
            n = np.real(np.fft.ifft2(np.fft.fft2(n) * g))
        else:
            n = blur(n, sig)
        n = n / (n.std() + 1e-9)
        out += amp * n
        tot += amp
        amp *= persist
        sig /= 2.0
        if sig < 0.6:
            break
    return norm01(out / tot)


def grid_uv():
    y, x = np.mgrid[0:S, 0:S] / S
    return x, y


def voronoi_cells(n, seed=0, aspect=(1.0, 1.0)):
    """Cellules de Voronoï tuilables : renvoie (id, d1, d2) par pixel."""
    r = np.random.default_rng(seed)
    pts = r.random((n, 2))
    x, y = grid_uv()
    d1 = np.full((S, S), 9.0)
    d2 = np.full((S, S), 9.0)
    cid = np.zeros((S, S), int)
    for i, (px, py) in enumerate(pts):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                dx = (x - px - ox) * aspect[0]
                dy = (y - py - oy) * aspect[1]
                d = np.sqrt(dx * dx + dy * dy)
                closer = d < d1
                d2 = np.where(closer, d1, np.minimum(d2, d))
                cid = np.where(closer, i, cid)
                d1 = np.where(closer, d, d1)
    return cid, d1, d2


def lerp(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 and np.ndim(a) == 1 else t
    return a + (b - a) * t


def colorize(t, c0, c1):
    c0 = np.array(c0, float) / 255
    c1 = np.array(c1, float) / 255
    return c0[None, None, :] + (c1 - c0)[None, None, :] * t[..., None]


def height_to_normal(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    n = np.dstack([-dx, dy, np.ones_like(h)])  # Y- (DirectX / Unreal)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def hex2(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def moss_mask(amount=0.35, seed_scale=90):
    m = fbm(5, seed_scale)
    return np.clip((m - (1 - amount)) / 0.12, 0, 1)


# ---------------------------------------------------------------- matériaux
def wood(base, dark, planks=0, grain=1.0, weather=0.3):
    """Bois : fibres étirées en U (le fil du bois suit l'axe U), planches optionnelles."""
    f = fbm(7, 48, 0.6, aniso=(8.0, 0.25))  # fibres longues selon x
    yy = grid_uv()[1]
    warp = fbm(4, 200, aniso=(4.0, 1.0))
    rings = np.sin((yy * 22 + warp * 3.0) * np.pi * 2)  # cernes = bandes le long du fil
    t = norm01(0.65 * f + 0.2 * rings * grain + 0.15 * fbm(5, 20, aniso=(3.0, 0.5)))
    h = 0.6 * f + 0.15 * rings
    rough = 0.62 + 0.25 * fbm(4, 40)
    if planks:
        y = grid_uv()[1]
        idx = np.floor(y * planks)
        frac = y * planks - idx
        seam = np.clip(np.minimum(frac, 1 - frac) * S / planks / 3.0, 0, 1)
        # chaque planche : teinte et décalage propres
        r = np.random.default_rng(7).random(planks)
        tone = r[idx.astype(int) % planks]
        t = np.clip(t * 0.8 + 0.25 * (tone[..., None][..., 0] - 0.5) + 0.1, 0, 1)
        h = h * seam + (seam - 1) * 0.8
        x = grid_uv()[0]
        # joints de bout de planche décalés
        off = r[idx.astype(int) % planks]
        bx = np.abs(((x + off) % 0.5) - 0.25) > 0.2485
        h = np.where(bx, h - 0.6, h)
        t = np.where(bx, t * 0.5, t)
        seam = seam * ~bx
        t = t * (0.55 + 0.45 * seam)
    col = colorize(t, dark, base)
    if weather:
        w = fbm(5, 70)
        grey = col.mean(axis=2, keepdims=True) * np.array([1.0, 0.98, 0.95])
        col = col + (grey - col) * (w[..., None] * weather)
    return col, h, rough


def plaster():
    n = fbm(7, 30, 0.6)
    blot = fbm(4, 160)
    t = 0.5 * n + 0.5 * blot
    col = colorize(t, hex2('#b9a888'), hex2('#ddd0b4'))
    # coulures sombres verticales (salissures)
    streak = fbm(5, 60, aniso=(0.15, 5.0))
    col *= (1 - 0.06 * np.clip((streak - 0.6) * 3, 0, 1))[..., None]
    h = n * 0.8 + fbm(3, 3) * 0.3
    rough = 0.88 + 0.08 * n
    return col, h, rough


def roof_slate():
    n = fbm(6, 25)
    col = colorize(n, hex2('#2c3238'), hex2('#4a535c'))
    m = moss_mask(0.25)
    col = col * (1 - m[..., None] * 0.6) + colorize(fbm(4, 8), hex2('#3e4f2c'), hex2('#5f7340')) * (m[..., None] * 0.6)
    h = n * 0.6 + m * 0.4
    rough = 0.55 + 0.3 * m + 0.1 * n
    return col, h, rough


def roof_terracotta():
    n = fbm(6, 25)
    col = colorize(n, hex2('#6e3a26'), hex2('#9c5b3e'))
    m = moss_mask(0.2)
    col = col * (1 - m[..., None] * 0.5) + colorize(fbm(4, 8), hex2('#4a5a2e'), hex2('#6b7a40')) * (m[..., None] * 0.5)
    h = n * 0.6 + m * 0.3
    rough = 0.7 + 0.2 * n
    return col, h, rough


def stone(moss=0.35, light=False):
    n = fbm(7, 40, 0.6)
    cracks = fbm(6, 12)
    cr = np.clip(1 - np.abs(cracks - 0.5) * 30, 0, 1)
    c0, c1 = (hex2('#55585a'), hex2('#8d8f8a')) if not light else (hex2('#7d7a72'), hex2('#b2aea3'))
    col = colorize(n, c0, c1) * (1 - 0.35 * cr[..., None])
    m = moss_mask(moss)
    mc = colorize(fbm(4, 6), hex2('#3d5226'), hex2('#6f8a3c'))
    col = col * (1 - m[..., None] * 0.8) + mc * (m[..., None] * 0.8)
    h = n - cr * 0.4 + m * 0.2
    rough = 0.8 + 0.15 * n
    return col, h, rough


def paving():
    """Dalles irrégulières à joints herbus (place, parvis)."""
    cid, d1, d2 = voronoi_cells(22, seed=3)
    edge = np.clip((d2 - d1) * 40, 0, 1)
    r = np.random.default_rng(5).random(64)
    tone = r[cid % 64]
    n = fbm(6, 20)
    col = colorize(np.clip(0.55 * n + 0.45 * tone, 0, 1), hex2('#6a6b67'), hex2('#a3a39b'))
    joint = colorize(fbm(4, 6), hex2('#3e4a28'), hex2('#5c6e34'))
    col = col * edge[..., None] + joint * (1 - edge[..., None])
    h = edge * (0.8 + 0.2 * n)
    rough = 0.75 + 0.2 * (1 - edge)
    return col, h, rough


def lacquer_red():
    n = fbm(6, 30)
    wear = np.clip((fbm(5, 50) - 0.68) * 6, 0, 1)
    col = colorize(n, hex2('#8f2a20'), hex2('#c44332'))
    wood_c = colorize(fbm(6, 30, aniso=(6, 0.3)), hex2('#3a2a1e'), hex2('#5b402d'))
    col = col * (1 - wear[..., None]) + wood_c * wear[..., None]
    h = n * 0.2 - wear * 0.4
    rough = 0.35 + 0.4 * wear + 0.1 * n
    return col, h, rough


def tatami():
    x, y = grid_uv()
    weave = 0.5 + 0.5 * np.sin(y * S * np.pi / 3.0)
    fib = fbm(6, 30, aniso=(5, 0.3))
    t = np.clip(0.55 * weave + 0.45 * fib, 0, 1)
    col = colorize(t, hex2('#8f8a4a'), hex2('#c9bf7a'))
    h = weave * 0.7 + fib * 0.3
    return col, h, 0.75 + 0.1 * fib


def paper():
    fib = fbm(7, 10, 0.7)
    col = colorize(fib, hex2('#e3dccb'), hex2('#f6f1e4'))
    return col, fib * 0.2, 0.9 + 0 * fib


def earth():
    n = fbm(7, 30, 0.62)
    peb = np.clip((fbm(3, 2.5) - 0.7) * 8, 0, 1)
    col = colorize(n, hex2('#8a7356'), hex2('#b49c78'))
    col = col * (1 - peb[..., None] * 0.3) + 0.3 * peb[..., None] * np.array([0.55, 0.53, 0.5])
    h = n * 0.5 + peb * 0.5
    return col, h, 0.9 + 0.05 * n


def metal_dark():
    n = fbm(6, 30)
    patina = np.clip((fbm(4, 50) - 0.6) * 4, 0, 1)
    col = colorize(n, hex2('#2a2622'), hex2('#4b433a'))
    col = col * (1 - patina[..., None] * 0.5) + np.array([0.25, 0.38, 0.33]) * patina[..., None] * 0.5
    return col, n * 0.3, 0.45 + 0.3 * patina


def cloth_indigo():
    x, y = grid_uv()
    w = 0.5 + 0.25 * np.sin(x * S * np.pi / 2) + 0.25 * np.sin(y * S * np.pi / 2)
    n = fbm(5, 40)
    col = colorize(np.clip(0.4 * w + 0.6 * n, 0, 1), hex2('#18264a'), hex2('#2d4478'))
    return col, w * 0.4, 0.9 + 0 * n


def rope():
    x, y = grid_uv()
    tw = 0.5 + 0.5 * np.sin((x * 24 + y * 24) * np.pi * 2)
    n = fbm(5, 10)
    col = colorize(np.clip(0.6 * tw + 0.4 * n, 0, 1), hex2('#8a7448'), hex2('#c4ab78'))
    return col, tw, 0.9 + 0 * n


def blackboard():
    n = fbm(6, 60)
    smudge = fbm(5, 120)
    col = colorize(np.clip(0.4 * n + 0.6 * smudge, 0, 1), hex2('#1f3a30'), hex2('#33564a'))
    return col, n * 0.1, 0.85 + 0 * n


def ceramic():
    n = fbm(5, 50)
    col = colorize(n, hex2('#4a2e1e'), hex2('#7a4e32'))
    return col, n * 0.2, 0.3 + 0.2 * n


def chalk():
    n = fbm(5, 8)
    col = colorize(n, hex2('#d8d4c8'), hex2('#f2efe6'))
    return col, n * 0.3, 0.95 + 0 * n


def canvas():
    x, y = grid_uv()
    w = 0.5 + 0.25 * np.sin(x * S * np.pi / 2.5) + 0.25 * np.sin(y * S * np.pi / 2.5)
    n = fbm(6, 40)
    stain = fbm(4, 120)
    col = colorize(np.clip(0.3 * w + 0.4 * n + 0.3 * stain, 0, 1), hex2('#a89878'), hex2('#d8cba8'))
    return col, w * 0.5, 0.92 + 0 * n


def roof_pan(base_fn, rows=12):
    """Tuiles plates vues par rangées (pour les grands toits à couvre-joints en relief)."""
    col, h, r = base_fn()
    y = grid_uv()[1]
    frac = (y * rows) % 1.0
    step = (1 - frac)
    col = col * (0.78 + 0.22 * frac)[..., None]
    return col, h * 0.4 + step * 1.2, r


def bark():
    f = fbm(7, 30, 0.6, aniso=(0.3, 5.0))
    col = colorize(f, hex2('#3a2c22'), hex2('#6e5845'))
    return col, f, 0.9 + 0 * f


# ---------------------------------------------------------------- images peintes (non tuilées, UV 0..1)
def _h(c):
    return np.array(hex2(c), float)


def _paper_bg(tone='#e8dfc8'):
    fib = fbm(6, 8, 0.7)
    return colorize(fib, _h(tone) * 0.94, _h(tone)), fib


def _paint(col, mask, color, alpha=1.0):
    m = np.clip(mask, 0, 1)[..., None] * alpha
    return col * (1 - m) + (np.asarray(color, float) / 255)[None, None, :] * m


def _stroke_mask(rng, n, w0, w1, curv=0.3, box=(0.0, 0.0, 1.0, 1.0)):
    """Coups de pinceau : polylignes épaisses à bord irrégulier."""
    from PIL import ImageDraw
    img = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    for _ in range(n):
        px, py = x0 + rng.random() * (x1 - x0), y0 + rng.random() * (y1 - y0)
        ang = rng.uniform(0, 2 * np.pi)
        L = rng.uniform(0.06, 0.2)
        w = rng.uniform(w0, w1)
        pts = []
        for k in range(8):
            t = k / 7
            ang += rng.normal(0, curv)
            pts.append(((px + np.cos(ang) * L * t) * S, (py + np.sin(ang) * L * t) * S))
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            d.line([a, b], fill=255, width=max(1, int(w * S * (1.0 - 0.6 * k / 7))))
    m = np.asarray(img, float) / 255
    return np.clip(blur(m, 1.2) * 1.3, 0, 1)


def scroll_ink():
    """Rouleau suspendu (kakejiku) : montagnes au lavis, pins, sceau rouge, montage de soie."""
    rng = np.random.default_rng(11)
    col, fib = _paper_bg('#e9e0c8')
    x, y = grid_uv()
    for k, (base, amp, tone) in enumerate(((0.38, 0.10, 0.55), (0.55, 0.08, 0.38), (0.72, 0.06, 0.22))):
        ridge = base - amp * np.abs(np.sin(x * (3 + k) * np.pi + k)) - 0.06 * (fbm(5, 40 + 10 * k, 0.5)[0][None, :] - 0.5)
        mask = (y > ridge) * np.clip(1 - (y - ridge) * (3 + k), 0, 1)
        mask = mask * (0.6 + 0.4 * fbm(5, 20, 0.6))
        col = _paint(col, mask, _h('#1d1d1f'), tone)
    col = _paint(col, _stroke_mask(rng, 50, 0.004, 0.01, curv=0.15, box=(0.18, 0.5, 0.4, 0.7)), _h('#202418'), 0.85)
    col = _paint(col, _stroke_mask(rng, 6, 0.008, 0.014, curv=0.1, box=(0.8, 0.1, 0.86, 0.35)), _h('#141414'), 0.95)
    seal = (np.abs(x - 0.84) < 0.035) & (np.abs(y - 0.46) < 0.035)
    col = _paint(col, seal * 1.0, _h('#a3271f'), 0.9)
    silk = fbm(4, 6, 0.5)
    for (a, b) in ((0.0, 0.07), (0.93, 1.0)):
        band = (y >= a) & (y <= b)
        col = np.where(band[..., None], colorize(silk, _h('#2f4a46'), _h('#3f5f59')), col)
    edge = (x < 0.03) | (x > 0.97)
    col = np.where(edge[..., None], colorize(silk, _h('#2f4a46'), _h('#3f5f59')), col)
    return col, fib * 0.2, 0.85 + 0 * fib


def painting_waves():
    """Peinture horizontale : grandes vagues stylisées, écume, mont lointain."""
    rng = np.random.default_rng(5)
    col, fib = _paper_bg('#efe6cf')
    x, y = grid_uv()
    col = _paint(col, (np.abs(x - 0.7) * 1.2 + (y - 0.55) * -1.6 < 0.1) * (y < 0.55) * 1.0, _h('#8a96a3'), 0.7)
    for k in range(7):
        ph = rng.uniform(0, 6)
        yy = 0.45 + k * 0.08
        crest = yy + 0.04 * np.sin(x * (6 + k) * np.pi + ph) + 0.02 * np.sin(x * 23 + ph)
        band = (y > crest) & (y < crest + 0.09)
        col = _paint(col, band * 1.0, _h('#1f3d6b') * (0.8 + 0.05 * k), 0.95)
        foam = (np.abs(y - crest) < 0.008)
        col = _paint(col, foam * 1.0, _h('#f4f1e8'), 1.0)
    frame = (x < 0.025) | (x > 0.975) | (y < 0.04) | (y > 0.96)
    col = np.where(frame[..., None], _h('#3a2a1e') / 255, col)
    return col, fib * 0.2, 0.8 + 0 * fib


def painting_gold():
    """Paravent peint : fond de feuille d'or, nuages, pin et grues."""
    rng = np.random.default_rng(8)
    n = fbm(6, 30, 0.55)
    col = colorize(n, _h('#b8913c'), _h('#e0c36e'))
    x, y = grid_uv()
    clouds = (np.sin(x * 9 + np.sin(y * 7)) * 0.5 + 0.5) * (np.abs(y - 0.25) < 0.08)
    col = _paint(col, clouds, _h('#f2e2a6'), 0.7)
    trunk = _stroke_mask(rng, 60, 0.01, 0.03, curv=0.15, box=(0.15, 0.4, 0.35, 0.95))
    col = _paint(col, trunk, _h('#3b2a1c'), 1.0)
    needles = _stroke_mask(rng, 400, 0.004, 0.01, curv=0.6, box=(0.05, 0.3, 0.55, 0.6))
    col = _paint(col, needles, _h('#2d4a2a'), 0.95)
    for (cx, cy) in ((0.7, 0.45), (0.8, 0.6)):
        body = ((x - cx) ** 2 / 0.003 + (y - cy) ** 2 / 0.0012) < 1
        col = _paint(col, body * 1.0, _h('#f5f2ea'), 1.0)
        col = _paint(col, (((x - cx - 0.05) ** 2 + (y - cy + 0.03) ** 2) < 0.0001) * 1.0, _h('#b8241c'), 1.0)
    for k in range(1, 6):
        col = np.where((np.abs(x - k / 6) < 0.003)[..., None], col * 0.6, col)
    return col, n * 0.3, 0.45 + 0.2 * n


def calligraphy():
    """Calligraphie au pinceau (traits abstraits) sur papier, sceau rouge."""
    rng = np.random.default_rng(21)
    col, fib = _paper_bg('#ede5d0')
    for (cy) in (0.22, 0.48, 0.74):
        col = _paint(col, _stroke_mask(rng, 4, 0.03, 0.06, curv=0.25, box=(0.3, cy - 0.1, 0.7, cy + 0.08)), _h('#111111'), 0.95)
    x, y = grid_uv()
    seal = (np.abs(x - 0.72) < 0.04) & (np.abs(y - 0.9) < 0.03)
    col = _paint(col, seal * 1.0, _h('#a3271f'), 0.9)
    return col, fib * 0.2, 0.85 + 0 * fib


# ---- variantes (lot 2 bis) : assez d'images différentes pour ne jamais voir deux fois le même tableau de près
def _ellipse(x, y, cx, cy, rx, ry, ang=0.0):
    c, s_ = np.cos(ang), np.sin(ang)
    u = (x - cx) * c + (y - cy) * s_
    v = -(x - cx) * s_ + (y - cy) * c
    return ((u / rx) ** 2 + (v / ry) ** 2) < 1


def _seal(col, x, y, cx, cy, r=0.03):
    return _paint(col, ((np.abs(x - cx) < r) & (np.abs(y - cy) < r)) * 1.0, _h('#a3271f'), 0.9)


def _blossoms(col, rng, x, y, box, n, color, r0=0.008, r1=0.018):
    from PIL import ImageDraw
    img = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    for _ in range(n):
        px, py = x0 + rng.random() * (x1 - x0), y0 + rng.random() * (y1 - y0)
        r = rng.uniform(r0, r1) * S
        d.ellipse([px * S - r, py * S - r, px * S + r, py * S + r], fill=255)
    return _paint(col, blur(np.asarray(img, float) / 255, 0.8), _h(color), 0.95)


def painting_crane():
    """Soleil rouge et grues en vol sur papier crème."""
    rng = np.random.default_rng(41)
    col, fib = _paper_bg('#efe4c9')
    x, y = grid_uv()
    col = _paint(col, (((x - 0.72) ** 2 + (y - 0.3) ** 2) < 0.018) * 1.0, _h('#c8402e'), 0.9)
    for (cx, cy, a) in ((0.3, 0.45, -0.3), (0.5, 0.62, -0.2), (0.22, 0.7, -0.4)):
        col = _paint(col, _ellipse(x, y, cx, cy, 0.05, 0.014, a) * 1.0, _h('#f7f4ec'), 1.0)
        for sgn in (-1, 1):
            col = _paint(col, _ellipse(x, y, cx + 0.01, cy + sgn * 0.035, 0.035, 0.008, a + sgn * 0.9) * 1.0, _h('#1a1a1a'), 0.9)
        col = _paint(col, (((x - cx + 0.06) ** 2 + (y - cy + 0.02) ** 2) < 0.00008) * 1.0, _h('#b8241c'), 1.0)
    col = _paint(col, _stroke_mask(rng, 30, 0.003, 0.008, curv=0.2, box=(0.05, 0.85, 0.95, 0.95)), _h('#4a5a48'), 0.6)
    col = _seal(col, x, y, 0.9, 0.9, 0.025)
    return col, fib * 0.2, 0.8 + 0 * fib


def painting_fuji():
    """Montagne enneigée sur ciel rouge, bandes de nuages dorés."""
    n = fbm(5, 10, 0.6)
    x, y = grid_uv()
    col = colorize(n, _h('#d9b48a'), _h('#efd6a8'))
    col = _paint(col, np.clip((0.5 - y) * 2.0, 0, 1), _h('#c8553a'), 0.6)
    mount = y > 0.32 + np.abs(x - 0.5) * 0.9
    col = _paint(col, mount * 1.0, _h('#2e4a6b'), 1.0)
    snow = mount & (y < 0.42 + 0.03 * np.sin(x * 60))
    col = _paint(col, snow * 1.0, _h('#f3f0e8'), 1.0)
    for cy in (0.6, 0.72):
        band = (np.abs(y - cy - 0.02 * np.sin(x * 12)) < 0.025)
        col = _paint(col, band * 1.0, _h('#e3c26a'), 0.9)
    col = _paint(col, (y > 0.82) * 1.0, _h('#3d5a3a'), 0.9)
    frame = (x < 0.02) | (x > 0.98) | (y < 0.03) | (y > 0.97)
    col = np.where(frame[..., None], _h('#2a1e16') / 255, col)
    return col, n * 0.2, 0.75 + 0 * n


def painting_koi():
    """Bassin vu de dessus : carpes koï, feuilles de lotus, rides."""
    rng = np.random.default_rng(43)
    n = fbm(5, 6, 0.6)
    x, y = grid_uv()
    col = colorize(n, _h('#2c5560'), _h('#4a7d82'))
    for k in range(8):
        cx, cy, r = rng.random(), rng.random(), rng.uniform(0.04, 0.08)
        pad = ((x - cx) ** 2 + (y - cy) ** 2 < r * r) & ~((np.abs(np.arctan2(y - cy, x - cx) - 0.5) < 0.25))
        col = _paint(col, pad * 1.0, _h('#3f6b33'), 0.95)
    for (cx, cy, a, c1) in ((0.35, 0.4, 0.6, '#e2662a'), (0.6, 0.55, -0.8, '#f2efe6'), (0.5, 0.25, 2.4, '#e88a2a'), (0.72, 0.78, 1.2, '#d94a24')):
        col = _paint(col, _ellipse(x, y, cx, cy, 0.075, 0.025, a) * 1.0, _h(c1), 1.0)
        col = _paint(col, _ellipse(x, y, cx + 0.02 * np.cos(a), cy + 0.02 * np.sin(a), 0.02, 0.012, a) * 1.0, _h('#c8301e'), 0.8)
    rip = (np.abs(np.sin(np.sqrt((x - 0.2) ** 2 + (y - 0.8) ** 2) * 90)) < 0.08) * (np.sqrt((x - 0.2) ** 2 + (y - 0.8) ** 2) < 0.2)
    col = _paint(col, rip * 1.0, _h('#8fb6b4'), 0.5)
    frame = (x < 0.02) | (x > 0.98) | (y < 0.03) | (y > 0.97)
    col = np.where(frame[..., None], _h('#2a1e16') / 255, col)
    return col, n * 0.3, 0.6 + 0 * n


def painting_sakura():
    """Branche de cerisier en fleurs, pétales qui tombent."""
    rng = np.random.default_rng(44)
    col, fib = _paper_bg('#f1e8d6')
    x, y = grid_uv()
    col = _paint(col, _stroke_mask(rng, 45, 0.008, 0.022, curv=0.12, box=(0.0, 0.1, 0.7, 0.45)), _h('#3a2a20'), 1.0)
    col = _blossoms(col, rng, x, y, (0.05, 0.05, 0.75, 0.55), 160, '#e8a3b4')
    col = _blossoms(col, rng, x, y, (0.1, 0.1, 0.7, 0.5), 60, '#f6d9df', 0.005, 0.01)
    col = _blossoms(col, rng, x, y, (0.2, 0.55, 0.95, 0.95), 25, '#e8a3b4', 0.004, 0.008)
    col = _paint(col, _stroke_mask(rng, 5, 0.01, 0.016, curv=0.1, box=(0.82, 0.5, 0.88, 0.8)), _h('#141414'), 0.9)
    col = _seal(col, x, y, 0.85, 0.86, 0.022)
    return col, fib * 0.2, 0.85 + 0 * fib


def scroll_bamboo():
    """Rouleau vertical : bambous à l'encre."""
    rng = np.random.default_rng(45)
    col, fib = _paper_bg('#ebe2cb')
    x, y = grid_uv()
    for (cx, w, tone) in ((0.35, 0.03, 0.95), (0.55, 0.022, 0.6), (0.68, 0.018, 0.4)):
        stalk = (np.abs(x - cx - 0.03 * (y - 0.5)) < w / 2) & (y > 0.12) & (y < 0.93)
        node = np.abs((y * 7) % 1 - 0.5) < 0.02
        col = _paint(col, (stalk & ~node) * 1.0, _h('#1c1f1a'), tone)
        col = _paint(col, _stroke_mask(rng, 18, 0.008, 0.02, curv=0.05, box=(cx - 0.18, 0.15, cx + 0.18, 0.6)), _h('#1c2a1a'), tone)
    silk = fbm(4, 6, 0.5)
    for (a, b) in ((0.0, 0.07), (0.93, 1.0)):
        band = (y >= a) & (y <= b)
        col = np.where(band[..., None], colorize(silk, _h('#5a3b2a'), _h('#74503a')), col)
    col = _seal(col, x, y, 0.82, 0.84, 0.025)
    return col, fib * 0.2, 0.85 + 0 * fib


def scroll_plum():
    """Rouleau vertical : prunier aux fleurs rouges, poème."""
    rng = np.random.default_rng(46)
    col, fib = _paper_bg('#ece0c4')
    x, y = grid_uv()
    col = _paint(col, _stroke_mask(rng, 40, 0.008, 0.025, curv=0.25, box=(0.15, 0.35, 0.75, 0.9)), _h('#2a211b'), 1.0)
    col = _blossoms(col, rng, x, y, (0.15, 0.3, 0.8, 0.85), 70, '#b8241c', 0.008, 0.016)
    for cy in (0.12, 0.2):
        col = _paint(col, _stroke_mask(rng, 4, 0.006, 0.01, curv=0.2, box=(0.75, cy, 0.85, cy + 0.07)), _h('#111111'), 0.9)
    silk = fbm(4, 6, 0.5)
    edge = (x < 0.03) | (x > 0.97) | (y < 0.05) | (y > 0.95)
    col = np.where(edge[..., None], colorize(silk, _h('#5b2b2b'), _h('#7a3a36')), col)
    return col, fib * 0.2, 0.85 + 0 * fib


def painting_moon():
    """Nuit : pleine lune, pins en silhouette, brume."""
    rng = np.random.default_rng(47)
    n = fbm(5, 8, 0.6)
    x, y = grid_uv()
    col = colorize(n, _h('#16213a'), _h('#2a3a5c'))
    col = _paint(col, np.clip(1 - np.sqrt((x - 0.65) ** 2 + (y - 0.3) ** 2) * 4, 0, 1), _h('#6f7d99'), 0.6)
    col = _paint(col, (((x - 0.65) ** 2 + (y - 0.3) ** 2) < 0.012) * 1.0, _h('#f2ead0'), 1.0)
    col = _paint(col, np.clip((y - 0.55) * 4, 0, 1) * (0.5 + 0.5 * n), _h('#8a94a8'), 0.4)
    col = _paint(col, _stroke_mask(rng, 50, 0.01, 0.03, curv=0.15, box=(0.05, 0.45, 0.35, 0.95)), _h('#0b0f14'), 1.0)
    col = _paint(col, _stroke_mask(rng, 200, 0.004, 0.012, curv=0.6, box=(0.0, 0.35, 0.45, 0.6)), _h('#0b0f14'), 0.95)
    frame = (x < 0.02) | (x > 0.98) | (y < 0.03) | (y > 0.97)
    col = np.where(frame[..., None], _h('#1c140f') / 255, col)
    return col, n * 0.2, 0.7 + 0 * n


def painting_enso():
    """Ensō : cercle zen d'un seul coup de pinceau."""
    col, fib = _paper_bg('#eee6d2')
    x, y = grid_uv()
    r = np.sqrt((x - 0.48) ** 2 + (y - 0.48) ** 2)
    a = (np.arctan2(y - 0.48, x - 0.48) + np.pi) / (2 * np.pi)
    w = 0.012 + 0.04 * a
    ring = (np.abs(r - 0.3) < w) & (a > 0.06)
    dry = fbm(5, 60, 0.6, aniso=(1.0, 1.0)) > 0.35 + 0.3 * (1 - a)
    col = _paint(col, (ring & dry) * 1.0, _h('#121212'), 0.95)
    col = _seal(col, x, y, 0.86, 0.88, 0.028)
    return col, fib * 0.2, 0.85 + 0 * fib


def painting_autumn():
    """Érables d'automne sur fond d'or."""
    rng = np.random.default_rng(49)
    n = fbm(6, 30, 0.55)
    x, y = grid_uv()
    col = colorize(n, _h('#b38a3a'), _h('#dcc070'))
    col = _paint(col, _stroke_mask(rng, 40, 0.01, 0.03, curv=0.2, box=(0.5, 0.2, 0.95, 0.9)), _h('#3a2618'), 1.0)
    col = _blossoms(col, rng, x, y, (0.3, 0.05, 1.0, 0.6), 140, '#c23a1e', 0.01, 0.022)
    col = _blossoms(col, rng, x, y, (0.3, 0.05, 1.0, 0.6), 70, '#e07a22', 0.008, 0.018)
    col = _paint(col, ((np.abs(y - 0.8 - 0.02 * np.sin(x * 15)) < 0.03)) * 1.0, _h('#2f5f7a'), 0.85)
    for k in range(1, 4):
        col = np.where((np.abs(x - k / 4) < 0.003)[..., None], col * 0.6, col)
    return col, n * 0.3, 0.45 + 0.2 * n


def ofuda():
    """Talisman de scellement : papier, liseré rouge, glyphes à l'encre (exorcistes)."""
    rng = np.random.default_rng(50)
    col, fib = _paper_bg('#efe8d6')
    x, y = grid_uv()
    border = ((x < 0.08) | (x > 0.92) | (y < 0.05) | (y > 0.95)) & ~((x < 0.05) | (x > 0.95) | (y < 0.03) | (y > 0.97))
    col = _paint(col, border * 1.0, _h('#b02a20'), 0.95)
    for cy in (0.15, 0.32, 0.5, 0.68):
        col = _paint(col, _stroke_mask(rng, 5, 0.025, 0.05, curv=0.3, box=(0.3, cy, 0.7, cy + 0.12)), _h('#111111'), 0.95)
    col = _paint(col, (((x - 0.5) ** 2 + (y - 0.86) ** 2 < 0.006) & ((x - 0.5) ** 2 + (y - 0.86) ** 2 > 0.003)) * 1.0, _h('#b02a20'), 0.95)
    return col, fib * 0.2, 0.85 + 0 * fib


def _calligraphy_v(seed, tone, lines):
    def fn():
        rng = np.random.default_rng(seed)
        col, fib = _paper_bg(tone)
        x, y = grid_uv()
        for i, cx in enumerate(np.linspace(0.7, 0.3, lines)):
            for cy in np.arange(0.12, 0.8, 0.17):
                if rng.random() < 0.15:
                    continue
                col = _paint(col, _stroke_mask(rng, 3, 0.02, 0.04, curv=0.3, box=(cx - 0.08, cy, cx + 0.08, cy + 0.1)),
                             _h('#111111'), 0.95)
        return _seal(col, x, y, 0.22, 0.88, 0.03), fib * 0.2, 0.85 + 0 * fib
    return fn


def glass():
    """Verre clair (rendu translucide dans Unreal par M_JJK_Glass) : très légère teinte verte, quelques reflets."""
    x, y = grid_uv()
    n = fbm(4, 3, 0.5)
    col = colorize(n, _h('#a9bcb8'), _h('#c4d3cf'))
    return col, 0 * n, 0.04 + 0.04 * n


def sudare():
    """Store de bambou (sudare) : fines lattes horizontales liées par des cordelettes verticales."""
    x, y = grid_uv()
    n = fbm(5, 40, 0.5, aniso=(4.0, 0.2))
    reed = (y * 60) % 1.0
    col = colorize(n, _h('#9a8452'), _h('#c8b27a'))
    col = col * (0.72 + 0.28 * np.sin(reed * np.pi))[..., None]
    gap = reed < 0.12
    col = np.where(gap[..., None], col * 0.45, col)
    cord = np.zeros_like(x, dtype=bool)
    for cx in (0.125, 0.375, 0.625, 0.875):
        cord |= np.abs(x - cx) < 0.006
    col = np.where(cord[..., None], _h('#4a2e1e') / 255, col)
    return col, np.sin(reed * np.pi) * 0.6 + cord * 0.4, 0.7 + 0 * n


# ================================================================ nature (lot 3) : terrain, eau, écorces, feuillages
def _wrap_img(mode='L', bg=0):
    return Image.new(mode, (S, S), bg)


def _wrapped(fn):
    """Appelle fn(dx, dy) pour les 9 décalages : le dessin reste tuilable."""
    for dx in (-S, 0, S):
        for dy in (-S, 0, S):
            fn(dx, dy)


def _blades(rng, n, lmin, lmax, wmin, wmax, lean=0.4):
    """Masque de brins (herbe, aiguilles) : intensité 0..1 par brin (tuilable)."""
    from PIL import ImageDraw
    img = _wrap_img('L')
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = rng.random() * S, rng.random() * S
        L = rng.uniform(lmin, lmax) * S
        a = -np.pi / 2 + rng.normal(0, lean)
        x1, y1 = x + np.cos(a) * L, y + np.sin(a) * L
        w = max(1, int(rng.uniform(wmin, wmax) * S))
        v = int(rng.uniform(70, 255))
        _wrapped(lambda dx, dy: d.line([(x + dx, y + dy), (x1 + dx, y1 + dy)], fill=v, width=w))
    return np.asarray(img, float) / 255


def _pebbles(rng, n, rmin, rmax):
    """Galets : (masque, hauteur bombée, teinte aléatoire par galet)."""
    from PIL import ImageDraw
    hm = _wrap_img('L')
    tm = _wrap_img('L')
    dh, dt = ImageDraw.Draw(hm), ImageDraw.Draw(tm)
    for _ in range(n):
        x, y = rng.random() * S, rng.random() * S
        rx, ry = rng.uniform(rmin, rmax) * S, rng.uniform(rmin, rmax) * S * rng.uniform(0.6, 1.0)
        tone = int(rng.uniform(40, 255))
        for k in range(4):
            f = 1 - k * 0.22
            v = int(90 + 50 * k)
            _wrapped(lambda dx, dy, f=f, v=v: dh.ellipse([x + dx - rx * f, y + dy - ry * f, x + dx + rx * f, y + dy + ry * f], fill=v))
        _wrapped(lambda dx, dy: dt.ellipse([x + dx - rx, y + dy - ry, x + dx + rx, y + dy + ry], fill=tone))
    h = blur(np.asarray(hm, float) / 255, 1.5)
    return (h > 0.2).astype(float), h, np.asarray(tm, float) / 255


def ground_grass():
    rng = np.random.default_rng(101)
    base = fbm(6, 80, 0.55)
    patch = fbm(5, 220, 0.5)
    col = colorize(base, _h('#3f5a24'), _h('#6c8638'))
    dry = np.clip((patch - 0.55) * 4, 0, 1)
    col = col * (1 - dry[..., None] * 0.6) + colorize(base, _h('#7d7a3e'), _h('#a39a58')) * dry[..., None] * 0.6
    soil = np.clip((0.3 - patch) * 6, 0, 1) * (fbm(4, 20) > 0.5)
    col = col * (1 - soil[..., None]) + colorize(base, _h('#4d3b28'), _h('#6a523a')) * soil[..., None]
    b1 = _blades(rng, 9000, 0.008, 0.025, 0.0015, 0.003, 0.45)
    b2 = _blades(rng, 5000, 0.006, 0.018, 0.0012, 0.0025, 0.6)
    col = col * (1 - b1[..., None] * 0.5) + colorize(b1, _h('#5f7f2e'), _h('#9cb456')) * (b1[..., None] * 0.5)
    col = col * (1 - b2[..., None] * 0.4)
    h = b1 * 0.7 - b2 * 0.3 + base * 0.4 - soil * 0.3
    return col, h, 0.82 + 0.12 * base - 0.1 * b1


def ground_dirt():
    rng = np.random.default_rng(102)
    n = fbm(7, 60, 0.6)
    col = colorize(n, _h('#5a4632'), _h('#86694a'))
    cr = fbm(6, 30)
    crack = np.clip(1 - np.abs(cr - 0.5) * 45, 0, 1) * (fbm(4, 120) > 0.45)
    col = col * (1 - 0.35 * crack[..., None])
    mask, ph, tone = _pebbles(rng, 260, 0.004, 0.012)
    col = col * (1 - mask[..., None]) + colorize(tone, _h('#6e665c'), _h('#a59c8e')) * mask[..., None]
    roots = _blades(rng, 60, 0.05, 0.15, 0.002, 0.005, 1.4)
    col = col * (1 - roots[..., None] * 0.35)
    return col, n * 0.5 + ph * 0.8 - crack * 0.4, 0.9 - 0.15 * mask


def ground_forest():
    rng = np.random.default_rng(103)
    n = fbm(6, 50, 0.6)
    col = colorize(n, _h('#2e2418'), _h('#4c3b27'))
    nd = _blades(rng, 7000, 0.01, 0.03, 0.0012, 0.0022, 2.5)
    col = col * (1 - nd[..., None] * 0.8) + colorize(nd, _h('#6b4a2a'), _h('#a6743e')) * (nd[..., None] * 0.8)
    from PIL import ImageDraw
    lf = _wrap_img('L')
    dl = ImageDraw.Draw(lf)
    for _ in range(500):
        x, y, r = rng.random() * S, rng.random() * S, rng.uniform(0.006, 0.014) * S
        v = int(rng.uniform(80, 255))
        _wrapped(lambda dx, dy: dl.ellipse([x + dx - r, y + dy - r * 0.55, x + dx + r, y + dy + r * 0.55], fill=v))
    leaf = np.asarray(lf, float) / 255
    col = col * (1 - (leaf > 0)[..., None] * 0.85) + colorize(leaf, _h('#6a3b1f'), _h('#b0702e')) * ((leaf > 0)[..., None] * 0.85)
    moss = np.clip((fbm(5, 150) - 0.62) * 6, 0, 1)
    col = col * (1 - moss[..., None] * 0.7) + colorize(n, _h('#3b5226'), _h('#5d7a34')) * (moss[..., None] * 0.7)
    return col, n * 0.4 + nd * 0.5 + (leaf > 0) * 0.3 + moss * 0.3, 0.85 + 0.1 * n


def ground_gravel():
    rng = np.random.default_rng(104)
    n = fbm(5, 40, 0.6)
    col = colorize(n, _h('#4f4a43'), _h('#6b655c'))
    for (k, (a, b)) in enumerate(((0.006, 0.014), (0.004, 0.009), (0.003, 0.006))):
        mask, ph, tone = _pebbles(rng, (450, 900, 1600)[k], a, b)
        col = col * (1 - mask[..., None]) + colorize(tone, _h('#77726a'), _h('#b8b2a6')) * mask[..., None]
        n = n * (1 - mask) + ph * mask
    return col, n, 0.75 + 0.15 * fbm(4, 30)


def ground_moss():
    rng = np.random.default_rng(105)
    n = fbm(7, 30, 0.62)
    lump = fbm(4, 90, 0.5)
    col = colorize(n * 0.6 + lump * 0.4, _h('#2f4a1c'), _h('#6f8c34'))
    tips = _blades(rng, 6000, 0.003, 0.008, 0.0012, 0.002, 1.5)
    col = col + tips[..., None] * 0.12
    return col, lump * 0.7 + n * 0.3 + tips * 0.2, 0.88 + 0.08 * n


def ground_rock():
    """Granit stratifié de falaise (projection triplanaire dans le matériau du terrain)."""
    x, y = grid_uv()
    n = fbm(7, 50, 0.6)
    warp = fbm(5, 160, 0.5)
    strata = np.sin((y + (warp - 0.5) * 0.18) * 2 * np.pi * 7)
    layer = np.clip(strata * 3, -1, 1) * 0.5 + 0.5
    col = colorize(n, _h('#4e4d4a'), _h('#8a8780'))
    col = col * (0.82 + 0.18 * layer[..., None])
    band = colorize(fbm(4, 40), _h('#6b5f50'), _h('#8f826f'))
    bm = np.clip((np.sin((y + (warp - 0.5) * 0.18) * 2 * np.pi * 3.5) - 0.75) * 6, 0, 1)
    col = col * (1 - bm[..., None] * 0.5) + band * (bm[..., None] * 0.5)
    cr = fbm(6, 14)
    crack = np.clip(1 - np.abs(cr - 0.5) * 35, 0, 1)
    ledge = np.clip(1 - np.abs(strata) * 12, 0, 1) * (fbm(4, 60) > 0.4)
    col = col * (1 - 0.45 * np.maximum(crack, ledge)[..., None])
    lich = np.clip((fbm(5, 20) - 0.7) * 8, 0, 1)
    col = col * (1 - lich[..., None] * 0.6) + colorize(n, _h('#8a8c62'), _h('#b0ae7c')) * (lich[..., None] * 0.6)
    h = n * 0.6 + layer * 0.5 - crack * 0.6 - ledge * 0.4
    return col, h, 0.72 + 0.2 * n - 0.1 * lich


def ground_macro():
    """Variation à grande échelle (anti-répétition) : niveaux de gris autour de 0,5."""
    n = fbm(6, 140, 0.55)
    g = np.dstack([n, n, n]) * 0.6 + 0.2
    return g, n, 0.5 + 0 * n


def water():
    """Rides d'eau (normal map tuilable) ; couleur indicative."""
    a = fbm(6, 25, 0.55, aniso=(1.0, 2.2))
    b = fbm(5, 60, 0.5)
    h = a * 0.7 + b * 0.3
    col = colorize(h, _h('#1f4d55'), _h('#2f6f73'))
    return col, h, 0.05 + 0 * h


def foam():
    """Écume : filaments blancs (cellules de Voronoï) sur fond noir (masque)."""
    cid, d1, d2 = voronoi_cells(140, seed=9)
    edge = np.clip(1 - (d2 - d1) * 60, 0, 1)
    n = fbm(5, 10, 0.6)
    m = np.clip(edge * (0.5 + n) + np.clip((n - 0.6) * 3, 0, 1), 0, 1)
    col = np.dstack([m, m, m]) * 0.92 + 0.02
    return col, m, 0.3 + 0 * m


def waterfall():
    """Cascade : filets d'écume verticaux (R = densité d'écume, tuilable), utilisé par M_JJK_Waterfall."""
    a = fbm(6, 30, 0.55, aniso=(0.06, 10.0))
    b = fbm(5, 80, 0.5, aniso=(0.12, 6.0))
    m = np.clip((a * 0.7 + b * 0.3 - 0.35) * 2.2, 0, 1) ** 1.4
    col = np.dstack([m, m, m]) * 0.95 + 0.03
    return col, a * 0.6 + b * 0.4, 0.15 + 0 * m


def _bark(c0, c1, fiber=(0.15, 6.0), plates=False, moss=0.25, seed=0):
    n = fbm(7, 40, 0.6, aniso=fiber)
    col = colorize(n, _h(c0), _h(c1))
    h = n.copy()
    if plates:
        cid, d1, d2 = voronoi_cells(70, seed=seed, aspect=(1.0, 0.45))
        gap = np.clip(1 - (d2 - d1) * 35, 0, 1)
        col = col * (1 - gap[..., None] * 0.65)
        h = h - gap * 0.8 + (d2 - d1) * 2
    else:
        gr = fbm(6, 10, 0.5, aniso=(0.08, 8.0))
        groove = np.clip(1 - np.abs(gr - 0.5) * 18, 0, 1)
        col = col * (1 - groove[..., None] * 0.55)
        h = h - groove * 0.7
    m = moss_mask(moss, 70)
    mc = colorize(fbm(4, 6), _h('#3a5224'), _h('#66843a'))
    col = col * (1 - m[..., None] * 0.85) + mc * (m[..., None] * 0.85)
    return col, h + m * 0.3, 0.85 + 0.1 * n


def _foliage(kind, seed, colors, n, flower=None):
    """Grappe de feuilles sur fond transparent (cartes de feuillage, matériau masqué) : RGBA."""
    from PIL import ImageDraw
    rng = np.random.default_rng(seed)
    SS = S * 2
    img = Image.new('RGBA', (SS, SS), (0, 0, 0, 0))
    hm = Image.new('L', (SS, SS), 0)
    d, dh = ImageDraw.Draw(img), ImageDraw.Draw(hm)
    c0, c1, stem = _h(colors[0]), _h(colors[1]), tuple(int(v) for v in _h(colors[2]))

    def col():
        t = rng.random()
        c = c0 + (c1 - c0) * t
        return tuple(int(v) for v in c) + (255,)
    # tige principale et rameaux
    twigs = []
    base = (SS * 0.5, SS * 0.98)
    for k in range(rng.integers(9, 14)):
        a = -np.pi / 2 + rng.uniform(-1.15, 1.15)
        L = rng.uniform(0.55, 0.92) * SS
        p0 = (base[0] + rng.uniform(-0.05, 0.05) * SS, base[1] - rng.uniform(0.0, 0.25) * SS)
        p1 = (p0[0] + np.cos(a) * L, p0[1] + np.sin(a) * L)
        d.line([base, p0, p1], fill=stem + (255,), width=int(SS * 0.006))
        twigs.append((p0, p1, a))
    # rameaux secondaires
    for p0, p1, a in list(twigs):
        for k in range(3):
            t = rng.uniform(0.3, 0.9)
            q0 = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
            aa = a + rng.choice((-1, 1)) * rng.uniform(0.4, 0.9)
            L = rng.uniform(0.12, 0.25) * SS
            q1 = (q0[0] + np.cos(aa) * L, q0[1] + np.sin(aa) * L)
            d.line([q0, q1], fill=stem + (255,), width=int(SS * 0.004))
            twigs.append((q0, q1, aa))
    for _ in range(int(n * 2.6)):
        p0, p1, a = twigs[int(rng.integers(len(twigs)))]
        t = rng.uniform(0.15, 1.0)
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        if kind == 'needle':
            for k in range(rng.integers(6, 12)):
                aa = a + rng.normal(0, 0.9)
                L = rng.uniform(0.03, 0.07) * SS
                d.line([(x, y), (x + np.cos(aa) * L, y + np.sin(aa) * L)], fill=col(), width=max(2, int(SS * 0.003)))
        elif kind == 'scale':        # cèdre : rameaux écailleux
            for k in range(rng.integers(4, 8)):
                aa = a + rng.normal(0, 0.7)
                L = rng.uniform(0.04, 0.09) * SS
                pts = [(x + np.cos(aa) * L * s_, y + np.sin(aa) * L * s_) for s_ in np.linspace(0, 1, 6)]
                d.line(pts, fill=col(), width=max(3, int(SS * 0.009)))
        elif kind == 'palm':          # érable : feuille palmée à 5–7 lobes
            r = rng.uniform(0.025, 0.045) * SS
            lobes = int(rng.integers(5, 8))
            rot = a + np.pi + rng.normal(0, 0.5)
            pts = []
            for i in range(lobes * 2):
                ang = rot + np.pi * 2 * i / (lobes * 2)
                rr = r if i % 2 == 0 else r * 0.38
                pts.append((x + np.cos(ang) * rr, y + np.sin(ang) * rr))
            d.polygon(pts, fill=col())
        elif kind in ('oval', 'lance', 'long'):
            L = {'oval': (0.03, 0.05), 'lance': (0.05, 0.09), 'long': (0.08, 0.16)}[kind]
            Lx = rng.uniform(*L) * SS
            W = Lx * {'oval': 0.45, 'lance': 0.18, 'long': 0.1}[kind]
            aa = a + (rng.normal(0, 0.8) if kind != 'long' else rng.normal(np.pi / 2 - a, 0.25))
            ca, sa = np.cos(aa), np.sin(aa)
            pts = []
            for s_ in np.linspace(0, 1, 9):
                w_ = W * np.sin(np.pi * s_) ** 0.8
                pts.append((x + ca * Lx * s_ - sa * w_, y + sa * Lx * s_ + ca * w_))
            for s_ in np.linspace(1, 0, 9):
                w_ = W * np.sin(np.pi * s_) ** 0.8
                pts.append((x + ca * Lx * s_ + sa * w_, y + sa * Lx * s_ - ca * w_))
            d.polygon(pts, fill=col())
        dh.ellipse([x - 6, y - 6, x + 6, y + 6], fill=int(rng.uniform(100, 255)))
        if flower and rng.random() < 0.12:
            r = rng.uniform(0.01, 0.018) * SS
            d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(v) for v in _h(flower)) + (255,))
    img = img.resize((S, S), Image.LANCZOS)
    a = np.asarray(img, float) / 255
    rgb, alpha = a[..., :3], a[..., 3]
    # teinte un peu plus sombre au cœur de la grappe (ombrage)
    shade = blur(alpha, 25)
    rgb = rgb * (0.75 + 0.25 * norm01(1 - shade))[..., None]
    h = blur(alpha, 2) * 0.8 + np.asarray(hm.resize((S, S)), float) / 255 * 0.2
    rgba = np.dstack([rgb, (alpha > 0.45).astype(float) * 0 + np.clip((alpha - 0.3) * 3, 0, 1)])
    return rgba, h, 0.6 + 0 * h


def leaves_tint(c0, c1, seed=4):
    cid, d1, d2 = voronoi_cells(600, seed=seed)
    t = np.clip((d2 - d1) * 40, 0, 1)
    n = fbm(5, 20, 0.6)
    return colorize(n * 0.6 + t * 0.4, _h(c0), _h(c1)), t * 0.7 + n * 0.3, 0.75 + 0.1 * n


def noren():
    """Rideau d'entrée (noren) indigo à blason blanc."""
    x, y = grid_uv()
    n = fbm(5, 4, 0.6)
    col = colorize(n, _h('#1e2c4a'), _h('#2a3c63'))
    r = np.sqrt((x - 0.5) ** 2 + (y - 0.45) ** 2)
    crest = (np.abs(r - 0.16) < 0.025) | ((r < 0.09) & (np.abs(x - 0.5) > 0.02))
    col = _paint(col, crest * 1.0, _h('#ece6d6'), 1.0)
    weave = (np.sin(x * S * 0.8) * np.sin(y * S * 0.8)) * 0.5 + 0.5
    return col, weave * 0.3 + n * 0.2, 0.9 + 0 * n


def signboard():
    """Enseigne en bois (kanban) : bois clair, grands traits peints."""
    rng = np.random.default_rng(31)
    col, h, r = wood(_h('#a88a62'), _h('#6b5338'), weather=0.3)
    col = _paint(col, _stroke_mask(rng, 6, 0.04, 0.07, curv=0.2, box=(0.3, 0.15, 0.7, 0.75)), _h('#17120e'), 0.95)
    x, y = grid_uv()
    frame = (x < 0.04) | (x > 0.96) | (y < 0.06) | (y > 0.94)
    col = np.where(frame[..., None], col * 0.55, col)
    return col, h, r


def cloth_white():
    n = fbm(5, 4, 0.6)
    return colorize(n, _h('#d8d2c4'), _h('#f0ebe0')), n * 0.3, 0.9 + 0 * n


def leaves():
    """Feuillage (buis, pins taillés) : petites feuilles serrées."""
    cid, d1, d2 = voronoi_cells(900, seed=4)
    t = np.clip((d2 - d1) * 40, 0, 1)
    n = fbm(5, 20, 0.6)
    col = colorize(n * 0.6 + t * 0.4, _h('#24391f'), _h('#5d7d3a'))
    return col, t * 0.7 + n * 0.3, 0.75 + 0.1 * n


def bamboo():
    x, y = grid_uv()
    n = fbm(5, 30, 0.5, aniso=(0.1, 3.0))
    col = colorize(n, _h('#8a9a4e'), _h('#b8b46a'))
    node = (np.abs((y * 3) % 1 - 0.5) < 0.012)
    col = np.where(node[..., None], col * 0.7, col)
    return col, n * 0.5 + node * 0.5, 0.5 + 0.2 * n


MATERIALS = {
    # nom : (fonction, taille de répétition en mètres)
    'Wood_Dark':       (lambda: wood(hex2('#73523a'), hex2('#3a281b'), weather=0.25), 2.0),
    'Wood_Floor':      (lambda: wood(hex2('#8a6040'), hex2('#4a3020'), planks=8, weather=0.1), 2.0),
    'Wood_Raw':        (lambda: wood(hex2('#9b8466'), hex2('#5d4c3a'), weather=0.55), 2.0),
    'Wood_Shingle':    (lambda: wood(hex2('#7a6450'), hex2('#3f3126'), planks=10, weather=0.6), 2.0),
    'Plaster':         (plaster, 3.0),
    'Roof_Slate':      (roof_slate, 4.0),
    'Roof_Terracotta': (roof_terracotta, 4.0),
    'Stone':           (lambda: stone(0.35), 2.5),
    'Stone_Clean':     (lambda: stone(0.08, light=True), 2.5),
    'Paving':          (paving, 4.0),
    'Lacquer_Red':     (lacquer_red, 2.0),
    'Tatami':          (tatami, 1.8),
    'Paper':           (paper, 1.0),
    'Earth':           (earth, 6.0),
    'Metal_Dark':      (metal_dark, 1.0),
    'Cloth_Indigo':    (cloth_indigo, 1.0),
    'Rope':            (rope, 0.5),
    'Blackboard':      (blackboard, 2.0),
    'Ceramic':         (ceramic, 1.0),
    'Chalk':           (chalk, 1.0),
    'Bark':            (bark, 2.0),
    'Canvas':          (canvas, 2.0),
    'Roof_Slate_Pan':  (lambda: roof_pan(roof_slate), 4.0),
    'Scroll_Ink':      (scroll_ink, 1.0),
    'Painting_Waves':  (painting_waves, 1.0),
    'Painting_Gold':   (painting_gold, 1.0),
    'Calligraphy':     (calligraphy, 1.0),
    'Noren':           (noren, 1.0),
    'Signboard':       (signboard, 1.0),
    'Cloth_White':     (cloth_white, 1.0),
    'Leaves':          (leaves, 1.0),
    'Bamboo':          (bamboo, 1.0),
    'Painting_Crane':  (painting_crane, 1.0),
    'Painting_Fuji':   (painting_fuji, 1.0),
    'Painting_Koi':    (painting_koi, 1.0),
    'Painting_Sakura': (painting_sakura, 1.0),
    'Painting_Moon':   (painting_moon, 1.0),
    'Painting_Enso':   (painting_enso, 1.0),
    'Painting_Autumn': (painting_autumn, 1.0),
    'Scroll_Bamboo':   (scroll_bamboo, 1.0),
    'Scroll_Plum':     (scroll_plum, 1.0),
    'Ofuda':           (ofuda, 1.0),
    'Calligraphy_2':   (_calligraphy_v(61, '#efe6cf', 3), 1.0),
    'Calligraphy_3':   (_calligraphy_v(62, '#e6dcc0', 2), 1.0),
    'Glass':           (glass, 2.0),
    'Sudare':          (sudare, 1.0),
    # nature (lot 3) : terrain (tuiles en m), eau, écorces, feuillages (cartes masquées, UV 0..1)
    'Ground_Grass':    (ground_grass, 3.0),
    'Ground_Dirt':     (ground_dirt, 3.0),
    'Ground_Forest':   (ground_forest, 3.0),
    'Ground_Gravel':   (ground_gravel, 2.0),
    'Ground_Moss':     (ground_moss, 2.5),
    'Ground_Rock':     (ground_rock, 4.0),
    'Ground_Macro':    (ground_macro, 40.0),
    'Water':           (water, 4.0),
    'Foam':            (foam, 3.0),
    'Waterfall':       (waterfall, 4.0),
    'Bark_Cedar':      (lambda: _bark('#4a2c1e', '#8a5a3c', fiber=(0.1, 9.0), moss=0.3), 2.0),
    'Bark_Pine':       (lambda: _bark('#3a2f28', '#6f5e50', plates=True, moss=0.15, seed=3), 1.5),
    'Bark_Oak':        (lambda: _bark('#4a4640', '#7a746a', fiber=(0.3, 3.0), moss=0.4), 2.0),
    'Bark_Maple':      (lambda: _bark('#55514c', '#827c74', fiber=(0.5, 2.0), moss=0.1), 1.5),
    'Foliage_Cedar':   (lambda: _foliage('scale', 201, ('#1f3a1c', '#4b6a2c', '#4a3020'), 260), 1.0),
    'Foliage_Pine':    (lambda: _foliage('needle', 202, ('#1c3320', '#3f5f32', '#4a3828'), 220), 1.0),
    'Foliage_Oak':     (lambda: _foliage('oval', 203, ('#2c4a1e', '#6a8a34', '#4a3a28'), 420), 1.0),
    'Foliage_Maple':   (lambda: _foliage('palm', 204, ('#9c2416', '#e0662a', '#5a2a1c'), 380), 1.0),
    'Foliage_Willow':  (lambda: _foliage('long', 205, ('#5a7a2e', '#9cb050', '#5a4a30'), 360), 1.0),
    'Foliage_Bamboo':  (lambda: _foliage('lance', 206, ('#4a6a28', '#8aa448', '#6a7a3a'), 300), 1.0),
    'Foliage_Bush':    (lambda: _foliage('oval', 207, ('#1e3a1e', '#3f6030', '#3a2c20'), 520, flower='#d45a7a'), 1.0),
    'Foliage_Fern':    (lambda: _foliage('lance', 208, ('#2f5a22', '#6a9a3a', '#3a5a24'), 600), 1.0),
    'Leaves_Dark':     (lambda: leaves_tint('#172b16', '#3a5628', 11), 1.5),
    'Leaves_Red':      (lambda: leaves_tint('#6e1a10', '#c4502a', 12), 1.5),
    'Leaves_Light':    (lambda: leaves_tint('#3f5a20', '#86a042', 13), 1.5),
}

NORMAL_STRENGTH = {'Plaster': 4, 'Paper': 2, 'Blackboard': 1, 'Chalk': 2, 'Water': 3, 'Foam': 2, 'Waterfall': 3, 'Ground_Macro': 1}


def save(name, col, h, rough, outdir):
    col = np.clip(col, 0, 1)
    Image.fromarray((col * 255).astype(np.uint8), 'RGBA' if col.shape[2] == 4 else 'RGB').save(os.path.join(outdir, f'T_{name}_BC.png'))
    n = height_to_normal(norm01(h), NORMAL_STRENGTH.get(name, 8))
    Image.fromarray((n * 255).astype(np.uint8)).save(os.path.join(outdir, f'T_{name}_N.png'))
    r = np.clip(rough, 0, 1)
    Image.fromarray((r * 255).astype(np.uint8), 'L').save(os.path.join(outdir, f'T_{name}_R.png'))


def generate(outdir, only=None):
    os.makedirs(outdir, exist_ok=True)
    for name, (fn, _) in MATERIALS.items():
        if only and name not in only:
            continue
        if os.path.exists(os.path.join(outdir, f'T_{name}_BC.png')) and not only:
            continue
        col, h, r = fn()
        save(name, col, h, r, outdir)
        print('texture', name)


if __name__ == '__main__':
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    generate(os.path.normpath(os.path.join(here, '..', '..', 'textures')), only=sys.argv[1:] or None)
