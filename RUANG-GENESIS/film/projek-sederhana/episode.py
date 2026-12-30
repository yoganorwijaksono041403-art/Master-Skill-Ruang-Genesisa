"""Mesin episode film 'Ternyata yang Paling Sederhana' (produksi penuh).
Episode = garis waktu dialog (baris suara final) + daftar shot berlabuh ke dialog. Komposit memakai film.py & sampel.py.
python episode.py EP1 [--prev] [--at t1,t2] [--dari s --sampai s --out f.mp4] [-j 3] [--timeline]"""
import json, math, sys, argparse
from dataclasses import replace
from functools import lru_cache
import numpy as np, cv2
import sampel as SP
from sampel import (P, TXT, dur, visemes, seat, G0, R0, WARMK, figuran, outside, steam, Cx, chunks, smooth, acting, clamp, ez, eo,
                    plate, Cam, warp, world, actor, dust, grade, glow, font, struk, TBL)
import film as F
from PIL import Image, ImageDraw

GPOS, RPOS, DPOS, APOS = (-1.10, 1.52), (-.10, 1.52), (-.86, 2.28), (-.30, 2.28)

# ================================================================= garis waktu dialog
class EP:
    def __init__(s, name, title):
        s.name, s.title, s.L, s.t, s.shots, s.sfx, s.music, s.notes = name, title, [], 0.0, [], [], [], []
    def gap(s, d): s.t += d; return s
    def line(s, i, who, gap=.25):
        s.t += gap; a = s.t; s.L.append((i, who, a, a + dur(i))); s.t += dur(i); return a
    def beat(s, d):                     # aksi tanpa dialog (tawa, gerak) dengan durasi tetap
        a = s.t; s.t += d; return a
    def at(s, i, frac=0.0, off=0.0):
        for k, w, a, b in s.L:
            if k == i: return a + (b - a) * frac + off
        raise KeyError(i)
    def shot(s, t0, view, cam="static", cast=None, **kw): s.shots.append(dict(t0=t0, view=view, cam=cam, cast=cast, **kw))
    def done(s, tail=1.2):
        s.dur = s.t + tail; s.shots.sort(key=lambda x: x["t0"]); return s
    def S(s): return dict(L=s.L, name=s.name, dur=s.dur)
def mouth(E, who, t, shape=False):
    for i, w, a, b in E.L:
        if w == who and a - .02 <= t <= b:
            op, sh = visemes(i); j = (t - a) * 30; x = np.arange(len(op)); return float(np.interp(j, x, sh if shape else op))
    return 0.
def speaking(E, t):
    for i, w, a, b in E.L:
        if a <= t <= b: return w
    return None
def last_laugh(E, t, win=2.2):
    """detik sejak baris berawalan HAHAHA terakhir (untuk reaksi pendengar)"""
    for i, w, a, b in reversed(E.L):
        if a <= t and TXT[i].upper().startswith("HAHA") and t - a < win: return t - a
    return None

# ================================================================= aktor
def sit(E, ch, pos, d, seed, who, base, keys=(), ex=(), L=None, t=0.0, k=.6, fg=None):
    keys = [(0, base)] + list(keys); ex = list(ex) or [(0, "tenang")]
    c = seat(ch, keys, d, seed, pos, ex, L, None, t, None)
    post0 = c["post"]
    def post(p, tt):
        q = post0(p, tt); return replace(q, mouth_open=mouth(E, who, t) * k if who else 0, mouth_shape=mouth(E, who, t, True) if who else 0)
    c["post"] = post
    if fg: c.update(fg)
    return c
def walker(E, ch, path, d, seed, who, L, t, ex="tenang", stop_act="diam", view=None, k=.55, extra=None, toff=0.0):
    end = path[-2][0]
    def post(p, _):
        q = dict(extra(t, end) if extra else {})
        return replace(p, fx=(), expression=ex if isinstance(ex, str) else ex(t), mouth_open=mouth(E, who, t) * k if who else 0, mouth_shape=mouth(E, who, t, True) if who else 0, **q)
    prm = dict(direction=d, energy=.35);
    if view: prm["view"] = view
    return dict(ch=ch, pos=path[0][1:], act="walk", t0=0, seed=seed, prm=prm, path=path, acts=[(end, stop_act)], post=post, L=L, vol=.95, toff=toff)

