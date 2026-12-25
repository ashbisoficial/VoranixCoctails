"""Genera texturas (32x32 con luz y ruido), modelos, blockstates, loot y lang de la comida (plato + mordiscos, e items comestibles)."""
import json, os, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria")
D = os.path.join(ROOT, "data", "cocteleria")
for p in ("textures/block", "textures/item", "models/block", "models/item", "blockstates"):
    os.makedirs(os.path.join(A, p), exist_ok=True)
os.makedirs(os.path.join(D, "loot_tables", "blocks"), exist_ok=True)

S = 32
rng = np.random.default_rng(7)
rnd = random.Random(7)
YY, XX = np.mgrid[0:S, 0:S].astype(float)

def C(r, g, b):
    return np.array([r, g, b], float)

def vnoise(k, seed=None):
    r = rng if seed is None else np.random.default_rng(seed)
    a = (r.random((k, k)) * 255).astype("uint8")
    return np.asarray(Image.fromarray(a).resize((S, S), Image.BICUBIC), float) / 255.0

def fine():
    return rng.random((S, S))

def put(rgb, mask, color):
    rgb[mask] = color

def save_tex(name, rgb):
    im = Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"), "RGB")
    im.save(os.path.join(A, "textures/block", f"food_{name}.png"))

def base(color, lo=0.0, hi=0.0, fi=6.0, vg=0.0):
    """Color base + ruido suave (lo), ruido medio (hi) y fino (fi); vg = degradado vertical (arriba claro)."""
    out = np.zeros((S, S, 3)) + color
    out += ((vnoise(3) - 0.5) * lo)[..., None]
    out += ((vnoise(8) - 0.5) * hi)[..., None]
    out += ((fine() - 0.5) * fi)[..., None]
    t = (YY / (S - 1))[..., None]
    out *= 1 + vg * (0.5 - t) * 2
    return out

def spots(rgb, n, color, size=(1, 1), margin=1):
    for _ in range(n):
        x = int(rng.integers(margin, S - margin)); y = int(rng.integers(margin, S - margin))
        rgb[y:y + size[1], x:x + size[0]] = color

def radial(power=2.0, cx=15.5, cy=15.5):
    d = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2) / 22.0
    return np.clip(d, 0, 1) ** power

# ---------- texturas de material (32x32, cara superior y lateral) ----------
MATS = {}
def mat(name):
    def deco(fn):
        MATS[name] = fn
        return fn
    return deco

@mat("plate")
def _(): 
    t = base(C(246, 246, 243), 5, 4, 3, 0.02)
    return t, t

@mat("plate_in")
def _():
    t = base(C(232, 237, 242), 5, 3, 3, 0.02)
    ring = (np.abs(np.sqrt((XX - 15.5) ** 2 + (YY - 15.5) ** 2) - 13) < 0.9)
    t[ring] = C(130, 165, 208)
    return t, t

@mat("bun")  # pan de arriba con sesamo
def _():
    top = base(C(204, 128, 50), 26, 18, 8)
    top *= (1 - 0.30 * radial(1.8))[..., None]
    top += ((np.clip(1 - np.sqrt((XX - 11) ** 2 + (YY - 10) ** 2) / 10, 0, 1)) * 38)[..., None]
    for _ in range(24):
        x = int(rng.integers(3, S - 5)); y = int(rng.integers(3, S - 4))
        if radial(1, 15.5, 15.5)[y, x] > 0.62: continue
        top[y + 1:y + 2, x:x + 3] = C(150, 90, 34)
        top[y:y + 1, x:x + 3] = C(246, 230, 188)
        top[y:y + 1, x] = C(255, 245, 215)
    side = base(C(214, 150, 70), 18, 14, 8, 0.05)
    side[:10] *= 0.86
    side[S - 5:] = side[S - 5:] * 0.2 + C(236, 200, 130) * 0.8
    return top, side

@mat("hotbun")  # pan de abajo / pan de completo (miga clara arriba, corteza al costado)
def _():
    top = base(C(238, 206, 144), 14, 10, 8)
    top *= (1 - 0.12 * radial(2))[..., None]
    side = base(C(226, 172, 88), 18, 14, 8, -0.12)
    side[:5] = side[:5] * 0.25 + C(240, 212, 150) * 0.75
    return top, side

@mat("patty")
def _():
    top = base(C(104, 58, 34), 22, 28, 18)
    for k in range(-S, S * 2, 9):
        line = np.abs((XX - YY) - k) < 1.6
        top[line] = top[line] * 0.45
    spots(top, 30, C(150, 90, 56), (1, 1))
    spots(top, 14, C(60, 32, 20), (2, 1))
    side = base(C(116, 64, 38), 20, 26, 22)
    side[:4] = side[:4] * 0.8 + C(150, 90, 56) * 0.2
    side[S - 5:] *= 0.7
    spots(side, 20, C(150, 92, 58))
    return top, side

