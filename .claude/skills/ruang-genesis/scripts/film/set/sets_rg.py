"""RUANGAN RUANG GENESIS dan AREA KERJA KANTORNYA (3D realistis, tanpa logo).
rg:ruang / rg:ruang_dekat   ruang utama: karya relief wajah emas di dinding (tanpa tulisan), rak buku, meja catur, jam lantai
rg:catur                    meja catur di tengah, dua kursi berhadapan. Pemain berdiri/duduk di x = -.70 dan .70, y = -.08
rg:kerja / rg:kerja_samping area kerja: meja depan y = .55 (x = -.85 dan .95), meja tengah y = 2.5; tokoh yang bekerja berada di BELAKANG meja (y meja + .45)
rg:papan                    sudut rapat dengan papan strategi; tokoh yang menjelaskan di (-.75, .4), pendengar di (.75, .1)"""
import bpy, math, random
from PIL import Image, ImageDraw, ImageFont
import sets_ll as S, envkit as K, envs4
from jalur import P, RG
R = math.radians; V = {}; fit = S.fit
def _gambar(nama, w, h, isi, dasar=(0, 0, 0)):
    d = P / "plates_prev/_tekstur"; d.mkdir(parents=True, exist_ok=True); im = Image.new("RGB", (w, h), dasar); isi(ImageDraw.Draw(im), w, h); p = d / f"{nama}.png"; im.save(p); return p
def _relief(g, w, h):
    """karya dinding tanpa tulisan: wajah yang terbentuk dari garis emas, separuh terang separuh tenggelam dalam gelap (sisi tersembunyi manusia)"""
    cx, cy = w / 2, h * .5; n = 46
    def tinggi(x, y):
        u, v = (x - cx) / (h * .30), (y - cy) / (h * .42); d = 1 - u * u - v * v
        if d <= 0: return 0.0
        z = math.sqrt(d) * 26; z += 15 * math.exp(-(u / .11) ** 2 - ((v - .08) / .26) ** 2)          # hidung
        for s_ in (-1, 1): z -= 13 * math.exp(-((u - s_ * .36) / .19) ** 2 - ((v + .16) / .10) ** 2)          # rongga mata
        return z - 8 * math.exp(-(u / .26) ** 2 - ((v - .50) / .045) ** 2) + 5 * math.exp(-(u / .24) ** 2 - ((v - .58) / .05) ** 2)
    for k in range(n):
        y = h * (.05 + .90 * k / (n - 1)); P_ = [(x, y - tinggi(x, y)) for x in range(int(w * .04), int(w * .96), 6)]
        for a, b in zip(P_, P_[1:]):
            m = tinggi(a[0], y) / 26; t = .10 + (.95 if a[0] < cx else .20) * min(1, max(0, m)) + .10 * (1 - abs(a[0] - cx) / (w * .5)); g.line([a, b], fill=tuple(int(min(255, c * t)) for c in (255, 188, 98)), width=3)
def _grafik(k):
    def g_(g, w, h):
        r = random.Random(k); C = [(255, 186, 88), (90, 190, 255), (110, 225, 165)][k % 3]; y = h * .7; T = []
        for i in range(9): g.line([(0, h * i / 8), (w, h * i / 8)], fill=(20, 27, 38), width=2)
        for i in range(26):
            y1 = min(h * .85, max(h * .15, y - r.uniform(-.055, .085) * h)); x = w * (.04 + i * .036); c = C if y1 < y else (205, 70, 70); g.line([(x, min(y, y1) - 16), (x, max(y, y1) + 16)], fill=c, width=2); g.rectangle([x - 8, min(y, y1), x + 8, max(y, y1) + 3], fill=c); y = y1; T.append((x, y - 34))
        g.line(T, fill=(240, 240, 245), width=4)
    return g_
