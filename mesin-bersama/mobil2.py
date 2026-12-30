"""RUANG GENESIS — mobil 3D versi 2: bodi dipahat (kisi, lampu, jendela berlubang sungguhan), cat murni tanpa foto,
kaca tembus ke interior, garis bodi, suspensi, roda berputar. Siluet & letak bagian dari lembar referensi.
  r = buat(nama, ref, kerja); atur(r, jarak=.., belok=.., angguk=.., guling=.., naik=..)"""
import sys, math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kendaraan as K1
from kendaraan import _pr, _mesh, _lathe, _mask, _isi, _opening, _halus, roda, _kaliper
MM = lambda P: [(1 - x, y) for x, y in P][::-1]       # cermin poligon tampak depan/belakang (sumbu dikoreksi saat pemetaan)

# Zona: koordinat pecahan gambar potong. cermin otomatis untuk depan/belakang.
Z = {"m3": dict(
    cat=(.0045, .0045, .0055), sabuk=.955, kabin=(-.92, 1.45), kaca_tinta=(.66, .70, .74),
    depan=dict(
        kisi=[[(.306, .60), (.311, .53), (.328, .475), (.358, .456), (.462, .456), (.480, .468), (.4865, .51), (.4865, .825), (.474, .846), (.382, .846), (.352, .82), (.316, .70)]],
        lubang=[[(.150, .785), (.178, .725), (.196, .700), (.300, .700), (.334, .800), (.350, .848), (.212, .848), (.188, .838)]],
        hitam=[[(.080, .600), (.205, .622), (.137, .668), (.112, .760), (.140, .800), (.104, .815), (.080, .812)]],
        lampu=[[(.084, .432), (.122, .420), (.182, .434), (.242, .468), (.296, .494), (.262, .546), (.170, .548), (.104, .524), (.085, .480)]]),
    kaca_depan=[(.212, .272), (.262, .170), (.318, .082), (.497, .074), (.676, .082), (.732, .170), (.782, .272)],
    kaca_belakang=[(.218, .262), (.250, .165), (.280, .100), (.500, .090), (.722, .100), (.752, .165), (.784, .262)],
    belakang=dict(lampu=[[(.104, .366), (.150, .374), (.180, .405), (.215, .420), (.346, .420), (.322, .472), (.108, .478)]],
                  hitam=[[(.090, .560), (.215, .565), (.128, .642), (.165, .700), (.152, .800), (.090, .800)]],
                  difuser=[[(.205, .905), (.196, .800), (.225, .770), (.385, .716), (.501, .716), (.501, .905)]]),
    samping=dict(
        jendela=[[(.372, .338), (.402, .245), (.448, .162), (.492, .116), (.530, .102), (.561, .100), (.546, .320)], [(.5805, .100), (.655, .106), (.691, .133), (.689, .306), (.570, .318)], [(.699, .140), (.730, .187), (.753, .243), (.753, .276), (.741, .300), (.697, .305)]],
        ventilasi=[[(.325, .458), (.302, .482), (.279, .584), (.284, .610), (.296, .592), (.321, .474)]],
        lampu=[[(.040, .52), (.060, .512), (.130, .487), (.100, .54), (.090, .58), (.050, .58)]], lampu_b=[[(.888, .380), (.945, .386), (.955, .492), (.920, .482)]],
        garis=[[(.345, .352), (.335, .42), (.3295, .60), (.332, .785)], [(.572, .092), (.557, .322), (.546, .50), (.543, .70), (.548, .785)], [(.766, .250), (.757, .335), (.740, .45), (.702, .60), (.681, .72), (.655, .785), (.332, .785)]],
        gagang=[(.516, .418), (.702, .392)]),
    pintu=[(.345, .352), (.335, .42), (.3295, .60), (.332, .785), (.548, .785), (.543, .70), (.546, .50), (.557, .322), (.5715, .088), (.530, .088), (.490, .102), (.446, .148), (.400, .236), (.366, .325)],
    garis_belakang=[(.200, .300), (.200, .42), (.235, .56), (.270, .595), (.735, .595), (.768, .56), (.803, .42), (.803, .300)],
    lipat=[(.12, 0), (.20, .004), (.265, .022), (.34, -.010), (.50, -.004), (.64, -.012), (.735, -.001), (.80, -.002), (.885, .013), (.93, .004), (1.0, 0), (1.6, 0)], pinggang=.034, sayap=.020,
    knalpot=[(.257, .835), (.323, .835), (.675, .835), (.741, .835)], bibir=.030, pelat_d=(.370, .640, .628, .726), pelat_b=(.370, .445, .630, .530), spion=(.905, -.47, 1.035), kisi_z=9, ambient=(.02, .10, 1.0))}


_MPV = [(.12, 0), (.24, .004), (.33, .018), (.42, -.008), (.55, -.010), (.62, .008), (.72, -.006), (.92, -.004), (1.03, .012), (1.10, .004), (1.2, 0), (1.9, 0)]
_HB = [(.12, 0), (.20, .004), (.28, .018), (.37, -.008), (.48, -.010), (.56, .006), (.66, -.006), (.80, -.002), (.92, .012), (.99, .004), (1.08, 0), (1.6, 0)]
Z["innova"] = dict(cat=(.0045, .0045, .005), sabuk=1.20, kabin=(-.95, 2.02), kaca_tinta=(.40, .43, .46),
    depan=dict(kisi=[[(.520, .437), (.312, .437), (.290, .455), (.243, .585), (.280, .645), (.520, .650)]], lubang=[[(.250, .692), (.520, .692), (.520, .775), (.212, .775)]], hitam=[[(.065, .600), (.115, .600), (.145, .660), (.115, .740), (.068, .710)]],
               lampu=[[(.092, .402), (.118, .396), (.272, .452), (.252, .530), (.096, .494)], [(.080, .625), (.105, .620), (.114, .655), (.100, .720), (.086, .700)]]),
    kaca_depan=[(.185, .275), (.225, .150), (.255, .080), (.500, .072), (.745, .080), (.775, .150), (.815, .275)], kaca_belakang=[(.155, .325), (.180, .220), (.205, .145), (.500, .150), (.795, .145), (.820, .220), (.855, .325)],
    belakang=dict(lampu=[[(.090, .335), (.150, .330), (.325, .385), (.295, .420), (.095, .420)], [(.105, .430), (.143, .430), (.148, .560)], [(.080, .797), (.200, .800), (.180, .833), (.080, .833)]], hitam=[], difuser=[[(.220, .905), (.200, .845), (.250, .815), (.530, .815), (.530, .905)]]),
    samping=dict(jendela=[[(.372, .330), (.385, .212), (.430, .138), (.480, .104), (.533, .096), (.521, .312)], [(.306, .342), (.345, .252), (.354, .246), (.352, .332)], [(.556, .096), (.685, .102), (.685, .302), (.551, .310)], [(.693, .102), (.704, .104), (.724, .298), (.693, .302)], [(.714, .107), (.848, .130), (.860, .147), (.800, .302), (.742, .308)]], ventilasi=[],
                 lampu=[[(.055, .43), (.130, .42), (.175, .40), (.130, .49), (.055, .51)]], lampu_b=[[(.915, .33), (.960, .335), (.965, .47), (.945, .50), (.935, .42)]],
                 garis=[[(.333, .345), (.327, .50), (.326, .70), (.332, .78)], [(.543, .095), (.537, .32), (.534, .55), (.538, .775)], [(.708, .10), (.735, .31), (.753, .42), (.742, .56), (.700, .72), (.685, .78), (.332, .785)]], gagang=[(.503, .405), (.715, .385)]),
    garis_belakang=[(.150, .340), (.150, .560), (.215, .720), (.250, .735), (.750, .735), (.790, .720), (.850, .560), (.850, .340)], lipat=_MPV, pinggang=.026, sayap=.016, knalpot=[], bibir=.018, pelat_d=(.368, .685, .628, .785), pelat_b=(.382, .455, .632, .565), spion=(.985, -.66, 1.31), kisi_z=6, kisi_krom=.016, ambient=(.25, .45, 1.0))
