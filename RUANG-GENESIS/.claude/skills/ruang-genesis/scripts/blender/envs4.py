"""RUANG GENESIS — Library lingkungan 3D (bagian 4): menutup celah kategori konten.

Elite/mafia (dunia karakter utama "Sang Don"), kriminal & manipulasi, strategi perang, keuangan, misteri,
sains, sejarah Islam (simbolis, TANPA figur), filsafat, sejarah Eropa & Jepang, pendidikan, masyarakat kampung,
bisnis rintisan. Aturan seni sama dengan envs2/envs3: panggung bersih di tengah, cahaya terarah (key + rim +
lampu praktis), skala nyata, kabut tipis untuk kedalaman, tidak ada merek/lambang resmi nyata.
"""
from __future__ import annotations

import math
import random

import bpy

import envkit as K
import screens
from envs import _tex, bookshelf, column
from envs2 import _arch_curve, _key, _room, _safe, _translucent
from envs3 import _dup, _finish, _fit, _sign

RED = (0.42, 0.02, 0.04)          # merah beludru — selaras aksen karakter utama


def _fogroom(coll, W, D, H, Y0, density, color=(1.0, 0.9, 0.8)):
    K.fog(density=density, color=color, size=(W - 0.3, D - Y0 - 0.3, H - 0.1), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=coll)


def _curtain(name, x, y, w, h, color, coll, folds=9, rot_z=0.0, z0=0.0):
    """Tirai beludru berlipat (balok-balok sempit berselang maju-mundur dalam satu mesh)."""
    m = K.mat_basic(name + "_m", color, 0.75, spec=0.3)
    items = []
    fw = w / folds
    for i in range(folds):
        off = 0.05 if i % 2 else -0.05
        if abs(rot_z) < 0.1:
            items.append((x - w / 2 + fw * (i + 0.5), y + off, z0 + h / 2, fw * 0.62, 0.09, h, 0))
        else:
            items.append((x + off, y - w / 2 + fw * (i + 0.5), z0 + h / 2, 0.09, fw * 0.62, h, 0))
    return K.boxes_mesh(name, items, [m], coll)


def night_city_tex(path, w=1200, h=1300, seed=5):
    """Lukisan kota malam untuk jendela: langit gradasi, 3 lapis siluet gedung, jendela menyala acak, kabut cahaya."""
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(seed)
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=(int(8 + 40 * t ** 2), int(10 + 22 * t ** 2), int(28 + 30 * t)))
    for layer, (base, hmin, hmax, col, lit) in enumerate(((0.55, 0.15, 0.45, (16, 18, 30), 0.12),
                                                          (0.7, 0.1, 0.38, (11, 12, 20), 0.2),
                                                          (0.88, 0.08, 0.3, (6, 6, 10), 0.28))):
        x = -rnd.randint(0, 60)
        while x < w:
            bw = rnd.randint(60, 160) - layer * 10
            bh = int(h * rnd.uniform(hmin, hmax))
            top = int(h * base) - bh
            d.rectangle([x, top, x + bw, h], fill=col)
            for wy in range(top + 10, h, 16 - layer * 2):
                for wx in range(x + 6, x + bw - 6, 12 - layer * 2):
                    if rnd.random() < lit:
                        c = rnd.choice([(255, 196, 120), (255, 170, 90), (200, 220, 255)])
                        k = rnd.uniform(0.35, 0.9) * (0.6 + 0.2 * layer)
                        d.rectangle([wx, wy, wx + 5, wy + 7], fill=tuple(int(v * k) for v in c))
            x += bw + rnd.randint(2, 18)
    glow = img.filter(ImageFilter.GaussianBlur(14))
    img = Image.blend(img, glow, 0.35)
    img.save(path)


def _window_city(name, loc, size, coll, rot=(math.pi / 2, 0, 0), strength=1.4):
    """Jendela malam: lukisan kota malam berpendar di balik kaca."""
    img = _tex(name + "_city", night_city_tex)
    return K.plane(name, loc, size, K.mat_image_emit(name, img, strength), rot=rot, coll=coll)


# ============================================================ 36. RUANG KERJA SANG DON (elite/mafia, kekuasaan, strategi)
def don_study(fmt):
    """Ruang kerja kayu sang Don malam hari: meja besar berlapis kulit, kursi tinggi, rak buku, papan catur,
    tirai beludru merah, jendela kota malam, lampu meja hijau-emas, asap tipis dalam berkas cahaya."""
    K.world_color((0.006, 0.005, 0.005))
    room, fg = K.collection("STUDY"), K.collection("FG")
    W = 7.4 if fmt == "vertical" else 11.0
    D, H, Y0 = 8.0, 4.0, -6.0
    floor = K.mat_pbr("dfloor", "herringbone_parquet", scale=1.0, tint=(0.45, 0.3, 0.2), rough_mult=1.4)
    wall = K.mat_pbr("dwall", "dark_paneled_wood", scale=1.0, tint=(0.5, 0.36, 0.26))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("dceil", (0.05, 0.035, 0.025), 0.8))
    K.plane("rug", (0, -0.2, 0.005), (3.8, 4.6), K.mat_pbr("drug", "dirty_carpet", scale=1.0, tint=(0.38, 0.03, 0.04)), coll=room)
    K.plane("rug_b", (0, -0.2, 0.003), (4.1, 4.9), K.mat_basic("drugb", (0.12, 0.08, 0.04), 0.8), coll=room)
    # jendela besar di dinding belakang + tirai merah
    _window_city("dwin", (0, D / 2 - 0.02, 2.2), (2.6, 2.8), room, strength=0.9)
    K.box("dwin_frame_h", (0, D / 2 - 0.06, 2.2), (2.7, 0.06, 0.07), K.mat_basic("wframe", (0.05, 0.03, 0.02), 0.5), coll=room)
    K.box("dwin_frame_v", (0, D / 2 - 0.06, 2.2), (0.07, 0.06, 2.9), K.mat_basic("wframe2", (0.05, 0.03, 0.02), 0.5), coll=room)
    for s in (-1, 1):
        _curtain(f"dcurt{s}", s * 1.75, D / 2 - 0.25, 1.1, 3.6, RED, room, folds=7, z0=0.3)
        bookshelf(room, s * (W / 2 - 0.3), 0.8, 4.5, 3.4, facing=-s, seed=40 + s, rot_z=s * math.pi / 2)
    K.box("pelmet", (0, D / 2 - 0.2, 3.95), (4.8, 0.25, 0.3), K.mat_basic("pel", (0.06, 0.04, 0.025), 0.5), coll=room)
    # meja besar
    wood = K.mat_pbr("ddesk", "dark_wood", scale=1.0, tint=(0.4, 0.24, 0.14), rough_mult=0.5)
    leather = K.mat_pbr("dleather", "fabric_leather_02", scale=2.0, tint=(0.2, 0.05, 0.04))
    dy = 1.7
    K.box("desk", (0, dy, 0.4), (2.6, 1.15, 0.8), wood, bevel=0.03, coll=room)
    K.box("desk_top", (0, dy, 0.81), (2.75, 1.25, 0.05), wood, bevel=0.015, coll=room)
    K.box("desk_pad", (0, dy - 0.05, 0.84), (1.2, 0.6, 0.01), leather, coll=room)
    _fit("ArmChair_01", (0, dy + 1.0, 0), room, height=1.25, rot=(0, 0, math.pi))
    lamp = _fit("desk_lamp_arm_01", (0.95, dy + 0.15, 0.835), room, height=0.5, rot=(0, 0, 2.6))
    K.light_point("desk_lamp_l", (0.85, dy, 1.25), 60, (1.0, 0.75, 0.45), radius=0.08, coll=room)
    # papan catur + gelas kristal + globe
    sq = K.mat_basic("sq_w", (0.6, 0.55, 0.48), 0.4)
    sqb = K.mat_basic("sq_b", (0.03, 0.02, 0.02), 0.4)
    items = []
    for i in range(8):
        for j in range(8):
            items.append((-0.75 + i * 0.06, dy - 0.25 + j * 0.06, 0.845, 0.06, 0.06, 0.01, (i + j) % 2))
    K.boxes_mesh("chess", items, [sq, sqb], room)
    gold = K.mat_gold("dgold", 0.25)
    for k, (cx, cy) in enumerate(((-0.6, dy - 0.15), (-0.5, dy), (-0.38, dy - 0.1))):
        K.cylinder(f"piece{k}", (cx, cy, 0.885), 0.018, 0.07, gold if k == 0 else sqb, verts=16, coll=room)
    K.cylinder("globe_stand", (-1.9, dy - 0.4, 0.45), 0.05, 0.9, gold, coll=room)
    K.sphere("globe", (-1.9, dy - 0.4, 1.12), 0.3, K.mat_pbr("globe_m", "marble_01", scale=1.0, tint=(0.55, 0.42, 0.25)),
             coll=room, seg=32)
    _fit("Chandelier_02", (0, 0.0, H), room, height=0.8)
    K.light_point("chand", (0, 0.0, H - 0.8), 60, (1.0, 0.7, 0.4), radius=0.3, coll=room)
    # berkas cahaya dingin dari jendela + key hangat di panggung + rim merah
    K.light_spot("moon", (0, D / 2 + 1.0, 3.4), (0, -1.2, 0.0), 600, (0.6, 0.7, 1.0), angle=34, blend=0.5, coll=room)
    _key((-2.2, -4.8, 2.6), (0, -1.2, 1.3), size=1.6, energy=140, color=(1.0, 0.78, 0.55), coll=room)
    K.light_area("rim_red", (2.6, 0.0, 2.2), 1.6, 70, (1.0, 0.15, 0.12), coll=room)
    _fogroom(room, W, D, H, Y0, 0.009, (1.0, 0.9, 0.8))
    _finish(fmt, (0.25, -5.2, 1.55), (0, 1.8, 1.4), exposure=0.15, bloom=0.55)
    return dict(stages={"center": (0, -1.2, 0), "left": (-1.3, -1.5, 0), "right": (1.3, -1.5, 0), "desk": (0, dy + 0.9, 0)},
                fg=fg, notes="Ruang kerja Sang Don: kayu gelap, meja kulit, catur, tirai merah, jendela kota malam, asap tipis.")


