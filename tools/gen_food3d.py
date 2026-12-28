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

# ---------------- realismo: proporciones, colores y formas de la comida real ----------------
def hcyl(m, x0, x1, y, z, r, mat, col=None):
    m.box(x0, y - r * .55, z - r, x1, y + r * .55, z + r, mat, col); m.box(x0, y - r, z - r * .55, x1, y + r, z + r * .55, mat); m.box(x0, y - r * .86, z - r * .86, x1, y + r * .86, z + r * .86, mat)
def disk_rows(m, cx, cz, R, y0, y1, mat, hole=0.0, col=None):
    """Disco (o anillo si hole>0) hecho con filas de 1 px: silueta redonda real."""
    first = True
    for i in range(int(-R), int(R) + 1):
        dz = i + .5
        if abs(dz) >= R: continue
        wo = math.sqrt(R * R - dz * dz); wi = math.sqrt(hole * hole - dz * dz) if abs(dz) < hole else 0
        if wi > 0:
            m.box(cx - wo, y0, cz + dz - .5, cx - wi, y1, cz + dz + .5, mat, col if first else None); first = False
            m.box(cx + wi, y0, cz + dz - .5, cx + wo, y1, cz + dz + .5, mat)
        else:
            m.box(cx - wo, y0, cz + dz - .5, cx + wo, y1, cz + dz + .5, mat, col if first else None); first = False

def marraqueta_r():
    m = mm(crust=(206, 140, 70), top=(232, 176, 98), flour=(246, 224, 176), crease=(128, 76, 36), tip=(176, 110, 52))
    N = 10
    for side, zc in ((-1, 6.55), (1, 9.45)):
        for xi in range(N):
            t = math.sin(math.pi * (xi + .5) / N) ** .55
            hw = 0.35 + 1.45 * t; h = 0.9 + 2.2 * t; x = 3 + xi * 1.0
            mat = "tip" if xi in (0, N - 1) else "crust"
            m.box(x, 0, zc - hw, x + 1.0, h * .6, zc + hw, mat)
            m.box(x, h * .6, zc - hw + .15, x + 1.0, h, zc + hw - .15, "top")
            if xi % 2 == 0 and 0 < xi < N - 1: m.box(x + .2, h, zc - hw * .45, x + .8, h + .12, zc + hw * .45, "flour")
    m.box(3.3, 0.5, 7.85, 12.7, 2.9, 8.15, "crease")                 # la hendidura central que separa las dos mitades
    return m
def hallulla_r():
    m = mm(crust=(220, 166, 92), top=(238, 198, 130), dot=(166, 108, 52), flour=(248, 232, 196), edge=(190, 134, 66))
    m.cyl(8, 8, 4.9, 0, 0.8, "edge"); m.cyl(8, 8, 4.6, 0.8, 1.4, "crust"); m.cyl(8, 8, 4.0, 1.4, 1.75, "top"); m.cyl(8, 8, 2.2, 1.75, 1.85, "flour")
    for dx, dz in ((-1.8, -1.2), (0, -1.5), (1.8, -1.2), (-2.4, 0.2), (-0.6, 0.1), (1.2, 0.2), (2.6, 0.3), (-1.6, 1.6), (0.3, 1.8), (2, 1.6)):
        m.box(8 + dx, 1.85, 8 + dz, 8 + dx + .55, 1.95, 8 + dz + .55, "dot")           # pinchazos con tenedor
    return m
def amasado_r():
    m = mm(base=(176, 118, 60), crust=(210, 152, 82), top=(228, 178, 104), flour=(246, 232, 200), cut=(140, 86, 40))
    m.cyl(8, 8, 4.4, 0, 0.8, "base"); m.cyl(8, 8, 4.7, 0.8, 1.9, "crust"); m.cyl(8, 8, 4.1, 1.9, 2.8, "crust"); m.cyl(8, 8, 3.2, 2.8, 3.4, "top"); m.cyl(8, 8, 1.9, 3.4, 3.7, "top")
    for dx, dz in ((-1.4, -.6), (.6, 1.2), (1.5, -1.0), (-.2, .1)): m.box(8 + dx, 3.7, 8 + dz, 8 + dx + .9, 3.78, 8 + dz + .5, "flour")
    m.box(5.6, 3.0, 7.9, 10.4, 3.5, 8.1, "cut"); return m
