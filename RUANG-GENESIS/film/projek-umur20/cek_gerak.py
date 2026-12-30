"""QC gerak: hitung gerak berarti, bolak-balik kepala/badan, mulut saat mendengarkan, kedipan. python cek_gerak.py <modul>"""
import importlib, sys, numpy as np
import film; from animate import pose_at
V = importlib.import_module(sys.argv[1]); ts = np.arange(0, V.TAIL - 1.2, 1 / 30); talk = {"g": lambda T: V.T_G <= T <= V.T_G + 6.2, "r": lambda T: V.T_R1 + 1.1 <= T <= V.T_R1 + 5.2 or V.T_R2 <= T <= V.T_R2 + 1.95}
for nm, fn, w in (("Genesis", V.genesis, "g"), ("Riki", V.riki, "r")):
    P = []
    for T in ts: c = fn(T, V.WARMK); P.append(c["post"](pose_at("duduk", 1, 5, dict(c["prm"], seed=c["seed"])), 1))
    def rev(x, th):                      # jumlah pembalikan arah dengan amplitudo > th
        n = 0; ext = x[0]; d = 0
        for v in x:
            if d >= 0 and v > ext or d <= 0 and v < ext: ext = v if d else ext; 
            if d == 0 and abs(v - x[0]) > th: d = np.sign(v - x[0]); ext = v
            elif d and (v - ext) * -d > th: d = -d; ext = v; n += 1
        return n
    hd = np.array([p.head_tilt for p in P]); ln = np.array([p.lean for p in P]); h = np.array([[*p.hand_L, *p.hand_R] for p in P]); sp = np.abs(np.diff(h, axis=0)).max(1) * 30; mv = sp > 1.0; st = sum(1 for a, b in zip(mv, mv[1:]) if b and not a)
    m = np.array([p.mouth_open for p in P]); tk = np.array([talk[w](T) for T in ts]); bl = np.array([p.eye_open for p in P]) < .5; nb = sum(1 for a, b in zip(bl, bl[1:]) if b and not a)
    print(f"{nm}: tangan diam {100 * (1 - mv.mean()):.0f}% waktu, mulai gerak {st}x | kepala balik arah {rev(hd, .6)}x | badan balik arah {rev(ln, .4)}x | mulut bergerak saat TIDAK bicara {(m[~tk] > .02).sum()} frame | kedip {nb}x")