@mat("lettuce")
def _():
    n1 = vnoise(5); n2 = vnoise(10)
    top = np.zeros((S, S, 3)) + C(96, 176, 62)
    top += ((n1 - 0.5) * 70)[..., None] * np.array([0.9, 1.0, 0.7])
    top += ((n2 - 0.5) * 36)[..., None] * np.array([0.8, 1.0, 0.6])
    for x in (8, 15, 23):
        v = np.abs(XX - x - np.sin(YY / 5.0) * 2) < 0.8
        top[v] = top[v] * 0.5 + C(190, 230, 130) * 0.5
    edge = (XX < 2) | (XX > S - 3) | (YY < 2) | (YY > S - 3)
    top[edge] = top[edge] * 0.75 + C(170, 215, 110) * 0.25
    side = base(C(92, 170, 58), 40, 24, 10)
    side[:4] = side[:4] * 0.6 + C(180, 225, 120) * 0.4
    return top, side

@mat("tomato")
def _():
    top = base(C(214, 56, 42), 16, 10, 8)
    d = np.sqrt((XX - 15.5) ** 2 + (YY - 15.5) ** 2)
    top[d > 13] = C(176, 34, 28)
    ring = (d < 13) & (d > 11.2)
    top[ring] = C(230, 112, 88)
    for a in range(3):
        ang = a * 2 * math.pi / 3 + 0.5
        cx, cy = 15.5 + 6.5 * math.cos(ang), 15.5 + 6.5 * math.sin(ang)
        lobe = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2) < 3.6
        top[lobe] = C(238, 150, 120)
        for k in range(3):
            sx = int(cx + (k - 1) * 2.2); sy = int(cy + ((k % 2) - 0.5) * 2.4)
            top[sy:sy + 2, sx:sx + 2] = C(244, 214, 130)
    top[d < 2.6] = C(246, 220, 190)
    top += ((np.clip(1 - np.sqrt((XX - 10) ** 2 + (YY - 9) ** 2) / 8, 0, 1)) * 30)[..., None]
    side = base(C(204, 48, 38), 14, 8, 8, 0.08)
    side[12:18] = side[12:18] * 0.4 + C(236, 130, 104) * 0.6
    return top, side

@mat("cheese")
def _():
    top = base(C(252, 198, 44), 12, 8, 6)
    top += ((np.clip(1 - np.sqrt((XX - 9) ** 2 + (YY - 9) ** 2) / 14, 0, 1)) * 30)[..., None]
    spots(top, 6, C(236, 168, 24), (2, 2))
    side = base(C(236, 168, 26), 10, 6, 6, 0.06)
    return top, side

@mat("fries")
def _():
    top = base(C(248, 226, 138), 12, 8, 8)          # extremo cortado: interior palido
    d = np.minimum(np.minimum(XX, S - 1 - XX), np.minimum(YY, S - 1 - YY))
    top[d < 5] = top[d < 5] * 0.85 + C(214, 150, 50) * 0.15
    top[d < 2] = top[d < 2] * 0.6 + C(190, 120, 36) * 0.4
    side = base(C(240, 190, 66), 20, 22, 12)
    spots(side, 36, C(206, 140, 40), (3, 1))
    spots(side, 22, C(180, 108, 30), (2, 1))
    spots(side, 26, C(252, 218, 112), (2, 1))
    spots(side, 16, C(255, 255, 248))
    return top, side

@mat("sausage")
def _():
    top = base(C(176, 62, 46), 14, 10, 8)
    stripe = np.abs(XX - 10) < 3
    top[stripe] = top[stripe] * 0.75 + C(232, 130, 104) * 0.25
    top[:, S - 6:] *= 0.8
    side = base(C(164, 54, 40), 16, 10, 8, 0.1)
    side[S - 8:] *= 0.82
    return top, side

@mat("sausagecut")  # rodaja de vienesa
def _():
    top = base(C(222, 128, 108), 12, 8, 10)
    d = np.sqrt((XX - 15.5) ** 2 + (YY - 15.5) ** 2)
    top[d > 12.5] = C(150, 48, 36)
    top[(d > 10.5) & (d <= 12.5)] = C(196, 80, 62)
    spots(top, 14, C(236, 160, 140))
    side = base(C(168, 58, 44), 12, 8, 8, 0.1)
    return top, side

