"""Scene 2-5 'Bertahun-Tahun Bersamamu' (Scene 1: scene1.py). python adegan.py <2|3|4|5> rencana | uji <t,..> | render <a> <b> [langkah]
Waktu dialog dari suara/scene<n>.json bila sudah direkam, jika belum dari suku kata."""
import sys, re, json, math
from dataclasses import replace
from functools import lru_cache
import scene1 as Q
from scene1 import F, Pose, np, cv2, Image, ImageDraw, font, clamp, ez, P, FPS, gestur, jalur, suku, VIS, LT
NM = dict(Q.N, L="laras")
SC = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in "2345" else "2"
D2 = [("K", "Eh, Gen! Lihat itu!", 2.3, "s2_lebar", "terkejut_s"), ("R", "Hahaha! Nama lu sudah jadi merek!", 1.9, "s2_kiri", "senang"), ("G", "Bagus juga namanya.", .5, "s2_kanan", "tersenyum"), ("D", "Namanya sama, tinggal orangnya saja yang belum menyusul.", .45, "s2_kanan", "tersenyum"), ("K", "Betul. Ini sudah ada koleksinya. Lu kapan?", .4, "s2_kiri", "menyindir"), ("G", "Kalau soal itu, kalian lebih berpengalaman. Gue konsultasi dulu.", .5, "s2_gen", "santai"),
      ("R", "Jangan sama gue. Gue juga masih belajar.", .35, "s2_kiri", "tersenyum"), ("K", "Hahaha! Tadi gayanya paling semangat.", .35, "s2_lebar", "senang"), ("R", "Tapi serius, Gen. Kalau nanti nikah, lu mau konsep seperti apa?", 2.7, "s2_kiri", "tenang"), ("G", "Belum kepikiran.", .75, "s2_gen", "tenang"), ("K", "Jangan-jangan sudah punya konsep, cuma orangnya belum ada.", .4, "s2_kiri", "menyindir"), ("G", "Lu sendiri bagaimana? Konsepnya sudah ada?", .45, "s2_kanan", "tersenyum"), ("K", "Konsep sudah. Anggaran belum.", .5, "s2_kiri", "tenang"),
      ("D", "Sudah, ayo masuk. Nanti kita malah sibuk merencanakan pernikahan orang.", 1.7, "s2_kanan", "senang"), ("D", "Gen! Lu kenapa?", 5.4, "s2_lebar", "tenang"), ("G", "Kalian duluan aja. Gue nyusul.", 1.0, "s2_gen", "tenang"), ("R", "Oke. Kopi lu jangan sampai kami habiskan!", .5, "s2_lebar", "senang"), ("G", "Jangan berani-berani.", .45, "s2_gen", "tersenyum")]
D3 = [("N", q, g, "", "tenang") for q, g in (("Dulu, aku punya alasan besar untuk menjadi seseorang yang berhasil.", 11.5), ("Aku ingin sukses, punya banyak uang, dan mewujudkan semua impian yang pernah kita bayangkan bersama.", 1.0), ("Aku ingin memberikan kehidupan yang layak untuk wanita yang sangat kucintai.", 1.0), ("Karena itulah aku bekerja keras. Aku mengejar banyak hal, terlalu ambisius, bahkan terkadang sampai lupa pada diriku sendiri.", 1.2), ("Bertahun-tahun aku bersamamu.", 1.5),
      ("Namun, ternyata waktu selama itu pun tidak cukup jika hanya aku yang menginginkan kita tetap bersama.", 1.2), ("Aku pernah membayangkan pernikahan yang indah bersamamu.", 1.5), ("Sebuah rumah impianmu, keluarga kecil, dan masa depan yang kita bangun bersama.", .9), ("Tapi sekarang, kamu menjadi wanita terakhir yang pernah kucintai sedalam itu.", 1.5), ("Hanya saja, aku tidak lagi membayangkan siapa yang akan berdiri di sampingku nanti.", 1.2), ("Bahkan impian tentang pernikahan yang dahulu begitu kuinginkan...", 1.2), ("Kini sudah tidak ada lagi.", 1.3))]
D4 = [("R", "Gue sampai bingung. Pelanggan itu pesan makanan, tapi begitu datang malah bilang pesanannya salah.", 2.2, "s4_kiri", "bingung_s"), ("K", "Terus lu apakan?", .4, "s4_risky", "tenang"), ("R", "Ya gue tanyakan pesan apa. Dia malah buka foto makanan dari tempat lain!", .4, "s4_kiri", "terkejut_s"), ("K", "Hahaha! Itu bukan komplain, itu salah alamat!", .35, "s4_risky", "senang"), ("D", "Berarti pelanggan lu sedang mencari pengalaman kuliner lintas restoran.", .5, "s4_dimas", "tenang"), ("R", "Lu berdua jangan ikut-ikutan!", .3, "s4_dua", "skeptis"),
      ("K", "Sudahlah. Semua pekerjaan memang ada dramanya. Gue saja kemarin sudah sepakat soal harga mobil, pas ketemu orangnya malah nawar lagi.", 1.6, "s4_risky", "santai"), ("R", "Namanya juga jual beli. Kalau nggak ditawar, bukan pelanggan namanya.", .4, "s4_kiri", "tersenyum"), ("K", "Kalau tawarannya masuk akal, gue terima. Ini malah minta harga teman, padahal baru kenal!", .4, "s4_risky", "skeptis"), ("D", "Setidaknya kalian masih berurusan dengan manusia. Gue kemarin seharian berhadapan dengan sistem yang error.", .9, "s4_dimas", "tenang"), ("R", "Terus siapa yang lu marahi?", .45, "s4_dua", "tenang"), ("D", "Komputer.", .7, "s4_dimas", "tenang"), ("K", "Hahaha! Komputernya jawab apa?", .4, "s4_risky", "senang"), ("D", "Dia diam. Sama seperti gue setelah sadar masalahnya ternyata salah sendiri.", .6, "s4_dimas", "tersenyum"),
      ("G", "Wah, ramai sekali. Gue ditinggal rapat lagi?", 2.7, "s4_lebar", "tersenyum"), ("R", "Nah, ini dia. Kita baru saja membahas masalah pekerjaan.", .4, "s4_kiri", "senang"), ("G", "Bagus. Berarti gue datang di waktu yang tepat untuk tidak ikut pusing.", .45, "s4_lebar", "tersenyum"), ("K", "Lu pesan apa?", .4, "s4_risky", "tenang"), ("G", "Americano, nggak pakai gula.", .45, "g_berdiri", "tenang"), ("K", "Sudah tahu. Dari dulu pesanannya itu terus.", .35, "s4_risky", "menyindir"), ("G", "Daripada pesan yang manis, nanti lu yang minta.", .4, "g_berdiri", "tersenyum"), ("R", "Hahaha! Sudah, duduk dulu. Ada cerita yang belum selesai.", .35, "s4_kiri", "senang"),
      ("G", "Oke. Gue dengarkan. Semoga kali ini ceritanya lebih menarik daripada rapat tadi.", 2.2, "s4_kanan", "tersenyum")]
