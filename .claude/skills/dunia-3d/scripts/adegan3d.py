"""ADEGAN 3D — tiap set: fungsi(isi, d) membangun dunia + gerak, mengembalikan setelan kamera bawaan. Daftar di SET."""
import math, random
import bpy, numpy as np
from mathutils import Vector, noise
import alat3d as A
from alat3d import K, Makhluk, bahan, bola, campur, catat, cuaca, goyang, halus, jaring, jepit, kerucut, kotak, laut, lintasan, lutut, pijar, rentang, silinder, simpul, tapak, tempel, tulisan, volume, warna
SET = {}
def adegan(nama):
    def q(f): SET[nama] = f; return f
    return q
R = random.Random(7)
def langit(isi, siang=(22, 215, .22), hdri=None):
    """langit menurut `waktu`; gaya kartun/liat memakai warna rata"""
    w = isi.get("waktu", "siang"); g = A.GAYA
    if g in ("kartun", "rendah"): c = {"siang": "#8fd0f2", "pagi": "#ffd9b0", "sore": "#f4a07a", "malam": "#1b2550"}[w]; K.world_color(warna(c), 1.0 if g == "kartun" else .9); K.light_sun((48, 0, -36), 3.2 if w != "malam" else .8, (1, .93, .84) if w != "malam" else (.6, .7, 1), .03); return
    if g == "liat": K.world_color(warna({"siang": "#bcd9ea", "malam": "#20284a"}.get(w, "#e8c39c")), .7); K.light_sun((48, 0, -36), 3, (1, .92, .82), .12); return
    n, k = A.LANGIT["mendung" if isi.get("cuaca") in ("mendung", "hujan", "badai", "kabut") and w != "malam" else w]; K.world_hdri(hdri or n, k * isi.get("terang", 1), isi.get("putar_langit", siang[1] - 180))
def tanah(w, ukuran=80, kasar=.95, tekstur=None, skala=.25):
    if A.GAYA == "realistis" and tekstur: return K.plane("tanah", (0, 0, 0), (ukuran, ukuran), K.mat_pbr("tanah" + tekstur, tekstur, scale=skala))
    return K.plane("tanah", (0, 0, 0), (ukuran, ukuran), bahan("tanah", w, kasar))
def pohon(x, y, s=1., w="#4c9a4f", m="#6b4a32"):
    silinder(x, y, .7 * s, .10 * s, 1.4 * s, bahan("batang", m, .9)); [bola(x + a * s, y + b * s, c * s, q * s, bahan("daun" + w, w, .85)) for a, b, c, q in ((0, 0, 2.0, .75), (.45, .1, 1.65, .5), (-.42, -.12, 1.7, .52), (.05, .3, 2.5, .45))]


# ================================================================ makhluk
def manusia(p, kulit="#c98d62", baju="#d8572a", celana="#2d3e63", tinggi=1.7, aksi="jalan", mulai=(0, 0), arah=0., laju=1.2, d=4., nama="tokoh"):
    """orang bergaya (liat/kartun/rendah): bukan manusia fotoreal. aksi: jalan | lari | diam | lambai | duduk"""
    k = tinggi / 1.7; akar = simpul(nama, None, (*mulai, 0)); akar.rotation_euler.z = math.radians(arah); MK, MB, MC = bahan("kulit", kulit, .6), bahan("baju", baju, .8), bahan("celana", celana, .85); B, C, H = Makhluk(MB, akar), Makhluk(MC, akar), Makhluk(MK, akar)
    B.tulang("dada", .17 * k, .145 * k); [B.tulang("lengan" + q, .062 * k, .055 * k) or B.tulang("hasta" + q, .055 * k, .05 * k) for q in "ab"]; C.tulang("panggul", .13 * k, .13 * k); [C.tulang("paha" + q, .085 * k, .07 * k) or C.tulang("betis" + q, .068 * k, .05 * k) for q in "ab"]; [H.tulang("tangan" + q, .055 * k) for q in "ab"]
    kep = bola(0, 0, 0, .20 * k, MK, akar, (1, .95, 1.08)); catat(kep); ram = bola(0, .03 * k, .055 * k, .205 * k, bahan("rambut", "#2a1b14", .8), kep, (1.02, 1, .92)); ram.location = (0, .035 * k, .05 * k); [bola(sx * .075 * k, -.172 * k, .01 * k, .026 * k, bahan("mata", "#120c0a", .25), kep) for sx in (-1, 1)]; bola(0, -.195 * k, -.035 * k, .024 * k, MK, kep); lintasan([(.05 * k * math.sin(a), -.183 * k + .02 * abs(a), (-.085 - .02 * math.cos(a)) * k) for a in np.linspace(-1.1, 1.1, 9)], .007 * k, bahan("mulut", "#7c2a20", .5), kep); sep = [catat(bola(0, 0, 0, .075 * k, bahan("sepatu", "#241d1c", .6), akar, (.8, 1.5, .62))) for _ in "ab"]
    lari = aksi == "lari"; v = {"jalan": laju, "lari": max(2.6, laju)}.get(aksi, 0); ln = (1.9 if lari else 1.25) * k
    def f(t):
        s = v * t; akar.location = (mulai[0] + math.sin(math.radians(arah)) * s, mulai[1] - math.cos(math.radians(arah)) * s, 0); f_ = s / ln * 2 * math.pi if v else 0; ds = .42 * k if aksi == "duduk" else 0; nf = .006 * math.sin(t * 1.9); hz = (.88 - (.05 if lari else 0)) * k + (.025 * math.cos(2 * f_) * k * (2 if lari else 1) if v else nf) - ds; lean = (-.16 if lari else -.05) * k if v else 0; P = Vector((.018 * k * math.sin(f_), .10 * k if ds else 0, hz)); L = P + Vector((0, lean, .50 * k + nf)); C.letak("panggul", P + Vector((-.05 * k, 0, 0)), P + Vector((.05 * k, 0, 0))); B.letak("dada", P + Vector((0, 0, .10 * k)), L); kep.location = L + Vector((0, lean * .35 - .02 * k, .30 * k)); kep.rotation_euler = (.04 * math.sin(2 * f_ + .6) + .03 * goyang(t, 2), 0, .10 * goyang(t * .7, 4))
        for i, (q, sx) in enumerate(zip("ab", (-1, 1))):
            dx, dz = tapak(s, .5 * i, ln, (.30 if lari else .13) * k) if v else (0, 0); A_ = P + Vector((sx * .085 * k, 0, -.02 * k)); F = Vector((sx * .09 * k, -dx + (-.40 * k if ds else 0), .09 * k + dz)); lt = lutut(A_, F, .41 * k, .41 * k, (sx * .1, -1, .1)); C.letak("paha" + q, A_, lt); C.letak("betis" + q, lt, F); sep[i].location = F + Vector((0, -.045 * k, -.035 * k)); sep[i].rotation_euler.x = dz * 1.5
            ay = math.sin(f_ + math.pi * (1 - i)) if v else .12 * goyang(t * .6, i * 3); S = L + Vector((sx * .20 * k, 0, -.04 * k)); T = P + Vector((sx * .27 * k, -(.10 + .24 * ay * (1.1 if lari else 1)) * k, (.02 + .07 * max(0, ay) + (.20 if lari else 0)) * k))
            if aksi == "lambai" and i == 1: u = halus(rentang(t, .3, .9)); T = T.lerp(L + Vector((.40 * k + .10 * k * math.sin(t * 7) * u, -.12 * k, .42 * k)), u)
            if ds: T = P + Vector((sx * .10 * k, -.32 * k, .10 * k))
            e = lutut(S, T, .27 * k, .25 * k, (sx * .5, .8, -.4)); B.letak("lengan" + q, S, e); B.letak("hasta" + q, e, T); H.letak("tangan" + q, T, T + (T - e).normalized() * .05 * k)
    A.GERAK.append(f); return akar
HEWAN = dict(kuda=dict(w="#6b4026", t=1.45, pj=1.35, r=.27, leher=.62, naik=.55, kep=.20, ekor=.6, telinga=.12), anjing=dict(w="#b9854f", t=.55, pj=.62, r=.12, leher=.18, naik=.14, kep=.115, ekor=.32, telinga=.09), kucing=dict(w="#d98b45", t=.32, pj=.42, r=.085, leher=.09, naik=.07, kep=.09, ekor=.36, telinga=.07), gajah=dict(w="#8b8d92", t=2.3, pj=2.1, r=.72, leher=.4, naik=.15, kep=.46, ekor=.8, telinga=.5))
def hewan(jenis="kuda", mulai=(0, 0), arah=90., laju=None, nama="hewan", w=None):
    """hewan berkaki empat: kaki menapak sesuai jarak tempuh, punggung lentur, kepala mengangguk, ekor menyusul"""
    h = HEWAN[jenis]; w = w or h["w"]; laju = laju if laju is not None else h["t"] * 1.0 + .3; akar = simpul(nama, None, (*mulai, 0)); akar.rotation_euler.z = math.radians(arah); m = bahan("bulu" + jenis, w, .85); X = Makhluk(m, akar); t0, pj, r = h["t"], h["pj"], h["r"]; X.tulang("badan", r, r * .92); X.tulang("leher", r * .62, r * .40); X.tulang("moncong", h["kep"] * .72, h["kep"] * .46); X.tulang("ekor1", r * .22, r * .16); X.tulang("ekor2", r * .16, r * .08); tb = r * (.30 if jenis != "gajah" else .36)
    for q in "abcd": X.tulang("atas" + q, tb * 1.25, tb * .85); X.tulang("bawah" + q, tb * .8, tb * .62)
    if jenis == "gajah": [X.tulang(f"belalai{i}", .17 - .03 * i, .15 - .03 * i) for i in range(3)]
    mt = [catat(bola(0, 0, 0, h["kep"] * .15, bahan("mata", "#120c0a", .2), akar)) for _ in "ab"]; tl = [catat(kerucut(0, 0, 0, h["telinga"] * .5, .002, h["telinga"] * 1.4, m, akar) if jenis != "gajah" else bola(0, 0, 0, h["telinga"], m, akar, (.12, .8, 1))) for _ in "ab"]; sr = catat(bola(0, 0, 0, h["kep"] * .22, bahan("hidung", "#1c1412", .4), akar)) if jenis in ("anjing", "kucing") else None; ln = t0 * 1.25; lk = t0 - r * .75
    def f(t):
        s = laju * t; a = math.radians(arah); akar.location = (mulai[0] + math.sin(a) * s, mulai[1] - math.cos(a) * s, 0); g = 2 * math.pi * s / ln; b = .02 * t0 * math.sin(2 * g) if laju else .006 * math.sin(t * 2); F = Vector((0, -pj / 2, t0 + b)); Bk = Vector((0, pj / 2, t0 - b * .6)); X.letak("badan", F, Bk); an = math.sin(2 * g - .7) * .05 * t0 if laju else .03 * goyang(t) * t0; N = F + Vector((.05 * goyang(t * .6, 2), -h["leher"], h["naik"] + an)); X.letak("leher", F + Vector((0, 0, r * .25)), N); O = N + Vector((0, -h["kep"] * 1.35, -h["kep"] * .55)); X.letak("moncong", N, O)
        for i, sx in enumerate((-1, 1)): mt[i].location = N + Vector((sx * h["kep"] * .62, -h["kep"] * .42, h["kep"] * .28)); tl[i].location = N + (Vector((sx * h["kep"] * .5, h["kep"] * .25, h["kep"] * 1.0)) if jenis != "gajah" else Vector((sx * .52, .25, 0))); tl[i].rotation_euler = (.15 * goyang(t * 1.7, i), 0, sx * (.25 + .15 * math.sin(t * 2)) if jenis == "gajah" else 0)
        if sr: sr.location = O + Vector((0, -h["kep"] * .62, h["kep"] * .18))
        E = Bk + Vector((0, r * .8, r * .4)); e1 = E + Vector((.35 * h["ekor"] * math.sin(t * 2.6 - .4), h["ekor"] * .35, -h["ekor"] * .25 if jenis in ("kuda", "gajah") else h["ekor"] * .3)); X.letak("ekor1", E, e1); X.letak("ekor2", e1, e1 + Vector((.45 * h["ekor"] * math.sin(t * 2.6 - 1.2), h["ekor"] * .1, h["ekor"] * (-.45 if jenis in ("kuda", "gajah") else .4))))
        for i, (q, sx, y, fs) in enumerate((("a", -1, -pj / 2, 0), ("b", 1, -pj / 2, .5), ("c", -1, pj / 2, .75), ("d", 1, pj / 2, .25))):
            dx, dz = tapak(s, fs, ln, t0 * .16) if laju else (0, 0); P = Vector((sx * r * .55, y, t0 - r * .3 + b * (1 if i < 2 else -.6))); T = Vector((sx * r * .5, y - dx, tb * .62 + dz)); k = lutut(P, T, lk * .56, lk * .56, (0, 1 if i < 2 else -1, 0) if i >= 2 else (0, -1, 0)); X.letak("atas" + q, P, k); X.letak("bawah" + q, k, T)
        if jenis == "gajah":
            p = O
            for i in range(3): z = p + Vector((.10 * math.sin(t * 1.4 - i * .7), -.10 - .07 * i * math.sin(t * .9 - i), -.42)); X.letak(f"belalai{i}", p, z); p = z
    A.GERAK.append(f); return akar
