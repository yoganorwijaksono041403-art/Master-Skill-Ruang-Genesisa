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
mg = np.maximum.reduce([box(*sh("garis")), box(*sh("tuntut")), box(*sh("fondasi")), box(*sh("jadi")), box(*sh("ortu"))]); mon = np.maximum.reduce([box(sh("m_kantor")[0], sh("m_relasi")[1])]); out_ = box(-1, sh("kasir")[0], .25); kafe = np.clip(1 - mg - mon - out_, 0, 1)
n = np.random.default_rng(5); wn = lambda: n.standard_normal(N); st2 = lambda f: np.stack([f(), f()], 1)
# --- suasana per lokasi
rain = st2(lambda: lp(wn(), 1500) * .5 + bp(wn(), 2200, 7000) * .05); hujan_luar = st2(lambda: bp(wn(), 900, 6500) * .06 + lp(wn(), 700) * .12)
def tetes(k, f0, f1, g):                                                # tetes di kanopi / jendela
    y = np.zeros((N, 2)); r = np.random.default_rng(9)
    for _ in range(int(TT * k)): c = r.uniform(f0, f1); q = T(.05); p = r.uniform(.2, .8); i0 = int(r.uniform(0, TT - .1) * SR); z = np.sin(2 * np.pi * c * q) * np.exp(-q * 160) * r.uniform(.2, 1) * g; m_ = min(len(z), N - i0); y[i0:i0 + m_] += z[:m_, None] * [1 - p, p]
    return y
mur = np.stack([sum(bp(wn(), f, f * 1.45) * np.clip(lp(np.abs(wn()), 3.5) * 1.1, 0, 2) for f in (260, 420, 700, 1050)) for _ in (0, 1)], 1); e_ = lambda x: x[:, None]
A = rain * .030 * e_(kafe) + mur * .060 * e_(kafe) + e_(lp(wn(), 120)) * .05 * e_(kafe) + tetes(9, 700, 1600, .010) * e_(kafe)
A += hujan_luar * .55 * e_(out_) + tetes(38, 900, 3200, .035) * e_(out_) + st2(lambda: lp(wn(), 260)) * .10 * e_(out_)            # jalan: hujan + deru kota
A += e_(mg * lp(wn(), 220)) * .06 + st2(lambda: bp(wn(), 300, 900)) * .006 * e_(mg)                                              # ruang metafora: angin rendah
kn, bc, rl, ot = (box(*sh(q), .15) for q in ("m_kantor", "m_baca", "m_relasi", "ortu"))
A += e_(np.sin(2 * np.pi * 120 * t) * .010 + bp(wn(), 180, 800) * .030) * e_(kn) + st2(lambda: lp(wn(), 180)) * .06 * e_(bc)                 # AC kantor / kamar hening
def burung(a, b, g, f=3400, k=2.2):
    y = np.zeros((N, 2)); r = np.random.default_rng(3); q0 = a
    while q0 < b - .3:
        p = r.uniform(.15, .85)
        for m_ in range(r.integers(2, 5)): q = T(.07); z = np.sin(2 * np.pi * (f + r.uniform(-500, 700) + 900 * np.sin(q * 60)) * q) * np.sin(np.pi * q / .07) * g; i0 = int((q0 + m_ * .11) * SR); y[i0:i0 + len(z)] += z[:, None] * [1 - p, p]
        q0 += r.uniform(.4, 1.6) / k * 2
    return y
