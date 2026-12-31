"""RUANG GENESIS — Rig & Motion Engine (PART 7 & 9).

Karakter adalah rig bersendi (bukan gambar statis yang di-zoom):
pinggul -> torso -> leher -> kepala; bahu -> siku -> tangan (IK 2-tulang);
pinggul -> lutut -> kaki. File ini berisi: proporsi, struktur Pose, library pose,
library aksi (gerak berbasis waktu), dan kinematika. Penggambaran ada di character.py.

Satuan rig: tinggi karakter ~ 89 unit. Titik akar = tengah pinggul, y ke bawah.
Konvensi sudut: 0 derajat = menunjuk ke bawah, positif = berputar ke kanan layar.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

from common import clamp, ease_in_out, ease_out, lerp, smooth_noise

# ------------------------------------------------------------- proporsi (TERKUNCI)
TORSO = 25.0
NECK = 1.5
HEAD_R = 13.0          # kepala bulat besar ~ 29% tinggi badan — identitas RG
SHOULDER_W = 8.5
UPPER_ARM = 13.0
FOREARM = 12.0
THIGH = 17.0
SHIN = 17.0
HAND_R = 3.0
ARM_W = 4.6
LEG_W = 5.0
FOOT_Y = 1.0 + (THIGH + SHIN) * math.cos(math.radians(4)) + 1.6   # pinggul -> telapak (pose berdiri, kaki 4°)

VIEWS = {"front": 1.0, "three_quarter": 0.72, "side": 0.34, "back": 1.0}


@dataclass
class Pose:
    lean: float = 0.0
    head_tilt: float = 0.0
    hand_L: tuple = (-10.0, 1.0)     # target tangan relatif pinggul (tampak depan): lengan menggantung santai
    hand_R: tuple = (10.0, 1.0)
    bend_L: int = -1
    bend_R: int = 1
    leg_L: tuple = (-4.0, 0.0)       # (sudut paha, tekuk lutut)
    leg_R: tuple = (4.0, 0.0)
    root_dx: float = 0.0
    root_dy: float = 0.0
    body_rot: float = 0.0            # rotasi seluruh badan (jatuh/terbaring)
    expression: str = "netral"
    eye_open: float = 1.0
    look: float = 0.0                # -1..1 horizontal
    look_y: float = 0.0              # -1 (atas) .. 1 (bawah)
    coat_flare: float = 0.0
    coat_wind: float = 0.0
    facing: int = 1
    view: str = "front"
    prop_R: str | None = None        # properti di tangan kanan-layar
    prop_L: str | None = None
    prop_both: str | None = None     # dipegang dua tangan
    seat: str | None = None          # "chair" | "throne" | "horse" | None
    mount_phase: float = 0.0         # fase langkah kuda (0..1, berulang)
    mount_gait: str = "stand"        # stand | walk | trot | gallop
    mount_style: str = "bay"         # warna kuda / kain pelana (bay, black, grey, white, caparison_templar, ...)
    strings: bool = False            # tali dalang (manipulasi)
    fx: tuple = ()                   # efek kecil pada karakter: "motion_lines", "aura_gold", "aura_red"
    hands_local: bool = False        # True = target tangan sudah ditulis untuk view ini (tidak dikompres)
    hair_sway: float = 0.0           # gerak sekunder rambut (tertinggal dari pantulan kepala), -1..1
    shrug_L: float = 0.0             # naik(-)/turun(+) bahu (napas, ayunan jalan, gestur)
    shrug_R: float = 0.0
    foot_L: tuple | None = None      # target telapak (koordinat dunia rig) -> IK kaki, telapak menapak
    foot_R: tuple | None = None
    expr_from: str | None = None     # ekspresi asal untuk transisi halus (morph mata / kedip transisi)
    expr_k: float = 1.0              # 0 = masih ekspresi asal, 1 = ekspresi tujuan penuh
    fingers_L: tuple = None          # jari sederhana (medium/close-up): 5x(sudut, panjang, tekuk); None = bola saja
    fingers_R: tuple = None
    arm_over: bool = False           # lengan belakang digambar DI DEPAN badan (duduk: tangan di pangkuan)
    mouth_shape: tuple | float | None = None   # (lebar, tinggi) per bunyi, atau skala -1 bulat (o/u) .. +1 lebar (i/e); None = mouth_open
    mouth_open: float = 0.0          # 0..1 bukaan mulut saat bicara (lip-sync dari amplitudo suara)
    fore_L: float = 0.0              # 0..1 lengan mengarah ke kamera (foreshortening): siku ditarik ke garis bahu-tangan
    fore_R: float = 0.0
    arm3_L: tuple | None = None      # target tangan 3D (x keluar badan, y bawah, z depan) relatif pinggul -> IK 3D, siku tak pernah membalik
    arm3_R: tuple | None = None      # (x positif = ke luar di sisi lengan itu sendiri)
    pole_L: float = 0.0              # derajat siku terangkat ke samping (0 = menggantung)
    pole_R: float = 0.0
    pocket_L: float = 0.0            # >0,5 = tangan di dalam saku celana
    pocket_R: float = 0.0
    dada: float = 0.0                # tarikan napas: >0 dada mengembang dan memanjang, leher ikut naik
    miring: float = 0.0              # derajat: kepala (wajah, rambut, topi) benar-benar miring; + = ke kanan layar
    alis: float = 0.0                # ekspresi mikro: + kelopak dalam turun (tegang), - terangkat (cemas/terbuka)
    lutut_L: float = 1.0             # 0..1 besar tekukan lutut yang tampak (kaki penumpu lurus, kaki bebas santai)
    lutut_R: float = 1.0
    head_yaw: float | None = None    # derajat toleh kepala (mulus); None = ikut view
    head_pitch: float = 0.0          # derajat menunduk (+)


def mirror(p: Pose) -> Pose:
    """Cerminkan pose (untuk pose tampak samping yang ditulis menghadap kanan)."""
    return replace(p, facing=-p.facing, hand_L=(-p.hand_L[0], p.hand_L[1]), hand_R=(-p.hand_R[0], p.hand_R[1]),
                   bend_L=-p.bend_L, bend_R=-p.bend_R, leg_L=(-p.leg_L[0], -p.leg_L[1]),
                   leg_R=(-p.leg_R[0], -p.leg_R[1]), lean=-p.lean, look=-p.look, root_dx=-p.root_dx)


def _campur_mulut(a, b, t):
    """campur bentuk bibir; tuple (lebar, tinggi) dan skala tunggal tidak dicampur satu sama lain"""
    if isinstance(a, (tuple, list)) and isinstance(b, (tuple, list)):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    if a is None or b is None or isinstance(a, (tuple, list)) or isinstance(b, (tuple, list)):
        return a if t < .5 else b
    return a + (b - a) * t


def blend_pose(a: Pose, b: Pose, t: float, ease=ease_in_out) -> Pose:
    t = ease(t)
    tup = lambda x, y: tuple(lerp(i, j, t) for i, j in zip(x, y))
    late = t > 0.5
    return replace(
        a, lean=lerp(a.lean, b.lean, t), head_tilt=lerp(a.head_tilt, b.head_tilt, t),
        hand_L=tup(a.hand_L, b.hand_L), hand_R=tup(a.hand_R, b.hand_R),
        leg_L=tup(a.leg_L, b.leg_L), leg_R=tup(a.leg_R, b.leg_R),
        root_dx=lerp(a.root_dx, b.root_dx, t), root_dy=lerp(a.root_dy, b.root_dy, t),
        body_rot=lerp(a.body_rot, b.body_rot, t),
        look=lerp(a.look, b.look, t), look_y=lerp(a.look_y, b.look_y, t),
        coat_flare=lerp(a.coat_flare, b.coat_flare, t), eye_open=lerp(a.eye_open, b.eye_open, t),
        shrug_L=lerp(a.shrug_L, b.shrug_L, t), shrug_R=lerp(a.shrug_R, b.shrug_R, t),
        mouth_open=lerp(a.mouth_open, b.mouth_open, t), mouth_shape=_campur_mulut(a.mouth_shape, b.mouth_shape, t),
        fore_L=lerp(a.fore_L, b.fore_L, t), fore_R=lerp(a.fore_R, b.fore_R, t),
        expr_from=(a.expression if a.expression != b.expression and t < 1 else b.expr_from),
        expr_k=(t if a.expression != b.expression else b.expr_k),
        expression=b.expression,
        foot_L=tup(a.foot_L, b.foot_L) if a.foot_L and b.foot_L else None,
        foot_R=tup(a.foot_R, b.foot_R) if a.foot_R and b.foot_R else None,
        arm3_L=tup(a.arm3_L, b.arm3_L) if a.arm3_L and b.arm3_L else (b if late else a).arm3_L,
        arm3_R=tup(a.arm3_R, b.arm3_R) if a.arm3_R and b.arm3_R else (b if late else a).arm3_R,
        pole_L=lerp(a.pole_L, b.pole_L, t), pole_R=lerp(a.pole_R, b.pole_R, t), head_pitch=lerp(a.head_pitch, b.head_pitch, t),
        **{k: getattr(b if late else a, k) for k in
           ("bend_L", "bend_R", "hands_local", "prop_R", "prop_L", "prop_both", "seat", "strings", "fx",
            "view", "facing")})


# ------------------------------------------------------------- library pose
P = Pose
POSES: dict[str, Pose] = {
    # --- berdiri & sikap
    "berdiri":       P(),
    "berdiri_tegak": P(hand_L=(-10, 0), hand_R=(10, 0), expression="serius"),
    "tangan_saku":   P(hand_L=(-7.5, -1), hand_R=(7.5, -1)),
    "bersandar":     P(hand_L=(-7.5, -1), hand_R=(7.5, -1), lean=-5, leg_L=(6, 0), leg_R=(-5, 0),
                       head_tilt=-4, expression="santai"),
    "berkacak":      P(hand_L=(-9, -4), hand_R=(9, -4), coat_flare=1.5, expression="percaya_diri"),
    "menyilang":     P(hand_L=(6, -15), hand_R=(-6, -14), expression="dingin"),
    "berpikir":      P(hand_L=(4, -15.5), hand_R=(-1.5, -27.5), bend_R=-1, head_tilt=-6,
                       expression="berpikir", look=0.5, look_y=-0.4),
    "merenung":      P(hand_L=(-10, -2), hand_R=(-3, -45), bend_R=-1, head_tilt=10, expression="renung",
                       look_y=0.8),
    # --- gestur bicara
    "berbicara":     P(hand_L=(-11, -4), hand_R=(12, -16), expression="yakin"),
    "menjelaskan":   P(hand_L=(-12, -6), hand_R=(16, -20)),
    "presentasi":    P(hand_L=(-10, -3), hand_R=(24, -26), lean=2, expression="yakin", look=0.5),
    "terbuka":       P(hand_L=(-19, -17), hand_R=(19, -17), expression="yakin"),
    "negosiasi":     P(hand_L=(-7, -14), hand_R=(9, -15), lean=3, expression="penuh_hitung"),
    "menunjuk":      P(hand_L=(-10, -3), hand_R=(30, -30), lean=3, expression="serius"),
    "menyapa":       P(hand_L=(-10, -2), hand_R=(15, -46), expression="senang"),
    "memberi":       P(hand_L=(-10, -3), hand_R=(20, -12), lean=3, expression="tenang"),
    "menerima":      P(hand_L=(-6, -12), hand_R=(6, -12), bend_L=1, bend_R=-1, lean=2, expression="senang"),
    "menyerah":      P(hand_L=(-13, -50), hand_R=(13, -50), expression="takut"),
    "mengangkat":    P(hand_L=(-14, -52), hand_R=(14, -52), expression="bahagia", coat_flare=2),
    "kepal_atas":    P(hand_L=(-10, -3), hand_R=(9, -54), expression="determinasi", coat_flare=2),
    "mengancam":     P(hand_L=(-10, -4), hand_R=(18, -24), lean=8, expression="intimidasi", fx=("aura_red",)),
    "terkejut":      P(hand_L=(-9, -34), hand_R=(9, -34), lean=-4, expression="terkejut"),
    "panik":         P(hand_L=(-6, -48), hand_R=(6, -48), bend_L=1, bend_R=-1, expression="panik"),
    "dalang":        P(hand_L=(-15, -33), hand_R=(15, -33), expression="manipulatif", strings=True, coat_flare=1),
    "kekuatan":      P(hand_L=(-10, -3), hand_R=(22, -28), expression="dominan", fx=("aura_gold",), coat_flare=3),
    # --- dengan properti
    "membaca":       P(hand_L=(-4, -17), hand_R=(4, -17), head_tilt=8, expression="tenang", look_y=0.7,
                       prop_both="book"),
    "menulis":       P(hand_L=(-5, -16), hand_R=(3, -15), head_tilt=8, expression="fokus", look_y=0.7,
                       prop_both="notepad"),
    "tablet":        P(hand_L=(-5, -16), hand_R=(5, -17), head_tilt=6, expression="serius", look_y=0.5,
                       prop_both="tablet"),
    "telepon":       P(hand_L=(-10, -2), hand_R=(11, -34), bend_R=1, head_tilt=6, expression="serius",
                       prop_R="phone"),
    "hologram":      P(hand_L=(-10, -3), hand_R=(18, -22), expression="strategis", prop_R="hologram"),
    "berkoper":      P(hand_L=(-10, -2), hand_R=(11, 1), prop_R="briefcase", expression="serius"),
    "megafon":       P(hand_L=(-6, -22), hand_R=(4, -30), prop_R="megaphone", expression="yakin"),
    "mikrofon":      P(hand_L=(-10, -2), hand_R=(3, -28), bend_R=-1, prop_R="microphone", expression="senang"),
    "laptop":        P(hand_L=(-5, -13), hand_R=(5, -13), head_tilt=6, expression="fokus", look_y=0.6,
                       prop_both="laptop"),
    "memegang_raja": P(hand_L=(-10, -2), hand_R=(15, -27), prop_R="chess_king", expression="strategis",
                       look=0.6),
    # --- tubuh rendah
    "putus_asa":     P(hand_L=(-5, -40), hand_R=(5, -40), head_tilt=14, root_dy=16,
                       leg_L=(-14, 166), leg_R=(14, -166), expression="putus_asa", look_y=0.8),
    "bersila":       P(hand_L=(-9, 6), hand_R=(9, 6), root_dy=30, leg_L=(-78, 150), leg_R=(78, -150),
                       expression="tenang"),
    "menunduk":      P(hand_L=(-8, 2), hand_R=(8, 2), lean=0, head_tilt=18, expression="tenang", look_y=1),
}

# pose tampak samping / tiga-perempat (facing diatur saat dipakai)
SIDE_POSES: dict[str, Pose] = {
    "duduk":         P(hands_local=True, view="three_quarter", hand_L=(4, -2), hand_R=(10, -3), root_dy=18,
                       leg_L=(86, -88), leg_R=(80, -84), seat="chair", expression="tenang"),
    "duduk_santai":  P(hands_local=True, view="three_quarter", hand_L=(-6, -3), hand_R=(-2, -27), bend_R=-1, root_dy=18,
                       leg_L=(86, -88), leg_R=(70, -20), seat="throne", expression="percaya_diri"),
    "berlutut":      P(hands_local=True, view="side", hand_L=(8, -2), hand_R=(12, -6), root_dy=15,
                       leg_L=(78, -78), leg_R=(2, -88), expression="determinasi"),
    "membidik":      P(hands_local=True, view="side", hand_L=(21, -25), hand_R=(9, -23), bend_L=1, bend_R=1,
                       expression="fokus", prop_both="rifle", leg_L=(14, 0), leg_R=(-12, 0)),
    "bertahan":      P(hands_local=True, view="three_quarter", hand_L=(12, -18), hand_R=(4, -6), bend_L=1, root_dy=4,
                       leg_L=(18, -16), leg_R=(-18, 16), prop_L="shield", expression="determinasi"),
}


# ------------------------------------------------------------- aksi
# ------------------------------------------------------------- utilitas gerak natural
GROUND = FOOT_Y - 1.6          # y titik telapak di tanah (pinggul diam di y=0)


def _h01(*xs) -> float:
    """Hash deterministik 0..1 (tanpa state; aman untuk render paralel)."""
    v = math.sin(sum(x * k for x, k in zip(xs, (12.9898, 78.233, 37.719, 4.581, 91.13)))) * 43758.5453
    return v - math.floor(v)


def ease_back(t: float, s: float = 1.2) -> float:
    """Ease-out dengan sedikit lewat lalu kembali (overshoot) — gerak manusia tidak berhenti kaku."""
    t = clamp(t)
    t1 = t - 1
    return 1 + (s + 1) * t1 ** 3 + s * t1 ** 2


def _segment(t: float, seed: float, interval: float, jitter: float = 0.5):
    """Bagi waktu menjadi segmen berdurasi tidak seragam -> (indeks, waktu mulai)."""
    b = lambda k: k * interval + (_h01(k, seed, 3.1) - 0.5) * jitter * interval
    i = math.floor(t / interval)
    while t < b(i):
        i -= 1
    while t >= b(i + 1):
        i += 1
    return i, b(i)


def _steps(t: float, seed: float, interval: float, trans: float = 0.25, jitter: float = 0.6, ease=ease_in_out) -> float:
    """Nilai acak -1..1 yang DITAHAN lalu berpindah (seperti lirikan / pindah tumpuan), bukan sinus terus-menerus."""
    i, t0 = _segment(t, seed, interval, jitter)
    v0, v1 = _h01(i - 1, seed) * 2 - 1, _h01(i, seed) * 2 - 1
    return lerp(v0, v1, ease(clamp((t - t0) / trans)))


def _blink(t: float, seed: float) -> float:
    """Kedip dengan jeda tidak teratur (2-5 dtk), kadang kedip ganda."""
    i, t0 = _segment(t, seed + 40, 3.4, 0.9)
    ph = t - t0
    dbl = _h01(i, seed, 7) > 0.8
    def one(x):
        return 1 - math.sin(x / 0.16 * math.pi) * 0.97 if 0 <= x < 0.16 else 1.0
    return min(one(ph), one(ph - 0.24) if dbl else 1.0)


def _standing(p: Pose) -> bool:
    return (not p.seat and abs(p.body_rot) < 1 and abs(p.root_dy) < 3 and abs(p.leg_L[1]) < 10
            and abs(p.leg_R[1]) < 10 and abs(p.leg_L[0]) < 25 and abs(p.leg_R[0]) < 25 and p.foot_L is None)


def _plant(p: Pose) -> Pose:
    """Kunci telapak di posisi FK saat ini (dengan lutut sedikit lentur) -> kaki tidak ikut melayang."""
    sk = skeleton(p)
    fL, fR = sk["legL"][2], sk["legR"][2]
    return replace(p, foot_L=(fL[0], GROUND), foot_R=(fR[0], GROUND))


def _life(p: Pose, t: float, seed: float, energy: float = 1.0) -> Pose:
    """Lapisan 'hidup': napas (dada & bahu), pindah tumpuan berat badan, lirikan + kepala menyusul,
    mikro-gerak tangan. Setiap seed (karakter) punya ritme sendiri sehingga tidak seragam/monoton."""
    e = energy
    plant = _standing(p)
    if plant:
        p = _plant(p)
    br_T = 3.4 + _h01(seed, 9) * 1.2
    u = (t / br_T + _h01(seed, 6)) % 1; ke = math.floor(t / br_T + _h01(seed, 6)); tarik = lambda x: x * x * (3 - 2 * x)
    b = ((tarik(u / .40) if u < .40 else 1 - tarik((u - .40) / .46) if u < .86 else 0.0) * 2 - 1) * (.82 + .36 * _h01(ke, seed, 8))          # menarik lebih cepat, menghembus lambat, jeda; tiap napas lain besarnya
    w = _steps(t, seed + 11, 3.2 + _h01(seed, 4) * 2.0, trans=1.1) if plant else 0.0
    look = _steps(t, seed + 21, 1.8 + _h01(seed, 5) * 1.4, trans=0.12, ease=ease_out)
    head = _steps(t - 0.12, seed + 21, 1.8 + _h01(seed, 5) * 1.4, trans=0.5)          # kepala menyusul mata
    look_y = _steps(t, seed + 31, 3.1, trans=0.18) * 0.18
    shr = b * 0.38 * e
    n1, n2 = smooth_noise(t * 0.55, seed + 7), smooth_noise(t * 0.5, seed + 8)
    return replace(
        p,
        root_dx=p.root_dx + w * 1.4 * e,
        root_dy=p.root_dy + (0.8 + 0.45 * abs(w) if plant else 0) + b * 0.22 * e,
        lean=p.lean - w * 1.1 * e + smooth_noise(t * 0.45, seed) * 0.7 * e,
        dada=p.dada + b * .42 * min(1.2, .35 + e), miring=p.miring + (w * 1.3 - head * 1.9 + smooth_noise(t * .5, seed + 3) * .8) * e, head_pitch=p.head_pitch + (-b * .45 + _steps(t - .2, seed + 23, 4.1, trans=.7) * 1.1) * e,
        alis=p.alis + max(0.0, _steps(t, seed + 27, 3.7, trans=.3)) * (.34 if _h01(int(t / 5), seed) > .5 else -.30) * min(1.0, e),
        head_tilt=p.head_tilt + w * 2.0 * e + head * 3.2 * e + smooth_noise(t * 0.8, seed + 2) * 1.0 * e,
        look=clamp(p.look + look * 0.45 * e, -1, 1), look_y=clamp(p.look_y + look_y, -1, 1),
        shrug_L=p.shrug_L - shr + max(0, w) * 0.5, shrug_R=p.shrug_R - shr + max(0, -w) * 0.5,
        hand_L=(p.hand_L[0] + n1 * 0.2 * e, p.hand_L[1] - shr * 0.5 + n2 * 0.15 * e),     # tangan hampir diam
        hand_R=(p.hand_R[0] + n2 * 0.2 * e, p.hand_R[1] - shr * 0.5 + n1 * 0.15 * e),
        coat_wind=p.coat_wind + smooth_noise(t * 1.1, seed + 5) * 0.7,
        hair_sway=p.hair_sway + smooth_noise(t * 0.9 - 0.15, seed + 2) * 0.25 * e)    # rambut ikut sisa gerak kepala, sedikit telat


_breath = _life     # kompatibilitas nama lama


def blend_stagger(a: Pose, b: Pose, k: float) -> Pose:
    """Transisi bertahap seperti manusia: pinggul & badan dulu, lengan menyusul, kepala terakhir,
    tangan sedikit lewat lalu kembali (overlap & follow-through)."""
    body = blend_pose(a, b, k)
    ka = clamp((k - 0.12) / 0.88)
    kh = clamp((k - 0.22) / 0.78)
    arms = blend_pose(a, b, ka, ease=lambda x: ease_back(x, 1.0))
    head = blend_pose(a, b, kh, ease=lambda x: ease_back(x, 0.8))
    return replace(body, hand_L=arms.hand_L, hand_R=arms.hand_R, shrug_L=arms.shrug_L, shrug_R=arms.shrug_R,
                   head_tilt=head.head_tilt, look=head.look, look_y=head.look_y,
                   bend_L=arms.bend_L, bend_R=arms.bend_R)


def _get_pose(name: str, facing: int = 1) -> Pose:
    if name in POSES:
        return POSES[name]
    if name in SIDE_POSES:
        return mirror(SIDE_POSES[name]) if facing < 0 else SIDE_POSES[name]
    raise KeyError(f"Pose tidak dikenal: {name}")


def hold(name: str, enter: float = 0.55, base: str = "berdiri", breath: float = 1.0):
    """Aksi: antisipasi kecil -> transisi bertahap ke pose target -> tahan dengan lapisan 'hidup'."""
    def act(t, dur, prm):
        f = prm.get("direction", 1)
        b, target = _get_pose(prm.get("from", base), f), _get_pose(name, f)
        if target.view != "front" and b.view == "front":
            b = replace(b, view=target.view, facing=f)
        k = clamp(t / enter) if enter > 0 else 1
        p = blend_stagger(b, target, k)
        if 0 < k < 0.35:   # antisipasi: badan sedikit turun & menarik napas sebelum bergerak
            a = math.sin(k / 0.35 * math.pi)
            p = replace(p, root_dy=p.root_dy + 0.9 * a, shrug_L=p.shrug_L - 0.4 * a, shrug_R=p.shrug_R - 0.4 * a)
        en = clamp(prm.get("energy", 1.0))
        p = _life(p, t, prm.get("seed", 0), breath * (0.35 + 0.65 * en))
        loop = LOOPS.get(name)
        if loop is not None and t > enter * 0.8:
            ramp = clamp((t - enter * 0.8) / 0.6)
            # pose netral (berdiri, tangan di saku …): TANPA gerak tambahan kecuali adegannya memang hidup
            amt = clamp((en - 0.45) / 0.55) if name in NEUTRAL_POSES else 0.4 + 0.6 * en
            if amt > 0:
                p = loop(p, t, prm.get("seed", 0), ramp * amt, prm.get("direction", 1))
        return p
    return act


NEUTRAL_POSES = {"berdiri", "berdiri_tegak", "tangan_saku", "bersandar", "berkacak", "berkoper"}


def act_still(t, dur, prm):
    """Diam yang tetap hidup: napas, kedip, tumpuan dan lirikan kecil — untuk adegan yang tidak butuh gerak."""
    p = _get_pose(prm.get("base_pose", "berdiri"), prm.get("direction", 1))
    return _life(p, t, prm.get("seed", 0), 0.45)


def act_idle(t, dur, prm):
    mood = prm.get("mood", "tenang")
    e = {"tenang": 1.0, "gelisah": 1.8, "percaya_diri": 0.8, "lelah": 0.6}.get(mood, 1.0)
    e *= 0.35 + 0.65 * clamp(prm.get("energy", 1.0))
    p = _get_pose(prm.get("base_pose", "berdiri"), prm.get("direction", 1))
    if mood == "percaya_diri":
        p = replace(p, lean=p.lean - 1.5, shrug_L=0.4, shrug_R=0.4)
    elif mood == "lelah":
        p = replace(p, lean=p.lean + 2, head_tilt=p.head_tilt + 6, shrug_L=1.0, shrug_R=1.0)
    return _life(p, t, prm.get("seed", 0), e)


# gestur bicara: (tangan kiri, tangan kanan, sedikit condong, angguk)
GESTURES = [
    ((-11, -4), (12, -16), 1.0), ((-12, -6), (16, -20), 1.5), ((-17, -15), (17, -15), 2.0),
    ((-7, -14), (9, -15), 2.5), ((-10, -3), (19, -23), 3.0), ((-6, -17), (7, -16), 1.0),
    ((-10, -2), (14, -10), 0.5), ((-16, -19), (10, -4), 1.5), ((2, -18), (12, -12), 1.0),
    ((-12, -10), (12, -10), 2.0), ((-10, -3), (8, -21), 1.0),
]


def act_talk(t, dur, prm):
    """Gestur bicara berbasis ketukan (beat): tiap ketukan memilih gestur berbeda, tangan 'memukul' ringan
    pada penekanan, kepala mengangguk. prm['beats'] = daftar waktu tekanan kata dari timeline audio."""
    seed = prm.get("seed", 0)
    beats = prm.get("beats")
    if beats:
        past = [bt for bt in beats if bt <= t]
        i, t0 = len(past), (past[-1] if past else 0.0)
    else:
        i, t0 = _segment(t, seed + 50, 0.95 + _h01(seed, 2) * 0.4, 0.7)
    pick = lambda k: GESTURES[int(_h01(k, seed, 13) * len(GESTURES))] if k > 0 else ((-11, -2), (11, -2), 0)
    g0, g1 = pick(i - 1), pick(i)
    if g1 == g0 and g1 in GESTURES:
        g1 = GESTURES[(GESTURES.index(g1) + 3) % len(GESTURES)]
    dt = max(0.0, t - t0)
    k = ease_back(clamp(dt / 0.34), 1.3)
    acc = math.exp(-dt * 7) * math.sin(min(1, dt / 0.3) * math.pi)          # aksen 'pukulan' tangan
    hl = (lerp(g0[0][0], g1[0][0], k), lerp(g0[0][1], g1[0][1], k) + acc * 2.2)
    hr = (lerp(g0[1][0], g1[1][0], k), lerp(g0[1][1], g1[1][1], k) + acc * 2.8)
    nod = math.sin(min(1, dt / 0.38) * math.pi) * (2.5 + g1[2])
    base = POSES[prm.get("base_pose", "berdiri")]
    p = replace(base, hand_L=hl, hand_R=hr, lean=base.lean + g1[2] * 0.6 * k + acc * 0.8,
                head_tilt=base.head_tilt + nod, shrug_L=-acc * 0.5, shrug_R=-acc * 0.7,
                expression=prm.get("expression", "yakin"))
    if t < 0.4:
        p = blend_stagger(base, p, t / 0.4)
    return replace(_life(p, t, seed, 0.7), mouth_open=_mouth(t, prm))


def _mouth(t: float, prm: dict) -> float:
    """Bukaan mulut: dari envelope audio (prm['mouth_env'] @30fps) atau suku kata prosedural dengan jeda napas."""
    env = prm.get("mouth_env")
    if env:
        i = int(t * prm.get("env_fps", 30))
        return float(env[i]) if 0 <= i < len(env) else 0.0
    seed = prm.get("seed", 0)
    i, t0 = _segment(t, seed + 90, 1.6, 0.8)
    if t - t0 < 0.22 + _h01(i, seed) * 0.2:          # jeda antar frasa
        return 0.0
    syl = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 4.3 + 2.2 * math.sin(t * 5.1 + seed))
    return clamp(syl ** 1.4 * (0.55 + 0.45 * _h01(int(t * 4.3), seed, 5)))


def _bibir(p, t: float, prm: dict):
    """mulut pembicara: bentuk per bunyi (a/i/u/e/o, m/b/p menutup) bila ada deret bunyi; diam saat suara diam"""
    p = replace(p, mouth_open=_mouth(t, prm))
    TR = prm.get("bunyi")
    if TR is None:
        return p
    from fonem import bibir
    env = prm.get("mouth_env")
    i = int(t * prm.get("env_fps", 30))
    keras = max(env[max(0, i - 1):i + 2] or [0]) if env else 1.0
    b = bibir(TR, t, float(prm.get("bukaan", 0.60 + 0.26 * min(1.0, keras)))) if keras > 0.05 else None
    return replace(p, mouth_open=0.0, mouth_shape=b)


def _gait(t, f, speed, T, stance, lift, in_place):
    """Siklus langkah dengan telapak menapak (tanpa meluncur): stance -> swing."""
    S = min(speed * stance * T, 30.0)
    feet = {}
    for side, off in (("L", 0.0), ("R", 0.5)):
        ph = (t / T + off) % 1.0
        if ph < stance:
            u = ph / stance
            x, y = S / 2 - S * u, GROUND - 1.6 * ease_in_out(clamp((u - 0.78) / 0.22))   # tumit terangkat (toe-off)
        else:
            u = (ph - stance) / (1 - stance)
            x = -S / 2 + S * ease_in_out(u)
            y = GROUND - lift * math.sin(math.pi * u) ** 1.3
        feet[side] = (f * x, y)
    return feet, S


def act_walk(t, dur, prm, run=False):
    f = prm.get("direction", 1)
    seed = prm.get("seed", 0)
    T = prm.get("cycle", 1.05 if not run else 0.64)
    stance = 0.62 if not run else 0.36
    speed = prm.get("speed", 36.0 if not run else 105.0)
    in_place = prm.get("in_place", False)
    feet, S = _gait(t, f, speed, T, stance, 3.4 if not run else 7.5, in_place)
    speed = S / (stance * T)
    ph = (t / T) % 1.0
    rx = 0.0 if in_place else f * speed * t
    if not run:
        rdy = 1.45 + 0.85 * math.cos(4 * math.pi * ph)            # turun saat kontak, naik saat tengah langkah
        lean = -f * (2.6 + 0.6 * math.sin(4 * math.pi * ph))
        A, hy = 7.5, -3.0
    else:
        u = (ph % 0.5) / 0.5
        rdy = 3.4 + (1.8 * math.sin(math.pi * u / (stance * 2)) if u < stance * 2 else -2.2 * math.sin(
            math.pi * (u - stance * 2) / (1 - stance * 2)))
        lean = -f * 11.0
        A, hy = 12.0, -13.0
    sw = math.cos(2 * math.pi * (ph - 0.05))                       # lengan berayun berlawanan kaki (sedikit telat)
    def hand(k):   # k = +1 ayun ke depan, -1 ke belakang
        if run:
            return (f * (3 + A * k), -12 - 3 * max(0, k))
        return (f * (1.0 + A * k), 1.6 - 2.4 * max(0, k) - 0.6 * max(0, -k))
    hand_R, hand_L = hand(sw), hand(-sw)
    p = replace(POSES["berdiri"], view=prm.get("view", "side"), facing=f, hands_local=True,
                foot_L=(rx + feet["L"][0], feet["L"][1] + 0), foot_R=(rx + feet["R"][0], feet["R"][1]),
                hand_L=hand_L, hand_R=hand_R, bend_L=-f, bend_R=-f,
                root_dx=rx, root_dy=rdy, lean=lean, look=f * 0.6,
                head_tilt=-1.2 * math.cos(4 * math.pi * ph),
                shrug_L=0.5 * sw, shrug_R=-0.5 * sw,
                coat_flare=2.0 if not run else 4.5, coat_wind=-f * (1.5 if not run else 4) + math.sin(4 * math.pi * ph) * 0.7,
                expression=prm.get("expression", "serius" if not run else "determinasi"),
                fx=("motion_lines",) if run else ())
    stop = prm.get("stop_at")
    if stop is not None and t > stop:
        # Langkah penutup tanpa meluncur: kaki yang sedang menapak tetap terkunci; kaki lainnya diangkat & diletakkan
        # di samping; pinggul berpindah ke tengah kedua telapak; baru setelah itu lapisan 'hidup' (idle) masuk.
        p_stop = act_walk(stop, dur, {**prm, "stop_at": None}, run)
        sk0 = skeleton(p_stop); fL0, fR0 = sk0["legL"][2], sk0["legR"][2]
        rest = replace(POSES["berdiri"], root_dx=0.0, facing=f, view=p_stop.view, hands_local=True,
                       hand_L=(f * 1.0, 0.5), hand_R=(f * 1.0, 0.5), bend_L=-f, bend_R=-f,
                       expression=prm.get("expression", "serius"))
        skr = skeleton(_plant(rest)); offL, offR = skr["legL"][2][0], skr["legR"][2][0]
        planted = "L" if fL0[1] >= fR0[1] else "R"
        px_ = (fL0 if planted == "L" else fR0)[0]
        other_0 = (fR0 if planted == "L" else fL0)[0]
        gap = max(4.0, abs(offR - offL) + 4.0)                     # jarak tapak berdiri santai (satu kaki sedikit di depan)
        ahead = (other_0 - px_) * f >= 0                            # kaki yang mengayun meneruskan arahnya, tidak berbalik
        other_end = px_ + f * (min(max(gap, abs(other_0 - px_) * .55), gap * 1.5) if ahead else -gap)
        hip_end = (px_ + other_end) / 2
        k = clamp((t - stop) / 0.45); ke = ease_in_out(k)
        ox_ = other_0 + (other_end - other_0) * ke; oy_ = GROUND - 2.2 * math.sin(math.pi * k) if k < 1 else GROUND
        hip = p_stop.root_dx + (hip_end - p_stop.root_dx) * ease_in_out(clamp((t - stop) / 0.55))
        feetd = {planted: (px_, GROUND), ("R" if planted == "L" else "L"): (ox_, oy_)}
        base = replace(rest, root_dx=hip)
        idle = _life(base, t, seed, 0.8 * clamp((t - stop - 0.5) / 0.6))
        q = blend_stagger(p_stop, replace(idle, look=f * 0.3), clamp((t - stop) / 0.5))
        dyk = clamp((t - stop) / 0.5)
        return replace(q, root_dx=hip + (idle.root_dx - hip) * clamp((t - stop - 0.55) / 0.5), root_dy=q.root_dy,
                       foot_L=feetd["L"], foot_R=feetd["R"],              # telapak tetap dikunci selama diam
                       hair_sway=q.hair_sway * (1 - dyk))
    return replace(p, hair_sway=math.sin(4 * math.pi * ph - 1.1) * (1.0 if not run else 2.0))


def act_jump(t, dur, prm):
    """Antisipasi jongkok -> tolakan -> melayang -> mendarat meredam (lutut menekuk, pantul kecil)."""
    T = prm.get("air_time", 0.7)
    cyc = 0.3 + T + 0.6
    u = t % cyc
    rest = _plant(POSES["berdiri"])
    if u < 0.3:                                    # ancang-ancang: turun, lengan ke belakang/bawah
        k = ease_in_out(u / 0.3)
        return replace(rest, root_dy=7 * k, lean=4 * k, hand_L=(-13, 2 + 2 * k), hand_R=(13, 2 + 2 * k),
                       shrug_L=0.8 * k, shrug_R=0.8 * k, head_tilt=5 * k, expression="determinasi")
    if u < 0.3 + T:                                # di udara (lengan terayun ke atas)
        k = (u - 0.3) / T
        h = 4 * k * (1 - k)
        tuck = math.sin(k * math.pi)
        arm = ease_out(clamp(k / 0.35))
        return replace(POSES["berdiri"], root_dy=-28 * h, leg_L=(-18 * tuck - 4, 50 * tuck), leg_R=(18 * tuck + 4, -50 * tuck),
                       hand_L=(lerp(-13, -16, arm), lerp(2, -48, arm)), hand_R=(lerp(13, 16, arm), lerp(2, -48, arm)),
                       coat_flare=5 * h, coat_wind=-3 * (0.5 - k), lean=-3 * h,
                       expression="determinasi", fx=("motion_lines",) if h > 0.6 else ())
    k = (u - 0.3 - T) / 0.6                        # mendarat: redam lalu pantul pegas
    sq = math.exp(-k * 5) * math.cos(k * 9) * 8
    return replace(rest, root_dy=max(0, sq), lean=max(0, sq) * 0.6, hand_L=(-15, -8 + sq), hand_R=(15, -8 + sq),
                   head_tilt=sq * 0.5, coat_flare=max(0, sq) * 0.4, expression="yakin")


def act_point(t, dur, prm):
    k = clamp(t / 0.65)
    pre = replace(POSES["berdiri"], hand_R=(7, -9), lean=-2, shrug_R=-0.6, head_tilt=-3)
    if k < 0.35:
        p = blend_pose(POSES["berdiri"], pre, k / 0.35)
    else:
        p = blend_stagger(pre, POSES["menunjuk"], (k - 0.35) / 0.65)
    jab = math.exp(-max(0, t - 0.45) * 6) * math.sin(clamp((t - 0.45) / 0.2) * math.pi) * 2.5
    p = replace(p, hand_R=(p.hand_R[0] + jab, p.hand_R[1] - jab * 0.5))
    return _life(p, t, prm.get("seed", 0), 0.5)          # menunjuk sekali lalu ditahan (tidak menghentak berulang)


def act_think(t, dur, prm):
    p = hold("berpikir", 0.7)(t, dur, prm)
    tap = (math.sin(t * 7) > 0.6) * 0.5 if int(t / 1.7) % 2 == 0 else 0   # jari mengetuk dagu sesekali
    return replace(p, hand_R=(p.hand_R[0], p.hand_R[1] + tap),
                   look=0.55 * _steps(t, prm.get("seed", 0) + 3, 1.6, trans=0.35), look_y=-0.35)


def act_shocked(t, dur, prm):
    k = ease_back(clamp(t / 0.22), 1.6)
    p = blend_pose(POSES["berdiri"], POSES["terkejut"], k, ease=lambda x: x)
    jolt = math.exp(-t * 6)
    p = replace(p, root_dy=p.root_dy - 2.5 * jolt * (t < 0.4), shrug_L=-2.5 * jolt, shrug_R=-2.5 * jolt,
                root_dx=-2.5 * ease_out(clamp(t / 0.3)) + math.sin(t * 38) * 0.5 * jolt)
    return _life(p, t, prm.get("seed", 0), 1.4)


def act_puppeteer(t, dur, prm):
    p = hold("dalang", 0.6)(t, dur, prm)
    seed = prm.get("seed", 0)
    w1 = _steps(t, seed + 61, 0.7, trans=0.18) * 3
    w2 = _steps(t, seed + 62, 0.85, trans=0.18) * 3
    return replace(p, hand_L=(p.hand_L[0] + w1, p.hand_L[1] + w2 * 0.8),
                   hand_R=(p.hand_R[0] - w2, p.hand_R[1] + w1 * 0.8), look=0.3 * w1 / 3)


def act_wave(t, dur, prm):
    p = hold("menyapa", 0.35)(t, dur, prm)
    amp = 4 * clamp((t - 0.3) / 0.2) * (1 - 0.3 * clamp((t - 2.0) / 1.0))
    return replace(p, hand_R=(p.hand_R[0] + math.sin(t * 9) * amp, p.hand_R[1] + abs(math.cos(t * 9)) * amp * 0.25),
                   head_tilt=p.head_tilt - 4)


def act_look_around(t, dur, prm):
    seed = prm.get("seed", 0)
    p = act_idle(t, dur, prm)
    lk = _steps(t, seed + 71, 1.1, trans=0.15, jitter=0.4, ease=ease_out)
    hd = _steps(t - 0.15, seed + 71, 1.1, trans=0.45, jitter=0.4)
    return replace(p, look=lk * 0.95, head_tilt=p.head_tilt + hd * 7, lean=p.lean + hd * 1.5,
                   expression=prm.get("expression", "curiga"))


def act_nod(t, dur, prm):
    p = act_idle(t, dur, prm)
    n = sum(math.sin(clamp((t - s0) / 0.45) * math.pi) for s0 in (0.1, 0.65, 1.2) if t > s0) * 4
    return replace(p, head_tilt=p.head_tilt + n * (1 if t < 2 else 0.3), look_y=0.15,
                   expression=prm.get("expression", "tenang"))


def act_bow(t, dur, prm):
    d = max(0.1, min(dur, 1.8))
    k = clamp(t / d)
    a = ease_in_out(clamp(k / 0.4)) * (1 - ease_in_out(clamp((k - 0.6) / 0.4)))
    p = _life(replace(POSES["berdiri"], hand_L=(-6, 1), hand_R=(6, 1), expression="tenang"), t, prm.get("seed", 0), 0.4)
    return replace(p, lean=p.lean + 0, head_tilt=22 * a, root_dy=p.root_dy + 1.5 * a, look_y=a, shrug_L=0.8 * a,
                   shrug_R=0.8 * a)


def act_slash(t, dur, prm):
    """Serangan pedang (tampak samping): angkat -> tebas -> tindak lanjut, berulang."""
    f = prm.get("direction", 1)
    cyc = 1.1
    u = (t % cyc) / cyc
    if u < 0.35:
        k = ease_in_out(u / 0.35)
        hr = (lerp(10, -6, k) * f, lerp(-6, -46, k))
    elif u < 0.55:
        k = ease_out((u - 0.35) / 0.2)
        hr = (lerp(-6, 26, k) * f, lerp(-46, -14, k))
    else:
        k = (u - 0.55) / 0.45
        hr = (lerp(26, 10, k) * f, lerp(-14, -6, k))
    lunge = 6 if 0.35 < u < 0.7 else 0
    return replace(POSES["berdiri"], view="side", facing=f, hands_local=True, hand_R=hr, hand_L=(-8 * f, -10), bend_R=-f, bend_L=f,
                   leg_L=(f * 22, 0), leg_R=(-f * 18, -f * 10), lean=f * (4 + lunge), prop_R="sword",
                   root_dx=f * lunge * 0.4, expression="marah", coat_flare=3, coat_wind=-f * 2,
                   fx=("motion_lines",) if 0.35 < u < 0.6 else ())


def act_punch(t, dur, prm):
    f = prm.get("direction", 1)
    u = (t % 0.6) / 0.6
    ext = math.sin(u * math.pi) ** 2
    jab_r = (u < 0.5)
    hr = (f * (8 + 18 * ext), -24) if jab_r else (f * 8, -24)
    hl = (f * (6 + 18 * ext), -26) if not jab_r else (f * 5, -26)
    return replace(POSES["berdiri"], view="three_quarter", facing=f, hands_local=True, hand_R=hr, hand_L=hl, bend_L=1, bend_R=1,
                   leg_L=(f * 16, -f * 10), leg_R=(-f * 14, f * 8), lean=f * 6 * ext, root_dy=2,
                   expression="marah", fx=("motion_lines",) if ext > 0.6 else ())


def act_throw(t, dur, prm):
    f = prm.get("direction", 1)
    u = clamp(t / 0.9)
    if u < 0.5:
        k = ease_in_out(u / 0.5)
        hr = (lerp(10, -14, k) * f, lerp(-4, -40, k))
    else:
        k = ease_out((u - 0.5) / 0.5)
        hr = (lerp(-14, 26, k) * f, lerp(-40, -20, k))
    return replace(POSES["berdiri"], view="side", facing=f, hands_local=True, hand_R=hr, hand_L=(f * 14, -22), bend_R=-f, bend_L=f,
                   leg_L=(f * 20, 0), leg_R=(-f * 16, -f * 8), lean=f * lerp(-6, 10, u), expression="determinasi")


def act_shoot(t, dur, prm):
    """Menembak: bidik, lalu sentakan mundur + kilatan moncong singkat tiap `every` detik (default 0,8)."""
    p = hold("membidik", 0.4)(t, dur, prm)
    per = float(prm.get("every", 0.8))
    ph = ((t - 0.5) % per) / per
    kick = max(0, math.sin(ph * math.pi * 2)) * (1 if t > 0.5 else 0)
    f = prm.get("direction", 1)
    flash = t > 0.5 and (t - 0.5) % per < 0.07
    return replace(p, lean=p.lean - f * kick * 3, hand_L=(p.hand_L[0] - f * kick * 2, p.hand_L[1]),
                   prop_both="rifle_fire" if flash else p.prop_both)


def act_siaga_tombak(t, dur, prm):
    """Sikap hoplite/phalanx: perisai di depan dada, tombak dipegang di atas bahu mengarah ke depan (overhand)."""
    f = prm.get("direction", 1)
    p = hold("berdiri", 0.4)(t, dur, prm)
    k = ease_out(clamp(t / 0.5))
    br = math.sin(t * 1.7) * 0.5
    return replace(p, view="three_quarter", facing=f, hands_local=True,
                   hand_L=(f * lerp(6, 10, k), lerp(-2, -17, k) + br), hand_R=(f * lerp(8, -1, k), lerp(0, -31, k) + br),
                   bend_L=-f, bend_R=f, leg_L=(f * 10, -f * 4), leg_R=(-f * 9, f * 4), lean=f * 3 * k,
                   prop_L=prm.get("shield", "aspis"), prop_R=prm.get("item", "dory_level"),
                   expression=prm.get("expression", "fokus"))


def act_tusuk_tombak(t, dur, prm):
    """Tusukan tombak overhand berulang dari balik perisai (tiap `every` dtk)."""
    p = act_siaga_tombak(t, dur, prm)
    f = prm.get("direction", 1)
    per = float(prm.get("every", 1.4))
    u = ((t - 0.5) % per) / per if t > 0.5 else 0.0
    k = math.sin(clamp(u / 0.35) * math.pi) if u < 0.35 else 0.0          # dorong cepat, tarik kembali
    return replace(p, hand_R=(p.hand_R[0] + f * 15 * k, p.hand_R[1] + 3 * k), lean=p.lean + f * 5 * k,
                   root_dx=p.root_dx + f * 1.5 * k, expression="marah" if k > 0.3 else p.expression)


def act_angkat_perisai(t, dur, prm):
    """Bertahan: perisai diangkat menutupi badan, pedang siap di samping."""
    f = prm.get("direction", 1)
    p = hold("berdiri", 0.4)(t, dur, prm)
    k = ease_out(clamp(t / 0.45))
    return replace(p, view="three_quarter", facing=f, hands_local=True,
                   hand_L=(f * lerp(6, 11, k), lerp(-2, -19, k)), hand_R=(f * lerp(8, -3, k), lerp(0, -12, k)),
                   bend_L=-f, bend_R=-f, leg_L=(f * 12, -f * 5), leg_R=(-f * 10, f * 5), root_dy=1.5 * k,
                   prop_L=prm.get("shield", "heater_shield"), prop_R=prm.get("item", "longsword"),
                   expression=prm.get("expression", "determinasi"))


def act_memanah(t, dur, prm):
    """Memanah (tampak samping): angkat busur, tarik tali ke pipi, tahan, lepas; ulangi tiap `every` dtk."""
    f = prm.get("direction", 1)
    per = float(prm.get("every", 2.4))
    u = (t % per) / per
    draw = ease_in_out(clamp((u - 0.1) / 0.35)) if u < 0.7 else 0.0     # 0 = tali lepas, 1 = tertarik penuh
    rel = u >= 0.7
    p = replace(POSES["berdiri"], view="side", facing=f, hands_local=True,
                hand_L=(f * 22, -26), hand_R=(f * lerp(18, 2, draw) if not rel else f * -2, -27 if not rel else -24),
                bend_L=f, bend_R=f, leg_L=(f * 14, 0), leg_R=(-f * 12, 0), lean=-f * 1.5 * draw,
                prop_L=prm.get("bow", "longbow"), expression="fokus")
    return replace(p, prop_R="arrow" if not rel else None)


GAIT_CYCLE = {"stand": 1.0, "walk": 1.1, "trot": 0.72, "gallop": 0.52}


def act_berkuda(t, dur, prm):
    """Menunggang kuda (tampak samping). params: gait stand|walk|trot|gallop, horse (warna/kain pelana),
    hold: reins|lance|sword|javelin|banner|spear. Kuda tetap di tempat — perpindahan lewat cast.travel."""
    from character import HORSE_BACK, horse_bob
    f = prm.get("direction", 1)
    gait = prm.get("gait", "walk")
    ph = (t / GAIT_CYCLE.get(gait, 1.0)) % 1.0
    bob = horse_bob(gait, ph)
    hold_ = prm.get("hold", "reins")
    lean = {"stand": 1, "walk": 2, "trot": 3, "gallop": 9}.get(gait, 2) + (4 if hold_ == "lance" else 0)
    hr, hl, pr, pl, pb = (f * 10, -9), (f * 8, -8), None, None, None
    if hold_ == "lance":
        hr, pr = (f * 4, -12), "lance"
    elif hold_ == "sword":
        k = math.sin(t * 2.2) * 0.5 + 0.5
        hr, pr = (f * lerp(2, 8, k), lerp(-40, -34, k)), "longsword"
    elif hold_ in ("javelin", "spear"):
        hr, pr = (f * 2, -30), "javelin" if hold_ == "javelin" else "dory_level"
    elif hold_ == "bow":             # memanah dari atas kuda (pemanah berkuda): tarik ke pipi, lepas, ulangi
        per = float(prm.get("every", 2.0))
        u = (t % per) / per
        draw = ease_in_out(clamp((u - 0.1) / 0.4)) if u < 0.7 else 0.0
        hl, pl = (f * 21, -27), prm.get("bow", "bow")
        hr, pr = (f * lerp(17, 2, draw), -28), ("arrow" if u < 0.7 else None)
    elif hold_ == "banner":
        hr, pr = (f * 7, -30), prm.get("item", "flag_merah_putih")
    if prm.get("shield") and hold_ != "bow":
        hl, pl = (f * 9, -14), prm["shield"]
    if gait != "stand":            # tangan pemegang kekang mengikuti anggukan kepala kuda; pinggul berayun
        nod = math.sin(ph * 4 * math.pi) * {"walk": 1.6, "trot": 1.2, "gallop": 2.2}.get(gait, 1.0)
        if hold_ == "reins":
            hr = (hr[0] + f * nod, hr[1] + nod * 0.4)
        hl = (hl[0] + f * nod, hl[1] + nod * 0.4)
    p = replace(POSES["berdiri"], view="side", facing=f, hands_local=True, hand_R=hr, hand_L=hl, bend_R=-f, bend_L=-f,
                leg_L=(f * 38, -f * 52), leg_R=(f * 42, -f * 56), root_dy=FOOT_Y - HORSE_BACK + 1 + bob,
                lean=f * lean, seat="horse", mount_phase=ph, mount_gait=gait, mount_style=prm.get("horse", "bay"),
                prop_R=pr, prop_L=pl, prop_both=pb, head_tilt=-0.8 * bob,
                expression=prm.get("expression", "determinasi" if gait == "gallop" else "fokus"),
                coat_wind=-f * (4 if gait == "gallop" else 1.5), coat_flare=3 if gait == "gallop" else 1)
    return p


def act_duel(t, dur, prm):
    """Duel senjata 1 lawan 1 (interaksi, butuh partner_dx). Bergantian: serang (angkat -> tebas -> kembali) lalu
    menangkis. lead=True menyerang lebih dulu. Percikan benturan hanya pada saat bilah bertemu."""
    f = prm.get("direction", 1)
    cyc = float(prm.get("every", 1.8))
    off = 0.0 if prm.get("lead", True) else 0.5
    u = ((t + off * cyc) / cyc) % 1.0
    gap = abs(float(prm.get("partner_dx", 40 * f)))
    reach = clamp((gap - 54) * 0.5, 0, 8)             # langkah masuk agar bilah bertemu di tengah
    item, shield = prm.get("item", "longsword"), prm.get("shield")
    base = replace(POSES["berdiri"], view="side", facing=f, hands_local=True, bend_R=-f, bend_L=-f,
                   leg_L=(f * 16, -f * 4), leg_R=(-f * 13, f * 6), prop_R=item, prop_L=shield, root_dy=1.5)
    clash = False
    if u < 0.5:                                       # menyerang
        k = u / 0.5
        if k < 0.4:
            q = ease_in_out(k / 0.4)
            hr = (f * lerp(8, -10, q), lerp(-18, -40, q))
            dx = reach * 0.2 * q
        elif k < 0.6:
            q = ease_out((k - 0.4) / 0.2)
            hr = (f * lerp(-10, 24, q), lerp(-40, -22, q))
            dx = reach * lerp(0.2, 1.0, q)
            clash = q > 0.85
        else:
            q = ease_in_out((k - 0.6) / 0.4)
            hr = (f * lerp(24, 8, q), lerp(-22, -18, q))
            dx = reach * (1 - q)
        p = replace(base, hand_R=hr, hand_L=(f * 9, -16) if shield else (f * -6, -10), root_dx=f * dx,
                    lean=f * (2 + 6 * (dx / max(reach, 1e-3) if reach else 0)), expression="marah")
    else:                                             # bertahan / menangkis
        k = (u - 0.5) / 0.5
        guard = math.sin(clamp(k / 0.5) * math.pi) if k < 0.5 else 0.0
        hr = (f * lerp(8, 15, guard), lerp(-18, -30, guard))
        p = replace(base, hand_R=hr, hand_L=(f * lerp(9, 12, guard), lerp(-16, -22, guard)) if shield else (f * -6, -10),
                    lean=-f * 4 * guard, root_dx=-f * 2 * guard, expression="determinasi")
    if clash:
        p = replace(p, fx=("clash",))
    return p


def act_kereta_perang(t, dur, prm):
    """Berdiri di kereta perang (Mesir) yang ditarik 2 kuda. params: gait, role: archer|driver|spear,
    vehicle: true (gambar kereta) / false (penumpang ke-2 tanpa menggambar kereta lagi)."""
    from character import CHARIOT_FLOOR
    f = prm.get("direction", 1)
    gait = prm.get("gait", "gallop")
    ph = (t / GAIT_CYCLE.get(gait, 1.0)) % 1.0
    jolt = math.sin(ph * 4 * math.pi) * (0.8 if gait != "stand" else 0)
    role = prm.get("role", "archer")
    p = replace(POSES["berdiri"], view="side", facing=f, hands_local=True, bend_L=-f, bend_R=-f,
                root_dy=-CHARIOT_FLOOR + jolt, leg_L=(f * 8, 0), leg_R=(-f * 8, 0), lean=f * 3,
                seat="chariot" if prm.get("vehicle", True) else None, mount_phase=ph, mount_gait=gait,
                mount_style=prm.get("style", "egypt"), expression=prm.get("expression", "fokus"))
    if role == "driver":
        nod = math.sin(ph * 4 * math.pi) * 1.2
        return replace(p, hand_R=(f * 14 + nod, -12), hand_L=(f * 12 + nod, -10), lean=f * 6)
    if role == "spear":
        return replace(p, hand_R=(f * -1, -31), hand_L=(f * 10, -16), prop_R="dory_level")
    per = float(prm.get("every", 2.2))                      # pemanah: tarik-lepas berulang
    u = (t % per) / per
    draw = ease_in_out(clamp((u - 0.1) / 0.4)) if u < 0.7 else 0.0
    return replace(p, hand_L=(f * 21, -27), hand_R=(f * lerp(17, 2, draw), -28), prop_L=prm.get("bow", "bow"),
                   prop_R="arrow" if u < 0.7 else None, lean=f * 1)


def act_gajah_perang(t, dur, prm):
    """Menunggang gajah perang (pawang/prajurit di punggung). params: gait stand|walk, hold: goad|spear|bow."""
    from character import ELEPHANT_BACK
    f = prm.get("direction", 1)
    gait = prm.get("gait", "walk")
    ph = (t / {"stand": 1.0, "walk": 1.6}.get(gait, 1.6)) % 1.0
    sway = math.sin(ph * 2 * math.pi) * (2.0 if gait != "stand" else 0)      # penunggang berayun mengikuti langkah gajah
    hold_ = prm.get("hold", "spear")
    p = replace(POSES["berdiri"], view="side", facing=f, hands_local=True, bend_L=-f, bend_R=-f,
                leg_L=(f * 40, -f * 54), leg_R=(f * 44, -f * 58), root_dy=FOOT_Y - ELEPHANT_BACK + 1 + abs(sway) * 0.6,
                lean=f * 2 + sway, seat="elephant" if prm.get("vehicle", True) else None, mount_phase=ph, mount_gait=gait,
                mount_style=prm.get("style", "maurya"), expression=prm.get("expression", "fokus"))
    if hold_ == "bow":
        return replace(p, hand_L=(f * 21, -27), hand_R=(f * 4, -28), prop_L="bow", prop_R="arrow")
    if hold_ == "goad":
        return replace(p, hand_R=(f * 12 + sway, -14), hand_L=(f * 8, -9), prop_R="staff")
    return replace(p, hand_R=(f * (-1 + sway * 0.8), -31 + sway * 0.5), hand_L=(f * (9 + sway), -12 + sway * 0.4),
                   prop_R="dory_level")


def act_serbu(t, dur, prm):
    """Menyerbu: lari dengan senjata panjang (default bambu runcing) teracung ke depan dengan dua tangan."""
    p = act_walk(t, dur, dict(prm, expression=prm.get("expression", "marah")), run=True)
    f = prm.get("direction", 1)
    ph = (t / prm.get("cycle", 0.64)) % 1.0
    bob = math.sin(4 * math.pi * ph) * 1.2
    return replace(p, hand_L=(f * 17, -25 + bob), hand_R=(f * 5, -17 + bob * 0.6), bend_L=-f, bend_R=-f,
                   prop_both=prm.get("item", "bamboo_spear"), shrug_L=0, shrug_R=0)


def act_kibar_bendera(t, dur, prm):
    """Mengibarkan bendera merah putih: tiang dipegang dua tangan, diangkat tinggi; bisa sambil lari (run: true)."""
    f = prm.get("direction", 1)
    if prm.get("run"):
        p = act_walk(t, dur, prm, run=True)
    else:
        p = replace(hold("berdiri", 0.3)(t, dur, prm), view="three_quarter", facing=f, hands_local=True)
    k = clamp(t / 0.5)
    sway = math.sin(t * 2.4) * 1.6 * k
    return replace(p, hand_R=(f * lerp(9, 17, k) + sway, lerp(-6, -40, ease_out(k))),
                   hand_L=(f * lerp(7, 15, k) + sway * 0.6, lerp(0, -27, ease_out(k))), bend_L=-f, bend_R=-f,
                   prop_R=prm.get("item", "flag_merah_putih"), expression=prm.get("expression", "determinasi"))


def act_dodge(t, dur, prm):
    f = prm.get("direction", 1)
    cyc = float(prm.get("every", 1.8))                     # menghindar berulang (serangan beruntun)
    k = math.sin(clamp((t % cyc) / 0.7) * math.pi)
    return replace(POSES["berdiri"], view="three_quarter", facing=f, hands_local=True, lean=-f * 22 * k, root_dx=-f * 10 * k,
                   root_dy=6 * k, leg_L=(-f * 26 * k, f * 30 * k), leg_R=(f * 18 * k, -f * 20 * k),
                   hand_L=(-f * 14, -30), hand_R=(f * 10, -34), expression="terkejut" if k > 0.2 else "serius",
                   coat_wind=f * 4 * k, coat_flare=3 * k, fx=("motion_lines",) if k > 0.3 else ())


def act_fall(t, dur, prm):
    f = prm.get("direction", 1)
    k = ease_in_out(clamp(t / 0.9))
    return replace(POSES["berdiri"], body_rot=-f * 88 * k, hand_L=(-16, -20 * k), hand_R=(16, -24 * k),
                   leg_L=(-8, 20 * k), leg_R=(10, 0), expression="kalah" if k > 0.6 else "terkejut",
                   eye_open=1 - 0.3 * k)


def act_rise(t, dur, prm):
    k = clamp(t / 1.4)
    return blend_pose(POSES["putus_asa"], replace(POSES["kepal_atas"], expression="determinasi"), k)


def act_power(t, dur, prm):
    p = hold("kekuatan", 0.5)(t, dur, prm)
    return replace(p, coat_wind=math.sin(t * 6) * 3, coat_flare=3 + math.sin(t * 4))



# ------------------------------------------------------------- gerak berulang bermakna per pose
def _pulse(t, seed, period, width=0.45, jitter=0.5):
    """Denyut 0..1 berselang tidak seragam (mis. menghentak, membalik halaman, mengangguk)."""
    i, t0 = _segment(t, seed, period, jitter)
    d = t - t0
    return math.sin(clamp(d / width) * math.pi) if d < width else 0.0


def _hands(p, dl=(0, 0), dr=(0, 0), k=1.0):
    return replace(p, hand_L=(p.hand_L[0] + dl[0] * k, p.hand_L[1] + dl[1] * k),
                   hand_R=(p.hand_R[0] + dr[0] * k, p.hand_R[1] + dr[1] * k))


def _lp_stand(p, t, s, k, f):        # sesekali merapikan kerah/jas + lirik
    a = _pulse(t, s + 101, 3.2, 0.9)
    return replace(_hands(p, dr=(-5 * a, -12 * a), k=k), head_tilt=p.head_tilt - 3 * a * k)


def _lp_pocket(p, t, s, k, f):
    a = _pulse(t, s + 102, 3.6, 0.6)
    return replace(p, shrug_L=p.shrug_L - 1.2 * a * k, shrug_R=p.shrug_R - 1.2 * a * k,
                   look=clamp(p.look + 0.6 * _steps(t, s + 103, 2.2, trans=0.2) * k, -1, 1))


def _lp_crossed(p, t, s, k, f):      # jari mengetuk lengan, sesekali menghela napas
    tap = max(0.0, math.sin(t * 9)) * (1 if int(t / 2.3) % 2 == 0 else 0)
    sigh = _pulse(t, s + 104, 5.0, 1.2)
    return replace(_hands(p, dr=(0.4 * tap, -1.8 * tap), k=k), shrug_L=p.shrug_L - 1.8 * sigh * k,
                   shrug_R=p.shrug_R - 1.8 * sigh * k, head_tilt=p.head_tilt + 4 * sigh * k,
                   look=clamp(p.look + 0.5 * _steps(t, s + 132, 2.8, trans=0.25) * k, -1, 1))


def _lp_think(p, t, s, k, f):
    tap = (math.sin(t * 7) > 0.6) * 0.8 if int(t / 1.7) % 2 == 0 else 0
    return replace(_hands(p, dr=(0, tap), k=k), look=0.55 * _steps(t, s + 3, 1.6, trans=0.35) * k,
                   look_y=-0.35, head_tilt=p.head_tilt + 3 * _steps(t, s + 5, 2.4, trans=0.6) * k)


def _lp_present(p, t, s, k, f):      # menyapu arah slide/objek
    sw = math.sin(t * 2 * math.pi / 3.2)
    return replace(_hands(p, dr=(4 * sw, -3 * abs(sw)), k=k), look=clamp(p.look + 0.4 * sw * k, -1, 1))


def _lp_gesture(p, t, s, k, f):      # pose bicara tanpa suara: gestur ketukan pelan
    a = _steps(t, s + 106, 1.3, trans=0.3)
    b = _steps(t, s + 107, 1.5, trans=0.3)
    return replace(_hands(p, dl=(2 * b, 3 * a), dr=(4 * a, 4 * b), k=k),
                   head_tilt=p.head_tilt + 2.5 * _pulse(t, s + 108, 1.2, 0.4) * k)


def _lp_point(p, t, s, k, f):
    j = _pulse(t, s + 109, 1.6, 0.35)
    return replace(_hands(p, dr=(4 * j, -2 * j), k=k), lean=p.lean + 2 * j * k)


def _lp_wave(p, t, s, k, f):
    amp = 4 * k
    return replace(p, hand_R=(p.hand_R[0] + math.sin(t * 9) * amp, p.hand_R[1] + abs(math.cos(t * 9)) * amp * 0.25))


def _lp_offer(p, t, s, k, f):
    a = math.sin(t * 2 * math.pi / 2.6)
    return replace(_hands(p, dl=(0, 1.5 * a), dr=(3 * a, -1.5 * a), k=k), lean=p.lean + 1.5 * a * k)


def _lp_tremble(p, t, s, k, f):
    j = math.sin(t * 31) * 0.9 + math.sin(t * 23 + 1) * 0.6
    return replace(_hands(p, dl=(j, j * 0.5), dr=(-j, j * 0.5), k=k),
                   look=clamp(0.8 * _steps(t, s + 110, 0.7, trans=0.1), -1, 1) * k, shrug_L=p.shrug_L - 0.6 * abs(j),
                   shrug_R=p.shrug_R - 0.6 * abs(j))


def _lp_gasp(p, t, s, k, f):
    b = math.sin(t * 2 * math.pi / 0.9)
    return replace(p, shrug_L=p.shrug_L - 1.2 * b * k, shrug_R=p.shrug_R - 1.2 * b * k, root_dy=p.root_dy + 0.4 * b * k)


def _lp_pump(p, t, s, k, f):
    a = _pulse(t, s + 111, 1.1, 0.4)
    return replace(_hands(p, dl=(0, -6 * a), dr=(0, -6 * a), k=k), root_dy=p.root_dy - 1.2 * a * k)


def _lp_threat(p, t, s, k, f):
    a = _pulse(t, s + 112, 1.8, 0.5)
    wag = math.sin(t * 10) * 2 * (1 if int(t / 1.8) % 2 else 0)
    return replace(_hands(p, dr=(wag + 3 * a, -2 * a), k=k), lean=p.lean + 4 * a * k)


def _lp_puppet(p, t, s, k, f):
    w1 = _steps(t, s + 61, 0.7, trans=0.18) * 3
    w2 = _steps(t, s + 62, 0.85, trans=0.18) * 3
    return replace(_hands(p, dl=(w1, w2 * 0.8), dr=(-w2, w1 * 0.8), k=k), look=0.3 * w1 / 3)


def _lp_power(p, t, s, k, f):
    a = _pulse(t, s + 113, 1.4, 0.6)
    return replace(_hands(p, dr=(2 * a, -3 * a), k=k), coat_wind=math.sin(t * 6) * 3, coat_flare=3 + 2 * a,
                   root_dy=p.root_dy - a * k)


def _lp_read(p, t, s, k, f):         # mata menyusuri baris + membalik halaman tiap ±4 dtk
    line = ((t * 0.9) % 1.0) * 2 - 1
    flip = _pulse(t, s + 114, 4.0, 0.7, 0.3)
    return replace(_hands(p, dr=(-6 * flip, -4 * flip), k=k), look=0.35 * line * k,
                   head_tilt=p.head_tilt + 1.5 * line * k, look_y=0.7)


def _lp_write(p, t, s, k, f):
    zz = math.sin(t * 14) * 1.4
    adv = ((t * 0.6) % 1.0) * 3 - 1.5
    return replace(_hands(p, dr=(adv, zz), k=k), look=0.2 * adv / 1.5 * k)


def _lp_type(p, t, s, k, f):
    a, b = max(0, math.sin(t * 17)), max(0, math.sin(t * 17 + 2.1))
    return replace(_hands(p, dl=(0.4 * b, -1.8 * a), dr=(-0.4 * a, -1.8 * b), k=k),
                   head_tilt=p.head_tilt + 1.5 * _steps(t, s + 115, 2.0, trans=0.4) * k)


def _lp_swipe(p, t, s, k, f):
    a = _pulse(t, s + 116, 1.5, 0.35)
    return _hands(p, dr=(5 * a, -1 * a), k=k)


def _lp_phone(p, t, s, k, f):
    n = _pulse(t, s + 117, 1.4, 0.5)
    g = _steps(t, s + 118, 1.6, trans=0.3)
    return replace(_hands(p, dl=(4 * g, -8 * abs(g)), k=k), head_tilt=p.head_tilt + 3 * n * k,
                   look=0.4 * _steps(t, s + 119, 2.5, trans=0.3) * k)


def _lp_holo(p, t, s, k, f):
    a = t * 1.7
    return _hands(p, dr=(2.5 * math.cos(a), 2.5 * math.sin(a)), k=k)


def _lp_chess(p, t, s, k, f):        # memutar bidak & menatapnya, lalu ke penonton
    a = math.sin(t * 2.2)
    lk = _steps(t, s + 120, 2.4, trans=0.4)
    return replace(_hands(p, dr=(3.0 * a, -2.0 * abs(a)), k=k), look=clamp(0.6 * (lk > 0) * k, -1, 1),
                   head_tilt=p.head_tilt + 2.5 * (lk > 0) * k)


def _lp_megaphone(p, t, s, k, f):
    a = _pulse(t, s + 121, 1.3, 0.6)
    return replace(_hands(p, dl=(0, -1.5 * a), dr=(0, -1.5 * a), k=k), lean=p.lean + 4 * a * k,
                   shrug_L=p.shrug_L - a * k, shrug_R=p.shrug_R - a * k)


def _lp_mic(p, t, s, k, f):
    g = _steps(t, s + 122, 1.4, trans=0.3)
    return replace(_hands(p, dl=(3 * g, -9 * abs(g)), dr=(0.6 * math.sin(t * 3), 0), k=k),
                   head_tilt=p.head_tilt + 2 * _pulse(t, s + 123, 1.1, 0.4) * k)


def _lp_sob(p, t, s, k, f):
    sob = max(0.0, math.sin(t * 7)) * (1 if int(t / 1.6) % 2 == 0 else 0.3)
    return replace(p, shrug_L=p.shrug_L - 1.4 * sob * k, shrug_R=p.shrug_R - 1.4 * sob * k,
                   head_tilt=p.head_tilt + 2 * sob * k)


def _lp_deep_breath(p, t, s, k, f):
    b = math.sin(t * 2 * math.pi / 5.0)
    return replace(p, shrug_L=p.shrug_L - 1.0 * b * k, shrug_R=p.shrug_R - 1.0 * b * k,
                   head_tilt=p.head_tilt - 2 * b * k, root_dy=p.root_dy - 0.4 * b * k)


def _lp_seated(p, t, s, k, f):
    g = _steps(t, s + 124, 1.8, trans=0.35)
    return replace(_hands(p, dr=(2.5 * g, -5 * abs(g)), k=k), lean=p.lean + 2 * g * k,
                   look=clamp(p.look + 0.4 * _steps(t, s + 125, 2.6, trans=0.3) * k, -1, 1))


def _lp_drum(p, t, s, k, f):         # mengetuk sandaran tangan
    tap = max(0.0, math.sin(t * 11)) * (1 if int(t / 2.0) % 2 == 0 else 0)
    return replace(_hands(p, dl=(0, -1.6 * tap), k=k), head_tilt=p.head_tilt + 3 * _steps(t, s + 126, 2.5, trans=0.5) * k,
                   look=clamp(p.look + 0.5 * _steps(t, s + 133, 3.0, trans=0.3) * k, -1, 1))


def _lp_aim(p, t, s, k, f):
    return _hands(p, dl=(0.6 * math.sin(t * 1.3), 0.5 * math.sin(t * 1.7)),
                  dr=(0.6 * math.sin(t * 1.3), 0.5 * math.sin(t * 1.7)), k=k)


def _lp_brace(p, t, s, k, f):
    a = _pulse(t, s + 127, 1.5, 0.35)
    return replace(_hands(p, dl=(-2 * f * a, 1 * a), k=k), root_dy=p.root_dy + 1.0 * a * k)


# Gerak berulang HANYA untuk pose yang memang aktivitas/reaksi yang bergerak (mengetik, menulis, membaca, melambai,
# gemetar, terisak, napas). Pose sikap (bersilang, menunjuk, berkacak, memegang benda, duduk) = tangan diam natural.
LOOPS = {
    "menyapa": _lp_wave, "membaca": _lp_read, "menulis": _lp_write, "tablet": _lp_swipe, "laptop": _lp_type,
    "hologram": _lp_holo, "dalang": _lp_puppet, "menyerah": _lp_tremble, "panik": _lp_tremble,
    "terkejut": _lp_gasp, "putus_asa": _lp_sob, "bersila": _lp_deep_breath, "menunduk": _lp_deep_breath,
    "berlutut": _lp_gasp, "kekuatan": _lp_power,
}


# ------------------------------------------------------------- aksi tambahan (gerak manusia dasar)
def _trans(a_name, b_name, dur_in=0.9, delay=0.2):
    """Transisi pose A -> B (duduk, berdiri, berlutut) lalu hidup di pose B."""
    def act(t, dur, prm):
        f = prm.get("direction", 1)
        a, b = _get_pose(a_name, f), _get_pose(b_name, f)
        if b.view != "front" and a.view == "front":
            a = replace(a, view=b.view, facing=f, hands_local=b.hands_local)
        k = ease_in_out(clamp((t - delay) / dur_in))
        p = blend_stagger(a, b, k)
        p = _life(p, t, prm.get("seed", 0), 0.6)
        loop = LOOPS.get(b_name)
        if loop and k >= 1:
            p = loop(p, t, prm.get("seed", 0), clamp((t - delay - dur_in) / 0.5), f)
        return p
    return act


def act_turn(t, dur, prm):
    """Berbalik badan: depan -> 3/4 -> samping (-> belakang bila to=back), sedikit turun saat memutar."""
    f = prm.get("direction", 1)
    seq = ["front", "three_quarter", "side"] + (["back"] if prm.get("to") == "back" else [])
    k = clamp((t - 0.2) / 0.9)
    i = min(len(seq) - 1, int(k * (len(seq) - 1) + 0.5))
    dip = math.sin(k * math.pi) * 0.8
    p = _life(replace(POSES["berdiri"], view=seq[i], facing=f, root_dy=dip, hands_local=seq[i] != "front",
                      hand_L=(-11, -2) if seq[i] == "front" else (f * 1.0, 0.5),
                      hand_R=(11, -2) if seq[i] == "front" else (f * 1.0, 0.5),
                      bend_L=-1 if seq[i] == "front" else -f, bend_R=1 if seq[i] == "front" else -f),
              t, prm.get("seed", 0), 0.7)
    return replace(p, look=f * 0.5 * (i > 0))


def act_clap(t, dur, prm):
    u = (t * 2.6) % 1.0
    c = math.sin(u * math.pi) ** 2
    p = _life(replace(POSES["berdiri"], expression=prm.get("expression", "senang")), t, prm.get("seed", 0), 0.6)
    return replace(p, hand_L=(-9 + 6.5 * c, -19), hand_R=(9 - 6.5 * c, -19), bend_L=1, bend_R=-1,
                   head_tilt=p.head_tilt + 1.5 * c)


def act_shrug(t, dur, prm):
    a = _pulse(t + 0.6, prm.get("seed", 0) + 130, 1.8, 0.9, 0.2)
    p = _life(replace(POSES["berdiri"], expression=prm.get("expression", "bingung")), t, prm.get("seed", 0), 0.6)
    return replace(p, hand_L=(-11 - 4 * a, -2 - 9 * a), hand_R=(11 + 4 * a, -2 - 9 * a), shrug_L=-2.2 * a,
                   shrug_R=-2.2 * a, head_tilt=p.head_tilt - 5 * a)


def act_facepalm(t, dur, prm):
    k = ease_back(clamp((t - 0.15) / 0.45), 1.1)
    p = _life(replace(POSES["berdiri"], expression=prm.get("expression", "frustrasi")), t, prm.get("seed", 0), 0.5)
    sh = math.sin(t * 3) * 1.5 * k                             # menggeleng pelan
    drag = _pulse(t, prm.get("seed", 0) + 134, 2.6, 1.1, 0.3) * k   # mengusap wajah ke bawah, sesekali
    sigh = _pulse(t + 1.0, prm.get("seed", 0) + 135, 3.4, 1.2, 0.3) * k
    return replace(p, hand_R=(lerp(11, -1, k) + 1.5 * drag, lerp(-2, -36, k) + 6 * drag), bend_R=-1,
                   head_tilt=p.head_tilt + 9 * k + sh, lean=p.lean + 2 * k,
                   shrug_L=-0.8 * k - 1.5 * sigh, shrug_R=-0.8 * k - 1.5 * sigh)


def act_shake_head(t, dur, prm):
    p = act_idle(t, dur, prm)
    a = math.sin(t * 2 * math.pi * 1.6) * (1 - 0.5 * clamp((t - 1.5) / 1.5))
    return replace(p, look=0.9 * a, head_tilt=p.head_tilt + 3 * a, expression=prm.get("expression", "skeptis"))


def act_celebrate(t, dur, prm):
    hop = abs(math.sin(t * math.pi * 1.6))
    p = _life(replace(POSES["mengangkat"], expression=prm.get("expression", "bahagia")), t, prm.get("seed", 0), 0.6)
    w = math.sin(t * 2 * math.pi * 1.6)
    return replace(p, root_dy=p.root_dy - 4 * hop, hand_L=(p.hand_L[0] - 2 * w, p.hand_L[1] - 3 * hop),
                   hand_R=(p.hand_R[0] + 2 * w, p.hand_R[1] - 3 * hop), coat_flare=2 + 2 * hop)


def act_drink(t, dur, prm):
    a = _pulse(t, prm.get("seed", 0) + 131, 3.2, 1.4, 0.3)
    p = _life(replace(POSES["berdiri"], prop_R="teacup", expression=prm.get("expression", "tenang")), t,
              prm.get("seed", 0), 0.6)
    return replace(p, hand_R=(lerp(9, 3, a), lerp(-14, -33, a)), bend_R=-1, head_tilt=p.head_tilt - 6 * a,
                   hand_L=(-11, -2))


def act_cry(t, dur, prm):
    k = ease_in_out(clamp(t / 0.6))
    p = _life(replace(POSES["berdiri"], expression="menangis"), t, prm.get("seed", 0), 0.5)
    p = replace(p, hand_L=(lerp(-11, -4, k), lerp(-2, -34, k)), hand_R=(lerp(11, 4, k), lerp(-2, -34, k)),
                bend_L=1, bend_R=-1, head_tilt=p.head_tilt + 12 * k, look_y=0.8)
    return _lp_sob(p, t, prm.get("seed", 0), k, 1)


def _shift_walk(p, dx):
    return replace(p, root_dx=p.root_dx - dx,
                   foot_L=(p.foot_L[0] - dx, p.foot_L[1]) if p.foot_L else None,
                   foot_R=(p.foot_R[0] - dx, p.foot_R[1]) if p.foot_R else None)


def act_walk_in(t, dur, prm):
    """Masuk dari tepi bingkai, berhenti di panggung, lalu menghadap penonton."""
    stop = float(prm.get("stop_at", min(2.2, dur * 0.55)))
    q = dict(prm, stop_at=stop)
    p = act_walk(t, dur, q)
    shift = act_walk(stop, dur, dict(prm, stop_at=None)).root_dx
    p = _shift_walk(p, shift)
    if t > stop + 0.5:
        front = act_idle(t, dur, prm)
        p = blend_stagger(p, front, clamp((t - stop - 0.5) / 0.6))
    return p


def act_walk_out(t, dur, prm):
    """Diam sejenak, berbalik ke samping, lalu berjalan keluar bingkai."""
    start = float(prm.get("start_at", 0.6))
    if t < start:
        return act_idle(t, dur, prm)
    p = act_walk(t - start, dur, dict(prm, stop_at=None))
    return blend_stagger(act_idle(t, dur, prm), p, clamp((t - start) / 0.35))


def act_pace(t, dur, prm):
    """Mondar-mandir: berjalan beberapa langkah, berbalik, kembali (gelisah/berpikir)."""
    leg = float(prm.get("leg", 2.4))
    i = int(t // leg)
    tl = t - i * leg
    f = 1 if i % 2 == 0 else -1
    p = act_walk(tl, leg, dict(prm, direction=f, stop_at=None, speed=prm.get("speed", 24.0)))
    span = act_walk(leg, leg, dict(prm, direction=1, stop_at=None, speed=prm.get("speed", 24.0))).root_dx
    base = 0.0 if f > 0 else span
    p = _shift_walk(p, -base + span / 2)
    turn = clamp(1 - tl / 0.25)
    return replace(p, expression=prm.get("expression", "berpikir"), lean=p.lean * (1 - 0.5 * turn))


EXTRA_ACTIONS = {
    "turn": act_turn, "berbalik": act_turn,
    "sit_down": _trans("berdiri", "duduk"), "duduk_turun": _trans("berdiri", "duduk"),
    "stand_up": _trans("duduk", "berdiri"), "berdiri_naik": _trans("duduk", "berdiri"),
    "kneel_down": _trans("berdiri", "berlutut"), "berlutut_turun": _trans("berdiri", "berlutut"),
    "clap": act_clap, "tepuk_tangan": act_clap, "shrug": act_shrug, "angkat_bahu": act_shrug,
    "facepalm": act_facepalm, "tepuk_dahi": act_facepalm, "shake_head": act_shake_head, "menggeleng": act_shake_head,
    "celebrate": act_celebrate, "bersorak": act_celebrate, "type": hold("laptop"), "mengetik": hold("laptop"),
    "drink": act_drink, "minum": act_drink, "cry": act_cry, "menangis": act_cry,
    "walk_in": act_walk_in, "masuk": act_walk_in, "walk_out": act_walk_out, "keluar": act_walk_out,
    "pace": act_pace, "mondar_mandir": act_pace,
}


ACTIONS = {
    "idle": act_idle, "talk": act_talk, "explain": act_talk,
    "walk": act_walk, "run": lambda t, d, p: act_walk(t, d, p, run=True),
    "jump": act_jump, "point": act_point, "think": act_think, "shocked": act_shocked,
    "puppeteer": act_puppeteer, "wave": act_wave, "look_around": act_look_around, "nod": act_nod,
    "bow": act_bow, "slash": act_slash, "punch": act_punch, "throw": act_throw, "shoot": act_shoot,
    "dodge": act_dodge, "fall": act_fall, "rise": act_rise, "power": act_power,
    "still": act_still, "diam": act_still,
    "serbu": act_serbu, "charge": act_serbu, "kibar_bendera": act_kibar_bendera, "wave_flag": act_kibar_bendera,
    "tembak": act_shoot,
    "siaga_tombak": act_siaga_tombak, "phalanx": act_siaga_tombak, "tusuk_tombak": act_tusuk_tombak,
    "spear_thrust": act_tusuk_tombak, "angkat_perisai": act_angkat_perisai, "shield_up": act_angkat_perisai,
    "memanah": act_memanah, "draw_bow": act_memanah,
    "berkuda": act_berkuda, "ride": act_berkuda, "kereta_perang": act_kereta_perang, "chariot": act_kereta_perang,
    "gajah_perang": act_gajah_perang, "war_elephant": act_gajah_perang, "duel": act_duel, "duel_pedang": act_duel, "adu_pedang": act_duel,
    "serbu_berkuda": lambda t, d, p: act_berkuda(t, d, dict(p, gait=p.get("gait", "gallop"), hold=p.get("hold", "lance"))),
    "cavalry_charge": lambda t, d, p: act_berkuda(t, d, dict(p, gait=p.get("gait", "gallop"), hold=p.get("hold", "lance"))),
}
for _name in list(POSES) + list(SIDE_POSES):      # setiap pose juga bisa dipakai sebagai aksi "tahan"
    ACTIONS.setdefault(_name, hold(_name))
ACTIONS.update(EXTRA_ACTIONS)


def _raw(action: str, t: float, dur: float, params: dict) -> Pose:
    fn = ACTIONS.get(action)
    if fn is None:
        raise KeyError(f"Aksi tidak dikenal: {action}. Tersedia: {sorted(ACTIONS)}")
    return fn(t, dur, params)


REST_HANDS = {"berdiri", "berdiri_tegak", "tangan_saku", "bersandar", "berkacak", "berbicara", "menjelaskan",
              "presentasi", "terbuka", "negosiasi", "memberi"}


def _perf(action: str, t: float, dur: float, params: dict) -> Pose:
    """Aksi + performa dari suara: pembicara bergestur mengikuti kata; pendengar bereaksi."""
    from perform import listener_pose, speaker_pose
    if params.get("words"):
        if action in ("talk", "explain", "idle"):
            base = act_idle(t, dur, dict(params, mood=params.get("mood", "percaya_diri")))
            p = speaker_pose(base, t, params)
        else:
            p = _raw(action, t, dur, params)
            tgt = POSES.get(action)
            if tgt is not None and action in REST_HANDS:
                busy = (True, False)                         # satu tangan bergestur, satu santai
            elif tgt is not None:
                busy = (bool(tgt.prop_L or tgt.prop_both), bool(tgt.prop_R or tgt.prop_both))
                if not (tgt.prop_L or tgt.prop_R or tgt.prop_both):
                    busy = (True, True)                      # pose bermakna (menyilang, dalang…): hanya kepala/badan
            elif action == "point":
                busy = (False, True)
            elif action in ("talk_to", "bicara_ke"):
                busy = (True, False)                         # percakapan: tangan dekat lawan bicara bergestur
            else:
                busy = (True, True)
            p = speaker_pose(p, t, params, busy)
        return _bibir(p, t, params)
    p = _raw(action, t, dur, params)
    if params.get("listen"):
        p = listener_pose(p, t, params)
    return p


# aksi prosedural yang amplitudonya mengikuti takaran gerak (energi); gerak fisik (jalan, lari, lompat,
# jatuh, transisi duduk/berdiri, laga) TIDAK diredam karena besarnya ditentukan tubuh, bukan emosi
ENERGY_SCALED = {"clap", "tepuk_tangan", "shrug", "angkat_bahu", "celebrate", "bersorak", "wave", "look_around", "nod",
                 "shake_head", "menggeleng", "cry", "menangis", "drink", "minum", "facepalm", "tepuk_dahi",
                 "puppeteer", "power", "think", "explain", "talk"}


def _energy_scale(action, t, dur, params, p):
    e = params.get("energy")
    if e is None or action not in ENERGY_SCALED or params.get("words"):
        return p
    k = 0.4 + 0.6 * clamp(e)
    if k >= 0.999:
        return p
    ref = _perf(action, min(t, 0.8), dur, params)
    mix = lambda a, b: a + (b - a) * k
    return replace(p, hand_L=(mix(ref.hand_L[0], p.hand_L[0]), mix(ref.hand_L[1], p.hand_L[1])),
                   hand_R=(mix(ref.hand_R[0], p.hand_R[0]), mix(ref.hand_R[1], p.hand_R[1])),
                   head_tilt=mix(ref.head_tilt, p.head_tilt), lean=mix(ref.lean, p.lean), look=mix(ref.look, p.look),
                   shrug_L=mix(ref.shrug_L, p.shrug_L), shrug_R=mix(ref.shrug_R, p.shrug_R),
                   root_dy=mix(ref.root_dy, p.root_dy))


def pose_at(action: str, t: float, dur: float, params: dict | None = None) -> Pose:
    """Pose pada waktu t. Menambahkan gerak sekunder (follow-through) dari kecepatan & percepatan badan:
    mantel berkibar ke belakang, kepala & tangan sedikit tertinggal saat badan bergerak/berhenti."""
    params = dict(params or {})
    p = _energy_scale(action, t, dur, params, _perf(action, t, dur, params))
    if params.get("secondary", True):
        dt = 1 / 30
        p1, p2 = _perf(action, t - dt, dur, params), _perf(action, t - 2 * dt, dur, params)
        vx, vx1 = (p.root_dx - p1.root_dx) / dt, (p1.root_dx - p2.root_dx) / dt
        vy = (p.root_dy - p1.root_dy) / dt
        ax = clamp((vx - vx1) / dt, -900, 900)
        vl = (p.lean - p1.lean) / dt
        lag = clamp(-ax * 0.004, -2.5, 2.5)
        p = replace(p, coat_wind=p.coat_wind + clamp(-vx * 0.05 - vl * 0.02, -6, 6),
                    coat_flare=p.coat_flare + clamp(abs(vx) * 0.02 + abs(vy) * 0.04, 0, 3.5),
                    head_tilt=p.head_tilt + clamp(-ax * 0.006 - vl * 0.05, -6, 6),
                    hand_L=(p.hand_L[0] + lag, p.hand_L[1] + clamp(-vy * 0.03, -2, 2)),
                    hand_R=(p.hand_R[0] + lag, p.hand_R[1] + clamp(-vy * 0.03, -2, 2)))
    for k in ("expression", "view", "prop_R", "prop_L", "prop_both"):
        if k in params:
            p = replace(p, **{k: params[k]})
    if "expression" in params:
        p = replace(p, expr_from=None, expr_k=1.0)
    if params.get("expression_from"):        # transisi ekspresi di tengah shot: expr_t0 = waktu mulai
        k = clamp((t - params.get("expr_t0", 0.0)) / params.get("expr_dur", 0.35))
        p = replace(p, expr_from=params["expression_from"] if k < 1 else None, expr_k=k)
    if "mouth_env" in params and action not in ("talk", "explain") and not params.get("words"):
        p = _bibir(p, t, params)
    return replace(p, eye_open=p.eye_open * _blink(t, params.get("seed", 0) * 1.7))


# ------------------------------------------------------------- kinematika
def _dir(a_deg):
    a = math.radians(a_deg)
    return math.sin(a), math.cos(a)


def rot(pt, deg, origin=(0, 0)):
    a = math.radians(deg)
    x, y = pt[0] - origin[0], pt[1] - origin[1]
    return (origin[0] + x * math.cos(a) - y * math.sin(a), origin[1] + x * math.sin(a) + y * math.cos(a))


def ik2(S, T, l1, l2, bend):
    dx, dy = T[0] - S[0], T[1] - S[1]
    d = clamp(math.hypot(dx, dy), abs(l1 - l2) + 0.5, l1 + l2 - 0.2)
    at = math.degrees(math.atan2(dx, dy))
    alpha = math.degrees(math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)))
    ux, uy = _dir(at + bend * alpha)
    tx, ty = _dir(at)
    return (S[0] + l1 * ux, S[1] + l1 * uy), (S[0] + d * tx, S[1] + d * ty)


YAW_BADAN = {"front": 0.0, "three_quarter": 32.0, "side": 68.0, "back": 180.0}


def lengan3(p: Pose, sisi: int, sh, T, pole):
    """IK 3D: bahu -> siku -> tangan. Kutub siku = bawah + sedikit belakang + keluar, sehingga siku selalu di sisi yang benar.
    sh = bahu di layar. Hasil: titik siku & tangan di layar + kedalaman (positif = mendekati penonton)."""
    S = (sisi * SHOULDER_W, -TORSO + 1.0, 0.0); H = (sisi * T[0], T[1], T[2])
    d = [H[i] - S[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in d)); m = clamp(L, abs(UPPER_ARM - FOREARM) + 1.0, UPPER_ARM + FOREARM - 0.12)
    u = [v / max(L, 1e-6) for v in d]; H = [S[i] + u[i] * m for i in range(3)]
    q = math.radians(pole); k = [sisi * (0.30 + 1.1 * math.sin(q)), 0.95 * math.cos(q), -0.55 * math.cos(q)]
    dt = sum(k[i] * u[i] for i in range(3)); k = [k[i] - dt * u[i] for i in range(3)]; n = math.sqrt(sum(v * v for v in k)) or 1.0
    a = (UPPER_ARM ** 2 + m * m - FOREARM ** 2) / (2 * m); h = math.sqrt(max(0.0, UPPER_ARM ** 2 - a * a))
    E_ = [S[i] + u[i] * a + k[i] / n * h for i in range(3)]
    y = math.radians(YAW_BADAN.get(p.view, 0.0)) * (p.facing if p.view != "back" else 1); c, s = math.cos(y), math.sin(y)
    def proj(v):
        w = [v[i] - S[i] for i in range(3)]; X = w[0] * c + w[2] * s; r = rot((X, w[1] + w[2] * 0.10), -p.lean); return (sh[0] + r[0], sh[1] + r[1]), v[2] * c - v[0] * s
    (e2, ez), (h2, hz) = proj(E_), proj(H)
    return e2, h2, ez, hz


def skeleton(p: Pose) -> dict:
    kx = VIEWS.get(p.view, 1.0)
    hip = (p.root_dx, p.root_dy)
    lean = -p.lean

    def body(x, y):   # titik badan (dikompres sesuai sudut pandang) lalu dicondongkan
        return rot((hip[0] + x * kx, hip[1] + y), lean, hip)

    dd = p.dada
    shL, shR = body(-SHOULDER_W - .16 * dd, -TORSO + 1 + p.shrug_L - .22 * dd), body(SHOULDER_W + .16 * dd, -TORSO + 1 + p.shrug_R - .22 * dd)
    sh_c = body(0, -TORSO - .22 * dd)
    neck = body(0, -TORSO - NECK - .30 * dd)
    head = rot((neck[0], neck[1] - HEAD_R + 1.5), -p.head_tilt * 0.4, neck)
    if p.head_pitch: head = (head[0] + p.head_pitch * clamp((p.head_yaw or 0.0) / 26, -1, 1) * .05, head[1] + max(-9.0, min(16.0, p.head_pitch)) * .05)      # menunduk memindah kepala, bukan hanya wajah

    def hand_target(h):
        if p.view == "front" or p.hands_local:
            x = h[0]
        elif p.view == "side":
            x = h[0] * kx if abs(h[0]) <= 15 else h[0]
        else:
            x = h[0] * max(kx, 0.6) if abs(h[0]) <= 15 else h[0]
        return rot((hip[0] + x, hip[1] + h[1]), lean, hip)

    eL, hL = ik2(shL, hand_target(p.hand_L), UPPER_ARM, FOREARM, p.bend_L)
    eR, hR = ik2(shR, hand_target(p.hand_R), UPPER_ARM, FOREARM, p.bend_R)

    def fore(sh, el, hd, k):      # lengan ke arah kamera: siku mendekati garis bahu-tangan (tidak mengepak ke samping)
        if k <= 0:
            return el
        vx, vy = hd[0] - sh[0], hd[1] - sh[1]
        ln2 = vx * vx + vy * vy or 1.0
        u = clamp(((el[0] - sh[0]) * vx + (el[1] - sh[1]) * vy) / ln2, 0.25, 0.75)
        pr = (sh[0] + vx * u, sh[1] + vy * u + 1.5 * k)          # sedikit turun: siku menggantung, bukan terangkat
        kk = clamp(k) * 0.8
        return (el[0] + (pr[0] - el[0]) * kk, el[1] + (pr[1] - el[1]) * kk)
    eL, eR = fore(shL, eL, hL, p.fore_L), fore(shR, eR, hR, p.fore_R)
    dalam = {}
    if p.arm3_L is not None: eL, hL, z1, z2 = lengan3(p, -1, shL, p.arm3_L, p.pole_L); dalam["armL"] = (z1, z2)
    if p.arm3_R is not None: eR, hR, z1, z2 = lengan3(p, 1, shR, p.arm3_R, p.pole_R); dalam["armR"] = (z1, z2)
    legs = {}
    for side, (ha, kb), off in (("L", p.leg_L, -3.6), ("R", p.leg_R, 3.6)):
        h0 = (hip[0] + off * kx, hip[1] + 1)
        tgt = p.foot_L if side == "L" else p.foot_R
        if tgt is not None:      # IK: telapak menapak di target, lutut ke depan (atau keluar di tampak depan)
            bend = p.facing if p.view in ("side", "three_quarter") else (-1 if side == "L" else 1)
            knee, foot = ik2(h0, tgt, THIGH, SHIN, bend)
            fs = {"front": 0.35, "back": 0.35, "three_quarter": 0.8}.get(p.view, 1.0) * (p.lutut_L if side == "L" else p.lutut_R)   # foreshortening lutut
            if fs < 1:
                vx, vy = foot[0] - h0[0], foot[1] - h0[1]
                ln2 = vx * vx + vy * vy or 1
                u = ((knee[0] - h0[0]) * vx + (knee[1] - h0[1]) * vy) / ln2
                pr = (h0[0] + vx * u, h0[1] + vy * u)
                knee = (pr[0] + (knee[0] - pr[0]) * fs, pr[1] + (knee[1] - pr[1]) * fs)
            legs[side] = (h0, knee, foot)
            continue
        kxx, kyy = _dir(ha)
        knee = (h0[0] + THIGH * kxx, h0[1] + THIGH * kyy)
        fx, fy = _dir(ha + kb)
        legs[side] = (h0, knee, (knee[0] + SHIN * fx, knee[1] + SHIN * fy))
    return dict(hip=hip, sh_c=sh_c, shL=shL, shR=shR, neck=neck, head=head, kx=kx, body=body,
                armL=(shL, eL, hL), armR=(shR, eR, hR), legL=legs["L"], legR=legs["R"], dalam=dalam)


def all_actions() -> list[str]:
    return sorted(ACTIONS)


# ------------------------------------------------------------- pustaka gerak besar (motion_library.py)
import motion_library  # noqa: E402,F401  (mendaftarkan dirinya ke ACTIONS; aman untuk urutan impor apa pun)
