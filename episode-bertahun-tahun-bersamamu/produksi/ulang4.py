import sys, pathlib; sys.argv = ["x", "4"]
import adegan as S
KUR = S.KURSI; d = pathlib.Path("hasil/s4"); o = pathlib.Path("hasil/s4_sentak"); o.mkdir(exist_ok=True); c = 0
for k in range(int(S.END * 30)):
    T = k / 30; i = S.bicara(T); q = S.L[i]["s"] if i is not None else None; beda = False
    for s in "RKDG":
        if s == "G" and T < S.T_DUDUK + .4: continue
        x, y, dd = KUR[s]; lama = (1.6 if q == s else 0, .5 * (1 if (KUR[q][0] - x) * dd > 0 else -.4) if q and q != s else .5); beda |= abs(lama[0] - 1.6 * S.condong(s, T)) > .02 or abs(lama[1] - S.lirik(s, T, x, dd, KUR)) > .01
    f = d / f"{k:05d}.jpg"
    if beda and f.exists(): f.rename(o / f.name); c += 1
pathlib.Path("hasil/s4.selesai").unlink(missing_ok=True); print("Scene 4 diulang", c, "dari", int(S.END * 30))