def react(E, t, me, base_ex="tenang"):
    """ekspresi pendengar: tersenyum/tertawa sesudah lelucon, simak saat yang lain bicara"""
    lg = last_laugh(E, t)
    if lg is not None and speaking(E, t) != me: return "tertawa" if lg < 1.4 else "tersenyum"
    return base_ex

# ================================================================= EP1: Scene 1 + Scene 2
def ep1():
    E = EP("EP1", "BAGIAN 1 — MALAM YANG BIASA")
    E.gap(1.0); T_kota = 0.0; E.beat(4.6)                                     # 1.1 kota (judul)
    T_tiba = E.t; E.beat(6.4)                                                  # 1.2 mobil tiba (sekuens Blender)
    T_aspal = E.t; E.beat(3.0)                                                 # 1.3 pintu terbuka, kaki menapak
    T_trot = E.t; E.beat(4.2)                                                  # 1.4 berjalan ke pintu kafe
    T_masuk = E.t; E.beat(1.6)                                                 # 1.5 interior: Riki & Dimas
    a1 = E.line("s1_01_genesis", "g", .2)                                     # 1.6
    a2 = E.line("s1_02_riki", "r", .35)                                       # 1.7
    a3 = E.line("s1_03_genesis", "g", .3)                                     # 1.8 salam
    T_tawa1 = E.beat(1.6)                                                      # 1.9 tawa bersama
    T_duduk = E.t
    a4 = E.line("s1_04_dimas", "d", .3)                                       # 1.10
    a5 = E.line("s1_05_genesis", "g", .3)                                     # 1.11 + barista
    a6 = E.line("s1_06_riki", "r", .3)                                        # 1.12
    a7 = E.line("s1_07_genesis", "g", .3)                                     # 1.13
    T_cup = E.beat(3.4)                                                        # 1.14 cangkir datang, tawa
    E.gap(.6)
    b1 = E.line("s2_01_andre", "a", .4)                                       # 2.1 Andre datang
    b2 = E.line("s2_02_riki", "r", .25)                                       # 2.2
    b3 = E.line("s2_03_andre", "a", .35)                                      # 2.3 Andre duduk
    b4 = E.line("s2_04_dimas", "d", .3)                                       # 2.4
    T_tawa2 = E.beat(1.5)                                                      # 2.5
    b5 = E.line("s2_05_andre", "a", .2)                                       # 2.6 jam & sepatu
    b6 = E.line("s2_06_riki", "r", .3)                                        # 2.7
    b7 = E.line("s2_07_andre", "a", .3)                                       # 2.8
    b8 = E.line("s2_08_genesis", "g", .45)                                    # 2.9
    b9 = E.line("s2_09_andre", "a", .25)                                      # 2.10
    b10 = E.line("s2_10_genesis", "g", .55)                                   # 2.11
    T_tawa3 = E.beat(1.4)                                                      # 2.12
    b11 = E.line("s2_11_andre", "a", .1)                                      # 2.13
    b12 = E.line("s2_12_genesis", "g", .35)                                   # 2.14
    T_luar = E.beat(3.6)                                                       # 2.15 dari luar jendela
    E.done(2.6)
    # ---- shot (berlabuh ke dialog; J-cut di beberapa titik)
    E.shot(0, "kota", "crane", cast="none", title=True)
    E.shot(T_tiba, "tiba", "seq")
    E.shot(T_aspal, "aspal", "static", cast="aspal")
    E.shot(T_trot, "trotoar", "track", cast="trotoar")
    E.shot(T_masuk, "lebar", "dolly", cast="s1_masuk")
    E.shot(a2 - .25, "cu_riki", "push", cast="s1_berdiri")
    E.shot(a3 - .2, "dua", "static", cast="s1_salam")
    E.shot(T_duduk - .15, "ots_dimas", "static", cast="s1_duduk")
    E.shot(a5 - .15, "cu_gen", "static", cast="s1_duduk")
    E.shot(E.at("s1_05_genesis", .58), "kasir", "static", cast="barista")      # "Mas, Americano satu…"
    E.shot(a6 - .15, "cu_riki", "push", cast="s1_duduk")
    E.shot(a7 - .15, "cu_gen", "push", cast="s1_duduk")
    E.shot(T_cup, "cangkir", "push", cast="cangkir")
    E.shot(T_cup + 1.6, "dua", "static", cast="s1_duduk")
    E.shot(b1 - .5, "lebar", "dolly", cast="s2_masuk")
    E.shot(b2 - .15, "cu_riki", "static", cast="s2_berdiri")
    E.shot(b3 - .1, "cu_andre", "lowpush", cast="s2_duduk")
    E.shot(b4 - .15, "cu_dimas", "static", cast="s2_duduk")
    E.shot(T_tawa2, "dua", "static", cast="s2_duduk")
    E.shot(b5 - .1, "cu_andre", "push", cast="s2_jam")
    E.shot(b6 - .15, "cu_riki", "static", cast="s2_duduk")
    E.shot(b7 - .1, "cu_andre", "static", cast="s2_duduk")
    E.shot(b8 - .3, "cu_gen", "static", cast="s2_seruput")
    E.shot(b9 - .1, "cu_andre", "static", cast="s2_duduk")
    E.shot(b10 - .3, "cu_gen", "slowpush", cast="s2_duduk")
    E.shot(T_tawa3, "dua", "static", cast="s2_duduk")
    E.shot(b11 - .1, "cu_andre", "static", cast="s2_duduk")
    E.shot(b12 - .15, "cu_gen", "static", cast="s2_duduk")
    E.shot(T_luar, "luar", "slowpull", cast="s2_duduk")
    E.marks = dict(T_tiba=T_tiba, T_aspal=T_aspal, T_trot=T_trot, T_masuk=T_masuk, T_tawa1=T_tawa1, T_duduk=T_duduk, T_cup=T_cup, T_tawa2=T_tawa2, T_tawa3=T_tawa3, T_luar=T_luar)
    return E
