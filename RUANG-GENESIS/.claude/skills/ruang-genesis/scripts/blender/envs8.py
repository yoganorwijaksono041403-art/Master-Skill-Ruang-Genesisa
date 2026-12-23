"""RUANG GENESIS — lingkungan gelombang B: dunia kerja & industri yang belum tercakup.

meeting_room (ruang rapat korporat elite), shipyard (galangan kapal), construction_site (proyek konstruksi).
Geometri prosedural + tekstur/model Poly Haven (CC0) yang sama dengan lingkungan lain (diunduh otomatis ke
assets/cache/polyhaven). Tanpa senjata & alkohol. Variasi waktu/cuaca tetap lewat shot.env_variant.
"""
from __future__ import annotations

import math
import random

import bpy

import envkit as K
import screens
from envs import _tex, city_blocks, water_mat
from envs2 import _key, _room
from envs3 import _dup, _finish, _fit, _sign


# ============================================================ B1. RUANG RAPAT
def meeting_room(fmt):
    """Ruang rapat korporat elite: meja panjang kayu gelap, kursi kulit, layar grafik, jendela kota malam, aksen emas."""
    K.world_color((0.008, 0.009, 0.012))
    room, fg = K.collection("MEET"), K.collection("FG")
    W = 7.0 if fmt == "vertical" else 11.0
    D, H, Y0 = 9.0, 3.2, -6.0
    floor = K.mat_pbr("mfloor", "dark_wooden_planks", scale=1.0, tint=(0.55, 0.45, 0.38), rough_mult=0.7)
    wall = K.mat_pbr("mwall", "dark_paneled_wood", scale=1.0, tint=(0.55, 0.5, 0.46))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("mceil", (0.05, 0.05, 0.055), 0.8))
    back = D / 2
    gold = K.mat_gold("mgold", rough=0.25)
    bw = bpy.data.objects.get("backwall")          # dinding belakang diganti kaca agar kota terlihat
    if bw:
        bpy.data.objects.remove(bw, do_unlink=True)
    # dinding kaca kota di belakang (menggantikan sebagian dinding belakang)
    K.plane("mglass", (0, back - 0.02, H / 2), (W - 1.2, H - 0.3), K.mat_glass("mglass_m", tint=(0.8, 0.85, 0.95)),
            rot=(math.pi / 2, 0, 0), coll=room)
    city_blocks(room, origin=(0, back + 60, -40), span=(240, 60), n=60, hmin=30, hmax=110, seed=21,
                clear_radius=0, gold=0.25, wmin=8, wmax=18)
    # meja rapat panjang + bingkai emas
    tbl_y, tbl_len = 1.4, 3.6
    K.box("mtable", (0, tbl_y, 0.74), (1.3, tbl_len, 0.06), K.mat_pbr("mtbl", "dark_wood", scale=1.0), bevel=0.01, coll=room)
    K.box("mtable_trim", (0, tbl_y, 0.705), (1.34, tbl_len + 0.04, 0.012), gold, coll=room)
    for s in (-1, 1):
        K.box(f"mtable_leg{s}", (0, tbl_y + s * (tbl_len / 2 - 0.4), 0.36), (0.5, 0.12, 0.72),
              K.mat_basic("mleg", (0.03, 0.03, 0.03), 0.4, metal=0.6), coll=room)
    chair = _fit("modern_arm_chair_01", (-1.05, tbl_y - 1.1, 0), room, size=0.85, rot=(0, 0, -math.pi / 2))
    for i, y in enumerate((tbl_y - 1.1, tbl_y, tbl_y + 1.1)):
        if i:
            _dup(chair, (-1.05, y, 0), room, rot=(0, 0, -math.pi / 2))
        _dup(chair, (1.05, y, 0), room, rot=(0, 0, math.pi / 2))
    # map & laptop di meja (tanpa minuman beralkohol)
    _fit("classic_laptop", (0.3, tbl_y - 0.8, 0.77), room, size=0.35, rot=(0, 0, math.pi))
    _fit("decorative_book_set_01", (-0.25, tbl_y + 0.6, 0.77), room, size=0.3)
    # layar grafik di dinding samping kiri + papan nama emas
    img = _tex("meet_chart", screens.chart, title="KUARTAL", up=True, seed=7, accent=(212, 167, 60))
    K.plane("mscreen", (-W / 2 + 0.02, 0.6, 1.7), (2.4, 1.35), K.mat_image_emit("mscreen_m", img, 1.6),
            rot=(math.pi / 2, 0, -math.pi / 2), coll=room)
    _sign("msign", "RUANG GENESIS", (W / 2 - 0.02, 0.6, 2.35), (2.2, 0.55), (math.pi / 2, 0, math.pi / 2), room)
    for x in (-1.2, 0, 1.2):
        K.cylinder(f"mpend{x}", (x * 0.6, tbl_y, 2.6), 0.22, 0.04, K.mat_emit(f"mpend_e{x}", (1.0, 0.8, 0.55), 6), verts=32, coll=room)
        K.light_point(f"mpl{x}", (x * 0.6, tbl_y, 2.5), 45, (1.0, 0.78, 0.5), radius=0.2, coll=room)
    _fit("potted_plant_04", (W / 2 - 0.5, back - 0.6, 0), room, height=1.4)
    _key((-2.2, -4.6, 2.4), (0, -0.6, 1.2), size=2.0, energy=140, color=(1.0, 0.86, 0.7), coll=room)
    K.light_area("mrim", (2.6, 2.6, 2.6), 1.5, 90, (1.0, 0.75, 0.4), coll=room)
    K.fog(density=0.003, color=(1.0, 0.9, 0.78), size=(W - 0.2, D - Y0 - 0.2, H - 0.1), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _fit("planter_box_02", (-W / 2 + 0.8, -4.4, 0), fg, size=1.0)
    _finish(fmt, (0.4, -5.4, 1.55), (0, 1.2, 1.1), exposure=0.45, bloom=0.4)
    return dict(stages={"center": (0, -1.2, 0), "left": (-1.3, -1.0, 0), "right": (1.3, -1.0, 0), "meja": (0, 0.2, 0)},
                fg=fg, notes="Ruang rapat elite: meja panjang kayu gelap bertepi emas, kursi kulit, layar grafik, kota malam.")


# ============================================================ B2. GALANGAN KAPAL
def shipyard(fmt):
    """Galangan kapal senja: lambung kapal baja di dok, crane gantri kuning, kontainer, dermaga beton, air pelabuhan."""
    K.world_hdri("industrial_sunset_02_puresky", strength=0.6, rot_deg=180, bg_strength=0.9)
    land, fg = K.collection("YARD"), K.collection("FG")
    concrete = K.mat_pbr("ycon", "hangar_concrete_floor", scale=2.0, tint=(0.8, 0.78, 0.75))
    K.plane("ydock", (0, 7, 0), (70, 72), concrete, coll=land, uv_scale=(14, 14))
    K.plane("ywater", (0, 75, -1.2), (400, 70), water_mat("ywater_m", color=(0.02, 0.05, 0.07)), coll=land)
    steel = K.mat_pbr("yhull", "rusty_metal_02", scale=2.0, tint=(0.45, 0.5, 0.55))
    paint = K.mat_basic("yhull_red", (0.38, 0.06, 0.05), 0.6)
    # lambung kapal (bagian atas baja, bawah cat merah anti-fouling) di atas balok penyangga
    hx, hy, hl = 6.0, 30.0, 34.0
    K.box("yhull_up", (hx, hy, 6.5), (7.0, hl, 5.0), steel, bevel=0.3, coll=land)
    K.box("yhull_low", (hx, hy, 2.6), (6.2, hl - 2.0, 2.8), paint, bevel=0.4, coll=land)
    K.box("ybridge", (hx, hy + hl / 2 - 5, 11.0), (5.5, 5.0, 4.0), K.mat_basic("ywhite", (0.75, 0.74, 0.7), 0.5), coll=land)
    for i in range(7):
        K.box(f"yblock{i}", (hx, hy - hl / 2 + 3 + i * 4.6, 0.6), (5.0, 1.0, 1.2), K.mat_pbr("yblk", "wood_planks_grey", scale=1.0),
              coll=land)
    # crane gantri kuning (kaki & balok atas)
    yellow = K.mat_basic("ycrane", (0.85, 0.62, 0.08), 0.45, metal=0.3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box(f"ygleg{sx}{sy}", (hx + sx * 9, hy + sy * 3, 11), (1.0, 1.0, 22), yellow, coll=land)
    for sy in (-1, 1):
        K.box(f"ygbeam{sy}", (hx, hy + sy * 3, 22.4), (20, 1.2, 1.6), yellow, coll=land)
    K.box("ygtrolley", (hx + 2, hy, 21.0), (2.4, 7.0, 1.6), K.mat_basic("ytrol", (0.2, 0.2, 0.22), 0.5), coll=land)
    K.cylinder("ygcable", (hx + 2, hy, 16.5), 0.05, 8.0, K.mat_basic("ycab", (0.05, 0.05, 0.05), 0.4), verts=8, coll=land)
    # tumpukan kontainer berwarna
    rnd = random.Random(31)
    cols = [(0.55, 0.12, 0.08), (0.08, 0.22, 0.42), (0.12, 0.35, 0.18), (0.6, 0.45, 0.1), (0.25, 0.25, 0.28)]
    for i in range(10):
        c = cols[rnd.randrange(len(cols))]
        x, y, z = -9 - (i % 2) * 2.6, 10 + (i // 4) * 6.4, 1.3 + ((i // 2) % 2) * 2.6
        K.box(f"ycont{i}", (x, y, z), (2.44, 6.06, 2.59),
              K.mat_pbr(f"ycont_m{i}", "rusty_corrugated_iron", scale=1.0, tint=c), coll=land)
    lamp = _fit("street_lamp_02", (-3.5, 6.0, 0), land, height=6.0)
    _dup(lamp, (-3.5, 20.0, 0), land)
    _fit("wooden_crate_02", (-2.6, 2.5, 0), land, size=1.0)
    _fit("industrial_storage_cart", (2.4, 3.0, 0), land, size=1.4, rot=(0, 0, 0.4))
    _fit("lifebuoy", (-3.4, 0.4, 0.9), land, size=0.7, rot=(math.pi / 2, 0, 0))
    K.light_sun((80, 0, 245), energy=3.2, color=(1.0, 0.68, 0.4), angle=2.0)
    _key((-4, -8, 3), (0, -1, 1.2), size=2.5, energy=160, color=(1.0, 0.82, 0.6), coll=land)
    K.fog(density=0.0003, color=(1.0, 0.78, 0.6), size=(400, 400, 80), loc=(0, 120, 30), collection=land)
    _fit("wooden_crate_01", (3.2, -4.6, 0), fg, size=1.1)
    _finish(fmt, (-0.5, -10.0, 1.7), (1.5, 10, 4.0), exposure=0.1, bloom=0.3)
    return dict(stages={"center": (0, -2.0, 0), "left": (-2.0, -1.6, 0), "right": (2.0, -1.6, 0), "dok": (1.0, 4.0, 0)},
                fg=fg, notes="Galangan kapal senja: lambung kapal baja di dok, crane gantri kuning, kontainer, dermaga beton.")


# ============================================================ B3. PROYEK KONSTRUKSI
def construction_site(fmt):
    """Proyek konstruksi: rangka gedung beton, perancah, tower crane, pagar pengaman, material, kota di kejauhan."""
    K.world_hdri("kloofendal_43d_clear_puresky", strength=0.7, rot_deg=90, bg_strength=0.8)
    land, fg = K.collection("SITE"), K.collection("FG")
    K.terrain("sground", size=240, res=90, height=0.25, noise_scale=0.7,
              mat=K.mat_pbr("sdirt", "dry_ground_rocks", scale=3.0, tint=(0.85, 0.78, 0.68)), coll=land, seed=4,
              flatten_center=1.0, flat_radius=30)
    conc = K.mat_pbr("sconc", "concrete_wall_008", scale=1.0, tint=(0.82, 0.8, 0.77))
    # rangka gedung: kolom & pelat lantai (4 lantai)
    bx, by, floors, fh = 0.0, 16.0, 4, 3.4
    for f in range(floors + 1):
        z = f * fh
        if f:
            K.box(f"sslab{f}", (bx, by, z), (16, 10, 0.3), conc, coll=land)
        if f < floors:
            for cx in (-7.5, -2.5, 2.5, 7.5):
                for cy in (-4.5, 4.5):
                    K.box(f"scol{f}{cx}{cy}", (bx + cx, by + cy, z + fh / 2), (0.5, 0.5, fh), conc, coll=land)
    # tulangan besi di puncak kolom
    rebar = K.mat_basic("srebar", (0.25, 0.14, 0.08), 0.7, metal=0.5)
    for cx in (-7.5, -2.5, 2.5, 7.5):
        for k in range(4):
            K.cylinder(f"sreb{cx}{k}", (bx + cx + (k % 2 - 0.5) * 0.25, by - 4.5 + (k // 2 - 0.5) * 0.25, floors * fh + 0.8),
                       0.016, 1.6, rebar, verts=6, coll=land)
    # perancah di sisi depan
    pipe = K.mat_basic("spipe", (0.6, 0.6, 0.62), 0.35, metal=0.9)
    plank = K.mat_pbr("splank", "wooden_rough_planks", scale=1.0)
    for i in range(6):
        x = bx - 7.5 + i * 3.0
        K.cylinder(f"sscafv{i}", (x, by - 6.0, fh * floors / 2), 0.03, fh * floors, pipe, verts=8, coll=land)
    for f in range(1, floors + 1):
        K.box(f"sscafp{f}", (bx, by - 6.0, f * fh - 0.1), (15.6, 0.6, 0.05), plank, coll=land)
        K.cylinder(f"sscafh{f}", (bx, by - 6.3, f * fh + 0.9), 0.025, 15.6, pipe, verts=8, rot=(0, math.pi / 2, 0), coll=land)
    # tower crane (mast, jib, counter-jib, kabin)
    yel = K.mat_basic("scrane", (0.9, 0.66, 0.08), 0.45, metal=0.3)
    mx, my, mh = 12.0, 24.0, 30.0
    K.box("smast", (mx, my, mh / 2), (1.4, 1.4, mh), yel, coll=land)
    K.box("sjib", (mx - 13, my, mh + 0.6), (30, 1.0, 1.2), yel, coll=land)
    K.box("scounter", (mx + 6, my, mh + 0.2), (4, 2.2, 1.6), K.mat_pbr("scw", "concrete_wall_008", scale=1.0), coll=land)
    K.box("scab", (mx - 1.2, my, mh - 0.6), (1.6, 1.6, 1.6), K.mat_basic("scabm", (0.85, 0.85, 0.82), 0.4), coll=land)
    K.cylinder("shook", (mx - 18, my, mh - 6), 0.04, 12, K.mat_basic("scable", (0.05, 0.05, 0.05), 0.4), verts=8, coll=land)
    # pagar pengaman bergaris & material
    stripe = K.mat_basic("sstripe", (0.9, 0.5, 0.05), 0.5)
    for i, x in enumerate((-5.5, -3.0, 3.0, 5.5)):
        K.box(f"sbar{i}", (x, 1.2, 0.5), (2.0, 0.15, 0.18), stripe, coll=land)
        for sx in (-0.9, 0.9):
            K.box(f"sbarl{i}{sx}", (x + sx, 1.2, 0.25), (0.08, 0.3, 0.5), K.mat_basic("sbarleg", (0.1, 0.1, 0.1), 0.5), coll=land)
    for i in range(3):
        K.box(f"sbrick{i}", (-6.5 + i * 1.3, 6.0, 0.35), (1.1, 1.1, 0.7), K.mat_pbr(f"sbr{i}", "red_brick", scale=1.0), coll=land)
    K.cylinder("spipes", (6.5, 6.0, 0.35), 0.35, 4.0, K.mat_pbr("spipem", "concrete_wall_008", scale=1.0), rot=(0, math.pi / 2, 0),
               verts=24, coll=land)
    _fit("wooden_crate_02", (4.0, 3.5, 0), land, size=1.0)
    _fit("industrial_storage_cart", (-4.2, 3.0, 0), land, size=1.4, rot=(0, 0, -0.5))
    city_blocks(land, origin=(0, 90, 0), span=(260, 60), n=40, hmin=20, hmax=80, seed=17, clear_radius=0, wmin=10, wmax=18)
    K.light_sun((52, 0, 150), energy=3.6, color=(1.0, 0.93, 0.82), angle=2.0)
    _key((-3, -7, 3), (0, -1, 1.2), size=2.5, energy=120, color=(1.0, 0.9, 0.78), coll=land)
    K.fog(density=0.0002, color=(0.92, 0.88, 0.82), size=(500, 500, 100), loc=(0, 200, 40), collection=land)
    _fit("wooden_military_crate", (-3.4, -4.4, 0), fg, size=1.0)
    _finish(fmt, (0.5, -9.5, 1.7), (0, 12, 5.5), exposure=0.0, bloom=0.25)
    return dict(stages={"center": (0, -1.8, 0), "left": (-2.0, -1.4, 0), "right": (2.0, -1.4, 0), "pagar": (0, 0.5, 0)},
                fg=fg, notes="Proyek konstruksi: rangka gedung beton, perancah, tower crane, pagar pengaman, material.")


ENVS8 = {"meeting_room": meeting_room, "shipyard": shipyard, "construction_site": construction_site}
