"""ALAM — lingkungan plat yang tidak membeku: daun dan rumput tertiup angin, kain/tirai, riak air, uap minuman, cahaya yang bernapas.
Semua dihitung di atas plat 3D memakai peta kedalaman dan letak dunia nyata, jadi tertutup benda dan ikut bergerak bersama kamera.

Otomatis: daun/rumput (dikenali dari warna dan tinggi di dunia), uap di cangkir set `kafe:`, lampu jauh berubah pelan, sorot kendaraan lewat di jendela kafe malam.
Di film.yaml, pada plat:  alam: {daun: 1, uap: [[x,y,z],..], lampu: 1, sorot: 1, kain: [[x0,y0,x1,y1,kuat],..], air: [[x0,y0,x1,y1,kuat],..]}   diam: [[x0,y0,x1,y1],..] = tiang/benda kaku yang ikut terbawa daun. (0 = mati; wilayah = pecahan 0..1 gambar plat)
Tidak ada perubahan cahaya cepat: semua di bawah 0,6 Hz.
"""
import math
from functools import lru_cache
import numpy as np, cv2
CANGKIR = {"s4": ((-.86, 1.50, .855), (-.78, 1.86, .855), (-.40, 1.88, .855), (-.33, 1.72, .855)), "kafe": ((-.82, 1.46, .855), (-.33, 1.72, .855))}


def bawaan(d):
    """setelan alam untuk satu plat"""
    a = dict(d.get("alam") or {}) if d.get("alam", 1) != 0 else dict(daun=0, uap=[], lampu=0, sorot=0); st = str(d.get("set", ""))
    if st.startswith("kafe:"): a.setdefault("uap", CANGKIR["s4"] if ":s4" in st else CANGKIR["kafe"] if "luar" not in st and ":s1" not in st and ":s2" not in st and ":s3" not in st else ()); a.setdefault("sorot", 1 if a["uap"] else 0)
    if d.get("urutan") == "tuang": a.setdefault("uap", ((-2.405, .30, 1.165, .8),))
    a.setdefault("daun", 1); a.setdefault("uap", ()); a.setdefault("lampu", 1); a.setdefault("sorot", 0); return a


def _halus(x, s): return cv2.GaussianBlur(x, (0, 0), s)


