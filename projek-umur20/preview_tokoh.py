"""python preview_tokoh.py lembar | baris [detik] | video"""
import sys, math, subprocess
from dataclasses import replace
import film as F, numpy as np, cv2
from film import P
from PIL import Image, ImageDraw
import character as CH
from character import draw_character, foot_y
from animate import Pose, pose_at
from common import font
import gerak as GR
from akting import tokoh, SAKU, REHAT, U_M
O = P / "preview_tokoh"; O.mkdir(exist_ok=True); J = CH.JARI
INFO = [("fg_genesis", "GENESIS", "Desain asli, tidak diubah", "Tenang, tajam, sedikit bicara", ["#101014", "#f1efea", "#c9ced8"]),
 ("sb_dimas", "DIMAS", "Comma hair, kaos toska, kacamata kotak", "Kalem, kerja dengan sistem komputer", ["#1f8a80", "#26282e", "#c8ccd4"]),
 ("sb_raka", "RAKA", "Messy hair, hoodie oranye", "Paling semangat, usaha makanan", ["#c4591a", "#f1e6d4", "#232327"]),
 ("sb_riki", "RIKI", "Textured quiff, kaos putih premium, jam", "Sahabat yang gelisah dan ekspresif", ["#ece9e1", "#2c333f", "#c9ccd4"]),
 ("sb_andre", "ANDRE", "Undercut, jaket denim hitam, kalung perak", "Gemar pamer", ["#2b2c31", "#efece4", "#c9ced8"]),
 ("sb_risky", "RISKY", "Slick back, kemeja hitam, jam emas", "Jual beli mobil, tukang celetuk", ["#1c1a19", "#2f3036", "#dcb45a"]),
 ("sb_temana", "TEMAN A", "Two block, hoodie hitam, beanie rajut", "Teman tongkrongan", ["#232428", "#b9bcc4", "#2a303c"]),
 ("sb_temanb", "TEMAN B", "Curtain, kaos hitam, kacamata bulat", "Teman tongkrongan", ["#1d1d20", "#59636f", "#c8ccd4"]),
 ("sb_barista", "BARISTA", "Comma hair hitam, kemeja hitam, celemek kulit", "Pegawai kafe, ramah dan cekatan", ["#1e1c1b", "#7a5432", "#1b1a19"]),
 ("sb_mentor", "MENTOR", "Slick back abu-abu, kacamata bulat emas, kemeja wol", "Senior yang membimbing Riki", ["#343a43", "#a9a8a6", "#d0a850"]),
 ("sb_relasi", "RELASI", "Undercut cokelat, kemeja satin biru tua", "Pebisnis muda, kenalan baru Riki", ["#22304a", "#c4b79c", "#6e4a30"])]
EX = [("tenang", "TENANG"), ("senang", "SENANG"), ("tertawa", "TERTAWA"), ("terkejut", "TERKEJUT"), ("berpikir", "BERPIKIR"), ("sedih", "SEDIH")]
for v_ in CH.EXPRESSIONS.values():
    if isinstance(v_, dict) and "extras" in v_: v_["extras"] = [x for x in v_["extras"] if x == "tears"]
def tempel(im, pose, ch, ppu, x, y, crop=None):
    a, (ax, ay) = draw_character(pose, ch, ppu, ss=2); a = a.crop(a.getbbox() if not crop else crop(ax, ay)); 
    if crop: im.alpha_composite(a, (int(x), int(y))); return
    a, (ax, ay) = draw_character(pose, ch, ppu, ss=2); bb = a.getbbox(); a = a.crop(bb); im.alpha_composite(a, (max(0, int(x - ax + bb[0])), max(0, int(y - ay - foot_y(ch) * ppu + bb[1]))))
