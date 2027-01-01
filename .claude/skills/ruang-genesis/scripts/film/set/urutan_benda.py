"""Urutan 3D benda bergerak (dirender frame demi frame di Blender, bukan efek 2D):
  pintu  pintu kaca kafe terbuka pada engselnya: didorong, melambat, sedikit memantul (42 frame)
  tuang  espresso mengalir dari mesin ke cangkir: aliran jatuh oleh gravitasi, permukaan kopi naik (96 frame)
Kamera diam; hanya daerah yang bergerak dirender ulang di atas plat.   python urutan_benda.py pintu|tuang <folder> <f0> <langkah> <utas> [--uji]"""
import sys, math, json, time
from pathlib import Path
_a = sys.argv; sys.argv = _a[:1]
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent / "kota")]
import jalur, kota, numpy as np, cv2
import view_fr
N = dict(pintu=42, tuang=96)
kota.VIEW["b_pintu"] = dict(kota.VIEW["k_pintu0"])
X, Y, Z0 = -2.42, .30, 1.07          # letak mesin espresso di konter barat
kota.VIEW["b_tuang"] = dict(set="fr", s="tuang", o={}, cam=(X + .56, Y - .30, Z0 + .27), to=(X + .015, Y, Z0 + .108), l=52, f=3.2, fk=(X + .03, Y, Z0 + .08), ev=.55)


def mesin_espresso():
    import set_kafe as K; from dasar import mat, lampu; from geo import V
    kr = mat("krom", "#c9ccd2", .16, 1); ht = mat("hitam_m", "#141417", .35, .2, coat=.5); bj = mat("baja", "#85888e", .3, 1); k = K.kotak
    k("badan_m", (X - .36, Y - .27, Z0 + .03), (X - .09, Y + .27, Z0 + .42), ht, .018); k("kepala_m", (X - .12, Y - .27, Z0 + .235), (X + .075, Y + .27, Z0 + .42), kr, .02); k("baki", (X - .13, Y - .25, Z0), (X + .11, Y + .25, Z0 + .030), bj, .006)
    for i in range(17): k("kisi", (X - .11, Y - .235 + i * .0285, Z0 + .030), (X + .10, Y - .223 + i * .0285, Z0 + .034), ht, .001)
    for dy in (0, -.155, .155):
        K.silinder("grup", (X + .015, Y + dy, Z0 + .222), .036, .034, kr, 48, .004); K.silinder("saringan", (X + .015, Y + dy, Z0 + .198), .033, .022, kr, 48, .003); g = K.silinder("gagang_m", (X + .105, Y + dy, Z0 + .193), .0125, .115, ht, 24, .004); g.rotation_euler = (0, math.radians(84), 0)
        for s in (-1, 1): K.silinder("corong", (X + .015, Y + dy + s * .013, Z0 + .179), .0055, .020, kr, 20, .001)
    lampu((X + .5, Y + .5, Z0 + .75), (X, Y, Z0 + .1), 12, .22, (1, .82, .58)); lampu((X + .25, Y - .6, Z0 + .5), (X, Y, Z0 + .1), 2.4, .15, (.85, .9, 1)); K.lampu((X + .03, Y, Z0 + .232), (X + .015, Y, Z0), .35, .03, (1, .9, .75))
    o, bagian = K.cangkir((X + .015, Y, Z0 + .034), 0, 1.0, False, -62); o.name = "cangkir_utama"; kp = next(b for b in bagian if b.name.startswith("kopi")); kp.name = "kopi_utama"; kp.data.materials.clear(); m = mat("krema", "#7a4520", .32, coat=.7); kp.data.materials.append(m)
    al = mat("aliran", "#5a2c10", .10, coat=.8, spec=.6)
    for s in (-1, 1): q = K.silinder(f"alir{'a' if s < 0 else 'b'}", (X + .015, Y + s * .013, 0), 1, 1, al, 20); q.hide_render = True


