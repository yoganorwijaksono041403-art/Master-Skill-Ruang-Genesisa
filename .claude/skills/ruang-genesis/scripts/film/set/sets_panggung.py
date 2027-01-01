"""PANGGUNG: dunia motion graphics RUANG GENESIS. Satu ruang gelap bernuansa batu hitam dan emas yang berubah menjadi metafora (3D sungguhan), tempat tokoh dan lambang cahaya bertemu.
panggung:cermin     gerbang lingkar emas di tengah; tokoh di (-.62, 0), bayangannya di (.62, 0)
panggung:arena      gelanggang pilar retak, cahaya merah · panggung:kosong / kosong_dekat  aula dengan puluhan kursi kosong; tokoh duduk di (0, 0)
panggung:sumur      dasar sumur batu, cahaya jauh di atas · panggung:tempa  lantai batu retak yang diisi emas (kintsugi)
panggung:meja       makan malam untuk satu orang; tokoh duduk di (-.62, 0), kursi seberang kosong · panggung:pintu  pintu raksasa yang tertutup
panggung:simpang    persimpangan jalan cahaya · panggung:jembatan  jembatan panjang berlampu · panggung:sorot  panggung dengan lampu sorot
panggung:topeng     dinding penuh topeng · panggung:gantung  ruang hampa tempat benang dikendalikan · panggung:orbit / runtuh  lantai observatorium, utuh / ambruk
panggung:batu       pijakan batu di atas air menuju cahaya · panggung:bangku  bangku untuk dua orang; duduk di (-.38, 0) · panggung:utuh  pelataran akhir di atas awan"""
import bpy, math, random
import numpy as np
from mathutils import noise, Vector
import sets_ll as S, envkit as K
from sets_rg import _gambar
from sets_gunung import medan, fr
R = math.radians; V = {}; EMAS = (1, .66, .28); MERAH = (1, .16, .09); BIRU = (.40, .60, 1)
def pendar(nama, warna, kuat=1.0, pusat=(.5, .62), lebar=.42, y=16, w=52, h=40, z=9.7):
    """langit-langit studio: pendar lembut jauh di belakang, bukan dinding"""
    def isi(g, W, H): pass
    from PIL import Image
    from jalur import P
    n = 512; yy, xx = np.mgrid[0:n, 0:n] / n; d = np.hypot((xx - pusat[0]) * 1.15, yy - pusat[1]) / (lebar * (26 / 40 if h == 40 else 1)); v = np.exp(-d ** 2 * 1.3) + .10 * np.exp(-d * .8); ng = sum(np.kron(np.random.default_rng(q).random((2 ** q + 1, 2 ** q + 1)), np.ones((n // 2 ** q, n // 2 ** q)))[:n, :n] / 2 ** (q - 2) for q in (2, 3, 4)) / 1.75
    import cv2; ng = cv2.GaussianBlur(ng.astype(np.float32), (0, 0), 34); v = v * (.55 + .9 * ng); a = np.clip(v[..., None] * np.array(warna) * 235 + np.random.default_rng(1).normal(0, 1.2, (n, n, 1)), 0, 255).astype(np.uint8)
    d_ = P / "plates_prev/_tekstur"; d_.mkdir(parents=True, exist_ok=True); p = d_ / f"pendar_{nama}.png"; Image.fromarray(a).resize((1400, 1400), 3).save(p); q = K.plane("pendar", (0, y, z), (w, h), K.mat_image_emit("pendar_" + nama, p, 1.3 * kuat), rot=(R(90), 0, 0)); return q
def dasar(nama, warna, kuat=1.0, lantai=(.20, .195, .21), halus=.55, kunci=(1, .84, .62), tepi=EMAS, e=1.0, **k):
    K.world_color((.012, .014, .022), .8); m = K.mat_pbr("lt", "marble_01", scale=.5, tint=lantai, rough_mult=halus, bump=.35); K.plane("lantai", (0, 6, 0), (60, 46), m); pendar(nama, warna, kuat, **k)
    S.area((-2.5, -3.2, 3.6), (0, 0, 1.2), 1.5, 210 * e, kunci); S.area((2.7, 1.9, 3.0), (0, 0, 1.3), .9, 190 * e, tepi); S.area((-2.6, 2.2, 2.6), (0, 0, 1.4), .8, 90 * e, tepi); return m
def logam(): return K.mat_gold("emas", .26)
def torus(nama, loc, r, t, mat, rot=(0, 0, 0), seg=128):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, major_radius=r, minor_radius=t, major_segments=seg, minor_segments=20); o = bpy.context.object; o.name = nama; o.data.materials.append(mat); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def sinar(a, b, r0, r1, col, k=.5):
    """berkas lampu: kerucut cahaya tipis tanpa volume (tanpa bintik)"""
    a, b = Vector(a), Vector(b); d = b - a; bpy.ops.mesh.primitive_cone_add(vertices=72, radius1=r0, radius2=r1, depth=d.length, end_fill_type="NOTHING", location=(a + b) / 2, rotation=d.to_track_quat("Z", "Y").to_euler()); o = bpy.context.object; [setattr(p, "use_smooth", True) for p in o.data.polygons]
    m = bpy.data.materials.new("sinar"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); ot, mx, tr, em, lw = (n.new("ShaderNode" + q) for q in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "LayerWeight")); tc, sp, mm, pw = (n.new("ShaderNode" + q) for q in ("TexCoord", "SeparateXYZ", "Math", "Math"))
    em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = 1.0; pw.operation = "POWER"; pw.inputs[1].default_value = 2.2; iv = n.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; l.new(lw.outputs["Facing"], iv.inputs[1]); l.new(iv.outputs[0], pw.inputs[0]); l.new(tc.outputs["Generated"], sp.inputs[0]); g = n.new("ShaderNodeMath"); g.operation = "SUBTRACT"; g.inputs[0].default_value = 1.0; l.new(sp.outputs[2], g.inputs[1]); mm.operation = "MULTIPLY"; l.new(g.outputs[0], mm.inputs[0]); l.new(pw.outputs[0], mm.inputs[1]); kk = n.new("ShaderNodeMath"); kk.operation = "MULTIPLY"; kk.inputs[1].default_value = k; l.new(mm.outputs[0], kk.inputs[0])
    l.new(kk.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], ot.inputs[0]); o.data.materials.append(m); o.visible_shadow = False; return o
def pilar(x, y, h, r, m, benih=0, patah=False, rebah=None):
    """pilar beralur; patah = ujungnya retak"""
    rg = random.Random(benih); n, nz = 72, 40; P_, F = [], []
    for j in range(nz + 1):
        for i in range(n):
            a = 2 * math.pi * i / n; q = r * (1 - .035 * abs(math.sin(a * 9))) * (1.0 if j > 2 else 1.16); z = h * j / nz
            if patah and j > nz - 5: z -= (.55 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, benih))) + .25) * h * .16 * (j - nz + 5) / 5
            P_.append((math.cos(a) * q, math.sin(a) * q, z))
    for j in range(nz): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F.append(tuple(nz * n + i for i in range(n))); me = bpy.data.meshes.new("pilar"); me.from_pydata(P_, [], F); me.materials.append(m); o = bpy.data.objects.new("pilar", me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, 0)
    if rebah is not None: o.rotation_euler = (R(90), 0, R(rebah)); o.location = (x, y, r)
    me.update(); return o
