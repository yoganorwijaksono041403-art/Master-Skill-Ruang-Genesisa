#!/usr/bin/env python3
"""DUNIA 3D — render satu shot 3D menjadi urutan PNG.

  .venv-blender/bin/python dunia3d.py shot.json KELUAR/ --ukuran 540x960 --sampel 24 [--bagian 0/2] [--frame 0,30,60]
  python dunia3d.py --daftar
shot.json: {"set": "laut", "gaya": "realistis", "dur": 4, "fps": 30, "kamera": {"jenis": "orbit"}, ...isi set}
gaya: realistis | kartun (cahaya bertingkat + garis) | liat (stop motion tanah liat) | neon | rendah (low-poly)"""
import argparse, ast, json, sys
from pathlib import Path
SINI = Path(__file__).resolve().parent; sys.path.insert(0, str(SINI)); GAYA = ("realistis", "kartun", "liat", "neon", "rendah")
def daftar():
    """[(nama, uraian)] tanpa memuat Blender"""
    P = ast.parse((SINI / "adegan3d.py").read_text(encoding="utf-8")); return [(q.decorator_list[0].args[0].value, (ast.get_docstring(q) or "").split("\n")[0]) for q in P.body if isinstance(q, ast.FunctionDef) and q.decorator_list and getattr(q.decorator_list[0].func, "id", "") == "adegan"]
def jenis_kamera(): return next(l for l in (SINI / "alat3d.py").read_text(encoding="utf-8").splitlines() if l.startswith("KAMERA = ")).split('"')[1].split()
def periksa(isi):
    """daftar masalah pada satu shot, tanpa Blender"""
    m = []; S = dict(daftar()); s = isi.get("set")
    if s not in S: m.append(f"set '{s}' tidak ada; pilihan: {', '.join(S)}")
    if isi.get("gaya", "realistis") not in GAYA: m.append(f"gaya '{isi['gaya']}' tidak ada; pilihan: {', '.join(GAYA)}")
    if s == "lingkungan" and not isi.get("env"): m.append("set lingkungan memerlukan `env`")
    j = (isi.get("kamera") or {}).get("jenis")
    if j and j not in jenis_kamera(): m.append(f"kamera '{j}' tidak ada; pilihan: {', '.join(jenis_kamera())}")
    return m
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("shot", nargs="?"); ap.add_argument("keluar", nargs="?"); ap.add_argument("--ukuran", default="540x960"); ap.add_argument("--sampel", type=int, default=24); ap.add_argument("--bagian", default="0/1"); ap.add_argument("--frame"); ap.add_argument("--daftar", action="store_true"); a = ap.parse_args()
    if a.daftar or not a.shot: [print(f"{n:12} {u}") for n, u in daftar()]; print("kamera:", ", ".join(jenis_kamera())); return
    isi = json.loads(Path(a.shot).read_text()); e = periksa(isi)
    if e: sys.exit("GAGAL: " + "; ".join(e))
    import alat3d as A, adegan3d as D
    W, H = map(int, a.ukuran.split("x")); g = isi.get("gaya", "realistis"); d, fps = float(isi.get("dur", 4)), int(isi.get("fps", 30)); A.reset(g); isi.setdefault("fmt", "vertical" if H > W else "horizontal" if W > H else "square"); k = D.SET[isi["set"]](isi, d); TK = isi.get("tokoh_gambar") or {}; asal = A.Vector(k.pop("panggung", (0, 0, 0))) + A.Vector(isi.get("geser_panggung", (0, 0, 0))); [A.tokoh25(n, q, isi["folder"], asal, fps, isi.get("pijar_tokoh", .16)) for n, q in TK.items()]; km = dict(isi.get("kamera") or {})
    if "sasaran" in km: km["sasaran"] = tuple(A.Vector(km["sasaran"]) + asal)
    if "tinggi" in km and not km.get("ikut"): km["tinggi"] += asal.z
    k.update(km)
    if W > H and "lensa" not in (isi.get("kamera") or {}): k["jarak"] *= .80
    tahan = int(isi.get("tahan", 3 if g == "liat" else 2 if g == "kartun" and isi.get("tahan_kartun") else 1)); sp = 8 if g == "kartun" else a.sampel; n = A.siapkan(W, H, sp, d, fps, A.kamera(k, d), tahan, isi.get("rana", .5), isi.get("samar", .45)); q = Path(a.keluar); q.mkdir(parents=True, exist_ok=True); i, m = map(int, a.bagian.split("/")); F = [int(x) for x in a.frame.split(",")] if a.frame else [f for f in range(n) if (f // tahan) % m == i]; A.render([min(n - 1, f) for f in F], q, fps, tahan); print(f"selesai {len(F)} frame -> {q}")
if __name__ == "__main__": main()
