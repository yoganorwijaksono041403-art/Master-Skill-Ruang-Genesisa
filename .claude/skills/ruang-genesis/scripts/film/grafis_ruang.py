"""GRAFIS RUANG: motion graphics cahaya yang benar-benar berada di dalam lokasi (titik dunia, meter), bukan tempelan layar.
Terhalang benda dan tokoh, melingkari tokoh (separuh di belakang, separuh di depan), memantul di lantai, ikut bergeser bersama kamera.
Di adegan: grafis_ruang: [{jenis, mulai: "awal:0", sampai: "akhir:0", pos: [x, y, z], r, warna, plat: [nama], pantul: .3, ...}]   (0, 0) = titik panggung plat.
  angka     teks bervolume dari garis dan butir cahaya: teks, r = tinggi huruf, urai: detik luruh di akhir
  jam       piringan waktu 12 bulan dengan jarum yang berlari · nadi garis detak di udara · jalur jalan cahaya di lantai menuju kaki langit
  orbit     tiga lingkar mengitari tokoh (nyala: [waktu, ..] satu per satu) · tanya tanda tanya yang naik lalu luruh
  naik      butir cahaya terangkat · gelombang riak di lantai · susun rangka yang merakit diri dari pecahan
  tanjakan  dua belas tiang cahaya (bulan) naik-turun lalu bangkit, dengan garis dan titik yang menapakinya; lambang, bukan data
Lambang pilar RUANG GENESIS:
  kata      tipografi logam 3D bertebal, berdiri di lokasi, bangkit huruf demi huruf: teks, r = tinggi huruf, warna: emas | perak | merah
  raja      bidak raja berputar yang tersusun dari bawah (strategi, kekuasaan) · timbangan dua piringan yang mencari imbang (nilai, keputusan): berat: [awal, akhir] -1..1
  benang    tali boneka dari palang kendali ke titik-titik tubuh, lalu putus (manipulasi): titik: [[x, z], ..], putus: waktu
  jaringan  simpul dan denyut pengaruh antartokoh: simpul: [[x, y, z], ..] · pasar lilin harga yang tumbuh dengan garis tren (finansial); lambang, bukan data
  topeng    wajah ganda yang terbelah (sisi tersembunyi manusia): belah: waktu
Lambang bergambar tanpa huruf (lambang.py): jampasir matahari kupu burung sayap roda gunung kompas teratai jantung dna api otak pohon
Lambang keutuhan diri (lambang_diri.py; `putus` = waktu peristiwanya): sosok tatasurya dunia serbu pulih lingkar gema
Benda berfisika (hambatan udara, angin, putaran): daun, salju, kertas (foto kenangan bergambar; isi: [JAN, ..] = halaman kalender), konfeti"""
import math
from functools import lru_cache
import cv2, numpy as np
import alam as AL, lambang as LB
EMAS = (1.0, .72, .32); BENDA = ("daun", "salju", "kertas", "konfeti")
JENIS = ("angka", "jam", "nadi", "jalur", "orbit", "tanya", "naik", "gelombang", "susun", "tanjakan", "kata", "raja", "timbangan", "benang", "jaringan", "pasar", "topeng", *LB.JENIS, *BENDA)
_e = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))


@lru_cache(maxsize=16)
def _garis_teks(teks):
    """garis tepi huruf (satuan tinggi huruf, pusat 0,0): N x 2 x 2"""
    from pathlib import Path
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[5] / "assets/fonts/Poppins-SemiBold.ttf"), 300); b = f.getbbox(teks); g = Image.new("L", (b[2] - b[0] + 20, b[3] - b[1] + 20)); ImageDraw.Draw(g).text((10 - b[0], 10 - b[1]), teks, font=f, fill=255); m = np.asarray(g); h = m.shape[0] - 20; S = []
    for c in cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
        p = c[:, 0].astype(np.float32); n = max(8, len(p) // 9); p = p[np.linspace(0, len(p), n, endpoint=False).astype(int)]; q = np.stack([(p[:, 0] - m.shape[1] / 2) / h, (m.shape[0] / 2 - p[:, 1]) / h], 1); S.append(np.stack([q, np.roll(q, -1, 0)], 1))
    return np.concatenate(S)


def _putar(P, a): c, s = math.cos(a), math.sin(a); return np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1)
def _lingkar(r, n, a0=0, a1=2 * math.pi): a = np.linspace(a0, a1, n + 1); p = np.stack([np.cos(a) * r, np.sin(a) * r], 1); return p[:-1], p[1:]
def _tegak(p, y=0): return np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], 1)
def _datar(p, z=0): return np.stack([p[:, 0], p[:, 1], np.full(len(p), z)], 1)


