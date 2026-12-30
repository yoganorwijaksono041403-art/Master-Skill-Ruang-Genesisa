"""pindahkan frame Scene 2 bersudut s2_kiri / s2_kanan (bingkai lama) supaya dirender ulang"""
import sys, pathlib; sys.argv = ["x", "2"]
import adegan as S
d = pathlib.Path("hasil/s2"); o = pathlib.Path("hasil/s2_bingkai_lama"); o.mkdir(exist_ok=True); c = 0
for k in range(int(S.END * 30)):
    n = [q[1] for q in S.SH if q[0] <= k / 30 + 1e-6][-1]; f = d / f"{k:05d}.jpg"
    if n in ("s2_kiri", "s2_kanan") and f.exists(): f.rename(o / f.name); c += 1
pathlib.Path("hasil/s2.selesai").unlink(missing_ok=True); print("diulang", c)
