"""SUASANA mode film: dialog + ambience + Foley sintetis orisinal -> hasil/audio_<adegan>.wav (48 kHz, 24 bit). Tanpa musik kecuali diminta.

film.yaml, per adegan:
  suasana: kafe | jalan_malam | ruang | kantor | taman | hujan | hening      atau  [[kafe, -38], [jalan_malam, -46]]   (dB RMS)
  foley: [{pada: "kata:2:kopi", bunyi: cangkir, gain: .1, pan: .2}, {pada: "awal:0-2.6", bunyi: mobil_datang, sampai: "awal:1-1"}]
  musik: [{mulai: 0, suasana: sedih}]      # HANYA bila pengguna meminta musik; perlu fluidsynth + FluidR3_GM
Langkah kaki dibuat otomatis dari `gerak`, jadi selalu selaras dengan orang yang terlihat berjalan.
"""
import math, subprocess
import numpy as np, soundfile as sf
import jalur
from jalur import P, ASET
from sfx_dasar import SR, T, bp, lp, hp, nz, verb, norm, modes, pad, mk
import audio_sync as AS

M = None; R = np.random.default_rng(1)
def st(x): return x if x.ndim == 2 else np.stack([x, x], 1)
def db(x): return 10 ** (x / 20)
def put(x, t, g=1.0, pan=0.0):
    i = int(max(0, t) * SR); x = st(np.asarray(x)); j = min(len(M), i + len(x))
    if j > i: M[i:j] += x[:j - i] * g * np.array([1 - max(0, pan) * .7, 1 + min(0, pan) * .7])
cangkir = lambda: verb(norm(modes((1900, 3150, 4700), (38, 52, 70), (1, .5, .25), .25), .4), .5, .15)
geser = lambda: verb(norm(bp(nz(.55), 180, 900) * (.6 + .4 * np.sin(T(.55) * 190)) * np.sin(np.pi * T(.55) / .55) ** 1.2, .5), .5, .15)
def napas(keluar=True): d = 1.5 if keluar else .8; q = T(d); return verb(norm((bp(nz(d), 500, 2600) if keluar else bp(nz(d), 900, 3800)) * np.sin(np.pi * (q / d) ** (.6 if keluar else 1.3)) ** 1.5, .4), .4, .08)
def pintu_mobil(tutup):
    if tutup: d = .7; q = T(d); return verb(norm(modes((62, 118, 205, 380), (11, 16, 24, 40), (1.3, 1, .5, .25), d) + bp(nz(d), 160, 1400) * np.exp(-q * 42) * .9 + bp(nz(d), 1500, 4200) * np.exp(-q * 85) * .2, .8), .6, .14)
    return verb(norm(pad((modes((520, 1240, 2300), (55, 70, 90), (1, .6, .3), .18) + bp(nz(.18), 700, 3200) * np.exp(-T(.18) * 75) * .8, 0), (modes((330, 860), (45, 60), (.6, .3), .15), .07), (bp(nz(.5), 140, 620) * np.sin(np.pi * T(.5) / .5) ** 2 * .22, .10)), .6), .5, .12)
def bmw_datang(t0, tmati):
    """BMW enam silinder: terdengar dari kejauhan, mendekat, turun gigi + letupan, raungan pendek saat berhenti, langsam, lalu dimatikan.
    Energi utama dipindah ke 200-3500 Hz supaya terdengar di speaker ponsel, bukan hanya dengung bas."""
    import suara_mobil as B      # tanpa Blender: hanya sintesis knalpot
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


# -------------------------------------------------------------------- suasana
def _rms(x, d): return x / (np.sqrt((x ** 2).mean()) + 1e-9) * db(d)
def _kafe(n):
    p = jalur.RG / "assets/cache/amb_kafe.wav"; p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists(): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ASET / "sfx/amb_kafe.mp3"), "-ar", str(SR), "-ac", "2", str(p)], check=True)
    a = sf.read(p)[0]; f = int(1.5 * SR); L = len(a) - f; o = np.zeros((n + len(a), 2)); w = np.ones(len(a)); w[:f] = np.linspace(0, 1, f) ** .5; w[-f:] = np.linspace(1, 0, f) ** .5; i = 0
    while i < n: o[i:i + len(a)] += a * w[:, None]; i += L
    return o[:n]
def _kota(n):
    tk = np.arange(0, n / SR + 5, 4.0); k = np.interp(np.arange(n) / SR, tk, R.uniform(.55, 1.2, len(tk))); return np.stack([lp(R.standard_normal(n), 320) + .25 * bp(R.standard_normal(n), 400, 1400) for _ in (0, 1)], 1) * k[:, None]
def _ruang(n, ac=.5): q = np.arange(n) / SR; return np.stack([lp(R.standard_normal(n), 420) + ac * .25 * bp(R.standard_normal(n), 700, 2600) for _ in (0, 1)], 1) + ac * .02 * np.sin(2 * np.pi * 100 * q)[:, None]
def _dasar(k): return lambda n: st(np.interp(np.arange(n) / SR, np.arange(int(n / SR * AS.SR) + 2) / AS.SR, np.r_[AS.ambience(k, n / SR + .1), np.zeros(int(n / SR * AS.SR) + 2)][:int(n / SR * AS.SR) + 2]))
SUASANA = dict(kafe=(_kafe, -30), jalan_malam=(_kota, -41), ruang=(lambda n: _ruang(n, .25), -52), kantor=(lambda n: _ruang(n, 1.0), -47), taman=(_dasar("kota"), -42), hujan=(_dasar("rain"), -36), malam=(_dasar("malam"), -44), ramai=(_dasar("ramai"), -36), angin=(_dasar("wind"), -40), hening=(lambda n: _ruang(n, 0), -62))
FOLEY = dict(cangkir=cangkir, kursi=geser, napas=lambda: napas(True), tarik_napas=lambda: napas(False), pintu_mobil_buka=lambda: pintu_mobil(False), pintu_mobil_tutup=lambda: pintu_mobil(True))
def bunyi(n):
    if n in FOLEY: return FOLEY[n]()
    try: return mk(n)
    except KeyError: pass
    x = AS.sfx2(n) if hasattr(AS, "sfx2") else None
    if x is None or not len(x): raise SystemExit(f"bunyi '{n}' tidak ada (lihat references/film-mode.md)")
    return np.interp(np.arange(int(len(x) / AS.SR * SR)) / SR, np.arange(len(x)) / AS.SR, x)


