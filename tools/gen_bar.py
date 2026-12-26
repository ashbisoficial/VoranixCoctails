"""Genera ingredientes, cajas de ingredientes y recetas de la cocteleria (iconos 32x32, modelos, lang, recetas JSON)."""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria")
D = os.path.join(ROOT, "data", "cocteleria")
for p in ("textures/item", "textures/block", "models/item", "models/block", "blockstates"):
    os.makedirs(os.path.join(A, p), exist_ok=True)
for p in ("loot_tables/blocks", "bar"):
    os.makedirs(os.path.join(D, p), exist_ok=True)

S = 32
YY, XX = np.mgrid[0:S, 0:S].astype(float)

# id, es, en, tipo, color principal, usos (botellas)
ING = [
    ("ron", "Ron", "Rum", "bottle", (150, 84, 30), (232, 200, 120)),
    ("vodka", "Vodka", "Vodka", "bottle", (226, 238, 244), (60, 110, 200)),
    ("tequila", "Tequila", "Tequila", "bottle", (232, 190, 70), (60, 150, 80)),
    ("whisky", "Whisky", "Whisky", "bottle", (190, 110, 30), (240, 220, 170)),
    ("gin", "Gin", "Gin", "bottle", (170, 214, 190), (30, 110, 70)),
    ("vino_tinto", "Vino tinto", "Red Wine", "wine", (110, 20, 40), (236, 228, 200)),
    ("licor_naranja", "Licor de naranja", "Orange Liqueur", "bottle", (240, 140, 30), (250, 240, 210)),
    ("licor_cafe", "Licor de café", "Coffee Liqueur", "bottle", (70, 38, 24), (230, 210, 170)),
    ("absenta", "Absenta", "Absinthe", "bottle", (110, 200, 70), (240, 240, 210)),
    ("curacao_azul", "Curazao azul", "Blue Curaçao", "bottle", (40, 150, 240), (250, 250, 250)),
    ("granadina", "Granadina", "Grenadine", "bottle", (200, 30, 40), (250, 240, 220)),
    ("leche_coco", "Leche de coco", "Coconut Milk", "can", (248, 246, 238), (110, 170, 80)),
    ("cola", "Bebida cola", "Cola", "can", (150, 28, 28), (240, 240, 240)),
    ("soda", "Agua con gas", "Soda Water", "can", (200, 214, 226), (60, 120, 200)),
    ("azucar", "Azúcar", "Sugar", "sugar", (250, 250, 246), None),
    ("hielo", "Hielo", "Ice", "ice", (190, 232, 250), None),
    ("menta", "Menta", "Mint", "mint", (70, 170, 70), None),
    ("limon", "Limón", "Lemon", "citrus", (250, 220, 50), None),
    ("lima", "Lima", "Lime", "citrus", (110, 190, 50), None),
    ("naranja", "Naranja", "Orange", "citrus", (246, 150, 30), None),
    ("pina", "Piña", "Pineapple", "pineapple", (236, 184, 50), None),
    ("arandano", "Arándanos", "Cranberries", "berries", (176, 30, 56), None),
    ("aceite", "Aceite", "Cooking Oil", "bottle", (226, 182, 44), (110, 170, 60)),
    ("coco", "Coco", "Coconut", "coconut", (118, 76, 40), None),
    ("frambuesa", "Frambuesa", "Raspberry", "berries", (222, 44, 96), None),
    ("melon", "Melón", "Melon", "citrus", (190, 222, 120), None),
]
NON_COCKTAIL = {"aceite", "coco"}
BOTTLE_USES = 8

RECIPES = {
    "mojito": ["ron", "lima", "menta", "azucar", "soda"],
    "margarita": ["tequila", "licor_naranja", "limon", "hielo"],
    "pina_colada": ["ron", "pina", "leche_coco", "hielo"],
    "blue_lagoon": ["vodka", "curacao_azul", "limon", "hielo"],
    "tequila_sunrise": ["tequila", "naranja", "granadina", "hielo"],
    "cosmopolitan": ["vodka", "licor_naranja", "arandano", "lima"],
    "whisky_sour": ["whisky", "limon", "azucar", "hielo"],
    "black_russian": ["vodka", "licor_cafe", "hielo"],
    "green_fairy": ["absenta", "azucar", "soda"],
    "mai_tai": ["ron", "licor_naranja", "lima", "azucar"],
    "sangria": ["vino_tinto", "naranja", "limon", "azucar"],
    "long_island": ["vodka", "gin", "tequila", "ron", "licor_naranja", "cola"],
    # jugos sin alcohol (mismos vasos)
    "jugo_naranja": ["naranja", "naranja", "hielo"],
    "limonada": ["limon", "limon", "azucar", "hielo"],
    "jugo_frambuesa": ["frambuesa", "frambuesa", "azucar", "hielo"],
    "jugo_melon": ["melon", "melon", "hielo"],
    "jugo_pina": ["pina", "pina", "hielo"],
    "jugo_arandano": ["arandano", "arandano", "azucar", "hielo"],
    "agua_coco": ["coco", "hielo"],
}