def pan_molde_r():
    m = mm(crust=(186, 124, 58), side=(222, 172, 96), dome=(206, 144, 70), crumb=(248, 228, 176), hole=(230, 206, 150))
    m.box(5, 0, 5.6, 11, 4.4, 10.4, "side"); m.box(4.7, 4.4, 5.3, 11.3, 5.7, 10.7, "dome")           # el pan "hongo" sobresale del molde
    m.box(5.2, 5.7, 5.6, 10.8, 6.5, 10.4, "crust"); m.box(6.2, 6.5, 6.2, 9.8, 6.8, 9.8, "crust")
    m.box(5.0, 0.4, 5.55, 11.0, 4.3, 5.6, "crumb"); m.box(5.0, 4.4, 5.25, 11.0, 5.7, 5.3, "crumb")      # rebanada cortada al frente
    for dx, dy in ((-1.6, 1.5), (0.3, 2.8), (1.8, 1.0), (-0.3, 0.8)): m.box(8 + dx, dy, 5.5, 8 + dx + .4, dy + .3, 5.56, "hole")
    return m
def donut_r(col, icing):
    m = mm(dough=col, dough2=sh(col, 1.18), icing=icing, spr=WHITE, spr2=(250, 220, 60), spr3=(90, 170, 230), ring=sh(col, 1.3))
    disk_rows(m, 8, 8, 4.7, 0, 1.0, "dough", 1.5)
    disk_rows(m, 8, 8, 4.9, 1.0, 1.7, "ring", 1.4)                       # franja clara del ecuador (la masa sin glasear)
    disk_rows(m, 8, 8, 4.3, 1.7, 2.3, "icing", 1.9)                      # glaseado, deja un borde de masa a la vista
    disk_rows(m, 8, 8, 3.4, 2.3, 2.45, "icing", 2.4)
    R = random.Random(3)
    for i in range(14):
        a = R.uniform(0, 6.28); r = R.uniform(2.3, 3.9); x, z = 8 + math.cos(a) * r, 8 + math.sin(a) * r
        m.box(x, 2.45 if r < 3.6 else 2.3, z, x + .75, 2.57 if r < 3.6 else 2.42, z + .3, ("spr", "spr2", "spr3")[i % 3], None, ("y", R.choice((0, 22.5, 45)), (x, 2.4, z)))
    return m
def muffin_r(top):
    m = mm(paper=(222, 196, 150), paper2=(188, 150, 104), top=top, crack=sh(top, .62), light=sh(top, 1.2), chip=(70, 40, 28), berry=(70, 60, 140))
    m.taper(8, 8, 2.3, 2.9, 0, 3.0, "paper", None, 3)
    for k in range(5):                                                   # pliegues del capacillo
        o = -2.0 + k * 1.0
        m.box(8 + o, 0, 8 - 2.62 - .05, 8 + o + .35, 3.0, 8 - 2.5, "paper2"); m.box(8 + o, 0, 8 + 2.5, 8 + o + .35, 3.0, 8 + 2.62 + .05, "paper2")
        m.box(8 - 2.62 - .05, 0, 8 + o, 8 - 2.5, 3.0, 8 + o + .35, "paper2"); m.box(8 + 2.5, 0, 8 + o, 8 + 2.62 + .05, 3.0, 8 + o + .35, "paper2")
    m.cyl(8, 8, 3.7, 3.0, 4.2, "top"); m.cyl(8, 8, 3.2, 4.2, 5.1, "top"); m.cyl(8, 8, 2.3, 5.1, 5.7, "light"); m.cyl(8, 8, 1.2, 5.7, 5.95, "light")
    m.box(7.6, 5.95, 6.2, 8.1, 6.0, 9.8, "crack"); m.box(5.8, 5.2, 7.9, 10.2, 5.25, 8.3, "crack")       # grieta de la cupula
    for i, (dx, dz) in enumerate(((-1.8, -1.4), (1.6, -1.2), (-0.9, 1.7), (2.1, 1.0), (0.2, -2.2))): m.box(8 + dx, 5.1, 8 + dz, 8 + dx + .7, 5.45, 8 + dz + .7, "chip" if i % 2 else "berry")
    return m
