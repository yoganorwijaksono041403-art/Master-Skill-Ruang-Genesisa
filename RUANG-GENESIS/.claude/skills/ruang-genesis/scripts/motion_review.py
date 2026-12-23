"""RUANG GENESIS — tinjauan gerak (QC) untuk proyek yang sudah dirender (draft/final).

  python3 .claude/skills/ruang-genesis/scripts/motion_review.py <id-proyek> [<id-proyek> ...]

Menyimulasikan pose tiap pemeran lewat jalur yang SAMA dengan renderer (render_video._cast_setup + animate.pose_at,
termasuk waktu kata, pendengar, pasangan interaksi, at_word, t_offset) lalu melaporkan:
  BERULANG          : siklus gerak tangan berpola (puncak autokorelasi) pada aksi yang bukan kegiatan berulang alami
  GERAK-TANPA-ALASAN: tokoh diam/pendengar (bukan pembicara) yang tangannya banyak bergerak
  IDENTIK           : dua pemeran dengan aksi sama bergerak serempak persis (r > 0,97) — terlihat seperti robot
Tidak mengubah apa pun. Kode keluar 1 bila ada temuan."""
import json
import sys
from pathlib import Path
import numpy as np, yaml
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import REPO_ROOT  # noqa: E402
import render_video as RV
from animate import pose_at
from motion_library import ALIASES
FPS = 15
IDLE_LIKE = {"idle", "diam", "still", "nod", "listen_to", "listen_whisper", "berdiri", "menunduk", "talk", "talk_to"}

def sig(ps):
    a = np.array([[p.hand_R[0], p.hand_R[1], p.hand_L[0], p.hand_L[1], p.head_tilt, p.lean, p.root_dx] for p in ps])
    return a

def periodic(x, dur):
    """skor pengulangan: autokorelasi maksimum pada jeda 0.4s..dur/3 (>=3 siklus) dari sinyal tangan."""
    best, lag_s = 0.0, 0
    for k in range(x.shape[1] - 2):                                 # tangan saja (kepala/badan napas wajar periodik)
        if k > 3:
            break
        v = x[:, k] - x[:, k].mean()
        if v.std() < 0.6:                                           # gerak tangan sangat kecil: bukan masalah
            continue
        ac = np.correlate(v, v, "full")[len(v) - 1:] / (v.var() * len(v))
        lo, hi = int(0.4 * FPS), int(dur * FPS / 3)
        for i in range(max(lo, 1), min(hi, len(ac) - 1)):       # hanya PUNCAK sejati (siklus), bukan sinyal lambat
            if ac[i] > ac[i - 1] and ac[i] >= ac[i + 1] and ac[i] > best and ac[:i].min() < 0.2:
                best, lag_s = float(ac[i]), i / FPS
    return best, lag_s

def audit(pid):
    pdir = REPO_ROOT / "projects" / pid
    proj = yaml.safe_load(open(pdir / "project.yaml"))
    tl = json.load(open(pdir / "build/timeline.json"))
    plan = RV.apply_motion_defaults(RV.build_plan(proj, tl, np.zeros(1), proj["project"].get("format", "vertical"), True), proj)
    rows, prev_end = [], {}
    for sh in plan["shots"]:
        _p, _f, stages, meta, _a = RV._plate(sh["env"], plan["fmt"], sh["shot"], True, RV.variant_of(sh))
        dur = max(0.5, sh["end"] - sh["start"])
        setup = RV._cast_setup(sh, plan, stages)
        sigs = []
        for c, prm in setup:
            ts = np.arange(0, dur, 1 / FPS)
            ps = [pose_at(c.get("action", "idle"), float(t) + float(c.get("t_offset", 0)), dur, dict(prm)) for t in ts]
            x = sig(ps)
            hand = float(np.mean(np.abs(np.diff(x[:, :4], axis=0)).sum(1))) * FPS        # satuan rig/dtk
            head = float(np.mean(np.abs(np.diff(x[:, 4]))) * FPS)
            per, lag = periodic(x, dur)
            act = ALIASES.get(c.get("action", "idle"), c.get("action", "idle"))
            rows.append(dict(shot=sh["id"], char=c["char"], act=act, speak=bool(c.get("speaking")), dur=round(dur, 1),
                             hand=round(hand, 1), head=round(head, 1), periodic=round(per, 2), lag=round(lag, 2),
                             formation="t_offset" in c and "partner" not in c and c not in sh.get("cast", [])))
            sigs.append((c["char"], act, x))
        for i in range(len(sigs)):                                         # pola identik antar pemeran
            for j in range(i + 1, len(sigs)):
                a, b = sigs[i][2][:, :5], sigs[j][2][:, :5]
                if sigs[i][1] == sigs[j][1] and a.std() > 0.3 and b.std() > 0.3:
                    r = np.corrcoef(a.ravel() - a.mean(0).repeat(1), b.ravel() - b.mean(0).repeat(1))[0, 1] if False else \
                        np.mean([np.corrcoef(a[:, k], b[:, k])[0, 1] for k in range(5) if a[:, k].std() > 0.3 and b[:, k].std() > 0.3] or [0])
                    if r > 0.97:
                        rows.append(dict(shot=sh["id"], char=f"{sigs[i][0]}~{sigs[j][0]}", act=sigs[i][1], identik=round(float(r), 3)))
    return rows

if __name__ == "__main__":
    flags = []
    for pid in sys.argv[1:]:
        for r in audit(pid):
            tag = []
            if "identik" in r:
                tag.append(f"IDENTIK r={r['identik']}")
            else:
                if r["periodic"] > 0.75 and r["act"] not in ("walk", "run", "march", "hammer", "sweep", "cook", "type", "laptop", "clap", "dig", "fish", "protest", "lift_heavy", "carry_box"):
                    tag.append(f"BERULANG ac={r['periodic']} per {r['lag']}s")
                if not r["speak"] and r["act"] in IDLE_LIKE and r["hand"] > 25:
                    tag.append(f"GERAK-TANPA-ALASAN hand={r['hand']}")
            print(f"{pid:15s} {r['shot']:4s} {r['char']:30s} {r['act']:14s} " +
                  ("" if "identik" in r else f"bicara={int(r['speak'])} tangan={r['hand']:6.1f} kepala={r['head']:5.1f} ac={r['periodic']:.2f}") +
                  ("   <== " + "; ".join(tag) if tag else ""))
            if tag:
                flags.append((pid, r["shot"], r["char"], tag))
    print("\nTEMUAN:", len(flags))
    sys.exit(1 if flags else 0)