rng = np.random.default_rng(11)

def mask_of(fn):
    im = Image.new("L", (S, S), 0)
    fn(ImageDraw.Draw(im))
    return im

def paint(cv, mask, color, grad=0.28, noise=10, outline=0.5, hi=0.14, seed=1):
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
    rgb[left & er] *= 1 + hi * 0.7
    rgb[edge] *= outline
    cv[m, :3] = rgb[m]
    cv[m, 3] = 255

def dot(cv, x, y, c):
    if 0 <= x < S and 0 <= y < S:
        cv[y, x, :3] = c; cv[y, x, 3] = 255

def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)

def draw_icon(kind, color, accent, seed):
    cv = np.zeros((S, S, 4))
    if kind in ("bottle", "wine"):
        glass = shade(color, 0.85) if kind == "bottle" else (36, 80, 44)
        liquid = color
        if kind == "bottle":
            paint(cv, mask_of(lambda d: (d.rounded_rectangle([10, 13, 21, 30], 3, fill=255), d.rectangle([13, 5, 18, 14], fill=255))), glass, grad=0.2, noise=6, seed=seed)
            paint(cv, mask_of(lambda d: d.rounded_rectangle([11, 15, 20, 29], 2, fill=255)), liquid, grad=0.3, noise=8, outline=0.85, seed=seed + 1)
            paint(cv, mask_of(lambda d: d.rectangle([13, 2, 18, 5], fill=255)), (200, 170, 70), grad=0.1, noise=4, seed=seed + 2)
            paint(cv, mask_of(lambda d: d.rectangle([11, 19, 20, 25], fill=255)), accent, grad=0.0, noise=4, outline=0.75, seed=seed + 3)
            pc = shade(color, 0.55)
            for x in range(13, 19, 2): dot(cv, x, 22, pc)
        else:
            paint(cv, mask_of(lambda d: (d.rounded_rectangle([11, 14, 20, 30], 2, fill=255), d.rectangle([14, 3, 17, 15], fill=255))), glass, grad=0.2, noise=6, seed=seed)
            paint(cv, mask_of(lambda d: d.rounded_rectangle([12, 16, 19, 29], 1, fill=255)), liquid, grad=0.3, noise=8, outline=0.85, seed=seed + 1)
            paint(cv, mask_of(lambda d: d.rectangle([13, 1, 18, 7], fill=255)), (130, 22, 42), grad=0.1, noise=4, seed=seed + 2)
            paint(cv, mask_of(lambda d: d.rectangle([12, 20, 19, 26], fill=255)), accent, grad=0.0, noise=4, outline=0.75, seed=seed + 3)
        for y in range(8 if kind == "bottle" else 6, 28): dot(cv, 12 if kind == "bottle" else 13, y, (250, 250, 250)) if y % 3 else None
    elif kind == "can":
        paint(cv, mask_of(lambda d: d.rounded_rectangle([9, 5, 22, 29], 2, fill=255)), color, grad=0.3, noise=6, seed=seed)
        paint(cv, mask_of(lambda d: d.rectangle([9, 14, 22, 21], fill=255)), accent, grad=0.0, noise=4, outline=0.8, seed=seed + 1)
        paint(cv, mask_of(lambda d: d.rectangle([10, 3, 21, 5], fill=255)), (190, 196, 204), grad=0.2, noise=4, seed=seed + 2)
        for y in range(7, 28, 2): dot(cv, 11, y, (255, 255, 255))
    elif kind == "sugar":
        paint(cv, mask_of(lambda d: (d.polygon([(8, 12), (23, 12), (26, 29), (5, 29)], fill=255), d.polygon([(11, 5), (20, 5), (23, 12), (8, 12)], fill=255))), color, grad=0.2, noise=8, seed=seed)
        paint(cv, mask_of(lambda d: d.rectangle([9, 17, 22, 24], fill=255)), (90, 140, 210), grad=0.0, noise=4, outline=0.8, seed=seed + 1)
        for x in range(11, 21, 3): dot(cv, x, 20, (250, 250, 250))
    elif kind == "ice":
        paint(cv, mask_of(lambda d: d.rounded_rectangle([6, 8, 25, 27], 3, fill=255)), color, grad=0.18, noise=10, outline=0.55, hi=0.2, seed=seed)
        for x, y in ((9, 11), (10, 11), (9, 12), (20, 22), (21, 22)): dot(cv, x, y, (255, 255, 255))
        for x in range(12, 20): dot(cv, x, 18, (160, 210, 236))
    elif kind == "mint":
        for i, (cx, cy, rot) in enumerate(((16, 9, 0), (9, 14, -1), (23, 14, 1), (11, 21, -1), (21, 21, 1))):
            paint(cv, mask_of(lambda d, cx=cx, cy=cy: d.ellipse([cx - 4, cy - 5, cx + 4, cy + 5], fill=255)), (70 + i * 8, 172, 74), grad=0.3, noise=18, seed=seed + i)
            for y in range(cy - 3, cy + 4): dot(cv, cx, y, (150, 216, 120))
        for y in range(16, 30): dot(cv, 16, y, (50, 120, 50))
    elif kind == "citrus":
        paint(cv, mask_of(lambda d: (d.ellipse([4, 8, 27, 26], fill=255), d.polygon([(2, 17), (6, 14), (6, 20)], fill=255), d.polygon([(29, 17), (25, 14), (25, 20)], fill=255))), color, grad=0.35, noise=14, seed=seed)
        for x, y in ((10, 13), (16, 11), (21, 14), (13, 19), (19, 20), (9, 18)): dot(cv, x, y, shade(color, 0.8))
        for x, y in ((9, 11), (10, 11), (15, 10)): dot(cv, x, y, shade(color, 1.3))
        paint(cv, mask_of(lambda d: d.ellipse([14, 5, 20, 9], fill=255)), (60, 130, 50), grad=0.1, noise=6, seed=seed + 1)
    elif kind == "pineapple":
        paint(cv, mask_of(lambda d: d.ellipse([7, 12, 24, 30], fill=255)), color, grad=0.35, noise=14, seed=seed)
        for x in range(9, 23, 4):
            for y in range(14, 29, 4):
                dot(cv, x, y, (160, 100, 20)); dot(cv, x + 2, y + 2, (160, 100, 20))
        for i, (x0, x1) in enumerate(((10, 14), (13, 19), (17, 22), (7, 12), (19, 25))):
            paint(cv, mask_of(lambda d, x0=x0, x1=x1: d.polygon([(x0, 12), ((x0 + x1) // 2, 1 + (i % 3) * 2), (x1, 12)], fill=255)), (60, 150, 56), grad=0.2, noise=10, seed=seed + i)
    elif kind == "coconut":
        paint(cv, mask_of(lambda d: d.ellipse([5, 6, 26, 28], fill=255)), color, grad=0.4, noise=18, outline=0.5, seed=seed)
        for x, y in ((12, 11), (16, 10), (14, 14)):
            for dx in (0, 1):
                for dy in (0, 1):
                    dot(cv, x + dx, y + dy, (46, 30, 18))
        for x, y in ((9, 14), (10, 13), (11, 12)): dot(cv, x, y, (170, 124, 78))
    elif kind == "berries":
        for i, (cx, cy) in enumerate(((10, 21), (21, 21), (15, 12), (16, 25))):
            paint(cv, mask_of(lambda d, cx=cx, cy=cy: d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=255)), color, grad=0.3, noise=12, seed=seed + i)
            dot(cv, cx - 2, cy - 2, (250, 170, 180))
        for x, y in ((15, 8), (16, 8), (16, 7)): dot(cv, x, y, (60, 130, 50))
    return cv

def save_icon(name, cv):
    Image.fromarray(np.clip(cv, 0, 255).astype("uint8"), "RGBA").save(os.path.join(A, "textures/item", f"{name}.png"))

def write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)

# ---------- iconos, modelos de item ----------
icons = {}
for i, (iid, es, en, kind, color, accent) in enumerate(ING):
    cv = draw_icon(kind, color, accent, 200 + i * 7)
    save_icon(iid, cv)
    icons[iid] = cv
    write(os.path.join(A, f"models/item/{iid}.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": f"cocteleria:item/{iid}"}})

# libro de recetas
bk = np.zeros((S, S, 4))
paint(bk, mask_of(lambda d: d.rounded_rectangle([6, 3, 26, 29], 2, fill=255)), (120, 40, 40), grad=0.25, noise=8, seed=900)
paint(bk, mask_of(lambda d: d.rectangle([9, 3, 10, 29], fill=255)), (80, 24, 28), grad=0.0, noise=4, outline=0.8, seed=901)
paint(bk, mask_of(lambda d: d.ellipse([14, 9, 22, 17], fill=255)), (236, 200, 90), grad=0.2, noise=6, seed=902)
for x in range(13, 24): dot(bk, x, 22, (236, 200, 90))
for x in range(13, 21): dot(bk, x, 25, (236, 200, 90))
save_icon("recipe_book", bk)
write(os.path.join(A, "models/item/recipe_book.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": "cocteleria:item/recipe_book"}})

# ---------- cajas de ingredientes (bloque) ----------
def wood(seed, dark=1.0):
    r = np.random.default_rng(seed)
    t = np.zeros((S, S, 3)) + np.array((160, 112, 62)) * dark
    t += ((r.random((S, S)) - 0.5) * 18)[..., None]
    for y in range(0, S, 8):
        t[y:y + 1] *= 0.55
    for x in (0, S - 1):
        t[:, x] *= 0.6
    return t

for i, (iid, es, en, kind, color, accent) in enumerate(ING):
    side = wood(300 + i)
    band = np.array(color if kind not in ("ice",) else (150, 200, 230), float)
    side[12:20, 2:S - 2] = side[12:20, 2:S - 2] * 0.25 + band * 0.75
    side[12, 2:S - 2] *= 0.7; side[19, 2:S - 2] *= 0.7
    Image.fromarray(np.clip(side, 0, 255).astype("uint8"), "RGB").save(os.path.join(A, f"textures/block/crate_{iid}_side.png"))
    top = wood(400 + i, 0.55)
    top[3:S - 3, 3:S - 3] = np.array((60, 42, 26)) + (np.random.default_rng(500 + i).random((S - 6, S - 6, 1)) - 0.5) * 14
    ic = Image.fromarray(np.clip(icons[iid], 0, 255).astype("uint8"), "RGBA").resize((24, 24), Image.NEAREST)
    base = Image.fromarray(np.clip(top, 0, 255).astype("uint8"), "RGB").convert("RGBA")
    base.alpha_composite(ic, (4, 4))
    base.convert("RGB").save(os.path.join(A, f"textures/block/crate_{iid}_top.png"))
    write(os.path.join(A, f"models/block/crate_{iid}.json"), {
        "parent": "minecraft:block/cube_bottom_top",
        "textures": {"top": f"cocteleria:block/crate_{iid}_top", "bottom": f"cocteleria:block/crate_{iid}_side",
                     "side": f"cocteleria:block/crate_{iid}_side", "particle": f"cocteleria:block/crate_{iid}_side"}})
    write(os.path.join(A, f"blockstates/crate_{iid}.json"), {"variants": {"": {"model": f"cocteleria:block/crate_{iid}"}}})
    write(os.path.join(A, f"models/item/crate_{iid}.json"), {"parent": f"cocteleria:block/crate_{iid}"})
    write(os.path.join(D, f"loot_tables/blocks/crate_{iid}.json"), {
        "type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0,
        "entries": [{"type": "minecraft:item", "name": f"cocteleria:crate_{iid}"}],
        "conditions": [{"condition": "minecraft:survives_explosion"}]}]})

