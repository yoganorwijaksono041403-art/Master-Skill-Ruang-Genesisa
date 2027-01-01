"""LAMBANG BERGAMBAR (tanpa huruf atau angka): bentuk cahaya 3D yang hidup di dalam lokasi, dipakai lewat grafis_ruang: {jenis: sayap, pos, r, warna}.
  jampasir  waktu yang habis · matahari  awal baru · kupu  perubahan · burung  kebebasan · sayap  kekuatan · roda  kerja keras · gunung  tantangan dan jalan ke puncak
  kompas  arah, kepercayaan · teratai  ketenangan · jantung  kesehatan, kasih · dna  tubuh · api  emosi · otak  pikiran · pohon  makna yang bertumbuh"""
import math
import numpy as np
import lambang_diri as LD
JENIS = ("jampasir", "matahari", "kupu", "burung", "sayap", "roda", "gunung", "kompas", "teratai", "jantung", "dna", "api", "otak", "pohon", *LD.JENIS)
PI2 = 2 * math.pi
_e = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))
def _rz(P, a): c, s = math.cos(a), math.sin(a); P = np.asarray(P, float); return np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1)
def _rx(P, a): c, s = math.cos(a), math.sin(a); P = np.asarray(P, float); return np.stack([P[:, 0], P[:, 1] * c - P[:, 2] * s, P[:, 1] * s + P[:, 2] * c], 1)
def _ry(P, a): c, s = math.cos(a), math.sin(a); P = np.asarray(P, float); return np.stack([P[:, 0] * c + P[:, 2] * s, P[:, 1], -P[:, 0] * s + P[:, 2] * c], 1)


def _mulus(P, n=6, tutup=True):
    """kurva halus (Catmull-Rom) melewati titik kendali 2D"""
    P = np.asarray(P, float); m = len(P); O = []
    for i in range(m if tutup else m - 1):
        a, b, c, e = (P[(i + q) % m] if tutup else P[min(max(i + q, 0), m - 1)] for q in (-1, 0, 1, 2)); u = np.arange(n)[:, None] / n; O.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u ** 2 + (3 * b - a - 3 * c + e) * u ** 3))
    return np.concatenate(O + ([] if tutup else [P[-1:]]))
_ATAS = _mulus([(.02, .02), (.10, .26), (.30, .54), (.58, .70), (.76, .62), (.72, .38), (.58, .16), (.30, .01)]); _BAWAH = _mulus([(.02, -.02), (.28, -.03), (.52, -.14), (.58, -.34), (.44, -.52), (.32, -.72), (.24, -.50), (.10, -.24)])
_OTAK = _mulus([(-.64, -.06), (-.68, .14), (-.58, .36), (-.34, .52), (-.04, .58), (.28, .54), (.54, .38), (.66, .14), (.62, -.08), (.44, -.18), (.20, -.17), (.02, -.24), (-.20, -.33), (-.46, -.27)], 9)
_LIPAT = [_mulus(q, 6, False) for q in ([(-.60, .10), (-.44, .20), (-.46, .34), (-.30, .32), (-.28, .46)], [(-.52, -.10), (-.34, .02), (-.30, .16), (-.14, .14), (-.16, .32), (.00, .34), (.00, .50)], [(-.44, -.20), (-.20, -.10), (.02, .00), (.24, .04), (.44, .00)], [(.10, .10), (.12, .26), (.26, .26), (.24, .44)], [(.30, .14), (.40, .28), (.52, .20), (.56, .04)], [(-.16, -.22), (.04, -.12), (.24, -.08), (.40, -.10)], [(-.06, .06), (.06, .16), (-.02, .24)])]


