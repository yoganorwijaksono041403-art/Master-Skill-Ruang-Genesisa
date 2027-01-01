"""Lingkungan Blender benar-benar dirender (uji berat: RG_SLOW=1; butuh bpy + akses Poly Haven)."""
import json
import subprocess

import numpy as np
import pytest
from PIL import Image

from conftest import SCRIPTS, blender_python


@pytest.mark.slow
@pytest.mark.parametrize("env", ["meeting_room", "shipyard", "construction_site", "elite_lounge"])
def test_environment_preview_renders(env, tmp_path):
    py = blender_python()
    if not py:
        pytest.skip("bpy tidak tersedia (jalankan bash setup.sh)")
    r = subprocess.run([py, str(SCRIPTS / "blender" / "render_env.py"), "--env", env, "--preview", "--out", str(tmp_path)],
                       capture_output=True, text=True, timeout=1200)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    d = tmp_path / env / "vertical_preview"
    img = np.asarray(Image.open(d / "plate.png").convert("RGB"), dtype=np.float32)
    assert 12 < img.mean() < 235, f"plate terlalu gelap/terang (rata-rata {img.mean():.1f})"
    assert img.std() > 12, "plate hampir polos"
    meta = json.loads((d / "meta.json").read_text())
    assert meta