# ---------- datos para Java y recetas ----------
write(os.path.join(D, "bar/ingredients.json"), {"ingredients": [
    {"id": iid, "uses": BOTTLE_USES if kind in ("bottle", "wine") else 0, "cocktail": iid not in NON_COCKTAIL} for (iid, _, _, kind, _, _) in ING]})
os.makedirs(os.path.join(D, "recipes"), exist_ok=True)
for name, ings in RECIPES.items():
    write(os.path.join(D, f"recipes/cocktail_{name}.json"), {
        "type": "cocteleria:cocktail",
        "ingredients": [f"cocteleria:{x}" for x in ings], "result": f"cocteleria:{name}"})

# ---------- recetas de crafteo del alcohol y mezcladores ----------
os.makedirs(os.path.join(D, "recipes"), exist_ok=True)
GB = "minecraft:glass_bottle"
CRAFT = {
    "ron": ["minecraft:sugar_cane"] * 3 + ["minecraft:sugar", GB],
    "vodka": ["minecraft:potato"] * 3 + [GB],
    "tequila": ["minecraft:cactus"] * 3 + [GB],
    "whisky": ["minecraft:wheat"] * 3 + [GB],
    "gin": ["minecraft:sweet_berries"] * 2 + ["minecraft:wheat"] * 2 + [GB],
    "vino_tinto": ["minecraft:sweet_berries"] * 3 + [GB],
    "licor_naranja": ["cocteleria:naranja"] * 2 + ["minecraft:sugar", GB],
    "licor_cafe": ["minecraft:cocoa_beans"] * 2 + ["minecraft:sugar", GB],
    "absenta": ["minecraft:fern"] * 2 + ["minecraft:sugar", GB],
    "curacao_azul": ["cocteleria:naranja", "minecraft:blue_dye", "minecraft:sugar", GB],
    "granadina": ["minecraft:sweet_berries"] * 2 + ["minecraft:sugar", GB],
    "cola": ["minecraft:sugar"] * 2 + ["minecraft:cocoa_beans", GB],
    "soda": ["minecraft:snowball", GB],
    "leche_coco": ["minecraft:milk_bucket", "minecraft:sugar"],
    "azucar": ["minecraft:sugar"],
    "frambuesa": ["minecraft:sweet_berries", "minecraft:pink_dye"],
    "melon": ["minecraft:melon_slice"] * 2,
    "recipe_book": ["minecraft:book", GB],
}
for rid, ings in CRAFT.items():
    write(os.path.join(D, f"recipes/{rid}.json"), {"type": "minecraft:crafting_shapeless",
          "ingredients": [{"item": i} for i in ings], "result": {"item": f"cocteleria:{rid}"}})

