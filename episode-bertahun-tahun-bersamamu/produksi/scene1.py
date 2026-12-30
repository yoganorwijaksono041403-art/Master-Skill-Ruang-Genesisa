"""Scene 1 — SATU ORANG YANG SELALU TERLAMBAT. python scene1.py uji <t,..> | render <a> <b> | rencana
Waktu dialog: suara/scene1.json bila rekaman sudah ada {"baris":[{"mulai","kata":[[teks,a,b],..]}]}, jika belum dihitung dari suku kata."""
import sys, re, json, math
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
import numpy as np, cv2
import film as F
from PIL import Image, ImageDraw
from animate import Pose
from common import font, clamp
P = Path(__file__).resolve().parent; FPS = 30; ez = F.ez
N = dict(R="sb_raka", K="sb_risky", D="sb_dimas", G="fg_genesis")
# (tokoh, teks, jeda sebelum, plate, ekspresi)
B = [("R", "Sudah gue chat tiga kali. Belum dibaca juga.", 2.9, "s1_raka", "lelah"), ("K", "Telepon saja. Siapa tahu dia lupa kalau punya teman.", .45, "s1_risky", "menyindir"), ("D", "Jangan begitu. Mungkin masih ada pekerjaan yang harus diselesaikan.", .5, "s1_dimas", "tenang"),
     ("R", "Dim, lu ini selalu membela dia. Kalau dia telat satu jam pun pasti lu punya alasan.", .45, "s1_trio", "skeptis"), ("D", "Ya memang begitu orangnya. Kalau sudah fokus, susah diganggu.", .45, "s1_dimas", "tersenyum"), ("K", "Makanya gue penasaran. Sebenarnya dia itu kerja atau lagi membangun kerajaan?", .5, "s1_risky", "menilai"),
     ("R", "Hahaha! Kerajaan apa? Yang jelas malam ini dia harus bayar kopi.", .35, "s1_raka", "tertawa"), ("K", "Nah, itu baru keputusan yang bijaksana.", .4, "trio_k", "senang"),
     ("R", "Nah! Tuh rajanya datang!", 3.35, "s1_raka", "terkejut_s"),
     ("G", "Wah, lengkap sekali. Lagi rapat penting?", 3.0, "s1_gen", "tersenyum"), ("K", "Iya. Rapat membahas orang yang susah diajak nongkrong.", .5, "s1_risky", "menyindir"), ("G", "Berarti rapatnya membahas gue?", .5, "s1_gen", "tenang"), ("R", "Betul. Dan hasil rapatnya, lu wajib traktir.", .4, "s1_empat", "senang"),
     ("G", "Hahaha. Baru datang sudah kena pajak.", .4, "s1_gen", "senang"), ("D", "Lu dari mana saja?", .6, "s1_dimas", "tenang"), ("G", "Ada sedikit urusan. Kalian sudah lama?", .6, "s1_empat", "tenang"), ("K", "Nggak lama. Cuma sempat ganti topik pembicaraan, pesan minum, dan hampir pulang.", .45, "s1_risky", "menyindir"),
     ("G", "Kalau begitu, lain kali gue datang lebih lama.", .55, "s1_gen", "tersenyum"), ("R", "Jangan! Maksud gue lebih cepat!", .25, "s1_raka", "terkejut_s"),
     ("D", "Sudah, ayo masuk. Dari tadi Raka paling semangat, katanya mau cerita sesuatu.", 1.7, "s1_dimas", "tersenyum"), ("K", "Benar. Katanya ada kejadian menarik di tempatnya.", .4, "s1_risky", "santai"), ("R", "Eh, jangan dibocorkan dulu. Ceritanya harus pakai suasana.", .3, "s1_raka", "yakin"), ("G", "Kalau begitu, gue pesan kopi dulu. Takut ceritanya sampai besok.", .5, "s1_gen", "tersenyum")]
