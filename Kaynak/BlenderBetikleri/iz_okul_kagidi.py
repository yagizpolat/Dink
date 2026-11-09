# Hafiza kardes izi 2: sinifta Zeynep'in okul kagidi; veli olarak abisi imzalamis (dunya yazisi Ingilizce).
# Calistir: python iz_okul_kagidi.py
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
random.seed(511)
ROOT = r"C:\Kisisel Dosyalarim\ozel\Oyun Gelistirme\Denemelik projelerim\Dink"
OUT = os.path.join(ROOT, "Assets", "_Project", "Textures", "HafizaMarket", "HM_Iz_OkulKagidi.png")
W, H = 720, 1000
im = Image.new("RGB", (W, H), (240, 238, 228))
d = ImageDraw.Draw(im)
for _ in range(5000):
    x, y = random.randrange(W), random.randrange(H)
    c = random.randint(-9, 4); p = im.getpixel((x, y))
    d.point((x, y), fill=tuple(max(0, min(255, v + c)) for v in p))
F = r"C:\Windows\Fonts" + "\\"
bas = ImageFont.truetype(F + "arialbd.ttf", 40)
duz = ImageFont.truetype(F + "arial.ttf", 28)
el = ImageFont.truetype(F + "segoepr.ttf", 34)
cocuk = ImageFont.truetype(F + "segoepr.ttf", 30)
d.text((60, 60), "FIELD TRIP PERMISSION", font=bas, fill=(30, 30, 30))
d.text((60, 120), "Grade 8-B   -   Science Museum, 17 November", font=duz, fill=(50, 50, 50))
d.line((60, 170, W - 60, 170), fill=(80, 80, 80), width=3)
d.text((60, 210), "Student:", font=duz, fill=(40, 40, 40))
d.text((210, 198), "Zeynep Kaya", font=cocuk, fill=(150, 40, 90))
d.text((60, 280), "I give permission for my child to attend.", font=duz, fill=(40, 40, 40))
d.text((60, 380), "Parent / Guardian:", font=duz, fill=(40, 40, 40))
d.text((330, 366), "Hakan Kaya", font=el, fill=(30, 34, 80))
d.text((60, 440), "Relationship:", font=duz, fill=(40, 40, 40))
d.text((260, 428), "brother", font=el, fill=(30, 34, 80))
d.text((60, 500), "Signature:", font=duz, fill=(40, 40, 40))
imza = ImageFont.truetype(F + "segoesc.ttf", 40)
d.text((240, 488), "H. Kaya", font=imza, fill=(30, 34, 80))
d.line((60, 560, W - 60, 560), fill=(170, 170, 165), width=2)
# cocuk el yazisiyla kosede kucuk not
d.text((380, 800), "thank you abi :)", font=cocuk, fill=(150, 40, 90))
im = im.filter(ImageFilter.GaussianBlur(0.5))
im.save(OUT); print("tamam", OUT)
