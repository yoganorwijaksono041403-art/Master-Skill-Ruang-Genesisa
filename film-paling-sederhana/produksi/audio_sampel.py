"""Audio berlapis 5 sampel: dialog (ElevenLabs) + ambience & Foley (ElevenLabs SFX) + Foley prosedural
+ musik orisinal per emosi (FluidSynth, FluidR3_GM lisensi MIT) + ducking di bawah dialog. Keluaran build/mix.wav + cue sheet."""
import json, subprocess
import numpy as np, soundfile as sf, mido
from sfx import SR, verb, lp, hp, bp, mk, norm, nz, T
import sampel as V

SUARA = V.SU; FX = SUARA.parent / "sfx"; N = int(V.TOTAL * SR) + SR
def load(f, sr=SR):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64); return x
def put(A, x, t, g, pan=0.0):
    if x.ndim == 1: x = x[:, None] * [1, 1]
    x = x * [min(1, 1 - pan), min(1, 1 + pan)]; i = int(max(0, t) * SR); s = int(max(0, -t) * SR); x = x[s:]; n = min(len(x), N - i)
    if n > 0: A[i:i + n] += x[:n] * g
CUE = []
def cue(t, aksi, sfx="", amb="", mus="", mix=""): CUE.append((round(float(t), 2), aksi, sfx, amb, mus, mix))

# ---------------------------------------------------------------- dialog
D = np.zeros((N, 2)); PAN = {"opening": dict(g=.35, r=.12), "ngobrol": dict(g=-.3, r=.3), "closeup": dict(g=-.05), "struk": dict(p=.25, r=-.2), "penutup": dict(n=0)}
for k, S in enumerate(V.SEG):
    t0 = V.T0[k]
    for i, w, a, b in S["L"]:
        x, _ = V.wav(i); x = hp(x, 70); x = x * (10 ** (-17 / 20) / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)))
        y = verb(x, .35, .075, 4500) if w != "n" else verb(x, .6, .04, 6000)
        if S["name"] == "opening" and w == "g": y = y * np.clip(np.linspace(.75, 1.0, len(y)), 0, 1)[:, None]   # Genesis mendekat
        put(D, y, t0 + a, 1.0, PAN[S["name"]].get(w, 0)); cue(t0 + a, f"{w.upper()} bicara: {V.TXT[i][:38]}…", "", "", "", "dialog -17 dBFS RMS, ruang kafe kecil" if w != "n" else "narator kering, intim")

# ---------------------------------------------------------------- ambience
A = np.zeros((N, 2)); kafe = load(FX / "amb_kafe.mp3"); car = load(FX / "mobil_menjauh.mp3")
def loop(x, d): r = int(np.ceil(d * SR / len(x))); y = np.concatenate([x] * r); return y[:int(d * SR)]
for k, S in enumerate(V.SEG):
    t0, d = V.T0[k], S["dur"]
    if S["name"] in ("opening", "ngobrol", "closeup", "struk"):
        g = dict(opening=.9, ngobrol=.75, closeup=.42, struk=.6)[S["name"]]; y = loop(kafe[int(k * 2.3 * SR):], d) if len(kafe) > int(k * 2.3 * SR) + SR else loop(kafe, d)
        if S["name"] == "closeup": y = np.stack([lp(y[:, c], 2600) for c in (0, 1)], 1)       # fokus ke Genesis: ruang meredup
        f = np.interp(np.arange(len(y)) / SR, [0, .4, d - .4, d], [0, 1, 1, 0])[:, None]; put(A, y * f, t0, g)
        cue(t0, f"[{S['label']}]", "", "kafe malam: obrolan samar, cangkir, mesin espresso" + (" (redup, low-pass)" if S["name"] == "closeup" else ""), "", f"ambience {g:.2f}")
    else:
        city = np.stack([lp(nz(d), 300) * .5 + bp(nz(d), 300, 1800) * .05 for _ in (0, 1)], 1); f = np.interp(np.arange(len(city)) / SR, [0, .6, 7.0, 7.8], [0, 1, 1, 0])[:, None]; put(A, city * f, t0, .35)
        put(A, car, t0 + .1, 1.1); cue(t0 + .1, "Sedan hitam melaju menjauh di aspal basah", "mesin halus + desis ban basah, memudar sesuai jarak", "kota malam basah", "", "mobil 1.1, memudar alami bersama jarak")

