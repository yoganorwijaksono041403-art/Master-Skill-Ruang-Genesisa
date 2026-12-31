"""Set 3D episode 'Bertahun-Tahun Bersamamu'. python sets.py parkir|jajar|toko [--preview]"""
import sys, argparse, random, math
from pathlib import Path
sys.argv, _av = sys.argv[:1], sys.argv
import sets_umur20 as U
sys.argv = _av
from sets_ll import *
import sets_ll as S
import mobil2 as KD
import numpy as np
U.P = P; REF = ASET / "mobil"; KJ = RG / "assets/cache/mobil"; KJ.mkdir(parents=True, exist_ok=True)
EM = lambda n, c, s: K.mat_emit(n, c, s)


def lathe(nm, prof, mat, n=160, gel=None, loc=(0, 0, 0), sx=1., sy=1., rz=0):
    """prof: [(r, z)], gel(theta, t) -> pengali radius (lipatan kain)"""
    v, f, m = [], [], len(prof)
    for i in range(n):
        a = 2 * math.pi * i / n
        for j, (r, z) in enumerate(prof): q = r * (gel(a, j / (m - 1)) if gel else 1); v.append((q * math.cos(a) * sx, q * math.sin(a) * sy, z))
    for i in range(n):
        for j in range(m - 1): f.append((i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1))
    me = bpy.data.meshes.new(nm); me.from_pydata(v, [], f); me.materials.append(mat); me.shade_smooth(); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler[2] = R(rz); return o


def halus(pts, n=60):
    from scipy.interpolate import PchipInterpolator
    p = np.array(pts, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, t[-1], n); return list(zip(PchipInterpolator(t, p[:, 0])(u), PchipInterpolator(t, p[:, 1])(u)))