@mat("mayo")
def _():
    t = base(C(250, 248, 232), 8, 6, 4, 0.04)
    t += ((np.clip(1 - np.sqrt((XX - 9) ** 2 + (YY - 8) ** 2) / 10, 0, 1)) * 12)[..., None]
    return t, t

@mat("ketchup")
def _():
    t = base(C(188, 26, 26), 14, 8, 6)
    t += ((np.clip(1 - np.sqrt((XX - 9) ** 2 + (YY - 8) ** 2) / 9, 0, 1)) * 60)[..., None]
    return t, t

@mat("mustard")
def _():
    t = base(C(232, 186, 30), 12, 8, 6)
    t += ((np.clip(1 - np.sqrt((XX - 9) ** 2 + (YY - 8) ** 2) / 9, 0, 1)) * 36)[..., None]
    return t, t

@mat("avocado")
def _():
    t = base(C(126, 168, 58), 34, 30, 14)
    spots(t, 26, C(176, 208, 96), (2, 2))
    spots(t, 14, C(84, 118, 36), (2, 1))
    return t, t

for name, fn in MATS.items():
    top, side = fn()
    save_tex(name + "_top", top)
    save_tex(name + "_side", side)
# plato: particula
save_tex("plate", MATS["plate"]()[0])

# ---------- iconos de item (32x32, forma + luz + contorno) ----------
def new_canvas():
    return np.zeros((S, S, 4))

def mask_of(draw_fn):
    im = Image.new("L", (S, S), 0)
    draw_fn(ImageDraw.Draw(im))
    return im

def paint(cv, mask, color, grad=0.28, noise=10, outline=0.5, hi=0.12, seed=1):
    r = np.random.default_rng(seed)
    m = np.asarray(mask) > 127
    if not m.any():
        return
    bb = mask.getbbox()
    y0, y1 = bb[1], bb[3]
    t = np.clip((YY - y0) / max(1, y1 - y0), 0, 1)
    rgb = np.zeros((S, S, 3)) + np.array(color, float)
    rgb *= (1 + grad * (0.5 - t))[..., None]
    rgb += ((r.random((S, S)) - 0.5) * noise)[..., None]
    er = np.asarray(mask.filter(ImageFilter.MinFilter(3))) > 127
    edge = m & ~er
    up = m & ~np.roll(m, 1, axis=0)
    left = m & ~np.roll(m, 1, axis=1)
    rgb[up & er] *= 1 + hi
    rgb[left & er] *= 1 + hi * 0.6
    rgb[edge] *= outline
    cv[m, :3] = rgb[m]
    cv[m, 3] = 255

def save_icon(name, cv):
    Image.fromarray(np.clip(cv, 0, 255).astype("uint8"), "RGBA").save(os.path.join(A, "textures/item", f"{name}.png"))

def dot(cv, x, y, c):
    if 0 <= x < S and 0 <= y < S:
        cv[y, x, :3] = c; cv[y, x, 3] = 255

def ic_burger():
    cv = new_canvas()
    paint(cv, mask_of(lambda d: d.rounded_rectangle([5, 24, 26, 29], 3, fill=255)), (232, 190, 120), seed=2)
    paint(cv, mask_of(lambda d: d.rounded_rectangle([4, 20, 27, 25], 2, fill=255)), (96, 54, 32), noise=22, seed=3)
    paint(cv, mask_of(lambda d: (d.rectangle([4, 18, 27, 21], fill=255), d.polygon([(7, 21), (11, 25), (14, 21)], fill=255), d.polygon([(19, 21), (22, 26), (25, 21)], fill=255))), (252, 200, 46), noise=6, seed=4)
    paint(cv, mask_of(lambda d: d.rounded_rectangle([6, 16, 25, 19], 1, fill=255)), (214, 56, 42), seed=5)
    def lettuce(d):
        d.rectangle([3, 14, 28, 17], fill=255)
        for x in range(3, 29, 3): d.ellipse([x - 1, 13, x + 3, 18], fill=255)
    paint(cv, mask_of(lettuce), (100, 180, 64), noise=26, seed=6)
    paint(cv, mask_of(lambda d: (d.pieslice([4, 2, 27, 26], 180, 360, fill=255), d.rectangle([4, 14, 27, 14], fill=0))), (206, 132, 54), grad=0.4, noise=14, seed=7)
    for x, y in ((9, 7), (13, 5), (18, 6), (22, 9), (11, 10), (16, 9), (20, 12), (8, 12), (14, 12)):
        dot(cv, x, y, (248, 232, 190)); dot(cv, x + 1, y, (236, 214, 164))
    save_icon("hamburger", cv)