def _books_row(coll, x0, y, z, n, seed, spacing=0.14):
    """Deretan buku bersampul kulit (pengganti rak botol: visual elite RUANG GENESIS tanpa alkohol)."""
    rnd = random.Random(seed)
    cols = [(0.32, 0.06, 0.05), (0.08, 0.07, 0.06), (0.25, 0.17, 0.08), (0.06, 0.1, 0.08)]
    mats = [K.mat_basic(f"bk{seed}{k}", c, 0.55) for k, c in enumerate(cols)]
    gold = K.mat_gold(f"bkg{seed}", rough=0.3)
    for i in range(n):
        h = rnd.uniform(0.24, 0.34)
        K.box(f"bk{seed}_{i}", (x0 + i * spacing, y, z + h / 2), (0.045 + rnd.uniform(0, 0.03), 0.2, h), rnd.choice(mats), coll=coll)
        if i % 3 == 0:
            K.box(f"bkg{seed}_{i}", (x0 + i * spacing, y - 0.101, z + h * 0.75), (0.04, 0.004, 0.02), gold, coll=coll)


# ============================================================ 37. LOUNGE ELITE (pengaruh, negosiasi, old money)
def elite_lounge(fmt):
    """Lounge elite malam: lantai marmer, sofa kulit, meja kopi, rak koleksi buku berlampu, tirai beludru merah,
    lampu gantung kristal redup, kabut tipis. (Tanpa alkohol: rak botol diganti buku bersampul kulit.)"""
    K.world_color((0.006, 0.005, 0.006))
    room, fg = K.collection("LOUNGE"), K.collection("FG")
    W = 8.0 if fmt == "vertical" else 12.0
    D, H, Y0 = 9.0, 4.2, -6.0
    floor = K.mat_pbr("lfloor", "marble_01", scale=1.5, tint=(0.25, 0.22, 0.2), rough_mult=0.8)
    wall = K.mat_pbr("lwall", "wooden_panels", scale=1.0, tint=(0.32, 0.2, 0.14))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("lceil", (0.04, 0.03, 0.025), 0.8))
    # rak koleksi berlampu (buku bersampul kulit — tanpa botol/alkohol)
    by = D / 2 - 0.4
    K.box("bar_back", (0, by, 1.8), (5.0, 0.3, 2.6), K.mat_basic("barb", (0.03, 0.02, 0.015), 0.4), coll=room)
    for k, z in enumerate((1.15, 1.75, 2.35)):
        K.box(f"shelf{k}", (0, by - 0.18, z), (4.6, 0.25, 0.03), K.mat_basic("glassshelf", (0.5, 0.4, 0.3), 0.1, spec=0.9),
              coll=room)
        _books_row(room, -2.1, by - 0.18, z + 0.02, 30, seed=k)
        K.box(f"shelf_led{k}", (0, by - 0.05, z + 0.05), (4.6, 0.02, 0.02), K.mat_emit(f"sled{k}", (1.0, 0.55, 0.25), 6), coll=room)
    K.box("counter", (0, by - 1.4, 0.55), (4.4, 0.6, 1.1), K.mat_pbr("cntr", "dark_wood", scale=1.0, tint=(0.35, 0.2, 0.12)),
          bevel=0.03, coll=room)
    K.box("counter_top", (0, by - 1.4, 1.12), (4.6, 0.7, 0.05), K.mat_pbr("ctop", "marble_01", tint=(0.3, 0.28, 0.26),
                                                                           rough_mult=0.3), coll=room)
    K.light_area("barglow", (0, by - 0.5, 0.3), 3.0, 120, (1.0, 0.5, 0.2), rot=(math.pi, 0, 0), coll=room)
    for s in (-1, 1):
        _curtain(f"lcurt{s}", s * (W / 2 - 0.25), 1.0, 5.0, 4.2, RED, room, folds=11, rot_z=math.pi / 2, z0=0.2)
        _fit("sofa_03" if s < 0 else "sofa_02", (s * 2.5, 0.6, 0), room, size=2.3, rot=(0, 0, -s * math.pi / 2))
        K.light_point(f"sconce{s}", (s * (W / 2 - 0.5), -1.0, 2.4), 60, (1.0, 0.65, 0.35), radius=0.1, coll=room)
    _fit("coffee_table_round_01", (0, 0.8, 0), room, size=1.0)
    _fit("mid_century_lounge_chair", (-1.2, 1.9, 0), room, height=0.9, rot=(0, 0, math.pi + 0.5))
    _fit("Chandelier_01", (0, 0.4, H), room, height=1.0)
    K.light_point("lchand", (0, 0.4, H - 1.0), 80, (1.0, 0.72, 0.45), radius=0.4, coll=room)
    _fit("potted_plant_02", (-W / 2 + 0.7, -2.6, 0), fg, height=1.6)
    _key((2.2, -5.0, 2.6), (0, -1.2, 1.3), size=1.8, energy=150, color=(1.0, 0.8, 0.6), coll=room)
    K.light_area("rim", (-2.4, 0.5, 2.5), 1.6, 70, (1.0, 0.2, 0.15), coll=room)
    _fogroom(room, W, D, H, Y0, 0.009, (1.0, 0.85, 0.7))
    _finish(fmt, (-0.25, -5.3, 1.6), (0, 2.0, 1.4), exposure=0.15, bloom=0.65)
    return dict(stages={"center": (0, -1.2, 0), "left": (-1.3, -1.6, 0), "right": (1.3, -1.6, 0)}, fg=fg,
                notes="Lounge elite: marmer, sofa kulit, rak koleksi buku berlampu, tirai merah, kabut hangat (tanpa alkohol).")


# ============================================================ 38. RUANG INTEROGASI (manipulasi, kriminal, psikologi)
def interrogation_room(fmt):
    """Ruang interogasi beton: meja logam, dua kursi, satu lampu gantung kerucut, cermin satu arah, cahaya dingin."""
    K.world_color((0.004, 0.005, 0.006))
    room, fg = K.collection("INTERRO"), K.collection("FG")
    W = 6.5 if fmt == "vertical" else 9.5
    D, H, Y0 = 9.0, 3.2, -6.5
    floor = K.mat_pbr("ifloor", "concrete_floor_worn_001", scale=1.0, tint=(0.45, 0.47, 0.48), rough_mult=0.8)
    wall = K.mat_pbr("iwall", "concrete_wall_008", scale=1.0, tint=(0.5, 0.52, 0.52))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("iceil", (0.15, 0.15, 0.15), 0.9))
    K.box("mirror", (0, D / 2 - 0.02, 1.7), (3.2, 0.04, 1.4), K.mat_basic("oneway", (0.02, 0.025, 0.03), 0.05, metal=0.9, spec=1.0),
          coll=room)
    K.box("mirror_frame", (0, D / 2 - 0.01, 1.7), (3.35, 0.03, 1.55), K.mat_basic("mframe", (0.2, 0.2, 0.2), 0.4, metal=1), coll=room)
    steel = K.mat_basic("isteel", (0.45, 0.46, 0.47), 0.35, metal=1.0)
    ty = 1.4
    K.box("table", (0, ty, 0.76), (1.6, 0.9, 0.04), steel, coll=room)
    for dx in (-0.75, 0.75):
        for dyy in (-0.4, 0.4):
            K.cylinder(f"tleg{dx}{dyy}", (dx, ty + dyy, 0.38), 0.025, 0.76, steel, coll=room)
    K.box("folder", (0.25, ty - 0.1, 0.785), (0.32, 0.24, 0.015), K.mat_basic("folder", (0.55, 0.42, 0.25), 0.8), coll=room)
    for k, (y, r) in enumerate(((ty + 0.9, math.pi), (ty - 0.95, 0.0))):
        ch = _fit("dining_chair_02", (0.0 if k == 0 else 0.4, y, 0), room, height=0.9, rot=(0, 0, r + (0.0 if k == 0 else 0.3)))
    K.cylinder("cord", (0, ty, H - 0.4), 0.008, 0.8, K.mat_basic("cord", (0.02, 0.02, 0.02), 0.5), coll=room)
    K.cylinder("shade", (0, ty, H - 0.85), 0.28, 0.22, K.mat_basic("ishade", (0.06, 0.07, 0.06), 0.4, metal=0.6), verts=32,
               coll=room)
    K.sphere("bulb", (0, ty, H - 0.95), 0.06, K.mat_emit("ibulb", (1.0, 0.95, 0.85), 40), coll=room, seg=16)
    K.light_spot("hang", (0, ty, H - 0.9), (0, ty, 0), 900, (0.95, 0.97, 1.0), angle=70, blend=0.3, coll=room)
    _key((-2.0, -5.0, 2.3), (0, -1.2, 1.3), size=1.2, energy=90, color=(0.85, 0.92, 1.0), coll=room)
    K.light_area("rim", (2.4, 0.5, 2.0), 1.0, 60, (0.5, 0.65, 1.0), coll=room)
    _fogroom(room, W, D, H, Y0, 0.03, (0.9, 0.95, 1.0))
    _finish(fmt, (0.25, -5.6, 1.55), (0, 2.0, 1.2), exposure=0.35, bloom=0.5)
    return dict(stages={"center": (0, -1.2, 0), "left": (-1.1, -1.5, 0), "right": (1.1, -1.5, 0)}, fg=fg,
                notes="Ruang interogasi: beton, meja logam, satu lampu gantung, cermin satu arah, kabut dingin.")


