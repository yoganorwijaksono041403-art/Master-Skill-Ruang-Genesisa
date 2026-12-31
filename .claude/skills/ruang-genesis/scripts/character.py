"""RUANG GENESIS — Character Renderer & Costume System (PART 7).

IDENTITAS TERKUNCI (tidak boleh berubah tanpa perintah):
  - kepala bulat besar hitam, rim light emas tipis, kilau kecil kiri-atas
  - mata putih bersudut tajam tanpa pupil (bentuk berubah hanya lewat ekspresi)
  - proporsi rig (animate.py)
Yang BOLEH berubah per karakter/cerita: kostum, penutup kepala, kacamata, aksesori, properti.

Karakter didefinisikan secara data di references/characters.yaml (Character Bible).
"""
from __future__ import annotations

import math
from dataclasses import replace as _dc_replace
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from animate import (ARM_W, FOOT_Y, HAND_R, HEAD_R, LEG_W, TORSO, Pose, rot, skeleton)
from shading import SoftFX, shaded_fill
from common import SKILL_DIR, clamp, hex_rgb, load_yaml, studio, font, lerp

BIBLE_PATH = SKILL_DIR / "references" / "characters.yaml"
_FOOT_Y0 = FOOT_Y      # panjang kaki dewasa (acuan skala hem)


# ================================================================ warna
def C(v, a=255):
    """Warna dari nama palet, hex, atau [r,g,b]."""
    if v is None:
        return None
    if isinstance(v, (list, tuple)):
        return tuple(v[:3]) + (a,)
    pal = studio()["palette"]
    if v in pal:
        return hex_rgb(pal[v]) + (a,)
    named = {"silver": (190, 192, 200), "red": (163, 32, 42), "navy": (24, 32, 64), "olive": (64, 72, 44),
             "brown": (92, 62, 36), "khaki": (150, 130, 90), "orange": (220, 120, 30), "yellow": (240, 196, 30),
             "blue": (40, 90, 200), "green": (40, 130, 70), "purple": (90, 50, 140), "saffron": (230, 140, 30),
             "maroon": (110, 24, 32), "cream": (236, 226, 200), "gray": (110, 110, 118), "teal": (30, 120, 130)}
    if v in named:
        return named[v] + (a,)
    return hex_rgb(v) + (a,)


def shade(c, k):
    return tuple(int(max(0, min(255, x * k))) for x in c[:3]) + (c[3] if len(c) > 3 else 255,)


GOLD, GOLD_L, WHITE = C("gold"), C("gold_light"), C("white")
INK = (8, 8, 10, 255)


# ================================================================ ekspresi
def E(slant=1.8, h=3.0, oy=0.0, w=1.0, kind="almond"):
    return dict(slant=slant, h=h, oy=oy, w=w, kind=kind)


def X(L, R=None, mouth=None, extras=(), eye_color=None):
    return dict(L=L, R=R or L, mouth=mouth, extras=tuple(extras), eye_color=eye_color)


EXPRESSIONS = {
    # emosi utama
    "netral": X(E(1.8, 3.0)), "serius": X(E(2.6, 2.5)), "marah": X(E(3.6, 2.8, .3), mouth="frown"),
    "senang": X(E(kind="arc_up", h=2.4), mouth="smile"), "tertawa": X(E(kind="arc_up", h=2.8), mouth="grin"),
    "sedih": X(E(-2.2, 2.3, .5), mouth="frown"), "terkejut": X(E(kind="round", h=3.1), mouth="o", extras=["exclaim"]),
    "takut": X(E(-2.8, 3.6), mouth="wavy", extras=["sweat"]), "bingung": X(E(1.0, 2.4), E(kind="dot", h=1.6), mouth="flat",
                                                                       extras=["question"]),
    "menyindir": X(E(2.4, 1.5, .3), E(1.2, 2.6), mouth="smirk"), "sinis": X(E(2.8, 1.5, .3), E(2.4, 3.0)),
    "dingin": X(E(1.4, 1.5, .4)), "malu": X(E(kind="arc_down", h=1.6), mouth="wavy", extras=["blush"]),
    "kesal": X(E(3.0, 1.6, .5), mouth="flat", extras=["vein"]), "panik": X(E(kind="spiral", h=3.3), mouth="o",
                                                                        extras=["sweat", "sweat2"]),
    "yakin": X(E(2.0, 2.6), mouth="smirk_small"),
    # psikologis & strategis
    "curiga": X(E(2.4, 1.4, .3), extras=["sweat"]), "manipulatif": X(E(3.0, 1.8, .2), mouth="smirk", extras=["shadow"]),
    "skeptis": X(E(2.6, 1.3, .4), E(0.6, 2.6, -.3)), "penuh_hitung": X(E(2.2, 1.7), extras=["sweat"]),
    "licik": X(E(3.2, 1.4, .3), mouth="grin_sly", extras=["shadow"]), "bijaksana": X(E(kind="arc_down", h=1.4), mouth="smile"),
    "percaya_diri": X(E(2.2, 2.2), mouth="smirk_small"), "dominan": X(E(3.4, 2.2, .2), extras=["shadow"]),
    "misterius": X(E(2.0, 1.6, .2), extras=["shadow"]), "tenang": X(E(0.6, 1.8, .4)),
    "frustrasi": X(E(kind="spiral", h=2.6), mouth="wavy", extras=["vein"]), "gugup": X(E(-1.0, 2.7), mouth="wavy"), "cemas": X(E(-1.8, 2.6), mouth="wavy",
                                                                                     extras=["sweat"]),
    "stres": X(E(-1.2, 1.4, .4), mouth="wavy", extras=["sweat", "shadow"]), "putus_asa": X(E(-3.0, 1.6, .7), mouth="frown"),
    "iri": X(E(3.0, 1.5, .3), mouth="flat", extras=["vein"]), "khawatir": X(E(-2.0, 2.6), mouth="flat", extras=["sweat"]),
    "berpikir": X(E(2.2, 1.8), E(1.0, 2.8, -.4)), "renung": X(E(0.4, 1.5, .6)),
    "bahagia": X(E(kind="arc_up", h=2.2), mouth="smile", extras=["sparkle"]),
    "bangga": X(E(kind="arc_up", h=2.0), mouth="smile", extras=["crown_mini"]),
    "dendam": X(E(3.6, 1.6, .4), extras=["shadow", "vein"]), "sakit_hati": X(E(-2.4, 1.8, .4), mouth="frown"),
    "kecewa": X(E(-1.6, 1.6, .6), mouth="flat"), "strategis": X(E(2.4, 1.9), mouth="smirk_small"),
    "kaget_berat": X(E(kind="ring", h=3.6), mouth="o_big", extras=["exclaim2"]),
    "menangis": X(E(kind="arc_down", h=1.8), mouth="frown", extras=["tears"]),
    "marah_besar": X(E(4.0, 2.6, .3), mouth="shout", extras=["vein", "steam"], eye_color=(255, 230, 220)),
    "sangar": X(E(3.6, 2.4, .2), eye_color=(235, 40, 40), extras=["eye_glow_red"]),
    "mengantuk": X(E(kind="line", h=1.0), extras=["zzz"]), "lelah": X(E(-0.6, 1.0, .7)),
    "kalah": X(E(kind="cross", h=2.4), mouth="wavy"),
    # variasi mata (fokus ekspresi)
    "fokus": X(E(2.2, 2.2, 0, .9)), "intimidasi": X(E(3.8, 2.0, .2), extras=["shadow"]),
    "was_was": X(E(-1.0, 1.8, .2), extras=["sweat"]), "menilai": X(E(2.6, 1.3), E(2.0, 2.4)),
    "tajam": X(E(3.2, 1.6, .2, 1.1)), "santai": X(E(0.8, 1.6, .5)),
    "penuh_harap": X(E(kind="ring", h=3.0), mouth="smile"), "determinasi": X(E(3.0, 2.4, .1, 1.05)),
    "bijak": X(E(0.8, 1.4, .5), mouth="smile"), "menyala": X(E(3.0, 2.6), eye_color=(255, 70, 50),
                                                          extras=["eye_glow_red"]),
    "ide": X(E(kind="round", h=2.6), mouth="smile", extras=["bulb"]),
    # drama hubungan
    "cemburu": X(E(2.8, 1.5, .3), E(2.2, 1.7, .2), mouth="pout", extras=["vein"]),
    "merajuk": X(E(-1.0, 1.6, .4), mouth="pout", extras=["blush"]),
    "tersenyum": X(E(kind="arc_up", h=1.8), mouth="smile"),
    "terharu": X(E(kind="arc_up", h=2.0), mouth="smile", extras=["tears"]),
    "rindu": X(E(-1.4, 2.0, .4), mouth="flat"),
    "jatuh_cinta": X(E(kind="arc_up", h=2.2), mouth="smile", extras=["blush", "sparkle"]),
}


# ================================================================ Character Bible
@lru_cache(maxsize=1)
def bible() -> dict:
    return _bible_plus()


def _bible_plus() -> dict:
    b = load_yaml(BIBLE_PATH); extra = SKILL_DIR / "references" / "karakter-sahabat.yaml"
    if extra.exists() and "sb_raka" not in b["characters"]:
        b["characters"].update(load_yaml(extra)["characters"])
    return b


def resolve(char_id: str, outfit_override: dict | None = None) -> dict:
    """Ambil definisi karakter; 'extends' mewarisi kostum karakter lain."""
    b = bible()["characters"]
    if char_id not in b:
        raise KeyError(f"Karakter '{char_id}' tidak ada di Character Bible")
    c = dict(b[char_id])
    outfit = {}
    if c.get("extends"):
        parent = resolve(c["extends"])
        outfit.update(parent["outfit"])
        if "motion_energy" in parent:
            c.setdefault("motion_energy", parent["motion_energy"])      # varian mewarisi takaran gerak
    outfit.update(c.get("outfit", {}))
    if outfit_override:
        outfit.update(outfit_override)
    c["outfit"] = outfit
    c["id"] = char_id
    return c


