"""tambah.py <nama_take> <url> <json baris> : unduh take, catat di manifest, potong per baris."""
import json, subprocess, sys
from pathlib import Path
D = Path(__file__).resolve().parent
name, url, lines = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
subprocess.run(["curl", "-sfL", "-o", str(D / "take" / f"{name}.mp3"), url], check=True)
m = json.load(open(D / "manifest.json"))
m["takes"][name] = [dict(id=i, start=a, end=b, text=t) for i, a, b, t in lines]
json.dump(m, open(D / "manifest.json", "w"), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, str(D / "potong.py")], check=True, capture_output=True)
for i, a, b, t in lines: print(i, round(b - a, 2), t[:45])