D5 = [("R", "Pokoknya minggu depan kita kumpul lagi. Jangan ada yang menghilang.", 2.6, "s4_kiri", "yakin"), ("K", "Khususnya satu orang yang tadi datang paling terakhir.", .4, "s4_risky", "menyindir"), ("G", "Kalau gue telat lagi, kalian pesan duluan saja.", .5, "s4_kanan", "tersenyum"), ("D", "Masalahnya, kalau lu nggak ada, siapa yang kami jadikan bahan candaan?", .45, "s4_dimas", "tersenyum"), ("G", "Hahaha. Berarti selama ini gue punya peran penting.", .4, "s4_kanan", "senang"), ("R", "Sangat penting. Terutama untuk membayar kopi.", .35, "s4_kiri", "senang")] + [("N", q, g, "", "tenang") for q, g in (("Pada akhirnya, hidup tetap berjalan.", 3.0), ("Orang-orang datang dan pergi.", .9), ("Ada yang menjadi bagian dari cerita panjang, ada pula yang hanya menemani kita di beberapa babak.", 1.0), ("Dan mungkin, tidak semua hal yang pernah kita impikan harus berakhir seperti yang kita bayangkan.", 1.2), ("Aku masih punya banyak hal untuk diperjuangkan.", 1.2), ("Masih ada mimpi yang ingin kucapai.", .9), ("Hanya saja, kali ini aku tidak lagi membayangkan siapa yang akan berdiri di sampingku ketika semuanya berhasil.", 1.2))]
B = {"2": D2, "3": D3, "4": D4, "5": D5}[SC]
import character as CH
CH.EXPRESSIONS["terkejut_s"] = CH.X(CH.E(h=2.9, kind="round"), mouth="o"); CH.EXPRESSIONS["bingung_s"] = CH.X(CH.E(-1.1, 3.2, .0), mouth="flat"); CH.EXPRESSIONS["sendu"] = CH.X(CH.E(-1.0, 2.0, .3), mouth="flat"); CH.EXPRESSIONS["senyum_tipis"] = CH.X(CH.E(.4, 2.2, .1), mouth="smile")


def rencana():
    f = P / f"suara/scene{SC}.json"; J = json.load(open(f))["baris"] if f.exists() else None; t = 0; L = []
    for i, (s, tx, gap, pl, ex) in enumerate(B):
        t += gap; W_ = []; x = t; k = 1.30 if s == "N" else 1
        if J: W_ = [(w, t + a, t + b) for w, a, b in J[i]["kata"]]
        else:
            for w in tx.split(): d = (.055 + .152 * suku(w)) * k; W_.append((w, x, x + d)); x += d + (.42 if s == "N" else .30 if w[-1] in ".?!" else 0) * (w[-1] in ".?!,") + .012
        L.append(dict(s=s, t=tx, a=t, b=W_[-1][2], w=W_, pl=pl, ex=ex)); t = W_[-1][2]
    return L
L = rencana(); A = [q["a"] for q in L]; Z = [q["b"] for q in L]; W0 = lambda i, k=0: L[i]["w"][k][1]
def cari(i, kata): return next(w[1] for w in L[i]["w"] if w[0].lower().startswith(kata))
def normal(a, b):
    o = []
    for i in range(a, b):
        o.append((A[i] - .22, L[i]["pl"]))
        if Z[i] - A[i] > 5.6 and SC in "45":           # kalimat panjang: pindah sudut di jeda kata supaya tidak ada shot > 5 detik
            t = min((w[1] for w in L[i]["w"]), key=lambda x: abs(x - (A[i] + (Z[i] - A[i]) * .52))); o.append((t - .06, "s4_dua" if L[i]["pl"] != "s4_dua" else "s4_lebar"))
            if Z[i] - A[i] > 8.5: t2 = min((w[1] for w in L[i]["w"]), key=lambda x: abs(x - (A[i] + (Z[i] - A[i]) * .78))); o.append((t2 - .06, L[i]["pl"]))
    return o
if SC == "2":
    T_TAWA = Z[7] + .1; T_GAUN = Z[7] + 1.35; T_JL = Z[13] + .35; T_STOP = T_JL + 1.7; END = Z[17] + 5.2; SH = [(0, "s2_lebar"), (Z[0] + .25, "s2_papan")] + normal(1, 8) + [(T_GAUN, "s2_gaun")] + normal(8, 13) + [(Z[12] + .15, "s2_lebar")] + normal(13, 14) + [(T_JL - .1, "s2_lebar"), (T_STOP + .5, "s2_gen"), (A[14] - .35, "s2_lebar")] + normal(15, 16) + [(A[16] - .3, "s2_lebar")] + normal(17, 18) + [(Z[17] + .45, "s2_lebar"), (Z[17] + 2.5, "s2_gaun")]
