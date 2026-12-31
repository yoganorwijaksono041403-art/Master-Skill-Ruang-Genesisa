"""RUANG GENESIS — Lapisan grafis per shot (motion graphics, infografis, linimasa, gambar produk).

Dipanggil oleh render_video.shot_frame untuk setiap frame. Semua elemen dianimasikan (muncul bertahap dengan
easing, angka menghitung naik, linimasa terisi), BUKAN gambar statis. Warna brand: hitam / emas / putih.

Tipe (lihat schemas/shot.schema.json -> overlay):
  caption  : judul/kutipan besar di sepertiga atas            {text, position?, at?}
  stat     : angka besar + label, menghitung naik bila numerik {value, label, source?, at?}
  list     : poin-poin muncul satu per satu                     {items[], at?}
  timeline : garis waktu dengan titik, terisi sampai 'active'   {points[{label, note?}], active?, at?}
  image    : gambar milik pengguna (produk/buku), masuk dengan skala & bayangan {path, scale?, position?, at?}
  + chapter, kinetic, icon, icons, chat, versus, swap: lihat mograph.py (tersinkron kata narasi lewat at_word)
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from common import clamp, color, ease_in_out, font
import mograph as MG
import dust_graphics as DG
import story_graphics as SG

MOGRAPH = {"chapter": MG.chapter, "kinetic": MG.kinetic, "icon": MG.icon, "icons": MG.icons, "chat": MG.chat,
           "versus": MG.versus, "swap": MG.swap, "race": MG.race, "photo": MG.photo, "ekg": MG.ekg, "lifeline": MG.lifeline, "arsip": MG.arsip, "flash": MG.flash, "tag": MG.tag, **SG.STORY, **DG.DUST}

GOLD, GOLD_L, WHITE, BLACK = color("gold"), color("gold_light"), color("white"), color("black")


def _k(tl, at, dur=0.45):
    return ease_in_out(clamp((tl - at) / dur))


def _panel(img, box, alpha):
    """Panel kaca gelap berlist emas (dibuat di layer terpisah lalu di-composite)."""
    x0, y0, x1, y1 = (int(v) for v in box)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0, y0, x1, y1], radius=int((y1 - y0) * 0.12), fill=BLACK + (int(170 * alpha),))
    d.rounded_rectangle([x0, y0, x1, y1], radius=int((y1 - y0) * 0.12), outline=GOLD + (int(220 * alpha),),
                        width=max(2, img.width // 400))
    img.alpha_composite(lay)


def _text_center(d, cx, y, txt, f, fill):
    w = d.textlength(txt, font=f)
    d.text((cx - w / 2, y), txt, font=f, fill=fill)
    return w


def _fit_font(d, txt, kind, size, max_w):
    f = font(kind, size)
    w = d.textlength(txt, font=f)
    if w > max_w:
        f = font(kind, max(10, int(size * max_w / w)))
    return f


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


def _y_for(pos, H):
    return {"top": 0.09, "upper": 0.17, "center": 0.38, "lower": 0.55}.get(pos or "top", 0.09) * H


def caption(img, ov, tl, W, H):
    k = _k(tl, float(ov.get("at", 0.15)))
    if ov.get("until") is not None:
        k *= 1 - _k(tl, float(ov["until"]) - 0.3, 0.3)
    if k <= 0:
        return
    d = ImageDraw.Draw(img)
    f = font("title", int(W * 0.062))
    lines = _wrap(d, ov.get("text", ""), f, W * 0.82)[:3]
    lh = int(W * 0.075)
    y = _y_for(ov.get("position"), H) - (1 - k) * W * 0.03
    _panel(img, (W * 0.06, y - lh * 0.35, W * 0.94, y + lh * len(lines) + lh * 0.15), k)
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        _text_center(d, W / 2, y + i * lh, ln, f, GOLD_L + (int(255 * k),))


_NUM = re.compile(r"^([^\d\-]*)(-?[\d.,]+)(.*)$")


def stat(img, ov, tl, W, H):
    k = _k(tl, float(ov.get("at", 0.2)), 0.35)
    if k <= 0:
        return
    val = str(ov.get("value", ""))
    m = _NUM.match(val)
    if m and m.group(2).replace(".", "").replace(",", "").isdigit():      # angka menghitung naik
        raw = m.group(2)
        num = float(raw.replace(".", "").replace(",", "."))
        cnt = ease_in_out(clamp((tl - float(ov.get("at", 0.2))) / 1.2)) * num
        digits = raw.replace(".", "").replace(",", "")
        shown = f"{int(round(cnt)):,}".replace(",", ".") if "," not in raw and len(digits) > 3 else (
            f"{cnt:.{len(raw.split(',')[1])}f}".replace(".", ",") if "," in raw else str(int(round(cnt))))
        val = m.group(1) + shown + m.group(3)
    d = ImageDraw.Draw(img)
    y = _y_for(ov.get("position", "upper"), H)
    _panel(img, (W * 0.12, y - W * 0.02, W * 0.88, y + W * 0.34), k)
    d = ImageDraw.Draw(img)
    f = _fit_font(d, val, "title", int(W * 0.15), W * 0.7)
    _text_center(d, W / 2, y, val, f, GOLD + (int(255 * k),))
    fl = font("body", int(W * 0.042))
    for i, ln in enumerate(_wrap(d, ov.get("label", ""), fl, W * 0.68)[:2]):
        _text_center(d, W / 2, y + W * 0.18 + i * W * 0.05, ln, fl, WHITE + (int(255 * k),))
    if ov.get("source"):
        fs = font("body", int(W * 0.022))
        _text_center(d, W / 2, y + W * 0.295, "Sumber: " + ov["source"][:80], fs, (200, 196, 186, int(200 * k)))


def list_(img, ov, tl, W, H):
    raw = ov.get("items", [])
    at = float(ov.get("at", 0.2))
    # butir boleh {text, at|at_word}: muncul tepat saat katanya diucapkan (diselesaikan render_video.resolve_sync)
    items = [it["text"] if isinstance(it, dict) else it for it in raw]
    item_at = [float(it["at"]) if isinstance(it, dict) and "at" in it else at + 0.25 + i * 0.6
               for i, it in enumerate(raw)]
    if tl < at:
        return
    if ov.get("until") is not None and tl > float(ov["until"]):
        return
    y0 = _y_for(ov.get("position", "upper"), H)
    lh = W * 0.085
    _panel(img, (W * 0.08, y0 - lh * 0.4, W * 0.92, y0 + lh * len(items) + lh * 0.05), _k(tl, at))
    d = ImageDraw.Draw(img)
    f = font("body", int(W * 0.05))
    for i, it in enumerate(items):
        k = _k(tl, item_at[i], 0.3)
        if k <= 0:
            continue
        y = y0 + i * lh
        x = W * 0.14 - (1 - k) * W * 0.05
        d.ellipse([x, y + lh * 0.22, x + W * 0.022, y + lh * 0.22 + W * 0.022], fill=GOLD + (int(255 * k),))
        txt = it if d.textlength(it, font=f) < W * 0.68 else it[:34] + "…"
        d.text((x + W * 0.045, y), txt, font=f, fill=WHITE + (int(255 * k),))


def timeline(img, ov, tl, W, H):
    pts = ov.get("points", [])
    if not pts:
        return
    at = float(ov.get("at", 0.2))
    k0 = _k(tl, at)
    if k0 <= 0:
        return
    active = int(ov.get("active", len(pts) - 1))
    y = _y_for(ov.get("position", "upper"), H) + W * 0.12
    x0, x1 = W * 0.1, W * 0.9
    _panel(img, (W * 0.05, y - W * 0.13, W * 0.95, y + W * 0.17), k0)
    d = ImageDraw.Draw(img)
    lw = max(3, W // 220)
    d.line([(x0, y), (x1, y)], fill=(90, 86, 78, int(255 * k0)), width=lw)
    n = len(pts)
    xs = [x0 + (x1 - x0) * (i / (n - 1) if n > 1 else 0.5) for i in range(n)]
    fill_k = ease_in_out(clamp((tl - at) / (0.6 + 0.45 * active)))
    xe = x0 + (xs[active] - x0) * fill_k
    d.line([(x0, y), (xe, y)], fill=GOLD + (255,), width=lw + 1)
    fl = font("body", int(W * 0.036))
    fn = font("body", int(W * 0.026))
    for i, (x, p) in enumerate(zip(xs, pts)):
        on = x <= xe + 1
        r = W * (0.018 if i != active else 0.026)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(GOLD if on else (60, 58, 54)) + (int(255 * k0),),
                  outline=GOLD_L + (int(255 * k0),), width=2)
        lab = p["label"]
        f = _fit_font(d, lab, "body", int(W * 0.036), (x1 - x0) / max(1, n) * 0.9)
        ty = y - W * 0.085
        _text_center(d, x, ty, lab, f, (WHITE if on else (150, 146, 138)) + (int(255 * k0),))
        if p.get("note") and i == active:
            _text_center(d, W / 2, y + W * 0.095, p["note"][:60], fn, GOLD_L + (int(255 * fill_k),))


@lru_cache(maxsize=8)
def _load(path: str):
    im = Image.open(path).convert("RGBA")
    sh = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: int(v * 0.55))
    sh.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (40, 55), a)
    return im, sh.filter(ImageFilter.GaussianBlur(18))


def image(img, ov, tl, W, H, project_dir=None):
    p = Path(ov["path"])
    if not p.is_absolute() and project_dir:
        p = Path(project_dir) / p
    if not p.exists():
        return
    k = _k(tl, float(ov.get("at", 0.2)), 0.6)
    if k <= 0:
        return
    im, sh = _load(str(p))
    target_w = W * float(ov.get("scale", 0.55)) * (0.85 + 0.15 * k)
    s = target_w / im.width
    rim = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    rsh = sh.resize((max(1, int(sh.width * s)), max(1, int(sh.height * s))), Image.BILINEAR)
    float_y = (tl * 0.6) % 6.283
    import math
    cy = _y_for(ov.get("position", "center"), H) + rim.height / 2 + math.sin(float_y) * H * 0.004
    x, y = int(W / 2 - rim.width / 2), int(cy - rim.height / 2 + (1 - k) * H * 0.04)
    if k < 1:
        rim.putalpha(rim.split()[3].point(lambda v: int(v * k)))
        rsh.putalpha(rsh.split()[3].point(lambda v: int(v * k)))
    img.alpha_composite(rsh, (x - int(40 * s), y - int(40 * s)))
    img.alpha_composite(rim, (x, y))


# ============================================================== sequence (animasi 3D hasil render)
@lru_cache(maxsize=1)
def _seq_files(path: str):
    d = Path(path)
    return tuple(sorted(str(f) for f in d.glob("*.png")))


@lru_cache(maxsize=12)
def _seq_frame(path: str, w: int, h: int, mode: str, scale: float):
    im = Image.open(path).convert("RGBA")
    if mode == "full":                               # cover: isi penuh frame, potong tepi
        s = max(w / im.width, h / im.height)
    else:
        s = w * scale / im.width
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def sequence(img, ov, tl, W, H, project_dir=None):
    """Animasi 3D pra-render (folder PNG berurutan, mis. dari Blender) yang diputar sinkron dengan shot.
    ov: path (folder), fps (15), at/at_word, until/until_word, loop (false = tahan frame terakhir),
    mode 'full' (layar penuh di belakang grafis lain) | 'object' (objek melayang: scale, position),
    zoom (0..0.15: dorongan kamera pelan sepanjang klip), fade (detik)."""
    p = Path(ov["path"])
    if not p.is_absolute() and project_dir:
        p = Path(project_dir) / p
    files = _seq_files(str(p))
    if not files:
        return
    at = float(ov.get("at", 0.0))
    fade = float(ov.get("fade", 0.35))
    k = 1.0 if at <= 0 else (_k(tl, at, fade) if fade > 0 else float(tl >= at))
    if ov.get("until") is not None:
        k *= 1 - _k(tl, float(ov["until"]) - fade, fade)
    if k <= 0:
        return
    fps = float(ov.get("fps", 15))
    fi = max(0.0, tl - at) * fps
    i = int(fi)
    i = i % len(files) if ov.get("loop") else min(i, len(files) - 1)
    mode = ov.get("mode", "full")
    fr = _seq_frame(files[i], W, H, mode, float(ov.get("scale", 0.6)))
    if ov.get("interp") and i + 1 < len(files):     # paduan dua frame terdekat (gerak halus, alfa tetap utuh)
        u = fi - int(fi)
        if u > 0.02:
            fr = Image.blend(fr, _seq_frame(files[i + 1], W, H, mode, float(ov.get("scale", 0.6))), u)
    z = 1.0 + float(ov.get("zoom", 0.0)) * clamp((tl - at) / max(0.5, len(files) / fps))
    if z > 1.0005:
        fr = fr.resize((int(fr.width * z), int(fr.height * z)), Image.BILINEAR)
    if k < 1:
        fr = fr.copy()
        fr.putalpha(fr.split()[3].point(lambda v: int(v * k)))
    if mode == "full":
        x, y = (W - fr.width) // 2, (H - fr.height) // 2
    else:
        x = int(W / 2 - fr.width / 2)
        y = int(_y_for(ov.get("position", "center"), H) + (1 - k) * H * 0.03)
    img.alpha_composite(fr, (x, y)) if x >= 0 and y >= 0 else img.paste(fr, (x, y), fr)


def draw_overlays(frame_rgb, sh, tl, W, H, project_dir=None):
    ovs = sh.get("overlay") or []
    if not ovs:
        return frame_rgb
    full = frame_rgb.convert("RGBA")
    from common import ui_unit
    U = int(round(ui_unit(W, H)))
    X0 = (W - U) // 2
    img = full.crop((X0, 0, X0 + U, H)) if U < W else full       # kolom UI di tengah (16:9 & 1:1)
    W = U
    for ov in ovs:
        t = ov.get("type")
        if t == "caption":
            caption(img, ov, tl, W, H)
        elif t == "stat":
            stat(img, ov, tl, W, H)
        elif t == "list":
            list_(img, ov, tl, W, H)
        elif t == "timeline":
            timeline(img, ov, tl, W, H)
        elif t == "clip":
            SG.clip(img, ov, tl, W, H, project_dir)
        elif t == "photo" and ov.get("path") and not ov.get("items"):     # foto layar penuh; dengan items = kartu foto (mograph)
            SG.photo(img, ov, tl, W, H, project_dir)
        elif t == "crumble":
            DG.crumble(img, ov, tl, W, H, project_dir)
        elif t == "image":
            image(img, ov, tl, W, H, project_dir)
        elif t == "sequence":
            sequence(img, ov, tl, W, H, project_dir)
        elif t in MOGRAPH:
            MOGRAPH[t](img, ov, tl, W, H)
    if img is not full:
        full.paste(img, (X0, 0))
    return full.convert("RGB")
