"""RUANG GENESIS — kendaraan 3D dari lembar referensi: bodi = irisan siluet samping, depan/belakang, dan atas
(SDF + marching cubes, skala meter), detail cat/lampu/kaca dari proyeksi foto referensi, roda geometri penuh.
  buat(nama, ref_dir) -> Empty akar; roda = anak bernama 'roda_*' (putar rotation_euler.x = -jarak/jari).
Logo & nama merek pada referensi dihapus; pelat diganti pelat fiksi."""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import bpy
from mathutils import Matrix, Vector

# panjang, lebar, tinggi, jarak sumbu (m) dari lembar referensi; Avanza: angka spesifikasi umum (tidak tertera di lembar)
MOBIL = {
    "m3": dict(L=4.797, W=1.903, H=1.433, side="m3_side", front="m3_front", rear="m3_rear", top="m3_top", ban=.275, velg="m3", pelat="GENESIS"),
    "innova": dict(L=4.735, W=1.830, H=1.795, side="innova_side", front="innova_front", rear="innova_rear", top="innova_top", ban=.205, velg="innova", pelat="RG 04"),
    "avanza": dict(L=4.395, W=1.730, H=1.700, side="avanza_side", front="avanza_front", rear="avanza_rear", top=None, ban=.195, velg="avanza", pelat="RG 03"),
    "agya_gr": dict(L=3.760, W=1.665, H=1.505, side="agyagr_side", front="agyagr_front", rear="agyagr_rear", top=None, ban=.185, velg="agya", pelat="RG 02"),
    "agya": dict(L=3.760, W=1.665, H=1.505, side="agyagr_side", front="agya_front", rear="agya_rear", top=None, ban=.185, velg="agya", pelat="RG 01"),
}
# area logo/tulisan (x0,y0,x1,y1 dalam pecahan gambar potong) yang ditimpa warna sekitar
HAPUS = {"m3_front": [(.468, .405, .532, .475), (.572, .505, .648, .555)], "m3_rear": [(.462, .32, .538, .425), (.655, .345, .745, .41)],
         "m3_side": [(.268, .40, .305, .53)], "m3_top": [(.012, .455, .045, .55)],
         "innova_front": [(.445, .435, .56, .535)], "innova_rear": [(.445, .335, .565, .435), (.155, .47, .29, .545), (.735, .47, .85, .54)], "innova_top": [(.015, .44, .045, .58)],
         "avanza_front": [(.42, .425, .545, .55)], "avanza_rear": [(.505, .34, .615, .46), (.27, .50, .375, .55), (.79, .50, .86, .55)],
         "agyagr_front": [(.445, .45, .55, .54), (.665, .60, .725, .66)], "agyagr_rear": [(.455, .36, .555, .455), (.235, .445, .35, .50), (.70, .445, .775, .515)],
         "agyagr_side": [(.262, .435, .31, .475)], "agya_front": [(.45, .465, .55, .56)], "agya_rear": [(.475, .335, .575, .425), (.66, .425, .775, .48), (.28, .47, .325, .505)]}
# bidang kaca (poligon, pecahan gambar potong)
KACA = {"m3_side": [[(.405, .35), (.475, .18), (.53, .115), (.572, .10), (.562, .335)], [(.573, .335), (.582, .10), (.65, .105), (.72, .17), (.757, .27), (.745, .335)]],
        "m3_front": [[(.262, .275), (.318, .085), (.676, .085), (.735, .275)]], "m3_rear": [[(.222, .26), (.285, .095), (.715, .095), (.778, .26)]],
        "m3_top": [[(.31, .17), (.455, .275), (.44, .765), (.31, .78)], [(.725, .28), (.865, .21), (.865, .80), (.725, .76)]],
        "innova_side": [[(.35, .34), (.42, .175), (.48, .10), (.54, .085), (.537, .335)], [(.549, .33), (.557, .085), (.692, .10), (.72, .31)], [(.733, .31), (.705, .105), (.85, .11), (.905, .15), (.842, .30)]],
        "innova_front": [[(.19, .27), (.262, .078), (.738, .078), (.805, .27)]], "innova_rear": [[(.147, .33), (.213, .155), (.80, .155), (.858, .33)]],
        "innova_top": [[(.285, .17), (.425, .22), (.415, .775), (.29, .83)], [(.895, .25), (.94, .20), (.94, .83), (.895, .77)]]}
