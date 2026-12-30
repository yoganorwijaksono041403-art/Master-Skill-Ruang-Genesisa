"""Set & animasi 3D Episode 3. python lomba3d.py plate <nama..> [--preview] | python lomba3d.py lari|mundur|balik|roda [n0 n1] [--test]"""
import ladang3d as LD, sets as B, sets_ll as S, sys, math, json, random, numpy as np
from ladang3d import *
def emisi(n, c, s): return K.mat_emit(n, c, s)
# ------------------------------------------------------------------ kafe dengan kopi Genesis di meja
for n_ in ("dua", "cu_gen", "ots_g", "ots_r", "cg2", "cr2"): B.V["f_" + n_] = (B._k(True), *B.V["e_" + n_][1:])
# ------------------------------------------------------------------ stadion malam
LN_ = 1.22
def lintasan(arah="y", a=-14, b=60, lampu=1.0):
    """lintasan karet 6 jalur, garis putih, tribun berundak, papan LED, menara lampu. arah = sumbu lari"""
    m = lambda x, y, z=0.: (x, y, z) if arah == "y" else (y, -x, z); sz = lambda dx, dy, dz: (dx, dy, dz) if arah == "y" else (dy, dx, dz); L = b - a; c = (a + b) / 2
    K.box("karet", m(0, c, -.05), sz(6 * LN_ + .5, L, .1), K.mat_pbr("krt", "asphalt_01", scale=1.6, tint=(.78, .22, .13), rough_mult=.72, bump=.6)); w = K.mat_basic("grs", (.86, .86, .84), .55)
    for i in range(7): K.box("gr", m(-3 * LN_ + i * LN_, c, .004), sz(.05, L, .008), w)
    K.box("rmp", m(0, c, -.075), sz(60, L, .1), K.mat_pbr("rm", "leafy_grass", scale=1.2, tint=(.18, .30, .14))); g1, g2 = K.mat_basic("tb", (.045, .05, .065), .7), K.mat_basic("tb2", (.09, .10, .13), .6)
    for s in (-1, 1):
        for k in range(9): K.box("trb", m(s * (8.2 + k * .95), c, .45 + k * .48), sz(.95, L, .9 + k * .96 - .0), g1); K.box("krs", m(s * (7.95 + k * .95), c, 1.02 + k * .96 - .06 * 0), sz(.34, L, .22), g2)
        n = int(L / 4); led = emisi("led", (1, .62, .22), 1.6 * lampu); bk = K.mat_basic("bk", (.012, .012, .014), .4)
        for i in range(n): y = a + 2 + i * 4; K.box("pap", m(s * 6.3, y, .46), sz(.10, 3.86, .86), bk, .01); K.box("pl", m(s * 6.24, y, .74), sz(.02, 3.5, .06), led); K.box("pl", m(s * 6.24, y, .20), sz(.02, 3.5, .03), led); K.box("tg", m(s * 5.2, y - 2, .5), sz(.05, .05, 1.0), K.mat_basic("tgk", (.7, .7, .72), .3, .8))
    return m, sz
def menara(p, tgt, e, col=(.86, .92, 1)):
    x, y, z = p; K.box("mn", (x, y, z / 2), (.28, .28, z), K.mat_basic("mnr", (.05, .05, .06), .5, .6)); hd = emisi("fl", col, 34 if e > 1 else .02)
    d = Vector(tgt) - Vector(p); r = math.atan2(d.y, d.x) - math.pi / 2
    for i in range(4):
        for j in range(3): o = Vector((-.9 + i * .6, 0, .2 + j * .5)); o.rotate(__import__("mathutils").Euler((0, 0, r))); K.box("lp", tuple(Vector(p) + o), (.44, .10, .36), hd, .03, rot=(0, 0, r))
    if e > 1: S.spot(p, tgt, e, col, 62, .5, .8)
