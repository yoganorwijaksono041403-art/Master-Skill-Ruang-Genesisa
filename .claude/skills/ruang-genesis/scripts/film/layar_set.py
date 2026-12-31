"""LAYAR DI DALAM SET (ATM, papan kurs, monitor, TV, papan bandara): isi bergerak dipasang pada bidang hijau plat `kota:` (cam.json `layar`), mengikuti kamera.

film.yaml, pada plat:   kurs: {set: "kota:x_kurs", isi_layar: {jenis: kurs, judul: "KURS HARI INI", utama: [USD, 16200, 18700], lain: [[SGD, 12500]], mulai: "awal:1"}}
jenis: grafik {judul, sub, akhir: -9.8, mulai, lama} | kurs {judul, utama: [nama, dari, ke], lain: [[nama, nilai]], mulai, lama} | tabel {judul, baris: [[jam, tujuan, status_awal, status_akhir]], mulai}
       | peringatan {judul, besar, kecil, warna} | berita {judul, sub, jalan} | gambar {berkas: nama di <proyek>/img}
Tanpa isi_layar, layar gelap (mati). Angka selalu dari naskah atau riset, tidak dikarang mesin.
"""
import math
from functools import lru_cache
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import jalur
sm = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
MERAH, HIJAU = (240, 58, 50), (60, 205, 125)
@lru_cache(None)
def F(n, s): return ImageFont.truetype(str(jalur.RG / "assets/fonts" / {"b": "Poppins-SemiBold.ttf", "m": "Poppins-Medium.ttf", "o": "Oswald-Bold.ttf"}[n]), s)
def _muat(d, s, n, uk, w):
    while uk > 12 and d.textlength(s, font=F(n, uk)) > w: uk -= 2
    return F(n, uk)
rb = lambda v: f"{int(round(v)):,}".replace(",", ".")


def grafik(t, q, W, H):
    v1 = float(q.get("akhir", -5)); naik = v1 > 0; c = HIJAU if naik else MERAH; a = q["mulai"]; u = .38 + .62 * sm((t - a) / float(q.get("lama", 2.6))); im = Image.new("RGB", (W, H), (8, 10, 15)); d = ImageDraw.Draw(im); k = H / 700
    for i in range(1, 9): d.line((0, i * H / 9, W, i * H / 9), fill=(22, 27, 36)); d.line((i * W / 9, 0, i * W / 9, H), fill=(22, 27, 36))
    r = np.random.default_rng(sum(map(ord, q.get("judul", "x")))); n = 64; x = np.linspace(0, 1, n); y = .25 + .1 * np.sin(x * 9) + .55 * np.clip((x - .38) / .62, 0, 1) ** 1.35 + r.normal(0, .016, n); y = 1 - y if naik else y; rr = r.random(n); m = max(4, int(u * n)); P = []
    for i in range(m):
        X = 24 * k + i * (W - 60 * k) / n; p, o = (H * (.30 + .60 * y[max(0, i - j)]) for j in (0, 1)); col = HIJAU if p < o else MERAH; s = (6 + rr[i] * 16) * k; d.line((X + 5 * k, min(p, o) - s, X + 5 * k, max(p, o) + s), fill=col, width=max(1, int(2 * k))); d.rectangle((X, min(p, o), X + 10 * k, max(p, o) + 3), fill=col); P.append((X + 5 * k, p))
    v = v1 * sm((t - a) / float(q.get("lama", 2.6))); d.line(P[-1] + (W, P[-1][1]), fill=c, width=max(1, int(2 * k))); s = f"{v:+.1f}%".replace(".", ","); f = F("o", int(84 * k)); d.text((W - 28 * k, 20 * k), s, font=f, fill=c, anchor="ra")
    d.text((28 * k, 18 * k), q.get("judul", ""), font=_muat(d, q.get("judul", ""), "o", int(66 * k), W - 80 * k - d.textlength(s, font=f)), fill=(240, 240, 242)); d.text((30 * k, 104 * k), q.get("sub", ""), font=F("m", int(32 * k)), fill=(150, 158, 172)); return im


