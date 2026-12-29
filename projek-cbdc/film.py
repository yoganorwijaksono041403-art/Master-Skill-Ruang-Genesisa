"""Mesin komposit film 'Laki-laki': plate 3D + peta kedalaman -> kamera 3D (dolly/truck dengan paralaks per piksel),
tokoh stickman 2.5D diberi volume cahaya, bayangan jatuh, oklusi benda; prop 3D (sekuens Blender); subtitle; grade."""
import sys, json, math, random
from pathlib import Path
from functools import lru_cache
import numpy as np, cv2
P = Path(__file__).resolve().parent; RG = P.parents[1]
sys.path.insert(0, str(RG / ".claude/skills/ruang-genesis/scripts"))
from PIL import Image, ImageDraw
from animate import pose_at, _shift_walk
from character import draw_character, foot_y
from common import font, clamp
cv2.setNumThreads(1)
FPS = 30; BODY = 89.0
W, H = 1080, 1920; PLATES = P / "plates"; Q = "high"
def setup(prev):
    global W, H, PLATES, Q
    if prev: W, H, PLATES, Q = 540, 960, P / "plates_prev", "draft"
ez = lambda u: (lambda x: x * x * (3 - 2 * x))(clamp(u))
def eo(u): u = clamp(u); return 1 - (1 - u) ** 3
def lin(img): return cv2.pow(img, 2.2)
@lru_cache(maxsize=3)
def plate(n):
    d = next(q for q in (P / 'plates' / n, P / 'plates_prev' / n, P / 'plates' / n.replace('e_', ''), PLATES / n) if (q / 'cam.json').exists() and (q / 'depth.npy').exists()); im = cv2.imread(str(d / "plate.png"))[:, :, :3][:, :, ::-1].astype(np.float32) / 255
    z = np.load(d / "depth.npy"); c = json.load(open(d / "cam.json")); iv = 1 / z
    k = max(3, int(c.get('wref', c['w']) / 1252 * 9) | 1); o_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k * 2, k * 2)); i0 = iv; iv = cv2.morphologyEx(iv, cv2.MORPH_OPEN, o_)
    iv = cv2.dilate(iv, np.ones((k, k), np.uint8)); iv = cv2.GaussianBlur(iv, (3, 3), 0)
    M = np.array(c["M"]); iw_ = cv2.GaussianBlur(cv2.blur(iv, (k * 2 + 1, k * 2 + 1)), (0, 0), k * 1.3); return im, iv, c, M, np.linalg.inv(M), z, iw_
class Cam:
    """kamera virtual: tx kanan, ty atas, tz maju (meter), zoom, roll, shake"""
    def __init__(s, c, tx=0, ty=0, tz=0, zoom=1.0, sx=0, sy=0):
        s.f, s.cx, s.cy, s.w, s.h = c["f"], c["cx"], c["cy"], c.get("wref", c["w"]), c["h"]; s.tx, s.ty, s.tz = tx, ty, tz
        s.s = W / s.w * 1.12 * zoom; s.sx, s.sy = sx * W, sy * W
    def out(s, x, y, z):          # titik ruang-kamera (x kanan, y atas, z depan) -> piksel keluaran
        d = max(.05, z - s.tz); return W / 2 + s.f * (x - s.tx) / d * s.s + s.sx, H / 2 - s.f * (y - s.ty) / d * s.s + s.sy, s.f / d * s.s