# ================================================================ pena
class Pen:
    """Pena vektor. Parameter `mat` (lihat shading.MATERIALS) mengaktifkan shading kain/material."""

    def __init__(self, img, s, origin, hq=True):
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.s = s
        self.o = origin
        self.hq = hq
        self.gc = (0.0, -12.0)              # pusat cahaya global (unit), diset per karakter
        self.bounce_rgb = (120, 96, 50)     # pantulan rim hangat
        self.fx = SoftFX(self)
        self.auto_mat = False               # properti: material ditebak dari warna

    def _m(self, fill, mat):
        if mat or not self.auto_mat or fill is None or (len(fill) > 3 and fill[3] < 250):
            return mat
        r, g, b = fill[:3]
        lum = 0.3 * r + 0.59 * g + 0.11 * b
        if r > 150 and g > 105 and b < 140 and r - b > 70:
            return "gold"
        if max(r, g, b) - min(r, g, b) < 22 and lum > 110:
            return "metal"
        if lum < 55:
            return "plastic"
        if r > g > b and r - b > 30 and lum < 150:
            return "leather"
        return "satin"

    def P(self, pt):
        return (self.o[0] + pt[0] * self.s, self.o[1] + pt[1] * self.s)

    def _outline(self, pts, outline, width):
        q = [self.P(p) for p in pts]
        self.d.line(q + [q[0]], fill=outline, width=max(1, int(width * self.s)), joint="curve")

    def _blend(self, fn):
        """Gambar isi semi-transparan di lapisan terpisah lalu alpha-composite (tidak melubangi gambar)."""
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        fn(ImageDraw.Draw(layer))
        self.img.alpha_composite(layer)

    def poly(self, pts, fill=None, outline=None, width=0.0, mat=None):
        if fill is not None and len(fill) > 3 and fill[3] < 250:
            self._blend(lambda d: d.polygon([self.P(p) for p in pts], fill=fill))
            fill = None
        mat = self._m(fill, mat)
        if fill is not None and mat and self.hq:
            shaded_fill(self, lambda d, P: d.polygon([P(p) for p in pts], fill=255), pts, 0.5, fill, mat)
        elif fill is not None:
            self.d.polygon([self.P(p) for p in pts], fill=fill)
        if outline and width:
            self._outline(pts, outline, width)

    def line(self, pts, fill, width, caps=True, mat=None):
        mat = self._m(fill, mat)
        w = max(1, int(width * self.s))
        if mat and self.hq and width >= 0.9:
            def dm(d, P):
                q = [P(p) for p in pts]
                d.line(q, fill=255, width=w, joint="curve")
                if caps:
                    for x, y in (q[0], q[-1]):
                        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
            shaded_fill(self, dm, pts, width / 2 + 0.5, fill, mat)
            return
        q = [self.P(p) for p in pts]
        self.d.line(q, fill=fill, width=w, joint="curve")
        if caps:
            r = w / 2
            for x, y in (q[0], q[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def circle(self, c, r, fill=None, outline=None, width=0.0, mat=None):
        self.ellipse(c, r, r, fill, outline, width, mat)

    def ellipse(self, c, rx, ry, fill=None, outline=None, width=0.0, mat=None):
        if fill is not None and len(fill) > 3 and fill[3] < 250:
            x_, y_ = self.P(c)
            self._blend(lambda d: d.ellipse([x_ - rx * self.s, y_ - ry * self.s, x_ + rx * self.s, y_ + ry * self.s], fill=fill))
            fill = None
        mat = self._m(fill, mat)
        if fill is not None and mat and self.hq:
            box = [(c[0] - rx, c[1] - ry), (c[0] + rx, c[1] + ry)]
            shaded_fill(self, lambda d, P: d.ellipse([*P(box[0]), *P(box[1])], fill=255), box, 0.5, fill, mat)
            fill = None
        x, y = self.P(c)
        if fill is not None or outline:
            self.d.ellipse([x - rx * self.s, y - ry * self.s, x + rx * self.s, y + ry * self.s], fill=fill,
                           outline=outline, width=max(1, int(width * self.s)) if outline else 0)

    def chord(self, a, b, a0, a1, fill=None, outline=None, width=0.0, mat=None):
        """Chord elips dalam kotak a(kiri-atas)..b(kanan-bawah), sudut derajat."""
        if fill is not None and mat and self.hq:
            shaded_fill(self, lambda d, P: d.chord([*P(a), *P(b)], a0, a1, fill=255), [a, b], 0.5, fill, mat)
            if outline:
                self.d.chord([*self.P(a), *self.P(b)], a0, a1, outline=outline, width=max(1, int(width * self.s)))
            return
        self.d.chord([*self.P(a), *self.P(b)], a0, a1, fill=fill, outline=outline,
                     width=max(1, int(width * self.s)) if outline else 0)

    def arc(self, c, rx, ry, a0, a1, fill, width):
        x, y = self.P(c)
        self.d.arc([x - rx * self.s, y - ry * self.s, x + rx * self.s, y + ry * self.s], a0, a1, fill=fill,
                   width=max(1, int(width * self.s)))

    def text(self, c, txt, size, fill, kind="title"):
        if txt == "RG" and not SIMBOL: return          # mode film: tanpa logo di benda (pengguna memasang logo sendiri)
        self.d.text(self.P(c), txt, font=font(kind, max(6, int(size * self.s))), fill=fill, anchor="mm")

    # lipatan & bayangan lembut
    def fold(self, pts, width=0.8, alpha=110):
        self.fx.stroke(pts, width, alpha, "dark")

    def gleam(self, pts, width=0.6, alpha=60):
        self.fx.stroke(pts, width, alpha, "light")


def limb(pen, pts, fill, rim, w, mat=None):
    pen.line(pts, rim, w + 1.1)
    pen.line(pts, fill, w, mat=mat)


def band(pen, a, b, t0, t1, width, fill, mat=None):
    """Pita melintang pada segmen a->b (manset, gelang)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy * width / 2, ux * width / 2
    p0 = (a[0] + dx * t0, a[1] + dy * t0)
    p1 = (a[0] + dx * t1, a[1] + dy * t1)
    pen.poly([(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny), (p0[0] - nx, p0[1] - ny)],
             fill=fill, mat=mat)


# ================================================================ mata & mulut
def _eye_poly(spec, side, cx, cy, look, openness, far_scale):
    k = spec["kind"]
    h = spec["h"] * openness
    w = spec["w"] * far_scale
    ex = cx + side * 5.0 * far_scale + look * 2.4
    ey = cy + 0.8 + spec["oy"]
    if k in ("round", "ring", "spiral", "dot", "cross"):
        r = (spec["h"] if k != "dot" else 1.4) * max(0.2, openness) * (0.85 + 0.15 * far_scale)
        return k, (ex, ey, r)
    if k in ("arc_up", "arc_down", "line"):
        pts = []
        for i in range(11):
            u = i / 10
            x = ex + side * (-3.2 + 6.4 * u) * w
            if k == "arc_up":
                y = ey + 0.8 - math.sin(math.pi * u) * h
            elif k == "arc_down":
                y = ey - 0.4 + math.sin(math.pi * u) * h * 0.8
            else:
                y = ey + 0.4
            pts.append((x, y))
        return k, pts
    slant = spec["slant"]
    inner, outer = ex - side * 3.4 * w, ex + side * 3.6 * w
    top_in, top_out = ey - 0.6 + slant * 0.5, ey - 0.6 - slant * 0.5
    arch = spec.get("arch", 0) * min(1.0, openness * 1.05)
    pts = [(lerp(inner, outer, i / 12), lerp(top_in, top_out, i / 12) - arch * math.sin(math.pi * (i / 12) ** 0.86) ** 0.9) for i in range(13)]
    for i in range(13):
        u = 1 - i / 12
        pts.append((lerp(inner, outer, u), lerp(top_in, top_out, u) + max(0.25, h) * math.sin(math.pi * u) ** 0.8))
    return "poly", pts


MORPHABLE = (None, "almond")


def _mix_spec(a, b, k):
    if a.get("kind") in MORPHABLE and b.get("kind") in MORPHABLE:
        return dict(b, **{q: lerp(a[q], b[q], k) for q in ("slant", "h", "oy", "w")}), 1.0
    # bentuk berbeda: mata menyipit sesaat lalu berganti (seperti kedip transisi)
    return (a if k < 0.5 else b), max(0.08, abs(1 - 2 * k)) ** 0.7


def draw_face(pen, eyes_pen, hc, pose, expr, view, facing, eye_rgb, face=None):
    """face (opsional, dari outfit.face): lashes (bulu mata), lip (warna bibir) — ciri karakter wanita."""
    face = face or {}
    lip = C(face["lip"]) if face.get("lip") else None
    MC = lip if lip else WHITE                    # warna mulut (bibir) — putih untuk gaya standar RG
    ex = EXPRESSIONS.get(expr, EXPRESSIONS["netral"])
    ex0 = EXPRESSIONS.get(pose.expr_from) if pose.expr_from else None
    ek = clamp(pose.expr_k, 0.0, 1.0)
    k = ease_k = ek * ek * (3 - 2 * ek) if ex0 else 1.0
    if ex0 and ease_k >= 0.999:
        ex0 = None
    col = ex["eye_color"] or eye_rgb
    if ex0 and (ex0["eye_color"] or eye_rgb) != col:
        c0 = ex0["eye_color"] or eye_rgb
        col = tuple(int(lerp(c0[i], col[i], k)) for i in range(3)) + (255,)
    col = tuple(col[:3]) + (255,)
    look = pose.look
    cy = hc[1] + pose.look_y * 1.6
    sides = [(-1, 1.0), (1, 1.0)]
    cx = hc[0]; cy += getattr(pose, "head_pitch", 0.0) * 0.21
    hy_ = getattr(pose, "head_yaw", None)
    if hy_ is not None:                      # toleh kepala mulus: posisi & lebar mata mengikuti bola kepala
        a_ = min(abs(hy_), 46.0); g_ = 1 if hy_ >= 0 else -1
        cx += g_ * float(np.interp(a_, (0, 24, 46), (0, 2.4, 4.3))); far = float(np.interp(a_, (0, 24, 46), (1, .78, .50)))
        sides = [(-1, far if g_ > 0 else 1.0), (1, 1.0 if g_ > 0 else far)]
    elif view == "three_quarter":
        cx += facing * 2.4
        sides = [(-1, 0.78 if facing > 0 else 1.0), (1, 1.0 if facing > 0 else 0.78)]
    elif view == "side":
        cx += facing * 4.2
        sides = [(facing, 0.9)]
    fe = face.get("eye") or {}
    for side, fs in sides:
        spec = ex["L"] if side < 0 else ex["R"]
        if not SIMBOL and spec.get("kind") in MATA_TENANG: spec = MATA_TENANG[spec["kind"]]
        if fe and spec.get("kind") in MORPHABLE:
            spec = dict(spec, w=spec["w"] * fe.get("w", 1), h=spec["h"] * fe.get("h", 1), slant=spec["slant"] + fe.get("slant", 0), oy=spec["oy"] + fe.get("oy", 0))
        opn = pose.eye_open
        if ex0:
            spec, sq = _mix_spec(ex0["L"] if side < 0 else ex0["R"], spec, k)
            opn *= sq
        if pose.mouth_open > 0.6:      # pipi naik sedikit saat bicara keras
            opn *= 1 - 0.08 * (pose.mouth_open - 0.6)
        mc_ = face.get("mata_ciri")            # bentuk mata khas tiap tokoh (tanpa mengubah gaya mata putih RG)
        if mc_ and spec.get("kind") == "almond":
            spec = dict(spec, h=spec["h"] * mc_.get("h", 1), slant=spec["slant"] + mc_.get("slant", 0), w=spec.get("w", 1) * mc_.get("w", 1), arch=mc_.get("lentik", 0) * min(1.15, max(.35, spec["h"] / 2.1)))
        if pose.alis and spec.get("kind") in MORPHABLE: spec = dict(spec, slant=spec["slant"] + pose.alis)
        kind, data = _eye_poly(spec, side, cx, cy, look, opn, fs)
        if face.get("lashes") and kind in ("poly", "arc_up", "arc_down", "line"):
            if kind == "poly":                    # sudut luar atas mata: titik terluar dari 13 titik atas
                o_pt = data[12]
            else:
                o_pt = max(data, key=lambda q: side * q[0])
            if (face.get("mata_ciri") or {}).get("lentik") and kind == "poly":
                for j_, (ix, dx, dy) in enumerate(((12, 1.75, -1.15), (11, 1.55, -1.75), (10, 1.15, -2.0), (8, 0.6, -1.7))):
                    p_ = data[ix]; m_ = (p_[0] + side * dx * .45 * fs, p_[1] + dy * .30); e_ = (p_[0] + side * dx * fs, p_[1] + dy)
                    eyes_pen.line([p_, m_, e_], col, 0.36 - .04 * j_)
                eyes_pen.line(data[:13], col, 0.42)
            else:
              for j, (dx, dy) in enumerate(((1.1, -1.2), (1.5, -0.4), (0.4, -1.5))):
                eyes_pen.line([(o_pt[0] - side * 0.2 * j, o_pt[1] + 0.1), (o_pt[0] + side * dx * fs, o_pt[1] + dy)], col, 0.42)
        if kind == "poly":
            eyes_pen.poly(data, fill=col)
        elif kind in ("arc_up", "arc_down", "line"):
            eyes_pen.line(data, col, 1.25)
        elif kind == "round":
            eyes_pen.circle(data[:2], data[2], fill=col)
        elif kind == "dot":
            eyes_pen.circle(data[:2], data[2], fill=col)
        elif kind == "ring":
            eyes_pen.circle(data[:2], data[2], outline=col, width=0.8)
            eyes_pen.circle(data[:2], data[2] * 0.35, fill=col)
        elif kind == "spiral":
            eyes_pen.circle(data[:2], data[2], outline=col, width=0.6)
            eyes_pen.circle(data[:2], data[2] * 0.55, outline=col, width=0.5)
            eyes_pen.circle(data[:2], data[2] * 0.15, fill=col)
        elif kind == "cross":
            x, y, r = data
            eyes_pen.line([(x - r * .7, y - r * .7), (x + r * .7, y + r * .7)], col, 0.9)
            eyes_pen.line([(x - r * .7, y + r * .7), (x + r * .7, y - r * .7)], col, 0.9)
    if face.get("pipi"):
        pc_ = C(face["pipi"])
        for s_ in (-1, 1):
            for r_, a_ in ((2.4, 16), (1.9, 22), (1.3, 28)):
                lay_ = tuple(int(8 + (v_ - 8) * a_ / 110) for v_ in pc_[:3]) + (255,)
                pen.ellipse((cx + look * 1.5 + s_ * 6.3, cy + 5.0), r_, r_ * .52, fill=lay_)
    # mulut
    m = ex["mouth"] if not (ex0 and k < 0.5) else ex0["mouth"]
    mx = cx + look * 1.5 + (facing * 2.5 if view == "side" else 0)
    my = cy + 7.2
    mw = 0.6 if view == "side" else 1.0
    mo = pose.mouth_open
    ms = getattr(pose, "mouth_shape", None)      # (lebar, tinggi) per bunyi ATAU skala -1 bulat..+1 lebar; None = dari mouth_open
    if isinstance(ms, (tuple, list)):                          # lip-sync per bunyi: bibir menutup di m/b/p, bulat di o/u, lebar di i/e
        w_, h_ = ms; rx = 2.75 * w_ * mw; ry = 2.05 * h_
        if ry < 0.26:
            k_ = 0.75 if m in ("smile", "grin", "grin_sly") else -0.45 if m in ("frown", "wavy", "pout") else 0.1      # bibir tertutup mengikuti emosi
            pen.line([(mx + rx * 0.8 * q, my + 0.2 + k_ * (1 - q * q)) for q in (-1, -0.6, -0.2, 0.2, 0.6, 1)], MC, 0.5)
        else:
            pen.ellipse((mx, my + ry * 0.25), rx, ry + 0.22, fill=MC)
            if ry > 0.5: pen.ellipse((mx, my + ry * 0.42), rx * 0.70, (ry + 0.1) * 0.62, fill=(26, 8, 10, 255))
        return ex["extras"], col
    if mo > 0.04:                   # mulut bicara (lip-sync): bentuk mengikuti suasana ekspresi
        happy = m in ("smile", "grin", "grin_sly")
        sh_ = max(-1.0, min(1.0, ms or 0.0))   # viseme: o/u membulat, i/e melebar
        rx = (2.4 + (0.8 if happy else 0) - 0.5 * mo) * mw * (1 + 0.28 * sh_ if sh_ > 0 else 1 + 0.45 * sh_)
        ry = (0.35 + 2.0 * mo) * (1 - 0.32 * sh_ if sh_ > 0 else 1 - 0.12 * sh_)
        oy = -0.6 if happy else 0.0
        if happy:
            pen.chord((mx - rx, my - 1.2 - ry * 0.3 + oy), (mx + rx, my + ry + oy), 0, 180, fill=MC)
        else:
            pen.ellipse((mx, my + oy), rx, ry, fill=MC)
        if ry > 0.9:
            pen.ellipse((mx, my + oy + ry * 0.25), rx * 0.62, ry * 0.5, fill=(26, 8, 10, 255))
        return ex["extras"], col
    if m == "smile":
        pen.arc((mx, my - 1.4), 2.8 * mw, 1.8, 20, 160, MC, 0.7)
    elif m == "grin":
        pen.d.chord([*pen.P((mx - 3.6 * mw, my - 2.8)), *pen.P((mx + 3.6 * mw, my + 2.2))], 0, 180, fill=MC)
    elif m == "grin_sly":
        pen.d.chord([*pen.P((mx - 1.0, my - 2.4)), *pen.P((mx + 4.2 * mw, my + 1.2))], 0, 180, fill=MC)
    elif m == "frown":
        pen.arc((mx, my + 1.2), 2.4 * mw, 1.5, 200, 340, MC, 0.6)
    elif m == "o":
        pen.ellipse((mx, my), 1.1 * mw, 1.4, outline=MC, width=0.5)
    elif m == "o_big":
        pen.ellipse((mx, my + 0.3), 1.8 * mw, 2.4, fill=MC)
    elif m == "shout":
        pen.poly([(mx - 3.4 * mw, my - 1.2), (mx + 3.4 * mw, my - 1.2), (mx + 2 * mw, my + 2.6), (mx - 2 * mw, my + 2.6)],
                 fill=MC)
    elif m == "smirk":
        pen.line([(mx - 2.4 * mw, my), (mx + 0.6, my + 0.4), (mx + 2.8 * mw, my - 1.2)], MC, 0.55)
    elif m == "smirk_small":
        pen.line([(mx - 0.6, my + 0.3), (mx + 1.8 * mw, my - 0.5)], MC, 0.5)
    elif m == "flat":
        pen.line([(mx - 1.8 * mw, my + 0.2), (mx + 1.8 * mw, my + 0.2)], MC, 0.5)
    elif m == "pout":                          # cemberut kecil (cemburu, merajuk)
        pen.ellipse((mx + 0.3, my + 0.4), 1.3 * mw, 0.9, fill=MC)
    elif m is None and lip is not None:        # bibir netral selalu tampak pada karakter berbibir
        pen.chord((mx - 1.9 * mw, my - 0.9), (mx + 1.9 * mw, my + 1.3), 0, 180, fill=MC)
        pen.arc((mx, my - 0.2), 1.9 * mw, 0.7, 200, 340, shade(MC, 0.8), 0.35)
    elif m == "wavy":
        pen.line([(mx - 2.6 * mw + i * 1.3 * mw, my + (0.5 if i % 2 else -0.3)) for i in range(5)], MC, 0.45)
    return ex["extras"], col


SIMBOL = True          # mode film mematikannya: tanpa tanda seru, tanda tanya, mahkota, kilau, urat, atau mata spiral di atas kepala
SIMBOL_KARTUN = {"exclaim", "exclaim2", "question", "crown_mini", "sparkle", "vein", "steam", "zzz", "bulb", "sweat", "sweat2"}


MATA_TENANG = {"spiral": E(-2.2, 3.1), "ring": E(.4, 3.5), "cross": E(-2.6, 1.3, .6)}          # pengganti mata kartun


def draw_extras(pen, hc, extras, t_seed=0.0):
    if not SIMBOL:
        extras = [e for e in extras if e not in SIMBOL_KARTUN]
    x, y = hc
    blue = (150, 200, 255, 230)
    for e in extras:
        if e in ("sweat", "sweat2"):
            sx = x + (HEAD_R * 0.8 if e == "sweat" else -HEAD_R * 0.85)
            sy = y - HEAD_R * 0.55
            pen.poly([(sx, sy - 2.2), (sx + 1.3, sy + 0.4), (sx, sy + 1.6), (sx - 1.3, sy + 0.4)], fill=blue)
            pen.circle((sx, sy + 0.5), 1.3, fill=blue)
        elif e == "vein":
            vx, vy = x - HEAD_R * 0.55, y - HEAD_R * 0.75
            red = (225, 45, 45, 255)
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):   # tanda urat marah
                pen.line([(vx + dx * 0.6, vy + dy * 2.4), (vx + dx * 0.6, vy + dy * 0.6), (vx + dx * 2.4, vy + dy * 0.6)],
                         red, 0.6)
        elif e == "blush":
            for s in (-1, 1):
                pen.ellipse((x + s * 6.2, y + 4.4), 2.0, 0.9, fill=(200, 50, 60, 140))
        elif e == "tears":
            for s in (-1, 1):
                pen.line([(x + s * 6.5, y + 2.5), (x + s * 7.0, y + 9)], (140, 190, 255, 220), 0.9)
        elif e == "question":
            pen.text((x + HEAD_R + 2.2, y - HEAD_R + 1), "?", 6.5, WHITE, "subtitle")
        elif e in ("exclaim", "exclaim2"):
            pen.text((x + HEAD_R + 2.2, y - HEAD_R + 1), "!" if e == "exclaim" else "!!", 6.5, WHITE, "subtitle")
        elif e == "sparkle":
            for sx, sy, r in ((x + HEAD_R + 1.5, y - HEAD_R, 1.6), (x - HEAD_R - 1.2, y - HEAD_R * 0.5, 1.1)):
                pen.poly([(sx, sy - r * 1.8), (sx + r * .4, sy - r * .4), (sx + r * 1.8, sy), (sx + r * .4, sy + r * .4),
                          (sx, sy + r * 1.8), (sx - r * .4, sy + r * .4), (sx - r * 1.8, sy), (sx - r * .4, sy - r * .4)],
                         fill=GOLD_L)
        elif e == "crown_mini":
            draw_crown(pen, (x, y - HEAD_R - 1.8), 4.4, GOLD)
        elif e == "zzz":
            pen.text((x + HEAD_R + 2.5, y - HEAD_R), "z", 4.5, WHITE, "subtitle")
            pen.text((x + HEAD_R + 5.0, y - HEAD_R - 3.5), "Z", 5.5, WHITE, "subtitle")
        elif e == "bulb":
            bx, by = x + HEAD_R + 2.5, y - HEAD_R - 1
            pen.circle((bx, by), 2.4, fill=(255, 220, 100, 255))
            pen.poly([(bx - 1, by + 2), (bx + 1, by + 2), (bx + 0.8, by + 3.4), (bx - 0.8, by + 3.4)], fill=GOLD)
        elif e == "steam":
            for s in (-1, 1):
                pen.arc((x + s * (HEAD_R - 1), y - HEAD_R - 1.5), 1.6, 2.4, 180, 360, (230, 230, 235, 200), 0.6)


def draw_crown(pen, c, size, fill, jewel=None):
    x, y = c
    s = size
    pts = [(x - s, y + s * 0.45), (x - s * 1.05, y - s * 0.55), (x - s * 0.5, y - s * 0.05), (x, y - s * 0.8),
           (x + s * 0.5, y - s * 0.05), (x + s * 1.05, y - s * 0.55), (x + s, y + s * 0.45)]
    pen.poly(pts, fill=fill)
    pen.poly([(x - s, y + s * 0.45), (x + s, y + s * 0.45), (x + s, y + s * 0.7), (x - s, y + s * 0.7)], fill=fill)
    for px, py in ((x - s * 1.05, y - s * 0.55), (x, y - s * 0.8), (x + s * 1.05, y - s * 0.55)):
        pen.circle((px, py - s * 0.1), s * 0.13, fill=jewel or (GOLD_L if fill == GOLD else shade(fill, 1.35)))


# ================================================================ properti
def _fdir(sk, arm):
    _, e, h = sk[arm]
    return math.atan2(h[1] - e[1], h[0] - e[0])


def draw_prop(pen, name, H, ang, facing, rim):
    """Properti dengan shading material (logam, emas, kulit, plastik) yang ditebak dari warnanya."""
    pen.auto_mat = True
    try:
        _draw_prop_raw(pen, name, H, ang, facing, rim)
    finally:
        pen.auto_mat = False


def _draw_prop_raw(pen, name, H, ang, facing, rim):
    """H = posisi tangan; ang = arah lengan bawah (radian)."""
    x, y = H
    ca, sa = math.cos(ang), math.sin(ang)
    along = lambda d: (x + ca * d, y + sa * d)                 # sepanjang arah lengan
    perp = lambda d, base=H: (base[0] - sa * d, base[1] + ca * d)
    dark = (24, 22, 20, 255)
    if name == "book":          # buku terbuka: sampul kulit, lembar krem melengkung, baris tulisan
        for sg in (-1, 1):
            pen.poly([(x, y - 3.6), (x + sg * 8.6, y - 5.4), (x + sg * 8.6, y + 3.4), (x, y + 4.4)], fill=(96, 46, 26, 255), outline=(150, 98, 50, 255), width=0.35)
            pen.poly([(x, y - 3.4), (x + sg * 3.4, y - 5.0), (x + sg * 7.9, y - 5.0), (x + sg * 7.9, y + 2.5), (x + sg * 3.4, y + 2.4), (x, y + 3.6)], fill=(240, 231, 208, 255) if sg > 0 else (224, 213, 188, 255))
            for q in range(5): pen.line([(x + sg * 1.6, y - 2.5 + q * 1.15), (x + sg * 6.9, y - 3.3 + q * 1.15)], (128, 114, 96, 255), 0.22, caps=False)
        pen.line([(x, y - 3.5), (x, y + 4.2)], (150, 130, 104, 255), 0.4)
    elif name == "notepad":
        pen.poly([(x - 4, y - 5), (x + 4, y - 5), (x + 4, y + 3), (x - 4, y + 3)], fill=(236, 230, 214, 255),
                 outline=rim, width=0.3)
        for i in range(3):
            pen.line([(x - 3, y - 3 + i * 2), (x + 3, y - 3 + i * 2)], (150, 150, 150, 255), 0.25, caps=False)
        pen.line([(x + 2, y - 1), (x + 6, y - 6)], GOLD, 0.6)
    elif name == "tablet":
        pen.poly([(x - 6, y - 5), (x + 6, y - 5), (x + 6, y + 3), (x - 6, y + 3)], fill=(60, 140, 230, 255),
                 outline=(170, 220, 255, 255), width=0.4)
        pen.line([(x - 4, y + 1), (x - 1, y - 1), (x + 1, y), (x + 4, y - 3)], (220, 245, 255, 255), 0.4)
    elif name == "laptop":
        pen.poly([(x - 8, y - 9), (x + 8, y - 9), (x + 7, y - 1), (x - 7, y - 1)], fill=(20, 20, 24, 255),
                 outline=(120, 120, 128, 255), width=0.4)
        pen.circle((x, y - 5), 1.0, fill=(150, 154, 166, 255))
        pen.poly([(x - 9, y - 1), (x + 9, y - 1), (x + 10, y + 1), (x - 10, y + 1)], fill=(70, 70, 76, 255))
    elif name == "phone":
        pen.poly([(x - 1.4, y - 4), (x + 1.4, y - 4), (x + 1.4, y + 1), (x - 1.4, y + 1)], fill=(20, 20, 26, 255),
                 outline=(150, 150, 160, 255), width=0.3)
    elif name == "briefcase":
        pen.poly([(x - 6, y + 1.5), (x + 6, y + 1.5), (x + 6, y + 9), (x - 6, y + 9)], fill=(30, 20, 12, 255),
                 outline=GOLD, width=0.4)
        pen.arc((x, y + 1.5), 2.2, 1.6, 180, 360, GOLD, 0.4)
        pen.text((x, y + 5.3), "RG", 2.4, GOLD)
    elif name == "megaphone":
        tip = along(9)
        pen.poly([perp(1.2), perp(-1.2), perp(-4.2, tip), perp(4.2, tip)], fill=(235, 235, 235, 255), outline=rim,
                 width=0.3)
        pen.poly([perp(4.2, tip), perp(-4.2, tip), perp(-4.6, along(10)), perp(4.6, along(10))], fill=(220, 50, 40, 255))
    elif name == "microphone":
        pen.line([H, (x, y - 5)], (40, 40, 44, 255), 1.0)
        pen.circle((x, y - 6.2), 1.6, fill=(180, 180, 190, 255))
    elif name == "camera":
        pen.poly([(x - 5, y - 6), (x + 3, y - 6), (x + 3, y), (x - 5, y)], fill=(26, 26, 30, 255), outline=rim, width=0.3)
        pen.circle((x + 4.5 * facing, y - 3), 2.0, fill=(40, 60, 90, 255), outline=(150, 150, 160, 255), width=0.3)
    elif name == "sword":
        tip = along(26)
        pen.line([perp(2.2, along(1.5)), perp(-2.2, along(1.5))], GOLD, 0.9)
        pen.poly([perp(0.7, along(2)), perp(-0.7, along(2)), tip], fill=(220, 225, 235, 255), outline=(120, 120, 130, 255),
                 width=0.2)
    elif name.startswith("aspis"):                  # perisai bundar besar hoplite (perunggu, ±90 cm)
        c = (x + facing * 1.5, y - 3)
        bronze = (180, 132, 62, 255)
        pen.circle(c, 15.5, fill=(150, 104, 48, 255), outline=(96, 64, 28, 255), width=0.5, mat="metal")
        pen.circle(c, 13.6, fill=bronze, mat="metal")
        dev = name.split("_", 1)[1] if "_" in name else ""
        if dev == "lambda":                       # Λ Lakedaimon (tercatat sejak akhir abad ke-5 SM)
            pen.line([(c[0] - 6, c[1] + 6.5), (c[0], c[1] - 7.5), (c[0] + 6, c[1] + 6.5)], (150, 20, 24, 255), 2.4)
        elif dev == "owl":                        # contoh lambang pribadi/polis (interpretasi artistik)
            pen.ellipse((c[0], c[1] + 1), 4.2, 5.6, fill=(26, 22, 18, 255))
            for s_ in (-1, 1):
                pen.circle((c[0] + s_ * 1.8, c[1] - 1.5), 1.4, fill=(236, 226, 200, 255))
        elif dev == "pegasus":
            pen.poly([(c[0] - 6, c[1] + 4), (c[0] + 4, c[1] + 3), (c[0] + 6, c[1] - 3), (c[0] + 2, c[1] - 1),
                      (c[0] - 2, c[1] - 7), (c[0] - 2, c[1])], fill=(26, 22, 18, 255))
        pen.gleam([(c[0] - 9, c[1] - 6), (c[0] - 4, c[1] - 11)], 1.2, 110)
    elif name in ("kite_shield", "heater_shield", "heater_templar", "heater_royal"):   # perisai abad pertengahan
        c = (x + facing * 1.2, y - 3)
        kite = name == "kite_shield"
        h_top, h_bot, w_ = (9, 18, 7.5) if kite else (8, 11, 8.5)
        pts = [(c[0] - w_, c[1] - h_top), (c[0] + w_, c[1] - h_top)]
        for i in range(1, 9):
            u = i / 9
            pts.append((c[0] + w_ * math.cos(u * math.pi / 2) ** (0.8 if kite else 0.6), c[1] - h_top * 0.2 + h_bot * u))
        pts.append((c[0], c[1] + h_bot))
        for i in range(8, 0, -1):
            u = i / 9
            pts.append((c[0] - w_ * math.cos(u * math.pi / 2) ** (0.8 if kite else 0.6), c[1] - h_top * 0.2 + h_bot * u))
        field = {"kite_shield": (40, 60, 120, 255), "heater_shield": (130, 24, 28, 255),
                 "heater_templar": (236, 232, 222, 255), "heater_royal": (24, 40, 110, 255)}[name]
        pen.poly(pts, fill=field, outline=(70, 56, 36, 255), width=0.7, mat="leather")
        if name == "heater_templar":
            pen.line([(c[0], c[1] - h_top + 1.5), (c[0], c[1] + h_bot - 3)], (170, 20, 26, 255), 2.4, caps=False)
            pen.line([(c[0] - w_ + 1.5, c[1] - 2), (c[0] + w_ - 1.5, c[1] - 2)], (170, 20, 26, 255), 2.4, caps=False)
        elif name in ("heater_shield", "heater_royal"):
            pen.poly([(c[0] - 4, c[1] - 3), (c[0] + 4, c[1] - 3), (c[0], c[1] + 4)], fill=(212, 172, 70, 255))
        else:
            pen.circle((c[0], c[1] - 2), 1.4, fill=(200, 160, 70, 255), mat="metal")
        pen.gleam([(c[0] - w_ + 1.8, c[1] - h_top + 2), (c[0] - w_ + 2.5, c[1] + 2)], 0.8, 80)
    elif name == "pelte":                          # perisai anyaman bulan sabit (peltast Thrakia)
        c = (x + facing * 1.2, y - 3)
        pts = [(c[0] + math.cos(a) * 9.5, c[1] + math.sin(a) * 8) for a in [math.pi * (0.05 + 0.9 * i / 16) for i in range(17)]]
        pts += [(c[0] + 4, c[1] - 5), (c[0], c[1] - 2.5), (c[0] - 4, c[1] - 5)][::-1][::-1]
        pen.poly([(c[0] - 9.5, c[1] - 6)] + pts[::-1] + [(c[0] + 9.5, c[1] - 6), (c[0] + 3.5, c[1] - 4), (c[0], c[1] - 1.5),
                                                       (c[0] - 3.5, c[1] - 4)], fill=(150, 118, 70, 255),
                 outline=(90, 66, 36, 255), width=0.5, mat="canvas")
    elif name in ("longsword", "xiphos", "greatsword"):
        L = {"longsword": 30, "xiphos": 17, "greatsword": 40}[name]
        tip = along(L)
        if name == "xiphos":                       # bilah daun, pelindung kecil
            pen.line([perp(1.4, along(1.2)), perp(-1.4, along(1.2))], (150, 110, 50, 255), 0.8)
            pen.poly([perp(0.8, along(2)), perp(1.4, along(L * 0.6)), tip, perp(-1.4, along(L * 0.6)), perp(-0.8, along(2))],
                     fill=(214, 200, 170, 255), outline=(120, 110, 90, 255), width=0.2)
        else:                                      # pedang salib (crossguard) Eropa
            pen.line([along(-5 if name == "greatsword" else -3.5), along(0.5)], (70, 46, 24, 255), 1.2)
            pen.circle(along(-5.6 if name == "greatsword" else -4), 1.0, fill=(150, 140, 120, 255), mat="metal")
            pen.line([perp(3.6, along(1.2)), perp(-3.6, along(1.2))], (150, 140, 120, 255), 0.9)
            pen.poly([perp(0.75, along(2)), perp(0.55, along(L - 3)), tip, perp(-0.55, along(L - 3)), perp(-0.75, along(2))],
                     fill=(222, 226, 234, 255), outline=(120, 120, 130, 255), width=0.2)
            pen.line([along(3), along(L - 4)], (180, 184, 196, 255), 0.25, caps=False)
    elif name in ("dory", "dory_level", "javelin", "lance"):  # tombak hoplite ±2,5 m; dory_level = siap tusuk mendatar
        if name == "lance":
            ang = math.atan2(0.07, facing)
        elif name == "dory":
            ang = -math.pi / 2 + facing * 0.06
        elif name == "dory_level":
            ang = math.atan2(0.18, facing)
        ca2, sa2 = math.cos(ang), math.sin(ang)
        al = lambda d: (x + ca2 * d, y + sa2 * d)
        pp = lambda d, base: (base[0] - sa2 * d, base[1] + ca2 * d)
        back_, front_ = {"javelin": (-12, 26), "lance": (-22, 66)}.get(name, (-30, 52))
        pen.line([al(back_), al(front_)], (118, 86, 46, 255), 0.85)
        b = al(front_)
        pen.poly([pp(1.2, b), al(front_ + 6), pp(-1.2, b)], fill=(200, 160, 90, 255) if name != "javelin" else (190, 190, 200, 255),
                 mat="metal")
        if name != "javelin":
            pen.line([al(back_), al(back_ - 4)], (170, 130, 70, 255), 1.0, mat="metal")    # sauroter (ujung bawah)
    elif name == "arrow":                          # anak panah dipasang ke tali, sejajar lengan bawah
        a_, b_ = along(-1), along(27)
        pen.line([a_, b_], (150, 120, 70, 255), 0.45)
        pen.poly([perp(0.9, b_), along(30), perp(-0.9, b_)], fill=(170, 170, 180, 255))
        pen.line([perp(0.9, along(0.5)), perp(-0.9, along(2.5))], (230, 225, 210, 255), 0.5)
    elif name == "longbow":                        # busur panjang Inggris (±1,8 m)
        top, bot = (x + facing * 2, y - 34), (x + facing * 2, y + 30)
        pen.arc((x - facing * 6, y - 2), 9, 33, -70 if facing > 0 else 110, 70 if facing > 0 else 250, (120, 84, 40, 255), 1.0)
        pen.line([(x - facing * 2.8, y - 33), (x - facing * 2.8, y + 29)], (220, 220, 210, 255), 0.22, caps=False)
    elif name == "halberd":                        # tombak-kapak pengawal (Eropa ±1400–1600)
        ang = -math.pi / 2 + facing * 0.08
        ca2, sa2 = math.cos(ang), math.sin(ang)
        al = lambda d: (x + ca2 * d, y + sa2 * d)
        pen.line([al(-22), al(40)], (110, 80, 44, 255), 0.9)
        b = al(36)
        pen.poly([(b[0], b[1] - 1), (b[0] + facing * 6.5, b[1] - 3), (b[0] + facing * 7, b[1] + 3.5), (b[0], b[1] + 3)],
                 fill=(196, 200, 210, 255), outline=(110, 110, 120, 255), width=0.2)
        pen.poly([(b[0], b[1]), (b[0] - facing * 3.5, b[1] + 2.5), (b[0], b[1] + 2)], fill=(196, 200, 210, 255))
        pen.poly([(b[0] - 0.7, b[1] - 1), al(46), (b[0] + 0.7, b[1] - 1)], fill=(206, 210, 220, 255))
    elif name in ("scutum", "egypt_shield", "oxhide_shield", "tameng", "spara"):   # perisai tegak per peradaban
        c = (x + facing * 1.4, y - 3)
        if name == "scutum":         # Romawi: persegi panjang melengkung, merah, umbo logam & sayap petir emas
            w_, h_ = 8.5, 15.5
            pen.poly([(c[0] - w_, c[1] - h_), (c[0] + w_, c[1] - h_), (c[0] + w_, c[1] + h_), (c[0] - w_, c[1] + h_)],
                     fill=(140, 26, 26, 255), outline=(200, 160, 70, 255), width=0.9, mat="leather")
            pen.circle(c, 2.6, fill=(196, 170, 100, 255), outline=(120, 96, 50, 255), width=0.3, mat="metal")
            for s_ in (-1, 1):
                pen.line([(c[0] + s_ * 2.6, c[1]), (c[0] + s_ * 6.8, c[1] - s_ * 5)], (210, 170, 70, 255), 0.7)
                pen.line([(c[0] + s_ * 2.6, c[1]), (c[0] + s_ * 6.8, c[1] + s_ * 5)], (210, 170, 70, 255), 0.7)
            pen.gleam([(c[0] - w_ + 1.6, c[1] - h_ + 2), (c[0] - w_ + 1.6, c[1] + h_ - 2)], 1.0, 70)
        elif name == "egypt_shield": # Mesir Kerajaan Baru: tinggi, puncak membulat, kulit sapi berbintik
            w_, h_ = 7.0, 14.0
            pts = [(c[0] - w_, c[1] + h_), (c[0] - w_, c[1] - h_ + w_)]
            pts += [(c[0] + math.cos(math.radians(a)) * w_, c[1] - h_ + w_ - math.sin(math.radians(a)) * w_) for a in range(180, -1, -15)]
            pts += [(c[0] + w_, c[1] + h_)]
            pen.poly(pts, fill=(196, 168, 120, 255), outline=(90, 64, 34, 255), width=0.7, mat="leather")
            for i in range(6):
                pen.ellipse((c[0] + ((i * 37) % 9) - 4, c[1] + ((i * 53) % 20) - 9), 1.8, 1.2, fill=(70, 48, 30, 255))
        elif name == "oxhide_shield":  # India Maurya: panjang sempit, kulit sapi pada rangka (Arrian)
            w_, h_ = 5.5, 16.0
            pen.poly([(c[0] - w_, c[1] - h_), (c[0] + w_, c[1] - h_), (c[0] + w_ * 0.9, c[1] + h_), (c[0] - w_ * 0.9, c[1] + h_)],
                     fill=(150, 112, 70, 255), outline=(80, 56, 30, 255), width=0.7, mat="leather")
            pen.line([(c[0], c[1] - h_ + 1), (c[0], c[1] + h_ - 1)], (90, 64, 36, 255), 0.5, caps=False)
        elif name == "tameng":       # Jawa: perisai kayu lonjong bermotif (rekonstruksi)
            pen.ellipse(c, 7.0, 13.0, fill=(110, 30, 20, 255), outline=(200, 160, 70, 255), width=0.8, mat="leather")
            pen.ellipse(c, 3.6, 7.0, fill=None, outline=(200, 160, 70, 255), width=0.5)
            pen.circle(c, 1.6, fill=(212, 172, 70, 255), mat="gold")
        else:                        # spara: perisai anyaman Persia (persegi, rotan/kulit)
            w_, h_ = 7.5, 13.0
            pen.poly([(c[0] - w_, c[1] - h_), (c[0] + w_, c[1] - h_), (c[0] + w_, c[1] + h_), (c[0] - w_, c[1] + h_)],
                     fill=(150, 120, 70, 255), outline=(80, 60, 30, 255), width=0.6, mat="canvas")
            for i in range(1, 9):
                yy = c[1] - h_ + i * 2 * h_ / 9
                pen.line([(c[0] - w_, yy), (c[0] + w_, yy)], (110, 86, 46, 255), 0.35, caps=False)
    elif name in ("round_shield_assyria", "viking_shield", "small_round_shield"):
        c = (x + facing * 1.4, y - 3)
        if name == "viking_shield":  # papan kayu bercat + umbo besi di tengah
            pen.circle(c, 14.0, fill=(150, 30, 30, 255), outline=(70, 50, 30, 255), width=0.9, mat="leather")
            for a in range(0, 360, 90):
                pen.chord((c[0] - 13.6, c[1] - 13.6), (c[0] + 13.6, c[1] + 13.6), a, a + 45, fill=(226, 214, 180, 255))
            for k in range(-2, 3):
                pen.line([(c[0] + k * 5, c[1] - math.sqrt(max(0, 196 - (k * 5) ** 2)) * 0.98),
                          (c[0] + k * 5, c[1] + math.sqrt(max(0, 196 - (k * 5) ** 2)) * 0.98)], (60, 44, 28, 120), 0.25, caps=False)
            pen.circle(c, 3.2, fill=(120, 122, 128, 255), outline=(60, 60, 64, 255), width=0.4, mat="metal")
        elif name == "round_shield_assyria":   # Asyur: bulat, logam/anyaman, berpola cincin
            pen.circle(c, 12.0, fill=(160, 130, 70, 255), outline=(90, 70, 36, 255), width=0.8, mat="metal")
            for r_ in (9.0, 6.0, 3.0):
                pen.arc(c, r_, r_, 0, 360, (110, 86, 44, 255), 0.5)
            pen.circle(c, 1.6, fill=(200, 170, 90, 255), mat="metal")
        else:                        # pelta kecil phalangite Makedonia (digantung di leher/bahu)
            pen.circle(c, 8.5, fill=(178, 132, 62, 255), outline=(110, 80, 36, 255), width=0.6, mat="metal")
            pen.circle(c, 5.5, fill=None, outline=(120, 86, 40, 255), width=0.4)
            for a in range(0, 360, 45):           # bintang/matahari Vergina (motif umum Makedonia; interpretasi)
                pen.line([c, (c[0] + math.cos(math.radians(a)) * 4.2, c[1] + math.sin(math.radians(a)) * 4.2)],
                         (120, 86, 40, 255), 0.45)
    elif name in ("gladius", "khopesh"):
        if name == "gladius":        # pedang pendek Romawi, bilah lurus berujung runcing
            pen.line([along(-3.5), along(0.4)], (120, 84, 44, 255), 1.3)
            pen.circle(along(-4.2), 1.0, fill=(200, 190, 160, 255), mat="metal")
            pen.line([perp(2.0, along(0.8)), perp(-2.0, along(0.8))], (180, 170, 140, 255), 1.1)
            pen.poly([perp(0.95, along(1.5)), perp(0.95, along(14)), along(17.5), perp(-0.95, along(14)), perp(-0.95, along(1.5))],
                     fill=(222, 226, 234, 255), outline=(120, 120, 130, 255), width=0.2)
        else:                        # khopesh Mesir: pedang sabit perunggu
            pen.line([along(-3.5), along(1.0)], (80, 60, 40, 255), 1.3)
            a0, a1 = along(1.0), along(9.5)
            hook = [(a1[0] + math.cos(ang + facing * (math.pi / 2) * u) * 5.0 * u + math.cos(ang) * 5 * u,
                     a1[1] + math.sin(ang + facing * (math.pi / 2) * u) * 5.0 * u + math.sin(ang) * 5 * u) for u in (0.2, 0.5, 0.8, 1.0)]
            pen.line([a0, a1] + hook, (200, 160, 90, 255), 1.4, mat="metal")
    elif name in ("pilum", "persian_spear", "sarissa", "ji"):
        if name in ("persian_spear", "ji"):  # dipegang tegak; persian_spear: ujung bawah bulat (relief Susa)
            ang = -math.pi / 2 + facing * 0.05
        elif name == "sarissa":      # tombak sangat panjang (±5–6 m) diarahkan mendatar ke depan
            ang = math.atan2(0.10, facing)
        ca2, sa2 = math.cos(ang), math.sin(ang)
        al = lambda d: (x + ca2 * d, y + sa2 * d)
        pp = lambda d, base: (base[0] - sa2 * d, base[1] + ca2 * d)
        back_, front_ = {"pilum": (-12, 22), "persian_spear": (-22, 30), "sarissa": (-40, 95), "ji": (-24, 34)}[name]
        pen.line([al(back_), al(front_)], (118, 86, 46, 255), 0.85)
        b = al(front_)
        if name == "pilum":          # leher besi panjang + mata kecil
            pen.line([b, al(front_ + 10)], (150, 150, 158, 255), 0.5, mat="metal")
            pen.poly([pp(0.9, al(front_ + 10)), al(front_ + 13), pp(-0.9, al(front_ + 10))], fill=(190, 190, 200, 255))
        elif name == "ji":           # halberd Tiongkok: mata tombak + bilah kapak menyamping (ge)
            pen.poly([pp(1.1, b), al(front_ + 6), pp(-1.1, b)], fill=(170, 140, 80, 255), mat="metal")
            pen.poly([pp(0.0, al(front_ - 2)), pp(facing * 6, al(front_ - 1)), pp(facing * 6, al(front_ - 3.5)),
                      pp(0.0, al(front_ - 4))], fill=(170, 140, 80, 255), mat="metal")
        else:
            pen.poly([pp(1.2, b), al(front_ + 6), pp(-1.2, b)], fill=(196, 196, 206, 255), mat="metal")
        if name == "persian_spear":
            pen.circle(al(back_), 2.0, fill=(200, 170, 90, 255), mat="gold")
    elif name == "dane_axe":         # kapak bergagang panjang (Viking/Anglo-Skandinavia akhir), dipegang tegak
        if abs(math.sin(ang)) > 0.5 and math.sin(ang) > 0:     # tangan menggantung -> gagang tegak, mata kapak di atas
            ang = -math.pi / 2 + facing * 0.12
            ca, sa = math.cos(ang), math.sin(ang)
            along = lambda d: (x + ca * d, y + sa * d)
            perp = lambda d, base=H: (base[0] - sa * d, base[1] + ca * d)
        pen.line([along(-10), along(30)], (110, 80, 46, 255), 0.9)
        b = along(28)
        pen.poly([perp(0, b), perp(facing * 6.5, along(24)), perp(facing * 7.5, along(31.5)), perp(0, along(30.5))],
                 fill=(196, 200, 210, 255), outline=(110, 110, 120, 255), width=0.25)
    elif name == "crossbow":         # busur silang perunggu Qin (dipegang dua tangan, diarahkan ke depan)
        pen.line([along(-6), along(18)], (100, 72, 40, 255), 1.4)
        mid = along(14)
        a_c = 90 if facing > 0 else 270
        pen.arc(mid, 1.5, 9.0, a_c - 70, a_c + 70, (70, 52, 30, 255), 1.0)
        pen.line([perp(9, along(12.5)), along(4), perp(-9, along(12.5))], (220, 220, 210, 255), 0.25, caps=False)
    elif name == "bamboo_bow":       # busur bambu setinggi pemanah (pasukan India menurut Arrian)
        pen.arc((x - facing * 4, y + 2), 7, 40, -75 if facing > 0 else 105, 75 if facing > 0 else 255, (176, 150, 80, 255), 1.0)
        pen.line([(x - facing * 2.2, y - 37), (x - facing * 2.2, y + 41)], (230, 225, 210, 255), 0.22, caps=False)
    elif name == "spear":
        a, b = along(-14), along(26)
        pen.line([a, b], (110, 80, 40, 255), 0.8)
        pen.poly([perp(1.2, b), along(31), perp(-1.2, b)], fill=(210, 215, 225, 255))
    elif name == "staff":
        pen.line([(x, y + 18), (x, y - 24)], (100, 70, 36, 255), 1.0)
        pen.arc((x, y - 26), 2.6, 3.0, 180, 360, (100, 70, 36, 255), 0.9)
    elif name == "staff_gold":
        pen.line([(x, y + 18), (x, y - 22)], GOLD, 1.0)
        pen.circle((x, y - 24.5), 2.4, fill=(120, 170, 255, 255), outline=GOLD_L, width=0.5)
    elif name == "bow":
        pen.arc((x - facing * 2, y), 4, 14, -70 if facing > 0 else 110, 70 if facing > 0 else 250, (110, 76, 36, 255), 0.8)
        pen.line([(x - facing * 0.6, y - 13), (x - facing * 0.6, y + 13)], (220, 220, 220, 255), 0.25, caps=False)
    elif name == "shield":
        cx_ = x + facing * 2
        pts = [(cx_ - 6, y - 8), (cx_ + 6, y - 8), (cx_ + 6, y + 2), (cx_, y + 9), (cx_ - 6, y + 2)]
        pen.poly(pts, fill=(22, 20, 18, 255), outline=GOLD, width=0.8)
        pen.text((cx_, y - 1.5), "RG", 5.0, GOLD)
    elif name in ("rifle", "rifle_fire"):
        a, b = along(-11), along(27)                      # senapan panjang era 1940-an: popor kayu, laras besi
        pen.line([a, b], (34, 34, 36, 255), 1.5)
        pen.line([along(-11), along(4)], (96, 66, 36, 255), 2.5)
        pen.line([along(5), perp(2.4, along(5))], (34, 34, 36, 255), 1.0)
        if name == "rifle_fire":                           # kilatan moncong: bintang oranye singkat di ujung laras
            tip = along(29)
            pts = []
            for i in range(10):
                r = 5.5 if i % 2 == 0 else 1.8
                ang2 = ang + i * math.pi / 5
                pts.append((tip[0] + math.cos(ang2) * r * 1.4 * (1 if i % 4 == 0 else 0.7), tip[1] + math.sin(ang2) * r))
            pen.poly(pts, fill=(255, 190, 70, 235))
            pen.circle(tip, 1.6, fill=(255, 245, 200, 255))
    elif name == "bamboo_spear":                          # bambu runcing
        a, b = along(-16), along(30)
        pen.line([a, b], (150, 130, 64, 255), 1.3)
        for k in (-6, 6, 18):
            pen.line([perp(0.8, along(k)), perp(-0.8, along(k))], (110, 92, 40, 255), 0.5, caps=False)
        pen.poly([perp(0.75, b), along(36), perp(-0.75, b)], fill=(176, 156, 84, 255))
    elif name == "flag_merah_putih":                      # bendera merah putih berkibar
        top = (x, y - 30)
        pen.line([(x, y + 12), top], (70, 58, 36, 255), 0.8)
        wv = math.sin(x * 0.3) * 1.4
        mid = (top[1] + 5 + wv * 0.5)
        pen.poly([top, (x - facing * 17, top[1] + 1 + wv), (x - facing * 17, mid + 1 + wv), (x, mid)],
                 fill=(206, 32, 41, 255))
        pen.poly([(x, mid), (x - facing * 17, mid + 1 + wv), (x - facing * 17, top[1] + 11 + wv), (x, top[1] + 10)],
                 fill=(244, 244, 240, 255), outline=(120, 120, 120, 255), width=0.2)
    elif name == "pistol":
        pen.line([H, along(6)], (40, 40, 44, 255), 1.4)
        pen.line([H, perp(2.4)], (40, 40, 44, 255), 1.1)
    elif name == "flag":
        top = (x, y - 26)
        pen.line([(x, y + 14), top], (60, 50, 30, 255), 0.8)
        wv = math.sin(x * 0.3) * 1.2
        pen.poly([top, (x - facing * 15, top[1] + 1 + wv), (x - facing * 15, top[1] + 10 + wv), (x, top[1] + 9)],
                 fill=(14, 14, 16, 255), outline=GOLD, width=0.4)
        pen.text((x - facing * 7.5, top[1] + 5.2), "RG", 4.0, GOLD)
    elif name == "scroll":
        pen.poly([(x - 2, y - 7), (x + 5, y - 7), (x + 5, y + 4), (x - 2, y + 4)], fill=C("cream"))
        pen.circle((x - 2, y - 7), 1.2, fill=(170, 140, 90, 255))
        pen.circle((x - 2, y + 4), 1.2, fill=(170, 140, 90, 255))
    elif name == "chess_king":
        pen.poly([(x - 2.4, y - 2), (x + 2.4, y - 2), (x + 3, y + 1), (x - 3, y + 1)], fill=GOLD)
        pen.poly([(x - 1.6, y - 2), (x - 1.1, y - 8), (x + 1.1, y - 8), (x + 1.6, y - 2)], fill=GOLD)
        pen.circle((x, y - 9), 1.6, fill=GOLD)
        pen.line([(x, y - 13), (x, y - 10.5)], GOLD, 0.5)
        pen.line([(x - 1.1, y - 12), (x + 1.1, y - 12)], GOLD, 0.5)
    elif name == "crown_held":
        draw_crown(pen, (x, y - 4), 3.6, GOLD)
    elif name == "pocket_watch":
        pen.line([H, (x, y - 4)], GOLD, 0.25, caps=False)
        pen.circle((x, y + 1.8), 2.4, fill=GOLD, outline=GOLD_L, width=0.3)
        pen.circle((x, y + 1.8), 1.6, fill=(240, 236, 220, 255))
    elif name == "mask":
        pen.ellipse((x, y - 3), 4.4, 2.0, fill=GOLD)
        for s in (-1, 1):
            pen.ellipse((x + s * 1.9, y - 3), 1.1, 0.7, fill=INK)
    elif name == "magnifier":
        c = along(5)
        pen.line([H, c], (60, 40, 20, 255), 0.9)
        pen.circle(along(8.4), 3.2, fill=(180, 220, 255, 90), outline=GOLD, width=0.6)
    elif name == "globe":
        pen.circle((x, y - 5), 4.6, fill=(30, 80, 150, 255), outline=GOLD, width=0.5)
        pen.ellipse((x, y - 5), 4.6, 1.4, outline=GOLD, width=0.25)
    elif name == "money_bag":
        pen.circle((x, y + 4.5), 4.2, fill=(150, 120, 60, 255))
        pen.poly([(x - 1.4, y), (x + 1.4, y), (x + 2.2, y + 1.2), (x - 2.2, y + 1.2)], fill=(150, 120, 60, 255))
        pen.text((x, y + 4.8), "$", 4.0, (60, 40, 10, 255), "subtitle")
    elif name == "gavel":
        hd = along(7)
        pen.line([H, hd], (90, 60, 30, 255), 0.8)
        pen.line([perp(2.4, hd), perp(-2.4, hd)], (90, 60, 30, 255), 2.2)
    elif name == "torch":
        pen.line([(x, y + 6), (x, y - 6)], (90, 60, 30, 255), 1.0)
        pen.poly([(x - 2, y - 6), (x, y - 12), (x + 2, y - 6)], fill=(255, 150, 40, 255))
        pen.poly([(x - 1, y - 6), (x, y - 9.5), (x + 1, y - 6)], fill=(255, 230, 120, 255))
    elif name == "wrench":
        pen.line([H, along(7)], (160, 160, 170, 255), 1.0)
        pen.arc(along(8.2), 1.6, 1.6, 0, 300, (160, 160, 170, 255), 0.8)
    elif name == "hoe":
        top = (x, y - 18)
        pen.line([(x, y + 6), top], (110, 80, 40, 255), 0.8)
        pen.poly([top, (top[0] + facing * 5, top[1] + 1), (top[0] + facing * 5, top[1] + 4)], fill=(150, 150, 160, 255))
    elif name == "basket":
        pen.ellipse((x, y + 5), 5.4, 3.6, fill=(160, 110, 50, 255), outline=(110, 70, 30, 255), width=0.4)
        pen.circle((x - 2, y + 2.6), 1.3, fill=(220, 60, 40, 255))
        pen.circle((x + 1.5, y + 2.4), 1.3, fill=(90, 170, 60, 255))
    elif name == "shopping_bag":
        pen.poly([(x - 4, y + 2), (x + 4, y + 2), (x + 4.6, y + 10), (x - 4.6, y + 10)], fill=(14, 14, 16, 255),
                 outline=GOLD, width=0.4)
        pen.arc((x, y + 2), 2.2, 2.0, 180, 360, GOLD, 0.35)
        draw_crown(pen, (x, y + 6.4), 1.6, GOLD)
    elif name == "prayer_beads":
        for i in range(10):
            a = i / 10 * math.pi * 2
            pen.circle((x + math.cos(a) * 2.6, y + 3 + math.sin(a) * 3.4), 0.55, fill=(120, 80, 40, 255))
    elif name == "hologram":
        pts = [(x + facing * 2, y - 12), (x + facing * 16, y - 15), (x + facing * 16, y - 3), (x + facing * 2, y - 1)]
        pen.poly(pts, fill=(80, 170, 255, 80), outline=(140, 210, 255, 220), width=0.4)
        pen.line([(x + facing * 5, y - 6), (x + facing * 8, y - 9), (x + facing * 11, y - 7), (x + facing * 14, y - 12)],
                 (190, 235, 255, 255), 0.35)
    elif name == "coffee":
        pen.arc((x + facing * 3.4, y - 1.6), 1.7, 1.9, 0, 360, (206, 200, 188, 255), 0.8)
        pen.poly([(x - 3.1, y - 5), (x + 3.1, y - 5), (x + 2.7, y + 2.2), (x - 2.7, y + 2.2)], fill=(232, 226, 212, 255), outline=(150, 142, 126, 255), width=0.25)
        pen.poly([(x - 3.1, y - 5), (x - 1.2, y - 5), (x - 1.1, y + 2.2), (x - 2.7, y + 2.2)], fill=(196, 188, 172, 255))
        pen.ellipse((x, y - 5), 3.1, .8, fill=(52, 28, 14, 255), outline=(232, 226, 212, 255), width=0.3)
    elif name == "pointer":
        pen.line([H, along(16)], (180, 140, 60, 255), 0.45)
    elif name == "trophy":
        pen.poly([(x - 3, y - 7), (x + 3, y - 7), (x + 1, y - 2), (x - 1, y - 2)], fill=GOLD)
        pen.poly([(x - 2, y + 1), (x + 2, y + 1), (x + 1, y - 2), (x - 1, y - 2)], fill=GOLD_L)
    elif name == "cane":            # tongkat lansia (ujung menyentuh tanah)
        pen.line([(x, y - 1.5), (x + facing * 1.2, y + 30 * FOOT_Y / _FOOT_Y0 - 9)], (90, 60, 32, 255), 1.0, mat="leather")
        pen.arc((x - facing * 1.6, y - 1.5), 1.8, 1.6, 180, 360, (90, 60, 32, 255), 1.0)
    elif name == "spatula":
        pen.line([H, along(9)], (40, 40, 44, 255), 0.8)
        pen.poly([perp(1.8, along(9)), perp(-1.8, along(9)), perp(-2.2, along(14)), perp(2.2, along(14))],
                 fill=(200, 200, 208, 255))
    elif name == "frying_pan":
        pen.line([H, along(7)], (30, 30, 32, 255), 1.1)
        c = along(12)
        pen.ellipse(c, 5.2, 2.2, fill=(34, 34, 38, 255), outline=(120, 120, 128, 255), width=0.4)
        pen.ellipse((c[0], c[1] - 0.6), 2.2, 0.9, fill=(250, 215, 90, 255))   # telur
    elif name == "clipboard":
        pen.poly([(x - 4.5, y - 7), (x + 4.5, y - 7), (x + 4.5, y + 4), (x - 4.5, y + 4)], fill=(150, 110, 60, 255))
        pen.poly([(x - 3.6, y - 5.8), (x + 3.6, y - 5.8), (x + 3.6, y + 3.2), (x - 3.6, y + 3.2)], fill=(245, 243, 236, 255))
        pen.line([(x - 1.6, y - 7.3), (x + 1.6, y - 7.3)], (170, 170, 180, 255), 1.0, caps=False)
        for i in range(3):
            pen.line([(x - 2.6, y - 3.6 + i * 2.2), (x + 2.6, y - 3.6 + i * 2.2)], (150, 150, 160, 255), 0.25, caps=False)
    elif name == "flask":            # labu kimia
        pen.poly([(x - 1, y - 9), (x + 1, y - 9), (x + 1, y - 5), (x + 4, y + 1), (x - 4, y + 1), (x - 1, y - 5)],
                 fill=(200, 230, 255, 120), outline=(220, 235, 250, 255), width=0.35)
        pen.poly([(x + 3.0, y - 1), (x + 4, y + 1), (x - 4, y + 1), (x - 3.0, y - 1)], fill=(80, 220, 140, 220))
    elif name == "test_tube":
        pen.poly([(x - 0.9, y - 8), (x + 0.9, y - 8), (x + 0.9, y + 1), (x - 0.9, y + 1)], fill=(200, 230, 255, 110),
                 outline=(220, 235, 250, 255), width=0.3)
        pen.poly([(x - 0.9, y - 2), (x + 0.9, y - 2), (x + 0.9, y + 1), (x - 0.9, y + 1)], fill=(230, 80, 90, 230))
    elif name == "paint_brush":
        pen.line([H, along(10)], (150, 100, 50, 255), 0.6)
        pen.line([along(10), along(12.5)], (40, 90, 200, 255), 1.0)
    elif name == "palette":
        pen.ellipse((x, y + 1), 6.0, 4.0, fill=(200, 160, 110, 255), outline=(150, 110, 70, 255), width=0.3)
        for i, cc in enumerate(((220, 40, 40), (40, 90, 220), (250, 210, 40), (40, 170, 80))):
            pen.circle((x - 3.5 + i * 2.4, y - 0.2 + (i % 2) * 1.2), 0.8, fill=cc + (255,))
    elif name == "guitar":
        b = along(-2)
        pen.ellipse(b, 5.0, 6.0, fill=(170, 100, 40, 255), outline=(90, 50, 20, 255), width=0.4)
        pen.circle(b, 1.5, fill=(30, 20, 10, 255))
        pen.line([b, along(18)], (70, 40, 20, 255), 1.0)
    elif name == "ball":
        pen.circle((x, y + 3.5), 3.4, fill=WHITE, outline=(40, 40, 40, 255), width=0.3)
        pen.poly([(x - 1.2, y + 2.4), (x + 1.2, y + 2.4), (x + 1.6, y + 4.2), (x, y + 5.2), (x - 1.6, y + 4.2)], fill=INK)
    elif name == "umbrella":          # payung lebar: delapan bilah kain bertingkat terang, rusuk, gagang kayu
        tx, ty, rw, rh = x - 6, y - 40, 27.0, 13.0          # tiang tinggi di samping kepala, digenggam di depan bahu
        pen.line([(x + .4, y + 3), (tx, ty - rh + 1)], (70, 72, 80, 255), 0.9)
        tepi = [(tx + rw * math.cos(math.pi * (1 - q / 6)), ty + (1.3 if q % 2 else 0)) for q in range(7)]
        def lengkung(q, n=9):          # rusuk melengkung dari puncak ke tepi
            ex = tepi[q][0] - tx; return [(tx + ex * math.sin(u / n * math.pi / 2), ty - rh * math.cos(u / n * math.pi / 2)) for u in range(n + 1)]
        for q in range(6):
            a, b = lengkung(q), lengkung(q + 1); mx = (tepi[q][0] + tepi[q + 1][0]) / 2; k = (.62, .86, 1.12, 1.28, 1.0, .74)[q]
            pen.poly(a + [(mx, ty - 1.6)] + b[::-1], fill=tuple(int(min(255, v * k)) for v in (132, 26, 34)) + (255,), outline=(70, 12, 18, 255), width=0.25)
        for q in range(1, 6): pen.line(lengkung(q), (196, 92, 88, 255), 0.22)
        pen.line([(tx, ty - rh - 2.2), (tx, ty - rh + .4)], (190, 160, 96, 255), 0.8)
        pen.line([(x + .4, y + 1), (x + .6, y + 6)], (120, 76, 40, 255), 1.6); pen.arc((x + 2.2, y + 6), 1.7, 1.9, 0, 180, (120, 76, 40, 255), 1.3)
    elif name == "lantern":
        pen.line([H, (x, y + 2)], (60, 50, 30, 255), 0.4)
        pen.poly([(x - 2.4, y + 2), (x + 2.4, y + 2), (x + 3, y + 8), (x - 3, y + 8)], fill=(255, 200, 90, 230),
                 outline=GOLD, width=0.5)
        pen.line([(x - 3.2, y + 8.2), (x + 3.2, y + 8.2)], GOLD, 0.8)
    elif name == "photo":          # foto cetak berbingkai putih: dua orang di bawah matahari sore
        pen.poly([(x - 7.2, y - 7.4), (x + 7.2, y - 7.4), (x + 7.2, y + 4.2), (x - 7.2, y + 4.2)], fill=(244, 240, 230, 255), outline=(150, 140, 124, 255), width=0.3)
        pen.poly([(x - 6.2, y - 6.4), (x + 6.2, y - 6.4), (x + 6.2, y + 2.2), (x - 6.2, y + 2.2)], fill=(226, 150, 88, 255))
        pen.poly([(x - 6.2, y - 0.6), (x + 6.2, y - 1.2), (x + 6.2, y + 2.2), (x - 6.2, y + 2.2)], fill=(92, 74, 62, 255))
        pen.circle((x + 3.2, y - 3.9), 1.3, fill=(255, 226, 160, 255))
        for q, k in ((-2.4, 1.0), (0.4, 1.12)):
            pen.circle((x + q, y - 3.0 * k), 1.15, fill=(30, 26, 26, 255)); pen.line([(x + q, y - 1.8 * k), (x + q, y + 1.4)], (30, 26, 26, 255), 1.5)
    elif name == "flower":          # setangkai bunga putih
        a_, b_ = (x - 1.0 * facing, y + 4.5), (x + 1.6 * facing, y - 7.0)
        pen.line([a_, b_], (74, 112, 62, 255), 0.7); pen.line([(x + .3 * facing, y - 1.0), (x + 3.0 * facing, y - 2.6)], (86, 128, 70, 255), 0.9)
        for q in range(6): pen.circle((b_[0] + 1.7 * math.cos(q * math.pi / 3), b_[1] + 1.7 * math.sin(q * math.pi / 3)), 1.25, fill=(246, 243, 236, 255))
        pen.circle(b_, 1.0, fill=(236, 190, 84, 255))
    elif name.startswith("bendera_puncak"):          # tiang sampai ke tanah, kain merah berkibar (fase di belakang titik dua); tanpa tulisan
        fz = int(name.split(":")[1]) / 12 * 2 * math.pi if ":" in name else 0.0; top = (x, y - 31); N_ = 14
        pen.line([(x, y + 46), top], (176, 170, 158, 255), 1.0); pen.circle((x, top[1] - 1), 1.1, fill=GOLD)
        at = [(x + facing * 24 * q / N_, top[1] + 1 + 2.2 * (q / N_) * math.sin(fz - q * .62)) for q in range(N_ + 1)]
        pen.poly(at + [(a_[0], a_[1] + 14 - 1.2 * q / N_) for q, a_ in reversed(list(enumerate(at)))], fill=(188, 32, 24, 255), outline=(120, 16, 12, 255), width=0.35)
        for q in (4, 8, 11): pen.line([(at[q][0], at[q][1] + 1), (at[q][0] + .8 * facing, at[q][1] + 12.4)], (150, 22, 18, 150), 0.8)
    elif name == "joran":          # joran melengkung ke arah air, senar turun ke permukaan
        J = [(x + facing * (-7 + 39 * q / 12), y + 5 - 30 * (q / 12) ** .85) for q in range(13)]; pen.line(J, (122, 84, 44, 255), 1.0); pen.line([J[0], J[3]], (44, 34, 28, 255), 1.7); pen.circle((x + facing * 1.5, y + 1.6), 1.5, fill=(170, 172, 180, 255))
        pen.line([J[-1], (J[-1][0] + facing * 1.5, y + 40)], (236, 238, 242, 170), 0.3, caps=False); pen.circle((J[-1][0] + facing * 1.5, y + 40), 1.2, fill=(206, 44, 34, 255))
    elif name.startswith("tongkat"):          # tongkat pendaki: ujungnya di titik tanah (dx, dy) dari tangan
        dx_, dy_ = (float(q) for q in name.split(":")[1:3]) if ":" in name else (2.0 * facing, 44.0); L_ = math.hypot(dx_, dy_) or 1.0; ux_, uy_ = dx_ / L_, dy_ / L_
        pen.line([(x + dx_, y + dy_), (x - ux_ * 7, y - uy_ * 7)], (118, 80, 44, 255), 1.15); pen.line([(x + ux_ * 1.5, y + uy_ * 1.5), (x - ux_ * 6, y - uy_ * 6)], (40, 34, 30, 255), 1.5)
    elif name.startswith("sapu_lantai"):          # gagang dari dua tangan ke lantai, ijuk mengikuti ayunan
        q_ = float(name.split(":")[1]) if ":" in name else 0.0; b_ = (x + facing * (8 + q_ * .8), y + 36); t_ = (x - facing * 5.5, y - 24); pen.line([t_, b_], (150, 108, 62, 255), 1.1)
        pen.poly([(b_[0] - 1.6, b_[1] - 5), (b_[0] + 1.6, b_[1] - 5), (b_[0] + 6 + q_ * .3, b_[1] + 3.6), (b_[0] - 5 + q_ * .3, b_[1] + 3.6)], fill=(206, 168, 96, 255), outline=(120, 90, 40, 255), width=0.35)
        for w_ in (-3, 0, 3): pen.line([(b_[0] + w_ * .3, b_[1] - 4), (b_[0] + w_ + q_ * .3, b_[1] + 3.2)], (150, 112, 54, 255), 0.35)
    elif name == "compass":
        pen.circle((x, y + 1.5), 2.8, fill=GOLD, outline=GOLD_L, width=0.3)
        pen.circle((x, y + 1.5), 2.0, fill=(240, 236, 220, 255))
        pen.poly([(x, y - 0.2), (x + 0.5, y + 1.5), (x, y + 3.2), (x - 0.5, y + 1.5)], fill=(200, 40, 40, 255))
    elif name == "telescope":
        a, b = along(-3), along(14)
        pen.line([a, b], (120, 90, 40, 255), 1.6, mat="leather")
        pen.line([along(9), b], GOLD, 2.2, mat="gold")
    elif name == "map":
        pen.poly([(x - 8, y - 6), (x - 3, y - 5), (x + 2, y - 6), (x + 7, y - 5), (x + 7, y + 3), (x + 2, y + 2),
                  (x - 3, y + 3), (x - 8, y + 2)], fill=(225, 205, 160, 255), outline=(150, 120, 70, 255), width=0.3)
        pen.line([(x - 6, y - 2), (x - 2, y), (x + 1, y - 3), (x + 5, y - 1)], (180, 40, 40, 255), 0.35)
        pen.text((x + 5, y - 1.2), "x", 2.0, (180, 40, 40, 255), "subtitle")
    elif name == "newspaper":
        pen.poly([(x - 6, y - 7), (x + 6, y - 7), (x + 6, y + 3), (x - 6, y + 3)], fill=(232, 228, 214, 255),
                 outline=(150, 150, 150, 255), width=0.3)
        pen.line([(x - 5, y - 5.6), (x + 5, y - 5.6)], INK, 0.9, caps=False)
        for i in range(4):
            pen.line([(x - 5, y - 3 + i * 1.6), (x - 0.5, y - 3 + i * 1.6)], (130, 130, 130, 255), 0.25, caps=False)
        pen.poly([(x + 0.5, y - 3.3), (x + 5, y - 3.3), (x + 5, y + 1.6), (x + 0.5, y + 1.6)], fill=(120, 120, 128, 255))
    elif name == "credit_card":
        pen.poly([(x - 3.2, y - 2), (x + 3.2, y - 2), (x + 3.2, y + 2), (x - 3.2, y + 2)], fill=(20, 20, 24, 255),
                 outline=GOLD, width=0.3)
        pen.poly([(x - 2.4, y - 0.8), (x - 1.0, y - 0.8), (x - 1.0, y + 0.4), (x - 2.4, y + 0.4)], fill=GOLD)
    elif name == "cash":
        for i in range(3):
            pen.poly([(x - 4, y - 1.5 - i * 0.6), (x + 4, y - 1.5 - i * 0.6), (x + 4, y + 1.5 - i * 0.6),
                      (x - 4, y + 1.5 - i * 0.6)], fill=(90, 160, 110, 255), outline=(40, 90, 60, 255), width=0.25)
        pen.line([(x - 0.6, y - 3), (x - 0.6, y + 1.5)], (230, 230, 200, 255), 0.5, caps=False)
    elif name == "coin":
        pen.circle((x, y), 2.0, fill=GOLD, outline=GOLD_L, width=0.35)
    elif name == "handcuffs":
        for dx_ in (-2.2, 2.2):
            pen.circle((x + dx_, y + 2), 1.8, outline=(190, 190, 200, 255), width=0.6)
        pen.line([(x - 0.6, y + 2), (x + 0.6, y + 2)], (190, 190, 200, 255), 0.5)
    elif name == "keris":            # keris berluk (Nusantara)
        pts = [H]
        for i in range(1, 9):
            pts.append(perp(0.9 * (1 if i % 2 else -1), along(2 + i * 2.2)))
        pts.append(along(22))
        pen.line(pts, (200, 205, 215, 255), 1.0, mat="metal")
        pen.line([perp(1.8, along(1.5)), perp(-2.6, along(1.5))], (120, 80, 40, 255), 1.4)
        pen.line([H, along(-3)], (120, 80, 40, 255), 1.3)
    elif name == "katana":
        tip = along(28)
        pen.line([along(-5), along(1)], (30, 30, 34, 255), 1.1)
        pen.ellipse(along(1.3), 1.6, 1.6, fill=GOLD)
        mid = perp(0.8, along(16))
        pen.line([along(2), mid, tip], (225, 230, 238, 255), 0.9, mat="metal")
    elif name == "axe":
        top = along(16)
        pen.line([H, top], (110, 80, 40, 255), 0.9)
        pen.poly([perp(0.5, top), perp(4.5, along(13)), perp(5.0, along(18)), perp(0.5, along(17))],
                 fill=(180, 185, 195, 255), mat="metal")
    elif name == "crook":            # tongkat gembala firaun
        top = (x, y - 16)
        pen.line([(x, y + 6), top], GOLD, 1.0)
        pen.arc((x + facing * 2, top[1]), 2.2, 2.4, 180, 360, GOLD, 1.0)
        for k in range(4):
            pen.line([(x - 0.7, y - 12 + k * 4), (x + 0.7, y - 12 + k * 4)], (40, 80, 170, 255), 1.2, caps=False)
    elif name == "hammer":
        hd = along(13)
        pen.line([along(-2.5), hd], (150, 100, 52, 255), 1.5)
        pen.line([perp(3.8, hd), perp(-2.6, hd)], (150, 152, 162, 255), 3.0, mat="metal")
    elif name == "shovel":
        pen.line([(x, y - 8), (x, y + 16)], (120, 85, 45, 255), 0.8)
        pen.poly([(x - 2.4, y + 16), (x + 2.4, y + 16), (x + 2.0, y + 21), (x, y + 22.5), (x - 2.0, y + 21)],
                 fill=(150, 150, 158, 255), mat="metal")
        pen.line([(x - 1.6, y - 8), (x + 1.6, y - 8)], (40, 40, 44, 255), 0.8)
    elif name == "fishing_rod":
        tip = along(30)
        pen.line([along(-4), tip], (60, 50, 40, 255), 0.5)
        pen.line([tip, (tip[0], tip[1] + 16)], (230, 230, 230, 150), 0.2, caps=False)
        pen.circle(along(1), 1.2, fill=(160, 160, 170, 255))
    elif name == "protest_sign":
        top = (x, y - 22)
        pen.line([(x, y + 6), top], (120, 85, 45, 255), 0.7)
        pen.poly([(x - 8, top[1] - 7), (x + 8, top[1] - 7), (x + 8, top[1] + 3), (x - 8, top[1] + 3)],
                 fill=(240, 236, 224, 255), outline=(60, 60, 60, 255), width=0.3)
        pen.text((x, top[1] - 2), "SUARA!", 3.0, (180, 30, 30, 255), "subtitle")
    elif name == "ballot_box":
        pen.poly([(x - 5.5, y + 0.5), (x + 5.5, y + 0.5), (x + 5.5, y + 9), (x - 5.5, y + 9)], fill=(235, 235, 240, 180),
                 outline=(200, 200, 210, 255), width=0.4)
        pen.line([(x - 2, y + 0.6), (x + 2, y + 0.6)], INK, 0.6, caps=False)
        pen.poly([(x - 1.4, y - 3.5), (x + 1.4, y - 3.5), (x + 1.4, y + 0.6), (x - 1.4, y + 0.6)], fill=WHITE)
    elif name == "balloon":
        top = (x + facing * 2, y - 22)
        pen.line([H, (top[0], top[1] + 4)], (220, 220, 220, 200), 0.2, caps=False)
        pen.ellipse(top, 3.6, 4.4, fill=C(("#A3202A")))
        pen.arc((top[0] - 1.2, top[1] - 1.6), 1.4, 1.8, 200, 280, (255, 255, 255, 160), 0.5)
    elif name == "rice_bowl":
        pen.chord((x - 4, y - 1), (x + 4, y + 5), 0, 180, fill=(235, 235, 240, 255), outline=(120, 130, 170, 255), width=0.3)
        pen.chord((x - 3.6, y - 2.2), (x + 3.6, y + 1.6), 180, 360, fill=(250, 250, 245, 255))
    elif name == "first_aid":
        pen.poly([(x - 5, y + 0.5), (x + 5, y + 0.5), (x + 5, y + 7), (x - 5, y + 7)], fill=WHITE, outline=(170, 30, 30, 255),
                 width=0.4)
        pen.line([(x - 1.8, y + 3.8), (x + 1.8, y + 3.8)], (200, 30, 30, 255), 1.0, caps=False)
        pen.line([(x, y + 2), (x, y + 5.6)], (200, 30, 30, 255), 1.0, caps=False)
    elif name == "key":
        pen.circle((x, y - 1.6), 1.6, outline=GOLD, width=0.6)
        pen.line([(x, y), (x, y + 5)], GOLD, 0.6, caps=False)
        pen.line([(x, y + 4), (x + 1.4, y + 4)], GOLD, 0.6, caps=False)
    elif name == "envelope":
        pen.poly([(x - 4.5, y - 2.5), (x + 4.5, y - 2.5), (x + 4.5, y + 3), (x - 4.5, y + 3)], fill=(240, 236, 224, 255),
                 outline=(150, 140, 120, 255), width=0.3)
        pen.line([(x - 4.5, y - 2.5), (x, y + 0.8), (x + 4.5, y - 2.5)], (150, 140, 120, 255), 0.3)
        pen.circle((x, y + 0.8), 0.9, fill=(160, 30, 30, 255))
    elif name == "teacup":
        pen.chord((x - 2.6, y - 2), (x + 2.6, y + 3), 0, 180, fill=WHITE, outline=GOLD, width=0.3)
        pen.arc((x + 2.8, y + 0.6), 1.0, 1.0, 270, 90, WHITE, 0.4)
    elif name == "smartphone_selfie":
        tip = along(8)
        pen.line([H, tip], (40, 40, 44, 255), 0.5)
        pen.poly([perp(1.6, tip), perp(-1.6, tip), perp(-1.6, along(11)), perp(1.6, along(11))], fill=(20, 20, 26, 255),
                 outline=(150, 150, 160, 255), width=0.3)
    elif name == "box":            # kardus dibawa dua tangan
        pen.poly([(x - 8, y - 9), (x + 8, y - 9), (x + 8, y + 3), (x - 8, y + 3)], fill=(168, 122, 72, 255),
                 outline=(110, 76, 40, 255), width=0.4)
        pen.line([(x - 8, y - 6), (x + 8, y - 6)], (196, 160, 110, 255), 0.8, caps=False)
        pen.line([(x, y - 9), (x, y - 6)], (110, 76, 40, 255), 0.3, caps=False)
    elif name == "broom":          # sapu: gagang miring + ijuk
        base = along(-14)
        tip = along(16)
        pen.line([base, tip], (120, 84, 44, 255), 0.8)
        pen.poly([perp(1.5, tip), perp(-1.5, tip), perp(-4.5, along(23)), perp(4.5, along(23))], fill=(196, 160, 90, 255),
                 outline=(120, 90, 40, 255), width=0.3)
    elif name == "spoon":
        tip = along(6)
        pen.line([H, tip], (200, 200, 210, 255), 0.5)
        pen.ellipse(tip, 1.0, 0.7, fill=(210, 210, 220, 255))
    else:
        raise KeyError(f"Properti tidak dikenal: {name}")


PROPS = ["book", "notepad", "tablet", "laptop", "phone", "briefcase", "megaphone", "microphone", "camera", "sword",
         "spear", "staff", "staff_gold", "bow", "shield", "rifle", "pistol", "flag", "scroll",
         "bamboo_spear", "flag_merah_putih",
         "aspis", "aspis_lambda", "aspis_owl", "aspis_pegasus", "kite_shield", "heater_shield", "heater_templar",
         "heater_royal", "pelte", "longsword", "greatsword", "xiphos", "dory", "dory_level", "javelin", "longbow", "arrow", "lance", "halberd",
         "scutum", "egypt_shield", "oxhide_shield", "tameng", "spara", "round_shield_assyria", "viking_shield",
         "small_round_shield", "gladius", "khopesh", "pilum", "persian_spear", "sarissa", "ji", "dane_axe", "crossbow",
         "bamboo_bow", "chess_king",
         "crown_held", "pocket_watch", "mask", "magnifier", "globe", "money_bag", "gavel", "torch", "wrench", "hoe",
         "basket", "shopping_bag", "prayer_beads", "hologram", "coffee", "pointer", "trophy",
         # v3: profesi, sejarah, sehari-hari
         "cane", "spatula", "frying_pan", "clipboard", "flask", "test_tube", "paint_brush", "palette", "guitar", "ball",
         "umbrella", "lantern", "compass", "telescope", "map", "newspaper", "credit_card", "cash", "coin", "handcuffs",
         "keris", "katana", "axe", "crook", "hammer", "shovel", "fishing_rod", "protest_sign", "ballot_box", "balloon",
         "rice_bowl", "first_aid", "key", "envelope", "teacup", "smartphone_selfie",
         # v4: aktivitas sehari-hari
         "box", "broom", "spoon",
         # v5: gerak bertujuan
         "photo", "flower", "bendera_puncak", "joran", "tongkat", "sapu_lantai"]


HORSE_COAT = {"bay": (108, 66, 36), "black": (34, 30, 30), "grey": (150, 148, 144), "white": (214, 210, 200),
              "chestnut": (140, 78, 40), "dun": (176, 140, 92)}
CAPARISON = {"caparison_templar": ("white", (236, 232, 222), (176, 20, 26)),
             "caparison_royal": ("bay", (28, 44, 120), (212, 172, 70)),
             "caparison_red": ("grey", (140, 24, 28), (212, 172, 70)),
             "greek_cloth": ("bay", (130, 30, 30), None),
             "persian_cloth": ("grey", (70, 40, 110), (212, 172, 70))}
GAIT = {  # (amplitudo ayun kaki derajat, angkat lutut, offset fase per kaki [depan-dekat, depan-jauh, belakang-dekat, belakang-jauh], bob)
    "stand": (0, 0, (0, 0, 0, 0), 0.0),
    "walk": (18, 0.5, (0.0, 0.5, 0.75, 0.25), 0.6),
    "trot": (26, 0.8, (0.0, 0.5, 0.5, 0.0), 1.4),
    "gallop": (38, 1.0, (0.0, 0.12, 0.55, 0.45), 2.6),
}
HORSE_BACK = 62.0     # tinggi punggung kuda dari tanah (unit rig; manusia 89) — dipakai pose berkuda


def horse_bob(gait, phase):
    return GAIT.get(gait, GAIT["stand"])[3] * math.sin(phase * 4 * math.pi)


def draw_horse(pen, hip, f, phase, gait="stand", style="bay", rim=(70, 58, 34, 255), layer="all", saddle=True):
    """Kuda perang tampak samping (proporsi: kedalaman badan ≈ panjang kaki, panjang badan ≈ 1,4x tinggi punggung).
    Pinggul penunggang di `hip`; telapak kuku di tanah rig."""
    coat_name, cloth, trim = ("bay", None, None)
    if style in CAPARISON:
        coat_name, cloth, trim = CAPARISON[style]
    elif style in HORSE_COAT:
        coat_name = style
    coat = C(HORSE_COAT.get(coat_name, HORSE_COAT["bay"]))
    x, y = hip
    ground = y + HORSE_BACK - 1.0 - horse_bob(gait, phase)
    amp, lift, offs, _ = GAIT.get(gait, GAIT["stand"])
    top = y + 3                                   # garis punggung (di bawah pelana)
    by = top + 15                                 # tengah badan
    belly = by + 14

    def leg(base, k, far):
        ph = (phase + offs[k]) % 1.0
        sw = math.sin(ph * 2 * math.pi)
        a = math.radians(amp * sw * (1 if k < 2 else 0.85))
        up = max(0.0, math.cos(ph * 2 * math.pi)) * lift if amp else 0.0      # lutut terlipat saat fase ayun
        L = ground - base[1]
        knee = (base[0] + f * math.sin(a) * L * 0.48, base[1] + math.cos(a) * L * 0.48 - up * 2)
        fold = (1 if k < 2 else -1) * f * up * 7          # depan: kuku terlipat ke belakang; belakang: ke depan
        hoof = (knee[0] + f * math.sin(a) * L * 0.4 - fold, min(ground, knee[1] + L * 0.52 * (1 - 0.3 * up)))
        col = shade(coat, 0.7 if far else 1.0)
        w = 5.2 if k < 2 else 5.8
        limb(pen, (base, knee, hoof), col, rim, w - (0.6 if far else 0), mat="leather")
        pen.ellipse((hoof[0] + f * 0.8, hoof[1] - 0.9), 3.0, 1.6, fill=(28, 24, 20, 255))
        pen.line([(hoof[0] - 2.6, hoof[1] - 2.6), (hoof[0] + 2.6, hoof[1] - 2.6)], shade(col, 0.8), 0.5, caps=False)

    fronts, rears = (x + f * 20, belly - 6), (x - f * 20, belly - 6)
    if layer in ("far", "all"):
        leg((fronts[0] - f * 2.5, fronts[1]), 1, True)
        leg((rears[0] - f * 2.5, rears[1]), 3, True)
        sway = math.sin(phase * 2 * math.pi) * (3 if amp else 1)            # ekor
        tb = (x - f * 33, top + 4)
        pen.poly([tb, (tb[0] - f * 8 + sway, tb[1] + 12), (tb[0] - f * 6 + sway, tb[1] + 30), (tb[0] + f * 1, tb[1] + 16),
                  (tb[0] + f * 3, tb[1] + 1)], fill=shade(coat, 0.42), mat="satin")
    if layer == "far":
        return
    # badan: barrel + bahu/dada + bokong
    pen.ellipse((x - f * 1, by), 30, 15, fill=coat, outline=rim, width=0.45, mat="leather")
    pen.ellipse((x - f * 22, by - 2), 14, 15.5, fill=coat, mat="leather")       # bokong
    pen.ellipse((x + f * 20, by), 13, 15, fill=coat, mat="leather")             # bahu & dada
    pen.ellipse((x - f * 23, belly - 3), 7.5, 10, fill=coat, mat="leather")     # paha belakang
    # leher tebal & kepala
    nb = (x + f * 24, top + 6)
    nt = (x + f * 36, top - 22)
    pen.poly([(nb[0] - f * 8, nb[1] - 4), (nt[0] - f * 4, nt[1] + 1), (nt[0] + f * 5, nt[1] + 3), (nb[0] + f * 11, nb[1] + 16),
              (nb[0] - f * 2, nb[1] + 18)], fill=coat, outline=rim, width=0.4, mat="leather")
    hd = (nt[0] + f * 2, nt[1] + 1)
    pen.poly([(hd[0] - f * 5, hd[1] - 3), (hd[0] + f * 3, hd[1] - 4), (hd[0] + f * 15, hd[1] + 7), (hd[0] + f * 15, hd[1] + 12),
              (hd[0] + f * 8, hd[1] + 13), (hd[0] - f * 4, hd[1] + 6)], fill=coat, outline=rim, width=0.4, mat="leather")
    pen.poly([(hd[0] - f * 2, hd[1] - 3), (hd[0] - f * 1, hd[1] - 9), (hd[0] + f * 2, hd[1] - 3.5)], fill=coat)   # telinga
    pen.circle((hd[0] + f * 3.5, hd[1] + 0.5), 1.1, fill=(16, 12, 10, 255))
    pen.circle((hd[0] + f * 13.5, hd[1] + 10), 0.7, fill=(16, 12, 10, 255))
    for i in range(8):                                                          # surai
        u = i / 7
        mx_ = nb[0] - f * 8 + (nt[0] - f * 4 - nb[0] + f * 8) * u
        my_ = nb[1] - 4 + (nt[1] + 1 - nb[1] + 4) * u
        pen.ellipse((mx_ - f * 1.6, my_ + 1.5), 2.6, 3.8, fill=shade(coat, 0.42), mat="satin")
    if saddle:
        pen.line([(hd[0] + f * 11, hd[1] + 9), (x + f * 10, y - 8)], (50, 34, 20, 255), 0.45, caps=False)      # kekang
    if cloth is not None:                                                       # kain pelana / caparison
        cc = C(cloth)
        long_ = style.startswith("caparison")
        bot = belly + (6 if long_ else -2)
        pen.poly([(x - f * 27, top + 1), (x + f * 18, top + 1), (x + f * 22, bot), (x - f * 30, bot)], fill=cc, outline=rim,
                 width=0.35, mat="cotton")
        if style == "caparison_templar":
            tc = C(trim)
            pen.line([(x - f * 5, top + 4), (x - f * 5, bot - 3)], tc, 2.4, caps=False)
            pen.line([(x - f * 13, top + 12), (x + f * 3, top + 12)], tc, 2.4, caps=False)
        elif trim is not None:
            pen.line([(x - f * 30, bot), (x + f * 22, bot)], C(trim), 1.0, caps=False)
    if saddle:
        pen.poly([(x - f * 8, y + 1), (x + f * 8, y + 1), (x + f * 7, y + 6), (x - f * 7, y + 6)], fill=(70, 44, 24, 255),
                 mat="leather")                                                 # pelana
    else:                                                                       # tali kekang/tarikan (kereta)
        pen.line([(x - f * 10, top + 8), (x + f * 20, top + 8)], (90, 60, 30, 255), 1.0, caps=False, mat="leather")
    pen.gleam([(x - f * 22, top + 3), (x + f * 14, top + 3)], 1.2, 60)
    leg(fronts, 0, False)
    leg(rears, 2, False)

CHARIOT_FLOOR = 22.0   # tinggi lantai kereta perang dari tanah (unit rig); roda Ø ±90 cm
ELEPHANT_BACK = 122.0  # tinggi punggung gajah perang (±2,4 m bila manusia 89 unit = 1,75 m)


def draw_chariot(pen, hip, f, phase, gait="gallop", style="egypt", rim=(70, 58, 34, 255)):
    """Kereta perang ringan Mesir Kerajaan Baru: 2 roda berjari 6, badan terbuka, ditarik 2 kuda.
    `hip` = pinggul penumpang yang berdiri di lantai kereta."""
    x, y = hip
    ground = y + FOOT_Y + CHARIOT_FLOOR
    floor = ground - CHARIOT_FLOOR
    # kuda penarik (jauh lalu dekat) di depan kereta, tanpa pelana
    hy = ground - HORSE_BACK + 1 + horse_bob(gait, phase)
    draw_horse(pen, (x + f * 70, hy - 1), f, (phase + 0.15) % 1, gait, "chestnut", rim, saddle=False)
    draw_horse(pen, (x + f * 64, hy), f, phase, gait, "bay", rim, saddle=False)
    # tiang penarik ke kuk di leher kuda
    pen.line([(x + f * 14, floor - 2), (x + f * 46, hy + 2)], (120, 80, 40, 255), 1.2, mat="leather")
    # roda (berputar)
    wc, wr = (x - f * 3, ground - 21.5), 21.5
    pen.circle(wc, wr, fill=None, outline=(110, 72, 34, 255), width=1.6)
    pen.circle(wc, wr - 1.2, fill=None, outline=(70, 46, 22, 255), width=0.4)
    rot = phase * 2 * math.pi * (1 if gait != "stand" else 0) * f
    for k in range(6):
        a = rot + k * math.pi / 3
        pen.line([wc, (wc[0] + math.cos(a) * (wr - 1), wc[1] + math.sin(a) * (wr - 1))], (120, 80, 40, 255), 0.7)
    pen.circle(wc, 2.0, fill=(200, 160, 80, 255), mat="gold")
    pen.line([(x - f * 16, floor), (x + f * 18, floor)], (90, 58, 28, 255), 1.6, caps=False)   # lantai


def draw_vehicle_front(pen, sk, pose, rim):
    """Bagian kendaraan yang berada DI DEPAN tubuh penumpang (dinding kereta menutupi kaki)."""
    if pose.seat != "chariot":
        return
    x, y = sk["hip"]
    f = pose.facing
    floor = y + FOOT_Y
    body = [(x - f * 15, floor), (x - f * 15, floor - 14), (x - f * 9, floor - 26), (x + f * 5, floor - 30),
            (x + f * 14, floor - 22), (x + f * 17, floor)]
    egypt = pose.mount_style == "egypt"
    pen.poly(body, fill=(150, 90, 40, 255) if egypt else (90, 70, 50, 255), outline=(212, 172, 70, 255), width=0.7,
             mat="leather")
    pen.arc((x + f * 1, floor - 14), 8, 6, 0, 360, (212, 172, 70, 255), 0.5)
    pen.line([(x - f * 15, floor - 14), (x + f * 15, floor - 20)], (212, 172, 70, 255), 0.4, caps=False)

def draw_elephant(pen, hip, f, phase, gait="walk", style="maurya", rim=(70, 58, 34, 255)):
    """Gajah perang (India kuno) tampak samping dengan kain pelana; `hip` = pinggul penunggang di punggung."""
    x, y = hip
    ground = y + ELEPHANT_BACK - 1.0
    skin, dark = (120, 116, 112, 255), (92, 88, 86, 255)
    amp = {"stand": 0, "walk": 12, "trot": 18, "gallop": 18}.get(gait, 12)
    top = y + 2
    by = top + 40
    def leg(bx, k, far):
        ph = (phase + (0.0, 0.5, 0.25, 0.75)[k]) % 1
        a = math.radians(amp * math.sin(ph * 2 * math.pi))
        up = max(0.0, math.cos(ph * 2 * math.pi)) * (amp / 18)
        base = (bx, by + 16)
        L = ground - base[1]
        knee = (base[0] + f * math.sin(a) * L * 0.5, base[1] + L * 0.5 - up * 2)
        foot = (knee[0] + f * math.sin(a) * L * 0.4, ground - up * 3)
        limb(pen, (base, knee, foot), shade(skin, 0.75 if far else 1.0), rim, 19 if not far else 17, mat="leather")
        pen.ellipse((foot[0], foot[1] - 1.0), 9.5, 2.6, fill=shade(skin, 0.6))
    leg(x + f * 26, 1, True)
    leg(x - f * 28, 3, True)
    pen.ellipse((x - f * 2, by), 50, 40, fill=skin, outline=rim, width=0.5, mat="leather")          # badan
    hd = (x + f * 50, by - 20)
    pen.ellipse(hd, 24, 26, fill=skin, outline=rim, width=0.4, mat="leather")                       # kepala
    pen.ellipse((hd[0] - f * 12, hd[1] + 3), 15, 21, fill=dark, mat="leather")                     # telinga
    sw = math.sin(phase * 2 * math.pi) * 4
    trunk = [(hd[0] + f * 14, hd[1] + 6), (hd[0] + f * 20, hd[1] + 26), (hd[0] + f * 19 + sw, hd[1] + 46),
             (hd[0] + f * 24 + sw, hd[1] + 54)]
    pen.line(trunk, skin, 11, mat="leather")
    pen.line([(hd[0] + f * 13, hd[1] + 14), (hd[0] + f * 28, hd[1] + 22), (hd[0] + f * 31, hd[1] + 15)], (236, 228, 206, 255), 2.2)
    pen.circle((hd[0] + f * 9, hd[1] - 2), 1.6, fill=(16, 12, 10, 255))
    pen.line([(x - f * 47, by - 6), (x - f * 52, by + 18)], dark, 1.4)                                # ekor
    cloth = (150, 26, 30, 255) if style == "maurya" else (40, 60, 120, 255)
    pen.poly([(x - f * 30, top + 4), (x + f * 26, top + 4), (x + f * 30, by + 16), (x - f * 34, by + 16)], fill=cloth,
             outline=(212, 172, 70, 255), width=0.8, mat="cotton")
    for k in range(5):
        pen.circle((x - f * 26 + f * k * 13, by + 16), 1.6, fill=(212, 172, 70, 255), mat="gold")
    pen.line([(x + f * 30, top + 10), (x + f * 50, by + 2)], (212, 172, 70, 255), 1.0)              # tali dada
    leg(x + f * 32, 0, False)
    leg(x - f * 24, 2, False)


def draw_seat(pen, kind, hip, facing):
    pen.auto_mat = True
    try:
        _draw_seat_raw(pen, kind, hip, facing)
    finally:
        pen.auto_mat = False


def _draw_seat_raw(pen, kind, hip, facing):
    x, y = hip
    if kind == "chair":
        pen.poly([(x - facing * 12, y - 22), (x - facing * 8, y - 22), (x - facing * 8, y + 2), (x - facing * 12, y + 2)],
                 fill=(14, 14, 16, 255), outline=(60, 54, 40, 255), width=0.4)
        pen.poly([(x - facing * 12, y + 1), (x + facing * 14, y + 1), (x + facing * 14, y + 4), (x - facing * 12, y + 4)],
                 fill=(14, 14, 16, 255))
        pen.line([(x, y + 4), (x, y + 17)], (40, 40, 44, 255), 1.2)
        pen.line([(x - 7, y + 18), (x + 7, y + 18)], (40, 40, 44, 255), 1.0)
    elif kind == "throne":
        pen.poly([(x - 16, y - 34), (x + 16, y - 34), (x + 16, y + 6), (x - 16, y + 6)], fill=(18, 14, 12, 255),
                 outline=GOLD, width=0.7)
        draw_crown(pen, (x, y - 30), 3.4, GOLD)
        pen.poly([(x - 18, y + 4), (x + 18, y + 4), (x + 18, y + 18), (x - 18, y + 18)], fill=(22, 18, 14, 255),
                 outline=GOLD, width=0.5)


# ================================================================ kostum
# ================================================================ material kostum
BODY_MAT = {"long_coat": "wool", "cloak_coat": "wool", "suit": "wool", "vest": "wool", "uniform": "twill",
            "lab_coat": "cotton", "casual": "cotton", "hoodie": "knit", "workwear": "canvas", "robe": "drape",
            "monk_robe": "drape", "dress": "satin", "armor": "metal"}
COATS = ("long_coat", "cloak_coat", "lab_coat")
COAT_HEM = {"long_coat": 25, "cloak_coat": 30, "lab_coat": 22}


def body_mat(o):
    return o.get("material") or BODY_MAT.get(o.get("body", "suit"), "wool")


def pants_mat(o):
    if o.get("pants_material"):
        return o["pants_material"]
    b = o.get("body", "suit")
    return "denim" if b in ("casual", "hoodie") else "canvas" if b == "workwear" else "twill" if b == "uniform" else "wool"


def _acc(o, light=False):
    """Warna aksen logam karakter: emas (default) atau warna 'accent' (mis. merah karakter utama)."""
    if o.get("accent"):
        c = C(o["accent"])
        return shade(c, 1.25) if light else c
    return GOLD_L if light else GOLD


def _acc_mat(o):
    return "satin" if o.get("accent") else "gold"


def _o(o, k, default=None):
    return o.get(k, default)


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    return dx / ln, dy / ln


def _at(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k)


def _drape(pen, top, bot, sway=0.0, w=0.85, a=105, light=True):
    """Satu lipatan kain: lekuk gelap + kilau tipis di sisi cahaya."""
    mid = ((top[0] + bot[0]) / 2 + sway, (top[1] + bot[1]) / 2)
    pen.fold([top, mid, bot], w, a)
    if light:
        pen.gleam([(top[0] - 0.75, top[1] + 0.6), (mid[0] - 0.8, mid[1]), (bot[0] - 0.8, bot[1] - 0.4)], w * 0.6, int(a * 0.42))


def _backpack(pen, sk, pose, o):
    if "backpack" not in o.get("accessories", []):
        return
    B = sk["body"]
    f = pose.facing
    dx = -f * 6.5 if pose.view in ("side", "three_quarter") else 0
    bc = C(o.get("backpack_color", (40, 44, 52)))
    pen.poly([B(-6 + dx, -TORSO + 4), B(6 + dx, -TORSO + 4), B(6.5 + dx, -3), B(-6.5 + dx, -3)], fill=bc,
             outline=shade(bc, 0.6), width=0.4, mat="canvas")


def draw_garment_back(pen, sk, pose, o, rim):
    _backpack(pen, sk, pose, o)
    """Lapisan belakang: jubah/kibaran mantel/jubah panjang, rambut panjang, tudung belakang."""
    hip, f, kx = sk["hip"], pose.facing, sk["kx"]
    wind = pose.coat_wind
    body = o.get("body", "suit")
    main = C(o.get("color", (17, 17, 20)))
    back_col = shade(main, 1.25) if main[:3] != (17, 17, 20) else (24, 23, 28, 255)
    side_push = -f * 4 * (1 - kx) if pose.view in ("side", "three_quarter") else 0
    if body in ("long_coat", "cloak_coat") or o.get("cape"):
        cape = o.get("cape") or {}
        col = C(cape.get("color")) if cape else back_col
        length = 25 if body == "long_coat" else 30
        if cape:
            length = cape.get("length", 31)
        flare = (12 if not cape else 15) + pose.coat_flare
        hem = []
        for i in range(13):
            u = i / 12
            x_ = lerp(hip[0] + flare * max(kx, .6) + 1.5, hip[0] - flare * max(kx, .6) - 1.5, u) - wind * 1.8 + side_push
            hem.append((x_, hip[1] + length + math.sin(u * math.pi * 3 + wind * 0.8) * 1.0 + math.sin(u * 9.0) * 0.35))
        pts = [sk["shL"], sk["shR"]] + hem
        pen.poly(pts, fill=col, outline=rim, width=0.4, mat=(cape.get("material", "satin") if cape else body_mat(o)))
        top_y = (sk["shL"][1] + sk["shR"][1]) / 2
        for u in (0.12, 0.3, 0.5, 0.7, 0.88):     # lipatan jatuh vertikal
            hp = hem[int(round((1 - u) * 12))]
            tp = (lerp(sk["shL"][0], sk["shR"][0], u), top_y + (10 if cape else length * 0.45))
            _drape(pen, tp, (hp[0], hp[1] - 0.8), sway=-wind * 0.6, w=1.0, a=120)
        if cape and cape.get("lining"):
            pen.line(hem, C(cape["lining"]), 0.9, caps=False)
        pen.fx.flush(0.55)
    if pose.view != "back":
        draw_coat_drape(pen, sk, pose, o, rim, "back")
    if o.get("headwear", {}).get("type") == "rambut_wanita":
        hw_ = o["headwear"]; hc_ = sk["head"]
        _tempel_rw(pen, hw_, hc_[0], hc_[1], HEAD_R, "b", pose.facing if pose.view != "front" else (1 if hw_.get("part", "kanan") == "kanan" else -1))
    if o.get("headwear", {}).get("type") == "hair_wavy":       # rambut panjang bergelombang jatuh di punggung
        hc = sk["head"]
        hw = o["headwear"]
        col = C(hw.get("color", (40, 26, 20)))
        L = float(hw.get("length", 30))
        sway = pose.coat_wind * 0.6
        pts = [(hc[0] - HEAD_R - 2.0, hc[1] - 2)]
        for i in range(1, 9):                      # sisi kiri bergelombang
            u = i / 8
            pts.append((hc[0] - HEAD_R - 2.4 - 1.6 * math.sin(u * math.pi * 2.5) * u + sway * u, hc[1] - 2 + L * u))
        for i in range(7):                         # ujung bawah bergerigi lembut
            u = i / 6
            pts.append((hc[0] - HEAD_R - 1.5 + (2 * HEAD_R + 3) * u + sway, hc[1] - 2 + L + (1.6 if i % 2 else 0)))
        for i in range(8, 0, -1):
            u = i / 8
            pts.append((hc[0] + HEAD_R + 2.4 + 1.6 * math.sin(u * math.pi * 2.5 + 1) * u + sway * u, hc[1] - 2 + L * u))
        pts.append((hc[0] + HEAD_R + 2.0, hc[1] - 2))
        pen.poly(pts, fill=col, mat="satin")
        for k in (-0.55, -0.15, 0.3, 0.7):
            pen.fold([(hc[0] + k * HEAD_R, hc[1] + 4), (hc[0] + k * (HEAD_R + 2) + sway, hc[1] + L - 2)], 0.8, 100)
        pen.gleam([(hc[0] - HEAD_R * 0.6, hc[1] + 6), (hc[0] - HEAD_R * 0.75 + sway, hc[1] + L * 0.7)], 0.8, 70)
        pen.fx.flush(0.5)
    if o.get("headwear", {}).get("type") in ("hair_long", "hijab"):
        hc = sk["head"]
        hw = o["headwear"]
        col = C(hw.get("color", (24, 18, 14)))
        pts = [(hc[0] - HEAD_R - 1.5, hc[1]), (hc[0] + HEAD_R + 1.5, hc[1]), (hc[0] + HEAD_R + 2.5, hc[1] + 17),
               (hc[0] + HEAD_R * 0.3, hc[1] + 18), (hc[0] - HEAD_R * 0.3, hc[1] + 18), (hc[0] - HEAD_R - 2.5, hc[1] + 17)]
        pen.poly(pts, fill=col, mat="satin" if hw["type"] == "hair_long" else "cotton")
        for k in (-0.6, 0.0, 0.6):
            pen.fold([(hc[0] + k * HEAD_R, hc[1] + 6), (hc[0] + k * (HEAD_R + 2), hc[1] + 17)], 0.7, 90)
        pen.fx.flush(0.5)


def draw_shoe(pen, foot, view, f, side, col, rim, boot=False):
    x, y = foot
    if view in ("front", "back"):
        cx = x + side * 0.5
        pts = [(cx + math.cos(a) * 2.7, y + 0.1 - math.sin(a) * 1.9) for a in
               [math.pi * i / 10 for i in range(11)]] + [(cx - 2.6, y + 1.7), (cx + 2.6, y + 1.7)]
        pts = pts[:11] + [(cx - 2.65, y + 1.0), (cx - 2.5, y + 1.7), (cx + 2.5, y + 1.7), (cx + 2.65, y + 1.0)]
        x0, x1 = cx - 2.5, cx + 2.5
    else:
        k = f * (0.78 if view == "three_quarter" else 1.0)
        X = lambda u: x + u * k
        pts = [(X(-2.4), y - 1.9), (X(0.6), y - 2.0), (X(2.6), y - 1.25), (X(4.3), y - 0.3), (X(5.0), y + 0.7),
               (X(4.7), y + 1.7), (X(-2.5), y + 1.7)]
        x0, x1 = min(X(-2.5), X(4.7)), max(X(-2.5), X(4.7))
    if boot:
        pts = [(p[0], p[1]) for p in pts]
    pen.poly(pts, fill=col, outline=rim, width=0.3, mat="leather")
    if view in ("front", "back"):
        pen.gleam([(cx - 1.3, y - 1.1), (cx + 0.3, y - 1.6)], 0.4, 75)
    else:
        pen.gleam([(X(2.0), y - 1.15), (X(3.9), y - 0.25)], 0.4, 80)
    pen.line([(x0 + 0.2, y + 1.35), (x1 - 0.2, y + 1.35)], shade(col, 0.45) if sum(col[:3]) > 60 else (40, 34, 26, 255),
             0.45, caps=False)


def draw_legs(pen, sk, pose, o, rim):
    body = o.get("body", "suit")
    pants = C(o.get("pants", (16, 16, 20)))
    shoes = C(o.get("shoes", (8, 8, 10)))
    pm = pants_mat(o)
    f = pose.facing
    long_robe = body in ("robe", "dress", "monk_robe")
    for leg in ("legL", "legR"):
        h0, knee, foot = sk[leg]
        if not long_robe:
            limb(pen, (h0, knee, foot), pants, rim, LEG_W, mat=pm)
            u1, u2 = _unit(h0, knee), _unit(knee, foot)
            n1 = (-u1[1], u1[0])
            # garis setrika (crease) di sisi cahaya
            if pose.view != "back" and pm in ("wool", "twill"):
                off = (-0.9, 0) if pose.view == "front" else (-0.6 * f, 0)
                pen.gleam([_add(h0, off), _add(knee, off), _add(_at(knee, foot, 0.85), off)], 0.35, 45)
            # lipatan lutut (lebih dalam saat ditekuk)
            bend = abs(u1[0] * u2[1] - u1[1] * u2[0])
            a = int(70 + 120 * min(1.0, bend * 2))
            inner = (u2[0] - u1[0], u2[1] - u1[1])
            ln = math.hypot(*inner)
            nb = (inner[0] / ln, inner[1] / ln) if ln > 0.15 else n1
            pen.fold([_add(_add(knee, nb, 1.6), u1, -1.4), _add(knee, nb, 0.1)], 0.55, a)
            pen.fold([_add(_add(knee, nb, 1.4), u2, 1.2), _add(_add(knee, nb, -0.4), u2, 1.8)], 0.45, int(a * 0.8))
            # tekukan celana di atas sepatu
            b = _at(knee, foot, 0.84)
            n2 = (-u2[1], u2[0])
            pen.fold([_add(b, n2, -2.0), _add(_add(b, n2, 0.3), u2, 0.5), _add(b, n2, 2.0)], 0.5, 90)
            pen.fold([_add(_at(h0, knee, 0.15), n1, -1.8), _add(_at(h0, knee, 0.28), n1, 0.8)], 0.45, 60)
            if o.get("pattern") == "pinstripe":
                pc = C(o.get("pattern_color", (200, 160, 80)))[:3] + (int(o.get("pattern_alpha", 70)),)
                end = _at(knee, foot, 0.86)
                for off in (-1.6, -0.2, 1.2):
                    pen.line([_add(h0, n1, off), _add(knee, n1, off * 0.9), _add(end, n1, off * 0.85)], pc, 0.16, caps=False)
            if o.get("boots_trim"):
                band(pen, knee, foot, 0.62, 0.72, LEG_W + 0.4, GOLD, mat="gold")
            draw_leg_kit(pen, h0, knee, foot, o)
        side = 1 if leg == "legR" else -1
        draw_shoe(pen, foot, pose.view, f, side, shoes, rim, boot=bool(o.get("boots_trim")))
    draw_lower(pen, sk, pose, o, rim)
    hem = COAT_HEM.get(body)
    if hem and not long_robe:   # bayangan mantel jatuh ke kaki
        hip = sk["hip"]
        pen.fold([(hip[0] - 11, hip[1] + hem + 1.0), (hip[0] + 11, hip[1] + hem + 1.0)], 2.4, 130)
    pen.fx.flush(0.5)


LOWER_LEN = {"plisket": (1, 0.58), "satin": (1, 0.80), "span": (1, 0.12), "kilt": (0, 0.6), "skirt": (1, 0.15), "sarung": (1, 0.86), "hakama": (1, 0.9)}   # (segmen, fraksi)


def _along_leg(leg, seg, frac):
    h0, knee, foot = leg
    return _at(h0, knee, frac) if seg == 0 else _at(knee, foot, frac)


def draw_lower(pen, sk, pose, o, rim):
    """Busana bawah di atas celana/kaki: kilt Mesir, rok, sarung, hakama — mengikuti gerak kaki."""
    lw = o.get("lower")
    if not lw:
        return
    t = lw if isinstance(lw, str) else lw.get("type")
    col = C((lw.get("color") if isinstance(lw, dict) else None) or o.get("lower_color", (236, 230, 214)))
    seg, fr = LOWER_LEN.get(t, (1, 0.15))
    L, R = sk["legL"], sk["legR"]
    if L[0][0] > R[0][0]:
        L, R = R, L
    hip = sk["hip"]
    flare = {"kilt": 2.5, "skirt": 4.0, "sarung": 2.0, "hakama": 5.0, "plisket": 3.4, "satin": 2.6, "span": 0.4}.get(t, 3.0)
    wpad = LEG_W / 2 + 1.6
    hl, hr = _along_leg(L, seg, fr), _along_leg(R, seg, fr)
    top_l, top_r = (hip[0] - 7.2, hip[1] - 2.5), (hip[0] + 7.2, hip[1] - 2.5)
    pts = [top_l, top_r, (hr[0] + wpad + flare, hr[1]), (hl[0] - wpad - flare, hl[1])]
    if t in ("plisket", "satin", "span"):
        top_l, top_r = (hip[0] - 6.0, hip[1] + 0.6), (hip[0] + 6.0, hip[1] + 0.6); pts[0], pts[1] = top_l, top_r
    kn = max((sk["legL"][1], sk["legR"][1]), key=lambda k_: abs(k_[0] - hip[0]))
    if abs(kn[1] - hip[1]) < 9 and abs(kn[0] - hip[0]) > 8:
        g = 1 if kn[0] > hip[0] else -1; ft = max((sk["legL"], sk["legR"]), key=lambda l_: abs(l_[1][0] - hip[0]))[2]; bk = min((sk["legL"], sk["legR"]), key=lambda l_: abs(l_[1][0] - hip[0]))
        fr2 = max(fr, .30); hx_ = kn[0] + (ft[0] - kn[0]) * fr2; hy_ = kn[1] + (ft[1] - kn[1]) * fr2; bx_ = bk[1][0] + (bk[2][0] - bk[1][0]) * fr2; w2 = LEG_W * .80
        atas = [(hip[0] - g * 6.2, hip[1] - 3.0), (hip[0] + g * 4.5, hip[1] - 3.2), (kn[0] - g * 2.0, kn[1] - w2 * 1.05), (kn[0] + g * w2 * .75, kn[1] - w2 * .55), (kn[0] + g * w2 * 1.15, kn[1] + w2 * .5)]
        bawah = [(hx_ + g * (w2 * 1.1 + flare * .6), hy_), (bx_ - g * (w2 * 1.0 + flare * .35), hy_ + .3), (bk[1][0] - g * w2 * 1.1, bk[1][1] + w2 * 1.0), (hip[0] - g * 6.6, hip[1] + 4.6)]
        pen.poly(atas + bawah, fill=col, outline=rim, width=0.4, mat="cotton")
        n_ = 9 if t == "plisket" else 5
        for i_ in range(n_):
            u = (i_ + .5) / n_; a = _at((hip[0] - g * 2.0, hip[1] - 2.6), (hip[0] + g * 3.0, hip[1] + 3.8), 1 - u); m_ = _at((bk[1][0] - g * w2 * .8, bk[1][1] + w2 * .8), (kn[0] + g * w2 * .8, kn[1] - w2 * .5), u); b = _at(bawah[1], bawah[0], u)
            pen.line([a, _at(a, m_, .6), m_, (m_[0] + g * .3, m_[1] + 1.6), b], shade(col, 1.25), 0.18 if t == "plisket" else 0.36, caps=False); pen.line([(m_[0] + .5, m_[1] + 1.2), (b[0] + .5, b[1])], shade(col, 0.66), 0.22, caps=False)
        pen.fx.flush(0.5)
        return
    pen.poly(pts, fill=col, outline=rim, width=0.4, mat="cotton" if t in ("plisket", "satin") else "drape" if t != "hakama" else "twill")
    # lipatan vertikal kain
    if t in ("plisket", "satin"):
        n_ = 13 if t == "plisket" else 6
        for i_ in range(n_):
            u = (i_ + .5) / n_; a = _at(top_l, top_r, u); b = _at(pts[3], pts[2], u); m_ = _at(a, b, .5); w_ = (pts[2][0] - pts[3][0]) / n_
            pen.poly([a, _at(top_l, top_r, min(1, u + .5 / n_)), _at(pts[3], pts[2], min(1, u + .5 / n_))] + [b], fill=shade(col, 0.82 if t == "plisket" else 0.92), mat="cotton")
            pen.line([a, (m_[0] - .2, m_[1]), (b[0] - w_ * .25, b[1])], shade(col, 1.28 if t == "plisket" else 1.40), 0.16 if t == "plisket" else 0.42, caps=False)
    for u in (0.25, 0.5, 0.75):
        a = _at(top_l, top_r, u)
        b = _at(pts[3], pts[2], u)
        pen.fold([a, _at(a, b, 0.5), b], 0.5, 90)
    pat = lw.get("pattern") if isinstance(lw, dict) else None
    if pat in ("plaid", "kotak"):     # sarung kotak-kotak
        pc = C(lw.get("pattern_color", (30, 30, 30)))
        for k in range(1, 6):
            v = k / 6
            pen.line([_at(top_l, pts[3], v), _at(top_r, pts[2], v)], pc, 0.45, caps=False)
        for k in range(1, 5):
            u = k / 5
            pen.line([_at(top_l, top_r, u), _at(pts[3], pts[2], u)], pc, 0.35, caps=False)
    if pat == "batik":                # motif batik (lengkung kawung/parang sederhana) — bukan kotak-kotak
        pc = C(lw.get("pattern_color", (200, 160, 80)))
        for k in range(1, 7):
            v = k / 7
            a_, b_ = _at(top_l, pts[3], v), _at(top_r, pts[2], v)
            for m in range(1, 6):
                c_ = _at(a_, b_, m / 6)
                pen.arc(c_, 1.1, 0.8, 200 if k % 2 else 20, 340 if k % 2 else 160, pc, 0.35)
            pen.line([_at(a_, b_, 0.05), _at(a_, b_, 0.95)], shade(pc, 0.7), 0.15, caps=False)
    if t == "kilt":          # lipit depan kilt Mesir
        c0 = _at(top_l, top_r, 0.5)
        pen.poly([c0, (c0[0] + 3.5, c0[1] + 2), _at(pts[3], pts[2], 0.6), _at(pts[3], pts[2], 0.42)],
                 fill=shade(col, 0.92), mat="drape")
    pen.line([top_l, top_r], shade(col, 0.7), 1.0, caps=False)
    pen.fx.flush(0.5)


def draw_pattern(pen, sk, pose, o):
    """Motif kain badan: batik (lengkung & titik), kotak-kotak, garis."""
    pat = o.get("pattern")
    if not pat or (pose.view == "back" and pat != "pinstripe"):
        return
    B = sk["body"]
    pc = C(o.get("pattern_color", (200, 160, 80)))
    y0, y1 = -TORSO + 5.5, -2.5
    if pat == "batik":
        j = 0
        yy = y0
        while yy < y1:
            xx = -5.0 + (1.6 if j % 2 else 0)
            while xx <= 5.0:
                c = B(xx, yy)
                pen.arc(c, 1.3, 1.0, 200, 340, pc, 0.35)
                pen.arc((c[0], c[1] + 0.9), 1.3, 1.0, 20, 160, pc, 0.35)
                pen.circle((c[0], c[1] + 0.45), 0.32, fill=pc)
                xx += 3.2
            yy += 2.9
            j += 1
    elif pat in ("plaid", "kotak"):
        for k in range(6):
            yy = y0 + k * (y1 - y0) / 5
            pen.line([B(-5.6, yy), B(5.6, yy)], pc, 0.4, caps=False)
        for xx in (-4.2, -1.4, 1.4, 4.2):
            pen.line([B(xx, y0 - 2), B(xx, y1)], pc, 0.35, caps=False)
    elif pat == "pinstripe":
        pc2 = pc[:3] + (int(o.get("pattern_alpha", 70)),)
        xx = -6.6
        while xx <= 6.7:
            pen.line([B(xx, -TORSO + 1.2), B(xx * 0.96, 3.6)], pc2, 0.16, caps=False)
            xx += 1.45
    elif pat == "stripes":
        for k in range(7):
            yy = y0 + k * (y1 - y0) / 6
            pen.line([B(-5.6, yy), B(5.6, yy)], pc, 0.7, caps=False)
    pen.fx.flush(0.4)


def _lapel_pts(sk, B, nc, vb, s, shift, wide=1.0):
    a = (nc[0] + s * 3.2 + shift, nc[1] + 1.0)
    b = B(s * 5.0 * wide, -TORSO + 1.0)
    c = B(s * 6.9 * wide, -TORSO + 4.5)
    d = B(s * 5.4 * wide, -TORSO + 5.1)
    e = B(s * 5.6 * wide, -TORSO + 8.2)
    r = (vb[0] + s * 0.3, vb[1] - 0.2)
    return [a, b, c, d, e, r]


# ---------------------------------------------------------------- mantel disampirkan di bahu (gaya "Don")
def _drape_geo(sk, pose, o):
    hip, f, kx = sk["hip"], pose.facing, sk["kx"]
    k = max(kx, .5)
    wind = pose.coat_wind
    push = -f * (3.5 if pose.view == "side" else 1.4 if pose.view == "three_quarter" else 0)
    hem_y = hip[1] + o.get("coat_len", 30) * FOOT_Y / _FOOT_Y0
    flare = (13.6 + pose.coat_flare) * k
    return hip, f, k, wind, push, hem_y, flare


def _drape_outline(sk, pose, o):
    """Siluet mantel: kerah -> bahu membulat -> sisi -> ujung bawah berombak -> sisi lain."""
    hip, f, k, wind, push, hem_y, flare = _drape_geo(sk, pose, o)
    nc = sk["neck"]
    pts = [(nc[0] - 4.8 * k, nc[1] + 0.8)]
    for s, sh in ((-1, sk["shL"]),):
        pts += [_add(sh, (s * 1.4 * k, -1.7)), _add(sh, (s * 3.3 * k, -0.7)), _add(sh, (s * 4.1 * k, 1.9)),
                (hip[0] + s * 12.4 * k + push - wind * 0.6, hip[1] - 7)]
    hem = []
    for i in range(15):
        u = i / 14
        x_ = lerp(hip[0] - flare, hip[0] + flare, u) + push - wind * 1.7
        hem.append((x_, hem_y + math.sin(u * math.pi * 3 + wind * 0.9) * 0.9 + math.sin(u * 11.0 + wind) * 0.3))
    pts += hem
    sh = sk["shR"]
    pts += [(hip[0] + 12.4 * k + push - wind * 0.6, hip[1] - 7), _add(sh, (4.1 * k, 1.9)), _add(sh, (3.3 * k, -0.7)),
            _add(sh, (1.4 * k, -1.7)), (nc[0] + 4.8 * k, nc[1] + 0.8)]
    return pts, hem


def draw_coat_drape(pen, sk, pose, o, rim, layer):
    """layer: 'back' (di belakang badan), 'front' (panel depan, sebelum lengan depan),
    'cap' (bahu & kerah mantel menutup pangkal lengan), 'over' (tampak belakang: menutup semuanya)."""
    if not o.get("coat_drape"):
        return
    col = C(o.get("coat_color", (12, 12, 15)))
    trim = o.get("coat_trim")
    tc = GOLD if trim == "gold" else (C(trim) if trim else None)
    if trim and trim != "gold":
        trim = None          # -> material satin untuk list non-emas
    hip, f, k, wind, push, hem_y, flare = _drape_geo(sk, pose, o)
    nc, B = sk["neck"], sk["body"]
    view = pose.view
    if layer in ("back", "over"):
        # kerah tegak di belakang leher (kepala menutupinya dari depan)
        pen.poly([(nc[0] - 5.2 * k, nc[1] + 1.2), (nc[0] - 4.6 * k, nc[1] - 2.6), (nc[0] + 4.6 * k, nc[1] - 2.6),
                  (nc[0] + 5.2 * k, nc[1] + 1.2)], fill=shade(col, 1.15), outline=rim, width=0.35, mat="wool")
        pts, hem = _drape_outline(sk, pose, o)
        pen.poly(pts, fill=col if layer == "over" else shade(col, 0.92), outline=rim, width=0.4, mat="wool")
        for u in (0.1, 0.27, 0.43, 0.57, 0.73, 0.9):     # lipatan jatuh
            hp = hem[int(round(u * 14))]
            top = (lerp(hip[0] - 10 * k, hip[0] + 10 * k, u) + push * 0.4, hip[1] - 16 + abs(u - 0.5) * 10)
            _drape(pen, top, (hp[0], hp[1] - 0.8), sway=-wind * 0.6, w=1.0, a=120 if layer == "over" else 95)
        for s, sh in ((-1, sk["shL"]), (1, sk["shR"])) if layer == "over" else ():   # lengan mantel kosong (tampak belakang)
            a = _add(sh, (s * 2.6 * k, 2.6))
            b = (hip[0] + s * 11.6 * k + push - wind * 1.1, hip[1] + 2.0)
            pen.line([a, _at(a, b, 0.5), b], shade(col, 0.8), 0.35, caps=False)          # jahitan lengan
            pen.fold([_add(b, (-s * 1.6, 0.2)), _add(b, (s * 0.6, 0.6))], 0.9, 120)       # ujung lengan terlipat
        if tc:
            pen.line(hem, tc, 0.42, caps=False, mat="gold" if trim == "gold" else "satin")
        if layer == "over" and o.get("back_emblem"):
            draw_crown(pen, B(0, -18.5), 2.6, _acc(o))
            pen.text(B(0, -11), "RG", 7.5, _acc(o))
        pen.fx.flush(0.55)
        return
    if view == "back":
        return
    if layer == "front" and view != "side":
        for s, sh in ((-1, sk["shL"]), (1, sk["shR"])):
            far = view == "three_quarter" and s == -f
            kk = k * (0.7 if far else 1.0)
            outer_mid = (hip[0] + s * 12.4 * kk + push - wind * 0.6, hip[1] - 7)
            outer_hem = (hip[0] + s * flare * (0.72 if far else 1) + push - wind * 1.7, hem_y + 0.2)
            inner_hem = (hip[0] + s * (flare * (0.72 if far else 1) - 4.4 * kk) + push - wind * 1.55, hem_y + 0.5)
            inner_mid = (hip[0] + s * 10.2 * kk + push - wind * 0.5, hip[1] - 2)
            inner_top = _add(sh, (s * 1.3 * kk, 8.0))
            panel = [_add(sh, (s * 3.3 * kk, -0.7)), _add(sh, (s * 4.1 * kk, 1.9)), outer_mid, outer_hem, inner_hem,
                     inner_mid, inner_top]
            pen.poly(panel, fill=col, outline=rim, width=0.4, mat="wool")
            # facing (sisi dalam satin) sepanjang bukaan
            fac = [inner_top, inner_mid, inner_hem, _add(inner_hem, (s * 1.3, 0)), _add(inner_mid, (s * 1.2, 0)),
                   _add(inner_top, (s * 1.0, 0))]
            pen.poly(fac, fill=shade(col, 1.45), mat="satin")
            if tc:
                pen.line([inner_top, inner_mid, inner_hem, outer_hem], tc, 0.32, caps=False,
                         mat="gold" if trim == "gold" else "satin")
            _drape(pen, _at(inner_top, outer_mid, 0.5), _at(inner_hem, outer_hem, 0.45), sway=-wind * 0.5, w=0.9, a=110)
            pen.fold([outer_mid, outer_hem], 0.8, 70)
        pen.fx.flush(0.5)
    if layer == "cap":
        for s, sh in ((-1, sk["shL"]), (1, sk["shR"])):
            far = view == "three_quarter" and s == -f
            if view == "side" and s == f:
                continue
            kk = k * (0.7 if far else 1.0)
            collar = B(s * 5.6, -TORSO - 0.9)
            itop = _add(sh, (s * 1.3 * kk, 8.0))         # = sudut atas bukaan panel depan
            cap = [collar, _add(sh, (s * 1.6 * kk, -1.3)), _add(sh, (s * 3.3 * kk, -0.7)), _add(sh, (s * 4.1 * kk, 1.9)),
                   _add(sh, (s * 3.9 * kk, 4.6)), _add(sh, (s * 2.6 * kk, 6.6)), itop]
            pen.poly(cap, fill=col, outline=rim, width=0.35, mat="wool")
            pen.fold([_add(sh, (s * 3.9 * kk, 4.9)), _add(sh, (s * 2.4 * kk, 7.0)), _add(itop, (0, 0.6))], 0.8, 120)
            # kerah mantel (lapel lebar) rebah di dada atas
            lap = [collar, _add(collar, (s * 1.9 * kk, 0.5)), _add(collar, (s * 2.7 * kk, 3.0)), _add(collar, (s * 1.7 * kk, 3.6)),
                   _add(itop, (s * 0.9, -0.6)), itop]
            pen.poly(lap, fill=shade(col, 1.55), mat="satin")
            if tc:
                pen.line([lap[1], lap[2], lap[3], itop], tc, 0.3, caps=False, mat="gold" if trim == "gold" else "satin")
            pen.gleam([_add(sh, (s * 1.2 * kk, -1.1)), _add(sh, (s * 3.2 * kk, -0.4))], 0.45, 55)
        pen.fx.flush(0.5)

def draw_body(pen, sk, pose, o, rim):
    hip, f, kx = sk["hip"], pose.facing, sk["kx"]
    B = sk["body"]
    wind = pose.coat_wind
    body = o.get("body", "suit")
    main = C(o.get("color", (17, 17, 20)))
    mat = body_mat(o)
    trim = o.get("trim")
    trim_c = GOLD if trim == "gold" else (C(trim) if trim else None)
    trim_m = "gold" if trim == "gold" else "satin"
    shL, shR, nc = sk["shL"], sk["shR"], sk["neck"]
    back = pose.view == "back"
    side_shift = f * (2.0 if pose.view == "three_quarter" else 4.0 if pose.view == "side" else 0)

    def panels(hem_y, flare, gap, col, inner=None):
        sv = f * (3 if pose.view == "side" else 0)
        hemL = (hip[0] - flare * max(kx, .45) - wind * 0.8 - sv, hip[1] + hem_y + math.sin(wind) * 0.6)
        hemR = (hip[0] + flare * max(kx, .45) - wind * 1.2 - sv, hip[1] + hem_y - math.sin(wind) * 0.6)
        if back:
            pen.poly([shL, shR, B(6.8, -1), hemR, hemL, B(-6.8, -1)], fill=col, outline=rim, width=0.4, mat=mat)
            if trim_c:
                pen.line([hemL, hemR], trim_c, 0.7)
            pen.fold([B(0, -TORSO + 1.5), B(0, -1.5), (hip[0] - wind, hip[1] + hem_y - 0.3)], 0.55, 110)   # jahitan tengah
            pen.fold([(hip[0] - wind * 0.9, hip[1] + hem_y * 0.45), (hip[0] - wind, hip[1] + hem_y)], 1.0, 150)  # belahan (vent)
            for s in (-1, 1):
                pen.fold([B(s * 2.5, -TORSO + 4), B(s * 5.5, -TORSO + 10)], 0.8, 70)
                _drape(pen, (hip[0] + s * 4, hip[1] + 4), (hip[0] + s * flare * 0.7 - wind, hip[1] + hem_y - 0.5), w=0.9, a=100)
            pen.fold([B(-6.5, -0.6), B(6.5, -0.6)], 1.0, 90)
            return
        cx = hip[0] + side_shift * 0.5
        pL = [shL, B(0, -TORSO), (cx - 1, hip[1] + 1), (cx - gap - wind * .5, hip[1] + hem_y), hemL, B(-6.8, -1)]
        pR = [shR, B(0, -TORSO), (cx + 1, hip[1] + 1), (cx + gap - wind * .5, hip[1] + hem_y), hemR, B(6.8, -1)]
        if inner:
            pen.poly([B(-5, -TORSO + 2), B(5, -TORSO + 2), (cx + 4, hip[1] + 3), (cx - 4, hip[1] + 3)], fill=inner, mat="wool")
        for p_ in (pL, pR):
            pen.poly(p_, fill=col, outline=rim, width=0.4, mat=mat)
        # lipatan mantel: dari pinggang mengembang ke ujung
        for s, hm in ((-1, hemL), (1, hemR)):
            _drape(pen, (cx + s * 3.0, hip[1] + 3), (hip[0] + s * flare * 0.42 * max(kx, .45) - wind, hip[1] + hem_y - 0.6),
                   sway=-wind * 0.5, w=0.95, a=115)
            _drape(pen, (hip[0] + s * 6.0 * max(kx, .45), hip[1] + 5),
                   (hip[0] + s * flare * 0.82 * max(kx, .45) - wind, hip[1] + hem_y - 0.8), sway=-wind * 0.5, w=0.85, a=95)
            pen.fold([B(s * 7.4, -TORSO + 6), B(s * 5.4, -TORSO + 13), B(s * 5.0, -4)], 0.8, 60)    # drape ketiak->pinggang
            # saku berpenutup
            if pen.hq and pose.view != "side":
                py = hip[1] + min(6.0, hem_y * 0.24)
                x0_, x1_ = (hip[0] + s * 3.2 * max(kx, .45), hip[0] + s * 7.4 * max(kx, .45))
                flap = [(x0_, py), (x1_, py - 0.25), (x1_ + s * 0.1, py + 1.8), (x0_, py + 1.9)]
                pen.poly(flap, fill=shade(col, 1.06), mat=mat)
                pen.fold([(x0_, py + 2.2), (x1_, py + 1.9)], 0.6, 120)
                pen.gleam([(x0_, py + 0.15), (x1_, py - 0.1)], 0.3, 55)
        pen.fold([B(-6.5, -0.4), B(6.5, -0.4)], 1.1, 95)                 # pinggang (di bawah sabuk)
        pen.fold([(cx - 1.2, hip[1] + 1), (cx - gap - wind * .5 - 0.5, hip[1] + hem_y)], 0.9, 120)   # bayangan tepi bukaan
        pen.fold([(cx + 1.2, hip[1] + 1), (cx + gap - wind * .5 + 0.5, hip[1] + hem_y)], 0.9, 120)
        if trim_c:
            pen.line([(cx - 1, hip[1] + 1), (cx - gap - wind * .5, hip[1] + hem_y), hemL], trim_c, 0.7)
            pen.line([(cx + 1, hip[1] + 1), (cx + gap - wind * .5, hip[1] + hem_y), hemR], trim_c, 0.7)
            if body == "cloak_coat":
                pen.line([shL, B(-6.8, -1)], trim_c, 0.35)

    if body == "long_coat":
        panels(25, 10.5 + pose.coat_flare, 2.6 + pose.coat_flare * 0.6, main, inner=C(o.get("inner", (14, 14, 17))))
    elif body == "cloak_coat":
        panels(30, 12 + pose.coat_flare, 3.2 + pose.coat_flare * 0.6, main, inner=C(o.get("inner", (14, 14, 17))))
    elif body == "lab_coat":
        panels(22, 9.5 + pose.coat_flare * .5, 2.4, C(o.get("color", (236, 236, 240))))
    elif body in ("robe", "monk_robe", "dress"):
        is_dress = body == "dress"
        hem = (34 if is_dress else 33) * FOOT_Y / _FOOT_Y0     # ikut proporsi (anak/lansia)
        flare = (15 if is_dress else 12) + pose.coat_flare
        top = (B(5.5, -4), B(-5.5, -4)) if is_dress else (B(7.5, -2), B(-7.5, -2))
        hemline = []
        for i in range(11):
            u = i / 10
            x_ = lerp(hip[0] + flare * max(kx, .6), hip[0] - flare * max(kx, .6), u) - wind
            hemline.append((x_, hip[1] + hem + math.sin(u * math.pi * 4 + wind) * 0.5))
        pts = [shL, shR, top[0]] + hemline + [top[1]]
        pen.poly(pts, fill=main, outline=rim, width=0.4, mat=mat)
        if body == "monk_robe" and not back:
            pen.poly([shR, B(-7.5, -2), B(-3, 6), B(8, -TORSO + 3)], fill=shade(main, 0.85), mat=mat)
            for k in (0.25, 0.5, 0.75):
                pen.fold([_at(shR, B(-7.5, -2), k), _at(B(8, -TORSO + 3), B(-3, 6), k)], 0.8, 100)
        n_f = 5 if not is_dress else 6
        for i in range(n_f):
            u = (i + 0.5) / n_f
            topx = lerp(-5.0, 5.0, u) if not is_dress else lerp(-4.0, 4.0, u)
            ty = -TORSO + 12 if not is_dress else -3
            hx = hemline[int(round((1 - u) * 10))]
            _drape(pen, B(topx, ty), (hx[0], hx[1] - 0.6), sway=-wind * 0.6 + (u - 0.5) * 1.5, w=1.0, a=115)
        if trim_c and not back and not is_dress:
            pen.line([B(0, -TORSO), (hip[0] + side_shift * .5, hip[1] + hem)], trim_c, 0.6)
        if trim_c:
            pen.line(hemline, trim_c, 0.8 if is_dress else 0.7, mat=trim_m)
            if is_dress:
                pen.line([B(-5.5, -4), B(5.5, -4)], trim_c, 0.8)
    elif body in ("suit", "uniform", "casual", "hoodie", "workwear", "vest", "armor"):
        hem = 4 if body in ("suit", "uniform", "armor") else 2.5
        top_col = main if body != "vest" else C(o.get("shirt_color", "white"))
        top_mat = mat if body != "vest" else "cotton"
        if o.get("figure") == "feminine":       # siluet wanita: pinggang ramping, pinggul sedikit melebar
            pen.poly([shL, shR, B(5.4, -TORSO + 9), B(4.9, -8), B(6.6, -1), (hip[0] + 7.0 * max(kx, .55), hip[1] + hem),
                      (hip[0] - 7.0 * max(kx, .55), hip[1] + hem), B(-6.6, -1), B(-4.9, -8), B(-5.4, -TORSO + 9)],
                     fill=top_col, outline=rim, width=0.4, mat=top_mat)
        else:
            pen.poly([shL, shR, B(7.2, -1), (hip[0] + 6.8 * max(kx, .55), hip[1] + hem),
                      (hip[0] - 6.8 * max(kx, .55), hip[1] + hem), B(-7.2, -1)], fill=top_col, outline=rim, width=0.4,
                     mat=top_mat)
        if not back:
            for s in (-1, 1):     # lipatan tarikan dari pinggang ke dada
                pen.fold([B(s * 1.0, -6), B(s * 5.5, -13)], 0.7, 55)
                pen.fold([B(s * 6.8, -TORSO + 5), B(s * 5.0, -TORSO + 11)], 0.7, 55)
        else:
            pen.fold([B(0, -TORSO + 1), B(0, hem - 0.5)], 0.5, 90)
            for s in (-1, 1):
                pen.fold([B(s * 2.5, -TORSO + 4), B(s * 5.5, -TORSO + 9)], 0.8, 70)
        if body == "vest" and not back:
            vc = main
            pen.poly([B(-6.5, -TORSO + 3), B(-1, -TORSO + 9), B(-1, 1.5), B(-6.5, 1)], fill=vc, mat="wool")
            pen.poly([B(6.5, -TORSO + 3), B(1, -TORSO + 9), B(1, 1.5), B(6.5, 1)], fill=vc, mat="wool")
            for i in range(4):
                pen.circle(B(-1.6, -TORSO + 11 + i * 3.2), 0.45, fill=shade(vc, 1.8) if sum(vc[:3]) < 120 else shade(vc, 0.6))
            for s in (-1, 1):
                pen.fold([B(s * 2.6, -5.0), B(s * 5.6, -5.3)], 0.45, 120)
        if body == "workwear" and not back:
            vest = C(o.get("vest_color", "yellow"))
            pen.poly([B(-7, -TORSO + 2), B(-2, -TORSO + 2), B(-2, 2), B(-7, 2)], fill=vest, mat="canvas")
            pen.poly([B(7, -TORSO + 2), B(2, -TORSO + 2), B(2, 2), B(7, 2)], fill=vest, mat="canvas")
            for yy in (-10, -4):
                pen.line([B(-7, yy), B(-2, yy)], (225, 225, 230, 255), 0.8, caps=False, mat="plastic")
                pen.line([B(2, yy), B(7, yy)], (225, 225, 230, 255), 0.8, caps=False, mat="plastic")
            for s in (-1, 1):
                pen.poly([B(s * 2.6, -1.5), B(s * 6.2, -1.5), B(s * 6.2, 1.5), B(s * 2.6, 1.5)], fill=shade(vest, 0.92),
                         outline=shade(vest, 0.7), width=0.25)
        if body == "armor":
            metal = main
            pen.poly([B(-7, -TORSO + 4), B(7, -TORSO + 4), B(6, -6), B(0, -3), B(-6, -6)], fill=shade(metal, 1.25),
                     outline=GOLD if trim_c else rim, width=0.5, mat="metal")
            for s in (-1, 1):
                pen.ellipse(B(s * 9.5, -TORSO + 1.5), 4.4, 3.0, fill=shade(metal, 1.1), outline=trim_c or rim, width=0.5,
                            mat="metal")
            for i in range(3):
                pen.poly([B(-7 + i * 4.6, 3), B(-2.6 + i * 4.6, 3), B(-2.8 + i * 4.6, 12), B(-6.8 + i * 4.6, 12)],
                         fill=shade(metal, 0.9), outline=trim_c or rim, width=0.35, mat="metal")
            for p_ in (B(-6, -TORSO + 5.5), B(6, -TORSO + 5.5), B(-5, -7), B(5, -7)):
                pen.circle(p_, 0.45, fill=GOLD_L if trim_c else (200, 200, 210, 255))
            pen.gleam([B(-4.5, -TORSO + 6), B(-2.5, -8)], 0.9, 90)
            if not back:
                pen.text(B(0, -15), "RG", 4.0, GOLD)
        if body == "uniform" and not back:
            pen.fold([B(0, -TORSO + 2), B(0, hem - 0.3)], 0.45, 110)    # plaket kancing
            for s in (-1, 1):
                pen.poly([B(s * 2.3, -17.5), B(s * 6.2, -17.5), B(s * 6.2, -12.5), B(s * 2.3, -12.5)], fill=shade(main, 0.95),
                         mat=mat)
                pen.poly([B(s * 2.1, -18), B(s * 6.4, -18), B(s * 6.4, -16.2), B(s * 4.25, -15.6), B(s * 2.1, -16.2)],
                         fill=shade(main, 1.08), mat=mat)
                pen.fold([B(s * 2.1, -15.9), B(s * 6.4, -15.9)], 0.45, 120)
                pen.circle(B(s * 4.25, -16.4), 0.45, fill=GOLD)
            for i in range(4):
                pen.circle(B(0.15, -21 + i * 5), 0.55, fill=GOLD, mat="gold" if pen.hq else None)
        if body == "suit" and not back:
            for s in (-1, 1):      # saku berpenutup di pinggul
                flap = [B(s * 2.6, -1.6), B(s * 6.3, -1.8), B(s * 6.3, 0.2), B(s * 2.6, 0.4)]
                pen.poly(flap, fill=shade(main, 1.14), mat=mat)
                pen.fold([B(s * 2.6, 0.7), B(s * 6.3, 0.5)], 0.45, 75)
                pen.gleam([B(s * 2.7, -1.5), B(s * 6.2, -1.7)], 0.3, 50)
            pen.fold([B(3.6, -TORSO + 9.5), B(6.4, -TORSO + 9.2)], 0.4, 130)      # saku dada
            if o.get("pocket_square"):
                pen.poly([B(4.0, -TORSO + 9.3), B(4.8, -TORSO + 8.0), B(5.6, -TORSO + 9.0), B(6.2, -TORSO + 8.2), B(6.0, -TORSO + 9.2)],
                         fill=C(o["pocket_square"]))
    if body in ("casual", "hoodie") and not back:
        if body == "hoodie":
            pk = [B(-5.2, -7.5), B(5.2, -7.5), B(6.2, 0.5), B(-6.2, 0.5)]
            pen.poly(pk, fill=shade(main, 1.04), mat="knit")
            pen.fold([pk[0], pk[1]], 0.6, 120)
            for s in (-1, 1):
                pen.fold([B(s * 5.2, -7.5), B(s * 6.2, 0.5)], 0.45, 90)
                pen.line([B(s * 1.6, -TORSO + 1.5), B(s * 1.9, -TORSO + 8.5)], shade(main, 1.6) if sum(main[:3]) < 200 else
                         shade(main, 0.7), 0.35)
            pen.poly([B(-6.9, 0.2), B(6.9, 0.2), (hip[0] + 6.8 * max(kx, .55), hip[1] + 2.5),
                      (hip[0] - 6.8 * max(kx, .55), hip[1] + 2.5)], fill=shade(main, 0.9), mat="knit")
        else:
            pen.fold([B(-6.8, 1.2), B(6.8, 1.2)], 0.35, 90)
            for s in (-1, 1):
                pen.fold([B(s * 2.5, -3.5), B(s * 6.0, -1.5)], 0.6, 70)
        pen.fold([(nc[0] - 3.2, nc[1] + 1.6), (nc[0], nc[1] + 2.8), (nc[0] + 3.2, nc[1] + 1.6)], 0.6, 110)   # garis leher
    if body == "casual" and not back and o.get("collar"):          # kemeja: kerah runcing + plaket kancing
        cc = shade(main, 1.35) if sum(main[:3]) < 150 else shade(main, 0.75)
        for s in (-1, 1):
            pen.poly([(nc[0], nc[1] + 1.2), (nc[0] + s * 3.6, nc[1] - 0.6), (nc[0] + s * 4.4, nc[1] + 1.4), (nc[0] + s * 1.6, nc[1] + 4.4)],
                     fill=shade(main, 1.08), outline=cc, width=0.3, mat=mat)
        pen.fold([B(0.2, -TORSO + 4.5), B(0.2, 2.0)], 0.4, 110)
        for i in range(5):
            pen.circle(B(0.9, -TORSO + 6 + i * 5.2), 0.42, fill=cc)
    if body == "casual" and not back and o.get("jacket"):         # jaket terbuka (denim): panel, kerah, jahitan kontras
        jc = C(o["jacket"]); st = C(o.get("stitch", (150, 120, 70)))
        for s in (-1, 1):
            pnl = [B(s * 2.3, -TORSO + 0.6), B(s * 7.6, -TORSO + 0.2), B(s * 7.3, -1), B(s * 7.0, 3.4), B(s * 3.0, 3.6), B(s * 2.8, -TORSO + 9)]
            pen.poly(pnl, fill=jc, outline=shade(jc, 1.7), width=0.3, mat="denim" if "denim" in str(o.get("jacket_mat", "denim")) else "cotton")
            pen.poly([B(s * 2.3, -TORSO + 0.6), B(s * 4.8, -TORSO - 0.8), B(s * 4.2, -TORSO + 3.6), B(s * 2.9, -TORSO + 7.5)],
                     fill=shade(jc, 1.15), outline=shade(jc, 1.8), width=0.3, mat="cotton")         # kerah
            pen.line([B(s * 3.4, -TORSO + 10.5), B(s * 6.6, -TORSO + 10.2)], st, 0.25, caps=False)  # jahitan saku dada
            pen.line([B(s * 3.4, -TORSO + 13.4), B(s * 6.6, -TORSO + 13.1)], st, 0.25, caps=False)
            pen.line([B(s * 3.0, 0.6), B(s * 7.1, 0.4)], st, 0.25, caps=False)                       # jahitan pinggang
            pen.circle(B(s * 5.0, -TORSO + 12.0), 0.4, fill=(170, 172, 178, 255))                     # kancing logam
    if body == "hoodie" and pose.view != "back":
        pen.poly([B(-6.2, -TORSO - 0.3), B(-3.8, -TORSO - 2.6), B(3.8, -TORSO - 2.6), B(6.2, -TORSO - 0.3),
                  B(3.2, -TORSO + 2.4), B(-3.2, -TORSO + 2.4)], fill=shade(main, 0.92), mat="knit")
    # kerah tinggi cloak_coat
    if body == "cloak_coat" and not back:
        hc = sk["head"]
        for s in (-1, 1):
            pen.poly([B(s * 3.0, -TORSO - 1), (hc[0] + s * 13.5, hc[1] + 5), (hc[0] + s * 15.5, hc[1] - 6), B(s * 9.5, -TORSO + 1)],
                     fill=main, outline=GOLD, width=0.45, mat=mat)
            pen.fold([(hc[0] + s * 12.5, hc[1] + 4), B(s * 6.0, -TORSO + 0.5)], 0.8, 110)
    pen.fx.flush(0.5)


def draw_front_details(pen, sk, pose, o, rim):
    """Kemeja, dasi, kerah jas (lapel), kancing, sabuk, emblem, aksesori dada."""
    B = sk["body"]
    body = o.get("body", "suit")
    if pose.view == "back":
        if o.get("back_emblem") and not o.get("coat_drape"):
            draw_crown(pen, B(0, -18.5), 2.6, GOLD)
            pen.text(B(0, -11), "RG", 7.5, GOLD)
        if o.get("belt") and body != "suit":
            pen.line([B(-6.6, -1.8), B(6.6, -1.8)], GOLD if "gold" in o["belt"] else C("brown"), 1.5,
                     mat="gold" if "gold" in o["belt"] else "leather")
        pen.fx.flush(0.5)
        return
    hip, f = sk["hip"], pose.facing
    nc = sk["neck"]
    main = C(o.get("color", (17, 17, 20)))
    shift = f * (1.6 if pose.view == "three_quarter" else 3.2 if pose.view == "side" else 0)
    shirt = o.get("shirt", "white")
    trim_gold = o.get("trim") == "gold"
    if shirt and body not in ("robe", "monk_robe", "dress", "armor", "casual", "hoodie"):
        sc = C(shirt)
        wc = o.get("waistcoat") if body == "suit" else None
        vb = B(shift / max(sk["kx"], .3), -TORSO + (14.5 if wc else 11))
        pen.poly([(nc[0] - 3.4 + shift, nc[1] + 1.5), (nc[0] + 3.4 + shift, nc[1] + 1.5), vb], fill=sc, mat="cotton")
        neck = o.get("neck") or {}
        nt = neck.get("type", "tie")
        if nt == "tie":
            tie = C(neck.get("color", (12, 12, 14)))
            tb = B(shift / max(sk["kx"], .3), -TORSO + 10.2)
            pen.poly([(nc[0] - 0.75 + shift, nc[1] + 3.0), (nc[0] + 0.75 + shift, nc[1] + 3.0), (tb[0] + 1.0, tb[1] - 1.1), tb,
                      (tb[0] - 1.0, tb[1] - 1.1)], fill=tie, mat="satin")
            pen.poly([(nc[0] - 1.25 + shift, nc[1] + 1.4), (nc[0] + 1.25 + shift, nc[1] + 1.4), (nc[0] + 0.8 + shift, nc[1] + 3.2),
                      (nc[0] - 0.8 + shift, nc[1] + 3.2)], fill=shade(tie, 1.15) if sum(tie[:3]) > 60 else (30, 30, 34, 255))
            pen.fold([(nc[0] + 0.2 + shift, nc[1] + 3.4), (tb[0] + 0.2, tb[1] - 1.5)], 0.35, 70)
        elif nt == "bow_tie":
            bc = C(neck.get("color", (12, 12, 14)))
            x, y = nc[0] + shift, nc[1] + 2.4
            pen.poly([(x, y), (x - 2.4, y - 1.3), (x - 2.4, y + 1.3)], fill=bc)
            pen.poly([(x, y), (x + 2.4, y - 1.3), (x + 2.4, y + 1.3)], fill=bc)
            pen.circle((x, y), 0.6, fill=shade(bc, 1.3) if sum(bc[:3]) > 60 else (34, 34, 38, 255))
        elif nt == "tee":          # kaus leher bulat + kalung tipis (tokoh GENESIS)
            cc = C(neck.get("color", (196, 200, 208)))
            arc = [(nc[0] + shift + 3.3 * math.cos(math.pi * k / 12), nc[1] + 1.3 + 2.0 * math.sin(math.pi * k / 12)) for k in range(13)]
            pen.line(arc, shade(sc, 0.72), 0.45, caps=False)
            if neck.get("chain", True):
                ch_ = [(nc[0] + shift + 3.0 * math.cos(math.pi * k / 16) - pose.coat_wind * .20 * math.sin(math.pi * k / 16), nc[1] + 1.6 + 5.4 * math.sin(math.pi * k / 16)) for k in range(17)]
                pen.line(ch_, shade(cc, 0.55), 0.62, caps=False); pen.line(ch_, cc, 0.36, caps=False)
                pen.circle((nc[0] + shift - pose.coat_wind * .22, nc[1] + 7.4), 0.62, fill=cc, outline=shade(cc, 0.5), width=0.15)
        elif nt == "clerical":
            pen.poly([(nc[0] - 3.4 + shift, nc[1] + 1.5), (nc[0] + 3.4 + shift, nc[1] + 1.5), vb], fill=(18, 18, 22, 255),
                     mat="cotton")
            pen.poly([(nc[0] - 0.9 + shift, nc[1] + 1.2), (nc[0] + 0.9 + shift, nc[1] + 1.2),
                      (nc[0] + 0.9 + shift, nc[1] + 2.6), (nc[0] - 0.9 + shift, nc[1] + 2.6)], fill=WHITE)
        if wc and pose.view != "side":     # rompi jas tiga potong: dasi masuk ke dalam rompi
            wcol = C(wc)
            vx = shift / max(sk["kx"], .3)
            pen.poly([(nc[0] - 3.6 + shift, nc[1] + 1.9), B(vx - 0.2, -TORSO + 7.6), B(vx + 0.2, -TORSO + 7.6),
                      (nc[0] + 3.6 + shift, nc[1] + 1.9), vb], fill=wcol, mat="satin")     # hanya terlihat di antara lapel
            for s_ in (-1, 1):
                pen.line([(nc[0] + s_ * 3.4 + shift, nc[1] + 2.1), B(vx + s_ * 0.25, -TORSO + 7.8)], shade(wcol, 1.6), 0.2,
                         caps=False)
            for i in range(3):
                pen.circle(B(vx, -TORSO + 9.4 + i * 2.1), 0.36, fill=_acc(o, True) if (o.get("trim") == "gold" or o.get("accent")) else shade(wcol, 2.2),
                           mat=_acc_mat(o))
            if o.get("tie_bar") and nt == "tie":
                pen.line([(nc[0] - 1.1 + shift, nc[1] + 5.4), (nc[0] + 1.1 + shift, nc[1] + 5.4)], _acc(o, True), 0.35, caps=False,
                         mat=_acc_mat(o))
        if nt not in ("clerical", "tee"):     # ujung kerah kemeja
            for s in (-1, 1):
                pen.poly([(nc[0] + s * 0.5 + shift, nc[1] + 1.1), (nc[0] + s * 3.6 + shift, nc[1] + 0.9),
                          (nc[0] + s * 1.6 + shift, nc[1] + 3.9)], fill=sc, outline=shade(sc, 0.75), width=0.18)
        jacket = body in ("long_coat", "suit", "lab_coat") and pose.view != "side"
        if jacket:
            lap_col = (shade(main, 1.2) if sum(main[:3]) < 120 else shade(main, 0.97))
            lap_mat = "satin" if body != "lab_coat" and sum(main[:3]) < 120 else body_mat(o)
            for s in (-1, 1):
                L = _lapel_pts(sk, B, nc, vb, s, shift)
                pen.fold([_add(L[3], (s * 0.6, 0.4)), _add(L[4], (s * 0.7, 0.4)), _add(L[5], (s * 0.5, 0.6))], 0.9, 140)
                pen.poly(L, fill=lap_col, mat=lap_mat)
                pen.line([L[1], L[3]], shade(lap_col, 0.5), 0.25, caps=False)       # jahitan gorge
                edge = GOLD if trim_gold else shade(lap_col, 1.5)
                pen.line([L[2], L[3], L[4], L[5]] if not trim_gold else [L[1], L[2], L[3], L[4], L[5]], edge,
                         0.5 if trim_gold else 0.25, caps=False)
            pen.fx.flush(0.4)
            if o.get("lapel_pin"):      # pin kerah RG (emas) di lapel kiri-layar
                Lp = _lapel_pts(sk, B, nc, vb, -1, shift)
                pc = _at(Lp[3], Lp[4], 0.6)
                pen.circle(pc, 1.25, fill=(14, 12, 10, 255), outline=_acc(o, True), width=0.3, mat=_acc_mat(o))
                pen.text(pc, "RG", 1.25, _acc(o, True))
            if body == "long_coat" and o.get("inner"):
                for i in range(3):
                    pen.circle(B(shift * 0.3, -TORSO + 13.2 + i * 3.4), 0.45, fill=C("gold_dark"))
            if body == "suit":
                for yy in (-TORSO + 14.5, -TORSO + 19.5):
                    pen.circle(B(shift * 0.3, yy), 0.6, fill=shade(main, 0.55) if sum(main[:3]) > 90 else (40, 40, 46, 255),
                               outline=shade(main, 1.6) if sum(main[:3]) < 90 else shade(main, 0.4), width=0.15)
                pen.fold([B(shift * 0.3, -TORSO + 20), B(-1.5 + shift * 0.3, 3.8)], 0.6, 110)
                pen.fold([B(shift * 0.3, -TORSO + 20), B(1.5 + shift * 0.3, 3.8)], 0.6, 110)
                for s in (-1, 1):     # tarikan dari kancing (X-fold)
                    pen.fold([B(shift * 0.3 + s * 0.8, -TORSO + 19.5), B(s * 5.2, -TORSO + 13)], 0.55, 55)
        else:
            lap = GOLD if trim_gold else rim
            pen.line([(nc[0] - 3.6 + shift, nc[1] + 1.2), (vb[0] - 0.4, vb[1] - 0.5)], lap, 0.55)
            pen.line([(nc[0] + 3.6 + shift, nc[1] + 1.2), (vb[0] + 0.4, vb[1] - 0.5)], lap, 0.55)
        if body == "lab_coat":
            pen.poly([B(3.4, -TORSO + 9.5), B(6.6, -TORSO + 9.5), B(6.6, -TORSO + 13.5), B(3.4, -TORSO + 13.5)],
                     fill=shade(main, 0.97), outline=shade(main, 0.78), width=0.2)
            pen.line([B(4.3, -TORSO + 8.2), B(4.3, -TORSO + 10.5)], (40, 70, 160, 255), 0.45, caps=False)
            pen.line([B(5.3, -TORSO + 8.6), B(5.3, -TORSO + 10.5)], (30, 30, 34, 255), 0.45, caps=False)
    bs = o.get("busana")
    if bs:
        sf = nc[0] - B(0, -TORSO)[0]; tk = shade(main, 0.55); st = shade(main, 1.9)
        if bs in ("tee", "tee_premium"):      # rib leher + jahitan + saku kecil
            arc = [(nc[0] + 3.5 * math.cos(math.pi * i / 12), nc[1] + 1.0 + 2.3 * math.sin(math.pi * i / 12)) for i in range(13)]
            pen.line(arc, shade(main, 0.80), 0.75, caps=False); pen.line([(a_, b_ + .55) for a_, b_ in arc], shade(main, 0.62), 0.16, caps=False)
            pen.line([B(-6.7, 0.5), B(6.7, 0.5)], shade(main, 0.72), 0.16, caps=False)
            if bs == "tee_premium":
                pen.poly([B(2.2, -TORSO + 7.4), B(5.2, -TORSO + 7.4), B(5.2, -TORSO + 10.6), B(3.7, -TORSO + 11.4), B(2.2, -TORSO + 10.6)], fill=shade(main, 0.97), outline=shade(main, 0.74), width=0.16)
        if bs == "denim":                     # jaket denim terbuka: kaus dalam, kerah, saku, jahitan, kancing logam
            inn = C(o.get("inner", (226, 222, 212)))
            pen.poly([B(-2.6, -TORSO - 0.2), B(2.6, -TORSO - 0.2), B(2.1, 1.0), B(-2.1, 1.0)], fill=inn, mat="cotton")
            arc = [(nc[0] + 2.7 * math.cos(math.pi * i / 10), nc[1] + 1.0 + 2.2 * math.sin(math.pi * i / 10)) for i in range(11)]
            pen.line(arc, shade(inn, 0.74), 0.5, caps=False)
            for s in (-1, 1):
                pen.line([B(s * 2.6, -TORSO + 1.0), B(s * 2.1, 1.0)], tk, 0.7, caps=False)
                pen.line([B(s * 3.3, -TORSO + 3.4), B(s * 2.9, 0.8)], st, 0.16, caps=False)
                pen.poly([B(s * 1.9, -TORSO - 0.6), B(s * 5.4, -TORSO - 1.5), B(s * 6.2, -TORSO + 2.2), B(s * 3.4, -TORSO + 4.3)], fill=shade(main, 1.22), outline=tk, width=0.28, mat="denim")
                pen.poly([B(s * 3.5, -TORSO + 7.0), B(s * 6.4, -TORSO + 7.0), B(s * 6.3, -TORSO + 8.8), B(s * 4.95, -TORSO + 9.7), B(s * 3.6, -TORSO + 8.8)], fill=shade(main, 1.16), outline=st, width=0.15, mat="denim")
                pen.circle(B(s * 4.95, -TORSO + 8.7), 0.36, fill=(196, 178, 140, 255))
                pen.line([B(s * 4.6, -TORSO + 10.4), B(s * 4.1, 0.6)], st, 0.14, caps=False)
                for yy in (-13, -8.5, -4):
                    if s > 0: pen.circle(B(2.95, yy), 0.40, fill=(200, 184, 146, 255), outline=(70, 60, 46, 255), width=0.1)
        if bs == "kemeja":                    # kemeja: kerah, plaket, kancing, saku
            for s in (-1, 1):
                pen.poly([(nc[0], nc[1] + 2.4), (nc[0] + s * 1.6, nc[1] - 0.8), (nc[0] + s * 4.6, nc[1] - 0.2), (nc[0] + s * 3.8, nc[1] + 3.8)], fill=shade(main, 1.45), outline=tk, width=0.24, mat="cotton")
            pen.poly([(nc[0] - 1.5, nc[1] + 1.2), (nc[0] + 1.5, nc[1] + 1.2), (nc[0], nc[1] + 5.4)], fill=(10, 10, 12, 255))
            pen.line([B(0.9, -TORSO + 6.0), B(0.9, 1.0)], shade(main, 0.6), 0.22, caps=False); pen.line([B(-0.9, -TORSO + 6.0), B(-0.9, 1.0)], shade(main, 1.5), 0.14, caps=False)
            for i in range(5): pen.circle(B(0, -TORSO + 7.0 + i * 3.3), 0.34, fill=(188, 184, 176, 255), outline=(40, 38, 36, 255), width=0.1)
            pen.poly([B(3.0, -TORSO + 7.6), B(6.0, -TORSO + 7.6), B(6.0, -TORSO + 11.2), B(3.0, -TORSO + 11.2)], outline=shade(main, 1.7), width=0.16)
        if bs == "blazer_w":                  # blazer oversized + atasan satin
            inn = C(o.get("inner", (26, 24, 28)))
            pen.poly([B(-3.4, -TORSO - 0.2), B(3.4, -TORSO - 0.2), B(1.5, -5.4), B(0, -3.6), B(-1.5, -5.4)], fill=inn, mat="satin")
            pen.line([B(-2.0, -TORSO + 2.2), B(0, -TORSO + 4.6), B(2.0, -TORSO + 2.2)], shade(inn, 2.2), 0.24, caps=False); pen.line([B(-1.6, -TORSO + 4.4), B(0, -TORSO + 6.6), B(1.7, -TORSO + 4.4)], shade(inn, 1.8), 0.2, caps=False)
            for s in (-1, 1):
                pen.poly([B(s * 2.8, -TORSO - 0.8), B(s * 5.0, -TORSO + 2.6), B(s * 6.3, -TORSO + 4.6), B(s * 4.9, -TORSO + 5.4), B(s * 5.5, -TORSO + 6.8), B(s * 0.5, -3.9), B(s * 1.5, -8.0)], fill=shade(main, 1.10), outline=shade(main, 0.62), width=0.22, mat="wool")
                pen.line([B(s * 3.0, -0.6), B(s * 5.9, -1.0)], shade(main, 0.62), 0.42, caps=False)
            pen.circle(B(0.4, -3.2), 0.55, fill=GOLD, outline=(90, 66, 30, 255), width=0.12); pen.line([B(0.2, -2.6), B(0.6, 2.2)], shade(main, 0.66), 0.22, caps=False)
        if bs == "satin":                     # atasan satin berkerah lipit
            for i in range(4): pen.line([B(-4.4 + i * .5, -TORSO + 0.8 + i * .4), B(-1.6, -TORSO + 3.2 + i * 1.7), B(0.2, -TORSO + 4.0 + i * 1.8), B(1.9, -TORSO + 3.1 + i * 1.7), B(4.4 - i * .5, -TORSO + 0.8 + i * .4)], shade(main, 1.55 if i % 2 else 0.68), 0.34, caps=False)
            for s in (-1, 1): pen.line([B(s * 5.0, -TORSO + 8), B(s * 3.6, -9), B(s * 4.6, -4)], shade(main, 1.5), 0.36, caps=False)
            pen.line([B(-5.0, -7.6), B(5.0, -7.6)], C(o.get("belt_color", GOLD)), 1.15, caps=False, mat="gold"); pen.poly([B(-1.0, -8.5), B(1.0, -8.5), B(1.0, -6.7), B(-1.0, -6.7)], outline=(250, 226, 160, 255), width=0.3)
        if bs == "rajut":                     # sweter rajut rib
            for i in range(-5, 6): pen.line([B(i * 1.12, -TORSO + 2.4), B(i * .92, -8), B(i * 1.15, 1.6)], shade(main, 0.80 if i % 2 else 1.18), 0.20, caps=False)
            pen.line([(nc[0] - 3.7, nc[1] + 1.0), (nc[0], nc[1] + 3.4), (nc[0] + 3.7, nc[1] + 1.0)], shade(main, 0.86), 1.1, mat="knit"); pen.line([B(-6.6, 1.6), B(6.6, 1.6)], shade(main, 0.84), 1.0, caps=False, mat="knit")
        if bs == "kulit":                     # jaket kulit biker
            inn = C(o.get("inner", (232, 228, 220)))
            pen.poly([B(-2.5, -TORSO - 0.2), B(2.9, -TORSO - 0.2), B(1.6, 1.0), B(-0.8, 1.0)], fill=inn, mat="cotton")
            for s in (-1, 1):
                pen.poly([B(s * 2.2, -TORSO - 0.9), B(s * 5.6, -TORSO + 0.6), B(s * 5.9, -TORSO + 4.0), B(s * 2.4, -TORSO + 7.4)], fill=shade(main, 1.7), outline=shade(main, 2.8), width=0.16, mat="leather")
                pen.line([B(s * 5.2, -TORSO + 8.5), B(s * 4.4, -9), B(s * 5.4, -3.4)], shade(main, 3.6), 0.34, caps=False)
                pen.line([B(s * 3.4, -5.6), B(s * 5.8, -7.0)], (186, 188, 194, 255), 0.34, caps=False)
            pen.line([B(2.4, -TORSO + 7.2), B(1.7, 1.0)], (196, 198, 204, 255), 0.42, caps=False)
        if bs == "outer":                     # outer panjang + inner
            inn = C(o.get("inner", (240, 236, 228)))
            pen.poly([B(-2.4, -TORSO - 0.2), B(2.4, -TORSO - 0.2), B(2.2, 2.4), B(-2.2, 2.4)], fill=inn, mat="cotton")
            for s in (-1, 1): pen.line([B(s * 2.5, -TORSO), B(s * 2.3, 2.4)], shade(main, 0.68), 0.6, caps=False); pen.line([B(s * 4.4, -TORSO + 6), B(s * 4.0, 2.0)], shade(main, 1.22), 0.18, caps=False)
        if bs == "hoodie_zip":
            pen.line([B(0, -TORSO + 2.4), B(0, 1.6)], (176, 178, 184, 255), 0.42, caps=False, mat="silver" if False else None); ac = C(o.get("accent", (31, 160, 148)))
            for s in (-1, 1):
                pen.line([B(s * 1.7, -TORSO + 1.6), B(s * 2.0, -TORSO + 9.0)], ac, 0.42); pen.circle(B(s * 2.0, -TORSO + 9.4), 0.42, fill=(200, 200, 206, 255))
        if o.get("kalung"):
            kc = C(o["kalung"]); ch_ = [(nc[0] + 3.0 * math.cos(math.pi * i / 16), nc[1] + 1.4 + 6.2 * math.sin(math.pi * i / 16)) for i in range(17)]
            pen.line(ch_, shade(kc, 0.5), 0.60, caps=False); pen.line(ch_, kc, 0.34, caps=False); pen.poly([(nc[0], nc[1] + 6.9), (nc[0] + .75, nc[1] + 7.9), (nc[0], nc[1] + 9.0), (nc[0] - .75, nc[1] + 7.9)], fill=kc, outline=shade(kc, .5), width=.12)
    if body in ("casual", "hoodie") and o.get("print"):
        pen.text(B(0, -14), o["print"], 4.0, GOLD)
    neck = o.get("neck") or {}
    if neck.get("type") == "scarf":
        scc = C(neck.get("color", "red"))
        pen.line([(nc[0] - 4.2, nc[1] + 1.6), (nc[0] + 4.2, nc[1] + 1.6)], scc, 2.6, mat="knit")
        tail = [(nc[0] + 3 + shift, nc[1] + 2), (nc[0] + 4.0 + shift - pose.coat_wind * 0.6, nc[1] + 7.5),
                (nc[0] + 4.5 + shift - pose.coat_wind * 1.2, nc[1] + 13)]
        pen.line(tail, scc, 2.2, mat="knit")
        pen.fold([(nc[0] - 3.5, nc[1] + 1.4), (nc[0] + 3.5, nc[1] + 2.0)], 0.4, 90)
        for k in (-0.5, 0.5):
            pen.line([_add(tail[-1], (k, 0)), _add(tail[-1], (k * 1.2, 1.4))], scc, 0.3, caps=False)
    if neck.get("type") == "stole":
        stc = C(neck.get("color", "purple"))
        for s in (-1, 1):
            pen.line([(nc[0] + s * 3.2 + shift, nc[1] + 1.5), B(s * 3.2, 2)], stc, 1.6, mat="satin")
    belt = o.get("belt")
    if belt and body != "suit":
        bc = GOLD if "gold" in belt else (C("brown") if belt == "brown" else (30, 30, 30, 255))
        bl, br = B(-6.6, -1.8), B(6.6, -1.8)
        pen.line([bl, br], bc, 1.5, mat="gold" if "gold" in belt else "leather")
        mid = ((bl[0] + br[0]) / 2 + shift * 0.4, (bl[1] + br[1]) / 2)
        if belt == "gold_rg":
            pen.circle(mid, 1.6, (10, 10, 12, 255), outline=GOLD_L, width=0.45)
            pen.text(mid, "RG", 1.7, GOLD_L)
        elif belt == "utility":
            for k in (-4, 4):
                pen.poly([(mid[0] + k - 1, mid[1] - 1), (mid[0] + k + 1, mid[1] - 1), (mid[0] + k + 1, mid[1] + 1.6),
                          (mid[0] + k - 1, mid[1] + 1.6)], fill=(50, 50, 40, 255), outline=(30, 30, 24, 255), width=0.2)
        else:
            pen.poly([(mid[0] - 1.1, mid[1] - 1.0), (mid[0] + 1.1, mid[1] - 1.0), (mid[0] + 1.1, mid[1] + 1.0),
                      (mid[0] - 1.1, mid[1] + 1.0)], outline=GOLD_L if "gold" not in belt else shade(GOLD, 0.6), width=0.3)
    emblem = o.get("emblem")
    if emblem == "chest_rg":
        pen.text(B(-4.4 * f, -TORSO + 13.4), "RG", 3.0, GOLD)
    elif emblem == "big_rg":
        pen.text(B(shift * 0.3, -13.5), "RG", 7.0, GOLD)
    for acc in o.get("accessories", []):
        if acc == "badge":
            pen.poly([B(4.5, -18), B(6.5, -18), B(6.5, -15.5), B(5.5, -14.5), B(4.5, -15.5)], fill=GOLD)
        elif acc == "medals":
            for i in range(3):
                pen.line([B(-6 + i * 1.6, -19), B(-6 + i * 1.6, -17)], [(180, 30, 30, 255), (30, 60, 160, 255),
                                                                         (30, 120, 60, 255)][i], 0.9, caps=False)
                pen.circle(B(-6 + i * 1.6, -16.2), 0.7, fill=GOLD)
        elif acc == "epaulettes":
            for s in (-1, 1):
                pen.ellipse(sk["shL"] if s < 0 else sk["shR"], 3.0, 1.2, fill=GOLD, mat="gold")
        elif acc == "name_tag":
            pen.poly([B(3.5, -16), B(7, -16), B(7, -14), B(3.5, -14)], fill=WHITE)
        elif acc == "cross_pendant":
            c = B(0, -14)
            pen.line([(c[0], c[1] - 2), (c[0], c[1] + 2.4)], GOLD, 0.6)
            pen.line([(c[0] - 1.3, c[1] - 0.6), (c[0] + 1.3, c[1] - 0.6)], GOLD, 0.6)
        elif acc == "beads":
            for i in range(9):
                a = math.pi * (0.15 + 0.7 * i / 8)
                pen.circle((nc[0] + math.cos(a) * 4.6, nc[1] + 1 + math.sin(a) * 6), 0.6, fill=(120, 80, 40, 255))
        elif acc == "sash":
            scc = C(o.get("sash_color", "red"))
            pen.line([B(-7, -TORSO + 2), B(6.5, -2)], scc, 2.0, mat="satin")
        elif acc == "apron":
            ac = C(o.get("apron_color", "white"))
            pen.poly([B(-4.6, -TORSO + 9), B(4.6, -TORSO + 9), B(6.0, -2), (sk["hip"][0] + 6.8, sk["hip"][1] + 13 * FOOT_Y / _FOOT_Y0),
                      (sk["hip"][0] - 6.8, sk["hip"][1] + 13 * FOOT_Y / _FOOT_Y0), B(-6.0, -2)], fill=ac, outline=shade(ac, 0.7),
                     width=0.3, mat="cotton")
            pen.line([B(-4.6, -TORSO + 9), nc], shade(ac, 0.8), 0.4)
            pen.line([B(4.6, -TORSO + 9), nc], shade(ac, 0.8), 0.4)
            pen.poly([B(-2.8, -7.5), B(2.8, -7.5), B(2.8, -4.5), B(-2.8, -4.5)], outline=shade(ac, 0.75), width=0.3)
        elif acc == "usekh":         # kalung lebar emas Mesir
            for i in range(3):
                pen.arc((nc[0], nc[1] - 0.5), 6.5 + i * 1.6, 4.5 + i * 1.6, 10, 170,
                        [GOLD, (40, 90, 170, 255), GOLD_L][i], 1.3)
        elif acc == "stethoscope":
            pen.arc((nc[0], nc[1] + 1.5), 4.8, 6.5, 0, 180, (40, 40, 46, 255), 0.6)
            pen.line([B(-4.8, -TORSO + 7.5), B(-3.0, -TORSO + 13)], (40, 40, 46, 255), 0.5)
            pen.circle(B(-3.0, -TORSO + 13.6), 1.1, fill=(190, 190, 200, 255), mat="metal")
        elif acc == "reflective":    # strip reflektif (ojol/petugas)
            rc_ = C(o.get("reflective_color", (210, 240, 60)))
            for yy in (-TORSO + 11, -TORSO + 16):
                pen.line([B(-6.6, yy), B(6.6, yy)], rc_, 1.0, caps=False)
                pen.line([B(-6.6, yy + 1.1), B(6.6, yy + 1.1)], (220, 220, 225, 255), 0.5, caps=False)
        elif acc == "scarf_neck":
            sc_ = C(o.get("scarf_color", "red"))
            pen.ellipse((nc[0], nc[1] + 1.2), 5.0, 1.8, fill=sc_, mat="knit")
            pen.line([(nc[0] + 2, nc[1] + 2), (nc[0] + 3, nc[1] + 9)], sc_, 1.6, mat="knit")
        elif acc == "bow_tie":
            c = (nc[0], nc[1] + 1.6)
            pen.poly([c, (c[0] - 2.6, c[1] - 1.3), (c[0] - 2.6, c[1] + 1.3)], fill=C(o.get("tie_color", "red")))
            pen.poly([c, (c[0] + 2.6, c[1] - 1.3), (c[0] + 2.6, c[1] + 1.3)], fill=C(o.get("tie_color", "red")))
    pen.fx.flush(0.45)


KIT_TORSO = ("hauberk", "surcoat", "plate", "gambeson", "muscle_cuirass", "linothorax", "segmentata", "scale", "lamellar")


def draw_kit(pen, sk, pose, o, rim):
    """Zirah per zaman di atas badan: rantai (hauberk), surcoat bersalib, zirah lempeng, gambeson,
    kuiras otot perunggu, linothorax + pteruges. Kunci outfit: kit, kit_color, surcoat_color, cross_color."""
    kit = o.get("kit")
    if kit not in KIT_TORSO:
        return
    B = sk["body"]
    back = pose.view == "back"
    kc = C(o.get("kit_color", {"hauberk": (128, 132, 140), "surcoat": (128, 132, 140), "plate": (176, 182, 192),
                              "gambeson": (196, 180, 140), "muscle_cuirass": (178, 128, 58),
                              "linothorax": (232, 224, 200), "segmentata": (168, 172, 180), "scale": (150, 120, 70),
                              "lamellar": (60, 48, 36)}[kit]))
    torso = [B(-7.2, -TORSO + 1.5), B(7.2, -TORSO + 1.5), B(7.0, 3.5), B(-7.0, 3.5)]

    def mail(y0, y1, x0=-6.6, x1=6.6, col=kc):
        yy, j = y0, 0
        while yy < y1:
            xx = x0 + (0.9 if j % 2 else 0)
            while xx <= x1:
                pen.arc(B(xx, yy), 0.9, 0.6, 0, 180, shade(col, 0.62), 0.22)
                xx += 1.8
            yy += 1.6
            j += 1

    if kit in ("hauberk", "surcoat"):
        pen.poly(torso, fill=kc, outline=rim, width=0.4, mat="metal")
        mail(-TORSO + 3, 3.5)
        if kit == "surcoat":
            sc = C(o.get("surcoat_color", (236, 232, 222)))
            pen.poly([B(-5.4, -TORSO + 2.5), B(5.4, -TORSO + 2.5), B(6.8, 3.6), B(-6.8, 3.6)], fill=sc, outline=rim,
                     width=0.35, mat="cotton")
            pen.fold([B(-2.5, -6), B(-3.5, 3)], 0.6, 70)
            pen.fold([B(2.5, -6), B(3.5, 3)], 0.6, 70)
            if o.get("cross_color"):
                cr = C(o["cross_color"])
                pen.line([B(0, -TORSO + 5), B(0, -4)], cr, 2.2, caps=False, mat="cotton")
                pen.line([B(-4.2, -TORSO + 10.5), B(4.2, -TORSO + 10.5)], cr, 2.2, caps=False, mat="cotton")
            pen.line([B(-6.6, -1.2), B(6.6, -1.2)], C(o.get("belt_color", (60, 40, 24))), 1.1, caps=False, mat="leather")
    elif kit == "gambeson":
        pen.poly(torso, fill=kc, outline=rim, width=0.4, mat="cotton")
        for i in range(-3, 4):
            pen.line([B(i * 2.0, -TORSO + 2.5), B(i * 2.0, 3.2)], shade(kc, 0.78), 0.3, caps=False)
        pen.line([B(-6.6, -1.2), B(6.6, -1.2)], (70, 48, 28, 255), 1.0, caps=False, mat="leather")
    elif kit == "plate":
        pen.poly(torso, fill=shade(kc, 0.85), outline=rim, width=0.4, mat="metal")
        pen.poly([B(-6.6, -TORSO + 3), B(0, -TORSO + 2), B(6.6, -TORSO + 3), B(6.0, -3), B(0, -1.2), B(-6.0, -3)],
                 fill=kc, outline=shade(kc, 0.6), width=0.35, mat="metal")
        pen.line([B(0, -TORSO + 2.5), B(0, -1.5)], shade(kc, 1.3), 0.5, caps=False)          # punggung dada (ridge)
        for i in range(3):                                                                   # faulds (lempeng pinggang)
            yy = -1.6 + i * 1.8
            pen.poly([B(-6.8, yy), B(6.8, yy), B(6.9, yy + 1.9), B(-6.9, yy + 1.9)], fill=shade(kc, 0.95 - i * 0.05),
                     outline=shade(kc, 0.55), width=0.3, mat="metal")
        for s_ in (-1, 1):                                                                   # pauldron
            pen.ellipse(sk["shR" if s_ > 0 else "shL"], 5.0, 3.8, fill=kc, outline=shade(kc, 0.55), width=0.35, mat="metal")
            pen.arc(sk["shR" if s_ > 0 else "shL"], 4.0, 2.6, 200, 340, shade(kc, 0.6), 0.3)
        pen.gleam([B(-4, -TORSO + 5), B(-2.5, -6)], 1.0, 95)
    elif kit == "muscle_cuirass":
        pen.poly(torso, fill=kc, outline=shade(kc, 0.55), width=0.45, mat="metal")
        if not back:
            for s_ in (-1, 1):
                pen.arc(B(s_ * 3.0, -TORSO + 9.5), 3.0, 2.0, 0, 180, shade(kc, 0.6), 0.45)   # dada
                for yy in (-10.5, -6.5):
                    pen.arc(B(s_ * 1.8, yy), 1.6, 1.0, 0, 180, shade(kc, 0.65), 0.35)        # otot perut
            pen.circle(B(0, -3.2), 0.4, fill=shade(kc, 0.55))
        pen.gleam([B(-4.5, -TORSO + 5), B(-3.0, -5)], 1.0, 110)
        _pteruges(pen, B, C(o.get("pteruges_color", (120, 84, 46))))
    elif kit == "segmentata":        # lorica segmentata: lempeng baja melintang + pelindung bahu berlapis
        pen.poly(torso, fill=shade(kc, 0.8), outline=rim, width=0.4, mat="metal")
        n = 7
        for i in range(n):
            y0 = -TORSO + 9 + i * (TORSO - 6) / n
            pen.poly([B(-7.0, y0), B(7.0, y0), B(7.0, y0 + 2.6), B(-7.0, y0 + 2.6)], fill=shade(kc, 1.0 - 0.03 * (i % 2)),
                     outline=shade(kc, 0.5), width=0.3, mat="metal")
        for s_ in (-1, 1):
            shp = sk["shR" if s_ > 0 else "shL"]
            for j in range(3):
                pen.ellipse((shp[0], shp[1] + j * 2.2), 4.6 - j * 0.4, 2.0, fill=kc, outline=shade(kc, 0.5), width=0.3, mat="metal")
        pen.line([B(-0.4, -TORSO + 3), B(-0.4, -TORSO + 9)], (200, 170, 90, 255), 0.5, caps=False)
        pen.gleam([B(-4.5, -TORSO + 10), B(-3.5, -2)], 0.9, 90)
    elif kit in ("scale", "lamellar"):   # zirah sisik (Asyur, Persia) / lamelar (Mongol, Tiongkok)
        pen.poly(torso, fill=shade(kc, 0.85), outline=rim, width=0.4, mat="metal" if kit == "scale" else "leather")
        yy, j = -TORSO + 3.0, 0
        while yy < 3.0:
            xx = -6.6 + (0.8 if j % 2 else 0)
            while xx <= 6.6:
                if kit == "scale":
                    pen.chord(B(xx - 0.85, yy - 0.2), B(xx + 0.85, yy + 1.9), 0, 180, fill=shade(kc, 1.05 - 0.1 * (j % 2)),
                              mat="metal")
                else:
                    pen.poly([B(xx - 0.65, yy), B(xx + 0.65, yy), B(xx + 0.65, yy + 1.6), B(xx - 0.65, yy + 1.6)],
                             fill=shade(kc, 1.0 - 0.08 * (j % 2)), outline=shade(kc, 0.55), width=0.15, mat="leather")
                xx += 1.6
            yy += 1.6
            j += 1
        pen.line([B(-6.6, -1.2), B(6.6, -1.2)], C(o.get("belt_color", (70, 48, 28))), 1.1, caps=False, mat="leather")
    elif kit == "linothorax":
        pen.poly(torso, fill=kc, outline=shade(kc, 0.6), width=0.4, mat="cotton")
        for s_ in (-1, 1):                                                                   # penutup bahu
            pen.poly([B(s_ * 1.6, -TORSO + 1.2), B(s_ * 7.4, -TORSO + 1.2), B(s_ * 7.2, -TORSO + 7), B(s_ * 1.8, -TORSO + 7)],
                     fill=shade(kc, 0.95), outline=shade(kc, 0.6), width=0.3, mat="cotton")
        band_c = C(o.get("band_color", (150, 40, 34)))
        pen.line([B(-7, -TORSO + 13), B(7, -TORSO + 13)], band_c, 0.8, caps=False)
        pen.line([B(-7, -1.8), B(7, -1.8)], band_c, 0.8, caps=False)
        _pteruges(pen, B, shade(kc, 0.92))
    pen.fx.flush(0.4)


def _pteruges(pen, B, col):
    for i in range(8):
        x0 = -6.8 + i * 1.72
        pen.poly([B(x0, 3.2), B(x0 + 1.55, 3.2), B(x0 + 1.5, 10.5), B(x0 + 0.05, 10.5)], fill=col,
                 outline=shade(col, 0.6), width=0.22, mat="leather")


def draw_leg_kit(pen, h0, knee, foot, o):
    """Pelindung kaki per zaman: greaves (perunggu Yunani), plate (baja), mail (rantai)."""
    lk = o.get("legs_kit")
    if not lk:
        return
    if lk == "greaves":
        c = C(o.get("greaves_color", (178, 128, 58)))
        band(pen, knee, foot, 0.02, 0.86, LEG_W + 0.6, c, mat="metal")
        pen.gleam([_at(knee, foot, 0.1), _at(knee, foot, 0.75)], 0.5, 90)
    elif lk == "plate":
        c = C(o.get("kit_color", (176, 182, 192)))
        band(pen, h0, knee, 0.15, 0.95, LEG_W + 0.5, c, mat="metal")
        band(pen, knee, foot, 0.05, 0.9, LEG_W + 0.5, c, mat="metal")
        pen.circle(knee, 2.6, fill=shade(c, 1.1), outline=shade(c, 0.55), width=0.3, mat="metal")
    elif lk == "mail":
        c = C(o.get("kit_color", (128, 132, 140)))
        band(pen, h0, knee, 0.0, 1.0, LEG_W + 0.3, c, mat="metal")
        band(pen, knee, foot, 0.0, 0.88, LEG_W + 0.3, c, mat="metal")


def draw_arm_kit(pen, sh, el, hd, o):
    ak = o.get("arms_kit")
    if ak == "plate":
        c = C(o.get("kit_color", (176, 182, 192)))
        band(pen, el, hd, 0.12, 0.78, ARM_W + 0.5, c, mat="metal")
        pen.circle(el, 2.2, fill=shade(c, 1.1), outline=shade(c, 0.55), width=0.3, mat="metal")
    elif ak == "mail":
        c = C(o.get("kit_color", (128, 132, 140)))
        band(pen, sh, el, 0.0, 1.0, ARM_W + 0.2, c, mat="metal")
        band(pen, el, hd, 0.0, 0.8, ARM_W + 0.2, c, mat="metal")


JARI = dict(  # (sudut derajat 0=depan, +=turun; panjang; tekuk) utk ibu jari lalu 4 jari
    meja=((58, 1.7, -34), (24, 2.0, 10), (12, 2.6, 8), (1, 2.7, 10), (-10, 2.2, 16)),
    pangku=((2, 1.5, 30), (72, 1.9, 20), (56, 2.4, 20), (40, 2.4, 18), (24, 2.0, 16)),
    gelas=((-62, 2.0, 40), (34, 2.1, -26), (15, 2.7, -12), (-5, 2.8, 4), (-25, 2.4, 20)),
    buka=((-112, 2.0, 20), (24, 2.2, -10), (-4, 2.8, -6), (-32, 2.9, -2), (-60, 2.5, 2)),
    gantung=((48, 1.5, 40), (118, 1.8, 14), (101, 2.3, 10), (84, 2.3, 8), (67, 1.9, 6)),
    genggam=((-66, .6, 0), (40, .5, 0), (18, .5, 0), (-6, .5, 0), (-28, .5, 0)),
    jabat=((-50, 2.0, 34), (40, 1.8, 50), (18, 2.2, 46), (-4, 2.2, 42), (-26, 1.8, 40)))


def draw_fingers(pen, hd, spec, f, ink, rim):
    """Ibu jari + 4 jari dua ruas yang menyatu dengan telapak; f=+1 menghadap kanan."""
    segs = []
    for k in (4, 3, 2, 1, 0):
        a, ln, cv = spec[k]; a, cv = math.radians(a), math.radians(cv); r0 = HAND_R * 0.58
        p0 = (hd[0] + f * math.cos(a) * r0, hd[1] + math.sin(a) * r0)
        p1 = (p0[0] + f * math.cos(a) * ln * 0.75, p0[1] + math.sin(a) * ln * 0.75)
        p2 = (p1[0] + f * math.cos(a + cv) * ln * 0.55, p1[1] + math.sin(a + cv) * ln * 0.55)
        segs.append(([p0, p1, p2], 2.15 if k == 0 else 1.95))
    for grow, col in ((0.5, rim), (0.0, ink)):               # garis tepi dulu, lalu isi: siluet satu tangan
        for pts, w in segs:
            w2 = w + grow; pen.line(pts, col, w2)
            for q in pts: pen.circle(q, w2 / 2, fill=col)
        if grow == 0: pen.circle(hd, HAND_R - 0.25, ink)
    g = shade(ink, 3.0)[:3] + (120,)
    for (a, wa), (b, wb) in zip(segs[:3], segs[1:4]):         # celah antarjari yang halus
        m = lambda q, r: ((q[0] + r[0]) / 2, (q[1] + r[1]) / 2); pen.line([m(a[1], b[1]), m(a[2], b[2])], g, 0.22)


def draw_grip(pen, h, f, ink, rim):
    """Jari yang melingkari benda di tangan: ujung jari di tepi jauh, ibu jari di tepi dekat."""
    for grow, col in ((0.45, rim), (0.0, ink)):
        for q in range(4):
            y = h[1] - 2.9 + q * 1.32; pen.line([(h[0] + f * 2.25, y), (h[0] + f * 0.95, y + 0.1)], col, 1.25 + grow)
            for x in (2.25, 0.95): pen.circle((h[0] + f * x, y + (0.1 if x < 1 else 0)), (1.25 + grow) / 2, fill=col)
        t = [(h[0] - f * 2.3, h[1] + 1.5), (h[0] - f * 1.7, h[1] - 0.4), (h[0] - f * 0.55, h[1] - 1.5)]; pen.line(t, col, 1.7 + grow)
        for x in t: pen.circle(x, (1.7 + grow) / 2, fill=col)


def draw_arm(pen, sk, arm, pose, o, rim):
    body = o.get("body", "suit")
    sleeve = C(o.get("sleeve", o.get("color", (17, 17, 20))))
    sm = body_mat(o)
    if body == "vest":
        sleeve, sm = C(o.get("shirt_color", "white")), "cotton"
    if body == "armor":
        sleeve = shade(C(o.get("color", (70, 70, 80))), 1.0)
    w = ARM_W + (1.4 if body in ("robe", "monk_robe", "cloak_coat") else 0)
    sh, el, hd = sk[arm]
    if o.get("short_sleeve"):          # kaus lengan pendek: lengan bawah = kulit hitam khas
        limb(pen, sk[arm], (12, 12, 15, 255), rim, w * 0.74, mat="skin")
        q_ = _at(sh, el, 0.62)
        limb(pen, [sh, _at(sh, el, 0.31), q_], sleeve, rim, w * 1.10, mat=sm)
        if "gold_watch" in o.get("accessories", []) and arm == "armL":
            band(pen, el, hd, 0.70, 0.80, w * 0.95, _acc(o, True), mat=_acc_mat(o))
        pen.circle(hd, HAND_R, C((12, 12, 15)), outline=rim, width=0.35, mat="skin")
        return
    limb(pen, sk[arm], sleeve, rim, w, mat=sm)
    u1, u2 = _unit(sh, el), _unit(el, hd)
    p1 = (-u1[1], u1[0])
    p2 = (-u2[1], u2[0])
    inner = (u2[0] - u1[0], u2[1] - u1[1])
    ln = math.hypot(*inner)
    if ln > 0.2:      # siku ditekuk: lipatan menumpuk di sisi dalam
        nb = (inner[0] / ln, inner[1] / ln)
        a = int(90 + 90 * min(1.0, ln))
        pen.fold([_add(_add(el, nb, w * 0.45), u1, -1.6), _add(el, nb, 0.2)], 0.55, a)
        pen.fold([_add(_add(el, nb, w * 0.45), u2, 1.2), _add(_add(el, nb, -0.1), u2, 0.4)], 0.5, int(a * 0.85))
        pen.gleam([_add(_add(el, nb, -w * 0.3), u1, -0.8), _add(_add(el, nb, -w * 0.3), u2, 0.8)], 0.45, 45)
    else:             # lengan lurus: lipatan lembut melintang
        pen.fold([_add(el, p1, -w * 0.4), _add(_add(el, p1, w * 0.3), u1, 0.5)], 0.45, 70)
    pen.fold([_add(_add(sh, u1, 1.3), p1, w * 0.45), _add(_add(sh, u1, 1.8), p1, -w * 0.45)], 0.35, 60)  # jahitan bahu
    fa = _at(el, hd, 0.42)
    pen.fold([_add(fa, p2, w * 0.45), _add(_add(fa, p2, -0.2), u2, 0.6)], 0.45, 75)
    if o.get("trim") == "gold" and body not in ("robe", "monk_robe", "dress"):
        band(pen, el, hd, 0.56, 0.65, w + 0.5, GOLD, mat="gold")
    tailored = body in ("long_coat", "suit", "uniform") and o.get("shirt", "white")
    if tailored:          # manset kemeja mengintip di pergelangan
        band(pen, el, hd, 0.65, 0.73, w * 0.9, C(o.get("shirt", "white")), mat="cotton")
    if "armband" in o.get("accessories", []) and arm == "armL":
        band(pen, sh, el, 0.45, 0.62, w + 0.4, C("red"), mat="cotton")
    if "gold_watch" in o.get("accessories", []) and arm == "armL":
        band(pen, el, hd, 0.73, 0.81, w * 0.8, _acc(o, True), mat=_acc_mat(o))
    if o.get("pattern") == "pinstripe" and body in ("suit", "vest"):
        pc = C(o.get("pattern_color", (200, 160, 80)))[:3] + (int(o.get("pattern_alpha", 70)),)
        for off in (-1.1, 0.3, 1.5):
            pen.line([_add(_add(sh, u1, 1.0), p1, off), _add(el, p1, off), _add(_at(el, hd, 0.64), p2, off * 0.9)], pc, 0.16,
                     caps=False)
    if "cufflinks" in o.get("accessories", []) and tailored:
        pen.circle(_add(_at(el, hd, 0.70), p2, w * 0.3), 0.42, fill=_acc(o, True), mat=_acc_mat(o))
    draw_arm_kit(pen, sh, el, hd, o)
    pen.fx.flush(0.4)
    glove = C(o.get("gloves", (12, 12, 15)))
    pen.circle(hd, HAND_R, glove, outline=rim, width=0.35, mat="leather" if o.get("gloves") else "skin")
    fg = getattr(pose, "fingers_L" if arm == "armL" else "fingers_R", None)
    if fg:
        pen.fx.flush(0.3)
        draw_fingers(pen, hd, fg, pose.facing, glove, rim)
    if o.get("gloves"):
        pen.gleam([_add(_add(hd, p2, -HAND_R * 0.5), u2, -HAND_R * 0.3), _add(_add(hd, p2, -HAND_R * 0.1), u2, -HAND_R * 0.7)],
                  0.35, 60)
    if "signet_ring" in o.get("accessories", []) and arm == "armR":     # cincin segel emas (ciri khas)
        rc = _add(_add(hd, u2, HAND_R * 0.45), p2, HAND_R * 0.35)
        pen.circle(rc, 0.95, fill=_acc(o), outline=shade(_acc(o), 0.55), width=0.18, mat=_acc_mat(o))
        pen.circle(rc, 0.48, fill=(20, 16, 10, 255))
        pen.circle(_add(rc, (-0.25, -0.3)), 0.2, fill=(255, 236, 180, 220))
        pen.fx.flush(0.3)


CLOSED_HELMS = ("knight_helmet", "great_helm", "armet")
KIT_EXTRA = ("segmentata", "scale", "lamellar")


def _face_dx(pose):
    """Pergeseran garis tengah wajah menurut sudut pandang (selaras dengan posisi mata)."""
    return pose.facing * (2.4 if pose.view == "three_quarter" else 4.2 if pose.view == "side" else 0.0)


def draw_headwear(pen, hc, o, pose, rim, phase):
    """phase 'back' = sebelum kepala, 'front' = setelah kepala & mata."""
    hw = o.get("headwear") or {}
    t = hw.get("type")
    if not t:
        return
    if o.get("hair"):
        hw = dict(hw, _hair=True)
    col = C(hw.get("color", (24, 24, 28)))
    x, y = hc
    R = HEAD_R
    f = pose.facing
    edge = shade(rim, 1.6) if sum(col[:3]) < 200 else shade(col, 0.7)   # tepi agar topi gelap tak menyatu dgn kepala
    if phase == "back":
        _hw_back(pen, t, hw, col, x, y, R, rim)
        pen.fx.flush(0.4)
        return
    _hw_front(pen, t, hw, col, x, y, R, f, rim, edge, pose)
    pen.fx.flush(0.4)


def _tempel_rw(pen, hw, x, y, R, lapis, d_):
    import rambut_wanita as RW
    h_ = RW.px(hw.get("style", "gelombang"), tuple(C(hw.get("color", (90, 60, 46)))[:3]), lapis, d_, max(4, int(round(R * pen.s))))
    im_ = Image.fromarray((np.dstack([h_[..., :3] / np.maximum(h_[..., 3:], 1e-3), h_[..., 3]]).clip(0, 1) * 255).astype(np.uint8))
    px_, py_ = pen.P((x, y)); X0, Y0 = int(px_ - im_.width / 2), int(py_ - im_.height / 2)
    cx_, cy_ = max(0, -X0), max(0, -Y0); im_ = im_.crop((cx_, cy_, im_.width, im_.height))
    pen.img.alpha_composite(im_, (max(0, X0), max(0, Y0)))


def _hw_back(pen, t, hw, col, x, y, R, rim):
    if True:
        if t in ("hood", "hoodie_hood"):
            pts = [(x - R - 3.2, y + R + 3)]
            for i in range(21):   # lengkung tudung membulat, sedikit meruncing di puncak
                a = math.pi + math.pi * i / 20
                peak = 1.6 * math.exp(-((i - 10) / 3.5) ** 2)
                pts.append((x + math.cos(a) * (R + 3.0), y - 0.5 + math.sin(a) * (R + 3.6 + peak)))
            pts.append((x + R + 3.2, y + R + 3))
            pen.poly(pts, fill=col, outline=GOLD if hw.get("trim") else shade(rim, 1.3), width=0.5, mat="wool")
        elif t == "hijab":
            pen.circle((x, y + 0.5), R + 2.6, fill=col, outline=rim, width=0.4, mat="cotton")
        elif t == "hair_long":
            pen.circle((x, y - 0.5), R + 1.6, fill=col, mat="satin")
        elif t == "hair_bun":
            pen.circle((x, y - R - 1.5), 4.2, fill=col, mat="satin")
        elif t == "nemes":          # kain firaun bergaris emas-biru jatuh ke bahu
            pts = [(x - R - 5, y + R + 7), (x - R - 1.5, y - R + 4), (x + R + 1.5, y - R + 4), (x + R + 5, y + R + 7)]
            pen.poly(pts, fill=GOLD, outline=shade(GOLD, 0.6), width=0.4, mat="gold")
            for i in range(7):
                yy = y - R + 6 + i * 4
                pen.line([(x - R - 2.5 - i * 0.45, yy), (x + R + 2.5 + i * 0.45, yy)], (30, 60, 140, 255), 1.1, caps=False)
        elif t == "hair_wavy":       # volume rambut di sekeliling kepala
            pen.circle((x, y - 0.6), R + 2.3, fill=col, mat="satin")
        elif t in ("great_helm", "nasal_helm") or hw.get("coif"):   # tudung rantai (coif) di bawah helm
            mc = C(hw.get("coif_color", (120, 124, 132)))
            pen.circle((x, y + 1.2), R + 2.6, fill=mc, outline=shade(mc, 0.6), width=0.35, mat="metal")
            for i in range(6):
                pen.arc((x, y + 1.2), R + 2.0 - i * 0.05, R + 2.0, 20 + i * 25, 30 + i * 25, shade(mc, 0.7), 0.3)
        elif t == "samurai_kabuto":  # pelindung leher (shikoro) melebar
            pen.poly([(x - R - 7, y + 4), (x - R - 1, y - 4), (x + R + 1, y - 4), (x + R + 7, y + 4), (x + R + 5, y + 7),
                      (x - R - 5, y + 7)], fill=col, outline=GOLD, width=0.4, mat="leather")
            for k in (0, 2.6):
                pen.line([(x - R - 5 + k * 0.5, y + 1.5 + k), (x + R + 5 - k * 0.5, y + 1.5 + k)], shade(col, 1.4), 0.4)
        elif t == "astronaut_helmet":
            pen.circle((x, y), R + 5.2, fill=(235, 236, 240, 255), outline=(160, 160, 170, 255), width=0.6, mat="plastic")
        elif t == "pigtails":
            for s_ in (-1, 1):
                pen.circle((x + s_ * (R + 2.5), y + 2), 3.6, fill=col, mat="satin")
                pen.circle((x + s_ * (R + 0.8), y - 2), 1.4, fill=C(hw.get("ribbon", "red")))
        elif t == "blangkon":       # mondolan (tonjolan) di belakang
            pen.circle((x, y - R + 4), 4.0, fill=col, mat="cotton")
        elif t == "fire_helmet":
            pen.poly([(x - R - 4, y - 1), (x + R + 4, y - 1), (x + R + 7, y + 3), (x - R - 7, y + 3)], fill=col, mat="plastic")


def _hw_front(pen, t, hw, col, x, y, R, f, rim, edge, pose):
    if t == "fedora":
        top = y - R + 4.6            # duduk lebih dalam di kepala (bukan bertengger)
        crown = [(x - 8.9, top - 0.6), (x - 8.4, top - 5.5), (x - 7.4, top - 8.9), (x - 4.6, top - 10.2), (x - 1.6, top - 9.4),
                 (x, top - 8.4), (x + 1.6, top - 9.4), (x + 4.6, top - 10.2), (x + 7.4, top - 8.9), (x + 8.4, top - 5.5),
                 (x + 8.9, top - 0.6)]
        pen.poly(crown, fill=col, outline=edge, width=0.3, mat="felt")
        pen.fold([(x, top - 8.3), (x + 0.4, top - 4.6)], 0.7, 130)                    # lekuk tengah (teardrop)
        for s_ in (-1, 1):
            pen.fold([(x + s_ * 6.2, top - 8.2), (x + s_ * 5.2, top - 5.0)], 0.5, 80)  # cubitan depan
        pen.line([(x - 8.8, top - 2.1), (x + 8.8, top - 2.1)], C(hw.get("band", (14, 14, 14))), 1.6, caps=False, mat="satin")
        if hw.get("band_trim"):
            pen.line([(x - 8.75, top - 3.0), (x + 8.75, top - 3.0)], C(hw["band_trim"]), 0.22, caps=False, mat="gold")
        brim = [(x - 16.5, top + 0.3), (x - 12.5, top - 1.0), (x - 8.8, top - 1.4), (x + 8.8, top - 1.4), (x + 12.5, top - 1.0),
                (x + 16.5, top + 0.3), (x + 15.6, top + 1.3), (x + 9.5, top + 2.3), (x, top + 2.8), (x - 9.5, top + 2.3),
                (x - 15.6, top + 1.3)]
        pen.poly(brim, fill=col, outline=edge, width=0.25, mat="felt")
        pen.fold([(x - 9.5, top + 2.0), (x, top + 2.5), (x + 9.5, top + 2.0)], 0.7, 110)  # bayangan bawah brim
        pen.gleam([(x - 15.2, top + 0.2), (x - 10.0, top - 0.9)], 0.45, 65)              # kilau tepi brim
        pen.gleam([(x - 7.0, top - 8.0), (x - 4.6, top - 9.6)], 0.5, 55)
    elif t == "top_hat":
        top = y - R + 2
        pen.poly([(x - 7, top), (x - 7.4, top - 14), (x + 7.4, top - 14), (x + 7, top)], fill=col, outline=edge, width=0.3, mat="satin")
        pen.line([(x - 12, top), (x + 12, top)], col, 1.8, mat="felt")
        pen.line([(x - 7, top - 3), (x + 7, top - 3)], GOLD, 1.2, caps=False, mat="gold")
    elif t == "crown":
        draw_crown(pen, (x, y - R - 0.8), 7.2, GOLD)
    elif t == "hard_hat":
        pen.chord((x - R - 1, y - R - 2), (x + R + 1, y + 2), 180, 360, fill=col, mat="plastic")
        pen.line([(x - R - 3, y - 4.5), (x + R + 3, y - 4.5)], col, 1.6, mat="plastic")
        pen.line([(x, y - R - 1.5), (x, y - 5)], shade(col, 0.8), 1.2)
    elif t == "grad_cap":
        pen.poly([(x - 14, y - R + 1), (x, y - R - 5), (x + 14, y - R + 1), (x, y - R + 6)], fill=col, outline=edge, width=0.25, mat="felt")
        pen.line([(x + 6, y - R + 0.5), (x + 9, y - R + 8)], GOLD, 0.6)
    elif t == "conical":
        pen.poly([(x - R - 8, y - 4), (x, y - R - 12), (x + R + 8, y - 4)], fill=C(hw.get("color", (200, 168, 100))),
                 outline=(140, 110, 60, 255), width=0.4, mat="canvas")
        for k in (-0.6, -0.3, 0.3, 0.6):
            pen.fold([(x, y - R - 11), (x + k * (R + 8), y - 4.5)], 0.35, 90)
    elif t == "peci":
        pen.poly([(x - 9.5, y - R + 4.5), (x - 9, y - R - 2.5), (x + 9, y - R - 2.5), (x + 9.5, y - R + 4.5)], fill=col,
                 outline=edge, width=0.45, mat="felt")
        pen.gleam([(x - 8.5, y - R - 1.8), (x + 8.5, y - R - 1.8)], 0.4, 60)
    elif t == "taqiyah":
        pen.chord((x - 10.5, y - R - 1), (x + 10.5, y - R + 9), 180, 360, fill=col, mat="cotton")
    elif t == "turban":
        pen.chord((x - R - 1.4, y - R - 2.5), (x + R + 1.4, y - 1.5), 180, 360, fill=col, outline=shade(col, 0.7), width=0.3,
                  mat="cotton")       # dasar sorban menutup ubun-ubun (tidak melayang)
        for k in (-0.55, -0.1, 0.35):
            pen.fold([(x - R, y - 4 + k * 6), (x, y - R - 1.5 + k * 3), (x + R, y - 6 + k * 6)], 0.5, 80)
        for i in range(2):
            pen.ellipse((x, y - R - 1.5 - i * 2.2), R - 2 - i * 2.4, 2.6, fill=shade(col, 1 - i * 0.06), outline=shade(col, 0.7), width=0.25, mat="cotton")
        if hw.get("jewel"):     # turban sultan: permata + bulu
            pen.circle((x, y - R + 0.5), 1.6, fill=C(hw.get("jewel_color", "red")), outline=GOLD, width=0.5)
            pen.poly([(x - 0.8, y - R - 0.5), (x + 2.5 * f, y - R - 9), (x + 0.8, y - R - 0.5)], fill=WHITE, mat="satin")
    elif t == "beret":
        pen.ellipse((x - 1.5 * f, y - R + 1), R - 0.5, 3.6, fill=col, outline=edge, width=0.45, mat="felt")
        pen.circle((x + 5, y - R + 1.5), 1.0, fill=GOLD)
    elif t == "helmet_mil":
        pen.chord((x - R - 1.5, y - R - 1.8), (x + R + 1.5, y + 4), 180, 360, fill=col, outline=edge, width=0.45, mat="twill")
        pen.line([(x - R - 2, y - 2), (x + R + 2, y - 2)], shade(col, 0.8), 1.2)
    elif t == "knight_helmet":
        pen.chord((x - R - 0.8, y - R - 1.2), (x + R + 0.8, y + R + 1), 180, 360, fill=col, mat="metal")
        pen.poly([(x - R - 0.8, y + 3.5), (x + R + 0.8, y + 3.5), (x + R - 1, y + R - 1), (x - R + 1, y + R - 1)], fill=col, mat="metal")
        pen.line([(x, y - R - 1), (x, y - R - 6)], C("red"), 1.6)
    elif t == "great_helm":          # helm silinder tertutup, atas rata (Eropa ±1220–1350)
        ox = _face_dx(pose)
        pen.poly([(x - R - 1.2, y - R + 1), (x - R + 1, y - R - 1.8), (x + R - 1, y - R - 1.8), (x + R + 1.2, y - R + 1),
                  (x + R + 1.0, y + R + 0.6), (x - R - 1.0, y + R + 0.6)], fill=col, outline=edge, width=0.45, mat="metal")
        pen.poly([(x - R - 1.0, y - 2.6), (x + R + 1.0, y - 2.6), (x + R + 1.0, y + 2.4), (x - R - 1.0, y + 2.4)],
                 fill=(10, 10, 12, 255))                                    # celah pandang (mata tampil di sini)
        brass = C(hw.get("trim_color", (196, 160, 80)))
        pen.line([(x + ox, y + 2.4), (x + ox, y + R + 0.4)], brass, 1.4, caps=False, mat="gold")
        pen.line([(x - R - 0.8, y - 3.1), (x + R + 0.8, y - 3.1)], brass, 1.0, caps=False, mat="gold")
        for i in range(5):                                                  # lubang napas
            pen.circle((x + ox + f * (3.5 + (i % 2) * 1.6), y + 5 + i * 1.5), 0.35, fill=(12, 12, 14, 255))
        pen.gleam([(x - R + 1.5, y - R + 1), (x - R + 1.2, y + R - 2)], 0.9, 70)
    elif t == "armet":               # helm zirah lempeng tertutup berbentuk kepala (±1420–1500), visor & bulu
        pen.circle((x, y - 0.4), R + 1.3, fill=col, outline=edge, width=0.45, mat="metal")
        pen.chord((x - R - 1.3, y - 3.4), (x + R + 1.3, y + R + 0.9), 0, 180, fill=shade(col, 0.92), mat="metal")
        pen.poly([(x - R - 1.0, y - 2.4), (x + R + 1.0, y - 2.4), (x + R + 0.6, y + 1.8), (x - R - 0.6, y + 1.8)],
                 fill=(10, 10, 12, 255))
        pen.line([(x - R - 1.2, y - 2.8), (x + R + 1.2, y - 2.8)], shade(col, 1.35), 0.6, caps=False)
        pen.line([(x + _face_dx(pose), y - R - 1.2), (x + _face_dx(pose), y - 2.8)], shade(col, 1.3), 0.7)   # lunas
        plume = C(hw.get("crest", (150, 24, 30)))
        pen.poly([(x - f * 1, y - R - 0.5), (x - f * 6, y - R - 7), (x - f * 14, y - R - 4), (x - f * 17, y - R + 3),
                  (x - f * 9, y - R + 0.5)], fill=plume, mat="satin")
        pen.gleam([(x - R + 2, y - R + 3), (x - R + 1.5, y + 4)], 0.9, 70)
    elif t == "nasal_helm":          # helm kerucut dengan pelindung hidung (Norman, ±1050–1200)
        ox = _face_dx(pose)
        pen.poly([(x - R - 0.9, y - 2.4), (x - R + 1.5, y - R - 1), (x + ox * 0.4, y - R - 6.5), (x + R - 1.5, y - R - 1),
                  (x + R + 0.9, y - 2.4)], fill=col, outline=edge, width=0.45, mat="metal")
        pen.line([(x - R - 0.9, y - 3.0), (x + R + 0.9, y - 3.0)], shade(col, 0.8), 1.4, caps=False, mat="metal")
        pen.poly([(x + ox - 0.9, y - 3.6), (x + ox + 0.9, y - 3.6), (x + ox + 0.7, y + 3.2), (x + ox - 0.7, y + 3.2)],
                 fill=col, mat="metal")
        pen.gleam([(x - 4, y - R - 1), (x - 1, y - R - 4.5)], 0.8, 70)
    elif t == "kettle_hat":          # topi baja bertepi lebar (infanteri/pemanah abad pertengahan akhir)
        pen.chord((x - R + 0.5, y - R - 3.2), (x + R - 0.5, y - 1.5), 180, 360, fill=col, outline=edge, width=0.4, mat="metal")
        pen.ellipse((x, y - 5.4), R + 5.5, 2.0, fill=col, outline=edge, width=0.4, mat="metal")
        pen.gleam([(x - 6, y - R - 1), (x - 2, y - R - 2.5)], 0.7, 60)
    elif t in ("corinthian", "attic_helmet"):   # helm perunggu Yunani kuno
        ox = _face_dx(pose)
        closed = t == "corinthian"
        pen.chord((x - R - 1.1, y - R - 1.8), (x + R + 1.1, y - 0.2), 180, 360, fill=col, outline=edge, width=0.45,
                  mat="metal")
        pen.line([(x - R - 0.6, y - 3.4), (x + R + 0.6, y - 3.4)], shade(col, 0.75), 0.7, caps=False)   # alis helm
        if closed:                   # pipi tertutup mengikuti bulatan kepala; bukaan berbentuk T di depan wajah
            for s_ in (-1, 1):
                ex = x + ox + s_ * 2.4
                rr = R + 1.0
                arc = [(x + s_ * math.cos(math.radians(a)) * rr, y + math.sin(math.radians(a)) * rr)
                       for a in range(-12, 70, 8)]                   # dari pelipis turun ke rahang (melengkung)
                pen.poly(arc + [(ex + s_ * 1.2, y + R - 0.2), (ex, y + R - 2.5), (ex, y + 2.2),
                                (x + ox + s_ * 7.4, y + 1.6), (x + ox + s_ * 7.8, y - 3.0)],
                         fill=col, outline=edge, width=0.35, mat="metal")
                pen.gleam([(x + s_ * (R - 1.5), y - 1), (x + s_ * (R - 3.5), y + R - 4)], 0.7, 70)
            pen.poly([(x + ox - 0.8, y - 3.4), (x + ox + 0.8, y - 3.4), (x + ox + 0.6, y + 1.6), (x + ox - 0.6, y + 1.6)],
                     fill=col, mat="metal")                                     # pelindung hidung
        else:                        # Attic: wajah terbuka, pelindung pipi pendek di samping
            for s_ in (-1, 1):
                pen.poly([(x + s_ * (R + 1.0), y - 3.0), (x + s_ * (R + 0.6), y + 6.5), (x + s_ * (R - 3.2), y + 7.5),
                          (x + s_ * (R - 2.6), y - 3.0)], fill=col, outline=edge, width=0.35, mat="metal")
        pen.gleam([(x - R + 1.5, y - R + 2.5), (x - 4, y - R - 0.8)], 0.9, 80)
        crest = hw.get("crest")
        if crest:                    # jambul bulu kuda di atas penyangga
            cc = C(crest)
            if pose.view == "front":
                pen.ellipse((x, y - R - 6.5), 2.4, 6.0, fill=cc, mat="wool")
            else:
                pts = [(x + f * 6, y - R - 1.2)]
                for i in range(13):
                    a = math.pi * i / 12
                    pts.append((x + f * 6 - f * (9 + 9 * (1 - math.cos(a))) * 0.95, y - R - 1.2 - math.sin(a) * 8.5
                                + (i / 12) ** 2 * 3))
                pts += [(x - f * 15, y - R + 6), (x - f * 13, y - R + 7)]
                pen.poly(pts, fill=cc, mat="wool")
            pen.line([(x, y - R - 1.6), (x, y - R - 0.4)], shade(col, 0.7), 1.2, caps=False)
    elif t == "alopekis":            # topi kulit rubah Thrakia (peltast)
        pen.chord((x - R, y - R - 2.6), (x + R, y - 1.0), 180, 360, fill=col, outline=edge, width=0.4, mat="wool")
        pen.poly([(x - f * 1, y - R - 2), (x - f * 6, y - R - 6), (x - f * 4, y - R - 1)], fill=col, mat="wool")
        for s_ in (-1, 1):
            pen.poly([(x + s_ * (R - 0.5), y - 3), (x + s_ * (R + 0.8), y + 7), (x + s_ * (R - 2.4), y + 6.5)],
                     fill=shade(col, 0.9), mat="wool")
    elif t == "galea":               # helm legiuner Romawi (Imperial Gallic): pelindung pipi, tengkuk, alis
        ox = _face_dx(pose)
        pen.chord((x - R - 1.0, y - R - 1.6), (x + R + 1.0, y - 0.6), 180, 360, fill=col, outline=edge, width=0.45, mat="metal")
        pen.line([(x - R - 0.4, y - 4.0), (x + R + 0.4, y - 4.0)], shade(col, 1.3), 1.0, caps=False, mat="metal")   # pelindung alis
        pen.poly([(x - f * (R - 1), y - 2.5), (x - f * (R + 5.5), y + 1.5), (x - f * (R + 5), y + 3.4), (x - f * (R - 2), y + 1.0)],
                 fill=col, outline=edge, width=0.35, mat="metal")                                             # pelindung tengkuk
        for s_ in (-1, 1):                                                                                     # pipi berengsel
            pen.poly([(x + s_ * (R + 0.8), y - 3.2), (x + s_ * (R + 0.4), y + 7.5), (x + s_ * (R - 3.4), y + 9.0),
                      (x + s_ * (R - 3.6), y - 3.2)], fill=col, outline=edge, width=0.35, mat="metal")
        pen.gleam([(x - R + 2, y - R + 2.5), (x - 4, y - R - 0.6)], 0.9, 80)
        crest = hw.get("crest")
        if crest:                    # transverse = melintang (perwira/centurion), selain itu memanjang
            cc = C(crest)
            if hw.get("transverse") and pose.view != "front":
                pen.ellipse((x + ox * 0.3, y - R - 4.5), 2.2, 4.8, fill=cc, mat="wool")
            elif hw.get("transverse"):
                pen.ellipse((x, y - R - 3.2), R * 0.95, 3.0, fill=cc, mat="wool")
            else:
                pen.ellipse((x, y - R - 3.2), 2.0, 3.4, fill=cc, mat="wool")
            pen.line([(x, y - R - 1.6), (x, y - R - 0.6)], shade(col, 0.7), 1.0, caps=False)
    elif t == "persian_fillet":      # pita kepala melilit (pengawal pada relief bata glasir Susa) + rambut tebal
        pen.chord((x - R - 0.4, y - R - 0.8), (x + R + 0.4, y + 2.0), 180, 360, fill=C(hw.get("hair", (20, 16, 14))), mat="satin")
        pen.line([(x - R - 0.3, y - 5.2), (x + R + 0.3, y - 5.2)], col, 1.6, caps=False, mat="cotton")
        pen.line([(x - R - 0.3, y - 5.8), (x + R + 0.3, y - 4.6)], shade(col, 0.75), 0.4, caps=False)
    elif t == "egypt_headcloth":     # kain penutup kepala polos prajurit Mesir (bukan nemes bergaris firaun)
        pen.poly([(x - R - 1.5, y + 6), (x - R - 0.8, y - R + 1), (x, y - R - 1.4), (x + R + 0.8, y - R + 1), (x + R + 1.5, y + 6),
                  (x + R - 0.5, y + 5), (x + R - 0.6, y - 3), (x - R + 0.6, y - 3), (x - R + 0.5, y + 5)], fill=col,
                 outline=edge, width=0.35, mat="cotton")
        pen.line([(x - R - 0.6, y - 3.4), (x + R + 0.6, y - 3.4)], shade(col, 0.8), 0.9, caps=False)
    elif t == "conical_helm":        # helm kerucut runcing tanpa nasal (Asyur Baru), pelindung telinga kecil
        pen.poly([(x - R - 0.8, y - 2.8), (x - R + 1.2, y - R + 0.5), (x, y - R - 10.0), (x + R - 1.2, y - R + 0.5),
                  (x + R + 0.8, y - 2.8)], fill=col, outline=edge, width=0.45, mat="metal")
        pen.line([(x - R - 0.8, y - 3.2), (x + R + 0.8, y - 3.2)], shade(col, 0.75), 1.2, caps=False, mat="metal")
        for s_ in (-1, 1):
            pen.poly([(x + s_ * (R + 0.6), y - 3.2), (x + s_ * (R + 0.2), y + 3.5), (x + s_ * (R - 2.0), y + 3.0),
                      (x + s_ * (R - 1.8), y - 3.2)], fill=col, mat="metal")
        pen.gleam([(x - 4, y - R - 1), (x - 1, y - R - 7)], 0.8, 70)
    elif t == "phrygian_helm":       # helm Phrygia/Thrakia (Makedonia): puncak melengkung ke depan, pipi
        pen.chord((x - R - 1.0, y - R - 1.4), (x + R + 1.0, y - 0.8), 180, 360, fill=col, outline=edge, width=0.45, mat="metal")
        pen.poly([(x - f * 3, y - R - 0.8), (x - f * 1, y - R - 6.5), (x + f * 5, y - R - 8.0), (x + f * 7.5, y - R - 5.5),
                  (x + f * 6, y - R - 1.0)], fill=col, outline=edge, width=0.35, mat="metal")
        for s_ in (-1, 1):
            pen.poly([(x + s_ * (R + 0.8), y - 3.0), (x + s_ * (R + 0.4), y + 7.0), (x + s_ * (R - 3.2), y + 8.0),
                      (x + s_ * (R - 3.0), y - 3.0)], fill=col, outline=edge, width=0.35, mat="metal")
        pen.gleam([(x - R + 2, y - R + 2.5), (x - 4, y - R - 0.6)], 0.9, 80)
    elif t == "spectacle_helm":      # helm Viking (tipe Gjermundbu, ±abad ke-10): topi besi bulat + pelindung mata — TANPA tanduk
        ox = _face_dx(pose)
        pen.chord((x - R - 0.9, y - R - 1.4), (x + R + 0.9, y - 1.8), 180, 360, fill=col, outline=edge, width=0.45, mat="metal")
        pen.line([(x, y - R - 1.4), (x, y - 2)], shade(col, 0.75), 0.9, caps=False)          # rusuk tengah
        pen.line([(x - R - 0.8, y - 2.4), (x + R + 0.8, y - 2.4)], shade(col, 0.75), 1.1, caps=False)
        if pose.view != "back":
            for s_ in (-1, 1):                                                                 # bingkai mata (spectacle)
                pen.arc((x + ox + s_ * 4.6, y + 0.2), 3.6, 2.8, 0, 360, col, 0.9)
            pen.line([(x + ox, y - 2.4), (x + ox, y + 3.4)], col, 1.2, caps=False, mat="metal")
        pen.gleam([(x - R + 2, y - R + 2.5), (x - 4, y - R - 0.6)], 0.8, 70)
    elif t == "mongol_helm":         # helm besi kerucut ber-pucuk + bulu, tepi, tirai leher (aventail)
        av = C(hw.get("aventail", (70, 56, 40)))
        for s_ in (-1, 1):
            pen.poly([(x + s_ * (R + 0.6), y - 3.0), (x + s_ * (R + 2.2), y + 9.0), (x + s_ * (R - 2.5), y + 9.5),
                      (x + s_ * (R - 2.0), y - 3.0)], fill=av, outline=shade(av, 0.6), width=0.3, mat="leather")
        pen.poly([(x - R - 0.6, y - 3.2), (x - R + 2, y - R - 1.5), (x, y - R - 4.5), (x + R - 2, y - R - 1.5), (x + R + 0.6, y - 3.2)],
                 fill=col, outline=edge, width=0.45, mat="metal")
        pen.ellipse((x, y - 3.4), R + 1.6, 1.4, fill=C(hw.get("brim", (90, 60, 30))), mat="leather")
        pen.line([(x, y - R - 4.5), (x, y - R - 7.5)], shade(col, 0.8), 0.6)
        if hw.get("crest"):
            pen.poly([(x, y - R - 7.0), (x - f * 4, y - R - 12), (x - f * 2, y - R - 7)], fill=C(hw["crest"]), mat="wool")
        pen.gleam([(x - 4, y - R), (x - 1.5, y - R - 3)], 0.7, 60)
    elif t == "topknot":             # sanggul rambut miring di puncak kepala + pita (prajurit Qin, Tentara Terakota)
        hc_ = C(hw.get("hair", (18, 16, 14)))
        pen.chord((x - R - 0.3, y - R - 0.6), (x + R + 0.3, y + 1.0), 180, 360, fill=hc_, mat="satin")
        pen.circle((x + 3.5, y - R - 2.6), 3.2, fill=hc_, mat="satin")
        pen.line([(x + 0.8, y - R - 2.0), (x + 6.4, y - R - 3.2)], col, 1.0, caps=False, mat="cotton")
    elif t == "hair_wavy":           # poni menyamping dari belahan + helai pembingkai wajah + jepit rose-gold
        ox = _face_dx(pose)
        part = -1 if hw.get("part", "left") == "left" else 1          # sisi belahan rambut
        hl = shade(col, 1.6)
        if pose.view == "back":
            pen.circle((x, y - 0.4), R + 2.0, fill=col, mat="satin")
            pen.gleam([(x - R * 0.5, y - R * 0.6), (x + R * 0.2, y - R * 0.9)], 1.0, 70)
            return
        crown = [(x - R - 1.8, y - 1.5)]
        for i in range(19):
            a = math.pi + math.pi * i / 18
            crown.append((x + math.cos(a) * (R + 1.9), y - 0.8 + math.sin(a) * (R + 1.9)))
        crown.append((x + R + 1.8, y - 1.5))
        # garis rambut: poni menyapu dari belahan ke sisi lain, tidak menutupi mata
        px_ = x + ox + part * 4.0
        fr = [(x + R + 1.8, y - 1.5)]
        fr += [(x - part * (R - 0.5) + ox * 0.3, y - 3.2), (x + ox - part * 4, y - 5.6), (x + ox, y - 7.4),
               (px_, y - 9.6), (x + part * (R - 1.0), y - 6.0), (x - R - 1.8, y - 1.5)][:: (1 if part < 0 else 1)]
        pen.poly(crown + fr[1:], fill=col, outline=shade(col, 0.7), width=0.3, mat="satin")
        for k in range(3):                         # helai poni
            pen.arc((px_ - part * (3 + k * 3), y - 6 - k * 0.6), 5.0 + k, 2.2, 200 if part < 0 else 270, 330 if part < 0 else 340,
                    shade(col, 0.65), 0.35)
        for s_ in (-1, 1):                         # helai pembingkai wajah di depan telinga
            pen.poly([(x + s_ * (R - 0.4) + ox * 0.2, y - 4), (x + s_ * (R + 1.6) + ox * 0.2, y - 2),
                      (x + s_ * (R + 1.2) + ox * 0.2, y + 10), (x + s_ * (R - 1.4) + ox * 0.2, y + 12.5),
                      (x + s_ * (R - 1.0) + ox * 0.2, y + 3)], fill=col, mat="satin")
        pen.gleam([(x - R * 0.55, y - R * 0.55), (x + R * 0.05, y - R - 0.6)], 1.1, 90)            # kilau rambut
        pen.line([(x - R * 0.35, y - R * 0.35), (x - R * 0.05, y - R * 0.75)], hl[:3] + (90,), 0.5)
        clip = C(hw.get("clip", (214, 158, 128)))               # jepit rose-gold (ciri khas, selalu sama)
        cx_, cy_ = x + ox + part * 7.0, y - 9.0
        pen.poly([(cx_ - 2.6, cy_ - 0.6), (cx_ + 2.6, cy_ - 1.4), (cx_ + 2.8, cy_ - 0.2), (cx_ - 2.4, cy_ + 0.6)],
                 fill=clip, outline=shade(clip, 0.6), width=0.2, mat="gold")
        pen.circle((cx_ + part * 2.4, cy_ - 0.8), 0.9, fill=(246, 238, 230, 255))              # mutiara
    elif t == "hair_short":          # rambut pria: style quiff (jambul muda) | rapi (belah samping dewasa)
        st = hw.get("style", "quiff")
        dk, hl = shade(col, 0.6), shade(col, 1.9)
        d_ = -1 if hw.get("part", "left") == "left" else 1
        ox = _face_dx(pose) * 0.5
        out = [(x - R - 0.9, y + 1.5)]
        for i in range(25):
            u = i / 24
            a = math.pi + math.pi * u
            v = u if d_ < 0 else 1 - u               # 0 = sisi belahan, 1 = sisi jambul
            if st == "quiff":
                ex = 1.0 + 4.6 * math.exp(-((v - 0.62) / 0.2) ** 2) + 1.6 * math.exp(-((v - 0.3) / 0.12) ** 2) + (0.9 if i % 4 == 2 else 0)
            else:
                ex = 1.0 + 2.2 * math.exp(-((v - 0.55) / 0.28) ** 2)
            out.append((x + math.cos(a) * (R + ex * (0.7 if i in (0, 24) else 1)), y - 0.5 + math.sin(a) * (R + ex)))
        out.append((x + R + 0.9, y + 1.5))
        if pose.view == "back":
            pen.circle((x, y - 0.4), R + 1.0, fill=col, mat="satin")
            pen.poly(out, fill=col, outline=dk, width=0.3, mat="satin")
            return
        k = R / 11.0
        if st == "quiff":
            line = [(R - 1.4, -1.0), (R - 2.6, -5.0), (6.6 * k, -6.6 * k), (4.4 * k, -5.2 * k), (2.0 * k, -7.2 * k), (-0.6 * k, -5.9 * k),
                    (-3.0 * k, -7.6 * k), (-5.4 * k, -6.4 * k), (-R + 2.4, -5.2), (-R + 1.4, -1.0)]
        else:
            line = [(R - 1.2, -0.5), (R - 2.4, -5.2), (5.6 * k, -6.9 * k), (1.0 * k, -7.7 * k), (-3.6 * k, -8.3 * k), (-5.0 * k, -7.6 * k),
                    (-R + 2.2, -5.0), (-R + 1.2, -0.5)]
        if d_ > 0:
            line = [(-a_, b_) for a_, b_ in reversed(line)]
        pen.poly(out + [(x + a_ + ox, y + b_) for a_, b_ in line], fill=col, outline=dk, width=0.35, mat="satin")
        for i in range(6):                           # helai searah sisiran
            q = (i - 2.2) * 2.5 * k
            pen.line([(x + ox - d_ * (q - 1.4 * k), y - 7.6 * k), (x + ox - d_ * q, y - 10.2 * k),
                      (x + ox - d_ * (q + 2.4 * k), y - (11.6 if st == "quiff" else 11.0) * k)], dk, 0.34)
        pen.gleam([(x - d_ * -4.6 * k, y - 9.6 * k), (x, y - 11.2 * k), (x + -d_ * 3.8 * k, y - 11.8 * k)], 0.9, 95)
        pen.line([(x + d_ * 2.0 * k, y - 9.4 * k), (x - d_ * 2.4 * k, y - 11.0 * k)], hl[:3] + (110,), 0.4)
    elif t == "wizard_hat":
        pen.poly([(x - 15, y - R + 3), (x - 6, y - R + 1), (x + 3 * f, y - R - 20), (x + 6, y - R + 1), (x + 15, y - R + 3)],
                 fill=col, outline=GOLD, width=0.4, mat="felt")
    elif t == "rambut_wanita":
        d_ = f if pose.view != "front" else (1 if hw.get("part", "kanan") == "kanan" else -1)
        _tempel_rw(pen, hw, x + (0.7 * f if pose.view != "front" else 0), y, R, "d", d_)
        if hw.get("anting"):
            ac = C(hw["anting"])
            for s in (-1, 1):
                pen.circle((x + s * R * .93, y + R * .66), 0.42, fill=ac); pen.line([(x + s * R * .93 + 1.15 * math.cos(a_ * math.pi / 8), y + R * .66 + 1.5 + 1.35 * math.sin(a_ * math.pi / 8)) for a_ in range(17)], ac, 0.34)
        if hw.get("jepit"):
            jc = C(hw["jepit"])
            for i in range(4): pen.circle((x - d_ * (R * .60 + i * .95), y - R * .74 + i * 1.05), 0.52, fill=jc, outline=shade(jc, .6), width=.1)
    elif t == "rambut_lukis":      # rambut helai halus (modul rambut.py)
        import rambut_lukis as RB
        d_ = f if pose.view != "front" else (1 if hw.get("part", "kanan") == "kanan" else -1)
        h_ = RB.rambut_px(hw.get("style", "comma"), tuple(C(hw.get("color", (70, 54, 46)))[:3]), d_, max(4, int(round(R * pen.s))))
        im_ = Image.fromarray((np.dstack([h_[..., :3] / np.maximum(h_[..., 3:], 1e-3), h_[..., 3]]).clip(0, 1) * 255).astype(np.uint8))
        if abs(pose.hair_sway) > .01: h_ = None; im_ = RB.ayun(im_, pose.hair_sway * pen.s, R * pen.s, hw.get("style", "comma"))
        px_, py_ = pen.P((x + (0.9 * d_ if pose.view != "front" else 0), y)); pen.img.alpha_composite(im_, (max(0, int(px_ - im_.width / 2)), max(0, int(py_ - im_.height / 2))))
        if hw.get("dahi"):          # bandana tipis (aksesori)
            pen.line([(x - R * .96, y - 5.2), (x, y - 6.8), (x + R * .96, y - 5.2)], C(hw["dahi"]), 1.5, mat="cotton")
    elif t == "cap":               # topi bisbol: kubah + pita + lidah menyatu ke arah hadap
        k = R / 11.0; dome = [(x + math.cos(math.pi + math.pi * i / 24) * (R + 0.7), y - 3.4 * k + math.sin(math.pi + math.pi * i / 24) * (R - 1.6 * k)) for i in range(25)]
        pen.poly(dome, fill=col, outline=edge, width=0.35, mat="cotton")
        pen.line([(x - R - 0.3, y - 3.9 * k), (x + R + 0.3, y - 3.9 * k)], shade(col, 0.62), 1.5, mat="cotton")
        d = f if pose.view != "front" else (1 if pose.look >= 0 else -1); a, b = (x - d * 7.5 * k, x + d * 17.5 * k)
        pen.poly([(a, y - 4.6 * k), (x + d * 10.5 * k, y - 5.0 * k), (b, y - 3.4 * k), (b - d * .8 * k, y - 2.3 * k), (x + d * 9 * k, y - 2.9 * k), (a, y - 3.0 * k)], fill=shade(col, 1.25), outline=edge, width=0.3, mat="cotton")
        pen.line([(x, y - 3.4 * k - R + 1.4 * k), (x + d * 1.5 * k, y - 5 * k)], shade(col, 0.6), 0.3)
        pen.circle((x, y - 3.2 * k - R + 1.4 * k), 0.9 * k, fill=(224, 112, 42, 255))
    elif t == "military_cap":
        pen.poly([(x - 11, y - R + 5), (x - 13, y - R - 2), (x + 13, y - R - 2), (x + 11, y - R + 5)], fill=col,
                 outline=edge, width=0.45, mat="felt")
        pen.line([(x - 11, y - R + 5), (x + 11, y - R + 5)], (14, 14, 14, 255), 1.6, mat="leather")
        pen.circle((x, y - R + 1), 1.5, fill=GOLD)
    elif t == "police_cap":
        pen.poly([(x - 10, y - R + 5), (x - 12, y - R - 1), (x + 12, y - R - 1), (x + 10, y - R + 5)], fill=col,
                 outline=edge, width=0.45, mat="felt")
        pen.line([(x - 10, y - R + 5), (x + 10, y - R + 5)], (14, 14, 14, 255), 1.6, mat="leather")
        pen.poly([(x - 1.3, y - R), (x + 1.3, y - R), (x + 1, y - R + 2.4), (x - 1, y - R + 2.4)], fill=GOLD)
    elif t in ("headphones", "headset"):
        pen.arc((x, y - 1), R + 1.2, R + 1.5, 180, 360, (40, 40, 44, 255), 1.4)
        for s in (-1, 1):
            pen.ellipse((x + s * (R + 0.6), y + 1), 2.0, 3.0, fill=(30, 30, 34, 255), outline=GOLD, width=0.35, mat="plastic")
        if t == "headset":
            pen.line([(x - R - 0.5, y + 3), (x - 6, y + 8)], (40, 40, 44, 255), 0.6)
            pen.circle((x - 5.6, y + 8.2), 0.9, fill=(40, 40, 44, 255))
    elif t == "ninja_band":
        bc = C(hw.get("color", "red"))
        pen.line([(x - R + 0.4, y - 5), (x + R - 0.4, y - 5)], bc, 2.2, mat="cotton")
        pen.line([(x - R, y - 5), (x - R - 6 - pose.coat_wind, y - 1), (x - R - 10 - pose.coat_wind, y - 3)], bc, 1.2)
        pen.d.chord([*pen.P((x - R + 0.2, y - R + 4)), *pen.P((x + R - 0.2, y + R - 0.2))], 15, 165, fill=(20, 20, 24, 255))
    elif t == "bandana":
        pen.chord((x - R + 0.2, y - R), (x + R - 0.2, y + 2), 180, 360, fill=col, outline=edge, width=0.45, mat="cotton")
    elif t == "hood":
        pen.arc((x, y), R + 1.3, R + 1.3, 200, 340, GOLD if hw.get("trim") else rim, 0.6)
    elif t == "hijab":
        pen.arc((x, y + 0.5), R + 0.8, R + 0.8, 0, 360, shade(col, 1.2), 0.5)
    elif t == "hair_long":
        pen.chord((x - R - 0.6, y - R - 0.6), (x + R + 0.6, y + 3), 190, 350, fill=col, mat="satin")
    elif t == "hair_bun":
        pen.chord((x - R - 0.4, y - R - 0.4), (x + R + 0.4, y + 2), 190, 350, fill=col, mat="satin")
        if hw.get("crown"):
            draw_crown(pen, (x, y - R - 1), 5.0, GOLD)
    elif t == "pigtails":
        pen.chord((x - R - 0.4, y - R - 0.4), (x + R + 0.4, y + 1), 190, 350, fill=col, mat="satin")
    elif t in ("hair_short", "hair_curly", "hair_swept"):      # rambut pria: volume di atas kepala + garis rambut + kilap helai
        col = C(hw.get("color", (58, 38, 26))); f_ = pose.facing; pts = []
        lift = {"hair_short": 1.5, "hair_curly": 2.4, "hair_swept": 2.9}[t]
        for i_ in range(29):
            u = i_ / 28; a_ = math.pi * (1.02 + 0.96 * u); r_ = R + 0.7 + lift * math.sin(math.pi * u) ** 0.6
            if t == "hair_swept": r_ += 1.3 * math.exp(-((u - (0.68 if f_ > 0 else 0.32)) / 0.16) ** 2)
            if t == "hair_curly": r_ += 0.75 * abs(math.sin(i_ * 1.32))
            pts.append((x + math.cos(a_) * r_, y + math.sin(a_) * r_))
        n_ = 13
        for i_ in range(n_):                                   # garis rambut di dahi, belah samping
            u = i_ / (n_ - 1); px = x + (R + 0.4) * (1 - 2 * u) * 0.985; base = -R * (0.36 + 0.26 * math.sin(math.pi * u) ** 0.8) - (1.5 * math.exp(-((u - (0.36 if f_ > 0 else 0.64)) / 0.12) ** 2)); pts.append((px, y + base + (0.55 if i_ % 2 else -0.35) * (1.5 if t == "hair_curly" else 1)))
        pen.poly(pts, fill=col, outline=shade(col, 0.55), width=0.3, mat="satin")
        for i_ in range(7):
            u = (i_ + 1) / 8; a_ = math.pi * (1.10 + 0.80 * u); r0, r1 = R - 2.6, R + lift * 0.55; pen.line([(x + math.cos(a_ - 0.05 * f_) * r0, y + math.sin(a_ - 0.05 * f_) * r0), (x + math.cos(a_ + 0.07 * f_) * r1, y + math.sin(a_ + 0.07 * f_) * r1)], shade(col, 1.55)[:3] + (120,), 0.32)
    elif t == "hair_white":     # lansia: rambut putih tipis di sisi, puncak botak
        for s_ in (-1, 1):
            pen.chord((x + s_ * R - 3.2, y - 7), (x + s_ * R + 3.2, y + 4), 90 - s_ * 90, 270 - s_ * 90, fill=col, mat="satin")
    elif t == "nemes":
        pen.chord((x - R - 1.2, y - R - 1.6), (x + R + 1.2, y - 2.5), 180, 360, fill=GOLD, mat="gold")
        for i in range(2):
            pen.arc((x, y - 3.5), R - 1 - i * 3, 5.5 - i * 1.8, 200, 340, (30, 60, 140, 255), 0.9)
        pen.line([(x - R + 0.5, y - 4.8), (x + R - 0.5, y - 4.8)], (30, 60, 140, 255), 1.2, caps=False)
        pen.poly([(x - 1, y - R - 1), (x, y - R - 4.5), (x + 1, y - R - 1)], fill=GOLD_L)      # uraeus
    elif t == "roman_helmet":
        pen.chord((x - R - 1, y - R - 1.5), (x + R + 1, y + 4), 180, 360, fill=col, outline=edge, width=0.4, mat="metal")
        pen.ellipse((x, y - R - 3.6), R * 0.85, 3.2, fill=C(hw.get("crest", "red")), mat="satin")
        for s_ in (-1, 1):
            pen.poly([(x + s_ * (R - 1), y - 2), (x + s_ * (R + 1), y - 2), (x + s_ * (R - 0.5), y + 7),
                      (x + s_ * (R - 2.5), y + 6)], fill=col, mat="metal")
    elif t == "laurel":
        for s_ in (-1, 1):
            for i in range(6):
                a = math.radians(200 + i * 14) if s_ < 0 else math.radians(340 - i * 14)
                px_, py_ = x + math.cos(a) * (R + 0.6), y - 1 + math.sin(a) * (R + 0.6)
                pen.ellipse((px_, py_), 1.6, 0.9, fill=C(hw.get("color", (120, 150, 60))), mat="satin")
    elif t == "samurai_kabuto":
        pen.chord((x - R - 1, y - R - 1.5), (x + R + 1, y + 3), 180, 360, fill=col, outline=GOLD, width=0.4, mat="leather")
        pen.arc((x, y - R - 1.5), 7, 7, 200, 340, GOLD, 1.2)        # maedate (bulan sabit emas)
        pen.circle((x, y - R + 1), 1.3, fill=GOLD)
    elif t == "viking_helmet":
        pen.chord((x - R - 1, y - R - 1.5), (x + R + 1, y + 3), 180, 360, fill=col, outline=edge, width=0.4, mat="metal")
        pen.line([(x, y - R - 1.4), (x, y - 1)], shade(col, 0.8), 1.0)
        for s_ in (-1, 1):
            pen.poly([(x + s_ * (R - 1), y - 5), (x + s_ * (R + 5), y - 10), (x + s_ * (R + 7), y - R - 5),
                      (x + s_ * (R + 3), y - 8.5), (x + s_ * (R - 0.5), y - 2)], fill=(236, 226, 200, 255), mat="satin")
    elif t == "chef_hat":
        pen.poly([(x - 8, y - R + 3), (x - 8, y - R - 3), (x + 8, y - R - 3), (x + 8, y - R + 3)], fill=WHITE, mat="cotton")
        for dx_, r_ in ((-5, 5), (0, 6), (5, 5)):
            pen.circle((x + dx_, y - R - 6), r_, fill=WHITE, mat="cotton")
        pen.fold([(x - 2.5, y - R - 9), (x - 2.5, y - R - 3)], 0.4, 70)
        pen.fold([(x + 2.5, y - R - 9), (x + 2.5, y - R - 3)], 0.4, 70)
    elif t == "nurse_cap":
        pen.poly([(x - 7, y - R + 3), (x - 6, y - R - 2), (x + 6, y - R - 2), (x + 7, y - R + 3)], fill=WHITE, mat="cotton")
        pen.line([(x - 1.6, y - R + 0.4), (x + 1.6, y - R + 0.4)], C("red"), 0.8, caps=False)
        pen.line([(x, y - R - 1.2), (x, y - R + 2)], C("red"), 0.8, caps=False)
    elif t == "astronaut_helmet":
        pen.circle((x, y + 0.5), R + 2.2, fill=(150, 190, 240, 18))
        pen.circle((x, y + 0.5), R + 2.2, outline=(220, 225, 235, 255), width=0.9)
        pen.arc((x - 3, y - 4), R - 2, R - 3, 200, 260, (255, 255, 255, 170), 1.0)
        pen.line([(x + R - 1, y - 6), (x + R + 1.5, y - 2)], GOLD, 0.6)
    elif t == "fire_helmet":
        pen.chord((x - R - 1.5, y - R - 2.5), (x + R + 1.5, y + 2), 180, 360, fill=col, outline=edge, width=0.4, mat="plastic")
        pen.poly([(x - 2.2, y - R - 1), (x + 2.2, y - R - 1), (x + 2, y - R + 4), (x - 2, y - R + 4)], fill=GOLD)
        pen.line([(x, y - R - 2.3), (x, y - 2)], shade(col, 0.8), 1.0)
    elif t == "blangkon":
        pen.chord((x - R - 0.8, y - R - 1), (x + R + 0.8, y + 2), 180, 360, fill=col, outline=edge, width=0.4, mat="cotton")
        for i in range(5):     # motif batik sederhana
            pen.arc((x - 8 + i * 4, y - R + 3), 1.4, 1.4, 0, 360, C(hw.get("motif", (200, 160, 80))), 0.4)
        pen.line([(x - R - 0.6, y - 1.8), (x + R + 0.6, y - 1.8)], shade(col, 0.7), 1.2, caps=False)
    elif t == "beanie":
        up = 2.4 if hw.get("_hair") else 0.0
        pen.chord((x - R - 0.3, y - R - 1.6), (x + R + 0.3, y + 3 - up * 2), 180, 360, fill=col, mat="knit")
        cy_ = (y - R - 1.6 + y + 3 - up * 2) / 2
        rx_ = R + .5; sag = 1.6                                # manset melengkung mengikuti kepala
        top_ = [(x + rx_ * math.cos(a), cy_ - 1.5 + sag * (1 - math.cos(a) ** 2) ** .5 * 0 + sag * math.sin(a) ** 2) for a in [math.pi - i * math.pi / 16 for i in range(17)]]
        bot_ = [(px, py + 3.0) for px, py in top_[::-1]]
        pen.poly(top_ + bot_, fill=shade(col, 0.82), outline=shade(col, 1.5), width=0.25, mat="knit")
        for i in range(1, 16):
            px, py = top_[i]; pen.line([(px, py + .3), (px, py + 2.7)], shade(col, 0.7), 0.22, caps=False)
        pen.circle((x, y - R - 2), 2.0, fill=shade(col, 1.2), mat="knit")
    elif t == "ojol_helmet":
        pen.chord((x - R - 2, y - R - 2.5), (x + R + 2, y + 4), 180, 360, fill=col, outline=edge, width=0.5, mat="plastic")
        pen.line([(x - R - 1.5, y - 1.5), (x + R + 1.5, y - 1.5)], (20, 20, 22, 255), 1.2, caps=False)
        pen.line([(x - R - 1, y - 3), (x - R + 2, y - 8)], WHITE, 0.8)
    elif t == "tricorn":
        pen.poly([(x - 14, y - R + 3), (x, y - R - 6), (x + 14, y - R + 3), (x, y - R + 1)], fill=col, outline=GOLD,
                 width=0.5, mat="felt")
    elif t == "headband":
        pen.line([(x - R + 0.3, y - 5.5), (x + R - 0.3, y - 5.5)], col, 1.8, mat="cotton")


def draw_eyewear(pen, hc, o, pose):
    ew = (o.get("eyewear") or {}).get("type")
    if not ew or pose.view == "back":
        return
    x = hc[0] + pose.look * 2.4 + (pose.facing * 2.4 if pose.view == "three_quarter" else 0)
    y = hc[1] + 1.2
    frame = C((o.get("eyewear") or {}).get("color", (215, 215, 222)))
    if pose.view == "side" and ew in ("glasses", "round_glasses"):     # satu lensa + gagang ke telinga
        lx = hc[0] + pose.facing * 9.0
        if ew == "glasses":
            pen.poly([(lx - 3.0, y - 2.4), (lx + 3.0, y - 2.4), (lx + 3.0, y + 2.6), (lx - 3.0, y + 2.6)], outline=frame, width=0.45)
        else:
            pen.ellipse((lx, y), 2.8, 3.8, outline=frame, width=0.45)
        pen.line([(lx - pose.facing * 3.0, y - 1.6), (hc[0] - pose.facing * 2.5, y - 2.4)], frame, 0.4)
        return
    if ew == "kotak_tebal":      # kacamata kotak modern bersudut halus
        for s in (-1, 1):
            q_ = [(x + s * 5.1 + 3.7 * math.copysign(abs(math.cos(t_)) ** .45, math.cos(t_)), y + .1 + 2.75 * math.copysign(abs(math.sin(t_)) ** .45, math.sin(t_))) for t_ in [i_ * math.pi / 16 for i_ in range(33)]]
            pen.line(q_, frame, 0.62)
            pen.line([(x + s * 8.8, y - 1.0), (x + s * 10.6, y - 1.5)], frame, 0.5)
        pen.line([(x - 1.5, y - 0.9), (x, y - 1.3), (x + 1.5, y - 0.9)], frame, 0.55)
    elif ew == "glasses":
        for s in (-1, 1):
            pen.poly([(x + s * 1.6, y - 2.4), (x + s * 8.6, y - 2.4), (x + s * 8.6, y + 2.6), (x + s * 1.6, y + 2.6)],
                     outline=frame, width=0.45)
        pen.line([(x - 1.6, y - 0.6), (x + 1.6, y - 0.6)], frame, 0.4)
    elif ew == "round_glasses":
        for s in (-1, 1):
            pen.circle((x + s * 5, y), 3.9, outline=frame, width=0.45)
    elif ew == "sunglasses":
        for s in (-1, 1):
            pen.poly([(x + s * 1.4, y - 2.4), (x + s * 8.8, y - 2.6), (x + s * 8.2, y + 2.2), (x + s * 2.2, y + 2.4)],
                     fill=(20, 20, 24, 255), outline=frame, width=0.35)
            pen.line([(x + s * 3, y - 1.4), (x + s * 5, y - 1.8)], (255, 255, 255, 120), 0.35)
        pen.line([(x - 1.4, y - 1), (x + 1.4, y - 1)], frame, 0.4)
    elif ew == "visor":
        pen.poly([(x - 10, y - 2.8), (x + 10, y - 2.8), (x + 9, y + 2.6), (x - 9, y + 2.6)], fill=(60, 160, 255, 150),
                 outline=(150, 220, 255, 255), width=0.45)
    elif ew == "monocle":
        pen.circle((x + 5, y), 3.9, outline=GOLD, width=0.5)
        pen.line([(x + 8.5, y + 2), (x + 10, y + 12)], GOLD, 0.25, caps=False)


def draw_face_hair(pen, hc, o, pose):
    face = o.get("face") or {}
    x, y = hc
    if face.get("beard"):
        col = C(face.get("color", (236, 232, 224)))
        L = 14 if face["beard"] == "long" else 6
        pen.poly([(x - 9, y + 5), (x - 5, y + 10), (x - 2, y + 9 + L), (x + 2, y + 9 + L), (x + 5, y + 10), (x + 9, y + 5),
                  (x + 4, y + 8.5), (x - 4, y + 8.5)], fill=col)
    if face.get("mustache"):
        col = C(face.get("color", (236, 232, 224)))
        pen.poly([(x - 5, y + 6.4), (x, y + 5.4), (x + 5, y + 6.4), (x, y + 7.2)], fill=col)


# ================================================================ render utama
# ================================================================ proporsi tubuh (build)
# Identitas RG (kepala bulat hitam, mata, warna) TIDAK berubah; hanya panjang tubuh/anggota badan.
# Kepala tetap ukuran sama -> anak otomatis berkepala relatif besar (khas gaya chibi/stickman).
BUILDS = {
    "dewasa": {},
    "ramping": {"SHOULDER_W": 0.88, "ARM_W": 0.84, "LEG_W": 0.86},
    "wanita": {"SHOULDER_W": 0.82, "ARM_W": 0.8, "LEG_W": 0.84, "TORSO": 0.95, "THIGH": 0.98, "SHIN": 0.98,
               "UPPER_ARM": 0.96, "FOREARM": 0.96, "HAND_R": 0.9},
    "atletis": {"SHOULDER_W": 1.09, "ARM_W": 1.14, "LEG_W": 1.07},
    "kekar": {"SHOULDER_W": 1.16, "ARM_W": 1.22, "LEG_W": 1.12, "TORSO": 1.03},
    "remaja": {"TORSO": 0.88, "THIGH": 0.87, "SHIN": 0.87, "UPPER_ARM": 0.88, "FOREARM": 0.88, "SHOULDER_W": 0.9,
               "ARM_W": 0.9, "LEG_W": 0.9},
    "anak": {"TORSO": 0.64, "THIGH": 0.6, "SHIN": 0.6, "UPPER_ARM": 0.66, "FOREARM": 0.66, "SHOULDER_W": 0.74,
             "ARM_W": 0.78, "LEG_W": 0.8, "HAND_R": 0.85},
    "balita": {"TORSO": 0.5, "THIGH": 0.45, "SHIN": 0.45, "UPPER_ARM": 0.52, "FOREARM": 0.52, "SHOULDER_W": 0.66,
               "ARM_W": 0.72, "LEG_W": 0.76, "HAND_R": 0.8},
    "lansia": {"TORSO": 0.95, "THIGH": 0.97, "SHIN": 0.97, "SHOULDER_W": 0.94, "_hunch": 7.0},
}
_BUILD_KEYS = ("TORSO", "THIGH", "SHIN", "UPPER_ARM", "FOREARM", "SHOULDER_W", "ARM_W", "LEG_W", "HAND_R")


class _Build:
    """Pasang proporsi tubuh sementara (modul animate & character) selama satu karakter digambar."""

    def __init__(self, o: dict):
        b = o.get("build", "dewasa")
        self.spec = BUILDS.get(b, {}) if isinstance(b, str) else dict(b)

    def __enter__(self):
        import animate as AN
        g = globals()
        self.saved = {k: getattr(AN, k) for k in _BUILD_KEYS + ("FOOT_Y", "GROUND")}
        self.saved_c = {k: g[k] for k in ("TORSO", "ARM_W", "LEG_W", "HAND_R", "FOOT_Y")}
        self.saved_hem = dict(COAT_HEM)
        for k in _BUILD_KEYS:
            if k in self.spec:
                setattr(AN, k, self.saved[k] * self.spec[k])
        AN.FOOT_Y = 1.0 + (AN.THIGH + AN.SHIN) * math.cos(math.radians(4)) + 1.6
        AN.GROUND = AN.FOOT_Y - 1.6
        for k in self.saved_c:
            g[k] = getattr(AN, k)
        kl = (AN.THIGH + AN.SHIN) / (self.saved["THIGH"] + self.saved["SHIN"])
        for k in COAT_HEM:
            COAT_HEM[k] = self.saved_hem[k] * kl
        self.k_leg = kl
        self.k_arm = (AN.UPPER_ARM + AN.FOREARM + AN.TORSO) / (self.saved["UPPER_ARM"] + self.saved["FOREARM"]
                                                               + self.saved["TORSO"])
        return self

    def adapt(self, pose: Pose) -> Pose:
        """Skalakan target IK (kaki & tangan) dan pinggul ke proporsi baru; lansia sedikit membungkuk."""
        if not self.spec:
            return pose
        kl, ka = self.k_leg, self.k_arm
        sc = lambda p, k: None if p is None else (p[0] * k, p[1] * k)   # noqa: E731
        import animate as AN

        def hand(h, side):
            # tangan istirahat (menggantung) -> hitung ulang agar lengan lurus santai sesuai panjang lengan build ini
            # (skala seragam membuat lengan anak/lansia menekuk & terlihat berkacak pinggang)
            if abs(h[0] - side * 10.0) < 1.2 and abs(h[1] - 1.0) < 1.5 and not pose.hands_local:
                L = (AN.UPPER_ARM + AN.FOREARM) * 0.975
                dx = 1.3
                return (side * (AN.SHOULDER_W + dx), -AN.TORSO + 1 + math.sqrt(max(1.0, L * L - dx * dx)))
            return sc(h, ka)
        return replace(pose, foot_L=sc(pose.foot_L, kl), foot_R=sc(pose.foot_R, kl),
                       hand_L=hand(pose.hand_L, -1), hand_R=hand(pose.hand_R, 1),
                       root_dx=pose.root_dx * kl, root_dy=pose.root_dy * kl,
                       lean=pose.lean - self.spec.get("_hunch", 0.0) * pose.facing,     # bungkuk ke arah hadap
                       head_tilt=pose.head_tilt - self.spec.get("_hunch", 0.0) * pose.facing * 0.6)

    def __exit__(self, *exc):
        import animate as AN
        g = globals()
        for k, v in self.saved.items():
            setattr(AN, k, v)
        g.update(self.saved_c)
        COAT_HEM.update(self.saved_hem)
        return False


def foot_y(char: dict | str) -> float:
    """Jarak pinggul -> telapak (unit) untuk karakter ini (memperhitungkan build)."""
    if isinstance(char, str):
        char = resolve(char)
    with _Build(char["outfit"]):
        return globals()["FOOT_Y"]


CEPAT = False          # True: pengecilan kotak (render film panjang), hasil nyaris sama, jauh lebih cepat


# ---------------------------------------------------------------- RAMBUT (2026-12-29)
# Siluet bersih satu massa (bukan helai), kilap satin, garis rim tipis; tak pernah menutup mata (batas bawah poni y-2.2).
HAIR_STYLES = ("two_block", "textured_quiff", "comma", "slick_back", "undercut", "messy", "curtain")

def _hair_outer(style, th):
    """tebal rambut di atas kulit kepala pada sudut th (derajat, 180 = kiri, 270 = puncak, 360 = kanan)."""
    u = (th - 180) / 180.0                                   # 0 kiri .. 1 kanan
    top = math.sin(math.pi * min(max(u, 0), 1))              # 0 di sisi, 1 di puncak
    if style == "two_block":   return 0.9 + 2.3 * top ** 0.6
    if style == "curtain":     return 0.9 + 2.1 * top ** 0.6
    if style == "textured_quiff":
        front = math.exp(-((u - .58) / .16) ** 2)            # jambul di depan-atas, sedikit ke kanan
        tex = 0.55 * (1 if int(th / 7) % 2 else 0) * top
        return 0.5 + 1.6 * top + 5.2 * front + tex
    if style == "comma":       return 0.8 + 2.4 * top ** 0.7
    if style == "slick_back":  return 0.45 + 1.5 * top ** 0.8
    if style == "undercut":    return 0.25 + 3.6 * max(0.0, top - 0.28) / 0.72
    if style == "messy":
        spk = abs(math.sin(th * 0.21)) ** 3 * 2.0 + abs(math.sin(th * 0.37 + 1)) ** 4 * 1.2
        return 0.9 + 2.0 * top + spk * top
    return 1.5 * top

def _hair_line(style, x, y, R, side):
    """garis rambut depan (kanan -> kiri), relatif pusat kepala. side = arah sapuan (+1 kanan, -1 kiri)."""
    s = side
    if style == "two_block":
        return [(R - .6, -4.0), (8, -3.4), (3.5, -2.9), (.8, -5.4), (-1.2, -3.3), (-6, -2.8), (-R + .6, -3.8)]
    if style == "curtain":     # belah tengah, jatuh ke pelipis di luar mata
        return [(R + .2, 1.0), (R - 1.5, -.2), (9.5, -2.6), (5, -4.6), (.6, -7.0), (-.6, -7.0), (-5, -4.6), (-9.5, -2.6), (-R + 1.5, -.2), (-R - .2, 1.0)]
    if style == "textured_quiff":
        return [(R - .4, -4.5), (9, -6.2), (4, -7.4), (0, -7.6), (-4, -7.2), (-9, -6.0), (-R + .4, -4.4)]
    if style == "comma":       # poni menyapu ke satu sisi, ujungnya melengkung seperti koma
        pts = [(R - .5, -3.4), (8.8, -2.4), (7.4, -2.25), (6.0, -2.8), (6.5, -3.9), (4.8, -4.4), (1, -3.6), (-3.5, -3.0), (-7.5, -3.6), (-R + .5, -4.2)]
        return pts if s > 0 else [(-px, py) for px, py in reversed(pts)]
    if style == "slick_back":
        return [(R - .5, -5.0), (8, -6.6), (3, -7.4), (-3, -7.4), (-8, -6.6), (-R + .5, -5.0)]
    if style == "undercut":
        pts = [(R - 2.2, -6.2), (8.5, -5.4), (5.5, -3.6), (3.2, -4.6), (0, -6.4), (-5, -7.0), (-R + 2.8, -6.6)]
        return pts if s > 0 else [(-px, py) for px, py in reversed(pts)]
    if style == "messy":
        return [(R - .4, -3.6), (9.5, -2.7), (8, -4.2), (6, -2.6), (3.5, -4.4), (1.4, -2.5), (-1.2, -4.6), (-3.6, -2.7), (-6.2, -4.3), (-8.4, -2.8), (-R + .4, -3.9)]
    return [(R, -4), (-R, -4)]

def draw_hair_v2(pen, hc, o, pose, rim):
    hr = o.get("hair")
    if not hr or pose.view == "back" and not hr.get("back", True):
        return
    style = hr.get("style", "two_block"); col = C(hr.get("color", (34, 26, 21)))
    x, y = hc; R = HEAD_R; f = pose.facing or 1
    k = {"front": 0.0, "three_quarter": 0.5, "side": 1.0, "back": 0.0}.get(pose.view, 0.0)
    ox = _face_dx(pose); side = hr.get("side", 1) * (f if k else 1)
    capped = (o.get("headwear") or {}).get("type") in ("cap", "beanie", "bandana")
    if pose.view == "back":
        pts = [(x + math.cos(math.radians(t)) * (R + _hair_outer(style, t)), y + math.sin(math.radians(t)) * (R + _hair_outer(style, t)))
               for t in range(160, 381, 6)]
        pts += [(x + R * .9, y + 6), (x - R * .9, y + 6)]
        pen.poly(pts, fill=col, outline=shade(col, 1.9), width=0.35, mat="satin"); return
    # kontur luar: dari sisi belakang-bawah (tengkuk) melewati puncak ke pelipis depan
    a0, a1 = (190 - 55 * k, 350) if f > 0 else (190, 350 + 55 * k)
    n = 44; outer = []
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        tt = 180 + (t - a0) / (a1 - a0) * 180                 # gaya dipetakan ke kepala yang "berputar"
        if k: tt = 180 + ((t - a0) / (a1 - a0)) * 180 if f > 0 else 180 + ((t - a0) / (a1 - a0)) * 180
        r = R + _hair_outer(style, tt if f > 0 else 540 - tt) if k else R + _hair_outer(style, t)
        if capped: r = min(r, R + 1.6)
        outer.append((x + math.cos(math.radians(t)) * r, y + math.sin(math.radians(t)) * r))
    # garis rambut: dimampatkan ke sisi wajah sesuai sudut pandang
    line = _hair_line(style, x, y, R, side if k == 0 else f * hr.get("side", 1))
    sq = 1 - 0.42 * k
    inner = [(x + ox + px * sq + (f * k * 1.6), y + py) for px, py in line]
    if k:   # sisi belakang kepala: rambut turun ke tengkuk
        nape = [(x - f * (R * .78), y + 5.5), (x - f * (R * .98), y + 1.5)] if style not in ("undercut", "slick_back") else \
               [(x - f * (R * .82), y + 3.0), (x - f * (R * .99), y)]
        if f > 0: inner = inner + nape[::-1][::-1]
        else: inner = inner + nape
    if f < 0 and k: outer = outer[::-1]
    poly = outer + (inner if f > 0 or not k else inner)
    pen.poly(poly, fill=col, outline=shade(col, 2.1) if sum(col[:3]) < 140 else shade(col, .7), width=0.32, mat="satin")
    # kilap: busur konsentris dengan kepala, di dalam massa rambut
    hl = (255, 246, 230, 62); cxh = x + ox * .4
    if capped: return
    if style in ("slick_back", "undercut"):
        for d, al in ((0.2, 70), (1.1, 45), (2.0, 30)):
            pen.arc((cxh, y), R + d, R + d, 228, 292 if style == "slick_back" else 300, (*hl[:3], al), 0.4)
    elif style == "textured_quiff":
        pen.arc((cxh + 2.5, y - 2), R + 1.5, R + 3.8, 245, 300, hl, 0.55)
        pen.arc((cxh, y), R + 0.6, R + 0.6, 215, 245, (*hl[:3], 40), 0.45)
    else:
        pen.arc((cxh, y), R + 0.8, R + 0.8, 222, 258, hl, 0.55)
        pen.arc((cxh, y), R + 1.2, R + 1.2, 270, 298, (*hl[:3], 38), 0.45)


# ---------------------------------------------------------------- RAMBUT v3 (jumput meruncing bergradasi)
import random as _rnd

def _bez(a, c, b, t):
    u = 1 - t
    return (u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1])

def _hair_clumps(style, side=1):
    """jumput rambut di koordinat kepala (R=13, y ke bawah): (pangkal, kendali, ujung, lebar). Urutan = urutan gambar.
    Pangkal dimulai dari siluet (di dalam massa dasar) supaya rambut mengalir dari puncak, bukan tumbuh di atasnya."""
    C_ = []; r = _rnd.Random(sum(map(ord, style))); s = side
    def add(a, c, b, w): C_.append((a, c, b, w))
    if style == "textured_quiff":
        for x in (-11.5, 11.5): add((x * .78, -12), (x * 1.08, -6), (x * 1.03, -2.2), 4.0)
        for i, x in enumerate((-9, -6, -3, 0, 3, 6, 9)):                                             # jambul: naik lalu rebah ke belakang
            h = -17.6 - 1.4 * math.sin((i + .5) / 7 * math.pi) + r.uniform(-.4, .4)
            add((x * .95, -5.4), (x * .9 - 1.5, -15.5), (x * .5 - 4.0, h), 5.6)
    elif style == "comma":
        for x in (-12, 12): add((x * .7, -13), (x * 1.08, -6), (x * 1.0, -1.2), 4.4)
        for i, x in enumerate((-11, -7.5, -4, -.5, 3)):                                                # poni menyapu dari puncak
            add((x - 2, -15.2), (x + .5, -10), (x + 4.2, -3.6 + .2 * i), 6.0)
        add((4, -14.5), (14, -7.5), (7.4, -2.6), 5.6)                                                  # lengkung "koma"
    elif style == "two_block":
        for x in (-12.4, 12.4): add((x * .7, -13), (x * 1.06, -7), (x * 1.0, -3.4), 4.2)
        for x in (-10.5, -7, -3.6, 3.6, 7, 10.5):
            add((x * .55, -15.4), (x * 1.0, -10), (x * 1.0 + (.7 if x > 0 else -.7), -3.2), 5.8)
        for sg in (-1, 1): add((sg * .5, -15.4), (sg * 1.4, -9), (sg * .9, -4.8), 4.2)
    elif style == "slick_back":
        pass                                                                                            # digambar khusus: massa halus + alur sisir
    elif style == "undercut":
        for i, x in enumerate((-8, -5, -2, 1, 4)):                                                     # atas panjang menyapu ke satu sisi
            xx = x * s; add((xx - 1 * s, -15.3), (xx + 6.5 * s, -14), (xx + 9 * s, -7.4 - .45 * i), 6.0)
        add((-7 * s, -14), (-1 * s, -11), (4.5 * s, -6.0), 5.4)
    elif style == "messy":
        for x in (-12, 12): add((x * .75, -12), (x * 1.1, -6), (x * 1.04, -2.0), 4.2)
        for i in range(9):
            a = math.radians(205 + i * 16.5 + r.uniform(-6, 6)); L = r.uniform(.5, 2.4)
            root = (math.cos(a) * 10, math.sin(a) * 10 - 1.5); tip = (math.cos(a + r.uniform(-.35, .35)) * (15.4 + L), math.sin(a) * (15.0 + L) - 1.2)
            add(root, ((root[0] + tip[0]) / 2 + r.uniform(-1.5, 1.5), (root[1] + tip[1]) / 2 - 1.2), tip, 5.4)
        for i, x in enumerate((-8.5, -4.8, -1, 2.8, 6.6, 9.8)):
            add((x * .6, -14.5), (x + r.uniform(-1.5, 1.5), -9), (x + r.uniform(-1.4, 1.4), -3.8 + r.uniform(-.6, .4)), 5.2)
    elif style == "curtain":
        for sg in (-1, 1):
            for i, x in enumerate((1, 3.5, 6, 8.5, 11)):
                add((sg * (.4 + x * .25), -15.4), (sg * (x - .5), -10.5), (sg * (x + 1.6), -4.2 + i * 1.15), 6.0 - .3 * i)
    return C_

_BASE_VOL = {"two_block": 2.3, "comma": 2.1, "curtain": 2.2, "messy": 1.8, "textured_quiff": 1.0, "slick_back": 1.9, "undercut": 1.9}

def _hair_base_line(style):
    if style in ("slick_back", "textured_quiff"): return -5.6
    if style == "undercut": return -9.5
    return -4.2

def draw_hair(pen, hc, o, pose, rim):
    hr = o.get("hair")
    if not hr:
        return
    style = hr.get("style", "two_block"); base = C(hr.get("color", (34, 26, 21)))
    x0, y0 = hc; R = HEAD_R; f = pose.facing or 1
    view = pose.view
    k = {"three_quarter": .5, "side": 1.0}.get(view, 0.0)
    flip = f < 0 and k > 0          # menghadap kiri: gambar versi menghadap kanan lalu cerminkan utuh (tanpa poligon bersilang)
    if flip: f = 1
    ox = abs(_face_dx(pose)) if k else _face_dx(pose); sq = 1 - .40 * k
    hat = (o.get("headwear") or {}).get("type") in ("cap", "beanie", "bandana")
    side = hr.get("side", 1)
    def T(p):                                  # koordinat kepala -> unit gambar, menurut sudut pandang
        px, py = p
        if view == "back": return (x0 + px, y0 + py)
        if k: px = px * f
        rr = math.hypot(px, py); q = px * sq + ox * (1 - min(1, rr / 16)) * 1.0 + f * k * 1.2
        return (x0 + q, y0 + py)
    dark = shade(base, .55); mid = base; lite = shade(base, 1.9 if sum(base[:3]) < 160 else 1.25)
    lay = Image.new("RGBA", pen.img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); S = pen.s
    P = (lambda p: pen.P((2 * x0 - p[0], p[1]))) if flip else pen.P
    # massa dasar: kulit kepala tertutup rambut (gelap, tanpa volume)
    yl = _hair_base_line(style); outer = []
    a0, a1 = (190 - 60 * k, 350) if f > 0 else (190, 350 + 60 * k)
    if view == "back": a0, a1 = 160, 380
    for i in range(41):
        t = math.radians(a0 + (a1 - a0) * i / 40)
        top_ = max(0.0, -math.sin(t)); vol = .6 + _BASE_VOL.get(style, 1.5) * top_ ** 1.3 * (0 if hat else 1)
        outer.append((x0 + math.cos(t) * (R + vol), y0 + math.sin(t) * (R + vol)))
    if view == "back":
        inner = [(x0 + R * .92, y0 + 6.5), (x0 - R * .92, y0 + 6.5)]
    else:
        hw_ = R * (.97 if style != "undercut" else .62)
        inner = [T((hw_, yl + 1.2)), T((0, yl - .4)), T((-hw_, yl + 1.2))]
        if style == "slick_back":     # dahi terbuka: garis rambut tinggi melengkung, pelipis sedikit masuk, puncak tengah
            inner = [T((hw_, -3.2)), T((9.5, -5.2)), T((7, -8.0)), T((3.5, -9.0)), T((0, -8.1)), T((-3.5, -9.0)), T((-7, -8.0)), T((-9.5, -5.2)), T((-hw_, -3.2))]
        if k: inner = (inner if f > 0 else inner[::-1]) + [(x0 - f * R * .80, y0 + 5.0), (x0 - f * R * .99, y0 + 1)]
    if not (style == "undercut" and view == "front"):
        d.polygon([P(p) for p in outer + inner], fill=dark if style != "slick_back" else tuple(int(dark[q] * .4 + mid[q] * .6) for q in range(3)) + (255,))
    else:
        top = [(x0 + math.cos(math.radians(a)) * (R + 2.2), y0 + math.sin(math.radians(a)) * (R + 2.2)) for a in range(215, 326, 5)]
        d.polygon([P(p) for p in top + [T((7, yl)), T((-7, yl))]], fill=dark)
    if style == "slick_back" and view != "back":      # gradasi atas-bawah pada massa halus + alur sisir melengkung ke belakang
        for j in range(10):
            yy = y0 - R - 2.6 + j * 1.0; col = tuple(int(dark[q] + (mid[q] - dark[q]) * (1 - abs(j - 3.5) / 6.5)) for q in range(3)) + (255,)
            band = [p for p in outer + inner if p[1] < yy + 1.0]
        hwid = R * .97
        rows = 7
        for j in range(rows):
            u = (j + .5) / rows * 2 - 1
            a_ = T((u * hwid * .78, -8.4 + abs(u) * 3.2)); c_ = T((u * hwid * .9, -12.5)); b_ = T((u * hwid * .3, -R - 1.4))
            pts = [_bez(a_, c_, b_, i / 12) for i in range(13)]
            d.line([P((p[0] + .4, p[1])) for p in pts], fill=(*shade(dark, .85)[:3], 255), width=max(1, int(.22 * S)))
    # jumput
    clumps = _hair_clumps(style, side if not k else side)
    if hat:   # di bawah topi: hanya poni & sisi, pangkal dipotong di bawah tepi topi
        clumps = [((a[0] * .9, max(a[1], -8.5)), (c[0], max(c[1], -7.5)), b, w * .85) for a, c, b, w in clumps if b[1] > -8]
    if view == "back": clumps = [((a[0], a[1]), (c[0], c[1]), (b[0], min(b[1] + 3, 6)), w) for a, c, b, w in clumps]
    N = 14; hl_strokes = []
    sw = getattr(pose, "hair_sway", 0.0)          # gerak sekunder: ujung jumput tertinggal dari pantulan kepala
    for (a, c, b, w) in clumps:
        ln_ = math.hypot(b[0] - a[0], b[1] - a[1]); amp = min(1.0, ln_ / 10.0) * 0.9
        A, Cc, B = T(a), T((c[0], c[1] - sw * amp * .45)), T((b[0] + sw * amp * .25 * (1 if b[0] >= 0 else -1), b[1] - sw * amp))
        pts = [_bez(A, Cc, B, i / N) for i in range(N + 1)]
        L_, Rr = [], []
        for i, p in enumerate(pts):
            q = pts[min(i + 1, N)]; r_ = pts[max(i - 1, 0)]
            tx, ty = q[0] - r_[0], q[1] - r_[1]; ln = math.hypot(tx, ty) or 1; nx, ny = -ty / ln, tx / ln
            t = i / N; ww = w * .5 * (1 - t ** 1.7) * (0.75 + .25 * math.sin(math.pi * min(1, t * 1.6)))
            ww = max(ww, .12) * (sq if k and abs(nx) > .7 else 1)
            L_.append((p[0] + nx * ww, p[1] + ny * ww)); Rr.append((p[0] - nx * ww, p[1] - ny * ww))
        for i in range(N):            # gradasi: pangkal gelap -> tengah terang -> ujung sedikit lebih terang
            t = (i + .5) / N; lit = .35 + .65 * math.sin(math.pi * min(1, .25 + t * .9))
            col = tuple(int(dark[j] + (mid[j] - dark[j]) * min(1, lit * 1.25)) for j in range(3)) + (255,)
            quad = [L_[i], L_[i + 1], Rr[i + 1], Rr[i]]
            d.polygon([P(p) for p in quad], fill=col)
        d.line([P(p) for p in L_[2:] + Rr[::-1][:-2]], fill=(*shade(dark, .8)[:3], 255), width=max(1, int(.18 * S)))
        hl_strokes.append([pts[i] for i in range(3, 9)])
    pen.img.alpha_composite(lay)
    # kilau: goresan halus di tengah jumput + cincin kilap di puncak (cahaya dari atas)
    gl = Image.new("RGBA", pen.img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    for st in hl_strokes:
        g.line([P((p[0] - .5, p[1] - .2)) for p in st], fill=(*lite[:3], 120), width=max(1, int(.55 * S)))
    if not hat and view != "back":
        cx = x0 + ox * .5
        if flip: cx = 2 * x0 - cx
        g.arc([*pen.P((cx - R + 2.5, y0 - R + .2)), *pen.P((cx + R - 2.5, y0 + R - 4))], 240 if flip else 215, 325 if flip else 300,
              fill=(255, 248, 236, 55), width=max(1, int(.7 * S)))
    pen.img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(.35 * S)))
    # bayangan rambut jatuh di dahi (memberi volume)
    if view != "back" and not hat:
        sh = Image.new("RGBA", pen.img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).line([P(T((-9, yl + 1.6))), P(T((0, yl + .9))), P(T((9, yl + 1.6)))],
                                                                                    fill=(0, 0, 0, 90), width=max(1, int(1.3 * S)))
        pen.img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(.9 * S)))


def draw_character(pose: Pose, char: dict | str = "rg-main", px_per_unit: float = 9.0, ss: int = 2,
                   glow: bool = True, outfit_override: dict | None = None,
                   quality: str = "high") -> tuple[Image.Image, tuple[float, float]]:
    """Render satu frame karakter -> (RGBA, posisi pinggul piksel).

    quality="high": shading kain, lipatan, bayangan kontak. "draft": warna datar (pratinjau cepat).
    outfit.build: dewasa | ramping | kekar | remaja | anak | balita | lansia (atau dict skala).
    """
    if isinstance(char, str):
        char = resolve(char, outfit_override)
    with _Build(char["outfit"]) as bd:
        if char["outfit"].get("style") == "sinematik":      # penggambar gaya referensi brand (mantel berkibar, tepi emas)
            import cinematic
            return cinematic.draw(bd.adapt(pose), char, px_per_unit, ss, quality)
        return _draw_character(bd.adapt(pose), char, px_per_unit, ss, glow, quality)


PROP_KECIL = {None, "phone", "ponsel", "coffee", "teacup"}


def _draw_character(pose, char, px_per_unit, ss, glow, quality):
    o = char["outfit"]
    s = px_per_unit * ss
    cw, chh, oy = {"chariot": (300, 150, 96), "elephant": (260, 290, 226)}.get(pose.seat, (150, 140, 86))
    if pose.body_rot: cw, chh = max(cw, 250), max(chh, 165)          # terbaring atau terjatuh: kepala tidak terpotong tepi kanvas
    if CEPAT and not pose.seat and not pose.fx and not pose.body_rot and not pose.strings and {pose.prop_L, pose.prop_R, pose.prop_both} <= PROP_KECIL and (o.get("headwear") or {}).get("type") in (None, "rambut_lukis", "cap", "beanie") and not o.get("cape") and pose.root_dy < 24: cw, chh, oy = 104, 112, 62      # kanvas secukupnya: separuh piksel
    W, H = int(cw * s), int(chh * s)
    origin = (W / 2, oy * s)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pen = Pen(img, s, origin, hq=(quality != "draft"))
    sk = skeleton(pose)
    f = pose.facing
    rim = C(o.get("rim", (70, 58, 34)))
    pen.gc = (sk["hip"][0], sk["hip"][1] - 14)
    pen.bounce_rgb = tuple(min(255, int(c * 1.7)) for c in rim[:3])
    view = pose.view
    hip = sk["hip"]

    # aura
    for fx in pose.fx:
        if fx.startswith("aura"):
            col = (212, 167, 60) if fx == "aura_gold" else (200, 30, 30)
            if fx == "aura_gold" and o.get("accent"):
                col = tuple(C(o["accent"])[:3])
            aura = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ad = ImageDraw.Draw(aura)
            cx, cy = pen.P((hip[0], hip[1] - 12))
            r = 46 * s
            ad.ellipse([cx - r * 0.7, cy - r, cx + r * 0.7, cy + r * 0.9], fill=col + (90,))
            img.alpha_composite(aura.filter(ImageFilter.GaussianBlur(10 * s)))
    if pose.seat == "horse":
        draw_horse(pen, hip, f, pose.mount_phase, pose.mount_gait, pose.mount_style, rim)
    elif pose.seat == "chariot":
        draw_chariot(pen, hip, f, pose.mount_phase, pose.mount_gait, pose.mount_style, rim)
    elif pose.seat == "elephant":
        draw_elephant(pen, hip, f, pose.mount_phase, pose.mount_gait, pose.mount_style, rim)
    elif pose.seat:
        draw_seat(pen, pose.seat, hip, f)
    if "motion_lines" in pose.fx:
        for i in range(6):
            yy = hip[1] - 30 + i * 11
            x0 = hip[0] - f * (14 + (i % 2) * 6)
            pen.line([(x0, yy), (x0 - f * (18 + (i % 3) * 6), yy)], (240, 220, 170, 110), 0.6)

    hc = sk["head"]
    draw_garment_back(pen, sk, pose, o, rim)
    if view == "back":
        draw_legs(pen, sk, pose, o, rim)
        draw_body(pen, sk, pose, o, rim)
        draw_front_details(pen, sk, pose, o, rim)
        draw_kit(pen, sk, pose, o, rim)
        draw_vehicle_front(pen, sk, pose, rim)
        for arm in ("armL", "armR"):
            draw_arm(pen, sk, arm, pose, o, rim)
        draw_coat_drape(pen, sk, pose, o, rim, "over")
        draw_headwear(pen, hc, o, pose, rim, "back")
        pen.circle((hc[0] + 0.8, hc[1] - 0.8), HEAD_R + 0.55, C(o.get("head_rim") or (95, 80, 50)))
        pen.circle(hc, HEAD_R, INK)
        draw_hair(pen, hc, o, pose, rim)
        draw_headwear(pen, hc, o, pose, rim, "front")
    else:
        back_arm, front_arm = ("armL", "armR") if f > 0 else ("armR", "armL")
        dl = sk.get("dalam") or {}
        if len(dl) == 2:                 # lengan 3D: yang terjauh di belakang; di depan badan bila tangan maju
            back_arm, front_arm = sorted(dl, key=lambda a_: (dl[a_][0] + dl[a_][1] if view != "front" else dl[a_][1]))
            if view == "front" or dl[back_arm][1] > 1.5: pose = _dc_replace(pose, arm_over=True)
        if view == "side":
            draw_arm(pen, sk, back_arm, pose, o, shade(rim, 0.6))
        else:
            if not getattr(pose, "arm_over", False): draw_arm(pen, sk, back_arm, pose, o, rim)
        draw_legs(pen, sk, pose, o, rim)
        draw_body(pen, sk, pose, o, rim)
        draw_pattern(pen, sk, pose, o)
        draw_front_details(pen, sk, pose, o, rim)
        draw_kit(pen, sk, pose, o, rim)
        draw_vehicle_front(pen, sk, pose, rim)
        if o.get("coat_drape"):
            draw_coat_drape(pen, sk, pose, o, rim, "front")
            if view == "front":     # tampak depan: kedua lengan keluar dari bukaan mantel
                draw_arm(pen, sk, back_arm, pose, o, rim)
        if pen.hq:   # bayangan kepala di kerah + bayangan lengan depan pada badan
            pen.fx.blob((hc[0] + 0.8, sk["neck"][1] + 1.6), 7.8, 2.3, 150)
            pen.fx.flush(0.9)
            fa = sk[front_arm]
            pen.fold([(p[0] + 1.3, p[1] + 1.0) for p in fa], ARM_W + 0.4, 85)
            pen.fx.flush(1.0)
        # properti dua tangan / tangan
        hands = {"armL": sk["armL"][2], "armR": sk["armR"][2]}
        if pose.prop_L and f > 0:
            draw_prop(pen, pose.prop_L, hands["armL"], _fdir(sk, "armL"), f, rim)
        if getattr(pose, "arm_over", False) or "arms_front" in pose.fx:         # lengan belakang di depan badan (duduk, berdoa, melihat jam)
            draw_arm(pen, sk, back_arm, pose, o, rim)
        draw_arm(pen, sk, front_arm, pose, o, rim)
        if pose.prop_both:
            hl, hr = hands["armL"], hands["armR"]
            if pose.prop_both in ("rifle", "rifle_fire", "spear", "bamboo_spear", "crossbow", "dane_axe"):    # senjata panjang: sejajar garis kedua tangan
                a, b = (hr, hl) if abs(hl[0] - sk["hip"][0]) > abs(hr[0] - sk["hip"][0]) else (hl, hr)
                draw_prop(pen, pose.prop_both, a, math.atan2(b[1] - a[1], b[0] - a[0]), f, rim)
            else:
                mid = ((hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2)
                draw_prop(pen, pose.prop_both, mid, _fdir(sk, "armR"), f, rim)
        if pose.prop_L and f <= 0:          # menghadap kiri: tangan depan = armL
            draw_prop(pen, pose.prop_L, hands["armL"], _fdir(sk, "armL"), f, rim)
        if pose.prop_R:
            draw_prop(pen, pose.prop_R, hands["armR"], _fdir(sk, "armR"), f, rim)
        for ar_, pr_, fg_ in (("armL", pose.prop_L, getattr(pose, "fingers_L", None)), ("armR", pose.prop_R, getattr(pose, "fingers_R", None))):
            if pr_ in ("phone", "coffee", "teacup") and fg_: draw_grip(pen, hands[ar_], f, C(o.get("gloves", (12, 12, 15))), rim)
        draw_coat_drape(pen, sk, pose, o, rim, "cap")
        # kepala (digambar di lapisan sendiri lalu diputar bila miring)
        badan_ = img if abs(pose.miring) > .12 else None
        if badan_ is not None: img = pen.img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pen.d = ImageDraw.Draw(img)
        draw_headwear(pen, hc, o, pose, rim, "back")
        pen.circle((hc[0] - 0.8, hc[1] - 0.8), HEAD_R + 0.55, C(o.get("head_rim") or (95, 80, 50)))
        pen.circle(hc, HEAD_R, INK)
        if (o.get("headwear") or {}).get("type") not in ("hair_short", "hair_curly", "hair_swept") and not o.get("gaya") and not o.get("hair"):
            pen.ellipse((hc[0] - 6.5 + (f * 2 if view != "front" else 0), hc[1] - 7), 3.2, 1.92, fill=(255, 255, 255, 22))       # kilau dahi: dicampur di atas kepala (dulu melubangi alpha)
        expr = pose.expression
        ex = EXPRESSIONS.get(expr, EXPRESSIONS["netral"])
        eyes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        epen = Pen(eyes, s, origin)
        eye_rgb = C(o.get("eye_color", "white"))
        draw_face_hair(pen, hc, o, pose)
        extras, eye_col = draw_face(pen, epen, hc, pose, expr, view, f, eye_rgb, o.get("face"))
        dim = o.get("dim_eyes")
        if glow and not dim:
            bx0, by0 = pen.P((hc[0] - HEAD_R - 3, hc[1] - HEAD_R - 3))
            bx1, by1 = pen.P((hc[0] + HEAD_R + 3, hc[1] + HEAD_R + 3))
            box = (int(bx0), int(by0), int(bx1), int(by1))
            g = eyes.crop(box).filter(ImageFilter.GaussianBlur(1.6 * s * (1.6 if "eye_glow_red" in extras else 1)))
            a = np.asarray(g).copy()
            a[..., 3] = (a[..., 3] * (0.9 if "eye_glow_red" in extras else 0.55)).astype(np.uint8)
            img.alpha_composite(Image.fromarray(a), (box[0], box[1]))
        if dim:
            ea = np.asarray(eyes).copy()
            ea[..., 3] = (ea[..., 3] * 0.8).astype(np.uint8)
            eyes = Image.fromarray(ea)
        img.alpha_composite(eyes)
        for arm in ("armL", "armR"):         # tangan menyentuh wajah (tepuk dahi, menangis, telepon) -> di DEPAN kepala
            hx, hy = sk[arm][2]
            face_side = view == "front" or (hx - hc[0]) * f > -HEAD_R * 0.2     # 3/4: hanya di sisi wajah
            if math.hypot(hx - hc[0], hy - hc[1]) < HEAD_R * 0.92 and hy < hc[1] + HEAD_R * 0.6 and face_side:
                draw_arm(pen, sk, arm, pose, o, rim)
        if "shadow" in extras:   # bayangan dramatis di dahi (misterius/licik/dominan)
            shd = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            Pen(shd, s, origin).d.chord([*pen.P((hc[0] - HEAD_R, hc[1] - HEAD_R)),
                                         *pen.P((hc[0] + HEAD_R, hc[1] + HEAD_R * 0.95))], 180, 360, fill=(0, 0, 0, 150))
            img.alpha_composite(shd.filter(ImageFilter.GaussianBlur(0.8 * s)))
        draw_hair(pen, hc, o, pose, rim)
        if o.get("headwear", {}).get("type") not in CLOSED_HELMS:
            draw_eyewear(pen, hc, o, pose)
        draw_headwear(pen, hc, o, pose, rim, "front")
        if badan_ is not None:
            q0, q1 = pen.P((hc[0] - HEAD_R - 12, hc[1] - HEAD_R - 14)), pen.P((hc[0] + HEAD_R + 12, hc[1] + HEAD_R + 12)); kt_ = (max(0, int(q0[0])), max(0, int(q0[1])), min(W, int(q1[0])), min(H, int(q1[1]))); ph_ = pen.P((hc[0], hc[1] + HEAD_R * .75))
            kp_ = np.asarray(img.crop(kt_)).astype(np.float32); kp_[..., :3] *= kp_[..., 3:] / 255; import cv2 as _cv
            kp_ = _cv.warpAffine(kp_, _cv.getRotationMatrix2D((ph_[0] - kt_[0], ph_[1] - kt_[1]), -pose.miring, 1), (kp_.shape[1], kp_.shape[0]), flags=_cv.INTER_LINEAR); kp_[..., :3] *= 255 / np.maximum(kp_[..., 3:], 1)
            img = pen.img = badan_; pen.d = ImageDraw.Draw(img); img.alpha_composite(Image.fromarray(kp_.clip(0, 255).astype(np.uint8)), kt_[:2])
        if o.get("gaya") or sk.get("dalam"):           # tangan menyentuh wajah/kacamata: selalu di depan
            for arm in ("armL", "armR"):
                hx, hy = sk[arm][2]
                if math.hypot(hx - hc[0], hy - hc[1]) < HEAD_R * (1.45 if (pose.prop_L if arm == "armL" else pose.prop_R) else 1.05) and (sk.get("dalam") or {}).get(arm, (0, 0))[1] > 0:
                    draw_arm(pen, sk, arm, pose, o, rim); pr_ = pose.prop_L if arm == "armL" else pose.prop_R
                    if pr_: draw_prop(pen, pr_, sk[arm][2], _fdir(sk, arm), f, rim)
        if (o.get("headwear") or {}).get("type"):      # tangan menyentuh topi (angkat topi, garuk kepala) -> di depan topi
            for arm in ("armL", "armR"):
                hx, hy = sk[arm][2]
                if hy < hc[1] - HEAD_R * 0.5 and abs(hx - hc[0]) < HEAD_R * 1.35:
                    draw_arm(pen, sk, arm, pose, o, rim)
        if o.get("headwear", {}).get("type") in CLOSED_HELMS:   # celah visor memperlihatkan mata
            img.alpha_composite(eyes.crop((0, int(pen.P((0, hc[1] - 3))[1]), W, int(pen.P((0, hc[1] + 3.5))[1]))),
                                (0, int(pen.P((0, hc[1] - 3))[1])))
        draw_extras(pen, hc, extras)
    if "clash" in pose.fx:              # percikan benturan logam di ujung senjata
        hx, hy = sk["armR"][2]
        cxy = (hx + f * 14, hy - 4)
        for i in range(10):
            a = i * math.pi / 5 + 0.3
            r = 7.5 if i % 2 == 0 else 3.0
            pen.line([cxy, (cxy[0] + math.cos(a) * r, cxy[1] + math.sin(a) * r)], (255, 214, 120, 235), 0.55)
        pen.circle(cxy, 1.4, fill=(255, 250, 220, 255))
    if pose.strings:
        for arm in ("armL", "armR"):
            x, y = pen.P(sk[arm][2])
            for k in (-1, 1):
                pen.d.line([(x + k * 6 * ss, y), (x + k * 7 * s, H)], fill=(230, 200, 120, 140), width=max(1, ss))

    if pose.body_rot:
        foot = (origin[0] + hip[0] * s, origin[1] + (hip[1] + FOOT_Y) * s)
        img = img.rotate(pose.body_rot, resample=Image.BICUBIC, center=foot)
    out = img.reduce(ss) if CEPAT and W % ss == 0 and H % ss == 0 else img.resize((W // ss, H // ss), Image.LANCZOS)
    pen.fx = None          # putus siklus Pen<->SoftFX agar kanvas besar langsung dibebaskan
    return out, (origin[0] / ss, origin[1] / ss)


def ground_offset(px_per_unit: float) -> float:
    """Jarak piksel dari titik pinggul ke telapak kaki (berdiri)."""
    return FOOT_Y * px_per_unit


# ------------------------------------------------------------- gaya rambut & busana teman-teman Genesis (gaya_pria.py)
import sys as _sys  # noqa: E402
_sys.modules.setdefault("character", _sys.modules[__name__])
import gaya_pria as _gaya_pria  # noqa: E402
_gaya_pria.install()