def brownie_r():
    m = mm(body=(78, 44, 30), fudge=(58, 32, 22), crust=(104, 62, 42), crack=(46, 24, 16), nut=(168, 124, 76), sugar=WHITE)
    m.box(4.3, 0, 5.2, 11.7, 1.0, 10.8, "fudge"); m.box(4.3, 1.0, 5.2, 11.7, 2.7, 10.8, "body"); m.box(4.2, 2.7, 5.1, 11.8, 3.15, 10.9, "crust")
    for x0, z0, x1, z1 in ((5, 7.4, 9.6, 7.6), (8.4, 5.8, 8.6, 9.6), (6.2, 9.2, 11, 9.4), (10, 6.2, 10.2, 8.6)): m.box(x0, 3.15, z0, x1, 3.22, z1, "crack")
    for dx, dz in ((-1.6, -1.2), (1.4, -1.6), (0.2, 0.9), (2.0, 1.6), (-1.8, 1.4)): m.box(8 + dx, 3.15, 8 + dz, 8 + dx + 1.1, 3.55, 8 + dz + .9, "nut", None, ("y", 22.5, (8 + dx, 3.2, 8 + dz)))
    for dx, dz in ((-.4, -.4), (1.0, 1.9), (-2.2, .2)): m.box(8 + dx, 3.15, 8 + dz, 8 + dx + .4, 3.2, 8 + dz + .3, "sugar")
    return m
def panqueque_r():
    m = mm(cr=(230, 182, 104), cr2=(246, 208, 140), spot=(178, 116, 58), manjar=(168, 98, 44), manjar2=(198, 128, 60), sugar=WHITE)
    for k in range(3):
        disk_rows(m, 8 + (k - 1) * .25, 8 + (1 - k) * .2, 4.6, k * .6, k * .6 + .5, "cr" if k % 2 == 0 else "cr2")    # panqueques apilados, finitos
        disk_rows(m, 8 + (k - 1) * .25, 8 + (1 - k) * .2, 4.2, k * .6 + .5, k * .6 + .6, "spot")
    y = 1.8                                                                                       # el de arriba va doblado a la mitad con manjar
    for i in range(-4, 5):
        w = math.sqrt(max(0, 4.4 ** 2 - (i + .5) ** 2))
        if w < .4: continue
        m.box(8 + i - .5, y, 8 - w * .85, 8 + i + .5, y + .5, 8 + w * .85, "cr2" if i % 2 else "cr")
    for z0, x0, x1 in ((6.2, 5.0, 11.0), (8.0, 4.6, 11.4), (9.8, 5.0, 11.0)): m.box(x0, y + .5, z0, x1, y + .62, z0 + .45, "manjar" if z0 != 8.0 else "manjar2")
    for dx, dz in ((-2.4, -1.2), (0.6, 1.4), (2.4, -0.6), (-0.8, 0.1)): m.box(8 + dx, y + .62, 8 + dz, 8 + dx + .6, y + .68, 8 + dz + .5, "sugar")
    return m
def bun_sandwich(bread, layers, sesame=False):
    m = mm(bread=bread, top=sh(bread, 1.1), crumb=sh(bread, 1.22), seed=(250, 236, 200))
    m.cyl(8, 8, 3.6, 0, 1.3, "bread"); y = 1.3
    R = random.Random(len(layers) * 7)
    for i, (c, th) in enumerate(layers):
        m.slot(f"f{i}", c)
        for k in range(3):                                               # relleno con borde irregular que se asoma
            ang = R.choice((0, 22.5, -22.5)); dx, dz = R.uniform(-.4, .4), R.uniform(-.4, .4); wdt = R.uniform(3.4, 4.4)
            m.box(8 + dx - wdt, y + th * k * .0, 8 + dz - wdt * .55 + k * .3, 8 + dx + wdt, y + th, 8 + dz + wdt * .55 + k * .3, f"f{i}", None, ("y", ang, (8, y, 8)) if ang else None)
        y += th
    m.cyl(8, 8, 3.7, y, y + 0.5, "crumb"); m.cyl(8, 8, 3.7, y + 0.5, y + 1.5, "top"); m.cyl(8, 8, 3.2, y + 1.5, y + 2.2, "top"); m.cyl(8, 8, 2.2, y + 2.2, y + 2.55, "top")
    return m