def burung(mulai, akhir, d, s=1., fase=0., w="#2b3440"):
    a = simpul("burung", None, mulai); m = bahan("burung", w, .7); bola(0, 0, 0, .12 * s, m, a, (.8, 2.1, .8)); bola(0, -.27 * s, .05 * s, .075 * s, m, a); kerucut(0, -.37 * s, .045 * s, .025 * s, .001, .09 * s, bahan("paruh", "#e39a2d", .5), a, (math.pi / 2, 0, 0)); jaring_ekor = jaring("ekor", [(-.03 * s, .2 * s, 0), (.03 * s, .2 * s, 0), (.10 * s, .46 * s, .0), (-.10 * s, .46 * s, .0)], [(0, 1, 2, 3)], m); tempel(jaring_ekor, a); S = []
    for sx in (-1, 1): p = simpul("p", a, (sx * .07 * s, 0, .03 * s)); o = jaring("sayap", [(0, -.11 * s, 0), (0, .13 * s, 0), (sx * .36 * s, .11 * s, 0), (sx * .36 * s, -.12 * s, 0)], [(0, 1, 2, 3)], m); tempel(o, p); q = simpul("q", p, (sx * .36 * s, 0, 0)); o = jaring("ujung", [(0, -.12 * s, 0), (0, .11 * s, 0), (sx * .40 * s, .10 * s, 0), (sx * .30 * s, -.06 * s, 0)], [(0, 1, 2, 3)], m); tempel(o, q); S.append((sx, p, q))
    V = Vector(akhir) - Vector(mulai); a.rotation_euler.z = math.atan2(V.x, -V.y)
    def f(t):
        luncur = halus(rentang(math.sin(t * .8 + fase), .35, .75)); g = 2 * math.pi * 2.6 * t + fase; y = math.sin(g); a.location = Vector(mulai) + V * (t / d) + Vector((0, 0, -.05 * s * y * (1 - luncur) + .3 * s * math.sin(t * .9 + fase)))
        for sx, p, q in S: p.rotation_euler.y = -sx * campur(.75 * y + .12, .16, luncur); q.rotation_euler.y = -sx * campur(.65 * math.sin(g - .9) - .10, -.05, luncur)
    A.GERAK.append(f); return a
def ikan(mulai, arah, laju, s=1., w="#e8892b", fase=0.):
    """ikan: satu badan mulus yang meliuk dari kepala ke ekor, punggung gelap perut terang, sirip dan ekor ikut lentur"""
    a = simpul("ikan", None, mulai); a.rotation_euler.z = math.radians(arah); m = bahan("ikan" + w, w, .32, lapis=.5); m.use_backface_culling = False; nt = m.node_tree
    if not nt.nodes.get("perut"):
        N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); g = N.new("ShaderNodeNewGeometry"); g.name = "perut"; sp, rp, tc, vo, mx = N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB"), N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexVoronoi"), N.new("ShaderNodeBump"); c = warna(w); rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .22, .80; rp.color_ramp.elements[0].color = (.72, .74, .70, 1); rp.color_ramp.elements[1].color = (*[q * .22 for q in c], 1); e = rp.color_ramp.elements.new(.50); e.color = (*c, 1)
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; L.new(g.outputs["Normal"], sp.inputs[0]); L.new(sp.outputs[2], mr.inputs["Value"]); L.new(mr.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], b.inputs["Base Color"]); vo.inputs["Scale"].default_value = 60; mx.inputs["Strength"].default_value = .25; L.new(tc.outputs["Object"], vo.inputs["Vector"]); L.new(vo.outputs[0], mx.inputs["Height"]); L.new(mx.outputs[0], b.inputs["Normal"])
    n = 14; prof = ((-.24, .004, 0), (-.225, .03, 0), (-.18, .068, 0), (-.10, .112, 0), (0, .135, .004), (.10, .125, .006), (.20, .092, .004), (.30, .055, 0), (.37, .034, 0), (.41, .030, 0)); V = [(r * .46 * s * math.cos(2 * math.pi * k / n), y * s, (r * math.sin(2 * math.pi * k / n) + z) * s) for y, r, z in prof for k in range(n)]; F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]; F.append(tuple(range(n)))
    def bidang(T): i = len(V); V.extend((x * s, y * s, z * s) for x, y, z in T); F.append(tuple(range(i, i + len(T))))
    bidang(((0, .40, .028), (0, .47, .10), (0, .62, .19), (0, .55, .07), (0, .52, 0), (0, .55, -.07), (0, .62, -.19), (0, .47, -.10), (0, .40, -.028))); bidang(((0, -.09, .11), (0, -.02, .215), (0, .05, .20), (0, .13, .165), (0, .23, .08), (0, .05, .12))); bidang(((0, .10, -.11), (0, .15, -.19), (0, .22, -.16), (0, .25, -.07)))
    for sx in (-1, 1): bidang(((sx * .058, -.07, -.02), (sx * .10, -.01, -.075), (sx * .105, .06, -.07), (sx * .058, -.01, -.045)))
    o = jaring("ikan", V, F, m); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); tempel(o, a); [bola(sx * .036 * s, -.165 * s, .022 * s, .015 * s, bahan("mata", "#0c0c10", .08), a) for sx in (-1, 1)]; h = math.radians(arah); me = o.data; asal = [tuple(v.co) for v in me.vertices]
    def f(t):
        s_ = laju * t; b = .35 * goyang(t * .5, fase); a.location = (mulai[0] + math.sin(h) * s_ + b * .3, mulai[1] - math.cos(h) * s_, mulai[2] + .12 * goyang(t * .7, fase + 2)); g = 2 * math.pi * (1.1 + laju * .8) * t + fase; W = []
        for x, y, z in asal: q = (y / s + .24) / .86; W += [x + s * (.010 + .085 * q * q) * math.sin(g - q * 3.6), y, z]
        me.vertices.foreach_set("co", W); me.update()
    A.GERAK.append(f); return a


# ================================================================ kendaraan & mesin
def _kont(n, w, k):
    m = bahan(n, w, k)
    if A.GAYA == "realistis" and not m.get("alur"): A.gelombang(m, 2.6); m["alur"] = 1
    return m
def kapal(loc=(0, 0, 0), nama="kapal"):
    """kapal kargo ±28 m: lambung melengkung, kontainer, anjungan; haluan ke -y"""
    a = simpul(nama, None, loc); n = 16; V, F = [], []
    for i in range(n + 1):
        u = i / n; y = campur(-14, 14, u); w = 2.6 * min(1, (u / .28) ** .55 if u > 0 else 0) * (1 if u < .86 else campur(1, .86, (u - .86) / .14)); hz = 1.9 + 1.0 * max(0, 1 - u / .25) ** 2; V += [(0, y + (1.0 if u < .02 else 0), -1.5), (-w * .72, y, -1.2), (-w, y, .2), (-w * 1.03, y, hz), (w * 1.03, y, hz), (w, y, .2), (w * .72, y, -1.2)]
    for i in range(n): b = i * 7; F += [(b + j, b + (j + 1) % 7, b + 7 + (j + 1) % 7, b + 7 + j) for j in range(7)]
    F.append(tuple(range(n * 7, n * 7 + 7))); o = jaring("lambung", V, F, bahan("lambung", "#8e2f22", .45, lapis=.2)); tempel(o, a); kotak(0, 1, 1.62, 4.9, 22, .12, bahan("dek", "#4b5a52", .8), .01, a); WK = ("#c25a2e", "#2f6d8f", "#c9a13b", "#5d7d4a", "#8b8f94", "#7e3b52")
    for i in range(6):
        for j in range(3):
            for k in range(1 + (i * 5 + j * 3) % 3): kotak(-1.55 + 1.55 * j, -9 + i * 2.75, 2.35 + 1.32 * k, 1.42, 2.6, 1.26, _kont("kont" + WK[(i * 7 + j * 3 + k) % 6], WK[(i * 7 + j * 3 + k) % 6], .55), .02, a)
    P = bahan("putih", "#e9ebe8", .45); kotak(0, 10.2, 3.4, 4.6, 3.0, 3.4, P, .05, a); kotak(0, 9.9, 5.7, 5.4, 2.4, 1.3, P, .05, a); kotak(0, 8.68, 5.8, 5.0, .06, .55, bahan("kaca", "#101a22", .08), .0, a); silinder(0, 11.4, 6.6, .55, 2.2, bahan("cerobong", "#2f6d8f", .5), a); silinder(0, 9.6, 7.6, .06, 2.6, P, a)
    [bola(x, 8.6, 5.0, .10, pijar("#ffd89a", 25), a) for x in (-1.6, 0, 1.6)]; return a
def putar_y(nm, prof, m, n=36, z0=lambda y: 0.):
    """benda putar di sumbu y dari profil [(y, jari-jari)], tengahnya boleh naik turun (z0)"""
    V = [(r * math.cos(2 * math.pi * k / n), y, r * math.sin(2 * math.pi * k / n) + z0(y)) for y, r in prof for k in range(n)]; F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
    o = jaring(nm, V, F, m); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
