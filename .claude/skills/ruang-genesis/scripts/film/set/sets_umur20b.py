"""Set film dari Umur 20-an Episode 2-3: ladang senja, ruang keluarga, cincin janji, lintasan lari (terang dan kosong), podium, papan daftar periksa."""
import sets_umur20 as B, sets_ll as S, sys, math, random, numpy as np
from sets_umur20 import *
from garis import rumah
import jalur
RSN = 0.7575
V = {}
def _senja():
    """langit senja buatan sendiri (gradasi + awan tipis), tanpa foto pihak lain"""
    import cv2; p = jalur.RG / "assets/cache/senja.png"; p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        h, w = 900, 1600; y = np.linspace(0, 1, h); C = np.array([[.20, .26, .44], [.52, .42, .48], [.93, .60, .38], [1.0, .80, .52]]); g = np.stack([np.interp(y, [0, .42, .74, 1], C[:, c]) for c in range(3)], 1)[:, None].repeat(w, 1); r = np.random.default_rng(3); n = sum(cv2.resize(r.random((3 * 2 ** k, 4 * 2 ** k)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) / 1.7 ** k for k in range(6)); n = (n - n.min()) / (n.max() - n.min()); m = np.clip((n - .52) / .3, 0, 1)[..., None] * .5 * np.interp(y, [0, .3, .9, 1], [.3, 1, .8, .2])[:, None, None]
        cv2.imwrite(str(p), (np.clip(g * (1 - m) + np.array([1.0, .74, .58]) * m, 0, 1) * 255)[..., ::-1].astype(np.uint8))
    return p
LN_ = 1.22
def emisi(n, c, s): return K.mat_emit(n, c, s)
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
    K.world_color((.36, .34, .42), .55 * k); K.plane("langit", (3.6, 25, 30 * RSN - 2.2), (60, 60 * RSN), K.mat_image_emit("snj", _senja(), 1.08), rot=(R(90), 0, 0))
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
def tulis(s, p, sz, m, rz=0):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.font = bpy.data.fonts.load(str(Path(__file__).resolve().parents[6] / "assets/fonts/Cinzel-Bold-Bersih.ttf")); c.size = sz; c.extrude = sz * .10; c.bevel_depth = sz * .012; c.align_x = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (R(90), 0, rz); c.materials.append(m); return o
# ------------------------------------------------------------------ animasi
V["ladang"] = (s_ladang, dict(loc=(-.10, -3.9, 1.22), tgt=(.10, 2.2, 1.02), lens=33, dof=4.2, f=3.2, m=1.9), dict(exp=.45, bloom=.35))
V["janji"] = (s_janji, dict(loc=(.15, -3.1, 1.35), tgt=(0, 3.4, 1.55), lens=34, dof=None, m=1.8), dict(exp=1.0, bloom=.4))
V["keluarga"] = (s_keluarga, dict(loc=(-.9, -3.9, 1.42), tgt=(.05, 1.6, 1.12), lens=30, dof=4.9, f=2.8, m=1.9), dict(exp=.95, bloom=.35))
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
V["start"] = (s_start, dict(loc=(.75, -4.6, 1.55), tgt=(.55, 14, 1.35), lens=32, dof=6.0, f=5.6, m=1.9), dict(exp=.35, bloom=.45))
V["kosong"] = (lambda: s_start(True), dict(loc=(.10, 8.2, 1.30), tgt=(.64, 1.4, 1.35), lens=33, dof=6.8, f=4.0, m=1.9), dict(exp=.75, bloom=.40))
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
V["podium"] = (s_podium, dict(loc=(.10, -1.6, 1.45), tgt=(0, 3.4, 1.42), lens=34, dof=None, m=1.8), dict(exp=1.0, bloom=.4))
for k_ in range(6): V[f"cek{k_}"] = ((lambda k: lambda: s_cek(k))(k_), dict(loc=(.10, -3.2, 1.55), tgt=(0, 6.5, 2.35), lens=36, dof=None, m=1.8), dict(exp=1.0, bloom=.35))
