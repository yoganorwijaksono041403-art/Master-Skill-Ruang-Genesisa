"""Preview karakter: python preview_karakter.py lembar | jajar | gaya | video a b"""
import sys, os, subprocess
from dataclasses import replace
from pathlib import Path
import film as F, numpy as np, cv2
from PIL import Image, ImageDraw
from character import draw_character, foot_y
from animate import Pose, pose_at
from common import font
P = Path(__file__).resolve().parent; O = P / "hasil"; O.mkdir(exist_ok=True)
INFO = {"sb_raka": ("RAKA", "Topi hitam dibalik · messy hair · jaket denim hitam · kaos putih", "Paling semangat, usaha makanan"), "sb_risky": ("RISKY", "Slick back · kemeja hitam digulung · jam & kalung", "Jual beli mobil, tukang celetuk"),
        "sb_dimas": ("DIMAS", "Comma hair · kacamata kotak · hoodie hitam, tali toska", "Kalem, kerja dengan sistem komputer"), "sb_riki": ("RIKI", "Two block · kaos putih premium · kalung & anting", "Cadangan · film sebelumnya"),
        "sb_andre": ("ANDRE", "Undercut · kaos hitam · kacamata & kalung emas", "Cadangan · film sebelumnya"), "sb_barista": ("BARISTA", "Textured quiff · kemeja hitam · celemek kulit", "Pegawai kafe")}
EX = ["tenang", "senang", "tertawa", "terkejut", "berpikir", "sedih"]


def tempel(im, pose, ch, ppu, x, y):
    a, (ax, ay) = draw_character(pose, ch, ppu, ss=2); im.alpha_composite(a, (int(x - ax), int(y - ay - foot_y(ch) * ppu))) if x - ax >= 0 and y - ay - foot_y(ch) * ppu >= 0 else im.paste(a, (int(x - ax), int(y - ay - foot_y(ch) * ppu)), a)


