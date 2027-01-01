"""Mesin komposit mode film: plate 3D + peta kedalaman -> kamera 3D (dolly/truck dengan paralaks per piksel),
tokoh stickman 2.5D diberi volume cahaya, bayangan jatuh, oklusi benda; prop 3D (sekuens Blender); subtitle; grade."""
import sys, json, math, random
from pathlib import Path
from functools import lru_cache
import numpy as np, cv2
from jalur import P, RG
from PIL import Image, ImageDraw
from animate import pose_at, _shift_walk
from character import draw_character, foot_y
from common import font, clamp
cv2.setNumThreads(1)
FPS = 30; BODY = 89.0
W, H = 1080, 1920; PLATES = P / "plates"; Q = "high"
FORMAT = dict(tegak=(1080, 1920), mendatar=(1920, 1080), persegi=(1080, 1080))
def setup(prev, fmt="tegak"):
    global W, H, PLATES, Q
    if fmt not in FORMAT: raise SystemExit(f"format '{fmt}' tidak ada; pilihan: {', '.join(FORMAT)}")
    W, H = FORMAT[fmt]
    if prev: W, H, PLATES, Q = W // 2, H // 2, P / "plates_prev", "draft"
ez = lambda u: (lambda x: x * x * (3 - 2 * x))(clamp(u))
def eo(u): u = clamp(u); return 1 - (1 - u) ** 3
def lin(img): return cv2.pow(img, 2.2)
@lru_cache(maxsize=3)
def plate(n):
    d = next(q for q in (PLATES / n, P / 'plates' / n, P / 'plates_prev' / n) if (q / 'cam.json').exists() and (q / 'depth.npy').exists()); im = cv2.imread(str(d / "plate.png"))[:, :, :3][:, :, ::-1].astype(np.float32) / 255
    z = np.load(d / "depth.npy"); c = json.load(open(d / "cam.json")); iv, iw_ = _balik(z, c); M = np.array(c["M"]); return im, iv, c, M, np.linalg.inv(M), z, iw_
def _balik(z, c):
    """kedalaman -> kebalikannya yang dirapikan: tajam untuk oklusi, halus untuk paralaks"""
    iv = 1 / z
    k = max(3, int(c.get('wref', c['w']) / 1252 * 9) | 1); o_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k * 2, k * 2)); i0 = iv; iv = cv2.morphologyEx(iv, cv2.MORPH_OPEN, o_)
    iv = cv2.dilate(iv, np.ones((k, k), np.uint8)); iv = cv2.GaussianBlur(iv, (3, 3), 0)
    iw_ = cv2.GaussianBlur(cv2.blur(iv, (k * 2 + 1, k * 2 + 1)), (0, 0), k * 1.3); return iv, iw_
@lru_cache(maxsize=6)
def urutan(n, k):
    """frame ke-k plat bermobil (setara plate[0])"""
    d = next(q for q in (PLATES / n, P / "plates" / n, P / "plates_prev" / n) if (q / "f0000.png").exists()); return cv2.imread(str(d / f"f{k:04d}.png"))[:, :, 2::-1].astype(np.float32) / 255
@lru_cache(maxsize=6)
def urutan_dalam(n, k):
    """(iv, iw) frame ke-k bila urutan itu punya kedalaman sendiri (pintu terbuka); None = kedalaman plat diam"""
    d = next(q for q in (PLATES / n, P / "plates" / n, P / "plates_prev" / n) if (q / "f0000.png").exists()); f = d / f"z{k:04d}.npy"
    if not f.exists(): return None
    c = json.load(open(d / "cam.json")); return _balik(cv2.resize(np.load(f).astype(np.float32), (c["w"], c["h"]), interpolation=cv2.INTER_NEAREST), c)
class Cam:
    """kamera virtual: tx kanan, ty atas, tz maju (meter), zoom, roll, shake"""
    def __init__(s, c, tx=0, ty=0, tz=0, zoom=1.0, sx=0, sy=0):
        s.f, s.cx, s.cy, s.w, s.h = c["f"], c["cx"], c["cy"], c.get("wref", c["w"]), c["h"]; s.tx, s.ty, s.tz = float(tx), float(ty), float(tz)          # numpy 2: skalar float64 mengubah kisi float32
        s.s = float(W / s.w * 1.12 * zoom); s.sx, s.sy = float(sx * W), float(sy * W)
    def out(s, x, y, z):          # titik ruang-kamera (x kanan, y atas, z depan) -> piksel keluaran
        d = max(.05, z - s.tz); return W / 2 + s.f * (x - s.tx) / d * s.s + s.sx, H / 2 - s.f * (y - s.ty) / d * s.s + s.sy, s.f / d * s.s
