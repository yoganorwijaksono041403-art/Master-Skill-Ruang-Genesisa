"""Render satu lingkungan 3D: .venv-blender/bin/python render_env.py --env strategy_room --fmt vertical [--preview]

Output: assets/environments/<env>/<fmt>[_<shot>]/{plate.png, front.png, meta.json}

--shot wide   : kamera establishing bawaan lingkungan (karakter ~20-30% tinggi bingkai)
--shot medium : kamera mendekat ke panggung 'center' (karakter ~60% tinggi bingkai), lensa lebih panjang + DOF
"""
import math
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import envkit as K  # noqa: E402
import envs  # noqa: E402
import envs2  # noqa: E402
import envs3  # noqa: E402
import envs4  # noqa: E402
import envs5  # noqa: E402
import envs6  # noqa: E402
import envs7  # noqa: E402
import envs8  # noqa: E402
import envs9  # noqa: E402

envs.ENVS.update(envs2.ENVS2)
envs.ENVS.update(envs3.ENVS3)
envs.ENVS.update(envs4.ENVS4)
envs.ENVS.update(envs5.ENVS5)
envs.ENVS.update(envs6.ENVS6)
envs.ENVS.update(envs7.ENVS7)
envs.ENVS.update(envs8.ENVS8)
envs.ENVS.update(envs9.ENVS9)

FORMATS = {"vertical": (1080, 1920), "horizontal": (1920, 1080), "square": (1080, 1080)}
OVERSCAN = 1.12   # margin untuk gerak kamera 2.5D (pan/zoom/parallax)


def medium_camera(p, fmt, frac=0.62, human_h=1.8):
    """Pindahkan kamera di sepanjang garis pandang ke panggung sampai tubuh 1,8 m mengisi `frac` tinggi bingkai."""
    import bpy
    from mathutils import Vector
    cam = bpy.context.scene.camera
    bpy.context.view_layer.update()
    c0 = cam.matrix_world.translation.copy()
    tgt = Vector((p[0], p[1], p[2] + 1.05))
    d = Vector((c0.x - tgt.x, c0.y - tgt.y, 0)).normalized()
    cam.constraints.clear()
    cam.data.lens = 38 if fmt == "vertical" else 45
    bpy.context.view_layer.update()
    ang = cam.data.angle_y
    dist = human_h / (frac * 2 * math.tan(ang / 2))
    d0 = Vector((c0.x - tgt.x, c0.y - tgt.y, 0)).length
    if dist > d0 * 0.97:
        # jangan mundur melewati kamera asli (bisa menembus dinding depan ruangan -> plate hitam):
        # tetap di jarak asli dan perkecil sudut pandang (zoom) agar framing sama
        dist = d0 * 0.97
        need = 2 * math.atan(human_h / (frac * 2 * dist))         # sudut vertikal yang dibutuhkan
        w, h = bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y
        cam.data.sensor_fit = "VERTICAL"
        cam.data.sensor_height = 24.0
        cam.data.lens = 12.0 / math.tan(need / 2)
    cam.location = (tgt.x + d.x * dist, tgt.y + d.y * dist, p[2] + 1.45)
    K.look_at(cam, (tgt.x, tgt.y, p[2] + 1.0))
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = dist
    cam.data.dof.aperture_fstop = 1.6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True, help="nama lingkungan, atau 'list'")
    ap.add_argument("--fmt", default="vertical", choices=list(FORMATS))
    ap.add_argument("--samples", type=int, default=128)
    ap.add_argument("--shot", default="wide", choices=["wide", "medium"])
    ap.add_argument("--preview", action="store_true", help="resolusi 1/3 & sampel rendah untuk iterasi cepat")
    ap.add_argument("--out", default=str(K.REPO / "assets" / "environments"))
    ap.add_argument("--front-only", action="store_true", help="hanya render ulang lapisan depan (plate.png tetap)")
    ap.add_argument("--waktu", default=None, choices=list(K.WAKTU), help="variasi waktu (default: sesuai desain lingkungan)")
    ap.add_argument("--cuaca", default=None, choices=list(K.CUACA), help="variasi cuaca (default: sesuai desain)")
    a = ap.parse_args()
    if a.env == "list":
        for k, f in envs.ENVS.items():
            print(f"{k:22s} {(f.__doc__ or '').strip().splitlines()[0] if f.__doc__ else ''}")
        return
    t0 = time.time()
    K.reset()
    w, h = FORMATS[a.fmt]
    w, h = int(w * OVERSCAN) // 2 * 2, int(h * OVERSCAN) // 2 * 2
    samples = a.samples
    if a.preview:
        w, h, samples = w // 3, h // 3, 24
    K.setup_render(w, h, samples=samples)
    info = envs.ENVS[a.env](a.fmt)
    if a.shot == "medium":
        medium_camera(info["stages"].get("center", (0, 0, 0)), a.fmt)
    K.apply_variant(a.waktu, a.cuaca)
    meta = dict(env=a.env, format=a.fmt, size=[w, h], overscan=OVERSCAN, notes=info.get("notes", ""),
                stages=K.stage_meta(info["stages"]), engine="Cycles", license="Aset tekstur/HDRI/model: Poly Haven CC0")
    meta["shot"] = a.shot
    meta["variant"] = {"waktu": a.waktu, "cuaca": a.cuaca}
    out = Path(a.out) / a.env / (a.fmt + ("" if a.shot == "wide" else "_" + a.shot) + ("_preview" if a.preview else "")
                                 + K.variant_suffix(a.waktu, a.cuaca))
    K.render_layers(out, info.get("fg"), meta, front_only=a.front_only)
    print(f"[render_env] {a.env}/{a.fmt} selesai dalam {time.time() - t0:.0f} dtk -> {out}")


if __name__ == "__main__":
    main()
