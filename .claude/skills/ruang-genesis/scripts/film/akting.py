"""AKTING — gerak tokoh berbasis sendi 3D untuk RUANG GENESIS.

Prinsip: satu gerakan satu tujuan. Mata bergerak lebih dulu, lalu kepala, badan, dan tangan.
Tangan menempuh busur di sekitar bahu (bukan garis lurus) dengan profil kecepatan minimum-jerk;
siku dihitung IK 3D dengan kutub tetap sehingga tidak pernah membalik. Telapak kaki terkunci di lantai.
Gerak saat diam, emosi, dan reaksi datang dari hidup.py; berkas ini hanya sendi dan lintasan.
"""
from __future__ import annotations
import math
from dataclasses import replace
from functools import lru_cache
import numpy as np
from animate import YAW_BADAN, rot, skeleton, UPPER_ARM, FOREARM, Pose, GROUND, SHOULDER_W, TORSO, THIGH, SHIN, VIEWS

U_M = 50.0          # satuan rig per meter (tinggi 89 satuan = 1,78 m)
# target tangan (keluar badan, bawah, depan, siku terangkat)
REHAT = (10.2, -0.6, 2.2, 0.0)
SAKU = (9.0, -0.8, 3.4, 30.0)
SAKU_HOODIE = (4.6, -4.6, 7.2, 24.0)
SAKU_KEMBAR = {"saku": SAKU, "hoodie": SAKU_HOODIE}