EPS = dict(EP1=ep1)

# ================================================================= pemeran per keadaan adegan
def cast_for(E, key, t, L):
    m = E.marks; rx = lambda me, base="tenang": react(E, t, me, base)
    G = lambda keys=(), ex=None, **k: sit(E, "fg_genesis", GPOS, 1, 3, "g", G0, keys, ex or [(0, "g_senyum" if rx("g") != "tenang" else "g_tenang")], L, t, .55, **k)
    Rk = lambda keys=(), ex=None: sit(E, "fg_riki", RPOS, -1, 7, "r", R0, keys, ex or [(0, rx("r", "tersenyum") if speaking(E, t) != "r" else ("tertawa" if TXT_at(E, t).startswith("HAHA") else "senang"))], L, t, .68)
    D_ = dict(G0, lean=2, look=.45, head_tilt=2)
    D = lambda keys=(), ex=None: sit(E, "fg_dimas", DPOS, 1, 5, "d", D_, keys, ex or [(0, rx("d", "santai") if speaking(E, t) != "d" else "menyindir")], L, t, .6)
    A_ = dict(R0, lean=5, head_tilt=3, look=.5, look_y=.1)
    A = lambda keys=(), ex=None: sit(E, "fg_andre", APOS, -1, 9, "a", A_, keys, ex or [(0, rx("a", "percaya_diri") if speaking(E, t) != "a" else ("tertawa" if TXT_at(E, t).upper().startswith(("HAHA", "ANJIR")) else "bangga"))], L, t, .72)
    if key in ("none", None): return []
    if key == "aspal":      # kaki Genesis turun dari mobil lalu melangkah keluar frame
        return [walker(E, "fg_genesis", [(0, -1.45, 6.05), (.9, -1.45, 6.05), (2.9, -2.6, 5.0), (99, -2.6, 5.0)], -1, 3, None, L, t, "g_tenang", stop_act="walk", toff=m["T_aspal"])]
    if key == "trotoar":
        return [walker(E, "fg_genesis", [(0, -4.25, 4.5), (4.2, -6.1, 7.6), (99, -6.1, 7.6)], 1, 3, None, L, t, "g_tenang", view="back", stop_act="walk", toff=m["T_trot"])]
    if key == "barista":
        return [b for b in figuran(t) if b["ch"] == "fg_barista"]
    if key == "cangkir": return []
    if key == "s1_masuk":   # Genesis masuk dari kanan depan; satu lambaian saat menyapa
        a1 = E.at("s1_01_genesis"); tt = t - m["T_masuk"]
        g = walker(E, "fg_genesis", [(0, 2.1, .05), (.2, 2.1, .05), (a1 - m["T_masuk"] + 1.8, .55, 1.0), (99, .55, 1.0)], -1, 3, "g", L, t, "g_senyum", toff=m["T_masuk"])
        if a1 - .1 <= t <= a1 + 1.0: g["acts"] = [(a1 - .1 - m["T_masuk"], "wave"), (a1 + 1.0 - m["T_masuk"], "walk")]
        r = Rk([(a1 - .2, R0), (a1 + .6, dict(R0, lean=-2, head_tilt=-4, look=-.7, look_y=0))], [(0, "lelah"), (a1 + .5, "terkejut"), (E.at("s1_02_riki"), "tertawa")])
        return [g, r, D([(a1 + .3, D_), (a1 + 1.1, dict(D_, look=.8, head_tilt=-2))], [(0, "santai"), (a1 + .7, "tersenyum")])]
    if key in ("s1_berdiri", "s1_salam"):
        st = dict(ch="fg_genesis", pos=(-1.32, 1.18) if key == "s1_salam" else (.55, 1.0), act="diam", prm=dict(direction=1 if key == "s1_salam" else -1, energy=0, seed=3), seed=3, L=L, vol=.95,
                  post=lambda p, _: replace(p, fx=(), expression="g_tawa" if speaking(E, t) != "g" and last_laugh(E, t) else "g_senyum", mouth_open=mouth(E, "g", t) * .55, mouth_shape=mouth(E, "g", t, True),
                                             hand_R=(14, -24) if key == "s1_salam" and E.at("s1_03_genesis", .35) < t < E.at("s1_03_genesis", .95) else p.hand_R))
        return [st, Rk(), D()]
    if key in ("s1_duduk", "s2_masuk", "s2_berdiri", "s2_duduk", "s2_jam", "s2_seruput"):
        out = [G(([(E.at("s2_08_genesis") - .4, G0), (E.at("s2_08_genesis") + .3, dict(G0, hand_R=(12, -25.5), head_tilt=-2)), (E.at("s2_08_genesis", 1, -.6), dict(G0, hand_R=(12, -25.5), head_tilt=-2)), (E.at("s2_08_genesis", 1), G0)] if key == "s2_seruput" else
                   [(E.at("s2_10_genesis") - .5, G0), (E.at("s2_10_genesis") + .6, dict(G0, lean=4, head_tilt=-1.5))] if t > E.at("s2_09_andre") else ()),
                 ex=[(0, "g_fokus" if E.at("s2_10_genesis") <= t <= E.at("s2_10_genesis", 1) else ("g_tawa" if (speaking(E, t) == "g" and TXT_at(E, t).startswith("HAHA")) else "g_senyum" if rx("g") != "tenang" else "g_tenang"))]),
               Rk(), D()]
        if key == "s2_masuk":
            b1 = E.at("s2_01_andre"); out.append(walker(E, "fg_andre", [(0, 2.2, .1), (.1, 2.2, .1), (b1 + 1.6 - (b1 - .5), .35, 1.05), (99, .35, 1.05)], -1, 9, "a", L, t, "senang", toff=b1 - .5))
        elif key == "s2_berdiri":
            out.append(dict(ch="fg_andre", pos=(.35, 1.05), act="diam", prm=dict(direction=-1, energy=0, seed=9), seed=9, L=L, vol=.95, post=lambda p, _: replace(p, fx=(), expression="bangga")))
        elif t > E.at("s2_03_andre") - .2:
            hand = [(E.at("s2_05_andre", .3), A_), (E.at("s2_05_andre", .38), dict(A_, hand_R=(19, -30), head_tilt=6)), (E.at("s2_05_andre", .62), dict(A_, hand_R=(19, -30), head_tilt=6)), (E.at("s2_05_andre", .7), A_)] if key == "s2_jam" else ()
            out.append(A(hand))
        if t >= E.at("s1_07_genesis", 1): out.append(dict(ch="fg_barista", pos=(3.0, 2.95), act="diam", prm=dict(energy=0, seed=4), seed=4, L=dict(WARMK, k=.8), focus=2.2, post=lambda p, _: replace(p, fx=(), expression="tenang")))
        return out
    return []
