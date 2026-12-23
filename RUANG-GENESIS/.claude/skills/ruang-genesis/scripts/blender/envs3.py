"""RUANG GENESIS — Library lingkungan 3D (bagian 3): kehidupan sehari-hari Indonesia, sejarah Nusantara & dunia,
profesi, kriminal, konten kreator. Aturan seni sama dengan envs2 (panggung bersih, cahaya terarah, skala nyata)."""
from __future__ import annotations

import math
import random

import bpy

import envkit as K
import screens
from envs import _cam, _tex, bookshelf, city_blocks, column, water_mat
from envs2 import _arch_curve, _conifer, _key, _pyramid, _room, _safe, _scatter, _translucent


def _fit(asset, loc, coll, **kw):
    return _safe(K.import_fit, asset, loc, collection=coll, **kw)


def _dup(src, loc, coll, rot=(0, 0, 0)):
    if src:
        return K.duplicate_linked(src, loc, rot=rot, collection=coll)


def _sign(name, text, loc, size, rot, coll, strength=1.2, color=(212, 167, 60)):
    img = _tex(name, screens.wall_text, text, color=color)
    return K.plane(name, loc, size, K.mat_image_emit(name, img, strength), rot=rot, coll=coll)


def _finish(fmt, cam, target, exposure=0.2, bloom=0.5, lens_v=20, lens_h=26):
    _cam(fmt, cam, target, lens_v=lens_v, lens_h=lens_h)
    bpy.context.scene.view_settings.exposure = exposure
    K.compositor(bloom=bloom)


# ============================================================ 20. RUMAH SAKIT (profesi medis, kisah nyata)
def hospital_ward(fmt):
    """Bangsal rumah sakit malam: lantai vinil mengilap, tirai pemisah, ranjang, monitor detak jantung, lampu dingin."""
    K.world_color((0.01, 0.012, 0.014))
    room, fg = K.collection("ROOM"), K.collection("FG")
    W = 9.0 if fmt == "vertical" else 14.0
    D, H, Y0 = 12.0, 3.2, -7.0
    floor = K.mat_pbr("hfloor", "long_white_tiles", scale=1.0, tint=(0.75, 0.82, 0.8), rough_mult=0.6)
    wall = K.mat_basic("hwall", (0.62, 0.7, 0.68), 0.8)
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("hceil", (0.8, 0.82, 0.82), 0.9))
    K.box("wainscot_l", (-W / 2 + 0.02, 0, 0.5), (0.05, D * 2, 1.0), K.mat_basic("hwain", (0.25, 0.45, 0.45), 0.5), coll=room)
    K.box("wainscot_r", (W / 2 - 0.02, 0, 0.5), (0.05, D * 2, 1.0), K.mat_basic("hwain2", (0.25, 0.45, 0.45), 0.5), coll=room)
    white = K.mat_basic("sheet", (0.85, 0.86, 0.88), 0.7)
    steel = K.mat_basic("steel", (0.6, 0.6, 0.62), 0.3, metal=1.0)
    curtain = K.mat_basic("curtain", (0.35, 0.6, 0.62), 0.8)
    for s in (-1, 1):
        for i, y in enumerate((-1.0, 2.6)):
            x = s * (W / 2 - 1.3)
            K.box(f"bed{s}{i}", (x, y, 0.55), (1.0, 2.0, 0.18), white, bevel=0.06, coll=room)
            K.box(f"bedframe{s}{i}", (x, y, 0.35), (1.05, 2.05, 0.08), steel, coll=room)
            K.box(f"pillow{s}{i}", (x, y + 0.75 * 1, 0.7), (0.7, 0.35, 0.12), white, bevel=0.05, coll=room)
            for dx in (-0.45, 0.45):
                for dy in (-0.95, 0.95):
                    K.cylinder(f"leg{s}{i}{dx}{dy}", (x + dx, y + dy, 0.16), 0.025, 0.32, steel, coll=room)
            # tirai pemisah (lipatan bergelombang)
            K.box(f"curtain{s}{i}", (x - s * 0.75, y, 1.2), (0.03, 2.3, 2.0), curtain, coll=room)
            # monitor detak jantung
            img = _tex(f"ecg{i}{s}", screens.chart, up=True, seed=60 + i, title="ECG", accent=(60, 255, 120), candles=False)
            K.box(f"mon{s}{i}", (x + s * 0.55, y + 1.15, 1.45), (0.45, 0.08, 0.35), K.mat_basic("monb", (0.05, 0.05, 0.06), 0.3),
                  coll=room)
            K.plane(f"mons{s}{i}", (x + s * 0.55, y + 1.1, 1.45), (0.4, 0.3), K.mat_image_emit(f"ms{s}{i}", img, 1.4),
                    rot=(math.pi / 2, 0, 0), coll=room)
            K.cylinder(f"iv{s}{i}", (x + s * 0.6, y - 0.9, 0.9), 0.015, 1.8, steel, coll=room)
            K.box(f"ivbag{s}{i}", (x + s * 0.6, y - 0.9, 1.75), (0.12, 0.04, 0.2), _translucent(f"ivb{s}{i}", (0.85, 0.9, 1.0), 0.5),
                  coll=room)
    _fit("wheelchair_01", (1.6, -3.4, 0), room, height=0.95, rot=(0, 0, 0.6))
    panel = K.mat_emit("hpanel", (0.85, 0.95, 1.0), 2.2)
    for y in (-4, -1, 2, 5):
        K.box(f"cl{y}", (0, y, H - 0.02), (1.2, 0.5, 0.02), panel, coll=room)
    K.light_area("ceil", (0, 0, H - 0.1), 2.5, 500, (0.85, 0.95, 1.0), size_y=10, coll=room)
    _key((-2.5, -6.0, 2.4), (0, -1.5, 1.2), size=2, energy=150, color=(1.0, 0.9, 0.8), coll=room)
    _sign("hsign", "RUANG RAWAT", (0, D / 2 - 0.02, 2.5), (2.6, 0.5), (math.pi / 2, 0, 0), room, 1.0, (40, 200, 120))
    K.fog(density=0.004, color=(0.85, 0.95, 1.0), size=(W - 0.2, D - Y0 - 0.2, H - 0.1), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.2, -6.3, 1.6), (0, 3.0, 1.3), exposure=-0.2, bloom=0.4)
    return dict(stages={"center": (0, -1.5, 0), "left": (-1.3, -2.6, 0), "right": (1.3, -2.6, 0), "bedside": (-1.8, 0.2, 0)},
                fg=fg, notes="Bangsal rumah sakit malam: ranjang bertirai, monitor ECG, cahaya dingin.")


