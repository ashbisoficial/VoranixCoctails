"""Genera cultivos, arboles frutales, freidora, cuchillo y recetas de preparacion (hielo, papas, aceite)."""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria")
D = os.path.join(ROOT, "data", "cocteleria")
for p in ("textures/item", "textures/block", "models/item", "models/block", "blockstates"):
    os.makedirs(os.path.join(A, p), exist_ok=True)
for p in ("loot_tables/blocks", "recipes"):
    os.makedirs(os.path.join(D, p), exist_ok=True)

S = 32
YY, XX = np.mgrid[0:S, 0:S].astype(float)
rng = np.random.default_rng(21)

def write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)

def mask_of(fn):
    im = Image.new("L", (S, S), 0); fn(ImageDraw.Draw(im)); return im

def paint(cv, mask, color, grad=0.28, noise=10, outline=0.5, hi=0.14, seed=1):
    r = np.random.default_rng(seed)
    m = np.asarray(mask) > 127
    if not m.any(): return
    bb = mask.getbbox(); y0, y1 = bb[1], bb[3]
    t = np.clip((YY - y0) / max(1, y1 - y0), 0, 1)
    rgb = np.zeros((S, S, 3)) + np.array(color, float)
    rgb *= (1 + grad * (0.5 - t))[..., None]
    rgb += ((r.random((S, S)) - 0.5) * noise)[..., None]
    er = np.asarray(mask.filter(ImageFilter.MinFilter(3))) > 127
    edge = m & ~er
    up = m & ~np.roll(m, 1, axis=0); left = m & ~np.roll(m, 1, axis=1)
    rgb[up & er] *= 1 + hi; rgb[left & er] *= 1 + hi * 0.7; rgb[edge] *= outline
    cv[m, :3] = rgb[m]; cv[m, 3] = 255

def dot(cv, x, y, c):
    if 0 <= x < S and 0 <= y < S:
        cv[y, x, :3] = c; cv[y, x, 3] = 255

def save_png(path, arr, mode):
    Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), mode).save(path)

def save_item(name, cv):
    save_png(os.path.join(A, "textures/item", f"{name}.png"), cv, "RGBA")
    write(os.path.join(A, f"models/item/{name}.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": f"cocteleria:item/{name}"}})

# ---------------- items ----------------
cv = np.zeros((S, S, 4))
paint(cv, mask_of(lambda d: d.polygon([(14, 4), (17, 4), (20, 8), (20, 18), (14, 18)], fill=255)), (206, 212, 220), grad=0.2, noise=6, seed=5)
paint(cv, mask_of(lambda d: d.rounded_rectangle([13, 17, 21, 29], 2, fill=255)), (96, 60, 34), grad=0.2, noise=10, seed=6)
for y in (20, 23, 26): dot(cv, 17, y, (200, 170, 90))
for y in range(5, 17): dot(cv, 15, y, (250, 252, 255))
save_item("cuchillo", cv)

cv = np.zeros((S, S, 4))
for i, (x, y, w, h) in enumerate(((6, 14, 14, 3), (10, 18, 15, 3), (5, 22, 13, 3), (12, 10, 12, 3), (8, 26, 15, 3))):
    paint(cv, mask_of(lambda d, x=x, y=y, w=w, h=h: d.rectangle([x, y, x + w, y + h], fill=255)), (240, 226, 160), grad=0.15, noise=8, outline=0.6, seed=10 + i)
save_item("papas_cortadas", cv)

cv = np.zeros((S, S, 4))
for i, (x, top, tilt) in enumerate(((8, 4, -0.2), (11, 2, -0.1), (14, 5, 0.0), (17, 3, 0.1), (20, 5, 0.2), (13, 8, 0.0), (18, 8, 0.05))):
    def stick(d, x=x, top=top, tilt=tilt):
        x2 = x + tilt * 14
        d.polygon([(x2 - 1, top), (x2 + 2, top), (x + 3, 18), (x, 18)], fill=255)
    paint(cv, mask_of(stick), (240, 190, 66), grad=0.22, noise=14, outline=0.62, seed=20 + i)
paint(cv, mask_of(lambda d: d.polygon([(6, 16), (25, 16), (22, 29), (9, 29)], fill=255)), (250, 244, 224), grad=0.2, noise=6, outline=0.55, seed=30)
for y in range(19, 27): 
    for x in range(11, 21):
        if (x + y) % 3 == 0: dot(cv, x, y, (226, 60, 50))
save_item("papas_fritas", cv)

