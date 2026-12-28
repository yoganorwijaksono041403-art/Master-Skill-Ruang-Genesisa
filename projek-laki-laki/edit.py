"""Penyuntingan film 'Laki-laki': 32 shot tersinkron kata, subtitle, transisi, SFX."""
import json, math, sys, os
from dataclasses import replace
import film as F
from film import *
from animate import FOOT_Y
WD = json.load(open(P / "build/words.json"))
w = lambda i: WD[i][1]
VO_END = 102.03; TAIL = 104.9
SH = []
import character as CH, re
for v_ in CH.EXPRESSIONS.values():                     # tanpa ikon komik (urat marah, keringat, tanda seru); air mata tetap
    if isinstance(v_, dict) and "extras" in v_: v_["extras"] = [x for x in v_["extras"] if x == "tears"]
VIS = dict(a=(1.0, .92), i=(1.12, .30), e=(1.06, .52), o=(.70, .78), u=(.48, .46)); TRV = []
for wd_, a_, b_ in WD:                                 # bentuk bibir per bunyi
    vs = [(VIS[q], 1.7, 0) if q in VIS else ((.92, 0.), .95, 1) if q in "mbp" else ((.90, .10), .9, 0) if q in "fv" else ((.95, .20), .75, 0) for q in re.sub(r"[^a-z]", "", wd_.lower()).replace("ng", "9").replace("ny", "8")] or [((.95, .2), 1, 0)]; tt_ = sum(q[1] for q in vs); x_ = a_; b_ = max(b_, a_ + .09)
    for sh_, d_, l_ in vs: y_ = x_ + (b_ - a_) * d_ / tt_; TRV.append((x_, y_, sh_, l_)); x_ = y_
def _bibir(T):
    e = mouth(); q = T * FPS; lv = float(np.interp(q, np.arange(len(e)), e)) if 0 <= q < len(e) else 0
    if lv < .08: return None
    ws = [(math.exp(-(((x + y) / 2 - T) / max(.034, (y - x) * .55)) ** 2), sh, l, x, y) for x, y, sh, l in TRV if x - .09 < T < y + .09]
    if not ws: return (.95, .12 * lv)
    for k, sh, l, x, y in ws:
        if l and x - .012 <= T <= y + .012: return (.95, 0.)
    n = sum(k[0] for k in ws); return (sum(k[0] * k[1][0] for k in ws) / n, sum(k[0] * k[1][1] for k in ws) / n * (.36 + .46 * min(1, lv)))
def bibir(T):
    L_ = [_bibir(T + k) for k in (-.012, 0, .012)]; K_ = [x for x in L_ if x]; return (sum(x[0] for x in K_) / len(K_), sum((x or (0, 0))[1] for x in L_) / 3) if K_ else None
def rapi(c, T):
    c = dict(c, tenang=True); p_ = dict(c.get("prm", {})); p_["energy"] = min(p_.get("energy", .45), .32); c["prm"] = p_
    if c.get("speak"): o_ = c.get("post"); c["post"] = lambda p, t: replace(o_(p, t) if o_ else p, mouth_open=0., mouth_shape=bibir(T))
    return c
def shot(n, plate, i, cast=(), cam=None, L=None, sb=.5, post=None, pre=None, tr="cut", g=None, sfx=(), hide=(), t=None, amb="ruang"):
    SH.append(dict(n=n, pl=plate, t0=0.0 if i == 0 else (t if t is not None else w(i) - .12), cast=list(cast), cam=cam or (lambda u, t: {}), L=L or {}, sb=sb, pre=pre, post=post, tr=tr, g=g or {}, sfx=list(sfx), hide=set(hide), amb=amb))
def P3(cx, pos): X, Y, Z = world(cx.pl, pos); return (*cx.cam.out(X, Y, Z), Z)
WARM = dict(key=(1.0, .86, .68), amb=(.42, .38, .36), rim=(.8, .62, .42)); COOL = dict(key=(.72, .84, 1.0), amb=(.36, .4, .48), rim=(.55, .72, 1.0))
NIGHT = dict(key=(.62, .72, 1.0), amb=(.26, .29, .38), rim=(.42, .56, .95), k=.85); SUN = dict(key=(1.05, .8, .55), amb=(.46, .4, .4), rim=(1, .66, .36))
def talk(a): return a
# ================================================================== S1
def lamps(cx): rain(cx.d, cx.t, 200, .8); mist(cx.d, cx.t, .16, (.45, .48, .56))
CROWD = ("ll_teman1", "ll_teman3", "ll_pria", "ll_teman2", "ll_teman4", "ll_kemeja")
def crowd_walk(y, xs, v, sd=0, names=CROWD, act="walk", dr=1): return [dict(ch=names[(i + sd) % len(names)], pos=(0, y), path=[(0, x, y + .15 * (i % 2)), (12, x + dr * v * 12, y + .15 * (i % 2))], act=act, t0=-.31 * i - 1, seed=i + sd, ex=("lelah", "serius", "renung", "tenang")[i % 4], prm=dict(direction=dr)) for i, x in enumerate(xs)]
shot("s01", "jalan_hujan", 0, crowd_walk(2.2, (-2.6, -1.3, .1, 1.5), .42) + crowd_walk(.6, (2.9, 1.7), .4, 3, dr=-1) + [dict(ch="rg-main", pos=(0, -1.75), act="talk", ex=[(0, "misterius"), (1.2, "tajam")], prm=dict(energy=.35), speak=True)],
     lambda u, t: dict(tz=.15 + .75 * u, tx=-.18 + .2 * u, ty=.05, zoom=1.02), dict(NIGHT, refl=.32), .6, post=lamps, g=dict(sat=1.1, con=1.12), sfx=[(0, "boom", .5)], amb="hujan")
# ================================================================== S2 beban kata
WI = (7, 10, 13, 16, 19, 24); NM = ("SAKIT", "JELEK", "MISKIN", "BINGUNG", "MENGELUH", "LEMAH"); HT = .46; T2 = w(5) - .12
def load(t): return sum(1.0 * ez((t - w(i) + .02) / .16) for i in WI)            # jumlah lempeng yang sudah menimpa (t global)
def sag(t): 
    n = load(t); k = sum(math.exp(-(t - w(i)) * 5) * math.sin((t - w(i)) * 22) * .05 for i in WI if 0 <= t - w(i) < 1.2); return .055 * n + .012 * n * n * .55 + k * .6
def carry(tg):
    def f(p, t):
        T = tg + t; n = load(T); dy = sag(T) / 1.78 * BODY; tr = math.sin(T * 31) * .25 * max(0, n - 2) * .5
        return replace(p, view="front", hands_local=False, root_dy=dy, lean=math.sin(T * 1.3) * .5 + tr, hand_L=(-17, -53.5 + tr), hand_R=(17, -53.5 - tr), bend_L=1, bend_R=-1, foot_L=(-6 - .5 * n, FOOT_Y - 1), foot_R=(6 + .5 * n, FOOT_Y - 1), head_tilt=min(8, 1.5 * n), seat=None)
    return f
