"""Menu de comida para cafeterias, restaurantes, supermercados y tiendas: iconos 16x16, catalogo JSON y textos."""
import json, os, math
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria"); D = os.path.join(ROOT, "data", "cocteleria", "menu")
os.makedirs(D, exist_ok=True)
for p in ("textures/item", "models/item", "lang"): os.makedirs(os.path.join(A, p), exist_ok=True)

def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])
OUT = (38, 28, 24)
class Cv:
    def __init__(s): s.im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def p(s, x, y, c):
        if 0 <= x < 16 and 0 <= y < 16: s.im.putpixel((x, y), tuple(c[:3]) + (255,))
    def r(s, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.p(x, y, c)
    def poly(s, pts, c):
        m = Image.new("L", (16, 16), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
        for y in range(16):
            for x in range(16):
                if m.getpixel((x, y)) > 127: s.p(x, y, c)
    def ell(s, x0, y0, x1, y1, c):
        m = Image.new("L", (16, 16), 0); ImageDraw.Draw(m).ellipse([x0, y0, x1, y1], fill=255)
        for y in range(16):
            for x in range(16):
                if m.getpixel((x, y)) > 127: s.p(x, y, c)
    def outline(s):
        src = s.im.copy()
        for y in range(16):
            for x in range(16):
                if src.getpixel((x, y))[3] == 0:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < 16 and 0 <= ny < 16 and src.getpixel((nx, ny))[3] > 0:
                            s.im.putpixel((x, y), (30, 22, 20, 255)); break
    def shade(s):
        src = s.im.copy()
        for y in range(16):
            for x in range(16):
                px = src.getpixel((x, y))
                if px[3] == 0: continue
                up = y == 0 or src.getpixel((x, y - 1))[3] == 0
                lf = x == 0 or src.getpixel((x - 1, y))[3] == 0
                dn = y == 15 or src.getpixel((x, y + 1))[3] == 0
                rt = x == 15 or src.getpixel((x + 1, y))[3] == 0
                k = 1.0
                if up or lf: k = 1.18
                if dn or rt: k = 0.82
                s.im.putpixel((x, y), tuple(min(255, int(v * k)) for v in px[:3]) + (255,))
    def save(s, name):
        s.shade(); s.outline()
        s.im.save(os.path.join(A, "textures/item", name + ".png"))
        json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"cocteleria:item/{name}"}}, open(os.path.join(A, "models/item", name + ".json"), "w"))

SILVER = (190, 194, 202); WHITE = (244, 242, 236); BROWN = (122, 78, 44)
def hl(c, x, y0, y1, k=1.3):
    for y in range(y0, y1 + 1): c.p(x, y, sh(tuple(c.im.getpixel((x, y))[:3]), k))

