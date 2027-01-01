"""ANIMASI 2D — tokoh berangka, hewan, dan kendaraan 2D dalam enam gaya. fungsi adegan(k, t, d, isi).

gaya: kartun | anime | datar | potong (cut-out kertas) | wayang (boneka bayangan bertangkai) | tangan (gambar tangan bingkai demi bingkai)
Contoh isi: lihat CONTOH di bawah dan references/panduan.md. Gerak dihitung dari jarak tempuh, jadi kaki tidak meluncur."""
import math, sys
from pathlib import Path
import numpy as np, skia
SINI = Path(__file__).resolve().parent; sys.path[:0] = [str(SINI), str(SINI.parent.parent / "ruang-genesis" / "scripts" / "studio")]
from kanvas import Kanvas, acak, bolak, campur, halus, jepit, keluar, lenting, masuk, rentang
from dunia2d import Latar, WAKTU, aduk, efek
#          garis tepi, tahan-frame, bayangan sel
GAYA = dict(kartun=(8, 1, .16), anime=(4.5, 2, .30), datar=(0, 1, 0), potong=(0, 2, 0), wayang=(0, 1, 0), tangan=(6, 2, 0))
WARNA_GARIS = dict(kartun="#231a2b", anime="#2a1f33", tangan="#2d2a28")
EMOSI = ("biasa", "senang", "sedih", "marah", "kaget", "takut", "bingung", "malu", "yakin")
AKSI = ("diam", "jalan", "lari", "lompat", "lambai", "tunjuk", "bicara", "duduk", "jatuh", "sorak", "pikir", "angkat")


class Pena:
    """cara menggambar menurut gaya: isi + garis tepi + bayangan sel + getar gambar tangan"""
    def __init__(s, k, gaya, t, fps=30): s.k, s.g = k, gaya; s.lebar, s.tahan, s.sel = GAYA[gaya]; s.getar = int(t * fps / 3) if gaya == "tangan" else None; s.tinta = WARNA_GARIS.get(gaya, "#222222")
    def _e(s, c, a=2.4, seg=26, sd=0): c.setPathEffect(skia.DiscretePathEffect.Make(seg, a, 7 + s.getar * 13 + sd)) if s.getar is not None else None; return c
    def bentuk(s, q, w, garis=True, sel=True):
        k = s.k
        if s.g == "wayang": k.gambar(q, k.cat("#120a06")); return
        if s.g == "potong": k.c.save(); k.c.translate(5, 9); k.gambar(q, k.cat("#000000", .30, kabur=7)); k.c.restore(); k.gambar(q, k.cat("#fffaf0", garis=7)); k.gambar(q, k.cat(w)); return
        k.gambar(q, s._e(k.cat(w, .82 if s.g == "tangan" else 1)))
        if s.sel and sel: b = q.getBounds(); k.c.save(); k.c.clipPath(q, True); k.kotak(b.left() - 5, b.top() + b.height() * .62, b.width() + 10, b.height(), k.cat("#2a1550", s.sel)); k.c.restore()
        if garis and s.lebar: k.gambar(q, s._e(k.cat(s.tinta, garis=s.lebar), sd=1))
    def garis(s, q, w, tebal, ujung="bulat"):
        """anggota badan / tangkai: goresan tebal dengan tepi"""
        k = s.k
        if s.g == "wayang": k.gambar(q, k.cat("#120a06", garis=tebal)); return
        if s.g == "potong": k.c.save(); k.c.translate(4, 8); k.gambar(q, k.cat("#000000", .28, garis=tebal, kabur=6)); k.c.restore(); k.gambar(q, k.cat("#fffaf0", garis=tebal + 7)); k.gambar(q, k.cat(w, garis=tebal)); return
        if s.lebar: k.gambar(q, s._e(k.cat(s.tinta, garis=tebal + 2 * s.lebar - 2)))
        k.gambar(q, s._e(k.cat(w, garis=tebal)))
        if s.sel and tebal > 14: k.c.save(); k.c.translate(tebal * .22, 0); k.gambar(q, k.cat("#2a1550", s.sel * .8, garis=tebal * .5)); k.c.restore()


# ================================================================ pose
KAKI, BADAN = 270.0, 200.0
def _pose(**k): return {**dict(ht=.985, cd=0.0, kx1=26, ky1=0, kx2=-26, ky2=0, l1=.10, s1=.16, l2=-.10, s2=.16, kp=0.0, rg=1.0, y=0.0, pt=0.0), **k}
def _siklus(p, C, berdiri, angkat):
    f = p % 1
    if f < berdiri: return C * (berdiri / 2 - f), 0.0          # menapak: mundur persis secepat badan maju
    g = (f - berdiri) / (1 - berdiri); return C * berdiri * (halus(g) - .5), -angkat * math.sin(math.pi * g) ** .8
