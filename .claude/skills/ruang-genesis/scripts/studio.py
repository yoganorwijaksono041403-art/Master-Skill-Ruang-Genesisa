#!/usr/bin/env python3
"""PENGATUR PRODUKSI RUANG GENESIS — dari brief ke keputusan: mode, modul, mesin, bahasa genre, biaya waktu, dan keterbatasan.

  python3 studio.py rencana brief.yaml        atau   rencana "iklan sepatu 20 detik, mendatar, tanpa tokoh"
  python3 studio.py kemampuan [kata]          status jujur tiap kemampuan beserta buktinya
  python3 studio.py modul [nama]              peta 16 modul                  python3 studio.py genre [nama]

brief.yaml (semua boleh kosong): tujuan, permintaan, jenis, genre, audiens, gaya, tokoh, tempat, kamera, cahaya, audio, efek, merek,
durasi (detik), format (tegak|mendatar|persegi), naskah_final (true/false)
Hasilnya usulan. Permintaan pengguna selalu menang.
"""
import argparse, difflib, json, re, sys
from pathlib import Path
import yaml
SK = Path(__file__).resolve().parents[1]; _b = lambda n: yaml.safe_load((SK / "config" / f"{n}.yaml").read_text(encoding="utf-8"))
KEMAMPUAN, MODUL, GENRE, MEREK = (_b(n) for n in ("kemampuan", "modul", "bahasa_genre", "merek"))
TOKOH = ("genesis", "raka", "risky", "dimas", "riki", "andre", "clara"); STATUS = ("TERUJI", "GAMBAR", "EKSPERIMENTAL", "TIDAK")
KATA_GENRE = dict(thriller_finansial=["krisis ekonomi", "pasar modal", "saham jatuh", "bank bangkrut"], horor=["hantu", "seram", "horror"], komedi=["lucu", "kocak"], komedi_gelap=["satir gelap", "dark comedy"], kriminal=["kejahatan", "detektif", "crime"], romansa=["cinta", "romance", "kencan"], fiksi_ilmiah=["sci-fi", "scifi", "masa depan", "futuristik"], fantasi=["fantasy", "sihir", "naga"], perang=["war", "pertempuran"], aksi=["action", "kejar-kejaran"], petualangan=["adventure", "ekspedisi"], bertahan_hidup=["survival", "tersesat"], dokumenter=["documentary", "liputan"], biografi=["biography", "riwayat hidup"], edukasi=["belajar", "pelajaran", "penjelasan", "explainer"], kisah_bisnis=["bisnis", "perusahaan", "usaha"], motivasi=["semangat", "motivasi"], filosofis=["filsafat", "filosofi", "makna hidup"], thriller_psikologis=["psikologis", "manipulasi", "paranoia"], drama_politik=["politik", "pemilu", "kekuasaan"], komentar_sosial=["sosial", "kritik sosial"], potongan_hidup=["slice of life", "sehari-hari"], fiksi_sejarah=["sejarah", "kerajaan", "zaman dulu"], misteri=["mystery", "teka-teki"], suspense=["tegang", "menegangkan"], eksperimental=["eksperimen", "experimental"], drama=["keluarga", "persahabatan"])
# detik kerja mesin per detik video pada 4 CPU, hasil ukur (references/kualitas.md): (draf, final)
BEBAN = {"film": (12, 25), "narasi": (3, 12), "dunia-3d": (300, 1500), "gerak-grafis": (2, 9), "animasi-2d": (2, 9), "": (0, 0)}


def ada(kata, teks): return bool(re.search(rf"(?<![\w]){re.escape(kata)}(?![\w])", teks))
def genre(teks, minta=None):
    """nama genre dari permintaan; None bila tidak jelas"""
    if minta:
        m = re.sub(r"[\s-]+", "_", str(minta).lower().strip())
        if m in GENRE: return m
        c = next((g for g, w in KATA_GENRE.items() if any(ada(q, str(minta).lower()) for q in w)), None)
        if c: return c
        d = difflib.get_close_matches(m, GENRE, 1, .7); return d[0] if d else None
    N = {g: sum(len(q) for q in [g.replace("_", " "), *KATA_GENRE.get(g, [])] if ada(q, teks)) for g in GENRE}; g = max(N, key=N.get); return g if N[g] else None


