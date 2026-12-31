"""RUANG GENESIS — Gaya Pria: rambut & topi (render helai 3D), kacamata, dan busana modern untuk TEMAN-TEMAN Genesis.

Hanya aktif untuk karakter yang punya kunci `gaya` di outfit. Karakter tanpa `gaya` (termasuk GENESIS) memakai
jalur gambar lama tanpa perubahan satu piksel pun (dibuktikan tests: test_gaya_pria.py).

outfit.gaya:
  rambut: two_block|quiff|comma|slick_back|undercut|messy   kupluk: true (beanie; hanya two_block)
  kacamata: {model: kotak|bulat|hitam, warna: "#c8ccd4"}
  mata:   {w: 1.0, h: 1.0, slant: 0.0}      anting: true
  atasan: kaos | hoodie | denim | kemeja          (outfit.color = warna utama)
  dalaman: "#efece4"   aksen: "#..."   kalung: true   sepatu: sneaker|boots
"""
from __future__ import annotations
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import character as CH

R = 13.0
YAW = {"front": 0.0, "three_quarter": 24.0, "side": 58.0, "back": 180.0}
_mix = lambda a, b, k: tuple(int(a[i] + (b[i] - a[i]) * max(0.0, min(1.0, k))) for i in range(3)) + (255,)
_cur: list = [None]


def G(o):
    return (o or {}).get("gaya")


# ------------------------------------------------------------------ geometri kepala 3D
def sph(th, ph):
    a, b = math.radians(th), math.radians(ph)
    return np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])


def _view(pose):
    a = math.radians(YAW.get(pose.view, 0) * (pose.facing if pose.view != "back" else 1))
    c, s = math.cos(a), math.sin(a)
    p = math.radians(-11 if pose.view == "back" else 11); cp, sp = math.cos(p), math.sin(p)
    return np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def hairline(th):
    """Elevasi garis rambut (derajat) menurut azimut: dahi tinggi, cambang turun, tengkuk rendah."""
    a = abs((th + 180) % 360 - 180)
    return float(np.interp(a, [0, 25, 45, 62, 78, 95, 120, 180], [45, 44, 38, 20, 0, 2, -18, -28]))


# ------------------------------------------------------------------ rambut & topi: sprite hasil render helai 3D (blender/rambut.py)
from functools import lru_cache
RAMBUT = CH.SKILL_DIR / "assets-rambut"


SUDUT = (-58, -36, -18, 0, 18, 36, 58)


def yaw_kepala(pose):
    y = getattr(pose, "head_yaw", None)
    return y if y is not None else 180.0 if pose.view == "back" else YAW.get(pose.view, 0) * pose.facing


@lru_cache(maxsize=8)
def _sumber(nama, a, px):
    """satu sudut render rambut pada ukuran px (premultiplied); jangan diubah di tempat"""
    im = Image.open(RAMBUT / "v2" / f"{nama}_{a}.png").convert("RGBA"); q = np.asarray(im.resize((px, px), Image.LANCZOS), np.float32) / 255; q[..., :3] *= q[..., 3:]; return q


@lru_cache(maxsize=3)
def _rambut(nama, px, yaw, pitch, warna):
    """sprite pada sudut mana pun: dua sudut render terdekat diputar di permukaan bola lalu dicampur -> toleh tanpa lompatan"""
    import cv2
    ambil = lambda a: _sumber(nama, a, px)
    if abs(yaw) > 100: q = ambil(180)
    else:
        yaw = max(-58, min(58, yaw)); hi = min(a for a in SUDUT if a >= yaw - 1e-6); lo = max(a for a in SUDUT if a <= yaw + 1e-6); c = (px - 1) / 2; rr = px / 3.6 * 1.16; X, Y = np.meshgrid((np.arange(px) - c) / rr, (np.arange(px) - c) / rr)
        def putar(a):
            d, p = math.radians(yaw - a), math.radians(pitch)
            if abs(d) < 1e-4 and abs(p) < 1e-4: return ambil(a)
            Z = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1)); y1 = Y * math.cos(p) - Z * math.sin(p); z1 = Z * math.cos(p) + Y * math.sin(p); x0 = X * math.cos(d) - z1 * math.sin(d); w = np.clip((1.0 - np.hypot(X, Y)) * 5, 0, 1); w = w * w * (3 - 2 * w)
            return cv2.remap(ambil(a), ((X + (x0 - X) * w) * rr + c).astype(np.float32), ((Y + (y1 - Y) * w) * rr + c).astype(np.float32), cv2.INTER_LINEAR)
        if hi == lo: q = putar(lo)
        else: k = min(1, max(0, ((yaw - lo) / (hi - lo) - .22) / .56)); k = k * k * (3 - 2 * k); q = putar(lo) * (1 - k) + putar(hi) * k
    al = q[..., 3:]; rgb = q[..., :3] / np.maximum(al, .02)
    if warna:
        w = np.array(CH.C(warna)[:3], np.float32) / 255; m = al[..., 0] > .15; lu = rgb @ np.array([.3, .59, .11], np.float32); a, b = np.percentile(lu[m], (4, 97)); k = np.clip((lu - a) / max(.01, b - a), 0, 1.25)[..., None]; rgb = w * (.22 + 1.05 * k) + .18 * np.clip(k - .82, 0, 1)
    al = np.clip(al * 1.12, 0, 1); return Image.fromarray((np.clip(np.dstack([rgb, al]), 0, 1) * 255).astype(np.uint8), "RGBA")