def slabs(cx, lift=None):
    T = cx.T
    for k, i in enumerate(WI):
        ti = w(i); q = T - ti
        if q < -.34 and lift is None: continue
        z = 1.80 - sag(T) + HT * .5 + k * HT * .93; x = (.05, -.07, .08, -.05, .06, 0)[k]; rot = (.8, -1.4, 1.2, -.9, 1.5, -.5)[k]; al = 1
        if lift is not None: 
            u = ez((T - lift - .11 * (5 - k)) / 1.3); z += u * (3.4 + .5 * k); x += u * (.5 if k % 2 else -.5); rot += u * (16 if k % 2 else -14)
        elif q < 0: z += 4.6 * (1 - ((q + .34) / .34) ** 2)
        else: z += .05 * math.exp(-q * 9) * abs(math.sin(q * 26))
        sx, sy, m, Z = P3(cx, (x, -.12, z)); sprite(cx.d, "slab" + NM[k], 0, sx, sy, 1.62 * m * 1.06, rot, al, None, None, .35, 1.02 if q > .5 else 1.12)
    if lift is None:
        for k, i in enumerate(WI):
            sx, sy, m, Z = P3(cx, (0, -.12, 1.80 - sag(T) + k * HT * .93)); puff(cx.d, T - w(i), sx, sy, 1.1 * m, k, .5, (.5, .47, .43))
def shake(T): 
    s = sum(math.exp(-(T - w(i)) * 7) * (.011 + .002 * k) for k, i in enumerate(WI) if 0 <= T - w(i) < .9); return s * math.sin(T * 71), s * math.cos(T * 83)
ONLOOK = [dict(ch=c, pos=p, act=a, ex=e, seed=j, dim=.55, focus=2.2) for j, (c, p, a, e) in enumerate((("ll_bos", (-2.15, 3.4), "menyilang", "dominan"), ("ll_wanita", (-1.35, 4.2), "berkacak", "skeptis"), ("ll_guru", (1.25, 4.1), "menyilang", "tajam"), ("ll_teman1", (2.1, 3.5), "tangan_saku", "sinis"), ("ll_ibu", (-2.9, 5.2), "berkacak", "kesal"), ("ll_teman3", (2.9, 5.0), "menyilang", "skeptis")))]
AUL = dict(key=(1.1, .95, .76), amb=(.26, .28, .36), rim=(.6, .75, 1.1), dir=(0, .9, .45), refl=.16)
EXL = [(0, "serius"), (w(10) - T2, "kesal"), (w(16) - T2, "cemas"), (w(19) - T2, "stres")]
def aula(n, plate, i, cam, ex, t=None, tr="cut", hide=()):
    t0 = t if t is not None else w(i) - .12
    def c2(u, t_): a, b = shake(t0 + t_); return dict(cam(u, t_), sx=a, sy=b)
    shot(n, plate, i, ONLOOK + [dict(ch="ll_kemeja", pos=(0, 0), act="mengangkat", ex=ex, post=carry(t0))], c2, AUL, .75, post=lambda cx: (slabs(cx), dust(cx.d, cx.T, 110, 4, k=1.3)), tr=tr, t=t, hide=hide, g=dict(con=1.12, lift=.02), sfx=[(w(q) - t0 - .3, "whoosh", .45) for q in WI if w(q) > t0 and w(q) < t0 + 4.4 and True] + [(w(q) - t0, "slab", .75 + .06 * k) for k, q in enumerate(WI) if w(q) > t0], amb="aula")
aula("s02a", "aula_lebar", 5, lambda u, t: dict(tz=.3 + 2.0 * u, ty=.12), [(0, "serius"), (2, "kesal")], tr="dip", hide=(7, 10, 13))
aula("s02b", "aula_dekat", 14, lambda u, t: dict(tz=-.35, tx=-.25 + .45 * u, ty=.42), [(0, "cemas"), (2.4, "stres")], hide=(16, 19))
aula("s02c", "aula_lebar", 20, lambda u, t: dict(tz=2.5 - .8 * u, ty=.12), [(0, "stres"), (1.6, "putus_asa")], hide=(24,))
# ================================================================== S3 superman
def hero(p, t): g_ = math.sin(t * 3.1) * 4 + math.sin(t * 7.3) * 1.6; return replace(p, coat_wind=11 + g_, coat_flare=7 + abs(g_) * .5, head_tilt=-3)
shot("s03", "atap", 25, [dict(ch="ll_jubah", pos=(0, -1.2), z=.08, act="berkacak", ex=[(0, "serius"), (.7, "determinasi")], post=hero)], lambda u, t: dict(tz=.2 + .8 * u, ty=-.12 + .3 * u, tx=.12 - .2 * u), dict(key=(1, .74, .5), amb=(.3, .3, .42), rim=(1, .6, .32)), .55, post=lambda cx: (mist(cx.d, cx.t, .1, (.4, .35, .45)), dust(cx.d, cx.t * 6, 60, 9, (1, .75, .5), 1)), tr="whip", g=dict(sat=1.15, con=1.1), sfx=[(.5, "kain", .8), (w(27) - w(25), "impact", .5)], amb="angin")
# ================================================================== S4-S9 dicap
shot("s04", "kantor_bos", 28, [dict(ch="ll_karyawati", pos=(-1.35, 3.0), act="look_around", ex="khawatir", focus=1.5), dict(ch="ll_teman2", pos=(1.6, 2.7), act="diam", ex="was_was", focus=1.5), dict(ch="ll_pria", pos=(-.42, .15), act="menunduk", ex=[(0, "cemas"), (1.1, "sedih")], seed=4), dict(ch="ll_bos", pos=(.52, .05), act="diam", acts=[(w(30) - w(28), "point_at")], ex=[(0, "kesal"), (w(30) - w(28), "marah_besar")], prm=dict(partner_dx=-46, direction=-1, energy=.7), hgt=1.05)],
     lambda u, t: dict(tz=.1 + .45 * ez(u * 1.4), tx=.1 * u, sx=.006 * math.sin(t * 60) * math.exp(-max(0, t - 1.2) * 5) * (t > 1.2)), COOL, .5, tr="whip", sfx=[(w(30) - w(28), "impact", .55)], amb="kantor", g=dict(sat=.95))
def stamp(word, i, y=.192):
    def f(cx):
        t = cx.T - w(i); a = -.62
        if t < a: return
        e = eo((t - a) / .3); hit = .02; fr = (t - hit + .24) / .24 * 6 if t < hit else 7 + (t - hit) * 16
        yy = H * (y - .5 * (1 - e)); s_ = 1 + .03 * math.exp(-max(0, t - hit) * 14) * (t > hit); sprite(cx.d, "stamp" + word, min(19, max(0, fr)), W * .5, yy, W * .80 * s_, -3 + 1.5 * math.sin(cx.t * .9), 1, sh=.55)
    return f
shot("s05", "dapur", 32, [dict(ch="ll_kemeja", pos=(-.48, .1), act="carry_box", ex=[(0, "penuh_harap"), (1.3, "kecewa")]), dict(ch="ll_wanita", pos=(.52, .15), act="menyilang", ex=[(0, "skeptis"), (.8, "kesal")], prm=dict(direction=-1))], lambda u, t: dict(tz=.15 + .35 * u, tx=-.15 + .22 * u, ty=.3), WARM, .5, post=lambda cx: (dust(cx.d, cx.t, 50, 5), stamp("PATRIARKI", 35)(cx)), tr="cut", hide=(35,), sfx=[(w(35) - w(32) - .5, "whoosh", .4), (w(35) - w(32) + .13, "stempel", 1)], amb="rumah")
def signf(cx):
    t = cx.T - w(39) + .1
    if t < 0: return
    a = 26 * math.exp(-t * 2.4) * math.cos(t * 7.5); dz = 1.9 * (1 - eo(t / .28)); sx, sy, m, Z = P3(cx, (-.02, -.25, 1.02 + dz)); nx, ny, *_ = P3(cx, (-.02, -.25, 1.36 + dz)); wd = .98 * m
    ax, ay = nx + math.sin(math.radians(a)) * (sy - ny), ny + math.cos(math.radians(a)) * (sy - ny); lay = np.zeros((H, W), np.float32)
    for s in (-1, 1):
        ex_, ey_ = ax + s * wd * .33 * math.cos(math.radians(a)), ay - wd * .2 - s * wd * .33 * math.sin(math.radians(a)); cv2.line(lay, (int(nx + s * m * .09), int(ny)), (int(ex_), int(ey_)), 1., max(2, int(m * .012)), cv2.LINE_AA)
    cx.d *= (1 - lay[..., None]); cx.d += lay[..., None] * np.array((.5, .38, .24), np.float32); sprite(cx.d, "sign", 0, ax, ay, wd, a, 1, sh=.35, bri=1.4)
