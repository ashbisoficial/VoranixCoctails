"""Comida del menu en 3D: modelos con volumen (latas, botellas, tazas, platos, panes...) para el item y para dejarlos puestos como bloque."""
import json, os, random, math
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria"); D = os.path.join(ROOT, "data", "cocteleria", "menu")
for p in ("textures/item/menu", "models/item", "models/block/food"): os.makedirs(os.path.join(A, p), exist_ok=True)
def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])
def rgb(c): return tuple(c[:3])

WHITE = (244, 242, 236); SILVER = (190, 194, 202); DSILVER = (150, 154, 162); BLK = (34, 30, 30)
RED = (200, 40, 40); ORA = (240, 140, 30); GRN = (60, 160, 70); YEL = (240, 200, 50); BLU = (50, 110, 200); PINK = (240, 120, 160)

class M:
    def __init__(s): s.mats = {}; s.el = []
    def slot(s, name, col):
        if name not in s.mats: s.mats[name] = (len(s.mats), rgb(col))
        return s.mats[name][0]
    def box(s, x0, y0, z0, x1, y1, z1, mat, col=None, rot=None):
        if col is not None: s.slot(mat, col)
        s.el.append({"b": (x0, y0, z0, x1, y1, z1), "m": mat, "rot": rot})
    def cyl(s, cx, cz, r, y0, y1, mat, col=None):
        s.box(cx - r, y0, cz - r * .55, cx + r, y1, cz + r * .55, mat, col)
        s.box(cx - r * .55, y0, cz - r, cx + r * .55, y1, cz + r, mat)
        s.box(cx - r * .86, y0, cz - r * .86, cx + r * .86, y1, cz + r * .86, mat)
    def taper(s, cx, cz, r0, r1, y0, y1, mat, col=None, n=3):
        for i in range(n):
            t0 = i / n; t1 = (i + 1) / n
            s.cyl(cx, cz, r0 + (r1 - r0) * (t0 + t1) / 2, y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1, mat, col if i == 0 else None)
    def wedge(s, mat, y0, y1, w=3.4, z0=4.5, d=7.0, n=6, col=None):
        for i in range(n):
            hw = w * (1 - i / (n + 0.8))
            s.box(8 - hw, y0, z0 + d * i / n, 8 + hw, y1, z0 + d * (i + 1) / n, mat, col if i == 0 else None)
    def mats_dict(s): return s.mats

def mm(**kw):
    m = M()
    for k, v in kw.items(): m.slot(k, v)
    return m

# ---------------- formas ----------------
def can(body, accent, slim=False):
    r = 1.7 if slim else 2.1; h = 7.4
    m = mm(body=body, accent=accent, silver=SILVER, silver2=DSILVER, white=WHITE)
    m.cyl(8, 8, r, 0, 0.5, "silver"); m.cyl(8, 8, r, 0.5, h - 0.5, "body"); m.cyl(8, 8, r + 0.1, h * 0.3, h * 0.68, "accent")
    m.box(7.2, h * .42, 8 - r - 0.2, 8.8, h * .56, 8 - r - 0.1, "white"); m.box(8.4, h * .36, 8 - r - 0.2, 9.4, h * .44, 8 - r - 0.1, "white")
    m.cyl(8, 8, r, h - 0.5, h, "silver"); m.cyl(8, 8, r - 0.5, h, h + 0.15, "silver2"); m.box(7.4, h + 0.15, 7.2, 8.8, h + 0.3, 8.4, "silver"); return m
def bottle(liquid, cap, label=WHITE, stripe=None):
    m = mm(liquid=liquid, cap=cap, label=label, stripe=stripe or sh(liquid, .6))
    m.cyl(8, 8, 2.0, 0, 5.2, "liquid"); m.cyl(8, 8, 1.5, 5.2, 6.6, "liquid"); m.cyl(8, 8, 0.85, 6.6, 8.8, "liquid")
    m.cyl(8, 8, 0.98, 8.8, 9.6, "cap"); m.cyl(8, 8, 2.12, 1.0, 4.0, "label"); m.cyl(8, 8, 2.16, 2.0, 2.7, "stripe"); return m
def carton(body, accent):
    m = mm(body=body, accent=accent, body2=sh(body, .88), cap=(240, 240, 236), white=WHITE)
    m.box(5.5, 0, 6, 10.5, 7, 10, "body"); m.box(5.5, 7, 6.9, 10.5, 8.5, 9.1, "body"); m.box(5.5, 8.5, 7.7, 10.5, 9.1, 8.3, "body2")
    m.box(5.45, 2.2, 5.95, 10.55, 4.8, 10.05, "accent"); m.box(6.4, 3.0, 5.9, 9.6, 4.0, 5.96, "white"); m.box(8.8, 8.4, 7.4, 9.9, 9.1, 8.6, "cap"); return m
def cup(sleeve, lid=(60, 52, 50), foam=None):
    m = mm(paper=WHITE, sleeve=sleeve, lid=lid, lid2=sh(lid, 1.2), dark=(20, 16, 16))
    m.taper(8, 8, 1.9, 2.4, 0, 7, "paper", None, 4); m.cyl(8, 8, 2.47, 2.4, 5, "sleeve")
    m.cyl(8, 8, 2.6, 7, 7.55, "lid"); m.cyl(8, 8, 2.1, 7.55, 8.05, "lid2"); m.box(7.4, 8.05, 8.6, 8.6, 8.2, 9.4, "dark")
    if foam: m.slot("foam", foam); m.cyl(8, 8, 1.9, 7.5, 7.7, "foam")
    return m
def mug(liquid, cup=(244, 242, 236), foam=None):
    m = mm(cup=cup, cup2=sh(cup, .86), liquid=liquid, dust=(110, 70, 44), rim=sh(cup, 1.06))
    m.cyl(8, 8, 2.0, 0, 0.5, "cup2"); m.cyl(8, 8, 2.2, 0.5, 4.8, "cup"); m.cyl(8, 8, 2.28, 4.4, 4.8, "rim")
    m.box(10.2, 1.2, 7.2, 11.3, 4.0, 8.8, "cup"); m.box(10.2, 2.0, 7.2, 10.7, 3.2, 8.8, "cup2")
    if foam:
        m.slot("foam", foam); m.cyl(8, 8, 1.8, 4.4, 5.0, "liquid"); m.cyl(8, 8, 1.55, 5.0, 5.2, "foam"); m.box(7.2, 5.2, 7.2, 8.8, 5.3, 8.8, "dust")
    else:
        m.cyl(8, 8, 1.8, 4.4, 5.05, "liquid")
    return m
def glass_cup(liquid, topc):
    m = mm(glass=(214, 228, 238), liquid=liquid, top=topc, straw=(220, 60, 70))
    m.taper(8, 8, 1.9, 2.4, 0, 6.4, "glass", None, 3); m.taper(8, 8, 1.6, 2.1, 0.4, 5.6, "liquid", None, 3); m.cyl(8, 8, 2.0, 5.6, 6.1, "top")
    m.box(9.3, 1, 8, 9.8, 8.8, 8.5, "straw"); return m
