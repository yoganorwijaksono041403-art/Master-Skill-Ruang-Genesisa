"""RUANG GENESIS — penata rambut pria: helai rambut 3D sungguhan (Blender/Cycles) -> sprite RGBA per sudut.
python rambut.py <model> <warna> <out_dir> [--topi] [--sudut 0,24,...] [--px 700] [--sampel 48]
Kepala = bola radius 1 (holdout). Hasil: <model>[_topi]_<sudut>.png, pusat kepala di tengah, 1 radius = px/3.6."""
import sys, math, argparse
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix

WARNA = {   # melanin, kemerahan, kekasaran
    "hitam": (.95, .08, .30), "cokelat_tua": (.86, .22, .30), "cokelat": (.76, .32, .32), "madu": (.53, .62, .34), "abu": (.72, .05, .30)}
nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
# sumbu: X kanan layar, Y ke atas, Z ke depan wajah


def akar(n, rng):
    v = nz(rng.normal(size=(n, 3))); return v


def batas(v, dahi=43.):
    """>0 = di dalam area rambut (derajat di atas garis rambut)."""
    th = np.abs(np.degrees(np.arctan2(v[:, 0], v[:, 2]))); ph = np.degrees(np.arcsin(np.clip(v[:, 1], -1, 1)))
    hl = np.interp(th, [0, 20, 38, 52, 62, 72, 80, 92, 106, 125, 180], [dahi, dahi + 1.5, dahi + 3, dahi - 6, 24, 5, -6, -7, -9, -17, -27])
    return ph - hl


def bising(v, seed, f=3.0):
    """medan halus berfrekuensi rendah (gelombang acak) -> (n,3)"""
    r = np.random.default_rng(seed); out = np.zeros((len(v), 3))
    for k in range(8):
        w = r.normal(size=3) * f; out += np.sin(v @ w + r.uniform(0, 6.3))[:, None] * r.normal(size=3)
    return out / 4