def rencana(b):
    """brief (dict) -> keputusan produksi"""
    b = {k: v for k, v in b.items() if v not in (None, "", [])}; T = " ".join(json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v for v in b.values()).lower(); X, tanya = [], []; TK = KEMAMPUAN["teknik"]
    tanpa = bool(re.search(r"tanpa (tokoh|karakter|orang)", T)) or b.get("tokoh") is False; tk = [] if tanpa else [t for t in TOKOH if ada(t, T)]; j = str(b.get("jenis", "")).lower()
    cocok = {n: sum(len(k) for k in q["kata"] if ada(k, T)) + (50 if j and (j == n or any(ada(k, j) for k in q["kata"])) else 0) for n, q in TK.items()}; larang = [n for n, q in TK.items() if q.get("hanya_diminta") and re.search(r"(jangan|bukan|tanpa|tidak)\s+(\w+\s+){0,3}(%s)" % "|".join(map(re.escape, q["kata"])), T)]
    for n in larang: cocok[n] = 0
    n = max(cocok, key=cocok.get)
    if tk and TK[n]["mode"] == "B": X.append(f"brief menyebut {', '.join(tk)} sekaligus '{n}': tokoh tetap memakai Mode A, bagian '{n}' menjadi sisipan"); sisip, n = n, "sinematik"
    else: sisip = None
    if not cocok[n] and not sisip: n = "animasi_2_5d" if tk or not tanpa else "motion_graphics" if not b.get("tempat") else "arsitektur"
    q = dict(TK[n]); asli = n
    if q["status"] == "TIDAK": X.append(f"'{n}' belum didukung. Jalan keluar: {q['ganti']}")
    elif q["status"] != "TERUJI": X.append(f"'{n}' berstatus {q['status']} ({q['bukti']}): tunjukkan contoh pendek dulu, jangan menjanjikan mutu")
    M = ["cerita", "sinematik", "merek_dan_mutu", "render", "audio", "pipeline"]; mode = q["mode"]; mesin = [q["mesin"]] if q["mesin"] else []
    if mode == "A" and not tanpa: M += ["karakter", "lingkungan", "kamera"]
    if q["mesin"] == "dunia-3d": M += ["lingkungan", "kamera", "prosedural"]
    if q["mesin"] == "gerak-grafis" or (sisip and TK[sisip]["mesin"] == "gerak-grafis"): M += ["gerak_grafis", "tipografi"]
    if sisip and TK[sisip]["mesin"]: mesin.append(TK[sisip]["mesin"])
    if mode == "A" or b.get("naskah_final") or any(ada(k, T) for k in ("dialog", "narasi", "narator", "voice over", "suara")): M += ["suara", "tipografi"]
    if mode == "B" and q["mesin"] == "gerak-grafis" and "naskah" not in T: M = [m for m in M if m != "cerita"]
    narator = q["mesin"] == "gerak-grafis" or bool(sisip and TK[sisip]["mesin"] == "gerak-grafis")
    if q["mesin"] == "gerak-grafis": M += ["karakter", "lingkungan", "kamera", "suara"]; mesin = ["film", *mesin]          # narator utama di studio 3D
    for m, W in dict(efek=["hujan", "badai", "api", "asap", "ledakan", "kebakaran", "salju", "kabut", "partikel", "banjir"], fisika=["mobil", "motor", "kapal", "pesawat", "runtuh", "jatuh", "kain", "mesin"], prosedural=["simulasi", "laut", "antariksa", "sains"], sejarah=["revisi", "perbaiki", "versi lama"]).items():
        if any(ada(w, T) for w in W): M.append(m)
    M = [m for m in MODUL if m in M]; g = genre(T, b.get("genre")); G = GENRE.get(g); d = float(b.get("durasi") or next((float(x) * (60 if y.startswith("m") else 1) for x, y in re.findall(r"(\d+(?:[.,]\d+)?)\s*(detik|dtk|menit)", T.replace(",", "."))), 0)); fmt = b.get("format") or next((f for f, w in dict(mendatar=["mendatar", "horizontal", "landscape", "16:9", "youtube panjang"], persegi=["persegi", "square", "1:1"]).items() if any(ada(k, T) for k in w)), "tegak")
    if fmt != "tegak" and q["mesin"] in ("film", "narasi"): X.append(f"format {fmt} pada mode {q['mesin']} hanya untuk plat dunia/grafis; plat dialog biasa masih tegak 1080x1920")
    if b.get("genre") and not g: X.append(f"genre '{b['genre']}' belum ada di bahasa_genre.yaml; mungkin: {', '.join(difflib.get_close_matches(str(b['genre']), GENRE, 3, .3)) or '-'}")
    for grup in ("gerak_objek", "efek"):
        for k, v in KEMAMPUAN[grup].items():
            if any(ada(w, T) for w in k.split("_") if len(w) > 3 and w not in ("diam", "hidup", "benda", "lain", "dengan", "gerak", "warna", "jalan")) and v["status"] in ("TIDAK", "EKSPERIMENTAL"): X.append(f"{k.replace('_', ' ')}: {v['status']}" + (f"; jalan keluar: {v['ganti']}" if v.get("ganti") else f" ({v['bukti']})"))
    if not d: tanya.append("Berapa lama videonya?")
    if not (b.get("naskah_final") or b.get("permintaan") or b.get("tujuan")): tanya.append("Apa isi atau tujuan karyanya?")
    if any(ada(w, T) for w in ("elevenlabs", "suara asli", "suara final")): tanya.append("Setuju memakai layanan suara berbayar?")
    br = [sum(BEBAN[m][i] for m in mesin[:1]) * d / 60 for i in (0, 1)] if d else None
    if br and br[0] > 60: X.append(f"dunia 3D penuh {d:.0f} dtk perlu ±{br[0] / 60:.1f} jam draf dan ±{br[1] / 60:.0f} jam final: pakai hanya untuk shot penting, sisanya plat berparalaks")
    return dict(mode=mode, teknik=asli, status=q["status"], mesin=mesin, modul=M, genre=g, bahasa=G, tokoh=tk or (["Sang Don (narator utama, rg-main)"] if narator else "tanpa tokoh" if tanpa or mode == "B" else ["genesis"]), format=fmt, durasi=d or None, berkas="project.yaml" if q["mesin"] == "narasi" else "film.yaml", waktu_mesin_menit=br and [round(x) for x in br], tema=(G or {}).get("tema", MEREK["warna"]["data" if mode == "B" else "sinematik"]), peringatan=list(dict.fromkeys(X)), tanya=tanya)