def bag(body, accent, logo=(250, 230, 120)):
    m = mm(body=body, accent=accent, logo=logo, crimp=sh(body, .8))
    m.box(5, 0.9, 6.9, 11, 6.7, 9.1, "body"); m.box(4.6, 1.8, 6.5, 11.4, 5.8, 9.5, "body"); m.box(5, 0, 7.3, 11, 0.9, 8.7, "crimp"); m.box(5, 6.7, 7.3, 11, 7.8, 8.7, "crimp")
    m.box(6.0, 2.2, 6.4, 10.0, 5.4, 6.5, "accent"); m.box(6.9, 3.0, 6.35, 9.1, 4.6, 6.42, "logo"); return m
def pack(body, accent):
    m = mm(body=body, accent=accent, white=WHITE)
    m.box(5, 0, 6.6, 11, 7.5, 9.4, "body"); m.box(4.95, 2.2, 6.55, 11.05, 5.2, 9.45, "accent"); m.box(6.3, 3.0, 6.5, 9.7, 4.4, 6.56, "white"); return m
def bar(wrap, stripe):
    m = mm(wrap=wrap, stripe=stripe, end=sh(wrap, .78), white=WHITE)
    m.box(3.6, 0, 6.4, 12.4, 1.3, 9.6, "wrap"); m.box(3.6, 1.3, 7.5, 12.4, 1.36, 8.5, "stripe"); m.box(4.8, 1.3, 7.0, 8.2, 1.36, 7.4, "white")
    m.box(2.6, 0.15, 7.0, 3.6, 1.15, 9.0, "end"); m.box(12.4, 0.15, 7.0, 13.4, 1.15, 9.0, "end"); return m
def disc(biscuit, filling=None, coat=None):
    m = mm(biscuit=biscuit)
    if filling:
        m.slot("filling", filling); m.cyl(8, 8, 3.0, 0, 1.0, "biscuit"); m.cyl(8, 8, 2.8, 1.0, 1.9, "filling"); m.cyl(8, 8, 3.0, 1.9, 2.9, "biscuit")
        if coat: m.slot("coat", coat); m.cyl(8, 8, 3.05, 2.5, 2.95, "coat")
    else:
        m.slot("top", sh(biscuit, 1.1)); m.cyl(8, 8, 3.3, 0, 1.4, "biscuit"); m.cyl(8, 8, 2.9, 1.4, 2.1, "top")
    return m
def slice_(crust, fill, top, spots=(), layers=None):
    m = mm(crust=crust, fill=fill, top=top)
    m.box(4.5, 0, 4.3, 11.5, 1.6, 5.4, "crust"); m.wedge("fill", 0, 1.0, 3.5, 5.4, 6.4); m.wedge("top", 1.0, 1.5, 3.3, 5.6, 6.0)
    for i, (dx, dz, c) in enumerate(spots):
        m.slot(f"s{i}", c); m.box(8 + dx - .55, 1.5, 6.4 + dz - .55, 8 + dx + .55, 1.95, 6.4 + dz + .55, f"s{i}")
    return m
def layered_slice(layers, crust):
    m = mm(); y = 0
    for i, (h, c) in enumerate(layers):
        m.slot(f"l{i}", c); m.wedge(f"l{i}", y, y + h, 3.6, 4.6, 7.0); y += h
    m.slot("crust", crust); m.box(4.4, 0, 4.3, 11.6, y, 4.7, "crust"); return m
def sandwich(bread, layers):
    m = mm(bread=bread, top=sh(bread, 1.08), seed=(250, 236, 200))
    m.box(4.5, 0, 6, 11.5, 1.5, 10, "bread"); y = 1.5
    for i, c in enumerate(layers):
        m.slot(f"f{i}", c); m.box(4.2, y, 5.8, 11.8, y + 0.55, 10.2, f"f{i}"); y += 0.55
    m.box(4.7, y, 6.1, 11.3, y + 1.3, 9.9, "bread"); m.box(5.3, y + 1.3, 6.6, 10.7, y + 2.1, 9.4, "top")
    for dx, dz in ((-1.5, -0.8), (0, .5), (1.6, -0.5), (-0.4, 1.1)): m.box(8 + dx, y + 2.1, 8 + dz, 8 + dx + .5, y + 2.2, 8 + dz + .35, "seed")
    return m
def hotdog(bun, sausage, sauce):
    m = mm(bun=bun, sausage=sausage, sauce=sauce)
    m.box(3, 0, 6.5, 13, 1.4, 9.5, "bun"); m.box(3.2, 1.4, 6.5, 13, 3.0, 7.3, "bun"); m.box(3.2, 1.4, 8.7, 13, 3.0, 9.5, "bun")
    m.box(2.7, 1.4, 7.4, 13.3, 3.1, 8.6, "sausage")
    for i in range(6): m.box(3.4 + i * 1.7, 3.1, 7.6 + (i % 2) * .5, 4.3 + i * 1.7, 3.3, 8.0 + (i % 2) * .5, "sauce")
    return m
def bowl(content, garnish=None, dish=(214, 204, 192)):
    m = mm(dish=dish, dish2=sh(dish, .88), content=content)
    m.cyl(8, 8, 2.2, 0, 0.7, "dish2"); m.taper(8, 8, 2.7, 3.6, 0.7, 3.4, "dish", None, 3); m.cyl(8, 8, 3.75, 3.1, 3.5, "dish2"); m.cyl(8, 8, 3.1, 3.2, 3.7, "content")
    if garnish:
        m.slot("g", garnish)
        for dx, dz in ((-1.5, -1), (0.4, 1.5), (1.6, -.3), (-.2, -.4), (-1.9, 1.2)): m.box(8 + dx, 3.7, 8 + dz, 8 + dx + .8, 4.1, 8 + dz + .8, "g")
    return m
def plate_(content, dots=(), top=None):
    m = mm(plate=(238, 238, 242), plate2=(220, 222, 228), content=content)
    m.cyl(8, 8, 5.4, 0, 0.35, "plate"); m.cyl(8, 8, 4.1, 0.35, 0.6, "plate2"); m.cyl(8, 8, 3.2, 0.6, 1.5, "content"); m.cyl(8, 8, 2.4, 1.5, 2.1, "content")
    for i, (dx, dz, c) in enumerate(dots): m.slot(f"d{i}", c); m.box(8 + dx, 2.0, 8 + dz, 8 + dx + 1, 2.4, 8 + dz + 1, f"d{i}")
    return m
def loaf(col, split=True, long=True):
    m = mm(crust=col, top=sh(col, 1.12), cut=sh(col, .7))
    m.box(4.2, 0, 6.2, 11.8, 2.2, 9.8, "crust"); m.box(4.8, 2.2, 6.5, 11.2, 3.4, 9.5, "top"); m.box(5.8, 3.4, 7.0, 10.2, 3.8, 9.0, "top")
    if split:
        for x in (5.6, 7.6, 9.6): m.box(x, 3.0, 7.8, x + 0.4, 3.5, 8.3, "cut")
    return m
