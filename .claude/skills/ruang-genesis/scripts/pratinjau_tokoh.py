#!/usr/bin/env python3
"""Lembar pratinjau tokoh untuk disetujui SEBELUM dipakai di film: tiap tokoh tampak tiga perempat dan close-up wajah.

  python3 pratinjau_tokoh.py keluar.jpg sb_raka sb_dimas pw_clara
"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "film")]
from dataclasses import replace
from PIL import Image, ImageDraw
from akting import tokoh
from character import draw_character
from common import font


def lembar(ids, w=300, h=640):
    im = Image.new("RGB", (w * len(ids), h), (38, 32, 28)); d = ImageDraw.Draw(im)
    for i, n in enumerate(ids):
        p = replace(tokoh(1.0, facing=1), eye_open=1.0); a = draw_character(p, n, px_per_unit=3.3)[0]; b = a.getbbox(); a = a.crop(b); im.paste(a, (i * w + (w - a.width) // 2, h - 40 - a.height), a)
        c = draw_character(p, n, px_per_unit=6.0)[0]; q = c.getbbox(); c = c.crop((q[0], q[1], q[2], q[1] + min(q[3] - q[1], 250))); k = min(1, (w - 12) / c.width); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS); im.paste(c, (i * w + (w - c.width) // 2, 8), c)
        d.text((i * w + w / 2, h - 20), n, font=font("subtitle", 20), fill=(235, 205, 130), anchor="mm")
    return im


if __name__ == "__main__":
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    lembar(sys.argv[2:]).save(sys.argv[1], quality=92); print("jadi", sys.argv[1])
