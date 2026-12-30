"""Waktu kata per kalimat (MFCC+DTW terhadap espeak, per segmen) -> ep1/kata.json. Genesis memakai perkiraan bila ep1/g.wav belum ada."""
import subprocess, io, json, re, os, numpy as np, librosa, soundfile as sf
sr = 16000; hop = 160
RL = [l.strip() for l in open("ep1/riki.txt") if l.strip()]; GL = [l.strip() for l in open("ep1/genesis.txt") if l.strip()]
SEG_R = [(0, 2.62), (3.5, 8.15), (9.2, 10.5), (11.42, 15.52), (16.36, 24.06), (24.30, 29.84), (30.22, 39.0), (39.34, 42.78), (43.58, 52.74), (52.98, 60.0)]
_c = {}
def esp(w):
    k = re.sub(r"[^\w-]", "", w).lower(); k = {"bro": "bro", "gen": "gen", "americano": "amerikano"}.get(k, k)
    if k not in _c: o = subprocess.run(["espeak-ng", "-v", "id", "-s", "170", "-p", "25", "--stdout", k], capture_output=True).stdout; a, r = sf.read(io.BytesIO(o)); a = librosa.resample(a.astype(np.float32), orig_sr=r, target_sr=sr); a, _ = librosa.effects.trim(a, top_db=35); _c[k] = a / np.abs(a).max() * .8
    return _c[k]
def feat(x):
    m = librosa.feature.mfcc(y=x, sr=sr, n_mfcc=14, hop_length=hop, n_fft=512, n_mels=40)[1:]; e = librosa.feature.rms(y=x, hop_length=hop, frame_length=512)[0]; sp = e > .04 * np.percentile(e, 95); m = (m - m[:, sp].mean(1, keepdims=True)) / (m[:, sp].std(1, keepdims=True) + 1e-6); m[:, ~sp] = 0; return np.vstack([m, np.where(sp, 4., -4.)[None] * 1.2]), sp
def align(y, ws):
    ref, bd, pos = [], [], 0; sil = np.random.default_rng(0).normal(0, 1e-4, int(.22 * sr)).astype(np.float32)
    for w in ws:
        c = esp(w); bd.append((pos, pos + len(c))); ref.append(c); pos += len(c)
        if w[-1] in ",.?!": ref.append(sil); pos += len(sil)
    A, _ = feat(np.concatenate(ref).astype(np.float32)); B, sp = feat(y); D, wp = librosa.sequence.dtw(A, B, metric="euclidean", step_sizes_sigma=np.array([[1, 1], [1, 2], [2, 1], [1, 0], [0, 1]]), weights_mul=np.array([1, 1.2, 1.2, 1.3, 1.1])); wp = wp[::-1]
    def m(fr): j = wp[wp[:, 0] == fr, 1]; return float(np.median(j)) if len(j) else float(wp[min(len(wp) - 1, np.searchsorted(wp[:, 0], fr)), 1])
    t = np.where(sp)[0]; out = [[w, m(min(a // hop, A.shape[1] - 1)) * hop / sr, m(min(b // hop, A.shape[1] - 1)) * hop / sr] for w, (a, b) in zip(ws, bd)]
    out[0][1] = t[0] * hop / sr; out[-1][2] = t[-1] * hop / sr
    for a, b in zip(out, out[1:]): a[2] = max(a[2], a[1] + .06); b[1] = max(b[1], a[2] - .02)
    return out
def segs(path, n):
    y, _ = librosa.load(path, sr=sr); e = librosa.feature.rms(y=y, hop_length=hop, frame_length=512)[0]; act = e > 10 ** (-40 / 20) * np.abs(y).max(); i = np.where(act)[0]; g = [(b - a, a, b) for a, b in zip(i, i[1:]) if b - a > 20]; cut = sorted(sorted(g, reverse=True)[:n - 1], key=lambda q: q[1]); s = [i[0]] + [c[2] for c in cut]; e_ = [c[1] for c in cut] + [i[-1]]; return [(max(0, a * hop / sr - .06), b * hop / sr + .10) for a, b in zip(s, e_)]
if __name__ == "__main__":
    y, _ = librosa.load("ep1/r.wav", sr=sr); O = {"R": [], "G": []}
    for l, (a, b) in zip(RL, SEG_R): O["R"].append(dict(seg=[a, b], w=[[w, s, e] for w, s, e in align(y[int(a * sr):int(b * sr)], l.split())]))
    if os.path.exists("ep1/g.wav"):
        y, _ = librosa.load("ep1/g.wav", sr=sr)
        for l, (a, b) in zip(GL, segs("ep1/g.wav", len(GL))): O["G"].append(dict(seg=[a, b], w=align(y[int(a * sr):int(b * sr)], l.split())))
    else:
        for l in GL:
            t = .06; ws = []
            for w in l.split(): d = .10 + .052 * len(re.sub(r"\W", "", w)); ws.append([w, t, t + d]); t += d + (.45 if w[-1] in ".?" else .22 if w[-1] == "," else 0)
            O["G"].append(dict(seg=[0, t], w=ws, dummy=True))
    json.dump(O, open("ep1/kata.json", "w"))
    for k in "RG": [print(k, i, [round(x, 2) for x in q["seg"]], " ".join(f"{w}@{s:.2f}" for w, s, e in q["w"])[:150]) for i, q in enumerate(O[k])]
