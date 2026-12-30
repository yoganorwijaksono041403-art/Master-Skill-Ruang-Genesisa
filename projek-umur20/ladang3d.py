"""Set & animasi 3D Episode 2. python ladang3d.py tumbuh|timbang [n0 n1] [--test]   |   plate: python ladang3d.py plate ladang janji keluarga [--preview]"""
import sets as B, sets_ll as S, sys, math, json, random, numpy as np
from sets import *
from garis import rumah
RSN = 0.7575
def bilah(p, d, l, w, m, lengkung=.35):
    """satu daun: helai melengkung dengan tulang tengah"""
    v, f = [], []; n = 10; d = Vector(d).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); up = s.cross(d)
    for i in range(n + 1):
        u = i / n; c = Vector(p) + d * l * u + up * (-lengkung * l * u * u + .25 * l * u); ww = w * math.sin(math.pi * min(1, u * .96 + .04)) ** .7
        for q in (-1, -.5, 0, .5, 1): v.append(tuple(c + s * ww * q + up * abs(q) * ww * .28))
    for i in range(n):
        for j in range(4): a = i * 5 + j; f.append((a, a + 1, a + 6, a + 5))
    me = bpy.data.meshes.new("daun"); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new("daun", me); bpy.context.scene.collection.objects.link(o)
    for q in me.polygons: q.use_smooth = True
    return o
def kecambah(p, h, m, mb, seed=0):
    r = random.Random(seed); x, y, z = p; q = [bpy.data.curves.new("bt", "CURVE")][0]; q.dimensions = "3D"; q.bevel_depth = .026 * h; q.bevel_resolution = 4; s = q.splines.new("BEZIER"); s.bezier_points.add(1); a = r.uniform(0, 6.28)
    for b, c, rr in zip(s.bezier_points, ((x, y, z - .03), (x + .06 * h * math.cos(a), y + .06 * h * math.sin(a), z + h * .72)), (1.2, .7)): b.co = c; b.handle_left_type = b.handle_right_type = "AUTO"; b.radius = rr
    q.materials.append(mb); o = bpy.data.objects.new("bt", q); bpy.context.scene.collection.objects.link(o); L = [o]; t = (x + .06 * h * math.cos(a), y + .06 * h * math.sin(a), z + h * .70)
    for k in range(2): b = a + math.pi * k + .3; L.append(bilah(t, (math.cos(b), math.sin(b), .55), h * .58, h * .17, m))
    for k in range(2): b = a + math.pi / 2 + math.pi * k; L.append(bilah((t[0], t[1], t[2] + .03 * h), (math.cos(b), math.sin(b), 1.5), h * .30, h * .08, m))
    return L
def induk(obs, p):
    e = bpy.data.objects.new("tumbuh", None); e.location = p; bpy.context.scene.collection.objects.link(e); bpy.context.view_layer.update()
    for o in obs:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    return e
def baru(fn): a = set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in a]
def tanah():
    """guludan: permukaan bergelombang sungguhan + bongkah tanah"""
    rng = np.random.default_rng(2); X = np.linspace(-11, 11, 660); Y = np.concatenate([np.linspace(-9, 5, 420), np.linspace(5.1, 26, 120)]); gx, gy = np.meshgrid(X, Y); z = .085 * np.cos(gx * 2 * np.pi / 1.15) + .02 * np.sin(gy * 1.7 + gx)
    for f, a in ((3.1, .018), (7.3, .012), (15, .007)): ph = rng.uniform(0, 6.28, 4); z += a * (np.sin(gx * f + ph[0] + np.sin(gy * f * .7 + ph[1])) * np.sin(gy * f * 1.1 + ph[2] + np.sin(gx * f * .6 + ph[3])))
    z += rng.normal(0, .004, z.shape); n, m = z.shape; me = bpy.data.meshes.new("tanah"); idx = np.arange(n * m).reshape(n, m); F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); me.from_pydata(np.stack([gx, gy, z], -1).reshape(-1, 3).tolist(), [], F.tolist()); uv = me.uv_layers.new(name="UVMap"); li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); V_ = np.stack([gx, gy], -1).reshape(-1, 2)[li] / 2.2; uv.data.foreach_set("uv", V_.astype(np.float32).ravel())
    for q in me.polygons: q.use_smooth = True
    me.materials.append(K.mat_pbr("tnh", "farm_soil", scale=1, tint=(.62, .42, .30), rough_mult=1.05)); o = bpy.data.objects.new("tanah", me); bpy.context.scene.collection.objects.link(o)
    def zt(x, y): i, j = int(np.argmin(abs(Y - y))), int(np.argmin(abs(X - x))); return float(z[i, j])
    return zt
