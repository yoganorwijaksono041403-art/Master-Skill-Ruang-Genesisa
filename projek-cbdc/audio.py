import sys
"""Desain suara: VO + SFX prosedural orisinal (tanpa sampel pihak ketiga) + ambience per adegan. TANPA musik."""
import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt, fftconvolve
import edit
SR = 48000; R = np.random.default_rng(11)
T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, 23000)], "band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def nz(d): return R.standard_normal(int(d * SR))
def ir(d, c): t = T(d); return np.stack([bp(R.standard_normal(len(t)), 120, c) * np.exp(-t * 6.9 / d) for _ in range(2)], 1)
def verb(x, d=1.2, wet=.25, c=5000):
    if x.ndim == 1: x = np.stack([x, x], 1)
    h = ir(d, c); h /= np.sqrt((h ** 2).sum(0)) + 1e-9; n = len(x) + len(h) - 1; o = np.zeros((n, 2)); o[:len(x)] = x * (1 - wet * .5)
    for k in (0, 1): o[:, k] += fftconvolve(x[:, k], h[:, k]) * wet
    return o
def sweep(f0, f1, d, k=4): t = T(d); f = f1 + (f0 - f1) * np.exp(-t * k / d); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def modes(fs, dec, amp, d): t = T(d); return sum(a * np.sin(2 * np.pi * f * t + R.random() * 6) * np.exp(-t * k) for f, k, a in zip(fs, dec, amp))
def norm(x, p=.8): return x / (np.abs(x).max() + 1e-9) * p
def pad(*L): n = max(len(a) + int(o * SR) for a, o in L); y = np.zeros(n); [y.__setitem__(slice(int(o * SR), int(o * SR) + len(a)), y[int(o * SR):int(o * SR) + len(a)] + a) for a, o in L]; return y
def mk(k):
    if k == "boom": t = T(2.2); return verb(norm(sweep(75, 32, 2.2) * np.exp(-t * 2.4) + lp(nz(2.2), 140) * np.exp(-t * 5) * 1.2), 2, .3)
    if k == "sub": t = T(1.8); return verb(norm(sweep(62, 36, 1.8) * np.exp(-t * 2.6) * np.minimum(t / .04, 1)), 1.6, .25)
    if k == "whoosh": t = T(.55); e = np.sin(np.pi * np.clip(t / .55, 0, 1)) ** 2; x = nz(.55); y = bp(x, 250, 900) * (1 - t / .55) + bp(x, 700, 2600) * (t / .55); return verb(norm(y * e, .55), .5, .2)
    if k == "slab": t = T(.9); return verb(norm(sweep(130, 42, .9, 9) * np.exp(-t * 8) * 1.2 + bp(nz(.9), 180, 1500) * np.exp(-t * 26) * .9 + bp(nz(.9), 1500, 6000) * np.exp(-t * 14) * (R.random(len(t)) > .93) * 1.4), 1.8, .38, 3500)
    if k == "impact": t = T(.8); return verb(norm(sweep(110, 45, .8, 8) * np.exp(-t * 8) + bp(nz(.8), 200, 1800) * np.exp(-t * 34) * .6), 1.0, .3)
    if k == "stempel": t = T(.35); a = sweep(210, 80, .35, 8) * np.exp(-t * 28) + bp(nz(.35), 300, 2600) * np.exp(-t * 60) * .8; t2 = T(.12); b = bp(nz(.12), 900, 4200) * np.exp(-t2 * 45) * .16; return verb(norm(pad((a, 0), (b, .28))), .5, .16)
    if k == "kain": t = T(1.1); return verb(norm(bp(nz(1.1), 220, 1700) * (np.abs(np.sin(2 * np.pi * 3.6 * t + .4)) ** 4) * np.exp(-t * 1.3), .5), .5, .12)
    if k == "kayu": return verb(norm(pad((modes((310, 520, 890, 1400), (22, 28, 36, 50), (1, .7, .4, .2), .3), 0), (modes((330, 560, 930), (26, 30, 40), (.4, .3, .2), .25), .17), (modes((300, 520), (30, 34), (.2, .1), .2), .31))), .5, .15)
    if k == "palu": return verb(norm(modes((820, 1730, 2950, 4200), (18, 22, 30, 40), (1, .7, .5, .25), .4) + bp(nz(.4), 400, 5000) * np.exp(-T(.4) * 90)), 1.0, .22)
    if k == "koin": return verb(norm(pad(*[(modes((3900 + 300 * j, 5650, 7400), (16, 20, 26), (1, .6, .4), .3) * (.8 ** j), o) for j, o in enumerate((0, .11, .19, .25, .29, .32))]), .5), .6, .18)
    if k == "cincin": return verb(norm(pad((modes((2640, 5300, 7980), (3.2, 4.5, 6), (1, .5, .3), 1.4), 0), (modes((3520, 7050), (3, 4.5), (.7, .35), 1.4), .16)), .5), 1.6, .35)
    if k == "kilau": return verb(norm(pad(*[(modes((f, f * 2.01), (4.5, 7), (1, .3), .9), .065 * j) for j, f in enumerate((1318, 1760, 2217, 2637, 3520))]), .42), 1.8, .45)
    if k == "notif": return verb(norm(pad((modes((880, 1760), (14, 20), (1, .3), .3), 0), (modes((1174, 2349), (12, 18), (1, .3), .4), .1)), .5), .3, .1)
    if k == "gagal": t = T(.7); return verb(norm(pad((np.tanh(2 * np.sin(2 * np.pi * 156 * T(.2))) * np.exp(-T(.2) * 6), 0), (np.tanh(2 * np.sin(2 * np.pi * 110 * T(.5))) * np.exp(-T(.5) * 6), .19)) , .5), .6, .2, 2500)
    if k in ("langkah", "langkahberat", "langkahbasah"):
        t = T(.28); a = sweep(120, 60, .28, 8) * np.exp(-t * 34) + bp(nz(.28), 250, 1500) * np.exp(-t * 48) * .5
        if k == "langkahberat": a = sweep(90, 45, .28, 8) * np.exp(-t * 20) * 1.4 + bp(nz(.28), 700, 4500) * np.exp(-t * 20) * (R.random(len(t)) > .8) * .8
        if k == "langkahbasah": a = a * .6 + bp(nz(.28), 1200, 6500) * np.exp(-((t - .05) / .05) ** 2) * .5
        return verb(norm(a, .6), .4, .12)
    if k == "tik": return verb(norm(modes((2100, 3400, 5200), (70, 90, 120), (1, .6, .4), .08), .5), 1.4, .4)
    if k == "padam": t = T(.8); return verb(norm(lp(nz(.8), 900) * np.exp(-t * 6) * np.minimum(t / .03, 1), .5), .6, .2)
    if k == "ketik": return verb(norm(pad(*[(bp(nz(.05), 900, 5200) * np.exp(-T(.05) * 110) * (.5 + .5 * R.random()), o) for o in np.cumsum(R.uniform(.07, .17, 13))]), .45), .3, .1)
    if k == "senar":
        def ks(f, d):
            n = int(SR / f); b = R.uniform(-1, 1, n); N = int(d * SR); y = np.zeros(N); y[:n] = b
            for i in range(n, N, n): m = min(n, N - i); p = y[i - n:i]; y[i:i + m] = (.5 * (p + np.roll(p, 1)) * .994)[:m]
            return y
        return verb(norm(pad((ks(196, 1.8), 0), (ks(233, 1.7), .13), (ks(294, 1.6), .26)), .5), 1.2, .3)
    if k == "monitor": t = T(.14); return verb(np.sin(2 * np.pi * 980 * t) * np.hanning(len(t)) * .5, .7, .25)
    if k == "pasir": t = T(1.5); return norm(hp(nz(1.5), 3800) * (.6 + .4 * lp(nz(1.5), 9) * 20).clip(0, 1.4) * np.minimum(t / .2, 1) * np.minimum((1.5 - t) / .25, 1), .3)[:, None] * [1, 1]
    if k == "lonceng": return verb(norm(modes((233, 466 * 1.19, 700, 1180, 1870), (.9, 1.3, 1.8, 2.6, 4), (1, .7, .5, .35, .15), 3.2), .6), 2.6, .4)
    if k == "napas": t = T(1.0); return verb(norm(bp(nz(1.0), 350, 2300) * np.sin(np.pi * np.clip(t / .95, 0, 1)) ** 1.6 * np.exp(-t * .8), .45), .4, .1)
    if k == "detak": t = T(.5); f = lambda a: sweep(72, 40, .5, 7) * np.exp(-t * 17) * a; return verb(norm(pad((f(1), 0), (f(.7), .2))), .3, .08)
    if k == "kompas": return verb(norm(pad(*[(modes((3100, 4700), (110, 140), (1, .5), .05), o) for o in (0, .07, .15, .25, .37, .52)]), .4), .5, .15)
    if k == "angkat": t = T(2.0); y = sum(np.sin(2 * np.pi * f * (t + .02 * t * t)) * a for f, a in ((110, 1), (165, .6), (220, .5), (330, .3))); return verb(norm((y * .5 + bp(nz(2.0), 400, 3200) * .5) * np.sin(np.pi * np.clip(t / 2, 0, 1)) ** 1.5, .5), 1.8, .4)
    if k == "tali": t = T(.9); return verb(norm(bp(nz(.9), 300, 1500) * (np.abs(np.sin(2 * np.pi * (9 + 7 * t) * t)) ** 6) * np.sin(np.pi * t / .9) + .25 * sweep(180, 420, .9, 2) * np.sin(np.pi * t / .9) ** 2, .5), .9, .25)
    if k == "kunci": return verb(norm(pad((modes((1450, 2700, 4300, 6100), (22, 28, 36, 48), (1, .7, .5, .3), .4), 0), (sweep(240, 90, .25, 8) * np.exp(-T(.25) * 26), .0), (modes((1900, 3300, 5200), (40, 48, 60), (.6, .4, .3), .2), .09))), .8, .22)
    if k == "saklar": t = T(.12); return verb(norm(pad((modes((950, 2300, 3900), (70, 80, 100), (1, .7, .4), .12) + bp(nz(.12), 800, 5000) * np.exp(-t * 130) * .6, 0), (modes((700, 1800), (80, 95), (.6, .4), .1), .045)), .7), .4, .14)
    if k == "alarm": t = T(1.1); f = np.where((t * 3.6).astype(int) % 2 == 0, 620., 470.); return verb(norm(np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 1.6), .4), 1.0, .3, 2600)
    if k == "pintu": t = T(1.7); return verb(norm(lp(nz(1.7), 260) * np.sin(np.pi * t / 1.7) * 2 + pad((sweep(80, 38, .7, 7) * np.exp(-T(.7) * 6) * 1.2, 1.0))[:len(t)] if False else lp(nz(1.7), 260) * np.sin(np.pi * t / 1.7) * 3 + .3 * np.sin(2 * np.pi * 52 * t) * np.sin(np.pi * t / 1.7)), 2.0, .4, 1800)
    if k == "retak": return verb(norm(pad(*[(bp(nz(.06), 1800, 9000) * np.exp(-T(.06) * 90) * R.uniform(.4, 1), o) for o in np.sort(R.uniform(0, .5, 14))]), .6), .7, .2)
    if k == "batu": t = T(1.4); return verb(norm(lp(nz(1.4), 420) * (.5 + .5 * np.abs(lp(nz(1.4), 18) * 18).clip(0, 1)) * np.sin(np.pi * t / 1.4) * 2 + sweep(60, 40, 1.4) * np.sin(np.pi * t / 1.4) * .5), 1.6, .3, 2200)
    if k == "kertas": t = T(.5); return verb(norm(hp(nz(.5), 1800) * (np.abs(lp(nz(.5), 60)) * 14).clip(0, 1) * np.sin(np.pi * t / .5), .45), .3, .1)
    if k == "padamkan": t = T(.5); return verb(norm(pad((modes((1200, 2600), (90, 110), (1, .5), .08), 0), (sweep(520, 70, .45, 5) * np.exp(-T(.45) * 8) * .7, .02)), .55), .5, .18)
    if k == "servo": t = T(.8); return verb(norm(np.tanh(1.4 * np.sin(2 * np.pi * np.cumsum(260 + 90 * np.sin(np.pi * t / .8)) / SR)) * np.sin(np.pi * t / .8) * .5 + bp(nz(.8), 900, 3200) * .15 * np.sin(np.pi * t / .8), .4), .5, .16, 3500)
    if k == "dengung": t = T(2.2); return verb(norm(sum(np.sin(2 * np.pi * f * t + .4 * np.sin(2 * np.pi * .8 * t)) * g for f, g in ((55, 1), (110.5, .6), (165, .35), (221, .2))) * np.sin(np.pi * t / 2.2)), 1.5, .3, 1500)
    raise KeyError(k)
