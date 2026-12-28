"""Sampel animasi (Tahap 3) film 'Umur 20-an': kafe malam, dialog Riki-Genesis, garis waktu usia."""
import json, math, sys, random
from dataclasses import replace
import film as F
from film import *
import character as CH
for k_, v_ in CH.EXPRESSIONS.items():             # film dewasa: tanpa ikon komik (urat, keringat, tanda tanya)
    if isinstance(v_, dict) and "extras" in v_: v_["extras"] = [x for x in v_["extras"] if x == "tears"]
CH.EXPRESSIONS['g_tenang'] = CH.X(CH.E(1.2, 2.2, .15)); CH.EXPRESSIONS['g_fokus'] = CH.X(CH.E(1.9, 2.0, .1)); CH.EXPRESSIONS['g_senyum'] = CH.X(CH.E(1.0, 1.9, .2), mouth='smirk_small'); CH.EXPRESSIONS['r_simak'] = CH.X(CH.E(-.7, 2.2, .1)); CH.EXPRESSIONS['r_kaget'] = CH.X(CH.E(.1, 3.1, -.1), mouth='smile')
# ---------------------------------------------------------------- waktu
T_R1 = 2.55; T_G = T_R1 + 5.12 + .75; T_R2 = T_G + 6.25 + .05; TAIL = T_R2 + 2.05 + 1.9
W1 = [("Umur", 1.257, 1.44), ("baru", 1.44, 1.64), ("dua", 1.64, 1.9), ("puluhan,", 1.9, 2.5), ("tapi", 2.84, 3.04), ("ekspektasinya", 3.04, 3.72), ("udah", 3.72, 3.87), ("kayak", 3.87, 4.08), ("orang", 4.08, 4.24), ("umur", 4.24, 4.4), ("empat", 4.4, 4.64), ("puluh.", 4.64, 5.1)]
W2 = [("Jadi,", .24, .7), ("lu", 1.2, 1.44), ("merasa", 1.44, 1.84), ("sedang", 1.84, 2.08), ("diminta", 2.08, 2.56), ("memanen", 2.56, 3.0), ("sesuatu...", 3.0, 3.6), ("yang", 4.24, 4.4), ("bahkan", 4.4, 4.8), ("belum", 4.8, 5.04), ("selesai", 5.04, 5.44), ("lu", 5.44, 5.64), ("tanam?", 5.64, 6.16)]
W3 = [("Nah!", 6.373, 6.8), ("Itu", 6.96, 7.32), ("maksud", 7.32, 7.68), ("gua!", 7.68, 8.25)]
WD = [(a, T_R1 + b, T_R1 + c) for a, b, c in W1] + [(a, T_G + b, T_G + c) for a, b, c in W2] + [(a, T_R2 + b - 6.3, T_R2 + c - 6.3) for a, b, c in W3]
CK = [(0, 4), (4, 6), (6, 8), (8, 12), (12, 17), (17, 19), (19, 22), (22, 25), (25, 26), (26, 29)]
C_MG = T_R1 + 2.72; C_G = T_R1 + 5.12 + .12; C_D = T_R2 - .10
SHOTS = [("lebar", 0.0), ("cu_riki", T_R1 - .35), ("garis", C_MG), ("cu_gen", C_G), ("dua", C_D)]
def env_of(f):
    import soundfile as sf; x, sr = sf.read(P / f"vo/{f}.wav"); h = sr // 30; n = len(x) // h; r = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); r = np.clip(r / np.percentile(r[r > .01], 92), 0, 1.15); r[r < .09] = 0; return np.convolve(r, [.25, .5, .25], "same") ** .8
E_ = {}
def mouth_at(who, T):
    if not E_: E_["r"], E_["g"] = env_of("r"), env_of("g")
    e, t = (E_["g"], T - T_G) if who == "g" else ((E_["r"], T - T_R1) if T < T_G else (E_["r"], T - T_R2 + 6.3))
    if who == "r" and T < T_G and (t > 5.3 or t < 1.17): return 0
    if who == "r" and T >= T_G and t < 6.28: return 0.          # mendengarkan: mulut tertutup
    i = t * 30; v = float(np.interp(i, np.arange(len(e)), e)) if 0 <= i < len(e) else 0.; return 0. if v < .14 else (v - .14) / .86