def ic_fries():
    cv = new_canvas()
    sticks = [(8, 3, -0.18), (11, 1, -0.1), (14, 4, 0.0), (17, 2, 0.08), (20, 3, 0.16), (23, 6, 0.26), (6, 7, -0.28), (13, 8, -0.05), (19, 7, 0.05)]
    for i, (x, top, tilt) in enumerate(sticks):
        def stick(d, x=x, top=top, tilt=tilt):
            x2 = x + tilt * 14
            d.polygon([(x2 - 1, top), (x2 + 2, top), (x + 3, 16), (x, 16)], fill=255)
        paint(cv, mask_of(stick), (240, 190, 66), grad=0.22, noise=14, outline=0.62, seed=10 + i)
        dot(cv, int(x + tilt * 14), top, (252, 226, 140))
    def carton(d):
        d.polygon([(5, 15), (26, 15), (23, 29), (8, 29)], fill=255)
    paint(cv, mask_of(carton), (206, 38, 38), grad=0.22, noise=6, outline=0.55, seed=30)
    for y in range(18, 26):
        for x in range(12, 20):
            if (x + y) % 2 == 0: dot(cv, x, y, (252, 226, 80))
    for x in range(7, 25): dot(cv, x, 15, (140, 24, 24))
    save_icon("french_fries", cv)

