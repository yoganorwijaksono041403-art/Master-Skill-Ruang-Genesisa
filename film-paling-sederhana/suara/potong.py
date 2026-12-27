"""Potong take ElevenLabs menjadi file per baris dialog berdasar timestamp kata (detik)."""
import json, subprocess, sys
from pathlib import Path
D = Path(__file__).resolve().parent
M = json.load(open(D / "manifest.json"))
for take, lines in M["takes"].items():
    src = D / "take" / f"{take}.mp3"
    for i, ln in enumerate(lines):
        a = max(0.0, ln["start"] - 0.05)
        nxt = lines[i + 1]["start"] if i + 1 < len(lines) else ln["end"] + 0.4
        b = min(ln["end"] + 0.22, nxt - 0.03)
        out = D / "baris" / f"{ln['id']}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src),
                        "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse", "-ar", "48000", "-ac", "1", str(out)], check=True)
        print(ln["id"], f"{b - a:.2f}s", ln["text"][:50])
