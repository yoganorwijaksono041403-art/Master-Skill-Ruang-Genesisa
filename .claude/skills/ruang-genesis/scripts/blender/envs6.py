"""RUANG GENESIS — lingkungan gelombang 6: peradaban kuno (rekonstruksi UMUM, bukan peta situs tertentu).

mongol_steppe  : padang rumput luas, perbukitan landai, ger (tenda bundar) — Mongol abad 13.
viking_fjord   : tepi fjord berbatu, air tenang, tebing, kapal panjang (longship) bertiang & layar bergaris.
persian_palace : teras istana Akhemeniyah bergaya aula bertiang tinggi (terinspirasi Persepolis), tangga lebar.
qin_wall       : tembok tanah padat (rammed earth) & menara jaga di dataran kering — Tiongkok abad ke-3 SM.
india_stupa    : dataran hijau India kuno dengan stupa kubah (tipe Sanchi) & pagar batu.
"""
from __future__ import annotations

import math
import random

import bpy

import envkit as K
from envs import _cam, water_mat
from envs2 import _key, _safe


def _ger(name, loc, r, coll, felt, roof_col):
    x, y, z = loc
    K.cylinder(name, (x, y, z + 1.0), r, 2.0, felt, verts=40, coll=coll)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r * 1.04, radius2=0.35, depth=1.3, location=(x, y, z + 2.65))
    c = bpy.context.object
    c.name = f"{name}_roof"
    c.data.materials.append(roof_col)
    K._to(c, coll)
    K.box(f"{name}_door", (x, y - r + 0.02, z + 0.8), (0.9, 0.08, 1.6), K.mat_basic("gdoor", (0.45, 0.12, 0.08), 0.7), coll=coll)
    for k in range(3):                                      # tali pengikat
        K.cylinder(f"{name}_band{k}", (x, y, z + 0.5 + k * 0.6), r + 0.03, 0.06, K.mat_basic("rope", (0.35, 0.25, 0.15)),
                   verts=40, coll=coll)


def _grass_clumps(coll, rnd, n=50, x=(-14, 14), y=(2, 40)):
    """Rumpun rumput 3D (duplikat tertaut dari satu model) agar padang terbaca sebagai rumput, bukan kerikil."""
    if n <= 0:
        return
    g = _safe(K.import_fit, "grass_medium_01", (0, 6, 0), height=0.5, collection=coll)
    if not g:
        return
    for i in range(n):
        px, py = rnd.uniform(*x), rnd.uniform(*y)
        if abs(px) < 2.5 and py < 6:
            continue
        K.duplicate_linked(g, (px, py, 0), rot=(0, 0, rnd.uniform(0, 6)), scale=rnd.uniform(0.7, 1.4), collection=coll)