PELAT = {"m3_front": (.365, .635, .633, .73), "m3_rear": (.362, .435, .637, .525), "innova_front": (.362, .688, .63, .80), "innova_rear": (.375, .45, .64, .57),
         "avanza_front": (.36, .665, .606, .79), "avanza_rear": (.455, .485, .682, .615), "agyagr_front": (.375, .61, .64, .755), "agyagr_rear": (.38, .66, .64, .785), "agya_front": (.372, .64, .635, .765), "agya_rear": (.395, .72, .652, .84)}


def _opening(w, n):
    from scipy.ndimage import minimum_filter1d, maximum_filter1d
    return maximum_filter1d(minimum_filter1d(w, n), n)


def _tekstur(nm, ref, kerja, pelat):
    im = Image.open(Path(ref) / "crop" / f"{nm}.png").convert("RGB"); W, H = im.size
    import cv2
    a = np.asarray(im)[..., ::-1].copy(); m = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1 in HAPUS.get(nm, []): m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 255
    if m.any(): a = cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA)
    # latar di luar siluet diisi warna tepi mobil agar tidak ada garis latar di pinggir proyeksi
    mk = (np.asarray(Image.open(Path(ref) / "mask" / f"{nm}.png")) > 128).astype(np.uint8); mk = cv2.erode(mk, np.ones((7, 7)))
    from scipy.ndimage import distance_transform_edt
    idx = distance_transform_edt(1 - mk, return_distances=False, return_indices=True); a = a[idx[0], idx[1]]
    if nm == "m3_front": lb = cv2.cvtColor(a, cv2.COLOR_BGR2LAB); lb[..., 0] = cv2.createCLAHE(3.0, (6, 6)).apply(lb[..., 0]); a = cv2.cvtColor(lb, cv2.COLOR_LAB2BGR)      # kisi hitam di atas cat hitam: angkat kontras lokal
    im = Image.fromarray(a[..., ::-1])
    if nm in PELAT:
        x0, y0, x1, y1 = PELAT[nm]; b = [int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)]; w, h = b[2] - b[0], b[3] - b[1]; p = Image.new("RGB", (w * 4, h * 4), (12, 12, 13)); d = ImageDraw.Draw(p)
        d.rounded_rectangle([8, 8, w * 4 - 9, h * 4 - 9], 18, outline=(190, 190, 192), width=7)
        F = Path(__file__).resolve().parents[6] / "assets/fonts/Oswald-Bold.ttf"; d.text((w * 2, h * 2), pelat, font=ImageFont.truetype(str(F), int(h * 2.3)), fill=(225, 224, 220), anchor="mm"); im.paste(p.resize((w, h), Image.LANCZOS), b[:2])
    kc = Image.new("L", (W * 2, H * 2), 255); d = ImageDraw.Draw(kc)
    for q in KACA.get(nm, []): d.polygon([(a_ * W * 2, b_ * H * 2) for a_, b_ in q], fill=0)
    im = im.resize((W * 2, H * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 70, 2)); f = Path(kerja) / f"tex_{nm}.png"; im.putalpha(kc.filter(ImageFilter.GaussianBlur(1.5))); im.save(f); return f, W, H


def _mask(nm, ref): return np.asarray(Image.open(Path(ref) / "mask" / f"{nm}.png")) > 128


def _isi(m):
    from scipy.ndimage import binary_fill_holes; return binary_fill_holes(m)


def _halus(w, s):
    from scipy.ndimage import gaussian_filter1d; return gaussian_filter1d(w, s, mode="nearest")