def tata(model, n, seed=7, topi=False):
    rng = np.random.default_rng(seed); v = akar(n * 3, rng); b = batas(v, {"slick_back": 47, "undercut": 45, "quiff": 45}.get(model, 45))
    keep = b > rng.uniform(-.8, 3.0, len(v)); v, b = v[keep][:n], b[keep][:n]; n = len(v)
    x, y, z = v.T; lat = np.abs(x)
    # garis pemisah atas/samping (parietal ridge)
    ridge = {"undercut": .60, "two_block": .70, "comma": .70, "quiff": .64, "slick_back": .68, "messy": .74}[model]
    top = sm(ridge + .10, ridge - .08, np.sqrt(lat ** 2 + (np.minimum(z, 0) * .86) ** 2)) * (y > .1)
    if topi: top = top * 0                             # di bawah topi: rambut samping pendek rapi
    fr = sm(-.35, .72, z)                              # 0 belakang .. 1 depan
    up = np.array([0, 1., 0]); S = 18
    side_len = {"undercut": .035, "two_block": .07, "comma": .075, "quiff": .07, "slick_back": .10, "messy": .10}[model]
    fade = sm(0, 34, b); Ls = side_len * (.25 + .75 * fade)
    nor = v; down = nz(np.stack([v[:, 0] * .0, -np.ones(n), -.35 * np.ones(n)], 1)); tang = lambda d: nz(d - (d * nor).sum(1, keepdims=True) * nor)
    side_dir = tang(down)
    B = bising(v, seed + 1, 2.6); B2 = bising(v, seed + 2, 7)
    if model == "quiff":        # naik dari dahi lalu menggulung ke belakang-kanan
        L = .34 + .34 * fr + .05 * B2[:, 0]; d0 = nz(nor * .55 + up * .75 + np.array([.05, 0, .28]) * fr[:, None])
        c1 = np.stack([.30 + .10 * B[:, 0], .10 + 0 * z, -.75 - .2 * fr], 1); grav, clump, off = .10, .72, .0
    elif model == "slick_back":
        L = .62 + .42 * fr; d0 = nz(nor * .50 + up * .30 + np.array([0, 0, -.55])); c1 = np.stack([-x * .55 + .06, .02 + 0 * z, -1.15 + 0 * z], 1); grav, clump, off = .34, .55, .0
    elif model == "undercut":   # sisir samping bervolume
        L = .60 + .28 * fr + .03 * B2[:, 0]; d0 = nz(nor * .45 + up * .55 + np.array([.30, 0, .10])); c1 = np.stack([1.0 + 0 * x, .0 + 0 * z, -.42 + .1 * B[:, 1]], 1); grav, clump, off = .42, .62, .0
    elif model == "two_block":  # belah tengah, poni tirai jatuh ke dahi lalu membuka ke sisi
        sg = np.where(x + .035 * B[:, 0] > 0, 1, -1); L = .72 + .19 * fr + .05 * B2[:, 0] - .20 * sm(.3, .7, lat)
        d0 = nz(nor * .62 + np.stack([sg * .20, .12 + 0 * x, .26 * fr], 1)); c1 = np.stack([sg * .46, 0 * x, .42 * (fr - .30)], 1); grav, clump, off = 1.35, .50, .0
    elif model == "comma":      # belah samping kiri; poni menyapu dahi ke kanan lalu ujungnya melengkung masuk
        sg = np.where(x + .34 + .03 * B[:, 0] > 0, 1, -1); L = .70 + .46 * fr * (sg > 0) + .04 * B2[:, 0] - .16 * sm(.3, .7, lat)
        d0 = nz(nor * .62 + np.stack([sg * .13, .20 * fr + .05, .26 * fr], 1)); c1 = np.stack([sg * np.where(sg > 0, .80, .40), 0 * x, .44 * (fr - .30)], 1); grav, clump, off = 1.20, .42, .0
    else:                       # messy: gelombang bertekstur, arah berubah halus per gumpal
        L = .44 + .14 * fr + .05 * B2[:, 0]; d0 = nz(nor * .85 + B * .35 + up * .15); c1 = np.stack([.35 + B[:, 0] * .9, .05 + B[:, 1] * .3, .30 * fr - .1 + B[:, 2] * .8], 1); grav, clump, off = .55, .80, .0
    if topi: L = L * .80
    L = Ls * (1 - top) + L * top; d = nz(side_dir * (1 - top)[:, None] + d0 * top[:, None] + rng.normal(0, .035, (n, 3)))
    lapis = rng.uniform(.0, 1, n) ** .6; P = np.zeros((n, S, 3)); P[:, 0] = v * .995; tall = 1.012 + .13 * top * rng.uniform(.1, 1, n) * (0.4 if model in ("slick_back",) else 1)
    for i in range(1, S):
        t = i / S; pull = c1 * (.10 + .55 * t) if model != "quiff" else c1 * (.02 + .85 * t ** 1.4)
        a = pull * top[:, None] + np.array([0, -1., 0]) * (grav * (.08 + .8 * t))[..., None] * top[:, None] if np.ndim(grav) else pull * top[:, None] + np.array([0, -1., 0]) * grav * (.08 + .8 * t) * top[:, None]
        if model == "comma":    # ujung koma melengkung masuk
            cu = sm(.52, 1, t) * fr * (z > .2) * (sg > 0) * top; a = a + np.stack([-3.4 * cu, -.4 * cu, .1 * cu], 1)
        if model == "messy": a = a + np.stack([np.sin(t * 9 + B[:, 1] * 5), 0 * x, np.cos(t * 9 + B[:, 0] * 5)], 1) * .34 * top[:, None]
        d = nz(d + a * .42); q = P[:, i - 1] + d * (L / S)[:, None]
        if model in ('two_block', 'comma'):    # volume membulat di atas, ujung merapat ke kepala (tidak mengembang)
            r = np.linalg.norm(q, axis=1); mx = np.interp(q[:, 1] / r, [-.2, .15, .45, .75, 1], [1.06, 1.09, 1.20, 1.27, 1.25]) * (.90 + .10 * lapis); q = q * np.minimum(1, np.maximum(mx, 1.012) / r)[:, None]
        if topi: r = np.linalg.norm(q, axis=1); lim = np.where(q[:, 1] > .42, 1.045, 1.10); q = q * np.minimum(1, lim / r)[:, None]
        r = np.linalg.norm(q, axis=1); m = 1.008 + (tall - 1.008) * min(1, t * 2.2); f = np.maximum(1, m / r); q = q * f[:, None]; P[:, i] = q; d = nz(q - P[:, i - 1])
    # menggumpal ke helai pemandu
    from scipy.spatial import cKDTree
    kn = {"messy": 150, "quiff": 170, "slick_back": 300, "undercut": 230, "two_block": 210, "comma": 210}[model]; ti = np.where(top > .5)[0] if not topi else np.arange(n); gi = rng.choice(ti, kn, replace=False); D, idx = cKDTree(v[gi]).query(v)
    g = gi[idx]; t = np.linspace(0, 1, S)[None, :, None]; k = clump * t ** 1.5 * (top > .35)[:, None, None] * rng.uniform(.55, 1, (n, 1, 1))
    P = P * (1 - k) + P[g] * k
    fly = rng.random(n) < .025; P[fly] += (rng.normal(0, .035, (fly.sum(), 1, 3)) * t ** 1.3)
    r = np.linalg.norm(P, axis=2, keepdims=True); P = P * np.maximum(1, 1.004 / r)
    if topi: r = np.linalg.norm(P, axis=2, keepdims=True); P = P * np.minimum(1, np.where(P[..., 1:2] > .40, 1.035, 1.10) / r)
    return P, top