def taco_r():
    m = mm(shell=(232, 190, 96), shell2=(206, 158, 68), lett=(106, 176, 66), lett2=(150, 206, 90), tom=(206, 56, 46), meat=(116, 70, 42), cheese=(250, 208, 70), cream=(250, 246, 232))
    m.box(3.4, 0, 6.3, 12.6, 0.9, 9.7, "shell2")                                        # fondo curvo
    for y0, y1, a0, a1 in ((0.9, 2.1, 5.8, 6.5), (2.1, 3.3, 5.3, 6.0), (3.3, 4.5, 4.9, 5.6)):   # paredes de la tortilla doblada, abren hacia arriba
        m.box(3.4, y0, a0, 12.6, y1, a1, "shell"); m.box(3.4, y0, 16 - a1, 12.6, y1, 16 - a0, "shell")
    m.box(3.6, 0.9, 6.5, 12.4, 2.0, 9.5, "meat")
    for i in range(7):
        m.box(3.8 + i * 1.2, 1.9, 6.0 + (i % 3) * .8, 5.2 + i * 1.2, 3.0 + (i % 2) * .5, 7.2 + (i % 3) * .8, "lett" if i % 2 else "lett2", None, ("y", 22.5 * (i % 3 - 1), (4.5 + i * 1.2, 2.2, 8)))
    for x in (5.0, 8.4): m.box(x, 2.9, 7.2, x + 1.3, 3.7, 8.6, "tom")
    m.box(6.6, 3.1, 7.0, 8.2, 3.4, 9.0, "cheese"); m.box(10.0, 3.1, 7.3, 11.4, 3.4, 8.7, "cheese"); m.box(4.4, 3.5, 7.7, 11.8, 3.62, 8.2, "cream")
    return m
def sushi_r():
    m = mm(nori=(24, 34, 28), rice=(248, 246, 238), sal=(244, 122, 86), avo=(124, 176, 76), cuc=(150, 200, 120), wasabi=(120, 190, 70), ginger=(244, 170, 176), board=(200, 160, 100))
    m.box(2.6, 0, 3.8, 13.4, 0.6, 12.2, "board")
    k = 0
    for row, z in enumerate((6.1, 9.9)):
        for col, x in enumerate((5.0, 8.0, 11.0)):
            m.cyl(x, z, 1.3, 0.6, 2.7, "nori"); m.cyl(x, z, 1.05, 2.7, 2.78, "rice"); m.cyl(x, z, 0.62, 2.78, 2.86, ("sal", "avo", "cuc")[(col + row) % 3]); k += 1
    m.cyl(12.2, 4.4, 0.7, 0.6, 1.6, "wasabi"); m.box(11.4, 0.6, 11.0, 12.8, 1.0, 12.0, "ginger"); m.box(11.5, 1.0, 11.2, 12.6, 1.3, 11.9, "ginger")
    return m
def chicken_r():
    m = mm(crust=(204, 132, 50), crisp=(228, 160, 68), dark=(150, 88, 32), bone=(244, 236, 220), bone2=(222, 210, 186))
    hcyl(m, 3.6, 7.0, 2.6, 8, 2.5, "crust"); hcyl(m, 7.0, 9.4, 2.2, 8, 1.8, "crust"); hcyl(m, 9.4, 11.0, 1.8, 8, 1.1, "crust")
    m.box(4.3, 4.6, 6.6, 6.6, 5.3, 9.4, "crisp"); m.box(7.4, 3.8, 6.8, 9.0, 4.2, 9.2, "crisp"); m.box(3.8, 0.5, 6.3, 5.0, 1.6, 8.0, "dark"); m.box(6.5, 0.4, 8.2, 8.0, 1.2, 9.8, "dark")
    for dx, dy, dz in ((4.8, 5.3, 7.0), (6.0, 5.1, 8.8), (8.0, 4.2, 7.5), (5.2, 3.6, 9.9)): m.box(dx, dy, dz, dx + .8, dy + .45, dz + .6, "crisp", None, ("y", 22.5, (dx, dy, dz)))
    hcyl(m, 11.0, 13.2, 1.5, 8, 0.5, "bone"); m.cyl(13.4, 7.6, 0.75, 0.9, 2.0, "bone2"); m.cyl(13.4, 8.5, 0.75, 0.9, 2.0, "bone2"); return m
