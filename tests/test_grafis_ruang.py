"""grafis cahaya di dalam lokasi, benda jatuh, dan plat pindaian 360 derajat"""
import sys, types
from pathlib import Path
import numpy as np, pytest
FILM = Path(__file__).resolve().parents[1] / ".claude/skills/ruang-genesis/scripts/film"; sys.path.insert(0, str(FILM))
cv2 = pytest.importorskip("cv2")
import grafis_ruang as G


def _panggung(W=270, H=480, D=4.0):
    f = 24 / 36 * H; M = np.array([[1, 0, 0, 0], [0, 0, -1, -D], [0, 1, 0, 1.5], [0, 0, 0, 1.0]])
    cam = types.SimpleNamespace(f=f, tx=0, ty=0, tz=0, s=1.0, sx=0, sy=0, w=W)
    def paste(dst, rgb, a, x, y):
        h, w = a.shape; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 > x0 and y1 > y0: q = a[y0 - y:y1 - y, x0 - x:x1 - x, None]; r = rgb[y0 - y:y1 - y, x0 - x:x1 - x] if rgb.ndim == 3 else rgb; dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - q) + r * q
    return types.SimpleNamespace(W=W, H=H, paste=paste), (None, None, None, M, np.linalg.inv(M)), cam


@pytest.mark.parametrize("jenis", G.JENIS)
def test_semua_jenis_tampak_lalu_hilang(jenis):
    F, pl, cam = _panggung(); jauh = np.full((F.H, F.W), 1 / 60, np.float32); k = dict(jenis=jenis, t=0, s=5.0, pos=(0, .8, 3.2 if jenis in G.BENDA else 1.4 if jenis in ("angka", "jam", "nadi", "susun") else 0), r=.8 if jenis not in G.BENDA else 2)
    im = np.full((F.H, F.W, 3), .3, np.float32); a = G.gambar(im.copy(), jauh, pl, cam, [k], 2.4, F); assert np.abs(a - im).max() > .08 and np.isfinite(a).all()
    assert np.allclose(G.gambar(im.copy(), jauh, pl, cam, [k], 5.5, F), im)


def test_terhalang_benda_di_depan():
    F, pl, cam = _panggung(); k = dict(jenis="jam", t=0, s=5.0, pos=(0, 2, 1.6), r=.8, pantul=0); im = np.full((F.H, F.W, 3), .3, np.float32)
    dekat = np.full((F.H, F.W), 1 / 1.5, np.float32); assert np.allclose(G.gambar(im.copy(), dekat, pl, cam, [k], 2, F), im)


def test_lapis_depan_dan_belakang_tokoh():
    F, pl, cam = _panggung(); k = dict(jenis="orbit", t=0, s=6.0, pos=(0, 0, 1), r=.8, pantul=0); jauh = np.full((F.H, F.W), 1 / 60, np.float32); im = np.full((F.H, F.W, 3), .3, np.float32)
    b, d = (np.abs(G.gambar(im.copy(), jauh, pl, cam, [k], 3, F, 4.0, x) - im).max(2) > .05 for x in (False, True)); assert b.any() and d.any() and (b & d).sum() < .5 * min(b.sum(), d.sum())


def test_plat_360(tmp_path, monkeypatch):
    import foto360 as Q, json
    g = np.zeros((256, 512, 3), np.uint8); g[:128] = (200, 160, 120); g[128:] = (60, 80, 100); monkeypatch.setattr(Q, "unduh_gambar", lambda n: g)
    Q.render(dict(set="foto360:uji", jauh=40, kabut=.4, basah=.5, malam=.3), tmp_path, True); z = np.load(tmp_path / "depth.npy"); c = json.loads((tmp_path / "cam.json").read_text())
    assert z.shape == (c["h"], c["w"]) and z[-1].mean() < 4 < z[c["h"] // 4].mean() and (tmp_path / "plate.png").exists()


def test_kembang_api_bentuk_dan_kertas_tanpa_huruf():
    """motion graphics bergambar: bentuk kembang api simetris, lembar kertas bawaan berupa gambar"""
    import alam as AL
    for n in ("kupu", "hati"):
        P = AL._titik_bentuk(n); assert len(P) > 60 and abs(P[:, 0].mean()) < .05 and np.abs(P).max() < 1.2
    assert all(G._halaman(i).std() > .05 for i in range(6)) and not np.array_equal(G._halaman(0), G._halaman(1))


def test_lambang_keutuhan_diri_terdaftar_dan_terbatas():
    import lambang_diri as LD
    for j in LD.JENIS:
        assert j in G.JENIS
        for t in (.0, .3, 1.4, 2.6, 3.9):
            for A, B, v, tb, c in G._ruas({"jenis": j, "putus_": 1.2, "belah_": 1.2, "titik": [[0, 0], [1, 1]]}, t, 4.0, 0):
                assert A.shape == B.shape and len(v) == len(A) and np.isfinite(A).all() and np.isfinite(B).all() and np.isfinite(v).all()
                assert v.min() >= -1e-6 and v.max() <= 2.5, (j, t)


def test_peristiwa_putus_mengubah_keadaan():
    """sosok luruh, hidup yang mengorbit buyar, dan dunia jatuh setelah `putus`"""
    kuat = lambda j, t: sum(float(v.sum()) for _, _, v, _, _ in G._ruas({"jenis": j, "putus_": 1.5}, t, 9.0, 0))
    for j in ("sosok", "tatasurya"): assert kuat(j, 5.0) < .15 * kuat(j, 1.45), j
    tinggi = lambda t: np.mean([A[:, 2].mean() for A, *_ in G._ruas({"jenis": "dunia", "putus_": 1.5}, t, 9.0, 0) if len(A) > 50])
    assert tinggi(2.9) < tinggi(1.4) - .8


def test_butir_jauh_tetap_tergambar():
    """butir tipis di kejauhan dulu hilang mendadak; sekarang sosok tetap terlihat saat menjauh"""
    F_, pl, cam = _panggung(); inv = np.full((F_.H, F_.W), 1 / 60, np.float32); k = {"jenis": "sosok", "t": 0.0, "s": 9.0}
    for y in (2.0, 6.0, 12.0):
        im = np.full((F_.H, F_.W, 3), .05, np.float32); o = G.gambar(im.copy(), inv, pl, cam, [{**k, "pos": [0, y, 0]}], 3.0, F_); assert (o - im).max() > .15, y