def warp(pl, cam, geser=None, peta=False):
    """geser = (dx, dy, skala) kisi kecil piksel plat: daun, kain, air (alam.py). peta=True: kembalikan juga letak plat tiap piksel (kisi 1/3)"""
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
    i = cv2.remap(iv, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); p3 = (px[1::3, 1::3], py[1::3, 1::3])
    if geser is not None:
        q = geser[2]; g = [cv2.resize(cv2.remap(x, p3[0] / q, p3[1] / q, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (W, H), interpolation=cv2.INTER_LINEAR) for x in geser[:2]]; px, py = px - g[0], py - g[1]
    a = np.clip(cv2.remap(im, px, py, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101), 0, 1); return (a, i, p3) if peta else (a, i)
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
_C0 = OrderedDict()
import character as _CHM; _CHM.CEPAT = True; _CHM.SIMBOL = False
def _dasar(k, ch, pb):
    """gambar tokoh pada resolusi bertingkat; pose sama = tidak digambar ulang walau kamera bergerak"""
    K_ = (k, ch, pb)
    if K_ in _C0: _C0.move_to_end(K_); return _C0[K_]
    im, (hx, hy) = draw_character(_PK[k], ch, px_per_unit=pb, ss=2, quality=Q); bb = im.getchannel("A").getbbox(); r = None
    if bb: ar = np.asarray(im.crop(bb), np.float32) / 255; pa = ar[..., 3:]; r = (ar[..., :3] * pa, pa[..., 0], hx - bb[0], hy, bb[1])
    _C0[K_] = r
    while len(_C0) > 4: _C0.popitem(False)
    return r
def _tokoh(k, ch, ppu, buram=False):
    K_ = (k, ch, ppu)
    if K_ in _C1: _C1.move_to_end(K_); return _C1[K_]
    mx = 9.0 if buram else 17.0; pb = mx if ppu >= mx else round(17.0 * 1.06 ** -math.floor(math.log(17.0 / ppu) / math.log(1.06)), 3); b = _dasar(k, ch, pb); r = None
    if b:
        pr, pa, hx, hy, b1 = b; g = ppu / pb; wh = (max(1, round(pa.shape[1] * g)), max(1, round(pa.shape[0] * g))); gx, gy = wh[0] / pa.shape[1], wh[1] / pa.shape[0]; md = cv2.INTER_CUBIC if g > 1 else cv2.INTER_AREA
        p2, a2 = (pr, pa) if g == 1 else (cv2.resize(pr, wh, interpolation=md), cv2.resize(pa, wh, interpolation=md)); al = np.clip((a2 - .5) * 1.25 + .5, 0, 1) if g > 1 else np.clip(a2, 0, 1); r = (np.clip(p2 / np.maximum(a2, .02)[..., None], 0, 1), al, hx * gx, hy * gy + foot_y(ch) * ppu - b1 * gy)
    _C1[K_] = r
    while len(_C1) > 4: _C1.popitem(False)
    return r
def _sinar(k, key, amb, kd, rim, vol, rgb, a):
    K_ = (k, tuple(np.round(np.concatenate([np.ravel(key), np.ravel(amb), np.ravel(kd), np.ravel(rim)]), 2)), vol)
    if K_ in _C2: _C2.move_to_end(K_); return _C2[K_]
    r = relight(rgb, a, key, amb, kd, rim, vol); _C2[K_] = r
    while len(_C2) > 4: _C2.popitem(False)
    return r
HOOK = {"peta": {}, "pose": None}      # ganti tokoh (kostum lain) & ubah pose akhir tanpa menyentuh mesin
def pose_tokoh(c, t, dur):
    """pose, letak di tanah, dan parameter tokoh pada waktu t (dipakai komposit plat maupun dunia 3D penuh)"""
    pos = c["pos"]
    if c.get("path"):
        ts = [q[0] for q in c["path"]]; pos = (np.interp(t, ts, [q[1] for q in c["path"]]), np.interp(t, ts, [q[2] for q in c["path"]]))
    tt = (t - c.get("t0", 0)) * c.get("lambat", 1.0); act = c["act"]
    for (ta, ac) in c.get("acts", []):       # pergantian aksi di tengah shot
        if t >= ta: act, tt = ac, t - ta
    if act == "walk" and c.get("path") and c.get("kunci", True):       # telapak terkunci: laju siklus = laju tempuh (0,72 m/dtk pada skala 1)
        q0, q1 = c["path"][0], c["path"][-1]; v_ = math.hypot(q1[1] - q0[1], q1[2] - q0[2]) / max(.1, q1[0] - q0[0])
        if v_ > .05: tt = (min(max(t, q0[0]), q1[0]) - q0[0]) * v_ / (.72 * c.get("hgt", 1.0)) + 3
    prm = dict(c.get("prm", {})); prm.setdefault("seed", c.get("seed", 3)); prm.setdefault("energy", .45); prm.setdefault("in_place", True)
    if c.get("ex"):
        ex = c["ex"]
        if isinstance(ex, str): prm["expression"] = ex
        else:
            cur = [e for e in ex if t >= e[0]] or [ex[0]]; prm["expression"] = cur[-1][1]
            if len(cur) > 1: prm.update(expression_from=cur[-2][1], expr_t0=cur[-1][0] - (t - tt))
    p = pose_at(act, max(tt, 0), dur, prm)
    if c.get("acts"):                        # campur pose lama->baru 0,25 dtk agar tidak melompat
        ch_t = [a for a in c["acts"] if t >= a[0]]
        if ch_t and t - ch_t[-1][0] < .28:
            prev = ch_t[-2] if len(ch_t) > 1 else (c.get("t0", 0), c["act"]); q = pose_at(prev[1], max(0, t - prev[0]), dur, prm); u = ez((t - ch_t[-1][0]) / .28)
            from dataclasses import replace
            mx = lambda a, b: a + (b - a) * u if not isinstance(a, tuple) else tuple(x + (y - x) * u for x, y in zip(a, b))
            if p.arm3_L is not None or q.arm3_L is not None:          # lengan 3D dan 2D dicampur di ruang yang sama, tidak meloncat
                from akting import ke3d; p, q = ke3d(p), ke3d(q)
            if p.view == q.view: p = replace(p, **{k: mx(getattr(q, k), getattr(p, k)) for k in ("lean", "head_tilt", "hand_L", "hand_R", "leg_L", "leg_R", "root_dx", "root_dy", "look", "body_rot") + (("arm3_L", "arm3_R", "pole_L", "pole_R", "head_pitch") if p.arm3_L is not None and q.arm3_L is not None else ()) + (("foot_L", "foot_R") if p.foot_L and q.foot_L and p.foot_R and q.foot_R else ())})
    if c.get("fx0", True):
        from dataclasses import replace; p = replace(p, fx=())
    if c.get("post"): p = c["post"](p, t)
    if HOOK["pose"]: p = HOOK["pose"](p, c, t)
    if c.get("jalan"): pos = c["jalan"](t)[:2]
    if p.fingers_L or p.fingers_R: p = _rep(p, fingers_L=None, fingers_R=None)      # keputusan pengguna 30-12-2026: tangan bulat di semua ukuran shot
    return p, pos, prm
def actor(dst, inv, pl, cam, c, t, dur, L, sb):
    """c: ch, pos(x,y) dunia, act, ex, prm, t0 (mulai aksi), hgt, path=[(t,x,y),...] pergerakan"""
    if c["ch"] in HOOK["peta"]: c = dict(c, ch=HOOK["peta"][c["ch"]])
    p, pos, prm = pose_tokoh(c, t, dur); lift = max(0.0, -p.root_dy - 6); p = _rep(p, root_dy=p.root_dy + lift) if lift else p          # melompat: seluruh gambar naik, bayangan tetap di tanah, kepala tidak terpotong kanvas
    z0 = c.get("z", 0); X, Y, Z = world(pl, (pos[0], pos[1], z0)); d = Z - cam.tz
    if d < .25: return
    fx, fy, ppm = cam.out(X, Y, Z); up = world(pl, (pos[0], pos[1], z0 + 1)); ux, uy, _ = cam.out(*up); hpx = (fy - uy) * 1.78 * c.get("hgt", 1.0)
    hpx = float(hpx)
    if hpx > 3.4 * H: return            # tepat di samping kamera: di luar bingkai
    ppu = hpx / BODY; rd = p.root_dx
    if abs(rd) > 1e-6: p = _shift_walk(p, rd); fx += rd * ppu * legs(c["ch"]) if not prm.get("in_place") else 0
    ppu = round(ppu * 200) / 200          # ukuran ikut dorongan kamera tanpa meloncat
    if fx < -.48 * hpx or fx > W + .48 * hpx: return          # sepenuhnya di luar bingkai
    r_ = _tokoh(_kunci(p), c["ch"], ppu, bool(c.get("focus")))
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
    if p.body_rot and not back: shh += int(max(0, hh - hy) * sq) + 4          # terbaring: bayangan bagian bawah tidak terpotong lurus
    A = np.float32([[1, -dirx * .55, off + dirx * .55 * hy], [0, -sq * sgn, base + sgn * sq * hy]])
    sm = cv2.warpAffine(sh, A, (sw, shh)); sm = cv2.GaussianBlur(sm, (0, 0), max(1.5, hpx * .012))
    paste(dst, np.zeros(3, np.float32), sm * sb, fx - (off + hx), fy - base, inv, Z, .5)
    ww2 = int(hpx * .42); e = np.zeros((int(hpx * .09) + 8, ww2), np.float32); cv2.ellipse(e, (ww2 // 2, e.shape[0] // 2), (int(ww2 * .33), int(hpx * .02) + 1), 0, 0, 360, 1, -1); e = cv2.GaussianBlur(e, (0, 0), hpx * .012 + 1)
    paste(dst, np.zeros(3, np.float32), e * min(1, sb * 1.35), fx - ww2 / 2, fy - e.shape[0] / 2, inv, Z, .5)
    if c.get("refl") or L.get("refl"):
        rr = L.get("refl", c.get("refl", 0)); fl = rgb[::-1]; fa = a[::-1] * np.linspace(1, 0, hh, dtype=np.float32)[:, None] ** 1.5 * rr
        paste(dst, cv2.GaussianBlur(fl, (0, 0), hpx * .008 + 1), cv2.GaussianBlur(fa, (0, 0), hpx * .008 + 1), ox, fy - (hh - hy))
    if blur:                            # ruang kosong di sekeliling dulu: tanpa ini tepi kabur terpotong lurus di batas gambar tokoh
        q_ = int(3 * blur * W / 1080) + 2; rgb = np.pad(rgb, ((q_, q_), (q_, q_), (0, 0))); a = np.pad(a, q_); ox -= q_; oy -= q_; hh += 2 * q_; ww += 2 * q_
        rgb = cv2.GaussianBlur(rgb * a[..., None], (0, 0), blur * W / 1080); a2 = cv2.GaussianBlur(a, (0, 0), blur * W / 1080); rgb = rgb / np.maximum(a2, 1e-3)[..., None]; a = a2
    if p.body_rot:          # miring atau terbaring: titik terendah tubuh bertumpu di tanah, tidak tenggelam dan tidak terpotong permukaan
        bw = np.flatnonzero(a.max(1) > .5); oy -= max(0.0, float(bw[-1]) - hy - 1.2 * ppu - (hh - r_[1].shape[0]) / 2) if len(bw) else 0
    oy -= lift * ppu
    y1 = max(0, int(oy)); amb_px = dst[y1:max(y1 + 1, min(H, int(oy + hh * .7))), max(0, int(ox)):max(1, min(W, int(ox + ww)))]
    if amb_px.size: rgb = rgb * .95 + amb_px.reshape(-1, 3).mean(0) * .05
    rx, ry = ox - math.floor(ox), oy - math.floor(oy)          # letak pecahan piksel: gerak pelan tidak bergetar per piksel
    if .04 < rx < .96 or .04 < ry < .96:
        pm = cv2.warpAffine(np.dstack([rgb * a[..., None], a]), np.float32([[1, 0, rx], [0, 1, ry]]), (a.shape[1] + 1, a.shape[0] + 1), flags=cv2.INTER_LINEAR); a = pm[..., 3]; rgb = pm[..., :3] / np.maximum(a, 1e-3)[..., None]; ox, oy = math.floor(ox), math.floor(oy)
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
