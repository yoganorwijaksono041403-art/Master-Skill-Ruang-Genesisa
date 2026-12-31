"""Pengatur produksi: brief yang berbeda memilih mode, modul, dan mesin yang berbeda; status kemampuan berbukti; plat grafis benar-benar tergambar."""
import sys
from pathlib import Path
import numpy as np, pytest
SK = Path(__file__).resolve().parents[1] / ".claude/skills"; RG = SK / "ruang-genesis"; sys.path.insert(0, str(RG / "scripts"))
import studio as ST


@pytest.mark.parametrize("teks,mode,mesin", [
    ("film pendek Genesis dan Raka di kafe, dialog, 40 detik", "A", "film"),
    ("video narasi tentang kebiasaan menunda, 60 detik", "A", "narasi"),
    ("motion graphics data keuangan tanpa tokoh, mendatar, 30 detik", "B", "gerak-grafis"),
    ("simulasi pabrik industri dengan lengan robot, 10 detik", "B", "dunia-3d"),
    ("animasi kartun lucu untuk anak, 20 detik", "B", "animasi-2d"),
    ("cerita persahabatan", "A", "film"),
    ("horor di rumah sakit 60 detik dengan asap", "A", "film"),
    ("drama buruh pabrik yang kehilangan pekerjaan", "A", "film"),
    ("iklan produk parfum 15 detik tanpa tokoh", "B", "dunia-3d"),
])
def test_brief_memilih_mode(teks, mode, mesin):
    r = ST.rencana({"permintaan": teks}); assert r["mode"] == mode and mesin in r["mesin"], r


def test_kartun_tidak_pernah_otomatis():
    for t in ("cerita lucu tentang tetangga", "jangan kartun, dunia nyata, Genesis di pantai", "bukan gaya kartun, 20 detik", "edukasi anak"):
        assert "animasi-2d" not in ST.rencana({"permintaan": t})["mesin"], t


def test_tokoh_tetap_tidak_diganti_gaya():
    r = ST.rencana({"permintaan": "Genesis menjelaskan infografis inflasi"}); assert r["mode"] == "A" and "gerak-grafis" in r["mesin"]


def test_yang_belum_bisa_dikatakan_terus_terang():
    r = ST.rencana({"permintaan": "motion capture penari, 10 detik"}); assert r["status"] == "TIDAK" and any("belum didukung" in p for p in r["peringatan"])
    assert any("jam" in p for p in ST.rencana({"permintaan": "simulasi laut badai 60 detik"})["peringatan"])


def test_modul_hanya_yang_perlu():
    r = ST.rencana({"permintaan": "infografis data penjualan tanpa tokoh, 15 detik"}); assert "efek" not in r["modul"] and "gerak_grafis" in r["modul"] and len(r["modul"]) < len(ST.MODUL)


def test_registri_lengkap_dan_berbukti():
    assert len(ST.GENRE) == 27 and len(ST.MODUL) == 16
    for n, m in ST.MODUL.items():
        assert {"tujuan", "lingkup", "masuk", "keluar", "perlu", "langkah", "mutu", "uji", "baca", "kapan"} <= set(m), n; assert set(m["perlu"]) <= set(ST.MODUL), n
        for f in m["baca"]: assert (RG / f).resolve().exists(), (n, f)
        for f in m["uji"]: assert (RG.parents[2] / f).exists(), (n, f)
    for K in ST.KEMAMPUAN.values():
        for n, q in K.items():
            assert q["status"] in ST.STATUS, n; assert q["bukti"] or q["status"] == "TIDAK", n; assert q["status"] != "TIDAK" or q.get("ganti"), n
            if q.get("mesin") in ("dunia-3d", "gerak-grafis", "animasi-2d"): assert (SK / q["mesin"] / "SKILL.md").exists()


