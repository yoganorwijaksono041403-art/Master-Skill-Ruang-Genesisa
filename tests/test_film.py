"""Mode film: aturan yang dikunci dari koreksi pengguna (bibir, pendengar, tangan bulat, siku, langkah, waktu)."""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

FILM_ = Path(__file__).resolve().parents[1] / ".claude/skills/ruang-genesis/scripts/film"

ROOT = Path(__file__).resolve().parents[1]
SK = ROOT / ".claude/skills/ruang-genesis"
for m in ("cv2", "scipy", "soundfile"):
    pytest.importorskip(m)


@pytest.fixture(scope="module")
def film():
    """proyek uji tanpa folder suara/plat: garis waktu memakai perkiraan, jadi tes tidak perlu render"""
    import tempfile
    d = Path(tempfile.mkdtemp()); (d / "film.yaml").write_text((ROOT / "projects/uji-film/film.yaml").read_text())
    from conftest import alih_proyek; alih_proyek(d)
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
    Q = dict(grafik=dict(judul="BITCOIN", akhir=-41.0), kurs=dict(utama=["USD", 16200, 18700], lain=[["SGD", 12500]]), tabel=dict(judul="X", baris=[["14.05", "MEDAN", "TEPAT WAKTU", "DIBATALKAN"]]), peringatan=dict(judul="ATM", besar="TIDAK DAPAT|MELAYANI"), berita=dict(judul="A", sub="B", jalan="C"), grafis=dict(dari=0, lama=5, isi=dict(jenis="batang", isi=dict(judul="X", data=[["A", 3], ["B", 5]]))))
    assert set(L.JENIS) == set(Q) | {"gambar"}
    for n, q in Q.items():
        a, b = (np.asarray(L.JENIS[n](t, dict(q, mulai=0), 960, 560)) for t in (.9 if n == "grafis" else 0.0, 2.5))          # papan grafis memang kosong pada t=0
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
    D = Path(__file__).resolve().parents[1] / ".claude/skills"; ada = {f.stem for f in D.rglob("*.py")} | {f.name for f in D.rglob("*") if f.is_dir()} | {"bpy", "bpy_extras", "bmesh", "mathutils"}; opsional = {"mido", "sherpa_onnx", "skimage", "onnxruntime"}
    X = []
    for f in D.rglob("*.py"):
        for n in ast.walk(ast.parse(f.read_text())):
            L = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module] if isinstance(n, ast.ImportFrom) and n.module and not n.level else []
            X += [f"{f.name}: {m}" for m in L if (r := m.split(".")[0]) not in ada | opsional and r not in sys.stdlib_module_names and not importlib.util.find_spec(r)]
    assert not X, X


def test_huruf_tidak_bergantung_letak_proyek():
    D = Path(__file__).resolve().parents[1] / ".claude/skills/ruang-genesis/scripts/film"
    assert not [f.name for f in D.rglob("*.py") if "P.parents[1]" in f.read_text()]


# ------------------------------------------------------------ standar 31-12-2026: tokoh, alam, dan kamera hidup
def _orang(**k): return dict(ch="sb_dimas", duduk=lambda t: False, hadap=lambda t: 1, kadar=1.0, sibuk=set(), jalan=[], arah=[(1.0, 18.0)], arah0=16.0, **k)


def _obrolan():
    L = []; t = 1.0
    for i, (s, q) in enumerate((("A", "Kita semua sudah siap berangkat besok pagi, kan?"), ("B", "Tidak. Gua masih menunggu kabar dari kantor."), ("A", "Baiklah, kita tunggu bersama di sini saja."))):
        W = [(w, t + j * .35, t + j * .35 + .3) for j, w in enumerate(q.split())]; L.append(dict(s=s, a=t, b=W[-1][2], w=W, batin=False, d={}, ex="tenang")); t = W[-1][2] + .8
    return L, t + 8


def _hidup(nama="x", emosi="tenang", kadar=1.0):
    from hidup import Hidup
    L, akhir = _obrolan(); O = {k: _orang() for k in "ABC"}
    for o in O.values(): o["kadar"] = kadar
    return Hidup(nama, O, L, akhir, lambda k, t: emosi)


