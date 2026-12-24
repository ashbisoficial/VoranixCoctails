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
    top = base(C(246, 220, 128), 14, 10, 10)
    top *= (1 - 0.1 * radial(1.5))[..., None]
    side = base(C(232, 178, 58), 20, 16, 12)
    for x in range(1, S, 5):
        streak = np.abs(XX - x - rng.integers(-1, 2)) < 0.9
        side[streak] = side[streak] * 0.8 + C(190, 120, 34) * 0.2
    side[:, :3] = side[:, :3] * 0.85 + C(255, 232, 140) * 0.15
    side[:, S - 3:] *= 0.82
    spots(side, 14, C(255, 255, 250))
    spots(side, 10, C(172, 104, 28))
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

# ---------- modelos por mordisco ----------
def stick_list(n, x0, x1, z0, z1, h0, h1, y0, seed, thick=1.0):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        x = r.uniform(x0, x1); z = r.uniform(z0, z1); h = r.uniform(h0, h1)
        lvl = r.choice([0, 0, 0.9])
        rot = r.choice([None, None, ("z", 22.5), ("z", -22.5), ("x", 22.5), ("x", -22.5)])
        e = {"b": [round(x, 2), y0 + lvl, round(z, 2), round(x + thick, 2), round(y0 + lvl + h, 2), round(z + thick, 2)], "m": "fries"}
        if rot: e["rot"] = rot
        out.append(e)
    return out

def dabs(seed, n, x0, x1, z0, z1, y0, h, m, size):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        x = r.uniform(x0, x1 - size); z = r.uniform(z0, z1 - size)
        out.append({"b": [round(x, 2), y0, round(z, 2), round(x + size, 2), y0 + h, round(z + size, 2)], "m": m})
    return out

def zigzag(m, x0, x1, zc, y0, h=0.35, w=0.7, step=1.6):
    out = []; x = x0; k = 0
    while x < x1 - 1.0:
        out.append({"b": [round(x, 2), y0, round(zc - 1.0 + (0.4 if k % 2 else -0.0), 2), round(min(x + step, x1 - 0.2), 2), y0 + h, round(zc + 1.0 + (0.4 if k % 2 else 0.0), 2)], "m": m, "rot": ("y", 22.5 if k % 2 else -22.5)})
        x += step; k += 1
    return out

