"""Prop 3D (alpha) untuk film: python props.py <nama...> ; hasil props/<nama>/NNN.png"""
import sys, math, random
from pathlib import Path
P = Path(__file__).resolve().parent; sys.path.insert(0, str(P.parents[1] / ".claude/skills/ruang-genesis/scripts/blender"))
import bpy, envkit as K
from mathutils import Vector
R = math.radians; FT = P.parents[1] / "assets/fonts"
def start(w, h, cam=(0, -6, 0), tgt=(0, 0, 0), lens=60, s=24, glass=False, exp=.0):
    K.reset(); K.setup_render(w, h, samples=s); sc = bpy.context.scene; sc.render.film_transparent = True; sc.view_settings.exposure = exp
    sc.cycles.film_transparent_glass = glass; K.camera(cam, tgt, lens); sc.camera.data.sensor_fit = "HORIZONTAL"
    K.world_hdri("brown_photostudio_02", strength=.45, rot_deg=60)
    a = K.light_area("k", (-3, -3.5, 4), 1.6, 330, (1, .86, .68)); K.look_at(a, (0, 0, 0)); b = K.light_area("r", (3.4, 2.4, 2.6), 1.4, 260, (.55, .7, 1)); K.look_at(b, (0, 0, 0))
def shoot(name, n=1, upd=None, i0=0):
    d = P / "props" / name; d.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        if upd: upd(i, i / max(1, n - 1))
        bpy.context.scene.render.filepath = str(d / f"{i0 + i:03d}.png"); bpy.ops.render.render(write_still=True)
    print("[prop]", name, n, flush=True)
def text(s, size, ex=.03, mat=None, loc=(0, 0, 0), bev=.006, ft="Oswald-Bold.ttf", rx=90):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.font = bpy.data.fonts.load(str(FT / ft)); c.size = size; c.extrude = ex; c.bevel_depth = bev; c.bevel_resolution = 2; c.align_x = "CENTER"; c.align_y = "CENTER"
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (R(rx), 0, 0)
    if mat: c.materials.append(mat)
    return o
def rough_box(size, mat, seed, bev=.05, disp=.045):
    o = K.box("s", (0, 0, 0), size, mat); bpy.context.view_layer.objects.active = o
    b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3; sd = o.modifiers.new("s", "SUBSURF"); sd.subdivision_type = "SIMPLE"; sd.levels = sd.render_levels = 5
    t = bpy.data.textures.new("n", "CLOUDS"); t.noise_scale = .32; t.noise_depth = 4; e = bpy.data.objects.new("e", None); bpy.context.scene.collection.objects.link(e); e.location = (seed * 3.1, 0, 0)
    d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = disp; d.texture_coords = "OBJECT"; d.texture_coords_object = e; d.mid_level = .5; return o
def slab():
    for i, w in enumerate(("SAKIT", "JELEK", "MISKIN", "BINGUNG", "MENGELUH", "LEMAH")):
        start(1000, 420, cam=(0, -7, -.35), tgt=(0, 0, 0), lens=68)
        rough_box((3.1 + .08 * (i % 3), 1.1, .92), K.mat_pbr("c", ("concrete_wall_006", "concrete_wall_008", "cracked_concrete")[i % 3], scale=.7, tint=(.42, .44, .49), bump=1), i + 1)
        text(w, .62 if len(w) < 7 else .55, .035, K.mat_basic("m", (.86, .8, .68), .42, .15), (0, -.575, .0))
        shoot("slab" + w)