def _strategi(g, w, h):
    """papan strategi bergambar tanpa tulisan: ide, bidak, sasaran di atas; timbangan dan gunung berbendera di bawah, dihubungkan panah merah"""
    tk = (28, 34, 44); mr = (176, 48, 40); P = lambda x, y: (w * x, h * y); u = h * .10
    x, y = P(.17, .24); g.ellipse([x - u, y - u * 1.15, x + u, y + u * .85], outline=tk, width=6); [g.line([(x - u * .45, y + u * q), (x + u * .45, y + u * q)], fill=tk, width=6) for q in (1.0, 1.2, 1.4)]; g.line([(x - u * .4, y), (x - u * .15, y + u * .3), (x + u * .15, y - u * .1), (x + u * .4, y + u * .2)], fill=mr, width=5)
    for q in range(7): a = math.pi * (1 + q / 6); g.line([(x + math.cos(a) * u * 1.35, y - u * .15 + math.sin(a) * u * 1.35), (x + math.cos(a) * u * 1.7, y - u * .15 + math.sin(a) * u * 1.7)], fill=mr, width=5)
    x, y = P(.5, .24); g.ellipse([x - u * .42, y - u * 1.3, x + u * .42, y - u * .46], outline=tk, width=6); g.polygon([(x - u * .3, y - u * .4), (x + u * .3, y - u * .4), (x + u * .55, y + u * .9), (x - u * .55, y + u * .9)], outline=tk, width=6); g.rounded_rectangle([x - u * .85, y + u * .9, x + u * .85, y + u * 1.25], 8, outline=tk, width=6)
    x, y = P(.83, .24); [g.ellipse([x - u * q, y - u * q, x + u * q, y + u * q], outline=c, width=7) for q, c in ((1.3, tk), (.85, mr), (.4, tk))]; g.line([(x + u * 1.6, y - u * 1.5), (x, y)], fill=mr, width=7)
    x, y = P(.32, .72); g.line([(x, y - u * 1.2), (x, y + u * 1.2)], fill=tk, width=7); g.line([(x - u * .7, y + u * 1.2), (x + u * .7, y + u * 1.2)], fill=tk, width=7); g.line([(x - u * 1.4, y - u * .75), (x + u * 1.4, y - u * 1.15)], fill=tk, width=6)
    for sx, yy in ((-1.4, -.75), (1.4, -1.15)): a, b = x + u * sx, y + u * yy; g.line([(a, b), (a - u * .5, b + u)], fill=tk, width=4); g.line([(a, b), (a + u * .5, b + u)], fill=tk, width=4); g.chord([a - u * .55, b + u * .6, a + u * .55, b + u * 1.4], 0, 180, outline=mr, width=6)
    x, y = P(.70, .72); g.line([(x - u * 2.0, y + u * 1.2), (x - u * 1.1, y - u * .1), (x - u * .7, y + u * .35), (x + u * .1, y - u * 1.0), (x + u * .8, y + u * .3), (x + u * 1.1, y - u * .05), (x + u * 2.0, y + u * 1.2)], fill=tk, width=7, joint="curve"); g.line([(x + u * .1, y - u * 1.0), (x + u * .1, y - u * 1.75)], fill=tk, width=6); g.polygon([(x + u * .1, y - u * 1.75), (x + u * .75, y - u * 1.55), (x + u * .1, y - u * 1.3)], fill=mr)
    for a, b in (((.26, .24), (.40, .24)), ((.59, .24), (.71, .24)), ((.20, .45), (.25, .58)), ((.43, .74), (.54, .74)), ((.78, .57), (.82, .42))): g.line([P(*a), P(*b)], fill=mr, width=6); t = math.atan2(h * (b[1] - a[1]), w * (b[0] - a[0])); g.polygon([(w * b[0] + 20 * math.cos(t + d), h * b[1] + 20 * math.sin(t + d)) for d in (0, 2.4, -2.4)], fill=mr)
def _buku(x0, x1, y, z, r, dl=.16):
    x = x0; W = [(.12, .02, .02), (.02, .035, .07), (.11, .08, .04), (.03, .06, .035), (.20, .16, .11), (.03, .03, .035)]
    while x < x1:
        if r.random() < .06: x += r.uniform(.08, .2); continue
        t, h = r.uniform(.024, .052), r.uniform(.20, .30); K.box("bk", (x + t / 2, y, z + h / 2), (t, dl, h), K.mat_basic(f"bk{r.random():.4f}", r.choice(W), .6), .003); x += t + .002
