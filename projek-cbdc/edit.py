"""Penyuntingan film CBDC: adegan tersinkron kata, subtitle, transisi, SFX."""
import json, math, sys, os
from dataclasses import replace
import film as F
from film import *
from animate import FOOT_Y
WD = json.load(open(P / "build/words.json"))
w = lambda i: WD[i][1]
VO_END = 88.5; TAIL = 91.4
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
def shot(n, plate, i, cast=(), cam=None, L=None, sb=.5, pre=None, post=None, tr="cut", g=None, sfx=(), hide=(), t=None, amb="ruang"):
    SH.append(dict(n=n, pl=plate, t0=0.0 if i == 0 else (t if t is not None else w(i) - .12), cast=list(cast), cam=cam or (lambda u, t: {}), L=L or {}, sb=sb, pre=pre, post=post, tr=tr, g=g or {}, sfx=list(sfx), hide=set(hide), amb=amb))
def P3(cx, pos): X, Y, Z = world(cx.pl, pos); return (*cx.cam.out(X, Y, Z), Z)
WARM = dict(key=(1.0, .86, .68), amb=(.42, .38, .36), rim=(.8, .62, .42)); COOL = dict(key=(.72, .84, 1.0), amb=(.36, .4, .48), rim=(.55, .72, 1.0))
NIGHT = dict(key=(.62, .72, 1.0), amb=(.26, .29, .38), rim=(.42, .56, .95), k=.85); SUN = dict(key=(1.05, .8, .55), amb=(.46, .4, .4), rim=(1, .66, .36))
AUL = dict(key=(1.1, .95, .76), amb=(.26, .28, .36), rim=(.6, .75, 1.1), dir=(0, .9, .45), refl=.16)
CTRL = dict(key=(.62, .78, 1.0), amb=(.26, .31, .42), rim=(.45, .7, 1.1), dir=(-.4, .6, .5))
A_ = lambda c, x, y, a="diam", e="netral", s=1, **k: dict(ch=c, pos=(x, y), act=a, ex=e, seed=s, **k)
def bez(a, b, u, h): m = ((a[0] + b[0]) / 2, min(a[1], b[1]) - h); return tuple((1 - u) ** 2 * a[i] + 2 * u * (1 - u) * m[i] + u * u * b[i] for i in (0, 1))
def line(d, a, b, col, th, al=1.0):
    lay = np.zeros((H, W), np.float32); cv2.line(lay, (int(a[0] * 8), int(a[1] * 8)), (int(b[0] * 8), int(b[1] * 8)), float(al), max(1, int(th)), cv2.LINE_AA, 3); y0, y1 = int(max(0, min(a[1], b[1]) - 6)), int(min(H, max(a[1], b[1]) + 6))
    l = lay[y0:y1, :, None]; d[y0:y1] = d[y0:y1] * (1 - l) + l * np.array(col, np.float32)
def pop(t, d=.35): return 1 + .18 * math.exp(-max(0, t) * 9) * math.cos(t * 26) if t > 0 else 0
# ================================================================== 1. uang bertali
def money(cx, x, y, z, wd, rot=0, bri=1.0, cross=None, tension=0):
    sx, sy, m, Z = P3(cx, (x, y, z)); C = cross or P3(cx, (x, y, 3.3)); q = wd * m
    for k, o in enumerate((-.36, 0, .36)): line(cx.d, (C[0] + o * q * .9, C[1]), (sx + o * q, sy - q * .10 + abs(o) * q * .1), (.80, .74, .62), 2.2 * W / 1080 * (1 + tension), .85)
    sprite(cx.d, "uang", 0, sx, sy, q * 1.12, rot, 1, bri=bri, sh=.25)
def m1(cx):
    t = cx.t; u = ez((cx.T - w(4)) / 1.7); j = .012 * math.sin(t * 23) * (t < w(4)); z = 1.02 + .95 * u + j; c = P3(cx, (.0, -.25, 2.72 + .12 * math.sin(t * 1.4))); sway = 7 * math.sin(t * 1.7); money(cx, .0, -.32, z, .78, sway * .5, cross=c); sprite(cx.d, "silang", 0, c[0], c[1] - .05 * c[2], 1.3 * c[2], sway, 1, sh=.3); dust(cx.d, t, 110, 21, k=1.2)
shot("c01", "aula_dekat", 0, [A_("ll_kemeja", 0, 0, "memberi", [(0, "cemas"), (w(4), "terkejut")], prm=dict(energy=.3), acts=[(w(4) + .15, "mengangkat")])], lambda u, t: dict(tz=.35 + .45 * u, ty=.42 + .1 * u, tx=-.05), AUL, .75, post=m1, sfx=[(0, "boom", .5), (w(4), "tali", .6)], amb="aula", g=dict(con=1.12, lift=.02))
CR = (("ll_teman1", -1.5, 1.5), ("ll_wanita", 1.45, 1.5), ("ll_tua", -.72, .45), ("ll_istri", .78, .5), ("ll_kemeja", 0, -.35), ("ll_teman3", -2.3, 2.6), ("ll_guru", 2.3, 2.7))
def m2(cx):
    for k, (c, x, y) in sorted(enumerate(CR), key=lambda q: -q[1][2]):
        z = 2.0 + .75 * eo((cx.t - .07 * k) / 1.9) + .04 * math.sin(cx.t * 3 + k); money(cx, x, y - .1, z, .66, 6 * math.sin(cx.t * 2 + k), bri=1 - .1 * max(0, y))
    dust(cx.d, cx.T, 110, 4, k=1.3)
