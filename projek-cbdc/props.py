"""Prop 3D film CBDC: python props.py <nama...>"""
import props_ll as A
from props_ll import *
IM = P / "img"
def emp(n="g"): g = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(g); return g
def tex(path, rough=.6, coat=0):
    m = bpy.data.materials.new("t"); m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(path)); m.node_tree.links.new(t.outputs[0], K._bsdf(m).inputs["Base Color"]); K._bsdf(m).inputs["Roughness"].default_value = rough; K._bsdf(m).inputs["Coat Weight"].default_value = coat; return m
def par(g, *o):
    for x in o: x.parent = g
def uang():
    start(1000, 620, cam=(0, -5.6, 1.9), lens=60); pg = K.mat_basic("ed", (.78, .66, .62), .8); g = emp(); rnd = random.Random(1)
    for i in range(26): b = K.box("b", (rnd.uniform(-.02, .02), rnd.uniform(-.02, .02), -.3 + i * .022), (2.9, 1.26, .018), pg, rot=(0, 0, rnd.uniform(-.012, .012))); par(g, b)
    n = K.plane("n", (0, 0, .285), (2.9, 1.26), tex(IM / "uang.png", .7)); bd = K.box("bd", (0, 0, -.01), (.42, 1.31, .62), K.mat_basic("bn", (.62, .05, .08), .6), .01); par(g, n, bd); g.rotation_euler = (0, 0, R(-14)); shoot("uang")
def lembar():
    start(900, 520, cam=(0, -6, 0), lens=62, s=20)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=12, size=2); o = bpy.context.object; o.scale = (1.45, .63, 1); o.data.materials.append(tex(IM / "uang.png", .7)); bpy.ops.object.shade_smooth(); w = o.modifiers.new("w", "WAVE"); w.use_y = False; w.height = .12; w.width = .9; w.narrowness = 2.2; w.speed = .1; o.rotation_euler = (R(80), 0, R(-10))
    def upd(i, u): w.time_offset = -40 - i * 1.6
    shoot("lembar", 14, upd)
def silang():
    start(1000, 520, cam=(0, -6, -1.2), lens=62); w = K.mat_pbr("w", "dark_wood", scale=.9, rough_mult=.5); K.box("a", (0, 0, 0), (2.9, .26, .15), w, .04, rot=(0, 0, R(8))); K.box("b", (0, 0, .13), (.26, 2.3, .13), w, .04, rot=(0, 0, R(8))); K.box("c", (0, -.0, .24), (1.5, .2, .1), w, .03, rot=(0, 0, R(-32))); br = K.mat_gold("g", .3)
    for x in (-1.3, 0, 1.3): K.cylinder("k", (x, .18 * x * .7, -.1), .05, .12, br)
    shoot("silang")
def ponsel():
    start(760, 1240, cam=(0, -6, 0), lens=62, s=20); g = emp(); a = K.box("b", (0, 0, 0), (1.66, .16, 3.24), K.mat_basic("al", (.14, .14, .16), .22, .95), .08)
    s1 = K.plane("s", (0, -.0825, 0), (1.54, 3.08), K.mat_image_emit("e", IM / "hp_ok.png", 1.25), rot=(R(90), 0, 0)); s2 = K.plane("s2", (0, .0825, 0), (1.54, 3.08), K.mat_image_emit("e2", IM / "hp_no.png", 1.35), rot=(R(90), 0, R(180))); par(g, a, s1, s2)
    def upd(i, u):
        if i < 12: e = 1 - (1 - i / 11) ** 3; g.rotation_euler = (R(-22 * (1 - e)), 0, R(70 * (1 - e) - 9 * e))
        else: e = (i - 11) / 12; e = e * e * (3 - 2 * e); g.rotation_euler = (0, R(5 * math.sin(e * 3.14)), R(-9 + 188 * e))
    shoot("ponsel", 24, upd)
