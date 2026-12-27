"""Audio episode 1: dialog + jazz orisinal (FluidR3 GM) -> pad sinematik -> piano emosional + ambience + SFX"""
import subprocess, mido, numpy as np, soundfile as sf, sys
from sfx import *
import ep1 as V
TT = V.TAIL + .3; N = int(TT * SR); w = V.w; L0, L1 = V.L0, V.L1
ST = {}; 
for k, (n, t) in enumerate(V.SHOTS): ST.setdefault(n, []).append((t, V.SHOTS[k + 1][1] if k + 1 < len(V.SHOTS) else V.TAIL))
A_ = ST["garis"][0][0]; B_ = ST["tuntut"][0][1]; C_ = L0("R", 7) - .2                                  # pad mulai, pad selesai, bagian emosional
def midi():
    m = mido.MidiFile(ticks_per_beat=480); bpm = 66; tk = lambda s: int(s * bpm / 60 * 480); ev = []; b = 60 / bpm; r = np.random.default_rng(4)
    def note(ch, n, t, d, v): ev.append((tk(max(0, t)), "note_on", ch, n, v)); ev.append((tk(max(0, t) + d), "note_off", ch, n, 0))
    prog = [((62, 65, 69, 72, 76), 38), ((59, 64, 65, 69), 43), ((60, 64, 67, 71, 74), 36), ((61, 65, 67, 71), 45), ((62, 65, 69, 72, 76), 38), ((58, 62, 65, 69), 34), ((57, 60, 64, 67), 41), ((61, 64, 67, 70), 33)]
    mel = {1: ((.5, 77), (1.25, 76)), 3: ((.75, 74), (1.5, 72)), 6: ((.5, 72), (1, 74), (1.5, 76)), 10: ((.75, 79), (1.5, 77)), 13: ((.5, 74),), 17: ((1, 76), (1.5, 74))}
    pad = [((50, 57, 62, 65), 26), ((46, 53, 58, 62), 34), ((43, 50, 55, 58), 31), ((45, 52, 57, 61), 33)]; pia = [(50, 57, 65, 69), (46, 53, 62, 69), (53, 60, 65, 72), (48, 55, 64, 67), (50, 57, 65, 69), (43, 50, 58, 65), (45, 52, 61, 64)]
    i = 0; t = 0
    while t < A_ - .6:
        v, bs = prog[i % 8]; s = 1 if t < L0("G", 0) or i < 3 else .82
        for k, n in enumerate(v): note(0, n, t + .018 * k + r.uniform(0, .02), 1.85 * b, int((45 - 3 * k) * s + r.integers(0, 5)))
        for q, n in mel.get(i, ()): note(0, n, t + q * b, .5, int(38 * s))
        note(1, bs, t, 1.1 * b, int(62 * s)); note(1, bs + 7, t + 1.33 * b, .6 * b, int(46 * s)); [note(9, n, t + q * b, .1, vv) for n, q, vv in ((51, 0, 32), (51, 1, 36), (51, 1.67, 22), (42, 1, 22))]; i += 1; t = i * 2 * b
    i = 0
    while A_ - .4 + i * 3.4 < B_:
        v, bs = pad[i % 4]; t = A_ - .4 + i * 3.4; [note(2, n, t, 3.7, 42 + 3 * i) for n in v]; note(3, bs + 12, t, 3.6, 46 + 4 * i); i += 1
    i = 0; t = B_ + .3
    while t < V.TAIL - 1.5:
        v = pia[i % 7]; q = .62; [note(4, n, t + k * q, 3.0, 34 + 3 * (k == 3) + r.integers(0, 4)) for k, n in enumerate(v)]
        if t > C_: [note(2, n, t, 2.9, 24 + min(12, i)) for n in v[:3]]
        i += 1; t += 2.75
    ev.sort(key=lambda e: e[0]); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    for c, p in ((0, 4), (1, 32), (2, 48), (3, 43), (4, 0)): tr.append(mido.Message("program_change", channel=c, program=p))
    last = 0
    for t, ty, c, n, v in ev: tr.append(mido.Message(ty, channel=c, note=int(n), velocity=int(max(0, min(127, v))), time=t - last)); last = t
    m.save("build/m1.mid"); subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", str(SR), "-F", "build/m1.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "build/m1.mid"], check=True, capture_output=True); x, _ = sf.read("build/m1.wav"); return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
def put(A, x, t, g):
    if x.ndim == 1: x = x[:, None] * [1, 1]
    i = int(max(0, t) * SR); n = min(len(x), N - i)
    if n > 0: A[i:i + n] += x[:n] * g