def pesawat(a, w="#e9edf0", s=1.):
    """pesawat penumpang: badan tabung, jendela berderet, kaca kokpit, sayap menyapu, mesin berongga dengan kipas berputar"""
    m, b, g, l = bahan("badan", w, .28, lapis=.6), bahan("garis", "#1f5f99", .35), bahan("kaca", "#0d151c", .06), bahan("logam", "#a9afb6", .25, .9); R = .40 * s; naik = lambda y: max(0, y / s - 1.6) ** 2 * .10 * s
    P = [(-3.3 + 1.2 * q, .40 * math.sqrt(max(0, 1 - (1 - q) ** 2)) ** 1.25) for q in (0, .01, .04, .09, .16, .26, .4, .56, .75, 1)] + [(y, .40) for y in (-1, 0, 1, 1.6)] + [(1.6 + 2.2 * q, .40 * (1 - q) ** .75 + .035) for q in (.12, .25, .4, .55, .7, .85, 1)]
    P = P[:3] + [(-3.3 + 1.2 * q, .40 * math.sqrt(1 - (1 - q) ** 2) ** 1.25) for q in np.arange(.06, 1, .025)] + P[10:]; o = putar_y("badan", [(y * s, r * s) for y, r in P], m, 96, naik); o.data.materials.append(g); tempel(o, a)
    for f in o.data.polygons:
        c = f.center / s; t_ = math.degrees(math.atan2(abs(c.x), c.z))
        if c.z > 0 and -3.08 < c.y < -2.70 and .150 + .10 * (c.y + 3.08) < c.z < .262 + .10 * (c.y + 3.08) and t_ > 3 and not 42 < t_ < 45: f.material_index = 1
    for sx in (-1, 1):
        for i in range(24): kotak(sx * (R - .012 * s), (-1.85 + i * .16) * s, .09 * s, .022 * s, .062 * s, .092 * s, g, .008 * s, a)
        kotak(sx * (R - .013 * s), -.02 * s, -.06 * s, .024 * s, 4.0 * s, .035 * s, b, .004 * s, a)
        for y0, c0, L, sw, c1, z, q, tb in ((-.75, 1.35, 3.7, 1.75, .40, -.20, m, .11), (2.75, .75, 1.35, .60, .32, .20, m, .05)):
            N = 12; prof = [(c, t_ * 5 * (.2969 * math.sqrt(c) - .126 * c - .3516 * c * c + .2843 * c ** 3 - .1015 * c ** 4)) for t_, C in ((1, [k / N for k in range(N + 1)]), (-1, [k / N for k in range(N - 1, 0, -1)])) for c in C]; V = []
            for u in (0, .33, .66, 1): c = campur(c0, c1, u); V += [(sx * (.25 + (L - .25) * u) * s, (y0 + sw * u + c * cx) * s, (z + (.42 if L > 2 else .1) * u + cz * tb * c / c0 * 1.4) * s) for cx, cz in prof]
            k = len(prof); o = jaring("sayap", V, [(e * k + i, e * k + (i + 1) % k, (e + 1) * k + (i + 1) % k, (e + 1) * k + i) for e in range(3) for i in range(k)] + [tuple(range(3 * k, 4 * k))], q); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); tempel(o, a)
        e = simpul("mesin", a, (sx * 1.25 * s, -.35 * s, -.46 * s)); tempel(putar_y("mesin", [(y * s, r * s) for y, r in ((-.10, .17), (-.48, .185), (-.52, .20), (-.50, .222), (-.40, .24), (0, .235), (.35, .18), (.52, .13), (.50, .11), (.2, .10))], m, 32), e); tempel(putar_y("bibir", [(y * s, r * s) for y, r in ((-.47, .183), (-.525, .20), (-.50, .224), (-.45, .235))], l, 32), e); f = simpul("kipas", e, (0, -.30 * s, 0)); silinder(0, 0, 0, .17 * s, .02 * s, g, f, (math.pi / 2, 0, 0)); kerucut(0, -.07 * s, 0, .05 * s, .005 * s, .12 * s, l, f, (math.pi / 2, 0, 0))
        for q in range(16): o = kotak(0, 0, .10 * s, .012 * s, .03 * s, .13 * s, l, .002, simpul("bilah", f, (0, -.015 * s, 0))); o.parent.rotation_euler.y = q * math.pi / 8
        A.GERAK.append(lambda t, f=f: f.rotation_euler.__setitem__(1, t * 9)); kotak(sx * 1.25 * s, -.1 * s, -.24 * s, .05 * s, .55 * s, .22 * s, m, .02, a)
    V = [(x * s, y * s, z * s) for x, y, z in ((-.035, 2.55, .36), (-.035, 3.55, .42), (-.012, 3.95, 1.65), (-.012, 3.5, 1.65), (.035, 2.55, .36), (.035, 3.55, .42), (.012, 3.95, 1.65), (.012, 3.5, 1.65))]; tempel(jaring("ekor", V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (2, 6, 7, 3)], b), a)
    return a
def drone(a, s=1.):
    m = bahan("drone", "#20242b", .35, .4); kotak(0, 0, 0, .34 * s, .42 * s, .11 * s, m, .04, a); bola(0, -.2 * s, -.07 * s, .06 * s, bahan("lensa", "#05070a", .05), a); P = []
    for sx in (-1, 1):
        for sy in (-1, 1): silinder(sx * .23 * s, sy * .23 * s, .02 * s, .016 * s, .40 * s, m, a, (math.pi / 2, 0, -sx * sy * math.pi / 4)); p = simpul("b", a, (sx * .37 * s, sy * .37 * s, .09 * s)); kotak(0, 0, 0, .34 * s, .024 * s, .006 * s, bahan("baling", "#555b63", .4), .0, p); P.append((p, sx * sy)); bola(sx * .37 * s, sy * .37 * s, .03 * s, .022 * s, pijar("#ff3b30" if sy < 0 else "#36e06a", 14), a)
    A.GERAK.append(lambda t: [p.rotation_euler.__setitem__(2, a_ * t * 61) for p, a_ in P]); return a
def roda_gigi(x, y, z, n, modul, tebal, m, induk=None):
    """gigi trapesium; jari-jari jarak bagi = n*modul/2 supaya dua roda benar-benar bertaut"""
    rp = n * modul / 2; V = []
    for i in range(n):
        for a, r in ((-.27, -1.15), (-.24, 0), (-.12, 1), (.12, 1), (.24, 0), (.27, -1.15)): q = 2 * math.pi * (i + a) / n; V.append(((rp + r * modul) * math.cos(q), (rp + r * modul) * math.sin(q)))
    k = len(V); P = [(p, q, -tebal / 2) for p, q in V] + [(p, q, tebal / 2) for p, q in V]; o = jaring("gigi", P, [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], m); b = o.modifiers.new("b", "BEVEL"); b.width = modul * .08; b.limit_method = "ANGLE"; s = simpul("roda", induk, (x, y, z)); tempel(o, s); silinder(0, 0, 0, rp * .30, tebal * 1.6, bahan("poros", "#3c4148", .3, .9), s); return s, rp
def lengan_robot(loc, m, d, sasar):
    """lengan robot 3 sendi dengan IK: ujung mengikuti sasar(t) -> (titik, jepit 0..1)"""
    a = simpul("robot", None, loc); g = bahan("sendi", "#2b2f36", .4, .6); silinder(0, 0, .12, .42, .24, g, a); put = simpul("put", a, (0, 0, .24)); silinder(0, 0, .22, .30, .44, m, put); bh = simpul("bahu", put, (0, 0, .55)); silinder(0, 0, 0, .20, .50, g, bh, (0, math.pi / 2, 0)); kotak(0, 0, .55, .26, .24, 1.1, m, .05, bh); sk = simpul("siku", bh, (0, 0, 1.1)); silinder(0, 0, 0, .16, .42, g, sk, (0, math.pi / 2, 0)); kotak(0, 0, .48, .20, .18, .96, m, .04, sk); pg = simpul("pergel", sk, (0, 0, .96)); silinder(0, 0, 0, .11, .28, g, pg, (0, math.pi / 2, 0)); kotak(0, 0, .12, .22, .14, .12, g, .02, pg); J = [catat(kotak(sx * .10, 0, .27, .035, .09, .22, g, .01, pg)) for sx in (-1, 1)]
    def f(t):
        T, c = sasar(t); v = Vector(T) - a.location; put.rotation_euler.z = math.atan2(v.x, -v.y); r = math.hypot(v.x, v.y); h = v.z + .38 - .79; D = min(2.05, math.hypot(r, h)); al = math.atan2(r, h); ca = jepit((1.1 ** 2 + D * D - .96 ** 2) / (2 * 1.1 * D), -1, 1); cb = jepit((1.1 ** 2 + .96 ** 2 - D * D) / (2 * 1.1 * .96), -1, 1); th = al - math.acos(ca); e = math.pi - math.acos(cb); bh.rotation_euler.x = th; sk.rotation_euler.x = e; pg.rotation_euler.x = math.pi - th - e
        for sx, q in zip((-1, 1), J): q.location.x = sx * campur(.145, .105, c)
    A.GERAK.append(f); return a


# ================================================================ set
@adegan("produk")
def produk(isi, d):
    """panggung produk: meja putar, latar lengkung, tiga lampu lembut. bawaan: botol (`nama` label); `aset` = nama model Poly Haven (CC0)"""
    A.studio(.30); w = isi.get("latar", "#22252b"); m = bahan("latar", w, .55); V, F, n = [], [], 24
    for i in range(n + 1): a = math.pi / 2 * jepit((i - 4) / 14); y, z = (-6 + 2.0 * i, 0) if i < 4 else (3 + 2.5 * math.sin(a), 2.5 - 2.5 * math.cos(a)) if i <= 18 else (5.5, 2.5 + (i - 18) * 1.3); V += [(-9, y, z), (9, y, z)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; jaring("cyc", V, F, m, True); pt = simpul("putar", None, (0, 0, 0)); silinder(0, 0, .06, .95, .12, bahan("alas", isi.get("alas", "#d4a73c"), .28, .9), pt, bevel=.015); silinder(0, 0, .135, .86, .04, bahan("alas2", "#15161a", .15, lapis=.6), pt)
    if isi.get("aset"): o = K.import_fit(isi["aset"], (0, 0, .155), height=isi.get("tinggi", .9)); [setattr(q, "parent", pt) for q in (o if isinstance(o, (list, tuple)) else [o]) if q.parent is None]
    else:
        kc = bahan("botol", "#1d3b2a", .08, lapis=1); em = bahan("emas", "#d9a93f", .2, 1); silinder(0, 0, .60, .24, .88, kc, pt, bevel=.05); kerucut(0, 0, 1.12, .23, .085, .2, kc, pt); silinder(0, 0, 1.27, .085, .16, kc, pt); silinder(0, 0, 1.40, .10, .14, em, pt, bevel=.01); silinder(0, 0, .60, .244, .42, bahan("label", "#efe6d2", .6), pt); silinder(0, 0, .82, .246, .015, em, pt); silinder(0, 0, .38, .246, .015, em, pt); t = tulisan(isi.get("nama", "NUSA"), .13, .004, bahan("tinta", "#1d1a16", .5), (0, -.262, .60), "Poppins-SemiBold", .001); tempel(t, pt)
    A.GERAK.append(lambda t: pt.rotation_euler.__setitem__(2, math.radians(isi.get("putar", 70)) * (halus(t / d) - .5))); K.light_area("kunci", (-2.8, -2.6, 3.4), 2.0, 260, (1, .95, .88), (math.radians(48), 0, math.radians(-46))); K.light_area("isi", (3.2, -2.2, 1.8), 2.4, 60, (.75, .85, 1), (math.radians(68), 0, math.radians(56))); K.light_area("tepi", (1.6, 2.6, 3.2), 1.4, 220, (1, .86, .62), (math.radians(-52), 0, math.radians(-28)))
    return dict(sasaran=(0, 0, .78), jarak=3.6, tinggi=1.25, lensa=60, jenis="dolly_masuk", bukaan=2.8)


@adegan("laut")
def set_laut(isi, d):
    """laut lepas dengan kapal kargo yang mengangguk mengikuti ombak. badai: true -> ombak tinggi, hujan, langit gelap"""
    b = isi.get("badai"); o, tg = laut(100, 3.0 if b else 1.0, 26 if b else 13, res=12 if A.GAYA != "kartun" else 9, ulang=2); 
    if b: K.world_color((.10, .115, .135), 1); K.light_sun((38, 0, 140), .9, (.75, .85, 1), .5); K.fog(.006, (.42, .48, .55), .2, (400, 400, 60), (0, 60, 20))
    else: langit(isi, (14, 150, .22))
    K.plane("cakrawala", (0, 0, -3.2), (6000, 6000), o.data.materials[0]); v = isi.get("laju", 3.5)
    if isi.get("kapal") == "layar": a = simpul("kapal", None, (0, 0, 0)); q = K.import_fit("dutch_ship_large_01", (0, 0, -1.5), height=30, rot=(0, 0, math.radians(isi.get("putar_model", 0)))); [setattr(z, "parent", a) for z in q]
    else: a = kapal((0, 0, 0))
    def f(t): y = 8 - v * t; h = [tg(x, y + q, t) for x, q in ((0, -11), (0, 0), (0, 11), (-2.2, 0), (2.2, 0))]; a.location = (0, y, .55 * sum(h[:3]) / 3 - .1); a.rotation_euler = (-math.atan2(h[2] - h[0], 22) * -.75, math.atan2(h[3] - h[4], 4.4) * .35 + .03 * math.sin(t * .7), 0)
    A.GERAK.append(f)
    if b: cuaca("hujan", 50, 22, 9000, (0, -14), .3)
    return dict(sasaran=(0, -2, 3), jarak=36, tinggi=5 if b else 9, sudut=38, lensa=38, jenis="genggam" if b else "drone", ikut="kapal", geser=(0, 0, 2.2), goyang=.006, sapu=26)


def karang(x, y, s, w, i, r):
    """karang nyata: bongkah batu laut pindaian, karang otak berlekuk, dan karang bercabang"""
    if i % 4 == 0:
        try: K.import_fit(("namaqualand_boulder_02", "namaqualand_boulder_04", "boulder_01")[i // 4 % 3], (x, y, -.18), size=1.5 * s, rot=(0, 0, r.random() * 6)); return
        except Exception as e: print("batu laut:", e)
    k = f"karang{w}"; m = bpy.data.materials.get(k)
    if not m:
        c = [.6 * q + .10 for q in warna(w)]; m = K.mat_basic(k, c, rough=.85); N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); tc, v, rp, bp = (N.new(q) for q in ("ShaderNodeTexCoord", "ShaderNodeTexVoronoi", "ShaderNodeValToRGB", "ShaderNodeBump")); v.inputs["Scale"].default_value = 22; rp.color_ramp.elements[0].color = (*[min(1, q * 1.35 + .05) for q in c], 1); rp.color_ramp.elements[1].color = (*[q * .30 for q in c], 1); rp.color_ramp.elements[1].position = .65; bp.inputs["Strength"].default_value = .8; bp.invert = True; L.new(tc.outputs["Object"], v.inputs["Vector"]); L.new(v.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], b.inputs["Base Color"]); L.new(v.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    if i % 3 == 0:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=.42 * s, location=(x, y, .10 * s)); o = bpy.context.object; o.scale = (1.15, 1, .78)
        for v in o.data.vertices: p = v.co * (1 + .16 * noise.noise(v.co * 2.2 / s + Vector((i, 0, 0)))); q = abs(noise.noise(v.co * 9 / s + Vector((0, i, 0)))); v.co = p * (1 - .10 * max(0, .22 - q) / .22)
        o.data.shade_smooth(); o.data.materials.append(m); return
    cu = bpy.data.curves.new("cabang", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 3
    def tumbuh(p, h, L_, rr, n):
        sp = cu.splines.new("POLY"); T = [p]; q = h.copy()
        for _ in range(4): q = (q + Vector((r.uniform(-.28, .28), r.uniform(-.28, .28), .10))).normalized(); T.append(T[-1] + q * L_ / 4)
        sp.points.add(4)
        for j, z in enumerate(T): sp.points[j].co = (*z, 1); sp.points[j].radius = rr * (1 - .11 * j)
        if n: [tumbuh(T[-1 - (e % 2)], (q + Vector((r.uniform(-.9, .9), r.uniform(-.9, .9), .2))).normalized(), L_ * .72, rr * .66, n - 1) for e in range(3)]
    for _ in range(3): tumbuh(Vector((x, y, -.12)), Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), 1)).normalized(), .40 * s, .045 * s, 3)
    o = bpy.data.objects.new("cabang", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m)