# ============================================================ 21. RUANG SIDANG PENGADILAN (hukum, kriminal)
def _courtroom(fmt, sign, sign_id):
    """Ruang sidang: meja hakim tinggi berpanel kayu, kursi saksi, meja jaksa & pembela, palu, lambang timbangan generik."""
    K.world_color((0.01, 0.008, 0.006))
    room, fg = K.collection("ROOM"), K.collection("FG")
    W = 11.0 if fmt == "vertical" else 17.0
    D, H, Y0 = 13.0, 6.0, -8.0
    floor = K.mat_pbr("cfloor", "herringbone_parquet", scale=1.5, tint=(0.45, 0.32, 0.22), rough_mult=1.3)
    wall = K.mat_pbr("cwall", "dark_paneled_wood", scale=1.0, tint=(0.5, 0.35, 0.24))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("cceil", (0.15, 0.11, 0.08), 0.8))
    wood = K.mat_pbr("cdesk", "dark_wood", scale=1.0, tint=(0.45, 0.3, 0.2), rough_mult=0.7)
    gold = K.mat_gold("cgold", 0.3)
    green = K.mat_basic("cgreen", (0.05, 0.16, 0.08), 0.8)
    K.box("bench_dais", (0, D / 2 - 1.5, 0.45), (6.5, 2.2, 0.9), wood, coll=room)
    K.box("bench", (0, D / 2 - 1.9, 1.45), (5.5, 0.8, 1.1), wood, bevel=0.03, coll=room)
    K.box("bench_top", (0, D / 2 - 1.9, 2.02), (5.7, 1.0, 0.06), green, coll=room)
    K.box("bench_trim", (0, D / 2 - 2.32, 1.9), (5.5, 0.02, 0.04), gold, coll=room)
    for i, x in enumerate((-1.6, 0, 1.6)):
        _fit("chinese_armchair", (x, D / 2 - 1.1, 0.9), room, height=1.3, rot=(0, 0, math.pi))
    K.cylinder("seal", (0, D / 2 - 0.02, 4.0), 0.9, 0.08, gold, rot=(math.pi / 2, 0, 0), verts=64, coll=room)
    _sign(sign_id, sign, (0, D / 2 - 0.05, 2.75), (3.4, 0.55), (math.pi / 2, 0, 0), room, 1.0)
    # meja jaksa & pembela + kursi saksi
    for s in (-1, 1):
        K.box(f"table{s}", (s * 2.6, 1.0, 0.75), (2.4, 1.0, 0.06), wood, bevel=0.01, coll=room)
        K.box(f"tablef{s}", (s * 2.6, 0.55, 0.4), (2.4, 0.05, 0.7), wood, coll=room)
        for k in (-0.6, 0.6):
            _fit("dining_chair_02", (s * 2.6 + k, 1.7, 0), room, height=1.0, rot=(0, 0, math.pi))
    K.box("witness", (D * 0 + 3.4, D / 2 - 3.6, 0.55), (1.3, 1.2, 1.1), wood, coll=room)
    K.box("bar_rail", (0, -0.2 - 0.0, 0.9), (W - 0.6, 0.08, 0.06), wood, coll=room)
    for i in range(int(W / 0.4)):
        x = -W / 2 + 0.4 + i * 0.4
        if abs(x) < 0.7:
            continue
        K.cylinder(f"bal{i}", (x, -0.2, 0.45), 0.03, 0.9, wood, verts=12, coll=room)
    for s in (-1, 1):   # jendela tinggi bercahaya
        K.plane(f"win{s}", (s * (W / 2 - 0.02), 2.0, 3.6), (2.2, 3.0), K.mat_emit(f"cwin{s}", (0.9, 0.85, 0.7), 1.2),
                rot=(math.pi / 2, 0, -s * math.pi / 2), coll=room)
    _fit("Chandelier_03", (0, -1.5, H - 1.5), room, height=1.2)
    K.light_point("chl", (0, -1.5, H - 1.4), 300, (1.0, 0.8, 0.55), radius=0.3, coll=room)
    K.light_spot("judge", (0, 1.0, H - 0.3), (0, D / 2 - 1.9, 1.6), 800, (1.0, 0.86, 0.65), angle=35, coll=room)
    _key((-3, -7, 3.5), (0, -2.0, 1.3), size=3, energy=450, coll=room)
    K.fog(density=0.005, color=(1.0, 0.88, 0.7), size=(W - 0.3, D - Y0 - 0.3, H - 0.2), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.3, -7.2, 1.6), (0, 3.0, 1.8), exposure=0.3, bloom=0.5)
    return dict(stages={"center": (0, -2.2, 0), "left": (-2.0, -2.6, 0), "right": (2.0, -2.6, 0),
                        "judge": (0, D / 2 - 1.3, 0.9), "witness": (3.4, D / 2 - 3.2, 0)}, fg=fg,
                notes="Ruang sidang pengadilan: meja hakim tinggi, meja jaksa & pembela, pagar kayu, lambang timbangan generik.")