def ic_completo():
    cv = new_canvas()
    paint(cv, mask_of(lambda d: d.rounded_rectangle([1, 15, 30, 27], 6, fill=255)), (226, 172, 88), grad=0.32, noise=14, seed=40)
    paint(cv, mask_of(lambda d: d.rounded_rectangle([3, 13, 28, 20], 4, fill=255)), (238, 204, 140), grad=0.1, noise=8, seed=41)
    paint(cv, mask_of(lambda d: d.rounded_rectangle([0, 10, 31, 17], 3, fill=255)), (176, 62, 46), grad=0.4, noise=10, seed=42)
    for x in range(3, 29, 6): dot(cv, x, 12, (236, 150, 124)); dot(cv, x + 1, 12, (236, 150, 124))
    def palta(d):
        d.rounded_rectangle([3, 7, 28, 12], 3, fill=255)
        for x in range(4, 28, 5): d.ellipse([x - 1, 6, x + 3, 11], fill=255)
    paint(cv, mask_of(palta), (124, 168, 58), grad=0.2, noise=30, seed=43)
    for i, x in enumerate((5, 10, 15, 20, 25)):
        paint(cv, mask_of(lambda d, x=x: d.rectangle([x, 5, x + 2, 8], fill=255)), (214, 52, 40), noise=10, outline=0.6, seed=50 + i)
    for i in range(0, 26, 2):
        dot(cv, 3 + i, 4 + (i // 2) % 2, (252, 250, 236)); dot(cv, 4 + i, 4 + (i // 2) % 2, (252, 250, 236))
    save_icon("completo", cv)

def ic_salchipapas():
    cv = new_canvas()
    paint(cv, mask_of(lambda d: d.ellipse([0, 14, 31, 31], fill=255)), (246, 246, 243), grad=0.12, noise=4, outline=0.62, seed=60)
    paint(cv, mask_of(lambda d: d.ellipse([4, 17, 27, 28], fill=255)), (226, 232, 238), grad=-0.1, noise=4, outline=0.8, seed=61)
    for i, (x, y, w) in enumerate(((6, 12, 0.2), (9, 10, -0.2), (12, 9, 0.1), (16, 8, -0.1), (20, 10, 0.25), (23, 13, 0.3), (8, 15, 0.0), (15, 14, 0.1), (21, 15, -0.1))):
        def st(d, x=x, y=y, w=w):
            d.polygon([(x + w * 8, y), (x + w * 8 + 2, y), (x + 3, y + 10), (x, y + 10)], fill=255)
        paint(cv, mask_of(st), (240, 190, 66), grad=0.2, noise=14, outline=0.62, seed=70 + i)
    for i, (x, y) in enumerate(((7, 17), (14, 19), (21, 18), (11, 22), (18, 23))):
        paint(cv, mask_of(lambda d, x=x, y=y: d.ellipse([x, y, x + 5, y + 4], fill=255)), (200, 84, 66), grad=0.2, noise=8, seed=90 + i)
        dot(cv, x + 2, y + 1, (236, 150, 130))
    for x in range(6, 26): dot(cv, x, 21 + (x // 3) % 2, (196, 30, 30))
    for x in range(8, 24, 2): dot(cv, x, 24, (252, 250, 236))
    save_icon("salchipapas", cv)

def crimp(cv, mask, c1, c2):
    m = np.asarray(mask) > 127
    er = np.asarray(mask.filter(ImageFilter.MinFilter(3))) > 127
    er2 = np.asarray(er.astype("uint8") * 255, dtype="uint8")
    ring = m & ~(np.asarray(Image.fromarray(er2).filter(ImageFilter.MinFilter(3))) > 127)
    ys, xs = np.nonzero(ring)
    for y, x in zip(ys, xs):
        cv[y, x, :3] = c1 if (x + y) % 2 == 0 else c2

def ic_empanada():
    cv = new_canvas()
    mk = mask_of(lambda d: (d.pieslice([1, 4, 30, 33], 180, 360, fill=255)))
    paint(cv, mk, (222, 150, 64), grad=0.5, noise=18, outline=0.5, seed=100)
    crimp(cv, mk, (186, 116, 44), (232, 170, 84))
    paint(cv, mask_of(lambda d: d.pieslice([5, 8, 26, 30], 190, 350, fill=255)), (238, 176, 90), grad=0.3, noise=14, outline=0.9, hi=0.2, seed=101)
    for x, y in ((9, 14), (14, 11), (20, 15), (12, 19), (18, 20), (24, 19), (7, 20)):
        dot(cv, x, y, (160, 90, 34)); dot(cv, x + 1, y, (176, 104, 40))
    for x, y in ((11, 12), (17, 13), (22, 17)):
        dot(cv, x, y, (255, 226, 160))
    save_icon("empanada", cv)

def sopa_cv(seed=110):
    cv = new_canvas()
    mk = mask_of(lambda d: d.ellipse([2, 3, 29, 28], fill=255))
    paint(cv, mk, (232, 168, 56), grad=0.35, noise=16, outline=0.5, seed=seed)
    r = np.random.default_rng(seed)
    m = np.asarray(mk) > 127
    for _ in range(10):
        cx, cy = int(r.integers(7, 25)), int(r.integers(7, 24))
        for dx, dy, c in ((0, 0, (204, 128, 40)), (1, 0, (212, 136, 44)), (0, 1, (196, 118, 34)), (-1, -1, (252, 214, 112)), (0, -1, (252, 214, 112))):
            if 0 <= cx + dx < S and 0 <= cy + dy < S and m[cy + dy, cx + dx]: dot(cv, cx + dx, cy + dy, c)
    for x, y in ((9, 8), (14, 6), (20, 9), (12, 12)):
        dot(cv, x, y, (255, 232, 160))
    return cv

def ic_sopa():
    save_icon("sopaipilla", sopa_cv())

def ic_sopa_pebre():
    cv = sopa_cv(111)
    def mound(d): d.ellipse([7, 6, 25, 20], fill=255)
    paint(cv, mask_of(mound), (200, 60, 44), grad=0.2, noise=10, outline=0.55, seed=120)
    cols = [(214, 52, 40), (96, 170, 60), (244, 244, 226), (232, 96, 70), (70, 140, 48), (214, 52, 40)]
    r = np.random.default_rng(5)
    for y in range(8, 19):
        for x in range(9, 24):
            if ((x - 16) / 8.0) ** 2 + ((y - 13) / 6.0) ** 2 < 1 and r.random() < 0.7:
                c = cols[int(r.integers(0, len(cols)))]
                dot(cv, x, y, c); dot(cv, x + 1, y, c)
    for x, y in ((12, 9), (17, 10), (14, 13)):
        dot(cv, x, y, (255, 250, 240))
    save_icon("sopaipilla_pebre", cv)

def ic_plate():
    cv = new_canvas()
    paint(cv, mask_of(lambda d: d.ellipse([0, 9, 31, 28], fill=255)), (246, 246, 243), grad=0.1, noise=4, outline=0.6, seed=130)
    paint(cv, mask_of(lambda d: d.ellipse([5, 12, 26, 24], fill=255)), (226, 232, 238), grad=-0.12, noise=4, outline=0.82, seed=131)
    save_icon("plate", cv)

for f in (ic_burger, ic_fries, ic_completo, ic_salchipapas, ic_empanada, ic_sopa, ic_sopa_pebre, ic_plate):
    f()

# ---------- modelos por mordisco (solo cajas alineadas a los ejes: nada chueco) ----------
def disc(cx, cz, r, y0, y1, m, k=None):
    """Disco octogonal (3 cajas sin solaparse): pan, carne, tomate redondos."""
    k = r * 0.38 if k is None else k
    return [
        {"b": [cx - r, y0, cz - r + k, cx + r, y1, cz + r - k], "m": m},
        {"b": [cx - r + k, y0, cz - r, cx + r - k, y1, cz - r + k], "m": m},
        {"b": [cx - r + k, y0, cz + r - k, cx + r - k, y1, cz + r], "m": m},
    ]

def fries_pile(x0, x1, z0, z1, y0, seed, layers=6, thick=0.6):
    """Papas fritas acostadas, como las reales: palitos finos (~1 cm) de 4-7 cm, algunos quebrados,
    desparramados en capas con un poco de desorden, formando un monton bajo mas alto al centro."""
    r = random.Random(seed)
    out = []
    for li in range(layers):
        sh = li * 0.9
        ax0, ax1, az0, az1 = x0 + sh, x1 - sh, z0 + sh, z1 - sh
        if ax1 - ax0 < 3 or az1 - az0 < 3:
            break
        n = int((ax1 - ax0) * (az1 - az0) / (thick * 4.0) * (0.95 if li == 0 else 0.7))
        main = "x" if li % 2 == 0 else "z"
        for _ in range(n):
            axis = main if r.random() < 0.75 else ("z" if main == "x" else "x")
            L = r.uniform(1.4, 2.6) if r.random() < 0.12 else r.uniform(3.2, 5.8)
            w = thick * r.uniform(0.85, 1.15)
            h = thick * r.uniform(0.9, 1.1)
            y = y0 + li * thick + r.uniform(0, 0.12)
            if axis == "x":
                lo = r.uniform(ax0, max(ax0, ax1 - L)); hi = min(lo + L, ax1)
                z = r.uniform(az0, az1 - w)
                b = [lo, y, z, hi, y + h, z + w]
            else:
                lo = r.uniform(az0, max(az0, az1 - L)); hi = min(lo + L, az1)
                x = r.uniform(ax0, ax1 - w)
                b = [x, y, lo, x + w, y + h, hi]
            out.append({"b": [round(v, 2) for v in b], "m": "fries", "o": axis})
    return out

def strips_x(m, x0, x1, z, y0, h, w, gap_every=3):
    """Linea de salsa a lo largo de x con pequenos cortes."""
    out = []; x = x0; i = 0
    while x < x1 - 0.5:
        L = min(2.6 + (i % 2) * 0.8, x1 - x)
        out.append({"b": [round(x, 2), y0, z, round(x + L, 2), y0 + h, round(z + w, 2)], "m": m})
        x += L + 0.25; i += 1
    return out

def bars_z(m, x0, x1, z0, z1, y0, h, step=1.9, w=0.75):
    """Mayonesa en zigzag: barras cruzadas."""
    out = []; x = x0; k = 0
    while x < x1 - w:
        out.append({"b": [round(x, 2), y0, round(z0 + (0.3 if k % 2 else 0), 2), round(x + w, 2), y0 + h, round(z1 - (0.3 if k % 2 == 0 else 0), 2)], "m": m})
        x += step; k += 1
    return out

HB = []
HB += disc(8, 8, 5.2, 1.2, 2.4, "hotbun")                                   # pan de abajo
HB += [{"b": [3.4, 2.4, 3.4, 12.6, 2.8, 12.6], "m": "mayo"}]                 # salsa
HB += disc(8, 8, 5.7, 2.8, 3.3, "lettuce")                                   # lechuga base
HB += [{"b": [2.0, 3.3, 5.0, 3.4, 3.8, 7.6], "m": "lettuce"}, {"b": [12.6, 3.3, 8.4, 14.0, 3.9, 11.0], "m": "lettuce"},
       {"b": [6.0, 3.3, 12.6, 9.4, 3.8, 14.0], "m": "lettuce"}, {"b": [7.0, 3.3, 2.0, 10.4, 3.9, 3.4], "m": "lettuce"}]
HB += disc(8, 8, 4.4, 3.3, 4.1, "tomato")                                    # tomate
HB += disc(8, 8, 5.4, 4.1, 5.9, "patty")                                     # carne
HB += [{"b": [2.7, 5.9, 2.7, 13.3, 6.25, 13.3], "m": "cheese"},              # queso (cuadrado, sobresale)
       {"b": [2.7, 5.2, 2.7, 3.7, 5.9, 3.7], "m": "cheese"}, {"b": [12.3, 5.0, 12.3, 13.3, 5.9, 13.3], "m": "cheese"},
       {"b": [2.7, 5.4, 12.3, 3.7, 5.9, 13.3], "m": "cheese"}]
HB += disc(8, 8, 5.3, 6.25, 7.3, "bun")                                      # pan de arriba (cupula)
HB += disc(8, 8, 4.7, 7.3, 8.2, "bun")
HB += disc(8, 8, 3.8, 8.2, 8.9, "bun")
HB += disc(8, 8, 2.6, 8.9, 9.3, "bun")

COMPLETO = [
    {"b": [2.0, 1.2, 5.0, 14.0, 2.2, 11.0], "m": "hotbun"},
    {"b": [2.0, 2.2, 5.0, 14.0, 4.0, 5.9], "m": "hotbun"},
    {"b": [2.0, 2.2, 10.1, 14.0, 4.0, 11.0], "m": "hotbun"},
    {"b": [1.6, 2.2, 6.3, 14.4, 4.2, 9.7], "m": "sausage"},
    {"b": [1.6, 4.2, 6.8, 14.4, 4.6, 9.2], "m": "sausage"},
    {"b": [2.4, 4.6, 6.4, 13.6, 5.2, 9.6], "m": "avocado"},
    {"b": [3.0, 5.2, 6.8, 7.0, 5.7, 9.2], "m": "avocado"},
    {"b": [8.5, 5.2, 6.6, 12.8, 5.6, 9.4], "m": "avocado"},
]
for i, x in enumerate((3.0, 5.4, 7.8, 10.2, 12.0)):
    COMPLETO.append({"b": [x, 5.2, 6.8 + (0.9 if i % 2 else 0), x + 1.3, 6.0, 8.1 + (0.9 if i % 2 else 0)], "m": "tomato"})
COMPLETO += bars_z("mayo", 2.6, 13.4, 6.5, 9.5, 6.0, 0.35)

FOODS = {
    "hamburger": {"bites": 4, "x": (2.5, 13.5), "els": HB},
    "french_fries": {"bites": 3, "x": (2.5, 13.5), "els": fries_pile(2.4, 13.6, 2.8, 13.2, 1.2, 11, layers=7)},
    "completo": {"bites": 3, "x": (1.5, 14.5), "els": COMPLETO},
    "salchipapas": {"bites": 5, "x": (2.5, 13.5), "els":
        fries_pile(2.6, 13.4, 3.0, 13.0, 1.2, 23, layers=3)
        + [e for (cx, cz) in ((4.6, 4.8), (8.2, 4.4), (11.4, 5.4), (6.4, 8.2), (10.0, 9.0), (5.0, 11.2), (9.0, 12.0))
           for e in disc(cx, cz, 1.5, 3.2, 3.8, "sausagecut", k=0.55)]
        + strips_x("ketchup", 3.4, 12.6, 6.4, 3.8, 0.4, 0.8) + strips_x("mayo", 3.4, 12.6, 10.4, 3.8, 0.4, 0.8)},
}
# plato bajo: piso a 0.5 y borde hasta 0.9
PLATE_EL = [
    {"b": [3, 0, 1, 13, 0.5, 15], "m": "plate"},
    {"b": [1, 0, 3, 15, 0.5, 13], "m": "plate"},
    {"b": [2, 0, 2, 14, 0.5, 14], "m": "plate"},
    {"b": [3.5, 0.5, 1.4, 12.5, 0.9, 2.2], "m": "plate"},
    {"b": [3.5, 0.5, 13.8, 12.5, 0.9, 14.6], "m": "plate"},
    {"b": [1.4, 0.5, 3.5, 2.2, 0.9, 12.5], "m": "plate"},
    {"b": [13.8, 0.5, 3.5, 14.6, 0.9, 12.5], "m": "plate"},
    {"b": [2.2, 0.5, 2.2, 3.5, 0.9, 3.5], "m": "plate"},
    {"b": [12.5, 0.5, 2.2, 13.8, 0.9, 3.5], "m": "plate"},
    {"b": [2.2, 0.5, 12.5, 3.5, 0.9, 13.8], "m": "plate"},
    {"b": [12.5, 0.5, 12.5, 13.8, 0.9, 13.8], "m": "plate"},
    {"b": [3.5, 0.4, 3.5, 12.5, 0.52, 12.5], "m": "plate_in"},
]
DY = -0.5  # la comida baja para apoyarse en el piso del plato

def face_uv(face, b):
    x0, y0, z0, x1, y1, z1 = b
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    if face in ("up", "down"):
        w, h, u0, v0 = dx, dz, x0, z0
    elif face in ("north", "south"):
        w, h, u0, v0 = dx, dy, x0, y0
    else:
        w, h, u0, v0 = dz, dy, z0, y0
    u0 = min(max(u0, 0), 16 - min(w, 16)); v0 = min(max(v0, 0), 16 - min(h, 16))
    return [round(u0, 2), round(v0, 2), round(u0 + min(w, 16), 2), round(v0 + min(h, 16), 2)]

def element(e):
    b = e["b"]
    m = e["m"]
    o = e.get("o")
    ends = {"x": ("east", "west"), "z": ("north", "south")}.get(o, ())
    faces = {}
    for f in ("up", "down", "north", "south", "east", "west"):
        if f in ends or (f == "up" and not o):
            tex = f"#{m}_top"
        else:
            tex = f"#{m}_side"
        faces[f] = {"uv": face_uv(f, b), "texture": tex}
    return {"from": list(b[:3]), "to": list(b[3:]), "faces": faces}

def shift(e, dy):
    b = list(e["b"]); b[1] += dy; b[4] += dy
    return dict(e, b=b)

def model(els, food=True):
    els = [shift(e, DY) if (food and not e.get("plate")) else e for e in els]
    mats = sorted({e["m"] for e in els})
    tex = {"particle": "cocteleria:block/food_plate"}
    for m in mats:
        tex[f"{m}_top"] = f"cocteleria:block/food_{m}_top"
        tex[f"{m}_side"] = f"cocteleria:block/food_{m}_side"
    return {"textures": tex, "elements": [element(e) for e in els]}

def clip(els, cut):
    out = []
    for e in els:
        b = list(e["b"])
        if e.get("rot"):
            if (b[0] + b[3]) / 2 >= cut:
                out.append(e)
            continue
        if b[3] - max(b[0], cut) < 0.35:
            continue
        b[0] = max(b[0], cut)
        out.append(dict(e, b=b))
    return out

def write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)

write(os.path.join(A, "models/block/plate.json"), model([dict(e, plate=True) for e in PLATE_EL], food=False))
for name, spec in FOODS.items():
    x0, x1 = spec["x"]
    n = spec["bites"]
    for i in range(n):
        cut = x0 + (x1 - x0) * i / n
        write(os.path.join(A, f"models/block/{name}_{i}.json"), model([dict(e, plate=True) for e in PLATE_EL] + clip(spec["els"], cut)))
    variants = {f"bites={i}": {"model": f"cocteleria:block/{name}_{min(i, n - 1)}"} for i in range(5)}
    write(os.path.join(A, f"blockstates/{name}.json"), {"variants": variants})
    write(os.path.join(A, f"models/item/{name}.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": f"cocteleria:item/{name}"}})
    write(os.path.join(D, f"loot_tables/blocks/{name}.json"), {
        "type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0, "entries": [{"type": "minecraft:item", "name": f"cocteleria:{name}"}],
        "conditions": [{"condition": "minecraft:block_state_property", "block": f"cocteleria:{name}", "properties": {"bites": "0"}},
                       {"condition": "minecraft:survives_explosion"}]}]})