# ============================================================ 39. RUANG PERANG BUNKER (sejarah perang, strategi militer)
def war_room(fmt):
    """Bunker komando: meja peta besar berpendar, peta dinding, lampu berkap hijau, peti amunisi, radio, beton."""
    K.world_color((0.005, 0.005, 0.004))
    room, fg = K.collection("WARROOM"), K.collection("FG")
    W = 7.6 if fmt == "vertical" else 11.0
    D, H, Y0 = 8.0, 3.4, -6.0
    floor = K.mat_pbr("wfloor", "dirty_concrete", scale=1.0, tint=(0.4, 0.4, 0.36))
    wall = K.mat_pbr("wwall", "concrete_wall_008", scale=1.0, tint=(0.42, 0.44, 0.38))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("wceil", (0.1, 0.1, 0.09), 0.9))
    for x in range(-4, 5, 2):     # balok langit-langit
        K.box(f"beam{x}", (x, 0, H - 0.15), (0.25, D * 2, 0.3), K.mat_pbr("wbeam", "dark_wooden_planks", scale=1.0), coll=room)
    mp = _tex("war_map", screens.world_map, land=(120, 190, 110), glow=True, grid=True, bg=(8, 18, 12))
    ty = 1.3
    K.box("maptable", (0, ty, 0.45), (3.4, 2.0, 0.9), K.mat_pbr("mtable", "dark_wood", scale=1.0, tint=(0.35, 0.25, 0.16)),
          bevel=0.03, coll=room)
    K.plane("map_top", (0, ty, 0.905), (3.2, 1.8), K.mat_image_emit("mtop", mp, 1.6), coll=room)
    pieces = K.mat_basic("pieces", (0.5, 0.06, 0.05), 0.5)
    rnd = random.Random(7)
    for i in range(14):
        K.box(f"pc{i}", (rnd.uniform(-1.4, 1.4), ty + rnd.uniform(-0.8, 0.8), 0.93), (0.07, 0.04, 0.05),
              pieces if i % 2 else K.mat_basic("pcs2", (0.1, 0.15, 0.4), 0.5), coll=room)
    mp2 = _tex("war_map2", screens.world_map, land=(200, 170, 120), glow=False, grid=True, bg=(40, 34, 24))
    K.plane("wallmap", (0, D / 2 - 0.02, 1.9), (4.0, 2.0), K.mat_image_emit("wmap", mp2, 0.55), rot=(math.pi / 2, 0, 0), coll=room)
    for x in (-1.0, 1.0):
        K.cylinder(f"lcord{x}", (x, ty, H - 0.45), 0.008, 0.9, K.mat_basic("lc", (0.02, 0.02, 0.02), 0.5), coll=room)
        K.cylinder(f"lshade{x}", (x, ty, H - 0.95), 0.25, 0.16, K.mat_basic("gshade", (0.08, 0.22, 0.1), 0.4, metal=0.5), verts=32,
                   coll=room)
        K.light_spot(f"lsp{x}", (x, ty, H - 1.0), (x, ty, 0.9), 350, (1.0, 0.82, 0.55), angle=70, blend=0.4, coll=room)
    _fit("wooden_military_crate", (-W / 2 + 0.8, 0.0, 0), room, size=1.0, rot=(0, 0, 0.3))
    _fit("wooden_military_crate", (-W / 2 + 0.9, 1.3, 0), room, size=1.0, rot=(0, 0, -0.2))
    _fit("metal_tool_chest", (W / 2 - 0.7, 3.5, 0), room, height=1.0, rot=(0, 0, -math.pi / 2))
    K.box("radio", (W / 2 - 0.6, 1.2, 1.0), (0.5, 0.35, 0.4), K.mat_basic("radio", (0.15, 0.18, 0.12), 0.6), coll=room)
    K.box("radio_tbl", (W / 2 - 0.6, 1.2, 0.4), (0.8, 0.6, 0.8), K.mat_pbr("rtbl", "wood_table_worn", scale=1.0), coll=room)
    K.sphere("radio_led", (W / 2 - 0.85, 1.02, 1.05), 0.02, K.mat_emit("rled", (1.0, 0.4, 0.1), 30), coll=room, seg=12)
    _key((-2.4, -5.8, 2.4), (0, -1.5, 1.3), size=1.6, energy=140, color=(1.0, 0.85, 0.65), coll=room)
    K.light_area("rim", (2.6, 0.2, 2.2), 1.0, 60, (0.7, 0.9, 0.7), coll=room)
    _fogroom(room, W, D, H, Y0, 0.012, (0.95, 0.9, 0.8))
    _finish(fmt, (0.2, -5.0, 1.65), (0, 1.8, 1.1), exposure=0.5, bloom=0.5)
    return dict(stages={"center": (0, -1.2, 0), "left": (-1.3, -1.5, 0), "right": (1.3, -1.5, 0), "table": (0, ty - 1.3, 0)},
                fg=fg, notes="Bunker komando: meja peta berpendar, peta dinding, lampu hijau, peti militer, radio.")


# ============================================================ 40. BRANKAS BANK (keuangan, kekayaan, perampokan, misteri)
def bank_vault(fmt):
    """Brankas bank: pintu bundar baja raksasa terbuka, dinding kotak deposit, tumpukan emas batangan, lampu dingin."""
    K.world_color((0.004, 0.005, 0.006))
    room, fg = K.collection("VAULT"), K.collection("FG")
    W = 8.0 if fmt == "vertical" else 12.0
    D, H, Y0 = 11.0, 3.6, -6.5
    floor = K.mat_pbr("vfloor", "metal_plate", scale=1.0, tint=(0.4, 0.42, 0.44), rough_mult=0.6)
    wall = K.mat_basic("vwall", (0.25, 0.26, 0.27), 0.4, metal=0.8)
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("vceil", (0.12, 0.12, 0.13), 0.6, metal=0.5))
    steel = K.mat_basic("vsteel", (0.55, 0.56, 0.58), 0.25, metal=1.0)
    brass = K.mat_gold("vbrass", 0.3)
    items = []
    for s in (-1, 1):
        for iy in range(10):
            for iz in range(7):
                items.append((s * (W / 2 - 0.05), -2.0 + iy * 0.62, 0.35 + iz * 0.45, 0.06, 0.58, 0.41, 0))
                items.append((s * (W / 2 - 0.09), -2.0 + iy * 0.62 + 0.2, 0.35 + iz * 0.45, 0.02, 0.08, 0.04, 1))
    K.boxes_mesh("deposit", items, [steel, brass], room)
    # pintu bundar terbuka di belakang (cincin + daun pintu berputar)
    vy = D / 2 - 0.05
    K.cylinder("vring", (0, vy, 1.7), 1.6, 0.35, steel, verts=64, rot=(math.pi / 2, 0, 0), coll=room)
    K.cylinder("vhole", (0, vy - 0.2, 1.7), 1.35, 0.05, K.mat_emit("vbeyond", (0.55, 0.65, 0.8), 0.35), verts=64,
               rot=(math.pi / 2, 0, 0), coll=room)
    door = K.cylinder("vdoor", (1.9, vy - 1.1, 1.7), 1.4, 0.45, steel, verts=64, rot=(math.pi / 2, 0, -1.1), coll=room)
    for a in range(6):
        ang = a * math.pi / 3
        K.cylinder(f"spoke{a}", (1.9 - 0.25 * math.cos(1.1), vy - 1.1 - 0.25, 1.7 + 0.0), 0.03, 1.0, brass,
                   rot=(ang, math.pi / 2, -1.1), coll=room)
    gold = K.mat_gold("bars", 0.2)
    bars = []
    for k, (cx, cy) in enumerate(((-1.6, 2.6), (1.5, 2.9))):
        for lay in range(4):
            for i in range(4 - lay):
                for j in range(2):
                    bars.append((cx + (i - (3 - lay) / 2) * 0.27, cy + j * 0.14, 0.05 + lay * 0.085, 0.25, 0.12, 0.08, 0))
        K.box(f"pallet{k}", (cx, cy + 0.07, 0.02), (1.3, 0.5, 0.04), K.mat_basic("pal", (0.1, 0.1, 0.1), 0.6), coll=room)
    K.boxes_mesh("goldbars", bars, [gold], room)
    K.light_area("ceil", (0, 0.5, H - 0.05), 2.0, 200, (0.85, 0.92, 1.0), size_y=6, coll=room)
    for cx, cy in ((-1.6, 2.6), (1.5, 2.9)):
        K.light_spot(f"gs{cx}", (cx, cy - 1.5, H - 0.3), (cx, cy, 0.1), 250, (1.0, 0.85, 0.55), angle=35, coll=room)
    _key((-2.2, -5.5, 2.3), (0, -1.3, 1.3), size=1.4, energy=110, color=(0.95, 0.95, 1.0), coll=room)
    _fogroom(room, W, D, H, Y0, 0.012, (0.85, 0.92, 1.0))
    _finish(fmt, (0.2, -5.6, 1.55), (0, 3.0, 1.5), exposure=0.0, bloom=0.6)
    return dict(stages={"center": (0, -1.3, 0), "left": (-1.3, -1.6, 0), "right": (1.3, -1.6, 0)}, fg=fg,
                notes="Brankas bank: pintu baja bundar, dinding kotak deposit, emas batangan berkilau.")