def _papan_catur(cx, cy, z, u):
    """papan catur dan bidak bubut di tengah permainan; raja gelap dan raja gading saling berhadapan"""
    q = u / 8; g_, h_ = K.mat_basic("gd", (.72, .60, .42), .32, coat=.5), K.mat_basic("hm", (.035, .028, .026), .28, coat=.6); K.box("pc", (cx, cy, z + .012), (u + .05, u + .05, .024), K.mat_basic("pk", (.10, .05, .03), .3, coat=.6), .005)
    for i in range(8):
        for j in range(8): K.box("pt", (cx + (i - 3.5) * q, cy + (j - 3.5) * q, z + .0255), (q * .995, q * .995, .003), h_ if (i + j) % 2 else g_)
    def bidak(i, j, m, t):
        x, y, b = cx + (i - 3.5) * q, cy + (j - 3.5) * q, z + .027; rr = q * .36
        for r_, a, e in ((rr, 0, .10), (rr * .78, .10, .20), (rr * .42, .20, .66), (rr * .74, .66, .74)): K.cylinder("bd", (x, y, b + (a + e) / 2 * t), r_, (e - a) * t, m, verts=20, bevel=.001)
        K.sphere("bd", (x, y, b + t * .86), rr * (.62 if t < .08 else .56), m, seg=16)
        if t > .09: K.box("bd", (x, y, b + t * 1.08), (.004, .004, .022), m); K.box("bd", (x, y, b + t * 1.09), (.014, .004, .004), m)
    for i, j, t in ((0, 1, .046), (1, 2, .046), (2, 1, .046), (3, 3, .046), (0, 6, .046), (0, 4, .076), (1, 5, .066), (0, 3, .098)): bidak(i, j, g_, t)
    for i, j, t in ((7, 1, .046), (6, 2, .046), (5, 4, .046), (6, 6, .046), (4, 4, .046), (7, 3, .076), (6, 5, .066), (7, 4, .098)): bidak(i, j, h_, t)
def ruang(catur=False):
    K.world_color((.010, .011, .015)); r = random.Random(8); W, H, B = 6.6, 3.5, 4.0
    ky = K.mat_pbr("ky", "dark_wood", scale=1.0, tint=(.60, .45, .36)); em = K.mat_basic("em", (.62, .42, .18), .28, .9); dd = K.mat_pbr("dd", "concrete_wall_006", scale=1.0, tint=(.20, .20, .23)); ht = K.mat_basic("ht", (.014, .014, .017), .3, coat=.5)
    S.walls(W, -6, B, H, K.mat_pbr("lt", "herringbone_parquet", scale=1.0, tint=(.40, .31, .26), rough_mult=.6), dd, K.mat_basic("pf", (.03, .028, .028), .9))
    K.box("panel", (0, B - .08, 2.18), (3.5, .08, 1.72), ht, .02); K.plane("huruf", (0, B - .125, 2.18), (3.36, 1.6), K.mat_image_emit("relief", _gambar("relief", 1344, 640, _relief), 1.6), rot=(R(90), 0, 0))
    for s in (-1, 1): K.box("garis", (s * 1.79, B - .10, 2.18), (.025, .05, 1.76), K.mat_emit("gr", (1, .66, .32), 5))
    for s in (-1, 1):          # rak buku penuh di kiri dan kanan dinding relief
        x = s * 2.56; K.box("rk", (x, B - .03, 1.55), (1.36, .05, 3.0), ky)
        for q in (-.67, .67): K.box("rk", (x + q, B - .20, 1.55), (.05, .36, 3.0), ky, .006)
        for i in range(7):
            z = .10 + i * .47; K.box("rk", (x, B - .20, z), (1.32, .36, .04), ky, .004)
            if i < 6: _buku(x - .62, x + .60, B - .16, z + .02, r); l = K.box("led", (x, B - .36, z + .435), (1.26, .012, .010), K.mat_emit("led", (1, .70, .40), 7)); l.visible_camera = False
    K.box("krd", (0, B - .30, .38), (3.4, .44, .70), ky, .012); K.box("krd", (0, B - .31, .75), (3.5, .48, .04), ht, .01)
    fit("brass_vase_01", (-1.3, B - .3, .77), height=.38); fit("magnifying_glass_01", (.35, B - .3, .77), rz=30, size=.24); K.cylinder("lm", (1.2, B - .3, .92), .012, .3, em); K.cylinder("lm", (1.2, B - .3, 1.12), .11, .15, K.mat_emit("lmk", (1, .72, .42), 3.2)); K.light_point("mj", (1.1, B - .45, 1.12), 14, (1, .66, .36), .05)
    fit("vintage_grandfather_clock_01", (-2.75, 1.9, 0), rz=90, height=2.15); fit("potted_plant_04", (2.75, 2.3, 0), rz=20, height=1.3)
    im = envs4._window_city
    try: im("kota", (W / 2 - .02, .4, 1.7), (3.6, 2.5), None, rot=(R(90), 0, R(-90)), strength=1.5)
    except Exception as e: print("kota", e)
    for q in (-1.4, .4, 2.2): K.box("ks", (W / 2 - .05, q, 1.7), (.07, .06, 2.6), ht)
    for q in (.45, 2.95): K.box("ks", (W / 2 - .05, .4, q), (.07, 3.7, .06), ht)
    if catur:
        fit("side_table_01", (0, .15, 0), height=.62) if False else (K.cylinder("mjc", (0, .15, .66), .37, .04, ky, bevel=.01), K.cylinder("mjc", (0, .15, .33), .05, .64, em), K.cylinder("mjc", (0, .15, .02), .26, .03, em))
        _papan_catur(0, .15, .68, .46)
        for s in (-1, 1): fit("ArmChair_01", (s * .84, .34, 0), rz=-s * 82, height=1.0)
        K.box("lp", (0, .15, 2.62), (.9, .06, .05), em, .01); l = K.box("lp", (0, .15, 2.59), (.84, .035, .01), K.mat_emit("lp", (1, .78, .5), 16)); S.spot((0, .15, 2.55), (0, .15, .7), 190, (1, .76, .48), 74, .16)
    else:
        for s in (-1, 1): fit("ArmChair_01", (s * 1.75, 1.75, 0), rz=-s * 38, height=1.0)
        K.cylinder("mjc", (0, 2.25, .50), .42, .035, ky, bevel=.01); K.cylinder("mjc", (0, 2.25, .25), .045, .48, em); K.cylinder("mjc", (0, 2.25, .02), .22, .03, em); _papan_catur(0, 2.25, .52, .46); S.spot((0, 2.1, 3.3), (0, 2.25, .5), 120, (1, .76, .48), 46, .12)
    S.area((-2.3, -3.0, 3.0), (0, 0, 1.1), 1.2, 130, (1, .82, .60)); S.area((2.7, -.6, 2.3), (0, .3, 1.1), 1.4, 70, (.50, .66, 1)); S.area((0, 1.6, 3.4), (0, 4, 1.6), 2.6, 60, (1, .76, .52)); S.fog(.006, (.9, .92, 1), (13, 12, 6), (0, -1, 3))
