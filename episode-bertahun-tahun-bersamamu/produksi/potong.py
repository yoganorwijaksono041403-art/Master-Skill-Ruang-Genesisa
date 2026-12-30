"""potong rekaman per kalimat -> suara/s<n>/<i>.wav + suara/scene<n>.json (waktu kata relatif). Hanya scene yang rekamannya lengkap."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
P = Path(__file__).resolve().parent / "suara"; sys.path.insert(0, str(P))
KT = json.load(open(P / 'kata.json')); W = {k: ' '.join(f'{a} {b}' for _, a, b in v) for k, v in KT.items()}
G = json.load(open(P / "kelompok.json")); SR = 48000
for s in "12345":
    ks = [k for k in G if k[0] == s]; kurang = [k for k in ks if k not in W or not (P / f"asli/{k}.mp3").exists()]; B = {}; (P / f"s{s}").mkdir(exist_ok=True)
    for k in ks:
        if k in kurang: continue
        w = np.array([float(x) for x in W[k].split()]).reshape(-1, 2); n = sum(len(t.split()) for _, t in G[k]); assert len(w) == n, (k, len(w), n)
        f = P / f"asli/{k}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / f"asli/{k}.mp3"), *(["-af", "afftdn=nr=18:nf=-62:tn=0,equalizer=f=3200:t=q:w=0.8:g=11,treble=g=5:f=6000"] if k[1] == "K" else []), "-ar", str(SR), "-ac", "1", str(f)], check=True); y = sf.read(f)[0]; h = SR // 200; r = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)); akt = r[r > np.percentile(r, 95) * .06]; rms = np.sqrt((akt ** 2).mean()); g = 10 ** (-19 / 20) / rms; j = 0; amb = np.percentile(r, 95) * .045
        for i, (idx, t) in enumerate(G[k]):
            q = w[j:j + len(t.split())]; a0 = w[j - 1, 1] if j else 0; b0 = w[j + len(q), 0] if j + len(q) < len(w) else len(y) / SR; j += len(q); c = lambda u, v: u + np.argmin(r[int(u * 200):max(int(u * 200) + 1, int(v * 200))]) / 200          # potong di titik paling sunyi antarkalimat
            a = c(max(0, a0 - .05), q[0, 0] + .06) if j > len(q) else 0; b = c(q[-1, 1] - .08, b0 + .06) if b0 < len(y) / SR else len(y) / SR; z = y[int(a * SR):int(b * SR)].copy() * g; e = np.where(r[int(a * 200):int(b * 200)] > amb)[0]; m0 = max(0, e[0] / 200 - .02) if len(e) else 0; m1 = min(len(z) / SR, e[-1] / 200 + .07) if len(e) else len(z) / SR; z = z[int(m0 * SR):int(m1 * SR)]; rz = np.sqrt((z[:len(z) // h * h].reshape(-1, h) ** 2).mean(1)); rz = rz[rz > np.percentile(rz, 95) * .06]; z = z * np.clip(10 ** (-19 / 20) / np.sqrt((rz ** 2).mean()), .56, 2.0);          # ratakan level antarkalimat (maks 6 dB)
            n_ = min(480, len(z) // 4); z[:n_] *= np.linspace(0, 1, n_); z[-n_:] *= np.linspace(1, 0, n_); sf.write(P / f"s{s}/{idx:02d}.wav", np.clip(z, -.98, .98), SR, subtype="PCM_24"); L = len(z) / SR
            B[idx] = dict(kata=[[wd, round(float(np.clip(u - a - m0, 0, L)), 3), round(float(np.clip(v - a - m0, .03, L)), 3)] for wd, (u, v) in zip(t.split(), q)], durasi=round(L, 3))
        print(k, "rms", round(20 * np.log10(rms), 1), "gain", round(20 * np.log10(g), 1), [B[i]["durasi"] for i, _ in G[k]])
    if not kurang: json.dump(dict(baris=[B[i] for i in range(len(B))]), open(P / f"scene{s}.json", "w"), ensure_ascii=False)
    print("scene", s, "LENGKAP" if not kurang else f"kurang {kurang}")