# ============================================================ 41. KANTOR DETEKTIF (misteri, investigasi, kriminal)
def detective_office(fmt):
    """Kantor detektif malam hujan: papan bukti dengan benang merah, meja penuh berkas, lampu meja, cahaya bergaris
    dari tirai krei, hujan di jendela."""
    K.world_color((0.004, 0.005, 0.007))
    room, fg = K.collection("DETECT"), K.collection("FG")
    W = 6.4 if fmt == "vertical" else 10.0
    D, H, Y0 = 7.0, 3.2, -6.0
    floor = K.mat_pbr("dtfloor", "wood_floor_worn", scale=1.0, tint=(0.42, 0.32, 0.24))
    wall = K.mat_pbr("dtwall", "painted_plaster_wall", scale=1.0, tint=(0.4, 0.38, 0.32))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("dtceil", (0.1, 0.09, 0.08), 0.9))
    # papan bukti (gabus) + kertas + benang merah
    bx = -1.2
    K.box("cork", (bx, D / 2 - 0.05, 1.7), (2.4, 0.05, 1.5), K.mat_basic("cork", (0.45, 0.32, 0.18), 0.9), coll=room)
    rnd = random.Random(3)
    pins = []
    paper = [K.mat_basic("pp1", (0.85, 0.82, 0.74), 0.8), K.mat_basic("pp2", (0.7, 0.68, 0.6), 0.8),
             K.mat_basic("pp3", (0.25, 0.25, 0.27), 0.6)]
    for i in range(11):
        px, pz = bx + rnd.uniform(-1.0, 1.0), 1.7 + rnd.uniform(-0.55, 0.55)
        K.box(f"paper{i}", (px, D / 2 - 0.085, pz), (rnd.uniform(0.18, 0.3), 0.005, rnd.uniform(0.2, 0.28)), paper[i % 3],
              rot=(0, rnd.uniform(-0.15, 0.15), 0), coll=room)
        K.sphere(f"pin{i}", (px, D / 2 - 0.1, pz + 0.09), 0.015, K.mat_basic("pinr", (0.7, 0.03, 0.04), 0.4), coll=room, seg=10)
        pins.append((px, pz + 0.09))
    red = K.mat_emit("thread", (0.8, 0.05, 0.06), 0.6)
    for i in range(10):
        a, b = pins[i], pins[(i * 3 + 4) % 11]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        K.box(f"thr{i}", ((a[0] + b[0]) / 2, D / 2 - 0.105, (a[1] + b[1]) / 2), (L, 0.004, 0.006), red, rot=(0, -ang, 0), coll=room)
    # jendela berkrei + hujan
    wx = 1.9
    _window_city("dtwin", (wx, D / 2 - 0.02, 1.8), (1.6, 1.8), room, strength=0.6)
    slats = [(wx, D / 2 - 0.12, 1.0 + i * 0.09, 1.65, 0.04, 0.025, 0) for i in range(19)]
    K.boxes_mesh("blinds", slats, [K.mat_basic("slat", (0.55, 0.5, 0.42), 0.6)], room)
    K.light_spot("street", (wx, D / 2 + 1.5, 2.4), (0.3, -1.0, 0), 1200, (0.55, 0.65, 1.0), angle=30, blend=0.2, coll=room)
    # meja + berkas + lampu
    wood = K.mat_pbr("dtdesk", "dark_wood", scale=1.0, tint=(0.38, 0.25, 0.16))
    K.box("dtdesk", (1.4, 1.6, 0.4), (1.8, 0.9, 0.8), wood, bevel=0.02, coll=room)
    for i in range(6):
        K.box(f"file{i}", (1.0 + (i % 3) * 0.35, 1.9 + (i // 3) * 0.2, 0.82 + i * 0.012), (0.3, 0.22, 0.015), paper[i % 2],
              rot=(0, 0, rnd.uniform(-0.3, 0.3)), coll=room)
    _fit("desk_lamp_arm_01", (2.05, 2.2, 0.8), room, height=0.5, rot=(0, 0, 2.3))
    K.light_point("dtlamp", (1.95, 2.0, 1.2), 50, (1.0, 0.75, 0.45), radius=0.06, coll=room)
    _fit("wall_clock", (-W / 2 + 0.05, 1.0, 2.3), room, size=0.45, rot=(math.pi / 2, 0, math.pi / 2))
    _fit("dining_chair_02", (1.5, 2.8, 0), room, height=0.9, rot=(0, 0, math.pi))
    _key((-2.0, -5.2, 2.3), (0, -1.3, 1.3), size=1.4, energy=100, color=(1.0, 0.8, 0.6), coll=room)
    _fogroom(room, W, D, H, Y0, 0.028, (0.8, 0.85, 1.0))
    _finish(fmt, (0.2, -5.0, 1.55), (0, 2.0, 1.4), exposure=0.15, bloom=0.5)
    return dict(stages={"center": (0, -1.2, 0), "left": (-1.1, -1.5, 0), "right": (1.1, -1.5, 0)}, fg=fg,
                notes="Kantor detektif: papan bukti benang merah, krei bergaris cahaya, berkas, malam hujan.")


# ============================================================ 42. LAB SAINS (kimia/fisika, penemuan, sains populer)
def science_lab(fmt):
    """Laboratorium sains: meja lab putih, gelas kimia berwarna berpendar lembut, lemari asam, tabel unsur abstrak,
    lampu TL dingin."""
    K.world_color((0.01, 0.012, 0.014))
    room, fg = K.collection("SCILAB"), K.collection("FG")
    W = 9.0 if fmt == "vertical" else 13.0
    D, H, Y0 = 12.0, 3.4, -7.0
    floor = K.mat_pbr("sfloor", "terrazzo_tiles", scale=1.0, tint=(0.6, 0.62, 0.62), rough_mult=0.5)
    wall = K.mat_basic("swall", (0.62, 0.66, 0.66), 0.8)
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("sceil", (0.8, 0.8, 0.8), 0.9))
    bench = K.mat_basic("bench", (0.85, 0.86, 0.86), 0.4)
    top = K.mat_basic("btop", (0.08, 0.09, 0.1), 0.2)
    cols = [(0.1, 0.8, 0.4), (0.1, 0.5, 1.0), (1.0, 0.35, 0.1), (0.8, 0.1, 0.6), (1.0, 0.85, 0.1)]
    glass = K.mat_glass("lglass", (0.92, 0.97, 1.0))
    rnd = random.Random(11)
    for s in (-1, 1):
        x = s * (W / 2 - 0.6)
        K.box(f"bench{s}", (x, 1.5, 0.45), (0.9, 6.0, 0.9), bench, coll=room)
        K.box(f"btop{s}", (x, 1.5, 0.92), (0.95, 6.1, 0.04), top, coll=room)
        for i in range(9):
            c = cols[(i + (s > 0)) % len(cols)]
            y = -1.0 + i * 0.6
            h = rnd.uniform(0.18, 0.32)
            K.cylinder(f"beaker{s}{i}", (x + rnd.uniform(-0.2, 0.2), y, 0.94 + h / 2), 0.06, h, glass, verts=24, coll=room)
            K.cylinder(f"liq{s}{i}", (x + 0, y, 0.94 + h * 0.3), 0.055, h * 0.55, K.mat_emit(f"liq{s}{i}", c, 1.2), verts=24,
                       coll=room)
            if i % 3 == 0:
                K.sphere(f"flask{s}{i}", (x - s * 0.25, y + 0.25, 1.05), 0.1, glass, coll=room, seg=24)
    # tabel unsur abstrak (kotak warna, tanpa teks)
    grid = []
    gm = [K.mat_emit(f"el{k}", c, 0.7) for k, c in enumerate(cols)]
    for r in range(6):
        for cidx in range(14):
            if r < 2 and 2 <= cidx <= 11:
                continue
            grid.append((-2.45 + cidx * 0.36, D / 2 - 0.03, 1.4 + (5 - r) * 0.3, 0.32, 0.02, 0.26, (r + cidx // 3) % 5))
    K.boxes_mesh("ptable", grid, gm, room)
    K.box("hood", (0, D / 2 - 0.5, 0.45), (2.0, 0.8, 0.9), bench, coll=room)
    for y in (-4, -1, 2, 5):
        K.box(f"tl{y}", (0, y, H - 0.02), (0.3, 2.0, 0.03), K.mat_emit("tl", (0.9, 0.97, 1.0), 4), coll=room)
    K.light_area("ceil", (0, 0.5, H - 0.1), 2.0, 350, (0.88, 0.95, 1.0), size_y=10, coll=room)
    _key((-2.2, -5.8, 2.3), (0, -1.5, 1.3), size=1.6, energy=110, color=(1.0, 0.93, 0.85), coll=room)
    _fogroom(room, W, D, H, Y0, 0.006, (0.9, 0.95, 1.0))
    _finish(fmt, (0.2, -6.0, 1.6), (0, 2.8, 1.3), exposure=-0.2, bloom=0.55)
    return dict(stages={"center": (0, -1.5, 0), "left": (-1.4, -1.9, 0), "right": (1.4, -1.9, 0)}, fg=fg,
                notes="Lab sains: meja lab, gelas kimia berwarna, tabel unsur abstrak, lampu TL dingin.")


# ============================================================ 43. OBSERVATORIUM (astronomi, sains, filsafat, renungan)
def observatory(fmt):
    """Kubah observatorium malam: teleskop besar menghadap celah kubah terbuka ke langit berbintang, lampu merah malam."""
    K.world_hdri("qwantani_night_puresky", strength=0.14, rot_deg=40, tint=(0.45, 0.6, 1.0))
    room, fg = K.collection("OBS"), K.collection("FG")
    R = 7.0
    floor = K.mat_pbr("ofloor", "concrete_tiles", scale=1.0, tint=(0.3, 0.3, 0.33), rough_mult=0.9)
    K.cylinder("ofloor", (0, 2.0, -0.05), R, 0.1, floor, verts=96, coll=room)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R, depth=3.0, location=(0, 2.0, 1.5), end_fill_type="NOTHING")
    w = bpy.context.object
    w.data.materials.append(K.mat_basic("owall", (0.18, 0.18, 0.2), 0.6))
    w.modifiers.new("solid", "SOLIDIFY").thickness = 0.2
    K._to(w, room)
    # cangkang kubah dengan celah membuka ke langit (+Y)
    import bmesh
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R, location=(0, 2.0, 3.0))
    sh = bpy.context.object
    bm = bmesh.new()
    bm.from_mesh(sh.data)
    from mathutils import Vector
    for cx, nx in ((1.5, 1.0), (-1.5, 1.0)):       # potong bersih tepi celah
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector((cx, 0, 0)), plane_no=Vector((nx, 0, 0)))
    kill = [f for f in bm.faces if f.calc_center_median().z < -0.01
            or (abs(f.calc_center_median().x) < 1.5 and f.calc_center_median().y > 0)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(sh.data)
    bm.free()
    bpy.ops.object.shade_smooth()
    sh.data.materials.append(K.mat_basic("domeshell", (0.22, 0.23, 0.25), 0.5, metal=0.6))
    sh.modifiers.new("solid", "SOLIDIFY").thickness = 0.15
    K._to(sh, room)
    dome = K.mat_basic("dome", (0.35, 0.36, 0.38), 0.4, metal=0.8)
    for z in (4.2, 6.0, 7.6):
        r = math.sqrt(max(0.1, R * R - (z - 3.0) ** 2))
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.05, location=(0, 2.0, z))
        t = bpy.context.object
        t.data.materials.append(dome)
        K._to(t, room)
    # teleskop
    steel = K.mat_basic("tsteel", (0.86, 0.86, 0.88), 0.35, metal=0.2)
    dark = K.mat_basic("tdark", (0.04, 0.04, 0.05), 0.4)
    K.cylinder("pier", (0, 3.4, 0.9), 0.35, 1.8, dark, coll=room)
    K.box("mount", (0, 3.4, 1.95), (0.6, 0.5, 0.35), dark, coll=room)
    K.cylinder("tube", (0, 4.2, 3.0), 0.42, 4.2, steel, rot=(math.radians(-55), 0, 0), coll=room)
    K.cylinder("tube_ring", (0, 5.25, 4.5), 0.46, 0.18, dark, rot=(math.radians(-55), 0, 0), coll=room)
    K.cylinder("eyepiece", (0, 2.6, 1.85), 0.06, 0.3, dark, rot=(math.radians(-55), 0, 0), coll=room)
    for a in range(0, 360, 60):     # pagar tangga melingkar
        x, y = math.cos(math.radians(a)) * 2.2, 3.4 + math.sin(math.radians(a)) * 2.2
        if y < 2.0:
            continue
        K.cylinder(f"rail{a}", (x, y, 0.5), 0.025, 1.0, steel, coll=room)
    for a in (200, 340):
        x, y = math.cos(math.radians(a)) * (R - 0.4), 2.0 + math.sin(math.radians(a)) * (R - 0.4)
        K.light_point(f"red{a}", (x, y, 0.3), 20, (1.0, 0.08, 0.05), radius=0.1, coll=room)
    chart = _tex("star_chart", screens.world_map, land=(150, 180, 255), glow=True, grid=True, bg=(4, 6, 18))
    K.box("odesk", (-4.6, 2.4, 0.4), (0.9, 1.6, 0.8), K.mat_pbr("odesk", "dark_wood", scale=1.0, tint=(0.35, 0.24, 0.16)),
          rot=(0, 0, 0.35), coll=room)
    K.plane("ochart", (-4.6, 2.4, 0.81), (0.8, 1.4), K.mat_image_emit("ochart", chart, 0.5), rot=(0, 0, 0.35), coll=room)
    K.light_point("odesk_red", (-4.4, 2.2, 1.3), 25, (1.0, 0.12, 0.08), radius=0.08, coll=room)
    K.light_spot("star", (0, 9.0, 9.0), (0, 0, 0), 600, (0.6, 0.7, 1.0), angle=45, blend=0.6, coll=room)
    _key((-4.6, -1.2, 2.2), (-1.6, -0.6, 1.3), size=1.2, energy=60, color=(0.75, 0.82, 1.0), coll=room)
    K.light_area("tele_fill", (-2.0, 1.5, 2.5), 1.5, 60, (0.7, 0.8, 1.0), coll=room)
    _finish(fmt, (-3.6, -3.2, 1.5), (0.6, 4.0, 3.2), exposure=0.3, bloom=0.7, lens_v=18, lens_h=24)
    return dict(stages={"center": (-1.6, -0.6, 0), "left": (-2.6, -0.4, 0), "right": (-0.6, -0.9, 0)}, fg=fg,
                notes="Observatorium: teleskop besar, kubah terbuka ke langit berbintang, lampu merah malam.")


# ============================================================ 44. PERPUSTAKAAN KLASIK ISLAM (sejarah Islam, ilmu, peradaban)
def islamic_library(fmt):
    """Perpustakaan klasik bergaya Timur Tengah (generik, bukan bangunan nyata): lengkung runcing, rak manuskrip,
    lentera kuningan, karpet bermotif, astrolab, cahaya matahari dari jendela kisi. TANPA figur."""
    K.world_color((0.02, 0.015, 0.01))
    room, fg = K.collection("ILIB"), K.collection("FG")
    W = 10.0 if fmt == "vertical" else 15.0
    D, H, Y0 = 16.0, 7.0, -7.5
    floor = K.mat_pbr("ilfloor", "terracotta_floor_tiles", scale=1.0, tint=(0.6, 0.45, 0.32))
    wall = K.mat_pbr("ilwall", "white_sandstone_bricks", scale=1.0, tint=(0.75, 0.62, 0.46))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("ilceil", (0.3, 0.22, 0.14), 0.8))
    K.plane("icarpet", (0, 1.5, 0.006), (3.4, 9.0), K.mat_pbr("icarp", "dirty_carpet", scale=1.0, tint=(0.4, 0.1, 0.06)),
            coll=room, uv_scale=(1, 3))
    K.plane("icarpet_b", (0, 1.5, 0.004), (3.7, 9.3), K.mat_basic("icb", (0.12, 0.18, 0.3), 0.8), coll=room)
    stone = K.mat_pbr("iarch", "sandstone_blocks_04", scale=1.0, tint=(0.8, 0.66, 0.5))
    for i, y in enumerate((-2.0, 2.0, 6.0)):
        for s in (-1, 1):
            K.box(f"ipier{i}{s}", (s * 2.6, y, 2.4), (0.6, 0.6, 4.8), stone, coll=room)
        _arch_curve(f"iarch{i}", 0, y, 5.2, 2.0, 4.8, 0.28, stone, room, pointed=True)
    for s in (-1, 1):
        for k, y in enumerate((0.0, 4.0)):
            bookshelf(room, s * (W / 2 - 0.3), y, 3.2, 3.4, facing=-s, seed=70 + k + (s > 0) * 5, rot_z=s * math.pi / 2,
                      gold_trim=True)
    # jendela kisi (mashrabiya) di dinding belakang: panel cahaya + kisi kayu
    K.plane("iwin", (0, D / 2 - 0.02, 3.4), (2.6, 3.6), K.mat_emit("iwinl", (1.0, 0.85, 0.6), 3.0), rot=(math.pi / 2, 0, 0),
            coll=room)
    lat = []
    for i in range(13):
        lat.append((-1.3 + i * 0.217, D / 2 - 0.08, 3.4, 0.04, 0.04, 3.6, 0))
    for j in range(17):
        lat.append((0, D / 2 - 0.08, 1.6 + j * 0.225, 2.6, 0.04, 0.04, 0))
    K.boxes_mesh("lattice", lat, [K.mat_basic("latw", (0.18, 0.1, 0.05), 0.6)], room)
    _arch_curve("iwin_arch", 0, D / 2 - 0.1, 2.8, 1.0, 5.2, 0.15, stone, room, pointed=True)
    K.light_area("sunwin", (0, D / 2 + 0.5, 4.0), 2.5, 2500, (1.0, 0.82, 0.55), rot=(math.radians(-70), 0, 0), coll=room)
    # meja baca rendah + manuskrip + astrolab
    wood = K.mat_pbr("iwood", "dark_wood", scale=1.0, tint=(0.45, 0.28, 0.15))
    K.box("ltable", (1.3, 3.0, 0.3), (1.4, 0.8, 0.06), wood, coll=room)
    for dx in (-0.6, 0.6):
        K.box(f"ltleg{dx}", (1.3 + dx, 3.0, 0.14), (0.08, 0.7, 0.28), wood, coll=room)
    K.box("manus", (1.1, 3.0, 0.345), (0.45, 0.32, 0.03), K.mat_basic("vell", (0.85, 0.75, 0.55), 0.8), coll=room)
    brass = K.mat_gold("ibrass", 0.3)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.015, location=(1.7, 3.05, 0.6), rotation=(math.pi / 2, 0, 0.3))
    a = bpy.context.object
    a.data.materials.append(brass)
    K._to(a, room)
    K.cylinder("astro_disc", (1.7, 3.05, 0.6), 0.19, 0.01, brass, rot=(math.pi / 2, 0, 0.3), coll=room)
    for k, (x, y) in enumerate(((-1.6, -0.5), (1.6, -0.5), (-1.6, 3.5), (1.6, 3.5))):
        _fit("brass_diya_lantern" if k % 2 else "Lantern_01", (x, y, 3.6), room, height=0.5)
        K.light_point(f"ilant{k}", (x, y, 3.4), 40, (1.0, 0.6, 0.25), radius=0.1, coll=room)
        K.cylinder(f"ichain{k}", (x, y, 5.2), 0.006, 3.0, brass, verts=8, coll=room)
    _key((-2.4, -6.0, 2.6), (0, -1.6, 1.3), size=1.8, energy=140, color=(1.0, 0.84, 0.62), coll=room)
    _fogroom(room, W, D, H, Y0, 0.012, (1.0, 0.85, 0.65))
    _finish(fmt, (0.2, -6.6, 1.6), (0, 4.0, 2.2), exposure=0.0, bloom=0.6)
    return dict(stages={"center": (0, -1.6, 0), "left": (-1.4, -2.0, 0), "right": (1.4, -2.0, 0)}, fg=fg,
                notes="Perpustakaan klasik (generik): lengkung runcing, rak manuskrip, jendela kisi, lentera kuningan. "
                      "Tanpa figur — aman untuk sejarah Islam.")


