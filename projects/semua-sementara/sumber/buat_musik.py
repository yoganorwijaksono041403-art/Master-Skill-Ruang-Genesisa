"""Musik asli untuk 'Semua Hanyalah Sementara' (sintesis NumPy, bebas lisensi), mengikuti timeline adegan.
pakai: python3 buat_musik.py timeline.json voice.wav mix.wav keluaran_dir
Hasil: musik.wav (musik saja, sudah di-duck) dan mix_musik.wav (suara + SFX + musik)."""
import json, sys, wave
import numpy as np
SR = 48000; rng = np.random.default_rng(7)
tl = json.load(open(sys.argv[1])); seg = {s["id"]: s for s in tl["segments"]}; out = sys.argv[4]
def rd(p):
    w = wave.open(p); assert w.getframerate() == SR and w.getsampwidth() == 2
    return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).astype(np.float32) / 32768
def wr(p, x):
    w = wave.open(p, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
voice = rd(sys.argv[2])[:, 0]; mix = rd(sys.argv[3]); N = len(mix); T = N / SR
C = dict(Dm=(38, 50, 57, 62, 65), Bb=(34, 46, 53, 62, 65), Gm=(31, 43, 50, 58, 62), A=(33, 45, 52, 57, 61), F=(41, 48, 53, 57, 65),
         Cc=(36, 48, 55, 60, 64), G=(31, 43, 50, 59, 62), D=(38, 50, 57, 62, 66), As=(33, 45, 52, 57, 62))
# id: (akor, kuat pad, gaya) — gelap | tegang (denyut) | ayat (hangat, tanpa perkusi) | harap
P = """s01 Dm 1. gelap;s02 Dm .6 sunyi;s03 Bb .6 sunyi;s04 Gm .5 sunyi;s05 Dm .9 tegang;s06 Bb .7 ayat;s07 Gm .8 ayat;s08 F .9 ayat;s09 Dm .9 tegang;s10 Bb .8 tegang
s11 A .9 tegang;s12 F .6 harap;s13 Dm .6 sunyi;s14 Bb .6 harap;s15 Gm .6 sunyi;s16 F .7 harap;s17 A .6 sunyi;s18 Dm .5 sunyi;s19 Bb .7 ayat;s20 Gm .9 gelap
s21 Dm .35 sunyi;s22 Dm .9 gelap;s23 Gm .9 gelap;s24 A 1. tegang;s25 Bb .7 ayat;s26 Gm .6 ayat;s27 F .8 harap;s28 Dm .6 ayat;s29 Bb .7 ayat
s30 F .9 ayat;s31 Dm .8 tegang;s32 Bb .7 harap;s33 Cc .7 harap;s34 F .9 harap;s35 Gm .8 gelap;s36 G .9 harap;s37 D .5 harap""".replace("\n", ";").split(";")
P = [p.split() for p in P]; st = [max(0, seg[p[0]]["start"] - .12) if i else 0. for i, p in enumerate(P)] + [T]
dry = np.zeros((N, 2), np.float32); wet = np.zeros((N, 2), np.float32)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(t, x, g, pan=0., send=.5):
    i = int(t * SR); n = min(len(x), N - i)
    if n <= 0: return
    lr = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)], np.float32) * g
    y = x[:n, None].astype(np.float32) * lr; dry[i:i + n] += y * (1 - send * .4); wet[i:i + n] += y * send
def pad(m, d, bright):
    t = np.arange(int(d * SR)) / SR; x = 0
    for det in (-.055, .05):
        f = hz(m + det); vib = .0018 * np.sin(2 * np.pi * (4.6 + det * 9) * t + rng.random() * 6) * f / 5
        ph = 2 * np.pi * f * t + vib
        x = x + sum(np.sin(k * ph + rng.random() * 6) * k ** -bright for k in range(1, 9) if k * f < 5200)
    return x * np.clip(t / .55, 0, 1) ** 1.3 * np.clip((d - t) / .9, 0, 1)
def piano(m, d=3.2):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    return sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 3e-4 * k * k) * t) * np.exp(-t * (1.0 + .75 * k)) / k ** 1.5 for k in range(1, 8)) * np.clip(t / .006, 0, 1) * np.clip((d - t) / .2, 0, 1)
def drum(f=52, d=1.4):
    t = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * (f * t + 34 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t * 4.2) + .12 * np.convolve(rng.standard_normal(len(t)), np.ones(30) / 30, "same") * np.exp(-t * 22) * 3
def plk(m):
    t = np.arange(int(.42 * SR)) / SR; f = hz(m)
    return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 7)) * np.exp(-t * 11) * np.clip(t / .008, 0, 1)
