"""Set 3D khusus film 'Laki-laki' (Blender/Cycles). Tiap VIEW = set + kamera -> plate.png, depth.npy, cam.json.
python sets.py <view|all> [--preview]"""
import sys, math, json, random, argparse, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from jalur import P, RG, ASET, gambar
import bpy, numpy as np
import envkit as K
from mathutils import Vector
import envs, envs2, envs3, envs4, envs5, envs6, envs7, envs8, envs9
for m, a in ((envs2, "ENVS2"), (envs3, "ENVS3"), (envs4, "ENVS4"), (envs5, "ENVS5"), (envs6, "ENVS6"), (envs7, "ENVS7"), (envs8, "ENVS8"), (envs9, "ENVS9")):
    envs.ENVS.update(getattr(m, a))
R = math.radians
def fit(a, loc, rz=0, **k):
    try: return K.import_fit(a, loc, rot=(k.pop("rx", 0), 0, R(rz)) if True else 0, **k)
    except Exception as e: print("!! aset", a, e); return []
def spot(loc, tgt, e, col=(1, .82, .6), ang=45, r=.15, blend=.6): return K.light_spot("sp", loc, tgt, e, col, ang, blend, r)
def area(loc, tgt, size, e, col, sy=None):
    l = K.light_area("ar", loc, size, e, col, size_y=sy); K.look_at(l, tgt); l.visible_glossy = False; return l
def walls(W, D0, D1, H, floor, wall, ceil=None, left=True, right=True, back=True):
    """ruang x:[-W/2,W/2], y:[D0,D1]"""
    cy, L = (D0 + D1) / 2, D1 - D0
    K.box("floor", (0, cy, -.05), (W, L, .1), floor)
    K.box("ceil", (0, cy, H + .05), (W, L, .1), ceil or K.mat_basic("ceil", (.7, .68, .64), .9))
    if back: K.box("back", (0, D1 + .06, H / 2), (W + .24, .12, H), wall)
    if left: K.box("left", (-W / 2 - .06, cy, H / 2), (.12, L, H), wall)
    if right: K.box("right", (W / 2 + .06, cy, H / 2), (.12, L, H), wall)
    sk = K.mat_basic("skirt", (.12, .08, .05), .5)
    if back: K.box("sk", (0, D1 - .01, .06), (W, .02, .12), sk)
def window(x, y, z, w, h, axis="y", strength=3, col=(.7, .82, 1), beam=0, inward=-1, tgt=None, cur=None, img=None):
    """jendela berkusen + bidang langit; axis y = di dinding belakang, x = dinding samping; beam = cahaya masuk"""
    fr = K.mat_basic("fr", (.75, .72, .66), .45)
    m = K.mat_image_emit("sky", img, strength) if img else K.mat_emit("sky", col, strength)
    n = (0, inward * .02) if axis == "y" else (inward * .02, 0)
    def b(dx, dz, sx, sz, d=.09):
        if axis == "y": K.box("wf", (x + dx, y + n[1], z + dz), (sx, d, sz), fr, bevel=.006)
        else: K.box("wf", (x + n[0], y + dx, z + dz), (d, sx, sz), fr, bevel=.006)
    rot = (R(90), 0, 0) if axis == "y" else (R(90), 0, R(90) if inward < 0 else R(-90))
    K.plane("skyp", (x + n[0] * .5, y + n[1] * .5, z), (w, h), m, rot=rot)
    for dx in (-w / 2, 0, w / 2): b(dx, 0, .06, h + .06)
    for dz in (-h / 2, h * .1, h / 2): b(0, dz, w + .06, .06)
    if cur:
        c = K.mat_basic("curt", cur, .9)
        for s in (-1, 1):
            for i in range(7):
                o = w / 2 * s + s * (.02 + i * .055)
                p = (x + o, y + inward * .14, z - .1) if axis == "y" else (x + inward * .14, y + o, z - .1)
                K.cylinder("c", p, .036, h + .55, c, verts=12)
    if beam:
        p = (x, y + inward * .12, z) if axis == "y" else (x + inward * .12, y, z)
        l = area(p, tgt or (0, 0, .4), w, beam, col, sy=h); l.data.spread = R(100)
def wood(t=(.8, .6, .42), a="wood_floor_deck", s=1.0, r=1.0): return K.mat_pbr("wd" + a, a, scale=s, tint=t, rough_mult=r)
def plaster(t, a="painted_plaster_wall"): return K.mat_pbr("pl", a, scale=.7, tint=t, bump=.5)
def lampshade(x, y, z, e=45, r=.17, col=(1, .7, .4)):
    K.cylinder("ls", (x, y, z), r, .26, K.mat_emit("lse", (1, .72, .42), 2.2), verts=32)
    K.light_point("lp", (x, y, z + .02), e, col, .12)