def draw_hair(pen, hc, g, pose):
    n = f"{g['rambut']}{'_kupluk' if g.get('kupluk') else ''}"; px = max(8, int(round(3.6 * R * pen.s))); im = _rambut(n, px, round(yaw_kepala(pose), 1), round(getattr(pose, "head_pitch", 0), 1), g.get("rambut_warna"))
    t = -getattr(pose, "head_tilt", 0) * .6
    if abs(t) > .2: im = im.rotate(-t, resample=Image.BICUBIC)
    x, y = pen.P(hc); x, y = int(round(x - px / 2)), int(round(y - px / 2)); pen.img.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def draw_ear(pen, hc, g, pose):
    if not g.get("anting") or pose.view == "back": return
    v = _view(pose) @ sph(-80, -16)
    if v[2] > -.05:
        c = (hc[0] + v[0] * R * 1.0, hc[1] - v[1] * R); pen.circle(c, .75, fill=(214, 218, 226, 255), outline=(110, 112, 120, 255), width=.15); pen.circle((c[0] - .2, c[1] - .25), .24, fill=(255, 255, 255, 255))


def draw_glasses(pen, hc, g, pose):
    k = g.get("kacamata")
    if not k or pose.view == "back": return
    y_ = yaw_kepala(pose); f = 1 if y_ >= 0 else -1; q = min(abs(y_), 46); fr = CH.C(k.get("warna", "#c8ccd4"))
    x = hc[0] + pose.look * 2.0 * 0 + f * float(np.interp(q, (0, 24, 46), (0, 2.4, 4.3))); y = hc[1] + 1.4 + getattr(pose, "head_pitch", 0) * .21; far = float(np.interp(q, (0, 24, 46), (1, .80, .52))); sides = [(-1, far if f > 0 else 1), (1, 1 if f > 0 else far)]
    samping = pose.view == "side" and getattr(pose, "head_yaw", None) is None
    if samping: x = hc[0] + f * 4.2; sides = [(f, .85)]
    for sd, fs in sides:
        c = x + sd * 5.2 * fs; w, h = 4.35 * fs, 3.35; n = 5.0 if k["model"] == "kotak" else 2.0 if k["model"] == "bulat" else 3.2
        if k["model"] == "bulat": h = 3.9; w = 3.9 * fs
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48; ct, st = math.cos(t), math.sin(t)
            pts.append((c + w * math.copysign(abs(ct) ** (2 / n), ct), y + h * math.copysign(abs(st) ** (2 / n), st) * (1 if k["model"] != "hitam" or st < 0 else .85)))
        if k["model"] == "hitam": pen.poly(pts, fill=(70, 46, 22, 105))
        else: pen.poly(pts, fill=(150, 200, 230, 20))
        pen.poly([(c - w * .72, y - h * .72), (c - w * .25, y - h * .72), (c - w * .62, y + h * .55), (c - w * .82, y + h * .55)], fill=(255, 255, 255, 34 if k["model"] != "hitam" else 60))
        pen._outline(pts, CH.shade(fr, .45), .95); pen._outline(pts, fr, .55)
        ex_ = hc[0] + sd * (R - .2)
        if samping: pen.line([(x + f * 5.2 * .85 - f * 3.7, y - 1.4), (hc[0] - f * R * .35, y - 1.9)], fr, .5, caps=False)
        elif q < 8 or sd == -f: pen.line([(c + sd * w, y - h * .45), (hc[0] + sd * math.sqrt(R * R - 1.2), y - 1.6)], fr, .5, caps=False)
    if samping: pass
    else:
        a = x - 5.2 * sides[0][1] + 4.35 * sides[0][1]; b = x + 5.2 * sides[1][1] - 4.35 * sides[1][1]; pen.line([(a, y - .9), ((a + b) / 2, y - 1.5), (b, y - .9)], fr, .55, caps=False)


# ------------------------------------------------------------------ busana
def _stitch(pen, pts, col, w=.16, dash=.75):
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, int(L / dash))
        for i in range(n): pen.line([CH._at(a, b, (i + .15) / n), CH._at(a, b, (i + .72) / n)], col, w, caps=False)


def _hem(pen, B, sk, y0, y1, col, mat, w=7.1):
    pen.poly([B(-w, y0), B(w, y0), B(w - .1, y1), B(-w + .1, y1)], fill=col, mat=mat)
    for i in range(20): x = -w + .5 + i * (2 * w - 1) / 19; pen.line([B(x, y0 + .25), B(x, y1 - .2)], CH.shade(col, .72), .12, caps=False)


def _tee_front(pen, sk, pose, col, sh, chain=None):
    nc = sk["neck"]; kx = max(sk["kx"], .55)
    arc = lambda rx, ry, o: [(nc[0] + sh + rx * kx ** .3 * math.cos(math.pi * k / 14), nc[1] + o + ry * math.sin(math.pi * k / 14)) for k in range(15)]
    pen.poly(arc(4.1, 3.1, 1.0), fill=(9, 9, 11, 255)); pen.line(arc(4.2, 3.2, 1.0), CH.shade(col, .82), 1.05, caps=False, mat="knit"); pen.line(arc(4.7, 3.75, 1.0), CH.shade(col, .58), .16, caps=False)
    if chain:
        c = CH.C(chain); q = [(x_ - pose.coat_wind * .22 * math.sin(math.pi * k_ / 14), y_) for k_, (x_, y_) in enumerate(arc(3.7, 7.2, 1.3))]; pen.line(q, CH.shade(c, .5), .6, caps=False); pen.line(q, c, .34, caps=False)


