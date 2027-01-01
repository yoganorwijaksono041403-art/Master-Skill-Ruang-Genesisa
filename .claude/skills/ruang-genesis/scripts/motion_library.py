"""RUANG GENESIS — Pustaka gerak manusia (motion library) berbasis klip keyframe.

Setiap gerak = rangkaian keyframe pose (waktu, pose) yang diinterpolasi dengan transisi bertahap ala manusia
(pinggul dulu, lengan menyusul, kepala terakhir, overshoot kecil), ditambah:
  - osilasi berlapis (ketukan, guncangan tawa, kibasan, kayuhan) yang hanya aktif setelah waktu tertentu,
  - lapisan 'hidup' (napas, pindah tumpuan, lirikan, kedip) dari animate._life,
  - urutan ekspresi wajah (ekspresi berubah di dalam satu gerak, dengan morph),
  - pengulangan (loop) bagian aktivitas (mengaduk, memalu, menyapu, menari …),
  - kesadaran pasangan (interaksi): prm["partner_dx"] = jarak ke pasangan dalam satuan rig (+ = kanan),
    dihitung renderer dari posisi panggung nyata sehingga tangan benar-benar bertemu.

Koordinat tangan (tampak depan, satuan rig, y ke bawah): bahu (±8,5; −24), kepala pusat (0; −38) r=13,
dada (0; −18), pinggang (0; −2), lutut y≈+17, telapak y≈+35. Pose dengan view samping/¾ ditulis menghadap
KANAN; arah lain dicerminkan otomatis (dan tangan dekat/jauh ditukar).
"""
from __future__ import annotations

import math
from dataclasses import replace

from animate import (GROUND, POSES, Pose, SIDE_POSES, _life, _plant, _steps, act_idle, act_walk, blend_stagger,
                     ease_back, ease_in_out, ease_out, mirror, rot)
from common import clamp, lerp

FIELDS_2D = {"hand_L", "hand_R", "leg_L", "leg_R"}


# ================================================================ mesin klip
def _spec_pose(spec, prev: Pose | None = None) -> Pose:
    """spec: nama pose | dict(pose=<dasar>, field=nilai, feet=(xL, xR)) -> Pose."""
    if isinstance(spec, str):
        return POSES.get(spec) or SIDE_POSES[spec]
    d = dict(spec)
    base = d.pop("pose", None)
    p = (POSES.get(base) or SIDE_POSES.get(base)) if base else (prev or POSES["berdiri"])
    feet = d.pop("feet", None)
    d.pop("ease", None)
    p = replace(p, **d)
    if feet is not None:
        p = replace(p, foot_L=(p.root_dx + feet[0], GROUND), foot_R=(p.root_dx + feet[1], GROUND))
    return p


def _add(p: Pose, field: str, v: float) -> Pose:
    if "." in field:
        name, ax = field.split(".")
        cur = getattr(p, name)
        return replace(p, **{name: (cur[0] + v, cur[1]) if ax == "x" else (cur[0], cur[1] + v)})
    return replace(p, **{field: getattr(p, field) + v})


def face(p: Pose, f: int) -> Pose:
    """Hadapkan pose (ditulis menghadap kanan) ke arah f; tangan dekat/jauh ikut bertukar."""
    if f >= 0:
        return p
    m = mirror(p)
    return replace(m, hand_L=m.hand_R, hand_R=m.hand_L, bend_L=m.bend_R, bend_R=m.bend_L,
                   prop_L=m.prop_R, prop_R=m.prop_L,
                   foot_L=(-p.foot_R[0], p.foot_R[1]) if p.foot_R else None,
                   foot_R=(-p.foot_L[0], p.foot_L[1]) if p.foot_L else None)


def clip(keys, loop=None, life=0.6, osc=(), expr=None, directional=False, plant=True, physical=False, settle=None):
    """settle: detik — gestur isyarat dilakukan sampai waktu itu, lalu osilasi berhenti & tangan kembali istirahat
    (manusia memberi isyarat beberapa kali lalu berhenti, tidak terus-menerus sepanjang adegan)."""
    """keys: [(waktu_dtk, spec), ...] urut; loop=(t0, t1) ulangi bagian itu; osc: [(field, amp, frek_hz, fase,
    mulai_dtk)]; expr: [(waktu, ekspresi)] atau string; directional: ditulis menghadap kanan (cermin bila arah -1)."""
    poses_cache = {}

    def kp(i):
        if not poses_cache:                       # semua key dihitung sekali; bila ada kaki berpijak, semua berpijak
            for j in range(len(keys)):
                poses_cache[j] = _spec_pose(keys[j][1], poses_cache.get(j - 1))
            if any(p.foot_L is not None for p in poses_cache.values()):
                for j, p in poses_cache.items():
                    if p.foot_L is None and abs(p.body_rot) < 1 and not p.seat:
                        poses_cache[j] = _plant(p)
        return poses_cache[i]

    def act(t, dur, prm):
        tt = t
        if loop and t > loop[1]:
            tt = loop[0] + (t - loop[0]) % (loop[1] - loop[0])
        i = max(j for j, (kt, _) in enumerate(keys) if kt <= tt) if tt >= keys[0][0] else 0
        if i >= len(keys) - 1:
            p = kp(len(keys) - 1)
        else:
            t0, t1 = keys[i][0], keys[i + 1][0]
            k = clamp((tt - t0) / max(1e-6, t1 - t0))
            spec = keys[i + 1][1]
            e = spec.get("ease") if isinstance(spec, dict) else None
            if e == "linear":
                from animate import blend_pose
                p = blend_pose(kp(i), kp(i + 1), k, ease=lambda x: x)
            elif e == "snap":                 # gerak cepat (pukulan, sentakan): ease-out tajam
                from animate import blend_pose
                p = blend_pose(kp(i), kp(i + 1), k, ease=lambda x: ease_back(x, 0.6))
            else:
                p = blend_stagger(kp(i), kp(i + 1), k)
        en = prm.get("energy")
        if loop and en is not None and not physical and en < 0.999 and t > loop[0]:
            # takaran gerak: bagian berulang diredam ke arah pose awal loop (gerak lebih kecil, tetap berirama)
            ref = kp(max(j for j, (kt, _) in enumerate(keys) if kt <= loop[0]))
            kk = 0.4 + 0.6 * clamp(en)
            mix = lambda a, b: a + (b - a) * kk
            p = replace(p, hand_L=(mix(ref.hand_L[0], p.hand_L[0]), mix(ref.hand_L[1], p.hand_L[1])),
                        hand_R=(mix(ref.hand_R[0], p.hand_R[0]), mix(ref.hand_R[1], p.hand_R[1])),
                        head_tilt=mix(ref.head_tilt, p.head_tilt), lean=mix(ref.lean, p.lean),
                        root_dx=mix(ref.root_dx, p.root_dx), root_dy=mix(ref.root_dy, p.root_dy))
        fade = 1.0 if settle is None else 1 - ease_in_out(clamp((t - settle) / 0.4))
        for o in osc:
            field, amp, hz, ph = o[:4]
            start = o[4] if len(o) > 4 else 0.0
            if t >= start and fade > 0:
                ramp = clamp((t - start) / 0.3) * (0.4 + 0.6 * clamp(prm.get("energy", 0.6))) * fade
                p = _add(p, field, amp * ramp * math.sin(2 * math.pi * hz * t + ph))
        if settle is not None and t > settle:          # selesai memberi isyarat -> tangan kembali istirahat
            r = ease_in_out(clamp((t - settle - 0.2) / 0.6))
            rest = POSES["berdiri"] if p.view == "front" else kp(len(keys) - 1)   # 3/4/samping: pose akhir klip
            p = replace(p, hand_L=(lerp(p.hand_L[0], rest.hand_L[0], r), lerp(p.hand_L[1], rest.hand_L[1], r)),
                        hand_R=(lerp(p.hand_R[0], rest.hand_R[0], r), lerp(p.hand_R[1], rest.hand_R[1], r)),
                        lean=p.lean * (1 - r))
        if not physical and p.view == "front" and not p.hands_local:
            # tangan terangkat di depan badan -> lengan mengarah ke kamera (bukan siku mengepak); berkacak pinggang tidak
            lift = lambda h: clamp((-8.0 - h[1]) / 8.0) if abs(h[0]) < 17 else 0.0
            p = replace(p, fore_L=max(p.fore_L, 0.8 * lift(p.hand_L)), fore_R=max(p.fore_R, 0.8 * lift(p.hand_R)))
        if isinstance(expr, str):
            p = replace(p, expression=expr)
        elif expr:
            cur = [e for e in expr if e[0] <= t]
            if cur:
                te, ex = cur[-1]
                prev_ex = cur[-2][1] if len(cur) > 1 else p.expression
                kk = clamp((t - te) / 0.35)
                p = replace(p, expression=ex, expr_from=prev_ex if kk < 1 else None, expr_k=kk)
        if prm.get("expression"):
            p = replace(p, expression=prm["expression"])
        if life and t > keys[-1][0] * 0.8:       # gerak tahan alami: geser pegangan, ganti arah pandang, condong
            sd = prm.get("seed", 0)
            r = clamp((t - keys[-1][0] * 0.8) / 0.8) * life / 0.6 * (0.3 + 0.7 * clamp(prm.get("energy", 0.6)))
            g = _steps(t, sd + 141, 1.9, trans=0.45)
            h = _steps(t, sd + 142, 2.6, trans=0.6)
            p = replace(p, head_tilt=p.head_tilt + 2.0 * h * r, lean=p.lean + 0.8 * g * r,      # tanpa geser tangan
                        look=clamp(p.look + 0.3 * g * r, -1, 1))
        if life:
            standing = plant and p.foot_L is None and not p.seat and abs(p.body_rot) < 1 and abs(p.root_dy) < 3
            le = life * (0.35 + 0.65 * clamp(prm.get("energy", 1.0)))
            p = _life(p, t, prm.get("seed", 0), le) if standing else _life_soft(p, t, prm.get("seed", 0), le)
        if directional:
            p = face(p, prm.get("direction", 1))
        return p
    act.__doc__ = "klip keyframe"
    return act


def _life_soft(p: Pose, t: float, seed: float, e: float) -> Pose:
    """Lapisan hidup tanpa memindah kaki (untuk duduk/jongkok/berbaring): napas + lirikan."""
    b = math.sin(t * 2 * math.pi / 3.6 + seed)
    look = _steps(t, seed + 21, 2.2, trans=0.15, ease=ease_out)
    return replace(p, shrug_L=p.shrug_L - 0.35 * b * e, shrug_R=p.shrug_R - 0.35 * b * e,
                   look=clamp(p.look + 0.35 * look * e, -1, 1), head_tilt=p.head_tilt + 1.5 * look * e)


def _walk_mod(**over):
    """Variasi gaya berjalan dari act_walk (kecepatan, irama, tinggi pinggul, condong, ayunan lengan)."""
    def act(t, dur, prm):
        q = dict(prm)
        for k in ("speed", "cycle"):
            if k in over:
                q.setdefault(k, over[k])
        run = over.get("run", False)
        p = act_walk(t, dur, q, run=run)
        f = prm.get("direction", 1)
        ph = (t / q.get("cycle", 1.05)) % 1.0
        if "crouch" in over:
            p = replace(p, root_dy=p.root_dy + over["crouch"], lean=p.lean + f * over.get("lean", 6))
        if "arms" in over:
            ax, ay = over["arms"]
            p = replace(p, hand_L=(f * ax, ay + p.hand_L[1] * 0.3), hand_R=(f * (ax + 3), ay - 1 + p.hand_R[1] * 0.3))
        if "swing" in over:
            s = over["swing"]
            p = replace(p, hand_L=(p.hand_L[0] * s, p.hand_L[1] - (s - 1) * 3 * abs(math.sin(math.pi * ph))),
                        hand_R=(p.hand_R[0] * s, p.hand_R[1] - (s - 1) * 3 * abs(math.cos(math.pi * ph))))
        if "limp" in over:          # pincang: satu fase turun lebih dalam & lebih lama
            dip = max(0.0, math.sin(2 * math.pi * ph)) * over["limp"]
            p = replace(p, root_dy=p.root_dy + dip, lean=p.lean + f * dip * 0.6, head_tilt=p.head_tilt + dip)
        if "stomp" in over:
            p = replace(p, lean=p.lean + f * 3, shrug_L=-0.8, shrug_R=-0.8)
        return replace(p, expression=prm.get("expression", over.get("expr", p.expression)))
    return act