def st(x): return np.stack([x, np.roll(x, 311)], 1)
def amb(k, d):
    d += .6; t = T(d); n = nz(d)
    wet = lambda g=1: st(hp(lp(n, 7500), 900) * .35 * g + bp(nz(d), 200, 700) * .22 * g) + st((R.random(len(t)) > .9994) * R.random(len(t)) * 6 * g if False else np.zeros(len(t)))
    slow = lambda f, s=0: .5 + .5 * np.sin(2 * np.pi * f * t + s)
    y = st(lp(n, 260) * .5)
    if k == "hujan": y = wet(.8)
    elif k == "hujanlebat": y = wet(1.25)
    elif k == "hujandalam": y = st(lp(n, 1100) * .55)
    elif k == "aula": y = st(lp(n, 170) * .9)
    elif k == "angin": y = st(bp(n, 180, 750) * (.25 + .6 * slow(.31)) + bp(nz(d), 500, 1300) * .2 * slow(.23, 1))
    elif k == "ombak": y = st(bp(n, 150, 2600) * (.12 + .75 * slow(.19, -1.2) ** 3))
    elif k in ("taman", "sore"):
        y = st(bp(n, 200, 1400) * .22)
        for o in np.arange(.3, d - .5, .85): q = T(.12); s = np.sin(2 * np.pi * np.cumsum(3300 + 900 * np.sin(2 * np.pi * 16 * q) + R.uniform(-300, 700)) / SR) * np.hanning(len(q)) * .10; i = int((o + R.uniform(0, .3)) * SR); y[i:i + len(s)] += s[:, None] * [R.uniform(.3, 1), R.uniform(.3, 1)]
    elif k in ("malam", "malamalam"): y = st(lp(n, 230) * .5 + np.sin(2 * np.pi * 4350 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * slow(1.3) ** 3 * (.035 if k == "malam" else .07))
    elif k == "server": y = st(lp(n, 300) * .4 + bp(nz(d), 700, 1500) * .10 + .05 * np.sin(2 * np.pi * 120 * t) + .02 * np.sin(2 * np.pi * 360 * t))
    elif k in ("kafe", "kelas", "kantor", "toko"):
        m = sum(bp(nz(d), f, f * 1.5) * (lp(np.abs(nz(d)), 4) * 1.0) for f in (300, 520, 900)); y = st(m * (.55 if k == "kafe" else .3) + lp(n, 240) * .35)
    elif k == "proyek": y = st(lp(n, 420) * .5 + np.tanh(np.sin(2 * np.pi * 47 * t)) * .05)
    e = np.minimum(1, np.minimum(t / .3, (d - t) / .3)).clip(0, 1); return y * e[:, None]
def main():
    vo, sr = sf.read("build/vo.wav"); N = int(edit.TAIL * SR); rms = np.sqrt(np.mean(vo[np.abs(vo) > .01] ** 2)); vo = vo * (10 ** (-17 / 20) / rms)
    vo = hp(vo, 70); pk = np.abs(vo); vo = np.where(pk > .55, np.sign(vo) * (.55 + np.tanh((pk - .55) / .35) * .35), vo); V = np.zeros((N, 2)); V[:len(vo)] = vo[:, None]
    env = np.convolve(np.abs(V[:, 0])[::48], np.ones(140) / 140, "same"); env = np.repeat(env, 48)[:N]; env = np.pad(env, (0, N - len(env))); duck = 1 - .5 * np.clip(env / .07, 0, 1)
    X = np.zeros((N, 2)); A = np.zeros((N, 2)); cues = []
    G = dict(slab=.62, impact=.5, boom=.6, sub=.6, whoosh=.42, stempel=.75, lonceng=.35, kilau=.4)
    for s in edit.SH:
        for q, k, g in s["sfx"]: cues.append((s["t0"] + q, k, g))
        if s["tr"] == "whip": cues.append((s["t0"] - .24, "whoosh", .7))
        y = amb(s["amb"], s["t1"] - s["t0"]); i = int((s["t0"] - .3) * SR); a = max(0, i); y = y[a - i:]; n = min(len(y), N - a); A[a:a + n] += y[:n] * .058
    cues.append((edit.VO_END + .35, "boom", .4))
    lk = 0                                              # langkah kaki untuk tokoh yang benar-benar berjalan di layar
    for s in edit.SH:
        jl = [c for c in s["cast"] if c["act"] in ("walk", "run", "march") and c.get("path") and not c.get("silent")]
        for j, c in enumerate(jl[:3]):
            dt = .30 if c["act"] == "run" else .54; g = max(.05, .20 - .035 * abs(c["pos"][1] + 1)) * (.8 ** j); o = .13 * j + .1
            while s["t0"] + o < s["t1"] - .1: cues.append((s["t0"] + o, "langkahbasah" if "hujan" in s["pl"] else "langkah", g)); o += dt; lk += 1
    print("langkah kaki:", lk)
    for q, k, g in cues:
        y = mk(k) * g * G.get(k, .5); i = int(max(0, q) * SR); n = min(len(y), N - i)
        if n > 0: X[i:i + n] += y[:n]
    fade = np.ones(N); fade[-int(.8 * SR):] = np.linspace(1, 0, int(.8 * SR)) ** 1.5
    m = V + (X * duck[:, None] * .8 + A * (.35 + .65 * duck[:, None])) * fade[:, None]; sf.write("build/mix.wav", (m * .85 / max(.85, np.abs(m).max())).astype(np.float32), SR, subtype="FLOAT")
    sys.path.insert(0, ".."); import musik_film as MF; T0 = {x["n"]: x["t0"] for x in edit.SH}; mu = MF.buat([(T0[a], b) for a, b in [("c01", "gelap"), ("c03", "selidik"), ("c04", "tegang"), ("c05", "gelap"), ("c06", "selidik"), ("c09", "hangat"), ("c12", "tegang"), ("c16", "gelap"), ("c19", "tegang"), ("c21", "hangat"), ("c23", "selidik"), ("c25", "gelap"), ("c28", "harap"), ("c29", "gelap"), ("c30", "gelap")]], edit.TAIL - 1.0, "build/musik"); mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
    dk = 1 - .62 * np.clip(env / .05, 0, 1); mu = mu * (10 ** (-23 / 20) / np.sqrt((mu ** 2).mean())) * dk[:, None] * fade[:, None]; mm = m + mu; sf.write("build/mix_musik.wav", (mm * .85 / max(.85, np.abs(mm).max())).astype(np.float32), SR, subtype="FLOAT")
    b_ = np.abs(V[:, 0]) > .02; print("dialog - musik saat bicara (dB):", round(20 * np.log10(np.sqrt((V[b_] ** 2).mean()) / np.sqrt((mu[b_] ** 2).mean())), 1))
    print(len(cues), "cue; puncak", round(float(np.abs(m).max()), 2), "| SFX rms rel VO dB", round(20 * np.log10(np.sqrt((X ** 2).mean()) / np.sqrt((V ** 2).mean())), 1), "| amb", round(20 * np.log10(np.sqrt((A ** 2).mean()) / np.sqrt((V ** 2).mean())), 1))
main()