def frame(x, y, z, w, h, img, rz=0, tilt=0, strength=None):
    """bingkai kayu berisi foto (tekstur nyata terkena cahaya)"""
    piv = bpy.data.objects.new("fr", None); bpy.context.scene.collection.objects.link(piv)
    m = K.mat_basic("frw", (.16, .085, .04), .35, coat=.4); mt = K.mat_basic("mat", (.86, .82, .74), .8)
    os = [K.box("f", (sx * (w / 2 + .03), 0, 0), (.06, .045, h + .12), m, .008) for sx in (-1, 1)] + \
         [K.box("f", (0, 0, sz * (h / 2 + .03)), (w + .12, .045, .06), m, .008) for sz in (-1, 1)] + [K.box("mt", (0, .008, 0), (w, .01, h), mt)]
    ph = bpy.data.materials.new("ph"); ph.use_nodes = True; nt = ph.node_tree
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(img)); b = K._bsdf(ph)
    nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .25
    b.inputs["Coat Weight"].default_value = .6
    os.append(K.plane("p", (0, 0, 0), (w * .86, h * .86), ph, rot=(R(90), 0, 0)))
    for o in os: o.parent = piv
    piv.location = (x, y, z); piv.rotation_euler = (0, R(tilt), R(rz)); return piv
def fog(d, col=(1, .9, .8), size=(14, 14, 6), loc=(0, 0, 2.9), g=.5): K.fog(d, col, g, size, loc)
def cam(loc, tgt, lens=35, dof=None, f=2.8, bloom=.4, exp=0.0, m=2.05):
    K.camera(loc, tgt, lens * m, dof, f, sensor=36); bpy.context.scene.camera.data.sensor_fit = "HORIZONTAL"
    bpy.context.scene.view_settings.exposure = exp; K.compositor(bloom=bloom)

# ------------------------------------------------------------------ SET
def s_aula():
    """Aula beton gelap: satu berkas cahaya dari atas (beban kata-kata jatuh di sini)."""
    K.world_color((.012, .014, .02), 1)
    c = K.mat_pbr("cw", "concrete_wall_006", scale=.35, tint=(.7, .7, .74), bump=.8)
    f = K.mat_pbr("cf", "concrete_floor_worn_001", scale=.45, tint=(.62, .6, .6), rough_mult=.55)
    K.box("fl", (0, 4, -.05), (18, 24, .1), f); K.box("bk", (0, 11, 5), (18, .3, 10), c)
    for x in (-5.4, 5.4):
        for y in (-1, 3, 7): K.box("col", (x * .8, y, 5), (.9, .9, 10), c, .03)
        K.box("sw", (x * 1.5, 4, 5), (.3, 24, 10), c)
    spot((0, .6, 9.6), (0, 0, 0), 5200, (1, .86, .68), 26, .25, .5)
    spot((-4.5, 9, 7), (0, 0, 1), 1600, (.45, .6, 1), 50, .6); spot((4.5, 9, 7), (0, 0, 1), 1300, (.45, .6, 1), 50, .6)
    area((0, -5, 3), (0, 0, 1.2), 3, 50, (1, .85, .7))
    for i in range(10): fit("namaqualand_stones_01" if i % 5 == 0 else "stone_01", (random.uniform(-3.4, 3.4), random.uniform(.8, 5), 0), rz=i * 47, size=random.uniform(.12, .34))
    fog(.02, (.95, .93, .95), (17, 22, 9.8), (0, 4, 4.95))
def s_ruang(sore=False, malam=False):
    """Ruang keluarga berantakan hidup: sofa, rak, karpet, jendela bercahaya."""
    K.world_color((.05, .05, .06), .5)
    walls(6.4, -4.8, 3, 2.9, wood((.72, .5, .34), "herringbone_parquet", 1.0, .8), plaster((.72, .6, .47)))
    K.plane("rug", (.1, .5, .008), (3.4, 2.3), K.mat_pbr("rug", "dirty_carpet", scale=1.2, tint=(.62, .22, .16)))
    fit("sofa_03", (0, 2.3, 0), size=2.4, rz=0); fit("throw_pillows_01", (-.55, 2.15, .46), size=.6)
    fit("modern_coffee_table_01", (.2, .95, 0), size=1.15); fit("tea_set_01", (.2, .95, .36), size=.45)
    fit("wooden_bookshelf_worn", (-2.85, 1.6, 0), rz=90, height=2.0); fit("potted_plant_01", (2.6, 2.4, 0), height=1.35)
    fit("vintage_grandfather_clock_01", (2.0, 2.7, 0), height=2.05); fit("side_table_01", (-1.75, 2.45, 0), height=.55); lampshade(-1.75, 2.45, .86, 40 if not malam else 60)
    K.cylinder("st", (-1.75, 2.45, .65), .025, .25, K.mat_gold("br", .35), verts=16)
    for i, (x, z, w, h) in enumerate(((-.75, 1.85, .5, .38), (0, 1.95, .58, .46), (.72, 1.82, .44, .36))): frame(x, 2.96, z, w, h, gambar(f"foto{i+1}.jpg"))
    window(3.18, .2, 1.6, 1.7, 1.5, "x", 5 if not malam else .25, (1, .78, .52) if sore else ((.25, .35, .7) if malam else (.85, .92, 1)), 420 if not malam else 25, -1, (-.6, .2, .3), (.62, .52, .4))
    area((-1.8, -4.2, 2.4), (0, 0, 1), 2, 55 if not malam else 18, (1, .84, .68))
    fog(.007, (1, .88, .74), (6.2, 7.6, 2.8), (0, -.9, 1.45))
