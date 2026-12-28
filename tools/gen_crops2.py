"""Menta nueva (hojas con borde aserrado y nervio), girasol alto de 2 bloques (cabeza 3D) y frambueso de 3 bloques."""
import json, math, os, random
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria"); D = os.path.join(ROOT, "data", "cocteleria")
TB = os.path.join(A, "textures/block")
def write(p, o): json.dump(o, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

class Im:
    def __init__(s, n=32): s.n = n; s.im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); s.px = s.im.load()
    def p(s, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.n and 0 <= y < s.n: s.px[x, y] = tuple(c) + (255,) if len(c) == 3 else c
    def get(s, x, y): return s.px[x, y]

def leaf(im, bx, by, ang, L, W, col, serr=True, vein=True, seed=0):
    """Hoja lanceolada desde (bx,by) apuntando al angulo ang (0 = arriba, grados), largo L, ancho W."""
    r = random.Random(seed)
    a = math.radians(ang); dx, dy = math.sin(a), -math.cos(a); px_, py_ = -dy, dx
    steps = int(L * 3)
    for i in range(steps + 1):
        t = i / steps
        hw = W * math.sin(math.pi * min(1, t ** 0.75)) / 2
        if serr and 0.2 < t < 0.9 and int(t * L * 1.5) % 2 == 0: hw += 0.55
        cx, cy = bx + dx * L * t, by + dy * L * t
        k = int(hw * 3) + 1
        for j in range(-k, k + 1):
            o = j / 3
            if abs(o) > hw: continue
            edge = abs(o) > hw - 0.7
            c = sh(col, 0.62 if edge else (1.18 - 0.35 * t if abs(o) < 0.4 and vein else 1.0 + 0.08 * (r.random() - .5)))
            if abs(o) < 0.35 and vein and 0.1 < t < 0.85: c = sh(col, 1.38)
            im.p(cx + px_ * o, cy + py_ * o, c)

def stem(im, x, y0, y1, col, w=1):
    for y in range(int(y0), int(y1) + 1):
        for k in range(w):
            im.p(x + k, y, sh(col, 0.85 if k else 1.0))

# ------------------------------------------------------------- MENTA
MINT = (62, 172, 84); MSTEM = (92, 110, 70)
def mint_tex(age):
    im = Im(); S = 32
    h = [9, 15, 22, 28][age]; pairs = [2, 3, 5, 7][age]; L = [5, 7, 9, 10][age]; W = [3, 4, 5, 5.5][age]
    for x0 in ((14, 11, 19) if age >= 2 else (15,)):
        top = S - 1 - (h if x0 == 14 or x0 == 15 else h - 6)
        stem(im, x0, top, S - 1, MSTEM, 2 if x0 in (14, 15) else 1)
    for i in range(pairs):
        y = S - 3 - i * (h - 5) / max(1, pairs - 0.6)
        l = L * (1.0 - 0.07 * i)
        leaf(im, 15, y, -58, l, W, sh(MINT, 0.95 + 0.04 * (i % 2)), seed=i)
        leaf(im, 16, y - 1, 58, l, W, sh(MINT, 1.05), seed=20 + i)
        if age >= 2 and i % 2 == 0:
            leaf(im, 15.5, y - 2, -25, l * 0.7, W * 0.8, sh(MINT, 1.1), seed=40 + i)
            leaf(im, 15.5, y - 2, 28, l * 0.7, W * 0.8, sh(MINT, 0.9), seed=50 + i)
    if age >= 1:
        topy = S - 1 - h
        for a in (-35, 0, 35):
            leaf(im, 15.5, topy + 3, a, [0, 4, 5, 6][age], 2.6, sh(MINT, 1.12), seed=70 + a)
    if age == 3:
        for (x, y) in ((8, 8), (24, 6), (6, 15), (25, 14)): leaf(im, x, y + 6, 0, 5, 3, sh(MINT, 1.0), seed=x)
    return im.im

# ------------------------------------------------------------- GIRASOL
GL = (74, 150, 60); GS = (60, 126, 48)
def sun_lower3():
    im = Im(); S = 32
    stem(im, 15, 0, S - 1, GS, 3)
    for i, y in enumerate((29, 23, 17, 11, 5)):
        side = -1 if i % 2 == 0 else 1
        leaf(im, 16 + side * 1, y, side * 70, 11 - i * 0.6, 6.5 - i * 0.3, sh(GL, 1.0 + 0.05 * (i % 2)), serr=True, seed=i)
    return im.im
def sun_top_stem():
    im = Im(); S = 32
    stem(im, 15, 12, S - 1, GS, 3)
    leaf(im, 15, 28, -70, 10, 6, GL, seed=3); leaf(im, 17, 22, 70, 9, 5.5, sh(GL, 1.08), seed=4)
    return im.im
def sun_head_front():
    im = Im(); n = 32; c = 15.5
    r = random.Random(7)
    for k in range(24):
        a = k * 2 * math.pi / 24
        leaf(im, c + math.cos(a) * 5, c + math.sin(a) * 5, math.degrees(a) + 90, 11, 4.2, (252, 200 + int(r.random() * 20), 24), serr=False, seed=k)
    for k in range(18):
        a = (k + 0.5) * 2 * math.pi / 18
        leaf(im, c + math.cos(a) * 6, c + math.sin(a) * 6, math.degrees(a) + 90, 9, 3.6, (244, 168, 18), serr=False, vein=False, seed=40 + k)
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - c, y - c)
            if d <= 6.4:
                ang = math.atan2(y - c, x - c)
                v = (math.sin(d * 1.9 + ang * 3) + math.sin(d * 1.2 - ang * 5)) / 2
                col = (96, 58, 28) if d > 3.5 else (60, 36, 18)
                if v > 0.35: col = (130, 84, 40)
                if d > 5.4: col = (70, 42, 20)
                im.p(x, y, col)
    return im.im