def _ruas(k, t, d, i):
    """-> [(A Nx3, B Nx3, terang N, tebal meter, warna)] relatif terhadap pos"""
    j = k["jenis"]; r = float(k.get("r", 1)); w = np.array(k.get("warna", EMAS), np.float32); rg = np.random.default_rng(40 + i * 13); O = []; add = lambda a, b, v, tb, c=w: O.append((np.asarray(a, float), np.asarray(b, float), np.broadcast_to(np.asarray(v, float), (len(a),)), tb, c))
    if j in ("angka", "tanya"):
        ur = float(k.get("urai", 1.4)); tx = [(k.get("teks", "2027"), 0, 0, 0, r, 0)] if j == "angka" else [("?", *rg.uniform((-1.5, .3, .9), (1.5, 2.6, 2.3)), r * rg.uniform(.6, 1.2), q * .28) for q in range(int(k.get("n", 7)))]
        for tk, x0, y0, z0, h, tn in tx:
            tt = t - tn; ms = 1.15; mu = d - ur - (tn * .5 if j == "tanya" else 0)
            if tt <= 0: continue
            a = (.16 * math.sin(tt * .55 + x0) if j == "angka" else .5 * math.sin(tt * .8 + x0 * 3)); L = _garis_teks(tk) * h; jd = _e((tt - .35) / ms) * (1 - _e((t - mu) / (ur * .55))); naik = .12 * tt if j == "tanya" else 0; org = np.array((x0, y0, z0 + naik)); m = len(L); urut = np.clip(jd * 1.5 - np.linspace(0, .5, m), 0, 1)
            for y, v in ((-.05 * h, 1.0), (.07 * h, .32)): add(_putar(_tegak(L[:, 0], y), a) + org, _putar(_tegak(L[:, 1], y), a) + org, urut * v, .012 * h)
            add(_putar(_tegak(L[::5, 0], -.05 * h), a) + org, _putar(_tegak(L[::5, 0], .07 * h), a) + org, urut[::5] * .22, .007 * h)
            P = AL._titik_teks(tk, 620 if j == "angka" else 90) * h; n = len(P); q = rg.random((n, 4))
            def let(u):
                m_ = _e((u - q[:, 0] * .55) / ms)[:, None]; s0 = np.stack([(q[:, 1] - .5) * 3.2, (q[:, 2] - .5) * 1.4, (q[:, 3] - .8) * 1.6], 1) * h; b = _tegak(P) * m_ + (s0 + _tegak(P) * .5) * (1 - m_); l = np.maximum(0, u + tn - mu - q[:, 0] * ur * .45)[:, None]; an = np.stack([.35 + .6 * np.sin(q[:, 1] * 9 + u * 1.7), .3 * np.sin(q[:, 2] * 8 + u), .55 + .8 * q[:, 3]], 1); return _putar(b, a) + an * l ** 1.6 * h * .75 + org
            v = np.clip((tt - q[:, 0] * .5) / .3, 0, 1) * np.clip(1 - (t - mu - q[:, 0] * ur * .45) / (ur * .55), 0, 1) * (.6 + .4 * np.sin(t * 3 + q[:, 1] * 20)); add(let(tt), let(tt - .045), v * .8, .016 * h)
        return O
    if j in LB.JENIS:          # lambang bergambar: garis setebal dan sewarna digabung supaya cepat digambar
        K_ = {}
        def tb_(a, b, v, tb, c): K_.setdefault((round(float(tb), 4), tuple(np.round(c, 2))), []).append((np.asarray(a, float), np.asarray(b, float), np.broadcast_to(np.asarray(v, float), (len(a),))))
        LB.ruas(j, k, t, d, r, w, rg, tb_); return [(*(np.concatenate([q[e] for q in Q]) for e in range(3)), tb, np.array(c, np.float32)) for (tb, c), Q in K_.items()]
    ms = _e(t / .8) * _e((d - t) / .7)
    if j == "jam":
        for q, v, tb in ((1, 1, .010), (.93, .3, .005), (.55, .35, .005)): a, b = _lingkar(r * q, 96); u = np.clip(ms * 1.6 - np.linspace(0, .6, 96), 0, 1); add(_tegak(a), _tegak(b), v * u, tb * r)
        a = np.arange(60) / 60 * 2 * math.pi; s = np.where(np.arange(60) % 5 == 0, .80, .88); p = np.stack([np.sin(a), np.cos(a)], 1); lw = (t / max(d, .1)) * 60; add(_tegak(p * s[:, None] * r), _tegak(p * .92 * r), ms * np.where(np.arange(60) <= lw, 1, .22), .012 * r)
        for lj, pj, tb in ((1.0, .78, .014), (1 / 12, .48, .022)): g = t / max(d, .1) * 2 * math.pi * (12 if lj == 1 else 1) * .999; e = np.array([[math.sin(g), math.cos(g)]]) * r; add(_tegak(e * -.08), _tegak(e * pj), ms, tb * r)
        for q in range(14): g = (t - q * .012) / max(d, .1) * 2 * math.pi * 12; e = np.array([[math.sin(g), math.cos(g)]]) * r; add(_tegak(e * .5), _tegak(e * .78), ms * .30 * (1 - q / 14), .02 * r)
    elif j == "nadi":
        n = 260; x = np.linspace(-1, 1, n) * float(k.get("lebar", 2.4)); fase = (x * .55 - t * float(k.get("laju", .85))) % 1.0; h = lambda c, s, a_: a_ * np.exp(-((fase - c) / s) ** 2); datar = float(k.get("henti", -1)); y = h(.30, .035, .10) + h(.42, .010, -.16) + h(.455, .012, 1.0) + h(.49, .012, -.34) + h(.64, .045, .18)
        if datar >= 0: y = y * (1 - _e((t - datar) / .15) * _e((datar + 1.0 - t) / .15))
        p = np.stack([x, y * r], 1); kp = ((x / x.max() + 1) / 2 - t * .55) % 1; v = ms * (.25 + .9 * np.exp(-(1 - kp) * 3.2)) * np.clip((1 - abs(x) / x.max()) * 5, 0, 1); add(_tegak(p[:-1]), _tegak(p[1:]), v[1:], .016 * r + .004)
    elif j == "jalur":
        n = 90; y = np.linspace(0, 1, n) ** 1.7 * float(k.get("jauh", 30)); x = .22 * np.sin(y * .12) * y / 6; lb = .42 * r; tm = np.clip((t * 13 - y) / 3, 0, 1) * _e((d - t) / .7)
        for s in (-1, 1): p = _datar(np.stack([x + s * lb, y], 1), .015); add(p[:-1], p[1:], tm[1:] * .9, .022)
        yy = (np.arange(14) * 1.15 + t * 1.5) % 16; xx = .22 * np.sin(yy * .12) * yy / 6
        for s in (-1, 1): add(_datar(np.stack([xx + s * lb * .55, yy], 1), .015), _datar(np.stack([xx, yy + .30], 1), .015), np.interp(yy, y, tm) * .7 * np.clip((16 - yy) / 5, 0, 1), .018)
    elif j == "orbit":
        W = k.get("warna3") or ((1, .70, .30), (1, .42, .40), (.42, .74, 1)); ny = k.get("nyala_") or (0, .4, .8)
        for q in range(3):
            v = _e((t - ny[q] + .15) / .5) * _e((d - t) / .7); a, b = _lingkar(r * (.95 + .13 * q), 84); g = t * (.5 + .13 * q) * (1 if q % 2 else -1) + q; ml = (.30, -.24, .10)[q]
            def mir(p): z = _datar(p); return np.stack([z[:, 0], z[:, 1], p[:, 0] * ml + p[:, 1] * ml * .4 + (q - 1) * .30 * r], 1)
            sd = np.arctan2(a[:, 1], a[:, 0]); ek = ((g - sd) * (1 if q % 2 else -1)) % (2 * math.pi) / (2 * math.pi); add(mir(a), mir(b), v * (.22 + .9 * np.exp(-ek * 5)), .011, np.array(W[q])); o = np.array([[math.cos(g), math.sin(g)]]) * r * (.95 + .13 * q); add(mir(o), mir(o) + .001, v * 1.4, .055, np.array(W[q]))
    elif j == "naik":
        n = int(k.get("n", 130)); q = rg.random((n, 5)); hd = 3.2; let = lambda u: np.stack([(q[:, 0] - .5) * r * 4 + .16 * np.sin(u * (.6 + q[:, 3]) + q[:, 4] * 9), (q[:, 1] - .3) * r * 3.4, ((q[:, 2] * hd + u * (.28 + .4 * q[:, 3])) % hd)], 1); a, b = let(t), let(t - .06); v = np.sin(np.clip(a[:, 2] / hd, 0, 1) * math.pi) * (.45 + .55 * np.sin(t * 2 + q[:, 4] * 20)) * (b[:, 2] <= a[:, 2]); add(a, b, ms * np.clip(v, 0, 1), .011 + .010 * float(k.get("tebal", .5)))
    elif j == "gelombang":
        for q in range(4):
            u = ((t * .24 + q / 4) % 1) if t > q / 4 / .24 * .25 else 0
            if u > 0: a, b = _lingkar(r * (.25 + 2.2 * u), 84); add(_datar(a, .015), _datar(b, .015), ms * math.sin(math.pi * u) ** .7 * .7, .012)
    elif j == "tanjakan":
        H_ = np.array(k.get("isi") or (.42, .58, .40, .30, .48, .26, .16, .30, .24, .46, .66, .95)) * r; n = len(H_); lb = float(k.get("lebar", 2.6)); X = np.linspace(-.5, .5, n) * lb; g_ = _e((t - np.arange(n) * .11) / .7); h = H_ * g_ * (1 + .015 * np.sin(t * 2 + np.arange(n))); e = lb / n * .30
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): a = np.stack([X + sx * e, np.full(n, sy * e), np.zeros(n)], 1); b = a + np.stack([h * 0, h * 0, h], 1); add(a, b, ms * g_ * (.55 if sy < 0 else .22), .008); c2 = np.stack([X + (-sy) * sx * 0 + (sx if sx == sy else -sx) * e, np.full(n, (sy if sx != sy else -sy) * e), h], 1); add(b, c2, ms * g_ * .9, .010)
        p = np.stack([X, X * 0, h + .10 * r], 1); u = np.clip(t * .75 / max(d * .55, 1) * n, 0, n - 1); v = np.clip(u - np.arange(n - 1), 0, 1); add(p[:-1], p[:-1] + (p[1:] - p[:-1]) * v[:, None], ms * (v > 0) * 1.0, .016, np.array(k.get("warna2", (1, .92, .74)))); q = int(min(u, n - 2)); o = p[q:q + 1] + (p[q + 1:q + 2] - p[q:q + 1]) * (u - q); add(o, o + .001, ms * 1.4, .06, np.array((1, .95, .85)))
    elif j == "susun":
        f = (1 + 5 ** .5) / 2; V = np.array([(a * 1, b * f, 0) for a in (-1, 1) for b in (-1, 1)] + [(0, a * 1, b * f) for a in (-1, 1) for b in (-1, 1)] + [(b * f, 0, a * 1) for a in (-1, 1) for b in (-1, 1)], float) / 1.902 * r
        E = [(a, b) for a in range(12) for b in range(a) if np.linalg.norm(V[a] - V[b]) < 1.06 * r]; A, B = (np.array([V[e[q]] for e in E]) for q in (0, 1)); n = len(E); q = rg.random((n, 4)); m_ = _e((t - q[:, 0] * 1.1) / 1.3)[:, None]; lp = (q[:, 1:4] - .5) * r * 5; g = t * .45
        A, B = _putar(A, g), _putar(B, g); c = (A + B) / 2; add(A * m_ + (c + lp + (A - c) * .5) * (1 - m_), B * m_ + (c + lp + (B - c) * .5) * (1 - m_), ms * (.35 + .65 * m_[:, 0]), .013 * r + .003); a = _putar(V, g); add(a, a + .001, ms * _e((t - 1.4) / .6), .05 * r)
    elif j == "raja":
        pf = np.array([(0, .30), (.05, .30), (.05, .25), (.12, .235), (.20, .17), (.24, .145), (.27, .165), (.29, .13), (.55, .085), (.66, .105), (.685, .15), (.70, .10), (.86, .155), (.90, .11), (.93, .02)]) * r; g = t * .55; nk = np.interp(pf[:, 0], (0, .93 * r), (0, 1)); v = _e((t / 1.5 - nk * .75) / .25)
        for (z, q), u in zip(pf, v): a, b = _lingkar(q * (1.6 - .6 * u), 40); add(_datar(a, z), _datar(b, z), ms * u * .85, .008 * r)
        for m in range(14):
            a = m / 14 * 2 * math.pi + g; L = np.stack([np.cos(a) * pf[:, 1], np.sin(a) * pf[:, 1], pf[:, 0]], 1); add(L[:-1], L[1:], ms * v[1:] * (.30 + .55 * max(0, -math.sin(a))), .007 * r)
        X = np.array([(0, .93), (0, 1.12), (-.075, 1.045), (.075, 1.045)]) * r; X = _putar(_tegak(X), g); add(X[[0, 2]], X[[1, 3]], ms * _e((t - 1.4) / .4) * 1.2, .030 * r)
    elif j == "timbangan":
        w0, w1 = k.get("berat", (.9, 0)); u = _e(t / max(.1, d * .7)); th = (w0 + (w1 - w0) * u) * .30 + .10 * math.exp(-t * .5) * math.sin(t * 3.1); L = r * .62; c, s_ = math.cos(th), math.sin(th); T_ = np.array((0, 0, r)); add([(0, 0, 0)], [T_], ms, .022 * r); a, b = _lingkar(.24 * r, 40); add(_datar(a), _datar(b), ms, .012 * r); add([T_ + (-L * c, 0, L * s_)], [T_ + (L * c, 0, -L * s_)], ms * _e((t - .2) / .4), .020 * r); a, b = _lingkar(.055 * r, 24); add(_tegak(a) + T_, _tegak(b) + T_, ms, .012 * r)
        for sg in (-1, 1):
            q = T_ + (sg * L * c, 0, -sg * L * s_); ay = .05 * math.sin(t * 2.2 + sg); pi = q + (ay * r, 0, -.52 * r); a, b = _lingkar(.24 * r, 40); add(_datar(a) + pi, _datar(b) + pi, ms * _e((t - .4) / .4), .011 * r); e = np.arange(3) / 3 * 2 * math.pi; kk = np.stack([np.cos(e), np.sin(e), e * 0], 1) * .24 * r + pi; add(np.repeat(q[None], 3, 0), kk, ms * _e((t - .4) / .4) * .55, .006 * r); fi = rg.random((46, 3)); n_ = fi[:, 0] < _e((t - .6) / 1.2); bl = np.stack([(fi[:, 0] - .5) * .30, (fi[:, 1] - .5) * .22, fi[:, 2] * .12 + .01], 1) * r + pi; add(bl, bl + .001, ms * n_ * .9, .016 * r, np.array((1, .72, .32) if sg < 0 else (.55, .82, 1)))
    elif j == "benang":
        ttk = np.array(k.get("titik") or [(-.35, .9), (.35, .9), (0, 1.7)], float); zt = float(k.get("atas", 3.3)); pt = k.get("putus_"); pt = 1e9 if pt is None else pt; ay = .16 * math.sin(t * 1.5); tr = _e(t / .6)
        for sg in (-1, 1): e = np.array((.62 * math.cos(.5), sg * .62 * math.sin(.5), .10 * math.sin(t * 1.5 + sg))) * r; o = np.array((ay, 0, zt)); add([o - e], [o + e], ms, .035)
        for q, (x, z) in enumerate(ttk):
            p0 = np.array((ay + (x * .9), 0, zt)); p1 = np.array((x, 0, z)); lp = max(0.0, t - pt - q * .07); m = 26; y = np.linspace(0, 1, m); g_ = 1 if not lp else max(.12, 1 - lp * 1.6); L = p0 + (p1 - p0) * (y * g_)[:, None]; L[:, 0] += np.sin(y * 7 + t * 5 + q) * (.012 + .16 * min(1, lp) * y); vv = ms * np.clip((tr * 1.3 - y) / .3, 0, 1) * (1 if not lp else max(0, 1 - lp / 1.3)); add(L[:-1], L[1:], vv[1:] * .85, .008)
            if lp and lp < .5: a = rg.random((16, 2)) * 2 * math.pi; e = np.stack([np.cos(a[:, 0]), np.sin(a[:, 1]) * .3, np.sin(a[:, 0])], 1); add(p1 + e * lp * .5, p1 + e * (lp * .5 + .05), (1 - lp / .5) * 1.3, .012)
    elif j == "jaringan":
        S_ = np.array(k.get("simpul") or [(-1, 0, 1.6), (0, 0, 1.9), (1, 0, 1.6)], float) * (1, 1, 1); n = len(S_); q = 0
        for a in range(n):
            u = _e((t - a * .18) / .4); c1, c2 = _lingkar(.07 * r * (1 + .25 * math.sin(t * 3 + a)), 20); add(_tegak(c1) + S_[a], _tegak(c2) + S_[a], ms * u, .012); add([S_[a]], [S_[a] + .001], ms * u * 1.3, .055 * r)
            for b in range(a):
                q += 1; m = 40; y = np.linspace(0, 1, m); L = S_[b] + (S_[a] - S_[b]) * y[:, None]; L[:, 2] += np.sin(y * math.pi) * .16 * np.linalg.norm(S_[a] - S_[b]); tb_ = np.clip(((t - .25 - q * .13) * 1.7 - y) / .15, 0, 1); dn = np.exp(-(((y - (t * .55 + q * .37) % 1.25) / .055) ** 2)); add(L[:-1], L[1:], ms * tb_[1:] * (.30 + 1.1 * dn[1:]), .010 + .0 * q)
    elif j == "pasar":
        n = int(k.get("n", 22)); lb = float(k.get("lebar", 3.2)); ar = np.cumsum(np.r_[0, rg.normal(float(k.get("arah", .035)), .085, n)]); ar = (ar - ar.min()) / max(1e-3, np.ptp(ar)) * r; X = np.linspace(-.5, .5, n) * lb; e = lb / n * .32; u = _e((t - np.arange(n) * .07) / .35)
        for w_, nk in ((k.get("naik", (.42, 1, .70)), True), (k.get("turun", (1, .36, .32)), False)):
            m = (ar[1:] >= ar[:-1]) == nk; a0, a1 = np.minimum(ar[1:], ar[:-1])[m], np.maximum(ar[1:], ar[:-1])[m] + .012; x = X[m]; v = ms * u[m]; o = np.zeros(m.sum()); c = np.array(w_, np.float32); a1 = a0 + (a1 - a0) * u[m]; add(np.stack([x, o, a0 - .05 * r], 1), np.stack([x, o, a1 + .05 * r], 1), v * .6, .007, c)
            for f in np.linspace(-1, 1, 5): add(np.stack([x + e * f, o, a0], 1), np.stack([x + e * f, o, a1], 1), v * (.95 if abs(f) == 1 else .42), .014 if abs(f) < 1 else .008, c)
            for zz in (a0, a1): add(np.stack([x - e, o, zz], 1), np.stack([x + e, o, zz], 1), v, .008, c)
        hl = np.convolve(np.pad(ar[1:], 2, mode="edge"), np.ones(5) / 5, "valid"); p = np.stack([X, X * 0 - .02, hl + .14 * r], 1); add(p[:-1], p[1:], ms * u[1:] * .9, .013, np.array((1, .84, .52)))
    elif j == "topeng":
        bl = k.get("belah_"); bl = d * .5 if bl is None else bl; l = max(0.0, t - bl); th = np.linspace(-math.pi / 2, math.pi / 2, 44)
        for sg in (-1, 1):
            x = np.cos(th) * (.40 + .06 * np.sin(th)) * sg; z = np.sin(th) * .56; G = [np.stack([x, z], 1), np.array([(0, .56), (.03 * sg, .30), (-.03 * sg, .12), (.02 * sg, -.12), (-.02 * sg, -.34), (0, -.56)])]; a = np.linspace(0, 2 * math.pi, 26); G.append(np.stack([sg * .19 + np.cos(a) * .105, .10 + np.sin(a) * .050 + sg * np.cos(a) * .018], 1)); y = np.linspace(0, 1, 12); G.append(np.stack([sg * y * .20, -.27 + (.12 if sg > 0 else -.12) * y ** 2], 1)); G.append(np.stack([sg * (.08 + y * .22), .23 + .05 * np.sin(y * 3)], 1))
            for L in G:
                n = len(L); P3 = np.stack([L[:, 0], -.22 * np.sqrt(np.clip(1 - (L[:, 0] / .48) ** 2 - (L[:, 1] / .64) ** 2, 0, 1)), L[:, 1]], 1) * r; P3 = _putar(P3, .22 * math.sin(t * .7) + sg * .5 * _e(l / 1.2)); P3[:, 0] += sg * r * .55 * _e(l / 1.1); P3[:, 2] -= r * .35 * l ** 2 * .5; u = np.clip(_e(t / 1.1) * 1.5 - np.linspace(0, .5, n), 0, 1); add(P3[:-1], P3[1:], ms * u[1:], .014 * r, np.array((1, .72, .32) if sg < 0 else (1, .34, .30)))
    return O