def warp(pl, cam):
    im, iv, c = pl[:3]; iv2 = pl[6] if len(pl) > 6 else iv; ih, iw = im.shape[:2]
    def grid(w_, h_):
        X, Y = np.meshgrid((np.arange(w_, dtype=np.float32) + .5) * W / w_ - .5, (np.arange(h_, dtype=np.float32) + .5) * H / h_ - .5)
        return (X - W / 2 - cam.sx) / cam.s, (Y - H / 2 - cam.sy) / cam.s
    def step(qx, qy, px, py, d):       # titik-tetap teredam: stabil untuk lantai dekat saat kamera maju jauh
        i = cv2.remap(iv2, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = 1 - np.minimum(i * cam.tz, .85)
        return px + d * (qx * k + cam.f * cam.tx * i + cam.cx - px), py + d * (qy * k - cam.f * cam.ty * i + cam.cy - py)
    qx, qy = grid(W // 3, H // 3); k0 = 1 - min(.5, max(0, cam.tz) / 8); px, py = qx * k0 + cam.cx, qy * k0 + cam.cy
    for n_ in range(16): px, py = step(qx, qy, px, py, .5)
    px, py = cv2.resize(px, (W, H), interpolation=cv2.INTER_LINEAR), cv2.resize(py, (W, H), interpolation=cv2.INTER_LINEAR); qx, qy = grid(W, H)
    for n_ in range(3): px, py = step(qx, qy, px, py, .5)
    a = cv2.remap(im, px, py, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    i = cv2.remap(iv, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return np.clip(a, 0, 1), i
def world(pl, p):                 # dunia -> ruang kamera
    v = pl[4] @ np.array([*p, 1.0]); return v[0], v[1], -v[2]
def paste(dst, rgb, a, x, y, inv=None, z=None, soft=.12):
    """alpha-over; x,y = pojok kiri atas (float); oklusi lewat kedalaman latar"""
    ih, iw = a.shape; xi, yi = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, xi), max(0, yi), min(W, xi + iw), min(H, yi + ih)
    if x1 <= x0 or y1 <= y0: return
    al = a[y0 - yi:y1 - yi, x0 - xi:x1 - xi]
    if inv is not None:
        zb = 1 / np.maximum(inv[y0:y1, x0:x1], 1e-4); al = al * np.clip((zb - (z - soft - .13)) / soft, 0, 1)
    al = al[..., None]; r = rgb[y0 - yi:y1 - yi, x0 - xi:x1 - xi] if rgb.ndim == 3 else rgb
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - al) + r * al
def relight(rgb, a, key, amb, kdir, rim, vol=1.0):
    """beri volume: normal semu dari profil siluet -> lambert + rim, agar tokoh menyatu dengan cahaya set"""
    h, w = a.shape; r = max(3, w * .055); A = (a > .5).astype(np.uint8); D = cv2.distanceTransform(A, cv2.DIST_L2, 3)
    hgt = np.sqrt(np.clip(1 - (1 - np.minimum(D / (r * 1.6), 1)) ** 2, 0, 1)) * r * 1.3; hgt = cv2.GaussianBlur(hgt, (0, 0), r * .22)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny, nz = -gx * n, gy * n, n
    kx, ky, kz = kdir; dif = np.clip(nx * kx + ny * ky + nz * kz, 0, 1)
    lum = rgb.mean(2); eye = np.clip((lum - .8) * 5, 0, 1)      # mata & kemeja putih tidak ikut padam
    sh = amb[None, None] * .75 + key[None, None] * (dif[..., None] * 1.05); sh = sh * vol + (1 - vol)
    hv = np.stack([nx * .7 + ny * .5 + nz * .5] * 1, 2); spec = np.clip(hv, 0, 1) ** 26 * .10
    edge = np.clip(1 - nz, 0, 1) ** 1.6 * np.clip(-nx * kx * 1.3 + ny * .55 + .12, 0, 1); out = rgb * sh + spec * key + edge[..., None] * rim * .85
    e = (eye * .55)[..., None]; return np.clip(out * (1 - e) + rgb * e * np.clip(sh.mean() * 1.4 + .25, .55, 1.05), 0, 1)
@lru_cache(maxsize=64)
def legs(ch):
    from render_video import _leg_scale; return _leg_scale(ch)
def light_of(L): k = np.array(L.get("key", (1, .92, .82)), np.float32); d = np.array(L.get("dir", (-.55, .55, .63)), np.float32); return k * L.get("k", 1), np.array(L.get("amb", (.42, .42, .46)), np.float32), d / np.linalg.norm(d), np.array(L.get("rim", (.5, .5, .55)), np.float32)
from collections import OrderedDict
from dataclasses import fields, replace as _rep
_C1, _C2, _PK = OrderedDict(), OrderedDict(), {}
def _q(v):
    if isinstance(v, float): return round(v * 50) / 50
    if isinstance(v, (tuple, list)): return tuple(_q(x) for x in v)
    return v
def _kunci(p): k = tuple(_q(getattr(p, f.name)) for f in fields(p)); _PK.clear() if len(_PK) > 200 else None; _PK[repr(k)] = p; return repr(k)
def _tokoh(k, ch, ppu):
    K_ = (k, ch, ppu)
    if K_ in _C1: _C1.move_to_end(K_); return _C1[K_]
    kc = min(1.0, 17.0 / ppu); im, (hx, hy) = draw_character(_PK[k], ch, px_per_unit=ppu * kc, ss=2, quality=Q); bb = im.getchannel("A").getbbox(); r = None      # close-up: kanvas dibatasi lalu diperbesar halus
    if bb:
        ic = im.crop(bb)
        if kc < 1: ar = np.asarray(ic, np.float32) / 255; pa = ar[..., 3:]; z = lambda q: cv2.resize(q, (round(ic.width / kc), round(ic.height / kc)), interpolation=cv2.INTER_CUBIC); al = np.clip((z(pa) - .5) * 1.25 + .5, 0, 1); rg = np.clip(z(ar[..., :3] * pa) / np.maximum(z(pa), .02)[..., None], 0, 1); r = (rg, al, (hx - bb[0]) / kc, hy / kc + foot_y(ch) * ppu - bb[1] / kc)
        else: ar = np.asarray(ic, np.float32) / 255; r = (ar[..., :3], ar[..., 3], hx - bb[0], hy + foot_y(ch) * ppu - bb[1])
    _C1[K_] = r
    while len(_C1) > 9: _C1.popitem(False)
    return r
def _sinar(k, key, amb, kd, rim, vol, rgb, a):
    K_ = (k, tuple(np.round(np.concatenate([np.ravel(key), np.ravel(amb), np.ravel(kd), np.ravel(rim)]), 2)), vol)
    if K_ in _C2: _C2.move_to_end(K_); return _C2[K_]
    r = relight(rgb, a, key, amb, kd, rim, vol); _C2[K_] = r
    while len(_C2) > 9: _C2.popitem(False)
    return r
TENANG = {"talk", "explain", "diam", "menyilang", "berkacak", "nod", "laugh", "giggle", "skeptis", "listen_to", "talk_to", "think", "menunduk", "exhausted", "look_around", "hand_on_heart", "presentasi", "argue", "wag_finger", "shake_fist", "tertawa", "crying", "menangis"}
def actor(dst, inv, pl, cam, c, t, dur, L, sb):
    """c: ch, pos(x,y) dunia, act, ex, prm, t0 (mulai aksi), hgt, path=[(t,x,y),...] pergerakan"""
    pos = c["pos"]
    if c.get("path"):
        ts = [q[0] for q in c["path"]]; pos = (np.interp(t, ts, [q[1] for q in c["path"]]), np.interp(t, ts, [q[2] for q in c["path"]]))
    tt = t - c.get("t0", 0); act = c["act"]
    for (ta, ac) in c.get("acts", []):       # pergantian aksi di tengah shot
        if t >= ta: act, tt = ac, t - ta
    prm = dict(c.get("prm", {})); prm.setdefault("seed", c.get("seed", 3)); prm.setdefault("energy", .45); prm.setdefault("in_place", True)
    if c.get("ex"):
        ex = c["ex"]
        if isinstance(ex, str): prm["expression"] = ex
        else:
            cur = [e for e in ex if t >= e[0]] or [ex[0]]; prm["expression"] = cur[-1][1]
            if len(cur) > 1: prm.update(expression_from=cur[-2][1], expr_t0=cur[-1][0] - (t - tt))
    p = pose_at(act, max(tt, 0), dur, prm)
    if c.get("tenang") and act in TENANG:    # redam goyangan berulang: 65% menuju pose rata-rata (gestur utama tetap ada)
        from dataclasses import replace as _r; qs = [q for q in (pose_at(act, max(tt + k, 0), dur, prm) for k in (-.7, -.35, 0, .35, .7)) if q.view == p.view]
        def rt(f): v = [getattr(q, f) for q in qs]; m = tuple(sum(x) / len(v) for x in zip(*v)) if isinstance(v[0], tuple) else sum(v) / len(v); n = getattr(p, f); return tuple(x + (y - x) * .35 for x, y in zip(m, n)) if isinstance(n, tuple) else m + (n - m) * .35
        p = _r(p, **{f: rt(f) for f in ("lean", "head_tilt", "shrug_L", "shrug_R", "root_dy", "hand_L", "hand_R")})
    if c.get("acts"):                        # campur pose lama->baru 0,25 dtk agar tidak melompat
        ch_t = [a for a in c["acts"] if t >= a[0]]
        if ch_t and t - ch_t[-1][0] < .28:
            prev = ch_t[-2] if len(ch_t) > 1 else (c.get("t0", 0), c["act"]); q = pose_at(prev[1], max(0, t - prev[0]), dur, prm); u = ez((t - ch_t[-1][0]) / .28)
            from dataclasses import replace
            mx = lambda a, b: a + (b - a) * u if not isinstance(a, tuple) else tuple(x + (y - x) * u for x, y in zip(a, b))
            if p.view == q.view: p = replace(p, **{k: mx(getattr(q, k), getattr(p, k)) for k in ("lean", "head_tilt", "hand_L", "hand_R", "leg_L", "leg_R", "root_dx", "root_dy", "look", "body_rot")})
    if c.get("fx0", True):
        from dataclasses import replace; p = replace(p, fx=())
    if c.get("post"): p = c["post"](p, t)
    z0 = c.get("z", 0); X, Y, Z = world(pl, (pos[0], pos[1], z0)); d = Z - cam.tz
    if d < .25: return
    fx, fy, ppm = cam.out(X, Y, Z); up = world(pl, (pos[0], pos[1], z0 + 1)); ux, uy, _ = cam.out(*up); hpx = (fy - uy) * 1.78 * c.get("hgt", 1.0)
    hpx = float(hpx)
    if hpx > 3.4 * H: return            # tepat di samping kamera: di luar bingkai
    ppu = hpx / BODY; rd = p.root_dx
    if abs(rd) > 1e-6: p = _shift_walk(p, rd); fx += rd * ppu * legs(c["ch"]) if not prm.get("in_place") else 0
    ppu = round(ppu * 40) / 40; r_ = _tokoh(_kunci(p), c["ch"], ppu)
    if r_ is None: return
    rgb, a, hx, hy = r_
    key, amb, kd, rim = light_of({**L, **c.get("L", {})}); dm = c["dim"](t) if callable(c.get("dim")) else c.get("dim", 1); key, amb, rim = key * dm, amb * dm, rim * dm; rgb = _sinar((_kunci(p), c['ch'], ppu), key, amb, kd, rim, c.get('vol', .9), rgb, a)
    ox, oy = fx - hx, fy - hy; blur = 0
    if c.get("focus"): blur = c["focus"]
    # bayangan jatuh: siluet digeser & dipipihkan di lantai menjauhi cahaya
    sh = a; hh, ww = sh.shape; dirx = -kd[0] * 1.1; sq = .20 + .1 * (1 - kd[1]); m = np.float32([[1, -dirx * .55, 0], [0, 0, 0]])
    sw = int(ww + abs(dirx) * hh * .55) + 60; shh = int(hh * sq) + 40; off = 30 + (abs(dirx) * hh * .55 if dirx < 0 else 0)
    # y'=(hy - y)*sq ke ATAS layar (cahaya depan) atau ke bawah (cahaya belakang)
    back = L.get("back", False); sgn = 1 if back else -1; base = 20 if back else shh - 20
    A = np.float32([[1, -dirx * .55, off + dirx * .55 * hy], [0, -sq * sgn, base + sgn * sq * hy]])
    sm = cv2.warpAffine(sh, A, (sw, shh)); sm = cv2.GaussianBlur(sm, (0, 0), max(1.5, hpx * .012))
    paste(dst, np.zeros(3, np.float32), sm * sb, fx - (off + hx), fy - base, inv, Z, .5)
    ww2 = int(hpx * .42); e = np.zeros((int(hpx * .09) + 8, ww2), np.float32); cv2.ellipse(e, (ww2 // 2, e.shape[0] // 2), (int(ww2 * .33), int(hpx * .02) + 1), 0, 0, 360, 1, -1); e = cv2.GaussianBlur(e, (0, 0), hpx * .012 + 1)
    paste(dst, np.zeros(3, np.float32), e * min(1, sb * 1.35), fx - ww2 / 2, fy - e.shape[0] / 2, inv, Z, .5)
    if c.get("refl") or L.get("refl"):
        rr = L.get("refl", c.get("refl", 0)); fl = rgb[::-1]; fa = a[::-1] * np.linspace(1, 0, hh, dtype=np.float32)[:, None] ** 1.5 * rr
        paste(dst, cv2.GaussianBlur(fl, (0, 0), hpx * .008 + 1), cv2.GaussianBlur(fa, (0, 0), hpx * .008 + 1), ox, fy - (hh - hy))
    if blur: rgb = cv2.GaussianBlur(rgb * a[..., None], (0, 0), blur * W / 1080); a2 = cv2.GaussianBlur(a, (0, 0), blur * W / 1080); rgb = rgb / np.maximum(a2, 1e-3)[..., None]; a = a2
    y1 = max(0, int(oy)); amb_px = dst[y1:max(y1 + 1, min(H, int(oy + hh * .7))), max(0, int(ox)):max(1, min(W, int(ox + ww)))]
    if amb_px.size: rgb = rgb * .95 + amb_px.reshape(-1, 3).mean(0) * .05
    paste(dst, rgb, a, ox, oy, inv, Z)
@lru_cache(maxsize=26)
def spr(name, i):
    f = P / "props" / name / f"{i:03d}.png"
    a = cv2.imread(str(f), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; return a[..., 2::-1].copy(), a[..., 3]
@lru_cache(maxsize=32)
def nspr(name): return len(list((P / "props" / name).glob("*.png")))
def sprite(dst, name, i, cx, cy, w, rot=0, al=1.0, inv=None, z=None, sh=0.0, bri=1.0, blur=0, sy=1.0):
    """gambar prop 3D: pusat (cx,cy) px, lebar w px"""
    if nspr(name) == 0:
        if Q == "draft": return
        raise FileNotFoundError(name)
    rgb, a = spr(name, int(clamp(i, 0, nspr(name) - 1))); s = w / a.shape[1]; nw, nh = max(2, int(a.shape[1] * s)), max(2, int(a.shape[0] * s * sy))
    pad = int(max(nw, nh) * .25) + 6; M = cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0] / 2), rot, 1); M = np.vstack([M, [0, 0, 1]]); M = np.diag([s, s * sy, 1]) @ M; M[0, 2] += pad; M[1, 2] += pad
    if s < .7: k = .45 / s; prem = cv2.GaussianBlur(np.dstack([rgb * a[..., None], a]), (0, 0), k)
    else: prem = np.dstack([rgb * a[..., None], a])
    o = cv2.warpAffine(prem, M[:2], (nw + 2 * pad, nh + 2 * pad), flags=cv2.INTER_LINEAR)
    if blur: o = cv2.GaussianBlur(o, (0, 0), blur)
    A = o[..., 3]; rg = o[..., :3] / np.maximum(A, 1e-3)[..., None]
    if sh: paste(dst, np.zeros(3, np.float32), cv2.GaussianBlur(A, (0, 0), w * .03 + 1) * sh * al, cx - nw / 2 - pad + w * .02, cy - nh / 2 - pad + w * .05, inv, z)
    paste(dst, np.clip(rg * bri, 0, 1), A * al, cx - nw / 2 - pad, cy - nh / 2 - pad, inv, z)
# ---------------------------------------------------------------- partikel & udara
def dust(dst, t, n=70, seed=1, col=(1, .9, .72), k=1.0, up=.004):
    r = np.random.default_rng(seed).random((n, 6)); lay = np.zeros((H, W), np.float32)
    for u, v, a, b, c, e in r:
        x = (u + math.sin(t * .35 + a * 6) * .03 + t * .008 * (b - .3)) % 1; y = (v - t * up * (1 + c * 2) + math.cos(t * .3 + b * 6) * .012) % 1; q = .25 + .75 * (.5 + .5 * math.sin(t * 1.1 + e * 6)); rad = (1 + c ** 3 * 4.5) * W / 1080
        cv2.circle(lay, (int(x * W * 8), int(y * H * 8)), int(rad * 8), float(q * (.65 if rad > 2.5 * W / 1080 else 1)), -1, cv2.LINE_AA, 3)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.3 * W / 1080); dst += lay[..., None] * np.array(col, np.float32) * .33 * k
def rain(dst, t, n=230, k=1.0, seed=2):
    r = np.random.default_rng(seed).random((n, 4)); lay = np.zeros((H, W), np.float32)
    for u, v, a, b in r:
        d = .4 + b * 1.2; y = ((v + t * (1.5 + d)) % 1.15 - .07) * H; x = ((u + .05 * y / H) % 1) * W; ln = H * .022 * d
        cv2.line(lay, (int(x), int(y)), (int(x + ln * .07), int(y + ln)), float(.16 + .22 * b), max(1, int(1.1 * d * W / 1080)), cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), .8); dst += lay[..., None] * np.array((.72, .82, 1), np.float32) * k
