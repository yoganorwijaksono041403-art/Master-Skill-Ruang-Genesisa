"""GENESIS dan karakter lama tidak boleh berubah satu piksel pun oleh modul gaya_pria."""
import subprocess, sys
from pathlib import Path
S = Path(__file__).resolve().parents[1] / ".claude/skills/ruang-genesis/scripts"
KODE = """
import sys, hashlib; sys.path.insert(0, %r)
import character as CH
from animate import Pose
h = hashlib.sha256()
for c in ("fg_genesis", "rg-main", "ll_ibu", "fg_barista"):
    for v in ("front", "three_quarter", "side", "back"):
        for e in ("netral", "senang", "sedih"): h.update(CH.draw_character(Pose(view=v, expression=e, mouth_open=.4), c, 7)[0].tobytes())
print(h.hexdigest())
"""


def jalan(matikan):
    k = KODE % str(S)
    if matikan:      # cegah pemasangan modul: jalur mesin lama murni
        k = "import sys, types; m = types.ModuleType('gaya_pria'); m.install = lambda: None; sys.modules['gaya_pria'] = m\n" + k
    return subprocess.run([sys.executable, "-c", k], capture_output=True, text=True, check=True).stdout.strip()


def test_genesis_tidak_berubah():
    assert jalan(False) == jalan(True)


def test_sahabat_semua_sudut():
    sys.path.insert(0, str(S))
    from animate import Pose
    from character import draw_character
    for c in ("sb_raka", "sb_risky", "sb_dimas", "sb_riki", "sb_andre", "sb_barista", "sb_mentor", "sb_relasi", "sb_temana", "sb_temanb"):
        for v in ("front", "three_quarter", "side", "back"):
            for f in (1, -1): assert draw_character(Pose(view=v, facing=f), c, 5)[0].getbbox()


def test_kepala_tidak_berlubang():
    """seluruh bidang kepala harus buram penuh: latar tidak boleh tembus lewat kilau dahi"""
    sys.path.insert(0, str(S))
    import numpy as np
    from animate import HEAD_R, Pose, skeleton
    from character import draw_character
    for c in ("fg_genesis", "rg-main", "sb_raka", "sb_dimas", "ll_wanita"):
        for v in ("front", "three_quarter", "side", "back"):
            for f in (1, -1):
                p = Pose(view=v, facing=f, expression="tenang"); im, (ax, ay) = draw_character(p, c, 8); a = np.asarray(im)[..., 3]
                hx, hy = skeleton(p)["head"]; Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]
                m = np.hypot(X - ax - hx * 8, Y - ay - hy * 8) < (HEAD_R - 1.5) * 8
                assert a[m].min() >= 250, (c, v, f, int(a[m].min()))


def test_gerak_mulus():
    """siku tidak melompat, tangan tidak menyentak, telapak yang menapak tidak meluncur"""
    sys.path.insert(0, str(S)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "projects/umur20"))
    import numpy as np
    import animate as A
    import gerak as G
    for ch in G.MAIN:
        T = np.arange(0, G.D_, 1 / 30); K = [A.skeleton(G.pose_adegan(ch, t)) for t in T]; jl = G.adegan(ch).get("langkah"); X = np.array([jl.x(t) if jl else 0 for t in T])
        for a in ("armL", "armR"):
            e = np.array([np.subtract(k[a][1], k[a][0]) for k in K]); h = np.array([np.subtract(k[a][2], k[a][0]) for k in K])
            assert np.abs(np.diff(e, axis=0)).max() < 2.5 and np.linalg.norm(np.diff(h, 2, axis=0), axis=1).max() < 1.0, ch
        for l in ("legL", "legR"):
            q = np.array([k[l][2] for k in K]); q[:, 0] += X; dn = q[:, 1] > q[:, 1].max() - .08; assert np.abs(np.diff(q[:, 0]))[dn[1:] & dn[:-1]].max(initial=0) < .05, ch