def suasana(k=1.0):
    K.world_color((.36, .34, .42), .55 * k); K.plane("langit", (3.6, 25, 30 * RSN - 2.2), (60, 60 * RSN), K.mat_image_emit("snj", IM / "senja.jpg", 1.08), rot=(R(90), 0, 0))
    for o in bpy.data.objects:
        if o.name.startswith("langit"): o.visible_shadow = False
    K.light_sun((76, 0, 158), 6.5 * k, (1, .60, .28), 1.0); S.area((-3, -6, 3.5), (0, 1, .6), 4, 330 * k, (1, .90, .80)); S.fog(.0030, (1, .74, .50), (44, 34, 9), (0, 8, 4.4))
def pagar(y=9.5):
    w = K.mat_pbr("pgr", "weathered_brown_planks", scale=1, tint=(.7, .6, .5))
    for i in range(16): K.box("tg", (-9 + i * 1.2, y, .5), (.09, .09, 1.1), w, .008, rot=(0, 0, .1 * (i % 3)))
    for zz in (.45, .85): K.box("pl", (0, y - .05, zz), (18.4, .04, .10), w, .005)
def s_ladang():
    zt = tanah(); suasana(); pagar(); hj, bt = K.mat_basic("hj", (.16, .36, .06), .5), K.mat_basic("bt", (.30, .42, .14), .5); kecambah((0, .25, zt(0, .25)), .17, hj, bt, 1); r = random.Random(4)
    for i in range(26): x, y = r.choice((-3.45, -2.3, -1.15, 1.15, 2.3, 3.45, 0)), r.uniform(1.8, 8); kecambah((x, y, zt(x, y)), r.uniform(.05, .09), hj, bt, i + 5) if r.random() < .55 else None
    S.fit("rusted_spade_01", (-1.62, .9, zt(-1.6, .9) - .10), rz=30, height=1.05); S.fit("wooden_bucket_01", (1.65, 1.3, zt(1.6, 1.3)), height=.34)
GOLD = lambda: K.mat_gold("g", .20)
def panggung_gelap(k=1.0):
    K.world_color((.006, .007, .010), 1); K.plane("fl", (0, 14, 0), (40, 60), K.mat_pbr("mb", "marble_01", scale=.4, tint=(.07, .07, .075), rough_mult=.35), uv_scale=(12, 18)); S.area((0, 17, 7), (0, 8, 3), 8, 70 * k, (.42, .5, .9)); S.area((0, -2.5, 4.5), (0, 2, 0), 2.5, 24 * k, (.55, .64, 1)); S.fog(.016, (.9, .92, 1), (38, 50, 14), (0, 16, 6.9))