def meja_kerja(x, y, k, laptop=False, lampu=False):
    """meja kerja menghadap kamera dari belakang: layar tampak punggungnya, pekerja terlihat di atasnya"""
    ky = K.mat_pbr("mk", "oak_veneer_01" if False else "dark_wood", scale=1.0, tint=(.95, .74, .54)); ht = K.mat_basic("mh", (.03, .03, .035), .4, .5); K.box("mj", (x, y, .74), (1.45, .68, .035), ky, .006); K.box("mj", (x, y - .27, .46), (1.36, .02, .46), ht, .004)
    for s in (-1, 1):
        for q in (-1, 1): K.box("kk", (x + s * .69, y + q * .30, .36), (.04, .04, .72), ht, .004)
    if laptop:          # laptop tipis menghadap pekerja (menjauhi kamera); layarnya menerangi wajah
        al = K.mat_basic("al2", (.16, .16, .18), .32, .9); K.box("lt", (x, y + .06, .766), (.36, .25, .016), al, .006); K.box("lt", (x, y - .09, .885), (.36, .010, .235), al, .005, rot=(R(12), 0, 0)); K.plane("lts", (x, y - .078, .885), (.33, .20), K.mat_emit("lts", (.72, .84, 1), 2.2), rot=(R(-78), 0, 0)); S.area((x, y - .05, .95), (x, y + .5, 1.35), .25, 5, (.72, .84, 1))
    else: K.box("mn", (x + .36, y - .04, 1.04), (.56, .025, .34), ht, .008); K.box("mn", (x + .36, y - .02, .82), (.05, .05, .14), ht); K.box("mn", (x + .36, y, .762), (.24, .16, .012), ht, .004); K.plane("ly", (x + .36, y - .026, 1.04), (.53, .31), K.mat_image_emit(f"ly{k}", _gambar(f"grafik{k}", 960, 560, _grafik(k), (7, 10, 16)), 1.6), rot=(R(90), 0, R(180))); 
    fit("binder_notebook", (x - .45, y - .08, .758), rz=20 + 30 * k, size=.28)
    if lampu: em = K.mat_basic("eml", (.62, .42, .18), .28, .9); K.cylinder("lm", (x - .55, y + .16, .765), .085, .014, em); K.cylinder("lm", (x - .55, y + .16, .93), .009, .33, em); K.cylinder("lm", (x - .55, y + .16, 1.13), .105, .12, K.mat_emit("lmk", (1, .72, .42), 3.2)); K.light_point("lm", (x - .55, y + .16, 1.04), 9, (1, .72, .42), .05)