def s_start(gelap=False):
    K.world_color((.010, .014, .028), 1.0 if not gelap else .35); lintasan("y", -14, 74, 1.0 if not gelap else .03); e = 0 if gelap else 5200
    for s in (-1, 1):
        for y in (8, 30, 54): menara((s * 15.5, y, 13.5), (0, y + 3, 0), e)
    au = K.mat_emit("au", (1, .66, .22), 3.2 if not gelap else .25)
    for x, y in ((.61, 1.0), (-.61, 11), (1.83, 16.5), (3.05, 23), (-1.83, 30)): K.box("st", (x, y, .012), (LN_ - .07, .16, .014), au); (tulis("START", (x, y + .10, .30), .26, au) if y > 5 else None)
    S.fog(.004, (.75, .84, 1), (44, 88, 16), (0, 30, 7.9))
    if gelap: S.spot((1.2, -2.4, 8.5), (.61, 1.6, 0), 2600, (1, .88, .68), 24, .2, .5); S.area((0, -6, 5), (0, 2, 1), 5, 24, (.6, .7, 1))
B.V["start"] = (s_start, dict(loc=(.75, -4.6, 1.55), tgt=(.55, 14, 1.35), lens=32, dof=6.0, f=5.6, m=1.9), dict(exp=.35, bloom=.45))
B.V["kosong"] = (lambda: s_start(True), dict(loc=(.10, 8.2, 1.30), tgt=(.64, 1.4, 1.35), lens=33, dof=6.8, f=4.0, m=1.9), dict(exp=.75, bloom=.40))
# ------------------------------------------------------------------ lima pertanyaan
CEK = ["PENGHASILAN", "KEMAMPUAN", "TABUNGAN", "RENCANA KARIER", "TARGET"]
def s_cek(k):
    panggung_gelap(.8 if k == 0 else 0); K.box("dd", (0, 6.6, 2.6), (6.4, .25, 5.2), K.mat_basic("dd", (.020, .021, .026), .35, .2, coat=.4), .02)
    for i, t in enumerate(CEK):
        z = 4.35 - i * .78; on = k == i + 1; g = K.mat_emit(f"t{i}", (1, .74, .34), 2.6) if on else K.mat_emit(f"t{i}", (1, .80, .50), .055)
        if k in (0, i + 1):
            for dx, dz, sx, s2 in ((0, .24, .54, .05), (0, -.24, .54, .05), (-.245, 0, .05, .43), (.245, 0, .05, .43)): K.box("kt", (-1.72 + dx, 6.42, z + dz), (sx, .07, s2), g, .008)
            o = tulis(t, (-1.22, 6.44, z - .13), .36, g); o.data.align_x = "LEFT"
            if on: S.area((-.4, 5.6, z), (-.4, 4.0, 0), 1.6, 26, (1, .74, .40))
def s_podium():
    panggung_gelap(1.0); pd = K.mat_basic("pd", (.018, .018, .02), .22, .3, coat=.6); g = GOLD()
    for r_, h in ((1.35, .22), (.95, .44)): K.cylinder("pd", (0, 3.4, h / 2), r_, h, pd, 128, bevel=.015); K.cylinder("pg", (0, 3.4, h - .02), r_ + .006, .018, g, 128)
    S.spot((-1.3, .2, 6.2), (0, 3.4, 1.0), 2500, (1, .86, .62), 34, .16); S.spot((3.4, 5.6, 5.4), (0, 3.4, 1.3), 900, (.68, .80, 1), 40, .2)
