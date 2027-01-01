"""RUANG GENESIS — lingkungan gelombang A: drama kehidupan pasangan & keluarga (Sang Don & Laras).

Ruangan dibuat LEBIH KECIL & PENUH PERABOT (hangat, terasa dihuni) dibanding interior generasi awal.
Semua model & tekstur: Poly Haven (CC0), diunduh otomatis & disimpan di assets/cache/polyhaven.
Variasi waktu/cuaca: shot.env_variant (envkit.apply_variant) — jendela & lampu ikut berubah suasana.

kamar_tidur, dapur_makan, ruang_keluarga, teras_rumah, kafe_kencan, taman_kota
"""
from __future__ import annotations

import math
import random

import bpy

import envkit as K
from envs2 import _key, _room
from envs3 import _dup, _finish, _fit


def _window(name, x, y, z, w, h, coll, axis="y", sky=(0.75, 0.85, 1.0), strength=2.2, frame_col=(0.92, 0.9, 0.86)):
    """Jendela bercahaya (langit) berbingkai + tirai; axis='y' di dinding belakang, 'x' di dinding samping."""
    glow = K.mat_emit(f"{name}_sky", sky, strength)
    frame = K.mat_basic(f"{name}_frame", frame_col, 0.5)
    if axis == "y":
        K.box(f"{name}_glass", (x, y, z), (w, 0.04, h), glow, coll=coll)
        for dx in (-w / 2, 0, w / 2):
            K.box(f"{name}_mv{dx}", (x + dx, y - 0.04, z), (0.07, 0.08, h + 0.1), frame, coll=coll)
        for dz in (-h / 2, h / 2):
            K.box(f"{name}_mh{dz}", (x, y - 0.04, z + dz), (w + 0.1, 0.08, 0.07), frame, coll=coll)
    else:
        K.box(f"{name}_glass", (x, y, z), (0.04, w, h), glow, coll=coll)
        for dy in (-w / 2, 0, w / 2):
            K.box(f"{name}_mv{dy}", (x - 0.04 * math.copysign(1, x), y + dy, z), (0.08, 0.07, h + 0.1), frame, coll=coll)


def _curtains(name, x, y, z, w, h, col, coll, axis="y"):
    cm = K.mat_basic(f"{name}_cloth", col, 0.95)
    for s in (-1, 1):
        if axis == "y":
            K.box(f"{name}_{s}", (x + s * (w / 2 + 0.25), y - 0.12, z), (0.5, 0.06, h + 0.5), cm, coll=coll)
        else:
            K.box(f"{name}_{s}", (x - 0.12 * math.copysign(1, x), y + s * (w / 2 + 0.25), z), (0.06, 0.5, h + 0.5), cm, coll=coll)


def _frames(prefix, positions, coll, wall_y):
    for i, (x, z, w, h) in enumerate(positions):
        K.box(f"{prefix}{i}", (x, wall_y - 0.03, z), (w, 0.03, h), K.mat_basic(f"{prefix}m{i}", (0.12, 0.09, 0.07), 0.5), coll=coll)
        K.box(f"{prefix}p{i}", (x, wall_y - 0.05, z), (w - 0.08, 0.02, h - 0.08),
              K.mat_basic(f"{prefix}pc{i}", (0.55 - i * 0.08, 0.45, 0.38 + i * 0.05), 0.6), coll=coll)