def TXT_at(E, t):
    for i, w, a, b in E.L:
        if a <= t <= b: return TXT[i]
    return ""

# ================================================================= kamera per jenis gerak
def cam_of(view, kind, u):
    e = ez(u) * .5 + u * .5
    base = dict(lebar=dict(tz=.35, tx=.02, ty=-.02, zoom=1.12), dua=dict(tz=.12), cu_riki=dict(tz=.10), cu_gen=dict(tz=.05, tx=.02), cu_dimas=dict(tz=.06), cu_andre=dict(tz=.06),
                ots_dimas=dict(tz=.04), luar=dict(tz=.0), cangkir=dict(tz=.0), kasir=dict(tz=.05), kota=dict(tz=0), trotoar=dict(tz=0), aspal=dict(tz=0), meja_dekat=dict(tz=.06)).get(view, {})
    c = dict(base)
    if kind == "dolly": c["tz"] = c.get("tz", 0) + .5 * e; c["tx"] = c.get("tx", 0) - .2 * e
    elif kind == "push": c["tz"] = c.get("tz", 0) + .10 * e
    elif kind == "slowpush": c["tz"] = c.get("tz", 0) + .32 * ez(u)
    elif kind == "lowpush": c["tz"] = c.get("tz", 0) + .08 * e; c["ty"] = c.get("ty", 0) - .03
    elif kind == "slowpull": c["tz"] = c.get("tz", 0) + .25 * (1 - e)
    elif kind == "track": c["tz"] = c.get("tz", 0) + .9 * e
    elif kind == "crane": c["ty"] = 1.2 * (1 - ez(u)); c["tz"] = 2.0 * ez(u)
    return {k: float(v) for k, v in c.items()}