def bodi(c, ref, h=.0125):
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, map_coordinates
    from skimage.measure import marching_cubes
    L, W, H = c["L"], c["W"], c["H"]; out = {}
    s = _isi(_mask(c["side"], ref)); ys, xs = np.where(s); sx0, sx1, sgnd = xs.min(), xs.max(), ys.max(); ppm = (sx1 - sx0 + 1) / L; ppz = ppm
    top = np.array([np.argmax(s[:, x]) if s[:, x].any() else s.shape[0] for x in range(s.shape[1])], float); bot = np.array([s.shape[0] - 1 - np.argmax(s[::-1, x]) if s[:, x].any() else 0 for x in range(s.shape[1])], float)
    # pusat roda: gugus kolom yang menyentuh tanah
    mid = int((sx0 + sx1) / 2); wc = []
    for p, q in ((sx0, mid), (mid, sx1)): bb = bot[p:q]; wc.append(p + np.where(bb > bb.max() - 4)[0].mean())
    k = int(.16 * ppm); hgt = _opening(sgnd - top, k); hgt = _halus(hgt, .008 * ppm); ztop = (sgnd - (sgnd - hgt)) / ppz
    ztop = ztop * (H / ztop.max())
    clr = np.median((sgnd - bot)[int(wc[0] + .5 * ppm):int(wc[1] - .5 * ppm)]) / ppz
    zbot = np.maximum((sgnd - bot) / ppz, clr * .92); X = np.arange(s.shape[1]); r = c.get("rban") or None
    Y = lambda px: (px - sx0) / ppm - L / 2
    # jari-jari ban diukur dari tinggi lebar pada garis pusat
    for w_ in wc:       # di atas ban, tepi bawah bodi diabaikan (dipotong lengkung roda)
        a = np.abs(X - w_) < .46 * ppm; zbot[a] = clr
    zbot = _halus(zbot, .01 * ppm)
    def lebar(nm):
        m = _isi(_mask(nm, ref)); ys, xs = np.where(m); g = ys.max(); ty = ys.min(); w = np.array([(np.where(q)[0].max() - np.where(q)[0].min()) / 2 if q.any() else 0 for q in m]); cx = np.array([(np.where(q)[0].max() + np.where(q)[0].min()) / 2 if q.any() else 0 for q in m])
        ant = np.where(w > w.max() * .3)[0].min(); H_ = g - ant; n = int(.27 / H * H_); wo = _opening(w, n); wo = _halus(wo, .035 / H * H_); cxm = np.median(cx[int(g - .55 * H_):g]); bw = wo[int(g - .60 * H_):int(g - .2 * H_)].max()
        return wo[ant:g][::-1] / bw * W / 2, (cxm, g, H_ / H, bw / (W / 2))
    wf, mf = lebar(c["front"]); wr, mr = lebar(c["rear"]); zz = lambda w: np.linspace(0, H, len(w))
    if c["top"]:
        m = _isi(_mask(c["top"], ref)); xx = np.where(m.any(0))[0]; w = np.array([np.where(m[:, x])[0].max() - np.where(m[:, x])[0].min() for x in xx], float) / 2; cy = np.array([(np.where(m[:, x])[0].max() + np.where(m[:, x])[0].min()) / 2 for x in xx]); w = _opening(w, int(.42 * len(xx) / L)); w = _halus(w, .02 * len(xx) / L); wt = w / w.max() * W / 2; yt = np.linspace(-L / 2, L / 2, len(xx)); mt = (xx[0], len(xx) / L, float(np.median(cy)), w.max() / (W / 2))
    else:
        yt = np.linspace(-L / 2, L / 2, 400); u = np.abs(yt) / (L / 2); wt = W / 2 * (1 - np.clip((u - .55) / .45, 0, 1) ** 2.6 * np.where(yt < 0, .30, .20)); mt = None
    gx = np.arange(-W / 2 - .06, W / 2 + .06, h); gy = np.arange(-L / 2 - .06, L / 2 + .06, h); gz = np.arange(clr * .5, H + .06, h)
    XX, YY, ZZ = np.meshgrid(gx, gy, gz, indexing="ij"); ax = np.abs(XX) / (W / 2)
    # ujung melengkung di denah: bagian luar mundur; atap & kap bermahkota
    ej = np.clip((np.abs(YY) - L * .30) / (L * .20), 0, 1); Yq = YY + np.sign(YY) * ej * (ax ** 2.4) * np.where(YY < 0, .30 if c['n'] == 'm3' else .22, .14); Zq = ZZ + .035 * ax ** 2
    yp = Y(X); zt = np.interp(Yq, yp, ztop, left=0, right=0); zb = np.interp(Yq, yp, zbot, left=clr, right=clr)
    # SDF 2D siluet samping
    ny, nz = len(gy) + 40, len(gz) + 40; ay = gy[0] - 20 * h + np.arange(ny) * h; az = gz[0] - 20 * h + np.arange(nz) * h
    Sm = np.stack([(az < np.interp(y, yp, ztop, left=-1, right=-1)) & (az > np.interp(y, yp, zbot)) for y in ay]); sd = (edt(Sm) - edt(~Sm)) * h; sd = gaussian_filter(sd, 2.2)
    dS = map_coordinates(sd, [((Yq - ay[0]) / h).ravel(), ((Zq - az[0]) / h).ravel()], order=1).reshape(XX.shape)
    b = np.clip(YY / (L * .5) * .5 + .5, 0, 1); wz = np.interp(ZZ, zz(wf), wf) * (1 - b) + np.interp(ZZ, zz(wr), wr) * b; dF = (wz - np.abs(XX)) * .92; dT = np.interp(YY, yt, wt) - np.abs(XX)
    belt = {"m3": .93, "innova": 1.12, "avanza": 1.10, "agya_gr": .98, "agya": .98}[c["n"]]; g0 = np.clip((ZZ - belt + .10) / .34, 0, 1); g0 = g0 * g0 * (3 - 2 * g0); yk = (YY - (.35 if c["n"] == "m3" else .45)) / (1.35 if c["n"] == "m3" else L * .37); dF = dF - wz * g0 * .17 * np.clip(np.abs(yk) - .30, 0, 1.2) ** 2     # kabin menyempit ke kaca depan & belakang
    def smin(a, b_, k): q = np.clip(.5 + .5 * (b_ - a) / k, 0, 1); return b_ * (1 - q) + a * q - k * q * (1 - q)
    d = smin(smin(dS, dF, .075), dT, .09)
    rr = {"m3": .338, "innova": .335, "avanza": .312, "agya_gr": .295, "agya": .295}[c["n"]]; wy = [Y(w) for w in wc]
    for y in wy: d = np.minimum(d, np.maximum(np.hypot(YY - y, ZZ - rr) - (rr + .045), (W / 2 - .34) - np.abs(XX)))
    d = gaussian_filter(d.astype(np.float32), 1.5); v, f, _, _ = marching_cubes(d, 0, spacing=(h, h, h)); v += [gx[0], gy[0], gz[0]]
    return dict(v=v, f=f[:, ::-1], wy=wy, r=rr, s=(sx0, sgnd, ppm, H / (hgt.max() / ppz)), F=mf, R=mr, T=mt, clr=clr, ztop=(yp, ztop))


