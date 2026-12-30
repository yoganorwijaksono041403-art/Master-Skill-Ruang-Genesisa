"""EPISODE 1 'Muka Habis Ditagih Utang Negara' — dialog asli utuh. python ep1.py --at .. | --out .. --seg a b | --plan"""
import sampel as V, film as F
from sampel import *
import soundfile as sf
J = json.load(open(P / "ep1/kata.json")); J["R"][1]["w"][4][1:] = [3.03, 3.22]; J["R"][1]["w"][5][1] = 3.22
AU = {}
def wav(k):
    if k not in AU:
        f = P / f"ep1/{k.lower()}.wav"; AU[k] = sf.read(f) if f.exists() else (None, 48000)
        if AU[k][0] is not None and AU[k][0].ndim > 1: AU[k] = (AU[k][0].mean(1), AU[k][1])
    return AU[k]
# ---- urutan dialog: (tokoh, nomor kalimat, jeda sebelum)
SEQ = [("G", 0, 7.1), ("R", 0, 6.7), ("G", 1, 1.75), ("R", 1, .55), ("G", 2, .5), ("R", 2, 1.15), ("G", 3, .45), ("R", 3, .4), ("G", 4, .45), ("R", 4, .7), ("R", 5, .30), ("R", 6, .55), ("R", 7, .85), ("G", 5, 1.35), ("R", 8, .65), ("R", 9, .70)]
LN = {}; WD_ = []; t = 0
for sp, i, gap in SEQ:
    q = J[sp][i]; a, b = q["seg"]; t += gap; LN[sp, i] = (t, t + b - a); WD_ += [(w, t + s, t + e, sp, i) for w, s, e in q["w"]]; t += b - a
END = t; TAIL = END + 4.6
def w(sp, i, word, n=0): return [x for x in WD_ if x[3] == sp and x[4] == i and x[0].lower().strip(",.?!").startswith(word)][n][1]
def L0(sp, i): return LN[sp, i][0]
def L1(sp, i): return LN[sp, i][1]
# ---- lip-sync per bunyi
VIS = dict(a=(1.0, .92), i=(1.12, .30), e=(1.06, .52), o=(.70, .78), u=(.48, .46)); LIP = "mbp"; VF = "vf"
def visem(word):
    s = re.sub(r"[^a-z]", "", word.lower()); s = s.replace("ng", "9").replace("ny", "8"); out = []
    for c in s:
        if c in VIS: out.append((VIS[c], 1.7, 0))
        elif c in LIP: out.append(((.92, 0.), .95, 1))
        elif c in VF: out.append(((.90, .10), .9, 0))
        elif c in "wr": out.append(((.72, .30), .8, 0))
        else: out.append(((.95, .20), .75, 0))
    return out
import re
TR = []
for wd, a, b, sp, i in WD_:
    vs = visem(wd); tot = sum(v[1] for v in vs) or 1; x = a; b = max(b, a + .09)
    for (sh, d, lip) in vs: y = x + (b - a) * d / tot; TR.append((x, y, sh, lip, sp)); x = y
def _rms(k):
    x, sr = wav(k); h = sr // 60; n = len(x) // h; r = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); r = np.clip(r / np.percentile(r[r > .01], 88), 0, 1.15); return np.convolve(r, [.2, .6, .2], "same")
RM = {}
def level(sp, T):
    for (s, i), (a, b) in LN.items():
        if s == sp and a - .02 <= T <= b + .05:
            if wav(sp)[0] is None: return .8 if any(x[3] == sp and x[1] <= T <= x[2] for x in WD_) else 0
            if sp not in RM: RM[sp] = _rms(sp)
            q = (T - a + J[sp][i]["seg"][0]) * 60; return float(np.interp(q, np.arange(len(RM[sp])), RM[sp]))
    return 0
# revisi QC: bentuk mulut dari analisis fonem akustik Rhubarb Lip Sync (MIT, lokal) atas rekaman asli tiap tokoh
RH = {k: json.load(open(P / f"ep1/rhubarb_{k.lower()}.json"))["mouthCues"] for k in ("G", "R") if (P / f"ep1/rhubarb_{k.lower()}.json").exists()}
RHV = dict(A=(.95, 0.), B=(.95, .22), C=(1.06, .55), D=(1.0, .95), E=(.70, .80), F=(.50, .50), G=(.90, .12), H=(.96, .46))
def src_t(sp, T):
    for (s, i), (a, b) in LN.items():
        if s == sp and a - .02 <= T <= b + .05: return T - a + J[sp][i]["seg"][0]
    return None
