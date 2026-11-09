# Hafiza M7: Daire 11. hafiza_sokak.py'den SONRA calistir.
# Sahanlik arka duvarina acilan kapi (ayri kanat, Unity HafizaD11Kapi.fbx), kisa koridor, sabah isigi alan mutfak.
# Eksen: Blender (x, y, z) = Unity (x, z, y).
import bpy

col = bpy.data.collections["Market_Depo"]
YA, ZL = 25.2, 2.84                   # sahanlik arka duvari ic yuzu, sahanlik zemini
TOP = ZL + 2.85
YK0, YK1, YM1 = YA + 0.15, 27.6, 31.6  # koridor basi, mutfak basi, mutfak arka duvari
XM0, XM1, H = 17.5, 23.5, 2.6
PX0, PX1 = 19.6, 22.0                 # sabah penceresi

for o in [o for o in col.objects if o.name.startswith(("Daire11_", "D11Kapi_"))]:
    bpy.data.objects.remove(o, do_unlink=True)
for n in ("Sokak_D11_Kanat", "Sokak_D11_Kol", "Sokak_Hol_DuvarArka"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)

M = bpy.data.materials
M_SIVA, M_KAPI, M_PARKE = M["M_Okul_Siva"], M["M_Okul_Kapi"], M["M_Sinif_Parke"]
M_FAYANS, M_DUVAR, M_MASA = M["M_Mutfak_Fayans"], M["M_Mutfak_Duvar"], M["M_Mutfak_Masa"]

def kutu(ad, mn, mx, m, olcek=2.0):
    me = bpy.data.meshes.new(ad)
    x0, y0, z0 = mn; x1, y1, z1 = mx
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me.from_pydata(v, [], f)
    me.materials.append(m if isinstance(m, bpy.types.Material) else M[m])
    o = bpy.data.objects.new(ad, me); col.objects.link(o)
    for s in bpy.context.selected_objects: s.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=olcek); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    return o

# sahanlik arka duvari: kapi delikli (kapi x 19.55..20.45, z ZL..ZL+2.05)
kutu("Daire11_ArkaSol", (18.75, YA, 0), (19.55, YA + 0.15, TOP), M_SIVA)
kutu("Daire11_ArkaSag", (20.45, YA, 0), (21.25, YA + 0.15, TOP), M_SIVA)
kutu("Daire11_ArkaUst", (19.55, YA, ZL + 2.05), (20.45, YA + 0.15, TOP), M_SIVA)
kutu("Daire11_ArkaAlt", (19.55, YA, 0), (20.45, YA + 0.15, ZL), M_SIVA)

# kanat: koken mentesede (x 19.55), iceri (+y) acilir
kk = bpy.data.objects.new("D11Kapi_Kanat", None); col.objects.link(kk)
kk.location = (19.55, YA + 0.075, ZL)
def kp(ad, mn, mx, m):
    o = kutu(ad, mn, mx, m, 2.0); o.parent = kk; return o
kp("D11Kapi_Govde", (0.01, -0.02, 0.0), (0.89, 0.02, 2.04), M_KAPI)
kp("D11Kapi_Kol", (0.74, -0.07, 1.0), (0.84, -0.02, 1.04), "M_Krom")
kp("D11Kapi_KolIc", (0.74, 0.02, 1.0), (0.84, 0.07, 1.04), "M_Krom")

