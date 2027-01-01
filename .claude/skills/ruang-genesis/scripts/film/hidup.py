"""HIDUP — lapisan akting yang membuat tokoh tetap hidup: diam, mendengar, dan berbicara. Dipakai adegan.py; tidak bergantung pada gambar.

Cara kerja: seluruh adegan disusun sekali sebagai jadwal kejadian kecil (lirik, geser kepala, pindah tumpuan, bahu, tangan, wajah mikro,
napas dalam, angguk), lalu dijumlahkan menjadi kanal gerak 60 Hz. Kanal turunan (rambut, kain, lengan) adalah pegas yang tertinggal dari badan.
  - satu kejadian satu bagian tubuh; kejadian antartokoh dijauhkan supaya tidak serempak
  - jenis kejadian tidak pernah sama dengan dua kejadian sebelumnya; besar, arah, dan lamanya selalu lain
  - emosi mengubah postur, laju, jarak antarkejadian, napas, arah pandang, dan kebiasaan gestur (tabel EMOSI)
  - watak tetap tiap tokoh (tabel WATAK): Genesis paling tenang, Riki paling ekspresif
Deterministik dari id adegan + nama tokoh, jadi aman untuk render paralel. `hidup: 0` pada tokoh/adegan/film = patung (foto, manekin).
"""
import math, re, zlib
import numpy as np
from akting import mj
from perform import SEMANTIC, STOP

HZ = 60
# napas = detik per siklus; tunduk/miring derajat; bahu + = turun; condong + = ke arah hadap; tempo = pengali jeda antarkejadian; besar = amplitudo;
# laju = pengali durasi (besar = lambat); gestur = peluang; hindar = seberapa sering mata menjauh; ke = arah pandang menjauh (x, y; y + = bawah)
_ = lambda **k: {**dict(napas=4.0, dalam=1.0, tunduk=0.0, miring=0.0, bahu=0.0, condong=0.0, tempo=1.0, besar=1.0, laju=1.0, gestur=.75, hindar=.35, ke=(.35, .05), angguk=.55, sering=()), **k}
EMOSI = dict(
    tenang=_(), santai=_(napas=4.5, bahu=.55, condong=-.9, tempo=.92, besar=1.1, laju=1.15, sering=("tumpu", "bahu")),
    senang=_(napas=3.5, tunduk=-1.6, tempo=.82, besar=1.15, laju=.9, gestur=.9, angguk=.7, sering=("kepala",)),
    percaya=_(napas=4.3, tunduk=-2.0, bahu=.15, condong=-.8, tempo=1.35, besar=.8, laju=1.1, hindar=.15),
    pikir=_(napas=4.6, tunduk=1.5, miring=2.6, tempo=1.2, besar=.7, laju=1.25, gestur=.3, hindar=.85, ke=(.55, -.35), angguk=.3, sering=("lirik",)),
    sedih=_(napas=5.0, dalam=.85, tunduk=7.0, bahu=1.15, condong=1.4, tempo=1.5, besar=.7, laju=1.6, gestur=.3, hindar=.75, ke=(.25, .5), angguk=.3, sering=("napas_dalam",)),
    kecewa=_(napas=4.7, dalam=1.1, tunduk=4.5, miring=-1.8, bahu=.95, condong=-.6, tempo=1.35, besar=.75, laju=1.4, gestur=.4, hindar=.7, ke=(.45, .35), angguk=.25, sering=("napas_dalam", "lirik")),
    marah=_(napas=2.7, dalam=1.35, tunduk=2.4, bahu=-.75, condong=2.3, tempo=1.15, besar=.85, laju=.68, gestur=.95, hindar=.08, angguk=.1),
    bingung=_(napas=3.7, tunduk=-.6, miring=5.0, tempo=.85, besar=1.0, gestur=.55, hindar=.7, ke=(.5, -.2), angguk=.15, sering=("lirik", "kepala")),
    gugup=_(napas=2.5, dalam=.8, tunduk=2.2, bahu=-.45, tempo=.52, besar=.85, laju=.72, gestur=.5, hindar=.8, ke=(.5, .3), angguk=.35, sering=("tangan", "tumpu", "lirik")),
    terkejut=_(napas=2.5, dalam=1.1, tunduk=-3.4, bahu=-.8, condong=-2.2, tempo=1.7, besar=.6, laju=.7, gestur=.45, hindar=.05, angguk=.05))
