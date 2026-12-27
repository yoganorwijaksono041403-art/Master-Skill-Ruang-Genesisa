"""pratinjau.py : susun semua baris yang sudah direkam sesuai urutan naskah, laporkan yang belum ada."""
import json, re, subprocess, sys
from pathlib import Path
D = Path(__file__).resolve().parent
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
m = json.load(open(D / "manifest.json"))
lines = {norm(l["text"]): l["id"] for t in m["takes"].values() for l in t}
order, missing, scene = [], [], None
for row in open(D.parent / "naskah.md", encoding="utf-8"):
    s = re.match(r"## SCENE (\d)", row)
    if s: scene = int(s.group(1))
    d = re.match(r'^(GENESIS|RIKI|DIMAS|ANDRE|PELAYAN|NARATOR|VO GENESIS): "(.*)"', row.strip())
    if not d: continue
    key = norm(d.group(2))
    (order if key in lines else missing).append((scene, lines.get(key), d.group(1), d.group(2)))
print(f"terekam {len(order)} baris, belum {len(missing)}")
for s, _, w, t in missing: print("  BELUM", s, w, t[:50])
sc = [int(a) for a in sys.argv[1:]] or sorted({o[0] for o in order})
files = [D / "baris" / f"{i}.wav" for s, i, _, _ in order if s in sc]
lst = D / "_concat.txt"
gap = D / "_gap.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.35", str(gap)], check=True)
lst.write_text("".join(f"file '{f}'\nfile '{gap}'\n" for f in files))
out = D / f"pratinjau_scene{'-'.join(map(str, [sc[0], sc[-1]]))}.mp3"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-b:a", "160k", str(out)], check=True)
lst.unlink(); gap.unlink(); print(out)