def marraqueta():
    m = mm(c=(226, 170, 96), top=(240, 196, 120), cut=(160, 100, 50))
    for dz in (6.0, 8.1): m.box(3.4, 0, dz, 12.6, 1.8, dz + 1.9, "c"); m.box(4.0, 1.8, dz + .15, 12.0, 2.6, dz + 1.75, "top")
    m.box(3.8, 2.0, 7.9, 12.2, 2.7, 8.1, "cut"); return m
def pan_molde():
    m = mm(crust=(190, 132, 64), crumb=(246, 222, 164), c2=(232, 190, 110))
    m.box(4.5, 0, 6, 11.5, 5, 10, "crust"); m.box(4.7, 5, 6.2, 11.3, 6.2, 9.8, "c2"); m.box(5.0, 6.2, 6.2, 11, 7, 9.8, "c2")
    m.box(4.7, 0.4, 5.95, 11.3, 4.6, 6.0, "crumb"); return m
def cone_(scoop, wafer=(214, 168, 96)):
    m = mm(wafer=wafer, w2=sh(wafer, .8), scoop=scoop, s2=sh(scoop, 1.1))
    m.taper(8, 8, 0.3, 2.4, 0, 6, "wafer", None, 6); m.cyl(8, 8, 2.6, 6, 6.6, "w2"); m.cyl(8, 8, 2.9, 6.6, 8.6, "scoop"); m.cyl(8, 8, 2.1, 8.6, 9.6, "s2"); return m
def popsicle(col):
    m = mm(col=col, col2=sh(col, 1.15), stick=(214, 176, 116))
    m.box(7.2, 0, 7.6, 8.8, 4, 8.4, "stick"); m.box(5.8, 4, 7.0, 10.2, 10, 9.0, "col"); m.box(6.0, 10, 7.1, 10, 10.5, 8.9, "col2"); return m
def drumstick():
    m = mm(meat=(214, 134, 56), crisp=(232, 160, 70), bone=(244, 236, 220))
    m.box(4, 3, 6.5, 9.5, 7.5, 10, "meat", None, ("z", -25, (7, 5, 8))); m.box(4.6, 3.6, 6.7, 9.0, 7.0, 9.8, "crisp", None, ("z", -25, (7, 5, 8)))
    m.box(8.8, 1.2, 7.6, 9.8, 4.2, 8.6, "bone", None, ("z", -25, (9, 3, 8))); m.box(9.6, 0.3, 7.2, 11.0, 1.4, 9.0, "bone"); return m
def nuggets_():
    m = mm(n=(214, 152, 70), n2=(232, 176, 90))
    m.box(4, 0, 5.2, 8, 2, 8.6, "n", None, ("y", 20, (6, 1, 7))); m.box(4.2, 2, 5.5, 7.8, 2.4, 8.3, "n2", None, ("y", 20, (6, 2, 7)))
    m.box(7.4, 0, 7.6, 11.6, 2.2, 10.6, "n", None, ("y", -25, (9, 1, 9))); m.box(7.6, 2.2, 7.8, 11.4, 2.6, 10.3, "n2", None, ("y", -25, (9, 2, 9)))
    m.box(6, 2, 6.6, 9.6, 4, 9.4, "n", None, ("y", 40, (8, 3, 8))); return m
def taco():
    m = mm(shell=(232, 190, 96), shell2=sh((232, 190, 96), .85), lett=(96, 168, 64), tom=(200, 60, 50), meat=(120, 72, 44), cheese=(250, 210, 70))
    m.box(3.5, 0, 6.2, 12.5, 4.6, 6.8, "shell", None, ("x", 20, (8, 0, 6.5))); m.box(3.5, 0, 9.2, 12.5, 4.6, 9.8, "shell", None, ("x", -20, (8, 0, 9.5)))
    m.box(4, 0.2, 6.9, 12, 1.0, 9.1, "meat"); m.box(4.2, 1.0, 7.0, 11.8, 2.4, 9.0, "lett"); m.box(5.0, 2.2, 7.4, 7, 2.9, 8.6, "tom"); m.box(8.6, 2.2, 7.4, 10.6, 2.9, 8.6, "cheese"); return m
def sushi():
    m = mm(rice=WHITE, nori=(26, 38, 30), fish=(240, 130, 100), fish2=(252, 176, 150))
    for dx in (-2.6, 0, 2.6):
        m.cyl(8 + dx, 8, 1.2, 0, 2.2, "nori"); m.cyl(8 + dx, 8, 1.0, 2.2, 2.4, "rice")
    m.box(5.0, 2.2, 7.3, 11.0, 2.9, 8.7, "fish"); m.box(5.6, 2.9, 7.6, 10.4, 3.1, 8.4, "fish2"); return m
def humita():
    m = mm(husk=(190, 200, 100), husk2=(150, 162, 70), tie=(180, 150, 90))
    m.box(3.5, 0, 6.2, 12.5, 2.0, 9.8, "husk"); m.box(4, 2.0, 6.5, 12, 3.2, 9.5, "husk2"); m.box(7.4, 0, 6.1, 8.6, 3.3, 9.9, "tie")
    m.box(2.6, 0.4, 7.2, 3.5, 1.8, 8.8, "husk2"); m.box(12.5, 0.4, 7.2, 13.4, 1.8, 8.8, "husk2"); return m
def pastel():
    m = mm(clay=(130, 84, 56), crust=(232, 190, 80), gold=(214, 160, 56), dot=(160, 108, 40))
    m.taper(8, 8, 3.8, 4.4, 0, 2.4, "clay", None, 3); m.cyl(8, 8, 4.5, 2.2, 2.7, "clay"); m.cyl(8, 8, 3.9, 2.7, 3.2, "crust"); m.cyl(8, 8, 3.2, 3.2, 3.6, "gold")
    for dx, dz in ((-1.5, -1), (1, 1.4), (1.6, -1.2)): m.box(8 + dx, 3.6, 8 + dz, 8 + dx + .7, 3.8, 8 + dz + .7, "dot")
    return m
def salad():
    m = bowl((90, 170, 70), None); 
    for i, (dx, dz, c) in enumerate(((-1.5, -1, (130, 200, 90)), (0.5, 1.4, (210, 50, 50)), (1.6, -.4, (250, 220, 90)), (-0.3, -0.2, (70, 140, 60)), (-1.7, 1.2, (210, 50, 50)), (1, -1.7, (130, 200, 90)))):
        m.slot(f"v{i}", c); m.box(8 + dx, 3.6, 8 + dz, 8 + dx + 1.2, 4.3, 8 + dz + 1.1, f"v{i}", None, ("y", 30 * i, (8 + dx, 4, 8 + dz)))
    return m