def _pr(nm, col, rough, metal=0., coat=0., em=None, es=0.):
    m = bpy.data.materials.get(nm) or bpy.data.materials.new(nm); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .03
    if em: b.inputs["Emission Color"].default_value = (*em, 1); b.inputs["Emission Strength"].default_value = es
    return m


def _mat_bodi(n, tex, nyala):
    m = bpy.data.materials.new(f"bodi_{n}"); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; b = N["Principled BSDF"]; acc = None; kac = None
    for uv, (f, _, _) in tex.items():
        im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(f)); im.image.pack(); im.interpolation = "Cubic"; im.image.alpha_mode = "CHANNEL_PACKED"; im.extension = "EXTEND"; u = N.new("ShaderNodeUVMap"); u.uv_map = uv; K.new(u.outputs[0], im.inputs[0]); a = N.new("ShaderNodeAttribute"); a.attribute_name = "w_" + uv
        s = N.new("ShaderNodeVectorMath"); s.operation = "SCALE"; K.new(im.outputs[0], s.inputs[0]); K.new(a.outputs["Fac"], s.inputs["Scale"])
        z_ = N.new("ShaderNodeMath"); z_.operation = "MULTIPLY"; K.new(im.outputs[1], z_.inputs[0]); K.new(a.outputs["Fac"], z_.inputs[1])
        if kac is None: kac = z_.outputs[0]
        else: y_ = N.new("ShaderNodeMath"); K.new(kac, y_.inputs[0]); K.new(z_.outputs[0], y_.inputs[1]); kac = y_.outputs[0]
        if acc is None: acc = s.outputs[0]
        else: q = N.new("ShaderNodeVectorMath"); q.operation = "ADD"; K.new(acc, q.inputs[0]); K.new(s.outputs[0], q.inputs[1]); acc = q.outputs[0]
    dk = N.new("ShaderNodeAttribute"); dk.attribute_name = "gelap"; sep = N.new("ShaderNodeSeparateColor"); K.new(acc, sep.inputs[0])
    def mt(op, a, b_, c=None):
        q = N.new("ShaderNodeMath"); q.operation = op; q.use_clamp = op in ("SUBTRACT",) or False
        for i, z in enumerate((a, b_, c)):
            if z is None: continue
            if isinstance(z, (int, float)): q.inputs[i].default_value = z
            else: K.new(z, q.inputs[i])
        return q.outputs[0]
    R_, G_, B_ = sep.outputs; mx = mt("MAXIMUM", mt("MAXIMUM", R_, G_), B_); mn = mt("MINIMUM", mt("MINIMUM", R_, G_), B_)
    merah = N.new("ShaderNodeMapRange"); K.new(mt("SUBTRACT", R_, mt("MAXIMUM", G_, B_)), merah.inputs[0]); merah.inputs[1].default_value = .10; merah.inputs[2].default_value = .35
    putih = N.new("ShaderNodeMapRange"); K.new(mn, putih.inputs[0]); putih.inputs[1].default_value = .66; putih.inputs[2].default_value = .95; la = N.new("ShaderNodeAttribute"); la.attribute_name = "lampu"
    gm = N.new("ShaderNodeGamma"); gm.inputs[1].default_value = 1.12; K.new(acc, gm.inputs[0]); mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; K.new(dk.outputs["Fac"], mix.inputs[0]); K.new(gm.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (.004, .004, .005, 1); k2 = N.new("ShaderNodeMix"); k2.data_type = "RGBA"; K.new(kac, k2.inputs[0]); kg = N.new("ShaderNodeVectorMath"); kg.operation = "SCALE"; K.new(acc, kg.inputs[0]); kg.inputs["Scale"].default_value = .16; K.new(kg.outputs[0], k2.inputs[6]); K.new(mix.outputs[2], k2.inputs[7]); K.new(k2.outputs[2], b.inputs["Base Color"])
    rk = N.new("ShaderNodeMapRange"); K.new(kac, rk.inputs[0]); rk.inputs[3].default_value = .0; rk.inputs[4].default_value = .36; K.new(rk.outputs[0], b.inputs["Roughness"]); b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .035; b.inputs["Coat IOR"].default_value = 1.6
    kr = N.new("ShaderNodeMapRange"); K.new(mn, kr.inputs[0]); kr.inputs[1].default_value = .30; kr.inputs[2].default_value = .55; kr.inputs[4].default_value = .85; K.new(kr.outputs[0], b.inputs["Metallic"])
    cw = mt("SUBTRACT", 1.0, dk.outputs["Fac"]); K.new(cw, b.inputs["Coat Weight"])
    em = N.new("ShaderNodeMix"); em.data_type = "RGBA"; K.new(merah.outputs[0], em.inputs[0]); em.inputs[6].default_value = (.86, .93, 1, 1); em.inputs[7].default_value = (1, .035, .02, 1); K.new(em.outputs[2], b.inputs["Emission Color"])
    es = mt("MULTIPLY", mt("MAXIMUM", mt("MULTIPLY", merah.outputs[0], .55), mt("MULTIPLY", putih.outputs[0], 5.0)), la.outputs["Fac"]); K.new(mt("MULTIPLY", es, float(nyala)), b.inputs["Emission Strength"]); return m


def _mesh(nm, v, f, mat, root=None, smooth=True):
    me = bpy.data.meshes.new(nm); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(int(i) for i in q) for q in f]); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o.parent = root
    if smooth: me.shade_smooth()
    return o