@lru_cache(maxsize=6)
def seq_frame(name, i):
    fs = sorted((P / f"build/{name}30").glob("*.png")); f = fs[min(i, len(fs) - 1)]; im = cv2.imread(str(f))[:, :, ::-1].astype(np.float32) / 255
    return cv2.resize(im, (F.W, F.H), interpolation=cv2.INTER_CUBIC)
def seq_len(name): return len(list((P / f"build/{name}30").glob("*.png")))

def draw(E, sh, t, t1):
    W, H = F.W, F.H; view = sh["view"]; u = clamp((t - sh["t0"]) / max(.5, t1 - sh["t0"]))
    if view == "tiba":
        n = seq_len("tiba"); a = seq_frame("tiba", int(u * (n - 1))).copy(); dust(a, t, 18, 9, (1, .8, .6), .3); return grade(a, t, fi=int(t * 30), con=1.08, sat=1.04, warm=.01)
    pl = plate(view); cam = Cam(pl[2], **cam_of(view, sh["cam"], u)); d, inv = warp(pl, cam); d = d.copy()
    cx = Cx(); cx.T, cx.t, cx.d, cx.inv, cx.pl, cx.cam = t, t - sh["t0"], d, inv, pl, cam; cx.P = lambda p: (lambda q: cam.out(*q))(world(pl, p))
    interior = view not in ("kota", "trotoar", "aspal")
    if interior and view not in ("cangkir", "luar", "kasir"): outside(cx, 1.0 if view == "lebar" else .8)
    sw = .22 * max(0, math.sin(t * 1.05 + .6)) ** 6
    L = dict(WARMK, rim=tuple(v + sw for v in WARMK["rim"])) if interior else dict(key=(.8, .82, .95), amb=(.22, .24, .3), rim=(1.0, .62, .36), dir=(-.3, .6, .5), refl=.25)
    cast = cast_for(E, sh.get("cast"), t, L)
    if view in ("lebar", "dua", "cu_riki", "cu_gen", "cu_dimas", "cu_andre", "ots_dimas") and sh.get("cast") not in ("barista",):
        cast += [c for c in figuran(t) if c["ch"] != "fg_barista" or not any(x["ch"] == "fg_barista" for x in cast)]
    focus = dict(cu_riki="fg_riki", cu_gen="fg_genesis", cu_dimas="fg_dimas", cu_andre="fg_andre", ots_dimas="fg_dimas").get(view)
    if focus:
        for c in cast:
            if c["ch"] in ("fg_genesis", "fg_riki", "fg_dimas", "fg_andre") and c["ch"] != focus: c["focus"] = 7 if view != "ots_dimas" or c["ch"] != "fg_genesis" else 10; c["dim"] = .62
    for c in sorted(cast, key=lambda c: world(pl, (*c["pos"], 0))[2], reverse=True): actor(d, inv, pl, cam, c, t - c.get("toff", 0), 5, L, .55)
    if interior:
        steam(cx, (-.82, 1.46, .86), 1, 1.4 if view == "cangkir" else 1.0); steam(cx, (-.33, 1.72, .86), 2, .9)
        if view in ("lebar", "kasir"): steam(cx, (3.35, 2.2, 1.5), 3, 1.6)
        dust(d, t, 34, 6, (1, .86, .62), .55); return grade(d, t, fi=int(t * 30), con=1.10, sat=1.06, warm=.015, ev=1.28)
    dust(d, t, 26, 8, (.9, .85, .8), .35); return grade(d, t, fi=int(t * 30), con=1.08, sat=1.0, warm=-.005, ev=1.15)