# ---------------------------------------------------------------- Foley
X = np.zeros((N, 2)); S0 = V.SEG[0]; ga = S0["L"][0][2]; st = load(FX / "langkah_kayu.mp3")
put(X, st, V.T0[0] + ga - .4 - .35, .9, .3); cue(V.T0[0] + ga - .4, "Genesis berjalan masuk dari kanan", "langkah sepatu kulit di lantai kayu (6 langkah)", "", "", "pan kanan, berhenti saat Genesis berhenti")
cl = lambda f, k: verb(norm(np.sum([a * np.sin(2 * np.pi * q * T(.5)) * np.exp(-T(.5) * kk) for q, kk, a in ((f, k, 1), (f * 2.32, k * 1.4, .5), (f * 4.1, k * 2, .25))], 0), .5), .5, .2)
put(X, cl(1850, 22), V.T0[0] + .9, .09, -.2); put(X, cl(1420, 17), V.T0[1] + 2.1, .12, -.25); cue(V.T0[0] + .9, "Cangkir diletakkan di meja tamu lain", "denting cangkir & tatakan", "", "", "jauh, kecil")
for k in (0, 1):   # kendaraan lewat di balik kaca (sinkron dengan cahaya lampu mobil di jendela)
    for t_ in (1.5, 6.8):
        q = T(3.0); w = lp(nz(3.0), 480) * np.exp(-((q - 1.4) / .6) ** 2); y = verb(norm(w, .4), .8, .25); y = np.stack([lp(y[:, 0], 900), lp(y[:, 1], 900)], 1)
        put(X, y, V.T0[k] + t_, .12, .4 * np.sin(t_)); cue(V.T0[k] + t_, "Lampu mobil melintas di luar kaca", "mobil lewat, teredam kaca (low-pass)", "", "", "-24 dB, terdengar dari luar ruangan")
S3 = V.SEG[3]; ts = V.T0[3] + S3["L"][0][3] - .55; sk = load(FX / "struk_stempel.mp3")
put(X, sk, ts - 1.45, 1.0); put(X, verb(norm(mk("kertas")[:, 0] if mk("kertas").ndim > 1 else mk("kertas"), .4), .3, .1), V.T0[3] + .25, .25)
cue(V.T0[3] + .25, "Struk diletakkan & digeser ke tengah meja", "gesekan kertas di meja kayu", "", "", "dekat, tengah"); cue(ts, "Stempel LUNAS menekan struk", "hentakan stempel karet", "", "aksen musik (pengungkapan)", "puncak kecil, sinkron frame")

# ---------------------------------------------------------------- musik orisinal per emosi
def midi(path, notes, progs, bpm):
    m = mido.MidiFile(ticks_per_beat=480); tk = lambda s: int(s * bpm / 60 * 480); ev = []
    for ch, n, t, d, v in notes: ev += [(tk(t), "note_on", ch, n, v), (tk(t + d), "note_off", ch, n, 0)]
    ev.sort(key=lambda e: (e[0], e[1] == "note_on")); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    for c, p in progs.items(): tr.append(mido.Message("program_change", channel=c, program=p))
    last = 0
    for t, ty, c, n, v in ev: tr.append(mido.Message(ty, channel=c, note=int(n), velocity=int(max(1, min(127, v))), time=t - last)); last = t
    m.save(path); wv = str(path).replace(".mid", ".wav"); subprocess.run(["fluidsynth", "-ni", "-g", "0.7", "-r", str(SR), "-F", wv, "/usr/share/sounds/sf2/FluidR3_GM.sf2", str(path)], check=True, capture_output=True)
    x, _ = sf.read(wv); return x
r = np.random.default_rng(4); M = np.zeros((N, 2))
def jazz(dur, seed):          # percakapan santai: piano elektrik + bass + brush ride, ringan & elegan
    b = 60 / 70; out = []; ch = [((62, 65, 69, 72, 76), 38), ((59, 64, 65, 69), 43), ((60, 64, 67, 71, 74), 36), ((61, 65, 67, 71), 45)]
    t = 0; i = seed
    while t < dur:
        v, bs = ch[i % 4]; [out.append((0, n, t + .018 * k + r.uniform(0, .02), 1.9 * b, 40 - 3 * k)) for k, n in enumerate(v)]
        out.append((1, bs, t, 1.1 * b, 60)); out.append((1, bs + 7, t + 1.33 * b, .6 * b, 46)); [out.append((9, n, t + q * b, .1, vv)) for n, q, vv in ((51, 0, 30), (51, 1, 34), (51, 1.67, 22))]
        t += 2 * b; i += 1
    return out, {0: 4, 1: 32}, 70
