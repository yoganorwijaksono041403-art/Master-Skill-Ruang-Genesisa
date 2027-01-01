"""gabung hasil/scene1..5.mp4 -> hasil/film.mp4 + film.srt. python film_utuh.py [srt <scene>]: subtitel satu scene saja"""
import sys, subprocess, json, importlib
from pathlib import Path
P = Path(__file__).resolve().parent; H = P / "hasil"
def tc(t): m = round(t * 1000); return f"{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}"
def baris(sc):
    kode = f"import sys,json;sys.argv=['x','{sc}'];import {'scene1' if sc == '1' else 'adegan'} as S;print('@@'+json.dumps([S.END,[[q['a'],q['b'],q['t']] for q in S.L]]))"
    return json.loads(next(l for l in subprocess.run([sys.executable, "-c", kode], capture_output=True, text=True, cwd=P).stdout.splitlines() if l.startswith("@@"))[2:])