def s_janji():
    """'Pertama': dua cincin bertaut di atas tumpuan, sorot hangat"""
    panggung_gelap(); g = GOLD(); pr = K.mat_basic("pr", (.80, .82, .86), .12, 1.0); pd = K.mat_basic("pd", (.018, .018, .02), .22, .3, coat=.6)
    K.box("a", (0, 3.4, .35), (2.6, 1.6, .7), pd, .015); K.box("b", (0, 3.4, .69), (2.62, 1.62, .02), g); K.box("c", (0, 3.4, .95), (1.7, 1.0, .5), pd, .015); K.box("d", (0, 3.4, 1.19), (1.72, 1.02, .02), g)
    for x, m, rz, ry in ((-.31, g, 28, 0), (.31, pr, -38, 0)):
        bpy.ops.mesh.primitive_torus_add(major_radius=.52, minor_radius=.062, major_segments=128, minor_segments=36, location=(x, 3.4, 1.785), rotation=(R(90), 0, R(rz))); bpy.context.object.data.materials.append(m); bpy.ops.object.shade_smooth()
    S.spot((-1.7, .6, 5.0), (0, 3.4, 1.7), 2600, (1, .84, .60), 34, .16); S.spot((4.6, 6.6, 5.6), (0, 3.4, 1.8), 1100, (.70, .80, 1), 40, .2); S.spot((0, 1.2, 5.2), (0, 1.6, 0), 260, (1, .86, .66), 40, .2)
def s_keluarga():
    S.s_ruang(malam=True); S.spot((-.2, .2, 2.85), (0, 2.1, .5), 330, (1, .74, .46), 95, .35, .9); S.area((-2.4, -2.6, 2.5), (.3, 1.6, .8), 1.8, 75, (1, .80, .60)); S.lampshade(1.55, 2.62, 1.52, 38)
    K.cylinder("tgl", (1.55, 2.62, .72), .014, 1.44, K.mat_gold("br2", .35)); K.cylinder("tgb", (1.55, 2.62, .012), .15, .024, K.mat_gold("br2", .35), 48)
B.V["ladang"] = (s_ladang, dict(loc=(-.10, -3.9, 1.22), tgt=(.10, 2.2, 1.02), lens=33, dof=4.2, f=3.2, m=1.9), dict(exp=.45, bloom=.35))
B.V["janji"] = (s_janji, dict(loc=(.15, -3.1, 1.35), tgt=(0, 3.4, 1.55), lens=34, dof=None, m=1.8), dict(exp=1.0, bloom=.4))
B.V["keluarga"] = (s_keluarga, dict(loc=(-.9, -3.9, 1.42), tgt=(.05, 1.6, 1.12), lens=30, dof=4.9, f=2.8, m=1.9), dict(exp=.95, bloom=.35)); S.V.clear(); S.V.update(B.V)
sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(max(0, min(1, (x - a) / (b - a))))
def tulis(s, p, sz, m, rz=0):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.font = bpy.data.fonts.load(str(P.parents[1] / "assets/fonts/Cinzel-Bold-Bersih.ttf")); c.size = sz; c.extrude = sz * .10; c.bevel_depth = sz * .012; c.align_x = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (R(90), 0, rz); c.materials.append(m); return o
# ------------------------------------------------------------------ animasi
def tumbuh():
    N = 48; zt = tanah(); suasana(); pagar(); hj, bt = K.mat_basic("hj", (.16, .36, .06), .5), K.mat_basic("bt", (.30, .42, .14), .5); z0 = zt(0, .25); p0 = (0, .25, z0)
    a = induk(kecambah(p0, .30, hj, bt, 1), p0); b = induk(baru(lambda: S.fit("pachira_aquatica_01", p0, height=1.05)), p0); c = induk(baru(lambda: S.fit("jacaranda_tree", (0, .25, z0 - .05), height=3.7)), p0)
    dg = bpy.context.evaluated_depsgraph_get(); r = random.Random(6); V_ = []
    for o in c.children_recursive:
        if o.type == "MESH" and len(o.data.vertices) > 200: V_ += [o.matrix_world @ v.co for v in r.sample(list(o.data.vertices), 260)]
    V_ = [v for v in V_ if v.z > z0 + 1.5 and v.y < .9]; pil = []
    for v in r.sample(V_, len(V_)):
        if all((v - q).length > .42 for q in pil): pil.append(v)
        if len(pil) >= 26: break
    bh = K.mat_basic("bh", (.86, .24, .03), .28, coat=.5); buah = []
    for v in pil: s = K.sphere("bh", tuple(v + Vector((0, -.10, -.06))), .078, bh, seg=28) or bpy.context.object; o = bpy.context.object if s is None else s; buah.append(o)
    lar = []
    for x in (-3.45, -2.3, -1.15, 1.15, 2.3, 3.45):
        for k in range(7): y = 1.6 + k * 1.05 + r.uniform(-.1, .1); lar.append((y, induk(kecambah((x, y, zt(x, y)), r.uniform(.26, .36), hj, bt, k + int(x * 10)), (x, y, zt(x, y)))))
    S.fit("rusted_spade_01", (-1.62, .9, zt(-1.6, .9) - .10), rz=30, height=1.05)
    def frame(u):      # u 0..1 : proses .04-.22 | kemampuan .26-.44 | kesempatan .50-.68 | perencanaan .74-.92
        a.scale = (max(.02, sm(-.02, .20, u)) * (1 - .85 * sm(.27, .36, u)),) * 3; b.scale = (max(.001, sm(.26, .43, u)) * (1 - .9 * sm(.50, .58, u)),) * 3; q = max(.001, .16 * sm(.49, .54, u) + .84 * sm(.52, .70, u)); c.scale = (q, q, q)
        for i, o in enumerate(buah): s = max(.001, sm(.73 + .004 * i, .82 + .004 * i, u)); o.scale = (s, s, s)
        for y, o in lar: s = max(.001, sm(.72 + .012 * y, .82 + .012 * y, u)); o.scale = (s, s, s)
        a.hide_render = a.scale[0] < .16 and u > .3; b.hide_render = b.scale[0] < .02 or u > .585; c.hide_render = q < .02
        e = sm(.0, .92, u); d = 1.15 + 6.5 * e ** 1.2; return (-.32 - .35 * e, .25 - d, .50 + 1.05 * e), (.05 + .25 * e, .25 + 1.2 * e, .24 + 1.60 * e), 34
    return N, frame, .45
