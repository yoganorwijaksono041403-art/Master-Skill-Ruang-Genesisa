"""RUANG GENESIS — lingkungan gelombang 5: medan perang sejarah (militer per zaman).

castle_siege : kastil batu Eropa abad pertengahan tampak luar (tembok bergerigi, menara, gerbang, panji),
               lapangan berlumpur di depannya — untuk pengepungan, pasukan berkuda, duel ksatria.
greek_pass   : medan Yunani kuno — celah sempit antara lereng gunung berbatu dan laut, tembok batu rendah,
               pohon zaitun — rekonstruksi UMUM (bukan peta situs tertentu) untuk phalanx & hoplite.
"""
from __future__ import annotations

import math
import random

import bpy

import envkit as K
from envs import _cam, water_mat
from envs2 import _key, _safe


def _crenel_wall(name, x0, x1, y, h, thick, mat, coll, merlon=0.9, gap=0.7):
    """Tembok dengan benteng bergerigi (merlon) di puncaknya — satu mesh."""
    items = [((x0 + x1) / 2, y, h / 2, abs(x1 - x0), thick, h, 0)]
    x = min(x0, x1) + merlon / 2
    while x < max(x0, x1):
        items.append((x, y, h + 0.45, merlon, thick + 0.1, 0.9, 0))
        x += merlon + gap
    return K.boxes_mesh(name, items, [mat], coll)


def _tower(name, loc, r, h, stone, roof, coll, banner=None):
    x, y, z = loc
    K.cylinder(name, (x, y, z + h / 2), r, h, stone, verts=40, coll=coll)
    for i in range(10):                                   # merlon melingkar
        a = i / 10 * 2 * math.pi
        K.box(f"{name}_m{i}", (x + math.cos(a) * r * 0.92, y + math.sin(a) * r * 0.92, z + h + 0.45), (0.8, 0.8, 0.9),
              stone, rot=(0, 0, a), coll=coll)
    if roof is not None:                                  # atap kerucut
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r * 1.08, depth=r * 1.9, location=(x, y, z + h + 1.0 + r * 0.95))
        c = bpy.context.object
        c.name = f"{name}_roof"
        c.data.materials.append(roof)
        K._to(c, coll)
    if banner is not None:                                # panji kain berwarna di tiang
        K.cylinder(f"{name}_pole", (x, y, z + h + r * 1.9 + 2.0), 0.05, 3.0, K.mat_basic("pole", (0.1, 0.08, 0.06)), verts=8,
                   coll=coll)
        K.box(f"{name}_flag", (x + 0.75, y, z + h + r * 1.9 + 3.0), (1.4, 0.03, 0.9), banner, coll=coll)


