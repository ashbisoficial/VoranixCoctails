"""Freidora de cafeteria: cuerpo de acero con panel, canasto de alambre que sube y baja, aceite que burbujea (textura animada)."""
import json, os, random
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria")
TB = os.path.join(A, "textures/block"); MB = os.path.join(A, "models/block")
rnd = random.Random(8)

def save(name, im): im.save(os.path.join(TB, name + ".png"))
def write(path, o): json.dump(o, open(path, "w", encoding="utf-8"), indent=1)

# --- texturas ---
steel = Image.new("RGBA", (16, 16), (150, 156, 166, 255)); d = ImageDraw.Draw(steel)
for y in range(16):
    for x in range(16):
        k = 1 + 0.06 * ((x * 7 + y * 3) % 5 - 2) / 2
        steel.putpixel((x, y), tuple(min(255, int(v * k)) for v in (156, 162, 172)) + (255,))
d.line([(0, 0), (15, 0)], fill=(206, 212, 222, 255)); d.line([(0, 15), (15, 15)], fill=(110, 116, 126, 255))
save("fryer_steel", steel)
panel = Image.new("RGBA", (16, 16), (46, 48, 54, 255)); d = ImageDraw.Draw(panel)
d.rectangle([1, 1, 14, 14], outline=(80, 84, 92, 255))
d.ellipse([2, 4, 5, 7], fill=(200, 200, 208, 255)); d.point([(3, 4)], fill=(60, 60, 66, 255)); d.line([(3, 5), (4, 6)], fill=(60, 60, 66, 255))
d.ellipse([7, 4, 10, 7], fill=(200, 200, 208, 255)); d.line([(8, 5), (9, 4)], fill=(60, 60, 66, 255))
d.rectangle([11, 10, 13, 12], fill=(210, 50, 40, 255)); d.rectangle([2, 10, 4, 12], fill=(60, 200, 80, 255))
d.line([(2, 14), (13, 14)], fill=(120, 124, 132, 255))
save("fryer_panel", panel)
dark = Image.new("RGBA", (16, 16), (34, 34, 40, 255)); save("fryer_inside", dark)
black = Image.new("RGBA", (16, 16), (28, 28, 32, 255)); save("fryer_handle", black)
mesh = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(mesh)
for i in range(0, 16, 3):
    d.line([(i, 0), (i, 15)], fill=(190, 194, 202, 255)); d.line([(0, i), (15, i)], fill=(190, 194, 202, 255))
d.rectangle([0, 0, 15, 0], fill=(220, 224, 232, 255)); save("fryer_mesh", mesh)
oil = Image.new("RGBA", (16, 16), (224, 170, 30, 255))
for _ in range(14): oil.putpixel((rnd.randrange(16), rnd.randrange(16)), (240, 198, 70, 255))
save("fryer_oil_still", oil)
frames = 8; strip = Image.new("RGBA", (16, 16 * frames), (0, 0, 0, 0))
for f in range(frames):
    fr = oil.copy()
    for _ in range(9):
        x, y = rnd.randrange(1, 15), rnd.randrange(1, 15); r = rnd.choice((0, 1, 1))
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + 0.5:
                    fr.putpixel((x + dx, y + dy), (255, 236, 150, 255) if (dx, dy) != (0, 0) or r == 0 else (248, 214, 100, 255))
    strip.paste(fr, (0, 16 * f))