def humita_r():
    m = mm(husk=(196, 204, 106), husk2=(158, 170, 74), husk3=(224, 220, 150), twine=(176, 140, 84), inside=(244, 220, 120))
    for xi, (hw, h) in enumerate(((1.1, 1.0), (1.8, 1.7), (2.2, 2.3), (2.4, 2.6), (2.4, 2.6), (2.4, 2.6), (2.2, 2.3), (1.8, 1.7), (1.1, 1.0))):
        x = 3.2 + xi * 1.05
        m.box(x, 0, 8 - hw, x + 1.05, h * .6, 8 + hw, "husk"); m.box(x, h * .6, 8 - hw + .1, x + 1.05, h, 8 + hw - .1, "husk2" if xi % 2 else "husk3")
    for z in (7.0, 8.4): m.box(3.4, 2.6, z, 12.6, 2.78, z + .2, "husk2")
    m.box(4.55, 0, 6.4, 5.0, 1.9, 9.6, "twine"); m.box(11.0, 0, 6.4, 11.45, 1.9, 9.6, "twine")                     # amarras
    for k, z in enumerate((6.6, 7.8, 8.9)): m.box(1.8 - k * .2, 0, z, 3.4, .4 + k * .1, z + .7, "husk3", None, ("y", 22.5 * (k - 1), (3.4, 0, z))); m.box(12.4, 0, z, 14.2 + k * .2, .4 + k * .1, z + .7, "husk3", None, ("y", 22.5 * (1 - k), (12.4, 0, z)))
    return m
def pastel_r():
    m = mm(clay=(92, 58, 44), clay2=(122, 82, 58), crust=(238, 196, 84), gold=(214, 150, 50), burnt=(150, 92, 34), cream=(250, 232, 170), olive=(40, 36, 44))
    m.taper(8, 8, 3.0, 4.6, 0, 2.7, "clay", None, 3); m.cyl(8, 8, 4.8, 2.5, 3.1, "clay2")
    m.cyl(8, 8, 4.1, 3.1, 3.5, "crust"); m.cyl(8, 8, 3.2, 3.5, 3.75, "gold")
    for dx, dz, w in ((-1.8, -1.2, 1.6), (1.4, .8, 1.8), (-.4, 1.9, 1.2), (2.0, -1.8, 1.0)): m.box(8 + dx, 3.75, 8 + dz, 8 + dx + w, 3.85, 8 + dz + w * .7, "burnt")
    m.box(6.0, 3.6, 7.6, 10.4, 3.7, 8.2, "cream"); m.box(6.8, 3.85, 9.4, 7.5, 4.0, 10.0, "olive"); return m
def cazuela_r():
    m = mm(dish=(236, 232, 222), dish2=(206, 200, 190), content=(232, 196, 96), corn=(250, 214, 70), cornd=(206, 160, 40), pot=(240, 226, 176), zap=(232, 136, 40), meat=(168, 100, 60), g=(90, 170, 70), g2=(60, 130, 50))
    m.cyl(8, 8, 2.4, 0, 0.7, "dish2"); m.taper(8, 8, 2.8, 4.0, 0.7, 3.6, "dish", None, 3); m.cyl(8, 8, 4.1, 3.3, 3.7, "dish2"); m.cyl(8, 8, 3.4, 3.5, 3.9, "content")
    m.box(6.4, 3.9, 3.8, 9.6, 5.6, 5.6, "corn"); m.box(6.2, 3.8, 3.7, 9.8, 4.1, 5.7, "cornd")                         # trozo de choclo al borde
    for x in (6.9, 7.9, 8.9): m.box(x, 5.6, 4.0, x + .5, 5.72, 5.4, "cornd")
    m.box(9.0, 3.9, 8.6, 11.0, 5.0, 10.6, "pot", None, ("y", 22.5, (10, 4, 9.6))); m.box(5.0, 3.9, 8.4, 6.9, 4.8, 10.0, "zap", None, ("y", -22.5, (6, 4, 9))); m.box(6.8, 3.9, 6.4, 8.8, 5.2, 8.0, "meat")
    for dx, dz in ((-1.9, 1.1), (1.2, 2.1), (0.4, -.6)): m.box(8 + dx, 3.9, 8 + dz, 8 + dx + .9, 4.3, 8 + dz + .5, "g", None, ("y", 22.5, (8 + dx, 4, 8 + dz)))
    for dx, dz in ((-.4, 2.6), (1.9, -1.4)): m.box(8 + dx, 3.9, 8 + dz, 8 + dx + .6, 4.1, 8 + dz + .5, "g2")
    return m