B.V["podium"] = (s_podium, dict(loc=(.10, -1.6, 1.45), tgt=(0, 3.4, 1.42), lens=34, dof=None, m=1.8), dict(exp=1.0, bloom=.4))
for k_ in range(6): B.V[f"cek{k_}"] = ((lambda k: lambda: s_cek(k))(k_), dict(loc=(.10, -3.2, 1.55), tgt=(0, 6.5, 2.35), lens=36, dof=None, m=1.8), dict(exp=1.0, bloom=.35))
S.V.clear(); S.V.update(B.V)
# ------------------------------------------------------------------ animasi
def lari():
    """kamera sejajar pelari; berulang sempurna tiap 4 m (32 frame = 1,07 dtk -> 3,75 m/dtk)"""
    N = 32; K.world_color((.012, .016, .032), 1.0); lintasan("x", -40, 60); cam = bpy.data.objects.new("ikut", None); bpy.context.scene.collection.objects.link(cam)
    a = set(bpy.data.objects)
    for x, y in ((9, 26), (26, 24), (-6, 27)): menara((x, y, 12.5), (x * .4, 0, 0), 4800)
    S.spot((-4, -9, 7), (0, 0, 1), 2600, (1, .90, .76), 44, .5, .7); S.area((3, 5, 4), (0, 0, 1), 4, 260, (.6, .74, 1))
    for o in [q for q in bpy.data.objects if q not in a]:
        if o.parent is None: o.parent = cam
    S.fog(.004, (.75, .84, 1), (70, 60, 15), (6, 12, 7.4))
    def frame(u): x = 4.0 * u * (N - 1) / N; cam.location = (x, 0, 0); return (x - .55, -4.55, 1.18), (x + .62, 1.0, 1.22), 31
    return N, frame, .75
def mundur():
    """rumah jadi -> dibongkar mundur: lampu padam, genteng terangkat, rangka lepas, dinding menyusut, tinggal fondasi; lembar kalender beterbangan"""
    N = 38; panggung_gelap(1.4); y0 = 5.2; grp = baru(lambda: rumah(0, y0, 4)); bp = {k: [o for o in grp if o.name.split(".")[0] in v] for k, v in dict(atap=("rs",), lam=("wd",), dnd=("wl", "wb", "wf", "wf2", "dr")).items()}
    for o in bp["lam"]: o.data = o.data.copy()
    lm = [m for m in bpy.data.materials if m.name.startswith("lit")]; pt = [o for o in grp if o.type == "LIGHT"]; pe = [o.data.energy * .25 for o in pt]
    rk = baru(lambda: rumah(0, y0, 2)); [bpy.data.objects.remove(o) for o in rk if o.name.split(".")[0] in ("fd",)]; rk = [o for o in rk if o.name.split(".")[0] not in ("fd",)] if False else [o for o in bpy.data.objects if o in rk]; rf = [o for o in rk if o.name.split(".")[0] == "rf"]; bt = [o for o in rk if o.name.split(".")[0] != "rf"]
    rl = [o for o in grp if o.name.split('.')[0] == 'rf']; bs = baru(lambda: rumah(0, y0, 0)); besi = [o for o in bs if o.name.split(".")[0] == "rb"]; [bpy.data.objects.remove(o) for o in bs if o.name.split(".")[0] == "fd"]; P0 = {o.name: (o.location.copy(), o.scale.copy()) for o in bp["atap"] + rf + bt + bp["dnd"] + besi}
    kr = K.mat_basic("krk", (.90, .87, .80), .8); mr = K.mat_basic("mrh", (.62, .06, .05), .6); hal = []; r = random.Random(3)
    for i in range(54): K.box("hl", (0, 0, 0), (.24, .30, .004), kr); o = [q for q in bpy.data.objects if q.name.startswith("hl")][-1] if False else bpy.data.objects[-1] if False else None; hal.append(None)
    hal = [o for o in bpy.data.objects if o.name.split(".")[0] == "hl"]; [K.box("hm", (0, .115, .003), (.24, .07, .004), mr) for _ in hal]; hm = [o for o in bpy.data.objects if o.name.split(".")[0] == "hm"]
    for a, b in zip(hm, hal): a.parent = b
    ph = [(r.uniform(0, 6.28), r.uniform(1.5, 2.7), r.uniform(-.6, 3.6), r.uniform(1.5, 3.2), r.uniform(0, 6.28)) for _ in hal]
    S.spot((-2.6, .6, 5.6), (0, y0, .9), 2300, (1, .86, .64), 40, .2); S.spot((3.4, 1.4, 4.6), (0, y0, 1.0), 900, (.70, .80, 1), 44, .25)
    def frame(u):
        nyala = 1 - sm(.24, .30, u)
        for m in lm:
            for nd in m.node_tree.nodes:
                for q in nd.inputs:
                    if "Strength" in q.name: q.default_value = 3.2 * nyala
        for o, e in zip(pt, pe): o.data.energy = e * nyala
        for i, o in enumerate(bp["atap"]): k = sm(.29 + .04 * i, .44 + .04 * i, u); l, s = P0[o.name]; o.location = l + Vector((0, (-1 if i else 1) * .5 * k, .95 * k)); o.scale = s * max(.001, 1 - sm(.33 + .04 * i, .43 + .04 * i, u)); o.hide_render = u > .44 + .04 * i
        for o in rl: o.hide_render = u >= .33
        gt = u > .47                                   # dinding halus -> bata
        for o in bp["dnd"] + bp["lam"]: o.hide_render = gt
        for i, o in enumerate(rf): k = sm(.50 + .02 * i, .62 + .02 * i, u); l, s = P0[o.name]; o.location = l + Vector((0, 0, 1.3 * k)); o.scale = s * max(.001, 1 - k); o.hide_render = u < .33 or k > .98
        z = 1 - sm(.62, .84, u)
        for o in bt: l, s = P0[o.name]; o.scale = Vector((s.x, s.y, s.z * max(.001, z))); o.location = Vector((l.x, l.y, .16 + (l.z - .16) * z)); o.hide_render = not gt or z < .02
        for o in besi: o.hide_render = u < .80
        ab = sm(.26, .40, u) * (1 - sm(.90, 1.0, u) * .55)
        for o, (a, rr, zz, v, q) in zip(hal, ph): th = a - u * v * 2.6; o.location = (rr * math.cos(th), y0 + rr * .8 * math.sin(th), max(.05, zz * .75 + .5 + .3 * math.sin(th * 2 + q))); o.rotation_euler = (th * 1.7 + q, th * 1.1, q + th); o.scale = (max(.001, ab),) * 3; o.hide_render = True; b_ = o.children and [setattr(c_, 'hide_render', True) for c_ in o.children]
        e = sm(0, 1, u); return (-.9 + 1.3 * e, .15 + .35 * e, 1.70 - .25 * e), (0, y0, 1.22 - .22 * e), 33
    return N, frame, 1.05
