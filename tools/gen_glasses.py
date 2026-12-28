"""Iconos, modelos, recetas y textos de los vasos y copas (cada coctel va en el suyo)."""
import json, os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
A = os.path.join(ROOT, "assets", "cocteleria"); D = os.path.join(ROOT, "data", "cocteleria")
os.makedirs(os.path.join(D, "recipes"), exist_ok=True)

GL = (200, 226, 240, 235); EDGE = (120, 160, 190, 255); HI = (255, 255, 255, 255)

def icon(name, draw):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    draw(d)
    im.save(os.path.join(A, "textures/item", f"{name}.png"))
    with open(os.path.join(A, "models/item", f"{name}.json"), "w") as f:
        json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"cocteleria:item/{name}"}}, f)

def outline_poly(d, pts):
    d.polygon(pts, fill=GL, outline=EDGE)

def corto(d):
    outline_poly(d, [(4, 7), (11, 7), (10, 13), (5, 13)]); d.rectangle([5, 13, 10, 13], fill=EDGE); d.point([(5, 8), (5, 9)], fill=HI)
def coctel(d):
    outline_poly(d, [(2, 3), (13, 3), (8, 9)]); d.line([(8, 9), (8, 13)], fill=EDGE); d.line([(5, 14), (10, 14)], fill=EDGE); d.point([(4, 4)], fill=HI)
def huracan(d):
    outline_poly(d, [(5, 2), (10, 2), (12, 5), (11, 8), (9, 9), (6, 9), (4, 8), (3, 5)]); d.line([(7, 9), (7, 13)], fill=EDGE); d.line([(8, 9), (8, 13)], fill=EDGE); d.line([(5, 14), (10, 14)], fill=EDGE); d.point([(5, 4), (5, 5)], fill=HI)
def vino(d):
    outline_poly(d, [(4, 2), (11, 2), (11, 5), (9, 8), (6, 8), (4, 5)]); d.line([(7, 8), (7, 13)], fill=EDGE); d.line([(8, 8), (8, 13)], fill=EDGE); d.line([(5, 14), (10, 14)], fill=EDGE); d.point([(5, 3), (5, 4)], fill=HI)
def tiki(d):
    d.rectangle([4, 3, 11, 13], fill=(150, 100, 56, 255), outline=(90, 56, 30, 255))
    d.rectangle([5, 6, 10, 7], fill=(60, 36, 20, 255)); d.point([(6, 10), (9, 10)], fill=(60, 36, 20, 255)); d.line([(6, 11), (9, 11)], fill=(60, 36, 20, 255))
    d.rectangle([11, 5, 13, 6], fill=(110, 72, 40, 255)); d.rectangle([12, 6, 13, 10], fill=(110, 72, 40, 255))

for n, f in (("vaso_corto", corto), ("copa_coctel", coctel), ("copa_huracan", huracan), ("copa_vino", vino), ("vaso_tiki", tiki)):
    icon(n, f)

def recipe(name, obj):
    with open(os.path.join(D, "recipes", name + ".json"), "w") as f: json.dump(obj, f, indent=1)
G = {"item": "minecraft:glass"}
recipe("vaso_corto", {"type": "minecraft:crafting_shaped", "pattern": ["G G", "GGG"], "key": {"G": G}, "result": {"item": "cocteleria:vaso_corto", "count": 2}})
recipe("copa_coctel", {"type": "minecraft:crafting_shaped", "pattern": ["GGG", " G ", " G "], "key": {"G": G}, "result": {"item": "cocteleria:copa_coctel", "count": 2}})
recipe("copa_huracan", {"type": "minecraft:crafting_shaped", "pattern": ["G G", "GGG", " G "], "key": {"G": G}, "result": {"item": "cocteleria:copa_huracan", "count": 2}})
recipe("copa_vino", {"type": "minecraft:crafting_shaped", "pattern": ["G G", " G ", " G "], "key": {"G": G}, "result": {"item": "cocteleria:copa_vino", "count": 2}})
recipe("vaso_tiki", {"type": "minecraft:crafting_shaped", "pattern": ["P P", "PPP", "PPP"], "key": {"P": {"item": "minecraft:jungle_planks"}}, "result": {"item": "cocteleria:vaso_tiki"}})

ES = {
 "item.cocteleria.empty_glass": "Vaso alto", "item.cocteleria.vaso_corto": "Vaso corto", "item.cocteleria.copa_coctel": "Copa de cóctel",
 "item.cocteleria.copa_huracan": "Copa huracán", "item.cocteleria.copa_vino": "Copa de vino", "item.cocteleria.vaso_tiki": "Vaso tiki",
 "cocteleria.msg.shaken": "¡Batido listo! %s. Ahora sírvelo en: %s. Ponla en la otra mano y haz clic derecho con la coctelera.",
 "cocteleria.msg.need_glass": "Para servir %s ponte esta copa en la otra mano: %s",
 "cocteleria.msg.wrong_glass": "%s no se sirve en esa copa. Va en: %s (tienes: %s)",
 "cocteleria.msg.poured": "Serviste %s en: %s",
 "cocteleria.msg.serve_first": "Primero sirve el cóctel de la coctelera en su copa",
 "cocteleria.tooltip.shaker_ready": "Lista para servir: %s",
 "cocteleria.tooltip.shaker_glass": "Se sirve en: %s (ponla en la otra mano y clic derecho)",
 "cocteleria.msg.noglass": "Necesitas la copa correcta en la otra mano",
}
for n in ("es_cl", "es_es", "en_us"):
    p = os.path.join(A, "lang", n + ".json")
    d = json.load(open(p, encoding="utf-8")); d.update(ES)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
