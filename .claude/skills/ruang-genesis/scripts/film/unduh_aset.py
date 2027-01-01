"""Unduh aset opsional mode film yang tidak ikut di repo. Poly Haven diunduh otomatis saat render, jadi tidak perlu di sini.
  python3 unduh_aset.py mobil      # Car Concept (CC-BY-4.0, kredit wajib: Eric Chadwick / Darmstadt Graphics Group)
"""
import sys, urllib.request
from jalur import RG
DAFTAR = {"mobil": ("https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb", "assets/cache/mobil/CarConcept.glb")}
for n in sys.argv[1:] or DAFTAR:
    u, f = DAFTAR[n]; f = RG / f; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists() and f.stat().st_size > 1e6: print("sudah ada", f); continue
    t = f.with_suffix(".sebagian"); urllib.request.urlretrieve(u, t); t.rename(f); print("jadi", f, f.stat().st_size)
