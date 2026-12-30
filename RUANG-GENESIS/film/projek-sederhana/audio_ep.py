"""Audio berlapis per episode: dialog + ambience per lokasi + Foley/kendaraan sinkron shot + musik orisinal + ducking + cue sheet.
python audio_ep.py EP1  -> build/EP1_mix.wav, build/EP1_cue.json"""
import json, subprocess, sys
import numpy as np, soundfile as sf, mido
from sfx import SR, verb, lp, hp, bp, mk, norm, nz, T, sweep, modes, pad
import episode as EPI

NAME = sys.argv[1]; E = EPI.get(NAME); SU = EPI.SP.SU; FX = SU.parent / "sfx"; N = int(E.dur * SR) + SR; P = EPI.P
def load(f):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64); return x
def has(n): return (FX / n).exists()
def put(A, x, t, g, pan=0.0):
    if x.ndim == 1: x = x[:, None] * [1, 1]
    x = x * [min(1, 1 - pan), min(1, 1 + pan)]; i = int(max(0, t) * SR); s = int(max(0, -t) * SR); x = x[s:]; n = min(len(x), N - i)
    if n > 0: A[i:i + n] += x[:n] * g
CUE = []
def cue(t, aksi, sfx="", amb="", mus="", mix=""): CUE.append((round(float(t), 2), aksi, sfx, amb, mus, mix))
def loop(x, d): r = int(np.ceil(d * SR / len(x))) + 1; return np.concatenate([x] * r)[:int(d * SR)]
def fade(y, d, a=.4, b=.4): f = np.interp(np.arange(len(y)) / SR, [0, a, max(a, d - b), d], [0, 1, 1, 0])[:, None]; return y * f
SH = E.shots; M_ = E.marks
def shot_span(i): return SH[i]["t0"], (SH[i + 1]["t0"] if i + 1 < len(SH) else E.dur)
VIEW_AT = lambda t: SH[max(i for i in range(len(SH)) if SH[i]["t0"] <= t)]["view"]

# ---------------------------------------------------------------- dialog (ruang & posisi stereo per tokoh)
PAN = dict(g=-.28, r=.28, d=-.08, a=.14, p=.2, n=0)
D = np.zeros((N, 2))
for i, w, a, b in E.L:
    x, _ = EPI.SP.wav(i); x = hp(x, 70); x = x * (10 ** (-17 / 20) / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)))
    v = VIEW_AT(a); dry = v.startswith("cu") or v == "ots_dimas"
    y = verb(x, .35, .05 if dry else .085, 4500)
    put(D, y, a, 1.0, PAN.get(w, 0) * (.5 if dry else 1)); cue(a, f"{w.upper()}: {EPI.TXT[i][:40]}", "", "", "", "close-up: ruang kering" if dry else "ruang kafe")

# ---------------------------------------------------------------- ambience per lokasi
A = np.zeros((N, 2)); kafe = load(FX / "amb_kafe.mp3")
t_in = M_["T_masuk"]
city = np.stack([lp(nz(t_in + 1), 260) * .55 + bp(nz(t_in + 1), 300, 2000) * .06 + hp(nz(t_in + 1), 3000) * .01 for _ in (0, 1)], 1)
put(A, fade(city, t_in + 1, .8, .5), 0, .5); cue(0, "Kota malam, parkiran, trotoar", "", "dengung kota, kendaraan jauh, gerimis tipis", "", "-30 dB")
kd = E.dur - t_in; ky = loop(kafe, kd)
for i in range(len(SH)):
    a, b = shot_span(i)
    if a < t_in: continue
    v = SH[i]["view"]; g = dict(luar=.32, cangkir=.55, kasir=1.0).get(v, .8 if not v.startswith("cu") else .62)
    seg = ky[int((a - t_in) * SR):int((b - t_in) * SR)]
    if v == "luar": seg = np.stack([lp(seg[:, c], 900) for c in (0, 1)], 1)
    put(A, fade(seg, b - a, .06, .06), a, g)
cue(t_in, "Masuk kafe", "bel pintu", "kafe malam: obrolan samar, cangkir, mesin espresso", "", "ambience turun saat close-up, teredam kaca di shot luar")

