"""RUANG GENESIS — compositing karakter 2.5D ke plate lingkungan 3D (Blender).

Prinsip: karakter tetap bergaya ANIMASI (bentuk bersih, outline rim, ekspresi jelas), tetapi
'duduk' di dalam lingkungan secara meyakinkan:

1. Skala & posisi dari meta panggung (perspektif kamera Blender) -> kaki tepat di lantai.
2. Bayangan kontak (ambient occlusion lunak) + bayangan jatuh searah cahaya utama.
3. Warna cahaya lingkungan: karakter di-grade ringan ke arah rata-rata warna sekitar (tidak 'tempel').
4. Light wrap: cahaya latar merembes tipis ke tepi siluet (seperti lensa sungguhan).
5. Lapisan depan (front.png) ditaruh di atas karakter untuk kedalaman (parallax).
"""
from __future__ import annotations

import json
from pathlib import Path

import math

import numpy as np
from PIL import Image, ImageChops, ImageFilter

from animate import FOOT_Y
from character import draw_character, foot_y

BODY_UNITS = 89.0          # tinggi karakter berdiri dalam unit rig (kepala-telapak)
REPO = Path(__file__).resolve().parents[4]
ENV_DIR = REPO / "assets" / "environments"


def load_env(env: str, fmt: str = "vertical", shot: str = "wide", preview: bool = False):
    d = ENV_DIR / env / (fmt + ("" if shot == "wide" else "_" + shot) + ("_preview" if preview else ""))
    meta = json.loads((d / "meta.json").read_text())
    plate = Image.open(d / "plate.png").convert("RGB")
    front = Image.open(d / "front.png").convert("RGBA") if (d / "front.png").exists() else None
    stages = {s["name"]: s for s in meta["stages"]}
    return plate, front, stages, meta


def _ambient(plate: Image.Image, foot, h):
    """Rata-rata warna lingkungan di sekitar tubuh (setinggi badan) — untuk grade & light wrap."""
    x, y = foot
    box = (int(max(0, x - h * 0.8)), int(max(0, y - h * 1.3)), int(min(plate.width, x + h * 0.8)),
           int(min(plate.height, y + h * 0.1)))
    if box[2] <= box[0] or box[3] <= box[1]:
        return np.array([128, 128, 128], float)
    a = np.asarray(plate.crop(box).resize((16, 16), Image.BILINEAR), float).reshape(-1, 3)
    return a.mean(0)


def render_figure(pose, char, height_px: float, quality="high"):
    """Gambar karakter pada skala target (bukan di-resize -> garis tetap tajam). -> (RGBA, foot_px_in_img)."""
    ppu = height_px / BODY_UNITS
    img, (hx, hy) = draw_character(pose, char, px_per_unit=ppu, ss=2, quality=quality)
    foot = (hx, hy + foot_y(char) * ppu)        # garis tanah rig (root_dx/dy menggeser badan relatif panggung)
    return img, foot, ppu


