"""Sumber tiap frame EP2 v2: 'baru' (render ulang: lip-sync per fonem) atau 'v1' (sekuens 3D tak berubah, diambil utuh)."""
import json, sys
sys.argv = ["x"]
import ep2 as E
REUSE = {"ladang", "tinggi", "janji", "timbang", "keluarga", "tumbuh"}
B = [s[1] for s in E.SHOTS] + [E.TAIL]; N = 2351
def src(fi):
    T = fi / 30; i = max(k for k in range(len(E.SHOTS)) if B[k] <= T); names = {E.SHOTS[i][0]}
    for k in (i, i + 1):
        if 0 < k < len(E.SHOTS):
            xf = E.SF.get(E.SHOTS[k][0], E.SF_OUT.get(E.SHOTS[k - 1][0], 0))
            if xf and abs(T - B[k]) < xf / 2 + 1 / 30: names |= {E.SHOTS[k - 1][0], E.SHOTS[k][0]}
    return "v1" if names & REUSE else "baru"
seg = []; cur = None
for fi in range(N):
    s = src(fi)
    if s != cur: seg.append([s, fi, fi + 1]); cur = s
    else: seg[-1][2] = fi + 1
json.dump(seg, open("build/rencana_v2.json", "w")); print(int(E.TAIL * 30), "frame (TAIL);", sum(b - a for s, a, b in seg if s == "baru"), "baru;", seg)
