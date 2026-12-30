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
    """Pita gelap lembut di belakang teks agar terbaca di atas latar apa pun."""
    W = img.width
    lay = Image.new("L", (W, max(1, int(y1 - y0))), 0)
    h = lay.height
    for yy in range(h):
        e = max(0.0, math.sin(math.pi * yy / max(1, h - 1))) ** 0.6   # sin(pi) bisa -1e-16 -> pangkat pecahan kompleks
        lay.paste(int(strength * e * k), (0, yy, W, yy + 1))
    band = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    band.putalpha(lay)
    img.alpha_composite(band, (0, int(y0)))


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
        y0 = H * 0.065                                   # sedikit lebih tinggi: ruang kepala tokoh di shot medium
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