write(os.path.join(D, "recipes/leche_coco_coco.json"), {"type": "minecraft:crafting_shapeless",
      "ingredients": [{"item": "cocteleria:coco"}, {"item": "minecraft:sugar"}], "result": {"item": "cocteleria:leche_coco"}})

# ---------- lang ----------
EXTRA = {
    "es": {"recipe_book": "Libro de recetas", "crate_prefix": "Caja de", "tooltip.crate": "Clic derecho con la mano vacía para sacar uno",
           "msg.added": "Agregaste %s a la coctelera (%s/%s)", "msg.full": "La coctelera está llena (máx. %s)",
           "msg.empty": "La coctelera está vacía", "msg.contents": "Coctelera: %s", "msg.cleared": "Vaciaste la coctelera",
           "msg.unknown": "Esa mezcla no es ninguna receta conocida. Agáchate y clic con la mano vacía para vaciarla",
           "msg.made": "¡Preparaste %s!", "msg.noglass": "Necesitas un vaso vacío para servir", "book.title": "=== Recetas de la cocteleria ===", "jei.cocktail": "Cóctel (coctelera)",
           "tooltip.bottle": "Clic derecho a la coctelera para verter", "cmd.none": "No hay recetas cargadas",
           "msg.noingredient": "Eso no es un ingrediente", "msg.shaking": "Batiendo", "msg.shake_cancel": "Se arruinó el batido: te alejaste o cambió la mezcla"},
    "en": {"recipe_book": "Recipe Book", "crate_prefix": "Crate of", "tooltip.crate": "Right-click with an empty hand to take one",
           "msg.added": "You added %s to the shaker (%s/%s)", "msg.full": "The shaker is full (max %s)",
           "msg.empty": "The shaker is empty", "msg.contents": "Shaker: %s", "msg.cleared": "You emptied the shaker",
           "msg.unknown": "That mix is not a known recipe. Sneak and click with an empty hand to empty it",
           "msg.made": "You made %s!", "msg.noglass": "You need an empty glass to serve", "book.title": "=== Cocktail recipes ===", "jei.cocktail": "Cocktail (shaker)",
           "tooltip.bottle": "Right-click the shaker to pour", "cmd.none": "No recipes loaded",
           "msg.noingredient": "That is not an ingredient", "msg.shaking": "Shaking", "msg.shake_cancel": "The shake was ruined: you moved away or the mix changed"},
}
for lang, key in (("es_cl", "es"), ("es_es", "es"), ("en_us", "en")):
    path = os.path.join(A, "lang", f"{lang}.json")
    data = json.load(open(path, encoding="utf-8"))
    x = EXTRA[key]
    data["item.cocteleria.recipe_book"] = x["recipe_book"]
    for k in ("tooltip.crate", "tooltip.bottle", "msg.added", "msg.full", "msg.empty", "msg.contents", "msg.cleared",
              "msg.unknown", "msg.made", "msg.noglass", "book.title", "cmd.none", "msg.noingredient", "msg.shaking", "msg.shake_cancel", "jei.cocktail"):
        data["cocteleria." + k] = x[k]
    for (iid, es, en, *_r) in ING:
        nm = es if key == "es" else en
        data[f"item.cocteleria.{iid}"] = nm
        data[f"block.cocteleria.crate_{iid}"] = f"{x['crate_prefix']} {nm.lower() if key == 'es' else nm}"
    write(path, data)
print("bar generado", len(ING), "ingredientes", len(RECIPES), "recetas")
