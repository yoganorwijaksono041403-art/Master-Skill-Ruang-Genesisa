"""Audio episode 2: dialog + musik orisinal (FluidR3 GM) per adegan + suasana + SFX sinkron gambar"""
import subprocess, mido, numpy as np, soundfile as sf, sys
from sfx import *
import ep2 as V
TT = V.TAIL + .3; N = int(TT * SR); w = V.w; L0, L1 = V.L0, V.L1
ST = {}
for k, (n, t) in enumerate(V.SHOTS): ST.setdefault(n, []).append((t, V.SHOTS[k + 1][1] if k + 1 < len(V.SHOTS) else V.TAIL))
KM, KS, KP = (w("G", 8, q) for q in ("kemampuan", "kesempatan", "perencanaan"))
def midi():
    m = mido.MidiFile(ticks_per_beat=480); bpm = 66; tk = lambda s: int(s * bpm / 60 * 480); ev = []; b = 60 / bpm; r = np.random.default_rng(4)
    def note(ch, n, t, d, v): ev.append((tk(max(0, t)), "note_on", ch, n, v)); ev.append((tk(max(0, t) + d), "note_off", ch, n, 0))
    prog = [((62, 65, 69, 72, 76), 38), ((59, 64, 65, 69), 43), ((60, 64, 67, 71, 74), 36), ((61, 65, 67, 71), 45)]; pia = [(50, 57, 65, 69), (46, 53, 62, 69), (53, 60, 65, 72), (48, 55, 64, 67)]; pad = [(50, 57, 62, 65), (46, 53, 58, 62), (43, 50, 55, 58), (45, 52, 57, 61)]
    def jazz(t0, t1, s=.9):
        i = 0; t = t0
        while t < t1 - .8:
            v, bs = prog[i % 4]; [note(0, n, t + .018 * q + r.uniform(0, .02), 1.85 * b, int((45 - 3 * q) * s + r.integers(0, 5))) for q, n in enumerate(v)]; note(1, bs, t, 1.1 * b, int(62 * s)); note(1, bs + 7, t + 1.33 * b, .6 * b, int(46 * s)); [note(9, n, t + q * b, .1, vv) for n, q, vv in ((51, 0, 32), (51, 1, 36), (51, 1.67, 22), (42, 1, 22))]; i += 1; t = t0 + i * 2 * b
    def piano(t0, t1, v=34, st=0):
        i = 0; t = t0
        while t < t1 - 1.0: c = pia[i % 4]; [note(4, n, t + q * .62, 3.0, v + 3 * (q == 3) + int(r.integers(0, 4))) for q, n in enumerate(c)]; [note(2, n, t, 2.9, st + min(12, 2 * i)) for n in c[:3]] if st else None; i += 1; t += 2.75
    def gelap(t0, t1):
        i = 0
        while t0 + i * 3.4 < t1: t = t0 + i * 3.4; [note(2, n, t, 3.7, 40 + 4 * i) for n in pad[i % 4]]; note(3, pad[i % 4][0] - 12 + 12, t, 3.6, 46 + 4 * i); i += 1
    la = ST["ladang"][0]; piano(.25, la[0], 30); piano(la[0] + .1, la[1] + .6, 36, 24); jazz(ST["dua"][0][0], ST["truk"][0][0] + .3); note(1, 38, L1("G", 1) + 2.35, .5, 58); note(0, 62, L1("G", 1) + 2.35, .5, 44)                    # hening saat truk lewat, satu ketuk penutup lelucon
    piano(L0("R", 1), ST["tinggi"][0][0] + .3, 30); gelap(ST["tinggi"][0][0], ST["tinggi"][0][1] + .3); piano(L0("G", 2) - .2, ST["timbang"][0][0], 32, 18); gelap(ST["timbang"][0][0] + .2, w("G", 4, "itu") - .2); piano(L0("R", 2) - .1, ST["keluarga"][0][0] + .2, 28); piano(ST["keluarga"][0][0] + .2, ST["keluarga"][0][1], 38, 24); piano(L0("G", 7), L0("G", 8) - .4, 30, 18)
    T0 = L0("G", 8) - .3                                                                      # musik bertambah lapis setiap kata: piano -> string -> bas -> penuh
    for t, c, v in ((T0, (50, 57, 65), 34), (KM - .05, (46, 53, 62, 65), 42), (KS - .05, (53, 60, 65, 69), 50), (KP - .05, (48, 55, 64, 67, 72), 56), (KP + 1.6, (53, 60, 65, 69, 77), 60)): [note(4, n, t + .16 * q, 3.2, v) for q, n in enumerate(c)]; [note(2, n + 12 * (q > 1), t, 2.4, v - 6) for q, n in enumerate(c[:4])]; note(3, c[0] - 12, t, 2.2, v)
    piano(KP + 4.0, V.TAIL - 1.2, 34, 20)
    ev.sort(key=lambda e: e[0]); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    for c, p in ((0, 4), (1, 32), (2, 48), (3, 43), (4, 0)): tr.append(mido.Message("program_change", channel=c, program=p))
    last = 0
    for t, ty, c, n, v in ev: tr.append(mido.Message(ty, channel=c, note=int(n), velocity=int(max(0, min(127, v))), time=t - last)); last = t
    m.save("build/m2.mid"); subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", str(SR), "-F", "build/m2.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "build/m2.mid"], check=True, capture_output=True); x, _ = sf.read("build/m2.wav"); return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