def _lathe(prof, n=96):      # prof: (x sumbu roda, r)
    v = [(x, r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n) for x, r in prof]; m = len(prof); return v, [(i * m + j, i * m + j + 1, ((i + 1) % n) * m + j + 1, ((i + 1) % n) * m + j) for i in range(n) for j in range(m - 1)]


VELG = {  # jumlah jari, lebar pangkal/ujung, puntir (rad), warna muka, cabang dua
    "m3": (10, .020, .030, .0, "hitam", True), "innova": (10, .030, .046, .10, "poles", False), "avanza": (8, .050, .062, .0, "poles", True), "agya": (8, .034, .056, .34, "poles", False)}


def roda(nm, r, lebar, gaya, sisi, root, kaliper=None):
    karet = _pr("karet", (.012, .012, .012), .78); hitam = _pr("velg_hitam", (.012, .012, .014), .22, .6, .6); poles = _pr("velg_poles", (.62, .63, .66), .20, 1.0); cak = _pr("cakram", (.42, .42, .43), .28, 1.0); gelap = _pr("rongga", (.006, .006, .006), .9)
    R = r * (.735 if gaya == "m3" else .665); w = lebar / 2; rd = bpy.data.objects.new(nm, None); bpy.context.scene.collection.objects.link(rd); rd.parent = root; S = sisi
    pf = [(-w * .92, R * .985), (-w * 1.02, R * 1.03), (-w * 1.06, (R + r) / 2), (-w * .98, r * .965), (-w * .84, r * .994), (-w * .52, r), (-w * .50, r * .972), (-w * .44, r * .972), (-w * .42, r), (-.012, r), (-.010, r * .972), (.010, r * .972), (.012, r), (w * .42, r), (w * .44, r * .972), (w * .50, r * .972), (w * .52, r), (w * .84, r * .994), (w * .98, r * .965), (w * 1.06, (R + r) / 2), (w * 1.02, R * 1.03), (w * .92, R * .985)]
    v, f = _lathe(pf, 120); _mesh(nm + "_ban", v, f, karet, rd); q = lambda x: S * x
    v, f = _lathe([(q(w * .95), R * 1.0), (q(w * .97), R * .985), (q(w * .90), R * .955), (q(w * .55), R * .935), (q(-w * .8), R * .92)], 120); _mesh(nm + "_bibir", v, f, poles if VELG[gaya][4] == "poles" else hitam, rd)
    v, f = _lathe([(q(-w * .1), .0), (q(-w * .1), R * .93)], 64); _mesh(nm + "_dalam", v, f, gelap, rd)
    n, a0, a1, tw, muka, cab = VELG[gaya]; V, F, F2 = [], [], []
    def jari(th0, th1, wa, wb, muka_x):
        base = len(V); M = 12
        for i in range(M + 1):
            t = i / M; rr = R * (.13 + .835 * t); th = th0 + (th1 - th0) * t + tw * math.sin(t * math.pi * .5); hw = (wa + (wb - wa) * t ** 1.4) / 2; xf = muka_x(t); 
            for sx, dx in ((-1, 0), (-.72, .010), (.72, .010), (1, 0), (1, -.030), (-1, -.030)): V.append((q(xf + dx), rr * math.cos(th) - sx * hw * math.sin(th), rr * math.sin(th) + sx * hw * math.cos(th)))
        for i in range(M):
            for j in range(6): (F2 if j == 1 else F).append((base + i * 6 + j, base + i * 6 + (j + 1) % 6, base + (i + 1) * 6 + (j + 1) % 6, base + (i + 1) * 6 + j))
    mx = lambda t: w * (.70 + .22 * t ** 2 - .10 * math.sin(math.pi * t))
    for i in range(n):
        th = 2 * math.pi * i / n; sp = math.pi / n
        if cab: jari(th - sp * .10, th - sp * .46, a0, a1 * .62, mx); jari(th + sp * .10, th + sp * .46, a0, a1 * .62, mx)
        else: jari(th, th, a0, a1, mx)
    o = _mesh(nm + "_jari", V, F + F2, hitam, rd, False); o.data.materials.append(poles)
    if muka == "poles":
        for p in list(o.data.polygons)[len(F):]: p.material_index = 1
    v, f = _lathe([(q(w * .84), .0), (q(w * .84), R * .10), (q(w * .80), R * .135), (q(w * .60), R * .19), (q(w * .2), R * .20)], 48); _mesh(nm + "_naf", v, f, hitam, rd)
    for i in range(5): a = 2 * math.pi * i / 5; bpy.ops.mesh.primitive_cylinder_add(radius=.009, depth=.02, location=(q(w * .76), R * .155 * math.cos(a), R * .155 * math.sin(a)), rotation=(0, math.pi / 2, 0)); b = bpy.context.object; b.data.materials.append(cak); b.parent = rd
    v, f = _lathe([(q(w * .30), R * .2), (q(w * .30), R * .74), (q(w * .12), R * .74), (q(w * .12), R * .2)], 72); _mesh(nm + "_cakram", v, f, cak, rd)
    return rd


