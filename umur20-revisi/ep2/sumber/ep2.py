"""EPISODE 2 'Memanen yang Belum Ditanam' — dialog asli utuh. python ep2.py --at .. | --out .. --seg a b | --plan"""
import sampel as V, film as F
from sampel import *
import soundfile as sf
from PIL import ImageFont
J = json.load(open(P / "ep2/kata.json"))
AU = {}
def wav(k):
    if k not in AU:
        f = P / f"ep2/{k.lower()}.wav"; AU[k] = sf.read(f) if f.exists() else (None, 48000)
        if AU[k][0] is not None and AU[k][0].ndim > 1: AU[k] = (AU[k][0].mean(1), AU[k][1])
    return AU[k]
# ---- urutan dialog: (tokoh, nomor kalimat, jeda sebelum)
SEQ = [("G", 0, .75), ("R", 0, 2.1), ("G", 1, .6), ("R", 1, 2.9), ("G", 2, .85), ("G", 3, .6), ("G", 4, .8), ("R", 2, 1.05), ("G", 5, .8), ("G", 6, .6), ("G", 7, .75), ("G", 8, .85)]
LN = {}; WD_ = []; t = 0
for sp, i, gap in SEQ:
    q = J[sp][i]; a, b = q["seg"]; t += gap; LN[sp, i] = (t, t + b - a); WD_ += [(w, t + s, t + e, sp, i) for w, s, e in q["w"]]; t += b - a
END = t; KARTU = END + 3.5; TAIL = KARTU + 3.3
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
        elif c == "w": out.append(((.60, .30), .8, 0))
        else: out.append(((.97, None), .62, 0))              # lidah saja: bibir mengikuti vokal di sekitarnya
    vk = [i for i, o in enumerate(out) if o[0] in VIS.values()]
    for i, o in enumerate(out):
        if o[0][1] is None: nb = min(vk, key=lambda j: abs(j - i)) if vk else None; v_ = out[nb][0] if nb is not None else (1, .4); out[i] = ((.45 * .97 + .55 * v_[0], .20 + .52 * v_[1]), o[1], 0)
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
    if sp == "x": return 0
    for (s, i), (a, b) in LN.items():
        if s == sp and a - .02 <= T <= b + .05:
            if wav(sp)[0] is None: return .8 if any(x[3] == sp and x[1] <= T <= x[2] for x in WD_) else 0
            if sp not in RM: RM[sp] = _rms(sp)
            q = (T - a + J[sp][i]["seg"][0]) * 60; return float(np.interp(q, np.arange(len(RM[sp])), RM[sp]))
    return 0
# ---- revisi v2: bentuk mulut per FONEM dari audio (Rhubarb Lip Sync 1.13, MIT; recognizer phonetic)
# A = M/B/P (tertutup), B = konsonan (celah), C = E/I (terbuka sedang), D = A (terbuka lebar), E = O (bulat), F = U/W (kecil bulat),
# G = F/V, H = L, X = diam. Lebar & tinggi relatif bentuk dasar rig; X saat masih ada suara = bibir tertutup.
RH = {k: json.load(open(P / f"ep2/rhubarb_{k.lower()}.json"))["mouthCues"] for k in ("G", "R") if (P / f"ep2/rhubarb_{k.lower()}.json").exists()}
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
    c = cs[lo]; v = c["value"]
    if v == "X": return None
    cur = RHV.get(v, (.95, .22))
    if lo > 0 and q - c["start"] < .04 and cs[lo - 1]["value"] != "X":          # transisi 40 ms dari bentuk sebelumnya
        pv = RHV.get(cs[lo - 1]["value"], cur); u = (q - c["start"]) / .04; cur = (pv[0] + (cur[0] - pv[0]) * u, pv[1] + (cur[1] - pv[1]) * u)
    return cur
def mulut(sp, T):
    L_ = [_mulut(sp, T + k) for k in (-.030, -.015, 0, .015, .030)]; K = [x for x in L_ if x]
    if not K: return None
    return (sum(x[0] for x in K) / len(K), 0. if any(x and x[1] == 0 for x in L_[1:4]) else sum((x or (0, 0))[1] for x in L_) / 5)
def _mulut(sp, T):
    lv = level(sp, T)
    if lv < .07: return None
    r = rh_shape(sp, T)
    if r is None: return (.95, 0.)
    if r != "none":
        amp = (.38 if sp == "G" else .46) + (.42 if sp == "G" else .50) * min(1, lv); return (r[0], r[1] * amp)
    ws = [(math.exp(-(((x + y) / 2 - T) / max(.034, (y - x) * .55)) ** 2), sh, lip, x, y) for x, y, sh, lip, s in TR if s == sp and x - .09 < T < y + .09]
    if not ws: return (.95, .12 * min(1, lv))
    for k, sh, lip, x, y in ws:
        if lip and x - .012 <= T <= y + .012: return (.95, 0.)
    n = sum(k for k, *_ in ws); W_ = sum(k * sh[0] for k, sh, *_ in ws) / n; H_ = sum(k * sh[1] for k, sh, *_ in ws) / n; amp = (.38 if sp == "G" else .46) + (.42 if sp == "G" else .50) * min(1, lv)
    return (W_, H_ * amp)
CH.EXPRESSIONS['terkejut_h'] = CH.X(CH.E(-.9, 4.6, -.5), mouth='o'); CH.EXPRESSIONS['r_fokus'] = CH.X(CH.E(.35, 2.5, .1)); CH.EXPRESSIONS['b_ramah'] = CH.X(CH.E(-.2, 2.7, .05), mouth='smile')
JR = CH.JARI
def campur(a, b, k): return tuple(tuple(x + (y - x) * k for x, y in zip(p, q)) for p, q in zip(a, b))
def jari(h, dasar="meja"):
    """bentuk jari menurut posisi tangan: pangkuan -> meja/cangkir -> gestur terbuka (berubah halus)"""
    y = h[1]; ss = lambda a, b: (lambda u: u * u * (3 - 2 * u))(clamp((y - a) / (b - a))); return campur(campur(JR["pangku"], JR[dasar], ss(-9, -14)), JR["buka"], ss(-20.8, -23.5))
# ---- akting: pose dasar + daftar gestur (mulai, puncak-tahan, selesai, perubahan)
def main_(base, G, T):
    ks = [(-9, base)]
    for t0, up, hold, dn, ch in G: ks += [(t0, dict(base)), (t0 + up, dict(base, **ch)), (t0 + up + hold, dict(base, **ch)), (t0 + up + hold + dn, dict(base))]
    return ks