elif SC == "3":
    END = Z[11] + 13.0; m = lambda i, f: A[i] + (Z[i] - A[i]) * f; BUANG = Z[11] + 3.6; PERGI = BUANG + 3.0
    SH = [(0, "s3_belakang"), (3.6, "s3_samping"), (9.6, "s2_gaun"), (A[0] - .5, "s3_kaca"), (A[1] - .4, "s3_samping"), (m(1, .5), "s3_detail"), (A[2] - .4, "s2_gaun"), (m(2, .55), "s3_kaca"), (A[3] - .4, "kerja"), (m(3, .42), "kerja2"), (m(3, .75), "s3_samping"), (A[4] - .5, "s3_kaca"), (A[5] - .4, "s3_belakang"), (m(5, .5), "s3_samping"), (A[6] - .5, "bayang"), (A[7] - .3, "rumah"), (m(7, .62), "bayang"), (A[8] - .5, "s3_samping"), (m(8, .55), "s3_detail"), (A[9] - .4, "bayang2"), (m(9, .6), "s3_belakang"), (A[10] - .4, "s2_gaun"), (A[11] - .5, "s3_samping"), (Z[11] + 1.8, "s3_belakang"), (PERGI + 2.3, "s2_gaun")]
elif SC == "4":
    T_DTG = Z[13] + .75; T_DUDUK = Z[21] + .25; END = Z[22] + 1.6; SH = [(0, "s4_lebar")] + normal(0, 6) + [(Z[5] + .15, "s4_lebar")] + normal(6, 14) + [(Z[13] + .15, "s4_lebar")] + normal(15, 22) + [(T_DUDUK - .15, "s4_dua")] + normal(22, 23) + [(Z[22] + .2, "s4_dua")]
else:
    END = Z[-1] + 6.2; SH = [(0, "s4_dua")] + normal(0, 6) + [(Z[5] + .3, "s4_dua"), (A[7] - .3, "s4_kanan"), (A[8] + 2.6, "s4_risky"), (A[9] - .4, "s4_kiri"), (A[9] + 3.6, "s4_dimas"), (A[10] - .4, "s4_kanan"), (A[11] + .2, "s4_dua"), (A[12] + 3.4, "s4_kanan")]
SH = [q for q in SH if q[0] < END]
TR = []
for q in L:
    if q["s"] == "N": continue
    for w, a, b in q["w"]:
        s = re.sub(r"[^a-z]", "", w.lower()).replace("ng", "9").replace("ny", "8"); vs = [(VIS[c], 1.7, 0) if c in VIS else ((.92, 0.), .95, 1) if c in "mbp" else ((.90, .10), .9, 0) if c in "vf" else ((.72, .30), .8, 0) if c in "wr" else ((.95, .20), .75, 0) for c in s]; tot = sum(v[1] for v in vs) or 1; x = a
        for sh, d, lip in vs: y = x + (b - a) * d / tot; TR.append((x, y, sh, lip, q["s"])); x = y
Q.TR[:] = TR; Q.L[:] = L; mulut = Q.mulut                # pakai mesin bibir & subtitel yang sama
def bicara(T): return next((i for i, q in enumerate(L) if q["a"] - .05 <= T <= q["b"] + .12 and q["s"] != "N"), None)
HAHA = [(q["s"], w[1], w[2] + .25) for q in L for w in q["w"] if w[0].lower().startswith("haha")]
TAWA = {"2": lambda: [(T_TAWA - .1, T_TAWA + 1.4, "RKDG"), (Z[12] - .1, A[13] + .3, "RKDG"), (Z[2], A[3], "R"), (Z[16] - .2, Z[16] + 1.6, "R")], "3": lambda: [], "4": lambda: [(Z[5] - .1, Z[5] + 1.5, "RKD"), (Z[8] - .1, Z[8] + .9, "DR"), (Z[13] - .1, Z[13] + 1.5, "RKD"), (Z[20] - .1, Z[20] + .8, "RKD"), (Z[22], END, "RKDG")], "5": lambda: [(0, 1.9, "RKD"), (.3, 1.9, "G"), (Z[5], A[7], "RKD"), (A[8], A[9], "RK"), (A[12], END, "RKD")]}[SC]()


def ekspresi(s, T):
    if any(q == s and a <= T <= b for q, a, b in HAHA): return "tertawa"
    i = bicara(T)
    if i is not None and L[i]["s"] == s: return L[i]["ex"]
    if any(s in w and a <= T <= b for a, b, w in TAWA): return "tertawa" if s in "RK" and (T * .5 + "RK".find(s) * .37) % 1 < .45 else "senang"
    if SC == "3": return "senyum_tipis" if A[6] <= T <= A[7] else "sendu" if T > A[4] else "tenang"
    if SC == "2" and s == "G" and T > T_STOP + .9: return "sendu" if T < A[14] or T > Z[17] + .9 else "tenang"
    if SC == "5" and s == "G": return "tersenyum" if T > A[12] or T < Z[5] + 1 else "senyum_tipis"
    return dict(R="santai", K="santai", D="tenang", G="tenang")[s]
def kedip(T, sd): per = (3.4, 4.1, 3.7, 4.6)[sd]; b = (T + sd * 1.31) % per; return max(.05, abs(b - .08) / .08) if b < .16 else 1


