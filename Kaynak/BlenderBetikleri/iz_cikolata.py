# Hafiza kardes izi 0: kasada kraft kagida sarilmis, kardese ayrilmis kucuk cikolata. Ust yuzde el yazisi "for Z".
# Calistir: python iz_cikolata.py
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
random.seed(42)
ROOT = r"C:\Kisisel Dosyalarim\ozel\Oyun Gelistirme\Denemelik projelerim\Dink"
OUT = os.path.join(ROOT, "Assets", "_Project", "Textures", "HafizaMarket", "HM_Iz_Cikolata.png")
W, H = 512, 256
im = Image.new("RGB", (W, H), (176, 140, 98))
d = ImageDraw.Draw(im)
for _ in range(9000):                                   # kraft lifleri
    x, y = random.randrange(W), random.randrange(H)
    c = random.randint(-16, 10); p = im.getpixel((x, y))
    d.point((x, y), fill=tuple(max(0, min(255, v + c)) for v in p))
for _ in range(14):                                     # kirisik kat izleri
    x = random.randrange(W); d.line((x, 0, x + random.randint(-30, 30), H), fill=(158, 124, 86), width=1)
d.rectangle((0, 112, W, 144), fill=(160, 44, 52))       # kirmizi serit
el = ImageFont.truetype(r"C:\Windows\Fonts\segoepr.ttf", 58)
d.text((150, 30), "for Z", font=el, fill=(40, 34, 70))
im = im.filter(ImageFilter.GaussianBlur(0.5))
im.save(OUT); print("tamam", OUT)