def balik():
    """mobil mengilap dari depan; kamera memutar ke belakang: jam alarm larut malam, sepatu kerja, tumpukan tagihan, kopi"""
    import mobil2 as M2
    N = 42; panggung_gelap(.7); M = Vector((0, 6.2, 0)); r = M2.buat("avanza", str(P / "mobilref"), str(P / "build/kerja"), 1.0); r.location = M; bpy.context.view_layer.update(); kr = K.mat_basic("krk", (.86, .83, .76), .8); mr = K.mat_basic("mrh", (.60, .07, .05), .6); yb = 6.2 + 3.35
    K.box("pt", (0, yb + .15, .16), (2.3, 1.3, .32), K.mat_pbr("pk", "weathered_brown_planks", scale=1, tint=(.6, .5, .4)), .015)
    S.fit("rubber_boots", (-.72, yb + .10, .32), rz=195, height=.52); S.fit("alarm_clock_01", (.02, yb + .02, .32), rz=0, height=.56); kaca_jam((.02, yb + .02, .32), 172); S.fit("cardboard_box_01", (.72, yb - .05, .32), rz=12, size=.62); q = random.Random(5)
    for i in range(26): K.box("tg", (.72 + q.uniform(-.05, .05), yb - .05 + q.uniform(-.05, .05), .66 + i * .012), (.30, .42, .010), kr, rot=(0, 0, q.uniform(-.35, .35))); (K.box("tm", (.72, yb - .05, .667 + i * .012), (.31, .05, .010), mr, rot=(0, 0, q.uniform(-.3, .3))) if i % 5 == 4 else None)
    S.spot((-3.4, 1.2, 5.6), tuple(M), 2300, (1, .88, .70), 46, .3); S.area((3.6, 3.6, 3.2), (0, 6, .8), 3.0, 105, (.62, .76, 1)); S.area((-3.8, 7.0, 2.6), (0, 6.2, .7), 2.4, 80, (1, .84, .62)); 
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "AREA": o.visible_glossy = True
    K.light_area("atp", (0, 6.2, 4.6), 2.2, 85, (1, .96, .90), size_y=5.5); a = set(bpy.data.objects); S.spot((.9, yb + 3.4, 4.6), (0, yb, .5), 1700, (1, .80, .52), 34, .2); S.area((0, yb + 1.6, 2.2), (0, yb, .4), 1.2, 46, (1, .78, .50)); L_ = sorted([o for o in bpy.data.objects if o not in a and o.type == 'LIGHT'], key=lambda o: o.data.type != 'SPOT')
    def frame(u):
        e = sm(.0, .94, u); a = math.radians(-22 - 178 * e); d = 5.7 + .75 * math.sin(math.pi * e) - .9 * sm(.72, 1, u); nl = sm(.50, .66, u); L_[0].data.energy = 1700 * nl; L_[1].data.energy = 46 * nl; c = M + Vector((0, 1.0 * sm(.55, 1, u), 0)); return (c.x + d * math.sin(a), c.y - d * math.cos(a), 1.55 + .15 * sm(.6, 1, u)), (c.x, c.y + .9 * sm(.62, 1, u), .92 - .16 * sm(.6, 1, u)), 33
    return N, frame, 1.0
