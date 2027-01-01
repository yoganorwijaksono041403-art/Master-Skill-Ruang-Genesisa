"""Ukur kehalusan gerak tiap tokoh dari pose (tanpa merender): laju dan hentakan (perubahan laju per frame) tangan, kepala, dan badan.

  python3 ukur_gerak.py projects/<id>      # hanya mencetak yang melewati ambang
Ambang berasal dari The Fake Rich EP1 v2: laju 2,3 satuan/frame, hentakan 0,9 satuan/frame^2 (50 satuan = 1 meter pada tokoh tinggi 1).
"""
import os, sys
from pathlib import Path
import numpy as np
LAJU, HENTAKAN = 2.3, .9


def titik(p):
    T = lambda a3, a2: np.array(a3 if a3 is not None else (*(a2 or (0, 0)), 0), float); return dict(tangan_L=T(p.arm3_L, p.hand_L), tangan_R=T(p.arm3_R, p.hand_R), badan=np.array([p.lean * .5, p.root_dy, 0]), kepala=np.array([(p.head_yaw or 0) * .3, p.head_tilt * .4, (p.head_pitch or 0) * .3]))


CEPAT = {"lari"}
def periksa(g):
    """g = Panggung satu adegan -> [(tokoh, bagian, detik, laju, hentakan)] yang melewati ambang; potongan shot dan langkah kaki dikecualikan"""
    from animate import Pose
    a = g.a; o = []; n = int(a.END * 30)
    for k in g.urut:
        Q = {}; w = []
        for i in range(n):
            T = i / 30; q = None
            if g.hadir(k, T): c = g.pemeran(k, T); q = titik(c["post"](Pose(), T)) if c["act"] != "walk" else None
            w.append((q, any(x["a"] - .1 <= T <= x["b"] + .1 for x in g.gerak(k)), a.shot_di(T)[0], g.hadap(k, T), bool(g.duduk(k, T)), ((a.shot_di(T)[1].get("main") or {}).get(k) or {}).get("aksi") in CEPAT))
        for b in ("tangan_L", "tangan_R", "badan", "kepala"):
            puncak = None
            for i in range(1, n - 1):
                J = w[i - 1:i + 2]
                if any(q[0] is None or q[1] for q in J) or len({q[2:] for q in J}) > 1: continue
                x, y, z = (q[0][b] for q in J); v = float(np.linalg.norm(z - y)); h = float(np.linalg.norm(z - 2 * y + x))
                f = 2.2 if w[i][5] else 1.0          # berlari: ayunan lengan memang cepat, ambang duduk-mengobrol tidak berlaku
                if (v > LAJU * f or h > HENTAKAN * f) and (puncak is None or h > puncak[4]): puncak = (k, b, i / 30, round(v, 2), round(h, 2))
            if puncak: o.append(puncak)
    return o


def hidup(g):
    """kebalikan dari `periksa`: mencari tokoh yang membeku, serempak, atau berulang -> daftar masalah (kosong = lulus)"""
    import hidup as HD
    X = []; h = g.hidup
    for k in g.urut:
        if h.o[k]["kadar"] <= 0: continue
        K = h.K[k]; gab = np.stack([K["yaw"] * .3, K["tunduk"] * .3, K["miring"] * .4, K["condong"] * .5, K["w"] * 1.7, K["dada"] * .8, K["lx"] * 3, K["bahuL"], K["bahuR"], K["tyL"], K["tyR"]]); n = int(1.5 * HD.HZ)
        beku = [round(i / HD.HZ - 1, 1) for i in range(HD.HZ, h.n - n - HD.HZ, HD.HZ // 2) if np.ptp(gab[:, i:i + n], axis=1).max() < .12]
        if beku: X.append(f"{k} membeku @{beku[0]} dtk")
        J = [j for t, j in sorted(h.jadwal[k]) if j in HD.JENIS]; ul = [j for a, j in zip(J, J[1:]) if a == j]
        if len(J) > 5 and len(ul) > .25 * len(J): X.append(f"{k} mengulang {ul[0]}")
        bk = np.diff([b for b, _g in h.kedip[k]]); bk = bk[bk > .5]
        if len(bk) > 5 and bk.std() / bk.mean() < .15: X.append(f"{k} berkedip seperti metronom")
    ada = getattr(g, "hadir", lambda k, t: True); B = [(t, k) for k in g.urut for t, j in h.jadwal[k] if j in HD.BADAN and 0 <= t < h.END and ada(k, t)]; s = sum(any(q != k and abs(t - u) < .12 for u, q in B) for t, k in B)
    if len(B) > 8 and s > .2 * len(B): X.append(f"{s} dari {len(B)} gerak badan dimulai serempak antartokoh")
    return X


if __name__ == "__main__":
    os.environ["RG_FILM"] = str(Path(sys.argv[1]).resolve())
    import jalur, naskah as N, adegan as AD
    film = N.muat()
    for i, d in enumerate(film["adegan"]):
        g = AD.Panggung(film, i); r = periksa(g); [print("  hidup:", x) for x in hidup(g)]; print(f"adegan {d.get('id', i + 1)}:", "halus" if not r else ""); [print("  %s %s @%.2f dtk laju %.2f hentakan %.2f" % x) for x in r]