def timbang():
    N = 48; panggung_gelap(); g = GOLD(); pd = K.mat_basic("pd", (.018, .018, .02), .22, .3, coat=.6); K.cylinder("k0", (0, 3.4, .10), .62, .20, pd, 96, bevel=.02); K.cylinder("k1", (0, 3.4, .21), .60, .02, g, 96); K.cylinder("k2", (0, 3.4, 1.42), .055, 2.45, g, 48); K.sphere("k3", (0, 3.4, 2.70), .12, g)
    tx = K.mat_emit('tx', (1, .72, .30), 1.5); A = 1.22; lg = induk(baru(lambda: (K.box("pl", (0, 3.4, 2.62), (2 * A, .07, .09), g, .02), [K.sphere("pj", (s * A, 3.4, 2.62), .065, g) for s in (-1, 1)])), (0, 3.4, 2.62)); pan = []
    for s in (-1, 1):
        def isi(s=s):
            x = s * A
            for k in range(3): t = k * 2.094 + .5; q = Vector((x + .55 * math.cos(t), 3.4 + .55 * math.sin(t), 1.42)); h = Vector((x, 3.4, 2.62)); K.cylinder("rt", (q + h) / 2, .008, (h - q).length, g); o = bpy.context.object; o = [w for w in bpy.data.objects if w.name.startswith("rt")][-1]; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (h - q).to_track_quat("Z", "Y")
            K.cylinder("pn", (x, 3.4, 1.40), .60, .045, g, 96, bevel=.015); K.cylinder("pm", (x, 3.4, 1.424), .55, .006, pd, 96)
            if s < 0:
                S.fit("planter_pot_clay", (x, 3.4, 1.42), height=.26); K.cylinder("tn", (x, 3.4, 1.655), .125, .02, K.mat_pbr("tnh", "farm_soil", scale=3, tint=(.7, .5, .4)), 40); kecambah((x, 3.4, 1.66), .30, K.mat_basic("hj", (.18, .42, .06), .5), K.mat_basic("bt", (.30, .42, .14), .5), 3)
            else: B.grup(lambda: rumah(0, 0, 4), (x - .05, 3.42, 1.42), .33); B.grup(lambda: B.piala(g), (x + .30, 3.02, 1.43), .55); B.grup(lambda: B.uang(g), (x - .28, 3.02, 1.43), .55)
            tulis("2 TAHUN" if s < 0 else "PULUHAN TAHUN", (x, 2.775, 1.17), .20 if s < 0 else .122, tx)
        pan.append((s, induk(baru(isi), (s * A, 3.4, 2.62))))
    for m in bpy.data.materials:
        if m.name.startswith('lit'):
            for nd in m.node_tree.nodes:
                for q in nd.inputs:
                    if 'Strength' in q.name: q.default_value = 2.4
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'POINT': o.data.energy *= .012
    S.area((0, -.6, 1.3), (0, 3.4, 1.2), 1.6, 9, (1, .86, .62)); L1 = S.spot((-2.4, .4, 5.0), (-A, 3.4, 1.6), 1500, (1, .88, .66), 26, .14); L2 = S.spot((2.4, .4, 5.0), (A, 3.4, 1.6), 2000, (1, .84, .60), 26, .14); L1 = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SPOT"]; ps = [(o, o.data.energy) for o in L1]
    def frame(u):      # u: 0 mulai kalimat; bibit menyala .10; piring kanan menyala .44; timbangan jatuh .52-.72
        th = 0.0
        if u > .50: v = (u - .50) / .22; th = 15.5 * (1 - math.exp(-3.4 * v) * math.cos(5.2 * v))
        lg.rotation_euler = (0, R(th), 0)
        for s, o in pan: a = R(th); o.location = (s * A * math.cos(a), 3.4, 2.62 - s * A * math.sin(a))
        for o, e in ps: x = o.location.x; o.data.energy = e * (sm(.02, .10, u) if x < 0 else .04 + .96 * sm(.42, .47, u))
        e = sm(0, 1, u); return (-.45 + .70 * e, -.95 + .35 * e, 1.75 - .10 * e), (-.05 + .10 * e, 3.4, 1.66 - .08 * e), 33
    return N, frame, 1.25
