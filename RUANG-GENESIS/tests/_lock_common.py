"""Render deterministik untuk kunci desain karakter utama (dipakai test_design_lock.py & make_reference.py)."""
import numpy as np

from conftest import REPO  # noqa: F401

from animate import pose_at
from character import draw_character

REF_DIR = REPO / "tests" / "reference"
LOCKED = ["rg-main", "rg-main-nohat", "rg-main-classic", "rg-main-cloak",
          "rg-partner", "rg-partner-rumah", "rg-partner-kerja", "rg-partner-formal"]
POSES = [("idle", 0.0, {}), ("idle", 0.0, {"view": "side"}), ("idle", 0.0, {"view": "back"})]


def render_locked(char_id: str):
    """-> list gambar RGBA (depan, samping, belakang) pada skala tetap."""
    out = []
    for action, t, prm in POSES:
        pose = pose_at(action, t, 3.0, dict(prm, secondary=False))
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
