"""Tragos servidos sobre la mesa/posavasos: modelos (vaso + liquido + bombilla), blockstate y textos."""
import json, os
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

tall = json.load(open(os.path.join(A, "models/block/tall_glass.json")))
coaster = json.load(open(os.path.join(A, "models/block/coaster.json")))

def shift(el, dy):
    e = json.loads(json.dumps(el))
    e["from"][1] += dy; e["to"][1] += dy
    return e

def faces(tex, uv=(0, 0, 16, 16)):
    return {f: {"uv": list(uv), "texture": tex} for f in ("north", "south", "east", "west", "up")}

LEVELS = [7.2, 4.8, 2.4]
for i, cid in enumerate(IDS):
    for sips, h in enumerate(LEVELS):
        for co in (False, True):
            dy = 0.6 if co else 0.0
            els = [shift(e, dy) for e in tall["elements"]]
            els.append({"from": [6.05, 1 + dy, 6.05], "to": [9.95, 1 + h + dy, 9.95], "faces": faces("#liquid")})
            els.append({"from": [8.5, 1.5 + dy, 6.4], "to": [9.1, 12.5 + dy, 7.0], "faces": faces("#straw", (0, 0, 2, 16))})
            tex = {"0": "cocteleria:block/tall_glass", "liquid": f"cocteleria:block/drink_{cid}",
                   "straw": "cocteleria:block/drink_straw", "particle": "cocteleria:block/tall_glass"}
            if co:
                tex["coaster"] = "cocteleria:block/coaster"
                for e in coaster["elements"]:
                    c = json.loads(json.dumps(e))
                    for f in c["faces"].values(): f["texture"] = "#coaster"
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