def roda():
    """roda raksasa: pelari di dalam, empat tanda beredar tanpa akhir (48 frame = satu putaran)"""
    N = 48; panggung_gelap(1.2); g = GOLD(); y0, z0, R1 = 4.6, 2.32, 1.80; dk = K.mat_basic("dk", (.05, .05, .055), .35, .8); pv = bpy.data.objects.new("poros", None); pv.location = (0, y0, z0); bpy.context.scene.collection.objects.link(pv)
    def isi():
        for s in (-.42, .42): bpy.ops.mesh.primitive_torus_add(major_radius=R1, minor_radius=.045, major_segments=128, minor_segments=20, location=(0, y0 + s, z0), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(g); bpy.ops.object.shade_smooth()
        for i in range(36): a = i * math.pi / 18; K.box("rg", (R1 * math.cos(a), y0, z0 + R1 * math.sin(a)), (.05, .84, .11), dk if i % 9 else g, .006, rot=(0, -a, 0))
        for i in range(4): a = i * math.pi / 2 + .785; K.box("jr", ((R1 + .22) * math.cos(a), y0 - .46, z0 + (R1 + .22) * math.sin(a)), (.42, .03, .04), g, rot=(0, -a, 0))
    induk(baru(isi), (0, 0, 0)); [setattr(o, "parent", o.parent) for o in ()]; ak = [o for o in bpy.data.objects if o.name.startswith("tumbuh")][-1]; tx = K.mat_emit("tx", (1, .74, .34), 1.7); pb = K.mat_basic("pb", (.016, .016, .020), .9); T_ = []
    for i, t in enumerate(("KERJA", "GAJI", "TAGIHAN", "ULANG")):
        e = induk(baru(lambda: (K.box("pp", (0, y0 - .50, 0), (1.02, .05, .36), pb, .02), K.box("pq", (0, y0 - .495, 0), (1.06, .04, .40), g, .02), tulis(t, (0, y0 - .54, -.068), .20, tx))), (0, y0, 0)); T_.append((math.pi / 4 * 3 - i * math.pi / 2, e))
    for s in (-1, 1): K.box("kk", (s * .95, y0 + .62, 1.14), (.09, .09, 2.55), dk, rot=(0, s * R(-24), 0)); K.cylinder("as", (0, y0 + .60, z0), .09, .16, g, rot=(R(90), 0, 0))
    S.spot((-2.6, .2, 6.2), (0, y0, 1.9), 2600, (1, .86, .62), 46, .2); S.spot((3.2, 1.0, 5.0), (0, y0, 2.0), 800, (.66, .78, 1), 50, .25)
    def frame(u):
        th = 2 * math.pi * u * (N - 1) / N                                          # bawah roda bergerak ke kiri (pelari menghadap kanan)
        import mathutils; ak.matrix_world = mathutils.Matrix.Translation((0, y0, z0)) @ mathutils.Matrix.Rotation(th, 4, "Y") @ mathutils.Matrix.Translation((0, -y0, -z0))
        for a, e in T_: b = a - th; e.location = ((R1 + .42) * math.cos(b), y0, z0 + (R1 + .42) * math.sin(b))
        return (-.10, -.95, 1.85), (0, y0, 2.02), 33
    return N, frame, 1.1
def kaca_jam(pos=(0, 0, 0), put=0):
    """kaca jam alarm bening: jarum & angka terlihat; lalu putar jam menghadap kamera (glTF mengabaikan euler)"""
    from mathutils import Matrix
    bpy.context.view_layer.update(); J = [o for o in bpy.data.objects if any(q in o.name for q in ("alarm_clock", "houd_hand", "minute_hand", "second_hand"))]
    def akar(o):
        while o.parent: o = o.parent
        return o
    Q = Matrix.Translation(pos) @ Matrix.Rotation(math.radians(put), 4, "Z") @ Matrix.Translation([-v for v in pos])
    for o in {akar(o) for o in J}: o.matrix_world = Q @ o.matrix_world
    bpy.context.view_layer.update()
    for m in bpy.data.materials:
        if "alarm" in m.name.lower() and ("glass" in m.name.lower() or "kaca" in m.name.lower()):
            nt = m.node_tree; out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr.outputs[0], out.inputs["Surface"]); print("KACA", m.name)