def kurs(t, q, W, H):
    im = Image.new("RGB", (W, H), (10, 11, 14)); d = ImageDraw.Draw(im); h = int(H * .13); d.rectangle((0, 0, W, h), fill=(120, 20, 22)); j = q.get("judul", "KURS HARI INI"); d.text((W / 2, h / 2), j, font=_muat(d, j, "o", int(h * .64), W * .92), fill=(255, 240, 220), anchor="mm")
    n, a, b = q["utama"]; u = sm((t - q["mulai"]) / float(q.get("lama", 3))); L = q.get("lain") or []; y = H * (.28 if L else .55); d.text((W * .04, y), n, font=F("o", int(H * .15)), fill=(240, 240, 240), anchor="lm"); v = a + (b - a) * u; s = rb(round(v / 10) * 10 if abs(b - a) > 100 and u < 1 else v); d.text((W * .96, y), s, font=_muat(d, s, "o", int(H * .20), W * .62), fill=(255, 70, 54) if b > a else HIJAU, anchor="rm")
    for i, (n, v) in enumerate(L[:4]): y = H * (.46 + i * .135); d.line((W * .03, y - H * .065, W * .97, y - H * .065), fill=(40, 42, 50), width=3); d.text((W * .04, y), n, font=F("o", int(H * .085)), fill=(200, 204, 212), anchor="lm"); d.text((W * .96, y), rb(v), font=F("o", int(H * .095)), fill=(230, 232, 236), anchor="rm")
    return im


def tabel(t, q, W, H):
    B = q["baris"]; im = Image.new("RGB", (W, H), (9, 11, 16)); d = ImageDraw.Draw(im); h = H * .15; d.rectangle((0, 0, W, h), fill=(24, 46, 86)); d.text((W * .02, h / 2), q.get("judul", ""), font=F("o", int(h * .62)), fill=(255, 255, 255), anchor="lm"); r = (H - h) / max(5, len(B))
    for i, b in enumerate(B):
        y = h + i * r; d.rectangle((0, y, W, y + r - 3), fill=(16, 20, 28) if i % 2 else (12, 15, 22)); f = F("b", max(10, min(int(r * .5), int(W * .040)))); ub = len(b) > 3 and t > q["mulai"] + i * .42; st = str(b[3] if ub else b[2]) if len(b) > 2 else ""
        d.text((W * .02, y + r / 2), str(b[0]), font=f, fill=(255, 206, 90), anchor="lm"); d.text((W * .19, y + r / 2), str(b[1]), font=f, fill=(236, 238, 242), anchor="lm"); d.text((W * .98, y + r / 2), st, font=f, fill=MERAH if ub else HIJAU, anchor="rm")
    return im


def peringatan(t, q, W, H):
    im = Image.new("RGB", (W, H), tuple(q.get("warna", (14, 43, 78)))); d = ImageDraw.Draw(im); k = H / 582; d.rectangle((0, 0, W, 96 * k), fill=tuple(int(v * .7) for v in q.get("warna", (14, 43, 78)))); j = q.get("judul", ""); d.text((W / 2, 48 * k), j, font=_muat(d, j, "o", int(48 * k), W * .9), fill=(255, 217, 138), anchor="mm")
    c = W / 2; d.polygon([(c, 124 * k), (c - 80 * k, 262 * k), (c + 80 * k, 262 * k)], outline=(255, 196, 60), width=max(2, int(9 * k))); d.text((c, 220 * k), "!", font=F("b", int(84 * k)), fill=(255, 196, 60), anchor="mm")
    for i, s in enumerate(str(q.get("besar", "")).split("|")): d.text((c, (338 + i * 72) * k), s, font=_muat(d, s, "o", int(62 * k), W * .92), fill=(255, 255, 255), anchor="mm")
    s = str(q.get("kecil", "")); d.text((c, 510 * k), s, font=_muat(d, s, "m", int(30 * k), W * .92), fill=(190, 206, 228), anchor="mm"); return im


