"""ALAT 3D — bahan bergaya, makhluk metaball, volume api/asap, cuaca, kamera, dan render (Blender Cycles tanpa GPU).
Gerak ditulis sebagai fungsi t (detik) di daftar GERAK, lalu dikunci per frame supaya motion blur dan render paralel tetap benar."""
import math, random, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ruang-genesis" / "scripts" / "blender"))
import envkit as K
GAYA = "realistis"; GERAK, ANIM, PEMICU = [], [], []          # fungsi(t) | objek yang dikunci | fungsi(t) untuk bahan/lampu
CAHAYA = Vector((-.45, -.62, .64)).normalized(); NAMA = {}
jepit = lambda x, a=0., b=1.: max(a, min(b, x)); campur = lambda a, b, u: a + (b - a) * u
def halus(u): u = jepit(u); return u * u * (3 - 2 * u)
def rentang(t, a, b): return jepit((t - a) / max(1e-6, b - a))
def goyang(t, s=0.): return math.sin(t * 1.3 + s) * .5 + math.sin(t * 2.7 + s * 1.7) * .3 + math.sin(t * .6 + s * 3.1) * .2
def reset(gaya): global GAYA; GAYA = gaya; [q.clear() for q in (GERAK, ANIM, PEMICU, NAMA, HADAP)]; return K.reset()
def warna(h): return tuple((int(h.lstrip("#")[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) if isinstance(h, str) else tuple(h[:3])


# ---------------------------------------------------------------- bahan menurut gaya
def bahan(nama, w, kasar=.5, logam=0., pijar=0., lapis=0., kaca=False):
    """realistis | kartun (cahaya bertingkat) | liat (sidik jari berubah tiap langkah) | neon | rendah (bidang datar)"""
    kunci = f"{nama}|{w}|{kasar}|{logam}|{pijar}"[:60]; m = bpy.data.materials.get(kunci)
    if m: return m
    w = warna(w)
    if kaca and GAYA != "kartun": m = K.mat_glass(kunci); return m
    m = K.mat_basic(kunci, w, rough=kasar, metal=logam, emission=w if pijar else None, estr=pijar, coat=lapis); nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    if GAYA == "kartun":
        g = N.new("ShaderNodeNewGeometry"); d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = CAHAYA; L.new(g.outputs["Normal"], d.inputs[0]); r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; e = r.color_ramp.elements; e[0].position = 0; e[0].color = (*[c * .42 + q for c, q in zip(w, (.0, .0, .02))], 1); e[1].position = .16; e[1].color = (*w, 1)
        if not pijar: x = e.new(.93 if kasar < .4 else .985); x.color = (*[campur(c, 1, .55) for c in w], 1)
        L.new(d.outputs["Value"], r.inputs[0]); em = N.new("ShaderNodeEmission"); em.inputs[1].default_value = max(1, min(pijar, 2.2)); L.new(r.outputs[0], em.inputs[0]); o = next(n for n in N if n.type == "OUTPUT_MATERIAL"); L.new(em.outputs[0], o.inputs[0])
    elif GAYA == "liat":
        b.inputs["Roughness"].default_value = max(.55, kasar); b.inputs["Metallic"].default_value = 0; b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.05, .03, .02); tc = N.new("ShaderNodeTexCoord"); a = N.new("ShaderNodeTexNoise"); a.noise_dimensions = "4D"; a.inputs["Scale"].default_value = 5; a.inputs["Detail"].default_value = 6; wv = N.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.inputs["Scale"].default_value = 9; wv.inputs["Distortion"].default_value = 7; mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = .10; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .05
        for n in (a, wv): L.new(tc.outputs["Object"], n.inputs["Vector"])
        L.new(wv.outputs[1], mx.inputs[0]); L.new(a.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
        def ganti(t, s=a.inputs["W"], v=wv.inputs["Phase Offset"]): q = int(t * 10) * 1.7; s.default_value = q; v.default_value = q
        PEMICU.append(ganti)
    elif GAYA == "realistis" and not pijar: _usang(N, L, b, w, kasar, logam)
    elif GAYA == "neon" and not pijar: b.inputs["Base Color"].default_value = (*[c * .12 for c in w], 1); b.inputs["Roughness"].default_value = .22
    return m
def _usang(N, L, b, w, kasar, logam):
    """benda nyata tidak pernah satu warna: noda besar, bintik halus, kekasaran tak rata, permukaan sedikit bergelombang"""
    tc = N.new("ShaderNodeTexCoord"); g = N.new("ShaderNodeNewGeometry"); ob = N.new("ShaderNodeObjectInfo"); ad = N.new("ShaderNodeVectorMath"); ad.operation = "ADD"; L.new(tc.outputs["Object"], ad.inputs[0]); L.new(ob.outputs["Random"], ad.inputs[1])
    def nz(sk, det): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sk; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = .62; L.new(ad.outputs[0], n.inputs["Vector"]); return n.outputs[0]
    A_, B_ = nz(1.7, 8), nz(38, 4)
    def rp(x, lo, hi, a, c): q = N.new("ShaderNodeMapRange"); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = lo, hi, a, c; L.new(x, q.inputs[0]); return q.outputs[0]
    m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"; L.new(rp(A_, .32, .70, .62, 1.08), m.inputs[0]); L.new(rp(B_, .3, .7, .88, 1.08), m.inputs[1]); h = N.new("ShaderNodeHueSaturation"); h.inputs["Color"].default_value = (*w, 1); h.inputs["Saturation"].default_value = .90; L.new(m.outputs[0], h.inputs["Value"]); L.new(h.outputs[0], b.inputs["Base Color"]); L.new(rp(A_, .3, .7, min(1, kasar + .16), max(.03, kasar - .05)), b.inputs["Roughness"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .10 if logam < .5 else .035; bp.inputs["Distance"].default_value = .01; L.new(B_, bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
def gelombang(m, skala=6., kuat=.6, sumbu="Y"):
    """alur lembaran baja kontainer/seng pada bahan yang sudah ada"""
    N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); tc = N.new("ShaderNodeTexCoord"); w = N.new("ShaderNodeTexWave"); w.bands_direction = sumbu; w.inputs["Scale"].default_value = skala; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = kuat; bp.inputs["Distance"].default_value = .05; L.new(tc.outputs["Object"], w.inputs[0]); L.new(w.outputs[1], bp.inputs["Height"]); q = b.inputs["Normal"].links; q and L.new(q[0].from_socket, bp.inputs["Normal"]); L.new(bp.outputs[0], b.inputs["Normal"]); return m
def sebar(aset, titik, tinggi=None, simpan=None, r=random.Random(9), res="1k", variasi=.25):
    """tebar model pindaian Poly Haven (CC0); jaring dipakai bersama sehingga hemat memori. titik: [(x, y, z)]"""
    A0 = K.import_model(aset, (0, 0, -500), res=res); A0 = [q for q in A0 if any(o.type == "MESH" for o in [q, *q.children_recursive])]; bpy.context.view_layer.update(); O = []
    if simpan: A0 = [q for q in A0 if simpan in q.name] or A0
    for q in A0: q.location = (0, 0, 0); lo, hi = K._bbox([q]); O.append((q, lo, hi - lo))
    mx = max(u.z for _, _, u in O)
    for x, y, z in titik: q, lo, u = r.choice(O); k = (tinggi / mx if tinggi else 1) * r.uniform(1 - variasi, 1 + variasi); a = r.random() * 6.283; c = Vector(((lo.x + u.x / 2) * k, (lo.y + u.y / 2) * k, 0)); K.duplicate_linked([q], (x - c.x * math.cos(a) + c.y * math.sin(a), y - c.x * math.sin(a) - c.y * math.cos(a), z - lo.z * k), (0, 0, a) if q.rotation_mode != "QUATERNION" else (0, 0, a), k)
    for q, _, _ in O:
        for o in [q, *q.children_recursive]: o.hide_render = True
LANGIT = dict(siang=("kloofendal_48d_partly_cloudy_puresky", .85), pagi=("kloofendal_misty_morning_puresky", .9), sore=("industrial_sunset_02_puresky", .9), malam=("qwantani_night_puresky", .07), mendung=("kloofendal_overcast_puresky", .8))
def studio(kuat=.35, putar=0.):
    """pantulan studio foto untuk benda mengilap; tidak terlihat kamera"""
    K.world_hdri("studio_small_09", kuat, putar, "1k", bg_strength=0.0)
def pijar(w, k=6.): return bahan("pijar", w, pijar=k)
def catat(o, nama=None, gerak=True):
    if gerak and o not in ANIM: ANIM.append(o)
    if nama: NAMA[nama] = o
    return o
def simpul(nama, induk=None, loc=(0, 0, 0), gerak=True): o = bpy.data.objects.new(nama, None); bpy.context.scene.collection.objects.link(o); o.location = loc; o.parent = induk; return catat(o, nama) if gerak else o
def tempel(o, induk): o.parent = induk; return o
def kotak(x, y, z, w, d, h, m, r=.02, induk=None, rot=(0, 0, 0)): return tempel(K.box("k", (x, y, z), (w, d, h), m, 0 if GAYA == "rendah" else r, None, rot), induk)
def silinder(x, y, z, r, h, m, induk=None, rot=(0, 0, 0), sisi=40, bevel=.0): o = K.cylinder("s", (x, y, z), r, h, m, 10 if GAYA == "rendah" else sisi, None, rot, bevel); o.modifiers.new("e", "EDGE_SPLIT"); return tempel(o, induk)
def bola(x, y, z, r, m, induk=None, skala=None):
    if GAYA == "rendah": bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, z)); o = bpy.context.object; o.data.materials.append(m)
    else: o = K.sphere("b", (x, y, z), r, m, None, 32)
    if skala: o.scale = skala
    return tempel(o, induk)