if __name__ == "__main__":
    ar = [a for a in sys.argv[1:] if not a.startswith("--")]; t = "--test" in sys.argv; n = ar[0]
    if n == "plate":
        for v in ar[1:]:
            try: S.render(v, "--preview" in sys.argv)
            except Exception: import traceback; traceback.print_exc()
        sys.exit()
    random.seed(7); K.reset(); q_ = {'lari': (576, 1024, 8), 'balik': (720, 1280, 10)}.get(n, (720, 1280, 11)); K.setup_render(360 if t else q_[0], 640 if t else q_[1], samples=10 if t else q_[2]); cy = bpy.context.scene.cycles; cy.max_bounces = 5 if n == "balik" else 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.volume_bounces = 0; cy.transparent_max_bounces = 8; cy.adaptive_threshold = .10; cy.use_light_tree = True; N, fr, ex = globals()[n](); sc = bpy.context.scene; K.camera((0, 0, 1), (0, 1, 1), 34, None); sc.camera.data.sensor_fit = "HORIZONTAL"; sc.view_settings.exposure = ex; K.compositor(bloom=.35); O = P / n; O.mkdir(exist_ok=True)
    for o in sc.objects:
        if o.type == "LIGHT": o.visible_camera = False
    import time
    for i in ([0, N // 4, N // 2, int(N * .72), N - 1] if t else range(int(ar[1]) if len(ar) > 1 else 0, int(ar[2]) if len(ar) > 2 else N)):
        sh_ = .5 if '--tengah' in sys.argv else 0; l, tg, ln = fr((i + sh_) / (N - 1)); sc.camera.location = l; sc.camera.data.lens = ln; K.look_at(sc.camera, tg); bpy.context.view_layer.update(); M = sc.camera.matrix_world; f = sc.render.resolution_x * ln / 36; q = f"{'t' if t else 'h' if sh_ else ''}{i:03d}"
        json.dump(dict(M=[list(r_) for r_ in M], f=f, w=sc.render.resolution_x, h=sc.render.resolution_y), open(O / f"{q}.json", "w")); sc.render.filepath = str(O / f"{q}.png"); t0 = time.time(); bpy.ops.render.render(write_still=True); print("[f]", i, round(time.time() - t0, 1), flush=True)
