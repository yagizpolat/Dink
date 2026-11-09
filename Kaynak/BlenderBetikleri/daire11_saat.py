# Hafiza M7: Daire 11 mutfak duvar saati, 07:40 (oyunda saat ilk kez sabahi gosterir).
# Calistir: python daire11_saat.py  (iyi son icin: python daire11_saat.py gece -> 23:43)
import math, os
from PIL import Image, ImageDraw
ROOT = r"C:\Kisisel Dosyalarim\ozel\Oyun Gelistirme\Denemelik projelerim\Dink"
import sys
SAAT, DAK = (23, 43) if "gece" in sys.argv else (7, 40)
OUT = os.path.join(ROOT, "Assets", "_Project", "Textures", "HafizaMarket", "HM_D11_SaatGece_Renk.png" if "gece" in sys.argv else "HM_D11_Saat_Renk.png")
S = 512; C = S / 2
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.ellipse((8, 8, S - 8, S - 8), fill=(40, 40, 42, 255))                 # kasa
d.ellipse((30, 30, S - 30, S - 30), fill=(238, 234, 222, 255))          # kadran
for i in range(60):
    a = math.radians(i * 6); r0 = 200 if i % 5 else 180; w = 3 if i % 5 else 9
    d.line((C + r0 * math.sin(a), C - r0 * math.cos(a), C + 214 * math.sin(a), C - 214 * math.cos(a)), fill=(30, 30, 30, 255), width=w)
def el(aci, boy, kal):
    a = math.radians(aci)
    d.line((C - 26 * math.sin(a), C + 26 * math.cos(a), C + boy * math.sin(a), C - boy * math.cos(a)), fill=(20, 20, 20, 255), width=kal)
el(((SAAT % 12) + DAK / 60) * 30, 120, 16)                              # akrep
el(DAK * 6, 185, 10)                                                    # yelkovan
d.ellipse((C - 14, C - 14, C + 14, C + 14), fill=(20, 20, 20, 255))
im.save(OUT); print("tamam", OUT)