CUE = []
def put(A, x, t, g, d=None, pan=0):
    if x.ndim == 1: x = x[:, None] * [1, 1]
    x = x * [1 - max(0, pan) * .7, 1 + min(0, pan) * .7]; i = int(max(0, t) * SR); n = min(len(x), N - i)
    if n > 0: A[i:i + n] += x[:n] * g
    if d: CUE.append((t, d[0], d[1], g))
D = np.zeros((N, 2)); t = np.arange(N) / SR
def room(x, pan, d=.35, wt=.07): y = verb(x, d, wt, 4500); return y * [1 - max(0, pan) * .25, 1 + min(0, pan) * .25]
for sp, pan in (("G", -.35), ("R", .4)):
    x, sr = V.wav(sp)
    if x is None: print("(!) suara", sp, "belum ada"); continue
    x = hp(x, 75); g = 10 ** (-17 / 20) / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))
    for (s, i), (a, b) in V.LN.items():
        if s == sp:
            q0, q1 = V.J[sp][i]["seg"]; y = x[int(q0 * SR):int(q1 * SR)] * g; ac = y[np.abs(y) > .015]; y = y * float(np.clip((10 ** (-16.5 / 20) / np.sqrt(np.mean(ac ** 2))) ** .7, .7, 1.8)); f = min(480, len(y) // 4); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); put(D, room(y, pan), a, 1)
env = np.convolve(np.abs(D[:, 0])[::48], np.ones(300) / 300, "same"); env = np.repeat(env, 48); env = np.pad(env, (0, max(0, N - len(env))))[:N]; duck = 1 - .60 * np.clip(env / .05, 0, 1)
box = lambda a, b, s=.35: np.interp(t, [a - s, a, b - s, b], [0, 1, 1, 0]); sh = lambda n, k=0: ST[n][k]
mg = np.maximum.reduce([box(*sh("tinggi")), box(*sh("janji")), box(*sh("timbang"))]); ld = np.maximum(box(*sh("ladang")), box(*sh("tumbuh"))); klg = box(*sh("keluarga")); kafe = np.clip(1 - mg - ld - klg, 0, 1)
n = np.random.default_rng(5); wn = lambda: n.standard_normal(N); st2 = lambda f: np.stack([f(), f()], 1)
# --- suasana per lokasi
rain = st2(lambda: lp(wn(), 1500) * .5 + bp(wn(), 2200, 7000) * .05); hujan_luar = st2(lambda: bp(wn(), 900, 6500) * .06 + lp(wn(), 700) * .12)
def tetes(k, f0, f1, g):                                                # tetes di kanopi / jendela
    y = np.zeros((N, 2)); r = np.random.default_rng(9)
    for _ in range(int(TT * k)): c = r.uniform(f0, f1); q = T(.05); p = r.uniform(.2, .8); i0 = int(r.uniform(0, TT - .1) * SR); z = np.sin(2 * np.pi * c * q) * np.exp(-q * 160) * r.uniform(.2, 1) * g; m_ = min(len(z), N - i0); y[i0:i0 + m_] += z[:m_, None] * [1 - p, p]
    return y
mur = np.stack([sum(bp(wn(), f, f * 1.45) * np.clip(lp(np.abs(wn()), 3.5) * 1.1, 0, 2) for f in (260, 420, 700, 1050)) for _ in (0, 1)], 1); e_ = lambda x: x[:, None]
A = rain * .030 * e_(kafe) + mur * .060 * e_(kafe) + e_(lp(wn(), 120)) * .05 * e_(kafe) + tetes(9, 700, 1600, .010) * e_(kafe)
A = A * 1.0
A += e_(mg * lp(wn(), 220)) * .06 + st2(lambda: bp(wn(), 300, 900)) * .006 * e_(mg)                                              # ruang metafora: angin rendah
def burung(a, b, g, f=3400, k=2.2):
    y = np.zeros((N, 2)); r = np.random.default_rng(3); q0 = a
    while q0 < b - .3:
        p = r.uniform(.15, .85)
        for m_ in range(r.integers(2, 5)): q = T(.07); z = np.sin(2 * np.pi * (f + r.uniform(-500, 700) + 900 * np.sin(q * 60)) * q) * np.sin(np.pi * q / .07) * g; i0 = int((q0 + m_ * .11) * SR); y[i0:i0 + len(z)] += z[:, None] * [1 - p, p]
        q0 += r.uniform(.4, 1.6) / k * 2
    return y
angin = st2(lambda: bp(wn(), 220, 1300) * (1 + .5 * np.sin(2 * np.pi * .22 * t))); A += angin * .034 * e_(ld) + burung(sh("tumbuh")[0] + .6, sh("tumbuh")[1], .030) + st2(lambda: lp(wn(), 180)) * .05 * e_(klg)
# --- efek
X = np.zeros((N, 2)); cl = lambda f, k: verb(norm(modes((f, f * 2.32, f * 4.1), (k, k * 1.4, k * 2), (1, .5, .25), .5), .5), .5, .2)
def hiss(d=1.5): q = T(d); return norm(hp(nz(d), 2600) * np.minimum(q / .12, 1) * np.exp(-q * 1.5), .3)
def bell(): return verb(norm(modes((2640, 3960, 5930), (7, 9, 12), (1, .6, .3), .7), .5), .8, .3)
def clunk(): d = .5; q = T(d); y = modes((95, 210, 470), (14, 22, 40), (1, .6, .4), d) + bp(nz(d), 700, 2400) * np.exp(-q * 70) * .35; y = y * np.minimum(q / .004, 1); return verb(norm(y, .5), 1.6, .35)
def geser(): d = .55; q = T(d); return norm(bp(nz(d), 180, 900) * (.6 + .4 * np.sin(q * 190)) * np.sin(np.pi * q / d) ** .7, .4)
def tuang(d=1.6): q = T(d); return norm(bp(nz(d), 500, 2400) * (.7 + .3 * lp(nz(d), 18) * 6).clip(0, 1.5) * np.minimum(q / .1, 1) * np.minimum((d - q) / .3, 1), .3)
def beep(): q = T(.13); return np.sin(2 * np.pi * 1850 * q) * np.hanning(len(q)) * .3
def tap(): return norm(modes((420, 900, 2100), (90, 120, 160), (1, .5, .3), .08), .4)
def kendaraan(xt, y0, mk_, g, tone=78, near=1.0):
    """mesin + ban basah; keras & arah stereo dihitung dari posisi mobil yang tampak"""
    dx = xt - mk_[0]; r = np.sqrt(dx ** 2 + y0 ** 2); am = (near / r) ** 1.25; ph = 2 * np.pi * np.cumsum(tone * (1 + .05 * np.tanh(-np.gradient(r) * SR / 6))) / SR
    en = (np.sin(ph) + .6 * np.sin(2 * ph + .4) + .35 * np.sin(3 * ph) + .2 * np.sin(4.5 * ph)) * .28; ban = bp(wn(), 500, 3800) * .5 + lp(wn(), 300) * .5; y = (en + ban) * am * g; p = np.clip(dx / (abs(y0) * 1.6), -1, 1) * mk_[1]; return np.stack([y * np.sqrt((1 - p) / 2), y * np.sqrt((1 + p) / 2)], 1)
def jam(): return norm(modes((1900, 3100, 5200), (120, 160, 220), (1, .5, .3), .05), .4)
la, tr_, tg, jj, tb, kl, tu = (sh(q)[0] for q in ("ladang", "truk", "tinggi", "janji", "timbang", "keluarga", "tumbuh"))
put(X, mk("kain"), .35, .08, ("Genesis menangkap inti keluhan Riki", "Gerak kain jas"), -.3); put(X, mk("whoosh"), la - .22, .14, ("Masuk ke ladang senja", "Whoosh transisi")); put(X, mk("sub"), la, .22); put(X, mk("cincin"), w("G", 0, "yang"), .07, ("Judul EPISODE 2 menyala di langit", "Denting logam halus"))
put(X, mk("kain"), L0("R", 0) - .1, .12, ("Riki menunjuk: \"Nah!\"", "Gerak lengan"), .4); put(X, cl(1420, 17), L1("R", 0) + .15, .06, ("Aktivitas pengunjung", "Cangkir pengunjung, jauh"), .7)
# truk: kiri ke kanan, posisi sama dengan gambar (x = -8.5 + 6.4 (t+.15), y = 6.9)
tt = t - tr_; xt = -8.5 + 6.4 * (tt + .15); dx = xt + .5; r = np.sqrt(dx ** 2 + 6.9 ** 2); am = (6.9 / r) ** 1.8 * np.interp(tt, [-.5, .1, 2.6, 3.6], [0, 1, 1, 0]); ph = 2 * np.pi * np.cumsum(36 * (1 + .05 * np.tanh(-dx / 4))) / SR; jt = 1 + .25 * lp(wn(), 14) / .05 * .05
msn = np.tanh(1.8 * (np.sin(ph) + .7 * np.sin(2 * ph + .3) + .5 * np.sin(3 * ph) + .3 * np.sin(5 * ph))) * .32 + bp(wn(), 60, 320) * .9 + bp(wn(), 700, 2600) * .10; y = lp(msn * jt, 700) * am; p = np.clip(dx / 9, -1, 1) * .8; X += np.stack([y * np.sqrt((1 - p) / 2), y * np.sqrt((1 + p) / 2)], 1) * .42; CUE.append((tr_, "Truk besar melintas di luar jendela setelah \"satu truk\"", "Mesin diesel berat teredam kaca, kiri ke kanan mengikuti posisi truk", .75))
for q in range(9): put(X, cl(1500 + 60 * (q % 3), 26), tr_ + .75 + .085 * q, .018 + .012 * abs(np.sin(q)), ("Cangkir bergetar karena truk", "Denting cangkir halus") if q == 0 else None, .2)
put(X, mk("napas"), L0("R", 1) - .3, .09, ("Riki berubah serius", "Tarikan napas"), .3); put(X, mk("kain"), L0("R", 1) + 1.2, .07, None, .3)
put(X, mk("whoosh"), tg - .2, .12, ("Riki kecil di bawah tangga tuntutan", "Whoosh transisi"))
for q in range(5): put(X, clunk(), tg + .12 * q, .13 + .02 * q, ("Lampu tuntutan menyala berurutan", "Sakelar lampu panggung bergema") if q == 0 else None, (-.4, .4, -.3, .3, 0)[q])
put(X, mk("kain"), w("G", 2, "dua") - .35, .09, ("Genesis mengangkat tangan: dua hal", "Gesekan kain jas"), -.3)
put(X, mk("sub"), jj, .20, ("Dua cincin bertaut", "Dentum sub rendah")); put(X, mk("cincin"), jj + .25, .16, ("Cincin berkilau", "Denting cincin panjang"))
put(X, mk("sub"), tb, .20, ("Timbangan muncul", "Dentum sub rendah")); put(X, clunk(), w("G", 4, "seseorang") - .1, .16, ("Bibit 2 tahun disorot", "Sakelar lampu"), -.4); put(X, clunk(), w("G", 4, "pencapaian") - .05, .20, ("Rumah dan piala puluhan tahun disorot", "Sakelar lampu"), .4)
tj = w("G", 4, "puluhan"); q_ = T(.9); krk = norm(bp(nz(.9), 240, 900) * (.5 + .5 * np.sin(q_ * 2 * np.pi * (26 - 12 * q_))) * np.sin(np.pi * q_ / .9), .35); put(X, krk, tj + .02, .22, ("Lengan timbangan jatuh ke kanan", "Derit logam"), .2); put(X, mk("boom"), tj + .55, .16, ("Piring kanan menghantam batas", "Hentakan berat"), .3); put(X, mk("cincin"), tj + .6, .08, None, .3)
for q in np.arange(kl + .1, sh("keluarga")[1] - .1, 1.0): put(X, jam(), q, .035, ("Jam lemari di ruang keluarga", "Detak jam pelan") if q < kl + .5 else None, .5)
put(X, cl(1300, 15), kl + 1.1, .05, ("Teh di meja", "Denting teko"), .1)
put(X, mk("whoosh"), tu - .22, .14, ("Kembali ke ladang yang sama", "Whoosh transisi"))
def tumbuh_(d, f0, f1): q = T(d); return norm((bp(nz(d), 900, 4200) * .5 + sum(np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(q)) * z) / SR) * g for z, g in ((1, .5), (1.5, .3), (2, .2)))) * np.sin(np.pi * q / d) ** .8, .3)
for q, (nm, f0, f1, d) in zip((w("G", 8, "proses"), KM, KS, KP), (("Kecambah muncul", 420, 620, .9), ("Tanaman muda meninggi", 520, 780, 1.0), ("Pohon tumbuh besar", 390, 780, 1.2), ("Pohon berbuah, bibit baru berbaris", 660, 990, 1.3))): put(X, tumbuh_(d, f0, f1), q - .05, .075, (nm, "Desir daun dan nada naik")); put(X, mk("sub"), q, .10)
put(X, cl(1300, 15), V.END + 2.3, .05, ("Kembali ke kafe", "Cangkir diletakkan, jauh"), .6); put(X, mk("boom"), V.KARTU, .22, ("Gambar menggelap, BERSAMBUNG", "Boom sinematik"))
mus = np.interp(t, [0, 1.0, L0("G", 0), L1("G", 0), L1("G", 0) + .8, L0("R", 0), sh("truk")[0], sh("truk")[0] + .5, sh("truk")[1], L0("G", 8) - .3, L1("G", 8) - .2, L1("G", 8) + .7, V.KARTU, V.TAIL - .8, V.TAIL], [.0, 1.9, 1.5, 1.6, 2.2, 1.4, 1.3, .8, 1.5, 1.0, 1.2, 2.9, 2.6, 1.8, 0]); fade = np.interp(t, [0, .4, V.TAIL - .7, V.TAIL], [0, 1, 1, 0]); M = midi()
mix = D + (M * (mus * duck)[:, None] + A * 1.5 * (.5 + .5 * duck[:, None]) + X * (.45 + .55 * duck[:, None])) * fade[:, None]; db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("dialog", db(D), "musik", db(M * (mus * duck)[:, None]), "amb", db(A * 1.5), "sfx", db(X), "puncak", round(np.abs(mix).max(), 2)); sf.write("build/mix2.wav", (mix * min(1, .9 / np.abs(mix).max())).astype(np.float32), SR, subtype="FLOAT")