def seed_icon(name, plant):
    cv = np.zeros((S, S, 4))
    paint(cv, mask_of(lambda d: (d.polygon([(8, 12), (23, 12), (25, 29), (6, 29)], fill=255))), (196, 160, 100), grad=0.2, noise=10, seed=50)
    paint(cv, mask_of(lambda d: d.rectangle([9, 5, 22, 12], fill=255)), (170, 130, 76), grad=0.1, noise=8, seed=51)
    paint(cv, mask_of(lambda d: d.rectangle([10, 17, 21, 25], fill=255)), (246, 240, 220), grad=0.0, noise=4, outline=0.7, seed=52)
    if plant == "menta":
        for x, y in ((13, 19), (15, 21), (17, 19), (19, 21), (16, 23)): dot(cv, x, y, (70, 160, 70)); dot(cv, x + 1, y, (70, 160, 70))
    else:
        for x, y in ((12, 19), (15, 20), (18, 19), (13, 23), (17, 23), (20, 22)): dot(cv, x, y, (40, 40, 40)); dot(cv, x + 1, y, (190, 190, 190))
    save_item(f"semilla_{plant}", cv)
seed_icon("semilla_menta", "menta"); seed_icon("semilla_girasol", "girasol")

# ---------------- cultivos (menta y girasol): 4 etapas, modelo cruzado ----------------
def crop_tex(kind, age):
    cv = np.zeros((S, S, 4))
    h = [8, 14, 21, 28][age]
    stem = (60, 130, 50)
    for y in range(S - 1, S - 1 - h, -1):
        dot(cv, 15, y, stem); dot(cv, 16, y, shade(stem, 0.8))
    def leaf(cx, cy, rw, rh, col, seed):
        paint(cv, mask_of(lambda d: d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=255)), col, grad=0.3, noise=14, seed=seed)
    if kind == "menta":
        n = [2, 4, 6, 8][age]
        for i in range(n):
            side = -1 if i % 2 == 0 else 1
            cy = S - 4 - i * (h - 4) // max(1, n)
            leaf(16 + side * (3 + age), cy, 3 + (age > 1), 2 + (age > 1), (72 + i * 4, 168, 76), 60 + i)
    else:
        n = [2, 3, 4, 5][age]
        for i in range(n):
            side = -1 if i % 2 == 0 else 1
            cy = S - 5 - i * (h - 6) // max(1, n)
            leaf(16 + side * 4, cy, 4, 2, (74, 150, 60), 70 + i)
        if age == 3:
            top = S - h - 1
            for k in range(12):
                a = k * np.pi / 6
                px, py = int(16 + 6 * np.cos(a)), int(top + 5 * np.sin(a))
                paint(cv, mask_of(lambda d, px=px, py=py: d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=255)), (246, 200, 30), grad=0.2, noise=10, outline=0.7, seed=80 + k)
            paint(cv, mask_of(lambda d, top=top: d.ellipse([12, top - 3, 20, top + 5], fill=255)), (92, 58, 30), grad=0.3, noise=14, seed=95)
        elif age == 2:
            top = S - h - 2
            paint(cv, mask_of(lambda d, top=top: d.ellipse([13, top, 19, top + 5], fill=255)), (140, 170, 60), grad=0.3, noise=10, seed=96)
    return cv

def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)

CROPS = {"menta": "menta_cultivo", "girasol": "girasol_cultivo"}
for kind, bid in CROPS.items():
    for age in range(4):
        save_png(os.path.join(A, f"textures/block/{bid}_{age}.png"), crop_tex(kind, age), "RGBA")
        write(os.path.join(A, f"models/block/{bid}_{age}.json"), {"parent": "minecraft:block/crop", "render_type": "minecraft:cutout",
              "textures": {"crop": f"cocteleria:block/{bid}_{age}"}})
    write(os.path.join(A, f"blockstates/{bid}.json"), {"variants": {f"age={a}": {"model": f"cocteleria:block/{bid}_{a}"} for a in range(4)}})

def cond_age(bid, age):
    return {"condition": "minecraft:block_state_property", "block": f"cocteleria:{bid}", "properties": {"age": str(age)}}

def loot(bid, pools):
    write(os.path.join(D, f"loot_tables/blocks/{bid}.json"), {"type": "minecraft:block", "pools": pools})

def entry(item, lo, hi=None):
    e = {"type": "minecraft:item", "name": item}
    if hi is not None:
        e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
    return e

loot("menta_cultivo", [
    {"rolls": 1, "bonus_rolls": 0, "entries": [entry("cocteleria:menta", 1, 3)], "conditions": [cond_age("menta_cultivo", 3)]},
    {"rolls": 1, "bonus_rolls": 0, "entries": [entry("cocteleria:semilla_menta", 1, 2)]}])
loot("girasol_cultivo", [
    {"rolls": 1, "bonus_rolls": 0, "entries": [entry("cocteleria:semilla_girasol", 2, 4)], "conditions": [cond_age("girasol_cultivo", 3)]},
    {"rolls": 1, "bonus_rolls": 0, "entries": [entry("cocteleria:semilla_girasol", 1, 1)]}])

