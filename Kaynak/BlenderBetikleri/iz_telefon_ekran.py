# Hafiza kardes izi 4: sokakta dusmus telefonun kilit ekrani (dunya yazisi Ingilizce).
# Calistir: python iz_telefon_ekran.py
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = r"C:\Kisisel Dosyalarim\ozel\Oyun Gelistirme\Denemelik projelerim\Dink"
OUT = os.path.join(ROOT, "Assets", "_Project", "Textures", "HafizaMarket", "HM_Iz_TelefonEkran.png")
W, H = 300, 640
im = Image.new("RGB", (W, H), (10, 12, 20))
d = ImageDraw.Draw(im)
for y in range(H):                                   # gece duvar kagidi: lacivertten mora
    t = y / H
    d.line((0, y, W, y), fill=(int(14 + 20 * t), int(16 + 6 * t), int(34 + 18 * t)))
F = r"C:\Windows\Fonts" + "\\"
saat = ImageFont.truetype(F + "segoeuil.ttf", 96)
kucuk = ImageFont.truetype(F + "segoeui.ttf", 22)
kalin = ImageFont.truetype(F + "segoeuib.ttf", 22)
def orta(y, metin, f, renk):
    bb = d.textbbox((0, 0), metin, font=f); d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), metin, font=f, fill=renk)
orta(70, "Tuesday, 14 November", kucuk, (205, 210, 225))
orta(96, "23:42", saat, (235, 238, 245))
# bildirim karti
d.rounded_rectangle((18, 300, W - 18, 392), radius=18, fill=(46, 48, 62))
d.ellipse((32, 318, 72, 358), fill=(120, 170, 120))
d.text((44, 322), "Z", font=kalin, fill=(20, 30, 20))
d.text((86, 314), "Zeynep", font=kalin, fill=(240, 240, 245))
d.text((86, 344), "3 missed calls", font=kucuk, fill=(210, 212, 222))
d.text((W - 76, 316), "23:41", font=kucuk, fill=(150, 152, 165))
im = im.filter(ImageFilter.GaussianBlur(0.4))
im.save(OUT); print("tamam", OUT)
