"""LAYAR PONSEL mode film: shot sisipan (insert) berisi obrolan, panggilan, tagihan, atau rekening yang bergerak mengikuti dialog.

film.yaml, di daftar shot:
  - {mulai: "awal:3", plat: meja_raka, layar: {jenis: chat, nama: Clara, jam: "23.47", tangan: [16,16,18],
     pesan: [{pada: "kata:3:halo", t: "Halo, masih bangun?"}, {pada: "akhir:3+0.4", t: "Masih.", saya: true}]}}
jenis: chat | panggilan {masuk, diangkat} | tagihan {judul, kartu: [{pada, judul, sub, nilai, tag}]} | rekening {nama, dari, ke, mulai, riwayat: [[nama, nilai]]}
Semua nama aplikasi generik (tanpa merek). Angka diisi dari naskah, tidak dikarang.
"""
import math
from functools import lru_cache
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from jalur import RG

SW, SH = 540, 1156
BERKAS = {"b": "Poppins-SemiBold.ttf", "m": "Poppins-Medium.ttf"}
PUTIH = (240, 240, 243)
eo = lambda x: 1 - (1 - max(0, min(1, x))) ** 3


@lru_cache(None)
def F(n, s): return ImageFont.truetype(str(RG / "assets/fonts" / BERKAS[n]), s)


def dasar(bg, jam):
    im = Image.new("RGB", (SW, SH), bg); d = ImageDraw.Draw(im); atas(d, bg, jam); return im, d


def atas(d, bg, jam):
    d.rectangle((0, 0, SW, 60), fill=bg); d.text((38, 18), jam, font=F("b", 24), fill=PUTIH); d.rounded_rectangle((SW - 78, 24, SW - 38, 44), 5, outline=PUTIH, width=2); d.rectangle((SW - 74, 28, SW - 52, 40), fill=PUTIH); d.rounded_rectangle((SW / 2 - 60, 16, SW / 2 + 60, 46), 15, fill=(0, 0, 0))


def bungkus(d, s, f, w):
    o, c = [], ""
    for k in s.split():
        q = (c + " " + k).strip()
        if c and d.textlength(q, font=f) > w: o.append(c); c = k
        else: c = q
    return o + [c]


def avatar(d, x, y, r, nama):
    h = sum(map(ord, nama)); c = [(196, 160, 84), (200, 120, 135), (90, 140, 170), (150, 110, 190), (224, 130, 70)][h % 5]; d.ellipse((x - r, y - r, x + r, y + r), fill=c); d.text((x, y), nama[:1].upper(), font=F("b", int(r * 1.05)), fill=(20, 16, 12), anchor="mm")


def chat(t, q):
    bg = (11, 20, 26); im, d = dasar(bg, q.get("jam", "20.15")); f = F("m", 29); el = []
    for p in q["pesan"]:
        saya = p.get("saya")
        if t < p["pada"] - (0 if saya else 1.0): break          # lawan bicara tampak mengetik 1 dtk sebelum pesannya tiba
        L = bungkus(d, p["t"], f, 372); el.append((p["pada"], L, len(L) * 39 + 34, saya))
    y = 196 - max(0, sum(e[2] + 20 for e in el) - (SH - 346))
    for a, L, h, saya in el:
        if t < a:
            d.rounded_rectangle((30, y, 150, y + 56), 24, fill=(32, 46, 55))
            for i in range(3): k = .5 + .5 * math.sin(t * 9 - i * .9); d.ellipse((52 + i * 24, y + 22 - 4 * k, 64 + i * 24, y + 34 - 4 * k), fill=(150, 165, 172))
            break
        u = eo((t - a) / .22); w = max(d.textlength(s, font=f) for s in L) + 48; x = SW - 30 - w if saya else 30; yy = y + (1 - u) * 30; mx = lambda c0, c1: tuple(int(p + (r - p) * u) for p, r in zip(c0, c1)); d.rounded_rectangle((x, yy, x + w, yy + h), 22, fill=mx(bg, (20, 88, 74) if saya else (38, 56, 66)))
        for i, s in enumerate(L): d.text((x + 24, yy + 16 + i * 39), s, font=f, fill=mx(bg, PUTIH))
        y += h + 20
    d.rectangle((0, 58, SW, 158), fill=(24, 34, 42)); avatar(d, 76, 110, 34, q["nama"]); d.text((126, 78), q["nama"], font=F("b", 28), fill=PUTIH); d.text((126, 116), q.get("status", "online"), font=F("m", 19), fill=(140, 170, 160)); atas(d, bg, q.get("jam", "20.15"))
    d.rounded_rectangle((26, SH - 92, SW - 104, SH - 34), 28, fill=(32, 46, 55)); d.text((52, SH - 78), "Ketik pesan", font=F("m", 23), fill=(120, 135, 142)); d.ellipse((SW - 92, SH - 94, SW - 30, SH - 32), fill=(24, 150, 110)); return im