# ---------------- arboles frutales (limonero, limero, naranjo, arandano) ----------------
TREES = {
    "limonero": ("Limonero", "Lemon Tree", (250, 220, 50)),
    "limero": ("Limero", "Lime Tree", (190, 226, 48)),
    "naranjo": ("Naranjo", "Orange Tree", (246, 150, 30)),
    "arandano_arbusto": ("Arbusto de arándanos", "Cranberry Bush", (176, 30, 56)),
    "pinera": ("Piñera", "Pineapple Plant", (236, 184, 50)),
    "palmera": ("Palmera", "Palm Tree", (112, 72, 38)),
}
def leaf_tex(fruit, age, seed):
    r = np.random.default_rng(seed)
    base = np.zeros((S, S, 4)) + np.array((52, 124, 48, 255), float)
    base[..., :3] += ((r.random((S, S)) - 0.5) * 40)[..., None] * np.array([0.8, 1.0, 0.6])
    n = (r.random((S, S)) < 0.35)
    base[n, :3] = base[n, :3] * 1.35
    holes = r.random((S, S)) < 0.10
    base[holes, 3] = 0
    if age == 0:
        for _ in range(6):
            x, y = r.integers(2, S - 2, 2); dot(base, int(x), int(y), (252, 252, 240))
    else:
        col = fruit if age == 2 else (110, 170, 60)
        for _ in range(7 if age == 2 else 6):
            x, y = r.integers(2, S - 6, 2)
            sz = 4 if age == 2 else 3
            for dx in range(sz):
                for dy in range(sz):
                    if age == 2 and (dx, dy) in ((0, 0), (sz - 1, 0), (0, sz - 1), (sz - 1, sz - 1)):
                        continue
                    c2 = tuple(min(255, int(v * 1.25)) for v in col) if (dx <= 1 and dy <= 1) else (tuple(int(v * 0.78) for v in col) if (dx >= sz - 1 or dy >= sz - 1) else col)
                    dot(base, int(x) + dx, int(y) + dy, c2)
    return base

bark = np.zeros((S, S, 4)) + np.array((96, 66, 38, 255), float)
bark[..., :3] += ((rng.random((S, S)) - 0.5) * 22)[..., None]
for x in range(0, S, 4): bark[:, x, :3] *= 0.8
save_png(os.path.join(A, "textures/block/fruit_bark.png"), bark, "RGBA")
PAL = [(34, 88, 26), (48, 116, 36), (64, 144, 46), (86, 172, 58)]
def leaf16(fruit, age, seed, pal=None, hole_p=0.09):
    """Hojas estilo vanilla: 16x16, 4 verdes en manchas, algunos huecos; fruta de 2x2 px con brillo (como las flores de azalea)."""
    r = np.random.default_rng(seed)
    g = r.random((16, 16))
    out = np.zeros((16, 16, 4))
    for y in range(16):
        for x in range(16):
            v = g[y, x] * 0.55 + g[(y + 1) % 16, x] * 0.15 + g[y, (x + 1) % 16] * 0.15 + g[(y + 1) % 16, (x + 1) % 16] * 0.15
            out[y, x, :3] = (pal or PAL)[min(3, int(v * 4.2))]; out[y, x, 3] = 255
    holes = r.random((16, 16)) < hole_p
    spots = []
    for _ in range(120):
        x, y = int(r.integers(1, 13)), int(r.integers(1, 13))
        if all(abs(x - a) > 3 or abs(y - b) > 3 for a, b in spots):
            spots.append((x, y))
        if len(spots) >= 6:
            break
    for x, y in spots:
        holes[y:y + 3, x:x + 3] = False
    out[holes, 3] = 0
    def px(x, y, c):
        out[y, x, :3] = c; out[y, x, 3] = 255
    for x, y in spots:
        if age == 0:
            for dx, dy in ((0, 0), (1, 1)):
                px(x + dx, y + dy, (250, 250, 240))
        elif age == 1:
            unripe = tuple(int(v * 0.45 + c * 0.55) for v, c in zip(fruit, (120, 170, 60)))
            for dx in (0, 1):
                for dy in (0, 1):
                    px(x + dx, y + dy, unripe)
        else:
            shade = tuple(int(v * 0.7) for v in fruit)
            light = tuple(min(255, int(v * 1.12)) for v in fruit)
            for dx in range(3):
                for dy in range(3):
                    if (dx, dy) in ((0, 0), (2, 0), (0, 2), (2, 2)):
                        continue
                    c = fruit
                    if dy == 2 or dx == 2: c = shade
                    if (dx, dy) == (1, 0) or (dx, dy) == (0, 1): c = light
                    px(x + dx, y + dy, c)
    return out