# ---------------------------------------------------------------- akting duduk: kunci pose halus + napas + sakadik mata + kedip
def smooth(u): return u * u * u * (u * (6 * u - 15) + 10)
DLY = dict(look=-.10, look_y=-.10, head_tilt=.10, hand_R=.05, hand_L=.08, shrug_L=-.03, shrug_R=-.03)
def acting(keys, T, seed, d):
    T0 = T
    ks = sorted({k for _, q in keys for k in q}); out = {}
    for f in ks:
        L = [(t, q[f]) for t, q in keys if f in q]; T = T0 - DLY.get(f, 0)      # mata mendahului, kepala & tangan menyusul badan
        if T <= L[0][0]: v = L[0][1]
        elif T >= L[-1][0]: v = L[-1][1]
        else:
            for (a, x), (b, y) in zip(L, L[1:]):
                if a <= T <= b:
                    u = smooth(clamp((T - a) / max(.01, b - a))); v = tuple(i + (j - i) * u for i, j in zip(x, y)) if isinstance(x, tuple) else (x + (y - x) * u if not isinstance(x, str) else (x if u < .5 else y)); break
        out[f] = v
    n = lambda f, p: math.sin(T * f + seed * p) * .6 + math.sin(T * f * 1.73 + seed * p * 2.1) * .4
    T = T0; br = math.sin(T * 1.75 + seed); s = .20 * br; out["shrug_L"] = out.get("shrug_L", 0) - s; out["shrug_R"] = out.get("shrug_R", 0) - s
    bl = (T + seed * 1.7) % (4.9 + .35 * (seed % 4)); out["eye_open"] = 1 - .95 * math.exp(-((bl - .12) / .055) ** 2)
    return out
def seat(who, keys, d, seed, pos, exk, L, **kw):
    """aktor duduk: d arah hadap; exk = [(t, ekspresi)]"""
    def post(p, t):
        T = kw["T"]; q = acting(keys, T, seed, d); 
        q = {k: v for k, v in q.items()}
        if d < 0:
            for h in ("hand_L", "hand_R"):
                if h in q: q[h] = (-q[h][0], q[h][1])
            q["hand_L"], q["hand_R"] = q.get("hand_R", p.hand_L), q.get("hand_L", p.hand_R); q["shrug_L"], q["shrug_R"] = q.get("shrug_R", 0), q.get("shrug_L", 0)
            q["lean"] = -q.get("lean", 0); q["look"] = -q.get("look", 0)
        q['bend_L'] = q['bend_R'] = -d; q['arm_over'] = True
        cur = [e for e in exk if T >= e[0]] or [exk[0]]; k = clamp((T - cur[-1][0]) / .75); frm = cur[-2][1] if len(cur) > 1 and k < 1 else None
        return replace(p, seat=None, fx=(), expression=cur[-1][1], expr_from=frm, expr_k=k if frm else 1.0, mouth_open=mouth_at(kw["m"], T) * (.55 if kw["m"] == "g" else .68) if kw.get("m") else 0, **q)
    return dict(ch=who, pos=pos, act="duduk", t0=-20, prm=dict(direction=d, energy=.0, secondary=False), post=post, L=L, vol=.95, seed=seed)