def pakai(sp):
    def f(q, T):
        m = mulut(sp, T); q["mouth_open"] = 0; q["mouth_shape"] = m; return q
    return f
GB = dict(lean=2.5, head_tilt=1, look=.55, look_y=0., hand_L=V.LAP, hand_R=(15, TBL))
RB = dict(lean=6.5, head_tilt=4, look=.45, look_y=.1, hand_L=V.LAP, hand_R=(12.5, TBL - .5))        # tangan di cangkir
def dud(who, keys, d, seed, pos, exk, L, T, sp, prop=None):
    c = seat(who, keys, d, seed, pos, exk, L, T=T); p0 = c["post"]
    def post(p, t):
        p = p0(p, t); p = replace(p, mouth_open=0., mouth_shape=mulut(sp, T)); ds = "gelas" if who == "fg_riki" else "meja"
        p = replace(p, fingers_L=JR["genggam"] if prop and d < 0 else jari(p.hand_L, ds), fingers_R=JR["genggam"] if prop and d > 0 else jari(p.hand_R, ds))
        if prop: p = replace(p, **({'prop_L': prop} if d < 0 else {'prop_R': prop}))
        return p
    c["post"] = post; return c
def GEN(T, L):
    G1, G4 = L0("G", 1), L0("G", 4)
    g = [(L0("G", 0) + .5, 1.0, 1.7, 1.2, dict(lean=5.5, head_tilt=3)),                                    # condong sekali: menangkap inti keluhan Riki
         (w("G", 1, "kopi") - .2, .7, 1.6, 1.0, dict(head_tilt=-2, look=.45)),                             # datar, melirik meja kosong
         (L1("G", 1) + .55, .35, .9, .7, dict(look=.05, head_tilt=-1)),                                     # truk lewat: hanya mata yang bergeser
         (w("G", 2, "dua") - .35, .65, 1.25, .9, dict(hand_R=(17, -24), lean=4)),                          # satu gestur: "dua hal yang harus dipisahkan"
         (w("G", 4, "itu") - .5, .8, 1.9, 1.1, dict(lean=6, head_tilt=3)),
         (L0("G", 5) - .05, .35, .25, .45, dict(look=.22)),                                                 # satu gelengan kecil: "nggak bilang begitu"
         (L0("G", 7) - .2, .9, 2.8, 1.2, dict(lean=5, head_tilt=2))]
    ex = [(0, "g_senyum"), (L0("G", 0) + .5, "g_fokus"), (G1 - .1, "g_senyum"), (w("G", 1, "kopi") - .1, "g_tenang"), (L0("R", 1) + 1.0, "g_fokus"), (L0("G", 5) - .3, "g_tenang"), (L0("G", 7), "g_fokus")]
    return dud("fg_genesis", main_(GB, g, T), 1, 3, (-1.10, 1.52), ex, L, T, "G")
def RIK(T, L, hp=False):
    r0, r1, r2 = L0("R", 0), L0("R", 1), L0("R", 2)
    g = [(r0 - .12, .38, 1.25, .9, dict(hand_R=(20.5, -24.5), lean=8.5, head_tilt=0, look_y=-.1)),          # "Nah!" menunjuk sekali
         (L1("G", 1) + .75, .5, 1.0, .8, dict(lean=2.5, head_tilt=-4, shrug_L=-1.3, shrug_R=-1.3)),        # tertawa, badan mundur sekali
         (r1 + 1.2, .8, 2.2, 1.0, dict(look_y=.6, head_tilt=8, lean=8)),                                    # "terlalu lambat": menunduk
         (r2 - .35, .6, 1.6, 1.0, dict(lean=8.5, look_y=-.12, head_tilt=1)),                                # condong bertanya
         (END + 1.5, 1.1, 9, 1.0, dict(look_y=.45, head_tilt=6, lean=7.5))]                                 # merenung di akhir
    ex = [(0, "sedih"), (L0("G", 0) + 2.6, "r_simak"), (r0 - .12, "r_kaget"), (L0("G", 1) + .3, "tersenyum"), (L1("G", 1) + .7, "tertawa"), (r1 - .15, "r_simak"), (r1 + 1.2, "khawatir"), (L0("G", 2), "r_simak"), (r2 - .3, "khawatir"), (L0("G", 5) + .4, "r_simak"), (END + 1.6, "r_fokus")]
    return dud("fg_riki", main_(RB, g, T), -1, 7, (-.10, 1.52), ex, L, T, "R")
# ---- gerak & desain baru (v4): tokoh berbusana v4, lengan IK 3D, toleh mulus, langkah terkunci, tangan bulat
from akting import tokoh, ke3d, Jalan, REHAT, SAKU, U_M
from animate import Pose
F.HOOK["peta"].update(fg_riki="sb_riki", fg_tamu1="sb_temana", fg_tamu2="sb_temanb", fg_barista="sb_barista", fg_mentor="sb_mentor", fg_relasi="sb_relasi")
BENDA = dict(phone="ponsel")
def pose_baru(p, c, t):
    p = replace(p, fingers_L=None, fingers_R=None, prop_L=BENDA.get(p.prop_L, p.prop_L), prop_R=BENDA.get(p.prop_R, p.prop_R))
    if p.view == "back" or c["ch"].startswith("ll_") or p.arm3_L is not None: return p
    if c["act"] == "walk": return p
    q = ke3d(p, -.55 * p.lean if c["act"] == "duduk" else p.lean); f = p.facing                      # condong ke arah lawan bicara, kontak tangan tetap
    y0 = f * 24.0 if p.view == "three_quarter" else 0.0; b0 = .5 * f if y0 else 0.0
    if p.view in ("three_quarter", "front"): q = replace(q, head_yaw=clamp(y0 + 15 * (p.look - b0), -44, 44), head_pitch=10.0 * p.look_y, look=b0 * .5 + (p.look - b0) * .55, look_y=p.look_y * .45)
    if c["act"] == "diam": k_ = p.root_dy; q = replace(q, lutut_L=.45, lutut_R=.30)              # berdiri: kaki nyaris lurus
    return q