shot("c02", "aula_lebar", 7, [A_(c, x, y, "mengangkat" if k % 3 else "jump", "cemas" if k % 2 else "panik", k * 3, t0=-.4 * k, dim=1 - .12 * max(0, y)) for k, (c, x, y) in enumerate(CR)], lambda u, t: dict(tz=1.9 - .5 * u, ty=.3), AUL, .7, post=m2, tr="fade", sfx=[(.05, "tali", .5)], amb="aula", g=dict(con=1.12, lift=.02))
# ================================================================== 2. saldo ada, akses ditutup
def ph(fr, x, y, wd, cx, rot=0, al=1): sprite(cx.d, "ponsel", fr, W * x, H * y, W * wd, rot, al, sh=.5)
def p1(cx): t = cx.t - .1; ph(11 * eo(t / .7), .5, .245 + .4 * (1 - eo(t / .6)) + .004 * math.sin(cx.t * 2), .86, cx); dust(cx.d, cx.t, 40, 3)
VEND = lambda e, **k: A_("ll_teman4", .75, 1.95, "diam", e, 4, **k)
shot("c03", "toko", 11, [VEND("tersenyum"), A_("ll_wanita", -1.35, 1.0, "scroll_phone", "tenang", 6, focus=1.2), A_("ll_pria", -.25, -.1, "scroll_phone", "tersenyum", 3)], lambda u, t: dict(tz=.1 + .35 * u, tx=-.1 + .15 * u, ty=.35), WARM, .5, post=p1, tr="dip", sfx=[(.05, "whoosh", .35), (.55, "notif", .5)], amb="toko")
def p2(cx):
    t = cx.T - w(20) + .1; fr = 11 + 12 * clamp(t / .55); k = cx.T - w(22) + .06; s = math.exp(-max(0, k) * 9) * (k > 0); ph(fr, .5 + s * .012 * math.sin(k * 80), .245, .86, cx)
    if t > .4: glow(cx.d, W * .5, H * .26, W * .4, (1, .08, .08), .10 + .08 * math.sin(cx.t * 7))
    if k > -.28: e = eo((k + .28) / .28); sprite(cx.d, "gembok", 8 * clamp((k + .1) / .14), W * .5, H * (.215 - .25 * (1 - e)), W * .34 * (1 + .12 * s), 0, 1, sh=.5)
shot("c04", "toko_b", 19, [VEND([(0, "netral"), (.9, "curiga")], acts=[(w(22) - w(19), "menggeleng")]), A_("ll_guru", 1.25, -.2, "check_watch", "kesal", 6, focus=.8), A_("ll_wanita", -1.2, .5, "menyilang", "skeptis", 8), A_("ll_pria", -.1, -.1, "scroll_phone", [(0, "netral"), (w(21) - w(19), "terkejut"), (1.9, "panik")], 3, acts=[(w(22) - w(19) + .1, "terbuka")])], lambda u, t: dict(tz=.25 + .35 * u, tx=.05 - .1 * u, ty=.32), dict(WARM, amb=(.36, .33, .36)), .5, post=p2, sfx=[(w(20) - w(19), "whoosh", .4), (w(22) - w(19) + .02, "kunci", .9), (w(22) - w(19) + .25, "gagal", .5)], amb="toko", g=dict(sat=.95))
# ================================================================== 3. apa itu CBDC
shot("c05", "don", 25, [dict(ch="rg-main", pos=(0, -1.25), act="talk", ex=[(0, "menyindir"), (.9, "tajam")], prm=dict(energy=.3), speak=True)], lambda u, t: dict(tz=.35 + .45 * u, tx=-.1 + .1 * u), dict(WARM, amb=(.3, .29, .34)), .55, post=lambda cx: dust(cx.d, cx.t, 80, 12), tr="fade", sfx=[(0, "sub", .35)], amb="aula", g=dict(ev=1.2))
def letters(cx):
    t = cx.T - w(33) + .08
    if t < 0: return
    e = eo(t / .3); sprite(cx.d, "cbdc", 21 * clamp(t / 1.0), W * .5, H * .185, W * (1.02 - .07 * e), 0, e, sh=.5); glow(cx.d, W * .5, H * .185, W * .3, (1, .75, .35), .25 * math.exp(-t * 2.5))
