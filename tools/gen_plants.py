"""Piñera (roseta con fruto en el centro), arbusto de arándanos y frambueso trepador: texturas por etapa, modelos, semillas y recetas."""
import json, os, random, math
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria"); D = os.path.join(ROOT, "data", "cocteleria")
TB = os.path.join(A, "textures/block"); TI = os.path.join(A, "textures/item")
def write(p, o): json.dump(o, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])
class Im:
    def __init__(s): s.im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    def p(s, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < 16 and 0 <= y < 16: s.im.putpixel((x, y), tuple(c[:3]) + (255,))
    def line(s, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1): s.p(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, c)
    def save(s, path): s.im.save(path)

GREEN = (62, 138, 66); GDARK = (36, 92, 46); GLIGHT = (118, 190, 96)
# ---------------- piñera ----------------
def blade(im, x0, y0, x1, y1, col):
    """Hoja larga y delgada con borde dentado y nervio claro."""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
        w = 1.0 * (1 - t) + 0.2
        im.p(x, y, sh(col, 1.0 + 0.25 * (1 - t)))
        px, py = -(y1 - y0), (x1 - x0); ln = math.hypot(px, py) or 1
        if w > 0.6:
            im.p(x + px / ln * 0.9, y + py / ln * 0.9, sh(col, 0.72)); im.p(x - px / ln * 0.9, y - py / ln * 0.9, sh(col, 0.72))
        if i % 3 == 1 and w > 0.5:
            im.p(x + px / ln * 1.4, y + py / ln * 1.4, (150, 70, 50)); 
    im.p(x1, y1, (170, 100, 60))
PCOL = (74, 150, 96)
def pina_plant(age):
    im = Im(); sc = (0.5, 0.78, 1.0)[age]
    tips = [(-7, -10), (-5, -13), (-2.5, -14), (2.5, -14), (5, -13), (7, -10), (-8.5, -6), (8.5, -6), (0, -12)]
    for tx, ty in tips:
        blade(im, 8, 15, 8 + tx * sc, 15 + ty * sc, PCOL)
    for tx, ty in ((-6, -4), (6, -4), (-3.5, -7), (3.5, -7)):
        blade(im, 8, 15, 8 + tx * sc, 15 + ty * sc, sh(PCOL, 0.88))
    return im
def pina_body(age):
    im = Im(); base = (172, 170, 66) if age == 1 else (232, 178, 48)
    for y in range(16):
        for x in range(16):
            im.p(x, y, sh(base, 1.0 + 0.06 * (((x + y) % 4) - 2)))
    for i in range(-16, 32, 4):
        im.line(i, 0, i + 15, 15, sh(base, 0.68)); im.line(i + 15, 0, i, 15, sh(base, 0.68))
    for y in range(2, 16, 4):
        for x in range(2, 16, 4): im.p(x, y, sh(base, 1.25))
    return im
def pina_crown():
    im = Im()
    for tx, ty in ((-6, -9), (-3, -12), (0, -14), (3, -12), (6, -9), (-4, -8), (4, -8)):
        blade(im, 8, 15, 8 + tx, 15 + ty, (84, 150, 70))
    return im
# ---------------- arándano ----------------
BERRY = (170, 28, 58)
def bush_leaf(age, seed):
    r = random.Random(seed); im = Im()
    pal = [(30, 84, 40), (44, 108, 52), (60, 132, 62), (82, 156, 76)]
    for y in range(16):
        for x in range(16):
            v = min(3, int(r.random() ** 0.9 * 4)); im.p(x, y, pal[v])
    for _ in range(14):
        x, y = r.randrange(16), r.randrange(16); im.im.putpixel((x, y), (0, 0, 0, 0))
    for _ in range(9):
        x, y = r.randrange(1, 14), r.randrange(1, 14)
        if age == 0:
            im.p(x, y, (250, 244, 236)); im.p(x + 1, y, (246, 190, 200))
        elif age == 1:
            for dx in (0, 1):
                for dy in (0, 1): im.p(x + dx, y + dy, (150, 190, 84))
        else:
            for dx in (0, 1):
                for dy in (0, 1): im.p(x + dx, y + dy, sh(BERRY, 0.8 if dx + dy else 1.0))
            im.p(x, y, (230, 110, 130))
    return im
# ---------------- frambueso ----------------
CANE = (122, 74, 56)
def frambueso(age):
    im = Im(); h = (6, 13, 15)[age]
    for cx, lean in ((5, -1), (8, 0.5), (11, 1)):
        for y in range(15, 15 - h, -1):
            t = (15 - y) / max(1, h)
            x = cx + lean * t * 2.5 + math.sin(t * 5 + cx) * 0.6
            im.p(x, y, CANE if (y % 5) else sh(CANE, 1.3))
            if age >= 1 and (y % 4 == 1):
                for sgn in (-1, 1):
                    im.p(x + sgn * 1, y, GREEN); im.p(x + sgn * 2, y - 1, GLIGHT); im.p(x + sgn * 2, y, sh(GREEN, 0.85))
            if y % 6 == 3: im.p(x + 1, y, (60, 36, 28))
    if age == 1:
        for x, y in ((4, 3), (9, 2), (12, 5), (7, 6)): im.p(x, y, (252, 244, 244)); im.p(x + 1, y, (244, 170, 190))
    if age == 2:
        for x, y in ((3, 5), (6, 8), (9, 4), (12, 7), (5, 11), (10, 10), (12, 12)):
            im.p(x, y, (232, 40, 96)); im.p(x + 1, y, (196, 24, 74)); im.p(x, y + 1, (196, 24, 74)); im.p(x + 1, y + 1, (150, 16, 56)); im.p(x, y, (250, 110, 150))
            im.p(x, y - 1, (60, 130, 60))
    return im

for a in range(3):
    pina_plant(a).save(os.path.join(TB, f"pinera_plant_{a}.png"))
    bush_leaf(a, 410 + a).save(os.path.join(TB, f"arandano_arbusto_leaves_{a}.png"))
    frambueso(a).save(os.path.join(TB, f"frambuesa_enredadera_{a}.png"))
pina_body(1).save(os.path.join(TB, "pinera_fruit_1.png")); pina_body(2).save(os.path.join(TB, "pinera_fruit_2.png")); pina_crown().save(os.path.join(TB, "pinera_crown.png"))

def box(f, t, tex, faces=("north", "south", "east", "west", "up", "down")):
    return {"from": list(f), "to": list(t), "faces": {k: {"uv": [0, 0, 16, 16], "texture": f"#{tex}"} for k in faces}}
def cross(tex, y0=0, y1=16, x0=0.8, x1=15.2):
    out = []
    for ang in (45, -45):
        out.append({"from": [x0, y0, 8], "to": [x1, y1, 8], "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": ang, "rescale": True},
                    "faces": {"north": {"uv": [0, 0, 16, 16], "texture": f"#{tex}"}, "south": {"uv": [0, 0, 16, 16], "texture": f"#{tex}"}}})
    return out