def gembok():
    start(700, 860, cam=(0, -6, .1), lens=62, s=24); br = K.mat_basic("br", (.72, .5, .2), .28, 1); st = K.mat_basic("st", (.75, .76, .8), .18, 1); K.box("b", (0, 0, -.55), (1.7, .55, 1.4), br, .12); K.cylinder("kh", (0, -.29, -.45), .13, .04, K.mat_basic("bk", (.01,) * 3), rot=(R(90), 0, 0)); K.box("kh2", (0, -.29, -.65), (.1, .04, .32), K.mat_basic("bk", (.01,) * 3))
    c = bpy.data.curves.new("sh", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .115; c.bevel_resolution = 8; s = c.splines.new("POLY"); pts = [(-.52, 0, -.3), (-.52, 0, .5)] + [(-.52 * math.cos(a), 0, .5 + .52 * math.sin(a)) for a in [math.pi * k / 24 for k in range(1, 24)]] + [(.52, 0, .5), (.52, 0, -.05)]; s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new("sh", c); bpy.context.scene.collection.objects.link(o); c.materials.append(st)
    def upd(i, u): e = min(1, i / 6) ** 2; o.location.z = .52 * (1 - e); 
    shoot("gembok", 9, upd)
def cbdc():
    start(1200, 520, cam=(0, -8, -.7), lens=66, s=24); text("CBDC", 1.75, .2, K.mat_gold("g", .22), bev=.03, ft="Cinzel-Bold-Bersih.ttf"); l = K.light_area("sw", (-4, -3, .6), .7, 420, (1, .95, .85))
    def upd(i, u): l.location.x = -5 + 10 * u; K.look_at(l, (l.location.x * .4, 0, 0))
    shoot("cbdc", 22, upd)
def _coin(col, face, rough=.2):
    g = emp(); m = K.mat_basic("c", col, rough, 1); a = K.cylinder("c", (0, 0, 0), 1.3, .2, m, 128, rot=(R(90), 0, 0), bevel=.04); par(g, a)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.13, minor_radius=.05, major_segments=128, location=(0, s * .1, 0), rotation=(R(90), 0, 0)); t = bpy.context.object; bpy.ops.object.shade_smooth(); t.data.materials.append(m); par(g, t); par(g, *face(s))
    for k in range(90): q = 2 * math.pi * k / 90; par(g, K.box("r", (1.3 * math.cos(q), 0, 1.3 * math.sin(q)), (.03, .17, .03), m, rot=(0, -q, 0)))
    return g
def koin():
    start(700, 700, cam=(0, -6, .3), lens=62, s=20); gl = K.mat_basic("gl", (.1, .4, .9), .3, 0, emission=(.15, .55, 1), estr=5)
    def f(s):
        y = s * .115; L = [K.box("b", (0, y, -.52), (1.25, .05, .12), gl, .01), K.box("t", (0, y, .3), (1.25, .05, .1), gl, .01)] + [K.box("p", (x, y, -.1), (.13, .05, .68), gl, .01) for x in (-.45, -.15, .15, .45)]
        import bmesh; bm = bmesh.new(); v = [bm.verts.new(q) for q in ((-.68, y - .02 * s, .37), (.68, y - .02 * s, .37), (0, y - .02 * s, .74), (-.68, y + .03 * s, .37), (.68, y + .03 * s, .37), (0, y + .03 * s, .74))]; [bm.faces.new([v[i] for i in q]) for q in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0))]; me = bpy.data.meshes.new("r"); bm.to_mesh(me); me.materials.append(gl); o = bpy.data.objects.new("r", me); bpy.context.scene.collection.objects.link(o); return L + [o]
    g = _coin((.75, .78, .84), f, .16)
    def upd(i, u): g.rotation_euler = (0, 0, R(i * 180 / 24))
    shoot("koin", 24, upd)
def btc():
    start(640, 640, cam=(0, -6, .3), lens=62, s=20); m = K.mat_gold("bm", .25)
    def f(s):
        o = text("B", 1.75, .06, K.mat_basic("bw", (1, .93, .75), .3, .6), (0, s * .12, 0), .01); o.rotation_euler = (R(90), 0, R(0 if s < 0 else 180)); return [o] + [K.box("k", (s * -x if s > 0 else x, s * .12, z), (.09, .09, .22), m, .01) for x in (-.16, .06) for z in (-.6, .6)]
    g = _coin((1.0, .62, .2), f)
    def upd(i, u): g.rotation_euler = (0, 0, R(i * 180 / 20))
    shoot("btc", 20, upd)