def berita(t, q, W, H):
    im = Image.new("RGB", (W, H), (18, 30, 56)); d = ImageDraw.Draw(im); k = H / 540
    for i in range(7): x = W * (i / 6) + 30 * math.sin(t * .4 + i); d.polygon([(x, 0), (x + 90 * k, 0), (x - 40 * k, H), (x - 130 * k, H)], fill=(24 + i * 3, 42 + i * 4, 78 + i * 5))
    d.rounded_rectangle((28 * k, 24 * k, 190 * k, 74 * k), 8, fill=(176, 22, 26)); d.text((109 * k, 49 * k), "BERITA", font=F("o", int(32 * k)), fill=(255, 255, 255), anchor="mm"); y = H * .58; j = q.get("judul", ""); d.rectangle((0, y, W, y + 96 * k), fill=(176, 22, 26)); d.text((26 * k, y + 48 * k), j, font=_muat(d, j, "o", int(58 * k), W * .94), fill=(255, 255, 255), anchor="lm")
    s = q.get("sub", ""); d.rectangle((0, y + 96 * k, W, y + 160 * k), fill=(240, 240, 242)); d.text((26 * k, y + 128 * k), s, font=_muat(d, s, "b", int(34 * k), W * .94), fill=(24, 28, 38), anchor="lm"); r = str(q.get("jalan", "")); d.rectangle((0, y + 160 * k, W, H), fill=(10, 14, 24))
    if r: f = F("m", int(30 * k)); r += "     •     "; w = d.textlength(r, font=f); o = -(t * 90 * k) % w - w; [d.text((o + i * w, y + 192 * k), r, font=f, fill=(255, 214, 120), anchor="lm") for i in range(int(W / w) + 3)]
    return im


def grafis(t, q, W, H):
    """motion graphics dari skill gerak-grafis di layar set: {jenis: grafis, isi: {jenis, tema, isi}, dari, lama}"""
    import sys; p = str(jalur.RG / ".claude/skills/gerak-grafis/scripts"); p in sys.path or sys.path.append(p); import grafis as G, kanvas as KV
    z = q["isi"]; lama = KV.SKALA; KV.SKALA = float(z.get("skala", 1.0 if z["jenis"] in ("kinetik", "ungkap", "judul", "ruang", "logo", "identitas", "pembuka", "penutup", "partikel") else 1.45))
    try: return Image.fromarray(np.asarray(G.gambar(z["jenis"], W, H, max(0.0, t - q["dari"]), q["lama"], z.get("isi"), z.get("tema", "emas")))[..., :3])
    finally: KV.SKALA = lama
def gambar(t, q, W, H): return Image.open(jalur.gambar(q["berkas"])).convert("RGB").resize((W, H), Image.LANCZOS)
JENIS = dict(grafik=grafik, kurs=kurs, tabel=tabel, peringatan=peringatan, berita=berita, gambar=gambar, grafis=grafis)


def pasang(im, pl, cam, isi, t, F_):
    """im float 0..1 sesudah warp; pl = plate(); ganti bidang hijau dengan isi layar"""
    P = pl[2].get("layar")
    if not P: return im
    M = pl[4]; q = [M @ np.array([*p, 1.0]) for p in P]
    if any(-v[2] < .03 for v in q): return im
    D = np.float32([cam.out(v[0], v[1], -v[2])[:2] for v in q]); w, h = (np.linalg.norm(np.array(P[1]) - P[0]), np.linalg.norm(np.array(P[2]) - P[1])); W = 960; H = max(200, int(W * h / max(w, 1e-6)))
    if H > 1400: W, H = int(W * 1400 / H), 1400
    if isi and isi.get("jenis") not in JENIS: raise SystemExit(f"isi_layar jenis '{isi.get('jenis')}' tidak ada; pilihan: {', '.join(JENIS)}")
    s = np.asarray(JENIS[isi["jenis"]](t, isi, W, H) if isi else Image.new("RGB", (W, H), (5, 6, 9)), np.float32) / 255
    if isi and isi.get("samar"): s = cv2.GaussianBlur(s, (0, 0), float(isi["samar"]))          # di luar fokus saat close-up tokoh
    A = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), D); y = cv2.warpPerspective(s, A, (F_.W, F_.H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); g = np.zeros((F_.H, F_.W), np.float32); cv2.fillConvexPoly(g, D.astype(np.int32), 1.0); g = cv2.dilate(g, np.ones((9, 9)))
    hj = np.clip((im[..., 1] - np.maximum(im[..., 0], im[..., 2]) - .05) / .10, 0, 1) * g; k = cv2.GaussianBlur(hj, (0, 0), .8)[..., None]; o = im * (1 - k) + y * k; d = o[..., 1] - np.maximum(o[..., 0], o[..., 2]); sisa = np.clip(d, 0, None) * g * np.clip(hj * 4, 0, 1) * (1 - k[..., 0]); o[..., 1] -= sisa; return np.clip(o, 0, 1)
