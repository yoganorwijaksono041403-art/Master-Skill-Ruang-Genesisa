"""audio_s1..5.wav -> tiap scene -14 LUFS, puncak dibatasi (oversampling 192 kHz), panjang pas per frame, lalu dipasang ke hasil/film.mp4 tanpa menyentuh gambar"""
import subprocess, re, numpy as np, soundfile as sf
from pathlib import Path
H = Path(__file__).resolve().parent / "hasil"; SR = 48000
def ukur(f): e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; e = e[e.rfind("Summary"):]; return float(re.search(r"I:\s+(-?[\d.]+)", e)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", e)[1])
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
out = []
for s in "12345":
    n = len(list((H / f"s{s}").glob("*.jpg"))); a = H / f"audio_s{s}.wav"; b = H / f"master_s{s}.wav"; g = -14 - ukur(a)[0]
    for _ in range(4):
        ff("-i", a, "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.78:attack=4:release=60:level=false:latency=true,aresample=48000", "-c:a", "pcm_s24le", b); I, pk = ukur(b)
        if abs(I + 14) < .1: break
        g += -14 - I
    y, _ = sf.read(b); L = n * SR // 30; y = np.pad(y, ((0, max(0, L - len(y))), (0, 0)))[:L]; out.append(y); print(s, n, "gain", round(g, 1), "LUFS", I, "puncak", pk)
sf.write(H / "master.wav", np.concatenate(out), SR, subtype="PCM_24")
ff("-i", H / "film.mp4", "-i", H / "master.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", H / "film_final.mp4"); print("film", ukur(H / "film_final.mp4"))
