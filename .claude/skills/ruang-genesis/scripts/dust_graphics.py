"""RUANG GENESIS — Kefanaan: benda & dunia yang hancur menjadi debu.
dissolve (benda muncul lalu runtuh), crumble (seluruh layar runtuh menampakkan foto lain), candle (lilin padam),
clock5 (jarum berputar beberapa jam lalu menjadi tanda tanya), grave (gundukan & nisan polos), hourglass_big."""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from common import clamp, color, ease_in_out, ease_out, font
from mograph import _alpha, ease_back, icon_image, vis

GOLD, GOLD_L = color("gold"), color("gold_light")
DK = (26, 20, 16)


@lru_cache(maxsize=24)
def art(name: str, S: int) -> Image.Image:
    q = S * 2
    im = Image.new("RGBA", (q, q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = max(3, q // 70)
    P = lambda *a: [(x * q, y * q) for x, y in a]
    B = lambda x0, y0, x1, y1: [x0 * q, y0 * q, x1 * q, y1 * q]
    g, gl, gd = GOLD + (255,), GOLD_L + (255,), (138, 98, 36, 255)
    if name == "coins":
        for cx, n in ((.24, 4), (.52, 8), (.79, 5)):
            for i in range(n):
                y = .86 - i * .083
                d.ellipse(B(cx - .135, y - .015, cx + .135, y + .085), fill=gd, outline=DK, width=lw)
                d.ellipse(B(cx - .135, y - .05, cx + .135, y + .05), fill=g, outline=DK, width=lw)
                d.ellipse(B(cx - .095, y - .033, cx + .095, y + .033), outline=gl, width=lw)
    elif name == "chair":                                             # kursi jabatan
        d.rounded_rectangle(B(.27, .05, .73, .62), radius=q * .1, fill=(58, 26, 24), outline=g, width=lw * 2)
        for x in (.4, .5, .6):
            for y in (.17, .3, .43):
                d.ellipse(B(x - .013, y - .013, x + .013, y + .013), fill=gl)
        for sx in (-1, 1):
            d.rounded_rectangle([min(q * (.5 + sx * .24), q * (.5 + sx * .33)), q * .42, max(q * (.5 + sx * .24), q * (.5 + sx * .33)), q * .68], radius=q * .03, fill=(80, 36, 32), outline=g, width=lw)
        d.rounded_rectangle(B(.24, .58, .76, .72), radius=q * .05, fill=(80, 36, 32), outline=g, width=lw * 2)
        d.rectangle(B(.48, .72, .52, .86), fill=gd)
        d.line(P((.26, .95), (.5, .85), (.74, .95)), fill=g, width=lw * 3)
    elif name == "phone":                                             # popularitas: hati & pengikut
        d.rounded_rectangle(B(.27, .03, .73, .97), radius=q * .07, fill=(20, 20, 26), outline=g, width=lw * 2)
        d.rounded_rectangle(B(.31, .1, .69, .88), radius=q * .02, fill=(48, 54, 74))
        d.ellipse(B(.43, .16, .57, .30), fill=(210, 204, 194))
        d.pieslice(B(.37, .30, .63, .56), 180, 360, fill=(210, 204, 194))
        h = icon_image("heart", int(q * .27))
        im.alpha_composite(h, (int(q * .365), int(q * .46)))
        d.text((q * .5, q * .8), "1M+", font=font("body", int(q * .11)), anchor="mm", fill=(255, 255, 255))
    elif name == "crown":
        d.polygon(P((.12, .74), (.07, .30), (.29, .5), (.5, .14), (.71, .5), (.93, .30), (.88, .74)), fill=g, outline=DK, width=lw)
        d.polygon(P((.5, .14), (.71, .5), (.93, .30), (.88, .74), (.5, .74)), fill=(188, 142, 52))
        d.rounded_rectangle(B(.11, .71, .89, .86), radius=q * .03, fill=gd, outline=DK, width=lw)
        for x, y in ((.07, .28), (.5, .12), (.93, .28)):
            d.ellipse(B(x - .05, y - .05, x + .05, y + .05), fill=gl, outline=DK, width=lw)
        for x in (.28, .5, .72):
            d.ellipse(B(x - .04, .745, x + .04, .825), fill=(170, 30, 34), outline=gl, width=lw)
    elif name == "trophy":
        for sx in (-1, 1):
            d.arc([q * (.5 + sx * .27 - .15), q * .14, q * (.5 + sx * .27 + .15), q * .44], 0, 360, fill=g, width=lw * 3)
        d.pieslice(B(.25, -.26, .75, .58), 0, 180, fill=g, outline=DK, width=lw)
        d.pieslice(B(.5, -.26, .75, .58), 0, 90, fill=(188, 142, 52))
        d.rectangle(B(.25, .1, .75, .17), fill=gl)
        d.rectangle(B(.465, .56, .535, .76), fill=gd)
        d.rounded_rectangle(B(.31, .75, .69, .92), radius=q * .02, fill=(52, 30, 22), outline=g, width=lw)
        d.text((q * .5, q * .33), "1", font=font("title", int(q * .25)), anchor="mm", fill=(80, 52, 14))
    elif name == "globe":
        d.ellipse(B(.08, .08, .92, .92), fill=(34, 84, 128), outline=gl, width=lw * 2)
        rng = np.random.default_rng(21)
        n = np.zeros((q, q), np.float32)
        for k, a in ((5, .55), (11, .28), (26, .12), (60, .05)):
            n += np.asarray(Image.fromarray((rng.random((k, k)) * 255).astype(np.uint8)).resize((q, q), Image.BICUBIC), np.float32) / 255 * a
        th = np.quantile(n, .60)
        rgba = np.zeros((q, q, 4), np.float32)
        hi = np.clip((n - th) / .16, 0, 1)[..., None]
        rgba[..., :3] = np.array([88, 132, 70]) * (1 - hi) + np.array([158, 140, 92]) * hi
        rgba[..., 3] = np.clip((n - th) / .012, 0, 1) * 255
        land = Image.fromarray(rgba.astype(np.uint8))
        cl = np.zeros((q, q), np.float32)
        for k, a in ((7, .5), (18, .3), (44, .2)):
            cl += np.asarray(Image.fromarray((rng.random((k * 2, k)) * 255).astype(np.uint8)).resize((q, q), Image.BICUBIC), np.float32) / 255 * a
        cw = np.full((q, q, 4), 245, np.uint8)
        cw[..., 3] = np.clip((cl - np.quantile(cl, .74)) / .16, 0, .8) * 255
        land.alpha_composite(Image.fromarray(cw))
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).ellipse(B(.095, .095, .905, .905), fill=255)
        im.paste(Image.alpha_composite(im, land), (0, 0), m)
        a = np.asarray(im).astype(np.float32).copy()
        y, x = np.mgrid[0:q, 0:q] / q
        a[..., :3] *= np.clip(1.32 - 1.15 * np.hypot(x - .34, y - .3), .25, 1.3)[..., None]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    elif name == "house":
        d.polygon(P((.5, .1), (.96, .46), (.04, .46)), fill=(138, 44, 38), outline=DK, width=lw)
        d.rectangle(B(.7, .14, .79, .34), fill=(112, 84, 66), outline=DK, width=lw)
        d.rectangle(B(.13, .45, .87, .92), fill=(236, 222, 194), outline=DK, width=lw)
        d.rectangle(B(.6, .45, .87, .92), fill=(208, 190, 160))
        d.rounded_rectangle(B(.41, .6, .59, .92), radius=q * .02, fill=(92, 54, 30), outline=g, width=lw)
        d.ellipse(B(.54, .75, .565, .775), fill=gl)
        for x in (.2, .66):
            d.rectangle(B(x, .56, x + .14, .73), fill=(255, 222, 130), outline=(92, 54, 30), width=lw * 2)
            d.line(P((x + .07, .56), (x + .07, .73)), fill=(92, 54, 30), width=lw)
    elif name == "car":
        d.polygon(P((.2, .5), (.32, .3), (.66, .3), (.82, .5)), fill=(120, 20, 26), outline=DK, width=lw)
        d.polygon(P((.26, .49), (.35, .34), (.48, .34), (.48, .49)), fill=(172, 206, 226))
        d.polygon(P((.52, .34), (.64, .34), (.75, .49), (.52, .49)), fill=(140, 180, 206))
        d.rounded_rectangle(B(.05, .47, .96, .7), radius=q * .07, fill=(168, 30, 34), outline=DK, width=lw)
        d.rectangle(B(.09, .6, .92, .63), fill=gl)
        d.ellipse(B(.87, .51, .95, .58), fill=(255, 240, 180))
        for x in (.26, .75):
            d.ellipse(B(x - .11, .58, x + .11, .80), fill=(20, 20, 22), outline=DK, width=lw)
            d.ellipse(B(x - .055, .635, x + .055, .745), fill=(190, 190, 198), outline=g, width=lw)
    elif name == "problem":                                           # awan masalah kusut
        for cx, cy, r in ((.3, .5, .2), (.5, .37, .25), (.71, .48, .21), (.5, .57, .22)):
            d.ellipse(B(cx - r, cy - r, cx + r, cy + r), fill=(52, 50, 60))
        rng = np.random.default_rng(4)
        th = np.linspace(0, 26, 170)
        d.line([(q * (.5 + .27 * math.sin(t * 1.31 + 1) * math.cos(t * .37)), q * (.47 + .19 * math.sin(t * 1.73))) for t in th], fill=(188, 180, 168), width=lw, joint="curve")
        d.polygon(P((.5, .66), (.4, .84), (.49, .83), (.43, .99), (.62, .78), (.52, .79), (.6, .66)), fill=gl, outline=DK)
    else:
        return icon_image(name, S)
    return im.resize((S, S), Image.LANCZOS)


@lru_cache(maxsize=40)
def _field(w: int, h: int, seed: int, mode: str) -> np.ndarray:
    """Waktu runtuh tiap piksel 0..1 (derau multi-skala + arah)."""
    rng = np.random.default_rng(seed)
    n = np.zeros((h, w), np.float32)
    for k, a in ((6, .5), (17, .3), (55, .2)):
        g = Image.fromarray((rng.random((max(2, k * h // w), k)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        n += np.asarray(g, np.float32) / 255 * a
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    dirn = (1 - x / w) * .75 + y / h * .25 if mode == "wind" else y / h * .8 + (1 - x / w) * .2
    f = dirn * .62 + n * .38
    return (f - f.min()) / (f.max() - f.min())


def _bits(d, xs, ys, cols, tb, u, dur, wpx, wind, a0=235, life=1.15, size=.0042):
    """Butir debu: lahir saat pikselnya runtuh, terbawa angin, mengecil, lenyap."""
    for i in range(len(xs)):
        age = (u - tb[i]) * dur
        if age <= 0 or age > life:
            continue
        k = age / life
        r1, r2 = (i * .618) % 1, (i * .381) % 1
        x = xs[i] + wind * wpx * (.05 * age + .26 * age * age) * (.5 + r1) + math.sin(age * 5 + i) * wpx * .006
        y = ys[i] - wpx * age * (.10 * r2 + .02) + wpx * .05 * age * age * r1
        r = wpx * size * (.5 + r2) * (1 - .6 * k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=cols[i] + (int(a0 * (1 - k) ** .8),))


def _crumble_sprite(img, spr, x0, y0, u, dur, W, seed):
    w, h = spr.size
    F = _field(w, h, seed, "wind")
    a = np.asarray(spr).copy()
    keep = np.clip((F - u * 1.04 + .02) / .03, 0, 1)
    edge = np.clip(1 - np.abs(F - u * 1.04) / .05, 0, 1)[..., None] * .8
    rgb = a[..., :3] * (1 - edge) + np.array(GOLD_L, np.float32) * edge
    al = a[..., 3].copy()
    b = np.dstack([rgb, al * keep]).astype(np.uint8)
    lay = Image.fromarray(b)
    img.alpha_composite(lay, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0), w, h))
    ys, xs = np.nonzero(al > 90)
    if not len(xs):
        return
    rng = np.random.default_rng(seed + 1)
    ii = rng.choice(len(xs), min(420, len(xs)), replace=False)
    cols = [tuple(int(.6 * c + .4 * g) for c, g in zip(a[ys[i], xs[i], :3], GOLD_L)) for i in ii]
    _bits(ImageDraw.Draw(img, "RGBA"), xs[ii] + x0, ys[ii] + y0, cols, F[ys[ii], xs[ii]] / 1.04, u, dur, W, 1.0)


def dissolve(img, ov, tl, W, H):
    """items: [{icon, x, y, size, at}] muncul satu per satu; seluruhnya runtuh mulai ov.fade selama ov.spread detik."""
    f0 = float(ov.get("fade", 99))
    dur = float(ov.get("spread", .9))
    for i, it in enumerate(ov.get("items") or []):
        t = tl + 2 if it.get("hold") else tl - float(it.get("at", .1))       # hold: lanjutan adegan sebelumnya
        if t <= 0:
            continue
        S = int(W * it.get("size", .3))
        pop = .5 + .5 * ease_back(clamp(t / .4))
        S1 = max(8, int(S * pop)) if t < .5 else S
        spr = art(it["icon"], S)
        if S1 != S:
            spr = spr.resize((S1, S1), Image.BILINEAR)
        x = W * it.get("x", .5) + W * it.get("drift", 0) * t
        y = H * it.get("y", .2) + math.sin(t * 1.9 + i) * H * .004
        x0, y0 = int(x - S1 / 2), int(y - S1 / 2)
        u = (tl - f0 - .1 * i) / dur
        if u <= 0:
            sh = Image.new("RGBA", spr.size, (0, 0, 0, 0))
            sh.putalpha(spr.split()[3].filter(ImageFilter.GaussianBlur(S * .03)).point(lambda v: int(v * .5 * clamp(t / .2))))
            for s, off in ((sh, int(S * .03)), (_alpha(spr, clamp(t / .15)), 0)):
                xx, yy = x0, y0 + off
                if xx < W and xx + S1 > 0:
                    img.alpha_composite(s, (max(0, xx), max(0, yy)), (max(0, -xx), max(0, -yy), S1, S1))
        elif u < 1 + 1.3 / dur and 0 <= x0 and x0 + S1 <= W:
            _crumble_sprite(img, spr, x0, y0, u, dur, W, 11 + i)


def crumble(img, ov, tl, W, H, project_dir=None):
    """Seluruh layar runtuh menjadi debu (dari atas) dan menampakkan foto lain."""
    from story_graphics import photo
    u = (tl - float(ov.get("at", 1.0))) / float(ov.get("spread", 1.4))
    if u <= 0:
        return
    dst = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    photo(dst, ov, tl, W, H, project_dir)
    dur = float(ov.get("spread", 1.4))
    if u < 1.05:
        w, h = W // 2, H // 2
        F = _field(w, h, 5, "down")
        m = Image.fromarray((np.clip((F - u * 1.05 + .03) / .03, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        e = Image.fromarray((np.clip(1 - np.abs(F - u * 1.05) / .035, 0, 1) * 200).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        src = img.copy()
        src.paste(Image.new("RGBA", (W, H), GOLD_L + (255,)), (0, 0), e)
        dst.paste(src, (0, 0), m)
    if u < 1 + 1.2 / dur:
        rng = np.random.default_rng(9)
        n = 1500
        xs, ys = rng.random(n) * W, rng.random(n) * H
        F = _field(W // 2, H // 2, 5, "down")
        tb = F[np.minimum(ys / 2, H // 2 - 1).astype(int), np.minimum(xs / 2, W // 2 - 1).astype(int)] / 1.05
        px = np.asarray(img)[np.minimum(ys, H - 1).astype(int), np.minimum(xs, W - 1).astype(int), :3]
        cols = [tuple(int(.55 * c + .45 * g) for c, g in zip(p, (214, 184, 128))) for p in px]
        _bits(ImageDraw.Draw(dst, "RGBA"), xs, ys, cols, tb, u, dur, W, 1.0, 225, 1.2, .0048)
    img.paste(dst, (0, 0))


@lru_cache(maxsize=2)
def _pool(W, H):
    y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    r = np.hypot((x - W / 8) / (W / 4), (y - H * .1) / (W / 4))
    g = np.exp(-(r * 1.75) ** 2)
    g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    return g[..., None]


def candle(img, ov, tl, W, H):
    """Lilin di ruang gelap; nyala mengecil lalu PADAM tepat pada kata kunci (ov.fade), menyisakan asap."""
    t0 = float(ov.get("fade", 99))
    out = tl - t0
    lit = 1.0 if out < 0 else max(0., 1 - out / .16)
    warn = clamp(1 - (t0 - tl) / 1.5) if out < 0 else 1                       # makin gelisah menjelang padam
    fl = 1 + (.05 + .13 * warn) * math.sin(tl * 13) * math.sin(tl * 7.3 + 1) + .04 * math.sin(tl * 23)
    amb = .10 + .90 * lit * fl * (1 - .18 * warn)
    base = _pool(W, H) * np.array([150, 88, 36], np.float32) * amb + np.array([9, 9, 13], np.float32)
    fr = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    cx, top, bot, w = W * .5, H * .47, H * .70, W * .075
    ty = np.linspace(0, 1, 60)
    d = ImageDraw.Draw(fr)
    d.ellipse([cx - W * .2, bot - W * .03, cx + W * .2, bot + W * .055], fill=tuple(int(c * (.25 + .75 * amb)) for c in (112, 78, 32)))
    d.ellipse([cx - W * .165, bot - W * .025, cx + W * .165, bot + W * .035], fill=tuple(int(c * (.25 + .75 * amb)) for c in (70, 46, 20)))
    for i in range(int(top), int(bot)):
        v = (i - top) / (bot - top)
        k = (.16 + amb * (1.0 - .62 * v))
        for sx, ex, m in ((-w, -w * .4, .8), (-w * .4, w * .3, 1.0), (w * .3, w, .7)):
            d.line([(cx + sx, i), (cx + ex, i)], fill=tuple(int(min(255, c * k * m)) for c in (244, 222, 184)))
    fr.paste(fr.filter(ImageFilter.GaussianBlur(W * .006)).crop((int(cx - w * .85), int(top), int(cx + w * .85), int(bot - W * .02))), (int(cx - w * .85), int(top)))
    d = ImageDraw.Draw(fr)
    d.ellipse([cx - w, top - W * .02, cx + w, top + W * .02], fill=tuple(int(min(255, c * (.2 + amb))) for c in (250, 226, 180)))
    d.rounded_rectangle([cx + w * .45, top, cx + w * .8, top + H * .05], radius=W * .015, fill=tuple(int(min(255, c * (.18 + amb * .85))) for c in (248, 228, 192)))
    wy = top - W * .055
    d.line([(cx, top + W * .004), (cx + W * .004, wy)], fill=(30, 22, 18), width=max(3, W // 150))
    if lit > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        sway = (.012 + .03 * warn) * W * math.sin(tl * 5.1) * math.sin(tl * 2.3)
        for s, col in ((1.0, (255, 140, 36, 235)), (.72, (255, 206, 96, 255)), (.42, (255, 248, 220, 255))):
            hh, ww = W * .25 * s * lit * fl * (1 - .25 * warn), W * .046 * s
            pts = []
            for a in np.linspace(0, math.pi * 2, 40):
                v = (1 - math.cos(a)) / 2                                    # 0 dasar .. 1 ujung
                pts.append((cx + math.sin(a) * ww * (1 - v) ** .55 * 1.35 + sway * v * v, wy + W * .02 - hh * v))
            dl.polygon(pts, fill=col)
        glow = lay.filter(ImageFilter.GaussianBlur(W * .035))
        fr.alpha_composite(glow)
        fr.alpha_composite(glow)
        fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(W * .004)))
    if out > 0:
        e = max(0, 1 - out / 1.3)
        d.ellipse([cx - W * .008, wy - W * .008, cx + W * .012, wy + W * .012], fill=(255, int(70 + 70 * e), 30, int(255 * e)))
        sm = Image.new("L", (W // 2, H // 2), 0)
        ds = ImageDraw.Draw(sm)
        for i in range(70):
            v = i / 70
            age = out - v * 1.1
            if age <= 0:
                continue
            yy = wy - age * H * .17
            xx = cx + math.sin(age * 3.4 + 1) * W * .055 * age + math.sin(age * 7) * W * .012
            r = W * (.006 + .02 * age)
            ds.ellipse([(xx - r) / 2, (yy - r) / 2, (xx + r) / 2, (yy + r) / 2], fill=int(130 * math.exp(-age * .9)))
        sm = sm.filter(ImageFilter.GaussianBlur(W * .006)).resize((W, H), Image.BILINEAR)
        s = Image.new("RGBA", (W, H), (196, 196, 206, 0))
        s.putalpha(sm)
        fr.alpha_composite(s)
    img.paste(fr, (0, 0))


def clock5(img, ov, tl, W, H):
    """Jam dinding: jarum melaju lima jam, lalu angka lenyap dan tersisa tanda tanya (ov.fade)."""
    k = vis(ov, tl, .3)
    if k <= 0:
        return
    t = tl - float(ov.get("at", .1))
    q = float(ov.get("fade", 99))
    R = W * float(ov.get("scale", .33))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx, cy = W / 2, H * float(ov.get("y", .36))
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).ellipse([cx - R * 1.06, cy - R * .98, cx + R * 1.06, cy + R * 1.14], fill=170)
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s.putalpha(sh.filter(ImageFilter.GaussianBlur(W * .02)).point(lambda v: int(v * k)))
    img.alpha_composite(s)
    d.ellipse([cx - R * 1.06, cy - R * 1.06, cx + R * 1.06, cy + R * 1.06], fill=GOLD)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(24, 21, 24), outline=(110, 80, 30), width=max(2, W // 200))
    g = clamp((tl - q) / .3)
    f = font("title", int(R * .24))
    for i in range(1, 13):
        a = math.radians(i * 30 - 90)
        fall = g * R * .5 * (1 + .5 * math.sin(i))
        d.text((cx + math.cos(a) * R * .8, cy + math.sin(a) * R * .8 + fall), str(i), font=f, anchor="mm", fill=GOLD_L + (int(255 * (1 - g)),))
    hrs = 7 + 5 * ease_in_out(clamp((t - .1) / max(.5, q - float(ov.get("at", .1)) - .25)))
    if g < 1:
        for ang, L, wd in ((hrs * 30, .48, .055), (hrs * 360, .72, .034)):
            a = math.radians(ang - 90)
            d.line([(cx - math.cos(a) * R * .1, cy - math.sin(a) * R * .1), (cx + math.cos(a) * R * L, cy + math.sin(a) * R * L)], fill=(246, 240, 226, int(255 * (1 - g))), width=int(R * wd))
        d.ellipse([cx - R * .05, cy - R * .05, cx + R * .05, cy + R * .05], fill=GOLD_L + (int(255 * (1 - g)),))
    if g > 0:
        z = ease_back(clamp((tl - q) / .4))
        d.text((cx, cy), "?", font=font("title", max(8, int(R * 1.25 * z))), anchor="mm", fill=GOLD_L + (int(255 * g),))
    img.alpha_composite(_alpha(lay, k))


@lru_cache(maxsize=2)
def _grave(S):
    q = S * 2
    im = Image.new("RGBA", (q, q // 2), (0, 0, 0, 0))
    h = q // 2
    m = Image.new("L", (q, h), 0)
    pts = [(q * .06, h * .93)] + [(q * (.06 + .88 * i / 30), h * (.93 - .36 * math.sin(math.pi * i / 30) ** .55)) for i in range(31)] + [(q * .94, h * .93)]
    ImageDraw.Draw(m).polygon(pts, fill=255)
    rng = np.random.default_rng(3)
    tex = np.zeros((h, q), np.float32)
    for k, a in ((14, .4), (60, .35), (200, .25)):
        tex += np.asarray(Image.fromarray((rng.random((k // 2, k)) * 255).astype(np.uint8)).resize((q, h), Image.BICUBIC), np.float32) / 255 * a
    yy = np.linspace(1.5, .35, h)[:, None]
    base = np.array([86, 80, 84], np.float32) * ((.35 + .95 * tex) * yy)[..., None]
    soil = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    soil.putalpha(m.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(im)
    for x, hh in ((.2, .74), (.8, .58)):                              # dua nisan polos tanpa tulisan
        x0, x1, y0 = q * (x - .05), q * (x + .05), h * (.82 - hh)
        d.rounded_rectangle([x0, y0, x1, h * .86], radius=q * .045, fill=(128, 130, 140, 255), outline=(52, 54, 62, 255), width=4)
        d.rounded_rectangle([x0 + q * .06, y0 + q * .02, x1 - 6, h * .86], radius=q * .02, fill=(84, 86, 96, 255))
    im.alpha_composite(soil)
    hx, hy = q * .5, h * .545                                        # fedora pemiliknya tertinggal di atas pusara
    d.ellipse([hx - q * .125, hy - h * .035, hx + q * .125, hy + h * .055], fill=(24, 20, 24, 255), outline=(150, 34, 38, 255), width=4)
    d.polygon([(hx - q * .075, hy + h * .01), (hx - q * .066, hy - h * .15), (hx - q * .03, hy - h * .185), (hx, hy - h * .155), (hx + q * .03, hy - h * .185),
               (hx + q * .066, hy - h * .15), (hx + q * .075, hy + h * .01)], fill=(34, 29, 34, 255), outline=(150, 34, 38, 255), width=4)
    d.polygon([(hx - q * .074, hy + h * .012), (hx - q * .071, hy - h * .04), (hx + q * .071, hy - h * .04), (hx + q * .074, hy + h * .012)], fill=(142, 24, 30, 255))
    return im.resize((S, S // 2), Image.LANCZOS)


def grave(img, ov, tl, W, H):
    k = vis(ov, tl, .35)
    if k <= 0:
        return
    z = 1 + .05 * tl
    S = int(W * .82 * z)
    g = _alpha(_grave(int(W * .82)).resize((S, S // 2), Image.BICUBIC), k)
    x, y = int(W / 2 - S / 2), int(H * .60 - S * .3)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([x + S * .02, y + S * .40, x + S * .98, y + S * .53], fill=int(190 * k))
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(W * .02)))
    img.alpha_composite(sh)
    img.alpha_composite(g, (max(0, x), y), (max(0, -x), 0, S, S // 2))


@lru_cache(maxsize=1)
def _stars():
    rng = np.random.default_rng(12)
    n = 340
    return rng.random(n) ** .8 * 1.25 + .03, rng.random(n) * math.tau, rng.random(n), rng.random(n)


def startrails(img, ov, tl, W, H):
    """Jejak bintang memanjang mengitari satu titik: waktu berlalu, langit tetap berputar pada porosnya."""
    t = tl - float(ov.get("at", 0))
    if t <= 0:
        return
    k = clamp(t / .8)
    cx, cy, hor = W * .5, H * float(ov.get("y", .3)), H * float(ov.get("horizon", .62))
    r, a0, b, c = _stars()
    L = 6 + 74 * ease_in_out(clamp(t / float(ov.get("grow", 4.5))))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(len(r)):
        R = r[i] * W * .8
        e = math.degrees(a0[i]) + t * 4
        col = (255, 236, 200) if c[i] > .6 else (206, 220, 255)
        d.arc([cx - R, cy - R, cx + R, cy + R], e - L, e, fill=col + (int(k * (95 + 160 * b[i])),), width=max(1, int(W * (.0018 + .0030 * b[i]))))
    m = np.ones((H, 1), np.float32)
    y = np.arange(H)[:, None]
    m = np.clip((hor - y) / (H * .1), 0, 1)
    al = np.asarray(lay.split()[3], np.float32) * m
    lay.putalpha(Image.fromarray(al.astype(np.uint8)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(W * .004)))
    img.alpha_composite(lay)


def sunfade(img, ov, tl, W, H):
    """Berkas matahari hidup lalu meredup menjelang akhir (ov.fade): siang terakhir seseorang."""
    x, y = W * float(ov.get("x", .5)), H * float(ov.get("y", .3))
    q = clamp((tl - float(ov.get("fade", 99))) / .7)
    from story_graphics import _rays
    S = int(W * (1.5 + .06 * math.sin(tl * 2)))
    R = _alpha(_rays(int(W * .6)).rotate(tl * 9, resample=Image.BILINEAR).resize((S, S), Image.BILINEAR), clamp(tl / .5) * (1 - q) * .55)
    x0, y0 = int(x - S / 2), int(y - S / 2)
    cx0, cy0 = max(0, -x0), max(0, -y0)
    img.alpha_composite(R.crop((cx0, cy0, min(S, W - x0), min(S, H - y0))), (max(0, x0), max(0, y0)))
    if q > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (8, 8, 20, int(205 * ease_in_out(q)))))


def birds(img, ov, tl, W, H):
    """Sekawanan burung terbang pulang melintasi langit (kepak sayap, jarak berbeda-beda)."""
    n = int(ov.get("count", 9))
    q = 2
    lay = Image.new("RGBA", (W * q // 2, H * q // 2), (0, 0, 0, 0))
    w, h = lay.size
    d = ImageDraw.Draw(lay)
    for i in range(n):
        side = (i + 1) // 2 * (1 if i % 2 else -1)
        s = w * (.030 - .0011 * abs(side)) * (1 + .12 * math.sin(i * 2.4))
        x = w * (-.12 + .23 * tl) - abs(side) * w * .052 + math.sin(tl * .8 + i) * w * .006
        y = h * (float(ov.get("y", .24)) - .018 * tl) + side * h * .014 + math.sin(tl * 1.7 + i * 1.3) * h * .003
        f = math.sin(tl * (8.5 + .7 * math.sin(i)) + i * 1.9)
        for sx in (-1, 1):
            e, tp = (x + sx * s * .45, y - s * (.10 + .34 * f)), (x + sx * s, y - s * (.02 + .52 * f) + s * .1)
            d.line([(x, y), e, tp], fill=(38, 28, 26, 235), width=max(2, int(s * .13)), joint="curve")
        d.ellipse([x - s * .11, y - s * .07, x + s * .2, y + s * .1], fill=(38, 28, 26, 240))
    img.alpha_composite(lay.resize((W, H), Image.LANCZOS) if lay.size != (W, H) else lay)


DUST = {"dissolve": dissolve, "candle": candle, "clock5": clock5, "grave": grave, "startrails": startrails, "sunfade": sunfade, "birds": birds}