TBL = -19.5; LAP = (5.5, -4.6)          # telapak di atas daun meja / di pangkuan
G_IDLE = dict(lean=3, head_tilt=1, look=.55, hand_L=(13, TBL), hand_R=(17.5, TBL))
def genesis(T, L, m=True):
    # satu tegukan di awal, satu condong pelan saat bertanya; selebihnya diam
    K_ = [(0, dict(G_IDLE)), (.25, dict(G_IDLE)), (1.25, dict(G_IDLE, hand_R=(12, -25.5), head_tilt=-2, lean=2)), (1.8, dict(G_IDLE, hand_R=(12, -25.5), head_tilt=-2, lean=2)), (2.9, dict(G_IDLE)), (T_G - .3, dict(G_IDLE)), (T_G + 1.6, dict(G_IDLE, lean=5.5, head_tilt=2.2)), (TAIL, dict(G_IDLE, lean=5.5, head_tilt=2.2))]
    return seat("fg_genesis", K_, 1, 3, (-1.10, 1.52), [(0, "g_tenang"), (T_G - .5, "g_fokus"), (T_R2 + .9, "g_senyum")], L, T=T, m="g" if m else None)
R_ = dict(lean=9, head_tilt=9, look=.4, look_y=.5, hand_L=(11, TBL), hand_R=(16, TBL))
def riki(T, L):
    # satu helaan napas, satu gestur saat menyebut umurnya, satu gestur "itu maksud gua"
    a = T_R1; b = T_R2; K_ = [(0, R_), (a - .25, R_), (a + .45, dict(R_, shrug_L=-1.7, shrug_R=-1.7, lean=7.5, head_tilt=7)), (a + 1.15, dict(R_, shrug_L=.5, shrug_R=.5, look_y=.2, head_tilt=6)), (a + 1.3, dict(R_, look_y=.1, head_tilt=5)), (a + 1.95, dict(R_, look_y=0, head_tilt=4, hand_R=(20, -20))), (a + 3.0, dict(R_, look_y=0, head_tilt=4, hand_R=(20, -20))), (T_G - .1, dict(R_, look_y=0, head_tilt=4)),
                    (b - .15, dict(R_, look_y=0, head_tilt=4)), (b + .35, dict(R_, look_y=0, lean=5.5, head_tilt=1, hand_R=(21, -21.5))), (b + 1.75, dict(R_, look_y=0, lean=5.5, head_tilt=1, hand_R=(21, -21.5))), (b + 2.7, dict(R_, look_y=0, lean=6, head_tilt=1.5))]
    return seat("fg_riki", K_, -1, 7, (-.10, 1.52), [(0, "lelah"), (a + 1.0, "kecewa"), (T_G + 2.2, "r_simak"), (T_R2 - .1, "r_kaget")], L, T=T, m="r")
# ---------------------------------------------------------------- kehidupan kafe
WARMK = dict(key=(1.12, .84, .58), amb=(.34, .30, .29), rim=(1.0, .68, .36), dir=(.1, .82, .5))
def outside(cx, k=1.0):
    """hujan di kaca + lampu kendaraan lewat, hanya di luar jendela (dipisah lewat kedalaman)"""
    h, w = H // 2, W // 2; z = 1 / np.maximum(cv2.resize(cx.inv, (w, h)), 1e-4); X, Y = np.meshgrid((np.arange(w, dtype=np.float32) + .5) * 2, (np.arange(h, dtype=np.float32) + .5) * 2); c = cx.cam; xc = (X - W / 2 - c.sx) / c.s / c.f * z + c.tx; yc = -(Y - H / 2 - c.sy) / c.s / c.f * z + c.ty; M = cx.pl[3]; wy = M[1, 0] * xc + M[1, 1] * yc - M[1, 2] * (z + c.tz) + M[1, 3]
    m = cv2.GaussianBlur(np.clip((wy - 4.75) / .5, 0, 1).astype(np.float32), (0, 0), 1.2); m = cv2.resize(m, (W, H)); lay = np.zeros((H, W, 3), np.float32); T = cx.T
    for i, (y0, v, off, col) in enumerate(((7.4, 3.1, 0.4, (1, .86, .62)), (8.3, -2.6, 2.2, (1, .22, .14)), (7.7, 2.4, 4.6, (.9, .93, 1)), (8.6, -3.4, 6.8, (1, .3, .18)))):
        x = -9 + ((T + off) * abs(v)) % 18; x = x if v > 0 else -x
        for dx in (-.62, .62):
            p = cx.P((x + dx, y0, .75)); glow(lay, p[0], p[1], .16 * p[2], col, 1.5); glow(lay, p[0], p[1], .55 * p[2], col, .35); q = cx.P((x + dx, y0 - .3, .05)); glow(lay, q[0], q[1], .30 * p[2], col, .30)
    r = np.random.default_rng(8).random((150, 5)); dr = np.zeros((H, W), np.float32)
    for a, b, s, q, e in r:
        slide = max(0, ((T * (.25 + s) + q * 7) % 5) - 4.1); x = a * W + math.sin(slide * 7 + e * 9) * 3; y = (b * H * .8 + slide * H * .22 + q * 40) % (H * .85); rad = (1.6 + 3.4 * s * s) * W / 1080; cv2.circle(dr, (int(x * 8), int(y * 8)), int(rad * 8), .75, -1, cv2.LINE_AA, 3)
        if slide > 0: cv2.line(dr, (int(x), int(y - slide * H * .10)), (int(x), int(y)), .32, max(1, int(rad * .9)), cv2.LINE_AA)
    dr = cv2.GaussianBlur(dr, (0, 0), .8); hi = np.clip(dr - np.roll(dr, (2, 1), (0, 1)), -1, 1); m3 = m[..., None] * k; cx.d += lay * m3; cx.d += (hi[..., None] * .42 + dr[..., None] * .05) * m3