shot("c06", "brankas", 28, [A_("ll_bos", -.62, -1.2, "diam", "tajam", 2, acts=[(.4, "talk")], prm=dict(direction=1)), A_("ll_teman2", .62, -1.15, "menyilang", "skeptis", 5, acts=[(1.0, "explain")], prm=dict(direction=-1)), A_("ll_karyawati", -1.35, -.3, "tablet", "berpikir", 7), A_("ll_guru", 1.35, -.25, "berpikir", "curiga", 8)], lambda u, t: dict(tz=.2 + .6 * u, tx=.12 - .15 * u, ty=.3), WARM, .55, post=lambda cx: (dust(cx.d, cx.t, 60, 5, (.9, .92, 1)), letters(cx)), tr="fade", hide=(33,), sfx=[(w(33) - w(28), "impact", .7)], amb="aula", g=dict(ev=1.15))
def coin(cx, x, y, wd, sp=9, al=1, gk=.3): glow(cx.d, W * x, H * y, W * wd * .55, (.3, .6, 1), gk); sprite(cx.d, "koin", int(cx.T * sp) % 24, W * x, H * y, W * wd, 0, al, sh=.35)
def c7(cx): e = eo(cx.t / .6); coin(cx, .5, .27 + .12 * (1 - e), .62 * e + .05, 11); dust(cx.d, cx.t, 90, 6, (.6, .8, 1), 1.2)
shot("c07", "brankas", 34, [A_("ll_bos", -.75, -1.0, "diam", "bangga" if 0 else "percaya_diri", 2, acts=[(.3, "presentasi")]), A_("ll_karyawati", .8, -.9, "diam", "tersenyum", 5, acts=[(.9, "clap")]), A_("ll_teman1", -1.5, .4, "nod", "tenang", 6), A_("ll_teman3", 1.5, .4, "diam", "penuh_hitung", 7)], lambda u, t: dict(tz=1.0 - .35 * u, tx=-.12 + .2 * u, ty=.28), WARM, .55, post=c7, sfx=[(.05, "kilau", .5)], amb="aula", g=dict(ev=1.15))
def c8(cx):
    T = cx.T; b = eo((T - w(41) + .1) / .3); o = ez((T - w(42) - .38) / .3); sx, sy, m, Z = P3(cx, (0, .2, 1.13))
    if o < 1: sprite(cx.d, "btc", int(T * 12) % 20, sx - o * W * .9, sy + (1 - b) * -H * .3 + o * o * H * .1, .52 * m, -60 * o, 1, sh=.4)
    q = eo((T - w(43) + .12) / .32); o = ez((T - w(47) - .32) / .3)
    if q > 0 and o < 1: sprite(cx.d, "dompet", 0, sx + (1 - q) * W * .9 + o * W * .9, sy - .05 * m, .50 * m, 6 * (1 - q) + 40 * o, 1, sh=.4)
    r = eo((T - w(47) - .42) / .35)
    if r > 0: glow(cx.d, sx, sy, .3 * m, (.3, .6, 1), .4 * r); sprite(cx.d, "koin", int(T * 12) % 24, sx, sy + (1 - r) * .3 * m, .52 * m * r, 0, 1, sh=.4)
    dust(cx.d, cx.t, 60, 20, (1, .8, .55))
shot("c08", "meja", 41, [], lambda u, t: dict(tz=.02 + .22 * u, tx=.05 - .08 * u), {}, .5, post=c8, tr="fade", sfx=[(0, "koin", .6), (w(42) - w(41) + .42, "whoosh", .5), (w(43) - w(41) - .1, "whoosh", .3), (w(47) - w(41) + .34, "whoosh", .5), (w(47) - w(41) + .5, "kilau", .4)], amb="aula")
# ================================================================== 4. PRO
def stream(cx, a, b, t0, n=7, dt=.11, d=.42, h=.35, col=(.35, .7, 1)):
    A, B = P3(cx, a), P3(cx, b); m = A[2]
    for k in range(n):
        q = (cx.t - t0 - k * dt) / d
        if 0 < q < 1: x, y = bez(A, B, ez(q), h * m); glow(cx.d, x, y, .035 * m, (.9, .97, 1), 1.0); glow(cx.d, x, y, .11 * m, col, .45)
    if cx.t > t0 + d: glow(cx.d, B[0], B[1], .22 * m, col, .30 * math.exp(-(cx.t - t0 - d) * 1.2))
def s8(cx): t0 = w(50) - w(48) + .15; stream(cx, (-.52, -.2, 1.12), (.62, .0, 1.12), t0); dust(cx.d, cx.t, 40, 6)
shot("c09", "taman", 48, [A_("ll_pria", -.62, 0, "scroll_phone", "tersenyum", 3, acts=[(w(50) - w(48), "memberi")], prm=dict(direction=1)), A_("ll_tua", .72, .1, "diam", [(0, "netral"), (1.9, "bahagia")], 5, acts=[(w(50) - w(48) + .7, "tablet")]), A_("ll_teman3", 1.6, 1.6, "stroll", "santai", 8, focus=1.6), A_("ll_putri", -1.55, 1.0, "wave", "senang", 9, focus=1)], lambda u, t: dict(tz=.15 + .4 * u, tx=.12 - .2 * u), dict(SUN, dir=(.6, .55, .58)), .55, post=s8, tr="fade", sfx=[(w(50) - w(48) + .12, "kilau", .5), (w(52) - w(48), "notif", .5)], amb="taman")
def s9(cx): stream(cx, (-1.1, 1.0, 1.15), (0, -.1, 1.2), .05, 8, .07, .35); stream(cx, (0, -.1, 1.2), (1.2, 1.1, 1.15), .4, 8, .07, .35)
shot("c10", "kantor_siang", 53, [A_("ll_karyawati", -1.1, 1.1, "laptop", "fokus", 3), A_("ll_teman1", 1.2, 1.2, "tablet", "tersenyum", 5), A_("ll_kemeja", 0, 0, "tablet", "percaya_diri", 7)], lambda u, t: dict(tz=.35 + .25 * u, tx=.1), COOL, .5, post=s9, tr="whip", sfx=[(.1, "ketik", .5)], amb="kantor")
VIL = (("ll_tua", -.95, 1.0), ("ll_ibu", .95, 1.0), ("ll_bocah", -.5, .1), ("ll_putri", .5, .1), ("ll_teman4", -1.65, 1.9), ("ll_guru", 1.65, 1.9), ("ll_istri", 0, 1.35))
def s10(cx):
    for k, (c, x, y) in enumerate(VIL): stream(cx, (0, 6.5, 4.6), (x, y - .1, .9 if c in ("ll_bocah", "ll_putri") else 1.2), .1 + .12 * k, 5, .1, .6, .1)
    dust(cx.d, cx.t, 50, 7)