def place(frame: Image.Image, fig: Image.Image, fig_foot, foot_px, ambient=None, light_dir=(-0.6, 1.0),
          grade=0.18, wrap=0.22, shadow=0.55, scale_shadow=1.0):
    """Tempatkan figur RGBA pada frame RGB sehingga titik kaki = foot_px. Mengembalikan frame baru."""
    W, H = frame.size
    ox, oy = int(round(foot_px[0] - fig_foot[0])), int(round(foot_px[1] - fig_foot[1]))
    fh = fig.height
    base = frame.convert("RGBA")
    # --- bayangan kontak (oval lunak di bawah kaki) + bayangan jatuh memanjang menjauhi cahaya
    alpha = np.asarray(fig.split()[3], float) / 255.0
    cols = np.where(alpha.max(0) > 0.2)[0]
    span = (cols.max() - cols.min()) if len(cols) else fh * 0.3
    # bayangan digambar & di-blur HANYA di kotak lokal sekitar kaki (dulu: kanvas seukuran frame penuh -> lambat);
    # margin 4x radius blur membuat hasilnya identik dengan versi kanvas penuh
    from PIL import ImageDraw
    rx, ry = max(span * 0.45, fh * 0.12) * scale_shadow, fh * 0.022 * scale_shadow
    rx2, ry2 = rx * 1.6, ry * 1.9
    cx2 = foot_px[0] - light_dir[0] * rx * 0.35
    rad = max(1.5, fh * 0.012)
    m = int(math.ceil(rad * 4)) + 2
    bx0 = int(math.floor(min(foot_px[0] - rx, cx2 - rx2))) - m
    bx1 = int(math.ceil(max(foot_px[0] + rx, cx2 + rx2))) + m
    by0 = int(math.floor(foot_px[1] - max(ry, ry2 * 0.8))) - m
    by1 = int(math.ceil(foot_px[1] + max(ry, ry2 * 1.2))) + m
    sw, shh = bx1 - bx0, by1 - by0
    if sw > 0 and shh > 0:
        sh = Image.new("L", (sw, shh), 0)
        d = ImageDraw.Draw(sh)
        fx_, fy_ = foot_px[0] - bx0, foot_px[1] - by0
        d.ellipse([fx_ - rx, fy_ - ry, fx_ + rx, fy_ + ry], fill=int(255 * shadow))
        c2 = cx2 - bx0
        d.ellipse([c2 - rx2, fy_ - ry2 * 0.8, c2 + rx2, fy_ + ry2 * 1.2], fill=int(255 * shadow * 0.45))
        d.ellipse([fx_ - rx, fy_ - ry, fx_ + rx, fy_ + ry], fill=int(255 * shadow))
        sh = sh.filter(ImageFilter.GaussianBlur(rad))
        dark = Image.new("RGBA", (sw, shh), (8, 6, 6, 0))
        dark.putalpha(sh)
        # potong ke dalam frame lalu komposit di posisi lokal
        sx0, sy0 = max(0, -bx0), max(0, -by0)
        sx1, sy1 = min(sw, W - bx0), min(shh, H - by0)
        if sx1 > sx0 and sy1 > sy0:
            base.alpha_composite(dark, (bx0 + sx0, by0 + sy0), (sx0, sy0, sx1, sy1))
    # --- grade warna ke cahaya lingkungan (hanya RGB, alpha tetap)
    f = np.asarray(fig, float).copy()
    if ambient is not None:
        amb = ambient / max(1.0, ambient.mean()) * 128.0
        tint = np.clip(amb / 128.0, 0.6, 1.5)
        f[..., :3] = f[..., :3] * (1 - grade) + f[..., :3] * tint * grade
        # sedikit kontras turun mengikuti kabut/udara lingkungan
        f[..., :3] = f[..., :3] * 0.96 + ambient * 0.04
    # --- light wrap: latar yang buram merembes ke tepi siluet
    a = f[..., 3] / 255.0
    if wrap > 0:
        bg = np.asarray(base.crop((ox, oy, ox + fig.width, oy + fig.height)).convert("RGB")   # potong dulu, baru konversi
                        .filter(ImageFilter.GaussianBlur(max(2, fh * 0.02))), float)
        if bg.shape[:2] == a.shape:
            inner = np.asarray(Image.fromarray((a * 255).astype(np.uint8))
                               .filter(ImageFilter.GaussianBlur(max(1.5, fh * 0.012))), float) / 255.0
            edge = np.clip(a - inner, 0, 1) * 2.2 + np.clip(1 - inner, 0, 1) * a * 0.35
            k = np.clip(edge, 0, 1)[..., None] * wrap
            f[..., :3] = f[..., :3] * (1 - k) + np.maximum(f[..., :3], bg) * k
    fig2 = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8), "RGBA")
    base.alpha_composite(fig2, (max(0, ox), max(0, oy)),
                         (max(0, -ox), max(0, -oy), fig.width, fig.height))
    return base.convert("RGB")


def compose_still(env: str, cast: list[tuple], fmt="vertical", shot="wide", preview=False, quality="high"):
    """cast = [(char_id, pose, stage_name), ...] -> PIL RGB frame (ukuran plate, termasuk overscan)."""
    plate, front, stages, meta = load_env(env, fmt, shot, preview)
    frame = plate.copy()
    order = sorted(cast, key=lambda c: stages[c[2]]["foot_px"][1])     # yang jauh digambar dulu
    for cid, pose, st in order:
        s = stages[st]
        fig, foot, _ = render_figure(pose, cid, s["height_px"], quality)
        amb = _ambient(plate, s["foot_px"], s["height_px"])
        frame = place(frame, fig, foot, s["foot_px"], ambient=amb)
    if front is not None:
        fr = frame.convert("RGBA")
        fr.alpha_composite(front)
        frame = fr.convert("RGB")
    return frame