FR = lambda c, x, y, a, e, s, **k: dict(ch=c, pos=(x, y), act=a, ex=e, seed=s, **k)
shot("s06", "taman", 36, [FR("ll_teman3", -1.0, 1.3, "laugh", "tertawa", 2), FR("ll_teman2", .92, 1.2, "point_at", "tertawa", 5, prm=dict(partner_dx=-50, direction=-1)), FR("ll_teman4", 1.5, 1.9, "giggle", "tertawa", 8), dict(ch="ll_pria", pos=(0, 0), act="scratch_head", ex=[(0, "berpikir"), (1.6, "malu")], acts=[(1.35, "menunduk")])], lambda u, t: dict(tz=.05 + .5 * u, tx=.25 - .35 * u), dict(SUN, dir=(.6, .55, .58)), .55, post=lambda cx: (signf(cx), dust(cx.d, cx.t, 60, 6)), tr="fade", hide=(39, 40), sfx=[(w(39) - w(36) - .05, "kayu", .8)], amb="taman")
shot("s07", "kafe", 41, [FR("ll_teman4", -1.5, 1.9, "minum", "tenang", 3, focus=1.8), FR("ll_teman1", 1.75, 2.3, "talk_to", "sinis", 6, focus=1.8, prm=dict(partner_dx=-40, direction=-1)), dict(ch="ll_pria", pos=(-.46, .1), act="terbuka", ex=[(0, "malu"), (1.4, "sakit_hati")], acts=[(1.3, "menunduk")]), dict(ch="ll_wanita", pos=(.5, .1), act="diam", acts=[(.5, "berkacak")], ex=[(0, "menilai"), (1.2, "sinis")], prm=dict(direction=-1))], lambda u, t: dict(tz=.1 + .4 * u, tx=.18 - .3 * u, ty=.3), WARM, .5, post=lambda cx: stamp("MOKONDO", 45)(cx), hide=(45,), sfx=[(.25, "koin", .5), (w(45) - w(41) - .5, "whoosh", .4), (w(45) - w(41) + .13, "stempel", 1)], amb="kafe")
def phone(cx):
    t = cx.T - w(48)
    if t < 0: return
    e = eo(t / .5); sprite(cx.d, "phone", 15 * eo(t / .7), W * (-.35 + .63 * e), H * (.245 + .006 * math.sin(cx.t * 2)), W * .70, 0, 1, sh=.5)
    if t > .42: glow(cx.d, W * .28, H * .25, W * .16, (1, .25, .3), .10 * math.exp(-(t - .42) * 3))
shot("s08", "ruang_b", 46, [dict(ch="ll_kemeja", pos=(-.35, .35), act="duduk", ex=[(0, "renung"), (1.4, "lelah")], prm=dict(direction=1)), dict(ch="ll_wanita", pos=(.75, .2), act="berkacak", acts=[(w(48) - w(46), "talk_to")], ex=[(0, "merajuk"), (1.0, "marah")], prm=dict(partner_dx=-50, direction=-1))], lambda u, t: dict(tz=.05 + .45 * u, tx=-.12 + .12 * u, ty=.22), dict(WARM, k=.85, amb=(.32, .32, .4)), .5, post=phone, tr="fade", hide=(49, 50), sfx=[(w(48) - w(46), "whoosh", .35), (w(49) - w(46) - .05, "notif", .8)], amb="rumah", g=dict(ev=1.55))
def gauge(cx):
    t = cx.t - .15; e = eo(t / .45); T = cx.T; tm = w(53) - w(51) + .35
    if t < 0: return
    fr = 17 * clamp((cx.t - .5) / tm) if T < w(56) - .35 else 19 + (T - w(56) + .35) * 22
    k = math.exp(-max(0, T - w(56) - .05) * 6) * (T > w(56) + .05); sprite(cx.d, "gauge", min(27, fr), W * .5 + k * W * .012 * math.sin(T * 70), H * (.255 - .4 * (1 - e)), W * .66, 0, 1, sh=.55, bri=1 + .15 * k)
shot("s09", "proyek", 51, [FR("ll_teman4", -1.9, 2.6, "carry_box", "fokus", 2, focus=1.2), *[dict(c, focus=1.2) for c in crowd_walk(3.4, (1.9,), .35, 1, act="carry_box", dr=-1)], dict(ch="ll_proyek", pos=(0, -1.7), act="hammer", ex=[(0, "determinasi"), (2.1, "lelah"), (2.9, "kecewa")], acts=[(1.75, "wipe_sweat"), (w(56) - w(51) - .1, "exhausted")], prm=dict(energy=.8)), FR("ll_bos", 1.12, -.7, "menyilang", "skeptis", 5, acts=[(w(54) - w(51), "menggeleng")])], lambda u, t: dict(tz=.1 + .6 * u, tx=-.2 + .3 * u, ty=.35), dict(SUN, dir=(-.6, .5, .6)), .6, post=lambda cx: (dust(cx.d, cx.t, 90, 7, k=1.2), gauge(cx)), tr="fade", hide=(56, 57), sfx=[(.45, "palu", .7), (1.05, "palu", .7), (.2, "whoosh", .3), (w(56) - w(51), "gagal", .7)], amb="proyek")
# ================================================================== S10-S12 dimarahi seumur hidup (komposisi sama, anak tumbuh)
shot("s10", "ruang_a", 58, [dict(ch="ll_bocah", pos=(-.46, .0), act="diam", acts=[(w(60) - w(58), "menunduk")], ex=[(0, "takut"), (1.2, "sedih")]), dict(ch="ll_ibu", pos=(.44, .1), act="berkacak", acts=[(w(60) - w(58) - .1, "point_at")], ex=[(0, "kesal"), (w(60) - w(58), "marah")], prm=dict(partner_dx=-44, direction=-1, energy=.6))], lambda u, t: dict(tz=.35 + .4 * u, ty=-.05), WARM, .5, post=lambda cx: dust(cx.d, cx.t, 60, 8), tr="fade", sfx=[(w(60) - w(58), "impact", .3)], amb="rumah", g=dict(warm=.05, sat=.9))
shot("s11", "kelas", 62, [FR("ll_remaja", -1.35, 1.0, "look_around", "khawatir", 3, focus=1.4), FR("ll_teman4", 1.45, 1.0, "giggle", "tertawa", 4, hgt=.92, focus=1.4), dict(ch="ll_remaja", pos=(-.46, -.1), act="diam", acts=[(w(63) - w(62), "menunduk")], ex=[(0, "cemas"), (1, "malu")], seed=9), dict(ch="ll_guru", pos=(.46, 0), act="diam", acts=[(w(63) - w(62) - .1, "wag_finger")], ex=[(0, "tajam"), (.8, "marah")], prm=dict(direction=-1, energy=.6))], lambda u, t: dict(tz=.25 + .4 * u), WARM, .5, post=lambda cx: dust(cx.d, cx.t, 80, 9), tr="whip", sfx=[(w(63) - w(62), "impact", .35)], amb="kelas")
shot("s12", "kantor_siang", 65, [FR("ll_karyawati", 1.7, 2.6, "laptop", "khawatir", 3, focus=1.5), FR("ll_teman1", -1.7, 2.9, "telepon", "was_was", 4, focus=1.5), dict(ch="ll_pria", pos=(-.46, 0), act="diam", acts=[(w(66) - w(65), "menunduk")], ex=[(0, "serius"), (1, "stres")], seed=9), dict(ch="ll_bos", pos=(.48, 0), act="diam", acts=[(w(66) - w(65) - .1, "shake_fist")], ex=[(0, "kesal"), (.8, "marah_besar")], prm=dict(direction=-1, energy=.7), hgt=1.05)], lambda u, t: dict(tz=.25 + .5 * u), COOL, .5, tr="whip", sfx=[(w(66) - w(65), "impact", .45)], amb="kantor")
def ringsf(cx):
    t = cx.T - w(69) + .15
    if t < 0: return
    o = 1 - ez((t - 1.55) / .45)
    if o <= 0: return
    e = eo(t / .5); sprite(cx.d, "rings", 33 * clamp(t / 1.25), W * .5, H * (.2 + .02 * (1 - e)) - H * .06 * (1 - o), W * .62 * (.8 + .2 * e), 0, e * o, sh=.3); glow(cx.d, W * .5, H * .2, W * .2, (1, .8, .45), .22 * math.exp(-((t - 1.1) * 4) ** 2))