def tender(dur):              # close-up: piano lembut + string pad rendah, ruang untuk dialog
    out = []; prog = [(50, (62, 65, 69)), (46, (58, 62, 65)), (53, (60, 65, 69)), (48, (60, 64, 67))]; t = 0; k = 0
    while t < dur: root, tri = prog[k % 4]; out += [(2, root, t, 3.4, 40), (2, root + 12, t, 3.4, 30)] + [(0, n, t + .25 * j, 1.6, 34) for j, n in enumerate(tri)]; t += 3.4; k += 1
    return out, {0: 0, 2: 48}, 70
def reveal(dur, hit):         # struk: denyut tegang (string tremolo rendah) lalu aksen pengungkapan saat stempel
    out = [(2, 40, 0, hit, 34), (2, 47, 0, hit, 26), (3, 28, 0, hit, 40)]
    for t in np.arange(.4, hit, .5): out.append((0, 76 if int(t * 2) % 2 else 74, t, .3, 18))
    out += [(2, n, hit, dur - hit, 48) for n in (45, 52, 57, 61)] + [(0, n, hit + .05 * j, 2.5, 52) for j, n in enumerate((69, 73, 76))] + [(4, 33, hit, 2.0, 70)]
    return out, {0: 10, 2: 49, 3: 42, 4: 47}, 60
def theme(dur):               # penutup: piano + strings, tema emosional naik ke judul
    out = []; prog = [((57, 60, 64), 45), ((53, 57, 60), 41), ((48, 52, 55), 36), ((55, 59, 62), 43), ((57, 60, 64), 45), ((53, 57, 60), 41), ((50, 53, 57), 38), ((52, 56, 59), 40)]
    mel = [76, 74, 72, 71, 72, 74, 77, 76]
    for k, (tri, bs) in enumerate(prog):
        t = k * 2.2; v = 34 + int(14 * k / 7)
        if t > dur: break
        out += [(2, n, t, 2.25, v - 6) for n in tri] + [(3, bs, t, 2.25, v)] + [(0, mel[k], t + .1, 1.6, v + 6), (0, tri[0] + 12, t + 1.1, .9, v - 4)]
    out += [(2, n, 17.6, 4.5, 50) for n in (57, 64, 69)] + [(0, 81, 17.6, 3.5, 50)]
    return out, {0: 0, 2: 48, 3: 42}, 60
for k, S in enumerate(V.SEG):
    t0, d = V.T0[k], S["dur"]; nm = S["name"]
    if nm in ("opening", "ngobrol"): notes, pg, bpm = jazz(d + .5, k); g = .55; desk = "jazz ringan & elegan (piano elektrik, bass, brush)"
    elif nm == "closeup": notes, pg, bpm = tender(d + .5); g = .5; desk = "piano lembut + string pad rendah"
    elif nm == "struk": hit = S["L"][0][3] - .55; notes, pg, bpm = reveal(d + .5, hit); g = .6; desk = "denyut tegang → aksen pengungkapan saat stempel"
    else: notes, pg, bpm = theme(d + 1); g = .75; desk = "tema piano + strings, naik ke judul penutup"
    # waktu catatan dalam detik -> tempo midi; konversi ke ketukan tidak perlu karena tk() pakai detik & bpm yang sama
    x = midi(V.P / f"build/m{k}.mid", notes, pg, bpm); x = x[:int((d + .3) * SR)]
    f = np.interp(np.arange(len(x)) / SR, [0, .5, max(.6, d - .6), d + .3], [0, 1, 1, 0])[:, None]; put(M, x * f, t0, g); cue(t0, f"Musik: {S['label']}", "", "", desk, "di-duck -8 dB saat dialog")

# ---------------------------------------------------------------- mix
env = np.convolve(np.abs(D[:, 0])[::48], np.ones(260) / 260, "same"); env = np.repeat(env, 48); env = np.pad(env, (0, max(0, N - len(env))))[:N]; duck = 1 - .6 * np.clip(env / .05, 0, 1)
mix = D + M * duck[:, None] * 3.0 + A * (.6 + .4 * duck[:, None]) * 2.6 + X * 1.6
db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("dialog", db(D), "musik", db(M * duck[:, None]), "amb", db(A), "foley", db(X), "puncak", round(np.abs(mix).max(), 2))
mix = mix[:int(V.TOTAL * SR)]; sf.write(V.P / "build/mix.wav", (mix * min(1, .89 / np.abs(mix).max())).astype(np.float32), SR, subtype="FLOAT")
CUE.sort(key=lambda c: c[0]); json.dump(CUE, open(V.P / "build/cue.json", "w"), ensure_ascii=False, indent=0); print("cue", len(CUE))