def body_front(pen, sk, pose, o, rim):
    g = G(o); B = sk["body"]; T = CH.TORSO; main = CH.C(o["color"]); f = pose.facing; at = g["atasan"]; back = pose.view == "back"
    kx = max(sk["kx"], .3); sh = f * (1.6 if pose.view == "three_quarter" else 2.6 if pose.view == "side" else 0); S = sh / kx; nc = sk["neck"]; hip = sk["hip"]
    lum = sum(main[:3]); hi = CH.shade(main, 1.55) if lum < 240 else CH.shade(main, .80)
    if back:
        if at == "hoodie":
            pen.poly([B(-6.4, -T), B(6.4, -T), B(5.2, -T + 8.0), B(0, -T + 10.6), B(-5.2, -T + 8.0)], fill=CH.shade(main, 1.1), outline=CH.shade(main, .5), width=.3, mat="knit"); _hem(pen, B, sk, .4, 3.0, CH.shade(main, .92), "knit")
        elif at == "denim":
            st = CH.C(g.get("jahitan", "#a08a68")); _stitch(pen, [B(-7.4, -T + 7), B(7.4, -T + 7)], st)
            for s_ in (-1, 1): _stitch(pen, [B(s_ * 3.6, -T + 7), B(s_ * 2.6, .4)], st)
            _hem(pen, B, sk, .4, 2.7, CH.shade(main, .95), "denim")
        pen.fx.flush(.4); return
    if at == "kaos":
        _tee_front(pen, sk, pose, main, sh, g.get("kalung"))
        for s_ in (-1, 1):
            pen.fold([B(s_ * 7.0, -T + 6.5), B(s_ * 3.2, -T + 10.5)], 1.2, 24); pen.fold([B(s_ * 6.6, -3), B(s_ * 1.5, -7.5)], 1.3, 22); pen.fold([B(s_ * 6.4, 1), B(s_ * 2.0, -2.0)], 1.2, 20); pen.gleam([B(s_ * 5.6, -T + 9), B(s_ * 3.0, -T + 11.4)], .5, 36)
        pen.line([B(-6.9, 1.7), B(6.9, 1.7)], CH.shade(main, .72), .16, caps=False)
        if g.get("aksen"): pen.poly([B(3.0 + S, -T + 9), B(4.9 + S, -T + 9), B(4.9 + S, -T + 9.7), B(3.0 + S, -T + 9.7)], fill=CH.C(g["aksen"]))
    elif at == "hoodie":
        inner = CH.C(g.get("dalaman", "#efece4")); ak = CH.C(g.get("aksen", "#cfd2d8"))
        pen.poly([(nc[0] - 3.7 + sh, nc[1] + .4), (nc[0] + 3.7 + sh, nc[1] + .4), (nc[0] + sh, nc[1] + 5.6)], fill=inner, mat="cotton")
        for s_ in (-1, 1):       # tudung terlipat di bahu, bertumpuk di depan
            pen.poly([(nc[0] + s_ * 1.0 + sh * .9, nc[1] + 6.4), (nc[0] + s_ * 4.0 + sh * .6, nc[1] + 1.0), (nc[0] + s_ * 6.6 * kx ** .4, nc[1] - 1.2), (nc[0] + s_ * 8.4 * kx ** .5, nc[1] + 1.4), (nc[0] + s_ * 6.0 * kx ** .4 + sh * .5, nc[1] + 5.4), (nc[0] + s_ * 2.0 + sh * .9, nc[1] + 8.6)], fill=CH.shade(main, 1.22), outline=CH.shade(main, .5), width=.28, mat="knit")
            pen.fold([(nc[0] + s_ * 5.8 + sh * .5, nc[1] + .8), (nc[0] + s_ * 2.0 + sh, nc[1] + 7.2)], .7, 110)
            x = nc[0] + s_ * 1.7 + sh; pen.circle((x, nc[1] + 7.0), .42, fill=(170, 172, 180, 255)); sw = -pose.coat_wind * .3
            pen.line([(x, nc[1] + 7.0), (x + s_ * .35 + sw * .5, nc[1] + 11), (x + s_ * .2 + sw, nc[1] + 14.6)], CH.shade(ak, .55), .72); pen.line([(x, nc[1] + 7.0), (x + s_ * .35 + sw * .5, nc[1] + 11), (x + s_ * .2 + sw, nc[1] + 14.6)], ak, .46)
            pen.line([(x + s_ * .2 + sw, nc[1] + 14.4), (x + s_ * .2 + sw, nc[1] + 15.9)], (190, 192, 200, 255), .62)
        pk = [B(-3.9 + S * .5, -8.6), B(3.9 + S * .5, -8.6), B(5.9 + S * .5, -3.6), B(5.9 + S * .5, .2), B(-5.9 + S * .5, .2), B(-5.9 + S * .5, -3.6)]
        pen.poly(pk, fill=CH.shade(main, 1.12), outline=CH.shade(main, .5), width=.25, mat="knit"); _stitch(pen, [pk[4], pk[5], pk[0], pk[1], pk[2], pk[3]], hi, .13)
        for s_ in (-1, 1): pen.fold([pk[1] if s_ > 0 else pk[0], pk[2] if s_ > 0 else pk[5]], .9, 150)
        _hem(pen, B, sk, .5, 3.2, CH.shade(main, .92), "knit")
    elif at == "denim":
        inner = CH.C(g.get("dalaman", "#efece4")); st = CH.C(g.get("jahitan", "#a08a68")); bt = (176, 172, 164, 255)
        pen.poly([B(-3.4 + S, -T + .4), B(3.4 + S, -T + .4), B(3.0 + S, 2.2), B(-3.0 + S, 2.2)], fill=inner, mat="cotton")
        pen.fold([B(-2.4 + S, -9), B(1.6 + S, -7)], .6, 70); pen.fold([B(2.4 + S, -4), B(-1.2 + S, -2)], .6, 60); _tee_front(pen, sk, pose, inner, sh, g.get("kalung"))
        for s_ in (-1, 1):
            e = lambda y: B(s_ * 3.0 + S - s_ * .5 * math.sin((y + T) / T * 2.4), y)
            pen.fold([e(-T + 3), e(-10), e(2)], 1.5, 150)
            pn = [B(s_ * 8.2, -T + 1.2), e(-T + 1.6), e(-T + 8), e(-8), e(2.4), B(s_ * 7.2, 2.4)]; pen.poly(pn, fill=main, outline=CH.shade(main, .45), width=.3, mat="denim")
            _stitch(pen, [B(s_ * 3.75 + S, -T + 5), B(s_ * 3.45 + S, -8), B(s_ * 3.6 + S, 0)], st)
            for i in range(4):
                c = B(s_ * 3.15 + S - s_ * .5 * math.sin((5 + i * 5) / T * 2.4), -T + 6 + i * 4.9); pen.circle((c[0] + s_ * .35, c[1]), .44, fill=bt, outline=(70, 66, 60, 255), width=.12) if s_ > 0 else None
            if pose.view != "side" or s_ == f:      # saku dada berpenutup
                a, b, y = 4.0 + abs(S) * .1, 7.0, -T + 8.2
                pen.poly([B(s_ * a + S * .4, y), B(s_ * b, y), B(s_ * b, y + 5.6), B(s_ * (a + b) / 2 + S * .2, y + 6.4), B(s_ * a + S * .4, y + 5.6)], fill=CH.shade(main, 1.12), outline=CH.shade(main, .5), width=.2, mat="denim")
                fl = [B(s_ * (a - .1) + S * .4, y - .2), B(s_ * (b + .1), y - .2), B(s_ * (b + .1), y + 1.5), B(s_ * (a + b) / 2 + S * .2, y + 2.3), B(s_ * (a - .1) + S * .4, y + 1.5)]
                pen.poly(fl, fill=CH.shade(main, 1.28), outline=CH.shade(main, .5), width=.2, mat="denim"); _stitch(pen, fl[2:5], st, .13); pen.circle(CH._add(fl[3], (0, -.75)), .36, fill=bt)
                _stitch(pen, [B(s_ * 3.4 + S * .6, y - .9), B(s_ * 7.9, y - .9)], st, .13); _stitch(pen, [B(s_ * 5.6, y + 7), B(s_ * 4.9 + S * .3, .2)], st, .13)
            hm = [B(s_ * 7.3, .4), B(s_ * 2.7 + S, .4), B(s_ * 2.8 + S, 2.9), B(s_ * 7.1, 2.9)]; pen.poly(hm, fill=CH.shade(main, 1.15), outline=CH.shade(main, .5), width=.22, mat="denim"); _stitch(pen, [B(s_ * 7.1, .9), B(s_ * 2.9 + S, .9)], st, .13)
            cl = [(nc[0] + s_ * 2.9 + sh, nc[1] + .2), (nc[0] + s_ * 5.6 * kx ** .4 + sh * .5, nc[1] - .6), (nc[0] + s_ * 7.6 * kx ** .4 + sh * .6, nc[1] + 5.0), (nc[0] + s_ * 4.1 + sh, nc[1] + 6.4)]
            pen.fold([CH._add(cl[2], (0, .7)), CH._add(cl[3], (0, .7))], .9, 150); pen.poly(cl, fill=CH.shade(main, 1.38), outline=CH.shade(main, .5), width=.25, mat="denim"); _stitch(pen, [CH._add(cl[2], (-s_ * .5, -.5)), CH._add(cl[3], (s_ * .1, -.6))], st, .13)
    elif at == "kemeja":
        sk_c = CH.C(g.get("dalaman")) if g.get("dalaman") else (9, 9, 11, 255); v = (nc[0] + sh, nc[1] + 9.0)
        pen.poly([(nc[0] - 3.5 + sh, nc[1] + .3), (nc[0] + 3.5 + sh, nc[1] + .3), v], fill=sk_c)
        if g.get("kalung"):
            c = CH.C(g["kalung"]); q = [(nc[0] + sh + 2.7 * math.cos(math.pi * k / 14) - pose.coat_wind * .18 * math.sin(math.pi * k / 14), nc[1] + 1.2 + 4.6 * math.sin(math.pi * k / 14)) for k in range(15)]; pen.line(q, CH.shade(c, .5), .55, caps=False); pen.line(q, c, .32, caps=False)
        pl = [v, B(S, -8), B(S * .9, 3.0)]; pen.fold([CH._add(p, (.9, 0)) for p in pl], .7, 130); pen.line(pl, CH.shade(main, 1.30), 1.5, caps=False, mat=o.get("material")); pen.line([CH._add(p, (.78, 0)) for p in pl], CH.shade(main, .45), .16, caps=False)
        for i in range(5): c = B(S * .95, -T + 11.2 + i * 3.5); pen.circle(c, .36, fill=(150, 152, 160, 255), outline=(40, 40, 46, 255), width=.1)
        for s_ in (-1, 1):
            cl = [(nc[0] + s_ * 2.6 + sh, nc[1] - .3), (nc[0] + s_ * 5.3 * kx ** .4 + sh * .6, nc[1] + .2), (nc[0] + s_ * 6.2 * kx ** .4 + sh * .8, nc[1] + 6.2), (nc[0] + s_ * 1.5 + sh, nc[1] + 6.4 + .6)]
            pen.fold([cl[2], cl[3]], 1.1, 150); pen.poly(cl, fill=CH.shade(main, 1.42), outline=CH.shade(main, 2.3), width=.16, mat=o.get("material"))
            pen.fold([B(s_ * 7.0, -T + 7), B(s_ * 2.6 + S, -T + 12.5)], .7, 90); pen.fold([B(s_ * 6.6, -4), B(s_ * 1.8 + S, -8)], .7, 80); pen.gleam([B(s_ * 5.8, -T + 8.6), B(s_ * 3.4, -T + 11.4)], .6, 60); pen.gleam([B(s_ * 5.8, -5), B(s_ * 3.0, -7.4)], .5, 48)
        if pose.view != "side": pk = [B(3.0 + S * .6, -T + 9.4), B(6.4, -T + 9.4), B(6.4, -T + 13.6), B(4.7 + S * .3, -T + 14.6), B(3.0 + S * .6, -T + 13.6)]; pen.poly(pk, fill=CH.shade(main, 1.14), outline=CH.shade(main, 1.9), width=.13, mat=o.get("material"))
        pen.line([B(-6.9, 2.0), B(-3, 2.8), B(0, 2.9), B(3, 2.8), B(6.9, 2.0)], hi, .16, caps=False)
    pen.fx.flush(.42)