def eggs():
    m = mm(carton=(200, 190, 170), egg=(246, 240, 226), egg2=(236, 226, 206))
    m.box(3, 0, 6, 13, 1.2, 10, "carton")
    for i, x in enumerate((4.8, 8, 11.2)):
        for z in (7.2, 8.8): m.cyl(x, z, 0.85, 1.2, 3.2, "egg"); m.cyl(x, z, 0.55, 3.2, 3.8, "egg2")
    return m
def yogurt(col):
    m = mm(cup=WHITE, band=col, foil=(210, 212, 220), spoon=(240, 240, 240))
    m.taper(8, 8, 1.9, 2.5, 0, 6, "cup", None, 3); m.cyl(8, 8, 2.56, 2.0, 4.6, "band"); m.cyl(8, 8, 2.6, 6, 6.4, "foil"); m.cyl(8, 8, 2.1, 6.4, 6.6, "foil"); return m
def cereal(body, accent):
    m = mm(body=body, accent=accent, top=sh(body, 1.2), white=WHITE, yel=(250, 230, 120))
    m.box(4.8, 0, 6.8, 11.2, 9.5, 9.2, "body"); m.box(4.8, 9.5, 6.8, 11.2, 9.7, 9.2, "top"); m.cyl(8, 6.7, 1.9, 3.5, 6.8, "accent"); m.box(7.2, 4.8, 6.55, 8.8, 5.6, 6.65, "yel")
    m.box(5.5, 7.6, 6.65, 10.5, 8.4, 6.75, "white"); return m
def tin(body, accent):
    m = mm(body=body, accent=accent, silver=SILVER, white=WHITE)
    m.cyl(8, 8, 2.8, 0, 0.5, "silver"); m.cyl(8, 8, 2.8, 0.5, 3.8, "body"); m.cyl(8, 8, 2.88, 1.2, 3.0, "accent"); m.box(6.8, 1.6, 5.12, 9.2, 2.6, 5.2, "white"); m.cyl(8, 8, 2.8, 3.8, 4.3, "silver"); m.box(7.2, 4.3, 7, 8.8, 4.45, 9, "silver"); return m
def cheese_():
    m = mm(ch=(244, 200, 70), top=(252, 224, 120), hole=(214, 160, 40))
    m.wedge("ch", 0, 3.6, 4.2, 4.5, 7.0); m.wedge("top", 3.6, 3.9, 4.0, 4.6, 6.6)
    for dx, dz, y in ((-1.5, 0, 1.4), (1.2, 1.4, 2.4), (0.4, 3.2, 1.2)): m.box(8 + dx, y, 6.0 + dz, 8 + dx + .8, y + .8, 6.0 + dz + .8, "hole")
    return m
def candies_():
    m = mm()
    for i, (x, z, c) in enumerate(((4.5, 5, (230, 60, 80)), (8.5, 4.4, (60, 160, 230)), (6, 8.4, (250, 200, 50)), (10, 8, (90, 200, 90)), (7.6, 11, (200, 90, 200)), (4.2, 10.4, (240, 140, 40)))):
        m.slot(f"c{i}", c); m.box(x, 0, z, x + 2.4, 1.4, z + 2.4, f"c{i}", None, ("y", 17 * i, (x + 1.2, 0.7, z + 1.2))); m.box(x - 0.6, 0.2, z + 0.9, x, 1.2, z + 1.5, f"c{i}"); m.box(x + 2.4, 0.2, z + 0.9, x + 3.0, 1.2, z + 1.5, f"c{i}")
    return m
def wafers():
    m = mm(w=(226, 180, 100), end=(120, 70, 40))
    for i, z in enumerate((5.4, 7.8, 10.2)):
        m.box(3, 0, z, 13, 1.7, z + 1.7, "w"); m.box(3, 0.2, z + 0.2, 3.5, 1.5, z + 1.5, "end"); m.box(12.5, 0.2, z + 0.2, 13, 1.5, z + 1.5, "end")
    m.box(4, 1.7, 6.4, 12, 3.4, 8.1, "w"); return m
def popcorn_():
    m = mm(red=(214, 44, 48), white=(248, 244, 238), corn=(255, 246, 214), corn2=(250, 226, 150), corn3=(236, 196, 104), gold=(244, 200, 60))
    m.taper(8, 8, 3.0, 4.4, 0, 6.5, "white", None, 3)
    for k in range(4):                       # franjas rojas verticales del balde
        x0 = 8 - 4.4 + 0.6 + k * 2.2
        m.box(x0, 0.1, 3.5, x0 + 1.1, 6.4, 12.5, "red") if False else None
    for dz in (-1, 1):
        for k in range(3):
            xx = 8 - 3.6 + k * 2.6
            m.box(xx, 0.1, 8 + dz * 3.62 - 0.1, xx + 1.3, 6.4, 8 + dz * 3.62 + 0.1, "red")
            m.box(8 + dz * 3.62 - 0.1, 0.1, xx, 8 + dz * 3.62 + 0.1, 6.4, xx + 1.3, "red")
    m.box(3.4, 5.9, 3.4, 12.6, 6.6, 12.6, "red")                      # borde
    R = random.Random(5)
    pieces = []
    for layer, (y, rad, n) in enumerate(((6.4, 3.4, 9), (7.4, 3.0, 8), (8.4, 2.2, 6), (9.2, 1.2, 3))):
        for i in range(n):
            a = R.uniform(0, 6.28); r = R.uniform(0, rad)
            pieces.append((8 + math.cos(a) * r, y + R.uniform(-.2, .3), 8 + math.sin(a) * r))
    for i, (x, y, z) in enumerate(pieces):
        sz = R.uniform(1.3, 1.9); mat = ("corn", "corn2", "corn", "corn3", "corn")[i % 5]
        m.box(x - sz / 2, y, z - sz / 2, x + sz / 2, y + sz * 0.8, z + sz / 2, mat, None, ("y", R.choice((22.5, -22.5, 45)), (x, y, z)))
        m.box(x - sz * .3, y + sz * .8, z - sz * .3, x + sz * .3, y + sz * 1.1, z + sz * .3, "corn2")
        if i % 4 == 0: m.box(x + sz * .2, y + sz * .3, z - sz * .6, x + sz * .6, y + sz * .6, z - sz * .45, "gold")
    return m
def donut_(col, icing):
    m = mm(dough=col, icing=icing, spr=WHITE, spr2=(250, 220, 60))
    for (x0, z0, x1, z1) in ((4.6, 4.6, 11.4, 6.6), (4.6, 9.4, 11.4, 11.4), (4.6, 6.6, 6.6, 9.4), (9.4, 6.6, 11.4, 9.4)):
        m.box(x0, 0, z0, x1, 1.8, z1, "dough"); m.box(x0 + .1, 1.8, z0 + .1, x1 - .1, 2.3, z1 - .1, "icing")
    m.box(3.9, 0.4, 6.4, 4.6, 1.5, 9.6, "dough"); m.box(11.4, 0.4, 6.4, 12.1, 1.5, 9.6, "dough"); m.box(6.4, 0.4, 3.9, 9.6, 1.5, 4.6, "dough"); m.box(6.4, 0.4, 11.4, 9.6, 1.5, 12.1, "dough")
    for i, (x, z) in enumerate(((5.4, 5.2), (8.6, 5.6), (10.4, 8.2), (6.2, 10.4), (9.4, 10.6), (5.2, 8))): m.box(x, 2.3, z, x + .7, 2.45, z + .3, "spr" if i % 2 else "spr2")
    return m
