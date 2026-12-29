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
O = P / "preview_tokoh"; O.mkdir(exist_ok=True); J = CH.JARI
INFO = [("fg_genesis", "GENESIS", "Desain asli, tidak diubah", "Setelan hitam, kaus putih, kalung perak. Tenang dan tajam", ["#101014", "#f1efea", "#c9ced8"]),
 ("sb_riki", "RIKI", "Two block, kaos putih premium, kalung dan anting", "Sahabat yang gelisah dan ekspresif", ["#efece4", "#2a2a2c", "#c9ced8"]),
 ("sb_dimas", "DIMAS", "Comma hair, kacamata kotak, hoodie hitam bertali toska", "Kalem, kerja dengan sistem komputer", ["#2a2928", "#2fb3a6", "#8d7f68"]),
 ("sb_raka", "RAKA", "Messy hair, jaket denim hitam, kaos putih", "Paling semangat, usaha makanan", ["#2f2e30", "#efece4", "#e8782a"]),
 ("sb_risky", "RISKY", "Slick back, kemeja hitam digulung, jam dan kalung", "Jual beli mobil, tukang celetuk", ["#1c1a19", "#4a4a50", "#d4b266"]),
 ("sb_andre", "ANDRE", "Undercut, kaos hitam, kacamata dan kalung emas", "Gemar pamer", ["#201e1d", "#5a5f4a", "#e0b850"]),
 ("sb_barista", "BARISTA", "Textured quiff, kemeja hitam, celemek kulit", "Pegawai kafe, ramah dan cekatan", ["#1e1c1b", "#7a5432", "#1b1a19"]),
 ("sb_mentor", "MENTOR", "Slick back abu-abu, kacamata bulat emas, kemeja wol", "Senior yang membimbing Riki", ["#343a43", "#a9a8a6", "#d0a850"]),
 ("sb_relasi", "RELASI", "Textured quiff cokelat, kemeja satin biru tua", "Pebisnis muda, kenalan baru Riki", ["#22304a", "#c4b79c", "#8a5a34"]),
 ("sb_tamu1", "PENGUNJUNG 1", "Messy hair, topi terbalik, hoodie marun", "Desainer lepas", ["#5b2529", "#e9e2d2", "#24262c"]),
 ("sb_tamu2", "PENGUNJUNG 2", "Undercut pirang gelap, kacamata bulat, denim biru", "Mahasiswa", ["#35506f", "#b39263", "#c79a5c"])]
EX = [("tenang", "TENANG"), ("senang", "SENANG"), ("tertawa", "TERTAWA"), ("terkejut", "TERKEJUT"), ("berpikir", "BERPIKIR"), ("sedih", "SEDIH")]
for v_ in CH.EXPRESSIONS.values():
    if isinstance(v_, dict) and "extras" in v_: v_["extras"] = [x for x in v_["extras"] if x == "tears"]
def tempel(im, pose, ch, ppu, x, y, crop=None):
    a, (ax, ay) = draw_character(pose, ch, ppu, ss=2); a = a.crop(a.getbbox() if not crop else crop(ax, ay)); 
    if crop: im.alpha_composite(a, (int(x), int(y))); return
    a, (ax, ay) = draw_character(pose, ch, ppu, ss=2); bb = a.getbbox(); a = a.crop(bb); im.alpha_composite(a, (max(0, int(x - ax + bb[0])), max(0, int(y - ay - foot_y(ch) * ppu + bb[1]))))