def stamp_ink(word, path):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter; import numpy as np
    im = Image.new("L", (1200, 800), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(str(FT / "Oswald-Bold.ttf"), 210 if len(word) < 9 else 200); w = d.textlength(word, font=f)
    d.rounded_rectangle((600 - w / 2 - 55, 240, 600 + w / 2 + 55, 560), 26, outline=255, width=20); d.text((600, 398), word, font=f, fill=255, anchor="mm"); im = im.rotate(5, resample=Image.BICUBIC)
    r = np.random.default_rng(len(word)); n = np.asarray(Image.fromarray((r.random((130, 200)) * 255).astype("uint8")).resize((1200, 800), Image.BICUBIC), float) / 255; n2 = np.asarray(Image.fromarray((r.random((12, 18)) * 255).astype("uint8")).resize((1200, 800), Image.BICUBIC), float) / 255
    a = np.asarray(im, float) / 255 * np.clip(1.5 - n * .75 - n2 * .45, .12, 1); base = np.ones((800, 1200, 3)) * (.93, .9, .82); 
    for y in range(90, 800, 62): base[y:y + 2] *= .86
    ink = np.array((.62, .03, .05)); o = base * (1 - a[..., None]) + ink * a[..., None]; Image.fromarray((o * 255).astype("uint8")).save(path); Image.fromarray((base * 255).astype("uint8")).save(str(path) + "0.png")
def stamp():
    for word in ("PATRIARKI", "MOKONDO"):
        start(900, 760, cam=(0, -4.6, 4.3), tgt=(0, .15, .35), lens=50, s=20); ink = P / f"img/ink_{word}.png"; stamp_ink(word, ink)
        def pm(path):
            m = bpy.data.materials.new("p"); m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(path)); m.node_tree.links.new(t.outputs[0], K._bsdf(m).inputs["Base Color"]); K._bsdf(m).inputs["Roughness"].default_value = .7; return m
        A, B = pm(str(ink) + "0.png"), pm(ink); K.box("bd", (0, 0, -.07), (3.5, 2.45, .1), K.mat_pbr("w", "dark_wood", scale=.6), .03); pg = K.plane("pg", (0, 0, .0), (3.3, 2.2), A)
        K.box("clip", (0, 1.1, .05), (.9, .22, .09), K.mat_basic("mt", (.7, .7, .72), .25, 1), .03)
        g = bpy.data.objects.new("g", None); bpy.context.scene.collection.objects.link(g); wd = K.mat_pbr("wd", "cherry_veneer", scale=.8, rough_mult=.45); br = K.mat_gold("br", .3)
        ob = [K.box("a", (0, 0, .06), (2.45, .95, .1), K.mat_basic("rb", (.35, .02, .03), .6), .02), K.box("b", (0, 0, .24), (2.5, 1.0, .26), wd, .06), K.cylinder("c", (0, 0, .42), .24, .12, br), K.cylinder("d", (0, 0, .85), .15, .85, wd), K.sphere("e", (0, 0, 1.4), .32, wd)]
        for o in ob: o.parent = g
        N = 20
        def upd(i, u):
            if i < 7: z = 2.6 * (1 - (i / 6) ** 2.2); g.rotation_euler = (R(-14 * (1 - i / 6)), 0, R(5))
            elif i < 10: z = 0
            else: k = (i - 9) / 10; z = 3.4 * k ** 1.7; g.rotation_euler = (R(-16 * k), 0, R(5)); g.location.y = .8 * k
            g.location.z = z
            if i >= 8: pg.data.materials[0] = B
        shoot("stamp" + word, N, upd)
def sign():
    start(900, 640, cam=(0, -6, 0), lens=62); m = K.mat_pbr("cb", "plywood", scale=.7, tint=(.78, .6, .4)); rough_box((3.0, .06, 1.55), m, 4, .015, .02); k = K.mat_basic("i", (.05, .04, .04), .8)
    text("COWOK", .86, .004, k, (0, -.06, .33), 0); text("BINGUNG", .86, .004, k, (0, -.06, -.36), 0); shoot("sign")
