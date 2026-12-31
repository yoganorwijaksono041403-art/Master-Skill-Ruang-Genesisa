"""Urutan 3D: BMW datang ke depan kafe & pintu dibuka (dari film Bertahun-Tahun Bersamamu). Kamera diam; hanya daerah mobil yang dirender ulang di atas plate.
python urutan.py datang|turun <f0> <f1> <langkah> <utas> [--uji]"""
import sys, math, time, json, random
from pathlib import Path
_a = sys.argv; sys.argv = _a[:1]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import jalur
from sets_bertahun import *
import sets_bertahun as T
sys.argv = _a
import cv2
NAMA = {"datang": "s1_datang", "turun": "s1_turun"}; N = {"datang": 78, "turun": 30}


def main():
    j, f0, f1, st, ut = sys.argv[1], *(int(q) for q in sys.argv[2:6]); uji = "--uji" in sys.argv; v = NAMA[j]; fn, cm, kw = S.V[v]; random.seed(7); K.reset(); w, h = 940, 1670
    if uji: w, h = 1252 // 3 // 2 * 2, 2226 // 3
    K.setup_render(w, h, samples=9); sc = bpy.context.scene; c = sc.cycles; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.volume_bounces = 0; c.adaptive_threshold = .06; c.use_light_tree = True; sc.render.threads_mode = "FIXED"; sc.render.threads = ut; sc.render.use_persistent_data = True; pct = 100 if uji else dict(datang=58, turun=72)[j]; sc.render.resolution_percentage = pct; c.adaptive_threshold = .10; c.max_bounces = 3; c.glossy_bounces = 2
    T.lingkungan(); T.hangat(); T.kilap(T.mobil(*T.INNOVA, nyala=.0)); r = T.mobil(*T.M3P, nyala=1.0 if j == "datang" else .5); T.kilap(r); S.cam(**{**cm, "m": cm.get("m", 1.9)}, **kw); bpy.context.view_layer.update()
    base = Path(P) / ("plates_prev" if uji else "plates") / v; out = Path(P) / ("urut_prev" if uji else "urut") / j; out.mkdir(parents=True, exist_ok=True); xf, yf, rz = T.M3P[1], T.M3P[2], math.radians(T.M3P[3]); maju = Vector((math.sin(rz), -math.cos(rz), 0)); cam = sc.camera; from bpy_extras.object_utils import world_to_camera_view as W2
    if j == "turun":
        sp = KJ / "sopir_samping.png"; import uji_jalan as UJ
        if sp.exists(): UJ.pengemudi(r, sp, -55)
    def atur_f(i):
        u = min(1, i / 66); D = 11.5; s = D * (1 - (1 - u) ** 2.1)
        if j == "datang":
            p = Vector((xf, yf, -.07)) - maju * (D - s); a = 1 - u; e = math.exp(-max(0, i - 60) / 5) * math.sin(max(0, i - 60) * .55); r.location = p; KD.atur(r, jarak=s, angguk=.75 * min(1, i / 12) * (1 - .15 * u) * (i < 66) * (1 if a > .02 else 0) - .55 * e, naik=0); return p
        [setattr(o, "hide_render", i >= 17) for o in bpy.data.objects if o.name.startswith("sopir")]; q = max(0, min(1, (i - 2) / 20)); q = q * q * (3 - 2 * q); KD.atur(r, pintu=64 * q); return Vector((xf, yf, 0))
    def kotak(p):
        X, Y = [], []; R_ = r.rotation_euler.to_matrix()
        lb = (1.05, 2.6) if j == "datang" else (2.3, 2.5)
        for a in (-1, 1):
            for b in (-1, 1):
                for z in (-1.3, 1.75): q = p + R_ @ Vector((a * lb[0], b * lb[1] + (-3.2 if (j == "datang" and b < 0) else 0), 0)) + Vector((0, 0, z)); k = W2(sc, cam, q); X.append(k.x); Y.append(k.y)
        return max(0, min(X) - .02), min(1, max(X) + .02), max(0, min(Y) - .03), min(1, max(Y) + .02)
    pl = cv2.imread(str(base / "plate.png"))[:, :, :3]
    for i in range(f0, min(f1, N[j]), st):
        fp = out / f"{i:03d}.png"
        if fp.exists(): continue
        t = time.time(); p = atur_f(i); bpy.context.view_layer.update(); b = kotak(p)
        if b[1] <= b[0] + .01: cv2.imwrite(str(fp), pl); continue
        sc.render.use_border = True; sc.render.use_crop_to_border = False; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = b; tmp = out / f"tmp_{i:03d}.png"; sc.render.filepath = str(tmp); bpy.ops.render.render(write_still=True); im = cv2.imread(str(tmp))[:, :, :3]; im = im if im.shape[:2] == (h, w) else cv2.resize(im, (w, h), interpolation=cv2.INTER_LANCZOS4); g_ = cv2.GaussianBlur(im, (0, 0), 1.6); im = np.clip(im.astype(np.float32) * 1.45 - g_ * .45, 0, 255); m = np.zeros((h, w), np.float32); m[int((1 - b[3]) * h) + 3:int((1 - b[2]) * h) - 3, int(b[0] * w) + (0 if b[0] <= 0 else 3):int(b[1] * w) - (0 if b[1] >= 1 else 3)] = 1; m = cv2.GaussianBlur(cv2.erode(m, np.ones((9, 9))) if w > 400 else m, (0, 0), max(1.5, w * .012))[..., None]; m = np.minimum(1, m); cv2.imwrite(str(fp), (im * m + pl * (1 - m)).astype(np.uint8)); tmp.unlink(); print("[urut]", j, i, round(time.time() - t, 1), "dtk", flush=True)
    if j == "turun":        # kedalaman pintu per frame supaya Genesis tertutup pintu dengan benar
        sc.render.use_border = False; sc.render.use_persistent_data = False; sc.render.resolution_percentage = 100
        for i in range(f0, min(f1, N[j]), st):
            z = out / f"z{i:03d}.npy"
            if z.exists(): continue
            atur_f(i); q = out / f"zt{i:03d}"; q.mkdir(exist_ok=True); S.depth_pass(q); np.save(z, np.load(q / "depth.npy").astype(np.float16)); (q / "depth.npy").unlink(); q.rmdir()


main()