shot("s13", "teras", 68, [dict(ch="ll_pria", pos=(-.42, .9), act="diam", ex=[(0, "tersenyum"), (2.4, "bijak"), (3.2, "determinasi")], acts=[(w(71) - w(68), "hand_on_heart")]), dict(ch="ll_istri", pos=(.3, .95), act="diam", ex="tersenyum", acts=[(w(74) - w(68), "nod")]), dict(ch="ll_putri", pos=(.95, .75), path=[(1.7, 3.6, .75), (2.75, .98, .75)], act="run", acts=[(2.75, "giggle")], ex="senang", prm=dict(direction=-1)), dict(ch="ll_bocah", pos=(-1.1, .7), path=[(1.9, -3.4, .7), (2.95, -1.08, .7)], act="run", acts=[(2.95, "wave")], ex="senang", prm=dict(direction=1), seed=6)], lambda u, t: dict(tz=.8 - .7 * u, tx=-.02 - .06 * u, ty=.02), SUN, .55, post=lambda cx: (dust(cx.d, cx.t, 60, 10), ringsf(cx)), tr="fade", sfx=[(w(69) - w(68) - .05, "cincin", .7), (1.9, "langkah", .5)], amb="sore")
ST = (("ll_bocah", .5, 0), ("ll_remaja", .68, 1), ("ll_pria", .86, 2), ("ll_kemeja", 1.02, 0), ("ll_tua", 1.2, 1))
def carryback(k):
    def f(p, t): return replace(p, lean=p.lean + 9 + 3.2 * k, head_tilt=4 + k)
    return f
def bould(cx):
    for k, (c, r_, b) in enumerate(ST):
        x = .95 - 1.36 * k + 1.0 * cx.t; hg = {"ll_bocah": .72, "ll_remaja": .92}.get(c, 1.0); bob = .02 * math.sin((cx.t + .31 * k) * 7.5); sx, sy, m, Z = P3(cx, (x - .17 - .22 * r_, 4.6, (1.02 + .02 * k) * hg + r_ * .16 + bob)); sprite(cx.d, f"boulder{b}", 0, sx, sy, r_ * m, 8 - 2 * k, 1, bri=.62)
shot("s14", "jalan", 77, [dict(ch=c, pos=(0, 4.5), path=[(0, .95 - 1.36 * k, 4.5), (8, 8.95 - 1.36 * k, 4.5)], act="walk_tired" if k > 1 else "walk", ex=("serius", "serius", "determinasi", "lelah", "lelah")[k], t0=-.31 * k, seed=k, prm=dict(direction=1), post=carryback(k)) for k, (c, r_, b) in enumerate(ST)], lambda u, t: dict(tz=.5 + .35 * u, tx=.2 - .4 * u, ty=.02, zoom=1.42), dict(key=(1.05, .62, .36), amb=(.27, .2, .22), rim=(1.3, .72, .35), dir=(.5, .5, .2), back=True), .55, pre=bould, post=lambda cx: (dust(cx.d, cx.t, 90, 11, (1, .72, .42), 1.3), mist(cx.d, cx.t, .10, (.8, .45, .28), y0=.6)), tr="dip", sfx=[(.4 + .55 * k, "langkahberat", .5) for k in range(9)], amb="angin", g=dict(sat=1.12, con=1.1))
# ================================================================== S15 jeda
shot("s15", "don", 85, [dict(ch="rg-main", pos=(0, -1.25), act="talk", ex=[(0, "renung"), (1.0, "bijak"), (2.0, "tajam")], prm=dict(energy=.25), speak=True)], lambda u, t: dict(tz=.1 + .75 * u, tx=-.12 + .12 * u), dict(WARM, k=.92, amb=(.28, .27, .32)), .55, post=lambda cx: dust(cx.d, cx.t, 90, 12), tr="dip", sfx=[(.05, "sub", .5), (1.2, "tik", .5), (2.2, "tik", .5)], amb="aula")
# ================================================================== S16-17 cahaya yang dibagi
def orbs(cx):
    src = P3(cx, (0, .05, 1.12)); T0 = w(94) - w(89) - .9; lv = 1 - .75 * ez((cx.t - T0) / 2.2); glow(cx.d, src[0], src[1], src[2] * .34, (1, .7, .32), .5 * lv)
    for j, (x, y, z) in enumerate(((-.86, .4, 1.15), (.86, .4, 1.15), (-.52, -.5, .62), (.52, -.5, .62))):
        X = P3(cx, (x, y - .2, z)); got = 0
        for n in range(9):
            q = (cx.t - T0 - .13 * j - n * .17) / .85
            if q >= 1: got += 1
            if 0 < q < 1:
                u = ez(q); mx, my = (src[0] + X[0]) / 2, min(src[1], X[1]) - src[2] * (.5 + .05 * n); a, b = (1 - u) ** 2 * src[0] + 2 * u * (1 - u) * mx + u * u * X[0], (1 - u) ** 2 * src[1] + 2 * u * (1 - u) * my + u * u * X[1]; glow(cx.d, a, b, src[2] * .035, (1, .85, .55), 1.1); glow(cx.d, a, b, src[2] * .11, (1, .62, .28), .35)
        glow(cx.d, X[0], X[1], src[2] * .3, (1, .74, .4), .05 * got)