Z["avanza"] = dict(cat=(.0045, .0045, .005), sabuk=1.17, kabin=(-.90, 1.92), kaca_tinta=(.40, .43, .46),
    depan=dict(kisi=[[(.500, .470), (.290, .470), (.235, .620), (.186, .790), (.225, .835), (.500, .835)]], lubang=[], hitam=[[(.072, .565), (.185, .575), (.150, .740), (.100, .780), (.072, .770)]], lampu=[[(.095, .392), (.140, .386), (.275, .450), (.235, .505), (.115, .486)], [(.092, .685), (.112, .670), (.135, .690), (.135, .720), (.112, .738), (.092, .722)]]),
    kaca_depan=[(.170, .275), (.215, .150), (.255, .075), (.475, .068), (.700, .075), (.740, .150), (.785, .275)], kaca_belakang=[(.265, .285), (.295, .160), (.315, .105), (.560, .108), (.810, .105), (.830, .160), (.865, .285)],
    belakang=dict(lampu=[[(.205, .345), (.255, .335), (.425, .365), (.360, .435), (.205, .435)], [(.190, .785), (.295, .785), (.280, .820), (.190, .820)]], hitam=[], difuser=[[(.300, .905), (.330, .850), (.590, .850), (.590, .905)]]),
    samping=dict(jendela=[[(.352, .312), (.375, .222), (.430, .142), (.480, .104), (.520, .092), (.505, .300)], [(.558, .092), (.695, .086), (.695, .285), (.548, .295)], [(.703, .087), (.720, .100), (.744, .280), (.703, .285)], [(.735, .087), (.800, .087), (.865, .150), (.893, .222), (.850, .250), (.765, .278)]], ventilasi=[],
                 lampu=[[(.050, .42), (.110, .39), (.100, .47), (.055, .49)]], lampu_b=[[(.895, .32), (.955, .32), (.955, .40), (.925, .39)]],
                 garis=[[(.305, .30), (.295, .42), (.294, .60), (.300, .79)], [(.546, .06), (.535, .30), (.531, .50), (.530, .795)], [(.728, .08), (.756, .28), (.770, .40), (.760, .54), (.710, .66), (.690, .78), (.300, .79)]], gagang=[(.490, .390), (.727, .365)]),
    garis_belakang=[(.262, .340), (.265, .650), (.300, .745), (.820, .745), (.860, .650), (.867, .340)], lipat=_MPV, pinggang=.024, sayap=.016, knalpot=[], bibir=.022, pelat_d=(.362, .665, .600, .775), pelat_b=(.458, .495, .680, .605), spion=(.935, -.72, 1.25), kisi_z=10, ambient=(.6, .7, 1.0))
_SG = dict(jendela=[[(.345, .322), (.385, .212), (.430, .142), (.500, .102), (.572, .092), (.557, .310)], [(.605, .092), (.730, .102), (.730, .290), (.600, .300)], [(.738, .107), (.765, .130), (.798, .218), (.798, .236), (.765, .280), (.738, .289)]], ventilasi=[], lampu=[[(.055, .47), (.075, .44), (.150, .40), (.100, .51), (.055, .52)]], lampu_b=[[(.875, .34), (.910, .31), (.940, .33), (.935, .45), (.905, .40)]],
           garis=[[(.318, .30), (.306, .45), (.306, .62), (.315, .76), (.325, .785)], [(.590, .07), (.583, .35), (.577, .55), (.580, .77)], [(.765, .10), (.805, .20), (.817, .32), (.800, .46), (.750, .64), (.705, .77), (.325, .785)]], gagang=[(.530, .405), (.757, .365)])
Z["agya_gr"] = dict(cat=(.0045, .0045, .005), sabuk=1.05, kabin=(-.78, 1.52), kaca_tinta=(.40, .43, .46),
    depan=dict(kisi=[[(.520, .502), (.300, .502), (.245, .620), (.190, .755), (.270, .810), (.520, .810)]], lubang=[], hitam=[[(.080, .550), (.170, .542), (.185, .630), (.140, .760), (.080, .760)]], lampu=[[(.115, .386), (.150, .380), (.300, .470), (.280, .495), (.120, .475)]]),
    kaca_depan=[(.175, .290), (.225, .160), (.262, .085), (.4925, .075), (.720, .085), (.760, .160), (.815, .290)], kaca_belakang=[(.180, .325), (.205, .240), (.225, .212), (.508, .206), (.785, .212), (.805, .240), (.835, .325)],
    belakang=dict(lampu=[[(.110, .370), (.145, .360), (.300, .395), (.312, .405), (.190, .430), (.200, .510), (.115, .490)], [(.110, .775), (.225, .765), (.205, .800), (.100, .800)]], hitam=[[(.095, .600), (.240, .600), (.240, .740), (.100, .750)]], difuser=[[(.220, .870), (.300, .690), (.340, .650), (.530, .650), (.530, .870)]]),
    samping=_SG, garis_belakang=[(.195, .430), (.210, .530), (.250, .610), (.750, .610), (.800, .530), (.815, .430)], lipat=_HB, pinggang=.026, sayap=.018, knalpot=[(.733, .840)], bibir=.026, pelat_d=(.370, .610, .632, .755), pelat_b=(.385, .665, .638, .785), spion=(.905, -.585, 1.10), kisi_z=9, ambient=(1.0, .05, .03), merah=True)
Z["agya"] = dict(Z["agya_gr"], depan=dict(kisi=[[(.520, .500), (.320, .500), (.270, .620), (.225, .790), (.280, .812), (.520, .812)]], lubang=[], hitam=[[(.105, .570), (.200, .560), (.215, .620), (.165, .770), (.110, .770)]], lampu=[[(.140, .386), (.170, .377), (.315, .460), (.275, .505), (.150, .480)], [(.130, .710), (.138, .692), (.150, .686), (.163, .692), (.170, .710), (.163, .730), (.150, .738), (.138, .730)]]),
    kaca_depan=[(.215, .255), (.250, .140), (.285, .050), (.500, .036), (.720, .050), (.755, .140), (.800, .255)], kaca_belakang=[(.220, .285), (.245, .160), (.260, .115), (.520, .110), (.785, .115), (.800, .160), (.825, .285)],
    belakang=dict(lampu=[[(.155, .335), (.230, .325), (.265, .530), (.190, .500)], [(.145, .780), (.270, .780), (.250, .810), (.145, .810)]], hitam=[[(.115, .610), (.250, .650), (.240, .720), (.120, .770)]], difuser=[[(.280, .905), (.300, .760), (.340, .710), (.550, .710), (.550, .905)]]),
    garis_belakang=[(.235, .300), (.270, .550), (.300, .650), (.745, .650), (.780, .550), (.810, .300)], knalpot=[(.733, .905)], pelat_d=(.378, .640, .628, .760), pelat_b=(.395, .720, .643, .840))


