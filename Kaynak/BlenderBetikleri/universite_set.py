# Iyi son S3: universite kapisi seti (sisli sabah, sabit kamera). Bos dosya acar, Universite.blend olarak kaydeder,
# FBX'i Assets/_Project/Models/Universite/Universite.fbx'e yazar. Malzeme adlari Unity'de Prolog dokulariyla eslenir.
# Eksen: Blender (x, y, z) = Unity (x, z, y). Kamera Unity'de (0, 1.6, 0), +z'ye bakar.
import bpy, os, random

PROJE = r"C:\Kisisel Dosyalarim\ozel\Oyun Gelistirme\Denemelik projelerim\Dink"
MDL = os.path.join(PROJE, "Assets", "_Project", "Models", "Universite")
BLEND = os.path.join(PROJE, "Kaynak", "Blender", "Universite.blend")
os.makedirs(MDL, exist_ok=True)

win = bpy.context.window_manager.windows[0]
# kaydedilmemis bos oturumda calistir (read_homefile MCP uzerinden Blender'i cokertti): sahneyi temizle
assert not bpy.data.filepath or bpy.data.filepath == BLEND, "Once bos bir oturum ac: " + bpy.data.filepath
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
col = bpy.context.scene.collection

def mat(ad):
    return bpy.data.materials.get(ad) or bpy.data.materials.new(ad)

def kutu(ad, mn, mx, m, olcek=2.0):
    me = bpy.data.meshes.new(ad)
    x0, y0, z0 = mn; x1, y1, z1 = mx
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me.from_pydata(v, [], f); me.materials.append(mat(m))
    # dunya-metre kutu UV'si (normal eksenine gore), islem komutu gerektirmez
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co[a] / olcek, co[b] / olcek)
    o = bpy.data.objects.new(ad, me); col.objects.link(o)
    return o

GY = 26.0                                                     # kapi cizgisi
kutu("Zemin", (-40, -5, -0.1), (40, 120, 0.0), "M_Uni_Zemin", 4.0)
kutu("Yol", (-1.6, -5, 0.0), (1.6, GY + 30, 0.02), "M_Uni_Yol", 2.0)
for sx in (-1, 1):
    x = sx * 2.4
    kutu("Direk_%d" % sx, (x - 0.45, GY - 0.45, 0), (x + 0.45, GY + 0.45, 3.4), "M_Uni_Tas", 1.5)
    kutu("DirekBaslik_%d" % sx, (x - 0.55, GY - 0.55, 3.4), (x + 0.55, GY + 0.55, 3.6), "M_Uni_Tas", 1.5)
    w0, w1 = (x + 0.45, 16.0) if sx > 0 else (-16.0, x - 0.45)
    kutu("Duvar_%d" % sx, (w0, GY - 0.25, 0), (w1, GY + 0.25, 1.2), "M_Uni_Tas", 1.5)
    kutu("DuvarUst_%d" % sx, (w0, GY - 0.3, 1.2), (w1, GY + 0.3, 1.3), "M_Uni_Tas", 1.5)
    bx = x - sx * 0.5                                         # acik demir kanat, iceri dogru
    for i in range(9):
        yy = GY + 0.4 + i * 0.22
        kutu("Kanat_%d_Cubuk%d" % (sx, i), (bx - 0.02, yy - 0.02, 0.05), (bx + 0.02, yy + 0.02, 2.6), "M_Uni_Demir", 1.0)
    kutu("Kanat_%d_Alt" % sx, (bx - 0.03, GY + 0.35, 0.3), (bx + 0.03, GY + 2.25, 0.36), "M_Uni_Demir", 1.0)
    kutu("Kanat_%d_Ust" % sx, (bx - 0.03, GY + 0.35, 2.3), (bx + 0.03, GY + 2.25, 2.36), "M_Uni_Demir", 1.0)
kutu("Bina", (-18, 62, 0), (18, 76, 15), "M_Uni_Bina", 4.0)
kutu("BinaKule", (-4, 60, 0), (4, 68, 22), "M_Uni_Bina", 4.0)
for i, x in enumerate(range(-15, 16, 3)):
    for j, z in enumerate((4.0, 8.5, 13.0)):
        if abs(x) <= 4: continue
        kutu("Pencere_%d_%d" % (i, j), (x - 0.6, 61.95, z - 0.9), (x + 0.6, 62.0, z + 0.9), "M_Uni_Cam", 1.0)
random.seed(14)
for i in range(14):
    sx = -1 if i % 2 == 0 else 1
    x = sx * random.uniform(6.0, 14.0); y = random.uniform(30, 58)
    kutu("Agac_%d_Govde" % i, (x - 0.15, y - 0.15, 0), (x + 0.15, y + 0.15, 3.0), "M_Uni_Govde", 1.0)
    kutu("Agac_%d_Tac" % i, (x - 1.4, y - 1.4, 2.6), (x + 1.4, y + 1.4, 6.2), "M_Uni_Tac", 2.0)

with bpy.context.temp_override(window=win, screen=win.screen):
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.export_scene.fbx(filepath=os.path.join(MDL, "Universite.fbx"), use_selection=False, object_types={"MESH"},
                             apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, path_mode="STRIP")
print("universite tamam", len([o for o in col.objects if o.type == "MESH"]))