FAM = lambda act1="diam": [dict(ch="ll_istri", pos=(-.86, .45), act="diam", ex=[(0, "renung"), (1.9, "tersenyum")]), dict(ch="ll_ibu", pos=(.86, .45), act="diam", ex=[(0, "renung"), (2.0, "bahagia")], acts=[(2.2, "nod")]), dict(ch="ll_bocah", pos=(-.52, -.45), act="diam", acts=[(2.2, "clap")], ex=[(0, "sedih"), (2.0, "tertawa")]), dict(ch="ll_putri", pos=(.52, -.45), act="diam", acts=[(2.3, "jump")], ex=[(0, "sedih"), (2.1, "senang")])]
shot("s16", "ruang_c", 89, FAM() + [dict(ch="ll_pria", pos=(0, .2), act="diam", acts=[(.5, "welcome_arms"), (2.9, "menunduk")], ex=[(0, "tersenyum"), (2.6, "lelah")], dim=lambda t: 1.05 - .5 * ez((t - 1.3) / 2.2))], lambda u, t: dict(tz=.15 - .3 * u, ty=.05), dict(WARM, amb=(.36, .32, .32)), .5, post=lambda cx: (orbs(cx), dust(cx.d, cx.t, 60, 13)), tr="fade", sfx=[(w(94) - w(89) - .85, "kilau", .6), (w(94) - w(89) + .1, "kilau", .4)], amb="rumah", g=dict(warm=.04))
def lampf(cx):
    f = 1 + .22 * math.sin(cx.T * 11) + .12 * math.sin(cx.T * 23); k = .8 * (1 - .82 * ez((cx.T - w(99)) / 2.0)) * f; sx, sy, m, Z = P3(cx, (.50, -.45, .29)); sprite(cx.d, "lamp", 0, sx, sy, .34 * m, 0, 1, bri=.35 + .55 * k, sh=.3); glow(cx.d, sx, sy - .02 * m, .05 * m, (1, .75, .4), 1.0 * k); glow(cx.d, sx, sy, .35 * m, (1, .55, .22), .38 * k)
shot("s17", "kamar", 97, [dict(ch="ll_kemeja", pos=(-.1, -.1), act="duduk", ex=[(0, "lelah"), (1.6, "kecewa")], prm=dict(direction=1), acts=[], post=lambda p, t: replace(p, head_tilt=p.head_tilt + 9 * ez(t / 2), lean=p.lean + 5 * ez(t / 2)), L=dict(amb=(.2, .23, .34)))], lambda u, t: dict(tz=.6 - .6 * u, tx=.12, ty=-.05), dict(NIGHT, dir=(-.6, .5, .4)), .6, post=lambda cx: (lampf(cx), dust(cx.d, cx.t, 40, 14, (.7, .8, 1), .8)), tr="fade", sfx=[(w(100) - w(97), "padam", .6)], amb="malam", g=dict(sat=.9))
# ================================================================== S18-20 pengorbanan
shot("s18", "kantor_malam", 103, [dict(ch="ll_kemeja", pos=(-.3, .3), act="duduk", ex=[(0, "fokus"), (1.0, "lelah")], prm=dict(direction=1, prop_both="laptop"))], lambda u, t: dict(tz=.1 + .5 * u, tx=.2 - .3 * u), dict(WARM, k=.9, amb=(.26, .3, .42), rim=(.4, .6, 1)), .55, post=lambda cx: dust(cx.d, cx.t, 40, 15), tr="fade", sfx=[(.1, "ketik", .7)], amb="malam", g=dict(ev=1.5))
def rainwalk(cx): rain(cx.d, cx.t, 330, 1.15); mist(cx.d, cx.t, .2, (.42, .46, .56)); sx, sy, m, Z = P3(cx, (.36 * 0 - .55 + .42 * cx.t + .2, -1.9, .92)); 
shot("s19", "jalan_hujan", 107, [dict(c, focus=1.6) for c in crowd_walk(2.6, (-1.9, 1.1, 2.0), .28, 2, act="umbrella", dr=-1)] + [dict(ch="ll_pria", pos=(0, -1.8), path=[(0, -.75, -1.8), (4, .75, -1.8)], act="walk_tired", ex=[(0, "determinasi")], prm=dict(direction=1), t0=-1, post=lambda p, t: replace(p, lean=p.lean + 5))], lambda u, t: dict(tz=.35 + .35 * u, tx=-.55 + .85 * u), dict(NIGHT, refl=.35), .6, post=rainwalk, tr="fade", sfx=[(.1 + .52 * k, "langkahbasah", .6) for k in range(5)], amb="hujanlebat", g=dict(con=1.12))
def guitarf(cx): e = eo((cx.t - .1) / .6); sprite(cx.d, "guitar", 0, W * (.67 + .5 * (1 - e)), H * .30, W * .98, 5 + 2.2 * math.sin(cx.t * 1.7), e, sh=.5, bri=.95)
shot("s20a", "kamar_dekat", 112, [dict(ch="ll_kemeja", pos=(-.38, .3), act="diam", acts=[(.75, "menunduk")], ex=[(0, "rindu"), (.8, "sedih")], L=dict(k=1.1))], lambda u, t: dict(tz=.1 + .25 * u, tx=.12 - .1 * u), dict(NIGHT, amb=(.3, .33, .44)), .5, post=lambda cx: (dust(cx.d, cx.t, 40, 16, (.8, .85, 1)), guitarf(cx)), tr="fade", sfx=[(.15, "whoosh", .3), (.5, "senar", .7)], amb="malam")
def giftf(cx):
    u = ez((cx.t - .25) / .9); a, b = (-.13, -.18, .98), (.38, -.18, .66); q = [a[i] + (b[i] - a[i]) * u for i in range(3)]; sx, sy, m, Z = P3(cx, q); sprite(cx.d, "gift", 0, sx, sy, .42 * m, 3 * math.sin(cx.t * 2), 1, sh=.25)
shot("s20b", "ruang_a", 114, [dict(ch="ll_istri", pos=(1.15, .5), act="clap", ex="terharu"), dict(ch="ll_kemeja", pos=(-.38, 0), act="memberi", ex=[(0, "tersenyum"), (1.6, "lelah")], prm=dict(direction=1)), dict(ch="ll_putri", pos=(.5, 0), act="diam", acts=[(1.1, "jump")], ex=[(0, "penuh_harap"), (1.0, "tertawa")], prm=dict(direction=-1)), dict(ch="ll_bocah", pos=(-1.15, .5), act="jump", ex="senang", seed=8)], lambda u, t: dict(tz=.6 - .4 * u, tx=-.1 + .2 * u), WARM, .5, post=lambda cx: (giftf(cx), dust(cx.d, cx.t, 60, 17)), tr="fade", sfx=[(1.0, "kilau", .45)], amb="rumah", g=dict(warm=.05))
# ================================================================== S21-23 seumur hidup
shot("s21", "foto", 117, [dict(ch="ll_tua", pos=(1.08, -.3), act="diam", ex=[(0, "rindu"), (4.2, "terharu")], acts=[(w(126) - w(117), "hand_on_heart")], prm=dict(direction=-1), L=dict(k=.95))], lambda u, t: dict(tx=-.95 + 1.75 * ez(u * 1.05), tz=.55 - .15 * u, ty=.03), dict(WARM, amb=(.3, .27, .27)), .55, post=lambda cx: dust(cx.d, cx.t, 80, 18), tr="fade", sfx=[(.2, "sub", .3)] + [(2.4 + .75 * k, "langkah", .18) for k in range(3)], amb="rumah")
shot("s22", "rawat", 130, [dict(ch="ll_istri", pos=(1.5, 2.2), act="diam", ex="cemas", focus=1), dict(ch="ll_putri", pos=(.72, 1.1), z=.78, act="bersila", ex=[(0, "lelah"), (1.2, "tersenyum")]), dict(ch="ll_kemeja", pos=(-.18, .25), act="berlutut", ex=[(0, "khawatir"), (1.2, "tersenyum")], prm=dict(direction=1))], lambda u, t: dict(tz=.25 + .4 * u, tx=-.1 + .15 * u), dict(COOL, k=.9), .55, post=lambda cx: dust(cx.d, cx.t, 40, 19, (.8, .9, 1)), tr="fade", sfx=[(.35, "monitor", .45), (1.35, "monitor", .45)], amb="malam")
def hour(cx):
    sx, sy, m, Z = P3(cx, (0, .25, 1.155)); u = clamp((cx.T - w(133)) / (w(136) + .1 - w(133))); sprite(cx.d, "hourglass", 2 + 21 * u, sx, sy, .52 * m, 0, 1, sh=.4); k = ez((cx.T - w(136) - .1) / .5); cx.d *= 1 - .8 * k
