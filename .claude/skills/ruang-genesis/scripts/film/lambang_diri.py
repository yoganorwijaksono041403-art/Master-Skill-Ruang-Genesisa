"""LAMBANG KEUTUHAN DIRI: orang, hubungan, dan dunia batin sebagai cahaya 3D (tanpa huruf atau angka). Dipakai lewat grafis_ruang; r = skala (1 = ukuran manusia).
  sosok      orang dari cahaya. titik: [[x, y], ..], laju: [vx, vy] = ia berjalan pergi, putus: waktu ia luruh menjadi butir, sela: jeda antarsosok
  tatasurya  hidup yang berputar mengelilingi satu orang; putus: waktu pusatnya pergi, lalu semua terlempar dan jatuh
  dunia      bola dunia dari kepingan; putus: waktu ia pecah dan runtuh ke lantai
  serbu      kepingan tajam menyerang dari segala arah dan terpental di lengkung pelindung (pos = kaki tokoh)
  pulih      hati yang retak di `putus`, lalu disatukan kembali dengan emas
  lingkar    lingkar utuh yang merakit diri dari pecahan, berdiri di belakang tokoh
  gema       suara yang berjalan menjauh ke arah: [dx, dy, dz], lalu pecah pada jarak `capai`"""
import math
from functools import lru_cache
import numpy as np
JENIS = ("sosok", "tatasurya", "dunia", "serbu", "pulih", "lingkar", "gema"); PI2 = 2 * math.pi
_e = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1)); PUTIH = np.array((1, .95, .84), np.float32)
# tubuh: (sumbu bawah, sumbu atas, jari-jari x, y) dalam meter
BADAN = (((-.095, 0, .02), (-.085, 0, .84), .062, .075), ((.095, 0, .02), (.085, 0, .84), .062, .075), ((0, 0, .84), (0, 0, 1.14), .155, .105), ((0, 0, 1.14), (0, 0, 1.42), .195, .115), ((-.255, .0, .80), (-.215, 0, 1.38), .042, .05), ((.255, 0, .80), (.215, 0, 1.38), .042, .05), ((0, 0, 1.42), (0, 0, 1.52), .05, .05))
@lru_cache(4)
def tubuh(n=950, benih=3):
    """-> irisan tubuh (A, B) dan butir pada permukaannya"""
    r = np.random.default_rng(benih); A, B, P = [], [], []
    def iris(c, rx, ry, m=14): a = np.linspace(0, PI2, m + 1); q = np.stack([c[0] + np.cos(a) * rx, c[1] + np.sin(a) * ry, a * 0 + c[2]], 1); A.append(q[:-1]); B.append(q[1:])
    for p, q, rx, ry in BADAN:
        p, q = np.array(p), np.array(q); m = max(2, int(abs(q[2] - p[2]) / .062))
        for i in range(m): iris(p + (q - p) * (i + .5) / m, rx, ry)
        k = int(n * abs(q[2] - p[2]) * (rx + ry) * 1.9); u, a = r.random(k), r.random(k) * PI2; P.append(p + (q - p) * u[:, None] + np.stack([np.cos(a) * rx, np.sin(a) * ry, a * 0], 1))
    for z in np.linspace(-.92, .92, 9): s = math.sqrt(1 - z * z); iris((0, 0, 1.655 + z * .15), .135 * s, .135 * s, 18)
    v = r.normal(size=(n // 7, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; P.append(v * (.135, .135, .15) + (0, 0, 1.655)); return np.concatenate(A), np.concatenate(B), np.concatenate(P)
@lru_cache(2)
def keping(f=3):
    """permukaan bola dibagi segitiga (ikosahedron): M x 3 x 3"""
    g = (1 + 5 ** .5) / 2; V = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], float); F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    T = []
    for a, b, c in F:
        a, b, c = V[a], V[b], V[c]; q = lambda i, j: a + (b - a) * i / f + (c - a) * j / f
        for i in range(f):
            for j in range(f - i): T.append((q(i, j), q(i + 1, j), q(i, j + 1))); (T.append((q(i + 1, j), q(i + 1, j + 1), q(i, j + 1))) if i + j < f - 1 else 0)
    T = np.array(T); return T / np.linalg.norm(T, axis=2, keepdims=True)