def model(name, tex, els, ct="minecraft:cutout"):
    tex = dict(tex); tex.setdefault("particle", list(tex.values())[0])
    write(os.path.join(A, "models/block", name + ".json"), {"parent": "minecraft:block/block", "render_type": ct, "textures": tex, "elements": els})

PT = lambda a: f"cocteleria:block/pinera_plant_{a}"
model("pinera_0", {"plant": PT(0)}, cross("plant"))
model("pinera_1", {"plant": PT(1), "fruit": "cocteleria:block/pinera_fruit_1", "crown": "cocteleria:block/pinera_crown"},
      cross("plant") + [box((6.2, 2.5, 6.2), (9.8, 6.5, 9.8), "fruit")] + cross("crown", 6.5, 10.5, 5.5, 10.5))
model("pinera_2", {"plant": PT(2), "fruit": "cocteleria:block/pinera_fruit_2", "crown": "cocteleria:block/pinera_crown"},
      cross("plant") + [box((5.2, 2.5, 5.2), (10.8, 10, 10.8), "fruit")] + cross("crown", 10, 16, 4.5, 11.5))
write(os.path.join(A, "blockstates/pinera.json"), {"variants": {f"age={a}": {"model": f"cocteleria:block/pinera_{a}"} for a in range(3)}})
write(os.path.join(A, "models/item/pinera.json"), {"parent": "cocteleria:block/pinera_2"})
for a in range(3):
    L = f"cocteleria:block/arandano_arbusto_leaves_{a}"
    model(f"arandano_arbusto_{a}", {"leaves": L, "bark": "cocteleria:block/fruit_bark"},
          [box((7, 0, 7), (9, 4, 9), "bark"), box((1.5, 1, 1.5), (14.5, 8, 14.5), "leaves"), box((3.5, 8, 3.5), (12.5, 12, 12.5), "leaves"),
           box((9, 7, 2), (15, 11, 8), "leaves"), box((1, 7, 8), (7, 11, 14), "leaves")], "minecraft:cutout_mipped")
    model(f"frambuesa_enredadera_{a}", {"cane": f"cocteleria:block/frambuesa_enredadera_{a}", "wood": "cocteleria:block/fruit_bark"},
          [box((7.3, 0, 7.3), (8.7, 16, 8.7), "wood")] + cross("cane"))