def castle_siege(fmt):
    """Kastil batu abad pertengahan tampak luar: tembok bergerigi, menara beratap kerucut, gerbang, panji, lapangan lumpur."""
    K.world_hdri("kloofendal_overcast_puresky", strength=0.9, rot_deg=40, res="2k")
    land, fg = K.collection("CASTLE"), K.collection("FG")
    mud = K.mat_pbr("cmud", "brown_mud_leaves_01", scale=1.2, tint=(0.5, 0.46, 0.38), rough_mult=1.4)
    K.terrain("ground", size=320, res=140, height=0.6, noise_scale=0.8, mat=mud, coll=land, seed=12, flatten_center=1.0,
              flat_radius=16)
    grass = K.mat_pbr("cgrass", "grass_path_2", scale=2.0, tint=(0.55, 0.6, 0.45))
    K.terrain("hill", size=420, res=90, height=6.0, noise_scale=0.35, loc=(0, 230, -1.5), mat=grass, coll=land, seed=5)
    stone = K.mat_pbr("cstone", "stone_block_wall", scale=0.6, tint=(0.62, 0.62, 0.6))
    roof = K.mat_basic("croof", (0.12, 0.1, 0.12), 0.7)
    red = K.mat_basic("banner_red", (0.45, 0.03, 0.04), 0.8)
    blue = K.mat_basic("banner_blue", (0.04, 0.07, 0.35), 0.8)
    Y = 34.0                                              # garis depan kastil
    # tembok tirai depan dengan gerbang di tengah
    _crenel_wall("wall_l", -26, -4.2, Y, 9, 2.4, stone, land)
    _crenel_wall("wall_r", 4.2, 26, Y, 9, 2.4, stone, land)
    _crenel_wall("gatehouse", -4.2, 4.2, Y - 0.6, 12, 3.6, stone, land)
    K.box("gate_hole", (0, Y - 2.5, 2.6), (4.0, 0.4, 5.2), K.mat_basic("gate_dark", (0.008, 0.007, 0.006), 1.0), coll=land)
    K.cylinder("gate_arch", (0, Y - 2.5, 5.2), 2.0, 0.4, K.mat_basic("gate_dark2", (0.008, 0.007, 0.006), 1.0), verts=32,
               rot=(math.pi / 2, 0, 0), coll=land)
    wood = K.mat_pbr("cwood", "dark_wooden_planks", scale=1.0)
    for i in range(5):                                    # jeruji gerbang (portcullis) setengah terangkat
        K.box(f"portc{i}", (-1.6 + i * 0.8, Y - 2.8, 3.4), (0.12, 0.12, 3.2), K.mat_basic("iron", (0.05, 0.05, 0.05), 0.5, 0.8),
              coll=land)
    # menara sudut & menara gerbang
    _tower("tower_l", (-27, Y, 0), 4.2, 15, stone, roof, land, banner=red)
    _tower("tower_r", (27, Y, 0), 4.2, 15, stone, roof, land, banner=blue)
    _tower("gate_tl", (-5.6, Y - 1.0, 0), 2.6, 14, stone, None, land)
    _tower("gate_tr", (5.6, Y - 1.0, 0), 2.6, 14, stone, None, land)
    # keep (benteng utama) di belakang tembok
    K.box("keep", (6, Y + 16, 11), (14, 12, 22), stone, coll=land)
    _crenel_wall("keep_top", -1, 13, Y + 10, 22, 0.8, stone, land)
    _tower("keep_t", (-2, Y + 12, 0), 3.4, 27, stone, roof, land, banner=red)
    for i, x in enumerate((-18, -9, 12, 20)):            # panji kain menjuntai di tembok
        K.box(f"hang{i}", (x, Y - 1.25, 6.0), (1.5, 0.05, 3.8), red if i % 2 else blue, coll=land)
    rnd = random.Random(4)
    pine = _safe(K.import_fit, "pine_tree_01", (-60, 100, 0), height=13, collection=land)
    if pine:                                              # pohon di bukit belakang (duplikat tertaut: hemat memori)
        for i in range(8):
            K.duplicate_linked(pine, (rnd.uniform(-90, 90), rnd.uniform(70, 140), 0), rot=(0, 0, rnd.uniform(0, 6)),
                               scale=rnd.uniform(0.8, 1.2), collection=land)
    for i in range(14):                                   # batu & kayu berserakan di lapangan (bekas pengepungan)
        x, y = rnd.uniform(-14, 14), rnd.uniform(4, 26)
        if abs(x) < 3 and y < 10:
            continue
        K.box(f"rubble{i}", (x, y, 0.2), (rnd.uniform(0.3, 1.0),) * 2 + (rnd.uniform(0.25, 0.6),), stone,
              rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3)), coll=land)
    for i, (x, y) in enumerate(((-12, 18), (15, 22))):   # asap dari api pengepungan
        K.light_point(f"cfire{i}", (x, y, 0.8), 900, (1.0, 0.45, 0.12), radius=0.8, coll=land)
    K.light_sun((55, 0, 150), energy=2.2, color=(1.0, 0.9, 0.78), angle=4)
    K.fog(density=0.0035, color=(0.75, 0.78, 0.82), size=(700, 700, 120), loc=(0, 260, 50), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=90, color=(1.0, 0.9, 0.8), coll=land)
    _safe(K.import_fit, "wooden_barrels_01", (-3.6, -4.2, 0), size=1.4, rot=(0, 0, 0.4), collection=fg)
    _cam(fmt, (0.0, -10.0, 1.6), (0, 10, 4.2), lens_v=20, lens_h=26)
    bpy.context.scene.view_settings.exposure = 0.0
    K.compositor(bloom=0.4)
    return dict(stages={"center": (0, -1.5, 0), "left": (-2.2, -1.0, 0), "right": (2.2, -1.0, 0)}, fg=fg,
                notes="Kastil batu Eropa abad pertengahan tampak luar: tembok bergerigi, menara, gerbang berjeruji, panji, "
                      "lapangan lumpur bekas pengepungan, langit mendung.")