def taper(pen, pts, ws, col, rim, mat, rw=.42):
    """anggota badan: garis tengah melengkung halus di sendi, lebar meruncing, tepi tipis"""
    A, Bz, D = pts; r1, r2 = min(.42, 3.4 / max(3.4, math.dist(A, Bz))), min(.42, 3.4 / max(3.4, math.dist(Bz, D))); p, q = CH._at(A, Bz, 1 - r1), CH._at(Bz, D, r2); L = []
    for i in range(12): L.append((*CH._at(A, p, i / 12), i / 12 * (1 - r1)))
    for i in range(9): u = i / 8; e1, e2 = CH._at(p, Bz, u), CH._at(Bz, q, u); L.append((*CH._at(e1, e2, u), 1 - r1 + u * (r1 + r2)))
    for i in range(1, 13): L.append((*CH._at(q, D, i / 12), 1 + r2 + i / 12 * (1 - r2)))
    W = [float(np.interp(t, (0, .5, 1, 1.5, 2), ws)) / 2 for *_, t in L]
    def gambar(d, P, tb, fill):
        k = pen.s
        for (x0, y0, _), (x1, y1, _), w0, w1 in zip(L, L[1:], W, W[1:]):
            u = CH._unit((x0, y0), (x1, y1)); n = (-u[1], u[0]); w0, w1 = w0 + tb, w1 + tb; d.polygon([P((x0 + n[0] * w0, y0 + n[1] * w0)), P((x1 + n[0] * w1, y1 + n[1] * w1)), P((x1 - n[0] * w1, y1 - n[1] * w1)), P((x0 - n[0] * w0, y0 - n[1] * w0))], fill=fill)
        for (x, y, _), w in zip(L, W): X, Y = P((x, y)); w = (w + tb) * k; d.ellipse([X - w, Y - w, X + w, Y + w], fill=fill)
    gambar(pen.d, pen.P, rw, rim)
    if pen.hq: CH.shaded_fill(pen, lambda d, P: gambar(d, P, 0, 255), [(x, y) for x, y, _ in L], max(W) + .5, col, mat)
    else: gambar(pen.d, pen.P, 0, col)