# ================================================================ util interaksi
def _pdx(prm, default=40.0):
    return float(prm.get("partner_dx", default * prm.get("direction", 1)))


def _reach(d, lim=30.0):
    """Titik temu tangan (setengah jarak ke pasangan), dibatasi jangkauan lengan."""
    return clamp(abs(d) / 2, 6.0, lim)


def interaction(builder):
    """builder(m, prm) -> clip; m = jarak setengah (titik temu) dalam satuan rig, karakter menghadap pasangan."""
    cache = {}

    def act(t, dur, prm):
        d = _pdx(prm)
        f = 1 if d >= 0 else -1
        m = round(_reach(d), 1)
        key = (m, prm.get("role", "a"))
        if key not in cache:
            cache[key] = builder(m, prm)
        return cache[key](t, dur, dict(prm, direction=f))
    return act


# ================================================================ PUSTAKA
L = {}

# ---------------------------------------------------------------- 1. lokomosi & langkah
L["stroll"] = _walk_mod(speed=22.0, cycle=1.3, expr="santai")
L["jog"] = _walk_mod(run=True, speed=58.0, cycle=0.78, expr="fokus")
L["sneak"] = _walk_mod(speed=14.0, cycle=1.5, crouch=6.0, lean=9, arms=(7, -15), expr="waspada" if False else "curiga")
L["tiptoe"] = _walk_mod(speed=12.0, cycle=1.0, crouch=-1.0, lean=2, arms=(4, -20), expr="curiga")
L["limp"] = _walk_mod(speed=14.0, cycle=1.4, limp=3.5, expr="sakit_hati")
L["march"] = _walk_mod(speed=34.0, cycle=0.9, swing=1.6, expr="serius")
L["stomp"] = _walk_mod(speed=40.0, cycle=0.8, stomp=True, expr="marah")
L["walk_tired"] = _walk_mod(speed=16.0, cycle=1.5, crouch=2.0, lean=5, swing=0.5, expr="lelah")
L["walk_happy"] = _walk_mod(speed=34.0, cycle=0.85, swing=1.4, expr="bahagia")


def act_stumble(t, dur, prm):
    """Berjalan, tersandung (badan terlempar ke depan, lengan mengayun), lalu menyeimbangkan diri."""
    f = prm.get("direction", 1)
    trip = 1.1
    p = act_walk(min(t, trip), dur, dict(prm, speed=30.0))
    if t <= trip:
        return p
    u = t - trip
    k = ease_out(clamp(u / 0.3)) * (1 - ease_in_out(clamp((u - 0.5) / 0.8)))
    flail = math.sin(u * 14) * 5 * math.exp(-u * 2)
    return replace(p, lean=p.lean + f * 18 * k, root_dy=p.root_dy + 4 * k, root_dx=p.root_dx + f * 6 * ease_out(clamp(u / 0.6)),
                   hand_L=(f * (8 + flail), -26 * k + 1), hand_R=(f * (14 - flail), -30 * k + 1), expression="kaget_berat" if k > 0.3 else "terkejut")


def act_jump_forward(t, dur, prm):
    f = prm.get("direction", 1)
    cyc = 1.6
    u = t % cyc
    from animate import act_jump
    p = act_jump(u, dur, prm)
    hop = clamp((u - 0.3) / 0.7)
    return replace(p, view="three_quarter", facing=f, root_dx=f * 14 * ease_in_out(hop))


L["stumble"] = act_stumble
L["jump_forward"] = act_jump_forward

# ---------------------------------------------------------------- 2. postur & transisi tubuh
SQUAT = dict(root_dy=14, feet=(-10, 10), hand_L=(-12, 8), hand_R=(12, 8), lean=6)
L["squat"] = clip([(0, "berdiri"), (0.7, dict(SQUAT, ease="back")), (1.6, dict(SQUAT, root_dy=13))],
                  loop=(0.7, 3.0), osc=[("root_dy", 0.5, 0.4, 0, 0.8)])
L["crouch_hide"] = clip([(0, "berdiri"), (0.5, dict(root_dy=16, feet=(-7, 7), hand_L=(-4, -14), hand_R=(4, -16), lean=10,
                                                     head_tilt=8, expression="takut"))],
                        osc=[("look", 0.6, 0.6, 0, 0.6)])
L["lie_down"] = clip([(0, "berdiri"), (0.6, dict(root_dy=10, feet=(-6, 6), lean=8, hand_L=(-14, 6), hand_R=(14, 6))),
                      (1.4, dict(body_rot=-90, root_dy=0, hand_L=(-12, -2), hand_R=(12, -4), lean=0, expression="mengantuk",
                                 eye_open=0.4))])
L["get_up"] = clip([(0, dict(body_rot=-90, hand_L=(-12, -2), hand_R=(12, -4), expression="mengantuk", eye_open=0.5)),
                    (0.8, dict(body_rot=-40, root_dy=8, hand_L=(-14, 8), hand_R=(14, 6), expression="lelah")),
                    (1.5, dict(body_rot=0, root_dy=10, feet=(-6, 6), lean=8, hand_L=(-14, 6), hand_R=(14, 6))),
                    (2.2, dict(pose="berdiri", expression="tenang"))])
L["stretch"] = clip([(0, "berdiri"), (0.6, dict(hand_L=(-5, -54), hand_R=(5, -54), bend_L=1, bend_R=-1, lean=-3,
                                               head_tilt=-6, shrug_L=-2, shrug_R=-2, expression="santai")),
                     (1.6, dict(hand_L=(-14, -50), hand_R=(10, -54), lean=-8)),
                     (2.6, dict(hand_L=(-10, -54), hand_R=(14, -50), lean=8)),
                     (3.4, dict(pose="berdiri", expression="senang"))], loop=(1.0, 3.0), settle=3.4)
L["yawn"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(1, -30), bend_R=-1, head_tilt=-8, hand_L=(-14, -40), shrug_L=-2,
                                            shrug_R=-2, expression="mengantuk", mouth_open=1.0)),
                  (1.8, dict(hand_R=(1, -30), head_tilt=-8, hand_L=(-14, -40), mouth_open=0.9)),
                  (2.5, dict(pose="berdiri", expression="lelah", mouth_open=0.0))])
L["nod_off"] = clip([(0, dict(pose="berdiri", expression="mengantuk", eye_open=0.6))],
                    osc=[("head_tilt", 6, 0.25, 0, 0.2), ("eye_open", -0.3, 0.25, 0, 0.2), ("lean", 2, 0.25, 0.5, 0.2)])
L["faint"] = clip([(0, "berdiri"), (0.5, dict(head_tilt=12, eye_open=0.3, expression="lelah", hand_L=(-9, 4),
                                             hand_R=(9, 4), root_dy=3)),
                   (0.9, dict(root_dy=12, feet=(-5, 7), lean=10, head_tilt=16)),
                   (1.5, dict(body_rot=88, root_dy=0, hand_L=(-14, -18), hand_R=(14, -22), lean=0, eye_open=0.0,
                              expression="kalah", ease="snap"))], life=0)
L["kneel_pray"] = clip([(0, "berdiri"), (0.8, dict(pose="berlutut", hand_L=(4, -16), hand_R=(6, -17), head_tilt=12,
                                                  expression="tenang", view="side"))], directional=True)

# ---------------------------------------------------------------- 3. gestur tangan & lengan
L["salute"] = clip([(0, "berdiri"), (0.35, dict(hand_R=(9, -45), bend_R=-1, head_tilt=-2, expression="serius", ease="snap")),
                    (2.0, dict(hand_R=(9, -45), bend_R=-1)), (2.4, "berdiri_tegak")])
L["beckon"] = clip([(0, "berdiri"), (0.4, dict(hand_R=(14, -22), expression="senang"))],
                   osc=[("hand_R.x", -3.5, 1.8, 0, 0.4), ("hand_R.y", -1.5, 1.8, 1.0, 0.4)], settle=2.2)
L["stop_hand"] = clip([(0, "berdiri"), (0.3, dict(hand_R=(16, -30), lean=-2, expression="tegas" if False else "serius",
                                                 ease="snap"))], osc=[("hand_R.x", 0.6, 3.0, 0, 0.4)])
L["shush"] = clip([(0, "berdiri"), (0.45, dict(hand_R=(1, -31), bend_R=-1, head_tilt=4, lean=2, expression="curiga"))],
                  osc=[("head_tilt", 1.2, 0.6, 0, 0.5)])
L["scratch_head"] = clip([(0, "berdiri"), (0.45, dict(hand_R=(10, -47), bend_R=-1, head_tilt=-6, expression="bingung"))],
                         osc=[("hand_R.x", 1.2, 4.5, 0, 0.5), ("hand_R.y", 1.0, 4.5, 1.5, 0.5)])
L["check_watch"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-3, -20), bend_L=1, head_tilt=10, look=-0.4, look_y=0.8,
                                                   expression="cemas")),
                         (1.8, dict(hand_L=(-3, -20), bend_L=1, head_tilt=10, look=-0.4, look_y=0.8)),
                         (2.3, dict(pose="berdiri", look=0.4, expression="cemas"))])
L["adjust_tie"] = clip([(0, "berdiri"), (0.4, dict(hand_L=(-2.5, -22), hand_R=(2.5, -23), bend_L=1, bend_R=-1, head_tilt=-4,
                                                  expression="percaya_diri"))],
                       osc=[("hand_R.y", 1.2, 2.2, 0, 0.5), ("hand_L.y", -0.8, 2.2, 0, 0.5)])
L["tip_hat"] = clip([(0, "berdiri"), (0.5, "berdiri"),        # jeda diam dulu (lewat transisi), baru aksi
                     (0.95, dict(hand_R=(10, -51), bend_R=-1, expression="percaya_diri")),
                     (1.35, dict(hand_R=(10, -51), bend_R=-1, head_tilt=8)),
                     (1.85, dict(hand_R=(10, -51), bend_R=-1, head_tilt=0)), (2.35, "berdiri")])
L["hand_on_heart"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(-2, -19), bend_R=1, head_tilt=4, expression="tenang"))])
L["rub_chin"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(2, -26), bend_R=-1, hand_L=(4, -15), head_tilt=-4, look=0.5,
                                                look_y=-0.3, expression="berpikir"))],
                     osc=[("hand_R.x", 1.0, 1.8, 0, 0.6), ("hand_R.y", 0.6, 3.6, 0, 0.6)])
L["fist_up"] = clip([(0, "berdiri"), (0.3, dict(hand_R=(14, -22), expression="yakin", ease="snap"))],
                    osc=[("hand_R.y", -1.2, 1.5, 0, 0.4)])
L["shake_fist"] = clip([(0, "berdiri"), (0.3, dict(hand_R=(14, -36), lean=4, expression="marah"))],
                       osc=[("hand_R.y", 2.5, 4.0, 0, 0.3), ("hand_R.x", 1.0, 4.0, 1.0, 0.3), ("lean", 1.0, 4.0, 0, 0.3)], settle=2.0)
L["rub_hands"] = clip([(0, "berdiri"), (0.4, dict(hand_L=(-2.5, -15), hand_R=(2.5, -15), lean=3, expression="licik"))],
                      osc=[("hand_R.y", 1.4, 3.0, 0, 0.4), ("hand_L.y", -1.4, 3.0, 0, 0.4)])
L["cover_mouth"] = clip([(0, "berdiri"), (0.25, dict(hand_R=(0, -31), hand_L=(-3, -29), bend_R=-1, bend_L=1, lean=-3,
                                                    expression="terkejut", ease="snap"))],
                        osc=[("lean", 0.8, 0.5, 0, 0.3)])
