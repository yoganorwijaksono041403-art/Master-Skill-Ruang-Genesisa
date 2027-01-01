"""PLAT dari pindaian 360 derajat lokasi nyata (Poly Haven, CC0) -> plate.png, depth.npy, cam.json. Tanpa Blender, ±2 detik per sudut.
  stasiun: {set: "foto360:hamburg_hbf", arah: .66, jauh: 30}
arah 0..1 = letak tengah bingkai pada panorama · kamera: {jarak: 4.2, tinggi: 1.55, naik: 2 (derajat), lens: 24} · jauh = jarak dinding/kaki langit (m): ruangan 6-10, luar 40-200
ev = terang (stop) · kabut: 0..1, warna_kabut · basah: 0..1 (genangan memantulkan sekitar) · kabur: 1 (kedalaman bidang) · malam: 0..1 (siang -> malam biru) · warna: [r, g, b]
Titik (0, 0) = tempat tokoh. Lantai dihitung dari tinggi kamera, jadi kaki menapak dan paralaks mengikuti jarak."""
import json, math
import cv2, numpy as np
def unduh_gambar(n):
    import sys; from pathlib import Path; sys.path.append(str(Path(__file__).resolve().parent / "set/kota")); import unduh
    p = unduh.PH / "pano" / f"{n}.jpg"; return cv2.imread(str(p if p.exists() else unduh._get(unduh._files(n)["tonemapped"]["url"], p)))
