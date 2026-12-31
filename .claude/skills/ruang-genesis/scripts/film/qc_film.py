"""QC otomatis mode film. Tiap butir diukur dari MP4 jadi, bukan dari niat. Lulus otomatis BUKAN lulus mutu: lembar_*.jpg tetap harus dilihat dan dinilai."""
import json, subprocess
import cv2, numpy as np
from jalur import P
import naskah as N
from mesin import FORMAT
H = P / "hasil"


def desis(f, S, batas=-48):
    """derau di atas 2,5 kHz pada jeda antarkalimat -> [(detik, dB)]; latar sintetis yang terlalu keras terdengar sebagai desis. Rekaman pengguna tidak dinilai."""
    import soundfile as sf
    from scipy.signal import butter, sosfilt
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout; y = sosfilt(butter(4, 2500, "high", fs=48000, output="sos"), np.frombuffer(raw, np.float32)); isi = np.zeros(len(y), bool); t0 = 0; O = []
    for s in S:
        for i, q in enumerate(s.L):
            w = N.P / f"suara/{s.id}/{i:02d}.wav"; b = q["a"] + sf.info(str(w)).duration if w.exists() else q["b"]; isi[int(max(0, t0 + q["a"] - .1) * 48000):int((t0 + max(b, q["b"]) + .12) * 48000)] = True
        t0 += s.END
    for j in range(0, len(y) - 9600, 9600):
        if not isi[j:j + 9600].any():
            v = 20 * np.log10(np.sqrt((y[j:j + 9600] ** 2).mean()) + 1e-9)
            if v > batas and (not O or j / 48000 - O[-1][0] > 1): O.append((j / 48000, v))
    return O


