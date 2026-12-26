# Daire 11 kahvalti masasi seti: masa, iki sandalye, iki kisilik kahvalti.
# hafiza_daire11.py'den SONRA calistir (once d11_masa_dokular.py ile atlaslari uret).
# Eksen: Blender (x, y, z) = Unity (x, z, y). Tum parcalar Market_Depo koleksiyonunda "D11Masa_" on ekiyle durur,
# hafiza_market_aktar.py bunlari ana govdeye katar. Tekrar calistirilabilir: kendi parcalarini silip yeniden kurar.
import bpy, bmesh, math, os, random
from mathutils import Matrix, Vector

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if "__file__" in dir() else r"C:\Kisisel Dosyalarim\ozel\Oyun Gelistirme\Denemelik projelerim\Dink\Kaynak"
DOKU = os.path.join(KOK, "Blender", "Dokular")
col = bpy.data.collections["Market_Depo"]
ZL = 2.84                                    # mutfak zemini
MASA_M = Vector((20.10, 29.425, ZL))         # masa merkezi (zeminde)
MASA_EN, MASA_BOY, MASA_YUK = 1.40, 0.85, 0.75
ZT = ZL + MASA_YUK                           # masa ustu
AHSAP_BOY = 1.0                              # wood_table_001 taramasinin bir karosu ~1 m
random.seed(1142)

for o in [o for o in bpy.data.objects if o.name.startswith(("D11Masa_", "Daire11_Masa", "Daire11_Sandalye"))]:
    bpy.data.objects.remove(o, do_unlink=True)

# ------------------------------------------------------------------ malzemeler
def _resim(yol, renkli):
    img = bpy.data.images.load(yol, check_existing=True)
    img.colorspace_settings.name = "sRGB" if renkli else "Non-Color"
    return img