def badan(pen, sk, pose, o, rim):
    """siluet badan: lereng bahu, dada, pinggang, ujung baju sedikit melengkung dan menutupi celana"""
    B, T = sk["body"], CH.TORSO; at = G(o)["atasan"]; hem = {"kaos": 3.0, "kemeja": 3.4, "denim": 2.2, "hoodie": 2.6}[at]; lb = .5 if at in ("hoodie", "denim") else 0
    def sisi(s, sr): return [B(s * 3.1, -T - 1.0), B(s * 5.6, -T - .3 + sr * .5), B(s * 8.0, -T + .9 + sr), B(s * 8.9, -T + 3.0 + sr), B(s * (8.2 + lb), -T + 8), B(s * (7.35 + lb), -9.5), B(s * (7.1 + lb), -3), B(s * (7.25 + lb), hem - .5)]
    bw = [B(6.6 - 13.2 * k / 8, hem + .45 * math.sin(math.pi * k / 8)) for k in range(9)]; pts = sisi(-1, pose.shrug_L)[::-1] + sisi(1, pose.shrug_R) + bw; col = CH.C(o["color"]); m = CH.body_mat(o)
    pen._outline(pts, rim, .9); pen.poly(pts, fill=col, mat=m); pen.fold([B(-6.6, hem - .2), B(6.6, hem - .2)], .5, 60)
    kx = max(sk["kx"], .5)
    for s in (-1, 1): pen.fold([B(s * 7.6, -T + 7), B(s * 6.3, -T + 11), B(s * 6.4, -6)], 1.1, 80)      # bayangan sisi dada -> pinggang