@adegan("bawah_laut")
def bawah_laut(isi, d):
    """bawah laut: kabut biru, berkas cahaya permukaan, kawanan ikan, terumbu dan rumput laut bergoyang"""
    K.world_color((.004, .05, .10), 1); K.fog(.055, (.10, .45, .62), .55, (60, 60, 14), (0, 8, 6)); K.terrain("dasar", 50, 120, 1.3, 1.2, (0, 0, -.3), K.mat_pbr("pasir", "coast_sand_01", scale=20, tint=(.95, .92, .82), bump=1.4) if A.GAYA == "realistis" else bahan("pasir", "#b9a47c", .95)); g = K.light_spot("surya", (-3, 6, 16), (0, 3, 0), 26000, (.70, .93, 1), 55, .6, .3); nt = g.data; nt.use_nodes = True; N, L = nt.node_tree.nodes, nt.node_tree.links; tc = N.new("ShaderNodeTexCoord"); v = N.new("ShaderNodeTexVoronoi"); v.voronoi_dimensions = "4D"; v.feature = "SMOOTH_F1"; v.inputs["Scale"].default_value = 9; mp = N.new("ShaderNodeVectorMath"); mp.operation = "DIVIDE"; sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sp.inputs[0]); L.new(tc.outputs["Normal"], mp.inputs[0]); [L.new(sp.outputs[2], mp.inputs[1]) for _ in (0,)]; pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.2; ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 5.5; L.new(mp.outputs[0], v.inputs["Vector"]); L.new(v.outputs["Distance"], pw.inputs[0]); L.new(pw.outputs[0], ml.inputs[0]); em = next(n for n in N if n.type == "EMISSION"); L.new(ml.outputs[0], em.inputs["Strength"]); A.PEMICU.append(lambda t: v.inputs["W"].__setattr__("default_value", t * .5))
    r = random.Random(3)
    for i in range(26):
        x, y = r.uniform(-5, 5), r.uniform(-1, 9); 
        if abs(x) < 1.2 and y < 3: continue
        w = r.choice(("#c8506a", "#d98a3a", "#7c4fa3", "#3f9c8c")); s = r.uniform(.5, 1.3)
        if A.GAYA == "realistis" and i % 3 != 1: karang(x, y, s, w, i, r); continue
        if i % 3 == 0: [bola(x + r.uniform(-.4, .4) * s, y + r.uniform(-.4, .4) * s, .1 + r.uniform(0, .3) * s, r.uniform(.15, .38) * s, bahan("karang" + w, w, .8)) for _ in range(6)]
        elif i % 3 == 1:
            for j in range(5): p = simpul("rl", None, (x + r.uniform(-.3, .3), y + r.uniform(-.3, .3), 0)); q = p; T = []
            for j in range(6): z = simpul("rl", q if j else None, (0, 0, .32 * s) if j else (x, y, -.1)); kotak(0, 0, .16 * s, .10 * s, .02, .34 * s, bahan("rumput", "#2f7d4a", .7), .01, z); T.append(z); q = z
            fs = r.random() * 6; A.GERAK.append(lambda t, T=T, fs=fs: [q.rotation_euler.__setitem__(1, .10 * math.sin(t * 1.1 + fs - j * .45) + .03) for j, q in enumerate(T)])
        else: [kerucut(x + .2 * k * s, y, .4 * s, .07 * s, .02 * s, 1.0 * s, bahan("karang" + w, w, .8), None, (.3 * (k - 1), .25 * k, 0)) for k in range(3)]
    for i in range(int(isi.get("ikan", 16))): s = r.uniform(.6, 1.2); ikan((r.uniform(-4.5, -.5), r.uniform(.2, 4.5), r.uniform(.9, 3.0)), 90 + r.uniform(-6, 6), r.uniform(.45, .7), s, r.choice(("#f0902e", "#f3c13d", "#3aa7d8")), r.random() * 6)
    cuaca("gelembung", 9, 5, 160, (0, 2)); return dict(sasaran=(0, 2, 1.5), jarak=5.2, tinggi=1.4, lensa=30, jenis="lacak" if isi.get("ikut") else "dolly_masuk")