def _derau(x, y, benih=3):
    r = np.random.default_rng(benih).random((256, 256)).astype(np.float32); o = 0
    for k, a in ((.35, .55), (.9, .28), (2.6, .17)): o = o + a * cv2.remap(r, (x * k % 255).astype(np.float32), (y * k % 255).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
    return o
def render(d, o, prev=False):
    n = d["set"].split(":", 1)[1]; km = d.get("kamera") or {}; D, hc, naik, lens = float(km.get("jarak", 4.2)), float(km.get("tinggi", 1.55)), math.radians(float(km.get("naik", 2))), float(km.get("lens", 24)); jauh = float(d.get("jauh", 40)); w = 396 if prev else 1188; h = w * 16 // 9
    a = unduh_gambar(n); a = (a.astype(np.float32) / 255) ** 2.2; Ha, Wa = a.shape[:2]; f = lens / 36 * h; X, Y = np.meshgrid((np.arange(w) + .5 - w / 2) / f, (h / 2 - np.arange(h) - .5) / f); c, s = math.cos(naik), math.sin(naik); dx, dy, dz = X, c - Y * s, s + Y * c; arah = float(d.get("arah", .5))
    def ambil(x, y, z, kabur=0):
        u = (arah + np.arctan2(x, y) / (2 * np.pi)) % 1; v = .5 - np.arctan2(z, np.hypot(x, y)) / np.pi; b = a if not kabur else kecil; return cv2.remap(b, (u * b.shape[1] - .5).astype(np.float32), (v * b.shape[0] - .5).astype(np.float32), cv2.INTER_AREA if kabur else cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
    kecil = cv2.GaussianBlur(cv2.resize(a, (Wa // 4, Ha // 4), interpolation=cv2.INTER_AREA), (0, 0), 3)
    if prev: a = cv2.resize(a, (Wa // 3, Ha // 3), interpolation=cv2.INTER_AREA)
    im = np.clip(ambil(dx, dy, dz), 0, None); tanah = np.where(dz < -1e-3, hc / np.maximum(-dz, 1e-3), 1e9); z = np.minimum(tanah, jauh / np.maximum(dy, .05)); lantai = tanah <= z + 1e-6
    langit = dz > .10; z = np.where(langit & (jauh > 25), np.maximum(z, 400), z)          # z = jarak sepanjang sumbu kamera (arah sinar dinormalkan ke depan = 1)
    if d.get("basah"):
        gx, gy = dx * tanah, dy * tanah; q = np.clip((_derau(np.where(lantai, gx, 0) + 40, np.where(lantai, gy, 0) + 40) - .47) * 9, 0, 1) * lantai; cr = 1 - np.abs(dz) / np.sqrt(dx * dx + dy * dy + dz * dz); fr = (.10 + .90 * cr ** 3) * float(d["basah"]); g = .012 * (_derau(np.where(lantai, gx * 6, 0) + 90, np.where(lantai, gy * 6, 0) + 90, 5) - .5)
        r = np.clip(ambil(dx + g, dy, -dz + g), 0, None); k = (fr * (.35 + .65 * q))[..., None]; im = np.where(lantai[..., None], im * (1 - .42 * float(d["basah"])) * (1 - k) + r * k * 1.15, im)
    im = im * 2 ** float(d.get("ev", 0)) * np.array(d.get("warna", (1, 1, 1)), np.float32)[::-1]
    if d.get("malam"): m = float(d["malam"]); L = im.mean(2, keepdims=True); im = im * (1 - m) + (im * .35 + L * .65) * np.array((1.35, .92, .70)) * .16 * m + np.clip(im - .72, 0, None) * np.array((.5, .85, 1.25)) * 1.6 * m
    if d.get("kabut"):
        t = np.minimum(z, 260) * np.sqrt(1 + X ** 2 + Y ** 2); k = 1 - np.exp(-np.maximum(t - 3.5, 0) * .028 * float(d["kabut"])); k = np.where(dz > 0, k * np.exp(-np.maximum(dz, 0) * 3.4), k); k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), sigmaX=1, sigmaY=h * .012)[..., None]; im = im * (1 - k) + np.array(d.get("warna_kabut", (.70, .74, .80)))[::-1] * k
    kb = float(d.get("kabur", 1))
    if kb: b = cv2.GaussianBlur(im.astype(np.float32), (0, 0), h * .0021 * kb); e = np.clip((z - D * 1.25) / (D * 1.6), 0, 1); e = cv2.GaussianBlur(e.astype(np.float32), (0, 0), h * .004)[..., None]; im = im * (1 - e) + b * e
    o.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(o / "plate.png"), (np.clip(im, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)); np.save(o / "depth.npy", np.clip(z, .3, 900).astype(np.float32))
    json.dump(dict(f=f, cx=w / 2, cy=h / 2, w=w, h=h, wref=w, M=[[1, 0, 0, 0], [0, -s, -c, -D], [0, c, -s, hc], [0, 0, 0, 1]], layar=None, fokus=D), open(o / "cam.json", "w"))
def dunia(d, o, prev=False):
    """plat diam dari set modul dunia-3d: {set: "dunia3d:laut", isi: {badai: true}, detik: 1.5, jauh: 80}"""
    import os, subprocess, tempfile; from pathlib import Path
    akar = Path(__file__).resolve().parents[5]; w = 396 if prev else 1188; h = w * 16 // 9; n = d["set"].split(":", 1)[1]; k = int(float(d.get("detik", 1.5)) * 30); h += h % 2
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "s.json").write_text(json.dumps(dict(set=n, dur=6, fps=30, **(d.get("isi") or {})))); subprocess.run([str(akar / ".venv-blender/bin/python"), str(akar / ".claude/skills/dunia-3d/scripts/dunia3d.py"), t + "/s.json", t, "--ukuran", f"{w}x{h}", "--sampel", "12" if prev else "40", "--frame", str(k)], check=True, capture_output=True)
        a = cv2.imread(str(next(Path(t).glob("f*.png"))))
    o.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(o / "plate.png"), a); f = 24 / 36 * h; np.save(o / "depth.npy", np.full((h, w), float(d.get("jauh", 60)), np.float32)); json.dump(dict(f=f, cx=w / 2, cy=h / 2, w=w, h=h, wref=w, M=[[1, 0, 0, 0], [0, 0, -1, -4], [0, 1, 0, 1.5], [0, 0, 0, 1]], layar=None, fokus=40), open(o / "cam.json", "w"))


# ---------------------------------------------------------------- KAMERA BEBAS di dalam pindaian 360 derajat
# Foto diproyeksikan ke lantai + dinding silinder berjari-jari `jauh`, jadi kamera boleh berpindah, naik, memutar, dan miring; lantai dan latar bergeser berbeda.
GERAK = dict(                     # nilai awal -> akhir. putar = derajat mengitari sasaran, jarak = kali jarak plat, tinggi (m), bidik = tinggi titik yang dituju (m), guling = derajat, lensa = kali
    orbit=dict(putar=(-26, 16), jarak=(1.06, .94)), orbit_balik=dict(putar=(24, -14), jarak=(1.0, 1.0)), crane=dict(tinggi=(2.5, 1.4), putar=(-8, 4), jarak=(1.25, 1.0)), crane_naik=dict(tinggi=(1.1, 2.5), jarak=(.95, 1.4), putar=(0, 10)),
    rendah=dict(tinggi=(.32, .42), bidik=(1.12, 1.18), jarak=(1.0, .84), putar=(-10, 4)), atas=dict(tinggi=(2.5, 2.3), jarak=(1.0, .85), putar=(12, -4)), masuk=dict(jarak=(1.32, .74), putar=(-4, 3)), keluar=dict(jarak=(.72, 1.38), putar=(3, -5)),
    vertigo=dict(jarak=(1.55, .80), lensa=(1.48, .80)), geser=dict(samping=(-.62, .50)), geser_balik=dict(samping=(.60, -.48)), miring=dict(guling=(-7, -4), jarak=(1.0, .88), tinggi=(.9, 1.0)), genggam=dict(jarak=(1.0, .94), goyang=(1.0, 1.0)),
    dekat=dict(jarak=(.62, .52), bidik=(1.30, 1.34), putar=(-7, 5)), diam=dict(jarak=(1.0, .97)))
_P = {}
def _pano(d, W):
    """panorama linear (tajam + kabur) dalam ukuran yang cukup untuk lebar W"""
    n = d["set"].split(":", 1)[1]; kb = float(d.get("kabur", 1)); K = (n, W, kb)
    if K not in _P:
        while len(_P) > 1: _P.pop(next(iter(_P)))
        a = unduh_gambar(n); m = 8192 if W > 700 else 4096
        if a.shape[1] > m: a = cv2.resize(a, (m, m // 2), interpolation=cv2.INTER_AREA)
        pad = 256; w3 = np.concatenate([a[:, -pad:], a, a[:, :pad]], 1); b = cv2.GaussianBlur(cv2.resize(w3, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), m / 8192 * 1.5 * kb + .2); b = b[:, pad // 4:-(pad // 4)]; _P[K] = (a, b)
    return _P[K]
def _halus(u): return u * u * (3 - 2 * u)
def kamera(d, z, u, T, lama, sasaran, sama=False):
    """keadaan kamera pada bagian u (0..1) dari shot: dict C, arah, naik, guling, f"""
    km = d.get("kamera") or {}; D = float(km.get("jarak", 3.0)); g = z.get("kam", d.get("kam", "masuk")); g = [g] if isinstance(g, (str, dict)) else g; S = {}
    for q in g: S.update(GERAK[q] if isinstance(q, str) else {k: tuple(v) if isinstance(v, list) else v if isinstance(v, str) else (v, v) for k, v in q.items() if k != "gerak"} if "gerak" not in q else {**GERAK[q["gerak"]], **{k: tuple(v) if isinstance(v, list) else (v, v) for k, v in q.items() if k != "gerak"}})
    e = .55 * u + .45 * _halus(u); nil = lambda k, b: (lambda a: a[0] + (a[1] - a[0]) * e)(S.get(k, (b, b)))
    th = math.radians(nil("putar", 0)); r = D * nil("jarak", 1); h = nil("tinggi", float(km.get("tinggi", 1.5))); bz = nil("bidik", float(km.get("bidik", .98))); sm = nil("samping", 0) * D * .33; gy = nil("goyang", .22)
    n = lambda s, k: gy * (math.sin(T * 1.9 * k + s) + .55 * math.sin(T * 3.1 * k + s * 2.3)) * .010
    sx, sy = sasaran; C = np.array((sx + math.sin(th) * r + sm + n(1, 1), sy - math.cos(th) * r + n(4, .8) * .5, h + n(2, 1.1)))
    q0 = np.array((0, -float(km.get("jarak", 3.0)))); j = max(1.2, float(d.get("jauh", 40)) - .7); v = C[:2] - q0; m = np.hypot(*v)
    if m > j * .8: C[:2] = q0 + v * j * .8 / m          # jangan menembus dinding
    B = np.array((sx + sm * .72 + nil("geser_x", 0), sy, bz)); v = B - C; ar = math.atan2(v[0], v[1]) + n(6, .9) * .7; nk = math.atan2(v[2], np.hypot(v[0], v[1])) + n(8, 1) * .7
    for k, tn in (("sapu_masuk", 1), ("sapu_keluar", -1)):          # whip pan di potongan
        if z.get(k): t = (T - z["t"]) if tn == 1 else z["t"] + lama - T; x = max(0.0, 1 - t / .24); ar += tn * -float(z[k]) * math.radians(46) * x ** 2.2
    return dict(C=C, arah=ar, naik=nk, guling=math.radians(nil("guling", 0)), f=float(km.get("lens", 24)) / 36 * nil("lensa", 1))
def hidup(d, k, W, H, mb=None):
    """satu gambar dari kamera k -> (gambar linear-layar 0..1 RGB, kebalikan kedalaman, M kamera->dunia, f piksel). mb = keadaan kamera sesaat sebelumnya (kabur gerak)"""
    a, b = _pano(d, W); Ha, Wa = a.shape[:2]; hb, wb = b.shape[:2]; km = d.get("kamera") or {}; hp = float(km.get("pusat", 1.55)); Pc = np.array((0, -float(km.get("jarak", 3.0)), hp)); R_ = float(d.get("jauh", 40)); arah = float(d.get("arah", .5)); f = k["f"] * H
    def basis(k):
        sa, ca, sn, cn = math.sin(k["arah"]), math.cos(k["arah"]), math.sin(k["naik"]), math.cos(k["naik"]); F = np.array((sa * cn, ca * cn, sn)); R = np.array((ca, -sa, 0.0)); U = np.cross(R, F); return R, U, F
    q = 2; w, h = W // q + 1, H // q + 1
    def peta(k):
        R, U, F = basis(k); X, Y = np.meshgrid(((np.arange(w) + .5) * q - W / 2) / f, (H / 2 - (np.arange(h) + .5) * q) / f); X, Y = X.astype(np.float32), Y.astype(np.float32); dx, dy, dz = (X * R[i] + Y * U[i] + F[i] for i in range(3)); C = k["C"] - Pc; A_ = dx * dx + dy * dy + 1e-9; B_ = dx * C[0] + dy * C[1]; tw = (-B_ + np.sqrt(np.maximum(B_ * B_ - A_ * (C[0] ** 2 + C[1] ** 2 - R_ ** 2), 0))) / A_
        tl = np.where(dz < -1e-4, -k["C"][2] / np.minimum(dz, -1e-4), 1e9); t = np.minimum(tw, tl); lantai = tl < tw; px, py, pz = C[0] + dx * t, C[1] + dy * t, C[2] + dz * t; u = arah + np.arctan2(px, py) / (2 * np.pi); v = .5 - np.arctan2(pz, np.hypot(px, py)) / np.pi; return u.astype(np.float32), v.astype(np.float32), t.astype(np.float32), lantai, dz, C[0] + dx * t, C[1] + dy * t
    def ambil(u, v, src, W2, H2):
        uu = np.unwrap(np.unwrap(u, axis=1, period=1.0), axis=0, period=1.0); uu = uu - math.floor(float(uu.min())); mx = cv2.resize(uu, (w * q, h * q), interpolation=cv2.INTER_LINEAR)[:H, :W]; my = cv2.resize(v, (w * q, h * q), interpolation=cv2.INTER_LINEAR)[:H, :W]; return cv2.remap(src, (mx * W2 - .5) % W2, my * H2 - .5, cv2.INTER_LINEAR if src is b else cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
    u, v, t, lantai, dz, gx, gy = peta(k); cepat = 0 if mb is None else math.hypot(k["arah"] - mb["arah"], k["naik"] - mb["naik"]) * f
    im = ambil(u, v, a, Wa, Ha).astype(np.float32) / 255
    fok = float(km.get("fokus") or np.hypot(k["C"][0], k["C"][1])); e = np.clip((t - fok * 1.2) / (fok * 1.5), 0, 1) * (1 if float(d.get("kabur", 1)) else 0); e = cv2.resize(cv2.GaussianBlur(e.astype(np.float32), (0, 0), max(1, h * .004)), (w * q, h * q))[:H, :W, None]
    kb = ambil(u, v, b, wb, hb).astype(np.float32) / 255; im = im * (1 - e) + kb * e
    if cepat > 14:          # kabur gerak mengikuti arah sapuan kamera
        n = 7; im2 = im * 0
        for i in range(n): dxp = (i / (n - 1) - .5) * (k["arah"] - mb["arah"]) * f * .75; im2 += cv2.warpAffine(kb, np.float32([[1, 0, dxp], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        im = im2 / n
    im = im ** 2.2; bsr = lambda x: cv2.resize(x.astype(np.float32), (w * q, h * q), interpolation=cv2.INTER_LINEAR)[:H, :W]
    if d.get("basah"):
        bs = float(d["basah"]); R, U, F = basis(k); X, Y = np.meshgrid(((np.arange(w) + .5) * q - W / 2) / f, (H / 2 - (np.arange(h) + .5) * q) / f); dx, dy = X * R[0] + Y * U[0] + F[0], X * R[1] + Y * U[1] + F[1]; gn = np.clip((_derau(np.where(lantai, gx, 0) + 40, np.where(lantai, gy, 0) + 40) - .47) * 9, 0, 1); cr = 1 - np.abs(dz) / np.sqrt(dx * dx + dy * dy + dz * dz); fr = (.10 + .90 * cr ** 3) * bs; r = ambil((arah + np.arctan2(dx, dy) / (2 * np.pi)).astype(np.float32), (.5 - np.arctan2(np.maximum(-dz, .002), np.hypot(dx, dy)) / np.pi).astype(np.float32), b, wb, hb).astype(np.float32) / 255; kk = bsr(fr * (.35 + .65 * gn) * lantai)[..., None]; ln = bsr(lantai)[..., None]; im = im * (1 - .42 * bs * ln) * (1 - kk) + r ** 2.2 * kk * 1.15
    im = im * 2 ** float(d.get("ev", 0)) * np.array(d.get("warna", (1, 1, 1)), np.float32)[::-1]
    if d.get("malam"): m = float(d["malam"]); L = im.mean(2, keepdims=True); im = im * (1 - m) + (im * .35 + L * .65) * np.array((1.35, .92, .70), np.float32) * .16 * m + np.clip(im - .72, 0, None) * np.array((.5, .85, 1.25), np.float32) * 1.6 * m
    if d.get("kabut"): tt = np.minimum(t, 260); kf = 1 - np.exp(-np.maximum(tt - 3.5, 0) * .028 * float(d["kabut"])); kf = np.where(dz > 0, kf * np.exp(-np.maximum(dz, 0) * 3.4), kf); kf = bsr(cv2.GaussianBlur(kf.astype(np.float32), (0, 0), sigmaX=1, sigmaY=h * .012))[..., None]; im = im * (1 - kf) + np.array(d.get("warna_kabut", (.70, .74, .80)), np.float32)[::-1] * kf
    zz = np.where((dz > .10) & (R_ > 25), np.maximum(t, 400), t); inv = bsr(1 / np.maximum(zz, .2)); R, U, F = basis(k); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = R, U, -F, k["C"]
    return (np.clip(im, 0, 1) ** (1 / 2.2))[:, :, ::-1].astype(np.float32).copy(), inv, M, f