def lasagna_r():
    m = layered_slice([(0.9, (238, 204, 120)), (0.8, (190, 64, 44)), (0.55, (250, 238, 200)), (0.8, (176, 56, 40)), (0.55, (250, 238, 200)), (0.8, (190, 64, 44)), (0.7, (238, 204, 120))], (232, 190, 90))
    m.slot("topc", (226, 168, 62)); m.slot("burn", (156, 96, 36)); m.slot("herb", (70, 140, 60))
    m.wedge("topc", 5.5, 6.0, 3.8, 4.6, 7.0)
    for dx, dz in ((-1.4, 1.2), (1.2, 3.0), (-.2, 4.6), (1.5, 5.4)): m.box(8 + dx, 6.0, 4.6 + dz, 8 + dx + 1.2, 6.15, 4.6 + dz + .8, "burn")
    m.box(7.6, 6.1, 6.0, 8.4, 6.3, 6.6, "herb"); return m
def spaghetti_r():
    m = mm(pasta=(244, 212, 120), pasta2=(226, 184, 84), sauce=(188, 58, 38), sauce2=(150, 36, 28), basil=(70, 150, 60), cheese=(250, 240, 200), ball=(120, 64, 40))
    for i, (r, y0, y1) in enumerate(((3.6, 0, 0.9), (3.1, 0.9, 1.7), (2.5, 1.7, 2.4), (1.7, 2.4, 2.9))):
        m.cyl(8, 8, r, y0, y1, "pasta" if i % 2 == 0 else "pasta2")
    for i in range(7): a = i * 0.9; m.box(8 + math.cos(a) * 2.7 - .4, 1.3 + (i % 2) * .4, 8 + math.sin(a) * 2.7 - .4, 8 + math.cos(a) * 2.7 + .4, 1.9 + (i % 2) * .4, 8 + math.sin(a) * 2.7 + .4, "pasta2")
    m.cyl(8, 8, 1.6, 2.9, 3.3, "sauce"); m.cyl(8, 8, 1.0, 3.3, 3.5, "sauce2")
    m.cyl(10.0, 6.6, 0.85, 1.5, 2.6, "ball"); m.cyl(6.2, 9.8, 0.85, 1.6, 2.7, "ball")
    m.box(7.2, 3.5, 7.4, 8.6, 3.62, 8.3, "basil", None, ("y", 22.5, (8, 3.5, 8))); m.box(7.5, 3.55, 8.3, 8.7, 3.67, 8.8, "basil"); m.box(8.8, 3.4, 8.8, 9.6, 3.46, 9.4, "cheese")
    return m