shot("c11", "teras", 55, [A_(c, x, y, "diam", [(0, "netral"), (.8 + .1 * k, "bahagia" if k % 2 else "tersenyum")], k, acts=[(1.0 + .12 * k, ("clap", "tablet", "jump", "wave", "nod", "tablet", "welcome_arms")[k])]) for k, (c, x, y) in enumerate(VIL)], lambda u, t: dict(tz=.7 - .35 * u, tx=-.1 + .2 * u, ty=.05), SUN, .5, post=s10, tr="whip", sfx=[(.3, "kilau", .6)], amb="taman")
# ================================================================== 5. KONTRA: bisa diprogram
def s11(cx):
    k = cx.T - w(68); e = eo(cx.t / .5); coin(cx, .5, .265, .58 * e, 8, gk=.3); on = clamp(k / .2)
    for r_, sp, n in ((.36, 1.1, 10), (.44, -.8, 14)):
        for j in range(n):
            a = cx.t * sp + 2 * math.pi * j / n; x, y = W * .5 + W * r_ * math.cos(a), H * .265 + W * r_ * .34 * math.sin(a); c = (1, .25, .2) if on > .5 and (j + int(cx.t * 8)) % 3 == 0 else (.2, .75, 1); glow(cx.d, x, y, W * .008, (1, 1, 1), .7); glow(cx.d, x, y, W * .024, c, .7)
shot("c12", "server", 61, [A_("ll_teman2", -.72, -.9, "laptop", "fokus", 3, prm=dict(energy=.3)), A_("ll_karyawati", .75, -.85, "tablet", "penuh_hitung", 5), A_("ll_bos", 0, -.1, "menyilang", [(0, "misterius"), (2.8, "licik")], 7, dim=.75)], lambda u, t: dict(tz=.1 + .65 * u, tx=.08 - .1 * u, ty=.3), CTRL, .55, post=s11, tr="dip", sfx=[(0, "sub", .4), (w(68) - w(61), "saklar", .9), (w(68) - w(61) + .1, "ketik", .5)], amb="server")
def s12(cx):
    for n, x, y, t0 in (("boleh", .27, .20, .12), ("tolak", .73, .20, .75)):
        t = cx.t - t0
        if t > 0: sprite(cx.d, "label_" + n, 0, W * x, H * (y - .3 * (1 - eo(t / .25))), W * .44 * pop(t), 5 * math.exp(-t * 4) * math.cos(t * 14), 1, sh=.5)
def sbox(cx): pass
shot("c13", "toko", 69, [VEND("bingung"), A_("ll_kemeja", -.35, -.05, "terbuka", [(0, "bingung"), (.8, "kecewa")], 3)], lambda u, t: dict(tz=.45 + .25 * u, ty=.3), WARM, .5, post=s12, tr="fade", sfx=[(.15, "saklar", .8), (.78, "saklar", .9), (.85, "gagal", .35)], amb="toko")
def s13(cx): e = eo(cx.t / .25); sprite(cx.d, "saklar", 17 * clamp((cx.t - .12) / 1.15), W * .5, H * (.225 - .3 * (1 - e)), W * .99, 0, 1, sh=.5)
shot("c14", "kendali", 71, [A_("ll_teman2", -.75, .3, "diam", "dingin", 3, acts=[(.3, "point_up")]), A_("ll_bos", .55, .2, "berkacak", "dominan", 5)], lambda u, t: dict(tz=.2 + .4 * u, ty=.3), CTRL, .55, post=s13, sfx=[(.0, "whoosh", .35)] + [(.12 + 1.15 * q / 17, "saklar", .9) for q in (3.5, 8.5, 13.5)], amb="server")
def s14(cx):
    k = cx.T - w(79) + .05; fr = 0 if k < -.12 else min(4, (k + .12) * 26) if k < .5 else 4 + min(3, (k - .5) * 12); s = math.exp(-max(0, k) * 6) * (k > 0); e = eo(cx.t / .5); sprite(cx.d, "tombol", fr, W * .5 + s * W * .012 * math.sin(k * 75), H * (.27 + .3 * (1 - e)), W * 1.0, 0, 1, sh=.5)
    if k > 0: cx.d *= 1 - .45 * clamp(k * 4) * np.array((0, 1, 1), np.float32) * .6; glow(cx.d, W * .5, H * .26, W * .45, (1, .06, .06), .5 * s + .12)