def _kaliper(root, x, y, r, R, sisi, col, dep):
    m = _pr("kaliper_" + ("m" if col[0] > .3 else "k"), col, .3, .1, .8); V, F = [], []; n = 14; a0, a1 = (math.radians(-38), math.radians(38)); s0 = 0 if dep else math.pi
    for i in range(n + 1):
        a = s0 + a0 + (a1 - a0) * i / n
        for dx, rr in ((.075, R * .50), (.075, R * .80), (.0, R * .80), (.0, R * .50)): V.append((x + sisi * dx, y + rr * math.cos(a), r + rr * math.sin(a)))
    for i in range(n):
        for j in range(4): F.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j))
    F += [(0, 1, 2, 3), tuple(n * 4 + j for j in (3, 2, 1, 0))]; o = _mesh("kaliper", V, F, m, root, False); b = o.modifiers.new("b", "BEVEL"); b.width = .008; b.segments = 3


def buat(n, ref, kerja, nyala=1.0):
    c = dict(MOBIL[n], n=n); Path(kerja).mkdir(parents=True, exist_ok=True); npz = Path(kerja) / f"bodi_{n}.npy"
    if npz.exists(): g = np.load(npz, allow_pickle=True).item()
    else: g = bodi(c, ref); np.save(npz, g, allow_pickle=True)
    v, f = g["v"], g["f"]; L, W, H = c["L"], c["W"], c["H"]; root = bpy.data.objects.new("MOBIL_" + n, None); bpy.context.scene.collection.objects.link(root)
    tex = {k: _tekstur(c[q], ref, kerja, c["pelat"]) for k, q in (("S", "side"), ("F", "front"), ("R", "rear"), ("T", "top")) if c[q]}
    o = _mesh("bodi_" + n, v, f, _mat_bodi(n, tex, nyala), root); me = o.data; no = np.zeros(len(v) * 3, np.float32); me.vertices.foreach_get("normal", no); no = no.reshape(-1, 3); x, y, z = v.T
    if (no * v).sum() < 0: no = -no; me.flip_normals()
    uv = {}; sx0, gnd, ppm, kz = g["s"]; _, w_, h_ = tex["S"]; uv["S"] = ((sx0 + (y + L / 2) * ppm) / w_, 1 - (gnd - z / kz * ppm) / h_)
    for k, sg in (("F", 1), ("R", -1)): cx, gn, pz, px = g[k]; _, w_, h_ = tex[k]; uv[k] = ((cx + sg * x * px) / w_, 1 - (gn - z * pz) / h_)
    if "T" in tex: x0, pl, cy, pw = g["T"]; _, w_, h_ = tex["T"]; uv["T"] = ((x0 + (y + L / 2) * pl) / w_, 1 - (cy - x * pw) / h_)
    wS = np.abs(no[:, 0]) ** 1.0; wF = np.clip(-no[:, 1], 0, 1); wR = np.clip(no[:, 1], 0, 1); wT = np.clip(no[:, 2], 0, 1)
    if "T" not in tex: wF = wF + wT * (y < g["wy"][0] + 1.35) * 1.0; wT = wT * 0
    wt = {"S": wS * 1.0, "F": wF * 1.05, "R": wR * 1.05, "T": wT * 1.02}; wt = {k: q ** 14 for k, q in wt.items() if k in tex}; tot = sum(wt.values()) + 1e-6
    lp = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lp)
    for k in tex:
        u = me.uv_layers.new(name=k); u.data.foreach_set("uv", np.stack(uv[k], 1)[lp].astype(np.float32).ravel()); a = me.attributes.new("w_" + k, "FLOAT", "POINT"); a.data.foreach_set("value", (wt[k] / tot).astype(np.float32))
    dk = (z < g["clr"] + .03) & (no[:, 2] < -.3)
    for q in g["wy"]: dk |= (np.hypot(y - q, z - g["r"]) < g["r"] + .058) & (np.abs(no[:, 0]) < .80)
    dk = dk.astype(np.float32)
    if "T" not in tex: dk = np.maximum(dk, (np.clip(no[:, 2], 0, 1) > .75) * (y > g["wy"][0] + 1.35) * .0)
    me.attributes.new("gelap", "FLOAT", "POINT").data.foreach_set("value", dk); lm = ((y < -L / 2 + 1.05) | (y > L / 2 - .75)) & (z > .28) & (z < H * .74); me.attributes.new("lampu", "FLOAT", "POINT").data.foreach_set("value", lm.astype(np.float32))
    # kolong gelap + roda + kaliper
    xw = W / 2 - c["ban"] / 2 - .022
    for i, yy in enumerate(g["wy"]):
        for s in (-1, 1): rd = roda(f"roda_{'DB'[i]}{'KR'[s > 0]}", g["r"], c["ban"], c["velg"], s, root); rd.location = (s * xw, yy, g["r"]); _kaliper(root, s * (xw + c["ban"] * .02), yy, g["r"], g["r"] * .72, s, (.55, .012, .01) if n == "m3" else (.05, .05, .055), i == 0)
    # spion
    spion = {"m3": (-.62, .97), "innova": (-.72, 1.17), "avanza": (-.62, 1.17), "agya_gr": (-.55, 1.03), "agya": (-.55, 1.03)}[n]; cat = _pr("cat_hitam", (.006, .006, .007), .3, 0, 1); krom = _pr("krom", (.75, .76, .78), .08, 1); kaca = _pr("cermin", (.6, .65, .7), .02, 1)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(s * (W / 2 + .085), spion[0], spion[1])); q = bpy.context.object; q.scale = (.235, .115, .145); bpy.ops.object.transform_apply(scale=True, location=False)
        for vt in q.data.vertices:
            if vt.co.y < 0: vt.co.x *= .78; vt.co.z *= .74
            if vt.co.x * s < 0: vt.co.z *= .72
        b = q.modifiers.new("s", "SUBSURF"); b.levels = b.render_levels = 3; q.data.polygons.foreach_set("use_smooth", [True] * len(q.data.polygons)); q.data.materials.append(krom if n == "innova" else cat); q.parent = root
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.5, location=(s * (W / 2 + .083), spion[0] + .047, spion[1])); q = bpy.context.object; q.scale = (.165, .012, .095); q.data.materials.append(kaca); q.parent = root; bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cube_add(size=1, location=(s * (W / 2 - .05), spion[0] + .0, spion[1] - .06)); q = bpy.context.object; q.scale = (.16, .06, .035); q.data.materials.append(cat); q.parent = root; b = q.modifiers.new("b", "BEVEL"); b.width = .1; b.segments = 3
    root["jari"] = g["r"]; root["sumbu"] = [float(q) for q in g["wy"]]; return root


