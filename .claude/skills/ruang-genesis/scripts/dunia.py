"""RUANG GENESIS — dunia 3D dari pindaian HDR tempat nyata (Poly Haven, CC0).

Panorama HDR diproyeksikan dari titik rekamnya ke geometri 3D (lantai, dinding, plafon), lalu difilmkan kamera
perspektif yang benar-benar berpindah (dolly, tracking, orbit, crane) -> paralaks & perspektif asli di tiap frame.
Karakter 2.5D berdiri di koordinat dunia yang sama: skala, bayangan jatuh, pantulan lantai, dan warna cahayanya
dihitung dari HDR yang sama. Shot memakainya lewat `world: {hdr, yaw, wall, ceil, ...}`.
"""
from __future__ import annotations
import math, os
from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
HDR_DIR = REPO / "assets" / "cache" / "hdri_8k"
CACHE = REPO / "assets" / "cache" / "dunia"
SPAN = 124.0                                     # derajat yaw yang disimpan di sekitar arah pandang
DEF = dict(h=1.55, wall=7.0, ceil=None, dist=2.55, fov=36.0, ev=0.0, sat=1.0, tint=(1, 1, 1), con=1.16, haze=0.018,
           haze_col=None, gloss=0.0, blur=1.0, pitch=-2.0, camz=1.32, shadow=0.85, yaw=0.0)


def _tone(x):                                    # kurva film (ACES, Narkowicz)
    return np.clip(x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)


def _disk(r):
    r = max(1, int(round(r)))
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    k = (x * x + y * y <= (r + .3) ** 2).astype(np.float32)
    return k / k.sum()


def spec(w):
    return {**DEF, **w}


def _key(w):
    import hashlib, json
    return f"{w['hdr']}_{hashlib.md5(json.dumps({k: w[k] for k in ('hdr', 'yaw', 'ev', 'sat', 'tint', 'con', 'blur')}, default=list).encode()).hexdigest()[:8]}"