shot("c15", "kendali", 73, [A_("ll_teman2", -1.15, .1, "look_around", [(0, "was_was"), (2.0, "takut")], 3), A_("ll_karyawati", 1.2, .1, "diam", [(0, "khawatir"), (2.0, "terkejut")], 5, acts=[(2.0, "cover_mouth")]), A_("ll_bos", 0, .25, "diam", [(0, "licik"), (1.9, "marah_besar")], 7, acts=[(w(79) - w(73) - .35, "chop")], prm=dict(energy=.8))], lambda u, t: dict(tz=.55 + .45 * u, tx=-.1 + .15 * u, ty=.32, sx=.01 * math.sin(t * 70) * math.exp(-max(0, t - 2.05) * 6) * (t > 2.05)), CTRL, .55, post=s14, sfx=[(w(79) - w(73), "impact", .9), (w(79) - w(73) + .15, "alarm", .5)], amb="server", g=dict(con=1.12))
QU = [("ll_teman1", -.55, -1.9), ("ll_wanita", .5, -1.7), ("ll_kemeja", -.05, -2.4), ("ll_guru", -.95, -.9), ("ll_ibu", .95, -.8), ("ll_teman3", 0, -.7), ("ll_putri", 1.0, -2.3), ("ll_tua", -1.5, -.1), ("ll_istri", 1.55, 0)]
def s15(cx): x, y, m, Z = P3(cx, (0, 3.2, 1.7)); glow(cx.d, x, y, 1.1 * m, (.35, .6, 1), .22 + .05 * math.sin(cx.t * 2)); mist(cx.d, cx.t, .14, (.45, .55, .7), y0=.5)
shot("c16", "brankas", 80, [A_(c, x, y, "diam", "netral", k, prm=dict(view="back", energy=.15), dim=.8) for k, (c, x, y) in enumerate(QU)], lambda u, t: dict(tz=-.25 + .75 * u, ty=.25), dict(WARM, k=.85, back=True, dir=(.2, .7, .3)), .6, post=s15, tr="fade", sfx=[(.1, "sub", .4), (w(86) - w(80), "pintu", .8)], amb="aula", g=dict(con=1.1))
# ================================================================== 6. penyeimbang
def s16(cx): coin(cx, .75, .25, .34, 7, gk=.22); dust(cx.d, cx.t, 80, 12)
shot("c17", "don", 89, [dict(ch="rg-main", pos=(-.12, -1.25), act="talk", ex=[(0, "bijak"), (1.6, "tenang")], prm=dict(energy=.35), speak=True)], lambda u, t: dict(tz=.15 + .5 * u, tx=.1 - .1 * u, ty=.12), dict(WARM, amb=(.3, .29, .34)), .55, post=s16, tr="dip", sfx=[(0, "sub", .3)], amb="aula", g=dict(ev=1.2))
def s17(cx):
    u = clamp((cx.t - .35) / 1.55); sx, sy, m, Z = P3(cx, (0, .25, .98)); sprite(cx.d, "es", 15 * u, sx, sy, .92 * m, 0, 1, sh=.4); glow(cx.d, sx, sy, .3 * m, (.25, .6, 1), .5 * (1 - u)); mist(cx.d, cx.t, .16 * (1 - u), (.75, .88, 1), y0=.5); dust(cx.d, cx.t, 60, 20)
shot("c18", "meja", 97, [], lambda u, t: dict(tz=.1 + .2 * u, tx=-.06 + .1 * u), {}, .5, post=s17, tr="fade", sfx=[(.3, "retak", .7), (1.1, "retak", .4)], amb="aula")
# ================================================================== 7. kekuasaan membesar
def king(cx, x, y, h, dim=1.0):
    X = P3(cx, (x, y, 0)); T_ = P3(cx, (x, y, h)); hp = X[1] - T_[1]; q = hp / 1.70; lay = np.zeros((H, W), np.float32); cv2.ellipse(lay, (int(X[0]), int(X[1])), (int(q * .5), int(q * .09)), 0, 0, 360, .75, -1); lay = cv2.GaussianBlur(lay, (0, 0), q * .05 + 1); cx.d *= 1 - lay[..., None]; sprite(cx.d, "raja", 0, X[0], X[1] - hp * .47, hp * 1.083, 0, 1, bri=dim, inv=None)