def phone():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (900, 1800), (14, 20, 26)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(str(FT / "Oswald-Medium.ttf"), s); d.rectangle((0, 0, 900, 210), fill=(28, 44, 52)); d.ellipse((60, 70, 170, 180), fill=(150, 60, 80)); d.text((210, 92), "Sayang", font=F(58), fill="white"); d.text((770, 100), "23.47", font=F(42), fill=(170, 180, 185))
    for y, w in ((290, 520), (440, 380)): d.rounded_rectangle((50, y, 50 + w, y + 110), 34, fill=(38, 54, 64)); [d.rounded_rectangle((90, y + 34 + j * 26, 50 + w - 60 - j * 90, y + 46 + j * 26), 6, fill=(110, 130, 140)) for j in range(2)]
    d.rounded_rectangle((50, 640, 850, 1010), 50, fill=(150, 28, 44)); d.text((450, 825), "TIDAK PEKA", font=ImageFont.truetype(str(FT / "Oswald-Bold.ttf"), 138), fill=(255, 244, 232), anchor="mm")
    d.rounded_rectangle((50, 1620, 850, 1740), 60, fill=(34, 46, 54)); d.text((110, 1645), "Ketik pesan...", font=F(48), fill=(120, 135, 142)); im.save(P / "img/hp.png")
    start(640, 1100, cam=(0, -6, 0), lens=62, s=20); g = bpy.data.objects.new("g", None); bpy.context.scene.collection.objects.link(g)
    a = K.box("b", (0, 0, 0), (1.62, .15, 3.16), K.mat_basic("al", (.16, .16, .18), .25, .9), .07); s = K.plane("s", (0, -.0775, 0), (1.5, 3.02), K.mat_image_emit("e", P / "img/hp.png", 1.25), rot=(R(90), 0, 0))
    for o in (a, s): o.parent = g
    def upd(i, u): e = 1 - (1 - u) ** 3; g.rotation_euler = (R(-25 * (1 - e)), R(12 * (1 - e) + 4), R(75 * (1 - e) - 13 * e))
    shoot("phone", 16, upd)
def gauge():
    start(860, 860, cam=(0, -6, 0), lens=62, s=20); br = K.mat_gold("b", .3); bk = K.mat_basic("bk", (.05, .05, .055), .4); K.cylinder("rim", (0, 0, 0), 1.62, .3, br, 128, rot=(R(90), 0, 0), bevel=.05); K.cylinder("face", (0, -.06, 0), 1.46, .3, K.mat_basic("f", (.88, .84, .74), .55), 128, rot=(R(90), 0, 0))
    for i in range(41):
        a = R(215 - i * 250 / 40); big = i % 5 == 0; r1 = 1.33; L = .2 if big else .1; m = K.mat_basic("rd", (.6, .03, .04), .5) if i > 32 else bk; K.box("t", ((r1 - L / 2) * math.cos(a), -.215, (r1 - L / 2) * math.sin(a)), (L, .02, .035 if big else .018), m, rot=(0, -a, 0))
    text("USAHA", .26, .004, bk, (0, -.215, .5), 0); pv = bpy.data.objects.new("pv", None); bpy.context.scene.collection.objects.link(pv); pv.location = (0, -.3, -.82); K.box("pl", (0, 0, 0), (1.95, .08, .44), K.mat_basic("rdp", (.42, .02, .03), .35, .2, coat=.5), .03).parent = pv; tx = text("BARE MINIMUM", .47, .01, K.mat_basic("w", (.95, .9, .8), .4), (0, -.05, 0), .002); tx.parent = pv
    g = bpy.data.objects.new("g", None); bpy.context.scene.collection.objects.link(g); g.location = (0, -.27, 0); n = K.box("n", (.5, 0, 0), (1.2, .03, .06), K.mat_basic("nd", (.6, .02, .03), .3, .3), .01); n.parent = g; K.cylinder("hub", (0, -.27, 0), .13, .1, br, rot=(R(90), 0, 0), bevel=.02)
    def upd(i, u):
        e = 1 - (1 - min(1, i / 17)) ** 2.2; a = 215 - 250 * e + (0 if i < 14 else 3 * math.sin(i * 2.1)); g.rotation_euler = (0, -R(a), 0); f = max(0, min(1, (i - 19) / 8)); pv.rotation_euler = (R(-360 * f), 0, 0); tx.hide_render = f < .4
    shoot("gauge", 28, upd)