shot("s23a", "meja", 133, [], lambda u, t: dict(tz=.05 + .22 * u, tx=.06 - .08 * u), {}, .5, post=lambda cx: (dust(cx.d, cx.t, 80, 20, (1, .75, .5)), hour(cx)), tr="fade", sfx=[(0, "pasir", .6), (w(136) - w(133) + .08, "sub", .9)], amb="aula")
def grave(cx): rain(cx.d, cx.t, 160, .7); mist(cx.d, cx.t, .24, (.62, .68, .76), y0=.5)
shot("s23b", "makam", 137, [dict(ch="ll_teman3", pos=(-1.75, 1.7), act="menunduk", ex="sedih", seed=3), dict(ch="ll_ibu", pos=(1.65, 1.6), act="menunduk", ex="menangis", seed=4), dict(ch="ll_istri", pos=(-.82, .75), act="menunduk", ex=[(0, "sedih"), (1.4, "menangis")]), dict(ch="ll_putri", pos=(-.42, .35), act="menunduk", ex="menangis", seed=6), dict(ch="ll_remaja", pos=(.88, .7), act="hand_on_heart", ex="sedih", seed=7)], lambda u, t: dict(tz=1.0 - .95 * u, ty=.05 + .2 * u, tx=-.1 + .15 * u), dict(COOL, k=.8, amb=(.38, .42, .48)), .4, post=grave, tr="dip", sfx=[(.3, "lonceng", .45)], amb="hujan", g=dict(sat=.72))
# ================================================================== S24-29 manusia
def manus(cx):
    t = cx.T - w(146) + .08
    if t < 0: return
    e = eo(t / .35); sprite(cx.d, "manusia", 25 * clamp(t / 1.2), W * .5, H * .2, W * (1.0 - .06 * e) * .98, 0, e, sh=.5); glow(cx.d, W * .5, H * .2, W * .3, (1, .72, .35), .22 * math.exp(-t * 2.5))
shot("s24", "aula_dekat", 143, [dict(ch="rg-main", pos=(0, -.2), act="talk", ex=[(0, "tajam"), (1.2, "determinasi")], prm=dict(energy=.4), speak=True)], lambda u, t: dict(tz=1.0 + .6 * u, tx=.05, ty=.22), AUL, .75, post=lambda cx: (dust(cx.d, cx.t, 110, 21, k=1.2), manus(cx)), tr="dip", hide=(146,), sfx=[(w(146) - w(143), "impact", .8)], amb="aula", g=dict(con=1.12, lift=.02))
shot("s25", "kantor_malam", 147, [dict(ch="ll_kemeja", pos=(-.1, .1), act="exhausted", ex="lelah", prm=dict(energy=.7))], lambda u, t: dict(tz=.45 + .3 * u, tx=.1), dict(WARM, k=.85, amb=(.26, .3, .42), rim=(.4, .6, 1)), .55, tr="fade", sfx=[(.5, "napas", .6)], amb="malam", g=dict(ev=1.45))
shot("s26", "proyek", 151, [dict(ch="ll_proyek", pos=(0, -1.8), act="berlutut", ex=[(0, "frustrasi"), (.6, "sakit_hati")], prm=dict(direction=1), post=lambda p, t: replace(p, hand_R=(3, -17), lean=p.lean + 7 + math.sin(t * 9) * .8))], lambda u, t: dict(tz=.75 + .3 * u), dict(SUN, dir=(-.6, .5, .6)), .6, post=lambda cx: dust(cx.d, cx.t, 90, 22), tr="fade", sfx=[(w(152) - w(151), "detak", .8), (w(152) - w(151) + .55, "detak", .6)], amb="proyek")
def win(cx): dust(cx.d, cx.t, 30, 23, (.7, .8, 1))
shot("s27", "kamar_dekat", 153, [dict(ch="ll_kemeja", pos=(-.12, -.05), act="menunduk", ex=[(0, "sedih"), (.25, "menangis")], post=lambda p, t: replace(p, shrug_L=p.shrug_L - .8 * abs(math.sin(t * 8)), shrug_R=p.shrug_R - .8 * abs(math.sin(t * 8))))], lambda u, t: dict(tz=.35 + .2 * u, ty=.12), dict(NIGHT, amb=(.3, .34, .46)), .5, post=win, tr="fade", sfx=[(.35, "napas", .5)], amb="hujandalam")
def comp(cx): e = eo(cx.t / .4); fr = 12 + 11 * math.sin(cx.t * 3.4) * math.cos(cx.t * 1.3); sprite(cx.d, "compass", fr, W * .5, H * (.215 - .3 * (1 - e)), W * .5, 0, 1, sh=.5)
shot("s28", "hutan", 155, [dict(ch="ll_pria", pos=(0, -1.6), act="look_around", ex=[(0, "bingung"), (.8, "cemas")], prm=dict(energy=.8), fx0=True)], lambda u, t: dict(tx=-.3 + .6 * u, tz=.3, ty=.25), dict(COOL, k=.8, amb=(.4, .44, .48)), .45, post=lambda cx: (mist(cx.d, cx.t * 2, .4, (.72, .78, .82), y0=.35), comp(cx)), tr="fade", sfx=[(.02, "whoosh", .3), (.35, "kompas", .6)], amb="angin")
def stars(cx):
    t = cx.t - 1.05
    if 0 < t < .8: u = t / .8; x, y = W * (.95 - .75 * u), H * (.08 + .13 * u); [glow(cx.d, x + W * .012 * k, y - H * .0012 * k, W * .006 * (1 - k / 26), (.9, .95, 1), .9 * math.sin(math.pi * u) * (1 - k / 26)) for k in range(24)]
    dust(cx.d, cx.t, 40, 24, (.8, .88, 1), .7)
shot("s29", "bintang", 158, [dict(ch="ll_kemeja", pos=(-.1, 3.0), act="look_up", ex="penuh_harap", prm=dict(view="back"), L=dict(k=.9))], lambda u, t: dict(tz=-.1 + .5 * u, ty=.1 + .25 * u), dict(NIGHT, dir=(.3, .8, .4)), .3, post=stars, tr="fade", sfx=[(1.0, "kilau", .7)], amb="malamalam", g=dict(sat=1.15, lift=.02))
# ================================================================== S30-31 penutup
def relief(T): return ez((T - w(168) + .1) / 1.2)
def carry2(t0):
    f0 = carry(20)
    def f(p, t):
        q = replace(p); a = f0(p, t); u = relief(t0 + t); mx = lambda x, y: tuple(i + (j - i) * u for i, j in zip(x, y)); return replace(a, root_dy=a.root_dy * (1 - u), lean=a.lean * (1 - u), head_tilt=a.head_tilt * (1 - u), hand_L=mx(a.hand_L, (-10, 1)), hand_R=mx(a.hand_R, (10, 1)))
    return f
