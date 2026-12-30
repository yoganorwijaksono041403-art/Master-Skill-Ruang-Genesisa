"""RUANG GENESIS — Asset Generation Engine.

Membuat latar berlapis (layer parallax) secara prosedural, grafis brand (mahkota,
logo, end card), dan ikon overlay. Semua aset deterministik (seed tetap) sehingga
konsisten antar-render dan bisa di-cache.

Setiap scene = daftar layer (RGBA, depth). depth 0 = langit terjauh, 1 = lantai tempat
karakter berdiri, >1 = foreground yang bergerak lebih cepat dari karakter.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from common import color, font, hex_rgb

MARGIN_X, MARGIN_Y = 1.36, 1.18   # layer lebih besar dari frame untuk ruang gerak kamera


# ================================================================ util gambar
def vgrad(w, h, stops):
    """Gradien vertikal. stops: [(pos 0..1, (r,g,b)), ...]"""
    ys = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, 1, 3), np.float32)
    pos = [s[0] for s in stops]
    for c in range(3):
        out[:, 0, c] = np.interp(ys[:, 0], pos, [s[1][c] for s in stops])
    arr = np.repeat(out, w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def radial(w, h, cx, cy, r, rgb, alpha=255, power=2.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1, r)
    a = np.clip(1 - d, 0, 1) ** power * alpha
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., :3] = rgb
    arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def add_glow(base: Image.Image, cx, cy, r, rgb, alpha=200, power=2.0):
    x0, y0 = int(max(0, cx - r)), int(max(0, cy - r))
    x1, y1 = int(min(base.width, cx + r)), int(min(base.height, cy + r))
    if x1 <= x0 or y1 <= y0:
        return
    g = radial(x1 - x0, y1 - y0, cx - x0, cy - y0, r, rgb, alpha, power)
    base.alpha_composite(g, (x0, y0))


def blank(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def stars(img, n, rng, ymax=0.6):
    d = ImageDraw.Draw(img)
    w, h = img.size
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h * ymax)
        r = rng.choice([1, 1, 1, 2])
        a = int(rng.uniform(90, 255))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 235, a))


def skyline(w, h, rng, base_y, min_h, max_h, col, win_col, win_density, bw=(60, 160), spires=0.15):
    img = blank(w, h)
    d = ImageDraw.Draw(img)
    x = -20
    while x < w + 20:
        bwid = rng.uniform(*bw)
        bh = rng.uniform(min_h, max_h)
        top = base_y - bh
        d.rectangle([x, top, x + bwid, h], fill=col)
        if rng.random() < spires:
            sx = x + bwid / 2
            d.polygon([(sx - bwid * 0.18, top), (sx, top - bh * 0.25), (sx + bwid * 0.18, top)], fill=col)
            d.line([(sx, top - bh * 0.25), (sx, top - bh * 0.33)], fill=col, width=3)
        # jendela
        cw, chh = max(4, bwid / 9), max(5, bwid / 12)
        yy = top + 10
        while yy < base_y - 6:
            xx = x + 6
            while xx < x + bwid - cw - 4:
                if rng.random() < win_density:
                    a = int(rng.uniform(120, 255))
                    d.rectangle([xx, yy, xx + cw * 0.6, yy + chh * 0.6], fill=win_col + (a,))
                xx += cw
            yy += chh * 1.5
        x += bwid + rng.uniform(-6, 10)
    return img


def crown(d: ImageDraw.ImageDraw, cx, cy, size, fill, outline=None):
    s = size
    pts = [(cx - s, cy + s * 0.45), (cx - s * 1.05, cy - s * 0.55), (cx - s * 0.5, cy - s * 0.05),
           (cx, cy - s * 0.8), (cx + s * 0.5, cy - s * 0.05), (cx + s * 1.05, cy - s * 0.55),
           (cx + s, cy + s * 0.45)]
    d.polygon(pts, fill=fill, outline=outline)
    d.rectangle([cx - s, cy + s * 0.5, cx + s, cy + s * 0.72], fill=fill)
    for px, py in ((cx - s * 1.05, cy - s * 0.55), (cx, cy - s * 0.8), (cx + s * 1.05, cy - s * 0.55)):
        r = s * 0.12
        d.ellipse([px - r, py - r * 2, px + r, py], fill=fill)


def bookshelf(d, x0, y0, x1, y1, rng, wood=(26, 20, 16), gold=(140, 108, 40)):
    d.rectangle([x0, y0, x1, y1], fill=wood)
    shelf_h = (y1 - y0) / 7
    for i in range(7):
        sy = y0 + i * shelf_h
        d.rectangle([x0, sy + shelf_h - 8, x1, sy + shelf_h], fill=(16, 12, 10))
        x = x0 + 6
        while x < x1 - 8:
            bw = rng.uniform(8, 18)
            bh = rng.uniform(shelf_h * 0.55, shelf_h * 0.85)
            tone = rng.choice([(60, 22, 20), (24, 32, 46), (48, 40, 24), (30, 30, 34), (70, 52, 20), (20, 40, 30)])
            d.rectangle([x, sy + shelf_h - 8 - bh, x + bw - 2, sy + shelf_h - 8], fill=tone)
            if rng.random() < 0.5:
                d.line([(x + 2, sy + shelf_h - 8 - bh * 0.7), (x + bw - 4, sy + shelf_h - 8 - bh * 0.7)], fill=gold, width=1)
            x += bw
    d.rectangle([x0, y0, x1, y1], outline=(90, 70, 30), width=3)


def floor_reflect(img, y0, tint=(30, 26, 22), gold_line=True):
    w, h = img.size
    d = ImageDraw.Draw(img)
    fl = vgrad(w, h - y0, [(0, tint), (1, (6, 6, 8))])
    img.alpha_composite(fl, (0, y0))
    if gold_line:
        d.line([(0, y0), (w, y0)], fill=color("gold_dark") + (200,), width=3)
    for i in range(12):   # garis ubin perspektif
        x = w / 2 + (i - 6) * w / 6
        d.line([(w / 2 + (x - w / 2) * 0.25, y0), (x, h)], fill=(255, 255, 255, 14), width=2)


# ================================================================ scene
class Scene:
    """Hasil build scene: layers [(Image, depth)], ground_ratio, metadata."""

    def __init__(self, name, layers, ground_ratio, backlight, particles, tint=None):
        self.name = name
        self.layers = layers
        self.ground_ratio = ground_ratio   # posisi lantai relatif tinggi frame
        self.backlight = backlight         # warna cahaya di belakang karakter
        self.particles = particles         # jenis partikel default
        self.tint = tint


def _dims(W, H):
    return int(W * MARGIN_X), int(H * MARGIN_Y)


def scene_city_night(W, H, rng):
    w, h = _dims(W, H)
    gy = int(h * 0.80)
    sky = vgrad(w, h, [(0, (6, 8, 20)), (0.55, (24, 28, 58)), (0.8, (40, 34, 52)), (1, (10, 10, 14))])
    stars(sky, 260, rng, 0.5)
    add_glow(sky, w * 0.72, h * 0.18, w * 0.28, (200, 190, 160), 90, 2.4)
    d = ImageDraw.Draw(sky)
    mx, my, mr = w * 0.72, h * 0.18, w * 0.075
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(236, 228, 206, 255))
    d.ellipse([mx - mr * 0.5, my - mr * 0.3, mx - mr * 0.25, my - mr * 0.05], fill=(210, 200, 178, 255))
    far = skyline(w, h, rng, gy - h * 0.07, h * 0.12, h * 0.32, (22, 26, 46, 255), (150, 160, 200), 0.18, (50, 110))
    mid = skyline(w, h, rng, gy - h * 0.02, h * 0.10, h * 0.42, (12, 13, 22, 255), (240, 196, 110), 0.28, (80, 170), 0.3)
    fog = vgrad(w, int(h * 0.2), [(0, (60, 52, 50)), (1, (20, 18, 22))])
    fa = np.asarray(fog).copy()
    fa[..., 3] = (np.sin(np.linspace(0, math.pi, fa.shape[0]))[:, None] * 70).astype(np.uint8)
    mid.alpha_composite(Image.fromarray(fa), (0, int(gy - h * 0.16)))
    ground = blank(w, h)
    gd = ImageDraw.Draw(ground)
    gd.rectangle([0, gy, w, h], fill=(14, 13, 16, 255))
    gd.line([(0, gy), (w, gy)], fill=color("gold") + (255,), width=4)
    for x in range(0, w, 70):   # pagar rooftop
        gd.line([(x, gy - 70), (x, gy)], fill=(30, 28, 30, 255), width=5)
    gd.line([(0, gy - 70), (w, gy - 70)], fill=(60, 50, 30, 255), width=6)
    fg = blank(w, h)
    fd = ImageDraw.Draw(fg)
    fd.polygon([(0, h * 0.9), (w * 0.16, h * 0.86), (w * 0.22, h), (0, h)], fill=(6, 6, 8, 255))
    return Scene("city_night", [(sky, 0.05), (far, 0.25), (mid, 0.5), (ground, 1.0), (fg, 1.35)],
                 gy / h, (240, 200, 120), "gold_dust")


def scene_library(W, H, rng):
    w, h = _dims(W, H)
    gy = int(h * 0.82)
    wall = vgrad(w, h, [(0, (10, 8, 8)), (0.6, (26, 20, 16)), (1, (8, 7, 7))])
    d = ImageDraw.Draw(wall)
    # jendela lengkung dengan bulan
    ww, wx = w * 0.26, w * 0.5
    top, bot = h * 0.2, gy - h * 0.12
    win = vgrad(int(ww), int(bot - top), [(0, (24, 30, 60)), (1, (50, 46, 70))])
    stars(win, 50, rng, 1.0)
    add_glow(win, ww * 0.6, (bot - top) * 0.25, ww * 0.5, (220, 215, 200), 120)
    mask = Image.new("L", win.size, 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, ww / 2, ww, win.height], fill=255)
    md.ellipse([0, 0, ww, ww], fill=255)
    wall.paste(win, (int(wx - ww / 2), int(top)), mask)
    for i in range(1, 4):
        x = wx - ww / 2 + ww * i / 4
        d.line([(x, top + ww * 0.15), (x, bot)], fill=(30, 24, 18), width=8)
    for j in range(1, 5):
        y = top + ww / 2 + (bot - top - ww / 2) * j / 5
        d.line([(wx - ww / 2, y), (wx + ww / 2, y)], fill=(30, 24, 18), width=8)
    shelves = blank(w, h)
    sd = ImageDraw.Draw(shelves)
    for x0, x1 in ((w * 0.02, w * 0.33), (w * 0.67, w * 0.98)):
        bookshelf(sd, x0, h * 0.12, x1, gy, rng)
    add_glow(shelves, w * 0.5, h * 0.12, w * 0.3, (255, 200, 110), 120)
    cd = ImageDraw.Draw(shelves)   # lampu gantung
    cd.line([(w * 0.5, 0), (w * 0.5, h * 0.09)], fill=(110, 86, 36, 255), width=4)
    cd.ellipse([w * 0.44, h * 0.08, w * 0.56, h * 0.15], outline=color("gold") + (255,), width=5)
    ground = blank(w, h)
    floor_reflect(ground, gy, (40, 30, 22))
    fg = blank(w, h)
    fd = ImageDraw.Draw(fg)
    for x in (w * 0.04, w * 0.92):   # pilar foreground
        fd.rectangle([x - w * 0.05, 0, x + w * 0.05, h], fill=(10, 8, 8, 255))
        fd.line([(x - w * 0.05, 0), (x - w * 0.05, h)], fill=(110, 84, 34, 255), width=3)
    return Scene("library", [(wall, 0.15), (shelves, 0.55), (ground, 1.0), (fg, 1.4)], gy / h,
                 (255, 196, 110), "gold_dust")


def scene_strategy_room(W, H, rng):
    w, h = _dims(W, H)
    gy = int(h * 0.82)
    base = vgrad(w, h, [(0, (8, 8, 10)), (1, (18, 16, 18))])
    city = skyline(w, h, rng, gy - h * 0.18, h * 0.1, h * 0.35, (18, 20, 36, 255), (240, 200, 120), 0.3, (40, 90))
    sky = vgrad(w, h, [(0, (10, 12, 26)), (0.7, (36, 34, 60)), (1, (10, 10, 14))])
    stars(sky, 80, rng, 0.4)
    sky.alpha_composite(city)
    d = ImageDraw.Draw(sky)
    for i in range(0, w, int(w / 7)):   # rangka jendela besar
        d.line([(i, 0), (i, h)], fill=(6, 6, 8, 255), width=14)
    d.line([(0, h * 0.35), (w, h * 0.35)], fill=(6, 6, 8, 255), width=12)
    room = blank(w, h)
    rd = ImageDraw.Draw(room)
    # layar peta dunia (node jaringan emas)
    sx0, sy0, sx1, sy1 = w * 0.1, h * 0.14, w * 0.62, h * 0.46
    rd.rectangle([sx0, sy0, sx1, sy1], fill=(8, 10, 16, 240), outline=color("gold") + (255,), width=4)
    nodes = [(rng.uniform(sx0 + 30, sx1 - 30), rng.uniform(sy0 + 30, sy1 - 30)) for _ in range(26)]
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:i + 3]:
            rd.line([a, b], fill=(212, 167, 60, 110), width=2)
    for a in nodes:
        rd.ellipse([a[0] - 5, a[1] - 5, a[0] + 5, a[1] + 5], fill=(255, 220, 140, 255))
    # spanduk RG
    for bx in (w * 0.72, w * 0.9):
        rd.rectangle([bx - w * 0.05, h * 0.08, bx + w * 0.05, h * 0.42], fill=(10, 10, 12, 255), outline=color("gold") + (255,), width=3)
        crown(rd, bx, h * 0.2, w * 0.03, color("gold") + (255,))
        rd.text((bx, h * 0.29), "RG", font=font("title", int(w * 0.04)), fill=color("gold") + (255,), anchor="mm")
    ground = blank(w, h)
    floor_reflect(ground, gy, (24, 22, 24))
    gd = ImageDraw.Draw(ground)
    # bidak raja catur di atas tumpuan
    kx, ky = w * 0.82, gy
    gd.rectangle([kx - 60, ky - 120, kx + 60, ky], fill=(14, 14, 16, 255), outline=color("gold_dark") + (255,), width=3)
    gd.polygon([(kx - 40, ky - 120), (kx - 25, ky - 300), (kx + 25, ky - 300), (kx + 40, ky - 120)], fill=(12, 12, 14, 255))
    gd.ellipse([kx - 35, ky - 340, kx + 35, ky - 280], fill=(12, 12, 14, 255))
    gd.rectangle([kx - 6, ky - 400, kx + 6, ky - 335], fill=(12, 12, 14, 255))
    gd.rectangle([kx - 24, ky - 382, kx + 24, ky - 370], fill=(12, 12, 14, 255))
    add_glow(ground, kx, ky - 250, 220, (212, 167, 60), 60)
    fg = blank(w, h)
    fd = ImageDraw.Draw(fg)
    fd.polygon([(w * 0.62, h), (w * 0.7, h * 0.9), (w, h * 0.9), (w, h)], fill=(8, 8, 9, 255))
    fd.line([(w * 0.7, h * 0.9), (w, h * 0.9)], fill=color("gold") + (255,), width=4)
    return Scene("strategy_room", [(base, 0.0), (sky, 0.2), (room, 0.6), (ground, 1.0), (fg, 1.4)], gy / h,
                 (240, 200, 120), "gold_dust")


def scene_media_room(W, H, rng):
    w, h = _dims(W, H)
    gy = int(h * 0.82)
    wall = vgrad(w, h, [(0, (6, 8, 14)), (1, (14, 16, 24))])
    d = ImageDraw.Draw(wall)
    cols, rows = 6, 5
    mw, mh = w / cols, h * 0.55 / rows
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * mw + 8, h * 0.06 + r * mh + 8
            x1, y1 = x0 + mw - 16, y0 + mh - 16
            tone = rng.choice([(30, 60, 110), (20, 40, 80), (50, 80, 140), (25, 30, 60)])
            d.rectangle([x0, y0, x1, y1], fill=tone, outline=(80, 110, 170), width=3)
            if rng.random() < 0.35:
                d.rectangle([x0, y1 - (y1 - y0) * 0.25, x1, y1], fill=(170, 26, 36))
            for k in range(3):   # siluet kerumunan di layar
                cx = x0 + (x1 - x0) * (0.25 + 0.25 * k)
                d.ellipse([cx - 9, y1 - 50, cx + 9, y1 - 32], fill=(10, 14, 24))
    add_glow(wall, w * 0.5, h * 0.33, w * 0.6, (80, 130, 220), 70)
    ground = blank(w, h)
    floor_reflect(ground, gy, (16, 20, 34), gold_line=True)
    fg = blank(w, h)
    fd = ImageDraw.Draw(fg)
    fd.rectangle([0, h * 0.9, w, h], fill=(6, 7, 10, 255))
    for i in range(5):   # monitor meja foreground
        x = w * (0.08 + i * 0.2)
        fd.rectangle([x, h * 0.84, x + w * 0.12, h * 0.9], fill=(14, 22, 40, 255), outline=(60, 90, 150, 255), width=3)
    return Scene("media_room", [(wall, 0.2), (ground, 1.0), (fg, 1.45)], gy / h, (120, 160, 240), "dust_blue")


def scene_void_gold(W, H, rng):
    w, h = _dims(W, H)
    gy = int(h * 0.8)
    base = vgrad(w, h, [(0, (4, 4, 6)), (0.7, (14, 12, 12)), (1, (4, 4, 5))])
    add_glow(base, w / 2, h * 0.45, w * 0.7, (120, 90, 30), 70, 1.6)
    rays = blank(w, h)
    rd = ImageDraw.Draw(rays)
    for i in range(7):
        a = -0.5 + i / 6
        rd.polygon([(w / 2 + a * w * 0.06, 0), (w / 2 + a * w * 0.06 + 18, 0),
                    (w / 2 + a * w * 0.6 + 60, gy), (w / 2 + a * w * 0.6 - 60, gy)], fill=(255, 220, 150, 10))
    rays = rays.filter(ImageFilter.GaussianBlur(12))
    ground = blank(w, h)
    gd = ImageDraw.Draw(ground)
    gd.rectangle([0, gy, w, h], fill=(8, 8, 9, 255))
    add_glow(ground, w / 2, gy + 10, w * 0.38, (212, 167, 60), 140, 1.8)
    gd = ImageDraw.Draw(ground)
    gd.ellipse([w / 2 - w * 0.3, gy - 14, w / 2 + w * 0.3, gy + 40], outline=color("gold") + (200,), width=3)
    return Scene("void_gold", [(base, 0.05), (rays, 0.3), (ground, 1.0)], gy / h, (255, 210, 130), "gold_dust")


def scene_mountain_peak(W, H, rng):
    w, h = _dims(W, H)
    gy = int(h * 0.74)
    sky = vgrad(w, h, [(0, (22, 20, 52)), (0.35, (90, 50, 80)), (0.55, (220, 120, 60)), (0.7, (250, 190, 110)), (1, (40, 30, 40))])
    add_glow(sky, w * 0.5, h * 0.58, w * 0.4, (255, 220, 150), 200, 1.6)
    stars(sky, 60, rng, 0.25)

    def ridge(base_y, amp, col, rough):
        img = blank(w, h)
        dd = ImageDraw.Draw(img)
        pts = [(0, h)]
        x, y = 0, base_y
        while x <= w + 40:
            y = base_y - abs(math.sin(x / (w * 0.13) + rng.uniform(0, 0.4))) * amp - rng.uniform(0, rough)
            pts.append((x, y))
            x += rng.uniform(30, 70)
        pts.append((w, h))
        dd.polygon(pts, fill=col)
        return img

    far = ridge(h * 0.6, h * 0.12, (70, 50, 80, 255), 20)
    mid = ridge(h * 0.68, h * 0.1, (36, 26, 44, 255), 30)
    clouds = blank(w, h)
    cd = ImageDraw.Draw(clouds)
    for _ in range(40):
        cx, cy = rng.uniform(0, w), rng.uniform(h * 0.66, h * 0.76)
        r = rng.uniform(40, 120)
        cd.ellipse([cx - r * 1.8, cy - r * 0.5, cx + r * 1.8, cy + r * 0.5], fill=(240, 200, 190, 60))
    clouds = clouds.filter(ImageFilter.GaussianBlur(14))
    rock = blank(w, h)
    rk = ImageDraw.Draw(rock)
    rk.polygon([(w * 0.2, h), (w * 0.3, gy + 20), (w * 0.4, gy - 6), (w * 0.62, gy - 4), (w * 0.72, gy + 30), (w * 0.85, h)],
               fill=(14, 12, 16, 255))
    rk.line([(w * 0.4, gy - 6), (w * 0.62, gy - 4)], fill=(200, 140, 70, 255), width=3)
    return Scene("mountain_peak", [(sky, 0.03), (far, 0.2), (mid, 0.4), (clouds, 0.6), (rock, 1.0)], (gy - 5) / h,
                 (255, 200, 130), "embers")


def scene_ancient_desert(W, H, rng):
    w, h = _dims(W, H)
    gy = int(h * 0.8)
    sky = vgrad(w, h, [(0, (30, 22, 40)), (0.45, (160, 90, 50)), (0.65, (230, 160, 80)), (1, (60, 40, 30))])
    add_glow(sky, w * 0.3, h * 0.55, w * 0.35, (255, 210, 140), 180, 1.7)
    pyr = blank(w, h)
    pd = ImageDraw.Draw(pyr)
    for cx, s, col in ((w * 0.62, w * 0.28, (70, 44, 30, 255)), (w * 0.85, w * 0.18, (60, 38, 28, 255)), (w * 0.3, w * 0.14, (80, 50, 34, 255))):
        pd.polygon([(cx - s, gy - h * 0.06), (cx, gy - h * 0.06 - s * 0.95), (cx + s, gy - h * 0.06)], fill=col)
        pd.polygon([(cx, gy - h * 0.06 - s * 0.95), (cx + s, gy - h * 0.06), (cx + s * 0.2, gy - h * 0.06)], fill=(40, 26, 20, 255))
    dunes = blank(w, h)
    dd = ImageDraw.Draw(dunes)
    pts = [(0, h)] + [(x, gy - 30 - 30 * math.sin(x / 260)) for x in range(0, w + 40, 40)] + [(w, h)]
    dd.polygon(pts, fill=(110, 70, 40, 255))
    ground = blank(w, h)
    gd = ImageDraw.Draw(ground)
    gd.rectangle([0, gy, w, h], fill=(60, 40, 28, 255))
    gd.line([(0, gy), (w, gy)], fill=(200, 150, 80, 255), width=3)
    fg = blank(w, h)
    fd = ImageDraw.Draw(fg)
    for x in (w * 0.05, w * 0.95):   # pilar reruntuhan
        top = h * rng.uniform(0.3, 0.45)
        fd.rectangle([x - 50, top, x + 50, h], fill=(36, 24, 18, 255))
        fd.rectangle([x - 70, top - 30, x + 70, top], fill=(36, 24, 18, 255))
    return Scene("ancient_desert", [(sky, 0.03), (pyr, 0.25), (dunes, 0.55), (ground, 1.0), (fg, 1.4)], gy / h,
                 (255, 200, 130), "dust_warm")


def scene_street_night(W, H, rng):
    w, h = _dims(W, H)
    gy = int(h * 0.8)
    sky = vgrad(w, h, [(0, (8, 10, 20)), (0.7, (30, 30, 50)), (1, (10, 10, 14))])
    far = skyline(w, h, rng, gy - h * 0.12, h * 0.15, h * 0.4, (16, 18, 30, 255), (230, 190, 110), 0.25, (90, 180))
    houses = blank(w, h)
    hd = ImageDraw.Draw(houses)
    x = 0
    while x < w:
        bw = rng.uniform(w * 0.14, w * 0.22)
        top = gy - h * rng.uniform(0.18, 0.3)
        hd.rectangle([x, top, x + bw - 6, gy], fill=(22, 18, 18, 255))
        hd.polygon([(x - 10, top), (x + bw / 2, top - 60), (x + bw + 4, top)], fill=(40, 22, 20, 255))
        for k in range(2):
            wx = x + bw * (0.2 + 0.4 * k)
            hd.rectangle([wx, top + 40, wx + bw * 0.22, top + 110], fill=(230, 170, 80, 200))
        x += bw
    lamps = blank(w, h)
    for lx in (w * 0.15, w * 0.55, w * 0.9):
        add_glow(lamps, lx, gy - h * 0.25, 170, (255, 200, 120), 150)
        ld = ImageDraw.Draw(lamps)
        ld.line([(lx, gy), (lx, gy - h * 0.25)], fill=(20, 20, 22, 255), width=8)
        ld.ellipse([lx - 14, gy - h * 0.25 - 14, lx + 14, gy - h * 0.25 + 14], fill=(255, 220, 150, 255))
    ground = blank(w, h)
    gd = ImageDraw.Draw(ground)
    gd.rectangle([0, gy, w, h], fill=(14, 14, 18, 255))
    for lx in (w * 0.15, w * 0.55, w * 0.9):   # pantulan jalan basah
        gd.rectangle([lx - 12, gy + 10, lx + 12, h], fill=(120, 90, 50, 60))
    ground = ground.filter(ImageFilter.GaussianBlur(2))
    return Scene("street_night", [(sky, 0.03), (far, 0.25), (houses, 0.55), (lamps, 0.7), (ground, 1.0)], gy / h,
                 (255, 200, 120), "rain")


SCENES = {
    "city_night": scene_city_night,
    "library": scene_library,
    "strategy_room": scene_strategy_room,
    "media_room": scene_media_room,
    "void_gold": scene_void_gold,
    "mountain_peak": scene_mountain_peak,
    "ancient_desert": scene_ancient_desert,
    "street_night": scene_street_night,
}


def build_scene(name: str, W: int, H: int, cache_dir: Path | None = None, seed: int = 7) -> Scene:
    if name not in SCENES:
        raise KeyError(f"Scene tidak dikenal: {name}. Tersedia: {sorted(SCENES)}")
    rng = np.random.default_rng(seed + sum(map(ord, name)))
    if cache_dir:
        cache_dir.mkdir(parents=True, exist_ok=True)
        meta = cache_dir / f"{name}_{W}x{H}_{seed}.npz"
    sc = SCENES[name](W, H, _Rng(rng))
    return sc


class _Rng:
    """Adapter kecil agar API random mirip `random` namun deterministik via numpy."""

    def __init__(self, g):
        self.g = g

    def uniform(self, a, b):
        return float(self.g.uniform(a, b))

    def random(self):
        return float(self.g.random())

    def choice(self, seq):
        return seq[int(self.g.integers(0, len(seq)))]


# ================================================================ ikon overlay
def icon(name: str, size: int) -> Image.Image:
    s = size
    img = blank(s, s)
    d = ImageDraw.Draw(img)
    g = color("gold") + (255,)
    gl = color("gold_light") + (255,)
    lw = max(3, s // 28)
    if name == "brain":
        for k in range(2):
            cx = s * (0.38 + 0.24 * k)
            d.ellipse([cx - s * 0.22, s * 0.22, cx + s * 0.22, s * 0.72], outline=g, width=lw)
        for i in range(4):
            y = s * (0.32 + i * 0.1)
            d.arc([s * 0.22, y - s * 0.06, s * 0.5, y + s * 0.06], 200, 340, fill=gl, width=lw // 2 + 1)
            d.arc([s * 0.5, y - s * 0.06, s * 0.78, y + s * 0.06], 200, 340, fill=gl, width=lw // 2 + 1)
        d.line([(s * 0.5, s * 0.72), (s * 0.5, s * 0.86)], fill=g, width=lw)
    elif name == "chart_up":
        d.line([(s * 0.12, s * 0.85), (s * 0.9, s * 0.85)], fill=g, width=lw)
        for i, hh in enumerate((0.2, 0.32, 0.46, 0.62)):
            x = s * (0.18 + i * 0.18)
            d.rectangle([x, s * (0.85 - hh), x + s * 0.12, s * 0.85], fill=g)
        d.line([(s * 0.15, s * 0.6), (s * 0.4, s * 0.45), (s * 0.58, s * 0.5), (s * 0.85, s * 0.15)], fill=gl, width=lw)
        d.polygon([(s * 0.85, s * 0.1), (s * 0.9, s * 0.25), (s * 0.74, s * 0.2)], fill=gl)
    elif name == "eye":
        d.chord([s * 0.08, s * 0.25, s * 0.92, s * 0.95], 200, 340, fill=None, outline=g, width=lw)
        d.chord([s * 0.08, s * 0.05, s * 0.92, s * 0.75], 20, 160, fill=None, outline=g, width=lw)
        d.ellipse([s * 0.36, s * 0.34, s * 0.64, s * 0.62], fill=g)
        d.ellipse([s * 0.45, s * 0.42, s * 0.55, s * 0.52], fill=(10, 10, 12, 255))
    elif name == "chess_king":
        d.rectangle([s * 0.25, s * 0.82, s * 0.75, s * 0.92], fill=g)
        d.polygon([(s * 0.32, s * 0.82), (s * 0.4, s * 0.42), (s * 0.6, s * 0.42), (s * 0.68, s * 0.82)], fill=g)
        d.ellipse([s * 0.34, s * 0.3, s * 0.66, s * 0.46], fill=g)
        d.rectangle([s * 0.47, s * 0.08, s * 0.53, s * 0.3], fill=g)
        d.rectangle([s * 0.39, s * 0.14, s * 0.61, s * 0.2], fill=g)
    elif name == "crown":
        crown(d, s / 2, s * 0.55, s * 0.36, g)
    elif name == "puppet":
        d.line([(s * 0.2, s * 0.15), (s * 0.8, s * 0.15)], fill=g, width=lw)
        d.line([(s * 0.5, s * 0.08), (s * 0.5, s * 0.15)], fill=g, width=lw)
        for x, y in ((0.25, 0.45), (0.5, 0.35), (0.75, 0.45), (0.4, 0.8), (0.6, 0.8)):
            d.line([(s * x, s * 0.15), (s * x, s * y)], fill=gl, width=max(1, lw // 2))
        d.ellipse([s * 0.42, s * 0.3, s * 0.58, s * 0.46], fill=(240, 240, 240, 255))
        d.line([(s * 0.5, s * 0.46), (s * 0.5, s * 0.66)], fill=(240, 240, 240, 255), width=lw)
        d.line([(s * 0.25, s * 0.45), (s * 0.5, s * 0.52), (s * 0.75, s * 0.45)], fill=(240, 240, 240, 255), width=lw)
        d.line([(s * 0.4, s * 0.8), (s * 0.5, s * 0.66), (s * 0.6, s * 0.8)], fill=(240, 240, 240, 255), width=lw)
    elif name == "warning":
        d.polygon([(s * 0.5, s * 0.1), (s * 0.92, s * 0.88), (s * 0.08, s * 0.88)], outline=g, width=lw)
        d.line([(s * 0.5, s * 0.36), (s * 0.5, s * 0.64)], fill=g, width=lw * 2)
        d.ellipse([s * 0.46, s * 0.72, s * 0.54, s * 0.8], fill=g)
    elif name == "book":
        d.polygon([(s * 0.1, s * 0.25), (s * 0.5, s * 0.32), (s * 0.5, s * 0.85), (s * 0.1, s * 0.78)], outline=g, width=lw)
        d.polygon([(s * 0.9, s * 0.25), (s * 0.5, s * 0.32), (s * 0.5, s * 0.85), (s * 0.9, s * 0.78)], outline=g, width=lw)
    elif name == "coin":
        for i in range(4):
            y = s * (0.75 - i * 0.12)
            d.ellipse([s * 0.22, y - s * 0.08, s * 0.78, y + s * 0.08], fill=g, outline=(120, 90, 20, 255), width=2)
    elif name == "heart_lock":
        d.ellipse([s * 0.15, s * 0.2, s * 0.52, s * 0.55], fill=g)
        d.ellipse([s * 0.48, s * 0.2, s * 0.85, s * 0.55], fill=g)
        d.polygon([(s * 0.17, s * 0.45), (s * 0.83, s * 0.45), (s * 0.5, s * 0.88)], fill=g)
        d.rectangle([s * 0.4, s * 0.45, s * 0.6, s * 0.62], fill=(10, 10, 12, 255))
    else:
        raise KeyError(f"Ikon tidak dikenal: {name}")
    return img


ICONS = ["brain", "chart_up", "eye", "chess_king", "crown", "puppet", "warning", "book", "coin", "heart_lock"]


def logo_card(W: int, H: int) -> Image.Image:
    """End card brand: mahkota + RUANG GENESIS + tagline (transparan)."""
    img = blank(W, H)
    d = ImageDraw.Draw(img)
    cx, cy = W / 2, H * 0.44
    s = min(W, H)
    crown(d, cx, cy - s * 0.17, s * 0.07, color("gold_light") + (255,))
    d.text((cx, cy), "RUANG", font=font("title", int(s * 0.085)), fill=color("gold") + (255,), anchor="mm")
    d.text((cx, cy + s * 0.11), "GENESIS", font=font("title", int(s * 0.12)), fill=color("gold_light") + (255,), anchor="mm")
    d.line([(cx - s * 0.3, cy + s * 0.2), (cx + s * 0.3, cy + s * 0.2)], fill=color("gold") + (255,), width=3)
    d.text((cx, cy + s * 0.25), "Baca lebih dalam. Lihat lebih jauh.", font=font("body", int(s * 0.042)),
           fill=color("white") + (255,), anchor="mm")
    return img


if __name__ == "__main__":   # pratinjau semua scene
    import argparse
    ap = argparse.ArgumentParser(description="Pratinjau latar prosedural 2D (cadangan bila Blender tidak tersedia) "
                                             "& grafis brand. Latar produksi utama: scripts/blender/render_env.py.")
    ap.add_argument("out", nargs="?", default="scene_preview", help="folder keluaran pratinjau .jpg")
    ap.add_argument("--only", default=None, help="nama scene dipisah koma (default: semua)")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for n in (a.only.split(",") if a.only else SCENES):
        sc = build_scene(n, 540, 960)
        w, h = sc.layers[0][0].size
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 255))
        for im, _ in sc.layers:
            canvas.alpha_composite(im)
        canvas.convert("RGB").save(out / f"{n}.jpg", quality=85)
        print("ok", n)
