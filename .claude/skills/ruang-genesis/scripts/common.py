"""RUANG GENESIS — utilitas bersama: path, konfigurasi, font, warna, easing."""
from __future__ import annotations

import json
import math
import os
import subprocess
from functools import lru_cache
from pathlib import Path

import yaml
from PIL import ImageFont

SKILL_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = SKILL_DIR.parent.parent.parent
CONFIG_DIR = SKILL_DIR / "config"
SCHEMA_DIR = SKILL_DIR / "schemas"


def load_yaml(path: Path | str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


@lru_cache(maxsize=None)
def studio() -> dict:
    return load_yaml(CONFIG_DIR / "studio.yaml")


@lru_cache(maxsize=None)
def render_cfg() -> dict:
    return load_yaml(CONFIG_DIR / "render.yaml")


@lru_cache(maxsize=None)
def providers() -> dict:
    return load_yaml(CONFIG_DIR / "providers.yaml")


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def color(name: str, alpha: int | None = None):
    rgb = hex_rgb(studio()["palette"][name])
    return rgb + (alpha,) if alpha is not None else rgb


@lru_cache(maxsize=64)
def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    rel = studio()["fonts"][kind]
    p = REPO_ROOT / rel
    if p.exists():
        return ImageFont.truetype(str(p), size)
    fallback = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(fallback, size)


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease_in_out(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t)
    return t ** 3


def smooth_noise(t: float, seed: float = 0.0) -> float:
    """Noise halus deterministik (jumlah sinus) dalam rentang ~[-1,1]."""
    return (math.sin(t * 1.3 + seed) * 0.5 + math.sin(t * 2.7 + seed * 1.7) * 0.3
            + math.sin(t * 0.6 + seed * 3.1) * 0.2)


# ---------------------------------------------------------------- media
def ffprobe_json(path: Path | str) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def media_duration(path: Path | str) -> float:
    return float(ffprobe_json(path)["format"]["duration"])


def worker_count() -> int:
    w = render_cfg().get("workers", "auto")
    if w == "auto":
        return max(1, (os.cpu_count() or 2))
    return int(w)


def frame_size(fmt: str | None) -> tuple[int, int]:
    cfg = render_cfg()
    f = cfg["formats"][fmt or cfg["default_format"]]
    return f["width"], f["height"]


def blender_python() -> str:
    """Python yang punya modul bpy (Blender). Urutan: $RG_BLENDER_PY, /opt/rg-blender, ~/.rg-blender, <repo>/.venv-blender."""
    import os
    cands = [os.environ.get("RG_BLENDER_PY", ""), "/opt/rg-blender/bin/python", str(Path.home() / ".rg-blender" / "bin" / "python"),
             str(REPO_ROOT / ".venv-blender" / "bin" / "python"), str(REPO_ROOT / ".venv-blender" / "Scripts" / "python.exe")]
    for c in cands:
        if c and Path(c).exists():
            return c
    return "/opt/rg-blender/bin/python"


def ui_unit(W: int, H: int) -> float:
    """Lebar 'kolom UI' untuk subtitle, judul, overlay & watermark: = lebar layar di 9:16; di 16:9 & 1:1 dibatasi
    0,78 x tinggi agar teks tidak raksasa & tidak menutupi tokoh."""
    return float(min(W, H * 0.78))


def subtitle_bottom_ratio(W: int, H: int, vertical_ratio: float = 0.22) -> float:
    """Jarak subtitle dari bawah: 9:16 memberi ruang UI platform (Reels/TikTok/Shorts); 16:9 & 1:1 lebih rendah."""
    if W > H:
        return 0.08
    if W == H:
        return 0.12
    return vertical_ratio
