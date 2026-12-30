"""RUANG GENESIS — Efek lingkungan beranimasi (PART 9): partikel & animasi cahaya, deterministik per waktu.

Dipakai per shot di project.yaml:
  shot:
    particles: {type: dust|rain|embers|snow|stars|sparks|smoke, density: 1.0}
    light: {type: flicker|pulse|sweep|blast, strength: 0.15}

Partikel memakai 3 lapis kedalaman (jauh kecil & lambat, dekat besar & cepat & sedikit blur) sehingga ikut
memberi rasa parallax. Posisi dihitung dari waktu (bukan acak per frame) -> gerak mulus & render ulang identik.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KINDS = {"dust", "rain", "embers", "snow", "stars", "sparks", "smoke"}
LIGHTS = {"flicker", "pulse", "sweep", "blast", "lightning"}


def _rng(kind, n):
    seed = sum((i + 1) * ord(ch) for i, ch in enumerate(kind))      # deterministik lintas proses (bukan hash())
    return np.random.default_rng(seed).random((n, 6))


def particles(img: Image.Image, spec: dict, t: float) -> Image.Image:
    kind = spec.get("type", "dust")
    if kind not in KINDS:
        return img
    W, H = img.size
    dens = float(spec.get("density", 1.0))
    base_n = {"dust": 70, "rain": 160, "embers": 45, "snow": 90, "stars": 120, "sparks": 30, "smoke": 14}[kind]
    n = int(base_n * dens)
    P = _rng(kind, n)
    out = img.convert("RGBA")
    layers = []
    for depth in range(3):                      # 0 jauh .. 2 dekat
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        sel = P[depth::3]
        k = 0.5 + depth * 0.5                   # skala ukuran & kecepatan
        for u, v, a, b, c, e in sel:
            if kind == "dust":                  # melayang lambat di berkas cahaya
                x = (u * W + math.sin(t * 0.3 * k + a * 6.28) * W * 0.03 + t * W * 0.006 * k) % W
                y = (v * H + math.cos(t * 0.25 * k + b * 6.28) * H * 0.02 - t * H * 0.004 * k) % H
                r = W * 0.0018 * k * (0.6 + c)
                al = int(110 * (0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * 1.3 + e * 6.28))))
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 236, 200, al))
            elif kind == "rain":
                sp = H * (1.6 + 0.8 * k)
                x = (u * W + t * W * 0.08 * k) % W
                y = (v * H + t * sp) % (H * 1.1) - H * 0.05
                L = H * 0.025 * k
                d.line([(x, y), (x - L * 0.18, y + L)], fill=(200, 215, 235, int(70 + 40 * depth)), width=max(1, int(W * 0.0012 * k)))
            elif kind == "embers":              # bara naik bergoyang, berkedip
                y = H - ((v * H + t * H * 0.07 * k) % (H * 1.05))
                x = (u * W + math.sin(t * 1.1 * k + a * 6.28) * W * 0.04) % W
                r = W * 0.0022 * k * (0.5 + c)
                fl = 0.5 + 0.5 * math.sin(t * 7 + e * 30)
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, int(120 + 80 * fl), 40, int(140 + 100 * fl)))
            elif kind == "snow":
                y = (v * H + t * H * 0.05 * k) % H
                x = (u * W + math.sin(t * 0.8 + a * 6.28) * W * 0.03) % W
                r = W * 0.0025 * k * (0.5 + c)
                d.ellipse([x - r, y - r, x + r, y + r], fill=(245, 248, 255, 170))
            elif kind == "stars":               # berkelip di sepertiga atas
                x, y = u * W, v * H * 0.45
                tw = 0.5 + 0.5 * math.sin(t * (1.5 + 3 * a) + e * 6.28)
                r = W * 0.0012 * k
                d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 240, 255, int(60 + 160 * tw)))
            elif kind == "smoke":               # asap pertempuran: gumpalan besar lembut, hanyut pelan & naik
                x = (u * W * 1.4 + t * W * 0.02 * k) % (W * 1.4) - W * 0.2
                y = H * (0.35 + 0.45 * v) - t * H * 0.006 * k + math.sin(t * 0.4 + a * 6.28) * H * 0.01
                r = W * (0.10 + 0.12 * c) * (0.7 + 0.3 * k)
                g = int(70 + 50 * b)
                d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(g, g - 4, g - 8, int(38 + 22 * e)))
            else:                               # sparks: lompatan singkat
                ph = (t * (0.6 + a) + e) % 1.0
                x = u * W + (b - 0.5) * W * 0.2 * ph
                y = v * H * 0.6 + H * 0.3 - H * 0.12 * ph + H * 0.2 * ph * ph
                al = int(255 * (1 - ph))
                d.line([(x, y), (x + W * 0.006, y - H * 0.004)], fill=(255, 210, 120, al), width=max(1, int(W * 0.0015 * k)))
        if depth == 2 and kind in ("dust", "snow", "embers"):
            lay = lay.filter(ImageFilter.GaussianBlur(W * 0.0015))
        if kind == "smoke":
            lay = lay.filter(ImageFilter.GaussianBlur(W * 0.03))
        layers.append(lay)
    for lay in layers:
        out.alpha_composite(lay)
    return out.convert("RGB")


def lighting(img: Image.Image, spec: dict, t: float) -> Image.Image:
    kind = spec.get("type")
    if kind not in LIGHTS:
        return img
    s = float(spec.get("strength", 0.15))
    a = np.asarray(img, np.float32)
    H, W = a.shape[:2]
    if kind == "flicker":                       # api/lilin: gabungan sinus tak sejalan
        f = 1 + s * (0.55 * math.sin(t * 11.3) + 0.3 * math.sin(t * 17.9 + 1.3) + 0.15 * math.sin(t * 29.1))
        a = a * np.array([f, 1 + (f - 1) * 0.8, 1 + (f - 1) * 0.55], np.float32)
    elif kind == "pulse":                       # napas cahaya lambat
        a = a * (1 + s * math.sin(t * 2 * math.pi / 3.2))
    elif kind == "lightning":                   # kilat badai: kilatan putih-biru ganda, jarang & tak beraturan
        period = float(spec.get("every", 4.5))
        j = int(t // period)
        t0 = j * period + period * (0.3 + 0.4 * (0.5 + 0.5 * math.sin(j * 7.13)))
        dt = t - t0
        k = 0.0
        for off in (0.0, 0.18):                 # dua denyut berdekatan seperti kilat sungguhan
            d_ = dt - off
            if 0 <= d_ < 0.25:
                k = max(k, math.exp(-d_ / 0.06))
        a = a * (1 + s * k * 1.4) + np.array([200, 215, 255], np.float32) * s * k * 0.5
    elif kind == "blast":                       # kilatan ledakan di kejauhan: serang cepat, padam ~0,4 dtk
        period = float(spec.get("every", 2.3))
        k = 0.0
        for j in range(int(t // period) - 1, int(t // period) + 1):
            t0 = j * period + 0.6 * (0.5 + 0.5 * math.sin(j * 12.9898))    # waktu ledakan deterministik
            dt = t - t0
            if 0 <= dt < 1.2:
                k = max(k, (dt / 0.06 if dt < 0.06 else math.exp(-(dt - 0.06) / 0.35)))
        y = np.linspace(1.0, 0.35, H, dtype=np.float32)[:, None, None]     # cakrawala lebih terang
        a = a * (1 + s * k * 0.6) + y * np.array([255, 150, 60], np.float32) * s * k * 0.55
    else:                                       # sweep: pita cahaya hangat menyapu diagonal
        x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        pos = ((t * 0.22) % 1.6) - 0.3
        band = np.exp(-((x * 0.7 + y * 0.3 - pos) / 0.09) ** 2)[..., None]
        a = a + band * np.array([255, 225, 170], np.float32) * s
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


WEATHER_FX = {"hujan": ({"type": "rain", "density": 1.0}, None),
              "badai": ({"type": "rain", "density": 1.7}, {"type": "lightning", "strength": 0.5, "every": 4.0})}


def apply(frame: Image.Image, sh: dict, tl: float) -> Image.Image:
    cu = (sh.get("env_variant") or {}).get("cuaca")
    if cu in WEATHER_FX:                        # cuaca plate -> partikel & kilat otomatis bila shot tidak menentukan
        p_, l_ = WEATHER_FX[cu]
        sh = dict(sh, particles=sh.get("particles") or p_, light=sh.get("light") or l_)
    if sh.get("light"):
        frame = lighting(frame, sh["light"], tl)
    if sh.get("particles"):
        frame = particles(frame, sh["particles"], tl)
    return frame