L["hat_cover"] = clip([(0, dict(pose="berdiri", hand_R=(5, -9), hand_L=(-8, -2), bend_R=1, expression="cemas")),
                       (0.3, dict(hand_R=(3.5, -31), bend_R=1, head_tilt=5, lean=1.5, shrug_R=-1.5, expression="takut", ease="snap"))],
                      osc=[("hand_R.y", 0.5, 0.45, 0, 0.6)])
L["hat_hold"] = clip([(0, dict(pose="berdiri", hand_R=(5, -9), hand_L=(-3, -8), bend_R=1, bend_L=1, expression="cemas"))])
L["hat_lower"] = clip([(0, dict(pose="berdiri", hand_R=(3.5, -31), hand_L=(-8, -2), bend_R=1, head_tilt=5, expression="takut")),
                       (1.1, dict(hand_R=(4.5, -17), head_tilt=1, expression="cemas"))])
L["take_photo"] = clip([(0, "berdiri"), (0.35, dict(hand_R=(5, -34), hand_L=(-5, -34), bend_R=1, bend_L=-1, prop_both="press_camera", lean=2,
                                                    expression="fokus", ease="snap"))])
L["cover_ears"] = clip([(0, "berdiri"), (0.3, dict(hand_L=(-12, -38), hand_R=(12, -38), bend_L=1, bend_R=-1, head_tilt=6,
                                                  shrug_L=-1.5, shrug_R=-1.5, expression="frustrasi"))],
                       osc=[("head_tilt", 2.5, 2.0, 0, 0.4)])
L["cover_eyes"] = clip([(0, "berdiri"), (0.3, dict(hand_L=(-4, -40), hand_R=(4, -40), bend_L=1, bend_R=-1, head_tilt=6,
                                                  expression="takut"))])
L["welcome_arms"] = clip([(0, "berdiri"), (0.6, dict(hand_L=(-21, -16), hand_R=(21, -16), lean=-2, expression="senang"))],
                         osc=[("hand_R.y", -1.0, 0.7, 0, 0.7), ("hand_L.y", -1.0, 0.7, 0, 0.7)])
L["invite"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(20, -6), lean=3, head_tilt=4, expression="senang"))],
                   osc=[("hand_R.x", 1.5, 0.5, 0, 0.6)])
L["count_fingers"] = clip([(0, "berdiri"), (0.4, dict(hand_R=(13, -26), hand_L=(-3, -20), bend_L=1, expression="berpikir")),
                           (1.0, dict(hand_R=(13, -30), hand_L=(-2, -21))), (1.6, dict(hand_R=(13, -26), hand_L=(-3, -20))),
                           (2.2, dict(hand_R=(13, -30), hand_L=(-2, -21)))], loop=(0.4, 2.2), settle=2.6)
L["size_big"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-20, -18), hand_R=(20, -18), expression="terkejut"))],
                     osc=[("hand_R.x", 1.5, 0.8, 0, 0.5), ("hand_L.x", -1.5, 0.8, 0, 0.5)])
L["size_small"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-3, -18), hand_R=(3, -18), lean=4, expression="fokus"))],
                       osc=[("hand_R.x", 0.6, 1.5, 0, 0.5), ("hand_L.x", -0.6, 1.5, 0, 0.5)])
L["chop"] = clip([(0, "berdiri"), (0.3, dict(hand_R=(14, -32), expression="yakin"))],
                 loop=(0.3, 1.1), osc=[("hand_R.y", 7.0, 1.25, 0, 0.3)], settle=2.4)
L["wag_finger"] = clip([(0, "berdiri"), (0.35, dict(hand_R=(14, -32), lean=3, head_tilt=-3, expression="skeptis"))],
                       osc=[("hand_R.x", 2.2, 3.2, 0, 0.35)], settle=1.8)
L["point_self"] = clip([(0, "berdiri"), (0.4, dict(hand_R=(1, -19), bend_R=1, lean=2, expression="percaya_diri"))],
                       osc=[("hand_R.y", 0.8, 1.6, 0, 0.5)])
L["point_up"] = clip([(0, "berdiri"), (0.4, dict(hand_R=(12, -52), look_y=-0.7, head_tilt=-6, expression="ide"))],
                     osc=[("hand_R.y", -1.0, 1.0, 0, 0.5)])
L["point_down"] = clip([(0, "berdiri"), (0.4, dict(hand_R=(16, 6), lean=4, look_y=0.7, head_tilt=6, expression="serius"))],
                       osc=[("hand_R.y", 1.5, 1.2, 0, 0.5), ("head_tilt", 1.5, 0.6, 0, 0.5)])
L["shoo"] = clip([(0, "berdiri"), (0.3, dict(hand_R=(14, -14), expression="kesal"))],
                 osc=[("hand_R.x", 5.0, 2.6, 0, 0.3)], settle=1.8)
L["slow_clap"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-6, -19), hand_R=(6, -19), bend_L=1, bend_R=-1,
                                                 expression="sinis"))],
                      osc=[("hand_R.x", -3.2, 0.9, 0, 0.5), ("hand_L.x", 3.2, 0.9, 0, 0.5)], settle=3.4)
L["thumbs_up"] = clip([(0, "berdiri"), (0.35, dict(hand_R=(15, -24), head_tilt=-4, expression="senang", ease="snap"))],
                      osc=[("hand_R.y", -0.8, 1.2, 0, 0.4)])
L["arms_akimbo_lean"] = clip([(0, "berdiri"), (0.5, dict(pose="berkacak", lean=-3, head_tilt=-5, expression="percaya_diri"))],
                             osc=[("lean", 2.0, 0.4, 0, 0.6), ("head_tilt", 2.0, 0.3, 1.0, 0.6), ("look", 0.3, 0.25, 0, 0.6)])

# ---------------------------------------------------------------- 4. kepala & wajah
L["double_take"] = clip([(0, dict(pose="berdiri", look=0.6, expression="netral")),
                         (0.5, dict(look=-0.4, head_tilt=-2)), (0.8, dict(look=0.9, head_tilt=-6, lean=-3,
                                                                         expression="terkejut", ease="snap")),
                         (2.0, dict(look=0.9, head_tilt=-5, lean=-2))],
                        osc=[("head_tilt", 1.5, 0.8, 0, 2.0), ("shrug_L", -0.8, 1.6, 0, 2.0)])
L["tilt_curious"] = clip([(0, "berdiri"), (0.6, dict(head_tilt=-11, look=0.3, expression="bingung"))],
                         osc=[("head_tilt", 2.0, 0.4, 0, 0.8)])
L["look_up"] = clip([(0, "berdiri"), (0.6, dict(head_tilt=-8, look_y=-0.9, lean=-3, expression="penuh_harap"))],
                    osc=[("look", 0.4, 0.3, 0, 0.8), ("head_tilt", 1.5, 0.3, 1.0, 0.8)])
L["look_down"] = clip([(0, "berdiri"), (0.6, dict(head_tilt=12, look_y=0.9, expression="sedih"))])
L["laugh"] = clip([(0, "berdiri"), (0.3, dict(lean=-4, head_tilt=-6, hand_L=(-8, -6), hand_R=(4, -10), expression="tertawa"))],
                  osc=[("root_dy", 0.9, 5.5, 0, 0.3), ("shrug_L", -1.2, 5.5, 0, 0.3), ("shrug_R", -1.2, 5.5, 0, 0.3),
                       ("head_tilt", 1.8, 2.75, 0, 0.3), ("mouth_open", 0.4, 5.5, 0, 0.3)])
L["giggle"] = clip([(0, "berdiri"), (0.3, dict(hand_R=(1, -31), bend_R=-1, head_tilt=4, expression="senang"))],
                   osc=[("shrug_L", -0.8, 6.5, 0, 0.3), ("shrug_R", -0.8, 6.5, 0, 0.3)])
L["sneeze"] = clip([(0, "berdiri"), (0.5, dict(lean=-5, head_tilt=-10, shrug_L=-2, shrug_R=-2, expression="ide",
                                              mouth_open=0.6)),
                    (0.9, dict(lean=-6, head_tilt=-12, hand_R=(1, -31), bend_R=-1, eye_open=0.2)),
                    (1.05, dict(lean=8, head_tilt=14, hand_R=(1, -31), bend_R=-1, eye_open=0.0, ease="snap",
                                expression="kaget_berat")),
                    (1.8, dict(pose="berdiri", expression="malu"))], life=0.4)
L["cough"] = clip([(0, "berdiri"), (0.3, dict(hand_R=(0, -30), bend_R=-1, lean=3, expression="lelah"))],
                  osc=[("lean", 3.0, 2.4, 0, 0.4), ("head_tilt", 3.0, 2.4, 0, 0.4), ("shrug_L", -1.0, 2.4, 0, 0.4)])
L["sigh"] = clip([(0, "berdiri"), (0.8, dict(shrug_L=-2, shrug_R=-2, head_tilt=-4, expression="lelah")),
                  (2.0, dict(shrug_L=1.2, shrug_R=1.2, head_tilt=8, lean=2, hand_L=(-10, 1), hand_R=(10, 1))),
                  (3.0, dict(pose="berdiri", expression="kecewa"))])
L["gasp"] = clip([(0, "berdiri"), (0.2, dict(lean=-5, shrug_L=-2.5, shrug_R=-2.5, hand_L=(-10, -12), hand_R=(10, -12),
                                            expression="kaget_berat", ease="snap"))],
                 osc=[("shrug_L", -0.8, 2.0, 0, 0.4), ("shrug_R", -0.8, 2.0, 0, 0.4)])
L["glare"] = clip([(0, "berdiri"), (0.6, dict(lean=6, head_tilt=5, hand_L=(-10, -3), hand_R=(10, -3), expression="marah"))],
                  osc=[("lean", 1.6, 0.6, 0, 0.6), ("hand_R.y", -1.5, 1.2, 0, 0.6), ("hand_L.y", -1.5, 1.2, 0, 0.6)])
L["smirk"] = clip([(0, "berdiri"), (0.6, dict(pose="tangan_saku", head_tilt=-7, look=0.3, expression="licik"))],
                  osc=[("head_tilt", 2.0, 0.35, 0, 0.8), ("look", 0.3, 0.3, 1.0, 0.8)])
L["proud"] = clip([(0, "berdiri"), (0.6, dict(pose="berkacak", lean=-4, head_tilt=-8, shrug_L=0.5, shrug_R=0.5,
                                             expression="bangga"))],
                  osc=[("lean", 1.5, 0.35, 0, 0.8), ("head_tilt", 2.0, 0.35, 0.5, 0.8), ("shrug_L", -0.8, 0.35, 0, 0.8)])

# ---------------------------------------------------------------- 5. aktivitas sehari-hari
L["eat"] = clip([(0, "berdiri"), (0.4, dict(hand_L=(-4, -14), prop_L="rice_bowl", hand_R=(4, -14), prop_R="spoon",
                                           bend_L=1, head_tilt=6, look_y=0.5, expression="senang")),
                 (0.9, dict(hand_R=(2, -29), bend_R=-1, head_tilt=0, look_y=0)),
                 (1.3, dict(hand_R=(4, -15), head_tilt=6, look_y=0.5))], loop=(0.4, 1.3), osc=[("mouth_open", 0.4, 3.0, 0, 1.0)])
L["cook"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-9, -10), prop_L="frying_pan", hand_R=(6, -10), prop_R="spatula",
                                            head_tilt=8, look_y=0.6, lean=3, expression="fokus"))],
                 osc=[("hand_R.x", 2.5, 1.6, 0, 0.5), ("hand_R.y", 1.2, 3.2, 0, 0.5), ("hand_L.y", 0.8, 1.6, 1.0, 0.5)])
L["sweep"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-2, -20), hand_R=(4, -6), prop_R="broom", bend_L=1, lean=6,
                                             head_tilt=10, look_y=0.6, expression="tenang"))],
                  osc=[("hand_R.x", 5.0, 0.9, 0, 0.5), ("hand_L.x", 3.0, 0.9, 0, 0.5), ("lean", 1.5, 0.9, 0, 0.5)])
