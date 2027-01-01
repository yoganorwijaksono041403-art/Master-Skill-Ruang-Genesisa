"""Audio film: dialog (bila sudah direkam) + efek & suasana sintetis orisinal, tanpa musik. python audio_film.py <scene> -> hasil/audio_s<n>.wav"""
import sys, os, subprocess, importlib
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parent; SC = sys.argv[1]; sys.argv = ["x", SC]
sys.path.insert(0, str(P.parents[1] / ".claude/skills/ruang-genesis/scripts/blender"))
import soundfile as sf
import sfx_dasar as X
from sfx_dasar import SR, T, bp, lp, hp, nz, verb, norm, modes, pad, mk
S = importlib.import_module("scene1" if SC == "1" else "adegan"); N = int((S.END + .02) * SR); M = np.zeros((N + SR * 4, 2)); R = np.random.default_rng(int(SC))
def st(x): return x if x.ndim == 2 else np.stack([x, x], 1)
def put(x, t, g=1.0, pan=0.0):
    i = int(max(0, t) * SR); x = st(np.asarray(x)); j = min(len(M), i + len(x)); M[i:j] += x[:j - i] * g * np.array([1 - max(0, pan) * .7, 1 + min(0, pan) * .7])
def db(x): return 10 ** (x / 20)
def kafe(t0, t1, g, redam=None):
    p = P / "sfx/amb_kafe.wav"
    if not p.exists(): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / "sfx/amb_kafe.mp3"), "-ar", str(SR), "-ac", "2", str(p)], check=True)
    a = sf.read(p)[0]; n = int((t1 - t0) * SR); f = int(1.5 * SR); L = len(a) - f; o = np.zeros((n + len(a), 2)); w = np.ones(len(a)); w[:f] = np.linspace(0, 1, f) ** .5; w[-f:] = np.linspace(1, 0, f) ** .5; i = 0
    while i < n: o[i:i + len(a)] += a * w[:, None]; i += L
    o = o[:n]; o = np.stack([lp(o[:, k], redam) for k in (0, 1)], 1) if redam else o; put(o / (np.sqrt((o ** 2).mean()) + 1e-9) * db(g), t0)
def kota(g):       # dengung kota malam + lalu lintas jauh yang datang dan pergi
    n = N; k = np.interp(np.arange(n) / SR, np.arange(0, n / SR + 5, 4.0), R.uniform(.55, 1.2, int(n / SR / 4) + 3)[:len(np.arange(0, n / SR + 5, 4.0))]); a = np.stack([lp(R.standard_normal(n), 320) + .25 * bp(R.standard_normal(n), 400, 1400) for _ in (0, 1)], 1) * k[:, None]; put(a / np.sqrt((a ** 2).mean()) * db(g), 0)
def langkah(t0, t1, g=.20, lantai="langkah", sela=.53, pan=0, off=0):
    t = t0 + off
    while t < t1: put(mk(lantai), t, g * R.uniform(.75, 1.1), pan); t += sela * R.uniform(.96, 1.04)
cangkir = lambda: verb(norm(modes((1900, 3150, 4700), (38, 52, 70), (1, .5, .25), .25), .4), .5, .15)
geser = lambda: verb(norm(bp(nz(.55), 180, 900) * (.6 + .4 * np.sin(T(.55) * 190)) * np.sin(np.pi * T(.55) / .55) ** 1.2, .5), .5, .15)
def napas(keluar=True): d = 1.5 if keluar else .8; q = T(d); return verb(norm((bp(nz(d), 500, 2600) if keluar else bp(nz(d), 900, 3800)) * np.sin(np.pi * (q / d) ** (.6 if keluar else 1.3)) ** 1.5, .4), .4, .08)
def pintu_mobil(tutup):
    if tutup: d = .7; q = T(d); return verb(norm(modes((62, 118, 205, 380), (11, 16, 24, 40), (1.3, 1, .5, .25), d) + bp(nz(d), 160, 1400) * np.exp(-q * 42) * .9 + bp(nz(d), 1500, 4200) * np.exp(-q * 85) * .2, .8), .6, .14)
    return verb(norm(pad((modes((520, 1240, 2300), (55, 70, 90), (1, .6, .3), .18) + bp(nz(.18), 700, 3200) * np.exp(-T(.18) * 75) * .8, 0), (modes((330, 860), (45, 60), (.6, .3), .15), .07), (bp(nz(.5), 140, 620) * np.sin(np.pi * T(.5) / .5) ** 2 * .22, .10)), .6), .5, .12)
