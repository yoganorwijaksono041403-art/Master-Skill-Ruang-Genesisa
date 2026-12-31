"""RUANG GENESIS — konfigurasi pytest bersama."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / ".claude" / "skills" / "ruang-genesis"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))


def blender_python():
    from common import blender_python as bp
    p = bp()
    if not Path(p).exists():
        return None
    r = subprocess.run([p, "-c", "import bpy"], capture_output=True)
    return p if r.returncode == 0 else None


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: uji berat (Blender/render); jalankan dengan RG_SLOW=1")


def pytest_collection_modifyitems(config, items):
    if os.environ.get("RG_SLOW") == "1":
        return
    skip = pytest.mark.skip(reason="uji berat: set RG_SLOW=1 untuk menjalankan")
    for it in items:
        if "slow" in it.keywords:
            it.add_marker(skip)


def alih_proyek(folder):
    """proyek film aktif untuk satu berkas uji; modul mesin yang sudah dimuat berkas uji lain ikut dialihkan"""
    os.environ["RG_FILM"] = str(folder); q = Path(folder).resolve(); lama = getattr(sys.modules.get("jalur"), "P", None)
    for m in list(sys.modules.values()):
        if lama is not None and getattr(m, "P", None) is lama: m.P = q