def s_dapur():
    K.world_color((.05, .05, .06), .4)
    walls(5.6, -4.8, 2.6, 2.8, K.mat_pbr("kt", "floor_tiles_06", scale=.8, tint=(.8, .74, .66), rough_mult=.7), plaster((.56, .62, .55)))
    top = K.mat_pbr("mt", "marble_01", scale=.8, rough_mult=.5); cb = K.mat_pbr("cb", "oak_veneer_01", scale=1, tint=(.62, .42, .27))
    for i in range(6):
        x = -2.5 + i * .92; K.box("cab", (x, 2.28, .43), (.88, .6, .82), cb, .012); K.box("hd", (x + .3, 1.965, .7), (.14, .02, .02), K.mat_gold("h", .3))
        if i not in (2, 3): K.box("cabu", (x, 2.42, 2.05), (.88, .34, .72), cb, .012)
    K.box("top", (0, 2.26, .87), (5.6, .66, .05), top, .01); K.box("bs", (0, 2.59, 1.25), (5.6, .02, .75), K.mat_pbr("wt", "long_white_tiles", scale=1.4, tint=(.85, .83, .78)))
    fit("vintage_electric_kettle", (-1.6, 2.2, .9), height=.26); fit("vintage_microwave", (1.9, 2.25, .9), size=.55); fit("wooden_cutting_board", (-.9, 2.35, .9), size=.4); fit("brass_pan_01", (-.35, 2.2, .9), size=.42); fit("wooden_bowl_01", (1.0, 2.15, .9), size=.3); fit("food_apple_01", (1.0, 2.15, .97), size=.09)
    fit("electric_stove", (-.05, 2.2, 0), height=.9)
    fit("round_wooden_table_01", (1.55, .55, 0), height=.75); fit("ceramic_vase_01", (1.55, .55, .75), height=.3); fit("dining_chair_02", (2.2, -.05, 0), rz=130, height=.92)
    window(.35, 2.6, 1.72, 1.25, 1.0, "y", 3, (1, .86, .66), 300, -1, (0, 0, .5))
    K.cylinder("cord", (1.55, .55, 2.5), .008, .7, K.mat_basic("k", (.02,) * 3)); lampshade(1.55, .55, 2.05, 50, .2)
    area((-2, -4.2, 2.3), (0, 0, 1), 1.6, 60, (1, .86, .72)); fog(.005, (1, .9, .78), (5.4, 7.2, 2.7), (0, -1.1, 1.4))
def s_kantor(malam=False):
    K.world_color((.04, .05, .07), .5)
    walls(9, -5, 6.5, 3.1, K.mat_pbr("cp", "dirty_carpet", scale=1.2, tint=(.3, .34, .42)), plaster((.52, .55, .6), "plastered_wall_02"), right=False, back=False)
    im = envs4._window_city
    try: im("cityb", (0, 6.6, 1.7), (9.4, 3.4), None, strength=1.0 if malam else .5)
    except Exception as e: print("city", e); K.plane("cb", (0, 6.6, 1.6), (9.4, 3.3), K.mat_emit("cbe", (.6, .75, 1), 2.5), rot=(R(90), 0, 0))
    al = K.mat_basic("al", (.08, .08, .09), .35, .8)
    for i in range(7): K.box("mu", (-4.5 + i * 1.5, 6.45, 1.55), (.07, .1, 3.1), al)
    K.box("mu", (0, 6.45, .9), (9, .1, .06), al)
    if not malam: K.plane("dl", (0, 6.55, 1.6), (9.4, 3.3), K.mat_emit("dle", (.5, .68, 1), .9), rot=(R(90), 0, 0)); area((0, 6.2, 1.8), (0, 0, .8), 8, 520, (.72, .84, 1), 2.8)
    rnd = random.Random(4); scr = [K.mat_emit("scr%d" % i, c, s) for i, (c, s) in enumerate((((.45, .7, 1), 1.6), ((.9, .95, 1), 1.3), ((.3, .8, .6), 1.2)))]
    for r_ in range(3):
        for s in (-1, 1):
            x, y = s * (2.35 + .12 * r_), 1.1 + r_ * 1.9
            fit("metal_office_desk", (x, y, 0), rz=0, size=1.7)
            K.box("mon", (x - .1, y + .12, 1.08), (.62, .03, .37), al, .008); K.plane("sc", (x - .1, y + .1, 1.08), (.58, .33), scr[(r_ + (s > 0)) % 3], rot=(R(90), 0, 0)); K.box("ms", (x - .1, y + .14, .84), (.05, .05, .2), al)
            fit("modern_arm_chair_01" if False else "SchoolChair_01", (x, y - .75, 0), rz=180 + rnd.uniform(-25, 25), height=.88)
            fit("binder_notebook", (x + .5, y - .1, .78), rz=rnd.uniform(-30, 30), size=.3); fit("desk_lamp_arm_01", (x - .62, y + .1, .77), rz=rnd.uniform(0, 90), height=.45)
    for y in (-1.5, 1.2, 3.9):
        for x in (-2.2, 2.2): K.box("pl", (x, y, 3.08), (1.2, .3, .04), K.mat_emit("ple", (.9, .95, 1), (6 if not malam else .5)))
    if malam: spot((.2, -.4, 3), (0, .2, .5), 260, (1, .75, .45), 60, .1); area((-3, -4.5, 2.4), (0, 0, 1), 2, 35, (.5, .65, 1))
    else: area((-2.5, -4.6, 2.6), (0, 0, 1), 2.5, 130, (1, .9, .8))
    fit("potted_plant_02", (-3.9, 5.6, 0), height=1.5); fit("steel_frame_shelves_01", (-4.2, 2.5, 0), rz=90, height=2.0); fog(.008, (.85, .92, 1), (8.8, 11.3, 3), (0, .7, 1.55))