def prepare(w):
    """Potong + beri bokeh (dalam cahaya linear) + grading; simpan ke cache. Mengembalikan jalur berkas."""
    w = spec(w)
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (_key(w) + ".npz")
    if f.exists():
        return f
    p = cv2.imread(str(HDR_DIR / (w["hdr"] + ".hdr")), cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32)
    H, W = p.shape[:2]
    # --- cahaya untuk karakter: iradiansi dari kiri / kanan / depan (relatif kamera) + arah cahaya utama
    s = cv2.resize(p, (256, 128), interpolation=cv2.INTER_AREA)
    el = (0.5 - (np.arange(128) + .5) / 128) * math.pi
    az = ((np.arange(256) + .5) / 256 - .5) * 2 * math.pi - math.radians(w["yaw"])
    E, A = np.meshgrid(el, az, indexing="ij")
    D = np.stack([np.cos(E) * np.sin(A), np.cos(E) * np.cos(A), np.sin(E)], -1)      # x kanan, y depan, z atas
    dom = np.cos(E)[..., None]

    def irr(n):
        c = np.clip((D * np.array(n)).sum(-1), 0, 1)[..., None] * dom
        return (s * c).sum((0, 1)) / c.sum()
    lights = np.stack([irr(n) for n in ((-1, .25, .25), (1, .25, .25), (0, -1, .35), (0, .9, .4))])
    lum = s.mean(-1) * np.cos(E) * (E > .08)
    hot = lum * (s.mean(-1) >= np.percentile(s.mean(-1)[E > .08], 97))
    L = (D * hot[..., None]).sum((0, 1)); L = L / (np.linalg.norm(L) + 1e-6)
    direct = float(hot.sum() / (lum.sum() + 1e-6))
    # --- eksposur otomatis dari area pandang
    shift = int(round(W / 2 - (w["yaw"] / 360 + .5) * W))
    p = np.roll(p, shift, 1)
    cw = int(W * SPAN / 360); x0 = W // 2 - cw // 2
    q = p[:, x0:x0 + cw]
    mid = q[int(H * .3):int(H * .72), cw // 4:3 * cw // 4].mean(-1)
    exp = 0.30 / float(np.exp(np.log(mid + 1e-4).mean())) * 2 ** w["ev"]
    q = np.minimum(q * exp, 24.0); lights = lights * exp

    def grade(x):
        x = x * np.array(w["tint"], np.float32)
        g = x.mean(-1, keepdims=True)
        x = np.maximum(0, g + (x - g) * w["sat"])
        y = _tone(x * .8) ** (1 / 2.2)
        y = np.clip(.5 + (y - .5) * w["con"], 0, 1) if w["con"] != 1 else y
        return (y * 255 + .5).astype(np.uint8)
    out = [grade(q)]
    for r, d in ((9 * w["blur"], 2), (15 * w["blur"], 3)):
        z = cv2.resize(q, (cw // d, H // d), interpolation=cv2.INTER_AREA)
        out.append(grade(np.maximum(0, cv2.filter2D(z, -1, _disk(r / d), borderType=cv2.BORDER_REPLICATE))))
    g = lambda c: _tone(np.clip(c * np.array(w["tint"]), 0, 20) * .8) ** (1 / 2.2)
    tmp = str(f) + f".{os.getpid()}.npz"
    np.savez(tmp, a=out[0], b=out[1], c=out[2], lights=np.stack([g(c) for c in lights]), L=L, direct=direct)
    os.replace(tmp, f)
    return f


@lru_cache(maxsize=3)
def _load(key_path):
    z = np.load(key_path)
    return {k: z[k] for k in z.files}


_RAYS = {}


def camera(w, cam, k, t):
    """Posisi & arah kamera pada progres k (0..1). Koordinat: x kanan, y depan, z atas; titik rekam = (0,0,h)."""
    from common import smooth_noise
    mv, a = cam.get("move", "push_in"), float(cam.get("amount", 0.06)) / 0.06
    tgt = np.array([0.0, w["dist"], 1.0])
    c = np.array([0.0, -0.10, w["camz"]])
    s = 2 * k - 1
    if mv == "push_in": c[1] += -.42 * a + .62 * a * k
    elif mv == "pull_out": c[1] += .18 * a - .70 * a * k
    elif mv in ("orbit_left", "orbit_right"):
        g = math.radians(9.5 * a) * s * (1 if mv.endswith("right") else -1)
        r = tgt[1] - c[1]; c[0] = math.sin(g) * r; c[1] = tgt[1] - math.cos(g) * r
    elif mv in ("pan_left", "pan_right"):                         # tracking menyamping
        d = 1 if mv.endswith("right") else -1; c[0] += d * .34 * a * s; c[1] += .10 * k
    elif mv in ("rise", "lower"):
        d = 1 if mv == "rise" else -1; c[2] += d * .34 * a * s; c[1] += .16 * a * k
    else: c[0] += .12 * a * s; c[1] += .12 * k
    hh = float(cam.get("handheld", .35))
    c[0] += smooth_noise(t * .7, 3.1) * .018 * hh; c[2] += smooth_noise(t * .6, 7.7) * .014 * hh
    look = tgt - c
    yaw = math.atan2(look[0], look[1]) * (1.0 if mv.startswith("orbit") else .35)
    pitch = math.radians(w["pitch"]) - (c[2] - w["camz"]) * .30
    return c, yaw, pitch


def _basis(yaw, pitch):
    f = np.array([math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)])
    r = np.array([math.cos(yaw), -math.sin(yaw), 0.0])
    return r, np.cross(r, f), f


def project(P, camst, w, W, H):
    c, yaw, pitch = camst
    r, u, f = _basis(yaw, pitch)
    d = np.asarray(P, float) - c
    foc = W / 2 / math.tan(math.radians(w["fov"]) / 2)
    z = max(.05, float(d @ f))
    return W / 2 + foc * float(d @ r) / z, H / 2 - foc * float(d @ u) / z, z, foc


def background(w, camst, t, W, H):
    """Satu frame dunia 3D -> (RGB uint8, kedalaman)."""
    A = _load(str(prepare(w)))
    c, yaw, pitch = camst
    r, u, f = _basis(yaw, pitch)
    foc = W / 2 / math.tan(math.radians(w["fov"]) / 2)
    S = 2                                                       # peta koordinat mulus -> dihitung 1/2 resolusi
    ys, xs = np.mgrid[0:H + S:S, 0:W + S:S].astype(np.float32)
    X = (xs - W / 2) / foc; Y = (H / 2 - ys) / foc
    d = np.stack([(X * r[i] + Y * u[i] + f[i]).astype(np.float32) for i in range(3)], 0)
    inf = 1e6
    with np.errstate(divide="ignore", invalid="ignore"):
        tf = np.where(d[2] < -1e-4, (0 - c[2]) / d[2], inf)
        a = d[0] ** 2 + d[1] ** 2; b = c[0] * d[0] + c[1] * d[1]
        tw = (-b + np.sqrt(np.maximum(0, b * b - a * (c[0] ** 2 + c[1] ** 2 - w["wall"] ** 2)))) / a
        tc = np.where(d[2] > 1e-4, (w["ceil"] - c[2]) / d[2], inf) if w["ceil"] else inf
    T = np.minimum(np.minimum(tf, tw), tc).astype(np.float32)
    px, py, pz = c[0] + T * d[0], c[1] + T * d[1], c[2] + T * d[2] - w["h"]
    az = np.arctan2(px, py); el = np.arctan2(pz, np.sqrt(px * px + py * py))
    h0, w0 = A["a"].shape[:2]
    mx = (az / math.radians(SPAN) + .5) * w0 - .5; my = (.5 - el / math.pi) * h0 - .5
    up = lambda m: cv2.resize(m.astype(np.float32), (m.shape[1] * S, m.shape[0] * S), interpolation=cv2.INTER_LINEAR)[S // 2:, S // 2:][:H, :W]
    # setelah resize bilinear: pusat piksel kasar i -> S*i + (S-1)/2; geser S//2 mendekati posisi asal
    mx, my, D = up(mx), up(my), up(T)
    smp = lambda im: cv2.remap(im, (mx + .5) * im.shape[1] / w0 - .5, (my + .5) * im.shape[0] / h0 - .5, cv2.INTER_CUBIC if im is A["a"] else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    foc_d = w["dist"] - c[1]
    coc = np.clip(np.abs(1 - foc_d / D) * 1.75 * min(1.5, w["blur"]) - .18, 0, 2)      # lingkaran kabur lensa
    s0, s1, s2 = (smp(A[k]).astype(np.float32) for k in "abc")
    k1 = np.clip(coc, 0, 1)[..., None]; k2 = np.clip(coc - 1, 0, 1)[..., None]
    img = s0 * (1 - k1) + s1 * k1; img = img * (1 - k2) + s2 * k2
    if w["haze"] > 0:                                           # kabut volumetrik tipis yang mengalir
        n = _fog(t, W, H)
        q = 1 - np.exp(-w["haze"] * np.maximum(0, D - 1.2) * (.35 + 1.3 * n))
        col = np.array(w["haze_col"] or (A["lights"][3] * 255 * .9), np.float32)
        img = img * (1 - q[..., None]) + col * q[..., None]
    return np.clip(img, 0, 255).astype(np.uint8), D


_N = None


def _fog(t, W, H):
    global _N
    if _N is None:
        rng = np.random.default_rng(7); _N = np.zeros((256, 256), np.float32)
        for o, a in ((4, 1.), (8, .55), (16, .3), (32, .15)):
            g = rng.random((o, o)).astype(np.float32); g = np.pad(g, ((0, 1), (0, 1)), mode="wrap")
            _N += cv2.resize(g, (257, 257), interpolation=cv2.INTER_CUBIC)[:256, :256] * a
        _N = (_N - _N.min()) / (_N.max() - _N.min())
    w, h = W // 12, H // 12
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    s = lambda k, vx, vy: cv2.remap(_N, (xs * k + t * vx) % 256, (ys * k + t * vy) % 256, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    return cv2.resize(s(1.1, 5., -1.2) * .6 + s(2.3, -7., 1.6) * .4, (W, H), interpolation=cv2.INTER_LINEAR)


def place(img, w, camst, fig, foot, P, hpx, W, H):
    """Tempatkan figur RGBA (kaki di titik dunia P) + bayangan proyeksi, pantulan, dan cahaya HDR."""
    A = _load(str(prepare(w)))
    fx, fy, z, foc = project(P, camst, w, W, H)
    F = np.asarray(fig).astype(np.float32); al = F[..., 3] / 255.0
    fh, fw = al.shape; m = z / foc                                # meter per piksel pada bidang karakter
    out = img.astype(np.float32)
    L = A["L"]
    # --- bayangan jatuh: siluet diproyeksikan ke lantai menjauhi cahaya utama
    el = max(.42, math.asin(float(np.clip(L[2], -1, 1))))
    hd = np.array([L[0], L[1]]); hd = hd / (np.linalg.norm(hd) + 1e-6); ln = min(1.25, 1 / math.tan(el))
    wx = lambda x: P[0] + (x - foot[0]) * m
    q = 4; sm = cv2.resize(al, (max(1, fw // q), max(1, fh // q)), interpolation=cv2.INTER_AREA)
    top = foot[1] * m                                              # tinggi tepi atas kanvas figur (m)
    src = np.float32([[0, 0], [fw / q, 0], [fw / q, foot[1] / q], [0, foot[1] / q]])
    dst = []
    for x, hh in ((0, top), (fw, top), (fw, 0), (0, 0)):
        g = np.array([wx(x), P[1], 0.0]); g[:2] -= hd * ln * hh
        g[1] = max(g[1], camst[0][1] + .7)
        X, Y, _, _ = project(g, camst, w, W, H); dst.append([X / q, Y / q])
    sh = np.zeros((H // q, W // q), np.float32)
    if abs(hd[1]) * ln > .12:
        M = cv2.getPerspectiveTransform(src, np.float32(dst))
        sm2 = sm.copy(); sm2[int(foot[1] / q) + 1:] = 0
        sh = cv2.warpPerspective(sm2, M, (W // q, H // q), flags=cv2.INTER_LINEAR)
        s1 = cv2.GaussianBlur(sh, (0, 0), 2.2); s2 = cv2.GaussianBlur(sh, (0, 0), 7)
        dd = np.clip(np.abs(np.arange(H // q) - fy / q) / (hpx / q * .35), 0, 1)[:, None]
        sh = (s1 * (1 - dd) + s2 * dd * .8) * (.55 + .45 * min(1, A["direct"] * 1.6))
    con = np.zeros((H // q, W // q), np.float32)                   # bayangan kontak (oklusi ambien) di bawah kaki
    base = al[max(0, int(foot[1] - hpx * .10)):int(foot[1] + hpx * .03)]
    cs = np.where(base.max(0) > .3)[0] if base.size else []
    if len(cs):
        x0, x1 = fx - foot[0] + cs.min(), fx - foot[0] + cs.max()
        for gx, gy, a in ((1.0, .020, 1.), (1.35, .042, .55)):
            e = np.zeros_like(con); cv2.ellipse(e, (int((x0 + x1) / 2 / q), int((fy + hpx * .004) / q)), (max(2, int((x1 - x0) * .55 * gx / q)), max(2, int(hpx * gy / q))), 0, 0, 360, a, -1)
            con = np.maximum(con, cv2.GaussianBlur(e, (0, 0), max(1.2, hpx * .010 * gx / q)))
    S = np.clip(np.maximum(sh * w["shadow"] * 1.05, con * .74), 0, .85)
    S = cv2.resize(S, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    out = out * (1 - S) + out * np.array([.10, .10, .13]) * S
    # --- cahaya HDR pada karakter: eksposur, warna, gradasi kiri-kanan, cahaya tepi
    LL, LR, LF, LB = A["lights"].astype(np.float32)
    lum = lambda c: float(c @ np.array([.3, .59, .11]))
    e = np.clip(.62 + .62 * lum((LF + LL + LR) / 3), .60, 1.06)
    tint = (LF + LL * .5 + LR * .5) / 2; tint = np.clip(tint / max(.05, lum(tint)), .6, 1.5)
    gx = (np.arange(fw, dtype=np.float32) - foot[0]) / max(1., hpx * .30); gx = np.clip(gx, -1, 1)[None, :, None]
    df = np.clip((lum(LR) - lum(LL)) / (lum(LR) + lum(LL) + .05), -.6, .6)
    rgb = F[..., :3] * e * (1 + (tint - 1) * .45) * (1 + gx * df * .75)
    ys = (foot[1] - np.arange(fh, dtype=np.float32)) / hpx
    rgb *= (0.80 + .20 * np.clip(ys / .55, 0, 1))[:, None, None]      # kaki lebih gelap (oklusi dekat lantai)
    rr = max(1.5, hpx * .0055)
    ab = cv2.GaussianBlur(al, (0, 0), rr)
    gxm = cv2.Sobel(ab, cv2.CV_32F, 1, 0, ksize=3) * rr * .5; gym = cv2.Sobel(ab, cv2.CV_32F, 0, 1, ksize=3) * rr * .5
    ri = lambda s: np.clip(s, 0, 1)[..., None]
    rgb += (ri(gxm) * LL * (1.0 - df) + ri(-gxm) * LR * (1.0 + df) + ri(gym) * LB * .8) * 255 * .36
    rgb = np.clip(rgb, 0, 255)
    ox, oy = int(round(fx - foot[0])), int(round(fy - foot[1]))
    # --- pantulan pada lantai mengilap
    if w["gloss"] > 0:
        n = int(min(fh, foot[1])); fl = np.dstack([rgb, al * 255])[:n][::-1]
        fl = cv2.GaussianBlur(fl, (0, 0), sigmaX=hpx * .006, sigmaY=hpx * .016)
        _paste(out, fl[..., :3], fl[..., 3] / 255 * w["gloss"] * np.clip(1 - np.arange(n) / (hpx * .75), 0, 1)[:, None], ox, int(round(fy)))
    _paste(out, rgb, al, ox, oy)
    return np.clip(out, 0, 255).astype(np.uint8)


def ground_decal(img, w, camst, dc, tl, W, H):
    """Benda datar di lantai (mis. sajadah) dengan perspektif asli, tergelar dari ujung dekat ke jauh."""
    im = _img(dc["path"]).astype(np.float32); h0, w0 = im.shape[:2]
    a, b = dc.get("unroll", (0, .01)); u = np.clip((tl - a) / max(.01, b - a), 0, 1); u = float(u * u * (3 - 2 * u)); u = max(.07, u)
    x, y, wd, ln, rot = dc["x"], dc["y"], dc["w"], dc["l"], math.radians(dc.get("rot", 0))
    q = lambda s, l, z=0.: project((x + math.cos(rot) * s - math.sin(rot) * l, y + math.sin(rot) * s + math.cos(rot) * l, z), camst, w, W, H)[:2]
    lit = cv2.GaussianBlur(img, (0, 0), 25).astype(np.float32).mean(-1, keepdims=True) / 150.0
    n = max(2, int(h0 * u)); src = np.float32([[0, h0 - n], [w0, h0 - n], [w0, h0], [0, h0]])
    dst = np.float32([q(-wd / 2, ln * u), q(wd / 2, ln * u), q(wd / 2, 0), q(-wd / 2, 0)])
    sh = np.zeros((H, W), np.float32); cv2.fillConvexPoly(sh, dst.astype(np.int32) + np.int32([5, 9]), .55); sh = cv2.GaussianBlur(sh, (0, 0), 7)[..., None]
    out = img.astype(np.float32) * (1 - sh)
    M = cv2.getPerspectiveTransform(src, dst); L = cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_AREA, borderValue=(0, 0, 0, 0))
    al = L[..., 3:] / 255; out = out * (1 - al) + L[..., :3] * np.clip(lit, .35, 1.25) * .92 * al
    if u < .995:                                                  # bagian yang masih tergulung
        r = .085 * math.sqrt(1 - u) + .012; k = 24
        P0, P1 = q(-wd / 2, ln * u), q(wd / 2, ln * u); _, _, z, foc = project((x, y + ln * u, r), camst, w, W, H); R = r * foc / z
        row = im[max(0, h0 - n - 40):max(41, h0 - n)][:40]; row = cv2.resize(row, (max(2, int(P1[0] - P0[0])), max(4, int(2 * R))))
        g = np.sin(np.linspace(.12, 3.0, row.shape[0]))[:, None, None] ** .7
        _paste(out, row[..., :3] * (.35 + .75 * g) * float(np.clip(lit[int(np.clip(P0[1], 0, H - 1)), int(np.clip(P0[0], 0, W - 1)), 0], .35, 1.25)), np.ones(row.shape[:2], np.float32), int(P0[0]), int(P0[1] - 2 * R))
    return np.clip(out, 0, 255).astype(np.uint8)


@lru_cache(maxsize=8)
def _img(path):
    p = Path(path); p = p if p.is_absolute() else Path(_PROJ or ".") / p
    return np.asarray(Image.open(p).convert("RGBA"))


_PROJ = None


def prop_figure(pr, foc, z):
    """Benda 3D ber-alpha (render Cycles) sebagai figur di koordinat dunia -> (gambar, titik pijak)."""
    im = _img(pr["path"]); s = pr["wm"] / im.shape[1] * foc / z          # wm = lebar nyata gambar (meter)
    q = cv2.resize(im, (max(2, int(im.shape[1] * s)), max(2, int(im.shape[0] * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    return Image.fromarray(q), (q.shape[1] / 2, q.shape[0] * pr.get("anchor", 1.0) + pr.get("z", 0) * foc / z)


def _paste(dst, rgb, a, ox, oy):
    H, W = dst.shape[:2]; h, w = a.shape
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + w), min(H, oy + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = (slice(y0 - oy, y1 - oy), slice(x0 - ox, x1 - ox)); k = a[s][..., None]
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - k) + rgb[s] * k


def dawn(img, w, tl):
    r = w.get("terang")
    if not r: return img
    u = float(np.clip((tl - r[0]) / max(.01, r[1] - r[0]), 0, 1)); u = u * u * (3 - 2 * u); g = r[2] + (1 - r[2]) * u
    return np.clip(img.astype(np.float32) * (g + (1 - u) * np.array([-.06, -.02, .05]) * g), 0, 255).astype(np.uint8)


def finish(img, W, H):                                            # vinyet lensa halus
    global _V
    if "_V" not in globals() or _V.shape[:2] != (H, W):
        y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
        _V = (1 - .26 * np.clip((x * x * .8 + y * y) - .35, 0, 1)).astype(np.float32)[..., None]
    return Image.fromarray((img * _V).astype(np.uint8))
