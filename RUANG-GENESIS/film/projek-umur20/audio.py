"""Audio sampel: dialog + musik jazz orisinal (FluidSynth/FluidR3 GM, lisensi MIT) + ambience + SFX prosedural"""
import subprocess, mido, numpy as np, soundfile as sf
from sfx import *
import sampel as V
TT = V.TAIL + .4; N = int(TT * SR)
def midi():
    m = mido.MidiFile(ticks_per_beat=480); bpm = 66; tk = lambda s: int(s * bpm / 60 * 480); ev = []
    def note(ch, n, t, d, v): ev.append((tk(t), "note_on", ch, n, v)); ev.append((tk(t + d), "note_off", ch, n, 0))
    b = 60 / bpm; r = np.random.default_rng(4); ch = [((62, 65, 69, 72, 76), 38), ((59, 64, 65, 69), 43), ((60, 64, 67, 71, 74), 36), ((61, 65, 67, 71), 45), ((62, 65, 69, 72, 76), 38), ((58, 62, 65, 69), 34), ((57, 60, 64, 67), 41), ((61, 64, 67, 70), 33)]
    for i, (v, bs) in enumerate(ch):
        t = i * 2 * b; soft = 1 if t < V.C_MG else .55
        if t > TT: break
        for k, n in enumerate(v): note(0, n, t + .018 * k + r.uniform(0, .02), 1.9 * b, int((46 - 3 * k) * soft + r.integers(0, 5)))
        if t < V.C_MG: 
            for q, n in ((1.5 * b, v[-1] + 3), (1.75 * b, v[-1])): note(0, n, t + q, .4, 38)
        note(1, bs, t, 1.1 * b, int(66 * (.75 + .25 * soft))); note(1, bs + 7, t + 1.33 * b, .6 * b, int(50 * soft))
        if t < V.C_MG - .3 or t > V.T_R2: [note(9, n, t + q * b, .1, vv) for n, q, vv in ((51, 0, 34), (51, 1, 38), (51, 1.67, 24), (42, 1, 24))]
        if t >= V.C_MG - .5: [note(2, n - 12, t, 2.05 * b, 34) for n in v[:3]]
    for q, n, v in ((V.T_R2 + .9, 77, 44), (V.T_R2 + 1.35, 76, 42), (V.T_R2 + 1.8, 72, 40), (V.T_R2 + 2.4, 69, 40)): note(0, n, q, 1.2, v)
    ev.sort(key=lambda e: e[0]); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    for c, p in ((0, 4), (1, 32), (2, 48)): tr.append(mido.Message("program_change", channel=c, program=p))
    last = 0
    for t, ty, c, n, v in ev: tr.append(mido.Message(ty, channel=c, note=int(n), velocity=int(max(0, min(127, v))), time=t - last)); last = t
    m.save("build/m.mid"); subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", str(SR), "-F", "build/m.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "build/m.mid"], check=True, capture_output=True); x, _ = sf.read("build/m.wav"); return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
def put(A, x, t, g):
    if x.ndim == 1: x = x[:, None] * [1, 1]
    i = int(max(0, t) * SR); n = min(len(x), N - i); A[i:i + n] += x[:n] * g
D = np.zeros((N, 2)); r_, _ = sf.read("vo/r.wav"); g_, _ = sf.read("vo/g.wav"); lv = lambda x: hp(x, 75) * (10 ** (-17 / 20) / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))); r_, g_ = lv(r_), lv(g_) 
def room(x, pan, d=.35, w=.075): y = verb(x, d, w, 4500); return y * [1 - max(0, pan) * .28, 1 + min(0, pan) * .28]
put(D, room(r_[:int(5.35 * SR)], .5), V.T_R1, 1); put(D, room(g_, -.35), V.T_G, 1.02); put(D, room(r_[int(6.3 * SR):], .5), V.T_R2, 1)
env = np.convolve(np.abs(D[:, 0])[::48], np.ones(260) / 260, "same"); env = np.repeat(env, 48); env = np.pad(env, (0, max(0, N - len(env))))[:N]; duck = 1 - .62 * np.clip(env / .05, 0, 1)
t = np.arange(N) / SR; M = midi(); mg = ((t > V.C_MG) & (t < V.C_G)).astype(float); mg = np.convolve(mg[::480], np.ones(30) / 30, "same"); mg = np.interp(t, np.arange(len(mg)) * .01, mg); lo = np.stack([lp(M[:, k], 700) for k in (0, 1)], 1); M = M * (1 - mg[:, None]) + lo * 1.1 * mg[:, None]
n = np.random.default_rng(5); w = lambda: n.standard_normal(N); rain = np.stack([lp(w(), 1500) * .5 + bp(w(), 2200, 7000) * .05 for _ in (0, 1)], 1); mur = sum(bp(w(), f, f * 1.45) * np.clip(lp(np.abs(w()), 3.5) * 1.1, 0, 2) for f in (260, 420, 700, 1050)); A = rain * .030 + mur[:, None] * [.050, .042] + lp(w(), 120)[:, None] * .05; A *= (1 - .75 * mg[:, None])
X = np.zeros((N, 2)); cl = lambda f, k: verb(norm(modes((f, f * 2.32, f * 4.1), (k, k * 1.4, k * 2), (1, .5, .25), .5), .5), .5, .2)
def car(d=3.2): q = T(d); return verb(norm((lp(nz(d), 480) + bp(nz(d), 600, 2200) * .25) * np.exp(-((q - d * .45) / .55) ** 2), .5), .8, .25)[:, :] * np.array([1, .8])
def hiss(d=1.5): q = T(d); return norm(hp(nz(d), 2600) * np.minimum(q / .12, 1) * np.exp(-q * 1.5), .3)
put(X, car(), .2, .20); put(X, car(), 9.6, .13); put(X, hiss(), .25, .16); put(X, cl(1850, 22), 1.02, .10); put(X, cl(1420, 17), 2.30, .20); put(X, mk("langkah"), 1.6, .0)
put(X, mk("whoosh"), V.C_MG - .28, .22); put(X, mk("sub"), V.C_MG, .42); [put(X, mk("langkahberat"), V.C_MG + .25 + .62 * k, .10) for k in range(4)]; put(X, mk("cincin"), V.C_MG + 2.05, .16); put(X, mk("sub"), V.T_G + 3.9, .22); put(X, mk("kayu"), V.T_R2 - .02, .16); put(X, mk("boom"), V.TAIL - 1.1, .20)
fade = np.interp(t, [0, .5, V.TAIL - .7, V.TAIL], [0, 1, 1, 0]); mix = D + (M * 1.35 * duck[:, None] + A * 1.5 * (.5 + .5 * duck[:, None]) + X * (.45 + .55 * duck[:, None])) * fade[:, None]
db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("dialog", db(D), "musik", db(M * 1.35 * duck[:, None]), "amb", db(A), "sfx", db(X), "puncak", round(np.abs(mix).max(), 2)); sf.write("build/mix.wav", (mix * min(1, .9 / np.abs(mix).max())).astype(np.float32), SR, subtype="FLOAT")