def arm(pen, sk, a, pose, o, rim):
    g = G(o); at = g["atasan"]; main = CH.C(o["color"]); sh, el, hd = sk[a]; w = CH.ARM_W; mat = CH.body_mat(o); inkskin = (13, 13, 16, 255)
    short, roll = at == "kaos", at == "kemeja"
    if short or roll:
        taper(pen, sk[a], (w * .92, w * .86, w * .78, w * .74, w * .60), inkskin, rim, "skin")
        if short:
            e = CH._at(sh, el, .72); u = CH._unit(sh, el); p = (-u[1], u[0]); W0, W1 = w * .62, w * .72
            q = [CH._add(sh, p, W0), CH._add(e, p, W1), CH._add(e, p, -W1), CH._add(sh, p, -W0)]
            pen.circle(sh, W0 + .5, fill=rim); pen.poly(q, fill=main, outline=rim, width=.4, mat=mat); pen.circle(sh, W0, fill=main, mat=mat); pen.poly(q, fill=main, mat=mat)
            pen.line([CH._add(CH._at(sh, el, .64), p, W1 * .95), CH._add(CH._at(sh, el, .64), p, -W1 * .95)], CH.shade(main, .7), .16, caps=False); pen.fold([CH._add(CH._at(sh, el, .2), p, W0 * .8), CH._add(CH._at(sh, el, .5), p, -W1 * .3)], .6, 85)
            pen.fold([CH._add(e, p, W1), CH._add(e, p, -W1)], .5, 120)
        else:
            c = CH._at(el, hd, .34); taper(pen, (sh, el, c), (w * 1.14, w * 1.06, w * 1.0, w * .98, w * .96), main, rim, mat); CH.band(pen, el, hd, .16, .40, w + .9, CH.shade(main, 1.35), mat=mat); pen.fold([el, CH._at(el, hd, .18)], .6, 90)
            u1, u2 = CH._unit(sh, el), CH._unit(el, hd); p1 = (-u1[1], u1[0]); pen.fold([CH._add(CH._at(sh, el, .55), p1, -w * .4), CH._add(CH._at(sh, el, .75), p1, w * .3)], .5, 100); pen.gleam([CH._add(CH._at(sh, el, .2), p1, -w * .15), CH._add(CH._at(sh, el, .8), p1, -w * .2)], .6, 46)
    else:
        taper(pen, sk[a], (w * 1.22, w * 1.14, w * 1.06, w * 1.02, w * .90), main, rim, mat); u1, u2 = CH._unit(sh, el), CH._unit(el, hd); p1, p2 = (-u1[1], u1[0]), (-u2[1], u2[0])
        for t, k in ((.5, 1), (.8, -1)): pen.fold([CH._add(CH._at(sh, el, t), p1, -w * .45 * k), CH._add(CH._at(sh, el, t + .16), p1, w * .3 * k)], .55, 95)
        for t, k in ((.12, 1), (.38, -1)): pen.fold([CH._add(CH._at(el, hd, t), p2, -w * .45 * k), CH._add(CH._at(el, hd, t + .13), p2, w * .35 * k)], .5, 95)
        CH.band(pen, el, hd, .60, .76, w * .98, CH.shade(main, 1.2 if at == "denim" else .95), mat=mat)
        if at == "denim":
            st = CH.C(g.get("jahitan", "#a08a68")); _stitch(pen, [CH._add(CH._at(el, hd, .62), p2, w * .45), CH._add(CH._at(el, hd, .62), p2, -w * .45)], st, .13); _stitch(pen, [CH._add(sh, p1, w * .1), CH._add(el, p1, w * .1), CH._at(el, hd, .58)], st, .12); pen.circle(CH._add(CH._at(el, hd, .69), p2, w * .22), .34, fill=(176, 172, 164, 255))
        else:
            for i in range(6): x = (-.42 + .84 * i / 5) * w; pen.line([CH._add(CH._at(el, hd, .61), p2, x), CH._add(CH._at(el, hd, .75), p2, x)], CH.shade(main, .62), .12, caps=False)
    pen.fx.flush(.4)
    if g.get("jam") and a == "armL":
        c = CH.C(g["jam"]); CH.band(pen, el, hd, .60, .69, w * .86, c, mat="metal" if sum(c[:3]) > 300 else "leather"); m = CH._at(el, hd, .645); pen.circle(m, 1.5, fill=CH.shade(c, .7)); pen.circle(m, 1.35, fill=c, outline=CH.shade(c, .45), width=.2); pen.circle(m, .95, fill=(16, 20, 30, 255)); pen.line([m, CH._add(m, (.45, -.5))], (240, 240, 245, 255), .15, caps=False)
    if g.get("gelang") and a == "armR": CH.band(pen, el, hd, .64, .69, w * .84, CH.C(g["gelang"]), mat="leather")
    if getattr(pose, "pocket_L" if a == "armL" else "pocket_R", 0) > .5: return          # tangan di dalam saku
    pen.circle(hd, CH.HAND_R, (12, 12, 15, 255), outline=rim, width=.3, mat="skin")
    fg = getattr(pose, "fingers_L" if a == "armL" else "fingers_R", None)          # medium/close-up: ibu jari + jari
    if fg: pen.fx.flush(.3); CH.draw_fingers(pen, hd, fg, pose.facing, (12, 12, 15, 255), rim)


