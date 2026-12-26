"""Tragos servidos sobre la mesa/posavasos: modelos (vaso + liquido + bombilla), blockstate y textos."""
import math, json, os
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria")
for p in ("textures/block", "models/block"):
    os.makedirs(os.path.join(A, p), exist_ok=True)

# mismo orden que PlacedDrinkBlock.IDS
COL = {
    "mojito": [(206, 236, 188)], "margarita": [(214, 230, 120)], "pina_colada": [(250, 244, 204)],
    "blue_lagoon": [(36, 142, 232)], "tequila_sunrise": [(255, 214, 70), (230, 60, 30)],
    "cosmopolitan": [(226, 62, 104)], "whisky_sour": [(228, 166, 62)], "black_russian": [(48, 28, 22)],
    "green_fairy": [(124, 222, 92)], "mai_tai": [(236, 124, 44), (250, 190, 90)],
    "sangria": [(142, 30, 52)], "long_island": [(186, 122, 62)],
    "jugo_naranja": [(255, 160, 40)], "limonada": [(250, 240, 150)], "jugo_frambuesa": [(222, 44, 96)],
    "jugo_melon": [(196, 232, 140)], "jugo_pina": [(250, 226, 110)], "jugo_arandano": [(160, 26, 60)],
    "agua_coco": [(240, 246, 238)],
}
IDS = list(COL)
rng = np.random.default_rng(5)

def write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)

for cid, cols in COL.items():
    img = np.zeros((16, 16, 4))
    for y in range(16):
        t = y / 15.0
        c = np.array(cols[0], float) if len(cols) == 1 else np.array(cols[0], float) * (1 - t) + np.array(cols[1], float) * t
        img[y, :, :3] = c
    img[..., :3] += ((rng.random((16, 16)) - 0.5) * 10)[..., None]
    img[..., 3] = 235
    Image.fromarray(np.clip(img, 0, 255).astype("uint8"), "RGBA").save(os.path.join(A, f"textures/block/drink_{cid}.png"))

