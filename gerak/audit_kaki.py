"""Audit kaki meluncur: posisi dunia telapak saat menapak (y di tanah) harus diam. Satuan rig (1 unit ~ 1/80 tinggi tokoh)."""
import sys; sys.path.insert(0, '/tmp/claude-0/s/549635331046/scratchpad/RUANG-GENESIS/.claude/skills/ruang-genesis/scripts')
import animate as A
from animate import skeleton, GROUND
def world_feet(p):
    sk = skeleton(p); out = {}
    for s in ("L", "R"):
        x, y = sk["leg" + s][2]; out[s] = (x + p.root_dx * (0 if p.hands_local else 0), y)
    return out, sk
def audit(name, fn, dur, prm, fps=30):
    prev = None; worst = 0; tot = 0; n = 0
    for i in range(int(dur * fps)):
        t = i / fps; p = fn(t, dur, prm); sk = skeleton(p)
        f = {s: sk["leg" + s][2] for s in ("L", "R")}
        hip = sk.get("hip", (0, 0))
        if prev:
            for s in ("L", "R"):
                (x0, y0), (x1, y1) = prev[s], f[s]
                if y0 >= GROUND - .15 and y1 >= GROUND - .15:          # menapak di dua frame
                    d = abs(x1 - x0); worst = max(worst, d); tot += d; n += 1
        prev = f
    print(f"{name:28s} geser maks/frame {worst:5.2f} unit, rata {tot / max(n, 1):5.3f}, sampel {n}")
for nm, fn, prm in (("jalan", A.act_walk, {"direction": 1}), ("jalan berhenti di 2.0", A.act_walk, {"direction": 1, "stop_at": 2.0}),
                    ("idle", A.act_idle, {}), ("bicara", A.act_talk, {})):
    try: audit(nm, fn, 4.0, prm)
    except Exception as e: print(nm, "ERR", e)
def detail(fn, prm, dur=4.0):
    prev = None; rows = []
    for i in range(int(dur * 30)):
        t = i / 30; sk = skeleton(fn(t, dur, prm)); f = {s: sk["leg" + s][2] for s in ("L", "R")}
        if prev:
            for s in "LR":
                d = abs(f[s][0] - prev[s][0]); dy = abs(f[s][1] - prev[s][1])
                planted = f[s][1] >= GROUND - .15 and prev[s][1] >= GROUND - .15
                rows.append((d if planted else 0, max(d, dy), t, s))
        prev = f
    print(" geser saat menapak terbesar:", [(round(a, 2), round(t, 2), s) for a, b, t, s in sorted(rows, reverse=True)[:4]])
    print(" lompatan posisi telapak terbesar (semua fase):", [(round(b, 2), round(t, 2), s) for a, b, t, s in sorted(rows, key=lambda r: -r[1])[:4]])
print("jalan:"); detail(A.act_walk, {"direction": 1})
print("berhenti:"); detail(A.act_walk, {"direction": 1, "stop_at": 2.0})