def shoe(pen, foot, view, f, side, col, rim, kind, sol):
    x, y = foot; fr = view in ("front", "back")
    if fr:
        cx = x + side * .6; up = [(cx + 3.0 * math.cos(math.pi * i / 12), y + .6 - 2.9 * math.sin(math.pi * i / 12)) for i in range(13)]
        pen.poly(up, fill=col, outline=rim, width=.25, mat="leather"); pen.poly([(cx - 3.25, y + .4), (cx + 3.25, y + .4), (cx + 3.2, y + 1.75), (cx - 3.2, y + 1.75)], fill=sol, outline=CH.shade(sol, .55), width=.18, mat="plastic")
        if view == "front":
            pen.chord((cx - 2.3, y - .8), (cx + 2.3, y + 2.2), 180, 360, fill=CH.shade(col, .9 if sum(col[:3]) > 300 else 1.4))
            for i in range(3): pen.line([(cx - 1.0, y - 1.9 + i * .55), (cx + 1.0, y - 1.75 + i * .55)], sol if kind == "sneaker" and sum(col[:3]) < 300 else CH.shade(col, .6), .24)
    else:
        k = f * (.86 if view == "three_quarter" else 1.05); X = lambda u: x + u * k
        pen.poly([(X(-2.6), y - 2.8), (X(1.0), y - 3.0), (X(2.6), y - 1.6), (X(4.6), y - .8), (X(5.6), y + .5), (X(-2.8), y + .5)], fill=col, outline=rim, width=.25, mat="leather")
        pen.poly([(X(-3.0), y + .35), (X(5.7), y + .35), (X(5.6), y + 1.4), (X(5.1), y + 1.75), (X(-3.0), y + 1.75)], fill=sol, outline=CH.shade(sol, .55), width=.18, mat="plastic")
        for i in range(3): pen.line([(X(1.1 + i * .8), y - 2.5 + i * .55), (X(2.0 + i * .8), y - 1.5 + i * .4)], sol if sum(col[:3]) < 300 else CH.shade(col, .6), .24)
        if kind == "sneaker": pen.line([(X(-1.6), y - 1.0), (X(.6), y - .2), (X(2.4), y - .5)], CH.shade(col, .75 if sum(col[:3]) > 300 else 2.2), .42)


# ------------------------------------------------------------------ pemasangan: hanya bercabang jika outfit.gaya ada
def benda(pen, name, H, f, rim):
    """benda genggam yang terbaca di layar kecil; digambar menutupi separuh tangan, ibu jari/jari cukup bola"""
    x, y = H
    if name == "gelas_kertas":
        q = [(x - 2.5, y - 6.6), (x + 2.5, y - 6.6), (x + 1.9, y + 1.6), (x - 1.9, y + 1.6)]; pen.poly(q, fill=(236, 230, 220, 255), outline=(120, 108, 92, 255), width=.18, mat="cotton")
        pen.poly([(x - 2.35, y - 4.3), (x + 2.35, y - 4.3), (x + 2.05, y - .6), (x - 2.05, y - .6)], fill=(126, 84, 50, 255), mat="cotton"); pen.poly([(x - 2.8, y - 7.5), (x + 2.8, y - 7.5), (x + 2.8, y - 6.4), (x - 2.8, y - 6.4)], fill=(38, 34, 32, 255), outline=(90, 80, 70, 255), width=.12, mat="plastic")
        pen.ellipse((x + f * .4, y + 1.0), 2.3, 1.2, fill=(12, 12, 15, 255))
    elif name == "cangkir":                # cangkir keramik putih bertelinga
        pen.arc((x + f * 3.1, y - 1.6), 1.7, 1.9, 0, 360, (206, 200, 190, 255), .6); q = [(x - 3.0, y - 4.6), (x + 3.0, y - 4.6), (x + 2.6, y + .6), (x + 1.7, y + 1.8), (x - 1.7, y + 1.8), (x - 2.6, y + .6)]; pen.poly(q, fill=(238, 234, 226, 255), outline=(120, 112, 100, 255), width=.16, mat="cotton")
        pen.ellipse((x, y - 4.6), 3.0, .75, fill=(230, 226, 218, 255), outline=(130, 122, 110, 255), width=.14); pen.ellipse((x, y - 4.55), 2.5, .5, fill=(46, 22, 10, 255)); pen.ellipse((x - f * 2.2, y + .5), 2.2, 1.9, fill=(12, 12, 15, 255))
    elif name == "keranjang":              # keranjang anyaman kosong, dipeluk dua tangan
        T_, Bw, y0, y1 = 9.2, 7.2, y - 4.2, y + 5.2; c = (168, 118, 66, 255); L_ = lambda v, s: x + s * (T_ + (Bw - T_) * v)
        pen.ellipse((x, y0), T_, 2.0, fill=(48, 30, 17, 255), outline=CH.shade(c, .7), width=.3); el = lambda v, r, a0, a1: [(x + (T_ + (Bw - T_) * v) * math.cos(math.radians(a)), y0 + (y1 - y0) * v + r * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 6)]
        pen.poly(el(0, 2.0, 0, 180)[::-1] + el(1, 1.5, 0, 180), fill=c, outline=(84, 54, 28, 255), width=.22, mat="cotton")
        for k in range(1, 8): v = k / 8; pen.line(el(v, 2.0 - .5 * v, 2, 178), CH.shade(c, .62 if k % 2 else 1.25), .26, caps=False)
        for k in range(15):
            a = math.radians(6 + 168 * k / 14); pen.line([(x + T_ * math.cos(a), y0 + 2.0 * math.sin(a)), (x + Bw * math.cos(a), y1 + 1.5 * math.sin(a))], CH.shade(c, .55), .22, caps=False)
        pen.line(el(0, 2.0, 0, 180), CH.shade(c, 1.35), .75, caps=False)
        for s in (-1, 1): pen.circle((x + s * 6.6, y + 1.6), 2.6, fill=(12, 12, 15, 255), outline=rim, width=.25)
    else:                                  # ponsel: punggung abu grafit, bingkai logam, dua lensa
        a = .16 * f; R_ = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y - 2.2 + u * math.sin(a) + v * math.cos(a))
        pen.poly([R_(-2.4, -4.6), R_(2.4, -4.6), R_(2.4, 4.4), R_(-2.4, 4.4)], fill=(66, 70, 80, 255), outline=(168, 172, 184, 255), width=.24, mat="metal")
        for v in (-3.4, -2.0): pen.circle(R_(-1.3, v), .55, fill=(14, 14, 18, 255), outline=(150, 154, 166, 255), width=.12)
        pen.ellipse((x, y + 1.2), 2.4, 1.2, fill=(12, 12, 15, 255))


