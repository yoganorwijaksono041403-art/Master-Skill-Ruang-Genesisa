"""Set film 'Umur 20-an': kafe malam. python sets.py <view|all> [--preview]"""
import sets_ll as S, sys, argparse, random, math
from sets_ll import *
IM = P / "img"
CUP_G = True
GOLDM = lambda: K.mat_gold("gm", .3)
def pendant(x, y, z=2.05, e=48):
    K.cylinder("cd", (x, y, (z + 3.2) / 2), .006, 3.2 - z, K.mat_basic("k", (.02,) * 3)); K.cylinder("sh", (x, y, z), .15, .2, K.mat_basic("shd", (.025, .024, .022), .35, .6), 48); K.cylinder("shg", (x, y, z - .101), .146, .006, GOLDM(), 48); K.sphere("bl", (x, y, z - .12), .05, K.mat_emit("be", (1, .66, .34), 34), seg=24); K.light_spot("ps", (x, y, z - .1), (x, y, 0), e * 5, (1, .69, .4), 105, .8, .06); K.light_point("pp", (x, y, z - .16), e * .45, (1, .68, .4), .06)
def cup(x, y, z=.76, coffee=True, s=1.0):
    w = K.mat_basic("cw", (.86, .84, .8), .22, coat=.5); K.cylinder("sc", (x, y, z + .006), .075 * s, .012, w, 48, bevel=.003); K.cylinder("cu", (x, y, z + .05 * s), .042 * s, .075 * s, w, 48, bevel=.004); K.cylinder("cf", (x, y, z + .0885 * s), .037 * s, .002, K.mat_basic("cof", (.035, .014, .006), .08, coat=1), 48)
    bpy.ops.mesh.primitive_torus_add(major_radius=.022 * s, minor_radius=.006 * s, location=(x + .05 * s, y, z + .052 * s), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(w)
def meja(x, y, r=.42):
    K.cylinder("tt", (x, y, .745), r, .035, K.mat_pbr("tw", "european_walnut_veneer_04", scale=1.2, tint=(.62, .46, .34), rough_mult=.45), 96, bevel=.008); K.cylinder("tr", (x, y, .725), r + .003, .02, GOLDM(), 96); K.cylinder("tp", (x, y, .37), .035, .72, K.mat_basic("bk", (.02,) * 3, .3, .8)); K.cylinder("tb", (x, y, .015), .24, .03, K.mat_basic("bk", (.02,) * 3, .3, .8), 64, bevel=.008)
def kursi(x, y, rz): fit("dining_chair_02", (x, y, 0), rz=rz, height=.88)
def s_kafe(buka=None):
    random.seed(4); K.world_color((.012, .014, .02), .7); W, D0, D1, H = 9.0, -5.2, 4.4, 3.2; cy, L = (D0 + D1) / 2, D1 - D0
    K.box("floor", (0, cy, -.05), (W, L, .1), K.mat_pbr("fl", "herringbone_parquet", scale=.9, tint=(.34, .27, .22), rough_mult=.8)); K.box("ceil", (0, cy, H + .05), (W, L, .1), K.mat_basic("ce", (.035, .034, .034), .8))
    dk = K.mat_pbr("dw", "dark_paneled_wood" if False else "painted_plaster_wall", scale=.7, tint=(.13, .135, .13), bump=.5); br = K.mat_pbr("br", "brick_wall_006" if False else "red_brick_03", scale=.7, tint=(.30, .24, .21)); bk = K.mat_basic("blk", (.018, .018, .02), .35, .6)
    K.box("left", (-W / 2 - .06, cy, H / 2), (.12, L, H), dk); K.box("right", (W / 2 + .06, cy, H / 2), (.12, L, H), br)
    # dinding kaca ke jalan
    x0, x1 = -4.5, 1.35; K.box("sill", ((x0 + x1) / 2, D1, .22), (x1 - x0, .16, .44), bk); K.box("head", ((x0 + x1) / 2, D1, 2.98), (x1 - x0, .16, .5), bk); K.box("bw", (2.95, D1 + .02, H / 2), (3.2, .16, H), br)
    for k in range(5): xx = x0 + (x1 - x0) * k / 4; K.box("mu", (xx, D1, 1.6), (.07, .12, 3.2), bk)
    K.box("mh", ((x0 + x1) / 2, D1, 2.2), (x1 - x0, .08, .045), bk)
    gl = K.mat_basic("gls", (.5, .6, .7), .02, 0, alpha=.07, coat=1); K.box("glass", ((x0 + x1) / 2, D1, 1.6), (x1 - x0, .012, 2.6), gl)
    K.plane("night", (-1.6, 11.5, 2.7), (22, 8.2), K.mat_image_emit("nt", IM / "malam.png", 1.0), rot=(R(90), 0, 0)); K.plane("road", (-1.6, 8, -.02), (22, 7), K.mat_basic("rd", (.02, .022, .026), .12, 0, coat=1)); K.light_area("st", (-3.4, 6.2, 3.2), 1.2, 240, (1, .62, .32), rot=(R(-60), 0, 0)); K.light_area("st2", (.2, 6.5, 3.2), 1.4, 130, (.5, .66, 1), rot=(R(-62), 0, 0))
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT": o.visible_glossy = False
    # bar
    K.box("bar", (3.1, 2.35, .53), (2.6, .62, 1.06), K.mat_pbr("bar", "dark_wooden_planks", scale=1, tint=(.42, .34, .28)), .015); K.box("bart", (3.05, 2.33, 1.08), (2.8, .76, .05), K.mat_pbr("mar", "marble_01", scale=.8, tint=(.16, .15, .15), rough_mult=.4), .012); K.box("barg", (3.05, 1.945, 1.045), (2.8, .012, .02), GOLDM())
    st = K.mat_basic("ste", (.62, .62, .64), .2, 1); K.box("esp", (3.35, 2.4, 1.32), (.72, .42, .42), st, .03); K.box("espt", (3.35, 2.4, 1.56), (.76, .46, .05), GOLDM(), .01); K.box("espf", (3.35, 2.18, 1.3), (.6, .03, .16), bk, .01)
    for x in (3.18, 3.5): K.cylinder("grp", (x, 2.15, 1.27), .035, .08, st); K.cylinder("hnd", (x, 2.06, 1.24), .013, .16, bk, rot=(R(80), 0, 0))
    fit("CashRegister_01", (2.25, 2.42, 1.1), rz=180, height=.30); K.box("edc", (2.14, 2.06, 1.135), (.085, .17, .03), bk, .008, rot=(R(18), 0, 0)); K.box("edcs", (2.14, 2.085, 1.158), (.06, .06, .004), K.mat_emit("edce", (.45, .75, 1), 1.6), rot=(R(18), 0, 0)); cup(2.75, 2.15, 1.1); cup(2.92, 2.2, 1.1)
    for z in (1.62, 2.1):
        K.box("sf", (3.1, 4.18, z), (2.6, .26, .035), K.mat_pbr("sfw", "dark_wooden_planks", scale=1, tint=(.6, .45, .34)))
        for i in range(10): fit(("jug_01", "brass_pot_01", "ceramic_vase_02", "brass_vase_01", "ceramic_pot")[(i * 3 + int(z * 7)) % 5], (1.95 + i * .255, 4.17, z + .02), rz=i * 50, height=.16 + .05 * (i % 3))
        K.light_area("sfl", (3.1, 4.02, z + .4), .06, 9, (1, .7, .4), size_y=None)
    K.box("tvb", (1.95, 4.24, 2.72), (.98, .06, .58), bk, .012); K.plane("tv", (1.95, 4.2, 2.72), (.92, .52), K.mat_image_emit("tvm", IM / "tv.png", 1.4), rot=(R(90), 0, 0)); K.plane("menu", (4.42, .6, 1.8), (.9, 1.2), K.mat_image_emit("mn", IM / "menu.png", .35), rot=(R(90), 0, R(-90)))
    # meja utama & lainnya
    meja(-.6, 1.6); kursi(-1.32, 1.72, 90); kursi(.12, 1.72, -90); (cup(-.82, 1.46) if CUP_G else None); cup(-.33, 1.72); pendant(-.6, 1.65, 2.12, 62)
    meja(-3.2, 2.7, .36); kursi(-3.85, 2.8, 90); kursi(-2.55, 2.8, -90); cup(-3.1, 2.6); pendant(-3.2, 2.7, 2.1, 34)
    meja(1.15, 3.2, .34); kursi(.6, 3.25, 90); cup(1.1, 3.1); pendant(1.15, 3.2, 2.12, 26); meja(2.6, -.6, .4); kursi(3.3, -.5, -90); pendant(2.6, -.6, 2.1, 34)
    for x in (2.45, 3.1, 3.75): pendant(x, 2.2, 2.25, 26)
    fit("potted_plant_04", (-4.05, 3.85, 0), height=1.3); fit("potted_plant_01", (1.0, 4.0, 0), height=.8)
    detail_meja(); (ponsel_meja() if HP_MEJA else None)
    area((-1.8, -2.6, 2.6), (-.6, 1.6, 1.0), 1.4, 42, (1, .8, .6)); fog(.010, (1, .86, .7), (8.8, 9.4, 3.1), (0, cy, 1.6))
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT": o.visible_glossy = False
def teks(t, loc, size, mat, rot=(90, 0, 0), ex=.02, font="Cinzel-Bold-Bersih.ttf"):
    c = bpy.data.curves.new("t", "FONT"); c.body = t; c.font = bpy.data.fonts.load(str(P.parents[1] / "assets/fonts" / font)); c.size = size; c.extrude = ex; c.bevel_depth = .006; c.align_x = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.data.materials.append(mat); return o
def s_luar():
    """tampak depan kafe dari jalan basah, 21.00"""
    random.seed(6); K.world_color((.010, .013, .022), 1); bk = K.mat_basic("blk", (.016, .016, .018), .35, .5); br = K.mat_pbr("br", "red_brick_03", scale=.7, tint=(.30, .25, .22)); dk = K.mat_pbr("dw", "painted_plaster_wall", scale=.7, tint=(.20, .17, .14), bump=.5)
    K.box("road", (0, -8, -.12), (40, 13.4, .1), K.mat_pbr("as", "asphalt_02", scale=.35, tint=(.16, .17, .19), rough_mult=.32)); K.box("walk", (0, -.75, -.03), (40, 1.7, .16), K.mat_pbr("wk", "concrete_wall_006", scale=.6, tint=(.26, .26, .27), rough_mult=.4), .02)
    # fasad: kaca x -3.4..1.0, pintu 1.35..2.35
    K.box("w1", (-7.2, .15, 3.6), (7.6, .3, 7.2), br); K.box("w2", (6.2, .15, 3.6), (7.4, .3, 7.2), br); K.box("wt", (-.45, .15, 5.1), (5.9, .3, 4.2), br); K.box("sl", (-1.2, .12, .25), (4.4, .3, .5), bk)
    for x in (-3.4, -1.93, -.46, 1.05, 2.45): K.box("mu", (x, .08, 1.5), (.08, .14, 3.0), bk)
    K.box("tr", (-.45, .08, 2.45), (5.9, .1, .07), bk); K.box("hd", (-.45, .06, 2.98), (6.1, .3, .14), bk); K.box("aw", (-.45, -.55, 3.12), (6.3, 1.3, .06), bk, rot=(R(10), 0, 0)); K.box("awg", (-.45, -1.19, 3.0), (6.3, .02, .05), GOLDM())
    gl = K.mat_basic("gls", (.6, .6, .6), .02, 0, alpha=.06, coat=1); K.box("glass", (-1.2, .1, 1.5), (4.3, .012, 2.9), gl); K.box("dg", (1.75, .1, 1.35), (1.2, .012, 2.6), gl)
    for a, b, c in ((1.24, 1.35, 2.5), (2.28, 1.35, 2.5)): K.box("df", (a, .04, b), (.08, .07, c), bk)
    K.box("dfb", (1.76, .04, .14), (1.05, .07, .22), bk); K.cylinder("hdl", (1.42, -.05, 1.15), .016, .5, GOLDM())
    # interior
    K.box("ifl", (0, 3.6, -.02), (9, 7, .1), K.mat_pbr("fl", "herringbone_parquet", scale=.9, tint=(.42, .33, .26), rough_mult=.7)); K.box("ib", (0, 7, 1.7), (9, .1, 3.5), dk); K.box("il", (-4.4, 3.6, 1.7), (.1, 7, 3.5), dk); K.box("ir", (4.4, 3.6, 1.7), (.1, 7, 3.5), dk); K.box("ic", (0, 3.6, 3.3), (9, 7, .1), bk)
    for x, y in ((-2.7, 1.5), (-.7, 1.7), (-1.9, 3.7)): meja(x, y, .38); kursi(x - .7, y, 90); kursi(x + .7, y, -90); pendant(x, y, 2.15, 150)
    K.box("bar", (2.2, 5.4, .53), (2.8, .6, 1.06), K.mat_pbr("bar", "dark_wooden_planks", scale=1, tint=(.42, .34, .28)), .015); [pendant(x, 5.2, 2.2, 40) for x in (1.3, 2.2, 3.1)]
    for z in (1.6, 2.1):
        K.box("sf", (1.6, 6.85, z), (4.4, .26, .035), K.mat_pbr("sfw", "dark_wooden_planks", scale=1, tint=(.6, .45, .34)))
        for i in range(14): fit(("jug_01", "brass_pot_01", "ceramic_vase_02", "ceramic_pot")[(i * 3) % 4], (-.4 + i * .3, 6.85, z + .02), rz=i * 50, height=.18)
    area((-.6, 3.4, 3.1), (-.6, 3.4, 0), 3, 330, (1, .74, .48)); area((-.6, .4, 2.7), (-.6, -3.5, 0), 3.6, 60, (1, .68, .38))
    ne = K.mat_emit("neo", (1, .60, .22), 16); K.box("sb", (-.45, -.06, 3.85), (3.5, .08, .95), bk, .02); teks("KAFE", (-.45, -.13, 3.58), .78, ne); area((-.45, -.8, 3.85), (-.45, -4, 0), 1.8, 50, (1, .6, .28))
    fit("street_lamp_01", (-3.9, -1.35, .05), height=4.6); spot((-3.7, -1.5, 4.3), (-3.2, -2.6, 0), 520, (1, .72, .42), 80, .15); fit("potted_plant_01", (2.85, -.35, .05), height=.95); fit("potted_plant_04", (-3.75, -.3, .05), height=1.1); fit("covered_car", (-6.4, -3.4, -.07), rz=90, size=4.2)
    area((7, -9, 6), (0, -2, 0), 5, 160, (.45, .58, 1)); fog(.006, (.8, .86, 1), (30, 12.5, 8), (0, -6.4, 3.9))
def piala(m):
    K.cylinder("p0", (0, 0, .05), .20, .10, K.mat_basic("bp", (.02,) * 3, .25, .4), 64, bevel=.01); K.cylinder("p1", (0, 0, .13), .13, .05, m, 64, bevel=.01); K.cylinder("p2", (0, 0, .25), .028, .22, m, 32); K.sphere("p3", (0, 0, .29), .05, m)
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=.07, radius2=.22, depth=.36, location=(0, 0, .53)); bpy.context.object.data.materials.append(m); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=.215, minor_radius=.016, location=(0, 0, .71)); bpy.context.object.data.materials.append(m)
    for s in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.11, minor_radius=.016, location=(s * .22, 0, .54), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(m)
