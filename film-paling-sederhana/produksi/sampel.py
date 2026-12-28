"""Tahap 3 — 5 sampel visual film 'Ternyata yang Paling Sederhana, Justru yang Paling Banyak Memberi'.
1 OPENING (kafe 21.00, Genesis datang)  2 PERCAKAPAN Genesis–Riki  3 CLOSE-UP Genesis  4 STRUK (insert + grafis)  5 PENUTUP (mobil + judul)
python sampel.py [--prev] [--at t1,t2..] [--out file.mp4] [-j 4]"""
import json, math, sys, re
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
import numpy as np, cv2, soundfile as sf
import film as F
from film import *
import character as CH
from PIL import Image, ImageDraw

for k_, v_ in CH.EXPRESSIONS.items():            # film dewasa: tanpa ikon komik
    if isinstance(v_, dict) and "extras" in v_: v_["extras"] = [x for x in v_["extras"] if x == "tears"]
CH.EXPRESSIONS['g_tenang'] = CH.X(CH.E(1.2, 2.2, .15)); CH.EXPRESSIONS['g_fokus'] = CH.X(CH.E(1.9, 2.0, .1))
CH.EXPRESSIONS['g_senyum'] = CH.X(CH.E(1.0, 1.9, .2), mouth='smirk_small'); CH.EXPRESSIONS['g_tawa'] = CH.X(CH.E(kind="arc_up", h=2.2), mouth='smile')
CH.EXPRESSIONS['r_simak'] = CH.X(CH.E(-.7, 2.2, .1)); CH.EXPRESSIONS['r_kaget'] = CH.X(CH.E(.1, 3.1, -.1), mouth='smile')

SU = P.parents[2] / "Master-Skill-Ruang-Genesisa/film-paling-sederhana/suara"
if not SU.exists(): SU = Path("/home/user/Master-Skill-Ruang-Genesisa/film-paling-sederhana/suara")
MAN = json.load(open(SU / "manifest.json")); TXT = {l["id"]: l["text"] for t in MAN["takes"].values() for l in t}
@lru_cache(maxsize=None)
def wav(i): x, sr = sf.read(SU / "baris" / f"{i}.wav"); return x, sr
def dur(i): x, sr = wav(i); return len(x) / sr
@lru_cache(maxsize=None)
def env(i):
    x, sr = wav(i); h = sr // 30; n = len(x) // h; r = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); r = np.clip(r / max(1e-4, np.percentile(r[r > .01], 92)), 0, 1.15); r[r < .09] = 0
    return np.convolve(r, [.25, .5, .25], "same") ** .8

# ---------------------------------------------------------------- susunan segmen
def lines(seq, pre):
    """seq = [(id, siapa, jeda_sebelum)] -> [(id, siapa, mulai, selesai)]"""
    t, out = pre, []
    for i, w, g in seq: t += g; out.append((i, w, t, t + dur(i))); t += dur(i)
    return out, t
SEG = []
def seg(name, label, seq, pre, tail, shots):
    L, end = lines(seq, pre); SEG.append(dict(name=name, label=label, L=L, dur=end + tail, shots=shots(L, end + tail)))
seg("opening", "OPENING · KAFE, 21.00", [("s1_01_genesis", "g", 0), ("s1_02_riki", "r", .35)], 2.2, 1.0,
    lambda L, d: [("lebar", 0)])
seg("ngobrol", "PERCAKAPAN GENESIS – RIKI", [("s5_genesis_a", "g", 0), ("s5_riki_a", "r", .3), ("s5_genesis_b", "g", .3)], .7, 1.1,
    lambda L, d: [("dua", 0), ("cu_riki", L[1][2] - .25), ("cu_gen", L[2][2] - .15)])
seg("closeup", "CLOSE-UP GENESIS", [("s4_genesis_c", "g", 0), ("s4_genesis_d", "g", .55)], .9, 1.3, lambda L, d: [("cu_gen", 0)])
seg("struk", "INSERT · STRUK & GRAFIS", [("s6_pelayan_a", "p", 0), ("s6_riki_b", "r", .3), ("s6_pelayan_b", "p", .3)], 1.3, 1.4, lambda L, d: [("meja_dekat", 0)])
seg("penutup", "PENUTUP", [("s7_narator_g", "n", 0)], .9, 4.6, lambda L, d: [("mobil", 0), ("judul", 7.2)])
T0 = np.cumsum([0] + [s["dur"] for s in SEG]); TOTAL = float(T0[-1])
def where(T):
    k = int(np.searchsorted(T0, T, side="right") - 1); k = min(max(k, 0), len(SEG) - 1); return SEG[k], T - T0[k], k

