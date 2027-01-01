"""PLAT BERMOBIL mode film: urutan gambar 3D, bukan gambar diam. Dipanggil plat.py bila plat di film.yaml memakai `mobil` atau `urutan`.

plat:
  m3_ngebut: {mobil: m3, jalan: A, sopir: G}      # mobil: m3 | innova | avanza | agya_gr | agya ; sopir = kunci tokoh (wajib ada orang di dalam mobil)
  m3_datang: {urutan: datang}                     # BMW datang dan berhenti di depan kafe (78 frame, menetap di frame terakhir)
  pintu_kafe: {urutan: pintu}                     # pintu kaca kafe terbuka (42 frame); tulis tokoh yang masuk supaya pintu tidak terbuka sendiri
  kopi: {urutan: tuang}                           # espresso mengalir ke cangkir (96 frame), shot sisipan tanpa tokoh
  Pada shot: tunda: .5 = gerak mulai 0,5 dtk sesudah potongan; balik: true = diputar mundur (pintu menutup).
jalan: A depan-serong 97-128 km/j | B roda dekat | C melintas 140 km/j | D belakang lalu mengerem | E pelan 61-68 km/j. Panjang shot maks = panjang urutan.
Fisika laju sama dengan suara (fisika_mobil.py), jadi roda, suspensi, dan knalpot selalu cocok.
"""
import json, shutil, subprocess, sys
from pathlib import Path
import jalur
from fisika_mobil import frame
MOBIL = ("m3", "innova", "avanza", "agya_gr", "agya")
bergerak = lambda d: "mobil" in d or "urutan" in d


def gambar_sopir(ch, folder, mobil):
    """potret 2.5D pengemudi (depan, samping, belakang) dengan dua tangan ke arah setir"""
    from dataclasses import replace
    import character as CH
    from akting import tokoh
    folder.mkdir(parents=True, exist_ok=True)
    for nama, view, tg in (("depan", "front", (3.5, -15.0, 11.0, 10)), ("samping", "side", (3.0, -14.0, 14.0, 10)), ("belakang", "back", (3.5, -15.0, 11.0, 10))):
        p = tokoh(1.0, view=view, facing=1, kiri=(tg,), kanan=(tg,), ekspresi=((0, "tenang"),)); im, (hx, hy) = CH.draw_character(replace(p, fx=()), ch, px_per_unit=14, ss=2, quality="high")
        b = im.getchannel("A").getbbox(); im.crop((b[0], b[1], b[2], int(min(b[3], hy + 14)))).save(folder / f"sopir_{mobil}_{nama}.png")


def render(nama, d, film, prev):
    o = jalur.P / ("plates_prev" if prev else "plates") / nama; k = json.dumps({q: d.get(q) for q in ("mobil", "jalan", "sopir", "urutan")}, sort_keys=True); n = frame(d)
    if (o / "kunci.json").exists() and (o / "kunci.json").read_text() == k and len(list(o.glob("f[0-9]*.png"))) == n: return
    if (o / "kunci.json").exists() and (o / "kunci.json").read_text() != k: shutil.rmtree(o)
    o.mkdir(parents=True, exist_ok=True); (o / "kunci.json").write_text(k); D = jalur.FILM / "set"
    if d.get("urutan") in ("pintu", "tuang"):
        kerja = [subprocess.Popen([sys.executable, str(D / "urutan_benda.py"), d["urutan"], str(o), str(i), "3", "2", *(["--uji"] if prev else [])]) for i in (0,)]; [q.wait() for q in kerja]          # pekerja pertama menulis plate dan kedalaman
        kerja = [subprocess.Popen([sys.executable, str(D / "urutan_benda.py"), d["urutan"], str(o), str(i), "3", "2", *(["--uji"] if prev else [])]) for i in (1, 2)]
        if any(q.wait() for q in kerja): raise SystemExit(f"urutan {d['urutan']} gagal")
        for i in (1, 2): shutil.rmtree(o / f"_dasar{i}", ignore_errors=True)
        return
    if "urutan" in d:
        dasar = {"datang": "s1_datang", "turun": "s1_turun"}[d["urutan"]]; b = o.parent / dasar
        if not (b / "plate.png").exists():
            import sets_bertahun as T, sets_ll as S; v = T.V[dasar]; S.V.clear(); S.V[dasar] = v; S.render(dasar, prev)
        subprocess.run([sys.executable, str(D / "urutan.py"), d["urutan"], "0", str(n), "1", "4", *(["--uji"] if prev else [])], check=True)
        u = jalur.P / ("urut_prev" if prev else "urut") / d["urutan"]
        for i in range(n): shutil.copy(u / f"{i:03d}.png", o / f"f{i:04d}.png")
        for f in ("cam.json", "depth.npy", "plate.png"): shutil.copy(b / f, o / f)
        return
    m, j = d["mobil"], d.get("jalan", "A")
    if m not in MOBIL: raise SystemExit(f"mobil '{m}' tidak ada; pilihan: {', '.join(MOBIL)}")
    ch = film["tokoh"].get(d.get("sopir", "G"), {}).get("ch", "fg_genesis"); kj = jalur.RG / "assets/cache/mobil"; gambar_sopir(ch, kj, m); t = o / "mentah"
    subprocess.run([sys.executable, str(D / "uji_jalan.py"), m, j, str(jalur.ASET / "mobil"), str(kj), str(t), "1", str(n), *(("30", "8") if prev else ("70", "14")), "4"], check=True)
    for i in range(n): shutil.move(t / f"{m}_{j}_{i + 1:04d}.png", o / f"f{i:04d}.png")          # frame 0 dibuang: blur geraknya belum penuh
    shutil.rmtree(t); (o / "cam.json").write_text(json.dumps(dict(urutan=n)))
