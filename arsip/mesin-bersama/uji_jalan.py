"""Uji jalan kendaraan RUANG GENESIS: jalan kota malam basah, kecepatan nyata, roda berputar = jarak/jari-jari,
suspensi pegas-peredam, blur gerak kamera sungguhan. python uji_jalan.py <mobil> <shot A|B|C|D> <ref> <kerja> <out> <f0> <f1> [skala%] [sampel] [utas]"""
import sys, math, random
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import envkit as K, mobil2 as M
FPS = 30; R = math.radians


def fisika(n, v0, a, seed=2, kemudi=None):
    """integrasi 240 Hz: laju, jarak, dan suspensi (angguk karena akselerasi, guling karena menikung, naik-turun karena jalan)"""
    dt = 1 / 240; rng = np.random.default_rng(seed); T = np.arange(int(n * 240 / FPS) + 240) * dt; acc = np.array([a(t) for t in T]); v = np.maximum(0, v0 + np.cumsum(acc) * dt); s = np.cumsum(v) * dt; ph = rng.uniform(0, 6.28, 14); lam = np.geomspace(1.6, 28, 14); am = .0021 * (lam / 6) ** .55
    jln = lambda q: sum(k * np.sin(2 * np.pi * q / l + p) for k, l, p in zip(am, lam, ph)); wb = 2.8; dep, blk = jln(s), jln(s - wb); st = np.array([kemudi(t) if kemudi else 0 for t in T]); lat = v ** 2 / wb * np.tan(np.radians(st))
    def pegas(tgt, f, z): x = u = 0.; o = []; w = 2 * math.pi * f; x = tgt[0]; [o.append(x) or None for _ in ()]; out = np.zeros(len(tgt)); 
    def pg(tgt, f, z):
        w = 2 * math.pi * f; x, u = float(tgt[0]), 0.; out = np.zeros(len(tgt))
        for i, g in enumerate(tgt): u += (w * w * (g - x) - 2 * z * w * u) * dt; x += u * dt; out[i] = x
        return out
    angguk = pg(-acc * .26 + np.degrees((blk - dep) / wb) * .75, 1.55, .32); guling = pg(-lat * .33, 1.5, .34); naik = pg((dep + blk) / 2 * .85, 1.7, .30); i = (np.arange(n) * 240 / FPS).astype(int); return dict(s=s[i], v=v[i], angguk=angguk[i], guling=guling[i], naik=naik[i], belok=st[i])