for i, (sid, ch, e, style) in enumerate(P):
    a, b = st[i], st[i + 1]; e = float(e); c = C[ch]; d = b - a; last = sid == "s37"
    same = i and P[i - 1][1] == ch
    for j, m in enumerate(c):                                # string pad, ekor tumpang tindih antarakor
        add(max(0, a - .15), pad(m, d + .85, 1.45 if style in ("ayat", "harap") else 1.2), .030 * e * (.55, .8, 1, 1.1, 1.1)[j] * dict(sunyi=.75, tegang=1.15, gelap=1.1).get(style, 1), (-.6, .1, -.35, .35, .6)[j], .55)
    if style == "gelap":
        add(a + .05, drum(), .30); add(a + .05, piano(c[0] + 12, 4), .10, -.1); add(a + .05, piano(c[0], 4), .10, -.1)
    if style in ("ayat", "harap"):
        up = [c[1] + 12, c[2] + 12, c[3] + 12, c[4] + 12, c[2] + 12]; k = 0; t = a + .1; step = .5 if style == "harap" else .62
        while t < b - .15 and not (last and t > a + 3.2):
            add(t, piano(up[k % 5]), (.085 if style == "ayat" else .06 if last else .11) * (1 if k % 5 == 0 else .75), (-.3, -.1, .15, .35, 0)[k % 5], .7); t += step; k += 1
        if style == "harap": add(a + .1, piano(c[0] + 12, 4), .08, 0, .5)
    if style == "tegang":                                    # denyut makin naik sampai akhir kalimat
        k = 0; t = a + .1
        while t < b - .1:
            g = .5 + .5 * (t - a) / d
            add(t, plk(c[1] + (0, 0, 7, 0, 1 if ch == "A" else 3, 0, 7, 0)[k % 8]), .13 * g, .3 * (-1) ** k, .25)
            if k % 4 == 0: add(t, drum(58, .8), .17 * g, 0, .3)
            t += .2; k += 1
for sid, g in (("s36", .30), ("s37", .16)): add(seg[sid]["start"] - .05, drum(46, 2), g)
for sid in ("s05", "s20", "s36"):                             # tarikan naik menuju momen penting
    d = 1.3; t = np.arange(int(d * SR)) / SR; add(max(0, seg[sid]["start"] - .12 - d), sum(np.sin(2 * np.pi * hz(m) * t) for m in (62, 69, 74)) * (t / d) ** 3, .035, 0, .8)
if True:                                                      # akor penutup pada kartu akhir
    t0 = seg["s37"]["end"] + .15
    for j, m in enumerate((38, 50, 62, 66, 69, 74)): add(t0 + j * .07, piano(m, 3), .085, (j - 2.5) / 5, .8)
n = int(2.4 * SR); tt = np.arange(n) / SR; ir = rng.standard_normal((n, 2)) * np.exp(-tt * 2.9)[:, None]
ir[1:] = ir[1:] * .35 + ir[:-1] * .65; ir /= np.sqrt((ir ** 2).sum(0)); L = 1 << int(np.ceil(np.log2(N + n)))
rev = np.fft.irfft(np.fft.rfft(wet, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:N]
m = dry + .55 * rev
F = np.fft.rfft(m, axis=0); fr = np.fft.rfftfreq(N, 1 / SR); eq = 1 / np.sqrt(1 + (48 / np.maximum(fr, 1)) ** 6)
eq *= 1 - .38 * np.exp(-.5 * (np.log2(np.maximum(fr, 1) / 2200) / 1.0) ** 2); m = np.fft.irfft(F * eq[:, None], N, axis=0)   # ruang untuk vokal
# ducking halus: turun cepat, naik pelan
h = SR // 100; v = voice[:N]; v = np.pad(v, (0, N - len(v))); r = np.sqrt((v[:N // h * h].reshape(-1, h) ** 2).mean(1)); on = np.clip(r / (.35 * np.sqrt((v[v != 0] ** 2).mean())), 0, 1)
en = np.zeros_like(on); q = 0.
for i, x in enumerate(np.maximum.reduce([np.roll(on, -k) for k in range(8)])): q += (x - q) * (.16 if x > q else .025); en[i] = q
duck = 1 - .68 * np.interp(np.arange(N), np.arange(len(en)) * h, en)
fade = np.clip(np.arange(N) / (.25 * SR), 0, 1) * np.clip((N - np.arange(N)) / (1.6 * SR), 0, 1)
m *= (duck * fade)[:, None]
act = np.interp(np.arange(N), np.arange(len(on)) * h, on) > .8; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
m *= 10 ** ((db(mix[act]) - 14.5 - db(m[act])) / 20)          # musik 14,5 dB di bawah narasi saat bicara
mm = mix + m; pk = np.abs(mm).max(); mm *= min(1, .95 / pk)
print("musik vs narasi saat bicara %.1f dB | saat jeda %.1f dBFS | puncak %.2f" % (db(m[act]) - db(mix[act]), db(m[~act]), pk))
for p in P: 
    a, b = seg[p[0]]["start"], seg[p[0]]["end"]; s = slice(int(a * SR), int(b * SR)); print(p[0], p[3], round(db(m[s]) - db(mix[s]), 1), end=" ; ")
band = lambda x: np.fft.irfft(np.fft.rfft(x, axis=0) * ((fr > 300) & (fr < 4000))[:, None], N, axis=0)
bm, bv = band(m), band(mix); print("\npita vokal/speaker HP 300-4000 Hz: musik %.1f dB dari narasi" % (db(bm[act]) - db(bv[act])))
wr(out + "/musik.wav", m); wr(out + "/mix_musik.wav", mm)