def mj(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (u * (6 * u - 15) + 10)


def jalur(keys, t):
    """keys = [nilai_awal, (mulai, durasi, nilai), ...] -> nilai pada t (skalar/tuple)"""
    v = np.atleast_1d(np.array(keys[0], float))
    for t0, d, x in keys[1:]:
        if t > t0: v = v + (np.atleast_1d(np.array(x, float)) - v) * mj((t - t0) / d)
    return v if len(v) > 1 else float(v[0])


def busur(keys, t):
    """tangan: interpolasi arah (slerp) dan jarak terhadap bahu -> lintasan melengkung alami"""
    S = np.array([SHOULDER_W, -TORSO + 1.0, 0.0]); cur = np.array(keys[0], float)
    for t0, d, x in keys[1:]:
        if t <= t0: break
        u = mj((t - t0) / d); x = np.array(x, float); a, b = cur[:3] - S, x[:3] - S; la, lb = np.linalg.norm(a), np.linalg.norm(b); a, b = a / la, b / lb
        w = math.acos(float(np.clip(a @ b, -1, 1))); q = a + (b - a) * u if w < 1e-3 else (math.sin((1 - u) * w) * a + math.sin(u * w) * b) / math.sin(w)
        cur = np.concatenate([S + q * (la + (lb - la) * u - min(9.0, 6.5 * w) * math.sin(math.pi * u) ** 2 * .8), [cur[3] + (x[3] - cur[3]) * u]])
    return tuple(float(v) for v in cur)


def kedip(t, waktu):
    """kedipan pada waktu tertentu: menutup cepat, membuka lebih lambat"""
    o = 1.0
    for b in waktu:
        x = t - b
        if 0 <= x < .07: o = min(o, 1 - mj(x / .07))
        elif .07 <= x < .10: o = 0.0
        elif .10 <= x < .24: o = min(o, mj((x - .10) / .14))
    return max(.05, o)


def kaki(p, fL, fR, lepas=0.0):
    """turunkan pinggul secukupnya agar kedua telapak terjangkau; lutut menekuk sendiri"""
    L = THIGH + SHIN - 0.17; kx = VIEWS.get(p.view, 1.0); dy = 0.0
    for (fx, fy), off in ((fL, -3.6), (fR, 3.6)):
        dx = fx - (p.root_dx + off * kx); need = fy - 1 - math.sqrt(max(1.0, L * L - dx * dx)); dy = max(dy, need)
    return replace(p, root_dy=dy + lepas, foot_L=fL, foot_R=fR)


def tangan3d(p, sisi, sh, hd, keluar=5.0):
    """tangan di layar -> target 3D yang terproyeksi tepat di titik yang sama (kontak meja/cangkir tidak bergeser)"""
    y = math.radians(YAW_BADAN.get(p.view, 0.0)) * p.facing; c, s = math.cos(y), math.sin(y); X, Y = rot((hd[0] - sh[0], hd[1] - sh[1]), p.lean); R = UPPER_ARM + FOREARM - .25; S0, S1 = SHOULDER_W, -TORSO + 1.0
    if abs(s) < .2:                                      # tampak depan: kedalaman dari sisa panjang lengan
        w0 = X / max(c, .2); z = max(2.0, min(9.0, .55 * math.sqrt(max(0, R * R - w0 * w0 - Y * Y)))); return (sisi * w0 + S0, Y - .1 * z + S1, z)
    # w2 = (X - w0 c)/s ; cari w0 terdekat ke posisi 'keluar' yang masih terjangkau (selang kuadrat, jadi kontinu)
    pw = sisi * (keluar - S0); f = lambda w0: ((X - w0 * c) / s); g = lambda w0: w0 * w0 + f(w0) ** 2 + (Y - .1 * f(w0)) ** 2 - R * R
    A = 1 + (c / s) ** 2 * 1.01; g0, g1, gm = g(0), g(1), g(-1); A = (g1 + gm) / 2 - g0; Bq = (g1 - gm) / 2; D = Bq * Bq - 4 * A * g0; v = -Bq / (2 * A)
    bt = (X - 3.0 * s) / c; pw = min(pw, bt) if s > 0 else max(pw, bt)      # tangan selalu di depan dada
    w0 = v if D <= 0 else min(max(pw, v - math.sqrt(D) / (2 * A)), v + math.sqrt(D) / (2 * A)); z = f(w0); return (sisi * w0 + S0, Y - .1 * z + S1, z)


def ke3d(p, condong=None):
    """pose 2D lama -> lengan IK 3D. condong: ubah kemiringan badan tanpa menggeser tangan (kontak tetap)"""
    if p.view == "back" or p.arm3_L is not None: return p
    k0 = skeleton(p); hL, hR = k0["armL"][2], k0["armR"][2]; q = replace(p, lean=p.lean if condong is None else condong); k = skeleton(q)
    return replace(q, arm3_L=tangan3d(q, -1, k["shL"], hL), arm3_R=tangan3d(q, 1, k["shR"], hR), pole_L=6.0, pole_R=6.0, fore_L=0.0, fore_R=0.0)


def tokoh(t, view="three_quarter", facing=1, berat=(0.0,), toleh=(0.0,), tunduk=(0.0,), miring=(0.0,), mata=((0.0, 0.0),), kiri=(REHAT,), kanan=(REHAT,), saku_L=None, saku_R=None,
          ekspresi=((0, "tenang"),), kedipan=(1.2,), seed=0, kaki_x=(-4.6, 4.6), prop_R=None, prop_L=None, langkah=None, napas=1.0, condong=(0.0,)):
    """satu frame akting. Semua lintasan memakai format jalur()."""
    w = jalur(list(berat), t); br = math.sin(2 * math.pi * t / (3.9 + (seed % 5) * .23) + seed) * napas; kx = {"front": 1.0, "three_quarter": .80, "side": .4}.get(view, 1.0)
    e = [x for x in ekspresi if t >= x[0]] or [ekspresi[0]]; ek = min(1.0, (t - e[-1][0]) / .45) if len(e) > 1 else 1.0
    lk = jalur(list(mata), t); hL, hR = busur(list(kiri), t), busur(list(kanan), t); ry = -br * .16
    p = Pose(view=view, facing=facing, lean=1.5 * w - facing * jalur(list(condong), t), head_tilt=jalur(list(miring), t) - .9 * w, head_yaw=jalur(list(toleh), t), head_pitch=jalur(list(tunduk), t), look=float(lk[0]), look_y=float(lk[1]),
             shrug_L=-.45 * w - br * .20, shrug_R=.55 * w - br * .20, root_dx=1.7 * w, expression=e[-1][1], expr_from=e[-2][1] if len(e) > 1 and ek < 1 else None, expr_k=ek, eye_open=kedip(t, kedipan),
             arm3_L=(hL[0], hL[1] + ry, hL[2]), arm3_R=(hR[0], hR[1] + ry, hR[2]), pole_L=hL[3], pole_R=hR[3], pocket_L=float(bool(saku_L) and saku_L[0] <= t <= saku_L[1]), pocket_R=float(bool(saku_R) and saku_R[0] <= t <= saku_R[1]), prop_R=prop_R, prop_L=prop_L)
    if langkah is not None: return langkah(p, t)
    p = replace(p, lutut_L=.38 + .34 * max(0, w) - .2 * max(0, -w), lutut_R=.38 + .34 * max(0, -w) - .2 * max(0, w))
    return kaki(p, (kaki_x[0] * kx, GROUND), (kaki_x[1] * kx, GROUND - (.5 if view == "three_quarter" else 0)), .35 + .25 * abs(w))


# ------------------------------------------------------------------ berjalan: jejak kaki direncanakan, badan mengikuti
class Jalan:
    """berjalan sepanjang layar lalu berhenti wajar. x akhir = 0 (satuan rig). arah = +1 ke kanan."""

    def __init__(self, t_henti, n=9, langkah=14.5, tempo=.53, arah=1, henti=(-3.7, 3.7), dari_diam=False):
        self.vx, self.vy = 1.0, 0.0; self.f, self.te = arah, t_henti; hk = {"L": henti[0], "R": henti[1]}; dep, blk = ("R", "L") if arah > 0 else ("L", "R")
        # urutan dari belakang: langkah penutup (kaki belakang merapat), sebelumnya kaki depan mendarat
        S = [(t_henti, blk, hk[blk]), (t_henti - tempo * 1.08, dep, hk[dep])]; x = hk[dep]; tt = t_henti - tempo * 1.08; kk = blk
        for i in range(n): tt -= tempo; x -= arah * (langkah * (.80 if i == 0 else 1.0)); S.append((tt, kk, x)); kk = dep if kk == blk else blk
        self.S = S[::-1]; self.sw = tempo * .74; self.t0 = self.S[1][0]
        if dari_diam:          # langkah pertama berangkat dari sikap berdiri, bukan dari pose melangkah yang membeku
            _, k0, x0 = self.S[0]; k1 = self.S[1][1]; self.S.insert(0, (self.S[0][0] - 99, k1, x0 + (hk[k1] - hk[k0]) * .8))
        T = np.arange(self.t0 - .6, t_henti + 2.0, 1 / 240); fx = np.array([[self._fx(k, t)[0] for k in "LR"] for t in T]).mean(1); g = np.exp(-.5 * (np.arange(-120, 121) / 240 / .15) ** 2); g /= g.sum()
        self.T, self.X = T, np.convolve(np.pad(fx, 120, mode="edge"), g, "valid"); dy = []
        for t, X in zip(T, self.X):
            q = 0.0
            for k, off in (("L", -2.6), ("R", 2.6)): x, y = self._fx(k, t); q = max(q, GROUND - y - 1 - math.sqrt(33.83 ** 2 - min(30, abs(x - X - off)) ** 2))
            dy.append(q)
        g = np.exp(-.5 * (np.arange(-60, 61) / 240 / .055) ** 2); g /= g.sum(); self.DY = np.convolve(np.pad(np.array(dy), 60, mode="edge"), g, "valid")

    def _fx(self, k, t):
        L = [(tt, x) for tt, kk, x in self.S if kk == k]; prev = L[0]
        for tt, x in L[1:]:
            if t < tt - self.sw: break
            if t < tt: u = (t - tt + self.sw) / self.sw; return prev[1] + (x - prev[1]) * mj(u), 2.5 * math.sin(math.pi * u) ** 1.2 * min(1, abs(x - prev[1]) / 20 + .25)
            prev = (tt, x)
        return prev[1], 0.0

    def x(self, t): return float(np.interp(t, self.T, self.X))

    def __call__(self, p, t):
        X = self.x(t); (lx, ly), (rx, ry) = self._fx("L", t), self._fx("R", t); v = (self.x(t + .05) - self.x(t - .05)) / .1; m = min(1.0, abs(v) / 22); s = (lx - rx) * self.f / 14.5
        def ayun(a, k): z = 6.2 * k * m; return (a[0] + .3 * m, a[1] - .035 * z * z - .3 * m, a[2] + z)      # lengan berlawanan dengan kaki
        d = 1 if self.f > 0 else -1
        p = replace(p, root_dx=0.0, lean=p.lean * (1 - m) - self.f * 1.6 * m, arm3_L=ayun(p.arm3_L, -s), arm3_R=ayun(p.arm3_R, s), shrug_L=p.shrug_L + .35 * s * m * d, shrug_R=p.shrug_R - .35 * s * m * d)
        kn = (.38 + .62 * m) * min(1.0, .35 + .65 * abs(self.vx)); ax, bx = (lx - X), (rx - X)
        return replace(p, root_dy=float(np.interp(t, self.T, self.DY)) + .03, lutut_L=kn, lutut_R=kn, foot_L=(ax * self.vx + (1 - abs(self.vx)) * -2.6, GROUND - ly - ax * self.vy), foot_R=(bx * self.vx + (1 - abs(self.vx)) * 2.6, GROUND - ry - bx * self.vy - .15 * (1 - m)))


def lari(p, fase, arah=1, a=13.6, s=.30, vx=1.0, lelah=0.0):
    """siklus lari: fase = jumlah siklus (kiri+kanan). Telapak menapak bergerak mundur dengan laju tetap 2a/s per siklus (= laju tanah), lalu diayun ke depan dengan tumit terangkat."""
    def kaki_(f):
        u = f - math.floor(f)
        if u < s: return a - 2 * a * u / s, 0.0
        w = (u - s) / (1 - s); k = 2 * a * (1 - s) / s; h = (2 * w ** 3 - 3 * w ** 2 + 1) * -a + (w ** 3 - 2 * w ** 2 + w) * -k * .55 + (-2 * w ** 3 + 3 * w ** 2) * a + (w ** 3 - w ** 2) * -k * .55
        return h, (15.0 - 3 * lelah) * math.sin(math.pi * w) ** 1.1 * (1 - .45 * w)
    (lx, ly), (rx, ry) = kaki_(fase), kaki_(fase + .5); dy = 3.3 + .95 * math.cos(4 * math.pi * (fase - s / 2)); q = math.cos(2 * math.pi * (fase - .06))
    dep, blk = np.array((5.2, -17.5, 13.0)), np.array((9.2, -8.5, -3.5)); T = lambda k: tuple(float(v) for v in blk + (dep - blk) * (.5 + .5 * k))
    return replace(p, root_dx=0.0, root_dy=dy, lean=-arah * (6.5 + 2 * lelah), foot_L=(arah * lx * vx - 1.2, GROUND - ly), foot_R=(arah * rx * vx + 1.2, GROUND - ry), lutut_L=1.0, lutut_R=1.0, arm3_L=T(-q), arm3_R=T(q), pole_L=16.0, pole_R=16.0, shrug_L=-.5 * q, shrug_R=.5 * q, coat_wind=-arah * 2.0)


# ------------------------------------------------------------------ berjalan ke tujuan: mendaki, menjauh, mendekat (laju siklus = laju tanah)
SIKLUS_DAKI, SIKLUS_LURUS = 2 * 10.5 / .62, 40.0


def _tapak(f, a, s, angkat):
    u = f - math.floor(f)
    if u < s: return a - 2 * a * u / s, 0.0
    w = (u - s) / (1 - s); return -a + 2 * a * mj(w), angkat * math.sin(math.pi * w) ** 1.15


def mendaki(p, fase, arah=1, miring=.55, berat=.5, tongkat=True):
    """menanjak: telapak menapak di garis lereng, badan condong ke lereng, lutut depan mendorong, tongkat ditancapkan di depan lalu ditinggal di belakang. berat 0..1 = kelelahan"""
    (lx, ly), (rx, ry) = _tapak(fase, 10.5, .62, 7.5), _tapak(fase + .5, 10.5, .62, 7.5); y = lambda x, h: GROUND - miring * x - h
    q = math.cos(2 * math.pi * (fase - .06)); dy = 3.2 + 1.5 * math.cos(4 * math.pi * (fase - .10)) + 1.2 * berat
    fL, fR = (arah * (lx + 1.5), y(lx + 1.5, ly)), (arah * (rx + 1.5), y(rx + 1.5, ry)); lean = -arah * (12 + 6 * berat + 1.6 * math.cos(4 * math.pi * fase))
    dekat = "R" if arah > 0 else "L"; jauh = "L" if arah > 0 else "R"; tx, th = _tapak(fase + .42, 11.0, .62, 5.0); tx += 15.0
    a_t, a_j = (5.0, -14.0 - .35 * th, 13.0 + .28 * (tx - 15)), (8.5, -4.0 - 1.5 * q, 6.0 + 7.0 * q)
    p = replace(p, view="side", facing=arah, root_dx=0.0, root_dy=dy, lean=lean, foot_L=fL, foot_R=fR, lutut_L=1.0, lutut_R=1.0, head_yaw=None, **{f"arm3_{dekat}": a_t, f"arm3_{jauh}": a_j, f"pole_{dekat}": 10.0, f"pole_{jauh}": 12.0}, coat_wind=-arah * 1.4)
    if not tongkat: return replace(p, **{f"arm3_{dekat}": (8.5, -4.0 + 1.5 * q, 6.0 - 7.0 * q)})
    h = skeleton(p)["arm" + dekat][2]; return replace(p, **{f"prop_{dekat}": f"tongkat:{arah * tx - h[0]:.1f}:{y(tx, th) - h[1]:.1f}"})


def lurus(p, fase, menjauh=True):
    """berjalan lurus ke arah tujuan (membelakangi kamera) atau ke arah kamera: lutut terangkat bergantian, pinggul berpindah, lengan berlawanan"""
    s = 1 if menjauh else -1; q = math.cos(2 * math.pi * fase); a = lambda u: max(0.0, math.sin(2 * math.pi * u)) ** 1.2
    l, r = a(fase), a(fase + .5); dy = .9 + .55 * math.cos(4 * math.pi * fase)
    T = lambda k: (7.4 if menjauh else 9.6, -1.4 - .8 * abs(k), 1.2 + 6.5 * k)
    return replace(p, view="back" if menjauh else "front", facing=1, root_dx=1.1 * (r - l), root_dy=dy, lean=.9 * (l - r), head_yaw=None, head_tilt=.5 * (l - r), foot_L=(-3.9, GROUND - 5.2 * l - (0.8 if menjauh else -.6) * q * .8), foot_R=(3.9, GROUND - 5.2 * r + (0.8 if menjauh else -.6) * q * .8),
                   lutut_L=.45, lutut_R=.45, arm3_L=T(s * q), arm3_R=T(-s * q), pole_L=8.0, pole_R=8.0, shrug_L=.4 * q, shrug_R=-.4 * q)