def puing(n, daerah, benih, m, s=(.06, .30)):
    rg = random.Random(benih)
    for i in range(n):
        x, y = rg.uniform(*daerah[:2]), rg.uniform(*daerah[2:]); q = rg.uniform(*s)
        if abs(x) < .8 and -.9 < y < .6: continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=q, location=(x, y, q * .35), rotation=(rg.random() * 6, rg.random() * 6, rg.random() * 6)); o = bpy.context.object
        for v in o.data.vertices: v.co *= .78 + .55 * noise.noise(v.co * (2.1 / q) * .5 + Vector((i, 0, 0)))
        o.data.materials.append(m)
def batu_m(t=(.34, .33, .34)): return K.mat_pbr("bt", "concrete_wall_006", scale=.6, tint=t, bump=1.0)
def cermin():
    dasar("cermin", (.42, .27, .13), .9, kunci=(1, .86, .68)); g = logam(); torus("gerbang", (0, .15, 1.46), 1.42, .055, g, (0, R(90), R(-28))); torus("gerbang2", (0, .15, 1.46), 1.30, .018, K.mat_emit("gd", EMAS, 7), (0, R(90), R(-28))); K.cylinder("alas", (0, .15, .02), 1.9, .04, K.mat_pbr("al", "marble_01", scale=.6, tint=(.30, .28, .28), rough_mult=.5), 96); torus("list", (0, .15, .04), 1.9, .014, g)