def malzeme(ad, renk, puruz, normal=None, puruz_doku=None, doygunluk=1.0, parlaklik=1.0, normal_guc=1.0):
    m = bpy.data.materials.get(ad) or bpy.data.materials.new(ad)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = _resim(renk, True)
    if doygunluk != 1.0 or parlaklik != 1.0:
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value = doygunluk; hs.inputs["Value"].default_value = parlaklik
        nt.links.new(t.outputs[0], hs.inputs["Color"]); nt.links.new(hs.outputs[0], b.inputs["Base Color"])
    else:
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
    if puruz_doku:
        r = nt.nodes.new("ShaderNodeTexImage"); r.image = _resim(puruz_doku, False)
        nt.links.new(r.outputs[0], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = puruz
    if normal:
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = _resim(normal, False)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_guc
        nt.links.new(n.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


MK = os.path.join(DOKU, "Market"); D11 = os.path.join(DOKU, "Daire11")
M_AHSAP = malzeme("M_D11_Ahsap", os.path.join(MK, "wood_table_001_diff_2k.jpg"), 0.4,
                  normal=os.path.join(MK, "wood_table_001_nor_gl_2k.jpg"), puruz_doku=os.path.join(MK, "wood_table_001_rough_2k.jpg"),
                  doygunluk=0.68, parlaklik=1.12)
M_SERAMIK = malzeme("M_D11_Seramik", os.path.join(D11, "seramik_renk.png"), 0.12)
M_MAT = malzeme("M_D11_Mat", os.path.join(D11, "mat_renk.png"), 0.75, normal=os.path.join(D11, "mat_normal.png"))
M_PARLAK = malzeme("M_D11_Parlak", os.path.join(D11, "parlak_renk.png"), 0.15)
M_KROM = bpy.data.materials["M_Krom"]
M_CAM = bpy.data.materials["M_Cam"]

# atlas hucreleri (u0, v0, u1, v1), kenar tasmasin diye iceriden
def hucre(u0, v0, u1, v1, pay=0.012):
    return (u0 + pay, v0 + pay, u1 - pay, v1 - pay)

H_KABUK, H_IC = hucre(0, .5, .5, 1), hucre(.5, .5, 1, 1)
H_KAYIN, H_PEYNIR, H_YUMURTA = hucre(0, .25, .5, .5), hucre(.5, .25, .75, .5), hucre(.75, .25, 1, .5)
H_ETIKET, H_SEKER, H_KAPAK = hucre(0, 0, .5, .25, 0.004), hucre(.5, 0, .75, .25), hucre(.75, 0, 1, .25)
H_ZEYTIN, H_RECEL, H_CAY = hucre(0, .5, .5, 1, .05), hucre(.5, .5, 1, 1, .05), hucre(0, 0, .5, .5, .05)
S_TABAK, S_CAYTABAK, S_DUZ = (0, .5, 1, 1), (0, .25, 1, .5), (0, .03, 1, .22)

# ------------------------------------------------------------------ yardimcilar
def bitir(ad, bm, malz, konum=None, donme_z=0.0, puruzsuz=True, keskin=40):
    """bmesh -> nesne. malz: tek malzeme ya da liste (yuz material_index'leri onceden verilmis)."""
    me = bpy.data.meshes.new(ad)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for m in (malz if isinstance(malz, (list, tuple)) else [malz]):
        me.materials.append(m)
    if puruzsuz:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(keskin))
    if me.uv_layers:
        me.uv_layers[0].name = "UVMap"
    o = bpy.data.objects.new("D11Masa_" + ad, me); col.objects.link(o)
    if konum is not None:
        o.matrix_world = Matrix.Translation(Vector(konum)) @ Matrix.Rotation(donme_z, 4, "Z")
    return o


def uv_ahsap(bm, damar, boy=AHSAP_BOY, kaydir=(0.0, 0.0)):
    """Kutu izdusumu, yerel metre. Tarama damari V ekseninde: damar ekseni (0/1/2) V'ye gider."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        diger = [i for i in range(3) if i != ax]
        if damar in diger:
            iv = damar; iu = diger[0] if diger[1] == damar else diger[1]
        else:
            iu, iv = diger
        for l in f.loops:
            p = l.vert.co
            l[uv].uv = ((p[iu] + kaydir[0]) / boy, (p[iv] + kaydir[1]) / boy)


def uv_hucre_kutu(bm, h, olcek, yuzler=None):
    """Kutu izdusumu, atlas hucresinin icine sigdirilir (olcek: hucre genisliginin karsiladigi metre)."""
    uv = bm.loops.layers.uv.verify()
    u0, v0, u1, v1 = h
    for f in (yuzler if yuzler is not None else bm.faces):
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        iu, iv = [i for i in range(3) if i != ax]
        for l in f.loops:
            p = l.vert.co
            a = (p[iu] / olcek) % 1.0; b = (p[iv] / olcek) % 1.0
            l[uv].uv = (u0 + a * (u1 - u0), v0 + b * (v1 - v0))


def kutu_bm(mn, mx, pah=0.0, seg=2):
    bm = bmesh.new()
    x0, y0, z0 = mn; x1, y1, z1 = mx
    v = [bm.verts.new(c) for c in ((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))]
    for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        bm.faces.new([v[i] for i in f])
    if pah > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=pah, segments=seg, affect="EDGES", profile=0.5)
    bm.normal_update()
    return bm


def direk_bm(kesitler, pah=0.0015):
    """Kare kesitlerden gecen cubuk. kesitler: [(merkez Vector, yari_x, yari_y)], alttan uste."""
    bm = bmesh.new(); halkalar = []
    for c, hx, hy in kesitler:
        halkalar.append([bm.verts.new((c[0] + sx * hx, c[1] + sy * hy, c[2])) for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))])
    for a, b in zip(halkalar, halkalar[1:]):
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(halkalar[0][::-1]); bm.faces.new(halkalar[-1])
    if pah > 0:
        dikey = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > 1e-4 or len(kesitler) == 2]
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=pah, segments=2, affect="EDGES", profile=0.5)
    bm.normal_update()
    return bm


def cubuk_bm(p0, p1, gen, yuk, pah=0.0015):
    """Ayni yukseklikteki iki nokta arasinda yatay cubuk (gen: yatay kalinlik, yuk: dikey). UV damari boyuna."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    bm = kutu_bm((0, -gen / 2, -yuk / 2), (L, gen / 2, yuk / 2), pah)
    uv_ahsap(bm, 0, kaydir=(p0.x * 0.7, p0.y * 0.9))
    bmesh.ops.transform(bm, matrix=Matrix.Translation(p0) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z"), verts=bm.verts)
    bm.normal_update()
    return bm


def torna_bm(profil, seg=40, h=None, R=None, mod="yaricap"):
    """(r, z) profilini z ekseninde dondurur. UV: u = aci, v = yaricap orani (mod='yaricap') ya da profil boyu."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    R = R or max(r for r, _ in profil)
    uz = [0.0]
    for (r0, z0), (r1, z1) in zip(profil, profil[1:]):
        uz.append(uz[-1] + math.hypot(r1 - r0, z1 - z0))
    sutun = []
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        sutun.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profil])
    u0, v0, u1, v1 = h or (0, 0, 1, 1)
    for i in range(seg):
        for j in range(len(profil) - 1):
            r0, r1 = profil[j][0], profil[j + 1][0]
            if r0 < 1e-6 and r1 < 1e-6:
                continue
            ks = [sutun[i][j], sutun[i + 1][j], sutun[i + 1][j + 1], sutun[i][j + 1]]
            uvs = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if r0 < 1e-6: ks, uvs = ks[1:], uvs[1:]
            elif r1 < 1e-6: ks, uvs = ks[:3], uvs[:3]
            try:
                f = bm.faces.new(ks)
            except ValueError:
                continue
            for l, (ii, jj) in zip(f.loops, uvs):
                t = (profil[jj][0] / R) if mod == "yaricap" else (uz[jj] / uz[-1])
                l[uv].uv = (u0 + (ii / seg) * (u1 - u0), v0 + t * (v1 - v0))
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.x) < 1e-7 and abs(v.co.y) < 1e-7], dist=1e-6)
    # dikis sutunlari ayri kalir (UV dikisi); normaller icin ayni konumda oldugundan sorun olmaz
    bm.normal_update()
    return bm


def elipsoid_bm(rx, ry, rz, h, seg=16, halka=10):
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    u0, v0, u1, v1 = h
    ag = [[bm.verts.new((rx * math.sin(math.pi * j / halka) * math.cos(2 * math.pi * i / seg),
                         ry * math.sin(math.pi * j / halka) * math.sin(2 * math.pi * i / seg),
                         -rz * math.cos(math.pi * j / halka))) for j in range(halka + 1)] for i in range(seg + 1)]
    for i in range(seg):
        for j in range(halka):
            ks = [ag[i][j], ag[i + 1][j], ag[i + 1][j + 1], ag[i][j + 1]]; uvs = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if j == 0: ks, uvs = ks[1:], uvs[1:]
            elif j == halka - 1: ks, uvs = ks[:3], uvs[:3]
            f = bm.faces.new(ks)
            for l, (ii, jj) in zip(f.loops, uvs):
                l[uv].uv = (u0 + ii / seg * (u1 - u0), v0 + jj / halka * (v1 - v0))
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.x) < 1e-8 and abs(v.co.y) < 1e-8], dist=1e-7)
    bm.normal_update()
    return bm


def cevre_bm(noktalar, kalinlik, pah=0.0004):
    """Kapali 2B cevreden (x, y) levha: ust/alt yuz + kenar. Catal, bicak, kasik sapi."""
    bm = bmesh.new()
    alt = [bm.verts.new((x, y, 0)) for x, y in noktalar]
    f = bm.faces.new(alt)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, kalinlik))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.normal_update()
    return bm


def uv_duz(bm, olcek=0.25):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / olcek, l.vert.co.y / olcek + l.vert.co.z / olcek)


# ------------------------------------------------------------------ MASA
def masa():
    hx, hy = MASA_EN / 2, MASA_BOY / 2
    # tabla: uc lata, aralarinda ince derz (tek parca levha yapay durur)
    lata = MASA_BOY / 3
    for i in range(3):
        y0 = -hy + i * lata
        bm = kutu_bm((-hx, y0 + 0.0006, MASA_YUK - 0.030), (hx, y0 + lata - 0.0006, MASA_YUK), pah=0.0035)
        uv_ahsap(bm, 0, kaydir=(i * 0.37, i * 0.53))
        bitir("Tabla_%d" % i, bm, M_AHSAP, MASA_M)
    # etek
    ex, ey, ez0, ez1 = hx - 0.075, hy - 0.075, MASA_YUK - 0.125, MASA_YUK - 0.030
    for ad, mn, mx, damar in (("EtekG", (-ex, -ey - 0.011, ez0), (ex, -ey + 0.011, ez1), 0), ("EtekK", (-ex, ey - 0.011, ez0), (ex, ey + 0.011, ez1), 0),
                              ("EtekB", (-ex - 0.011, -ey, ez0), (-ex + 0.011, ey, ez1), 1), ("EtekD", (ex - 0.011, -ey, ez0), (ex + 0.011, ey, ez1), 1)):
        bm = kutu_bm(mn, mx, pah=0.002); uv_ahsap(bm, damar, kaydir=(0.21, 0.4)); bitir(ad, bm, M_AHSAP, MASA_M)
    # ayaklar: asagi dogru incelir
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        c = Vector((sx * (hx - 0.075), sy * (hy - 0.075), 0))
        bm = direk_bm([(c + Vector((sx * 0.006, sy * 0.006, 0.0)), 0.019, 0.019), (c + Vector((0, 0, MASA_YUK - 0.14)), 0.029, 0.029),
                       (c + Vector((0, 0, MASA_YUK - 0.030)), 0.029, 0.029)], pah=0.0025)
        uv_ahsap(bm, 2, kaydir=(0.13 * i, 0.31 * i)); bitir("Ayak_%d" % i, bm, M_AHSAP, MASA_M)


# ------------------------------------------------------------------ SANDALYE (yerel: on +y, koken zeminde oturak ortasi)
def sandalye(ad, konum, donme_z):
    par = []
    SY, OT = 0.455, 0.022                          # oturak ustu, kalinlik
    def ekle(isim, bm, damar, kay=(0, 0)):
        uv_ahsap(bm, damar, kaydir=kay); par.append(bitir("%s_%s" % (ad, isim), bm, M_AHSAP, konum, donme_z))
    # oturak: onde genis, arkada dar; iki lata
    for i, (xa, xb) in enumerate(((-1, 0), (0, 1))):
        bm = bmesh.new()
        on, arka = 0.215, 0.19
        vs = [bm.verts.new(p) for p in ((xa * arka + (0.0006 if xa == 0 else 0), -0.20, SY - OT), (xb * arka - (0.0006 if xb == 0 else 0), -0.20, SY - OT),
                                         (xb * on - (0.0006 if xb == 0 else 0), 0.21, SY - OT), (xa * on + (0.0006 if xa == 0 else 0), 0.21, SY - OT))]
        f = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, OT))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.004, segments=2, affect="EDGES", profile=0.5)
        bm.normal_update(); ekle("Oturak%d" % i, bm, 1, (0.3 * i, 0.17 * i))
    # on ayaklar
    for i, sx in enumerate((-1, 1)):
        c = Vector((sx * 0.185, 0.175, 0))
        ekle("OnAyak%d" % i, direk_bm([(c + Vector((sx * 0.004, 0.004, 0)), 0.0125, 0.0125), (c + Vector((0, 0, SY - OT)), 0.017, 0.017)], 0.002), 2, (0.2 * i, 0.1))
    # arka ayaklar: oturaktan sonra geriye yatar
    def arka_y(z):
        return -0.185 - max(0.0, z - SY) / 0.47 * 0.075
    for i, sx in enumerate((-1, 1)):
        ekle("ArkaAyak%d" % i, direk_bm([(Vector((sx * 0.168, -0.205, 0)), 0.0125, 0.0135), (Vector((sx * 0.166, -0.185, SY - 0.03)), 0.016, 0.018),
                                         (Vector((sx * 0.166, arka_y(SY + 0.2), SY + 0.2)), 0.015, 0.016), (Vector((sx * 0.166, arka_y(0.925), 0.925)), 0.0125, 0.013)], 0.002), 2, (0.45 + 0.2 * i, 0.3))
    # oturak altindaki kusaklar
    z0, z1 = SY - OT - 0.055, SY - OT
    ekle("KusakOn", kutu_bm((-0.168, 0.166, z0), (0.168, 0.184, z1), 0.0015), 0, (0.1, 0.6))
    ekle("KusakArka", kutu_bm((-0.150, -0.194, z0), (0.150, -0.176, z1), 0.0015), 0, (0.3, 0.2))
    for i, sx in enumerate((-1, 1)):
        par.append(bitir("%s_KusakYan%d" % (ad, i), cubuk_bm((sx * 0.166, -0.17, (z0 + z1) / 2), (sx * 0.185, 0.16, (z0 + z1) / 2), 0.018, 0.055), M_AHSAP, konum, donme_z))
    # ayak baglari
    for i, sx in enumerate((-1, 1)):
        par.append(bitir("%s_BagYan%d" % (ad, i), cubuk_bm((sx * 0.167, -0.19, 0.17), (sx * 0.187, 0.172, 0.17), 0.016, 0.022), M_AHSAP, konum, donme_z))
    ekle("BagOn", kutu_bm((-0.176, 0.167, 0.235), (0.176, 0.183, 0.257), 0.002), 0, (0.6, 0.1))
    # sirtlik: ust kayit + orta kayit, hafif kavisli
    for isim, za, zb in (("SirtUst", 0.83, 0.915), ("SirtOrta", 0.63, 0.685)):
        bm = bmesh.new(); N = 8; halka = []
        for k in range(N + 1):
            t = k / N; x = -0.152 + 0.304 * t; kavis = -0.022 * (1 - (2 * t - 1) ** 2)
            halka.append([bm.verts.new((x, arka_y(z) + kavis + dy, z)) for z, dy in ((za, -0.008), (za, 0.008), (zb, 0.008), (zb, -0.008))])
        for a, b in zip(halka, halka[1:]):
            for q in range(4):
                bm.faces.new((a[q], b[q], b[(q + 1) % 4], a[(q + 1) % 4]))
        bm.faces.new(halka[0]); bm.faces.new(halka[-1][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) > 1e-4], offset=0.003, segments=2, affect="EDGES", profile=0.5)
        bm.normal_update(); ekle(isim, bm, 0, (0.15, 0.75 if isim == "SirtUst" else 0.35))
    return par


# ------------------------------------------------------------------ SOFRA
def tabak(ad, x, y, R=0.11, h=S_TABAK):
    k = R / 0.11
    p = [(0, 0), (0.052 * k, 0), (0.058 * k, 0.003), (0.100 * k, 0.015), (0.108 * k, 0.017), (0.110 * k, 0.019), (0.108 * k, 0.021),
         (0.100 * k, 0.0195), (0.062 * k, 0.0085), (0.054 * k, 0.006), (0, 0.006)]
    return bitir(ad, torna_bm(p, 48, h, R), M_SERAMIK, (x, y, ZT), keskin=60)


def kase(ad, x, y, R=0.055, H=0.042):
    p = [(0, 0), (R * 0.5, 0), (R * 0.56, 0.004), (R * 0.82, H * 0.45), (R * 0.97, H * 0.85), (R, H), (R * 0.955, H),
         (R * 0.92, H * 0.85), (R * 0.76, H * 0.47), (R * 0.5, 0.008), (0, 0.006)]
    return bitir(ad, torna_bm(p, 36, S_DUZ, R), M_SERAMIK, (x, y, ZT), keskin=60)


def cay(ad, x, y, dolu=0.78):
    """Cay tabagi + ince belli bardak + cay + kasik."""
    R = 0.057
    p = [(0, 0), (0.024, 0), (0.028, 0.002), (0.052, 0.009), (0.056, 0.010), (0.057, 0.0115), (0.056, 0.013), (0.050, 0.0118), (0.030, 0.0055), (0.022, 0.004), (0, 0.004)]
    bitir(ad + "_Tabak", torna_bm(p, 40, S_CAYTABAK, R), M_SERAMIK, (x, y, ZT), keskin=60)
    z0 = 0.0042
    dis = [(0, 0), (0.0195, 0), (0.0215, 0.002), (0.0225, 0.010), (0.0215, 0.022), (0.0185, 0.036), (0.0178, 0.043), (0.0190, 0.052), (0.0225, 0.066), (0.0252, 0.080), (0.0258, 0.086)]
    ic = [(r - 0.0014, z) for r, z in dis[:0:-1] if z > 0.006] + [(0.0165, 0.0055), (0, 0.0055)]
    bitir(ad + "_Bardak", torna_bm(dis + ic, 28, (0, 0, 1, 1), None, "boy"), M_CAM, (x, y, ZT + z0), keskin=50)
    zs = 0.006 + (0.086 - 0.006) * dolu
    sivi = [(0, 0.0058)] + [(r - 0.0016, z) for r, z in dis[1:] if 0.006 < z < zs]
    # ust yuzey: zs yuksekliginde yaricapi ara degerle bul
    for (r0, za), (r1, zb) in zip(dis, dis[1:]):
        if za <= zs <= zb:
            rs = r0 + (r1 - r0) * (zs - za) / (zb - za) - 0.0016
    sivi += [(rs, zs), (0, zs)]
    bitir(ad + "_Cay", torna_bm(sivi, 20, H_CAY, None, "boy"), M_PARLAK, (x, y, ZT + z0), keskin=50)
    return x, y


def kasik(ad, x, y, aci, z=0.0, boy=0.115):
    """Cay kasigi: sap levha + cukur kepce."""
    sap = boy * 0.68; kr = boy * 0.16
    nk = [(-0.0026, 0), (0.0026, 0), (0.0020, sap * 0.5), (0.0015, sap), (-0.0015, sap), (-0.0020, sap * 0.5)]
    bm = cevre_bm(nk, 0.0012)
    # kepce: yassi elipsoidin alt yarisi
    ag = []; S, Hk = 14, 4
    for i in range(S + 1):
        a = 2 * math.pi * i / S
        ag.append([bm.verts.new((kr * 0.66 * math.sin(math.pi / 2 * j / Hk) * math.cos(a), sap + kr * 0.9 + kr * math.sin(math.pi / 2 * j / Hk) * math.sin(a),
                                 0.0012 - 0.004 * math.cos(math.pi / 2 * j / Hk) + 0.004)) for j in range(Hk + 1)])
    for i in range(S):
        for j in range(Hk):
            ks = [ag[i][j], ag[i + 1][j], ag[i + 1][j + 1], ag[i][j + 1]]
            if j == 0: ks = ks[1:]
            try: bm.faces.new(ks)
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
    for f in list(bm.faces):                       # kepce cift yuzlu gorunsun
        pass
    uv_duz(bm)
    o = bitir(ad, bm, M_KROM, (x, y, ZT + z), aci, keskin=35)
    return o


def catal(ad, x, y, aci):
    L = 0.19
    nk = [(-0.006, 0), (0.006, 0), (0.0052, 0.05), (0.0032, 0.10), (0.004, 0.118), (0.0115, 0.135), (0.012, 0.19),
          (0.0085, 0.19), (0.0078, 0.146), (0.0052, 0.146), (0.0047, 0.19), (0.0012, 0.19), (0.0010, 0.146), (-0.0010, 0.146), (-0.0012, 0.19),
          (-0.0047, 0.19), (-0.0052, 0.146), (-0.0078, 0.146), (-0.0085, 0.19), (-0.012, 0.19), (-0.0115, 0.135), (-0.004, 0.118), (-0.0032, 0.10), (-0.0052, 0.05)]
    bm = cevre_bm(nk, 0.0016)
    for v in bm.verts:                             # disler ve boyun hafifce kalkar
        if v.co.y > 0.10:
            t = (v.co.y - 0.10) / 0.09; v.co.z += 0.006 * math.sin(t * math.pi * 0.55) + 0.002 * t
    uv_duz(bm)
    return bitir(ad, bm, M_KROM, (x, y, ZT), aci, keskin=35)


def bicak(ad, x, y, aci):
    nk = [(-0.007, 0), (0.007, 0), (0.0075, 0.03), (0.007, 0.088), (0.0085, 0.094), (0.0095, 0.15), (0.008, 0.185), (0.003, 0.207), (-0.002, 0.212),
          (-0.0065, 0.205), (-0.0085, 0.18), (-0.0085, 0.094), (-0.007, 0.088), (-0.0075, 0.03)]
    bm = cevre_bm(nk, 0.0022)
    for v in bm.verts:                             # agiz incelir
        if v.co.y > 0.092 and v.co.z > 0.001:
            v.co.z = 0.0013
    uv_duz(bm)
    return bitir(ad, bm, M_KROM, (x, y, ZT), aci, keskin=35)


def yumurtalik(ad, x, y):
    p = [(0, 0), (0.021, 0), (0.022, 0.002), (0.011, 0.010), (0.009, 0.018), (0.013, 0.024), (0.0215, 0.034), (0.0235, 0.046), (0.0215, 0.046),
         (0.020, 0.036), (0.012, 0.027), (0, 0.025)]
    bitir(ad + "_Kap", torna_bm(p, 28, S_DUZ, 0.0235), M_SERAMIK, (x, y, ZT), keskin=60)
    bm = elipsoid_bm(0.0215, 0.0215, 0.029, H_YUMURTA, 20, 12)
    for v in bm.verts:                             # sivri uc yukari
        if v.co.z > 0: v.co.x *= 1 - 0.22 * (v.co.z / 0.029) ** 1.5; v.co.y *= 1 - 0.22 * (v.co.z / 0.029) ** 1.5
    bitir(ad + "_Yumurta", bm, M_MAT, (x, y, ZT + 0.027 + 0.026))


def dilim_cevresi(n=22, gen=0.062, yuk=0.074):
    """Somun kesiti: alti duz, ustu kubbe."""
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((gen * math.cos(a) * (1 - 0.10 * math.sin(a) ** 6), 0.012 + (yuk - 0.012) * math.sin(a) ** 0.8))
    return [(gen * 0.93, 0.0), (gen, 0.006)] + pts[1:-1] + [(-gen, 0.006), (-gen * 0.93, 0.0)]


def ekmek_dilimi(ad, konum, rot, kal=0.014):
    """Kesit XZ duzleminde, kalinlik +y. Yuzler ekmek ici, kenar kabuk."""
    c = dilim_cevresi(); bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    on = [bm.verts.new((x, 0, z)) for x, z in c]; arka = [bm.verts.new((x, kal, z)) for x, z in c]
    fo = bm.faces.new(on[::-1]); fa = bm.faces.new(arka)
    u0, v0, u1, v1 = H_IC; ox, oz = random.random() * 0.3, random.random() * 0.3
    for f in (fo, fa):
        for l in f.loops:
            l[uv].uv = (u0 + (0.35 + ox + l.vert.co.x * 5.0) % 1.0 * (u1 - u0), v0 + (0.1 + oz + l.vert.co.z * 5.0) % 1.0 * (v1 - v0))
    k0, kv0, k1, kv1 = H_KABUK; n = len(c); cev = 0.0; uzun = [0.0]
    for i in range(n):
        a, b = c[i], c[(i + 1) % n]; cev += math.hypot(b[0] - a[0], b[1] - a[1]); uzun.append(cev)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((on[i], on[j], arka[j], arka[i]))
        for l, (uu, vv) in zip(f.loops, ((uzun[i], 0), (uzun[i + 1], 0), (uzun[i + 1], 1), (uzun[i], 1))):
            l[uv].uv = (k0 + (uu / cev) * (k1 - k0), kv0 + (0.4 + vv * 0.08) * (kv1 - kv0))
    bmesh.ops.triangulate(bm, faces=[fo, fa])
    bm.normal_update()
    o = bitir(ad, bm, M_MAT, None, 0, keskin=50)
    o.matrix_world = Matrix.Translation(Vector(konum)) @ rot
    return o


def somun(ad, konum, donme_z, boy=0.17):
    """Yarim somun: kesitin +y boyunca daralarak uzamasi; kesik yuz ekmek ici."""
    c = dilim_cevresi(); n = len(c); N = 10
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    halka = []
    for k in range(N + 1):
        t = k / N; s = math.sqrt(max(0.0, 1 - t ** 2.4)) if k < N else 0.0
        s = max(s, 0.001)
        halka.append([bm.verts.new((x * s, boy * t, z * (0.25 + 0.75 * s) if z > 0.006 else z * s)) for x, z in c])
    k0, kv0, k1, kv1 = H_KABUK
    for k in range(N):
        for i in range(n):
            j = (i + 1) % n
            if i == n - 1:      # alt duz yuz de kabuk
                pass
            f = bm.faces.new((halka[k][i], halka[k][j], halka[k + 1][j], halka[k + 1][i]))
            for l, (ii, kk) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                l[uv].uv = (k0 + (ii / n) * (k1 - k0), kv0 + (kk / N) * 0.9 * (kv1 - kv0))
    f = bm.faces.new(halka[0][::-1])
    u0, v0, u1, v1 = H_IC
    for l in f.loops:
        l[uv].uv = (u0 + (0.5 + l.vert.co.x * 5.0) % 1.0 * (u1 - u0), v0 + (0.15 + l.vert.co.z * 5.0) % 1.0 * (v1 - v0))
    bmesh.ops.triangulate(bm, faces=[f])
    bmesh.ops.remove_doubles(bm, verts=halka[-1], dist=0.01)
    bm.normal_update()
    return bitir(ad, bm, M_MAT, konum, donme_z, keskin=55)


def sofra():
    cx, cy = MASA_M.x, MASA_M.y
    # --- bati ve dogu servisleri (oturan masaya bakar; catal solunda, bicak saginda)
    for ad, sx in (("B", -1), ("D", 1)):
        px = cx + sx * 0.50; py = cy + (0.012 if sx < 0 else -0.02)
        tabak("Tabak" + ad, px, py)
        yon = -math.pi / 2 if sx < 0 else math.pi / 2          # sap oturana dogru
        catal("Catal" + ad, px + sx * 0.095, py - sx * 0.150 + 0.004, yon + math.radians(3 if sx < 0 else -5))
        bicak("Bicak" + ad, px + sx * 0.098, py + sx * 0.146, yon + math.radians(-2 if sx < 0 else 7))
        tx, ty = px + sx * -0.20, py + sx * 0.245
        cay("Cay" + ad, tx, ty, 0.80 if sx < 0 else 0.42)
        kasik("CayKasik" + ad, tx + 0.012, ty - 0.058 * sx, yon + math.radians(28 * sx), z=0.0118, boy=0.105)
        yumurtalik("Yumurta" + ad, px + sx * -0.185, py - sx * 0.215)
    # tabaklarda: bir dilim ekmek (bati), peynir + zeytin (dogu)
    ekmek_dilimi("TabakDilim", (cx - 0.50, cy + 0.012, ZT + 0.0105), Matrix.Rotation(math.radians(24), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, 0, -0.037)))
    # --- orta: kesme tahtasi + yarim somun + dilimler
    tx, ty, ta = cx + 0.03, cy + 0.20, math.radians(-6)
    bm = kutu_bm((-0.17, -0.105, 0), (0.17, 0.105, 0.018), pah=0.005, seg=3)
    uvl = bm.loops.layers.uv.verify(); u0, v0, u1, v1 = H_KAYIN
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            p = l.vert.co
            a, b = ((p.x + 0.17) / 0.34, (p.y + 0.105) / 0.21) if ax == 2 else (((p.x + 0.17) / 0.34, 0.2 + p.z * 4) if ax == 1 else ((p.y + 0.105) / 0.34, 0.5 + p.z * 4))
            l[uvl].uv = (u0 + min(max(a, 0), 1) * (u1 - u0), v0 + min(max(b, 0), 1) * (v1 - v0))
    bitir("Tahta", bm, M_MAT, (tx, ty, ZT), ta)
    R = Matrix.Rotation(ta, 4, "Z")
    yer = lambda lx, ly, lz=0.018: Vector((tx, ty, ZT + lz)) + R @ Vector((lx, ly, 0))
    somun("Somun", yer(0.005, 0.0), ta - math.pi / 2, boy=0.15)
    # kesilmis dilimler: ilki somuna yasli, digerleri yatik ust uste
    ekmek_dilimi("Dilim0", yer(-0.022, 0.0), R @ Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Rotation(math.radians(-14), 4, "X"))
    ekmek_dilimi("Dilim1", yer(-0.095, -0.012, 0.018 + 0.0), R @ Matrix.Rotation(math.radians(12), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, 0, -0.037)))
    ekmek_dilimi("Dilim2", yer(-0.085, 0.022, 0.018 + 0.0145), R @ Matrix.Rotation(math.radians(-21), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, 0, -0.037)))
    # --- peynir tabagi
    qx, qy = cx - 0.07, cy - 0.215
    tabak("PeynirTabagi", qx, qy, R=0.085)
    # dilimler yatik, kiremit gibi birbirine yasli (dik durunca arka isikta kararir)
    for i in range(3):
        bm = kutu_bm((-0.037, -0.0225, 0), (0.037, 0.0225, 0.012), pah=0.0012)
        uv_hucre_kutu(bm, H_PEYNIR, 0.09)
        o = bitir("Peynir%d" % i, bm, M_MAT, None)
        o.matrix_world = (Matrix.Translation((qx - 0.030 + i * 0.027, qy - 0.004 + (i % 2) * 0.005, ZT + 0.0072 + (0.0 if i == 0 else 0.0035)))
                          @ Matrix.Rotation(math.radians(90 + (4, -3, 6)[i]), 4, "Z") @ Matrix.Rotation(math.radians(0 if i == 0 else 17), 4, "X") @ Matrix.Translation((0, 0.0225, 0)))
    # --- zeytin kasesi
    zx, zy = cx + 0.215, cy - 0.20
    kase("ZeytinKasesi", zx, zy)
    yerler = []
    for kat, (adet, rr, zz) in enumerate(((1, 0.0, 0.0135), (6, 0.019, 0.0165), (8, 0.033, 0.0255))):
        for i in range(adet):
            a = 2 * math.pi * i / max(adet, 1) + kat * 0.5 + random.uniform(-0.15, 0.15)
            yerler.append((rr * math.cos(a), rr * math.sin(a), zz + random.uniform(0, 0.0015)))
    for i, (ox, oy, oz) in enumerate(yerler):
        bm = elipsoid_bm(0.0078, 0.0078, 0.0105, H_ZEYTIN, 12, 8)
        o = bitir("Zeytin%02d" % i, bm, M_PARLAK, None)
        o.matrix_world = Matrix.Translation((zx + ox, zy + oy, ZT + oz + 0.004)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(random.uniform(0.9, 1.6), 4, "X")
    # --- recel kavanozu (kapagi yaninda)
    jx, jy = cx + 0.30, cy + 0.03
    dis = [(0, 0), (0.030, 0), (0.0335, 0.004), (0.0335, 0.062), (0.030, 0.070), (0.0285, 0.074), (0.0295, 0.076), (0.0295, 0.086)]
    ic = [(r - 0.0022, z) for r, z in dis[:0:-1] if z > 0.006] + [(0.028, 0.005), (0, 0.005)]
    bitir("Kavanoz", torna_bm(dis + ic, 32, (0, 0, 1, 1), None, "boy"), M_CAM, (jx, jy, ZT), keskin=50)
    rec = [(0, 0.0055), (0.0305, 0.0055), (0.0311, 0.010), (0.0311, 0.046), (0, 0.047)]
    bitir("Recel", torna_bm(rec, 24, H_RECEL, None, "boy"), M_PARLAK, (jx, jy, ZT), keskin=50)
    # etiket: on yarida, kapiya (guneye) bakan tarafta
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); u0, v0, u1, v1 = H_ETIKET; S = 20; a0, a1 = math.radians(-155), math.radians(-25)
    sut = [[bm.verts.new((0.0339 * math.cos(a0 + (a1 - a0) * i / S), 0.0339 * math.sin(a0 + (a1 - a0) * i / S), z)) for z in (0.014, 0.054)] for i in range(S + 1)]
    for i in range(S):
        f = bm.faces.new((sut[i][0], sut[i + 1][0], sut[i + 1][1], sut[i][1]))
        for l, (ii, jj) in zip(f.loops, ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1))):
            l[uvl].uv = (u0 + ii / S * (u1 - u0), v0 + jj * (v1 - v0))
    bitir("Etiket", bm, M_MAT, (jx, jy, ZT), keskin=80)
    kap = [(0, 0.0105), (0.032, 0.0105), (0.0335, 0.009), (0.0335, 0.0), (0.0322, 0.0), (0.0322, 0.008), (0, 0.008)]
    bm = torna_bm(kap, 32, H_KAPAK, None, "boy")
    bitir("Kapak", bm, M_MAT, (jx + 0.075, jy - 0.062, ZT), keskin=50)
    kasik("RecelKasik", jx - 0.062, jy - 0.075, math.radians(-64), z=0.0, boy=0.125)
    # --- seker kasesi
    sx_, sy_ = cx - 0.20, cy + 0.02
    kase("SekerKasesi", sx_, sy_, R=0.042, H=0.036)
    for i in range(9):
        a = 2 * math.pi * i / 7; rr = 0.0 if i == 0 else (0.017 if i < 8 else 0.006)
        bm = kutu_bm((-0.007, -0.007, -0.0055), (0.007, 0.007, 0.0055), pah=0.0008, seg=1)
        uv_hucre_kutu(bm, H_SEKER, 0.03)
        o = bitir("Seker%d" % i, bm, M_MAT, None, keskin=30)
        o.matrix_world = Matrix.Translation((sx_ + rr * math.cos(a), sy_ + rr * math.sin(a), ZT + (0.016 if i < 8 else 0.027) + random.uniform(0, 0.002))) @ Matrix.Rotation(random.uniform(0, 3.1), 4, "Z") @ Matrix.Rotation(random.uniform(-0.35, 0.35), 4, "X") @ Matrix.Rotation(random.uniform(-0.35, 0.35), 4, "Y")


masa()
# bati sandalyesi masaya donuk (on = +x), biraz cekilmis ve donmus; dogu sandalyesi duzgun itilmis
sandalye("SandalyeB", (MASA_M.x - MASA_EN / 2 - 0.20, MASA_M.y - 0.035, ZL), math.radians(-90 - 13))
sandalye("SandalyeD", (MASA_M.x + MASA_EN / 2 + 0.07, MASA_M.y + 0.015, ZL), math.radians(90 + 2))
sofra()
print("d11 masa tamam:", len([o for o in col.objects if o.name.startswith("D11Masa_")]), "parca")
