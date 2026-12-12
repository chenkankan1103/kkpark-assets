# -*- coding: utf-8 -*-
"""PESTBOUND 風格 micro-voxel 角色參考模產生器(Blender 5.x headless)。
用法:blender --background --python gen_pestbound_char.py -- 輸出.png
蓋一隻 2×2 面向鏡頭的園區守衛斥候:皮革胸甲+橄欖衫+土灰褲+腰掛琥珀燈籠,
配色照 PESTBOUND 模板(muted earthy + golden hour + amber firelight)。
調色改 PALETTE;改造型改 VOX 段。"""
import bpy, bmesh, math, sys

OUT = "pestbound_char.png"
if "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    if a:
        OUT = a[0]

# ---- PESTBOUND 配色(sRGB hex → linear)----
def lin(hexs):
    return tuple(((int(hexs[i:i + 2], 16) / 255.0) ** 2.2) for i in (0, 2, 4))

PALETTE = {
    "skin":    ("E8BFA0", 0.0),   # 風化膚色(NIM VL 判讀 Banana:去陰影本色)
    "hair":    ("3D2B1F", 0.0),   # 深棕褐亂髮(NIM VL:3D2B1F)
    "jerkin":  ("8B5A2B", 0.0),   # 風化皮革胸甲(NIM VL:中棕皮革)
    "shirt":   ("7A8B6B", 0.0),   # 去飽和橄欖衫(NIM VL:暗綠灰)
    "trouser": ("8C8C7A", 0.0),   # 土灰補丁褲(NIM VL:灰褐)
    "boots":   ("5D4037", 0.0),   # 磨損靴(NIM VL:深棕)
    "belt":    ("6B4423", 0.0),   # 皮帶/腰包(NIM VL:深棕)
    "patch":   ("8A6140", 0.0),   # 風化陶土補丁(點綴)
    "iron":    ("7A8288", 0.0),   # 推後的鐵盔(NIM VL:磨損鋼灰)
    "eye":     ("141009", 0.0),   # 眼/嘴
    "lantern": ("FFB055", 8.0),   # 琥珀燈籠(自發光)
}

def mk_mat(name, hexs, emis):
    m = bpy.data.materials.new("PB_" + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(hexs), 1.0)
    if "Roughness" in b.inputs:
        b.inputs["Roughness"].default_value = 0.9
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.08
    if emis > 0 and "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*lin(hexs), 1.0)
        b.inputs["Emission Strength"].default_value = emis
    return m

MATS = {k: mk_mat(k, h, e) for k, (h, e) in PALETTE.items()}

# ---- voxel 造型(整數格,1 格=0.18m;x 左右 y 前後 z 上,面向 +y)----
S = 0.18
VOX = []   # (mat, x, y, z)

def block(m, xs, ys, zs):
    ex = lambda v: list(v) if isinstance(v, range) else (v if isinstance(v, (list, tuple)) else [v])
    for x in ex(xs):
        for y in ex(ys):
            for z in ex(zs):
                VOX.append((m, x, y, z))

# 靴(各 2 格寬+前凸腳尖)
block("boots", [-2, -1, 1, 2], [0, 1], [0, 1])
block("boots", [-2, -1, 1, 2], [2], [0])
# 腿(各 2 格寬,中縫 1 格清楚可見;陶土補丁在前)
block("trouser", [-2, -1, 1, 2], [0, 1], range(2, 8))
block("patch", [-2, -1, 1, 2], [1], [4])
# 皮帶+腰包+燈籠(右腰)
block("belt", range(-2, 3), [0, 1], [8])
block("lantern", [3], [1], [8])   # 燈籠掛鉤位
block("lantern", [3], [1], [7])   # 燈籠本體
# 軀幹(皮革胸甲)+ 袖(橄欖)+ 手
block("jerkin", range(-2, 3), [0, 1], range(9, 13))
block("shirt", [3, -3], [0, 1], range(10, 13))
block("skin", [3, -3], [0, 1], [9])
# 領口
block("shirt", range(-1, 2), [0, 1], [13])
# 頭(5 寬 × 4 高,眼嘴嵌在前層)
head_cells = {(x, 1, 16) for x in (-2, 2)} | {(0, 1, 15)}
for x in range(-2, 3):
    for z in range(14, 18):
        for y in (0, 1):
            m = "eye" if (x, y, z) in head_cells else "skin"
            block(m, [x], [y], [z])
