"""DUNIA dalam mode film: shot yang seluruhnya 3D. Tokoh 2.5D (gambar yang sama dengan mesin biasa) menjadi bidang di dalam ruang Blender, jadi
cahaya, bayangan, pantulan, kabut, kedalaman bidang, dan kamera mengenai tokoh dan lingkungan sekaligus.

film.yaml:  plat: {dermaga: {dunia: {set: lingkungan, env: harbour_old, waktu: sore, kamera: {jenis: lacak, ikut: G, jarak: 5}}}}
`pos` tokoh = meter dari titik panggung (x kanan, y menjauh dari kamera). Set, gaya, dan kamera: skill dunia-3d.
"""
import hashlib, json, math, os, shutil, subprocess, sys
from pathlib import Path
import cv2, numpy as np
import mesin as F
from animate import _shift_walk
from character import foot_y
from common import blender_python
from jalur import P
SK = Path(__file__).resolve().parents[3] / "dunia-3d" / "scripts"; FPS = 30
LEBAR, TINGGI, ALAS = 96, 112, 8          # kanvas tokoh dalam satuan rig; telapak berada ALAS satuan di atas tepi bawah
def _folder(g, k): return P / "hasil" / f"{'draf_' if F.Q == 'draft' else ''}dunia_{g.a.id}" / f"{k:02d}_{g.a.SH[k]['plat']}"
def _rentang(g, k): z = g.a.SH[k]; b = g.a.SH[k + 1]["t"] if k + 1 < len(g.a.SH) else g.a.END; f0 = math.ceil(z["t"] * FPS - 1e-6); return f0, max(1, math.ceil(b * FPS - 1e-6) - f0)
def frame(g, k, T):
    f0, n = _rentang(g, k); f = _folder(g, k) / f"f{min(n - 1, max(0, round(T * FPS) - f0)):05d}.png"; im = cv2.imread(str(f))
    if im is None: raise SystemExit(f"frame 3D belum ada: {f} (jalankan tahap dunia)")
    if im.shape[:2] != (F.H, F.W): im = cv2.resize(im, (F.W, F.H), interpolation=cv2.INTER_CUBIC)
    return im[..., ::-1].astype(np.float32) / 255
def gambar_tokoh(g, n, T, ppu):
    """-> (RGBA, normal, (x, y, z), tinggi) atau None"""
    c = g.pemeran(n, T); p, pos, prm = F.pose_tokoh(c, T, g.a.END); rd = p.root_dx; h = c.get("hgt", 1.0); x = float(pos[0])
    if abs(rd) > 1e-6: p = _shift_walk(p, rd); x += 0 if prm.get("in_place") else rd * .02 * h * F.legs(c["ch"])
    b = F._dasar(F._kunci(p), c["ch"], ppu)
    if b is None: return None
    pr, pa, hx, hy, b1 = b; W, H = int(LEBAR * ppu), int(TINGGI * ppu); ky = hy + foot_y(c["ch"]) * ppu - b1; o = np.float32([[1, 0, W / 2 - hx], [0, 1, H - ALAS * ppu - ky]]); a = np.clip(cv2.warpAffine(pa, o, (W, H), flags=cv2.INTER_LINEAR), 0, 1); w = cv2.warpAffine(pr, o, (W, H), flags=cv2.INTER_LINEAR) / np.maximum(a, .02)[..., None]; w = np.clip(w, 0, 1)
    isi = a > .5; pad = cv2.blur(w * isi[..., None], (9, 9)) / np.maximum(cv2.blur(isi.astype(np.float32), (9, 9)), 1e-3)[..., None]; w = np.where(isi[..., None], w, pad)          # warna diteruskan melewati tepi: tidak ada garis pucat
    r = 5.5 * ppu; d = cv2.distanceTransform((isi * 255).astype(np.uint8), cv2.DIST_L2, 5); q = np.clip(d / r, 0, 1); t = cv2.GaussianBlur(np.sqrt(1 - (1 - q) ** 2) * r, (0, 0), ppu * .45); nx, ny = -cv2.Sobel(t, cv2.CV_32F, 1, 0, scale=.125) * .8, cv2.Sobel(t, cv2.CV_32F, 0, 1, scale=.125) * .8; m = np.sqrt(nx ** 2 + ny ** 2 + 1); N = np.stack([nx / m, ny / m, 1 / m], 2) * .5 + .5
    return (np.dstack([w, a]) * 255 + .5).astype(np.uint8), (N * 255 + .5).astype(np.uint8), (x, float(pos[1]), float(c.get("z", 0))), h
def render(g, draf, proses, sisa=()):
    for k, z in enumerate(g.a.SH):
        q = g.film.get("plat", {}).get(z["plat"], {})
        if "dunia" not in q or (sisa and str(k) not in sisa): continue
        o = _folder(g, k); f0, n = _rentang(g, k); d = dict(q["dunia"], **{a: b for a, b in (z.get("dunia") or {}).items()}); d["kamera"] = {**(q["dunia"].get("kamera") or {}), **((z.get("dunia") or {}).get("kamera") or {})}; smb = set(z.get("sembunyi", q.get("sembunyi", [])) or []); d.update(dur=n / FPS, fps=FPS); ukuran, sampel = ((540, 960), int(d.get("sampel_draf", 8))) if draf else ((F.W, F.H), int(d.get("sampel", 24))); ppu = 6.0 if draf else 12.0
        kunci = hashlib.sha1((json.dumps([d, g.d, n, f0, ukuran, sampel], sort_keys=True, default=str) + "".join(hashlib.sha1(b.read_bytes()).hexdigest() for b in [*sorted(SK.glob("*.py")), Path(__file__)])).encode()).hexdigest(); kf = o / "kunci"
        if not (kf.exists() and kf.read_text() == kunci): shutil.rmtree(o, ignore_errors=True); (o / "tokoh").mkdir(parents=True); kf.write_text(kunci)
        if not (o / "shot.json").exists():
            TK = {}
            for i in range(n):
                T = (f0 + i) / FPS
                for nm in g.urut:
                    if nm in smb or not g.hadir(nm, T): continue
                    r = gambar_tokoh(g, nm, T, ppu)
                    if r is None: continue
                    im, no, ps, h = r; cv2.imwrite(str(o / f"tokoh/{nm}_{i:05d}.png"), cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA), [16, 1]); cv2.imwrite(str(o / f"tokoh/{nm}_{i:05d}n.png"), no[..., ::-1], [16, 1]); TK.setdefault(nm, dict(tinggi=h, ukuran=[LEBAR, TINGGI, ALAS], pos={}))["pos"][i] = ps
            (o / "shot.json").write_text(json.dumps(dict(d, tokoh_gambar=TK, folder=str(o / "tokoh"))))
        if len(list(o.glob("f[0-9]*[0-9].png"))) < n:
            m = max(1, min(proses, 2)); env = dict(os.environ, OMP_NUM_THREADS=str(max(1, (os.cpu_count() or 2) // m))); J = [subprocess.Popen([blender_python(), str(SK / "dunia3d.py"), str(o / "shot.json"), str(o), "--ukuran", f"{ukuran[0]}x{ukuran[1]}", "--sampel", str(sampel), "--bagian", f"{i}/{m}"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True) for i in range(m)]; E = [j.communicate()[1] for j in J]
            if any(j.returncode for j in J) or len(list(o.glob("f[0-9]*[0-9].png"))) < n: raise SystemExit(f"render dunia gagal ({o.name}):\n" + "\n".join(e[-900:] for e in E))
        print(f"[dunia] adegan {g.a.id} shot {k} {z['plat']}: {n} frame", flush=True)