def pose(aksi, tl, jarak, t, sd):
    n = 1.0 + .0; nf = math.sin(t * 1.9 + sd)
    if aksi == "jalan": C = 330; p = jarak / C; a, b = _siklus(p, C, .5, 46), _siklus(p + .5, C, .5, 46); w = 2 * math.pi * p; return _pose(ht=.955 - .028 * math.cos(2 * w), cd=.05, kx1=a[0], ky1=a[1], kx2=b[0], ky2=b[1], l1=-.50 * math.cos(w - .2), s1=.28 + .16 * math.sin(w), l2=.50 * math.cos(w - .2), s2=.28 - .16 * math.sin(w), kp=.03 * math.cos(2 * w - .7))
    if aksi == "lari": C = 640; p = jarak / C; a, b = _siklus(p, C, .30, 130), _siklus(p + .5, C, .30, 130); w = 2 * math.pi * p; return _pose(ht=.90 + .05 * math.cos(2 * w + 2.2), cd=.24, kx1=a[0], ky1=a[1], kx2=b[0], ky2=b[1], l1=-.95 * math.cos(w), s1=1.45, l2=.95 * math.cos(w), s2=1.45, kp=-.10, y=-26 * max(0, math.sin(2 * w - .5)))
    if aksi == "lompat":
        a, u, b = halus(rentang(tl, 0, .28)), rentang(tl, .28, .98), rentang(tl, .98, 1.30); y = -300 * 4 * u * (1 - u); jg = a * (1 - rentang(tl, .26, .34)) + .8 * math.sin(math.pi * b); ud = 1 if 0 < u < 1 else 0
        return _pose(ht=.985 - .30 * jg, cd=.22 * jg, y=y, kx1=26 + 18 * ud, kx2=-26 - 18 * ud, ky1=-70 * ud * u * (1 - u) * 4, ky2=-40 * ud * u * (1 - u) * 4, l1=campur(-.9 * jg, 2.25, ud * math.sin(math.pi * u) ** .5), l2=-campur(.9 * jg, 2.2, ud * math.sin(math.pi * u) ** .5), rg=1 + .10 * ud * (1 - 2 * abs(u - .5)) - .08 * math.sin(math.pi * b), s1=.25, s2=-.2)
    if aksi == "lambai": q = halus(rentang(tl, 0, .35)); return _pose(l1=2.05 * q, s1=(.30 + .42 * math.sin(tl * 9)) * q, kp=.07 * q, ht=.985 + .004 * nf)
    if aksi == "tunjuk": q = keluar(rentang(tl, .12, .45)) - .22 * math.sin(math.pi * rentang(tl, 0, .2)); return _pose(l1=1.52 * q, s1=.05, cd=.06 * q, kp=.05 * q, ht=.985 + .004 * nf)
    if aksi == "bicara": g = math.sin(tl * 2.3 + sd) + .5 * math.sin(tl * 3.9 + 2 * sd); return _pose(l1=.42 + .24 * g, s1=1.15 + .28 * math.sin(tl * 2.9 + 1), l2=-.10 - .06 * g, s2=.3, kp=.05 * math.sin(tl * 1.7 + sd), cd=.02 * g, ht=.985 + .004 * nf)
    if aksi == "duduk": q = halus(rentang(tl, 0, .6)); return _pose(ht=campur(.985, .52, q), cd=.10 * math.sin(math.pi * q), kx1=campur(26, 150, q), kx2=campur(-26, 118, q), l1=.55 * q, s1=.75 * q, l2=.42 * q, s2=.8 * q, kp=.02 * nf)
    if aksi == "jatuh": q = masuk(rentang(tl, .15, .65), 2); b = .06 * math.sin(rentang(tl, .65, 1.1) * math.pi); return _pose(pt=-(1.52 * q) + b, l1=1.9 * q, l2=-1.3 * q, kx1=60, kx2=0, ky1=-30 * q, ht=.97, cd=-.12 * math.sin(math.pi * rentang(tl, 0, .4)))
    if aksi == "sorak": h = abs(math.sin(tl * 6.2)); return _pose(y=-46 * h, ht=.985 - .05 * (1 - h), l1=2.25 + .15 * math.sin(tl * 12), l2=-2.25 + .15 * math.sin(tl * 12), s1=.30, s2=-.30, rg=1 + .03 * h)
    if aksi == "pikir": q = halus(rentang(tl, 0, .5)); return _pose(l1=.62 * q, s1=2.25 * q, l2=.45 * q, s2=1.2 * q, kp=(.10 + .02 * nf) * q, ht=.985 + .004 * nf)
    if aksi == "angkat": q = halus(rentang(tl, .5, 1.3)); j = math.sin(math.pi * rentang(tl, 0, 1.2)); return _pose(ht=.985 - .30 * j, cd=.45 * j, l1=campur(.9, 1.35, q), l2=campur(.85, 1.30, q), s1=.25 + .4 * q, s2=.25 + .4 * q)
    return _pose(ht=.985 + .005 * nf, l1=.10 + .02 * nf, l2=-.10 - .02 * nf, kp=.02 * math.sin(t * .7 + sd), cd=.008 * math.sin(t * .5 + sd))
LAJU = dict(jalan=300.0, lari=840.0)


def keadaan(k, o, t, sd):
    """susun aksi berurutan -> (x, pose tercampur, arah, aksi)"""
    x = o.get("x", .5) * k.W; h = o.get("hadap", 1); L = o.get("aksi", "diam"); L = [dict(buat=L, ke=o.get("ke"))] if isinstance(L, str) else L; P = None; sebelum = None; s_ = o.get("skala", 1.0)
    for i, a in enumerate(L):
        m = a.get("mulai", 0)
        if t < m: break
        n = L[i + 1].get("mulai", 1e9) if i + 1 < len(L) else 1e9; tl = min(t, n) - m; j = 0.0; x0 = x
        if a["buat"] in LAJU:
            tuju = a["ke"] * k.W if a.get("ke") is not None else x0 + h * 9e4; jr = abs(tuju - x0); h = 1 if tuju >= x0 else -1; v = LAJU[a["buat"]] * a.get("laju", 1) * s_; ta = .35; j = v * (tl - ta / 2 if tl > ta else tl * tl / (2 * ta)); sisa = jr - j; j = jr if sisa <= 0 else j; x = x0 + h * j
            if sisa <= 0 and t >= m: P0 = pose(a["buat"], tl, jr / s_, t, sd); lewat = tl - (jr / v + ta / 2); q = halus(rentang(lewat, 0, .25)); D = pose("diam", lewat, 0, t, sd); C = {z: campur(P0[z], D[z], q) for z in D}
            else: C = pose(a["buat"], tl, j / s_, t, sd)
        else: C = pose(a["buat"], tl, 0, t, sd)
        h = a.get("hadap", h)
        if P is not None: q = halus(rentang(t - m, 0, .22)); C = {z: campur(P[z], C[z], q) for z in C}
        P = C if t >= n else P; akhir = C; sebelum = a
        if t < n: return x, C, h, a
        P = C
    return x, (P or pose("diam", 0, 0, t, sd)), h, sebelum or dict(buat="diam")


