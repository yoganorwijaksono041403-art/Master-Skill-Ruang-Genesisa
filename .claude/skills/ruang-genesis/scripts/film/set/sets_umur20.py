"""Set film 'Umur 20-an': kafe malam. python sets.py <view|all> [--preview]"""
import sets_ll as S, sys, argparse, random, math
from sets_ll import *
class _Im:
    def __truediv__(s, n): return gambar(n)
IM = _Im()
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
    area((-1.8, -2.6, 2.6), (-.6, 1.6, 1.0), 1.4, 42, (1, .8, .6)); fog(.010, (1, .86, .7), (8.8, 9.4, 3.1), (0, cy, 1.6))
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT": o.visible_glossy = False
def teks(t, loc, size, mat, rot=(90, 0, 0), ex=.02, font="Cinzel-Bold-Bersih.ttf"):
    c = bpy.data.curves.new("t", "FONT"); c.body = t; c.font = bpy.data.fonts.load(str(RG / "assets/fonts" / font)); c.size = size; c.extrude = ex; c.bevel_depth = .006; c.align_x = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.data.materials.append(mat); return o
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
def mobil():
    pn = K.mat_basic("cr", (.30, .02, .025), .22, .55, coat=1); gs = K.mat_basic("cg", (.01, .012, .016), .05, .2, coat=1); tr = K.mat_basic("ct", (.015,) * 3, .7); rm = K.mat_basic("cm", (.6, .6, .62), .2, 1); lp = K.mat_basic("lp", (.95, .93, .85), .08, .2, coat=1)
    prof([(-1.05, .17), (1.06, .17), (1.10, .34), (1.02, .47), (.55, .55), (-.92, .57), (-1.09, .50), (-1.11, .30)], .86, pn, .07); prof([(-.86, .54), (.52, .53), (.16, .83), (-.10, .87), (-.52, .85)], .72, gs, .06); prof([(-.55, .845), (.17, .815), (.12, .86), (-.10, .892), (-.50, .875)], .66, pn, .02)
    for x in (-.68, .68):
        for y in (-.40, .40): K.cylinder("wh", (x, y, .19), .19, .15, tr, 48, rot=(R(90), 0, 0), bevel=.02); K.cylinder("ri", (x, y * 1.185, .19), .125, .02, rm, 10, rot=(R(90), 0, 0), bevel=.004)
    for y in (-.31, .31): K.box("hl", (1.045, y, .405), (.10, .17, .07), lp, .02)
    K.box("gr", (1.085, 0, .33), (.05, .36, .09), tr, .01); K.box("bk_", (-.2, -.435, .40), (1.5, .012, .012), rm)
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
        q = c + Vector((s * .088, -.03, -.055)); K.sphere("h", q, .046, bl); K.sphere("th", q + Vector((-s * .022, -.028, .046)), .017, bl); e = q + Vector((s * .12, -.33, -.07)); d = e - q; o = K.cylinder("arm", (q + e) / 2, .036, d.length, sl); o = o or bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    area((-.3, .7, 1.7), (-.3, 1.34, .9), .5, 6, (1, .8, .6))
def _k(cup):
    def f():
        global CUP_G
        CUP_G = cup; s_kafe()
    return f
import math
V = {
 "luar": (s_luar, dict(loc=(2.5, -8.2, 1.45), tgt=(-.45, .1, 1.62), lens=30, dof=8.6, f=5.6, m=1.9), dict(exp=1.0, bloom=.45)),
 "hp": (lambda: _k(False)() or s_hp_(), dict(loc=(-.30, .70, 1.42), tgt=(-.30, 1.36, .93), lens=40, dof=.82, f=2.0, m=1.6), dict(exp=.8, bloom=.25)),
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
for k_ in range(6): V[f"tun{k_}"] = ((lambda k: lambda: s_tuntutan(k))(k_), dict(loc=(.25, -3.6, .95), tgt=(0, 5.2, 3.05), lens=24, dof=None, m=1.8), dict(exp=1.1, bloom=.35))
S.V.clear(); S.V.update(V)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("v", nargs="+"); ap.add_argument("--preview", action="store_true"); a = ap.parse_args()
    for v in (list(V) if a.v == ["all"] else a.v):
        try: S.render(v, a.preview)
        except Exception: import traceback; traceback.print_exc(); print("[GAGAL]", v, flush=True)
