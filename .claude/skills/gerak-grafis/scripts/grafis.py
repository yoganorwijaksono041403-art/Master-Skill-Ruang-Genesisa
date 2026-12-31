"""GERAK GRAFIS — perpustakaan motion graphics. Tiap jenis: fungsi(k, t, d, isi); daftar di JENIS. Contoh isi tiap jenis ada di CONTOH.
Angka dan teks selalu dari `isi` (naskah/riset); mesin tidak mengarang data. Lihat references/jenis.md."""
import json, math, sys
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
SINI = Path(__file__).resolve().parent; sys.path.insert(0, str(SINI.parent.parent / "ruang-genesis" / "scripts" / "studio"))
from kanvas import Kanvas, acak, bingkai, bolak, campur, halus, jepit, keluar, lenting, masuk, pegas, rentang
JENIS, CONTOH = {}, {}
def jenis(nama, /, **contoh):
    def q(f): JENIS[nama] = f; CONTOH[nama] = contoh; return f
    return q
def angka(v, desimal=None):
    """1234.5 -> 1.234,5 (penulisan Indonesia)"""
    n = (0 if abs(v) >= 100 or float(v).is_integer() else 1) if desimal is None else desimal; return f"{v:,.{n}f}".replace(",", "_").replace(".", ",").replace("_", ".")
def _judul(k, t, isi, y=None):
    if not isi.get("judul"): return
    y = y or k.H * .13; u = k.muat(isi["judul"], 62, k.W * .84, "judul"); a = keluar(rentang(t, .05, .6))
    with k.potong(0, y - u * 1.1, k.W, u * 1.45): k.teks(isi["judul"], k.W / 2, y + (1 - a) * u * 1.3, u, "teks", "judul")
    w = 150 * keluar(rentang(t, .3, .9)); k.kotak(k.W / 2 - w / 2, y + 26, w, 5, k.cat("aksen"), 2.5)
    if isi.get("sumber"): k.teks("Sumber: " + isi["sumber"], k.W / 2, k.H * .955, 22, "redup", a=rentang(t, .6, 1.1))
def _bulat(v):
    """batas sumbu yang habis dibagi empat dengan angka enak dibaca"""
    e = 10 ** math.floor(math.log10(max(v, 1e-9))); return next(q * e for q in (1, 1.2, 1.6, 2, 2.4, 3.2, 4, 6, 8, 10) if q * e >= v - 1e-9)
def _pudar(t, d, a=.0, b=.35): return halus(rentang(t, 0, a) if a else 1) * (1 - halus(rentang(t, d - b, d)))


# ================================================================ tipografi
@jenis("kinetik", teks="Uang bisa *kembali* dicari. Waktu yang lewat *tidak pernah* pulang.")
def kinetik(k, t, d, isi):
    """tipografi kinetik: tiap frasa memenuhi lebar, *kata* bertanda ditonjolkan; tumpukan naik mengikuti bacaan. `waktu: [detik per kata]` bila ada suara"""
    W_, on = [], False
    for w in isi["teks"].split():          # *beberapa kata* -> tiap kata bertanda
        on |= w.startswith("*"); W_.append("*" + w.replace("*", "") if on else w); on &= not w.rstrip(".,!?:").endswith("*") or w == "*"
    fr, b, n = [], [], 0
    for w in W_:
        b.append(w); n += len(w)
        if n >= 9 or w[-1] in ".,!?:": fr.append(b); b = []; n = 0
    if b: fr.append(b)
    N = len(W_); mul = isi.get("waktu") or [.15 + (d - 1.2) * i / N for i in range(N)]; i = 0; y = 0; L = []
    for f in fr:
        x = " ".join(w.replace("*", "") for w in f); u = min(210, k.muat(x, 400, k.W * .84, "judul")); L.append((f, x, u, y + u * .86, mul[i:i + len(f)])); y += u * 1.08; i += len(f)
    fok = 0.0
    for f, x, u, yy, T in L: fok = campur(fok, yy - u * .35, bolak(rentang(t, T[0] - .12, T[0] + .38), 3))
    dorong = 1 + .035 * t / d
    with k.di(k.W / 2, k.H * .50, skala=dorong):
        for j, (f, x, u, yy, T) in enumerate(L):
            y0 = yy - fok; jauh = abs(y0 - u * .35) / (k.H * .42); al = jepit(1.25 - jauh * .95); px = -k.lebar(x, u, "judul") / 2
            for w, tw in zip(f, T):
                tekan = "*" in w; w = w.replace("*", ""); L_ = k.lebar(w, u, "judul"); q = rentang(t, tw - .06, tw + .30)
                if q > 0:
                    if tekan: s_ = keluar(rentang(t, tw + .04, tw + .42)); k.kotak(px - u * .06, y0 - u * .80, (L_ + u * .12) * s_, u * 1.0, k.cat("aksen", al), u * .05)
                    with k.potong(px - 20, y0 - u * 1.05, (L_ + 40) * (s_ if tekan else 1), u * 1.32), k.di(px + L_ / 2, y0 + (1 - keluar(q)) * u * 1.0): k.teks(w, 0, 0, u, k.t["latar"][0] if tekan else "teks", "judul", a=al)
                px += L_ + k.lebar(" ", u, "judul")


@jenis("ungkap", teks="Kebenaran selalu datang terlambat", gaya="topeng")
def ungkap(k, t, d, isi):
    """text reveal. gaya: topeng (naik dari garis) | huruf (satu per satu, renggang merapat) | sapuan (kotak menyapu) | ketik (mesin tik)"""
    g = isi.get("gaya", "topeng"); u = isi.get("ukuran", 108 if k.tegak else 128); B = k.bungkus(isi["teks"], u, k.W * .82, "judul"); y0 = k.H / 2 - (len(B) - 1) * u * .62 + u * .3; akhir = masuk(rentang(t, d - .45, d)); n = 0; tot = sum(map(len, B))
    for i, b in enumerate(B):
        y = y0 + i * u * 1.24; L = k.lebar(b, u, "judul"); x0 = k.W / 2 - L / 2
        if g == "topeng":
            q = keluar(rentang(t, .1 + i * .14, .85 + i * .14))
            with k.potong(0, y - u, k.W, u * 1.32): k.teks(b, k.W / 2, y + (1 - q) * u * 1.25 - akhir * u * 1.3, u, "teks", "judul")
            k.kotak(x0, y + u * .30, L * q * (1 - akhir), 3, k.cat("aksen", .8))
        elif g == "sapuan":
            q = bolak(rentang(t, .1 + i * .16, .60 + i * .16)); z = bolak(rentang(t, .5 + i * .16, 1.05 + i * .16)); 
            if z > 0:
                with k.potong(x0 - 20, y - u, (L + 40) * z, u * 1.4): k.teks(b, k.W / 2, y, u, "teks", "judul", a=1 - akhir)
            k.kotak(x0 - 20 + (L + 40) * z, y - u * .92, (L + 40) * (q - z), u * 1.24, k.cat("aksen"))
        else:
            px = x0
            for j, c in enumerate(b):
                n += 1; lw = k.lebar(c, u, "judul"); tc = .1 + (n / tot) * min(d * .45, 1.8)
                if g == "ketik":
                    if t >= tc: k.teks(c, px, y, u, "teks", "judul", "kiri", 1 - akhir); ujung = (px + lw, y)
                else:
                    q = keluar(rentang(t, tc, tc + .5)); k.teks(c, px + (1 - q) * (j - len(b) / 2) * 9, y + (1 - q) * 26, u, "teks", "judul", "kiri", q * (1 - akhir))
                px += lw
    if g == "ketik" and t > .15 and (t * 2.2) % 1 < .6:
        q = locals().get("ujung", (k.W / 2, y0)); k.kotak(q[0] + 8, q[1] - u * .78, 7, u * .92, k.cat("aksen", 1 - akhir))


@jenis("judul", kartu=["RUANG GENESIS mempersembahkan", "Sebuah cerita tentang kepercayaan", "YANG TERSISA"])
def judul(k, t, d, isi):
    """title sequence: kartu nama bergantian, judul utama terakhir dengan kilau menyapu dan debu cahaya"""
    K = isi["kartu"]; n = len(K); W_ = [1.0] * (n - 1) + [1.7]; s_ = sum(W_); a = 0
    for i in range(46): x = acak(i, 1) * k.W; y = (acak(i, 2) * k.H - t * (8 + 26 * acak(i, 3))) % k.H; k.bulat(x + 14 * math.sin(t * .7 + i), y, 1 + 2.6 * acak(i, 4), k.cat("aksen", .10 + .22 * acak(i, 5), kabur=2))
    for i, x in enumerate(K):
        b = a + d * W_[i] / s_; q = rentang(t, a, b); akhir = i == n - 1
        if a <= t < b or (akhir and t >= a):
            v = halus(rentang(t, a, a + .6)) * (1 if akhir else 1 - halus(rentang(t, b - .4, b))); u = k.muat(x, 170 if akhir else 54, k.W * (.80 if akhir else .72), "judul"); rg = (campur(.30, .10, keluar(q)) if akhir else campur(.10, .20, q)) * u; u = min(u, u * k.W * .86 / (k.lebar(x, u, "judul", rg) + 1))
            with k.di(k.W / 2, k.H / 2, skala=1 + .05 * q, kabur=(1 - v) * 10):
                k.teks(x, 0, u * .3, u, "aksen" if akhir else "teks", "judul", a=v, renggang=rg)
                if akhir:
                    L = k.lebar(x, u, "judul", rg); z = bolak(rentang(t, a + .5, a + 1.7)) * 1.4 - .2; X = -L / 2 + L * z; k.teks(x, 0, u * .3, u, "judul", "judul", renggang=rg, cat=k.cat("#fff6dc", v, gradasi=((X - 130, 0), (X + 130, 40), [("#fff6dc", 0), ("#fffdf4", 1), ("#fff6dc", 0)])))
            if akhir: g = keluar(rentang(t, a + .3, a + 1.3)) * k.W * .30; [k.kotak(k.W / 2 - (g if s < 0 else 0), k.H / 2 + u * .85, g, 2.5, k.cat("aksen", .8 * v)) for s in (-1, 1)]
        a = b