def _dua(a, b, l1, l2, arah):
    """IK dua tulang"""
    dx, dy = b[0] - a[0], b[1] - a[1]; d = min(math.hypot(dx, dy), l1 + l2 - .5); d = max(d, abs(l1 - l2) + 1); h = math.atan2(dy, dx); c = math.acos(jepit((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); m = (a[0] + l1 * math.cos(h - c * arah), a[1] + l1 * math.sin(h - c * arah)); return m, (a[0] + d * math.cos(h), a[1] + d * math.sin(h))


def tokoh(k, p, o, t, sd, tanah):
    x, P, h, a = keadaan(k, o, t, sd); R = {**dict(kulit="#f0b98d", rambut="#3a2418", baju="#e4572e", celana="#2f4a6d", sepatu="#2a2430", model="pendek"), **o.get("rupa", {})}; s_ = o.get("skala", 1.0); em = o.get("emosi", "biasa"); em = a.get("emosi", em); y = tanah + o.get("y", 0) * k.H
    if p.g != "wayang": k.c.save(); k.c.translate(x, y + 6); q = 1 + P["y"] / 700; k.c.scale(1, .2); k.bulat(0, 0, 115 * s_ * q, k.cat("#000000", .26 * q, kabur=14)); k.c.restore()
    tb = 34 if p.g != "datar" else 40
    with k.di(x, y + P["y"] * s_, skala=s_, putar=math.degrees(P["pt"]) * h):
        if a["buat"] == "duduk" and p.g != "wayang":          # selalu ada tempat duduknya
            z = tanah * 0; [p.bentuk(k.jalur([(b, -128), (b + 16, -128), (b + 16, z + 14), (b, z + 14)], True), "#7a5238", sel=False) for b in (-62, 46)]; p.bentuk(k.jalur([(-78, -150), (78, -150), (78, -122), (-78, -122)], True), "#a9714a")
        k.c.scale(h / math.sqrt(P["rg"]), P["rg"]); H = (0.0, -KAKI * P["ht"] - 13); up = (math.sin(P["cd"]), -math.cos(P["cd"])); B = (H[0] + up[0] * BADAN, H[1] + up[1] * BADAN); nafas = 1 + .012 * math.sin(t * 1.9 + sd)
        def kaki(kx, ky, dx, w):
            m, e = _dua((H[0] + dx, H[1]), (kx, ky - 16), KAKI / 2, KAKI / 2, 1); p.garis(k.jalur([(H[0] + dx, H[1]), m, e]), w, tb + 4); p.bentuk(k.jalur([(e[0] - 24, e[1] + 16), (e[0] - 22, e[1] - 12), (e[0] + 16, e[1] - 12), (e[0] + 50, e[1] + 6), (e[0] + 50, e[1] + 16)], True), R["sepatu"], sel=False); return [m]
        def lengan(l, s, dx, w):
            A = (B[0] + dx, B[1] + 26); m = (A[0] + 98 * math.sin(l), A[1] + 98 * math.cos(l)); e = (m[0] + 92 * math.sin(l + s), m[1] + 92 * math.cos(l + s)); p.garis(k.jalur([A, m, e]), w, tb - 4); p.bentuk(k.jalur([(e[0] + 21 * math.cos(q), e[1] + 21 * math.sin(q)) for q in np.linspace(0, 6.283, 13)[:-1]], True, True), R["kulit"], sel=False); return [A, m]
        gl = lambda w: aduk(w, "#1a1030", .22) if p.g != "wayang" else w; J = lengan(P["l2"], P["s2"], -12, gl(R["baju"])); J += kaki(P["kx2"], P["ky2"], -14, gl(R["celana"])); J += kaki(P["kx1"], P["ky1"], 14, R["celana"])
        n = (-up[1], up[0]); w1, w2 = 52, 62 * nafas; T = [(H[0] - n[0] * w1, H[1] - n[1] * w1 + 16), (H[0] - n[0] * (w1 - 4) + up[0] * 90, H[1] - n[1] * (w1 - 4) + up[1] * 90), (B[0] - n[0] * w2, B[1] - n[1] * w2 + 14), (B[0] - n[0] * 26, B[1] - n[1] * 26 - 12), (B[0] + n[0] * 26, B[1] + n[1] * 26 - 12), (B[0] + n[0] * w2, B[1] + n[1] * w2 + 14), (H[0] + n[0] * (w1 - 4) + up[0] * 90, H[1] + n[1] * (w1 - 4) + up[1] * 90), (H[0] + n[0] * w1, H[1] + n[1] * w1 + 16)]
        p.garis(k.jalur([B, (B[0] + up[0] * 34, B[1] + up[1] * 34)]), R["kulit"], 30); p.bentuk(k.jalur(T, True, True), R["baju"])
        with k.di(B[0] + up[0] * 24, B[1] + up[1] * 24, putar=math.degrees(P["kp"] + P["cd"] * .5)): _kepala(k, p, R, em, t, sd, _buka(o, a, t, sd))
        J += lengan(P["l1"], P["s1"], 12, R["baju"])
        if p.g == "potong": [(k.bulat(*q, 6, k.cat("#c9a24a")), k.bulat(*q, 6, k.cat("#5b4310", garis=2))) for q in J + [H, B]]
        if p.g == "wayang": [k.gambar(k.jalur([q, (q[0] + dx, 620)]), k.cat("#2a160a", garis=5)) for q, dx in ((B, -10), (J[-1], 120), (J[1], -120))]


def _buka(o, a, t, sd):
    """bukaan mulut 0..1: dari selubung suara (`amplop`, `amplop_fps`) atau tiruan suku kata saat aksi bicara"""
    if o.get("amplop") is not None: A = o["amplop"]; i = t * o.get("amplop_fps", 30); j = int(i); return float(campur(A[min(j, len(A) - 1)], A[min(j + 1, len(A) - 1)], i - j))
    if a["buat"] == "bicara" or a.get("bicara"): q = t * 5.2 + sd; n = math.floor(q); return math.sin(math.pi * (q - n)) * (.25 + .75 * acak(n, sd)) * (acak(n // 5, sd, 3) > .15 or n % 5 < 3)
    return 0.0


def _kepala(k, p, R, em, t, sd, buka):
    r = 84; g = p.g; an = g == "anime"; cy = -r; bul = lambda x, y, a, b, n=22: k.jalur([(x + a * math.cos(q), y + b * math.sin(q)) for q in np.linspace(0, 6.283, n)[:-1]], True, True); gy = 7 * math.sin(t * 2.1 + sd); m = R["model"]
    if m in ("panjang", "ikat"): p.bentuk(k.jalur([(-r * .8, cy - 40), (-r * 1.15, cy + 40), (-r * 1.05 - gy, cy + (190 if m == "panjang" else 70)), (-r * .3 - gy * .6, cy + (200 if m == "panjang" else 60)), (r * .3, cy + 60), (r * .4, cy - 50)], True, True), aduk(R["rambut"], "#000000", .15))
    muka = k.jalur([(-r * .92, cy - 20), (-r * .86, cy + 34), (-r * .30, cy + r * 1.02), (r * .30, cy + r * 1.06), (r * .84, cy + 30), (r * .94, cy - 20), (r * .5, cy - r), (-r * .5, cy - r)], True, True) if an else bul(0, cy, r * (1.0 if g != "datar" else .92), r * 1.04)
    p.bentuk(muka, R["kulit"], sel=not an)
    if g == "wayang": k.gambar(k.jalur([(r * .7, cy - 20), (r * 1.45, cy + 14), (r * .7, cy + 34)], True), k.cat("#120a06")); k.bulat(r * .35, cy - 8, 9, k.cat("#f3a94a")); p.bentuk(k.jalur([(-r, cy - 10), (-r * 1.3, cy - 90), (-r * .5, cy - 80), (-r * .2, cy - 170), (r * .2, cy - 84), (r * .8, cy - 90), (r * .8, cy - 30)], True, True), "#120a06"); return
    q = (t + sd * 1.7) % (3.1 + (sd % 3) * .7); kd = 1 - math.sin(math.pi * jepit(q / .16)) if q < .16 else 1; kd *= dict(sedih=.72, marah=.78, malu=.6, kaget=1.25, takut=1.2, yakin=.8).get(em, 1); X = (r * .04, r * .62); ey = cy - 2; T = p.tinta if p.lebar else "#26202c"
    for i, ex in enumerate(X):
        if g == "datar" or (em == "senang" and not an and g != "potong" and (t + sd) % 4.6 < 1.7): 
            if em == "senang": k.gambar(k.jalur([(ex - 13, ey + 4), (ex, ey - 10), (ex + 13, ey + 4)], lembut=True), k.cat(T, garis=7))
            else: k.kotak(ex - 7, ey - 12 * kd, 14, max(4, 24 * kd), k.cat(T), 7)
        elif an:
            w, hh = 21, 33 * kd; q_ = bul(ex, ey + 4, w, max(3, hh)); k.gambar(q_, k.cat("#ffffff")); k.c.save(); k.c.clipPath(q_, True); px = 3; k.bulat(ex + px, ey + 8, 19, k.cat(R.get("mata", "#2f6fb5"))); k.bulat(ex + px, ey + 16, 15, k.cat("#ffffff", .25, kabur=4)); k.bulat(ex + px, ey + 7, 9, k.cat("#14101c")); k.bulat(ex + px - 6, ey - 3, 6.5, k.cat("#ffffff")); k.bulat(ex + px + 6, ey + 15, 3.2, k.cat("#ffffff")); k.c.restore(); k.gambar(k.jalur([(ex - w - 3, ey + 4 - hh * .55), (ex - 4, ey + 2 - hh), (ex + w + 4, ey + 4 - hh * .6)], lembut=True), k.cat(T, garis=8))
        else: q_ = bul(ex, ey, 19, max(2.5, 25 * kd)); k.gambar(q_, k.cat("#ffffff")); k.gambar(q_, k.cat(T, garis=4)); k.c.save(); k.c.clipPath(q_, True); k.bulat(ex + 5 + 2 * math.sin(t * .6 + sd), ey + 2, 10 if em != "kaget" else 6, k.cat(T)); k.c.restore()
        mi, yy = dict(marah=(13, 6), sedih=(-11, 0), kaget=(0, -16), takut=(-10, -8), bingung=(12 if i else -6, -8 if i else 0), yakin=(6, 2), malu=(-8, 0)).get(em, (0, -3)); ay = ey - 40 + yy; s_ = 1 if i == 0 else -1; k.gambar(k.jalur([(ex - 17, ay - mi * s_), (ex, ay - 4), (ex + 17, ay + mi * s_)], lembut=True), k.cat(R["rambut"] if not an else T, garis=8 if not an else 5))
    if not an and g != "datar": k.gambar(k.jalur([(r * .36, cy + 8), (r * .50, cy + 26), (r * .34, cy + 28)], lembut=True), k.cat(T, .75, garis=5))
    mx, my = r * .33, cy + r * .58; b = max(buka, .45 if em == "kaget" else 0)
    if b > .06:
        w = 25 - 6 * b; q_ = bul(mx, my, w, 4 + 23 * b); k.gambar(q_, k.cat("#6d1f2a")); k.c.save(); k.c.clipPath(q_, True); k.bulat(mx, my + 20 * b + 6, 15, k.cat("#e0716f")); k.kotak(mx - 30, my - 27 * b - 4, 60, 9, k.cat("#ffffff")) if b > .3 else None; k.c.restore(); k.gambar(q_, k.cat(T, garis=4.5))
    else: c = dict(senang=14, sedih=-12, marah=-7, takut=-8, malu=5, yakin=8, bingung=-3).get(em, 4); k.gambar(k.jalur([(mx - 23, my - c * .4), (mx, my + c * .7), (mx + 23, my - c * .4 - (5 if em == "yakin" else 0))], lembut=True), k.cat(T, garis=6 if not an else 4))
    if em in ("malu", "senang"): [k.bulat(ex, cy + 34, 15, k.cat("#ff6b6b", .32, kabur=6)) for ex in (r * -.12, r * .78)]
    if em == "takut": k.gambar(k.jalur([(-r * .5, cy - 30), (-r * .60, cy - 4), (-r * .5, cy + 6), (-r * .40, cy - 4)], True, True), k.cat("#8fd3f2"))
    w = R["rambut"]
    if m == "botak": return
    if an: P = [(-r * 1.02, cy + 26 + gy * .4), (-r * 1.10, cy - 40), (-r * .9, cy - r * 1.0), (-r * .4, cy - r * 1.32), (r * .1, cy - r * 1.22), (r * .62, cy - r * 1.18), (r * 1.02, cy - r * .55), (r * 1.02, cy - 4 + gy * .5), (r * .82, cy - 34), (r * .70, cy - 8 + gy * .5), (r * .52, cy - 44), (r * .30, cy - 6 + gy * .4), (r * .14, cy - 46), (-r * .12, cy - 2 + gy * .4), (-r * .26, cy - 40), (-r * .55, cy + 10 + gy * .3), (-r * .72, cy - 14)]; p.bentuk(k.jalur(P, True), w); k.gambar(k.jalur([(-r * .6, cy - r * .74), (0, cy - r * .92), (r * .6, cy - r * .70)], lembut=True), k.cat("#ffffff", .35, garis=9))
    elif m == "keriting": [p.bentuk(bul(r * .86 * math.cos(q), cy - 26 + r * .80 * math.sin(q), 34, 32), w, sel=False) for q in np.linspace(3.0, 6.5, 8)]; k.gambar(bul(0, cy - 48, r * .72, 34), k.cat(w))
    elif m == "jilbab": q_ = k.jalur([(-r * 1.12, cy + 10), (-r * .9, cy - r * .92), (0, cy - r * 1.24), (r * .95, cy - r * .86), (r * 1.10, cy + 10), (r * .92, cy + r * 1.2), (0, cy + r * 1.7), (-r * 1.0, cy + r * 1.25)], True, True); l = bul(r * .22, cy + 6, r * .74, r * .84); q_.addPath(l); q_.setFillType(skia.PathFillType.kEvenOdd); p.bentuk(q_, w)
    else: p.bentuk(k.jalur([(-r * 1.0, cy + 14), (-r * 1.10, cy - 36), (-r * .72, cy - r * 1.08), (r * .10, cy - r * 1.30 - gy * .3), (r * .86, cy - r * .98), (r * 1.03, cy - 30), (r * .74, cy - 50), (r * .20, cy - 60), (-r * .30, cy - 46), (-r * .66, cy - 30), (-r * .74, cy + 12)], True, True), w)


# ================================================================ hewan & benda
def _jalan_x(k, o, t): x0 = o.get("x", 0) * k.W; x1 = o.get("ke", o.get("x", 0)) * k.W; m = o.get("mulai", 0); v = o.get("laju", 1.0) * o.get("_v", 260); L = abs(x1 - x0); s_ = min(L, max(0, t - m) * v); return x0 + math.copysign(s_, x1 - x0), (1 if x1 >= x0 else -1), s_, 0 < s_ < L
def benda(k, p, o, t, sd, tanah):
    n = o["benda"]; w = o.get("warna"); s_ = o.get("skala", 1.0)
    if n == "kucing":
        x, h, s, ger = _jalan_x(k, {**o, "_v": 230}, t); w = w or "#e08a3c"; C = 170
        with k.di(x, tanah + o.get("y", 0) * k.H, skala=s_):
            k.c.scale(h, 1); b = 4 * math.sin(4 * math.pi * s / C) if ger else 2 * math.sin(t * 2); gl = aduk(w, "#1a1030", .22)
            for i, (bx, ph) in enumerate(((-70, .25), (62, .75), (-52, .75), (80, .25))): f = _siklus(s / C + ph, C, .55, 26) if ger else (0, 0); m, e = _dua((bx, -78 + b), (bx + f[0] * .5, f[1] - 8), 40, 40, 1 if i % 2 else -1); p.garis(k.jalur([(bx, -78 + b), m, e]), gl if i < 2 else w, 24)
            p.garis(k.jalur([(-88, -100 + b), (-140, -130), (-150 + 22 * math.sin(t * 2.4), -190), (-120 + 34 * math.sin(t * 2.4 - .6), -226)], lembut=True), w, 20); p.bentuk(k.jalur([(-104, -96 + b), (-70, -134 + b), (20, -128 + b), (96, -138 + b), (106, -92 + b), (60, -62 + b), (-70, -60 + b)], True, True), w)
            with k.di(118, -158 + b, putar=4 * math.sin(t * 1.3)): [p.bentuk(k.jalur([(a - 20, -34), (a, -80), (a + 22, -30)], True), w) for a in (-24, 26)]; p.bentuk(k.jalur([(54 * math.cos(q), 46 * math.sin(q)) for q in np.linspace(0, 6.283, 18)[:-1]], True, True), w); kd = 0 if (t + sd) % 3.4 < .14 else 1; [k.bulat(a, -6, 7 * kd + 1.5, k.cat("#1d1822" if p.g != "wayang" else "#f3a94a")) for a in (0, 32)]; k.gambar(k.jalur([(8, 14), (17, 20), (26, 14)], lembut=True), k.cat("#1d1822", garis=4)); k.bulat(18, 8, 5, k.cat("#e0716f"))
    elif n == "burung":
        x, h, s, ger = _jalan_x(k, {**o, "_v": 330}, t); f = math.sin(t * 9 + sd); w = w or "#3b6ea5"; ly = (o.get("y", .3)) * k.H - 16 * f + 40 * math.sin(t * .9 + sd)
        with k.di(x, ly, skala=s_ * .8, putar=-6): k.c.scale(h, 1); S_ = lambda z: k.jalur([(-10, -4), (-34 - 40 * z, -110 * f), (-86, -150 * f - 14 * math.sin(t * 9 + sd - .9)), (-70, -60 * f), (-30, 8)], True, True); p.bentuk(S_(1), aduk(w, "#000000", .2)); p.bentuk(k.jalur([(-120, 2), (-60, -20), (10, -30), (60, -14), (52, 12), (-10, 26), (-70, 14)], True, True), w); p.bentuk(k.jalur([(56, -12), (92, -2), (56, 8)], True), "#f0a030"); k.bulat(38, -10, 5, k.cat("#ffffff")); p.bentuk(S_(0), w)
    elif n == "ikan":
        x, h, s, ger = _jalan_x(k, {**o, "_v": 150}, t); w = w or "#ff8c42"; ek = math.sin(t * 6 + sd)
        with k.di(x, o.get("y", .5) * k.H + 24 * math.sin(t * .8 + sd), skala=s_): k.c.scale(h, 1); p.bentuk(k.jalur([(-70, 0), (-126, -44 + 14 * ek), (-108 - 14 * ek, 0), (-126, 44 + 14 * ek)], True, True), aduk(w, "#ffffff", .25)); p.bentuk(k.jalur([(82, 0), (40, -44), (-30, -38 + 4 * ek), (-80, 0), (-30, 38 + 4 * ek), (40, 44)], True, True), w); p.bentuk(k.jalur([(6, 10), (-24, 34 + 8 * ek), (-30, 8)], True, True), aduk(w, "#ffffff", .25)); k.bulat(46, -10, 11, k.cat("#ffffff")); k.bulat(49, -10, 6, k.cat("#1d1822"))
    elif n in ("mobil", "kapal", "pesawat", "roket"):
        x, h, s, ger = _jalan_x(k, {**o, "_v": dict(mobil=520, kapal=120, pesawat=420, roket=0)[n]}, t); w = w or dict(mobil="#d9423a", kapal="#a5402d", pesawat="#e8edf2", roket="#eef1f5")[n]
        if n == "mobil":
            b = 2.5 * math.sin(t * 13) * ger
            with k.di(x, tanah + o.get("y", .04) * k.H, skala=s_):
                k.c.scale(h, 1); p.bentuk(k.jalur([(-230, -56 + b), (-222, -128 + b), (-150, -140 + b), (-96, -212 + b), (62, -214 + b), (128, -142 + b), (222, -122 + b), (236, -56 + b)], True), w); p.bentuk(k.jalur([(-120, -142 + b), (-82, -196 + b), (-18, -197 + b), (-18, -142 + b)], True), "#bfe3f2"); p.bentuk(k.jalur([(0, -142 + b), (0, -197 + b), (54, -198 + b), (100, -142 + b)], True), "#bfe3f2"); k.bulat(46, -166 + b, 20, k.cat("#f0b98d")); k.bulat(228, -100 + b, 12, k.cat("#ffe58a"))          # ada pengemudi
                for wx in (-140, 142):
                    p.bentuk(k.jalur([(wx + 52 * math.cos(q), -52 + 52 * math.sin(q)) for q in np.linspace(0, 6.283, 24)[:-1]], True, True), "#25222a", sel=False); k.bulat(wx, -52, 26, k.cat("#c9ced6")); [k.gambar(k.jalur([(wx, -52), (wx + 25 * math.cos(s / (52 * s_) + q), -52 + 25 * math.sin(s / (52 * s_) + q))]), k.cat("#6b7078", garis=6)) for q in np.arange(5) * 1.2566]
        elif n == "kapal":
            with k.di(x, o.get("y", .62) * k.H + 14 * math.sin(t * .9), skala=s_, putar=2.6 * math.sin(t * .9 + .8)): k.c.scale(h, 1); [p.bentuk(k.jalur([(a, -70), (a, -70 - 76 * (1 + i % 2)), (a + 84, -70 - 76 * (1 + i % 2)), (a + 84, -70)], True), ("#3c7a9c", "#d9a441", "#7d8f4e")[i % 3]) for i, a in enumerate((-150, -62, 26, 114))]; p.bentuk(k.jalur([(-300, -70), (-300, -250), (-190, -250), (-180, -70)], True), "#eef1f5"); [k.bulat(-272 + 40 * i, -206, 11, k.cat("#ffd98a")) for i in range(2)]; p.bentuk(k.jalur([(-330, -80), (330, -80), (270, 40), (-290, 40)], True), w); k.kotak(-316, 4, 590, 10, k.cat("#ffffff", .6))
        else:
            if n == "roket": u = max(0, t - o.get("mulai", .8)); ny = -.5 * 260 * u * u; x = o.get("x", .5) * k.W; Y = tanah + ny; goy = 2 * math.sin(t * 40) * (t < o.get("mulai", .8) + 1)
            with k.di(x + (goy if n == "roket" else 0), Y if n == "roket" else o.get("y", .28) * k.H + 10 * math.sin(t), skala=s_, putar=0 if n == "roket" else -3 * h):
                if n == "roket":
                    if t > o.get("mulai", .8) - .5: k.c.save(); k.c.rotate(180); efek(k, p, "api", t, 0, 0, 1.2); k.c.restore()
                    [p.bentuk(k.jalur([(a * 60, -90), (a * 126, 10), (a * 54, -8)], True), "#d9423a") for a in (-1, 1)]; p.bentuk(k.jalur([(-62, 0), (-74, -200), (-40, -360), (0, -430), (40, -360), (74, -200), (62, 0)], True, True), w); k.bulat(0, -250, 32, k.cat("#4c5a70")); k.bulat(0, -250, 24, k.cat("#9fdcf5"))
                else: k.c.scale(h, 1); p.bentuk(k.jalur([(-300, -20), (-260, -120), (-216, -120), (-180, -34)], True), "#3b6ea5"); p.bentuk(k.jalur([(-310, -20), (-240, -46), (180, -50), (282, -14), (240, 28), (-200, 28)], True, True), w); [k.bulat(-150 + 40 * i, -14, 8, k.cat("#4c6a86")) for i in range(9)]; p.bentuk(k.jalur([(20, 6), (-110, 128), (-60, 128), (100, 8)], True), "#3b6ea5")


# ================================================================ adegan
CONTOH = dict(
    kartun=dict(gaya="kartun", latar="desa", waktu="siang", tokoh=[dict(x=.10, aksi=[dict(buat="jalan", ke=.42), dict(mulai=2.6, buat="lambai", emosi="senang")], rupa=dict(baju="#ff7a3d"), skala=.92), dict(x=.80, hadap=-1, emosi="senang", aksi=[dict(buat="diam"), dict(mulai=1.6, buat="lompat"), dict(mulai=3.0, buat="bicara")], rupa=dict(baju="#3aa17e", rambut="#111018", model="ikat", kulit="#c98a5e"), skala=.86)], benda=[dict(benda="kucing", x=-.2, ke=1.2, skala=.7, y=.07)], kamera=dict(dari=[.42, .52, 1.0], ke=[.55, .5, 1.12])),
    anime=dict(gaya="anime", latar="kota", waktu="sore", tokoh=[dict(x=.12, aksi=[dict(buat="lari", ke=.50), dict(mulai=1.9, buat="tunjuk", emosi="marah", bicara=True)], emosi="yakin", rupa=dict(baju="#27344f", rambut="#1f3b73", celana="#1b1b26"), skala=1.0)], kamera=dict(dari=[.40, .5, 1.0], ke=[.52, .42, 1.45]), efek=[dict(nama="kaget", mulai=2.0, x=.52, y=.30)]),
    datar=dict(gaya="datar", latar="kantor", waktu="siang", tokoh=[dict(x=.28, aksi="bicara", rupa=dict(baju="#2fd0a5", rambut="#33261e"), emosi="senang"), dict(x=.74, hadap=-1, aksi="pikir", emosi="bingung", rupa=dict(baju="#ffb23e", rambut="#6d4a8c", model="jilbab"))]),
    potong=dict(gaya="potong", latar="hutan", waktu="pagi", tokoh=[dict(x=.1, aksi=[dict(buat="jalan", ke=.45), dict(mulai=2.8, buat="sorak", emosi="senang")], rupa=dict(baju="#c8553d", celana="#588b8b"), skala=.95)], benda=[dict(benda="burung", x=1.2, ke=-.2, y=.25, warna="#f28f3b")]),
    wayang=dict(gaya="wayang", latar="layar", tokoh=[dict(x=.30, aksi=[dict(buat="bicara"), dict(mulai=2.4, buat="tunjuk")]), dict(x=.72, hadap=-1, aksi=[dict(buat="diam"), dict(mulai=2.6, buat="angkat")])]),
    tangan=dict(gaya="tangan", latar="pantai", waktu="pagi", tokoh=[dict(x=.15, aksi=[dict(buat="lari", ke=.55), dict(mulai=1.6, buat="lompat", emosi="senang"), dict(mulai=3.1, buat="sorak", emosi="senang")], rupa=dict(baju="#5b8def"))]),
)
def adegan(k, t, d, isi, fps=30):
    g = isi.get("gaya", "kartun"); q = isi.get("tahan", GAYA[g][1]); tk = math.floor(t * fps / q + 1e-6) * q / fps; p = Pena(k, g, tk, fps); K = isi.get("kamera") or dict(dari=[.5, .5, 1.0], ke=[.5, .49, 1.05]); u = bolak(t / max(d, .1), 2); a, b = K["dari"], K.get("ke", K["dari"]); cx, cy, z = (campur(a[i], b[i], u) for i in range(3)); gu = K.get("guncang", 0) * max(0, 1 - abs(t - K.get("guncang_di", 0) - .25) / .25) if K.get("guncang") else 0
    T = k.H * .80
    with k.di(k.W / 2 + gu * 14 * math.sin(t * 61), k.H / 2 + gu * 12 * math.cos(t * 53), skala=z), k.di(-k.W / 2, -cy * k.H):
        if g == "wayang":
            k.c.drawPaint(k.cat("#f0a03c", gradasi=((k.W * .5, k.H * .40), k.H * .62, ["#ffd58a", "#e88a2a", "#5a2208"]))); k.kotak(-200, T + 10, k.W + 400, k.H, k.cat("#1c0d05")); [k.gambar(k.jalur([(s_ + k.W * .5 + s_ * .05 * math.sin(t * .8), T - 40), (s_ * .55 + k.W * .5, T - 430), (s_ * .1 + k.W * .5, T - 660), (s_ * .85 + k.W * .5, T - 420)], True, True), k.cat("#2a1206", .85)) for s_ in (-k.W * .54, k.W * .54)]; lt = None
        else: lt = Latar(k, isi, tk if g in ("potong", "tangan") else t, cx, p); lt.gambar()
        with k.di(-(cx - .5) * k.W, 0):
            for i, o in enumerate(isi.get("benda", [])):
                if not o.get("depan", o.get("y", 0) > .055 and o["benda"] in ("kucing", "mobil")): benda(k, p, o, tk, i * 1.7, T)
            for i, o in enumerate(isi.get("tokoh", [])): tokoh(k, p, o, tk, i * 2.3 + 1, T + 60)
            for i, o in enumerate(isi.get("benda", [])):
                if o.get("depan", o.get("y", 0) > .055 and o["benda"] in ("kucing", "mobil")): benda(k, p, o, tk, i * 1.7, T)
            for e in isi.get("efek", []): efek(k, p, e["nama"], tk - e.get("mulai", 0), e.get("x", .5) * k.W, e.get("y", .5) * k.H, e.get("skala", 1))
        if lt: lt.cuaca_depan()
    if lt and lt.w[3]: k.c.drawPaint(k.cat(lt.w[4], lt.w[3] * .30, campuran="Multiply"))
    if g in ("potong", "tangan"): _kertas(k, .16 if g == "potong" else .22)
    if g == "anime" and isi.get("garis_laju"): [k.gambar(k.jalur([(k.W / 2 + 460 * math.cos(q), k.H / 2 + 620 * math.sin(q)), (k.W / 2 + 1500 * math.cos(q + .012), k.H / 2 + 1500 * math.sin(q + .012)), (k.W / 2 + 1500 * math.cos(q - .012), k.H / 2 + 1500 * math.sin(q - .012))], True), k.cat("#ffffff", .75)) for q in [acak(i, int(tk * 12)) * 6.283 for i in range(46)]]


def _kertas(k, a):
    c = k.cat("#ffffff"); c.setShader(skia.PerlinNoiseShader.MakeFractalNoise(.045, .05, 3, 4)); c.setAlphaf(a); c.setBlendMode(skia.BlendMode.kSoftLight); k.c.drawPaint(c)


def gambar(W, H, t, d, isi, fps=30):
    k = Kanvas(W, H, "terang"); adegan(k, t, d, isi, fps); return k.rgb()


def periksa(isi):
    """kesalahan tulis ditolak sebelum render"""
    E = []; g = isi.get("gaya", "kartun")
    if g not in GAYA: E.append(f"gaya '{g}' tidak ada: {', '.join(GAYA)}")
    L = [n[2:] for n in dir(Latar) if n.startswith("l_")]
    if g != "wayang" and isi.get("latar", "kota") not in L: E.append(f"latar '{isi.get('latar')}' tidak ada: {', '.join(L)}")
    if isi.get("waktu", "siang") not in WAKTU: E.append(f"waktu '{isi['waktu']}' tidak ada: {', '.join(WAKTU)}")
    if isi.get("cuaca", "cerah") not in ("cerah", "hujan", "badai", "salju", "kabut"): E.append(f"cuaca '{isi['cuaca']}' tidak ada")
    for o in isi.get("tokoh", []):
        A = o.get("aksi", "diam"); A = [dict(buat=A)] if isinstance(A, str) else A; E += [f"aksi '{a['buat']}' tidak ada: {', '.join(AKSI)}" for a in A if a["buat"] not in AKSI]; E += [f"emosi '{e}' tidak ada: {', '.join(EMOSI)}" for e in [o.get("emosi", "biasa")] + [a.get("emosi", "biasa") for a in A] if e not in EMOSI]
    return E


if __name__ == "__main__":
    import argparse, cv2, yaml; ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("contoh", nargs="*", default=list(CONTOH)); ap.add_argument("--isi", help="YAML adegan, menimpa contoh pertama"); ap.add_argument("--keluar", default="animasi.jpg"); ap.add_argument("--ukuran", default="270x480"); ap.add_argument("--n", type=int, default=7); ap.add_argument("--dur", type=float, default=4.5); a = ap.parse_args(); W, H = map(int, a.ukuran.split("x")); B = []
    for n in a.contoh: q = {**CONTOH.get(n, {}), **(yaml.safe_load(a.isi) if a.isi else {})}; print(n, periksa(q) or "sah"); B.append(np.hstack([gambar(W, H, a.dur * (i + .5) / a.n, a.dur, q) for i in range(a.n)]))
    cv2.imwrite(a.keluar, np.vstack(B)[..., ::-1])
