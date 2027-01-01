"""draf gerak resolusi rendah untuk QC: python draf.py <scene> <bagian> <jumlah> [langkah]; ukur lompatan posisi"""
import sys, importlib
sc, a, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); st = int(sys.argv[4]) if len(sys.argv) > 4 else 3; sys.argv = ["x", sc]
S = importlib.import_module("scene1" if sc == "1" else "adegan"); import cv2; S.F.W, S.F.H = 360, 640; d = S.P / f"hasil/draf{sc}"; d.mkdir(parents=True, exist_ok=True)
for k in range(a * st, int(S.END * 30), n * st): cv2.imwrite(str(d / f"{k // st:05d}.jpg"), S.gambar(k / 30, k)[:, :, ::-1])