# ============================================================ A1. KAMAR TIDUR
def kamar_tidur(fmt):
    """Kamar tidur pasangan yang hangat: ranjang berselimut & bantal, nakas & lampu tidur, lemari, cermin, jendela bertirai."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=0.5, rot_deg=40, bg_strength=1.0)
    room, fg = K.collection("BED"), K.collection("FG")
    W = 5.2 if fmt == "vertical" else 8.0
    D, H, Y0 = 4.6, 2.8, -4.6
    floor = K.mat_pbr("bfloor", "wood_floor_worn", scale=1.0, tint=(0.8, 0.7, 0.6))
    wall = K.mat_pbr("bwall", "painted_plaster_wall", scale=1.0, tint=(0.86, 0.8, 0.74))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("bceil", (0.9, 0.88, 0.85), 0.9))
    back = D / 2
    # ranjang: rangka kayu + kasur + selimut + bantal (dibangun agar proporsinya pas dengan karakter)
    wood = K.mat_pbr("bwood", "dark_wood", scale=1.0)
    K.box("bed_frame", (0, back - 1.1, 0.22), (1.9, 2.1, 0.44), wood, bevel=0.03, coll=room)
    K.box("headboard", (0, back - 0.08, 0.85), (2.0, 0.12, 1.1), wood, bevel=0.04, coll=room)
    K.box("mattress", (0, back - 1.1, 0.53), (1.8, 2.0, 0.2), K.mat_basic("sheet", (0.93, 0.92, 0.9), 0.9), bevel=0.06, coll=room)
    K.box("duvet", (0, back - 1.35, 0.66), (1.86, 1.5, 0.1), K.mat_basic("duvet", (0.48, 0.12, 0.16), 0.9), bevel=0.05, coll=room)
    for s in (-1, 1):
        K.box(f"pillow{s}", (s * 0.45, back - 0.35, 0.72), (0.7, 0.42, 0.16), K.mat_basic(f"pil{s}", (0.95, 0.93, 0.9), 0.95),
              bevel=0.07, coll=room)
        ns = _fit("ClassicNightstand_01", (s * 1.35, back - 0.35, 0), room, height=0.6)
        K.light_point(f"bedlamp{s}", (s * 1.35, back - 0.35, 0.95), 35, (1.0, 0.72, 0.42), radius=0.12, coll=room)
        K.sphere(f"lampshade{s}", (s * 1.35, back - 0.35, 0.82), 0.14, K.mat_emit(f"shade{s}", (1.0, 0.8, 0.55), 3.0), coll=room)
    _fit("throw_pillows_01", (0.2, back - 0.7, 0.7), room, size=0.6)
    _fit("modern_wooden_cabinet", (-W / 2 + 0.45, back - 0.35, 0), room, size=1.1)          # lemari di sudut belakang
    _fit("ornate_mirror_01", (W / 2 - 0.05, -0.4, 1.4), room, height=1.1, rot=(0, 0, -math.pi / 2))
    _window("bwin", W / 2 - 0.02, 0.9, 1.55, 1.2, 1.2, room, axis="x")
    _curtains("bcur", W / 2 - 0.02, 0.9, 1.4, 1.2, 1.5, (0.62, 0.5, 0.42), room, axis="x")
    _frames("bfr", [(-0.0, 2.05, 0.9, 0.6)], room, back)
    K.plane("brug", (0, back - 2.4, 0.005), (2.4, 1.6), K.mat_pbr("brugm", "dirty_carpet", scale=1.0, tint=(0.6, 0.5, 0.42)), coll=room)
    _fit("potted_plant_02", (-W / 2 + 0.45, back - 0.4, 0), room, height=1.0)
    K.light_area("bwin_l", (W / 2 - 0.3, 0.9, 1.6), 1.2, 120, (0.9, 0.92, 1.0), rot=(0, math.radians(-90), 0), coll=room)
    K.light_point("bceil_l", (0, -0.5, H - 0.35), 25, (1.0, 0.85, 0.65), radius=0.3, coll=room)
    _key((-2.0, -3.5, 2.2), (0, -0.6, 1.2), size=1.6, energy=90, color=(1.0, 0.85, 0.7), coll=room)
    K.fog(density=0.004, color=(1.0, 0.9, 0.78), size=(W - 0.2, D - Y0 - 0.2, H - 0.1), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.2, -4.2, 1.5), (0, 0.8, 1.1), exposure=0.1, bloom=0.35)
    return dict(stages={"center": (0, -0.9, 0), "left": (-1.2, -1.1, 0), "right": (1.2, -1.1, 0), "bed": (0.6, back - 2.3, 0)},
                fg=fg, notes="Kamar tidur pasangan yang hangat: ranjang berselimut merah anggur, nakas & lampu tidur, "
                             "lemari, cermin, jendela bertirai.")


# ============================================================ A2. DAPUR & RUANG MAKAN
def dapur_makan(fmt):
    """Dapur rumah dengan meja makan: kabinet & meja dapur, kompor, ketel, rak, meja makan 4 kursi, lampu gantung."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=0.6, rot_deg=120, bg_strength=1.0)
    room, fg = K.collection("KITCHEN"), K.collection("FG")
    W = 5.6 if fmt == "vertical" else 8.5
    D, H, Y0 = 5.0, 2.8, -4.6
    floor = K.mat_pbr("kfloor", "terracotta_floor_tiles", scale=1.0, tint=(0.85, 0.75, 0.65))
    wall = K.mat_pbr("kwall", "white_plaster_rough_01", scale=1.0, tint=(0.92, 0.88, 0.8))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("kceil", (0.92, 0.9, 0.87), 0.9))
    back = D / 2
    cab = K.mat_basic("kcab", (0.42, 0.52, 0.46), 0.55)          # kabinet hijau sage
    top = K.mat_pbr("ktop", "marble_01", scale=0.6, tint=(0.95, 0.94, 0.92))
    K.box("counter", (0, back - 0.32, 0.45), (W - 0.4, 0.62, 0.9), cab, bevel=0.02, coll=room)
    K.box("countertop", (0, back - 0.32, 0.92), (W - 0.36, 0.66, 0.05), top, coll=room)
    for i in range(int((W - 0.6) / 0.6)):                          # pintu kabinet & gagang
        x = -W / 2 + 0.5 + i * 0.6
        K.box(f"door{i}", (x, back - 0.64, 0.45), (0.55, 0.02, 0.8), K.mat_basic("kdoor", (0.46, 0.56, 0.5), 0.5), coll=room)
        K.box(f"handle{i}", (x + 0.2, back - 0.66, 0.7), (0.02, 0.02, 0.14), K.mat_gold("khandle", 0.3), coll=room)
    K.box("upper_cab", (-W / 4, back - 0.18, 2.1), (W / 2 - 0.3, 0.36, 0.7), cab, coll=room)
    K.box("backsplash", (0, back - 0.02, 1.25), (W - 0.4, 0.02, 0.6), K.mat_pbr("ksplash", "long_white_tiles", scale=2.0), coll=room)
    _fit("electric_stove", (W / 4, back - 0.35, 0.95), room, size=0.6)
    _fit("vintage_electric_kettle", (W / 4 - 0.15, back - 0.3, 1.0), room, height=0.25)
    _fit("pot_enamel_01", (-W / 4, back - 0.35, 0.95), room, height=0.2)
    _window("kwin", 0.2, back - 0.01, 1.75, 1.1, 0.8, room)
    _fit("dining_table", (0, 0.6, 0), room, size=1.6)
    chair = _fit("dining_chair_02", (-0.95, 0.6, 0), room, height=0.95, rot=(0, 0, -math.pi / 2))
    _dup(chair, (0.95, 0.6, 0), room, rot=(0, 0, math.pi / 2))
    _fit("ceramic_vase_02", (0, 0.6, 0.78), room, height=0.3)
    _fit("modern_ceiling_lamp_01", (0, 0.6, H - 0.05), room, height=0.6)
    K.light_point("kpend", (0, 0.6, 1.9), 120, (1.0, 0.8, 0.55), radius=0.2, coll=room)
    _fit("potted_plant_04", (-W / 2 + 0.45, 0.0, 0), room, height=1.1)
    K.light_area("kwin_l", (0.2, back - 0.4, 1.8), 1.0, 90, (0.9, 0.93, 1.0), rot=(math.radians(90), 0, 0), coll=room)
    _key((-2.0, -3.6, 2.2), (0, 0, 1.1), size=1.8, energy=110, color=(1.0, 0.88, 0.72), coll=room)
    K.fog(density=0.003, color=(1.0, 0.92, 0.8), size=(W - 0.2, D - Y0 - 0.2, H - 0.1), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.25, -4.2, 1.55), (0, 1.0, 1.1), exposure=0.15, bloom=0.3)
    return dict(stages={"center": (0, -0.9, 0), "left": (-1.3, -1.0, 0), "right": (1.3, -1.0, 0), "table": (0, 0.0, 0)},
                fg=fg, notes="Dapur rumah & meja makan: kabinet hijau sage, meja marmer, kompor, ketel, meja makan, lampu gantung.")


