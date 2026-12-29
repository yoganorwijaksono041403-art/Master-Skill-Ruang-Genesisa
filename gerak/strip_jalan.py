import sys; sys.path.insert(0, '/tmp/claude-0/s/549635331046/scratchpad/RUANG-GENESIS/.claude/skills/ruang-genesis/scripts')
from PIL import Image, ImageDraw
import animate as A
from character import draw_character, resolve
ch = resolve("rg_riki"); ppu = 3.2
ts = [1.5 + i * 0.1 for i in range(16)]
W, H = 16 * 150, 560
S = Image.new("RGB", (W, H), (34, 34, 40)); d = ImageDraw.Draw(S)
for i, t in enumerate(ts):
    p = A.act_walk(t, 4.0, {"direction": 1, "stop_at": 2.0})
    sk = A.skeleton(p)
    pd = A._shift_walk(p, p.root_dx)          # sama seperti film.py: gambar di titik nol, geser sprite di komposit
    im, (hx, hy) = draw_character(pd, ch, px_per_unit=ppu, ss=1)
    # posisi dunia: x0 kolom + (root_dx - root_dx awal) dalam satuan rig -> semua kolom berbagi koordinat dunia
    cx = i * 150 + 75; base_y = 470
    ox = cx - (p.root_dx - A.act_walk(ts[0], 4, {"direction": 1, "stop_at": 2.0}).root_dx) * 0  # tiap kolom terpusat pada pinggul
    hip_y = 300; S.paste(im, (int(cx - hx), int(hip_y - hy)), im)
    for s_, col in (("L", (90, 200, 255)), ("R", (255, 170, 80))):
        fx, fy = sk["leg" + s_][2]
        if fy >= A.GROUND - .15:
            X = cx + (fx - p.root_dx) * ppu; Y = hip_y + (fy - p.root_dy) * ppu
            d.line([(X, Y + 4), (X, Y + 26)], fill=col, width=2)
    d.text((cx - 22, 12), f"{t:.1f}s", fill=(230, 230, 230))
S.save("/tmp/claude-0/s/549635331046/scratchpad/RUANG-GENESIS/film/desain-tokoh/strip_jalan_berhenti.png")
# bukti angka: posisi dunia telapak menapak per frame
for t in ts:
    p = A.act_walk(t, 4.0, {"direction": 1, "stop_at": 2.0}); sk = A.skeleton(p)
    print(f"{t:.1f}", *[f"{s}:{sk['leg'+s][2][0]:7.2f}{'*' if sk['leg'+s][2][1] >= A.GROUND - .15 else ' '}" for s in "LR"])