# ============================================================ 45. KEMAH KAFILAH MALAM (sejarah Islam, kisah — simbolis)
def desert_night_camp(fmt):
    """Kemah kafilah di gurun malam: bukit pasir bercahaya bulan, tenda kain, api unggun, peti & keranjang dagang,
    langit penuh bintang. Lanskap simbolis TANPA figur (aman untuk kisah para nabi)."""
    K.world_hdri("qwantani_night_puresky", strength=0.35, rot_deg=120)
    land, fg = K.collection("CAMP"), K.collection("FG")
    sand = K.mat_pbr("nsand", "sand_01", scale=1.0, tint=(0.75, 0.62, 0.5))
    K.terrain("ndunes", size=600, res=220, height=7.0, noise_scale=0.4, mat=sand, coll=land, seed=22, flatten_center=1.0,
              flat_radius=7)
    cloth = [K.mat_basic("tent1", (0.55, 0.42, 0.28), 0.9), K.mat_basic("tent2", (0.35, 0.12, 0.08), 0.9),
             K.mat_basic("tent3", (0.6, 0.55, 0.45), 0.9)]
    pole = K.mat_pbr("pole", "wood_table_worn", scale=1.0)
    for k, (x, y, w, d) in enumerate(((-4.0, 6.0, 3.0, 2.4), (3.6, 8.5, 3.6, 2.8), (-0.5, 13.0, 4.0, 3.0))):
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=w * 0.7, depth=2.0, location=(x, y, 1.0))
        t = bpy.context.object
        t.scale = (1.0, d / w, 1.0)
        t.data.materials.append(cloth[k % 3])
        K._to(t, land)
        K.cylinder(f"tpole{k}", (x, y, 1.0), 0.04, 2.1, pole, coll=land)
        K.plane(f"tdoor{k}", (x, y - d * 0.52, 0.55), (0.7, 0.9), K.mat_emit(f"tdl{k}", (1.0, 0.55, 0.2), 1.5),
                rot=(math.radians(80), 0, 0), coll=land)
        K.light_point(f"tlight{k}", (x, y - d * 0.4, 0.7), 60, (1.0, 0.55, 0.22), radius=0.3, coll=land)
    # api unggun
    fx, fy = 1.6, 2.2
    stone = K.mat_noise_rock("fstone", (0.12, 0.1, 0.09), (0.3, 0.27, 0.24))
    for a in range(8):
        K.sphere(f"fst{a}", (fx + math.cos(a * 0.785) * 0.45, fy + math.sin(a * 0.785) * 0.45, 0.06), 0.11, stone, coll=land, seg=12)
    K.sphere("flame", (fx, fy, 0.3), 0.22, K.mat_emit("flame", (1.0, 0.45, 0.1), 25), coll=land, seg=16)
    K.light_point("fire", (fx, fy, 0.6), 1200, (1.0, 0.5, 0.18), radius=0.25, coll=land)
    _fit("wicker_basket_01", (-1.8, 3.4, 0), land, height=0.45)
    _fit("wooden_crate_01", (-2.6, 4.2, 0), land, size=0.7, rot=(0, 0, 0.4))
    _fit("pot_enamel_01", (fx + 0.7, fy - 0.2, 0), land, height=0.25)
    _fit("brass_diya_lantern", (-1.2, 1.6, 0), land, height=0.35)
    K.light_point("lantern", (-1.2, 1.6, 0.3), 25, (1.0, 0.6, 0.25), radius=0.05, coll=land)
    K.light_sun((60, 0, 140), energy=0.25, color=(0.55, 0.65, 1.0), angle=0.6)      # cahaya bulan
    K.fog(density=0.0006, color=(0.45, 0.5, 0.75), size=(600, 560, 60), loc=(0, 320, 30), collection=land)
    _key((-2.2, -5.5, 2.2), (0, -0.8, 1.3), size=1.4, energy=70, color=(1.0, 0.65, 0.35), coll=land)
    _finish(fmt, (0.2, -6.0, 1.5), (0, 4.0, 1.7), exposure=-0.2, bloom=0.8)
    return dict(stages={"center": (0, -0.8, 0), "left": (-1.4, -1.2, 0), "right": (1.4, -1.2, 0)}, fg=fg,
                notes="Kemah kafilah malam: tenda, api unggun, langit berbintang. Simbolis, tanpa figur.")