def s18(cx): u = ez(cx.t / 2.6); king(cx, 0, 1.6, .7 + 3.1 * u); 
SM = [("ll_teman1", -1.15, .1), ("ll_wanita", 1.1, .15), ("ll_kemeja", -.5, -.55), ("ll_ibu", .55, -.5), ("ll_tua", -1.9, .9), ("ll_guru", 1.9, .9)]
shot("c19", "aula_lebar", 102, [A_(c, x, y, "diam", [(0, "netral"), (1.2, "takut" if k % 2 else "cemas")], k, prm=dict(view="back") if k in (2, 3) else {}, acts=[(1.3, "look_up")] if k not in (2, 3) else []) for k, (c, x, y) in enumerate(SM)], lambda u, t: dict(tz=1.9 - .9 * u, ty=.4 + .35 * u), AUL, .75, pre=s18, post=lambda cx: dust(cx.d, cx.T, 110, 4, k=1.3), tr="fade", sfx=[(.2, "batu", .8), (1.5, "batu", .6)], amb="aula", g=dict(con=1.12, lift=.02))
def s19(cx): king(cx, .75, 1.5, 3.9 + .3 * cx.u); king(cx, -1.0, 2.4, 3.4, .7)
shot("c20", "aula_dekat", 108, [A_("ll_bos", .62, -.1, "berkacak", [(0, "dominan"), (1.4, "licik")], 3, hgt=1.12), A_("ll_kemeja", -.55, -.35, "berlutut", [(0, "cemas"), (1.3, "putus_asa")], 5, prm=dict(direction=1))], lambda u, t: dict(tz=.35 + .5 * u, tx=-.05 + .1 * u, ty=.35), AUL, .75, pre=s19, post=lambda cx: dust(cx.d, cx.T, 100, 5, k=1.2), sfx=[(w(111) - w(108), "impact", .7)], amb="aula", g=dict(con=1.14, lift=.01))
# ================================================================== 8. uang kertas
def icons(cx):
    for n, i, x in (("wifi", 119, .2), ("app", 121, .5), ("izin", 124, .8)):
        t = cx.T - w(113) - .5 - .12 * x; k = cx.T - w(i) - .05
        if t > 0: s = 1 + .1 * math.exp(-max(0, k) * 10) * (k > 0); sprite(cx.d, "ikon_" + n, 0 if k < 0 or (k < .22 and int(k * 30) % 3 == 1) else 1, W * x, H * (.185 - .25 * (1 - eo(t / .35))), W * .29 * s, 0, 1, sh=.45); 
        if t > 0 and k < 0: glow(cx.d, W * x, H * .185, W * .1, {"wifi": (.1, .5, 1), "app": (.1, .9, .5), "izin": (1, .6, .1)}[n], .16)
def s20(cx):
    u = ez((cx.t - .7) / 1.1); a, b = P3(cx, (-.08, -.25, 1.12)), P3(cx, (.55, 1.2, 1.25)); x, y = bez(a, b, u, .12 * a[2]); m = a[2] + (b[2] - a[2]) * u
    if u < 1: sprite(cx.d, "lembar", int(cx.t * 12) % 14, x, y, .55 * m, -4 + 8 * u, 1, sh=.3)
    icons(cx); dust(cx.d, cx.t, 50, 8)
shot("c21", "toko", 113, [VEND([(0, "netral"), (1.8, "tersenyum")], acts=[(1.4, "receive_item")], prm=dict(partner_dx=-40, direction=-1)), A_("ll_tua", -.3, -.05, "memberi", "tersenyum", 3, prm=dict(direction=1)), A_("ll_putri", -1.05, .1, "diam", "senang", 5)], lambda u, t: dict(tz=.1 + .3 * u, tx=-.1 + .12 * u, ty=.3), WARM, .5, post=s20, tr="dip", sfx=[(.7, "kertas", .7), (w(119) - w(113) + .05, "padamkan", .8)], amb="toko", g=dict(warm=.03))
def bsk(cx):
    sx, sy, m, Z = P3(cx, (.26, -.2, .95)); icons(cx); dust(cx.d, cx.t, 50, 8)
shot("c22", "toko_b", 120, [VEND("bahagia", acts=[(.2, "wave")]), A_("ll_tua", -.15, 0, "carry_box", "bahagia", 3), A_("ll_putri", .55, -.15, "jump", "tertawa", 5)], lambda u, t: dict(tz=.2 + .3 * u, tx=.1 - .15 * u, ty=.3), WARM, .5, post=bsk, tr="fade", sfx=[(w(121) - w(120) + .05, "padamkan", .8), (w(124) - w(120) + .05, "padamkan", .8)], amb="toko", g=dict(warm=.03))
# ================================================================== 9. konspirasi & bukti
def s23(cx):
    for (x, z), i in (((0, 1.78), 128), ((-1.12, 2.25), 130), ((1.12, 2.22), 133)):
        t = cx.T - w(i)
        if t > 0: X = P3(cx, (x, 1.98, z)); glow(cx.d, X[0], X[1], .42 * X[2], (1, .5, .25), .26 * math.exp(-t * 1.1) + .05)
    dust(cx.d, cx.t, 90, 9)
def pcam(u, t):
    a = ez((t - (w(130) - w(125) - .35)) / .6); b = ez((t - (w(133) - w(125) - .3)) / .7); return dict(tz=.1 + .8 * ez(t / 1.6) + .3 * a, tx=-.45 * a + .95 * b, ty=.12 + .22 * a)
shot("c23", "papan", 125, [A_("ll_teman3", -.98, .55, "berpikir", "curiga", 3, prm=dict(view="back")), A_("ll_teman2", 1.0, .6, "point_up", "ide" if 0 else "menilai", 5, acts=[(2.6, "berpikir")])], pcam, dict(WARM, amb=(.3, .28, .3)), .55, post=s23, tr="fade", hide=(130, 131), sfx=[(.1, "kertas", .4), (w(130) - w(125) - .2, "whoosh", .35), (w(130) - w(125), "sub", .4), (w(133) - w(125) - .2, "whoosh", .35)], amb="aula", g=dict(con=1.12, ev=.95, sat=1.05))
def s24(cx):
    k = cx.T - w(139) + .15; sx, sy, m, Z = P3(cx, (0, .2, .92)); sprite(cx.d, "berkas", 13 * clamp(k / .75), sx, sy - .02 * m, 1.12 * m, 0, 1, sh=.35); q = eo((cx.T - w(141)) / .5)
    if q > 0: a = (cx.T - w(141)) * 1.5; sprite(cx.d, "lup", 0, sx + .12 * m * math.sin(a) + (1 - q) * m * .8, sy + .06 * m * math.cos(a) - .02 * m, .62 * m, 10 * math.sin(a), 1, sh=.45)
    dust(cx.d, cx.t, 60, 20)