def steam(cx, pos, seed, k=1.0):
    p = cx.P(pos); m = p[2]; lay = np.zeros((H, W), np.float32)
    for i in range(16):
        a = ((cx.T * .33 + i / 16 + seed * .37) % 1); x = p[0] + m * (.012 * math.sin(a * 6 + i * 1.9 + cx.T * .8) + .02 * a * math.sin(i * 2.3)); y = p[1] - m * .27 * a; cv2.circle(lay, (int(x * 8), int(y * 8)), int(m * (.008 + .022 * a) * 8), float(.5 * math.sin(math.pi * a) ** 1.2), -1, cv2.LINE_AA, 3)
    lay = cv2.GaussianBlur(lay, (0, 0), max(1.5, m * .010)) * .30 * k; cx.d += lay[..., None] * np.array((1, .93, .84), np.float32) * (1 - cx.d)
def figuran(T):
    L = dict(WARMK, k=.8); mk = lambda c, x, y, d, s, ex, keys: dict(seat(c, keys, d, s, (x, y), [(0, ex)], L, T=T), focus=2.6)
    a = lambda b, sip=None: [(0, dict(lean=5, head_tilt=3 + b, look=.4, hand_L=LAP, hand_R=(16, TBL)))] + ([(sip, dict(hand_R=(16, TBL))), (sip + 1.1, dict(hand_R=(11.5, -27))), (sip + 1.8, dict(hand_R=(11.5, -27))), (sip + 3.0, dict(hand_R=(16, TBL)))] if sip is not None else [])
    def bp_(p, t): y = 1.1 * math.sin(T * 1.5) ** 3; return replace(p, fx=(), prop_R=None, prop_L=None, prop_both=None, lean=2, head_tilt=9, look_y=.6, hand_L=(-5, -15), hand_R=(6 + y, -15.5), expression="b_ramah" if "b_ramah" in CH.EXPRESSIONS else "g_tenang")
    bar = dict(ch="fg_barista", pos=(3.0, 2.95), act="diam", prm=dict(energy=0, seed=4), seed=4, L=L, focus=2.2, post=bp_)
    return [mk("ll_karyawati", -3.72, 2.62, 1, 11, "tersenyum", a(0)), mk("ll_teman1", -2.70, 2.62, -1, 13, "tenang", a(2, 1.0)), mk("ll_teman4", .72, 3.12, 1, 17, "renung", a(8)), bar]