def rings():
    start(900, 640, cam=(0, -6, .9), lens=60, s=24); m = K.mat_gold("g", .12); o = []
    for sx, r, y in ((-.62, 1.0, 0), (.62, .82, .0)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.11, major_segments=160, minor_segments=32); t = bpy.context.object; bpy.ops.object.shade_smooth(); t.scale = (1, 1, 1.7); t.location = (sx, y, 0); t.data.materials.append(m); o.append(t)
    K.sphere("d", (0, 0, 0), .16, K.mat_glass("dg", (1, 1, 1), 0)).parent = o[1]; bpy.data.objects["d"].location = (0, 0, 0); bpy.data.objects["d"].hide_render = True
    def upd(i, u): e = 1 - (1 - u) ** 2; o[0].rotation_euler = (R(90 + 14), R(0), R(-150 + 175 * e)); o[1].rotation_euler = (R(90 - 14), 0, R(200 - 228 * e)); o[0].location.x = -1.5 + .92 * e; o[1].location.x = 1.5 - .95 * e
    shoot("rings", 34, upd)
def lathe(prof, mat, n=96, name="l"):
    import bmesh; bm = bmesh.new(); vs = [[bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for r, z in prof]
    for a, b in zip(vs, vs[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [setattr(f, "use_smooth", True) for f in me.polygons]; me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def hourglass():
    start(620, 1000, cam=(0, -6, .25), lens=72, s=32, glass=True); K.world_hdri("brown_photostudio_02", strength=.8, rot_deg=60); wd = K.mat_pbr("w", "dark_wood", scale=.8, rough_mult=.6); br = K.mat_gold("b", .28); sd = K.mat_basic("s", (.9, .62, .3), .9, emission=(.9, .5, .2), estr=.12)
    R_ = lambda z: .055 + .62 * math.sin(min(1, abs(z) / .62) * math.pi / 2) ** 1.5 * (1 if abs(z) < .8 else math.sqrt(max(0, 1 - ((abs(z) - .8) / .36) ** 2)))
    zs = [-1.14 + 2.28 * i / 90 for i in range(91)]; gm = K.mat_glass("g", (1, 1, 1), 0); K._bsdf(gm).inputs["IOR"].default_value = 1.12; lathe([(R_(z), z) for z in zs], gm)
    for s in (-1, 1): K.cylinder("c", (0, 0, s * 1.24), .86, .16, wd, 96, bevel=.03); K.cylinder("cb", (0, 0, s * 1.14), .74, .05, br, 96, bevel=.01)
    for k in range(4): a = R(45 + 90 * k); K.cylinder("p", (.76 * math.cos(a), .76 * math.sin(a), 0), .045, 2.35, wd); K.sphere("pb", (.76 * math.cos(a), .76 * math.sin(a), 0), .075, br)
    st = []
    def upd(i, u):
        for o in st: bpy.data.objects.remove(o)
        st.clear(); top = .5 * (1 - u) ** .8
        if top > .03: pr = [(max(.004, R_(z) * .95), z) for z in [.02 + (top - .02) * j / 24 for j in range(25)]] + [(R_(top) * .5, top - .05 * (top > .1)), (0.001, top - .12 * (top > .15))]; st.append(lathe(pr, sd))
        hb = -1.1 + .42 * (.35 + .65 * u); st.append(lathe([(.001, -1.12), (R_(-1.05) * .94, -1.07)] + [(R_(z) * .95, z) for z in [-1.05 + (hb + 1.05) * j / 10 for j in range(11)]] + [(R_(hb) * .5, hb + .12), (.001, hb + .24)], sd))
        if u < .97: st.append(K.cylinder("str", (0, 0, (hb + .22) / 2), .013, abs(hb + .22), sd, 8))
    shoot("hourglass", 24, upd)
def manusia():
    start(1300, 420, cam=(0, -8, -.5), lens=66, s=24); text("MANUSIA", 1.1, .14, K.mat_gold("g", .24), bev=.025, ft="Cinzel-Bold-Bersih.ttf"); l = K.light_area("sw", (-4, -3, .6), .7, 420, (1, .95, .85)); 
    def upd(i, u): l.location.x = -5 + 10 * u; K.look_at(l, (l.location.x * .4, 0, 0))
    shoot("manusia", 26, upd)
def boulder():
    for i, a in enumerate(("namaqualand_boulder_03", "boulder_01", "namaqualand_boulder_05")):
        start(760, 640, cam=(0, -6, .3), lens=62); K.import_fit(a, (0, 0, -.95), size=2.7, rot=(0, 0, R(40 + 70 * i))); shoot(f"boulder{i}")
def compass():
    start(760, 760, cam=(0, -3.4, 5.2), lens=62, s=20); br = K.mat_gold("b", .3); K.cylinder("c", (0, 0, 0), 1.6, .36, br, 128, bevel=.05); K.cylinder("f", (0, 0, .06), 1.42, .3, K.mat_basic("f", (.86, .8, .66), .6), 128); bk = K.mat_basic("k", (.06, .04, .03), .5)
    for i in range(72): a = R(i * 5); L = .16 if i % 6 == 0 else .07; K.box("t", ((1.34 - L / 2) * math.cos(a), (1.34 - L / 2) * math.sin(a), .215), (L, .02, .01), bk, rot=(0, 0, a))
    for s, x, y in (("U", 0, .98), ("S", 0, -.98), ("T", .98, 0), ("B", -.98, 0)): text(s, .36, .004, bk, (x, y, .215), 0, "Cinzel-Bold-Bersih.ttf", 0)
    g = bpy.data.objects.new("g", None); bpy.context.scene.collection.objects.link(g); g.location.z = .3
    for s, m in ((1, K.mat_basic("r", (.65, .03, .04), .3, .4)), (-1, K.mat_basic("s", (.75, .75, .78), .25, 1))):
        import bmesh; bm = bmesh.new(); v = [bm.verts.new(q) for q in ((-.13, 0, 0), (.13, 0, 0), (0, s * 1.0, 0), (0, 0, .06))]; [bm.faces.new(f) for f in ((v[0], v[2], v[3]), (v[1], v[3], v[2]), (v[0], v[3], v[1]))]; me = bpy.data.meshes.new("n"); bm.to_mesh(me); me.materials.append(m); o = bpy.data.objects.new("n", me); bpy.context.scene.collection.objects.link(o); o.parent = g
    K.sphere("h", (0, 0, .34), .09, br)
    def upd(i, u): g.rotation_euler = (0, 0, R(40 + i * 15))
    shoot("compass", 24, upd)
def misc():
    start(520, 900, cam=(0, -6, .2), lens=62); K.import_fit("vintage_oil_lamp", (0, 0, -1.55), height=3.1); shoot("lamp")
    start(700, 640, cam=(0, -6, 1.6), lens=62); r = K.mat_basic("r", (.45, .03, .06), .35, coat=.4); g = K.mat_gold("g", .3); K.box("b", (0, 0, -.25), (1.9, 1.6, 1.25), r, .03); K.box("l", (0, 0, .47), (2.04, 1.74, .3), r, .03); K.box("v", (0, 0, .02), (.3, 1.78, 1.24), g, .01); K.box("v2", (0, 0, .47), (.32, 1.8, .33), g, .01); K.box("h", (0, 0, .47), (2.08, .32, .33), g, .01)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=.3, minor_radius=.075, location=(s * .3, 0, .82), rotation=(R(90), 0, 0)); t = bpy.context.object; t.scale = (1.15, .8, 1.3); bpy.ops.object.shade_smooth(); t.data.materials.append(g)
    bpy.context.scene.collection.objects.unlink if False else None; shoot("gift")
    start(520, 1000, cam=(0, -6, 0), lens=62); K.import_fit("Ukulele_01", (0, 0, -1.6), height=3.4); rough_box((1.25, .03, .55), K.mat_pbr("cb", "plywood", scale=.7, tint=(.9, .75, .55)), 2, .01, .01).location = (.55, -.6, -.3); text("DIJUAL", .33, .004, K.mat_basic("i", (.5, .02, .03), .8), (.55, -.64, -.3), 0).rotation_euler = (R(90), 0, 0); shoot("guitar")
if __name__ == "__main__":
    for n in sys.argv[1:]:
        try: globals()[n]()
        except Exception as e: import traceback; traceback.print_exc()