_kelas = dict(
    santai="santai", senang="senang tertawa bahagia tersenyum senyum_tipis terharu jatuh_cinta bangga penuh_harap ide", percaya="percaya_diri yakin dominan strategis determinasi bijaksana bijak licik manipulatif menyindir sinis menyala",
    pikir="berpikir renung penuh_hitung misterius menilai rindu fokus curiga skeptis", sedih="sedih sendu menangis putus_asa sakit_hati lelah mengantuk malu", kecewa="kecewa kalah merajuk",
    marah="marah marah_besar kesal dendam sangar intimidasi tajam frustrasi iri cemburu", bingung="bingung bingung_s", gugup="gugup cemas khawatir takut stres was_was panik panik_s", terkejut="terkejut terkejut_s kaget_berat")
KELAS = {e: k for k, v in _kelas.items() for e in v.split()}
kelas = lambda e: KELAS.get(e, "tenang")
# watak tetap: (besar, tempo, laju, gestur)
WATAK = dict(genesis=(.78, 1.22, 1.14, .65), raka=(1.08, .88, .96, .9), dimas=(.98, 1.0, 1.08, .75), risky=(1.05, .92, .94, .85), riki=(1.2, .82, .9, 1.0), andre=(1.14, .86, .9, 1.0))
watak = lambda ch: next((v for k, v in WATAK.items() if k in ch), (1.0, 1.0, 1.0, .8))
JENIS = dict(lirik=1.5, kepala=1.3, tumpu=1.0, bahu=.5, tangan=.9, mikro=1.0, napas_dalam=.45)
BADAN = ("tumpu", "bahu", "tangan", "napas_dalam", "kepala")
SETUJU = re.compile(r"^(iya|ya|betul|benar|setuju|bagus|siap|pasti|tentu|oke)$"); TOLAK = re.compile(r"^(tidak|bukan|jangan|nggak|enggak|gak|ngga|tak|belum)$")
bersih = lambda w: re.sub(r"[^\w-]", "", w.lower())
MAKNA = dict(self="dada", you="tawar", no="tolak", wide="buka", small="ukur", count="angkat", contrast="timbang", warn="tekan", think="dagu", up="angkat", down="tekan", grip="tekan")
KETUK = ("tawar", "buka", "ukur", "timbang", "tekan", "angkat")
KANAL = "yaw tunduk miring condong w bahuL bahuR dada lx ly mata txL tyL tzL txR tyR tzR rambut kain x mikro_k".split()


