"""Galeri semua gerak karakter per kategori (4x3 per halaman, 3,5 dtk/halaman; interaksi digambar berpasangan).
Pakai: python action_gallery.py renders/galeri_gerak_karakter.mp4"""
import os
import subprocess
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw  # noqa: E402

from animate import FOOT_Y, pose_at  # noqa: E402
from character import draw_character  # noqa: E402
from common import font  # noqa: E402
from motion_library import ALIASES, CATEGORIES, INTERACTIONS  # noqa: E402

BASE = ["idle", "talk", "walk", "run", "jump", "point", "think", "shocked", "puppeteer", "wave", "look_around", "nod",
        "bow", "slash", "punch", "throw", "shoot", "dodge", "fall", "rise", "power", "turn", "sit_down", "stand_up",
        "kneel_down", "clap", "shrug", "facepalm", "shake_head", "celebrate", "drink", "cry", "walk_in", "walk_out", "pace",
        "tangan_saku", "menyilang", "berpikir", "presentasi", "membaca", "menulis", "laptop", "telepon", "memegang_raja",
        "megafon", "panik", "dalang", "duduk", "duduk_santai", "berlutut", "bersila", "putus_asa"]
INDO = {v: k for k, v in ALIASES.items()}
ITEMS = [("dasar", a) for a in BASE] + [(cat, a) for cat, acts in CATEGORIES.items() for a in acts]
PER, SEC, FPS = 12, 3.5, 30
W, H = 1080, 1920
PAGES = [ITEMS[i:i + PER] for i in range(0, len(ITEMS), PER)]
CW, CH = W // 3, (H - 160) // 4
PPU = 3.0


def frame(fi):
    pg, t = divmod(fi, int(SEC * FPS))
    t /= FPS
    img = Image.new("RGB", (W, H), (22, 20, 24))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 60), f"RUANG GENESIS — GALERI GERAK ({pg + 1}/{len(PAGES)})", font=font("title", 40),
           fill=(212, 167, 60), anchor="mm")
    for i, (cat, a) in enumerate(PAGES[pg]):
        cx, cy = (i % 3) * CW + CW / 2, 160 + (i // 3) * CH
        foot_y = cy + CH - 78
        if a in INTERACTIONS:
            gap = 34.0
            for k, (ch_id, sx) in enumerate((("rg-main", -1), ("analis", 1))):
                act = a
                if a in ("give_item", "receive_item"):
                    act = "give_item" if k == 0 else "receive_item"
                if a in ("push", "pushed"):
                    act = "push" if k == 0 else "pushed"
                if a in ("whisper", "listen_whisper"):
                    act = "whisper" if k == 0 else "listen_whisper"
                p = pose_at(act, t, SEC, {"partner_dx": -sx * gap, "seed": i + k})
                ch, (ax, ay) = draw_character(p, ch_id, PPU, ss=1, glow=False, quality="draft")
                x = cx + sx * gap / 2 * PPU
                img.paste(ch, (int(x - ax), int(foot_y - FOOT_Y * PPU - ay)), ch)
        else:
            prm = {"direction": 1, "seed": i, "in_place": a in ("walk", "run", "stroll", "jog", "sneak", "tiptoe",
                                                                  "limp", "march", "stomp", "walk_tired", "walk_happy")}
            p = pose_at(a, t, SEC, prm)
            ch, (ax, ay) = draw_character(p, "rg-main", PPU, ss=1, glow=False, quality="draft")
            img.paste(ch, (int(cx - ax), int(foot_y - FOOT_Y * PPU - ay)), ch)
        label = a + (f" / {INDO[a]}" if a in INDO else "")
        d.text((cx, cy + CH - 46), label, font=font("subtitle", 24 if len(label) < 26 else 19), fill=(240, 236, 226),
               anchor="mm")
        d.text((cx, cy + CH - 20), cat, font=font("body", 18), fill=(212, 167, 60), anchor="mm")
    return img.tobytes()


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Video galeri semua aksi/gerak karakter (pratinjau pustaka gerak).")
    ap.add_argument("out", help="file .mp4 keluaran, mis. renders/galeri_gerak.mp4")
    a = ap.parse_args()
    n = len(PAGES) * int(SEC * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame, range(n), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    print(len(ITEMS), "gerak,", len(PAGES), "halaman,", n / FPS, "dtk")
