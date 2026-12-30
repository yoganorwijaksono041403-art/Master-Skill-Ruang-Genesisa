"""QC gerak & bibir episode 3"""
import ep3 as V, numpy as np
from animate import pose_at
ts = np.arange(4.2, V.END, 1 / 30); talk = lambda sp, T: any(a - .03 <= T <= b + .06 for (s, i), (a, b) in V.LN.items() if s == sp)
def rev(x, th):
    n = 0; ext = x[0]; d = 0
    for v in x:
        if d == 0:
            if abs(v - x[0]) > th: d = np.sign(v - x[0]); ext = v
        elif (v - ext) * d > 0: ext = v
        elif (ext - v) * d > th: d = -d; ext = v; n += 1
    return n
for nm, fn, sp in (("Genesis", V.GEN, "G"), ("Riki", V.RIK, "R")):
    P = [(lambda c: c["post"](pose_at("duduk", 21, 5, dict(c["prm"], seed=c["seed"])), 1))(fn(T, V.WARMK)) for T in ts]; h = np.array([[*p.hand_L, *p.hand_R] for p in P]); mv = np.abs(np.diff(h, axis=0)).max(1) * 30 > 1; st = sum(1 for a, b in zip(mv, mv[1:]) if b and not a); tk = np.array([talk(sp, T) for T in ts]); mo = np.array([bool(p.mouth_shape) and p.mouth_shape[1] > .02 for p in P]); bl = np.array([p.eye_open for p in P]) < .5
    print(f"{nm} ({len(ts)/30:.0f} dtk): tangan diam {100*(1-mv.mean()):.0f}%, gestur {st//2 or st}x | kepala balik arah {rev(np.array([p.head_tilt for p in P]), .8)}x | badan {rev(np.array([p.lean for p in P]), .8)}x | mulut terbuka saat diam {(mo & ~tk).sum()} frame | kedip {sum(1 for a, b in zip(bl, bl[1:]) if b and not a)}x")
c = [x for x in V.TR if x[3] and x[4] == "R"]; ok = sum(1 for x in c if (V.mulut("R", (x[0] + x[1]) / 2) or (0, 0))[1] < .05); print("bibir menutup di m/b/p:", ok, "/", len(c))
x, sr = V.wav("R"); L = []; M = []
for (s, i), (a, b) in V.LN.items():
    if s == "R":
        for T in np.arange(a, b, 1 / 30): L.append(V.level("R", T)); q = V.mulut("R", T); M.append(q[1] if q else 0)
print("korelasi bukaan vs suara", {k: round(float(np.corrcoef(np.roll(M, k), L)[0, 1]), 2) for k in range(-4, 5, 2)})