def m_renda(nm, tint=(.90, .87, .82), pola=1.0):
    """satin/tulle putih dengan bordir renda timbul (pola prosedural)"""
    m = bpy.data.materials.get(nm)
    if m: return m
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*tint, 1); b.inputs["Roughness"].default_value = .42; b.inputs["Sheen Weight"].default_value = .5; b.inputs["Subsurface Weight"].default_value = .15
    tc = N.new("ShaderNodeTexCoord"); w = N.new("ShaderNodeTexVoronoi"); w.feature = "SMOOTH_F1"; w.inputs["Scale"].default_value = 17; ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 9; ns.inputs["Detail"].default_value = 6; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[0].default_value = .18; L.new(tc.outputs["Object"], mx.inputs[6]); L.new(ns.outputs["Color"], mx.inputs[7]); L.new(tc.outputs["Object"], ns.inputs[0]); L.new(mx.outputs[2], w.inputs[0])
    rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .30; rp.color_ramp.elements[1].position = .42; rp.color_ramp.elements[0].color = (1, 1, 1, 1); rp.color_ramp.elements[1].color = (0, 0, 0, 1); L.new(w.outputs[0], rp.inputs[0]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .7 * pola; bp.inputs["Distance"].default_value = .012; L.new(rp.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    c = N.new("ShaderNodeMix"); c.data_type = "RGBA"; L.new(rp.outputs[0], c.inputs[0]); c.inputs[6].default_value = (*[t * .80 for t in tint], 1); c.inputs[7].default_value = (*tint, 1); L.new(c.outputs[2], b.inputs["Base Color"]); return m


def gaun(x, y, z, s=1.0, rz=0):
    """gaun pengantin ballgown di manekin: korset, rok berlapis berlipat, lengan renda, kerudung tulle, tiara"""
    rnd = np.random.default_rng(4); ph = rnd.uniform(0, 6.28, 9); fr = [9, 13, 17, 23, 29, 5, 37, 11, 19]; amp = [.05, .045, .03, .022, .016, .045, .010, .03, .02]
    def lip(a, t): k = (1 - t) ** 1.0; return 1 + k * sum(q * math.sin(f * a + p + .6 * math.sin(3 * a + p)) for q, f, p in zip(amp, fr, ph)) * .75
    rd, sat = m_renda("renda"), m_renda("satin_putih", (.93, .91, .87), .35); kul = K.mat_basic("manekin", (.78, .74, .68), .45)
    g = [lathe("rok", halus([(.98 * s, .0), (.93 * s, .10 * s), (.80 * s, .36 * s), (.60 * s, .68 * s), (.36 * s, .93 * s), (.165 * s, 1.07 * s), (.140 * s, 1.11 * s)]), rd, 420, lip, (x, y, z), 1, .92, rz)]
    g.append(lathe("rok2", halus([(1.02 * s, .0), (.98 * s, .06 * s), (.86 * s, .28 * s), (.70 * s, .52 * s)]), sat, 420, lambda a, t: lip(a + .21, t) * .985, (x, y, z), 1, .92, rz))
    g.append(lathe("korset", halus([(.140 * s, 1.10 * s), (.145 * s, 1.16 * s), (.172 * s, 1.28 * s), (.186 * s, 1.36 * s), (.176 * s, 1.42 * s), (.150 * s, 1.455 * s)]), rd, 128, lambda a, t: 1 + .05 * max(0, math.sin(-a)) * math.sin(math.pi * t) * (1 + .5 * abs(math.cos(a))), (x, y, z), 1.06, .78, rz))
    g.append(lathe("bahu", halus([(.150 * s, 1.44 * s), (.158 * s, 1.475 * s), (.125 * s, 1.52 * s), (.062 * s, 1.555 * s), (.050 * s, 1.60 * s), (.050 * s, 1.66 * s), (.0, 1.665 * s)]), kul, 96, None, (x, y, z), 1.15, .75, rz))
    for sd in (-1, 1):
        cu = bpy.data.curves.new("lengan", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .040 * s; cu.bevel_resolution = 8; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        for bp, p, r in zip(sp.bezier_points, ((sd * .165, .0, 1.475), (sd * .235, -.02, 1.27), (sd * .20, -.09, 1.05)), (1.25, 1.0, .72)): bp.co = [q * s for q in p]; bp.radius = r; bp.handle_left_type = bp.handle_right_type = "AUTO"
        cu.materials.append(rd); o = bpy.data.objects.new("lengan", cu); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = R(rz)
    krs = K.mat_basic("kristal", (.95, .97, 1), .05, .3, coat=1)
    for i in range(26): a = 2 * math.pi * i / 26; K.sphere("pinggang", (x + math.cos(a) * .148 * s, y + math.sin(a) * .115 * s, z + 1.115 * s), .009 * s, krs, seg=10)
    # tiara + kerudung tembus pandang yang jatuh ke lantai
    for i in range(15): a = math.pi * i / 14 + math.pi; h = .035 + .055 * math.sin(math.pi * i / 14) ** 2; K.cylinder("tiara", (x + math.cos(a) * .062 * s, y + math.sin(a) * .062 * s, z + (1.665 + h / 2) * s), .0035 * s, h * s, krs, 8); K.sphere("tp", (x + math.cos(a) * .062 * s, y + math.sin(a) * .062 * s, z + (1.665 + h) * s), .007 * s, krs, seg=10)
    tu = bpy.data.materials.new("tulle"); tu.use_nodes = True; b = tu.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.95, .94, .92, 1); b.inputs["Alpha"].default_value = .20; b.inputs["Roughness"].default_value = .8
    v, f = [], []; A, B = 70, 40
    for j in range(B + 1):
        t = j / B
        for i in range(A + 1): u = i / A * 2 - 1; r = (.07 + .95 * t ** 1.15) * (1 + .05 * math.sin(u * 26) * t + .03 * math.sin(u * 43 + 1) * t); a = math.pi / 2 + u * (1.45 - .25 * t); v.append((r * math.cos(a) * s * 1.02, (r * math.sin(a) * .98 + .02) * s, (1.67 - 1.665 * t ** 1.25) * s))
    for j in range(B):
        for i in range(A): f.append((j * (A + 1) + i, j * (A + 1) + i + 1, (j + 1) * (A + 1) + i + 1, (j + 1) * (A + 1) + i))
    me = bpy.data.meshes.new("kerudung"); me.from_pydata(v, [], f); me.materials.append(tu); me.shade_smooth(); o = bpy.data.objects.new("kerudung", me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = R(rz)


def jas(x, y, z, s=1.0):
    """setelan jas hitam di manekin tanpa kepala: jas, kerah satin, kemeja putih, dasi kupu-kupu, celana, sepatu"""
    w = K.mat_basic("wol", (.012, .012, .014), .72); st = K.mat_basic("satin_h", (.02, .02, .023), .22, coat=.4); pu = K.mat_basic("kemeja", (.86, .85, .82), .6); kul = K.mat_basic("manekin", (.78, .74, .68), .45)
    lathe("jas", halus([(.235, .80), (.232, .92), (.205, 1.08), (.232, 1.28), (.240, 1.40), (.215, 1.49), (.12, 1.545), (.07, 1.56)]), w, 96, None, (x, y, z), s, .58 * s)
    lathe("leher", [(.062, 1.54), (.060, 1.63), (0, 1.635)], pu, 48, None, (x, y, z), s, .9 * s)
    for sd in (-1, 1):
        for nm, pts, r0, r1, mm in (("tgn", ((sd * .215, 0, 1.45), (sd * .30, .0, 1.15), (sd * .295, -.05, .86)), .066, .046, w), ("mst", ((sd * .295, -.05, .87), (sd * .295, -.052, .85), (sd * .294, -.054, .82)), .036, .036, pu), ("kaki", ((sd * .105, 0, .86), (sd * .115, -.01, .45), (sd * .12, .0, .06)), .100, .072, w)):
            cu = bpy.data.curves.new(nm, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 8; cu.use_fill_caps = True; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
            for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)): bp.co = [q * s for q in p]; bp.radius = (r0 + (r1 - r0) * i / 2) * s; bp.handle_left_type = bp.handle_right_type = "AUTO"
            cu.materials.append(mm); o = bpy.data.objects.new(nm, cu); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z)
        o = K.sphere("spt", (x + sd * .12, y - .07, z + .045), .06, K.mat_basic("spt", (.008, .008, .009), .08, coat=1)); (o or bpy.context.object).scale = (.85, 2.1, .75)
    def pl(nm, pts, mm, dy): me = bpy.data.meshes.new(nm); me.from_pydata([(a * s, -(dy + .0) * s, b * s) for a, b in pts], [], [tuple(range(len(pts)))]); me.materials.append(mm); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .006
    pl("kmj", [(-.075, 1.52), (.075, 1.52), (.0, 1.14)], pu, .142)
    for sd in (-1, 1): pl("lapel", [(sd * .062, 1.55), (sd * .125, 1.42), (sd * .098, 1.375), (sd * .118, 1.35), (sd * .0, 1.12), (sd * .012, 1.18)], st, .148); pl("kk", [(0, 1.525), (sd * .055, 1.548), (sd * .055, 1.502)], st, .156)
    for zz in (1.09, 1.02): K.cylinder("kc", (x, y - .128 * s, z + zz * s), .010, .008, st, 24, rot=(R(90), 0, 0))
    pl("saku", [(.085, 1.335), (.15, 1.335), (.142, 1.365), (.125, 1.352), (.108, 1.372), (.094, 1.35)], pu, .142)


def toko(x0=3.05, x1=8.95):
    """toko pakaian pengantin: fasad batu gelap, garis lampu hangat, etalase, papan nama bercahaya"""
    mar = K.mat_pbr("marmer_h", "marble_01", scale=.5, tint=(.07, .068, .072), rough_mult=.30); bk = K.mat_basic("blk", (.016, .016, .018), .35, .5); em = K.mat_gold("em", .24); cx = (x0 + x1) / 2; hg = EM("strip", (1, .74, .44), 9)
    K.box("tp", (cx, .10, 4.35), (x1 - x0, .42, 2.5), mar); K.box("tl", (x0 + .22, .10, 1.55), (.44, .42, 3.1), mar); K.box("tr", (x1 - .22, .10, 1.55), (.44, .42, 3.1), mar); K.box("alas", (cx, .06, .14), (x1 - x0, .48, .28), mar, .01); K.box("al2", (cx, -.17, .27), (x1 - x0 - .8, .03, .03), em)
    for x in (x0 + .47, x1 - .47): K.box("st", (x, -.13, 1.65), (.025, .02, 2.72), hg)
    K.box("sth", (cx, -.13, 3.06), (x1 - x0 - .9, .02, .025), hg)
    for x in (x0 + .5, 6.95, x1 - .5): K.box("kus", (x, .02, 1.7), (.07, .12, 2.8), bk)
    gl = K.mat_basic("gls_t", (.6, .6, .6), .015, 0, alpha=.05, coat=1); K.box("gt", (cx, .05, 1.7), (x1 - x0 - 1, .012, 2.75), gl); K.box("hdl", (7.12, -.06, 1.3), (.03, .04, .9), em)
    U.teks("GENESIS", (cx, -.125, 4.36), .80, EM("nama", (1, .72, .38), 6.5)); U.teks("WEDDING COLLECTION", (cx, -.125, 3.72), .285, EM("nama2", (1, .74, .44), 5.5))
    for s in (-1, 1): K.box("gr", (cx + s * 1.9, -.12, 5.3), (1.1, .012, .018), em); K.box("gr", (cx + s * 2.2, -.12, 3.45), (.8, .012, .018), em)
    # mahkota kecil di atas nama
    for i, h in enumerate((.17, .23, .30, .23, .17)): K.cylinder("mk", (cx - .24 + i * .12, -.12, 5.16 + h / 2), .013, h, em, 12); K.sphere("mk", (cx - .24 + i * .12, -.12, 5.18 + h), .026, em, seg=16)
    K.box("mk", (cx, -.12, 5.15), (.56, .03, .045), em)
    # interior
    K.box("lt", (cx, 2.4, .20), (x1 - x0, 4.4, .12), K.mat_pbr("lt_t", "marble_01", scale=.8, tint=(.72, .66, .60), rough_mult=.35)); K.box("bk", (cx, 4.5, 1.8), (x1 - x0, .1, 3.4), K.mat_pbr("ps", "painted_plaster_wall", scale=.7, tint=(.62, .53, .44), bump=.3)); K.box("sa", (x0 + .1, 2.4, 1.8), (.1, 4.4, 3.4), plaster((.55, .47, .40))); K.box("sb", (x1 - .1, 2.4, 1.8), (.1, 4.4, 3.4), plaster((.55, .47, .40))); K.box("pf", (cx, 2.4, 3.24), (x1 - x0, 4.4, .08), K.mat_basic("pf", (.62, .56, .50), .7))
    for y in (1.0, 2.7): K.box("lis", (cx, y, 3.19), (x1 - x0 - 1.2, .05, .02), EM("strip2", (1, .80, .56), 11))
    K.cylinder("pan", (4.95, 1.25, .31), 1.18, .12, K.mat_pbr("lt_t", "marble_01", scale=.8, tint=(.72, .66, .60), rough_mult=.35), 96, bevel=.01); K.cylinder("pan2", (4.95, 1.25, .28), 1.20, .05, em, 96)
    gaun(4.95, 1.25, .37, 1.13, -8); jas(6.42, 1.05, .26, 1.14)
    # rak gaun belakang
    K.box("rk", (6.4, 3.9, 2.15), (4.2, .03, .03), em)
    for i in range(24): xx = 4.4 + i * .17; lathe("gg", halus([(.16, .55), (.13, 1.0), (.07, 1.45), (.085, 1.75), (.05, 2.0), (.01, 2.12)], 20), m_renda("satin_putih", (.93, .91, .87), .35), 36, lambda a, t: 1 + .14 * (1 - t) * math.sin(7 * a), (xx, 3.9, 0), .42, 1.3)
    # lampu gantung kristal
    kr = K.mat_basic("kristal", (.95, .97, 1), .05, .3, coat=1); bl = EM("lilin", (1, .80, .5), 40)
    for r, z, n in ((.42, 2.62, 18), (.28, 2.80, 12), (.14, 2.95, 7)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.010, location=(6.0, 2.2, z)); bpy.context.object.data.materials.append(em)
        for i in range(n):
            a = 2 * math.pi * i / n; px, py = 6.0 + r * math.cos(a), 2.2 + r * math.sin(a); K.sphere("ll", (px, py, z + .055), .016, bl, seg=10)
            for k in range(3): K.sphere("kr", (px, py, z - .05 - k * .045), .013, kr, seg=8)
    fit("ceramic_vase_02", (7.6, 1.2, .26), height=.5); fit("potted_plant_04", (x0 - .10, -.62, .05), height=1.25); fit("potted_plant_04", (x1 + .15, -.62, .05), height=1.25)
    for tx, ty, tz, e in ((4.95, 1.25, 1.2, 230), (6.42, 1.05, 1.1, 260), (4.95, 1.4, .6, 90)): spot((tx - .3, .15, 3.05), (tx, ty, tz), e * .8, (1, .86, .68), 60, .08)
    area((cx, 2.0, 3.1), (cx, 2.2, 0), 2.6, 210, (1, .80, .58)); area((cx, -.3, 2.9), (cx, -3.4, 0), 3.4, 55, (1, .74, .46)); area((cx, -1.0, 4.4), (cx, -.1, 4.3), 2.4, 22, (1, .76, .5))


def mobil(n, x, y, rz, nyala=1.0, pintu=None, belok=0, jarak=0.):
    r = KD.buat(n, str(REF), str(KJ), nyala); r.location = (x, y, -.07); r.rotation_euler[2] = R(rz); KD.atur(r, jarak=jarak, belok=belok, pintu=pintu); h = {"m3": .68, "innova": .88}.get(n, .8)
    if nyala > .3:
        for s in (-1, 1): l = K.light_spot("sorot", (s * .68, -2.5, h), (s * 1.4, -11, .0), 120, (.92, .96, 1), 74, 1.0, .05); l.parent = r
    return r


def lingkungan():
    """parkiran + fasad kafe + toko pengantin, tanpa mobil"""
    U.s_luar.__globals__["fit"] = lambda a, *k, **q: [] if a == "covered_car" else fit(a, *k, **q)
    U.s_luar()
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name.startswith("w2"): bpy.data.objects.remove(o)
    br = K.mat_pbr("br", "red_brick_03", scale=.7, tint=(.30, .25, .22)); K.box("w2a", (2.77, .15, 3.6), (.58, .3, 7.2), br); K.box("w2b", (14.4, .15, 3.6), (10.9, .3, 7.2), br); K.box("w2c", (6, .2, 6.45), (6, .3, 1.7), br); toko()
    for o in bpy.context.scene.objects:
        for m in getattr(o.data, "materials", []) or []:
            for nd in (m.node_tree.nodes if m and m.use_nodes else []):
                if ("Volume" in nd.bl_idname or "Scatter" in nd.bl_idname) and "Density" in nd.inputs: nd.inputs["Density"].default_value *= .35
    grs = K.mat_basic("garis", (.62, .62, .60), .6)
    for x in (-4.6, 1.7, 3.0, 9.0): K.box("gp", (x, -4.2, -.068), (.10, 4.0, .004), grs)
    # kehidupan: bangku, papan menu berdiri, tempat sampah, sepeda motor terlalu mirip merek -> tidak dipakai
    kay = K.mat_pbr("bar", "dark_wooden_planks", scale=1, tint=(.42, .34, .28)); bs = K.mat_basic("besi_h", (.03, .03, .032), .35, .7); K.box("pm", (-3.05, -.95, .55), (.62, .05, .95), bs, .01, rot=(R(-9), 0, 0)); K.plane("pmt", (-3.05, -.985, .56), (.54, .84), K.mat_image_emit("mn", U.IM / "menu.png", .25), rot=(R(81), 0, 0)); K.cylinder("smp", (3.78, -.80, .42), .20, .74, bs, 40, bevel=.02); K.cylinder("smp2", (3.78, -.80, .80), .21, .05, K.mat_basic("st_s", (.5, .5, .52), .25, 1), 40, bevel=.01)
    area((2.6, -15, 6.0), (2.0, -3.5, .8), 5, 400, (.74, .82, 1)); area((-9, -8, 4.5), (-1.6, -4.0, .9), 3, 330, (1, .74, .48)); area((13, -9, 4), (5.6, -4.4, .8), 3, 260, (1, .78, .55))


def hangat():
    """untaian lampu gantung di atas parkiran, jendela & lampu dinding di sisi kiri, gedung kota di ujung lahan"""
    kb = K.mat_basic("kabel", (.01, .01, .011), .6); bh = EM("bohlam", (1, .62, .28), 26); sk = K.mat_basic("soket", (.02, .02, .02), .5)
    for (a, b, n) in (((-9.6, -.25, 4.3), (-1.0, -8.3, 4.0), 15), ((-8.6, -8.2, 4.1), (1.9, -.35, 4.2), 17), ((-9.8, -4.6, 4.3), (4.4, -5.2, 4.1), 20)):
        cu = bpy.data.curves.new("kabel", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .008; sp = cu.splines.new("POLY"); sp.points.add(48); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - 2.2 * t * (1 - t))
        for i, p in enumerate(sp.points): p.co = (*f(i / 48), 1)
        cu.materials.append(kb); o = bpy.data.objects.new("kabel", cu); bpy.context.scene.collection.objects.link(o)
        for i in range(n):
            x, y, z = f((i + .5) / n); K.cylinder("sk", (x, y, z - .04), .016, .07, sk, 12); K.sphere("bohlam", (x, y, z - .115), .042, bh, seg=16)
        for i in range(4): x, y, z = f((i + .5) / 4); l = K.light_point("lb", (x, y, z - .15), 42, (1, .66, .36), .10); l.visible_glossy = False
    for x, y in ((-9.7, -4.6), (-8.7, -8.25)): K.cylinder("tng", (x, y, 2.1), .05, 4.4, K.mat_basic("besi_h", (.03, .03, .032), .35, .7), 20)
    bk = K.mat_basic("blk", (.016, .016, .018), .35, .5)
    for x in (-5.4, -7.9):      # jendela kantor di dinding bata kiri
        K.box("kj", (x, -.02, 1.75), (1.75, .10, 1.95), bk); K.plane("jj", (x, -.08, 1.75), (1.6, 1.8), K.mat_image_emit("jj%d" % int(-x), U.IM / "malam.png", .10), rot=(R(90), 0, 0)); K.box("kjt", (x, -.10, 1.75), (.05, .05, 1.8), bk); K.box("kjm", (x, -.10, 2.05), (1.6, .05, .05), bk)
    for x in (-4.45, -6.65, -9.1): K.box("ld", (x, -.10, 2.55), (.14, .18, .34), bk, .01); K.box("ldk", (x, -.12, 2.55), (.10, .16, .24), EM("ldk", (1, .66, .34), 9)); spot((x, -.30, 2.45), (x, -.12, 0), 60, (1, .68, .38), 95, .08); spot((x, -.30, 2.65), (x, -.05, 6), 40, (1, .68, .38), 80, .08)
    fit("potted_plant_04", (-6.65, -.55, .05), height=1.15)
    # gedung kota di kejauhan (kiri)
    rnd = random.Random(8); gd = K.mat_basic("gdj", (.035, .036, .042), .9); jn = [EM("jnk%d" % i, c, e) for i, (c, e) in enumerate((((1, .70, .40), 1.6), ((.78, .88, 1), 1.0)))]
    for i in range(9):
        x, h, w = -15 - rnd.uniform(0, 10), rnd.uniform(9, 24), rnd.uniform(5, 8); y = 26 - i * 6.2; K.box("gdj", (x, y, h / 2), (5, w, h), gd)
        for fl in range(1, int(h / 3)):
            for k in range(int(w / 1.7)):
                if rnd.random() < .33: K.plane("jnk", (x + 2.52, y - w / 2 + 1 + k * 1.7, fl * 3), (1.0, 1.4), rnd.choice(jn), rot=(R(90), 0, R(90)))


def kilap(o, e=2.8):
    """bidang cahaya lembut khusus bodi mobil (light linking): menegaskan garis, tidak menerangi set"""
    c = bpy.data.collections.new("bodi_saja"); [c.objects.link(q) for q in o.children_recursive if q.type in ("MESH", "CURVE", "FONT") and not q.name.startswith("kaca")]
    for loc, en, sx, sy, cl in (((0, 0, 4.4), 150, 1.3, 7, (1, .84, .66)), ((-5, -.5, 2.4), 95, .6, 7.5, (1, .74, .48)), ((5, -.5, 2.4), 95, .6, 7.5, (.78, .86, 1)), ((0, -7.5, 2.6), 80, 4, .5, (1, .86, .7))):
        l = bpy.data.lights.new("kilap", "AREA"); l.shape = "RECTANGLE"; l.energy = en * e; l.size = sx; l.size_y = sy; l.color = cl; q = bpy.data.objects.new("kilap", l); bpy.context.scene.collection.objects.link(q); q.parent = o; q.location = loc; q.rotation_euler = (Vector((0, 0, .8)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); q.visible_camera = False; q.light_linking.receiver_collection = c


INNOVA = ("innova", .75, -3.05, 82); M3P = ("m3", -5.75, -4.25, 80)      # Innova di depan kafe; M3 masuk dari kiri, pintu pengemudi (kanan) menghadap kamera
def s1(m3=False, nyala=.12, pintu=None):
    def f():
        lingkungan(); hangat(); kilap(mobil(*INNOVA, nyala=.0))
        if m3: kilap(mobil(*M3P, nyala=nyala, pintu=pintu))
    return f


def s_parkir():
    U.s_luar.__globals__["fit"] = lambda a, *k, **q: [] if a == "covered_car" else fit(a, *k, **q)
    U.s_luar()
    for o in list(bpy.context.scene.objects):        # dinding bata kanan diganti fasad toko
        if o.type == "MESH" and o.name.startswith("w2"): bpy.data.objects.remove(o)
    br = K.mat_pbr("br", "red_brick_03", scale=.7, tint=(.30, .25, .22)); K.box("w2a", (2.77, .15, 3.6), (.58, .3, 7.2), br); K.box("w2b", (11.4, .15, 3.6), (4.9, .3, 7.2), br); K.box("w2c", (6, .2, 6.45), (6, .3, 1.7), br); toko()
    for o in bpy.context.scene.objects:               # kabut tipis hanya di jalan, tidak mengeruhkan etalase
        for m in getattr(o.data, 'materials', []) or []:
            for nd in (m.node_tree.nodes if m and m.use_nodes else []):
                if 'Volume' in nd.bl_idname or 'Scatter' in nd.bl_idname:
                    if 'Density' in nd.inputs: nd.inputs['Density'].default_value *= .35
    grs = K.mat_basic("garis", (.62, .62, .60), .6)
    for x in (-4.2, .2, 5.2, 9.4): K.box("gp", (x, -4.6, -.068), (.10, 4.6, .004), grs)
    mobil("innova", -2.05, -4.2, 30); mobil("m3", 7.25, -4.5, -34)
    area((2.6, -15, 6.0), (2.6, -3.5, .8), 5, 420, (.74, .82, 1)); area((-9, -7, 4.5), (-3.4, -4.3, .8), 3, 260, (1, .74, .48)); area((14.5, -8, 4), (8.7, -4.9, .8), 3, 260, (1, .78, .55))


V = {"jajar": (s_parkir, dict(loc=(2.65, -14.6, 1.55), tgt=(2.65, 0, 2.0), lens=14, dof=10.6, f=8, m=1.9), dict(exp=.55, bloom=.40)),
     "parkir": (s_parkir, dict(loc=(1.5, -11.6, 1.45), tgt=(-1.2, 0, 2.05), lens=27, dof=8.2, f=8, m=1.9), dict(exp=.55, bloom=.40)),
     "toko": (s_parkir, dict(loc=(3.1, -6.6, 1.5), tgt=(5.55, .4, 2.35), lens=27, dof=7.4, f=5.6, m=1.9), dict(exp=.45, bloom=.40))}
def s2():
    lingkungan(); hangat(); kilap(mobil(*INNOVA, nyala=.0)); area((5.6, -8.5, 4.6), (5.6, -2.6, 1.0), 2.4, 120, (1, .82, .60))
def s4():
    U.CUP_G = False; U.s_kafe(); U.kursi(-.86, 2.46, 8); U.kursi(-.12, 2.46, -8); [U.cup(x, y) for x, y in ((-.86, 1.50), (-.78, 1.86), (-.40, 1.88))]; U.pendant(-.6, 1.65, 2.12, 40)
V.update({"kerja": (lambda: envs.ENVS["office_open"]("vertical"), None, dict()), "rumah": (lambda: envs.ENVS["ruang_keluarga"]("vertical"), None, dict())})
_K = dict(exp=.95, bloom=.35)
V.update({"s2_lebar": (s2, dict(loc=(5.0, -11.2, 1.42), tgt=(5.3, -2, 2.20), lens=25, dof=7.8, f=8, m=1.9), dict(exp=.62, bloom=.34)), "s2_papan": (s2, dict(loc=(5.2, -6.8, 1.55), tgt=(6.0, 0, 3.75), lens=30, dof=7.2, f=8, m=1.9), dict(exp=.5, bloom=.36)),
 "s2_kiri": (s2, dict(loc=(5.5, -6.7, 1.45), tgt=(4.2, -2.9, 1.36), lens=37, dof=3.7, f=2, m=2.0), dict(exp=.62, bloom=.34)), "s2_kanan": (s2, dict(loc=(5.0, -6.8, 1.45), tgt=(6.45, -3, 1.36), lens=37, dof=3.8, f=2, m=2.0), dict(exp=.62, bloom=.34)), "s2_gen": (s2, dict(loc=(6.7, -6.2, 1.46), tgt=(5.65, -3.2, 1.36), lens=39, dof=2.9, f=2, m=2.0), dict(exp=.62, bloom=.34)),
 "s2_gaun": (s2, dict(loc=(4.35, -3.6, 1.45), tgt=(4.95, 1.2, 1.32), lens=33, dof=4.7, f=2.8, m=2.0), dict(exp=.45, bloom=.34)), "s3_detail": (s2, dict(loc=(4.75, -1.3, 1.72), tgt=(4.95, 1.2, 1.66), lens=40, dof=2.4, f=2.0, m=2.0), dict(exp=.45, bloom=.34)),
 "s3_belakang": (s2, dict(loc=(3.7, -7.4, 1.35), tgt=(5.35, .4, 2.05), lens=27, dof=5.0, f=4, m=1.9), dict(exp=.55, bloom=.36)), "s3_samping": (s2, dict(loc=(7.6, -4.6, 1.48), tgt=(5.55, -2.3, 1.42), lens=36, dof=3.0, f=1.8, m=2.0), dict(exp=.62, bloom=.34)), "s3_kaca": (s2, dict(loc=(7.75, 2.5, 1.58), tgt=(5.35, -2.5, 1.40), lens=30, dof=5.4, f=2.8, m=2.0), dict(exp=.75, bloom=.34)),
 "s4_lebar": (s4, dict(loc=(1.35, -4.0, 1.5), tgt=(-.42, 2.4, 1.16), lens=30, dof=6.0, f=5.6, m=1.95), _K), "s4_dua": (s4, dict(loc=(-.52, -2.0, 1.28), tgt=(-.60, 1.8, 1.08), lens=30, dof=3.7, f=3.2, m=1.8), _K), "s4_kiri": (s4, dict(loc=(.55, -.75, 1.24), tgt=(-1.14, 1.6, 1.10), lens=33, dof=2.8, f=1.6, m=2.2), _K), "s4_kanan": (s4, dict(loc=(-1.75, -.75, 1.26), tgt=(-.04, 1.6, 1.10), lens=33, dof=2.8, f=1.6, m=2.2), _K), "s4_risky": (s4, dict(loc=(.10, -.35, 1.32), tgt=(-.80, 2.34, 1.14), lens=36, dof=2.9, f=1.6, m=2.2), _K), "s4_dimas": (s4, dict(loc=(-.95, -.40, 1.32), tgt=(-.18, 2.34, 1.14), lens=36, dof=2.9, f=1.6, m=2.2), _K)})
G_ = dict(exp=.72, bloom=.34)
V.update({
 "s1_lebar": (s1(), dict(loc=(-1.9, -11.6, 1.45), tgt=(-1.25, -3, 1.72), lens=27, dof=7.0, f=8, m=1.9), G_), "s1_trio": (s1(), dict(loc=(-1.7, -9.3, 1.38), tgt=(-1.05, -4, 1.30), lens=32, dof=4.6, f=4, m=1.9), G_),
 "s1_raka": (s1(), dict(loc=(-2.9, -7.6, 1.48), tgt=(-1.45, -5, 1.36), lens=40, dof=3.0, f=1.8, m=2.0), G_), "s1_risky": (s1(), dict(loc=(.75, -7.6, 1.42), tgt=(-.22, -4.4, 1.33), lens=38, dof=3.3, f=1.8, m=2.0), G_), "s1_dimas": (s1(), dict(loc=(-1.1, -7.8, 1.45), tgt=(-2.45, -4.9, 1.36), lens=40, dof=3.1, f=1.8, m=2.0), G_),
 "s1_datang": (s1(), dict(loc=(-2.2, -12.0, 1.25), tgt=(-3.6, -3.4, 1.62), lens=24, dof=8.2, f=8, m=1.9), G_), "s1_turun": (s1(True), dict(loc=(-1.75, -7.7, 1.42), tgt=(-5.45, -4.95, 1.20), lens=29, dof=4.0, f=2.8, m=2.0), G_),
 "s1_empat": (s1(True), dict(loc=(-3.0, -11.4, 1.42), tgt=(-2.75, -4, 1.60), lens=25, dof=6.4, f=6, m=1.9), G_), "s1_gen": (s1(True), dict(loc=(-1.75, -7.8, 1.44), tgt=(-3.75, -5, 1.36), lens=40, dof=3.3, f=1.8, m=2.0), G_)})
S.V.clear(); S.V.update(V)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("v", nargs="+"); ap.add_argument("--preview", action="store_true"); a = ap.parse_args()
    for v in a.v: S.render(v, a.preview)