def sapling16(fruit, seed):
    """Brote estilo sapling de roble: matita de hojas con tallo corto."""
    r = np.random.default_rng(seed)
    cv = np.zeros((16, 16, 4))
    rows = {2: (6, 9), 3: (4, 11), 4: (3, 12), 5: (2, 13), 6: (3, 12), 7: (4, 11), 8: (5, 10)}
    for y, (a, b) in rows.items():
        for x in range(a, b + 1):
            idx = 2 if (x + y) % 3 else 1
            if x <= a + 1 and y <= 4: idx = 3
            if y >= 7 or x >= b - 1: idx = 0 if r.random() < 0.55 else 1
            cv[y, x, :3] = PAL[idx]; cv[y, x, 3] = 255
    for y in range(9, 14):
        for x in (7, 8):
            cv[y, x, :3] = (92, 64, 36) if x == 7 else (68, 46, 26); cv[y, x, 3] = 255
    for (x, y) in ((5, 10), (6, 10), (9, 11), (10, 11)):
        cv[y, x, :3] = PAL[2]; cv[y, x, 3] = 255
    for (x, y) in ((5, 4), (9, 6)):
        cv[y, x, :3] = fruit; cv[y, x, 3] = 255
        cv[y + 1, x, :3] = tuple(int(v * 0.72) for v in fruit); cv[y + 1, x, 3] = 255
    return cv
PALM_PAL = [(48, 104, 28), (74, 134, 36), (104, 164, 46), (140, 192, 64)]
leaf_tex = lambda fruit, age, seed: leaf16(fruit, age, seed, PALM_PAL if fruit == (112, 72, 38) else None, 0.2 if fruit == (112, 72, 38) else 0.09)