# ---------------------------------------------------------------- kendaraan & Foley
X = np.zeros((N, 2))
def car_arrive(d):       # mobil mendekat (rekaman 'menjauh' dibalik) + rem halus + idle + mesin mati
    if has("mobil_tiba.mp3"): return load(FX / "mobil_tiba.mp3")
    x = load(FX / "mobil_menjauh.mp3")[::-1]; n = len(x); q = T(d)
    idle = np.stack([lp(nz(d), 140) * .4 + np.sin(2 * np.pi * 38 * q) * .08] * 2, 1) * np.interp(q, [0, .3, d - .6, d], [0, 1, 1, 0])[:, None]
    out = np.zeros((n + len(q), 2)); out[:n] = x; out[n - int(.3 * SR):n - int(.3 * SR) + len(q)] += idle * .5; return out
t = M_["T_tiba"]; put(X, car_arrive(2.0), t - .3, 1.0, -.15); cue(t, "Sedan hitam masuk & menepi di depan KOPI MALAM", "mesin halus mendekat, desis ban basah, rem, idle, mesin mati", "", "", "pan mengikuti arah mobil")
def cardoor(close=False):
    q = T(.5); a = modes((120, 260, 610), (14, 20, 30), (1, .6, .3), .5) * (1.4 if close else .4) + bp(nz(.5), 600, 3000) * np.exp(-q * (40 if close else 70)) * .5
    if not close: a = pad((modes((1800, 3200), (90, 110), (.6, .4), .06), 0), (a * .6, .05))[:len(q)]
    return verb(norm(a, .7), .5, .12)
t = M_["T_aspal"]; put(X, cardoor(), t + .15, .8, -.1); [put(X, mk("langkahbasah"), t + .95 + .55 * k, .5, -.1 + .05 * k) for k in range(4)]; put(X, cardoor(True), t + 2.5, .9, .05)
put(X, verb(norm(pad((np.sin(2 * np.pi * 2700 * T(.08)) * np.hanning(int(.08 * SR)), 0), (np.sin(2 * np.pi * 2700 * T(.08)) * np.hanning(int(.08 * SR)), .14)), .3), .6, .2), M_["T_trot"] + .6, .35, .2)
cue(t + .15, "Pintu mobil dibuka, sepatu menapak aspal basah, pintu ditutup", "klik pintu, langkah basah, 'thud'", "", "", "dekat, kering"); cue(M_["T_trot"] + .6, "Mobil dikunci", "bip kunci 2x", "", "", "jauh di belakang")
for k in range(7): put(X, mk("langkahbasah"), M_["T_trot"] + .25 + .6 * k, .42 * (1 - k / 9), .1)
cue(M_["T_trot"], "Genesis berjalan di trotoar ke pintu kafe", "langkah sepatu kulit di paving basah", "", "", "menjauh dari kamera")
bell = lambda: verb(norm(pad((modes((2637, 3951, 5274), (5, 7, 9), (1, .5, .3), 1.2), 0), (modes((3136, 4699), (5, 8), (.7, .3), 1.2), .09)), .4), .9, .3)
put(X, bell(), t_in + .1, .28, .35); [put(X, mk("langkah"), t_in + .4 + .55 * k, .3 * (1 - k / 10), .3 - .08 * k) for k in range(int((E.at("s1_01_genesis") + 1.6 - t_in) / .55))]
cl = lambda f, k: verb(norm(np.sum([a * np.sin(2 * np.pi * q * T(.5)) * np.exp(-T(.5) * kk) for q, kk, a in ((f, k, 1), (f * 2.32, k * 1.4, .5), (f * 4.1, k * 2, .25))], 0), .5), .5, .2)
def scrape(d=.6):
    q = T(d); return verb(norm(bp(nz(d), 300, 1400) * (np.abs(np.sin(2 * np.pi * (16 + 10 * q) * q)) ** 3) * np.sin(np.pi * q / d), .5), .5, .15)