from character import EXPRESSIONS as _EX, X as _X, E as _E
_EX["terkejut_s"] = _X(_E(h=2.9, kind="round"), mouth="o")
suku = lambda w: max(1, len(re.findall(r"ai\b|au\b|[aiueo]", w.lower())))
def rencana():
    f = P / "suara/scene1.json"; J = json.load(open(f))["baris"] if f.exists() else None; t = 0; L = []
    for i, (s, tx, gap, pl, ex) in enumerate(B):
        t += gap; W_ = []; x = t
        if J: W_ = [(w, t + a, t + b) for w, a, b in J[i]["kata"]]; x = W_[-1][2]
        else:
            for w in tx.split(): d = .055 + .152 * suku(w); W_.append((w, x, x + d)); x += d + (.30 if w[-1] in ".?!" else .16 if w[-1] == "," else .012)
            x = W_[-1][2]
        L.append(dict(s=s, t=tx, a=t, b=x, w=W_, pl=pl, ex=ex)); t = x
    return L
L = rencana(); A = [q["a"] for q in L]; Z = [q["b"] for q in L]; T_DAT = Z[7] + .30; T_PINTU = Z[8] + .35; T_TAWA = Z[18] + .15; T_JALAN = Z[22] + .75; END = T_JALAN + 2.9
# daftar shot: (mulai, plate)
SH = [(0, "s1_lebar")] + [(A[i] - (.22 if i else .5), L[i]["pl"]) for i in range(8)] + [(T_DAT, "datang"), (A[8] - .28, "s1_raka"), (T_PINTU, "turun")] + [(A[i] - .22, L[i]["pl"]) for i in range(9, 19)] + [(T_TAWA, "s1_empat")] + [(A[i] - .22, L[i]["pl"]) for i in range(19, 23)] + [(Z[22] + .25, "s1_empat")]
# ------------------------------------------------------------------ bibir per bunyi (viseme)
VIS = dict(a=(1.0, .92), i=(1.12, .30), e=(1.06, .52), o=(.70, .78), u=(.48, .46)); TR = []
for q in L:
    for w, a, b in q["w"]:
        s = re.sub(r"[^a-z]", "", w.lower()).replace("ng", "9").replace("ny", "8"); vs = [(VIS[c], 1.7, 0) if c in VIS else ((.92, 0.), .95, 1) if c in "mbp" else ((.90, .10), .9, 0) if c in "vf" else ((.72, .30), .8, 0) if c in "wr" else ((.95, .20), .75, 0) for c in s]; tot = sum(v[1] for v in vs) or 1; x = a
        for sh, d, lip in vs: y = x + (b - a) * d / tot; TR.append((x, y, sh, lip, q["s"])); x = y
def mulut(s, T):
    ws = [(math.exp(-(((x + y) / 2 - T) / max(.034, (y - x) * .55)) ** 2), sh, lip, x, y) for x, y, sh, lip, q in TR if q == s and x - .09 < T < y + .09]
    if not ws or not any(q["s"] == s and any(a - .03 <= T <= b + .04 for _, a, b in q["w"]) for q in L): return None
    for k, sh, lip, x, y in ws:
        if lip and x - .012 <= T <= y + .012: return (.95, 0.)
    n = sum(k for k, *_ in ws); return (sum(k * sh[0] for k, sh, *_ in ws) / n, sum(k * sh[1] for k, sh, *_ in ws) / n * (.70 if s == "G" else .86))
# ------------------------------------------------------------------ akting: tenang, gerak hanya bila beralasan
def bicara(T): return next((i for i, q in enumerate(L) if q["a"] - .05 <= T <= q["b"] + .12), None)
def jalur(T, K):   # interpolasi halus daftar (waktu, nilai...)
    if T <= K[0][0]: return K[0][1:]
    for p, q in zip(K, K[1:]):
        if T <= q[0]: u = ez((T - p[0]) / max(1e-3, q[0] - p[0])); return tuple(x + (y - x) * u for x, y in zip(p[1:], q[1:]))
    return K[-1][1:]
def gestur(T, daftar, dasar):
    """daftar: (mulai, naik, tahan, turun, nilai) -> campuran dasar & puncak"""
    v = np.array(dasar, float)
    for a, u, h, d, p in daftar:
        if a <= T <= a + u + h + d: k = ez((T - a) / u) if T < a + u else 1 if T < a + u + h else 1 - ez((T - a - u - h) / d); v = v + (np.array(p, float) - v) * k
    return tuple(v)