_LOGAM = dict(emas=((1.0, .80, .44), (.50, .29, .09)), perak=((.93, .95, 1.0), (.30, .33, .40)), merah=((1.0, .36, .28), (.38, .06, .05)))
@lru_cache(maxsize=48)
def _huruf(c, warna):
    """satu huruf logam: rgb + alpha (tinggi 1 = 220 px), dengan tepi miring yang menangkap cahaya; dan lebar majunya"""
    from pathlib import Path
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[5] / "assets/fonts/Cinzel-Bold.ttf"), 300); w = max(8, int(f.getlength(c))); g = Image.new("L", (w + 40, 300)); ImageDraw.Draw(g).text((20, 260), c, font=f, fill=255, anchor="ls"); a = np.asarray(g).astype(np.float32) / 255
    ds = np.minimum(cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5), 9) / 9; ds = cv2.GaussianBlur(ds, (0, 0), 1.2); gy, gx = np.gradient(ds); n = np.clip(.60 - 3.4 * gy * 1.4 - 2.6 * gx, 0, 1.7)[..., None]; y = np.linspace(0, 1, 300)[:, None, None]; T_, B_ = (np.array(v, np.float32) for v in _LOGAM[warna]); return ((T_ * (1 - y) + (T_ * .55 + B_ * .45) * y) * (.42 + .72 * n)).astype(np.float32), a, w / 215


