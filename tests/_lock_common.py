"""Render deterministik untuk kunci desain karakter utama (dipakai test_design_lock.py & make_reference.py)."""
import json

import numpy as np

from conftest import REPO  # noqa: F401

from animate import Pose
from character import draw_character

REF_DIR = REPO / "tests" / "reference"
LOCKED = ["rg-main", "rg-main-nohat", "rg-main-classic", "rg-main-cloak",
          "rg-partner", "rg-partner-rumah", "rg-partner-kerja", "rg-partner-formal"]


def render_locked(char_id: str):
    """-> list gambar RGBA (depan, samping, belakang) pada skala tetap."""
    out = []
    for d in json.loads((REF_DIR / "pose_kunci.json").read_text()):      # pose beku: yang diuji desain, bukan lapisan gerak idle
        pose = Pose(**{k: tuple(v) if isinstance(v, list) else v for k, v in d.items()})
        import character as _C; _C.CEPAT = False          # mesin film menyalakan kanvas kecil; acuan memakai kanvas penuh
        img, _ = draw_character(pose, char_id, px_per_unit=7.0, ss=2, glow=True, quality="high")
        out.append(img)
    return out


def diff(a, b):
    """-> (selisih rata-rata RGB 0..255 di area karakter, IoU siluet)."""
    if a.size != b.size:
        return 255.0, 0.0
    A, B = np.asarray(a, dtype=np.float32), np.asarray(b, dtype=np.float32)
    ma, mb = A[..., 3] > 40, B[..., 3] > 40
    union = ma | mb
    iou = float((ma & mb).sum() / max(1, union.sum()))
    d = float(np.abs(A[..., :3] - B[..., :3])[union].mean()) if union.any() else 0.0
    return d, iou