straw = np.zeros((16, 16, 4))
for y in range(16):
    straw[y, :, :3] = (235, 235, 235) if (y // 2) % 2 == 0 else (210, 40, 50)
straw[..., 3] = 255
Image.fromarray(straw.astype("uint8"), "RGBA").save(os.path.join(A, "textures/block/drink_straw.png"))

# ---------------- texturas de adornos ----------------
def save(name, arr):
    Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGBA").save(os.path.join(A, f"textures/block/{name}.png"))

def wheel(name, rind, flesh, seg):
    im = np.zeros((16, 16, 4))
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d <= 7.3:
                if d > 6.0: c = rind
                elif d < 1.0 or abs((x - 7.5)) < 0.7 or abs(y - 7.5) < 0.7 or abs(abs(x - 7.5) - abs(y - 7.5)) < 0.7: c = seg
                else: c = flesh
                im[y, x] = (*c, 255)
    save(name, im)

wheel("drink_wheel_lime", (60, 150, 40), (170, 225, 90), (225, 245, 170))
wheel("drink_wheel_orange", (240, 130, 20), (255, 176, 50), (255, 222, 150))
wheel("drink_wheel_lemon", (240, 205, 40), (255, 236, 110), (255, 250, 200))
def solid(name, col, noise=10, alpha=255):
    im = np.zeros((16, 16, 4)) + np.array((*col, alpha), float)
    im[..., :3] += ((rng.random((16, 16)) - 0.5) * noise)[..., None]
    im[..., 3] = alpha
    save(name, im)
solid("drink_cherry", (170, 20, 40), 14)
solid("drink_mint", (60, 170, 70), 30)
solid("drink_pine", (245, 205, 60), 20)
solid("drink_pine_leaf", (60, 140, 50), 24)
solid("drink_salt", (250, 250, 250), 12)
solid("drink_ice", (235, 248, 255), 8, 150)
solid("drink_wood", (122, 80, 44), 16)
solid("drink_pick", (200, 170, 110), 8)
um = np.zeros((16, 16, 4))
for x in range(16):
    um[:, x, :3] = (240, 90, 140) if (x // 3) % 2 == 0 else (255, 240, 245)
um[..., 3] = 255
save("drink_umbrella", um)
tiki = np.zeros((16, 16, 4)) + np.array((122, 80, 44, 255), float)
tiki[..., :3] += ((rng.random((16, 16)) - 0.5) * 16)[..., None]
tiki[3:5, 2:14, :3] = (60, 36, 18)
for ex in (4, 10): tiki[6:8, ex:ex + 2, :3] = (250, 230, 170); tiki[6:8, ex + 1:ex + 2, :3] = (30, 20, 10)
tiki[9:12, 6:10, :3] = (50, 28, 14)
tiki[12:14, 4:12, :3] = (240, 230, 200)
save("drink_tiki", tiki)

# vidrio visible: azulado claro semitransparente con brillos (el vidrio del bar es casi invisible y el vaso parecia flotar en pedazos)
import random as _r
_g = Image.new("RGBA", (16, 16))
_rr = _r.Random(7)
for _y in range(16):
    for _x in range(16):
        _a = 150 + _rr.randint(-14, 14)
        _c = (196, 224, 240)
        if _x in (0, 15) or _y in (0, 15): _c, _a = (232, 246, 255), 200
        if _x in (3, 4) and 2 < _y < 13: _c, _a = (255, 255, 255), 215
        _g.putpixel((_x, _y), _c + (_a,))
_g.save(os.path.join(A, "textures/block/drink_glass.png"))

# ---------------- geometria de los vasos ----------------
def face6(tex):
    return {f: {"uv": [0, 0, 16, 16], "texture": tex} for f in ("north", "south", "east", "west", "up", "down")}

def box(x1, y1, z1, x2, y2, z2, tex):
    return {"from": [x1, y1, z1], "to": [x2, y2, z2], "faces": face6(tex)}

T8 = math.tan(math.radians(22.5)); R2 = math.sqrt(0.5)

def _wall(cx, cz, length, t, y0, y1, tex, ang):
    e = {"from": [8 + cx - length / 2, y0, 8 + cz - t / 2], "to": [8 + cx + length / 2, y1, 8 + cz + t / 2], "faces": face6(tex)}
    if ang:
        e["rotation"] = {"origin": [8 + cx, y0, 8 + cz], "axis": "y", "angle": ang}
    return e

def shell(hw, y0, y1, tex="#glass", t=0.4):
    """Pared octogonal (aprox. de un vaso redondo): 4 paredes rectas + 4 diagonales."""
    d = hw - t / 2
    ln = 2 * hw * T8 + t * 1.2
    out = [_wall(0, d, ln, t, y0, y1, tex, 0), _wall(0, -d, ln, t, y0, y1, tex, 0)]
    for sx in (1, -1):
        e = _wall(d, 0, ln, t, y0, y1, tex, 0)
        e["from"] = [8 + d - t / 2, y0, 8 - ln / 2]; e["to"] = [8 + d + t / 2, y1, 8 + ln / 2]
        if sx < 0:
            e["from"][0] = 8 - d - t / 2; e["to"][0] = 8 - d + t / 2
        out.append(e)
    for ax, ang in ((1, 45), (-1, -45)):
        for sg in (1, -1):
            out.append(_wall(sg * d * R2, ax * sg * d * R2 * (1 if ax == 1 else 1), ln, t, y0, y1, tex, ang) if False else
                       _wall(sg * d * R2, sg * ax * d * R2, ln, t, y0, y1, tex, ang))
    return out

def solid(hw, y0, y1, tex):
    """Cilindro macizo octogonal: 4 tiras que se cruzan."""
    sl = 2 * hw * T8
    out = [box(8 - hw, y0, 8 - sl / 2, 8 + hw, y1, 8 + sl / 2, tex), box(8 - sl / 2, y0, 8 - hw, 8 + sl / 2, y1, 8 + hw, tex)]
    for ang in (45, -45):
        e = box(8 - hw, y0, 8 - sl / 2, 8 + hw, y1, 8 + sl / 2, tex)
        e["rotation"] = {"origin": [8, y0, 8], "axis": "y", "angle": ang}
        out.append(e)
    return out

def tiers_curve(y0, pts):
    return [(y0 + i * 0.0, 0, 0) for i in range(0)] or pts

TIERS = {
    "margarita": (5.2, [(5.2, 6.2, 1.5), (6.2, 7.2, 2.5), (7.2, 8.2, 3.5), (8.2, 9.2, 4.5)]),  # = copa de coctel decorativa
    "hurricane": (5.0, [(5.0, 6.0, 2.0), (6.0, 7.0, 3.0), (7.0, 8.5, 3.6), (8.5, 10.0, 3.7), (10.0, 11.0, 3.3), (11.0, 12.0, 2.8)]),
    "martini": (6.0, [(6.0 + i * 0.65, 6.65 + i * 0.65, 1.0 + i * 0.7) for i in range(8)]),
    "wine": (5.5, [(5.5, 6.3, 2.2), (6.3, 7.5, 3.0), (7.5, 9.0, 3.5), (9.0, 10.5, 3.6), (10.5, 11.5, 3.3), (11.5, 12.2, 2.8)]),
}
# cada coctel: (vaso, liquido, adornos, hielo, bombilla)
SPEC = {
    "mojito": ("highball", ["mint", "lime"], True, True), "margarita": ("margarita", ["salt", "lime"], False, False),
    "pina_colada": ("hurricane", ["pine", "cherry"], False, True), "blue_lagoon": ("hurricane", ["orange", "cherry"], True, False),
    "tequila_sunrise": ("highball", ["orange", "cherry"], True, True), "cosmopolitan": ("martini", ["orange"], False, False),
    "whisky_sour": ("rocks", ["lemon", "cherry"], True, False), "black_russian": ("rocks", [], True, False),
    "green_fairy": ("martini", ["lime"], False, False), "mai_tai": ("tiki", ["mint", "umbrella"], False, False),
    "sangria": ("wine", ["orange", "cherry"], False, False), "long_island": ("highball", ["lemon", "cherry"], True, True),
    "jugo_naranja": ("highball", ["orange"], True, True), "limonada": ("highball", ["lemon", "mint"], True, True),
    "jugo_frambuesa": ("highball", ["cherry", "mint"], True, True), "jugo_melon": ("hurricane", ["lime"], False, True),
    "jugo_pina": ("hurricane", ["pine"], False, True), "jugo_arandano": ("wine", ["cherry"], False, True),
    "agua_coco": ("hurricane", ["mint"], True, True),
}
LEVELS = [1.0, 0.62, 0.3]
SC = 1.3

def build(cid, f):
    kind, garn, ice, straw = SPEC[cid]
    els = []
    liquid = []   # (hw, y0, y1)
    top, rim = 0, 2.5
    if kind in ("highball", "rocks"):
        h = 9.0 if kind == "highball" else 5.5
        els += solid(2.7, 0, 0.9, "#glass")
        els += shell(2.5, 0.9, h)
        liquid = [(2.15, 0.9, h - 1.0)]
        top, rim = h, 2.5
    elif kind == "tiki":
        els.append(box(5, 0, 5, 11, 0.6, 11, "#wood"))
        els += shell(3.0, 0.6, 8.0, "#wood", 0.5)
        els.append(box(5, 0.6, 4.95, 11, 8.0, 5.0, "#tiki")); els.append(box(5, 0.6, 11.0, 11, 8.0, 11.05, "#tiki"))
        els.append(box(11, 2, 7.2, 12.6, 6, 8.8, "#wood")); els.append(box(11, 1.4, 7.2, 12.6, 2, 8.8, "#wood")); els.append(box(11, 6, 7.2, 12.6, 6.6, 8.8, "#wood"))
        liquid = [(2.5, 0.6, 7.2)]
        top, rim = 8.0, 3.0
    else:
        stem, tiers = TIERS[kind]
        els += solid(3.0, 0, 0.6, "#glass"); els += solid(1.5, 0.6, 1.0, "#glass")
        els.append(box(7.5, 1.0, 7.5, 8.5, stem, 8.5, "#glass"))
        for i, (y0, y1, hw) in enumerate(tiers):
            if i == 0: els += solid(hw, y0, y1, "#glass")
            else: els += shell(hw, y0, y1)
        ymax = tiers[-1][1]
        cut = tiers[0][0] + (ymax - tiers[0][0]) * 0.86
        for i, (y0, y1, hw) in enumerate(tiers):
            if y0 < cut: liquid.append((hw - 0.5, y0 + (0.3 if i == 0 else 0), min(y1, cut)))
        top, rim = ymax, tiers[-1][2]
    # liquido segun el sorbo
    ly0 = liquid[0][1]; ly1 = liquid[-1][2]
    ycut = ly0 + (ly1 - ly0) * f
    for hw, y0, y1 in liquid:
        if y0 >= ycut: continue
        els += solid(hw, y0, min(y1, ycut), "#liquid")
    if ice:
        for (ix, iz) in ((6.4, 6.5), (8.3, 8.0)):
            els.append(box(ix, ycut - 1.4, iz, ix + 1.7, ycut + 0.3, iz + 1.7, "#ice"))
    if straw:
        sy0 = (liquid[1][1] + 0.4) if len(liquid) > 1 else (liquid[0][1] + 0.6)
        els.append(box(8.6, sy0, 6.6, 9.2, top + 3.5, 7.2, "#straw"))
    for g in garn:
        if g in ("lime", "orange", "lemon"):
            x = 8 + rim - 1.0
            els.append({"from": [x, top - 1.4, 7.8], "to": [x + 2.4, top + 1.0, 8.2], "faces": {"south": {"uv": [0, 0, 16, 16], "texture": f"#wheel_{g}"}, "north": {"uv": [16, 0, 0, 16], "texture": f"#wheel_{g}"}}})
        elif g == "cherry":
            els.append(box(8 - rim + 0.7, top - 0.2, 7.2, 8 - rim + 2.0, top + 1.1, 8.5, "#cherry"))
            els.append(box(8 - rim + 1.2, top + 1.1, 7.75, 8 - rim + 1.5, top + 2.6, 8.0, "#pick"))
        elif g == "mint":
            els.append(box(7.0, top - 0.4, 7.4, 8.6, top + 1.5, 8.6, "#mint")); els.append(box(8.2, top - 0.2, 8.2, 9.5, top + 1.9, 9.4, "#mint"))
        elif g == "pine":
            els.append(box(8 - rim - 0.2, top - 1.4, 7.4, 8 - rim + 1.8, top + 0.8, 8.5, "#pine"))
            els.append(box(8 - rim, top + 0.8, 7.6, 8 - rim + 1.4, top + 2.4, 8.3, "#pine_leaf"))
        elif g == "salt":
            els += shell(rim, top - 0.35, top + 0.1, "#salt", 0.5)
        elif g == "umbrella":
            els.append(box(9.0, top - 2, 8.0, 9.3, top + 3.2, 8.3, "#pick"))
            els.append(box(7.2, top + 2.8, 6.4, 11.2, top + 3.5, 10.4, "#umbrella"))
    return els

LIQ_ONLY_GLASS = "cocteleria:block/tall_glass"
for i, cid in enumerate(IDS):
    for sips, f in enumerate(LEVELS):
        for co in (False, True):
            dy = 0.6 if co else 0.0
            els = []
            for e in build(cid, f):
                e = json.loads(json.dumps(e))
                for k in ("from", "to"):
                    sc = 1.0 if SPEC[cid][0] == "margarita" else SC
                    e[k][0] = 8 + (e[k][0] - 8) * sc; e[k][2] = 8 + (e[k][2] - 8) * sc; e[k][1] *= sc
                e["from"][1] += dy; e["to"][1] += dy
                els.append(e)
            tex = {"glass": "cocteleria:block/drink_glass", "liquid": f"cocteleria:block/drink_{cid}", "straw": "cocteleria:block/drink_straw",
                   "ice": "cocteleria:block/drink_ice", "mint": "cocteleria:block/drink_mint", "cherry": "cocteleria:block/drink_cherry",
                   "pine": "cocteleria:block/drink_pine", "pine_leaf": "cocteleria:block/drink_pine_leaf", "salt": "cocteleria:block/drink_salt",
                   "wood": "cocteleria:block/drink_wood", "tiki": "cocteleria:block/drink_tiki", "pick": "cocteleria:block/drink_pick",
                   "umbrella": "cocteleria:block/drink_umbrella", "wheel_lime": "cocteleria:block/drink_wheel_lime",
                   "wheel_orange": "cocteleria:block/drink_wheel_orange", "wheel_lemon": "cocteleria:block/drink_wheel_lemon",
                   "particle": LIQ_ONLY_GLASS}
            if co:
                tex["coaster"] = "cocteleria:block/coaster"
                for e in json.load(open(os.path.join(A, "models/block/coaster.json")))["elements"]:
                    c = json.loads(json.dumps(e))
                    for fc in c["faces"].values(): fc["texture"] = "#coaster"
                    els.append(c)
            write(os.path.join(A, f"models/block/placed_{cid}_{sips}{'_c' if co else ''}.json"),
                  {"parent": "minecraft:block/block", "render_type": "minecraft:translucent", "textures": tex, "elements": els})

variants = {}
for i, cid in enumerate(IDS):
    for sips in range(3):
        for co in (False, True):
            variants[f"coaster={'true' if co else 'false'},drink={i},sips={sips}"] = {
                "model": f"cocteleria:block/placed_{cid}_{sips}{'_c' if co else ''}"}
write(os.path.join(A, "blockstates/placed_drink.json"), {"variants": variants})

L = {
    "es_cl": {"block.cocteleria.placed_drink": "Trago servido", "cocteleria.msg.sip": "Sorbo %s/%s",
              "cocteleria.msg.drink_placed": "Trago dejado. Clic derecho para tomarlo con bombilla; agachado con la mano vacía para recogerlo.",
              "cocteleria.tooltip.sips": "Sorbos restantes: %s",
              "cocteleria.tooltip.drink_hint": "Clic derecho: tomar a sorbos. Agachado + clic en una mesa o posavasos: dejarlo y tomarlo con bombilla."},
    "en_us": {"block.cocteleria.placed_drink": "Served Drink", "cocteleria.msg.sip": "Sip %s/%s",
              "cocteleria.msg.drink_placed": "Drink set down. Right-click to sip with the straw; sneak with an empty hand to pick it up.",
              "cocteleria.tooltip.sips": "Sips left: %s",
              "cocteleria.tooltip.drink_hint": "Right-click: sip it. Sneak + click on a table or coaster: set it down and sip with a straw."},
}
L["es_es"] = L["es_cl"]
for key, d in L.items():
    path = os.path.join(A, "lang", key + ".json")
    data = json.load(open(path, encoding="utf-8"))
    data.update(d)
    write(path, data)
print("tragos generados", len(variants))
