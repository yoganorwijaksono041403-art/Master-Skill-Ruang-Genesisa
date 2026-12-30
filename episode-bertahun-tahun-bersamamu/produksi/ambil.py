"""ambil hasil rekaman ElevenLabs dari catatan sesi: unduh mp3 + waktu kata -> suara/asli/<kunci>.mp3, suara/kata.json"""
import json, re, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parent / "suara"; G = json.load(open(P / "kelompok.json")); K = P / "kata.json"; D = json.load(open(K)) if K.exists() else {}
naskah = {re.sub(r"\s+", " ", " ".join(t for _, t in v)): k for k, v in G.items()}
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
        if not k or k in D or not m.get("words"): continue
        r = subprocess.run(["curl", "-sSf", "-o", str(P / f"asli/{k}.mp3"), m["url"]])
        if r.returncode == 0: D[k] = [[w["text"], w["start"], w["end"]] for w in m["words"] if w["type"] == "word"]; print("dapat", k, m["voice"]["name"], len(D[k]), "kata")
json.dump(D, open(K, "w"), ensure_ascii=False); print("ada:", " ".join(sorted(D)), "| kurang:", " ".join(k for k in G if k not in D))