def greek_pass(fmt):
    """Medan Yunani kuno: celah sempit antara lereng gunung berbatu (kiri) dan laut (kanan), tembok batu rendah, zaitun."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=1.0, rot_deg=200, res="2k")
    land, fg = K.collection("PASS"), K.collection("FG")
    dirt = K.mat_pbr("gdirt", "dry_ground_rocks", scale=3.0, tint=(0.78, 0.7, 0.56))
    K.terrain("ground", size=260, res=200, height=0.35, noise_scale=0.9, mat=dirt, coll=land, seed=21, flatten_center=1.0,
              flat_radius=14)
    rock = K.mat_pbr("grock", "rocky_terrain_02", scale=0.6, tint=(0.75, 0.68, 0.58))
    # lereng gunung curam di kiri (celah) + punggung gunung jauh
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=120, size=1, location=(0, 0, 0))
    m = bpy.context.object
    m.name = "cliff"
    from mathutils import noise, Vector
    for v in m.data.vertices:
        u, w = v.co.x + 0.5, v.co.y + 0.5                # 0..1
        x = -9 - u * 70
        y = -20 + w * 220
        rise = (u ** 0.7) * 48 + noise.fractal(Vector((x * 0.08, y * 0.08, 0)), 0.6, 2.0, 5) * 4.5
        v.co = Vector((x, y, rise))
    m.data.materials.append(rock)
    K._to(m, land)
    K.ridge("far_ridge", 340, x_span=(-700, 700), base_z=-30, height=150, seed=7, mat=K.mat_basic("ridge", (0.33, 0.36, 0.4), 0.9),
            coll=land, peaks=6)
    # laut di kanan (teluk) + garis pantai berbatu
    sea = water_mat("sea", (0.02, 0.09, 0.12), scale=6.0, strength=0.3)
    def quad(name, pts, mat, z):                          # bidang bebas (garis pantai diagonal, bukan persegi)
        me = bpy.data.meshes.new(name)
        me.from_pydata([(x, y, z) for x, y in pts], [], [list(range(len(pts)))])
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(mat)
        K._to(ob, land)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.uv.smart_project()
        bpy.ops.object.mode_set(mode="OBJECT")
        ob.select_set(False)
        return ob
    quad("sea", [(3.4, 8), (5.0, 8), (200, 60), (200, 340), (70, 340)], sea, 0.22)   # teluk melebar menjauh
    sandm = K.mat_pbr("gsand", "coast_sand_01", scale=2.0, tint=(0.85, 0.8, 0.68))
    quad("beach", [(1.6, 8), (3.4, 8), (70, 340), (64, 340)], sandm, 0.2)     # pasir di tepi air
    crk = [_safe(K.import_fit, n, (3.9 + k * 1.5, 7 + k * 14, -0.3), size=1.3, collection=land) for k, n in
           enumerate(("coast_rocks_01", "coast_rocks_02"))]
    for i in range(0):                                    # (batu pantai tambahan dimatikan: menutupi pandangan ke laut)
        if crk[i % 2]:
            K.duplicate_linked(crk[i % 2], (3.4 + i * 0.3, 22 + i * 9, -0.3), rot=(0, 0, i * 1.1), scale=1 + 0.3 * (i % 3),
                               collection=land)
    # tembok batu rendah melintang di kejauhan (garis pertahanan)
    stones = K.mat_pbr("gwall", "stone_block_wall", scale=0.7, tint=(0.8, 0.74, 0.62))
    rnd = random.Random(3)
    items = []
    x = -9.0
    while x < 3.0:
        h = 1.8 + rnd.uniform(-0.35, 0.25)
        items.append((x, 26 + rnd.uniform(-0.2, 0.2), h / 2, 1.1, 1.3, h, 0))
        x += 1.05
    K.boxes_mesh("phocian_wall", items, [stones], land)
    trees = [_safe(K.import_fit, f"island_tree_0{k}", (rnd.uniform(-8.5, 1.5), rnd.uniform(14, 60), 0),
                   height=rnd.uniform(3.5, 5.5), collection=land) for k in (1, 2)]
    for i in range(6):                                    # pohon zaitun-ish (duplikat tertaut)
        if trees[i % 2]:
            K.duplicate_linked(trees[i % 2], (rnd.uniform(-8.5, 1.5), rnd.uniform(14, 60), 0), rot=(0, 0, rnd.uniform(0, 6)),
                               scale=rnd.uniform(0.8, 1.2), collection=land)
    for i in range(30):                                   # batu kecil
        x, y = rnd.uniform(-9, 3), rnd.uniform(2, 40)
        if abs(x) < 2.5 and y < 8:
            continue
        sz = rnd.uniform(0.2, 0.8)
        K.box(f"pebble{i}", (x, y, sz * 0.25), (sz, sz * rnd.uniform(0.7, 1.3), sz * 0.5), rock,
              rot=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(0, 3)), coll=land)
    K.light_sun((40, 0, 230), energy=3.2, color=(1.0, 0.82, 0.6), angle=2)
    K.fog(density=0.0025, color=(0.86, 0.82, 0.76), size=(700, 700, 150), loc=(0, 300, 60), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=80, color=(1.0, 0.85, 0.7), coll=land)
    _safe(K.import_fit, "namaqualand_boulder_02", (-3.8, -4.0, 0), size=1.6, rot=(0, 0, 0.7), collection=fg)
    _cam(fmt, (1.0, -10.0, 2.3), (1.2, 10, 2.6), lens_v=20, lens_h=26)
    bpy.context.scene.view_settings.exposure = -0.05
    K.compositor(bloom=0.35)
    return dict(stages={"center": (0, -1.5, 0), "left": (-2.2, -1.0, 0), "right": (2.2, -1.0, 0)}, fg=fg,
                notes="Medan Yunani kuno (rekonstruksi umum): celah sempit antara lereng gunung berbatu dan laut, "
                      "tembok batu rendah, pohon zaitun, langit cerah berawan.")


ENVS5 = {"castle_siege": castle_siege, "greek_pass": greek_pass}