def install():
    if getattr(CH, "_gaya", False): return
    CH._gaya = True
    o_head, o_face, o_eye, o_eyew, o_front, o_arm, o_shoe, o_legs, o_body, o_res = (CH.draw_headwear, CH.draw_face, CH._eye_poly, CH.draw_eyewear, CH.draw_front_details, CH.draw_arm, CH.draw_shoe, CH.draw_legs, CH.draw_body, CH._draw_character)

    def headwear(pen, hc, o, pose, rim, phase):
        g = G(o)
        if not g: return o_head(pen, hc, o, pose, rim, phase)
        if phase == "front":
            if pose.view != "back": pen.ellipse((hc[0] - 6.5 + (pose.facing * 2 if pose.view != "front" else 0), hc[1] - 7), 3.5, 2.2, fill=CH.INK)      # kilau dahi lama tertutup rambut
            draw_hair(pen, hc, g, pose); draw_ear(pen, hc, g, pose); draw_glasses(pen, hc, g, pose)

    def eye(spec, side, cx, cy, look, openness, far):
        m = _cur[0]
        if m and spec["kind"] in (None, "almond"): spec = dict(spec, w=spec["w"] * m.get("w", 1), h=spec["h"] * m.get("h", 1), slant=spec["slant"] + m.get("slant", 0))
        return o_eye(spec, side, cx, cy, look, openness, far)

    def one(pose, char, *a):
        g = G(char["outfit"]); _cur[0] = (g or {}).get("mata")
        try: return o_res(pose, char, *a)
        finally: _cur[0] = None

    def front(pen, sk, pose, o, rim):
        if not G(o): return o_front(pen, sk, pose, o, rim)
        body_front(pen, sk, pose, o, rim); acc = {k: v for k, v in o.items() if k != "gaya"}
        if o.get("accessories"): o_front(pen, sk, pose, dict(acc, neck={}, shirt=None), rim)

    def body(pen, sk, pose, o, rim):
        if not G(o): return o_body(pen, sk, pose, o, rim)
        return badan(pen, sk, pose, dict(o, body="casual", material=CH.body_mat(o)), rim)

    def arm_(pen, sk, a, pose, o, rim): return arm(pen, sk, a, pose, o, rim) if G(o) else o_arm(pen, sk, a, pose, o, rim)

    o_prop = CH.draw_prop
    def prop(pen, name, H, ang, f, rim): return benda(pen, name, H, f, rim) if name in ("gelas_kertas", "ponsel", "keranjang", "cangkir") else o_prop(pen, name, H, ang, f, rim)
    CH.draw_prop = prop

    def legs(pen, sk, pose, o, rim):
        g = G(o); CH._sepatu = (g.get("sepatu", "sneaker"), CH.C(g.get("sol", "#ecebe6"))) if g else None
        L0 = CH.limb
        def pendek(pn, pts, *a, **k):            # ujung celana berhenti di atas sol
            q = tuple(pts[:-1]) + (CH._add(pts[-1], CH._unit(pts[-2], pts[-1]), -1.9),); return taper(pn, q, (6.5, 6.0, 5.3, 5.0, 4.7), a[0], a[1], k.get('mat')) if len(q) == 3 else L0(pn, q, *a, **k)
        if g: CH.limb = pendek
        try: return o_legs(pen, sk, pose, o, rim)
        finally: CH._sepatu = None; CH.limb = L0

    def shoe_(pen, foot, view, f, side, col, rim, boot=False):
        k = getattr(CH, "_sepatu", None)
        return shoe(pen, foot, view, f, side, col, rim, *k) if k else o_shoe(pen, foot, view, f, side, col, rim, boot)
    o_prop2 = CH.draw_prop

    def prop(pen, name, H, ang, facing, rim):
        f = facing
        if name == "rokok":
            a, b = (H[0] + f * 1.6, H[1] - 2.2), (H[0] + f * 5.6, H[1] - 3.3); pen.line([a, b], (236, 232, 222, 255), .78, caps=False); pen.line([a, CH._at(a, b, .28)], (206, 150, 84, 255), .80, caps=False); pen.circle(b, .50, fill=(255, 120, 40, 255)); pen.circle(b, .95, fill=(255, 110, 30, 70)); return
        if name == "korek":
            x, y = H[0] + f * .8, H[1] - 4.0; pen.poly([(x - .9, y), (x + .9, y), (x + .9, y + 3.6), (x - .9, y + 3.6)], fill=(176, 180, 190, 255), outline=(80, 82, 90, 255), width=.15, mat="metal"); pen.circle((x, y - 1.6), 3.0, fill=(255, 170, 60, 46)); pen.poly([(x - .55, y - .2), (x - .7, y - 1.4), (x, y - 3.4), (x + .65, y - 1.3), (x + .5, y - .2)], fill=(255, 190, 80, 255)); pen.poly([(x - .25, y - .2), (x, y - 1.7), (x + .28, y - .2)], fill=(255, 244, 206, 255)); return
        return o_prop2(pen, name, H, ang, facing, rim)
    CH.draw_prop = prop
    CH.draw_headwear, CH._eye_poly, CH.draw_front_details, CH.draw_body, CH.draw_arm, CH.draw_legs, CH.draw_shoe, CH._draw_character = headwear, eye, front, body, arm_, legs, shoe_, one
