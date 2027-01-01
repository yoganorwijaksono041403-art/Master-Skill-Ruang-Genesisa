"""mode film: aksi pustaka per shot (`main`), kamera bebas di pindaian 360, gaya sinema, simbol kartun mati, lambang pilar"""
import copy, os, sys
from pathlib import Path
import numpy as np, pytest
FILM = Path(__file__).resolve().parents[1] / ".claude/skills/ruang-genesis/scripts/film"; sys.path.insert(0, str(FILM))
cv2 = pytest.importorskip("cv2")


@pytest.fixture(scope="module")
def panggung(tmp_path_factory):
    d = tmp_path_factory.mktemp("aksi"); lama = os.environ.get("RG_FILM"); from conftest import alih_proyek; alih_proyek(d)
    import adegan, foto360, mesin, naskah
    g = np.zeros((512, 1024, 3), np.uint8); g[:256] = (200, 160, 120); g[256:] = (60, 80, 100); asli = foto360.unduh_gambar; foto360.unduh_gambar = lambda n: g; foto360._P.clear(); mesin.setup(True, "tegak")
    film = dict(judul="u", nama="u", gaya="genesis", tokoh=dict(G=dict(ch="fg_genesis"), D=dict(ch="sb_dimas")), plat=dict(a=dict(set="foto360:uji", jauh=40, kamera=dict(jarak=3.0))),
                adegan=[dict(id="u", dialog=[], durasi=4.0, tokoh=dict(G=dict(pos=[0, 0]), D=dict(pos=[0, 0])), shot=[dict(mulai=0, plat="a", kam="orbit", main=dict(G=dict(aksi="menulis", di=[0, 0])))])])
    yield film, adegan, foto360; foto360.unduh_gambar = asli; foto360._P.clear()
    os.environ.pop("RG_FILM", None) if lama is None else os.environ.update(RG_FILM=lama)


def _main(film, main, **z): f = copy.deepcopy(film); f["adegan"][0]["shot"][0].update(main=main, **z); return f


def test_hanya_tokoh_di_main_yang_hadir(panggung):
    film, A, _ = panggung; p = A.Panggung(film, 0); assert p.hadir("G", 1) and not p.hadir("D", 1)


def test_aksi_menggerakkan_tokoh(panggung):
    film, A, _ = panggung; a = np.asarray(A.Panggung(_main(film, dict(G=dict(aksi="menulis", di=[0, 0])), kam="diam"), 0).gambar(.6)).astype(int); b = np.asarray(A.Panggung(_main(film, dict(G=dict(aksi="bersila", di=[0, 0])), kam="diam"), 0).gambar(.6)).astype(int)
    assert a.shape[0] > a.shape[1] and np.abs(a - b).max() > 60


def test_aksi_di_tempat_tidak_hanyut(panggung):
    film, A, F = panggung; import mesin
    c = A.Panggung(_main(film, dict(G=dict(aksi="berkoper", di=[0, 0]))), 0).pemeran("G", 3.5); assert abs(mesin.pose_tokoh(c, 3.5, 4)[0].root_dx) <= 7


def test_nama_aksi_salah_ditolak(panggung):
    film, A, _ = panggung
    with pytest.raises((SystemExit, ValueError)): A.periksa_nama(_main(film, dict(G=dict(aksi="terbang_ke_bulan", di=[0, 0]))), 0)


@pytest.mark.parametrize("g", ["orbit", "crane", "rendah", "atas", "masuk", "keluar", "vertigo", "geser", "miring", "genggam", "dekat", "diam"])
def test_kamera_bebas(panggung, g):
    _, _, F = panggung; d = dict(set="foto360:uji", jauh=40, kamera=dict(jarak=3.0)); k = [F.kamera(d, dict(kam=g, t=0), u, u * 2, 2, (0, 0)) for u in (0, 1)]
    for q in k: im, inv, M, f = F.hidup(d, q, 270, 480); assert np.isfinite(im).all() and inv.min() > 0 and 0 < q["C"][2] < 5
    assert np.allclose(M[:3, :3] @ M[:3, :3].T, np.eye(3), atol=1e-6)


def test_simbol_kartun_mati_di_mode_film(panggung):
    import character as C; assert C.SIMBOL is False
    class P:
        def __getattr__(s, n): raise AssertionError(n)
    C.draw_extras(P(), (0, 0), ["exclaim2", "question", "crown_mini", "sparkle", "sweat"])


@pytest.mark.parametrize("n", ["genesis", "dingin", "hangat"])
def test_gaya_sinema(n):
    import gaya_sinema as G; a = np.random.default_rng(1).random((480, 270, 3)).astype(np.float32); b = G.terapkan(a.copy(), n, 270, 480); assert b.min() >= 0 and b.max() <= 1 and np.abs(a - b).mean() > .01


def test_melompat_tidak_terpotong(panggung):
    """kepala saat melompat tetap bundar: lebar baris teratas jauh lebih kecil daripada lebar kepala"""
    film, A, _ = panggung; f = _main(film, dict(G=dict(aksi="jump_forward", di=[0, 0], sejak=0)), kam="diam"); a, b = (np.asarray(A.Panggung(x, 0).gambar(.62)).astype(int) for x in (f, _main(film, {}, kam="diam"))); m = np.abs(a - b).max(2) > 70; m = m & (cv2.erode(m.astype(np.uint8), np.ones((3, 3))) > 0); y = np.flatnonzero(m.sum(1) > 0); assert len(y) and m[y[0]].sum() < .75 * m.sum(1).max()