def kantor(papan=False):
    K.world_color((.05, .06, .085), .6); W, H, B = 8.6, 3.3, 7.2; ht = K.mat_basic("ht", (.03, .03, .035), .4, .5)
    S.walls(W, -6, B, H, K.mat_pbr("lt", "laminate_floor_02", scale=1.0, tint=(.52, .44, .38), rough_mult=.85), S.plaster((.34, .35, .39), "plastered_wall_02"), K.mat_basic("pf", (.07, .07, .08), .9), back=papan)
    for i, y in enumerate((-2.2, .6, 3.2, 5.6)):
        for x in (-1.9, 1.9): K.box("lb", (x, y, H - .03), (1.9, .10, .03), K.mat_emit("lb", (1, .90, .76), 9))
    if not papan:
        try: envs4._window_city("kota", (0, B + .1, 1.7), (9.4, 3.6), None, strength=1.5)
        except Exception as e: print("kota", e)
        for i in range(7): K.box("ks", (-4.2 + i * 1.4, B, 1.65), (.06, .08, 3.3), ht)
        K.box("ks", (0, B, .5), (8.6, .08, .05), ht)
        meja_kerja(-.85, .55, 0, laptop=True, lampu=True); meja_kerja(1.0, .75, 1); meja_kerja(-1.75, 2.7, 2); meja_kerja(.35, 2.9, 3, lampu=True); meja_kerja(2.4, 3.1, 4); meja_kerja(-.7, 5.0, 5); meja_kerja(1.5, 5.2, 6)
        K.box("dl", (-W / 2 + .02, 2.6, 1.85), (.05, 3.0, 1.5), ht, .01); K.plane("dl", (-W / 2 + .06, 2.6, 1.85), (2.9, 1.4), K.mat_image_emit("dl", _gambar("dinding", 1400, 680, _grafik(3), (7, 10, 16)), 1.7), rot=(R(90), 0, R(90)))
        fit("potted_plant_02", (3.7, 1.5, 0), height=1.5); fit("steel_frame_shelves_01", (3.9, 5.0, 0), rz=90, height=2.0); fit("potted_plant_04", (-3.7, 5.9, 0), height=1.3)
    else:
        K.box("pp", (0, 2.0, 2.12), (3.0, .05, 1.42), K.mat_basic("al", (.6, .6, .62), .35, .8), .012); K.plane("pp", (0, 1.97, 2.12), (2.9, 1.32), K.mat_image_emit("pp", _gambar("strategi", 1450, 660, _strategi, (236, 236, 230)), .62), rot=(R(90), 0, 0)); K.box("pp", (0, 1.94, 1.40), (2.6, .09, .02), ht)
        for s in (-1.3, 1.3): K.box("pp", (s, 2.03, .7), (.05, .05, 1.4), ht)
        meja_kerja(-2.6, 3.6, 2); meja_kerja(2.6, 3.8, 1); fit("potted_plant_02", (2.35, 1.6, 0), height=1.5); fit("mid_century_lounge_chair", (-2.3, .9, 0), rz=50, height=.85)
    S.area((-2.4, -3.4, 2.9), (0, 0, 1.1), 1.8, 210, (1, .88, .72)); S.area((3.0, -1.0, 2.6), (0, .5, 1.1), 1.4, 60, (.62, .76, 1)); S.fog(.005, (.9, .94, 1), (11, 13, 4), (0, 0, 1.6))
_k = dict(exp=.55, bloom=.35); _t = dict(exp=.95, bloom=.30)
V["ruang"] = (ruang, dict(loc=(-.55, -4.1, 1.35), tgt=(.02, 1.0, 1.42), lens=25, dof=4.6, f=4.0, m=2.0), _k)
V["ruang_dekat"] = (ruang, dict(loc=(.75, -2.6, 1.30), tgt=(-.10, 1.0, 1.42), lens=27, dof=2.9, f=2.8, m=2.0), _k)
V["catur"] = (lambda: ruang(True), dict(loc=(-.30, -3.75, 1.46), tgt=(0, .4, 1.10), lens=25, dof=3.2, f=3.2, m=2.0), _k)
V["kerja"] = (kantor, dict(loc=(.35, -2.35, 1.72), tgt=(-.10, 1.2, 1.16), lens=23, dof=4.4, f=4.0, m=2.0), _t)
V["kerja_samping"] = (kantor, dict(loc=(-2.4, -1.9, 1.48), tgt=(-.1, 1.4, 1.15), lens=25, dof=3.4, f=3.2, m=2.0), _t)
V["papan"] = (lambda: kantor(True), dict(loc=(-.40, -3.4, 1.40), tgt=(.04, 1.0, 1.42), lens=23, dof=4.0, f=3.6, m=2.0), _t)
