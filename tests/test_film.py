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


def _ubah(film, n, f):
    import copy
    d = copy.deepcopy(film[0]); f(d["adegan"][n]); return film[2].Panggung(d, n)


def test_ukur_gerak_menangkap_hentakan(film):
    import ukur_gerak as U
    assert all(U.periksa(g) == [] for g in film[3])
    g = _ubah(film, 1, lambda d: d["tokoh"]["G"].update(gestur=[dict(mulai=5.0, jenis="buka", naik=.07, tahan=.3, turun=.07)]))
    assert any(x[0] == "G" and x[1].startswith("tangan") for x in U.periksa(g))


def test_lari_telapak_tidak_meluncur(film):
    """saat menapak, telapak diam di dunia: gerak mundur telapak = gerak maju badan"""
    from animate import Pose
    g = _ubah(film, 1, lambda d: d.update(gerak=[dict(s="R", mulai=0, dari=[-3.2, .8], ke=[3.2, .8], cara="lari", laju=3.4)]))
    q = g.gerak("R")[0]; assert q["J"] is None and q["b"] == pytest.approx(6.4 / 3.4)
    tinggi = float(g.d["tokoh"]["R"].get("tinggi", 1.0)); X = []
    for T in np.arange(.1, 1.6, 1 / 120):
        c = g.pemeran("R", T); p = c["post"](Pose(), T); X.append((c["pos"][0] * 50 / tinggi + p.foot_L[0], p.foot_L[1]))
    X = np.array(X); tapak = X[:, 1] >= X[:, 1].max() - 1e-6; dua = tapak[1:] & tapak[:-1]
    assert dua.sum() > 20 and np.abs(np.diff(X[:, 0]))[dua].max() < .12 and (~tapak).sum() > 40