def _sd(poly, A, B):
    """jarak bertanda ke poligon (positif di dalam) pada kisi A,B"""
    p = np.asarray(poly, float); q = np.roll(p, -1, 0); dm = np.full(A.shape, 1e9); ins = np.zeros(A.shape, bool)
    for (x0, y0), (x1, y1) in zip(p, q):
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((A - x0) * dx + (B - y0) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1); dm = np.minimum(dm, np.hypot(A - x0 - t * dx, B - y0 - t * dy)); c = (y0 > B) != (y1 > B); ins ^= c & (A < (x1 - x0) * (B - y0) / (y1 - y0 + 1e-12) + x0)
    return np.where(ins, dm, -dm)


def _bulat(poly, n=3, maks=.035):
    p = np.asarray(poly, float)
    for _ in range(n): q = np.roll(p, -1, 0); L_ = np.hypot(*(q - p).T)[:, None]; t = np.minimum(.18, maks / np.maximum(L_, 1e-6)); p = np.stack([p * (1 - t) + q * t, p * t + q * (1 - t)], 1).reshape(-1, 2)      # sudut dilunakkan (Chaikin)
    return p


def pahat(n, ref, h=.010):
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, gaussian_filter1d, map_coordinates
    from skimage.measure import marching_cubes
    c, z = K1.MOBIL[n], Z[n]; L, W, H = c["L"], c["W"], c["H"]
    s = _isi(_mask(c["side"], ref)); ys, xs = np.where(s); sx0, sx1, gnd = xs.min(), xs.max(), ys.max(); ppm = (sx1 - sx0 + 1) / L; X = np.arange(s.shape[1])
    top = np.array([np.argmax(q) if q.any() else s.shape[0] for q in s.T], float); bot = np.array([s.shape[0] - 1 - np.argmax(q[::-1]) if q.any() else 0 for q in s.T], float); mid = int((sx0 + sx1) / 2); wc = []
    for p, q in ((sx0, mid), (mid, sx1)): bb = bot[p:q]; wc.append(p + np.where(bb > bb.max() - 4)[0].mean())
    hgt = _halus(_opening(gnd - top, int(.16 * ppm)), .022 * ppm); kz = H / (hgt.max() / ppm); ztop = hgt / ppm * kz; Y = lambda px: (px - sx0) / ppm - L / 2; yp = Y(X); wy = [Y(w) for w in wc]
    # jarak sumbu roda dikunci ke angka lembar referensi
    wb = {"m3": 2.857, "innova": 2.750, "avanza": 2.750, "agya_gr": 2.525, "agya": 2.525}[n]; m_ = sum(wy) / 2; wy = [m_ - wb / 2, m_ + wb / 2]
    clr = float(np.median((gnd - bot)[int(wc[0] + .5 * ppm):int(wc[1] - .5 * ppm)]) / ppm * kz); zbot = np.maximum((gnd - bot) / ppm * kz, clr * .92)
    for w_ in wc: zbot[np.abs(X - w_) < .46 * ppm] = clr
    zbot = _halus(zbot, .02 * ppm)
    def lebar(nm):
        m = _isi(_mask(nm, ref)); ys, xs = np.where(m); g = ys.max(); w = np.array([(np.where(q)[0].max() - np.where(q)[0].min()) / 2 if q.any() else 0 for q in m]); cx = np.array([(np.where(q)[0].max() + np.where(q)[0].min()) / 2 if q.any() else 0 for q in m]); ant = np.where(w > w.max() * .3)[0].min(); H_ = g - ant; wo = _halus(_opening(w, int(.27 / H * H_)), .040 / H * H_); bw = wo[int(g - .60 * H_):int(g - .2 * H_)].max()
        return wo[ant:g][::-1] / bw * W / 2, (float(np.median(cx[int(g - .55 * H_):g])), int(g), H_ / H, bw / (W / 2), m.shape[1], m.shape[0])
    wf, mf = lebar(c["front"]); wr, mr = lebar(c["rear"]); zz = lambda w: np.linspace(0, H, len(w))
    if c["top"]: m = _isi(_mask(c["top"], ref)); xx = np.where(m.any(0))[0]; w = np.array([np.ptp(np.where(m[:, x])[0]) for x in xx], float) / 2; w = _halus(_opening(w, int(.42 * len(xx) / L)), .035 * len(xx) / L); wt = w / w.max() * W / 2; yt = np.linspace(-L / 2, L / 2, len(xx))
    else: yt = np.linspace(-L / 2, L / 2, 400); u = np.abs(yt) / (L / 2); wt = W / 2 * (1 - np.clip((u - .55) / .45, 0, 1) ** 2.6 * np.where(yt < 0, .30, .20))
    F2 = lambda P: [((u * mf[4] - mf[0]) / mf[3], (mf[1] - v * mf[5]) / mf[2]) for u, v in P]; R2 = lambda P: [(-(u * mr[4] - mr[0]) / mr[3], (mr[1] - v * mr[5]) / mr[2]) for u, v in P]; S2 = lambda P: [((u * s.shape[1] - sx0) / ppm - L / 2, (gnd - v * s.shape[0]) / ppm * kz) for u, v in P]
    gx = np.arange(-3 * h, W / 2 + .09, h, dtype=np.float32); gy = np.arange(-L / 2 - .07, L / 2 + .07, h, dtype=np.float32); gz = np.arange(.06, H + .06, h, dtype=np.float32); XX, YY, ZZ = np.meshgrid(gx, gy, gz, indexing="ij"); ax = np.abs(XX) / (W / 2)
    ej = np.clip((np.abs(YY) - L * .30) / (L * .20), 0, 1); Yq = YY + np.sign(YY) * ej * (ax ** 2.4) * np.where(YY < 0, .30 if n == "m3" else .22, .14)
    kubah = .014 * np.exp(-(ax / .52) ** 6) * np.clip((-.70 - YY) / .35, 0, 1) * np.clip((YY + L / 2 - .25) / .3, 0, 1)       # punggung kap mesin
    Zq = ZZ + .035 * ax ** 2 - kubah; ny, nz = len(gy) + 40, len(gz) + 40; ay = gy[0] - 20 * h + np.arange(ny) * h; az = gz[0] - 20 * h + np.arange(nz) * h
    Sm = np.stack([(az < np.interp(y, yp, ztop, left=-1, right=-1)) & (az > np.interp(y, yp, zbot)) for y in ay]); sd = gaussian_filter((edt(Sm) - edt(~Sm)) * h, 2.0); dS = map_coordinates(sd, [((Yq - ay[0]) / h).ravel(), ((Zq - az[0]) / h).ravel()], order=1).reshape(XX.shape).astype(np.float32)
    b = np.clip(YY / L + .5, 0, 1); wz = np.interp(ZZ, zz(wf), wf) * (1 - b) + np.interp(ZZ, zz(wr), wr) * b; belt = z["sabuk"]; g0 = np.clip((ZZ - belt + .10) / .34, 0, 1); g0 = g0 * g0 * (3 - 2 * g0); yk = (YY - (.35 if n == "m3" else .45)) / (1.35 if n == "m3" else L * .37); wz = wz * (1 - g0 * .17 * np.clip(np.abs(yk) - .30, 0, 1.2) ** 2)
    # garis bodi: lekuk pintu, bahu, ambang; pinggang menyempit di antara roda, sayap melebar di sekitar roda
    rr = {"m3": .338, "innova": .335, "avanza": .312, "agya_gr": .295, "agya": .295}[n]; ty = np.clip((np.abs(YY) - L * .30) / (L * .16), 0, 1); wz = wz + np.interp(ZZ, *zip(*z["lipat"])) * (1 - ty)
    tg = np.clip(1 - np.abs(YY - m_) / (wb / 2 - .30), 0, 1); tg = tg * tg * (3 - 2 * tg); wz = wz - z["pinggang"] * np.clip(tg * 1.8, 0, 1) * np.clip((belt - ZZ) / .15, 0, 1)
    for y in wy: rq = np.hypot(YY - y, ZZ - rr); wz = wz + z["sayap"] * np.exp(-((rq - rr - .055) / .060) ** 2) * (ZZ > .15) * np.clip((belt - ZZ) / .15, 0, 1)
    dF = (wz - np.abs(XX)) * .92; dT = np.interp(YY, yt, wt) + .012 - np.abs(XX)
    def smin(a, b_, k): q = np.clip(.5 + .5 * (b_ - a) / k, 0, 1); return b_ * (1 - q) + a * q - k * q * (1 - q)
    hull = gaussian_filter(smin(smin(dS, dF, .065), dT, .08).astype(np.float32), 1.3); del dS, dF, dT, Yq, Zq, wz, ej
    # bibir bawah (splitter) & rok samping
    hull = hull + z["bibir"] * np.exp(-((ZZ - clr - .030) / .014) ** 4) * (np.abs(YY - m_) > 0)
    d = hull.copy(); fx, fz = np.meshgrid(gx, gz, indexing="ij"); sy, sz = np.meshgrid(gy, gz, indexing="ij"); peta = {}
    P2 = lambda P, f: _sd(_bulat(f(P), 2), fx, fz); bp = lambda q: q[:, None, :]; bs = lambda q: q[None]
    pos = lambda P, f: P if f(P)[int(np.argmax([abs(p[0]) for p in f(P)]))][0] > 0 else [(2 * (mf if f is F2 else mr)[0] / (mf if f is F2 else mr)[4] - u, v) for u, v in P]
    def gabung(L_, f): return np.max([P2(pos(p, f), f) for p in L_], 0) if L_ else np.full(fx.shape, -9.)
    dp, bk, sp = z["depan"], z["belakang"], z["samping"]; ces = lambda d, D, pd, w: np.where(w, np.minimum(d, np.maximum(d - D, -pd)), d)
    fr, rrg = YY < -L / 2 + 1.05, YY > L / 2 - .95
    peta["kisi"] = gabung(dp["kisi"], F2); d = ces(d, .085, bp(peta["kisi"]), YY < -L / 2 + .55); peta["lubang"] = gabung(dp["lubang"], F2); d = ces(d, .11, bp(peta["lubang"]), YY < -L / 2 + .6); peta["hitam_d"] = gabung(dp["hitam"], F2); d = ces(d, .022, bp(peta["hitam_d"]), YY < -L / 2 + .7); peta["lampu"] = gabung(dp["lampu"], F2); d = ces(d, .030, bp(peta["lampu"]), fr)
    peta["lampu_b"] = gabung(bk["lampu"], R2); peta["hitam_b"] = gabung(bk["hitam"], R2); d = ces(d, .020, bp(peta["hitam_b"]), rrg); peta["difuser"] = gabung(bk["difuser"], R2); d = ces(d, .055, bp(peta["difuser"]), rrg)
    vt = np.max([_sd(_bulat(S2(p), 2), sy, sz) for p in sp["ventilasi"]], 0) if sp.get("ventilasi") else np.full(sy.shape, -9.); peta["vent"] = vt; d = ces(d, .025, bs(vt), XX > W * .25)
    # kabin berongga + bukaan jendela
    ka, kb = z["kabin"]; kab = np.minimum.reduce([hull - .045, ZZ - (clr + .12), YY - ka, kb - YY]); d = np.minimum(d, -kab)
    jd = np.max([_sd(_bulat(S2(p), 2), sy, sz) for p in sp["jendela"]], 0); peta["jendela"] = jd; d = np.minimum(d, -np.minimum(bs(jd), XX - .30)); kd = P2(z["kaca_depan"], F2); kbk = P2(z["kaca_belakang"], R2); peta["kd"], peta["kb"] = kd, kbk
    yc = .25; d = np.minimum(d, -np.minimum(bp(kd), yc - YY)); d = np.minimum(d, -np.minimum(bp(kbk), YY - yc))
    for y in wy: d = np.minimum(d, np.maximum(np.hypot(YY - y, ZZ - rr) - (rr + .042), (W / 2 - .36) - np.abs(XX)))
    def cermin(a): i = 3; return np.concatenate([a[:i:-1], a[i:]], 0) if False else np.concatenate([a[4:][::-1], a[3:]], 0)
    gxx = np.concatenate([-gx[4:][::-1], gx[3:]]); D, HU = cermin(d), cermin(hull); org = np.array([gxx[0], gy[0], gz[0]])
    def mc(V, lv, hal): v, f, _, _ = marching_cubes(V, lv, spacing=(h,) * 3); G = [gaussian_filter1d(gaussian_filter1d(gaussian_filter1d(q, hal, 0), hal, 1), hal, 2) for q in np.gradient(V.astype(np.float32))]; i = (v / h).T; nn = -np.stack([map_coordinates(q, i, order=1) for q in G], 1); return (v + org).astype(np.float32), f[:, ::-1], nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)
    body = mc(D, 0, .7); glas = mc(HU, .010, 1.6); lens = mc(HU, .002, 1.6)
    # peta permukaan: y depan(x,z), y belakang(x,z), x samping(y,z)
    ins = HU > 0; yf = np.where(ins.any(1), gy[np.argmax(ins, 1)], np.nan); yb = np.where(ins.any(1), gy[len(gy) - 1 - np.argmax(ins[:, ::-1], 1)], np.nan); xs_ = np.where((hull > 0).any(0), gx[len(gx) - 1 - np.argmax((hull > 0)[::-1], 0)], np.nan)
    pts = dict(garis=[S2(q) for q in sp["garis"]], gagang=S2(sp["gagang"]), garis_b=R2(z["garis_belakang"]) if z.get("garis_belakang") else [], knalpot=R2(z.get("knalpot", [])), pd=F2([z["pelat_d"][:2], z["pelat_d"][2:]]), pb=R2([z["pelat_b"][:2], z["pelat_b"][2:]]), lampu_s=[S2(q) for q in sp.get("lampu", [])], lampu_bs=[S2(q) for q in sp.get("lampu_b", [])])
    return dict(body=body, glas=glas, lens=lens, peta=peta, gx=gx, gy=gy, gz=gz, gxx=gxx, yf=yf, yb=yb, xs=xs_, wy=wy, r=rr, clr=clr, F=mf, R=mr, S=(sx0, gnd, ppm, kz, s.shape[1], s.shape[0]), pts=pts, ztop=(yp, ztop))