write(os.path.join(A, "blockstates/plate.json"), {"variants": {"": {"model": "cocteleria:block/plate"}}})
write(os.path.join(A, "models/item/plate.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": "cocteleria:item/plate"}})
write(os.path.join(D, "loot_tables/blocks/plate.json"), {
    "type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0, "entries": [{"type": "minecraft:item", "name": "cocteleria:plate"}],
    "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
for n in ("empanada", "sopaipilla", "sopaipilla_pebre"):
    write(os.path.join(A, f"models/item/{n}.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": f"cocteleria:item/{n}"}})

# ---------- lang ----------
NAMES = {
    "es": {"hamburger": "Hamburguesa", "french_fries": "Papas fritas", "completo": "Completo", "salchipapas": "Salchipapas",
           "plate": "Plato", "empanada": "Empanada", "sopaipilla": "Sopaipilla", "sopaipilla_pebre": "Sopaipilla con pebre"},
    "en": {"hamburger": "Hamburger", "french_fries": "French Fries", "completo": "Completo (Chilean Hot Dog)", "salchipapas": "Salchipapas",
           "plate": "Plate", "empanada": "Empanada", "sopaipilla": "Sopaipilla", "sopaipilla_pebre": "Sopaipilla with Pebre"},
}
BLOCKS = ("hamburger", "french_fries", "completo", "salchipapas", "plate")
for lang, key in (("es_cl", "es"), ("es_es", "es"), ("en_us", "en")):
    path = os.path.join(A, "lang", f"{lang}.json")
    data = json.load(open(path, encoding="utf-8"))
    for n, text in NAMES[key].items():
        data[("block.cocteleria." if n in BLOCKS else "item.cocteleria.") + n] = text
    write(path, data)
print("comida generada")