t = E.at("s1_03_genesis", .9); put(X, mk("kain"), t - .2, .25); put(X, scrape(.55), t + .5, .4, -.2); cue(t, "Genesis menyalami lalu menarik kursi & duduk", "jabat tangan (gesekan kain), kursi digeser", "", "", "")
grind = lambda d: verb(norm(np.stack([bp(nz(d), 500, 4200) * (.6 + .4 * np.sin(2 * np.pi * 31 * T(d))) * np.interp(T(d), [0, .1, d - .2, d], [0, 1, 1, 0])] * 2, 1), .35), .6, .2)
t = E.at("s1_05_genesis", .62); put(X, grind(2.2), t, .45, .45); cue(t, "Barista mulai menyiapkan Americano", "grinder kopi, desis mesin espresso", "", "", "pan kanan (bar)")
t = M_["T_cup"]; put(X, cl(1650, 20), t + .55, .5); put(X, cl(2300, 30), t + .9, .2); cue(t + .55, "Americano diletakkan (insert cangkir)", "cangkir menyentuh tatakan, sendok", "", "", "dekat, tengah")
b1 = E.at("s2_01_andre"); put(X, bell(), b1 - .55, .28, .35); [put(X, mk("langkah"), b1 - .35 + .42 * k, .34 * (1 - k / 12), .35 - .06 * k) for k in range(7)]
t = E.at("s2_03_andre"); put(X, scrape(.8), t - .05, .6, .1); cue(b1 - .55, "Andre masuk", "bel pintu, langkah sneakers cepat", "", "", ""); cue(t, "Andre menarik kursi kasar & duduk melebar", "kursi digeser kasar", "", "", "lebih keras dari kursi Genesis")
t = E.at("s2_05_andre", .38); put(X, mk("kilau"), t, .22, .1); cue(t, "Andre memamerkan jam", "kilau halus 'ting'", "", "", "tipis, tidak berlebihan")
def sip(): q = T(.5); return verb(norm(bp(nz(.5), 900, 5000) * np.exp(-((q - .2) / .09) ** 2), .3), .3, .08)
t = E.at("s2_08_genesis") + .2; put(X, sip(), t, .25, -.2); put(X, cl(1500, 22), E.at("s2_08_genesis", 1) - .5, .3, -.2)
t = E.at("s2_10_genesis") - .35; put(X, cl(1400, 26), t, .35, -.2); cue(t, "Genesis meletakkan cangkir pelan (jeda sebelum kalimat)", "cangkir ke tatakan", "", "", "jelas, ruang sunyi sesaat")
t = M_["T_tawa3"]; put(X, verb(norm(modes((140, 310), (24, 30), (1, .5), .3), .6), .4, .12), t + .15, .5, .2); cue(t, "Riki memukul meja pelan sambil tertawa", "tepukan meja kayu", "", "", "")
for t_ in (M_["T_luar"] + .4,):
    q = T(3.0); w = lp(nz(3.0), 520) * np.exp(-((q - 1.3) / .55) ** 2); y = verb(norm(w, .5), .8, .25); put(X, y, t_, .5, -.6 + .4); cue(t_, "Dari luar jendela: mobil lewat di depan kamera", "mobil melintas, ban basah", "kafe teredam kaca", "", "kafe low-pass 900 Hz")
# tawa kelompok (rekaman SFX bila ada)
for t_, k in ((M_["T_tawa1"], 1.0), (M_["T_cup"] + 1.4, .7), (M_["T_tawa2"], 1.0), (M_["T_tawa3"], 1.0)):
    if has("tawa_meja.mp3"): put(X, load(FX / "tawa_meja.mp3")[:int(1.8 * SR)], t_ - .05, .55 * k); cue(t_, "Tawa bersama di meja", "tawa 3–4 orang", "", "", "")

# ---------------------------------------------------------------- musik orisinal
def midi(path, notes, progs, bpm):
    m = mido.MidiFile(ticks_per_beat=480); tk = lambda s: int(s * bpm / 60 * 480); ev = []
    for ch, n, t, d, v in notes: ev += [(tk(t), "note_on", ch, n, v), (tk(t + d), "note_off", ch, n, 0)]
    ev.sort(key=lambda e: (e[0], e[1] == "note_on")); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    for c, p in progs.items(): tr.append(mido.Message("program_change", channel=c, program=p))
    last = 0
    for t, ty, c, n, v in ev: tr.append(mido.Message(ty, channel=c, note=int(n), velocity=int(max(1, min(127, v))), time=t - last)); last = t
    m.save(path); wv = str(path).replace(".mid", ".wav"); subprocess.run(["fluidsynth", "-ni", "-g", "0.7", "-r", str(SR), "-F", wv, "/usr/share/sounds/sf2/FluidR3_GM.sf2", str(path)], check=True, capture_output=True)
    x, _ = sf.read(wv); return x