# ================================================================ logo & identitas
def _lambang(k, r):
    """lambang bawaan: segi enam dengan jendela di tengah (bukan merek siapa pun)"""
    h = lambda q, a0=30: [(q * math.cos(math.radians(a0 + 60 * i)), q * math.sin(math.radians(a0 + 60 * i))) for i in range(6)]; A, B = h(r), h(r * .56); return [k.jalur(A, True), k.jalur(B, True)] + [k.jalur([A[i], B[i]]) for i in range(6)]
@jenis("logo", teks="NUSA KARYA", semboyan="Dibangun bersama", svg="")
def logo(k, t, d, isi):
    """logo digambar garis demi garis -> terisi -> memantul -> nama terbuka -> kilau. `svg` = data path milik klien (kotak 0..100)"""
    cy = k.H * .42; r = 190; P = _lambang(k, r)
    if isi.get("svg"): p = skia.ParsePath.FromSVGString(isi["svg"]) if hasattr(skia, "ParsePath") else skia.Path(); m = skia.Matrix(); m.setScale(r / 50, r / 50); m.preTranslate(-50, -50); p.transform(m); P = [p]
    g = bolak(rentang(t, .05, 1.0), 3); isi_ = keluar(rentang(t, .85, 1.35)); s_ = 1 + .10 * (pegas(rentang(t, .95, 2.4) * 1.4) - 1) if t > .95 else 1 - .04 * rentang(t, .75, .95)
    z = halus(rentang(t, d - .5, d))
    with k.di(k.W / 2, cy, skala=s_ * (1 + .02 * t / d), a=1 - z):
        if isi_ > 0:
            for i in range(3): q = rentang(t, .9 + i * .08, 1.9 + i * .08); k.bulat(0, 0, r * (.9 + 1.1 * keluar(q)), k.cat("aksen", .30 * (1 - q), garis=5 * (1 - q) + .5))
            k.pendar(lambda c: k.gambar(P[0], c), kuat=.8 * (1 - .6 * rentang(t, 1.2, 2.2)), r=34); k.gambar(P[0], k.cat("aksen", isi_, gradasi=((-r, -r), (r, r), ["aksen", ("aksen", .72)])))
            if len(P) > 1: k.gambar(P[1], k.cat(k.t["latar"][0], isi_)); [k.gambar(p, k.cat(k.t["latar"][0], isi_, garis=9)) for p in P[2:]]
        for i, p in enumerate(P): k.gambar(k.sebagian(p, 0, jepit(g * 1.4 - .4 * i / len(P))), k.cat("aksen", 1 - isi_ * .9, garis=6))
    u = k.muat(isi["teks"], 104, k.W * .74, "judul"); L = k.lebar(isi["teks"], u, "judul"); y = cy + r + 190; x = k.W / 2 - L / 2
    for i, c in enumerate(isi["teks"]):
        q = keluar(rentang(t, 1.25 + i * .035, 1.85 + i * .035)); lw = k.lebar(c, u, "judul")
        with k.potong(x - 10, y - u, lw + 20, u * 1.3): k.teks(c, x, y + (1 - q) * u * 1.2, u, "teks", "judul", "kiri", 1 - z)
        x += lw
    if isi.get("semboyan"): q = keluar(rentang(t, 1.9, 2.6)); k.teks(isi["semboyan"], k.W / 2, y + 74, 38, "redup", a=q * (1 - z), renggang=campur(14, 3, q))


@jenis("identitas", nama="NUSA KARYA", inisial="NK", warna=["#0b3954", "#ff6663", "#e0ff4f", "#bfd7ea"], sifat=["Jujur", "Rapi", "Berani"])
def identitas(k, t, d, isi):
    """brand identity: kisi petak berisi lambang, palet, pola, tipografi yang saling bertukar posisi"""
    C = isi["warna"]; n = 2 if k.tegak else 4; m = 4 if k.tegak else 2; g = 18; tw, th = (k.W - g * (n + 1)) / n, (k.H - g * (m + 1)) / m; k.c.drawPaint(k.cat("#f3f1ec"))
    for i in range(n * m):
        c, r = i % n, i // n; q = keluar(rentang(t, .05 + .09 * ((i * 5) % (n * m)), .75 + .09 * ((i * 5) % (n * m)))); x, y = g + c * (tw + g), g + r * (th + g); w = C[(i * 3 + r) % len(C)]; tua = sum(int(w.lstrip("#")[j:j + 2], 16) for j in (0, 2, 4)) < 400; f = "#ffffff" if tua else "#14181f"
        if q <= 0: continue
        with k.potong(x, y, tw, th * q, 26):
            k.kotak(x, y, tw, th, k.cat(w)); cx, cy = x + tw / 2, y + th / 2; jn = i % 8
            if jn in (0, 5):
                with k.di(cx, cy, putar=(1 - keluar(rentang(t, .5, 1.6))) * -60 + (t * 8 if jn == 5 else 0), skala=min(tw, th) / 620): [k.gambar(p, k.cat(f, garis=14)) for p in _lambang(k, 190)]
            elif jn == 1: u = min(tw, th) * .55; k.teks(isi["inisial"], cx, cy + u * .35, u, f, "tebal")
            elif jn in (2, 7):
                for a in range(-2, 9):
                    for b in range(-1, 12): s_ = tw / 6; k.busur(x + (a + (b % 2) * .5) * s_ + (t * 26) % s_, y + b * s_ * .5, s_ * .42, 180, 180, k.cat(f, .85, garis=s_ * .10))
            elif jn == 3:
                for j, z in enumerate(C): h_ = th / len(C); p = keluar(rentang(t, .7 + j * .1, 1.3 + j * .1)); k.kotak(x, y + j * h_, tw * p, h_ + 1, k.cat(z)); k.teks(z.upper(), x + 26, y + (j + .62) * h_, min(34, h_ * .4), "#ffffff" if sum(int(z.lstrip("#")[q_:q_ + 2], 16) for q_ in (0, 2, 4)) < 400 else "#14181f", "isi", "kiri", p)
            elif jn == 4: j = int(t / 1.1) % len(isi["sifat"]); p = keluar(rentang(t % 1.1, 0, .4)); u = k.muat(isi["sifat"][j], 90, tw * .8, "tebal"); k.teks(isi["sifat"][j], cx, cy + u * .35 + (1 - p) * 60, u, f, "tebal", a=p)
            else: u = k.muat(isi["nama"], 80, tw * .84, "tebal"); k.teks(isi["nama"], cx, cy + u * .3, u, f, "tebal"); k.kotak(cx - tw * .3 * q, cy + u * .7, tw * .6 * q, 5, k.cat(f))


# ================================================================ data
IKON = {}
def _ikon(k, n, x, y, r, w="aksen", u=1.0):
    """ikon garis sederhana yang digambar bertahap (u 0..1)"""
    A = dict(orang=lambda: [k.jalur([(math.cos(a) * .26, -.38 + math.sin(a) * .26) for a in np.linspace(0, 6.283, 24)], True), k.jalur([(-.55, .75), (-.5, .2), (0, .02), (.5, .2), (.55, .75)], lembut=True)],
             uang=lambda: [k.jalur([(-.8, -.45), (.8, -.45), (.8, .45), (-.8, .45)], True), k.jalur([(math.cos(a) * .24, math.sin(a) * .24) for a in np.linspace(0, 6.283, 24)], True)],
             jam=lambda: [k.jalur([(math.cos(a) * .72, math.sin(a) * .72) for a in np.linspace(0, 6.283, 40)], True), k.jalur([(0, -.45), (0, 0), (.32, .2)])],
             rumah=lambda: [k.jalur([(-.8, 0), (0, -.72), (.8, 0)]), k.jalur([(-.58, -.15), (-.58, .7), (.58, .7), (.58, -.15)]), k.jalur([(-.16, .7), (-.16, .22), (.16, .22), (.16, .7)])],
             naik=lambda: [k.jalur([(-.8, .55), (-.25, .05), (.1, .3), (.75, -.5)]), k.jalur([(.3, -.5), (.75, -.5), (.75, -.05)])], daun=lambda: [k.jalur([(-.6, .65), (-.5, -.3), (.65, -.65), (.4, .4), (-.45, .5)], True, True), k.jalur([(-.6, .65), (.25, -.25)])],
             kilat=lambda: [k.jalur([(.15, -.8), (-.45, .12), (0, .12), (-.15, .8), (.45, -.15), (0, -.15)], True)], bola=lambda: [k.jalur([(math.cos(a) * .72, math.sin(a) * .72) for a in np.linspace(0, 6.283, 40)], True), k.jalur([(math.cos(a) * .32, math.sin(a) * .72) for a in np.linspace(0, 6.283, 40)], True), k.jalur([(-.72, 0), (.72, 0)])],
             buku=lambda: [k.jalur([(0, -.45), (-.4, -.62), (-.8, -.5), (-.8, .5), (-.4, .4), (0, .58), (.4, .4), (.8, .5), (.8, -.5), (.4, -.62)], True), k.jalur([(0, -.45), (0, .58)])], tanda=lambda: [k.jalur([(-.6, .05), (-.15, .5), (.65, -.5)])])
    with k.di(x, y, skala=r): [k.gambar(k.sebagian(p, 0, jepit(u * 1.3 - .3 * i)), k.cat(w, garis=.105)) for i, p in enumerate(A.get(n, A["tanda"])())]