def kerucut(x, y, z, r1, r2, h, m, induk=None, rot=(0, 0, 0), sisi=32):
    bpy.ops.mesh.primitive_cone_add(vertices=6 if GAYA == "rendah" else sisi, radius1=r1, radius2=r2, depth=h, location=(x, y, z), rotation=rot); o = bpy.context.object; o.data.materials.append(m)
    if GAYA != "rendah": o.data.shade_smooth(); o.modifiers.new("e", "EDGE_SPLIT")
    return tempel(o, induk)
def jaring(nama, V, F, m, lembut=False): q = bpy.data.meshes.new(nama); q.from_pydata(V, [], F); q.update(); o = bpy.data.objects.new(nama, q); bpy.context.scene.collection.objects.link(o); q.materials.append(m); lembut and q.shade_smooth(); return o
def lintasan(P, r, m, induk=None, tutup=False):
    c = bpy.data.curves.new("g", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; s = c.splines.new("POLY"); s.points.add(len(P) - 1); s.use_cyclic_u = tutup; [setattr(q, "co", (*p, 1)) for q, p in zip(s.points, P)]; c.materials.append(m); o = bpy.data.objects.new("g", c); bpy.context.scene.collection.objects.link(o); return tempel(o, induk)
def tulisan(x, ukuran, tebal, m, loc=(0, 0, 0), huruf="Cinzel-Bold", bevel=.012):
    c = bpy.data.curves.new("teks", "FONT"); c.body = x; c.size = ukuran; c.extrude = tebal; c.bevel_depth = bevel; c.bevel_resolution = 3; c.align_x = "CENTER"; c.align_y = "CENTER"; p = K.REPO / "assets" / "fonts" / f"{huruf}.ttf"
    if p.exists(): c.font = bpy.data.fonts.load(str(p), check_existing=True)
    c.materials.append(m); o = bpy.data.objects.new("teks", c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); return o


# ---------------------------------------------------------------- makhluk (metaball: anggota badan menyatu lembut)
class Makhluk:
    """tulang-tulang satu keluarga metaball; tiap frame: letak(nama, A, B) menaruh tulang dari titik A ke B"""
    n = 0
    def __init__(s, m, akar): Makhluk.n += 1; s.k = f"makhluk{'abcdefghij'[Makhluk.n % 10]}"; s.m = m; s.T = {}; s.akar = akar
    def tulang(s, nama, r, r2=None):
        q = bpy.data.metaballs.new(s.k); q.resolution = .06; q.render_resolution = .035; q.threshold = .35; o = bpy.data.objects.new(s.k, q); bpy.context.scene.collection.objects.link(o); q.materials.append(s.m); o.parent = s.akar; s.T[nama] = (o, r, r2 or r); return o
    def letak(s, nama, A, B):
        if nama not in s.T: return
        o, r, r2 = s.T[nama]; A, B = Vector(A), Vector(B); L = (B - A).length; q = o.data
        if not len(q.elements):
            n = max(2, int(math.ceil(L / (min(r, r2) * .7))) + 1)
            for i in range(n): u = i / (n - 1); e = q.elements.new(); e.type = "BALL"; e.radius = campur(r, r2, u) * 1.55; e.co = (0, 0, u * L)
        o.location = A; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (B - A).to_track_quat("Z", "Y") if L > 1e-4 else (1, 0, 0, 0); catat(o)
def lutut(A, B, l1, l2, arah):
    """sendi dua tulang: titik lutut/siku"""
    A, B, arah = Vector(A), Vector(B), Vector(arah); v = B - A; d = min(v.length, (l1 + l2) * .999); e = v.normalized(); a = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0, l1 * l1 - a * a)); p = (arah - e * arah.dot(e)); return A + e * a + p.normalized() * h