def _tex(nm, ref, kerja):
    import cv2; from scipy.ndimage import distance_transform_edt
    a = cv2.imread(str(Path(ref) / "crop" / f"{nm}.png")); mk = (cv2.imread(str(Path(ref) / "mask" / f"{nm}.png"), 0) > 128).astype(np.uint8); mk = cv2.erode(mk, np.ones((5, 5))); i = distance_transform_edt(1 - mk, return_distances=False, return_indices=True); a = a[i[0], i[1]]; a = cv2.resize(a, None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4); a = cv2.addWeighted(a, 1.7, cv2.GaussianBlur(a, (0, 0), 3), -.7, 0); f = Path(kerja) / f"t2_{nm}.png"; cv2.imwrite(str(f), a); return f


def _m_cat(n, col):
    m = bpy.data.materials.new("cat_" + n); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = .55; b.inputs["Roughness"].default_value = .32; b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .018; b.inputs["Coat IOR"].default_value = 1.55
    v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 900; tc = N.new("ShaderNodeTexCoord"); K.new(tc.outputs["Object"], v.inputs[0]); mr = N.new("ShaderNodeMapRange"); K.new(v.outputs["Color"], mr.inputs[0]); mr.inputs[3].default_value = .22; mr.inputs[4].default_value = .42; K.new(mr.outputs[0], b.inputs["Roughness"]); return m


