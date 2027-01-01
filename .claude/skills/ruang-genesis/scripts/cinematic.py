"""RUANG GENESIS — penggambar karakter SINEMATIK (outfit.style: sinematik).

Meniru gambar referensi brand: siluet gelap bervolume, mantel panjang berkibar berlist emas, cahaya tepi emas dari
belakang, mata besar tajam. Memakai kerangka & pose yang sama (animate.skeleton) sehingga semua aksi/ekspresi berlaku.
Kunci outfit: garment (mantel | gaun | jas | jubah), coat, inner, shirt, tie, pants, trim, scarf, cape, hair, beard, hijab,
collar, emblem, rim_light, cane.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import character as CH
from animate import skeleton

GOLD = (226, 178, 84)


def _c(v, d=None):
    return CH.C(v)[:3] if v is not None else d


def _cat(pts, closed=True, n=7):
    """Kurva Catmull-Rom lewat semua titik (siluet halus, bukan poligon patah)."""
    m = len(pts)
    out = []
    for i in range(m if closed else m - 1):
        g = (lambda k: pts[k % m]) if closed else (lambda k: pts[min(max(k, 0), m - 1)])
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    if not closed:
        out.append(pts[-1])
    return out


def _tube(path, widths, n=6):
    """Poligon tabung meruncing sepanjang lintasan."""
    q = _cat(path, False, n)
    L, R = [], []
    for i, p in enumerate(q):
        a, b = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dx, dy) or 1
        u = i / (len(q) - 1) * (len(widths) - 1)
        j = min(int(u), len(widths) - 2)
        w = widths[j] + (widths[j + 1] - widths[j]) * (u - j)
        L.append((p[0] - dy / k * w / 2, p[1] + dx / k * w / 2))
        R.append((p[0] + dy / k * w / 2, p[1] - dx / k * w / 2))
    return L + R[::-1]


class Kanvas:
    def __init__(self, W, H, s, origin, light, hq):
        self.img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.s, self.o, self.light, self.hq = s, origin, light, hq

    def P(self, p):
        return (self.o[0] + p[0] * self.s, self.o[1] + p[1] * self.s)

    def part(self, pts, col, folds=(), rim=1.0, back=0.35, top=1.35, bot=0.62, spill=0.34):
        """Satu lapisan busana: warna + gradasi cahaya atas-bawah + lipatan + cahaya tepi emas (kanan) & redup (kiri)."""
        s = self.s
        q = [self.P(p) for p in pts]
        xs, ys = [p[0] for p in q], [p[1] for p in q]
        pad = int(4 * s)
        x0, y0 = max(0, int(min(xs)) - pad), max(0, int(min(ys)) - pad)
        x1, y1 = min(self.img.width, int(max(xs)) + pad), min(self.img.height, int(max(ys)) + pad)
        if x1 - x0 < 3 or y1 - y0 < 3:
            return
        w, h = x1 - x0, y1 - y0
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in q], fill=255)
        a = np.asarray(m, np.float32) / 255

        def edge(dx, dy, r):
            o = ImageChops.offset(m, int(-dx * s), int(-dy * s)).filter(ImageFilter.GaussianBlur(r * s))
            return a * (1 - np.asarray(o, np.float32) / 255)
        e1 = edge(-0.55, 0.35, 0.32)                          # garis tepi tajam sisi cahaya (kanan-atas)
        e2 = edge(-2.0, 1.0, 1.9)                             # limpahan lembut
        e3 = edge(0.5, 0.15, 0.35)                            # tepi kiri redup
        g = np.linspace(top, bot, h, dtype=np.float32)[:, None]
        f = np.ones((h, w), np.float32)
        if folds:
            fm = Image.new("L", (w, h), 128)
            fd = ImageDraw.Draw(fm)
            for ln, wd, v in folds:                           # v<0 lipatan gelap, v>0 punggung kain terang
                fd.line([(self.P(p)[0] - x0, self.P(p)[1] - y0) for p in _cat(ln, False, 6)], fill=int(128 + v),
                        width=max(1, int(wd * s)), joint="curve")
            f = 1 + (np.asarray(fm.filter(ImageFilter.GaussianBlur(0.55 * s)), np.float32) - 128) / 128 * 1.5
        base = np.array(col, np.float32)[None, None] * (g * np.clip(f, 0.2, 2.4))[..., None]
        L = np.array(self.light, np.float32)
        out = base + L * ((e1 * 0.95 + e2 * spill) * rim)[..., None] + np.array((112, 122, 150), np.float32) * (e3 * back)[..., None]
        arr = np.dstack([np.clip(out, 0, 255), a * 255]).astype(np.uint8)
        self.img.alpha_composite(Image.fromarray(arr, "RGBA"), (x0, y0))

    def trim(self, line, col=GOLD, w=0.55, smooth=True):
        q = [self.P(p) for p in (_cat(line, False, 6) if smooth else line)]
        d = ImageDraw.Draw(self.img)
        d.line(q, fill=tuple(int(c * 0.55) for c in col) + (255,), width=max(2, int(w * 1.5 * self.s)), joint="curve")
        d.line([(x + 0.1 * self.s, y - 0.08 * self.s) for x, y in q], fill=tuple(col) + (255,), width=max(1, int(w * self.s)), joint="curve")


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def draw(pose, char, px_per_unit, ss, quality):
    o = char["outfit"]
    s = px_per_unit * ss
    W, H = int(150 * s), int(140 * s)
    org = (W / 2, 86 * s)
    k = Kanvas(W, H, s, org, _c(o.get("rim_light"), (255, 196, 112)), quality != "draft")
    sk = skeleton(pose)
    f, view = pose.facing, pose.view
    hip, neck, kx = sk["hip"], sk["neck"], sk["kx"]
    lean = pose.lean
    kk = max(0.62, kx)                                         # lebar badan menurut sudut pandang
    T = CH.TORSO / 25.0                                       # skala build (anak/remaja)
    leg = (CH.FOOT_Y) / 36.5
    side = -f                                                  # angin bertiup ke belakang arah hadap
    wind = pose.coat_wind * 0.9 + side * 1.4
    ph = pose.coat_wind * 1.7
    coat, inner = _c(o.get("coat"), (24, 23, 29)), _c(o.get("inner"), (30, 29, 36))
    trim = _c(o.get("trim"), GOLD) if o.get("trim", True) else None
    pants = _c(o.get("pants"), (21, 21, 26))
    gar = o.get("garment", "mantel")
    B = lambda x, y: CH.rot((hip[0] + x * kk, hip[1] + y), -lean, hip)
    shY = -CH.TORSO
    sw = 9.6 * (0.55 + 0.45 * T)
    hc = sk["head"]
    seated = bool(pose.seat)

    pen = CH.Pen(k.img, s, org, hq=k.hq)
    pen.gc = (hip[0], hip[1] - 14)
    if seated and pose.seat in ("chair", "throne"):
        CH.draw_seat(pen, pose.seat, hip, f)
    if "motion_lines" in pose.fx:
        for i in range(6):
            yy = hip[1] - 30 + i * 11
            pen.line([(hip[0] - f * (16 + (i % 2) * 6), yy), (hip[0] - f * (34 + (i % 3) * 6), yy)], (240, 220, 170, 90), 0.5)

    # ---------- syal: ekor berkibar di belakang badan
    scarf = _c(o.get("scarf")) if o.get("scarf") else None

    def scarf_tail(n0, ln, dy, w0, seed):
        pts = []
        for i in range(7):
            u = i / 6
            pts.append((n0[0] + side * ln * u, n0[1] + dy * u * u + math.sin(ph + u * 5.2 + seed) * 2.3 * u))
        return _tube(pts, [w0, w0 * 1.15, w0 * 1.3, w0 * 1.1], 5)

    # ---------- mantel/jubah belakang (kibaran besar)
    if gar in ("mantel", "jubah") and not seated:
        L = (31 if gar == "jubah" else 27) * leg
        fl = 5.5 + pose.coat_flare * 0.8
        n = 7
        hem = []
        for i in range(n):
            u = i / (n - 1)                                    # kiri -> kanan
            x = (-1 + 2 * u) * (sw + fl) * (0.6 + 0.4 * kk) + wind * 3.2 * (0.7 + 0.5 * abs(u - (0 if side > 0 else 1)))
            hem.append((hip[0] + x + side * 2.5, hip[1] + L - abs(math.sin(ph * 0.7 + i * 1.7)) * 2.2 - (3.2 if (u < 0.2 if side < 0 else u > 0.8) else 0)))
        a, b = B(-sw + 0.5, shY + 1), B(sw - 0.5, shY + 1)
        body = [a, _lerp(a, hem[0], 0.45), *hem, _lerp(b, hem[-1], 0.45), b]
        back = tuple(int(c * 0.72) for c in (_c(o.get("lining")) or coat))
        fo = []
        for i in range(1, n - 1):
            tp = _lerp(a, b, i / (n - 1))
            fo.append(([_lerp(tp, hem[i], 0.35), _lerp(tp, hem[i], 0.7), hem[i]], 1.9, -62 if i % 2 else 48))
        k.part(_cat(body), back, fo, rim=1.0, back=0.5, top=1.0, bot=0.8)
        if trim:
            k.trim(hem, trim, 0.5)
    if scarf:
        nk = B(side * 2.0, shY - 0.5)
        k.part(scarf_tail(nk, 24 * (0.6 + 0.4 * T), 5, 4.4, 0.0), tuple(int(c * 0.8) for c in scarf), rim=0.8, top=1.1, bot=0.8)

    # ---------- rambut panjang di belakang
    hair = o.get("hair") or {}
    HR = CH.HEAD_R * 0.9
    hx, hy = hc[0], hc[1] + CH.HEAD_R * 0.1 + 0.6
    hcol = _c(hair.get("color"), (34, 26, 24)) if hair else None
    if hair.get("type") == "panjang":
        pts = [(hx - HR * 0.95, hy - HR * 0.4)]
        for i in range(1, 6):
            u = i / 5
            pts.append((hx - HR * (1.02 + 0.12 * math.sin(u * 5)) + side * (7 * u * u + math.sin(ph + u * 4) * 1.6 * u) - (1.5 * u), hy + u * 27 * (0.55 + 0.45 * T)))
        for i in range(5, 0, -1):
            u = i / 5
            pts.append((hx + HR * (0.98 + 0.1 * math.sin(u * 5 + 1)) + side * (7 * u * u + math.sin(ph + u * 4 + 0.6) * 1.6 * u), hy + u * 25 * (0.55 + 0.45 * T)))
        pts.append((hx + HR * 0.95, hy - HR * 0.4))
        fo = [([(hx + q * HR, hy), (hx + q * HR + side * 2, hy + 12), (hx + q * HR + side * 6, hy + 23)], 1.2, v) for q, v in
              ((-0.7, -55), (-0.35, 60), (0.05, -50), (0.4, 65), (0.75, -45))]
        k.part(_cat(pts), hcol, fo, rim=1.0, back=0.5)
    if o.get("hijab"):
        hj = _c(o["hijab"])
        pts = [(hx - HR * 1.05, hy), (hx - HR * 1.1 + side * 1, hy + HR * 1.2), (hx - 8 + side * 4, hy + HR * 2.0), (hx + side * 6, hy + HR * 2.25 + math.sin(ph)),
               (hx + 8 + side * 4, hy + HR * 1.95), (hx + HR * 1.1, hy + HR * 1.2), (hx + HR * 1.05, hy)]
        k.part(_cat(pts), tuple(int(c * 0.75) for c in hj), rim=0.8)

    # ---------- lengan belakang (tampak samping)
    LW = 1.0 if T > 0.9 else 0.72 + 0.28 * T
    sleeve = _c(o.get("sleeve"), tuple(min(255, int(c * 1.04)) for c in (coat if gar in ("mantel", "jubah", "jas", "kemeja", "kaos") else inner)))

    def arm(name, rim=1.0):
        sh, el, hd = sk[name]
        sgn = -1 if name == "armL" else 1
        sh = (sh[0] - sgn * 0.6 * kk, sh[1] + 0.5)
        w = [3.6 * LW, 5.9 * LW, 5.5 * LW, 5.0 * LW, 4.7 * LW, 4.5 * LW]
        dx, dy = hd[0] - el[0], hd[1] - el[1]
        q = math.hypot(dx, dy) or 1
        wr = (hd[0] - dx / q * 1.6, hd[1] - dy / q * 1.6)
        fold = [([(el[0] - 1.6, el[1] - 1.8), (el[0] + 1.4, el[1] - 0.4)], 0.8, -55), ([(el[0] - 1.3, el[1] + 0.8), (el[0] + 1.6, el[1] + 1.4)], 0.7, 50),
                ([_lerp(sh, el, 0.15), _lerp(sh, el, 0.75)], 1.2, 26)]
        # tangan bersarung: telapak + ibu jari
        ang = math.atan2(dy, dx)
        hr = 2.7 * (0.7 + 0.3 * LW)
        glove = _c(o.get("gloves"), (17, 17, 21))
        pal = [(hd[0] + math.cos(ang + t) * hr * (1.18 if abs(math.sin(t)) < 0.5 else 0.95), hd[1] + math.sin(ang + t) * hr) for t in
               [i * math.pi / 5 for i in range(10)]]
        th = ang + (-1.0 if (sgn * math.cos(ang - math.pi / 2) if False else sgn) > 0 else 1.0)
        k.part(_tube([(hd[0], hd[1]), (hd[0] + math.cos(th) * hr * 0.9, hd[1] + math.sin(th) * hr * 0.9), (hd[0] + math.cos(ang + (th - ang) * 0.6) * hr * 1.5, hd[1] + math.sin(ang + (th - ang) * 0.6) * hr * 1.5)],
                     [1.7, 1.5, 1.0], 4), glove, rim=rim * 0.8)
        k.part(_cat(pal), glove, spill=0.12, folds=[([(hd[0] - 0.6, hd[1] + 0.4), (hd[0] + math.cos(ang) * hr, hd[1] + math.sin(ang) * hr)], 0.35, -50)], rim=rim * 0.9)
        k.part(_tube([(sh[0] - sgn * 0.8, sh[1] - 1.6), (sh[0], sh[1] + 0.9), _lerp(sh, el, 0.55), el, _lerp(el, wr, 0.5), wr], w, 6), sleeve, fold, rim=rim, top=1.25, bot=0.85, spill=0.13)
        if o.get("shirt") and gar != "gaun":
            c1, c2 = _lerp(el, wr, 0.97), wr
            k.part(_tube([c1, (c2[0] + dx / q * 0.7, c2[1] + dy / q * 0.7)], [3.9 * LW, 3.7 * LW], 3), _c(o["shirt"]), rim=0.3, top=1.0, bot=0.9)
        if trim:
            cu = _lerp(el, wr, 0.86)
            nx, ny = -dy / q * 2.3 * LW, dx / q * 2.3 * LW
            k.trim([(cu[0] - nx, cu[1] - ny), (cu[0] + nx, cu[1] + ny)], trim, 0.5, False)
    ba, fa = ("armL", "armR") if f > 0 else ("armR", "armL")
    if view == "side":
        arm(ba, 0.5)

    # ---------- kaki
    dress = gar == "gaun"
    if not dress:
        order = ("legL", "legR") if f > 0 else ("legR", "legL")
        for i, nm in enumerate(order):
            h0, kn, ft = sk[nm]
            fo = [([(kn[0] - 1.8, kn[1] - 0.6), (kn[0] + 1.7, kn[1] + 0.3)], 0.8, -50), ([_lerp(h0, kn, 0.1), kn, _lerp(kn, ft, 0.9)], 0.9, 34)]
            # sepatu bot
            d_ = (1 if nm == "legR" else -1) if view in ("front", "back") else f
            ln = 5.6 if view != "front" else 4.2
            sole = ft[1] + 1.7
            shoe = [(ft[0] - d_ * 2.4, ft[1] - 3.4), (ft[0] + d_ * 1.9, ft[1] - 3.2), (ft[0] + d_ * (ln * 0.62), ft[1] - 0.9), (ft[0] + d_ * ln, ft[1] + 0.4),
                    (ft[0] + d_ * ln, sole), (ft[0] - d_ * 2.7, sole)]
            toe = [(ft[0] - d_ * 2.4, ft[1] - 3.4), (ft[0] + d_ * 1.7, ft[1] - 3.3), (ft[0] + d_ * ln * 0.55, ft[1] - 1.3), (ft[0] + d_ * ln * 0.92, ft[1] - 0.5), (ft[0] + d_ * (ln + 0.5), ft[1] + 0.8), (ft[0] + d_ * ln, sole - 0.1)]
            k.part(_cat(toe, False, 5) + [(ft[0] - d_ * 2.6, sole)], (15, 14, 17), rim=0.9, spill=0.12)
            k.part([(ft[0] - d_ * 2.8, sole - 0.45), (ft[0] + d_ * (ln + 0.3), sole - 0.45), (ft[0] + d_ * (ln + 0.2), sole + 0.35), (ft[0] - d_ * 2.8, sole + 0.35)], (58, 46, 30), rim=0.5)
            k.part(_tube([h0, _lerp(h0, kn, 0.55), kn, _lerp(kn, ft, 0.5), (ft[0], ft[1] - 1.6)], [6.6 * LW, 5.8 * LW, 4.8 * LW, 4.6 * LW, 4.3 * LW], 6), pants, fo,
                   rim=0.9 if i else 0.6, top=1.1, bot=0.95, spill=0.14)

    # ---------- badan
    waist, hipw = (5.2, 6.4) if dress else (6.6, 7.2)
    ww = 0.55 + 0.45 * T
    tor = [B(-3.0, shY - 1.2), B(-sw * 0.82, shY + 0.6), B(-sw, shY + 3.2), B(-(waist + 1.6) * ww, shY * 0.55), B(-waist * ww, shY * 0.22), B(-hipw * ww, 1.5),
           B(hipw * ww, 1.5), B(waist * ww, shY * 0.22), B((waist + 1.6) * ww, shY * 0.55), B(sw, shY + 3.2), B(sw * 0.82, shY + 0.6), B(3.0, shY - 1.2)]
    k.part(_cat(tor), inner if not dress else _c(o.get("dress"), coat), [([B(-2.5, shY * 0.35), B(2.6, shY * 0.25)], 0.9, -34)], top=1.35, bot=0.8)
    if dress:
        dc = _c(o.get("dress"), coat)
        L = 34.0 * leg
        n = 7
        hem = []
        for i in range(n):
            u = i / (n - 1)
            hem.append((hip[0] + (-1 + 2 * u) * 13.5 * ww + side * (2.0 + 3.5 * (1 - u if side < 0 else u)) + wind * 1.1, hip[1] + L + math.sin(ph + i * 1.3) * 0.7 - (1.4 if i in (0, n - 1) else 0)))
        a, b = B(-waist * ww, shY * 0.22), B(waist * ww, shY * 0.22)
        fo = [([_lerp(a, b, i / (n - 1)), _lerp(_lerp(a, b, i / (n - 1)), hem[i], 0.5), hem[i]], 1.7, -58 if i % 2 else 52) for i in range(1, n - 1)]
        k.part(_cat([a, _lerp((a[0] - 3.4 * ww, a[1] + 5), hem[0], 0.35), *hem, _lerp((b[0] + 3.4 * ww, b[1] + 5), hem[-1], 0.35), b]), dc, fo, top=1.3, bot=0.75)
        if trim:
            k.trim(hem, trim, 0.7)
            k.trim([a, _lerp(a, b, 0.5), b], trim, 0.9)
            k.trim([B(-4.6, shY + 0.4), B(0, shY + 5.2), B(4.6, shY + 0.4)], trim, 0.5)
    if o.get("sarung") and not seated:                     # sarung kotak-kotak sampai mata kaki
        sc = _c(o["sarung"])
        a, b = B(-(waist + 0.6) * ww, -2.0), B((waist + 0.6) * ww, -2.0)
        fL, fR = sk["legL"][2], sk["legR"][2]
        yb = max(fL[1], fR[1]) - 3.6
        xl, xr = min(fL[0], fR[0]) - 4.2, max(fL[0], fR[0]) + 4.2
        q = _cat([a, (min(a[0], xl) - 1.4, (a[1] + yb) / 2), (xl, yb), ((xl + xr) / 2, yb + 1.0), (xr, yb), (max(b[0], xr) + 1.4, (b[1] + yb) / 2), b])
        k.part(q, sc, [([_lerp(a, b, 0.42), ((xl + xr) / 2 - 1.0, yb)], 1.9, -58), ([_lerp(a, b, 0.62), ((xl + xr) / 2 + 2.4, yb)], 1.4, 50)], top=1.25, bot=0.75)
        lay = Image.new("RGBA", k.img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        for i in range(1, 7):
            u = i / 7
            ld.line([k.P(_lerp(a, b, u)), k.P((xl + (xr - xl) * u, yb))], fill=(235, 220, 190, 80), width=max(1, int(0.5 * s)))
        for i in range(1, 9):
            yy = a[1] + (yb - a[1]) * i / 9
            ld.line([k.P((xl - 3, yy)), k.P((xr + 3, yy))], fill=(235, 220, 190, 70), width=max(1, int(0.5 * s)))
        mk = Image.new("L", k.img.size, 0)
        ImageDraw.Draw(mk).polygon([k.P(z) for z in q], fill=255)
        k.img.paste(Image.alpha_composite(k.img, lay), (0, 0), mk)
    fx = (2.0 if view == "three_quarter" else 3.6 if view == "side" else 0.0) * f / max(kk, 0.5) * 0.8
    if not dress and view != "back":
        V = 0.60 if gar != "jubah" else 0.3
        if o.get("shirt"):
            k.part([B(-3.2 + fx, shY - 0.8), B(3.2 + fx, shY - 0.8), B(0.5 + fx, shY * (1 - V))], _c(o["shirt"]), rim=0.15, back=0.1, top=1.0, bot=0.8)
            if o.get("tie"):
                k.part([B(-0.95 + fx, shY - 0.2), B(0.95 + fx, shY - 0.2), B(0.6 + fx, shY + 1.6), B(1.15 + fx, shY * 0.55), B(fx, shY * 0.44), B(-1.15 + fx, shY * 0.55),
                        B(-0.6 + fx, shY + 1.6)], _c(o["tie"]), rim=0.35)
        if gar in ("kemeja", "kaos"):                       # kemeja/kaos: badan tertutup, ujung lurus, kancing, motif
            hem = 5.0 if not seated else 2.0
            q = [B(-3.4 + fx * 0.5, shY - 1.0), B(-sw * 0.84, shY + 0.5), B(-sw - 0.2, shY + 3.2), B(-(waist + 2.2) * ww, shY * 0.5), B(-(waist + 1.6) * ww, 0), B(-(hipw + 1.0) * ww, hem),
                 B(0, hem + 0.8), B((hipw + 1.0) * ww, hem), B((waist + 1.6) * ww, 0), B((waist + 2.2) * ww, shY * 0.5), B(sw + 0.2, shY + 3.2), B(sw * 0.84, shY + 0.5), B(3.4 + fx * 0.5, shY - 1.0)]
            q = _cat(q)
            k.part(q, coat, [([B(-6 * ww, shY * 0.55), B(-3, shY * 0.2), B(-5 * ww, hem)], 1.1, -44), ([B(6 * ww, shY * 0.5), B(4, shY * 0.15), B(5.4 * ww, hem)], 1.1, 40),
                             ([B(-3, shY * 0.3), B(3.2, shY * 0.22)], 0.8, -30)], top=1.35, bot=0.78)
            if o.get("motif"):
                mc = _c(o["motif"])
                lay = Image.new("RGBA", k.img.size, (0, 0, 0, 0))
                ld = ImageDraw.Draw(lay)
                for r_ in range(9):
                    for c_ in range(-4, 5):
                        x_, y_ = (c_ + 0.5 * (r_ % 2)) * 3.0 * ww + fx * 0.4, shY + 2.2 + r_ * 3.3
                        z = [k.P(B(x_ + u, y_ + v)) for u, v in ((0, -1.15), (0.85 * ww, 0), (0, 1.15), (-0.85 * ww, 0))]
                        ld.polygon(z, outline=(*mc, 190))
                        e_ = k.P(B(x_, y_))
                        ld.ellipse([e_[0] - 0.3 * s, e_[1] - 0.3 * s, e_[0] + 0.3 * s, e_[1] + 0.3 * s], fill=(*mc, 200))
                mk = Image.new("L", k.img.size, 0)
                ImageDraw.Draw(mk).polygon([k.P(z) for z in q], fill=255)
                k.img.paste(Image.alpha_composite(k.img, lay), (0, 0), mk)
            if gar == "kemeja":
                k.part([B(-0.9 + fx, shY + 2.4), B(0.9 + fx, shY + 2.4), B(0.9 + fx * 0.6, hem), B(-0.9 + fx * 0.6, hem)], tuple(min(255, int(c * 1.12)) for c in coat), rim=0.3, back=0.2)
                for sg in (-1, 1):
                    k.part([B(sg * 0.2 + fx, shY + 2.8), B(sg * 3.4 + fx, shY - 1.2), B(sg * 5.4 + fx * 0.7, shY + 1.8), B(sg * 3.0 + fx, shY + 4.4)], tuple(min(255, int(c * 1.25) + 6) for c in coat), rim=0.7)
                for i in range(5):
                    c0_ = k.P(B(fx * (1 - i * 0.08), shY * (0.72 - i * 0.19)))
                    ImageDraw.Draw(k.img).ellipse([c0_[0] - 0.42 * s, c0_[1] - 0.42 * s, c0_[0] + 0.42 * s, c0_[1] + 0.42 * s], fill=(232, 222, 200, 235))
            else:
                k.part(_cat([B(-3.6 + fx, shY - 0.9), B(fx, shY + 2.6), B(3.6 + fx, shY - 0.9), B(2.8 + fx, shY - 1.4), B(fx, shY + 1.4), B(-2.8 + fx, shY - 1.4)]), tuple(int(c * 0.7) for c in coat), rim=0.3)
        # panel mantel terbuka + kerah
        if gar in ("mantel", "jubah", "jas"):
            L = {"jas": 3.0, "mantel": 21.0, "jubah": 25.0}[gar] * leg
            if seated:
                L = min(L, 7)
            for sg in (-1, 1):
                sway = wind * (1.0 if L > 5 else 0) + (side * 1.8 if L > 5 else 0)
                ox = 2.0 if gar == "mantel" else 0.7
                top_in, chest = B(sg * 3.3 + fx, shY - 0.8), B(sg * (1.3 + ox * 0.4) + fx, shY * 0.42)
                w_in = B(sg * (1.1 + ox * 0.5) + fx, -1.0)
                h_in = (hip[0] + sg * (4.2 if gar != "jas" else 2.0) * kk + fx * 0.4 + sway, hip[1] + L * (1.0 if gar != "jas" else 1.25))
                h_out = (hip[0] + sg * (12.8 if gar != "jas" else 7.7) * (0.5 + 0.5 * ww) * kk + sway * 1.5, hip[1] + L - 1.2 - abs(math.sin(ph + sg)) * 0.8)
                w_out = B(sg * (waist + 0.9) * ww, shY * 0.22)
                out = [top_in, B(sg * sw * 0.8, shY + 0.4), B(sg * (sw + 0.25), shY + 3.2), B(sg * (waist + 2.4) * ww, shY * 0.55), w_out]
                q = _cat(out, False, 6) + _cat([w_out, _lerp(w_out, h_out, 0.5), h_out], False, 6)[1:]
                q += _cat([h_out, _lerp(h_out, h_in, 0.5), h_in], False, 4)[1:] + _cat([h_in, _lerp(h_in, w_in, 0.5), w_in, chest, top_in], False, 6)[1:]
                fo = [([_lerp(w_out, w_in, 0.35), _lerp(h_out, h_in, 0.35)], 1.6, -56), ([_lerp(w_out, w_in, 0.65), _lerp(h_out, h_in, 0.62)], 1.6, 46),
                      ([B(sg * 6.5 * ww, shY * 0.7), B(sg * 4.5 * ww, shY * 0.3)], 0.9, -34)] if gar != "jas" else [([B(sg * 6 * ww, shY * 0.6), B(sg * 3.4, shY * 0.25)], 0.9, -40)]
                k.part(q, coat, fo, rim=1.0 if sg > 0 else 0.8, top=1.45, bot=0.72)
                if trim:
                    k.trim([chest, w_in, _lerp(w_in, h_in, 0.5), h_in], trim, 0.55)
                    if L > 5:
                        k.trim([h_in, _lerp(h_in, h_out, 0.5), h_out], trim, 0.55)
                # kerah (lapel)
                lp = [top_in, B(sg * 6.2 * (0.6 + 0.4 * ww) + fx * 0.6, shY + 3.6), B(sg * 4.6 * (0.6 + 0.4 * ww) + fx * 0.8, shY + 5.2), B(sg * 5.3 * (0.6 + 0.4 * ww) + fx * 0.8, shY + 6.4), chest]
                k.part(lp, tuple(min(255, int(c * 1.3) + 4) for c in coat), rim=0.7)
                if trim:
                    k.trim(lp[1:], trim, 0.4, False)
            if o.get("buttons", True) and gar != "jubah" and trim:
                for i in range(3):
                    p = k.P(B(fx, shY * (0.36 - i * 0.12)))
                    r = 0.42 * s
                    ImageDraw.Draw(k.img).ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=trim + (255,))
            if o.get("bef"):                              # bef putih toga hakim/advokat
                for sg in (-1, 1):
                    k.part([B(sg * 0.15 + fx, shY + 0.4), B(sg * 2.1 + fx, shY + 0.2), B(sg * 3.0 + fx, shY + 9.4), B(sg * 0.3 + fx, shY + 9.8)], (240, 238, 232), rim=0.4, back=0.4, top=1.05, bot=0.85)
            if o.get("emblem"):
                pen.text(B(-5.6 * ww + fx * 0.5, shY * 0.62), "RG", 2.6, (trim or GOLD) + (255,))
    # ---------- kerah tinggi / syal melingkar
    if o.get("collar") and not dress:
        for sg in (-1, 1):
            k.part(_cat([B(sg * 2.6, shY + 1.5), B(sg * 6.4, shY + 0.6), B(sg * 7.6, shY - 4.6), B(sg * 4.2, shY - 2.2)]), coat, rim=1.0)
            if trim:
                k.trim([B(sg * 6.4, shY + 0.6), B(sg * 7.6, shY - 4.6), B(sg * 4.2, shY - 2.2)], trim, 0.45)

    # ---------- lengan depan + properti
    hands = {"armL": sk["armL"][2], "armR": sk["armR"][2]}
    rimc = (120, 92, 46, 255)
    if view != "side":
        arm(ba)
    if pose.prop_L:
        CH.draw_prop(pen, pose.prop_L, hands["armL"], CH._fdir(sk, "armL"), f, rimc)
    arm(fa)
    if pose.prop_both and pose.prop_both != "press_camera":
        a, b = hands["armL"], hands["armR"]
        CH.draw_prop(pen, pose.prop_both, _lerp(a, b, 0.5), CH._fdir(sk, "armR"), f, rimc)
    if pose.prop_R:
        CH.draw_prop(pen, pose.prop_R, hands["armR"], CH._fdir(sk, "armR"), f, rimc)
    if o.get("cane") and not pose.prop_R and not seated:
        h_ = hands["armR"]
        gy = hip[1] + CH.FOOT_Y
        k.part(_tube([(h_[0] + 1.5, h_[1] - 1.0), (h_[0] + 3.2, h_[1] + 8), (h_[0] + 3.6, gy)], [1.5, 1.3, 1.1], 4), (74, 48, 30), rim=0.9)
        k.part(_tube([(h_[0] - 1.8, h_[1] - 0.6), (h_[0] + 0.2, h_[1] - 2.2), (h_[0] + 2.4, h_[1] - 0.6)], [1.5, 1.7, 1.5], 4), GOLD, rim=0.6)
    if scarf:
        k.part(_cat([B(-6.2, shY - 0.4), B(-3.5, shY - 3.2), B(3.5, shY - 3.2), B(6.2, shY - 0.4), B(4.4, shY + 2.8), B(0, shY + 4.2), B(-4.4, shY + 2.8)]), scarf,
               [([B(-5.5, shY - 0.6), B(0, shY + 1.6), B(5.5, shY - 0.6)], 0.9, -70), ([B(-4.8, shY + 1.2), B(0, shY + 3.0), B(4.8, shY + 1.2)], 0.8, 45)], rim=0.9)
        d0 = B(side * -2.6 + fx, shY + 2.0)
        k.part(_tube([d0, (d0[0] + math.sin(ph) * 0.6, d0[1] + 5), (d0[0] + side * 1.0 + math.sin(ph + 1) * 1.0, d0[1] + 10.5 * (0.5 + 0.5 * T))], [3.4, 3.8, 4.4], 5), scarf,
               [([d0, (d0[0] + side * 0.6, d0[1] + 9)], 0.8, -60)], rim=0.9)

    # ---------- kepala
    circ = [(hx + math.cos(i * math.pi / 24) * HR, hy + math.sin(i * math.pi / 24) * HR) for i in range(48)]
    if o.get("hijab"):
        hj = _c(o["hijab"])
        # kerudung jatuh ke dada, bukaan wajah oval
        R2 = HR * 1.16
        top = [(hx + math.cos(math.pi + i * math.pi / 20) * R2, hy + math.sin(math.pi + i * math.pi / 20) * R2 * 1.04) for i in range(21)]
        drp = [(hx + R2 * 1.02, hy + HR * 0.55), (hx + R2 * 0.92, hy + HR * 1.15), (hx + HR * 0.72, hy + HR * 1.62), (hx + side * 1.5, hy + HR * 1.86 + math.sin(ph) * 0.5),
               (hx - HR * 0.72, hy + HR * 1.62), (hx - R2 * 0.92, hy + HR * 1.15), (hx - R2 * 1.02, hy + HR * 0.55)]
        k.part(top + _cat(drp), hj, [([(hx - R2 * 0.82, hy - R2 * 0.25), (hx, hy - R2 * 0.95), (hx + R2 * 0.82, hy - R2 * 0.25)], 0.8, -40),
               ([(hx - HR * 0.75, hy + HR * 0.85), (hx, hy + HR * 1.3), (hx + HR * 0.8, hy + HR * 0.8)], 1.0, -60),
               ([(hx - HR * 0.6, hy + HR * 1.15), (hx + 1, hy + HR * 1.6), (hx + HR * 0.65, hy + HR * 1.1)], 0.9, 45)], rim=0.9, top=1.15, bot=0.72)
        circ = [(hx + math.cos(i * math.pi / 24) * HR * 0.9, hy + 1.2 + math.sin(i * math.pi / 24) * HR * 0.86) for i in range(48)]
    k.part(circ, (11, 11, 14), rim=1.0, back=0.75, top=1.3, bot=0.7)
    # kilau kaca sangat lembut di dahi
    gl = Image.new("RGBA", k.img.size, (0, 0, 0, 0))
    bx = [*k.P((hx - HR * 0.62, hy - HR * 0.86)), *k.P((hx + HR * 0.5, hy - HR * 0.3))]
    box = (int(bx[0] - 3 * s), int(bx[1] - 3 * s), int(bx[2] + 3 * s), int(bx[3] + 3 * s))
    ImageDraw.Draw(gl).ellipse(bx, fill=(150, 150, 170, 40))
    k.img.alpha_composite(gl.crop(box).filter(ImageFilter.GaussianBlur(1.8 * s)), (box[0], box[1])) if box[0] >= 0 and box[1] >= 0 else None

    # wajah: pena diperbesar terhadap pusat kepala supaya mata besar seperti referensi
    es = float(o.get("eye_scale", 1.2))
    c0 = k.P((hx, hy))
    fpen = CH.Pen(k.img, s * es, (c0[0] - hx * s * es, c0[1] - hy * s * es), hq=False)
    eyes = Image.new("RGBA", k.img.size, (0, 0, 0, 0))
    epen = CH.Pen(eyes, s * es, fpen.o, hq=False)
    if view != "back":
        fc = (hx - f * {"side": 3.0, "three_quarter": 1.3}.get(view, 0.0), hy + 0.2)
        extras, _ = CH.draw_face(fpen, epen, fc, pose, pose.expression, view, f, (255, 252, 244, 255), o.get("face"))
        r = int(HR * 1.4 * s)
        eb = (max(0, int(c0[0] - r)), max(0, int(c0[1] - r)), int(c0[0] + r), int(c0[1] + r))
        ec = eyes.crop(eb)
        gw = np.asarray(ec.filter(ImageFilter.GaussianBlur(1.3 * s))).copy()
        gw[..., 3] = (gw[..., 3] * 0.6).astype(np.uint8)
        k.img.alpha_composite(Image.fromarray(gw), eb[:2])
        k.img.alpha_composite(ec, eb[:2])
    else:
        extras = ()
    # jenggot & rambut
    fdx = f * (2.4 if view == "three_quarter" else 4.2 if view == "side" else 0)
    if o.get("beard") and view != "back":
        bc = _c(o["beard"])
        my = hy + HR * 0.62
        k.part(_cat([(hx + fdx - 6.2, my - 1.2), (hx + fdx - 2.2, my - 1.8), (hx + fdx, my - 1.2), (hx + fdx + 2.2, my - 1.8), (hx + fdx + 6.2, my - 1.2), (hx + fdx + 5.4, my + 3.2),
                     (hx + fdx + 1.8, my + 7.4), (hx + fdx - 0.6, my + 8.2), (hx + fdx - 4.4, my + 4.6)]), bc,
               [([(hx + fdx + q, my), (hx + fdx + q * 0.6, my + 6)], 0.6, v) for q, v in ((-3, -45), (-1, 30), (1.4, -40), (3.4, 30))], rim=0.5, top=1.05, bot=0.75)
    if hair:
        ht = hair.get("type")
        fd = [([(hx + q * HR, hy - HR * 1.02), (hx + (q * 1.12 + f * 0.1) * HR, hy - HR * 0.6)], 0.8, v) for q, v in ((-0.6, -55), (-0.3, 60), (0.05, -50), (0.35, 60), (0.65, -50))]
        if ht == "panjang":
            pts = [(hx - HR * 1.04, hy + HR * 0.25), (hx - HR * 1.06, hy - HR * 0.35), (hx - HR * 0.7, hy - HR * 0.92), (hx, hy - HR * 1.16), (hx + HR * 0.72, hy - HR * 0.92),
                   (hx + HR * 1.06, hy - HR * 0.35), (hx + HR * 1.04, hy + HR * 0.25), (hx + HR * 0.86, hy - HR * 0.28), (hx + HR * 0.25 + fdx, hy - HR * 0.52),
                   (hx - HR * 0.35 + fdx, hy - HR * 0.66), (hx - HR * 0.84, hy - HR * 0.2)]
            k.part(_cat(pts), hcol, fd, rim=1.0, back=0.5)
        elif ht == "putih":                                     # rambut tipis lansia di sisi & belakang
            for sg in (-1, 1):
                k.part(_cat([(hx + sg * HR * 0.72, hy - HR * 0.78), (hx + sg * HR * 1.0, hy - HR * 0.5), (hx + sg * HR * 1.09, hy + HR * 0.05), (hx + sg * HR * 0.98, hy + HR * 0.42),
                             (hx + sg * HR * 0.92, hy - HR * 0.1)]), hcol, rim=0.6)
        elif ht == "rapi":                                      # rambut pendek rapi belah samping
            pts = [(hx - HR * 1.05, hy + HR * 0.02), (hx - HR * 1.1, hy - HR * 0.45), (hx - HR * 0.88, hy - HR * 0.92), (hx - HR * 0.4, hy - HR * 1.2), (hx + HR * 0.2, hy - HR * 1.22),
                   (hx + HR * 0.78, hy - HR * 1.0), (hx + HR * 1.08, hy - HR * 0.5), (hx + HR * 1.05, hy + HR * 0.02), (hx + HR * 0.92, hy - HR * 0.34), (hx + HR * 0.55, hy - HR * 0.6),
                   (hx + HR * 0.05, hy - HR * 0.62), (hx - HR * 0.45, hy - HR * 0.78), (hx - HR * 0.72, hy - HR * 0.62), (hx - HR * 0.94, hy - HR * 0.3)]
            k.part(_cat(pts), hcol, [([(hx - HR * 0.5, hy - HR * 1.08), (hx + HR * 0.1, hy - HR * 0.92), (hx + HR * 0.85, hy - HR * 0.62)], 0.8, 60),
                                     ([(hx - HR * 0.62, hy - HR * 0.98), (hx - HR * 0.5, hy - HR * 0.72)], 0.6, -70), ([(hx - HR * 0.2, hy - HR * 1.12), (hx + HR * 0.5, hy - HR * 0.84)], 0.6, -45)], rim=1.0, back=0.5)
        elif ht == "poni":                                      # rambut pendek runcing
            tip = lambda q, r: (hx + q * HR, hy - r * HR)
            pts = [tip(-1.05, -0.05), tip(-1.12, 0.45), tip(-0.95, 0.72), tip(-0.86, 1.08), tip(-0.5, 1.02), tip(-0.18, 1.34), tip(0.15, 1.1), tip(0.55, 1.26), tip(0.7, 0.92),
                   tip(1.08, 0.75), tip(1.03, 0.4), tip(1.05, -0.05), tip(0.86, 0.32), tip(0.6, 0.36), tip(0.42, 0.66), tip(0.1, 0.42), tip(-0.2, 0.7), tip(-0.5, 0.4), tip(-0.84, 0.36)]
            k.part(pts, hcol, fd, rim=1.0, back=0.5)
    if view != "back":
        lc = (150, 142, 132)
        if o.get("kumis"):
            my = hy + HR * 0.36
            k.part(_cat([(hx + fdx - 4.6, my + 0.5), (hx + fdx - 2.2, my - 1.0), (hx + fdx, my - 0.4), (hx + fdx + 2.2, my - 1.0), (hx + fdx + 4.6, my + 0.5), (hx + fdx + 2.2, my + 0.7),
                         (hx + fdx, my + 0.5), (hx + fdx - 2.2, my + 0.7)]), _c(o["kumis"]), rim=0.3, top=1.1, bot=0.8)
        if o.get("keriput"):                                # garis usia: dahi & sudut mata
            dl = ImageDraw.Draw(k.img)
            for q in ([(-4.6, -0.60), (0, -0.66), (4.6, -0.60)], [(-3.4, -0.72), (0, -0.77), (3.4, -0.72)]):
                dl.line([k.P(z) for z in _cat([(hx + fdx + a_, hy + HR * b_) for a_, b_ in q], False, 6)], fill=(*lc, 110), width=max(1, int(0.32 * s)), joint="curve")
            for sg in (-1, 1):
                for j in (-0.9, 0.3, 1.5):
                    dl.line([k.P((hx + fdx + sg * 7.9, hy + 0.6 + j * 0.5)), k.P((hx + fdx + sg * 9.6, hy + 0.4 + j * 1.2))], fill=(*lc, 120), width=max(1, int(0.3 * s)))
    hat = o.get("hat") or {}
    if hat.get("type") == "peci":
        hc_ = _c(hat.get("color"), (20, 20, 25))
        ty = hy - HR * 0.56
        k.part([(hx - HR * 0.99, ty + 1.6), (hx - HR * 0.93, ty - 7.4), (hx - HR * 0.5, ty - 8.9), (hx + f * 0.8, ty - 9.3), (hx + HR * 0.5, ty - 8.9), (hx + HR * 0.93, ty - 7.4), (hx + HR * 0.99, ty + 1.6),
                (hx + HR * 0.5, ty + 0.2), (hx, ty - 0.3), (hx - HR * 0.5, ty + 0.2)], hc_,
               [([(hx + f * 0.8, ty - 9.2), (hx + f * 1.0, ty - 0.6)], 0.6, -60), ([(hx - HR * 0.9, ty - 6.6), (hx, ty - 7.8), (hx + HR * 0.9, ty - 6.6)], 0.5, 40)], rim=1.0, top=1.7, bot=0.9)
    if hat.get("type") == "fedora":
        hc_, bd = _c(hat.get("color"), (22, 21, 26)), _c(hat.get("band"), (150, 24, 34))
        ty = hy - HR * 0.52                                  # duduk rendah di dahi: menaungi mata
        tl = f * (0.5 if view != "front" else 0.3)
        crown = [(hx - 9.4, ty), (hx - 9.0, ty - 5.2), (hx - 7.4, ty - 9.4), (hx - 3.8, ty - 10.6), (hx + tl, ty - 9.0), (hx + 3.8, ty - 10.8), (hx + 7.6, ty - 9.2),
                 (hx + 9.0, ty - 5.0), (hx + 9.4, ty)]
        k.part(_cat(crown[:-1], False, 6) + [crown[-1]], hc_, [([(hx + tl, ty - 8.8), (hx + tl + 0.4, ty - 4.2)], 1.1, -70), ([(hx - 5.6, ty - 8.6), (hx - 4.8, ty - 4.4)], 0.8, -46),
                                                              ([(hx + 5.6, ty - 8.6), (hx + 4.8, ty - 4.4)], 0.8, 44)], rim=1.0, top=1.5, bot=0.9)
        k.part([(hx - 9.5, ty - 2.9), (hx, ty - 2.2), (hx + 9.5, ty - 2.9), (hx + 9.6, ty - 0.2), (hx, ty + 0.5), (hx - 9.6, ty - 0.2)], bd, rim=0.6, top=1.15, bot=0.8)
        brim = [(hx - 17.4, ty - 0.9), (hx - 13.0, ty - 0.6), (hx - 7.0, ty + 0.2), (hx, ty + 0.5), (hx + 7.0, ty + 0.2), (hx + 13.0, ty - 0.6), (hx + 17.4, ty - 0.9),
                (hx + 14.6, ty + 2.0), (hx + 7.0, ty + 3.4), (hx, ty + 3.8), (hx - 7.0, ty + 3.4), (hx - 14.6, ty + 2.0)]
        k.part(_cat(brim), hc_, [([(hx - 12, ty + 1.8), (hx, ty + 3.0), (hx + 12, ty + 1.8)], 0.9, -50)], rim=1.0, top=1.5, bot=0.9)
    if (o.get("eyewear") or {}).get("type"):
        CH.draw_eyewear(fpen, (hx, hy + 0.2), o, pose)
    if o.get("hat_hand") and view != "back":              # topi dipegang tangan kanan: naik menutup wajah bersama tangan
        q = sk["armR"][2]
        up = max(0.0, min(1.0, (hip[1] + shY * 0.35 - q[1]) / (abs(shY) * 0.75)))
        hcol, hb = _c(o["hat_hand"]), _c(o.get("hat_band"), (24, 22, 24))
        cx, cy = q[0] - 3.5 * up, q[1] - 6.8 * up - 0.5
        rx, ry = 15.8, 6.2 + 7.8 * up
        ring = lambda a, b, dx=0.0, dy=0.0: [(cx + dx + math.cos(i * math.pi / 22) * a, cy + dy + math.sin(i * math.pi / 22) * b) for i in range(44)]
        k.part(ring(rx, ry), hcol, [([(cx - rx * 0.8, cy + ry * 0.4), (cx, cy + ry * 0.86), (cx + rx * 0.8, cy + ry * 0.4)], 1.0, -46)], rim=0.9, top=1.25, bot=0.78, spill=0.2)
        dn = 1 - up                                       # rendah: topi terlihat dari samping (mahkota menonjol ke atas)
        crown = lambda w_, lift, top_: _cat([(cx - w_, cy - lift), (cx - w_ * 0.96, cy - lift - top_ * 0.62), (cx - w_ * 0.5, cy - lift - top_), (cx, cy - lift - top_ * 0.86), (cx + w_ * 0.5, cy - lift - top_),
                                             (cx + w_ * 0.96, cy - lift - top_ * 0.62), (cx + w_, cy - lift), (cx, cy - lift + ry * 0.42)])
        lt = tuple(min(255, int(c * 1.06)) for c in hcol)
        if up > 0.02:
            face_ = ring(9.9, ry * 0.66, 0, -1.4)
            k.part(ring(10.6, ry * 0.72, 0, -0.6), hb, rim=0.3, top=1.1, bot=0.8, spill=0.05)
            k.part(face_, lt, [([(cx, cy - ry * 0.6), (cx + 0.3, cy - ry * 0.1), (cx + 0.2, cy + ry * 0.3)], 2.6, -62), ([(cx - 6.4, cy - ry * 0.28), (cx - 5.2, cy + ry * 0.22)], 1.8, -34),
                               ([(cx + 6.4, cy - ry * 0.28), (cx + 5.2, cy + ry * 0.22)], 1.8, 30)], rim=0.8, top=1.3, bot=0.72, spill=0.22)
        if dn > 0.25:
            h_ = 13.0 * dn
            k.part(crown(9.9, 0.4, h_), lt, [([(cx, cy - h_ * 0.95), (cx + 0.4, cy - h_ * 0.5)], 1.6, -66)], rim=1.0, top=1.35, bot=0.8, spill=0.24)
            k.part([(cx - 10, cy - 3.4 * dn), (cx, cy - 1.2), (cx + 10, cy - 3.4 * dn), (cx + 10, cy - 0.2), (cx, cy + ry * 0.4), (cx - 10, cy - 0.2)], hb, rim=0.4, top=1.1, bot=0.8, spill=0.05)
        arm("armR")
    if pose.prop_both == "press_camera" and view != "back":   # kamera pers 1930-an dengan piringan lampu kilat
        a_, b_ = sk["armL"][2], sk["armR"][2]
        mx, my_ = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 - 2.5
        rect = lambda x0, y0, x1, y1: [(mx + x0, my_ + y0), (mx + x1, my_ + y0), (mx + x1, my_ + y1), (mx + x0, my_ + y1)]
        k.part(rect(6.6, -13.5, 8.4, 5), (120, 122, 128), rim=0.6)
        k.part([(mx + 7.5 + math.cos(i * math.pi / 16) * 6.6, my_ - 13.5 + math.sin(i * math.pi / 16) * 6.6) for i in range(32)], (188, 190, 196), rim=0.8, top=1.2, bot=0.7)
        k.part([(mx + 7.5 + math.cos(i * math.pi / 10) * 2.0, my_ - 13.5 + math.sin(i * math.pi / 10) * 2.0) for i in range(20)], (250, 246, 226), rim=0.2, top=1.0, bot=0.95)
        k.part(rect(-8.2, -7.2, 6.4, 6.6), (34, 31, 33), rim=0.9)
        for r_, cc in ((5.0, (84, 80, 80)), (3.9, (22, 22, 26)), (2.2, (58, 66, 84))):
            k.part([(mx - 1 + math.cos(i * math.pi / 16) * r_, my_ + math.sin(i * math.pi / 16) * r_) for i in range(32)], cc, rim=0.5, spill=0.1)
        arm("armL"); arm("armR")
    # tangan yang menyentuh wajah digambar di depan kepala
    for nm in ("armL", "armR"):
        q = sk[nm][2]
        if not o.get("hat_hand") and pose.prop_both != "press_camera" and math.hypot(q[0] - hx, q[1] - hy) < HR * 1.02 and q[1] < hy + HR * 0.75 and view != "back":
            arm(nm)
    if view != "back":
        CH.draw_extras(fpen, (hx, hy), extras)
    out = k.img
    if pose.body_rot:
        out = out.rotate(pose.body_rot, resample=Image.BICUBIC, center=(org[0] + hip[0] * s, org[1] + (hip[1] + CH.FOOT_Y) * s))
    return out.resize((W // ss, H // ss), Image.LANCZOS), (org[0] / ss, org[1] / ss)
