"""ambil hasil rekaman ElevenLabs dari catatan sesi: unduh mp3 + waktu kata -> suara/asli/<kunci>.mp3, suara/kata.json"""
import json, re, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parent / "suara"; G = json.load(open(P / "kelompok.json")); K = P / "kata.json"; D = json.load(open(K)) if K.exists() else {}
PEMERAN = dict(G="j7n5yC6BN3oA2ZIWImty", N="j7n5yC6BN3oA2ZIWImty", D="EdRjgURk0bYsEI1FMHFI", R="jOoJSFaRcVyZoevbJ6MQ", K="YfJ5oZ4aBgYs5gWJva1W")          # pilihan pengguna: Bambang, Fry, Acelora, Budi (suara Andre)
naskah = {re.sub(r"\s+", " ", " ".join(t for _, t in v)): k for k, v in G.items()}
GABUNG = {"BUDI": ["1K", "2K", "4K", "5K"], "FRY": ["1D", "2D", "4D", "5D"], "ACELORA": ["2R", "4R", "5R"], "NARASI": ["3N", "5N"], "BAMBANG": ["4G", "5G"]}          # satu rekaman per tokoh, dipotong per scene
teks = lambda ks: "\n\n".join(t for k in ks for _, t in G[k])
for q, ks in GABUNG.items(): naskah[re.sub(r"\s+", " ", teks(ks))] = q
def sendiri(q, f):          # rekaman panjang tanpa waktu kata: selaraskan sendiri
    import numpy as np; sys.path[:0] = ["/tmp/claude-0/s/577664983466/scratchpad/refvid", "/tmp/claude-0/s/577664983466/scratchpad/refvid/pylib"]; from selaras import selaras
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); o, sk = selaras(x, teks(GABUNG[q])); print("selaras", q, "skor", round(sk, 3)); assert sk > -.25; return o
def pecah(q, mp3, w):
    """potong rekaman gabungan di titik paling sunyi antar-scene -> asli/<kunci>.mp3 (waktu kata relatif)"""
    import numpy as np, soundfile as sf
    wav = P / f"asli/_{q}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "1", str(wav)], check=True); y, sr = sf.read(wav); h = sr // 200; r = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)); j = 0; a = 0.0; ks = GABUNG[q]
    assert len(w) == sum(len(t.split()) for k in ks for _, t in G[k]), (q, len(w))
    for i, k in enumerate(ks):
        n = sum(len(t.split()) for _, t in G[k]); z = w[j:j + n]; j += n
        if i + 1 < len(ks): u, v = z[-1][2] - .08, w[j][1] + .06; b = u + float(np.argmin(r[int(u * 200):max(int(u * 200) + 1, int(v * 200))])) / 200
        else: b = len(y) / sr
        sf.write(P / f"asli/{k}.wav", y[int(a * sr):int(b * sr)], sr); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(P / f"asli/{k}.wav"), "-b:a", "192k", str(P / f"asli/{k}.mp3")], check=True)
        D[k] = [[t, round(max(0, c - a), 3), round(max(0, d - a), 3)] for t, c, d in z]; a = b; print("dapat", k, len(z), "kata")
def telusur(o):
    if isinstance(o, dict):
        if "media" in o: yield from o["media"]
        for v in o.values(): yield from telusur(v)
    elif isinstance(o, list):
        for v in o: yield from telusur(v)
    elif isinstance(o, str) and '"media":[{' in o:
        try: yield from telusur(json.loads(o))
        except ValueError: pass
for l in open(sys.argv[1]):
    if '\\"media\\"' not in l and '"media"' not in l: continue
    for m in telusur(json.loads(l)):
        k = naskah.get(re.sub(r"\s+", " ", m.get("prompt", "").strip()))
        if not k or k in D or not (m.get("words") or k in GABUNG) or m.get("voice", {}).get("voice_id") != (dict(BUDI=PEMERAN["K"], FRY=PEMERAN["D"], ACELORA=PEMERAN["R"], NARASI=PEMERAN["N"], BAMBANG=PEMERAN["G"])[k] if k in GABUNG else PEMERAN[k[1]]): continue
        if k in GABUNG:
            if all(q in D for q in GABUNG[k]): continue
            f = P / f"asli/_{k}.mp3"
            if subprocess.run(["curl", "-sSf", "-o", str(f), m["url"]]).returncode == 0: pecah(k, f, [[w["text"], w["start"], w["end"]] for w in m["words"] if w["type"] == "word"] if m.get("words") else sendiri(k, f))
            continue
        r = subprocess.run(["curl", "-sSf", "-o", str(P / f"asli/{k}.mp3"), m["url"]])
        if r.returncode == 0: D[k] = [[w["text"], w["start"], w["end"]] for w in m["words"] if w["type"] == "word"]; print("dapat", k, m["voice"]["name"], len(D[k]), "kata")
if "--teks" in sys.argv: [print(f"=== {q} {len(teks(ks))}\n{teks(ks)}\n") for q, ks in GABUNG.items() if not all(k in D for k in ks)]
json.dump(D, open(K, "w"), ensure_ascii=False); print("ada:", " ".join(sorted(D)), "| kurang:", " ".join(k for k in G if k not in D))