def subs(E, img, t):
    W, H = F.W, F.H
    for i, w, a, b in E.L:
        for c, x0, x1 in chunks(TXT[i], a, b):
            if x0 - .05 <= t < x1 + .05:
                d = ImageDraw.Draw(img, "RGBA"); f = font("subtitle", int(W * .056)); k = eo((t - x0 + .05) / .12)
                d.multiline_text((W / 2, H * .80), c, font=f, fill=(246, 242, 234, int(255 * k)), anchor="mm", align="center", spacing=int(W * .012), stroke_width=max(2, W // 330), stroke_fill=(0, 0, 0, int(215 * k)))
                return img
    return img
E_ = {}
def get(name):
    if name not in E_: E_[name] = EPS[name]()
    return E_[name]
def frame(name, fi):
    E = get(name); W, H = F.W, F.H; T = fi / 30; sh = E.shots; j = max(i for i in range(len(sh)) if sh[i]["t0"] <= T + 1e-6)
    t1 = sh[j + 1]["t0"] if j + 1 < len(sh) else E.dur; a = draw(E, sh[j], T, t1)
    if T < .8: a = a * ez(T / .8)                                     # fade in dari hitam
    if E.dur - T < 1.6: a = a * ez((E.dur - T) / 1.6)
    if sh[j]["view"] == "cangkir" and t1 - T < .4 and j + 1 < len(sh):   # dissolve ke shot berikut
        k = 1 - (t1 - T) / .4; a = a * (1 - k) + draw(E, sh[j + 1], T, sh[j + 2]["t0"] if j + 2 < len(sh) else E.dur) * k
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
    img = subs(E, img, T); d = ImageDraw.Draw(img, "RGBA")
    d.text((W * .05, H * .045), "RUANG GENESIS", font=font("title", int(W * .028)), fill=(226, 190, 104, 165))
    if sh[j].get("title"):
        k = clamp(min(T - 1.0, sh[j + 1]["t0"] - .3 - T) / .5)
        if k > 0:
            for n_, s_ in enumerate(("TERNYATA YANG", "PALING SEDERHANA,", "JUSTRU YANG PALING", "BANYAK MEMBERI")):
                d.text((W / 2, H * (.31 + .045 * n_)), s_, font=font("title", int(W * .062)), fill=(236, 196, 110, int(255 * k)), anchor="mm")
            d.text((W / 2, H * .51), E.title, font=font("body", int(W * .032)), fill=(242, 238, 228, int(225 * k)), anchor="mm")
    if sh[j]["view"] == "lebar" and sh[j].get("cast") == "s1_masuk":
        k = clamp(min(T - sh[j]["t0"] - .2, 2.4 - (T - sh[j]["t0"])) / .3)
        if k > 0: d.text((W * .5, H * .12), "21.00", font=font("title", int(W * .06)), fill=(242, 238, 228, int(200 * k)), anchor="mm")
    k = clamp((T - (E.dur - 3.6)) / .5) * clamp((E.dur - .9 - T) / .4)
    if k > 0: d.text((W / 2, H * .5), "BERSAMBUNG — BAGIAN 2", font=font("title", int(W * .05)), fill=(236, 196, 110, int(255 * k)), anchor="mm")
    return img

def _i(p, name):
    F.setup(p); SP._i(p); global NAME; NAME = name
def fb(fi):
    import gc, ctypes; b = frame(NAME, fi).tobytes(); gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0); return b
def fr(fi): return frame(NAME, fi)
if __name__ == "__main__":
    import subprocess; from multiprocessing import Pool
    ap = argparse.ArgumentParser(); ap.add_argument("ep"); ap.add_argument("--prev", action="store_true"); ap.add_argument("--at"); ap.add_argument("--out"); ap.add_argument("-j", type=int, default=3)
    ap.add_argument("--dari", type=float, default=0); ap.add_argument("--sampai", type=float, default=0); ap.add_argument("--timeline", action="store_true"); a = ap.parse_args()
    _i(a.prev, a.ep); E = get(a.ep)
    print(a.ep, "durasi", round(E.dur, 2), "shot", len(E.shots), flush=True)
    json.dump(dict(dur=E.dur, L=E.L, shots=[{k: v for k, v in s.items()} for s in E.shots], marks=E.marks), open(P / f"build/{a.ep}_timeline.json", "w"), indent=1)
    if a.timeline: sys.exit()
    if a.at:
        Ls = [float(x) for x in a.at.split(",")]
        with Pool(a.j, _i, (a.prev, a.ep)) as p: ims = p.map(fr, [int(t * 30) for t in Ls], 1)
        c = min(6, len(ims)); tw = 330; th = 587; S_ = Image.new("RGB", (c * (tw + 4), -(-len(ims) // c) * (th + 4)))
        for k, im in enumerate(ims): S_.paste(im.resize((tw, th), Image.LANCZOS), ((k % c) * (tw + 4), (k // c) * (th + 4)))
        S_.save(P / f"build/{a.ep}_sheet.jpg", quality=92); print("sheet")
    else:
        F0 = int(a.dari * 30); N = int((a.sampai or E.dur) * 30)
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{F.W}x{F.H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
        with Pool(a.j, _i, (a.prev, a.ep), maxtasksperchild=10) as p:
            for k, b in enumerate(p.imap(fb, range(F0, N), 2)):
                ff.stdin.write(b)
                if k % 90 == 0: print(k, N - F0, flush=True)
        ff.stdin.close(); ff.wait()