def arena():
    m = dasar("arena", (.50, .10, .055), 1.0, kunci=(1, .74, .58), tepi=(1, .24, .12), lebar=.50); b = batu_m((.30, .27, .27))
    for i in range(9): a = R(18 + i * 18); pilar(math.cos(a) * 5.0, 1.0 + math.sin(a) * 6.0, (3.1, 5.6, 2.2, 6.4, 1.6, 6.0, 3.6, 5.0, 2.6)[i], .42, b, i, i % 2 == 0)
    pilar(-3.0, 2.3, 3.4, .36, b, 21, True, 62); puing(46, (-4, 4, -1.2, 5), 3, b); S.area((0, 4.5, 4.5), (0, 0, 1.0), 2.4, 260, (1, .22, .12))
def _kursi(x, y, rz, a="dining_chair_02", h=.92): return S.fit(a, (x, y, 0), rz=rz, height=h)
def kosong():
    dasar("kosong", (.10, .15, .26), .75, kunci=(.80, .88, 1), tepi=BIRU, e=.35); o = _kursi(0, .02, 0)
    rg = random.Random(5); K_ = [(x * 1.02 + (.5 if y % 2 else 0), .2 + y * 1.18) for y in range(0, 9) for x in range(-5, 6)]
    for x, y in K_:
        if abs(x) < .7 and y < 2.0: continue
        try: K.duplicate_linked(o, (x + rg.uniform(-.05, .05), y, 0), rot=(0, 0, R(rg.uniform(-9, 9))))
        except Exception as e: print("kursi", e); break
    sinar((0, .1, 0), (0, .1, 7.5), 1.25, .10, (.50, .62, .86), .20); K.light_spot("sp", (0, .05, 7.4), (0, 0, 0), 1500, (.90, .94, 1), 21, .35, .12)
def sumur():
    K.world_color((.010, .013, .02), .7); b = K.mat_pbr("bt", "castle_brick_07", scale=.55, tint=(.42, .42, .46), bump=1.0); n = 120; P_, F = [], []; rr = 2.55; Z = np.arange(0, 11.1, .11)
    for z in Z:
        for i in range(n): a = R(-62) + R(304) * i / (n - 1); q = rr + .05 * fr(math.cos(a) * 3, math.sin(a) * 3 + z * 1.4, 4, 2.0); P_.append((math.cos(a) * q, math.sin(a) * q + .2, z))
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(Z) - 1) for i in range(n - 1)]; me = bpy.data.meshes.new("sumur"); me.from_pydata(P_, [], F); uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices: v = me.loops[li].vertex_index; uv.data[li].uv = (v % n / n * 7.0, P_[v][2] / 2.2)
    me.materials.append(b); o = bpy.data.objects.new("sumur", me); bpy.context.scene.collection.objects.link(o); K.plane("lantai", (0, 0, 0), (9, 9), K.mat_pbr("lt", "rocky_terrain_02", scale=1.0, tint=(.34, .34, .38), rough_mult=.6)); K.cylinder("langit", (0, .2, 11.1), 2.3, .05, K.mat_emit("lg", (.66, .80, 1), 9))
    sinar((.15, .2, 0), (0, .2, 11), 1.1, .9, (.40, .54, .80), .13); K.light_spot("sp", (0, .2, 10.6), (0, 0, 0), 3000, (.78, .88, 1), 24, .5, .6); S.area((-1.6, -2.4, 2.4), (0, 0, 1.0), 1.1, 60, (1, .82, .66)); puing(16, (-2, 2, -.6, 1.9), 9, b, (.05, .2))
