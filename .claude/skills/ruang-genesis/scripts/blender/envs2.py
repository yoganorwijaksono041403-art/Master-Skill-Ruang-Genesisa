"""RUANG GENESIS — Library lingkungan 3D (bagian 2): satu lingkungan per jenis animasi/genre.

Prinsip seni (berlaku untuk semua): karakter tetap ANIMASI 2.5D, jadi lingkungan harus
  * terbaca jelas (komposisi sederhana, satu fokus, panggung bersih di sepertiga bawah),
  * cahaya terarah (key hangat, rim dingin/emas) sesuai brand hitam-emas-putih,
  * realistis tetapi tidak 'berisik' — detail terbanyak di latar tengah, bukan di panggung.

Setiap fungsi: build(fmt) -> dict(stages=..., fg=collection, notes=...). Satuan meter, karakter 1,8 m.
"""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

import envkit as K
import screens
from envs import _cam, _tex, bookshelf, city_blocks, column, starfield_world, water_mat


def _safe(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except Exception as e:      # aset opsional (unduhan gagal) tidak boleh menggagalkan seluruh lingkungan
        print(f"[env] lewati {a[:1]}: {e}")
        return None


def _room(coll, W, D, H, Y0, floor, wall, ceil, front=True):
    """Kotak ruangan: lantai/langit-langit/dinding dari Y0 (dekat kamera) sampai D/2 (dinding belakang)."""
    L = D / 2 - Y0
    cy = (D / 2 + Y0) / 2
    K.plane("floor", (0, cy, 0), (W, L), floor, coll=coll, uv_scale=(W / 2, L / 2))
    K.plane("ceiling", (0, cy, H), (W, L), ceil, rot=(math.pi, 0, 0), coll=coll)
    K.box("backwall", (0, D / 2 + 0.15, H / 2), (W, 0.3, H), wall, coll=coll)
    for s in (-1, 1):
        K.box(f"wall{s}", (s * (W / 2 + 0.15), cy, H / 2), (0.3, L, H), wall, coll=coll)
    if front:
        K.box("frontwall", (0, Y0 - 0.15, H / 2), (W, 0.3, H), wall, coll=coll)
    return cy, L


def _key(loc, target, size=3.0, energy=400, color=(1.0, 0.82, 0.62), name="key", coll=None):
    l = K.light_area(name, loc, size, energy, color, coll=coll)
    K.look_at(l, target)
    return l


def _arch_curve(name, x, y, span, rise, z0, thick, mat, coll, pointed=True):
    """Lengkung (runcing ala arsitektur Islam/Gotik bila pointed) sebagai kurva berketebalan."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = thick
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    n = 12
    if pointed:     # dua busur berpusat di dalam bentang -> puncak runcing
        R = span * 0.8
        c = span / 2 - R                      # pusat busur kanan (di kiri titik pijak kanan)
        ta = math.acos(max(-1.0, min(1.0, -c / R)))
        half = [(c + R * math.cos(ta * i / n), R * math.sin(ta * i / n)) for i in range(n + 1)]   # pijak kanan -> puncak
        apex = half[-1][1]
        half = [(x, z / apex * rise) for x, z in half]
        prof = [(-x, z) for x, z in half] + list(reversed(half))[1:]
    else:
        prof = [(span / 2 * math.cos(math.pi * (1 - i / (2 * n))), rise * math.sin(math.pi * (1 - i / (2 * n))))
                for i in range(2 * n + 1)]
    pts = [(x + px, y, z0 + pz) for px, pz in prof]
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    o = bpy.data.objects.new(name, cu)
    cu.materials.append(mat)
    coll.objects.link(o)
    return o


def _translucent(name, color, opacity):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = K._bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.8
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = opacity
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def _conifer(name, loc, h, mat, coll):
    """Pohon konifer sederhana (tumpukan kerucut) untuk latar jauh berkabut — murah, siluet benar."""
    objs = []
    for i in range(4):
        z = loc[2] + h * (0.22 + i * 0.18)
        r = h * (0.24 - i * 0.05)
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=r, radius2=0, depth=h * 0.38, location=(loc[0], loc[1], z))
        o = bpy.context.object
        o.data.materials.append(mat)
        objs.append(K._to(o, coll))
    K.cylinder(f"{name}_trunk", (loc[0], loc[1], loc[2] + h * 0.12), h * 0.02, h * 0.25,
               K.mat_basic("trunk", (0.08, 0.06, 0.05), 0.9), verts=8, coll=coll)
    return objs


def _pyramid(name, loc, base, height, mat, coll, sides=4, rot=0.0):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=base / math.sqrt(2), radius2=0, depth=height,
                                    location=(loc[0], loc[1], loc[2] + height / 2), rotation=(0, 0, rot + math.pi / 4))
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    return K._to(o, coll)


def _scatter(roots, n, area, seed, coll, scale=(0.8, 1.2), avoid=None, z=0.0):
    """Sebar salinan linked (murah) dari model di area (xmin, xmax, ymin, ymax)."""
    rnd = random.Random(seed)
    out = []
    for _ in range(n * 3):
        if len(out) >= n:
            break
        x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        if avoid and avoid(x, y):
            continue
        k = rnd.uniform(*scale)
        out += K.duplicate_linked(roots, (x, y, z), rot=(0, 0, rnd.uniform(0, 6.283)), scale=k * roots[0].scale[0],
                                  collection=coll)
    return out


# ============================================================ 6. STUDIO BERITA / MEDIA (manipulasi, pengaruh, propaganda)
def media_room(fmt):
    """Studio berita malam: meja anchor melengkung, dinding LED berita raksasa, rig lampu studio."""
    K.world_color((0.004, 0.005, 0.008))
    room, fg = K.collection("ROOM"), K.collection("FG")
    W = 11.0 if fmt == "vertical" else 17.0
    D, H, Y0 = 10.0, 5.2, -7.0
    floor = K.mat_basic("mfloor", (0.012, 0.012, 0.015), rough=0.18, coat=0.6)
    _room(room, W, D, H, Y0, floor, K.mat_basic("mwall", (0.015, 0.016, 0.02), 0.5),
          K.mat_basic("mceil", (0.01, 0.01, 0.012), 0.7))
    gold, black = K.mat_gold(), K.mat_basic("mblack", (0.01, 0.01, 0.012), 0.3, coat=0.5)
    # dinding LED: berita utama + panel samping
    news = _tex("news_main", screens.news, headline="SIAPA YANG MENGENDALIKAN OPINI?")
    K.box("ledframe", (0, D / 2 - 0.05, 2.75), (W * 0.78, 0.1, 3.3), black, coll=room)
    K.plane("led", (0, D / 2 - 0.11, 2.75), (W * 0.76, 3.15), K.mat_image_emit("led", news, 1.3), rot=(math.pi / 2, 0, 0),
            coll=room)
    for s in (-1, 1):
        img = _tex(f"news_side{s}", screens.chart, up=s > 0, seed=40 + s, title="RATING")
        K.plane(f"side{s}", (s * (W / 2 - 0.05), 1.0, 2.6), (2.6, 1.5), K.mat_image_emit(f"sd{s}", img, 1.0),
                rot=(math.pi / 2, 0, -s * math.pi / 2), coll=room)
    # meja anchor melengkung (busur dari balok) dengan list emas bercahaya
    R, cy = 3.2, 3.6
    deskm = K.mat_basic("deskm", (0.32, 0.32, 0.34), 0.3, metal=0.7, coat=1.0)
    for i in range(13):
        a = math.radians(-55 + i * (110 / 12))
        x, y = R * math.sin(a), cy - R * math.cos(a) + R
        y = cy - R * math.cos(a) * 0.35
        K.box(f"desk{i}", (x, y, 0.5), (0.58, 0.8, 1.0), deskm, rot=(0, 0, a * 0.35), coll=room)
        K.box(f"deskt{i}", (x, y, 1.02), (0.6, 0.9, 0.04), K.mat_basic("dtop", (0.9, 0.9, 0.92), 0.2), rot=(0, 0, a * 0.35),
              coll=room)
        K.box(f"deskl{i}", (x, y - 0.42, 0.55), (0.6, 0.02, 0.05), K.mat_emit("dled", (1.0, 0.72, 0.35), 6),
              rot=(0, 0, a * 0.35), coll=room)
    # lantai: garis LED dan lingkaran panggung
    K.cylinder("stage_ring", (0, -1.0, 0.005), 1.6, 0.01, K.mat_emit("sring", (1.0, 0.72, 0.35), 1.5), coll=room)
    K.cylinder("stage_in", (0, -1.0, 0.008), 1.55, 0.012, K.mat_basic("sin", (0.02, 0.02, 0.025), 0.25, coat=0.5),
               coll=room)
    # rig lampu studio (silinder & kotak) di langit-langit
    for i, x in enumerate((-3.5, -1.2, 1.2, 3.5)):
        K.box(f"truss{i}", (x, 0, H - 0.35), (0.12, 12, 0.12), K.mat_basic("truss", (0.15, 0.15, 0.16), 0.4, metal=1),
              coll=room)
        for j, y in enumerate((-3, 1, 4)):
            K.cylinder(f"can{i}{j}", (x, y, H - 0.65), 0.16, 0.4, black, coll=room)
    for i, (x, y) in enumerate(((-2.5, -3.5), (2.5, -3.5))):
        K.light_spot(f"studio{i}", (x, y, H - 0.7), (0, -1.0, 1.4), 650, (1.0, 0.9, 0.8), angle=40, coll=room)
    K.light_spot("back_spot", (0, 3.0, H - 0.7), (0, -1.0, 1.6), 400, (0.6, 0.75, 1.0), angle=35, coll=room)
    K.light_spot("desk_spot", (0, -1.5, H - 0.5), (0, 2.6, 0.9), 500, (1.0, 0.88, 0.75), angle=45, coll=room)
    K.light_area("desk_under", (0, 1.9, 0.12), 4.0, 60, (1.0, 0.7, 0.35), size_y=0.3, coll=room,
                 rot=(math.radians(180), 0, 0))
    K.light_area("led_glow", (0, D / 2 - 1.0, 2.8), W * 0.7, 120, (0.7, 0.8, 1.0), size_y=3, rot=(math.radians(-90), 0, 0),
                 coll=room)
    # foreground: kamera studio di tripod (siluet)
    _safe(K.import_fit, "vintage_video_camera", (-2.6, -5.4, 1.2), height=0.35, rot=(0, 0, math.radians(20)),
          collection=fg)
    K.cylinder("tripod", (-2.6, -5.4, 0.6), 0.03, 1.2, black, coll=fg)
    K.fog(density=0.012, color=(0.8, 0.85, 1.0), size=(W - 0.3, D - Y0 - 0.3, H - 0.2), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _cam(fmt, (0.2, -6.4, 1.6), (0, 1.0, 1.7), lens_v=20, lens_h=26)
    bpy.context.scene.view_settings.exposure = 0.4
    K.compositor(bloom=0.8)
    return dict(stages={"center": (0, -1.0, 0), "left": (-2.0, -1.6, 0), "right": (2.0, -1.6, 0),
                        "desk": (0, 2.6, 0)}, fg=fg,
                notes="Studio berita malam: dinding LED berita, meja anchor melengkung list emas, rig lampu & kabut tipis.")


# ============================================================ 7. KANTOR CEO (bisnis, penjualan, marketing)
def ceo_office(fmt):
    """Kantor eksekutif golden hour: jendela kaca penuh ke kota, meja kayu besar, rak & sofa kulit."""
    K.world_hdri("industrial_sunset_02_puresky", strength=0.6, rot_deg=180, bg_strength=0.9)
    room, fg, out = K.collection("ROOM"), K.collection("FG"), K.collection("OUTSIDE")
    W = 10.0 if fmt == "vertical" else 16.0
    D, H, Y0 = 10.0, 3.8, -7.0
    floor = K.mat_pbr("cfloor", "oak_wood_planks", scale=1.0, tint=(0.5, 0.36, 0.25), rough_mult=0.9)
    wall = K.mat_pbr("cwall", "dark_paneled_wood", scale=1.0, tint=(0.35, 0.26, 0.2), rough_mult=0.9)
    ceil = K.mat_basic("cceil", (0.55, 0.52, 0.48), 0.8)
    L = D / 2 - Y0
    cy = (D / 2 + Y0) / 2
    K.plane("floor", (0, cy, 0), (W, L), floor, coll=room, uv_scale=(W / 2, L / 2))
    K.plane("ceiling", (0, cy, H), (W, L), ceil, rot=(math.pi, 0, 0), coll=room)
    for s in (-1, 1):
        K.box(f"wall{s}", (s * (W / 2 + 0.15), cy, H / 2), (0.3, L, H), wall, coll=room)
    K.box("frontwall", (0, Y0 - 0.15, H / 2), (W, 0.3, H), wall, coll=room)
    # dinding kaca belakang + kusen gelap
    glass = K.mat_glass("cglass", tint=(0.92, 0.95, 1.0))
    K.box("glass", (0, D / 2, H / 2), (W, 0.03, H), glass, coll=room)
    frame = K.mat_basic("cframe", (0.02, 0.02, 0.022), 0.4, metal=0.6)
    n = int(W / 1.6)
    for i in range(n + 1):
        K.box(f"mull{i}", (-W / 2 + i * W / n, D / 2, H / 2), (0.06, 0.1, H), frame, coll=room)
    K.box("transom", (0, D / 2, 0.08), (W, 0.12, 0.16), frame, coll=room)
    # kota di luar (siang menjelang senja), 120 m di bawah
    city_blocks(out, origin=(0, 60, -120), span=(1400, 1200), n=900, hmin=20, hmax=140, seed=21, wmin=15, wmax=35,
                cell=(2.4, 3.6))
    K.plane("ground_out", (0, 700, -120), (3000, 2400), K.mat_basic("cg", (0.05, 0.05, 0.055), 0.8), coll=out)
    # meja eksekutif
    desk_w = K.mat_pbr("cdesk", "dark_wood", scale=1.0, tint=(0.4, 0.28, 0.2), rough_mult=0.6)
    K.box("desk_top", (0, 2.4, 0.76), (2.6, 1.1, 0.07), desk_w, bevel=0.015, coll=room)
    for s in (-1, 1):
        K.box(f"desk_side{s}", (s * 1.15, 2.4, 0.38), (0.2, 1.0, 0.74), desk_w, coll=room)
    K.box("desk_front", (0, 1.93, 0.42), (2.3, 0.05, 0.6), desk_w, coll=room)
    K.box("desk_trim", (0, 1.86, 0.76), (2.6, 0.012, 0.02), K.mat_gold("ctrim"), coll=room)
    _safe(K.import_fit, "classic_laptop", (0.3, 2.45, 0.795), size=0.38, rot=(0, 0, math.pi), collection=room)
    _safe(K.import_fit, "desk_lamp_arm_01", (-0.95, 2.6, 0.795), height=0.55, collection=room)
    _safe(K.import_fit, "modern_arm_chair_01", (0, 3.3, 0), height=1.0, rot=(0, 0, math.pi), collection=room)
    # sofa & meja kopi di samping, rak buku di dinding kiri
    _safe(K.import_fit, "sofa_02", (W / 2 - 1.0, -0.5, 0), size=2.2, rot=(0, 0, math.pi / 2), collection=room)
    _safe(K.import_fit, "modern_coffee_table_01", (W / 2 - 2.3, -0.5, 0), size=1.1, collection=room)
    bookshelf(room, -W / 2 + 0.3, 0.5, 2.8, H - 0.5, seed=31, rot_z=-math.pi / 2)
    _safe(K.import_fit, "potted_plant_04", (-W / 2 + 0.8, 3.8, 0), height=1.6, collection=room)
    _safe(K.import_fit, "potted_plant_02", (-2.8, -5.2, 0), height=1.9, collection=fg)
    # cahaya: matahari senja masuk dari jendela (sinar volumetrik), isi hangat dari dalam
    K.light_sun((78, 0, 200), energy=4.0, color=(1.0, 0.7, 0.45), angle=1.5)
    _key((-3, -5.5, 2.8), (0, -1, 1.2), size=2.5, energy=200, coll=room)
    K.light_area("ceil_fill", (0, -1.0, H - 0.05), 4, 120, (1.0, 0.88, 0.72), coll=room)
    K.fog(density=0.006, color=(1.0, 0.85, 0.7), size=(W - 0.2, L - 0.2, H - 0.1), loc=(0, cy, H / 2), collection=room)
    _cam(fmt, (0.3, -6.3, 1.6), (0, 1.5, 1.45), lens_v=20, lens_h=26)
    bpy.context.scene.view_settings.exposure = 0.0
    K.compositor(bloom=0.5)
    return dict(stages={"center": (0, -0.8, 0), "left": (-1.8, -1.3, 0), "right": (1.8, -1.3, 0), "desk": (0, 3.2, 0)},
                fg=fg, notes="Kantor CEO saat golden hour: jendela kaca penuh ke kota, meja kayu gelap list emas.")


# ============================================================ 8. STUDIO PRODUK (iklan komersial, buku, produk)
def product_studio(fmt):
    """Studio iklan: cyclorama gelap tanpa sudut, podium berlampu emas, softbox & rim light."""
    K.world_color((0.0, 0.0, 0.0))
    room, fg = K.collection("ROOM"), K.collection("FG")
    # cyclorama: lantai melengkung ke dinding (profil kurva diekstrusi)
    cu = bpy.data.curves.new("cyc", "CURVE")
    cu.dimensions = "2D"
    sp = cu.splines.new("POLY")
    prof = [(-12, 0)] + [(4 + 2.5 * math.sin(a), 2.5 - 2.5 * math.cos(a)) for a in [i * math.pi / 2 / 16 for i in range(17)]] \
        + [(6.5, 9)]
    sp.points.add(len(prof) - 1)
    for p, (y, z) in zip(sp.points, prof):
        p.co = (0, y, z, 1)
    cu.extrude = 0
    o = bpy.data.objects.new("cyc", cu)
    room.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={"value": (40, 0, 0)})
    bpy.ops.object.mode_set(mode="OBJECT")
    o.location.x = -20
    bpy.ops.object.shade_smooth()
    o.data.materials.append(K.mat_basic("cycm", (0.045, 0.04, 0.038), 0.55))
    # podium produk
    gold = K.mat_gold("pgold", 0.2)
    K.cylinder("podium", (1.2, 1.2, 0.45), 0.7, 0.9, K.mat_basic("pod", (0.015, 0.015, 0.017), 0.18, coat=1.0), verts=96,
               bevel=0.02, coll=room)
    K.cylinder("podium_ring", (1.2, 1.2, 0.905), 0.71, 0.012, K.mat_emit("pring", (1.0, 0.72, 0.35), 10), verts=96, coll=room)
    K.cylinder("podium_base", (1.2, 1.2, 0.02), 0.85, 0.04, gold, verts=96, coll=room)
    # softbox (geometri terlihat) + lampu
    for s, (x, y) in ((-1, (-3.2, -1.0)), (1, (3.6, 0.5))):
        sb = K.box(f"softbox{s}", (x, y, 2.6), (1.2, 0.08, 1.6), K.mat_emit(f"sb{s}", (1.0, 0.95, 0.9), 2.5), coll=room)
        K.look_at(sb, (0.5, 0.5, 1.0))
        sb.rotation_euler.x += math.pi / 2
        K.cylinder(f"stand{s}", (x, y, 1.2), 0.02, 2.4, K.mat_basic("st", (0.05, 0.05, 0.05), 0.4, metal=1), coll=room)
    _key((-3.0, -1.0, 2.6), (0.4, 0.5, 1.0), size=1.6, energy=500, color=(1.0, 0.92, 0.85), coll=room)
    _key((3.6, 0.5, 2.6), (0.6, 0.6, 1.1), size=1.6, energy=250, color=(1.0, 0.85, 0.6), name="fill", coll=room)
    _key((0.5, 4.5, 3.0), (0.3, 0.3, 1.4), size=2.5, energy=600, color=(1.0, 0.75, 0.4), name="rim", coll=room)
    K.light_spot("pod_spot", (1.2, 0.0, 4.5), (1.2, 1.2, 0.9), 400, (1.0, 0.85, 0.65), angle=22, coll=room)
    # bias gradasi di dinding (sorot lembut di belakang)
    K.light_spot("wall_spot", (0, -2, 0.4), (0, 6.3, 3.5), 700, (0.95, 0.75, 0.5), angle=60, blend=1.0, coll=room)
    _cam(fmt, (0.0, -6.5, 1.45), (0.2, 0.8, 1.15), lens_v=30, lens_h=36)
    bpy.context.scene.view_settings.exposure = 0.3
    K.compositor(bloom=0.6)
    return dict(stages={"center": (-0.8, -0.2, 0), "left": (-1.8, -0.6, 0), "right": (2.6, -0.2, 0),
                        "product": (1.2, 1.2, 0.9)}, fg=fg,
                notes="Studio iklan produk: cyclorama gelap, podium hitam berlampu emas; panggung 'product' = atas podium.")


# ============================================================ 9. JALAN KOTA MALAM HUJAN (storytelling, kisah nyata, misteri)
def street_night_rain(fmt):
    """Jalan kota Indonesia malam setelah hujan: aspal basah memantul, lampu jalan, papan neon, ruko kiri-kanan."""
    K.world_hdri("qwantani_night_puresky", strength=0.25, bg_strength=0.35)
    st, fg, out = K.collection("STREET"), K.collection("FG"), K.collection("OUTSIDE")
    asphalt = K.mat_pbr("wet_asphalt", "asphalt_02", scale=1.0, tint=(0.35, 0.35, 0.37), rough_mult=0.25, bump=0.3)
    side = K.mat_pbr("sidewalk", "concrete_pavers", scale=1.0, tint=(0.5, 0.5, 0.5), rough_mult=0.5)
    K.plane("road", (0, 40, 0), (7.0, 120), asphalt, coll=st, uv_scale=(2, 34))
    for s in (-1, 1):
        K.box(f"curb{s}", (s * 3.6, 40, 0.07), (0.2, 120, 0.14), K.mat_basic("curb", (0.4, 0.4, 0.4), 0.6), coll=st)
        K.plane(f"walk{s}", (s * 5.2, 40, 0.14), (3.0, 120), side, coll=st, uv_scale=(1.5, 60))
    # ruko 2-3 lantai: blok bertekstur dengan jendela & kanopi
    bricks = [K.mat_pbr("rk_a", "painted_plaster_wall", scale=1.0, tint=(0.55, 0.5, 0.45)),
              K.mat_pbr("rk_b", "white_plaster_rough_01", scale=1.0, tint=(0.4, 0.42, 0.45)),
              K.mat_pbr("rk_c", "red_brick", scale=1.0, tint=(0.5, 0.42, 0.38))]
    win_lit = K.mat_emit("winlit", (1.0, 0.62, 0.34), 0.45)
    win_dark = K.mat_basic("windark", (0.02, 0.025, 0.03), 0.1, metal=0.5)
    signs = ["WARUNG KOPI", "APOTEK", "HOTEL MELATI", "BENGKEL", "TOKO EMAS", "LAUNDRY", "NASI GORENG", "PERCETAKAN"]
    neon_cols = [(1.0, 0.25, 0.3), (0.3, 0.9, 1.0), (1.0, 0.75, 0.3), (0.6, 0.4, 1.0)]
    rnd = random.Random(5)
    for s in (-1, 1):
        y = -6.0
        k = 0
        while y < 70:
            w = rnd.uniform(5.0, 7.5)
            h = rnd.choice([6.5, 7.0, 9.5, 10.0])
            x = s * 9.5
            K.box(f"ruko{s}_{k}", (x, y + w / 2, h / 2), (5.6, w - 0.1, h), bricks[k % 3], coll=st)
            for fl in range(1, int(h // 3.2)):
                for j in range(2):
                    m = win_lit if rnd.random() < 0.45 else win_dark
                    K.plane(f"w{s}{k}{fl}{j}", (x - s * 2.81, y + w * (0.3 + 0.4 * j), fl * 3.2 + 1.4), (1.3, 1.5), m,
                            rot=(math.pi / 2, 0, s * math.pi / 2), coll=st)
            K.plane(f"shop{s}{k}", (x - s * 2.81, y + w / 2, 1.5), (w * 0.7, 2.4),
                    win_lit if rnd.random() < 0.6 else win_dark, rot=(math.pi / 2, 0, s * math.pi / 2), coll=st)
            K.box(f"awning{s}{k}", (x - s * 3.4, y + w / 2, 3.0), (1.3, w - 0.3, 0.06),
                  K.mat_basic(f"aw{k}", rnd.choice([(0.35, 0.05, 0.05), (0.05, 0.2, 0.3), (0.25, 0.25, 0.27)]), 0.5),
                  rot=(0, s * math.radians(-12), 0), coll=st)
            if rnd.random() < 0.7:
                img = _tex(f"neon_{k}_{s}", screens.wall_text, signs[(k * 2 + (s > 0)) % len(signs)])
                col = neon_cols[(k + (s > 0)) % 4]
                K.plane(f"sign{s}{k}", (x - s * 2.85, y + w / 2, 4.2), (min(w * 0.8, 4.5), 0.9),
                        K.mat_image_emit(f"sg{s}{k}", img, 2.5), rot=(math.pi / 2, 0, s * math.pi / 2), coll=st)
                K.light_area(f"sgl{s}{k}", (x - s * 3.4, y + w / 2, 4.2), 1.5, 60, col, rot=(0, s * math.pi / 2, 0), coll=st)
            y += w
            k += 1
    # lampu jalan
    lamp = _safe(K.import_fit, "street_lamp_01", (-3.9, 2.0, 0.14), height=6.0, collection=st)
    for i, y in enumerate((2.0, 18.0, 34.0, 50.0)):
        if lamp and i:
            K.duplicate_linked(lamp, (-3.9, y, 0.14), collection=st)
        K.light_spot(f"lampl{i}", (-3.2, y, 5.6), (-1.5, y, 0), 900, (1.0, 0.7, 0.4), angle=75, blend=0.8, coll=st)
        K.light_spot(f"lampr{i}", (3.2, y + 8, 5.6), (1.5, y + 8, 0), 700, (1.0, 0.72, 0.45), angle=75, blend=0.8, coll=st)
    # genangan: bidang air tipis di beberapa titik (pantulan tajam)
    puddle = water_mat("puddle", (0.01, 0.01, 0.012), scale=30, strength=0.05)
    for i, (x, y, sx, sy) in enumerate(()):
        bpy.ops.mesh.primitive_circle_add(vertices=32, radius=1.0, fill_type="NGON", location=(x, y, 0.004))
        pd = bpy.context.object
        pd.scale = (sx, sy, 1)
        pd.data.materials.append(puddle)
        K._to(pd, st)
    K.fog(density=0.0035, color=(0.75, 0.8, 0.95), size=(30, 120, 25), loc=(0, 40, 12), collection=st)
    _key((2.5, -6.0, 3.0), (0, -1, 1.2), size=2.0, energy=180, color=(0.7, 0.8, 1.0), coll=st)
    _safe(K.import_fit, "trashbag", (3.2, -3.0, 0.14), height=0.6, collection=fg)
    _cam(fmt, (0.6, -7.0, 1.4), (0, 6, 1.9), lens_v=22, lens_h=28)
    bpy.context.scene.view_settings.exposure = 0.6
    K.compositor(bloom=0.9)
    return dict(stages={"center": (0, -1.5, 0), "left": (-1.8, -1.0, 0), "right": (1.8, -1.0, 0),
                        "sidewalk": (-4.8, 1.0, 0.14)}, fg=fg,
                notes="Jalan ruko malam setelah hujan: aspal basah memantul neon & lampu jalan, kabut tipis.")


# ============================================================ 10. GEDUNG PARLEMEN (politik, kekuasaan)
def parliament(fmt):
    """Ruang sidang: tribun bertingkat di kiri-kanan menghadap lorong tengah, podium & lambang emas generik."""
    K.world_color((0.01, 0.008, 0.007))
    room, fg = K.collection("ROOM"), K.collection("FG")
    W = 16.0 if fmt == "vertical" else 22.0
    D, H, Y0 = 18.0, 8.0, -10.0
    floor = K.mat_pbr("pfloor", "marble_01", scale=3.0, tint=(0.35, 0.3, 0.26), rough_mult=0.7)
    wall = K.mat_pbr("pwall", "wooden_panels", scale=1.0, tint=(0.45, 0.3, 0.2), rough_mult=0.9)
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("pceil", (0.1, 0.075, 0.06), 0.7))
    carpet = K.mat_pbr("pcarpet", "dirty_carpet", scale=1.2, tint=(0.38, 0.05, 0.05))
    K.plane("aisle", (0, -1.0, 0.006), (3.6, 17), carpet, coll=room)
    desk = K.mat_pbr("pdesk", "dark_wood", scale=1.0, tint=(0.42, 0.28, 0.18), rough_mult=0.7)
    seat = K.mat_pbr("pseat", "fabric_leather_02", scale=1.0, tint=(0.55, 0.08, 0.07))
    tier = K.mat_basic("tier", (0.07, 0.05, 0.04), 0.6)
    gold = K.mat_gold("pgold", 0.25)
    # tribun: 5 baris per sisi, naik menjauhi lorong; meja panjang + kursi kulit merah berjajar
    items_t, items_d, items_s = [], [], []
    for s in (-1, 1):
        for row in range(5):
            x = s * (2.6 + row * 1.15)
            z = row * 0.38
            y0, y1 = -7.5, 6.0
            L = y1 - y0
            items_t.append((x, (y0 + y1) / 2, z / 2 if z else 0.01, 1.15, L, max(0.02, z), 0))
            items_d.append((x - s * 0.35, (y0 + y1) / 2, z + 0.38, 0.4, L, 0.76, 0))
            items_d.append((x - s * 0.36, (y0 + y1) / 2, z + 0.765, 0.46, L, 0.03, 0))
            n = int(L / 0.85)
            for i in range(n):
                y = y0 + 0.45 + i * 0.85
                items_s.append((x + s * 0.18, y, z + 0.25, 0.5, 0.55, 0.5, 0))
                items_s.append((x + s * 0.42, y, z + 0.65, 0.12, 0.55, 0.8, 0))
    K.boxes_mesh("tiers", items_t, [tier], room)
    K.boxes_mesh("desks", items_d, [desk], room)
    K.boxes_mesh("seats", items_s, [seat], room)
    for s in (-1, 1):   # list emas di tepi meja depan
        K.box(f"dtrim{s}", (s * 2.6 - s * 0.56, -0.75, 0.74), (0.012, 13.5, 0.02), gold, coll=room)
    # podium pimpinan & lambang
    K.box("dais", (0, D / 2 - 1.8, 0.35), (8.0, 3.0, 0.7), desk, coll=room)
    K.box("dais_step", (0, D / 2 - 3.45, 0.17), (5.0, 0.4, 0.34), desk, coll=room)
    K.box("bench", (0, D / 2 - 1.2, 1.25), (6.0, 0.8, 1.1), desk, bevel=0.02, coll=room)
    K.box("lectern", (0, D / 2 - 3.0, 1.2), (1.2, 0.6, 1.0), desk, bevel=0.02, coll=room)
    K.box("lectern_trim", (0, D / 2 - 3.31, 1.62), (1.2, 0.02, 0.04), gold, coll=room)
    emb = _tex("emblem", screens.wall_text, "★  DEWAN  ★")
    K.cylinder("emblem_disc", (0, D / 2 - 0.02, 5.2), 1.1, 0.1, gold, rot=(math.pi / 2, 0, 0), verts=64, coll=room)
    K.plane("emblem_txt", (0, D / 2 - 0.3, 3.4), (4.4, 0.7), K.mat_image_emit("embt", emb, 1.2), rot=(math.pi / 2, 0, 0),
            coll=room)
    for s in (-1, 1):
        K.box(f"banner{s}", (s * 3.4, D / 2 - 0.05, 4.8), (1.3, 0.05, 5.4), K.mat_basic("banner", (0.35, 0.03, 0.04), 0.8),
              coll=room)
        K.box(f"bannerg{s}", (s * 3.4, D / 2 - 0.08, 2.1), (1.3, 0.05, 0.1), gold, coll=room)
        for i in range(5):     # pilaster berlist emas di dinding samping
            K.box(f"pil{s}{i}", (s * (W / 2 - 0.12), -7 + i * 3.4, H / 2), (0.25, 0.5, H), desk, coll=room)
    for i, y in enumerate((-4.0, 2.0)):
        _safe(K.import_fit, "Chandelier_02", (0, y, H - 1.8), height=1.4, collection=room)
        K.light_point(f"chl{i}", (0, y, H - 1.5), 350, (1.0, 0.78, 0.5), radius=0.4, coll=room)
    K.light_spot("dais_spot", (0, 3.0, H - 0.4), (0, D / 2 - 3.0, 1.3), 1300, (1.0, 0.85, 0.65), angle=32, coll=room)
    for s in (-1, 1):
        K.light_area(f"tierlight{s}", (s * 5, -1, H - 0.1), 3, 500, (1.0, 0.85, 0.7), size_y=12, coll=room)
    _key((-3, -8.5, 4.0), (0, -2.0, 1.2), size=3.0, energy=500, coll=room)
    K.fog(density=0.004, color=(1.0, 0.85, 0.7), size=(W - 0.3, D - Y0 - 0.3, H - 0.2), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _cam(fmt, (0.2, -9.0, 1.7), (0, 3.0, 2.1), lens_v=20, lens_h=26)
    bpy.context.scene.view_settings.exposure = 0.4
    K.compositor(bloom=0.6)
    return dict(stages={"center": (0, -2.5, 0), "left": (-1.2, -3.2, 0), "right": (1.2, -3.2, 0),
                        "lectern": (0, D / 2 - 3.6, 0.0)}, fg=fg,
                notes="Ruang sidang parlemen: tribun kursi kulit merah di kiri-kanan, karpet merah, podium & lambang emas generik.")


# ============================================================ 11. RERUNTUHAN KUNO (sejarah dunia, peradaban, filsafat)
def ancient_ruins(fmt):
    """Reruntuhan kuil klasik saat golden hour: barisan pilar (sebagian patah), lantai batu, balok berserakan."""
    K.world_hdri("kloppenheim_06_puresky", strength=0.8, rot_deg=60, res="4k")
    land, fg = K.collection("RUINS"), K.collection("FG")
    stone = K.mat_pbr("rstone", "monastery_stone_floor", scale=1.0, tint=(0.75, 0.68, 0.58))
    marble = K.mat_pbr("rmarble", "marble_01", scale=2.0, tint=(0.85, 0.8, 0.72), rough_mult=1.6)
    ground = K.mat_pbr("rground", "dry_ground_rocks", scale=1.0, tint=(0.7, 0.6, 0.48))
    K.terrain("land", size=400, res=200, height=3.0, noise_scale=1.2, mat=ground, coll=land, seed=8, flatten_center=1.0,
              flat_radius=30)
    K.plane("approach", (0, -12, 0.01), (20, 14), stone, coll=land, uv_scale=(5, 3.5))
    K.box("platform", (0, 8, 0.25), (16, 26, 0.5), stone, bevel=0.05, coll=land)
    K.box("step1", (0, -5.3, 0.17), (16.6, 0.4, 0.34), stone, coll=land)
    rnd = random.Random(12)
    for side in (-1, 1):
        for i in range(7):
            y = -1 + i * 3.4
            h = 7.5 if rnd.random() > 0.35 else rnd.uniform(2.0, 5.0)
            c = column(land, side * 5.5, y, h, 0.55, marble)
            c.location.z += 0.5
            for ob in bpy.data.objects:
                if ob.name.startswith((f"colb{side * 5.5:.1f}_{y:.1f}", f"colc{side * 5.5:.1f}_{y:.1f}")):
                    ob.location.z += 0.5
            if h < 7:   # kepala pilar jatuh di tanah
                bpy.data.objects[f"colc{side * 5.5:.1f}_{y:.1f}"].location = (side * (5.5 + rnd.uniform(0.8, 2)), y + 1.0, 0.62)
                K.cylinder(f"drum{side}{i}", (side * (6.8 + rnd.uniform(0, 2)), y - 0.8, 0.5), 0.55, 1.1, marble,
                           rot=(math.pi / 2, 0, rnd.uniform(0, 3)), verts=40, coll=land)
    K.box("architrave", (5.5, 8.5, 8.4), (1.4, 18, 0.9), marble, coll=land)
    K.box("architrave_b", (0, 21.5, 8.4), (12.6, 1.4, 0.9), marble, coll=land)
    _pyramid("pediment", (0, 21.5, 8.85), 1.0, 0.1, marble, land)
    for i in range(18):     # balok berserakan
        K.box(f"block{i}", (rnd.uniform(-12, 12), rnd.uniform(-4, 30), 0.3), (rnd.uniform(0.6, 1.6), rnd.uniform(0.6, 1.2),
              rnd.uniform(0.4, 0.8)), marble, rot=(0, 0, rnd.uniform(0, 3)), bevel=0.06, coll=land)
    for i in range(6):
        _safe(K.import_fit, "namaqualand_boulder_02", (rnd.uniform(-30, 30), rnd.uniform(25, 60), 0), size=rnd.uniform(3, 6),
              collection=land)
    K.ridge("hills", 500, x_span=(-900, 900), base_z=-10, height=70, seed=3, mat=K.mat_basic("hill", (0.3, 0.25, 0.2), 0.9),
            coll=land, peaks=8)
    K.light_sun((76, 0, 205), energy=4.5, color=(1.0, 0.75, 0.5), angle=1.0)
    K.fog(density=0.0015, color=(1.0, 0.85, 0.7), size=(1500, 1500, 400), loc=(0, 400, 150), collection=land)
    _cam(fmt, (0.5, -10.0, 1.6), (0, 6, 2.6), lens_v=22, lens_h=28)
    bpy.context.scene.view_settings.exposure = -0.3
    K.compositor(bloom=0.4)
    return dict(stages={"center": (0, -2.0, 0.5), "left": (-2.0, -1.4, 0.5), "right": (2.0, -1.4, 0.5)}, fg=fg,
                notes="Reruntuhan kuil klasik golden hour: pilar marmer (sebagian patah), balok berserakan, bukit jauh.")


# ============================================================ 12. GURUN & PIRAMIDA (sejarah kuno, peradaban)
def desert_pyramids(fmt):
    """Gurun pasir senja dengan piramida besar di kejauhan, bukit pasir bergelombang, kabut debu hangat."""
    K.world_sky(sun_elev=6.0, sun_rot=0.35, strength=0.6, dust=4.0, air=1.2)
    land, fg = K.collection("DESERT"), K.collection("FG")
    sand = K.mat_pbr("sand", "sand_01", scale=1.0, tint=(0.9, 0.7, 0.48), rough_mult=1.0)
    K.terrain("dunes", size=900, res=260, height=9.0, noise_scale=0.35, mat=sand, coll=land, seed=14, flatten_center=1.0,
              flat_radius=6)
    blocks = K.mat_pbr("pyr", "sandstone_blocks_08", scale=12.0, tint=(0.85, 0.68, 0.48))
    _pyramid("pyr1", (-60, 420, -2), 230, 140, blocks, land, rot=0.3)
    _pyramid("pyr2", (140, 640, -2), 210, 128, blocks, land, rot=0.2)
    _pyramid("pyr3", (260, 520, -2), 100, 62, blocks, land, rot=0.25)
    K.light_sun((83, 0, 160), energy=4.0, color=(1.0, 0.7, 0.42), angle=1.0)
    K.fog(density=0.0012, color=(1.0, 0.78, 0.55), size=(2000, 2000, 300), loc=(0, 700, 140), collection=land)
    _safe(K.import_fit, "sand_rocks_small_01", (-2.6, -4.5, 0), size=2.0, collection=fg)
    _cam(fmt, (0.4, -9.0, 1.5), (0, 0, 2.4), lens_v=26, lens_h=32)
    bpy.context.scene.view_settings.exposure = -0.2
    K.compositor(bloom=0.5)
    return dict(stages={"center": (0, 0, 0), "left": (-1.8, -0.5, 0), "right": (1.8, -0.5, 0)}, fg=fg,
                notes="Gurun senja: piramida raksasa di kejauhan, bukit pasir, kabut debu hangat.")


# ============================================================ 13. PELATARAN SUCI (sejarah Islam — simbolis, TANPA figur nabi)
def sacred_courtyard(fmt):
    """Pelataran berarkade lengkung runcing di malam hari: lentera kuningan, lantai marmer, kubah & bulan sabit.
    Dipakai untuk kisah sejarah Islam secara simbolis — lingkungan, cahaya & artefak; tidak menggambarkan para nabi."""
    starfield_world(density=0.998, strength=5.0, nebula=(0.02, 0.03, 0.08))
    court, fg = K.collection("COURT"), K.collection("FG")
    W = 14.0 if fmt == "vertical" else 22.0
    marble = K.mat_pbr("smarble", "marble_01", scale=2.0, tint=(0.85, 0.82, 0.78), rough_mult=0.5)
    stone = K.mat_pbr("sstone", "white_sandstone_bricks", scale=1.0, tint=(0.8, 0.72, 0.6))
    gold = K.mat_gold("sgold", 0.25)
    K.plane("floor", (0, 6, 0), (W + 8, 40), marble, coll=court, uv_scale=(8, 16))
    # arkade di kedua sisi: pilar + lengkung runcing
    for s in (-1, 1):
        x = s * W / 2
        K.box(f"arcwall{s}", (x + s * 1.2, 8, 4.5), (0.6, 30, 9), stone, coll=court)
        for i in range(8):
            y = -4 + i * 3.4
            K.cylinder(f"pil{s}{i}", (x, y, 1.8), 0.22, 3.6, marble, verts=24, coll=court)
            K.box(f"pilcap{s}{i}", (x, y, 3.7), (0.55, 0.55, 0.2), stone, coll=court)
            if i < 7:
                a = _arch_curve(f"arch{s}{i}", 0, 0, 3.4, 1.9, 0, 0.18, stone, court)
                a.rotation_euler = (0, 0, math.pi / 2)
                a.location = (x, y + 1.7, 3.8)
        K.box(f"arctop{s}", (x, 8, 6.4), (0.7, 30, 1.0), stone, coll=court)
        K.box(f"arcgold{s}", (x - s * 0.36, 8, 5.95), (0.02, 30, 0.06), gold, coll=court)
    # gerbang lengkung besar di ujung + kubah di baliknya + bulan sabit
    K.box("gatewall", (0, 22.5, 6), (W + 2.4, 1.2, 12), stone, coll=court)
    gate = _arch_curve("gate", 0, 21.85, 4.2, 4.0, 4.2, 0.28, gold, court)
    K.box("gate_dark", (0, 21.9, 3.0), (4.0, 0.1, 6.0), K.mat_emit("gatein", (1.0, 0.66, 0.35), 0.3), coll=court)
    K.sphere("dome", (0, 30, 12), 7.5, K.mat_basic("dome", (0.9, 0.7, 0.4), 0.3, metal=0.8), coll=court)
    K.cylinder("drum", (0, 30, 9), 7.5, 6, stone, coll=court)
    K.cylinder("finial", (0, 30, 20.2), 0.08, 1.6, gold, coll=court)
    K.sphere("moon", (-40, 300, 110), 9.0, K.mat_emit("moon", (1.0, 0.95, 0.85), 6), coll=court)
    K.sphere("moon_cut", (-37, 296, 112), 8.6, K.mat_basic("mooncut", (0, 0, 0), 1.0), coll=court)
    # lentera gantung di setiap lengkung + kolam pantul di tengah
    lantern = _safe(K.import_fit, "brass_diya_lantern", (-W / 2 + 0.6, -2.3, 2.4), height=0.6, collection=court)
    for s in (-1, 1):
        for i in range(7):
            y = -2.3 + i * 3.4
            if lantern and not (s == -1 and i == 0):
                K.duplicate_linked(lantern, (s * (W / 2 - 0.6), y, 2.4), collection=court)
            K.light_point(f"lan{s}{i}", (s * (W / 2 - 0.6), y, 2.6), 60, (1.0, 0.62, 0.3), radius=0.15, coll=court)
    pool = water_mat("pool", (0.005, 0.01, 0.02), scale=6, strength=0.03)
    K.box("pool_rim", (0, 9, 0.12), (3.0, 10.0, 0.24), marble, coll=court)
    K.box("pool", (0, 9, 0.2), (2.6, 9.6, 0.1), pool, coll=court)
    K.light_sun((60, 0, 30), energy=0.25, color=(0.6, 0.7, 1.0), angle=0.5)
    _key((-3, -7, 3.5), (0, -1.5, 1.2), size=3.0, energy=200, color=(1.0, 0.75, 0.5), coll=court)
    K.fog(density=0.004, color=(0.7, 0.75, 0.95), size=(60, 60, 30), loc=(0, 10, 14), collection=court)
    _cam(fmt, (0.4, -9.0, 1.6), (0, 8, 3.2), lens_v=22, lens_h=28)
    bpy.context.scene.view_settings.exposure = 0.7
    K.compositor(bloom=0.8)
    return dict(stages={"center": (0, -1.8, 0), "left": (-2.2, -1.2, 0), "right": (2.2, -1.2, 0)}, fg=fg,
                notes="Pelataran berarkade malam (simbolis, tanpa figur nabi): lentera kuningan, kolam pantul, kubah & bulan sabit.")


# ============================================================ 14. SAWAH TERASERING (kisah masyarakat, desa, Indonesia)
def _terrace_mat():
    """Material teras: bidang datar = petak sawah (air memantul + padi muda), bidang miring = pematang tanah berumput."""
    m = bpy.data.materials.new("terrace")
    m.use_nodes = True
    nt = m.node_tree
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    flat = nt.nodes.new("ShaderNodeMapRange")
    flat.inputs[1].default_value = 0.93
    flat.inputs[2].default_value = 0.985
    nt.links.new(sep.outputs[2], flat.inputs[0])
    battr = nt.nodes.new("ShaderNodeAttribute")
    battr.attribute_name = "berm"
    notb = nt.nodes.new("ShaderNodeMath"); notb.operation = "SUBTRACT"; notb.inputs[0].default_value = 1.0
    nt.links.new(battr.outputs["Fac"], notb.inputs[1])
    flat2 = nt.nodes.new("ShaderNodeMath"); flat2.operation = "MULTIPLY"
    nt.links.new(flat.outputs[0], flat2.inputs[0]); nt.links.new(notb.outputs[0], flat2.inputs[1])
    # padi: rumpun titik-titik hijau di atas air
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 3.5
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    clump = nt.nodes.new("ShaderNodeMath"); clump.operation = "LESS_THAN"; clump.inputs[1].default_value = 0.11
    nt.links.new(vor.outputs["Distance"], clump.inputs[0])
    water = nt.nodes.new("ShaderNodeBsdfPrincipled")
    water.inputs["Base Color"].default_value = (0.015, 0.02, 0.02, 1)
    water.inputs["Roughness"].default_value = 0.01
    rice = nt.nodes.new("ShaderNodeBsdfPrincipled")
    rice.inputs["Base Color"].default_value = (0.16, 0.36, 0.05, 1)
    rice.inputs["Roughness"].default_value = 0.6
    rice.inputs["Subsurface Weight"].default_value = 0.2
    paddy = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(clump.outputs[0], paddy.inputs[0])
    nt.links.new(water.outputs[0], paddy.inputs[1])
    nt.links.new(rice.outputs[0], paddy.inputs[2])
    dike = nt.nodes.new("ShaderNodeBsdfPrincipled")
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.13, 0.1, 0.06, 1)
    ramp.color_ramp.elements[1].color = (0.18, 0.3, 0.07, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], dike.inputs["Base Color"])
    dike.inputs["Roughness"].default_value = 0.9
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(flat2.outputs[0], mix.inputs[0])
    nt.links.new(dike.outputs[0], mix.inputs[1])
    nt.links.new(paddy.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def village_ricefield(fmt):
    """Pagi di sawah terasering: petak air memantul langit & padi muda, saung bambu, pohon kelapa, gunung berkabut."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=0.9, rot_deg=40, res="4k")
    land, fg = K.collection("FIELD"), K.collection("FG")
    # bukit dikuantisasi -> teras mengikuti garis kontur (organik, seperti sawah sungguhan)
    from mathutils import noise as mn
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=480, y_subdivisions=560, size=1, location=(0, 0, 0))
    hill = bpy.context.object
    hill.name = "terraces"
    me = hill.data
    berm_vals = [0.0] * len(me.vertices)
    for v in me.vertices:
        x, y = v.co.x * 260, v.co.y * 420 + 202     # y: -8..412 m ke depan
        base = max(0.0, (y + 1.0) * 0.13 - max(0.0, y - 120) * 0.1) + 2.2 * mn.noise(Vector((x / 40, y / 40, 0.3))) + 0.6 * abs(x) / 30
        step = 0.7
        q = math.floor(base / step) * step
        frac = (base - q) / step
        z = q + step * max(0.0, (frac - 0.88) / 0.12) ** 2      # tepi pematang curam di akhir tiap anak tangga
        if 0.8 < frac <= 0.88:      # bibir pematang: gundukan kecil sebelum turun
            z -= 0.18 * math.sin((frac - 0.8) / 0.08 * math.pi)
        berm_vals[v.index] = 1.0 if frac > 0.78 else 0.0
        v.co = (x, y, -z - 0.3 if y > -1.6 else -0.3)      # teras MENURUN ke lembah: petak air terlihat dari atas
    at = me.attributes.new("berm", "FLOAT", "POINT")
    at.data.foreach_set("value", berm_vals)
    hill.data.materials.append(_terrace_mat())
    K._to(hill, land)
    K.plane("path", (0, -4.6, 0.03), (60, 6.0), K.mat_pbr("path", "brown_mud_02", scale=1.0, tint=(0.5, 0.42, 0.3)),
            coll=land, uv_scale=(15, 1.9))
    K.box("dike_edge", (0, -1.6, -0.12), (60, 0.8, 0.36), K.mat_pbr("dk", "brown_mud_leaves_01", scale=1.0,
          tint=(0.4, 0.38, 0.25)), coll=land)
    # saung bambu beratap ijuk di pematang kanan
    bamboo = K.mat_basic("bamboo", (0.42, 0.33, 0.18), 0.6)
    thatch = K.mat_pbr("thatch", "wood_chips", scale=1.0, tint=(0.35, 0.27, 0.15))
    sx, sy = 5.4, -4.4
    for dx in (-1.1, 1.1):
        for dy in (-0.9, 0.9):
            K.cylinder(f"post{dx}{dy}", (sx + dx, sy + dy, 1.25), 0.07, 2.5, bamboo, coll=land)
    K.box("deck", (sx, sy, 0.55), (2.5, 2.0, 0.08), bamboo, coll=land)
    roof = _pyramid("roof", (sx, sy, 2.3), 4.0, 1.5, thatch, land)
    roof.scale = (1.0, 0.85, 1.0)
    palm = _safe(K.import_fit, "island_tree_01", (-7, -3.8, 0.0), height=10, collection=land)
    if palm:
        for (x, y, z) in ((-18, 22, -6.0), (14, 30, -9.0), (24, 14, -4.0), (-26, 40, -12), (32, 46, -14)):
            K.duplicate_linked(palm, (x, y, z), rot=(0, 0, x * 0.3), collection=land)
    K.ridge("mount", 900, x_span=(-1600, 1600), base_z=-20, height=380, seed=21, peaks=4,
            mat=K.mat_basic("mtn", (0.1, 0.16, 0.17), 0.9, emission=(0.35, 0.45, 0.5), estr=0.2), coll=land)
    K.light_sun((58, 0, 140), energy=3.5, color=(1.0, 0.88, 0.7), angle=2)
    K.fog(density=0.0006, color=(0.85, 0.9, 0.95), size=(2000, 2000, 200), loc=(0, 900, 60), collection=land)
    _cam(fmt, (0.3, -9.5, 2.4), (0, 14, -0.8), lens_v=24, lens_h=30)
    bpy.context.scene.view_settings.exposure = 0.0
    K.compositor(bloom=0.4)
    return dict(stages={"center": (0, -4.0, 0.03), "left": (-2.0, -3.6, 0.03), "right": (2.0, -3.6, 0.03)}, fg=fg,
                notes="Sawah terasering pagi: petak air memantul langit, padi muda, saung bambu, pohon kelapa, gunung berkabut.")