def arroz_r():
    m = mm(rice=(250, 248, 238), rice2=(236, 232, 216), pea=(96, 176, 70), carrot=(240, 138, 40), meat=(206, 132, 60), meat2=(228, 162, 82), bone=(244, 236, 220), pep=(214, 50, 44))
    m.cyl(8, 8, 3.6, 0, 1.0, "rice"); m.cyl(8, 8, 3.1, 1.0, 1.9, "rice2"); m.cyl(8, 8, 2.4, 1.9, 2.5, "rice")
    for i, (dx, dz) in enumerate(((-2.0, -1.0), (.2, 1.6), (1.8, -.8), (-.6, -.2), (-1.2, 2.2), (2.4, 1.2), (0.8, -2.2))): m.box(8 + dx, 2.0 + (i % 2) * .5, 8 + dz, 8 + dx + .6, 2.6 + (i % 2) * .5, 8 + dz + .6, "pea" if i % 2 else "carrot")
    m.box(6.2, 2.4, 6.2, 9.8, 3.6, 8.6, "meat", None, ("y", 22.5, (8, 3, 7.4))); m.box(6.4, 3.6, 6.4, 9.4, 4.0, 8.4, "meat2", None, ("y", 22.5, (8, 3, 7.4))); m.box(9.4, 2.6, 7.2, 11.6, 3.2, 7.9, "bone")
    m.box(7.0, 2.5, 9.2, 8.6, 2.95, 9.8, "pep"); return m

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
 "paleta_helado": lambda: popsicle(PINK), "helado_cono": lambda: cone_((250, 230, 190)), "donut": lambda: donut_r((222, 168, 98), PINK), "croissant": croissant_, "muffin": lambda: muffin_r((206, 150, 84)),
 "brownie": brownie_r, "kuchen": lambda: slice_((214, 170, 100), (240, 220, 160), (210, 60, 90), [(-1.2, -.5, (150, 30, 60)), (1.2, .2, (150, 30, 60)), (0, 1.6, (150, 30, 60))]),
 "torta_tres_leches": lambda: cake_((246, 226, 170), (252, 248, 238), (250, 244, 232)), "panqueque_manjar": panqueque_r,
 "pan_amasado": amasado_r, "marraqueta": marraqueta_r, "hallulla": hallulla_r, "pan_molde": pan_molde_r,
 "pizza": lambda: slice_((226, 170, 90), (250, 210, 90), (240, 190, 70), [(-1, -.4, (200, 50, 50)), (1.2, .6, (200, 50, 50)), (0, 2, (200, 50, 50)), (0.2, .6, (60, 140, 60))]),
 "sandwich_barros_luco": lambda: bun_sandwich((226, 178, 104), [((126, 72, 42), 0.7), ((252, 214, 84), 0.5), ((136, 80, 46), 0.7)]),
 "sandwich_ave_palta": lambda: bun_sandwich((226, 178, 104), [((246, 236, 216), 0.7), ((126, 176, 76), 0.6), ((250, 246, 232), 0.35)]),
 "churrasco_italiano": lambda: bun_sandwich((226, 178, 104), [((126, 72, 42), 0.7), ((208, 54, 44), 0.5), ((124, 174, 72), 0.6), ((250, 246, 232), 0.3)]),
 "hot_dog": lambda: hotdog((226, 180, 110), (200, 80, 60), (250, 210, 60)), "nuggets": nuggets_, "pollo_frito": chicken_r, "tacos": taco_r, "sushi_roll": sushi_r, "humita": humita_r, "pastel_de_choclo": pastel_r,
 "cazuela": cazuela_r, "porotos_granados": lambda: bowl((190, 150, 70), (210, 60, 50)), "lentejas": lambda: bowl((150, 96, 50), (230, 150, 50)), "sopa_de_pollo": lambda: bowl((240, 214, 120), (230, 150, 60)),
 "lasana": lasagna_r,
 "spaghetti": spaghetti_r,
 "arroz_con_pollo": arroz_r,
 "ensalada": salad, "hamburger": hamburger, "french_fries": french_fries, "completo": completo, "salchipapas": salchipapas, "empanada": empanada, "sopaipilla": sopaipilla_, "sopaipilla_pebre": lambda: sopaipilla_(True), "queso": cheese_, "yogurt_frutilla": lambda: yogurt(PINK), "yogurt_vainilla": lambda: yogurt((250, 230, 150)),
 "cereal": lambda: cereal((230, 130, 40), (250, 210, 80)), "atun_lata": lambda: tin((220, 220, 226), BLU), "huevos": eggs,
}

ROUGH = {"marraqueta", "hallulla", "pan_amasado", "brownie", "spaghetti", "arroz_con_pollo", "cazuela", "lasana", "muffin", "empanada", "sopaipilla", "sopaipilla_pebre", "french_fries", "salchipapas", "palomitas", "caramelos", "croissant", "nuggets", "pollo_frito", "tacos", "ensalada", "sushi_roll", "humita", "pastel_de_choclo"}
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
