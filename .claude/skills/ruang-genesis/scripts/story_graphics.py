"""Grafis cerita dasar untuk overlay: klip 3D pra-render, foto pendukung layar penuh, dan berkas sinar.

`clip` dipulihkan apa adanya dari patch film "Ucapan Natal". `photo` dan `_rays` DITULIS ULANG: berkas aslinya
(story_graphics.py versi lama, bersama burden.py) tidak pernah tersimpan di branch mana pun, jadi tampilannya
bisa berbeda tipis dari film lama. Overlay lama lain dari berkas itu (balance, bubbles, kalender) tidak tersedia.
"""
from __future__ import annotations
import math
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from common import clamp

STORY: dict = {}


def _path(ov, project_dir):
    p = Path(ov["path"])
    return p if p.is_absolute() or not project_dir else Path(project_dir) / p


@lru_cache(maxsize=2)
def _clip_files(d):
    return tuple(sorted(str(p) for p in Path(d).glob("*.jpg")))


@lru_cache(maxsize=4)
def _clip_frame(path, W, H):
    im = Image.open(path).convert("RGB")
    return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)


def clip(img, ov, tl, W, H, project_dir=None):
    """Adegan 3D pra-render (Blender/Cycles) layar penuh: folder frame JPG 30 fps, sinkron dengan waktu shot."""
    p = _path(ov, project_dir)
    fs = _clip_files(str(p))
    if not fs:
        raise FileNotFoundError(f"klip 3D kosong: {p}")
    i = int(round((tl + float(ov.get("start", 0))) * float(ov.get("fps", 30))))
    img.paste(_clip_frame(fs[max(0, min(len(fs) - 1, i))], W, H), (0, 0))


@lru_cache(maxsize=4)
def _load(path):
    return Image.open(path).convert("RGB")


def photo(img, ov, tl, W, H, project_dir=None):
    """Foto layar penuh dengan dorong pelan (ov.zoom, default 6%), rasio dijaga (potong tepi, tidak gepeng)."""
    src = _load(str(_path(ov, project_dir)))
    z = 1 + float(ov.get("zoom", .06)) * clamp(tl / max(.1, float(ov.get("dur", 6.0))))
    k = max(W / src.width, H / src.height) * z
    w, h = W / k, H / k
    x, y = (src.width - w) * float(ov.get("fx", .5)), (src.height - h) * float(ov.get("fy", .5))
    img.paste(src.transform((W, H), Image.EXTENT, (x, y, x + w, y + h), Image.BICUBIC), (0, 0))


@lru_cache(maxsize=2)
def _rays(S):
    """berkas matahari memancar dari pusat, memudar ke tepi"""
    q = max(64, S // 2); a = Image.new("L", (q, q), 0); d = ImageDraw.Draw(a); c = q / 2
    for i in range(18):
        t, w = 2 * math.pi * i / 18 + .13 * math.sin(i * 2.1), .055 + .03 * math.sin(i * 1.7)
        d.polygon([(c, c), (c + q * math.cos(t - w), c + q * math.sin(t - w)), (c + q * math.cos(t + w), c + q * math.sin(t + w))], fill=120)
    g = Image.radial_gradient("L").resize((q, q), Image.BICUBIC).point(lambda v: max(0, 255 - int(v * 1.42)))
    from PIL import ImageChops
    a = ImageChops.lighter(ImageChops.multiply(a.filter(ImageFilter.GaussianBlur(q * .008)), g), g.point(lambda v: int((v / 255) ** 5 * 235)))
    im = Image.new("RGBA", (q, q), (255, 226, 160, 0)); im.putalpha(a)
    return im.resize((S, S), Image.BICUBIC)