# ------------------------------------------------------------------ Scene 2 & 3: berdiri di depan toko
P2 = dict(K=(3.75, -2.75), R=(4.72, -3.20), G=(5.85, -3.30), D=(6.95, -2.85))
def tokoh2(T, n):
    C = []
    for sd, s in enumerate("RKDG"):
        x, y = P2[s]; i = bicara(T); las = L[max([k for k, q in enumerate(L) if q["a"] <= T + .2201] or [0])]["s"]; fc = {"K": 1, "R": 1 if las in "GD" or T > A[8] - 3 else -1, "D": -1, "G": -1 if las in "RK" or T > T_STOP else 1}[s]
        lihat = s != "K" and Z[0] - .1 < T < A[1] - .1 or T_GAUN + .1 < T < A[8] - .1 and s in "RG"; tt = 1.9 + sd * .1
        c = dict(ch=NM[s], pos=(x, y), z=-.07, act="diam", t0=-3, seed=sd + 3, ex=Q.halus(ekspresi, s, T), prm=dict(energy=0))
        def post(p, t, s=s, sd=sd, fc=fc, lihat=lihat):
            ds = Pose(); hL, hR, ly, tilt = (-10, 1), (10, 1), 0, 0; prL = prR = None
            if s == "K": hR = gestur(T, [(A[0] - .1, .3, 2.6, .6, (20, -44)), (cari(4, "koleksinya") - .4, .4, .9, .5, (17, -26))], (7.5, -1)); ly = -.5 if A[0] < T < A[1] else 0
            if s == "R": hR = gestur(T, [(cari(8, "konsep") - .3, .4, 1.1, .5, (12.5, -17))], (10, 1))
            if s == "D": hL, prL = (-7.5, -14), "coffee"
            if s == "G": hL, hR = (-10, 1), (7.5, -1); ly = jalur(T, [(Z[13], 0), (T_STOP + .6, 0), (T_STOP + 1.4, .10), (999, .10)])[0]
            if lihat and s != "K": ly = -.55; tilt = -3 * fc
            return replace(p, view="three_quarter", facing=fc, eye_open=kedip(T, sd), mouth_open=0, mouth_shape=mulut(s, T), look=.12 * fc, look_y=ly, lean=0, head_tilt=tilt, hand_L=hL, hand_R=hR, prop_L=prL, prop_R=prR, leg_L=ds.leg_L, leg_R=ds.leg_R, foot_L=None, foot_R=None, root_dx=0, root_dy=0, shrug_L=.3 * math.sin(T * 1.3 + sd), shrug_R=.3 * math.sin(T * 1.3 + sd))
        c["post"] = post; jln = lambda p, t, s=s: replace(p, prop_L=None, prop_R="coffee" if s == "D" else None, mouth_open=0, mouth_shape=mulut(s, T), eye_open=kedip(T, sd))
        if T < tt: c.update(act="walk", t0=-1, prm=dict(direction=1, energy=.35), path=[(tt - 2.6, x - 2.6 * 1.05, y), (tt, x, y)], post=jln)
        if T > T_JL and s != "G":
            t0 = T_JL + dict(K=0, R=.25, D=.55)[s]; henti = (A[14] - .5, Z[16] + .5); v = 1.0; d = v * (min(T, henti[0]) - t0 + max(0, T - henti[1])) if T > t0 else 0; tj = dict(K=(1.2, -1.35), R=(1.75, -1.45), D=(2.6, -1.35))[s]; tx = max(tj[0] - 2.5, x - d); q = clamp((x - tx) / 1.5); yy = y + (tj[1] - y) * ez(q)
            if T > t0 and not henti[0] < T < henti[1]: c.update(act="walk", t0=t0 if T <= henti[0] else henti[1], prm=dict(direction=-1, energy=.35), pos=(tx, yy), post=lambda p, t, s=s: replace(p, prop_R=None, prop_L="coffee" if s == "D" else None, mouth_open=0, mouth_shape=None))
            elif T > t0: c.update(pos=(tx, yy)); f0 = c["post"]; c["post"] = lambda p, t, f0=f0: replace(f0(p, t), facing=1, look=.12)
        if s == "G" and T_JL + .5 < T < T_STOP: c.update(act="walk", t0=T_JL + .5, prm=dict(direction=-1, energy=.3), path=[(T_JL + .5, x, y), (T_STOP, x - .55, y + .05)], post=jln)
        elif s == "G" and T >= T_STOP: c["pos"] = (x - .55, y + .05)
        C.append(c)
    return C
G3 = (5.45, -2.55); NYALA = 7.0; YK, YR = 0.6, 0.4
def tokoh3(T, n):
    blk = n in ("s3_belakang",); x, y = G3; c = dict(ch=NM["G"], pos=(x, y), z=-.07, act="diam", t0=-3, seed=6, ex=Q.halus(ekspresi, "G", T), prm=dict(energy=0))
    isap = [(9.7, .8, 1.1, .9)] + [(A[i] - 1.3, .8, .9, .9) for i in (2, 5, 9)] + [(Z[4] + .2, .7, .7, .8)]
    def post(p, t):
        ds = Pose(); f = -1; api = 5.4 <= T <= 8.6; mulutx = (5.0, -32.0); saku = (7.5, -1); ro = T > 5.0 and T < BUANG
        hd = gestur(T, [(4.0, .55, .25, .4, (4, -13)), (4.9, .5, 3.4, .7, mulutx)] + [(a, u, h, d, mulutx) for a, u, h, d in isap], (8.5, -3)); hl = gestur(T, [(5.6, .5, 2.2, .6, (-13.8, -27.0))], (7.5, -1)); prop = "rokok" if ro else None
        # tangan kiri-layar = depan (menghadap kiri): memegang rokok; tangan lain: korek lalu masuk saku
        v = dict(view="back" if blk else "three_quarter", facing=1 if blk else f, eye_open=kedip(T, 3), mouth_open=0, mouth_shape=None, look=-.10, look_y=.05 if T < Z[11] else .35, lean=0, head_tilt=0, hand_L=(-hd[0], hd[1]), hand_R=hl if api else saku, prop_L=prop, prop_R="korek" if 6.1 <= T <= 7.9 else None, leg_L=ds.leg_L, leg_R=ds.leg_R, foot_L=None, foot_R=None, root_dx=0, root_dy=0, shrug_L=.35 * math.sin(T * 1.1), shrug_R=.35 * math.sin(T * 1.1))
        if blk: v.update(prop_L=None, prop_R=None)
        return replace(p, **v)
    c["post"] = post
    if T > BUANG:                       # mematikan rokok di tempat sampah (x 3.78) lalu masuk kafe
        a, b = BUANG, BUANG + 2.0; c.update(act="walk", t0=a, prm=dict(direction=-1, energy=.25), path=[(a, x, y), (b, 4.22, -1.30)], post=lambda p, t: replace(p, prop_L="rokok", mouth_open=0, mouth_shape=None))
        if T > b: c.update(act="diam", pos=(4.22, -1.30), path=None); c["post"] = lambda p, t: replace(p, view="three_quarter", facing=-1, look_y=.5, hand_L=gestur(T, [(b, .35, .5, .4, (-13, -12))], (-10, 1)), hand_R=(7.5, -1), prop_L="rokok" if T < b + .55 else None, mouth_open=0, mouth_shape=None, leg_L=Pose().leg_L, leg_R=Pose().leg_R, foot_L=None, foot_R=None, root_dx=0, root_dy=0)
        if T > b + 1.15: c.update(act="walk", t0=b + 1.15, prm=dict(direction=-1, energy=.3), path=[(b + 1.15, 4.22, -1.30), (b + 4.5, .7, -1.30)], post=lambda p, t: replace(p, mouth_open=0, mouth_shape=None))
    C = [c]
    if n in ("bayang", "bayang2", "rumah", "kerja", "kerja2"): return khusus3(T, n)
    return C