BIG = ("limonero", "limero", "naranjo", "palmera")
FRUIT_OF = {"limonero": "limon", "limero": "lima", "naranjo": "naranja", "palmera": "coco"}
for i, (bid, (es, en, fruit)) in enumerate(TREES.items()):
    if bid in BIG:
        for age in range(3):
            save_png(os.path.join(A, f"textures/block/{bid}_leaves_{age}.png"), leaf_tex(fruit, age, 700 + i * 10 + age), "RGBA")
            if bid == "palmera":
                body = [(106, 70, 40), (122, 120, 52), (112, 168, 60)][2 - age] if False else {2: (104, 68, 38), 1: (128, 118, 56), 0: (110, 168, 62)}[age]
                cx = np.zeros((16, 16, 4)) + np.array(body + (255,), float)
                cx[..., :3] += ((rng.random((16, 16)) - 0.5) * 16)[..., None]
                cx[:3, :, :3] *= 1.18; cx[13:, :, :3] *= 0.78
                for ex, ey in ((5, 5), (9, 5), (7, 8)):
                    cx[ey:ey + 2, ex:ex + 2, :3] = (40, 26, 16)
                save_png(os.path.join(A, f"textures/block/palmera_coco_{age}.png"), cx, "RGBA")
                size = {0: 3.0, 1: 3.6, 2: 4.4}[age]
                centers = [(4.5, 8.0, 4.5), (11.2, 7.0, 5.0), (5.0, 6.0, 11.0), (11.0, 8.0, 11.2), (8.0, 5.0, 8.0)]
                els = [{"from": [0, 12, 0], "to": [16, 16, 16], "faces": {f: {"uv": [0, 0, 16, 16], "texture": "#frond"} for f in ("north", "south", "east", "west", "up", "down")}}]
                for (qx, qy, qz) in centers:
                    h = size / 2
                    els.append({"from": [qx - h, qy - h, qz - h], "to": [qx + h, qy + h, qz + h],
                                "faces": {f: {"uv": [0, 0, 16, 16], "texture": "#coco"} for f in ("north", "south", "east", "west", "up", "down")}})
                write(os.path.join(A, f"models/block/{bid}_leaves_{age}.json"), {"parent": "minecraft:block/block", "render_type": "minecraft:cutout_mipped",
                      "textures": {"frond": "cocteleria:block/palmera_fronda", "coco": f"cocteleria:block/palmera_coco_{age}", "particle": "cocteleria:block/palmera_fronda"},
                      "elements": els})
            else:
                write(os.path.join(A, f"models/block/{bid}_leaves_{age}.json"), {"parent": "minecraft:block/cube_all", "render_type": "minecraft:cutout_mipped",
                      "textures": {"all": f"cocteleria:block/{bid}_leaves_{age}"}})
        write(os.path.join(A, f"blockstates/{bid}_leaves.json"), {"multipart": [
            {"when": {"age": str(a)}, "apply": {"model": f"cocteleria:block/{bid}_leaves_{a}"}} for a in range(3)]})
        write(os.path.join(A, f"models/item/{bid}_leaves.json"), {"parent": f"cocteleria:block/{bid}_leaves_2"})
        # brote (sapling) estilo vanilla
        sp = sapling16(fruit, 900 + i)
        save_png(os.path.join(A, f"textures/block/brote_{bid}.png"), sp, "RGBA")
        write(os.path.join(A, f"models/block/brote_{bid}.json"), {"parent": "minecraft:block/cross", "render_type": "minecraft:cutout",
              "textures": {"cross": f"cocteleria:block/brote_{bid}"}})
        write(os.path.join(A, f"blockstates/brote_{bid}.json"), {"variants": {"stage=0": {"model": f"cocteleria:block/brote_{bid}"}, "stage=1": {"model": f"cocteleria:block/brote_{bid}"}}})
        write(os.path.join(A, f"models/item/brote_{bid}.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": f"cocteleria:block/brote_{bid}"}})
        write(os.path.join(D, f"loot_tables/blocks/brote_{bid}.json"), {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0,
              "entries": [{"type": "minecraft:item", "name": f"cocteleria:brote_{bid}"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
        write(os.path.join(D, f"loot_tables/blocks/{bid}_leaves.json"), {"type": "minecraft:block", "pools": [
            {"rolls": 1, "bonus_rolls": 0, "entries": [{"type": "minecraft:item", "name": f"cocteleria:brote_{bid}"}],
             "conditions": [{"condition": "minecraft:table_bonus", "enchantment": "minecraft:fortune", "chances": [0.06, 0.08, 0.1, 0.13]}]},
            {"rolls": 1, "bonus_rolls": 0, "entries": [entry(f"cocteleria:{FRUIT_OF[bid]}", 1, 2)], "conditions": [cond_age(f"{bid}_leaves", 2)]},
            {"rolls": 1, "bonus_rolls": 0, "entries": [entry("minecraft:stick", 1, 2)], "conditions": [{"condition": "minecraft:random_chance", "chance": 0.03}]}]})
        os.makedirs(os.path.join(D, "worldgen/configured_feature"), exist_ok=True)
        palm = bid == "palmera"
        if palm:
            write(os.path.join(D, "worldgen/configured_feature/palmera.json"), {"type": "cocteleria:palm", "config": {}})
        else:
            write(os.path.join(D, f"worldgen/configured_feature/{bid}.json"), {"type": "minecraft:tree", "config": {
                "trunk_provider": {"type": "minecraft:simple_state_provider", "state": {"Name": "minecraft:oak_log", "Properties": {"axis": "y"}}},
                "trunk_placer": {"type": "minecraft:straight_trunk_placer", "base_height": 4, "height_rand_a": 1, "height_rand_b": 0},
                "foliage_provider": {"type": "minecraft:weighted_state_provider", "entries": [
                    {"weight": w, "data": {"Name": f"cocteleria:{bid}_leaves", "Properties": {"age": str(ag)}}} for ag, w in ((2, 5), (1, 3), (0, 1))]},
                "foliage_placer": {"type": "minecraft:blob_foliage_placer", "radius": 2, "offset": 0, "height": 3},
                "minimum_size": {"type": "minecraft:two_layers_feature_size", "limit": 1, "lower_size": 0, "upper_size": 1},
                "dirt_provider": {"type": "minecraft:simple_state_provider", "state": {"Name": "minecraft:dirt"}},
                "decorators": [], "ignore_vines": True}})
        if palm:
            os.makedirs(os.path.join(D, "worldgen/placed_feature"), exist_ok=True)
            os.makedirs(os.path.join(D, "forge/biome_modifier"), exist_ok=True)
            write(os.path.join(D, "worldgen/placed_feature/palmera_playa.json"), {"feature": "cocteleria:palmera", "placement": [
                {"type": "minecraft:rarity_filter", "chance": 5}, {"type": "minecraft:in_square"},
                {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"},
                {"type": "minecraft:block_predicate_filter", "predicate": {"type": "minecraft:matching_blocks", "blocks": "minecraft:sand", "offset": [0, -1, 0]}},
                {"type": "minecraft:biome"}]})
            write(os.path.join(D, "forge/biome_modifier/palmeras_playa.json"), {"type": "forge:add_features", "biomes": "#minecraft:is_beach",
                  "features": "cocteleria:palmera_playa", "step": "vegetal_decoration"})
        continue
    for age in range(3):
        save_png(os.path.join(A, f"textures/block/{bid}_leaves_{age}.png"), leaf_tex(fruit, age, 700 + i * 10 + age), "RGBA")
        els = [{"from": [7, 0, 7], "to": [9, 7, 9], "faces": {f: {"uv": [0, 0, 2, 7] if f not in ("up", "down") else [0, 0, 2, 2], "texture": "#bark"} for f in ("north", "south", "east", "west", "up", "down")}},
               {"from": [1, 5, 1], "to": [15, 15, 15], "faces": {f: {"uv": [0, 0, 16, 16], "texture": "#leaves"} for f in ("north", "south", "east", "west", "up", "down")}}]
        write(os.path.join(A, f"models/block/{bid}_{age}.json"), {"parent": "minecraft:block/block", "render_type": "minecraft:cutout_mipped",
              "textures": {"bark": "cocteleria:block/fruit_bark", "leaves": f"cocteleria:block/{bid}_leaves_{age}", "particle": f"cocteleria:block/{bid}_leaves_{age}"},
              "elements": els})
    write(os.path.join(A, f"blockstates/{bid}.json"), {"variants": {f"age={a}": {"model": f"cocteleria:block/{bid}_{a}"} for a in range(3)}})
    write(os.path.join(A, f"models/item/{bid}.json"), {"parent": f"cocteleria:block/{bid}_2"})
    write(os.path.join(D, f"loot_tables/blocks/{bid}.json"), {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0,
          "entries": [{"type": "minecraft:item", "name": f"cocteleria:{bid}"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})

# ---------------- fronda de palmera (hoja pinnada, bloque de hojas normal) ----------------
def frond16(seed):
    r = np.random.default_rng(seed)
    out = np.zeros((16, 16, 4))
    for y in range(16):
        for x in range(16):
            k = (y + abs(x - 7.5) * 1.6)
            idx = int(k) % 4
            col = PALM_PAL[[1, 2, 3, 2][idx]]
            if abs(x - 7.5) < 1:
                col = (150, 196, 74)
            out[y, x, :3] = col; out[y, x, 3] = 255
    gaps = (np.add.outer(np.arange(16), np.abs(np.arange(16) - 7.5) * 1.6).astype(int) % 4 == 3) & (r.random((16, 16)) < 0.55)
    gaps[:, 7:9] = False
    out[gaps, 3] = 0
    return out
save_png(os.path.join(A, "textures/block/palmera_fronda.png"), frond16(5), "RGBA")
write(os.path.join(A, "models/block/palmera_fronda.json"), {"parent": "minecraft:block/cube_all", "render_type": "minecraft:cutout_mipped",
      "textures": {"all": "cocteleria:block/palmera_fronda"}})
write(os.path.join(A, "blockstates/palmera_fronda.json"), {"variants": {"": {"model": "cocteleria:block/palmera_fronda"}}})
write(os.path.join(A, "models/item/palmera_fronda.json"), {"parent": "cocteleria:block/palmera_fronda"})
write(os.path.join(D, "loot_tables/blocks/palmera_fronda.json"), {"type": "minecraft:block", "pools": [
    {"rolls": 1, "bonus_rolls": 0, "entries": [{"type": "minecraft:item", "name": "cocteleria:brote_palmera"}],
     "conditions": [{"condition": "minecraft:table_bonus", "enchantment": "minecraft:fortune", "chances": [0.04, 0.05, 0.07, 0.09]}]},
    {"rolls": 1, "bonus_rolls": 0, "entries": [entry("minecraft:stick", 1, 2)], "conditions": [{"condition": "minecraft:random_chance", "chance": 0.05}]}]})

# ---------------- tronco de palmera (madera de palmera) ----------------
def palm_log(top):
    r = np.random.default_rng(77 if not top else 78)
    out = np.zeros((16, 16, 3))
    if top:
        cx = cy = 7.5
        for y in range(16):
            for x in range(16):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                base = (176, 140, 90) if int(d) % 3 else (150, 116, 72)
                if d > 7: base = (118, 98, 72)
                out[y, x] = base
    else:
        for y in range(16):
            for x in range(16):
                ring = y % 4
                base = [(142, 122, 96), (122, 104, 80), (160, 140, 112), (128, 108, 84)][ring]
                if x in (3, 8, 12) and ring in (1, 2): base = tuple(int(c * 0.85) for c in base)
                out[y, x] = base
    out += ((r.random((16, 16)) - 0.5) * 10)[..., None]
    return out
save_png(os.path.join(A, "textures/block/palmera_tronco.png"), palm_log(False), "RGB")
save_png(os.path.join(A, "textures/block/palmera_tronco_top.png"), palm_log(True), "RGB")
write(os.path.join(A, "models/block/palmera_tronco.json"), {"parent": "minecraft:block/cube_column",
      "textures": {"end": "cocteleria:block/palmera_tronco_top", "side": "cocteleria:block/palmera_tronco"}})
write(os.path.join(A, "models/block/palmera_tronco_horizontal.json"), {"parent": "minecraft:block/cube_column_horizontal",
      "textures": {"end": "cocteleria:block/palmera_tronco_top", "side": "cocteleria:block/palmera_tronco"}})
write(os.path.join(A, "blockstates/palmera_tronco.json"), {"variants": {
    "axis=y": {"model": "cocteleria:block/palmera_tronco"},
    "axis=z": {"model": "cocteleria:block/palmera_tronco_horizontal", "x": 90},
    "axis=x": {"model": "cocteleria:block/palmera_tronco_horizontal", "x": 90, "y": 90}}})
write(os.path.join(A, "models/item/palmera_tronco.json"), {"parent": "cocteleria:block/palmera_tronco"})
write(os.path.join(D, "loot_tables/blocks/palmera_tronco.json"), {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0,
      "entries": [{"type": "minecraft:item", "name": "cocteleria:palmera_tronco"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
for tag in ("minecraft/tags/blocks/logs", "minecraft/tags/blocks/logs_that_burn", "minecraft/tags/blocks/mineable/axe",
            "minecraft/tags/items/logs", "minecraft/tags/items/logs_that_burn"):
    pth = os.path.join(ROOT, "data", tag + ".json")
    os.makedirs(os.path.dirname(pth), exist_ok=True)
    write(pth, {"replace": False, "values": ["cocteleria:palmera_tronco"]})

# ---------------- freidora ----------------
metal = np.zeros((S, S, 3)) + np.array((120, 124, 132), float)
metal += ((rng.random((S, S)) - 0.5) * 16)[..., None]
metal[:2] *= 1.2; metal[-2:] *= 0.8
save_png(os.path.join(A, "textures/block/fryer_metal.png"), metal, "RGB")
oil = np.zeros((S, S, 3)) + np.array((226, 176, 36), float)
oil += ((rng.random((S, S)) - 0.5) * 18)[..., None]
oil[8:12, 6:12] = oil[8:12, 6:12] * 0.6 + np.array((255, 238, 160)) * 0.4
save_png(os.path.join(A, "textures/block/fryer_oil.png"), oil, "RGB")
dark = np.zeros((S, S, 3)) + np.array((50, 52, 58), float)
save_png(os.path.join(A, "textures/block/fryer_dark.png"), dark, "RGB")

def fbox(f, t, tex):
    return {"from": f, "to": t, "faces": {k: {"uv": [0, 0, 16, 16], "texture": f"#{tex}"} for k in ("north", "south", "east", "west", "up", "down")}}
base_els = [fbox([1, 0, 1], [15, 1, 15], "metal"), fbox([1, 1, 1], [15, 7, 2], "metal"), fbox([1, 1, 14], [15, 7, 15], "metal"),
            fbox([1, 1, 2], [2, 7, 14], "metal"), fbox([14, 1, 2], [15, 7, 14], "metal"), fbox([2, 1, 2], [14, 3, 14], "dark"),
            fbox([15, 4, 6], [17, 5, 10], "dark"), fbox([6, 5, 0.5], [10, 6, 1], "dark")]
for lvl, extra in ((0, []), (1, [fbox([2, 3, 2], [14, 5.5, 14], "oil")])):
    write(os.path.join(A, f"models/block/fryer_{lvl}.json"), {"parent": "minecraft:block/block", "render_type": "minecraft:cutout",
          "textures": {"metal": "cocteleria:block/fryer_metal", "oil": "cocteleria:block/fryer_oil", "dark": "cocteleria:block/fryer_dark", "particle": "cocteleria:block/fryer_metal"},
          "elements": base_els + extra})
write(os.path.join(A, "blockstates/freidora.json"), {"variants": {f"oil={o}": {"model": f"cocteleria:block/fryer_{1 if o else 0}"} for o in range(5)}})
write(os.path.join(A, "models/item/freidora.json"), {"parent": "cocteleria:block/fryer_1"})
write(os.path.join(D, "loot_tables/blocks/freidora.json"), {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0,
      "entries": [{"type": "minecraft:item", "name": "cocteleria:freidora"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})

# ---------------- recetas de crafteo (preparaciones) ----------------
def recipe(name, obj):
    write(os.path.join(D, f"recipes/{name}.json"), obj)
def it(x): return {"item": x}
recipe("hielo", {"type": "minecraft:crafting_shapeless", "ingredients": [it("minecraft:ice")], "result": {"item": "cocteleria:hielo", "count": 4}})
recipe("hielo_nieve", {"type": "minecraft:crafting_shapeless", "ingredients": [it("minecraft:snow_block")], "result": {"item": "cocteleria:hielo", "count": 2}})
recipe("cuchillo", {"type": "minecraft:crafting_shaped", "pattern": ["I", "S"], "key": {"I": it("minecraft:iron_ingot"), "S": it("minecraft:stick")}, "result": {"item": "cocteleria:cuchillo"}})
recipe("papas_cortadas", {"type": "minecraft:crafting_shapeless", "ingredients": [it("minecraft:potato"), it("cocteleria:cuchillo")], "result": {"item": "cocteleria:papas_cortadas", "count": 2}})
recipe("aceite", {"type": "minecraft:crafting_shapeless", "ingredients": [it("cocteleria:semilla_girasol")] * 4 + [it("minecraft:glass_bottle")], "result": {"item": "cocteleria:aceite"}})
recipe("freidora", {"type": "minecraft:crafting_shaped", "pattern": ["I I", "IBI", "III"], "key": {"I": it("minecraft:iron_ingot"), "B": it("minecraft:bucket")}, "result": {"item": "cocteleria:freidora"}})
recipe("semilla_menta", {"type": "minecraft:crafting_shapeless", "ingredients": [it("cocteleria:menta")], "result": {"item": "cocteleria:semilla_menta", "count": 2}})
recipe("semilla_girasol", {"type": "minecraft:crafting_shapeless", "ingredients": [it("minecraft:sunflower")], "result": {"item": "cocteleria:semilla_girasol", "count": 2}})
for bid, fr in (("limonero", "limon"), ("limero", "lima"), ("naranjo", "naranja"), ("arandano_arbusto", "arandano"), ("pinera", "pina"), ("palmera", "coco")):
    out = f"cocteleria:brote_{bid}" if bid in BIG else f"cocteleria:{bid}"
    recipe(bid, {"type": "minecraft:crafting_shapeless", "ingredients": [it(f"cocteleria:{fr}"), it("minecraft:sand" if bid == "palmera" else "minecraft:dirt")], "result": {"item": out}})
# primera planta sin tener la fruta: con cosas de vanilla
def sh(name, ings, res):
    recipe(name, {"type": "minecraft:crafting_shapeless", "ingredients": [it(i) for i in ings], "result": {"item": res}})
sh("limonero_inicial", ["minecraft:oak_sapling", "minecraft:yellow_dye", "minecraft:dirt"], "cocteleria:brote_limonero")
sh("limero_inicial", ["minecraft:oak_sapling", "minecraft:lime_dye", "minecraft:dirt"], "cocteleria:brote_limero")
sh("naranjo_inicial", ["minecraft:oak_sapling", "minecraft:orange_dye", "minecraft:dirt"], "cocteleria:brote_naranjo")
sh("arandano_inicial", ["minecraft:sweet_berries", "minecraft:dirt"], "cocteleria:arandano_arbusto")
sh("pinera_inicial", ["minecraft:cactus", "minecraft:yellow_dye", "minecraft:dirt"], "cocteleria:pinera")
sh("palmera_inicial", ["minecraft:jungle_sapling", "minecraft:sand"], "cocteleria:brote_palmera")
sh("semilla_menta_inicial", ["minecraft:wheat_seeds", "minecraft:fern"], "cocteleria:semilla_menta")

# ---------------- lang ----------------
L = {
    "es": {"item.cuchillo": "Cuchillo de cocina", "item.papas_cortadas": "Papas cortadas", "item.papas_fritas": "Papas fritas (porción)",
           "item.semilla_menta": "Semillas de menta", "item.semilla_girasol": "Semillas de girasol",
           "block.menta_cultivo": "Menta (cultivo)", "block.girasol_cultivo": "Girasol (cultivo)", "block.freidora": "Freidora",
           "msg.fryer_nooil": "La freidora no tiene aceite. Echa aceite con clic derecho", "msg.fryer_filled": "Echaste aceite a la freidora",
           "msg.fryer_done": "¡Papas fritas listas!", "msg.fryer_hint": "Clic derecho con aceite para llenarla y con papas cortadas para freír",
           "msg.fryer_full": "La freidora ya está llena de aceite", "tooltip.fruit": "Clic derecho cuando esté madura para cosechar",
           "tip.fries": "Clic derecho a un plato vacío para servirlas", "tip.knife": "Úsalo en la mesa de crafteo con una papa para cortarla"},
    "en": {"item.cuchillo": "Kitchen Knife", "item.papas_cortadas": "Cut Potatoes", "item.papas_fritas": "Fries (portion)",
           "item.semilla_menta": "Mint Seeds", "item.semilla_girasol": "Sunflower Seeds",
           "block.menta_cultivo": "Mint (crop)", "block.girasol_cultivo": "Sunflower (crop)", "block.freidora": "Deep Fryer",
           "msg.fryer_nooil": "The fryer has no oil. Right-click with oil to fill it", "msg.fryer_filled": "You filled the fryer with oil",
           "msg.fryer_done": "Fries are ready!", "msg.fryer_hint": "Right-click with oil to fill it and with cut potatoes to fry",
           "msg.fryer_full": "The fryer is already full of oil", "tooltip.fruit": "Right-click when ripe to harvest",
           "tip.fries": "Right-click an empty plate to serve them", "tip.knife": "Use it in the crafting grid with a potato to cut it"},
}
for lang, key in (("es_cl", "es"), ("es_es", "es"), ("en_us", "en")):
    path = os.path.join(A, "lang", f"{lang}.json")
    data = json.load(open(path, encoding="utf-8"))
    for k, v in L[key].items():
        if k.startswith("item."): data["item.cocteleria." + k[5:]] = v
        elif k.startswith("block."): data["block.cocteleria." + k[6:]] = v
        else: data["cocteleria." + k] = v
    for bid, (es, en, _c) in TREES.items():
        data[f"block.cocteleria.{bid}"] = es if key == "es" else en
        data[f"item.cocteleria.{bid}"] = es if key == "es" else en
        if bid in BIG:
            data[f"block.cocteleria.{bid}_leaves"] = (f"Hojas de {es.lower()}" if bid != "palmera" else "Racimo de cocos") if key == "es" else (f"{en} Leaves" if bid != "palmera" else "Coconut Cluster")
            if bid == "palmera":
                data["block.cocteleria.palmera_fronda"] = "Fronda de palmera" if key == "es" else "Palm Frond"
                data["block.cocteleria.palmera_tronco"] = "Tronco de palmera" if key == "es" else "Palm Log"
            data[f"block.cocteleria.brote_{bid}"] = f"Brote de {es.lower()}" if key == "es" else f"{en} Sapling"
    write(path, data)
print("granja generada")