for b in ("arandano_arbusto", "frambuesa_enredadera"):
    write(os.path.join(A, f"blockstates/{b}.json"), {"variants": {f"age={a}": {"model": f"cocteleria:block/{b}_{a}"} for a in range(3)}})
    write(os.path.join(A, f"models/item/{b}.json"), {"parent": f"cocteleria:block/{b}_2"})
    write(os.path.join(D, f"loot_tables/blocks/{b}.json"), {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0,
          "entries": [{"type": "minecraft:item", "name": f"cocteleria:{b}"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})

# ---------------- items: semillas y corona ----------------
def packet(name, label, c1):
    im = Im()
    for y in range(3, 15):
        for x in range(4, 12): im.p(x, y, (206, 170, 112))
    for x in range(4, 12): im.p(x, 3, (172, 136, 84)); im.p(x, 4, (172, 136, 84))
    for y in range(6, 12):
        for x in range(5, 11): im.p(x, y, (246, 240, 224))
    label(im)
    for y in range(3, 15): im.p(4, y, (150, 112, 64)); im.p(11, y, (150, 112, 64))
    im.save(os.path.join(TI, name + ".png"))
    write(os.path.join(A, "models/item", name + ".json"), {"parent": "minecraft:item/generated", "textures": {"layer0": f"cocteleria:item/{name}"}})
def berries(c):
    def f(im):
        for x, y in ((6, 8), (8, 7), (9, 9), (7, 10)): im.p(x, y, c); im.p(x + 1, y, sh(c, .7)); im.p(x, y - 1, (60, 130, 60))
    return f
packet("semilla_arandano", berries((176, 30, 60)), None)
packet("semilla_frambuesa", berries((232, 50, 110)), None)
cr = Im()
for tx, ty in ((-5, -9), (-2, -12), (1, -13), (4, -10), (-4, -6), (6, -7), (0, -9)): blade(cr, 8 + tx * 0.2, 14, 8 + tx, 14 + ty, (84, 150, 70))
for y in range(12, 15):
    for x in range(5, 11): cr.p(x, y, (176, 140, 80) if y < 14 else (140, 104, 60))
cr.save(os.path.join(TI, "corona_pina.png"))
write(os.path.join(A, "models/item/corona_pina.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": "cocteleria:item/corona_pina"}})

# recetas
def recipe(n, o): write(os.path.join(D, "recipes", n + ".json"), o)
def it(x): return {"item": x}
for old in ("pinera", "arandano_arbusto", "arandano_inicial", "pinera_inicial", "frambuesa_inicial"):
    p = os.path.join(D, "recipes", old + ".json")
    if os.path.exists(p): os.remove(p)
recipe("semilla_arandano", {"type": "minecraft:crafting_shapeless", "ingredients": [it("cocteleria:arandano")], "result": {"item": "cocteleria:semilla_arandano", "count": 2}})
recipe("semilla_frambuesa", {"type": "minecraft:crafting_shapeless", "ingredients": [it("cocteleria:frambuesa")], "result": {"item": "cocteleria:semilla_frambuesa", "count": 2}})
recipe("corona_pina", {"type": "minecraft:crafting_shapeless", "ingredients": [it("cocteleria:pina")], "result": {"item": "cocteleria:corona_pina"}})
recipe("semilla_arandano_inicial", {"type": "minecraft:crafting_shapeless", "ingredients": [it("minecraft:sweet_berries"), it("minecraft:blue_dye")], "result": {"item": "cocteleria:semilla_arandano", "count": 2}})
recipe("semilla_frambuesa_inicial", {"type": "minecraft:crafting_shapeless", "ingredients": [it("minecraft:sweet_berries"), it("minecraft:pink_dye")], "result": {"item": "cocteleria:semilla_frambuesa", "count": 2}})
recipe("corona_pina_inicial", {"type": "minecraft:crafting_shapeless", "ingredients": [it("minecraft:cactus"), it("minecraft:yellow_dye")], "result": {"item": "cocteleria:corona_pina"}})

ES = {"block.cocteleria.frambuesa_enredadera": "Frambueso", "item.cocteleria.frambuesa_enredadera": "Frambueso",
      "item.cocteleria.semilla_arandano": "Semillas de arándano", "item.cocteleria.semilla_frambuesa": "Semillas de frambuesa",
      "item.cocteleria.corona_pina": "Corona de piña", "block.cocteleria.pinera": "Piñera", "item.cocteleria.pinera": "Piñera",
      "cocteleria.tooltip.seed_plant": "Se planta en tierra o tierra labrada y crece con el tiempo. Clic derecho para cosechar."}
for n in ("es_cl", "es_es", "en_us"):
    p = os.path.join(A, "lang", n + ".json"); d = json.load(open(p, encoding="utf-8")); d.update(ES)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