def _kata(im, inv, pl, cam, k, t, d, F, batas, depan, G0):
    W, H = F.W, F.H; r = float(k.get("r", .4)); wn = k.get("warna", "emas"); wn = wn if isinstance(wn, str) else "emas"; pos = np.array(k.get("pos", (0, .9, 2.1)), float); teks = str(k.get("teks", "ARTI")); X = []; x = 0.0
    for c in teks: b = _huruf(c, wn); X.append(x); x += b[2]
    r = min(r, float(k.get("lebar", 1.9)) / max(x, .1)); n = max(1, len(teks)); put = math.radians(float(k.get("putar", 0))) + .05 * math.sin(t * .6); ca, sa = math.cos(put), math.sin(put); kel = _e((d - t) / .45); tm = float(k.get("terang", 1.0)); M = []
    z0 = -(pl[4] @ np.array((*pos, 1)))[2]
    if (z0 < batas) != depan: return im
    for i, c in enumerate(teks):
        if c == " ": continue
        u = np.clip((t - i * min(.05, .32 / n)) / .50, 0, 1); 
        if u <= 0: continue
        m_ = 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2; rb = (1 - m_) * 1.5; naik = (1 - _e(u * 1.4)) * -.55; al_ = min(1, u * 3) * kel; col, a, w = _huruf(c, wn); hh, ww = a.shape
        def quad(dl, cermin=False):
            S_ = []
            for px, pz in ((0, 1.21), (ww / 215, 1.21), (ww / 215, -.186), (0, -.186)):
                xx = (X[i] + px - 20 / 215 - x / 2); yy, zz = dl + pz * math.sin(rb), pz * math.cos(rb) + naik; q = np.array((xx * ca - yy * sa, xx * sa + yy * ca, zz)) * r + pos; S_.append(q * (1, 1, -1) if cermin else q)
            p, z, _ = _pr(pl, cam, np.array(S_)); return np.float32(p + G0), z
        sr = np.float32([(0, 0), (ww, 0), (ww, hh), (0, hh)])
        for cermin in (True, False):
            kt = float(k.get("pantul", .16)) if cermin else 1
            if not kt: continue
            for dl in ((0,) if cermin else (.26, .22, .18, .14, .10, .06, .03, 0)):
                Q, z = quad(dl, cermin); 
                if z.min() < .4: continue
                x0, y0 = np.maximum(np.floor(Q.min(0) - 2), 0).astype(int); x1, y1 = np.minimum(np.ceil(Q.max(0) + 2), (W, H)).astype(int)
                if x1 - x0 < 2 or y1 - y0 < 2: continue
                Mx = cv2.getPerspectiveTransform(sr, np.float32(Q - np.float32((x0, y0)))); sz = (int(x1 - x0), int(y1 - y0)); A = cv2.warpPerspective(a, Mx, sz, flags=cv2.INTER_AREA) * al_ * kt
                if cermin: A = cv2.GaussianBlur(A, (0, 0), max(1, W * .004))
                else: A = A * np.clip((1 / np.maximum(inv[y0:y1, x0:x1], 1e-4) * 1.05 + .18 - float(z.mean())) / .12, 0, 1)
                if dl: C_ = np.array(_LOGAM[wn][1], np.float32) * (.95 - 1.9 * dl) * tm
                else:
                    C_ = cv2.warpPerspective(col, Mx, sz, flags=cv2.INTER_AREA) * tm; kl = (t * .55 % 2.3) * (x + 2) - 1; xx = np.linspace(X[i], X[i] + w, sz[0])[None, :, None] + np.linspace(.35, -.35, sz[1])[:, None, None]; C_ = C_ + np.exp(-((xx - kl) / .28) ** 2).astype(np.float32) * .75
                im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - A[..., None]) + np.clip(C_, 0, 1.25) * A[..., None]
    return im


