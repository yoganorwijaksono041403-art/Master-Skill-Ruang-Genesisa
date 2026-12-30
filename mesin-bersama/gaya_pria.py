"""RUANG GENESIS — Gaya Pria: rambut & topi (render helai 3D), kacamata, dan busana modern untuk TEMAN-TEMAN Genesis.

Hanya aktif untuk karakter yang punya kunci `gaya` di outfit. Karakter tanpa `gaya` (termasuk GENESIS) memakai
jalur gambar lama tanpa perubahan satu piksel pun (dibuktikan tests: test_gaya_pria.py).

outfit.gaya:
  rambut: two_block|quiff|comma|slick_back|undercut|messy   topi: true (topi dipakai terbalik)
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


@lru_cache(maxsize=64)
def _sprite(nama, px):
    im = Image.open(RAMBUT / f"{nama}.png").convert("RGBA"); a = np.asarray(im, np.float32).copy(); a[..., :3] *= a[..., 3:] / 255      # skala dengan alpha premultiplied
    ch = [Image.fromarray(a[..., k]).resize((px, px), Image.LANCZOS) for k in range(4)]; b = np.stack([np.asarray(c) for c in ch], -1); al = np.clip(b[..., 3:], 0, 255); b[..., :3] = np.where(al > .5, b[..., :3] * 255 / np.maximum(al, .5), 0)
    return Image.fromarray(np.dstack([np.clip(b[..., :3], 0, 255), al]).astype(np.uint8), "RGBA")


def draw_hair(pen, hc, g, pose):
    sd = 180 if pose.view == "back" else int(YAW.get(pose.view, 0)) * pose.facing
    n = f"{g['rambut']}{'_topi' if g.get('topi') else ''}_{sd}"; px = max(8, int(round(3.6 * R * pen.s))); im = _sprite(n, px); x, y = pen.P(hc); x, y = int(round(x - px / 2)), int(round(y - px / 2))
    pen.img.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def draw_ear(pen, hc, g, pose):
    if not g.get("anting") or pose.view == "back": return
    v = _view(pose) @ sph(-80, -16)
    if v[2] > -.05:
        c = (hc[0] + v[0] * R * 1.0, hc[1] - v[1] * R); pen.circle(c, .75, fill=(214, 218, 226, 255), outline=(110, 112, 120, 255), width=.15); pen.circle((c[0] - .2, c[1] - .25), .24, fill=(255, 255, 255, 255))


def draw_glasses(pen, hc, g, pose):
    k = g.get("kacamata")
    if not k or pose.view == "back": return
    f = pose.facing; fr = CH.C(k.get("warna", "#c8ccd4")); x = hc[0] + pose.look * 2.0 + (f * 2.4 if pose.view == "three_quarter" else f * 4.2 if pose.view == "side" else 0); y = hc[1] + 1.4 + pose.look_y
    sides = [(-1, .80 if f > 0 else 1), (1, 1 if f > 0 else .80)] if pose.view == "three_quarter" else [(f, .85)] if pose.view == "side" else [(-1, 1), (1, 1)]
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
        if pose.view == "front" or sd == -f: pen.line([(c + sd * w, y - h * .45), (hc[0] + sd * math.sqrt(R * R - 1.2), y - 1.6)], fr, .5, caps=False)
    if pose.view != "side":
        a = x - 5.2 * sides[0][1] + 4.35 * sides[0][1]; b = x + 5.2 * sides[1][1] - 4.35 * sides[1][1]; pen.line([(a, y - .9), ((a + b) / 2, y - 1.5), (b, y - .9)], fr, .55, caps=False)
    else: pen.line([(x + f * 5.2 * .85 - f * 3.7, y - 1.4), (hc[0] - f * R * .35, y - 1.9)], fr, .5, caps=False)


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
        c = CH.C(chain); q = arc(3.7, 7.2, 1.3); pen.line(q, CH.shade(c, .5), .6, caps=False); pen.line(q, c, .34, caps=False)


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
            pen.fold([B(s_ * 7.0, -T + 6.5), B(s_ * 3.2, -T + 10.5)], .75, 80); pen.fold([B(s_ * 6.6, -3), B(s_ * 1.5, -7.5)], .8, 70); pen.fold([B(s_ * 6.4, 1), B(s_ * 2.0, -2.0)], .7, 70); pen.gleam([B(s_ * 5.6, -T + 9), B(s_ * 3.0, -T + 11.4)], .5, 36)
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
            c = CH.C(g["kalung"]); q = [(nc[0] + sh + 2.7 * math.cos(math.pi * k / 14), nc[1] + 1.2 + 4.6 * math.sin(math.pi * k / 14)) for k in range(15)]; pen.line(q, CH.shade(c, .5), .55, caps=False); pen.line(q, c, .32, caps=False)
        pl = [v, B(S, -8), B(S * .9, 3.0)]; pen.fold([CH._add(p, (.9, 0)) for p in pl], .7, 130); pen.line(pl, CH.shade(main, 1.30), 1.5, caps=False, mat=o.get("material")); pen.line([CH._add(p, (.78, 0)) for p in pl], CH.shade(main, .45), .16, caps=False)
        for i in range(5): c = B(S * .95, -T + 11.2 + i * 3.5); pen.circle(c, .36, fill=(150, 152, 160, 255), outline=(40, 40, 46, 255), width=.1)
        for s_ in (-1, 1):
            cl = [(nc[0] + s_ * 2.6 + sh, nc[1] - .3), (nc[0] + s_ * 5.3 * kx ** .4 + sh * .6, nc[1] + .2), (nc[0] + s_ * 6.2 * kx ** .4 + sh * .8, nc[1] + 6.2), (nc[0] + s_ * 1.5 + sh, nc[1] + 6.4 + .6)]
            pen.fold([cl[2], cl[3]], 1.1, 150); pen.poly(cl, fill=CH.shade(main, 1.42), outline=CH.shade(main, 2.3), width=.16, mat=o.get("material"))
            pen.fold([B(s_ * 7.0, -T + 7), B(s_ * 2.6 + S, -T + 12.5)], .7, 90); pen.fold([B(s_ * 6.6, -4), B(s_ * 1.8 + S, -8)], .7, 80); pen.gleam([B(s_ * 5.8, -T + 8.6), B(s_ * 3.4, -T + 11.4)], .6, 60); pen.gleam([B(s_ * 5.8, -5), B(s_ * 3.0, -7.4)], .5, 48)
        if pose.view != "side": pk = [B(3.0 + S * .6, -T + 9.4), B(6.4, -T + 9.4), B(6.4, -T + 13.6), B(4.7 + S * .3, -T + 14.6), B(3.0 + S * .6, -T + 13.6)]; pen.poly(pk, fill=CH.shade(main, 1.14), outline=CH.shade(main, 1.9), width=.13, mat=o.get("material"))
        pen.line([B(-6.9, 2.0), B(-3, 2.8), B(0, 2.9), B(3, 2.8), B(6.9, 2.0)], hi, .16, caps=False)
    pen.fx.flush(.42)


def arm(pen, sk, a, pose, o, rim):
    g = G(o); at = g["atasan"]; main = CH.C(o["color"]); sh, el, hd = sk[a]; w = CH.ARM_W; mat = CH.body_mat(o); inkskin = (13, 13, 16, 255)
    short, roll = at == "kaos", at == "kemeja"
    if short or roll:
        CH.limb(pen, sk[a], inkskin, rim, w * .80, mat="skin")
        if short:
            e = CH._at(sh, el, .72); u = CH._unit(sh, el); p = (-u[1], u[0]); W0, W1 = w * .62, w * .72
            q = [CH._add(sh, p, W0), CH._add(e, p, W1), CH._add(e, p, -W1), CH._add(sh, p, -W0)]
            pen.circle(sh, W0 + .5, fill=rim); pen.poly(q, fill=main, outline=rim, width=.4, mat=mat); pen.circle(sh, W0, fill=main, mat=mat); pen.poly(q, fill=main, mat=mat)
            pen.line([CH._add(CH._at(sh, el, .64), p, W1 * .95), CH._add(CH._at(sh, el, .64), p, -W1 * .95)], CH.shade(main, .7), .16, caps=False); pen.fold([CH._add(CH._at(sh, el, .2), p, W0 * .8), CH._add(CH._at(sh, el, .5), p, -W1 * .3)], .6, 85)
            pen.fold([CH._add(e, p, W1), CH._add(e, p, -W1)], .5, 120)
        else:
            c = CH._at(el, hd, .34); CH.limb(pen, (sh, el, c), main, rim, w, mat=mat); CH.band(pen, el, hd, .16, .40, w + .9, CH.shade(main, 1.35), mat=mat); pen.fold([el, CH._at(el, hd, .18)], .6, 90)
            u1, u2 = CH._unit(sh, el), CH._unit(el, hd); p1 = (-u1[1], u1[0]); pen.fold([CH._add(CH._at(sh, el, .55), p1, -w * .4), CH._add(CH._at(sh, el, .75), p1, w * .3)], .5, 100); pen.gleam([CH._add(CH._at(sh, el, .2), p1, -w * .15), CH._add(CH._at(sh, el, .8), p1, -w * .2)], .6, 46)
    else:
        CH.limb(pen, sk[a], main, rim, w + .5, mat=mat); u1, u2 = CH._unit(sh, el), CH._unit(el, hd); p1, p2 = (-u1[1], u1[0]), (-u2[1], u2[0])
        for t, k in ((.5, 1), (.8, -1)): pen.fold([CH._add(CH._at(sh, el, t), p1, -w * .45 * k), CH._add(CH._at(sh, el, t + .16), p1, w * .3 * k)], .55, 95)
        for t, k in ((.12, 1), (.38, -1)): pen.fold([CH._add(CH._at(el, hd, t), p2, -w * .45 * k), CH._add(CH._at(el, hd, t + .13), p2, w * .35 * k)], .5, 95)
        CH.band(pen, el, hd, .60, .76, w * .98, CH.shade(main, 1.2 if at == "denim" else .95), mat=mat)
        if at == "denim":
            st = CH.C(g.get("jahitan", "#a08a68")); _stitch(pen, [CH._add(CH._at(el, hd, .62), p2, w * .45), CH._add(CH._at(el, hd, .62), p2, -w * .45)], st, .13); _stitch(pen, [CH._add(sh, p1, w * .1), CH._add(el, p1, w * .1), CH._at(el, hd, .58)], st, .12); pen.circle(CH._add(CH._at(el, hd, .69), p2, w * .22), .34, fill=(176, 172, 164, 255))
        else:
            for i in range(6): x = (-.42 + .84 * i / 5) * w; pen.line([CH._add(CH._at(el, hd, .61), p2, x), CH._add(CH._at(el, hd, .75), p2, x)], CH.shade(main, .62), .12, caps=False)
    pen.fx.flush(.4)
    if g.get("jam") and a == "armL":
        c = CH.C(g["jam"]); CH.band(pen, el, hd, .60, .69, w * .86, c, mat="metal" if sum(c[:3]) > 300 else "leather"); m = CH._at(el, hd, .645); pen.circle(m, 1.35, fill=(205, 208, 216, 255), outline=(80, 82, 90, 255), width=.2); pen.circle(m, .95, fill=(16, 20, 30, 255)); pen.line([m, CH._add(m, (.45, -.5))], (240, 240, 245, 255), .15, caps=False)
    if g.get("gelang") and a == "armR": CH.band(pen, el, hd, .64, .69, w * .84, CH.C(g["gelang"]), mat="leather")
    pen.circle(hd, CH.HAND_R, (12, 12, 15, 255), outline=rim, width=.35, mat="skin")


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
        return o_body(pen, sk, pose, dict(o, body="casual", material=CH.body_mat(o)), rim)

    def arm_(pen, sk, a, pose, o, rim): return arm(pen, sk, a, pose, o, rim) if G(o) else o_arm(pen, sk, a, pose, o, rim)

    def legs(pen, sk, pose, o, rim):
        g = G(o); CH._sepatu = (g.get("sepatu", "sneaker"), CH.C(g.get("sol", "#ecebe6"))) if g else None
        L0 = CH.limb
        def pendek(pn, pts, *a, **k):            # ujung celana berhenti di atas sol
            u = CH._unit(pts[-2], pts[-1]); return L0(pn, tuple(pts[:-1]) + (CH._add(pts[-1], u, -2.3),), *a, **k)
        if g: CH.limb = pendek
        try: return o_legs(pen, sk, pose, o, rim)
        finally: CH._sepatu = None; CH.limb = L0

    def shoe_(pen, foot, view, f, side, col, rim, boot=False):
        k = getattr(CH, "_sepatu", None)
        return shoe(pen, foot, view, f, side, col, rim, *k) if k else o_shoe(pen, foot, view, f, side, col, rim, boot)
    o_prop = CH.draw_prop

    def prop(pen, name, H, ang, facing, rim):
        f = facing
        if name == "rokok":
            a, b = (H[0] + f * 1.6, H[1] - 2.2), (H[0] + f * 5.6, H[1] - 3.3); pen.line([a, b], (236, 232, 222, 255), .78, caps=False); pen.line([a, CH._at(a, b, .28)], (206, 150, 84, 255), .80, caps=False); pen.circle(b, .50, fill=(255, 120, 40, 255)); pen.circle(b, .95, fill=(255, 110, 30, 70)); return
        if name == "korek":
            x, y = H[0] + f * .8, H[1] - 4.0; pen.poly([(x - .9, y), (x + .9, y), (x + .9, y + 3.6), (x - .9, y + 3.6)], fill=(176, 180, 190, 255), outline=(80, 82, 90, 255), width=.15, mat="metal"); pen.circle((x, y - 1.6), 3.0, fill=(255, 170, 60, 46)); pen.poly([(x - .55, y - .2), (x - .7, y - 1.4), (x, y - 3.4), (x + .65, y - 1.3), (x + .5, y - .2)], fill=(255, 190, 80, 255)); pen.poly([(x - .25, y - .2), (x, y - 1.7), (x + .28, y - .2)], fill=(255, 244, 206, 255)); return
        return o_prop(pen, name, H, ang, facing, rim)
    CH.draw_prop = prop
    CH.draw_headwear, CH._eye_poly, CH.draw_front_details, CH.draw_body, CH.draw_arm, CH.draw_legs, CH.draw_shoe, CH._draw_character = headwear, eye, front, body, arm_, legs, shoe_, one