class Hidup:
    """orang: {k: dict(ch, duduk, kadar, sibuk={"L","R"}, hadap, jalan=[(a,b)], arah=[(t,yaw)])}; L: kalimat (s,a,b,w,batin,d,ex); emosi(k,t)->ekspresi"""

    def __init__(s, nama, orang, L, END, emosi, angin=0.0):
        s.o, s.L, s.END = orang, L, END; s.n = int((END + 3) * HZ); s.T = np.arange(s.n) / HZ - 1; s.K = {}; s.jadwal = {k: [] for k in orang}; s.kedip = {}; s.gestur = {k: [] for k in orang}; s._mulai = []; s.mikro = {k: [] for k in orang}; s.angin = angin; s.emosi = emosi
        s.r = {k: np.random.default_rng(zlib.crc32(f"hidup{nama}{k}".encode())) for k in orang}
        for k, o in orang.items():
            o.setdefault("kadar", 1.0); E = [EMOSI[kelas(emosi(k, float(t)))] for t in s.T[::6]]; s.K[k] = {c: np.zeros(s.n) for c in KANAL}; o["E"] = lambda t, E=E: E[min(len(E) - 1, max(0, int((t + 1) * HZ / 6)))]
            o["P"] = {q: s._halus(np.repeat([e[q] for e in E], 6)[:s.n], .32) for q in ("napas", "dalam", "tunduk", "miring", "bahu", "condong", "besar")}; o["wt"] = watak(o["ch"])
            m = np.ones(s.n)
            for a, b in o.get("jalan") or []: m[(s.T > a - .15) & (s.T < b + .2)] = 0
            o["diam"] = s._halus(m, .16)
        for k in orang: s._bicara(k); s._gestur(k)          # yang terikat dialog dulu; kejadian bebas mengisi sela
        for k in orang: s._dengar(k)
        for k in orang: s._bebas(k)
        for k in orang: s._kedipan(k); s._napas(k); s._susulan(k)

    # ------------------------------------------------------------ alat
    def _halus(s, v, sg):
        n = int(sg * 3 * HZ); g = np.exp(-.5 * (np.arange(-n, n + 1) / HZ / sg) ** 2); return np.convolve(np.pad(np.asarray(v, float), n, mode="edge"), g / g.sum(), "valid")

    def _mj(s, t0, d): u = np.clip((s.T - t0) / max(d, 1e-3), 0, 1); return u * u * u * (u * (6 * u - 15) + 10)

    def tahan(s, k, c, t0, naik, tahan, turun, v, ancang=0.0, lewat=0.0):
        """ancang-ancang berlawanan -> gerak -> sedikit lewat lalu menetap -> kembali. turun=None: menetap di nilai baru"""
        y = s._mj(t0, naik)
        if ancang: q = np.clip((s.T - t0 + .16) / .30, 0, 1); y = y - ancang * np.sin(math.pi * q) ** 2
        if lewat: x = s.T - t0 - naik * .82; y = y + lewat * np.where(x > 0, np.exp(-x / .20) * np.sin(np.clip(x, 0, None) * 2 * math.pi / .72), 0)
        if turun is not None: y = y * (1 - s._mj(t0 + naik + tahan, turun))
        s.K[k][c] += v * y

    def _catat(s, k, t, jenis): s.jadwal[k].append((t, jenis)); s._mulai.append((t, k))
    def _bentrok(s, k, t, jarak=.24): return any(abs(t - q) < jarak for q, j in s._mulai if j != k)
    def _bicara_di(s, k, t, tepi=.15): return next((i for i, l in enumerate(s.L) if l["s"] == k and not l["batin"] and l["a"] - tepi <= t <= l["b"] + tepi), None)

    # ------------------------------------------------------------ pembicara: aksen kepala dan badan pada kata bertekanan
    def _bicara(s, k):
        o, r = s.o[k], s.r[k]; A, tp, lj, _g = o["wt"]; akhir = ["", ""]
        for i, l in enumerate(s.L):
            if l["s"] != k or l["batin"]: continue
            e = o["E"](l["a"] + .2); B = A * e["besar"] * o["kadar"]; h = o["hadap"](l["a"]); lama = l["b"] - l["a"]
            # sebelum menjawab: tarik napas, mata pergi sebentar, lalu kembali ke lawan bicara
            jeda = l["a"] - (s.L[i - 1]["b"] if i else -1)
            if jeda > .3:
                d = min(.5, jeda * .8); s.tahan(k, "dada", l["a"] - d, d * .8, .02, .9, .9 * o["kadar"]); s.tahan(k, "tunduk", l["a"] - d * .8, d * .7, .02, .4, -1.3 * B)
                if jeda > .55 and r.random() < max(e["hindar"], .3): s.tahan(k, "lx", l["a"] - min(.85, jeda * .9), .11, min(.4, jeda * .45), .13, e["ke"][0] * r.choice((-1, 1)) * .8); s.tahan(k, "ly", l["a"] - min(.85, jeda * .9), .11, min(.4, jeda * .45), .13, e["ke"][1] * .8)
            s.tahan(k, "condong", l["a"] - .12, .55 * lj * e["laju"], max(0, lama - .5), .8 * lj, (1.0 + .5 * r.random()) * B, ancang=.10)
            t_ = -9
            for j, w in enumerate(l["w"]):
                n = bersih(w[0]); awal = j == 0 or l["w"][j - 1][0][-1] in ",.;:?!"; t = w[1]
                if TOLAK.match(n) and t - t_ > .9:            # menggeleng kecil dua ayunan, mereda
                    x = np.clip((s.T - t + .10) / (.80 * lj), 0, 1); s.K[k]["yaw"] += (5.2 if awal else 2.6) * B * np.sin(4 * math.pi * x) * (1 - x) * (x > 0); t_ = t; s._catat(k, t, "geleng"); akhir.append("geleng"); continue
                kuat = (len(n) >= 6 or awal and len(n) >= 4) and n not in STOP
                if SETUJU.match(n): s._angguk(k, t - .08, (3.8 + 1.5 * r.random()) * B, lj, 1); t_ = t; s._catat(k, t, "angguk"); akhir.append("angguk"); continue
                if not kuat or t - t_ < (1.05 + .8 * r.random()) * max(.6, e["tempo"]): continue
                p = [q for q in ("tekan", "miring", "maju", "angkat", "alih") if q not in akhir[-2:]]; q = str(r.choice(p)); akhir.append(q); t_ = t; v = B * (.75 + .6 * r.random()); d = (.20 + .08 * r.random()) * lj * e["laju"]; sg = r.choice((-1, 1)); t0 = t - d * .7
                if q == "tekan": s.tahan(k, "tunduk", t0, d, .10, .45 * lj, 3.0 * v, ancang=.28)
                elif q == "angkat": s.tahan(k, "tunduk", t0, d, .22, .5 * lj, -2.6 * v); s.tahan(k, "mikro_k", t0, .14, .3, .3, .35)
                elif q == "miring": s.tahan(k, "miring", t0, d * 1.3, .35 + .4 * r.random(), .6 * lj, 3.4 * v * sg, ancang=.10)
                elif q == "maju": s.tahan(k, "condong", t0, d * 1.4, .25, .7 * lj, 1.3 * v, ancang=.15); s.tahan(k, "tunduk", t0 + .07, d, .15, .5 * lj, 1.4 * v)
                else: s.tahan(k, "yaw", t0, d * 1.3, .5 + .5 * r.random(), .6 * lj, 4.2 * v * sg, lewat=.08); s.tahan(k, "lx", t0 - .09, .10, .4, .15, .10 * sg)
                s._catat(k, t0, "aksen_" + q)

    def _angguk(s, k, t, v, lj, n):
        """angguk manusia: sedikit terangkat, turun cepat, naik lebih lambat, ayunan berikut lebih kecil"""
        for i in range(n): a = v * (1, .5, .3)[i]; s.tahan(k, "tunduk", t + i * .42 * lj, .19 * lj, .03, .34 * lj, a, ancang=.22 if i == 0 else 0, lewat=.05)

    # ------------------------------------------------------------ gestur tangan dari makna kalimat, hanya bila naskah tidak menuliskannya
    def _gestur(s, k):
        o, r = s.o[k], s.r[k]; bebas = [q for q in "LR" if q not in o.get("sibuk", ())]; akhir = []; habis = -9
        for i, l in enumerate(s.L):
            if l["s"] != k or l["batin"] or "gestur" in l["d"] or not bebas or o["kadar"] <= 0: continue
            e = o["E"](l["a"] + .2); W = l["w"]; lama = l["b"] - l["a"]; jatah = 0 if lama < .9 else 1 + int(max(0, lama - 1.8) / 2.5); C = []
            for j, w in enumerate(W):
                n = bersih(w[0]); m = next((MAKNA[g] for p, g in SEMANTIC if re.search(p, n)), None) or ("tolak" if TOLAK.match(n) else "dada" if n in ("gua", "gue") else "tawar" if n in ("lu", "elu", "bro") else None)
                if m: C.append((2 + r.random(), j, m))
                elif n not in STOP and len(n) >= 5: C.append((.6 + len(n) / 14 + .6 * r.random(), j, None))
            pilih = []
            for _p, j, m in sorted(C, reverse=True):
                if len(pilih) >= jatah or r.random() > e["gestur"] * (.55 + .5 * o["wt"][3]): continue
                if W[j][1] < habis + .15 or any(abs(W[j][1] - W[q][1]) < 2.1 for q, _m in pilih): continue
                pilih.append((j, m))
            for j, m in sorted(pilih, key=lambda q: q[0]):
                if m is None or m in akhir[-2:]: m = str(r.choice([q for q in KETUK if q not in akhir[-3:]]))
                pakai = [q[1] for q in s.gestur[k]][-2:]; utama = "R" if o["hadap"](W[j][1]) > 0 else "L"; sisi = utama if utama in bebas and not (len(pakai) == 2 and set(pakai) == {utama} and len(bebas) == 2 and not o["duduk"](W[j][1])) else next((q for q in bebas if q != utama), bebas[0])
                lj = o["wt"][2] * e["laju"]; naik = min(.85, max(.44, .52 * lj)); t0 = W[j][1] - naik * .82; ujung = next((w[2] for w in W[j:] if w[0][-1] in ",.;?!"), W[j][2]); tahan = float(np.clip(ujung - W[j][1] - .1, .35, 1.5)) * (.8 + .4 * r.random()); turun = .62 * max(.9, lj) * (1 + .3 * r.random())
                if t0 < habis + .1: continue
                s.gestur[k].append((t0, sisi, naik, tahan, turun, m, tuple(float(q) for q in r.uniform(-1, 1, 3)))); akhir.append(m); habis = t0 + naik + tahan + turun; s._catat(k, t0, "gestur_" + m)
                s.tahan(k, "ty" + sisi, t0 - .16, .15, .0, .2, .7 * o["kadar"]); s.tahan(k, "bahu" + sisi, t0, naik, tahan, turun, -.55 * o["kadar"])          # ancang-ancang turun sedikit, bahu ikut terangkat
                if m in ("buka", "ukur", "timbang") and len(bebas) == 2 and not o["duduk"](W[j][1]) and r.random() < .5:            # tangan kedua menyusul lebih kecil dan terlambat
                    q = "L" if sisi == "R" else "R"; s.gestur[k].append((t0 + .13, q, naik * 1.1, tahan * .8, turun, m + "_kecil", tuple(float(v) for v in r.uniform(-1, 1, 3))))
                for w in W[j + 1:]:                 # ketukan kecil pada kata berikutnya selama tangan masih di atas
                    if w[1] - .1 > t0 + naik + .22 and w[1] < t0 + naik + tahan and len(bersih(w[0])) >= 5: s.tahan(k, "ty" + sisi, w[1] - .10, .13, .02, .26, 1.5 * (.7 + .5 * r.random()) * o["kadar"], ancang=.2); break

    # ------------------------------------------------------------ pendengar
    def _dengar(s, k):
        o, r = s.o[k], s.r[k]; A, tp, lj, _g = o["wt"]; habis = -9
        for i, l in enumerate(s.L):
            if l["s"] == k or l["s"] == "N" or l["batin"] or l["s"] not in s.o: continue
            for j, w in enumerate(l["w"]):
                t = w[2] + .10 + .22 * r.random(); e = o["E"](t); B = A * e["besar"] * o["kadar"]; akhir = j == len(l["w"]) - 1
                if w[0][-1] not in ",.;?!" or t - l["a"] < .8 or s._bicara_di(k, t, .5) is not None: continue
                if w[0][-1] == "?" and r.random() < .6: s.tahan(k, "miring", t, .42 * lj, .5 + .6 * r.random(), .7 * lj, 3.6 * B * r.choice((-1, 1)), ancang=.08); s._catat(k, t, "miring_tanya"); continue
                if t - habis < 4.2 or r.random() > e["angguk"] * (1.15 if akhir else .85): continue
                while s._bentrok(k, t, .3): t += .14
                s._angguk(k, t, (3.0 + 2.6 * r.random()) * B, lj * (1 + .25 * r.random()), int(r.choice((1, 1, 2)))); habis = t; s._catat(k, t, "angguk")

    # ------------------------------------------------------------ kejadian bebas
    def _bebas(s, k):
        o, r = s.o[k], s.r[k]; A, tp, lj0, _g = o["wt"]
        if o["kadar"] <= 0: return
        t = -.8 + .9 * r.random(); lalu = []; yaw = mir = w = lea = 0.0; w = .55 * r.choice((-1, 1)); s.K[k]["w"] += w; tl = {c: 0.0 for c in ("txL", "tyL", "tzL", "txR", "tyR", "tzR")}
        while t < s.END + .8:
            e = o["E"](t); bic = s._bicara_di(k, t) is not None; dd = o["duduk"](t); jl = any(a - .2 <= t <= b + .3 for a, b in o.get("jalan") or []); gs = any(g[0] - .2 <= t <= g[0] + g[2] + g[3] + g[4] for g in s.gestur[k]); lj = lj0 * e["laju"]; B = A * e["besar"] * o["kadar"]
            J = {j: b * (1.9 if j in e["sering"] else 1) for j, b in JENIS.items() if j not in lalu[-2:]}
            if bic: J = {j: b for j, b in J.items() if j in ("mikro", "lirik", "tumpu")}; J["lirik"] = J.get("lirik", 0) * .4 + .01
            if jl: J = {j: b for j, b in J.items() if j in ("lirik", "mikro")} or dict(lirik=1)
            if gs: J.pop("tangan", None); J.pop("bahu", None)
            if not J: t += .4; continue
            j = str(r.choice(list(J), p=np.array(list(J.values())) / sum(J.values()))); tt = t; tries = 0
            while s._bentrok(k, tt, .24 if j in BADAN else .12) and tries < 5: tt += .16; tries += 1
            sg = r.choice((-1, 1)); a = .7 + .65 * r.random()
            if j == "lirik":
                x, y = (e["ke"][0] * sg, e["ke"][1]) if r.random() < e["hindar"] else (.24 * sg * a, .16 * (r.random() - .5)); d = (.35 + 1.0 * r.random() ** 1.5) * (.6 if bic else 1)
                s.tahan(k, "lx", tt, .09, d, .11, x); s.tahan(k, "ly", tt, .09, d, .11, y)
                if d > .6 and r.random() < .55: s.tahan(k, "yaw", tt + .10, .38 * lj, max(.05, d - .35), .5 * lj, 7.0 * x * B); s.tahan(k, "tunduk", tt + .12, .4 * lj, max(.05, d - .35), .5 * lj, 5.0 * y * B)      # kepala menyusul mata
            elif j == "kepala":
                y1 = float(np.clip(-yaw * .5 + 3.4 * sg * a, -4.5, 4.5)) * B; m1 = 1.9 * r.choice((-1, 1)) * a * B; d = (.55 + .4 * r.random()) * lj; s.tahan(k, "lx", tt - .08, .09, d * .6, .3, .10 * np.sign(y1 - yaw)); s.tahan(k, "yaw", tt, d, 0, None, y1 - yaw, lewat=.05); s.tahan(k, "miring", tt + .10, d * 1.15, 0, None, m1 - mir); s.tahan(k, "tunduk", tt, d * .5, 0, d * .6, .9 * a * B); yaw, mir = y1, m1
            elif j == "tumpu":
                d = (1.1 + .7 * r.random()) * lj
                if dd: l1 = float(np.clip(1.5 * sg * a, -1.9, 1.9)) * B; s.tahan(k, "condong", tt, d, 0, None, l1 - lea, ancang=.10, lewat=.04); s.tahan(k, "x", tt, d, 0, None, .45 * (l1 - lea) / max(B, .2) * B); s.tahan(k, "tunduk", tt + .15, d * .5, .05, d * .6, 1.2 * B); lea = l1          # duduk: pinggul dan punggung mencari posisi
                else: w1 = float((-1 if w > 0 else 1) * (.45 + .5 * r.random())) * min(1.1, max(.6, B)); s.tahan(k, "w", tt, d, 0, None, w1 - w, ancang=.09, lewat=.05); s.tahan(k, "miring", tt + .18, d, .1, 1.2, .9 * np.sign(w1) * B); w = w1
            elif j == "bahu":
                d = (.42 + .2 * r.random()) * lj; q = "L" if sg < 0 else "R"; s.tahan(k, "bahu" + q, tt, d, .12, d * 1.7, -1.15 * a * B, ancang=.12, lewat=.10); s.tahan(k, "bahu" + ("R" if q == "L" else "L"), tt + .09, d, .10, d * 1.6, -.6 * a * B); s.tahan(k, "miring", tt + .06, d, .1, d * 1.6, 1.1 * sg * B)
            elif j == "tangan":
                q = "L" if sg < 0 else "R"; d = (.55 + .35 * r.random()) * lj; kc = .45 if q in o.get("sibuk", ()) or dd else 1.0
                for c, m in (("tx", 1.3), ("ty", 1.1), ("tz", 1.5)): v = float(r.uniform(-1, 1)) * m * B * kc; v = -abs(v) if c == "ty" else v; s.tahan(k, c + q, tt + (.05 if c == "tz" else 0), d, 0, None, v - tl[c + q], lewat=.06); tl[c + q] = v
                if r.random() < .5: s.tahan(k, "ly", tt - .1, .1, d * .8, .15, .22); s.tahan(k, "tunduk", tt, d * .7, d * .4, d, 2.2 * B)          # melirik tangannya sendiri
            elif j == "mikro":
                d = .5 + 1.1 * r.random(); v = r.choice((-.17, -.11, .09)); s.tahan(k, "mata", tt, .16, d, .24, v); s.tahan(k, "mikro_k", tt, .22, d, .3, .28 + .22 * r.random())
            elif j == "napas_dalam":
                s.tahan(k, "dada", tt, 1.0 * lj, .12, 1.35 * lj, 1.5 * o["kadar"]); s.tahan(k, "tunduk", tt, .9 * lj, .1, 1.2 * lj, -1.5 * B); s.tahan(k, "tunduk", tt + 1.15 * lj, .8 * lj, .3, 1.2 * lj, 1.6 * B); s.tahan(k, "bahuL", tt + 1.1 * lj, .9 * lj, .2, 1.4, .5 * B); s.tahan(k, "bahuR", tt + 1.18 * lj, .9 * lj, .2, 1.4, .5 * B)
            lalu.append(j); s._catat(k, tt, j); t = tt + (1.05 + 1.5 * r.random() ** 1.3) * tp * e["tempo"] * (1.35 if bic else 1)

    # ------------------------------------------------------------ mata, napas, susulan
    def _kedipan(s, k):
        o, r = s.o[k], s.r[k]; t = .4 + 1.6 * r.random(); B = []
        dasar = dict(gugup=1.9, senang=3.1, marah=4.6, terkejut=5.0, pikir=4.4, sedih=3.3, bingung=2.7)
        E = {id(v): n for n, v in EMOSI.items()}
        while t < s.END + 1:
            m = dasar.get(E[id(o["E"](t))], 3.6)
            while any(abs(t - x[0]) < .22 for q in s.kedip.values() for x in q): t += .17
            B.append((t, .85 + .5 * r.random())); t += .30 if r.random() < .13 and (len(B) < 2 or B[-1][0] - B[-2][0] > 1) else m * float(np.clip(np.exp(r.normal(-.08, .38)), .45, 2.1))
        for t, y in (o.get("arah") or []):           # tolehan besar hampir selalu disertai kedipan
            if not any(abs(t - x[0]) < .7 for x in B): B.append((t + .06, 1.0))
        s.kedip[k] = sorted(B)

    def _napas(s, k):
        o, r, K = s.o[k], s.r[k], s.K[k]; n = int(s.n / HZ / 2) + 9; per = o["P"]["napas"] * (.92 + .16 * r.random()); fase = np.cumsum(1 / (per * HZ)) + r.random(); u = fase % 1; c = fase.astype(int) % n
        am = np.concatenate([1 + .32 * (r.random(n) - .5)])[c]; b = np.where(u < .40, [mj(x / .40) for x in u], np.where(u < .86, [1 - mj((x - .40) / .46) for x in u], 0)) - .42; bc = np.zeros(s.n)
        for l in s.L:
            if l["s"] == k and not l["batin"]: bc[(s.T > l["a"] - .3) & (s.T < l["b"] + .1)] = 1
        K["dada"] += s._halus(b * am, .05) * o["P"]["dalam"] * (1 - .65 * s._halus(bc, .15)) * o["kadar"]          # saat bicara napas dangkal dan tertata
        D = lambda v, d: np.interp(s.T - d, s.T, v); K["bahuL"] -= D(K["dada"], .10) * .62; K["bahuR"] -= D(K["dada"], .15) * .56; K["tunduk"] -= D(K["dada"], .22) * .75; K["condong"] -= D(K["dada"], .08) * .22

    def _pegas(s, masuk, f, z):
        """pegas teredam digerakkan percepatan tumpuannya: benda tertinggal, lewat, lalu tenang"""
        a = np.gradient(np.gradient(masuk, 1 / HZ), 1 / HZ); w = 2 * math.pi * f; x = v = 0.0; o = np.zeros(s.n)
        for i in range(s.n): v += (-w * w * x - 2 * z * w * v - a[i]) / HZ; x += v / HZ; o[i] = x
        return o

    def _susulan(s, k):
        o, K = s.o[k], s.K[k]; P = o["P"]; B = o["wt"][0] * o["kadar"]; h = np.array([o["hadap"](t) for t in s.T[::12]]).repeat(12)[:s.n]; h = np.pad(h, (0, s.n - len(h)), mode="edge") if len(h) < s.n else h; d = o["diam"]
        K["tunduk"] += P["tunduk"] * o["kadar"]; K["miring"] += P["miring"] * o["kadar"]; K["condong"] += P["condong"] * o["kadar"]; K["bahuL"] += P["bahu"] * o["kadar"]; K["bahuR"] += P["bahu"] * o["kadar"] * .92
        toleh = np.zeros(s.n); y0 = (o.get("arah0") or 0.0)
        for t, y in o.get("arah") or []:
            m = s._mj(t, .55); D = y - y0; toleh += D * m; y0 = y
            if abs(D) > 9: s.tahan(k, "tunduk", t + .03, .24, 0, .34, min(3.0, abs(D) * .09) * B); s.tahan(k, "yaw", t + .30, .22, .02, .45, D * .055 * min(1, o["kadar"])); s.tahan(k, "miring", t + .06, .3, 0, .5, -1.4 * np.sign(D) * B); s.tahan(k, "condong", t + .16, .5, .3, .9, .5 * B)      # kepala melewati busur, bahu menyusul
        for c in ("condong", "w", "x", "txL", "txR", "tyL", "tyR", "tzL", "tzR"): K[c] *= d
        kepala = (toleh + K["yaw"]) * .10 + K["condong"] * h * .62 + K["w"] * 1.1 - K["miring"] * .20 + K["x"]; badan = K["w"] * 1.7 + K["condong"] * h * .5 + K["x"]
        jalan = s._halus((1 - d) * h, .12) * 9; g = s.angin * (.55 + .45 * np.sin(s.T * .9 + zlib.crc32(k.encode()) % 7)) if s.angin else 0
        K["rambut"] = np.clip(s._pegas(kepala + jalan * .10, 1.7, .20) * .95 + g * (.5 + .35 * np.sin(s.T * 5.1 + 1)), -1.6, 1.6); K["kain"] = np.clip(s._pegas(badan + jalan * .22, 1.15, .26) * 1.7 + g * (1.0 + .7 * np.sin(s.T * 3.3)), -3.5, 3.5)
        ay = np.clip(s._pegas(badan, 1.0, .34) * .55, -1.3, 1.3); K["txL"] -= ay * (1 - .3); K["txR"] += ay * (1 - .15)          # lengan tergantung berayun terlambat dari badan
        # hentakan yang tersisa dihaluskan sedikit: tidak ada kanal yang berubah laju mendadak
        for c in KANAL:
            if c not in ("lx", "ly", "mata"): K[c] = s._halus(K[c], .028)

    def buka(s, k, T):
        """kelopak: menutup cepat, membuka lebih lambat; lama tiap kedipan berbeda"""
        o = 1.0
        for b, g in s.kedip[k]:
            x = (T - b) / g
            if 0 <= x < .07: o = min(o, 1 - mj(x / .07))
            elif .07 <= x < .10: o = 0.0
            elif .10 <= x < .26: o = min(o, mj((x - .10) / .16))
        return max(.05, o)

    def alis(s, k, T, v): return v * dict(marah=.75, sedih=-.7, kecewa=-.55, bingung=-.6, gugup=-.65, pikir=.5, terkejut=-.5, percaya=.35, senang=-.25).get(kelas(s.emosi(k, T)), .4 if zlib.crc32(f"{k}{int(T / 3)}".encode()) % 2 else -.35)

    def di(s, k, T):
        i = (T + 1) * HZ; a = int(min(s.n - 2, max(0, math.floor(i)))); u = min(1.0, max(0.0, i - a)); return {c: float(v[a] + (v[a + 1] - v[a]) * u) for c, v in s.K[k].items()}
