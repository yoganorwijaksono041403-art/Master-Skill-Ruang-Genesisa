"""SUASANA mode film: dialog + ambience + Foley sintetis orisinal -> hasil/audio_<adegan>.wav (48 kHz, 24 bit). Tanpa musik kecuali diminta.

film.yaml, per adegan:
  suasana: kafe | jalan_malam | ruang | kantor | taman | hujan | hening      atau  [[kafe, -38], [jalan_malam, -46]]   (dB RMS)
  foley: [{pada: "kata:2:kopi", bunyi: cangkir, gain: .1, pan: .2}, {pada: "awal:0-2.6", bunyi: mobil_datang, sampai: "awal:1-1"}]
  musik: [{mulai: 0, suasana: sedih}]      # HANYA bila pengguna meminta musik; perlu fluidsynth + FluidR3_GM
Langkah kaki dibuat otomatis dari `gerak`, jadi selalu selaras dengan orang yang terlihat berjalan.
"""
import math, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
import jalur
from jalur import P, ASET
from sfx_dasar import SR, T, bp, lp, hp, nz, verb, norm, modes, pad, mk
import audio_sync as AS

import lambang as LB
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
def pintu_kafe():
    """gagang ditekan, daun pintu kaca mendorong udara, engsel berderit tipis"""
    d = 1.5; q = T(d); u = np.clip(q / 1.1, 0, 1); hembus = bp(nz(d), 120, 900) * np.sin(np.pi * u) ** 1.6 * .5; f = 340 + 60 * np.sin(q * 5); derit = np.sin(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(q * 160)) * np.sin(np.pi * u) ** 3 * .05
    return verb(norm(hembus + derit + np.r_[modes((410, 980, 2150), (48, 62, 80), (1, .5, .25), .2), np.zeros(len(q))][:len(q)] * .25, .5), .6, .16)
def tuang_kopi():
    """pompa mesin espresso dan cairan jatuh ke cangkir; nada naik saat cangkir terisi"""
    d = 3.0; q = T(d); g = np.random.default_rng(6); e = np.interp(q, [0, .2, .4, 2.5, 2.75, 3], [0, 0, 1, 1, .15, 0]); gem = np.zeros(len(q))
    for t in np.arange(.35, 2.6, .021):
        i = int((t + g.uniform(0, .012)) * SR); m = int(.03 * SR); f = (650 + 520 * t) * g.uniform(.75, 1.4); w = np.arange(m) / SR; gem[i:i + m] += (np.sin(2 * np.pi * f * w * (1 + 4 * w)) * np.exp(-w * 170) * g.uniform(.2, 1))[:max(0, len(gem) - i)]
    pompa = (np.sin(2 * np.pi * 100 * q) + .5 * np.sin(2 * np.pi * 200 * q + 1)) * np.interp(q, [0, .1, 2.6, 2.75, 3], [0, 1, 1, 0, 0]) * .10
    return verb(norm(gem * .9 + bp(nz(d), 1800, 5200) * e * .16 + lp(pompa, 600), .5), .4, .10)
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
def _pita(n, lo, hi, v): y = sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), R.standard_normal(n + SR // 2))[SR // 2:]; return y / (np.sqrt((y ** 2).mean()) + 1e-9) * v
def _dengung(n, f, v): t_ = np.arange(n) / SR; y = sum(np.sin(2 * np.pi * f * k * t_ + k) * a for k, a in ((1, 1), (2, .6), (3, .25), (4, .3))); return y / np.sqrt((y ** 2).mean()) * v + _pita(n, 80, 900, v * .4)
def _gumam(n, lo, hi, v): x = _kafe(n)[:n]; y = sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0); return y / (np.sqrt((y ** 2).mean()) + 1e-9) * v
def _klik(n, rate, v):
    y = np.zeros(n + 2400)
    for _ in range(int(n / SR * rate)): m = 700; t_ = np.arange(m) / SR; j = int(R.uniform(0, n)); y[j:j + m] += np.sin(2 * np.pi * R.uniform(1700, 3400) * t_) * np.exp(-t_ * 420) * R.uniform(.3, 1)
    return y[:n] * v
def _bip(n, jeda, f, v):
    y = np.zeros(n + SR); m = int(.1 * SR); t_ = np.arange(m) / SR; c = np.sin(2 * np.pi * f * t_) * np.minimum(1, np.minimum(t_ / .008, (.1 - t_) / .02)) * v
    for k in range(int(n / SR / jeda) + 1): j = int(k * jeda * SR); y[j:j + m] += c
    return y[:n]
