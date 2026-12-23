#!/usr/bin/env python3
"""RUANG GENESIS — buat ulang gambar referensi kunci desain (Sang Don & Laras + varian resmi).

HANYA dijalankan atas permintaan pemilik brand (mengubah desain resmi). Pakai: python3 tests/make_reference.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lock_common import LOCKED, REF_DIR, render_locked  # noqa: E402

REF_DIR.mkdir(parents=True, exist_ok=True)
for cid in LOCKED:
    for i, img in enumerate(render_locked(cid)):
        p = REF_DIR / f"{cid}_{i}.png"
        img.save(p, optimize=True)
        print("referensi:", p.relative_to(REF_DIR.parent.parent))