def rh_shape(sp, T):
    q = src_t(sp, T)
    if q is None or sp not in RH: return "none"
    cs = RH[sp]; lo, hi = 0, len(cs) - 1
    while lo < hi:
        m = (lo + hi) // 2
        if cs[m]["end"] <= q: lo = m + 1
        else: hi = m
    c = cs[lo]
    if c["value"] == "X": return None
    a = RHV.get(c["value"], (.95, .3)); k = clamp((q - c["start"]) / .04)            # transisi 40 md dari bentuk sebelumnya
    if lo > 0 and k < 1:
        p_ = RHV.get(cs[lo - 1]["value"], (.95, 0.)) if cs[lo - 1]["value"] != "X" else (.95, 0.); a = (p_[0] + (a[0] - p_[0]) * k, p_[1] + (a[1] - p_[1]) * k)
    return a
def mulut(sp, T):
    lv = level(sp, T)
    if lv < .07: return None
    r = rh_shape(sp, T)
    if r is None: return None
    if r != "none":
        amp = (.55 if sp == "G" else .62) + (.40 if sp == "G" else .45) * min(1, lv); return (r[0], r[1] * amp)
    ws = [(math.exp(-(((x + y) / 2 - T) / max(.034, (y - x) * .55)) ** 2), sh, lip, x, y) for x, y, sh, lip, s in TR if s == sp and x - .09 < T < y + .09]
    if not ws: return (.95, .12 * min(1, lv))
    for k, sh, lip, x, y in ws:
        if lip and x - .012 <= T <= y + .012: return (.95, 0.)
    n = sum(k for k, *_ in ws); W_ = sum(k * sh[0] for k, sh, *_ in ws) / n; H_ = sum(k * sh[1] for k, sh, *_ in ws) / n; amp = (.38 if sp == "G" else .46) + (.42 if sp == "G" else .50) * min(1, lv)
    return (W_, H_ * amp)
# ---- akting: pose dasar + daftar gestur (mulai, puncak-tahan, selesai, perubahan)
def main_(base, G, T):
    ks = [(-9, base)]
    for t0, up, hold, dn, ch in G: ks += [(t0, dict(base)), (t0 + up, dict(base, **ch)), (t0 + up + hold, dict(base, **ch)), (t0 + up + hold + dn, dict(base))]
    return ks
def pakai(sp):
    def f(q, T):
        m = mulut(sp, T); q["mouth_open"] = 0; q["mouth_shape"] = m; return q
    return f
GB = dict(lean=3, head_tilt=1, look=.55, look_y=0., hand_L=(12, TBL), hand_R=(16.5, TBL))
RB = dict(lean=7.5, head_tilt=5, look=.45, look_y=.1, hand_L=(11, TBL), hand_R=(16, TBL))
def dud(who, keys, d, seed, pos, exk, L, T, sp, prop=None):
    c = seat(who, keys, d, seed, pos, exk, L, T=T); p0 = c["post"]
    def post(p, t):
        p = p0(p, t); p = replace(p, mouth_open=0., mouth_shape=mulut(sp, T))
        if prop: p = replace(p, prop_R=prop)
        return p
    c["post"] = post; return c
def GEN(T, L):
    g = [(L0("G", 1) + .1, .9, 1.6, 1.0, dict(head_tilt=-1)),                                          # sandaran santai
         (w("G", 1, "lihat") - .3, .8, 2.6, 1.1, dict(lean=5.5, head_tilt=3)),                          # condong sekali: "gua lihat muka lu"
         (L0("G", 3) - .2, .8, 2.6, 1.0, dict(head_tilt=-2.5)), (L0("G", 4) - .1, .8, 1.6, 1.2, dict(lean=5)),
         (L0("G", 5) - .3, 1.0, 3.2, 1.4, dict(lean=6, head_tilt=3))]
    ex = [(0, "g_tenang"), (w("G", 1, "habis"), "g_senyum"), (L1("G", 1) + .9, "g_tenang"), (L0("R", 4) + 1, "g_fokus"), (L0("G", 5) - .4, "g_tenang"), (L0("R", 8) + .8, "g_fokus")]
    return dud("fg_genesis", main_(GB, g, T), 1, 3, (-1.10, 1.52), ex, L, T, "G")