def mist(dst, t, k=.12, col=(.75, .8, .9), seed=3, y0=.45):
    n = _noise(seed); h, w = n.shape; x = np.linspace(0, w * .45, W, dtype=np.float32) + t * 9; y = np.linspace(0, h * .4, H, dtype=np.float32) + t * 2
    X, Y = np.meshgrid(x % (w - 1), y % (h - 1)); m = cv2.remap(n, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR) * np.clip((np.linspace(0, 1, H, dtype=np.float32)[:, None] - y0 + .25) * 2, 0, 1); m = (m * k)[..., None]
    dst *= (1 - m); dst += m * np.array(col, np.float32)
@lru_cache(maxsize=4)
def _noise(seed):
    r = np.random.default_rng(seed); o = np.zeros((512, 512), np.float32)
    for s, w in ((8, .5), (16, .28), (32, .14), (64, .08)):
        g = r.random((s, s)).astype(np.float32); g = np.vstack([g, g[:1]]); g = np.hstack([g, g[:, :1]]); o += cv2.resize(g, (513, 513), interpolation=cv2.INTER_CUBIC)[:512, :512] * w
    return np.clip((o - .3) * 2, 0, 1)
def puff(dst, t, cx, cy, w, seed=0, k=.6, col=(.55, .5, .45)):
    """debu tumbukan: gumpalan menyebar & memudar"""
    if t < 0 or t > 1.3: return
    r = np.random.default_rng(seed).random((26, 4)); lay = np.zeros((H, W), np.float32); e = eo(t / 1.0)
    for a, b, c, d in r:
        s = 1 if a > .5 else -1; x = cx + s * w * (.25 + .75 * b * e); y = cy - w * .16 * c * e; cv2.circle(lay, (int(x), int(y)), int(w * (.04 + .10 * d * e)), .35, -1)
    lay = cv2.GaussianBlur(lay, (0, 0), w * .045 + 1) * (1 - clamp(t / 1.3)) ** 1.4 * k; lay = np.minimum(lay, .8)[..., None]; dst *= 1 - lay; dst += lay * np.array(col, np.float32)