L["dig"] = clip([(0, dict(pose="berdiri", view="three_quarter", hands_local=True)),
                 (0.5, dict(hand_L=(4, -16), hand_R=(10, -4), prop_R="shovel", lean=8, root_dy=3, view="three_quarter",
                            hands_local=True, expression="determinasi")),
                 (1.0, dict(hand_L=(6, -8), hand_R=(14, 4), lean=14, root_dy=6)),
                 (1.6, dict(hand_L=(2, -22), hand_R=(8, -12), lean=2, root_dy=2))], loop=(0.5, 1.6), directional=True)
L["hammer"] = clip([(0, "berdiri"), (0.4, dict(hand_R=(12, -30), prop_R="hammer", hand_L=(-6, -8), lean=4, head_tilt=8,
                                              look_y=0.6, expression="fokus")),
                    (0.7, dict(hand_R=(10, -12), ease="snap")), (1.1, dict(hand_R=(12, -30)))], loop=(0.4, 1.1))
L["fish"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(4, -14), hand_R=(10, -20), prop_R="fishing_rod", bend_L=1,
                                            expression="tenang", look=0.4))],
                 osc=[("hand_R.y", 1.0, 0.5, 0, 0.6), ("hand_R.y", 2.5, 3.0, 0, 4.0)])
L["paint"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-12, -14), prop_L="palette", hand_R=(14, -24), prop_R="paint_brush",
                                             look=0.5, expression="fokus"))],
                  osc=[("hand_R.x", 2.0, 1.2, 0, 0.5), ("hand_R.y", 3.0, 0.8, 0.5, 0.5), ("head_tilt", 2.0, 0.4, 0, 0.5)])
L["play_guitar"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-12, -16), hand_R=(4, -10), prop_both="guitar", bend_L=1,
                                                   head_tilt=6, expression="senang"))],
                        osc=[("hand_R.y", 2.0, 4.0, 0, 0.5), ("head_tilt", 3.0, 1.0, 0, 0.5), ("root_dy", 0.4, 2.0, 0, 0.5)])
L["dribble"] = clip([(0, "berdiri"), (0.4, dict(hand_R=(10, -6), prop_R="ball", lean=4, root_dy=2, look_y=0.4,
                                               expression="fokus"))],
                    osc=[("hand_R.y", 4.0, 2.2, 0, 0.4), ("root_dy", 0.8, 2.2, 0, 0.4)])
L["umbrella"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(5, -30), prop_R="umbrella", bend_R=-1, look=0.3, expression="tenang"))],
                     osc=[("hand_R.x", 0.6, 0.5, 0, 0.6)])
L["carry_lantern"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(12, -14), prop_R="lantern", look=0.4, expression="waspada"
                                                     if False else "curiga"))],
                          osc=[("hand_R.x", 0.8, 0.8, 0, 0.6)])
L["count_money"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-4, -16), prop_L="cash", hand_R=(4, -16), bend_L=1,
                                                   head_tilt=8, look_y=0.6, expression="licik"))],
                        osc=[("hand_R.x", 1.8, 2.5, 0, 0.6), ("hand_R.y", -1.0, 2.5, 1.2, 0.6)])
L["pay_card"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(18, -14), prop_R="credit_card", lean=3, expression="senang")),
                      (1.6, dict(hand_R=(18, -14))), (2.1, "berdiri")])
L["read_map"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-7, -18), hand_R=(7, -18), prop_both="map", head_tilt=8,
                                                look_y=0.6, expression="berpikir"))],
                     osc=[("look", 0.5, 0.5, 0, 0.6), ("head_tilt", 2.0, 0.5, 0, 0.6)])
L["telescope_look"] = clip([(0, "berdiri"), (0.6, dict(hand_L=(4, -30), hand_R=(10, -33), prop_R="telescope", bend_L=1,
                                                      head_tilt=-6, look=0.6, expression="fokus"))],
                           osc=[("hand_R.x", 0.8, 0.3, 0, 0.8), ("lean", 1.0, 0.3, 0, 0.8)])
L["check_compass"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-3, -16), prop_L="compass", bend_L=1, head_tilt=10,
                                                     look_y=0.7, expression="fokus"))],
                          osc=[("look", 0.4, 0.4, 0, 0.6)])
L["selfie"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(16, -34), prop_R="smartphone_selfie", head_tilt=-8, lean=-2,
                                              expression="senang"))],
                   osc=[("head_tilt", 3.0, 0.5, 0, 0.6), ("hand_R.y", 1.0, 0.5, 1.0, 0.6)])
L["scroll_phone"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(3, -17), prop_R="phone", hand_L=(-2, -16), bend_L=1,
                                                    head_tilt=10, look_y=0.8, expression="fokus"))],
                         osc=[("hand_L.y", -1.2, 1.4, 0, 0.6)])
L["read_newspaper"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-7, -20), hand_R=(7, -20), prop_both="newspaper",
                                                      head_tilt=6, look_y=0.5, expression="serius"))],
                           osc=[("look", 0.5, 0.35, 0, 0.6)])
L["checklist"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-5, -16), prop_L="clipboard", hand_R=(3, -16), bend_L=1,
                                                 head_tilt=8, look_y=0.6, expression="fokus"))],
                      osc=[("hand_R.y", 1.2, 1.2, 0, 0.6), ("hand_R.x", 0.8, 2.4, 0, 0.6)])
L["lab_pour"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-4, -16), prop_L="test_tube", hand_R=(5, -22), prop_R="flask",
                                                head_tilt=8, look_y=0.5, expression="fokus"))],
                     osc=[("hand_R.y", 1.0, 0.6, 0, 0.6)])
L["vote"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(-5, -10), hand_R=(5, -10), prop_both="ballot_box", head_tilt=6,
                                            expression="yakin")),
                  (1.2, dict(hand_R=(5, -16))), (1.8, dict(hand_R=(5, -10)))], loop=(0.5, 1.8))
L["protest"] = clip([(0, "berdiri"), (0.4, dict(hand_L=(-4, -40), hand_R=(4, -42), prop_both="protest_sign", bend_L=1,
                                               bend_R=-1, expression="marah"))],
                    osc=[("hand_L.y", -3.0, 1.6, 0, 0.4), ("hand_R.y", -3.0, 1.6, 0, 0.4), ("mouth_open", 0.5, 1.6, 0, 0.4)])
L["hold_balloon"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(12, -20), prop_R="balloon", look_y=-0.5, expression="bahagia"))],
                         osc=[("hand_R.x", 1.0, 0.5, 0, 0.6)])
L["unlock"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(16, -14), prop_R="key", lean=4, look=0.5, expression="fokus"))],
                   osc=[("hand_R.y", 1.2, 1.5, 0, 0.6)])
L["carry_box"] = clip([(0, "berdiri"), (0.6, dict(hand_L=(-7, -12), hand_R=(7, -12), prop_both="box", lean=-3, root_dy=1,
                                                 expression="lelah"))],
                      osc=[("root_dy", 0.6, 1.0, 0, 0.6)])
L["first_aid"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(12, -2), prop_R="first_aid", lean=4, expression="cemas"))],
                     osc=[("look", 0.7, 0.5, 0, 0.6), ("hand_R.x", 1.2, 0.9, 0, 0.6), ("head_tilt", 2.0, 0.5, 0, 0.6)])
# memikul tumpukan batu di atas kepala: lutut menekuk, tubuh gemetar menahan berat
_PIKUL = dict(hand_L=(-14, -48), hand_R=(14, -48), bend_L=1, bend_R=-1, root_dy=5, feet=(-8, 8), shrug_L=-2, shrug_R=-2,
              head_tilt=0, expression="lelah")
L["pikul_beban"] = clip([(0, dict(pose="berdiri", **_PIKUL))],
                        osc=[("root_dy", 0.7, 1.1, 0, 0), ("lean", 1.6, 0.32, 0, 0), ("head_tilt", 1.5, 0.27, 0.4, 0)])
# beban terakhir jatuh: tangan turun, napas lepas, badan tegak
L["lepas_beban"] = clip([(0, dict(pose="berdiri", **_PIKUL)), (0.45, dict(root_dy=6)),
                         (1.1, dict(pose="berdiri", hand_L=(-15, -6), hand_R=(15, -6), root_dy=0, feet=(-6, 6), head_tilt=-5,
                                    expression="lega" if "lega" in POSES else "tenang")),
                         (1.9, dict(pose="berdiri", feet=(-5, 5), expression="penuh_harap"))])
# menengadahkan tangan berdoa (berdiri / duduk bersila)
_DOA = dict(hand_L=(-5, -20), hand_R=(5, -20), bend_L=-1, bend_R=1, head_tilt=3, look_y=0.6, eye_open=0.35, expression="tenang",
            fx=("arms_front",))
L["berdoa"] = clip([(0, "berdiri"), (0.55, dict(_DOA))], osc=[("root_dy", 0.35, 0.22, 0, 0.6)])
L["berdoa_duduk"] = clip([(0, dict(_DOA, pose="bersila"))], plant=False, osc=[("head_tilt", 1.2, 0.2, 0, 0)])
# berdoa dengan tangan sedikit terbuka: tetap terbaca pada pemeran berbusana gelap
_DOA_L = dict(_DOA, hand_L=(-15, -24), hand_R=(15, -24))
L["berdoa_terbuka"] = clip([(0, "berdiri"), (0.55, dict(_DOA_L))], osc=[("root_dy", 0.35, 0.22, 0, 0.6)])
L["berdoa_duduk_terbuka"] = clip([(0, dict(_DOA_L, pose="bersila"))], plant=False, osc=[("head_tilt", 1.2, 0.2, 0, 0)])
# mengepalkan tekad (kepalan terangkat, ditahan) / menunggu sambil melihat jam tangan
L["tekad"] = clip([(0, "berdiri"), (0.3, dict(hand_R=(17, -31), bend_R=-1, expression="determinasi", ease="snap"))],
                  osc=[("hand_R.y", -0.6, 0.5, 0, 0.4)])
# berlutut lesu lalu perlahan berdiri menatap ke atas
L["bangkit_pelan"] = clip([(0, dict(pose="berlutut", head_tilt=14, look_y=0.8)), (0.9, dict(pose="berlutut", head_tilt=12, look_y=0.8)),
                          (1.7, dict(pose="berdiri", head_tilt=-6, look_y=-0.7))])
L["menunggu_jam"] = clip([(0, "berdiri"), (0.5, dict(hand_L=(2, -17), bend_L=-1, head_tilt=8, look_y=0.8, fx=("arms_front",),
                                                    expression="kecewa"))], osc=[("head_tilt", 1.0, 0.3, 0, 0.6)])
L["wipe_sweat"] = clip([(0, "berdiri"), (0.5, dict(hand_R=(6, -45), bend_R=-1, head_tilt=-4, expression="lelah")),
                        (1.1, dict(hand_R=(-6, -45))), (1.5, "berdiri")])

# ---------------------------------------------------------------- 6. gerak kompleks & olahraga
L["dance"] = clip([(0, dict(pose="berdiri", expression="bahagia", hand_L=(-14, -20), hand_R=(10, -6))),
                   (0.5, dict(hand_L=(-10, -6), hand_R=(14, -20), root_dx=4, lean=-4)),
                   (1.0, dict(hand_L=(-14, -20), hand_R=(10, -6), root_dx=0, lean=4))], loop=(0.0, 1.0),
                  osc=[("root_dy", 1.5, 2.0, 0, 0), ("head_tilt", 4.0, 1.0, 0, 0)], plant=False)
L["groove"] = clip([(0, dict(pose="berdiri", expression="santai", hand_L=(-9, -10), hand_R=(9, -10)))],
                   osc=[("root_dy", 1.2, 2.2, 0, 0), ("lean", 3.0, 1.1, 0, 0), ("hand_L.y", -2.0, 2.2, 0, 0),
                        ("hand_R.y", -2.0, 2.2, 3.14, 0), ("head_tilt", 3.0, 2.2, 0, 0)])
