"""KANVAS — dasar gambar 2D untuk modul gerak-grafis dan animasi-2d (Skia, CPU).

Ruang gambar maya: sisi pendek layar selalu 1080 satuan, jadi satu desain berlaku untuk 9:16, 16:9, dan 1:1 pada resolusi apa pun.
Setiap modul menulis fungsi  gambar(k, t, d, isi)  dengan t = detik, d = lama shot; gerak hanya bergantung pada t (deterministik, aman paralel).
"""
import math
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
AKAR = Path(__file__).resolve().parents[5]
HURUF = dict(judul="Cinzel-Bold", tebal="Poppins-SemiBold", isi="Poppins-Medium", sempit="Oswald-Bold", ramping="Oswald-Medium")

# ---------------------------------------------------------------- easing
jepit = lambda x, a=0.0, b=1.0: max(a, min(b, x))
def rentang(t, a, b): return jepit((t - a) / max(1e-6, b - a))          # 0..1 saat t dari a ke b
def halus(u): u = jepit(u); return u * u * (3 - 2 * u)
def keluar(u, p=4): return 1 - (1 - jepit(u)) ** p                       # cepat lalu melambat: masuk layar
def masuk(u, p=3): return jepit(u) ** p                                  # pelan lalu cepat: meninggalkan layar
def bolak(u, p=4): u = jepit(u); return .5 * (2 * u) ** p if u < .5 else 1 - .5 * (2 - 2 * u) ** p
def lenting(u, s=1.5): u = jepit(u) - 1; return u * u * ((s + 1) * u + s) + 1
def pegas(u, f=2.2, r=5.5): u = max(0.0, u); return 1 - math.exp(-r * u) * math.cos(2 * math.pi * f * u) if u < 3 else 1.0
campur = lambda a, b, u: a + (b - a) * u
def acak(*k): return float(np.random.default_rng(abs(hash(k)) % 2 ** 32 if all(isinstance(q, (int, float)) for q in k) else sum(ord(c) * 31 ** i for i, c in enumerate(str(k))) % 2 ** 32).random())


# ---------------------------------------------------------------- tema (gaya visual, bukan satu untuk semua)
def _w(h, a=1.0): h = h.lstrip("#"); return (*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)), a)
TEMA = dict(
    emas=dict(latar=("#0a0a0c", "#1b1710"), teks="#f5f2ea", redup="#8d8676", aksen="#d4a73c", aksen2="#a3202a", panel="#17161a", garis="#3a3426", judul="judul", isi="isi"),
    terang=dict(latar=("#fbfaf6", "#ece8df"), teks="#17202b", redup="#7b8490", aksen="#e4572e", aksen2="#1f7a8c", panel="#ffffff", garis="#d8d3c8", judul="tebal", isi="isi"),
    neon=dict(latar=("#04070f", "#0a1730"), teks="#e8fbff", redup="#5f86a3", aksen="#19e3ff", aksen2="#ff2e88", panel="#0a1424", garis="#153a55", judul="sempit", isi="ramping"),
    korporat=dict(latar=("#0b1f3a", "#12345c"), teks="#ffffff", redup="#9db3cc", aksen="#2fd0a5", aksen2="#ffb23e", panel="#163a64", garis="#2a527f", judul="tebal", isi="isi"),
    kertas=dict(latar=("#efe6d3", "#dccfb4"), teks="#2b2118", redup="#87745c", aksen="#b3341f", aksen2="#2f5d50", panel="#f7f0e1", garis="#c3b193", judul="judul", isi="ramping"),
    ceria=dict(latar=("#ffcf3f", "#ff9f45"), teks="#2a1a5e", redup="#7a5a8c", aksen="#ff3d7f", aksen2="#16b6c9", panel="#fff4d6", garis="#f2a93b", judul="tebal", isi="isi"),
    kelam=dict(latar=("#050506", "#14090b"), teks="#d9d4cf", redup="#6b5f5f", aksen="#8f1018", aksen2="#50606a", panel="#0f0c0e", garis="#2b1d20", judul="judul", isi="ramping"),
)


@lru_cache(maxsize=16)
def _muka(n): p = AKAR / "assets" / "fonts" / f"{HURUF.get(n, n)}.ttf"; return skia.Typeface.MakeFromFile(str(p)) if p.exists() else skia.Typeface.MakeDefault()
@lru_cache(maxsize=512)
def _font(n, u): f = skia.Font(_muka(n), u); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f