W0 = lambda i, k=0: L[i]["w"][k][1]
HAHA = [(q["s"], w[1], w[2] + .25) for q in L for w in q["w"] if w[0].lower().startswith("haha")]; TAWA = [(Z[5] + .3, Z[6] - 1.6, "RKD"), (Z[7] - .3, Z[7] + .5, "D"), (T_TAWA - .1, T_TAWA + 1.45, "RKDG"), (Z[12] - .2, A[13] + 1.0, "RKD"), (Z[16] - .5, Z[16] + .4, "RD"), (Z[22] - .4, T_JALAN + .5, "RKD"), (Z[22] + .1, T_JALAN + .3, "G")]
_RUN = {}
def _runut(fn, s, maju, lama):
    """urutan ekspresi tokoh [(waktu mulai, nama)]; keadaan yang lebih singkat dari transisi dilewati agar wajah tidak meloncat dua kali"""
    K = (fn.__module__, s)
    if K not in _RUN:
        n = int((L[-1]["b"] + 12) * 30); r = []
        for k in range(-30, n):
            e = fn(s, k / 30 + maju)
            if not r or r[-1][1] != e: r.append([k / 30, e])
        while True:
            i = next((i for i in range(1, len(r) - 1) if r[i + 1][0] - r[i][0] < lama + .05), None)
            if i is None: break
            r[i][1] = r[i + 1][1]; del r[i + 1]
            if r[i][1] == r[i - 1][1]: del r[i]
        _RUN[K] = r
    return _RUN[K]
def halus(fn, s, T, maju=.12, lama=.35):
    """ekspresi sebagai urutan waktu: wajah mulai berubah sedikit sebelum bicara dan berganti lewat kedip/morf"""
    r = _runut(fn, s, maju, lama); i = max((i for i, q in enumerate(r) if q[0] <= T + 1e-6), default=0)
    return [(-99, r[i - 1][1]), tuple(r[i])] if i and T - r[i][0] <= lama + .04 else r[i][1]
def ekspresi(s, T):
    if any(q == s and a <= T <= b for q, a, b in HAHA): return "tertawa"
    i = bicara(T)
    if i is not None and L[i]["s"] == s: e = L[i]["ex"]; return "senang" if e == "tertawa" else e
    if any(s in w and a <= T <= b for a, b, w in TAWA): return "tertawa" if s in "RK" and T_TAWA - .1 <= T <= T_TAWA + 1.1 else "senang"
    if s != "G" and T_DAT + .5 < T < A[8]: return "terkejut_s" if s == "R" and T > T_DAT + 1.6 else "tenang"
    return dict(R="santai", K="santai", D="tenang", G="tenang")[s]
POS = dict(R=(-1.32, -5.05), K=(-.12, -4.52), D=(-2.42, -4.92), G=(-3.62, -5.72))
def arah(s, T):    # menghadap lawan bicara
    i = bicara(T); m3 = T_DAT + .55 < T < A[9] - .2
    if s == "D": return -1 if m3 or (T > A[9] and (i is None or L[i]["s"] in "GD")) else 1
    if s == "K": return -1
    if s == "G": return 1
    if m3 or T > A[9] - .2: return 1 if i is not None and L[i]["s"] == "K" and T < T_JALAN else -1
    if i is None: i = max([k for k, q in enumerate(L) if q["a"] <= T] or [0])
    q = L[i]["s"]; return 1 if q == "K" or i in (6,) else -1
