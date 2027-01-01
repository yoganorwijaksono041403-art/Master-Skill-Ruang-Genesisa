#!/usr/bin/env python3
"""RUANG GENESIS — buat paket distribusi final & uji integritasnya.

  python3 .claude/skills/ruang-genesis/scripts/build_package.py [--out dist]

Menghasilkan satu versi final (paket lama dengan nama lain di dist/ dihapus supaya tidak tertukar):
  dist/RUANG-GENESIS-MASTER-SKILL.zip        (seluruh sistem)
  dist/RUANG-GENESIS-MASTER-SKILL.pdf        (buku lengkap)
  dist/RUANG-GENESIS-MASTER-SKILL.md         (salinan terpisah file instruksi utama)
  dist/SHA256SUMS.txt
Isi: seluruh repo kecuali yang dibuat ulang saat dipakai (venv, cache, plate, render, build, backup, dist, .git).
Uji: CRC ZIP, ekstrak ke folder sementara, validate_package.py di salinan hasil ekstrak.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import REPO_ROOT  # noqa: E402

ROOT_NAME = "RUANG-GENESIS"
NAMA = "RUANG-GENESIS-MASTER-SKILL.zip"
NAMA_LAMA = ("RUANG-GENESIS-ULTIMATE-MASTER-FINAL.zip", "RUANG-GENESIS-AUTONOMOUS-2.5D-STUDIO-FINAL.zip")
EXCLUDE_DIRS = {".git", ".venv-blender", "__pycache__", ".pytest_cache", "assets/cache", "assets/environments",
                "renders", "logs", "dist", "backup", "arsip", "episode-bertahun-tahun-bersamamu"}
EXCLUDE_SUFFIX = {".pyc"}


def _excluded(rel: str) -> bool:
    if any(rel == d or rel.startswith(d + "/") or f"/{d}/" in f"/{rel}/" for d in EXCLUDE_DIRS):
        return True
    if rel.startswith("projects/") and any(f"/{q}/" in rel for q in ("build", "plates", "plates_prev", "hasil", "suara", "rekaman")):
        return True
    return Path(rel).suffix in EXCLUDE_SUFFIX or Path(rel).name == ".env"


def collect() -> list[Path]:
    return sorted(p for p in REPO_ROOT.rglob("*") if p.is_file()
                  and not _excluded(p.relative_to(REPO_ROOT).as_posix()))


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def build(out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    files = collect()
    first = out / NAMA
    for n in NAMA_LAMA:
        (out / n).unlink(missing_ok=True)
    with zipfile.ZipFile(first, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in files:
            rel = p.relative_to(REPO_ROOT).as_posix()
            zi = zipfile.ZipInfo(f"{ROOT_NAME}/{rel}", date_time=(2026, 12, 31, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = ((0o755 if p.suffix in (".sh",) or rel.endswith("make_reference.py") else 0o644) << 16)
            z.writestr(zi, p.read_bytes())
    built = [first]
    shutil.copyfile(REPO_ROOT / "RUANG-GENESIS-MASTER-SKILL.md", out / "RUANG-GENESIS-MASTER-SKILL.md")
    built.append(out / "RUANG-GENESIS-MASTER-SKILL.md")
    r = subprocess.run([sys.executable, str(Path(__file__).with_name("build_pdf.py")), "--keluar", str(out / "RUANG-GENESIS-MASTER-SKILL.pdf")],
                       capture_output=True, text=True)
    if r.returncode == 0:
        built.append(out / "RUANG-GENESIS-MASTER-SKILL.pdf")
    else:
        print("PDF dilewati:", (r.stderr.strip().splitlines() or ["?"])[-1])
    (out / "SHA256SUMS.txt").write_text("".join(f"{sha256(p)}  {p.name}\n" for p in built))
    print(f"paket: {len(files)} berkas, {first.stat().st_size / 1e6:.1f} MB")
    return built


def verify(zpath: Path) -> bool:
    ok = True
    with zipfile.ZipFile(zpath) as z:
        bad = z.testzip()
        print(f"CRC {zpath.name}: {'OK' if bad is None else 'RUSAK: ' + bad}")
        ok &= bad is None
        names = z.namelist()
        need = [f"{ROOT_NAME}/RUANG-GENESIS-MASTER-SKILL.md", f"{ROOT_NAME}/.claude/skills/ruang-genesis/SKILL.md",
                f"{ROOT_NAME}/CLAUDE.md", f"{ROOT_NAME}/README.md", f"{ROOT_NAME}/setup.sh"]
        miss = [n for n in need if n not in names]
        print("berkas inti:", "lengkap" if not miss else f"HILANG {miss}")
        ok &= not miss
        leaks = [n for n in names if n.endswith(".env") or "/.git/" in n or "/.venv-blender/" in n]
        print("kebocoran (.env/.git/venv):", "tidak ada" if not leaks else leaks)
        ok &= not leaks
        with tempfile.TemporaryDirectory() as td:
            z.extractall(td)
            root = Path(td) / ROOT_NAME
            r = subprocess.run([sys.executable, str(root / ".claude/skills/ruang-genesis/scripts/validate_package.py")],
                               capture_output=True, text=True, cwd=root)
            last = (r.stdout.strip().splitlines() or ["?"])[-1]
            print("validasi salinan hasil ekstrak:", last)
            if r.returncode:
                print(r.stdout[-3000:])
            ok &= r.returncode == 0
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPO_ROOT / "dist"))
    a = ap.parse_args()
    built = build(Path(a.out))
    ok = verify(built[0])
    pdf = any(p.suffix == ".pdf" for p in built)
    print("PDF:", "ada" if pdf else "TIDAK ADA")
    print("PAKET:", "LULUS" if ok and pdf else "GAGAL")
    sys.exit(0 if ok and pdf else 1)


if __name__ == "__main__":
    main()