# 亂髮:頂蓋+後層+鬢角
block("hair", range(-2, 3), [0, 1], [18])
block("hair", range(-2, 3), [0], [17])
block("hair", [-2, 2], [0, 1], [16])
# 鐵盔推後:後半環+後簷
block("iron", range(-2, 3), [0], [17])
block("iron", [-2, 2], [0, 1], [17])
block("iron", range(-2, 3), [-1], [17])

# ---- 建網格(每材質一顆 joined 物件)----
def build(matname, cells):
    mesh = bpy.data.meshes.new("PB_" + matname)
    bm = bmesh.new()
    h = S / 2
    C = [(-h, -h, -h), (h, -h, -h), (-h, h, -h), (h, h, -h),
         (-h, -h, h), (h, -h, h), (-h, h, h), (h, h, h)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 6, 2), (1, 3, 7, 5), (0, 1, 5, 4), (2, 3, 7, 6)]
    for (x, y, z) in cells:
        cx, cy, cz = x * S, y * S, z * S
        vs = [bm.verts.new((cx + dx, cy + dy, cz + dz)) for (dx, dy, dz) in C]
        for f in F:
            bm.faces.new([vs[i] for i in f])
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(MATS[matname])
    o = bpy.data.objects.new("PB_" + matname, mesh)
    bpy.context.scene.collection.objects.link(o)
    return o

from collections import defaultdict
g = defaultdict(list)
for m, x, y, z in VOX:
    g[m].append((x, y, z))
for m, cells in g.items():
    build(m, cells)

# ---- 地面/燈光/相機 ----
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.01))
ground = bpy.context.active_object
gm = bpy.data.materials.new("PB_ground")
gm.use_nodes = True
gb = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
gb.inputs["Base Color"].default_value = (*lin("1E1C18"), 1.0)   # 暗土色——別讓地面爆白搶主體
gb.inputs["Roughness"].default_value = 1.0
if "Specular IOR Level" in gb.inputs:
    gb.inputs["Specular IOR Level"].default_value = 0.02
ground.data.materials.append(gm)

sun = bpy.data.objects.new("PB_sun", bpy.data.lights.new("PB_sun", "SUN"))
sun.data.energy = 1.6          # 別過曝——地面已爆過一次
sun.data.color = lin("FFD9A0")
sun.rotation_euler = (math.radians(50), 0, math.radians(-18))   # 右前上方——腿面吃到暖光,斜影掃左後
bpy.context.scene.collection.objects.link(sun)

fill = bpy.data.objects.new("PB_fill", bpy.data.lights.new("PB_fill", "AREA"))
fill.data.energy = 16
fill.data.color = lin("7A8CA0")
fill.data.size = 2.4
fill.location = (-2.6, -2.2, 2.2)
bpy.context.scene.collection.objects.link(fill)

fire = bpy.data.objects.new("PB_fire", bpy.data.lights.new("PB_fire", "POINT"))
fire.data.energy = 5
fire.data.color = lin("FFB055")
fire.data.shadow_soft_size = 0.1
fire.location = (3 * S + 0.08, S, 7.5 * S)
bpy.context.scene.collection.objects.link(fire)

cam = bpy.data.objects.new("PB_cam", bpy.data.cameras.new("PB_cam"))
cam.data.lens = 55
cam.location = (0.4, -6.5, 2.2)        # 全身高 19 格×0.18=3.4m——退到 6.5m 才裝得下
bpy.context.scene.collection.objects.link(cam)
tgt = bpy.data.objects.new("PB_tgt", None)
tgt.location = (0, 0, 1.65)            # 瞄角色中心略上(頭在上三分線)
bpy.context.scene.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO")
c.target = tgt

# ---- 渲染設定(EEVEE 優先,枚舉名跨版用 try)----
sc = bpy.context.scene
eng = sc.render.engine
for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = e
        break
    except TypeError:
        continue
sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 1080
sc.render.filepath = OUT
sc.world = bpy.data.worlds.new("PB_world") if sc.world is None else sc.world
bg = sc.world.node_tree.nodes.get("Background") if sc.world.node_tree else None
if bg:
    bg.inputs[0].default_value = (*lin("14130F"), 1.0)
    bg.inputs[1].default_value = 0.6

bpy.ops.render.render(write_still=True)
print("PB_DONE", OUT)
