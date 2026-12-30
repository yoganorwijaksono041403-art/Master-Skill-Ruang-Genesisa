"""banding.py v1.mp4 t1,t2,... out.jpg : frame v1 vs v2 (ep1.py hasil revisi) pada timecode sama"""
import sys, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw
import ep1 as E
def one(t):
    E._i(False); return E.frame(int(round(t * 30)))
if __name__ == "__main__":
    v, ts, out = sys.argv[1], [float(x) for x in sys.argv[2].split(",")], sys.argv[3]
    with Pool(3) as p: news = p.map(one, ts, 1)
    S = Image.new("RGB", (len(ts) * 2 * 272, 520), (20, 20, 20)); d = ImageDraw.Draw(S)
    for k, (t, nw) in enumerate(zip(ts, news)):
        f = f"/tmp/claude-0/s/549635331046/scratchpad/_b{k}.png"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", f], check=True)
        a = Image.open(f).resize((270, 480)); b = nw.resize((270, 480)); x = k * 544
        S.paste(a, (x, 30)); S.paste(b, (x + 272, 30)); d.text((x + 4, 6), f"v1 {t:.2f}s", fill=(255, 140, 120)); d.text((x + 276, 6), f"v2 {t:.2f}s", fill=(140, 255, 140))
    S.save(out, quality=90); print(out)
