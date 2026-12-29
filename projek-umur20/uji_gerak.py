import sys; sys.path.insert(0, "/home/user/RG/.claude/skills/ruang-genesis/scripts")
import film as F, numpy as np, math
from PIL import Image, ImageDraw
import character as CH; from character import draw_character
import gerak as G, animate as A
CH.EXPRESSIONS["b"] = CH.X(CH.E(-.2, 2.7, .05), mouth="smile"); CH.EXPRESSIONS["g"] = CH.X(CH.E(1.2, 2.2, .15))
def ukur():
    for ch in G.MAIN:
        T = np.arange(0, G.D_, 1 / 30); S = [A.skeleton(G.pose_adegan(ch, t)) for t in T]; X = np.array([G.adegan(ch)["langkah"].x(t) if "langkah" in G.adegan(ch) else 0 for t in T]); r = []
        for a in ("armL", "armR"):
            e = np.array([s[a][1] for s in S]) - np.array([s[a][0] for s in S]); h = np.array([s[a][2] for s in S]) - np.array([s[a][0] for s in S]); r += [np.abs(np.diff(e, axis=0)).max(), np.linalg.norm(np.diff(h, 2, axis=0), axis=1).max()]
        sl = 0
        for k in ("legL", "legR"):
            q = np.array([s[k][2] for s in S]); q[:, 0] += X; dn = q[:, 1] > q[:, 1].max() - .08; d = np.abs(np.diff(q[:, 0])); sl = max(sl, d[dn[1:] & dn[:-1]].max(initial=0))
        hd = np.array([s["head"] for s in S]); print(f"{ch:11s} siku maks/frame {max(r[0], r[2]):.2f}  hentakan tangan {max(r[1], r[3]):.2f}  kaki meluncur {sl:.3f}  kepala {np.linalg.norm(np.diff(hd, axis=0), axis=1).max():.2f}")
def lembar(chs, out, ts, ppu=5.2):
    rows = []
    for ch in chs:
        r = []
        for t in ts:
            im, (ax, ay) = draw_character(G.pose_adegan(ch, t), ch, ppu, ss=2); bg = Image.new("RGBA", (int(52 * ppu), int(96 * ppu)), (96, 84, 76, 255)); dx = (G.adegan(ch)["langkah"].x(t) if "langkah" in G.adegan(ch) else 0) * ppu * .35
            bg.alpha_composite(im.crop((int(ax - 26 * ppu - dx), int(ay - 57 * ppu), int(ax + 26 * ppu - dx), int(ay + 39 * ppu)))); ImageDraw.Draw(bg).text((5, 5), f"{t:.2f}", fill="white"); r.append(np.asarray(bg.convert("RGB")))
        rows.append(np.hstack(r))
    Image.fromarray(np.vstack(rows)).save(out, quality=90)
if __name__ == "__main__":
    ukur(); S = "/tmp/claude-0/s/386443553874/scratchpad/"
    if len(sys.argv) > 1: lembar(sys.argv[2].split(","), S + sys.argv[1], [float(x) for x in sys.argv[3].split(",")])