L["kick"] = clip([(0, dict(pose="berdiri", view="side", hands_local=True, hand_L=(-4, -20), hand_R=(6, -22), bend_L=1,
                           bend_R=1, expression="determinasi")),
                  (0.35, dict(leg_R=(-25, 40), lean=-4, root_dy=1)),
                  (0.55, dict(leg_R=(75, -5), lean=-14, ease="snap", fx=("motion_lines",))),
                  (0.95, dict(leg_R=(4, 0), lean=0, fx=()))], loop=(0.0, 1.4), directional=True, life=0.3, physical=True)
L["catch"] = clip([(0, "berdiri"), (0.4, dict(hand_L=(-6, -30), hand_R=(6, -30), bend_L=1, bend_R=-1, look_y=-0.6,
                                             expression="fokus")),
                   (0.9, dict(hand_L=(-4, -18), hand_R=(4, -18), prop_both="ball", lean=-4, root_dy=2,
                              expression="senang", ease="snap")),
                   (1.6, dict(hand_L=(-4, -18), hand_R=(4, -18), prop_both="ball", lean=0, root_dy=0))])
L["peek"] = clip([(0, dict(pose="berdiri", root_dy=8, feet=(-6, 6), lean=6, hand_L=(-4, -14), hand_R=(4, -16),
                           expression="curiga")),
                  (0.6, dict(root_dx=7, lean=-8, look=0.8)), (1.5, dict(root_dx=7, lean=-8, look=0.8)),
                  (2.0, dict(root_dx=0, lean=6, look=0))], loop=(0.0, 2.6), life=0.3)
L["lift_heavy"] = clip([(0, dict(pose="berdiri", expression="determinasi")),
                        (0.6, dict(root_dy=14, feet=(-7, 7), lean=10, hand_L=(-8, 10), hand_R=(8, 10), prop_both="box")),
                        (1.6, dict(root_dy=1, feet=(-7, 7), lean=-2, hand_L=(-7, -12), hand_R=(7, -12), prop_both="box",
                                   expression="frustrasi")),
                        (2.2, dict(root_dy=0, lean=-3, hand_L=(-7, -12), hand_R=(7, -12), prop_both="box",
                                   expression="lelah"))], osc=[("shrug_L", -0.6, 6.0, 0, 0.8)])
L["side_bend"] = clip([(0, dict(pose="berdiri", hand_L=(-5, -54), hand_R=(5, -54), bend_L=1, bend_R=-1, expression="fokus")),
                       (1.0, dict(lean=-14)), (2.0, dict(lean=14)), (3.0, dict(lean=0))], loop=(0.0, 3.0))
L["jumping_jacks"] = clip([(0, dict(pose="berdiri", expression="determinasi")),
                           (0.3, dict(hand_L=(-14, -48), hand_R=(14, -48), leg_L=(-16, 0), leg_R=(16, 0), root_dy=-3)),
                           (0.6, dict(pose="berdiri", root_dy=0))], loop=(0.0, 0.6), plant=False, life=0.3, physical=True)
L["spin"] = None                                                          # diisi di bawah (berganti sudut pandang)
L["martial_stance"] = clip([(0, "berdiri"), (0.5, dict(view="three_quarter", hands_local=True, hand_L=(10, -24),
                                                      hand_R=(4, -14), bend_L=1, bend_R=1, root_dy=6, feet=(-9, 9),
                                                      lean=4, expression="fokus"))],
                           osc=[("root_dy", 0.6, 0.7, 0, 0.6)], directional=True)
L["strike_combo"] = clip([(0, dict(view="three_quarter", hands_local=True, hand_L=(10, -24), hand_R=(4, -14), bend_L=1,
                                   bend_R=1, root_dy=5, feet=(-9, 9), lean=4, expression="marah")),
                          (0.25, dict(hand_R=(26, -24), lean=10, ease="snap", fx=("motion_lines",))),
                          (0.45, dict(hand_R=(4, -14), lean=4, fx=())),
                          (0.7, dict(hand_L=(26, -26), lean=10, ease="snap", fx=("motion_lines",))),
                          (0.9, dict(hand_L=(10, -24), lean=4, fx=()))], loop=(0.0, 1.2), directional=True, life=0.3, physical=True)
L["exhausted"] = clip([(0, "berdiri"), (0.6, dict(root_dy=6, feet=(-6, 6), lean=14, hand_L=(-6, 8), hand_R=(6, 8),
                                                 head_tilt=10, expression="lelah"))],
                      osc=[("shrug_L", -1.4, 1.4, 0, 0.6), ("shrug_R", -1.4, 1.4, 0, 0.6), ("root_dy", 0.6, 1.4, 0, 0.6)])


def act_spin(t, dur, prm):
    """Berputar penuh: depan -> 3/4 -> samping -> belakang -> samping -> 3/4 -> depan (berulang)."""
    seq = [("front", 1), ("three_quarter", 1), ("side", 1), ("back", 1), ("side", -1), ("three_quarter", -1)]
    u = (t * 2.2) % len(seq)
    v, f = seq[int(u)]
    p = replace(POSES["berdiri"], view=v, facing=f, hand_L=(-14, -10), hand_R=(14, -10), coat_flare=3,
                coat_wind=-3 * f, expression=prm.get("expression", "bahagia"))
    sw = math.sin(t * math.pi * 2.2)
    return replace(p, root_dy=-1.0 * abs(sw), hand_L=(-14 - 3 * sw, -10 - 3 * abs(sw)), hand_R=(14 + 3 * sw, -10 - 3 * abs(sw)))


L["spin"] = act_spin

# ---------------------------------------------------------------- 7. interaksi dua karakter (sadar pasangan)
# m = titik temu (setengah jarak ke pasangan). Ditulis menghadap kanan, cermin otomatis.
TQ = dict(view="three_quarter", hands_local=True)
L["handshake"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), bend_R=-1, expression="senang")),
     (0.6, dict(TQ, hand_R=(m, -7), hand_L=(-2, 0.5), lean=-2)),
     (2.6, dict(TQ, hand_R=(m, -7), hand_L=(-2, 0.5), lean=-2)),
     (3.1, dict(TQ, hand_R=(2, 0.5), lean=0))], osc=[("hand_R.y", 1.1, 2.2, 0, 0.7)], directional=True, settle=1.9))
def _hug(m, prm):
    ap = max(0.0, m - 11.0)                 # melangkah mendekat sampai kepala hampir bersentuhan
    return clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), bend_R=-1, expression="bahagia")),
     (0.5, dict(TQ, hand_L=(4, -14), hand_R=(8, -16), root_dx=ap * 0.6, lean=3)),
     (1.0, dict(TQ, hand_R=(ap + 16, -21), hand_L=(ap + 9, -19), bend_L=-1, bend_R=-1, root_dx=ap, lean=6, head_tilt=6)),
     (3.2, dict(TQ, hand_R=(ap + 16, -21), hand_L=(ap + 9, -19), bend_L=-1, bend_R=-1, root_dx=ap, lean=6, head_tilt=6))],
    osc=[("lean", 2.0, 0.5, 0, 0.8), ("head_tilt", 2.5, 0.5, 0.6, 0.8), ("hand_R.y", 1.5, 1.0, 0, 1.0),
         ("root_dx", 1.2, 0.5, 0, 0.8)], directional=True, life=0.3, plant=False)


L["hug"] = interaction(_hug)
L["high_five"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), bend_R=-1, expression="senang")),
     (0.5, dict(TQ, hand_R=(m - 6, -44), lean=-2, root_dy=1)),
     (0.75, dict(TQ, hand_R=(m, -40), lean=4, ease="snap", fx=("motion_lines",), expression="bahagia")),
     (1.3, dict(TQ, hand_R=(m - 8, -30), lean=0, fx=())), (1.9, dict(TQ, hand_R=(2, 0.5)))],
    directional=True))
L["give_item"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(6, -10), bend_R=-1, prop_R=prm.get("item", "envelope"), expression="tenang")),
     (0.8, dict(TQ, hand_R=(m - 1, -14), lean=-3)), (1.6, dict(TQ, hand_R=(m - 1, -14), lean=-3)),
     (1.7, dict(TQ, hand_R=(m - 1, -14), prop_R=None, lean=-3)), (2.4, dict(TQ, hand_R=(2, 0.5), lean=0, expression="senang"))],
    directional=True))
L["receive_item"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), bend_R=-1, expression="penuh_harap")),
     (0.9, dict(TQ, hand_R=(m - 1, -13), lean=-3)), (1.65, dict(TQ, hand_R=(m - 1, -13), lean=-3)),
     (1.75, dict(TQ, hand_R=(m - 1, -13), prop_R=prm.get("item", "envelope"))),
     (2.5, dict(TQ, hand_R=(6, -12), prop_R=prm.get("item", "envelope"), lean=0, head_tilt=8, look_y=0.6,
                expression="senang"))], directional=True))
L["pat_shoulder"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), bend_R=-1, expression="tenang")),
     (0.6, dict(TQ, hand_R=(min(2 * m - 9.5, 34), -19), lean=-4, head_tilt=4))],
    osc=[("hand_R.y", 1.4, 2.2, 0, 0.8)], directional=True))
L["comfort"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), bend_R=-1, expression="sedih")),
     (0.8, dict(TQ, hand_R=(min(2 * m - 9.5, 34), -19), lean=-4, head_tilt=10, look_y=0.4))],
    osc=[("hand_R.x", 0.8, 0.6, 0, 1.0), ("head_tilt", 1.5, 0.5, 0, 1.0)], directional=True))
L["whisper"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), bend_R=-1, expression="curiga")),
     (0.6, dict(TQ, hand_R=(9, -31), bend_R=-1, lean=-min(14, m * 0.6), head_tilt=6, look=0.6))],
    osc=[("mouth_open", 0.35, 4.0, 0, 0.8), ("head_tilt", 1.5, 0.8, 0, 0.8), ("hand_R.y", 0.8, 1.6, 0, 0.8),
         ("look", 0.3, 0.4, 0, 0.8)], directional=True))
L["listen_whisper"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), bend_R=-1, expression="netral")),
     (0.7, dict(TQ, lean=-4, head_tilt=-6, look=0.4, expression="terkejut"))],
    osc=[("head_tilt", 1.5, 0.7, 0, 1.0)], directional=True))
L["argue"] = interaction(lambda m, prm: clip(          # menunjuk -> tahan -> turun -> jeda -> menunjuk lagi
    [(0, dict(TQ, pose="berdiri", hand_L=(-1, 1), hand_R=(1, 1), expression="kesal")),
     (0.5, dict(TQ, hand_R=(min(m, 22), -16), fore_R=0.8, lean=5, expression="marah")),
     (1.7, dict(TQ, hand_R=(min(m, 22), -15), fore_R=0.8, lean=5)),
     (2.2, dict(TQ, hand_R=(3, -2), fore_R=0.0, lean=1)),
     (3.2, dict(TQ, hand_R=(3, -1), fore_R=0.0, lean=1)),
     (3.7, dict(TQ, hand_R=(min(m, 22), -16), fore_R=0.8, lean=5))], loop=(0.5, 3.7),
    osc=[("mouth_open", 0.4, 3.0, 0, 0.3)], directional=True))

L["push"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), expression="marah")),
     (0.4, dict(TQ, hand_L=(4, -20), hand_R=(6, -20), lean=-3)),
     (0.6, dict(TQ, hand_L=(m * 1.4, -20), hand_R=(m * 1.4 + 2, -20), lean=12, ease="snap", fx=("motion_lines",))),
     (1.2, dict(TQ, hand_L=(-2, 0.5), hand_R=(2, 0.5), lean=0, fx=()))], directional=True, physical=True))
L["pushed"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), expression="netral")),
     (0.6, dict(TQ, root_dx=0)),
     (0.85, dict(TQ, root_dx=-7, lean=-12, hand_L=(-10, -20), hand_R=(-4, -24), expression="terkejut", ease="snap")),
     (1.6, dict(TQ, root_dx=-7, lean=0, hand_L=(-2, 0.5), hand_R=(2, 0.5), expression="kesal")),
     (2.2, dict(TQ, root_dx=0))], directional=True, plant=False, physical=True))
