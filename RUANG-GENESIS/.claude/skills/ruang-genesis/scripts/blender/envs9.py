"""Lingkungan Indonesia masa kini: pengadilan negeri, kampung kayu Batam, lokasi penggusuran, kota pesisir Batam."""
from __future__ import annotations

import math
import random

import bpy

import envkit as K
from envs import city_blocks, water_mat
from envs3 import _dup, _finish, _fit, _key, _sign


def _bendera(coll, x, y, cols, h=3.0, emblem=None):
    """Bendera pada tiang berdiri, kain menjuntai berlipat."""
    K.cylinder(f"tiang{x}", (x, y, h / 2), 0.03, h, K.mat_basic("tiang", (0.25, 0.16, 0.08), 0.4), verts=16, coll=coll)
    K.sphere(f"pucuk{x}", (x, y, h + 0.04), 0.06, K.mat_gold("pucuk", 0.3), coll=coll, seg=20)
    n = 9
    for r, c in enumerate(cols):
        m = K.mat_basic(f"kain{x}{r}", c, 0.75)
        for i in range(n):
            w = 0.62 / n
            zz = (h - 0.12) - (len(cols) * 0 + 0.95 * (1 + 0.5 * i / n))
            half = 0.95 * (1 + 0.5 * i / n)
            zc = h - 0.12 - half * (0.5 if r == 0 else 1.5) * (2 / len(cols) if len(cols) > 1 else 2) * 0.98
            K.box(f"kain{x}{r}{i}", (x + 0.03 + (i + 0.5) * w * 0.8, y + math.sin(i * 1.9) * 0.05, zc),
                  (w * 0.95, 0.025, half * (2 / len(cols) if len(cols) > 1 else 2)), m, coll=coll, rot=(0, 0, math.cos(i * 1.9) * 0.7))
    if emblem:
        K.cylinder(f"lamb{x}", (x + 0.27, y - 0.09, h * 0.55), 0.15, 0.02, emblem, rot=(math.pi / 2, 0, 0), verts=32, coll=coll)


def _kursi_hakim(coll, x, y, z, wood, red, s=1.0):
    K.box(f"kh_b{x}", (x, y, z + 0.95 * s), (0.72 * s, 0.09, 1.25 * s), wood, bevel=0.03, coll=coll)
    K.box(f"kh_p{x}", (x, y - 0.06, z + 0.92 * s), (0.5 * s, 0.05, 0.95 * s), red, bevel=0.03, coll=coll)
    for k in range(7):
        a = math.pi * k / 6
        K.sphere(f"kh_u{x}{k}", (x + math.cos(a) * 0.3 * s, y, z + (1.55 + math.sin(a) * 0.2) * s), 0.085 * s, wood, coll=coll, seg=14)
    for q in (-1, 1):
        K.box(f"kh_a{x}{q}", (x + q * 0.38 * s, y - 0.3, z + 0.62 * s), (0.08, 0.6, 0.07), wood, bevel=0.02, coll=coll)
        K.sphere(f"kh_s{x}{q}", (x + q * 0.36 * s, y, z + 1.6 * s), 0.07 * s, wood, coll=coll, seg=14)


