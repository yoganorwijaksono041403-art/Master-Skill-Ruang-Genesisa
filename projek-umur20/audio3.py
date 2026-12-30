"""Audio episode 3: dialog + musik orisinal (FluidR3 GM) per adegan + suasana + SFX sinkron gambar"""
import subprocess, mido, numpy as np, soundfile as sf, sys
from sfx import *
import ep3 as V
TT = V.TAIL + .3; N = int(TT * SR); w = V.w; L0, L1 = V.L0, V.L1
ST = {}
for k, (n, t) in enumerate(V.SHOTS): ST.setdefault(n, []).append((t, V.SHOTS[k + 1][1] if k + 1 < len(V.SHOTS) else V.TAIL))
TD = 1.75; T8 = L0('G', 8)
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
    for q in range(8): note(3, 38, .1 + q * .5, .42, 52 + 3 * q); note(2, (50, 53)[q // 4], .1 + q * .5, .42, 40 + 3 * q)                                  # denyut menegang di garis start
    jazz(ST["kopi"][0][0] + .1, ST["mundur"][0][0] - .1); piano(ST["mundur"][0][0], ST["balik"][0][0], 32, 20); piano(ST["balik"][0][0], ST["pemula"][0][0], 32, 22); piano(ST["pemula"][0][0], ST["pemula"][0][1] + .3, 38, 28)
    gelap(ST["lari2"][0][0], ST["start2"][0][1]); piano(L0("R", 1) - .3, ST["pov"][0][0], 26); gelap(ST["pov"][0][0], ST["pov"][0][1]); jazz(ST["sruput"][0][0], w("G", 6, "selama") - .4, .8); piano(w("G", 6, "selama") - .2, ST["cek"][0][0], 28)
    for q, x in enumerate(("penghasilan", "kemampuan", "tabungan", "rencana", "target")): t = w("G", 7, x); [note(4, n + q * 2, t, 2.4, 40 + 4 * q) for n in (50, 57, 62)]; note(3, 38 + q * 2, t, 1.7, 42 + 3 * q)
    t = ST["roda"][0][0]; k = 0; m0 = w("G", 8, "mengulang")
    while t < ST["roda"][0][1] - .1: st = .46 if t < m0 else max(.20, .46 - .16 * (t - m0)); [note(2, n, t, st * .9, 40 + min(34, k * 2)) for n in ((50, 57), (50, 58), (50, 57), (49, 56))[(k // 4) % 4]]; note(3, 38, t, st * .8, 48 + min(34, k * 2)); k += 1; t += st
    piano(V.END + 1.0, V.TAIL - 1.2, 32, 18)
    ev.sort(key=lambda e: e[0]); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    for c, p in ((0, 4), (1, 32), (2, 48), (3, 43), (4, 0)): tr.append(mido.Message("program_change", channel=c, program=p))
    last = 0
    for t, ty, c, n, v in ev: tr.append(mido.Message(ty, channel=c, note=int(n), velocity=int(max(0, min(127, v))), time=t - last)); last = t
    m.save("build/m3.mid"); subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", str(SR), "-F", "build/m3.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "build/m3.mid"], check=True, capture_output=True); x, _ = sf.read("build/m3.wav"); return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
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
mg = np.maximum.reduce([box(*sh(q)) for q in ("mundur", "balik", "pemula", "cek", "roda", "kosong")]); std = np.maximum(box(-1, sh("lari")[1], .2), box(sh("lari2")[0], sh("start2")[1], .2)); kafe = np.clip(1 - mg - std, 0, 1)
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
sorak = np.stack([sum(bp(wn(), f, f * 1.5) * (1 + .5 * lp(wn(), 2.5) / .02 * .02) for f in (380, 640, 1000, 1600, 2400)) for _ in (0, 1)], 1) * .5; gs = np.interp(t, [0, 1.6, TD, TD + .35, sh("lari")[1] - .1, sh("lari")[1] + .15], [.35, .30, .35, 1, .9, 0]) + np.interp(t, [sh("lari2")[0] - .1, sh("lari2")[0] + .2, sh("start2")[1] - .4, sh("start2")[1]], [0, .8, .35, 0]); A += sorak * .16 * e_(gs)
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
kp, md, bl, pm, l2, s2, ks, pv, sr, ck, rd = (sh(q)[0] for q in ("kopi", "mundur", "balik", "pemula", "lari2", "start2", "kosong", "pov", "sruput", "cek", "roda"))
q_ = T(.9); dor = norm(nz(.9) * np.exp(-q_ * 26) + lp(nz(.9), 500) * np.exp(-q_ * 7) * 1.2, .9); put(X, verb(dor, 1.8, .35, 5200), TD, .85, ("Tembakan start, pelari lain melesat", "Pistol start, bergema di stadion"))
def tapak(): n_ = int(.10 * SR); z = np.arange(n_) / SR; return lp(nz(.10), 1500) * np.exp(-z * 60) * 1.3 + np.sin(2 * np.pi * 105 * z) * np.exp(-z * 48) * .45
for a0, b0, g in ((sh("lari")[0], sh("lari")[1], .30), (l2, s2, .32)):
    k = 0
    for q in np.arange(np.ceil(a0 * 4.14), b0 * 4.14): put(X, tapak(), q / 4.14 - .06, g, ("Riki berlari", "Langkah lari di lintasan karet, tepat saat telapak menapak") if k == 0 else None, (-.1, .1)[k % 2]); k += 1
put(X, mk("napas"), l2 + .1, .16, ("Riki kelelahan", "Napas berat")); put(X, mk("whoosh"), kp - .25, .14, ("Kembali ke kafe", "Whoosh transisi"))
for i, q in enumerate([z for z in V.Tempuh((-.56, 2.30), (-1.0, -.10), V.T_ANTAR + 1.45, n=5, langkah=13.5, tempo=.52, arah=-1).tapak() if z > kp]): put(X, mk("langkah"), q, .12, ("Barista datang membawa kopi", "Langkah di lantai kayu") if i == 0 else None, .3 - .12 * i)
put(X, cl(1250, 13), V.T_TARUH, .34, ("Cangkir Americano diletakkan di meja", "Denting cangkir dan alas"), -.2); put(X, mk("kain"), V.T_TARUH + .45, .06, ("Genesis mengangguk terima kasih", "Gesekan kain jas"), -.3)
put(X, mk("whoosh"), md - .2, .10); tk = w("G", 1, "tapi"); put(X, clunk(), tk - .1, .15, ("Lampu rumah padam", "Sakelar lampu"))
r3 = np.random.default_rng(8)
for q in range(46): put(X, norm(bp(nz(.07), 1800, 6500) * np.hanning(int(.07 * SR))[:len(nz(.07))], .3), tk + .1 + r3.uniform(0, L1("G", 1) - tk + .5), .12 * r3.uniform(.4, 1), ("Lembar kalender beterbangan, rumah dibongkar mundur", "Kertas berkibar") if q == 0 else None, r3.uniform(-.8, .8))
for q in (.9, 1.5, 2.1, 2.7): put(X, mk("palu"), tk + q, .05)
put(X, mk("sub"), bl, .20, ("Mobil di panggung gelap", "Dentum sub rendah")); put(X, mk("whoosh"), w("G", 2, "berapa") - .2, .12, ("Kamera memutar ke balik mobil", "Whoosh panjang"), -.3)
def jam(): return norm(modes((1900, 3100, 5200), (120, 160, 220), (1, .5, .3), .05), .4)
for q in np.arange(w("G", 2, "pengorbanan") - .3, sh("balik")[1] - .1, .5): put(X, jam(), q, .22, ("Jam alarm, sepatu kerja, dan tumpukan tagihan terlihat", "Detak jam alarm") if q < w("G", 2, "pengorbanan") else None, .1)
put(X, mk("sub"), pm, .16, ("Orang sukses di podium", "Dentum sub rendah")); put(X, mk("cincin"), pm + .3, .10); put(X, mk("whoosh"), w("G", 3, "pernah") - .3, .16, ("Berubah menjadi dirinya saat masih pemula", "Whoosh waktu mundur"))
put(X, mk("napas"), L0("R", 0) - .45, .10, ("Riki mengeluh", "Helaan napas"), .3); put(X, mk("whoosh"), l2 - .15, .10); put(X, mk("whoosh"), s2 + .2, .10, ("Kamera maju: garis start lain jauh di depan", "Whoosh"))
for q in range(4): put(X, clunk(), ks + .02 + .13 * q, .36 - .04 * q, ("Lampu stadion padam satu per satu, lintasan kosong", "Sakelar lampu besar bergema") if q == 0 else None, (-.5, .5, -.3, .3)[q])
put(X, mk("kain"), L0("R", 1) - .4, .07, ("Riki menghindari tatapan", "Gerak kain"), .3)
for q in (.95, 2.05, 3.05): put(X, norm(bp(nz(.28), 700, 3200) * np.sin(np.pi * T(.28) / .28) ** 2, .3), pv + .1 + q, .22, ("Menggulir linimasa: rumah, mobil, pernikahan orang lain", "Gesekan jari di layar") if q < 1 else None); put(X, tap(), pv + .1 + q, .08)
put(X, mk("notif"), pv + .45, .08); s0 = sr + .15; put(X, cl(1500, 24), s0 + .15, .07, ("Genesis mengangkat cangkir", "Cangkir lepas dari alas"), -.3)
def sruput(): q = T(.42); return norm(bp(nz(.42), 1500, 5200) * np.sin(np.pi * q / .42) ** 1.5 * (.6 + .4 * np.sin(2 * np.pi * 34 * q)), .3)
put(X, sruput(), s0 + 1.05, .16, ("Genesis menyeruput kopi", "Seruput pelan"), -.3); put(X, cl(1250, 13), s0 + 2.55, .15, ("Cangkir kembali ke meja", "Denting cangkir"), -.25)
put(X, mk("kayu"), L0("R", 2) - .3, .07, ("Riki tersentak", "Kursi berderit"), .3)
for q, x in enumerate(("penghasilan", "kemampuan", "tabungan", "rencana", "target")): put(X, clunk(), w("G", 7, x) - .01, .30 + .02 * q, (f"Kotak kosong ke-{q + 1} menyala", "Sakelar lampu bergema")); put(X, mk("sub"), w("G", 7, x), .10 + .03 * q)
# roda: derit berkala & langkah terkunci ke putaran yang sama dengan gambar
m0 = w("G", 8, "mengulang"); om = np.vectorize(lambda q: 1.15 + 1.5 * V.ez(V.clamp((q - m0) / 1.1))); ts = np.arange(rd, sh("roda")[1], .01); th = np.cumsum(om(ts)) * .01; k = 0
for x in np.arange(np.ceil(th[0] * 2), th[-1] * 2): tq = ts[np.searchsorted(th, x / 2)]; put(X, tapak() + 0, tq, .30, ("Riki berlari di dalam roda", "Langkah di bilah logam, makin cepat") if k == 0 else None, (-.1, .1)[k % 2]); put(X, norm(modes((620, 1180, 2350), (30, 45, 70), (1, .5, .3), .14), .3), tq, .11); k += 1
for x in np.arange(1, th[-1] / (np.pi / 2)): tq = ts[np.searchsorted(th, x * np.pi / 2)]; q_ = T(.5); put(X, norm(bp(nz(.5), 260, 800) * (.5 + .5 * np.sin(2 * np.pi * 22 * q_)) * np.sin(np.pi * q_ / .5), .3), tq, .22, ("Roda berputar tanpa akhir", "Derit logam") if x == 1 else None)
put(X, mk("boom"), sh("roda")[1] - .02, .20, ("Roda berhenti, kembali ke wajah Riki", "Hentakan lalu hening")); put(X, mk("napas"), V.END + 1.7, .09, ("Riki terdiam", "Tarikan napas pelan"), .2); put(X, cl(1300, 15), V.END + 2.6, .05, ("Kafe terus hidup", "Cangkir diletakkan, jauh"), .6); put(X, mk("boom"), V.KARTU, .22, ("Gambar menggelap, BERSAMBUNG", "Boom sinematik"))
mus = np.interp(t, [0, .3, sh("lari")[1], sh("kopi")[0] + .3, L0("G", 0) - .4, L0("G", 0), sh("pemula")[0], sh("lari2")[0], sh("kosong")[0] - .1, sh("kosong")[0] + .1, L0("R", 1), sh("sruput")[0], L0("G", 6), sh("cek")[0], sh("roda")[0], L1("G", 8) - 1, L1("G", 8), V.END + .8, V.END + 1.2, V.KARTU, V.TAIL - .8, V.TAIL], [1.2, 1.8, 1.8, 1.7, 1.9, 1.2, 1.4, 1.3, 1.2, 0, .9, 1.7, 1.2, 1.3, 1.1, 1.2, 1.5, 1.5, 1.6, 2.2, 1.5, 0]); fade = np.interp(t, [0, .4, V.TAIL - .7, V.TAIL], [0, 1, 1, 0]); M = midi()
mix = D + (M * (mus * duck)[:, None] + A * 1.5 * (.5 + .5 * duck[:, None]) + X * (.45 + .55 * duck[:, None])) * fade[:, None]; db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("dialog", db(D), "musik", db(M * (mus * duck)[:, None]), "amb", db(A * 1.5), "sfx", db(X), "puncak", round(np.abs(mix).max(), 2)); sf.write("build/mix3.wav", (mix * min(1, .9 / np.abs(mix).max())).astype(np.float32), SR, subtype="FLOAT")

fm = lambda x: f"{int(x // 60):02d}:{x % 60:05.2f}"; B = [q[1] for q in V.SHOTS] + [V.TAIL]
NM = dict(start="Garis start", lari="Riki berlari", kopi="Kopi datang", cg2="Genesis dekat", mundur="Rumah mundur", balik="Balik mobil", pemula="Podium", cr2="Riki", lari2="Riki berlari", start2="Garis start lain", kosong="Lintasan kosong", ots_g="Genesis lewat bahu Riki", pov="Linimasa ponsel", sruput="Genesis minum", cek="Lima pertanyaan", roda="Roda", tutup="Riki merenung"); AM = dict(start="Stadion malam", lari="Sorak stadion", lari2="Sorak stadion", start2="Sorak memudar", kosong="Hening, angin rendah", mundur="Ruang kosong", balik="Ruang kosong", pemula="Ruang kosong", cek="Ruang kosong", roda="Ruang kosong")
o = ["# AUDIO CUE SHEET - UMUR 20-AN, EPISODE 3", "", "TIMESTAMP | VISUAL ACTION | SOUND EFFECT | AMBIENCE", "---|---|---|---"]
for k, (nm, a0) in enumerate(V.SHOTS):
    for q in sorted(z for z in CUE if a0 - .3 <= z[0] < B[k + 1] - .3): o.append(f"{fm(max(0, q[0]))} | [{NM[nm]}] {q[1]} | {q[2]} | {AM.get(nm, 'Kafe: percakapan samar, hujan di kaca')}")
open("build/cue3.md", "w").write("\n".join(o) + "\n"); f = fade[:, None]; Mx = M * (mus * duck)[:, None] * f; Ax = A * 1.5 * (.5 + .5 * duck[:, None]) * f; Xx = X * (.45 + .55 * duck[:, None]) * f; r_ = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-7)
print("dialog minus latar (dB)", " ".join(f"{sp}{i}:{r_(D, x, y) - r_(Mx + Ax + Xx, x, y):.0f}" for (sp, i), (x, y) in V.LN.items()))
for k, (nm, a0) in enumerate(V.SHOTS): print(f"{nm}:{r_(mix, a0, B[k + 1]):.0f}/m{r_(Mx, a0, B[k + 1]):.0f}/a{r_(Ax, a0, B[k + 1]):.0f}/x{r_(Xx, a0, B[k + 1]):.0f}", end="  ")