def bmw_datang(t0, tmati):
    """BMW enam silinder: terdengar dari kejauhan, mendekat, turun gigi + letupan, raungan pendek saat berhenti, langsam, lalu dimatikan.
    Energi utama dipindah ke 200-3500 Hz supaya terdengar di speaker ponsel, bukan hanya dengung bas."""
    import bpy  # noqa: F401  (modul uji_jalan memerlukannya)
    import suara_mobil as B
    d0 = 2.6; D = 11.5; th = 66 / 30; mati = tmati - t0 + d0; d = mati + 1.2; n = int(d * SR); t = np.arange(n) / SR; hal = lambda x, k: np.convolve(np.pad(x, k // 2, "edge"), np.ones(k + 1) / (k + 1), "valid")[:n]
    u = np.clip((t - d0) / th, 0, 1); sisa = np.where(t < d0, D + (d0 - t) * D * 2.1 / th * .92, D * (1 - u) ** 2.1); lp_ = d0 + .25; bl = d0 + th + .10
    rpm = np.interp(t, [0, 1.6, lp_, lp_ + .12, lp_ + .30, lp_ + 1.0, d0 + th, bl, bl + .16, bl + .55, mati, mati + .35], [2300, 2750, 3050, 3550, 3300, 1900, 950, 900, 2900, 900, 860, 200]); beb = np.interp(t, [0, 1.6, lp_, lp_ + .10, lp_ + .4, d0 + th, bl, bl + .10, bl + .35, mati, mati + .25], [.55, .75, .70, .55, .30, .28, .30, .95, .30, .27, 0])
    rpm = hal(rpm, 2400); beb = hal(beb, 1600); y = B.knalpot_bmw(t, np.maximum(rpm, 120), beb, np.ones(n), np.random.default_rng(4))
    let = np.zeros(n); rg = np.random.default_rng(8)          # letupan knalpot saat gas dilepas
    for a, b in ((lp_ + .32, lp_ + 1.25), (bl + .26, bl + .70)):
        x = a
        while x < b: m = int(rg.uniform(.02, .045) * SR); k = int(x * SR); e = np.exp(-np.arange(m) / (m * .25)); let[k:k + m] += bp(rg.normal(0, 1, m), 180, 3200) * e * rg.uniform(.35, .8); x += rg.choice((.055, .08, .12)) * rg.uniform(.8, 1.3)
    z = np.tanh(y * 2.4); L = lambda x: x / (np.sqrt((x[int(1.6 * SR):int((d0 + th) * SR)] ** 2).mean()) + 1e-9); z = .30 * L(bp(z, 45, 150)) + .85 * L(bp(z, 150, 420)) + 1.0 * L(bp(z, 420, 1300)) + .50 * L(bp(z, 1300, 3600)) + .10 * L(bp(z, 3600, 9000)); z = z / np.sqrt((z[int(1.6 * SR):int((d0 + th) * SR)] ** 2).mean())
    lgs = np.sqrt((z[int((bl + .9) * SR):int((mati - .1) * SR)] ** 2).mean()); kj = np.interp(t, [0, bl - .05, bl + .05, bl + .45, bl + .8, d], [1, 1, .52, .52, .34 / lgs, .34 / lgs])          # langsam tetap terdengar
    jauh = np.clip(6 / (sisa + 6), 0, 1) ** 1.25; tj = np.clip((sisa - 4) / 26, 0, 1); z = z * (1 - tj) + lp(z, 900) * tj; v = np.abs(np.gradient(sisa, t)); ban = bp(np.random.default_rng(5).normal(0, 1, n), 600, 5200) * np.clip(v / 11, 0, 1.3) ** 1.3 * .55
    z = 2.2 * np.tanh(z / 2.2)
    y = ((z * kj + let * 1.5) * jauh + ban * jauh ** 1.4) * np.minimum(1, t / 1.3) * np.where(t > mati, np.exp(-(t - mati) * 9), 1) * np.minimum(1, (d - t) / .2); y = verb(y, .5, .10)[:n]; y = y[:, None] if y.ndim == 1 else y; pan = -np.clip(.15 + sisa / 18, 0, .75); put(np.concatenate([y[:, :1], y[:, -1:]], 1) * np.stack([1 - np.maximum(0, pan) * .7, 1 + np.minimum(0, pan) * .7], 1), t0 - d0, db(-9.5))
    put(verb(norm(modes((210, 520, 1180), (26, 40, 60), (1, .6, .3), .3), .4), .5, .12), tmati + .12, .16, -.3)
A, Z, END = S.A, S.Z, S.END
if SC in "123":
    kota(-41 if SC != "3" else -44); kafe(0, END, {"1": -40, "2": -41, "3": -48}[SC], 900)
if SC == "1":
    bmw_datang(S.T_DAT, S.T_PINTU - .02); put(pintu_mobil(False), S.T_PINTU + .10, .60, -.30); put(pintu_mobil(True), A[9] - .42, .55, -.35); langkah(A[9] - 1.15, A[9] - .55, .16, "langkahbasah", .5, -.3)
    for o in (0, .11, .23, .37): langkah(S.T_JALAN + .1, END, .11, "langkahbasah", .53, .1, o)
if SC == "2":
    for o in (0, .12, .25, .39): langkah(0, 1.9, .11, "langkahbasah", .53, -.2, o)
    for o in (0, .17, .3): langkah(S.T_JL + .2, S.T_JL + 3.0, .10, "langkahbasah", .53, -.4, o)
    langkah(S.T_JL + .6, S.T_STOP, .16, "langkahbasah"); [langkah(Z[16] + .7, Z[16] + 2.6, .07, "langkahbasah", .53, -.6, o) for o in (0, .2, .33)]
if SC == "3":
    put(mk("kain"), 4.0, .14); put(mk("saklar"), 6.02, .30, -.1); put(mk("saklar"), 6.16, .20, -.1); q = T(1.9); put(norm(bp(nz(1.9), 300, 1600) * np.exp(-q * .8) * np.minimum(q / .06, 1), .3), 6.18, .10); put(mk("saklar"), 8.0, .22)
    for t in [7.0, 9.9] + [A[i] - 1.0 for i in (2, 5, 9)] + [Z[4] + .4]: put(napas(False), t, .10); put(napas(True), t + 1.5, .12)
    put(napas(True), Z[11] + 1.4, .26); langkah(S.BUANG + .1, S.BUANG + 1.95, .18, "langkahbasah"); put(mk("kain"), S.BUANG + 2.4, .20, -.3); put(mk("saklar"), S.BUANG + 2.6, .12, -.3); langkah(S.BUANG + 3.2, S.BUANG + 6.4, .15, "langkahbasah", .53, -.5)
if SC in "45":
    kafe(0, END, -30); r = R.uniform(0, 1, 60)
    for i, t in enumerate(np.arange(3, END - 6, 7.3)): put(cangkir(), t + r[i % 60] * 3, .05 + .05 * r[(i * 7) % 60], r[(i * 3) % 60] * 1.2 - .6)
    if SC == "4": langkah(S.T_DTG + .1, S.T_DTG + 1.7, .20, "langkah", .53, .45); put(geser(), S.T_DUDUK - .05, .34, .35); put(mk("kain"), S.T_DUDUK + .3, .12, .3)
V = P / f"suara/s{SC}"; pan = dict(R=0, K=.14, D=-.14, G=-.05, N=0); EF = M; M = np.zeros_like(EF); duck = np.ones(len(M))
for i, q in enumerate(S.L):
    f = V / f"{i:02d}.wav"
    if not f.exists(): continue
    y, sr = sf.read(f); assert sr == SR; y = y.mean(1) if y.ndim > 1 else y; jauh = SC == "2" and i in (14, 16)
    if jauh: y = hp(lp(y, 3600), 220) * .55
    put(st(y) if q["s"] == "N" else verb(y, .45 if SC in "123" else .55, .16 if jauh else .05 if SC in "123" else .09, 4500), q["a"], 1.0, -.45 if jauh else pan[q["s"]]); a = int(q["a"] * SR); b = a + len(y); duck[max(0, a - 6000):b + 9000] = .66
w = np.ones(9601) / 9601; duck = np.convolve(np.pad(duck, 4800, "edge"), w, "valid"); M = M + EF * duck[:, None]
M = M[:int(END * SR)]; e = int(.6 * SR); M[:e] *= np.linspace(0, 1, e)[:, None]; e = int((2.2 if SC == "5" else .7) * SR); M[-e:] *= np.linspace(1, 0, e)[:, None]; (P / "hasil").mkdir(exist_ok=True); sf.write(P / f"hasil/audio_s{SC}.wav", np.clip(M, -1, 1), SR, subtype="PCM_24"); print(SC, round(len(M) / SR, 2), "puncak", round(float(np.abs(M).max()), 3), "rms dB", round(20 * np.log10(np.sqrt((M ** 2).mean()) + 1e-9), 1))