def s_kelas():
    K.world_color((.05, .05, .06), .5)
    walls(7.4, -5, 3.4, 3.2, wood((.7, .52, .36), "wood_floor_worn", 1.0), plaster((.74, .7, .54), "plastered_wall"))
    K.box("dado", (0, 3.38, .55), (7.4, .03, 1.1), K.mat_basic("dd", (.16, .3, .27), .5))
    K.box("bf", (0, 3.35, 1.75), (4.2, .05, 1.45), K.mat_pbr("bfw", "dark_wood", scale=1)); K.box("bb", (0, 3.31, 1.75), (4.0, .03, 1.27), K.mat_basic("bbm", (.03, .075, .055), .85))
    f = bpy.data.fonts.load(str(RG / "assets/fonts/Oswald-Medium.ttf")); ch = K.mat_basic("chalk", (.8, .8, .76), .95)
    for s, x, z, sz in (("3x + 7 = 22", -1.7, 2.05, .24), ("x = ?", -1.7, 1.65, .24), ("ULANGAN HARIAN", .1, 2.1, .2), ("NILAI:  4", .1, 1.65, .24)):
        c = bpy.data.curves.new("t", "FONT"); c.body = s; c.font = f; c.size = sz; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o)
        o.location = (x, 3.285, z); o.rotation_euler = (R(90), 0, 0); c.materials.append(ch)
    fit("WoodenTable_01", (2.0, 2.2, 0), height=.8); fit("book_encyclopedia_set_01", (2.0, 2.2, .8), size=.4); fit("food_apple_01", (1.5, 2.1, .8), size=.1)
    for r_ in range(2):
        for x in (-2.5, 2.4): fit("SchoolDesk_01", (x + .2 * r_, .7 - r_ * 1.6, 0), height=.76); fit("SchoolChair_01", (x + .2 * r_, .1 - r_ * 1.6, 0), rz=180, height=.86)
    for x in (-1.0, 1.0): fit("SchoolDesk_01", (x * .9, 1.75, 0), height=.76)
    fit("wall_clock", (2.7, 3.36, 2.6), rx=0, size=.36); fit("wooden_bookshelf_worn", (-3.3, 2.6, 0), rz=90, height=1.8)
    for y in (-2.2, .6): window(3.68, y, 1.75, 1.7, 1.6, "x", 5, (1, .9, .74), 330, -1, (-1, y - .4, .2))
    area((-2.6, -4.6, 2.5), (0, 0, 1.1), 2, 80, (1, .88, .76)); fog(.007, (1, .92, .78), (7.2, 8.2, 3.1), (0, -.8, 1.6))
def s_kamar():
    """Kamar malam: cahaya bulan + hujan di jendela, lampu tidur redup."""
    K.world_color((.01, .013, .025), .6)
    walls(5.2, -4.6, 2.6, 2.8, wood((.42, .3, .22), "wood_floor", 1.0, .8), plaster((.34, .38, .48)))
    fit("GothicBed_01", (1.15, 1.35, 0), size=2.3); fit("ClassicNightstand_01", (-.75, 2.25, 0), height=.6); fit("alarm_clock_01", (-.85, 2.15, .6), height=.14); fit("standing_picture_frame_01", (-.6, 2.25, .6), height=.22)
    fit("Shelf_01", (-2.4, 1.4, 0), rz=90, height=1.9); fit("vintage_suitcase", (-2.1, .1, 0), rz=60, size=.6); fit("WoodenChair_01", (-1.75, 1.0, 0), rz=-40, height=.95)
    window(-1.55, 2.6, 1.6, 1.3, 1.45, "y", .55, (.35, .5, 1), 170, -1, (0, -.6, .1), (.12, .14, .2))
    lampshade(-.72, 2.2, .98, 16, .1); area((2.2, -4, 2.2), (0, 0, .9), 1.5, 14, (.45, .58, 1)); fog(.007, (.7, .8, 1), (5, 7, 2.7), (0, -1, 1.4))
def s_foto():
    """Dinding foto keluarga: menyusuri hidup yang dihabiskan untuk mereka."""
    K.world_color((.03, .03, .035), .5)
    walls(12, -4, 1.2, 3.2, wood((.5, .33, .22), "wood_floor", 1.0, .7), K.mat_pbr("wp", "decrepit_wallpaper", scale=.55, tint=(.55, .5, .42)), left=False, right=False)
    L = [(-1.75, 1.78, .8, .6), (-.72, 2.05, .62, .8), (-.78, 1.18, .66, .5), (.3, 1.75, .92, .7), (.22, .98, .5, .42), (1.35, 2.02, .66, .52), (1.3, 1.25, .62, .78), (2.35, 1.72, .8, .6)]
    for i, (x, z, w, h) in enumerate(L): frame(x, 1.1, z, w, h, gambar(f"foto{i % 6 + 1}.jpg"), tilt=[0, -1, .6, 0, 1.4, -.5, .4, 0][i])
    fit("vintage_cabinet_01", (-2.6, .8, 0), height=.95); fit("vintage_oil_lamp", (-2.5, .75, .95), height=.32)
    spot((-1.2, -1.6, 3.1), (-1.1, 1.2, 1.5), 520, (1, .72, .42), 55); spot((1.4, -1.6, 3.1), (1.3, 1.2, 1.5), 560, (1, .72, .42), 50)
    area((3.4, -2.6, 2.2), (0, 1, 1.3), 1.2, 110, (.5, .65, 1)); fog(.012, (1, .9, .78), (11, 5, 3), (0, -1.4, 1.55))