class Cx: pass
@lru_cache(maxsize=4)
def gimg(i): im = cv2.imread(str(P / f"garis/{i:03d}.png"))[:, :, ::-1].astype(np.float32) / 255; return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC), json.load(open(P / f"garis/{i:03d}.json"))
def draw(s, T, t0, t1):
    n = s; t = T - t0; u = clamp(t / (t1 - t0)); e = ez(u) * .5 + u * .5; cx = Cx(); cx.T, cx.t = T, t
    if n == "garis":
        i = clamp((T - C_MG + .15) / (C_G - C_MG + .3)) * 83; a, j = gimg(int(i)); b, _ = gimg(min(83, int(i) + 1)); d = np.clip(a * (1 - i % 1) + b * (i % 1), 0, 1); M = np.array(j["M"]); iM = np.linalg.inv(M); f = j["f"] * W / j["w"]
        class C2: pass
        c = C2(); c.tz = c.tx = c.ty = 0; c.f, c.s = f, 1.0; c.out = lambda x, y, z: (W / 2 + f * x / z, H / 2 - f * y / z, f / z); cx.d = d; pl = (None, None, None, M, iM)
        actor(d, None, pl, c, dict(ch="fg_riki", pos=(.15, 1.1), act="walk", t0=-2, ex="lelah", seed=3, prm=dict(direction=1, view="back"), path=[(0, .1, .3), (3.4, .1, 2.6)], hgt=.72, L=dict(key=(1.0, .82, .6), amb=(.22, .24, .32), rim=(1, .75, .45), refl=.3)), t + .01, 4, {}, .7); dust(d, T, 90, 5, (1, .85, .6), 1.0); return grade(d, T, fi=int(T * 30), con=1.1, sat=1.05)
    pl = plate(n); mv = dict(lebar=dict(tz=.55 + .45 * e, tx=.02 - .16 * e, ty=-.02, zoom=1.12), cu_riki=dict(tz=.10), cu_gen=dict(tz=.05 + .30 * ez(clamp((T - T_G - .6) / 5.4)), tx=.02), dua=dict(tz=.16))[n]
    cam = Cam(pl[2], **mv); d, inv = warp(pl, cam); d = d.copy(); cx.d, cx.inv, cx.pl, cx.cam = d, inv, pl, cam; cx.P = lambda p: (lambda q: cam.out(*q))(world(pl, p)); outside(cx, 1.0 if n == "lebar" else .85)
    sw = .22 * max(0, math.sin(T * 1.05 + .6)) ** 6; L = dict(WARMK, rim=tuple(v + sw for v in WARMK["rim"]))
    cast = [genesis(T, L), riki(T, L)] + (figuran(T) if n in ("lebar", "dua", "cu_riki", "cu_gen") else [])
    if n == "cu_riki": cast[0]["focus"] = 9; cast[0]["dim"] = .6
    if n == "cu_gen": cast[1]["focus"] = 9; cast[1]["dim"] = .6
    for c in sorted(cast, key=lambda c: -world(pl, (*c["pos"], 0))[2] * -1 if False else world(pl, (*c["pos"], 0))[2], reverse=True): actor(d, inv, pl, cam, c, t, 5, L, .55)
    steam(cx, (-.82, 1.46, .86), 1, 1.2); steam(cx, (-.33, 1.72, .86), 2, .9)
    if n == "lebar": steam(cx, (3.35, 2.2, 1.5), 3, 1.6)
    dust(d, T, 34, 6, (1, .86, .62), .55); return grade(d, T, fi=int(T * 30), con=1.10, sat=1.06, warm=.015, ev=1.28)