def croissant_():
    m = mm(c=(214, 150, 70), c2=(236, 182, 100), d=(158, 98, 42), gl=(250, 214, 140), base=(190, 126, 56))
    R = 4.6
    pts = []
    for k in range(-5, 6):
        a = math.radians(k * 15)
        x = 8 + R * math.sin(a); z = 10.2 - R * math.cos(a) * 1.0
        t = math.cos(a * 1.15)                                   # 1 en el centro, ~0.3 en las puntas
        pts.append((x, z, 1.25 + 2.3 * t, 1.5 + 1.9 * t, k))
    for x, z, h, w, k in pts:
        m.box(x - w / 2, 0, z - w / 2, x + w / 2, h * 0.7, z + w / 2, "base")                  # base mas oscura y tostada
        m.box(x - w / 2 + 0.1, h * 0.7, z - w / 2 + 0.1, x + w / 2 - 0.1, h, z + w / 2 - 0.1, "c" if k % 2 else "c2")
        m.box(x - w / 2 + 0.5, h, z - w / 2 + 0.5, x + w / 2 - 0.5, h + 0.45, z + w / 2 - 0.5, "c2" if k % 2 else "c")   # capa abombada
    for (x, z, h, w, k), (x2, z2, h2, w2_, k2) in zip(pts, pts[1:]):                           # pliegues entre capas
        xm, zm = (x + x2) / 2, (z + z2) / 2; hm = (h + h2) / 2
        m.box(xm - w / 2 + 0.3, hm * 0.55, zm - w / 2 + 0.3, xm + w / 2 - 0.3, hm + 0.5, zm + w / 2 - 0.3, "d")
    for x, z, h, w, k in pts[2:-2:2]:
        m.box(x - 0.5, h + 0.45, z - 0.4, x + 0.3, h + 0.6, z + 0.2, "gl")                       # brillo del pincelado
    return m
def muffin_(top):
    m = mm(paper=(210, 90, 70), paper2=sh((210, 90, 70), .8), top=top, dot=sh(top, .6), light=sh(top, 1.15))
    m.taper(8, 8, 2.0, 2.8, 0, 3.4, "paper", None, 3)
    for k in (0.6, 1.5, 2.4): m.box(7.8 - 2.8 + k * 0 , k, 5.1, 7.9 - 2.8, k + .4, 5.2, "paper2")
    m.cyl(8, 8, 3.3, 3.4, 4.6, "top"); m.cyl(8, 8, 2.7, 4.6, 5.6, "top"); m.cyl(8, 8, 1.8, 5.6, 6.2, "light")
    for dx, dz in ((-1, -1.2), (1.2, .4), (-.2, 1.4)): m.box(8 + dx, 6.2, 8 + dz, 8 + dx + .6, 6.3, 8 + dz + .6, "dot")
    return m
def brownie_():
    m = mm(b=(84, 50, 34), t=(104, 62, 42), nut=(150, 110, 70), sugar=WHITE)
    m.box(4.2, 0, 6, 11.8, 2.6, 10, "b"); m.box(4.2, 2.6, 6, 11.8, 3.0, 10, "t")
    for dx, dz in ((-2, -1), (0.5, .9), (2.3, -0.6), (-1, 1.2)): m.box(8 + dx, 3.0, 8 + dz, 8 + dx + 1, 3.3, 8 + dz + 1, "nut")
    return m
def pancake_():
    m = mm(p=(226, 176, 96), p2=(240, 196, 120), f=(150, 90, 50))
    for i in range(4): m.cyl(8, 8, 3.8, i * 0.8, i * 0.8 + 0.6, "p"); m.cyl(8, 8, 3.5 if i < 3 else 3.7, i * 0.8 + .6, i * 0.8 + .8, "f" if i < 3 else "p2")
    m.cyl(8, 8, 2.2, 3.2, 3.4, "f"); return m
def cake_(sponge, cream, top):
    m = layered_slice([(1.4, sponge), (0.6, cream), (1.4, sponge), (0.6, cream), (0.7, top)], sh(sponge, .9))
    m.slot("cherry", (200, 40, 50)); m.box(7.4, 4.7, 6.6, 8.6, 5.7, 7.8, "cherry"); return m

def hamburger():
    m = mm(bun=(222, 160, 80), bun2=(238, 182, 102), patty=(92, 54, 34), cheese=(250, 200, 50), lett=(90, 170, 60), tom=(206, 50, 44), seed=(250, 236, 200))
    m.cyl(8, 8, 3.2, 0, 1.3, "bun"); m.cyl(8, 8, 3.4, 1.3, 2.4, "patty"); m.box(4.4, 2.4, 4.4, 11.6, 2.7, 11.6, "cheese")
    m.cyl(8, 8, 3.7, 2.7, 3.1, "lett"); m.cyl(8, 8, 3.0, 3.1, 3.6, "tom"); m.cyl(8, 8, 3.4, 3.6, 4.9, "bun2"); m.cyl(8, 8, 2.8, 4.9, 5.6, "bun2")
    for dx, dz in ((-1.5, -0.8), (0.2, 1.4), (1.6, -0.6), (-0.4, 0.2), (0.9, -1.8), (-1.6, 1.2)): m.box(8 + dx, 5.6, 8 + dz, 8 + dx + .6, 5.75, 8 + dz + .4, "seed")
    return m
def fries_pile(n=18, hmax=5.4):
    m = mm(fry=(244, 200, 70), fry2=(226, 168, 48))
    R = random.Random(11)
    for i in range(n):
        a = R.uniform(0, 6.28); r = R.uniform(0, 2.6); dx, dz = math.cos(a) * r, math.sin(a) * r
        h = hmax - r * 0.5 + R.uniform(-.8, .6); tilt = R.choice((0, 0, 22.5, -22.5))
        m.box(8 + dx - .5, 0, 8 + dz - .5, 8 + dx + .5, h, 8 + dz + .5, "fry" if i % 3 else "fry2", None, ("z", tilt, (8 + dx, 0, 8 + dz)) if tilt else None)
    return m
def french_fries():
    m = fries_pile(); m.slot("ketchup", (200, 40, 36)); m.box(9.6, 0, 9.4, 11.2, 1.0, 11.0, "ketchup"); return m
