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