shot("c24", "meja", 136, [], lambda u, t: dict(tz=.0 + .3 * u, ty=.12), {}, .5, post=s24, tr="dip", sfx=[(w(139) - w(136) - .1, "kertas", .9), (w(141) - w(136), "whoosh", .25), (w(143) - w(136), "sub", .5)], amb="aula")
# ================================================================== 10. siapa pengendalinya
def rn(cx): rain(cx.d, cx.t, 200, .8); mist(cx.d, cx.t, .16, (.45, .48, .56))
def crowd(y, xs, v, sd, dr=1): N = ("ll_teman1", "ll_teman3", "ll_wanita", "ll_teman2", "ll_teman4", "ll_guru"); return [dict(ch=N[(i + sd) % 6], pos=(0, y), path=[(0, x, y), (12, x + dr * v * 12, y)], act="walk" if i % 2 else "umbrella", t0=-.31 * i - 1, seed=i + sd, ex="renung", prm=dict(direction=dr)) for i, x in enumerate(xs)]
shot("c25", "jalan_hujan", 144, crowd(2.2, (-2.4, -1.2, 1.3), .42, 0) + crowd(.6, (2.6, 1.5), .4, 3, -1) + [dict(ch="rg-main", pos=(0, -1.75), act="talk", ex=[(0, "tajam"), (1.4, "determinasi")], prm=dict(energy=.35), speak=True)], lambda u, t: dict(tz=.3 + .55 * u, tx=.12 - .15 * u, ty=.05), dict(NIGHT, refl=.32), .6, post=rn, tr="fade", sfx=[(0, "sub", .4)], amb="hujan", g=dict(sat=1.1, con=1.12))
shot("c26", "kendali", 150, [A_("ll_bos", 0, .35, "diam", "netral", 3, prm=dict(view="back", energy=.15), dim=.42, hgt=1.08), A_("ll_teman2", -1.5, .8, "laptop", "dingin", 5, dim=.6), A_("ll_karyawati", 1.5, .8, "tablet", "dingin", 6, dim=.6)], lambda u, t: dict(tz=.2 + .7 * u, ty=.12), dict(CTRL, back=True), .6, tr="fade", post=lambda cx: dust(cx.d, cx.t, 50, 8, (.6, .8, 1)), sfx=[(.02, "whoosh", .35), (.2, "sub", .5)], amb="server", g=dict(con=1.12))
def cc(cx):
    t = cx.T - w(155) + .15
    for x, s, d in ((.2, 1, 0), (.8, -1, .16)):
        e = eo((t - d) / .35)
        if e > 0:
            rgb, a = spr("cctv", 0); k = 4 * math.sin(cx.t * 1.6); f = "cctv" if s > 0 else "cctv_m"; sprite(cx.d, f, 0, W * x, H * (.13 - .25 * (1 - e)), W * .42, s * k, 1, sh=.4); 
            if int(cx.t * 3) % 2 == 0: glow(cx.d, W * (x + s * .02), H * .13, W * .02, (1, .1, .08), .9 * e)