def salchipapas():
    m = fries_pile(22, 4.4); m.slot("sausage", (176, 84, 56)); m.slot("ketchup", (200, 40, 36)); m.slot("mayo", (250, 246, 232)); m.slot("mustard", (240, 200, 40))
    for i, (dx, dz) in enumerate(((-1.8, -1.2), (0.4, 0.6), (1.8, -0.8), (-0.6, 1.6), (1.2, 1.8))): m.cyl(8 + dx, 8 + dz, 0.95, 4.0 - (i % 2) * 0.3, 4.5 - (i % 2) * 0.3, "sausage")
    m.box(5.6, 4.6, 7.4, 10.8, 4.75, 7.9, "ketchup"); m.box(5.8, 4.6, 8.6, 10.6, 4.75, 9.1, "mayo"); m.box(6.2, 4.6, 9.8, 10.2, 4.75, 10.2, "mustard")
    return m
def completo():
    m = mm(bun=(226, 180, 110), sausage=(200, 80, 60), palta=(120, 168, 70), tom=(210, 54, 46), mayo=(250, 246, 232))
    m.box(3, 0, 6.2, 13, 1.4, 9.8, "bun"); m.box(3.2, 1.4, 6.2, 12.8, 3.0, 7.0, "bun"); m.box(3.2, 1.4, 9.0, 12.8, 3.0, 9.8, "bun"); m.box(2.7, 1.4, 7.3, 13.3, 3.1, 8.7, "sausage")
    m.box(3.4, 3.0, 6.9, 12.6, 3.7, 9.1, "palta")
    for i in range(5): m.box(3.8 + i * 1.8, 3.7, 7.0 + (i % 2) * 1.0, 4.9 + i * 1.8, 4.4, 8.0 + (i % 2) * 1.0, "tom")
    for i in range(7): m.box(3.4 + i * 1.35, 4.4, 7.4 + (i % 2) * 1.0, 4.4 + i * 1.35, 4.6, 7.9 + (i % 2) * 1.0, "mayo")
    return m
def empanada():
    m = mm(d=(224, 170, 80), d2=(240, 196, 110), edge=(188, 130, 56), shine=(252, 226, 160), fill=(150, 80, 50))
    R = 5.0
    for xi in range(-5, 6):                                   # media luna: lado recto atras, borde curvo adelante
        x = 8 + xi
        depth = math.sqrt(max(0.0, R * R - xi * xi)) * 1.1
        if depth < 0.6: continue
        z0 = 5.0
        m.box(x - 0.5, 0, z0, x + 0.5, 1.7, z0 + depth, "d")
        m.box(x - 0.5, 1.7, z0 + 0.3, x + 0.5, 2.5, z0 + depth - 0.9, "d2")                 # panza abombada
        if abs(xi) <= 3: m.box(x - 0.5, 2.5, z0 + 0.8, x + 0.5, 2.9, z0 + depth - 1.8, "d2")
        m.box(x - 0.5, 0, z0 + depth - 0.9, x + 0.5, 1.5, z0 + depth + 0.2, "edge" if xi % 2 else "d")   # repulgue (borde trenzado)
        m.box(x - 0.5, 1.5, z0 + depth - 0.7, x + 0.5, 1.9, z0 + depth - 0.1, "edge" if xi % 2 == 0 else "d")
    m.box(2.6, 0, 5.0, 13.4, 1.6, 5.7, "edge")             # costura del lado recto
    for dx, dz in ((-1.6, 3.2), (0.6, 4.4), (2.2, 3.0)): m.box(8 + dx, 2.9, dz + 5.0, 8 + dx + 1.1, 3.0, dz + 5.5, "shine")
    return m
def sopaipilla_(pebre=False):
    m = mm(s=(232, 170, 60), s2=(246, 198, 96), burn=(176, 112, 36))
    m.cyl(8, 8, 3.3, 0, 1.0, "s"); m.cyl(8, 8, 2.8, 1.0, 1.5, "s2")
    if pebre:
        m.slot("tom", (206, 50, 44)); m.slot("cil", (70, 150, 60)); m.slot("onion", (240, 236, 210))
        for i, (dx, dz) in enumerate(((-1.0, -0.6), (0.2, 0.2), (1.1, -0.2), (-0.4, 1.0), (0.8, 1.1), (-1.4, 0.4))): m.box(8 + dx, 1.5, 8 + dz, 8 + dx + .8, 2.1, 8 + dz + .8, ("tom", "cil", "onion")[i % 3])
    return m