def _angin(n): return _pita(n, 70, 700, .013) * (.6 + .6 * np.sin(np.arange(n) / SR * .8) ** 2)
# suasana per lokasi (asal: BLACKOUT), dipakai bersama plat `kota:`
def _ombak(n):
    """ombak pecah di pasir: gemuruh rendah yang datang, buih yang surut; dua gelombang bersilang kiri-kanan"""
    t_ = np.arange(n) / SR; Y = []
    for s_ in (0, 1): u = (t_ / 5.2 + .5 * s_ + .06 * np.sin(t_ * .7 + s_)) % 1; e1 = np.exp(-((u - .30) / .13) ** 2); e2 = np.where(u > .28, np.exp(-(u - .28) * 5.5), 0) * np.clip((u - .28) * 14, 0, 1); Y.append(_pita(n, 60, 420, 1.0) * (.22 + e1) + _pita(n, 900, 6500, .55) * (.10 + e2))
    a, b = Y; return np.stack([a + .45 * b, b + .45 * a], 1)
LOKASI = dict(pantai=(_ombak, -38), bursa=(lambda n: _gumam(n, 200, 3000, .016) + st(_dengung(n, 60, .004) + _klik(n, 9, .045)), -34), brankas=(lambda n: st(_dengung(n, 50, .006)), -48), studio=(lambda n: st(_pita(n, 90, 700, .0035)), -50), toko=(lambda n: _gumam(n, 200, 2200, .006) + st(_dengung(n, 100, .0035)), -40),
    pabrik=(lambda n: st(_dengung(n, 48, .010) + _pita(n, 200, 1800, .004)), -36), kantor_ramai=(lambda n: _gumam(n, 200, 2200, .003) + st(_pita(n, 70, 520, .005) + _klik(n, 5, .03)), -42), bank=(lambda n: _gumam(n, 160, 3200, .014) + st(_pita(n, 60, 600, .006)), -38), server=(lambda n: st(_dengung(n, 118, .012) + _pita(n, 300, 3500, .010)), -36),
    gudang=(lambda n: st(_pita(n, 60, 600, .006) + _dengung(n, 50, .004)), -44), rumah_sakit=(lambda n: st(_pita(n, 80, 500, .004) + _dengung(n, 100, .002) + _bip(n, .95, 980, .02)), -44), bandara=(lambda n: _gumam(n, 150, 2400, .013) + st(_pita(n, 60, 420, .007)), -38), pelabuhan=(lambda n: st(_pita(n, 60, 600, .012) + _dengung(n, 36, .007) + _angin(n) * .5), -38),
    stasiun=(lambda n: _gumam(n, 180, 2600, .012) + st(_pita(n, 60, 350, .006)), -38), koridor=(lambda n: _gumam(n, 150, 1500, .006) + st(_pita(n, 80, 500, .004)), -44))