# ============================================================ 15. MEDAN PERANG (sejarah perang)
def _smoke_mat(name, density=0.25, color=(0.07, 0.065, 0.06)):
    """Asap volumetrik bergumpal: kepadatan = noise x gradien bola (tepi lembut, bukan 'balon')."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(nz.outputs["Fac"], mul.inputs[0]); nt.links.new(grad.outputs["Fac"], mul.inputs[1])
    thr = nt.nodes.new("ShaderNodeMapRange")
    thr.inputs[1].default_value = 0.12
    thr.inputs[2].default_value = 0.45
    thr.inputs[4].default_value = density
    nt.links.new(mul.outputs[0], thr.inputs[0])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*color, 1)
    nt.links.new(thr.outputs[0], pv.inputs["Density"])
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    return m


def battlefield_ruins(fmt):
    """Kota hancur setelah pertempuran: dinding bata runtuh bergerigi, puing, kawah, asap bergumpal & api."""
    K.world_hdri("the_sky_is_on_fire", strength=0.7, rot_deg=30, res="4k")
    land, fg = K.collection("WAR"), K.collection("FG")
    mud = K.mat_pbr("wmud", "brown_mud_02", scale=1.0, tint=(0.42, 0.36, 0.3), rough_mult=1.6)
    K.terrain("ground", size=300, res=220, height=0.45, noise_scale=0.9, mat=mud, coll=land, seed=31, flatten_center=1.0,
              flat_radius=14)
    brick = K.mat_pbr("wbrick", "broken_brick_wall", scale=1.0, tint=(0.55, 0.45, 0.4))
    conc = K.mat_pbr("wconc", "concrete_debris", scale=1.0, tint=(0.5, 0.48, 0.45))
    rnd = random.Random(9)
    # dinding runtuh: kolom-kolom bata bertinggi acak -> siluet atas bergerigi (dibaca jelas sebagai 'runtuh')
    walls = [(-7.5, 9, 0.2, 9), (8.5, 14, -0.15, 11), (-12, 24, 0.35, 12), (13, 30, -0.3, 10), (-4, 42, 0.05, 14),
             (16, 50, 0.1, 12), (-18, 56, 0.2, 10)]
    for wi, (x, y, rz, w) in enumerate(walls):
        items = []
        hmax = rnd.uniform(5, 10)
        seg = 0.6
        for k in range(int(w / seg)):
            t = k / (w / seg)
            h = max(0.6, hmax * (1 - abs(t - rnd.uniform(0.3, 0.7)) * 1.6) + rnd.uniform(-1.5, 1.0))
            items.append((-w / 2 + k * seg + seg / 2, 0, h / 2, seg, 0.45, h, 0))
        o = K.boxes_mesh(f"wall{wi}", items, [brick], land)
        o.location = (x, y, 0)
        o.rotation_euler = (0, 0, rz)
        for k in range(rnd.randint(2, 4)):   # lubang jendela gelap
            K.box(f"hole{wi}{k}", (x + rnd.uniform(-w / 3, w / 3), y - 0.25, rnd.uniform(1.5, 3.5)), (1.0, 0.1, 1.3),
                  K.mat_basic("hole", (0.01, 0.01, 0.01), 1.0), rot=(0, 0, rz), coll=land)
    for i in range(70):    # puing
        x = rnd.uniform(-16, 16)
        y = rnd.uniform(-1, 45)
        if abs(x) < 2.2 and y < 3:
            continue
        sz = rnd.uniform(0.2, 1.2)
        K.box(f"debris{i}", (x, y, sz * 0.3), (sz, sz * rnd.uniform(0.6, 1.4), sz * rnd.uniform(0.3, 0.7)),
              conc if i % 3 else brick, rot=(rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 3)), coll=land)
    sand = K.mat_basic("sandbag", (0.32, 0.27, 0.18), 0.95)
    for k in range(7):     # tumpukan karung pasir (benteng darurat)
        K.box(f"sandbag{k}", (5.2 + (k % 4) * 0.62 - (k // 4) * 0.3, 4.5, 0.17 + (k // 4) * 0.3), (0.6, 0.38, 0.3), sand,
              bevel=0.1, rot=(0, 0, 0.15), coll=land)
    crates = _safe(K.import_fit, "wooden_military_crate", (-4.2, 2.5, 0), size=1.0, rot=(0, 0, 0.4), collection=land)
    if crates:
        K.duplicate_linked(crates, (-4.9, 3.4, 0), rot=(0, 0, 1.1), collection=land)
    # api (cahaya + bara kecil) & asap bergumpal naik
    for i, (x, y) in enumerate(((-8, 12), (11, 26), (-15, 38), (4, 50))):
        K.light_point(f"fire{i}", (x, y, 1.0), 1800, (1.0, 0.42, 0.1), radius=1.0, coll=land)
        for k in range(6):
            K.sphere(f"ember{i}{k}", (x + rnd.uniform(-0.8, 0.8), y + rnd.uniform(-0.8, 0.8), 0.15), rnd.uniform(0.1, 0.25),
                     K.mat_emit(f"emb{i}{k}", (1.0, 0.38, 0.08), 12), coll=land, seg=12)
        sm = K.sphere(f"smokev{i}", (x + 3, y + 3, 10), 7.0, _smoke_mat(f"smoke{i}"), coll=land, seg=16)
        sm.scale = (1.0, 1.0, 1.7)
        sm.rotation_euler = (0, 0.35, 0)
    K.light_sun((80, 0, 190), energy=2.5, color=(1.0, 0.55, 0.3), angle=3)
    K.fog(density=0.004, color=(0.9, 0.6, 0.45), size=(600, 600, 120), loc=(0, 200, 50), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2, energy=150, color=(1.0, 0.6, 0.35), coll=land)
    _safe(K.import_fit, "concrete_road_barrier", (3.2, -5.0, 0), size=2.2, rot=(0, 0, 0.6), collection=fg)
    _cam(fmt, (0.4, -9.0, 1.5), (0, 6, 2.6), lens_v=22, lens_h=28)
    bpy.context.scene.view_settings.exposure = -0.1
    K.compositor(bloom=0.7)
    return dict(stages={"center": (0, -1.5, 0), "left": (-2.0, -1.0, 0), "right": (2.0, -1.0, 0)}, fg=fg,
                notes="Kota hancur pasca-pertempuran: dinding bata runtuh bergerigi, puing, api & asap bergumpal, langit jingga.")


# ============================================================ 16. LAB PSIKOLOGI (psikologi, perilaku, pikiran)
def psych_lab(fmt):
    """Ruang gelap surealis: hologram otak emas melayang di atas platform melingkar, panel data, lantai cermin."""
    K.world_color((0.002, 0.003, 0.006))
    room, fg = K.collection("LAB"), K.collection("FG")
    W = 12.0 if fmt == "vertical" else 18.0
    D, H, Y0 = 12.0, 6.0, -8.0
    floor = K.mat_basic("lfloor", (0.01, 0.01, 0.012), rough=0.08, coat=1.0)
    _room(room, W, D, H, Y0, floor, K.mat_basic("lwall", (0.006, 0.007, 0.01), 0.5), K.mat_basic("lceil", (0.005, 0.005, 0.007), 0.7))
    gold = K.mat_emit("holo_gold", (1.0, 0.72, 0.35), 4)
    cyan = K.mat_emit("holo_cyan", (0.3, 0.8, 1.0), 2)
    # platform melingkar berlapis
    K.cylinder("plat", (0, 3.0, 0.1), 2.6, 0.2, K.mat_basic("plat", (0.02, 0.02, 0.025), 0.2, coat=1.0), verts=96, coll=room)
    K.cylinder("plat_ring", (0, 3.0, 0.205), 2.62, 0.01, gold, verts=96, coll=room)
    K.cylinder("plat_ring2", (0, 3.0, 0.21), 1.9, 0.01, cyan, verts=96, coll=room)
    # "otak": bola terdistorsi noise -> wireframe bercahaya + inti lembut
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0, location=(0, 3.0, 2.6))
    br = bpy.context.object
    br.name = "brain"
    br.scale = (1.15, 1.35, 0.95)
    tex = bpy.data.textures.new("gyri", "MARBLE")
    tex.noise_scale = 0.25
    tex.turbulence = 6
    dm = br.modifiers.new("gyri", "DISPLACE")
    dm.texture = tex
    dm.strength = 0.12
    wf = br.modifiers.new("wire", "WIREFRAME")
    wf.thickness = 0.008
    br.data.materials.append(gold)
    K._to(br, room)
    K.sphere("brain_core", (0, 3.0, 2.6), 0.85, K.mat_emit("core", (0.35, 0.6, 1.0), 0.8), coll=room).scale = (1.15, 1.35, 0.95)
    for i in range(3):    # cincin orbit data
        bpy.ops.mesh.primitive_torus_add(major_radius=1.9 + i * 0.35, minor_radius=0.008, location=(0, 3.0, 2.6),
                                         rotation=(math.radians(70 + i * 12), math.radians(i * 35), 0))
        t = bpy.context.object
        t.data.materials.append(gold if i % 2 == 0 else cyan)
        K._to(t, room)
    # panel data melayang
    img = _tex("brain_panel", screens.brain_holo)
    for i, (x, y, rz) in enumerate(((-3.6, 2.0, 0.5), (3.6, 2.0, -0.5), (-4.2, 5.0, 0.2), (4.2, 5.0, -0.2))):
        K.plane(f"panel{i}", (x, y, 2.3), (1.8, 1.1), K.mat_image_emit(f"pn{i}", img, 1.2), rot=(math.pi / 2, 0, rz), coll=room)
    # garis lantai bercahaya menuju platform
    for s in (-1, 1):
        K.box(f"floorline{s}", (s * 0.9, -2.5, 0.003), (0.02, 9.0, 0.004), K.mat_emit("fl", (1.0, 0.72, 0.35), 3), coll=room)
    K.light_point("holo_light", (0, 3.0, 2.6), 500, (0.6, 0.75, 1.0), radius=0.8, coll=room)
    K.light_spot("top", (0, 1.0, H - 0.2), (0, -1.0, 0), 600, (1.0, 0.85, 0.65), angle=35, coll=room)
    _key((-3, -6, 3.0), (0, -1.0, 1.2), size=2, energy=120, color=(0.7, 0.8, 1.0), coll=room)
    K.fog(density=0.02, color=(0.6, 0.7, 1.0), size=(W - 0.3, D - Y0 - 0.3, H - 0.2), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _cam(fmt, (0.3, -7.2, 1.5), (0, 2.5, 1.9), lens_v=22, lens_h=28)
    bpy.context.scene.view_settings.exposure = 0.5
    K.compositor(bloom=1.0)
    return dict(stages={"center": (0, -0.8, 0), "left": (-2.0, -0.2, 0), "right": (2.0, -0.2, 0)}, fg=fg,
                notes="Ruang pikiran surealis: hologram otak emas melayang, panel data, lantai cermin berkabut biru.")


# ============================================================ 17. PERMUKAAN PLANET (sains, teknologi, semesta)
def space_planet(fmt):
    """Permukaan bulan berbatu: planet raksasa bercincin di langit, bintang & nebula, cahaya bintang keras."""
    starfield_world(density=0.9985, strength=10.0, nebula=(0.06, 0.03, 0.12))
    land, fg = K.collection("MOON"), K.collection("FG")
    regolith = K.mat_pbr("regolith", "rocky_terrain_02", scale=1.0, tint=(0.42, 0.42, 0.44))
    K.terrain("surface", size=600, res=240, height=4.0, noise_scale=1.4, mat=regolith, coll=land, seed=41, flatten_center=1.0,
              flat_radius=14)
    rnd = random.Random(3)
    for i in range(10):
        _safe(K.import_fit, f"moon_rock_0{rnd.randint(1, 7)}", (rnd.uniform(-30, 30), rnd.uniform(6, 80), -0.2),
              size=rnd.uniform(1.5, 7.0), rot=(0, 0, rnd.uniform(0, 6)), collection=land)
    K.ridge("crater_rim", 700, x_span=(-1400, 1400), base_z=-30, height=90, seed=9, peaks=6,
            mat=K.mat_basic("rim", (0.3, 0.3, 0.32), 0.9), coll=land)
    # planet raksasa: pita gas + atmosfer + cincin
    pm = bpy.data.materials.new("gasgiant")
    pm.use_nodes = True
    nt = pm.node_tree
    b = K._bsdf(pm)
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 3.0; wave.inputs["Distortion"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.55, 0.32, 0.16, 1)
    ramp.color_ramp.elements[1].color = (0.95, 0.82, 0.6, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    planet = K.sphere("planet", (-180, 1400, 520), 420, pm, coll=land)
    planet.rotation_euler = (0.35, 0.2, 0)
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=760, fill_type="NOTHING", location=planet.location)
    ring = bpy.context.object
    ring.rotation_euler = (math.radians(72), 0.3, 0)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.extrude_region_shrink_fatten(TRANSFORM_OT_shrink_fatten={"value": 110})
    bpy.ops.mesh.edge_face_add()
    bpy.ops.object.mode_set(mode="OBJECT")
    ring.data.materials.append(_translucent("ringm", (0.75, 0.65, 0.5), 0.45))
    K._to(ring, land)
    K.light_sun((62, 0, 125), energy=4.0, color=(1.0, 0.95, 0.9), angle=0.5)
    _key((-3, -7, 3.0), (0, -1, 1.2), size=2.5, energy=120, color=(0.7, 0.75, 1.0), coll=land)
    _cam(fmt, (0.4, -9.0, 1.5), (0, 0, 2.6), lens_v=24, lens_h=30)
    bpy.context.scene.view_settings.exposure = 0.6
    K.compositor(bloom=0.5)
    return dict(stages={"center": (0, -0.5, 0), "left": (-1.8, -0.2, 0), "right": (1.8, -0.2, 0)}, fg=fg,
                notes="Permukaan bulan: planet raksasa bercincin & nebula di langit, batuan regolit, cahaya bintang keras.")


# ============================================================ 18. HUTAN BERKABUT (misteri, alam, dokumenter)
def misty_forest(fmt):
    """Hutan konifer berkabut dengan berkas cahaya matahari, jalan setapak tanah, batu berlumut & pakis."""
    K.world_hdri("kloofendal_overcast_puresky", strength=0.5, res="2k")
    land, fg = K.collection("FOREST"), K.collection("FG")
    floor = K.mat_pbr("ffloor", "forest_floor", scale=1.0, tint=(0.55, 0.5, 0.42))
    K.terrain("ground", size=200, res=160, height=1.5, noise_scale=1.5, mat=floor, coll=land, seed=17, flatten_center=1.0,
              flat_radius=4)
    K.plane("trail", (0, 20, 0.012), (3.2, 60), K.tepi_samar(K.mat_pbr("trail", "stony_dirt_path", scale=1.0, tint=(0.6, 0.52, 0.42))),
            coll=land, uv_scale=(1, 19))
    # pohon detail (varian ringan ~0,5 juta poligon, di-instance) dekat; konifer sederhana jauh di dalam kabut
    fir = _safe(K.import_fit, "fir_tree_01", (-4.5, 7, 0), height=16, collection=land, keep="_b_")
    rnd = random.Random(4)
    if fir:
        _scatter(fir, 22, (-22, 22, 2, 40), 7, land, scale=(0.8, 1.3), avoid=lambda x, y: abs(x) < 2.6 or (abs(x) < 5 and y < 5))
    needle = K.mat_basic("needles", (0.04, 0.07, 0.05), 0.85)
    for i in range(60):
        x, y = rnd.uniform(-45, 45), rnd.uniform(30, 110)
        if abs(x) < 3:
            continue
        _conifer(f"far{i}", (x, y, 0), rnd.uniform(14, 24), needle, land)
    for i in range(6):
        _safe(K.import_fit, "rock_moss_set_02", (rnd.choice([-1, 1]) * rnd.uniform(2.8, 8), rnd.uniform(-2, 22), 0), size=1.8,
              collection=land)
    pakis = _safe(K.import_fit, "fern_02", (-3.4, 3.2, 0), height=0.55, collection=land)          # semak rendah di kiri-kanan jalan
    if pakis:
        _scatter(pakis, 46, (-9, 9, -5, 18), 23, land, scale=(0.5, 1.25), avoid=lambda x, y: abs(x) < 1.9 or (y < -2.5 and abs(x) < 3.2))
    _safe(K.import_fit, "fern_02", (-2.4, -4.5, 0), height=0.9, collection=fg)
    _safe(K.import_fit, "fern_02", (2.9, -3.6, 0), height=0.8, collection=fg)
    K.light_sun((50, 0, 155), energy=5.0, color=(1.0, 0.88, 0.7), angle=0.8)
    K.fog(density=0.014, color=(0.8, 0.86, 0.92), size=(160, 160, 40), loc=(0, 40, 19), collection=land)
    _key((-3, -7, 3), (0, -1, 1.2), size=2.5, energy=120, color=(0.85, 0.9, 1.0), coll=land)
    _cam(fmt, (0.3, -8.5, 1.5), (0, 8, 2.6), lens_v=22, lens_h=28)
    bpy.context.scene.view_settings.exposure = 0.2
    K.compositor(bloom=0.5)
    return dict(stages={"center": (0, -1.5, 0), "left": (-1.4, -1.0, 0), "right": (1.4, -1.0, 0)}, fg=fg,
                notes="Hutan konifer berkabut dengan berkas cahaya, jalan setapak — misteri & alam.")


# ============================================================ 19. RUANG KELAS / KULIAH (edukasi)
def lecture_hall(fmt):
    """Ruang kelas siang: papan tulis hijau dengan tulisan kapur, meja-kursi kayu berderet, jendela bercahaya matahari."""
    K.world_hdri("kloofendal_43d_clear_puresky", strength=0.8, rot_deg=90, bg_strength=1.2)
    room, fg = K.collection("CLASS"), K.collection("FG")
    W = 9.0 if fmt == "vertical" else 14.0
    D, H, Y0 = 12.0, 3.6, -7.0
    floor = K.mat_pbr("clfloor", "wood_floor_worn", scale=1.0, tint=(0.6, 0.48, 0.36))
    wall = K.mat_pbr("clwall", "white_plaster_02", scale=1.0, tint=(0.85, 0.82, 0.74))
    L = D / 2 - Y0
    cy = (D / 2 + Y0) / 2
    K.plane("floor", (0, cy, 0), (W, L), floor, coll=room, uv_scale=(W / 2, L / 2))
    K.plane("ceiling", (0, cy, H), (W, L), K.mat_basic("clceil", (0.8, 0.8, 0.78), 0.9), rot=(math.pi, 0, 0), coll=room)
    K.box("backwall", (0, D / 2 + 0.15, H / 2), (W, 0.3, H), wall, coll=room)
    K.box("frontwall", (0, Y0 - 0.15, H / 2), (W, 0.3, H), wall, coll=room)
    K.box("lwall", (-W / 2 - 0.15, cy, H / 2), (0.3, L, H), wall, coll=room)
    # dinding jendela kanan (bukaan + kusen), cahaya matahari masuk
    K.box("rwall_low", (W / 2 + 0.15, cy, 0.5), (0.3, L, 1.0), wall, coll=room)
    K.box("rwall_top", (W / 2 + 0.15, cy, H - 0.3), (0.3, L, 0.6), wall, coll=room)
    for i in range(int(L / 2) + 1):
        K.box(f"rpier{i}", (W / 2 + 0.15, Y0 + i * 2.0, H / 2), (0.3, 0.5, H), wall, coll=room)
    # papan tulis
    board = _tex("chalkboard", screens.wall_text, "SEBAB  →  AKIBAT", color=(235, 235, 225))
    K.box("board_frame", (0, D / 2 - 0.04, 1.75), (4.4, 0.06, 1.5), K.mat_basic("bframe", (0.35, 0.25, 0.15), 0.6), coll=room)
    K.box("board", (0, D / 2 - 0.08, 1.75), (4.2, 0.04, 1.3), K.mat_basic("bgreen", (0.03, 0.09, 0.06), 0.85), coll=room)
    K.plane("board_txt", (0, D / 2 - 0.105, 1.8), (3.2, 0.6), K.mat_image_emit("btxt", board, 0.35), rot=(math.pi / 2, 0, 0),
            coll=room)
    K.box("teacher_desk", (1.6, D / 2 - 1.5, 0.4), (1.6, 0.7, 0.8), K.mat_pbr("tdesk", "wood_table_worn", scale=1.0),
          coll=room)
    # deret meja + kursi sekolah
    desk = _safe(K.import_fit, "SchoolDesk_01", (-1.4, 2.0, 0), height=0.75, rot=(0, 0, math.pi), collection=room)
    chair = _safe(K.import_fit, "SchoolChair_01", (-1.4, 1.4, 0), height=0.85, rot=(0, 0, math.pi), collection=room)
    cols = (-1.4, 1.4) if fmt == "vertical" else (-4.2, -1.4, 1.4, 4.2)
    for r in range(4):
        for c in cols:
            if (r, c) == (0, -1.4):
                continue
            y = 2.0 - r * 1.5 + 1.5
            if desk:
                K.duplicate_linked(desk, (c, y, 0), rot=(0, 0, math.pi), collection=room)
            if chair:
                K.duplicate_linked(chair, (c, y - 0.6, 0), rot=(0, 0, math.pi), collection=room)
    K.light_sun((50, 0, 250), energy=4.5, color=(1.0, 0.92, 0.8), angle=0.6)
    K.light_area("win_fill", (W / 2 - 0.3, 0, 2.0), 3.0, 300, (0.85, 0.9, 1.0), size_y=8, rot=(0, math.radians(-90), 0),
                 coll=room)
    K.light_area("ceil", (0, 0, H - 0.05), 4, 200, (1.0, 0.95, 0.88), size_y=8, coll=room)
    K.fog(density=0.008, color=(1.0, 0.95, 0.85), size=(W - 0.2, L - 0.2, H - 0.1), loc=(0, cy, H / 2), collection=room)
    _cam(fmt, (0.3, -6.3, 1.6), (0, 3.0, 1.5), lens_v=20, lens_h=26)
    bpy.context.scene.view_settings.exposure = -0.3
    K.compositor(bloom=0.3)
    return dict(stages={"center": (0, -0.6, 0), "left": (-1.6, -0.2, 0), "right": (1.6, -0.2, 0), "board": (0, 4.6, 0)},
                fg=fg, notes="Ruang kelas siang: papan tulis kapur, meja-kursi kayu, cahaya matahari dari jendela.")


ENVS2 = {"media_room": media_room, "ceo_office": ceo_office, "product_studio": product_studio,
         "street_night_rain": street_night_rain, "parliament": parliament, "ancient_ruins": ancient_ruins,
         "desert_pyramids": desert_pyramids, "sacred_courtyard": sacred_courtyard,
         "village_ricefield": village_ricefield, "battlefield_ruins": battlefield_ruins, "psych_lab": psych_lab,
         "space_planet": space_planet, "misty_forest": misty_forest, "lecture_hall": lecture_hall}

# genre -> lingkungan yang disarankan (dipakai pemilih otomatis saat produksi)
GENRE_ENVS = {
    "psychology": ["psych_lab", "elite_library"], "human_behavior": ["psych_lab", "street_night_rain"],
    "strategy": ["strategy_room"], "power": ["strategy_room", "parliament"], "influence": ["media_room"],
    "manipulation": ["media_room", "psych_lab"], "finance": ["trading_room"], "business": ["ceo_office"],
    "economics": ["trading_room", "ceo_office"], "world_history": ["ancient_ruins", "desert_pyramids"],
    "warfare_history": ["battlefield_ruins", "strategy_room"], "politics": ["parliament", "media_room"],
    "motivation": ["mountain_peak", "city_rooftop"], "education": ["lecture_hall", "elite_library"],
    "documentary": ["misty_forest", "ancient_ruins"], "storytelling": ["street_night_rain", "village_ricefield"],
    "real_life_society": ["village_ricefield", "street_night_rain"], "product_marketing": ["product_studio"],
    "book_marketing": ["elite_library", "product_studio"], "commercial_advertising": ["product_studio", "ceo_office"],
    "islamic_history": ["sacred_courtyard", "desert_pyramids"], "prophets_stories": ["sacred_courtyard"],
    "civilization": ["ancient_ruins", "desert_pyramids"], "philosophy": ["ancient_ruins", "elite_library"],
    "science": ["space_planet", "psych_lab"], "technology": ["psych_lab", "space_planet"],
    "mystery": ["misty_forest", "street_night_rain"], "biography": ["elite_library", "ceo_office"],
}