@lru_cache(maxsize=4)
def medan(nama, kunci):
    """peta tetap per plat (ukuran kecil): bobot daun & rumput, fase angin, lampu jauh, kedalaman"""
    import mesin as F
    im, iv, c, M, *_f = F.plate(nama); sk = 480 / im.shape[1]; g = cv2.resize(im, None, fx=sk, fy=sk, interpolation=cv2.INTER_AREA); h, w = g.shape[:2]; z = 1 / np.maximum(cv2.resize(iv, (w, h), interpolation=cv2.INTER_AREA), 1e-4); q = c.get("wref", c["w"]) / w
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32) * im.shape[1] / w, np.arange(h, dtype=np.float32) * im.shape[0] / h); x, y = (X - c["cx"]) / c["f"] * z, -(Y - c["cy"]) / c["f"] * z; tinggi = M[2, 0] * x + M[2, 1] * y - M[2, 2] * z + M[2, 3]
    r, gr, b = g[..., 0], g[..., 1], g[..., 2]; mx, mn = g.max(2), g.min(2); hijau = np.clip((gr - np.maximum(r * .92, b)) / np.maximum(mx, .03) * 9, 0, 1) * np.clip((mx - .015) * 40, 0, 1) * np.clip(((mx - mn) / np.maximum(mx, .03) - .12) * 6, 0, 1)
    if c.get("layar"):          # layar kunci hijau bukan tanaman: tanpa ini layar ikut tertiup angin dan tepinya bergelombang
        v = [_f[0] @ np.array([*q_, 1.0]) for q_ in c["layar"]]
        if all(-u[2] > .03 for u in v): pg = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(pg, np.int32([[(c["cx"] + c["f"] * u[0] / -u[2]) * w / im.shape[1], (c["cy"] - c["f"] * u[1] / -u[2]) * h / im.shape[0]] for u in v]), 1); hijau = hijau * (cv2.dilate(pg, np.ones((9, 9))) == 0)
    dekat = z < 60; benih = ((hijau > .4) & (tinggi > .35) & dekat).astype(np.float32); pdt = _halus(benih, 13); zs = _halus(benih * z, 13) / np.maximum(pdt, 1e-4)          # daun gelap ikut: sekitar benih hijau dan pada kedalaman yang sama
    batang = _halus(((r > gr * 1.12) & (tinggi < 2.6)).astype(np.float32), 2.5); daun = ((pdt > .035) & (np.abs(z - zs) < .28 * zs) & (tinggi > .35)).astype(np.float32); daun = np.clip(_halus(daun, 4.5) * 1.2 - .1, 0, 1) * np.clip(1 - batang * 1.6, 0, 1); rumput = np.clip(_halus(hijau * (tinggi < .30) * (tinggi > -.4) * dekat, 3), 0, 1)
    if daun.mean() < .004: daun = daun * 0
    n1, n2 = F._noise(11), F._noise(12); f1, f2 = (cv2.resize(n, (max(w, h),) * 2, interpolation=cv2.INTER_CUBIC)[:h, :w] for n in (n1, n2)); lum = g.max(2); dalam = np.median(z[h // 3:]); tk = ((lum > .40) & (z > max(3.2, dalam * .9)) & (tinggi > .8)).astype(np.uint8); nl, lb, st, _c = cv2.connectedComponentsWithStats(tk, connectivity=4); r_ = np.random.default_rng(5).random(nl).astype(np.float32); kecil = (st[:, 4] < .006 * w * h) & (st[:, 4] > 5); kecil[0] = False          # tiap lampu punya fase sendiri; langit dan bidang terang luas tidak ikut
    lampu = _halus(kecil[lb].astype(np.float32), 1.6); fase = cv2.dilate(np.where(kecil[lb], r_[lb], 0).astype(np.float32), np.ones((9, 9)))
    return dict(daun=daun.astype(np.float32), rumput=rumput.astype(np.float32), f1=f1, f2=f2, lampu=lampu, fase=fase, z=z.astype(np.float32), tinggi=tinggi.astype(np.float32), f=c["f"] , q=im.shape[1] / w, w=w, h=h, ada=float(daun.mean() + rumput.mean()))


def geser(nama, a, T):
    """(dx, dy) dalam piksel plat pada kisi kecil, atau None bila tidak ada yang bergerak"""
    m = medan(nama, 0); kain, air = a.get("kain") or (), a.get("air") or ()
    if not kain and not air and (not a["daun"] or m["ada"] < .006): return None
    dx = np.zeros((m["h"], m["w"]), np.float32); dy = dx.copy(); tiup = .55 + .30 * math.sin(T * .43) + .22 * math.sin(T * .27 + 1.7)          # embusan datang dan pergi
    dm = np.ones_like(dx)
    for x0, y0, x1, y1 in a.get("diam") or (): dm[int(y0 * m["h"]):int(y1 * m["h"]), int(x0 * m["w"]):int(x1 * m["w"])] = 0
    if a["daun"] and m["ada"] >= .006:
        p1, p2 = m["f1"] * 9, m["f2"] * 14; pxm = np.minimum(m["f"] / np.maximum(m["z"], .6), 900); A = float(a["daun"]) * pxm
        dahan = np.sin(1.15 * T + p1 * .55) * .6 + .4 * np.sin(1.9 * T + p1); helai = np.sin(3.4 * T + p2) * .6 + .4 * np.sin(5.3 * T + p2 * 1.7)          # dahan mengayun lambat, daun bergetar di atasnya
        tg = np.clip((m["tinggi"] - .3) / 3.2, .15, 1.3); dx += m["daun"] * A * tiup * (.020 * tg * (dahan + .5) + .0062 * helai); dy += m["daun"] * A * tiup * (.007 * tg * np.sin(1.4 * T + p1 * .8) + .0042 * np.sin(3.9 * T + p2 * 1.2))
        dx += m["rumput"] * np.minimum(A, 420) * tiup * .0045 * np.sin(2.3 * T + p1 * 1.6)
        if a.get("diam"): dm = _halus(dm, 3); dx *= dm; dy *= dm
    U, V = np.meshgrid((np.arange(m["w"], dtype=np.float32) + .5) / m["w"], (np.arange(m["h"], dtype=np.float32) + .5) / m["h"]); W_ = m["w"] * m["q"]
    kotak = lambda x0, y0, x1, y1, t=.012: np.clip((U - x0) / t, 0, 1) * np.clip((x1 - U) / t, 0, 1) * np.clip((V - y0) / t, 0, 1) * np.clip((y1 - V) / t, 0, 1)
    for x0, y0, x1, y1, *k in kain:          # tergantung dari atas: gelombang merambat turun, ujung bawah paling bebas
        v = np.clip((V - y0) / (y1 - y0), 0, 1); u = (U - x0) / (x1 - x0); dx += kotak(x0, y0, x1, y1) * v ** 1.4 * W_ * .010 * (k[0] if k else 1) * (np.sin(1.5 * T - 3.2 * v + 5 * u) + .4 * np.sin(2.7 * T - 6 * v + 9 * u) + .5 * tiup)
    for x0, y0, x1, y1, *k in air: q = kotak(x0, y0, x1, y1, .03) * W_ * .0022 * (k[0] if k else 1); dx += q * np.sin(V * 260 + 2.1 * T + m["f1"] * 6); dy += q * .8 * np.sin(V * 190 - 1.7 * T + m["f2"] * 8)
    return dx, dy, m["q"]


def cahaya(im, peta, nama, a, T, F):
    """lampu jauh bernapas pelan dan tidak serempak; sorot kendaraan sesekali menyapu dinding dan jendela belakang. peta = (px, py) letak plat tiap piksel kecil"""
    m = medan(nama, 0); W, H = F.W, F.H; w3, h3 = peta[0].shape[1], peta[0].shape[0]; px, py = peta[0] / m["q"], peta[1] / m["q"]; tambah = None
    if a["lampu"] and m["lampu"].mean() > .002:
        l = cv2.remap(m["lampu"], px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); f = cv2.remap(m["fase"], px, py, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); k = l * float(a["lampu"]) * (.10 * np.sin(.9 * T + f * 26) + .07 * np.sin(1.9 * T + f * 41)); im *= 1 + cv2.resize(k.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    if a["sorot"]:
        per = 7.4; i = math.floor(T / per); u = (T / per - i - .18 * ((i * 37) % 5) / 5) * 2.0
        if 0 < u < 1:
            arah = 1 if (i * 7) % 3 else -1; x = (u if arah > 0 else 1 - u) * 1.5 - .25; X = np.arange(w3, dtype=np.float32) / w3; Z = cv2.remap(m["z"], px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); s = np.exp(-((X - x) / .16) ** 2)[None] * np.clip((Z - np.median(m["z"]) * .9) / 1.5, 0, 1) * math.sin(math.pi * u) ** 2 * .10 * float(a["sorot"])
            im += cv2.resize(s.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * np.array((1, .86, .62), np.float32) * (.25 + im)
    return im


def uap(im, inv, pl, cam, titik, T, F, kuat=1.0):
    """uap minuman: berkas tipis naik, meliuk, melebar, lalu hilang. Dihitung di titik dunia dan tertutup benda di depannya"""
    n = F._noise(21); N = n.shape[0]
    for i, (x, y, z, *k) in enumerate(titik):
        X, Y, Z = F.world(pl, (x, y, z)); d = Z - cam.tz
        if d < .4: continue
        fx, fy, m = cam.out(X, Y, Z); t_ = .30 * m; l_ = .13 * m; x0, x1, y0, y1 = int(fx - l_), int(fx + l_), int(fy - t_), int(fy)
        if x1 <= 2 or x0 >= F.W - 2 or y1 <= 2 or y0 >= F.H - 2 or y1 - y0 < 8: continue
        w, h = min(120, x1 - x0), min(260, y1 - y0); v = np.linspace(1, 0, h, dtype=np.float32)[:, None]; u = np.linspace(-1, 1, w, dtype=np.float32)[None]; s = i * 1.9
        tengah = v * (.30 * np.sin(2.2 * v * 2 - .9 * T + s) + .16 * np.sin(6.1 * v - 1.7 * T + s * 2) + .10 * math.sin(.4 * T + s)); lb = .13 + .42 * v
        q = (u - tengah) / lb; P = lambda fu, fv, l: cv2.remap(n, (((q + 3) * .5 * fu + s * 40) % (N - 1)).astype(np.float32), np.broadcast_to((v * fv + T * l + s * 57) % (N - 1), q.shape).astype(np.float32), cv2.INTER_LINEAR)
        a = np.exp(-q * q * 1.7) * np.clip(P(46, 105, 46) * 1.5 - .18 + .35 * P(88, 210, 78), 0, 1) * np.clip(v / .10, 0, 1) * (1 - v) ** 1.25; a = a.astype(np.float32) * .50 * kuat * (k[0] if k else 1) * (.8 + .2 * math.sin(.5 * T + s))
        a = cv2.GaussianBlur(cv2.resize(a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC), (0, 0), max(.8, .004 * m)); F.paste(im, np.array((.96, .93, .88), np.float32), np.clip(a, 0, 1), x0, y0, inv, Z + .02)


@lru_cache(maxsize=8)
def _titik_teks(teks, n=520):
    """titik-titik merata pada bentuk tulisan, satuan tinggi huruf, pusat (0, 0)"""
    from pathlib import Path
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[5] / "assets/fonts/Poppins-SemiBold.ttf"), 200); b = f.getbbox(teks); g = Image.new("L", (b[2] - b[0] + 20, b[3] - b[1] + 20)); ImageDraw.Draw(g).text((10 - b[0], 10 - b[1]), teks, font=f, fill=255); m = np.asarray(g) > 127; tepi = m & ~cv2.erode(m.astype(np.uint8), np.ones((3, 3)), iterations=9).astype(bool); y, x = np.nonzero(tepi); r = np.random.default_rng(5); P = np.stack([x, y], 1).astype(np.float32)[r.permutation(len(x))]; pilih, jarak = [], math.sqrt(len(x) / n) * .95
    grid = {}
    for p in P:          # sebaran berjarak (cakram Poisson): huruf terbaca rapi, bukan gumpalan acak
        k = (int(p[0] // jarak), int(p[1] // jarak))
        if any(np.hypot(*(p - q)) < jarak for a in (-1, 0, 1) for b_ in (-1, 0, 1) for q in grid.get((k[0] + a, k[1] + b_), ())): continue
        grid.setdefault(k, []).append(p); pilih.append(p)
    P = np.array(pilih); h = m.shape[0] - 20; return np.stack([(P[:, 0] - m.shape[1] / 2) / h, (m.shape[0] / 2 - P[:, 1]) / h], 1)


@lru_cache(maxsize=8)
def _titik_bentuk(nama):
    """titik pada garis bentuk (tanpa huruf): kupu | hati, satuan tinggi bentuk, pusat (0, 0)"""
    import lambang as LB
    if nama == "hati": a = np.linspace(0, 2 * math.pi, 240); U = [np.stack([np.sin(a) ** 3, (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16], 1) * q for q in (.62, .40)]
    else: U = [np.stack([sg * q[:, 0], q[:, 1]], 1) * f for q in (LB._ATAS, LB._BAWAH) for sg in (-1, 1) for f in (1, .62)] + [np.array([(0, -.25), (0, .20)]), np.array([(0, .2), (.07, .34), (.16, .42)]), np.array([(0, .2), (-.07, .34), (-.16, .42)])]
    O = []
    for P in U:
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = np.arange(0, l[-1], .030); O.append(np.stack([np.interp(x, l, P[:, e]) for e in (0, 1)], 1))
    return np.concatenate(O)


def kembang_api(im, inv, pl, cam, daftar, T, F):
    """kembang api di langit jauh: [{t, pos: [x, y, z] meter, r: jari-jari meter, warna: [r, g, b], teks, tahan}]. Dihitung di titik dunia dan tertutup gedung/tokoh.
    `bentuk` (kupu | hati) atau `teks`: percikan membentuk gambar/tulisan lalu luruh. Terang naik dan turun perlahan; tidak ada kilat layar penuh."""
    W, H = F.W, F.H; q = 2 if W >= 1000 else 1; w, h = W // q, H // q; K = np.zeros((h, w, 3), np.float32); ada = False; pendar = np.zeros(3, np.float32); sub = 8
    def pr(X, Y, Z):
        a, b, c = F.world(pl, (X, Y, Z)); return cam.out(a, b, c)
    for i, k in enumerate(daftar):
        t = T - k["t"]; x, y, z = k["pos"]; R_ = float(k.get("r", 9)); c = np.array(k.get("warna", (1, .72, .34)), np.float32); tk = k.get("teks") or k.get("bentuk"); tahan = float(k.get("tahan", 2.6)); habis = tahan + 2.2 if tk else 2.7
        if not -1.1 < t < habis: continue
        ada = True; ux, uy, m = pr(x, y, z); L = np.zeros((h, w), np.uint8); r = np.random.default_rng(100 + i * 7)
        if t < 0:          # roket naik dengan ekor tipis
            for j in range(9):
                s = 1 + (t - j * .022) / 1.1; e = 1 - (1 - max(0, s)) ** 2; px, py = ux + m * .5 * math.sin(s * 5 + i), uy + (1 - e) * m * R_ * 2.6; cv2.circle(L, (int(px / q * sub), int(py / q * sub)), int(max(1, m * .05 / q) * sub), int(180 * (1 - j / 9)), -1, cv2.LINE_AA, 3)
            K += L[..., None].astype(np.float32) / 200 * np.array((1, .82, .55), np.float32); continue
        if tk:
            P = _titik_teks(tk) if k.get("teks") else _titik_bentuk(tk); n = len(P); sudut = r.random(n) * 6.283; dorong = r.random(n)
            def letak(t_):
                e = 1 - math.exp(-3.4 * max(0, t_)); e2 = 1 - (1 - min(1, t_ / 1.15)) ** 3; bl = np.stack([np.cos(sudut), np.sin(sudut)], 1) * (.5 + .9 * dorong)[:, None] * e * 1.1; lp = max(0, t_ - tahan); return bl * (1 - e2) + P * e2 + np.stack([.05 * np.sin(sudut * 3) * lp, -(.10 + .30 * dorong) * lp * lp], 1)
            A, B = letak(t), letak(t - .05); terang = np.clip(t / .18, 0, 1) * np.clip(1 - (t - tahan - dorong * .8) / 1.2, 0, 1) * (.86 + .14 * np.sin(t * 3.1 + sudut * 5)); tebal = max(1, m * R_ * .020 / q)
        else:
            n = int(k.get("n", 110)); f = r.random(n) * 2 - 1; g = r.random(n) * 6.283; s = np.sqrt(1 - f * f); D = np.stack([s * np.cos(g), f], 1) * (.86 + .14 * r.random(n))[:, None]
            letak = lambda t_: D * (1 - math.exp(-2.6 * max(0, t_))) - np.array((0, .085)) * max(0, t_) ** 2
            A, B = letak(t), letak(t - .11 - .05 * min(1, t)); terang = np.clip(t / .10, 0, 1) * np.clip(1 - (t - .5 - .7 * r.random(n)) / 1.4, 0, 1) ** 1.3 * (.8 + .2 * np.sin(t * 3.3 + g * 4)); tebal = max(1, m * R_ * .011 / q)
        pa, pb = (np.stack([(ux + v[:, 0] * m * R_) / q, (uy - v[:, 1] * m * R_) / q], 1) * sub for v in (A, B))
        for (a0, a1), (b0, b1), v in zip(pa, pb, terang):
            if v > .02: cv2.line(L, (int(b0), int(b1)), (int(a0), int(a1)), int(110 * v), max(1, int(round(tebal))), cv2.LINE_AA, 3); cv2.circle(L, (int(a0), int(a1)), int(tebal * .62 * sub), min(255, int(200 * v)), -1, cv2.LINE_AA, 3)
        K += L[..., None].astype(np.float32) / 200 * (c * 1.25 + .18); pendar += c * float(np.mean(terang)) * (R_ / 14)
    if not ada: return im
    s1, s2 = max(1.2, w * .006), w * .035; K = K * 1.05 + cv2.GaussianBlur(K, (0, 0), s1) * 1.1 + cv2.resize(cv2.GaussianBlur(cv2.resize(K, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), s2 / 4), (w, h)) * 1.5
    K = cv2.resize(K, (W, H), interpolation=cv2.INTER_LINEAR) if q > 1 else K; iv = inv if inv.shape[:2] == (H, W) else cv2.resize(inv, (W, H)); langit = cv2.GaussianBlur((iv < 1 / 150).astype(np.float32), (0, 0), 1.0)[..., None]
    im += K * langit + im * np.minimum(pendar, 1.1) * .42 * (1 - langit); return im