# ---------------- catalogo ----------------
MARRON = (110, 66, 40)
S = {
 "bebida_cola": lambda: can(RED, (30, 30, 34)), "bebida_naranja": lambda: can(ORA, (250, 200, 60)), "bebida_lima": lambda: can(GRN, (210, 240, 120)),
 "ginger_ale": lambda: can((214, 170, 60), (130, 90, 30)), "energetica": lambda: can((20, 24, 30), (120, 230, 60), True),
 "agua_mineral": lambda: bottle((190, 220, 240), BLU), "agua_con_gas": lambda: bottle((190, 230, 224), (60, 150, 130)),
 "malta": lambda: bottle((72, 44, 24), (200, 170, 60), (200, 170, 60), (110, 70, 30)), "cerveza_sin_alcohol": lambda: bottle((196, 130, 30), (220, 180, 60), (240, 210, 120)),
 "jugo_caja_naranja": lambda: carton(ORA, YEL), "jugo_caja_manzana": lambda: carton((180, 200, 70), (220, 60, 50)), "leche": lambda: carton(WHITE, BLU),
 "leche_chocolate": lambda: carton((150, 96, 60), (240, 224, 200)),
 "cafe": lambda: mug((52, 30, 20)), "cafe_con_leche": lambda: mug((176, 128, 88)), "capuchino": lambda: mug((150, 100, 64), foam=(250, 240, 224)),
 "te": lambda: mug((214, 140, 40), (200, 226, 240)), "chocolate_caliente": lambda: mug((96, 52, 34), (210, 70, 60), foam=(250, 244, 236)), "mote_con_huesillo": lambda: glass_cup((240, 150, 70), (250, 226, 170)),
 "papas_bolsa": lambda: bag((240, 200, 40), RED), "ramitas": lambda: bag((230, 120, 40), (250, 220, 90)), "nachos": lambda: bag((200, 60, 50), (250, 200, 60)), "mani": lambda: bag((170, 120, 60), (240, 210, 140)),
 "palomitas": popcorn_, "galletas_chocolate": lambda: pack((100, 62, 44), (210, 170, 120)), "galletas_vainilla": lambda: pack((234, 206, 130), (200, 70, 70)),
 "barra_cereal": lambda: bar((200, 160, 80), (90, 150, 70)), "chocolate_barra": lambda: bar((110, 60, 36), (230, 190, 70)),
 "alfajor": lambda: disc((196, 146, 84), (246, 226, 190), (84, 50, 34)), "gomitas": lambda: bag((90, 170, 90), (240, 90, 120)), "caramelos": candies_, "cuchuflis": wafers,
 "paleta_helado": lambda: popsicle(PINK), "helado_cono": lambda: cone_((250, 230, 190)), "donut": lambda: donut_((214, 160, 90), PINK), "croissant": croissant_, "muffin": lambda: muffin_((200, 150, 90)),
 "brownie": brownie_, "kuchen": lambda: slice_((214, 170, 100), (240, 220, 160), (210, 60, 90), [(-1.2, -.5, (150, 30, 60)), (1.2, .2, (150, 30, 60)), (0, 1.6, (150, 30, 60))]),
 "torta_tres_leches": lambda: cake_((246, 226, 170), (252, 248, 238), (250, 244, 232)), "panqueque_manjar": pancake_,
 "pan_amasado": lambda: loaf((214, 160, 90), False), "marraqueta": marraqueta, "hallulla": lambda: disc((222, 170, 100)), "pan_molde": pan_molde,
 "pizza": lambda: slice_((226, 170, 90), (250, 210, 90), (240, 190, 70), [(-1, -.4, (200, 50, 50)), (1.2, .6, (200, 50, 50)), (0, 2, (200, 50, 50)), (0.2, .6, (60, 140, 60))]),
 "sandwich_barros_luco": lambda: sandwich((220, 170, 100), [(120, 70, 40), (250, 220, 90), (120, 70, 40)]),
 "sandwich_ave_palta": lambda: sandwich((220, 170, 100), [(240, 230, 210), (110, 170, 70), (240, 230, 210)]),
 "churrasco_italiano": lambda: sandwich((220, 170, 100), [(120, 70, 40), (210, 50, 40), (110, 170, 70), (250, 240, 210)]),
 "hot_dog": lambda: hotdog((226, 180, 110), (200, 80, 60), (250, 210, 60)), "nuggets": nuggets_, "pollo_frito": drumstick, "tacos": taco, "sushi_roll": sushi, "humita": humita, "pastel_de_choclo": pastel,
 "cazuela": lambda: bowl((236, 186, 70), (90, 170, 70)), "porotos_granados": lambda: bowl((190, 150, 70), (210, 60, 50)), "lentejas": lambda: bowl((150, 96, 50), (230, 150, 50)), "sopa_de_pollo": lambda: bowl((240, 214, 120), (230, 150, 60)),
 "lasana": lambda: layered_slice([(1.0, (240, 200, 90)), (0.7, (200, 60, 40)), (0.7, (250, 220, 120)), (0.7, (200, 60, 40)), (0.9, (250, 210, 100))], (230, 190, 90)),
 "spaghetti": lambda: plate_((240, 214, 130), [(-1.4, -0.8, (190, 60, 40)), (0.4, 0.4, (190, 60, 40)), (-0.4, -1.6, (150, 40, 30))]),
 "arroz_con_pollo": lambda: plate_(WHITE, [(-1.6, -1, (214, 150, 70)), (0.6, 0.6, (90, 170, 70)), (-0.4, 1.2, (214, 150, 70)), (1.4, -1.2, (90, 170, 70))]),
 "ensalada": salad, "hamburger": hamburger, "french_fries": french_fries, "completo": completo, "salchipapas": salchipapas, "empanada": empanada, "sopaipilla": sopaipilla_, "sopaipilla_pebre": lambda: sopaipilla_(True), "queso": cheese_, "yogurt_frutilla": lambda: yogurt(PINK), "yogurt_vainilla": lambda: yogurt((250, 230, 150)),
 "cereal": lambda: cereal((230, 130, 40), (250, 210, 80)), "atun_lata": lambda: tin((220, 220, 226), BLU), "huevos": eggs,
}

ROUGH = {"empanada", "sopaipilla", "sopaipilla_pebre", "french_fries", "salchipapas", "palomitas", "caramelos", "croissant", "nuggets", "pollo_frito", "tacos", "ensalada", "sushi_roll", "humita", "pastel_de_choclo"}
def noise_tex(mats, seed, style):
    r = random.Random(seed); im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for name, (i, col) in mats.items():
        sx, sy = (i % 4) * 8, (i // 4) * 8
        a = 0.2 if style == "rough" else 0.08
        for y in range(8):
            for x in range(8):
                k = 1.0 + r.uniform(-a, a)
                if style == "layers" or (style == "rough" and name.startswith(("c", "n")) and False): k *= 1.0 + (0.12 if y % 3 == 0 else -0.06)
                im.putpixel((sx + x, sy + y), sh(col, k) + (255,))
        for _ in range(10 if style == "rough" else 3):
            x, y = r.randrange(8), r.randrange(8); f = r.choice((0.68, 1.25))
            im.putpixel((sx + x, sy + y), sh(col, f) + (255,))
            if style == "rough" and r.random() < .5: im.putpixel((sx + min(7, x + 1), sy + y), sh(col, f) + (255,))
    return im
def uv(i): sx, sy = (i % 4) * 4, (i // 4) * 4; return [sx + .5, sy + .5, sx + 3.5, sy + 3.5]
def mk_elements(m, dx, dy, dz):
    out = []
    for e in m.el:
        x0, y0, z0, x1, y1, z1 = e["b"]; i = m.mats[e["m"]][0]
        el = {"from": [round(x0 + dx, 3), round(y0 + dy, 3), round(z0 + dz, 3)], "to": [round(x1 + dx, 3), round(y1 + dy, 3), round(z1 + dz, 3)],
              "faces": {f: {"uv": uv(i), "texture": "#m"} for f in ("north", "south", "east", "west", "up", "down")}}
        if e["rot"]:
            ax, ang, o = e["rot"]; ang = ((ang + 45) % 90) - 45; ang = max(-45, min(45, round(ang / 22.5) * 22.5))
            if ang == 0: out.append(el); continue
            el["rotation"] = {"origin": [round(o[0] + dx, 3), round(o[1] + dy, 3), round(o[2] + dz, 3)], "axis": ax, "angle": ang}
        out.append(el)
    return out
def bbox(m):
    xs = [(e["b"][0], e["b"][3]) for e in m.el]; ys = [(e["b"][1], e["b"][4]) for e in m.el]; zs = [(e["b"][2], e["b"][5]) for e in m.el]
    return min(a for a, _ in xs), max(b for _, b in xs), min(a for a, _ in ys), max(b for _, b in ys), min(a for a, _ in zs), max(b for _, b in zs)
def disp(mx, hand=None):
    hand = hand or mx
    s = lambda v: [round(v, 3)] * 3
    return {"gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": s(min(2.8, 11 / mx))},
            "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": s(4.2 / mx)},
            "fixed": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": s(min(2.4, 9 / mx))},
            "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": s(5 / hand)},
            "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": s(5 / hand)},
            "firstperson_righthand": {"rotation": [10, 45, 0], "translation": [-2.5, 4.5, -1], "scale": s(4.6 / hand)},
            "firstperson_lefthand": {"rotation": [10, 225, 0], "translation": [-2.5, 4.5, -1], "scale": s(4.6 / hand)}}

