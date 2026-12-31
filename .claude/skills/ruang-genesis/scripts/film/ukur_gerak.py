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


def periksa(g):
    """g = Panggung satu adegan -> [(tokoh, bagian, detik, laju, hentakan)] yang melewati ambang; potongan shot dan langkah kaki dikecualikan"""
    from animate import Pose
    a = g.a; o = []; n = int(a.END * 30)
    for k in g.urut:
        Q = {}; w = []
        for i in range(n):
            T = i / 30; q = None
            if g.hadir(k, T): c = g.pemeran(k, T); q = titik(c["post"](Pose(), T)) if c["act"] != "walk" else None
            w.append((q, any(x["a"] - .1 <= T <= x["b"] + .1 for x in g.gerak(k)), a.shot_di(T)[0], g.hadap(k, T), bool(g.duduk(k, T))))
        for b in ("tangan_L", "tangan_R", "badan", "kepala"):
            puncak = None
            for i in range(1, n - 1):
                J = w[i - 1:i + 2]
                if any(q[0] is None or q[1] for q in J) or len({q[2:] for q in J}) > 1: continue
                x, y, z = (q[0][b] for q in J); v = float(np.linalg.norm(z - y)); h = float(np.linalg.norm(z - 2 * y + x))
                if (v > LAJU or h > HENTAKAN) and (puncak is None or h > puncak[4]): puncak = (k, b, i / 30, round(v, 2), round(h, 2))
            if puncak: o.append(puncak)
    return o


if __name__ == "__main__":
    os.environ["RG_FILM"] = str(Path(sys.argv[1]).resolve())
    import jalur, naskah as N, adegan as AD
    film = N.muat()
    for i, d in enumerate(film["adegan"]):
        r = periksa(AD.Panggung(film, i)); print(f"adegan {d.get('id', i + 1)}:", "halus" if not r else ""); [print("  %s %s @%.2f dtk laju %.2f hentakan %.2f" % x) for x in r]
