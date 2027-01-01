"""GAYA SINEMA RUANG GENESIS: tampilan merek di atas gambar jadi (film.yaml: gaya: genesis). Bayangan teal gelap, cahaya emas, halasi hangat, berkas cahaya dari sumber terang di gambar.
Juga cahaya tokoh otomatis dari pindaian 360 derajat (`cahaya: otomatis`): arah, warna kunci, isi, dan cahaya tepi diambil dari lokasi itu sendiri."""
import math
import cv2, numpy as np
GAYA = dict(genesis=dict(teduh=(.90, 1.02, 1.13), terang=(1.09, 1.01, .86), kuat=.62, berkas=.36, halasi=.30, kontras=1.07), dingin=dict(teduh=(.88, 1.0, 1.16), terang=(1.0, 1.01, 1.0), kuat=.7, berkas=.2, halasi=.2, kontras=1.08), hangat=dict(teduh=(1.02, .98, .96), terang=(1.12, 1.01, .82), kuat=.6, berkas=.45, halasi=.38, kontras=1.03))
def terapkan(a, nama, W, H):
    g = GAYA[nama]; l = (a @ np.array((.30, .59, .11), np.float32))[..., None]; k = np.clip((l - .12) / .62, 0, 1); k = k * k * (3 - 2 * k); t = np.array(g["teduh"], np.float32) * (1 - k) + np.array(g["terang"], np.float32) * k; a = a * (1 + (t - 1) * g["kuat"])
    w, h = W // 8, H // 8; s = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); c = np.clip(s - .66, 0, 1); m = float(c.sum())
    if m > 1:
        y, x = np.mgrid[0:h, 0:w]; q = c.sum(2) ** 2 + 1e-9; q[int(h * .62):] *= .1; cx, cy = float((x * q).sum() / q.sum()), float((y * q).sum() / q.sum()); r = c.copy(); z = c.copy()
        for i in range(4):          # berkas: gambar terang ditarik menjauhi sumbernya
            f = 1 + .055 * 2 ** i; z = (z + cv2.warpAffine(z, np.float32([[f, 0, cx * (1 - f)], [0, f, cy * (1 - f)]]), (w, h))) * .5
        sebar = min(1.0, .10 * w * h / (float((c.max(2) > .12).sum()) + 1)); r = cv2.GaussianBlur(z, (0, 0), 1.5) * g["berkas"] * (.35 + .65 * sebar) + cv2.GaussianBlur(c, (0, 0), w * .045) * np.array((1.15, .78, .48), np.float32) * g["halasi"]; a = a + cv2.resize(r, (W, H)) * (1 - np.clip(a, 0, 1) * .6)
    return np.clip((a - .46) * g["kontras"] + .46, 0, 1)
_L = {}
def cahaya_lokasi(d, arah_kamera):
    """-> dict key, amb, rim, dir (ruang kamera: x kanan, y atas, z menuju kamera) untuk tokoh di lokasi 360 ini"""
    import foto360 as Q; n = d["set"]; 
    if n not in _L: a = cv2.resize(Q.unduh_gambar(n.split(":", 1)[1]), (72, 36), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255; _L[n] = cv2.GaussianBlur(np.concatenate([a, a, a], 1) ** 2.2, (0, 0), 1.6)[:, 72:144]
    a = _L[n]; l = a.mean(2) * np.sin((np.arange(36) + .5) / 36 * np.pi)[:, None] ** .5; l[22:] *= .3; j, i = np.unravel_index(int(l.argmax()), l.shape); c = a[j, i]; s = a.reshape(-1, 3).mean(0); nr = lambda v: np.array(v) / max(1e-4, float(np.max(v))); th = (i + .5) / 72 * 2 * np.pi - float(d.get("arah", .5)) * 2 * np.pi - arah_kamera; tg = (.5 - (j + .5) / 36) * np.pi
    x, y, z = math.sin(th) * math.cos(tg), max(.35, math.sin(tg)), -math.cos(th) * math.cos(tg); blk = max(0.0, -z); nilai = float(np.clip(s.mean() / .22, .55, 1.25)) * 2 ** (.4 * float(d.get("ev", 0))) * (1 - .45 * float(d.get("malam", 0))); K = .45 + .55 * nr(c); A = .55 + .45 * nr(s)
    return dict(key=tuple(K * (1.34 - .35 * blk) * nilai), amb=tuple(A * .50 * nilai), rim=tuple((.35 + .65 * nr(c)) * np.array((1.12, 1.0, .82)) * (1.15 + 1.0 * blk)), dir=(x, y, max(.30, z)), refl=.10)