angin = st2(lambda: bp(wn(), 250, 1400) * (1 + .5 * np.sin(2 * np.pi * .3 * t))); A += angin * .020 * e_(rl) + burung(*sh("m_relasi"), .030)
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
k0 = sh("kasir")[0]
X += kendaraan(-3.8 + t * 5.2, 3.2, (1.4, 1), 1.0, 82, 3.2) * e_(np.interp(t, [0, .3, 4.2, 5.2], [0, 1, 1, 0]) * out_) * .55; CUE.append((.4, "Mobil 3D melintas dekat kamera, kiri ke kanan", "Mesin + ban di aspal basah: mendekat, lewat, menjauh; stereo mengikuti posisi mobil", .55))
jln = 0
for i, (y0, v) in enumerate(((7.4, 3.1), (8.3, -2.6), (7.7, 2.4), (8.6, -3.4))):    # mobil yang lampunya tampak di jendela kafe
    of = (.4, 2.2, 4.6, 6.8)[i]; x = -9 + ((t + of) * abs(v)) % 18; ed = np.clip((9 - np.abs(x)) / 1.5, 0, 1); x = x if v > 0 else -x; jln = jln + kendaraan(x, y0 - 1.0, (-.6, .8), 1, 70 + 7 * i, 6.5) * ed[:, None]