def test_tokoh_kabur_tidak_terpotong(film):
    """tepi tokoh di luar fokus memudar sampai habis, tidak terpotong lurus di batas gambarnya"""
    import mesin as F
    pl = (None, None, dict(f=1000, cx=540, cy=960, w=1080, h=1920), None, np.linalg.inv(np.array([[1, 0, 0, 0], [0, 0, -1, -6], [0, 1, 0, 1], [0, 0, 0, 1]], float)))
    d = np.ones((F.H, F.W, 3), np.float32); kosong = np.full((F.H, F.W), 1e-3, np.float32)
    F.actor(d, kosong, pl, F.Cam(pl[2]), dict(ch="fg_genesis", pos=(0, 0), act="idle", focus=14, prm=dict(energy=0)), 0, 5, dict(key=(1, 1, 1)), 0.0)
    a = np.abs(1 - d.mean(2)); assert a.max() > .5
    kol = np.where(a[: F.H // 2].max(0) > .02)[0]; assert a[: F.H // 2, kol[0]].max() < .06 and a[: F.H // 2, kol[-1]].max() < .06


def test_mobil_fisika_dan_suara_selaras():
    """panjang suara = panjang urutan gambar; tiap jalan bersuara; laju wajar"""
    import numpy as np, fisika_mobil as FM, suara_mobil as SM
    for j in FM.SHOT:
        d = dict(mobil="m3", jalan=j); n = FM.frame(d); y = np.asarray(SM.suara("m3", j, 1))
        assert n > 30 and np.isfinite(y).all() and np.abs(y).max() > 1e-3
        assert abs(len(y) / 48000 - n / 30) < .6, (j, len(y) / 48000, n / 30)


def test_shot_mobil_terlalu_panjang_ditolak():
    import adegan, naskah
    f = dict(tokoh={}, plat=dict(a=dict(mobil="m3", jalan="B")), adegan=[dict(id=1, tokoh={}, shot=[dict(mulai=0, plat="a")], akhir=6)])
    with pytest.raises(SystemExit, match="urutan mobilnya hanya"): adegan.Panggung(f, 0) if hasattr(adegan, "Panggung") else None


def test_layar_set_semua_jenis():
    import numpy as np, layar_set as L
    Q = dict(grafik=dict(judul="BITCOIN", akhir=-41.0), kurs=dict(utama=["USD", 16200, 18700], lain=[["SGD", 12500]]), tabel=dict(judul="X", baris=[["14.05", "MEDAN", "TEPAT WAKTU", "DIBATALKAN"]]), peringatan=dict(judul="ATM", besar="TIDAK DAPAT|MELAYANI"), berita=dict(judul="A", sub="B", jalan="C"))
    assert set(L.JENIS) == set(Q) | {"gambar"}
    for n, q in Q.items():
        a, b = (np.asarray(L.JENIS[n](t, dict(q, mulai=0), 960, 560)) for t in (0.0, 2.5))
        assert a.shape == (560, 960, 3) and a.std() > 5, n
        if n != "peringatan": assert (a != b).any(), f"{n} tidak bergerak"


def test_suasana_lokasi_bersuara():
    import numpy as np, suasana as U
    for n, (f, _) in U.LOKASI.items():
        y = U.st(np.asarray(f(U.SR))); assert y.shape[1] == 2 and np.isfinite(y).all() and y.std() > 1e-5, n


def test_tabel_lokasi_kota():
    import sys, jalur
    sys.path.append(str(jalur.FILM / "set/kota")); import view_bo, view_fr
    assert len(view_bo.VIEW) + len(view_fr.VIEW) > 110 and all(len(v) == 7 for v in view_fr.VIEW.values())
    t = (jalur.FILM / "set/kota/set_bo.py").read_text(); assert "/home/user" not in t
    for n, v in view_bo.VIEW.items():
        for p in v.get("p", ()):
            if isinstance(p, str): assert f"def {p}(" in t, (n, p)


def test_nama_salah_ditolak():
    import adegan
    dasar = dict(tokoh=dict(R=dict(ch="sb_raka")), plat=dict(a=dict(set="kota:rs")))
    for salah, cocok in ((dict(ekspresi="sedih_s"), "ekspresi 'sedih_s'.*sedih"), (dict(plat="b"), "plat 'b'"), (dict(gestur=[dict(kata="a", jenis="lambai")]), "gestur 'lambai'"), (dict(reaksi=dict(R="snyum")), "ekspresi 'snyum'")):
        f = dict(dasar, adegan=[dict(id=1, tokoh=dict(R=dict(pos=[0, 0])), dialog=[dict(dict(s="R", t="Halo.", plat="a"), **salah)])])
        with pytest.raises(SystemExit, match=cocok): adegan.Panggung(f, 0)



def test_semua_impor_tersedia():
    """modul yang tertinggal di branch lama membuat satu set gagal hanya saat dirender: temukan di sini"""
    import ast, importlib.util, sys
    D = Path(__file__).resolve().parents[1] / ".claude/skills/ruang-genesis/scripts"; ada = {f.stem for f in D.rglob("*.py")} | {f.name for f in D.rglob("*") if f.is_dir()} | {"bpy", "bpy_extras", "bmesh", "mathutils"}; opsional = {"mido", "sherpa_onnx", "skimage", "onnxruntime"}
    X = []
    for f in D.rglob("*.py"):
        for n in ast.walk(ast.parse(f.read_text())):
            L = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module] if isinstance(n, ast.ImportFrom) and n.module and not n.level else []
            X += [f"{f.name}: {m}" for m in L if (r := m.split(".")[0]) not in ada | opsional and r not in sys.stdlib_module_names and not importlib.util.find_spec(r)]
    assert not X, X


def test_huruf_tidak_bergantung_letak_proyek():
    D = Path(__file__).resolve().parents[1] / ".claude/skills/ruang-genesis/scripts/film"
    assert not [f.name for f in D.rglob("*.py") if "P.parents[1]" in f.read_text()]
