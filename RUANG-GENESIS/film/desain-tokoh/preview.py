"""Preview desain tokoh RUANG GENESIS v2 (rambut + busana). Genesis = fg_genesis TANPA perubahan."""
import sys, copy
from pathlib import Path
SK = Path(__file__).resolve().parents[2] / ".claude/skills/ruang-genesis/scripts"; sys.path.insert(0, str(SK))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from character import draw_character, resolve
from animate import Pose
OUT = Path(__file__).parent
def tee(c, chain=False): return {"type": "tee", "color": c, "chain": chain}
CAST = [
 ("GENESIS", "TIDAK DIUBAH - setelan hitam - kalung", resolve("fg_genesis")),
 ("DIMAS", "Comma Hair - kaos toska - kacamata kotak", {"outfit": dict(body="casual", color="#1f7a74", sleeve="#1f7a74", pants="#22252c", shoes="#e9e6df",
     build="atletis", neck=tee("#1f7a74"), eyewear={"type": "glasses"}, hair={"style": "comma", "color": [70, 50, 36], "side": 1}, rim=[70, 150, 150],
     face={"eye": {"w": .92, "h": 1.15, "slant": -.6}})}),
 ("RAKA", "Messy Hair - hoodie oranye - tanpa topi", {"outfit": dict(body="hoodie", color="#d0661e", sleeve="#d0661e", pants="#1c1e24", shoes="#151517",
     build="ramping", hair={"style": "messy", "color": [52, 40, 34]}, rim=[170, 110, 60], face={"eye": {"w": 1.05, "h": .78, "slant": -.9, "oy": .3}})}),
 ("RIKI", "Textured Quiff - kaos putih premium - jam", {"outfit": dict(body="casual", color="#eeece6", sleeve="#eeece6", pants="#2b2f3a", shoes="#d9d4c8",
     build="atletis", neck=tee("#eeece6"), hair={"style": "textured_quiff", "color": [96, 62, 38]}, accessories=["gold_watch"], rim=[150, 140, 120],
     face={"eye": {"w": 1.0, "h": 1.0, "slant": .2}})}),
 ("ANDRE", "Undercut - jaket denim hitam - kalung perak", {"outfit": dict(body="casual", color="#e6e4de", sleeve="#26272c", pants="#15161a", shoes="#f2f0ea",
     build="kekar", jacket="#26272c", stitch=[120, 112, 96], neck=tee("#e6e4de", True), hair={"style": "undercut", "color": [58, 58, 66], "side": -1},
     rim=[110, 110, 125], face={"eye": {"w": 1.1, "h": .85, "slant": .9}})}),
 ("RISKY", "Slick Back - kemeja hitam - jam emas", {"outfit": dict(body="casual", color="#141418", sleeve="#141418", pants="#24242a", shoes="#0e0e10",
     build="atletis", collar=True, neck={"type": "none"}, hair={"style": "slick_back", "color": [62, 46, 36]}, accessories=["gold_watch"], rim=[130, 110, 70],
     face={"eye": {"w": 1.12, "h": .72, "slant": .5}})}),
 ("TEMAN A", "Two Block - hoodie hitam - beanie", {"outfit": dict(body="hoodie", color="#18181c", sleeve="#18181c", pants="#2c2e36", shoes="#ecebe6",
     build="atletis", headwear={"type": "beanie", "color": "#2a2b30"}, hair={"style": "two_block", "color": [60, 44, 34]}, rim=[105, 105, 118],
     face={"eye": {"w": .95, "h": 1.05, "slant": -.2}})}),
 ("TEMAN B", "Curtain - kaos hitam - kacamata bulat", {"outfit": dict(body="casual", color="#16161a", sleeve="#16161a", pants="#5a5f6a", shoes="#151517",
     build="atletis", neck=tee("#16161a", True), eyewear={"type": "round_glasses"}, hair={"style": "curtain", "color": [84, 58, 38]}, rim=[110, 100, 90],
     face={"eye": {"w": .9, "h": 1.2, "slant": -.4}})}),
]
def fig(ch, view, facing=1, ppu=4.2, look=0.0):
    p = Pose(view=view, facing=facing, look=look, hand_L=(-9.5, 2), hand_R=(9.5, 2))
    return draw_character(p, ch, px_per_unit=ppu, ss=2)
def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        try: return ImageFont.truetype(f, sz)
        except Exception: pass
    return ImageFont.load_default()
def sheet():
    cw, W = 300, 300 * len(CAST); H = 1560
    S = Image.new("RGB", (W, H), (22, 22, 26)); d = ImageDraw.Draw(S)
    for gy in range(0, H, 2): pass
    for i, (nm, desc, ch) in enumerate(CAST):
        cx = i * cw + cw // 2
        d.rectangle([i * cw + 6, 6, (i + 1) * cw - 6, H - 6], fill=(30, 30, 35) if i else (38, 33, 24))
        d.text((cx, 40), nm, font=font(30), fill=(235, 200, 120) if not i else (235, 235, 235), anchor="mm")
        words = desc.split(" - "); [d.text((cx, 78 + k * 24), w, font=font(17), fill=(190, 190, 195), anchor="mm") for k, w in enumerate(words)]
        for row, (view, ppu, y0) in enumerate((("front", 4.4, 520), ("three_quarter", 4.4, 960))):
            im, hip = fig(ch, view, 1, ppu)
            S.paste(im, (int(cx - hip[0]), int(y0 - hip[1])), im)
        im, hip = fig(ch, "side", 1, 4.4)
        S.paste(im, (int(cx - hip[0]), int(1420 - hip[1])), im)
    S.save(OUT / "preview_tokoh_badan.png"); print("badan ok")
def heads():
    cw, W = 300, 300 * len(CAST); H = 1050
    S = Image.new("RGB", (W, H), (22, 22, 26)); d = ImageDraw.Draw(S)
    for i, (nm, desc, ch) in enumerate(CAST):
        cx = i * cw + cw // 2
        d.rectangle([i * cw + 6, 6, (i + 1) * cw - 6, H - 6], fill=(30, 30, 35) if i else (38, 33, 24))
        d.text((cx, 36), nm, font=font(28), fill=(235, 200, 120) if not i else (235, 235, 235), anchor="mm")
        for r, (view, look) in enumerate((("front", 0), ("three_quarter", .4), ("side", 0))):
            im, hip = fig(ch, view, 1, 11.0, look)
            bb = im.getbbox(); top = bb[1]
            crop = im.crop((0, top, im.width, top + 330))
            S.paste(crop, (int(cx - hip[0]), 70 + r * 325), crop)
    S.save(OUT / "preview_tokoh_wajah.png"); print("wajah ok")
if __name__ == "__main__":
    sheet(); heads()