def khusus3(T, n):
    ds = Pose(); D = lambda p, **k: replace(p, eye_open=kedip(T, 3), mouth_open=0, mouth_shape=None, leg_L=ds.leg_L, leg_R=ds.leg_R, foot_L=None, foot_R=None, root_dx=0, root_dy=0, prop_L=None, prop_R=None, **k)
    if n in ("bayang", "bayang2"):      # pantulan angan-angan di kaca etalase
        return [dict(ch=NM["G"], pos=(5.70, -2.4), z=-.07, act="diam", t0=-3, seed=6, ex="senyum_tipis" if n == "bayang" else "sendu", prm=dict(energy=0), post=lambda p, t: D(p, view="three_quarter", facing=-1, hand_L=(-7, -9), hand_R=(7.5, -1), look=-.1, look_y=0, lean=0, head_tilt=0)), dict(ch="pengantin", pos=(5.10, -2.35), z=-.07, act="diam", t0=-3, seed=9, ex="tersenyum", hantu=1, prm=dict(energy=0), post=lambda p, t: D(p, view="three_quarter", facing=1, hand_L=(-6, -8), hand_R=(7, -9), look=.1, look_y=0, lean=0, head_tilt=0))]
    if n == "kerja":        # lembur sendirian: berjalan lelah melewati meja-meja kosong
        a = next(q[0] for q in SH if q[1] == "kerja"); return [dict(ch=NM["G"], pos=(0, 0), z=0, act="walk_tired", t0=a - 1, seed=6, ex="lelah", prm=dict(direction=1, energy=.3), path=[(a - .2, -1.5, YK), (a + 5.6, 1.1, YK)], post=lambda p, t: replace(p, prop_L=None, prop_R="briefcase", mouth_open=0, mouth_shape=None))]
    if n == "kerja2":       # berdiri menatap kota dari kantor
        return [dict(ch=NM["G"], pos=(.15, YK + 2.6), z=0, act="diam", t0=-3, seed=6, ex="lelah", prm=dict(energy=0), post=lambda p, t: D(p, view="back", facing=1, hand_L=(-7.5, -1), hand_R=(7.5, -1), look=0, look_y=0, lean=0, head_tilt=0))]
    a = next(q[0] for q in SH if q[1] == "rumah"); f = lambda ch, x, fc, ex, w=0: dict(ch=ch, pos=(x, YR), z=0, act="diam", t0=-3, seed=int(9 + x * 3), ex=ex, hantu=1, prm=dict(energy=0), post=lambda p, t: D(p, view="three_quarter", facing=fc, hand_L=(-10, 1), hand_R=(10, 1), look=.12 * fc, look_y=w, lean=0, head_tilt=0))
    return [f(NM["G"], -.62, 1, "tersenyum"), f("rg-partner-rumah", .62, -1, "tersenyum"), f("ll_bocah", .02, 1, "senang", -.2)]


# ------------------------------------------------------------------ Scene 4 & 5: duduk berempat
KURSI = dict(R=(-1.18, 1.46, 1), K=(-.88, 2.34, 1), D=(-.40, 2.34, -1), G=(.14, 1.50, -1)); MEJA = -19.5
def condong(s, T):          # badan maju pelan sebelum bicara dan kembali pelan sesudahnya
    hl = lambda u: (lambda c: c * c * (3 - 2 * c))(clamp(u)); return max([hl((T - q["a"] + .35) / .55) * hl((q["b"] + .60 - T) / .55) for q in L if q["s"] == s and q["a"] - .4 < T < q["b"] + .7] or [0])
def lirik(s, T, x, d, KUR):          # pandangan berpindah halus ke pembicara
    def tuju(t): i = bicara(t); q = L[i]["s"] if i is not None else None; return .5 * (1 if (KUR[q][0] - x) * d > 0 else -.4) if q and q != s else .5
    return sum(tuju(T + .06 - .035 * j) for j in range(8)) / 8
