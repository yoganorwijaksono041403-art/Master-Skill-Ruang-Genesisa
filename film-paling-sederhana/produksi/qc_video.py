"""QC otomatis: flicker/lonjakan luminans, frame hitam/beku, clipping & bolong audio, kesesuaian durasi."""
import subprocess, sys, json, numpy as np
f = sys.argv[1]; W, H = 108, 192
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32); n = len(v); lum = v.mean((1, 2)); d = np.abs(np.diff(v, axis=0)).mean((1, 2))
med = np.median(d); jumps = [(i + 1, round(float(d[i]), 1)) for i in range(len(d)) if d[i] > max(18, med * 8)]
flick = [i for i in range(1, n - 1) if abs(lum[i] - lum[i - 1]) > 6 and abs(lum[i] - lum[i + 1]) > 6 and np.sign(lum[i] - lum[i - 1]) == np.sign(lum[i] - lum[i + 1])]
black = [i for i in range(n) if lum[i] < 2]; frozen = []; run = 0
for i, x in enumerate(d):
    run = run + 1 if x < .05 else 0
    if run == 45: frozen.append(i - 44)
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
clip = int((np.abs(a) > .999).sum()); e = np.sqrt(np.convolve((a ** 2).mean(1), np.ones(4800) / 4800, "same"))[::4800]
holes = [round(i * .1, 1) for i in range(1, len(e) - 1) if e[i] < 1e-4 and e[i - 1] > 1e-3]
print(json.dumps(dict(frames=n, durasi_video=round(n / 30, 2), durasi_audio=round(len(a) / 48000, 2), lompatan_potong=jumps, flicker=flick, frame_hitam=len(black), frame_hitam_awal=black[:5], beku_1_5dtk=frozen, clipping=clip, audio_bolong=holes), ensure_ascii=False))
