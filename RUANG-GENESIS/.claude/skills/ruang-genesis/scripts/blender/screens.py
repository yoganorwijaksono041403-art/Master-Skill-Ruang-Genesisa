"""Tekstur layar/peta/hologram untuk lingkungan (PIL). Data peta: Natural Earth via world.geo.json (domain publik)."""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[5]
FONTS = REPO / "assets" / "fonts"
GEO = REPO / "assets" / "cache" / "data" / "countries.geo.json"


def _font(name, size):
    for f in (FONTS / name, Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        try:
            return ImageFont.truetype(str(f), size)
        except OSError:
            continue
    return ImageFont.load_default()


def world_map(path, w=2048, h=1024, land=(212, 167, 60), glow=True, grid=True, bg=(4, 6, 10)):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    if grid:
        for lon in range(-180, 181, 15):
            x = (lon + 180) / 360 * w
            d.line([(x, 0), (x, h)], fill=(30, 26, 18), width=1)
        for lat in range(-90, 91, 15):
            y = (90 - lat) / 180 * h
            d.line([(0, y), (w, y)], fill=(30, 26, 18), width=1)
    geo = json.loads(GEO.read_text())
    lay = Image.new("RGB", (w, h), (0, 0, 0))
    ld = ImageDraw.Draw(lay)
    P = lambda c: ((c[0] + 180) / 360 * w, (90 - c[1]) / 180 * h)
    for f in geo["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = [P(c) for c in poly[0]]
            if len(ring) > 2:
                ld.polygon(ring, fill=tuple(int(c * 0.55) for c in land), outline=land)
    if glow:
        im = Image.composite(im, im, Image.new("L", (w, h), 255))
        g = lay.filter(ImageFilter.GaussianBlur(6))
        im = Image.blend(im, Image.eval(g, lambda v: min(255, v * 2)), 0.5)
        im.paste(lay, (0, 0), lay.convert("L").point(lambda v: 255 if v > 10 else 0))
    rnd = random.Random(3)
    d = ImageDraw.Draw(im)
    cities = [(-74, 40.7), (-0.1, 51.5), (2.3, 48.8), (139.7, 35.7), (116.4, 39.9), (106.8, -6.2), (103.8, 1.35),
              (55.3, 25.2), (37.6, 55.7), (-46.6, -23.5), (151.2, -33.9), (77.2, 28.6), (28.0, -26.2), (-118.2, 34.0)]
    pts = [P(c) for c in cities]
    for i, a in enumerate(pts):
        b = pts[(i * 5 + 3) % len(pts)]
        mid = ((a[0] + b[0]) / 2, min(a[1], b[1]) - abs(a[0] - b[0]) * 0.18)
        arc = [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * mid[0] + t * t * b[0],
                (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * mid[1] + t * t * b[1]) for t in [k / 40 for k in range(41)]]
        d.line(arc, fill=(255, 214, 120), width=2)
    for x, y in pts:
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 236, 180))
        d.ellipse([x - 14, y - 14, x + 14, y + 14], outline=(212, 167, 60), width=2)
    im.save(path)
    return path


def chart(path, w=1600, h=900, up=True, seed=1, title="MARKET", accent=(40, 220, 120), candles=True):
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), (6, 9, 14))
    d = ImageDraw.Draw(im)
    for i in range(1, 10):
        d.line([(0, h * i / 10), (w, h * i / 10)], fill=(20, 30, 40), width=1)
        d.line([(w * i / 10, 0), (w * i / 10, h)], fill=(20, 30, 40), width=1)
    v = h * (0.75 if up else 0.3)
    prev = v
    n = 60
    for i in range(n):
        drift = (-1 if up else 1) * h * 0.008
        v = min(h * 0.9, max(h * 0.12, v + drift + rnd.gauss(0, h * 0.025)))
        x = 60 + i * (w - 120) / n
        if candles:
            o, c = prev, v
            col = (40, 220, 120) if c < o else (230, 60, 60)
            hi, lo = min(o, c) - rnd.uniform(5, 30), max(o, c) + rnd.uniform(5, 30)
            d.line([(x, hi), (x, lo)], fill=col, width=2)
            d.rectangle([x - 7, min(o, c), x + 7, max(o, c) + 2], fill=col)
        prev = v
    pts = []
    vv = h * (0.75 if up else 0.3)
    rnd2 = random.Random(seed + 9)
    for i in range(n):
        vv = min(h * 0.9, max(h * 0.12, vv + (-1 if up else 1) * h * 0.008 + rnd2.gauss(0, h * 0.012)))
        pts.append((60 + i * (w - 120) / n, vv))
    glow = Image.new("RGB", (w, h))
    ImageDraw.Draw(glow).line(pts, fill=accent, width=10)
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(12)), 0.35)
    d = ImageDraw.Draw(im)
    d.line(pts, fill=tuple(min(255, c + 60) for c in accent), width=4)
    d.text((40, 30), title, font=_font("Oswald-Bold.ttf", 56), fill=(230, 230, 235))
    d.text((w - 360, 34), ("▲ +" if up else "▼ -") + f"{rnd.uniform(1, 9):.2f}%", font=_font("Oswald-Bold.ttf", 52),
           fill=(40, 220, 120) if up else (230, 60, 60))
    im.save(path)
    return path