def _pr(pl, cam, P):
    v = np.concatenate([P, np.ones((len(P), 1))], 1) @ pl[4].T; z = -v[:, 2]; m = np.maximum(.05, z - cam.tz); return np.stack([cam.w * 0 + cam.f * (v[:, 0] - cam.tx) / m * cam.s, -cam.f * (v[:, 1] - cam.ty) / m * cam.s], 1), z, cam.f / m * cam.s


def _tampak(inv, x, y, z):
    h, w = inv.shape[:2]; i = inv[np.clip(y * h, 0, h - 1).astype(int), np.clip(x * w, 0, w - 1).astype(int)]; return np.clip((1 / np.maximum(i, 1e-4) * 1.05 + .18 - z) / .12, 0, 1)


def gambar(im, inv, pl, cam, daftar, T, F, batas=None, depan=False):
    """satu lapis: `batas` = jarak tokoh terdekat; depan=False menggambar yang di belakangnya, True yang di depannya"""
    W, H = F.W, F.H; q = 2 if W >= 1000 else 1; w, h = W // q, H // q; K = np.zeros((h, w, 3), np.float32); rd = np.zeros((h, w), np.float32); ada = False; sub = 8; G0 = np.array((W / 2 + cam.sx, H / 2 + cam.sy)); batas = -1e9 if batas is None else batas          # tanpa tokoh: semuanya lapis belakang
    for i, k in enumerate(daftar):
        t, d = T - k["t"], k["s"] - k["t"]
        if not 0 <= t <= d: continue
        if k["jenis"] == "kata": im = _kata(im, inv, pl, cam, k, t, d, F, batas, depan, G0); continue
        if k["jenis"] in BENDA: im = _benda(im, inv, pl, cam, k, t, d, i, F, batas, depan, G0); continue
        pos = np.array(k.get("pos", (0, 0, 0)), float)
        for A, B, v, tb, c in _ruas(k, t, d, i):
            for cr, kt in ((False, 1.0), (True, float(k.get("pantul", .22)))):
                if cr and (not kt or depan): continue
                a_, b_ = A + pos, B + pos
                if cr: a_, b_ = a_ * (1, 1, -1), b_ * (1, 1, -1)
                pa, za, m = _pr(pl, cam, a_); pb, zb, _ = _pr(pl, cam, b_); pa, pb = pa + G0, pb + G0; sisi = za < batas if depan else za >= batas; vv = v * kt * float(k.get("terang", 1)) * (za > .4) * sisi
                if not cr and k["jenis"] not in ("jalur", "gelombang"): vv = vv * _tampak(inv, pa[:, 0] / W, pa[:, 1] / H, za)
                ok = (vv > .015) & (pa[:, 0] > -W) & (pa[:, 0] < 2 * W) & (pa[:, 1] > -H) & (pa[:, 1] < 2 * H) & (np.abs(pb - pa).max(1) < W * 2)
                L = np.zeros((h, w), np.uint8) if ok.any() else None          # 8 bit: penghalus tepi garis OpenCV hanya bekerja di sini
                for (x0, y0), (x1, y1), u, mm in zip(pa[ok] / q * sub, pb[ok] / q * sub, vv[ok], m[ok]):
                    tl = tb * mm / q; ttk = tl < 1.5 and abs(x1 - x0) + abs(y1 - y0) < 8          # butir jauh: OpenCV tidak menggambar garis tipis tanpa panjang
                    cv2.line(L, (int(x0), int(y0)), (int(x1), int(y1)), min(255, int(200 * u * min(1, max(tl, .45)) * (.75 if ttk else 1))), 2 if ttk else max(1, int(round(tl))), cv2.LINE_AA, 3)
                if L is not None: ada = True; L = L.astype(np.float32) / 200; rd = np.maximum(rd, L * (float(k.get("redup", 0)) + .001)) if k["jenis"] in LB.JENIS and not cr else rd; K += (cv2.GaussianBlur(L, (0, 0), w * .006) if cr else L)[..., None] * np.asarray(c, np.float32)
    if not ada: return im
    if rd.any():          # lambang di latar terang: latar di sekitarnya diredupkan lembut supaya garis cahaya tetap terbaca
        n = max(2, w // 90); kl = lambda x, a: cv2.GaussianBlur(cv2.resize(x, (w // n, h // n), interpolation=cv2.INTER_AREA), (0, 0), a); a = np.clip(kl((rd > 0).astype(np.float32), 9) * 6, 0, 1); lt = kl(cv2.resize(im.max(2).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA), 4); pk = float(rd.max()); im = im * (1 - cv2.resize(cv2.GaussianBlur(a * np.maximum(np.clip((lt - .42) / .45, 0, 1) * .40 * min(1, pk * 1000), min(.85, pk)), (0, 0), 1.5), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None])
    s1 = max(1.0, w * .0045); kc = cv2.resize(K, (w // 4, h // 4), interpolation=cv2.INTER_AREA); K = K * 1.15 + np.minimum(K.max(2, keepdims=True), 1) * .30 + cv2.GaussianBlur(K, (0, 0), s1) * 1.0 + cv2.resize(cv2.GaussianBlur(kc, (0, 0), w * .022 / 4), (w, h)) * 1.25; K = cv2.resize(K, (W, H), interpolation=cv2.INTER_LINEAR) if q > 1 else K
    g = np.clip(K.max(2, keepdims=True), 0, 1); im = im * (1 - .55 * g) + K * (1 - .35 * im); return im          # sedikit meredupkan latar: tetap terbaca di siang hari


@lru_cache(maxsize=32)
def _halaman(isi):
    """lembar kertas: bernomor (0..5) = foto kenangan bergambar tanpa tulisan; huruf = halaman kalender"""
    from pathlib import Path
    from PIL import Image, ImageDraw, ImageFont
    g = Image.new("RGB", (240, 280), (243, 238, 226)); d = ImageDraw.Draw(g)
    if isinstance(isi, int):
        a, b = (((250, 170, 90), (120, 60, 90)), ((130, 180, 215), (225, 215, 190)), ((38, 48, 90), (12, 16, 34)), ((240, 200, 130), (190, 110, 70)), ((160, 190, 170), (70, 100, 80)), ((200, 150, 150), (90, 60, 90)))[isi % 6]
        for y in range(16, 214): u = (y - 16) / 198; d.line([(16, y), (223, y)], fill=tuple(int(p + (q - p) * u) for p, q in zip(a, b)))
        gl = (24, 24, 30)
        if isi % 3 == 0: d.ellipse((130, 60, 180, 110), fill=(255, 236, 190)); d.polygon([(16, 213), (16, 160), (80, 95), (130, 160), (170, 125), (223, 175), (223, 213)], fill=gl)
        elif isi % 3 == 1: d.rectangle((16, 170, 223, 213), fill=gl); [(d.ellipse((x - 13, 104, x + 13, 130), fill=gl), d.rounded_rectangle((x - 11, 130, x + 11, 176), 8, fill=gl)) for x in (80, 118, 156)]
        else: [d.rectangle((x, y, x + 26, 213), fill=gl) for x, y in ((22, 130), (54, 90), (88, 145), (122, 70), (156, 115), (190, 140))]; d.ellipse((40, 34, 66, 60), fill=(245, 240, 220))
        return np.asarray(g).astype(np.float32) / 255
    fd = str(Path(__file__).resolve().parents[5] / "assets/fonts/Poppins-SemiBold.ttf"); d.rectangle((0, 0, 240, 74), fill=(150, 34, 30)); d.text((120, 38), isi, font=ImageFont.truetype(fd, 46), fill=(255, 250, 240), anchor="mm"); f = ImageFont.truetype(fd, 17)
    for n in range(1, 31): d.text((27 + (n - 1) % 7 * 31, 102 + (n - 1) // 7 * 36), str(n), font=f, fill=(60, 54, 48), anchor="mm")
    return np.asarray(g).astype(np.float32) / 255


def _benda(im, inv, pl, cam, k, t, d, i, F, batas, depan, G0):
    """benda ringan jatuh: laju akhir oleh hambatan udara, terayun, berputar, mendarat di lantai dan berhenti"""
    j = k["jenis"]; isi = k.get("isi") or list(range(6)); n = int(k.get("n", dict(daun=26, salju=260, kertas=12, konfeti=150)[j])); r = np.random.default_rng(70 + i); q = r.random((n, 8)); lb, vj, ay = dict(daun=(.075, .75, .35), salju=(.020, .55, .12), kertas=(.26, .62, .34), konfeti=(.035, .85, .22))[j]; R_ = float(k.get("r", 2.2)); an = float(k.get("angin", .25)); x0, y0, zt = k.get("pos", (0, .6, 3.4)); H_, W_ = F.H, F.W
    lama = zt / vj; ulang = j in ("salju", "daun"); u = (t + q[:, 0] * lama * (1 if ulang else .0)) - (0 if ulang else q[:, 0] * float(k.get("sebar", 1.4))); u = np.where(ulang, u % (lama * 1.25), u); f = 1.6 + q[:, 1] * 1.4; tj = np.minimum(u, (zt - q[:, 7] * .5) / (vj * (.8 + .4 * q[:, 2]))); z = np.maximum(.02, zt - q[:, 7] * .5 - vj * (.8 + .4 * q[:, 2]) * tj); amp = ay * np.clip(z / .5, 0, 1)
    P = np.stack([x0 + (q[:, 3] - .5) * 2 * R_ + amp * np.sin(f * tj + q[:, 4] * 6.3) + an * tj, y0 + (q[:, 5] - .4) * 2 * R_ + amp * .5 * np.cos(f * tj * .8 + q[:, 6] * 6), z], 1); rebah = np.clip(1 - z / .25, 0, 1); p, zc, m = _pr(pl, cam, P); p = p + G0; pu = np.clip(t / .5, 0, 1) * np.clip((d - t) / .5, 0, 1); vis = _tampak(inv, p[:, 0] / W_, p[:, 1] / H_, zc) * (u > 0) * (zc > .7) * (zc < batas if depan else zc >= batas) * np.where(ulang, np.clip((lama * 1.25 - u) / .5, 0, 1), 1) * pu
    urut = np.argsort(-zc); M = pl[4][:3, :3]; warna = dict(daun=((.66, .38, .10), (.74, .52, .14), (.50, .24, .08)), salju=((.95, .97, 1),), konfeti=((1, .76, .32), (.95, .92, .85), (.75, .16, .14), (.25, .42, .75)), kertas=((1, 1, 1),))[j]; T_ = float(k.get("cahaya", .9))
    for b in urut:
        if vis[b] < .03 or not (-90 < p[b, 0] < W_ + 90 and -90 < p[b, 1] < H_ + 90): continue
        s = lb * m[b] * (.8 + .4 * q[b, 6])
        if j == "salju":
            c = max(1.0, s); g = int(c * 3) + 2; x, y = int(p[b, 0]), int(p[b, 1]); yy, xx = np.mgrid[-g:g + 1, -g:g + 1]; a = np.exp(-((xx - p[b, 0] + x) ** 2 + (yy - p[b, 1] + y) ** 2) / (c * c)) * vis[b] * .85; F.paste(im, np.float32(warna[0]) * T_, a.astype(np.float32), x - g, y - g); continue
        g1, g2 = f[b] * tj[b] * 1.3 + q[b, 4] * 6, f[b] * tj[b] * .9 + q[b, 5] * 6; g2 = g2 * (1 - rebah[b]) + math.pi / 2 * round(g2 / math.pi * 2 - .5 if False else 1) * rebah[b]; ex = np.array((math.cos(g1), math.sin(g1), .35 * math.sin(g2) * (1 - rebah[b]))); ex /= np.linalg.norm(ex); up = np.array((-math.sin(g1) * math.sin(g2), math.cos(g1) * math.sin(g2), math.cos(g2))); ey = up - ex * (up @ ex); ey /= np.linalg.norm(ey); nm = np.cross(ex, ey); cah = T_ * (.50 + .50 * abs(nm @ np.array((-.35, -.6, .72)))); hh = 1.17 if j == "kertas" else .55 if j == "daun" else 1.0
        sd = [M @ (ex * a + ey * c * hh) for a, c in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; Q = np.float32([(p[b, 0] + v[0] * s / 2, p[b, 1] - v[1] * s / 2) for v in sd]); x0_, y0_ = np.floor(Q.min(0) - 2).astype(int); x1_, y1_ = np.ceil(Q.max(0) + 2).astype(int); bw, bh = x1_ - x0_, y1_ - y0_
        if bw < 2 or bh < 2 or bw > W_: continue
        Q0 = np.float32(Q - (x0_, y0_)); a = np.zeros((bh, bw), np.uint8)
        if j == "daun": v0, v1 = (Q0[1] + Q0[2] - Q0[0] - Q0[3]) / 2, (Q0[0] + Q0[1] - Q0[2] - Q0[3]) / 2; c0 = Q0.mean(0); th = np.linspace(-1, 1, 9); tp = np.concatenate([[c0 + v0 * .5 * e + v1 * .5 * (1 - e * e) for e in th], [c0 + v0 * .5 * e - v1 * .5 * (1 - e * e) for e in th[::-1]]]); cv2.fillPoly(a, [np.int32(tp * 16)], 255, cv2.LINE_AA, 4)
        else: cv2.fillConvexPoly(a, np.int32(Q0 * 16), 255, cv2.LINE_AA, 4)
        if j == "kertas": tk = _halaman(isi[b % len(isi)]); tk = tk if nm @ np.array((0, -1, .1)) > 0 else tk * 0 + np.float32((.88, .85, .78)); rgb = cv2.warpPerspective(tk, cv2.getPerspectiveTransform(np.float32([(0, 0), (240, 0), (240, 280), (0, 280)]), Q0), (int(bw), int(bh)), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE) * cah
        else: rgb = np.float32(warna[b % len(warna)]) * cah
        F.paste(im, rgb, a.astype(np.float32) / 255 * float(vis[b]), int(x0_), int(y0_))
    return im