@jenis("infografis", judul="Contoh infografis", butir=[["orang", 72, "%", "contoh angka pertama"], ["jam", 3.5, " jam", "contoh angka kedua"], ["uang", 1250, "", "contoh angka ketiga"]])
def infografis(k, t, d, isi):
    _judul(k, t, isi); B = isi["butir"]; n = len(B); a0 = k.H * .20; h = min(360, (k.H * .72) / n) if k.tegak else k.H * .5
    for i, (ik, v, sat, ket) in enumerate(B):
        q = lenting(rentang(t, .45 + i * .28, 1.05 + i * .28), 1.1); z = keluar(rentang(t, .65 + i * .28, 1.9 + i * .28), 3)
        if q <= 0: continue
        w = k.W * .84 if k.tegak else k.W * .88 / n - 24; x = k.W * .08 if k.tegak else k.W * .06 + i * (k.W * .88 / n); y = a0 + i * h if k.tegak else k.H * .28; hh = h - 30
        with k.di(x + w / 2, y + hh / 2, skala=.86 + .14 * q, a=jepit(q * 1.6)):
            k.bayang(-w / 2, -hh / 2, w, hh, 30, .22); k.kotak(-w / 2, -hh / 2, w, hh, k.cat("panel"), 30); k.kotak(-w / 2, -hh / 2 + 34, 8, hh - 68, k.cat("aksen"), 4)
            ix, iy, tx = (-w / 2 + 130, 0, -w / 2 + 250) if k.tegak else (0, -hh * .27, 0); k.bulat(ix, iy, 82, k.cat("aksen", .14)); _ikon(k, ik, ix, iy, 52, u=rentang(t, .7 + i * .28, 1.5 + i * .28)); ra = "kiri" if k.tegak else "tengah"; T = angka(v * z, 0 if float(v).is_integer() else 1) + sat
            u = k.muat(T, 104, w - 300 if k.tegak else w * .8, "tebal"); k.teks(T, tx, (12 if k.tegak else hh * .13), u, "teks", "tebal", ra); k.paragraf(ket, tx, (66 if k.tegak else hh * .27), 33, w - 300 if k.tegak else w * .82, "redup", rata=ra)


@jenis("batang", judul="Contoh diagram batang", data=[["2021", 34], ["2022", 41], ["2023", 38], ["2024", 57], ["2025", 73]], satuan="%", sorot=4)
def batang(k, t, d, isi):
    _judul(k, t, isi); D = isi["data"]; n = len(D); mx = _bulat(max(v for _, v in D) * 1.08); x0, x1, y0, y1 = k.W * .11, k.W * .93, k.H * .24, k.H * .82; so = isi.get("sorot", -1) % n
    for i in range(5): y = campur(y1, y0, i / 4); q = keluar(rentang(t, .2 + i * .05, .8 + i * .05)); k.kotak(x0, y, (x1 - x0) * q, 2, k.cat("garis")); k.teks(angka(mx * i / 4, 0), x0 - 14, y + 9, 26, "redup", rata="kanan", a=q)
    w = (x1 - x0) / n; f = rentang(t, .5 + n * .13 + .9, .5 + n * .13 + 1.3)
    for i, (nm, v) in enumerate(D):
        q = lenting(rentang(t, .45 + i * .13, 1.25 + i * .13), .9); h = max(0, (y1 - y0) * v / mx * q); x = x0 + w * i + w * .17; a = 1 if i == so else campur(1, .45, f); c = "aksen" if i == so else "aksen2"
        k.kotak(x, y1 - h, w * .66, h, k.cat(c, a, gradasi=((x, y1 - h), (x, y1), [c, (c, .62)])), min(14, w * .1)); k.teks(nm, x + w * .33, y1 + 48, min(34, w * .3), "teks" if i == so else "redup"); k.teks(angka(v * jepit(q), 0 if float(v).is_integer() else 1) + isi.get("satuan", ""), x + w * .33, y1 - h - 22, min(48, w * .32) * (1 + .14 * f * (i == so)), "teks", "tebal", a=jepit(q * 2) * a)


def _renggang(Y, jarak, bawah):
    """letak label ujung garis: dekat titiknya, tetapi tidak pernah bertumpuk"""
    o = sorted(range(len(Y)), key=lambda i: -Y[i]); r = list(Y); batas = bawah
    for i in o: r[i] = min(Y[i], batas); batas = r[i] - jarak
    return r


@jenis("garis", judul="Contoh grafik garis", seri=[["A", [12, 18, 15, 26, 31, 29, 44]], ["B", [20, 22, 21, 19, 17, 18, 15]]], label=["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"], satuan="")
def garis(k, t, d, isi):
    _judul(k, t, isi); S = isi["seri"]; N = len(S[0][1]); al = [v for _, q in S for v in q]; lo, hi = min(0, min(al)), _bulat(max(al) * 1.08); x0, x1, y0, y1 = k.W * .11, k.W * .86, k.H * .25, k.H * .80; X = lambda i: campur(x0, x1, i / (N - 1)); Y = lambda v: campur(y1, y0, (v - lo) / (hi - lo)); u = bolak(rentang(t, .5, max(1.6, d * .62)), 2)
    for i in range(5): v = campur(lo, hi, i / 4); q = keluar(rentang(t, .2 + i * .05, .8)); k.kotak(x0, Y(v), (x1 - x0) * q, 2, k.cat("garis")); k.teks(angka(v, 0), x0 - 14, Y(v) + 9, 26, "redup", rata="kanan", a=q)
    for i, l in enumerate(isi.get("label", [])): k.teks(l, X(i), y1 + 48, 28, "redup", a=rentang(u * (N - 1), i - .6, i))
    LB = []
    for j, (nm, V) in enumerate(S):
        c = ("aksen", "aksen2", "teks")[j % 3]; p = k.jalur([(X(i), Y(v)) for i, v in enumerate(V)], lembut="data"); xu = campur(x0, x1, u)
        with k.potong(x0, y0 - 60, xu - x0, y1 - y0 + 60):
            q = skia.Path(p); q.lineTo(x1, y1); q.lineTo(x0, y1); q.close()
            if j == 0: k.gambar(q, k.cat(c, .9, gradasi=((0, y0), (0, y1), [(c, .34), (c, 0)])))
            k.gambar(p, k.cat(c, .35, garis=16, kabur=10)); k.gambar(p, k.cat(c, garis=7))
        i = u * (N - 1); a = int(min(N - 2, i)); v = campur(V[a], V[a + 1], i - a); yy = Y(v)
        for z in np.linspace(0, 1, 60):          # titik ujung menempel tepat di kurva lembut
            (xx, yq), _ = k.titik_jalur(p, z)
            if xx >= xu - 6: yy = yq; break
        k.bulat(xu, yy, 24 + 5 * math.sin(t * 5), k.cat(c, .25)); k.bulat(xu, yy, 11, k.cat(c)); LB.append([yy, c, angka(v) + isi.get("satuan", ""), nm])
    for y, (_, c, v, nm) in zip(_renggang([q[0] for q in LB], 76, y1 - 34), LB): k.teks(v, xu + 26, y + 4, 40, c, "tebal", "kiri"); k.teks(nm, xu + 26, y + 38, 25, "redup", rata="kiri")


@jenis("donat", judul="Contoh komposisi", data=[["Kebutuhan", 50], ["Tabungan", 30], ["Keinginan", 20]], satuan="%")
def donat(k, t, d, isi):
    _judul(k, t, isi); D = isi["data"]; tot = sum(v for _, v in D); r = min(k.W, k.H) * .27; cx, cy = (k.W / 2, k.H * .43) if k.tegak else (k.W * .32, k.H * .54); C = ["aksen", "aksen2", "teks", "redup"]; a0 = -90; u = bolak(rentang(t, .4, 1.9), 3); fok = int(rentang(t, 2.0, d - .4) * len(D) * .999) if t > 2 else -1
    for i, (nm, v) in enumerate(D):
        s_ = 360 * v / tot; sp = jepit((u * 360 - (a0 + 90)) / s_) * s_; q = halus(rentang(t, 2.0, 2.25)) if i == fok else 0; m = math.radians(a0 + s_ / 2)
        if sp > 0: k.busur(cx + 16 * q * math.cos(m), cy + 16 * q * math.sin(m), r, a0 + 1.2, max(.1, sp - 2.4), k.cat(C[i % 4], garis=r * (.36 + .05 * q), ujung="rata"))
        y = (k.H * .70 + i * 88) if k.tegak else k.H * .40 + i * 110; x = k.W * .16 if k.tegak else k.W * .60; z = keluar(rentang(t, .8 + i * .2, 1.4 + i * .2)); k.kotak(x + (1 - z) * 60, y - 34, 44, 44, k.cat(C[i % 4], z), 10); k.teks(nm, x + 70 + (1 - z) * 60, y, 40, "teks", rata="kiri", a=z); k.teks(angka(v * z) + isi.get("satuan", ""), k.W * .86, y, 46, "teks", "tebal", "kanan", z); a0 += s_
    i = max(0, fok); k.teks(angka(D[i][1]) + isi.get("satuan", ""), cx, cy + 26, r * .42, "teks", "tebal", a=rentang(t, 1.5, 1.9))