X += np.stack([lp(jln[:, k], 480) for k in (0, 1)], 1) * .055 * e_(kafe); CUE.append((k0, "Lampu mobil melintas di balik jendela kafe (berulang)", "Mesin mobil teredam kaca (low-pass 480 Hz), arah stereo sesuai arah lampu", .055))
for i, q in enumerate([z for z in V.J_LUAR.tapak() if .1 < z < k0 - .1]): put(X, mk("langkahbasah"), q, .13, ("Genesis berjalan di trotoar basah", "Langkah sepatu di trotoar basah, tepat saat tapak menyentuh lantai") if i == 0 else None, -.6 + q / k0)
put(X, mk("pintu"), k0 - .22, .13, ("Genesis masuk kafe (dari luar bingkai)", "Pintu dibuka, hujan luar langsung teredam"), -.5); put(X, bell(), k0 + .05, .15, ("Pintu kafe terbuka", "Lonceng pintu"), -.5)
for i, q in enumerate([z for z in V.J_KAS.tapak() if z > k0]): put(X, mk("langkah"), q, .15, ("Genesis menuju kasir", "Langkah di lantai kayu, tepat saat tapak menyentuh lantai") if i == 0 else None, -.4 + .1 * i)
put(X, hiss(1.4), k0 + .55, .13, ("Uap dari mesin kopi", "Desis steam mesin espresso"), .4); put(X, tuang(), L1("G", 0) + .1, .12, ("Barista di balik mesin", "Kopi dituang"), .35); put(X, mk("kain"), w("G", 0, "langsung") - .3, .07, ("Tangan Genesis maju membayar", "Gesekan kain jas")); put(X, tap(), ST["edc"][0][0] + .62, .12, ("Ponsel menyentuh mesin EDC", "Sentuhan ringan")); put(X, beep(), ST["edc"][0][0] + .72, .15, ("Pembayaran", "Bunyi mesin pembayaran"), .2); put(X, cl(1700, 20), L1("G", 0) + .35, .11, ("Barista menyiapkan cangkir", "Cangkir beradu"), .35)
rh = sh("riki_hp"); put(X, mk("napas"), V.T_HP + .35, .16, ("Riki menghela napas menatap ponsel", "Helaan napas"), .2); pv = sh("pov"); put(X, tap(), pv[0] + .45, .10, ("Jari di layar ponsel", "Ketukan jari di layar")); put(X, mk("notif"), pv[0] + 1.05, .16, ("Iklan rumah muncul di layar", "Notifikasi ponsel")); r1 = L1("R", 0) + .05; put(X, mk("kayu"), r1, .12, ("Riki menaruh ponsel di meja", "Ponsel diletakkan di meja kayu"), .2)
lb = sh("lebar")[0]; put(X, geser(), lb + .05, .22, ("Genesis menarik kursi", "Kursi bergeser di lantai kayu"), -.4); put(X, mk("kain"), lb + .45, .13, ("Genesis duduk", "Gerak kain jas, kursi menahan beban"), -.4); put(X, mk("kayu"), lb + .95, .10, None, -.4)
put(X, cl(1420, 17), L1("R", 1) + .1, .07, ("Aktivitas pengunjung", "Cangkir pengunjung, jauh"), .7); put(X, hiss(), L1("R", 2) + .05, .035, ("Aktivitas bar", "Desis mesin kopi, jauh"), .5); put(X, mk("kain"), w("R", 4, "tuntutan") - .45, .07, ("Riki mengangkat tangan menjelaskan", "Gesekan lengan baju"), .3)
A0, B0 = sh("garis"); put(X, mk("whoosh"), A0 - .28, .20, ("Masuk ke garis waktu usia", "Whoosh transisi")); put(X, mk("sub"), A0, .40, ("Garis waktu 20 ke 40 terbuka", "Dentum sub rendah"))
for k in range(4): put(X, mk("langkahberat"), A0 + .25 + .62 * k, .10 * (1 - .18 * k), ("Riki kecil berjalan di garis waktu", "Langkah bergema, menjauh saat kamera menyusul") if k == 0 else None)
for k in range(4): put(X, mk("palu"), A0 + .75 + .72 * k, .045, ("Rumah tumbuh dari fondasi", "Ketukan palu pembangunan, jauh") if k == 0 else None, .5)
for k, q in enumerate(("sukses", "rumah", "kendaraan", "penghasilan", "mapan")): put(X, clunk(), w("R", 5, q) - .01, .24 + .03 * k, (("Lampu piala menyala", "Lampu rumah menyala", "Lampu mobil menyala", "Lampu tumpukan uang menyala", "Lampu cincin menyala")[k], "Sakelar lampu panggung bergema"), (-.4, .4, -.35, .35, 0)[k]); put(X, mk("sub"), w("R", 5, q), .14 + .05 * k)
put(X, mk("koin"), w("R", 5, "penghasilan") + .15, .10, ("Tumpukan uang terlihat", "Denting koin"), .35); put(X, mk("cincin"), w("R", 5, "mapan") + .12, .14, ("Cincin di puncak tangga", "Denting cincin panjang"))
km, bm, rm = sh("m_kantor"), sh("m_baca"), sh("m_relasi"); put(X, mk("ketik"), km[0] + .25, .42, ("Kantor siang, karyawan bekerja", "Keyboard"), -.5); put(X, mk("ketik"), km[0] + 1.6, .30, None, -.5); put(X, mk("ketik"), bm[0] + .15, .40, ("Riki belajar di laptop malam hari", "Ketikan laptop")); put(X, mk("kain"), rm[0] + .25, .24, ("Riki berjabat tangan dengan relasi", "Gesekan kain, jabat tangan"))
put(X, mk("detak"), L0("R", 7) + 1.2, .0); put(X, mk("sub"), sh("fondasi")[0], .24, ("Riki di depan fondasi, usia 20", "Dentum sub rendah")); put(X, mk("whoosh"), sh("jadi")[0] - .25, .13, ("Loncat ke rumah usia 40", "Whoosh transisi")); put(X, mk("sub"), sh("jadi")[0], .30)
put(X, mk("napas"), w("R", 9, "sementara") - .35, .08, ("Riki menunduk", "Tarikan napas pelan"), .2); put(X, mk("boom"), V.END + 1.5, .22, ("Gambar menggelap, BERSAMBUNG", "Boom sinematik")); put(X, car0 := cl(1300, 15), V.END + .55, .06, ("Kafe terus hidup di sekitar mereka", "Cangkir diletakkan, jauh"), .6)
mus = np.interp(t, [0, 1.2, L0("G", 0) - .5, L0("G", 0), V.END - .2, V.END + 1.2, V.TAIL - .8, V.TAIL], [.0, 1.9, 1.9, 1.3, 1.3, 1.8, 1.4, 0]); fade = np.interp(t, [0, .4, V.TAIL - .7, V.TAIL], [0, 1, 1, 0]); M = midi(); mus = mus * np.interp(t, [B_ + 1.4, B_ + 3.6, V.END, V.END + .8], [1, 2.4, 2.4, 1.6])
mix = D + (M * (mus * duck)[:, None] + A * 1.5 * (.5 + .5 * duck[:, None]) + X * (.45 + .55 * duck[:, None])) * fade[:, None]; db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("dialog", db(D), "musik", db(M * (mus * duck)[:, None]), "amb", db(A * 1.5), "sfx", db(X), "puncak", round(np.abs(mix).max(), 2)); sf.write("build/mix1.wav", (mix * min(1, .9 / np.abs(mix).max())).astype(np.float32), SR, subtype="FLOAT")