# ============================================================ A3. RUANG KELUARGA HANGAT
def ruang_keluarga(fmt):
    """Ruang keluarga kecil yang hangat: sofa berbantal, meja kopi, TV di bufet, rak buku, lampu lantai, foto keluarga."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=0.5, rot_deg=200, bg_strength=1.0)
    room, fg = K.collection("FAM"), K.collection("FG")
    W = 5.4 if fmt == "vertical" else 8.4
    D, H, Y0 = 4.8, 2.8, -4.6
    floor = K.mat_pbr("ffloor", "herringbone_parquet", scale=1.0, tint=(0.85, 0.75, 0.62))
    wall = K.mat_pbr("fwall", "painted_plaster_wall", scale=1.0, tint=(0.82, 0.76, 0.66))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("fceil", (0.9, 0.88, 0.84), 0.9))
    back = D / 2
    _fit("Sofa_01", (0, back - 0.55, 0), room, size=2.3, rot=(0, 0, math.pi))
    _fit("throw_pillows_01", (-0.5, back - 0.5, 0.45), room, size=0.55)
    _fit("CoffeeTable_01", (0, back - 1.65, 0), room, size=1.1)
    _fit("decorative_book_set_01", (0.15, back - 1.65, 0.42), room, size=0.35)
    K.plane("frug", (0, back - 1.5, 0.005), (2.8, 1.9), K.mat_pbr("frugm", "dirty_carpet", scale=1.0, tint=(0.56, 0.3, 0.22)), coll=room)
    _fit("wooden_bookshelf_worn", (-W / 2 + 0.3, 0.3, 0), room, height=1.9, rot=(0, 0, math.pi / 2))
    _fit("Television_01", (W / 2 - 0.35, 0.2, 0.62), room, size=1.0, rot=(0, 0, -math.pi / 2))
    K.box("buffet", (W / 2 - 0.3, 0.2, 0.3), (0.5, 1.6, 0.6), K.mat_pbr("fwood", "dark_wood", scale=1.0), coll=room)
    _fit("potted_plant_01", (W / 2 - 0.45, back - 0.45, 0), room, height=1.2)
    _frames("ffr", [(-0.9, 1.75, 0.55, 0.42), (0.0, 1.9, 0.7, 0.5), (0.9, 1.75, 0.55, 0.42)], room, back)
    _fit("wall_clock", (-W / 2 + 0.03, -0.9, 2.0), room, size=0.35, rot=(math.pi / 2, 0, math.pi / 2))
    K.cylinder("floorlamp_pole", (-1.6, back - 0.5, 0.75), 0.02, 1.5, K.mat_basic("flp", (0.1, 0.1, 0.1), 0.4), verts=8, coll=room)
    K.cylinder("floorlamp_shade", (-1.6, back - 0.5, 1.55), 0.2, 0.3, K.mat_emit("fls", (1.0, 0.82, 0.58), 2.5), verts=24, coll=room)
    K.light_point("floorlamp", (-1.6, back - 0.5, 1.45), 60, (1.0, 0.72, 0.42), radius=0.15, coll=room)
    _window("fwin", W / 2 - 0.02, -1.4, 1.55, 1.0, 1.2, room, axis="x")
    K.light_area("fwin_l", (W / 2 - 0.3, -1.4, 1.6), 1.0, 90, (0.95, 0.9, 0.85), rot=(0, math.radians(-90), 0), coll=room)
    _key((-2.0, -3.6, 2.2), (0, 0, 1.1), size=1.8, energy=100, color=(1.0, 0.85, 0.7), coll=room)
    K.fog(density=0.004, color=(1.0, 0.9, 0.78), size=(W - 0.2, D - Y0 - 0.2, H - 0.1), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.2, -4.2, 1.5), (0, 1.0, 1.1), exposure=0.1, bloom=0.35)
    return dict(stages={"center": (0, -0.9, 0), "left": (-1.2, -1.0, 0), "right": (1.2, -1.0, 0), "sofa": (0, back - 1.0, 0)},
                fg=fg, notes="Ruang keluarga kecil yang hangat: sofa berbantal, meja kopi, rak buku, TV, foto keluarga, lampu lantai.")


# ============================================================ A4. TERAS RUMAH
def teras_rumah(fmt):
    """Rumah sederhana tampak depan: teras bertiang, pintu & jendela bercahaya, atap genteng, bangku, pot tanaman, pagar."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=1.0, rot_deg=150, res="2k")
    land, fg = K.collection("HOUSE"), K.collection("FG")
    K.terrain("yard", size=200, res=80, height=0.15, noise_scale=0.8, mat=K.mat_pbr("tgrass", "grass_path_2", scale=3.0,
              tint=(0.45, 0.58, 0.3)), coll=land, seed=4, flatten_center=1.0, flat_radius=20)
    wall = K.mat_pbr("twall", "white_plaster_02", scale=1.0, tint=(0.95, 0.9, 0.8))
    Y = 6.0                                                         # muka rumah
    K.box("house", (0, Y + 3.5, 1.6), (9.0, 7.0, 3.2), wall, coll=land)
    roof = K.mat_pbr("troof", "clay_roof_tiles", scale=0.5, tint=(0.75, 0.42, 0.3))
    for s in (-1, 1):                                               # atap pelana
        K.box(f"roof{s}", (0, Y + 3.5 + s * 1.9, 4.1), (10.0, 4.3, 0.16), roof, rot=(s * math.radians(28), 0, 0), coll=land)
    K.box("terrace_floor", (0, Y - 1.0, 0.12), (8.0, 2.4, 0.24), K.mat_pbr("tfl", "terracotta_floor_tiles", scale=1.0), coll=land)
    K.box("terrace_roof", (0, Y - 1.0, 2.9), (8.4, 2.6, 0.12), roof, rot=(math.radians(-8), 0, 0), coll=land)
    for x in (-3.6, 3.6):
        K.cylinder(f"pillar{x}", (x, Y - 2.0, 1.45), 0.12, 2.9, K.mat_basic("tpil", (0.95, 0.93, 0.88), 0.6), verts=16, coll=land)
    K.box("door", (0, Y - 0.01, 1.05), (1.0, 0.06, 2.1), K.mat_pbr("tdoor", "dark_wooden_planks", scale=1.0), coll=land)
    K.sphere("knob", (0.38, Y - 0.06, 1.0), 0.04, K.mat_gold("tknob", 0.3), coll=land)
    for x in (-2.4, 2.4):
        K.box(f"twin{x}", (x, Y - 0.01, 1.5), (1.3, 0.05, 1.0), K.mat_emit("twin_glow", (1.0, 0.85, 0.6), 1.6), coll=land)
        K.box(f"twinf{x}", (x, Y - 0.04, 1.5), (1.4, 0.04, 0.08), K.mat_basic("twf", (0.95, 0.95, 0.95), 0.5), coll=land)
    K.light_point("porch", (0, Y - 1.0, 2.6), 90, (1.0, 0.8, 0.55), radius=0.15, coll=land)
    _fit("painted_wooden_bench", (-2.2, Y - 1.2, 0.24), land, size=1.5)
    _fit("planter_box_01", (-3.0, -1.6, 0), fg, size=1.2)
    for k, x in enumerate((-3.6, 3.6)):
        _fit("planter_pot_clay", (x + 0.5, Y - 2.4, 0), land, height=0.55)
    _fit("potted_plant_02", (1.6, Y - 1.2, 0.24), land, height=1.0)
    fence = K.mat_basic("tfence", (0.92, 0.9, 0.86), 0.6)
    for i in range(14):                                             # pagar kayu rendah di depan halaman
        x = -7 + i * 1.0
        if abs(x) < 1.2:
            continue
        K.box(f"picket{i}", (x, 1.6, 0.45), (0.1, 0.05, 0.9), fence, coll=land)
    K.box("rail", (-4.1, 1.6, 0.6), (5.8, 0.05, 0.08), fence, coll=land)
    K.box("rail2", (4.1, 1.6, 0.6), (5.8, 0.05, 0.08), fence, coll=land)
    K.box("path", (0, 3.4, 0.02), (1.4, 4.5, 0.04), K.mat_pbr("tpath", "concrete_pavers", scale=1.0), coll=land)
    tree = _fit("island_tree_02", (-7.5, 9, 0), land, height=7)
    _dup(tree, (8, 10, 0), land, rot=(0, 0, 1.4))
    K.light_sun((50, 0, 200), energy=2.6, color=(1.0, 0.9, 0.78), angle=2)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=80, color=(1.0, 0.9, 0.8), coll=land)
    _finish(fmt, (0.2, -3.6, 1.6), (0, 6, 1.9), exposure=0.0, bloom=0.35)
    return dict(stages={"center": (0, 0.8, 0), "left": (-1.8, 1.0, 0), "right": (1.8, 1.0, 0), "teras": (0, 4.6, 0.24)},
                fg=fg, notes="Rumah sederhana tampak depan: teras bertiang, atap genteng, jendela bercahaya, pagar kayu, halaman rumput.")