def _retak(m, skala=.55, kuat=4.5, tebal=.012):
    """emas mengisi retakan lantai"""
    nt = m.node_tree; b = K._bsdf(m); g = nt.nodes.new("ShaderNodeNewGeometry"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.7; nz.inputs["Detail"].default_value = 6; mx = nt.nodes.new("ShaderNodeVectorMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = (.5, .5, .5); nt.links.new(g.outputs["Position"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Color"], mx.inputs[0]); nt.links.new(g.outputs["Position"], mx.inputs[2])
    v = nt.nodes.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = skala; nt.links.new(mx.outputs[0], v.inputs["Vector"]); r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = tebal; r.color_ramp.elements[0].color = (1, 1, 1, 1); r.color_ramp.elements[1].position = tebal * 2.6; r.color_ramp.elements[1].color = (0, 0, 0, 1); nt.links.new(v.outputs["Distance"], r.inputs[0])
    s = nt.nodes.new("ShaderNodeMath"); s.operation = "MULTIPLY"; s.inputs[1].default_value = kuat; nt.links.new(r.outputs[0], s.inputs[0]); b.inputs["Emission Color"].default_value = (1, .56, .17, 1); nt.links.new(s.outputs[0], b.inputs["Emission Strength"])
def tempa():
    m = dasar("tempa", (.50, .28, .09), 1.0, lantai=(.15, .145, .15), halus=.8, tepi=(1, .60, .24)); _retak(m); b = batu_m((.20, .19, .20)); _retak(b, .9, 3.6, .010)
    for x, y, h, k in ((-3.1, 3.4, 4.6, 1), (3.2, 3.8, 5.6, 2), (-4.9, 6.6, 7, 3), (4.9, 7.2, 6.4, 4), (-2.0, 7.4, 5.4, 5), (2.3, 8.0, 7.2, 6)): pilar(x, y, h, .46, b, k, k % 2 == 1)
def meja():
    dasar("meja", (.34, .19, .08), .8, kunci=(1, .80, .56), e=.6); S.fit("round_wooden_table_01", (.18, .05, 0), height=.74); _kursi(-.66, .05, 90); _kursi(1.05, .05, -90); pt = K.mat_basic("pt", (.86, .84, .80), .25, coat=.4)
    K.cylinder("piring", (-.10, -.02, .752), .135, .012, pt, 64); K.cylinder("piring", (-.10, -.02, .762), .09, .012, K.mat_basic("mk", (.42, .17, .06), .5), 48); K.cylinder("gelas", (.16, -.16, .81), .035, .13, K.mat_glass("gl")); S.fit("ceramic_vase_02", (.42, .16, .745), height=.26)
    K.cylinder("kabel", (.14, .05, 3.9), .008, 3.6, K.mat_basic("kb", (.02, .02, .02))); K.cylinder("kap", (.14, .05, 2.10), .24, .15, K.mat_basic("kp", (.55, .36, .12), .3, .9)); K.sphere("bohlam", (.14, .05, 2.03), .07, K.mat_emit("bh", (1, .74, .42), 26)); K.light_spot("sp", (.14, .05, 2.0), (.14, .05, 0), 190, (1, .74, .44), 112, .6, .08); sinar((.14, .05, 0), (.14, .05, 2.0), 1.30, .2, (.9, .55, .26), .13)
