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