# ============================================================ A5. KAFE KENCAN
def kafe_kencan(fmt):
    """Kafe hangat untuk kencan: meja kayu kecil berlilin, kursi, lampu gantung & lampu tali, rak cangkir, jendela kota senja."""
    K.world_hdri("industrial_sunset_02_puresky", strength=0.5, rot_deg=0, bg_strength=1.0)
    room, fg = K.collection("CAFE"), K.collection("FG")
    W = 6.0 if fmt == "vertical" else 9.0
    D, H, Y0 = 5.6, 3.0, -4.8
    floor = K.mat_pbr("cfloor", "oak_wood_planks", scale=1.0, tint=(0.8, 0.65, 0.5))
    wall = K.mat_pbr("cwall", "red_brick", scale=1.0, tint=(0.75, 0.55, 0.45))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("cceil", (0.18, 0.15, 0.13), 0.8))
    back = D / 2
    from pathlib import Path                                        # kota malam kabur di balik kaca (dulu siluet kotak datar)
    K.plane("bigwin", (0, back - 0.02, 1.55), (W - 1.6, 1.9), K.mat_image_emit("cwin", Path(__file__).resolve().parents[2]
            / "assets-film/img/malam.png", 1.6), rot=(math.pi / 2, 0, 0), coll=room)
    for x in (-(W - 1.6) / 2, -0.9, 0.9, (W - 1.6) / 2):
        K.box(f"cmull{x}", (x, back - 0.05, 1.55), (0.08, 0.08, 1.95), K.mat_basic("cmul", (0.08, 0.07, 0.06), 0.5), coll=room)
    tbl = _fit("WoodenTable_02", (0, 0.6, 0), room, height=0.75)
    ch = _fit("dining_chair_02", (-0.75, 0.6, 0), room, height=0.9, rot=(0, 0, -math.pi / 2))
    _dup(ch, (0.75, 0.6, 0), room, rot=(0, 0, math.pi / 2))
    for x in (-2.0, 2.0):                                           # meja lain (pengunjung kafe, tanpa figur)
        _dup(tbl, (x, back - 1.2, 0), room)
    K.cylinder("candle", (0, 0.6, 0.82), 0.04, 0.12, K.mat_basic("wax", (0.95, 0.92, 0.85), 0.7), verts=12, coll=room)
    K.sphere("flame", (0, 0.6, 0.91), 0.02, K.mat_emit("flame", (1.0, 0.7, 0.3), 30), coll=room)
    K.light_point("candlelight", (0, 0.6, 0.95), 8, (1.0, 0.65, 0.3), radius=0.05, coll=room)
    for i, x in enumerate((-1.6, 0.0, 1.6)):
        _fit("hanging_industrial_lamp", (x, 0.6 if i == 1 else back - 1.2, H - 0.05), room, height=0.6)
        K.light_point(f"pendant{i}", (x, 0.6 if i == 1 else back - 1.2, H - 0.75), 70, (1.0, 0.72, 0.42), radius=0.15, coll=room)
    bulb = K.mat_emit("bulb", (1.0, 0.78, 0.45), 18)
    for i in range(18):                                             # lampu tali menyilang di langit-langit
        u = i / 17
        K.sphere(f"string{i}", (-W / 2 + 0.3 + u * (W - 0.6), back - 2.4 + math.sin(u * math.pi) * 0.4, H - 0.35 - math.sin(u * math.pi) * 0.25),
                 0.035, bulb, coll=room, seg=8)
    K.box("shelf", (-W / 2 + 0.15, -0.5, 1.6), (0.3, 1.8, 0.04), K.mat_pbr("cshelf", "dark_wood", scale=1.0), coll=room)
    for k in range(6):
        K.cylinder(f"cup{k}", (-W / 2 + 0.15, -1.2 + k * 0.28, 1.68), 0.06, 0.12, K.mat_basic(f"cupm{k}", (0.92, 0.9, 0.85), 0.4),
                   verts=12, coll=room)
    _fit("potted_plant_04", (W / 2 - 0.5, -0.8, 0), room, height=1.2)
    _key((-2.0, -3.8, 2.2), (0, 0.4, 1.1), size=1.8, energy=90, color=(1.0, 0.8, 0.6), coll=room)
    K.fog(density=0.008, color=(1.0, 0.82, 0.62), size=(W - 0.2, D - Y0 - 0.2, H - 0.1), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.2, -4.4, 1.5), (0, 1.0, 1.1), exposure=0.2, bloom=0.6)
    return dict(stages={"center": (0, -0.8, 0), "left": (-1.2, -0.9, 0), "right": (1.2, -0.9, 0), "meja": (0, 0.0, 0)},
                fg=fg, notes="Kafe hangat untuk kencan: meja kayu berlilin, lampu gantung & lampu tali, dinding bata, jendela senja.")