V_SHAPE = dict(a=0.0, e=.55, i=.9, o=-.6, u=-.95)
@lru_cache(maxsize=None)
def visemes(i):
    """lip-sync per vokal: suku kata (ejaan Indonesia nyaris fonemis) dibagikan ke bagian bersuara dari envelope;
    vokal -> bentuk mulut (a terbuka, i/e melebar, o/u membulat); m/b/p -> bibir menutup di awal suku kata."""
    e = env(i); op = np.where(e < .14, 0., (e - .14) / .86); sh = np.zeros_like(op)
    txt = "".join(c for c in TXT[i].lower() if c.isalpha() or c == " "); syl, on = [], ""
    k = 0
    while k < len(txt):
        c = txt[k]
        if c in "aiueo":
            v = c
            if k + 1 < len(txt) and txt[k:k + 2] in ("ai", "au", "oi"): v = txt[k:k + 2]; k += 1
            syl.append((on, v)); on = ""
        elif c != " ": on += c
        k += 1
    vo = np.where(op > 0)[0]
    if not syl or not len(vo): return op, sh
    wts = np.array([len(o) * .6 + 1.4 for o, _ in syl]); cut = np.concatenate([[0], np.cumsum(wts) / wts.sum()]) * len(vo)
    for j, (o, v) in enumerate(syl):
        fr = vo[int(cut[j]):max(int(cut[j]) + 1, int(cut[j + 1]))]
        if not len(fr): continue
        a0, a1 = V_SHAPE[v[0]], V_SHAPE.get(v[-1], V_SHAPE[v[0]]) if len(v) > 1 else V_SHAPE[v[0]]
        sh[fr] = np.linspace(a0, a1 if len(v) > 1 else a0, len(fr))
        if o[-1:] in ("m", "b", "p"): n_ = max(1, int(len(fr) * .3)); op[fr[:n_]] *= .12
        elif o[-1:] in ("w",): sh[fr[:max(1, len(fr) // 3)]] = -.7
        elif o[-1:] in ("f", "v"): op[fr[:max(1, len(fr) // 3)]] *= .4
    sh = np.convolve(sh, [.25, .5, .25], "same"); return op, sh
def mouth(S, who, t, shape=False):
    for i, w, a, b in S["L"]:
        if w == who and a - .02 <= t <= b:
            op, sh = visemes(i); j = (t - a) * 30; x = np.arange(len(op))
            return float(np.interp(j, x, sh)) if shape else float(np.interp(j, x, op))
    return 0.
def speaking(S, who, t): return any(w == who and a <= t <= b for _, w, a, b in S["L"])

# ---------------------------------------------------------------- akting (gerak minimal, beralasan)
def smooth(u): return u * u * u * (u * (6 * u - 15) + 10)
def acting(keys, T, seed):
    ks = sorted({k for _, q in keys for k in q}); out = {}
    for f in ks:
        L = [(t, q[f]) for t, q in keys if f in q]
        if T <= L[0][0]: v = L[0][1]
        elif T >= L[-1][0]: v = L[-1][1]
        else:
            for (a, x), (b, y) in zip(L, L[1:]):
                if a <= T <= b:
                    u = smooth(clamp((T - a) / max(.01, b - a))); v = tuple(i + (j - i) * u for i, j in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u; break
        out[f] = v
    br = math.sin(T * 1.75 + seed); s = .20 * br; out["shrug_L"] = out.get("shrug_L", 0) - s; out["shrug_R"] = out.get("shrug_R", 0) - s
    bl = (T + seed * 1.7) % (4.9 + .35 * (seed % 4)); out["eye_open"] = 1 - .95 * math.exp(-((bl - .12) / .055) ** 2)
    return out
def seat(ch, keys, d, seed, pos, exk, L, S, t, who, k=.6):
    def post(p, _):
        q = acting(keys, t, seed)
        if d < 0:
            for h in ("hand_L", "hand_R"):
                if h in q: q[h] = (-q[h][0], q[h][1])
            q["lean"] = -q.get("lean", 0); q["look"] = -q.get("look", 0); q["hand_L"], q["hand_R"] = q.get("hand_L", p.hand_L), q.get("hand_R", p.hand_R)
        q['bend_L'] = q['bend_R'] = -d
        cur = [e for e in exk if t >= e[0]] or [exk[0]]; kk = clamp((t - cur[-1][0]) / .75); frm = cur[-2][1] if len(cur) > 1 and kk < 1 else None
        return replace(p, seat=None, fx=(), expression=cur[-1][1], expr_from=frm, expr_k=kk if frm else 1.0, mouth_open=mouth(S, who, t) * k if who else 0, mouth_shape=mouth(S, who, t, True) if who else 0, **q)
    return dict(ch=ch, pos=pos, act="duduk", t0=-20, prm=dict(direction=d, energy=.0, secondary=False), post=post, L=L, vol=.95, seed=seed)
TBL = -15.6
G0 = dict(lean=3, head_tilt=1, look=.55, hand_L=(13, TBL), hand_R=(17.5, TBL))
R0 = dict(lean=7, head_tilt=6, look=.4, look_y=.3, hand_L=(11, TBL), hand_R=(16, TBL))
WARMK = dict(key=(1.12, .84, .58), amb=(.34, .30, .29), rim=(1.0, .68, .36), dir=(.1, .82, .5))
GPOS, RPOS, DPOS = (-1.10, 1.52), (-.10, 1.52), (-.86, 2.28)

def cast_opening(S, t, L):
    (_, _, ga, gb), (_, _, ra, rb) = S["L"]
    # Dimas & Riki sudah duduk; Genesis masuk dari kiri depan, berhenti di samping meja
    # Dimas & Riki sudah duduk; Genesis masuk dari kanan depan dan berhenti di sisi meja dekat Riki
    D_ = dict(G0, look=.5); dim = seat("fg_dimas", [(0, D_), (ga + .3, D_), (ga + 1.2, dict(D_, look=.8, head_tilt=-2, lean=1))], 1, 5, DPOS, [(0, "tenang"), (ga + .8, "tersenyum")], L, S, t, None)
    rik = seat("fg_riki", [(0, R0), (ga + .2, R0), (ga + .9, dict(R0, lean=-2, head_tilt=-4, look=-.7, look_y=0)), (ra + .3, dict(R0, lean=-3, head_tilt=-6, look=-.75, look_y=0, hand_R=(20, -20))), (rb, dict(R0, lean=-2, head_tilt=-3, look=-.7, look_y=0))], -1, 7, RPOS, [(0, "lelah"), (ga + .7, "r_kaget"), (ra, "tertawa"), (ra + 1.6, "tersenyum")], L, S, t, "r", .68)
    walk_end = ga + 2.6
    def gpost(p, _):
        q = {}
        if t > walk_end: u = ez((t - walk_end) / .8); q = dict(lean=p.lean + 1.5 * u + .4 * math.sin(t * .9), head_tilt=p.head_tilt - 3 * u)
        return replace(p, fx=(), expression="g_senyum" if t < ra else "g_tawa", mouth_open=mouth(S, "g", t) * .55, mouth_shape=mouth(S, "g", t, True), **q)
    gen = dict(ch="fg_genesis", pos=(1.9, .2), act="walk", t0=0, ex="g_senyum", seed=3, prm=dict(direction=-1, energy=.35),
               path=[(0, 2.1, .05), (ga - .4, 2.1, .05), (walk_end, .72, 1.2), (99, .72, 1.2)], acts=[(walk_end, "diam")], post=gpost, L=L, vol=.95)
    if t < ga - .4: gen = None
    return [c for c in (gen, dim, rik) if c]

def cast_seated(S, t, L, gk=None, gex=None, rk=None, rex=None):
    g = seat("fg_genesis", gk or [(0, G0)], 1, 3, GPOS, gex or [(0, "g_tenang")], L, S, t, "g", .55)
    r = seat("fg_riki", rk or [(0, R0)], -1, 7, RPOS, rex or [(0, "r_simak")], L, S, t, "r", .68)
    dm = seat("fg_dimas", [(0, dict(G0, lean=2, look=.45, head_tilt=2))], 1, 5, DPOS, [(0, "tenang")], L, S, t, None)
    return [g, r, dm]
def figuran(t):
    L = dict(WARMK, k=.8); TBX = TBL
    a = lambda b, sip=None: [(0, dict(lean=5, head_tilt=3 + b, look=.4, hand_L=(12, TBX), hand_R=(16, TBX)))] + ([(sip, dict(hand_R=(16, TBX))), (sip + 1.1, dict(hand_R=(11.5, -25))), (sip + 1.8, dict(hand_R=(11.5, -25))), (sip + 3.0, dict(hand_R=(16, TBX)))] if sip is not None else [])
    mk = lambda c, x, y, d, s, ex, keys: dict(seat(c, keys, d, s, (x, y), [(0, ex)], L, None, t, None), focus=2.6)
    def bp_(p, _): y = 1.1 * math.sin(t * 1.5) ** 3; return replace(p, fx=(), prop_R=None, prop_L=None, prop_both=None, lean=2, head_tilt=9, look_y=.6, hand_L=(-5, -15), hand_R=(6 + y, -15.5), expression="g_tenang")
    bar = dict(ch="fg_barista", pos=(3.0, 2.95), act="diam", prm=dict(energy=0, seed=4), seed=4, L=L, focus=2.2, post=bp_)
    return [mk("karyawati", -3.72, 2.62, 1, 11, "tersenyum", a(0)), mk("pria_modern", -2.70, 2.62, -1, 13, "tenang", a(2, 1.0)), mk("pegawai_kantoran", .72, 3.12, 1, 17, "renung", a(8, 3.5)), bar]

# ---------------------------------------------------------------- lingkungan hidup
class Cx: pass
def outside(cx, k=1.0):
    """lampu kendaraan lewat di balik kaca (dipisah lewat kedalaman)"""
    h, w = H // 2, W // 2; z = 1 / np.maximum(cv2.resize(cx.inv, (w, h)), 1e-4); X, Y = np.meshgrid((np.arange(w, dtype=np.float32) + .5) * 2, (np.arange(h, dtype=np.float32) + .5) * 2); c = cx.cam
    xc = (X - W / 2 - c.sx) / c.s / c.f * z + c.tx; yc = -(Y - H / 2 - c.sy) / c.s / c.f * z + c.ty; M = cx.pl[3]; wy = M[1, 0] * xc + M[1, 1] * yc - M[1, 2] * (z + c.tz) + M[1, 3]
    m = cv2.GaussianBlur(np.clip((wy - 4.75) / .5, 0, 1).astype(np.float32), (0, 0), 1.2); m = cv2.resize(m, (W, H)); lay = np.zeros((H, W, 3), np.float32); T = cx.T
    for y0, v, off, col in ((7.4, 3.1, 0.4, (1, .86, .62)), (8.3, -2.6, 2.2, (1, .22, .14)), (7.7, 2.4, 4.6, (.9, .93, 1)), (8.6, -3.4, 6.8, (1, .3, .18))):
        x = -9 + ((T + off) * abs(v)) % 18; x = x if v > 0 else -x
        for dx in (-.62, .62):
            p = cx.P((x + dx, y0, .75)); glow(lay, p[0], p[1], .16 * p[2], col, 1.5); glow(lay, p[0], p[1], .55 * p[2], col, .35); q = cx.P((x + dx, y0 - .3, .05)); glow(lay, q[0], q[1], .30 * p[2], col, .30)
    cx.d += lay * m[..., None] * k
def steam(cx, pos, seed, k=1.0):
    p = cx.P(pos); m = p[2]; lay = np.zeros((H, W), np.float32)
    for i in range(16):
        a = ((cx.T * .33 + i / 16 + seed * .37) % 1); x = p[0] + m * (.012 * math.sin(a * 6 + i * 1.9 + cx.T * .8) + .02 * a * math.sin(i * 2.3)); y = p[1] - m * .27 * a
        cv2.circle(lay, (int(x * 8), int(y * 8)), int(m * (.008 + .022 * a) * 8), float(.5 * math.sin(math.pi * a) ** 1.2), -1, cv2.LINE_AA, 3)
    lay = cv2.GaussianBlur(lay, (0, 0), max(1.5, m * .010)) * .30 * k; cx.d += lay[..., None] * np.array((1, .93, .84), np.float32) * (1 - cx.d)

# ---------------------------------------------------------------- struk (properti 3D di meja + grafis LUNAS)
@lru_cache(maxsize=1)
def struk_img():
    w, h = 520, 1300; im = Image.new("RGBA", (w, h), (244, 240, 230, 255)); d = ImageDraw.Draw(im); ink = (40, 38, 36, 255)
    d.text((w / 2, 90), "KOPI MALAM", font=font("title", 58), fill=ink, anchor="mm"); d.text((w / 2, 150), "Jl. Melati No. 9", font=font("body", 30), fill=ink, anchor="mm")
    d.line((40, 200, w - 40, 200), fill=ink, width=3)
    d.text((40, 240), "MEJA 07", font=font("body", 36), fill=ink); d.text((w - 40, 240), "21:47", font=font("body", 36), fill=ink, anchor="ra")
    for k, (a, b) in enumerate((("Americano", "x1"), ("Kopi Susu", "x3"), ("Nasi Goreng", "x2"), ("Mie Goreng", "x1"), ("Roti Bakar", "x2"))):
        y = 330 + k * 70; d.text((40, y), a, font=font("body", 36), fill=ink); d.text((w - 40, y), b, font=font("body", 36), fill=ink, anchor="ra")
    d.line((40, 720, w - 40, 720), fill=ink, width=3); d.text((w / 2, 790), "STATUS PEMBAYARAN", font=font("body", 34), fill=ink, anchor="mm")
    d.text((w / 2, 860), "SUDAH DIBAYAR", font=font("title", 46), fill=ink, anchor="mm"); d.text((w / 2, 1180), "Terima kasih", font=font("body", 34), fill=ink, anchor="mm")
    a = np.asarray(im, np.float32) / 255; return a[..., :3], a[..., 3]
@lru_cache(maxsize=1)
def stamp_img():
    w, h = 460, 200; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (176, 32, 36, 255)
    d.rounded_rectangle((8, 8, w - 8, h - 8), 22, outline=c, width=12); d.text((w / 2, h / 2 + 4), "LUNAS", font=font("title", 118), fill=c, anchor="mm")
    a = np.asarray(im, np.float32) / 255; n = np.random.default_rng(2).random(a.shape[:2]) > .12; a[..., 3] *= n; return a[..., :3], a[..., 3]
def quad_paste(cx, rgb, a, corners, k=1.0):
    h, w = a.shape; src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); dst = np.float32([cx.P(p)[:2] for p in corners])
    M = cv2.getPerspectiveTransform(src, dst); R_ = cv2.warpPerspective(rgb, M, (W, H), flags=cv2.INTER_LINEAR); A = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_LINEAR)[..., None] * k
    cx.d[:] = cx.d * (1 - A) + R_ * A; return dst
def struk(cx, S, t):
    (_, _, pa, pb), (_, _, ra, rb), (_, _, qa, qb) = S["L"]
    u = eo(clamp((t - .25) / .9)); zc = .7635; cx0, cy0 = -.60, 1.56 - (1 - u) * .45; ang = math.radians(14 - 6 * u); hw, hh = .066, .165
    cs = [(cx0 + dx * math.cos(ang) - dy * math.sin(ang), cy0 + dx * math.sin(ang) + dy * math.cos(ang), zc) for dx, dy in ((-hw, hh), (hw, hh), (hw, -hh), (-hw, -hh))]
    rgb, a = struk_img(); k = clamp((t - .2) / .3)
    sh = [(x + .006, y - .008, zc - .0005) for x, y, _ in cs]; hgt, wdt = a.shape; src = np.float32([[0, 0], [wdt, 0], [wdt, hgt], [0, hgt]])
    M = cv2.getPerspectiveTransform(src, np.float32([cx.P(p)[:2] for p in sh])); A = cv2.GaussianBlur(cv2.warpPerspective(a, M, (W, H)), (0, 0), 6)[..., None] * .45 * k; cx.d *= 1 - A
    rel = np.clip(rgb * np.array((1.0, .86, .66), np.float32) * .82, 0, 1); quad_paste(cx, rel, a, cs, k)
    ts = pb - .55; e = clamp((t - ts) / .18)                      # stempel LUNAS menekan saat kalimat pelayan selesai
    if e > 0:
        s = 1.35 - .35 * eo(e); r2, a2 = stamp_img(); sw, shh = .056 * s, .024 * s; c2 = (cx0 + .09 * math.sin(ang), cy0 - .09 * math.cos(ang), zc + .0005); an = ang + math.radians(-9)
        cs2 = [(c2[0] + dx * math.cos(an) - dy * math.sin(an), c2[1] + dx * math.sin(an) + dy * math.cos(an), zc) for dx, dy in ((-sw, shh), (sw, shh), (sw, -shh), (-sw, -shh))]
        quad_paste(cx, r2 * .9, a2, cs2, .92 * e)
        if t - ts < .5: p = cx.P((c2[0], c2[1], zc)); glow(cx.d, p[0], p[1], p[2] * .03, (1, .55, .35), .35 * (1 - (t - ts) / .5))

# ---------------------------------------------------------------- penutup: mobil + judul
@lru_cache(maxsize=8)
def car_frame(i):
    fs = sorted((P / "build/mobil30").glob("*.png")); f = fs[min(i, len(fs) - 1)]; im = cv2.imread(str(f))[:, :, ::-1].astype(np.float32) / 255; return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
def closing(S, t):
    if t < 7.6:
        n = len(list((P / "build/mobil30").glob("*.png"))); a = car_frame(int(min(t, 7.2) / 7.2 * (n - 1))).copy(); dust(a, t, 20, 9, (1, .75, .6), .35)
        a = grade(a, t, fi=int(t * 30), con=1.08, sat=1.04, warm=.01)
    else: a = np.zeros((H, W, 3), np.float32); dust(a, t, 46, 11, (1, .78, .42), .55, up=.002)
    e = ez((t - 6.9) / 1.0)
    if e > 0: a = cv2.GaussianBlur(a, (0, 0), 1 + 14 * e * W / 1080) * (1 - .9 * e)
    return a, e

# ---------------------------------------------------------------- satu frame
def draw(S, view, t, ts):
    cx = Cx(); cx.T, cx.t = t, t - ts
    if view in ("mobil", "judul"): return closing(S, t)
    pl = plate(view); u = clamp((t - ts) / max(1, S["dur"] - ts)); e = ez(u) * .5 + u * .5
    mv = dict(lebar=dict(tz=.35 + .55 * e, tx=.02 - .2 * e, ty=-.02, zoom=1.12), dua=dict(tz=.12 + .12 * e), cu_riki=dict(tz=.10 + .06 * e), cu_gen=dict(tz=.05 + (.42 if S["name"] == "closeup" else .14) * ez(u), tx=.02),
              meja_dekat=dict(tz=.06 + .16 * ez(u), ty=-.01))[view]
    mv = {k_: float(v_) for k_, v_ in mv.items()}; cam = Cam(pl[2], **mv); d, inv = warp(pl, cam); d = d.copy(); cx.d, cx.inv, cx.pl, cx.cam = d, inv, pl, cam; cx.P = lambda p: (lambda q: cam.out(*q))(world(pl, p))
    if view != "meja_dekat": outside(cx, 1.0 if view == "lebar" else .8)
    sw = .22 * max(0, math.sin(t * 1.05 + .6)) ** 6; L = dict(WARMK, rim=tuple(v + sw for v in WARMK["rim"]))
    if S["name"] == "opening": cast = cast_opening(S, t, L)
    elif S["name"] == "ngobrol":
        (_, _, a, b), (_, _, ra, rb), (_, _, c, dd) = S["L"]
        gk = [(0, G0), (a + .2, dict(G0, look=.6)), (a + 1.0, dict(G0, hand_L=(16, -23), look=.6, head_tilt=-1)), (b, dict(G0, hand_L=(16, -23))), (c, dict(G0, lean=1.5, head_tilt=-3)), (c + .8, dict(G0, lean=2, head_tilt=1))]
        rk = [(0, R0), (ra, dict(R0, lean=3, head_tilt=1, look_y=0, hand_R=(19, -21))), (rb + .4, dict(R0, lean=4, head_tilt=2, look_y=0))]
        cast = cast_seated(S, t, L, gk, [(0, "g_senyum"), (c, "g_tawa"), (dd + .2, "g_senyum")], rk, [(0, "r_simak"), (ra - .1, "r_kaget"), (c + .4, "tertawa")])
    elif S["name"] == "closeup":
        (_, _, a, b), (_, _, c, dd) = S["L"]
        gk = [(0, G0), (a + .4, dict(G0, lean=4.5, head_tilt=-1.5, look=.6)), (c, dict(G0, lean=5, head_tilt=-2, look=.6)), (dd, dict(G0, lean=5.5, head_tilt=-1, look=.6))]
        cast = cast_seated(S, t, L, gk, [(0, "g_tenang"), (a + .3, "g_fokus"), (dd - .1, "g_tenang")], [(0, dict(R0, lean=4, look_y=0))], [(0, "r_simak")])
    elif S["name"] == "struk":
        (_, _, pa, pb), _, (_, _, qa, qb) = S["L"]
        def ppost(p, _): return replace(p, fx=(), expression="tenang", mouth_open=mouth(S, "p", t) * .6, mouth_shape=mouth(S, "p", t, True), lean=p.lean + 4 * (1 - ez(clamp((t - .2) / 1.0))), head_tilt=p.head_tilt + 6)
        cast = [dict(ch="fg_pelayan", pos=(-.52, 2.78), act="diam", prm=dict(direction=-1, energy=0, seed=6), seed=6, L=dict(WARMK, k=.85), focus=2.6, post=ppost)]
    else: cast = []
    if view in ("lebar", "dua", "cu_riki", "cu_gen"): cast += figuran(t)
    if view == "cu_riki":
        for c in cast:
            if c["ch"] == "fg_genesis": c["focus"] = 9; c["dim"] = .6
    if view == "cu_gen":
        for c in cast:
            if c["ch"] == "fg_riki": c["focus"] = 9; c["dim"] = .6
    for c in sorted(cast, key=lambda c: world(pl, (*c["pos"], 0))[2], reverse=True): actor(d, inv, pl, cam, c, t, 5, L, .55)
    if view == "meja_dekat": struk(cx, S, t)
    steam(cx, (-.82, 1.46, .86), 1, 1.2); steam(cx, (-.33, 1.72, .86), 2, .9)
    if view == "lebar": steam(cx, (3.35, 2.2, 1.5), 3, 1.6)
    dust(d, t, 34, 6, (1, .86, .62), .55); return grade(d, t, fi=int(t * 30), con=1.10, sat=1.06, warm=.015, ev=1.28), 0

def _wrap(ph, n=27):
    """bungkus ke baris <= n karakter; dua baris dibuat seimbang (tidak ada satu kata menggantung)"""
    if len(ph) <= n: return [ph]
    L, cur = [], ""
    for w in ph.split():
        if cur and len(cur) + 1 + len(w) > n: L.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    L += [cur] if cur else []
    if len(L) == 2:
        ws = ph.split(); best = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))))
        a_, b_ = " ".join(ws[:best]), " ".join(ws[best:])
        if max(len(a_), len(b_)) <= n + 3: return [a_, b_]
    return L
def _split_long(ph):
    """frasa > 2 baris dibagi rata per kata, agar tidak tersisa satu kata menggantung"""
    ws = ph.split(); k = -(-len(_wrap(ph)) // 2); tot = len(ph); out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(out) < k - 1 and len(" ".join(cur)) >= tot / k - 2: out.append(" ".join(cur)); cur = []
    return out + ([" ".join(cur)] if cur else [])
def chunks(text, a, b):
    """potong per frasa (tanda baca), maks 2 baris x 27 karakter per tampilan"""
    ph = []
    for x in re.findall(r"[^.,?!]+[.,?!]*", text):
        x = x.strip()
        if x: ph += _split_long(x) if len(_wrap(x)) > 2 else [x]
    out, cur = [], ""
    for p_ in ph:
        cand = (cur + " " + p_).strip()
        if cur and (len(_wrap(cand)) > 2 or cur.endswith((".", "?", "!"))): out.append(cur); cur = p_
        else: cur = cand
    if cur: out.append(cur)
    n = sum(len(c) for c in out); t = a; res = []
    for c in out: d_ = (b - a) * len(c) / n; res.append(("\n".join(_wrap(c)), t, t + d_)); t += d_
    return res
def subs(img, S, t):
    for i, w, a, b in S["L"]:
        for c, x0, x1 in chunks(TXT[i], a, b):
            if x0 - .05 <= t < x1 + .05:
                d = ImageDraw.Draw(img, "RGBA"); f = font("subtitle", int(W * .056)); k = eo((t - x0 + .05) / .12)
                d.multiline_text((W / 2, H * .80), c, font=f, fill=(246, 242, 234, int(255 * k)), anchor="mm", align="center", spacing=int(W * .012), stroke_width=max(2, W // 330), stroke_fill=(0, 0, 0, int(215 * k))); return img
    return img
def frame(fi):
    T = fi / 30; S, t, k = where(T); sh = S["shots"]; j = max(i for i in range(len(sh)) if sh[i][1] <= t)
    a, e = draw(S, sh[j][0], t, sh[j][1])
    if t < .35 and k > 0: a = a * ez(t / .35)                      # masuk dari hitam antarsampel
    if S["dur"] - t < .35: a = a * ez((S["dur"] - t) / .35)
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
    if e <= 0: img = subs(img, S, t); d = ImageDraw.Draw(img, "RGBA")
    if e <= 0: d.text((W * .05, H * .045), "RUANG GENESIS", font=font("title", int(W * .028)), fill=(226, 190, 104, 165))
    lk = clamp(min(t - .2, 2.6 - t) / .3)
    if lk > 0: d.text((W * .95, H * .045), f"SAMPEL {k + 1}/5 · {S['label']}", font=font("body", int(W * .024)), fill=(240, 236, 226, int(200 * lk)), anchor="ra")
    if e > 0:
        q = clamp((t - 13.35) / .8)
        d.text((W / 2, H * .40), "RUANG GENESIS", font=font("title", int(W * .085)), fill=(226, 184, 92, int(255 * e)), anchor="mm")
        d.line((W * (.5 - .2 * e), H * .433, W * (.5 + .2 * e), H * .433), fill=(190, 150, 70, int(230 * e)), width=max(2, W // 400))
        for n_, s in enumerate(() if q <= 0 else ("Jangan biarkan kesuksesan membuatmu", "merasa lebih tinggi dari orang lain.", "Sebab kekayaan bisa membangun status,", "tetapi kerendahan hati menunjukkan", "kualitas manusia.")):
            d.text((W / 2, H * (.49 + .033 * n_)), s, font=font("body", int(W * .038)), fill=(242, 238, 228, int(235 * q)), anchor="mm")
        if q > 0: d.text((W / 2, H * .70), "PSIKOLOGI • STRATEGI • KEKUASAAN • PENGARUH • FINANSIAL", font=font("body", int(W * .024)), fill=(214, 178, 98, int(220 * q)), anchor="mm")
        if q > 0: d.text((W / 2, H * .73), "Membedah Sisi Tersembunyi Manusia & Dunia", font=font("body", int(W * .028)), fill=(240, 236, 226, int(200 * q)), anchor="mm")
        z = 1 + .045 * ez(clamp((t - 6.9) / 10.7))            # dorong pelan: kartu judul tidak beku
        if z > 1.001:
            w2, h2 = int(W * z), int(H * z); im2 = img.resize((w2, h2), Image.BICUBIC); img = im2.crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
        if t < 13.3: img = subs(img, S, t)
    return img
def _i(p):
    global W, H
    F.setup(p); W, H = F.W, F.H; F.W, F.H = W, H
def fb(fi):
    import gc, ctypes; b = frame(fi).tobytes(); gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0); return b
if __name__ == "__main__":
    import argparse, subprocess; from multiprocessing import Pool
    ap = argparse.ArgumentParser(); ap.add_argument("--prev", action="store_true"); ap.add_argument("--at"); ap.add_argument("--out"); ap.add_argument("-j", type=int, default=4); ap.add_argument("--dari", type=float, default=0); ap.add_argument("--sampai", type=float, default=0); a = ap.parse_args(); _i(a.prev)
    print("durasi", round(TOTAL, 2), [(s["name"], round(s["dur"], 2)) for s in SEG], flush=True)
    json.dump([dict(name=s["name"], start=float(T0[k]), dur=s["dur"], L=s["L"]) for k, s in enumerate(SEG)], open(P / "build/timeline.json", "w"), indent=1)
    if a.at:
        L = [float(x) for x in a.at.split(",")]
        with Pool(a.j, _i, (a.prev,)) as p: ims = p.map(frame, [int(t * 30) for t in L], 1)
        c = min(6, len(ims)); tw = 330; th = 587; S_ = Image.new("RGB", (c * (tw + 4), -(-len(ims) // c) * (th + 4)))
        for k, im in enumerate(ims): S_.paste(im.resize((tw, th), Image.LANCZOS), ((k % c) * (tw + 4), (k // c) * (th + 4)))
        S_.save(P / "build/sheet.jpg", quality=93); print("sheet")
    else:
        F0 = int(a.dari * 30); N = int((a.sampai or TOTAL) * 30); ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{F.W}x{F.H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
        with Pool(a.j, _i, (a.prev,), maxtasksperchild=10) as p:
            for k, b in enumerate(p.imap(fb, range(F0, N), 2)):
                ff.stdin.write(b)
                if k % 90 == 0: print(k, N, flush=True)
        ff.stdin.close(); ff.wait()