def pintu():
    dasar("pintu", (.10, .08, .09), .5, kunci=(1, .84, .70), tepi=(1, .30, .18), e=.8); d = batu_m((.24, .23, .24)); k = K.mat_pbr("ky", "dark_wood", scale=.8, tint=(.55, .40, .34)); g = logam(); y = 2.6
    for s in (-1, 1):
        K.box("dinding", (s * 6.25, y + .3, 5), (10, .6, 10), d); K.box("daun", (s * .62, y + .12, 2.45), (1.22, .16, 4.9), k, .02); pilar(s * 1.75, y - .35, 5.6, .30, d, s + 4)
        for z in (1.0, 2.45, 3.9): K.box("panel", (s * .62, y + .02, z), (.86, .07, 1.14), k, .03); K.box("list", (s * .62, y + .035, z), (.94, .05, 1.22), g, .01)
        torus("gagang", (s * .17, y - .06, 1.18), .10, .016, g, (R(90), 0, 0))
    K.box("atas", (0, y + .3, 7.6), (3, .6, 5.4), d); K.box("ambang", (0, y - .05, 5.02), (2.9, .5, .26), d, .02); K.box("celah", (0, y + .14, 2.45), (.022, .05, 4.9), K.mat_emit("cl", MERAH, 30)); K.box("bawah", (0, y + .05, .012), (2.4, .05, .02), K.mat_emit("cb", MERAH, 24)); S.area((0, y - .3, .3), (0, 0, .6), 1.6, 70, MERAH); S.area((-2.6, -.6, 4.6), (0, y, 2.6), 1.4, 620, (1, .74, .50)); S.area((2.8, -.2, 3.2), (.4, y, 2.2), 1.0, 300, (1, .50, .34))
    for i in range(3): K.box("undak", (0, y - .65 + i * .22, .05 + i * .03), (4.2 - i * .4, .5, .10 + i * .06), d, .01)
def simpang():
    dasar("simpang", (.20, .25, .42), .9, kunci=(1, .86, .68), tepi=BIRU, pusat=(.5, .68)); em = K.mat_emit("jl", EMAS, 5.5); rd = K.mat_emit("jr", (.34, .42, .62), .55)
    for a, m, w in ((90, em, .035), (30, rd, .02), (150, rd, .02), (210, rd, .02), (330, rd, .02)):
        for s in (-1, 1): L = 30; c, q = math.cos(R(a)), math.sin(R(a)); K.box("jalan", (c * (L / 2 + .8) - q * s * .5, q * (L / 2 + .8) + c * s * .5, .006), (L, w, .012), m, rot=(0, 0, R(a)))
    torus("mawar", (0, 0, .01), .95, .016, logam()); torus("mawar", (0, 0, .01), 1.12, .007, logam())
    b = batu_m((.20, .21, .25)); [pilar(x, y, h, .22, b, i) for i, (x, y, h) in enumerate(((-3.6, 5, 2.6), (3.7, 5.4, 3.4), (-5.4, 9, 4), (5.6, 9.6, 3)))]
def jembatan():
    K.world_color((.012, .016, .028), .9); pendar("jembatan", (.50, .33, .22), 1.1, y=46, w=90, h=70, z=12, pusat=(.5, .60), lebar=.26); m = K.mat_pbr("lt", "marble_01", scale=.5, tint=(.24, .24, .27), rough_mult=.5); K.box("jembatan", (0, 18, -.15), (2.7, 46, .3), m); a = K.mat_basic("air", (.01, .014, .022), .06, .0, coat=1.0); K.plane("air", (0, 30, -2.2), (160, 110), a); g = logam(); tg = K.mat_basic("tg", (.05, .05, .055), .4, .7)
    for i in range(13):
        y = .9 + i * 2.6
        for s in (-1, 1): K.cylinder("tiang", (s * 1.25, y, .62), .022, 1.24, tg); K.sphere("lampu", (s * 1.25, y, 1.32), .085, K.mat_emit("lp", (1, .74, .42), 16)); (K.light_point("lp", (s * 1.25, y, 1.32), 16, (1, .72, .40), .08) if i < 6 else None)
    for s in (-1, 1): K.box("pagar", (s * 1.25, 18, .92), (.025, 45, .025), g)
    S.area((-2.3, -3.2, 3.4), (0, 0, 1.2), 1.5, 190, (1, .84, .64)); S.area((2.2, 2.0, 3.0), (0, 0, 1.3), .8, 130, EMAS)