def _rz(P, a): c, s = math.cos(a), math.sin(a); return np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1)
def _rx(P, a): c, s = math.cos(a), math.sin(a); return np.stack([P[..., 0], P[..., 1] * c - P[..., 2] * s, P[..., 1] * s + P[..., 2] * c], -1)
def ruas(j, k, t, d, r, w, rg, add):
    ms = float(_e(t / .45) * _e((d - t) / .45)); pt = k.get("putus_"); lw = -1e9 if pt is None else t - pt; tb = max(.35, r)
    S = lambda A, B, v=1.0, q=.010, c=w: add(np.asarray(A, float) * r, np.asarray(B, float) * r, ms * np.asarray(v, float), q * tb, c); T = lambda P, v=1.0, q=.016, c=w: S(P, np.asarray(P, float) + .001, v, q, c)
    def garis(P, v=1.0, q=.010, c=w): P = np.asarray(P, float); S(P[:-1], P[1:], v, q, c)
    def cincin(R_, n=60, z=0.): a = np.linspace(0, PI2, n + 1); return np.stack([np.cos(a) * R_, np.sin(a) * R_, a * 0 + z], 1)
    if j == "sosok":
        A, B, P = tubuh(); v0 = np.array((*k.get("laju", (0, 0)), 0), float); sl = float(k.get("sela", .28)); semua = k.get("titik") or [[0, 0]]
        for m, q in enumerate(semua):
            o = np.array((q[0], q[1], 0), float); tb_ = _e((t - m * .10) / .8); l = lw - m * sl; x = o + v0 * max(0., t); np_ = .012 * math.sin(t * 1.7 + m); ay = math.sin(t * 5.2 + m) * .05 * min(1, abs(v0).sum() * 2)
            gy = lambda Q: Q + np.stack([Q[:, 0] * 0 + ay * (Q[:, 2] - .8) * .25, Q[:, 0] * 0, Q[:, 2] * np_], 1); h = np.clip(tb_ * 1.25 - A[:, 2] / 1.8 * .25, 0, 1); lr = np.clip(l * 1.15 - (1.8 - A[:, 2]) * .28, 0, 1) if l > 0 else 0; dp = .55 + .45 * np.clip(-A[:, 1] / .1, -.6, 1)
            S(gy(A) + x, gy(B) + x, h * (1 - _e(lr)) * .15 * dp, .006)
            z = np.random.default_rng(m + 5).random((len(P), 4)); u = np.maximum(0, l * 1.15 - (1.8 - P[:, 2]) * .28 - z[:, 0] * .25) if l > 0 else np.zeros(len(P)); ar = float(k.get("angin", .55)); Q = gy(P) + x + np.stack([u * ar * (.5 + z[:, 1]) + .10 * np.sin(u * 4 + z[:, 2] * 9) * np.minimum(u, 1), (z[:, 3] - .5) * u * .7, u * (.25 + z[:, 2] * .75) + .10 * u * u], 1)
            T(Q, tb_ * np.clip(1 - u / (1.1 + z[:, 1]), 0, 1) * (.60 + .40 * np.sin(t * 3 + z[:, 2] * 20)) * (.50 + .50 * np.clip(-P[:, 1] / .08, -.4, 1)), .011, w * .6 + PUTIH * .4)
    elif j == "tatasurya":
        R_ = (.62, .92, 1.25, 1.62); mir = .36; gg = max(0., lw)
        for m, q in enumerate(R_):          # lintasan; runtuh setelah pusat hilang
            a = np.linspace(0, PI2, 73); u = _e((t - .12 * m) / 1.0); z = np.random.default_rng(m).random(73); jt = np.maximum(0, gg - .25 - z * .55); O = _rx(cincin(q, 72), mir); O[:, 2] -= 2.2 * jt ** 2; O[:, :2] *= (1 + .10 * jt)[:, None]; garis(O, np.clip(u * 1.1 - np.linspace(0, 1, 72), 0, .1) / .1 * .55 * np.clip(1 - jt[:-1] / .9, 0, 1), .009)
            w_ = (1.25, .92, .70, .52)[m]; a0 = (.4, 2.6, 4.4, 1.5)[m]; ap = a0 + w_ * (t - gg); p = np.array((math.cos(ap) * q, math.sin(ap) * q, 0)); vl = np.array((-math.sin(ap), math.cos(ap), 0)) * q * w_; p = _rx(p[None], mir)[0]; vl = _rx(vl[None], mir)[0]; p = p + vl * gg * 1.6 - np.array((0, 0, 1.9 * max(0, gg - .15) ** 2)); c = np.array(((1, .62, .26), (.50, .74, 1), (1, .36, .24), (.86, .78, 1))[m], np.float32); rb = (.075, .10, .085, .13)[m]
            pud = float(u) * max(0, 1 - max(0, gg - .7) / .8)
            for z in np.linspace(-.9, .9, 7): s = math.sqrt(1 - z * z); garis(cincin(rb * s, 18, z * rb) + p, pud * .9, .009, c)
            ek = ap - np.linspace(0, .9, 16); E = _rx(np.stack([np.cos(ek) * q, np.sin(ek) * q, ek * 0], 1), mir); garis(E, pud * np.linspace(.9, 0, 15) * (gg < .05), .016, c)
        pu = _e(t / .8); A, B, P = tubuh(); sk = .60; z = np.random.default_rng(9).random((len(P), 3)); u = np.maximum(0, gg * 1.5 - (1.8 - P[:, 2]) * .3 - z[:, 0] * .2); c = (0, 0, .92); lr = np.clip(gg * 1.5 - (1.8 - A[:, 2]) * .3, 0, 1)
        S((A - c) * sk, (B - c) * sk, pu * .30 * (1 - lr), .008, PUTIH); T((P - c) * sk + np.stack([u * (.3 + z[:, 1] * .5), (z[:, 2] - .5) * u, u * (.3 + z[:, 0])], 1) * .8, pu * .5 * np.clip(1 - u / 1.2, 0, 1), .009, PUTIH)
        for m in range(26): a = PI2 * m / 26 + t * .10; q = .50 + .07 * math.sin(t * 2.3 + m * 1.9); S([(math.cos(a) * q, 0, math.sin(a) * q * 1.25)], [(math.cos(a) * (q + .10), 0, math.sin(a) * (q + .10) * 1.25)], pu * .75 * max(0, 1 - gg * 3), .012)
    elif j == "dunia":
        K = keping(); n = len(K); z = rg.random((n, 5)); C = K.mean(1); u = _e((t * 1.3 - z[:, 0] * .5) / .7); g = t * .28 if lw < 0 else pt * .28; retak = _e((lw + .55) / .55)          # bergetar dan merekah sebelum pecah
        l = np.maximum(0, lw - (C[:, 2] + 1) * .22 - z[:, 1] * .35); ar = C * (1 + z[:, 2:3]); X = C * (1 + .07 * retak * z[:, 3:4]) + ar * (1 - np.exp(-l * 1.6))[:, None] * .75; lantai = -float(k.get("tinggi", 2.2)) / r + .03; X[:, 2] = np.maximum(X[:, 2] - 2.6 * l ** 2 / r, lantai); rebah = X[:, 2] <= lantai + 1e-6
        pu = (1 - u)[:, None] * C * 1.3; D = (K - C[:, None]) * .93; th = l * (2 + 5 * z[:, 4]) * ~rebah; ax = np.stack([z[:, 1] - .5, z[:, 2] - .5, z[:, 3] - .5], 1); ax /= np.linalg.norm(ax, axis=1)[:, None]; c_, s_ = np.cos(th)[:, None, None], np.sin(th)[:, None, None]; ax = np.broadcast_to(ax[:, None], D.shape); D = D * c_ + np.cross(ax, D) * s_ + ax * (ax * D).sum(-1, keepdims=True) * (1 - c_); D[rebah, :, 2] *= .05
        Q = _rz(D, g) + _rz(X + pu, g)[:, None]; dk = .35 + .65 * np.clip(-Q.mean(1)[:, 1] + .35, 0, 1); dk = np.where(l > 0, .9, dk); v = u * dk * np.clip(1 - np.maximum(0, l - 1.5) / 1.1, 0, 1); pb = _e((lw + .5) / .5); c = np.asarray(w) * (1 - pb) + np.array((1, .30, .15), np.float32) * pb
        for a, b in ((0, 1), (1, 2), (2, 0)): S(Q[:, a], Q[:, b], v, .011, c)
        H = (np.sin(C[:, 0] * 3.1 + 1) + np.sin(C[:, 1] * 2.7 + C[:, 2] * 3.3) + np.cos(C[:, 2] * 4.1 - C[:, 0] * 2)) > .55          # daratan: kepingan berisi
        for f in (.25, .5, .75): a = Q[H, 0] + (Q[H, 1] - Q[H, 0]) * f; b = Q[H, 2] + (Q[H, 1] - Q[H, 2]) * f; S(a, b, v[H] * .75, .010, c * .5 + PUTIH * .5)
        if 0 < lw < .8: T(C * (.2 + lw * 1.7), (1 - lw / .8), .030, PUTIH)
    elif j == "serbu":
        n = int(k.get("n", 34)); z = np.random.default_rng(8).random((n, 6)); Rp = 1.02; zp = .98; mr = np.array((1, .24, .14), np.float32); az = (z[:, 0] * 1.5 - .25) * math.pi; el = (z[:, 1] - .18) * 1.15; D = np.stack([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el) * .9, np.sin(el)], 1); D /= np.linalg.norm(D, axis=1)[:, None]; per = 1.25 + z[:, 2] * .8; f = (t / per + z[:, 3]); f = np.where(f < 0, 0, f % 1); H = np.array((0, 0, zp)) + D * (Rp, Rp, 1.12)
        m = f < .55; x = (f / .55)[:, None]; j0 = 3.4 * (1 - x ** 1.25); P = H + D * j0; e = np.minimum(.16 + 3.2 * .10, .42)
        S(P[m], (P + D * e)[m], (np.clip(f / .12, 0, 1))[m], .020, mr); S(P[m], (P + D * e * .35)[m], (np.clip(f / .12, 0, 1))[m], .030, np.array((1, .62, .40), np.float32))
        g = (f - .55) * per; q = (~m) & (g < .55)          # terpental: percikan dan riak di pelindung
        for s in range(6):
            a = z[:, 4] * 6.3 + s * 1.05; U = np.cross(D, (0, .3, 1.)); U /= np.linalg.norm(U, axis=1)[:, None]; V_ = np.cross(D, U); W = U * np.cos(a)[:, None] + V_ * np.sin(a)[:, None]; l = np.maximum(g, 0)[:, None]; p0 = H + D * l * .7 + W * l * 1.5 - np.array((0, 0, 2.0)) * l ** 2; p1 = H + D * (l - .05) * .7 + W * (l - .05) * 1.5 - np.array((0, 0, 2.0)) * l ** 2; S(p0[q], p1[q], (1 - g / .55)[q], .011, np.array((1, .55, .30), np.float32))
        for i in np.where(q)[0]:
            a = np.linspace(0, PI2, 25); U = np.cross(D[i], (0, .3, 1.)); U /= np.linalg.norm(U); V_ = np.cross(D[i], U)
            for dl in (0, .10):
                R_ = (g[i] - dl) * 1.25
                if R_ <= 0: continue
                O = D[i] + (U * np.cos(a)[:, None] + V_ * np.sin(a)[:, None]) * R_; O /= np.linalg.norm(O, axis=1)[:, None]; garis(O * (Rp, Rp, 1.12) + (0, 0, zp), (1 - g[i] / .55) * .95, .012)
        for m in range(8): a = np.linspace(.0, math.pi, 30); O = np.stack([np.cos(a) * Rp, a * 0, np.sin(a) * 1.12], 1); O = _rz(O, m * math.pi / 8 + t * .12) * (1, 1, 1) + (0, 0, zp - .0); garis(np.where(O[:, 2:] < 0, O * (1, 1, 0), O), .16 * (.7 + .3 * math.sin(t * 2 + m)), .006)
    elif j == "pulih":
        a = np.linspace(0, PI2, 81); hx, hz = np.sin(a) ** 3, (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16; rt = np.array([(.02, .36), (.13, .20), (-.09, .04), (.12, -.14), (-.08, -.34), (.07, -.56), (.0, -.94)]); bk = float(_e(lw / .35)) * (1 - float(_e((lw - 1.35) / 1.1))) if lw > 0 else 0.; sb = float(_e((lw - 1.9) / .7)) if lw > 0 else 0.; f = (t * 1.05) % 1; dt = 1 + .07 * math.exp(-((f - .1) / .05) ** 2) + .04 * math.exp(-((f - .3) / .06) ** 2); g = .30 * math.sin(t * .8); u = _e(t / .8); mr = np.array((1, .30, .22), np.float32); bt = lambda z: np.interp(-z, -rt[:, 1], rt[:, 0])
        for s in (-1, 1):
            put = s * bk * .24; c_, s_ = math.cos(put), math.sin(put)
            def ltk(P): P = np.asarray(P, float).copy(); x, zz = P[:, 0], P[:, 2] + .9; P[:, 0], P[:, 2] = x * c_ + zz * s_ + s * bk * .07, -x * s_ + zz * c_ - .9; return _rz(P * .62 * dt, g)
            for y in np.linspace(-1, 1, 9):
                q = math.sqrt(1 - y * y * .96); H = np.stack([hx * q, a * 0 + y * .34, hz * q], 1); sisi = (H[:, 0] - bt(H[:, 2])) * s >= -.02; A_, B_ = ltk(H[:-1]), ltk(H[1:]); S(A_, B_, (sisi[:-1] & sisi[1:]) * u * (.30 + .70 * (abs(y) < .1)), .017 if abs(y) < .1 else .008, mr)
            G_ = np.stack([np.interp(np.linspace(0, 6, 40), range(7), rt[:, 0]), np.zeros(40) - .05, np.interp(np.linspace(0, 6, 40), range(7), rt[:, 1])], 1); garis(ltk(G_), u * (bk * .9 + sb), .012 + .010 * sb, PUTIH if sb < .2 else np.array((1, .74, .30), np.float32))
        if sb > 0:
            z = rg.random((60, 4)); x = (t * .5 + z[:, 0]) % 1; b = z[:, 1] * 6; P = np.stack([np.interp(b, range(7), rt[:, 0]) * .62 + (z[:, 2] - .5) * x * .9, (z[:, 3] - .5) * x * .5 - .05, np.interp(b, range(7), rt[:, 1]) * .62 + x * .35], 1); T(P, sb * (1 - x), .012, np.array((1, .78, .36), np.float32))
    elif j == "lingkar":
        N = 96; a = np.linspace(0, PI2, N + 1); z = rg.random((N, 5)); u = _e((t * .62 - z[:, 0] * .55) / .75)[:, None]
        for R_, q, v in ((1., .030, 1.), (.93, .010, .55), (1.07, .010, .55)):
            A = np.stack([np.cos(a) * R_, a * 0, np.sin(a) * R_], 1); J = (z[:, 1:4] - .5) * (5.0, 2.6, 4.0) * (1 - u); pt_ = (1 - u[:, 0]) * (z[:, 4] - .5) * 9; M = (A[:-1] + A[1:]) / 2; h = (A[1:] - A[:-1]) / 2; h = np.stack([h[:, 0] * np.cos(pt_) - h[:, 2] * np.sin(pt_), h[:, 1], h[:, 0] * np.sin(pt_) + h[:, 2] * np.cos(pt_)], 1) * 1.02; S(M + J - h, M + J + h, np.clip(t / .5, 0, 1) * v * (.55 + .45 * u[:, 0]), q)
        jd = float(_e((t - 1.9) / .8)); al = (t * .32) % 1; b = (a[:-1] / PI2 - al) % 1; A = np.stack([np.cos(a) * 1., a * 0 - .01, np.sin(a)], 1); S(A[:-1], A[1:], jd * np.clip(1 - b * 5, 0, 1), .034, PUTIH)          # kilau berjalan di lingkar yang sudah utuh
        for m in range(72): q = PI2 * m / 72; l = .09 + .07 * math.sin(t * 1.9 + m * 2.1) + (.16 if m % 6 == 0 else 0); R1 = 1.15; S([(math.cos(q) * R1, 0, math.sin(q) * R1)], [(math.cos(q) * (R1 + l), 0, math.sin(q) * (R1 + l))], jd * .55, .010)
    elif j == "gema":
        ah = np.array(k.get("arah", (0, 1, 0)), float); cp = float(k.get("capai", 2.4)); ah /= np.linalg.norm(ah); U = np.cross(ah, (0, .01, 1.)); U /= np.linalg.norm(U); V_ = np.cross(U, ah); a = np.linspace(0, PI2, 41); z = rg.random((40, 2))
        for m in range(int(t / .34) + 1):
            l = t - m * .34; x = l * 1.55; R_ = .07 + x * .16
            if m * .34 > d - .9: break
            if x < cp: garis(ah * x + (U * np.cos(a)[:, None] + V_ * np.sin(a)[:, None]) * R_, min(1, l / .15) * (1 - .45 * x / cp), .013)
            elif x < cp + 1.1: q = (x - cp) / 1.55; b = a[:-1]; P = ah * (cp - q * .5) + (U * np.cos(b)[:, None] + V_ * np.sin(b)[:, None]) * (R_ + q * .5 * z[:, :1]) - np.array((0, 0, 2.2)) * q * q * (.5 + z[:, 1:]); S(P, P + (.03, 0, .02), 1 - q / .71, .012, np.array((1, .40, .26), np.float32))