def sun_head_back():
    im = Im(); n = 32; c = 15.5
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - c, y - c)
            if d <= 13.5:
                ang = math.atan2(y - c, x - c)
                v = math.sin(ang * 8 + d * 0.5)
                im.p(x, y, (60, 124, 48) if v > 0 else (84, 150, 62))
                if d > 12.2: im.p(x, y, (176, 150, 30))
    return im.im

def cross(tex, y0=0, y1=16, x0=0.8, x1=15.2):
    out = []
    for ang in (45, -45):
        out.append({"from": [x0, y0, 8], "to": [x1, y1, 8], "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": ang, "rescale": True},
                    "faces": {"north": {"uv": [0, 0, 16, 16], "texture": f"#{tex}"}, "south": {"uv": [0, 0, 16, 16], "texture": f"#{tex}"}}})
    return out

# ------------------------------------------------------------- guardar
for a in range(4): mint_tex(a).save(os.path.join(TB, f"menta_cultivo_{a}.png"))
sun_lower3().save(os.path.join(TB, "girasol_cultivo_3.png"))
sun_top_stem().save(os.path.join(TB, "girasol_top_stem.png"))
sun_head_front().save(os.path.join(TB, "girasol_head_front.png"))
sun_head_back().save(os.path.join(TB, "girasol_head_back.png"))
head = {"from": [2, 3, 9], "to": [14, 15, 11.4], "rotation": {"origin": [8, 9, 10], "axis": "x", "angle": 22.5},
        "faces": {"south": {"uv": [0, 0, 16, 16], "texture": "#front"}, "north": {"uv": [0, 0, 16, 16], "texture": "#back"},
                  "east": {"uv": [0, 0, 16, 2], "texture": "#back"}, "west": {"uv": [0, 0, 16, 2], "texture": "#back"},
                  "up": {"uv": [0, 0, 16, 2], "texture": "#back"}, "down": {"uv": [0, 0, 16, 2], "texture": "#back"}}}
write(os.path.join(A, "models/block/girasol_cultivo_top.json"), {"parent": "minecraft:block/block", "render_type": "minecraft:cutout",
      "textures": {"stem": "cocteleria:block/girasol_top_stem", "front": "cocteleria:block/girasol_head_front", "back": "cocteleria:block/girasol_head_back", "particle": "cocteleria:block/girasol_top_stem"},
      "elements": cross("stem", 0, 16) + [head]})
write(os.path.join(A, "blockstates/girasol_cultivo_top.json"), {"variants": {"": [{"model": "cocteleria:block/girasol_cultivo_top", "y": y} for y in (0, 90, 180, 270)]}})
# el cultivo de girasol maduro: tallo completo de un bloque (la cabeza va en el bloque de arriba)
print("ok")