def grup(fn, loc, sc=1.0, rz=0):
    a = set(bpy.data.objects); fn(); n = [o for o in bpy.data.objects if o not in a]; e = bpy.data.objects.new("grp", None); bpy.context.scene.collection.objects.link(e); bpy.context.view_layer.update()
    for o in n:
        if o.parent is None: o.parent = e
    e.location = loc; e.scale = (sc,) * 3; e.rotation_euler = (0, 0, R(rz)); return n
TT = [(-1.0, 2.6, .60), (1.15, 4.2, 1.35), (-1.35, 6.2, 2.9), (1.45, 8.3, 4.75), (-.35, 10.8, 6.7)]
def uang(m):
    r = random.Random(2); nt = K.mat_basic("nt", (.42, .16, .15), .7); bd = K.mat_basic("bd", (.85, .8, .68), .6)
    for i in range(5):
        for j in range(3 - i // 2): K.box("nb", (-.3 + j * .36 + (i % 2) * .1, r.uniform(-.03, .03), .05 + i * .095), (.33, .17, .088), nt, .004, rot=(0, 0, r.uniform(-.12, .12))); K.box("bb", (-.3 + j * .36 + (i % 2) * .1, 0, .05 + i * .095), (.06, .20, .09), bd)
    for q, h in ((-.62, 9), (.62, 13), (.80, 6)): [K.cylinder("cn", (q + r.uniform(-.008, .008), -.05 + r.uniform(-.008, .008), .015 + k * .028), .085, .024, m, 40, bevel=.003) for k in range(h)]
def cincin(m):
    bpy.ops.mesh.primitive_torus_add(major_radius=.42, minor_radius=.05, major_segments=96, minor_segments=32, location=(0, 0, .47), rotation=(R(90), 0, R(18))); bpy.context.object.data.materials.append(m); bpy.ops.object.shade_smooth()
    dm = K.mat_basic("dm", (.95, .97, 1), .02, .15, coat=1); bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=.02, radius2=.17, depth=.15, location=(0, 0, .97)); bpy.context.object.data.materials.append(dm); bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=.17, radius2=.10, depth=.06, location=(0, 0, 1.075)); bpy.context.object.data.materials.append(dm)