F.HOOK["pose"] = pose_baru
class Tempuh:
    """berjalan di lantai 3D: jarak tempuh = jumlah langkah, telapak dikunci menurut arah gerak di layar"""
    def __init__(self, akhir, arah, t_akhir, lanjut=0.0, **k):
        n = math.hypot(*arah); self.a = akhir; self.d = (arah[0] / n, arah[1] / n); self.J = Jalan(t_akhir + lanjut, **k); self.x0 = self.J.x(t_akhir)
    def __call__(self, T): s = (self.J.x(T) - self.x0) / U_M; return (self.a[0] + self.d[0] * s, self.a[1] + self.d[1] * s)
    def lihat(self, pl, cam, T):
        x, y = self(T); o = lambda q: cam.out(*world(pl, q)); a, b = o((x - self.d[0] * .1, y - self.d[1] * .1, 0)), o((x + self.d[0] * .1, y + self.d[1] * .1, 0)); m = o((x, y, 0))[2] * .2 * 1.0; self.J.vx, self.J.vy = (b[0] - a[0]) / m, -(b[1] - a[1]) / m; return self
    def tapak(self): return [q[0] for q in self.J.S]
# ---- shot
c_ = lambda x: x - .10
T_KAS = -9; T_HP = 1e9
SHOTS = [("cu_gen", 0), ("ladang", w("G", 0, "memanen") - .08), ("cr2", L0("R", 0) - .16), ("dua", L0("G", 1) - .25), ("cg2", w("G", 1, "kopi") - .12), ("truk", L1("G", 1) + .02), ("cr2", L0("R", 1) - .3), ("tinggi", w("R", 1, "atau") - .15), ("ots_g", L0("G", 2) - .4), ("janji", L0("G", 3) - .3),
 ("timbang", L0("G", 4) - .4), ("cu_gen", w("G", 4, "itu") - .14), ("cr2", L0("R", 2) - .5), ("cg2", L0("G", 5) - .3), ("keluarga", L0("G", 6) - .25), ("ots_g", L0("G", 7) - .3), ("tumbuh", L0("G", 8) - .35), ("tutup", END + 1.75)]