def jalan_malam(y0, y1, seed=3):
    """jalan 4 lajur basah sepanjang sumbu -Y, trotoar, pagar pembatas, lampu jalan, gedung berjendela menyala"""
    random.seed(seed); K.world_color((.012, .017, .032), 1.15); L = y0 - y1; yc = (y0 + y1) / 2
    asp = K.mat_pbr("aspal", "asphalt_02", scale=.30, tint=(.13, .135, .15), rough_mult=.42, bump=.35); K.plane("jalan", (0, yc, 0), (15, L), asp, uv_scale=(5, L / 3)); trt = K.mat_pbr("trotoar", "concrete_pavers", scale=1, tint=(.34, .34, .35), rough_mult=.6)
    put = K.mat_basic("marka", (.72, .72, .70), .5); kun = K.mat_basic("marka_k", (.70, .48, .08), .5); besi = K.mat_basic("besi", (.45, .46, .48), .35, .9); gel = K.mat_basic("tiang", (.03, .03, .034), .4, .7)
    for sd in (-1, 1): K.plane("trot", (sd * 9.6, yc, .14), (4.2, L), trt, uv_scale=(2, L / 2)); K.box("kerb", (sd * 7.55, yc, .07), (.18, L, .15), K.mat_basic("kerb", (.30, .30, .30), .7)); K.box("grs", (sd * 6.9, yc, .003), (.13, L, .004), put)
    K.box("tgh", (-.12, yc, .003), (.11, L, .004), kun); K.box("tgh", (.12, yc, .003), (.11, L, .004), kun); mk = []
    for i in range(int(L / 9)):
        for sd in (-1, 1): K.box("pts", (sd * 3.5, y0 - 4.5 - i * 9, .003), (.13, 3.2, .004), put)
    K.box("rel", (8.15, yc, .62), (.05, L, .28), besi, .01); K.box("rel", (-8.15, yc, .62), (.05, L, .28), besi, .01)
    for i in range(int(L / 4)):
        for sd in (-1, 1): K.box("tg", (sd * 8.22, y0 - i * 4, .36), (.07, .07, .72), gel)
    for i in range(int(L / 22) + 1):
        for sd in (-1, 1):
            y = y0 - i * 22 - (11 if sd > 0 else 0); K.cylinder("tl", (sd * 8.7, y, 4.1), .075, 8.2, gel, 16); K.box("lg", (sd * 7.5, y, 8.15), (2.5, .09, .07), gel); K.box("lmp", (sd * 6.4, y, 8.08), (.75, .26, .05), K.mat_emit("lmp", (1, .70, .40) if sd > 0 else (.86, .92, 1), 40)); l = K.light_area("ll", (sd * 6.4, y, 8.0), .7, 520, (1, .68, .38) if sd > 0 else (.80, .89, 1)); l.visible_glossy = False
    # gedung: jendela dengan variasi menyala, toko di lantai dasar
    bt = [K.mat_basic("gd%d" % k, c, .8) for k, c in enumerate(((.045, .043, .042), (.030, .033, .040), (.055, .048, .042)))]; lit = [K.mat_emit("jn%d" % k, c, e) for k, (c, e) in enumerate((((1, .72, .42), 1.5), ((.80, .90, 1), 1.1), ((1, .84, .62), 2.0)))]; pad = K.mat_basic("jm", (.012, .015, .02), .08, .4); neon = [K.mat_emit("nn%d" % k, c, 9) for k, c in enumerate(((1, .25, .20), (.20, .75, 1), (1, .62, .20), (.62, .35, 1)))]
    # jendela menyala bertekstur: tirai, lampu, rak, bayangan orang (bukan bidang putih polos)
    import tempfile; from PIL import Image, ImageDraw, ImageFilter
    lit = []
    for k in range(9):
        rr = random.Random(40 + k); w_, h_ = 192, 240; top_ = ((255, 206, 140), (214, 228, 255), (255, 222, 172))[k % 3]; im = Image.new("RGB", (w_, h_)); d = ImageDraw.Draw(im)
        for yy in range(h_): q = .30 + .55 * (1 - yy / h_) ** 1.3; d.line((0, yy, w_, yy), fill=tuple(int(c * q) for c in top_))
        d.rectangle((0, int(h_ * .80), w_, h_), fill=tuple(int(c * .14) for c in top_))
        for _ in range(rr.randint(2, 5)): x_ = rr.randint(0, w_); ww = rr.randint(14, 50); hh = rr.randint(30, 120); d.rectangle((x_, h_ - hh, x_ + ww, h_), fill=tuple(int(c * rr.uniform(.06, .22)) for c in top_))
        lx_ = rr.randint(40, 150); d.ellipse((lx_ - 9, 24, lx_ + 9, 40), fill=(255, 250, 235))
        if k % 3 != 1:
            for sd_ in (0, 1):
                wc_ = rr.randint(18, 62)
                for a_ in range(wc_): x_ = a_ if sd_ == 0 else w_ - 1 - a_; q = .34 + .16 * math.sin(a_ * .62); d.line((x_, 0, x_, h_), fill=tuple(int(c * q) for c in top_))
        else: [d.line((0, yy, w_, yy), fill=tuple(int(c * .32) for c in top_), width=2) for yy in range(0, int(h_ * rr.uniform(.3, .8)), 9)]
        d.rectangle((w_ // 2 - 3, 0, w_ // 2 + 3, h_), fill=(16, 16, 18)); d.rectangle((0, 0, w_ - 1, h_ - 1), outline=(18, 18, 20), width=7); f_ = Path(tempfile.gettempdir()) / f"rgjendela{k}.png"; tmp = f_.with_name(f"{f_.stem}_{__import__('os').getpid()}.png"); im.filter(ImageFilter.GaussianBlur(1.1)).save(tmp); lit.append(K.mat_image_emit(f"jt{k}", tmp, (1.5, 1.1, 1.9)[k % 3], "EXTEND"))
    V = {}
    def qd(m, x, y, z, w, h): V.setdefault(m, []).append((x, y, z, w, h))
    for sd in (-1, 1):
        y = y0 + 6
        while y > y1 - 10:
            w = random.uniform(9, 17); h = random.choice((9, 14, 20, 27, 38)); x = sd * (12.4 + random.uniform(0, 1.6)); K.box("gd", (x + sd * 6, y - w / 2, h / 2), (12, w - .4, h), random.choice(bt)); nx = int(w / 2.3)
            for fl in range(1, int(h / 3.3)):
                for j in range(nx): qd(random.choice(lit) if random.random() < .38 else pad, x - sd * .02, y - (j + .7) * w / (nx + .4), fl * 3.3 + 1.5, 1.45, 1.75)
            if random.random() < .75: qd(random.choice(lit), x - sd * .03, y - w / 2, 1.75, w * .72, 2.5); K.box("knp", (x - sd * .6, y - w / 2, 3.25), (1.3, w * .8, .08), gel); qd(random.choice(neon), x - sd * .06, y - w / 2, 3.95, w * random.uniform(.25, .5), .55)
            y -= w
    for m, L_ in V.items():
        v, f = [], []
        for x, y, z, w, h in L_: b = len(v); v += [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)]; f.append((b, b + 1, b + 2, b + 3))
        me = bpy.data.meshes.new("jendela"); me.from_pydata(v, [], f); me.uv_layers.new().data.foreach_set("uv", [q for _ in L_ for q in ((0, 0, 1, 0, 1, 1, 0, 1))]); me.materials.append(m); o = bpy.data.objects.new("jendela", me); bpy.context.scene.collection.objects.link(o)


def pengemudi(root, png, sudut):
    """tokoh 2.5D di kursi pengemudi (kanan): papan bergambar yang menghadap kamera"""
    im = bpy.data.images.load(str(png)); w, h = im.size; m = bpy.data.materials.new("sopir"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.image = im; L.new(t.outputs[0], b.inputs["Base Color"]); L.new(t.outputs[1], b.inputs["Alpha"]); L.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2.6; b.inputs["Roughness"].default_value = .6
    H = .80; me = bpy.data.meshes.new("sopir"); W = H * w / h; me.from_pydata([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, 0, H), (-W / 2, 0, H)], [], [(0, 1, 2, 3)]); me.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(m); o = bpy.data.objects.new("sopir", me); bpy.context.scene.collection.objects.link(o); sas = [q for q in root.children if q.name.startswith("sasis_")][0]; o.parent = sas; z = M.Z[root["nama"]]; o.location = (-.37, z["kabin"][0] + 1.24, z["sabuk"] - .385); o.rotation_euler = (0, 0, R(sudut)); return o


SHOT = {   # durasi (dtk), laju awal m/s, percepatan(t), kemudi(t), pengemudi (sprite, sudut)
    "A": dict(d=2.6, v0=27, a=lambda t: 3.2, st=lambda t: .28 * math.sin(t * 1.3), sopir=("depan", 0)),
    "B": dict(d=1.9, v0=34, a=lambda t: 2.2, st=lambda t: 0, sopir=("samping", -90)),
    "C": dict(d=2.4, v0=38, a=lambda t: .6, st=lambda t: 0, sopir=("depan", 0)),
    "E": dict(d=1.6, v0=17, a=lambda t: 1.2, st=lambda t: .5 * math.sin(t * 1.6), sopir=("depan", 0)),
    "D": dict(d=2.2, v0=36, a=lambda t: 1.5 if t < 1.1 else -7.5, st=lambda t: 0, sopir=("belakang", 180))}


def main():
    n, sh, ref, kerja, out, f0, f1 = sys.argv[1:8]; f0, f1 = int(f0), int(f1); sk, sp, ut = (int(q) for q in (sys.argv[8:11] or (50, 16, 4))); q = SHOT[sh]; NF = int(q["d"] * FPS); K.reset(); sc = K.setup_render(1080, 1920, samples=sp); sc.render.resolution_percentage = sk; c = sc.cycles; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transparent_max_bounces = 10; c.volume_bounces = 0; c.adaptive_threshold = .06; c.use_light_tree = True; c.sample_clamp_indirect = 4; sc.render.use_persistent_data = True; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45 if sh == 'C' else .62; sc.render.fps = FPS; sc.render.threads_mode = "FIXED"; sc.render.threads = ut; sc.frame_start, sc.frame_end = 1, NF
    P = fisika(NF + 2, q["v0"], q["a"], 2, q["st"]); S = P["s"][-1]; jalan_malam(60 if sh != "C" else 90, -(S + 110)); r = M.buat(n, ref, kerja, 1.0); lx = -1.75      # Indonesia: lajur kiri; maju = -Y, kiri pengemudi = +X
    lx = 1.80; b = M.Z[n]["sabuk"]
    for s in (-1, 1): l = K.light_spot("sorot", (s * .68, -2.5, .66), (s * 1.2, -34, .0), 110, (.90, .95, 1), 78, 1.0, .05); l.parent = r; l2 = K.light_point("bl", (s * .7, 2.75, .8), 2.2, (1, .04, .02), .08); l2.parent = r
    # cahaya lembut 'mobil kamera': menegaskan garis bodi, ikut bergerak bersama mobil, tidak terlihat kamera
    hanya = bpy.data.collections.new('hanya_mobil')
    for ob in r.children_recursive:
        if ob.type in ('MESH', 'CURVE', 'FONT') and not ob.name.startswith(('kaca', 'sopir')): hanya.objects.link(ob)
    for loc, tg_, e, sx, sy, cl in (((0, .2, 4.6), (0, .1, .8), 260, 1.6, 7.5, (.86, .92, 1)), ((-5.2, -1.5, 2.5), (0, -.2, .7), 210, .8, 8, (1, .80, .58)), ((4.8, .5, 2.2), (0, 0, .7), 120, .7, 7, (.62, .78, 1)), ((0, 7.5, 3.0), (0, 1.5, .9), 110, 4.5, .6, (.80, .88, 1)), ((-1.0, -8.5, 3.2), (0, -1.6, .8), 110, 4.5, .6, (1, .90, .78))):
        q_ = bpy.data.lights.new("rig", "AREA"); q_.energy = e; q_.shape = "RECTANGLE"; q_.size = sx; q_.size_y = sy; q_.color = cl; ob = bpy.data.objects.new("rig", q_); sc.collection.objects.link(ob); ob.parent = r; ob.location = loc; ob.rotation_euler = (Vector(tg_) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); ob.visible_camera = False; ob.light_linking.receiver_collection = hanya
    sp_ = Path(kerja) / f"sopir_{n}_{q['sopir'][0]}.png"; sp_ = sp_ if sp_.exists() else Path(kerja) / f"sopir_{q['sopir'][0]}.png"; sp_.exists() and pengemudi(r, sp_, q["sopir"][1])
    pos = lambda i: Vector((lx, -P["s"][i], 0))
    for i in range(NF + 2):
        r.location = pos(i); r.keyframe_insert("location", frame=i); M.atur(r, P["s"][i], P["belok"][i] * 2, P["angguk"][i], P["guling"][i], P["naik"][i], frame=i)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "HORIZONTAL"; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4; rg = np.random.default_rng(5); gt = np.cumsum(rg.normal(0, 1, (NF + 60, 3)), 0); gt -= np.stack([np.convolve(gt[:, k], np.ones(25) / 25, "same") for k in range(3)], 1); gt = np.stack([np.convolve(gt[:, k], np.ones(4) / 4, "same") for k in range(3)], 1) * .0045
    for i in range(NF + 2):
        t = i / FPS; u = i / NF; p = pos(i); e = u * u * (3 - 2 * u); g = Vector(gt[i])
        if sh in "AE": cp = p + Vector((-1.9 + .9 * e, -6.3 + 1.5 * e, .52 + .16 * e)); tg = p + Vector((.0, -.6, .70)); lens = 27
        elif sh == "B": cp = p + Vector((-2.75, -3.05 + 1.7 * e, .46)); tg = p + Vector((0, -1.45 + 1.1 * e, .52)); lens = 22
        elif sh == "C": cp = Vector((-1.35, -P["s"][NF // 2] - 1.0, .55)); tg = p + Vector((0, 0, .66)); lens = 22 + 26 * max(0, u - .52) / .48
        else: cp = p + Vector((1.5 - 1.7 * e, 6.6 - 1.0 * e, .95 - .30 * e)); tg = p + Vector((0, -.5, .74)); lens = 27
        k = .45 if sh == "C" else 1; cam.location = cp + g * k; cam.rotation_mode = "QUATERNION"; qn = (tg + g * .6 - cam.location).to_track_quat("-Z", "Y")
        if i and qn.dot(prev) < 0: qn.negate()
        prev = qn.copy(); cam.rotation_quaternion = qn; cam.data.lens = lens; cam.data.dof.focus_distance = (tg - cp).length - .8; cam.keyframe_insert("location", frame=i); cam.keyframe_insert("rotation_quaternion", frame=i); cam.data.keyframe_insert("lens", frame=i); cam.data.dof.keyframe_insert("focus_distance", frame=i)
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        if o.name.startswith("roda_"):
            for ch in o.children: ch.cycles.use_motion_blur = True; ch.cycles.motion_steps = 4
    sc.view_settings.exposure = .55; K.compositor(bloom=.35); Path(out).mkdir(parents=True, exist_ok=True); sc.render.image_settings.color_mode = "RGB"; import time
    for f in range(f0, min(f1, NF) + 1):
        fp = Path(out) / f"{n}_{sh}_{f:04d}.png"
        if fp.exists(): continue
        t = time.time(); sc.frame_set(f); sc.render.filepath = str(fp); bpy.ops.render.render(write_still=True); print("[jalan]", sh, f, NF, round(time.time() - t, 1), "dtk", round(P["v"][f] * 3.6), "km/j", flush=True)


if __name__ == "__main__": main()