def test_bahasa_genre_dikenal_mesin():
    sys.path.insert(0, str(RG / "scripts/film")); import re, yaml
    pytest.importorskip("skia"); sys.path.insert(0, str(RG / "scripts/studio")); from kanvas import TEMA
    src = (RG / "scripts/film/adegan.py").read_text(); cahaya = set(re.findall(r"^    (\w+)=dict\(key=", src, re.M))
    assert all(isinstance(v, (int, float)) for g in ST.GENRE.values() for v in g["grade"].values())
    for n, g in ST.GENRE.items(): assert g["cahaya"] in cahaya, n; assert g["tema"] in TEMA, n; assert 0 < g["shot"][0] < g["shot"][1] <= 10, n; assert len(g["struktur"]) == 4, n
    assert len({g["inti"] for g in ST.GENRE.values()}) == 27


def test_kamera_dan_set_dunia():
    sys.path.insert(0, str(SK / "dunia-3d/scripts")); import dunia3d as D
    assert not D.periksa({"set": "lingkungan", "env": "harbour_old", "kamera": {"jenis": "lacak"}}); assert D.periksa({"set": "tidakada"}) and D.periksa({"set": "laut", "kamera": {"jenis": "salto"}})


@pytest.mark.parametrize("w,h", [(270, 480), (480, 270), (270, 270)])
def test_grafis_tergambar_semua_format(w, h):
    pytest.importorskip("skia"); sys.path.insert(0, str(SK / "gerak-grafis/scripts")); import grafis
    for n in grafis.JENIS: im = grafis.gambar(n, w, h, 2.5, 5); assert im.shape[:2] == (h, w) and im.std() > 2, n


def test_motion_graphics_selalu_bernarator():
    r = ST.rencana({"permintaan": "motion graphics visualisasi data tanpa tokoh, 20 detik"}); assert "rg-main" in str(r["tokoh"]) and "karakter" in r["modul"]
    pytest.importorskip("skia"); sys.path.insert(0, str(RG / "scripts/film")); import adegan as AD
    f = dict(tokoh={}, plat={"x": {"grafis": {"jenis": "batang"}}}, adegan=[dict(id=1, tokoh={}, dialog=[dict(s="N", t="a", plat="x")])])
    with pytest.raises(SystemExit, match="narator utama"): AD.periksa_nama(f, 0)
    AD.periksa_nama({**f, "tanpa_narator": True}, 0)
    AD.periksa_nama({**f, "tokoh": {"S": {"ch": "rg-main"}}, "adegan": [dict(id=1, tokoh={"S": {}}, dialog=[dict(s="S", t="a", plat="x")])]}, 0)


def test_label_garis_tidak_bertumpuk():
    pytest.importorskip("skia"); sys.path.insert(0, str(SK / "gerak-grafis/scripts")); import grafis
    for Y in ([500, 500, 500], [100, 400], [398, 400]): r = sorted(grafis._renggang(Y, 76, 500)); assert all(b - a >= 76 for a, b in zip(r, r[1:])) and max(r) <= 500


def test_kurva_data_tidak_melewati_nilai():
    pytest.importorskip("skia"); sys.path.insert(0, str(RG / "scripts/studio")); from kanvas import Kanvas
    b = Kanvas(100, 100).jalur([(0, 0), (10, 0), (20, 0), (30, 90), (40, 90)], lembut="data").computeTightBounds(); assert b.top() > -.01 and b.bottom() < 90.01


def test_buku_pdf_memuat_seluruh_skill():
    """Buku PDF dirakit dari berkas asli: semua bab ada, semua genre, modul, dan kemampuan ikut tercetak."""
    pytest.importorskip("markdown")
    sys.path.insert(0, str(RG / "scripts"))
    import build_pdf as B
    for _, L in B.BAB:
        for _, p in L:
            assert p in B.KHUSUS if isinstance(p, str) else p.exists(), p
    h = B.dokumen("hari ini", "uji")
    for n in ("bahasa_genre", "modul"):
        for k in B._y(n):
            assert B.nm(k).capitalize() in h, k
    for K in B._y("kemampuan").values():
        for k in K:
            assert B.nm(k) in h, k
    assert "](references/" not in h and "\n---\nname:" not in h