def pose(s, T, sd):
    def f(p, t):
        fc = arah(s, T); per = (3.4, 4.1, 3.7, 4.6)[sd]; b = (T + sd * 1.31) % per; eo = max(.05, abs(b - .08) / .08) if b < .16 else 1; m = mulut(s, T); hL, hR, lean, tilt, lk, ly, prL, prR = (-10, 1), (10, 1), 0, 0, .12 * fc, 0, None, None; ds = Pose()
        if s == "R":        # ponsel di tangan sampai mobil datang
            on = T < T_DAT + .2; g = gestur(T, [(W0(3, 6), .4, 1.2, .5, (14.5, -14)), (W0(12, 4), .4, 1.0, .5, (-13 if fc < 0 else 13, -15)), (W0(18), .22, .8, .45, (13, -20)), (W0(21, 1), .35, 1.1, .5, (12, -17))], (9.5, 0)); hR = g if not on else (6.5, -15.5); prR = "phone" if on else None
            if on: r = jalur(T, [(0, 1.0), (A[0] - .3, 1.0), (A[0] + 1.3, 1.0), (A[0] + 1.7, .0), (A[2], .0), (A[2] + .5, .75), (Z[2] - .4, .75), (Z[2], 0), (99, 0)])[0]; ly = .8 * r; tilt = 5 * r * fc; hR = (6.5, -14 - 1.5 * r)
            if A[8] - .3 <= T <= T_PINTU: g = gestur(T, [(A[8] - .12, .26, 1.6, .5, (27, -29))], (9.5, 0)); hR, hL = ((10, 1), (-g[0], g[1])) if fc < 0 else (g, hL)
            if W0(12, 4) <= T <= W0(12, 4) + 1.9: hL = (g[0] if g[0] < 0 else -g[0], g[1]); hR = (10, 1)
        if s == "K": lean = jalur(T, [(0, -5), (T_DAT + .6, -5), (T_DAT + 1.3, 0), (999, 0)])[0]; hL, hR = (-7.5, -1), (7.5, -1); g = gestur(T, [(W0(5, 6), .4, 1.3, .5, (13, -16)), (W0(16, 6), .35, 1.6, .5, (12.5, -17))], (7.5, -1)); hR = g; lk = -.2
        if s == "D":
            sip = [(1.0, .55, .45, .55, (5.5 * fc, -26.5)), (Z[5] + .25, .5, .5, .5, (5.5 * fc, -26.5))]; g = gestur(T, sip, (7.5 * fc, -14)); (hR, prR) = (g, "coffee"); hR = g if fc > 0 else (10, 1); hL, prL, prR = ((-10, 1), None, "coffee") if fc > 0 else (g, "coffee", None)
        if s == "G": hR = (7.5, -1); hL = gestur(T, [(W0(17, 3), .5, 1.0, .6, (-12, -13))], (-10, 1)); lk = .15
        br = .35 * math.sin(T * 1.35 + sd * 1.7); return replace(p, view="three_quarter", facing=fc, eye_open=eo, mouth_open=0, mouth_shape=m, look=lk, look_y=ly, lean=lean, head_tilt=tilt, hand_L=hL, hand_R=hR, prop_L=prL, prop_R=prR, shrug_L=br, shrug_R=br, leg_L=ds.leg_L, leg_R=ds.leg_R, foot_L=None, foot_R=None, root_dx=0, root_dy=0, hands_local=False)
    return f
LT = dict(key=(1.10, .88, .64), amb=(.36, .34, .36), rim=(1.45, .98, .55), dir=(-.35, .70, .62), refl=.16)
def orang(T, n):
    pos_ = dict(POS, K=(-.50, -4.52)) if n == "s1_empat" else POS          # berempat: Risky merapat supaya utuh di bingkai
    C = []
    for sd, s in enumerate("RKDG"):
        if s == "G" and T < T_PINTU: continue
        c = dict(ch=N[s], pos=pos_[s], z=-.07, act="diam", t0=-3, seed=sd + 3, ex=halus(ekspresi, s, T), prm=dict(energy=0), post=pose(s, T, sd))
        if s == "G" and n == "turun":      # bangkit dari kursi di balik pintu yang terbuka
            u = ez(clamp((T - T_PINTU - .62) / .75)); c.update(pos=(-5.98 + .10 * u, -5.50 - .06 * u), z=-.07 - .62 * (1 - u)); c["hide"] = T - T_PINTU < .55
        if T >= T_JALAN: # berjalan ke kafe, menghadap arah jalan
            tt = T - T_JALAN - dict(D=0, R=.18, K=.30, G=.45)[s]
            if tt > 0: x, y = pos_[s]; c.update(act="walk", t0=T_JALAN + dict(D=0, R=.18, K=.30, G=.45)[s], prm=dict(direction=1, energy=.35), path=[(0, x, y), (T_JALAN + dict(D=0, R=.18, K=.30, G=.45)[s], x, y), (END + 1, x + 1.12 * (END + 1 - T_JALAN), y + .1)]); c["post"] = lambda p, t, q=s: replace(p, prop_L="coffee" if q == "D" else None, hand_L=(9, -14) if q == "D" else p.hand_L, mouth_open=0, mouth_shape=None)
        C.append(c)
    return C
