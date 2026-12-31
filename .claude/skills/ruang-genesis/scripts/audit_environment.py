"""RUANG GENESIS — Audit alat & integrasi yang BENAR-BENAR tersedia (PART 15).

  python3 scripts/audit_environment.py [--network] [--json logs/audit_environment.json]

Memeriksa: Python & paket, ffmpeg/ffprobe + encoder H.264/AAC, TTS (espeak-ng + MBROLA id1), Blender (bpy di
<repo>/.venv-blender atau $RG_BLENDER_PY), font brand, cache aset Poly Haven, jumlah lingkungan/karakter/aksi/ekspresi, CPU/RAM/disk,
dan (opsional) akses jaringan ke api.polyhaven.com. Tidak memanggil layanan berbayar apa pun.
Kode keluar 0 bila semua komponen WAJIB tersedia.
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import REPO_ROOT, SKILL_DIR, studio  # noqa: E402

from common import blender_python  # noqa: E402
BLENDER_PY = Path(blender_python())


def _cmd(args, timeout=30):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        return 127, str(e)


def audit(network: bool = False) -> dict:
    items = []

    def add(name, ok, detail, required=True, fix=""):
        items.append({"name": name, "ok": bool(ok), "required": required, "detail": detail, "fix": fix})

    add("python", sys.version_info >= (3, 10), platform.python_version(), fix="Python 3.10+")
    for mod, req in (("PIL", True), ("numpy", True), ("yaml", True), ("jsonschema", True), ("cv2", True), ("scipy", True), ("soundfile", True), ("pytest", False)):
        try:
            importlib.import_module(mod)
            from importlib.metadata import version
            dist = {"PIL": "pillow", "yaml": "pyyaml", "cv2": "opencv-python-headless"}.get(mod, mod)
            add(f"py:{mod}", True, version(dist), req)
        except ImportError:
            add(f"py:{mod}", False, "tidak terpasang", req, f"pip install {'pyyaml' if mod == 'yaml' else {'PIL': 'pillow', 'cv2': 'opencv-python-headless'}.get(mod, mod)}")
    rc, out = _cmd(["ffmpeg", "-hide_banner", "-encoders"])
    add("ffmpeg", rc == 0, out.splitlines()[0] if rc else "terpasang", fix="apt-get install -y ffmpeg")
    add("encoder:libx264", rc == 0 and "libx264" in out, "H.264", fix="ffmpeg dengan libx264")
    add("encoder:aac", rc == 0 and " aac " in out, "AAC")
    rc, out = _cmd(["ffprobe", "-version"])
    add("ffprobe", rc == 0, out.splitlines()[0] if out else "")
    rc, out = _cmd(["espeak-ng", "--version"])
    add("tts:espeak-ng", rc == 0, out.splitlines()[0] if out else "tidak ada", fix="apt-get install -y espeak-ng")
    mb = [p for p in ("/usr/share/mbrola/id1/id1", "/usr/share/mbrola/id1", "/usr/lib/x86_64-linux-gnu/espeak-ng-data/voices/mb/mb-id1")
          if Path(p).exists()]
    rc2, _ = _cmd(["mbrola", "-h"])
    add("tts:mbrola-id1", bool(mb), mb[0] if mb else "suara MBROLA Indonesia tidak ada", required=False,
        fix="apt-get install -y mbrola mbrola-id1 (fallback otomatis ke espeak-ng)")
    if BLENDER_PY.exists():
        rc, out = _cmd([str(BLENDER_PY), "-c", "import cv2, scipy, skimage, bpy;print(bpy.app.version_string)"], timeout=120)
        add("blender:bpy", rc == 0, out.splitlines()[-1] if out else "", fix="Blender atau paketnya (cv2, scipy, skimage) kurang: jalankan bash setup.sh (lihat documentation/instalasi.md)")
    else:
        add("blender:bpy", False, f"{BLENDER_PY} tidak ada", fix="jalankan ./setup.sh (atau set RG_BLENDER_PY ke python yang punya bpy)")
    fonts = studio()["fonts"]
    miss = [v for v in fonts.values() if not (REPO_ROOT / v).exists()]
    add("font brand", not miss, "lengkap" if not miss else f"hilang: {miss} (fallback DejaVu)", required=False)
    cache = REPO_ROOT / "assets" / "cache" / "polyhaven"
    n = sum(1 for _ in cache.rglob("*") if _.is_file()) if cache.exists() else 0
    add("cache Poly Haven", True, f"{n} file (diunduh otomatis saat render lingkungan)", required=False)
    try:
        from render import action_registry, char_registry, env_registry, expression_registry
        add("registri", True, f"{len(env_registry())} lingkungan, {len(char_registry())} karakter, "
                              f"{len(action_registry())} aksi, {len(expression_registry())} ekspresi")
    except Exception as e:
        add("registri", False, str(e))
    envd = REPO_ROOT / "assets" / "environments"
    full = sum(1 for _ in envd.glob("*/vertical/plate.png"))
    prev = sum(1 for _ in envd.glob("*/vertical_preview/plate.png"))
    add("plate 9:16 siap", True, f"{prev} lingkungan preview (draft), {full} resolusi penuh (final); "
                                  f"yang belum ada dirender otomatis saat dipakai", required=False)
    cpu = os.cpu_count() or 1
    mem = 0
    try:
        mem = int(next(l for l in open("/proc/meminfo") if l.startswith("MemTotal")).split()[1]) // 1024
    except Exception:
        pass
    du = shutil.disk_usage(REPO_ROOT)
    add("sumber daya", cpu >= 2, f"{cpu} CPU, {mem / 1024:.1f} GB RAM, disk bebas {du.free / 1e9:.1f} GB", required=False)
    if network:
        rc, out = _cmd(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "https://api.polyhaven.com/types"], timeout=20)
        add("jaringan:polyhaven", out.strip() == "200", f"HTTP {out.strip()}", required=False,
            fix="izinkan host api.polyhaven.com & dl.polyhaven.org untuk aset baru")
    ok = all(i["ok"] for i in items if i["required"])
    return {"ok": ok, "platform": platform.platform(), "items": items}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--network", action="store_true")
    ap.add_argument("--json", default=str(REPO_ROOT / "logs" / "audit_environment.json"))
    a = ap.parse_args()
    r = audit(a.network)
    for i in r["items"]:
        mark = "OK" if i["ok"] else ("WAJIB" if i["required"] else "opsional")
        print(f"  [{mark:8s}] {i['name']:20s} {i['detail']}" + (f"  -> {i['fix']}" if not i["ok"] and i["fix"] else ""))
    Path(a.json).parent.mkdir(parents=True, exist_ok=True)
    Path(a.json).write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print("AUDIT:", "SIAP PRODUKSI" if r["ok"] else "ADA KOMPONEN WAJIB YANG HILANG")
    sys.exit(0 if r["ok"] else 1)


if __name__ == "__main__":
    main()