def s_meja():
    """Meja kerja tua: tempat jam pasir berdiri, topi dan foto lama; jendela senja."""
    K.world_color((.03, .03, .04), .5)
    walls(5, -3, 2.4, 3, wood((.4, .28, .2), "wood_floor", 1), plaster((.35, .3, .27)))
    dw = K.mat_pbr("dw", "dark_wood", scale=1.2, rough_mult=.6); K.box("tt", (0, .45, .76), (1.9, .95, .06), dw, .012); K.box("ta", (0, .02, .68), (1.7, .03, .1), dw); [K.box("tl", (sx * .85, y, .37), (.07, .07, .74), dw, .008) for sx in (-1, 1) for y in (.06, .84)]
    fit("standing_picture_frame_02", (-.52, .62, .79), rz=18, height=.3); fit("book_encyclopedia_set_01", (.62, .7, .79), rz=-12, size=.42); fit("round_spectacles", (.4, .22, .79), rz=25, size=.15); fit("vintage_pocket_watch", (-.33, .2, .79), rz=40, size=.12); fit("ClassicNightstand_01", (-2, 2, 0), height=.7); fit("Rockingchair_01", (1.6, 1.7, 0), rz=205, height=1.15)
    window(-.6, 2.4, 1.75, 1.5, 1.5, "y", 3.2, (1, .5, .22), 320, -1, (.1, .2, .8), (.28, .16, .1))
    area((1.8, -2.4, 2), (0, .3, .9), 1, 22, (.6, .7, 1)); fog(.010, (1, .78, .55), (4.8, 5.2, 2.9), (0, -.3, 1.5))
def s_makam():
    """Pemakaman saat gerimis: nisan sederhana, pohon, langit mendung."""
    K.world_hdri("kloofendal_overcast_puresky", strength=.55, rot_deg=40, tint=(.72, .82, 1), bg_strength=.6)
    g = K.mat_pbr("gg", "leafy_grass", scale=14, tint=(.42, .52, .34)); K.terrain("t", 80, 160, .8, .9, mat=g, seed=3, flatten_center=1, flat_radius=6)
    st = K.mat_pbr("ns", "granite_tile", scale=.8, tint=(.6, .6, .62)); so = K.mat_pbr("so", "brown_mud_03", scale=1, tint=(1.0, .72, .5))
    def nisan(x, y, s=1, rz=0):
        for o in (K.box("n1", (x, y, .42 * s), (.52 * s, .12, .84 * s), st, .04), K.box("n2", (x, y, .05), (.8 * s, .3, .1), st, .015)): o.rotation_euler[2] = R(rz)
    nisan(0, 1.0, 1.05)
    m = K.sphere("mound", (0, .05, 0), 1, so); m.scale = (.5, .95, .2)
    rnd = random.Random(2)
    for i in range(16):
        x, y = rnd.uniform(-9, 9), rnd.uniform(5, 20)
        nisan(x, y, rnd.uniform(.7, 1), rnd.uniform(-8, 8))
    fl = ("flower_gazania", "flower_heliophila", "flower_ursinia")
    for i in range(9): fit(fl[i % 3], (rnd.uniform(-.38, .38), rnd.uniform(-.6, .7), .16), rz=i * 40, size=.28)
    t = fit("island_tree_02", (-4.6, 7.5, 0), height=7.5); fit("island_tree_01", (5.2, 9, 0), height=8.5); fit("jacaranda_tree", (1.5, 22, 0), height=9)
    for i in range(26): fit("grass_medium_01" if i % 2 else "grass_medium_02", (rnd.choice((-1, 1)) * rnd.uniform(.9, 5), rnd.uniform(-1, 6), 0), rz=i * 33, size=rnd.uniform(.5, .9))
    K.light_sun((55, 0, 150), 1.1, (.8, .88, 1), 8); fog(.022, (.7, .78, .88), (78, 70, 12), (0, 20, 5.9), .2)
def _jalan(hdri, rot, st, tint, fogc, fogd, sun=None):
    K.world_hdri(hdri, strength=st, rot_deg=rot, tint=tint, res="4k")
    K.terrain("t", 260, 240, 7, .28, mat=K.mat_pbr("gt", "rocky_terrain_02", scale=40, tint=(.62, .5, .36)), seed=9, flatten_center=1, flat_radius=16)
    K.plane("path", (0, 6, .05), (60, 3.0), K.mat_pbr("pt", "gravel_road", scale=1, tint=(.62, .52, .42)), uv_scale=(20, 1))
    rnd = random.Random(8)
    for i in range(30): fit("grass_medium_01" if i % 2 else "grass_medium_02", (rnd.uniform(-7, 7), rnd.uniform(9, 14), 0), rz=i * 50, size=rnd.uniform(.5, 1.0))
    for i in range(9): fit("boulder_01", (rnd.uniform(-9, 9), rnd.choice((9, 11, 13, 15)), -.05), rz=i * 70, size=rnd.uniform(.4, 1.3))
    fit("dead_tree_trunk", (4.6, 11, 0), size=4)
    if sun: K.light_sun(*sun)
    fog(fogd, fogc, (240, 200, 14), (0, 40, 6.9), .6)