SKALA = 1.0          # > 1 = huruf dan garis lebih besar (layar yang dilihat dari jauh)
class Kanvas:
    def __init__(s, W, H, tema="emas"):
        s.pw, s.ph = W, H; s.r = min(W, H) / 1080 * SKALA; s.W, s.H = W / s.r, H / s.r; s.tegak = H > W; s.pakai(tema)
        s.px = np.zeros((H, W, 4), np.uint8); s.sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), s.px, W * 4); s.c = s.sf.getCanvas(); s.c.scale(s.r, s.r)
    def pakai(s, tema): s.nama_tema = tema if isinstance(tema, str) else "khusus"; s.t = dict(TEMA[tema]) if isinstance(tema, str) else {**TEMA["emas"], **tema}
    def warna(s, w, a=1.0):
        if isinstance(w, str): w = _w(s.t[w] if w in s.t else w)
        return skia.Color4f(w[0], w[1], w[2], (w[3] if len(w) > 3 else 1) * jepit(a))
    # -------- cat
    def cat(s, w="teks", a=1.0, garis=0.0, kabur=0.0, ujung="bulat", putus=None, campuran=None, gradasi=None):
        p = skia.Paint(AntiAlias=True, Color4f=s.warna(w, a))
        if garis: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(garis); p.setStrokeCap(skia.Paint.kRound_Cap if ujung == "bulat" else skia.Paint.kButt_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        if kabur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, kabur))
        if putus: p.setPathEffect(skia.DashPathEffect.Make(list(putus[0]), putus[1]))
        if campuran: p.setBlendMode(getattr(skia.BlendMode, "k" + campuran))
        if gradasi:          # ((x0,y0),(x1,y1),[warna..]) atau ((x,y),r,[warna..])
            q, z, W_ = gradasi; W_ = [s.warna(*(w_ if isinstance(w_, tuple) and isinstance(w_[0], str) else (w_,))).toColor() for w_ in W_]
            p.setShader(skia.GradientShader.MakeLinear([skia.Point(*q), skia.Point(*z)], W_) if isinstance(z, tuple) else skia.GradientShader.MakeRadial(skia.Point(*q), z, W_)); p.setAlphaf(jepit(a))
        return p
    # -------- bentuk
    def latar(s, t=0.0, w=None): a, b = w or s.t["latar"]; s.c.drawPaint(s.cat(a, gradasi=((s.W * (.5 + .12 * math.sin(t * .23)), s.H * (.40 + .06 * math.cos(t * .19))), max(s.W, s.H) * .78, [b, a])))
    def kotak(s, x, y, w, h, cat, r=0.0): s.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, cat)
    def bulat(s, x, y, r, cat): s.c.drawCircle(x, y, max(0, r), cat)
    def busur(s, x, y, r, a0, sapu, cat): s.c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), a0, sapu, False, cat)
    def jalur(s, P, tutup=False, lembut=False):
        q = skia.Path(); P = [tuple(map(float, p)) for p in P]; q.moveTo(*P[0])
        if lembut == "data" and len(P) > 1:          # kurva grafik: halus tetapi tidak pernah melewati nilai datanya
            D = [(d[1] - c[1]) / (d[0] - c[0]) for c, d in zip(P, P[1:])]; m = [D[0], *(0.0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(D, D[1:])), D[-1]]
            for (b, c, u, v) in zip(P, P[1:], m, m[1:]): h = (c[0] - b[0]) / 3; q.cubicTo(b[0] + h, b[1] + u * h, c[0] - h, c[1] - v * h, *c)
        elif lembut:
            n = len(P); at = (lambda i: P[i % n]) if tutup else (lambda i: P[max(0, min(n - 1, i))])
            for i in range(n if tutup else n - 1): a, b, c, e = at(i - 1), at(i), at(i + 1), at(i + 2); q.cubicTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, *c)
        else: [q.lineTo(*p) for p in P[1:]]
        if tutup: q.close()
        return q
    def gambar(s, path, cat): s.c.drawPath(path, cat)
    def sebagian(s, path, a, b):
        """potongan jalur dari pecahan a ke b: garis yang sedang digambar"""
        m = skia.PathMeasure(path, False); o = skia.Path()
        if b - a < 1e-3: return o
        while True:
            n = m.getLength()
            if n > 0: m.getSegment(n * jepit(a), n * jepit(b), o, True)
            if not m.nextContour(): return o
    def titik_jalur(s, path, u): m = skia.PathMeasure(path, False); p, v = m.getPosTan(m.getLength() * jepit(u)); return (p.x(), p.y()), math.degrees(math.atan2(v.y(), v.x()))
    # -------- teks
    def lebar(s, x, u, h="isi", renggang=0.0): return _font(s.t.get(h, h), round(u, 2)).measureText(x) + renggang * max(0, len(x) - 1)
    def muat(s, x, u, mx, h="isi"): w = s.lebar(x, u, h); return u if w <= mx else u * mx / w
    def teks(s, x, px, py, u, w="teks", h="isi", rata="tengah", a=1.0, cat=None, renggang=0.0):
        """py = garis dasar"""
        f = _font(s.t.get(h, h), round(u, 2)); p = cat or s.cat(w, a); L = s.lebar(x, u, h, renggang); px -= {"tengah": L / 2, "kanan": L}.get(rata, 0)
        if not renggang: s.c.drawString(x, px, py, f, p); return L
        for c in x: s.c.drawString(c, px, py, f, p); px += f.measureText(c) + renggang
        return L
    def bungkus(s, x, u, mx, h="isi"):
        o, b = [], ""
        for w in x.split():
            if b and s.lebar(f"{b} {w}", u, h) > mx: o.append(b); b = w
            else: b = f"{b} {w}".strip()
        return o + [b]
    def paragraf(s, x, px, py, u, mx, w="teks", h="isi", rata="tengah", a=1.0, jarak=1.32):
        for i, b in enumerate(B := s.bungkus(x, u, mx, h)): s.teks(b, px, py + i * u * jarak, u, w, h, rata, a)
        return len(B) * u * jarak
    # -------- keadaan
    @contextmanager
    def di(s, x=0.0, y=0.0, putar=0.0, skala=1.0, skala_y=None, a=None, kabur=0.0):
        n = s.c.save(); s.c.translate(x, y); s.c.rotate(putar); s.c.scale(skala, skala if skala_y is None else skala_y)
        if (a is not None and a < 1) or kabur:
            p = skia.Paint(Alphaf=jepit(1 if a is None else a))
            if kabur: p.setImageFilter(skia.ImageFilters.Blur(kabur, kabur))
            s.c.saveLayer(None, p)
        try: yield s
        finally: s.c.restoreToCount(n)
    @contextmanager
    def potong(s, x, y, w, h, r=0.0):
        n = s.c.save(); s.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), True)
        try: yield s
        finally: s.c.restoreToCount(n)
    def pendar(s, gambar, w="aksen", kuat=1.0, r=22): gambar(s.cat(w, .55 * kuat, kabur=r)); gambar(s.cat(w, .5 * kuat, kabur=r * .35))
    def bayang(s, x, y, w, h, r=0.0, a=.35, k=26, dy=14): s.kotak(x, y + dy, w, h, s.cat("#000000", a, kabur=k), r)
    def citra(s, im, x, y, w=None, h=None, a=1.0):
        """im: numpy RGB/RGBA uint8"""
        if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
        q = skia.Image.fromarray(np.ascontiguousarray(im), colorType=skia.kRGBA_8888_ColorType); w = w or im.shape[1]; h = h or im.shape[0] * w / im.shape[1]; s.c.drawImageRect(q, skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(Alphaf=jepit(a)))
    def rgb(s): return s.px[..., :3].copy()


def bingkai(fungsi, W, H, t, d, isi, tema="emas", rana=0.0, fps=30, langkah=0, dorong=0.0):
    """satu frame. rana = bukaan rana 0..1 untuk motion blur (rata-rata 5 sub-frame); langkah = tahan tiap N frame (2 = 'on twos')"""
    if langkah > 1: t = math.floor(t * fps / langkah + 1e-6) * langkah / fps
    n = 5 if rana else 1; jum = None          # dorong: kamera mendekat pelan sepanjang shot (0.03 = 3%)
    for i in range(n):
        k = Kanvas(W, H, tema); k.latar(t); z = 1 + dorong * t / max(d, .1); k.c.translate(k.W / 2 * (1 - z), k.H / 2 * (1 - z)); k.c.scale(z, z); fungsi(k, jepit(t + (i / n - .4) * rana / fps, 0, d), d, isi)
        if n == 1: return k.rgb()
        q = k.px[..., :3].astype(np.float32) ** 2.2; jum = q if jum is None else jum + q
    return ((jum / n) ** (1 / 2.2)).clip(0, 255).astype(np.uint8)
