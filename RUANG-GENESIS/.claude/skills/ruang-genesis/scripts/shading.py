"""RUANG GENESIS — Material & cloth shading (kostum realistis).

Mengubah bidang datar menjadi kain bervolume:
  - volume / ambient occlusion tepi (bentuk membulat, bukan stiker datar)
  - cahaya kunci global dari kiri-atas + gradasi lokal per bagian
  - kilap material (wol lembut, satin, kulit mengilap, logam, emas)
  - pantulan rim hangat di sisi gelap
  - tekstur serat halus (noise / twill / rajut) yang menempel pada bagian
  - lapisan lipatan & bayangan lembut (folds, contact shadow) yang dipotong ke siluet

Semua deterministik (tanpa random per frame) agar tidak berkedip di video.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

LIGHT = (-0.55, -0.835)          # arah MENUJU sumber cahaya (kiri-atas layar)

# amb   : kecerahan dasar di tepi/bayangan      vol  : tambahan kecerahan di tengah bentuk
# dir   : kekuatan arah cahaya                   round: lebar pembulatan tepi (unit karakter)
# sheen : kekuatan kilap, sp: ketajaman kilap    tex  : amplitudo serat noise
# weave : 'twill' | 'knit' | 'rib' | None        bounce: pantulan rim di sisi gelap
MATERIALS: dict[str, dict] = {
    "wool":    dict(amb=0.62, vol=0.40, dir=0.20, round=1.6, sheen=0.13, sp=2.2, tex=0.030, weave="twill", wv=0.018, bounce=0.30),
    "twill":   dict(amb=0.62, vol=0.40, dir=0.22, round=1.5, sheen=0.08, sp=2.0, tex=0.035, weave="twill", wv=0.035, bounce=0.25),
    "cotton":  dict(amb=0.64, vol=0.38, dir=0.20, round=1.5, sheen=0.05, sp=1.6, tex=0.030, weave=None, bounce=0.20),
    "drape":   dict(amb=0.60, vol=0.42, dir=0.22, round=2.0, sheen=0.07, sp=1.8, tex=0.020, weave=None, bounce=0.22),
    "satin":   dict(amb=0.55, vol=0.45, dir=0.25, round=1.6, sheen=0.32, sp=3.2, tex=0.010, weave=None, bounce=0.30),
    "knit":    dict(amb=0.64, vol=0.38, dir=0.18, round=1.8, sheen=0.04, sp=1.5, tex=0.045, weave="knit", wv=0.04, bounce=0.18),
    "denim":   dict(amb=0.60, vol=0.42, dir=0.22, round=1.4, sheen=0.06, sp=1.8, tex=0.06, weave="twill", wv=0.06, bounce=0.20),
    "canvas":  dict(amb=0.62, vol=0.40, dir=0.22, round=1.4, sheen=0.05, sp=1.6, tex=0.05, weave="rib", wv=0.035, bounce=0.18),
    "leather": dict(amb=0.50, vol=0.50, dir=0.25, round=1.2, sheen=0.38, sp=5.0, tex=0.015, weave=None, bounce=0.35),
    "skin":    dict(amb=0.55, vol=0.45, dir=0.20, round=1.3, sheen=0.20, sp=4.0, tex=0.0, weave=None, bounce=0.40),
    "felt":    dict(amb=0.58, vol=0.42, dir=0.22, round=1.4, sheen=0.10, sp=2.0, tex=0.030, weave=None, bounce=0.30),
    "plastic": dict(amb=0.55, vol=0.45, dir=0.25, round=1.6, sheen=0.45, sp=6.0, tex=0.0, weave=None, bounce=0.30),
    "metal":   dict(amb=0.40, vol=0.55, dir=0.35, round=1.4, sheen=0.60, sp=4.5, tex=0.008, weave=None, bounce=0.45),
    "gold":    dict(amb=0.58, vol=0.42, dir=0.30, round=0.7, sheen=0.70, sp=4.0, tex=0.0, weave=None, bounce=0.20,
                    sheen_col=(255, 242, 196)),
}

_NOISE: np.ndarray | None = None


def _noise_tile() -> np.ndarray:
    global _NOISE
    if _NOISE is None:
        rng = np.random.default_rng(20251215)
        n = rng.standard_normal((256, 256)).astype(np.float32)
        img = Image.fromarray(np.clip(n * 40 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
        _NOISE = (np.asarray(img, np.float32) - 128) / 22.0
    return _NOISE


def _noise(h: int, w: int) -> np.ndarray:
    t = _noise_tile()
    return np.tile(t, (h // t.shape[0] + 1, w // t.shape[1] + 1))[:h, :w]


def _lum(c) -> float:
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def shaded_fill(pen, draw_mask, pts_units, pad_units, col, mat):
    """draw_mask(d, P) menggambar bentuk putih pada mask L; P memetakan unit->piksel lokal."""
    M = MATERIALS.get(mat) if isinstance(mat, str) else mat
    s = pen.s
    img = pen.img
    q = [pen.P(p) for p in pts_units]
    pad = pad_units * s + 2
    x0 = int(max(0, min(p[0] for p in q) - pad))
    y0 = int(max(0, min(p[1] for p in q) - pad))
    x1 = int(min(img.width, max(p[0] for p in q) + pad + 1))
    y1 = int(min(img.height, max(p[1] for p in q) + pad + 1))
    w, h = x1 - x0, y1 - y0
    if w <= 1 or h <= 1:
        return
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    ox, oy = pen.o[0] - x0, pen.o[1] - y0
    draw_mask(d, lambda p: (ox + p[0] * s, oy + p[1] * s))
    m = np.asarray(mask, np.float32) / 255.0
    tot = float(m.sum())
    if tot < 1:
        return
    r = max(1.0, M["round"] * s)
    bl = np.asarray(mask.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255.0
    vol = np.clip((bl - 0.5) * 2.2, 0.0, 1.0) ** 0.6
    xs = (np.arange(w, dtype=np.float32) + x0 - pen.o[0]) / s       # koordinat unit karakter
    ys = (np.arange(h, dtype=np.float32) + y0 - pen.o[1]) / s
    cx = float((m.sum(0) * xs).sum() / tot)
    cy = float((m.sum(1) * ys).sum() / tot)
    ext = max(w, h) / s / 2 + 1e-3
    lx, ly = LIGHT
    gL = ((xs[None, :] - cx) * lx + (ys[:, None] - cy) * ly) / ext
    gc = pen.gc
    gG = ((xs[None, :] - gc[0]) * lx + (ys[:, None] - gc[1]) * ly) / 34.0
    g = np.clip(0.5 * gL + 0.5 * gG, -1.0, 1.0)
    k = M["amb"] + M["vol"] * vol + M["dir"] * g
    if M.get("tex"):
        k = k * (1 + M["tex"] * _noise(h, w))
    wv = M.get("weave")
    if wv:
        X, Y = xs[None, :], ys[:, None]
        if wv == "twill":
            pat = np.sin((X + Y) * (2 * math.pi / 0.55))
        elif wv == "knit":
            pat = np.sin(X * (2 * math.pi / 0.7)) * np.sin(Y * (2 * math.pi / 0.9))
        else:
            pat = np.sin(Y * (2 * math.pi / 0.5))
        k = k * (1 + M["wv"] * pat)
    base = np.array(col[:3], np.float32)
    rgb = base[None, None, :] * k[..., None]
    # kain gelap tetap terbaca: angkat sedikit dengan warna netral
    if _lum(col) < 45:
        rgb += (18.0 * (vol * 0.6 + 0.4 * np.clip(g + 0.2, 0, 1)))[..., None] * np.array([1.0, 1.0, 1.08], np.float32)
    spec = np.clip((g + 0.35) / 1.35, 0, 1) ** M["sp"] * (0.35 + 0.65 * vol) * M["sheen"]
    sc = M.get("sheen_col") or ((175, 178, 192) if _lum(col) < 70 else (255, 252, 245))
    rgb += spec[..., None] * np.array(sc, np.float32)[None, None, :]
    if M.get("bounce"):
        edge = (1 - vol) ** 3 * np.clip(-g + 0.1, 0, 1) * M["bounce"]
        rgb += edge[..., None] * np.array(pen.bounce_rgb, np.float32)[None, None, :]
    a = (m * (col[3] if len(col) > 3 else 255)).astype(np.uint8)
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), a])
    img.alpha_composite(Image.fromarray(out, "RGBA"), (x0, y0))


# ------------------------------------------------------------------ lapisan lipatan lembut
class SoftFX:
    """Goresan lipatan/bayangan lembut: dikumpulkan, diblur, dipotong ke siluet saat ini."""

    def __init__(self, pen):
        self.pen = pen
        self.ops: dict[str, list] = {"dark": [], "light": []}

    def stroke(self, pts, width, alpha, kind="dark"):
        self.ops[kind].append(("line", pts, width, alpha))

    def blob(self, c, rx, ry, alpha, kind="dark"):
        self.ops[kind].append(("ellipse", c, rx, ry, alpha))

    def poly(self, pts, alpha, kind="dark"):
        self.ops[kind].append(("poly", pts, alpha))

    def flush(self, blur=0.45):
        pen = self.pen
        s, img = pen.s, pen.img
        for kind, base in (("dark", (0, 0, 0)), ("light", (255, 250, 238))):
            ops = self.ops[kind]
            if not ops:
                continue
            pts = []
            for op in ops:
                if op[0] == "line" or op[0] == "poly":
                    pts += list(op[1])
                else:
                    c, rx, ry = op[1], op[2], op[3]
                    pts += [(c[0] - rx, c[1] - ry), (c[0] + rx, c[1] + ry)]
            q = [pen.P(p) for p in pts]
            pad = (blur * 3 + 3) * s
            x0 = int(max(0, min(p[0] for p in q) - pad)); y0 = int(max(0, min(p[1] for p in q) - pad))
            x1 = int(min(img.width, max(p[0] for p in q) + pad)); y1 = int(min(img.height, max(p[1] for p in q) + pad))
            if x1 - x0 < 2 or y1 - y0 < 2:
                ops.clear()
                continue
            lay = Image.new("L", (x1 - x0, y1 - y0), 0)
            d = ImageDraw.Draw(lay)
            P = lambda p: (pen.o[0] + p[0] * s - x0, pen.o[1] + p[1] * s - y0)
            for op in ops:
                if op[0] == "line":
                    _, pl, wd, al = op
                    ww = max(1, int(wd * s))
                    pq = [P(p) for p in pl]
                    d.line(pq, fill=al, width=ww, joint="curve")
                    for (x, y) in (pq[0], pq[-1]):
                        d.ellipse([x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2], fill=al)
                elif op[0] == "ellipse":
                    _, c, rx, ry, al = op
                    x, y = P(c)
                    d.ellipse([x - rx * s, y - ry * s, x + rx * s, y + ry * s], fill=al)
                else:
                    d.polygon([P(p) for p in op[1]], fill=op[2])
            lay = lay.filter(ImageFilter.GaussianBlur(max(0.5, blur * s)))
            region = img.crop((x0, y0, x1, y1))
            la = np.asarray(lay, np.float32) * (np.asarray(region, np.float32)[..., 3] / 255.0)
            ov = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
            ov[..., :3] = base
            ov[..., 3] = np.clip(la, 0, 255).astype(np.uint8)
            img.alpha_composite(Image.fromarray(ov, "RGBA"), (x0, y0))
            ops.clear()