# ============================================================ A6. TAMAN KOTA
def rumput_helai(coll, bidang, seed=3, rapat=900, tinggi=(.035, .085)):
    """Rumput helai 3D: satu petak 2x2 m berisi helai melengkung, diulang sebagai instans tertaut (hemat memori). bidang = [(x0, x1, y0, y1), ...]"""
    import bpy
    import numpy as np
    r = np.random.default_rng(seed)
    m = K.mat_basic(f"helai{seed}", (0.105, 0.20, 0.035), 0.55)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    inf = nt.nodes.new("ShaderNodeNewGeometry")                       # tiap helai sedikit berbeda warna
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.060, 0.135, 0.022, 1)
    ramp.color_ramp.elements[1].color = (0.235, 0.330, 0.075, 1)
    nt.links.new(inf.outputs["Random Per Island"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if "Transmission Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = 0.0
    petak = []
    for v in range(3):
        n = rapat * 4
        xy = r.uniform(-1.02, 1.02, (n, 2)); h = r.uniform(*tinggi, n); a = r.uniform(0, 6.283, n); w = r.uniform(.0022, .0042, n); c = r.uniform(.25, .9, n) * h
        sx, sy = np.cos(a), np.sin(a); V = np.zeros((n, 5, 3))
        for q, (z, lb, md) in enumerate([(0, 1, 0), (0, -1, 0), (.55, .8, .3), (.55, -.8, .3), (1, 0, 1)]):
            V[:, q, 0] = xy[:, 0] + sx * w * lb - sy * c * md; V[:, q, 1] = xy[:, 1] + sy * w * lb + sx * c * md; V[:, q, 2] = h * z * (1 - .15 * md)
        k = np.arange(n)[:, None] * 5
        F = np.concatenate([k + np.array([[0, 1, 3]]), k + np.array([[0, 3, 2]]), k + np.array([[2, 3, 4]])])
        me = bpy.data.meshes.new(f"petak{seed}_{v}"); me.from_pydata(V.reshape(-1, 3).tolist(), [], F.tolist()); me.materials.append(m); petak.append(me)
    for x0, x1, y0, y1 in bidang:
        for x in np.arange(x0 + 1, x1, 2.0):
            for y in np.arange(y0 + 1, y1, 2.0):
                o = bpy.data.objects.new("rumput", petak[int(r.integers(3))]); o.location = (x, y, 0.0); o.rotation_euler = (0, 0, int(r.integers(4)) * math.pi / 2); coll.objects.link(o)


def taman_kota(fmt):
    """Taman kota siang: jalan setapak berpembatas, rumput helai 3D, bangku kayu, lampu bertiang, pohon rindang, langit terbuka."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=1.0, rot_deg=80, res="2k")
    land, fg = K.collection("PARK"), K.collection("FG")
    K.terrain("lawn", size=260, res=100, height=0.2, noise_scale=0.8, mat=K.mat_pbr("pgrass", "grass_path_2", scale=3.0,
              tint=(0.40, 0.62, 0.26)), coll=land, seed=9, flatten_center=1.0, flat_radius=26)
    rumput_helai(land, [(-9.55, -1.55, -4, 18), (1.55, 9.55, -4, 18)])
    K.box("path", (0, 14, 0.03), (3.0, 40, 0.05), K.mat_pbr("ppath", "concrete_pavers", scale=1.0, tint=(0.85, 0.82, 0.78)), coll=land)
    tepi = K.mat_pbr("pkerb", "stone_tiles", scale=0.6, tint=(0.70, 0.69, 0.66))
    for x in (-1.55, 1.55):
        K.box(f"kerb{x}", (x, 14, 0.055), (0.10, 40, 0.11), tepi, coll=land)
    bench = _fit("painted_wooden_bench", (-2.35, 4.0, 0), land, size=1.7, rot=(0, 0, math.pi / 2))
    _dup(bench, (2.35, 8.5, 0), land, rot=(0, 0, math.pi))
    lamp = _fit("street_lamp_01", (-1.95, 6.6, 0), land, height=3.8)
    _dup(lamp, (1.95, 13.0, 0), land)
    rnd = random.Random(5)
    jac = _fit("jacaranda_tree", (-6.5, 12, 0), land, height=7)
    _dup(jac, (6.4, 17, 0), land, rot=(0, 0, 1.2))
    t2 = _fit("island_tree_01", (-9, 24, 0), land, height=8)
    for i in range(16):                                       # barisan pohon menutup kaki kota, langit tetap terbuka
        _dup(t2 if i % 3 else jac, (-34 + i * 4.6 + rnd.uniform(-1, 1), 38 + rnd.uniform(0, 14), 0), land, rot=(0, 0, rnd.uniform(0, 6.2)))
    sm = _fit("shrub_02", (-3.6, 9.5, 0), land, size=1.1)
    for x, y in ((3.5, 5.6), (-4.2, 14.5), (3.9, 12.2), (-3.4, 19), (3.4, 20.5)):
        _dup(sm, (x, y, 0), land, rot=(0, 0, rnd.uniform(0, 6.2)))
    K.cylinder("fountain", (0, 26, 0.3), 2.2, 0.6, K.mat_pbr("pfstone", "stone_tiles", scale=1.0), verts=48, coll=land)
    K.cylinder("fountain_water", (0, 26, 0.55), 2.0, 0.05, K.mat_basic("pfwater", (0.2, 0.35, 0.45), 0.05), verts=48, coll=land)
    K.cylinder("fountain_col", (0, 26, 1.0), 0.18, 1.2, K.mat_pbr("pfstone2", "stone_tiles", scale=1.0), verts=16, coll=land)
    from envs import city_blocks
    city_blocks(land, origin=(0, 190, 0), span=(260, 60), n=26, hmin=16, hmax=44, seed=11, clear_radius=0, wmin=10, wmax=18, terang=0.04)
    K.light_sun((48, 0, 215), energy=4.2, color=(1.0, 0.90, 0.74), angle=1.2)
    K.fog(density=0.0022, color=(0.86, 0.91, 0.98), size=(700, 700, 120), loc=(0, 300, 50), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=80, color=(1.0, 0.9, 0.8), coll=land)
    _finish(fmt, (0.3, -9.0, 1.6), (0, 8, 2.2), exposure=0.0, bloom=0.3)
    return dict(stages={"center": (0, -1.5, 0), "left": (-2.0, -1.0, 0), "right": (2.0, -1.0, 0), "bangku": (-2.0, 4.0, 0)},
                fg=fg, notes="Taman kota: jalan setapak berpembatas, rumput helai 3D, bangku kayu, lampu bertiang, pohon rindang, air mancur, kota di kejauhan.")


ENVS7 = {"kamar_tidur": kamar_tidur, "dapur_makan": dapur_makan, "ruang_keluarga": ruang_keluarga,
         "teras_rumah": teras_rumah, "kafe_kencan": kafe_kencan, "taman_kota": taman_kota}
