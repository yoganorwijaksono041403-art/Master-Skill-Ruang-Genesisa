"""Mobil untuk lokasi `kota:` memakai mobil RUANG GENESIS yang sudah disetujui (set/mobil2.py)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
import jalur, mobil2
def buat(n, lampu=1.0): return mobil2.buat({"agya": "agya_gr"}.get(n, n), str(jalur.ASET / "mobil"), str(jalur.RG / "assets/cache/mobil"), min(1.0, lampu / 2.5))
def polos(f, L): return buat("m3")