def sorot():
    dasar("sorot", (.08, .09, .15), .6, kunci=(1, .92, .82), tepi=(.82, .88, 1), e=.45); k = K.mat_basic("tr", (.035, .035, .04), .5, .7); K.cylinder("podium", (0, .1, .03), 1.75, .06, K.mat_basic("pd", (.03, .03, .034), .22, .2, coat=.6), 96); torus("list", (0, .1, .06), 1.75, .014, K.mat_emit("ls", (.86, .90, 1), 3))
    K.box("rangka", (0, 2.6, 5.4), (9, .10, .10), k); K.box("rangka", (0, 2.6, 5.8), (9, .10, .10), k)
    for i, x in enumerate((-3.4, -2.05, -.7, .7, 2.05, 3.4)):
        t = Vector((x * .10, .05, .05)); o = Vector((x, 2.6, 5.2)); sinar(t, o, .62, .07, (.62, .70, .92), .26); q = K.cylinder("lampu", o, .15, .36, k); q.rotation_euler = (o - t).to_track_quat("Z", "Y").to_euler(); K.sphere("mata", o + (t - o).normalized() * .17, .12, K.mat_emit("mt", (.94, .97, 1), 40)); K.light_spot("sp", o, t, 320, (.92, .95, 1), 17, .4, .08)