def periksa(film):
    if not (H / "terakhir.txt").exists(): raise SystemExit("belum ada film untuk diperiksa; jalankan tahap render lalu rakit")
    J = json.loads((H / "terakhir.txt").read_text()); f = H / J["mp4"]; B = []; cat = lambda n, ok, ket: B.append((n, ok, ket)); idx = {str(d.get("id", i + 1)): i for i, d in enumerate(film["adegan"])}; S = [N.Adegan(film, idx[x]) for x in J["adegan"]]; draf = bool(J["sub"])
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True).stdout); v = next(s for s in pr["streams"] if s["codec_type"] == "video"); au = next(s for s in pr["streams"] if s["codec_type"] == "audio"); n = sum(round(s.END * 30) for s in S)
    cat("Format", (v["width"], v["height"]) == tuple(x // (2 if draf else 1) for x in FORMAT[film.get("format", "tegak")]) and v["codec_name"] == "h264" and v["r_frame_rate"] == "30/1" and v["pix_fmt"] == "yuv420p" and au["codec_name"] == "aac", f"{v['width']}x{v['height']} {v['codec_name']} {v['r_frame_rate']} {au['codec_name']}{' (DRAF, bukan final)' if draf else ''}")
    w_, h_ = {"tegak": (135, 240), "mendatar": (240, 136), "persegi": (180, 180)}[film.get("format", "tegak")]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"scale={w_}:{h_}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout; G = np.frombuffer(raw, np.uint8).reshape(-1, h_, w_, 3); g = G.astype(np.float32).mean(3)
    cat("Jumlah frame", len(G) == n, f"{len(G)} dari {n}"); cat("Durasi audio = gambar", abs(float(au["duration"]) - n / 30) < .06, f"{float(au['duration']):.2f} vs {n / 30:.2f} dtk")
    d = np.abs(np.diff(g, axis=0)).mean((1, 2)); cut = set(); t0 = 0; tepi = set(range(0, 17))          # pudar masuk pembuka
    for s in S:
        for z in s.SH: cut |= {round((t0 + z["t"]) * 30) + e for e in (-2, -1, 0, 1)}
        for z, y in zip(s.SH, s.SH[1:] + [dict(t=s.END)]):          # grafis: teks memang masuk mendadak, bukan cacat
            if 'grafis' in film.get('plat', {}).get(z['plat'], {}): cut |= set(range(round((t0 + z['t']) * 30), round((t0 + y['t']) * 30)))
        for q in s.L:
            for r in N.potongan(q["w"]): tepi |= {round((t0 + r[0][1]) * 30) + e for e in (-3, -2, -1, 0, 1)}
            tepi |= {round((t0 + q["b"] + .25) * 30) + e for e in (-2, -1, 0, 1, 2)} | {round((t0 + q["a"] - .05) * 30) + e for e in (-2, -1, 0, 1, 2)}
        e_ = round((t0 + s.END) * 30); tepi |= set(range(e_ - 17, e_ + 17)); t0 += s.END
    gb = np.abs(np.diff(g[:, :int(h_ * .785)], axis=0)).mean((1, 2))          # tanpa pita subtitle
    lon = [k for k in range(3, len(gb) - 4) if not {k, k + 1} & (cut | tepi) and gb[k] > max(1.4, 4 * np.median(gb[max(0, k - 6):k + 7]))]; cat("Lonjakan gambar di luar potongan", not lon, ("tidak ada" + (" (plat grafis tidak dinilai di butir ini)" if any("grafis" in q for q in film.get("plat", {}).values()) else "")) if not lon else "detik " + ", ".join(f"{k / 30:.2f}" for k in lon[:12]))
    lum = g.mean((1, 2)); dalam = [k for k in range(len(lum)) if k not in tepi]; cat("Frame hitam", not [k for k in dalam if lum[k] < 3], f"{sum(lum[k] < 3 for k in dalam)} di luar pudar"); beku = max((sum(1 for _ in q) for q in _runtun(d < .02)), default=0); cat("Frame beku", beku < 20, f"terpanjang {beku} frame")
    fl = [k for k in range(1, len(lum) - 1) if k not in cut | tepi and abs(lum[k] - lum[k - 1]) > 6 and (lum[k] - lum[k - 1]) * (lum[k] - lum[k + 1]) > 0]; cat("Kedip cahaya", len(fl) < 3, f"{len(fl)} frame")
    from buat_film import ukur; I, pk = ukur(f); cat("Loudness", abs(I + 14) <= .7, f"{I} LUFS (target -14)"); cat("Puncak sejati", pk <= -1, f"{pk} dBTP (maks -1)"); ds = desis(f, S); cat("Desis latar", not ds, "jeda antarkalimat bersih" if not ds else "terdengar berisik di detik " + ", ".join(f"{t:.1f} ({v:.0f} dB)" for t, v in ds[:8]) + "; pakai `bunyi_latar: bersih` atau turunkan suasana")
    # sinkron: tiap kalimat asli dicari lagi di audio film jadi
    from scipy.signal import correlate, resample_poly; import soundfile as sf
    A = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); t0 = 0; dl = []; mir = []; bibir = []
    for s in S:
        for i, q in enumerate(s.L):
            y = resample_poly(sf.read(P / f"suara/{s.id}/{i:02d}.wav")[0], 1, 6); a0 = int((t0 + q["a"] - .4) * 8000); p0 = max(0, -a0); seg = np.pad(A[max(0, a0):a0 + len(y) + 6400], (p0, 0)); c = correlate(seg, y, "valid"); j = int(np.argmax(np.abs(c))); dl.append(abs(j / 8000 - .4) * 1000); mir.append(abs(c[j]) / np.sqrt((y ** 2).sum() * (seg[j:j + len(y)] ** 2).sum() + 1e-9))
            if q["s"] != "N" and not q["batin"]:          # hanya pembicara: bibir tokoh lain harus diam; pembicara harus terbuka saat vokal
                T = np.arange(q["a"], q["b"], 1 / 30); buka = [s.mulut(q["s"], t) for t in T]; lain = [k for k in s.d["tokoh"] if k != q["s"] and any(s.mulut(k, t) for t in T)]
                if lain or max((b[1] for b in buka if b), default=0) < .15: bibir.append(f"{s.id}/{i}")
        t0 += s.END
    if dl: cat("Sinkron dialog", max(dl) <= 34, f"{len(dl)} kalimat, selisih maks {max(dl):.0f} ms, kemiripan min {min(mir):.2f}"); cat("Bibir: hanya pembicara", not bibir, "semua kalimat" if not bibir else f"salah di {bibir}")
    import adegan as AD, ukur_gerak as UG; PG = [(s.id, AD.Panggung(film, idx[s.id])) for s in S]; kasar = [(n_, *x) for n_, g_ in PG for x in UG.periksa(g_)]; mati = [f"adegan {n_}: {x}" for n_, g_ in PG for x in UG.hidup(g_)]; cat("Tokoh tetap hidup", not mati, "tidak ada yang membeku, serempak, atau berulang" if not mati else "; ".join(mati[:6])); cat("Gerak halus", not kasar, "tangan, kepala, badan di bawah ambang" if not kasar else "; ".join(f"adegan {x[0]} {x[1]} {x[2]} dtk {x[3]:.1f} hentakan {x[5]}" for x in kasar[:6]))
    cara = sorted({q["cara"] for s in S for q in (json.loads((P / f"suara/{s.id}/kata.json").read_text()) if s.L else [])}); cat("Sumber waktu bibir", not any("PERKIRAAN" in c for c in cara), ", ".join(cara) or "tanpa dialog")
    lama = [(s.id, round(z["t"], 1), round(y["t"] - z["t"], 1)) for s in S for z, y in zip(s.SH, s.SH[1:] + [dict(t=s.END)]) if y["t"] - z["t"] > 7]; cat("Panjang shot", not lama, "semua <= 7 dtk" if not lama else f"terlalu lama: {lama}")
    seri = [(s.id, round(a["t"], 1)) for s in S for a, b, c in zip(s.SH, s.SH[1:], s.SH[2:]) if a["plat"] == b["plat"] == c["plat"]]; cat("Komposisi berulang", not seri, "tidak ada sudut sama 3x berturut" if not seri else str(seri))
    # lembar untuk mata manusia
    from buat_film import lembar; cap = cv2.VideoCapture(str(f)); t0 = 0; K = {}
    for s in S:
        for z, y in zip(s.SH, s.SH[1:] + [dict(t=s.END)]): K[round((t0 + (z["t"] + y["t"]) / 2) * 30)] = f"{s.id} {z['plat']}"
        t0 += s.END
    I_ = []
    for k, nm in sorted(K.items()): cap.set(cv2.CAP_PROP_POS_FRAMES, k); ok, im = cap.read(); im = cv2.resize(im, (270, 480) if h_ > w_ else (480, 270) if w_ > h_ else (360, 360), interpolation=cv2.INTER_AREA); cv2.putText(im, f"{k / 30:.1f} {nm}", (5, 13), 0, .4, (0, 255, 255), 1, cv2.LINE_AA); I_.append(im)
    lembar(I_, min(8, len(I_)), H / "lembar_shot.jpg"); L_ = [G[k].copy() for k in range(0, len(G), 30)]; lembar(L_, min(16, len(L_)), H / "lembar_detik.jpg")
    lulus = sum(b[1] for b in B); (H / "laporan_qc.md").write_text(f"# QC {J['mp4']}\n\n**{lulus}/{len(B)} butir otomatis lulus.** Mutu visual tetap dinilai manusia dari `lembar_shot.jpg` dan `lembar_detik.jpg` (7 kategori, minimal 8/10, lihat references/kualitas.md).\n\n| Butir | Hasil | Bukti |\n|---|---|---|\n" + "".join(f"| {a} | {'LULUS' if b else 'GAGAL'} | {c} |\n" for a, b, c in B), encoding="utf-8")
    for a, b, c in B: print("LULUS" if b else "GAGAL", a, "-", c)
    print(f"QC {lulus}/{len(B)}"); return lulus == len(B)


def _runtun(m):
    q = []
    for x in m:
        if x: q.append(1)
        elif q: yield q; q = []
    if q: yield q