def panggilan(t, q):
    bg = (16, 18, 26); g = Image.new("RGB", (SW, SH), bg); ImageDraw.Draw(g).ellipse((-140, 60, SW + 140, 760), fill=(66, 54, 30)); im = g.filter(ImageFilter.GaussianBlur(110)); d = ImageDraw.Draw(im); d.text((38, 18), q.get("jam", "20.15"), font=F("b", 24), fill=PUTIH); t0 = q.get("diangkat"); tunggu = t0 is None or t < t0; masuk = q.get("masuk", True)
    if tunggu and masuk:
        for i in range(3): r = 105 + (t * 70 + i * 45) % 135; k = 1 - (r - 105) / 135; d.ellipse((SW / 2 - r, 340 - r, SW / 2 + r, 340 + r), outline=(int(66 + 100 * k), int(54 + 90 * k), int(30 + 60 * k)), width=3)
    avatar(d, SW / 2, 340, int(100 * (1 + .04 * math.sin(t * 6) * (tunggu and masuk))), q["nama"]); d.text((SW / 2, 500), q["nama"], font=F("b", 50), fill=PUTIH, anchor="mm"); d.text((SW / 2, 560), ("Panggilan masuk…" if masuk else "Memanggil…") if tunggu else f"{int(t - t0) // 60:02d}:{int(t - t0) % 60:02d}", font=F("m", 27), fill=(190, 195, 205), anchor="mm")
    for x, c in (((150, (214, 58, 52)), (390, (44, 176, 92))) if tunggu and masuk else ((270, (214, 58, 52)),)): d.ellipse((x - 52, 868, x + 52, 972), fill=c); d.arc((x - 24, 906, x + 24, 952), 200, 340, fill=(255, 255, 255), width=9)
    return im


def tagihan(t, q):
    im, d = dasar((16, 17, 22), q.get("jam", "20.15")); K = q["kartu"]; d.text((34, 84), q.get("judul", "Tagihan"), font=F("b", 38), fill=PUTIH); d.rounded_rectangle((SW - 100, 88, SW - 34, 132), 20, fill=(214, 48, 48)); d.text((SW - 67, 110), str(sum(t >= k["pada"] for k in K)), font=F("b", 26), fill=PUTIH, anchor="mm")
    for i, k in enumerate(K[:5]):
        if t < k["pada"]: continue
        x = 30 + (1 - eo((t - k["pada"]) / .35)) * SW; y = 156 + i * 168; d.rounded_rectangle((x, y, x + SW - 60, y + 150), 24, fill=(38, 40, 50)); d.rounded_rectangle((x, y, x + 12, y + 150), 6, fill=(214, 90, 60)); d.text((x + 34, y + 18), k["judul"], font=F("b", 30), fill=PUTIH); d.text((x + 34, y + 60), k.get("sub", ""), font=F("m", 21), fill=(170, 174, 186)); d.text((x + 34, y + 94), k["nilai"], font=F("b", 33), fill=(255, 214, 120))
        if k.get("tag"): w = d.textlength(k["tag"], font=F("b", 17)) + 24; d.rounded_rectangle((x + SW - 84 - w, y + 102, x + SW - 84, y + 134), 14, fill=(190, 44, 44)); d.text((x + SW - 84 - w / 2, y + 118), k["tag"], font=F("b", 17), fill=PUTIH, anchor="mm")
    return im


def rekening(t, q):
    im, d = dasar((12, 32, 60), q.get("jam", "20.15")); d.text((36, 90), f"Halo, {q['nama']}", font=F("m", 28), fill=(190, 206, 230)); d.rounded_rectangle((30, 150, SW - 30, 400), 30, fill=(28, 72, 132)); d.text((60, 184), "Saldo rekening", font=F("m", 26), fill=(190, 210, 236)); u = eo((t - q.get("mulai", 0)) / .9); v = int(q["dari"] + (q["ke"] - q["dari"]) * u); s = "Rp" + f"{v:,}".replace(",", "."); f = F("b", 68)
    while d.textlength(s, font=f) > SW - 120: f = F("b", f.size - 4)
    d.text((60, 240), s, font=f, fill=PUTIH)
    for i, (a, b) in enumerate((q.get("riwayat") or [])[:6]): y = 440 + i * 104; d.rounded_rectangle((30, y, SW - 30, y + 88), 20, fill=(20, 48, 88)); d.text((56, y + 26), a, font=F("m", 26), fill=(225, 232, 244)); d.text((SW - 56, y + 26), b, font=F("b", 26), fill=(255, 150, 140), anchor="ra")
    return im