def dompet():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (900, 1800), (236, 242, 248)); d = ImageDraw.Draw(im); F = lambda s, b="Oswald-Bold.ttf": ImageFont.truetype(str(FT / b), s); d.rectangle((0, 0, 900, 620), fill=(20, 120, 190)); d.text((450, 170), "DOMPET DIGITAL", font=F(96), fill="white", anchor="mm"); d.text((450, 400), "Rp250.000", font=F(170), fill="white", anchor="mm")
    for j in range(8): x, y = 80 + (j % 4) * 195, 740 + (j // 4) * 260; d.rounded_rectangle((x, y, x + 150, y + 150), 36, fill=((240, 170, 50), (60, 180, 130), (220, 80, 90), (90, 120, 220))[j % 4]); d.rounded_rectangle((x + 15, y + 172, x + 135, y + 190), 8, fill=(170, 180, 190))
    d.rounded_rectangle((60, 1320, 840, 1700), 40, fill=(210, 222, 234)); im.save(IM / "dompet.png")
    start(560, 920, cam=(0, -6, 0), lens=62, s=24); g = emp(); a = K.box("b", (0, 0, 0), (1.66, .16, 3.24), K.mat_basic("al", (.14, .14, .16), .22, .95), .08); s = K.plane("s", (0, -.0825, 0), (1.54, 3.08), K.mat_image_emit("e", IM / "dompet.png", 1.1), rot=(R(90), 0, 0)); par(g, a, s); g.rotation_euler = (0, R(-5), R(16)); shoot("dompet")
def saklar():
    start(1200, 760, cam=(0, -6.4, .4), lens=46, s=16); K.box("p", (0, .1, 0), (4.7, .2, 2.75), K.mat_pbr("mp", "metal_plate_02", scale=.6, tint=(.42, .45, .5)), .06); st = K.mat_basic("st", (.75, .76, .8), .2, 1); T = []; Ld = []; Ph = []
    for k, x in enumerate((-1.5, 0, 1.5)):
        K.box("fr", (x, -.03, .62), (1.22, .1, 1.0), K.mat_basic("f", (.05,) * 3, .3, .8), .02); m = tex(IM / f"wajah{k}.png", .4, .5); K.plane("ph", (x, -.085, .62), (1.1, .88), m, rot=(R(90), 0, 0)); Ph.append(m)
        K.cylinder("bs", (x, -.05, -.62), .27, .14, st, 48, rot=(R(90), 0, 0), bevel=.02); g = emp(); g.location = (x, -.1, -.62); a = K.cylinder("lv", (0, -.3, 0), .075, .6, st, 32, rot=(R(90), 0, 0)); b = K.sphere("kn", (0, -.62, 0), .13, K.mat_basic("kb", (.02,) * 3, .2, 0, coat=1)); par(g, a, b); T.append(g)
        l = K.mat_basic("ld%d" % k, (.1, .8, .3), .3, emission=(.1, 1, .35), estr=6); K.sphere("ld", (x + .47, -.05, -.62), .075, l, seg=24); Ld.append(l)
    def upd(i, u):
        for k in range(3):
            e = max(0, min(1, (i - 2 - k * 5) / 3)); on = e < .5; T[k].rotation_euler = (R(-38 + 76 * e), 0, 0); b = K._bsdf(Ld[k]); c = (.1, 1, .35) if on else (1, .05, .05); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Emission Color"].default_value = (*c, 1)
            nt = Ph[k].node_tree; t = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
            if not on: t.image = bpy.data.images.load(str(IM / f"wajah{k}x.png"), check_existing=True)
    shoot("saklar", 18, upd)
def label():
    for n, w, c in (("boleh", "BOLEH", (.04, .3, .12)), ("tolak", "DITOLAK", (.45, .02, .03))):
        start(760, 420, cam=(0, -6, 0), lens=62); K.box("b", (0, 0, 0), (3.2, .14, 1.35), K.mat_basic("e", c, .3, .2, coat=.6), .06); K.box("rm", (0, -.02, 0), (3.02, .14, 1.17), K.mat_basic("e2", tuple(v * .6 for v in c), .4), .04); text(w, .78, .02, K.mat_basic("w", (.95, .92, .84), .35), (0, -.11, 0), .004); shoot("label_" + n)
def es():
    start(900, 700, cam=(0, -6, 1.5), lens=60, s=20); K.world_hdri("brown_photostudio_02", strength=.9, rot_deg=60); pg = K.mat_basic("ed", (.78, .66, .62), .8)
    for i in range(12): K.box("b", (0, 0, -.62 + i * .03), (1.9, .85, .026), pg, rot=(0, 0, .02 * math.sin(i * 7)))
    K.plane("n", (0, 0, -.27), (1.9, .85), tex(IM / "uang.png", .7)); K.box("bd", (0, 0, -.44), (.3, .89, .4), K.mat_basic("bn", (.62, .05, .08), .6))
    ic = K.mat_basic("ic", (.72, .88, 1), .06, 0, coat=1, alpha=.26); o = rough_box((2.6, 1.5, 1.35), ic, 3, .12, .1); K.box("fr", (0, 0, -.7), (2.9, 1.7, .012), K.mat_basic("pd", (.6, .8, .95), .03, 0, coat=1, alpha=.35), .005)
    def upd(i, u): k = 1 - .72 * u ** 1.3; o.scale = (1 - .25 * u, 1 - .3 * u, k); o.location.z = -.02 - .675 * (1 - k); o.hide_render = i == 15
    shoot("es", 16, upd)
def raja():
    start(560, 1100, cam=(0, -6.5, .7), lens=58); bk = K.mat_basic("bk", (.012, .012, .015), .12, .1, coat=1); g = K.mat_gold("g", .2); pr = [(.001, -1.75), (.78, -1.75), (.8, -1.6), (.7, -1.5), (.72, -1.4), (.55, -1.28), (.42, -1.05), (.33, -.6), (.29, 0), (.31, .35), (.5, .45), (.5, .53), (.36, .6), (.3, .68), (.4, 1.0), (.5, 1.25), (.42, 1.34), (.2, 1.45), (.001, 1.48)]; lathe(pr, bk)
    for z, r in ((-1.45, .73), (.49, .52), (1.27, .5)): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.03, major_segments=96, location=(0, 0, z)); t = bpy.context.object; bpy.ops.object.shade_smooth(); t.data.materials.append(g)
    K.box("x", (0, 0, 1.72), (.1, .1, .5), g, .015); K.box("y", (0, 0, 1.76), (.34, .1, .1), g, .015); shoot("raja")