def pengadilan_negeri(fmt):
    """Ruang sidang pengadilan negeri Indonesia: panel kayu cokelat, meja hakim berukir beralas hijau, kursi tinggi, bendera, pagar pengunjung."""
    K.world_color((0.05, 0.05, 0.055))
    room, fg = K.collection("ROOM"), K.collection("FG")
    W = 9.0 if fmt == "vertical" else 14.0
    D, H, Y0 = 6.0, 4.2, -8.0
    cy, L = (D + Y0) / 2, D - Y0
    K.plane("lantai", (0, cy, 0), (W, L), K.mat_pbr("plt", "long_white_tiles", scale=1.0, tint=(0.82, 0.78, 0.7), rough_mult=0.5), coll=room, uv_scale=(W / 2.4, L / 2.4))
    K.plane("plafon", (0, cy, H), (W, L), K.mat_basic("plf", (0.82, 0.81, 0.78), 0.9), rot=(math.pi, 0, 0), coll=room)
    putih = K.mat_basic("dndp", (0.78, 0.77, 0.73), 0.85)
    for s in (-1, 1):
        K.box(f"ds{s}", (s * (W / 2 + 0.1), cy, H / 2), (0.2, L, H), putih, coll=room)
    K.box("db", (0, D + 0.1, H / 2), (W, 0.2, H), K.mat_basic("dbk", (0.32, 0.16, 0.10), 0.6), coll=room)
    panel = K.mat_pbr("pnl", "dark_wood", scale=0.7, tint=(0.42, 0.24, 0.17), rough_mult=0.7)
    bata = K.mat_basic("slat", (0.50, 0.26, 0.16), 0.7)
    list_ = K.mat_basic("lst", (0.86, 0.84, 0.8), 0.5)
    for i in range(3):
        for j in range(3):
            K.box(f"pn{i}{j}", (-1.62 + i * 1.62, D - 0.05, 0.75 + j * 1.28), (1.56, 0.06, 1.22), panel, bevel=0.01, coll=room)
    for q in (-0.81, 0.81):
        K.box(f"ls{q}", (q, D - 0.07, 2.05), (0.035, 0.03, 3.9), list_, coll=room)
    for j in range(2):
        K.box(f"lh{j}", (0, D - 0.07, 1.39 + j * 1.28), (4.8, 0.03, 0.035), list_, coll=room)
    for s in (-1, 1):
        for j in range(16):
            K.box(f"sl{s}{j}", (s * 3.3, D - 0.06, 0.25 + j * 0.245), (1.7, 0.05, 0.215), bata, bevel=0.01, coll=room)
    kerangka = K.mat_basic("krk", (0.13, 0.06, 0.04), 0.5)
    K.box("topi", (0, D - 0.35, H - 0.3), (W, 0.7, 0.35), kerangka, coll=room)
    emas = K.mat_gold("lmb", 0.28)
    K.cylinder("lambang", (0, D - 0.12, 3.35), 0.3, 0.06, emas, rot=(math.pi / 2, 0, 0), verts=48, coll=room)
    K.cylinder("lambang2", (0, D - 0.16, 3.35), 0.22, 0.05, K.mat_basic("lmb2", (0.5, 0.07, 0.06), 0.4), rot=(math.pi / 2, 0, 0), verts=48, coll=room)
    K.cylinder("lambang3", (0, D - 0.2, 3.35), 0.12, 0.05, emas, rot=(math.pi / 2, 0, 0), verts=5, coll=room)
    _sign("sign_pn", "PENGADILAN NEGERI", (0, D - 0.12, 2.82), (2.5, 0.3), (math.pi / 2, 0, 0), room, 1.4)
    wood = K.mat_pbr("mjh", "dark_wood", scale=0.8, tint=(0.62, 0.36, 0.2), rough_mult=0.6)
    hijau = K.mat_basic("hj", (0.01, 0.16, 0.10), 0.85)
    K.box("podium", (0, D - 1.6, 0.2), (6.6, 3.2, 0.4), K.mat_pbr("pdm", "dark_wood", scale=0.8, tint=(0.4, 0.22, 0.13)), coll=room)
    K.box("meja", (0, D - 2.2, 0.95), (5.4, 0.7, 1.1), wood, bevel=0.02, coll=room)
    K.box("alas", (0, D - 2.2, 1.53), (5.6, 0.86, 0.06), hijau, bevel=0.02, coll=room)
    ukir = K.mat_pbr("ukr", "dark_wood", scale=1.4, tint=(0.8, 0.5, 0.28), rough_mult=0.5)
    for i in range(5):
        x = -2.12 + i * 1.06
        K.box(f"uk{i}", (x, D - 2.57, 0.92), (0.88, 0.05, 0.8), ukir, bevel=0.03, coll=room)
        K.cylinder(f"ukc{i}", (x, D - 2.6, 0.92), 0.22, 0.05, wood, rot=(math.pi / 2, 0, 0), verts=8, coll=room)
        K.cylinder(f"ukd{i}", (x, D - 2.63, 0.92), 0.1, 0.05, ukir, rot=(math.pi / 2, 0, 0), verts=8, coll=room)
    gelap = K.mat_basic("krs", (0.09, 0.035, 0.02), 0.35, coat=0.4)
    marun = K.mat_basic("mrn", (0.26, 0.03, 0.05), 0.45, coat=0.3)
    for x, s in ((-1.6, 1.0), (0, 1.15), (1.6, 1.0)):
        _kursi_hakim(room, x, D - 0.95, 0.4, gelap, marun, s)
    berkas = [K.mat_basic(f"brk{i}", c, 0.8) for i, c in enumerate([(0.55, 0.06, 0.08), (0.85, 0.83, 0.78), (0.1, 0.2, 0.4)])]
    for i in range(6):
        K.box(f"bk{i}", (1.25 + (i // 3) * 0.5, D - 2.15, 1.58 + (i % 3) * 0.045), (0.34, 0.24, 0.04), berkas[i % 3], coll=room, rot=(0, 0, 0.1 * i))
    _bendera(room, -2.75, D - 2.3, [(0.62, 0.02, 0.03), (0.86, 0.85, 0.82)])
    _bendera(room, 2.35, D - 1.6, [(0.0, 0.2, 0.11)], emblem=emas)
    for s in (-1, 1):
        K.box(f"mjs{s}", (s * 3.1, 0.7, 0.74), (1.7, 1.9, 0.06), hijau, bevel=0.01, coll=room)
        K.box(f"mjb{s}", (s * 2.3, 0.7, 0.36), (0.05, 1.8, 0.7), wood, coll=room)
    krm = K.mat_basic("krm", (0.7, 0.7, 0.72), 0.2, metal=0.9)
    K.box("ac", (-W / 2 + 0.16, 2.2, 3.3), (0.26, 1.1, 0.34), K.mat_basic("acm", (0.85, 0.85, 0.84), 0.4), bevel=0.04, coll=room)
    K.cylinder("jam", (-W / 2 + 0.05, 0.4, 2.75), 0.2, 0.05, K.mat_basic("jamm", (0.9, 0.9, 0.88), 0.3), rot=(0, math.pi / 2, 0), verts=32, coll=room)
    pagar = K.mat_pbr("pgr", "dark_wood", scale=0.8, tint=(0.75, 0.42, 0.22), rough_mult=0.6)
    K.box("rel", (0, -0.9, 0.92), (W - 2.4, 0.1, 0.1), pagar, bevel=0.02, coll=room)
    K.box("rel2", (0, -0.9, 0.12), (W - 2.4, 0.08, 0.08), pagar, coll=room)
    for i in range(30):
        x = -(W - 2.6) / 2 + i * (W - 2.6) / 29
        if abs(x) > 0.75:
            K.box(f"ruji{i}", (x, -0.9, 0.5), (0.05, 0.04, 0.8), pagar, coll=room)
    for x in (-2.2, 0, 2.2):
        for y in (4.0, 1.0, -3.0):
            K.box(f"lp{x}{y}", (x, y, H - 0.02), (0.9, 0.28, 0.03), K.mat_emit(f"lpm{x}{y}", (1.0, 0.95, 0.86), 5.0), coll=room)
    K.light_area("atas", (0, 1.0, H - 0.1), 4.5, 260, (1.0, 0.94, 0.84), coll=room)
    K.light_spot("hakim", (0, 0.5, H - 0.2), (0, D - 1.4, 1.6), 520, (1.0, 0.9, 0.74), angle=44, coll=room)
    _key((-3, -7, 3.2), (0, -2.0, 1.3), size=3, energy=200, coll=room)
    bangku = K.collection("FG")
    _finish(fmt, (0.25, -7.4, 1.75), (0, 3.0, 1.75), exposure=0.1, bloom=0.3)
    return dict(stages={"center": (0, -2.4, 0), "left": (-1.6, -2.6, 0), "right": (1.6, -2.6, 0), "judge": (0, D - 1.5, 0.4)}, fg=fg,
                notes="Ruang sidang pengadilan negeri: panel kayu, meja hakim berukir beralas hijau, tiga kursi tinggi, dua bendera, pagar kayu.")


def _rumah_papan(coll, x, y, w, d, h, papan, seng, rnd, k, face=1):
    """Rumah papan beratap seng dengan pintu, jendela, teras."""
    K.box(f"rm{k}", (x, y, h / 2 + 0.25), (w, d, h), papan, coll=coll)
    K.box(f"pnd{k}", (x, y, 0.12), (w + 0.25, d + 0.25, 0.26), K.mat_basic("pndm", (0.36, 0.33, 0.3), 0.9), coll=coll)
    for s in (-1, 1):
        K.box(f"sg{k}{s}", (x + s * (w / 4 + 0.12), y, h + 0.62), (w / 2 + 0.55, d + 0.8, 0.05), seng, rot=(0, s * 0.42, 0), coll=coll)
    f = -d / 2 - 0.03
    K.box(f"pt{k}", (x - w * 0.18, y + f, 1.15), (0.8, 0.06, 1.8), K.mat_basic(f"ptm{k}", rnd.choice([(0.08, 0.22, 0.26), (0.3, 0.12, 0.07), (0.12, 0.25, 0.14)]), 0.6), coll=coll)
    K.box(f"jd{k}", (x + w * 0.24, y + f, 1.55), (0.85, 0.06, 0.75), K.mat_emit(f"jdm{k}", (1.0, 0.66, 0.32), 1.6), coll=coll)
    for q in (-0.21, 0, 0.21):
        K.box(f"jr{k}{q}", (x + w * 0.24 + q, y + f - 0.04, 1.55), (0.035, 0.03, 0.78), K.mat_basic("jrm", (0.1, 0.06, 0.04), 0.7), coll=coll)
    K.box(f"tr{k}", (x, y - d / 2 - 0.65, h * 0.93), (w + 0.4, 1.4, 0.04), seng, rot=(-0.2, 0, 0), coll=coll)
    for s in (-1, 1):
        K.box(f"tg{k}{s}", (x + s * (w / 2), y - d / 2 - 1.2, h * 0.42), (0.08, 0.08, h * 0.86), papan, coll=coll)


def _kampung(fmt, gusur):
    K.world_hdri("industrial_sunset_02_puresky", strength=0.75, rot_deg=180, bg_strength=0.95)
    land, fg = K.collection("KAMPUNG"), K.collection("FG")
    tanah = K.mat_pbr("tnh", "brown_mud_leaves_01", scale=1.0, tint=(1.0, 0.62, 0.42), rough_mult=1.1)
    K.plane("tanah", (0, 30, 0), (90, 100), tanah, coll=land, uv_scale=(24, 26))
    papan = [K.mat_pbr(f"pp{i}", "wood_planks_grey", scale=0.8, tint=c) for i, c in enumerate([(0.8, 0.6, 0.45), (0.45, 0.62, 0.62), (0.85, 0.75, 0.5), (0.6, 0.45, 0.4)])]
    seng = K.mat_pbr("sng", "rusty_corrugated_iron", scale=0.8, tint=(0.75, 0.62, 0.55))
    rnd = random.Random(12)
    k = 0
    rows = [(-3.7, 2.0, 0.0), (3.9, 3.0, 0.0), (-3.9, 8.5, 0), (4.2, 10.0, 0), (-4.4, 15.5, 0), (4.0, 17.5, 0), (-0.8, 25, 0), (-7.5, 23, 0), (7, 26, 0)]
    for x, y, _ in rows:
        if gusur and k in (1, 3, 5):
            k += 1
            continue
        _rumah_papan(land, x, y, rnd.uniform(3.2, 3.9), rnd.uniform(3.4, 4.4), rnd.uniform(2.3, 2.7), papan[k % 4], seng, rnd, k)
        k += 1
    kain = [K.mat_basic(f"kn{c}", col, 0.9) for c, col in enumerate([(0.6, 0.08, 0.09), (0.08, 0.24, 0.5), (0.85, 0.83, 0.78), (0.75, 0.5, 0.1), (0.15, 0.4, 0.3)])]
    if not gusur:
        for j, (yy, zz) in enumerate(((4.4, 2.35), (11.0, 2.45))):
            K.box(f"tali{j}", (0, yy, zz), (4.6, 0.012, 0.012), K.mat_basic("tl", (0.03, 0.03, 0.03), 0.5), coll=land)
            for i in range(6):
                K.box(f"jm{j}{i}", (-1.75 + i * 0.7, yy, zz - 0.36), (0.46, 0.02, rnd.uniform(0.5, 0.72)), kain[(i * 2 + j) % 5], coll=land, rot=(0, rnd.uniform(-0.06, 0.06), 0))
    drum = K.mat_basic("drm", (0.05, 0.16, 0.42), 0.45)
    K.cylinder("drum1", (-1.75, 0.4, 0.48), 0.3, 0.95, drum, verts=32, coll=land, bevel=0.02)
    K.cylinder("drum2", (-1.95, 1.1, 0.45), 0.28, 0.9, K.mat_basic("drm2", (0.5, 0.3, 0.05), 0.5), verts=32, coll=land, bevel=0.02)
    pot = _fit("potted_plant_01", (1.75, 1.0, 0), land, height=0.8)
    _dup(pot, (-1.9, 5.8, 0), land)
    tree = _fit("island_tree_02", (7.5, 14, 0), land, height=8.0)
    _dup(tree, (-8.5, 18, 0), land)
    # tiang & kabel listrik
    kayu = K.mat_basic("tlm", (0.16, 0.12, 0.1), 0.8)
    for y in (6.5, 20):
        K.cylinder(f"tl{y}", (2.0, y, 3.2), 0.07, 6.4, kayu, verts=12, coll=land)
        K.box(f"tlb{y}", (2.0, y, 6.0), (1.3, 0.08, 0.08), kayu, coll=land)
    for q in (-0.5, 0, 0.5):
        K.box(f"kb{q}", (2.0 + q, 12, 6.06), (0.015, 60, 0.015), K.mat_basic("kbm", (0.01, 0.01, 0.01), 0.5), coll=land)
    # kontras: menara kota di kejauhan
    city_blocks(land, origin=(0, 190, 0), span=(260, 60), n=20, hmin=16, hmax=66, seed=21, clear_radius=0, wmin=11, wmax=19)
    if gusur:
        puing = [K.mat_basic(f"pg{i}", c, 0.95) for i, c in enumerate([(0.42, 0.33, 0.27), (0.5, 0.2, 0.12), (0.55, 0.5, 0.45), (0.25, 0.2, 0.18)])]
        for i in range(240):
            r = abs(rnd.gauss(0, 1.7))
            a = rnd.uniform(0, math.tau)
            z = max(0.05, 0.75 - r * 0.24)
            s = rnd.uniform(0.12, 0.5)
            K.box(f"p{i}", (3.1 + math.cos(a) * r, 5.4 + math.sin(a) * r * 1.4, z * rnd.random()), (s, s * rnd.uniform(0.4, 1), s * 0.45), puing[i % 4], coll=land,
                  rot=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 3)))
        for i in range(12):
            K.box(f"bl{i}", (3.0 + rnd.uniform(-1.8, 1.6), 5.2 + rnd.uniform(-2, 2), 0.75), (0.1, rnd.uniform(1.4, 2.8), 0.1), papan[i % 4], coll=land,
                  rot=(rnd.uniform(-0.7, 0.7), 0, rnd.uniform(-1.4, 1.4)))
        K.box("sr", (2.4, 3.4, 0.55), (2.3, 1.7, 0.05), seng, coll=land, rot=(0.35, -0.25, 0.4))
        # ekskavator
        Y = K.mat_basic("eks", (0.85, 0.48, 0.03), 0.4, coat=0.3)
        G = K.mat_basic("eksg", (0.05, 0.05, 0.055), 0.6)
        ex, ey = 2.3, 10.2
        for s in (-1, 1):
            K.box(f"rt{s}", (ex + s * 0.95, ey, 0.45), (0.55, 3.4, 0.85), G, bevel=0.3, coll=land)
        K.box("ebd", (ex, ey + 0.4, 1.55), (2.3, 2.6, 1.1), Y, bevel=0.12, coll=land)
        K.box("ekb", (ex - 0.65, ey - 0.5, 2.55), (0.95, 1.4, 1.3), Y, bevel=0.08, coll=land)
        K.box("ekc", (ex - 0.65, ey - 1.21, 2.65), (0.8, 0.03, 0.9), K.mat_basic("ekcm", (0.12, 0.2, 0.25), 0.1), coll=land)

        def balok(n, a, b, w, m):
            c = [(p + q) / 2 for p, q in zip(a, b)]
            L = math.dist(a, b)
            K.box(n, c, (w, w * 1.3, L), m, bevel=0.05, coll=land, rot=(math.atan2(-(b[1] - a[1]), b[2] - a[2]), math.atan2(b[0] - a[0], math.hypot(b[1] - a[1], b[2] - a[2])), 0))
        balok("boom", (ex + 0.3, ey - 0.8, 2.0), (ex + 0.1, ey - 2.8, 4.9), 0.42, Y)
        balok("arm", (ex + 0.1, ey - 2.7, 4.95), (ex - 0.1, ey - 4.6, 3.0), 0.32, Y)
        K.box("bak", (ex - 0.12, ey - 4.75, 2.55), (1.15, 0.8, 0.85), G, bevel=0.12, coll=land, rot=(0.5, 0, 0))
        for i in range(5):
            K.box(f"gigi{i}", (ex - 0.6 + i * 0.24, ey - 5.15, 2.2), (0.09, 0.12, 0.3), K.mat_basic("gg", (0.35, 0.34, 0.33), 0.3, metal=0.8), coll=land)
        _fit("cardboard_box_01", (-1.0, 1.6, 0), land, height=0.55)
        _fit("dining_chair_02", (-0.6, 3.0, 0), land, height=0.95, rot=(0, 0.0, 0.7))
        _fit("sofa_02", (-1.4, 4.0, 0), land, height=0.9, rot=(0, 0, 0.5))
    K.light_sun((68, 0, 150), energy=3.0, color=(1.0, 0.72, 0.45), angle=2.0)
    _key((-2.5, -6.5, 3.0), (0, -1.0, 1.3), size=2.2, energy=170, color=(1.0, 0.82, 0.62), coll=land)
    K.fog(density=0.0022 if not gusur else 0.004, color=(1.0, 0.78, 0.56), size=(200, 200, 60), loc=(0, 80, 25), collection=land)
    _finish(fmt, (0.15, -7.2, 1.7), (0.2, 8.0, 2.5), exposure=0.2, bloom=0.35)
    return dict(stages={"center": (0, -1.2, 0), "left": (-1.0, -1.4, 0), "right": (1.0, -1.4, 0)}, fg=fg,
                notes="Permukiman papan beratap seng di Batam" + (" yang sedang dibongkar: puing, ekskavator, perabot di luar rumah." if gusur else ": jemuran, drum air, kabel, menara kota di kejauhan."))


def kampung_batam(fmt):
    """Kampung kayu di Batam: rumah papan beratap seng, tanah merah, jemuran, dan gedung kota di kejauhan."""
    return _kampung(fmt, False)


def kampung_digusur(fmt):
    """Kampung yang dibongkar: rumah roboh, puing, ekskavator, perabot di luar rumah."""
    return _kampung(fmt, True)


def kota_batam(fmt):
    """Kota pesisir dengan jembatan kabel dua menara, gedung tinggi, laut, dan pagar tepi air saat senja."""
    K.world_hdri("industrial_sunset_02_puresky", strength=0.7, rot_deg=180, bg_strength=1.0)
    land, fg = K.collection("KOTA"), K.collection("FG")
    K.plane("laut", (0, 200, -2.0), (900, 420), water_mat("lt", color=(0.03, 0.08, 0.11)), coll=land)
    K.plane("dermaga", (0, -2.0, 0), (60, 14), K.mat_pbr("dmg", "concrete_pavers", scale=1.0, tint=(0.6, 0.56, 0.52)), coll=land, uv_scale=(24, 6))
    beton = K.mat_basic("btn", (0.62, 0.6, 0.57), 0.7)
    kabel = K.mat_basic("kbl", (0.75, 0.72, 0.68), 0.4)
    yb, zd = 78.0, 9.0
    K.box("dek", (0, yb, zd), (260, 5, 1.2), beton, coll=land)

    def batang(n, a, b, w, m):
        c = [(p + q) / 2 for p, q in zip(a, b)]
        K.box(n, c, (w, w, math.dist(a, b)), m, coll=land, rot=(0, math.atan2(b[0] - a[0], b[2] - a[2]), 0))
    for t, tx in enumerate((-19.0, 23.0)):
        batang(f"tw1{t}", (tx - 6.0, yb, -2), (tx - 0.8, yb, 44), 2.2, beton)
        batang(f"tw2{t}", (tx + 6.0, yb, -2), (tx + 0.8, yb, 44), 2.2, beton)
        K.box(f"tw3{t}", (tx, yb, 45), (3.4, 2.4, 5), beton, coll=land)
        for i in range(1, 10):
            for s in (-1, 1):
                batang(f"kbl{t}{i}{s}", (tx, yb, 45 - i * 0.9), (tx + s * i * 2.25, yb, zd + 0.6), 0.13, kabel)
        K.light_point(f"tl{t}", (tx, yb - 4, 48), 6000, (1.0, 0.25, 0.15), radius=0.4, coll=land)
    for i in range(20):
        K.sphere(f"lj{i}", (-60 + i * 6.3, yb - 2.8, zd + 2.2), 0.22, K.mat_emit("ljm", (1.0, 0.78, 0.45), 30), coll=land, seg=10)
    city_blocks(land, origin=(0, 190, -2), span=(330, 80), n=30, hmin=8, hmax=40, seed=44, clear_radius=0, wmin=12, wmax=24)
    pg = K.mat_basic("pgm", (0.12, 0.12, 0.14), 0.35, metal=0.7)
    for z in (0.55, 0.85, 1.1):
        K.box(f"pr{z}", (0, 4.0, z), (40, 0.05, 0.05), pg, coll=land)
    for i in range(24):
        K.box(f"pt{i}", (-17.5 + i * 1.5, 4.0, 0.55), (0.07, 0.07, 1.1), pg, coll=land)
    _fit("street_lamp_02", (-3.0, 3.2, 0), land, height=5.0)
    K.light_point("ljl", (-2.7, 3.0, 4.6), 260, (1.0, 0.72, 0.4), radius=0.2, coll=land)
    K.light_sun((72, 0, 205), energy=2.4, color=(1.0, 0.66, 0.4), angle=2.0)
    _key((-3, -8, 3), (0, -1.5, 1.3), size=2.5, energy=190, color=(1.0, 0.85, 0.68), coll=land)
    K.fog(density=0.0007, color=(1.0, 0.72, 0.52), size=(600, 420, 90), loc=(0, 210, 30), collection=land)
    _finish(fmt, (0.2, -8.2, 1.75), (0, 40, 17.5), exposure=0.3, bloom=0.5)
    return dict(stages={"center": (0, -2.0, 0), "left": (-1.2, -2.2, 0), "right": (1.2, -2.2, 0)}, fg=fg,
                notes="Kota pesisir Batam (stilasi): jembatan kabel, gedung tinggi, laut, pagar tepi air.")


ENVS9 = {"pengadilan_negeri": pengadilan_negeri, "kampung_batam": kampung_batam, "kampung_digusur": kampung_digusur, "kota_batam": kota_batam}