T30 = w(164) - .12
def slab30(cx):
    T = cx.T; cx.T = 20 + (T - T30) * 0; T_ = T; cx2 = cx
    for k in range(6):
        u = ez((T_ - w(166) - .1 * (5 - k)) / 1.5); z = 1.80 - sag(20) * (1 - relief(T_)) + HT * .5 + k * HT * .93 + u * (3.6 + .4 * k); x = (.05, -.07, .08, -.05, .06, 0)[k] + u * (.55 if k % 2 else -.55); sx, sy, m, Z = P3(cx, (x, -.12, z)); sprite(cx.d, "slab" + NM[k], 0, sx, sy, 1.72 * m, (.8, -1.4, 1.2, -.9, 1.5, -.5)[k] + u * (15 if k % 2 else -13), 1, sh=.35 * (1 - u))
    cx.T = T; dust(cx.d, cx.T, 130, 4, k=1.4, up=.03)
HLP = [dict(ch=c, pos=(x1, y), path=[(0, x0, y), (1.7, x1, y)], act="walk", acts=[(1.7, a)], ex=[(0, "khawatir"), (2.2, "tersenyum")], prm=dict(direction=1 if x0 < 0 else -1, partner_dx=30 if x0 < 0 else -30), seed=s) for c, x0, x1, y, a, s in (("ll_istri", -2.4, -.72, -.05, "pat_shoulder", 1), ("ll_teman1", 2.5, .78, .0, "pat_shoulder", 2), ("ll_teman3", -3.3, -1.35, .7, "mengangkat", 3), ("ll_teman2", 3.3, 1.4, .7, "mengangkat", 4), ("ll_putri", 2.2, .42, -.45, "look_up", 5))]
shot("s30", "aula_lebar", 164, HLP + [dict(ch="ll_kemeja", pos=(0, 0), act="diam", ex=[(0, "putus_asa"), (1.9, "terharu"), (2.8, "tersenyum")], post=carry2(T30))], lambda u, t: dict(tz=2.4 + .9 * u, ty=.10 - .25 * u), dict(AUL, amb=(.34, .33, .36)), .7, post=slab30, tr="dip", sfx=[(w(166) - w(164), "angkat", .7)], amb="aula", g=dict(con=1.08, lift=.03, warm=.03))
shot("s31a", "pantai", 171, [dict(ch="ll_istri", pos=(.42, -.9), act="diam", ex="tersenyum", acts=[(1.2, "nod")]), dict(ch="ll_kemeja", pos=(-.32, -.9), act="diam", ex=[(0, "terharu"), (2.4, "bahagia")], acts=[(1.6, "hand_on_heart")]), dict(ch="ll_putri", pos=(1.3, -.6), path=[(.2, 3.4, -.5), (1.7, 1.05, -.6)], act="run", acts=[(1.7, "giggle")], ex="tertawa", prm=dict(direction=-1)), dict(ch="ll_bocah", pos=(-1.2, -.5), path=[(0, -3, -.4), (1.5, -1.05, -.5)], act="run", acts=[(1.5, "wave")], ex="tertawa", prm=dict(direction=1), seed=5)], lambda u, t: dict(tz=.2 + .55 * u, tx=-.15 + .25 * u), dict(SUN, back=True, dir=(.35, .55, .45)), .5, post=lambda cx: dust(cx.d, cx.t, 90, 25, (1, .8, .5), 1.2), tr="fade", sfx=[(.2, "langkah", .3)], amb="ombak", g=dict(sat=1.12, warm=.03))
shot("s31b", "pantai", 178, [dict(ch="ll_istri", pos=(.98, .2), act="diam", ex="bahagia"), dict(ch="ll_bocah", pos=(-1.1, -.7), act="jump", ex="tertawa", seed=5), dict(ch="ll_putri", pos=(.95, -1.0), act="clap", ex="senang"), dict(ch="ll_kemeja", pos=(-.18, -1.2), act="look_up", acts=[(w(180) - w(178), "welcome_arms")], ex=[(0, "tenang"), (1.0, "bahagia")])], lambda u, t: dict(tz=.85 - 1.0 * u, ty=.05 + .3 * u), dict(SUN, back=True, dir=(.35, .55, .45)), .5, post=lambda cx: dust(cx.d, cx.t, 110, 26, (1, .8, .5), 1.4), tr="fade", sfx=[(w(180) - w(178), "kilau", .55)], amb="ombak", g=dict(sat=1.15, warm=.04))
for a, b in zip(SH, SH[1:]): a["t1"] = b["t0"]
SH[-1]["t1"] = TAIL
# ------------------------------------------------------------------ subtitle: frasa 2-5 kata, tepat waktu ucap
HIDE = set().union(*(s["hide"] for s in SH))
def chunks():
    out, cur = [], []
    def fl():
        if cur: out.append(list(cur)); cur.clear()
    cuts = [s["t0"] for s in SH]
    for i, (a, b, c) in enumerate(WD):
        if i in HIDE: fl(); continue
        if cur and (len(cur) >= 4 and sum(len(WD[k][0]) for k in cur) + len(a) > 24 or any(cur and WD[cur[-1]][1] < q <= b + .13 and b - q > -.13 and WD[cur[-1]][0][-1] in ".,?…" for q in cuts)): fl()
        cur.append(i)
        if a[-1] in ".,?…" and not (a in ("ya,",)): fl()
    fl(); 
    r = []
    for c in out:                                   # kata tunggal penghubung digabung ke frasa berikut bila rapat
        if r and len(r[-1]) == 1 and WD[r[-1][0]][0][-1] not in ".?…" and c[0] == r[-1][-1] + 1 and len(c) <= 3 and w(c[0]) - WD[r[-1][-1]][2] < .15: r[-1] += c
        else: r.append(c)
    q = []
    for c in r:
        if q and len(c) == 1 and WD[q[-1][-1]][0][-1] not in ".,?…" and c[0] == q[-1][-1] + 1: q[-1] += c
        else: q.append(c)
    return q