def tapak(s, fase, langkah, angkat):
    """kaki menapak diam terhadap tanah (60% siklus) lalu mengayun; s = jarak tempuh. -> (dx relatif badan, tinggi)"""
    u = (s / langkah + fase) % 1; D = .6
    if u < D: return (campur(.5, -.5, u / D)) * langkah * D, 0.
    v = (u - D) / (1 - D); return campur(-.5, .5, halus(v)) * langkah * D, math.sin(math.pi * v) * angkat


# ---------------------------------------------------------------- volume & cuaca
def volume(nama, loc, ukuran, jenis="api", kuat=1., mulai=0., lama=None, seed=0.):
    """api | asap | ledakan | awan: kabut berpola derau yang bergerak naik/mengembang (prosedural, bukan simulasi cairan)"""
    bpy.ops.mesh.primitive_cube_add(size=2, location=loc); o = bpy.context.object; o.name = nama; o.scale = [u / 2 for u in ukuran]; o.visible_shadow = jenis != "api"; m = bpy.data.materials.new(nama); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); out = N.new("ShaderNodeOutputMaterial")
    def mt(op, a, b=None, c=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    tc = N.new("ShaderNodeTexCoord").outputs["Object"]; sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc, sp.inputs[0]); X, Y, Z = sp.outputs; mp = N.new("ShaderNodeMapping"); L.new(tc, mp.inputs[0]); mp.inputs["Scale"].default_value = [u / min(ukuran) for u in ukuran]; ns = N.new("ShaderNodeTexNoise"); ns.noise_dimensions = "4D"; ns.inputs["Scale"].default_value = {"api": 1.5, "asap": 1.3, "ledakan": 1.6, "awan": 1.1}[jenis]; ns.inputs["Detail"].default_value = 5; ns.inputs["Roughness"].default_value = .6; ns.inputs["Distortion"].default_value = .5; L.new(mp.outputs[0], ns.inputs["Vector"]); nz = ns.outputs[0]
    h = mt("MULTIPLY_ADD", Z, .5, .5); rr = mt("SQRT", mt("ADD", mt("MULTIPLY", X, X), mt("MULTIPLY", Y, Y)))
    if jenis == "api": bentuk = mt("SUBTRACT", mt("MULTIPLY_ADD", h, -.95, .92), mt("MULTIPLY", rr, mt("MULTIPLY_ADD", h, .9, .95)))
    elif jenis == "asap": bentuk = mt("SUBTRACT", mt("MULTIPLY_ADD", h, .45, .30), mt("ADD", mt("MULTIPLY", rr, .9), mt("POWER", h, 6)))
    else: bentuk = mt("SUBTRACT", .72, mt("SQRT", mt("ADD", mt("MULTIPLY", rr, rr), mt("MULTIPLY", Z, Z))))
    kd = N.new("ShaderNodeValue"); kd.outputs[0].default_value = 1; pd = mt("MAXIMUM", mt("ADD", bentuk, mt("MULTIPLY", mt("SUBTRACT", nz, .5), 2.2 if jenis != "awan" else 2.8)), 0); pd = mt("MINIMUM", mt("MULTIPLY", pd, 2.2), 1); v = N.new("ShaderNodeVolumePrincipled"); pn = N.new("ShaderNodeValue")
    d = {"api": 1.2, "asap": 5., "ledakan": 7., "awan": .7}[jenis] * kuat / max(.3, min(ukuran)) * 1.6; L.new(mt("MULTIPLY", mt("MULTIPLY", pd, d), kd.outputs[0]), v.inputs["Density"]); v.inputs["Color"].default_value = (*{"api": (.05, .04, .04), "asap": (.10, .10, .11), "ledakan": (.09, .07, .06), "awan": (.9, .92, .95)}[jenis], 1)
    if jenis in ("api", "ledakan"):
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .05; e[0].color = (.5, .02, 0, 1); e[1].position = .95; e[1].color = (1, .62, .18, 1); q = e.new(.45); q.color = (1, .17, .01, 1); L.new(pd, r.inputs[0]); L.new(r.outputs[0], v.inputs["Emission Color"]); L.new(mt("MULTIPLY", mt("MULTIPLY", mt("POWER", pd, 2), pn.outputs[0]), kd.outputs[0]), v.inputs["Emission Strength"]); pn.outputs[0].default_value = 4.2 * kuat
    L.new(v.outputs[0], out.inputs["Volume"]); o.data.materials.append(m); mp0 = mp.inputs["Location"]; U = list(o.scale)
    def f(t):
        q = t - mulai; ns.inputs["W"].default_value = seed + q * (.55 if jenis == "api" else .28)
        if jenis == "ledakan":
            g = 1 - math.exp(-max(0, q) * 5.5); o.hide_render = q < 0 or (lama and q > lama); o.scale = [u * (.18 + .82 * g) * (1 + .10 * max(0, q)) for u in U]; o.location.z = loc[2] + .35 * max(0, q); pn.outputs[0].default_value = 16 * kuat * math.exp(-max(0, q) * 2.6); kd.outputs[0].default_value = max(0, 1 - max(0, q - .8) / ((lama or 4) - .8)) / (.25 + .75 * g)
        else: mp0.default_value[2] = -t * {"api": 1.5, "asap": .55, "awan": .02}[jenis]; kd.outputs[0].default_value = halus(rentang(q, 0, 1.2)) if mulai > 0 else 1
    PEMICU.append(f); return o