# ============================================================ 46. SERAMBI FILSUF (filsafat, Yunani kuno, retorika)
def greek_stoa(fmt):
    """Serambi bertiang marmer di bukit Mediterania siang: kolom doric, tangga, pohon zaitun, laut biru di kejauhan."""
    K.world_hdri("kloofendal_43d_clear_puresky", strength=1.0, rot_deg=60)
    land, fg = K.collection("STOA"), K.collection("FG")
    marble = K.mat_pbr("smarble", "marble_01", scale=1.0, tint=(0.92, 0.88, 0.82), rough_mult=0.8)
    K.terrain("hill", size=500, res=160, height=6.0, noise_scale=0.3, loc=(0, 0, -1.2),
              mat=K.mat_pbr("sground", "dry_ground_rocks", scale=1.0, tint=(0.7, 0.6, 0.45)), coll=land, seed=5,
              flatten_center=1.0, flat_radius=12)
    K.box("platform", (0, 3.0, -0.3), (16, 14, 0.6), marble, coll=land)
    for k in range(3):
        K.box(f"step{k}", (0, -4.3 - k * 0.35, -0.45 - k * 0.2), (16, 0.6, 0.3), marble, coll=land)
    for i in range(7):
        x = -6.0 + i * 2.0
        for y in (2.0, 7.0):
            column(land, x, y, 5.2, 0.32, marble)
    K.box("entab", (0, 4.5, 5.45), (14.0, 6.0, 0.55), marble, coll=land)
    K.box("roof", (0, 4.5, 5.9), (14.2, 6.2, 0.35), K.mat_pbr("sroof", "clay_roof_tiles", scale=1.0, tint=(0.7, 0.4, 0.28)),
          coll=land)
    K.plane("sea", (0, 300, -20), (2000, 400), K.mat_basic("seab", (0.03, 0.16, 0.3), 0.08, spec=0.8), coll=land)
    for k, (x, y) in enumerate(((-7.5, -1.0), (7.0, 0.5), (-9.0, 9.0))):
        _fit(("island_tree_01", "island_tree_02", "island_tree_03")[k], (x, y, 0), land, height=4.0)
    K.light_sun((55, 0, 210), energy=4.0, color=(1.0, 0.92, 0.8), angle=0.8)
    K.fog(density=0.0008, color=(0.85, 0.9, 1.0), size=(1500, 1500, 200), loc=(0, 500, 90), collection=land)
    _finish(fmt, (0.2, -8.0, 1.5), (0, 3.0, 2.4), exposure=-0.4, bloom=0.4)
    return dict(stages={"center": (0, -1.5, 0), "left": (-1.6, -2.0, 0), "right": (1.6, -2.0, 0)}, fg=fg,
                notes="Serambi filsuf: kolom marmer, tangga, pohon zaitun, laut biru — filsafat & Yunani kuno.")


# ============================================================ 47. AULA KASTIL (sejarah Eropa, dewan perang, kerajaan)
def castle_hall(fmt):
    """Aula besar kastil abad pertengahan: meja panjang kayu dengan bangku, perapian menyala, perisai & panji di dinding,
    lampu gantung lilin, jendela tinggi bercahaya bulan."""
    K.world_color((0.006, 0.006, 0.008))
    room, fg = K.collection("CASTLE"), K.collection("FG")
    W = 11.0 if fmt == "vertical" else 16.0
    D, H, Y0 = 18.0, 9.0, -8.0
    floor = K.mat_pbr("cfloor", "monastery_stone_floor", scale=1.0, tint=(0.5, 0.47, 0.42))
    wall = K.mat_pbr("cwall", "stone_block_wall", scale=1.0, tint=(0.5, 0.47, 0.42))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("cceil", (0.06, 0.05, 0.04), 0.8))
    wood = K.mat_pbr("cwood", "dark_wooden_planks", scale=1.0, tint=(0.45, 0.32, 0.22))
    for y in range(-6, 9, 3):      # rangka atap kayu
        K.box(f"truss{y}", (0, y, H - 0.4), (W, 0.35, 0.45), wood, coll=room)
    K.box("table", (0, 3.0, 0.78), (1.3, 7.0, 0.1), wood, bevel=0.02, coll=room)
    for y in (0.2, 5.8):
        K.box(f"trest{y}", (0, y, 0.38), (1.0, 0.15, 0.76), wood, coll=room)
    for s in (-1, 1):
        K.box(f"bench{s}", (s * 1.05, 3.0, 0.45), (0.35, 6.6, 0.08), wood, coll=room)
        for y in (0.5, 5.5):
            K.box(f"bleg{s}{y}", (s * 1.05, y, 0.22), (0.3, 0.1, 0.44), wood, coll=room)
    for i in range(6):
        y = 0.8 + i * 1.0
        K.cylinder(f"candle{i}", (0.25 * (1 if i % 2 else -1), y, 0.93), 0.03, 0.22, K.mat_basic("wax", (0.9, 0.85, 0.7), 0.6),
                   verts=12, coll=room)
        K.sphere(f"cflame{i}", (0.25 * (1 if i % 2 else -1), y, 1.08), 0.02, K.mat_emit("cfl", (1.0, 0.6, 0.2), 40), coll=room, seg=8)
        K.light_point(f"cl{i}", (0.25 * (1 if i % 2 else -1), y, 1.15), 15, (1.0, 0.6, 0.25), radius=0.02, coll=room)
    _fit("wooden_barrels_01", (-W / 2 + 1.0, -1.5, 0), room, height=1.0)
    # perapian di dinding belakang
    fy = D / 2 - 0.4
    K.box("hearth", (0, fy, 1.4), (3.0, 0.8, 2.8), K.mat_pbr("hearth", "castle_brick_07", scale=1.0, tint=(0.45, 0.4, 0.35)), coll=room)
    K.box("hearth_hole", (0, fy - 0.35, 0.8), (1.8, 0.2, 1.4), K.mat_basic("soot", (0.01, 0.01, 0.01), 0.9), coll=room)
    K.box("mantel", (0, fy - 0.45, 2.3), (3.3, 0.3, 0.2), wood, coll=room)
    K.sphere("hfire", (0, fy - 0.45, 0.4), 0.45, K.mat_emit("hfire", (1.0, 0.45, 0.12), 18), coll=room, seg=16)
    K.light_point("hfirel", (0, fy - 1.0, 0.8), 1500, (1.0, 0.5, 0.18), radius=0.4, coll=room)
    for s in (-1, 1):
        for i in range(3):
            y = -2.0 + i * 4.0
            K.box(f"ban{s}{i}", (s * (W / 2 - 0.05), y, 5.0), (0.04, 1.1, 3.2), K.mat_basic(f"ban{i}", ((0.35, 0.03, 0.04),
                  (0.06, 0.1, 0.3), (0.1, 0.22, 0.08))[i], 0.8), coll=room)
            K.cylinder(f"shield{s}{i}", (s * (W / 2 - 0.1), y + 2.0, 3.0), 0.45, 0.06, K.mat_basic("shield", (0.4, 0.38, 0.35), 0.4,
                       metal=0.8), rot=(0, math.pi / 2, 0), coll=room)
            K.plane(f"cwin{s}{i}", (s * (W / 2 - 0.02), y + 2.0, 6.5), (0.8, 2.4), K.mat_emit("cwin", (0.6, 0.7, 1.0), 1.5),
                    rot=(math.pi / 2, 0, -s * math.pi / 2), coll=room)
    _fit("lantern_chandelier_01", (0, 3.0, H - 0.6), room, height=1.4)
    K.light_point("chand", (0, 3.0, H - 2.0), 300, (1.0, 0.65, 0.3), radius=0.6, coll=room)
    _key((-2.8, -7.0, 3.0), (0, -2.0, 1.3), size=2.0, energy=220, color=(1.0, 0.8, 0.6), coll=room)
    K.light_area("rim", (3.5, 0.0, 3.0), 1.5, 120, (0.6, 0.7, 1.0), coll=room)
    _fogroom(room, W, D, H, Y0, 0.012, (0.9, 0.85, 0.8))
    _finish(fmt, (0.3, -6.4, 1.65), (0, 4.0, 1.9), exposure=0.35, bloom=0.6)
    return dict(stages={"center": (0, -2.0, 0), "left": (-1.6, -2.4, 0), "right": (1.6, -2.4, 0)}, fg=fg,
                notes="Aula kastil: meja panjang, perapian menyala, perisai & panji, lilin, jendela bulan.")