L["punch_at"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(8, -24), hand_R=(4, -20), bend_L=1, bend_R=1, root_dy=3, feet=(-8, 8),
              expression="marah")),
     (0.3, dict(TQ, hand_R=(min(2 * m - 12, 28), -30), lean=10, ease="snap", fx=("motion_lines",))),
     (0.6, dict(TQ, hand_R=(4, -20), lean=3, fx=()))], loop=(0.0, 1.2), directional=True, life=0.3, physical=True))
L["bow_to"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-1, 1), hand_R=(1, 1), expression="tenang")),
     (0.7, dict(TQ, lean=18, head_tilt=16, look_y=0.8)), (1.6, dict(TQ, lean=18, head_tilt=16)),
     (2.3, dict(TQ, lean=0, head_tilt=0, look_y=0))], directional=True))
L["point_at"] = interaction(lambda m, prm: clip(
    [(0, dict(TQ, pose="berdiri", hand_L=(-2, 0.5), hand_R=(2, 0.5), expression="serius")),
     (0.4, dict(TQ, hand_R=(min(m, 26), -30), lean=4, ease="snap"))], osc=[("hand_R.x", 1.2, 1.5, 0, 0.6)],
    directional=True))
L["talk_to"] = interaction(lambda m, prm: clip(        # santai menghadap lawan bicara; gestur datang dari ucapan
    [(0, dict(TQ, pose="berdiri", hand_L=(-1, 1), hand_R=(1, 1), expression="yakin"))], directional=True))

L["listen_to"] = interaction(lambda m, prm: clip(      # diam mendengarkan; angguk hanya di akhir kalimat (renderer)
    [(0, dict(TQ, pose="berdiri", hand_L=(-1, 1), hand_R=(1, 1), expression="netral", look=0.4))], directional=True))

# ================================================================ alias Bahasa Indonesia
# ---------------------------------------------------------------- 8. gerak bertujuan (lengan IK 3D, satu maksud satu gerak)
_REHAT3 = (10.2, -0.6, 2.2)


def _mj(u):
    u = clamp(u)
    return u * u * u * (u * (6 * u - 15) + 10)