fm = lambda x: f"{int(x // 60):02d}:{x % 60:05.2f}"; B = [q[1] for q in V.SHOTS] + [V.TAIL]
NM = dict(cu_gen="Genesis", ladang="Ladang senja", cr2="Riki", dua="Meja kafe", cg2="Genesis dekat", truk="Truk lewat", tinggi="Tangga tuntutan", ots_g="Genesis lewat bahu Riki", janji="Dua cincin", timbang="Timbangan", keluarga="Ruang keluarga", tumbuh="Pohon tumbuh", tutup="Riki merenung"); AM = dict(ladang="Angin ladang", tumbuh="Angin ladang dan burung", tinggi="Ruang kosong, angin rendah", janji="Ruang kosong, angin rendah", timbang="Ruang kosong, angin rendah", keluarga="Kamar hening, jam lemari")
o = ["# AUDIO CUE SHEET - UMUR 20-AN, EPISODE 2", "", "TIMESTAMP | VISUAL ACTION | SOUND EFFECT | AMBIENCE", "---|---|---|---"]
for k, (nm, a0) in enumerate(V.SHOTS):
    for q in sorted(z for z in CUE if a0 - .3 <= z[0] < B[k + 1] - .3): o.append(f"{fm(max(0, q[0]))} | [{NM[nm]}] {q[1]} | {q[2]} | {AM.get(nm, 'Kafe: percakapan samar, hujan di kaca')}")
open("build/cue2.md", "w").write("\n".join(o) + "\n"); f = fade[:, None]; Mx = M * (mus * duck)[:, None] * f; Ax = A * 1.5 * (.5 + .5 * duck[:, None]) * f; Xx = X * (.45 + .55 * duck[:, None]) * f; r_ = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-7)
print("dialog minus latar (dB)", " ".join(f"{sp}{i}:{r_(D, x, y) - r_(Mx + Ax + Xx, x, y):.0f}" for (sp, i), (x, y) in V.LN.items()))
for k, (nm, a0) in enumerate(V.SHOTS): print(f"{nm}:{r_(mix, a0, B[k + 1]):.0f}/m{r_(Mx, a0, B[k + 1]):.0f}/a{r_(Ax, a0, B[k + 1]):.0f}/x{r_(Xx, a0, B[k + 1]):.0f}", end="  ")