SUASANA = dict(kafe=(_kafe, -30), jalan_malam=(_kota, -41), ruang=(lambda n: _ruang(n, .25), -52), kantor=(lambda n: _ruang(n, 1.0), -47), taman=(_dasar("kota"), -42), hujan=(_dasar("rain"), -36), malam=(_dasar("malam"), -44), ramai=(_dasar("ramai"), -36), angin=(_dasar("wind"), -40), hening=(lambda n: _ruang(n, 0), -62), **LOKASI)
FOLEY = dict(cangkir=cangkir, pintu_kafe=pintu_kafe, tuang_kopi=tuang_kopi, kursi=geser, napas=lambda: napas(True), tarik_napas=lambda: napas(False), pintu_mobil_buka=lambda: pintu_mobil(False), pintu_mobil_tutup=lambda: pintu_mobil(True))
def _luncur(): d = 1.0; q = T(d); return verb(norm(bp(nz(d), 700, 2600) * (q / d) ** 1.5 * np.exp(-((q - d) * 5).clip(0)), .10), .5, .2)
def _ledak(r=9): d = 1.5; q = T(d); return verb(norm(lp(nz(d), 190) * np.exp(-q * 4.2) + .25 * bp(nz(d), 200, 900) * np.exp(-q * 9), .42 * (r / 10) ** .5), 1.3, .45)
def _kretek(d=1.5): q = T(d); x = np.zeros(len(q)); r = np.random.default_rng(3); [x.__setitem__(slice(i, i + 90), x[i:i + 90] + r.normal(size=len(x[i:i + 90])) * np.exp(-np.arange(len(x[i:i + 90])) / 22) * r.uniform(.2, 1)) for i in (r.random(70) ** 1.4 * (len(q) - 100)).astype(int)]; return verb(norm(bp(x, 1200, 7000), .07), .9, .35)
def _kilau(d=1.7): q = T(d); return verb(norm(bp(nz(d), 1800, 7500) * np.sin(np.pi * q / d) ** 2 * .35 + sum(np.sin(2 * np.pi * f * q) * np.exp(-((q - t0).clip(0)) * 3.2) * (q > t0) * .16 for f, t0 in ((1318, .15), (1760, .38), (2217, .62), (2637, .9))), .075), 1.4, .45)
def _detik(): return verb(norm(modes((2100, 3400), (90, 130), (1, .5), .12), .10), .5, .2)
def _jantung(): q = T(.42); return norm(np.sin(2 * np.pi * 52 * q) * np.exp(-q * 16) + .7 * np.sin(2 * np.pi * 46 * (q - .17)) * np.exp(-(q - .17).clip(0) * 17) * (q > .17), .16)
def _kepak(): d = .26; q = T(d); return norm(bp(nz(d), 260, 1900) * np.sin(np.pi * (q / d) ** .6) ** 2, .07)
def _gigi(): return norm(modes((640, 1480, 2350), (60, 80, 110), (1, .6, .3), .10), .05)
def _desir(d): q = T(d); return norm(bp(nz(d), 3200, 9000) * np.sin(np.pi * q / d) ** .5, .045)
def lambang(j, t0, t1):
    """bunyi lambang bergambar, seirama gerak yang terlihat -> nama bunyi"""
    L = max(.3, t1 - t0)
    if j == "jantung": [put(_jantung(), t0 + (n + .08) / 1.15, 1.0) for n in range(int((L - .2) * 1.15) + 1)]; return "detak jantung"
    if j in ("sayap", "burung", "kupu"): [put(_kepak(), t0 + .15 + n * dict(sayap=.75, burung=.52, kupu=.40)[j], dict(sayap=1.0, burung=.6, kupu=.35)[j], (-1) ** n * .35) for n in range(int((L - .3) / dict(sayap=.75, burung=.52, kupu=.40)[j]) + 1)]; put(_kilau(), t0 + .1, .6); return "kepak sayap"
    if j == "roda": [put(_gigi(), t0 + .1 + n * .17, .8 if n % 2 else 1.0, .2) for n in range(int((L - .2) / .17))]; return "roda gigi"
    if j == "jampasir": put(_desir(L), t0, 1.0); put(_kilau(), t0 + .1, .7); return "pasir berdesir"
    if j == "api": put(_kretek(L), t0, 1.2); put(norm(lp(nz(L), 300) * np.sin(np.pi * T(L) / L) ** .6, .05), t0, 1.0); return "api menyala"
    put(_kilau(), t0 + .1, 1.0); return "kilau halus"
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
    for nm, g in su:
        if nm not in SUASANA: raise SystemExit(f"suasana '{nm}' tidak ada; pilihan: {', '.join(sorted(SUASANA))}")
        f, b = SUASANA[nm]; g = b if g is None else g; put(_rms(f(n), g), 0); CUE.append((0, "sepanjang adegan", f"suasana {nm}", f"{g} dB RMS"))
    for i, z in enumerate(a.SH):          # suasana milik plat: tiap lokasi berbunyi sendiri, bersilang halus di potongan
        q = pg.film.get("plat", {}).get(z["plat"], {}).get("suasana")
        if not q: continue
        b = a.SH[i + 1]["t"] if i + 1 < len(a.SH) else a.END; t0 = max(0, z["t"] - .18)
        for nm, g in ([[q, None]] if isinstance(q, str) else q):
            if nm not in SUASANA: raise SystemExit(f"suasana '{nm}' tidak ada; pilihan: {', '.join(sorted(SUASANA))}")
            f, bw = SUASANA[nm]; L_ = b + .18 - t0; y = _rms(f(int(L_ * SR)), bw if g is None else g); m = min(len(y) // 2, int(.34 * SR)); e = np.ones(len(y)); e[:m] = np.sin(np.linspace(0, np.pi / 2, m)); e[-m:] = np.cos(np.linspace(0, np.pi / 2, m)); put(y * (e[:, None] if y.ndim == 2 else e), t0); CUE.append((t0, f"lokasi {z['plat']}", f"suasana {nm}", f"{bw if g is None else g} dB RMS"))
    for q in d.get("kembang_api") or []:          # bunyi menyusul cahaya: ledakan jauh, tidak mengejutkan
        t0 = a.t(q["pada"]); pn = float(np.clip(q["pos"][0] / 40, -.8, .8)); put(_luncur(), t0 - 1.0, .8, pn); put(_ledak(q.get("r", 9)), t0 + .32, 1.0, pn); put(_kretek(2.6 if (q.get("teks") or q.get("bentuk")) else 1.5), t0 + .55, 1.0, pn); CUE.append((t0, "kembang api", "luncur, ledakan jauh, gemeretak", "menyusul .32 dtk"))
    for q in d.get("grafis_ruang") or []:
        t0, t1 = a.t(q.get("mulai", 0)), a.t(q.get("sampai", "tamat")); j = q["jenis"]
        if j in ("angka", "susun", "orbit", "jalur", "tanjakan"): put(_kilau(), t0 + .1, 1.0); CUE.append((t0, f"grafis {j}", "kilau halus", ""))
        if j in LB.JENIS: CUE.append((t0, f"lambang {j}", lambang(j, t0, min(t1, a.END)), "seirama gerak"))
        if j == "jam": [put(_detik(), t, .8 if n % 2 else 1.0) for n, t in enumerate(np.arange(t0 + .3, t1 - .3, .5))]; CUE.append((t0, "grafis jam", "detik jam", ""))
        if j == "kertas": [put(norm(bp(nz(.16), 900, 5200) * np.sin(np.pi * T(.16) / .16) ** 1.4, .05), t0 + .4 + n * .42, 1.0, (-1) ** n * .4) for n in range(int((t1 - t0 - .6) / .42))]; CUE.append((t0, "lembar kertas", "kertas tertiup", ""))
    lantai = d.get("lantai", "langkah")
    for k in d["tokoh"]:          # langkah kaki dibunyikan tepat saat telapak yang terlihat mendarat; posisi menentukan stereo
        for g in pg.gerak(k):
            if g["J"]: W = [z[0] for z in g["J"].S[2:]]
            else: v = float(g.get("laju", 1.0)); lr = g.get("cara") == "lari"; v = math.dist(g["q0"], g["q1"]) / (g["b"] - g["a"]); W = list(np.arange(g["a"] + (.1 if lr else .2), g["b"] - .05, 90.67 / 50 * float(d["tokoh"][k].get("tinggi", 1)) / v / 2 if lr else .72 / v / 1.36))
            W = [t for t in W if 0 <= t < a.END]
            for t in W: put(mk(lantai), t, float(g.get("gain_langkah", .15)) * R.uniform(.8, 1.1), float(np.clip(pg.pos(k, t)[0] / 3, -.7, .7)))
            CUE.append((g["a"], f"{k} berjalan", f"{len(W)} langkah ({lantai})", "otomatis, saat telapak mendarat"))
    for i, z in enumerate(a.SH):          # mobil: suara dari laju yang sama dengan gambar, otomatis
        q = pg.film.get("plat", {}).get(z["plat"], {}); b = a.SH[i + 1]["t"] if i + 1 < len(a.SH) else a.END
        if "mobil" in q:
            import suara_mobil as SM; y = SM.suara(q["mobil"], q.get("jalan", "A"), 10 + i)[:int((b - z["t"]) * SR)]; put(_rms(y, float(q.get("suara_db", -21))), z["t"]); CUE.append((z["t"], f"{q['mobil']} melaju", f"mesin {q['mobil']}, ban, angin", "otomatis, laju = gambar"))
        elif q.get("urutan") == "datang" and not any(f["bunyi"] == "mobil_datang" for f in d.get("foley") or []): bmw_datang(z["t"], max(z["t"] + 3.4, b - .3)); CUE.append((z["t"], "BMW datang", "knalpot enam silinder", "otomatis"))
        elif q.get("urutan") in ("pintu", "tuang"): t = z["t"] + float(z.get("tunda", 0)); nb = dict(pintu="pintu_kafe", tuang="tuang_kopi")[q["urutan"]]; put(FOLEY[nb]()[:int((b - t + .25) * SR)], t, .16); CUE.append((t, f"urutan {q['urutan']}", nb, "otomatis, bersama gambar"))
    for f in d.get("foley") or []:
        t = a.t(f["pada"]); g = float(f.get("gain", .2))
        if f["bunyi"] == "mobil_datang": bmw_datang(t, a.t(f["sampai"]))
        else: put(bunyi(f["bunyi"]), t, g, float(f.get("pan", 0)))
        CUE.append((t, f.get("aksi", "-"), f["bunyi"], f"gain {g}"))
    if pg.film.get("bunyi_latar", "penuh") == "bersih":          # hanya narasi, ditambah bunyi nada yang jelas asalnya; tanpa suasana dan bunyi berbahan desis
        M = np.zeros_like(M); CUE = [q for q in CUE if False]
        for q in d.get("grafis_ruang") or []:
            if q["jenis"] == "jantung": t0 = a.t(q.get("mulai", 0)); L = a.t(q.get("sampai", "tamat")) - t0; [put(_jantung(), t0 + (n + .08) / 1.15, .55) for n in range(int((L - .2) * 1.15) + 1)]; CUE.append((t0, "lambang jantung", "detak jantung", "lembut"))
        for q in d.get("kembang_api") or []: t0 = a.t(q["pada"]); put(lp(_ledak(q.get("r", 9)).mean(1), 160), t0 + .32, .16); CUE.append((t0, "kembang api", "dentum jauh", "lembut, tanpa gemeretak"))
    EF = M; M = np.zeros_like(EF); redam = np.ones(len(M)); rv = float(d.get("gema", 0 if pg.film.get("bunyi_latar") == "bersih" else .07))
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