@lru_cache(maxsize=6)
def plat(n, k):
    b = F.plate(dict(datang="s1_datang", turun="s1_turun", trio_k="s1_trio").get(n, n))
    if n not in ("datang", "turun"): return b
    d = P / "urut" / (n + "_bersih"); f = d / f"{k:03d}.png"
    if not f.exists(): f = min(d.glob("[0-9][0-9][0-9].png"), key=lambda q: abs(int(q.stem) - k))
    im = cv2.imread(str(f))[:, :, ::-1].astype(np.float32) / 255; z = P / "urut" / n / f"z{int(f.stem):03d}.npy"
    if not z.exists(): return (im,) + b[1:]
    iv = 1 / np.load(z).astype(np.float32); iv = cv2.dilate(cv2.morphologyEx(iv, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), np.ones((3, 3), np.uint8)); return (im, iv) + b[2:6] + (cv2.GaussianBlur(iv, (0, 0), 9),)
KM = dict(s1_lebar=dict(zoom=1.0, dz=.05), s1_trio=dict(zoom=1.0, sx=.13), s1_empat=dict(zoom=.97, sx=-.055), trio_k=dict(zoom=1.0, sx=-.10), s1_raka=dict(zoom=1.0), s1_risky=dict(zoom=1.0), s1_dimas=dict(zoom=1.0), s1_gen=dict(zoom=1.0, sx=.13), datang=dict(zoom=1.08, dz=.02), turun=dict(zoom=1.0))
FOK = dict(s1_raka="R", s1_risky="K", s1_dimas="D", s1_gen="G")
GANTUNG = set("yang dan untuk di dari ke kalau dengan seperti tidak pas atau jika hanya ini itu lu gue aku kita kami dia juga sudah belum akan bisa harus saja".split()) - set("ini itu dia kita saja juga".split())
gantung = lambda w: w.lower() in GANTUNG
def potongan(W_, mx=6):
    """kalimat -> potongan teks yang enak dibaca: putus di tanda baca, tidak menyisakan kata sambung atau satu kata sendirian"""
    sg = [[]]
    for w in W_:
        sg[-1].append(w)
        if w[0][-1] in ".?!" or w[0][-1] == "," and len(sg[-1]) >= 3: sg.append([])
    sg = [r for r in sg if r]; o = []
    for r in sg:
        n = -(-len(r) // mx); 
        while n > 1:
            t = round(len(r) / n); k = min(range(max(2, t - 2), min(len(r) - 1, t + 2, mx + 1) + 1), key=lambda k: abs(k - t) + 3 * gantung(r[k - 1][0]) + 5 * (len(r) - k < 2)); o.append(r[:k]); r = r[k:]; n = -(-len(r) // mx)
        o.append(r)
    g = []
    for r in o:          # gabungkan potongan sangat pendek dalam satu kalimat ("Dim," / "Wah,")
        if g and (len(r) == 1 or len(g[-1]) == 1) and len(g[-1]) + len(r) <= mx: g[-1] = g[-1] + r
        else: g.append(r)
    return g
def subtitel(im, T):
    i = next((k for k, q in enumerate(L) if q["a"] - .05 <= T <= min(q["b"] + .25, L[k + 1]["a"] - .24 if k + 1 < len(L) else 1e9)), None)          # teks tidak terbawa ke shot berikutnya
    if i is None: return im
    fr = potongan(L[i]["w"]); q = next((r for r, nx in zip(fr, fr[1:] + [None]) if T < (nx[0][1] - .02 if nx else 1e9)), fr[-1]); p = Image.fromarray(im); d = ImageDraw.Draw(p, "RGBA"); f = font("subtitle", int(F.W * .050)); pj = lambda r: d.textlength(" ".join(w[0] for w in r), font=f)
    ln = [q] if pj(q) <= F.W * .80 or len(q) < 3 else min(([q[:k], q[k:]] for k in range(1, len(q))), key=lambda z: max(pj(z[0]), pj(z[1])) + (F.W * .12 if gantung(z[0][-1][0]) else 0) + (F.W * .3 if len(z[1]) == 1 else 0))          # dua baris seimbang
    y = int(F.H * (.845 - .024 * (len(ln) - 1)))
    for r in ln:
        x = (F.W - d.textlength(" ".join(w[0] for w in r), font=f)) / 2
        for w in r: d.text((x, y), w[0], font=f, fill=(247, 206, 110, 255) if w[1] - .02 <= T <= w[2] + .04 else (250, 247, 240, 255), stroke_width=max(2, F.W // 270), stroke_fill=(10, 8, 6, 235), anchor="lm"); x += d.textlength(w[0] + " ", font=f)
        y += int(F.H * .040)
    return np.asarray(p)
def gambar(T, fi=0):
    k = max(i for i, q in enumerate(SH) if q[0] <= T + 1e-6); a, n = SH[k]; b = SH[k + 1][0] if k + 1 < len(SH) else END; u = clamp((T - a) / max(.1, b - a)); pl = plat(n, int(clamp((T - a) * FPS, 0, 77 if n == "datang" else 29)) if n in ("datang", "turun") else 0); q = KM[n]; dz = q.get("dz", .045); cam = F.Cam(pl[2], tx=0, tz=0, zoom=q["zoom"] + dz * u, sx=q.get("sx", 0), sy=0); im, inv = F.warp(pl, cam); im = im.copy(); fo = FOK.get(n)
    for c in sorted(orang(T, n), key=lambda c: -c["pos"][1]):
        s = [x for x, y in N.items() if y == c["ch"]][0]
        if c.get("hide") or (n in ("s1_raka", "s1_risky", "s1_dimas") and s == "G" and T < A[9] - .3): continue
        if fo and s != fo: c["focus"] = 5; c["dim"] = .72
        F.actor(im, inv, pl, cam, c, T, END, LT, .6)
    F.dust(im, T, 34, 5, (1, .84, .60), .45); im = F.grade(im, T, sat=1.06, warm=.012, con=1.07, fi=fi); g = min(1, T / .7) * min(1, max(0, (END - T) / .6)); im = subtitel((np.clip(im * g, 0, 1) * 255).astype(np.uint8), T); p = Image.fromarray(im); d = ImageDraw.Draw(p, "RGBA"); d.text((F.W * .05, F.H * .045), "RUANG GENESIS", font=font("title", int(F.W * .028)), fill=(226, 190, 104, 165)); return np.asarray(p)
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "rencana":
        for q in L: print(f'{q["a"]:6.2f}-{q["b"]:6.2f}', q["s"], q["pl"], q["t"])
        print("mobil", round(T_DAT, 2), "pintu", round(T_PINTU, 2), "akhir", round(END, 2)); print([round(b[0] - a[0], 1) for a, b in zip(SH, SH[1:])])
    elif m == "uji":
        F.setup(False); F.W, F.H = 1080, 1920; ts = [float(eval(t)) for t in sys.argv[2].split(",")]; I = [Image.fromarray(gambar(t)).resize((360, 640)) for t in ts]; c = Image.new("RGB", (360 * min(6, len(I)), 640 * ((len(I) + 5) // 6))); [c.paste(q, (360 * (i % 6), 640 * (i // 6))) for i, q in enumerate(I)]; c.save(P / "hasil/_cek.png")
    elif m == "render":
        fd = P / "hasil/s1"; fd.mkdir(exist_ok=True)
        for k in range(int(sys.argv[2]), min(int(sys.argv[3]), int(END * FPS)), int(sys.argv[4]) if len(sys.argv) > 4 else 1):
            f = fd / f"{k:05d}.jpg"
            if not f.exists(): cv2.imwrite(str(f.with_name("_" + f.name)), gambar(k / FPS, k)[:, :, ::-1], [1, 95]); f.with_name("_" + f.name).rename(f)