def cuaca(jenis, luas=16., tinggi=9., n=None, pusat=(0, 0), angin=.12):
    """hujan | salju | abu: butiran berulang mulus; satu objek jaring sehingga ringan"""
    rnd = random.Random(4); laju, n = {"hujan": (8.5, n or 5200), "salju": (1.1, n or 3600), "abu": (.55, n or 1300), "gelembung": (-.8, n or 260)}[jenis]; V, F = [], []
    for i in range(n):
        x, y, z = (rnd.random() - .5) * luas, (rnd.random() - .5) * luas, rnd.random() * tinggi
        for dz in (0, tinggi):
            b = len(V); q = z + dz
            if jenis == "hujan": w, h = .0035, rnd.uniform(.18, .34); V += [(x - w, y, q), (x + w, y, q), (x + w + angin * h, y, q + h), (x - w + angin * h, y, q + h)]; F.append((b, b + 1, b + 2, b + 3))
            elif jenis == "gelembung":          # bola bulat, bukan intan; kecil supaya tidak mencolok di dekat kamera
                r = .004 + .014 * ((i * 37 % 97) / 97) ** 2; V += [(x + r * math.sin(math.pi * e / 6) * math.cos(math.pi * k / 4), y + r * math.sin(math.pi * e / 6) * math.sin(math.pi * k / 4), q + r * math.cos(math.pi * e / 6)) for e in range(7) for k in range(8)]; F += [(b + e * 8 + k, b + (e + 1) * 8 + k, b + (e + 1) * 8 + (k + 1) % 8, b + e * 8 + (k + 1) % 8) for e in range(6) for k in range(8)]
            else: r = rnd.uniform(.010, .026) * (1 if jenis != "gelembung" else 1.3); V += [(x + r, y, q), (x - r, y, q), (x, y + r, q), (x, y - r, q), (x, y, q + r), (x, y, q - r)]; F += [(b, b + 2, b + 4), (b + 2, b + 1, b + 4), (b + 1, b + 3, b + 4), (b + 3, b, b + 4), (b + 2, b, b + 5), (b + 1, b + 2, b + 5), (b + 3, b + 1, b + 5), (b, b + 3, b + 5)]
    m = {"hujan": lambda: K.mat_basic("hujan", (.75, .82, .9), rough=.1, emission=(.6, .7, .8), estr=.35, alpha=.42), "salju": lambda: K.mat_basic("salju", (.95, .96, 1), rough=.8, emission=(1, 1, 1), estr=.25), "abu": lambda: K.mat_basic("abu", (.25, .22, .2), rough=1), "gelembung": lambda: K.mat_basic("gelembung", (.8, .95, 1), rough=.1, emission=(.6, .9, 1), estr=.6, alpha=.6)}[jenis](); o = jaring("cuaca", V, F, m); o.visible_shadow = False; jenis == "gelembung" and o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    def f(t): z = (laju * t) % tinggi; o.location = (pusat[0] + (angin * laju * (t % (tinggi / abs(laju))) * -.0 if jenis == "hujan" else .22 * goyang(t * .8)), pusat[1], -z); 
    GERAK.append(f); return o          # tidak dikunci: posisinya meloncat saat berulang