def main():
    j, o, f0, st, ut = _a[1], Path(_a[2]), int(_a[3]), int(_a[4]), int(_a[5]); uji = "--uji" in _a; import bpy
    asli = kota._fr
    def fr(s, opt):
        if s != "tuang": return asli(s, opt)
        import set_kafe as K; K.buat(parkir=False); [setattr(b, "hide_render", True) for b in bpy.data.objects if b.name.startswith(("CoffeeCart", "strawberry")) or (b.name.startswith(("cangkir", "gagang")) and b.location.x < -2 and b.location.z > 1)]; mesin_espresso()
    kota._fr = fr; dasar_ = o / f"_dasar{f0}" if f0 else o; kota.render(j, f"b_{j}", dasar_, uji)
    import dasar; from mathutils import Vector as V; from bpy_extras.object_utils import world_to_camera_view as W2
    S = bpy.context.scene; cam = S.camera; cam.data.dof.use_dof = True; dasar.setel(8 if uji else 20); S.use_nodes = False; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.transparent_max_bounces = 8; S.view_settings.exposure = kota.VIEW[f"b_{j}"]["ev"]; S.render.use_persistent_data = True; S.render.threads_mode = "FIXED"; S.render.threads = ut; S.render.image_settings.color_mode = "RGB"; pl = cv2.imread(str(dasar_ / "plate.png")); h, w = pl.shape[:2]
    if j == "pintu":
        e = bpy.data.objects["engsel"]; ttk = [(e.location.x + dx, e.location.y + dy, z) for dx in (-1.05, .3) for dy in (-.1, 1.1) for z in (0, 2.3)]
        def atur(i): u = i / (N[j] - 1); t = i / 30; q = 1 - (1 - min(1, max(0, t - .10) / 1.05)) ** 2.4 * (1 + 0 * u); e.rotation_euler[2] = math.radians(82 * q + (2.2 * math.exp(-(t - 1.0) * 6) * math.sin((t - 1.0) * 13) if t > 1.0 else 0))
    else:
        kp = bpy.data.objects["kopi_utama"]; A = [bpy.data.objects[f"alir{c}"] for c in "ab"]; zc = Z0 + .034; zs = Z0 + .169; ttk = [(X + .015 + dx, Y + dy, z) for dx in (-.06, .06) for dy in (-.075, .075) for z in (Z0 + .02, Z0 + .19)]; zk0 = kp.location.z; rk = kp.scale.x
        def atur(i):
            t = i / 30; isi = .74 * min(1, max(0, t - .40) / 2.15); lv = .012 + .05 * isi; kp.hide_render = isi <= 0; kp.location.z = lv + .0004 * math.sin(t * 19) * (.4 < t < 2.6); kp.scale = (rk * (.030 + .008 * isi) / .030,) * 2 + (1,)
            for s, q in zip((-1, 1), A):
                t0, t1 = .22 + .03 * s, 2.52 + .05 * s; bawah = max(zc + lv, zs - 4.9 * max(0, t - t0) ** 2); atas = min(zs, zs if t < t1 else zs - 4.9 * (t - t1) ** 2); q.hide_render = not (t > t0 and atas > bawah + .001)
                r = (.0021 + .0003 * math.sin(t * 7 + s)) * (1 if t < t1 - .35 else max(.35, 1 - (t - t1 + .35) * 1.6)); mjr = math.radians(1.1 * math.sin(t * 5.3 + s * 2)); q.location = (X + .015 + .0008 * math.sin(t * 9 + s), Y + s * .013, (atas + bawah) / 2); q.scale = (r, r * .86, max(.001, atas - bawah)); q.rotation_euler = (mjr, 0, 0)
    bpy.context.view_layer.update(); k = [W2(S, cam, V(p)) for p in ttk]; tp = .015; bx = (max(0, min(q.x for q in k) - tp), min(1, max(q.x for q in k) + tp), max(0, min(q.y for q in k) - tp), min(1, max(q.y for q in k) + tp))
    S.render.use_border = True; S.render.use_crop_to_border = False; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = bx; ms = np.zeros((h, w), np.float32); n = max(3, w // 110); ms[int((1 - bx[3]) * h) + n:int((1 - bx[2]) * h) - n if bx[2] > 0 else h, int(bx[0] * w) + n if bx[0] > 0 else 0:int(bx[1] * w) - n if bx[1] < 1 else w] = 1; ms = cv2.GaussianBlur(ms, (0, 0), n / 2.5)[..., None]
    for i in range(f0, N[j], st):
        fp = o / f"f{i:04d}.png"
        if fp.exists(): continue
        t0 = time.time(); atur(i); bpy.context.view_layer.update(); tmp = o / f"_t{i:04d}.png"; S.render.filepath = str(tmp); bpy.ops.render.render(write_still=True); im = cv2.imread(str(tmp)); tmp.unlink(); cv2.imwrite(str(fp), (im * ms + pl * (1 - ms)).astype(np.uint8)); print(f"[urutan {j}] {i} {time.time() - t0:.1f} dtk", flush=True)

    if j != "pintu": return          # pintu: kedalaman tiap frame, supaya orang yang lewat tertutup daun pintu dengan benar dan paralaks kamera tidak membengkokkannya
    S.render.use_border = False; cam.data.dof.use_dof = False
    for b in bpy.data.objects:
        if b.name.startswith("kacaP"): b.hide_render = True
    for i in range(f0, N[j], st):
        fz = o / f"z{i:04d}.npy"
        if fz.exists(): continue
        atur(i); bpy.context.view_layer.update(); q = o / f"_z{i}"; q.mkdir(exist_ok=True); z = np.clip(kota._dalam(q, S), .05, 400); q.rmdir(); np.save(fz, z[::2, ::2].astype(np.float16)); print(f"[dalam {j}] {i}", flush=True)


main()