def tokoh4(T, n):
    C = []; ru = ez(clamp((T - T_DUDUK + 1.1) / .9)) if SC == "4" else 1          # sebelum Genesis duduk mereka renggang; Dimas & Risky bergeser memberi tempat
    KUR = {k: ({"D": -.24, "K": -.84}.get(k, v[0]) * (1 - ru) + v[0] * ru,) + v[1:] for k, v in KURSI.items()}
    for sd, s in enumerate("RKDG"):
        x, y, d = KUR[s]; duduk = s != "G" or SC == "5" or T > T_DUDUK - .17
        if s == "G" and SC == "4" and T < T_DTG: continue
        i = bicara(T); q = L[i]["s"] if i is not None else None
        if not duduk:
            c = dict(ch=NM[s], pos=(.72, 1.05), z=0, act="diam", t0=-3, seed=6, ex=Q.halus(ekspresi, s, T), prm=dict(energy=0)); ds = Pose()
            c["post"] = lambda p, t: replace(p, view="three_quarter", facing=-1, eye_open=kedip(T, 3), mouth_open=0, mouth_shape=mulut("G", T), look=-.12, look_y=.25, lean=0, head_tilt=0, hand_L=(-10, 1), hand_R=(7.5, -1), prop_L=None, prop_R=None, leg_L=ds.leg_L, leg_R=ds.leg_R, foot_L=None, foot_R=None, root_dx=0, root_dy=0)
            if T < T_DTG + 1.7: c.update(act="walk", t0=T_DTG, prm=dict(direction=-1, energy=.3), path=[(T_DTG, 2.5, .75), (T_DTG + 1.7, .72, 1.05)], post=lambda p, t: replace(p, mouth_open=0, mouth_shape=mulut("G", T)))
            C.append(c); continue
        def post(p, t, s=s, sd=sd, d=d):
            bas = dict(R=((5.5, -4.6), (13.5, MEJA)), K=((8, MEJA + 2), (12, MEJA + 1)), D=((8, MEJA + 2), (12, MEJA + 1)), G=((5.5, -4.6), (13.5, MEJA)))[s]; g = []
            if s == "R" and SC == "4": g = [(cari(0, "pelanggan") - .1, .4, 1.4, .6, (15, -27)), (cari(2, "foto") - .3, .4, 1.3, .6, (14, -29)), (cari(5, "jangan"), .3, .9, .5, (16, -26)), (cari(7, "ditawar") - .3, .4, .9, .5, (15, -25))]
            if s == "K" and SC == "4": g = [(cari(6, "harga") - .2, .4, 1.3, .6, (13, -27)), (cari(8, "harga") - .2, .4, 1.1, .6, (13, -26))]
            if s == "D" and SC == "4": g = [(cari(9, "sistem") - .3, .4, 1.0, .6, (13, -25))]
            if s == "R" and SC == "5": g = [(cari(0, "minggu") - .1, .4, 1.2, .6, (15, -27)), (A[8] + .4, .5, 1.6, .7, (15, -26)), (A[10] + .3, .5, 1.5, .7, (14, -27)), (A[12] + 1.2, .5, 1.6, .7, (15, -26))]
            h = gestur(T, g, bas[1]); ln = 3.2 + 1.6 * condong(s, T) + (7 * (1 - ez(clamp((T - T_DUDUK + .1) / .9))) if s == "G" and SC == "4" else 0); lk = lirik(s, T, x, d, KUR)
            hl, hr = bas[0], h
            if d < 0: hl, hr = (-h[0], h[1]), (-bas[0][0], bas[0][1])
            return replace(p, seat=None, fx=(), eye_open=kedip(T, sd), mouth_open=0, mouth_shape=mulut(s, T), look=lk * d, look_y=0, lean=ln * d, head_tilt=1.5 * d, hand_L=hl, hand_R=hr, bend_L=-d, bend_R=-d, arm_over=True, prop_L=None, prop_R=None, shrug_L=.22 * math.sin(T * 1.6 + sd), shrug_R=.22 * math.sin(T * 1.6 + sd))
        C.append(dict(ch=NM[s], pos=(x, y), act="duduk", t0=-20, prm=dict(direction=d, energy=0, secondary=False), post=post, vol=.95, seed=sd + 3, ex=Q.halus(ekspresi, s, T)))
    return C