def _lintas(t, keys):
    """keys: [(waktu, nilai|tuple), ...] -> nilai minimum-jerk di antara dua kunci."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            k = _mj((t - a) / max(1e-6, b - a))
            return tuple(lerp(i, j, k) for i, j in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, k)
    return keys[-1][1]


def _badan3(prm, view="three_quarter", **o):
    f = prm.get("direction", 1)
    d = dict(view=view, facing=f, hands_local=True, arm3_L=_REHAT3, arm3_R=_REHAT3, pole_L=6.0, pole_R=6.0,
             foot_L=(-4.6, GROUND), foot_R=(4.6, GROUND), root_dy=.4)
    d.update(o)
    return replace(POSES["berdiri"], **d)


def _doa(dasar=None):
    """Berdoa (Islam): kedua telapak menengadah berdampingan di depan dada, siku dekat badan, kepala tertunduk,
    lalu diam. Tidak ada ayunan, tidak dicampur gestur lain; hanya napas."""
    def act(t, dur, prm):
        k = _mj(t / 1.5)
        a = _lintas(t, [(0, _REHAT3), (1.5, (5.0, -20.0, 14.0))])
        nafas = .22 * math.sin(2 * math.pi * t / 4.6)
        a = (a[0], a[1] - nafas * k, a[2])
        o = dict(arm3_L=a, arm3_R=a, pole_L=4.0, pole_R=4.0, head_pitch=9.0 * k, look_y=.55 * k, eye_open=1 - .62 * k,
                 expression="tenang")
        if dasar:
            b = POSES[dasar]
            return _badan3(prm, "front", **o, leg_L=b.leg_L, leg_R=b.leg_R, foot_L=None, foot_R=None, root_dy=b.root_dy)
        return _badan3(prm, prm.get("view", "front"), **o)
    return act


L["doa_berdiri"] = _doa()
L["doa_duduk"] = _doa("bersila")
# nama lama tetap dikenal, tetapi memakai pose yang benar
for _n in ("berdoa", "berdoa_terbuka"):
    L[_n] = L["doa_berdiri"]
for _n in ("berdoa_duduk", "berdoa_duduk_terbuka", "kneel_pray"):
    L[_n] = L["doa_duduk"]


def _tangan_terbuka(t, dur, prm):
    """Menyambut: dada terbuka, kedua lengan turun sedikit terbuka, telapak ke depan (bukan melintang seperti orang-orangan sawah)."""
    k = _mj(t / 1.6)
    a = _lintas(t, [(0, _REHAT3), (1.6, (19.5, -7.5, 9.0))])
    return _badan3(prm, "front", arm3_L=a, arm3_R=a, pole_L=10.0, pole_R=10.0, head_pitch=-5 * k, dada=.5 * k, expression="penuh_harap")


def _melihat_foto(duduk=False):
    def act(t, dur, prm):
        k = _mj(t / 1.1)
        a = _lintas(t, [(0, (7, -6, 9)), (1.1, (5.2, -13.0, 14.0))])
        o = dict(arm3_L=a, arm3_R=a, head_pitch=13 * k, look_y=.75 * k, prop_both=prm.get("item", "photo"), expression="rindu")
        if duduk:
            b = POSES["bersila"]
            return _badan3(prm, "front", **o, leg_L=b.leg_L, leg_R=b.leg_R, foot_L=None, foot_R=None, root_dy=b.root_dy)
        return _badan3(prm, "front", **o)
    return act


def _lutut(p, k, f, depan=11.0, belakang=-13.0):
    """k = 0 berdiri .. 1 bertumpu satu lutut (tampak samping); telapak depan tetap, lutut belakang menyentuh tanah."""
    return replace(p, root_dy=.4 + 15.2 * k, foot_L=(f * lerp(3.0, depan, k), GROUND), foot_R=(f * lerp(-3.0, belakang, k), GROUND - 1.2 * k))


def _berlutut_bunga(t, dur, prm):
    """Melayat: turun satu lutut perlahan, meletakkan bunga di tanah, lalu tangan kembali ke lutut dan kepala tertunduk."""
    f = prm.get("direction", 1)
    k = _mj(t / 1.4)
    dekat = _lintas(t, [(0, (6, -9, 13)), (1.4, (5, -4, 17)), (2.3, (4, 13, 27)), (2.7, (4, 13, 27)), (3.6, (5, -3, 13))])
    p = _badan3(prm, "side", arm3_L=(8, -1, 6), arm3_R=(8, -1, 6), head_pitch=14 * k, look_y=.7 * k,
                lean=-f * _lintas(t, [(0, 0.0), (1.4, 5.0), (2.3, 34.0), (2.7, 34.0), (3.6, 9.0)]), expression="sedih")
    p = _lutut(p, k, f)
    s = "R" if f > 0 else "L"
    return replace(p, **{f"arm3_{s}": dekat, f"prop_{s}": "flower" if t < 2.5 else None})


def _bangkit(t, dur, prm):
    """Bangkit setelah jatuh: berlutut dengan satu tangan di tanah, menarik napas, tangan pindah ke lutut depan, lalu berdiri tegak."""
    f = prm.get("direction", 1)
    k = _lintas(t, [(0, 1.0), (.9, 1.0), (2.1, 0.0)])
    lean = -f * _lintas(t, [(0, 24.0), (.5, 23.0), (1.2, 13.0), (2.2, 0.0)])
    dekat = _lintas(t, [(0, (3, 13, 19)), (.55, (3, 12, 18)), (1.15, (4, -4, 15)), (2.2, _REHAT3)])
    jauh = _lintas(t, [(0, (7, 0, 9)), (1.15, (6, -3, 13)), (2.2, _REHAT3)])
    p = _badan3(prm, "side", lean=lean, head_pitch=_lintas(t, [(0, 17.0), (.7, 12.0), (1.5, -3.0), (2.4, 0.0)]), expression="determinasi")
    p = _lutut(p, k, f)
    return replace(p, arm3_L=jauh if f > 0 else dekat, arm3_R=dekat if f > 0 else jauh)


def _jatuh_berlutut(t, dur, prm):
    """Terhantam: tersentak, lutut menyerah, satu tangan menahan tanah; tidak ambruk seperti papan."""
    f = prm.get("direction", 1)
    k = _lintas(t, [(0, 0.0), (.25, .08), (.95, 1.0)])
    lean = -f * _lintas(t, [(0, 0.0), (.25, -7.0), (1.05, 23.0), (1.5, 20.0)])
    dekat = _lintas(t, [(0, _REHAT3), (.25, (12, -14, 8)), (1.0, (3, 13, 19))])
    p = _badan3(prm, "side", lean=lean, head_pitch=_lintas(t, [(0, 0.0), (.25, -7.0), (1.1, 15.0)]), expression="kaget_berat" if t < .9 else "lelah")
    p = _lutut(p, k, f)
    return replace(p, **{"arm3_R" if f > 0 else "arm3_L": dekat, "arm3_L" if f > 0 else "arm3_R": _lintas(t, [(0, _REHAT3), (1.0, (7, 0, 9))])})


def _tahan_badai(t, dur, prm):
    """Melawan angin: badan condong ke arah angin, satu lengan melindungi wajah, kaki terbuka menahan."""
    f = prm.get("direction", 1)
    k = _mj(t / .7)
    g = math.sin(2.1 * t) * .6 + math.sin(3.7 * t + 1) * .4
    p = _badan3(prm, "three_quarter", lean=-f * (10 + 1.8 * g) * k, foot_L=(-9.0, GROUND), foot_R=(9.0, GROUND), root_dy=2.2,
                head_pitch=8 * k, coat_wind=-f * (5 + 2 * g), hair_sway=-f * .9, expression="determinasi")
    a = _lintas(t, [(0, _REHAT3), (.7, (4.5, -24.5 + .5 * g, 15.0))])
    return replace(p, **{"arm3_R" if f > 0 else "arm3_L": a, "pole_R" if f > 0 else "pole_L": 30.0})


def _tancap_bendera(t, dur, prm):
    """Tiba di puncak: bendera diangkat, ditancapkan sekali dengan mantap, lalu berdiri memegang tiangnya."""
    f = prm.get("direction", 1)
    y = _lintas(t, [(0, -20.0), (.5, -29.0), (.85, -14.0), (1.4, -14.0)])
    tekuk = _lintas(t, [(0, .6), (.5, .4), (.9, 4.0), (1.7, .4)])
    a = (9.0, y, 13.0)
    i = int(t * 12) % 12
    p = _badan3(prm, "three_quarter", lean=-f * _lintas(t, [(0, 0.0), (.5, -3.0), (.9, 6.0), (1.8, 0.0)]), root_dy=tekuk, foot_L=(-6.5, GROUND),
                foot_R=(6.5, GROUND), head_pitch=_lintas(t, [(0, -4.0), (.9, 6.0), (1.9, -5.0)]), dada=_lintas(t, [(1.2, 0.0), (2.2, .8)]), expression="bangga")
    s = "R" if f > 0 else "L"
    return replace(p, **{f"arm3_{s}": a, f"prop_{s}": f"bendera_puncak:{i}", f"pole_{s}": 14.0})


def _cek_kompas3(t, dur, prm):
    """Mencari arah: kompas di telapak setinggi dada, mata turun ke jarum, lalu pandangan terangkat ke arah tujuan."""
    f = prm.get("direction", 1)
    a = _lintas(t, [(0, _REHAT3), (.8, (3.5, -13.0, 14.0))])
    lihat = _lintas(t, [(.5, 0.0), (1.0, 1.0), (1.9, 1.0), (2.4, 0.0)])
    s = "R" if f > 0 else "L"
    return replace(_badan3(prm, "three_quarter", head_pitch=12 * lihat, look_y=.8 * lihat, look=f * .5 * (1 - lihat), expression="fokus"),
                   **{f"arm3_{s}": a, f"prop_{s}": "compass"})


def _lihat_jam3(t, dur, prm):
    """Melihat jam: pergelangan diangkat melintang setinggi dada, mata turun ke jam, lalu pandangan kembali ke depan."""
    f = prm.get("direction", 1)
    a = _lintas(t, [(0, _REHAT3), (.6, (2.0, -14.5, 12.0)), (2.1, (2.0, -14.5, 12.0)), (2.9, _REHAT3)])
    v = _lintas(t, [(.25, 0.0), (.65, 1.0), (2.0, 1.0), (2.5, 0.0)])
    p = _badan3(prm, "three_quarter", head_pitch=13 * v, look_y=.85 * v, look=-f * .2 * v, expression="cemas")
    return replace(p, **{"arm3_L" if f > 0 else "arm3_R": a})


# ---- gerak harian dengan lengan 3D: siku selalu turun wajar, tangan dan benda terlihat di depan badan/wajah
def _satu_tangan(p, a, prop=None, pole=None):
    """tangan kanan (kiri layar bila menghadap kiri dalam tampak samping) memegang benda; tangan lain santai"""
    s = "L" if p.facing < 0 and p.view != "front" else "R"
    return replace(p, **{f"arm3_{s}": a, f"prop_{s}": prop, **({f"pole_{s}": pole} if pole is not None else {})})


def _minum3(t, dur, prm):
    """Minum: cangkir dari depan dada naik ke mulut, satu teguk, lalu turun dan ditahan."""
    c, m = (6.5, -15.0, 13.0), (4.6, -26.5, 15.0)
    u = t % 5.2
    a = _lintas(u, [(0, c), (.5, c), (1.25, m), (2.2, m), (3.0, c)])
    k = _lintas(u, [(.7, 0.0), (1.3, 1.0), (2.1, 1.0), (2.8, 0.0)])
    p = _badan3(prm, prm.get("view", "front"), head_pitch=-5 * k, eye_open=1 - .45 * k, expression=prm.get("expression", "tenang"))
    return _satu_tangan(p, a, prm.get("item", "coffee"), 12.0)


def _payung3(t, dur, prm):
    """Berpayung: gagang digenggam di depan bahu, tiangnya di samping kepala, badan nyaris diam."""
    a = _lintas(t, [(0, (12.0, -10.0, 11.0)), (.7, (15.0, -17.0 + .2 * math.sin(1.4 * t), 11.0))])
    return replace(_badan3(prm, "front", expression="tenang"), arm3_R=a, prop_R="umbrella", pole_R=14.0)


def _telepon3(t, dur, prm):
    """Menelepon: ponsel menempel di sisi telinga, siku turun, kepala sedikit miring ke ponsel."""
    k = _mj(t / .8)
    a = _lintas(t, [(0, _REHAT3), (.45, (15.0, -20.0, 11.0)), (.8, (13.6, -31.0, 9.0))])
    p = _badan3(prm, prm.get("view", "front"), head_tilt=3.0 * k, expression=prm.get("expression", "serius"))
    return _satu_tangan(p, a, "phone", -26.0)


def _tutup_mulut3(t, dur, prm):
    """Menutup mulut: satu telapak di depan mulut, bahu menguncup, tangan lain diam di sisi badan."""
    k = _mj(t / .55)
    a = _lintas(t, [(0, _REHAT3), (.55, (2.2, -28.0, 16.0))])
    p = _badan3(prm, prm.get("view", "front"), head_pitch=6 * k, shrug_L=-1.2 * k, shrug_R=-1.2 * k, expression="terkejut")
    return _satu_tangan(p, a, None, 14.0)


def _lambai3(t, dur, prm):
    """Melambai: lengan terangkat di samping kepala, telapak berayun dari siku, pelan."""
    k = _mj((t - .1) / .7)
    y = math.sin(2 * math.pi * 1.25 * max(0, t - .55)) * _mj((t - .5) / .4) * (1 - _mj((t - 3.2) / .8))
    a = tuple(lerp(i, j, k) for i, j in zip(_REHAT3, (22.5 + 3.2 * y, -37.5 - .5 * abs(y), 8.0)))
    p = _badan3(prm, prm.get("view", "front"), head_tilt=2.0 * k, expression=prm.get("expression", "senang"))
    return _satu_tangan(p, a, None, 16.0)


def _tangan_dada3(t, dur, prm):
    """Tangan di dada: telapak ditaruh di dada kiri, napas terlihat, kepala sedikit tunduk."""
    k = _mj(t / 1.0)
    a = _lintas(t, [(0, _REHAT3), (1.0, (-1.5, -16.5 - .25 * math.sin(1.4 * t), 12.0))])
    p = _badan3(prm, prm.get("view", "front"), head_pitch=6 * k, eye_open=1 - .3 * k, expression=prm.get("expression", "tenang"))
    return _satu_tangan(p, a, None, 12.0)


def _tepuk3(t, dur, prm):
    """Bertepuk tangan: kedua telapak bertemu di depan dada."""
    k = _mj(t / .5)
    x = 2.6 + 3.4 * abs(math.sin(math.pi * 1.9 * t))
    a = tuple(lerp(i, j, k) for i, j in zip(_REHAT3, (x, -18.0, 14.0)))
    return _badan3(prm, prm.get("view", "front"), arm3_L=a, arm3_R=a, pole_L=12.0, pole_R=12.0, expression=prm.get("expression", "senang"))


def _bersorak3(t, dur, prm):
    """Bersorak: menekuk sebentar, kedua kepalan terangkat lebar di samping kepala, lalu memantul ringan."""
    k = _lintas(t, [(0, 0.0), (.25, -.12), (.75, 1.0)])
    b = abs(math.sin(math.pi * 1.35 * max(0, t - .7))) * _mj((t - .6) / .4)
    tekuk = _lintas(t, [(0, .4), (.28, 3.4), (.75, .2)]) + 1.5 * (1 - b) * _mj((t - .6) / .4)
    a = (lerp(10.2, 21.5, k), lerp(-.6, -42.0, k) - 2.4 * b, lerp(2.2, 7.0, k))
    return _badan3(prm, prm.get("view", "front"), arm3_L=a, arm3_R=a, pole_L=18.0, pole_R=18.0, root_dy=tekuk, head_pitch=-6 * max(0, k),
                   foot_L=(-6.0, GROUND), foot_R=(6.0, GROUND), dada=.6 * max(0, k), expression=prm.get("expression", "bahagia"))


def _regang3(t, dur, prm):
    """Meregang: kedua lengan naik melebar, dada terbuka, ditahan, lalu turun lega."""
    k = _lintas(t, [(0, 0.0), (1.3, 1.0), (2.4, 1.0), (3.6, 0.0)])
    a = (lerp(10.2, 18.0, k) + 5.0 * math.sin(math.pi * k), lerp(-.6, -46.0, k), lerp(2.2, 5.0, k))
    return _badan3(prm, prm.get("view", "front"), arm3_L=a, arm3_R=a, pole_L=16.0, pole_R=16.0, root_dy=.4 - .4 * k, head_pitch=-7 * k, dada=.9 * k,
                   eye_open=1 - .6 * k, expression=prm.get("expression", "tenang"))


def _tunjuk3(t, dur, prm):
    """Menunjuk seseorang: lengan terulur lurus ke arahnya setinggi bahu, badan ikut condong sedikit."""
    f = prm.get("direction", 1)
    k = _mj(t / .55)
    a = _lintas(t, [(0, _REHAT3), (.3, (11, -14, 9)), (.6, (26.0, -22.5, 9.0))])
    p = _badan3(prm, "three_quarter", lean=-f * 4 * k, look=f * .6 * k, expression=prm.get("expression", "marah"))
    return replace(p, **{"arm3_R" if f > 0 else "arm3_L": a, "pole_R" if f > 0 else "pole_L": 10.0})


def _bahu3(t, dur, prm):
    """Mengangkat bahu: bahu naik, kedua telapak terbuka di sisi badan, ditahan sebentar, turun."""
    k = _lintas(t, [(0, 0.0), (.45, 1.0), (1.5, 1.0), (2.2, 0.0)])
    a = tuple(lerp(i, j, k) for i, j in zip(_REHAT3, (18.0, -11.0, 13.0)))
    return _badan3(prm, prm.get("view", "front"), arm3_L=a, arm3_R=a, pole_L=4.0, pole_R=4.0, shrug_L=-1.5 * k, shrug_R=-1.5 * k, head_tilt=4.5 * k,
                   expression=prm.get("expression", "bingung"))


def _pancing3(t, dur, prm):
    """Memancing dengan sabar: joran dipegang dua tangan condong ke air, sesekali diangkat sedikit, pandangan ke ujung senar."""
    f = prm.get("direction", 1)
    y = .5 * math.sin(1.3 * t) - 1.6 * max(0.0, math.sin(.9 * t - 1.0)) ** 8
    p = _badan3(prm, "three_quarter", lean=f * 2, head_pitch=5, look_y=.4, look=f * .4, expression="tenang")
    s, o = ("R", "L") if f > 0 else ("L", "R")
    return replace(p, **{f"arm3_{s}": (6.0, -11.5 + y, 13.5), f"arm3_{o}": (3.0, -8.0 + .6 * y, 11.5), f"prop_{s}": "joran"})


def _dagu3(t, dur, prm):
    """Berpikir: satu tangan menopang siku, tangan lain di dagu, pandangan terangkat pelan lalu kembali."""
    f = prm.get("direction", 1)
    atas = _lintas(t, [(0, _REHAT3), (.9, (3.0, -23.5, 12.5))])
    bawah = _lintas(t, [(0, _REHAT3), (.8, (1.5, -10.5, 10.5))])
    v = _lintas(t, [(.8, 0.0), (1.8, 1.0), (3.4, 1.0), (4.4, .2)])
    p = _badan3(prm, "three_quarter", head_pitch=5 - 9 * v, look_y=.35 - .9 * v, look=f * .35 * v, miring=3 * f * v, expression="berpikir")
    return replace(p, arm3_L=bawah if f > 0 else atas, arm3_R=atas if f > 0 else bawah, pole_L=4, pole_R=4)


def _tangan_belakang(t, dur, prm):
    """Merenung sambil memandang: kedua tangan bertaut di belakang pinggang, badan tenang, kepala perlahan mengikuti pemandangan."""
    a = (13.4, -2.5, -7.0)
    return _badan3(prm, prm.get("view", "back"), arm3_L=a, arm3_R=a, pole_L=26.0, pole_R=26.0, head_tilt=1.6 * math.sin(.5 * t), expression="tenang")


def _ulur(peran):
    """Menolong: yang di atas berlutut mengulurkan tangan, yang di bawah meraihnya; genggaman bertemu di titik yang sama.
    prm: partner_dx, partner_dz (beda tinggi pijakan, + = pasangan lebih tinggi), dalam satuan rig."""
    def act(t, dur, prm):
        dx, dz = prm.get("partner_dx", 34.0), prm.get("partner_dz", 0.0)
        f = 1 if dx >= 0 else -1
        k = _mj(t / 1.0)
        s = "R" if f > 0 else "L"
        naik = _mj(1 - abs(dz) / 31.0) if abs(dz) < 30.5 else 0.0          # 0 = masih di bawah, 1 = sudah sama tinggi
        if peran == "atas":
            p = _lutut(_badan3(dict(direction=f), "side", lean=-f * 16 * k, head_pitch=11 * k, look_y=.5, expression="yakin"), .92 * (1 - naik), f)
        else:
            p = _badan3(dict(direction=f), "side", lean=-f * 5 * k, head_pitch=-7 * k, look_y=-.5, expression="penuh_harap",
                        foot_L=(-5.0, GROUND), foot_R=(6.0, GROUND))
            if 0 < naik < 1:          # kaki depan naik ke undakan lebih dulu, badan menyusul, kaki belakang terakhir
                q = _mj(naik / .25)
                depan, belakang = (f * lerp(6.0, 15.0 - 9 * naik, q), GROUND - max(0.0, dz) * q), (-f * 5.0, GROUND - 7 * math.sin(math.pi * naik))
                p = replace(p, foot_L=belakang if f > 0 else depan, foot_R=depan if f > 0 else belakang, lean=-f * (5 + 12 * math.sin(math.pi * naik)), root_dy=1 + 3 * math.sin(math.pi * naik))
        # titik temu di antara dua bahu
        jk = 14 * (1 - naik)
        bahu_a, bahu_b = (-24 + (jk if peran == "atas" else 0)), (-24 + (0 if peran == "atas" else jk)) - dz
        ty = (bahu_a + bahu_b) / 2 + 4 + 5 * naik
        W = (dx * .5, ty - 4)
        q = replace(p, arm3_L=None, arm3_R=None, bend_L=-f, bend_R=-f)
        relatif = rot((W[0] - p.root_dx, W[1] - p.root_dy), p.lean)          # titik genggam tetap di ruang, tidak ikut miring bersama badan
        cur = (lerp(f * 3, relatif[0], k), lerp(0.0, relatif[1], k))
        o = "L" if s == "R" else "R"
        return replace(q, **{f"hand_{s}": cur, f"hand_{o}": (-f * 4, 1.0)})
    return act


def _makan_duduk(t, dur, prm):
    """Makan sendirian di kursi: menyendok, mengangkat pelan, mengunyah sambil diam."""
    b = SIDE_POSES["duduk"]
    u = (t % 3.6)
    a = _lintas(u, [(0, (3.5, -9.0, 13.0)), (.8, (3.5, -9.0, 13.0)), (1.6, (2.0, -22.5, 12.0)), (2.0, (2.0, -22.5, 12.0)), (2.9, (3.5, -9.0, 13.0))])
    kunyah = .22 * max(0.0, math.sin(2 * math.pi * 1.5 * u)) if 2.0 < u < 3.3 else 0.0
    return replace(b, arm3_L=(4.0, -10.0, 11.0), arm3_R=a, pole_L=6, pole_R=10, prop_L="rice_bowl", prop_R="spoon", mouth_open=kunyah,
                   head_pitch=_lintas(u, [(0, 9.0), (1.6, 3.0), (2.4, 6.0), (3.6, 9.0)]), expression="renung")


def _menyapu3(t, dur, prm):
    """Menyapu halaman: ijuk selalu menyentuh tanah, ayunan pendek berulang dari pinggul, kepala mengikuti ujung sapu."""
    f = prm.get("direction", 1)
    w = math.sin(2 * math.pi * .55 * t)
    p = _badan3(prm, "three_quarter", lean=-f * (6 + 2 * w), foot_L=(-6, GROUND), foot_R=(6, GROUND), root_dy=1.2, head_pitch=10, look_y=.6, expression="tenang")
    at, bw = (3.5, -17.0 + .5 * w, 11.5 + 1.5 * w), (2.0, -6.5, 15.0 + 3.0 * w)
    s, o = ("R", "L") if f > 0 else ("L", "R")
    return replace(p, **{f"arm3_{s}": bw, f"arm3_{o}": at, f"prop_{s}": f"sapu_lantai:{round(6 * w)}"})


for _n, _f in (("tangan_terbuka", _tangan_terbuka), ("melihat_foto", _melihat_foto()), ("melihat_foto_duduk", _melihat_foto(True)),
               ("berlutut_bunga", _berlutut_bunga), ("bangkit", _bangkit), ("jatuh_berlutut", _jatuh_berlutut), ("tahan_badai", _tahan_badai),
               ("tancap_bendera", _tancap_bendera), ("cari_arah", _cek_kompas3), ("berpikir_dagu", _dagu3), ("lihat_jam_tangan", _lihat_jam3), ("memancing_sabar", _pancing3), ("memandang", _tangan_belakang),
               ("ulur_tangan", _ulur("atas")), ("raih_tangan", _ulur("bawah")), ("makan_duduk", _makan_duduk), ("menyapu_lantai", _menyapu3)):
    L[_n] = _f
L["welcome_arms"], L["sweep"], L["check_compass"], L["get_up"], L["check_watch"], L["fish"] = L["tangan_terbuka"], L["menyapu_lantai"], L["cari_arah"], L["bangkit"], L["lihat_jam_tangan"], L["memancing_sabar"]

ALIASES = {
    "jalan_santai": "stroll", "joging": "jog", "mengendap": "sneak", "jinjit": "tiptoe", "pincang": "limp",
    "berbaris": "march", "menghentak": "stomp", "jalan_lelah": "walk_tired", "jalan_ceria": "walk_happy",
    "tersandung": "stumble", "lompat_maju": "jump_forward", "jongkok": "squat", "sembunyi": "crouch_hide",
    "berbaring": "lie_down", "bangun": "get_up", "meregang": "stretch", "menguap": "yawn", "terkantuk": "nod_off",
    "pingsan": "faint", "berlutut_doa": "kneel_pray", "hormat": "salute", "memanggil": "beckon",
    "isyarat_berhenti": "stop_hand", "isyarat_diam": "shush", "garuk_kepala": "scratch_head", "lihat_jam": "check_watch",
    "rapikan_dasi": "adjust_tie", "angkat_topi": "tip_hat", "tangan_di_dada": "hand_on_heart", "usap_dagu": "rub_chin",
    "kepal_tinju": "fist_up", "acung_tinju": "shake_fist", "gosok_tangan": "rub_hands", "tutup_mulut": "cover_mouth",
    "tutup_telinga": "cover_ears", "tutup_mata": "cover_eyes", "sambut": "welcome_arms", "mempersilakan": "invite",
    "berhitung": "count_fingers", "ukuran_besar": "size_big", "ukuran_kecil": "size_small", "tegas": "chop",
    "jari_bergoyang": "wag_finger", "tunjuk_diri": "point_self", "tunjuk_atas": "point_up", "tunjuk_bawah": "point_down",
    "mengusir": "shoo", "tepuk_sinis": "slow_clap", "jempol": "thumbs_up", "bangga": "proud",
    "tengok_dua_kali": "double_take", "miring_heran": "tilt_curious", "menengadah": "look_up", "melihat_bawah": "look_down",
    "tertawa": "laugh", "terkikik": "giggle", "bersin": "sneeze", "batuk": "cough", "menghela_napas": "sigh",
    "terkesiap": "gasp", "melotot": "glare", "menyeringai": "smirk", "makan": "eat", "memasak": "cook",
    "menyapu": "sweep", "menggali": "dig", "memalu": "hammer", "memancing": "fish", "melukis": "paint",
    "main_gitar": "play_guitar", "memantulkan_bola": "dribble", "berpayung": "umbrella", "membawa_lentera": "carry_lantern",
    "menghitung_uang": "count_money", "membayar": "pay_card", "membaca_peta": "read_map", "meneropong": "telescope_look",
    "cek_kompas": "check_compass", "swafoto": "selfie", "main_hp": "scroll_phone", "baca_koran": "read_newspaper",
    "cek_daftar": "checklist", "eksperimen": "lab_pour", "mencoblos": "vote", "berdemo": "protest",
    "memegang_balon": "hold_balloon", "membuka_kunci": "unlock", "membawa_kotak": "carry_box", "membawa_p3k": "first_aid",
    "seka_keringat": "wipe_sweat", "menari": "dance", "bergoyang": "groove", "menendang": "kick", "menangkap": "catch",
    "mengintip": "peek", "mengangkat_beban": "lift_heavy", "senam_samping": "side_bend", "lompat_bintang": "jumping_jacks",
    "berputar": "spin", "kuda_kuda": "martial_stance", "serangan_beruntun": "strike_combo", "kelelahan": "exhausted",
    "jabat_tangan": "handshake", "berpelukan": "hug", "tos": "high_five", "memberi_barang": "give_item",
    "menerima_barang": "receive_item", "menepuk_bahu": "pat_shoulder", "menghibur": "comfort", "berbisik": "whisper",
    "mendengar_bisikan": "listen_whisper", "berdebat": "argue", "mendorong": "push", "terdorong": "pushed",
    "memukul_lawan": "punch_at", "membungkuk_hormat": "bow_to", "menunjuk_lawan": "point_at", "bicara_ke": "talk_to",
    "mendengarkan": "listen_to", "duel_pedang": "duel", "adu_pedang": "duel",
}
INTERACTIONS = {"handshake", "hug", "high_five", "give_item", "receive_item", "pat_shoulder", "comfort", "whisper",
                "listen_whisper", "argue", "push", "pushed", "punch_at", "bow_to", "point_at", "talk_to", "listen_to",
                "duel", "ulur_tangan", "raih_tangan"}

LIBRARY = dict(L)
for _id, _en in ALIASES.items():
    if _en in L:                      # alias ke aksi inti animate.py (mis. duel) didaftarkan di sana
        LIBRARY[_id] = L[_en]

CATEGORIES = {
    "lokomosi": ["stroll", "jog", "sneak", "tiptoe", "limp", "march", "stomp", "walk_tired", "walk_happy", "stumble",
                 "jump_forward"],
    "postur": ["squat", "crouch_hide", "lie_down", "get_up", "stretch", "yawn", "nod_off", "faint", "kneel_pray"],
    "gestur_tangan": ["salute", "beckon", "stop_hand", "shush", "scratch_head", "check_watch", "adjust_tie", "tip_hat",
                      "hand_on_heart", "rub_chin", "fist_up", "shake_fist", "rub_hands", "cover_mouth", "cover_ears",
                      "cover_eyes", "welcome_arms", "invite", "count_fingers", "size_big", "size_small", "chop",
                      "wag_finger", "point_self", "point_up", "point_down", "shoo", "slow_clap", "thumbs_up",
                      "arms_akimbo_lean"],
    "kepala_wajah": ["double_take", "tilt_curious", "look_up", "look_down", "laugh", "giggle", "sneeze", "cough", "sigh",
                     "gasp", "glare", "smirk", "proud"],
    "aktivitas": ["eat", "cook", "sweep", "dig", "hammer", "fish", "paint", "play_guitar", "dribble", "umbrella",
                  "carry_lantern", "count_money", "pay_card", "read_map", "telescope_look", "check_compass", "selfie",
                  "scroll_phone", "read_newspaper", "checklist", "lab_pour", "vote", "protest", "hold_balloon", "unlock",
                  "carry_box", "first_aid", "wipe_sweat"],
    "kompleks": ["dance", "groove", "kick", "catch", "peek", "lift_heavy", "side_bend", "jumping_jacks", "spin",
                 "martial_stance", "strike_combo", "exhausted"],
    "bertujuan": ["doa_berdiri", "doa_duduk", "tangan_terbuka", "melihat_foto", "melihat_foto_duduk", "berlutut_bunga", "bangkit",
                  "jatuh_berlutut", "tahan_badai", "tancap_bendera", "cari_arah", "berpikir_dagu", "lihat_jam_tangan", "memancing_sabar", "memandang", "makan_duduk", "menyapu_lantai"],
    "interaksi": sorted(INTERACTIONS),
}


# nama lama yang gerakannya diganti versi lengan 3D (menimpa daftar aksi dasar)
GANTI = {"drink": _minum3, "minum": _minum3, "umbrella": _payung3, "berpayung": _payung3, "telepon": _telepon3, "cover_mouth": _tutup_mulut3, "tutup_mulut": _tutup_mulut3,
         "wave": _lambai3, "hand_on_heart": _tangan_dada3, "tangan_di_dada": _tangan_dada3, "clap": _tepuk3, "tepuk_tangan": _tepuk3,
         "celebrate": _bersorak3, "bersorak": _bersorak3, "stretch": _regang3, "meregang": _regang3, "shrug": _bahu3, "angkat_bahu": _bahu3}
L["point_at"] = L["menunjuk_lawan"] = _tunjuk3
LIBRARY.update({k: v for k, v in L.items() if k in LIBRARY})


def _register():
    import animate
    animate.ACTIONS.update(GANTI)
    LIBRARY.update({k: v for k, v in GANTI.items() if k in LIBRARY})
    for k, v in LIBRARY.items():
        animate.ACTIONS.setdefault(k, v)


_register()
