"""MODE FILM RUANG GENESIS: film.yaml -> MP4 jadi. Satu perintah:

  python3 buat_film.py <proyek> [suara|rencana|plat|dunia|draf|uji|render|rakit|qc|semua] [opsi]

  suara     buat/potong suara tiap kalimat + waktu kata & bunyi        rencana  cetak garis waktu dialog dan daftar shot
  plat      render set 3D (Blender) yang belum ada (--preview = kecil)  draf     lembar kontak: 1 frame per shot + frame bicara
  dunia     render shot `dunia` (3D penuh, tokoh berada di dalam ruang; bisa dilanjutkan)
  uji       <adegan> <t,t,..>  frame ukuran penuh pada waktu tertentu   render   frame final, dipotong 120 frame, bisa dilanjutkan
  rakit     audio + -14 LUFS / puncak <= -1 dBTP per adegan, gabung, srt  qc     pemeriksaan otomatis + laporan
  semua     suara -> plat -> render -> rakit -> qc
Opsi: --adegan 1,3   --proses 4   --draf (540x960 dari plat pratinjau)   --ulang-suara
"""
import argparse, json, os, re, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent


# semua yang memengaruhi gambar: bila salah satunya berubah, frame lama tidak dipakai lagi
SUMBER_GAMBAR = "dunia_film adegan mesin naskah layar akting hidup alam fisika_mobil layar_set gaya_sinema foto360 grafis_ruang lambang".split()
SUMBER_TOKOH = "character fonem animate perform shading rambut_lukis rambut_wanita gaya_pria motion_library".split()