def berkas():
    start(1000, 820, cam=(0, -5, 3.2), tgt=(.0, 0, 0), lens=54, s=24); m = K.mat_pbr("fd", "plywood", scale=.7, tint=(.95, .72, .42)); K.box("bk", (0, 0, -.03), (2.7, 1.9, .03), m, .008); K.box("pp", (0, 0, -.005), (2.5, 1.72, .012), K.mat_basic("pp", (.88, .86, .8), .85)); g = emp(); g.location = (0, .95, .02); c = K.box("cv", (0, -.95, 0), (2.7, 1.9, .025), m, .008); t = text("BUKTI", .74, .004, K.mat_basic("i", (.5, .02, .03), .8), (0, -.95, .016), 0, rx=0); par(g, c, t)
    def upd(i, u): e = max(0, (i - 1) / 12); e = e * e * (3 - 2 * e); g.rotation_euler = (R(158 * e), 0, 0)
    shoot("berkas", 14, upd)
def lup():
    start(700, 700, cam=(0, -5, 3.2), lens=58, glass=True, s=20); q = K.import_fit("magnifying_glass_01", (0, 0, 0), size=2.6, rot=(0, 0, R(35))); lo, hi = K._bbox(q); [setattr(o, "location", o.location - (lo + hi) / 2) for o in q]; shoot("lup")