L4 = dict(key=(1.42, 1.12, .84), amb=(.44, .41, .43), rim=(1.75, 1.22, .68), dir=(-.25, .75, .6), refl=.10); L3 = dict(key=(1.05, .86, .66), amb=(.30, .29, .32), rim=(1.7, 1.2, .72), dir=(-.2, .6, .4), refl=.16)
GS = .08; FOK = dict(s4_kiri="R", s4_kanan="G", s4_risky="K", s4_dimas="D", s2_gen="G"); PLT = dict(g_berdiri="s4_lebar", bayang="s3_kaca", bayang2="s3_kaca", kerja="kerja", kerja2="kerja", rumah="rumah")
DOL = dict(s2_gaun=.10, s3_detail=.12, s3_samping=.06, s3_kaca=.07, s3_belakang=.06, bayang=.08, bayang2=.05, kerja=.10, kerja2=.08, rumah=.12, s2_papan=.05)
def asap(im, T, pl, cam, nama=''):
    """asap rokok: untaian tipis yang naik & melebar"""
    if SC != "3": return
    isp = [(5.1, 8.8), (10.0, 11.5)] + [(A[i] - .75, A[i] + .15) for i in (2, 5, 9)] + [(Z[4] + .65, Z[4] + 1.5)]
    if any(p < T < q for p, q in isp) and nama == "s3_samping":     # batang rokok di bibir, di depan tangan
        q = F.world(pl, (G3[0], G3[1], 1.305)); mx, my, ms = cam.out(*q); p0 = (int((mx - .060 * ms) * 8), int(my * 8)); p1 = (int((mx - .222 * ms) * 8), int((my + .012 * ms) * 8)); w_ = max(2, int(ms * .013)); cv2.line(im, p0, p1, (.74, .71, .66), w_, cv2.LINE_AA, 3); pm = (int(p0[0] + (p1[0] - p0[0]) * .30), int(p0[1] + (p1[1] - p0[1]) * .30)); cv2.line(im, p0, pm, (.55, .33, .15), w_, cv2.LINE_AA, 3)
        if 6.35 < T < 7.6: kd = .8 + .2 * math.sin(T * 37); F.glow(im, p1[0] / 8 - ms * .012, p1[1] / 8 - ms * .006, ms * .045 * kd, (1, .62, .20), .75 * min(1, (T - 6.35) / .15, (7.6 - T) / .2))
        if T > 7.0: cv2.circle(im, p1, int(w_ * .62 * 8), (1.0, .36, .08), -1, cv2.LINE_AA, 3); F.glow(im, p1[0] / 8, p1[1] / 8, ms * .02, (1, .35, .1), .5 + .3 * math.sin(T * 3))
    if not 7.2 < T < BUANG + 2: return
    v = F.world(pl, (G3[0] - .30, G3[1] - .02, 1.12)); d = v[2] - cam.tz
    if d < .4: return
    x, y, s = cam.out(*v); lay = np.zeros((F.H // 2, F.W // 2), np.float32); r = np.random.default_rng(2).random((46, 3)); hemb = [Z[i] for i in ()] 
    for a, b, c in r: u = (T * .16 + a) % 1; xx = x + s * (.05 * math.sin(u * 7 + b * 6 + T * .6) * (.3 + u) + .10 * u * (b - .3)); yy = y - s * (.05 + .85 * u); cv2.circle(lay, (int(xx / 2), int(yy / 2)), max(1, int(s * (.008 + .05 * u) / 2)), float(.16 * math.sin(math.pi * min(1, u * 1.1)) ** 1.2), -1, cv2.LINE_AA)
    lay = np.clip(cv2.GaussianBlur(lay, (0, 0), s * .012 + 1), 0, .5); im += cv2.resize(lay, (F.W, F.H))[..., None] * np.array((.62, .60, .58), np.float32)
lama_ = lambda n: n in ("kerja", "kerja2", "rumah")
def kilau_gaun(im):
    """gaun sebagai pusat emosi: putih hangat, lipatan & renda terbaca, latar lebih dalam"""
    l = im.max(2, keepdims=True); t = .16 + .80 * (1 - np.exp(-np.clip(l - .16, 0, None) / .60)); im = im * np.where(l > .16, t / np.maximum(l, 1e-4), 1)
    for sg, k in ((F.W * .045, .55), (F.W * .007, .22)): im = im + (im - cv2.GaussianBlur(im, (0, 0), sg)) * k
    im = np.clip(im, 0, None); m = im.mean(2, keepdims=True); im = im + (im - m) * .12; return np.clip((im - .5) * 1.24 + .50, 0, None) * np.array((1.02, .995, .965), np.float32)
@lru_cache(maxsize=1)
def _sel(w, h): r = np.random.default_rng(11); return r.random((h, w)).astype(np.float32) * 6.283, (.5 + 1.6 * r.random((h, w))).astype(np.float32)
def kota(im, inv, T):
    """kota di balik jendela hidup: lampu berkelip pelan, lampu mobil melintas (di belakang kaca, tertutup tokoh & kusen)"""
    z = 1 / np.maximum(cv2.resize(inv, (F.W // 4, F.H // 4), interpolation=cv2.INTER_AREA), 1e-4); far = float(np.percentile(z, 99.5)); m = cv2.GaussianBlur((z > far * .90).astype(np.float32), (0, 0), 1.2)
    if m.mean() < .02: return
    ph, sp = _sel(14, 25); tw = cv2.resize(1 + .30 * np.sin(ph + T * sp), (F.W // 4, F.H // 4), interpolation=cv2.INTER_CUBIC); lay = np.zeros((F.H // 4, F.W // 4, 3), np.float32); ys = np.where(m.max(1) > .5)[0]; y0 = ys[0] + (ys[-1] - ys[0]) * .80; r = F.W // 4 * .020
    for i in range(6):
        v = (.050, -.038, .044, -.055, .033, -.047)[i]; x = ((i * .37 + T * v) % 1.3 - .15) * F.W // 4; c = (1, .93, .78) if v > 0 else (1, .30, .20)
        for dx in (-1, 1): cv2.circle(lay, (int((x + dx * r * 1.25) * 16), int((y0 + (i % 3) * r * 1.5) * 16)), int(r * 16), tuple(q * .30 for q in c), -1, cv2.LINE_AA, 4)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.3); M = cv2.resize(m, (F.W, F.H))[..., None]; hot = np.clip((im.max(2, keepdims=True) - .34) / .2, 0, 1); im *= 1 + (cv2.resize(tw, (F.W, F.H))[..., None] - 1) * M * hot; im += cv2.resize(lay, (F.W, F.H)) * M
CGK = ((-.86, 1.50, 0), (-.78, 1.86, 1), (-.40, 1.88, 2))
def uap(im, inv, T, pl, cam):
    """uap kopi tipis naik dari tiap cangkir"""
    lay = np.zeros((F.H // 2, F.W // 2), np.float32); zc = []
    for x, y, j in CGK:
        v = F.world(pl, (x, y, .90)); 
        if v[2] - cam.tz < .5: continue
        px, py, s = cam.out(*v); r = np.random.default_rng(j + 5).random((16, 3)); zc.append(v[2])
        for a, b, c in r: u = (T * .22 + a) % 1; xx = px + s * (.016 * math.sin(u * 6 + b * 6 + T * .9) * (.4 + u) + (b - .5) * .035); cv2.circle(lay, (int(xx * 8), int((py - s * .15 * u) * 8)), max(8, int(s * (.006 + .014 * u) * 8)), .20 * math.sin(math.pi * u) ** 1.3, -1, cv2.LINE_AA, 4)
    if not zc: return
    lay = np.clip(cv2.GaussianBlur(lay, (0, 0), F.W * .0035 + .5), 0, .34); lay = cv2.resize(lay, (F.W, F.H))[..., None]; im *= 1 - lay; im += lay * np.array((.80, .74, .68), np.float32)
def gambar(T, fi=0):
    k = max(i for i, q in enumerate(SH) if q[0] <= T + 1e-6); a, n = SH[k]; b = SH[k + 1][0] if k + 1 < len(SH) else END; u = clamp((T - a) / max(.1, b - a)); pn = PLT.get(n, n); pl = F.plate(pn); z0 = {"s4_lebar": 1.14, "s4_dua": 1.0, "g_berdiri": 1.85, "kerja": 1.85, "kerja2": 2.0, "rumah": 1.55}.get(n, 1.0)
    dz = DOL.get(n, .04); zm = z0 + dz * u
    j = sum(1 for q in SH[:k] if q[1] == n)          # sudut yang dipakai ulang: bingkai sedikit berbeda, tidak terasa mengulang
    if n in ("s4_kiri", "s4_risky", "s4_dimas", "s4_kanan", "s3_samping", "s2_kiri", "s2_kanan", "s2_gen", "s3_kaca"): zm += ((0, .05, .02, .07) if n in ("s2_kiri", "s2_kanan") else (0, .10, .045, .15))[j % 4]
    if n == "s4_lebar": zm += .06
    awal = SC == "4" and n == "s4_lebar" and b < T_DTG
    if awal: zm += .14
    if SC == "5" and n == "s4_dua" and T > Z[5]: zm = (1.13 - .13 * ez(u)) if T < A[8] else (1.0 + .10 * ez(u))       # kamera menjauh perlahan dari meja
    if SC == "3" and T > PERGI + 2.3: zm = 1.0 + .14 * u
    cam = F.Cam(pl[2], tz=0, zoom=zm, **(dict(sx=-.40, sy=.04) if n == "g_berdiri" else dict(sx=-.05) if n == "s4_dua" else dict(sx=.11) if awal else dict(sx=.05) if n in ("s4_dimas", "s3_samping") else dict(sx=-.065) if n == "s2_kiri" else dict(sx=.045) if n == "s2_kanan" else dict(sx=GS) if n == "s2_gen" and T > T_STOP else {})); im, inv = F.warp(pl, cam); im = im.copy(); C = tokoh2(T, n) if SC == "2" else tokoh3(T, n) if SC == "3" else tokoh4(T, n); fo = FOK.get(n); ll = LT if SC == "2" else L3 if SC == "3" else L4
    if n in ("s2_papan", "s2_gaun", "s3_detail"): C = []
    if n in ("s2_gaun", "s3_detail"): im = kilau_gaun(im)
    if pn.startswith("s4"): kota(im, inv, T)
    if lama_(n): ll = dict(ll, key=(1.75, 1.6, 1.42), amb=(.62, .62, .68), rim=(2.6, 2.3, 1.9))
    if SC == "3" and n == "s3_samping" and 6.2 < T < 7.9: g = .5 + .5 * math.sin(T * 31) * .3; ll = dict(ll, key=(1.9 + .5 * g, 1.25 + .3 * g, .62), dir=(-.75, -.1, .6))     # nyala korek menerangi wajah
    for c in sorted(C, key=lambda c: -c["pos"][1]):
        s = next((x for x, y in NM.items() if y == c["ch"]), "L")
        if fo and s != fo: c["focus"] = 5; c["dim"] = .74
        if c.get("hantu"):
            al = min(1, (T - a) / 1.4) * (1 - clamp((T - (b - 1.6)) / 1.4) if n == "bayang2" else 1) * .80; q = im.copy(); F.actor(q, inv, pl, cam, c, T, END, dict(ll, key=(1.2, 1.12, 1.0), amb=(.6, .58, .56)), 0); im = im * (1 - al) + q * al; continue
        F.actor(im, inv, pl, cam, c, T, END, ll, .6)
    asap(im, T, pl, cam, n); uap(im, inv, T, pl, cam) if pn.startswith("s4") else None; F.dust(im, T, 30, 5, (1, .84, .60), .4); lama = lama_(n); im = F.grade(im, T, sat=.62 if lama else 1.06, warm=.03 if lama else .012, con=1.05, fi=fi, ev=1.22 if pn.startswith("s4") else 1.3 if n.startswith("kerja") else 1); g = min(1, T / .7) * min(1, max(0, (END - T) / (2.2 if SC == "5" else .7)))
    if lama: g *= min(1, 1 if n == "kerja2" else (T - a) / .35, 1 if n == "kerja" else (b - T) / .35 + .02)
    if n == "s3_detail": m = np.clip((np.arange(F.H, dtype=np.float32) / F.H - .66) / .17, 0, 1); im = im * (1 - (m * m * (3 - 2 * m))[:, None, None] * np.array((.50, .56, .62), np.float32))          # gradasi tetap sepanjang shot: subtitel terbaca, tidak berkedip
    im = (np.clip(im * g, 0, 1) * 255).astype(np.uint8); im = Q.subtitel(im, T); p = Image.fromarray(im); d = ImageDraw.Draw(p, "RGBA"); d.text((F.W * .05, F.H * .045), "RUANG GENESIS", font=font("title", int(F.W * .028)), fill=(226, 190, 104, 165))
    if SC == "5" and T > Z[-1] + 2.9: e = ez(clamp((T - Z[-1] - 2.9) / 1.0)); al = int(255 * e); d.rectangle((0, 0, F.W, F.H), fill=(6, 5, 5, al)); d.text((F.W / 2, F.H * .47), "RUANG GENESIS", font=font("title", int(F.W * .085)), fill=(226, 184, 92, al), anchor="mm"); d.line((F.W * (.5 - .2 * e), F.H * .502, F.W * (.5 + .2 * e), F.H * .502), fill=(190, 150, 70, al), width=4)
    return np.asarray(p)
if __name__ == "__main__":
    m = sys.argv[2]
    if m == "rencana":
        for i, q in enumerate(L): print(i, f'{q["a"]:6.2f}-{q["b"]:6.2f}', q["s"], q["pl"], q["t"][:70])
        print("akhir", round(END, 2), [(round(b[0] - a[0], 1), a[1]) for a, b in zip(SH, SH[1:] + [(END, "")])])
    elif m == "uji":
        F.W, F.H = 1080, 1920; ts = [float(eval(t)) for t in sys.argv[3].split(",")]; I = [Image.fromarray(gambar(t)).resize((330, 587)) for t in ts]; c = Image.new("RGB", (330 * min(7, len(I)), 587 * ((len(I) + 6) // 7))); [c.paste(q, (330 * (i % 7), 587 * (i // 7))) for i, q in enumerate(I)]; c.save(P / f"hasil/_cek{SC}.png")
    elif m == "render":
        fd = P / f"hasil/s{SC}"; fd.mkdir(exist_ok=True)
        for k in range(int(sys.argv[3]), min(int(sys.argv[4]), int(END * FPS)), int(sys.argv[5]) if len(sys.argv) > 5 else 1):
            f = fd / f"{k:05d}.jpg"
            if not f.exists(): cv2.imwrite(str(f.with_name("_" + f.name)), gambar(k / FPS, k)[:, :, ::-1], [1, 95]); f.with_name("_" + f.name).rename(f)