def RIK(T, L, hp=False):
    if hp:                                                                                              # sendirian memainkan ponsel, lalu menoleh
        up = L0("R", 0) - .55; b = dict(RB, lean=10, head_tilt=11, look=.3, look_y=.75, hand_L=(12, TBL), hand_R=(12.5, -20.5)); a = T_HP
        ks = [(-9, b), (a + .25, b), (a + 1.0, dict(b, shrug_L=-1.6, shrug_R=-1.6, lean=8.5)), (a + 1.9, dict(b, shrug_L=.6, shrug_R=.6, lean=11)), (a + 2.5, b), (up, b), (up + .5, dict(b, look_y=-.25, look=.75, head_tilt=-1, lean=6.5)), (L1("R", 0) - .6, dict(b, look_y=-.25, look=.75, head_tilt=-1, lean=6.5, hand_R=(12.5, -20.5))), (L1("R", 0) + .5, dict(RB, look_y=-.2, hand_R=(16, TBL)))]
        return dud("fg_riki", ks, -1, 7, (-.10, 1.52), [(0, "lelah"), (up + .15, "r_kaget")], L, T, "R", prop="phone" if T < L1("R", 0) + .1 else None)
    r3, r4, r5, r6, r7, r8, r9 = (L0("R", k) for k in range(3, 10))
    g = [(L0("R", 1), .45, 1.3, 1.0, dict(lean=4, head_tilt=0)),                                       # tertawa dipaksakan: badan naik sekali
         (L0("R", 2) - .5, .8, 1.6, 1.0, dict(look_y=.6, head_tilt=9)),                                  # menunduk saat menyebut hubungan
         (r3 + 1.2, .7, 1.2, 1.0, dict(shrug_L=-1.5, shrug_R=-1.5, look_y=.35)),
         (w("R", 4, "tuntutan") - .45, .6, 1.5, .9, dict(hand_R=(20.5, -20), look_y=0)),                 # satu gestur: "tuntutan hidup"
         (r6 - .1, .7, 1.3, .9, dict(hand_L=(6, -17.5), lean=8.5)),                                      # tangan ke dada: "gua baru dua tahun kerja"
         (r7 - .2, 1.1, 2.6, 1.2, dict(look_y=.75, head_tilt=11, lean=10)),                              # menatap meja
         (w("R", 8, "ekspektasinya") - .4, .6, 1.4, .9, dict(hand_R=(20, -21), hand_L=(15, -18))),
         (r9 - .1, .5, .9, .8, dict(hand_R=(19.5, -21), head_tilt=2, lean=6)),                           # "Gimana ceritanya, Bro?"
         (w("R", 9, "sementara") - .3, 1.2, 9, 1.0, dict(look_y=.7, head_tilt=11, lean=10.5, shrug_L=1.2, shrug_R=1.2))]
    ex = [(0, "r_kaget"), (L0("R", 1), "tersenyum"), (w("R", 1, "cuma") - .2, "lelah"), (r3 + 1.0, "kecewa"), (r4, "khawatir"), (r6 - .1, "kecewa"), (r7 - .2, "sedih"), (L0("G", 5) + 1.0, "r_simak"), (r8, "khawatir"), (r9 - .1, "putus_asa"), (w("R", 9, "sementara") - .2, "sedih")]
    return dud("fg_riki", main_(RB, g, T), -1, 7, (-.10, 1.52), ex, L, T, "R")
# ---- shot
c_ = lambda x: x - .10
T_KAS = L0("G", 0) - 1.9; T_HP = L1("G", 0) + 1.0; T_POV = T_HP + 2.75
MU = w("R", 4, "umur"); SHOTS = [
 ("luar", 0), ("kasir", T_KAS), ("riki_hp", T_HP), ("pov", T_POV), ("riki_hp", L0("R", 0) - .75), ("lebar", L0("G", 1) - 1.45), ("cg2", w("G", 1, "lu") - .25), ("dua", L0("R", 1) - .2), ("cr2", w("R", 1, "cuma") - .25),
 ("cg2", L0("G", 2) - .18), ("cr2", L0("R", 2) - .5), ("dua", L0("G", 3) - .2), ("cr2", w("R", 3, "gua") - .3), ("cu_gen", L0("G", 4) - .2), ("cu_riki", L0("R", 4) - .35), ("garis", MU - .1), ("tuntut", L0("R", 5) - .15),
 ("cr2", L0("R", 6) - .12), ("m_kantor", w("R", 6, "harusnya") - .15), ("m_baca", w("R", 6, "nambah") - .12), ("m_relasi", w("R", 6, "memperluas") - .12), ("cu_riki", L0("R", 7) - .2), ("cu_gen", L0("G", 5) - .6), ("cr2", L0("R", 8) - .3),
 ("ortu", w("R", 8, "orang") - .15), ("fondasi", w("R", 8, "sedangkan") - .15), ("dua", w("R", 8, "ekspektasinya") - .2), ("cr2", L0("R", 9) - .2), ("jadi", w("R", 9, "mereka") - .12), ("tutup", w("R", 9, "sementara") - .15)]
SF = {"m_kantor": .24, "ortu": .4, "garis": .4, "tuntut": .5, "fondasi": .4, "jadi": .4, "kasir": .5, "tutup": .3, "m_baca": .24, "m_relasi": .24}
SF_OUT = {"m_relasi": .24, "tuntut": .4, "fondasi": .3}
EPL = dict(lebar="e_lebar", dua="e_dua", cu_riki="e_cu_riki", cu_gen="e_cu_gen", riki_hp="e_cu_riki", cr2="e_cr2", cg2="e_cg2", tutup="e_cr2", kasir="e_kasir", pov="hp")
_W = {}
def warp1(n, pl, cam):                      # kamera diam: simpan hasil warp
    k = (n, round(cam.tx, 4), round(cam.ty, 4), round(cam.tz, 4), round(cam.s, 5))
    if _W.get("k") != k: _W["k"] = k; _W["v"] = warp(pl, cam)
    d, i = _W["v"]; return d.copy(), i