def lembar(bag=0, dari=1):
    for ch, n, g, r, pal in INFO[bag::dari]:
        W, H = 2400, 1350; Y, X = np.mgrid[0:H, 0:W]; k = np.exp(-(((X - W * .36) / 1050) ** 2 + ((Y - H * .55) / 720) ** 2))[..., None]; bg = np.array([22, 19, 18]) + k * np.array([84, 70, 60]); im = Image.fromarray(np.dstack([np.clip(bg, 0, 255), np.full((H, W), 255)]).astype("uint8"), "RGBA"); d = ImageDraw.Draw(im); gd = (200, 180, 130)
        d.text((80, 48), n, font=font("title", 78), fill=(228, 188, 98)); d.text((82, 150), g, font=font("body", 34), fill=(236, 232, 222)); d.text((82, 198), r, font=font("body", 28), fill=(178, 170, 156))
        for i, c in enumerate(pal): d.rounded_rectangle((84 + i * 74, 250, 146 + i * 74, 278), 8, fill=c, outline=(120, 104, 74), width=2)
        ex0 = "tajam" if ch == "fg_genesis" else "tenang"
        import gerak as GR; aks = GR.pose_adegan(ch, dict(sb_dimas=1.5, sb_raka=2.35, sb_riki=1.9, sb_andre=2.0, sb_risky=1.0, sb_temana=2.6, sb_temanb=1.6).get(ch, 2.2)) if ch in GR.MAIN else tokoh(2.0, **GR.SIKAP[ch])
        for i, (p, lb) in enumerate(((tokoh(1.9, view="front", berat=(.35,), ekspresi=((0, ex0),)), "DEPAN"), (tokoh(1.9, berat=(-.5,), toleh=(24,), ekspresi=((0, ex0),)), "TIGA PEREMPAT"), (Pose(view="side", expression=ex0), "SAMPING"), (Pose(view="back"), "BELAKANG"))):
            x = 220 + i * 325; e = Image.new("RGBA", im.size); ImageDraw.Draw(e).ellipse((x - 120, 1216, x + 120, 1256), fill=(0, 0, 0, 130)); from PIL import ImageFilter; im.alpha_composite(e.filter(ImageFilter.GaussianBlur(14))); tempel(im, p, ch, 9.4, x, 1235); d.text((x, 1290), lb, font=font("body", 26), fill=gd, anchor="mm")
        for i, (e, lb) in enumerate(EX):
            q = 9.4; x, y = 1470 + (i % 2) * 300, 34 + (i // 2) * 420; tempel(im, Pose(view="three_quarter" if i % 2 else "front", expression=e, head_yaw=24.0 if i % 2 else 0.0), ch, q, x, y, lambda ax, ay: (int(ax - 146), int(ay - q * 62), int(ax + 146), int(ay - q * 25))); d.text((x + 146, y + 366), lb, font=font("body", 24), fill=gd, anchor="mm")
        tempel(im, aks, ch, 8.6, 2210, 1235); d.text((2210, 1290), "GAYA KHAS", font=font("body", 26), fill=gd, anchor="mm")
        im.convert("RGB").save(O / f"lembar_{ch[3:]}.png"); print(ch, flush=True)
L = dict(key=(1.05, .88, .72), amb=(.36, .33, .33), rim=(1.45, 1.02, .60), dir=(-.35, .55, .7), refl=.22)
BR = [('sb_temana', -3.05, 1.5, 1, 'b'), ('sb_barista', -1.66, 1.5, 1, 'b'), ('sb_mentor', -0.25, 1.5, 1, 'b'), ('sb_relasi', 1.16, 1.5, -1, 'b'), ('sb_temanb', 2.55, 1.5, -1, 'b'), ('sb_andre', -2.53, -0.75, 1, 'tenang'), ('sb_raka', -1.63, -0.75, 1, 'senang'), ('sb_riki', -0.72, -0.75, 1, 'b'), ('fg_genesis', 0.22, -0.87, 1, 'g'), ('sb_risky', 1.13, -0.75, -1, 'tenang'), ('sb_dimas', 2.03, -0.75, -1, 'b')]
CH.EXPRESSIONS["b"] = CH.X(CH.E(-.2, 2.7, .05), mouth="smile"); CH.EXPRESSIONS["g"] = CH.X(CH.E(1.2, 2.2, .15))
def pose_(T, i, f, ch, tangan=None): return lambda p, t: tokoh(T, **GR.SIKAP[ch])
def rias(im, W, H, ev=1.0):
    im = np.clip(im, 0, 1) ** 1.22 * ev; im = np.clip(im - .015, 0, 1); im = np.where(im > .8, .8 + .2 * np.tanh((im - .8) / .2), im); Y, X = np.mgrid[0:H, 0:W]; return np.clip(im * (1 - .34 * (((X / W - .5) * 1.5) ** 2 + ((Y / H - .5) * 1.3) ** 2))[..., None] * 1.06, 0, 1)
def baris(T=1.66):
    F.W, F.H = 1920, 1080; pl = F.plate("barisan"); cam = F.Cam(pl[2], zoom=.955, sy=-.012); im, inv = F.warp(pl, cam); im = im.copy()
    for i, (ch, x, y, f, ex) in enumerate(sorted(BR, key=lambda q: -q[2])): F.actor(im, inv, pl, cam, dict(ch=ch, pos=(x, y), act="diam", t0=-3, seed=i + 3, ex=ex, prm=dict(energy=0, direction=f), post=pose_(T, i, f, ch), dim=.86 if y > 0 else 1.0), T, 9, L, .7)
    return Image.fromarray((rias(im, 1920, 1080) * 255).astype("uint8"))
DUR = GR.D_; LAST = 4.5; UT = [q for q in INFO if q[0] in GR.MAIN]
def vid(fi):
    T = fi / 30; k = min(len(UT), int(T / DUR + 1e-6)); W, H = F.W, F.H = 1080, 1920
    if k == len(UT):          # penutup: semua tokoh
        t = T - k * DUR; b = baris(t); s = 1.08 + .03 * t / LAST; u = min(1, t / .5); im = Image.new("RGB", (W, H), (14, 12, 11)); z = b.resize((int(1920 * .5625 * s), int(1080 * .5625 * s)), Image.LANCZOS); im.paste(z, ((W - z.width) // 2, (H - z.height) // 2)); d = ImageDraw.Draw(im); d.text((W / 2, 470), "RUANG GENESIS", font=font("title", 78), fill=(228, 188, 98), anchor="mm"); d.text((W / 2, 1450), "Sebelas tokoh, sebelas pribadi", font=font("body", 42), fill=(236, 232, 222), anchor="mm"); return np.asarray(im)
    ch, n, g, r, pal = UT[k]; t = T - k * DUR; e = F.ez(t / DUR) * .4 + t / DUR * .6; pl = F.plate("panggung"); cam = F.Cam(pl[2], zoom=1.22 + .035 * e, sy=-.15); im, inv = F.warp(pl, cam); im = im.copy(); X = GR.adegan(ch)['langkah'].x(t) / U_M if 'langkah' in GR.adegan(ch) else 0.0
    F.actor(im, inv, pl, cam, dict(ch=ch, pos=(.58 + X, -1.75), act='diam', t0=-3, seed=k + 3, prm=dict(energy=0), post=lambda p, tt: GR.pose_adegan(ch, t)), t, 4, L, .7)
    im = Image.fromarray((rias(im, W, H) * 255).astype("uint8")); d = ImageDraw.Draw(im); a = int(255 * min(1, t / .25)); w_ = font("title", 92 if len(n) < 10 else 74); y = 1610
    ov = Image.new("RGBA", (W, H)); o = ImageDraw.Draw(ov); [o.line([(0, yy), (W, yy)], fill=(8, 6, 5, int(190 * min(1, (yy - 1500) / 150)))) for yy in range(1500, H)]; o.text((70, y), n, font=w_, fill=(228, 188, 98, a)); o.line((74, y + 118, 74 + int(300 * min(1, t / .5)), y + 118), fill=(200, 160, 80, 255), width=4)
    ws = g.split(", "); ln = [", ".join(ws[:2]), ", ".join(ws[2:])]; [o.text((72, y + 140 + 52 * j), x, font=font("body", 38), fill=(238, 234, 226, a)) for j, x in enumerate(ln) if x]; im = im.convert("RGBA"); im.alpha_composite(ov); return np.asarray(im.convert("RGB"))
def fb(fi):
    import gc, ctypes; b = vid(fi).tobytes(); gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0); return b
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "lembar": lembar(int(sys.argv[2]), int(sys.argv[3]))
    if m == "baris": baris().save(O / "barisan.png")
    if m == "satu": [Image.fromarray(vid(int(float(a) * 30))).save(P / f"build/s{k}.png") for k, a in enumerate(sys.argv[2:])]
    if m == "cek": Image.fromarray(np.hstack([cv2.resize(vid(int((k + .5) * DUR * 30)), (270, 480)) for k in range(len(UT))])).save(P / "build/c.jpg")
    if m == "video":
        from concurrent.futures import ProcessPoolExecutor as PX
        N = int(round((len(UT) * DUR + LAST) * 30)); ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", str(P / "build/prev.mp4")], stdin=subprocess.PIPE)
        from multiprocessing import Pool
        with Pool(3, maxtasksperchild=8) as p: [ff.stdin.write(f) for f in p.imap(fb, range(N), 6)]
        ff.stdin.close(); ff.wait()