# koridor (parke)
kutu("Daire11_KoridorZemin", (19.0, YK0, ZL - 0.1), (21.0, YK1, ZL), M_PARKE, 2.0)
kutu("Daire11_KoridorBati", (18.85, YK0, ZL), (19.0, YK1, ZL + H), M_DUVAR)
kutu("Daire11_KoridorDogu", (21.0, YK0, ZL), (21.15, YK1, ZL + H), M_DUVAR)
# mutfak
kutu("Daire11_MutfakZemin", (XM0, YK1, ZL - 0.1), (XM1, YM1, ZL), M_FAYANS, 0.6)
kutu("Daire11_Tavan", (XM0 - 0.15, YK0, ZL + H), (XM1 + 0.15, YM1 + 0.15, ZL + H + 0.1), M_DUVAR)
kutu("Daire11_OnA", (XM0, YK1 - 0.15, ZL), (18.85, YK1, ZL + H), M_DUVAR)
kutu("Daire11_OnB", (21.15, YK1 - 0.15, ZL), (XM1, YK1, ZL + H), M_DUVAR)
kutu("Daire11_Bati", (XM0 - 0.15, YK1 - 0.15, ZL), (XM0, YM1 + 0.15, ZL + H), M_DUVAR)
kutu("Daire11_Dogu", (XM1, YK1 - 0.15, ZL), (XM1 + 0.15, YM1 + 0.15, ZL + H), M_DUVAR)
# arka duvar: sabah penceresi
kutu("Daire11_ArkaA", (XM0, YM1, ZL), (PX0, YM1 + 0.15, ZL + H), M_DUVAR)
kutu("Daire11_ArkaB", (PX1, YM1, ZL), (XM1, YM1 + 0.15, ZL + H), M_DUVAR)
kutu("Daire11_ArkaAltP", (PX0, YM1, ZL), (PX1, YM1 + 0.15, ZL + 0.95), M_DUVAR)
kutu("Daire11_ArkaUstP", (PX0, YM1, ZL + 2.2), (PX1, YM1 + 0.15, ZL + H), M_DUVAR)
for ad, a_, b_ in (("Alt", (PX0, YM1 - 0.02, ZL + 0.92), (PX1, YM1 + 0.17, ZL + 0.95)),
                   ("Ust", (PX0, YM1 - 0.02, ZL + 2.2), (PX1, YM1 + 0.17, ZL + 2.23)),
                   ("Sol", (PX0, YM1 - 0.02, ZL + 0.95), (PX0 + 0.05, YM1 + 0.17, ZL + 2.2)),
                   ("Sag", (PX1 - 0.05, YM1 - 0.02, ZL + 0.95), (PX1, YM1 + 0.17, ZL + 2.2)),
                   ("Orta", ((PX0 + PX1) / 2 - 0.025, YM1 - 0.02, ZL + 0.95), ((PX0 + PX1) / 2 + 0.025, YM1 + 0.17, ZL + 2.2))):
    kutu("Daire11_Pencere_" + ad, a_, b_, "M_Aluminyum")
kutu("Daire11_Denizlik", (PX0 - 0.05, YM1 - 0.2, ZL + 0.92), (PX1 + 0.05, YM1, ZL + 0.96), "M_Tezgah_Ust", 1.0)
# tezgah (dogu duvari) + ust dolap
kutu("Daire11_Tezgah", (XM1 - 0.6, YK1 + 0.4, ZL), (XM1, YM1 - 0.3, ZL + 0.86), M_MASA, 1.0)
kutu("Daire11_TezgahUst", (XM1 - 0.63, YK1 + 0.35, ZL + 0.86), (XM1, YM1 - 0.25, ZL + 0.9), "M_Tezgah_Ust", 1.0)
kutu("Daire11_UstDolap", (XM1 - 0.35, YK1 + 0.4, ZL + 1.5), (XM1, YM1 - 0.3, ZL + 2.2), M_MASA, 1.0)
# kahvalti masasi: normal boy (sabah: gercek, hafiza bozulmamis)
MX0, MX1, MY0, MY1 = 19.4, 20.8, 29.0, 29.85
kutu("Daire11_MasaUst", (MX0, MY0, ZL + 0.72), (MX1, MY1, ZL + 0.76), M_MASA, 1.0)
for i, (x, y) in enumerate(((MX0 + 0.05, MY0 + 0.05), (MX1 - 0.1, MY0 + 0.05), (MX0 + 0.05, MY1 - 0.1), (MX1 - 0.1, MY1 - 0.1))):
    kutu("Daire11_MasaAyak_%d" % i, (x, y, ZL), (x + 0.05, y + 0.05, ZL + 0.72), M_MASA, 1.0)
# iki sandalye: biri masanin batisinda, biri dogusunda
for ad, x0, sx in (("Bati", MX0 - 0.55, -1), ("Dogu", MX1 + 0.1, 1)):
    kutu("Daire11_Sandalye%s_Oturak" % ad, (x0, 29.2, ZL + 0.43), (x0 + 0.45, 29.65, ZL + 0.47), M_MASA, 1.0)
    bx = x0 if sx < 0 else x0 + 0.41
    kutu("Daire11_Sandalye%s_Sirt" % ad, (bx, 29.2, ZL + 0.47), (bx + 0.04, 29.65, ZL + 0.95), M_MASA, 1.0)
    for j, (ax, ay) in enumerate(((x0, 29.2), (x0 + 0.41, 29.2), (x0, 29.61), (x0 + 0.41, 29.61))):
        kutu("Daire11_Sandalye%s_Ayak%d" % (ad, j), (ax, ay, ZL), (ax + 0.04, ay + 0.04, ZL + 0.43), M_MASA, 1.0)
print("daire11 tamam")