def lembar():
    for ch, n, g, r, pal in INFO:
        W, H = 2400, 1350; Y, X = np.mgrid[0:H, 0:W]; k = np.exp(-(((X - W * .36) / 1050) ** 2 + ((Y - H * .55) / 720) ** 2))[..., None]; bg = np.array([22, 19, 18]) + k * np.array([84, 70, 60]); im = Image.fromarray(np.dstack([np.clip(bg, 0, 255), np.full((H, W), 255)]).astype("uint8"), "RGBA"); d = ImageDraw.Draw(im); gd = (200, 180, 130)
        d.text((80, 48), n, font=font("title", 78), fill=(228, 188, 98)); d.text((82, 150), g, font=font("body", 34), fill=(236, 232, 222)); d.text((82, 198), r, font=font("body", 28), fill=(178, 170, 156))
        for i, c in enumerate(pal): d.rounded_rectangle((84 + i * 74, 250, 146 + i * 74, 278), 8, fill=c, outline=(120, 104, 74), width=2)
        ex0 = "tajam" if ch == "fg_genesis" else "tenang"
        for i, (v, lb) in enumerate((("front", "DEPAN"), ("three_quarter", "TIGA PEREMPAT"), ("side", "SAMPING"), ("back", "BELAKANG"))):
            x = 220 + i * 325; e = Image.new("RGBA", im.size); ImageDraw.Draw(e).ellipse((x - 120, 1216, x + 120, 1256), fill=(0, 0, 0, 130)); from PIL import ImageFilter; im.alpha_composite(e.filter(ImageFilter.GaussianBlur(14))); tempel(im, Pose(view=v, expression=ex0, fingers_L=J["gantung"], fingers_R=J["gantung"]), ch, 9.4, x, 1235); d.text((x, 1290), lb, font=font("body", 26), fill=gd, anchor="mm")
        for i, (e, lb) in enumerate(EX):
            q = 10.2; x, y = 1430 + (i % 3) * 312, 34 + (i // 3) * 376; tempel(im, Pose(view="three_quarter" if i % 2 else "front", expression=e), ch, q, x, y, lambda ax, ay: (int(ax - 158), int(ay - q * 60), int(ax + 158), int(ay - q * 27))); d.text((x + 150, y + 356), lb, font=font("body", 24), fill=gd, anchor="mm")
        p = replace(pose_at("duduk", 20, 6, dict(expression="senang" if ch != "fg_genesis" else "tenang", direction=1, energy=0, secondary=False)), hand_L=(5.5, -4.6), hand_R=(16, -17), bend_L=-1, bend_R=-1, arm_over=True, fingers_L=J["pangku"], fingers_R=J["meja"], fx=()); tempel(im, p, ch, 6.0, 1560, 1250); d.text((1580, 1290), "DUDUK", font=font("body", 26), fill=gd, anchor="mm")
        for i, (jn, lb, pr) in enumerate((("buka", "MENJELASKAN", None), ("genggam", "MEMEGANG PONSEL", "phone"))):
            q = 13.0; x = 1800 + i * 285; tempel(im, Pose(view="front", expression=ex0, hand_R=(17, -24), bend_R=-1, fingers_R=J[jn], prop_R=pr), ch, q, x, 850, lambda ax, ay: (int(ax + q * 6), int(ay - q * 36), int(ax + q * 27), int(ay - q * 7))); d.text((x + 136, 1290), lb, font=font("body", 24), fill=gd, anchor="mm")
        im.convert("RGB").save(O / f"lembar_{ch[3:]}.png"); print(ch, flush=True)
L = dict(key=(1.05, .88, .72), amb=(.36, .33, .33), rim=(1.45, 1.02, .60), dir=(-.35, .55, .7), refl=.22)
BR = [('sb_tamu1', -3.05, 1.5, 1, 'b'), ('sb_barista', -1.66, 1.5, 1, 'b'), ('sb_mentor', -0.25, 1.5, 1, 'b'), ('sb_relasi', 1.16, 1.5, -1, 'b'), ('sb_tamu2', 2.55, 1.5, -1, 'b'), ('sb_andre', -2.53, -0.75, 1, 'tenang'), ('sb_raka', -1.63, -0.75, 1, 'senang'), ('sb_riki', -0.72, -0.75, 1, 'b'), ('fg_genesis', 0.22, -0.87, 1, 'g'), ('sb_risky', 1.13, -0.75, -1, 'tenang'), ('sb_dimas', 2.03, -0.75, -1, 'b')]
CH.EXPRESSIONS["b"] = CH.X(CH.E(-.2, 2.7, .05), mouth="smile"); CH.EXPRESSIONS["g"] = CH.X(CH.E(1.2, 2.2, .15))
def pose_(T, i, f, ch, tangan=None):
    def post(p, t):
        b = (T + i * 1.37) % (3.6 + i * .23); br = .25 * math.sin(T * 1.6 + i); h = dict(hand_L=(-9.5, 1), hand_R=(9.5, 1)); h.update(tangan or {}); q = Pose()
        return replace(p, view="front" if ch == "fg_genesis" else "three_quarter", facing=f, eye_open=1 - .95 * math.exp(-((b - .15) / .055) ** 2), shrug_L=br, shrug_R=br, leg_L=q.leg_L, leg_R=q.leg_R, foot_L=None, foot_R=None, root_dy=0, root_dx=0, prop_R=None, prop_L=None, fx=(), **{**dict(fingers_L=J["gantung"], fingers_R=J["gantung"]), **h})
    return post
def rias(im, W, H, ev=1.0):
    im = np.clip(im, 0, 1) ** 1.22 * ev; im = np.clip(im - .015, 0, 1); im = np.where(im > .8, .8 + .2 * np.tanh((im - .8) / .2), im); Y, X = np.mgrid[0:H, 0:W]; return np.clip(im * (1 - .34 * (((X / W - .5) * 1.5) ** 2 + ((Y / H - .5) * 1.3) ** 2))[..., None] * 1.06, 0, 1)
def baris(T=2.0):
    F.W, F.H = 1920, 1080; pl = F.plate("barisan"); cam = F.Cam(pl[2], zoom=.955, sy=-.012); im, inv = F.warp(pl, cam); im = im.copy()
    for i, (ch, x, y, f, ex) in enumerate(sorted(BR, key=lambda q: -q[2])): F.actor(im, inv, pl, cam, dict(ch=ch, pos=(x, y), act="diam", t0=-3, seed=i + 3, ex=ex, prm=dict(energy=0, direction=f), post=pose_(T, i, f, ch), dim=.86 if y > 0 else 1.0), T, 9, L, .7)
    return Image.fromarray((rias(im, 1920, 1080) * 255).astype("uint8"))
GER = dict(fg_genesis=None, sb_riki=("buka", (17, -23), None), sb_dimas=("genggam", (13, -22), "phone"), sb_raka=("buka", (18, -26), None), sb_risky=("gelas", (12, -19), None), sb_andre=("genggam", (17, -21), "phone"), sb_barista=("genggam", (13, -17), "coffee"), sb_mentor=("genggam", (12, -18), "tablet"), sb_relasi=("buka", (17, -16), None), sb_tamu1=("genggam", (12, -19), "phone"), sb_tamu2=("genggam", (12, -17), "book"))
DUR = 1.8; LAST = 3.2
def vid(fi):
    T = fi / 30; k = min(len(INFO), int(T / DUR)); W, H = F.W, F.H = 1080, 1920
    if k == len(INFO):          # penutup: semua tokoh
        t = T - k * DUR; b = baris(T).resize((1920, 1080)); s = 1.08 + .03 * t / LAST; u = min(1, t / .5); im = Image.new("RGB", (W, H), (14, 12, 11)); z = b.resize((int(1920 * .5625 * s), int(1080 * .5625 * s)), Image.LANCZOS); im.paste(z, ((W - z.width) // 2, (H - z.height) // 2)); d = ImageDraw.Draw(im); d.text((W / 2, 470), "RUANG GENESIS", font=font("title", 78), fill=(228, 188, 98), anchor="mm"); d.text((W / 2, 1450), "Sebelas tokoh, sebelas identitas", font=font("body", 42), fill=(236, 232, 222), anchor="mm"); return np.asarray(im)
    ch, n, g, r, pal = INFO[k]; t = T - k * DUR; e = F.ez(t / DUR) * .4 + t / DUR * .6; pl = F.plate("panggung"); cam = F.Cam(pl[2], zoom=1.20 + .06 * e, sy=-.11); im, inv = F.warp(pl, cam); im = im.copy(); q = GER[ch]; u = F.ez((t - .35) / .5); tg = {}
    if q: hx, hy = q[1]; tg = dict(hand_R=(9.5 + (hx - 9.5) * u, 1 + (hy - 1) * u), bend_R=-1 if u > .12 else 1, fingers_R=tuple(tuple(a + (b - a) * u for a, b in zip(x, y)) for x, y in zip(J["gantung"], J[q[0]])))
    po = pose_(T, k, 1, ch, tg)
    def post(p, tt): p = po(p, tt); return replace(p, prop_R=q[2]) if q and q[2] else p
    ex = "g" if ch == "fg_genesis" else ("tenang" if t < .55 or ch in ("sb_risky", "sb_andre") else "b"); F.actor(im, inv, pl, cam, dict(ch=ch, pos=(.58, -1.75), act="diam", t0=-3, seed=k + 3, ex=[(0, "tenang" if ch != "fg_genesis" else "g"), (.55, ex)], prm=dict(energy=0), post=post), t, 4, L, .7)
    im = Image.fromarray((rias(im, W, H) * 255).astype("uint8")); d = ImageDraw.Draw(im); a = int(255 * min(1, t / .25)); w_ = font("title", 92 if len(n) < 10 else 74); y = 1560
    ov = Image.new("RGBA", (W, H)); o = ImageDraw.Draw(ov); [o.line([(0, yy), (W, yy)], fill=(8, 6, 5, int(190 * min(1, (yy - 1440) / 160)))) for yy in range(1440, H)]; o.text((70, y), n, font=w_, fill=(228, 188, 98, a)); o.line((74, y + 118, 74 + int(300 * min(1, t / .5)), y + 118), fill=(200, 160, 80, 255), width=4)
    ws = g.split(", "); ln = [", ".join(ws[:2]), ", ".join(ws[2:])]; [o.text((72, y + 140 + 52 * j), x, font=font("body", 38), fill=(238, 234, 226, a)) for j, x in enumerate(ln) if x]; im = im.convert("RGBA"); im.alpha_composite(ov); return np.asarray(im.convert("RGB"))
def fb(fi):
    import gc, ctypes; b = vid(fi).tobytes(); gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0); return b
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "lembar": lembar()
    if m == "baris": baris().save(O / "barisan.png")
    if m == "cek": Image.fromarray(np.hstack([cv2.resize(vid(int((k + .8) * DUR * 30)), (270, 480)) for k in range(len(INFO))])).save(P / "build/c.jpg")
    if m == "video":
        from concurrent.futures import ProcessPoolExecutor as PX
        N = int((len(INFO) * DUR + LAST) * 30); ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", str(P / "build/prev.mp4")], stdin=subprocess.PIPE)
        from multiprocessing import Pool
        with Pool(3, maxtasksperchild=8) as p: [ff.stdin.write(f) for f in p.imap(fb, range(N), 6)]
        ff.stdin.close(); ff.wait()