def _topeng(x, y, z, s, m, hitam, senyum, rz=0, miring=0):
    n, k = 44, 34; P_, F = [], []
    for j in range(k + 1):
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / k * 2 - 1; w = math.sqrt(max(0, 1 - v * v)) * (.74 + .10 * v); xx, zz = u * w * .5, v * .66; d = math.sqrt(max(0, 1 - u * u * .92)) * math.sqrt(max(0, 1 - v * v * .80)) * .30
            d += .085 * math.exp(-(u / .15) ** 2 - ((v + .02) / .26) ** 2); d -= .05 * math.exp(-((abs(u) - .42) / .20) ** 2 - ((v - .22) / .10) ** 2); d -= .05 * math.exp(-(u / .42) ** 2 - ((v + .46 - senyum * .16 * u * u * 4) / .045) ** 2); P_.append((xx, -d, zz))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]; me = bpy.data.meshes.new("topeng"); me.from_pydata(P_, [], F); me.materials.append(m); me.materials.append(hitam); [setattr(p, "use_smooth", True) for p in me.polygons]
    for p in me.polygons:
        c = sum((Vector(P_[q]) for q in p.vertices), Vector()) / 4; v = c.z / .66; w = math.sqrt(max(1e-3, 1 - v * v)) * (.74 + .10 * v) * .5; u = c.x / w; su = abs(u) - .42
        if (su / .22) ** 2 + ((v - .22 - senyum * .05 * (1 - (su / .22) ** 2)) / .085) ** 2 < 1 or (abs(u) < .46 and abs(v + .46 - senyum * .16 * u * u * 4) < .035): p.material_index = 1
    o = bpy.data.objects.new("topeng", me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.scale = (s, s, s); o.rotation_euler = (0, R(miring), R(rz)); return o
def topeng():
    dasar("topeng", (.05, .04, .05), .3, kunci=(1, .84, .68), tepi=(1, .32, .20), e=.9); K.box("dinding", (0, 2.9, 5), (16, .3, 10), batu_m((.13, .125, .13))); pt, em, hm = K.mat_basic("tp", (.80, .77, .72), .35, coat=.4), logam(), K.mat_basic("th", (.004, .004, .005), .9); hi = K.mat_basic("tg", (.03, .03, .035), .25, .2, coat=.8); rg = random.Random(7)
    for j in range(8):
        for i in range(-5, 6):
            x = i * .78 + (.39 if j % 2 else 0); z = .55 + j * .74; _topeng(x, 2.66, z, .56 * rg.uniform(.9, 1.1), rg.choice((pt, pt, hi, em)), hm, rg.choice((-1, 1)), rg.uniform(-12, 12), rg.uniform(-9, 9))
    S.area((-3.2, .2, 4.2), (0, 2.8, 2.4), 1.2, 190, (1, .78, .54)); S.area((3.0, .6, .8), (.5, 2.8, 2.6), .8, 90, MERAH)
def gantung():
    dasar("gantung", (.24, .10, .16), .9, tepi=(1, .46, .30), pusat=(.5, .55)); b = batu_m((.20, .18, .20)); rg = random.Random(2); tl = K.mat_basic("tl", (.30, .24, .16), .9)
    for i in range(26): x, y = rg.uniform(-5, 5), rg.uniform(1.6, 9); K.cylinder("tali", (x, y, 6.2), .010, rg.uniform(5.5, 9.5), tl, 8)
    for x, y, k in ((-3.4, 4.6, 1), (3.5, 5.0, 2)): pilar(x, y, 7.5, .40, b, k)
def orbit(ambruk=False):
    m = dasar("orbit", (.14, .15, .34) if not ambruk else (.42, .11, .06), 1.0, lantai=(.15, .15, .18), halus=.45, tepi=BIRU if not ambruk else (1, .30, .15), pusat=(.5, .66)); g = logam(); b = batu_m((.22, .22, .25))
    for q, t in ((1.1, .012), (1.75, .016), (2.5, .012), (3.3, .016), (4.2, .012)): torus("cincin", (0, .3, .008), q, t, g)
    for i in range(24): a = 2 * math.pi * i / 24; K.box("garis", (math.cos(a) * 2.9, .3 + math.sin(a) * 2.9, .006), (.34 if i % 2 else .6, .012, .01), g, rot=(0, 0, a))
    for i in range(7):
        a = R(12 + i * 26); x, y = math.cos(a) * 5.2, 1.0 + math.sin(a) * 6.6
        if ambruk and i in (1, 3, 4): pilar(x, y, 1.6 + i * .3, .38, b, i, True); pilar(x * .62, y * .72, 3.6, .36, b, i + 9, True, (70, 110, 25)[i % 3])
        else: pilar(x, y, 6.5, .38, b, i, ambruk)
    if ambruk: puing(70, (-4, 4, -1.4, 6), 12, b, (.05, .34)); _retak(m, .8, 3.6, .010); K._bsdf(m).inputs["Emission Color"].default_value = (1, .20, .08, 1)
def batu():
    K.world_color((.016, .022, .038), .9); pendar("batu", (.66, .42, .20), 1.25, y=60, w=120, h=90, z=10, pusat=(.5, .60), lebar=.30); a = K.mat_basic("air", (.006, .010, .016), .05, 0, coat=1.0); nt = a.node_tree; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 90; n.inputs["Detail"].default_value = 4; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .10; nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], K._bsdf(a).inputs["Normal"]); K.plane("air", (0, 40, -.16), (200, 130), a); m = batu_m((.36, .35, .36)); g = logam()
    for i in range(18): y = -.5 + i * 1.08; x = .30 * math.sin(i * .55) * min(1, i / 6) * 1.5; K.cylinder("pijak", (x, y, -.07), .62, .14, m, 64, bevel=.02); torus("list", (x, y, .002), .60, .014, K.mat_emit("lsb", EMAS, 2.2))
    S.area((-2.4, -3.2, 3.4), (0, 0, 1.2), 1.5, 330, (1, .84, .66)); S.area((1.8, 3.0, 2.6), (0, 0, 1.2), 1.0, 190, (1, .66, .34))
def bangku():
    dasar("bangku", (.12, .16, .28), .8, kunci=(1, .84, .64), tepi=BIRU, e=.6); ky = K.mat_pbr("ky", "dark_wood", scale=1.0, tint=(.70, .50, .38)); bs = K.mat_basic("bs", (.03, .03, .035), .4, .8)
    for i in range(4): K.box("dudukan", (0, -.14 + i * .115, .455), (1.75, .10, .035), ky, .006); K.box("sandar", (0, .30 + i * .012, .60 + i * .115), (1.75, .03, .09), ky, .006)
    for s in (-.76, .76): K.box("kaki", (s, .04, .22), (.05, .44, .44), bs, .01); K.box("kaki", (s, .31, .62), (.05, .05, .72), bs, .01)
    K.cylinder("tiang", (1.18, .5, 1.45), .035, 2.9, bs); K.sphere("lampu", (1.18, .42, 2.86), .13, K.mat_emit("lp", (1, .76, .46), 20)); K.light_spot("sp", (1.1, .35, 2.84), (0, 0, .3), 420, (1, .76, .46), 74, .7, .10); sinar((.2, 0, 0), (1.14, .40, 2.8), 1.25, .10, (.9, .58, .30), .10); S.fit("island_tree_02", (-3.0, 4.2, 0), height=5.2)