save("fryer_oil_bubble", strip)
write(os.path.join(TB, "fryer_oil_bubble.png.mcmeta"), {"animation": {"frametime": 2}})
def fries(col, hi, name):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for x in range(0, 16, 2): dd.rectangle([x, 0, x, 15], fill=col if (x // 2) % 2 else hi)
    for y in range(3, 16, 5): dd.line([(0, y), (15, y)], fill=tuple(int(v * .8) for v in col[:3]) + (255,))
    save(name, im)
fries((236, 214, 140, 255), (248, 232, 170, 255), "fryer_fries_raw")
fries((226, 160, 40, 255), (246, 196, 70, 255), "fryer_fries_gold")

def box(f, t, tex, faces=("north", "south", "east", "west", "up", "down")):
    return {"from": list(f), "to": list(t), "faces": {k: {"uv": [0, 0, 16, 16], "texture": f"#{tex}"} for k in faces}}
TEXT = {"steel": "cocteleria:block/fryer_steel", "panel": "cocteleria:block/fryer_panel", "inside": "cocteleria:block/fryer_inside",
        "handle": "cocteleria:block/fryer_handle", "mesh": "cocteleria:block/fryer_mesh", "oil": "cocteleria:block/fryer_oil_still",
        "bubble": "cocteleria:block/fryer_oil_bubble", "raw": "cocteleria:block/fryer_fries_raw", "gold": "cocteleria:block/fryer_fries_gold",
        "particle": "cocteleria:block/fryer_steel"}
def model(name, els, ct="minecraft:cutout"):
    write(os.path.join(MB, name + ".json"), {"parent": "minecraft:block/block", "render_type": ct, "textures": TEXT, "elements": els})

body = [box((1, 0, 2), (15, 1, 14), "steel"),
        box((1, 1, 2), (2, 9, 14), "steel"), box((14, 1, 2), (15, 9, 14), "steel"),
        box((2, 1, 13), (14, 9, 14), "steel"), box((2, 1, 2), (14, 9, 3), "steel"),
        box((2, 1, 3), (14, 2.5, 13), "inside", ("up",)),
        box((2, 0.5, 0.5), (14, 8, 2), "panel", ("north",)), box((2, 0.5, 1.9), (14, 8, 2), "steel", ("up", "down", "east", "west")),
        box((1, 0, 2.5), (3, 0.01, 4.5), "steel"), box((13, 0, 11.5), (15, 0.01, 13.5), "steel"),
        box((0, 9, 2), (1, 10, 14), "steel", ("up", "north", "south", "west")), box((15, 9, 2), (16, 10, 14), "steel", ("up", "north", "south", "east")),
        box((1, 8.8, 2), (15, 9, 14), "steel", ("up",)) if False else box((1, 9, 13.2), (15, 10, 14), "steel"), box((1, 9, 2), (15, 10, 2.8), "steel")]
# panel frontal con cara hacia el norte (frente del bloque)
model("fryer_body", body)
for i in range(1, 5):
    y = 2.5 + i * 1.1
    model(f"fryer_oil_{i}", [box((2, y, 3), (14, y + 0.01, 13), "oil", ("up",))])
    model(f"fryer_oilb_{i}", [box((2, y, 3), (14, y + 0.01, 13), "bubble", ("up",))])
def basket(dy, fries_tex):
    els = [box((3, 2 + dy, 4), (13, 8 + dy, 12), "mesh"),
           box((6.5, 8 + dy - 1, -4), (9.5, 9 + dy - 1, 4), "handle"), box((7, 8 + dy - 1.5, 3.5), (9, 8 + dy, 4.5), "handle")]
    return els
def fries_els(dy, tex):
    return [box((4, 3 + dy, 5), (12, 6.8 + dy, 11), tex)]
model("fryer_basket_up", basket(5, "x"))
model("fryer_basket_down", basket(0.2, "x"))
model("fryer_fries_raw_up", fries_els(5, "raw")); model("fryer_fries_raw_down", fries_els(0.2, "raw")); model("fryer_fries_gold_down", fries_els(0.2, "gold"))
model("fryer_item", body + [box((2, 6.6, 3), (14, 6.61, 13), "oil", ("up",))] + basket(5, "x") + fries_els(5, "raw"))
write(os.path.join(A, "models/item/freidora.json"), {"parent": "cocteleria:block/fryer_item"})

rot = {"north": 0, "east": 90, "south": 180, "west": 270}
parts = []
def part(f, when, mdl):
    w = {"facing": f}; w.update(when)
    parts.append({"when": {"AND": [{k: v} for k, v in w.items()]}, "apply": {"model": f"cocteleria:block/{mdl}", "y": rot[f]}})
CNT = "1|2|3|4"
for f in rot:
    part(f, {}, "fryer_body")
    for i in range(1, 5):
        part(f, {"oil": str(i), "fry": "0|2"}, f"fryer_oil_{i}")
        part(f, {"oil": str(i), "fry": "1"}, f"fryer_oilb_{i}")
    part(f, {"fry": "0"}, "fryer_basket_up"); part(f, {"fry": "1|2"}, "fryer_basket_down")
    part(f, {"fry": "0", "count": CNT}, "fryer_fries_raw_up")
    part(f, {"fry": "1", "count": CNT}, "fryer_fries_raw_down")
    part(f, {"fry": "2", "count": CNT}, "fryer_fries_gold_down")
write(os.path.join(A, "blockstates/freidora.json"), {"multipart": parts})
ES = {"cocteleria.msg.fryer_added": "Papas en el canasto (%s/4). Clic con la mano vacía para freírlas.",
      "cocteleria.msg.fryer_start": "Friendo... espera a que termine de burbujear.",
      "cocteleria.msg.fryer_wait": "Todavía se están friendo.",
      "cocteleria.msg.fryer_ready": "¡Papas fritas listas! Clic con la mano vacía para sacarlas.",
      "cocteleria.msg.fryer_collect": "Sacaste las papas fritas.",
      "cocteleria.msg.fryer_empty": "Pon papas cortadas en el canasto primero.",
      "cocteleria.msg.fryer_full_basket": "El canasto está lleno (4)."}
for n in ("es_cl", "es_es", "en_us"):
    p = os.path.join(A, "lang", n + ".json"); dd = json.load(open(p, encoding="utf-8")); dd.update(ES)
    json.dump(dd, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
