"""DUNIA 2D — latar berlapis (multiplane), waktu, cuaca, dan efek gambar tangan untuk modul animasi-2d."""
import math
import numpy as np, skia
from kanvas import acak, campur, halus, jepit, keluar, rentang
WAKTU = dict(pagi=("#ffd9b0", "#a9d6f5", "#fff1d6", .10, "#ffb37a"), siang=("#dff3ff", "#6bb8ee", "#ffffff", 0, "#ffffff"), sore=("#ffb066", "#6a4c93", "#ffd08a", .22, "#5a2a5c"), malam=("#24386b", "#0a1130", "#f4f1d8", .52, "#0a1233"))
def _t(a): return tuple(int(a.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
def aduk(a, b, u): A, B = _t(a), _t(b); return "#%02x%02x%02x" % tuple(int(x + (y - x) * u) for x, y in zip(A, B))


class Latar:
    """gambar(depan=False) = semua lapis di belakang tokoh; depan=True = lapis di depan tokoh + cuaca"""
    def __init__(s, k, isi, t, cx, pena): s.k, s.t, s.cx, s.p = k, t, cx, pena; s.nama = isi.get("latar", "kota"); s.w = WAKTU[isi.get("waktu", "siang")]; s.wk = isi.get("waktu", "siang"); s.cuaca = isi.get("cuaca", "cerah"); s.tanah = k.H * .80; s.angin = {"badai": 2.6, "hujan": 1.3}.get(s.cuaca, .7)
    def c(s, w, jauh=0.0):          # warna benda: terkena cahaya waktu + memudar ke langit bila jauh
        w = aduk(w, s.w[4], s.w[3]); w = aduk(w, s.w[0], jauh)
        return aduk(w, "#7d8794", .35) if s.cuaca in ("hujan", "badai", "kabut") else w
    def lapis(s, f, seed, lebar):          # pengulangan tanpa ujung: (indeks, x)
        g = (s.cx - .5) * s.k.W * f; a = math.floor((g - lebar * 2) / lebar); return [(i, i * lebar - g) for i in range(a, a + int(s.k.W / lebar) + 6)]
    def bentuk(s, P, w, lembut=False, garis=True): s.p.bentuk(s.k.jalur(P, True, lembut), w, garis=garis)
    def bukit(s, f, y, tinggi, w, seed): P = [(x, y - tinggi * (.5 + .5 * math.sin((x + (s.cx - .5) * s.k.W * f) * .0032 + seed) * math.cos((x + (s.cx - .5) * s.k.W * f) * .0013 + seed * 2))) for x in range(-80, int(s.k.W) + 160, 60)]; q = s.k.jalur(P, lembut=True); q.lineTo(s.k.W + 200, s.k.H + 90); q.lineTo(-200, s.k.H + 90); q.close(); s.p.bentuk(q, w, garis=False)
    def pohon(s, x, y, h, w="#3f8f4f", i=0, jauh=0.0):
        a = s.angin * 2.2 * math.sin(s.t * 1.3 + i) + (s.angin - .7) * 3
        with s.k.di(x, y): s.bentuk([(-h * .05, 0), (-h * .035, -h * .5), (h * .035, -h * .5), (h * .05, 0)], s.c("#6b4a34", jauh))
        with s.k.di(x, y - h * .4, putar=a):
            for j, (dx, dy, r) in enumerate(((-.17, -.10, .19), (.17, -.12, .19), (0, -.32, .24))): s.p.bentuk(s.k.jalur([(dx * h + r * h * (1 + .08 * math.sin(q * 5 + i + j)) * math.cos(q), dy * h + r * h * (1 + .08 * math.sin(q * 5 + i + j)) * math.sin(q)) for q in np.linspace(0, 6.283, 14)[:-1]], True, True), s.c(aduk(w, "#ffffff", .10 * (j == 2)), jauh))
    def langit(s):
        k = s.k; a, b = s.w[0], s.w[1]
        if s.cuaca in ("hujan", "badai", "kabut"): a, b = aduk(a, "#9aa4b0", .6), aduk(b, "#5b6673", .6)
        k.c.drawPaint(k.cat(b, gradasi=((0, 0), (0, s.tanah), [b, a])))
        if s.wk == "malam" and s.cuaca == "cerah": [k.bulat(acak(i, 1) * k.W, acak(i, 2) * k.H * .55, 1.5 + 2 * acak(i, 3), k.cat("#ffffff", .35 + .35 * math.sin(s.t * 1.2 + i))) for i in range(70)]
        if s.cuaca == "cerah": x, y, r = k.W * (.76 - .02 * (s.cx - .5)), k.H * (.17 if s.wk != "sore" else .50), 74; k.bulat(x, y, r * 3, k.cat(s.w[2], .20, kabur=60)); k.bulat(x, y, r, k.cat(s.w[2]))
        for i in range(6): x = (acak(i, 7) * 1.5 * k.W + s.t * (9 + 16 * acak(i, 8)) * s.angin - (s.cx - .5) * k.W * .1) % (k.W * 1.5) - k.W * .25; y = k.H * (.08 + .25 * acak(i, 9)); z = .7 + acak(i, 3); s._awan(x, y, z, aduk(a, "#ffffff" if s.cuaca == "cerah" else "#59636f", .55))
    def _awan(s, x, y, z, w):
        with s.k.di(x, y, skala=z, a=.82): [s.k.bulat(dx, dy, r, s.k.cat(w)) for dx, dy, r in ((-70, 8, 40), (0, -12, 56), (66, 6, 42), (24, 14, 46), (-30, 16, 40))]
    # ------------------------------------------------ tempat
    def gambar(s):
        k = s.k; getattr(s, "l_" + s.nama)()
    def dasar(s, w, w2=None):
        if s.cuaca == "salju": w, w2 = "#eef4fa", "#c3d2e2"
        s.k.kotak(-200, s.tanah, s.k.W + 400, s.k.H, s.k.cat(s.c(w), gradasi=((0, s.tanah), (0, s.k.H), [s.c(w), s.c(w2 or aduk(w, "#000000", .25))])))
    def l_kota(s):
        k = s.k; s.langit()
        for f, w, h0, h1, lb, jauh, sd in ((.18, "#7389a8", .30, .55, 170, .55, 1), (.40, "#51658a", .22, .46, 230, .25, 2), (.70, "#c9765a", .18, .34, 330, 0, 3)):
            for i, x in s.lapis(f, sd, lb):
                h = k.H * campur(h0, h1, acak(i, sd)); W_ = lb * (.80 + .16 * acak(i, sd, 2)); wr = aduk(w, ("#d9a860", "#5f8f8a", "#b9c2cc", "#8c5f7d")[int(acak(i, sd, 5) * 4)], .45) if sd == 3 else w; s.bentuk([(x, s.tanah), (x, s.tanah - h), (x + W_, s.tanah - h), (x + W_, s.tanah)], s.c(wr, jauh)); n = 3 if sd < 3 else 4; g = W_ / (n + .6)
                for a in range(n):
                    for b in range(int(h / (g * 1.25)) - (sd == 3)): ny = acak(i, a, b, sd) < (.55 if s.wk == "malam" else .12) and not (acak(i, a, b) > .9 and s.t % 9 > 4.5); k.kotak(x + g * (a + .45), s.tanah - h + g * (.4 + b * 1.2), g * .55, g * .72, k.cat("#ffd98a" if ny else s.c(aduk(wr, "#dfeefc", .45), jauh), .95 if ny else .8), 3)
        s.dasar("#8b8f99", "#5b5f6a"); [k.kotak(x, k.H * .91, 150, 14, k.cat(s.c("#f1ead2")), 4) for i, x in s.lapis(1, 4, 300)]; k.kotak(-200, s.tanah, k.W + 400, 16, k.cat(s.c("#c3c6cc")))
    def l_desa(s):
        k = s.k; s.langit(); s.bukit(.12, k.H * .66, 260, s.c("#6f9fae", .4), 1); s.bukit(.28, k.H * .74, 170, s.c("#5c9e6a", .15), 3)
        for i, x in s.lapis(.6, 5, 620): h = 200; s.bentuk([(x, s.tanah), (x, s.tanah - h), (x + 300, s.tanah - h), (x + 300, s.tanah)], s.c("#f0dcb4")); s.bentuk([(x - 40, s.tanah - h), (x + 60, s.tanah - h - 120), (x + 240, s.tanah - h - 120), (x + 340, s.tanah - h)], s.c("#b5543c")); s.bentuk([(x + 120, s.tanah), (x + 120, s.tanah - 130), (x + 185, s.tanah - 130), (x + 185, s.tanah)], s.c("#6b4a34")); k.kotak(x + 215, s.tanah - 135, 56, 56, k.cat("#ffd98a" if s.wk in ("malam", "sore") else s.c("#cfe6f2")), 4); s.pohon(x + 450, s.tanah, 380, i=i)
        s.dasar("#8cbf5e", "#5f8f45"); [s.rumput(x, s.tanah + 60 + 120 * acak(i, 2), i) for i, x in s.lapis(1, 6, 130)]
    def rumput(s, x, y, i): [s.k.gambar(s.k.jalur([(x + j * 9, y), (x + j * 11 + s.angin * 5 * math.sin(s.t * 1.8 + i + j * .3), y - 30 - 10 * (j == 1))]), s.k.cat(s.c("#4f8a3c"), garis=5)) for j in range(3)]
    def l_hutan(s):
        k = s.k; s.langit()
        for f, h, w, jauh, lb, sd in ((.15, 1.0, "#3f7f6f", .5, 190, 1), (.38, 1.15, "#35784f", .22, 260, 2), (.7, 1.3, "#2f7a3f", 0, 390, 3)): [s.pohon(x + 60 * acak(i, sd), s.tanah + 10, 620 * h * (.8 + .4 * acak(i, sd, 1)), w, i, jauh) for i, x in s.lapis(f, sd, lb)]
        s.dasar("#5b7f3e", "#33502a"); [s.rumput(x, s.tanah + 30 + 150 * acak(i, 2), i) for i, x in s.lapis(1, 6, 90)]
        for i in range(12): u = (s.t * .07 * s.angin + acak(i, 4)) % 1; k.bulat(acak(i, 5) * k.W + 90 * math.sin(s.t * .8 + i) + u * 120, u * s.tanah, 6, k.cat(s.c("#d9b13b"), .9))
    def l_gunung(s): k = s.k; s.langit(); [(s.bentuk([(x, s.tanah), (x + 330, s.tanah - h), (x + 660, s.tanah)], s.c(w, j)), s.bentuk([(x + 330 * .74, s.tanah - h * .74), (x + 330, s.tanah - h), (x + 330 * 1.26, s.tanah - h * .74), (x + 370, s.tanah - h * .68), (x + 320, s.tanah - h * .75), (x + 285, s.tanah - h * .66)], s.c("#ffffff", j * .5))) for f, w, j, lb, sd in ((.1, "#5e7396", .4, 420, 1), (.25, "#465a7c", .12, 540, 2)) for i, x in s.lapis(f, sd, lb) for h in [k.H * (.34 + .16 * acak(i, sd))]]; s.dasar("#7f9e6a", "#4d6b45"); [s.pohon(x, s.tanah + 6, 230 + 90 * acak(i, 3), "#2f6b4f", i) for i, x in s.lapis(.8, 4, 210)]
    def air(s, y, w, w2): k = s.k; k.kotak(-200, y, k.W + 400, k.H, k.cat(s.c(w), gradasi=((0, y), (0, k.H), [s.c(w), s.c(w2)]))); [k.gambar(k.jalur([(x_ + (j * 170 + 90 * math.sin(j)) - (s.cx - .5) * k.W * .5, y + 26 + j * j * 3.2 + 4 * math.sin(s.t * 1.7 + j)) for x_ in (-50, 0, 60)], lembut=True), k.cat("#ffffff", .5, garis=4)) for j in range(9)]
    def l_pantai(s):
        k = s.k; s.langit(); s.air(k.H * .60, "#4fb7d9", "#2b86b5"); [s.pohon_kelapa(x, s.tanah + 30, i) for i, x in s.lapis(.8, 2, 760)]; y = s.tanah - 34 + 14 * math.sin(s.t * .9); P = [(x, y + 12 * math.sin(x * .012 + s.t)) for x in range(-60, int(k.W) + 120, 60)]; q = k.jalur(P, lembut=True); k.gambar(q, k.cat("#ffffff", .9, garis=16)); q.lineTo(k.W + 200, k.H + 99); q.lineTo(-200, k.H + 99); q.close(); k.gambar(q, k.cat(s.c("#f1d9a0")))
    def pohon_kelapa(s, x, y, i):
        k = s.k; a = s.angin * 14 * math.sin(s.t * 1.1 + i); T = (x + 120 + a, y - 520); s.p.garis(k.jalur([(x, y), (x + 40, y - 260), T], lembut=True), s.c("#8a6644"), 26)
        for j in range(6): h = math.radians(-170 + j * 32) + .04 * math.sin(s.t * 2 + j); q = [T, (T[0] + 130 * math.cos(h), T[1] + 130 * math.sin(h) - 20), (T[0] + 210 * math.cos(h), T[1] + 190 * math.sin(h) + 90)]; s.p.garis(k.jalur(q, lembut=True), s.c("#3f9a53"), 26)
    def l_laut(s):
        k = s.k; s.langit(); s.air(k.H * .52, "#3f8fc0", "#123a63")
        for j in range(4): P = [(x, k.H * (.60 + j * .10) + (20 + 9 * j) * s.angin * math.sin(x * (.008 - .001 * j) + s.t * (1.4 - .15 * j) + j * 2)) for x in range(-60, int(k.W) + 120, 50)]; q = k.jalur(P, lembut=True); q.lineTo(k.W + 200, k.H + 99); q.lineTo(-200, k.H + 99); q.close(); k.gambar(q, k.cat(s.c(aduk("#2f7fae", "#0c2c50", j / 3)), .85))
    def l_bawah_laut(s):
        k = s.k; k.c.drawPaint(k.cat("#0b4a78", gradasi=((0, 0), (0, k.H), ["#3fc0d8", "#0e5c8e", "#06223f"])))
        for i in range(6): x = k.W * (.05 + .18 * i) + 40 * math.sin(s.t * .4 + i); k.gambar(k.jalur([(x, -50), (x + 90, -50), (x + 330, k.H), (x + 120, k.H)], True), k.cat("#ffffff", .07 + .03 * math.sin(s.t * .7 + i), kabur=14))
        s.bukit(.3, s.tanah + 60, 180, "#0c4a66", 2); s.bukit(.8, s.tanah + 90, 90, "#c2a878", 5)
        for i, x in s.lapis(.8, 3, 170): h = 170 + 200 * acak(i, 1); s.p.garis(k.jalur([(x + 26 * (j / 6) * math.sin(s.t * 1.3 + i + j * .7), s.tanah + 90 - h * j / 6) for j in range(7)], lembut=True), ("#2f9e6e", "#d9577a", "#e0a03c")[i % 3], 22 - 6 * acak(i, 2))
        for i in range(26): u = (s.t * (.06 + .08 * acak(i, 1)) + acak(i, 2)) % 1; k.bulat(acak(i, 3) * k.W + 16 * math.sin(s.t * 2 + i), k.H * (1 - u), 4 + 9 * acak(i, 4), k.cat("#ffffff", .45, garis=2.5))
    def l_gurun(s): k = s.k; s.langit(); s.bukit(.12, k.H * .72, 210, s.c("#d8a25e", .35), 1); s.bukit(.35, k.H * .77, 150, s.c("#dba354", .1), 4); s.dasar("#e3b566", "#b97f3a"); [(s.p.garis(k.jalur([(x, s.tanah + 20), (x, s.tanah - 190)]), s.c("#4f8f56"), 44), s.p.garis(k.jalur([(x, s.tanah - 80), (x + 60, s.tanah - 90), (x + 62, s.tanah - 150)], lembut=True), s.c("#4f8f56"), 28)) for i, x in s.lapis(.7, 2, 640)]
    def l_kamar(s):
        k = s.k; dg = (s.cx - .5) * k.W; k.c.drawPaint(k.cat(s.c("#e9cfa6"))); [k.kotak(x, 0, 60, s.tanah, k.cat(s.c("#e2c496"))) for i, x in s.lapis(.6, 1, 120)]; x, y, w, h = k.W * .56 - dg * .6, k.H * .22, 340, 420; k.kotak(x - 18, y - 18, w + 36, h + 36, k.cat(s.c("#8a5a3a")), 8)
        with k.potong(x, y, w, h): k.kotak(x, y, w, h, k.cat("#ffffff", gradasi=((0, y), (0, y + h), [s.w[1], s.w[0]]))); [k.bulat(x + ((i * 130 + s.t * 12) % (w + 160)) - 80, y + 90 + 50 * i, 40, k.cat("#ffffff", .5)) for i in range(3)]
        k.kotak(x + w / 2 - 6, y, 12, h, k.cat(s.c("#8a5a3a"))); [s.bentuk([(x + a, y - 40), (x + a + b, y - 40), (x + a + b * (.8 + .06 * math.sin(s.t * 1.1)), y + h * .6), (x + a + b * (.55 + .10 * math.sin(s.t * 1.1 + 1)), y + h + 60), (x + a, y + h + 60)], s.c("#c65f4a")) for a, b in ((-60, 130), (w + 60, -130))]
        x = k.W * .10 - dg * .6; [k.kotak(x, k.H * (.30 + .11 * j), 300, 16, k.cat(s.c("#8a5a3a")), 4) for j in range(2)]; [k.kotak(x + 14 + i * 34, k.H * (.30 + .11 * (i // 8)) - 92 - 20 * acak(i, 1) + 0, 26, 92 + 20 * acak(i, 1), k.cat(s.c(("#3c6e9c", "#d9a441", "#8c3f5a", "#4f8f6a")[i % 4])), 3) if i < 8 else None for i in range(8)]; s.dasar("#a9714a", "#7d4f32")
    def l_kantor(s):
        k = s.k; dg = (s.cx - .5) * k.W; k.c.drawPaint(k.cat(s.c("#dfe6ec")))
        for i, x in s.lapis(.35, 1, 340): k.kotak(x, k.H * .16, 300, k.H * .40, k.cat("#ffffff", gradasi=((0, k.H * .16), (0, k.H * .56), [s.w[1], s.w[0]])), 6); [k.kotak(x + 20 + a * 70, k.H * (.56 - .10 - .16 * acak(i, a)), 56, k.H * (.10 + .16 * acak(i, a)), k.cat(s.c("#7f93ab", .3))) for a in range(4)]
        s.dasar("#9aa7b5", "#76838f")
        for i, x in s.lapis(.85, 2, 720): s.bentuk([(x, s.tanah - 170), (x + 380, s.tanah - 170), (x + 380, s.tanah - 146), (x, s.tanah - 146)], s.c("#c08a5a")); [s.bentuk([(x + a, s.tanah - 146), (x + a + 18, s.tanah - 146), (x + a + 18, s.tanah + 6), (x + a, s.tanah + 6)], s.c("#6d7884")) for a in (16, 346)]; s.bentuk([(x + 110, s.tanah - 330), (x + 290, s.tanah - 330), (x + 290, s.tanah - 200), (x + 110, s.tanah - 200)], s.c("#2b3440")); [k.kotak(x + 126, s.tanah - 312 + 20 * j, 40 + 90 * acak(i, j, int(s.t * 1.2)), 8, k.cat("#57d1b0", .9)) for j in range(5)]
    def l_antariksa(s):
        k = s.k; k.c.drawPaint(k.cat("#05060f", gradasi=((k.W * .3, k.H * .3), k.H * .8, ["#2b1b52", "#070816"]))); [k.bulat((acak(i, 1) * k.W * 1.2 - (s.cx - .5) * k.W * .1 * acak(i, 4) - s.t * 6 * acak(i, 4)) % (k.W * 1.05), acak(i, 2) * k.H, 1 + 2.6 * acak(i, 3), k.cat("#ffffff", .4 + .4 * math.sin(s.t + i))) for i in range(150)]
        x, y = k.W * .72 - (s.cx - .5) * k.W * .15, k.H * .26; s.p.bentuk(k.jalur([(x + 190 * math.cos(a), y + 190 * math.sin(a)) for a in np.linspace(0, 6.283, 40)[:-1]], True), "#e08a4f"); [k.gambar(k.jalur([(x + 320 * math.cos(a), y + 70 * math.sin(a) + 90 * math.cos(a) * .4) for a in np.linspace(-.3, 3.44, 24)], lembut=True), k.cat("#f2d3a0", .8, garis=16))]
        s.dasar("#8d8aa0", "#4c4a63"); [s.bentuk([(x_ + 50 * math.cos(a) * z, s.tanah + 60 + 90 * acak(i, 2) + 13 * math.sin(a) * z) for a in np.linspace(0, 6.283, 14)[:-1]], "#6b6880", True) for i, x_ in s.lapis(1, 3, 260) for z in [.6 + acak(i, 1)]]
    def l_reruntuhan(s):
        k = s.k; s.langit()
        for f, w, j, lb, sd in ((.2, "#6b6a74", .45, 210, 1), (.6, "#55515a", .08, 360, 2)):
            for i, x in s.lapis(f, sd, lb): h = k.H * (.18 + .30 * acak(i, sd)); W_ = lb * .8; s.bentuk([(x, s.tanah), (x, s.tanah - h)] + [(x + W_ * q, s.tanah - h * (.62 + .5 * acak(i, sd, q))) for q in (.2, .4, .55, .8)] + [(x + W_, s.tanah - h * .5), (x + W_, s.tanah)], s.c(w, j)); [k.kotak(x + 24 + 60 * (a % 3), s.tanah - h * .5 + 74 * (a // 3), 36, 50, k.cat(s.c("#2a2830", j), .9)) for a in range(6) if h * .5 > 74 * (a // 3) + 60]
        s.dasar("#6f655c", "#40382f"); [s.bentuk([(x, s.tanah + 40), (x + 40, s.tanah - 26 * acak(i, 1)), (x + 96, s.tanah + 4), (x + 130, s.tanah + 44)], s.c("#5c564f")) for i, x in s.lapis(1, 5, 230)]; [s.asap(x + 160, s.tanah - 40, i) for i, x in s.lapis(.6, 7, 900)]
    def asap(s, x, y, i=0, w="#3a3840"):
        for j in range(9): u = (s.t * .16 + j / 9) % 1; s.k.bulat(x + 90 * u * s.angin + 24 * math.sin(j * 2 + s.t), y - 520 * u, 26 + 90 * u, s.k.cat(w, .5 * (1 - u), kabur=12))
    # ------------------------------------------------ cuaca, di depan tokoh
    def cuaca_depan(s):
        k, c = s.k, s.cuaca
        if c in ("hujan", "badai"):
            m = .10 if c == "hujan" else .34
            for i in range(150 if c == "hujan" else 230): u = (s.t * (1.7 + .8 * acak(i, 1)) + acak(i, 2)) % 1; x, y = (acak(i, 3) * 1.5 - .25) * k.W - m * u * k.H * .5, u * k.H * 1.1 - 60; L = 46 + 34 * acak(i, 4); k.gambar(k.jalur([(x, y), (x - m * L, y + L)]), k.cat("#e8f3ff", .22 + .3 * acak(i, 5), garis=2.6))
            for i in range(22): u = (s.t * 1.6 + acak(i, 6)) % 1; x, y = acak(i, 7, int(s.t * 1.6 + acak(i, 6))) * k.W, s.tanah + 20 + (k.H - s.tanah) * acak(i, 8); k.gambar(k.jalur([(x + 46 * u * math.cos(a), y + 12 * u * math.sin(a)) for a in np.linspace(0, 6.283, 14)], lembut=True), k.cat("#e8f3ff", .55 * (1 - u), garis=2.5))
        if c == "salju": [k.bulat((acak(i, 1) * 1.2 * k.W + 40 * math.sin(s.t * .8 + i)) % (k.W * 1.05), ((s.t * (.05 + .07 * acak(i, 2)) + acak(i, 3)) % 1) * k.H * 1.05 - 20, 3 + 8 * acak(i, 4), k.cat("#ffffff", .9)) for i in range(140)]
        if c in ("kabut", "badai"): [k.bulat(((i * .23 + s.t * .02 * (1 + acak(i, 1))) % 1.4 - .2) * k.W, k.H * (.55 + .4 * acak(i, 2)), 260, k.cat("#dfe5ea", .20 if c == "kabut" else .08, kabur=90)) for i in range(12)]


def efek(k, p, nama, t, x, y, r=1.0):
    """efek gambar tangan: tiap 2 frame digambar ulang. ledakan | api | percik | debu | bintang | marah | kaget"""
    if t < 0: return
    if nama == "ledakan":
        u = t / .9
        if u < 1:
            for w, s_, a in (("#fff3c4", 1.0, .12), ("#ffb52e", .78, .28), ("#f0572a", .54, .46), ("#3a2b2b", 1.12, .5)):
                q = keluar(rentang(u, 0, .55)) * 260 * r * s_; b = (1 - rentang(u, a + .1, a + .5)); 
                if b > .02 and (w != "#3a2b2b" or u > .3): p.bentuk(k.jalur([(x + q * b ** .4 * (1 + (.34 if i % 2 else -.10) + .2 * acak(i, int(t * 12), s_)) * math.cos(6.283 * i / 18), y + q * b ** .4 * (1 + (.34 if i % 2 else -.10) + .2 * acak(i, int(t * 12), s_)) * math.sin(6.283 * i / 18)) for i in range(18)], True, w == "#3a2b2b"), w)
        [k.bulat(x + (300 * keluar(rentang(t, 0, 1.4)) * r) * math.cos(i * 1.3) * (.5 + acak(i, 1)), y - 60 * t + 240 * keluar(rentang(t, 0, 1.4)) * r * math.sin(i * 1.3) * (.5 + acak(i, 2)), (24 + 60 * t) * r, k.cat("#5b5354", .55 * jepit(1.8 - t) * (t > .35), kabur=9)) for i in range(12)]
    elif nama == "api":
        for w, z in (("#e8412c", 1.0), ("#ff9d2e", .68), ("#ffe58a", .38)):
            P = [(-70 * z, 0)] + [(q * 62 * z, -(210 * z * (1 - abs(q) ** 1.4) * (.72 + .42 * acak(i, int(t * 12), z)) + 20)) for i, q in enumerate(np.linspace(-1, 1, 7))] + [(70 * z, 0), (0, 26 * z)]
            with k.di(x, y, skala=r): p.bentuk(k.jalur(P, True, True), w, garis=z == 1)
    elif nama in ("percik", "bintang"): u = rentang(t, 0, .5); [p.garis(k.jalur([(x + campur(60, 150, keluar(u)) * r * math.cos(a), y + campur(60, 150, keluar(u)) * r * math.sin(a)), (x + campur(90, 170, keluar(u)) * r * math.cos(a), y + campur(90, 170, keluar(u)) * r * math.sin(a))]), "#ffd23f" if nama == "bintang" else "#ffffff", 9 * (1 - u)) for a in np.linspace(0, 6.283, 9)[:-1] if u < 1]
    elif nama == "debu": u = rentang(t, 0, .7); [k.bulat(x + (i - 3) * 46 * keluar(u) * r, y - 26 * keluar(u) * (1 + (i % 2)), 26 * r * (1 - u * .4), k.cat("#efe6d4", .7 * (1 - u))) for i in range(7) if u < 1]
    elif nama == "kaget": u = keluar(rentang(t, 0, .18)); [p.garis(k.jalur([(x + a * 40, y - 40), (x + a * 62, y - 40 - 70 * u)]), "#ffd23f", 11) for a in (-1.3, 0, 1.3) if t < 1.1]
    elif nama == "marah": [p.garis(k.jalur([(x + a * 10, y + b * 26), (x + a * 10, y + b * 10), (x + a * 26, y + b * 10)]), "#d92b2b", 8) for a in (-1, 1) for b in (-1, 1) if t < 1.4]