if __name__ == "__main__":
    ar = [a for a in sys.argv[1:] if not a.startswith("--")]; t = "--test" in sys.argv; n = ar[0]
    if n == "plate":
        for v in ar[1:]:
            try: S.render(v, "--preview" in sys.argv)
            except Exception: import traceback; traceback.print_exc()
        sys.exit()
    random.seed(7); K.reset(); K.setup_render(360 if t else 720, 640 if t else 1280, samples=10 if t else 11); cy = bpy.context.scene.cycles; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.volume_bounces = 0; cy.adaptive_threshold = .08; bpy.context.scene.render.use_persistent_data = n == "timbang"; N, fr, ex = globals()[n](); sc = bpy.context.scene; K.camera((0, 0, 1), (0, 1, 1), 34, None); sc.camera.data.sensor_fit = "HORIZONTAL"; sc.view_settings.exposure = ex; K.compositor(bloom=.35); O = P / n; O.mkdir(exist_ok=True)
    for o in sc.objects:
        if o.type == "LIGHT": o.visible_camera = False
    import time
    for i in ([2, 12, 22, 34, 47] if t else range(int(ar[1]) if len(ar) > 1 else 0, int(ar[2]) if len(ar) > 2 else N)):
        l, tg, ln = fr(i / (N - 1)); sc.camera.location = l; sc.camera.data.lens = ln; K.look_at(sc.camera, tg); bpy.context.view_layer.update(); M = sc.camera.matrix_world; f = sc.render.resolution_x * ln / 36; q = f"{'t' if t else ''}{i:03d}"
        json.dump(dict(M=[list(r_) for r_ in M], f=f, w=sc.render.resolution_x, h=sc.render.resolution_y), open(O / f"{q}.json", "w")); sc.render.filepath = str(O / f"{q}.png"); t0 = time.time(); bpy.ops.render.render(write_still=True); print("[f]", i, round(time.time() - t0, 1), flush=True)