def ikon():
    def neon(c, on): return K.mat_basic("n", c if on else (.09, .1, .11), .35, 0, emission=c, estr=7 if on else 0)
    for n in ("wifi", "app", "izin"):
        for on in (1, 0):
            start(560, 560, cam=(0, -6, 0), lens=62, s=20); c = {"wifi": (.1, .55, 1), "app": (.15, .9, .5), "izin": (1, .6, .1)}[n]; m = neon(c, on); K.cylinder("pl", (0, .16, 0), 1.55, .12, K.mat_basic("bk", (.03, .032, .038), .3, .7), 96, rot=(R(90), 0, 0), bevel=.03)
            if n == "wifi":
                K.sphere("d", (0, 0, -.72), .15, m)
                for r_ in (.5, .92, 1.34):
                    cu = bpy.data.curves.new("a", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .085; s = cu.splines.new("POLY"); pt = [(r_ * math.sin(a), 0, -.72 + r_ * math.cos(a)) for a in [R(-46 + 92 * k / 24) for k in range(25)]]; s.points.add(24); [setattr(p, "co", (*q, 1)) for p, q in zip(s.points, pt)]; cu.materials.append(m); o = bpy.data.objects.new("a", cu); bpy.context.scene.collection.objects.link(o)
            elif n == "app": [K.box("q", (x, 0, z), (.6, .14, .6), m, .1) for x in (-.4, .4) for z in (-.4, .4)]
            else:
                K.box("q", (0, 0, -.35), (1.25, .16, .95), m, .1); cu = bpy.data.curves.new("a", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .09; s = cu.splines.new("POLY"); pt = [(-.38, 0, .1), (-.38, 0, .42)] + [(-.38 * math.cos(a), 0, .42 + .38 * math.sin(a)) for a in [math.pi * k / 16 for k in range(1, 16)]] + [(.38, 0, .42), (.38, 0, .1)]; s.points.add(len(pt) - 1); [setattr(p, "co", (*q, 1)) for p, q in zip(s.points, pt)]; cu.materials.append(m); o = bpy.data.objects.new("a", cu); bpy.context.scene.collection.objects.link(o)
            shoot("ikon_" + n, 1, None, 0 if on else 1)
def tombol():
    start(1000, 800, cam=(0, -4.8, 3.3), lens=52, s=24); K.box("b", (0, 0, -.35), (3.2, 2.4, .4), K.mat_pbr("mp", "metal_plate_02", scale=.6, tint=(.4, .42, .46)), .08); K.cylinder("r", (0, 0, -.08), .98, .2, K.mat_basic("st", (.8, .7, .1), .3, .8), 96, bevel=.03); c = K.cylinder("c", (0, 0, .2), .8, .5, K.mat_basic("rd", (.75, .01, .02), .18, emission=(1, .02, .02), estr=.7, coat=1), 96, bevel=.09); m = c.data.materials[0]
    def upd(i, u): e = [0, 0, .5, 1, 1, .9, .4, 0][i]; c.location.z = .2 - .26 * e; K._bsdf(m).inputs["Emission Strength"].default_value = .7 + 5 * e
    shoot("tombol", 8, upd)
def monolit():
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGB", (900, 1900), (4, 10, 20)); d = ImageDraw.Draw(im)
    for r_, c in ((330, (20, 80, 150)), (300, (4, 10, 20)), (240, (40, 150, 240)), (215, (6, 16, 30)), (120, (150, 220, 255)), (60, (4, 10, 20))): d.ellipse((450 - r_, 760 - r_, 450 + r_, 760 + r_), fill=c)
    im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(26)), .4); im.save(IM / "mata.png"); start(700, 1400, cam=(0, -7, -.9), lens=62); K.box("b", (0, 0, 0), (2.1, .34, 4.4), K.mat_basic("al", (.03, .03, .035), .15, .9, coat=1), .1); K.plane("s", (0, -.175, 0), (1.95, 4.2), K.mat_image_emit("e", IM / "mata.png", 2.2), rot=(R(90), 0, 0)); shoot("monolit")
def cctv():
    start(700, 560, cam=(0, -6, -1.4), lens=62); K.import_fit("security_camera_01", (0, 0, -.6), size=2.7, rot=(0, 0, R(150))); shoot("cctv")
if __name__ == "__main__":
    for n in sys.argv[1:]:
        try: globals()[n]()
        except Exception: import traceback; traceback.print_exc(); print("[GAGAL]", n, flush=True)