def _lilin(isi):
    if isi.get("lilin"): return [tuple(q) for q in isi["lilin"]]
    g = np.random.default_rng(int(isi.get("benih", 7))); h = float(isi.get("awal", 100)); O = []; arah = isi.get("arah", [1, 1, .3, -2.4, -.4])
    for i in range(int(isi.get("jumlah", 34))): v = arah[min(len(arah) - 1, i * len(arah) // int(isi.get("jumlah", 34)))]; b = h * (1 + .006 * v + g.normal(0, .009)); O.append((h, max(h, b) * (1 + abs(g.normal(0, .006))), min(h, b) * (1 - abs(g.normal(0, .006))), b)); h = b
    return O
@jenis("pasar", judul="CONTOH INDEKS", benih=7, jumlah=34, awal=7200, arah=[1, 1.4, .2, -3.2, -1], peringatan="SIMULASI")
def pasar(k, t, d, isi):
    """grafik finansial (candlestick + volume + garis harga). `lilin: [[buka, tinggi, rendah, tutup]]` = data nyata; tanpa itu data acak dan wajib diberi tanda SIMULASI"""
    L = _lilin(isi); n = len(L); u = rentang(t, .3, d - .7) * n; x0, x1, y0, y1 = k.W * .05, k.W * .80, k.H * .26, k.H * .70; j = max(1, min(n, math.ceil(u))); tam = 22 if k.tegak else 34; geser = max(0, u - tam); vis = L[max(0, int(geser) - 1):j]; lo, hi = 1e18, -1e18
    def bat(m): q = L[max(0, m - tam):max(4, m)]; return min(c[2] for c in q), max(c[1] for c in q)
    a, b = bat(j), bat(max(1, j - 1)); w_ = halus(u - (j - 1)); lo, hi = campur(b[0], a[0], w_), campur(b[1], a[1], w_); s_ = (hi - lo) * .10; lo -= s_; hi += s_; Y = lambda v: campur(y1, y0, (v - lo) / (hi - lo)); w = (x1 - x0) / tam; N_, T_ = "#22c58b", "#e5383b"
    for i in range(6): v = campur(lo, hi, i / 5); k.kotak(x0, Y(v), x1 - x0, 1.5, k.cat("garis", .8)); k.teks(angka(v, 0), x1 + 16, Y(v) + 9, 27, "redup", "ramping", "kiri")
    with k.potong(x0, y0 - 50, x1 - x0 + 4, k.H * .9 - y0):
        for i in range(max(0, int(geser) - 1), j):
            o, h, l, c = L[i]; q = jepit(u - i); cc = campur(o, c, halus(q)); hh, ll = campur(max(o, cc), h, q), campur(min(o, cc), l, q); x = x0 + (i - geser + .5) * w; W_ = N_ if cc >= o else T_; k.kotak(x - 1.6, Y(hh), 3.2, max(1, Y(ll) - Y(hh)), k.cat(W_)); k.kotak(x - w * .33, Y(max(o, cc)), w * .66, max(3, abs(Y(o) - Y(cc))), k.cat(W_), 3); v = (.25 + 5 * abs(c - o) / o * 10) * q; k.kotak(x - w * .33, k.H * .80 - 90 * min(1.3, v), w * .66, 90 * min(1.3, v), k.cat(W_, .45))
    c = campur(L[j - 1][0], L[j - 1][3], halus(jepit(u - j + 1))); aw = L[0][0]; pr = (c / aw - 1) * 100; W_ = N_ if pr >= 0 else T_; k.kotak(x0, Y(c), x1 - x0, 2, k.cat(W_, .8)); k.kotak(x1 + 6, Y(c) - 27, k.W * .17, 54, k.cat(W_), 8); k.teks(angka(c, 0), x1 + 6 + k.W * .085, Y(c) + 12, 34, "#ffffff", "sempit")
    k.teks(isi["judul"], x0, k.H * .13, 44, "redup", "sempit", "kiri", renggang=3); k.teks(angka(c, 1), x0, k.H * .13 + 100, 98, "teks", "sempit", "kiri"); L_ = k.lebar(angka(c, 1), 98, "sempit"); q = f"{'+' if pr >= 0 else '−'}{angka(abs(pr), 2)}%"; k.teks(q, x0 + L_ + 34, k.H * .13 + 96, 52, W_, "sempit", "kiri")
    if isi.get("peringatan") or not isi.get("lilin"): k.teks(isi.get("peringatan") or "SIMULASI", k.W * .95, k.H * .13, 26, "redup", rata="kanan", a=.8, renggang=4)


@jenis("dasbor", judul="Ringkasan contoh", kpi=[["Pesanan", 1284, ""], ["Selesai", 96.4, "%"], ["Rata-rata", 18, " mnt"], ["Keluhan", 12, ""]], tren=[22, 28, 25, 34, 38, 36, 47, 52], bagian=[["Kota", 48], ["Desa", 31], ["Luar", 21]])
def dasbor(k, t, d, isi):
    """dashboard: kartu KPI, area tren, donat, batang mendatar — tersusun lalu data mengalir masuk"""
    m = k.W * .05; w = k.W - 2 * m; n = len(isi["kpi"]); kol = 2 if k.tegak else 4; hK = 210; y = k.H * .10
    k.teks(isi["judul"], m, y, 54, "teks", "judul", "kiri", keluar(rentang(t, 0, .5))); k.bulat(k.W - m - 16, y - 18, 9 + 3 * math.sin(t * 5), k.cat("aksen", .9)); y += 50
    def panel(x, y, w, h, i, f):
        q = keluar(rentang(t, .15 + i * .1, .8 + i * .1))
        if q > 0:
            with k.di(x, y + (1 - q) * 70, a=q): k.bayang(0, 0, w, h, 26, .20); k.kotak(0, 0, w, h, k.cat("panel"), 26); k.kotak(0, 0, w, h, k.cat("garis", garis=2), 26); f(w, h, rentang(t, .5 + i * .1, 2.0 + i * .1))
    for i, (nm, v, sat) in enumerate(isi["kpi"]):
        ww = (w - 24 * (kol - 1)) / kol
        def f(w_, h_, u, nm=nm, v=v, sat=sat, i=i):
            k.teks(nm, 32, 54, 28, "redup", rata="kiri"); T = angka(v * keluar(u), 0 if float(v).is_integer() else 1) + sat; k.teks(T, 32, 132, k.muat(T, 72, w_ - 60, "tebal"), "teks", "tebal", "kiri"); P = [(32 + j * (w_ - 64) / 11, 178 - 26 * acak(i, j) * (.5 + .5 * j / 11)) for j in range(12)]; k.gambar(k.sebagian(k.jalur(P, lembut=True), 0, keluar(u)), k.cat("aksen" if i % 2 == 0 else "aksen2", garis=5))
        panel(m + (i % kol) * (ww + 24), y + (i // kol) * (hK + 24), ww, hK, i, f)
    y += math.ceil(n / kol) * (hK + 24); hB = k.H * .92 - y; T = isi["tren"]
    def tren(w_, h_, u):
        k.teks("Tren", 32, 56, 30, "redup", rata="kiri"); hi = max(T) * 1.1; P = [(40 + i * (w_ - 80) / (len(T) - 1), h_ - 40 - (h_ - 130) * v / hi) for i, v in enumerate(T)]; p = k.jalur(P, lembut="data")
        with k.potong(0, 0, 40 + (w_ - 80) * bolak(u, 2), h_): q = skia.Path(p); q.lineTo(P[-1][0], h_ - 40); q.lineTo(P[0][0], h_ - 40); q.close(); k.gambar(q, k.cat("aksen", gradasi=((0, 60), (0, h_), [("aksen", .45), ("aksen", 0)]))); k.gambar(p, k.cat("aksen", garis=6))
    def bagian(w_, h_, u):
        B = isi["bagian"]; k.teks("Bagian", 32, 56, 30, "redup", rata="kiri"); r = min(w_ * .17, h_ * .30); a0 = -90; tot = sum(v for _, v in B)
        for i, (nm, v) in enumerate(B): sp = 360 * v / tot * keluar(u); c = ("aksen", "aksen2", "teks")[i % 3]; k.busur(w_ * .28, h_ * .56, r, a0, max(.1, sp - 3), k.cat(c, garis=r * .34, ujung="rata")); a0 += sp; k.bulat(w_ * .56, h_ * .38 + i * 58, 10, k.cat(c)); k.teks(f"{nm}  {angka(v * keluar(u), 0)}%", w_ * .56 + 28, h_ * .38 + 11 + i * 58, 32, "teks", rata="kiri")
    if k.tegak: panel(m, y, w, hB * .52, n, tren); panel(m, y + hB * .52 + 24, w, hB * .48 - 24, n + 1, bagian)
    else: panel(m, y, w * .6, hB, n, tren); panel(m + w * .6 + 24, y, w * .4 - 24, hB, n + 1, bagian)


# ================================================================ antarmuka
@jenis("ui", judul="Dompetku", saldo="Rp2.450.000", daftar=[["Kopi pagi", "-Rp18.000"], ["Gaji", "+Rp4.200.000"], ["Listrik", "-Rp210.000"]], tombol="Kirim", hasil="Terkirim")
def ui(k, t, d, isi):
    """UI/UX: ponsel masuk, isi tersusun, jari mengetuk tombol, halaman berganti, tanda berhasil"""
    q = keluar(rentang(t, 0, .9)); h = k.H * .78 if k.tegak else k.H * .90; w = h * .485; tk = d * .52; z = bolak(rentang(t, tk + .12, tk + .62), 3)
    with k.di(k.W / 2, k.H / 2 + (1 - q) * k.H * .7 + 8 * math.sin(t * .9), putar=(1 - q) * 9 - 1.2 * math.sin(t * .6)):
        k.bayang(-w / 2, -h / 2, w, h, w * .13, .45, 50, 36); k.kotak(-w / 2 - 9, -h / 2 - 9, w + 18, h + 18, k.cat("#2a2d33"), w * .145); k.kotak(-w / 2, -h / 2, w, h, k.cat("#0b0c10"), w * .13); b = w * .028
        with k.potong(-w / 2 + b, -h / 2 + b, w - 2 * b, h - 2 * b, w * .11), k.di(-w / 2 + b, -h / 2 + b, skala=(w - 2 * b) / 500):
            A = "#f4f5f8"; hh = (h - 2 * b) / ((w - 2 * b) / 500); G = "#1d2433"; M = "#8a93a5"; ax = k.t["aksen"]; k.kotak(0, 0, 500, hh, k.cat(A))
            with k.di(-500 * .28 * z, 0):
                k.teks(isi["judul"], 36, 112, 40, G, "tebal", "kiri"); e = keluar(rentang(t, .55, 1.1)); k.kotak(28, 150 + (1 - e) * 60, 444, 200, k.cat(ax, e, gradasi=((28, 150), (472, 350), [ax, (ax, .70)])), 30); k.teks("Saldo", 60, 212 + (1 - e) * 60, 25, "#ffffff", rata="kiri", a=.85 * e); k.teks(isi["saldo"], 60, 286 + (1 - e) * 60, k.muat(isi["saldo"], 54, 380, "tebal"), "#ffffff", "tebal", "kiri", e)
                for i, (n, v) in enumerate(isi["daftar"]): e = keluar(rentang(t, .8 + i * .12, 1.4 + i * .12)); y = 392 + i * 108 + (1 - e) * 50; k.kotak(28, y, 444, 92, k.cat("#ffffff", e), 22); k.bulat(76, y + 46, 25, k.cat(ax, .18 * e)); k.teks(n[0], 76, y + 56, 28, ax, "tebal", a=e); k.teks(n, 118, y + 56, 27, G, rata="kiri", a=e); k.teks(v, 452, y + 56, 26, "#17a673" if v.startswith("+") else G, "tebal", "kanan", e)
                te = 1 - .06 * math.sin(math.pi * rentang(t, tk - .1, tk + .16)); e = lenting(rentang(t, 1.3, 1.8), 1.0)
                with k.di(250, hh - 110, skala=max(0, e) * te): k.kotak(-222, -46, 444, 92, k.cat(ax), 46); k.teks(isi["tombol"], 0, 13, 36, "#ffffff", "tebal")
            if t > tk: r = rentang(t, tk, tk + .5); k.bulat(250, hh - 110, 260 * keluar(r), k.cat("#ffffff", .35 * (1 - r)))
            if z > 0:
                with k.di(500 * (1 - z), 0):
                    k.kotak(0, 0, 500, hh, k.cat("#ffffff")); e = pegas(rentang(t, tk + .55, tk + 1.8) * 1.2); k.bulat(250, hh * .42, 104 * jepit(e, 0, 1.2), k.cat("#17a673")); p = k.jalur([(200, hh * .42 + 4), (236, hh * .42 + 40), (304, hh * .42 - 36)]); k.gambar(k.sebagian(p, 0, keluar(rentang(t, tk + .85, tk + 1.25))), k.cat("#ffffff", garis=17)); k.teks(isi["hasil"], 250, hh * .42 + 200, 48, G, "tebal", a=rentang(t, tk + 1.0, tk + 1.4))
        with k.di(-w / 2 + b, -h / 2 + b, skala=(w - 2 * b) / 500):          # penunjuk ketukan
            u = bolak(rentang(t, tk - .9, tk - .1), 3); hh = (h - 2 * b) / ((w - 2 * b) / 500); a = rentang(t, tk - .9, tk - .6) * (1 - rentang(t, tk + .3, tk + .6)); x, y = campur(430, 262, u), campur(hh * .62, hh - 104, u) - 40 * math.sin(math.pi * u); s_ = 1 - .22 * math.sin(math.pi * rentang(t, tk - .1, tk + .16)); k.bulat(x, y, 34 * s_, k.cat("#1d2433", .30 * a)); k.bulat(x, y, 34 * s_, k.cat("#ffffff", .9 * a, garis=4))


@jenis("hud", judul="PEMINDAIAN", sasaran="OBJEK 07", data=[["JARAK", 128, " m"], ["LAJU", 42, " km/j"], ["SINYAL", 87, "%"]])
def hud(k, t, d, isi):
    """HUD: cincin berputar berlawanan, sapuan radar, bidik mengunci, angka hidup"""
    cx, cy = k.W / 2, k.H * .46; R = min(k.W, k.H) * .36; m = keluar(rentang(t, .1, 1.0))
    for i in range(0, int(k.H), 6): k.kotak(0, i, k.W, 1, k.cat("#000000", .16))
    for i in range(int(k.W // 90) + 1): k.kotak(i * 90, 0, 1, k.H, k.cat("aksen", .06))
    for i in range(int(k.H // 90) + 1): k.kotak(0, i * 90, k.W, 1, k.cat("aksen", .06))
    for i, (r, lj, g, pt) in enumerate(((1.0, 14, 3, (4, 16)), (.90, -22, 10, (R * .5, R * .22)), (.74, 34, 3, (60, 14, 6, 14)), (.60, -48, 6, (R * .3, R * .9)), (.44, 20, 2, (2, 9)))):
        with k.di(cx, cy, putar=lj * t + (1 - m) * 90 * (-1) ** i, skala=campur(1.5, 1, keluar(rentang(t, .05 * i, .8 + .05 * i)))): k.bulat(0, 0, R * r, k.cat("aksen", .75 * m, garis=g, putus=(pt, 0), ujung="rata"))
    sp = (t * 95) % 360
    for i in range(26): k.busur(cx, cy, R * .30, sp - i * 2.4, 2.6, k.cat("aksen", .32 * (1 - i / 26) * m, garis=R * .56, ujung="rata"))
    kn = bolak(rentang(t, d * .30, d * .30 + .7), 3); px = cx + campur(R * .55 * math.cos(t * 1.4), R * .30, kn); py = cy + campur(R * .45 * math.sin(t * 1.9), -R * .22, kn); s_ = campur(150, 74, kn); W_ = "aksen2" if kn > .95 else "aksen"
    for a in (-1, 1):
        for b in (-1, 1): k.gambar(k.jalur([(px + a * s_, py + b * s_ * .55), (px + a * s_, py + b * s_), (px + a * s_ * .55, py + b * s_)]), k.cat(W_, m, garis=5))
    k.bulat(px, py, 9 + 4 * math.sin(t * 9), k.cat(W_, m))
    if kn > .9: z = keluar(rentang(t, d * .3 + .65, d * .3 + 1.1)); k.gambar(k.sebagian(k.jalur([(px + s_, py - s_), (px + s_ + 60, py - s_ - 70), (min(k.W * .95, px + s_ + 300), py - s_ - 70)]), 0, z), k.cat("aksen2", garis=3)); k.teks(isi["sasaran"], px + s_ + 66, py - s_ - 86, 38, "aksen2", "sempit", "kiri", z)
    k.teks(isi["judul"], k.W * .06, k.H * .085, 48, "aksen", "sempit", "kiri", m, renggang=8); k.teks(("TERKUNCI" if kn > .95 else "MENCARI"), k.W * .94, k.H * .085, 34, W_, "sempit", "kanan", m * (1 if kn > .95 or (t * 3) % 1 < .6 else .3))
    for i, (n, v, sat) in enumerate(isi["data"]):
        w = k.W * .88 / len(isi["data"]); x = k.W * .06 + i * w; y = k.H * .86; q = keluar(rentang(t, .5 + i * .15, 1.2 + i * .15)); v_ = v * q + (.012 * v * math.sin(t * 6 + i * 2) if q >= 1 else 0); k.teks(n, x, y, 27, "redup", "sempit", "kiri", q, renggang=4); k.teks(angka(v_, 0) + sat, x, y + 66, 60, "teks", "sempit", "kiri", q); k.kotak(x, y + 88, (w - 40), 6, k.cat("garis")); k.kotak(x, y + 88, (w - 40) * jepit(q * (.45 + .4 * acak(i, 9)) + .03 * math.sin(t * 4 + i)), 6, k.cat("aksen"))


# ================================================================ bentuk, partikel, abstrak
def _poli(n, r, a0=0, m=72, bintang=0.0):
    O = []
    for i in range(m): a = 2 * math.pi * i / m; f = 1.0 if n > 12 else math.cos(math.pi / n) / math.cos((a % (2 * math.pi / n)) - math.pi / n); f *= 1 - bintang * (.5 - .5 * math.cos(n * a)); O.append((r * f * math.cos(a + a0), r * f * math.sin(a + a0)))
    return O
@jenis("bentuk")
def bentuk(k, t, d, isi):
    """shape animation: lingkaran -> persegi -> segitiga -> bintang, dengan ancang-ancang, regangan, dan pecahan warna"""
    U = [(99, 0, 0), (4, math.pi / 4, 0), (3, -math.pi / 2, 0), (5, -math.pi / 2, .42), (99, 0, 0)]; sg = d / (len(U) - 1); i = min(len(U) - 2, int(t / sg)); u = (t - i * sg) / sg; q = bolak(rentang(u, .22, .72), 4); cx, cy = k.W / 2, k.H / 2; r = min(k.W, k.H) * .27; C = ["aksen", "aksen2", "teks"]
    A, B = _poli(*U[i][:1], r, U[i][1], bintang=U[i][2]), _poli(*U[i + 1][:1], r, U[i + 1][1], bintang=U[i + 1][2]); v = math.sin(math.pi * q); an = -.08 * math.sin(math.pi * rentang(u, .06, .26)); lp = .10 * math.exp(-7 * max(0, u - .72)) * math.sin(26 * max(0, u - .72))
    for j in range(10): p = rentang(u, .50 + .01 * j, .98); a = 2 * math.pi * j / 10 + i; R = r * campur(1.0, 2.1, keluar(p)); k.gambar(k.jalur([(cx + R * math.cos(a), cy + R * math.sin(a)), (cx + (R + 70 * (1 - p)) * math.cos(a), cy + (R + 70 * (1 - p)) * math.sin(a))]), k.cat(C[j % 3], (0 < p < 1) * (1 - p), garis=9))
    for j, g in enumerate((.16, .08, 0)):          # lapisan warna menyusul: overlap
        qq = bolak(rentang(u - g, .22, .72), 4); P = [(campur(a[0], b[0], qq), campur(a[1], b[1], qq)) for a, b in zip(A, B)]
        with k.di(cx, cy, putar=180 * qq * (1 if i % 2 else -1), skala=(1 + an + lp) * (1 + .16 * (2 - j)), skala_y=(1 + an - lp) * (1 + .16 * (2 - j))): k.gambar(k.jalur(P, True), k.cat(C[2 - j], .22 + .39 * j if j < 2 else 1))


@jenis("geometri")
def geometri(k, t, d, isi):
    """pola geometri: petak seperempat lingkaran berputar bergelombang dari tengah"""
    s_ = 180; nx, ny = int(k.W // s_) + 2, int(k.H // s_) + 2; ox, oy = (k.W - nx * s_) / 2, (k.H - ny * s_) / 2; C = ["aksen", "aksen2", "teks", "panel"]
    for j in range(ny):
        for i in range(nx):
            dx, dy = i - (nx - 1) / 2, j - (ny - 1) / 2; f = math.hypot(dx, dy) * .16; u = (t - f) / 1.5; n = math.floor(u); q = n + bolak(rentang(u - n, .1, .62), 4); m = keluar(rentang(t, f * .7, f * .7 + .6)); h = (i * 7 + j * 13) % 4
            with k.di(ox + (i + .5) * s_, oy + (j + .5) * s_, putar=90 * q + 90 * h, skala=m), k.potong(-s_ / 2, -s_ / 2, s_ + .6, s_ + .6): k.kotak(-s_ / 2, -s_ / 2, s_ + 1, s_ + 1, k.cat(C[(h + 3) % 4], .9)); k.bulat(-s_ / 2, -s_ / 2, s_ * .98, k.cat(C[h])); k.bulat(-s_ / 2, -s_ / 2, s_ * .52, k.cat(C[(h + 2) % 4]))


@lru_cache(maxsize=4)
def _sasar(teks, W, H, n):
    k = Kanvas(int(W), int(H)); k.c.clear(skia.ColorBLACK); u = k.muat(teks, 400, k.W * .86, "judul"); k.teks(teks, k.W / 2, k.H / 2 + u * .33, u, "#ffffff", "judul"); y, x = np.nonzero(k.px[..., 0] > 128); g = np.random.default_rng(3); i = g.choice(len(x), n); return np.stack([x[i] / k.r, y[i] / k.r], 1), g.random((n, 6))
@jenis("partikel", teks="GENESIS")
def partikel(k, t, d, isi):
    """partikel berkumpul membentuk teks lalu tertiup"""
    n = int(isi.get("jumlah", 5200)); P, g = _sasar(isi["teks"], k.pw, k.ph, n); th = g[:, 0] * 6.283; R = max(k.W, k.H) * (.35 + .5 * g[:, 1]); A = np.stack([k.W / 2 + R * np.cos(th + t * .25), k.H / 2 + R * np.sin(th + t * .25)], 1)
    q = np.clip((t - .1 - .9 * g[:, 2]) / 1.4, 0, 1); q = 1 - (1 - q) ** 4; lengkung = np.sin(np.pi * q)[:, None] * np.stack([-(P - A)[:, 1], (P - A)[:, 0]], 1) * .22; X = A + (P - A) * q[:, None] + lengkung; X += np.stack([np.sin(t * 2 + g[:, 3] * 50), np.cos(t * 1.7 + g[:, 4] * 50)], 1) * 1.6
    w = np.clip((t - (d - 1.3) - .6 * (P[:, 0] / k.W)) / .9, 0, 1); X += np.stack([420 * w ** 2 * (.6 + g[:, 3]), (-160 + 260 * g[:, 4]) * w ** 1.5], 1); al = (1 - w) * np.clip(t * 2, 0, 1)
    for warna, m in (("aksen", g[:, 5] < .6), ("teks", (g[:, 5] >= .6) & (g[:, 5] < .9)), ("aksen2", g[:, 5] >= .9)):
        for lo in (.25, .5, .75, 1.0):
            pil = m & (al > lo - .25) & (al <= lo + 1e-6)
            if pil.any(): k.c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, [skia.Point(float(a), float(b)) for a, b in X[pil]], k.cat(warna, lo, garis=4.2))


@jenis("abstrak")
def abstrak(k, t, d, isi):
    """pita cahaya mengalir pada medan gelombang, berlapis kedalaman"""
    for j in range(int(isi.get("pita", 30))):
        z = j / 29; y0 = campur(k.H * .12, k.H * .88, z); f = 1.2 + .9 * math.sin(j * .37); P = [(x, y0 + 120 * math.sin(x / k.W * 4.2 * f + t * .8 + j * .21) + 70 * math.sin(x / k.W * 9 - t * 1.1 + j * .5) * math.sin(t * .3 + j * .1)) for x in np.linspace(-40, k.W + 40, 26)]; c = ("aksen", "aksen2", "teks")[0 if j % 5 else 1 if j % 10 else 2]; p = k.jalur(P, lembut=True); u = keluar(rentang(t, j * .02, 1.4 + j * .02)); p = k.sebagian(p, 0, u) if u < 1 else p; g = 2 + 9 * (.5 + .5 * math.sin(j * .9 + t * .6)); k.gambar(p, k.cat(c, .16, garis=g * 4, kabur=16, campuran="Screen")); k.gambar(p, k.cat(c, .35 + .5 * abs(math.sin(j * .33 + t * .25)), garis=g, campuran="Screen"))


# ================================================================ diagram, peta, waktu, teknis
@jenis("diagram", judul="Contoh alur", simpul=[["ide", "Ide", .5, .24], ["riset", "Riset", .24, .42], ["naskah", "Naskah", .76, .42], ["produksi", "Produksi", .5, .60], ["tayang", "Tayang", .5, .78]], panah=[["ide", "riset"], ["ide", "naskah"], ["riset", "produksi"], ["naskah", "produksi"], ["produksi", "tayang"]])
def diagram(k, t, d, isi):
    """diagram simpul-panah: tumbuh berurutan, lalu aliran berjalan di garisnya. Letak simpul = pecahan layar"""
    _judul(k, t, isi); S = {s[0]: (s[1], s[2] * k.W, s[3] * k.H, i) for i, s in enumerate(isi["simpul"])}; lg = min(.42, (d - 1.6) / max(1, len(S))); mul = {a: .4 + i * lg for a, (_, _, _, i) in S.items()}
    for a, b in isi["panah"]:
        _, x0, y0, _ = S[a]; _, x1, y1, _ = S[b]; dy = (y1 - y0) * .5; p = skia.Path(); p.moveTo(x0, y0 + 56); p.cubicTo(x0, y0 + 56 + dy * .6, x1, y1 - 56 - dy * .6, x1, y1 - 66) if abs(y1 - y0) > 90 else p.lineTo(x1, y1); q = bolak(rentang(t, mul[b] - .32, mul[b] + .12), 3); k.gambar(k.sebagian(p, 0, q), k.cat("garis" if q >= 1 else "aksen", garis=7))
        if q >= 1:
            z = ((t - mul[b]) * .55) % 1; (x, y), _ = k.titik_jalur(p, z); k.bulat(x, y, 20, k.cat("aksen", .35, kabur=9)); k.bulat(x, y, 9, k.cat("aksen")); (x, y), h = k.titik_jalur(p, 1)
            with k.di(x, y, putar=h): k.gambar(k.jalur([(-20, -13), (2, 0), (-20, 13)]), k.cat("garis", garis=7))
    for a, (nm, x, y, i) in S.items():
        q = lenting(rentang(t, mul[a], mul[a] + .5), 1.5); w = max(210, k.lebar(nm, 40, "tebal") + 90)
        if q > 0:
            with k.di(x, y, skala=q): k.bayang(-w / 2, -54, w, 108, 54, .25, 18, 8); k.kotak(-w / 2, -54, w, 108, k.cat("panel"), 54); k.kotak(-w / 2, -54, w, 108, k.cat("aksen", garis=5), 54); k.teks(nm, 0, 14, 40, "teks", "tebal")


@lru_cache(maxsize=1)
def _dunia():
    """Natural Earth (domain publik) lewat paket world-atlas: [(nama, [cincin Nx2 lon/lat])]"""
    J = json.loads((SINI.parent / "data" / "negara-50m.json").read_text()); s_, g = J["transform"]["scale"], J["transform"]["translate"]; A = [np.cumsum(np.array(a), 0) * s_ + g for a in J["arcs"]]
    def cincin(R): return np.concatenate([(A[i] if i >= 0 else A[~i][::-1])[(1 if j else 0):] for j, i in enumerate(R)])
    def sambung(c): j = np.diff(c[:, 0]); c = c.copy(); c[1:, 0] -= 360 * np.cumsum(np.round(j / 360)); return c          # tidak meloncat di garis 180 derajat
    O = []
    for q in J["objects"]["countries"]["geometries"]:
        P = q.get("arcs") or []; P = [P] if q["type"] == "Polygon" else P; O.append((q["properties"]["name"], [sambung(cincin(r)) for p in P for r in p]))
    return O
@jenis("peta", judul="Contoh rute", fokus=[[95, -11], [141, 8]], sorot=["Indonesia"], titik=[["Jakarta", 106.8, -6.2], ["Batam", 104.0, 1.1], ["Makassar", 119.4, -5.1], ["Jayapura", 140.7, -2.5]], rute=[[0, 1], [0, 2], [2, 3]])
def peta(k, t, d, isi):
    """peta dunia -> mendekat ke fokus; negara disorot, titik muncul, rute melengkung dengan penanda berjalan. Batas negara: Natural Earth 1:50m"""
    M = lambda la: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(max(-80, min(80, la))) / 2))); (a0, b0), (a1, b1) = isi["fokus"]; z = bolak(rentang(t, .5, 2.0), 3); cx, cy = campur(20, (a0 + a1) / 2, z), campur(M(18), (M(b0) + M(b1)) / 2, z); s0 = k.W / 330 if not k.tegak else k.W / 200; s1 = min(k.W * .90 / (a1 - a0), k.H * .62 / (M(b1) - M(b0))); s_ = math.exp(campur(math.log(s0), math.log(s1), z)) * (1 + .04 * rentang(t, 2, d)); oy = k.H * .52; XY = lambda lo, la: ((lo - cx) * s_ + k.W / 2, oy - (M(la) - cy) * s_)
    for i in range(-180, 181, 10): k.kotak(*XY(i, 80), 1, k.H * 9, k.cat("garis", .5)) if s_ > 6 else None
    for nm, R in _dunia():
        sr = nm in isi.get("sorot", []); p = skia.Path()
        for r in R:
            if r[:, 0].max() * s_ - cx * s_ + k.W / 2 < 0 or r[:, 0].min() * s_ - cx * s_ + k.W / 2 > k.W or len(r) < 4: continue
            q = [XY(*v) for v in (r if s_ > 9 else r[::3])]
            if len(q) > 2: p.addPath(k.jalur(q, True))
        if sr: h = halus(rentang(t, 1.5, 2.2)); k.gambar(p, k.cat("aksen", .5 * h, kabur=16)); k.gambar(p, k.cat("panel")); k.gambar(p, k.cat("aksen", .85 * h)); k.gambar(p, k.cat("teks", .5 * h, garis=1.5))
        else: k.gambar(p, k.cat("garis", .75)); k.gambar(p, k.cat("redup", .45, garis=1.4))
    T = [XY(a, b) for _, a, b in isi.get("titik", [])]
    for i, (a, b) in enumerate(isi.get("rute", [])):
        (x0, y0), (x1, y1) = T[a], T[b]; p = skia.Path(); p.moveTo(x0, y0); p.quadTo((x0 + x1) / 2, min(y0, y1) - .32 * math.hypot(x1 - x0, y1 - y0) - 20, x1, y1); q = bolak(rentang(t, 2.4 + i * .5, 3.3 + i * .5), 2); k.gambar(k.sebagian(p, 0, q), k.cat("teks", garis=5, putus=((16, 12), -t * 40)))
        if q > 0: (x, y), h = k.titik_jalur(p, q if q < 1 else ((t - 3.3 - i * .5) * .4) % 1); k.bulat(x, y, 11, k.cat("aksen2")); k.bulat(x, y, 22, k.cat("aksen2", .35, kabur=8))
    for i, ((x, y), (nm, *_)) in enumerate(zip(T, isi.get("titik", []))):
        q = lenting(rentang(t, 2.0 + i * .22, 2.5 + i * .22), 2)
        if q > 0:
            g = (t * .8 + i * .3) % 1; k.bulat(x, y, 14 + 46 * g, k.cat("teks", .5 * (1 - g), garis=3)); k.bulat(x, y, 13 * q, k.cat("teks")); k.bulat(x, y, 7 * q, k.cat("aksen2")); w = k.lebar(nm, 32, "tebal") + 36; ka = x + w + 30 > k.W
            with k.di(x + (-(w + 24) if ka else 24), y - 62, a=jepit(q)): k.kotak(0, 0, w, 50, k.cat(k.t["latar"][0], .85), 12); k.teks(nm, 18, 36, 32, "teks", "tebal", "kiri")
    _judul(k, t, isi)


@jenis("waktu", judul="Contoh lini masa", butir=[["2019", "Ide pertama ditulis di buku catatan"], ["2021", "Tim kecil terbentuk"], ["2023", "Karya pertama selesai"], ["2025", "Ribuan orang menonton"]])
def waktu(k, t, d, isi):
    """timeline: kamera menyusuri garis waktu, berhenti di tiap peristiwa"""
    B = isi["butir"]; n = len(B); sg = (d - .4) / n; i = min(n - 1, int(t / sg)); u = i + (bolak(rentang(t - i * sg, sg * .62, sg), 3) if i < n - 1 else 0); J = k.W * .78 if k.tegak else k.W * .42; y = k.H * .52; x0 = k.W * (.5 if k.tegak else .30); X = lambda j: x0 + (j - u) * J
    for j in range(-20, n * 10 + 20): x = X(j / 10); b = j % 10 == 0; k.kotak(x - 1.5, y - (24 if b else 11), 3, 48 if b else 22, k.cat("garis"))
    k.kotak(min(X(0), 0), y - 3, k.W * 1.2 + J * n, 6, k.cat("garis"), 3); k.kotak(X(0), y - 5, X(u) - X(0), 10, k.cat("aksen"), 5)
    for j, (th, kt) in enumerate(B):
        x = X(j); a = jepit(1.25 - abs(j - u) * 1.05, .18, 1); q = jepit(1 - abs(j - u) * 1.6); at = j % 2 == 0 if not k.tegak else True; k.bulat(x, y, 20 + 14 * q, k.cat("aksen", .25)); k.bulat(x, y, 15 + 5 * q, k.cat("aksen" if j <= u + .3 else "garis")); th_ = str(th); s_ = campur(90, 190, halus(q)); k.teks(th_, x, y - 110, s_, "teks", "sempit" if k.nama_tema == "neon" else "judul", a=a)
        with k.di(x, y + 120, a=a): k.paragraf(kt, 0, 0, 46, J * .84, "teks" if q > .5 else "redup")
    _judul(k, t, isi)


@jenis("teknis", judul="Cara kerja mesin piston", label=[["Torak", "naik turun"], ["Batang", "meneruskan gaya"], ["Poros engkol", "mengubah jadi putaran"]])
def teknis(k, t, d, isi):
    """penjelas teknis: mekanisme engkol-luncur dihitung benar (bukan digoyang), label menunjuk bagiannya"""
    _judul(k, t, isi); cx = k.W * .40 if k.tegak else k.W * .38; cy = k.H * (.68 if k.tegak else .80); r, l = (105, 330) if k.tegak else (88, 270); w = campur(1.2, 5.4, halus(rentang(t, .4, 2.0))); a = w * t if t < 2 else w * t; a = 1.2 * t + 4.2 * max(0, (min(t, 2) - .4)) ** 2 / 3.2 + 4.2 * max(0, t - 2); px, py = cx + r * math.sin(a), cy - r * math.cos(a); yt = cy - (r * math.cos(a) + math.sqrt(l * l - (r * math.sin(a)) ** 2)); W_ = 190; at = cy - r - l - 110; m = keluar(rentang(t, .1, .9)); bak = (a / (2 * math.pi)) % 2; api = max(0, math.cos((bak - 0) * 2 * math.pi)) ** 12 if bak < .5 or bak > 1.75 else 0
    with k.di(0, (1 - m) * 90, a=m):
        k.kotak(cx - W_ / 2 - 26, at, 26, cy - at - r - 20, k.cat("redup"), 5); k.kotak(cx + W_ / 2, at, 26, cy - at - r - 20, k.cat("redup"), 5); k.kotak(cx - W_ / 2 - 26, at - 26, W_ + 52, 32, k.cat("redup"), 6)
        k.kotak(cx - W_ / 2, at, W_, max(0, yt - 52 - at), k.cat("aksen2", .16 + .7 * api)); 
        if api > .05: k.bulat(cx, at + 50, 110 * api, k.cat("aksen", .8 * api, kabur=26))
        k.bulat(cx, cy, r + 72, k.cat("panel")); k.bulat(cx, cy, r + 72, k.cat("garis", garis=6)); k.gambar(k.jalur([(px + 62 * math.cos(b), py + 62 * math.sin(b)) for b in np.linspace(0, 6.28, 30)], True), k.cat("redup")); q = a + math.pi / 2 + math.pi; k.busur(cx, cy, r + 14, math.degrees(a) + 90 - 55, 110, k.cat("redup", garis=70, ujung="rata"))
        k.gambar(k.jalur([(cx, yt), (px, py)]), k.cat("teks", garis=40)); k.gambar(k.jalur([(cx, yt), (px, py)]), k.cat("panel", garis=16)); k.kotak(cx - W_ / 2 + 5, yt - 52, W_ - 10, 116, k.cat("teks", gradasi=((cx - W_ / 2, 0), (cx + W_ / 2, 0), ["redup", "teks", "redup"])), 12); [k.kotak(cx - W_ / 2 + 2, yt - 40 + i * 18, W_ - 4, 7, k.cat("panel")) for i in range(3)]; [k.bulat(x, y, s_, k.cat(c)) for x, y, s_, c in ((cx, yt + 22, 19, "aksen"), (px, py, 25, "aksen"), (cx, cy, 34, "aksen"))]
    for i, ((n, ket), (x, y)) in enumerate(zip(isi["label"], ((cx + W_ / 2 - 10, yt), ((cx + px) / 2 + 14, (yt + py) / 2), (cx + 30, cy + 8)))):
        q = keluar(rentang(t, 1.2 + i * .5, 1.8 + i * .5)); lx = k.W * .66; ly = campur(at + 60, cy + 20, i / 2); k.gambar(k.sebagian(k.jalur([(x, y), (lx - 40, ly - 14), (lx - 8, ly - 14)]), 0, q), k.cat("aksen", garis=3.5)); k.bulat(x, y, 9 * q, k.cat("aksen")); k.teks(n, lx, ly, 44, "teks", "tebal", "kiri", q); k.paragraf(ket, lx, ly + 44, 29, k.W * .31, "redup", rata="kiri", a=q)


# ================================================================ ruang (kamera), pembuka, penutup
@jenis("ruang", kartu=["Setiap pilihan", "punya harga", "yang jarang", "ditulis di depan"])
def ruang(k, t, d, isi):
    """camera-based: kamera melaju di ruang 3D melewati kartu teks; fokus dan kabur mengikuti jarak"""
    K = isi["kartu"]; n = len(K); g = 900.0; f = 900.0; sg = (d - .3) / n; i = min(n - 1, int(t / sg)); u = i + bolak(rentang(t - i * sg, sg * .55, sg), 3) * (i < n - 1) + .10 * rentang(t - i * sg, 0, sg * .55) * (1 - bolak(rentang(t - i * sg, sg * .55, sg), 3)); zc = u * g - 760; O = []; T = [(((-1) ** j) * 210, ((j * 2) % 3 - 1) * 250) for j in range(n)]; a_ = min(n - 1, int(u)); b_ = min(n - 1, a_ + 1); kx, ky = (campur(T[a_][i_], T[b_][i_], halus(u - a_)) for i_ in (0, 1))
    for j in range(150): z = (acak(j, 1) * (n + 2) * g) - 300; O.append((z, "t", ((acak(j, 2) - .5) * 3400, (acak(j, 3) - .5) * 3400, 2 + 5 * acak(j, 4))))
    for j, x in enumerate(K): O.append((j * g, "k", (*T[j], x, j)))
    for z, jn, q in sorted(O, key=lambda o: -o[0]):
        dz = z - zc
        if dz < 60: continue
        s_ = f / dz; px = k.W / 2 + (q[0] - kx) * s_; py = k.H / 2 + (q[1] - ky) * s_; kb = min(26, abs(dz - 760) / 760 * 11 * (1 if dz > 760 else 2.2)); a = jepit(dz / 300 - .2) * jepit(1.5 - dz / 1700)
        if jn == "t": k.bulat(px, py, q[2] * s_ + kb * .5, k.cat("aksen", .5 * a / (1 + kb * .10)))
        else:
            u_ = k.muat(q[2], 150, k.W * .80, "judul")
            with k.di(px, py, putar=2.5 * math.sin(q[3] * 2.1), skala=s_ * .845, a=a, kabur=kb if kb > 1.5 else 0): k.teks(q[2], 0, u_ * .3, u_, "teks" if q[3] % 2 == 0 else "aksen", "judul")


@jenis("pembuka", nama="RUANG GENESIS", episode="Episode 1", judul="Percobaan Keempat")
def pembuka(k, t, d, isi):
    """opening: garis membelah layar, nama acara, lalu judul episode"""
    q = bolak(rentang(t, .1, .8), 4); y = k.H / 2; o = bolak(rentang(t, .75, 1.35), 4); z = masuk(rentang(t, d - .5, d)); k.kotak(k.W / 2 * (1 - q), y - 2 - o * 190 - z * k.H, k.W * q, 4, k.cat("aksen")); k.kotak(k.W / 2 * (1 - q), y - 2 + o * 190 + z * k.H, k.W * q, 4, k.cat("aksen"))
    with k.potong(0, y - o * 190 - z * k.H, k.W, 2 * o * 190 + 2 * z * k.H + .1):
        u = k.muat(isi["nama"], 58, k.W * .6, "judul"); p = keluar(rentang(t, .9, 1.5)); g = bolak(rentang(t, 1.8, 2.4), 3); k.teks(isi["nama"], k.W / 2, y + 18 - g * 105, u, "aksen", "judul", a=p, renggang=campur(26, 7, p)); u = k.muat(isi["judul"], 128, k.W * .86, "judul")
        if g > 0: k.teks(isi["judul"], k.W / 2, y + 46 + (1 - g) * 130, u, "teks", "judul", a=g); k.teks(isi["episode"], k.W / 2, y + 122 + (1 - g) * 130, 38, "redup", a=g, renggang=5)


@jenis("penutup", nama="RUANG GENESIS", ajakan="Ikuti untuk cerita berikutnya", semboyan="Baca lebih dalam. Lihat lebih jauh.")
def penutup(k, t, d, isi):
    """closing: cincin merapat, nama, semboyan, ajakan berdenyut lembut"""
    c = (k.W / 2, k.H * .42); [k.busur(*c, 210 + i * 26, -90 + (1 - keluar(rentang(t, .1 * i, 1.2 + .1 * i))) * 300 * (-1) ** i, 360 * keluar(rentang(t, .1 * i, 1.2 + .1 * i)) * (1 - .12 * i), k.cat("aksen", .9 - .28 * i, garis=5 - i)) for i in range(3)]
    B = isi["nama"].split(); u = min(k.muat(b, 92, 330, "judul") for b in B); [k.teks(b, c[0], c[1] + u * .3 + (i - (len(B) - 1) / 2) * u * 1.12 + (1 - keluar(rentang(t, .5 + i * .12, 1.1 + i * .12))) * 40, u, "aksen", "judul", a=rentang(t, .5 + i * .12, .95 + i * .12)) for i, b in enumerate(B)]
    q = keluar(rentang(t, 1.2, 1.9)); k.paragraf(isi["semboyan"], k.W / 2, k.H * .42 + 380, 42, k.W * .8, "teks", a=q); e = lenting(rentang(t, 1.8, 2.4), 1.2); w = k.lebar(isi["ajakan"], 38, "tebal") + 90
    if e > 0:
        with k.di(k.W / 2, k.H * .42 + 520, skala=e * (1 + .018 * math.sin(max(0, t - 2.4) * 4))): k.kotak(-w / 2, -46, w, 92, k.cat("aksen"), 46); k.teks(isi["ajakan"], 0, 13, 38, k.t["latar"][0], "tebal")


def gambar(nama, W, H, t, d, isi=None, tema="emas", rana=.5, fps=30):
    if nama not in JENIS:
        import difflib; raise SystemExit(f"jenis grafis '{nama}' tidak ada (mungkin: {', '.join(difflib.get_close_matches(nama, JENIS, 3, .4)) or 'lihat --daftar'})")
    berat = nama in ("partikel", "abstrak", "peta", "ruang", "hud", "judul", "pasar", "dasbor", "garis", "batang", "donat", "infografis"); return bingkai(JENIS[nama], W, H, t, d, {**({} if isi else CONTOH[nama]), **(isi or {})}, tema, 0 if berat else rana, fps, dorong=0 if nama in ("ruang", "geometri", "partikel", "kinetik", "identitas") else .035)


if __name__ == "__main__":
    import argparse, cv2; ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("nama", nargs="*"); ap.add_argument("--daftar", action="store_true"); ap.add_argument("--tema", default="emas"); ap.add_argument("--keluar", default="grafis.jpg"); ap.add_argument("--dur", type=float, default=5); ap.add_argument("--ukuran", default="360x640"); ap.add_argument("--n", type=int, default=6); a = ap.parse_args()
    if a.daftar or not a.nama: [print(f"{n:12} {(f.__doc__ or '').split(chr(10))[0]}") for n, f in JENIS.items()]; raise SystemExit
    W, H = map(int, a.ukuran.split("x")); B = [np.hstack([gambar(n, W, H, a.dur * (i + .5) / a.n, a.dur, tema=a.tema, rana=0) for i in range(a.n)]) for n in a.nama]; cv2.imwrite(a.keluar, np.vstack(B)[..., ::-1]); print("jadi", a.keluar)
