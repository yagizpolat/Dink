# Daire 11 kahvalti masasi: baski ve yiyecek atlaslari (Blender disinda, PIL + numpy ile calisir).
#   python d11_masa_dokular.py
# Cikti: Kaynak/Blender/Dokular/Daire11/{seramik,mat,parlak}_renk.png + mat_normal.png
# Hucre yerlesimi hafiza_d11_masa.py icindeki HUCRE sozlugu ile ayni olmali (UV 0..1, v yukari).
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "Blender", "Dokular", "Daire11")
MARKET = os.path.join(KOK, "Blender", "Dokular", "Market")
os.makedirs(CIKTI, exist_ok=True)
B = 1024
rng = np.random.default_rng(1142)


def gurultu(w, h, oktav=5, taban=4, sure=0.55):
    """0..1 arasi yumusak gurultu (ust uste buyutulmus rastgele izgaralar)."""
    t = np.zeros((h, w), np.float32); g = 1.0; top = 0.0
    for i in range(oktav):
        n = taban * 2 ** i
        kucuk = Image.fromarray((rng.random((max(2, n * h // w), n)) * 255).astype(np.uint8))
        t += g * np.asarray(kucuk.resize((w, h), Image.BICUBIC), np.float32) / 255.0
        top += g; g *= sure
    t /= top
    return (t - t.min()) / (t.max() - t.min() + 1e-6)


def renk_karis(a, b, t):
    a = np.array(a, np.float32); b = np.array(b, np.float32)
    return a[None, None, :] * (1 - t[..., None]) + b[None, None, :] * t[..., None]


def yapistir(atlas, dizi, x, y_ust):
    """dizi (h,w,3) -> atlas piksel (x, y_ust) (resim koordinati, y asagi)."""
    h, w = dizi.shape[:2]
    atlas[y_ust:y_ust + h, x:x + w] = np.clip(dizi, 0, 255)


def normalden(yuk, guc):
    """yukseklik (0..1) -> OpenGL tangent normal RGB."""
    dx = (np.roll(yuk, -1, 1) - np.roll(yuk, 1, 1)) * guc
    dy = (np.roll(yuk, 1, 0) - np.roll(yuk, -1, 0)) * guc  # resimde y asagi; GL icin ters
    nz = np.ones_like(yuk)
    u = np.sqrt(dx * dx + dy * dy + nz * nz)
    return np.stack([(-dx / u) * 0.5 + 0.5, (-dy / u) * 0.5 + 0.5, (nz / u) * 0.5 + 0.5], -1) * 255.0


# ---------------------------------------------------------------- SERAMIK
# v 0.5..1.0 tabak (v = yaricap orani), v 0.25..0.5 cay tabagi, v 0..0.25 duz sir
ser = np.zeros((B, B, 3), np.float32)
sir = np.array([236, 232, 222], np.float32)
leke = gurultu(B, B, 4, 3)[..., None]
ser[:] = sir * (0.975 + 0.04 * leke)


def serit(v0, v1, renk, hucre_v0, hucre_v1, yumusak=1.2):
    """hucre icindeki yaricap oranina (0..1) gore yatay bant."""
    for y in range(B):
        v = 1.0 - (y + 0.5) / B
        if not (hucre_v0 <= v < hucre_v1):
            continue
        r = (v - hucre_v0) / (hucre_v1 - hucre_v0)
        px = (hucre_v1 - hucre_v0) * B
        a = np.clip(min(r - v0, v1 - r) * px / yumusak + 0.5, 0, 1)
        if a > 0:
            ser[y] = ser[y] * (1 - a) + np.array(renk, np.float32) * a


# kahvalti tabagi: kenarda iki ince kobalt cizgi
serit(0.905, 0.925, (38, 62, 128), 0.5, 1.0)
serit(0.86, 0.868, (38, 62, 128), 0.5, 1.0)
# cay tabagi: kirmizi bant, iki yaninda altin cizgi
serit(0.70, 0.90, (168, 26, 30), 0.25, 0.5)
serit(0.665, 0.69, (176, 138, 62), 0.25, 0.5)
serit(0.91, 0.935, (176, 138, 62), 0.25, 0.5)
Image.fromarray(np.clip(ser, 0, 255).astype(np.uint8)).save(os.path.join(CIKTI, "seramik_renk.png"))

# ---------------------------------------------------------------- MAT ATLAS
mat = np.zeros((B, B, 3), np.float32); mat[:] = (200, 190, 170)
yuk = np.full((B, B), 0.5, np.float32)

# -- ekmek kabugu (sol ust 512x512): firin rengi, un tozu, catlak
n1 = gurultu(512, 512, 5, 3); n2 = gurultu(512, 512, 6, 8); n3 = gurultu(512, 512, 4, 24)
kabuk = renk_karis((176, 112, 48), (122, 66, 26), np.clip(n1 * 1.3 - 0.15, 0, 1))
kabuk = kabuk * (0.86 + 0.28 * n2[..., None])
un = np.clip((n3 * 0.6 + n2 * 0.6 - 0.72) * 5.0, 0, 1) * 0.55
kabuk = kabuk * (1 - un[..., None]) + np.array((232, 218, 192), np.float32) * un[..., None]
yapistir(mat, kabuk, 0, 0)
yuk[0:512, 0:512] = 0.5 + 0.35 * (n2 - 0.5) + 0.25 * (n3 - 0.5)

# -- ekmek ici (sag ust 512x512): krem, gozenekler
ic = np.zeros((512, 512, 3), np.float32)
m1 = gurultu(512, 512, 4, 4)
ic[:] = renk_karis((238, 224, 190), (222, 204, 164), m1)
goz = Image.new("L", (512, 512), 0); d = ImageDraw.Draw(goz)
for _ in range(2600):
    x, y = rng.integers(0, 512, 2); r = float(rng.choice([1, 1, 1.5, 2, 2, 3, 4, 6], p=[.22, .2, .16, .14, .1, .1, .06, .02]))
    e = 0.6 + rng.random() * 0.8
    d.ellipse((x - r * e, y - r / e, x + r * e, y + r / e), fill=int(120 + rng.random() * 135))
goz = np.asarray(goz.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255.0
ic = ic * (1 - 0.42 * goz[..., None]) + np.array((150, 118, 70), np.float32) * (0.2 * goz[..., None])
yapistir(mat, ic, 512, 0)
yuk[0:512, 512:1024] = 0.62 - 0.5 * goz + 0.08 * (gurultu(512, 512, 3, 40) - 0.5)

# -- kayin kesme tahtasi (sol orta 512x256): eldeki masa taramasindan, acik tona cekilmis
kaynak = Image.open(os.path.join(MARKET, "wood_table_001_diff_2k.jpg")).convert("RGB").crop((300, 0, 300 + 512, 1024)).resize((256, 512), Image.LANCZOS).rotate(90, expand=True)
k = np.asarray(kaynak, np.float32) / 255.0
gri = k.mean(-1, keepdims=True)
gri = (gri - gri.min()) / (gri.max() - gri.min() + 1e-6)
kayin = renk_karis((168, 126, 80), (224, 190, 142), gri[..., 0])
yapistir(mat, kayin, 0, 512)
yuk[512:768, 0:512] = 0.4 + 0.2 * gri[..., 0]

# -- beyaz peynir (256x256 @ 512,512)
p1 = gurultu(256, 256, 4, 5); p2 = gurultu(256, 256, 3, 48)
peynir = renk_karis((244, 240, 226), (232, 226, 206), p1)
delik = np.clip((p2 - 0.78) * 9, 0, 1)
peynir = peynir * (1 - 0.18 * delik[..., None])
yapistir(mat, peynir, 512, 512)
yuk[512:768, 512:768] = 0.55 - 0.4 * delik + 0.1 * (p1 - 0.5)

# -- yumurta kabugu (256x256 @ 768,512): sicak kirli beyaz, cok ince benek
y1 = gurultu(256, 256, 4, 4); y2 = gurultu(256, 256, 2, 90)
yum = renk_karis((226, 196, 164), (212, 176, 140), y1)
ben = np.clip((y2 - 0.8) * 8, 0, 1)
yum = yum * (1 - 0.16 * ben[..., None])
yapistir(mat, yum, 768, 512)
yuk[512:768, 768:1024] = 0.5 + 0.06 * (y2 - 0.5)

# -- recel etiketi (512x256 @ 0,768)
def font(boy, kalin=True):
    for ad in (("georgiab.ttf" if kalin else "georgia.ttf"), "timesbd.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(ad, boy)
        except OSError:
            continue
    return ImageFont.load_default()

et = Image.new("RGB", (512, 256), (238, 228, 204)); d = ImageDraw.Draw(et)
d.rectangle((10, 10, 501, 245), outline=(150, 84, 30), width=3)
d.rectangle((17, 17, 494, 238), outline=(150, 84, 30), width=1)
d.text((256, 62), "APRICOT", font=font(64), fill=(150, 62, 22), anchor="mm")
d.text((256, 124), "JAM", font=font(58), fill=(150, 62, 22), anchor="mm")
d.line((150, 160, 362, 160), fill=(150, 84, 30), width=2)
d.text((256, 184), "HOMEMADE STYLE", font=font(22, False), fill=(96, 70, 44), anchor="mm")
d.text((256, 214), "NET WT 380 g", font=font(18, False), fill=(96, 70, 44), anchor="mm")
lif = gurultu(512, 256, 3, 60)[..., None]
et = np.asarray(et, np.float32) * (0.95 + 0.07 * lif)
yapistir(mat, et, 0, 768)
yuk[768:1024, 0:512] = 0.5 + 0.04 * (lif[..., 0] - 0.5)

# -- kesme seker (256x256 @ 512,768)
s1 = gurultu(256, 256, 2, 100); s2 = gurultu(256, 256, 3, 6)
seker = np.zeros((256, 256, 3), np.float32); seker[:] = (240, 238, 232)
seker = seker * (0.93 + 0.07 * s1[..., None]) * (0.97 + 0.03 * s2[..., None])
yapistir(mat, seker, 512, 768)
yuk[768:1024, 512:768] = 0.5 + 0.5 * (s1 - 0.5)

# -- emaye kapak (256x256 @ 768,768): mat krem boya
kap = np.zeros((256, 256, 3), np.float32); kap[:] = (196, 60, 40)
kap *= (0.95 + 0.07 * gurultu(256, 256, 3, 6)[..., None])
yapistir(mat, kap, 768, 768)

Image.fromarray(np.clip(mat, 0, 255).astype(np.uint8)).save(os.path.join(CIKTI, "mat_renk.png"))
Image.fromarray(np.clip(normalden(yuk, 5.0), 0, 255).astype(np.uint8)).save(os.path.join(CIKTI, "mat_normal.png"))

# ---------------------------------------------------------------- PARLAK ATLAS (2x2 hucre)
par = np.zeros((B, B, 3), np.float32)
# zeytin (sol ust)
z = gurultu(512, 512, 4, 6)
yapistir(par, renk_karis((30, 20, 22), (58, 38, 34), z), 0, 0)
# kayisi receli (sag ust): turuncu, koyu meyve parcalari
r1 = gurultu(512, 512, 4, 5); r2 = gurultu(512, 512, 3, 14)
rec = renk_karis((214, 122, 22), (160, 72, 10), np.clip(r1 * 0.7 + (r2 > 0.62) * 0.5, 0, 1))
yapistir(par, rec, 512, 0)
# demli cay (sol alt)
c = gurultu(512, 512, 3, 3)
yapistir(par, renk_karis((112, 22, 6), (150, 44, 8), c), 0, 512)
# bos (sag alt): sir beyazi
par[512:, 512:] = (236, 232, 222)
Image.fromarray(np.clip(par, 0, 255).astype(np.uint8)).save(os.path.join(CIKTI, "parlak_renk.png"))
print("dokular tamam:", CIKTI)