def jalan(root, jarak):
    """putar keempat roda sesuai jarak tempuh (m), maju = -Y lokal."""
    for o in root.children:
        if o.name.startswith("roda_"): o.rotation_euler.x = jarak / root["jari"]


if __name__ == "__main__":
    n, ref, kerja, out = sys.argv[1:5]; sud = [float(q) for q in (sys.argv[5] if len(sys.argv) > 5 else "35").split(",")]; W_, sp, ut = (int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])) if len(sys.argv) > 8 else (900, 32, 0)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = buat(n, ref, kerja); sc.render.engine = "CYCLES"; sc.cycles.samples = sp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
    if ut: sc.render.threads_mode = "FIXED"; sc.render.threads = ut
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(_pr("lantai", (.035, .036, .04), .16)); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .13, .20, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .35
    for loc, e, sx, sy, col in (((0, 0, 4.6), 330, 1.2, 6, (1, .95, .9)), ((-5, -3, 2.6), 300, .8, 4, (1, .86, .68)), ((5, -2, 2.2), 260, .8, 5, (.72, .84, 1)), ((0, 6.5, 3), 260, 6, .7, (.8, .88, 1)), ((0, -8, 2.4), 200, 7, .5, (1, .93, .85))):
        l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy; l.color = col; q = bpy.data.objects.new("a", l); q.location = loc; q.rotation_euler = (Vector((0, 0, .6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(q)
    cd = bpy.data.cameras.new("c"); cd.lens = 62; cm = bpy.data.objects.new("c", cd); sc.collection.objects.link(cm); sc.camera = cm; sc.render.resolution_x = W_; sc.render.resolution_y = int(W_ * .56); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    for a in sud:
        t = math.radians(a); D = 9.6; cm.location = (-D * math.sin(t), -D * math.cos(t), 1.35); cm.rotation_euler = (Vector((0, 0, .68)) - cm.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{out}/{n}_{int(a)}.png"; bpy.ops.render.render(write_still=True)