def _m_lampu(nm, f, merah, nyala):
    m = bpy.data.materials.new(nm); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(f)); t.image.pack(); t.extension = "EXTEND"; K.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .25; b.inputs["Coat Weight"].default_value = 1.; b.inputs["Coat Roughness"].default_value = .02
    s = N.new("ShaderNodeSeparateColor"); K.new(t.outputs[0], s.inputs[0]); r = N.new("ShaderNodeMapRange"); mm = N.new("ShaderNodeMath")
    if merah: mm.operation = "SUBTRACT"; K.new(s.outputs[0], mm.inputs[0]); K.new(s.outputs[1], mm.inputs[1]); r.inputs[1].default_value = .15; r.inputs[2].default_value = .75; col = (1, .012, .008, 1)
    else: mm.operation = "MINIMUM"; K.new(s.outputs[0], mm.inputs[0]); K.new(s.outputs[1], mm.inputs[1]); r.inputs[1].default_value = .55; r.inputs[2].default_value = .95; col = (.80, .90, 1, 1)
    K.new(mm.outputs[0], r.inputs[0]); r.inputs[4].default_value = nyala; K.new(r.outputs[0], b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value = col; return m


def _tabung(nm, pts, r, mat, root, cyc=False):
    cu = bpy.data.curves.new(nm, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True; s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc
    for q, p in zip(s.points, pts): q.co = (*map(float, p), 1)
    cu.materials.append(mat); o = bpy.data.objects.new(nm, cu); bpy.context.scene.collection.objects.link(o); o.parent = root; return o


def _kotak(nm, loc, size, mat, root, bev=.03, rot=(0, 0, 0), sub=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = nm; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat); o.parent = root; m = o.modifiers.new("b", "BEVEL"); m.width = min(bev, min(size) * .49); m.segments = 4; o.data.shade_smooth(); return o


def _rapat(P, n):
    p = np.asarray(P, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, t[-1], n); from scipy.interpolate import PchipInterpolator as I; return np.stack([I(t, p[:, 0])(u), I(t, p[:, 1])(u)], 1)


def interior(n, g, root, z):
    """dasbor, setir kanan, kursi, layar, lampu ambient"""
    kl = _pr("kulit_int", (.014, .014, .016), .55); pl = _pr("plastik_int", (.010, .010, .011), .65); al = _pr("alu_int", (.35, .36, .38), .3, 1); W = K1.MOBIL[n]["W"]; ka, kb = z["kabin"]; b = z["sabuk"]; f = g["clr"] + .13
    dy = ka + .50; _kotak("dasbor", (0, dy, b - .10), (W * .76, .46, .22), pl, root, .08); _kotak("dasbor2", (0, dy + .10, b - .30), (W * .74, .30, .26), pl, root, .06); _kotak("konsol", (0, dy + .62, f + .17), (.24, .95, .32), pl, root, .05)
    _kotak("layar", (.03, dy + .20, b + .035), (.36, .012, .125), _pr("layar_int", (.01, .02, .05), .1, 0, 1, (.10, .32, .95), .55), root, .006, (math.radians(-12), 0, 0)); _kotak("klaster", (-.37, dy + .22, b + .015), (.28, .012, .10), _pr("klaster", (.01, .01, .02), .1, 0, 1, (.55, .72, 1), .5), root, .006, (math.radians(-12), 0, 0))
    for xx, zz_, ww, hh, oo in ((.03, b + .035, .38, .145, .20), (-.37, b + .015, .30, .12, .22)): _kotak("punggung", (xx, dy + oo - .016, zz_), (ww, .016, hh), pl, root, .006, (math.radians(-12), 0, 0))
    st = bpy.data.objects.new("setir_" + n, None); bpy.context.scene.collection.objects.link(st); st.parent = root; st.location = (-.37, dy + .40, b - .035); st.rotation_euler = (math.radians(64), 0, 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=.178, minor_radius=.0155, major_segments=64); o = bpy.context.object; o.data.materials.append(kl); o.parent = st; o.data.shade_smooth()
    for a, l in ((0, .30), (math.pi / 2, .17)): _kotak("jari_setir", (0, -.08 if a else 0, 0), (.33 if not a else .05, .045 if not a else .17, .018), al if a else pl, st, .008)
    _kotak("naf_setir", (0, 0, .004), (.13, .11, .04), pl, st, .02)
    amb = _pr("ambient", (0, 0, 0), .5, 0, 0, z["ambient"], 5.0)
    for s in (-1, 1): _tabung("amb", [(s * (W / 2 - .115), y, b - .14 + .02 * math.sin(i * .4)) for i, y in enumerate(np.linspace(dy + .05, dy + 1.5, 14))], .004, amb, root)
    _tabung("amb", [(x, dy + .232, b - .135) for x in np.linspace(-W * .36, W * .36, 12)], .004, amb, root)
    rendah = .09 if n == 'm3' else 0
    akhir = kb - .62; baris = [dy + 1.02, akhir] if n in ("m3", "agya", "agya_gr") else [dy + 1.02, (dy + 1.02 + akhir) / 2, akhir]
    for x, y in [(sx * (.37 if k == 0 else .35), yy) for k, yy in enumerate(baris) for sx in (-1, 1)]:
        _kotak("dudukan", (x, y - .08, f + .24 - rendah), (.50, .52, .17), kl, root, .07); _kotak("sandaran", (x, y + .20, f + .54 - rendah), (.48, .15, .60), kl, root, .07, (math.radians(-14), 0, 0)); _kotak("kepala", (x, y + .30, f + .90 - rendah), (.25, .10, .17), kl, root, .045, (math.radians(-8), 0, 0))
    l = bpy.data.lights.new("int", "AREA"); l.energy = 3.5; l.color = (.70, .80, 1); l.size = .5; q = bpy.data.objects.new("int", l); q.location = (0, dy + .75, K1.MOBIL[n]["H"] - .13); q.parent = root; q.visible_glossy = False


def buat(n, ref, kerja, nyala=1.0, h=.010):
    Path(kerja).mkdir(parents=True, exist_ok=True); p = Path(kerja) / f"v2_{n}.npy"; g = np.load(p, allow_pickle=True).item() if p.exists() else pahat(n, ref, h)
    if not p.exists(): np.save(p, g, allow_pickle=True)
    c, z = K1.MOBIL[n], Z[n]; L, W, H = c["L"], c["W"], c["H"]; col = bpy.context.scene.collection; root = bpy.data.objects.new("MOBIL_" + n, None); col.objects.link(root); bd = bpy.data.objects.new("sasis_" + n, None); col.objects.link(bd); bd.parent = root
    from scipy.interpolate import RegularGridInterpolator as RI
    at = lambda q, a, b, u, v: RI((a, b), q, bounds_error=False, fill_value=-9.)(np.stack([u, v], 1)); gx, gy, gz, pt = g["gx"], g["gy"], g["gz"], g["peta"]
    doff = _pr("hitam_doff", (.006, .006, .0065), .62); piano = _pr("hitam_piano", (.004, .004, .0045), .10, 0, 1); jala = _pr("rongga2", (.0025, .0025, .0025), .95); krom = _pr("krom2", (.72, .73, .75), .09, 1); cat = _m_cat(n, z["cat"])
    ld = _m_lampu("lampu_depan_" + n, _tex(c["front"], ref, kerja), False, 14 * nyala); ls = _m_lampu("lampu_samping_" + n, _tex(c["side"], ref, kerja), False, 5 * nyala); lb = _m_lampu("lampu_blk_" + n, _tex(c["rear"], ref, kerja), True, 1.5 * nyala); lbs = _m_lampu("lampu_blks_" + n, _tex(c["side"], ref, kerja), True, 1.5 * nyala); dal = _pr("dalam_kabin", (.010, .010, .011), .8)
    def zona(v, f, nn):
        q = v[f].mean(1); m = nn[f].mean(1); x, y, zz = np.abs(q[:, 0]), q[:, 1], q[:, 2]; a = lambda k: at(pt[k], gx, gz, x, zz); s = lambda k: at(pt[k], gy, gz, y, zz); return x, y, zz, m, a, s
    v, f, nn = g["body"]; x, y, zz, m, A, S = zona(v, f, nn); idx = np.zeros(len(f), int); fr, bl = y < -L / 2 + 1.05, y > L / 2 - .95; e = .004
    idx[(A("hitam_d") > -e) & (y < -L / 2 + .7) & (m[:, 1] < .5)] = 1; idx[(A("kisi") > -e) & (y < -L / 2 + .55)] = 2; idx[(A("lubang") > -e) & (y < -L / 2 + .6)] = 2; idx[(A("lampu") > -e) & fr & (m[:, 1] < .2)] = 3
    idx[(A("hitam_b") > -e) & bl] = 1; idx[(A("difuser") > -e) & bl] = 1; idx[(A("lampu_b") > -e) & bl & (m[:, 1] > .1)] = 4; idx[(S("vent") > -e) & (x > W * .25)] = 1
    def poli(P): return np.max([_sd(q, y, zz) for q in P], 0) if P else np.full(len(y), -9.)
    tegak = np.abs(m[:, 0]) > .72; idx[(poli(g["pts"]["lampu_s"]) > 0) & tegak & fr] = 5; idx[(poli(g["pts"]["lampu_bs"]) > 0) & tegak & bl] = 6
    for wy in g["wy"]: idx[(np.hypot(y - wy, zz - g["r"]) < g["r"] + .050) & (np.abs(m[:, 0]) < .55)] = 2
    idx[(zz < g["clr"] + .015) & (m[:, 2] < -.3)] = 2; idx[(zz < g["clr"] + .055)] = np.where(idx[zz < g["clr"] + .055] == 0, 1, idx[zz < g["clr"] + .055])
    ka, kb = z["kabin"]; hx = np.interp(zz, gz, np.nan_to_num(np.nanmax(g["xs"], 0))); dlm = (zz > g["clr"] + .10) & (y > ka - .02) & (y < kb + .02); keluar = (m[:, 0] * q_sign(v, f)) > 0; xsu = at(np.nan_to_num(g["xs"]), gy, gz, y, zz); yfu = RI((g["gxx"], gz), np.nan_to_num(g["yf"], nan=9), bounds_error=False, fill_value=9)(np.stack([x, zz], 1)); ybu = RI((g["gxx"], gz), np.nan_to_num(g["yb"], nan=-9), bounds_error=False, fill_value=-9)(np.stack([x, zz], 1)); zt = np.interp(y, *g["ztop"])
    idx[dlm & (idx == 0) & (xsu - x > .030) & (y - yfu > .030) & (ybu - y > .030) & (zt - zz > .040)] = 7
    # tepi hitam karet di sekeliling kaca
    tepi = ((S("jendela") > -.018) & (np.abs(m[:, 0]) > .3)) | ((A("kd") > -.016) & (y < .25) & (m[:, 1] < 0)) | ((A("kb") > -.016) & (y > .25) & (m[:, 1] > 0)); idx[tepi & (idx == 0)] = 8
    mats = [cat, doff, jala, ld, lb, ls, lbs, dal, piano]
    def pasang(nm, v, f, nn, idx, mats):
        us, f2 = np.unique(f, return_inverse=True); f2 = f2.reshape(f.shape); v2, n2 = v[us], nn[us]; me = bpy.data.meshes.new(nm); me.vertices.add(len(v2)); me.vertices.foreach_set("co", v2.ravel()); me.loops.add(f2.size); me.loops.foreach_set("vertex_index", f2.ravel().astype(np.int32)); me.polygons.add(len(f2)); me.polygons.foreach_set("loop_start", np.arange(0, f2.size, 3, dtype=np.int32))
        for q in mats: me.materials.append(q)
        me.polygons.foreach_set("material_index", idx.astype(np.int32)); me.update(calc_edges=True); me.shade_smooth()
        # UV depan / belakang / samping dipakai sesuai zona lampu
        x, y, zz = v2.T; F, R_, S_ = g["F"], g["R"], g["S"]; uf = np.stack([(x * F[3] + F[0]) / F[4], 1 - (F[1] - zz * F[2]) / F[5]], 1); ur = np.stack([(-x * R_[3] + R_[0]) / R_[4], 1 - (R_[1] - zz * R_[2]) / R_[5]], 1); us_ = np.stack([((y + L / 2) * S_[2] + S_[0]) / S_[4], 1 - (S_[1] - zz / S_[3] * S_[2]) / S_[5]], 1); li = np.repeat(idx, 3)[:, None]; w = f2.ravel(); uvw = np.where(np.isin(li, (4,)), ur[w], np.where(np.isin(li, (5, 6)), us_[w], uf[w])); me.uv_layers.new(name="u").data.foreach_set("uv", uvw.astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(n2.astype(np.float64)); o = bpy.data.objects.new(nm, me); col.objects.link(o); o.parent = bd; return o
    # pintu pengemudi (kanan, -X) dipisah pada engsel depan
    ds = engsel = None
    if z.get("pintu"):
        ds = _bulat([((u * g["S"][4] - g["S"][0]) / g["S"][2] - L / 2, (g["S"][1] - v_ * g["S"][5]) / g["S"][2] * g["S"][3]) for u, v_ in z["pintu"]], 1); ye = ds[:, 0].min() + .03; xe = float(np.nanmax(g["xs"][np.argmin(np.abs(gy - ye))])) - .05; engsel = bpy.data.objects.new("engsel_" + n, None); col.objects.link(engsel); engsel.parent = bd; engsel.location = (-xe, ye, 0)
        q0 = v[f].mean(1); pnt = (q0[:, 0] < 0) & (_sd(ds, y, zz) > 0) & (xsu - x < .16); idx[pnt & (idx == 7)] = 7
        po = pasang("pintu_" + n, v, f[pnt], nn, idx[pnt], mats); po.parent = engsel; po.location = (xe, -ye, 0); f = f[~pnt]; idx = idx[~pnt]
        yt = (ds[:, 0].min() + ds[:, 0].max()) / 2; _kotak("panel_pintu", (-xe + .035, yt, z["sabuk"] - .38), (.055, np.ptp(ds[:, 0]) - .16, .58), _pr("plastik_int", (.010, .010, .011), .65), engsel, .02).location -= Vector((-xe, ye, 0))
    pasang("bodi_" + n, v, f, nn, idx, mats)
    # kaca jendela & lensa lampu
    v, f, nn = g["glas"]; x, y, zz, m, A, S = zona(v, f, nn); k = ((S("jendela") > -.012) & (np.abs(m[:, 0]) > .3) & (x > .3)) | ((A("kd") > -.012) & (y < .25) & (m[:, 1] < 0) & (zz > .5)) | ((A("kb") > -.012) & (y > .25) & (m[:, 1] > 0) & (zz > .5))
    kc = bpy.data.materials.new("kaca_" + n); kc.use_nodes = True; N, K = kc.node_tree.nodes, kc.node_tree.links; N.clear(); tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (*z["kaca_tinta"], 1); gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .004; gl.inputs[0].default_value = (1, 1, 1, 1); fr_ = N.new("ShaderNodeFresnel"); fr_.inputs[0].default_value = 1.52; mx = N.new("ShaderNodeMixShader"); ou = N.new("ShaderNodeOutputMaterial"); K.new(fr_.outputs[0], mx.inputs[0]); K.new(tr.outputs[0], mx.inputs[1]); K.new(gl.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], ou.inputs[0])
    if engsel:
        kp = k & (v[f].mean(1)[:, 0] < 0) & (np.abs(m[:, 0]) > .3) & (_sd(ds, y, zz) > -.02); po = pasang("kaca_pintu_" + n, v, f[kp], nn, np.zeros(kp.sum(), int), [kc]); po.parent = engsel; po.location = -engsel.location; k &= ~kp
    pasang("kaca_" + n, v, f[k], nn, np.zeros(k.sum(), int), [kc]); v, f, nn = g["lens"]; x, y, zz, m, A, S = zona(v, f, nn); k = (A("lampu") > -.003) & (y < -L / 2 + 1.05) & (m[:, 1] < .2)
    ln = kc.copy(); ln.name = "lensa"; [q for q in ln.node_tree.nodes if q.type == "BSDF_TRANSPARENT"][0].inputs[0].default_value = (.94, .96, 1, 1); pasang("lensa_" + n, v, f[k], nn, np.zeros(k.sum(), int), [ln])
    # bilah kisi mengikuti lengkung hidung, bingkai kisi, pelat
    YF = RI((g["gxx"], gz), np.nan_to_num(g["yf"], nan=-L / 2 + .3), bounds_error=False, fill_value=None); YB = RI((g["gxx"], gz), np.nan_to_num(g["yb"], nan=L / 2 - .3), bounds_error=False, fill_value=None); XS = RI((gy, gz), np.nan_to_num(g["xs"], nan=W / 2 - .1), bounds_error=False, fill_value=None); yf = lambda x, zq: float(YF([[x, zq]])[0]); yb = lambda x, zq: float(YB([[x, zq]])[0]); xs = lambda y, zq: float(XS([[y, zq]])[0])
    Fm = lambda P: [((u * g["F"][4] - g["F"][0]) / g["F"][3], (g["F"][1] - v_ * g["F"][5]) / g["F"][2]) for u, v_ in P]
    def sisi(P):     # poligon di sisi +x; bila melintasi tengah, bingkai dibuka di garis tengah
        q = _bulat(Fm(P), 3); q = q * np.array([np.sign(q[np.argmax(np.abs(q[:, 0])), 0]), 1]); lintas = q[:, 0].min() < 0; f = q
        if lintas: k = q[:, 0] > .001; st = np.where(k & ~np.roll(k, 1))[0][0]; f = np.roll(q, -st, 0); f = f[f[:, 0] > .001]; f = np.r_[[[0, f[0, 1]]], f, [[0, f[-1, 1]]]]
        return q, f, not lintas
    def bilah(q, nb, dl, rad, m):
        lo, hi = q[:, 1].min(), q[:, 1].max()
        for i in range(1, nb):
            zq = lo + (hi - lo) * i / nb; xx = np.linspace(max(0, q[:, 0].min()), q[:, 0].max(), 60); xx = xx[_sd(q, xx, np.full(60, zq)) > .004]
            if len(xx) > 3: [_tabung("bilah", [(s * a, yf(a, zq) + dl, zq) for a in xx], rad, m, bd) for s in (-1, 1)]
    for P in z["depan"]["kisi"]:
        q, f, cy_ = sisi(P); kr = z.get("kisi_krom"); [_tabung("bingkai", [(s * a, yf(a, b_) - .004, b_) for a, b_ in f], kr or .0065, krom if kr else piano, bd, cy_) for s in (-1, 1)]; bilah(q, z["kisi_z"], .020, .0085 if kr else .0062, piano)
    for P in z["depan"]["lubang"]:
        q, f, cy_ = sisi(P); [_tabung("bingkai2", [(s * a, yf(a, b_) - .002, b_) for a, b_ in f], .0045, piano, bd, cy_) for s in (-1, 1)]
        if n == "m3": a0, b0 = Fm([(.248, .702)])[0]; a1, b1 = Fm([(.300, .846)])[0]; [_tabung("sirip", [(s * (abs(a0) + (abs(a1) - abs(a0)) * t), yf(abs(a0), b0) + .012, b0 + (b1 - b0) * t) for t in np.linspace(0, 1, 8)], .008, piano, bd) for s in (-1, 1)]
        else: bilah(q, 4, .020, .007, piano)
    if z.get("merah"):       # aksen merah bibir depan & rok samping (Agya)
        mr = _pr("aksen_merah", (.55, .010, .012), .25, 0, 1); zl = g["clr"] + .034; ex = W * (.30 if n == "agya_gr" else .24); [_tabung("merah", [(a, yf(a, zl) - .012, zl) for a in np.linspace(-ex, ex, 30)], .006, mr, bd) if n == "agya_gr" else None]
        for s in (-1, 1): _tabung("merah", [(s * (xs(a, zl) + .010), a, zl) for a in np.linspace(g["wy"][0] + .55, g["wy"][1] - .55, 30)], .006, mr, bd)
    pel = _pr("pelat2", (.010, .010, .011), .35, 0, .6); huruf = _pr("huruf2", (.80, .80, .78), .4)
    for (a, b_), sgn, yy in ((g["pts"]["pd"], -1, yf), (g["pts"]["pb"], 1, yb)):
        w_ = abs(a[0] - b_[0]); hh = abs(a[1] - b_[1]); zq = (a[1] + b_[1]) / 2; y0 = (min if sgn < 0 else max)(yy(0, zq), yy(w_ / 2, zq), yy(0, zq + hh / 2), yy(0, zq - hh / 2)) + sgn * .010; _kotak("pelat", (0, y0, zq), (w_, .012, hh), pel, bd, .006)
        cu = bpy.data.curves.new("tx", "FONT"); cu.body = c["pelat"]; cu.size = hh * .78; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = .0015; cu.font = bpy.data.fonts.load(str(Path(__file__).resolve().parents[5] / "assets/fonts/Oswald-Bold.ttf")); o = bpy.data.objects.new("tx", cu); col.objects.link(o); o.data.materials.append(huruf); o.location = (0, y0 + sgn * .0075, zq); o.rotation_euler = (math.pi / 2, 0, 0 if sgn < 0 else math.pi); o.parent = bd
    # celah pintu, gagang, garis bagasi, knalpot
    cel = _pr("celah", (.0008, .0008, .0008), 1.0)
    for P in g["pts"]["garis"]:
        q = _rapat(P, 60)
        for s in (-1, 1): _tabung("celah", [(s * (xs(a, b_) - .0005), a, b_) for a, b_ in q if a > g["wy"][0] and not np.hypot(a - g["wy"][1], b_ - g["r"]) < g["r"] + .05], .0032, cel, bd)
    if len(g["pts"]["garis_b"]): q = _rapat(g["pts"]["garis_b"], 90); _tabung("celah_b", [(a, yb(a, b_) - .0005, b_) for a, b_ in q], .0032, cel, bd)
    for a, b_ in g["pts"]["gagang"]:
        for s in (-1, 1): x0 = xs(a, b_); _kotak("gagang", (s * (x0 + .012), a, b_), (.022, .20, .030), krom if z.get("kisi_krom") else cat, bd, .011); _kotak("ceruk", (s * (x0 - .003), a, b_ - .004), (.010, .15, .062), jala, bd, .005)
    for a, b_ in g["pts"]["knalpot"]:
        y0 = float(yb(a, max(b_, g['clr'] + .10))) - .055; pv, pf = _lathe([(-.10, .046), (.0, .047), (.006, .045), (.004, .041), (-.10, .040)], 48); o = _mesh("knalpot", [(q[1] + a, y0 + q[0], q[2] + b_) for q in pv], pf, krom, bd); _kotak("kn", (a, y0 - .05, b_), (.078, .01, .078), jala, bd, .03)
    sx, sy_, szz = z["spion"]; cer = _pr("cermin", (.6, .65, .7), .02, 1)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(s * sx, sy_, szz)); o = bpy.context.object; o.scale = (.245, .125, .150); bpy.ops.object.transform_apply(scale=True, location=False)
        for vt in o.data.vertices:
            if vt.co.y < 0: vt.co.x *= .72; vt.co.z *= .66; vt.co.y *= 1.15
            if vt.co.x * s < 0: vt.co.z *= .70
        q = o.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = 3; o.data.shade_smooth(); o.data.materials.append(krom if z.get("kisi_krom") else cat); o.parent = bd; bpy.ops.mesh.primitive_uv_sphere_add(radius=.5, location=(s * sx, sy_ + .050, szz)); o = bpy.context.object; o.scale = (.180, .010, .100); o.data.materials.append(cer); o.data.shade_smooth(); o.parent = bd; bx = xs(sy_ + .02, z["sabuk"] - .01); _tabung("tangkai", [(s * (bx - .02), sy_ + .02, z["sabuk"] - .005), (s * (bx + .05), sy_ + .01, szz - .075), (s * (sx - .06), sy_, szz - .05)], .017, piano, bd)
    interior(n, g, bd, z)
    xw = W / 2 - c["ban"] / 2 - .012
    for i, yy in enumerate(g["wy"]):
        for s in (-1, 1):
            hub = bpy.data.objects.new(f"hub_{'DB'[i]}{'KR'[s > 0]}", None); col.objects.link(hub); hub.parent = root; hub.location = (s * xw, yy, g["r"]); rd = roda(f"roda_{'DB'[i]}{'KR'[s > 0]}", g["r"], c["ban"], c["velg"], s, hub); rd.location = (0, 0, 0); n0 = len(bpy.data.objects); _kaliper(hub, s * c["ban"] * .02, 0, 0, g["r"] * .72, s, (.55, .012, .01) if n == "m3" else (.05, .05, .055), i == 0)
    root["jari"] = g["r"]; root["nama"] = n; return root


def q_sign(v, f): return np.sign(v[f].mean(1)[:, 0])


def atur(root, jarak=0., belok=0., angguk=0., guling=0., naik=0., frame=None, pintu=None):
    """jarak (m) -> putaran roda; belok (derajat) roda depan; angguk/guling (derajat), naik (m) = gerak suspensi bodi."""
    n = root["nama"]; R_ = math.radians
    for o in root.children_recursive:
        if o.name.startswith("roda_"): o.rotation_euler = (jarak / root["jari"], 0, 0); frame is not None and o.keyframe_insert("rotation_euler", frame=frame)
        elif o.name.startswith("hub_D"): o.rotation_euler = (0, 0, R_(belok)); frame is not None and o.keyframe_insert("rotation_euler", frame=frame)
        elif o.name.startswith("sasis_"): o.rotation_euler = (R_(angguk), R_(guling), 0); o.location = (0, 0, naik); frame is not None and (o.keyframe_insert("rotation_euler", frame=frame), o.keyframe_insert("location", frame=frame))
        elif o.name.startswith("engsel_") and pintu is not None: o.rotation_euler = (0, 0, R_(pintu)); frame is not None and o.keyframe_insert("rotation_euler", frame=frame)
        elif o.name.startswith("setir_"): o.rotation_euler = (R_(64), 0, R_(belok * 6)); frame is not None and o.keyframe_insert("rotation_euler", frame=frame)


def studio(root, out, sudut, W_=1000, sp=24, ut=2, D=9.6, tz=.68, cz=1.35, lens=62):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = sp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 7; sc.cycles.transparent_max_bounces = 12; sc.render.threads_mode = "FIXED"; sc.render.threads = ut
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(_pr("lantai", (.035, .036, .04), .22)); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .13, .20, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .30
    for loc, e, sx, sy, cl in (((0, .5, 5.2), 420, 2.6, 6.5, (1, .96, .92)), ((-6, -2, 2.2), 260, .5, 7, (1, .88, .72)), ((6, -1, 2.0), 240, .5, 7, (.74, .85, 1)), ((0, 7, 2.6), 220, 7, .5, (.8, .88, 1)), ((-2, -9, 2.6), 200, 5, .4, (1, .95, .9))):
        l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy; l.color = cl; q = bpy.data.objects.new("a", l); q.location = loc; q.rotation_euler = (Vector((0, 0, .5)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(q)
    cd = bpy.data.cameras.new("c"); cd.lens = lens; cm = bpy.data.objects.new("c", cd); sc.collection.objects.link(cm); sc.camera = cm; sc.render.resolution_x = W_; sc.render.resolution_y = int(W_ * .56); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    for a in sudut: t = math.radians(a); cm.location = (-D * math.sin(t), -D * math.cos(t), cz); cm.rotation_euler = (Vector((0, 0, tz)) - cm.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{out}/v2_{root['nama']}_{int(a)}.png"; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    n, ref, kerja, out, sud, W_, sp, ut = sys.argv[1:9]; bpy.ops.wm.read_factory_settings(use_empty=True); import time; t = time.time(); r = buat(n, ref, kerja); print("bangun", round(time.time() - t), "dtk", flush=True); atur(r, .3, 12 if "belok" in sys.argv else 0, pintu=62 if "pintu" in sys.argv else None); studio(r, out, [float(q) for q in sud.split(",")], int(W_), int(sp), int(ut)); print("selesai", round(time.time() - t), flush=True)
