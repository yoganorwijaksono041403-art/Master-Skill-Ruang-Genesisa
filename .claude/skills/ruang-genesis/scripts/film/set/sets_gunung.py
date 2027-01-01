"""PENDAKIAN: satu gunung yang sama dari lereng sampai puncak (3D realistis). Dipakai saat narasi berbicara tentang perjuangan, ambisi, bertahan, dan pencapaian.
gunung:lereng   jalur menanjak ke kanan (kemiringan 0,55; tokoh pada z = 0,55 x), puncak berbendera terlihat jauh di kanan atas
gunung:lereng_jauh  jalur yang sama dilihat lebih lebar dan rendah: jarak yang masih harus ditempuh
gunung:tebing   undakan batu setinggi 0,62 m di x = 0,25: penolong berdiri di atas (z = .62), pendaki di bawah (z = 0)
gunung:puncak   dataran sempit di atas lautan awan saat matahari terbit; tokoh di (0, 0)"""
import bpy, math, random
import numpy as np
from mathutils import noise, Vector
import sets_ll as S, envkit as K
R = math.radians; V = {}; MIRING = .55
def fr(x, y, n=6, s=0.0): return noise.fractal(Vector((x + s, y - s, s * .37)), .9, 2.1, n)
def gerigi(x, y, n=7, s=0.0): return noise.ridged_multi_fractal(Vector((x + s, y + s, s)), .95, 2.05, n, 1.0, 2.0)
def h01(a, b, v): u = min(1.0, max(0.0, (v - a) / (b - a))); return u * u * (3 - 2 * u)
def kabut(m, col, jarak, awal=0.0, kuat=1.0):
    """udara: makin jauh dari kamera makin melebur ke warna langit (tanpa volume, jadi tanpa bintik)"""
    nt = m.node_tree; o = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"); asal = o.inputs[0].links[0].from_socket; cd, r, e, mx = nt.nodes.new("ShaderNodeCameraData"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader")
    a = nt.nodes.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[1].default_value = awal; a.use_clamp = False; d = nt.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = -jarak; mxm = nt.nodes.new("ShaderNodeMath"); mxm.operation = "MAXIMUM"; mxm.inputs[1].default_value = 0
    nt.links.new(cd.outputs["View Distance"], a.inputs[0]); nt.links.new(a.outputs[0], mxm.inputs[0]); nt.links.new(mxm.outputs[0], d.inputs[0]); r.operation = "EXPONENT"; nt.links.new(d.outputs[0], r.inputs[0]); q = nt.nodes.new("ShaderNodeMath"); q.operation = "SUBTRACT"; q.inputs[0].default_value = 1; nt.links.new(r.outputs[0], q.inputs[1])
    e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = kuat; nt.links.new(q.outputs[0], mx.inputs[0]); nt.links.new(asal, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def salju(m, tinggi, lebar=1.2):
    """salju menempel di tempat landai dan tinggi"""
    nt = m.node_tree; b = K._bsdf(m); g = nt.nodes.new("ShaderNodeNewGeometry"); sp, sn = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], sp.inputs[0]); nt.links.new(g.outputs["Normal"], sn.inputs[0])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .9; n.inputs["Detail"].default_value = 8; nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    def mm(op, x, y):
        q = nt.nodes.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: nt.links.new(v, q.inputs[i])
        return q.outputs[0]
    k = mm("DIVIDE", mm("SUBTRACT", mm("ADD", sp.outputs[2], mm("MULTIPLY", mm("SUBTRACT", n.outputs[0], .5), lebar * 5)), tinggi), lebar); k2 = mm("MULTIPLY", mm("SUBTRACT", sn.outputs[2], .56), 5); mk = nt.nodes.new("ShaderNodeClamp"); nt.links.new(mm("MULTIPLY", nt_c(nt, k), nt_c(nt, k2)), mk.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixRGB"); mx.inputs[2].default_value = (.86, .90, .96, 1); a = b.inputs["Base Color"].links[0].from_socket; nt.links.new(mk.outputs[0], mx.inputs[0]); nt.links.new(a, mx.inputs[1]); nt.links.new(mx.outputs[0], b.inputs["Base Color"]); return m
def nt_c(nt, s): q = nt.nodes.new("ShaderNodeClamp"); nt.links.new(s, q.inputs[0]); return q.outputs[0]
def medan(nama, f, xs, ys, mat, ubin=2.4, pilih=None):
    """permukaan dari fungsi tinggi f(x, y); tekstur diproyeksikan menurut arah hadap sehingga dinding curam tidak molor"""
    nx, ny = len(xs), len(ys); P = [(x, y, f(x, y)) for y in ys for x in xs]; F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new(nama); me.from_pydata(P, [], F); me.update(); uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal; p.use_smooth = True
        for li in p.loop_indices: x, y, z = P[me.loops[li].vertex_index]; uv.data[li].uv = (x / ubin, y / ubin) if abs(n.z) > .62 else (x / ubin, z / ubin) if abs(n.y) > abs(n.x) else (y / ubin, z / ubin)
    o = bpy.data.objects.new(nama, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); return o
def bendera(x, y, z, t=2.4, w=(.82, .10, .06)):
    m = K.mat_basic("tiang", (.55, .5, .42), .4, .6); K.cylinder("tiang", (x, y, z + t / 2), .035, t, m); kn = K.mat_basic("kain", w, .8, emission=w, estr=.35); n = 16; P, F = [], []
    for i in range(n + 1):
        for j in range(2): u = i / n; P.append((x + u * t * .62, y + .10 * u * math.sin(u * 7), z + t - .04 - j * t * .36 - .10 * u * math.sin(u * 5 + .6)))
    for i in range(n): F.append((i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1))
    me = bpy.data.meshes.new("kain"); me.from_pydata(P, [], F); me.materials.append(kn); [setattr(p, "use_smooth", True) for p in me.polygons]; bpy.context.scene.collection.objects.link(bpy.data.objects.new("kain", me))
def puncak_jauh(x, y, r=13.0, t=19.0):
    d = math.hypot(x - 6.2, (y - 23) * .8) / r; return t * math.exp(-1.55 * d ** 1.05) * (.86 + .20 * gerigi(x * .16, y * .16, 7, 3.1))
def langit(hdri, rot, k, bg, surya, e, col): K.world_hdri(hdri, k, rot, "4k", bg); K.light_sun(surya, e, col, 1.2)
def batu(xs, benih, z):
    r = random.Random(benih)
    for nm, (x, y), s in xs: S.fit(nm, (x, y, z(x, y) - s * .16), rz=r.uniform(0, 360), size=s)
HAZE = (.40, .47, .58)
def _lereng_h(x, y):
    jl = MIRING * max(-7.0, min(6.5, x)); t = math.exp(-(y / .62) ** 2)          # jalur: rata melintang di y = 0
    kasar = .20 * fr(x * .55, y * .55, 7, 1.7) + .07 * fr(x * 2.3, y * 2.3, 5, 4.2); undak = .05 * math.sin(x * 9 + 1.3 * fr(x, y, 2)) * t
    belakang = 1.5 * h01(.7, 4.2, y) * (.55 + .5 * gerigi(x * .33, y * .33, 6, 8.0)) - 5.5 * h01(4.6, 11, y); depan = -1.9 * h01(-.6, -4.5, y)
    jl *= 1 - .45 * h01(.8, 5, y); return jl + kasar * (1 - .82 * t) + undak * .5 + belakang + depan
def lereng():
    langit("champagne_castle_1", 205, .62, .50, (52, 8, -52), 3.6, (1, .88, .72))
    tn = kabut(K.mat_pbr("tn", "rocky_trail", scale=1.0, tint=(.98, .92, .86), bump=1.0), HAZE, 95, 3)
    medan("lereng", _lereng_h, np.arange(-8, 8.01, .055), np.concatenate([np.arange(-6, 3.4, .055), np.arange(3.4, 11, .14)]), tn, 2.0)
    jh = kabut(salju(K.mat_pbr("jh", "aerial_rocks_02", scale=1.0, tint=(.62, .60, .62), bump=1.0), 7.0, 2.2), HAZE, 62, 4, .95)
    medan("puncak", lambda x, y: -4.5 + puncak_jauh(x, y) + 1.4 * fr(x * .12, y * .12, 7, 6.0), np.arange(-26, 40, .20), np.arange(10, 52, .24), jh, 7.0)
    jh2 = kabut(salju(K.mat_pbr("jh2", "aerial_rocks_02", scale=1.0, tint=(.55, .57, .64), bump=1.0), 17.0, 5.0), HAZE, 85, 4, .98)
    medan("jauh", lambda x, y: -16 + 30 * gerigi(x * .016, y * .016, 7, 2.6) * (.55 + .45 * h01(60, 120, y)) - 12 * math.exp(-((x - 14) / 26) ** 2), np.arange(-120, 150, 1.0), np.arange(58, 170, 1.2), jh2, 22.0)
    Z = [puncak_jauh(6.2 + a * .2, 23 + b * .24) + 1.4 * fr((6.2 + a * .2) * .12, (23 + b * .24) * .12, 7, 6.0) - 4.5 for a in range(-6, 7) for b in range(-6, 7)]; i = max(range(len(Z)), key=Z.__getitem__); bendera(6.2 + (i // 13 - 6) * .2, 23 + (i % 13 - 6) * .24, Z[i] - .15, 3.0)
    batu([("namaqualand_boulder_02", (-2.2, 1.15), 1.0), ("namaqualand_boulder_05", (1.9, 1.35), 1.3), ("rock_moss_set_01", (-3.1, -1.5), .8), ("namaqualand_boulder_04", (3.4, .95), .9), ("rock_07", (.75, -.95), .32), ("namaqualand_boulder_03", (-3.6, -.9), .8)], 5, _lereng_h); S.area((-3, -4, 5), (0, 0, 1), 3, 190, (1, .90, .78))
def _tebing_h(x, y):
    und = .62 * h01(.20, .30, x + .03 * fr(y * 1.5, 3, 4)) + .35 * h01(2.2, 2.5, x) + .9 * h01(3.4, 5.0, x) - .45 * h01(-1.4, -3.6, x); t = math.exp(-(y / .8) ** 2)
    return und + (.16 * fr(x * .7, y * .7, 7, 2.2) + .05 * fr(x * 2.6, y * 2.6, 5, 1.1)) * (1 - .8 * t) + 3.4 * h01(.9, 3.4, y) * (.5 + .45 * gerigi(x * .4, y * .4, 6, 5.5)) - 1.6 * h01(-.8, -4, y)
def tebing():
    langit("champagne_castle_1", 150, .60, .52, (50, 6, -38), 3.4, (1, .86, .70)); tn = kabut(K.mat_pbr("tn", "cliff_side", scale=1.0, tint=(.95, .90, .86), bump=1.0), HAZE, 90, 3)
    medan("tebing", _tebing_h, np.arange(-6, 7.01, .045), np.concatenate([np.arange(-5, 3.6, .045), np.arange(3.6, 7, .14)]), tn, 2.2)
    batu([("namaqualand_boulder_05", (-1.7, 1.0), 1.1), ("rock_moss_set_01", (1.75, .95), .9), ("namaqualand_boulder_03", (-.9, -1.3), .6)], 8, _tebing_h); S.area((-3, -4, 4), (0, 0, 1), 3, 170, (1, .90, .78))
def _puncak_h(x, y):
    d = math.hypot(x * .8, (y - .1) * .9); return -3.6 * h01(1.5, 4.6, d) - 13 * h01(3.6, 8.5, d) + (.17 * fr(x * .6, y * .6, 7, 9.1) + .05 * fr(x * 2.4, y * 2.4, 5, 3.3)) * h01(.25, 1.3, d) * 1.2
def puncak():
    HZ = (.86, .50, .46); langit("kiara_1_dawn", 24, 1.2, .52, (76, 0, 172), 4.0, (1, .62, .36)); tn = salju(K.mat_pbr("tn", "rock_face", scale=1.0, tint=(.98, .90, .84), bump=1.0), .55, .3); kabut(tn, HZ, 200, 6)
    medan("puncak", _puncak_h, np.arange(-10, 10.01, .06), np.arange(-7, 10, .06), tn, 2.0)
    aw = K.mat_basic("aw", (.93, .88, .88), 1.0); b = K._bsdf(aw); b.inputs["Subsurface Weight"].default_value = .6; b.inputs["Subsurface Radius"].default_value = (3, 2, 2); kabut(aw, HZ, 190, 20, .80)          # lautan awan di bawah puncak
    medan("awan", lambda x, y: -11.5 + 2.6 * abs(fr(x * .035, y * .05, 5, 2.0)) + 1.1 * abs(fr(x * .14, y * .18, 5, 7.0)) + .22 * fr(x * .7, y * .9, 4, 1.0), np.arange(-130, 131, .9), np.arange(4, 210, .9), aw)
    jh = kabut(salju(K.mat_pbr("jh", "aerial_rocks_02", scale=1.0, tint=(.52, .50, .58), bump=1.0), -2.0, 4.0), HZ, 170, 10, .62); medan("jauh", lambda x, y: -24 + 34 * gerigi(x * .017, y * .017, 7, 9.4) * h01(48, 95, y) * (.30 + .62 * min(1, abs(x - 8) / 55)), np.arange(-130, 131, 1.0), np.arange(46, 190, 1.2), jh, 22.0)
    K.sphere("surya", (9, 185, 13), 4.0, K.mat_emit("surya", (1, .52, .20), 11))
    batu([("namaqualand_boulder_04", (-1.7, .9), .8), ("rock_moss_set_01", (1.65, .7), .7), ("namaqualand_boulder_03", (1.2, -1.2), .5)], 3, _puncak_h); S.area((-2.6, -4, 3), (0, 0, 1), 2.4, 110, (1, .84, .74))
V["lereng"] = (lereng, dict(loc=(-.75, -5.0, .75), tgt=(.80, 2.0, 2.05), lens=24, dof=5.4, f=5.6, m=2.0), dict(exp=.15, bloom=.25))
V["lereng_jauh"] = (lereng, dict(loc=(-2.0, -5.6, .10), tgt=(1.05, 2.0, 2.05), lens=20, dof=6.2, f=5.6, m=2.0), dict(exp=.15, bloom=.25))
V["lereng_dekat"] = (lereng, dict(loc=(-1.25, -3.7, .35), tgt=(.95, 2.0, 1.95), lens=24, dof=4.0, f=4.5, m=2.0), dict(exp=.15, bloom=.25))
V["tebing"] = (tebing, dict(loc=(-.65, -3.9, .75), tgt=(.12, .6, 1.22), lens=24, dof=3.9, f=4.0, m=2.0), dict(exp=.10, bloom=.25))
V["puncak"] = (puncak, dict(loc=(-.50, -3.8, .85), tgt=(.12, 1.0, 1.40), lens=24, dof=4.2, f=4.0, m=2.0), dict(exp=-.10, bloom=.75))
V["puncak_dekat"] = (puncak, dict(loc=(.55, -3.0, 1.05), tgt=(-.05, 1.0, 1.38), lens=26, dof=3.0, f=2.8, m=2.0), dict(exp=-.10, bloom=.75))