def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
def ukur(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; e = e[e.rfind("Summary"):]; return float(re.search(r"I:\s+(-?[\d.]+)", e)[1]), float(re.search(r"Peak:\s+(-?[\d.]+|-inf)", e)[1])


def lembar(I, kolom, out):
    import cv2, numpy as np
    while len(I) % kolom: I.append(I[0] * 0)
    cv2.imwrite(str(out), np.vstack([np.hstack(I[k:k + kolom]) for k in range(0, len(I), kolom)]), [1, 92])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("proyek"); ap.add_argument("tahap", nargs="?", default="semua"); ap.add_argument("sisa", nargs="*"); ap.add_argument("--adegan"); ap.add_argument("--proses", type=int, default=min(4, os.cpu_count() or 1)); ap.add_argument("--draf", action="store_true"); ap.add_argument("--preview", action="store_true"); ap.add_argument("--ulang-suara", action="store_true"); ap.add_argument("--potong", help=argparse.SUPPRESS); a = ap.parse_args()
    P = Path(a.proyek).resolve(); os.environ["RG_FILM"] = str(P); sys.path.insert(0, str(HERE)); H = P / "hasil"; H.mkdir(parents=True, exist_ok=True)
    import jalur, naskah as N
    film = N.muat(); D = film["adegan"]; ids = [str(d.get("id", i + 1)) for i, d in enumerate(D)]; pilih = [i for i, x in enumerate(ids) if not a.adegan or x in a.adegan.split(",")]; T = ["suara", "plat", "dunia", "render", "rakit", "qc"] if a.tahap == "semua" else [a.tahap]; sub = "draf_" if a.draf else ""
    if not (H.exists() and D): raise SystemExit("film.yaml kosong")

    def panggung(i):
        import mesin as F, adegan as AD, cv2
        F.setup(a.draf, film.get("format", "tegak")); return F, AD.Panggung(film, i)

    if a.potong:                 # pekerja render
        import cv2
        i, k0, k1 = map(int, a.potong.split(":")); F, g = panggung(i); o = H / f"{sub}frame_{ids[i]}"
        for k in range(k0, min(k1, round(g.a.END * 30))):
            f = o / f"{k:05d}.jpg"
            if not f.exists(): t = f.with_name("_" + f.name); cv2.imwrite(str(t), g.gambar(k / 30, k)[:, :, ::-1], [1, 95]); t.rename(f)
        return
    if "suara" in T: import suara; suara.buat(film, a.ulang_suara)
    if "rencana" in T:
        for i in pilih:
            import adegan; s = adegan.Panggung(film, i).a; print(f"== adegan {ids[i]}  {s.END:.2f} dtk  suara: {'sudah ada' if s.rekaman else 'PERKIRAAN (belum ada suara)'}")
            for q in s.L: print(f"  {q['a']:6.2f}-{q['b']:6.2f} {q['s']:>3} [{q['plat']}] {q['ex']}: {q['t']}")
            for z, y in zip(s.SH, s.SH[1:] + [dict(t=s.END)]): print(f"  shot {z['t']:6.2f} {y['t'] - z['t']:5.2f} dtk {z['plat']}{'   <- panjang: beri perubahan bermakna' if y['t'] - z['t'] > 6.5 else ''}")
    if "plat" in T:
        import common; r = subprocess.run([common.blender_python(), str(HERE / "plat.py"), *a.sisa, *(["--preview"] if a.preview or a.draf else [])], env=os.environ)
        if r.returncode: raise SystemExit("tahap plat gagal")
    if "dunia" in T:
        import dunia_film as DF
        for i in pilih: DF.render(panggung(i)[1], a.draf, a.proses, a.sisa)
    if "uji" in T or "draf" in T:
        import cv2
        for i in ([ids.index(a.sisa[0])] if "uji" in T else pilih):
            F, g = panggung(i); s = g.a
            if "uji" in T: ts = [s.t(x if re.search("[a-z]", x) else float(x)) for x in a.sisa[1].split(",")]
            else: ts = sorted({round((z["t"] + y["t"]) / 2, 2) for z, y in zip(s.SH, s.SH[1:] + [dict(t=s.END)])})
            I = []
            for t in ts: q = cv2.resize(g.gambar(t)[:, :, ::-1], (360 * F.W // min(F.W, F.H), 360 * F.H // min(F.W, F.H)) if F.W != F.H * 9 // 16 else (360, 640), interpolation=cv2.INTER_AREA).copy(); cv2.putText(q, f"{ids[i]} {t:.2f} {s.shot_di(t)[1]['plat']}", (6, 14), 0, .42, (0, 255, 255), 1, cv2.LINE_AA); I.append(q)
            lembar(I, min(6, len(I)), H / f"{a.tahap}_{ids[i]}.jpg"); print("jadi", H / f"{a.tahap}_{ids[i]}.jpg")
    if "render" in T:
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENCV_NUM_THREADS="1", MALLOC_ARENA_MAX="2")
        for i in pilih:
            n = round(N.Adegan(film, i).END * 30); o = H / f"{sub}frame_{ids[i]}"; o.mkdir(exist_ok=True); t0 = time.time(); gagal = ""
            import hashlib; sd = N.Adegan(film, i); pk_ = sorted({z["plat"] for z in sd.SH}); bk = [*(HERE / f"{q}.py" for q in SUMBER_GAMBAR), *(HERE.parent / f"{q}.py" for q in SUMBER_TOKOH), P / f"suara/{ids[i]}/kata.json", *(P / ("plates_prev" if a.draf else "plates") / q / "cam.json" for q in pk_)]
            kc = hashlib.sha1((json.dumps([sd.d, film["tokoh"], [film.get("plat", {}).get(q) for q in pk_], film.get("tanda_air"), film.get("subtitle"), film.get("subtitle_y"), film.get("subtitle_ukuran"), film.get("hidup"), film.get("gaya")], sort_keys=True, default=str) + "".join(hashlib.sha1(b.read_bytes()).hexdigest() if b.exists() else "-" for b in bk)).encode()).hexdigest(); kf = o / "kunci.txt"
            if not kf.exists() or kf.read_text() != kc:          # naskah, suara, plat, atau mesin berubah: frame lama tidak boleh tercampur
                for f in o.glob("[0-9]*.jpg"): f.unlink()
                kf.write_text(kc)
            for f in o.glob("[0-9]*.jpg"):       # sisa render lama yang lebih panjang tidak ikut terpasang
                if int(f.stem) >= n: f.unlink()
            for _ in range(3):
                antre = [k for k in range(0, n, 120) if any(not (o / f"{j:05d}.jpg").exists() for j in range(k, min(n, k + 120)))]; jalan = []
                while antre or jalan:
                    while antre and len(jalan) < a.proses: k = antre.pop(0); jalan.append(subprocess.Popen([sys.executable, __file__, str(P), "render", "--potong", f"{i}:{k}:{k + 120}", *(["--draf"] if a.draf else [])], env=env, stderr=subprocess.PIPE, text=True))
                    time.sleep(.3)
                    for p in [p for p in jalan if p.poll() is not None]:
                        jalan.remove(p); e = p.stderr.read()
                        if p.returncode: gagal = e[-800:]
                if len(list(o.glob("[0-9]*.jpg"))) == n: break
            ada = len(list(o.glob("[0-9]*.jpg"))); print(f"[render] adegan {ids[i]}: {ada}/{n} frame, {time.time() - t0:.0f} dtk", flush=True)
            if ada != n: raise SystemExit("render tidak lengkap\n" + gagal)
    if "rakit" in T:
        import suasana, adegan as AD, numpy as np, soundfile as sf; Y = []
        for i in pilih:
            g = AD.Panggung(film, i); x = ids[i]; n = round(g.a.END * 30); o = H / f"{sub}frame_{x}"
            if len(list(o.glob("[0-9]*.jpg"))) != n: raise SystemExit(f"frame adegan {x} belum lengkap ({n}); jalankan render")
            suasana.buat(g); w, m = H / f"audio_{x}.wav", H / f"master_{x}.wav"; gn = -14 - ukur(w)[0]
            for _ in range(5):          # limiter pada 192 kHz: puncak antarsampel tidak lolos (loudnorm + AAC dulu lolos +1,1 dBTP)
                ff("-i", w, "-af", f"volume={gn:.2f}dB,aresample=192000,alimiter=limit=0.78:attack=4:release=60:level=false:latency=true,aresample=48000", "-c:a", "pcm_s24le", m); I, pk = ukur(m)
                if abs(I + 14) < .1: break
                gn += -14 - I
            y = sf.read(m)[0]; L = n * 1600; Y.append(np.pad(y, ((0, max(0, L - len(y))), (0, 0)))[:L]); print(f"[rakit] {x}: {I} LUFS, puncak {pk} dBTP")
            vg = H / f"{sub}gambar_{x}.mp4"
            if not vg.exists() or vg.stat().st_mtime < max(q.stat().st_mtime for q in o.glob("[0-9]*.jpg")): ff("-framerate", 30, "-i", o / "%05d.jpg", "-c:v", "libx264", "-preset", "medium", "-crf", 19, "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", vg)          # frame tidak berubah: hanya suara yang dirakit ulang
        sf.write(H / "master.wav", np.concatenate(Y), 48000, subtype="PCM_24"); (H / "daftar.txt").write_text("".join(f"file '{sub}gambar_{ids[i]}.mp4'\n" for i in pilih)); nm = sub + film.get("nama", P.name) + ("" if len(pilih) == len(D) else "-" + "-".join(ids[i] for i in pilih))
        ff("-f", "concat", "-safe", 0, "-i", H / "daftar.txt", "-i", H / "master.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", H / f"{nm}.mp4"); (H / f"{nm}.srt").write_text(N.srt([N.Adegan(film, i) for i in pilih]), encoding="utf-8"); (H / "terakhir.txt").write_text(json.dumps(dict(mp4=f"{nm}.mp4", adegan=[ids[i] for i in pilih], sub=sub))); print("JADI", H / f"{nm}.mp4", ukur(H / f"{nm}.mp4"))
    if "qc" in T: import qc_film; sys.exit(0 if qc_film.periksa(film) else 1)


if __name__ == "__main__": main()
