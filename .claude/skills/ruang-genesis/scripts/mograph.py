"""RUANG GENESIS — Motion graphics tersinkron narasi (dipakai overlays.py).

Tipe baru (schemas/shot.schema.json -> overlay):
  chapter : nomor bab besar + judul, garis emas tergambar        {number, text, at|at_word, until?}
  kinetic : tipografi kinetik — kata muncul TEPAT saat diucapkan   {text, emphasis[], position?}
  icon    : ikon vektor animasi (pop, denyut, retak, berputar)     {icon, label?, position?, scale?}
  icons   : deret ikon, tiap ikon muncul di kata masing-masing     {items:[{icon, label, at_word}]}
  chat    : kartu chat ponsel, gelembung muncul bergantian         {contact, messages:[{text, from, at_word}]}
  versus  : timbangan dua sisi, miring ke sisi yang lebih berat    {left, right, heavier}
  swap    : dua label bertukar posisi (mis. PELAKU <-> KORBAN)     {left, right, swap_word}
Semua waktu (at/at_word/until) diselesaikan render_video.resolve_sync sebelum render.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from common import clamp, color, ease_in_out, ease_out, font

GOLD, GOLD_L, WHITE, BLACK, RED = color("gold"), color("gold_light"), color("white"), color("black"), color("accent_red")
GREY = (150, 146, 138)


def ease_back(t, s=1.70158):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def vis(ov, tl, fade_in=0.35, fade_out=0.3, default_at=0.15):
    at = float(ov.get("at", default_at))
    k = ease_in_out(clamp((tl - at) / fade_in))
    if ov.get("until") is not None:
        k *= 1 - ease_in_out(clamp((tl - float(ov["until"]) + fade_out) / fade_out))
    return k


def y_for(pos, H, default="upper"):
    return {"top": 0.09, "upper": 0.15, "center": 0.34, "lower": 0.52}.get(pos or default, 0.15) * H


def _alpha(img, k):
    if k >= 0.999:
        return img
    a = img.split()[3].point(lambda v: int(v * k))
    out = img.copy()
    out.putalpha(a)
    return out


def _band(img, y0, y1, k, strength=150):
    """Gradien gelap di belakang teks: tepi halus; di area atas layar menyambung dari tepi atas (bukan pita)."""
    W, H = img.size
    y0, y1 = max(0, int(y0)), min(H, int(y1))
    top = y0 < H * 0.14
    y1 = min(H, int(y1 + (H * 0.05 if top else 0)))
    if top:
        y0 = 0
    h = y1 - y0
    if h <= 2 or k <= 0:
        return
    u = np.linspace(0, 1, h)
    a = (1 - np.clip((u - 0.45) / 0.55, 0, 1)) if top else np.clip(np.minimum(u, 1 - u) / 0.35, 0, 1)
    a = a * a * (3 - 2 * a) * strength * k
    lay = Image.fromarray(np.repeat(a.astype(np.uint8)[:, None], W, 1), "L")
    band = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    band.putalpha(lay)
    img.alpha_composite(band, (0, y0))


# ============================================================== ikon vektor
def _heart_pts(cx, cy, r, n=90):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * r / 17, cy - y * r / 17))
    return pts


@lru_cache(maxsize=256)
def icon_image(name: str, size: int, phase: int = 100) -> Image.Image:
    """Ikon RGBA ukuran size. phase 0..100 = progres animasi internal (retak, terbuka, dll.)."""
    S = size * 2                                            # supersampling
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r, lw = S / 2, S * 0.4, max(4, S // 26)
    p = phase / 100.0
    gold, red, white = GOLD + (255,), RED + (255,), WHITE + (255,)
    dark = (18, 16, 18, 235)
    if name in ("heart", "heart_broken"):
        pts = _heart_pts(c, c * 1.02, r)
        if name == "heart":
            d.polygon(pts, fill=red, outline=gold, width=lw)
        else:
            gap = p * S * 0.09
            zig = [(c + 0.00 * S, c - r * 0.55), (c - 0.05 * S, c - r * 0.2), (c + 0.05 * S, c + r * 0.05),
                   (c - 0.04 * S, c + r * 0.35), (c, c + r * 0.85)]
            for side in (-1, 1):
                half = Image.new("RGBA", (S, S), (0, 0, 0, 0))
                hd = ImageDraw.Draw(half)
                hd.polygon(pts, fill=red, outline=gold, width=lw)
                mask = Image.new("L", (S, S), 0)
                md = ImageDraw.Draw(mask)
                poly = ([(0, 0)] + [(x, y) for x, y in zig] + [(0, S)]) if side < 0 else \
                       ([(S, 0)] + [(x, y) for x, y in zig] + [(S, S)])
                md.polygon(poly, fill=255)
                half.putalpha(Image.composite(half.split()[3], Image.new("L", (S, S), 0), mask))
                half = half.rotate(-side * 9 * p, center=(c, c + r * 0.8), resample=Image.BICUBIC)
                im.alpha_composite(half, (int(side * gap), int(p * S * 0.02)))
            if p < 0.98:
                d.line(zig, fill=(250, 240, 220, int(255 * (1 - p))), width=lw)
    elif name == "shield":
        pts = [(c, c - r), (c + r * 0.82, c - r * 0.65), (c + r * 0.72, c + r * 0.25), (c, c + r),
               (c - r * 0.72, c + r * 0.25), (c - r * 0.82, c - r * 0.65)]
        d.polygon(pts, fill=dark, outline=gold, width=lw)
        d.line([(c - r * 0.35, c), (c - r * 0.05, c + r * 0.3), (c + r * 0.4, c - r * 0.3)], fill=gold, width=lw)
    elif name in ("lock", "lock_open"):
        bw, bh = r * 1.3, r * 1.0
        d.rounded_rectangle([c - bw / 2, c - bh * 0.1, c + bw / 2, c + bh * 0.9], radius=S * 0.04, fill=dark,
                            outline=gold, width=lw)
        lift = (p if name == "lock_open" else 0) * r * 0.45
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(sh).arc([c - r * 0.42, c - r * 0.95 - lift, c + r * 0.42, c - r * 0.05 - lift], 180, 360,
                               fill=gold, width=lw)
        ImageDraw.Draw(sh).line([(c - r * 0.42, c - r * 0.5 - lift), (c - r * 0.42, c - r * 0.1 - lift)], fill=gold, width=lw)
        ImageDraw.Draw(sh).line([(c + r * 0.42, c - r * 0.5 - lift), (c + r * 0.42, c - r * 0.1)], fill=gold, width=lw)
        if name == "lock_open":
            sh = sh.rotate(28 * p, center=(c + r * 0.42, c - r * 0.1), resample=Image.BICUBIC)
        im.alpha_composite(sh)
        d.ellipse([c - r * 0.1, c + bh * 0.25, c + r * 0.1, c + bh * 0.45], fill=gold)
    elif name == "mask":
        d.ellipse([c - r * 0.85, c - r * 0.95, c + r * 0.85, c + r * 0.9], fill=(235, 228, 214, 255), outline=gold, width=lw)
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 0.38 - r * 0.2, c - r * 0.3, c + sx * r * 0.38 + r * 0.2, c - r * 0.05], fill=dark)
        d.arc([c - r * 0.4, c + r * 0.15, c + r * 0.4, c + r * 0.6], 200, 340, fill=dark, width=lw)
        d.line([(c - r * 1.2, c - r * 0.2), (c - r * 0.82, c - r * 0.2)], fill=gold, width=lw // 2)
        d.line([(c + r * 0.82, c - r * 0.2), (c + r * 1.2, c - r * 0.2)], fill=gold, width=lw // 2)
    elif name == "eye":
        d.chord([c - r, c - r * 0.75, c + r, c + r * 0.75], 200, 340, fill=white)
        d.chord([c - r, c - r * 0.75, c + r, c + r * 0.75], 20, 160, fill=white)
        d.ellipse([c - r * 0.35, c - r * 0.35, c + r * 0.35, c + r * 0.35], fill=gold)
        d.ellipse([c - r * 0.15, c - r * 0.15, c + r * 0.15, c + r * 0.15], fill=(10, 10, 10, 255))
    elif name in ("question", "warning", "x", "check"):
        if name == "warning":
            d.polygon([(c, c - r), (c + r, c + r * 0.8), (c - r, c + r * 0.8)], fill=dark, outline=gold, width=lw)
            g = "!"
        else:
            d.ellipse([c - r, c - r, c + r, c + r], fill=dark, outline=gold if name != "x" else red, width=lw)
            g = "?"
        if name in ("question", "warning"):
            f = font("title", int(r * 1.3))
            w = d.textlength(g, font=f)
            d.text((c - w / 2, c - r * 0.75 + (r * 0.2 if name == "warning" else 0)), g, font=f, fill=gold)
        elif name == "x":
            k = r * 0.45
            d.line([(c - k, c - k), (c + k, c + k)], fill=red, width=lw * 2)
            d.line([(c - k, c + k), (c + k, c - k)], fill=red, width=lw * 2)
        else:
            d.line([(c - r * 0.45, c), (c - r * 0.1, c + r * 0.35), (c + r * 0.5, c - r * 0.35)], fill=gold, width=lw * 2)
    elif name == "cycle":
        for a0 in (20, 200):
            d.arc([c - r, c - r, c + r, c + r], a0, a0 + 140, fill=gold, width=lw * 2)
            a = math.radians(a0 + 140)
            tip = (c + r * math.cos(a), c + r * math.sin(a))
            tang = a + math.pi / 2
            back = (tip[0] - math.cos(tang) * r * 0.32, tip[1] - math.sin(tang) * r * 0.32)
            nrm = (math.cos(a) * r * 0.2, math.sin(a) * r * 0.2)
            d.polygon([tip, (back[0] + nrm[0], back[1] + nrm[1]), (back[0] - nrm[0], back[1] - nrm[1])], fill=gold)
    elif name == "phone":
        d.rounded_rectangle([c - r * 0.55, c - r, c + r * 0.55, c + r], radius=S * 0.06, fill=dark, outline=gold, width=lw)
        d.rounded_rectangle([c - r * 0.42, c - r * 0.8, c + r * 0.42, c + r * 0.7], radius=S * 0.02, fill=(40, 46, 60, 255))
        d.ellipse([c + r * 0.25, c - r * 1.05, c + r * 0.65, c - r * 0.65], fill=red)
    elif name == "chain_broken":
        for sx in (-1, 1):
            ox = sx * (r * 0.45 + p * r * 0.18)
            d.rounded_rectangle([c + ox - r * 0.45, c - r * 0.28, c + ox + r * 0.45, c + r * 0.28], radius=r * 0.28,
                                outline=gold, width=lw)
        for i in range(3):
            a = math.radians(-60 + i * 60)
            d.line([(c + math.cos(a) * r * 0.1, c + math.sin(a) * r * 0.1),
                    (c + math.cos(a) * r * 0.3, c + math.sin(a) * r * 0.3)], fill=red, width=lw // 2)
    elif name == "tear":
        d.polygon([(c, c - r), (c + r * 0.55, c + r * 0.2), (c - r * 0.55, c + r * 0.2)], fill=(120, 170, 220, 255))
        d.ellipse([c - r * 0.58, c - r * 0.25, c + r * 0.58, c + r * 0.9], fill=(120, 170, 220, 255))
        d.ellipse([c - r * 0.25, c + r * 0.05, c - r * 0.05, c + r * 0.3], fill=(230, 240, 255, 200))
    elif name == "hourglass":
        d.polygon([(c - r * 0.6, c - r), (c + r * 0.6, c - r), (c, c)], outline=gold, width=lw)
        d.polygon([(c - r * 0.6, c + r), (c + r * 0.6, c + r), (c, c)], outline=gold, width=lw)
        sand = 1 - p
        d.polygon([(c - r * 0.45 * sand, c - r * 0.75 * sand), (c + r * 0.45 * sand, c - r * 0.75 * sand), (c, c)], fill=gold)
        d.polygon([(c - r * 0.5 * p, c + r * 0.9), (c + r * 0.5 * p, c + r * 0.9), (c, c + r * (0.9 - 0.6 * p))], fill=gold)
    elif name == "house":
        d.polygon([(c - r, c - r * 0.05), (c, c - r * 0.95), (c + r, c - r * 0.05)], fill=gold)
        d.rectangle([c - r * 0.72, c - r * 0.05, c + r * 0.72, c + r * 0.85], fill=dark, outline=gold, width=lw)
        d.rectangle([c - r * 0.2, c + r * 0.3, c + r * 0.2, c + r * 0.85], fill=gold)
    elif name == "land":
        d.polygon([(c - r, c + r * 0.5), (c - r * 0.45, c - r * 0.1), (c + r, c - r * 0.1), (c + r * 0.5, c + r * 0.5)],
                  fill=(70, 104, 52, 255), outline=gold, width=lw)
        d.line([(c, c + r * 0.2), (c, c - r * 0.95)], fill=white, width=lw)
        d.polygon([(c, c - r * 0.95), (c + r * 0.6, c - r * 0.7), (c, c - r * 0.45)], fill=red)
    elif name == "family":
        for ox, k, base in ((-0.6, 1.0, 0.85), (0.6, 0.94, 0.85), (0.0, 0.62, 0.85)):
            x, h = c + ox * r, r * k
            yb = c + r * base
            d.rounded_rectangle([x - h * 0.34, yb - h * 0.95, x + h * 0.34, yb], radius=h * 0.25, fill=gold if ox else white)
            d.ellipse([x - h * 0.3, yb - h * 1.62, x + h * 0.3, yb - h * 1.02], fill=gold if ox else white)
    elif name == "car":
        d.polygon([(c - r * 0.6, c), (c - r * 0.35, c - r * 0.5), (c + r * 0.4, c - r * 0.5), (c + r * 0.68, c)],
                  fill=dark, outline=gold, width=lw)
        d.rounded_rectangle([c - r, c - r * 0.05, c + r, c + r * 0.45], radius=r * 0.15, fill=gold)
        for sx in (-0.52, 0.52):
            d.ellipse([c + sx * r - r * 0.24, c + r * 0.2, c + sx * r + r * 0.24, c + r * 0.68], fill=dark, outline=white, width=lw)
    elif name == "coins":
        for i in range(4):
            y = c + r * 0.55 - i * r * 0.32
            d.ellipse([c - r * 0.75, y - r * 0.26, c + r * 0.75, y + r * 0.26], fill=gold, outline=dark, width=lw)
        f = font("title", int(r * 0.36))
        d.text((c, c - r * 0.42), "Rp", font=f, fill=dark, anchor="mm")
    elif name == "ring":
        d.ellipse([c - r * 0.62, c - r * 0.3, c + r * 0.62, c + r * 0.94], outline=gold, width=lw * 2)
        d.polygon([(c - r * 0.38, c - r * 0.68), (c - r * 0.2, c - r * 0.95), (c + r * 0.2, c - r * 0.95),
                   (c + r * 0.38, c - r * 0.68), (c, c - r * 0.2)], fill=(190, 226, 244, 255), outline=white, width=lw // 2)
    elif name == "trophy":
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 0.6 - r * 0.32, c - r * 0.75, c + sx * r * 0.6 + r * 0.32, c - r * 0.1], outline=gold, width=lw)
        d.pieslice([c - r * 0.62, c - r * 1.75, c + r * 0.62, c + r * 0.25], 0, 180, fill=gold)
        d.rectangle([c - r * 0.1, c + r * 0.2, c + r * 0.1, c + r * 0.6], fill=gold)
        d.rounded_rectangle([c - r * 0.5, c + r * 0.58, c + r * 0.5, c + r * 0.88], radius=lw, fill=gold)
    elif name == "book":
        for sx in (-1, 1):
            d.polygon([(c, c - r * 0.45), (c + sx * r, c - r * 0.7), (c + sx * r, c + r * 0.5), (c, c + r * 0.75)],
                      fill=(235, 228, 214, 255), outline=gold, width=lw)
            for k in (0, 1, 2):
                y = c - r * 0.25 + k * r * 0.27
                d.line([(c + sx * r * 0.2, y), (c + sx * r * 0.8, y - r * 0.15)], fill=dark, width=lw // 2)
    elif name == "hammer":
        g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.rounded_rectangle([c - r * 0.12, c - r * 0.4, c + r * 0.12, c + r], radius=lw, fill=(150, 96, 50, 255))
        gd.rounded_rectangle([c - r * 0.6, c - r * 0.85, c + r * 0.6, c - r * 0.35], radius=lw, fill=gold)
        im.alpha_composite(g.rotate(-32, center=(c, c), resample=Image.BICUBIC))
    elif name == "robot":
        d.line([(c, c - r * 0.65), (c, c - r * 0.95)], fill=gold, width=lw)
        d.ellipse([c - r * 0.12, c - r * 1.08, c + r * 0.12, c - r * 0.84], fill=red)
        d.rounded_rectangle([c - r * 0.85, c - r * 0.65, c + r * 0.85, c + r * 0.75], radius=r * 0.25, fill=dark, outline=gold, width=lw)
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 0.38 - r * 0.2, c - r * 0.32, c + sx * r * 0.38 + r * 0.2, c + r * 0.08], fill=red)
        d.line([(c - r * 0.4, c + r * 0.4), (c + r * 0.4, c + r * 0.4)], fill=gold, width=lw)
    elif name == "sprout":
        d.line([(c, c + r * 0.6), (c, c - r * 0.25)], fill=(110, 170, 80, 255), width=lw * 2)
        for sx, ly, col in ((-1, 0.0, (110, 170, 80, 255)), (1, -0.2, (140, 200, 100, 255))):
            leaf = [(c + sx * r * 0.95 * i / 12, c + r * ly - r * 0.45 * i / 12 - e * r * 0.3 * math.sin(math.pi * i / 12))
                    for e, rng in ((1, range(13)), (-1, range(12, -1, -1))) for i in rng]
            d.polygon(leaf, fill=col)
        d.pieslice([c - r * 0.8, c + r * 0.25, c + r * 0.8, c + r * 1.35], 180, 360, fill=(120, 78, 44, 255), outline=gold, width=lw)
    else:                                                  # tak dikenal: titik emas (aman, tidak gagal)
        d.ellipse([c - r * 0.3, c - r * 0.3, c + r * 0.3, c + r * 0.3], fill=gold)
    glow = im.split()[3].filter(ImageFilter.GaussianBlur(S * 0.03)).point(lambda v: int(v * 0.55))
    halo = Image.new("RGBA", (S, S), GOLD + (0,))
    halo.putalpha(glow)
    halo.alpha_composite(im)
    return halo.resize((size, size), Image.LANCZOS)


ANIMATED = {"heart_broken": 0.9, "lock_open": 0.6, "chain_broken": 0.6, "hourglass": 2.5}


def _place_icon(img, name, cx, cy, size, tl, at, k_vis):
    t = tl - at
    if t < 0 or k_vis <= 0:
        return
    pop = ease_back(clamp(t / 0.45))
    ph = 100
    if name in ANIMATED:                                   # aksi ikon dimulai setelah pop
        ph = int(round(clamp((t - 0.45) / ANIMATED[name]) * 20)) * 5
    breathe = 1 + 0.03 * math.sin(t * 2.4)
    sz = max(8, int(size * (0.4 + 0.6 * pop) * breathe))
    ic = icon_image(name, int(size), ph)
    if name == "cycle":
        ic = ic.rotate(-t * 40, resample=Image.BICUBIC)
    ic = ic.resize((sz, sz), Image.BILINEAR)
    img.alpha_composite(_alpha(ic, k_vis * clamp(t / 0.2)), (int(cx - sz / 2), int(cy - sz / 2)))


# ============================================================== tipe overlay
def chapter(img, ov, tl, W, H):
    k = vis(ov, tl)
    if k <= 0:
        return
    t = tl - float(ov.get("at", 0.15))
    y = y_for(ov.get("position"), H, "top")
    d = ImageDraw.Draw(img)
    x0 = W * 0.31
    ft = font("title", int(W * 0.062))
    lines = _wrap(d, str(ov.get("text", "")).upper(), ft, W * 0.6)
    if len(lines) > 2:                                  # judul panjang: perkecil agar maks 2-3 baris rapi
        ft = font("title", int(W * 0.052))
        lines = _wrap(d, str(ov.get("text", "")).upper(), ft, W * 0.62)[:3]
    lh = ft.size * 1.18
    block = lh * len(lines)
    top = y + max(0.0, (W * 0.2 - block) / 2)          # teks dipusatkan vertikal terhadap angka
    line_y = top + block + W * 0.02                      # garis emas SELALU di bawah baris terakhir
    _band(img, y - W * 0.08, max(y + W * 0.3, line_y + W * 0.08), k, 175)
    d = ImageDraw.Draw(img)
    num = str(ov.get("number", ""))
    s = 0.6 + 0.4 * ease_back(clamp(t / 0.5))
    fn2 = font("title", max(10, int(W * 0.2 * s)))
    nw = d.textlength(num, font=fn2)
    d.text((W * 0.12 + (W * 0.16 - nw) / 2, y - W * 0.02 + (1 - s) * W * 0.08), num, font=fn2,
           fill=GOLD + (int(255 * k),))
    lx = x0 + (W * 0.6) * ease_out(clamp((t - 0.25) / 0.5))
    d.line([(x0, line_y), (lx, line_y)], fill=GOLD + (int(255 * k),), width=max(3, W // 300))
    kt = ease_out(clamp((t - 0.35) / 0.4)) * k
    for i, ln in enumerate(lines):
        d.text((x0 + (1 - kt) * W * 0.04, top + i * lh), ln, font=ft, fill=WHITE + (int(255 * kt),))


def _wrap(d, txt, f, max_w):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _norm(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())


def kinetic(img, ov, tl, W, H):
    k = vis(ov, tl, 0.2)
    if k <= 0:
        return
    words = str(ov.get("text", "")).upper().split()
    ats = ov.get("_word_ats") or [float(ov.get("at", 0.15)) + i * 0.14 for i in range(len(words))]
    emph = {_norm(e) for e in (ov.get("emphasis") or [])}
    d = ImageDraw.Draw(img)
    fs = int(W * float(ov.get("size", 0.08)))
    max_lines = int(ov.get("max_lines", 2))
    while True:                                       # perkecil sampai muat <= max_lines (tidak menutupi tokoh)
        f = font("title", fs)
        sp = d.textlength(" ", font=f)
        lines, cur, cw = [], [], 0.0                  # bungkus per kata, simpan indeks
        for i, w in enumerate(words):
            ww = d.textlength(w, font=f)
            if cur and cw + sp + ww > W * 0.88:
                lines.append(cur)
                cur, cw = [], 0.0
            cur.append((i, w, ww))
            cw += (sp if len(cur) > 1 else 0) + ww
        if cur:
            lines.append(cur)
        if len(lines) <= max_lines or fs <= int(W * 0.05):
            break
        fs = int(fs * 0.9)
    lh = fs * 1.16
    y0 = y_for(ov.get("position"), H, "center")
    if (ov.get("position") or "center") == "top":
        y0 = H * 0.08                                   # sedikit lebih tinggi: ruang kepala tokoh di shot medium
    _band(img, y0 - lh * 0.6, y0 + lh * (len(lines) + 0.4), k, 160)
    d = ImageDraw.Draw(img)
    for li, ln in enumerate(lines):
        total = sum(x[2] for x in ln) + sp * (len(ln) - 1)
        x = (W - total) / 2
        y = y0 + li * lh
        for i, w, ww in ln:
            t = tl - ats[min(i, len(ats) - 1)]
            if t < 0:
                x += ww + sp
                continue
            a = clamp(t / 0.12) * k
            s = 1.0 + 0.25 * (1 - ease_back(clamp(t / 0.3)))
            col = GOLD if _norm(w) in emph else WHITE
            if abs(s - 1) < 0.01:
                d.text((x, y), w, font=f, fill=col + (int(255 * a),), stroke_width=max(2, fs // 18),
                       stroke_fill=(0, 0, 0, int(200 * a)))
            else:
                g = Image.new("RGBA", (int(ww * 1.4) + 8, int(fs * 1.6)), (0, 0, 0, 0))
                ImageDraw.Draw(g).text((ww * 0.2, fs * 0.2), w, font=f, fill=col + (int(255 * a),),
                                       stroke_width=max(2, fs // 18), stroke_fill=(0, 0, 0, int(200 * a)))
                g = g.resize((max(1, int(g.width * s)), max(1, int(g.height * s))), Image.BILINEAR)
                img.alpha_composite(g, (int(x + ww / 2 - g.width / 2), int(y + fs * 0.6 - g.height / 2)))
                d = ImageDraw.Draw(img)
            x += ww + sp


def icon(img, ov, tl, W, H):
    k = vis(ov, tl, 0.2)
    if k <= 0:
        return
    size = W * float(ov.get("scale", 0.3))
    cy = y_for(ov.get("position"), H, "upper") + size / 2
    if ov.get("disc"):                                  # piringan gelap: ikon terbaca di atas foto/latar terang
        kd = ease_out(clamp((tl - float(ov.get("at", 0.15))) / 0.25)) * k
        r = int(size * 0.62 * (0.7 + 0.3 * kd))
        lay = Image.new("RGBA", (r * 2 + 4, r * 2 + 4), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([2, 2, r * 2, r * 2], fill=(14, 12, 14, int(215 * kd)), outline=GOLD + (int(255 * kd),), width=max(3, int(W / 160)))
        img.alpha_composite(lay, (int(W / 2 - r - 2), max(0, int(cy - r - 2))))
    _place_icon(img, ov.get("icon", "question"), W / 2, cy, size, tl, float(ov.get("at", 0.15)), k)
    if ov.get("label"):
        t = tl - float(ov.get("at", 0.15)) - 0.3
        kl = clamp(t / 0.3) * k
        if kl > 0:
            d = ImageDraw.Draw(img)
            f = font("title", int(W * 0.05))
            txt = str(ov["label"]).upper()
            w = d.textlength(txt, font=f)
            d.text(((W - w) / 2, cy + size * 0.64), txt, font=f, fill=GOLD_L + (int(255 * kl),),
                   stroke_width=3, stroke_fill=(0, 0, 0, int(200 * kl)))


def icons(img, ov, tl, W, H):
    items = [it for it in (ov.get("items") or []) if isinstance(it, dict)]
    k = vis(ov, tl, 0.2, default_at=float(items[0].get("at", 0.15)) if items else 0.15)
    if k <= 0 or not items:
        return
    n = len(items)
    size = W * min(0.24, 0.8 / n)
    cy = y_for(ov.get("position"), H, "upper") + size / 2
    d = ImageDraw.Draw(img)
    f = font("body", int(W * 0.042))
    for i, it in enumerate(items):
        cx = W * (i + 0.5) / n
        at = float(it.get("at", 0.15 + i * 0.6))
        _place_icon(img, it.get("icon", "question"), cx, cy, size, tl, at, k)
        if it.get("label") and tl > at + 0.3:
            kl = clamp((tl - at - 0.3) / 0.3) * k
            d = ImageDraw.Draw(img)
            for li, ln in enumerate(_wrap(d, str(it["label"]).upper(), f, W / n * 0.92)[:2]):
                w = d.textlength(ln, font=f)
                d.text((cx - w / 2, cy + size * 0.62 + li * W * 0.048), ln, font=f, fill=WHITE + (int(255 * kl),),
                       stroke_width=3, stroke_fill=(0, 0, 0, int(220 * kl)))


def chat(img, ov, tl, W, H):
    msgs = ov.get("messages") or []
    k = vis(ov, tl, 0.3)
    if k <= 0:
        return
    t0 = float(ov.get("at", 0.15))
    y = y_for(ov.get("position"), H, "upper")
    cw = W * 0.8
    x0 = (W - cw) / 2
    bh = W * 0.12
    shown = [m for m in msgs if tl >= float(m.get("at", t0)) - 0.55]
    hgt = W * 0.13 + max(1, len(shown)) * (bh + W * 0.02) + W * 0.03
    slide = (1 - ease_out(clamp((tl - t0) / 0.35))) * W * 0.08
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0, y + slide, x0 + cw, y + hgt + slide], radius=W * 0.045, fill=(14, 16, 22, int(230 * k)),
                        outline=GOLD + (int(200 * k),), width=max(2, W // 400))
    fh = font("body", int(W * 0.04))
    d.ellipse([x0 + W * 0.04, y + slide + W * 0.03, x0 + W * 0.11, y + slide + W * 0.1], fill=(90, 96, 110, int(255 * k)))
    d.text((x0 + W * 0.14, y + slide + W * 0.035), str(ov.get("contact", "Pesan")), font=fh, fill=WHITE + (int(255 * k),))
    d.line([(x0, y + slide + W * 0.125), (x0 + cw, y + slide + W * 0.125)], fill=(60, 60, 70, int(255 * k)), width=2)
    fm = font("body", int(W * 0.044))
    yy = y + slide + W * 0.15
    for m in shown:
        at = float(m.get("at", t0))
        right = m.get("from", "kanan") == "kanan"
        txt = str(m["text"])
        tw = min(cw * 0.68, d.textlength(txt, font=fm) + W * 0.06)
        bx = x0 + cw - tw - W * 0.04 if right else x0 + W * 0.04
        if tl < at:                                    # indikator mengetik (tiga titik)
            for j in range(3):
                a = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(tl * 9 - j))
                cx = bx + W * 0.05 + j * W * 0.035
                d.ellipse([cx - W * 0.01, yy + bh * 0.4, cx + W * 0.01, yy + bh * 0.4 + W * 0.02],
                          fill=GREY + (int(255 * a * k),))
        else:
            kb = ease_back(clamp((tl - at) / 0.3))
            col = (196, 158, 70) if right else (56, 60, 72)
            d.rounded_rectangle([bx, yy + (1 - kb) * bh * 0.3, bx + tw, yy + bh * 0.85], radius=W * 0.03,
                                fill=col + (int(255 * k * clamp(kb)),))
            line = txt if d.textlength(txt, font=fm) < tw - W * 0.05 else txt[:30] + "…"
            d.text((bx + W * 0.03, yy + bh * 0.2 + (1 - kb) * bh * 0.3), line, font=fm,
                   fill=((20, 16, 10) if right else WHITE) + (int(255 * k * clamp(kb)),))
        yy += bh + W * 0.02
    img.alpha_composite(lay)


def versus(img, ov, tl, W, H):
    k = vis(ov, tl, 0.3)
    if k <= 0:
        return
    t = tl - float(ov.get("at", 0.15))
    y = y_for(ov.get("position"), H, "upper") + W * 0.1
    _band(img, y - W * 0.12, y + W * 0.3, k, 170)
    d = ImageDraw.Draw(img)
    side = -1 if ov.get("heavier", "left") == "left" else 1
    ang = side * math.radians(14) * ease_in_out(clamp((t - 0.8) / 0.9))
    L = W * 0.33
    cx = W / 2
    lw = max(4, W // 200)
    d.polygon([(cx, y), (cx - W * 0.04, y + W * 0.08), (cx + W * 0.04, y + W * 0.08)], fill=GOLD + (int(255 * k),))
    # ang > 0: sisi kanan lebih berat (turun); ang < 0: sisi kiri turun (sumbu y layar ke bawah)
    p1 = (cx - math.cos(ang) * L, y - math.sin(ang) * L)
    p2 = (cx + math.cos(ang) * L, y + math.sin(ang) * L)
    d.line([p1, p2], fill=GOLD + (int(255 * k),), width=lw)
    f = font("title", int(W * 0.043))
    for (px, py), txt, heavy in ((p1, ov.get("left", ""), side < 0), (p2, ov.get("right", ""), side > 0)):
        d.line([(px, py), (px, py + W * 0.06)], fill=GOLD + (int(255 * k),), width=max(2, lw // 2))
        d.arc([px - W * 0.09, py + W * 0.02, px + W * 0.09, py + W * 0.11], 0, 180, fill=GOLD + (int(255 * k),), width=lw)
        lines = _wrap(d, str(txt).upper(), f, W * 0.3)[:3]
        col = (GOLD_L if heavy else GREY) + (int(255 * k),)
        for i, ln in enumerate(lines):
            w = d.textlength(ln, font=f)
            d.text((px - w / 2, py + W * 0.125 + i * W * 0.05), ln, font=f, fill=col, stroke_width=2,
                   stroke_fill=(0, 0, 0, int(200 * k)))


def swap(img, ov, tl, W, H):
    k = vis(ov, tl, 0.3)
    if k <= 0:
        return
    t_sw = float(ov.get("swap_at", float(ov.get("at", 0.15)) + 1.2))
    u = ease_in_out(clamp((tl - t_sw) / 0.8))
    y = y_for(ov.get("position"), H, "upper") + W * 0.06
    d = ImageDraw.Draw(img)
    f = font("title", int(W * 0.055))
    xs = (W * 0.27, W * 0.73)
    for i, (txt, col) in enumerate(((ov.get("left", "PELAKU"), RED), (ov.get("right", "KORBAN"), (210, 206, 196)))):
        a, b = xs[i], xs[1 - i]
        x = a + (b - a) * u
        lift = math.sin(math.pi * u) * W * 0.09 * (1 if i == 0 else -1)
        txt = str(txt).upper()
        w = d.textlength(txt, font=f)
        pad = W * 0.03
        d.rounded_rectangle([x - w / 2 - pad, y - lift - pad * 0.6, x + w / 2 + pad, y - lift + W * 0.07],
                            radius=W * 0.03, fill=col + (int(235 * k),))
        d.text((x - w / 2, y - lift), txt, font=f, fill=((255, 255, 255) if i == 0 else (20, 18, 16)) + (int(255 * k),))
    if u > 0.05:                                       # panah dua arah: peran telah ditukar
        d.line([(W * 0.44, y + W * 0.11), (W * 0.56, y + W * 0.11)], fill=GOLD + (int(255 * k),), width=max(3, W // 300))
        for sx in (-1, 1):
            tip = (W / 2 + sx * W * 0.06, y + W * 0.11)
            d.polygon([tip, (tip[0] - sx * W * 0.025, tip[1] - W * 0.018), (tip[0] - sx * W * 0.025, tip[1] + W * 0.018)],
                      fill=GOLD + (int(255 * k),))


def race(img, ov, tl, W, H):
    """Dua garis berlomba: kiri/`left` melesat (kata at_word), `right` merayap (kata swap_word). Ilustrasi tanpa angka."""
    k = vis(ov, tl, 0.3)
    if k <= 0:
        return
    t0 = float(ov.get("at", 0.15))
    t1 = float(ov.get("swap_at", t0 + 1.2))
    x0, x1, y0, y1 = W * 0.12, W * 0.84, H * 0.315, H * 0.1
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([W * 0.05, H * 0.07, W * 0.95, H * 0.338], radius=W * 0.03, fill=(10, 10, 14, 205),
                        outline=GOLD + (150,), width=max(2, W // 400))
    for i in range(1, 4):
        y = y0 + (y1 - y0) * i / 4
        d.line([(x0, y), (x1, y)], fill=(255, 255, 255, 26), width=max(1, W // 700))
    d.line([(x0, y1), (x0, y0), (x1, y0)], fill=GREY + (255,), width=max(2, W // 300))
    f = font("title", int(W * 0.04))
    sz = int(W * 0.13)
    for start, dur, rise, bend, col, ic, txt in (
            (t1, 2.2, 0.2, 1.0, WHITE, "coins", ov.get("right", "GAJI")),
            (t0, 1.3, 0.86, 2.3, (236, 72, 72), "house", ov.get("left", "HARGA RUMAH"))):
        u = ease_in_out(clamp((tl - start) / dur))
        if tl < start:
            continue
        pts = [(x0 + (x1 - x0) * 0.94 * u * i / 40, y0 + (y1 - y0) * rise * (u * i / 40) ** bend) for i in range(41)]
        d.line(pts, fill=col + (255,), width=max(5, W // 110), joint="curve")
        px, py = pts[-1]
        lay.alpha_composite(icon_image(ic, sz), (int(px - sz / 2), int(py - sz / 2)))
        d = ImageDraw.Draw(lay)
        tw = d.textlength(str(txt), font=f)
        d.text((max(x0 + W * 0.02, px - sz * 0.62 - tw), py - W * 0.05 - (W*0.02 if rise < .5 else 0)), str(txt), font=f, fill=col + (255,),
               stroke_width=4, stroke_fill=(0, 0, 0, 230))
    img.alpha_composite(_alpha(lay, k))


@lru_cache(maxsize=32)
def _photo(path: str, w: int):
    im = Image.open(path).convert("RGBA")
    return im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)


def photo(img, ov, tl, W, H):
    """Kartu gambar pendukung {items:[{path (absolut), at_word}]}: jatuh ke meja satu per satu; swap_word -> sobek dua."""
    items = ov.get("items") or []
    n = max(1, len(items))
    k = vis(dict(ov, at=0), tl, 0.01)
    if k <= 0:
        return
    w = int(W * float(ov.get("scale", 0.56 if n == 1 else 0.44)))
    for i, it in enumerate(items):
        t = tl - float(it.get("at", ov.get("at", 0.15)))
        if t < 0:
            continue
        fr = it.get("frames")                            # sprite beranimasi (mis. bayi menangis)
        if fr:
            seq = (0, 1, 2, 3, 2, 3, 2, 1, 4, 5)
            im = _photo(fr[seq[int(tl * 7.5) % len(seq)] % len(fr)], w)
        else:
            im = _photo(it["path"], w)
        e = 1.0 if ov.get("still") else ease_out(clamp(t / 0.42))
        tilt = float(it.get("tilt", -3 if i % 2 == 0 else 3))
        ang = tilt + (1 - e) * 14 * (1 if i % 2 else -1) + 0.5 * math.sin(tl * 0.9 + i)
        sc = 1 + 0.35 * (1 - e)
        cx = W * (i + 0.5) / n if n == 1 else W * (0.27 + 0.46 * i / (n - 1))
        cy = H * float(ov.get("y", 0.215))
        if ov.get("x") is not None:
            cx = W * float(ov["x"])
        if ov.get("shake_at") is not None and 0 <= tl - float(ov["shake_at"]) < 0.8:   # digedor tetapi tidak terbuka
            ts = tl - float(ov["shake_at"])
            cx += W * 0.012 * math.sin(ts * 48) * (1 - ts / 0.8)
        if ov.get("still"):
            ang, sc = 0.6 * math.sin(tl * 5.0) if fr else 0.0, 1.0
            im = _photo(fr[seq[int(tl * 7.5) % len(seq)] % len(fr)], int(w * (1 + 0.05 * min(1.0, tl / 6)))) if fr else im
        if ov.get("slide"):                                       # masuk dari samping, tegak
            ang, sc = 0.0, 1.0
            cx += W * 0.6 * (1 - e) * (1 if ov["slide"] == "right" else -1)
            cy += H * 0.004 * math.sin(tl * 2.2)
        tear = clamp((tl - float(ov["swap_at"])) / 0.9) if ov.get("swap_at") is not None else 0.0
        a = k * clamp(t / 0.18) * (1 - ease_in_out(clamp((tear - 0.45) / 0.55)))
        if a <= 0:
            continue
        parts = [(im, 0)]
        if tear > 0:
            zig = [(im.width * (0.5 + (0.05 if j % 2 else -0.05)), im.height * j / 8) for j in range(9)]
            parts = []
            for sd in (-1, 1):
                m = Image.new("L", im.size, 0)
                ImageDraw.Draw(m).polygon(([(0, 0)] if sd < 0 else [(im.width, 0)]) + zig
                                          + ([(0, im.height)] if sd < 0 else [(im.width, im.height)]), fill=255)
                hf = im.copy()
                hf.putalpha(Image.composite(im.split()[3], Image.new("L", im.size, 0), m))
                parts.append((hf, sd))
        for p, sd in parts:
            u = ease_in_out(tear)
            q = p.resize((max(1, int(p.width * sc)), max(1, int(p.height * sc))), Image.BILINEAR) if sc > 1.003 else p
            q = q.rotate(ang - sd * 16 * u, expand=True, resample=Image.BICUBIC)
            x = int(cx - q.width / 2 + sd * W * 0.12 * u)
            y = int(cy - q.height / 2 + H * 0.05 * u * u)
            shd = Image.new("RGBA", q.size, (0, 0, 0, 0))
            shd.putalpha(q.split()[3].point(lambda v: int(v * 0.5 * a)))
            off = int(W * (0.012 + 0.03 * (1 - e)))
            for lay, ox in ((shd, off), (_alpha(q, a), 0)):
                bx, by = x + ox, y + ox
                sx, sy = max(0, -bx), max(0, -by)
                if sx < lay.width and sy < lay.height and bx < W and by < H:
                    img.alpha_composite(lay, (max(0, bx), max(0, by)), (sx, sy))


def ekg(img, ov, tl, W, H):
    """Garis detak jantung berjalan; swap_word -> garis menjadi datar (kehidupan berhenti)."""
    k = vis(ov, tl, 0.3)
    if k <= 0:
        return
    at = float(ov.get("at", 0.0))
    fl = float(ov["swap_at"]) if ov.get("swap_at") is not None else 1e9
    y0, amp, T = H * float(ov.get("y", 0.2)), H * 0.055, 0.95
    head = clamp((tl - at) / 0.9)
    _band(img, y0 - amp * 1.9, y0 + amp * 1.7, k, 120)

    def wave(t):
        if t < at + 0.05 or t > fl:
            return 0.0
        u = ((t - at - 0.25) % T) / T
        return (0.14 * math.exp(-((u - 0.86) / 0.03) ** 2) - 0.18 * math.exp(-((u - 0.965) / 0.012) ** 2) + math.exp(-(min(u, 1 - u) / 0.016) ** 2)
                - 0.34 * math.exp(-((u - 0.045) / 0.014) ** 2) + 0.24 * math.exp(-((u - 0.24) / 0.045) ** 2))
    n = 240
    span = 2.6
    pts = []
    for i in range(int(n * head) + 1):
        x = i / n
        pts.append((x * W, y0 - amp * wave(tl - (head - x) * span)))
    if len(pts) < 2:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    col = (236, 72, 72) if tl > fl else GOLD_L
    d.line(pts, fill=col + (255,), width=max(3, W // 170), joint="curve")
    r = W * 0.011
    d.ellipse([pts[-1][0] - r, pts[-1][1] - r, pts[-1][0] + r, pts[-1][1] + r], fill=(255, 255, 255, 255))
    y1, y2 = int(max(0, y0 - amp * 2)), int(min(H, y0 + amp * 2))
    cr = lay.crop((0, y1, W, y2))
    gl = cr.filter(ImageFilter.GaussianBlur(W * 0.011))
    img.alpha_composite(_alpha(gl, k), (0, y1))
    img.alpha_composite(_alpha(cr, k), (0, y1))


def lifeline(img, ov, tl, W, H):
    """Garis hidup dari titik lahir (left) ke titik pergi (right); cahaya berjalan di antaranya."""
    k = vis(ov, tl, 0.3)
    if k <= 0:
        return
    t = tl - float(ov.get("at", 0.1))
    y, x0, x1 = H * float(ov.get("y", 0.2)), W * 0.15, W * 0.85
    _band(img, y - H * 0.055, y + H * 0.075, k, 140)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    u = ease_in_out(clamp(t / 1.5))
    xe = x0 + (x1 - x0) * u
    d.line([(x0, y), (x1, y)], fill=(255, 255, 255, 46), width=max(2, W // 360))
    d.line([(x0, y), (xe, y)], fill=GOLD + (255,), width=max(3, W // 180))
    f = font("title", int(W * 0.034))
    for x, txt, on in ((x0, ov.get("left", "LAHIR"), t > 0), (x1, ov.get("right", "PERGI"), u > 0.97)):
        r = W * 0.024 * (1.15 if on else 0.8)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(14, 13, 16, 255), outline=(GOLD_L if on else GREY) + (255,), width=max(3, W // 200))
        w = d.textlength(txt, font=f)
        d.text((x - w / 2, y + W * 0.045), txt, font=f, fill=(GOLD_L if on else GREY) + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 220))
    r = W * 0.017
    gx = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(gx).ellipse([xe - r * 2.6, y - r * 2.6, xe + r * 2.6, y + r * 2.6], fill=GOLD_L + (150,))
    y1, y2 = int(y - W * 0.12), int(y + W * 0.13)
    img.alpha_composite(_alpha(gx.crop((0, y1, W, y2)).filter(ImageFilter.GaussianBlur(W * 0.018)), k), (0, y1))
    d.ellipse([xe - r, y - r, xe + r, y + r], fill=(255, 250, 235, 255))
    img.alpha_composite(_alpha(lay, k))


@lru_cache(maxsize=24)
def _arsip_src(path: str, warna: bool):
    im = Image.open(path).convert("RGB")
    if not warna:
        g = im.convert("L")
        from PIL import ImageOps
        im = ImageOps.colorize(ImageOps.autocontrast(g, cutoff=0.4), (8, 7, 9), (246, 239, 226), (132, 124, 116))
    if max(im.size) < 1500:                       # sumber kecil: perbesar halus + penajaman ringan
        k = 1500 / max(im.size)
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.4, 70, 2))
    return im


@lru_cache(maxsize=12)
def _arsip_bg(path: str, warna: bool, W: int, H: int):
    im = _arsip_src(path, warna)
    k = max(W / im.width, H / im.height) * 1.12
    s = im.resize((int(im.width * k / 8), int(im.height * k / 8)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(W / 170))
    s = s.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR)
    x, y = (s.width - W) // 2, (s.height - H) // 2
    return Image.blend(s.crop((x, y, x + W, y + H)), Image.new("RGB", (W, H), (7, 6, 8)), 0.62)


def _win(im, c, asp):
    """[cx, cy, w] (fraksi) + rasio tinggi/lebar -> kotak piksel yang selalu di dalam gambar."""
    w = c[2] * im.width
    h = w * asp
    if h > im.height:
        h = im.height
        w = h / asp
    x = min(max(c[0] * im.width - w / 2, 0), im.width - w)
    y = min(max(c[1] * im.height - h / 2, 0), im.height - h)
    return x, y, w, h


# ---------------------------------------------------------------- foto 2.5D (kedalaman) + suasana
@lru_cache(maxsize=6)
def _depth_src(path):
    """Peta kedalaman di sebelah foto: <nama>.depth.png (hitam = jauh, putih = dekat)."""
    from pathlib import Path as _P
    p = _P(path).with_suffix(".depth.png")
    return Image.open(p).convert("L") if p.exists() else None


@lru_cache(maxsize=4)
def _tone_src(path, nada):
    """Foto bernada sinematik: 'dingin' (biru-abu), 'emas' (senja), 'bw' (hitam putih kontras)."""
    import numpy as _np
    a = _np.asarray(Image.open(path).convert("RGB"), _np.float32) / 255
    g = (a * _np.float32([0.299, 0.587, 0.114])).sum(2, keepdims=True)
    sat = {"bw": 0.0, "dingin": 0.42, "emas": 0.55}.get(nada, 0.7)
    a = g + (a - g) * sat
    a = _np.clip((a - 0.06) / 0.92, 0, 1)
    a = a * a * (3 - 2 * a) * 0.6 + a * 0.4                       # kontras kurva-S
    a = a ** 1.18
    lo, hi = {"dingin": ((0.80, 0.95, 1.16), (0.96, 1.0, 1.03)), "emas": ((0.96, 0.90, 0.86), (1.12, 0.99, 0.78)),
              "bw": ((1, 1, 1), (1.03, 1.0, 0.94))}.get(nada, ((1, 1, 1), (1, 1, 1)))
    a = a * (_np.float32(lo) * (1 - g) + _np.float32(hi) * g)
    return _np.clip(a * 255, 0, 255).astype(_np.uint8)


@lru_cache(maxsize=3)
def _noise(seed, n=512):
    """Awan/kabut halus yang dapat diulang (tileable)."""
    import numpy as _np
    r = _np.random.default_rng(seed)
    out = _np.zeros((n, n), _np.float32)
    for o, amp in ((4, 1.0), (8, 0.55), (16, 0.3), (32, 0.14)):
        b = r.random((o, o)).astype(_np.float32)
        b = _np.pad(b, 2, mode="wrap")
        z = Image.fromarray(b).resize((int(n * (o + 4) / o),) * 2, Image.BICUBIC)
        q = int(n * 2 / o)
        out += _np.asarray(z)[q:q + n, q:q + n] * amp
    return (out - out.min()) / (out.max() - out.min())


def _foto25(ov, im_path, win, c, u, tl, pw, ph):
    """Bingkai foto 2.5D: piksel dekat bergerak lebih jauh daripada piksel jauh (parallax) + dolly, kabut, awan bergerak, debu."""
    import numpy as _np
    src = _tone_src(im_path, str(ov.get("nada", "dingin")))
    dep = _depth_src(im_path)
    sh, sw = src.shape[:2]
    x, y, w, h = win
    q = 6
    gw, gh = pw // q + 1, ph // q + 1
    gx, gy = _np.meshgrid(_np.linspace(0, 1, gw, dtype=_np.float32), _np.linspace(0, 1, gh, dtype=_np.float32))
    D = _np.asarray(dep.resize((gw, gh), Image.BILINEAR, box=(x * dep.width / sw, y * dep.height / sh, (x + w) * dep.width / sw, (y + h) * dep.height / sh)), _np.float32) / 255
    gaya = float(ov.get("dalam", 1.0))
    sx = float(ov.get("geser", 0.0)) * (u - 0.5) * gaya + 0.004 * math.sin(tl * 1.7) + 0.002 * math.sin(tl * 4.1)
    sy = 0.004 * math.sin(tl * 1.3 + 1)
    z = 1 - (D - 0.15) * 0.17 * u * gaya * float(ov.get("dolly", 1.0))
    X = x + w * (0.5 + (gx - 0.5) * z + sx * (D - 0.35))
    Y = y + h * (0.55 + (gy - 0.55) * z + sy * (D - 0.35))
    up = lambda m: _np.asarray(Image.fromarray(m.astype(_np.float32)).resize((pw, ph), Image.BILINEAR), _np.float32)
    X, Y = _np.clip(up(X), 0, sw - 1.01), _np.clip(up(Y), 0, sh - 1.01)
    xi, yi = X.astype(_np.int32), Y.astype(_np.int32)
    fx, fy = (X - xi)[..., None], (Y - yi)[..., None]
    a = (src[yi, xi] * (1 - fx) + src[yi, xi + 1] * fx) * (1 - fy) + (src[yi + 1, xi] * (1 - fx) + src[yi + 1, xi + 1] * fx) * fy
    d = up(D)[..., None]
    # awan / kabut bergerak: kuat di kejauhan, tipis di depan
    n = _noise(11)
    kb = float(ov.get("kabut", 0.35))
    if kb > 0:
        yy = (_np.arange(gh) * 512 // gh // 2)[:, None] % 512
        xx = (_np.arange(gw) * 300 // gw)[None, :]
        c1 = n[yy, (xx + int(tl * 15)) % 512] * 0.6 + n[(yy * 2 + 90) % 512, (xx * 2 + int(tl * 33)) % 512] * 0.4
        c1 = up(_np.clip((c1 - 0.42) * 2.6, 0, 1))[..., None]
        far = _np.clip(1 - d * 1.5, 0, 1)
        a = a * (1 - far * (1 - c1) * kb * 0.9) + c1 * far * kb * _np.float32([64, 66, 70])
    # sapuan cahaya
    if ov.get("sinar"):
        g = _np.linspace(0, 1, pw, dtype=_np.float32)[None, :] + _np.linspace(0, 0.5, ph, dtype=_np.float32)[:, None]
        b = _np.exp(-((g - (tl * 0.42 % 2.2 - 0.3)) / 0.16) ** 2)[..., None]
        a = a * (1 + 0.55 * b) + b * _np.float32([22, 16, 6])
    fr = Image.fromarray(_np.clip(a, 0, 255).astype(_np.uint8)).convert("RGBA")
    return fr


def arsip(img, ov, tl, W, H):
    """Foto/dokumen ARSIP ASLI bergerak (Ken Burns) + label sumber. mode full = satu layar; panel = foto berbingkai di atas versi buramnya.
    from/to: [cx, cy, lebar] jendela kamera pada foto; hl: [x0,y0,x1,y1] fraksi foto, dilingkari/digaris saat hl_word."""
    at = float(ov.get("at", 0.0))
    t = tl - at
    if at <= 0.06:
        t = max(t, 0.0)                               # foto pertama sudah tampil sejak transisi masuk
    if t < 0:
        return
    k = 1.0 if ov.get("until") is None else vis(dict(ov, at=-1), max(tl, 0.0), 0.01)
    if k <= 0:
        return
    warna = bool(ov.get("warna"))
    im = _arsip_src(ov["path"], warna)
    dur = max(1.0, float(ov.get("dur", 4.0)))
    u = clamp(t / dur)
    u = u * 0.55 + ease_in_out(u) * 0.45
    if ov.get("hentak"):                               # masuk dengan hentakan zoom pendek
        u = u - 0.9 * (1 - ease_out(clamp(t / 0.35)))
    a, b = ov.get("from", [0.5, 0.5, 1.0]), ov.get("to", [0.5, 0.5, 0.86])
    c = [a[i] + (b[i] - a[i]) * u for i in range(3)]
    full = ov.get("mode", "panel") == "full"
    pw = W if full else int(W * float(ov.get("scale", 0.9)))
    asp = H / W if full else float(ov.get("aspek", im.height / im.width))
    ph = H if full else int(pw * asp)
    x, y, w, h = _win(im, c, ph / pw)
    if _depth_src(ov["path"]) is not None:
        fr = _foto25(ov, ov["path"], (x, y, w, h), c, u, tl, pw, ph)
    else:
        fr = im.resize((pw, ph), Image.BICUBIC, box=(x, y, x + w, y + h)).convert("RGBA")
    d = ImageDraw.Draw(fr)
    if ov.get("hl") and ov.get("hl_at") is not None and tl >= float(ov["hl_at"]):   # tanda spidol merah
        q = ease_out(clamp((tl - float(ov["hl_at"])) / 0.45))
        X = lambda v: (v * im.width - x) / w * pw
        Y = lambda v: (v * im.height - y) / h * ph
        h0 = ov["hl"]
        lw = max(4, W // 130)
        if ov.get("hl_mode") == "garis":
            d.line([(X(h0[0]), Y(h0[3])), (X(h0[0] + (h0[2] - h0[0]) * q), Y(h0[3]) + lw * 0.6)], fill=(214, 34, 40, 235), width=lw)
        else:
            cx_, cy_ = (X(h0[0]) + X(h0[2])) / 2, (Y(h0[1]) + Y(h0[3])) / 2
            rx_, ry_ = abs(X(h0[2]) - X(h0[0])) / 2, abs(Y(h0[3]) - Y(h0[1])) / 2
            n = int(54 * q) + 2
            pts = [(cx_ + math.cos(-2.2 + i * 0.123) * rx_ * (1 + 0.02 * math.sin(i)), cy_ + math.sin(-2.2 + i * 0.123) * ry_ * (1 + 0.0012 * i)) for i in range(n)]
            d.line(pts, fill=(214, 34, 40, 235), width=lw, joint="curve")
    # butir film + kedip proyektor
    import numpy as _np
    rs = _np.random.default_rng(int(tl * 30) % 991)
    ar = _np.asarray(fr.convert("RGB"), _np.float32)
    gr = _np.repeat(_np.repeat(rs.normal(0, 7.5, (ph // 2 + 1, pw // 2 + 1)), 2, 0), 2, 1)[:ph, :pw, None]
    ar = ar * (1 + 0.022 * math.sin(tl * 21) * math.sin(tl * 5.3)) + gr
    fr = Image.fromarray(_np.clip(ar, 0, 255).astype(_np.uint8)).convert("RGBA")
    ins = ease_out(clamp(t / 0.32))
    if full:
        vg = _vig(W, H)
        fr = Image.composite(fr, Image.new("RGBA", (W, H), (4, 3, 5, 255)), vg)
        img.alpha_composite(_alpha(fr, k))
    else:
        img.alpha_composite(_alpha(_arsip_bg(ov["path"], warna, W, H).convert("RGBA"), k))
        br = max(6, W // 90)
        card = Image.new("RGBA", (pw + br * 2, ph + br * 2), (238, 232, 218, 255))
        card.paste(fr, (br, br))
        ang = float(ov.get("tilt", 0.0)) + (1 - ins) * 3.0
        sc = 1 + 0.10 * (1 - ins)
        q = card.resize((int(card.width * sc), int(card.height * sc)), Image.BILINEAR).rotate(ang, expand=True, resample=Image.BICUBIC)
        cx_, cy_ = W / 2, H * float(ov.get("y", 0.42))
        sh_ = Image.new("RGBA", (q.width + 80, q.height + 80), (0, 0, 0, 0))
        m = Image.new("L", sh_.size, 0)
        m.paste(q.split()[3].point(lambda v: int(v * 0.7)), (40, 40))
        m = m.resize((m.width // 4, m.height // 4)).filter(ImageFilter.GaussianBlur(5)).resize(m.size)
        sh_.putalpha(m)
        for lay, ox, oy in ((sh_, -40 + W // 60, -40 + W // 40), (q, 0, 0)):
            bx, by = int(cx_ - q.width / 2 + ox), int(cy_ - q.height / 2 + oy)
            sx, sy = max(0, -bx), max(0, -by)
            if sx < lay.width and sy < lay.height:
                img.alpha_composite(_alpha(lay, k), (max(0, bx), max(0, by)), (sx, sy))
    if ov.get("label"):
        _label(img, str(ov.get("head", "ARSIP ASLI")), str(ov["label"]), W, H, k * clamp((t - 0.12) / 0.25), GOLD_L)


@lru_cache(maxsize=4)
def _vig(W, H):
    import numpy as _np
    yy, xx = _np.mgrid[0:H, 0:W].astype(_np.float32)
    d = _np.sqrt(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2)
    v = 1 - 0.8 * _np.clip(d - 0.42, 0, 1) ** 1.25
    v *= 1 - 0.55 * _np.clip((yy / H - 0.62) / 0.3, 0, 1)          # bawah digelapkan: subtitle terbaca
    v *= 1 - 0.45 * _np.clip((0.15 - yy / H) / 0.15, 0, 1)
    return Image.fromarray((_np.clip(v, 0, 1) * 255).astype(_np.uint8))


def _label(img, head, txt, W, H, k, col):
    if k <= 0:
        return
    f1, f2 = font("subtitle", int(W * 0.0265)), font("subtitle", int(W * 0.0265))
    d = ImageDraw.Draw(img)
    a, b = d.textlength(head, font=f1), d.textlength(txt, font=f2) if txt else 0
    pad, gap = W * 0.018, W * 0.02
    w = a + (gap * 2 + b if txt else 0) + pad * 2
    x, y, h = W * 0.05, H * 0.071, W * 0.052
    lay = Image.new("RGBA", (int(w) + 4, int(h) + 4), (0, 0, 0, 0))
    e = ImageDraw.Draw(lay)
    e.rounded_rectangle([0, 0, w, h], radius=h * 0.22, fill=(8, 8, 10, 205), outline=col + (210,), width=max(1, W // 540))
    e.text((pad, h * 0.5), head, font=f1, fill=col + (255,), anchor="lm")
    if txt:
        e.line([(pad + a + gap, h * 0.24), (pad + a + gap, h * 0.76)], fill=col + (150,), width=max(1, W // 540))
        e.text((pad + a + gap * 2, h * 0.5), txt, font=f2, fill=(240, 236, 228, 255), anchor="lm")
    img.alpha_composite(_alpha(lay, k), (int(x), int(y)))


def tag(img, ov, tl, W, H):
    """Label kejujuran untuk adegan buatan: REKONSTRUKSI."""
    k = vis(ov, tl, 0.2, default_at=0.0)
    _label(img, str(ov.get("text", "REKONSTRUKSI")), str(ov.get("label", "")), W, H, k, (206, 200, 190))


def flash(img, ov, tl, W, H):
    """Kilat lampu kamera."""
    t = tl - float(ov.get("at", 0.0))
    if t < 0 or t > 0.75:
        return
    a = clamp(t / 0.03) * math.exp(-max(0.0, t - 0.05) * 6.5)
    img.alpha_composite(Image.new("RGBA", (W, H), (255, 252, 240, int(250 * a))))