def s_jalan(): _jalan("qwantani_sunset_puresky", 130, .8, (1, .82, .66), (1, .7, .45), .006, ((80, 0, 160), 2.6, (1, .55, .28), 1))
def s_bintang(): _jalan("qwantani_night_puresky", 60, .1, (.7, .82, 1.15), (.25, .32, .6), .002, ((50, 0, 200), .25, (.55, .68, 1), 2))
def s_taman():
    """Trotoar taman kota sore: bangku, lampu jalan, pepohonan."""
    K.world_hdri("citrus_orchard_road_puresky", strength=.9, rot_deg=20, tint=(1, .93, .82))
    K.plane("lawn", (0, 20, -.02), (90, 90), K.mat_pbr("lg", "leafy_grass", scale=1, tint=(.5, .62, .34)), uv_scale=(40, 40))
    K.plane("pave", (0, 0, 0), (16, 6.4), K.mat_pbr("pv", "herringbone_pavement_02", scale=1, tint=(.72, .62, .54)), uv_scale=(7, 3)); K.box("kerb", (0, 3.25, .06), (16, .16, .12), K.mat_pbr("kb", "concrete", scale=1), .02)
    fit("painted_wooden_bench", (2.0, 2.4, 0), rz=-8, size=1.7); fit("street_lamp_01", (-2.6, 2.9, 0), height=4.2); fit("metal_trash_can", (3.35, 2.6, 0), height=.8)
    rnd = random.Random(5)
    for i, (x, y) in enumerate(((-6, 9), (-1.8, 13), (3.8, 10), (8, 14), (-10, 16), (0.5, 21), (13, 21), (-15, 24))): fit(("island_tree_02", "jacaranda_tree", "island_tree_01")[i % 3], (x, y, 0), rz=i * 77, height=rnd.uniform(5.5, 8))
    for i in range(12): fit(("shrub_01", "shrub_03", "shrub_02")[i % 3], (-7.5 + i * 1.35, 4.4 + rnd.uniform(0, 1), 0), rz=i * 60, height=rnd.uniform(.6, 1.1))
    K.light_sun((52, 0, 128), 4.2, (1, .78, .52), 1.2); fog(.006, (1, .9, .75), (88, 80, 14), (0, 20, 6.8))
def s_kafe():
    K.world_color((.03, .03, .035), .5)
    walls(7, -4.8, 3.6, 3.2, wood((.42, .29, .2), "wood_floor_worn", 1), K.mat_pbr("br", "red_brick_03", scale=.7, tint=(.62, .5, .45)))
    for i, (x, y) in enumerate(((-2.1, 1.7), (2.2, 2.0), (2.5, -.6))):
        fit("round_wooden_table_02", (x, y, 0), height=.74); fit("bar_chair_round_01" if False else "WoodenChair_01", (x + .75, y + .15, 0), rz=100, height=.92); fit("tea_set_01", (x, y, .74), size=.32)
        K.cylinder("cd", (x, y, 2.7), .007, 1.0, K.mat_basic("k", (.02,) * 3)); K.sphere("blb", (x, y, 2.15), .06, K.mat_emit("be", (1, .62, .3), 22)); K.light_point("bp", (x, y, 2.13), 42, (1, .66, .36), .06)
    K.box("counter", (0, 3.0, .55), (3.4, .6, 1.1), K.mat_pbr("ct", "dark_wooden_planks", scale=1), .02); K.box("ctop", (0, 3.0, 1.12), (3.6, .72, .05), K.mat_pbr("mt", "marble_01", scale=1, rough_mult=.5), .01)
    fit("CashRegister_01", (1.1, 3.0, 1.15), rz=180, height=.38); fit("ceramic_pot", (-1.2, 3.0, 1.15), height=.3); fit("CoffeeCart_01", (-2.9, 2.9, 0), rz=60, height=1.9)
    for z in (1.75, 2.2):
        K.box("sh", (0, 3.5, z), (3.2, .24, .04), K.mat_pbr("ct2", "dark_wooden_planks", scale=1))
        for i in range(9): fit(("brass_vase_01", "ceramic_vase_02", "jug_01", "brass_pot_01")[i % 4], (-1.4 + i * .35, 3.48, z + .02), height=.2 + .05 * (i % 3))
    window(-3.48, -.6, 1.6, 2.0, 1.9, "x", 2.4, (.55, .7, 1), 210, 1, (.5, 0, .5)); area((2.2, -4.2, 2.4), (0, 0, 1.1), 1.6, 45, (1, .75, .5)); fog(.012, (1, .85, .7), (6.8, 8.2, 3.1), (0, -.6, 1.6))
