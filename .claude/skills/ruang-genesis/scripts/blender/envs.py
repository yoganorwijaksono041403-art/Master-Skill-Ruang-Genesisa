"""RUANG GENESIS — Library lingkungan 3D realistis (Blender/Cycles), mengikuti referensi visual brand.

Setiap lingkungan: build(fmt) -> dict(stages=..., fg=collection, notes=...)
Satuan meter; karakter berdiri di z=0 pada posisi `stages`. Tinggi karakter dianggap 1,8 m.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import bpy

import envkit as K
import screens

TEX = Path(K.CACHE).parent / "screens"


def _tex(name, fn, *a, **kw):
    TEX.mkdir(parents=True, exist_ok=True)
    p = TEX / f"{name}.png"
    if not p.exists():
        fn(str(p), *a, **kw)
    return p


def _cam(fmt, loc, target, lens_v=24, lens_h=32, dof=None, fstop=4.0):
    lens = lens_v if fmt == "vertical" else lens_h
    return K.camera(loc, target, lens=lens, dof_dist=dof, fstop=fstop)


def city_blocks(coll, origin=(0, 40, 0), span=(160, 120), n=170, hmin=12, hmax=120, seed=3, clear_radius=0.0,
                gold=0.0, wmin=8, wmax=20, cell=None, terang=3.0):
    """Kota malam: gedung-gedung dengan jendela menyala acak. Semua gedung dalam satu mesh (cepat)."""
    rnd = random.Random(seed)
    mats = [K.mat_city_windows(f"city{seed}_{i}", seed=i * 3.1, density=rnd.uniform(0.18, 0.36), strength=terang,      # siang hari: terang kecil
                               cell=cell or (rnd.choice([0.9, 1.1, 1.3]), rnd.choice([1.7, 2.0])),
                               lit=(1.0, 0.70 + 0.1 * gold, 0.38), lit2=(0.7, 0.82, 1.0)) for i in range(5)]
    mats.append(K.mat_emit(f"beacon{seed}", (1, 0.1, 0.05), 40))
    items = []
    for i in range(n):
        x = origin[0] + rnd.uniform(-span[0] / 2, span[0] / 2)
        y = origin[1] + rnd.uniform(0, span[1])
        if clear_radius and abs(x - origin[0]) < clear_radius and y < origin[1] + 10:
            continue
        far = (y - origin[1]) / span[1]
        h = rnd.uniform(hmin, hmax) * (0.6 + 0.8 * far) * (1.6 if rnd.random() < 0.08 else 1.0)
        w, d = rnd.uniform(wmin, wmax), rnd.uniform(wmin, wmax)
        items.append((x, y, origin[2] + h / 2, w, d, h, i % 5))
        if rnd.random() < 0.2:
            items.append((x, y, origin[2] + h + 0.5, 0.8, 0.8, 0.8, 5))
    return K.boxes_mesh(f"city{seed}", items, mats, coll)


# ============================================================ 1. RUANG STRATEGI (markas elite)
def strategy_room(fmt):
    K.world_hdri("shanghai_bund", strength=0.25, rot_deg=40, bg_strength=0.6)
    room, fg, out = K.collection("ROOM"), K.collection("FG"), K.collection("OUTSIDE")
    W, D, H = (10.5 if fmt == "vertical" else 16.0), 14.0, 5.4
    Y0 = -6.0          # ruangan diperpanjang ke arah kamera (lantai, dinding, langit-langit menutup bingkai)
    floor = K.mat_pbr("floor", "marble_01", scale=3.0, tint=(0.09, 0.085, 0.08), rough_mult=0.55, bump=0.2)
    wood = K.mat_pbr("wood", "dark_wooden_planks", scale=2.0, tint=(0.35, 0.25, 0.18), rough_mult=0.7)
    gold = K.mat_gold()
    blackm = K.mat_basic("black_lacquer", (0.012, 0.012, 0.014), rough=0.15, coat=1.0)
    K.plane("floor", (0, Y0, 0), (W, D + 2 * abs(Y0)), floor, coll=room, uv_scale=(4, 4 * (D + 2 * abs(Y0)) / D))
    ceil = K.mat_pbr("ceil", "dark_wooden_planks", scale=2.0, tint=(0.12, 0.09, 0.07), rough_mult=0.8)
    K.plane("ceiling", (0, Y0, H), (W, D + 2 * abs(Y0)), ceil, rot=(math.pi, 0, 0), coll=room)
    for i in range(5):     # balok langit-langit (coffered) berlist emas + strip lampu
        y = -12 + i * 4.2
        K.box(f"beam{i}", (0, y, H - 0.2), (W, 0.35, 0.4), blackm, coll=room)
        K.box(f"beamled{i}", (0, y, H - 0.41), (W - 1, 0.06, 0.02), K.mat_emit("bl", (1.0, 0.66, 0.3), 12), coll=room)
    # dinding samping berpanel kayu + list emas + lampu LED hangat
    for s in (-1, 1):
        LD = D + 2 * abs(Y0)
        K.box(f"wall{s}", (s * W / 2, Y0, H / 2), (0.3, LD, H), wood, coll=room)
        for z in (0.9, H - 0.4):
            K.box(f"trim{s}{z}", (s * (W / 2 - 0.17), Y0, z), (0.04, LD, 0.06), gold, coll=room)
        K.box(f"led{s}", (s * (W / 2 - 0.2), Y0, H - 0.25), (0.05, LD, 0.04), K.mat_emit("led", (1.0, 0.62, 0.25), 25),
              coll=room)
        for k in range(4):     # pilar panel berlist emas
            y = -14 + k * 5.5
            K.box(f"pil{s}{k}", (s * (W / 2 - 0.3), y, H / 2), (0.3, 0.7, H), blackm, bevel=0.02, coll=room)
            K.box(f"pilg{s}{k}", (s * (W / 2 - 0.46), y, H / 2), (0.02, 0.08, H - 0.6), gold, coll=room)
        for k, y in enumerate((-4.6, 0.6)):   # layar dinding: peta & grafik
            img = _tex("map", screens.world_map) if k == 0 else _tex(f"chart{s}", screens.chart, up=s > 0, seed=4 + s,
                                                                         title="GLOBAL INDEX" if s > 0 else "RISK")
            K.box(f"scrframe{s}{k}", (s * (W / 2 - 0.2), y, 2.6), (0.08, 3.9, 2.3), blackm, coll=room)
            K.plane(f"scr{s}{k}", (s * (W / 2 - 0.25), y, 2.6), (3.7, 2.1), K.mat_image_emit(f"scr{s}{k}", img, 2.2),
                    rot=(math.pi / 2, 0, -s * math.pi / 2), coll=room)
    # dinding belakang: kaca setinggi ruangan menghadap kota malam, rangka emas
    glass = K.mat_glass("window", tint=(0.85, 0.9, 1.0))
    K.plane("window", (0, D / 2, H / 2), (W, H), glass, rot=(math.pi / 2, 0, 0), coll=room)
    for i in range(9):
        x = -W / 2 + i * W / 8
        K.box(f"mull{i}", (x, D / 2 - 0.05, H / 2), (0.12, 0.12, H), blackm, coll=room)
        K.box(f"mullg{i}", (x, D / 2 - 0.12, H / 2), (0.03, 0.03, H), gold, coll=room)
    K.box("transom", (0, D / 2 - 0.05, H * 0.72), (W, 0.12, 0.1), blackm, coll=room)
    city_blocks(out, origin=(0, D / 2 + 70, -90), span=(420, 380), n=320, hmin=40, hmax=200, gold=1)
    K.plane("ground_out", (0, D / 2 + 150, -60), (600, 300), K.mat_basic("gout", (0.01, 0.01, 0.012), 0.3), coll=out)
    # meja strategi: kayu hitam berlist emas, permukaan peta dunia bercahaya di bawah kaca
    tx, ty = 0.0, 1.6
    K.box("table_base", (tx, ty, 0.42), (5.2, 2.8, 0.84), blackm, bevel=0.03, coll=room)
    K.box("table_top", (tx, ty, 0.88), (5.6, 3.2, 0.08), blackm, bevel=0.02, coll=room)
    K.box("table_edge", (tx, ty, 0.885), (5.66, 3.26, 0.05), gold, coll=room)
    K.plane("table_map", (tx, ty, 0.93), (5.2, 2.8), K.mat_image_emit("tmap", _tex("map", screens.world_map), 3.0),
            coll=room)
    K.plane("table_glass", (tx, ty, 0.95), (5.3, 2.9), K.mat_basic("tglass", (0.02, 0.02, 0.02), 0.02, coat=1, spec=1.0,
                                                                     alpha=0.12), coll=room)
    # bidak catur emas di atas meja (simbol strategi)
    for i, (px, py, hh) in enumerate([(-1.5, 1.2, 0.34), (-0.6, 2.0, 0.26), (0.9, 1.0, 0.3), (1.7, 2.1, 0.22)]):
        K.cylinder(f"pc{i}", (px, py, 0.95 + hh / 2), 0.08, hh, gold, coll=room)
        K.sphere(f"pch{i}", (px, py, 0.97 + hh), 0.1, gold, coll=room)
    # kursi kulit di sisi meja (model CC0)
    try:
        ch = K.import_model("ArmChair_01", (tx - 3.4, ty + 0.4, 0), rot=(0, 0, math.radians(80)), scale=1.0, collection=room)
        K.duplicate_linked(ch, (tx + 3.4, ty + 0.4, 0), rot=(0, 0, math.radians(-80)), collection=room)
        K.duplicate_linked(ch, (tx, ty + 2.6, 0), rot=(0, 0, math.radians(180)), collection=room)
    except Exception as e:
        print("[env] chair skipped:", e)
    try:
        K.import_model("Chandelier_01", (tx, ty, H - 0.05), scale=0.024, collection=room)
    except Exception as e:
        print("[env] chandelier skipped:", e)
    # karpet panggung (gelap, list emas) — membumikan karakter & menahan pantulan jendela di lantai
    rugm = K.mat_pbr("st_rug", "dirty_carpet", scale=1.2, tint=(0.09, 0.06, 0.05), rough_mult=1.0)
    K.box("stage_rug", (0, -2.6, 0.006), (6.4, 4.6, 0.012), rugm, coll=room)
    K.box("stage_rug_trim", (0, -2.6, 0.004), (6.56, 4.76, 0.008), K.mat_gold("rugtrim", rough=0.35), coll=room)
    # lampu: spot di atas meja, cahaya kunci hangat ke area panggung, rim dingin dari kota
    K.light_spot("table_spot", (tx, ty, H - 0.3), (tx, ty, 0.9), 900, (1.0, 0.8, 0.55), angle=55, coll=room)
    K.light_area("key", (-3.5, -6.5, 4.2), 3.0, 600, (1.0, 0.82, 0.6), coll=room)
    K.look_at(bpy.data.objects["key"], (0, -1.5, 1.2))
    K.light_area("rim_city", (0, D / 2 - 1, 2.5), 10, 500, (0.55, 0.7, 1.0), rot=(math.radians(-90), 0, 0), coll=room)
    for i, x in enumerate((-5, 0, 5)):
        K.light_spot(f"down{i}", (x, -3.5, H - 0.1), (x, -3.5, 0), 220, (1.0, 0.75, 0.45), angle=35, coll=room)
    # lambang brand emas di dinding kiri atas
    K.plane("brand", (-W / 2 + 0.22, -0.7, 4.45), (3.2, 0.8), K.mat_image_emit("brand", _tex("brand", screens.wall_text,
             "RUANG GENESIS"), 1.6), rot=(math.pi / 2, 0, math.pi / 2), coll=room)
    K.box("front_wall", (0, -19.5, H / 2), (W, 0.3, H), wood, coll=room)
    K.fog(density=0.004, color=(0.9, 0.8, 0.65), size=(W, D + 2 * abs(Y0), H), loc=(0, Y0, H / 2), collection=room)
    # foreground: tanaman & sudut kursi dekat kamera (parallax)
    try:
        K.import_model("potted_plant_02", (-2.9, -7.4, 0), scale=2.4, collection=fg)
    except Exception as e:
        print("[env] plant skipped:", e)
    cam_y = -11.0 if fmt == "vertical" else -11.5
    _cam(fmt, (0.3, cam_y, 1.75), (0, 0.5, 1.6), lens_v=20, lens_h=26)
    bpy.context.scene.view_settings.exposure = 0.6
    K.compositor(bloom=0.7, vignette=0.3)
    return dict(stages={"center": (0, -2.2, 0), "left": (-2.2, -2.8, 0), "right": (2.2, -2.8, 0),
                        "table": (0, -0.4, 0)}, fg=fg,
                notes="Markas/ruang strategi elite: meja peta dunia bercahaya, kota malam di jendela.")



# ============================================================ helper bersama
def bookshelf(coll, x, y, w, h, depth=0.45, facing=1, seed=0, rot_z=0.0, gold_trim=True):
    """Rak buku tinggi penuh buku (warna kulit tua), list emas, lampu rak hangat — satu mesh (cepat)."""
    rnd = random.Random(seed)
    cols = [(0.28, 0.06, 0.05), (0.06, 0.12, 0.08), (0.05, 0.06, 0.14), (0.32, 0.2, 0.08), (0.12, 0.08, 0.05),
            (0.4, 0.3, 0.15), (0.02, 0.02, 0.02)]
    key = "shelf_mats"
    if key not in _CACHE:
        _CACHE[key] = [K.mat_basic("shelfwood", (0.05, 0.03, 0.02), rough=0.35, coat=0.4), K.mat_gold("shelfgold")] + \
            [K.mat_basic(f"book{i}", c, rough=0.55) for i, c in enumerate(cols)]
    mats = _CACHE[key]
    it = [(0, depth / 2, h / 2, w, 0.04, h, 0)]
    for sx in (-w / 2, w / 2):
        it.append((sx, 0, h / 2, 0.06, depth, h, 0))
    n_sh = max(3, int(h / 0.42))
    for k in range(n_sh + 1):
        z = k * h / n_sh
        it.append((0, 0, z, w, depth, 0.04, 0))
        if gold_trim:
            it.append((0, -depth / 2 - 0.006, z + 0.02, w, 0.012, 0.014, 1))
        if k == n_sh:
            break
        xx = -w / 2 + 0.06
        while xx < w / 2 - 0.1:
            bw = rnd.uniform(0.03, 0.07)
            bh = rnd.uniform(0.24, h / n_sh - 0.06)
            if rnd.random() < 0.06:
                xx += bw * 2
                continue
            dd = depth * rnd.uniform(0.65, 0.85)
            it.append((xx + bw / 2, depth / 2 - dd / 2 - 0.03, z + 0.02 + bh / 2, bw, dd, bh, 2 + rnd.randrange(len(cols))))
            xx += bw + 0.004
    o = K.boxes_mesh(f"bookshelf{seed}", it, mats, coll)
    o.location = (x, y, 0)
    o.rotation_euler = (0, 0, rot_z)
    # satu lampu rak hangat per rak (strip)
    l = K.light_area(f"shelflight{seed}", (0, 0, 0), w * 0.95, 40, (1.0, 0.72, 0.42), size_y=h * 0.9, coll=coll)
    l.parent = o
    l.location = (0, -depth - 0.25, h / 2)
    l.rotation_euler = (math.radians(-90), 0, 0)
    return o


_CACHE = {}


def column(coll, x, y, h, r, mat, cap_mat=None, flutes=20):
    """Pilar klasik (bergalur) dengan alas & kepala."""
    c = K.cylinder(f"col{x:.1f}_{y:.1f}", (x, y, h / 2), r, h, mat, verts=flutes * 2, coll=coll)
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for i, v in enumerate(c.data.vertices):   # galur: setiap vertex kedua masuk sedikit
        if i % 2:
            v.co.x *= 0.93
            v.co.y *= 0.93
    K.box(f"colb{x:.1f}_{y:.1f}", (x, y, 0.15), (r * 2.6, r * 2.6, 0.3), cap_mat or mat, bevel=0.03, coll=coll)
    K.box(f"colc{x:.1f}_{y:.1f}", (x, y, h - 0.12), (r * 2.6, r * 2.6, 0.24), cap_mat or mat, bevel=0.03, coll=coll)
    return c


def water_mat(name="water", color=(0.02, 0.05, 0.06), scale=8.0, strength=0.25):
    m = K.mat_basic(name, color, rough=0.03)
    nt = m.node_tree
    b = K._bsdf(m)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 6
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def starfield_world(density=0.9985, strength=8.0, nebula=(0.15, 0.08, 0.3)):
    nt = bpy.context.scene.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 420
    nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    stars = nt.nodes.new("ShaderNodeMath"); stars.operation = "LESS_THAN"; stars.inputs[1].default_value = 0.04
    nt.links.new(vor.outputs["Distance"], stars.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].color = (*nebula, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; sm.inputs[1].default_value = strength
    nt.links.new(stars.outputs[0], sm.inputs[0])
    add = nt.nodes.new("ShaderNodeMixRGB"); add.blend_type = "ADD"; add.inputs[0].default_value = 1
    cmb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(sm.outputs[0], cmb.inputs[i])
    nt.links.new(ramp.outputs["Color"], add.inputs[1])
    nt.links.new(cmb.outputs[0], add.inputs[2])
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(add.outputs[0], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])


# ============================================================ 2. PERPUSTAKAAN ELITE (edukasi / psikologi / sejarah)
def elite_library(fmt):
    K.world_color((0.005, 0.006, 0.01))
    room, fg = K.collection("ROOM"), K.collection("FG")
    W = 9.0 if fmt == "vertical" else 15.0
    D, H = 16.0, 7.5
    floor = K.mat_pbr("floor", "herringbone_parquet", scale=2.0, tint=(0.42, 0.3, 0.2), rough_mult=1.6)
    K.plane("floor", (0, -2, 0), (W, D + 8), floor, coll=room, uv_scale=(3, 4))
    K.plane("ceiling", (0, -2, H), (W, D + 8), K.mat_basic("ceil", (0.03, 0.02, 0.015), 0.6), rot=(math.pi, 0, 0), coll=room)
    rug = K.mat_pbr("rug", "dirty_carpet", scale=1.5, tint=(0.45, 0.08, 0.06), rough_mult=1.0)
    K.plane("rug", (0, -1.0, 0.005), (4.5, 7.0), rug, coll=room)
    # rak buku setinggi dinding di kedua sisi + dinding belakang
    for s in (-1, 1):
        for k in range(4):
            bookshelf(room, s * (W / 2 - 0.25), -9 + k * 3.2, 3.0, H - 0.6, seed=k * 2 + (s > 0),
                      rot_z=-s * math.pi / 2)
    for k, x in enumerate((-W / 2 + 1.6, W / 2 - 1.6)):
        bookshelf(room, x, D / 2 - 1.4, 2.8, H - 0.6, seed=20 + k)
    # jendela lengkung tinggi di tengah dinding belakang dengan cahaya bulan
    wall = K.mat_basic("wallplaster", (0.05, 0.035, 0.025), 0.7)
    K.box("backwall", (0, D / 2 - 0.9, H / 2), (W, 0.3, H), wall, coll=room)
    win = K.mat_emit("moonwin", (0.45, 0.6, 1.0), 1.6)
    K.box("window", (0, D / 2 - 1.04, 3.4), (2.4, 0.02, 4.6), win, coll=room)
    K.cylinder("window_arch", (0, D / 2 - 1.04, 5.7), 1.2, 0.02, win, rot=(math.pi / 2, 0, 0), coll=room)
    gold = K.mat_gold()
    for x in (-0.6, 0.6):
        K.box(f"winbar{x}", (x, D / 2 - 1.06, 3.6), (0.05, 0.03, 5.0), K.mat_basic("bar", (0.01, 0.01, 0.01), 0.4), coll=room)
    K.box("winbar_h", (0, D / 2 - 1.06, 3.2), (2.4, 0.03, 0.05), K.mat_basic("bar2", (0.01, 0.01, 0.01), 0.4), coll=room)
    K.light_area("moonlight", (0, D / 2 - 1.3, 4), 2.5, 120, (0.5, 0.65, 1.0), rot=(math.radians(-80), 0, 0), coll=room)
    # meja baca kayu + lampu meja hijau klasik + buku terbuka + globe
    desk = K.mat_basic("desk", (0.06, 0.03, 0.015), 0.3, coat=0.6)
    K.box("desk", (0, 1.4, 0.78), (2.6, 1.2, 0.08), desk, bevel=0.02, coll=room)
    for dx in (-1.15, 1.15):
        K.box(f"deskleg{dx}", (dx, 1.4, 0.39), (0.12, 1.0, 0.78), desk, coll=room)
    K.box("desk_edge", (0, 0.79, 0.78), (2.6, 0.02, 0.03), gold, coll=room)
    try:
        K.import_model("desk_lamp_arm_01", (0.8, 1.6, 0.82), scale=1.0, collection=room)
    except Exception as e:
        print("[env] lamp skipped", e)
    K.light_point("desklamp", (0.6, 1.4, 1.35), 60, (1.0, 0.7, 0.4), radius=0.08, coll=room)
    try:
        K.import_model("book_encyclopedia_set_01", (-0.8, 1.6, 0.82), scale=1.0, collection=room)
    except Exception as e:
        print("[env] books skipped", e)
    K.sphere("globe", (-1.0, 1.2, 1.1), 0.22, K.mat_image_emit("globe", _tex("map", screens.world_map), 0.5), coll=room)
    try:
        K.import_model("Chandelier_02", (0, -1.0, H - 0.05), scale=0.02, collection=room)
    except Exception as e:
        print("[env] chandelier skipped", e)
    K.light_point("chand", (0, -1.0, H - 1.4), 300, (1.0, 0.72, 0.42), radius=0.4, coll=room)
    for y in (-6, -2, 2):
        K.light_spot(f"spot{y}", (0, y, H - 0.1), (0, y, 0), 180, (1.0, 0.75, 0.48), angle=50, coll=room)
    K.light_area("key", (-2.5, -7.5, 3.5), 2.0, 250, (1.0, 0.8, 0.6), coll=room)
    K.look_at(bpy.data.objects["key"], (0, -2, 1.2))
    K.fog(density=0.006, color=(0.9, 0.82, 0.7), size=(W, D + 8, H), loc=(0, -2, H / 2), collection=room)
    try:
        K.import_model("ArmChair_01", (-2.0, -7.4, 0), rot=(0, 0, math.radians(30)), scale=1.1, collection=fg)
    except Exception as e:
        print("[env] fg chair skipped", e)
    _cam(fmt, (0.3, -10.0, 1.7), (0, 1.0, 2.0), lens_v=20, lens_h=26)
    bpy.context.scene.view_settings.exposure = 0.5
    K.compositor(bloom=0.6)
    return dict(stages={"center": (0, -2.0, 0), "left": (-1.8, -2.6, 0), "right": (1.8, -2.6, 0), "desk": (0, 0.3, 0)},
                fg=fg, notes="Perpustakaan elite: rak buku setinggi dinding, jendela lengkung cahaya bulan, meja baca.")


# ============================================================ 3. ROOFTOP KOTA (blue hour) — motivasi malam / ambisi
def city_rooftop(fmt):
    """Atap gedung tertinggi saat blue hour: langit biru-ungu senja, kota jauh DI BAWAH (bukan menutupi bingkai)."""
    K.world_sky(sun_elev=-1.2, sun_rot=0, strength=0.55, dust=1.5, air=1.2)
    roof, fg, out = K.collection("ROOF"), K.collection("FG"), K.collection("OUTSIDE")
    conc = K.mat_pbr("roof", "concrete_tiles", scale=1.5, tint=(0.32, 0.31, 0.3), rough_mult=0.9)
    K.plane("roof", (0, -2, 0), (30, 26), conc, coll=roof, uv_scale=(6, 5))
    gold, dark = K.mat_gold(), K.mat_basic("parapet", (0.05, 0.05, 0.055), 0.6)
    glass = K.mat_glass("rail", tint=(0.85, 0.9, 0.95))
    EDGE = 5.0
    K.box("parapet", (0, EDGE, 0.3), (30, 0.4, 0.6), dark, bevel=0.03, coll=roof)
    K.box("railglass", (0, EDGE, 0.95), (30, 0.03, 0.7), glass, coll=roof)
    K.box("railtop", (0, EDGE, 1.32), (30, 0.07, 0.05), gold, coll=roof)
    for x in range(-14, 15, 2):
        K.box(f"post{x}", (x, EDGE, 0.95), (0.05, 0.05, 0.75), gold, coll=roof)
    # area lounge: dek kayu + lampu taman hangat (tempat karakter berdiri/duduk)
    deck = K.mat_pbr("deck", "dark_wooden_planks", scale=1.0, tint=(0.5, 0.36, 0.25), rough_mult=1.0) \
        if (K.CACHE / "tex" / "dark_wooden_planks").exists() else K.mat_basic("deck", (0.16, 0.1, 0.06), 0.6)
    K.box("deck", (0, -0.5, 0.04), (7.5, 6.5, 0.08), deck, coll=roof)
    K.box("deckedge", (0, -3.75, 0.09), (7.5, 0.04, 0.02), K.mat_emit("deckled", (1.0, 0.68, 0.35), 8), coll=roof)
    for x in (-3.4, 3.4):
        K.cylinder(f"bollard{x}", (x, -3.4, 0.35), 0.07, 0.7, dark, coll=roof)
        K.sphere(f"bulb{x}", (x, -3.4, 0.72), 0.06, K.mat_emit(f"bulb{x}", (1.0, 0.7, 0.4), 30), coll=roof)
        K.light_point(f"bl{x}", (x, -3.4, 0.8), 25, (1.0, 0.7, 0.4), coll=roof)
    for i, (x, y) in enumerate(((-5.5, 2.5), (5.8, 2.0), (-6.5, -3.5))):
        try:
            K.import_model("potted_plant_02", (x, y, 0), rot=(0, 0, i * 1.3), scale=2.0, collection=roof)
        except Exception as e:
            print("[env] plant skipped", e)
    # kota: 180 m di bawah atap, mulai 60 m di depan — puncak gedung tetap di bawah garis mata
    city_blocks(out, origin=(0, 90, -90), span=(1400, 900), n=900, hmin=25, hmax=110, seed=7, wmin=16, wmax=34,
                cell=(2.4, 3.6))
    city_blocks(out, origin=(0, 700, -90), span=(2600, 900), n=420, hmin=80, hmax=230, seed=9, wmin=22, wmax=45,
                cell=(2.6, 3.8))
    K.plane("ground_out", (0, 800, -90), (4000, 2400), K.mat_basic("gout", (0.012, 0.012, 0.015), 0.4), coll=out)
    road = K.mat_emit("road", (1.0, 0.55, 0.22), 3.0)
    for i in range(10):
        K.box(f"road{i}", (0, 120 + i * 130, -89.9), (4000, 4.0, 0.1), road, coll=out)
    for i in range(6):
        K.box(f"aves{i}", (-700 + i * 280, 800, -89.9), (4.0, 2400, 0.1), road, coll=out)
    K.fog(density=0.0004, color=(0.55, 0.6, 0.85), size=(4000, 2600, 3000), loc=(0, 1300, 1400), collection=out)
    # cahaya: key hangat dari lampu taman, rim dingin dari langit
    K.light_area("key", (-3.5, -6.5, 3.2), 2.5, 260, (1.0, 0.78, 0.55), coll=roof)
    K.look_at(bpy.data.objects["key"], (0, -1, 1.2))
    K.light_area("rim", (2.5, 4.0, 3.0), 4, 220, (0.55, 0.65, 1.0), coll=roof)
    K.look_at(bpy.data.objects["rim"], (0, -1, 1.3))
    _cam(fmt, (0.4, -9.0, 1.55), (0, 0, 1.25), lens_v=22, lens_h=28)
    bpy.context.scene.view_settings.exposure = 0.5
    K.compositor(bloom=0.7)
    return dict(stages={"center": (0, -1.2, 0.08), "left": (-2.0, -1.6, 0.08), "right": (2.0, -1.6, 0.08),
                        "edge": (0, 4.3, 0)},
                fg=fg, notes="Atap gedung saat blue hour: dek lounge berlampu hangat, pagar kaca list emas, kota jauh di bawah.")


# ============================================================ 4. PUNCAK GUNUNG SENJA (motivasi)
def mountain_peak(fmt):
    """Puncak berbatu di atas lautan awan, matahari terbenam di depan, punggung gunung berlapis (perspektif udara)."""
    K.world_sky(sun_elev=7.5, sun_rot=0.08, strength=0.4, dust=3.0, air=1.6)
    land, fg = K.collection("LAND"), K.collection("FG")
    rock = K.mat_pbr("rock", "rock_face", scale=1.0, tint=(0.3, 0.27, 0.25), rough_mult=1.0)
    # dataran puncak: datar di tengah, tepi melandai lembut lalu jatuh
    K.terrain("summit", size=60, res=180, height=0.6, noise_scale=4.0, loc=(0, 0, 0), mat=rock, coll=land, seed=2,
              flatten_center=1.0, flat_radius=3.0)
    sm = bpy.data.objects["summit"]
    for v in sm.data.vertices:
        r = math.hypot(v.co.x * 0.8, v.co.y)
        if r > 4.5:
            v.co.z -= (r - 4.5) ** 1.7 * 0.35
    # punggung gunung berlapis — makin jauh makin pucat & ungu (perspektif udara)
    # tinggi dihitung dari sudut pandang: puncak tiap lapisan ~6°–11° di atas garis mata
    # warna perspektif udara dikontrol per lapisan (gaya matte painting film animasi): makin jauh makin pucat
    layers = [(550, 6.0, (0.11, 0.055, 0.06)), (1100, 8.0, (0.22, 0.11, 0.12)),
              (2000, 9.5, (0.4, 0.22, 0.22)), (3400, 10.5, (0.62, 0.38, 0.34))]
    for i, (y, ang, col) in enumerate(layers):
        m = K.mat_basic(f"rng{i}", col, rough=0.9, emission=col, estr=0.55 + 0.25 * i)
        K.ridge(f"ridge{i}", y, x_span=(-1.6 * y, 1.6 * y), base_z=-60, height=y * math.tan(math.radians(ang)) + 60,
                seed=11 + i * 5, n=600, depth=40 + i * 40, mat=m, coll=land, peaks=14 + i * 2)
    # lautan awan lembut di antara lapisan
    cloud = K.mat_basic("cloudsea", (1.0, 0.82, 0.74), rough=1.0, emission=(1.0, 0.66, 0.52), estr=0.35)
    cb = K._bsdf(cloud)
    cb.inputs["Subsurface Weight"].default_value = 0.4
    K.terrain("clouds", size=14000, res=260, height=22, noise_scale=0.12, loc=(0, 4000, -40), mat=cloud, coll=land, seed=4)
    K.light_sun((82.5, 0, 175), energy=3.0, color=(1.0, 0.6, 0.32), angle=2)
    K.light_area("fill", (-3, -8, 3), 5, 400, (1.0, 0.72, 0.5), coll=land)
    K.look_at(bpy.data.objects["fill"], (0, 0, 1.0))
    K.fog(density=0.00006, color=(1.0, 0.7, 0.55), size=(6000, 4000, 3000), loc=(0, 1900, 1400), collection=land)
    for i, (x, y, sc, rz) in enumerate(((-3.6, -5.5, 2.0, 0.3), (3.9, -4.0, 1.6, 2.1), (-5.5, 1.5, 2.6, 1.0))):
        try:
            K.import_model("rock_moss_set_01", (x, y, -0.35), rot=(0, 0, rz), scale=sc, collection=fg if i == 0 else land)
        except Exception as e:
            print("[env] rock skipped", e)
    _cam(fmt, (0.3, -9.5, 1.45), (0, 0, 1.55), lens_v=24, lens_h=30)
    bpy.context.scene.view_settings.exposure = -0.45
    K.compositor(bloom=0.5)
    return dict(stages={"center": (0, 0, 0), "left": (-1.5, -0.6, 0), "right": (1.5, -0.6, 0)}, fg=fg,
                notes="Puncak gunung senja di atas lautan awan, punggung gunung berlapis, matahari di depan (rim light).")


# ============================================================ 5. RUANG TRADING (finansial / investasi)
def trading_room(fmt):
    K.world_color((0.01, 0.012, 0.016))
    room, fg = K.collection("ROOM"), K.collection("FG")
    W = 10.0 if fmt == "vertical" else 16.0
    D, H, Y0 = 9.0, 4.4, -6.0
    L = D / 2 - Y0
    floor = K.mat_pbr("floor", "marble_01", scale=3.0, tint=(0.07, 0.07, 0.075), rough_mult=0.7, bump=0.1)
    K.plane("floor", (0, (D / 2 + Y0) / 2, 0), (W, L), floor, coll=room, uv_scale=(4, 4 * L / W))
    K.plane("ceiling", (0, (D / 2 + Y0) / 2, H), (W, L), K.mat_basic("ceil", (0.03, 0.03, 0.035), 0.6),
            rot=(math.pi, 0, 0), coll=room)
    blackm = K.mat_basic("black", (0.012, 0.012, 0.014), rough=0.3, coat=0.5)
    wallm = K.mat_pbr("wallp", "dark_wood", scale=1.5, tint=(0.25, 0.2, 0.17), rough_mult=0.7) \
        if (K.CACHE / "tex" / "dark_wood").exists() else K.mat_basic("wallp", (0.05, 0.04, 0.035), 0.45)
    gold = K.mat_gold()
    K.box("backwall", (0, D / 2 + 0.15, H / 2), (W, 0.3, H), blackm, coll=room)
    K.box("frontwall", (0, Y0 - 0.15, H / 2), (W, 0.3, H), wallm, coll=room)
    for s in (-1, 1):
        K.box(f"wall{s}", (s * W / 2, (D / 2 + Y0) / 2, H / 2), (0.3, L, H), wallm, coll=room)
        K.box(f"wtrim{s}", (s * (W / 2 - 0.16), (D / 2 + Y0) / 2, 2.6), (0.02, L, 0.03), gold, coll=room)
        K.box(f"wled{s}", (s * (W / 2 - 0.17), (D / 2 + Y0) / 2, 0.08), (0.03, L, 0.03),
              K.mat_emit(f"wl{s}", (1.0, 0.66, 0.3), 10), coll=room)
    # video wall besar 3 x 5 rapat
    cols_, rows_ = 5, 3
    mw = (W - 1.4) / cols_
    mh = 0.95
    names = ["IHSG", "NASDAQ", "EMAS", "BTC", "USD/IDR", "S&P 500", "MINYAK", "NIKKEI"]
    for r_ in range(rows_):
        for c_ in range(cols_):
            x = -W / 2 + 0.7 + mw * (c_ + 0.5)
            z = 1.05 + r_ * (mh + 0.06)
            img = _tex(f"trade{r_}{c_}", screens.chart, up=(r_ + c_) % 3 != 1, seed=r_ * 7 + c_,
                       title=names[(r_ * 5 + c_) % 8])
            K.box(f"mon{r_}{c_}", (x, D / 2 - 0.05, z), (mw - 0.02, 0.08, mh), blackm, coll=room)
            K.plane(f"monscr{r_}{c_}", (x, D / 2 - 0.1, z), (mw - 0.07, mh - 0.06), K.mat_image_emit(f"ms{r_}{c_}", img, 1.1),
                    rot=(math.pi / 2, 0, 0), coll=room)
    K.box("wallframe", (0, D / 2 - 0.12, 1.05 + 1.5 * (mh + 0.06) - 0.5 * (mh + 0.06) - mh / 2 - 0.05 + 0.0),
          (W - 1.3, 0.04, 0.03), gold, coll=room)
    # meja trader dengan monitor ganda
    desk = K.mat_pbr("desk", "dark_wood", scale=1.0, tint=(0.3, 0.22, 0.17), rough_mult=0.6) \
        if (K.CACHE / "tex" / "dark_wood").exists() else K.mat_basic("desk", (0.04, 0.03, 0.025), 0.3, coat=0.6)
    for i, x in enumerate((-2.7, 0.0, 2.7) if fmt != "vertical" else (-2.6, 2.6)):
        y = 2.0
        K.box(f"tdesk{i}", (x, y, 0.75), (2.3, 0.85, 0.06), desk, bevel=0.02, coll=room)
        K.box(f"tdeskb{i}", (x, y + 0.2, 0.37), (2.1, 0.45, 0.72), blackm, coll=room)
        K.box(f"tdeske{i}", (x, y - 0.43, 0.75), (2.3, 0.02, 0.02), gold, coll=room)
        for j, dx in enumerate((-0.55, 0.55)):
            img = _tex(f"desk{i}{j}", screens.chart, up=(i + j) % 2 == 0, seed=30 + i * 3 + j, title="PORTOFOLIO")
            K.box(f"dm{i}{j}", (x + dx, y + 0.25, 1.13), (1.0, 0.04, 0.58), blackm, rot=(math.radians(-8), 0, 0), coll=room)
            K.plane(f"dms{i}{j}", (x + dx, y + 0.22, 1.13), (0.95, 0.53), K.mat_image_emit(f"dms{i}{j}", img, 1.0),
                    rot=(math.radians(82), 0, 0), coll=room)
            K.cylinder(f"dmst{i}{j}", (x + dx, y + 0.3, 0.92), 0.02, 0.3, blackm, coll=room)
    # panel lampu langit-langit (grid) + cahaya
    pm = K.mat_emit("ceilpanel", (1.0, 0.9, 0.78), 1.4)
    for yy in (-3.5, -0.5, 2.5):
        for xx in ((-2.5, 2.5) if fmt == "vertical" else (-4.5, 0, 4.5)):
            K.box(f"cp{xx}_{yy}", (xx, yy, H - 0.02), (1.6, 0.6, 0.02), pm, coll=room)
    K.light_area("ceil_soft", (0, -0.5, H - 0.1), W * 0.7, 500, (1.0, 0.9, 0.78), size_y=7, coll=room)
    K.light_area("key", (-3, -5, 3.0), 2.5, 220, (1.0, 0.82, 0.62), coll=room)
    K.look_at(bpy.data.objects["key"], (0, -1.5, 1.2))
    K.light_area("screenglow", (0, D / 2 - 0.9, 2.2), W - 2, 200, (0.55, 0.85, 0.8), size_y=2.5,
                 rot=(math.radians(-90), 0, 0), coll=room)
    K.fog(density=0.004, color=(0.85, 0.88, 0.92), size=(W - 0.4, L - 0.4, H - 0.2), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _cam(fmt, (0.3, -5.6, 1.65), (0, 2.0, 1.55), lens_v=19, lens_h=24)
    bpy.context.scene.view_settings.exposure = 0.3
    K.compositor(bloom=0.6)
    return dict(stages={"center": (0, -1.0, 0), "left": (-2.0, -1.5, 0), "right": (2.0, -1.5, 0)}, fg=fg,
                notes="Ruang trading: video wall grafik pasar 3x5, meja trader kayu gelap list emas, lampu panel lembut.")


ENVS = {"strategy_room": strategy_room, "elite_library": elite_library, "city_rooftop": city_rooftop,
        "mountain_peak": mountain_peak, "trading_room": trading_room}