JENIS = dict(chat=chat, panggilan=panggilan, tagihan=tagihan, rekening=rekening)


def sisipan(latar, t, u, q):
    """latar float RGB 0..1 (plat tanpa tokoh) -> ponsel di tangan, latar kabur; u = kemajuan shot 0..1 (dorongan pelan)"""
    H, W = latar.shape[:2]; k = W / 1080; o = cv2.GaussianBlur(latar, (0, 0), 26 * k) * .42; s = 1.0 + .035 * u; sw, sh = 610 * k * s, 610 * k * s * SH / SW; cx, cy = W * .5, H * .455; pj = 30 * k; Lr = np.asarray(JENIS[q["jenis"]](t, q), np.float32) / 255
    L2 = 2; bw, bh = int(sw + pj * 2), int(sh + pj * 2); bd = Image.new("RGBA", (bw * L2, bh * L2)); d = ImageDraw.Draw(bd); r = 78 * k * L2; d.rounded_rectangle((0, 0, bw * L2 - 1, bh * L2 - 1), r, fill=(92, 88, 80, 255)); d.rounded_rectangle((4 * k * L2, 4 * k * L2, bw * L2 - 4 * k * L2, bh * L2 - 4 * k * L2), r * .96, fill=(9, 9, 11, 255)); mk = Image.new("L", bd.size); ImageDraw.Draw(mk).rounded_rectangle((pj * L2 * .62, pj * L2 * .62, (bw - pj * .62) * L2, (bh - pj * .62) * L2), r * .78, fill=255)
    kaca = Image.fromarray((np.clip(cv2.resize(Lr, bd.size, interpolation=cv2.INTER_AREA if bd.width < SW else cv2.INTER_CUBIC), 0, 1) * 255).astype(np.uint8)); bd.paste(kaca, (0, 0), mk); A = np.asarray(bd.resize((bw, bh), Image.LANCZOS), np.float32) / 255; yy, xx = np.mgrid[0:bh, 0:bw]; kil = np.clip(1 - np.abs((xx * .9 + yy * .45) / bw - .62) / .16, 0, 1)[..., None] * .045; A = np.dstack([np.clip(A[..., :3] + kil, 0, 1), A[..., 3]])
    mir = 3.2 + .5 * math.sin(t * .7); M = cv2.getRotationMatrix2D((bw / 2, bh / 2), mir, 1); M[0, 2] += cx - bw / 2; M[1, 2] += cy - bh / 2 + 5 * k * math.sin(t * .9); P = cv2.warpAffine(np.dstack([A[..., :3] * A[..., 3:], A[..., 3]]), M, (W, H), flags=cv2.INTER_CUBIC); a = np.clip(P[..., 3:], 0, 1)
    by = cv2.GaussianBlur(cv2.warpAffine(a[..., 0], np.float32([[1, 0, 14 * k], [0, 1, 26 * k]]), (W, H)), (0, 0), 24 * k)[..., None]; pj_ = Lr.mean((0, 1)); sinar = cv2.GaussianBlur(a[..., 0], (0, 0), 90 * k)[..., None] * pj_ * .35; o = (o + sinar) * (1 - .6 * by); warna = np.array(q.get("tangan", (16, 16, 18)), np.float32) / 255
    def bola(o, x, y, r):                 # tangan bulat (aturan desain): bola dengan cahaya tepi, tanpa jari
        Y, X = np.ogrid[:H, :W]; D = np.hypot(X - x, Y - y); m = np.clip(r - D + .5, 0, 1)[..., None]; tepi = np.clip((D / r - .80) / .20, 0, 1)[..., None] * np.clip(.35 - (Y - y) / r * .8, 0, 1)[..., None]; return o * (1 - m) + (warna + tepi * np.array([.62, .44, .22])) * m
    p = lambda x, y: tuple(M @ np.array([x, y, 1.0])); rr = 118 * k; o = bola(o, *p(bw * .96, bh * .80), rr); o = o * (1 - a) + P[..., :3]; return bola(o, *p(bw * .0, bh * .93), rr)