# ============================================================ 48. DOJO JEPANG FEODAL (sejarah Jepang, disiplin, bushido)
def japan_dojo(fmt):
    """Dojo kayu gaya Jepang feodal (generik): lantai papan mengilap, panel shoji bercahaya, tiang kayu gelap,
    rak pedang, lentera kertas, taman maple di luar pintu geser terbuka."""
    K.world_hdri("kloofendal_misty_morning_puresky", strength=0.8, rot_deg=30)
    room, fg = K.collection("DOJO"), K.collection("FG")
    W = 10.0 if fmt == "vertical" else 15.0
    D, H, Y0 = 14.0, 4.2, -7.0
    floor = K.mat_pbr("jfloor", "oak_wood_planks", scale=1.0, tint=(0.6, 0.45, 0.3), rough_mult=0.4)
    wood = K.mat_basic("jdark", (0.06, 0.035, 0.02), 0.5)
    L = D / 2 - Y0
    cy = (D / 2 + Y0) / 2
    K.plane("jfloor", (0, cy, 0), (W, L), floor, coll=room, uv_scale=(W / 2, L / 2))
    K.plane("jceil", (0, cy, H), (W, L), K.mat_pbr("jceil", "wood_planks_grey", scale=1.0, tint=(0.4, 0.3, 0.2)), rot=(math.pi, 0, 0),
            coll=room)
    paper = K.mat_emit("shoji", (1.0, 0.93, 0.8), 1.6)
    grid = []
    for s in (-1, 1):                       # dinding shoji samping
        K.plane(f"shoji{s}", (s * W / 2, cy, H / 2), (L, H), paper, rot=(math.pi / 2, 0, s * math.pi / 2), coll=room)
        for k in range(int(L / 0.45) + 1):
            grid.append((s * (W / 2 - 0.03), Y0 + k * 0.45, H / 2, 0.04, 0.04, H, 0))
        for z in range(1, 9):
            grid.append((s * (W / 2 - 0.03), cy, z * H / 9, 0.04, L, 0.035, 0))
        for i in range(5):
            grid.append((s * (W / 2 - 0.2), -4.0 + i * 3.0, H / 2, 0.22, 0.22, H, 0))
    # dinding belakang: pintu geser terbuka ke taman
    for x in (-W / 2 + 1.6, W / 2 - 1.6):
        grid.append((x, D / 2, H / 2, 3.2, 0.12, H, 0))
    grid.append((0, D / 2, H - 0.35, W, 0.15, 0.7, 0))
    K.boxes_mesh("dojo_frame", grid, [wood], room)
    for s in (-1, 1):
        K.plane(f"backpanel{s}", (s * (W / 2 - 1.6), D / 2 - 0.08, H / 2), (3.0, H - 0.7), paper, rot=(math.pi / 2, 0, 0), coll=room)
    # taman di luar
    garden = K.collection("GARDEN")
    K.plane("garden", (0, D / 2 + 15, -0.2), (60, 30), K.mat_pbr("moss", "forest_floor", scale=1.0, tint=(0.4, 0.5, 0.3)),
            coll=garden)
    for k, (x, y) in enumerate(((-1.5, D / 2 + 5), (2.0, D / 2 + 8), (0.5, D / 2 + 12))):
        _fit(("island_tree_02", "island_tree_03", "island_tree_01")[k], (x, y, -0.2), garden, height=4.5)
    K.light_sun((40, 0, 160), energy=2.5, color=(1.0, 0.85, 0.7), angle=1.0)
    # rak pedang + lentera
    rack = K.mat_basic("rack", (0.12, 0.05, 0.03), 0.4)
    K.box("rack", (-2.6, D / 2 - 1.2, 0.8), (1.4, 0.3, 0.08), rack, coll=room)
    for i in range(3):
        K.box(f"katana{i}", (-2.6, D / 2 - 1.25, 0.9 + i * 0.18), (1.1, 0.03, 0.035), K.mat_basic("saya", (0.03, 0.02, 0.02), 0.2), coll=room)
    for s in (-1, 1):
        K.cylinder(f"jlan{s}", (s * 2.8, 1.0, 2.6), 0.22, 0.5, _translucent(f"jlp{s}", (1.0, 0.55, 0.25), 0.75), coll=room)
        K.light_point(f"jlanl{s}", (s * 2.8, 1.0, 2.6), 40, (1.0, 0.6, 0.3), radius=0.15, coll=room)
    K.plane("tatami", (0, 0.5, 0.004), (3.6, 1.8), K.mat_pbr("tatami", "wood_chips", scale=0.5, tint=(0.62, 0.6, 0.38)), coll=room)
    _key((-2.4, -5.8, 2.4), (0, -1.5, 1.3), size=1.6, energy=120, color=(1.0, 0.88, 0.7), coll=room)
    K.fog(density=0.008, color=(1.0, 0.95, 0.85), size=(W, L + 30, H * 3), loc=(0, cy + 10, H), collection=room)
    _finish(fmt, (0.2, -6.0, 1.55), (0, 4.0, 1.5), exposure=-0.1, bloom=0.5)
    return dict(stages={"center": (0, -1.5, 0), "left": (-1.4, -1.9, 0), "right": (1.4, -1.9, 0)}, fg=fg,
                notes="Dojo Jepang (generik): lantai kayu mengilap, shoji bercahaya, rak pedang, taman di luar.")