def ruas(j, k, t, d, r, w, rg, add):
    """menambah garis cahaya untuk jenis j lewat add(A, B, terang, tebal, warna)"""
    if j in LD.JENIS: return LD.ruas(j, k, t, d, r, w, rg, add)
    ms = float(_e(t / .5) * _e((d - t) / .5)); lj = float(k.get("tumbuh", 1.0)); G = lambda a, b=1.0: float(_e((t * lj - a) / b))
    def L(P, v=1.0, tb=.010, c=w, u=None, tutup=False):          # untai garis; u = seberapa jauh sudah tergambar (0..1)
        P = np.asarray(P, float); P = np.concatenate([P, P[:1]]) if tutup else P; n = len(P) - 1; q = np.ones(n) if u is None else np.clip(u * 1.15 - np.linspace(0, 1, n), 0, .15) / .15; add(P[:-1] * r, P[1:] * r, ms * q * np.broadcast_to(v if np.ndim(v) == 0 or len(v) == n else np.append(v, v[:1])[:n], (n,)), tb * max(.35, r), c)
    def T(P, v=1.0, tb=.02, c=w): P = np.asarray(P, float) * r; add(P, P + .001, ms * np.asarray(v, float), tb * max(.35, r), c)
    def lingkar(q, z=0, n=40, a0=0.): a = np.linspace(0, PI2, n + 1) + a0; return np.stack([np.cos(a) * q, np.sin(a) * q, a * 0 + z], 1)
    puth = np.array((1, .96, .86), np.float32); merah = np.array((1, .30, .20), np.float32)
    if j == "jampasir":
        g = t * .35; jr = lambda z: .035 + .36 * np.sin(np.clip(np.abs(z) / .8, 0, 1) * math.pi / 2) ** 1.35; Z = np.linspace(-.8, .8, 34); tb_ = G(0, 1.0)
        for m in range(12): a = PI2 * m / 12 + g; L(np.stack([np.cos(a) * jr(Z), np.sin(a) * jr(Z), Z], 1), .30 + .30 * max(0, -math.sin(a)), .007, u=tb_)
        for z in (-.86, -.80, .80, .86): L(lingkar(.46, z), tb_, .016)
        for m in range(4): a = PI2 * m / 4 + g; L([(math.cos(a) * .43, math.sin(a) * .43, -.83), (math.cos(a) * .43, math.sin(a) * .43, .83)], .9 * tb_, .018)
        h = float(np.clip((t - .5) / max(.5, d - 1.1), 0, 1)); q = rg.random((420, 3)); ats = .62 * (1 - h) + .02; z = q[:, 0] ** .6 * ats; rr = jr(z) * .92 * np.sqrt(q[:, 1]); a = q[:, 2] * PI2 + g; T(np.stack([np.cos(a) * rr, np.sin(a) * rr, z], 1), tb_ * .85, .012)          # pasir atas
        nb = int(420 * h); tg = .10 + .52 * h; f = q[:nb, 0]; rr = .36 * (1 - f) * np.sqrt(q[:nb, 1]); T(np.stack([np.cos(a[:nb]) * rr, np.sin(a[:nb]) * rr, -.78 + f * tg], 1), .95, .012) if nb else None
        f = (np.arange(26) / 26 + t * 1.6) % 1; T(np.stack([.012 * np.sin(f * 40), f * 0, .02 - f * (.78 - tg * .8)], 1), (0 < h < 1) * 1.0, .013, puth)
    elif j == "matahari":
        u = G(0, 1.4); z = -.55 + .55 * u
        for q in np.linspace(.06, .42, 9): L(lingkar(q, 0)[:, [0, 2, 1]] + (0, 0, z), (.95 if q > .41 else .28) * u, .014 if q > .41 else .008)
        for m in range(28):
            a = PI2 * m / 28 + t * .12; p = .16 + .13 * (m % 2) + .04 * math.sin(t * 2.3 + m * 1.7); e = np.array((math.cos(a), 0, math.sin(a))); L([e * .50 + (0, 0, z), e * (.50 + p * u) + (0, 0, z)], .9 * u, .012)
        f = (rg.random(70) + t * .22) % 1; a = rg.random(70) * PI2; T(np.stack([np.cos(a) * (.5 + f * .9), 0 * a, np.sin(a) * (.5 + f * .9) + z], 1), (1 - f) * u, .013)
    elif j in ("kupu", "burung"):
        n = int(k.get("n", 5 if j == "kupu" else 15)); q = rg.random((n, 6))
        for i in range(n):
            bs = (1.0 if i == 0 and j == "kupu" else (.20 if j == "kupu" else .34) + .2 * q[i, 5]); tt = t - q[i, 4] * (.5 if i else 0); v = float(np.clip(tt / .4, 0, 1))
            if v <= 0: continue
            if j == "kupu":
                kp = 1.05 * math.sin(tt * (8.5 - 2 * bs) + q[i, 0] * 9) * (.75 + .25 * math.sin(tt * 1.3)) + .15; ps = np.array((.16 * math.sin(tt * 1.1), 0, .10 * math.sin(tt * 1.9))) if i == 0 else np.array((((i % 2) * 2 - 1) * (.75 + .5 * q[i, 0]) + .20 * math.sin(tt * 1.4 + i), (q[i, 1] - .5) * .9, (q[i, 2] - .5) * 1.3 + tt * .16 + .12 * math.sin(tt * 2.3 + i * 2)))
                at, bw = _ATAS, _BAWAH
                for sg in (-1, 1):
                    for lb, c in ((at, w), (bw, np.array((1, .55, .30), np.float32))):
                        for s_, vv in ((1, 1.0), (.74, .5), (.48, .35)): P = np.stack([sg * lb[:, 0] * s_ * math.cos(kp), -np.abs(lb[:, 0]) * s_ * math.sin(kp), lb[:, 1] * s_], 1); L(_ry(_rz(P, .35 * math.sin(tt * .8 + i)), .25 * math.sin(tt + i)) * bs + ps, v * vv, .011, c)
                        for m in (9, 14, 19, 24, 30): P = np.array([(0, 0, 0), (sg * lb[m, 0] * math.cos(kp), -lb[m, 0] * math.sin(kp), lb[m, 1])]); L(_ry(_rz(P, .35 * math.sin(tt * .8 + i)), .25 * math.sin(tt + i)) * bs + ps, v * .5, .007, c)
                L(np.array([(0, 0, -.20), (0, 0, .16)]) * bs + ps, v, .030, puth); L(np.array([(0, 0, .16), (.07, 0, .30), (.12, 0, .33)]) * bs + ps, v, .007, puth); L(np.array([(0, 0, .16), (-.07, 0, .30), (-.12, 0, .33)]) * bs + ps, v, .007, puth)
            else:
                a = math.sin(tt * (6 + 3 * q[i, 0]) + i * 1.7); ps = np.array(((q[i, 0] - .5) * 1.5 + tt * .30, (q[i, 1] - .5) * 1.0, (q[i, 2] - .5) * .9 + tt * .20 + .03 * a)); s_ = .26 * bs * 1.8
                for sg in (-1, 1): L(np.array([(0, 0, 0), (sg * .45, .04, .22 + .30 * a), (sg * .75, .08, .26 + .42 * a), (sg * 1.1, .14, .10 + .62 * a)]) * s_ + ps, v, .014); L(np.array([(sg * .06, .12, -.03), (sg * .5, .16, .10 + .28 * a), (sg * 1.1, .14, .10 + .62 * a)]) * s_ + ps, v * .6, .009)
                L(np.array([(-.10, 0, -.06), (.16, 0, .06)]) * s_ + ps, v, .020, puth)
    elif j == "sayap":
        bk = G(0, 1.1); kp = .10 * math.sin(t * 2.1) * bk
        for sg in (-1, 1):
            n = 17
            for i in range(n):
                f = i / (n - 1); a = math.radians(-58 + 128 * f ** .85) * bk - (1 - bk) * 1.25 + kp * (.4 + f); ak = np.array((.10 + .52 * f ** .9 * bk, .10, .10 + .30 * math.sin(f * math.pi * .62) * bk)); pj = (.42 + .62 * math.sin(math.pi * (.18 + .72 * f))) * (.35 + .65 * bk); s_ = np.linspace(0, 1, 13); lk = -.30 * s_ ** 2 * (1 - f * .5); ar = np.array((math.cos(a), math.sin(a))); no = np.array((-ar[1], ar[0]))
                P = np.stack([ak[0] + pj * (s_ * ar[0] + lk * no[0]), ak[1] + .10 * s_, ak[2] + pj * (s_ * ar[1] + lk * no[1])], 1); lb = .050 * np.sin(np.clip(s_ * 1.05, 0, 1) * math.pi) ** .6; Q0, Q1 = P.copy(), P.copy(); Q0[:, 0] += no[0] * lb; Q0[:, 2] += no[1] * lb; Q1[:, 0] -= no[0] * lb; Q1[:, 2] -= no[1] * lb; m = np.array((sg, 1, 1)); u = G(.03 * i, .6); L(P * m, .75, .009, puth, u); L(Q0 * m, .9, .009, u=u); L(Q1 * m, .5, .007, u=u)
                if i % 2 == 0 and i > 2: s2 = P[:6] * m; L(s2 * (.86, 1, .92) + (0, -.03, .03), .6, .012, u=u)
        q = rg.random((46, 3)); f = (q[:, 0] + t * .20) % 1; T(np.stack([(q[:, 1] - .5) * 2.6, 0 * f, .5 - f * 1.3 + (q[:, 2] - .5) * .5], 1), bk * np.sin(f * math.pi) * .8, .012)
    elif j == "roda":
        def gigi(R, n, a, c, z, u):
            th = np.linspace(0, PI2, n * 8 + 1); s_ = np.clip(np.sin(th * n) * 3, -1, 1); q = R + .045 * s_; P = np.stack([np.cos(th + a) * q, th * 0, np.sin(th + a) * q], 1) + c
            for y, vv in ((-.05, 1.0), (.05, .4)): L(P + (0, y, 0), vv, .013, z, u)
            X = P[::4]; add((X + (0, -.05, 0)) * r, (X + (0, .05, 0)) * r, ms * .45 * u, .007 * r, z)
            for f, vv in ((.72, .7), (.22, 1.0)): L(np.stack([np.cos(th) * R * f, th * 0 - .05, np.sin(th) * R * f], 1) + c, vv, .011, z, u)
            for m in range(6): e = np.array((math.cos(a + m * PI2 / 6), 0, math.sin(a + m * PI2 / 6))); L([e * R * .22 + c + (0, -.05, 0), e * R * .72 + c + (0, -.05, 0)], .8 * u, .012, z)
        s0 = t * .9; gigi(.42, 16, s0, np.array((-.34, 0, 0)), w, G(0, .7)); gigi(.263, 10, -s0 * 1.6 + .31, np.array((.375, 0, .06)), np.array((1, .52, .28), np.float32), G(.15, .7)); gigi(.21, 8, -s0 * 2 + .2, np.array((-.02, 0, .555)), puth, G(.3, .7))
        n = 40; q = rg.random((n, 3)); f = (q[:, 0] + t * 1.9) % 1; a = -.5 + (q[:, 1] - .5) * 1.5; vx, vz = np.cos(a) * .9, np.sin(a) * .9 + .5; p = lambda x: np.stack([.105 + vx * x * .7, q[:, 2] * -.2 * x, .02 + vz * x * .7 - .75 * x * x], 1); add(p(f) * r, p(np.maximum(0, f - .05)) * r, ms * (1 - f) ** 1.5, .013 * r, np.array((1, .80, .45), np.float32))
    elif j == "gunung":
        n = 72; X = np.linspace(-1.35, 1.35, n); tg = lambda x, y: (.98 * np.exp(-((x - .05) / .30) ** 2 - (y / .42) ** 2) + .52 * np.exp(-((x + .68) / .26) ** 2 - ((y + .1) / .36) ** 2) + .60 * np.exp(-((x - .74) / .27) ** 2 - ((y - .1) / .36) ** 2)) * (1 + .13 * np.sin(x * 17 + y * 9) + .08 * np.sin(x * 37 - y * 21))
        for i, y in enumerate(np.linspace(-.55, .5, 15)): u = G(.04 * i, .9); z = tg(X, y) * u; add(np.stack([X, X * 0 + y, z], 1)[:-1] * r, np.stack([X, X * 0 + y, z], 1)[1:] * r, ms * u * (.20 + .8 * np.clip(z[1:] * 1.5, 0, 1)) * (1 - .4 * i / 15), .009 * r, w)
        s_ = np.linspace(0, 1, 46); xp = .05 + (1 - s_) * .34 * np.sin(s_ * 15); yp = -.62 + .60 * s_; zp = np.maximum(tg(xp, yp), 0) + .02; P = np.stack([xp, yp, zp], 1); u = float(np.clip((t - .7) / max(.6, d * .5), 0, 1)); L(P, 1.0, .018, puth, u); i = int(u * 45); T(P[i:i + 1], 1.4, .06, puth)
        fl = _e((u - .9) / .1)
        if fl > 0: b = P[-1]; L([b, b + (0, 0, .30)], fl, .014, puth); Y = np.linspace(0, 1, 9); [L(np.stack([b[0] + Y * .24, 0 * Y + b[1], b[2] + .30 - h_ + .022 * np.sin(Y * 7 - t * 9) * Y], 1), fl, .012, merah) for h_ in (0, .035, .07, .105, .14)]
    elif j == "kompas":
        mr = -.42 + .10 * math.sin(t * .9); F = lambda P: _rx(np.asarray(P, float)[:, [0, 1, 2]], math.pi / 2 + mr); u = G(0, .8)
        for q, vv, tb in ((.62, 1, .020), (.57, .5, .008), (.36, .4, .007)): L(F(lingkar(q, 0, 72)), vv, tb, u=u)
        a = np.arange(48) / 48 * PI2; p = np.stack([np.cos(a), np.sin(a), a * 0], 1); s_ = np.where(np.arange(48) % 12 == 0, .42, np.where(np.arange(48) % 4 == 0, .48, .52))[:, None]; add(F(p * s_) * r, F(p * .56) * r, ms * u * .9, .009 * r, w)
        for m in range(8):
            a = m * PI2 / 8; q = .34 if m % 2 == 0 else .20; e, f_ = np.array((math.cos(a), math.sin(a), 0)), np.array((math.cos(a + .39), math.sin(a + .39), 0)); g_ = np.array((math.cos(a - .39), math.sin(a - .39), 0)); L(F([f_ * .085, e * q, g_ * .085]), .55 * u, .008)
        an = math.pi / 2 + 2.6 * math.exp(-t * 1.15) * math.cos(t * 5.2) + .03 * math.sin(t * 3); e, no = np.array((math.cos(an), math.sin(an), .0)), np.array((-math.sin(an), math.cos(an), 0)); zz = np.array((0, 0, .06))
        for f in np.linspace(-1, 1, 7): L(F([no * .055 * f + zz, e * .50 + zz]), u, .011, merah); L(F([no * .055 * f + zz, -e * .50 + zz]), .8 * u, .010, puth)
        T(F([zz]), u, .06, puth)
    elif j == "teratai":
        for lp, (n, pj, bk0) in enumerate(((8, .44, .22), (10, .62, .72), (12, .74, 1.18))):
            bk = bk0 * (.30 + .70 * G(.05 * lp, 1.0)) + .06 + .035 * math.sin(t * 1.3 + lp)
            for m in range(n):
                a = PI2 * m / n + lp * .3 + t * .10; s_ = np.linspace(0, 1, 15); lb = .19 * pj / .6 * np.sin(np.clip(s_ ** .85, 0, 1) * math.pi) ** .85; ti = bk * (1 + .35 * s_); x = pj * s_ * np.sin(ti) + .04; z = pj * s_ * np.cos(ti); u = G(.05 * lp + .01 * m, .45); dp = .45 + .55 * max(0, -math.sin(a)); c = np.array(((1, .86, .60), (1, .66, .46), (1, .48, .40))[lp], np.float32)
                for f, vv in ((-1, 1), (1, 1), (0, .45), (-.5, .28), (.5, .28)): L(_rz(np.stack([x, lb * f, z + abs(f) * lb * .25], 1), a), vv * dp, .010 if abs(f) == 1 else .006, c, u)
        L(lingkar(.95 + .05 * math.sin(t * 1.3), -.04, 60), .4 * G(.6), .008); q = rg.random((34, 3)); f = (q[:, 0] + t * .22) % 1; a = q[:, 1] * PI2 + t * .5; T(np.stack([np.cos(a) * .20 * (1 + f), np.sin(a) * .20 * (1 + f), .15 + f * 1.0], 1), np.sin(f * math.pi) * G(.8), .014, puth)
    elif j == "jantung":
        f = (t * 1.15) % 1; dt = 1 + .13 * math.exp(-((f - .10) / .05) ** 2) + .07 * math.exp(-((f - .30) / .06) ** 2); a = np.linspace(0, PI2, 61); hx, hz = np.sin(a) ** 3, (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16; g = .55 * math.sin(t * .9); c = np.array(k.get("warna", (1, .32, .24)), np.float32); u = G(0, .8)
        for i, y in enumerate(np.linspace(-1, 1, 11)): s_ = math.sqrt(max(0, 1 - y * y)) ** .8; L(_rz(np.stack([hx * s_, a * 0 + y * .42, hz * s_], 1) * .62 * dt, g), .28 + .72 * (abs(y) < .1), .016 if abs(y) < .1 else .008, c, u)
        for m in range(0, 60, 4): y = np.linspace(-1, 1, 11); s_ = np.sqrt(np.clip(1 - y * y, 0, 1)) ** .8; L(_rz(np.stack([hx[m] * s_, y * .42, hz[m] * s_], 1) * .62 * dt, g), .30 * u, .007, c)
        for q in (0, .5): x = (f + q) % 1; L(np.stack([hx, a * 0, hz], 1) * .62 * (1.05 + .75 * x), (1 - x) ** 1.6 * .7 * u, .009, c)
    elif j == "dna":
        n = 90; z = np.linspace(-.95, .95, n); g = t * 1.1; a = z * 5.6 + g; u = G(0, 1.1); A, B = (np.stack([np.cos(a + q) * .34, np.sin(a + q) * .34, z], 1) for q in (0, math.pi)); L(A, 1, .020, w, u); L(B, 1, .020, np.array((.45, .78, 1), np.float32), u); i = np.arange(2, n - 2, 4); vv = np.clip(u * 1.2 - np.linspace(0, 1, len(i)), 0, .2) / .2; m = (A[i] + B[i]) / 2; add(A[i] * r, m * r, ms * vv * .75, .012 * r, w); add(m * r, B[i] * r, ms * vv * .75, .012 * r, np.array((.45, .78, 1), np.float32)); T(A[i], vv * 1.1, .040); T(B[i], vv * 1.1, .040, np.array((.45, .78, 1), np.float32))
    elif j == "api":
        n = 44; q = rg.random((n, 4)); s_ = np.linspace(0, 1, 16)
        for i in range(n):
            x0 = (q[i, 0] - .5) * .95; tg = (1.15 - 1.5 * abs(x0)) * (.62 + .38 * math.sin(t * (5 + 4 * q[i, 1]) + i)) * G(0, .7); y0 = (q[i, 2] - .5) * .5; x = x0 * (1 - .75 * s_ ** 1.3) + .10 * s_ * np.sin(s_ * 6 - t * (6 + 2 * q[i, 3]) + q[i, 3] * 6); P = np.stack([x, y0 * (1 - s_), s_ * tg], 1)
            for a, b, c in ((0, 6, (1, .88, .50)), (5, 11, (1, .55, .18)), (10, 16, (1, .22, .10))): L(P[a:b], .55 * (1 - .4 * (a / 15)), .020 * (1 - a / 26), np.array(c, np.float32))
        f = (q[:, 1] + t * (.5 + .4 * q[:, 2])) % 1; T(np.stack([(q[:, 0] - .5) * .9 + .1 * np.sin(f * 9 + q[:, 3] * 6), 0 * f, .3 + f * 1.3], 1), (1 - f), .014, np.array((1, .62, .25), np.float32))
    elif j == "otak":
        g = .50 * math.sin(t * .6); u = G(0, 1.0); biru = np.array((.55, .78, 1), np.float32); m = np.arange(len(_OTAK)); no = np.roll(_OTAK, -1, 0) - np.roll(_OTAK, 1, 0); no = np.stack([no[:, 1], -no[:, 0]], 1) / np.maximum(np.linalg.norm(no, axis=1), 1e-6)[:, None]; tp = _OTAK + no * (.026 * np.abs(np.sin(m * math.pi / 7)))[:, None]
        for y in (-.30, -.18, 0, .18, .30):
            s_ = math.sqrt(1 - (y / .40) ** 2); X = tp * s_ + (0, .06 * (1 - s_)); dn = np.exp(-((((m / len(m)) - t * .35 - y) % 1) - .5) ** 2 / .004); P = _rz(np.stack([X[:, 0], X[:, 0] * 0 + y, X[:, 1]], 1), g); L(P, (1.0 if y == 0 else .34) + .8 * dn, .016 if y == 0 else .008, w, u, True)
        for i, X in enumerate(_LIPAT):
            nq = len(X); dn = np.exp(-(((np.arange(nq) / nq - (t * .8 + i * .37) % 1.4) / .10) ** 2))[1:]
            for y, vv in ((-.24, 1.0), (.0, .35)): L(_rz(np.stack([X[:, 0] * .92, X[:, 0] * 0 + y * np.sqrt(np.clip(1 - (X[:, 0] / .75) ** 2, 0, 1)), X[:, 1] * .92], 1), g), vv * (.55 + 1.2 * dn), .012, w if i % 2 else biru, u)
        for i in range(6): a = np.linspace(-.2, math.pi + .2, 16); q_ = .20 - .030 * i; L(_rz(np.stack([.42 + q_ * np.cos(a) * 1.05, 0 * a - .08, -.24 - q_ * np.sin(a) * .85], 1), g), .7 * u, .009, w)
        for i in range(4): z = np.linspace(-.22, -.66, 8); L(_rz(np.stack([.10 + i * .035 + .10 * (z + .22) * -1, z * 0, z], 1), g), .7 * u, .011, biru)
        q = rg.random((26, 3)); f = (q[:, 0] + t * .8) % 1; a, b = q[:, 1] * PI2, (q[:, 2] - .3) * 1.8; e = np.stack([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)], 1); add(e * (.70 + .35 * f)[:, None] * r, e * (.74 + .35 * f)[:, None] * r, ms * u * (1 - f), .010 * r, puth)
    elif j == "pohon":
        tm = float(np.clip(t / max(.8, min(2.4, d * .5)), 0, 1)); D_ = []; Q = np.random.default_rng(int(k.get("benih", 5)))
        def cabang(p, ar, pj, tk, lv, mu):
            if lv > 6: D_.append((p, mu)); return
            u = float(np.clip((tm * 1.15 - mu) / .16, 0, 1)); s_ = np.linspace(0, 1, 5)[:, None]; bl = np.array((Q.normal(0, .10), Q.normal(0, .08), 0)); goy = np.array((.012 * lv * math.sin(t * 1.5 + lv + p[0] * 3), 0, 0)); P = p + ar * pj * s_ + bl * pj * s_ * (1 - s_) + goy * s_; uj = P[-1]
            if u > 0: L(p + (P - p) * u, .95 if lv < 3 else .75, tk, w)
            for q in range(2 if lv else 3): a = (q - (.5 if lv else 1)) * (.95 + Q.uniform(-.2, .2)); b = Q.uniform(-.7, .7); e = _ry(np.array([ar]), a)[0] + (0, b * .55, .10); cabang(uj, e / np.linalg.norm(e), pj * Q.uniform(.70, .82), tk * .68, lv + 1, mu + .135)
        cabang(np.array((0., 0, 0)), np.array((0, 0, 1.)), .40, .046, 0, 0.0); X = np.array([q[0] for q in D_]); M = np.array([q[1] for q in D_]); T(X, np.clip((tm * 1.15 - M) / .10, 0, 1) * (.7 + .3 * np.sin(t * 3 + X[:, 0] * 20)), .034, np.array((1, .80, .42), np.float32))
        for i in range(7): a = PI2 * i / 7 + .3; s_ = np.linspace(0, 1, 8); L(np.stack([np.cos(a) * s_ * .42, np.sin(a) * s_ * .30, .05 * (1 - s_) ** 2 + 0 * s_], 1), .6 * (1 - .0 * a), .016, u=G(0, .5))
        f = (Q.random(20) + t * .13) % 1; i = Q.integers(0, len(X), 20); T(X[i] * (1, 1, 1 - f)[0] + np.stack([.15 * np.sin(f * 8 + i), 0 * f, -f * X[i][:, 2] * .9], 1), np.sin(f * math.pi) * (tm > .9), .020)