def lembar():
    for ch, (n, g, r) in INFO.items():
        W, H = 2400, 1350; Y, X = np.mgrid[0:H, 0:W]; k = np.exp(-(((X - W * .42) / 1100) ** 2 + ((Y - H * .5) / 700) ** 2))[..., None]; bg = np.array([20, 17, 16]) + k * np.array([66, 54, 46]); im = Image.fromarray(np.dstack([bg, np.full((H, W), 255)]).astype("uint8"), "RGBA"); d = ImageDraw.Draw(im)
        d.text((80, 56), n, font=font("title", 78), fill=(228, 188, 98)); d.text((82, 158), g, font=font("body", 34), fill=(236, 232, 222)); d.text((82, 206), r, font=font("body", 28), fill=(170, 162, 150))
        for i, (v, lb) in enumerate((("front", "DEPAN"), ("three_quarter", "TIGA PEREMPAT"), ("side", "SAMPING"), ("back", "BELAKANG"))): x = 230 + i * 330; tempel(im, Pose(view=v, expression="tenang"), ch, 9.6, x, 1235); d.text((x, 1290), lb, font=font("body", 26), fill=(200, 180, 130), anchor="mm")
        for i, e in enumerate(EX):      # ekspresi: kepala diperbesar
            a, (ax, ay) = draw_character(Pose(view="three_quarter" if i % 2 else "front", expression=e), ch, 10.5, ss=2); c = a.crop((int(ax - 165), int(ay - 10.5 * 59), int(ax + 165), int(ay - 10.5 * 26))); x, y = 1440 + (i % 3) * 310, 40 + (i // 3) * 390; im.alpha_composite(c, (x - 20, y)); d.text((x + 145, y + 365), e.upper(), font=font("body", 24), fill=(200, 180, 130), anchor="mm")
        p = pose_at("duduk", 3, 6, dict(expression="senang", view="three_quarter", energy=0)) if "duduk" in F.pose_at.__globals__["ACTIONS"] else Pose()
        tempel(im, p, ch, 5.7, 1745, 1250); d.text((1745, 1290), "DUDUK", font=font("body", 26), fill=(200, 180, 130), anchor="mm")
        if ch == "sb_raka":          # rambut messy tanpa topi
            import copy
            from character import resolve
            c2 = copy.deepcopy(resolve(ch)); c2["outfit"]["gaya"].pop("topi"); a, (ax, ay) = draw_character(Pose(view="three_quarter", expression="senang"), c2, 10.5, ss=2); c = a.crop((int(ax - 165), int(ay - 10.5 * 61), int(ax + 165), int(ay - 10.5 * 26))); im.alpha_composite(c, (2030, 860)); d.text((2195, 1290), "TANPA TOPI: MESSY HAIR", font=font("body", 26), fill=(200, 180, 130), anchor="mm")
        im.convert("RGB").save(O / f"lembar_{ch[3:]}.png"); print(ch, flush=True)


F.W, F.H = 1920, 1080
BARIS = [("sb_barista", 1.95, -2.0, 1, "senang"), ("sb_andre", .52, -6.35, 1, "tenang"), ("sb_raka", 1.36, -7.0, 1, "senang"), ("fg_genesis", 2.62, -7.35, 1, "tenang"), ("sb_risky", 3.55, -7.0, -1, "tenang"), ("sb_dimas", 4.40, -6.9, -1, "senang"), ("sb_riki", 5.2, -6.35, -1, "senang")]
L = dict(key=(1.12, .98, .84), amb=(.44, .42, .44), rim=(1.4, 1.02, .62), dir=(-.35, .55, .7))


def jajar(T, dur=9.0):
    pl = F.plate("jajar"); e = F.ez(T / dur); cam = F.Cam(pl[2], tx=-.10 + .20 * e, tz=.05 + .22 * e, zoom=1.0 + .05 * e, sy=-.018); im, inv = F.warp(pl, cam); im = im.copy()
    for i, (ch, x, y, f, ex) in enumerate(sorted(BARIS, key=lambda q: -q[2])):
        def post(p, t, i=i, f=f, ch=ch):
            b = (t + i * 1.37) % (3.1 + i * .23); eo = abs(b - .09) / .09 if b < .18 else 1; br = .5 * np.sin(t * 1.5 + i); view = "front" if ch == "fg_genesis" else "three_quarter"
            hs = dict(hand_L=(-7.5, -1), hand_R=(7.5, -1)) if ch in ("fg_genesis", "sb_risky") else {}
            return replace(p, view=view, facing=f, eye_open=max(.06, eo), shrug_L=br * .5, shrug_R=br * .5, prop_R=None, prop_L=None, leg_L=Pose().leg_L, leg_R=Pose().leg_R, foot_L=None, foot_R=None, root_dy=0, root_dx=0, **hs)
        F.actor(im, inv, pl, cam, dict(ch=ch, pos=(x, y), z=-.07, act="diam", t0=-3, seed=i + 3, ex=ex, prm=dict(energy=0, direction=f), post=post), T, dur, L, .75)
    im = np.clip(im, 0, 1); im = np.clip(im * 1.04 + (im - .5) * .08 * (im < .9), 0, 1); Y, X = np.mgrid[0:F.H, 0:F.W]; im *= (1 - .32 * (((X / F.W - .5) * 1.5) ** 2 + ((Y / F.H - .5) * 1.2) ** 2))[..., None]
    return (np.clip(im, 0, 1) * 255).astype("uint8")


def gaya():
    """frame gaya Scene 3: Genesis memandang gaun (plate vertikal)"""
    F.W, F.H = 1080, 1920; pl = F.plate("toko"); cam = F.Cam(pl[2], zoom=.90); im, inv = F.warp(pl, cam); im = im.copy()
    def post(p, t): return replace(p, view="back", prop_R=None, prop_L=None, leg_L=Pose().leg_L, leg_R=Pose().leg_R, foot_L=None, foot_R=None, root_dy=0, root_dx=0, hand_R=(7.5, -1), hand_L=(-10, 1), head_tilt=0)
    F.actor(im, inv, pl, cam, dict(ch="fg_genesis", pos=(5.22, -2.75), z=-.07, act="diam", t0=-3, seed=3, ex="tenang", prm=dict(energy=0), post=post), 0, 4, dict(key=(.75, .64, .52), amb=(.34, .31, .30), rim=(2.0, 1.45, .85), dir=(.2, .6, -.5), back=True), .7)
    Image.fromarray((np.clip(im, 0, 1) * 255).astype("uint8")).save(O / "gaya_scene3.png")


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "gaya": gaya()
    if m == "lembar": lembar()
    elif m == "jajar": Image.fromarray(jajar(float(sys.argv[2]) if len(sys.argv) > 2 else 4.5)).save(O / "barisan.png")
    elif m == "video":
        a, b = int(sys.argv[2]), int(sys.argv[3]); fd = O / "frame"; fd.mkdir(exist_ok=True)
        for k in range(a, b): f = fd / f"{k:04d}.jpg"; f.exists() or Image.fromarray(jajar(k / 30)).save(f, quality=95)
