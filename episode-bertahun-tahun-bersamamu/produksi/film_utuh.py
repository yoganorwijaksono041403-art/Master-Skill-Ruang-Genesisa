"""gabung hasil/scene1..5.mp4 -> hasil/film.mp4 + film.srt. python film_utuh.py [srt <scene>]: subtitel satu scene saja"""
import sys, subprocess, json, importlib
from pathlib import Path
P = Path(__file__).resolve().parent; H = P / "hasil"
def tc(t): m = round(t * 1000); return f"{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}"
def baris(sc):
    kode = f"import sys,json;sys.argv=['x','{sc}'];import {'scene1' if sc == '1' else 'adegan'} as S;print('@@'+json.dumps([S.END,[[q['a'],q['b'],q['t']] for q in S.L]]))"
    return json.loads(next(l for l in subprocess.run([sys.executable, "-c", kode], capture_output=True, text=True, cwd=P).stdout.splitlines() if l.startswith("@@"))[2:])
def srt(scs):
    o, t0, n = [], 0.0, 0
    for sc in scs:
        end, L = baris(sc)
        for i, (a, b, t) in enumerate(L): n += 1; b2 = min(b + .25, L[i + 1][0] - .02 if i + 1 < len(L) else end); o.append(f"{n}\n{tc(t0 + a)} --> {tc(t0 + b2)}\n{t}\n")
        t0 += int(end * 30) / 30
    return "\n".join(o)
if sys.argv[1:2] == ["srt"]: (H / f"scene{sys.argv[2]}.srt").write_text(srt([sys.argv[2]]), encoding="utf-8"); print("ok"); sys.exit()
ada = [s for s in "12345" if (H / f"scene{s}.mp4").exists()]; assert len(ada) == 5, f"scene belum lengkap, baru: {ada}"
(H / "daftar.txt").write_text("".join(f"file 'scene{s}.mp4'\n" for s in ada)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(H / "daftar.txt"), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(H / "film.mp4")], check=True); (H / "film.srt").write_text(srt(ada), encoding="utf-8"); print("jadi", H / "film.mp4")