def can(body, accent, slim=False):
    c = Cv(); x0, x1 = (6, 9) if slim else (5, 10)
    c.r(x0, 3, x1, 13, body); c.r(x0, 3, x1, 3, SILVER); c.r(x0, 13, x1, 13, SILVER)
    c.r(x0, 6, x1, 9, accent); c.p((x0 + x1) // 2, 8, WHITE); c.p((x0 + x1) // 2 + 1, 7, WHITE); return c
def bottle(body, cap, label=WHITE, liquid=None):
    c = Cv(); c.r(7, 2, 8, 5, liquid or body); c.r(6, 6, 9, 13, liquid or body); c.r(5, 7, 10, 12, liquid or body)
    c.r(7, 1, 8, 1, cap); c.r(5, 8, 10, 10, label); c.r(5, 9, 10, 9, body); c.p(6, 4, WHITE); return c
def carton(body, accent):
    c = Cv(); c.r(4, 6, 11, 14, body); c.poly([(4, 6), (8, 2), (11, 6)], sh(body, 1.1)); c.r(4, 9, 11, 11, accent); c.r(6, 12, 9, 12, WHITE); return c
def cup(sleeve, coffee, lid=(60, 52, 50), foam=None, steam=True):
    c = Cv(); c.poly([(4, 5), (11, 5), (10, 14), (5, 14)], WHITE); c.r(4, 4, 11, 4, lid); c.r(5, 3, 10, 3, sh(lid, 1.2))
    c.poly([(4, 8), (11, 8), (10, 11), (5, 11)], sleeve)
    if steam:
        for y, x in ((1, 7), (0, 8), (1, 9)): c.p(x, y, (220, 220, 224))
    if foam: c.r(5, 4, 10, 4, foam)
    return c
def glass_cup(liquid, topc):
    c = Cv(); c.poly([(4, 4), (11, 4), (10, 14), (5, 14)], (220, 232, 240)); c.poly([(5, 6), (10, 6), (9, 13), (6, 13)], liquid)
    c.r(5, 4, 10, 5, topc); return c
def bag(body, accent, logo=(250, 230, 120)):
    c = Cv(); c.r(3, 3, 12, 14, body)
    for x in range(3, 13): c.p(x, 3 if x % 2 else 4, sh(body, 0.85)); c.p(x, 14 if x % 2 else 13, sh(body, 0.85))
    c.ell(5, 6, 10, 11, accent); c.ell(6, 7, 9, 10, logo); return c
def pack(body, accent):
    c = Cv(); c.r(4, 3, 11, 14, body); c.r(4, 6, 11, 11, accent); c.r(6, 8, 9, 9, WHITE); return c
def bar(wrap, stripe, end=True):
    c = Cv(); c.r(3, 6, 12, 10, wrap); c.r(3, 8, 12, 8, stripe)
    if end:
        for y in range(6, 11, 2): c.p(2, y, sh(wrap, .8)); c.p(13, y, sh(wrap, .8))
    return c
def disc(col, inner=None, ring=None, size=(3, 3, 12, 12)):
    c = Cv(); c.ell(*size, col)
    if inner: c.ell(size[0] + 2, size[1] + 2, size[2] - 2, size[3] - 2, inner)
    return c
def slice_(crust, fill, top, dots=None):
    c = Cv(); c.poly([(2, 4), (13, 4), (8, 14)], fill); c.r(2, 3, 13, 4, crust); c.poly([(3, 5), (12, 5), (8, 12)], top)
    for x, y, col in dots or (): c.p(x, y, col)
    return c
def sandwich(bread, filling, layers=(), fl=None):
    c = Cv(); c.ell(2, 3, 13, 7, bread); c.r(2, 6, 13, 7, sh(bread, 0.95))
    y = 8
    for col in (layers or (filling,)):
        c.r(2, y, 13, y, col); y += 1
    c.r(3, y, 12, y + 1, bread); c.ell(3, y - 1, 12, y + 3, sh(bread, 0.9)) if False else None
    return c
def bowl(content, garnish=None, steam=True, dish=(210, 200, 190)):
    c = Cv(); c.poly([(2, 8), (13, 8), (11, 14), (4, 14)], dish); c.ell(2, 6, 13, 10, content)
    if garnish:
        for x, y in ((5, 8), (8, 7), (10, 9), (7, 9)): c.p(x, y, garnish)
    if steam:
        for y, x in ((3, 6), (2, 7), (1, 8), (3, 9), (2, 10)): c.p(x, y, (230, 230, 232))
    return c
def plate(content, extra=None, top=None):
    c = Cv(); c.ell(1, 7, 14, 14, (236, 236, 240)); c.ell(3, 8, 12, 12, sh((236, 236, 240), .92)); c.ell(3, 6, 12, 11, content)
    for x, y, col in extra or (): c.p(x, y, col)
    return c
def loaf(col, cracks=True, size=(2, 5, 13, 12)):
    c = Cv(); c.ell(*size, col)
    if cracks:
        for x in (5, 7, 9): c.p(x, 7, sh(col, 0.7)); c.p(x + 1, 8, sh(col, 0.7))
    return c
def cone(scoop, wafer=(214, 168, 96)):
    c = Cv(); c.poly([(5, 8), (10, 8), (7, 15)], wafer); c.ell(4, 2, 11, 9, scoop)
    for x, y in ((6, 11), (8, 10), (7, 12)): c.p(x, y, sh(wafer, .8))
    return c
def popsicle(col, stick=(204, 164, 104)):
    c = Cv(); c.r(7, 11, 8, 15, stick); c.r(4, 1, 11, 10, col); c.r(4, 1, 11, 2, sh(col, 1.1)); c.r(4, 5, 11, 5, sh(col, .85)); return c
def drumstick(col=(214, 134, 56)):
    c = Cv(); c.ell(2, 2, 11, 10, col); c.r(9, 9, 11, 13, (240, 230, 214)); c.ell(9, 12, 12, 14, (240, 230, 214)); c.p(5, 4, sh(col, 1.3)); return c
def cheese():
    c = Cv(); c.poly([(2, 6), (14, 8), (14, 12), (2, 12)], (244, 200, 70)); c.poly([(2, 6), (10, 4), (14, 8)], (252, 224, 120))
    for x, y in ((5, 9), (9, 10), (11, 9)): c.p(x, y, (216, 164, 40)); return c
def tin(body, accent):
    c = Cv(); c.r(3, 6, 12, 12, body); c.r(3, 5, 12, 5, SILVER); c.r(3, 13, 12, 13, SILVER); c.r(3, 8, 12, 10, accent); c.p(7, 9, WHITE); c.p(8, 9, WHITE); return c
def cerealbox(body, accent):
    c = Cv(); c.r(3, 2, 12, 14, body); c.ell(5, 5, 10, 10, accent); c.p(7, 7, (250, 230, 120)); c.p(8, 8, (250, 230, 120)); c.r(3, 2, 12, 2, sh(body, 1.2)); return c
def donut(col, icing):
    c = Cv(); c.ell(2, 3, 13, 13, col); c.ell(3, 4, 12, 11, icing)
    for p in ((5, 6), (9, 5), (10, 8), (6, 9)): c.p(*p, (250, 250, 250))
    c.ell(6, 6, 9, 9, (0, 0, 0)); c.poly([(7, 7), (8, 7), (8, 8), (7, 8)], (0, 0, 0))
    # agujero transparente
    for y in range(6, 10):
        for x in range(6, 10):
            if (x - 7.5) ** 2 + (y - 7.5) ** 2 <= 2.2: c.im.putpixel((x, y), (0, 0, 0, 0))
    return c
def croissant(col=(214, 150, 70)):
    c = Cv(); c.poly([(2, 10), (4, 6), (8, 4), (12, 6), (14, 10), (11, 11), (8, 8), (5, 11)], col)
    for x in (5, 8, 10): c.p(x, 6, sh(col, 1.25)); c.p(x + 1, 8, sh(col, .75))
    return c
def muffin(top, paper=(210, 90, 70)):
    c = Cv(); c.poly([(4, 9), (11, 9), (10, 14), (5, 14)], paper); c.ell(2, 3, 13, 10, top)
    for x, y in ((5, 5), (8, 4), (10, 6), (7, 7)): c.p(x, y, sh(top, .7))
    return c
def brownie(col=(84, 50, 34)):
    c = Cv(); c.r(3, 5, 12, 12, col); c.r(3, 5, 12, 6, sh(col, 1.25))
    for x, y in ((5, 8), (8, 9), (10, 7), (6, 11)): c.p(x, y, (60, 34, 24))
    return c
def pancake(col=(226, 176, 96), filling=(150, 90, 50)):
    c = Cv(); c.ell(2, 8, 13, 13, col); c.ell(2, 6, 13, 11, sh(col, 1.1)); c.ell(2, 4, 13, 9, col); c.ell(4, 5, 11, 8, filling); return c
def cake(sponge, cream, top):
    c = Cv(); c.poly([(2, 6), (14, 6), (12, 14), (2, 14)], sponge); c.r(2, 9, 13, 9, cream); c.poly([(2, 4), (14, 4), (14, 6), (2, 6)], top); c.p(6, 3, (200, 40, 50)); return c
def nuggets(col=(214, 152, 70)):
    c = Cv(); c.ell(2, 5, 8, 11, col); c.ell(7, 3, 13, 9, sh(col, 1.1)); c.ell(6, 9, 12, 14, sh(col, .95)); return c
def taco():
    c = Cv(); c.poly([(1, 11), (3, 5), (8, 3), (13, 5), (15, 11)], (232, 190, 96)); c.r(4, 5, 11, 8, (96, 168, 64)); c.r(5, 6, 10, 7, (200, 60, 50)); return c
def sushi():
    c = Cv(); c.ell(3, 6, 12, 14, (28, 40, 32)); c.ell(4, 4, 11, 10, WHITE); c.ell(6, 5, 9, 8, (240, 130, 100)); c.p(7, 6, (250, 180, 160)); return c
def humita():
    c = Cv(); c.poly([(2, 5), (13, 5), (14, 8), (13, 12), (2, 12), (1, 8)], (178, 190, 90)); c.r(7, 4, 8, 13, (140, 150, 64)); c.r(2, 8, 13, 8, (150, 164, 70)); return c
def pastel():
    c = Cv(); c.ell(1, 7, 14, 14, (140, 90, 60)); c.ell(2, 6, 13, 12, (232, 190, 80)); c.ell(3, 7, 12, 11, (218, 168, 60))
    for x, y in ((5, 8), (8, 9), (10, 8)): c.p(x, y, (170, 120, 40)); return c
def salad():
    c = Cv(); c.poly([(2, 8), (13, 8), (11, 14), (4, 14)], (210, 200, 190)); c.ell(2, 5, 13, 10, (90, 170, 70))
    for x, y, col in ((5, 6, (210, 50, 50)), (8, 5, (250, 220, 90)), (10, 7, (210, 50, 50)), (7, 8, (130, 200, 90))): c.p(x, y, col)
    return c
def pasta(sauce):
    c = plate((240, 214, 130)); c.ell(4, 6, 11, 10, sauce)
    for x in (5, 7, 9): c.p(x, 8, (250, 230, 150))
    return c
def rice():
    c = plate(WHITE); 
    for x, y in ((5, 7), (7, 8), (9, 7), (10, 9), (6, 9)): c.p(x, y, (200, 200, 190))
    c.r(6, 6, 7, 7, (214, 150, 70)); c.r(9, 6, 10, 7, (90, 170, 70)); return c
def eggcarton(): 
    c = Cv(); c.r(2, 7, 13, 13, (200, 190, 170))
    for x in (3, 6, 9, 12 - 1): c.ell(x, 4, x + 2, 8, (246, 240, 226))
    return c
def yogurt(col):
    c = Cv(); c.poly([(4, 5), (11, 5), (10, 14), (5, 14)], WHITE); c.r(4, 3, 11, 4, (200, 200, 206)); c.r(4, 8, 11, 11, col); c.ell(6, 8, 9, 11, WHITE); return c
def loafsq():
    c = Cv(); c.r(2, 6, 13, 13, (216, 166, 90)); c.r(3, 3, 12, 6, (232, 190, 110)); c.r(3, 3, 12, 3, (244, 210, 140)); c.r(2, 9, 13, 9, (230, 184, 110)); return c
def candies():
    c = Cv()
    for x, y, col in ((3, 4, (230, 60, 80)), (8, 3, (60, 160, 230)), (5, 8, (250, 200, 50)), (10, 8, (90, 200, 90)), (7, 12, (200, 90, 200))):
        c.ell(x, y, x + 3, y + 3, col)
    return c
def gummies():
    c = bag((90, 170, 90), (240, 90, 120), (250, 230, 120)); return c
def wafer_tubes():
    c = Cv()
    for x in (3, 6, 9): c.r(x, 4, x + 2, 13, (226, 180, 100)); c.r(x, 4, x + 2, 5, (120, 70, 40)); c.r(x, 12, x + 2, 13, (120, 70, 40))
    return c
def popcorn():
    c = Cv(); c.poly([(3, 6), (12, 6), (11, 14), (4, 14)], (210, 50, 50)); 
    for x in (5, 7, 9): c.r(x, 6, x, 14, WHITE)
    for x, y in ((4, 4), (6, 3), (8, 4), (10, 3), (11, 5), (5, 5), (7, 5), (9, 5)): c.ell(x - 1, y - 1, x + 1, y + 1, (252, 244, 210))
    return c

RED = (200, 40, 40); ORA = (240, 140, 30); GRN = (60, 160, 70); YEL = (240, 200, 50); BLU = (50, 110, 200); PUR = (140, 70, 170); PINK = (240, 120, 160)
MARRON = (110, 66, 40); CREAM = (240, 224, 186); LBLU = (130, 190, 230)

# (id, nombre, tipo, nutricion, saturacion, apilado, icono, extras)
ITEMS = [
 ("bebida_cola", "Bebida cola", "drink", 2, 0.2, 16, lambda: can(RED, (30, 30, 34)), {}),
 ("bebida_naranja", "Bebida de naranja", "drink", 2, 0.2, 16, lambda: can(ORA, (250, 200, 60)), {}),
 ("bebida_lima", "Bebida lima-limón", "drink", 2, 0.2, 16, lambda: can(GRN, (210, 240, 120)), {}),
 ("ginger_ale", "Ginger ale", "drink", 2, 0.2, 16, lambda: can((214, 170, 60), (130, 90, 30)), {}),
 ("energetica", "Bebida energética", "drink", 1, 0.1, 16, lambda: can((20, 24, 30), (120, 230, 60), slim=True), {"fx": [["speed", 900, 1], ["haste", 900, 0]], "always": True}),
 ("agua_mineral", "Agua mineral", "drink", 1, 0.1, 16, lambda: bottle((200, 226, 240), BLU, WHITE, (190, 220, 240)), {"container": "glass_bottle"}),
 ("agua_con_gas", "Agua con gas", "drink", 1, 0.1, 16, lambda: bottle((190, 226, 220), (60, 150, 130), WHITE, (190, 230, 224)), {"container": "glass_bottle"}),
 ("malta", "Malta", "drink", 3, 0.3, 16, lambda: bottle((72, 44, 24), (200, 170, 60), (200, 170, 60)), {"container": "glass_bottle"}),
 ("cerveza_sin_alcohol", "Cerveza sin alcohol", "drink", 2, 0.2, 16, lambda: bottle((196, 130, 30), (220, 180, 60), (240, 210, 120)), {"container": "glass_bottle"}),
 ("jugo_caja_naranja", "Jugo en caja (naranja)", "drink", 3, 0.3, 16, lambda: carton(ORA, YEL), {}),
 ("jugo_caja_manzana", "Jugo en caja (manzana)", "drink", 3, 0.3, 16, lambda: carton((180, 200, 70), (220, 60, 50)), {}),
 ("leche", "Leche", "drink", 3, 0.3, 16, lambda: carton(WHITE, BLU), {}),
 ("leche_chocolate", "Leche con chocolate", "drink", 3, 0.3, 16, lambda: carton((150, 96, 60), (240, 224, 200)), {}),
 ("cafe", "Café", "drink", 1, 0.2, 16, lambda: cup((90, 60, 40), 0), {"fx": [["speed", 600, 0], ["haste", 600, 0]], "always": True}),
 ("cafe_con_leche", "Café con leche", "drink", 2, 0.3, 16, lambda: cup((170, 120, 80), 0, foam=(240, 220, 190)), {"fx": [["speed", 400, 0]], "always": True}),
 ("capuchino", "Capuchino", "drink", 2, 0.3, 16, lambda: cup((200, 150, 100), 0, foam=(250, 240, 224)), {"fx": [["speed", 500, 0], ["haste", 400, 0]], "always": True}),
 ("te", "Té", "drink", 1, 0.1, 16, lambda: cup((220, 170, 60), 0), {"fx": [["regeneration", 100, 0]], "always": True}),
 ("chocolate_caliente", "Chocolate caliente", "drink", 3, 0.4, 16, lambda: cup((110, 60, 40), 0), {"always": True}),
 ("mote_con_huesillo", "Mote con huesillo", "drink", 5, 0.5, 16, lambda: glass_cup((240, 150, 70), (250, 226, 170)), {}),
 ("papas_bolsa", "Papas fritas (bolsa)", "snack", 3, 0.3, 64, lambda: bag((240, 200, 40), RED), {}),
 ("ramitas", "Ramitas", "snack", 3, 0.3, 64, lambda: bag((230, 120, 40), (250, 220, 90)), {}),
 ("nachos", "Nachos", "snack", 3, 0.3, 64, lambda: bag((200, 60, 50), (250, 200, 60)), {}),
 ("mani", "Maní salado", "snack", 3, 0.3, 64, lambda: bag((170, 120, 60), (240, 210, 140)), {}),
 ("palomitas", "Palomitas", "snack", 3, 0.3, 64, popcorn, {}),
 ("galletas_chocolate", "Galletas de chocolate", "snack", 3, 0.3, 64, lambda: pack((100, 62, 44), (210, 170, 120)), {}),
 ("galletas_vainilla", "Galletas de vainilla", "snack", 3, 0.3, 64, lambda: pack((234, 206, 130), (200, 70, 70)), {}),
 ("barra_cereal", "Barra de cereal", "snack", 3, 0.3, 64, lambda: bar((200, 160, 80), (90, 150, 70)), {}),
 ("chocolate_barra", "Barra de chocolate", "snack", 4, 0.4, 64, lambda: bar((110, 60, 36), (230, 190, 70)), {}),
 ("alfajor", "Alfajor", "snack", 4, 0.4, 64, lambda: disc((196, 146, 84), (246, 226, 190)), {}),
 ("gomitas", "Gomitas", "snack", 3, 0.3, 64, gummies, {}),
 ("caramelos", "Caramelos", "snack", 2, 0.2, 64, candies, {}),
 ("cuchuflis", "Cuchuflí", "snack", 3, 0.3, 64, wafer_tubes, {}),
 ("paleta_helado", "Paleta de helado", "snack", 3, 0.3, 64, lambda: popsicle(PINK), {}),
 ("helado_cono", "Helado de cono", "snack", 4, 0.4, 64, lambda: cone((250, 230, 190)), {}),
 ("donut", "Dona", "snack", 4, 0.4, 64, lambda: donut((214, 160, 90), PINK), {}),
 ("croissant", "Medialuna", "snack", 4, 0.4, 64, croissant, {}),
 ("muffin", "Muffin", "snack", 4, 0.4, 64, lambda: muffin((200, 150, 90)), {}),
 ("brownie", "Brownie", "snack", 4, 0.4, 64, brownie, {}),
 ("kuchen", "Kuchen de frambuesa", "snack", 5, 0.5, 64, lambda: slice_((214, 170, 100), (240, 220, 160), (210, 60, 90), [(6, 6, (150, 30, 60)), (9, 7, (150, 30, 60))]), {}),
 ("torta_tres_leches", "Torta tres leches", "snack", 6, 0.5, 64, lambda: cake((246, 226, 170), (252, 248, 238), (250, 244, 232)), {}),
 ("panqueque_manjar", "Panqueque con manjar", "meal", 5, 0.5, 64, pancake, {}),
 ("pan_amasado", "Pan amasado", "meal", 5, 0.5, 64, lambda: loaf((214, 160, 90), False), {}),
 ("marraqueta", "Marraqueta", "meal", 5, 0.5, 64, lambda: loaf((226, 176, 100), True, (2, 6, 13, 11)), {}),
 ("hallulla", "Hallulla", "meal", 5, 0.5, 64, lambda: disc((222, 170, 100), (232, 188, 120)), {}),
 ("pan_molde", "Pan de molde", "meal", 4, 0.4, 64, loafsq, {}),
 ("pizza", "Pizza (porción)", "meal", 8, 0.6, 16, lambda: slice_((226, 170, 90), (250, 210, 90), (240, 190, 70), [(6, 6, (200, 50, 50)), (9, 7, (200, 50, 50)), (7, 9, (200, 50, 50)), (8, 5, (60, 140, 60))]), {}),
 ("sandwich_barros_luco", "Barros Luco", "meal", 8, 0.6, 16, lambda: sandwich((220, 170, 100), None, ((120, 70, 40), (250, 220, 90), (120, 70, 40))), {}),
 ("sandwich_ave_palta", "Ave palta", "meal", 7, 0.6, 16, lambda: sandwich((220, 170, 100), None, ((240, 230, 210), (110, 170, 70), (240, 230, 210))), {}),
 ("churrasco_italiano", "Churrasco italiano", "meal", 9, 0.7, 16, lambda: sandwich((220, 170, 100), None, ((120, 70, 40), (210, 50, 40), (110, 170, 70), (250, 240, 210))), {}),
 ("hot_dog", "Hot dog", "meal", 6, 0.6, 16, lambda: sandwich((226, 180, 110), None, ((200, 80, 60), (250, 210, 60))), {}),
 ("nuggets", "Nuggets", "meal", 6, 0.6, 16, nuggets, {}),
 ("pollo_frito", "Pollo frito", "meal", 8, 0.7, 16, drumstick, {}),
 ("tacos", "Tacos", "meal", 7, 0.6, 16, taco, {}),
 ("sushi_roll", "Sushi roll", "meal", 6, 0.6, 16, sushi, {}),
 ("humita", "Humita", "meal", 6, 0.6, 16, humita, {}),
 ("pastel_de_choclo", "Pastel de choclo", "meal", 10, 0.8, 16, pastel, {"container": "bowl"}),
 ("cazuela", "Cazuela", "meal", 11, 0.8, 16, lambda: bowl((236, 186, 70), (90, 170, 70)), {"container": "bowl"}),
 ("porotos_granados", "Porotos granados", "meal", 9, 0.7, 16, lambda: bowl((190, 150, 70), (210, 60, 50)), {"container": "bowl"}),
 ("lentejas", "Lentejas", "meal", 9, 0.7, 16, lambda: bowl((150, 96, 50), (230, 150, 50)), {"container": "bowl"}),
 ("sopa_de_pollo", "Sopa de pollo", "meal", 8, 0.7, 16, lambda: bowl((240, 214, 120), (230, 150, 60)), {"container": "bowl"}),
 ("lasana", "Lasaña", "meal", 10, 0.8, 16, lambda: slice_((230, 190, 90), (210, 90, 60), (250, 210, 100), [(6, 6, (200, 50, 40)), (9, 8, (200, 50, 40))]), {}),
 ("spaghetti", "Spaghetti a la boloñesa", "meal", 10, 0.8, 16, lambda: pasta((190, 60, 40)), {}),
 ("arroz_con_pollo", "Arroz con pollo", "meal", 9, 0.7, 16, rice, {}),
 ("ensalada", "Ensalada", "meal", 5, 0.6, 16, salad, {"container": "bowl"}),
 ("queso", "Queso", "market", 4, 0.4, 64, cheese, {}),
 ("yogurt_frutilla", "Yogurt de frutilla", "market", 3, 0.3, 16, lambda: yogurt(PINK), {}),
 ("yogurt_vainilla", "Yogurt de vainilla", "market", 3, 0.3, 16, lambda: yogurt((250, 230, 150)), {}),
 ("cereal", "Cereal", "market", 4, 0.4, 16, lambda: cerealbox((230, 130, 40), (250, 210, 80)), {}),
 ("atun_lata", "Atún en lata", "market", 5, 0.5, 16, lambda: tin((220, 220, 226), BLU), {}),
 ("huevos", "Huevos cocidos", "market", 4, 0.5, 64, eggcarton, {}),
]
json.dump([{"id": i[0], "kind": i[2], "nutrition": i[3], "sat": i[4], "stack": i[5], **i[7]} for i in ITEMS],
          open(os.path.join(D, "items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for it in ITEMS:
    it[6]().save(it[0])
ES = {f"item.cocteleria.{i[0]}": i[1] for i in ITEMS}
ES["item.cocteleria.papas_fritas"] = "Papas fritas (cucurucho)"
for n in ("es_cl", "es_es", "en_us"):
    p = os.path.join(A, "lang", n + ".json")
    d = json.load(open(p, encoding="utf-8")); d.update(ES)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(ITEMS), "items")