def subs(img, T):
    for j, (a, b) in enumerate(CK):
        x0, x1 = WD[a][1] - .04, WD[b - 1][2] + .12
        if j + 1 < len(CK): x1 = min(x1, WD[CK[j + 1][0]][1] - .03)
        if x0 <= T < x1: break
    else: return img
    d = ImageDraw.Draw(img, "RGBA"); f = font("subtitle", int(W * .058)); ws = [WD[i][0] for i in range(a, b)]; sp = d.textlength(" ", font=f); wl = [d.textlength(x, font=f) for x in ws]; x = (W - sum(wl) - sp * (len(wl) - 1)) / 2; y = H * .80; k = eo((T - x0) / .12)
    for i, (wd, l) in enumerate(zip(ws, wl)): on = WD[a + i][1] - .03 <= T; d.text((x, y), wd, font=f, fill=((236, 196, 110) if on and T < WD[a + i][2] + .02 else (246, 242, 234)) + (int(255 * k),), stroke_width=max(2, W // 330), stroke_fill=(0, 0, 0, int(215 * k))); x += l + sp
    return img
def frame(fi):
    T = fi / 30; B = [s[1] for s in SHOTS] + [TAIL]; i = max(k for k in range(len(SHOTS)) if B[k] <= T); a = draw(SHOTS[i][0], T, B[i], B[i + 1]); D = {2: .34, 3: .34}
    if i in D and T - B[i] < D[i] / 2: u = ez(.5 + (T - B[i]) / D[i]); a = draw(SHOTS[i - 1][0], T, B[i - 1], B[i]) * (1 - u) + a * u
    elif i + 1 in D and B[i + 1] - T < D[i + 1] / 2: u = ez(.5 - (B[i + 1] - T) / D[i + 1]); a = a * (1 - u) + draw(SHOTS[i + 1][0], T, B[i + 1], B[i + 2]) * u
    e = ez((T - (TAIL - 1.15)) / .6)
    if e > 0: a = cv2.GaussianBlur(a, (0, 0), 1 + 13 * e * W / 1080) * (1 - .74 * e)
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); img = subs(img, T); d = ImageDraw.Draw(img, "RGBA")
    if e <= 0: d.text((W * .05, H * .045), "RUANG GENESIS", font=font("title", int(W * .028)), fill=(226, 190, 104, 165))
    else: d.text((W / 2, H * .455), "RUANG GENESIS", font=font("title", int(W * .085)), fill=(226, 184, 92, int(255 * e)), anchor="mm"); d.line((W * (.5 - .2 * e), H * .488, W * (.5 + .2 * e), H * .488), fill=(190, 150, 70, int(230 * e)), width=max(2, W // 400)); d.text((W / 2, H * .512), "Membedah sisi tersembunyi manusia & dunia.", font=font("body", int(W * .034)), fill=(242, 238, 228, int(235 * e)), anchor="mm")
    return img
def _i(p):
    global W, H
    setup(p); W, H = F.W, F.H
def fb(fi):
    import gc, ctypes; b = frame(fi).tobytes(); gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0); return b
if __name__ == "__main__":
    import argparse, subprocess; from multiprocessing import Pool
    ap = argparse.ArgumentParser(); ap.add_argument("--prev", action="store_true"); ap.add_argument("--at"); ap.add_argument("--out"); ap.add_argument("-j", type=int, default=4); a = ap.parse_args(); _i(a.prev)
    if a.at:
        L = [float(x) for x in a.at.split(",")]
        with Pool(a.j, _i, (a.prev,)) as p: ims = p.map(frame, [int(t * 30) for t in L], 1)
        c = min(6, len(ims)); tw = 330; th = 587; S_ = Image.new("RGB", (c * (tw + 4), -(-len(ims) // c) * (th + 4)))
        for k, im in enumerate(ims): S_.paste(im.resize((tw, th), Image.LANCZOS), ((k % c) * (tw + 4), (k // c) * (th + 4)))
        S_.save(P / "build/sheet.jpg", quality=93)
    else:
        N = int(TAIL * 30); ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{F.W}x{F.H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
        with Pool(a.j, _i, (a.prev,), maxtasksperchild=60) as p:
            for k, b in enumerate(p.imap(fb, range(N), 2)):
                ff.stdin.write(b)
                if k % 60 == 0: print(k, N, flush=True)
        ff.stdin.close(); ff.wait()
