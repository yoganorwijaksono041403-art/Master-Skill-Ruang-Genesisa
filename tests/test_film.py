"""Mode film: aturan yang dikunci dari koreksi pengguna (bibir, pendengar, tangan bulat, siku, langkah, waktu)."""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
SK = ROOT / ".claude/skills/ruang-genesis"
for m in ("cv2", "scipy", "soundfile"):
    pytest.importorskip(m)


@pytest.fixture(scope="module")
def film():
    """proyek uji tanpa folder suara/plat: garis waktu memakai perkiraan, jadi tes tidak perlu render"""
    import tempfile
    d = Path(tempfile.mkdtemp()); (d / "film.yaml").write_text((ROOT / "projects/uji-film/film.yaml").read_text())
    os.environ["RG_FILM"] = str(d)
    for q in ("film", "film/set", "."):
        sys.path.insert(0, str(SK / "scripts" / q))
    import adegan, naskah
    f = naskah.muat()
    return f, naskah, adegan, [adegan.Panggung(f, i) for i in range(len(f["adegan"]))]


def test_angka_yaml_tanpa_nol(film):
    N = film[1]
    assert N.angka({"a": ["-.55", "teks", "+.5"]}) == {"a": [-.55, "teks", .5]}


def test_hanya_pembicara_menggerakkan_bibir(film):
    for g in film[3]:
        for l in g.a.L:
            T = np.arange(l["a"], l["b"], 1 / 30)
            assert max(b[1] for b in (g.a.mulut(l["s"], t) for t in T) if b) > .2
            assert not any(g.a.mulut(k, t) for k in g.urut if k != l["s"] for t in T)
        assert all(g.a.mulut(k, 0.0) is None for k in g.urut)          # diam sebelum kalimat pertama


def test_bibir_menutup_di_mbp():
    from fonem import bibir, bunyi_ejaan
    TR = bunyi_ejaan("mama", 0, .6)
    m = next(q for q in TR if q[3])
    assert bibir(TR, (m[0] + m[1]) / 2)[1] == 0
    assert max(bibir(TR, t / 100)[1] for t in range(60)) > .5
    assert bibir(TR, 2.0) is None


def test_urutan_shot(film):
    for g in film[3]:
        S = g.a.SH
        assert S[0]["t"] == 0 and all(b["t"] - a["t"] >= .5 for a, b in zip(S, S[1:]))
        assert not any(a["plat"] == b["plat"] == c["plat"] for a, b, c in zip(S, S[1:], S[2:]))


def test_ekspresi_tidak_meloncat(film):
    for g in film[3]:
        for k in g.urut:
            g.a.wajah(k, 0); r = g.a._run[k]
            assert all(b[0] - a[0] >= .35 for a, b in zip(r[1:], r[2:]))


def test_potongan_subtitle(film):
    N = film[1]
    for g in film[3]:
        for l in g.a.L:
            P = N.potongan(l["w"])
            assert [w for r in P for w in r] == l["w"] and all(len(r) <= 6 for r in P)


def test_waktu_ungkapan(film):
    a = film[3][0].a
    assert a.t("akhir:0+0.5") == pytest.approx(a.Z[0] + .5) and a.t("kata:0:kosong") > a.A[0] and a.t("tamat") == a.END
    with pytest.raises(SystemExit):
        a.t("kata:0:tidakada")


def test_gerak_tokoh_mulus_dan_siku_benar(film):
    """tangan dan siku tidak pernah melompat antarframe; pendengar tidak bergestur"""
    from animate import skeleton
    for g in film[3]:
        for k in g.urut:
            lama = None
            for j in range(0, int(g.a.END * 30), 1):
                T = j / 30; c = g.pemeran(k, T)
                from animate import pose_at
                p = c["post"](pose_at(c["act"], T - c["t0"], 99, c["prm"]), T - c["t0"]); sk = skeleton(p); q = np.array([*sk["armL"][1], *sk["armL"][2], *sk["armR"][1], *sk["armR"][2]])
                if lama is not None: assert np.abs(q - lama).max() < 4.0, (g.a.id, k, T, np.abs(q - lama).max())
                lama = q


def test_telapak_terkunci_saat_berjalan(film):
    """telapak yang menapak tidak meluncur di tanah, dan berangkat/berhenti tanpa lompatan"""
    g = film[3][1]; q = g.gerak("R")[0]; J = q["J"]
    for k in "LR":
        diam = 0
        for j in range(int(q["a"] * 60), int(q["b"] * 60) + 30):
            (x0, y0), (x1, y1) = J._fx(k, j / 60), J._fx(k, (j + 1) / 60)
            if y0 == y1 == 0: assert abs(x1 - x0) < .01; diam += 1
        assert diam > 20
    X = np.array([g.pos("R", j / 30)[0] for j in range(int(g.a.END * 30))])
    assert X[0] == pytest.approx(-2.6, abs=.02) and X[-1] == pytest.approx(-.55, abs=.02) and np.abs(np.diff(X)).max() < .05 and (np.diff(X) > -.002).all()


def test_tokoh_berjalan_ke_arah_wajahnya(film):
    for g in film[3]:
        for q in g.d.get("gerak") or []:
            T = g.a.t(q["mulai"]) + .3
            assert g.hadap(q["s"], T) == (1 if q["ke"][0] > q["dari"][0] else -1)


def test_mbrola_waktu_fonem():
    import shutil
    if not shutil.which("mbrola"): pytest.skip("mbrola tidak terpasang")
    import fonem
    y, k, b = fonem.mbrola("Buat siapa? Yang diundang sudah datang.")
    assert [w[0] for w in k] == "Buat siapa? Yang diundang sudah datang.".split()
    assert all(x[2] > x[1] for x in k) and all(p[2] <= q[1] + 1e-6 for p, q in zip(k, k[1:])) and b[-1][1] <= len(y) / fonem.SR + .05


def test_layar_ponsel():
    import layar
    for q in (dict(jenis="chat", nama="Clara", pesan=[dict(pada=0, t="Halo")]), dict(jenis="panggilan", nama="Raka"), dict(jenis="tagihan", kartu=[dict(pada=0, judul="Listrik", nilai="Rp1")]), dict(jenis="rekening", nama="Raka", dari=2, ke=1)):
        im = layar.sisipan(np.full((480, 270, 3), .4, np.float32), 1.0, .5, q)
        assert im.shape == (480, 270, 3) and np.isfinite(im).all()


@pytest.mark.parametrize("ch", ["fg_genesis", "sb_raka", "sb_dimas", "sb_riki", "sb_andre", "sb_risky", "pw_clara", "pw_salma"])
def test_tokoh_tetap_tergambar_dan_kepala_tidak_bolong(ch):
    from akting import tokoh
    from character import draw_character
    a = np.asarray(draw_character(tokoh(1.0), ch, px_per_unit=4.0)[0])[..., 3]; y, x = np.where(a > 128); h = y.max() - y.min(); y0 = y.min()
    baris = a[y0 + int(h * .15)]; q = np.where(baris > 128)[0]
    assert h > 250 and (baris[q[0] + 3:q[-1] - 3] > 200).all()          # tidak ada lubang di dahi/kepala