def layar(T, u):
    """isi layar ponsel: tabungan (angka disembunyikan) lalu iklan rumah"""
    w0, h0 = 690, 1470; im = Image.new("RGB", (w0, h0), (13, 17, 26)); d = ImageDraw.Draw(im); f = lambda n, s: font(n, s); d.text((50, 36), "21.04", font=f("body", 40), fill=(220, 225, 235)); d.rounded_rectangle((590, 42, 640, 68), 6, outline=(220, 225, 235), width=3)
    d.text((50, 150), "Tabungan Nikah", font=f("subtitle", 62), fill=(245, 245, 248)); d.rounded_rectangle((40, 270, 650, 560), 36, fill=(28, 40, 66)); d.text((80, 310), "Saldo", font=f("body", 44), fill=(160, 175, 205)); d.text((80, 385), "Rp ••••••••", font=f("subtitle", 78), fill=(255, 255, 255))
    for k, (n, p) in enumerate((("Uang muka rumah", .07), ("Kendaraan", .12), ("Biaya nikah", .16))): y = 640 + k * 210; d.rounded_rectangle((40, y, 650, y + 175), 28, fill=(22, 27, 38)); d.text((76, y + 24), n, font=f("body", 46), fill=(232, 235, 242)); d.rounded_rectangle((76, y + 112, 614, y + 132), 10, fill=(50, 58, 76)); d.rounded_rectangle((76, y + 112, 76 + 538 * p, y + 132), 10, fill=(226, 184, 92))
    k = eo(clamp((u - 1.05) / .45))
    if k > 0:
        yy = int(h0 * (1 - k * .62)); ad = Image.new("RGB", (w0, 960), (238, 234, 226)); a = ImageDraw.Draw(ad); g = cv2.imread(str(P / "garis/070.png"))[:, :, ::-1]; h_, w_ = g.shape[:2]; g = Image.fromarray(np.clip(g[int(h_ * .33):int(h_ * .72)].astype(np.float32) * 1.7, 0, 255).astype(np.uint8)); g = g.resize((w0, int(w0 * g.height / g.width))).crop((0, 0, w0, 480)); ad.paste(g, (0, 0)); a.rectangle((0, 0, 170, 54), fill=(190, 40, 36)); a.text((26, 2), "IKLAN", font=f("subtitle", 36), fill=(255, 255, 255)); a.text((44, 515), "RUMAH IMPIAN", font=f("subtitle", 88), fill=(28, 28, 32)); a.text((44, 640), "Usia muda, saatnya punya!", font=f("body", 48), fill=(70, 70, 76)); a.rounded_rectangle((44, 745, 646, 855), 30, fill=(190, 40, 36)); a.text((345, 798), "CICIL SEKARANG", font=f("subtitle", 52), fill=(255, 255, 255), anchor="mm"); im.paste(ad, (0, yy))
    return np.asarray(im, np.float32) / 255
def tempel(cx, img, c, a, w_, h_, k=.95):
    ca, sa = math.cos(a), math.sin(a); n = (0, -sa, ca); pts = [cx.P((c[0] + sx * w_ / 2, c[1] + sy * h_ / 2 * ca + n[1] * .0095, c[2] + sy * h_ / 2 * sa + n[2] * .0095))[:2] for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; hh, ww = img.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (ww, 0), (ww, hh), (0, hh)]), np.float32(pts)); s = cv2.warpPerspective(img, M, (W, H), flags=cv2.INTER_AREA); m = cv2.warpPerspective(np.ones((hh, ww), np.float32), M, (W, H)); old = cx.d.mean(2); m = m * np.clip((old - .16) / .22, 0, 1); m = cv2.GaussianBlur(m, (0, 0), .8)[..., None]; cx.d[:] = cx.d * (1 - m) + s * k * m
