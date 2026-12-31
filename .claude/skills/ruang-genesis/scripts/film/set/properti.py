"""PROPERTI 3D METAFORA (asal: film CBDC dan "Laki-laki"): benda Blender berlatar transparan untuk video narasi maupun film.
  RG_FILM=projects/x .venv-blender/bin/python .claude/skills/ruang-genesis/scripts/film/set/properti.py jam_pasir tombol "papan:SEMUA NAIK" "cap:DITOLAK"
Hasil: <proyek>/props/<nama>/000.png ...  Pakai di project.yaml:  {type: prop3d, path: props/jam_pasir, x: 0.5, y: 0.42, w: 0.6, start: 0.3}
Tersedia: jam_pasir kompas batu cincin alat_ukur[:TEKS] papan:TEKS cap:TEKS batu_kata:TEKS | koin gembok tombol cctv raja berkas lup boleh_tolak ikon salib_boneka teks_emas:TEKS
"""
import sys, math, random, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import jalur
import bpy, envkit as K
from mathutils import Vector
P = jalur.P; R = math.radians; FT = jalur.RG / "assets/fonts"; TEKS = None; NAMA = None
def start(w, h, cam=(0, -6, 0), tgt=(0, 0, 0), lens=60, s=24, glass=False, exp=.0):
    K.reset(); K.setup_render(w, h, samples=s); sc = bpy.context.scene; sc.render.film_transparent = True; sc.view_settings.exposure = exp
    sc.cycles.film_transparent_glass = glass; K.camera(cam, tgt, lens); sc.camera.data.sensor_fit = "HORIZONTAL"
    K.world_hdri("brown_photostudio_02", strength=.45, rot_deg=60)
    a = K.light_area("k", (-3, -3.5, 4), 1.6, 330, (1, .86, .68)); K.look_at(a, (0, 0, 0)); b = K.light_area("r", (3.4, 2.4, 2.6), 1.4, 260, (.55, .7, 1)); K.look_at(b, (0, 0, 0))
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
def stamp_ink(word, path):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter; import numpy as np
    im = Image.new("L", (1200, 800), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(str(FT / "Oswald-Bold.ttf"), 210 if len(word) < 9 else 200); w = d.textlength(word, font=f)
    d.rounded_rectangle((600 - w / 2 - 55, 240, 600 + w / 2 + 55, 560), 26, outline=255, width=20); d.text((600, 398), word, font=f, fill=255, anchor="mm"); im = im.rotate(5, resample=Image.BICUBIC)
    r = np.random.default_rng(len(word)); n = np.asarray(Image.fromarray((r.random((130, 200)) * 255).astype("uint8")).resize((1200, 800), Image.BICUBIC), float) / 255; n2 = np.asarray(Image.fromarray((r.random((12, 18)) * 255).astype("uint8")).resize((1200, 800), Image.BICUBIC), float) / 255
    a = np.asarray(im, float) / 255 * np.clip(1.5 - n * .75 - n2 * .45, .12, 1); base = np.ones((800, 1200, 3)) * (.93, .9, .82); 
    for y in range(90, 800, 62): base[y:y + 2] *= .86
    ink = np.array((.62, .03, .05)); o = base * (1 - a[..., None]) + ink * a[..., None]; Image.fromarray((o * 255).astype("uint8")).save(path); Image.fromarray((base * 255).astype("uint8")).save(str(path) + "0.png")
def lathe(prof, mat, n=96, name="l"):
    import bmesh; bm = bmesh.new(); vs = [[bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for r, z in prof]
    for a, b in zip(vs, vs[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [setattr(f, "use_smooth", True) for f in me.polygons]; me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def rings():
    start(1180, 640, cam=(0, -6, .9), lens=40, s=24); m = K.mat_gold("g", .12); o = []
    for sx, r, y in ((-.62, 1.0, 0), (.62, .82, .0)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.11, major_segments=160, minor_segments=32); t = bpy.context.object; bpy.ops.object.shade_smooth(); t.scale = (1, 1, 1.7); t.location = (sx, y, 0); t.data.materials.append(m); o.append(t)
    K.sphere("d", (0, 0, 0), .16, K.mat_glass("dg", (1, 1, 1), 0)).parent = o[1]; bpy.data.objects["d"].location = (0, 0, 0); bpy.data.objects["d"].hide_render = True
    def upd(i, u): e = 1 - (1 - u) ** 2; o[0].rotation_euler = (R(90 + 14), R(0), R(-150 + 175 * e)); o[1].rotation_euler = (R(90 - 14), 0, R(200 - 228 * e)); o[0].location.x = -1.5 + .92 * e; o[1].location.x = 1.5 - .95 * e
    shoot("rings", 34, upd)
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
def boulder():
    for i, a in enumerate(("namaqualand_boulder_03", "boulder_01", "namaqualand_boulder_05")):
        start(760, 640, cam=(0, -6, .3), lens=62); K.import_fit(a, (0, 0, -.95), size=2.7, rot=(0, 0, R(40 + 70 * i))); shoot(f"boulder{i}")
def compass():
    start(760, 760, cam=(0, -3.4, 5.2), lens=62, s=20); br = K.mat_gold("b", .3); K.cylinder("c", (0, 0, 0), 1.6, .36, br, 128, bevel=.05); K.cylinder("f", (0, 0, .06), 1.42, .3, K.mat_basic("f", (.86, .8, .66), .6), 128); bk = K.mat_basic("k", (.06, .04, .03), .5)
    for i in range(72): a = R(i * 5); L = .16 if i % 6 == 0 else .07; K.box("t", ((1.34 - L / 2) * math.cos(a), (1.34 - L / 2) * math.sin(a), .215), (L, .02, .01), bk, rot=(0, 0, a))
    for s, x, y in (("U", 0, .98), ("S", 0, -.98), ("T", .98, 0), ("B", -.98, 0)): text(s, .36, .004, bk, (x, y, .215), 0, "Cinzel-Bold.ttf", 0)
    g = bpy.data.objects.new("g", None); bpy.context.scene.collection.objects.link(g); g.location.z = .3
    for s, m in ((1, K.mat_basic("r", (.65, .03, .04), .3, .4)), (-1, K.mat_basic("s", (.75, .75, .78), .25, 1))):
        import bmesh; bm = bmesh.new(); v = [bm.verts.new(q) for q in ((-.13, 0, 0), (.13, 0, 0), (0, s * 1.0, 0), (0, 0, .06))]; [bm.faces.new(f) for f in ((v[0], v[2], v[3]), (v[1], v[3], v[2]), (v[0], v[3], v[1]))]; me = bpy.data.meshes.new("n"); bm.to_mesh(me); me.materials.append(m); o = bpy.data.objects.new("n", me); bpy.context.scene.collection.objects.link(o); o.parent = g
    K.sphere("h", (0, 0, .34), .09, br)
    def upd(i, u): g.rotation_euler = (0, 0, R(40 + i * 15))
    shoot("compass", 24, upd)
def gauge():
    start(860, 860, cam=(0, -6, 0), lens=62, s=20); br = K.mat_gold("b", .3); bk = K.mat_basic("bk", (.05, .05, .055), .4); K.cylinder("rim", (0, 0, 0), 1.62, .3, br, 128, rot=(R(90), 0, 0), bevel=.05); K.cylinder("face", (0, -.06, 0), 1.46, .3, K.mat_basic("f", (.88, .84, .74), .55), 128, rot=(R(90), 0, 0))
    for i in range(41):
        a = R(215 - i * 250 / 40); big = i % 5 == 0; r1 = 1.33; L = .2 if big else .1; m = K.mat_basic("rd", (.6, .03, .04), .5) if i > 32 else bk; K.box("t", ((r1 - L / 2) * math.cos(a), -.215, (r1 - L / 2) * math.sin(a)), (L, .02, .035 if big else .018), m, rot=(0, -a, 0))
    text("USAHA", .26, .004, bk, (0, -.215, .5), 0); pv = bpy.data.objects.new("pv", None); bpy.context.scene.collection.objects.link(pv); pv.location = (0, -.3, -.82); K.box("pl", (0, 0, 0), (1.95, .08, .44), K.mat_basic("rdp", (.42, .02, .03), .35, .2, coat=.5), .03).parent = pv; tx = text(TEKS or "BATAS", min(.47, 3.4 / max(1, len(TEKS or "BATAS"))), .01, K.mat_basic("w", (.95, .9, .8), .4), (0, -.05, 0), .002); tx.parent = pv
    g = bpy.data.objects.new("g", None); bpy.context.scene.collection.objects.link(g); g.location = (0, -.27, 0); n = K.box("n", (.5, 0, 0), (1.2, .03, .06), K.mat_basic("nd", (.6, .02, .03), .3, .3), .01); n.parent = g; K.cylinder("hub", (0, -.27, 0), .13, .1, br, rot=(R(90), 0, 0), bevel=.02)
    def upd(i, u):
        e = 1 - (1 - min(1, i / 17)) ** 2.2; a = 215 - 250 * e + (0 if i < 14 else 3 * math.sin(i * 2.1)); g.rotation_euler = (0, -R(a), 0); f = max(0, min(1, (i - 19) / 8)); pv.rotation_euler = (R(-360 * f), 0, 0); tx.hide_render = f < .4
    shoot("gauge", 28, upd)
def stamp():
    for word in (TEKS or "DITOLAK",):
        start(900, 760, cam=(0, -4.6, 4.3), tgt=(0, .15, .35), lens=50, s=20); (P / "img").mkdir(exist_ok=True); ink = P / f"img/ink_{word}.png"; stamp_ink(word, ink)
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
    L = (TEKS or "DILARANG|MENYERAH").split("|"); [text(s_, min(.86, 4.6 / max(1, len(s_))), .004, k, (0, -.06, (len(L) - 1) * .345 - i_ * .69), 0) for i_, s_ in enumerate(L)]; shoot("sign")
def emp(n="g"): g = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(g); return g
def tex(path, rough=.6, coat=0):
    m = bpy.data.materials.new("t"); m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(path)); m.node_tree.links.new(t.outputs[0], K._bsdf(m).inputs["Base Color"]); K._bsdf(m).inputs["Roughness"].default_value = rough; K._bsdf(m).inputs["Coat Weight"].default_value = coat; return m
def par(g, *o):
    for x in o: x.parent = g
def _coin(col, face, rough=.2):
    g = emp(); m = K.mat_basic("c", col, rough, 1); a = K.cylinder("c", (0, 0, 0), 1.3, .2, m, 128, rot=(R(90), 0, 0), bevel=.04); par(g, a)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.13, minor_radius=.05, major_segments=128, location=(0, s * .1, 0), rotation=(R(90), 0, 0)); t = bpy.context.object; bpy.ops.object.shade_smooth(); t.data.materials.append(m); par(g, t); par(g, *face(s))
    for k in range(90): q = 2 * math.pi * k / 90; par(g, K.box("r", (1.3 * math.cos(q), 0, 1.3 * math.sin(q)), (.03, .17, .03), m, rot=(0, -q, 0)))
    return g
def silang():
    start(1000, 520, cam=(0, -6, -1.2), lens=62); w = K.mat_pbr("w", "dark_wood", scale=.9, rough_mult=.5); K.box("a", (0, 0, 0), (2.9, .26, .15), w, .04, rot=(0, 0, R(8))); K.box("b", (0, 0, .13), (.26, 2.3, .13), w, .04, rot=(0, 0, R(8))); K.box("c", (0, -.0, .24), (1.5, .2, .1), w, .03, rot=(0, 0, R(-32))); br = K.mat_gold("g", .3)
    for x in (-1.3, 0, 1.3): K.cylinder("k", (x, .18 * x * .7, -.1), .05, .12, br)
    shoot("silang")
def gembok():
    start(700, 860, cam=(0, -6, .1), lens=62, s=24); br = K.mat_basic("br", (.72, .5, .2), .28, 1); st = K.mat_basic("st", (.75, .76, .8), .18, 1); K.box("b", (0, 0, -.55), (1.7, .55, 1.4), br, .12); K.cylinder("kh", (0, -.29, -.45), .13, .04, K.mat_basic("bk", (.01,) * 3), rot=(R(90), 0, 0)); K.box("kh2", (0, -.29, -.65), (.1, .04, .32), K.mat_basic("bk", (.01,) * 3))
    c = bpy.data.curves.new("sh", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .115; c.bevel_resolution = 8; s = c.splines.new("POLY"); pts = [(-.52, 0, -.3), (-.52, 0, .5)] + [(-.52 * math.cos(a), 0, .5 + .52 * math.sin(a)) for a in [math.pi * k / 24 for k in range(1, 24)]] + [(.52, 0, .5), (.52, 0, -.05)]; s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new("sh", c); bpy.context.scene.collection.objects.link(o); c.materials.append(st)
    def upd(i, u): e = min(1, i / 6) ** 2; o.location.z = .52 * (1 - e); 
    shoot("gembok", 9, upd)
def koin():
    start(700, 700, cam=(0, -6, .3), lens=62, s=20); gl = K.mat_basic("gl", (.1, .4, .9), .3, 0, emission=(.15, .55, 1), estr=5)
    def f(s):
        y = s * .115; L = [K.box("b", (0, y, -.52), (1.25, .05, .12), gl, .01), K.box("t", (0, y, .3), (1.25, .05, .1), gl, .01)] + [K.box("p", (x, y, -.1), (.13, .05, .68), gl, .01) for x in (-.45, -.15, .15, .45)]
        import bmesh; bm = bmesh.new(); v = [bm.verts.new(q) for q in ((-.68, y - .02 * s, .37), (.68, y - .02 * s, .37), (0, y - .02 * s, .74), (-.68, y + .03 * s, .37), (.68, y + .03 * s, .37), (0, y + .03 * s, .74))]; [bm.faces.new([v[i] for i in q]) for q in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0))]; me = bpy.data.meshes.new("r"); bm.to_mesh(me); me.materials.append(gl); o = bpy.data.objects.new("r", me); bpy.context.scene.collection.objects.link(o); return L + [o]
    g = _coin((.75, .78, .84), f, .16)
    def upd(i, u): g.rotation_euler = (0, 0, R(i * 180 / 24))
    shoot("koin", 24, upd)
def cbdc():
    start(1200, 520, cam=(0, -8, -.7), lens=66, s=24); text(TEKS or "GENESIS", min(1.75, 7.6 / max(1, len(TEKS or "GENESIS"))), .2, K.mat_gold("g", .22), bev=.03, ft="Cinzel-Bold.ttf"); l = K.light_area("sw", (-4, -3, .6), .7, 420, (1, .95, .85))
    def upd(i, u): l.location.x = -5 + 10 * u; K.look_at(l, (l.location.x * .4, 0, 0))
    shoot("cbdc", 22, upd)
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
def label():
    for n, w, c in (("boleh", "BOLEH", (.04, .3, .12)), ("tolak", "DITOLAK", (.45, .02, .03))):
        start(760, 420, cam=(0, -6, 0), lens=62); K.box("b", (0, 0, 0), (3.2, .14, 1.35), K.mat_basic("e", c, .3, .2, coat=.6), .06); K.box("rm", (0, -.02, 0), (3.02, .14, 1.17), K.mat_basic("e2", tuple(v * .6 for v in c), .4), .04); text(w, .78, .02, K.mat_basic("w", (.95, .92, .84), .35), (0, -.11, 0), .004); shoot("label_" + n)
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
def cctv():
    start(700, 560, cam=(0, -6, -1.4), lens=62); K.import_fit("security_camera_01", (0, 0, -.6), size=2.7, rot=(0, 0, R(150))); shoot("cctv")
UTAMA = {}
def shoot(name, n=1, upd=None, i0=0):
    """gambar pertama tersimpan sebagai <nama>; varian lain dari properti yang sama sebagai <nama>_<varian>"""
    d = P / "props" / (NAMA if UTAMA.setdefault(NAMA, name) == name else name if name.startswith(NAMA) else f"{NAMA}_{name}"); d.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        if upd: upd(i, i / max(1, n - 1))
        bpy.context.scene.render.filepath = str(d / f"{i0 + i:03d}.png"); bpy.ops.render.render(write_still=True)
    print("[prop]", d.name, n, flush=True)
def slab():
    w = TEKS or "BEBAN"; start(1000, 420, cam=(0, -7, -.35), tgt=(0, 0, 0), lens=68); rough_box((3.1, 1.1, .92), K.mat_pbr("c", "concrete_wall_008", scale=.7, tint=(.42, .44, .49), bump=1), 1 + len(w)); text(w, min(.62, 3.9 / max(1, len(w))), .035, K.mat_basic("m", (.86, .8, .68), .42, .15), (0, -.575, .0)); shoot("slab")
DAFTAR = dict(jam_pasir=hourglass, kompas=compass, batu=boulder, cincin=rings, alat_ukur=gauge, papan=sign, cap=stamp, batu_kata=slab, koin=koin, gembok=gembok, tombol=tombol, cctv=cctv, raja=raja, berkas=berkas, lup=lup, boleh_tolak=label, ikon=ikon, salib_boneka=silang, teks_emas=cbdc)
if __name__ == "__main__":
    gagal = []
    for q in sys.argv[1:]:
        n, _, t = q.partition(":"); NAMA, TEKS = n, t or None
        if n not in DAFTAR: raise SystemExit(f"properti '{n}' tidak ada; pilihan: {', '.join(DAFTAR)}")
        try: DAFTAR[n]()
        except Exception: import traceback; traceback.print_exc(); gagal.append(n)
    if gagal: raise SystemExit(f"properti gagal: {gagal}")