def glow(dst, cx, cy, r, col, k): 
    x0, y0, x1, y1 = max(0, int(cx - r * 3)), max(0, int(cy - r * 3)), min(W, int(cx + r * 3)), min(H, int(cy + r * 3))
    if x1 <= x0 or y1 <= y0: return
    X, Y = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32)); g = np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (r * r))[..., None] * k; dst[y0:y1, x0:x1] += g * np.array(col, np.float32)
@lru_cache(maxsize=2)
def _vig(w, h):
    X, Y = np.meshgrid(np.linspace(-1, 1, w, dtype=np.float32), np.linspace(-1, 1, h, dtype=np.float32)); return (1 - .42 * np.clip((X * X * .75 + Y * Y * .8) - .35, 0, 1) ** 1.2)[..., None]
def grade(a, t, sat=1.05, warm=0.0, con=1.08, fi=0, lift=0, ev=1):
    if ev != 1: a = 1 - (1 - np.clip(a, 0, 1)) ** ev
    a = a * _vig(W, H); l = a.mean(2, keepdims=True); a = l + (a - l) * sat; a = np.clip((a - .5) * con + .5 + lift, 0, 1)
    if warm: a = a * np.array([1 + warm, 1, 1 - warm], np.float32)
    b = cv2.GaussianBlur(cv2.resize(np.clip(a - .72, 0, 1), (W // 6, H // 6)), (0, 0), 7 * W / 1080); a = a + cv2.resize(b, (W, H)) * .55
    g = np.random.default_rng(fi).standard_normal((H // 2, W // 2)).astype(np.float32); return np.clip(a + cv2.resize(g, (W, H))[..., None] * .011, 0, 1)