def buat(P, mat, rad=.0042):
    n, S, _ = P.shape; c = bpy.data.hair_curves.new("rambut"); c.add_curves([S] * n)
    Q = np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1).reshape(-1, 3).astype(np.float32)      # ke sumbu Blender (Z atas, -Y depan)
    c.attributes["position"].data.foreach_set("vector", Q.ravel()) if "position" in c.attributes else c.points.foreach_set("position", Q.ravel())
    a = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT"); t = np.tile(np.linspace(0, 1, S), n); a.data.foreach_set("value", (rad * (1 - .72 * t ** 2)).astype(np.float32))
    o = bpy.data.objects.new("rambut", c); c.materials.append(mat); bpy.context.scene.collection.objects.link(o); return o


def topi_belakang(root):
    """topi hitam dipakai terbalik: kubah enam panel, jahitan, kancing, lidah di belakang (geometri sungguhan)."""
    def mat(nm, col, r=.85, tex=True):
        m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = r; b.inputs["Sheen Weight"].default_value = .0; b.inputs["Specular IOR Level"].default_value = .18
        if tex: w = nt.nodes.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 140; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .25; bp.inputs["Distance"].default_value = .01; nt.links.new(w.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
        return m
    kain, benang = mat("kain", (.0065, .0062, .0062)), mat("benang", (.75, .22, .03), .7, False); N, Mh = 120, 26; ver, fc = [], []
    tepi = lambda th: 33 + 6 * math.cos(math.radians(th))           # lebih tinggi di dahi, turun di belakang
    def titik(th, u, dr=0): ph = tepi(th) + (88.5 - tepi(th)) * u; r = 1.085 + .10 * math.sin(math.pi * min(1, u * .9 + .08)) + dr; a, p = math.radians(th), math.radians(ph); r -= .010 * math.exp(-((((th + 30) % 60) - 30) / 1.6) ** 2) * (u < .97); return (r * math.cos(p) * math.sin(a), -r * math.cos(p) * math.cos(a), r * math.sin(p))
    for j in range(Mh + 1):
        for i in range(N): ver.append(titik(i * 360 / N, j / Mh))
    for j in range(Mh):
        for i in range(N): fc.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
    def ob(nm, v, f, m, th=.03, sub=1):
        me = bpy.data.meshes.new(nm); me.from_pydata(v, [], f); o = bpy.data.objects.new(nm, me); me.materials.append(m); bpy.context.scene.collection.objects.link(o); o.parent = root
        for p in me.polygons: p.use_smooth = True
        s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = th; b = o.modifiers.new("b", "SUBSURF"); b.render_levels = sub; b.levels = sub; return o
    ver.append((0, 0, titik(0, 1)[2] + .004)); fc += [(Mh * N + i, Mh * N + (i + 1) % N, len(ver) - 1) for i in range(N)]
    ob("kubah", ver, fc, kain)
    def tali(nm, pts, r, m, cyc=False):
        cu = bpy.data.curves.new(nm, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc
        for q, p in zip(s.points, pts): q.co = (*p, 1)
        cu.materials.append(m); o = bpy.data.objects.new(nm, cu); bpy.context.scene.collection.objects.link(o); o.parent = root
    for k in (.055, .10):       # dua jahitan tepi putus-putus (aksen oranye)
        for i in range(0, 180): tali("j", [titik(i * 2 + q, k, .004) for q in (0, .7, 1.3)], .0042, benang)
    tali("bis", [titik(i * 3, 0, .0) for i in range(120)], .020, kain, True)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, location=(0, 0, titik(0, 1)[2] + .012)); k = bpy.context.object; k.scale.z = .5; k.data.materials.append(kain); k.parent = root
    v, f = [], []; W = 40; D = 12                                  # lidah melengkung
    for j in range(D + 1):
        for i in range(W + 1):
            th = 180 - 56 + 112 * i / W; b = np.array(titik(th, .01)); s = i / W * 2 - 1; L = .62 * max(0, 1 - abs(s) ** 2.6) ** .5; q = j / D; v.append((b[0] * (1 + .02 * q), b[1] + L * q, b[2] - .10 * q * (.6 + s * s) - .13 * s * s * q))
    for j in range(D):
        for i in range(W): f.append((j * (W + 1) + i, j * (W + 1) + i + 1, (j + 1) * (W + 1) + i + 1, (j + 1) * (W + 1) + i))
    ob("lidah", v, f, kain, .035)


def kupluk(root):
    """kupluk rajut: lipatan bawah berusuk tebal, badan rajut menyempit ke atas, pompom kecil."""
    m = bpy.data.materials.new("rajut"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.030, .032, .038, 1); b.inputs["Roughness"].default_value = .95; b.inputs["Sheen Weight"].default_value = .35; b.inputs["Specular IOR Level"].default_value = .1
    w = nt.nodes.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 90; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .012; nt.links.new(w.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    def putar(nm, prof, usuk, amp, N=720):
        v, f = [], []; M = len(prof)
        for j, (ph, r) in enumerate(prof):
            for i in range(N):
                a = 2 * math.pi * i / N; e = ph + (5 * math.cos(a) if ph < 60 else 5 * math.cos(a) * (90 - ph) / 30); q = r + amp * (abs(math.sin(a * usuk / 2)) - .5) * (1 if ph < 70 else (90 - ph) / 20) + (.004 * math.sin(j * 2.2 + a * usuk) if usuk > 60 else 0); p = math.radians(e); v.append((q * math.cos(p) * math.sin(a), -q * math.cos(p) * math.cos(a), q * math.sin(p) * (1.03 if ph > 50 else 1)))
        for j in range(M - 1):
            for i in range(N): f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
        me = bpy.data.meshes.new(nm); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); o.parent = root
        for p in me.polygons: p.use_smooth = True
    putar("badan", [(ph, 1.10 + .10 * math.sin(math.radians((ph - 30) * 2.6)) if ph < 88 else 1.13) for ph in np.linspace(34, 89.6, 46)], 84, .022)
    putar("lipat", [(27 + 1.2 * k if k < 15 else 27 + 1.2 * 15, 1.085 + .075 * math.sin(math.pi * min(1, (k + .6) / 15.2)) ** .5) for k in range(16)], 64, .034)
    rng = np.random.default_rng(3); n = 5200; d = nz(rng.normal(size=(n, 3))); t = np.linspace(0, 1, 6)[None, :, None]; P = np.array([0, 1.25, 0]) + d[:, None] * t * .13 * rng.uniform(.8, 1.08, (n, 1, 1)); buat(P, m, .006).parent = root


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("model"); ap.add_argument("warna"); ap.add_argument("out"); ap.add_argument("--topi", action="store_true"); ap.add_argument("--kupluk", action="store_true"); ap.add_argument("--sudut", default="0,24,-24,58,-58,180"); ap.add_argument("--px", type=int, default=760); ap.add_argument("--sampel", type=int, default=48); ap.add_argument("--utas", type=int, default=2); ap.add_argument("--n", type=int, default=42000)
    a = ap.parse_args(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; c.samples = a.sampel; c.use_denoising = False; c.max_bounces = 8; c.transparent_max_bounces = 24
    sc.render.threads_mode = "FIXED"; sc.render.threads = a.utas; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = a.px; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.color_mode = "RGBA"
    root = bpy.data.objects.new("kepala", None); sc.collection.objects.link(root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=.985); k = bpy.context.object; bpy.ops.object.shade_smooth(); k.is_holdout = True; k.parent = root
    m = bpy.data.materials.new("rambut"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); h = nt.nodes.new("ShaderNodeBsdfHairPrincipled"); h.parametrization = "MELANIN"; mel, red, rg = WARNA[a.warna]
    h.inputs["Melanin"].default_value = mel; h.inputs["Melanin Redness"].default_value = red; h.inputs["Roughness"].default_value = rg; h.inputs["Radial Roughness"].default_value = .42; h.inputs["Random Color"].default_value = .22; h.inputs["Random Roughness"].default_value = .2; h.inputs["Coat"].default_value = .15
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(h.outputs[0], o.inputs[0])
    P, top = tata(a.model, a.n, topi=a.topi or a.kupluk); buat(P, m).parent = root
    if a.topi: topi_belakang(root)
    if a.kupluk: kupluk(root)
    def lampu(nm, loc, e, col, sz):
        L = bpy.data.lights.new(nm, "AREA"); L.energy = e; L.color = col; L.size = sz; ob = bpy.data.objects.new(nm, L); ob.location = loc; sc.collection.objects.link(ob); from mathutils import Vector; ob.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    lampu("key", (-3, -4.2, 4.2), 620, (1, .95, .88), 2.2); lampu("fill", (4, -4.5, 1.5), 170, (.85, .92, 1), 3); lampu("rimL", (-3.6, 3.2, 3.2), 460, (1, .90, .78), 1.6); lampu("rimR", (3.8, 3.0, 2.6), 330, (1, .92, .82), 1.6)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .34, .38, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = 3.6; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); e = math.radians(7); co.location = (0, -8 * math.cos(e), 8 * math.sin(e)); co.rotation_euler = (math.pi / 2 - e, 0, 0); sc.camera = co
    Path(a.out).mkdir(parents=True, exist_ok=True)
    for s in [int(q) for q in a.sudut.split(",")]:
        root.rotation_euler = (0, 0, math.radians(s)); sc.render.filepath = str(Path(a.out) / f"{a.model}{'_topi' if a.topi else '_kupluk' if a.kupluk else ''}_{s}.png"); bpy.ops.render.render(write_still=True)


if __name__ == "__main__": main()