def cetak(r):
    print(f"MODE {r['mode']} ({'signature: stickman 2.5D di dunia 3D realistis' if r['mode'] == 'A' else 'universal'}) · teknik {r['teknik']} [{r['status']}] · mesin {', '.join(r['mesin']) or '-'} · berkas {r['berkas']}")
    print(f"tokoh: {r['tokoh'] if isinstance(r['tokoh'], str) else ', '.join(r['tokoh'])} · format {r['format']} · tema {r['tema']} · durasi {r['durasi'] or '?'} dtk" + (f" · kerja mesin ±{r['waktu_mesin_menit'][0]} mnt draf, ±{r['waktu_mesin_menit'][1]} mnt final" if r["waktu_mesin_menit"] else ""))
    if r["bahasa"]: G = r["bahasa"]; print(f"genre {r['genre']}: {G['inti']}\n  alur: {' > '.join(G['struktur'])}\n  shot {G['shot'][0]}-{G['shot'][1]} dtk · kamera {', '.join(G['kamera'])} · cahaya {G['cahaya']} · grade {G['grade']}\n  suara: {G['suara']}\n  hindari: {G['hindari']}\n  akhir: {G['akhir']}")
    print("modul:"); [print(f"  {m:15} {MODUL[m]['tujuan']}  -> {', '.join(MODUL[m]['baca'])}") for m in r["modul"]]
    for k in ("peringatan", "tanya"): [print(f"{k.upper()}: {x}") for x in r[k]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("perintah", choices=("rencana", "kemampuan", "modul", "genre")); ap.add_argument("isi", nargs="*"); ap.add_argument("--json", action="store_true"); a = ap.parse_args(); x = " ".join(a.isi)
    if a.perintah == "rencana":
        if not x: sys.exit("beri brief.yaml atau kalimat permintaan")
        b = yaml.safe_load(Path(x).read_text(encoding="utf-8")) if x.endswith((".yaml", ".yml")) else {"permintaan": x}; r = rencana(b); print(json.dumps(r, ensure_ascii=False, indent=1)) if a.json else cetak(r)
    elif a.perintah == "kemampuan":
        for g, K in KEMAMPUAN.items():
            for n, q in K.items():
                if not x or x.lower() in f"{g} {n} {q}".lower(): print(f"{q['status']:13} {g}/{n}: {q['bukti'] or '-'}" + (f" | jalan keluar: {q['ganti']}" if q.get("ganti") else ""))
    else:
        D = MODUL if a.perintah == "modul" else GENRE
        if x and x not in D: sys.exit(f"'{x}' tidak ada; pilihan: {', '.join(D)}")
        print(yaml.safe_dump({x: D[x]}, allow_unicode=True, sort_keys=False, width=140) if x else "\n".join(f"{n:22} {q.get('tujuan') or q['inti']}" for n, q in D.items()))


if __name__ == "__main__": main()