def laut(ukuran=90., ombak=1.2, angin=14., warna_=(.004, .022, .032), loc=(0, 0, 0), res=11, ulang=1, buih=True):
    """laut simulasi spektrum (Ocean modifier). -> (objek, tinggi(x, y, t))"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; q = o.modifiers.new("laut", "OCEAN"); q.geometry_mode = "GENERATE"; q.repeat_x = q.repeat_y = ulang; q.resolution = q.viewport_resolution = res; q.spatial_size = int(ukuran); q.wave_scale = ombak; q.wind_velocity = angin; q.choppiness = 1.05; q.wave_alignment = .35; q.random_seed = 3
    if buih: q.use_foam = True; q.foam_layer_name = "buih"; q.foam_coverage = .10 if ombak < 2 else .32
    m = K.mat_basic("air_laut", warna_, rough=.06, spec=.5); m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); a = N.new("ShaderNodeTexNoise"); a.noise_dimensions = "4D"; a.inputs["Scale"].default_value = 1.6; a.inputs["Detail"].default_value = 5; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .22; bp.inputs["Distance"].default_value = .12; L.new(tc.outputs["Object"], a.inputs["Vector"]); L.new(a.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    if buih:
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "buih"; r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .25; r.color_ramp.elements[1].position = .85; mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3; n2.inputs["Detail"].default_value = 8; L.new(tc.outputs["Object"], n2.inputs["Vector"]); r2 = N.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position = .42; r2.color_ramp.elements[1].position = .62; L.new(n2.outputs[0], r2.inputs[0]); L.new(at.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], mu.inputs[0]); L.new(r2.outputs[0], mu.inputs[1]); mc = N.new("ShaderNodeMix"); mc.data_type = "RGBA"; mc.inputs[6].default_value = (*warna_, 1); mc.inputs[7].default_value = (.75, .82, .84, 1); L.new(mu.outputs[0], mc.inputs[0]); L.new(mc.outputs[2], b.inputs["Base Color"]); mr = N.new("ShaderNodeMath"); mr.operation = "MULTIPLY_ADD"; mr.inputs[1].default_value = .6; mr.inputs[2].default_value = .06; L.new(mu.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], b.inputs["Roughness"])
    o.data.materials.append(m); GERAK.append(lambda t: (setattr(q, "time", t * 1.1 + 2), a.inputs["W"].__setattr__("default_value", t * .8)))
    def tinggi(x, y, t):
        if tinggi.t != t: q.time = t * 1.1 + 2; dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).data; n = len(me.vertices); V = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", V); tinggi.V = V.reshape(-1, 3); tinggi.t = t
        V = tinggi.V; e = (V[:, 0] - (x - loc[0])) ** 2 + (V[:, 1] - (y - loc[1])) ** 2; return float(V[np.argpartition(e, 6)[:6], 2].mean()) + loc[2]
    tinggi.t = None; return o, tinggi


# ---------------------------------------------------------------- tokoh 2.5D di dalam ruang
def tokoh25(nama, q, folder, asal, fps, pijar_=.16):
    """bidang bergambar tokoh yang selalu menghadap kamera; peta normal memberi volume sehingga lampu set membentuk badannya"""
    lb, tg, al = q["ukuran"]; u = .02 * q["tinggi"]; w, h = lb * u, tg * u; o = jaring("tokoh_" + nama, [(-w / 2, 0, -al * u), (w / 2, 0, -al * u), (w / 2, 0, h - al * u), (-w / 2, 0, h - al * u)], [(0, 1, 2, 3)], bpy.data.materials.new("tokoh_" + nama)); uv = o.data.uv_layers.new(name="UV"); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; m = o.data.materials[0]; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; T = {int(i): p for i, p in q["pos"].items()}; i0 = min(T); I = []
    for akhir, ruang in (("", "sRGB"), ("n", "Non-Color")): t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{folder}/{nama}_{i0:05d}{akhir}.png"); t.image.colorspace_settings.name = ruang; t.extension = "CLIP"; I.append((t, akhir))
    nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1; L.new(I[1][0].outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"]); L.new(I[0][0].outputs[0], b.inputs["Base Color"]); L.new(I[0][0].outputs[1], b.inputs["Alpha"]); L.new(I[0][0].outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = pijar_; b.inputs["Roughness"].default_value = .62; b.inputs["Specular IOR Level"].default_value = .35; catat(o, nama); jejak = simpul("jejak_" + nama, None, (0, 0, 0)); NAMA[nama] = jejak
    def dekat(t): i = int(round(t * fps)); return i if i in T else min(T, key=lambda j: abs(j - i))
    def letak(t): i = dekat(t); p = Vector(T[i]) + asal; o.location = p; jejak.location = p; o.hide_render = int(round(t * fps)) not in T
    def hadap(): c = bpy.context.scene.camera; bpy.context.view_layer.update(); v = c.matrix_world.translation - o.location; o.rotation_euler = (0, 0, math.atan2(v.x, -v.y))
    def ganti(t):
        i = dekat(t)
        for tx, ak in I: tx.image.filepath = f"{folder}/{nama}_{i:05d}{ak}.png"; tx.image.reload()
    GERAK.append(letak); PEMICU.append(ganti); HADAP.append(hadap); return o
HADAP = []


# ---------------------------------------------------------------- kamera
KAMERA = "diam orbit dolly_masuk dolly_keluar crane drone genggam lacak pov pan tilt dolly_zoom rak_fokus lebar_ke_dekat".split()
def kamera(k, d):
    """k: jenis, sasaran, jarak, tinggi, sudut (derajat; 0 = dari -y), lensa, sapu, ikut (nama objek), fokus, fokus2, bukaan"""
    c = K.camera((0, -5, 2), (0, 0, 1), lens=k.get("lensa", 35)); c.constraints.clear(); c.rotation_mode = "QUATERNION"; j = k.get("jenis", "dolly_masuk"); S = Vector(k.get("sasaran", (0, 0, 1))); R, h, a0, sp = k.get("jarak", 6.), k.get("tinggi", 1.6), math.radians(k.get("sudut", 0)), math.radians(k.get("sapu", 40)); D = c.data
    if k.get("bukaan"): D.dof.use_dof = True; D.dof.aperture_fstop = k["bukaan"]
    ik = NAMA.get(k.get("ikut")) if k.get("ikut") else None
    def f(t):
        u = halus(t / d); r, a, z, T = R, a0, h, S.copy(); lens = k.get("lensa", 35); bpy.context.view_layer.update()
        if ik and j not in ("pov",): T = ik.matrix_world.translation + Vector(k.get("geser", (0, 0, 0)))
        if j == "orbit": a = a0 + sp * (u - .5)
        elif j == "dolly_masuk": r = R * campur(1.18, .88, u)
        elif j == "dolly_keluar": r = R * campur(.8, 1.25, u)
        elif j == "lebar_ke_dekat": r = R * campur(2.6, .8, u); z = h * campur(1.8, 1, u)
        elif j == "crane": z = h * campur(.35, 1.9, u); r = R * campur(1.0, 1.12, u)
        elif j == "drone": a = a0 + sp * (u - .5); z = h * campur(1.35, .85, u); r = R * campur(1.35, .85, u)
        elif j == "dolly_zoom": r = R * campur(1.5, .7, u); lens = lens * r / R
        p = T + Vector((math.sin(a) * r, -math.cos(a) * r, z - T.z if not ik else z)); q = None
        if j == "pov" and ik: M = ik.matrix_world; p = M @ Vector(k.get("geser", (0, 0, 1))); T = M @ (Vector(k.get("geser", (0, 0, 1))) + Vector(k.get("pandang", (0, -10, -.4))))
        if j == "pan": e = campur(-.5, .5, u) * sp; v = T - p; T = p + Matrix.Rotation(-e, 3, "Z") @ v
        if j == "tilt": T = T + Vector((0, 0, campur(.55, -.05, u) * R * .8))
        if j in ("genggam", "pov"): q = k.get("goyang", .010) * R; p += Vector((goyang(t, 1), goyang(t, 5), goyang(t * 1.3, 9))) * q; T += Vector((goyang(t, 3), 0, goyang(t, 7))) * q * .8
        if k.get("guncang"): e = t - k.get("guncang_di", 0); g = k["guncang"] * math.exp(-e * 2.4) * .06 * R if e > 0 else 0; p += Vector((math.sin(e * 31), math.sin(e * 27 + 1), math.sin(e * 35 + 2))) * g * .3
        c.location = p; c.rotation_quaternion = (T - p).to_track_quat("-Z", "Y"); D.lens = lens
        if k.get("bukaan"): f1 = k.get("fokus") or (T - p).length; D.dof.focus_distance = campur(f1, k.get("fokus2", f1), halus(rentang(t, d * .35, d * .65))) if j == "rak_fokus" else f1
    f.c = c; return f


# ---------------------------------------------------------------- render
def tangga(t, fps, tahan): return math.floor(t * fps / tahan + 1e-6) * tahan / fps
def siapkan(W, H, sampel, d, fps, kam, tahan=1, rana=.5, samar=.45):
    sc = K.setup_render(W, H, samples=sampel, exposure=bpy.context.scene.view_settings.exposure, look="AgX - Medium High Contrast"); sc.render.fps = fps; n = max(1, round(d * fps)); sc.frame_start, sc.frame_end = 0, n - 1; sc.render.image_settings.color_mode = "RGB"; sc.cycles.volume_step_rate = 2; sc.cycles.volume_max_steps = 96; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12; sc.render.use_persistent_data = True
    if GAYA == "kartun": sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.cycles.use_denoising = False; sc.render.use_freestyle = True; vl = bpy.context.view_layer; ls = vl.freestyle_settings.linesets[0] if len(vl.freestyle_settings.linesets) else vl.freestyle_settings.linesets.new("garis"); ls.linestyle = ls.linestyle or bpy.data.linestyles.new("garis"); ls.linestyle.thickness = max(1.3, W / 380 if W < H else H / 380); ls.linestyle.color = (.02, .015, .03); ls.select_crease = ls.select_silhouette = ls.select_border = True
    elif samar: K.compositor(bloom=samar, bloom_size=.5)
    ANIM.append(kam.c)
    for i in range(n):
        sc.frame_set(i); t = tangga(i / fps, fps, tahan); [g(t) for g in GERAK]; bpy.context.view_layer.update(); kam(i / fps if tahan == 1 else t); [g() for g in HADAP]
        for o in ANIM:
            o.keyframe_insert("location", frame=i); o.keyframe_insert("rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler", frame=i); o.keyframe_insert("scale", frame=i)
        kam.c.data.keyframe_insert("lens", frame=i)
        if kam.c.data.dof.use_dof: kam.c.data.dof.keyframe_insert("focus_distance", frame=i)
    if rana and tahan == 1 and GAYA != "kartun": sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = rana
    return n
def render(F, keluar, fps, tahan):
    sc = bpy.context.scene; import shutil; ulang = {}
    if sc.rigidbody_world or any(m.type == "CLOTH" for o in sc.objects for m in o.modifiers): [sc.frame_set(i) for i in range(0, max(F) + 1)]          # simulasi harus dihitung berurutan
    for i in F:
        p = keluar / f"f{i:05d}.png"
        if p.exists() and p.stat().st_size: continue
        a = i - i % tahan; q = keluar / f"f{a:05d}.png"
        if tahan > 1 and a != i and q.exists() and q.stat().st_size: shutil.copyfile(q, p); continue
        t = tangga(i / fps, fps, tahan); sc.frame_set(i); [g(t) for g in PEMICU]; [g(t) for g in GERAK]; sc.render.filepath = str(p.with_suffix(".tmp.png")); bpy.ops.render.render(write_still=True); Path(sc.render.filepath).rename(p)
