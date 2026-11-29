#!/usr/bin/env python3
"""Recadrages des photos du site -> img/ph-*.jpg (0 token). Source : img/hero.jpg, img/separateur.jpg (Pexels License).
Étalonnage léger et chaud, sans agrandir. Usage: python3 tools/photos.py"""
from PIL import Image, ImageEnhance
import pathlib
R = pathlib.Path(__file__).resolve().parent.parent / "img"
H, S = Image.open(R/"hero.jpg").convert("RGB"), Image.open(R/"separateur.jpg").convert("RGB")
# nom : (source, boîte (g,h,d,b) en fractions, largeur de sortie)
CROPS = {
 "ph-cercle-large": (S, (0, .20, 1, .96), 1500),   # bande large : le cercle au crépuscule
 "ph-cercle-detail": (S, (.17, .25, .95, .98), 1000), # les personnes assises
 "ph-ciel-arbres": (S, (0, 0, 1, .46), 1500),      # ciel et arbres
 "ph-feu": (H, (.12, .60, .80, .98), 1000),        # le feu et les silhouettes sur la plage
 "ph-etoiles": (H, (0, .04, 1, .34), 1500),        # ciel étoilé
 "ph-silhouettes": (H, (.10, .68, .72, .92), 1200), # silhouettes assises autour du feu
}
def chaud(im):
    im = ImageEnhance.Color(im).enhance(.94); r, g, b = im.split()
    return Image.merge("RGB", (r.point(lambda v: min(255, int(v*1.02))), g, b.point(lambda v: int(v*.97))))
for n, (src, (a, b, c, d), w) in CROPS.items():
    W, Hh = src.size; im = src.crop((int(a*W), int(b*Hh), int(c*W), int(d*Hh)))
    if im.width > w: im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    chaud(im).save(R/f"{n}.jpg", quality=72, optimize=True, progressive=True)
    print(n, im.size)

# ---- photos du cercle : déposer le fichier dans img/source/ et le déclarer dans data/photos.json ----
import json
M = R.parent/"data/photos.json"
if M.exists():
    for e in json.loads(M.read_text(encoding="utf-8")).get("photos", []):
        f = R.parent/e["source_file"]
        if not f.exists(): print("absent :", e["source_file"]); continue
        from PIL import ImageOps
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB"); W, Hh = im.size
        a, b, c, d = e.get("crop", [0, 0, 1, 1]); im = im.crop((int(a*W), int(b*Hh), int(c*W), int(d*Hh)))
        w = e.get("largeur", 1400)
        if im.width > w: im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
        im.save(R/f"ph-{e['id']}.jpg", quality=74, optimize=True, progressive=True); print("photo", e["id"], im.size)