def mongol_steppe(fmt):
    """Padang rumput Mongolia: rumput luas, bukit landai, ger putih, langit lebar."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=1.1, rot_deg=120, res="2k")
    land, fg = K.collection("STEPPE"), K.collection("FG")
    grass = K.mat_pbr("sgrass", "grass_path_2", scale=3.0, tint=(0.42, 0.58, 0.26))
    K.terrain("ground", size=320, res=140, height=0.5, noise_scale=0.6, mat=grass, coll=land, seed=8, flatten_center=1.0,
              flat_radius=16)
    K.ridge("hills", 150, x_span=(-800, 800), base_z=-12, height=40, seed=11, mat=K.mat_basic("hill", (0.32, 0.36, 0.24), 0.9),
            coll=land, peaks=7)
    K.ridge("far_hills", 520, x_span=(-1200, 1200), base_z=-30, height=110, seed=4,
            mat=K.mat_basic("fhill", (0.42, 0.46, 0.52), 0.9), coll=land, peaks=6)
    felt = K.mat_basic("felt", (0.85, 0.82, 0.74), 0.95)
    roof = K.mat_basic("feltroof", (0.78, 0.74, 0.66), 0.95)
    for i, (x, y) in enumerate(((-7, 20), (-2.5, 27), (5.5, 23), (10, 32), (-12, 34))):
        _ger(f"ger{i}", (x, y, 0), 2.6, land, felt, roof)
    rnd = random.Random(2)
    _grass_clumps(land, rnd, n=0)                  # (rumpun 3D dimatikan: tampak bintik gelap pada jarak ini)
    stone = K.mat_noise_rock("srock")
    for i in range(18):
        x, y = rnd.uniform(-14, 14), rnd.uniform(3, 30)
        if abs(x) < 3 and y < 9:
            continue
        sz = rnd.uniform(0.2, 0.6)
        K.box(f"stone{i}", (x, y, sz * 0.2), (sz, sz, sz * 0.5), stone, rot=(0, 0, rnd.uniform(0, 3)), coll=land)
    K.light_sun((45, 0, 210), energy=3.0, color=(1.0, 0.9, 0.75), angle=2)
    K.fog(density=0.0018, color=(0.85, 0.88, 0.92), size=(900, 900, 150), loc=(0, 350, 60), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=80, color=(1.0, 0.9, 0.8), coll=land)
    _safe(K.import_fit, "namaqualand_boulder_02", (-3.6, -4.2, 0), size=1.3, rot=(0, 0, 0.4), collection=fg)
    _cam(fmt, (0.4, -10.0, 1.7), (0, 10, 3.2), lens_v=20, lens_h=26)
    K.compositor(bloom=0.3)
    return dict(stages={"center": (0, -1.5, 0), "left": (-2.2, -1.0, 0), "right": (2.2, -1.0, 0)}, fg=fg,
                notes="Padang rumput Mongolia (rekonstruksi umum): bukit landai, ger putih, langit luas.")


def _longship(name, loc, coll, rz=0.0):
    """Kapal panjang Viking sederhana: lambung ramping meruncing, tiang, layar bergaris merah-putih."""
    import bmesh
    x0, y0, z0 = loc
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    L, W, H = 16.0, 2.4, 1.4
    rings = []
    for i in range(17):
        u = i / 16
        hw = W / 2 * math.sin(math.pi * u) ** 0.7 + 0.05
        zr = H * (1 + 0.9 * (abs(u - 0.5) * 2) ** 4)            # haluan & buritan meninggi
        xx = -L / 2 + u * L
        rings.append([bm.verts.new((xx, -hw, zr)), bm.verts.new((xx, 0, 0.0)), bm.verts.new((xx, hw, zr))])
    for i in range(16):
        a, b = rings[i], rings[i + 1]
        bm.faces.new((a[0], b[0], b[1], a[1]))
        bm.faces.new((a[1], b[1], b[2], a[2]))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(K.mat_pbr("hull", "dark_wooden_planks", scale=1.0))
    ob.location = (x0, y0, z0)
    ob.rotation_euler = (0, 0, rz)
    K._to(ob, coll)
    mast = K.cylinder(f"{name}_mast", (x0, y0, z0 + 4.5), 0.12, 8.0, K.mat_basic("mast", (0.25, 0.16, 0.08)), verts=12, coll=coll)
    mast.rotation_euler = (0, 0, rz)
    red, white = K.mat_basic("sail_r", (0.5, 0.06, 0.05), 0.8), K.mat_basic("sail_w", (0.85, 0.8, 0.7), 0.8)
    px, py = -math.sin(rz), math.cos(rz)                       # arah melintang kapal (layar menghadap haluan)
    for k in range(5):
        off = (k - 2) * 1.04
        K.box(f"{name}_sail{k}", (x0 + px * off + math.cos(rz) * 0.3, y0 + py * off + math.sin(rz) * 0.3, z0 + 5.4),
              (0.05, 1.04, 4.2), red if k % 2 == 0 else white, rot=(0, 0, rz), coll=coll)
    for k in range(7):                                         # perisai bundar di sisi kapal
        K.cylinder(f"{name}_sh{k}", (x0 + math.cos(rz) * (-5.4 + k * 1.8) - px * 1.15,
                                     y0 + math.sin(rz) * (-5.4 + k * 1.8) - py * 1.15, z0 + 1.4), 0.42, 0.06,
                   K.mat_basic(f"shc{k % 2}", (0.55, 0.08, 0.06) if k % 2 else (0.85, 0.78, 0.6), 0.8), verts=20,
                   rot=(math.pi / 2, 0, rz), coll=coll)


def _cliff(name, side, mat, coll, x0, width, height, y_span):
    """Lereng tebing curam dari grid ber-displacement (bukan lembaran datar)."""
    from mathutils import noise, Vector
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=70, y_subdivisions=110, size=1, location=(0, 0, 0))
    m = bpy.context.object
    m.name = name
    for v in m.data.vertices:
        u, w = v.co.x + 0.5, v.co.y + 0.5
        x = x0 + side * u * width
        y = y_span[0] + w * (y_span[1] - y_span[0])
        z = (u ** 0.6) * height + noise.fractal(Vector((x * 0.06, y * 0.06, 0)), 0.6, 2.0, 5) * 6
        v.co = Vector((x, y, z))
    m.data.materials.append(mat)
    K._to(m, coll)
    return m


def viking_fjord(fmt):
    """Tepi fjord Skandinavia: pantai berbatu, air tenang, tebing curam berhutan pinus, kapal panjang berlabuh."""
    K.world_hdri("kloofendal_misty_morning_puresky", strength=1.0, rot_deg=60, res="2k")
    land, fg = K.collection("FJORD"), K.collection("FG")
    shore = K.mat_pbr("fshore", "brown_mud_rocks_01", scale=2.0, tint=(0.55, 0.52, 0.48))
    K.terrain("ground", size=200, res=120, height=0.4, noise_scale=0.9, mat=shore, coll=land, seed=17, flatten_center=1.0,
              flat_radius=12)
    sea = water_mat("fjordwater", (0.02, 0.05, 0.07), scale=8.0, strength=0.15)
    K.plane("water", (0, 120, 0.25), (400, 200), sea, coll=land)
    cliff = K.mat_pbr("fcliff", "rock_face", scale=0.4, tint=(0.55, 0.56, 0.58))
    _cliff("fjord_l", -1, cliff, land, x0=-11, width=90, height=70, y_span=(-10, 300))
    _cliff("fjord_r", 1, cliff, land, x0=16, width=90, height=60, y_span=(40, 320))
    K.ridge("fjord_far", 420, x_span=(-900, 900), base_z=-30, height=200, seed=5, mat=K.mat_basic("ffar", (0.45, 0.5, 0.56), 0.9),
            coll=land, peaks=5)
    _longship("longship", (3.0, 30, 0.15), land, rz=math.pi / 2 - 0.45)
    pine = _safe(K.import_fit, "pine_tree_01", (-12, 40, 0), height=11, collection=land)
    rnd = random.Random(6)
    if pine:
        for i in range(6):
            K.duplicate_linked(pine, (rnd.uniform(-16, -8), rnd.uniform(18, 60), 0), rot=(0, 0, rnd.uniform(0, 6)),
                               scale=rnd.uniform(0.8, 1.2), collection=land)
    for k in range(3):                                         # dermaga kayu
        K.box(f"jetty{k}", (1.5 + k * 1.3, 16 + k * 1.2, 0.35), (1.4, 5.0, 0.15), K.mat_pbr("jwood", "wood_planks_grey", scale=1.0),
              rot=(0, 0, 0.25), coll=land)
    K.light_sun((35, 0, 160), energy=1.8, color=(0.95, 0.92, 0.88), angle=5)
    K.fog(density=0.006, color=(0.8, 0.84, 0.88), size=(800, 800, 120), loc=(0, 300, 50), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=90, color=(0.95, 0.95, 1.0), coll=land)
    _safe(K.import_fit, "rock_moss_set_01", (-3.8, -4.0, 0), size=1.4, collection=fg)
    _cam(fmt, (0.5, -10.0, 1.7), (1.2, 10, 3.0), lens_v=20, lens_h=26)
    K.compositor(bloom=0.3)
    return dict(stages={"center": (0, -1.5, 0), "left": (-2.2, -1.0, 0), "right": (2.2, -1.0, 0)}, fg=fg,
                notes="Fjord Skandinavia (rekonstruksi umum): pantai berbatu, kapal panjang berlabuh, tebing berhutan, kabut pagi.")


def persian_palace(fmt):
    """Teras istana Persia Akhemeniyah (rekonstruksi umum terinspirasi aula bertiang Persepolis)."""
    K.world_hdri("kiara_8_sunset", strength=1.0, rot_deg=250, res="2k")
    land, fg = K.collection("PALACE"), K.collection("FG")
    stone = K.mat_pbr("pstone", "white_sandstone_bricks", scale=0.8, tint=(0.82, 0.76, 0.66))
    pave = K.mat_pbr("ppave", "stone_tiles", scale=1.5, tint=(0.78, 0.72, 0.62), rough_mult=2.5)
    K.plane("terrace", (0, 20, 0), (120, 120), pave, coll=land)
    K.terrain("plain", size=600, res=80, height=2.0, noise_scale=0.3, loc=(0, 200, -3), mat=K.mat_pbr("pdirt", "dry_ground_rocks",
              scale=3.0, tint=(0.75, 0.66, 0.5)), coll=land, seed=2)
    K.ridge("mount", 300, x_span=(-800, 800), base_z=-20, height=90, seed=12, mat=K.mat_basic("pm", (0.5, 0.42, 0.36), 0.9),
            coll=land, peaks=5)
    col_m = K.mat_pbr("pcol", "white_sandstone_bricks", scale=0.4, tint=(0.86, 0.8, 0.7))
    for i in range(6):                                         # deretan tiang tinggi ramping
        for j in range(2):
            x, y = -12.5 + i * 5.0, 26 + j * 7
            K.cylinder(f"col{i}{j}", (x, y, 9), 0.75, 18, col_m, verts=24, coll=land)
            K.box(f"cap{i}{j}", (x, y, 18.6), (3.2, 1.2, 1.2), stone, coll=land)               # kapital (banteng ganda, disederhanakan)
            K.box(f"base{i}{j}", (x, y, 0.4), (2.0, 2.0, 0.8), stone, coll=land)
    K.box("beam", (0, 29.5, 19.8), (32, 9, 1.2), stone, coll=land)
    for k in range(6):                                         # tangga lebar
        K.box(f"step{k}", (0, 18 + k * 0.9, k * 0.35 + 0.17), (26, 0.9, 0.35), stone, coll=land)
    K.box("platform", (0, 30, 1.0), (36, 18, 2.0), stone, coll=land)
    gold = K.mat_gold() if hasattr(K, "mat_gold") else K.mat_basic("pgold", (0.8, 0.6, 0.2), 0.3, 1.0)
    for k, x in enumerate((-10, 10)):                          # relief pengawal (panel) di sisi tangga
        K.box(f"relief{k}", (x, 19.4, 1.2), (6, 0.3, 2.2), K.mat_basic("relief", (0.55, 0.5, 0.42), 0.8), coll=land)
    K.light_sun((20, 0, 250), energy=2.8, color=(1.0, 0.72, 0.45), angle=2)
    K.fog(density=0.002, color=(0.95, 0.8, 0.65), size=(800, 800, 150), loc=(0, 300, 60), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=90, color=(1.0, 0.8, 0.6), coll=land)
    _cam(fmt, (0.3, -10.0, 1.7), (0, 12, 4.5), lens_v=20, lens_h=26)
    K.compositor(bloom=0.45)
    return dict(stages={"center": (0, -1.5, 0), "left": (-2.2, -1.0, 0), "right": (2.2, -1.0, 0)}, fg=fg,
                notes="Teras istana Persia Akhemeniyah (rekonstruksi umum): aula bertiang tinggi, tangga lebar, cahaya senja.")


def qin_wall(fmt):
    """Tembok tanah padat (rammed earth) & menara jaga di dataran kering Tiongkok utara (abad ke-3 SM)."""
    K.world_hdri("kloofendal_overcast_puresky", strength=1.0, rot_deg=10, res="2k")
    land, fg = K.collection("QIN"), K.collection("FG")
    loess = K.mat_pbr("loess", "dry_ground_rocks", scale=2.5, tint=(0.78, 0.68, 0.52))
    K.terrain("ground", size=320, res=140, height=0.6, noise_scale=0.7, mat=loess, coll=land, seed=14, flatten_center=1.0,
              flat_radius=14)
    K.ridge("hills", 220, x_span=(-900, 900), base_z=-20, height=60, seed=21, mat=K.mat_basic("qh", (0.55, 0.47, 0.36), 0.9),
            coll=land, peaks=8)
    earth = K.mat_pbr("rammed", "sandstone_blocks_08", scale=0.25, tint=(0.72, 0.6, 0.45))
    rnd = random.Random(1)
    items = []
    for k in range(40):                                        # tembok berliku di punggung bukit
        x = -60 + k * 3.0
        y = 34 + math.sin(k * 0.35) * 4.0
        items.append((x, y, 3.0, 3.1, 3.0, 6.0 + rnd.uniform(-0.3, 0.3), 0))
    K.boxes_mesh("wall", items, [earth], land)
    for i, x in enumerate((-30, -6, 21)):                      # menara jaga
        K.box(f"tower{i}", (x, 34 + math.sin((x + 60) / 3 * 0.35) * 4.0, 5.0), (5.0, 5.0, 10.0), earth, coll=land)
        K.box(f"troof{i}", (x, 34 + math.sin((x + 60) / 3 * 0.35) * 4.0, 10.4), (5.8, 5.8, 0.8),
              K.mat_basic("troof", (0.2, 0.16, 0.14), 0.8), coll=land)
    for i in range(3):                                         # panji hitam (warna yang dikaitkan dengan Qin; interpretasi)
        K.cylinder(f"pole{i}", (-8 + i * 7, 12, 2.5), 0.05, 5.0, K.mat_basic("qpole", (0.15, 0.1, 0.06)), verts=8, coll=land)
        K.box(f"qflag{i}", (-7.4 + i * 7, 12, 4.4), (1.2, 0.03, 1.6), K.mat_basic("qflag", (0.05, 0.05, 0.06), 0.8), coll=land)
    K.light_sun((50, 0, 140), energy=2.2, color=(1.0, 0.92, 0.8), angle=4)
    K.fog(density=0.004, color=(0.85, 0.8, 0.72), size=(800, 800, 120), loc=(0, 300, 50), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=90, color=(1.0, 0.92, 0.82), coll=land)
    _safe(K.import_fit, "wooden_crate_02", (-3.6, -4.2, 0), size=1.0, rot=(0, 0, 0.5), collection=fg)
    _cam(fmt, (0.3, -10.0, 1.7), (0, 10, 3.4), lens_v=20, lens_h=26)
    K.compositor(bloom=0.3)
    return dict(stages={"center": (0, -1.5, 0), "left": (-2.2, -1.0, 0), "right": (2.2, -1.0, 0)}, fg=fg,
                notes="Tembok tanah padat & menara jaga di dataran loess (rekonstruksi umum, abad ke-3 SM).")


def india_stupa(fmt):
    """Dataran hijau India kuno: stupa kubah bata (tipe Sanchi, era Maurya), pagar batu, pepohonan."""
    K.world_hdri("kloofendal_43d_clear_puresky", strength=1.1, rot_deg=300, res="2k")
    land, fg = K.collection("INDIA"), K.collection("FG")
    grass = K.mat_pbr("igrass", "grass_path_2", scale=3.0, tint=(0.42, 0.58, 0.28))
    K.terrain("ground", size=320, res=140, height=0.4, noise_scale=0.7, mat=grass, coll=land, seed=19, flatten_center=1.0,
              flat_radius=14)
    brick = K.mat_pbr("ibrick", "white_sandstone_bricks", scale=0.5, tint=(0.82, 0.74, 0.62))
    K.cylinder("drum", (0, 42, 1.5), 9.5, 3.0, brick, verts=64, coll=land)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=9.0, location=(0, 42, 3.0))
    dome = bpy.context.object
    dome.name = "dome"
    dome.scale = (1, 1, 0.78)
    dome.data.materials.append(brick)
    K._to(dome, land)
    K.box("harmika", (0, 42, 10.6), (2.4, 2.4, 1.2), brick, coll=land)
    K.cylinder("chattra", (0, 42, 12.0), 0.12, 2.0, K.mat_basic("cpole", (0.4, 0.35, 0.3)), verts=8, coll=land)
    for k in range(3):
        K.cylinder(f"umb{k}", (0, 42, 11.6 + k * 0.6), 1.4 - k * 0.35, 0.12, brick, verts=24, coll=land)
    rail = K.mat_basic("rail", (0.7, 0.64, 0.55), 0.8)
    for i in range(36):                                        # pagar batu (vedika)
        a = i / 36 * 2 * math.pi
        K.box(f"post{i}", (math.cos(a) * 12.5, 42 + math.sin(a) * 12.5, 1.0), (0.35, 0.35, 2.0), rail, rot=(0, 0, a), coll=land)
    K.box("torana_l", (-1.6, 29.6, 2.5), (0.5, 0.5, 5.0), rail, coll=land)              # gerbang (torana) disederhanakan
    K.box("torana_r", (1.6, 29.6, 2.5), (0.5, 0.5, 5.0), rail, coll=land)
    for k in range(3):
        K.box(f"torana_b{k}", (0, 29.6, 4.0 + k * 0.8), (5.2, 0.4, 0.3), rail, coll=land)
    trees = [_safe(K.import_fit, f"island_tree_0{k}", (-14 + k * 26, 30, 0), height=7, collection=land) for k in (1, 3)]
    rnd = random.Random(8)
    _grass_clumps(land, rnd, n=0)
    for i in range(5):
        if trees[i % 2]:
            K.duplicate_linked(trees[i % 2], (rnd.choice((-1, 1)) * rnd.uniform(9, 20), rnd.uniform(18, 60), 0),
                               rot=(0, 0, rnd.uniform(0, 6)), scale=rnd.uniform(0.8, 1.2), collection=land)
    K.light_sun((40, 0, 300), energy=3.0, color=(1.0, 0.9, 0.75), angle=2)
    K.fog(density=0.0022, color=(0.9, 0.88, 0.82), size=(800, 800, 150), loc=(0, 300, 60), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=80, color=(1.0, 0.9, 0.8), coll=land)
    _safe(K.import_fit, "fern_02", (-3.6, -4.0, 0), size=1.2, collection=fg)
    _cam(fmt, (0.3, -10.0, 1.7), (0, 12, 3.6), lens_v=20, lens_h=26)
    K.compositor(bloom=0.3)
    return dict(stages={"center": (0, -1.5, 0), "left": (-2.2, -1.0, 0), "right": (2.2, -1.0, 0)}, fg=fg,
                notes="Dataran India kuno (rekonstruksi umum): stupa kubah tipe Sanchi dengan pagar & gerbang batu.")


ENVS6 = {"mongol_steppe": mongol_steppe, "viking_fjord": viking_fjord, "persian_palace": persian_palace,
         "qin_wall": qin_wall, "india_stupa": india_stupa}