# --- cue sheet
fm = lambda x: f"{int(x // 60):02d}:{x % 60:05.2f}"; B = [q[1] for q in V.SHOTS] + [V.TAIL]
AM = dict(luar="Hujan di jalan + deru kota", m_kantor="AC dan dengung lampu kantor", m_baca="Kamar malam, hening", m_relasi="Angin dan burung taman", ortu="Angin rendah, ruang kosong", garis="Angin rendah, ruang kosong", tuntut="Angin rendah, ruang kosong", fondasi="Angin rendah, ruang kosong", jadi="Angin rendah, ruang kosong"); NM = dict(luar="Jalan depan kafe", kasir="Kasir", edc="Sisipan: mesin EDC", riki_hp="Riki sendirian", pov="POV ponsel", lebar="Kafe, wide", cg2="Close-up Genesis", low="Sudut rendah Genesis", ots_r="Lewat bahu Genesis", ots_g="Lewat bahu Riki", cr2="Close-up Riki", dua="Two-shot", cu_gen="Medium Genesis", cu_riki="Medium Riki", garis="Garis waktu 20-40", tuntut="Tangga tuntutan", m_kantor="Montase: kantor", m_baca="Montase: belajar", m_relasi="Montase: relasi", ortu="Orang tua di titik usia 40", fondasi="Fondasi usia 20", jadi="Rumah usia 40", tutup="Close-up akhir")
o = ["# AUDIO CUE SHEET - UMUR 20-AN, EPISODE 1", "", "TIMESTAMP | VISUAL ACTION | SOUND EFFECT | AMBIENCE | MUSIC | MIXING NOTES", "---|---|---|---|---|---"]
for k, (nm, a0) in enumerate(V.SHOTS):
    b0 = B[k + 1]; mu = "Jazz: Rhodes, bas, ride" if a0 < A_ - .6 else ("Strings gelap + kontrabas" if a0 < B_ - .1 else ("Piano" if a0 < C_ - .1 else "Piano + strings, emosional")); dlg = any(a0 < y and x < b0 for x, y in V.LN.values()); c = sorted(q for q in CUE if a0 - .3 <= q[0] < b0 - .3) or [(a0, NM[nm], "-", 0)]
    for q in c: o.append(f"{fm(max(0, q[0]))} | [{NM[nm]}] {q[1]} | {q[2]} | {AM.get(nm, 'Kafe: percakapan samar, hujan di kaca')} | {mu} | {'Musik dan suasana turun 60% saat dialog' if dlg else 'Tanpa dialog, suasana dan musik naik'}")
open("build/cue.md", "w").write("\n".join(o) + "\n"); print("cue", len(o) - 4)
f = fade[:, None]; Mx = M * (mus * duck)[:, None] * f; Ax = A * 1.5 * (.5 + .5 * duck[:, None]) * f; Xx = X * (.45 + .55 * duck[:, None]) * f; r_ = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-7)
print("kalimat: dialog minus latar (dB)", " ".join(f"{sp}{i}:{r_(D, x, y) - r_(Mx + Ax + Xx, x, y):.0f}" for (sp, i), (x, y) in V.LN.items()))
for q in (.3, .8, 1.3, 1.9, 2.8): print(f"mobil {q}s keras {r_(Xx, q - .15, q + .15):.0f} dB, kiri-kanan {r_(Xx[:, 0], q - .15, q + .15) - r_(Xx[:, 1], q - .15, q + .15):+.0f} dB")
for k, (nm, a0) in enumerate(V.SHOTS): print(f"{nm}:{r_(mix, a0, B[k + 1]):.0f}/m{r_(Mx, a0, B[k + 1]):.0f}/a{r_(Ax, a0, B[k + 1]):.0f}/x{r_(Xx, a0, B[k + 1]):.0f}", end="  ")
