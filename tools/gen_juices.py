"""Iconos, modelos y textos de los jugos (mismos vasos que los cocteles)."""
import json, os, sys
sys.argv = ["x", "/tmp/_gt_out"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_textures as G

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources", "assets", "cocteleria")
ROWS_ST = [(2, 5, 10), (3, 4, 11), (4, 4, 11), (5, 4, 11), (6, 5, 10), (7, 5, 10), (8, 6, 9), (9, 6, 9)]

def tall(liq, wheel=None, pal=None, extra=None, straw=True):
    img = G.high_glass(liq, 4)
    G.ice(img, 5, 6); G.ice(img, 8, 5); G.ice(img, 6, 9)
    if wheel: G.blit(img, wheel, pal, 10, 1)
    if extra: extra(img)
    if straw: G.straw(img, [(9, 8), (9, 7), (10, 6), (10, 5), (10, 4), (10, 3), (11, 2), (11, 1)])
    return img

def stemmed(liq, extra=None, straw=True):
    img = G.new()
    G.glass(img, ROWS_ST, 3, liq)
    G.stem(img, 10, 11); G.base(img, [(12, 6, 9), (13, 4, 11)])
    if extra: extra(img)
    if straw: G.straw(img, [(7, 5), (7, 4), (7, 3), (6, 2), (6, 1), (6, 0)])
    return img

def c(r, g, b, a=245): return (r, g, b, a)

ICONS = {
    "jugo_naranja": lambda: tall([c(255, 176, 60), c(246, 146, 30), c(226, 116, 18)], G.WHEEL, G.ORANGE_PAL),
    "limonada": lambda: tall([c(252, 246, 180), c(246, 236, 140), c(236, 222, 110)], G.WHEEL, G.LEMON_PAL,
                             lambda i: G.blit(i, G.MINT, G.MINT_PAL, 4, 1)),
    "jugo_frambuesa": lambda: tall([c(238, 70, 120), c(214, 40, 92), c(180, 24, 70)], G.CHERRY, G.CHERRY_PAL),
    "jugo_melon": lambda: stemmed([c(214, 240, 160), c(190, 228, 130), c(160, 208, 100)], lambda i: G.blit(i, G.WHEEL, G.LIME_PAL, 9, 0)),
    "jugo_pina": lambda: stemmed([c(252, 236, 140), c(248, 222, 100), c(240, 204, 70)], lambda i: G.blit(i, G.PINE, G.PINE_PAL, 8, 0)),
    "jugo_arandano": lambda: stemmed([c(200, 40, 80), c(170, 26, 62), c(132, 16, 48)], lambda i: G.blit(i, G.CHERRY, G.CHERRY_PAL, 4, 0)),
    "agua_coco": lambda: stemmed([c(248, 250, 244), c(236, 244, 232), c(222, 236, 218)], lambda i: G.blit(i, G.MINT, G.MINT_PAL, 4, 1)),
}
NAMES = {
    "jugo_naranja": ("Jugo de naranja", "Orange Juice", "Recién exprimido. Algo de velocidad y regeneración.", "Freshly squeezed. A little speed and regeneration."),
    "limonada": ("Limonada", "Lemonade", "Fría y ácida. Velocidad y salto.", "Cold and tart. Speed and jump."),
    "jugo_frambuesa": ("Jugo de frambuesa", "Raspberry Juice", "Dulce y espeso. Absorción.", "Sweet and thick. Absorption."),
    "jugo_melon": ("Jugo de melón", "Melon Juice", "Suave y refrescante. Regeneración.", "Smooth and refreshing. Regeneration."),
    "jugo_pina": ("Jugo de piña", "Pineapple Juice", "Tropical. Mejora el minado.", "Tropical. Faster mining."),
    "jugo_arandano": ("Jugo de arándano", "Cranberry Juice", "Intenso y agrio. Resistencia.", "Bold and tart. Resistance."),
    "agua_coco": ("Agua de coco", "Coconut Water", "Hidratante. Respiras bajo el agua un rato.", "Hydrating. Breathe underwater for a while."),
}
for jid, fn in ICONS.items():
    fn().save(os.path.join(ROOT, "textures/item", jid + ".png"))
    json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"cocteleria:item/{jid}"}},
              open(os.path.join(ROOT, "models/item", jid + ".json"), "w"), indent=2)
for lang, i in (("es_cl", 0), ("es_es", 0), ("en_us", 1)):
    path = os.path.join(ROOT, "lang", lang + ".json")
    d = json.load(open(path, encoding="utf-8"))
    for jid, v in NAMES.items():
        d[f"item.cocteleria.{jid}"] = v[i]
        d[f"item.cocteleria.{jid}.desc"] = v[i + 2]
    json.dump(d, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("jugos listos", len(ICONS))