shot("c27", "kendali_jauh", 154, [A_("ll_bos", 0, .5, "diam", [(0, "netral"), (.9, "curiga"), (1.5, "cemas")], 3, acts=[(.6, "look_around")], prm=dict(energy=.5)), A_("rg-main", -.52, -2.55, "diam", "netral", 4, prm=dict(view="back", energy=.1), dim=.22, focus=5), A_("ll_kemeja", .55, -2.45, "diam", "netral", 5, prm=dict(view="back", energy=.1), dim=.22, focus=5)], lambda u, t: dict(tz=.55 - .75 * u, ty=.12), CTRL, .55, post=cc, sfx=[(w(155) - w(154) - .1, "servo", .7), (w(157) - w(154), "saklar", .5)], amb="server", g=dict(con=1.12))
# ================================================================== 11. teknologi & manusia
def s28(cx): stream(cx, (-.35, -.2, 1.1), (.45, -.1, 1.15), .7, 6, .14, .6); dust(cx.d, cx.t, 60, 10)
shot("c28", "taman", 159, [A_("ll_kemeja", -.5, 0, "tablet", "tersenyum", 3), A_("ll_tua", .42, .05, "diam", "bahagia", 5, acts=[(.8, "tablet")]), A_("ll_istri", 1.25, .5, "diam", "tersenyum", 6, acts=[(1.1, "nod")]), A_("ll_putri", -1.2, .2, "clap", "tertawa", 7), A_("ll_bocah", -1.75, 1.0, "jump", "senang", 8, focus=.8)], lambda u, t: dict(tz=.45 - .3 * u, tx=-.1 + .15 * u), dict(SUN, dir=(.6, .55, .58)), .55, post=s28, tr="dip", sfx=[(.7, "kilau", .4)], amb="taman")
def mono(cx): X, T_ = P3(cx, (0, 2.6, 0)), P3(cx, (0, 2.6, 4.0)); hp = X[1] - T_[1]; q = hp * .5; glow(cx.d, X[0], X[1] - hp * .6, q * .8, (.2, .55, 1), .35 + .06 * math.sin(cx.t * 3)); sprite(cx.d, "monolit", 0, X[0], X[1] - hp * .5, hp * .933, 0, 1)
BO = [("ll_teman1", -1.05, .7), ("ll_wanita", 1.05, .7), ("ll_guru", -.62, -.2), ("ll_ibu", .62, -.2), ("ll_kemeja", 0, .3), ("ll_tua", -1.85, 1.3), ("ll_istri", 1.85, 1.3), ("ll_teman3", -1.45, -.2), ("ll_karyawati", 1.45, -.2)]
shot("c29", "aula_lebar", 163, [A_(c, x, y, "berlutut", "lelah", k, prm=dict(direction=1 if x <= 0 else -1, energy=.15), t0=-k, post=lambda p, t: replace(p, head_tilt=p.head_tilt + 14 * ez(t / 1.4), lean=p.lean + 12 * ez(t / 1.4) * (p.facing or 1))) for k, (c, x, y) in enumerate(BO)], lambda u, t: dict(tz=1.0 + .8 * u, ty=.45), dict(AUL, key=(.55, .8, 1.15), rim=(.4, .75, 1.2), back=True, dir=(0, .7, .3)), .75, pre=mono, post=lambda cx: dust(cx.d, cx.T, 100, 5, (.6, .8, 1), 1.2), tr="fade", sfx=[(.05, "boom", .55), (.3, "dengung", .5)], amb="server", g=dict(con=1.12, lift=.02))
# ================================================================== 12. penutup
shot("c30", "atap", 169, [A_("rg-main", -.5, -1.25, "talk", [(0, "bijak"), (2, "tajam")], 3, z=.08, prm=dict(energy=.35), speak=True), A_("ll_kemeja", .55, -1.2, "scroll_phone", [(0, "tersenyum"), (2.2, "berpikir")], 5, z=.08, acts=[(w(173) - w(169), "berpikir")])], lambda u, t: dict(tz=.1 + .6 * u, tx=-.12 + .2 * u, ty=.12), dict(key=(1, .74, .5), amb=(.34, .34, .44), rim=(1, .6, .32)), .55, post=lambda cx: (mist(cx.d, cx.t, .08, (.4, .35, .45)), coin(cx, .68, .28, .26 * eo((cx.t - .9) / .5) + .001, 8, gk=.15)), tr="fade", sfx=[(.9, "kilau", .3)], amb="angin", g=dict(sat=1.15, con=1.1, ev=1.15))
def s31(cx):
    T = cx.T; r = ez((T - w(180)) / 1.1); c = P3(cx, (0, -.25, 2.55 + .05 * math.sin(cx.t * 1.5))); sw = 4 * math.sin(cx.t * 1.3); pull = .30 * ez((T - w(183)) / .5) + .55 * ez((T - w(185)) / 1.0); money(cx, 0, -.32, 1.08 + pull, .78, sw * .5, cross=c)
    sprite(cx.d, "silang", 0, c[0], c[1] - .05 * c[2], 1.3 * c[2], sw, 1, sh=.3); dust(cx.d, cx.t, 110, 21, k=1.2)
def giant(cx):
    r = ez((cx.T - w(180)) / 1.0); c = dict(ch="ll_bos", pos=(-.42, 1.2), act="terbuka", ex="misterius" if r < .8 else "tajam", seed=2, hgt=2.4, dim=.10 + .16 * r, prm=dict(energy=.1), z=-.42, vol=1.0)
    if r > 0: b = cx.d.copy(); actor(b, None, cx.pl, cx.cam, c, cx.t, 4, dict(AUL, refl=0), 0); cx.d[:] = cx.d * (1 - r) + b * r
shot("c31", "aula_dekat", 178, [A_("ll_kemeja", 0, 0, "memberi", [(0, "tenang"), (w(180) - w(178) + .4, "curiga"), (w(185) - w(178), "terkejut")], 3, acts=[(w(185) - w(178) + .1, "mengangkat")], prm=dict(energy=.3))], lambda u, t: dict(tz=.55 - .35 * u, ty=.42 + .12 * u, tx=-.05), AUL, .75, pre=giant, post=s31, tr="dip", sfx=[(w(180) - w(178), "sub", .6), (w(183) - w(178), "tali", .6), (w(185) - w(178) + .1, "tali", .7)], amb="aula", g=dict(con=1.12, lift=.02))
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
    e = ez((T - VO_END - .25) / .7)
    if e > 0: a = cv2.GaussianBlur(a, (0, 0), 1 + 16 * e * W / 1080) * (1 - .72 * e)
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); img = subs(img, T); d = ImageDraw.Draw(img, "RGBA")
    if w(11) < T < w(25) - .1: d.text((W * .95, H * .965), "ILUSTRASI", font=font("body", int(W * .026)), fill=(245, 242, 234, 190), anchor="rs")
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