def test_pendengar_tidak_membeku_dan_tidak_serempak(film):
    import ukur_gerak as UG
    from types import SimpleNamespace as NS
    for n in ("x", "y", "z"):
        h = _hidup(n); assert UG.hidup(NS(urut=list("ABC"), hidup=h)) == []
        assert not h.gestur["C"] and h.gestur["A"], "pendengar tidak bergestur tangan; pembicara ya"
        assert any(j == "angguk" for q in "ABC" for _, j in h.jadwal[q]) or n != "x"


def test_gerak_hidup_berbeda_tiap_adegan_dan_bisa_dimatikan(film):
    a, b, c = _hidup("a"), _hidup("a"), _hidup("b")
    assert np.allclose(a.K["A"]["yaw"], b.K["A"]["yaw"]) and not np.allclose(a.K["A"]["yaw"], c.K["A"]["yaw"]) and not np.allclose(a.K["A"]["yaw"], a.K["B"]["yaw"])
    d = _hidup(kadar=0.0); assert max(np.abs(d.K["C"][k]).max() for k in ("tunduk", "miring", "condong", "w", "dada", "tyL")) < .05


def test_bahasa_tubuh_tiap_emosi(film):
    from hidup import KELAS, EMOSI
    from character import EXPRESSIONS
    M = {e: {c: float(np.mean(_hidup(emosi=e).K["C"][c])) for c in ("tunduk", "bahuL", "condong", "miring")} for e in ("tenang", "sedih", "marah", "terkejut", "bingung")}
    assert M["sedih"]["tunduk"] > M["tenang"]["tunduk"] + 4 and M["sedih"]["bahuL"] > .6 and M["marah"]["bahuL"] < -.4 and M["terkejut"]["condong"] < -1.4 and abs(M["bingung"]["miring"]) > 3
    assert {"sedih", "marah", "gugup", "pikir", "percaya", "santai", "terkejut", "kecewa", "bingung"} <= set(EMOSI) and not [e for e in KELAS if e not in EXPRESSIONS]


def test_gestur_tertulis_menang_atas_otomatis(film):
    f, _, adegan, G = film
    for g in G:
        for k in g.urut:
            for sisi in "LR":
                z = g._rencana[k]["G"][sisi]; assert all(a[0] + a[1] + a[2] <= b[0] + .75 for a, b in zip(z, z[1:])), (k, z)
    assert not [q for i, l in enumerate(G[0].a.L) if "gestur" in l["d"] for q in G[0].hidup.gestur[l["s"]] if l["a"] < q[0] < l["b"]]


def test_telapak_dan_tangan_di_meja_tidak_bergeser(film):
    """badan bernapas dan pindah tumpuan, tetapi titik kontak diam"""
    from animate import Pose, rot
    f, _, adegan, G = film; g = G[0]; k = "G"; Y = []
    for T in np.arange(.3, 5, .1):
        p = g.pemeran(k, T)["post"](Pose(), T); X, y = rot(p.hand_L, -p.lean); Y.append((X + p.root_dx, y))
    Y = np.array(Y); assert np.ptp(Y[:, 1]) < .05 and np.ptp(Y[:, 0]) < 1.6, np.ptp(Y, axis=0)
    c = G[1].pemeran("G", 5.0); assert c["prm"]["in_place"] is False          # berdiri: perpindahan pinggul memindah gambar, bukan telapaknya
    F_ = {tuple(np.round(G[1].pemeran("G", T)["post"](Pose(), T).foot_L, 4)) for T in np.arange(4, 8, .25)}; assert len(F_) == 1


def test_kamera_bergerak_tanpa_bolak_balik(film):
    f, _, adegan, G = film
    for g in G:
        K = [g.kamera(i) for i in range(len(g.a.SH))]; assert all(k["m"] in ("dorong", "mundur", "pembuka", "geser", "ayun", "ikut", "naskah") for k in K)
        for a in K:
            for b in K: assert a["plat"] != b["plat"] or a["m"] != b["m"] or a["sg"] == b["sg"]