FOODS = {
    "hamburger": {"bites": 4, "x": (2.5, 13.5), "els": [
        {"b": [3.4, 1.2, 3.4, 12.6, 2.0, 12.6], "m": "hotbun"},
        {"b": [3.0, 2.0, 3.0, 13.0, 3.3, 13.0], "m": "hotbun"},
        {"b": [3.3, 3.3, 3.3, 12.7, 3.6, 12.7], "m": "mayo"},
        {"b": [2.2, 3.6, 2.6, 13.8, 3.9, 13.4], "m": "lettuce"},
        {"b": [2.6, 3.9, 3.0, 13.4, 4.2, 13.0], "m": "lettuce", "rot": ("y", 22.5)},
        {"b": [4.0, 4.2, 4.0, 12.0, 4.9, 12.0], "m": "tomato"},
        {"b": [2.9, 4.9, 2.9, 13.1, 6.7, 13.1], "m": "patty"},
        {"b": [3.2, 6.7, 3.2, 12.8, 7.1, 12.8], "m": "cheese", "rot": ("y", 45)},
        {"b": [3.0, 7.1, 3.0, 13.0, 8.2, 13.0], "m": "bun"},
        {"b": [3.5, 8.2, 3.5, 12.5, 9.2, 12.5], "m": "bun"},
        {"b": [4.5, 9.2, 4.5, 11.5, 9.9, 11.5], "m": "bun"}]},
    "french_fries": {"bites": 3, "x": (3, 13),
        "els": stick_list(22, 3.2, 11.8, 3.5, 11.5, 4.2, 7.0, 1.2, 11)},
    "completo": {"bites": 3, "x": (1.5, 14.5), "els": [
        {"b": [2.0, 1.2, 5.0, 14.0, 2.4, 11.0], "m": "hotbun"},
        {"b": [2.0, 2.4, 5.0, 14.0, 4.2, 5.9], "m": "hotbun"},
        {"b": [2.0, 2.4, 10.1, 14.0, 4.2, 11.0], "m": "hotbun"},
        {"b": [1.6, 2.4, 6.4, 14.4, 4.4, 9.6], "m": "sausage"},
        {"b": [2.2, 4.4, 6.5, 13.8, 5.2, 9.5], "m": "avocado"}]
        + dabs(3, 9, 2.6, 13.4, 6.6, 9.4, 5.2, 0.7, "tomato", 1.2)
        + dabs(5, 7, 2.4, 13.6, 6.4, 9.6, 5.2, 0.5, "avocado", 1.6)
        + zigzag("mayo", 2.4, 13.6, 8.0, 5.9)},
    "salchipapas": {"bites": 5, "x": (2.5, 13.5), "els":
        stick_list(18, 3.2, 11.8, 3.5, 11.5, 2.5, 4.5, 1.2, 23)
        + [{"b": [round(x, 2), 4.6 + dy, round(z, 2), round(x + 2.4, 2), 5.3 + dy, round(z + 2.4, 2)], "m": "sausagecut", "rot": ("y", a)}
           for (x, z, dy, a) in ((3.2, 4.2, 0, 22.5), (6.5, 7.6, 0.1, -22.5), (9.8, 4.4, 0, 22.5), (4.2, 9.4, 0.2, 0), (9.6, 9.6, 0.1, 22.5), (6.8, 3.4, 0.5, -22.5), (11.0, 6.8, 0.4, 0), (3.6, 6.6, 0.5, 22.5))]
        + zigzag("ketchup", 3, 13, 6.0, 5.4) + zigzag("mayo", 3, 13, 9.6, 5.4) + zigzag("mustard", 3, 13, 7.9, 5.9, 0.3)},
}
# plato: base redonda por escalones con borde levantado; el piso queda a 0.6
PLATE_EL = [
    {"b": [3, 0, 1, 13, 0.6, 15], "m": "plate"},
    {"b": [1, 0, 3, 15, 0.6, 13], "m": "plate"},
    {"b": [2, 0, 2, 14, 0.6, 14], "m": "plate"},
    {"b": [3.5, 0.6, 1.5, 12.5, 1.1, 2.4], "m": "plate"},
    {"b": [3.5, 0.6, 13.6, 12.5, 1.1, 14.5], "m": "plate"},
    {"b": [1.5, 0.6, 3.5, 2.4, 1.1, 12.5], "m": "plate"},
    {"b": [13.6, 0.6, 3.5, 14.5, 1.1, 12.5], "m": "plate"},
    {"b": [2.4, 0.6, 2.4, 3.5, 1.1, 3.5], "m": "plate"},
    {"b": [12.5, 0.6, 2.4, 13.6, 1.1, 3.5], "m": "plate"},
    {"b": [2.4, 0.6, 12.5, 3.5, 1.1, 13.6], "m": "plate"},
    {"b": [12.5, 0.6, 12.5, 13.6, 1.1, 13.6], "m": "plate"},
    {"b": [3.5, 0.5, 3.5, 12.5, 0.62, 12.5], "m": "plate_in"},
]
DY = -0.6  # la comida baja para apoyarse en el piso del plato

def element(e):
    x0, y0, z0, x1, y1, z1 = e["b"]
    m = e["m"]
    faces = {"up": {"uv": [0, 0, 16, 16], "texture": f"#{m}_top"}}
    for f in ("down", "north", "south", "east", "west"):
        faces[f] = {"uv": [0, 0, 16, 16], "texture": f"#{m}_side"}
    el = {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": faces}
    rot = e.get("rot")
    if rot:
        ax, ang = rot
        o = [(x0 + x1) / 2, (y0 + y1) / 2 if ax != "z" and ax != "x" else y0, (z0 + z1) / 2]
        el["rotation"] = {"origin": o, "axis": ax, "angle": ang}
    return el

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
