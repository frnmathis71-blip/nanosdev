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
}

NORMAL_STRENGTH = {'Plaster': 4, 'Paper': 2, 'Blackboard': 1, 'Chalk': 2}


def save(name, col, h, rough, outdir):
    col = np.clip(col, 0, 1)
    Image.fromarray((col * 255).astype(np.uint8)).save(os.path.join(outdir, f'T_{name}_BC.png'))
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