SF = {"ladang": .3, "tinggi": .3, "janji": .4, "timbang": .4, "keluarga": .4, "tumbuh": .5, "tutup": .5}
SF_OUT = {"ladang": .24, "tinggi": .3, "timbang": .3, "keluarga": .4}
EPL = dict(lebar="e_lebar", dua="e_dua", cu_riki="e_cu_riki", cu_gen="e_cu_gen", riki_hp="e_rhp", cr2="e_cr2", cg2="e_cg2", ots_r="e_ots_r", ots_g="e_ots_g", low="e_low", tutup="e_cr2", kasir="e_kasir", pov="hp", truk="e_dua", ladang="ladang", janji="janji", keluarga="keluarga")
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
    k = clamp((T - w("G", 0, "yang")) / .5) * clamp((L0("R", 0) - .35 - T) / .3)
    if k <= 0: return
    fl = 1; S_ = 1.0; lay = Image.new("L", (W, H)); d = ImageDraw.Draw(lay); y = H * .135
    d.text((W / 2, y), "EPISODE 2", font=font("body", int(W * .040)), fill=235, anchor="mm"); d.line((W * .36, y + W * .040, W * .64, y + W * .040), fill=200, width=max(2, W // 400)); d.text((W / 2, y + W * .105), "MEMANEN YANG", font=font("title", int(W * .080)), fill=255, anchor="mm"); d.text((W / 2, y + W * .195), "BELUM DITANAM", font=font("title", int(W * .080)), fill=255, anchor="mm")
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
@lru_cache(maxsize=6)
def g3(d, i): im = cv2.imread(str(P / f"{d}/{i:03d}.png"))[:, :, :3][:, :, ::-1].astype(np.float32) / 255; return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC), json.load(open(P / f"{d}/{i:03d}.json"))
@lru_cache(maxsize=3)
def alir(d, i):                            # aliran optik antar-frame render 3D (gerak halus tanpa bayangan ganda)
    g = [cv2.cvtColor((cv2.resize(np.clip(g3(d, k)[0], 0, 1), (W // 2, H // 2)) * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY) for k in (i, i + 1)]; g = [cv2.createCLAHE(3.0, (8, 8)).apply(x) for x in g]; o = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); return [cv2.resize(cv2.GaussianBlur(o.calc(*q, None), (0, 0), 2), (W, H)) * 2 for q in ((g[0], g[1]), (g[1], g[0]))]
def antara(d, i, n):
    i = clamp(i, 0, n - 1); k = min(int(i), n - 2); u = i - k; a, ja = g3(d, k); b, jb = g3(d, k + 1); M = ((1 - u) * np.array(ja["M"]) + u * np.array(jb["M"])).tolist(); jj = dict(ja, M=M)
    if u < .02: return np.clip(a, 0, 1), jj
    f, r_ = alir(d, k); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); A = cv2.remap(a, X - f[..., 0] * u, Y - f[..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); B_ = cv2.remap(b, X - r_[..., 0] * (1 - u), Y - r_[..., 1] * (1 - u), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return np.clip(A * (1 - u) + B_ * u, 0, 1), jj
def antara2(d, i, n):
    k = min(int(i), n - 2); u = i - k; g = lambda q: cv2.resize(cv2.imread(str(P / f"{d}/{q:03d}.png"))[:, :, 2::-1].astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_CUBIC); a, b = g(k), g(k + 1)
    if u < .02: return np.clip(a, 0, 1)
    c8 = lambda x: cv2.cvtColor((np.clip(cv2.resize(x, (W // 2, H // 2)), 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY); o = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f = cv2.resize(cv2.GaussianBlur(o.calc(c8(a), c8(b), None), (0, 0), 2), (W, H)) * 2; r_ = cv2.resize(cv2.GaussianBlur(o.calc(c8(b), c8(a), None), (0, 0), 2), (W, H)) * 2; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); m = lambda im, fl, w_: cv2.remap(im, X - fl[..., 0] * w_, Y - fl[..., 1] * w_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return np.clip(m(a, f, u) * (1 - u) + m(b, r_, 1 - u) * u, 0, 1)
def kam3(j):
    M = np.array(j["M"]); f = j["f"] * W / j["w"]; c = type("C2", (), {})(); c.tz = c.tx = c.ty = 0; c.sx = c.sy = 0; c.f, c.s = f, 1.0; c.out = lambda x, y, z: (W / 2 + f * x / z, H / 2 - f * y / z, f / z); return (None, None, None, M, np.linalg.inv(M)), c
def gr3(i, T, L, act):
    d, j = antara("garis", i, 84); d = d.copy(); pl, c = kam3(j)
    for act in (act if isinstance(act, list) else [act] if act else []): actor(d, None, pl, c, act, L, 4, dict(key=(1.0, .82, .6), amb=(.22, .24, .32), rim=(1, .75, .45), refl=.3), .7)
    dust(d, T, 90, 5, (1, .85, .6), 1.0); return grade(d, T, fi=int(T * 30), con=1.1, sat=1.05)
def luar3(T):
    """pembuka: kamera 3D sungguhan, mobil 3D melintas, pengunjung di balik kaca"""
    q = T / 5.5 * 47; d, j = antara("luar3d", q, 48); d = d.copy(); pl, c = kam3(j); k = P / f"luar3d/{min(47, int(round(q))):03d}.npy"; inv = 1 / np.maximum(cv2.resize(np.load(k), (W, H), interpolation=cv2.INTER_NEAREST), .05) if k.exists() else None
    P3 = lambda p: c.out(*world(pl, p)); b_ = [P3((x_, -.10, z_))[:2] for x_, z_ in ((-2.2, 4.33), (1.3, 4.33), (1.3, 3.37), (-2.2, 3.37))]; pp = 300; bw, bh = int(3.5 * pp), int(.96 * pp); tx_ = Image.new("L", (bw, bh)); ImageDraw.Draw(tx_).text(((-.465 + 2.2) * pp, (4.33 - 3.585) * pp), "KAFE", font=ImageFont.truetype(str(P.parents[1] / "assets/fonts/Cinzel-Bold-Bersih.ttf"), int(.608 * pp)), fill=255, anchor="ms")
    HM = cv2.getPerspectiveTransform(np.float32([(0, 0), (bw, 0), (bw, bh), (0, bh)]), np.float32(b_)); mk_ = cv2.warpPerspective(np.asarray(tx_, np.float32) / 255, HM, (W, H), flags=cv2.INTER_AREA); pn_ = cv2.GaussianBlur(cv2.warpPerspective(np.ones((bh, bw), np.float32), HM, (W, H)), (0, 0), W * .008)[..., None]; mk_ = mk_[..., None]
    d[:] = d * (1 - pn_ * .62) ; d[:] = d * (1 - mk_) + np.array((1, .90, .66), np.float32) * mk_; hl_ = cv2.GaussianBlur(mk_, (0, 0), W * .006)[..., None]; d += hl_ * np.array((1, .55, .18), np.float32) * .35          # neon terbaca: huruf tajam, papan digelapkan
    LL = dict(key=(1.25, .92, .60), amb=(.34, .36, .46), rim=(1.5, 1.0, .52), dir=(-.1, .7, -.4), refl=.35); P3 = lambda p: c.out(*world(pl, p))
    for cc, dd, sd, xx, yy in (("fg_tamu1", 1, 8, -1.32, 1.62), ("ll_wanita", -1, 12, -.10, 1.62)): actor(d, inv, pl, c, dict(seat(cc, [(0, dict(lean=4, head_tilt=3, look=.4, hand_L=V.LAP, hand_R=(15, TBL)))], dd, sd, (xx, yy), [(0, "b_ramah")], WARMK, T=T), dim=.85), T, 6, LL, .4)
    mist(d, T, .04); actor(d, inv, pl, c, dict(ch="fg_genesis", pos=(0, 0), act="diam", t0=-2, seed=3, prm=dict(energy=0), jalan=lambda _: J_LUAR.lihat(pl, c, T)(T), post=lambda p, tt: (J_LUAR.lihat(pl, c, T), tokoh(T, toleh=(26, (2.6, .9, 14)), mata=((.2, 0),), ekspresi=((0, "g_tenang"),), kedipan=(1.4, 3.9), langkah=J_LUAR.J, seed=3))[1]), T, 6, LL, .6)
    m = P / f"mobil/m{int(round(T * 30)):03d}.png"
    if m.exists() and T < 2.2:
        xc = -3.8 + 5.2 * T; sd = np.zeros((H, W), np.float32); qd = [P3((xc + a_, -5.0 + b_, -.07)) if world(pl, (xc + a_, -5.0 + b_, -.07))[2] > .4 else None for a_, b_ in ((-1.95, -.86), (1.95, -.86), (1.95, .86), (-1.95, .86))]
        if all(qd): cv2.fillConvexPoly(sd, np.array([(int(np.clip(v[0], -4 * W, 5 * W)), int(np.clip(v[1], -H, 3 * H))) for v in qd]), 1.0); d *= (1 - .78 * cv2.GaussianBlur(sd, (0, 0), W * .018))[..., None]                     # bayangan kontak di aspal
        im = cv2.imread(str(m), -1); im = cv2.resize(im.astype(np.float32) / (65535 if im.dtype == np.uint16 else 255), (W, H)); b = max(3, int(W * .022)) | 1; im = cv2.blur(im, (b, 1)); d[:] = d * (1 - im[..., 3:]) + (im[..., 2::-1] * .62 + im[..., :3].mean(2, keepdims=True) * .26)
    x = -9 + ((T + 9.5) * 4.4) % 26; g_ = P3((-x, -5.2, .05)); glow(d, g_[0], g_[1], W * .10, (1, .22, .14), .22) if world(pl, (-x, -5.2, 0))[2] > 1 else None
    cx = Cx(); cx.d = d; rain(d, T, 260, .8); judul(cx, T); return grade(d, T, fi=int(T * 30), con=1.10, sat=1.06, ev=1.22)
def diam_(who, x, y, ex, d=1, act="diam", **k): return dict(ch=who, pos=(x, y), act=act, t0=-3, ex=ex, prm=dict(direction=d, energy=.0, secondary=False), **k)
def halus(T, X, Y, s=.16): return float(sum(np.interp(T + q * s, X, Y) * g for q, g in ((-1.5, .1), (-.75, .22), (0, .36), (.75, .22), (1.5, .1))))
def u_tumbuh(T): p, k, s, r = (w("G", 8, x) for x in ("proses", "kemampuan", "kesempatan", "perencanaan")); return clamp(halus(T, [L0("G", 8) - .4, p, k, s, r, r + 1.7], [0, .04, .27, .50, .73, 1]))
def u_timbang(T): m, c, q, z = w("G", 4, "seseorang"), w("G", 4, "pencapaian"), w("G", 4, "puluhan"), w("G", 4, "itu") + .4; return clamp(halus(T, [L0("G", 4) - .4, m, c, q, z], [0, .06, .43, .515, 1], .10))
def anim(d, u, T, act, L, **k):
    f, j = antara(d, u * 47, 48); zm = 1.06 if d == "tumbuh" else 1.0; f = cv2.warpAffine(f, np.float32([[zm, 0, -(zm - 1) / 2 * W], [0, zm, -(zm - 1) / 2 * H]]), (W, H), flags=cv2.INTER_CUBIC); f = np.clip(f, 0, 1); pl, c = kam3(dict(j, f=j["f"] * zm))      # tepi interpolasi dipotong
    for a in act: actor(f, None, pl, c, a, T, 4, L, .6)
    dust(f, T, 60, 5, (1, .85, .6), .8); return grade(f, T, fi=int(T * 30), **k)
SENJA = dict(key=(1.9, 1.38, .94), amb=(.72, .60, .56), rim=(2.2, 1.35, .65), dir=(.45, .55, -.35))
def petani(T, **k): return tokoh(T, facing=-1, **k)
def truk(cx, T, t):
    """truk besar melintas di luar jendela: siluet, lampu depan, lampu samping (hanya di balik kaca)"""
    h, w_ = H // 2, W // 2; z = 1 / np.maximum(cv2.resize(cx.inv, (w_, h)), 1e-4); X, Y = np.meshgrid((np.arange(w_, dtype=np.float32) + .5) * 2, (np.arange(h, dtype=np.float32) + .5) * 2); c = cx.cam; xc = (X - W / 2 - c.sx) / c.s / c.f * z + c.tx; yc = -(Y - H / 2 - c.sy) / c.s / c.f * z + c.ty; M = cx.pl[3]; wy = M[1, 0] * xc + M[1, 1] * yc - M[1, 2] * (z + c.tz) + M[1, 3]; m = cv2.resize(cv2.GaussianBlur(np.clip((wy - 4.75) / .5, 0, 1).astype(np.float32), (0, 0), 1.2), (W, H))
    x = -8.5 + 6.4 * (t + .15); y = 6.9; q = lambda a, b: cx.P((a, y, b))[:2]; sil = np.zeros((H, W), np.float32)
    for x0, x1, z0, z1 in ((x - 5.6, x - .2, .75, 3.45), (x + .0, x + 1.9, .55, 2.75), (x - 5.6, x + 1.7, .45, .85)): cv2.fillPoly(sil, [np.array([q(x0, z0), q(x1, z0), q(x1, z1), q(x0, z1)], np.int32)], 1.0)
    for a in (x - 4.6, x - 3.4, x + 1.0): p = cx.P((a, y, .45)); cv2.circle(sil, (int(p[0]), int(p[1])), max(2, int(.45 * p[2])), 1.0, -1)
    s = cx.P((x, y, 1))[2]; sil = cv2.GaussianBlur(sil, (0, 0), .055 * s) * m; cx.d[:] = cx.d * (1 - sil[..., None] * .86) + sil[..., None] * np.array((.040, .046, .060), np.float32); lay = np.zeros((H, W, 3), np.float32)
    for a in (-.5, .05): p = cx.P((x + 1.95 + a * .2, y + a, .95)); glow(lay, p[0], p[1], .30 * s, (1, .90, .70), 1.9); glow(lay, p[0], p[1], 1.5 * s, (1, .86, .62), .55)
    for k in range(7): p = cx.P((x - 5.4 + k * .85, y, 3.36)); glow(lay, p[0], p[1], .075 * s, (1, .55, .14), 1.2)
    p = cx.P((x - 5.6, y, 1.1)); glow(lay, p[0], p[1], .20 * s, (1, .16, .10), 1.2); cx.d += lay * m[..., None]
def draw(n, T, t0, t1):
    t = T - t0; u = clamp(t / (t1 - t0)); e = ez(u) * .5 + u * .5
    if n == "luar" and (P / "luar3d/047.png").exists(): return luar3(T)
    if n == "edc":                                                                                            # sisipan 3D: ponsel menyentuh mesin EDC
        q = clamp(t / 1.55, 0, 1) * 23; d = antara2("edc", q, 24); return grade(d, T, fi=int(T * 30), con=1.08, sat=1.05, ev=1.25)
    if n == "garis": return gr3(u * 83, T, t + .01, dict(ch="fg_riki", pos=(.15, 1.1), act="walk", t0=-2, ex="lelah", seed=3, prm=dict(direction=1, view="back"), path=[(0, .1, .3), (3.4, .1, 2.6)], hgt=.72))
    if n == "fondasi": return gr3(3 + 9 * e, T, t + .01, dict(ch="fg_riki", pos=(.35, 1.35), act="diam", t0=-3, ex="lelah", seed=3, prm=dict(direction=1, view="back", energy=0), hgt=.72))
    if n == "tumbuh":
        P_, K_, S_, R_ = (w("G", 8, x) for x in ("proses", "kemampuan", "kesempatan", "perencanaan"))
        rk = petani(T, berat=(-.5, (S_, 1.0, .5)), toleh=(-26, (S_ + .1, 1.2, -16)), tunduk=(12, (K_, 1.2, 4), (S_, 1.3, -9)), mata=((0, .6), (S_, .3, (0, -.4))), ekspresi=((0, "tenang"), (R_ + .2, "b")), kedipan=(t0 + 1.0, S_ - .1, R_ + .9), seed=2)
        return anim("tumbuh", u_tumbuh(T), T, [dict(ch="sb_riki", pos=(3.05, 1.9), z=.04, act="diam", t0=-3, seed=2, prm=dict(energy=0), post=lambda p, tt: rk)], SENJA, con=1.08, sat=1.10, ev=1.02)
    if n == "timbang": return anim("timbang", u_timbang(T), T, [], WARMK, con=1.10, sat=1.06, ev=1.15)
    if n == "jadi": return gr3(22 + 61 * ez(u), T, t, None)
    if n == "ortu": return gr3(64 + 5 * e, T, t + .01, [dict(ch="ll_tua", pos=(-.30, 17.0), act="diam", t0=-3, ex="tenang", seed=4, prm=dict(energy=0, direction=1), hgt=.95, L=dict(refl=.3, key=(1.5, 1.2, .85), amb=(.34, .36, .44))), dict(ch="ll_ibu", pos=(.36, 17.1), act="diam", t0=-3, ex="b_ramah", seed=6, prm=dict(energy=0, direction=-1), hgt=.91, L=dict(refl=.3, key=(1.5, 1.2, .85), amb=(.34, .36, .44)))])
    cx = Cx(); cx.T, cx.t = T, t
    if n in ("tuntut", "tinggi"):
        P_ = tun(None); on = [clamp((T - t0 - .12 * k) / .25) for k in range(5)]; pn = "tun0" if (P / "plates/tun0/depth.npy").exists() else None
        s = P_[0] ** 2.2 * 1.25
        for k, o in enumerate(on):
            if o > 0: dt = T - t0 - .12 * k; s = s + P_[k + 1] ** 2.2 * o * (1 + .7 * math.exp(-dt * 7))
        im = np.clip(1 - np.exp(-1.3 * s), 0, 1) ** (1 / 2.2); p0 = plate("tun0"); pl = (im.astype(np.float32), *p0[1:]); cam = Cam(pl[2], tz=-.10 + .35 * e, ty=-.10 + .10 * e, sy=.02 + .10 * e); d, inv = warp(pl, cam); d = d.copy()
        actor(d, inv, pl, cam, dict(ch="fg_riki", pos=(.05, .55), act="diam", t0=-3, seed=3, ex="lelah", prm=dict(view="back", energy=0, direction=1)), t, 5, dict(key=(1, .82, .6), amb=(.16, .18, .25), rim=(1, .78, .5), refl=.25), .7); dust(d, T, 80, 5, (1, .86, .62), .9); return grade(d, T, fi=int(T * 30), con=1.08, sat=1.08, ev=1.32)
    pn = EPL.get(n, {"luar": "luar", "m_kantor": "kantor2", "m_baca": "belajar", "m_relasi": "taman2", "ortu": "teras"}.get(n)); pl = plate(pn)
    push = lambda a, b, s=0., d_=None: a + (b - a) * ez(clamp((t - s) / (d_ or max(1, t1 - t0 - s))))
    mv = dict(luar=dict(tz=.1 + 1.5 * e, tx=.25 - .3 * e), kasir=dict(zoom=1.08 + .05 * e, sx=.06), lebar=dict(zoom=1.22 + .07 * e, sy=-.02), pov=dict(tz=.012 * e), cu_gen=dict(zoom=1.02), dua=dict(zoom=1.05), cu_riki=dict(zoom=1.03), ots_r=dict(), ots_g=dict(), low=dict(zoom=1.0 + .05 * e), m_kantor=dict(zoom=1.10 + .04 * e, sy=-.02), m_baca=dict(zoom=1.04 + .05 * e, sx=.05), m_relasi=dict(zoom=1.22 + .05 * e, sy=-.06), ortu=dict(tz=.4 + .35 * e), cg2=dict(), cr2=dict(), riki_hp=dict(zoom=1.03), tutup=dict(zoom=push(1.0, 1.07, 0, 5)), truk=dict(zoom=1.05), ladang=dict(tz=.10 + .75 * e, ty=.02 * e, tx=.05 - .05 * e), janji=dict(tz=-.25 + .45 * e, tx=.12 - .10 * e), keluarga=dict(tz=.15 + .50 * e, tx=.10 + .06 * e, zoom=1.08))[n]
    if n == "cu_riki" and T > L0("R", 7) - .3: mv = dict(zoom=push(1.03, 1.24), sy=push(0, -.03))                                     # satu-satunya push-in emosional
    cam = Cam(pl[2], **mv); d, inv = warp1(n, pl, cam); cx.d, cx.inv, cx.pl, cx.cam = d, inv, pl, cam; cx.P = lambda p: (lambda q: cam.out(*q))(world(pl, p)); L = WARMK
    def put(cs, L_, sb=.55):
        for c in sorted(cs, key=lambda c: world(pl, (*(c["pos"] if not c.get("path") else c["path"][-1][1:]), 0))[2], reverse=True): actor(d, inv, pl, cam, c, t, 5, L_, sb)
    if n == "luar":
        LL = dict(key=(1.25, .92, .60), amb=(.34, .36, .46), rim=(1.5, 1.0, .52), dir=(-.1, .7, -.4), refl=.35); mist(d, T, .05); put([dict(ch="fg_genesis", pos=(-2.6, -1.1), act="walk", t0=-2, ex="g_tenang", seed=3, prm=dict(direction=1), path=[(-.5, -3.3, -1.05), (T_KAS + .3, 1.55, -.62)]), dict(ch="ll_karyawati", pos=(2.4, -2.3), act="umbrella", ex="tenang", seed=5, prm=dict(direction=-1), dim=.75), *[dict(seat(cc, [(0, dict(lean=4, head_tilt=3, look=.4, hand_L=V.LAP, hand_R=(15, TBL)))], dd, sd, (xx, 1.55), [(0, "b_ramah")], WARMK, T=T), dim=.85) for cc, dd, sd, xx in (("fg_tamu1", 1, 8, -1.32), ("ll_wanita", -1, 12, -.10))]], LL)
        for v, off, col in ((5.2, 1.0, (1, .9, .7)), (-4.4, 9.5, (1, .22, .14))):
            x = -9 + ((T + off) * abs(v)) % 26; x = x if v > 0 else -x; [glow(d, cx.P((x + q, -5.2, .05))[0], cx.P((x + q, -5.2, .05))[1], W * .10, col, .28) for q in (-.6, .6)]
        mobil3(d, pl, cam, T); rain(d, T, 260, .8); judul(cx, T); return grade(d, T, fi=int(T * 30), con=1.10, sat=1.06, ev=1.22)
    if n == "ladang":
        a = t0; rk = petani(T, berat=(.5,), toleh=(-22, (a + 2.3, .8, -10)), tunduk=(14, (a + 2.25, .8, 2)), mata=((0, .7), (a + 2.15, .16, (0, 0))), kiri=((3.2, -11.5, 11.5, 12),), kanan=((3.2, -11.5, 11.5, 12),), ekspresi=((0, "khawatir"),), kedipan=(a + .8, a + 2.2, a + 4.2), seed=2)
        put([dict(ch="sb_riki", pos=(.72, .95), z=.03, act="diam", t0=-3, seed=2, prm=dict(energy=0), post=lambda p, tt: replace(rk, prop_both="keranjang"))], SENJA, .6); dust(d, T, 50, 6, (1, .84, .58), .8); gy = np.clip(np.arange(H) / (H * .46), 0, 1)[:, None, None]; gy = gy * gy * (3 - 2 * gy); warna = np.array((.34, .27, .33), np.float32) * (1 - gy) + np.array((.98, .84, .72), np.float32) * gy; sk = 1 / np.maximum(inv, .001); lg = np.clip((sk - 14) / 6, 0, 1)[..., None]; d[:] = d * (1 - lg + lg * warna)      # langit senja: gelap di atas, keemasan di cakrawala
        judul(cx, T); return grade(d, T, fi=int(T * 30), con=1.10, sat=1.18, ev=.92)
    if n == "janji":
        LJ = dict(key=(1.15, .92, .66), amb=(.26, .28, .36), rim=(1.3, 1.0, .62), dir=(-.3, .7, .3), refl=.22); b1 = tokoh(T, berat=(.4,), toleh=(18,), tunduk=(-4,), ekspresi=((0, "b"),), kedipan=(t0 + 1.7,), seed=2)
        put([dict(ch="sb_riki", pos=(-.80, 1.75), act="diam", t0=-3, seed=2, prm=dict(energy=0), post=lambda p, tt: b1), diam_("ll_wanita", .84, 1.75, "b_ramah", -1, seed=12, post=lambda p, tt: replace(p, view="three_quarter", facing=-1, look=-.4, look_y=-.1, eye_open=1 - .95 * math.exp(-(((T - t0 - 2.6) / .055) ** 2))))], LJ, .6); dust(d, T, 60, 5, (1, .86, .62), .9); return grade(d, T, fi=int(T * 30), con=1.08, sat=1.06, ev=1.18)
    if n == "keluarga":
        LK = dict(key=(1.10, .84, .60), amb=(.42, .37, .34), rim=(.9, .66, .42), dir=(-.1, .8, .45)); tk = w("G", 6, "kekhawatiran"); kd = lambda q: 1 - .95 * math.exp(-(((T - q) / .055) ** 2))
        bp = lambda c, x, sd, q, ly: dict(seat(c, [(0, dict(lean=1.5, head_tilt=0, look=.5, look_y=0, hand_L=V.LAP, hand_R=(9, -5))), (tk - .3, dict(look=.5, look_y=0, head_tilt=0)), (tk + .5, dict(look=.30, look_y=ly, head_tilt=4))], 1, sd, (x, 1.98), [(0, "b_ramah"), (tk - .1, "khawatir")], LK, T=T), dim=1.0)
        put([bp("ll_tua", -.62, 4, 0, .35), bp("ll_ibu", .02, 6, 0, .25), diam_("ll_wanita", 1.02, 1.35, "b_ramah", -1, seed=12, post=lambda p, tt: replace(p, view="three_quarter", facing=-1, look=-.55, look_y=.12, head_tilt=3, eye_open=kd(t0 + 1.4) * kd(t0 + 4.0)))], LK, .55); dust(d, T, 26, 6, (1, .86, .62), .5); return grade(d, T, fi=int(T * 30), con=1.08, sat=1.04, warm=.015, ev=1.15)
    if n == "kasir":
        t = T - T_KAS
        a = L0("G", 0); tb = w("G", 0, "langsung"); te = L1("G", 0) + .15
        TB = (*ke3d(Pose(view="three_quarter", hand_R=(17.5, -17.0), lean=5.0), -3.0).arm3_R, 8.0)
        def pg(p, tt):
            J_KAS.lihat(pl, cam, T); q = tokoh(T, toleh=(26, (te + .08, .85, -30)), tunduk=(0, (tb - .5, .5, 7), (tb + .95, .6, 0)), mata=((.25, .1), (tb - .55, .15, (.3, .5)), (tb + .9, .16, (.25, 0)), (te - .02, .16, (-.55, 0)), (te + .7, .4, (-.2, 0))), condong=(0, (tb - .5, .75, 3.2), (tb + 1.3, .9, 0)), berat=(0, (te, .9, -.4)),
                kanan=(REHAT, (tb - .55, .75, TB), (tb + 1.35, .95, REHAT)), prop_R="ponsel" if T > tb - .42 else None, ekspresi=((0, "g_tenang"),), kedipan=(T_KAS + .9, tb - .5, te, te + 3), langkah=J_KAS.J, seed=3)
            return replace(q, mouth_open=0., mouth_shape=mulut("G", T))
        nd = math.sin(math.pi * clamp((T - L1("G", 0) - .05) / .8)); kz = ez(clamp((T - tb + .2) / .7))
        def pb(p, tt): return replace(p, fx=(), prop_R=None, prop_L=None, prop_both=None, lean=-1.5 - 1.5 * nd, head_tilt=-1 - 6 * nd, look=-.6, look_y=.1 + .4 * kz, hand_L=(-6, -14), hand_R=(5, -14), fingers_L=JR["meja"], fingers_R=JR["meja"], expression="b_ramah", mouth_open=0., mouth_shape=None, eye_open=1 - .95 * math.exp(-(((T * .97) % 4.3 - .2) / .055) ** 2))
        br = dict(ch="fg_barista", pos=(2.77, 2.95), act="diam", t0=-5, prm=dict(energy=0, seed=4, secondary=False), seed=4, L=L, post=pb)
        ge = dict(ch="fg_genesis", pos=(1.80, 1.62), act="diam", t0=-3, seed=3, prm=dict(energy=0), jalan=lambda _: J_KAS.lihat(pl, cam, T)(T), post=pg); put([ge, br], L); steam(cx, (3.35, 2.2, 1.5), 3, 1.6)
    elif n == "pov": tempel(cx, layar(T, t), (-.30, 1.34, .93), math.radians(52), .138, .294)
    elif n in ("m_kantor", "m_baca", "m_relasi", "ortu"):
        D_ = dict(key=(1.05, 1, .95), amb=(.42, .44, .48), rim=(.8, .85, 1), dir=(-.3, .7, .6))
        if n == "m_kantor": D_ = dict(key=(1.02, .95, .86), amb=(.44, .42, .41), rim=(1.05, .98, .88), dir=(-.35, .6, .7), refl=.14)
        if n == "m_relasi": D_ = dict(key=(1.08, .98, .78), amb=(.40, .42, .38), rim=(1.5, 1.25, .75), dir=(.35, .75, .45))
        if n == "m_kantor": kt = ez(clamp((t - .35) / .6)); put([diam_("fg_mentor", .46, 0, "b_ramah", -1, seed=4, post=lambda p, tt: replace(p, view="three_quarter", facing=-1, hand_L=(-9 - 5 * kt, -4 - 8 * kt), hand_R=(6, -13), fingers_L=JR["buka"], fingers_R=JR["genggam"], prop_R="tablet", look=-.6, look_y=.1, lean=-2)), diam_("fg_riki", -.46, 0, "fokus", 1, seed=9, post=lambda p, tt: replace(p, view="three_quarter", facing=1, hand_R=(7, -14), hand_L=(-3, -13), fingers_R=JR["gelas"], fingers_L=JR["genggam"], prop_L="notepad", look=.6, look_y=.35, lean=2.5, head_tilt=4)), diam_("ll_karyawati", -1.7, 2.8, "tenang", 1, seed=5, focus=1.5)], D_)
        elif n == "m_baca": put([dud("fg_riki", [(0, dict(lean=7, head_tilt=7, look=.75, look_y=.45, hand_L=(17, TBL - .2), hand_R=(20.5, TBL - .2)))], 1, 9, (-.42, 1.24), [(0, "r_fokus")], dict(WARMK), T, "x")], dict(key=(1.15, .92, .74), amb=(.26, .27, .33), rim=(.55, .72, 1.1), dir=(.45, .72, .4)), .6)
        elif n == "m_relasi": 
            kj = ez(clamp((t + .1) / .55)); gy = 1.5 * math.sin(max(0, t - .45) * 11) * math.exp(-max(0, t - .45) * 3.2) * (t > .45)                     # tangan bertemu, digoyang dua kali, ditahan
            js = lambda f: (lambda p, tt: replace(p, view="three_quarter", facing=f, lean=f * (1 + 2.5 * kj), look=f * .7, fingers_L=campur(JR["gantung"], JR["jabat"], kj) if f < 0 else JR["gantung"], fingers_R=campur(JR["gantung"], JR["jabat"], kj) if f > 0 else JR["gantung"], **{("hand_R" if f > 0 else "hand_L"): (f * (9 + 9.6 * kj), 1 - 13 * kj + gy), ("bend_R" if f > 0 else "bend_L"): (-f if kj > .3 else (1 if f > 0 else -1))}))
            put([diam_("fg_relasi", .37, .02, "b_ramah", -1, seed=4, post=js(-1)), diam_("fg_riki", -.37, 0, "b_ramah", 1, seed=9, post=js(1))], D_)
        else: put([diam_("ll_tua", -.36, .95, "tenang", 1, seed=4), diam_("ll_ibu", .36, .95, "tenang", -1, seed=6)], dict(D_, key=(1.15, 1.0, .82)), .6)
        dust(d, T, 34, 6, (1, .86, .62), .5); return grade(d, T, fi=int(T * 30), con=1.08, sat=.98, warm=.02, ev=1.08)
    else:
        outside(cx, 1.0 if n == "lebar" else .85); truk(cx, T, t) if n == "truk" else None; alone = n == "riki_hp"; cast = [RIK(T, L, hp=alone)] + ([] if alone else [GEN(T, L)]) + [c for c in figuran(T) if c["ch"] not in dict(ots_r=("fg_barista",), ots_g=("ll_karyawati", "fg_tamu1"), cg2=("fg_tamu1", "fg_tamu2"), cr2=("fg_tamu1", "fg_tamu2"), tutup=("fg_tamu1", "fg_tamu2"), low=("ll_karyawati", "fg_tamu1")).get(n, ())]
        if n in ("cu_riki",): cast[1].update(focus=9, dim=.6)
        if n in ("cu_gen",): cast[0].update(focus=9, dim=.6)
        if n in ("cr2", "tutup"): cast.pop(1)
        if n in ("cg2", "low"): cast.pop(0)
        if n == "low": q1 = cast[0]["post"]; cast[0]["post"] = lambda p, tt: (lambda z: replace(z, hand_R=(9, -6)))(q1(p, tt))      # sudut rendah: kedua tangan di pangkuan
        if n in ("ots_r", "ots_g"):                                                                               # lewat bahu: lawan bicara di latar depan, membelakangi kamera
            z = 1 if n == "ots_r" else 0; c0 = cast[z]; q0 = c0["post"]; c0["post"] = lambda p, tt: replace(q0(p, tt), view="back", mouth_shape=None); c0.update(focus=13, dim=.42)
        if n == "lebar" and t < 2.0:                                                                             # tangan menggantung selagi turun, baru naik ke meja setelah duduk
            q2 = cast[1]["post"]; kd = ez(clamp((t - .62) / .75)); cast[1]["post"] = lambda p, tt: (lambda z: replace(z, hand_R=tuple(x + (y - x) * kd for x, y in zip((9.5, -1.5), z.hand_R)), hand_L=tuple(x + (y - x) * kd for x, y in zip((-8.5, -1.0), z.hand_L)), arm_over=kd > .5, bend_L=-1, bend_R=1 if kd < .3 else -1))(q2(p, tt))
        if n == "lebar" and t < .75: q3 = cast[1]["post"]; cast[1]["post"] = lambda p, tt: replace(q3(p, tt), lutut_L=.25 + .75 * ez(clamp((t - .3) / .45)), lutut_R=.25 + .75 * ez(clamp((t - .3) / .45)))      # tegak dulu, baru menekuk
        if n == "lebar": cast[1].update(t0=-.10, lambat=.50) if t < 2.0 else cast[1].update(t0=-20)                                                   # Genesis menarik kursi lalu duduk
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
    xf = lambda k: 0 if 0 < k < len(SHOTS) and SHOTS[k - 1][0] == "edc" else SF.get(SHOTS[k][0], SF_OUT.get(SHOTS[k - 1][0], 0)) if 0 < k < len(SHOTS) else 0
    if xf(i) and T - B[i] < xf(i) / 2: u = ez(.5 + (T - B[i]) / xf(i)); a = draw(SHOTS[i - 1][0], T, B[i - 1], B[i]) * (1 - u) + a * u
    elif xf(i + 1) and B[i + 1] - T < xf(i + 1) / 2: u = ez(.5 - (B[i + 1] - T) / xf(i + 1)); a = a * (1 - u) + draw(SHOTS[i + 1][0], T, B[i + 1], B[i + 2]) * u
    if T < .4: a = a * (.62 + .38 * ez(T / .4))
    e = ez((T - KARTU) / .7)
    if e > 0: a = cv2.GaussianBlur(a, (0, 0), 1 + 13 * e * W / 1080) * (1 - .84 * e)
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); img = V.subs(img, T); d = ImageDraw.Draw(img, "RGBA")
    if e <= 0: d.text((W * .05, H * .045), "RUANG GENESIS", font=font("title", int(W * .028)), fill=(226, 190, 104, 165))
    else: A = int(255 * e); d.text((W / 2, H * .43), "BERSAMBUNG", font=font("title", int(W * .082)), fill=(226, 184, 92, A), anchor="mm"); d.line((W * (.5 - .2 * e), H * .463, W * (.5 + .2 * e), H * .463), fill=(190, 150, 70, A), width=max(2, W // 400)); d.text((W / 2, H * .488), "Episode 3: Lomba yang Tidak Ada", font=font("body", int(W * .036)), fill=(242, 238, 228, A), anchor="mm"); d.text((W / 2, H * .56), "RUANG GENESIS", font=font("title", int(W * .034)), fill=(226, 184, 92, A), anchor="mm")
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