def buat(pg):
    """pg: Panggung adegan. Menulis hasil/audio_<id>.wav dan lembar isyarat hasil/cue_<id>.md"""
    global M, R
    a, d = pg.a, pg.d; n = int(round(a.END * SR)); M = np.zeros((n + SR * 4, 2)); R = np.random.default_rng(len(a.L) + 7); CUE = []; su = d.get("suasana", "ruang"); su = [[su, None]] if isinstance(su, str) else su
    for nm, g in su: f, b = SUASANA[nm]; g = b if g is None else g; put(_rms(f(n), g), 0); CUE.append((0, "sepanjang adegan", f"suasana {nm}", f"{g} dB RMS"))
    lantai = d.get("lantai", "langkah")
    for g in d.get("gerak") or []:          # langkah kaki mengikuti orang yang terlihat berjalan; jarak & posisi menentukan kekerasan & stereo
        t0 = a.t(g["mulai"]); q0 = g.get("dari", d["tokoh"][g["s"]]["pos"]); v = float(g.get("laju", 1.0)); L = math.dist(q0, g["ke"]); t1 = min(t0 + L / v, a.END); sela = .72 / v / 1.36; t = t0 + sela * .4; j = 0
        while t < t1 - .05: x = q0[0] + (g["ke"][0] - q0[0]) * (t - t0) / max(L / v, .1); put(mk(lantai), t, float(g.get("gain_langkah", .15)) * R.uniform(.8, 1.1), float(np.clip(x / 3, -.7, .7))); t += sela * R.uniform(.97, 1.03); j += 1
        CUE.append((t0, f"{g['s']} berjalan", f"{j} langkah ({lantai})", "otomatis"))
    for f in d.get("foley") or []:
        t = a.t(f["pada"]); g = float(f.get("gain", .2))
        if f["bunyi"] == "mobil_datang": bmw_datang(t, a.t(f["sampai"]))
        else: put(bunyi(f["bunyi"]), t, g, float(f.get("pan", 0)))
        CUE.append((t, f.get("aksi", "-"), f["bunyi"], f"gain {g}"))
    EF = M; M = np.zeros_like(EF); redam = np.ones(len(M)); rv = float(d.get("gema", .07))
    for i, q in enumerate(a.L):
        f = P / "suara" / a.id / f"{i:02d}.wav"
        if not f.exists(): raise SystemExit(f"suara belum ada: {f} (jalankan tahap suara)")
        y, sr = sf.read(f); assert sr == SR, f; pan = 0.0
        if q["s"] in d["tokoh"]: xs = [pg.pos(k, q["a"])[0] for k in d["tokoh"]]; pan = float(np.clip((pg.pos(q["s"], q["a"])[0] - np.mean(xs)) * .16, -.16, .16))
        put(st(y) if q["s"] == "N" or q["batin"] else verb(y, .5, rv, 4500), q["a"], 1.0, pan); u = int(q["a"] * SR); redam[max(0, u - 6000):u + len(y) + 9000] = .66
    w = np.ones(9601) / 9601; redam = np.convolve(np.pad(redam, 4800, "edge"), w, "valid"); X = M + EF * redam[:, None]
    if d.get("musik"):
        import musik_film; ms = musik_film.buat([(a.t(m["mulai"]), m["suasana"]) for m in d["musik"]], a.END, str(P / f"hasil/_musik_{a.id}")); ms = st(ms)[:len(X)]; k = np.where(redam < .8, db(-9), 1.0); k = np.convolve(np.pad(k, 4800, "edge"), w, "valid"); X[:len(ms)] += _rms(ms, float(d.get("musik_db", -29))) * k[:len(ms), None]; CUE += [(a.t(m["mulai"]), "-", f"musik {m['suasana']}", "turun 9 dB di bawah dialog") for m in d["musik"]]
    X = X[:n]; e = int(.35 * SR); X[:e] *= np.linspace(0, 1, e)[:, None]; e = int(float(d.get("tutup", .5)) * SR)
    if e: X[-e:] *= np.linspace(1, 0, e)[:, None]
    X *= min(1.0, .98 / (np.abs(X).max() + 1e-9))          # jangan pernah memotong puncak di sini; kekerasan akhir diatur tahap rakit
    (P / "hasil").mkdir(exist_ok=True); sf.write(P / f"hasil/audio_{a.id}.wav", X, SR, subtype="PCM_24")
    (P / f"hasil/cue_{a.id}.md").write_text(f"# Audio cue sheet adegan {a.id}\n\n| Waktu | Aksi | Bunyi | Catatan campuran |\n|---|---|---|---|\n" + "".join(f"| {t:.2f} | {x} | {b} | {c} |\n" for t, x, b, c in sorted(CUE)))
    print(f"[audio] adegan {a.id}: {a.END:.2f} dtk, puncak {20 * np.log10(np.abs(X).max() + 1e-9):.1f} dBFS")