def prof(pts, w, m, bev=.05, seg=5):
    me = bpy.data.meshes.new("pf"); n = len(pts); v = [(x, -w / 2, z) for x, z in pts] + [(x, w / 2, z) for x, z in pts]; me.from_pydata(v, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); me.update(); o = bpy.data.objects.new("pf", me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m)
    b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = R(24); o.modifiers.new("n", "WEIGHTED_NORMAL"); [setattr(p, "use_smooth", True) for p in me.polygons]; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False); return o
def mobil(cat=(.30, .02, .025), putar=0.0, lampu=False):
    """sedan tanpa merek: bodi loft + subdivisi, lengkung roda, kaca tembus, interior, velg 5 palang (putar = radian)"""
    pn = K.mat_basic("cr", cat, .24, .45, coat=1); gs = K.mat_basic("cg", (.03, .035, .04), .03, .1, coat=1, alpha=.42); tr = K.mat_basic("ct", (.012,) * 3, .82); rm = K.mat_basic("cm", (.55, .56, .58), .25, 1); dk = K.mat_basic("cd", (.02,) * 3, .55); ch = K.mat_basic("cc", (.7, .7, .72), .12, 1)
    ST = [(-1.12, .27, .47, .475, .33, .27), (-1.06, .20, .545, .56, .405, .35), (-.84, .17, .575, .595, .43, .36), (-.70, .17, .58, .62, .432, .355), (-.42, .17, .578, .845, .433, .295), (-.08, .17, .572, .885, .434, .30), (.20, .17, .565, .85, .433, .298), (.58, .17, .55, .575, .43, .35), (.86, .17, .515, .53, .422, .34), (1.03, .19, .45, .46, .395, .31), (1.11, .25, .37, .375, .33, .25)]
    V_, F_, M_ = [], [], []
    for x, zb, bl, rf, yb, yr in ST:
        h = [(0, zb), (yb * .90, zb), (yb, zb + .33 * (bl - zb)), (yb * .985, bl - .035), (yb * .93, bl), (yr, max(bl + .004, rf - .028)), (yr * .62, max(bl + .008, rf)), (0, max(bl + .012, rf + .008))]; V_ += [(x, y, z) for y, z in h] + [(x, -y, z) for y, z in h[1:-1][::-1]]
    n = 14
    for a in range(len(ST) - 1):
        for k in range(n):
            F_.append((a * n + k, (a + 1) * n + k, (a + 1) * n + (k + 1) % n, a * n + (k + 1) % n)); side = k in (4, 9); top = k in (5, 6, 7, 8); M_.append(1 if (side and 3 <= a <= 6) or (top and a in (3, 6)) else 0)
    F_ += [tuple(range(n)), tuple(range((len(ST) - 1) * n + n - 1, (len(ST) - 1) * n - 1, -1))]; M_ += [0, 0]
    me = bpy.data.meshes.new("bodi"); me.from_pydata(V_, [], F_); me.update(); o = bpy.data.objects.new("bodi", me); bpy.context.scene.collection.objects.link(o); [o.data.materials.append(m) for m in (pn, gs, dk)]
    for p, m in zip(me.polygons, M_): p.material_index = m; p.use_smooth = True
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); sb = o.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 3; bpy.ops.object.modifier_apply(modifier="s")
    for x in (-.69, .69):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.228, depth=1.2, location=(x, 0, .19), rotation=(R(90), 0, 0)); c = bpy.context.object; c.data.materials.append(dk); bpy.context.view_layer.objects.active = o; b = o.modifiers.new("b", "BOOLEAN"); b.object = c; b.operation = "DIFFERENCE"; b.solver = "EXACT"; bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(c, do_unlink=True)
    o.select_set(False); K.box("lantai", (0, 0, .24), (1.9, .60, .10), dk, .02); K.box("jok", (-.35, 0, .50), (.16, .56, .34), dk, .04); K.box("jok2", (.05, 0, .50), (.12, .52, .34), dk, .04); K.box("dash", (.38, 0, .54), (.16, .60, .08), dk, .03)
    for x in (-.69, .69):
        for s_ in (-1, 1):
            y = s_ * .375; K.cylinder("ban", (x, y, .19), .19, .125, tr, 64, rot=(R(90), 0, 0), bevel=.022); K.cylinder("vl", (x, y + s_ * .052, .19), .128, .03, dk, 48, rot=(R(90), 0, 0), bevel=.006); bpy.ops.mesh.primitive_torus_add(major_radius=.126, minor_radius=.009, major_segments=64, location=(x, y + s_ * .066, .19), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(rm)
            for q in range(5): a = q * 2 * math.pi / 5 + putar; K.box("pl", (x + math.cos(a) * .066, y + s_ * .066, .19 + math.sin(a) * .066), (.118, .016, .026), rm, .006, rot=(0, -a, 0))
            K.cylinder("hb", (x, y + s_ * .072, .19), .024, .014, ch, 24, rot=(R(90), 0, 0))
    hl = K.mat_emit("hl", (1, .90, .72), 26 if lampu else 1.2); tl = K.mat_emit("tl", (1, .04, .03), 8 if lampu else .5)
    for s_ in (-1, 1):
        K.box("hl", (1.055, s_ * .255, .395), (.07, .15, .045), hl, .018, rot=(0, R(12), s_ * R(-16))); K.box("tl", (-1.085, s_ * .27, .455), (.05, .17, .055), tl, .015, rot=(0, 0, s_ * R(14))); K.box("sp", (.42, s_ * .475, .60), (.09, .09, .055), pn, .02); K.box("gg", (-.02, s_ * .437, .495), (.10, .014, .016), ch, .005); K.box("gg2", (-.44, s_ * .437, .50), (.10, .014, .016), ch, .005); K.box("sl", (0, s_ * .425, .195), (1.0, .02, .05), dk, .008)
        K.box("pB", (-.10, s_ * .355, .725), (.035, .02, .25), dk, .004, rot=(s_ * R(23), 0, 0))
        for xs in (.33, -.12, -.52): K.box("cel", (xs, s_ * .4345, .385), (.005, .006, .33), dk)
    K.box("gril", (1.10, 0, .315), (.03, .34, .055), dk, .01); K.box("bmp", (1.075, 0, .235), (.07, .62, .045), dk, .015); K.box("plat", (-1.115, 0, .365), (.012, .20, .06), K.mat_basic("plt", (.75, .75, .72), .5), .004); K.box("bmb", (-1.08, 0, .255), (.07, .62, .05), dk, .015)
def jari3d(c, d, up, m, sc=1.0, tekuk=.9):
    """satu jari: tiga ruas kapsul melengkung dari titik c ke arah d, menekuk ke arah up"""
    p = Vector(c); d = Vector(d).normalized(); up = Vector(up).normalized()
    for k, (ln, r) in enumerate(((.026, .0138), (.020, .0130), (.014, .0120))):
        q = p + d * ln * sc; v = q - p; K.sphere("jr", p, r * sc, m, seg=20); o = K.cylinder("js", (p + q) / 2, r * sc, v.length, m, 20) or bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = v.to_track_quat("Z", "Y"); K.sphere("jr", q, r * sc, m, seg=20); p = q; d = (d * math.cos(tekuk) + up * math.sin(tekuk)).normalized(); up = (up - d * up.dot(d)).normalized()
def detail_meja():
    """bekas kehidupan: serbet, tempat gula, menu kecil, remah, bercak kopi, mantel di gantungan"""
    kr = K.mat_basic("krt", (.78, .75, .68), .85); kc = K.mat_basic("kcg", (.8, .82, .84), .04, 0, alpha=.25, coat=1); mt = K.mat_basic("mtl", (.6, .6, .62), .22, 1); rnd = random.Random(12)
    for x, y in ((-.60, 1.93), (-3.2, 2.93), (1.2, 3.42)):
        K.cylinder("gl", (x + .07, y, .80), .024, .075, kc, 32); K.cylinder("gi", (x + .07, y, .785), .021, .045, K.mat_basic("gula", (.85, .82, .76), .9), 24); K.cylinder("gt", (x + .07, y, .843), .025, .014, mt, 32); K.box("sb", (x - .05, y, .785), (.085, .05, .045), mt, .006); K.box("sk", (x - .05, y, .80), (.075, .038, .05), kr)
    for q in range(14): K.box("rm", (rnd.uniform(-.75, -.30), rnd.uniform(1.42, 1.80), .7645), (rnd.uniform(.002, .005), rnd.uniform(.002, .004), .002), K.mat_basic("rmh", (.45, .30, .16), .9), rot=(0, 0, rnd.uniform(0, 3)))
    K.plane("lp", (-.42, 1.80, .7635), (.13, .13), kr, rot=(0, 0, R(24)))
    bpy.ops.mesh.primitive_torus_add(major_radius=.040, minor_radius=.0016, location=(-.50, 1.47, .7632)); bpy.context.object.data.materials.append(K.mat_basic("bck", (.10, .045, .018), .35)); bpy.context.object.scale = (1, 1, .25)
    K.box("tip", (2.52, 2.12, 1.15), (.09, .09, .09), kc, .006); K.box("tipk", (2.52, 2.12, 1.125), (.06, .05, .03), K.mat_basic("uk", (.55, .22, .20), .8), rot=(0, 0, R(20))); K.box("cat", (2.72, 2.07, 1.145), (.11, .012, .08), K.mat_basic("ktl", (.03, .03, .03), .7), .003, rot=(R(-14), 0, R(-8)))
    for k in range(3): K.cylinder("gk", (2.95 + k * .085, 2.02, 1.112 + .001 * k), .036, .008, K.mat_basic("cw", (.86, .84, .8), .22, coat=.5), 32)
def ponsel_meja(): K.box("hpm", (-.47, 1.60, .768), (.072, .150, .0085), K.mat_basic("hpk", (.02, .02, .023), .12, .7, coat=1), .004, rot=(0, 0, R(28)))
HP_MEJA = True
def s_tuntutan(k):
    import garis as G; random.seed(3); K.world_color((.006, .007, .010), 1 if k == 0 else 0); g = K.mat_gold("g", .20)
    K.plane("fl", (0, 14, 0), (40, 60), K.mat_pbr("mb", "marble_01", scale=.4, tint=(.07, .07, .075), rough_mult=.35), uv_scale=(12, 18)); pd = K.mat_basic("pd", (.018, .018, .02), .22, .3, coat=.6)
    for i, (x, y, z) in enumerate(TT): K.box("pl", (x, y, z / 2), (1.25 + .32 * i, 1.0 + .30 * i, z), pd, .015); K.box("pg", (x, y, z - .05), (1.26 + .32 * i, 1.01 + .30 * i, .02), g)
    grup(lambda: piala(g), TT[0], 1.35); grup(lambda: G.rumah(0, 0, 4), TT[1], .54); grup(mobil, TT[2], .98, rz=-52); grup(lambda: uang(g), TT[3], 1.5); grup(lambda: cincin(g), TT[4], 1.9)
    for o in list(bpy.data.objects):
        if o.type == "LIGHT": o.data.energy = o.data.energy * .10 if k == 2 else 0
    if k != 2:
        for n in ("lit",):
            m = bpy.data.materials.get(n)
            if m:
                for nd in m.node_tree.nodes:
                    for s_ in getattr(nd, "inputs", []):
                        if "Strength" in s_.name: s_.default_value = 0
    if k == 0: area((0, -2.5, 4.5), (0, 2, 0), 2.5, 26, (.55, .64, 1)); spot((-1.4, -1.6, 3.8), (0, .9, .9), 170, (1, .84, .62), 42, .15); area((0, 17, 7), (0, 8, 3), 8, 70, (.42, .5, .9))
    else:
        x, y, z = TT[k - 1]; e = (300, 520, 1300, 1500, 2200)[k - 1]; spot((x * .55, y - 2.0, z + 3.4), (x, y, z + .35), e, (1, .86, .62), 40, .14); spot((x + (1.6 if x <= 0 else -1.6), y + 1.6, z + 2.0), (x, y, z + .4), e * .10, (.62, .74, 1), 46, .2)
    fog(.016, (.9, .92, 1), (38, 50, 14), (0, 16, 6.9))
def s_hp_():
    """POV: ponsel di tangan Riki di atas meja"""
    a = R(52); bk = K.mat_basic("hpk", (.02, .02, .023), .18, .7, coat=1); c = Vector((-.30, 1.34, .93)); rt = (a, 0, 0)
    K.box("hp", c, (.150, .310, .016), bk, .007, rot=rt); n = Vector((0, -math.sin(a), math.cos(a))); K.plane("scr", c + n * .0085, (.138, .294), K.mat_emit("sc", (.62, .72, .9), .55), rot=rt)
    bl = K.mat_basic("hnd", (.012, .012, .013), .38, coat=.3); sl = K.mat_basic("slv", (.105, .165, .235), .85)
    for s in (-1, 1):
        q = c + Vector((s * .092, -.022, -.060)); K.sphere("h", q, .040, bl); fw = Vector((0, math.cos(a), math.sin(a)))
        for k in range(4): jari3d(q + fw * (.004 + .021 * k) + Vector((-s * .012, .012, -.012)), Vector((-s * .30, .10, -.25)) + fw * .12, Vector((-s, 0, 0)), bl, .80, .75)       # empat jari di balik ponsel, ujungnya muncul di tepi
        jari3d(q + Vector((-s * .010, -.004, .026)) + fw * .012, Vector((-s * .55, 0, .10)) + fw * .8, Vector((-s * .6, 0, 0)), bl, 1.12, .35); e = q + Vector((s * .12, -.33, -.07)); d = e - q; o = K.cylinder("arm", (q + e) / 2, .029, d.length, bl); o = o or bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
        if s < 0:                                                    # jam tangan Riki: tali baja, muka jam menghadap pemakai
            bj = K.mat_basic("jam", (.55, .57, .60), .25, 1.0); w = q + d.normalized() * .085
            for nm, r_, h_, m_, of in (("tali", .0335, .020, bj, 0.), ("rumah", .021, .012, bj, .036), ("muka", .017, .013, K.mat_basic("mk", (.02, .025, .035), .15, coat=1), .0365)):
                up = Vector((0, 0, 1)); up = (up - up.dot(d.normalized()) * d.normalized()).normalized(); o = K.cylinder(nm, w + up * of, r_, h_, m_) or bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (d if nm == "tali" else up).to_track_quat("Z", "Y")
    area((-.3, .7, 1.7), (-.3, 1.34, .9), .5, 6, (1, .8, .6))
def s_hp_b():
    """POV ponsel, tangan BULAT tanpa jari (aturan pengguna): bola hitam menjepit tepi ponsel"""
    a = R(52); bk = K.mat_basic("hpk", (.02, .02, .023), .18, .7, coat=1); c = Vector((-.30, 1.34, .93)); rt = (a, 0, 0)
    K.box("hp", c, (.150, .310, .016), bk, .007, rot=rt); n = Vector((0, -math.sin(a), math.cos(a))); K.plane("scr", c + n * .0085, (.138, .294), K.mat_emit("sc", (.62, .72, .9), .55), rot=rt)
    bl = K.mat_basic("hnd", (.012, .012, .013), .52, coat=.15); fw = Vector((0, math.cos(a), math.sin(a)))
    for s in (-1, 1):
        q = c + Vector((s * .102, 0, 0)) - fw * .055 - n * .004; K.sphere("h", q, .043, bl); e = q + Vector((s * .12, -.33, -.07)); d = e - q; o = K.cylinder("arm", (q + e) / 2, .027, d.length, bl) or bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
        if s < 0:
            bj = K.mat_basic("jam", (.55, .57, .60), .25, 1.0); w = q + d.normalized() * .075
            for nm, r_, h_, m_, of in (("tali", .0315, .020, bj, 0.), ("rumah", .021, .012, bj, .034), ("muka", .017, .013, K.mat_basic("mk", (.02, .025, .035), .15, coat=1), .0345)):
                up = Vector((0, 0, 1)); up = (up - up.dot(d.normalized()) * d.normalized()).normalized(); o = K.cylinder(nm, w + up * of, r_, h_, m_) or bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (d if nm == "tali" else up).to_track_quat("Z", "Y")
    area((-.3, .7, 1.7), (-.3, 1.34, .9), .5, 6, (1, .8, .6))
def s_belajar():
    """meja belajar malam: laptop, buku, lampu, catatan tempel, jendela kota"""
    random.seed(8); K.world_color((.010, .013, .022), .8); wd = K.mat_pbr("tw", "european_walnut_veneer_04", scale=1.2, tint=(.55, .40, .28), rough_mult=.5); dk = K.mat_basic("dk", (.02, .02, .022), .35, .5); wl = K.mat_pbr("dw", "painted_plaster_wall", scale=.7, tint=(.13, .16, .20), bump=.5); kr = K.mat_basic("krt", (.80, .77, .69), .85)
    K.box("fl", (0, 0, -.05), (6, 8, .1), K.mat_pbr("fl", "herringbone_parquet", scale=.9, tint=(.30, .23, .18), rough_mult=.8)); K.box("wb1", (-2.05, 2.9, 1.5), (2.2, .12, 3.0), wl); K.box("wb2", (2.35, 2.9, 1.5), (1.6, .12, 3.0), wl); K.box("wb3", (.30, 2.9, .45), (2.5, .12, .9), wl); K.box("wb4", (.30, 2.9, 2.75), (2.5, .12, .5), wl); K.box("wl", (-3.0, 0, 1.5), (.1, 8, 3), wl); K.box("wr", (3.0, 0, 1.5), (.1, 8, 3), wl); K.box("ce", (0, 0, 3.05), (6, 8, .1), dk)
    for x in (-.95, .30, 1.55): K.box("mu", (x, 2.86, 1.7), (.05, .08, 1.65), dk)
    for z in (.90, 2.50): K.box("mh", (.30, 2.86, z), (2.55, .10, .05), dk)
    K.plane("ngt", (.3, 5.2, 2.0), (9, 3.4), K.mat_image_emit("nt", IM / "malam.png", .9), rot=(R(90), 0, 0)); K.box("glass", (.3, 2.9, 1.7), (2.5, .01, 1.6), K.mat_basic("gls", (.5, .6, .7), .02, 0, alpha=.07, coat=1))
    K.box("mj", (.42, 1.35, .735), (1.45, .72, .035), wd, .008)
    for x in (-.24, 1.08):
        for y in (1.05, 1.65): K.box("kk", (x, y, .36), (.045, .045, .72), dk, .005)
    kursi(-.62, 1.40, 90); al = K.mat_basic("al", (.52, .53, .55), .3, .9); K.box("lp1", (.10, 1.36, .762), (.24, .34, .014), al, .005); K.box("lp2", (.265, 1.36, .875), (.010, .34, .225), al, .004, rot=(0, R(14), 0)); K.plane("lp3", (.257, 1.36, .876), (.205, .315), K.mat_emit("lps", (.62, .80, 1), 3.2), rot=(0, R(-76), 0))
    for r_ in range(4): K.box("ky", (.06 + r_ * .028, 1.36, .7705), (.020, .27, .003), dk)
    fit("book_encyclopedia_set_01", (.84, 1.56, .753), rz=8, size=.26); fit("book_encyclopedia_set_01", (.90, 1.24, .753), rz=95, size=.24); fit("binder_notebook", (.55, 1.13, .755), rz=-14, size=.30); fit("desk_lamp_arm_01", (.60, 1.60, .753), rz=200, height=.46); cup(.42, 1.12, .753); K.box("ct", (.12, 1.10, .756), (.21, .15, .004), kr, rot=(0, 0, R(9))); K.cylinder("pn", (.16, 1.09, .764), .004, .13, K.mat_basic("pnm", (.55, .06, .05), .4), 12, rot=(R(90), 0, R(38)))
    fit("wooden_bookshelf_worn", (-2.0, 2.55, 0), height=2.05); fit("potted_plant_01", (1.55, 2.45, 0), height=.75)
    for k in range(7): K.box("nt", (1.75 + (k % 3) * .17, 2.825, 1.95 - (k // 3) * .17), (.12, .006, .12), K.mat_basic("nt%d" % (k % 3), ((.75, .62, .25), (.35, .55, .62), (.70, .40, .36))[k % 3], .9), rot=(0, R((k * 37) % 11 - 5), 0))
    K.light_spot("lm", (.50, 1.52, 1.22), (.22, 1.28, .75), 55, (1, .74, .44), 100, .6, .06); K.light_point("lmp", (.52, 1.50, 1.18), 7, (1, .72, .42), .06); area((.24, 1.36, .90), (-.5, 1.40, 1.15), .28, 5, (.62, .78, 1)); area((-1.6, -2.2, 2.3), (-.4, 1.4, 1.0), 1.4, 30, (1, .80, .62)); area((.3, 2.75, 1.9), (0, 1, .9), 1.8, 16, (.45, .60, 1)); fog(.008, (1, .9, .78), (5.8, 7.6, 2.9), (0, 0, 1.5))
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT": o.visible_glossy = False; o.visible_camera = False
def _k(cup, hp=True):
    def f():
        global CUP_G, HP_MEJA
        CUP_G = cup; HP_MEJA = hp; s_kafe()
    return f
import math
V = {
 "luar": (s_luar, dict(loc=(2.5, -8.2, 1.45), tgt=(-.45, .1, 1.62), lens=30, dof=8.6, f=5.6, m=1.9), dict(exp=1.0, bloom=.45)),
 "hp_b": (lambda: _k(False, False)() or s_hp_b(), dict(loc=(-.30, .70, 1.42), tgt=(-.30, 1.36, .93), lens=40, dof=.82, f=2.0, m=1.6), dict(exp=.8, bloom=.25)),
 "hp": (lambda: _k(False, False)() or s_hp_(), dict(loc=(-.30, .70, 1.42), tgt=(-.30, 1.36, .93), lens=40, dof=.82, f=2.0, m=1.6), dict(exp=.8, bloom=.25)),
 "lebar": (s_kafe, dict(loc=(1.45, -4.1, 1.5), tgt=(-.25, 2.4, 1.18), lens=30, dof=6.0, f=5.6, m=1.95), dict(exp=.95, bloom=.35)),
 "kasir": (s_kafe, dict(loc=(.9, -1.5, 1.45), tgt=(2.9, 2.4, 1.2), lens=32, dof=4.2, f=2.4, m=1.8), dict(exp=.9, bloom=.35)),
 "meja_dekat": (s_kafe, dict(loc=(-.55, .55, 1.32), tgt=(-.58, 1.62, .76), lens=34, dof=1.2, f=2.8, m=1.8), dict(exp=.8, bloom=.3)),
 "dua": (s_kafe, dict(loc=(-.45, -1.75, 1.22), tgt=(-.6, 1.65, 1.0), lens=30, dof=3.25, f=2.4, m=1.8), dict(exp=.8, bloom=.35)),
 "cu_riki": (s_kafe, dict(loc=(-1.75, -.55, 1.28), tgt=(.05, 1.6, 1.1), lens=34, dof=2.8, f=1.4, m=2.2), dict(exp=.85, bloom=.35)),
 "cu_gen": (s_kafe, dict(loc=(.45, -.6, 1.2), tgt=(-1.18, 1.6, 1.1), lens=34, dof=2.75, f=1.4, m=2.2), dict(exp=.85, bloom=.35)),
}
V["lebar"][1]["tgt"] = (-.55, 2.4, 1.14)
for n_ in ("lebar", "dua", "cu_riki", "cu_gen", "kasir"): V["e_" + n_] = (_k(False), *V[n_][1:])
V["e_ots_r"] = (_k(False), dict(loc=(-2.05, .55, 1.46), tgt=(-.22, 1.60, 1.10), lens=34, dof=2.2, f=1.6, m=2.0), dict(exp=.85, bloom=.35))
V["e_ots_g"] = (_k(False), dict(loc=(.90, .55, 1.46), tgt=(-.98, 1.60, 1.10), lens=34, dof=2.2, f=1.6, m=2.0), dict(exp=.85, bloom=.35))
V["e_low"] = (_k(False), dict(loc=(-.10, .05, .84), tgt=(-1.12, 1.62, 1.16), lens=36, dof=1.95, f=1.6, m=2.0), dict(exp=.85, bloom=.35))
V["e_cg2"] = (_k(False), dict(loc=(.25, .10, 1.24), tgt=(-1.08, 1.62, 1.08), lens=40, dof=2.1, f=1.4, m=2.0), dict(exp=.85, bloom=.35))
V["e_cr2"] = (_k(False), dict(loc=(-1.55, .10, 1.24), tgt=(-.12, 1.62, 1.08), lens=40, dof=2.1, f=1.4, m=2.0), dict(exp=.85, bloom=.35))
V["belajar"] = (s_belajar, dict(loc=(-.35, -1.35, 1.32), tgt=(.02, 1.45, 1.10), lens=31, dof=2.85, f=2.2, m=1.9), dict(exp=1.45, bloom=.35))
V["kantor_kerja"] = (S.s_kantor, dict(loc=(-1.5, -3.6, 1.45), tgt=(.75, 2.2, 1.12), lens=32, dof=4.0, f=2.4, m=1.9), dict(exp=.1, bloom=.3))
def s_kantor2():
    """kantor siang: jendela besar menghadap kota, lantai kayu, meja berisi kerja, tanaman, sekat kaca, matahari masuk"""
    fit, area = S.fit, S.area; K.world_color((.10, .12, .16), .6); W_ = 9.0
    S.walls(W_, -5, 6.5, 3.15, K.mat_pbr("lk", "herringbone_parquet", scale=.9, tint=(.62, .52, .44), rough_mult=1.05), S.plaster((.62, .60, .57), "plastered_wall_02"), right=False, back=False); al = K.mat_basic("al", (.05, .05, .055), .35, .8); pt = K.mat_basic("pt", (.78, .76, .72), .5); ky = K.mat_pbr("kym", "european_walnut_veneer_04", scale=1.1, tint=(.80, .62, .46), rough_mult=.55)
    K.plane("kota", (.4, 11.5, 2.3), (19, 19 * KTA), K.mat_image_emit("kt", IM / "kota_siang.jpg", 2.1), rot=(R(90), 0, 0)); [setattr(o, "visible_shadow", False) for o in bpy.data.objects if o.name.startswith("kota")]
    for i in range(7): K.box("mu", (-4.5 + i * 1.5, 6.45, 1.55), (.06, .10, 3.1), al)
    for z in (.42, 2.62): K.box("mh", (0, 6.45, z), (9, .09, .05), al)
    K.box("kc", (0, 6.47, 1.6), (9, .01, 3.1), K.mat_basic("gls", (.6, .7, .75), .02, 0, alpha=.05, coat=1)); K.box("lis", (0, 6.38, .10), (9, .06, .2), pt)
    K.box("wk", (4.5, .75, 1.57), (.12, 11.5, 3.15), S.plaster((.24, .29, .32), "plastered_wall_02"))
    for y in (1.2, 3.1, 5.0):
        K.box("pn", (4.40, y, 1.75), (.05, 1.25, .85), ky, .006); K.box("pnd", (4.36, y, 1.75), (.02, 1.08, .68), K.mat_basic("pi%d" % int(y * 10), [(.75, .42, .20), (.18, .36, .42), (.80, .74, .62)][int(y) // 2 % 3], .8))
    rnd = random.Random(4); scr = [K.mat_image_emit("ly%d" % i, IM / f"layar{i}.png", 1.5) for i in range(3)]
    for r_ in range(3):
        for s in (-1, 1):
            x, y = s * (2.35 + .12 * r_), 1.1 + r_ * 1.9; K.box("mj", (x, y, .735), (1.65, .78, .035), ky, .008)
            for q in (-.76, .76): K.box("kk", (x + q, y, .36), (.05, .66, .72), al, .004)
            K.box("lc", (x + .52, y + .04, .36), (.42, .58, .60), pt, .008); K.box("mon", (x - .12, y + .14, 1.12), (.66, .03, .40), al, .008); K.plane("sc", (x - .12, y + .12, 1.12), (.63, .37), scr[(r_ + (s > 0)) % 3], rot=(R(90), 0, 0)); K.box("ms", (x - .12, y + .16, .86), (.05, .05, .22), al); K.box("msk", (x - .12, y + .16, .757), (.26, .18, .012), al, .004)
            K.box("kb", (x - .12, y - .16, .764), (.44, .14, .018), pt, .004); K.box("kr", (x - .62, y - .14, .757), (.22, .30, .008), K.mat_basic("krt", (.86, .84, .80), .9), rot=(0, 0, rnd.uniform(-.3, .3)))
            fit("modern_arm_chair_01", (x, y - .82, 0), rz=180 + rnd.uniform(-22, 22), height=.86); fit("binder_notebook", (x + .55, y - .12, .757), rz=rnd.uniform(-30, 30), size=.28); fit("tea_set_01" if False else "ceramic_vase_02", (x + .70, y + .22, .757), height=.17); fit("desk_lamp_arm_01", (x - .66, y + .22, .757), rz=rnd.uniform(0, 90), height=.42)
    for x, y, h in ((-3.9, 5.7, 1.3), (3.75, 5.9, 1.12), (.15, 6.0, 1.15), (3.95, -.4, 1.5)): fit("potted_plant_02" if h > 1.6 else "potted_plant_01", (x, y, 0), height=h)
    for y in (.2, 2.6, 5.0):
        for x in (-2.35, 2.35): K.box("pl", (x, y, 2.55), (1.5, .09, .05), al, .006); K.box("ple", (x, y, 2.522), (1.44, .07, .01), K.mat_emit("ple", (1, .93, .82), 9)); [K.cylinder("kb", (x + q, y, 2.85), .004, .58, al) for q in (-.6, .6)]
    K.light_sun((58, 0, 205), 4.6, (1, .84, .62), 1.0); area((0, 6.2, 1.9), (0, 0, .8), 8, 260, (.86, .92, 1), 2.8); area((-2.6, -4.6, 2.6), (0, 0, 1), 2.5, 95, (1, .90, .78)); S.fog(.006, (1, .95, .88), (8.8, 11.3, 3), (0, .7, 1.55))
def s_taman2():
    """taman kota pagi: jalan setapak, bangku, lampu, semak; pepohonan & cahaya asli dari panorama CC0"""
    fit = S.fit; K.world_hdri("sunny_vondelpark", strength=.32, rot_deg=150, tint=(1, .95, .86)); rg = K.mat_pbr("lg", "leafy_grass", scale=1, tint=(.62, .78, .36))
    K.plane("lawn", (0, 9.4, -.02), (60, 14), rg, uv_scale=(26, 6)); K.plane("pave", (0, 0, 0), (16, 6.4), K.mat_pbr("pv", "herringbone_pavement_02", scale=1, tint=(.72, .62, .54)), uv_scale=(7, 3)); K.box("kerb", (0, 3.25, .06), (16, .16, .12), K.mat_pbr("kb", "concrete", scale=1), .02)
    K.plane("hutan", (1.0, 16.2, 5.80), (26, 26 * TMN), K.mat_image_emit("ht", IM / "taman_pagi.jpg", .95), rot=(R(90), 0, 0))
    fit("painted_wooden_bench", (2.35, 2.35, 0), rz=-8, size=1.7); fit("street_lamp_01", (-1.75, 3.0, 0), height=4.0); fit("metal_trash_can", (3.75, 2.7, 0), height=.8); rnd = random.Random(5)
    for x, y, h in ((-5.2, 9.0, 7.2), (5.6, 8.6, 7.6)): fit("island_tree_02" if x < 0 else "island_tree_01", (x, y, 0), rz=x * 30, height=h)
    for i in range(20): fit(("shrub_01", "shrub_03", "shrub_02", "grass_medium_01")[i % 4], (-6.2 + i * .66, 4.0 + rnd.uniform(0, 1.5), 0), rz=i * 60, height=rnd.uniform(.35, .95))
    K.light_sun((62, 0, 158), 3.4, (1, .80, .50), 1.0); S.area((-2.5, -4.6, 3.0), (0, 1, 1), 3.5, 60, (1, .93, .84)); S.fog(.0016, (1, .90, .70), (60, 18, 9), (0, 6, 4.4))
TMN = .6520; KTA = .3649
V["kantor2"] = (s_kantor2, dict(loc=(-1.5, -3.6, 1.45), tgt=(.75, 2.2, 1.12), lens=32, dof=4.4, f=2.6, m=1.9), dict(exp=.1, bloom=.3))
V["taman2"] = (s_taman2, dict(loc=(-1.2, -4.8, 1.35), tgt=(.1, 1, 1.35), lens=34, dof=5.0, f=2.0), {})
V["e_rhp"] = (_k(False, False), *V["cu_riki"][1:])
for k_ in range(6): V[f"tun{k_}"] = ((lambda k: lambda: s_tuntutan(k))(k_), dict(loc=(.25, -3.6, .95), tgt=(0, 5.2, 3.05), lens=24, dof=None, m=1.8), dict(exp=1.1, bloom=.35))
S.V.clear(); S.V.update(V)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("v", nargs="+"); ap.add_argument("--preview", action="store_true"); a = ap.parse_args()
    for v in (list(V) if a.v == ["all"] else a.v):
        try: S.render(v, a.preview)
        except Exception: import traceback; traceback.print_exc(); print("[GAGAL]", v, flush=True)