def test_alam_daun_uap_dan_urutan():
    import alam, fisika_mobil as FM, plat_mobil as PM, suasana as U
    assert alam.bawaan({"set": "kafe:s4_kiri"})["uap"] and not alam.bawaan({"set": "env:taman_kota"})["uap"] and not alam.bawaan({"set": "kafe:s4_kiri", "alam": 0})["uap"]
    for n in ("pintu", "tuang"): assert FM.PARKIR[n] > 30 and PM.bergerak({"urutan": n}); y = U.st(np.asarray(U.FOLEY[f"{n}_kafe" if n == "pintu" else "tuang_kopi"]())); assert np.isfinite(y).all() and y.std() > 1e-3


def test_rambut_bergoyang_dari_ujung_bukan_pangkal():
    import rambut_lukis as RB
    from PIL import Image
    R = 100; a = RB.rambut_px("comma", (60, 48, 44), 1, R); im = Image.fromarray((np.dstack([a[..., :3] / np.maximum(a[..., 3:], 1e-3), a[..., 3]]).clip(0, 1) * 255).astype(np.uint8))
    w = RB._bobot(im.width, R, "comma"); n = im.width; assert w[n // 2, int(n / 2 - .97 * R)] < .1 and w[int(n / 2 - 1.25 * R), n // 2] > .5
    assert (np.asarray(RB.ayun(im, 6, R, "comma")) != np.asarray(im)).any() and np.abs(np.asarray(RB.ayun(im, 0, R, "comma")).astype(int) - np.asarray(im))[..., 3].max() <= 2


def test_kepala_miring_memutar_wajah():
    from character import draw_character
    from animate import Pose
    def mata(m):
        im, (hx, hy) = draw_character(Pose(expression="tenang", miring=m), "fg_genesis", px_per_unit=6, ss=2); q = np.asarray(im)[int(hy - 42 * 6):int(hy - 33 * 6), int(hx - 60):int(hx + 60), :3].min(2); y, x = np.where(q > 200); return y[x > 60].mean() - y[x < 60].mean()
    assert mata(9) - mata(0) > 4


def test_dorongan_kamera_mengikuti_jarak_benda(film):
    """shot sisipan tanpa tokoh memakai jarak benda, jadi benda dekat tidak didorong sejauh orang"""
    g = film[3][0]; k = 0; c = dict(M=np.eye(4).tolist(), f=900.0, cx=270.0, cy=480.0, w=540, h=960, wref=540); maju = []
    for z in (.5, 4.0):
        pl = (None, None, c, np.eye(4), np.eye(4), np.full((960, 540), z, np.float32), None); K = g.kamera(k); smb = {"sembunyi": list(g.urut)}
        maju.append(g._cam(pl, k, 1.0, K["b"] - .05, 1.0, 0, 0, lambda n, d: smb.get(n, d)).tz)
    assert 0 < maju[0] < maju[1] * .2


def test_frame_lama_gugur_bila_mesin_gambar_berubah(film):
    """setiap modul yang ikut menggambar terdaftar di kunci frame"""
    import re, buat_film as BF
    F_ = Path(BF.__file__).parent; ada = lambda d: {p.stem for p in d.glob("*.py")}; lihat, antre = set(), ["adegan"]
    while antre:
        m = antre.pop(); f = F_ / f"{m}.py"; f = f if f.exists() else F_.parent / f"{m}.py"
        if m in lihat or not f.exists(): continue
        lihat.add(m); antre += [x for q in re.findall(r"^(?:from (\w+) import|import ([\w ,]+))", f.read_text(), re.M) for x in re.findall(r"\w+", q[0] or re.sub(r" as \w+", "", q[1])) if x in ada(F_) | ada(F_.parent)]
    lupa = lihat - set(BF.SUMBER_GAMBAR) - set(BF.SUMBER_TOKOH) - {"jalur", "common"}; assert not lupa and {"hidup", "alam", "character", "animate"} <= lihat, (lupa, lihat)


def test_gambar_rambut_tidak_menumpuk_memori_dan_ikut_kepala():
    """ukuran tokoh berubah halus tiap frame: simpanan gambar harus kecil; sudut rambut tidak dibulatkan kasar"""
    import gaya_pria as GP, rambut_lukis as RB, mesin as F, inspect
    assert GP._rambut.cache_info().maxsize <= 6 and GP._sumber.cache_info().maxsize <= 8 and RB.rambut_px.cache_info().maxsize <= 8
    a, b = (np.asarray(GP._rambut("comma", 120, y, 0.0, None)).astype(int) for y in (10.0, 10.2)); assert 0 < np.abs(a - b).mean() < 3


def test_layar_hijau_tidak_tertiup_angin(monkeypatch):
    """layar kunci hijau di set pernah dianggap daun: tepinya bergelombang dan hijau bocor"""
    import numpy as np, alam, mesin as F
    h, w = 400, 240; im = np.full((h, w, 3), .2, np.float32); im[80:200, 60:180] = (.4, .85, .5); M = np.eye(4); M[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]; M[2, 3] = 1.5; iv = np.full((h, w), .2, np.float32)
    c = dict(f=200, cx=120, cy=200, w=w, h=h, wref=w); L = [[(x - 120) / 40, 5, 1.5 - (y - 200) / 40] for x, y in ((60, 80), (180, 80), (180, 200), (60, 200))]
    for layar, ada in ((None, True), (L, False)):
        monkeypatch.setattr(F, "plate", lambda n: (im, iv, dict(c, layar=layar), M, np.linalg.inv(M), 1 / iv, iv)); f = getattr(alam.medan, "__wrapped__", alam.medan); assert (f("uji", str(ada))["daun"].max() > 0) == ada


def test_qc_menangkap_desis_di_jeda(film, tmp_path):
    """derau latar di antara kalimat ditolak, jeda hening lulus"""
    from types import SimpleNamespace as NS
    import soundfile as sf, qc_film as Q
    r = np.random.default_rng(1); y = np.zeros(48000 * 3); S = [NS(id="tidak_ada", L=[dict(a=1.0, b=2.0)], END=3.0)]
    sf.write(tmp_path / "a.wav", y, 48000); assert Q.desis(tmp_path / "a.wav", S) == []
    sf.write(tmp_path / "b.wav", y + r.normal(size=len(y)) * .02, 48000); assert Q.desis(tmp_path / "b.wav", S)


def test_pose_doa_wajar_dan_diam():
    """dua telapak berdampingan di depan dada, siku lebih rendah dari tangan dan rapat ke badan, lalu tenang tanpa ayunan"""
    sys.path[:0] = [str(FILM_), str(FILM_.parent)]
    import animate as A, motion_library as M  # noqa: F401
    for n in ("doa_berdiri", "doa_duduk", "berdoa_terbuka", "berdoa_duduk_terbuka", "kneel_pray"):
        S = [A.skeleton(A.pose_at(n, t, 6, dict(direction=1, energy=0, seed=3, in_place=True))) for t in (2.0, 2.7, 3.4, 4.5)]
        for k in S:
            (sL, eL, hL), (sR, eR, hR) = k["armL"], k["armR"]
            assert abs((hL[0] + hR[0]) / 2 - k["hip"][0]) < 1.5 and 4 < hR[0] - hL[0] < 14 and abs(hL[1] - hR[1]) < 1, n
            assert k["neck"][1] < hL[1] < k["hip"][1] - 12 and eL[1] > hL[1] and eR[1] > hR[1], n
            assert abs(eL[0] - sL[0]) < 7 and abs(eR[0] - sR[0]) < 7, n
        assert max(abs(a["armL"][2][i] - b["armL"][2][i]) for a in S for b in S for i in (0, 1)) < 1.5, n


def test_berlutut_dan_condong_ke_arah_hadap():
    sys.path[:0] = [str(FILM_), str(FILM_.parent)]
    import animate as A, motion_library as M  # noqa: F401
    for f in (1, -1):
        k = A.skeleton(A.pose_at("berlutut_bunga", 2.4, 6, dict(direction=f, energy=0, seed=3, in_place=True)))
        assert (k["head"][0] - k["hip"][0]) * f > 5
        belakang = min((k["legL"], k["legR"]), key=lambda g: g[2][0] * f)
        assert belakang[1][1] > A.GROUND - 5 and (belakang[2][0] - belakang[1][0]) * f < -8          # lutut di tanah, tungkai ke belakang


def test_lari_wajib_bertujuan():
    sys.path[:0] = [str(FILM_), str(FILM_.parent)]
    import adegan as AD
    film = dict(tokoh=dict(G=dict(ch="fg_genesis")), plat=dict(a=dict(set="env:office_open")), adegan=[dict(id="x", tokoh=dict(G=dict(pos=[0, 0])), dialog=[], shot=[dict(mulai=0, plat="a", main=dict(G=dict(aksi="lari", di=[0, 0], ke=[2, 0])))])])
    with pytest.raises(SystemExit, match="tanpa tujuan"): AD.periksa_nama(film, 0)
    film["adegan"][0]["shot"][0]["main"]["G"]["tujuan"] = "kereta di peron"; AD.periksa_nama(film, 0)


def test_gerak_harian_tangan_di_depan_dan_siku_turun():
    """minum, telepon, payung, dll.: benda dan tangan di depan badan (tidak hilang di belakang kepala); siku salaman tidak menekuk ke atas"""
    from animate import pose_at, skeleton
    import motion_library  # noqa: F401
    prm = dict(direction=1, energy=.5, in_place=True, seed=3, partner_dx=30)
    for aksi in ("drink", "telepon", "umbrella", "cover_mouth", "wave", "hand_on_heart", "tepuk_tangan", "bersorak", "meregang", "point_at", "shrug"):
        p = pose_at(aksi, 1.6, 5, dict(prm))
        assert max(p.arm3_R[2], (p.arm3_L or (0, 0, 0))[2]) > 3, aksi
    for aksi in ("handshake", "pat_shoulder", "comfort", "give_item", "receive_item"):
        k = skeleton(pose_at(aksi, 1.4, 5, dict(prm)))
        bahu, siku, tangan = k["armR"][:3]
        lurus = bahu[1] + (tangan[1] - bahu[1]) * (siku[0] - bahu[0]) / ((tangan[0] - bahu[0]) or 1e-6)
        assert siku[1] > lurus, aksi          # siku di bawah garis bahu-tangan


def test_kamera_tidak_meloncat_saat_tokoh_masuk_bingkai():
    """penjaga bingkai menguat perlahan: latar tidak bergeser mendadak ketika tokoh berjalan masuk dari tepi (cacat 31-12-2026)"""
    proyek = ROOT / "projects/selamat-tinggal-2026"
    if not (proyek / "plates/galangan/depth.npy").exists():
        pytest.skip("plat belum dibuat")
    kode = """
import naskah as N, mesin as ME, adegan as A
f = N.muat(); ME.setup(True, 'tegak'); s = A.Panggung(f, [d['id'] for d in f['adegan']].index('kantor'))
z, b = s.a.SH[0], s.a.SH[1]['t']; g = lambda n, v: z.get(n, f['plat'].get(z['plat'], {}).get(n, v)); pl = ME.plate(z['plat'])
x = [s._cam(pl, 0, t / 30 / b, t / 30, 1.0, 0.0, 0.0, g).out(0, 0, 3)[0] for t in range(1, int(b * 30))]
print(max(abs(q - p) for p, q in zip(x, x[1:])))
"""
    env = dict(os.environ, RG_FILM=str(proyek), PYTHONPATH=f"{FILM_}{os.pathsep}{FILM_.parent}")
    r = subprocess.run([sys.executable, "-c", kode], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr[-400:]
    assert float(r.stdout.split()[-1]) < 3.0