ids = [o["id"] for o in json.load(open(os.path.join(D, "items.json"), encoding="utf-8"))]
missing = [i for i in ids if i not in S]; assert not missing, missing
FACE_Y = {"north": 0, "east": 90, "south": 180, "west": 270}
# comida que se sirve en plato (queda el plato vacio al terminar) y comida de tazon: se deja con clic derecho y se come a mordiscos.
PLATED = ["panqueque_manjar", "pan_amasado", "marraqueta", "hallulla", "pan_molde", "donut", "croissant", "muffin", "brownie", "sandwich_barros_luco",
          "sandwich_ave_palta", "churrasco_italiano", "hot_dog", "nuggets", "pollo_frito", "tacos", "sushi_roll", "humita", "spaghetti", "arroz_con_pollo",
          "hamburger", "french_fries", "completo", "salchipapas"]
OLD = {"hamburger", "french_fries", "completo", "salchipapas"}   # su modelo en el suelo es el original (ya trae su plato)
BOWLS = ["cazuela", "porotos_granados", "lentejas", "sopa_de_pollo", "ensalada", "pastel_de_choclo"]
BITES = {"hamburger": 4, "salchipapas": 5, "spaghetti": 4, "arroz_con_pollo": 4, "donut": 2}
BOWL_DROP = {"g", "v0", "v1", "v2", "v3", "v4", "v5", "dot", "gold"}      # adornos que se acaban con el primer bocado
BOWL_LOWER = {"content", "crust"}                                          # el contenido baja con el segundo
json.dump({i: {"bites": BITES.get(i, 3), "plate": i in PLATED} for i in PLATED + BOWLS}, open(os.path.join(D, "modes.json"), "w"), indent=1)
if os.path.exists(os.path.join(D, "plated.json")): os.remove(os.path.join(D, "plated.json"))
def drop_plate(m):
    m.el = [e for e in m.el if e["m"] not in ("plate", "plate2")]
def clone(m):
    c = M(); c.mats = dict(m.mats); c.el = [dict(e) for e in m.el]; return c
def clip_x(m, cut):
    out = []
    for e in m.el:
        b = list(e["b"])
        if e["rot"]:
            if (b[0] + b[3]) / 2 >= cut: out.append(e)
            continue
        if b[3] - max(b[0], cut) < 0.35: continue
        b[0] = max(b[0], cut); out.append(dict(e, b=tuple(b)))
    c = clone(m); c.el = out; return c
def bowl_stage(m, k):
    c = clone(m); out = []
    for e in c.el:
        if k >= 1 and e["m"] in BOWL_DROP: continue
        if k >= 2 and e["m"] in BOWL_LOWER:
            b = list(e["b"])
            if b[4] - b[1] > 0.3 and b[1] > 2.0: b[4] = max(b[1] + 0.1, b[4] - 0.55)
            e = dict(e, b=tuple(b))
        out.append(e)
    c.el = out; return c
parts = []
for n, id_ in enumerate(ids):
    m = S[id_]()
    plated = id_ in PLATED
    isbowl = id_ in BOWLS
    nb = BITES.get(id_, 3) if (plated or isbowl) else 0
    if plated and id_ in ("spaghetti", "arroz_con_pollo"): drop_plate(m)
    x0, x1, y0, y1, z0, z1 = bbox(m)
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    hand = max(x1 - x0, y1 - y0, z1 - z0)
    mi = m
    if plated:
        mi = S[id_]()
        if id_ in ("spaghetti", "arroz_con_pollo"): drop_plate(mi)
        for e in mi.el:
            b = list(e["b"]); b[1] += 0.55; b[4] += 0.55; e["b"] = tuple(b)
            if e["rot"]: ax, ang, o = e["rot"]; e["rot"] = (ax, ang, (o[0], o[1] + 0.55, o[2]))
        mi.slot("plate", (238, 238, 242)); mi.slot("plate2", (216, 218, 226))
        mi.cyl(cx, cz, 6.0, 0, 0.35, "plate"); mi.cyl(cx, cz, 4.6, 0.35, 0.55, "plate2")
    ix0, ix1, iy0, iy1, iz0, iz1 = bbox(mi)
    icx, icy, icz = (ix0 + ix1) / 2, (iy0 + iy1) / 2, (iz0 + iz1) / 2
    mxg = max(ix1 - ix0, iy1 - iy0, iz1 - iz0)
    style = "layers" if id_ == "croissant" else ("rough" if id_ in ROUGH else "soft")
    allm = dict(mi.mats)
    for k, v in m.mats.items(): allm.setdefault(k, v)
    assert len(allm) <= 16, (id_, len(allm))
    mi.mats = allm; m.mats = allm
    noise_tex(allm, n, style).save(os.path.join(A, "textures/item/menu", id_ + "_m.png"))
    tex = {"m": f"cocteleria:item/menu/{id_}_m", "particle": f"cocteleria:item/menu/{id_}_m"}
    json.dump({"textures": tex, "elements": mk_elements(mi, 8 - icx, 8 - icy, 8 - icz), "display": disp(mxg, hand)}, open(os.path.join(A, "models/item", id_ + ".json"), "w"), indent=1)
    floor = 0.52 if plated else 0
    for k in range(max(1, nb)):
        mk = m
        if nb and k:
            mk = bowl_stage(m, k) if isbowl else clip_x(m, x0 + (x1 - x0) * k / nb)
        name = id_ if k == 0 else f"{id_}_{k}"
        json.dump({"textures": tex, "elements": mk_elements(mk, 8 - cx, floor - y0, 8 - cz)}, open(os.path.join(A, "models/block/food", name + ".json"), "w"), indent=1)
        for f, y in FACE_Y.items():
            a = {"model": f"cocteleria:block/old_food/{id_}_{k}" if id_ in OLD else f"cocteleria:block/food/{name}"}
            if y: a["y"] = y
            when = {"item": str(n), "facing": f}
            if nb: when["bites"] = str(k)
            parts.append({"when": when, "apply": a})
plated_idx = "|".join(str(ids.index(i)) for i in PLATED if i not in OLD)
parts.insert(0, {"when": {"item": plated_idx}, "apply": {"model": "cocteleria:block/plate"}})
json.dump({"multipart": parts}, open(os.path.join(A, "blockstates/placed_food.json"), "w"), indent=1)
lang = {"block.cocteleria.placed_food": "Comida servida", "cocteleria.msg.food_placed": "Comida servida. Clic derecho para comer; agachado con la mano vacía para recogerla.",
        "cocteleria.msg.not_hungry": "No tienes hambre.", "cocteleria.tooltip.food_place": "Agachado + clic en una mesa para dejarlo servido."}
for n in ("es_cl", "es_es", "en_us"):
    p = os.path.join(A, "lang", n + ".json"); d = json.load(open(p, encoding="utf-8")); d.update(lang)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(ids), "modelos 3D")
