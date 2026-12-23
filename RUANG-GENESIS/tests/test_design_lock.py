"""Kunci desain: render Sang Don & Laras (+ varian resmi) harus sama dengan referensi resmi di tests/reference/.

Bila gagal setelah mengubah kode: kembalikan perubahan. Referensi baru hanya atas permintaan pemilik brand
(python3 tests/make_reference.py)."""
import pytest
from PIL import Image

from _lock_common import LOCKED, REF_DIR, diff, render_locked


@pytest.mark.parametrize("cid", LOCKED)
def test_design_lock(cid):
    imgs = render_locked(cid)
    for i, img in enumerate(imgs):
        ref = REF_DIR / f"{cid}_{i}.png"
        assert ref.exists(), f"referensi hilang: {ref}"
        d, iou = diff(img.convert("RGBA"), Image.open(ref).convert("RGBA"))
        assert iou > 0.985, f"{cid} sudut {i}: siluet berubah (IoU {iou:.3f})"
        assert d < 3.0, f"{cid} sudut {i}: warna/detail berubah (selisih {d:.2f})"