@adegan("antariksa")
def antariksa(isi, d):
    """antariksa: planet berawan dengan atmosfer tipis, bintang, satelit berputar"""
    sc = bpy.context.scene; nt = sc.world.node_tree; K.world_color((0, 0, 0), 1); N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == "BACKGROUND"); tc = N.new("ShaderNodeTexCoord"); v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 130; r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (1, .97, .92, 1); r.color_ramp.elements[0].position = .02; r.color_ramp.elements[1].color = (0, 0, 0, 1); r.color_ramp.elements[1].position = .075; L.new(tc.outputs["Generated"], v.inputs[0]); L.new(v.outputs["Distance"], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.6
    K.light_sun((68, 0, -62), 5, (1, .96, .9), .005); P = simpul("planet", None, (7, 34, -8)); q = bola(0, 0, 0, 14, bahan("planet", "#2a5f8f", .5), P); q.data.polygons.foreach_set("use_smooth", [True] * len(q.data.polygons)); s = q.modifiers.new("s", "SUBSURF"); s.render_levels = 2; m = q.data.materials[0]
    if A.GAYA in ("realistis", "neon"):
        N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord")
        def nz(sk, det, lo, hi, dist=0): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sk; n.inputs["Detail"].default_value = det; n.inputs["Distortion"].default_value = dist; r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = lo; r.color_ramp.elements[1].position = hi; L.new(tc.outputs["Object"], n.inputs[0]); L.new(n.outputs[0], r.inputs[0]); return r.outputs[0]
        def mx(f, a, c): x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(f, x.inputs[0]); [L.new(z, x.inputs[i]) if not isinstance(z, tuple) else setattr(x.inputs[i], "default_value", (*z, 1)) for i, z in ((6, a), (7, c))]; return x.outputs[2]
        L.new(mx(nz(.16, 12, .50, .66, 1.6), mx(nz(.075, 10, .50, .53), (.006, .035, .10), mx(nz(.2, 8, .4, .6), (.05, .10, .035), (.24, .17, .09))), (.85, .88, .92)), b.inputs["Base Color"]); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .28; pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3; L.new(lw.outputs["Facing"], pw.inputs[0]); b.inputs["Emission Color"].default_value = (.15, .42, 1, 1); L.new(pw.outputs[0], b.inputs["Emission Strength"])
    a = simpul("satelit", None, (0, 0, 0)); e = bahan("folio", "#d6a340", .3, .9); kotak(0, 0, 0, .8, .8, 1.1, e, .03, a); [kotak(sx * 1.75, 0, 0, 2.3, .04, .85, bahan("surya", "#122a5c", .15, .3, lapis=1), .01, a) or [kotak(sx * (.75 + .46 * i), -.025, 0, .02, .02, .85, bahan("rangka", "#c5cad0", .3, .8), 0, a) for i in range(6)] or silinder(sx * .5, 0, 0, .03, .3, bahan("rangka", "#c5cad0", .3, .8), a, (0, math.pi / 2, 0)) for sx in (-1, 1)]; kerucut(0, -.55, .1, .42, .06, .25, bahan("putih", "#e8e8e8", .4), a, (-math.pi / 2, 0, 0)); silinder(0, 0, .85, .02, .6, bahan("rangka", "#c5cad0", .3, .8), a)
    A.GERAK.append(lambda t: (a.location.__setitem__(0, campur(-1.4, 1.1, t / d)), a.rotation_euler.__setitem__(2, -.55 + t * .10), a.rotation_euler.__setitem__(0, -.35 + .05 * t), P.rotation_euler.__setitem__(2, t * .012))); return dict(sasaran=(0, 0, 0), jarak=6.5, tinggi=1.0, lensa=32, jenis="orbit", sapu=16)


@adegan("kota_neon")
def kota_neon(isi, d):
    """kota futuristik malam: gedung berjendela, papan cahaya, jalan basah memantul, kendaraan terbang berlapis, hujan opsional"""
    K.world_color((.006, .008, .022), 1); r = random.Random(5); C = ("#19d9ff", "#ff2e88", "#ffb13b", "#8f5bff"); j = K.mat_basic("jalan", (.012, .013, .016), rough=.07); K.plane("jalan", (0, 30, 0), (40, 120), j)
    for i in range(30):
        sx = -1 if i % 2 else 1; y = (i // 2) * 5.2 - 4; w, h = r.uniform(3.5, 5.5), r.uniform(9, 34); x = sx * (5.6 + w / 2 + r.uniform(0, 1.2)); kotak(x, y, h / 2, w, 4.6, h, K.mat_city_windows(f"g{i%6}", seed=i % 6 * 2.3, density=.30, strength=2.2, cell=(.8, 1.3), lit=(1, .72, .45), lit2=(.5, .8, 1)) if A.GAYA != "kartun" else bahan("gedung", "#28305e", .6), .03); c = r.choice(C); fx = x - sx * (w / 2 + .06)
        if i % 3 == 0: kotak(fx, y, r.uniform(4, 7), .08, .9, 3.4, pijar(c, 5), .02)
        elif i % 3 == 1: kotak(fx, y, 3.2, .06, 4.2, .10, pijar(c, 9), 0); kotak(fx, y, h * .6, .06, .10, h * .5, pijar(c, 7), 0)
        else: [kotak(fx, y - 1.4 + .7 * q, 2.6, .05, .48, .48, pijar(r.choice(C), 4), .02) for q in range(5)]
    for i in range(9):
        a = simpul(f"terbang{i}", None); m = bahan("bodi", r.choice(("#20242e", "#8a1f3a", "#c9ccd2")), .25, .6, lapis=1); kotak(0, 0, 0, 1.0, 2.4, .34, m, .14, a); kotak(0, .1, .26, .8, 1.2, .3, bahan("kaca", "#0a1016", .05), .12, a); [kotak(sx * .34, -1.22, 0, .2, .04, .08, pijar("#fff4d8", 40), 0, a) or kotak(sx * .34, 1.22, 0, .22, .04, .07, pijar("#ff2233", 22), 0, a) or kotak(sx * .4, 0, -.2, .12, 1.6, .03, pijar("#36c8ff", 10), 0, a) for sx in (-1, 1)]; ar = -1 if i % 2 else 1; x, z, v, y0 = ar * -1.9 + r.uniform(-.5, .5), 2.2 + (i % 4) * 2.1, r.uniform(7, 11), r.uniform(0, 46); a.rotation_euler.z = 0 if ar > 0 else math.pi
        def f(t, a=a, x=x, z=z, v=v, y0=y0, ar=ar): a.location = (x, y0 - v * t if ar > 0 else y0 - 26 + v * t, z + .10 * math.sin(t * 1.6 + y0)); a.rotation_euler.y = .03 * math.sin(t * 1.2 + y0)
        A.GERAK.append(f)
    K.fog(.012, (.45, .5, .85), .3, (60, 130, 40), (0, 45, 18)); 
    if isi.get("cuaca") == "hujan": cuaca("hujan", 14, 10, 3600, (0, 0))
    return dict(sasaran=(0, 14, 4.6), jarak=20, tinggi=2.4, lensa=26, jenis="drone", sapu=10)


@adegan("hancur")
def hancur(isi, d):
    """bangunan runtuh dengan fisika benda tegar: dinding bata dihantam bola baja, debu mengembang. `mulai` = detik hantaman"""
    langit(isi, (12, 200, .20)); g = K.plane("tanah", (0, 0, 0), (60, 60), bahan("aspal", "#4a4744", .95)); sc = bpy.context.scene; bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = 12; w.solver_iterations = 20; w.point_cache.frame_start, w.point_cache.frame_end = 0, 400
    def tegar(o, aktif=True, massa=2., bentuk="BOX", kin=False):
        bpy.context.view_layer.objects.active = o; [q.select_set(False) for q in sc.objects]; o.select_set(True); bpy.ops.rigidbody.object_add(type="ACTIVE" if aktif else "PASSIVE"); b = o.rigid_body; b.mass = massa; b.collision_shape = bentuk; b.friction = .75; b.restitution = .05; b.kinematic = kin; b.collision_margin = .003
        if aktif and not kin: b.use_deactivation = True; b.use_start_deactivated = True
    tegar(g, False); r = random.Random(2); M = [bahan(f"bata{i}", c, .9) for i, c in enumerate(("#8c4a35", "#9a5840", "#7b3f2f", "#a5674c"))]; W, H = 11, 15
    for z in range(H):
        for x in range(W):
            if 4 <= x <= 6 and 4 <= z <= 8: continue
            o = kotak((x - W / 2 + .25 + .5 * (z % 2)) * .42, 0, .1 + z * .202, .41, .24, .2, r.choice(M), .008); tegar(o)
    a = simpul("engkol", None, (0, 0, 7.6)); b = bola(0, 0, -5.9, .48, bahan("baja", "#2c3036", .35, .9), None); tempel(b, a); silinder(0, 0, -2.9, .035, 5.6, bahan("baja", "#2c3036", .35, .9), a); tegar(b, True, 60, "SPHERE", True); mul = isi.get("mulai", 1.0); A.GERAK.append(lambda t: a.rotation_euler.__setitem__(0, .92 * math.cos(math.pi * jepit((t - mul + .95) / 1.9)) if t < mul + .95 else -.92 * math.exp(-(t - mul - .95) * .25) * math.cos(1.65 * (t - mul - .95))))
    [volume(f"debu{i}", (x, -.6 + i * .3, .9), (4.4, 3.2, 3.2), "ledakan", .16, mul + .06 + .12 * i, 5, i * 4.) for i, x in enumerate((-.9, .9))]
    for o in sc.objects:          # debu bukan api: matikan pijar
        if o.name.startswith("debu"): n = next(q for q in o.data.materials[0].node_tree.nodes if q.type == "PRINCIPLED_VOLUME"); [o.data.materials[0].node_tree.links.remove(l) for l in list(n.inputs["Emission Strength"].links)]; n.inputs["Emission Strength"].default_value = 0; n.inputs["Color"].default_value = (.55, .48, .42, 1)
    return dict(sasaran=(0, 0, 1.5), jarak=7.6, tinggi=1.1, sudut=28, lensa=30, jenis="genggam", goyang=.003, guncang=1., guncang_di=mul)


@adegan("api")
def api(isi, d):
    """kebakaran: rumah kayu dengan nyala, asap, bara, cahaya api yang berayun lembut. ledakan: detik (opsional)"""
    isi = {"waktu": "malam", **isi}; langit(isi); tanah("#2c2620", 300, tekstur="brown_mud_leaves_01", skala=120); k = K.mat_pbr("kayu", "brown_planks_03", scale=.6, tint=(.45, .38, .32)) if A.GAYA == "realistis" else bahan("kayu", "#3a281c", .85); [kotak(x, y, 1.1, .16, .16, 2.2, k) for x in (-1.6, 1.6) for y in (-1.2, 1.2)]; [kotak(0, 1.2, .25 + .3 * i, 3.2, .08, .24, k) for i in range(7)]; [kotak(sx * 1.6, 0, .25 + .3 * i, .08, 2.4, .24, k) for i in range(7) for sx in (-1, 1)]; [kotak(sx * .95, 0, 2.65, 2.2, 2.9, .10, k, rot=(0, sx * .55, 0)) for sx in (-1, 1)]
    volume("api1", (0, .2, 2.0), (3.0, 2.2, 4.4), "api", 1.2); volume("api2", (-1.2, -1.1, 1.0), (1.3, 1.0, 2.2), "api", 1.0, seed=5); volume("asap1", (.3, .6, 5.2), (4.6, 3.6, 5.0), "asap", .55, seed=2); L = [K.light_point("nyala", (0, -.4, 1.8), 260, (1, .42, .12), .7), K.light_point("nyala2", (-1.4, -1.7, .9), 90, (1, .42, .12), .4)]; A.PEMICU.append(lambda t: [setattr(l.data, "energy", e * (1 + .13 * goyang(t * 2.2, i * 4))) for i, (l, e) in enumerate(zip(L, (260, 90)))]); r = random.Random(1); B = []
    for i in range(70): o = bola(0, 0, -5, r.uniform(.008, .02), pijar("#ff7a1e", 30)); catat(o); B.append((o, r.uniform(-1.6, 1.6), r.uniform(-1, 1), r.random() * 4, r.uniform(1.1, 2.0), r.random() * 6))
    def f(t):
        for o, x, y, m, v, s in B: q = (t + m) % 4; o.location = (x + .5 * goyang(t * 1.1, s) * q * .5, y + .3 * goyang(t, s + 3), 1.2 + v * q); o.scale = [max(.01, 1 - q / 4)] * 3
    A.GERAK.append(f)
    if isi.get("ledakan") is not None: m = isi["ledakan"]; volume("ledak", (0, -.2, 1.7), (5.4, 5.4, 5.4), "ledakan", 1., m, 4, 9.); l = K.light_point("kilat", (0, -1.6, 2.2), 0, (1, .6, .25), 1); A.PEMICU.append(lambda t: setattr(l.data, "energy", 2600 * math.exp(-(t - m) * 3.2) if t >= m else 0))
    return dict(sasaran=(0, 0, 1.9), jarak=8.4, tinggi=1.5, sudut=-18, lensa=32, jenis="dolly_masuk", **(dict(guncang=.7, guncang_di=isi["ledakan"]) if isi.get("ledakan") is not None else {}))


@adegan("pabrik")
def pabrik(isi, d):
    """lini produksi: lengan robot memindahkan kotak dari konveyor, roda gigi bertaut, lampu status"""
    K.world_color((.16, .17, .19), 1); nyata = A.GAYA == "realistis"; K.plane("lantai", (0, 0, 0), (40, 40), K.mat_pbr("beton", "concrete_floor_02", scale=8) if nyata else bahan("beton", "#6c7075", .35)); kotak(0, 6, 4, 26, .2, 8, A.gelombang(bahan("dinding", "#6b747c", .55, .3), 1.6, .5, "X"), 0); nyata and (A.sebar("barrel_03", [(-4.6, 4.6, 0), (-5.3, 4.9, 0), (4.8, 4.8, 0)], .9), A.sebar("cardboard_box_01", [(3.6, 4.7, 0), (4.0, 4.0, 0), (3.5, 4.5, .42)], .42)); [kotak(x, 5.6, 4, .35, .35, 8, bahan("kolom", "#525a63", .6), .02) for x in range(-12, 13, 4)]; [K.light_area(f"l{x}", (x, -1, 6.5), 1.6, 260, (1, .96, .9), (0, 0, 0)) for x in (-4, 0, 4)]; g = bahan("baja", "#565d66", .4, .7); kotak(0, 0, .72, 11, .95, .10, g); kotak(0, 0, .79, 11, .80, .05, bahan("sabuk", "#17191c", .8)); [kotak(x, y, .35, .09, .09, .7, g) for x in range(-5, 6, 2) for y in (-.4, .4)]; [kotak(0, y, .84, 11, .06, .08, bahan("kuning", "#e0a51e", .5)) for y in (-.45, .45)]
    T = 4.0; v = 1.0; rob = Vector((0, 1.75, 0)); K1, K2 = Vector((0, 0, 1.03)), Vector((1.7, 2.3, 1.05)); kotak(1.7, 2.3, .40, 1.1, .9, .8, g, .03); W = bahan("kardus", "#b98a58", .85); B = []
    for i in range(7): o = catat(kotak(0, 0, 0, .40, .40, .38, W, .012)); o.location = (0, 0, -9); t_ = kotak(0, 0, .191, .41, .07, .004, bahan("lakban", "#d9c49a", .4), 0, o); B.append(o)
    def fs(t): return (t % T) / T
    def ujung(t):
        u = fs(t); K0 = K1 + Vector((0, 0, .62)); K3 = K2 + Vector((0, 0, .62)); at = [(0, K0, 0), (.16, K0, 0), (.27, K1 + Vector((0, 0, .12)), 0), (.33, K1 + Vector((0, 0, .12)), 1), (.45, K0, 1), (.62, K3, 1), (.72, K2 + Vector((0, 0, .12)), 1), (.77, K2 + Vector((0, 0, .12)), 0), (.86, K3, 0), (1, K0, 0)]
        for (a, p, c), (b, q, e) in zip(at, at[1:]):
            if a <= u <= b:
                w = halus((u - a) / (b - a)); x = p.lerp(q, w); 
                if (p - q).to_2d().length > 1: x.z += .35 * math.sin(math.pi * w)
                return x, campur(c, e, w)
        return K0, 0
    lengan_robot(rob, bahan("robot", isi.get("warna", "#e8711c"), .35, lapis=.5), d, ujung)
    def f(t):
        u = fs(t)          # sabuk maju 2,4 m tiap siklus lalu berhenti selama kotak diambil
        for i, o in enumerate(B):
            j = i - 1; x = -2.4 * (j - 1) - 2.4 + 2.4 * halus(jepit(u / .22)); o.rotation_euler = (0, 0, 0)
            if j == 1 and u >= .22: p, c = ujung(t); o.location = p + Vector((0, 0, -.12)) if .33 <= u <= .77 else (K1 if u < .33 else K2); o.location.z = o.location.z if .33 <= u <= .77 else (1.0 if u < .33 else 1.05)
            elif j == 0: o.location = (0, 0, -9)
            else: o.location = (x, 0, 1.0)
    A.GERAK.append(f); m1, m2 = bahan("g1", "#c9a13b", .3, .9), bahan("g2", "#8f979f", .3, .9); h = simpul("rumah", None, (-2.9, 5.2, 3.3)); h.rotation_euler.x = math.pi / 2; r1, p1 = roda_gigi(0, 0, 0, 24, .11, .22, m1, h); r2, p2 = roda_gigi(0, 0, 0, 12, .11, .22, m2, h); r2.location = (p1 + p2, 0, 0); r3, p3 = roda_gigi(0, 0, 0, 18, .11, .22, m1, h); r3.location = (p1 + p2 + (p2 + p3) * math.cos(.7), (p2 + p3) * math.sin(.7), 0)
    def gi(t): a = t * .9; r1.rotation_euler.z = a; r2.rotation_euler.z = -a * 24 / 12 + math.pi + math.pi / 12; q = r2.rotation_euler.z; r3.rotation_euler.z = -(q - .7) * 12 / 18 + .7 + math.pi + math.pi / 18
    A.GERAK.append(gi); return dict(sasaran=(.3, .9, 1.35), jarak=6.4, tinggi=2.3, sudut=-24, lensa=30, jenis="orbit", sapu=22)


@adegan("arsitektur")
def arsitektur(isi, d):
    """rumah modern: halaman, kolam, lampu dalam menyala; cocok untuk presentasi bangunan. bangun: true -> bagian rumah tersusun"""
    langit({"waktu": "sore", **isi}, (28, 215, .20)); tanah("#5f7d3f", 2400, tekstur="aerial_grass_rock", skala=400); p, k, b, kc = *((K.mat_pbr("plester", "white_plaster_02", scale=.4), K.mat_pbr("papan", "brown_planks_03", scale=.5), K.mat_pbr("beton", "concrete_floor_02", scale=.3)) if A.GAYA == "realistis" else (bahan("putih", "#ece9e2", .7), bahan("kayu", "#8a5a34", .55), bahan("beton", "#8d8f90", .75))), K.mat_glass("kaca", rough=.02); X = []
    def tb(o): X.append(catat(o)); return o
    tb(kotak(0, 0, .12, 13, 8, .24, b)); tb(kotak(-1.6, .6, 1.85, 8.4, 5.4, .02, b)); tb(kotak(-5.8, .6, 1.75, .25, 5.4, 3.0, p)); tb(kotak(-1.6, 3.2, 1.75, 8.4, .22, 3.0, p)); tb(kotak(2.5, .9, 1.75, .25, 4.8, 3.0, k)); tb(kotak(-1.4, .4, 3.37, 9.6, 6.6, .26, p)); tb(kotak(1.3, .8, 5.0, 6.4, 4.8, .22, b)); tb(kotak(1.3, 3.1, 5.0, 6.4, .2, 3.0, p)); tb(kotak(4.4, .8, 5.0, .22, 4.8, 3.0, p)); tb(kotak(-1.8, .8, 5.0, .22, 4.8, 3.0, k)); tb(kotak(1.3, .5, 6.62, 7.4, 6.0, .24, p)); X[1].hide_render = X[6].hide_render = True
    for x0, x1, z0, z1, y in ((-5.7, 2.4, .25, 3.2, -2.0), (-1.7, 4.3, 3.55, 6.45, -1.5)): kotak((x0 + x1) / 2, y, (z0 + z1) / 2, x1 - x0, .03, z1 - z0, kc, 0); [kotak(campur(x0, x1, i / 5), y - .03, (z0 + z1) / 2, .07, .08, z1 - z0, bahan("rangka", "#1c1d1f", .4), 0) for i in range(6)]
    [K.light_area(f"d{x}", (x, .8, z), 1.6, e, (1, .78, .5), (0, 0, 0)) for x, z, e in ((-3.6, 3.1, 120), (0, 3.1, 120), (1.4, 6.3, 130))]; kotak(-3.4, 1.4, .75, 2.4, .9, .8, bahan("sofa", "#b5a58c", .9), .1); kotak(0, 1.6, .8, 1.8, .9, .08, k); kotak(5.6, -4.4, .10, 3.6, 7, .22, b); a = K.plane("kolam", (5.6, -4.4, .22), (3.0, 6.4), K.mat_basic("air", (.02, .20, .26), rough=.03)); [kotak(x, -5.6, .03, 1.1, .7, .06, b) for x in (-3.2, -1.8, -.4, 1.0)]; Pn = A.GAYA == "realistis"; Pn and (A.sebar("jacaranda_tree", [(-9.5, 2.5, 0), (10, 6, 0), (-14, 12, 0), (2, 13, 0), (17, 14, 0)], 7), A.sebar("shrub_02", [(-6.6, -3.2, 0), (-7.4, -4.4, 0), (3.6, -1.4, .24), (8.6, -2, 0), (8.4, -5, 0), (-6.9, -1.6, 0)], .9), A.sebar("grass_medium_02", [(R.uniform(-11, 3.4), R.uniform(-14, -4.4), 0) for _ in range(170)], .22)); Pn or [pohon(x, y, s, w) for x, y, s, w in ((-8.5, 1, 1.9, "#3f7a3a"), (8.8, 3.5, 2.2, "#4b8540"), (-7.4, -5, 1.2, "#5c9147"), (0, 8, 2.4, "#3f7a3a"), (-12, 7, 2.6, "#4b8540"), (12, -2, 1.5, "#5c9147"))]
    if isi.get("bangun"):
        Z = [o.location.z for o in X]
        def f(t): [(o.location.__setitem__(2, z + 5 * (1 - (1 - (1 - rentang(t, .1 + i * .16, .9 + i * .16)) ** 3)) ), setattr(o, "scale", [max(.001, halus(rentang(t, .1 + i * .16, .6 + i * .16)))] * 3)) for i, (o, z) in enumerate(zip(X, Z))]
        A.GERAK.append(f)
    return dict(sasaran=(0, 0, 2.6), jarak=19, tinggi=3.4, sudut=26, lensa=28, jenis="drone", sapu=34)


def selimut_salju(batas=.35):
    """salju menempel pada bagian benda yang menghadap ke atas"""
    for m in {q.material for o in bpy.context.scene.objects if o.type == "MESH" for q in o.material_slots if q.material and q.material.use_nodes}:
        N, L = m.node_tree.nodes, m.node_tree.links; o = next((n for n in N if n.type == "OUTPUT_MATERIAL" and n.inputs[0].links), None)
        if not o or m.name.startswith("salju"): continue
        asal = o.inputs[0].links[0].from_socket; g, sp, no, tb, mr, b, mx = (N.new(q) for q in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeBsdfDiffuse", "ShaderNodeMixShader")); no.inputs["Scale"].default_value = 3; no.inputs["Detail"].default_value = 6; b.inputs[0].default_value = (.86, .90, .95, 1); tb.operation = "ADD"; mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = batas + .42, batas + .62
        L.new(g.outputs["Normal"], sp.inputs[0]); L.new(g.outputs["Position"], no.inputs["Vector"]); L.new(sp.outputs[2], tb.inputs[0]); L.new(no.outputs[0], tb.inputs[1]); L.new(tb.outputs[0], mr.inputs["Value"]); L.new(mr.outputs[0], mx.inputs[0]); L.new(asal, mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
def _alam_salju(isi, d):
    """musim salju: hutan cemara dan batu berselimut salju, langit mendung, salju turun"""
    langit({**isi, "cuaca": "mendung"}); K.light_sun((55, 0, -40), 1.1, (1, .95, .88), .25); K.world_hdri("kloofendal_overcast_puresky", .85); r = random.Random(4); m = K.mat_pbr("salju_tanah", "snow_02", scale=40, bump=.9); g = K.terrain("bukit", 160, 200, 5, .5, (0, 0, 0), m, None, 3, 1, 9)
    def z(x, y): h, p, n, _ = g.ray_cast((x, y, 60), (0, 0, -1)); return p.z if h else 0
    bpy.context.view_layer.update(); T = lambda n, x0, x1, y0, y1: [(x, y, z(x, y) - .05) for x, y in ((r.uniform(x0, x1), r.uniform(y0, y1)) for _ in range(n)) if abs(x) > 2.2 or y > 20]
    akar = K.import_fit("fir_tree_01", (-5, 9, z(-5, 9) - .1), height=9, keep="_b_")
    for x, y, q in T(34, -20, 20, 8, 46): K.duplicate_linked(akar, (x, y, q), rot=(0, 0, r.random() * 6), scale=akar[0].scale[0] * r.uniform(.6, 1.35))
    A.sebar("namaqualand_boulder_02", T(7, -6, 6, 3, 12), .8); A.sebar("shrub_02", T(9, -7, 7, 4, 14), .7); selimut_salju(); K.fog(.008, (.86, .90, .95), .3, (160, 160, 16), (0, 40, 6))
    if isi.get("hewan"): j = isi["hewan"]; v = HEWAN[j]["t"] + .3; hewan(j, (-v * d / 2, 0), 90)
    cuaca("salju", 16, 9, None, (0, 2)); return dict(sasaran=(0, 6, 1.9), jarak=11, tinggi=1.5, lensa=28, jenis="dolly_masuk")
def _alam_nyata(isi, d):
    langit(isi, (18, 205, .2)); r = random.Random(4); g = K.terrain("bukit", 160, 200, 5, .5, (0, 0, 0), K.mat_pbr("rumput", "aerial_grass_rock", scale=30), None, 3, 1, 9); from mathutils import noise
    def z(x, y): h, p, n, _ = g.ray_cast((x, y, 60), (0, 0, -1)); return p.z if h else 0
    bpy.context.view_layer.update(); T = lambda n, x0, x1, y0, y1: [(x, y, z(x, y)) for x, y in ((r.uniform(x0, x1), r.uniform(y0, y1)) for _ in range(n))]
    A.sebar("grass_medium_02", T(520, -7, 7, -5.4, 10), .55, res="1k"); A.sebar("jacaranda_tree", [(-5.5, 9, z(-5.5, 9)), (7.5, 14, z(7.5, 14)), (-11, 20, z(-11, 20)), (2.5, 27, z(2.5, 27)), (14, 30, z(14, 30)), (-19, 34, z(-19, 34))], 7.5); A.sebar("namaqualand_boulder_02", T(5, -6, 6, 3, 10), .8); A.sebar("shrub_02", T(16, -9, 9, 4, 18), .9)
    [burung((-9 + i * .9, 11 + i * .7, 5.6 + .5 * (i % 3)), (7 + i * .9, 8 + i * .7, 6.4 + .5 * (i % 3)), d, .8, i * 1.3) for i in range(5)]
    if isi.get("hewan"): j = isi["hewan"]; v = HEWAN[j]["t"] + .3; hewan(j, (-v * d / 2, 0), 90)
    if isi.get("cuaca") == "kabut": K.fog(.03, (.8, .84, .88), .3, (160, 160, 16), (0, 40, 6))
    return dict(sasaran=(0, 6, 1.6), jarak=11, tinggi=1.5, lensa=28, jenis="dolly_masuk")
@adegan("alam")
def alam(isi, d):
    """padang & bukit berpohon dengan hewan berjalan dan burung. hewan: kuda | anjing | kucing | gajah; musim: salju"""
    if A.GAYA == "realistis": return _alam_salju(isi, d) if "salju" in (isi.get("musim"), isi.get("cuaca")) else _alam_nyata(isi, d)
    langit(isi, (18, 205, .20)); sj = isi.get("musim") == "salju" or isi.get("cuaca") == "salju"; K.terrain("bukit", 160, 180, 9, .55, (0, 0, 0), bahan("tanah", "#e8eef4" if sj else "#6f9443", .95), None, 3, 1, 12); r = random.Random(4)
    for i in range(46):
        x, y = r.uniform(-26, 26), r.uniform(5, 44); 
        if sj: [kerucut(x, y, q * s_, w * s_, .02, 1.6 * s_, bahan("cemara", "#dfe8ee" if j % 2 else "#3d5f52", .9)) for s_ in (r.uniform(1, 1.8),) for j, (q, w) in enumerate(((1.1, 1.0), (1.9, .8), (2.7, .55)))]
        else: pohon(x, y, r.uniform(1., 2.0), r.choice(("#4f8c3c", "#5f9a45", "#3f7a3a")))
    if A.GAYA != "kartun":
        V, F = [], []          # rumput: satu jaring
        for i in range(0 if sj else 9000): x, y, h, a = r.uniform(-9, 9), r.uniform(-7, 7), r.uniform(.05, .16), r.random() * 3; b = len(V); V += [(x - .008 * math.cos(a), y - .008 * math.sin(a), 0), (x + .008 * math.cos(a), y + .008 * math.sin(a), 0), (x + r.uniform(-.05, .05), y, h)]; F.append((b, b + 1, b + 2))
        if V: jaring("rumput", V, F, bahan("rumput", "#7ea34c", .8))
    j = isi.get("hewan", "kuda"); v = HEWAN[j]["t"] + .3; hewan(j, (-v * d / 2, 0), 90); [burung((-9 + i * .9, 9 + i * .7, 5.2 + .5 * (i % 3)), (7 + i * .9, 6 + i * .7, 6 + .5 * (i % 3)), d, .9, i * 1.3) for i in range(5)]
    if sj: cuaca("salju", 16, 8)
    s = HEWAN[j]["t"] / 1.45; return dict(sasaran=(0, 0, 1.0 * s), jarak=6.8 * max(.45, s), tinggi=1.3 * max(.5, s), sudut=-14, lensa=34, jenis="lacak", ikut="hewan", geser=(0, 0, 1.05 * s))


@adegan("kampung")
def kampung(isi, d):
    """dunia liat/kartun/rendah: rumah kampung, pohon, awan, orang berjalan atau melambai"""
    langit(isi); tanah("#86b35a", 90); [kotak(0, y, .02, 60, 1.3, .04, bahan("jalan", "#d9c08c", .95), 0) for y in (-.2,)]
    for x, y, c, r_ in ((-4.4, 4.2, "#f1dcb0", "#b8452f"), (.4, 5.4, "#cfe3e0", "#3f6f8f"), (4.9, 4.0, "#f2c6b0", "#7b4a8c")): kotak(x, y, 1.0, 2.6, 2.2, 2.0, bahan("dinding" + c, c, .8), .06); jo = jaring("atap", [(x - 1.65, y - 1.5, 1.95), (x + 1.65, y - 1.5, 1.95), (x + 1.65, y + 1.5, 1.95), (x - 1.65, y + 1.5, 1.95), (x - 1.2, y, 3.15), (x + 1.2, y, 3.15)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], bahan("atap" + r_, r_, .8)); kotak(x - .5, y - 1.12, .65, .6, .08, 1.3, bahan("pintu", "#6b4327", .7), .02); kotak(x + .6, y - 1.12, 1.15, .7, .06, .6, bahan("jendela", "#8fd3e8", .3), .02)
    [pohon(x, y, s) for x, y, s in ((-7, 3, 1.4), (-1.9, 6.5, 1.5), (2.7, 7, 1.7), (7.6, 3, 1.3), (-3, 1.9, .55), (3, 1.8, .6))]; [bola(x + a, 16, z + b, r_, bahan("awan", "#ffffff", .9)) for x, z in ((-7, 9), (5, 11), (0, 7.6)) for a, b, r_ in ((0, 0, 1.1), (1.1, -.1, .8), (-1.1, -.15, .75))]; T = isi.get("tokoh", [dict(aksi="jalan", mulai=[-1.7, -.2], arah=90, laju=.9), dict(aksi="lambai", mulai=[1.5, .4], arah=-12, baju="#2f8f83", kulit="#8d5a3b")])
    for i, q in enumerate(T): manusia(None, d=d, nama=f"tokoh{i or ''}", **{k: v for k, v in q.items() if k in ("aksi", "mulai", "arah", "laju", "baju", "kulit", "celana", "tinggi")})
    return dict(sasaran=(0, 0, 1.2), jarak=6.2, tinggi=1.7, lensa=36, jenis="dolly_masuk")


def bumi(nyata):
    """bentang alam dilihat dari pesawat: foto udara Poly Haven, bukit landai, memudar ke langit menurut jarak"""
    if not nyata: K.terrain("bumi", 900, 140, 40, .12, (0, 300, -120), bahan("bumi", "#6d8264", .95)); return
    m = K.mat_pbr("bumi", "aerial_grass_rock", scale=70, tint=(.80, .92, .78)); K.terrain("bumi", 9000, 260, 260, .011, (0, 2600, -620), m, None, 5); N, L = m.node_tree.nodes, m.node_tree.links; o = next(n for n in N if n.type == "OUTPUT_MATERIAL"); b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); asal = b.inputs["Base Color"].links[0].from_socket
    tc, no, rp, mx = (N.new(q) for q in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeMixRGB")); no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = .0035, 8; e = rp.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .40, (.42, .62, .34, 1), .62, (1.25, 1.12, .78, 1); mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L.new(tc.outputs["Object"], no.inputs["Vector"]); L.new(no.outputs[0], rp.inputs[0]); L.new(asal, mx.inputs[1]); L.new(rp.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], b.inputs["Base Color"])
    cd, mr, em, ms = (N.new(q) for q in ("ShaderNodeCameraData", "ShaderNodeMapRange", "ShaderNodeEmission", "ShaderNodeMixShader")); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 700, 7500, .06, 1; mr.interpolation_type = "SMOOTHSTEP"; em.inputs[0].default_value, em.inputs[1].default_value = (.62, .60, .62, 1), .75; L.new(cd.outputs["View Distance"], mr.inputs["Value"]); L.new(mr.outputs[0], ms.inputs[0]); L.new(b.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], o.inputs["Surface"])


@adegan("udara")
def udara(isi, d):
    """penerbangan di antara awan. pesawat: jet | drone"""
    langit({"waktu": "sore", **isi}, (16, 160, .22)); bumi(A.GAYA == "realistis"); a = simpul("pesawat", None, (0, 0, 0)); dr = isi.get("pesawat") == "drone"; (drone(a, 2.4) if dr else pesawat(a)); r = random.Random(8); W = []
    if A.GAYA in ("kartun", "liat", "rendah"): W = [[bola(x + q * 1.6, y, z + abs(q) * -.5, 1.8 - .4 * abs(q), bahan("awan", "#ffffff", .9)) for q in (-1, 0, 1)] for x, y, z in ((-7, 14, -3), (8, 22, 1), (-10, 34, 3), (3, 44, -5))]; W = [catat(o) for q in W for o in q]
    else: W = [catat(volume(f"awan{i}", (x, y, z), (15, 11, 6), "awan", 2.2, seed=i * 3.)) for i, (x, y, z) in enumerate(((-12, 20, -4), (13, 30, 1), (-15, 48, 4), (2, 62, -7)))]
    Y = [o.location.y for o in W]; A.GERAK.append(lambda t: ([o.location.__setitem__(1, y + 5 * t) for o, y in zip(W, Y)], a.location.__setitem__(slice(0, 3), (.5 * goyang(t * .5), 0, .25 * goyang(t * .7, 2))), setattr(a, "rotation_euler", (.03 * goyang(t * .8, 1), .16 * goyang(t * .5, 1.2), .05 * goyang(t * .5)))))
    return dict(sasaran=(0, 0, 0), jarak=11.5 if not dr else 3.4, tinggi=1.6 if not dr else .7, sudut=-38, lensa=34, jenis="orbit", sapu=36)


@adegan("kain")
def kain(isi, d):
    """kain: kain sutra jatuh menutupi benda lalu melipat (simulasi kain). `warna`"""
    K.world_color((.03, .03, .035), 1); K.plane("lantai", (0, 0, 0), (30, 30), bahan("lantai", "#1a1b1f", .25)); b = bola(0, 0, .75, .62, bahan("bola", "#d4a73c", .2, 1)); silinder(0, 0, .08, .5, .16, bahan("alas", "#2a2b30", .4)); sc = bpy.context.scene
    for o in (b, sc.objects["lantai"]): m = o.modifiers.new("C", "COLLISION"); o.collision.thickness_outer = .012; o.collision.cloth_friction = 8
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=70, y_subdivisions=70, size=2.7, location=(.05, 0, 1.75)); q = bpy.context.object; q.name = "kain"; q.rotation_euler.z = .3; m = q.modifiers.new("C", "CLOTH"); s = m.settings; s.quality = 7; s.mass = .25; s.tension_stiffness = s.compression_stiffness = 12; s.shear_stiffness = 4; s.bending_stiffness = .08; s.air_damping = 1.2; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .008; m.point_cache.frame_start, m.point_cache.frame_end = 0, 400; z = q.modifiers.new("s", "SUBSURF"); z.render_levels = z.levels = 1; mt = bahan("sutra", isi.get("warna", "#8f1022"), .38); q.data.materials.append(mt); mt.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = .6; q.data.shade_smooth()
    K.light_area("kunci", (-2.6, -2.4, 3.6), 1.6, 260, (1, .93, .84), (math.radians(44), 0, math.radians(-47))); K.light_area("tepi", (2.4, 2.4, 2.8), 1.4, 260, (.7, .82, 1), (math.radians(-50), 0, math.radians(-45))); return dict(sasaran=(0, 0, .75), jarak=4.0, tinggi=1.7, lensa=46, jenis="orbit", sapu=30)


@adegan("banjir")
def banjir(isi, d):
    """jalan kampung terendam: air naik, benda hanyut terapung, hujan, lampu padam di detik `padam`"""
    K.world_color((.09, .10, .12), 1); K.light_sun((40, 0, 150), .5, (.7, .8, 1), .6); [kotak(sx * 4.6, y, 1.5, 3.4, 4.4, 3.0, bahan("rumah" + c, c, .85), .04) or kotak(sx * 4.6, y, 3.1, 4.2, 5.0, .22, bahan("genteng", "#6b3527", .8), .03) or kotak(sx * 2.88, y - .8, 1.15, .06, .9, 2.1, bahan("pintu", "#4b3322", .7), .01) for i, y in enumerate((-1, 4.4, 9.8, 15.2)) for sx, c in ((-1, "#b9ae97"), (1, "#8fa3a0"))]; J = pijar("#ffc27a", 5); JB = [kotak(sx * 2.88, y + 1.0, 1.75, .05, .9, .8, J, .0) for y in (-1, 4.4, 9.8, 15.2) for sx in (-1, 1)]; LT = [K.light_point("lampu", (sx * 2.3, y + 1, 1.9), 45, (1, .7, .4), .3) for y in (-1, 4.4, 9.8) for sx in (-1, 1)]; K.plane("dasar", (0, 6, -.02), (30, 60), bahan("aspal", "#3a3a3a", .9)); a, tg = laut(26, .10, 5, (.055, .045, .030), (0, 6, .2), 9, 1, False); B = [catat(o) for o in (kotak(0, 0, 0, .7, .5, .4, bahan("kardus", "#a9794a", .9)), silinder(0, 0, 0, .28, .75, bahan("drum", "#1f5f99", .4), None, (0, 1.4, .3)), bola(0, 0, 0, .16, bahan("bola", "#d23c2f", .4)), kotak(0, 0, 0, 1.5, .28, .07, bahan("papan", "#7a5a3a", .85)))]; P = [(-.9, 1.5), (.9, 3.5), (.2, .2), (-.3, 5.5)]; K.fog(.02, (.5, .55, .6), .2, (30, 60, 12), (0, 12, 5)); cuaca("hujan", 13, 8, 5200, (0, 1), .15); pd = isi.get("padam")
    def f(t):
        h = campur(.15, .75, halus(t / d)); a.location.z = h
        for i, (o, (x, y)) in enumerate(zip(B, P)): y -= .55 * t; o.location = (x + .15 * goyang(t * .5, i), y, h + .04 + .035 * goyang(t * 1.3, i * 2)); o.rotation_euler = (.10 * goyang(t, i), (1.4 if i == 1 else 0) + .10 * goyang(t * .9, i + 2), .25 * t * (-1) ** i + i)
    A.GERAK.append(f)
    if pd is not None:
        em = [n for n in J.node_tree.nodes if n.type in ("BSDF_PRINCIPLED",)][0]
        def g(t): k = 1 - halus(rentang(t, pd, pd + .25)); em.inputs["Emission Strength"].default_value = 5 * k; [setattr(l.data, "energy", 45 * k) for l in LT]
        A.PEMICU.append(g)
    return dict(sasaran=(0, 5, 1.1), jarak=9.5, tinggi=2.0, lensa=28, jenis="dolly_masuk")


@adegan("sains")
def sains(isi, d):
    """visualisasi sains. topik: dna | atom | sel | tatasurya (skala jarak & ukuran tidak nyata, tulis di keterangan)"""
    K.world_color((.006, .012, .028), 1); tp = isi.get("topik", "dna"); a = simpul("pusat", None, (0, 0, 0)); K.light_area("k", (-3, -3, 3), 3, 260, (.8, .92, 1), (math.radians(50), 0, math.radians(-45))); K.light_area("t", (3, 3, 1), 3, 320, (1, .45, .75), (math.radians(-80), 0, math.radians(-45)))
    if tp == "dna":
        C = (("#e5484d", "#30a46c"), ("#0091ff", "#ffb224")); A1, A2 = [], []; bk = bahan("tulang", "#c9d6e6", .3, lapis=.6)
        for i in range(-22, 23): q = i * math.radians(34.3); z = i * .17; p1, p2 = Vector((math.cos(q), math.sin(q), z)), Vector((math.cos(q + 2.4), math.sin(q + 2.4), z)); A1.append(p1); A2.append(p2); m = (p1 + p2) / 2; c = C[(i * 7) % 5 % 2]; c = c[::-1] if i % 3 == 0 else c; [lintasan([u, m], .055, bahan("basa" + w, w, .35), a) for u, w in ((p1, c[0]), (p2, c[1]))]; [bola(*p, .13, bk, a) for p in (p1, p2)]
        [lintasan([p.lerp(q, u) for p, q in zip(P, P[1:]) for u in (0, .5)] + [P[-1]], .075, bk, a) for P in (A1, A2)]; A.GERAK.append(lambda t: a.rotation_euler.__setitem__(2, t * .55)); k = dict(sasaran=(0, 0, 0), jarak=6.4, tinggi=.8, lensa=42, jenis="crane", bukaan=2.0)
    elif tp == "atom":
        r = random.Random(1); [bola(*(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * .26), .17, bahan("p", "#e5484d", .3, lapis=.6) if i % 2 else bahan("n", "#8fa4bd", .3, lapis=.6), a) for i in range(12)]; E = []
        for i in range(3): s = simpul("o", a, (0, 0, 0)); s.rotation_euler = (1.15 * (i - 1) + .3, .6 * i, 0); lintasan([(1.7 * math.cos(q), 1.7 * math.sin(q), 0) for q in np.linspace(0, 6.283, 90)], .008, pijar("#38bdf8", 2), s); E += [(catat(bola(0, 0, 0, .075, pijar("#7dd3fc", 9), s)), i + j * math.pi) for j in range(2)]
        A.GERAK.append(lambda t: ([o.location.__setitem__(slice(0, 2), (1.7 * math.cos(t * 2.6 + q), 1.7 * math.sin(t * 2.6 + q))) for o, q in E], a.rotation_euler.__setitem__(2, t * .3))); k = dict(sasaran=(0, 0, 0), jarak=5.4, tinggi=1.0, lensa=42, jenis="orbit", sapu=30)
    elif tp == "sel":
        o = bola(0, 0, 0, 1.6, K.mat_basic("membran", (.35, .7, .85), rough=.25, alpha=.16, coat=.5), a); bola(.25, .1, .1, .55, bahan("inti", "#8b5cf6", .45), a); bola(.35, -.25, .25, .2, bahan("anak", "#4c1d95", .4), a); r = random.Random(3); G = [(catat(bola(0, 0, 0, .15, bahan("mito", "#f97316", .5), a, (1, 1.9, 1)) if i % 2 else bola(0, 0, 0, r.uniform(.05, .10), bahan("ves", "#22c55e", .4), a)), Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * r.uniform(.95, 1.25), r.random() * 9) for i in range(26)]; A.GERAK.append(lambda t: ([(setattr(q, "location", p + Vector((goyang(t * .6, s), goyang(t * .5, s + 2), goyang(t * .55, s + 4))) * .10), setattr(q, "rotation_euler", (s + t * .2, s, t * .15))) for q, p, s in G], setattr(o, "scale", (1 + .02 * goyang(t * .8), 1 + .02 * goyang(t * .8, 2), 1 + .02 * goyang(t * .8, 4))))); k = dict(sasaran=(0, 0, 0), jarak=5.6, tinggi=.9, lensa=42, jenis="orbit", sapu=40)
    else:
        bola(0, 0, 0, .62, pijar("#ffb347", 5), a); K.light_point("surya", (0, 0, 0), 900, (1, .85, .6), .6); D = [(1.1, .07, "#a8a29e", 4.1), (1.55, .12, "#e7b765", 1.62), (2.05, .13, "#3b82c4", 1.0), (2.55, .09, "#c2542d", .53), (3.35, .34, "#d6a878", .084), (4.2, .28, "#e2c68c", .034)]; G = []
        for i, (r_, s, w, v) in enumerate(D): lintasan([(r_ * math.cos(q), r_ * math.sin(q), 0) for q in np.linspace(0, 6.283, 120)], .004, pijar("#64748b", .7), a); o = catat(bola(0, 0, 0, s, bahan("pl" + w, w, .7), a)); G.append((o, r_, v, i * 1.9)); i == 5 and [lintasan([(q_ * math.cos(q), q_ * math.sin(q), .25 * q_ * math.sin(q)) for q in np.linspace(0, 6.283, 60)], .018, bahan("cincin", "#c9b48a", .7), o) for q_ in (.40, .46, .52)]
        A.GERAK.append(lambda t: [o.location.__setitem__(slice(0, 2), (r_ * math.cos(q + t * 1.1 * v ** .6), r_ * math.sin(q + t * 1.1 * v ** .6))) for o, r_, v, q in G]); k = dict(sasaran=(0, 0, 0), jarak=9.0, tinggi=4.6, lensa=34, jenis="orbit", sapu=24)
    return k


@adegan("teks3d")
def teks3d(isi, d):
    """judul 3D emas/logam: huruf berdiri satu per satu, cahaya menyapu, lantai memantul"""
    A.studio(.55, 40); K.plane("lantai", (0, 0, 0), (40, 40), bahan("lantai", "#0c0d10", .30)); B = isi.get("teks", "RUANG GENESIS").split("|") if "|" in isi.get("teks", "") else isi.get("teks", "RUANG GENESIS").split(); m = bahan("logam", isi.get("warna", "#d4a73c"), .24, 1); H = []; n = 0; mx = max(map(len, B)); u = min(1.0, 5.2 / mx)
    for i, b in enumerate(B):
        z = .52 * u + (len(B) - 1 - i) * 1.02 * u; dg = bpy.context.evaluated_depsgraph_get(); L = []
        for c in b: o = tulisan(c, 1.25 * u, .11 * u, m, (0, 0, 0)); bpy.context.view_layer.update(); L.append((o, o.dimensions.x))
        w = sum(q for _, q in L) + .09 * u * (len(L) - 1); x = -w / 2
        for o, q in L: H.append((catat(o), x + q / 2, z, n)); x += q + .09 * u; n += 1
    def f(t):
        for o, x, z, i in H: q = rentang(t, .12 + i * .07, .95 + i * .07); e = 1 - (1 - q) ** 3; o.location = (x, .0, z); o.rotation_euler = (math.pi / 2 + (1 - e) * 1.5, 0, 0); o.scale = [max(.001, e)] * 3
    A.GERAK.append(f); l = K.light_area("sapu", (-4, -3, 2.4), .8, 420, (1, .95, .85), (math.radians(62), 0, math.radians(-50))); catat(l); A.GERAK.append(lambda t: (l.location.__setitem__(0, campur(-5, 5, halus(t / d))), l.rotation_euler.__setitem__(2, campur(-.95, .95, halus(t / d))))); K.light_area("tepi", (0, 3, 3.4), 5, 260, (1, .72, .4), (math.radians(-50), 0, 0)); K.light_area("isi", (0, -6, 4), 5, 90, (.7, .8, 1), (math.radians(55), 0, 0)); return dict(sasaran=(0, 0, .52 * u * len(B) + .1), jarak=6.6 if len(B) > 1 else 7.5, tinggi=.75, lensa=34, jenis="orbit", sapu=26)


@adegan("grafik3d")
def grafik3d(isi, d):
    """diagram batang 3D. data: [[nama, nilai], ...] (angka dari naskah/riset, tidak dikarang mesin)"""
    A.studio(.35, 60); K.plane("lantai", (0, 0, 0), (40, 40), bahan("lantai", "#11151d", .38)); D = isi.get("data", [["A", 3], ["B", 5], ["C", 4], ["D", 8]]); n = len(D); mx = max(v for _, v in D); s = 3.6 / n; O = []
    for i, (nm, v) in enumerate(D):
        x = (i - (n - 1) / 2) * s; top = v == mx; o = kotak(0, 0, .5, s * .62, s * .62, 1, bahan("btg" + str(top), "#d4a73c" if top else "#4a78a8", .28, .6 if top else .1, lapis=.5), 0); o.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 0))); p = simpul("b", None, (x, 0, 0)); tempel(o, p); q = catat(tulisan(f"{v:g}".replace(".", ",") + isi.get("satuan", ""), s * .30, .012, bahan("teks", "#f5f2ea", .4), (x, -.05, 0), "Poppins-SemiBold", .002)); tulisan(nm, s * .20, .006, bahan("teks2", "#9fb0c4", .5), (x, -s * .5, s * .13), "Poppins-Medium", .001); O.append((p, q, 2.6 * v / mx, i))
    def f(t):
        for p, q, h, i in O: u = rentang(t, .25 + i * .22, 1.25 + i * .22); e = 1 - (1 - u) ** 4; p.scale = (1, 1, max(.001, h * e)); q.location.z = h * e + s * .24; q.scale = [max(.001, halus(u * 2))] * 3
    A.GERAK.append(f); K.light_area("k", (-3, -4, 4), 2.4, 330, (1, .95, .88), (math.radians(46), 0, math.radians(-36))); K.light_area("t", (2.5, 3, 3.5), 2, 240, (.6, .8, 1), (math.radians(-48), 0, math.radians(-40))); return dict(sasaran=(0, 0, 1.3), jarak=6.6, tinggi=1.9, lensa=36, jenis="orbit", sapu=30)