def s_kamarsakit():
    """Kamar rawat malam: ranjang, infus, jendela kota."""
    K.world_color((.03, .035, .05), .5)
    walls(5.4, -4.6, 2.8, 2.8, K.mat_pbr("ht", "floor_tiles_02", scale=.7, tint=(.62, .7, .72), rough_mult=.5), plaster((.55, .66, .68)))
    w = K.mat_basic("sheet", (.8, .84, .88), .85); st = K.mat_basic("st", (.6, .62, .65), .3, .9)
    K.box("bed", (.7, 1.2, .5), (1.05, 2.0, .1), st, .02); K.box("mat", (.7, 1.2, .64), (1.0, 1.95, .2), w, .07); K.box("bl", (.7, .85, .77), (1.04, 1.2, .1), K.mat_pbr("bl", "knitted_fleece", scale=2, tint=(.35, .52, .7)), .04); K.box("pil", (.7, 1.9, .8), (.62, .38, .16), w, .07); K.box("hb", (.7, 2.22, .75), (1.05, .05, .75), st, .02)
    for sx in (-1, 1):
        for sy in (-.85, .85): K.cylinder("lg", (.7 + sx * .46, 1.2 + sy, .24), .025, .48, st, verts=12)
    K.cylinder("iv", (1.55, 1.95, 1.0), .014, 2.0, st, verts=12); K.box("bag", (1.55, 1.92, 1.85), (.16, .05, .26), K.mat_glass("gl", (.85, .95, 1), .1), .03); K.box("mon", (-.2, 2.55, 1.6), (.5, .12, .36), K.mat_basic("m", (.05,) * 3, .4), .02); K.plane("ms", (-.2, 2.485, 1.6), (.44, .3), K.mat_emit("me", (.15, .9, .5), 1.4), rot=(R(90), 0, 0))
    fit("side_table_01", (-.35, 1.9, 0), height=.6); fit("plastic_thermos", (-.35, 1.9, .6), height=.26); fit("WoodenChair_01", (-1.5, 1.3, 0), rz=-60, height=.92)
    window(-1.75, 2.8, 1.65, 1.2, 1.3, "y", .7, (.3, .45, .95), 130, -1, (0, -.4, .2), (.4, .48, .5)); spot((.7, 1.6, 2.75), (.7, 1.2, .6), 95, (1, .84, .62), 75, .2); area((-2, -4, 2.2), (0, 0, 1), 1.5, 25, (.55, .72, 1)); fog(.012, (.8, .92, 1), (5.2, 7.2, 2.7), (0, -.9, 1.4))
def s_teras():
    envs.ENVS["teras_rumah"]("vertical")
def ex(n): return lambda: envs.ENVS[n]("vertical")
# ------------------------------------------------------------------ VIEW: set, kamera(loc, target, lens, fokus, f), exposure
V = {
 "aula_lebar": (s_aula, dict(loc=(0, -7.6, 1.0), tgt=(0, 0, 2.15), lens=33, dof=7.4, f=2.8, m=1.6), {}),
 "aula_dekat": (s_aula, dict(loc=(-2.6, -5.2, 1.3), tgt=(0, 0, 1.45), lens=36, dof=5.7, f=2.4), {}),
 "kantor_siang": (s_kantor, dict(loc=(.9, -4.4, 1.45), tgt=(-.1, 1, 1.2), lens=34, dof=4.5, f=2.0), {}),
 "kantor_bos": (s_kantor, dict(loc=(-2.2, -3.7, 1.15), tgt=(.25, .8, 1.25), lens=32, dof=4.4, f=2.0), {}),
 "kantor_malam": (lambda: s_kantor(True), dict(loc=(1.6, -3.9, 1.5), tgt=(-.4, .8, 1.0), lens=36, dof=4.3, f=2.0), dict(exp=1.3)),
 "dapur": (s_dapur, dict(loc=(-.9, -4.2, 1.45), tgt=(.15, .6, 1.2), lens=34, dof=4.3, f=2.2), {}),
 "taman": (s_taman, dict(loc=(-1.2, -4.8, 1.35), tgt=(.1, 1, 1.35), lens=34, dof=4.9, f=2.0), {}),
 "kafe": (s_kafe, dict(loc=(1.1, -4.3, 1.4), tgt=(-.1, .8, 1.2), lens=34, dof=4.4, f=1.8), dict(exp=.2)),
 "ruang_a": (s_ruang, dict(loc=(-1.3, -4.4, 1.35), tgt=(.15, .6, 1.12), lens=33, dof=4.5, f=2.4), {}),
 "ruang_b": (lambda: s_ruang(malam=True), dict(loc=(1.7, -4.0, 1.3), tgt=(-.2, .8, 1.05), lens=34, dof=4.2, f=2.0), dict(exp=1.4)),
 "ruang_c": (lambda: s_ruang(sore=True), dict(loc=(0, -4.6, 1.2), tgt=(0, .6, 1.15), lens=33, dof=4.6, f=2.6), {}),
 "kelas": (s_kelas, dict(loc=(-1.0, -4.5, 1.35), tgt=(.15, .8, 1.35), lens=32, dof=4.6, f=2.4), {}),
 "kamar": (s_kamar, dict(loc=(.7, -4.0, 1.25), tgt=(-.35, .8, 1.0), lens=34, dof=4.0, f=2.2), dict(exp=.7)),
 "kamar_dekat": (s_kamar, dict(loc=(.5, -2.7, 1.35), tgt=(-.4, .8, 1.35), lens=40, dof=2.7, f=1.6), dict(exp=.7)),
 "foto": (s_foto, dict(loc=(-.9, -3.0, 1.5), tgt=(.2, 1.2, 1.5), lens=30, dof=4.1, f=5, m=1.6), {}),
 "meja": (s_meja, dict(loc=(.15, -1.35, 1.2), tgt=(0, .5, .98), lens=34, dof=1.75, f=2.8, m=1.6), {}),
 "makam": (s_makam, dict(loc=(1.0, -5.4, 1.3), tgt=(0, 1, 1.15), lens=34, dof=5.8, f=2.4), dict(exp=.3)),
 "jalan": (s_jalan, dict(loc=(0, -4.6, 1.0), tgt=(0, 6, 1.55), lens=36, dof=9.1, f=5.6, m=1.75), {}),
 "bintang": (s_bintang, dict(loc=(.6, -1.2, .75), tgt=(-.1, 6, 2.6), lens=28, dof=5.6, f=4, m=1.5), dict(exp=1.0)),
 "rawat": (s_kamarsakit, dict(loc=(-1.0, -4.1, 1.4), tgt=(.15, .9, 1.05), lens=35, dof=4.3, f=2.2), dict(exp=.2)),
 "teras": (s_teras, dict(loc=(1.5, -4.2, 1.35), tgt=(0, 2.2, 1.35), lens=33, dof=5.2, f=2.6, m=2.05), dict(exp=.7)), "jalan_hujan": (ex("street_night_rain"), dict(loc=(.7, -6.6, 1.2), tgt=(-.1, 0, 1.5), lens=33, dof=5.1, f=2.0, m=2.05), {}), "atap": (ex("city_rooftop"), dict(loc=(-.5, -6.2, .55), tgt=(.05, 0, 1.75), lens=32, dof=5.0, f=2.0, m=2.05), {}), "proyek": (ex("construction_site"), dict(loc=(-.9, -6.6, 1.3), tgt=(.1, 0, 1.5), lens=32, dof=4.9, f=2.4, m=2.05), {}),
 "hutan": (ex("misty_forest"), dict(loc=(.6, -6.5, 1.3), tgt=(0, 0, 1.45), lens=33, dof=5.0, f=2.0, m=2.05), {}), "pantai": (ex("beach_sunset"), dict(loc=(-.8, -6.2, 1.15), tgt=(0, 0, 1.4), lens=32, dof=5.2, f=3.0, m=2.05), dict(exp=-1.7, bloom=.15)), "don": (ex("don_study"), dict(loc=(-.6, -5.2, 1.4), tgt=(.05, 0, 1.4), lens=34, dof=4.0, f=1.8, m=2.05), dict(exp=.7)),
}
def depth_pass(out):
    scn = bpy.context.scene; vl = bpy.context.view_layer; vl.use_pass_z = True
    for o in scn.objects:
        if o.name.startswith(("fog_volume", "glass")): o.hide_render = True
    scn.camera.data.dof.use_dof = False; scn.cycles.samples = 1; scn.cycles.use_denoising = False; scn.use_nodes = True
    nt = scn.node_tree; nt.nodes.clear(); rl = nt.nodes.new("CompositorNodeRLayers"); c = nt.nodes.new("CompositorNodeComposite"); nt.links.new(rl.outputs["Image"], c.inputs[0])
    vw = nt.nodes.new("CompositorNodeOutputFile"); vw.base_path = str(out); vw.format.file_format = "OPEN_EXR"; vw.format.color_depth = "32"; vw.file_slots[0].path = "z_"; nt.links.new(rl.outputs["Depth"], vw.inputs[0])
    scn.render.filepath = str(out / "tmp.png"); scn.frame_set(1); bpy.ops.render.render(write_still=True)
    f = next(out.glob("z_*.exr")); im = bpy.data.images.load(str(f)); im.colorspace_settings.name = "Non-Color"; w, h = im.size
    a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, -1)[::-1, :, 0]
    np.save(out / "depth.npy", np.clip(a, .05, 4000).astype(np.float32)); f.unlink(); (out / "tmp.png").unlink()
