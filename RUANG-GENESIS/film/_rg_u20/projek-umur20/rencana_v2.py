"""Tentukan sumber tiap frame v2: 'baru' (render ulang dengan rig/lip-sync revisi) atau 'v1' (shot tanpa perubahan, plate-nya
tidak tersimpan, diambil utuh dari film v1 tanpa filter). Keluaran: daftar segmen (sumber, frame_awal, frame_akhir)."""
import json
import ep1 as E
REUSE = {"garis", "tuntut", "fondasi", "jadi", "m_kantor", "m_baca", "ortu"}
B = [s[1] for s in E.SHOTS] + [E.TAIL]; N = int(E.TAIL * 30)
def src(fi):
    T = fi / 30; i = max(k for k in range(len(E.SHOTS)) if B[k] <= T); names = {E.SHOTS[i][0]}
    for k in (i, i + 1):                                   # frame transisi silang ikut shot tetangga
        if 0 < k < len(E.SHOTS):
            xf = E.SF.get(E.SHOTS[k][0], E.SF_OUT.get(E.SHOTS[k - 1][0], 0))
            if xf and abs(T - B[k]) < xf / 2 + 1 / 30: names |= {E.SHOTS[k - 1][0], E.SHOTS[k][0]}
    return "v1" if names & REUSE else "baru"
seg = []; cur = None
for fi in range(N):
    s = src(fi)
    if s != cur: seg.append([s, fi, fi + 1]); cur = s
    else: seg[-1][2] = fi + 1
json.dump(seg, open("build/rencana_v2.json", "w")); print(N, "frame;", sum(b - a for s, a, b in seg if s == "baru"), "baru;", len(seg), "segmen"); print(seg)