@adegan("abstrak3d")
def abstrak3d(isi, d):
    """abstrak: medan balok bergelombang + bola logam cair; simpul gerak tanpa cerita"""
    K.world_color((.02, .02, .03), 1); W = isi.get("warna", ["#19d9ff", "#ff2e88", "#1c2140"]); M = [bahan("a" + w, w, .3, .1, lapis=.6) for w in W]; O = []
    for i in range(-8, 9):
        for j in range(-8, 9): o = catat(kotak(0, 0, 0, .44, .44, 2.4, M[(i * 3 + j * 5) % 7 // 3], .04)); O.append((o, i * .5, j * .5))
    b = Makhluk(bahan("raksa", "#e8ebf0", .06, 1), simpul("cair", None, (0, 0, 1.7))); [b.tulang(f"t{i}", .34) for i in range(5)]
    def f(t):
        for o, x, y in O: r = math.hypot(x, y); o.location = (x, y, -1.2 + .32 * math.sin(r * 1.9 - t * 2.2) * math.exp(-r * .12))
        for i in range(5): p = Vector((.62 * math.sin(t * 1.1 + i * 1.26), .62 * math.cos(t * .9 + i * 2.1), .42 * math.sin(t * 1.3 + i * .9))); b.letak(f"t{i}", p, p + Vector((0, 0, .02)))
    A.GERAK.append(f); K.light_area("k", (-3, -3, 4.4), 2, 330, (1, .95, .9), (math.radians(42), 0, math.radians(-45))); K.light_area("t", (3, 2.4, 3), 2, 300, warna(W[1]), (math.radians(-55), 0, math.radians(-50))); K.light_area("u", (3, -3, 1.6), 1.6, 160, warna(W[0]), (math.radians(75), 0, math.radians(45))); return dict(sasaran=(0, 0, 1.1), jarak=6.0, tinggi=3.1, lensa=36, jenis="orbit", sapu=60)


@adegan("lingkungan")
def lingkungan(isi, d):
    """72 lingkungan realistis skill utama (`env`: nama dari render_env.py --env list) dengan kamera 3D sungguhan, waktu & cuaca"""
    import render_env as RE; q = RE.envs.ENVS[isi["env"]](isi.get("fmt", "vertical")); K.apply_variant(isi.get("waktu"), {"salju": "mendung"}.get(isi.get("cuaca"), isi.get("cuaca"))); c = bpy.context.scene.camera; bpy.context.view_layer.update(); st = Vector(q["stages"].get("center", (0, 0, 0))); p = c.matrix_world.translation.copy(); A.ASAL = (p, c.matrix_world.to_quaternion(), c.data.lens)
    if isi.get("cuaca") in ("hujan", "badai", "salju") and isi.get("luar", True): cuaca("salju" if isi["cuaca"] == "salju" else "hujan", 14, 9, None, (st.x, st.y))
    v = p - st; return dict(panggung=tuple(st), sasaran=(st.x, st.y, st.z + 1.3), jarak=math.hypot(v.x, v.y), tinggi=p.z, sudut=math.degrees(math.atan2(v.x, -v.y)), lensa=c.data.lens, jenis="dolly_masuk", sapu=16)