LAYAR, MENDATAR = None, False          # LAYAR = empat sudut layar hidup (diisi set), masuk ke cam.json
def render(name, preview):
    global LAYAR; LAYAR = None; t0 = time.time(); fn, cm, kw = V[name]; random.seed(7); K.reset(); w, h = (940, 1670) if not preview else (1252, 2226)
    if name == "jajar": w, h = 1920, 1080
    if MENDATAR: w, h = h, w
    if preview: w, h = w // 3, h // 3
    wd = 1.7 if name in ("jalan", "foto") else 1; w0 = w; w = int(w * wd) // 2 * 2
    K.setup_render(w, h, samples=16 if preview else 20); c_ = bpy.context.scene.cycles; c_.max_bounces = 4; c_.diffuse_bounces = 3; c_.glossy_bounces = 2; c_.volume_bounces = 0; c_.adaptive_threshold = .05; c_.use_light_tree = True; fn()
    if cm: cam(**{**cm, 'm': cm.get('m', 2.05) / wd}, **kw)
    scn = bpy.context.scene; out = P / ("plates_prev" if preview else "plates") / name; out.mkdir(parents=True, exist_ok=True)
    c = scn.camera; bpy.context.view_layer.update(); M = c.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
    fpx = K.project((M @ Vector((1, 0, -10)))); f0 = K.project((M @ Vector((0, 0, -10)))); f_ = (fpx[0] - f0[0]) * 10
    json.dump(dict(M=[list(r) for r in M], f=f_, cx=f0[0], cy=f0[1], w=w, h=h, wref=w0, **({"layar": LAYAR} if LAYAR else {})), open(out / "cam.json", "w"))
    fg = bpy.data.collections.get("FG"); K.render_layers(out, None, None); depth_pass(out)
    print(f"[set] {name} {time.time() - t0:.0f} dtk", flush=True)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("v", nargs="+"); ap.add_argument("--preview", action="store_true"); a = ap.parse_args()
    for v in (list(V) if a.v == ["all"] else a.v):
        try: render(v, a.preview)
        except Exception as e:
            import traceback; traceback.print_exc(); print("[GAGAL]", v, e, flush=True)