def judul(cx, T):
    k = clamp((T - 1.7) / .3) * clamp((T_KAS - .5 - T) / .4)
    if k <= 0: return
    fl = 1 if T > 2.4 else (.25 + .75 * (int(T * 17) % 3 != 0)); S_ = 1.0; lay = Image.new("L", (W, H)); d = ImageDraw.Draw(lay); y = H * .075
    d.text((W / 2, y), "UMUR 20-AN,", font=font("title", int(W * .088)), fill=255, anchor="mm"); d.text((W / 2, y + W * .098), "TUNTUTAN USIA 40", font=font("title", int(W * .072)), fill=255, anchor="mm"); d.line((W * .30, y + W * .158, W * .70, y + W * .158), fill=200, width=max(2, W // 400)); d.text((W / 2, y + W * .192), "EPISODE 1", font=font("body", int(W * .036)), fill=235, anchor="mm")
    m = np.asarray(lay, np.float32) / 255; sm = cv2.resize(m, (W // 4, H // 4)); g = cv2.resize(cv2.GaussianBlur(sm, (0, 0), W / 4 * .012) * .8 + cv2.GaussianBlur(sm, (0, 0), W / 4 * .04) * .9, (W, H)); cx.d += g[..., None] * np.array((1, .55, .18), np.float32) * .75 * k * fl; mm = m[..., None] * k; cx.d[:] = cx.d * (1 - mm) + np.array((1, .90, .68), np.float32) * (.55 + .45 * fl) * mm
def mobil3(d, pl, cam, T):
    """mobil 3D melintas dekat kamera (posisi sama dengan sumber suara di audio1.py)"""
    j = json.load(open(P / "mobil/i.json")); x = -3.8 + T * 5.2
    if not j["x0"] <= x <= j["x1"]: return
    q = (x - j["x0"]) / (j["x1"] - j["x0"]) * (j["n"] - 1); i = int(round(q)); im = cv2.imread(str(P / f"mobil/{i:03d}.png"), -1); im = im.astype(np.float32) / (65535 if im.dtype == np.uint16 else 255); a = im[..., 3]; rgb = im[..., 2::-1]
    c = pl[2]; k = c["w"] / im.shape[1]; xi = j["x0"] + (j["x1"] - j["x0"]) * i / (j["n"] - 1); p1 = world(pl, (x, -5.2, .6)); p0 = world(pl, (xi, -5.2, .6)); f = c["f"]; Z = float(p1[2]); src = (c["cx"] + f * p0[0] / p0[2], c["cy"] - f * p0[1] / p0[2]); dst = cam.out(*p1); m = f / float(p0[2]); sc = dst[2] / m
    M = np.float32([[k * sc, 0, dst[0] - src[0] * sc], [0, k * sc, dst[1] - src[1] * sc]]); a = cv2.warpAffine(a, M, (W, H)); rgb = cv2.warpAffine(rgb, M, (W, H)); b = max(3, int(W * .055)) | 1; a = cv2.blur(a, (b, 1)); rgb = cv2.blur(rgb, (b, 1)); d[:] = d * (1 - a[..., None]) + (rgb * .45 + rgb.mean(2, keepdims=True) * .30)
_T = []
def tun(cam):
    if not _T:
        for k in range(6): d = P / f"plates/tun{k}/plate.png"; d = d if d.exists() and (P / f"plates/tun{k}/depth.npy").exists() else P / f"plates_prev/tun{k}/plate.png"; _T.append(cv2.imread(str(d))[:, :, ::-1].astype(np.float32) / 255)
    return _T
def gr3(i, T, L, act):
    a, j = gimg(int(i)); b, _ = gimg(min(83, int(i) + 1)); d = np.clip(a * (1 - i % 1) + b * (i % 1), 0, 1); M = np.array(j["M"]); f = j["f"] * W / j["w"]
    class C2: pass
    c = C2(); c.tz = c.tx = c.ty = 0; c.f, c.s = f, 1.0; c.out = lambda x, y, z: (W / 2 + f * x / z, H / 2 - f * y / z, f / z); pl = (None, None, None, M, np.linalg.inv(M))
    if act: actor(d, None, pl, c, act, L, 4, dict(key=(1.0, .82, .6), amb=(.22, .24, .32), rim=(1, .75, .45), refl=.3), .7)
    dust(d, T, 90, 5, (1, .85, .6), 1.0); return grade(d, T, fi=int(T * 30), con=1.1, sat=1.05)
def diam_(who, x, y, ex, d=1, act="diam", **k): return dict(ch=who, pos=(x, y), act=act, t0=-3, ex=ex, prm=dict(direction=d, energy=.0, secondary=False), **k)
def draw(n, T, t0, t1):
    t = T - t0; u = clamp(t / (t1 - t0)); e = ez(u) * .5 + u * .5
    if n == "garis": return gr3(u * 83, T, t + .01, dict(ch="fg_riki", pos=(.15, 1.1), act="walk", t0=-2, ex="lelah", seed=3, prm=dict(direction=1, view="back"), path=[(0, .1, .3), (3.4, .1, 2.6)], hgt=.72))
    if n == "fondasi": return gr3(3 + 9 * e, T, t + .01, dict(ch="fg_riki", pos=(.35, 1.35), act="diam", t0=-3, ex="lelah", seed=3, prm=dict(direction=1, view="back", energy=0), hgt=.72))
    if n == "jadi": return gr3(58 + 25 * e, T, t, None)
    cx = Cx(); cx.T, cx.t = T, t
    if n == "tuntut":
        P_ = tun(None); on = [clamp((T - w("R", 5, x)) / .10) for x in ("sukses", "rumah", "kendaraan", "penghasilan", "mapan")]; pn = "tun0" if (P / "plates/tun0/depth.npy").exists() else None
        s = P_[0] ** 2.2 * 1.25
        for k, o in enumerate(on):
            if o > 0: dt = T - w("R", 5, ("sukses", "rumah", "kendaraan", "penghasilan", "mapan")[k]); s = s + P_[k + 1] ** 2.2 * o * (1 + .7 * math.exp(-dt * 7))
        im = np.clip(1 - np.exp(-1.3 * s), 0, 1) ** (1 / 2.2); p0 = plate("tun0"); pl = (im.astype(np.float32), *p0[1:]); cam = Cam(pl[2], tz=-.15 + .75 * e, ty=.02 + .16 * e); d, inv = warp(pl, cam); d = d.copy()
        actor(d, inv, pl, cam, dict(ch="fg_riki", pos=(.05, .55), act="diam", t0=-3, seed=3, ex="lelah", prm=dict(view="back", energy=0, direction=1)), t, 5, dict(key=(1, .82, .6), amb=(.16, .18, .25), rim=(1, .78, .5), refl=.25), .7); dust(d, T, 80, 5, (1, .86, .62), .9); return grade(d, T, fi=int(T * 30), con=1.08, sat=1.06, ev=1.1)
    pn = EPL.get(n, {"luar": "luar", "m_kantor": "kantor_siang", "m_baca": "kamar_dekat", "m_relasi": "taman", "ortu": "teras"}.get(n)); pl = plate(pn)
    push = lambda a, b, s=0., d_=None: a + (b - a) * ez(clamp((t - s) / (d_ or max(1, t1 - t0 - s))))
    mv = dict(luar=dict(tz=.1 + 1.5 * e, tx=.25 - .3 * e), kasir=dict(tz=.15 + .08 * e, tx=-.14 - .10 * e), lebar=dict(tz=.60 + .28 * e, tx=.02 - .06 * e, ty=-.02, zoom=1.12), pov=dict(tz=.012 * e), cu_gen=dict(tz=.06), dua=dict(tz=.16), cu_riki=dict(tz=.10), m_kantor=dict(tz=.5 + .15 * e), m_baca=dict(tz=.1 + .1 * e), m_relasi=dict(tz=.5 + .15 * e), ortu=dict(tz=.4 + .35 * e), cg2=dict(), cr2=dict(), riki_hp=dict(tz=.10), tutup=dict(tz=push(0, .16, 0, 5)))[n]
    if n == "cu_riki" and T > L0("R", 7) - .3: mv = dict(tz=push(.10, .42))                                     # satu-satunya push-in emosional
    cam = Cam(pl[2], **mv); d, inv = warp1(n, pl, cam); cx.d, cx.inv, cx.pl, cx.cam = d, inv, pl, cam; cx.P = lambda p: (lambda q: cam.out(*q))(world(pl, p)); L = WARMK
    def put(cs, L_, sb=.55):
        for c in sorted(cs, key=lambda c: world(pl, (*(c["pos"] if not c.get("path") else c["path"][-1][1:]), 0))[2], reverse=True): actor(d, inv, pl, cam, c, t, 5, L_, sb)
    if n == "luar":
        LL = dict(key=(1.0, .72, .44), amb=(.20, .22, .30), rim=(1.0, .66, .34), dir=(-.1, .7, -.4), refl=.35); mist(d, T, .05); put([dict(ch="fg_genesis", pos=(-2.6, -1.1), act="walk", t0=-2, ex="g_tenang", seed=3, prm=dict(direction=1), path=[(-.5, -3.3, -1.05), (T_KAS + .3, 1.55, -.62)]), dict(ch="ll_karyawati", pos=(2.4, -2.3), act="umbrella", ex="tenang", seed=5, prm=dict(direction=-1), dim=.75), dict(ch="ll_teman1", pos=(-2.2, 1.55), act="diam", ex="tenang", seed=8, prm=dict(energy=0), dim=.7)], LL)
        for v, off, col in ((5.2, 1.0, (1, .9, .7)), (-4.4, 9.5, (1, .22, .14))):
            x = -9 + ((T + off) * abs(v)) % 26; x = x if v > 0 else -x; [glow(d, cx.P((x + q, -5.2, .05))[0], cx.P((x + q, -5.2, .05))[1], W * .10, col, .28) for q in (-.6, .6)]
        mobil3(d, pl, cam, T); rain(d, T, 260, .8); judul(cx, T); return grade(d, T, fi=int(T * 30), con=1.10, sat=1.06, ev=1.22)
    if n == "kasir":
        a = L0("G", 0); g = main_(dict(lean=1, head_tilt=1, look=.5, look_y=0.), [], T); mv_ = 1.75  # revisi QC: gestur "bayar" dihapus (IK tampak depan memaksa siku menyayap; tidak dibutuhkan cerita)
        def pg(p, tt):
            if t < mv_: return replace(p, mouth_open=0., mouth_shape=None)
            q = acting(g, T, 3, 1); k = ez(clamp((T - L1("G", 0) - .15) / .7)); q["look"] = q["look"] * (1 - k) - .9 * k; q["head_tilt"] = q["head_tilt"] - 2 * k; hr = q.pop("hand_R", p.hand_R); return replace(p, mouth_open=0., mouth_shape=mulut("G", T), hand_R=hr if T > w("G", 0, "langsung") - .3 and T < w("G", 0, "langsung") + 3 else p.hand_R, fx=(), **q)
        fig = [c for c in figuran(T) if c["ch"] == "fg_barista"]; br = fig[0]; pb = br["post"]; k_ = clamp((T - a - 3.0) / .8); br["focus"] = 1.2; br["post"] = lambda p, tt: replace(pb(p, tt), look_y=-.1, look=-.5, head_tilt=3 + 5 * math.sin(math.pi * clamp((T - L1("G", 0) - .1) / .9)), hand_R=(6, -15.5))
        ge = dict(ch="fg_genesis", pos=(1.68, 1.42), act="walk", t0=-3, ex=[(0, "g_tenang")], seed=3, prm=dict(direction=1, energy=.0), path=[(0, .8, .35), (mv_, 1.68, 1.42)], acts=[(mv_, "diam")], post=pg); put([ge, br], L); steam(cx, (3.35, 2.2, 1.5), 3, 1.6)
    elif n == "pov": tempel(cx, layar(T, t), (-.30, 1.34, .93), math.radians(52), .138, .294)
    elif n in ("m_kantor", "m_baca", "m_relasi", "ortu"):
        D_ = dict(key=(1.05, 1, .95), amb=(.42, .44, .48), rim=(.8, .85, 1), dir=(-.3, .7, .6))
        if n == "m_kantor": put([diam_("ll_bos", .50, 0, "serius", -1, seed=4, post=lambda p, tt: replace(p, hand_R=(-13 - 0 * tt, -25), look=-.4)), diam_("fg_riki", -.48, 0, "fokus", 1, seed=9), diam_("ll_karyawati", -1.7, 2.8, "tenang", 1, seed=5, focus=1.5)], D_)
        elif n == "m_baca": put([dict(ch="fg_riki", pos=(-.22, 0), act="membaca", t0=-3, ex="fokus", seed=9, prm=dict(energy=0))], dict(D_, key=(1.1, .85, .6), amb=(.28, .32, .45)))
        elif n == "m_relasi":       # revisi QC: jabat tangan tampak samping, kedua telapak bertemu di tengah (tidak menembus badan)
            def jabat(f):
                def post(p, _):
                    sh_ = .9 * math.sin(clamp(t / 1.2) * math.pi * 4) * (1 - clamp((t - 1.2) / .3))
                    return replace(p, fx=(), view="side", facing=f, hands_local=False, hand_R=(18 * f, -11.5 + sh_), bend_R=-f, hand_L=(-2 * f, -1), expression="tersenyum")
                return post
            put([dict(ch="fg_riki", pos=(-.36, 0), act="diam", t0=-2, ex="tersenyum", seed=9, prm=dict(direction=1, energy=0), post=jabat(1)), dict(ch="ll_teman1", pos=(.36, 0), act="diam", t0=-2, ex="tersenyum", seed=4, prm=dict(direction=-1, energy=0), post=jabat(-1))], D_)
        else: put([diam_("ll_tua", -.36, .95, "tenang", 1, seed=4), diam_("ll_ibu", .36, .95, "tenang", -1, seed=6)], dict(D_, key=(1.15, 1.0, .82)), .6)
        dust(d, T, 34, 6, (1, .86, .62), .5); return grade(d, T, fi=int(T * 30), con=1.08, sat=.98, warm=.02, ev=1.08)
    else:
        outside(cx, 1.0 if n == "lebar" else .85); alone = n == "riki_hp"; cast = [RIK(T, L, hp=alone)] + ([] if alone else [GEN(T, L)]) + figuran(T)
        if n in ("cr2", "cu_riki", "tutup"): cast[1].update(focus=9, dim=.6)
        if n in ("cg2", "cu_gen"): cast[0].update(focus=9, dim=.6)
        if n in ("cr2", "tutup"): cast.pop(1)
        if n == "cg2": cast.pop(0)
        if n == "lebar": cast[1]["t0"] = .0 if t < 1.1 else -20                                                   # Genesis menarik kursi lalu duduk
        put(cast, L); steam(cx, (-.33, 1.72, .86), 2, .9)
        if n == "lebar": steam(cx, (3.35, 2.2, 1.5), 3, 1.6)
    dust(d, T, 34, 6, (1, .86, .62), .55); return grade(d, T, fi=int(T * 30), con=1.10, sat=1.06, warm=.015, ev=1.28)
# ---- subtitle: potongan maksimal 4 kata mengikuti tanda baca
CKS = []; k0 = 0
for i, x in enumerate(WD_):
    brk = i + 1 == len(WD_) or (x[3], x[4]) != (WD_[i + 1][3], WD_[i + 1][4]) or x[0][-1] in ".?!" or (x[0][-1] == "," and i - k0 >= 1) or i - k0 >= 3 or sum(len(y[0]) + 1 for y in WD_[k0:i + 2]) > 25
    if brk: CKS.append((k0, i + 1)); k0 = i + 1
V.WD = [(x[0], x[1], x[2]) for x in WD_]; V.CK = CKS
def frame(fi):
    T = fi / 30; B = [s[1] for s in SHOTS] + [TAIL]; i = max(k for k in range(len(SHOTS)) if B[k] <= T); a = draw(SHOTS[i][0], T, B[i], B[i + 1])
    xf = lambda k: SF.get(SHOTS[k][0], SF_OUT.get(SHOTS[k - 1][0], 0)) if 0 < k < len(SHOTS) else 0
    if xf(i) and T - B[i] < xf(i) / 2: u = ez(.5 + (T - B[i]) / xf(i)); a = draw(SHOTS[i - 1][0], T, B[i - 1], B[i]) * (1 - u) + a * u
    elif xf(i + 1) and B[i + 1] - T < xf(i + 1) / 2: u = ez(.5 - (B[i + 1] - T) / xf(i + 1)); a = a * (1 - u) + draw(SHOTS[i + 1][0], T, B[i + 1], B[i + 2]) * u
    if T < .5: a = a * ez(T / .5)
    e = ez((T - (END + 1.5)) / .7)
    if e > 0: a = cv2.GaussianBlur(a, (0, 0), 1 + 13 * e * W / 1080) * (1 - .84 * e)
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); img = V.subs(img, T); d = ImageDraw.Draw(img, "RGBA")
    if e <= 0 and T > T_KAS - .4: d.text((W * .05, H * .045), "RUANG GENESIS", font=font("title", int(W * .028)), fill=(226, 190, 104, 165))
    else: A = int(255 * e); d.text((W / 2, H * .43), "BERSAMBUNG", font=font("title", int(W * .082)), fill=(226, 184, 92, A), anchor="mm"); d.line((W * (.5 - .2 * e), H * .463, W * (.5 + .2 * e), H * .463), fill=(190, 150, 70, A), width=max(2, W // 400)); d.text((W / 2, H * .488), "Episode 2: Memanen yang Belum Ditanam", font=font("body", int(W * .036)), fill=(242, 238, 228, A), anchor="mm"); d.text((W / 2, H * .56), "RUANG GENESIS", font=font("title", int(W * .034)), fill=(226, 184, 92, A), anchor="mm")
    if e > 0:                       # revisi QC: kartu akhir didorong pelan (sebelumnya beku 3 dtk)
        z = 1 + .04 * clamp((T - (TAIL - 3.4)) / 3.4)
        if z > 1.001: w2, h2 = int(W * z), int(H * z); im2 = img.resize((w2, h2), Image.BICUBIC); img = im2.crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
    return img
def _i(p): 
    global W, H
    V._i(p); W, H = F.W, F.H; cv2.setNumThreads(1)
def fb(fi):
    import gc, ctypes; b = frame(fi).tobytes(); gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0); return b
if __name__ == "__main__":
    import argparse, subprocess; from concurrent.futures import ProcessPoolExecutor as PX
    ap = argparse.ArgumentParser(); ap.add_argument("--prev", action="store_true"); ap.add_argument("--plan", action="store_true"); ap.add_argument("--at"); ap.add_argument("--out"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--seg", type=int, nargs=2); ap.add_argument("-j", type=int, default=4); a = ap.parse_args()
    if a.plan:
        B = [s[1] for s in SHOTS] + [TAIL]
        for k, s in enumerate(SHOTS): print(f"{k:2d} {s[0]:9s} {B[k]:7.2f} {B[k+1]-B[k]:5.2f}")
        print("total", round(TAIL, 1)); sys.exit()
    _i(a.prev)
    if a.at:
        if a.at == "all": B = [s[1] for s in SHOTS] + [TAIL]; L_ = [B[k] + .62 * (B[k + 1] - B[k]) for k in range(len(SHOTS))]
        else: L_ = [float(x) for x in a.at.split(",")]
        with PX(a.j, initializer=_i, initargs=(a.prev,)) as p: ims = list(p.map(frame, [int(t * 30) for t in L_]))
        c = min(8, len(ims)); tw, th = 250, 444; S_ = Image.new("RGB", (c * (tw + 4), -(-len(ims) // c) * (th + 4)))
        for k, im in enumerate(ims): S_.paste(im.resize((tw, th), Image.LANCZOS), ((k % c) * (tw + 4), (k // c) * (th + 4)))
        S_.save(P / "build/sheet.jpg", quality=93)
    else:
        n0, n1 = a.seg or (0, int(TAIL * 30)); n1 = min(n1, int(TAIL * 30)); st = 30 // a.fps; ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{F.W}x{F.H}", "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
        with PX(a.j, initializer=_i, initargs=(a.prev,)) as p:
            for b in p.map(fb, range(n0, n1, st), chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); ff.wait()