def news(path, w=1600, h=900, headline="BREAKING NEWS", seed=2):
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), (10, 14, 30))
    d = ImageDraw.Draw(im)
    for i in range(h):
        c = int(14 + 30 * i / h)
        d.line([(0, i), (w, i)], fill=(c // 2, c // 2, c + 20))
    # panel peta dunia (bukan placeholder bulat) + grafik batang opini di kiri
    import tempfile
    import os
    tmp = os.path.join(tempfile.gettempdir(), f"rg_news_map_{w}.png")
    if not os.path.exists(tmp):
        world_map(tmp, w=1400, h=700, land=(90, 150, 230), glow=True, grid=True, bg=(8, 14, 34))
    mp = Image.open(tmp).convert("RGB").resize((int(w * 0.52), int(h * 0.52)))
    im.paste(mp, (int(w * 0.44), int(h * 0.12)))
    d.rectangle([w * 0.44, h * 0.12, w * 0.44 + mp.width, h * 0.12 + mp.height], outline=(90, 150, 230), width=3)
    for k in range(6):
        bw = w * 0.3 * (0.35 + 0.65 * rnd.random())
        y = h * 0.2 + k * h * 0.075
        d.rectangle([40, y, 40 + bw, y + h * 0.045], fill=(40 + 20 * k, 90, 170))
        d.text((50 + bw, y - 4), f"{int(bw / (w * 0.3) * 100)}%", font=_font("Oswald-Medium.ttf", 34), fill=(220, 225, 240))
    d.rectangle([0, h * 0.72, w, h * 0.86], fill=(180, 20, 30))
    d.text((40, h * 0.735), headline, font=_font("Oswald-Bold.ttf", 86), fill=(255, 255, 255))
    d.rectangle([0, h * 0.86, w, h], fill=(16, 16, 20))
    d.text((40, h * 0.885), "LIVE  •  BREAKING  •  ANALISIS  •  OPINI  •  NARASI", font=_font("Oswald-Medium.ttf", 48),
           fill=(230, 200, 120))
    d.rectangle([40, 40, 200, 100], fill=(200, 20, 30))
    d.text((62, 44), "LIVE", font=_font("Oswald-Bold.ttf", 48), fill=(255, 255, 255))
    im.save(path)
    return path


def brain_holo(path, w=1200, h=1200):
    im = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    cx, cy = w / 2, h / 2
    nodes = []
    for i in range(420):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0, 1) ** 0.5
        x = cx + math.cos(a) * r * w * 0.38
        y = cy + math.sin(a) * r * h * 0.3 - abs(math.cos(a)) * 30
        nodes.append((x, y))
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:i + 4]:
            if math.dist(a, b) < 120:
                d.line([a, b], fill=(60, 150, 255), width=1)
    for x, y in nodes:
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(150, 210, 255))
    d.line([(cx, cy - h * 0.3), (cx, cy + h * 0.3)], fill=(90, 170, 255), width=3)
    im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(8)), 0.4)
    im.save(path)
    return path


def wall_text(path, text, w=1600, h=400, color=(212, 167, 60)):
    im = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(im)
    size = int(h * 0.55)
    f = _font("Cinzel-Bold.ttf", size)
    while size > 10 and d.textlength(text, font=f) > w * 0.9:     # pas di lebar kanvas (tidak terpotong)
        size = int(size * 0.92)
        f = _font("Cinzel-Bold.ttf", size)
    d.text((w / 2, h / 2), text, font=f, fill=color, anchor="mm")
    im.save(path)
    return path