def utuh():
    K.world_color((.05, .045, .06), .9); pendar("utuh", (.98, .60, .28), 1.25, y=90, w=190, h=150, z=18, pusat=(.5, .60), lebar=.26); m = K.mat_pbr("lt", "marble_01", scale=.5, tint=(.30, .28, .29), rough_mult=.5); K.cylinder("pelataran", (0, .5, -.25), 3.0, .5, m, 128, bevel=.03); g = logam(); [torus("list", (0, .5, .004), q, t, g) for q, t in ((2.9, .02), (2.1, .010), (1.2, .010))]; _retak(m, .7, 3.6, .008)
    aw = K.mat_basic("aw", (.90, .82, .80), 1.0); K._bsdf(aw).inputs["Subsurface Weight"].default_value = .5; medan("awan", lambda x, y: -4.4 + 1.9 * abs(fr(x * .05, y * .07, 5, 2.0)) + .8 * abs(fr(x * .2, y * .24, 5, 7.0)) + .16 * fr(x * .9, y * 1.1, 4, 1.0), np.arange(-70, 71, .55), np.arange(2, 88, .55), aw)
    K.light_sun((78, 0, 176), 2.6, (1, .66, .38), 2); S.area((-2.5, -3.2, 3.4), (0, 0, 1.2), 1.5, 200, (1, .86, .70)); S.area((2.4, 2.4, 3.0), (0, 0, 1.3), 1.0, 170, EMAS)
_k = dict(exp=.55, bloom=.45); C = lambda x=0, y=-4.2, z=1.25, t=(0, 1, 1.42), l=24, d=None, f=4.0: dict(loc=(x, y, z), tgt=t, lens=l, dof=d or abs(y) + .1, f=f, m=2.0)
for n, q, c in (("cermin", cermin, C(0, -4.3, 1.15, (0, 1, 1.45))), ("arena", arena, C(-.6, -4.0, .62, (.05, 1, 1.50), 23)), ("kosong", kosong, C(.5, -5.2, 2.55, (0, 1.6, 1.05), 22)), ("kosong_dekat", kosong, C(-.55, -2.5, 1.25, (.02, 1, 1.02), 25, f=2.6)), ("sumur", sumur, C(.2, -2.25, .55, (0, .6, 1.62), 17, 2.3, 5.6)), ("tempa", tempa, C(.5, -4.0, .80, (0, 1, 1.45), 24)),
                ("meja", meja, C(-.25, -3.3, 1.35, (.10, 1, 1.15), 25)), ("pintu", pintu, C(0, -4.6, .85, (0, 1, 1.85), 22)), ("simpang", simpang, C(0, -4.2, 1.9, (0, 1.4, 1.15), 23)), ("jembatan", jembatan, C(-.35, -4.2, 1.45, (.05, 1.6, 1.38), 24)), ("sorot", sorot, C(0, -4.6, .70, (0, 1, 1.75), 22)), ("topeng", topeng, C(.25, -3.6, 1.35, (0, 1, 1.55), 24)),
                ("gantung", gantung, C(.35, -4.2, 1.0, (0, 1, 1.62), 23)), ("orbit", orbit, C(0, -5.0, 1.75, (0, 1, 1.55), 22)), ("runtuh", lambda: orbit(True), C(-.5, -3.7, .70, (0, 1, 1.45), 24)), ("batu", batu, C(.25, -4.4, 1.75, (0, 3, 1.15), 24)), ("bangku", bangku, C(.1, -3.7, 1.15, (.08, 1, 1.18), 25)), ("utuh", utuh, C(0, -5.0, 1.05, (0, 1, 1.72), 22))):
    V[n] = (q, c, dict(_k))