# ============================================================ 22. KANTOR TERBUKA (pegawai, korporasi)
def office_open(fmt):
    """Kantor modern siang: deret meja kerja dengan monitor, kursi, tanaman, jendela kaca ke kota, lampu panel."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=0.8, rot_deg=150, bg_strength=1.1)
    room, fg, out = K.collection("ROOM"), K.collection("FG"), K.collection("OUTSIDE")
    W = 11.0 if fmt == "vertical" else 17.0
    D, H, Y0 = 14.0, 3.2, -7.0
    floor = K.mat_pbr("ofloor", "laminate_floor_02", scale=1.0, tint=(0.55, 0.5, 0.45), rough_mult=1.0)
    wall = K.mat_basic("owall", (0.75, 0.74, 0.72), 0.85)
    L = D / 2 - Y0
    cy = (D / 2 + Y0) / 2
    K.plane("floor", (0, cy, 0), (W, L), floor, coll=room, uv_scale=(W / 2, L / 2))
    K.plane("ceiling", (0, cy, H), (W, L), K.mat_basic("oceil", (0.85, 0.85, 0.85), 0.9), rot=(math.pi, 0, 0), coll=room)
    K.box("lwall", (-W / 2 - 0.15, cy, H / 2), (0.3, L, H), wall, coll=room)
    K.box("frontwall", (0, Y0 - 0.15, H / 2), (W, 0.3, H), wall, coll=room)
    K.box("glass_back", (0, D / 2, H / 2), (W, 0.03, H), K.mat_glass("oglass"), coll=room)
    K.box("glass_r", (W / 2, cy, H / 2), (0.03, L, H), K.mat_glass("oglass2"), coll=room)
    frame = K.mat_basic("oframe", (0.1, 0.1, 0.11), 0.4, metal=0.6)
    for i in range(int(W / 1.5) + 1):
        K.box(f"om{i}", (-W / 2 + i * 1.5, D / 2, H / 2), (0.05, 0.08, H), frame, coll=room)
    city_blocks(out, origin=(0, 40, -40), span=(900, 700), n=500, hmin=20, hmax=120, seed=33, wmin=14, wmax=30, cell=(2.4, 3.6))
    K.plane("ground_out", (0, 400, -40), (2000, 1400), K.mat_basic("og", (0.08, 0.08, 0.09), 0.8), coll=out)
    desk = K.mat_basic("odesk", (0.85, 0.84, 0.82), 0.4)
    blk = K.mat_basic("oblk", (0.05, 0.05, 0.06), 0.4)
    chair = _fit("modern_arm_chair_01", (0, 0, -50), room, height=1.0)
    for r in range(3):
        for c in ((-2.6, 2.6) if fmt == "vertical" else (-5.0, -2.0, 2.0, 5.0)):
            y = 1.0 + r * 2.4
            K.box(f"d{r}{c}", (c, y, 0.74), (1.8, 0.8, 0.04), desk, coll=room)
            K.box(f"dl{r}{c}", (c, y, 0.37), (1.7, 0.05, 0.72), blk, coll=room)
            K.box(f"part{r}{c}", (c, y + 0.42, 1.0), (1.8, 0.04, 0.5), K.mat_basic("opart", (0.3, 0.35, 0.4), 0.8), coll=room)
            img = _tex(f"oscr{r}{c}", screens.chart, up=(r + int(c)) % 2 == 0, seed=80 + r * 5 + int(c), title="LAPORAN")
            K.box(f"om{r}{c}", (c, y + 0.2, 1.05), (0.7, 0.03, 0.42), blk, coll=room)
            K.plane(f"oms{r}{c}", (c, y + 0.18, 1.05), (0.66, 0.38), K.mat_image_emit(f"oms{r}{c}", img, 1.0), rot=(math.pi / 2, 0, 0),
                    coll=room)
            _dup(chair, (c, y - 0.7, 0), room, rot=(0, 0, math.pi))
    for (x, y) in ((-W / 2 + 0.6, 6.0), (W / 2 - 0.7, -2.5)):
        _fit("potted_plant_04", (x, y, 0), room, height=1.5)
    pm = K.mat_emit("opanel", (1.0, 0.98, 0.94), 2.0)
    for y in (-3, 0, 3, 6):
        for x in (-2.6, 2.6):
            K.box(f"op{x}{y}", (x, y, H - 0.02), (1.2, 0.6, 0.02), pm, coll=room)
    K.light_sun((60, 0, 210), energy=3.0, color=(1.0, 0.95, 0.88), angle=1.0)
    K.light_area("ofill", (0, 0, H - 0.1), 6, 400, (1.0, 0.97, 0.92), size_y=12, coll=room)
    _finish(fmt, (0.3, -6.3, 1.6), (0, 3.0, 1.2), exposure=-0.3, bloom=0.3)
    return dict(stages={"center": (0, -1.2, 0), "left": (-1.4, -1.6, 0), "right": (1.4, -1.6, 0)}, fg=fg,
                notes="Kantor terbuka siang: deret meja & monitor, partisi, jendela kaca ke kota.")


# ============================================================ 23. WARUNG KOPI MALAM (masyarakat, obrolan, kisah nyata)
def warung_kopi(fmt):
    """Warung kopi pinggir jalan malam: terpal, lampu bohlam kuning, meja kayu & kursi plastik, etalase, gerobak."""
    K.world_hdri("qwantani_night_puresky", strength=0.15, bg_strength=0.25)
    st, fg = K.collection("WARUNG"), K.collection("FG")
    floor = K.mat_pbr("wfloor", "concrete_floor_worn_001", scale=1.0, tint=(0.5, 0.48, 0.45))
    K.plane("ground", (0, 4, 0), (30, 30), floor, coll=st, uv_scale=(8, 8))
    K.plane("road", (0, -9, 0.002), (40, 6), K.mat_pbr("wroad", "asphalt_02", scale=1.0, tint=(0.3, 0.3, 0.32), rough_mult=0.5),
            coll=st, uv_scale=(10, 2))
    wall = K.mat_pbr("wwall", "painted_plaster_wall", scale=1.0, tint=(0.55, 0.5, 0.35))
    K.box("backwall", (0, 4.2, 1.8), (9, 0.2, 3.6), wall, coll=st)
    K.box("sidewall", (-4.5, 1.6, 1.8), (0.2, 5.4, 3.6), wall, coll=st)
    # terpal miring
    tarp = K.mat_basic("tarp", (0.08, 0.25, 0.45), 0.7)
    t = K.box("tarp", (0, 1.4, 2.75), (9.4, 6.0, 0.03), tarp, rot=(math.radians(-8), 0, 0), coll=st)
    for x in (-4.4, 4.4):
        K.cylinder(f"pole{x}", (x, -1.4, 1.25), 0.04, 2.5, K.mat_basic("pole", (0.25, 0.25, 0.27), 0.4, metal=1), coll=st)
    # etalase & meja
    wood = K.mat_pbr("wtable", "wood_table_worn", scale=1.0, tint=(0.6, 0.45, 0.3))
    K.box("counter", (-2.0, 3.4, 0.5), (3.6, 0.7, 1.0), wood, coll=st)
    K.box("glasscase", (-2.0, 3.4, 1.25), (3.4, 0.6, 0.5), K.mat_glass("wglass"), coll=st)
    for i in range(6):
        K.box(f"jar{i}", (-3.4 + i * 0.55, 3.4, 1.15), (0.18, 0.18, 0.28), _translucent(f"jar{i}", (0.9, 0.7, 0.3), 0.6), coll=st)
    chair = _fit("plastic_monobloc_chair_01", (0, 0, -20), st, height=0.85)
    for i, (x, y) in enumerate(((1.8, 1.8), (2.8, -0.2))):
        K.box(f"table{i}", (x, y, 0.72), (1.4, 0.7, 0.04), wood, coll=st)
        for lx in (-0.6, 0.6):
            for ly in (-0.28, 0.28):
                K.cylinder(f"tl{i}{lx}{ly}", (x + lx, y + ly, 0.36), 0.025, 0.72, wood, coll=st)
        for k, (dx, rz) in enumerate(((-0.4, math.pi), (0.4, 0))):
            _dup(chair, (x + dx * 2.2, y + (0.6 if rz == math.pi else -0.6), 0), st, rot=(0, 0, rz + 0.3 * (k - 0.5)))
        _fit("pot_enamel_01", (x - 0.3, y, 0.74), st, height=0.12)
    _sign("wsign", "WARUNG KOPI", (0.6, 4.08, 2.15), (3.0, 0.6), (math.pi / 2, 0, 0), st, 1.6, (240, 220, 160))
    # bohlam gantung
    for i, x in enumerate((-2.5, 0.5, 3.0)):
        K.cylinder(f"wire{i}", (x, 1.2, 2.55), 0.005, 0.4, K.mat_basic("wire", (0.02, 0.02, 0.02), 0.5), coll=st)
        K.sphere(f"bulb{i}", (x, 1.2, 2.3), 0.07, K.mat_emit(f"wb{i}", (1.0, 0.75, 0.4), 40), coll=st, seg=16)
        K.light_point(f"bl{i}", (x, 1.2, 2.25), 120, (1.0, 0.7, 0.4), radius=0.05, coll=st)
    _fit("street_lamp_02", (5.5, -5.5, 0), st, height=6)
    K.light_spot("streetl", (5.0, -5.5, 5.8), (3, -4, 0), 600, (1.0, 0.65, 0.35), angle=70, coll=st)
    _fit("trashbag", (-4.0, -1.0, 0), fg, height=0.5)
    K.fog(density=0.008, color=(0.9, 0.8, 0.7), size=(40, 30, 10), loc=(0, 0, 5), collection=st)
    _finish(fmt, (0.4, -6.0, 1.5), (0, 2.0, 1.3), exposure=0.6, bloom=0.8, lens_v=22, lens_h=28)
    return dict(stages={"center": (0, -0.8, 0), "left": (-1.6, -0.4, 0), "right": (1.5, -1.0, 0), "table": (1.8, 1.0, 0)},
                fg=fg, notes="Warung kopi malam pinggir jalan: terpal biru, bohlam kuning, meja kayu & kursi plastik.")


# ============================================================ 24. PASAR TRADISIONAL (ekonomi rakyat, masyarakat)
def pasar_tradisional(fmt):
    """Pasar tradisional pagi: lorong lapak beratap seng, keranjang sayur-buah, peti kayu, cahaya pagi menembus atap."""
    K.world_hdri("kloofendal_43d_clear_puresky", strength=0.7, bg_strength=0.8)
    st, fg = K.collection("PASAR"), K.collection("FG")
    K.plane("ground", (0, 8, 0), (20, 40), K.mat_pbr("pfloor", "dirty_concrete", scale=1.0, tint=(0.5, 0.47, 0.42)), coll=st,
            uv_scale=(5, 10))
    roof = K.mat_pbr("seng", "rusty_corrugated_iron", scale=1.0, tint=(0.6, 0.55, 0.5))
    wood = K.mat_pbr("pwood", "wooden_rough_planks", scale=1.0, tint=(0.55, 0.42, 0.3))
    basket = _fit("wicker_basket_01", (0, 0, -30), st, height=0.35)
    crate = _fit("wooden_crate_01", (0, 0, -40), st, height=0.45)
    produce = [K.mat_basic(f"prod{i}", c, 0.6) for i, c in enumerate(((0.6, 0.08, 0.05), (0.15, 0.45, 0.08), (0.85, 0.55, 0.05),
                                                                     (0.5, 0.2, 0.45), (0.9, 0.85, 0.2)))]
    rnd = random.Random(8)
    for s in (-1, 1):
        for k in range(6):
            y = -2 + k * 3.2
            x = s * 2.6
            K.box(f"stall{s}{k}", (x, y, 0.45), (1.8, 2.6, 0.9), wood, coll=st)
            K.box(f"roof{s}{k}", (x - s * 0.2, y, 2.6), (2.6, 3.0, 0.03), roof, rot=(0, s * math.radians(12), 0), coll=st)
            for p in (-1.1, 1.1):
                K.cylinder(f"post{s}{k}{p}", (x + s * 0.8, y + p * 1.2, 1.3), 0.05, 2.6, wood, coll=st)
            for j in range(5):    # tumpukan hasil bumi (bola-bola kecil)
                cx, cy_ = x + rnd.uniform(-0.6, 0.6), y + rnd.uniform(-1.0, 1.0)
                for q in range(6):
                    K.sphere(f"pr{s}{k}{j}{q}", (cx + rnd.uniform(-0.15, 0.15), cy_ + rnd.uniform(-0.15, 0.15), 0.98 + q * 0.03), 0.07,
                             produce[(j + k) % 5], coll=st, seg=10)
            _dup(basket, (x - s * 1.05, y - 0.5, 0), st, rot=(0, 0, rnd.uniform(0, 3)))
            _dup(crate, (x - s * 1.1, y + 0.7, 0), st, rot=(0, 0, rnd.uniform(0, 3)))
    K.light_sun((40, 0, 160), energy=4.0, color=(1.0, 0.88, 0.7), angle=1.0)
    K.fog(density=0.02, color=(1.0, 0.92, 0.8), size=(12, 40, 6), loc=(0, 8, 3), collection=st)
    _key((-2, -6, 3), (0, -1, 1.2), size=2, energy=150, color=(1.0, 0.9, 0.8), coll=st)
    _finish(fmt, (0.3, -6.5, 1.6), (0, 6, 1.4), exposure=-0.1, bloom=0.4, lens_v=22, lens_h=28)
    return dict(stages={"center": (0, -1.5, 0), "left": (-1.0, -1.0, 0), "right": (1.0, -1.0, 0)}, fg=fg,
                notes="Pasar tradisional pagi: lorong lapak beratap seng, hasil bumi warna-warni, berkas cahaya pagi.")


# ============================================================ 25. RUANG KELUARGA (keluarga, kisah nyata)
def home_living(fmt):
    """Ruang keluarga Indonesia sore: sofa, TV, meja kopi, karpet, foto keluarga, jendela bertirai, lantai teraso."""
    K.world_hdri("kloofendal_48d_partly_cloudy_puresky", strength=0.6, rot_deg=60, bg_strength=1.0)
    room, fg = K.collection("ROOM"), K.collection("FG")
    W = 6.5 if fmt == "vertical" else 10.0
    D, H, Y0 = 6.0, 3.0, -5.0
    floor = K.mat_pbr("tfloor", "terrazzo_tiles", scale=1.0, tint=(0.75, 0.72, 0.68), rough_mult=1.6)
    wall = K.mat_basic("hwall", (0.78, 0.72, 0.6), 0.85)
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("hceil", (0.85, 0.83, 0.8), 0.9))
    K.box("window", (W / 2 - 0.05, 0.5, 1.6), (0.05, 2.0, 1.4), K.mat_emit("hwin", (1.0, 0.92, 0.78), 2.5), coll=room)
    K.box("curtain_a", (W / 2 - 0.12, -0.8, 1.5), (0.06, 0.6, 2.4), K.mat_basic("hcurt", (0.55, 0.15, 0.12), 0.9), coll=room)
    K.box("curtain_b", (W / 2 - 0.12, 1.8, 1.5), (0.06, 0.6, 2.4), K.mat_basic("hcurt2", (0.55, 0.15, 0.12), 0.9), coll=room)
    _fit("sofa_03", (0, D / 2 - 0.7, 0), room, size=2.4, rot=(0, 0, math.pi))
    _fit("coffee_table_round_01", (0, 1.6, 0), room, size=1.0)
    K.plane("rug", (0, 1.4, 0.005), (3.2, 2.4), K.mat_pbr("hrug", "dirty_carpet", scale=1.0, tint=(0.5, 0.2, 0.12)), coll=room)
    _fit("Television_01", (-W / 2 + 0.5, 1.0, 0.6), room, size=1.1, rot=(0, 0, -math.pi / 2))
    K.box("tvstand", (-W / 2 + 0.4, 1.0, 0.3), (0.5, 1.6, 0.6), K.mat_pbr("hwood", "dark_wood", scale=1.0), coll=room)
    for i, (x, z) in enumerate(((-1.0, 1.9), (0.0, 2.1), (1.0, 1.9))):    # bingkai foto keluarga
        K.box(f"frame{i}", (x, D / 2 - 0.03, z), (0.6, 0.03, 0.45), K.mat_gold(f"hf{i}", 0.4), coll=room)
        K.box(f"photo{i}", (x, D / 2 - 0.05, z), (0.5, 0.02, 0.36), K.mat_basic(f"hp{i}", (0.3, 0.25, 0.2), 0.6), coll=room)
    _fit("wall_clock", (-1.8, D / 2 - 0.05, 2.4), room, size=0.4, rot=(math.pi / 2, 0, 0))
    _fit("potted_plant_01", (W / 2 - 0.6, D / 2 - 0.6, 0), room, height=1.2)
    K.light_sun((70, 0, 260), energy=3.0, color=(1.0, 0.78, 0.5), angle=1.0)
    K.light_area("hwin_l", (W / 2 - 0.3, 0.5, 1.6), 1.8, 250, (1.0, 0.85, 0.65), rot=(0, math.radians(-90), 0), coll=room)
    K.light_point("lamp", (-1.5, D / 2 - 1.0, 2.6), 150, (1.0, 0.75, 0.45), radius=0.2, coll=room)
    K.fog(density=0.006, color=(1.0, 0.88, 0.7), size=(W - 0.2, D - Y0 - 0.2, H - 0.1), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.3, -4.5, 1.5), (0, 1.5, 1.2), exposure=0.0, bloom=0.4)
    return dict(stages={"center": (0, -0.6, 0), "left": (-1.4, -0.9, 0), "right": (1.4, -0.9, 0), "sofa": (0, D / 2 - 1.1, 0)},
                fg=fg, notes="Ruang keluarga sore: sofa, TV, karpet, foto keluarga, cahaya jendela hangat.")


# ============================================================ 26. CANDI NUSANTARA (sejarah Nusantara)
def candi_nusantara(fmt):
    """Kompleks candi batu andesit saat fajar berkabut: teras bertingkat, stupa berlubang, gunung api di belakang.
    Bentuk generik (terinspirasi arsitektur candi Jawa), bukan replika bangunan tertentu."""
    K.world_sky(sun_elev=9.0, sun_rot=0.9, strength=0.7, dust=1.5, air=1.2)
    land, fg = K.collection("CANDI"), K.collection("FG")
    stone = K.mat_pbr("andesit", "stone_block_wall", scale=1.0, tint=(0.42, 0.42, 0.4))
    grass = K.mat_pbr("cgrass", "grass_path_2", scale=1.0, tint=(0.5, 0.6, 0.4))
    K.terrain("field", size=500, res=180, height=1.5, noise_scale=1.0, mat=grass, coll=land, seed=3, flatten_center=1.0,
              flat_radius=60)
    # candi utama: teras bertingkat + stupa
    cy = 26
    for i in range(5):
        w = 22 - i * 3.6
        K.box(f"terrace{i}", (0, cy, 0.9 + i * 1.8), (w, w, 1.8), stone, bevel=0.05, coll=land)
        K.box(f"rim{i}", (0, cy, 1.85 + i * 1.8), (w + 0.3, w + 0.3, 0.12), stone, coll=land)
    K.box("stairs", (0, cy - 11, 4.5), (2.4, 6, 0.3), stone, rot=(math.radians(-38), 0, 0), coll=land)
    for ring, (r, n, z) in enumerate(((6.0, 16, 9.4), (4.2, 12, 10.6))):
        for k in range(n):
            a = 2 * math.pi * k / n
            x, y = r * math.cos(a), cy + r * math.sin(a)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.75, location=(x, y, z + 0.6))
            b = bpy.context.object
            b.scale = (1, 1, 1.15)
            b.data.materials.append(stone)
            K._to(b, land)
            K.cylinder(f"spire{ring}{k}", (x, y, z + 1.6), 0.12, 0.7, stone, verts=8, coll=land)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=2.6, location=(0, cy, 12.6))
    big = bpy.context.object
    big.scale = (1, 1, 1.1)
    big.data.materials.append(stone)
    K._to(big, land)
    K.cylinder("main_spire", (0, cy, 16.2), 0.35, 2.6, stone, verts=12, coll=land)
    # gunung api & pepohonan tropis
    K.ridge("volcano", 900, x_span=(-1800, 1800), base_z=-20, height=520, seed=2, peaks=2,
            mat=K.mat_basic("vol", (0.12, 0.14, 0.16), 0.9, emission=(0.3, 0.35, 0.42), estr=0.25), coll=land)
    palm = _fit("island_tree_02", (-14, 10, 0), land, height=10)
    for (x, y) in ((16, 12), (-22, 30), (24, 34), (-30, 50), (30, 55)):
        _dup(palm, (x, y, 0), land, rot=(0, 0, x))
    K.light_sun((72, 0, 215), energy=3.5, color=(1.0, 0.76, 0.5), angle=2)
    K.fog(density=0.0012, color=(1.0, 0.85, 0.75), size=(1200, 1200, 120), loc=(0, 500, 40), collection=land)
    K.plane("path", (0, 2, 0.02), (3.0, 22), K.mat_pbr("cpath", "stone_tiles", scale=1.0, tint=(0.5, 0.48, 0.45)), coll=land,
            uv_scale=(1.5, 11))
    _fit("rock_moss_set_01", (-3.4, -5.5, -0.2), fg, size=2.0)
    _finish(fmt, (0.4, -7.0, 1.6), (0, 12, 5.0), exposure=-0.1, bloom=0.5, lens_v=24, lens_h=30)
    return dict(stages={"center": (0, -1.5, 0), "left": (-1.8, -1.0, 0), "right": (1.8, -1.0, 0)}, fg=fg,
                notes="Candi batu andesit bertingkat dengan stupa saat fajar berkabut, gunung api di kejauhan.")


# ============================================================ 27. PENDOPO JAWA (kerajaan Nusantara, budaya)
def pendopo_jawa(fmt):
    """Pendopo joglo: tiang soko guru kayu berukir, atap tumpang, lantai tegel, lampu gantung kuningan, gamelan."""
    K.world_hdri("kloofendal_misty_morning_puresky", strength=0.5, bg_strength=0.7)
    st, fg = K.collection("PENDOPO"), K.collection("FG")
    K.plane("yard", (0, 10, -0.6), (80, 80), K.mat_pbr("yard", "grass_path_2", scale=1.0, tint=(0.45, 0.5, 0.35)), coll=st,
            uv_scale=(20, 20))
    floor = K.mat_pbr("tegel", "terracotta_floor_tiles", scale=1.0, tint=(0.6, 0.45, 0.35), rough_mult=0.7)
    K.box("platform", (0, 2.5, -0.3), (16, 14, 0.6), floor, coll=st)
    teak = K.mat_pbr("teak", "dark_wood", scale=1.0, tint=(0.55, 0.36, 0.22), rough_mult=0.8)
    gold = K.mat_gold("pgold", 0.35)
    for x in (-1.8, 1.8):          # soko guru
        for y in (0.6, 4.2):
            K.box(f"soko{x}{y}", (x, y, 2.6), (0.32, 0.32, 5.2), teak, coll=st)
            K.box(f"umpak{x}{y}", (x, y, 0.15), (0.6, 0.6, 0.3), K.mat_basic("umpak", (0.2, 0.2, 0.2), 0.6), coll=st)
            K.box(f"ring{x}{y}", (x, y, 1.0), (0.36, 0.36, 0.06), gold, coll=st)
    for x in (-5.5, 5.5):          # tiang emper
        for y in (-3.0, 2.4, 7.8):
            K.box(f"tiang{x}{y}", (x, y, 1.6), (0.22, 0.22, 3.2), teak, coll=st)
    K.box("tumpangsari", (0, 2.4, 5.3), (4.4, 4.4, 0.25), teak, coll=st)
    K.box("tumpangsari2", (0, 2.4, 5.55), (3.6, 3.6, 0.25), teak, coll=st)
    roof = K.mat_pbr("genteng", "clay_roof_tiles", scale=1.0, tint=(0.5, 0.3, 0.22))
    r1 = _pyramid("roof_low", (0, 2.4, 3.2), 17, 1.4, roof, st)
    r1.scale = (1.0, 1.0, 1.0)
    r2 = _pyramid("roof_mid", (0, 2.4, 4.6), 9.5, 1.6, roof, st)
    r3 = _pyramid("roof_top", (0, 2.4, 6.0), 5.2, 3.2, roof, st)
    # gamelan (deret bilah perunggu) & lampu gantung
    bronze = K.mat_basic("bronze", (0.7, 0.45, 0.2), 0.3, metal=1.0)
    for row in range(2):
        K.box(f"rancak{row}", (3.0, 5.8 + row * 0.8, 0.25), (2.4, 0.5, 0.5), teak, coll=st)
        for k in range(7):
            K.box(f"bilah{row}{k}", (2.0 + k * 0.32, 5.8 + row * 0.8, 0.52), (0.22, 0.42, 0.04), bronze, coll=st)
    for k in range(4):
        K.sphere(f"bonang{k}", (-3.2 + k * 0.45, 6.2, 0.55), 0.18, bronze, coll=st, seg=16)
    _fit("lantern_chandelier_01", (0, 2.4, 4.0), st, height=1.0)
    K.light_point("lampu", (0, 2.4, 3.6), 400, (1.0, 0.72, 0.4), radius=0.3, coll=st)
    K.light_sun((55, 0, 140), energy=2.5, color=(1.0, 0.88, 0.7), angle=1.5)
    _key((-3, -6, 3), (0, -0.5, 1.2), size=2.5, energy=250, coll=st)
    K.fog(density=0.006, color=(0.95, 0.92, 0.85), size=(100, 100, 30), loc=(0, 20, 10), collection=st)
    _fit("potted_plant_02", (-3.4, -9.8, 0), fg, height=1.6)
    for i in range(4):         # jalan setapak batu menuju pendopo
        K.box(f"stepstone{i}", (0, -9.5 + i * 0.9, -0.55), (2.0, 0.7, 0.1), K.mat_basic("sst", (0.3, 0.3, 0.29), 0.8), coll=st)
    _finish(fmt, (0.3, -12.5, 1.7), (0, 2.4, 3.4), exposure=0.0, bloom=0.5, lens_v=22, lens_h=28)
    return dict(stages={"center": (0, -6.5, -0.6), "left": (-1.8, -6.9, -0.6), "right": (1.8, -6.9, -0.6),
                        "inside": (0, 0.2, 0)},
                fg=fg, notes="Pendopo joglo: soko guru kayu jati, atap tumpang genteng, gamelan perunggu, lampu kuningan.")


# ============================================================ 28. KOLOSEUM (Romawi, gladiator, kekuasaan)
def colosseum(fmt):
    """Arena amfiteater Romawi saat senja: dinding melengkung bertingkat lengkung, pasir arena, debu keemasan.
    Kamera berdiri di dalam arena menghadap tribun seberang."""
    K.world_sky(sun_elev=10.0, sun_rot=1.2, strength=0.6, dust=3.0)
    land, fg = K.collection("ARENA"), K.collection("FG")
    sand = K.mat_pbr("asand", "sand_01", scale=1.0, tint=(0.85, 0.7, 0.5))
    K.terrain("arena", size=120, res=120, height=0.12, noise_scale=3, mat=sand, coll=land, seed=4)
    stone = K.mat_pbr("traver", "sandstone_blocks_04", scale=1.0, tint=(0.85, 0.72, 0.55))
    CY, R = 30.0, 34.0

    def ring(name, radius, depth, z, mat):     # dinding silinder TANPA tutup
        bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=radius, depth=depth, location=(0, CY, z),
                                            end_fill_type="NOTHING")
        o = bpy.context.object
        o.name = name
        o.data.materials.append(mat)
        return K._to(o, land)

    ring("podium_wall", R - 6.0, 3.0, 1.5, stone)                  # tembok arena
    n = 44
    for lvl in range(3):
        z0 = 3.0 + lvl * 6.0
        rr = R + lvl * 2.5
        for k in range(n):
            a = 2 * math.pi * k / n
            x, y = rr * math.cos(a), CY + rr * math.sin(a)
            if y < CY - rr * 0.55:        # bagian di belakang kamera tidak perlu
                continue
            K.box(f"pier{lvl}{k}", (x, y, z0 + 2.2), (1.2, 2.0, 4.4), stone, rot=(0, 0, a), coll=land)
            arch = _arch_curve(f"arc{lvl}{k}", 0, 0, 3.4, 1.4, 0, 0.32, stone, land, pointed=False)
            arch.location = (rr * math.cos(a + math.pi / n), CY + rr * math.sin(a + math.pi / n), z0 + 4.3)
            arch.rotation_euler = (0, 0, a + math.pi / n + math.pi / 2)
        ring(f"band{lvl}", rr + 0.6, 1.0, z0 + 5.6, stone)
        ring(f"seats{lvl}", rr - 2.5, 1.0, z0 - 0.4, stone)
    ring("outer", R + 8.5, 22.0, 11.0, stone)
    K.light_sun((70, 0, 235), energy=4.5, color=(1.0, 0.74, 0.48), angle=1.0)
    K.fog(density=0.0015, color=(1.0, 0.82, 0.62), size=(200, 200, 60), loc=(0, CY, 25), collection=land)
    _fit("sand_rocks_small_01", (-2.8, 7.0, 0), fg, size=1.6)
    _finish(fmt, (0.4, 10.0, 1.6), (0, 40, 6.0), exposure=-0.2, bloom=0.4, lens_v=22, lens_h=28)
    return dict(stages={"center": (0, 17.0, 0), "left": (-2.0, 17.5, 0), "right": (2.0, 17.5, 0)}, fg=fg,
                notes="Arena amfiteater Romawi senja: tribun lengkung bertingkat, pasir, debu keemasan.")


# ============================================================ 29. AULA SINGGASANA (kerajaan, kekuasaan, fantasi)
def throne_hall(fmt):
    """Aula singgasana kastil: pilar batu, karpet merah panjang, singgasana emas di undakan, panji, cahaya jendela tinggi."""
    K.world_color((0.008, 0.007, 0.006))
    room, fg = K.collection("HALL"), K.collection("FG")
    W = 12.0 if fmt == "vertical" else 18.0
    D, H, Y0 = 22.0, 11.0, -9.0
    floor = K.mat_pbr("hfloor", "stone_tiles", scale=1.0, tint=(0.45, 0.42, 0.38), rough_mult=0.7)
    wall = K.mat_pbr("hwall", "castle_brick_07", scale=1.0, tint=(0.5, 0.46, 0.4))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("hceil", (0.08, 0.07, 0.06), 0.8))
    K.plane("carpet", (0, 1.0, 0.006), (2.4, D), K.mat_pbr("hcarpet", "dirty_carpet", scale=1.0, tint=(0.45, 0.04, 0.04)),
            coll=room, uv_scale=(1, 8))
    K.plane("carpet_trim", (0, 1.0, 0.004), (2.6, D), K.mat_gold("ctrim", 0.4), coll=room)
    pillar = K.mat_pbr("hpillar", "marble_01", scale=1.0, tint=(0.6, 0.56, 0.5))
    for s in (-1, 1):
        for i in range(6):
            column(room, s * 3.6, -5 + i * 3.6, H - 1.0, 0.45, pillar)
            K.box(f"banner{s}{i}", (s * (W / 2 - 0.05), -5 + i * 3.6, 6.0), (0.04, 1.2, 4.0), K.mat_basic("banner", (0.4, 0.03, 0.04), 0.8),
                  coll=room)
            K.box(f"bannerc{s}{i}", (s * (W / 2 - 0.08), -5 + i * 3.6, 6.8), (0.02, 0.6, 0.6), K.mat_gold("bc", 0.3), coll=room)
            K.plane(f"hwin{s}{i}", (s * (W / 2 - 0.02), -3.2 + i * 3.6, 7.5), (1.0, 3.0), K.mat_emit("hwin", (0.75, 0.85, 1.0), 2.0),
                    rot=(math.pi / 2, 0, -s * math.pi / 2), coll=room)
    gold = K.mat_gold("throne", 0.25)
    for k in range(3):
        K.box(f"step{k}", (0, D / 2 - 3 + k * 0.6, 0.15 + k * 0.3), (6 - k, 3.4 - k * 0.8, 0.3), floor, coll=room)
    K.box("throne_seat", (0, D / 2 - 1.6, 1.3), (1.4, 1.0, 0.5), gold, bevel=0.05, coll=room)
    K.box("throne_back", (0, D / 2 - 1.1, 2.6), (1.4, 0.2, 2.6), gold, bevel=0.05, coll=room)
    K.box("throne_cush", (0, D / 2 - 1.6, 1.6), (1.1, 0.8, 0.12), K.mat_basic("cush", (0.45, 0.04, 0.05), 0.8), coll=room)
    K.cylinder("crown_disc", (0, D / 2 - 0.05, 6.0), 1.6, 0.1, gold, rot=(math.pi / 2, 0, 0), verts=64, coll=room)
    for s in (-1, 1):
        K.cylinder(f"brazier{s}", (s * 2.4, D / 2 - 3.6, 0.8), 0.35, 1.6, K.mat_basic("iron", (0.1, 0.1, 0.1), 0.5, metal=1), coll=room)
        K.sphere(f"fire{s}", (s * 2.4, D / 2 - 3.6, 1.75), 0.3, K.mat_emit(f"bfire{s}", (1.0, 0.5, 0.15), 20), coll=room, seg=16)
        K.light_point(f"bfl{s}", (s * 2.4, D / 2 - 3.6, 2.0), 900, (1.0, 0.55, 0.2), radius=0.3, coll=room)
    K.light_spot("throne_spot", (0, 2, H - 0.5), (0, D / 2 - 1.6, 1.6), 2000, (1.0, 0.85, 0.6), angle=25, coll=room)
    _key((-3, -8, 4), (0, -2.0, 1.4), size=3, energy=500, coll=room)
    K.fog(density=0.012, color=(0.85, 0.9, 1.0), size=(W - 0.3, D - Y0 - 0.3, H - 0.2), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.2, -8.2, 1.7), (0, 6.0, 2.4), exposure=0.3, bloom=0.7)
    return dict(stages={"center": (0, -2.5, 0), "left": (-1.6, -3.0, 0), "right": (1.6, -3.0, 0), "throne": (0, D / 2 - 1.8, 1.0)},
                fg=fg, notes="Aula singgasana: pilar marmer, karpet merah, singgasana emas, panji, berkas cahaya jendela.")


# ============================================================ 30. PELABUHAN KUNO (penjelajahan samudra, kolonial, maritim)
def harbour_old(fmt):
    """Pelabuhan kayu abad 17 saat senja: dermaga papan, kapal layar besar, tong & peti, laut memantul."""
    K.world_hdri("kiara_8_sunset", strength=0.7, rot_deg=180, bg_strength=0.9)
    st, fg = K.collection("HARBOUR"), K.collection("FG")
    sea = water_mat("sea", (0.02, 0.05, 0.07), scale=3.0, strength=0.12)
    K.plane("sea", (0, 200, -0.8), (1200, 900), sea, coll=st)
    plank = K.mat_pbr("plank", "wood_planks_grey", scale=1.0, tint=(0.55, 0.48, 0.4))
    K.box("pier", (0, 6, -0.15), (7, 26, 0.3), plank, coll=st)
    for y in range(-6, 20, 3):
        for x in (-3.3, 3.3):
            K.cylinder(f"pile{x}{y}", (x, y, -0.8), 0.18, 1.6, K.mat_basic("pile", (0.15, 0.11, 0.08), 0.9), coll=st)
    ship = _fit("dutch_ship_large_01", (12, 22, -0.9), st, size=40, rot=(0, 0, math.radians(100)))
    _fit("dutch_ship_medium", (-30, 70, -0.9), st, size=26, rot=(0, 0, math.radians(60)))
    barrels = _fit("wooden_barrels_01", (-2.2, 3.0, 0), st, size=1.6)
    crate = _fit("wooden_crate_02", (2.3, 5.5, 0), st, size=0.8)
    _dup(crate, (2.0, 6.4, 0), st, rot=(0, 0, 0.5))
    _fit("lifebuoy", (3.3, 1.0, 0.5), st, size=0.7, rot=(math.pi / 2, 0, math.pi / 2))
    _fit("Lantern_01", (-3.0, 0.0, 1.3), st, height=0.4)
    K.light_point("lantern_l", (-3.0, 0.0, 1.45), 60, (1.0, 0.65, 0.3), radius=0.05, coll=st)
    K.light_sun((84, 0, 180), energy=3.5, color=(1.0, 0.62, 0.35), angle=1.5)
    K.fog(density=0.002, color=(1.0, 0.8, 0.65), size=(1200, 1200, 100), loc=(0, 400, 40), collection=st)
    _key((-2.5, -6, 3), (0, -1, 1.2), size=2, energy=150, color=(1.0, 0.75, 0.55), coll=st)
    _finish(fmt, (0.4, -7.5, 1.6), (0, 10, 3.0), exposure=-0.2, bloom=0.5, lens_v=22, lens_h=28)
    return dict(stages={"center": (0, -1.0, 0), "left": (-1.8, -0.6, 0), "right": (1.8, -0.6, 0)}, fg=fg,
                notes="Pelabuhan kayu senja: dermaga papan, kapal layar besar, tong & peti, laut memantul.")


# ============================================================ 31. RUANG SERVER / MARKAS PERETAS (teknologi, kejahatan siber)
def server_room(fmt):
    """Ruang server gelap: deret rak dengan LED berkedip, lantai panel, kabel, layar kode hijau, kabut dingin."""
    K.world_color((0.0, 0.0, 0.0))
    room, fg = K.collection("SERVER"), K.collection("FG")
    W = 9.0 if fmt == "vertical" else 14.0
    D, H, Y0 = 16.0, 3.4, -7.0
    floor = K.mat_pbr("sfloor", "metal_plate", scale=1.0, tint=(0.25, 0.27, 0.3), rough_mult=0.6)
    _room(room, W, D, H, Y0, floor, K.mat_basic("swall", (0.02, 0.02, 0.025), 0.6), K.mat_basic("sceil", (0.02, 0.02, 0.02), 0.7))
    rack = K.mat_basic("rack", (0.03, 0.03, 0.035), 0.35, metal=0.6)
    leds = [K.mat_emit(f"led{i}", c, 8) for i, c in enumerate(((0.2, 1.0, 0.4), (0.3, 0.6, 1.0), (1.0, 0.6, 0.1)))]
    rnd = random.Random(6)
    items = []
    for s in (-1, 1):
        for k in range(8):
            y = -3 + k * 1.3
            x = s * 2.0
            K.box(f"rack{s}{k}", (x, y, 1.1), (1.0, 1.2, 2.2), rack, coll=room)
            for j in range(18):
                if rnd.random() < 0.55:
                    items.append((x - s * 0.51, y + rnd.uniform(-0.5, 0.5), 0.2 + j * 0.11, 0.01, 0.06, 0.02, rnd.randrange(3)))
    K.boxes_mesh("leds", items, leds, room)
    img = _tex("code", screens.chart, up=True, seed=99, title="ACCESS", accent=(40, 255, 90), candles=False)
    K.box("desk", (0, D / 2 - 1.5, 0.74), (2.4, 0.9, 0.05), rack, coll=room)
    for i, dx in enumerate((-0.75, 0, 0.75)):
        K.plane(f"scr{i}", (dx, D / 2 - 1.2, 1.15), (0.7, 0.45), K.mat_image_emit(f"scr{i}", img, 1.6),
                rot=(math.radians(80), 0, -dx * 0.3), coll=room)
    for s in (-1, 1):
        K.box(f"cool{s}", (s * 2.0, 2.0, H - 0.05), (0.2, 12, 0.04), K.mat_emit(f"cool{s}", (0.3, 0.6, 1.0), 3), coll=room)
    K.light_area("aisle", (0, 2, H - 0.1), 1.2, 300, (0.4, 0.65, 1.0), size_y=12, coll=room)
    K.light_point("scrglow", (0, D / 2 - 1.8, 1.3), 80, (0.3, 1.0, 0.5), radius=0.5, coll=room)
    _key((-2, -6, 2.5), (0, -1, 1.2), size=1.5, energy=80, color=(0.6, 0.75, 1.0), coll=room)
    K.fog(density=0.03, color=(0.6, 0.75, 1.0), size=(W - 0.3, D - Y0 - 0.3, H - 0.2), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.2, -6.3, 1.5), (0, 5.0, 1.3), exposure=0.6, bloom=0.9)
    return dict(stages={"center": (0, -1.0, 0), "left": (-0.8, -0.6, 0), "right": (0.8, -0.6, 0)}, fg=fg,
                notes="Ruang server gelap: lorong rak dengan LED berkedip, layar kode hijau, kabut dingin.")


# ============================================================ 32. SEL PENJARA (kriminal, konsekuensi)
def prison_cell(fmt):
    """Sel penjara: jeruji besi di depan kamera (lapisan depan parallax), dinding beton kusam, ranjang besi, jendela kecil bercahaya."""
    K.world_color((0.01, 0.01, 0.012))
    room, fg = K.collection("CELL"), K.collection("FG")
    W, D, H, Y0 = 4.2, 5.0, 3.0, -1.6
    conc = K.mat_pbr("pconc", "concrete_wall_008", scale=1.0, tint=(0.45, 0.45, 0.42))
    _room(room, W, D, H, Y0, K.mat_pbr("pfl", "concrete_floor_worn_001", scale=1.0, tint=(0.4, 0.4, 0.38)), conc, conc, front=False)
    iron = K.mat_pbr("iron", "rusty_metal_02", scale=1.0, tint=(0.35, 0.33, 0.3), rough_mult=0.8)
    for i in range(12):        # jeruji = lapisan depan (FG)
        x = -W / 2 + 0.2 + i * (W - 0.4) / 11
        K.cylinder(f"bar{i}", (x, Y0, H / 2), 0.035, H, iron, verts=12, coll=fg)
    for z in (0.15, 1.1, H - 0.15):
        K.box(f"crossbar{z}", (0, Y0, z), (W, 0.06, 0.06), iron, coll=fg)
    K.box("bed", (-1.3, 1.0, 0.45), (0.9, 2.0, 0.08), iron, coll=room)
    K.box("mattress", (-1.3, 1.0, 0.53), (0.85, 1.9, 0.1), K.mat_basic("mat", (0.35, 0.33, 0.28), 0.9), coll=room)
    K.box("window", (0.6, D / 2 - 0.02, 2.3), (0.6, 0.05, 0.4), K.mat_emit("pwin", (0.85, 0.9, 1.0), 6), coll=room)
    for k in range(4):
        K.box(f"wbar{k}", (0.35 + k * 0.17, D / 2 - 0.06, 2.3), (0.025, 0.03, 0.42), iron, coll=room)
    K.light_spot("winbeam", (0.6, D / 2 + 0.5, 2.6), (0.0, -0.2, 0), 500, (0.85, 0.9, 1.0), angle=18, coll=room)
    K.light_point("bulb", (0.8, 0.5, H - 0.2), 40, (1.0, 0.8, 0.5), radius=0.05, coll=room)
    K.fog(density=0.05, color=(0.8, 0.85, 0.95), size=(W - 0.1, D - Y0 - 0.1, H - 0.05), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.1, -3.4, 1.5), (0, 1.5, 1.2), exposure=0.5, bloom=0.6, lens_v=22, lens_h=26)
    return dict(stages={"center": (0.3, 0.6, 0), "left": (-0.8, 0.8, 0), "right": (1.1, 0.8, 0), "bed": (-1.3, 1.0, 0.5)},
                fg=fg, notes="Sel penjara: jeruji besi sebagai lapisan depan, dinding beton, berkas cahaya jendela kecil.")


# ============================================================ 33. STUDIO PODCAST (konten kreator, wawancara)
def podcast_studio(fmt):
    """Studio podcast: dinding panel akustik, dua kursi berhadapan, mikrofon lengan, lampu neon tulisan, rak buku."""
    K.world_color((0.005, 0.005, 0.006))
    room, fg = K.collection("STUDIO"), K.collection("FG")
    W = 8.0 if fmt == "vertical" else 12.0
    D, H, Y0 = 8.0, 3.2, -6.0
    _room(room, W, D, H, Y0, K.mat_pbr("pdfloor", "oak_wood_planks", scale=1.0, tint=(0.4, 0.3, 0.22)),
          K.mat_basic("pdwall", (0.05, 0.05, 0.055), 0.8), K.mat_basic("pdceil", (0.03, 0.03, 0.035), 0.8))
    foam = K.mat_basic("foam", (0.08, 0.08, 0.09), 0.95)
    items = []
    for i in range(int(W / 0.5)):
        for j in range(5):
            items.append((-W / 2 + 0.25 + i * 0.5, D / 2 - 0.05, 0.5 + j * 0.5, 0.46, 0.06 + 0.04 * ((i + j) % 2), 0.46, 0))
    K.boxes_mesh("acoustic", items, [foam], room)
    _sign("neon", "RUANG GENESIS", (0, D / 2 - 0.12, 2.75), (3.4, 0.6), (math.pi / 2, 0, 0), room, 3.0)
    K.plane("rug", (0, 1.0, 0.005), (3.6, 2.6), K.mat_pbr("pdrug", "dirty_carpet", scale=1.0, tint=(0.25, 0.2, 0.18)), coll=room)
    K.box("table", (0, 1.4, 0.72), (1.6, 0.8, 0.05), K.mat_pbr("pdtab", "dark_wood", scale=1.0), coll=room)
    K.cylinder("tleg", (0, 1.4, 0.36), 0.06, 0.72, K.mat_basic("tl", (0.05, 0.05, 0.05), 0.4, metal=1), coll=room)
    ch = _fit("mid_century_lounge_chair", (-1.3, 1.4, 0), room, height=0.9, rot=(0, 0, -math.pi / 2))
    _dup(ch, (1.3, 1.4, 0), room, rot=(0, 0, math.pi / 2))
    mic = K.mat_basic("mic", (0.08, 0.08, 0.09), 0.3, metal=0.8)
    for s in (-1, 1):
        K.cylinder(f"micarm{s}", (s * 0.55, 1.4, 1.0), 0.012, 0.6, mic, rot=(0, s * 0.6, 0), coll=room)
        K.cylinder(f"mich{s}", (s * 0.4, 1.4, 1.25), 0.045, 0.16, mic, rot=(0, s * 1.2, 0), coll=room)
    bookshelf(room, W / 2 - 0.25, 0.5, 2.0, 2.4, seed=41, rot_z=math.pi / 2)
    for s in (-1, 1):
        K.box(f"strip{s}", (s * (W / 2 - 0.06), 0, 0.1), (0.02, D * 1.5, 0.02), K.mat_emit(f"stp{s}", (1.0, 0.6, 0.25), 6), coll=room)
    K.light_spot("pd_key", (-2.0, -3.0, 2.8), (0, 1.0, 1.0), 400, (1.0, 0.85, 0.7), angle=50, coll=room)
    K.light_area("pd_rim", (1.5, 3.5, 2.6), 1.5, 200, (0.6, 0.7, 1.0), coll=room)
    K.look_at(bpy.data.objects["pd_rim"], (0, 1.2, 1.0))
    K.fog(density=0.01, color=(1.0, 0.85, 0.7), size=(W - 0.2, D - Y0 - 0.2, H - 0.1), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.2, -5.0, 1.45), (0, 1.8, 1.25), exposure=0.5, bloom=0.7)
    return dict(stages={"center": (0, -0.6, 0), "left": (-1.3, 0.9, 0), "right": (1.3, 0.9, 0)}, fg=fg,
                notes="Studio podcast: panel akustik, dua kursi berhadapan, mikrofon lengan, neon RUANG GENESIS.")


# ============================================================ 34. PABRIK (industri, buruh, ekonomi)
def factory_floor(fmt):
    """Lantai pabrik: rangka baja tinggi, crane gantung, mesin, pipa, berkas cahaya debu dari atap, lampu industri."""
    K.world_hdri("industrial_sunset_02_puresky", strength=0.5, bg_strength=0.6)
    room, fg = K.collection("FACTORY"), K.collection("FG")
    W = 16.0 if fmt == "vertical" else 24.0
    D, H, Y0 = 30.0, 12.0, -9.0
    floor = K.mat_pbr("ffloor", "hangar_concrete_floor", scale=1.0, tint=(0.45, 0.43, 0.4))
    wall = K.mat_pbr("fwall", "rusty_corrugated_iron", scale=1.0, tint=(0.45, 0.42, 0.38))
    _room(room, W, D, H, Y0, floor, wall, K.mat_basic("fceil", (0.08, 0.08, 0.08), 0.8))
    steel = K.mat_basic("beam", (0.12, 0.13, 0.15), 0.45, metal=0.9)
    yellow = K.mat_basic("yellow", (0.85, 0.65, 0.05), 0.5)
    for i in range(7):
        y = -6 + i * 5
        for s in (-1, 1):
            K.box(f"col{s}{i}", (s * (W / 2 - 1.0), y, H / 2), (0.5, 0.5, H), steel, coll=room)
        K.box(f"truss{i}", (0, y, H - 1.2), (W - 1.5, 0.35, 0.6), steel, coll=room)
        K.box(f"skylight{i}", (0, y + 2.5, H - 0.01), (W * 0.5, 1.2, 0.02), K.mat_emit(f"sky{i}", (1.0, 0.9, 0.75), 3), coll=room)
    K.box("crane_rail", (0, 6, H - 2.2), (W - 2, 0.5, 0.5), yellow, coll=room)
    _fit("overhead_crane", (0, 10, H - 2.5), room, size=W - 3)
    _fit("drill_press_01", (-4.5, 4.0, 0), room, height=1.9)
    _fit("industrial_storage_cart", (4.0, 2.0, 0), room, height=1.0)
    _fit("metal_tool_chest", (5.2, 6.5, 0), room, height=1.1)
    _fit("modular_industrial_pipes_01", (-W / 2 + 1.5, 10, 0), room, height=5)
    for k in range(3):        # mesin besar (kotak + roda gigi silinder)
        K.box(f"machine{k}", (-3 + k * 3.2, 14, 1.4), (2.4, 3.0, 2.8), K.mat_basic(f"mach{k}", (0.15, 0.25, 0.3), 0.5, metal=0.6),
              bevel=0.05, coll=room)
        K.cylinder(f"gear{k}", (-3 + k * 3.2 + 1.25, 14, 1.8), 0.9, 0.2, steel, rot=(0, math.pi / 2, 0), verts=24, coll=room)
    K.plane("safety_l", (-1.4, 2, 0.004), (0.12, 20), yellow, coll=room)
    K.plane("safety_r", (1.4, 2, 0.004), (0.12, 20), yellow, coll=room)
    K.light_sun((60, 0, 160), energy=4.0, color=(1.0, 0.82, 0.6), angle=0.5)
    for i in range(4):
        K.light_spot(f"hl{i}", (0, -4 + i * 6, H - 1.5), (0, -4 + i * 6, 0), 1200, (1.0, 0.85, 0.65), angle=60, coll=room)
    K.fog(density=0.015, color=(1.0, 0.9, 0.78), size=(W - 0.3, D - Y0 - 0.3, H - 0.2), loc=(0, (D / 2 + Y0) / 2, H / 2),
          collection=room)
    _finish(fmt, (0.3, -8.0, 1.6), (0, 8.0, 3.0), exposure=0.5, bloom=0.5)
    return dict(stages={"center": (0, -2.0, 0), "left": (-1.0, -1.6, 0), "right": (1.0, -1.6, 0)}, fg=fg,
                notes="Lantai pabrik: rangka baja, crane gantung, mesin, berkas cahaya debu dari skylight.")


# ============================================================ 35. PANTAI SENJA (motivasi, refleksi, alam)
def beach_sunset(fmt):
    """Pantai tropis senja: pasir basah memantul langit, ombak, batu karang, pohon kelapa, matahari di cakrawala."""
    K.world_sky(sun_elev=3.0, sun_rot=0.0, strength=0.55, dust=2.5, air=1.3)
    land, fg = K.collection("BEACH"), K.collection("FG")
    sand = K.mat_pbr("bsand", "coast_sand_01", scale=1.0, tint=(0.85, 0.72, 0.58))
    K.terrain("beach", size=200, res=160, height=0.08, noise_scale=0.6, mat=sand, coll=land, seed=12, flatten_center=1.0,
              flat_radius=14)
    wet = K.mat_basic("wetsand", (0.2, 0.16, 0.12), 0.06)
    K.plane("wet", (0, 9, 0.03), (300, 8), wet, coll=land)
    sea = water_mat("bsea", (0.02, 0.05, 0.07), scale=2.0, strength=0.15)
    K.plane("sea", (0, 400, 0.0), (6000, 780), sea, coll=land)
    K.plane("sea_far", (0, 3000, 0.0), (12000, 4500), sea, coll=land)
    foam = K.mat_basic("foam", (0.9, 0.9, 0.92), 0.8)
    for i, y in enumerate((13.2, 16.5, 21.0)):
        K.box(f"wave{i}", (0, y, 0.05), (300, 0.25 + i * 0.1, 0.04), foam, coll=land)
    palm = _fit("island_tree_03", (-6.5, 2.0, 0), land, height=9)
    _dup(palm, (8.0, 6.0, 0), land, rot=(0, 0, 2.0))
    _fit("coast_rocks_01", (7.0, 14, 0), land, size=6)
    _fit("coast_rocks_02", (-12, 22, 0), land, size=8)
    K.light_sun((86, 0, 180), energy=3.5, color=(1.0, 0.6, 0.32), angle=1.0)
    _key((-2.5, -6, 3), (0, -1, 1.2), size=2.5, energy=150, color=(1.0, 0.7, 0.5), coll=land)
    _fit("sand_rocks_small_01", (2.8, -4.4, 0), fg, size=1.4)
    K.fog(density=0.0004, color=(1.0, 0.75, 0.55), size=(6000, 6000, 200), loc=(0, 2000, 80), collection=land)
    _finish(fmt, (0.4, -7.5, 1.6), (0, 10, 2.2), exposure=-0.2, bloom=0.7, lens_v=24, lens_h=30)
    return dict(stages={"center": (0, -1.0, 0), "left": (-1.8, -0.6, 0), "right": (1.8, -0.6, 0)}, fg=fg,
                notes="Pantai tropis senja: pasir basah memantul langit, ombak, karang, pohon kelapa.")


def courtroom(fmt):
    """Ruang sidang Indonesia: meja hakim tinggi berpanel kayu, papan KEADILAN, lambang timbangan generik."""
    return _courtroom(fmt, "KEADILAN", "sign_id_pn")


def courtroom_us(fmt):
    """Ruang sidang federal Amerika (rekonstruksi 1930-an): tata ruang sama, papan nama berbahasa Inggris."""
    return _courtroom(fmt, "UNITED STATES COURT", "sign_us_court")


ENVS3 = {"hospital_ward": hospital_ward, "courtroom": courtroom, "courtroom_us": courtroom_us, "office_open": office_open, "warung_kopi": warung_kopi,
         "pasar_tradisional": pasar_tradisional, "home_living": home_living, "candi_nusantara": candi_nusantara,
         "pendopo_jawa": pendopo_jawa, "colosseum": colosseum, "throne_hall": throne_hall, "harbour_old": harbour_old,
         "server_room": server_room, "prison_cell": prison_cell, "podcast_studio": podcast_studio,
         "factory_floor": factory_floor, "beach_sunset": beach_sunset}

GENRE_ENVS3 = {
    "health": ["hospital_ward"], "law": ["courtroom"], "crime": ["prison_cell", "courtroom", "server_room"],
    "corporate": ["office_open"], "society_night": ["warung_kopi"], "economy_people": ["pasar_tradisional"],
    "family": ["home_living"], "nusantara_history": ["candi_nusantara", "pendopo_jawa"], "roman_history": ["colosseum"],
    "kingdom": ["throne_hall", "pendopo_jawa"], "maritime_history": ["harbour_old"], "cyber": ["server_room"],
    "creator": ["podcast_studio"], "industry": ["factory_floor"], "reflection": ["beach_sunset", "mountain_peak"],
}