CH = chunks()
def subs(img, T):
    for j, c in enumerate(CH):
        a = w(c[0]) - .04; b = WD[c[-1]][2] + .10; b = min(b, w(CH[j + 1][0]) - .04) if j + 1 < len(CH) else b
        if a <= T < b: break
    else: return img
    d = ImageDraw.Draw(img); f = font("subtitle", int(W * .064)); ws = [WD[i][0].replace("…", "...") for i in c]; sp = d.textlength(" ", font=f); wl = [d.textlength(x, font=f) for x in ws]; lines, cur, L = [], [], 0
    for k, l in enumerate(wl):
        if cur and L + l > W * .84: lines.append(cur); cur, L = [], 0
        cur.append(k); L += l + sp
    lines.append(cur)
    if len(lines) == 2: k = min(range(1, len(wl)), key=lambda k: max(sum(wl[:k]), sum(wl[k:]))); lines = [list(range(k)), list(range(k, len(wl)))]
    y = H * .785 - (len(lines) - 1) * W * .04; k0 = eo((T - a) / .1)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(g); q = ImageDraw.Draw(lay)
    for ln in lines:
        x = (W - sum(wl[k] for k in ln) - sp * (len(ln) - 1)) / 2
        for k in ln:
            i = c[k]; on = WD[i][1] - .03 <= T < WD[i][2] + .02; col = (255, 205, 96) if on else (250, 247, 240); q.text((x, y), ws[k], font=f, fill=col + (int(255 * k0),), stroke_width=max(2, W // 300), stroke_fill=(0, 0, 0, int(230 * k0))); gd.text((x, y + W * .004), ws[k], font=f, fill=int(190 * k0), stroke_width=W // 130); x += wl[k] + sp
        y += W * .083
    from PIL import ImageFilter
    y0, y1 = int(H * .70), int(H * .87); gb = g.crop((0, y0, W, y1)).filter(ImageFilter.GaussianBlur(W / 110)); base = img.crop((0, y0, W, y1)); base.paste((0, 0, 0), (0, 0), gb.point(lambda v: int(v * .75))); base = base.convert("RGBA"); base.alpha_composite(lay.crop((0, y0, W, y1))); img.paste(base.convert("RGB"), (0, y0)); return img
# ------------------------------------------------------------------ frame
ENV = None
def mouth():
    global ENV
    if ENV is None:
        import soundfile as sf; x, sr = sf.read(P / "build/vo.wav"); x = x if x.ndim == 1 else x[:, 0]; h = sr // FPS; n = len(x) // h; r = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); r = np.clip(r / np.percentile(r, 95), 0, 1.2); r[r < .08] = 0; ENV = np.clip(np.convolve(r, [.25, .5, .25], "same") ** .8, 0, 1).tolist()
    return ENV
class Cx: pass
def draw(s, T):
    t = T - s["t0"]; dur = s["t1"] - s["t0"]; u = clamp(t / dur); pl = plate(s["pl"]); kw = s["cam"](ez(u) * .6 + u * .4, t); pass
    cam = Cam(pl[2], **kw); d, inv = warp(pl, cam); d = d.copy(); cx = Cx(); cx.d, cx.inv, cx.pl, cx.cam, cx.t, cx.T, cx.u, cx.s = d, inv, pl, cam, t, T, u, s
    if s["pre"]: s["pre"](cx)
    for c in sorted(s["cast"], key=lambda c: -c["pos"][1]):
        if c.get("speak"):
            c = dict(c, prm=dict(c["prm"])); f0 = int(round(s["t0"] * FPS)); c["prm"]["mouth_env"] = mouth()[f0:f0 + int((dur + 2) * FPS)]; c["prm"]["env_fps"] = FPS; c["prm"]["words"] = [dict(word=a, start=b - s["t0"], end=e - s["t0"]) for a, b, e in WD if s["t0"] - .3 <= b < s["t1"]]
        actor(d, inv, pl, cam, rapi(c, T), t, dur, s["L"], s["sb"])
    if s["post"]: s["post"](cx)
    return grade(cx.d, T, fi=int(T * FPS), **s["g"])
TRD = dict(fade=.36, dip=.44, whip=.26)
def frame(fi):
    T = fi / FPS; i = max(k for k, s in enumerate(SH) if s["t0"] <= T); s = SH[i]; a = draw(s, T); nx = SH[i + 1] if i + 1 < len(SH) else None
    def mix(A, B, k, u):
        if k == "fade": return A * (1 - ez(u)) + B * ez(u)
        if k == "dip": return A * (1 - ez(u * 2)) if u < .5 else B * ez(u * 2 - 1)
        o = int(ez(u) * W); r = np.concatenate([A, B], 1)[:, o:o + W]; b = int(math.sin(math.pi * u) * W * .09) | 1; return cv2.blur(r, (max(1, b), 1))
    if i and s["tr"] != "cut" and T - s["t0"] < TRD[s["tr"]] / 2:
        u = .5 + (T - s["t0"]) / TRD[s["tr"]]; a = mix(a if s["tr"] == "dip" else draw(SH[i - 1], T), a, s["tr"], u)
    elif nx and nx["tr"] != "cut" and nx["t0"] - T < TRD[nx["tr"]] / 2:
        u = .5 - (nx["t0"] - T) / TRD[nx["tr"]]; a = mix(a, a if nx["tr"] == "dip" else draw(nx, T), nx["tr"], u)
    if T < .25: a = a * ez(T / .25 + .15)
    e = ez((T - VO_END - .25) / .7)
    if e > 0: a = cv2.GaussianBlur(a, (0, 0), 1 + 16 * e * W / 1080) * (1 - .72 * e)
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); img = subs(img, T); d = ImageDraw.Draw(img, "RGBA")
    if e <= 0: d.text((W * .05, H * .045), "RUANG GENESIS", font=font("title", int(W * .028)), fill=(226, 190, 104, 165))
    else:
        d.text((W / 2, H * .46), "RUANG GENESIS", font=font("title", int(W * .085)), fill=(232, 192, 96, int(255 * e)), anchor="mm"); d.line((W * (.5 - .22 * e), H * .492, W * (.5 + .22 * e), H * .492), fill=(190, 30, 46, int(230 * e)), width=max(2, W // 360)); d.text((W / 2, H * .518), "Baca lebih dalam. Lihat lebih jauh.", font=font("body", int(W * .038)), fill=(245, 242, 234, int(235 * e)), anchor="mm")
    return img
def fb(fi):
    b = frame(fi).tobytes(); import gc, ctypes; gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0); return b
def _i(p):
    global W, H
    setup(p); W, H = F.W, F.H
if __name__ == "__main__":
    import argparse; from multiprocessing import Pool
    ap = argparse.ArgumentParser(); ap.add_argument("--prev", action="store_true"); ap.add_argument("--at", default=None); ap.add_argument("--mid", default=None); ap.add_argument("--out"); ap.add_argument("--range", default=None); ap.add_argument("-j", type=int, default=4); a = ap.parse_args(); _i(a.prev)
    if a.mid or a.at:
        if a.mid: L = [(s["n"], (s["t0"] + (s["t1"] - s["t0"]) * float(q))) for s in SH if a.mid == "all" or s["n"] in a.mid.split(",") for q in (("0.75",) if a.mid == "all" else ("0.2", "0.55", "0.88"))]
        else: L = [(x, float(x)) for x in a.at.split(",")]
        L = [(n, t) for n, t in L if any((d_ / SH[max(k for k, s in enumerate(SH) if s["t0"] <= t)]["pl"] / "depth.npy").exists() for d_ in (F.PLATES, P / "plates"))]
        with Pool(a.j, _i, (a.prev,)) as p: ims = p.map(frame, [int(t * FPS) for _, t in L], 1)
        c = min(8, len(ims)); tw = 248 if len(ims) > 6 else 330; th = tw * 16 // 9; r = (len(ims) + c - 1) // c; S = Image.new("RGB", (c * (tw + 4), r * (th + 18))); dd = ImageDraw.Draw(S)
        for k, im in enumerate(ims): S.paste(im.resize((tw, th), Image.LANCZOS), ((k % c) * (tw + 4), (k // c) * (th + 18))); dd.text(((k % c) * (tw + 4) + 3, (k // c) * (th + 18) + th + 3), f"{L[k][0]} {L[k][1]:.1f}", fill="white")
        S.save(a.out or P / "build/sheet.jpg", quality=92)
    else:
        import subprocess, time; N = int(TAIL * FPS); r0, r1 = (int(float(x) * FPS) for x in a.range.split(":")) if a.range else (0, N); r1 = min(r1, N)
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{F.W}x{F.H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE); t0 = time.time()
        with Pool(a.j, _i, (a.prev,), maxtasksperchild=90) as p:
            for k, b in enumerate(p.imap(fb, range(r0, r1), 2)):
                ff.stdin.write(b)
                if k % 60 == 0: print(k, r1 - r0, f"{time.time() - t0:.0f}s", flush=True)
        ff.stdin.close(); ff.wait()