D = np.zeros((N, 2)); t = np.arange(N) / SR
def room(x, pan, d=.35, wt=.07): y = verb(x, d, wt, 4500); return y * [1 - max(0, pan) * .25, 1 + min(0, pan) * .25]
for sp, pan in (("G", -.35), ("R", .4)):
    x, sr = V.wav(sp)
    if x is None: print("(!) suara", sp, "belum ada"); continue
    x = hp(x, 75); g = 10 ** (-17 / 20) / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))
    for (s, i), (a, b) in V.LN.items():
        if s == sp:
            q0, q1 = V.J[sp][i]["seg"]; y = x[int(q0 * SR):int(q1 * SR)] * g; f = min(480, len(y) // 4); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); put(D, room(y, pan), a, 1)
env = np.convolve(np.abs(D[:, 0])[::48], np.ones(300) / 300, "same"); env = np.repeat(env, 48); env = np.pad(env, (0, max(0, N - len(env))))[:N]; duck = 1 - .60 * np.clip(env / .05, 0, 1)
box = lambda a, b, s=.35: np.interp(t, [a - s, a, b - s, b], [0, 1, 1, 0]); mg = np.maximum.reduce([box(*ST["garis"][0]), box(*ST["tuntut"][0]), box(*ST["fondasi"][0]), box(*ST["jadi"][0])]); mon = np.maximum.reduce([box(ST["m_kantor"][0][0], ST["m_relasi"][0][1]), box(*ST["ortu"][0])]); out_ = box(-1, ST["kasir"][0][0], .2)
n = np.random.default_rng(5); wn = lambda: n.standard_normal(N); rain = np.stack([lp(wn(), 1500) * .5 + bp(wn(), 2200, 7000) * .05 for _ in (0, 1)], 1); mur = sum(bp(wn(), f, f * 1.45) * np.clip(lp(np.abs(wn()), 3.5) * 1.1, 0, 2) for f in (260, 420, 700, 1050))
A = rain * .034 * (1 + 2.6 * out_)[:, None] + (mur * (1 - out_))[:, None] * [.055, .046] + lp(wn(), 120)[:, None] * .05; A *= (1 - .80 * mg - .65 * mon)[:, None]; A += (mg * .5)[:, None] * lp(wn(), 220)[:, None] * .10
X = np.zeros((N, 2)); cl = lambda f, k: verb(norm(modes((f, f * 2.32, f * 4.1), (k, k * 1.4, k * 2), (1, .5, .25), .5), .5), .5, .2)
def car(d=3.2): q = T(d); return verb(norm((lp(nz(d), 480) + bp(nz(d), 600, 2200) * .25) * np.exp(-((q - d * .45) / .55) ** 2), .5), .8, .25) * np.array([1, .8])
def hiss(d=1.5): q = T(d); return norm(hp(nz(d), 2600) * np.minimum(q / .12, 1) * np.exp(-q * 1.5), .3)
def bell(): return verb(norm(modes((2640, 3960, 5930), (7, 9, 12), (1, .6, .3), .7), .5), .8, .3)
def clunk(): d = .5; q = T(d); return verb(norm(modes((95, 210, 470), (14, 22, 40), (1, .6, .4), d) + bp(nz(d), 900, 3000) * np.exp(-q * 70) * .5, .6), 1.6, .35)
def geser(): d = .55; q = T(d); return norm(bp(nz(d), 180, 900) * (.6 + .4 * np.sin(q * 190)) * np.sin(np.pi * q / d) ** .7, .4)
def getar(): d = .34; q = T(d); return norm(np.sin(2 * np.pi * 172 * q) * (np.sin(2 * np.pi * 24 * q) > -.3) * np.sin(np.pi * q / d) ** .3, .3)
k0 = ST["kasir"][0][0]; put(X, car(), .3, .30); put(X, car(), 3.0, .16); [put(X, mk("langkah"), .55 + .52 * i, .10) for i in range(int((k0 - .6) / .52))]; put(X, bell(), k0 + .02, .16); put(X, cl(300, 20), k0 + .05, .12); [put(X, mk("langkah"), k0 + .15 + .5 * i, .13) for i in range(3)]; put(X, hiss(1.8), k0 + 1.0, .18); put(X, cl(1700, 20), L1("G", 0) + .35, .12)
hp0 = ST["pov"][0]; put(X, getar(), hp0[0] + 1.0, .20); put(X, mk("whoosh"), hp0[0] + 1.0, .06); put(X, geser(), ST["lebar"][0][0] + .12, .20); put(X, mk("kayu"), ST["lebar"][0][0] + .75, .12); put(X, cl(1420, 17), L1("R", 1) + .1, .08); put(X, hiss(), L1("R", 2) + .1, .08)
put(X, mk("whoosh"), A_ - .28, .22); put(X, mk("sub"), A_, .42); [put(X, mk("langkahberat"), A_ + .25 + .62 * k, .09) for k in range(5)]
for k, q in enumerate(("sukses", "rumah", "kendaraan", "penghasilan", "mapan")): put(X, clunk(), w("R", 5, q) - .01, .24 + .03 * k); put(X, mk("sub"), w("R", 5, q), .14 + .05 * k)
put(X, mk("cincin"), w("R", 5, "mapan") + .12, .14); put(X, mk("whoosh"), ST["m_kantor"][0][0] - .2, .12); put(X, mk("whoosh"), ST["m_baca"][0][0] - .2, .08); put(X, mk("whoosh"), ST["m_relasi"][0][0] - .2, .08); put(X, mk("sub"), ST["fondasi"][0][0], .25); put(X, mk("sub"), ST["jadi"][0][0], .30); put(X, mk("whoosh"), ST["jadi"][0][0] - .25, .14); put(X, car(), L0("G", 5) + 1.2, .14); put(X, mk("boom"), V.END + 1.5, .22)
mus = np.interp(t, [0, 1.2, L0("G", 0) - .5, L0("G", 0), V.END - .2, V.END + 1.2, V.TAIL - .8, V.TAIL], [.0, 1.9, 1.9, 1.3, 1.3, 1.8, 1.4, 0]); fade = np.interp(t, [0, .4, V.TAIL - .7, V.TAIL], [0, 1, 1, 0]); M = midi()
mix = D + (M * (mus * duck)[:, None] + A * 1.5 * (.5 + .5 * duck[:, None]) + X * (.45 + .55 * duck[:, None])) * fade[:, None]; db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("dialog", db(D), "musik", db(M * (mus * duck)[:, None]), "amb", db(A * 1.5), "sfx", db(X), "puncak", round(np.abs(mix).max(), 2)); sf.write("build/mix1.wav", (mix * min(1, .9 / np.abs(mix).max())).astype(np.float32), SR, subtype="FLOAT")