# ============================================================ 49. RUANG KELAS (pendidikan, anak, kisah sekolah)
def classroom(fmt):
    """Ruang kelas sekolah siang: papan tulis hijau, deretan meja & kursi, jendela besar bercahaya matahari, jam dinding."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=1.0, rot_deg=90)
    room, fg = K.collection("CLASS"), K.collection("FG")
    W = 9.0 if fmt == "vertical" else 13.0
    D, H, Y0 = 12.0, 3.4, -7.0
    floor = K.mat_pbr("clfloor", "laminate_floor_02", scale=1.0, tint=(0.7, 0.6, 0.48))
    wall = K.mat_basic("clwall", (0.78, 0.74, 0.62), 0.85)
    cy, L = _room(room, W, D, H, Y0, floor, wall, K.mat_basic("clceil", (0.85, 0.85, 0.82), 0.9))
    K.box("dado", (0, D / 2 - 0.02, 0.5), (W, 0.04, 1.0), K.mat_basic("dado", (0.35, 0.5, 0.45), 0.6), coll=room)
    board = _tex("chalkboard_kelas2", screens.wall_text, "AYO BELAJAR!", color=(235, 238, 228), w=1600, h=600)
    K.box("board_frame", (0, D / 2 - 0.04, 1.9), (3.8, 0.05, 1.55), K.mat_basic("bframe", (0.3, 0.2, 0.1), 0.6), coll=room)
    K.plane("board", (0, D / 2 - 0.07, 1.9), (3.6, 1.35), K.mat_basic("boardg", (0.05, 0.16, 0.1), 0.85), rot=(math.pi / 2, 0, 0),
            coll=room)
    K.plane("chalk", (0, D / 2 - 0.075, 2.0), (3.0, 1.1), K.mat_image_emit("chalk", board, 0.6), rot=(math.pi / 2, 0, 0), coll=room)
    # jendela kanan: lubang terang + kusen
    for i in range(3):
        y = -1.0 + i * 3.0
        K.plane(f"clwin{i}", (W / 2 - 0.02, y, 1.9), (2.2, 1.6), K.mat_emit("clwin", (1.0, 0.97, 0.9), 3.0),
                rot=(math.pi / 2, 0, -math.pi / 2), coll=room)
        sl = K.light_area(f"sun{i}", (W / 2 + 1.0, y, 2.6), 1.8, 600, (1.0, 0.9, 0.75), coll=room)
        K.look_at(sl, (0, y - 1.0, 0))
    desk = _fit("SchoolDesk_01", (-1.6, 1.0, 0), room, height=0.75)
    chair = _fit("SchoolChair_01", (-1.6, 1.6, 0), room, height=0.85)
    for r in range(3):
        for c in range(3):
            if r == 0 and c == 0:
                continue
            x, y = -1.6 + c * 1.6, 1.0 + r * 1.6
            _dup(desk, (x, y, 0), room)
            _dup(chair, (x, y + 0.6, 0), room)
    K.box("tdesk", (2.2, D / 2 - 1.6, 0.4), (1.4, 0.7, 0.8), K.mat_pbr("tdesk", "wood_table_worn", scale=1.0), coll=room)
    _fit("wall_clock", (-1.2, D / 2 - 0.05, 2.95), room, size=0.4, rot=(math.pi / 2, 0, 0))
    _fit("potted_plant_04", (-W / 2 + 0.6, D / 2 - 0.8, 0), room, height=1.1)
    K.light_area("ceil", (0, 1.0, H - 0.1), 2.0, 220, (1.0, 0.97, 0.92), size_y=8, coll=room)
    _key((-2.2, -5.8, 2.3), (0, -1.5, 1.3), size=1.6, energy=110, color=(1.0, 0.95, 0.88), coll=room)
    _fogroom(room, W, D, H, Y0, 0.004, (1.0, 0.97, 0.9))
    _finish(fmt, (0.2, -6.0, 1.6), (0, 3.0, 1.4), exposure=-0.3, bloom=0.4)
    return dict(stages={"center": (0, -1.5, 0), "left": (-1.4, -1.9, 0), "right": (1.4, -1.9, 0)}, fg=fg,
                notes="Ruang kelas siang: papan tulis hijau, meja-kursi berderet, sinar matahari dari jendela.")


# ============================================================ 50. GANG KAMPUNG (masyarakat nyata Indonesia, kisah warga)
def kampung_gang(fmt):
    """Gang sempit permukiman padat senja: dinding plester warna-warni, atap seng, jemuran, kabel listrik,
    pot tanaman, lampu jalan menyala, langit jingga."""
    K.world_hdri("industrial_sunset_02_puresky", strength=0.9, rot_deg=180)
    land, fg = K.collection("GANG"), K.collection("FG")
    K.plane("gang", (0, 15, 0), (3.2, 60), K.mat_pbr("gfloor", "concrete_pavers", scale=1.0, tint=(0.55, 0.52, 0.48)), coll=land,
            uv_scale=(1.5, 25))
    cols = [(0.75, 0.55, 0.35), (0.45, 0.6, 0.55), (0.8, 0.75, 0.6), (0.55, 0.42, 0.5), (0.85, 0.7, 0.4), (0.5, 0.55, 0.65)]
    plaster = [K.mat_pbr(f"plast{k}", "white_plaster_rough_01", scale=1.0, tint=c) for k, c in enumerate(cols)]
    zinc = K.mat_pbr("zinc", "rusty_corrugated_iron", scale=1.0, tint=(0.6, 0.55, 0.5))
    rnd = random.Random(9)
    y = -6.0
    k = 0
    while y < 40:
        dep = rnd.uniform(3.0, 5.0)
        for s in (-1, 1):
            h = rnd.uniform(2.8, 5.6)
            x = s * (1.6 + 1.6)
            K.box(f"house{k}{s}", (x, y + dep / 2, h / 2), (3.2, dep - 0.1, h), plaster[(k + (s > 0) * 3) % 6], coll=land)
            K.box(f"roof{k}{s}", (s * 2.6, y + dep / 2, h + 0.1), (2.2, dep + 0.2, 0.06), zinc, rot=(0, s * 0.18, 0), coll=land)
            K.box(f"door{k}{s}", (s * 1.62, y + dep / 2, 0.95), (0.05, 0.8, 1.9),
                  K.mat_basic(f"door{k}", (0.25, 0.15, 0.08) if k % 2 else (0.1, 0.25, 0.3), 0.6), coll=land)
            if rnd.random() < 0.6:
                K.plane(f"win{k}{s}", (s * 1.58, y + dep / 2 + 1.0, 2.0), (0.7, 0.8),
                        K.mat_emit(f"winl{k}{s}", (1.0, 0.75, 0.45), rnd.uniform(1.0, 3.0)), rot=(math.pi / 2, 0, -s * math.pi / 2),
                        coll=land)
        y += dep
        k += 1
    # jemuran & kabel
    cloth = [K.mat_basic(f"cloth{c}", col, 0.9) for c, col in enumerate([(0.7, 0.1, 0.1), (0.1, 0.3, 0.6), (0.9, 0.9, 0.85),
                                                                       (0.2, 0.5, 0.2), (0.8, 0.6, 0.1)])]
    for j, yy in enumerate((3.0, 8.5, 15.0)):
        K.box(f"line{j}", (0, yy, 2.7), (3.2, 0.01, 0.01), K.mat_basic("wire", (0.02, 0.02, 0.02), 0.5), coll=land)
        for i in range(5):
            K.box(f"cl{j}{i}", (-1.2 + i * 0.6, yy, 2.4), (0.4, 0.02, rnd.uniform(0.4, 0.6)), cloth[(i + j) % 5], coll=land)
    for j in range(4):
        z = 4.8 + j * 0.25
        K.box(f"cable{j}", (0, 10 + j * 0.5, z), (0.012, 50, 0.012), K.mat_basic("cable", (0.01, 0.01, 0.01), 0.5),
              rot=(0.02 * j, 0, 0), coll=land)
    pot = _fit("potted_plant_01", (-1.3, 1.5, 0), land, height=0.7)
    _dup(pot, (1.3, 4.0, 0), land)
    _dup(pot, (-1.3, 7.0, 0), land)
    _fit("exterior_aircon_unit", (1.55, 2.5, 2.4), land, size=0.7, rot=(0, 0, -math.pi / 2))
    _fit("trashbag", (1.2, 0.2, 0), land, height=0.5)
    _fit("street_lamp_02", (-1.4, 5.5, 0), land, height=4.0)
    K.light_point("lamp", (-1.0, 5.5, 3.8), 400, (1.0, 0.65, 0.3), radius=0.15, coll=land)
    K.light_sun((12, 0, 180), energy=1.5, color=(1.0, 0.6, 0.35), angle=2.0)
    K.fog(density=0.012, color=(1.0, 0.75, 0.55), size=(12, 80, 20), loc=(0, 30, 8), collection=land)
    _key((-1.2, -5.0, 2.2), (0, -1.0, 1.3), size=1.2, energy=90, color=(1.0, 0.75, 0.55), coll=land)
    _finish(fmt, (0.1, -5.6, 1.55), (0, 6.0, 1.9), exposure=0.0, bloom=0.5)
    return dict(stages={"center": (0, -1.0, 0), "left": (-0.8, -1.3, 0), "right": (0.8, -1.3, 0)}, fg=fg,
                notes="Gang kampung senja: rumah plester warna-warni, atap seng, jemuran, kabel, lampu jalan.")


# ============================================================ 51. GARASI STARTUP (bisnis rintisan, teknologi, biografi)
def startup_garage(fmt):
    """Garasi rintisan malam: lantai beton, pintu gulung, meja kerja dengan laptop & monitor berpendar, papan tulis
    berisi sketsa, lampu tali hangat, sofa bekas, peti kayu."""
    K.world_color((0.006, 0.006, 0.008))
    room, fg = K.collection("GARAGE"), K.collection("FG")
    W = 8.0 if fmt == "vertical" else 12.0
    D, H, Y0 = 11.0, 3.2, -6.5
    floor = K.mat_pbr("gfl", "concrete_floor_worn_001", scale=1.0, tint=(0.5, 0.5, 0.5), rough_mult=0.7)
    wall = K.mat_pbr("gwall", "red_brick", scale=1.0, tint=(0.55, 0.42, 0.36))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("gceil", (0.12, 0.12, 0.12), 0.9))
    # pintu gulung di belakang (panel bergaris)
    slats = [(0, D / 2 - 0.05, 0.15 + i * 0.12, 4.6, 0.05, 0.1, i % 2) for i in range(24)]
    K.boxes_mesh("rolldoor", slats, [K.mat_basic("rd1", (0.5, 0.52, 0.55), 0.4, metal=0.8),
                                    K.mat_basic("rd2", (0.42, 0.44, 0.47), 0.4, metal=0.8)], room)
    # meja kerja + layar
    wood = K.mat_pbr("gdesk", "wood_planks_grey", scale=1.0, tint=(0.6, 0.5, 0.4))
    dx, dy = -1.6, 2.6
    K.box("gdesk", (dx, dy, 0.74), (2.2, 0.8, 0.05), wood, coll=room)
    for ox in (-1.0, 1.0):
        K.box(f"gleg{ox}", (dx + ox, dy, 0.37), (0.06, 0.7, 0.74), K.mat_basic("gleg", (0.1, 0.1, 0.1), 0.4, metal=0.8), coll=room)
    _fit("classic_laptop", (dx + 0.5, dy - 0.05, 0.765), room, size=0.35, rot=(0, 0, 0.2))
    code = _tex("g_code", screens.chart, up=True, seed=88, title="v0.1", accent=(80, 200, 255), candles=False)
    K.box("monitor", (dx - 0.4, dy + 0.2, 1.1), (0.7, 0.04, 0.42), K.mat_basic("mon", (0.02, 0.02, 0.02), 0.3), coll=room)
    K.plane("mon_s", (dx - 0.4, dy + 0.175, 1.1), (0.66, 0.38), K.mat_image_emit("gmon", code, 1.6), rot=(math.pi / 2, 0, 0), coll=room)
    K.light_area("monglow", (dx - 0.4, dy - 0.3, 1.1), 0.6, 15, (0.5, 0.8, 1.0), coll=room)
    _fit("modern_arm_chair_01", (dx, dy - 0.8, 0), room, height=0.9, rot=(0, 0, 0.2))
    # papan tulis dengan sketsa
    sk_img = _tex("g_board_v2", screens.wall_text, "IDE - PROTOTIPE - UJI - ULANGI", color=(40, 60, 140), w=1600, h=600)
    K.box("wb", (1.8, D / 2 - 0.35, 1.5), (2.0, 0.04, 1.2), K.mat_basic("wb", (0.9, 0.9, 0.9), 0.3), coll=room)
    K.plane("wb_t", (1.8, D / 2 - 0.375, 1.55), (1.8, 0.7), K.mat_image_emit("wbt", sk_img, 0.25), rot=(math.pi / 2, 0, 0), coll=room)
    _fit("sofa_02", (W / 2 - 1.0, 1.0, 0), room, size=1.9, rot=(0, 0, math.pi / 2))
    _fit("metal_tool_chest", (-W / 2 + 0.5, 0.0, 0), room, height=1.0, rot=(0, 0, math.pi / 2))
    _fit("wooden_crate_02", (W / 2 - 0.7, 3.4, 0), room, size=0.7)
    _fit("industrial_storage_cart", (-W / 2 + 0.6, 4.0, 0), room, height=1.5, rot=(0, 0, math.pi / 2))
    bulbs = K.mat_emit("bulb", (1.0, 0.7, 0.35), 25)
    for i in range(24):           # lampu tali melengkung
        t = i / 23
        x = -W / 2 + 0.6 + t * (W - 1.2)
        z = H - 0.35 - math.sin(t * math.pi) * 0.5
        K.sphere(f"sb{i}", (x, 1.5, z), 0.035, bulbs, coll=room, seg=10)
    K.light_area("string", (0, 1.5, H - 0.7), 5.0, 120, (1.0, 0.7, 0.4), size_y=0.3, coll=room)
    _key((-2.2, -5.4, 2.3), (0, -1.3, 1.3), size=1.4, energy=110, color=(1.0, 0.85, 0.65), coll=room)
    K.light_area("rim", (2.4, 0.5, 2.0), 1.0, 60, (0.5, 0.75, 1.0), coll=room)
    _fogroom(room, W, D, H, Y0, 0.012, (1.0, 0.9, 0.8))
    _finish(fmt, (0.2, -5.6, 1.55), (0, 2.8, 1.3), exposure=0.1, bloom=0.55)
    return dict(stages={"center": (0, -1.3, 0), "left": (-1.2, -1.6, 0), "right": (1.2, -1.6, 0)}, fg=fg,
                notes="Garasi startup: pintu gulung, meja kerja berlayar, papan ide, lampu tali, sofa bekas.")


ENVS4 = {"don_study": don_study, "elite_lounge": elite_lounge, "interrogation_room": interrogation_room,
         "war_room": war_room, "bank_vault": bank_vault, "detective_office": detective_office, "science_lab": science_lab,
         "observatory": observatory, "islamic_library": islamic_library, "desert_night_camp": desert_night_camp,
         "greek_stoa": greek_stoa, "castle_hall": castle_hall, "japan_dojo": japan_dojo, "classroom": classroom,
         "kampung_gang": kampung_gang, "startup_garage": startup_garage}

GENRE_ENVS4 = {
    "elite": ["don_study", "elite_lounge"], "power": ["don_study", "throne_hall"], "influence": ["elite_lounge", "media_room"],
    "manipulation": ["interrogation_room", "don_study"], "crime": ["interrogation_room", "detective_office"],
    "mystery": ["detective_office", "misty_forest"], "warfare": ["war_room", "battlefield_ruins", "castle_hall"],
    "finance": ["bank_vault", "trading_room"], "science": ["science_lab", "observatory"], "space": ["observatory", "space_planet"],
    "islamic_history": ["islamic_library", "desert_night_camp", "sacred_courtyard"],
    "prophets_symbolic": ["desert_night_camp", "sacred_courtyard"], "philosophy": ["greek_stoa", "elite_library"],
    "european_history": ["castle_hall", "throne_hall"], "japan_history": ["japan_dojo"], "education": ["classroom", "lecture_hall"],
    "society": ["kampung_gang", "warung_kopi", "pasar_tradisional"], "startup": ["startup_garage", "office_open"],
    "biography": ["startup_garage", "home_living", "don_study"],
}