r = np.random.default_rng(7)
def intro(dur):       # pembuka kota malam: piano tunggal + string pad, misterius tapi hangat
    out = []; prog = [(45, (57, 64, 69)), (41, (53, 60, 65)), (43, (55, 62, 67)), (40, (52, 59, 64))]
    for k in range(int(dur / 2.4) + 1):
        root, tri = prog[k % 4]; t = k * 2.4; out += [(2, root, t, 2.5, 34), (2, root + 12, t, 2.5, 26)] + [(0, n + 12, t + .35 * j, 1.4, 30 + 4 * j) for j, n in enumerate(tri)]
    return out, {0: 0, 2: 48}, 70
def jazz(dur, seed, swing=1.0):
    b = 60 / (72 if swing > 1 else 68); out = []; ch = [((62, 65, 69, 72, 76), 38), ((59, 64, 65, 69), 43), ((60, 64, 67, 71, 74), 36), ((61, 65, 67, 71), 45)]; t = 0; i = seed
    while t < dur:
        v, bs = ch[i % 4]; [out.append((0, n, t + .018 * k + r.uniform(0, .02), 1.9 * b, 38 - 3 * k)) for k, n in enumerate(v)]
        out += [(1, bs, t, 1.1 * b, 58), (1, bs + 7, t + 1.33 * b, .6 * b, 44)] + [(9, n, t + q * b, .1, vv) for n, q, vv in ((51, 0, 28), (51, 1, 32), (51, 1.67, 20))]
        if swing > 1 and i % 2: out += [(0, v[-1] + 3, t + 1.5 * b, .35, 34), (0, v[-1], t + 1.75 * b, .35, 32)]
        t += 2 * b; i += 1
    return out, {0: 4, 1: 32}, 70
def sting(dur):
    return [(0, n, .05 * j, 2.2, 46) for j, n in enumerate((69, 73, 76, 81))] + [(2, n, 0, dur, 40) for n in (45, 52, 57)], {0: 0, 2: 48}, 60
M = np.zeros((N, 2))
for name, t0, t1, fn, g, desk in (("intro", 0, t_in + .8, lambda d: intro(d), .7, "piano + string pad, misterius-hangat"),
                                  ("s1", t_in + .2, b1 - .8, lambda d: jazz(d, 0), .5, "jazz ringan & elegan"),
                                  ("s2", b1 - 1.0, E.dur - 3.8, lambda d: jazz(d, 1, 1.2), .5, "jazz sedikit lebih jenaka (Andre)"),
                                  ("akhir", E.dur - 3.9, E.dur, lambda d: sting(d), .6, "aksen penutup 'bersambung'")):
    d = t1 - t0; notes, pg, bpm = fn(d + .5); x = midi(P / f"build/{NAME}_m_{name}.mid", notes, pg, bpm)[:int((d + .3) * SR)]
    put(M, fade(x, d + .3, .8, .8), t0, g); cue(t0, f"Musik: {name}", "", "", desk, "duck -8 dB saat dialog")

env = np.convolve(np.abs(D[:, 0])[::48], np.ones(260) / 260, "same"); env = np.repeat(env, 48); env = np.pad(env, (0, max(0, N - len(env))))[:N]; duck = 1 - .6 * np.clip(env / .05, 0, 1)
mix = (D + M * duck[:, None] * 3.0 + A * (.6 + .4 * duck[:, None]) * 2.6 + X * 1.6)[:int(E.dur * SR)]
sf.write(P / f"build/{NAME}_mix.wav", (mix * min(1, .89 / np.abs(mix).max())).astype(np.float32), SR, subtype="FLOAT")
CUE.sort(key=lambda c: c[0]); json.dump(CUE, open(P / f"build/{NAME}_cue.json", "w"), ensure_ascii=False, indent=0); print("mix", NAME, round(E.dur, 1), "dtk; cue", len(CUE))
