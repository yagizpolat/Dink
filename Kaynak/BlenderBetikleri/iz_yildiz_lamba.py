# Hafiza kardes izi 1: prize takili cocuk gece lambasi (yildiz). Saydam arka plan, yumusak koseli.
# Calistir: python iz_yildiz_lamba.py
import math, os
from PIL import Image, ImageDraw, ImageFilter
ROOT = r"C:\Kisisel Dosyalarim\ozel\Oyun Gelistirme\Denemelik projelerim\Dink"
OUT = os.path.join(ROOT, "Assets", "_Project", "Textures", "HafizaMarket", "HM_Iz_YildizLamba.png")
S = 512; C = S / 2
def yildiz(r1, r2, aci0=-90):
    return [(C + (r1 if i % 2 == 0 else r2) * math.cos(math.radians(aci0 + i * 36)),
             C + (r1 if i % 2 == 0 else r2) * math.sin(math.radians(aci0 + i * 36))) for i in range(10)]
maske = Image.new("L", (S, S), 0)
ImageDraw.Draw(maske).polygon(yildiz(230, 105), fill=255)
maske = maske.filter(ImageFilter.GaussianBlur(10)).point(lambda v: 255 if v > 110 else 0)   # yuvarlak uclar
renk = Image.new("RGB", (S, S), (255, 205, 110))
d = ImageDraw.Draw(renk)
for r in range(200, 0, -4):                                   # ortasi daha acik: icten yanan plastik
    t = r / 200
    d.ellipse((C - r, C - r, C + r, C + r), fill=(255, int(205 + 40 * (1 - t)), int(110 + 110 * (1 - t))))
im = Image.merge("RGBA", (*renk.split(), maske))
im.save(OUT); print("tamam", OUT)
