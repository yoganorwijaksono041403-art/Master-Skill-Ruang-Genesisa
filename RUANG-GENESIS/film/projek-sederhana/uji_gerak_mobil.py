"""Uji gerak mobil: datang, mengerem halus, berhenti; roda = jarak/jari-jari; suspensi menukik & memantul.
python uji_gerak_mobil.py  -> build/mobil_gerak/####.png + gerak.json"""
import sys, math, json
from sets import *
import mobil_glb as M
from mathutils import Vector
FPS, T_DRIVE, HOLD = 30, 3.6, 1.2
K.reset(); K.setup_render(360, 640, samples=12, exposure=0.1)
c_ = bpy.context.scene.cycles; c_.max_bounces = 5; c_.glossy_bounces = 3; c_.use_denoising = True
s_luar(mobil=False)
car = M.load(); X0, Y0, D = -2.35, 6.2, 15.0
def pos(t):
    return (X0, Y0 - D + M.profile_stop(min(t, T_DRIVE), T_DRIVE, D))
keys = [(i / FPS, *pos(i / FPS)) for i in range(int((T_DRIVE + HOLD) * FPS) + 1)]
dist = M.animate_drive(car, keys, fps=FPS, heading=math.pi / 2, spring=(7.0, 0.38), pitch_gain=0.0040)
K.camera((X0 + 3.4, Y0 + 5.4, .9), (X0, Y0 - 1.0, .55), lens=26, dof_dist=7.0, fstop=5.6)
K.compositor(bloom=.45)
scn = bpy.context.scene; scn.frame_start, scn.frame_end = 1, len(keys)
out = P / "build/mobil_gerak"; out.mkdir(parents=True, exist_ok=True)
# catat data gerak untuk QC (dibaca dari keyframe hasil evaluasi)
rec = []
w = car["wheels"]["WheelRearL"]
for f in range(1, len(keys) + 1):
    scn.frame_set(f)
    rec.append(dict(f=f, y=car["root"].location.y, wheel=w.rotation_euler.x, pitch=car["susp"].rotation_euler.x))
json.dump(dict(R=M.R_WHEEL, fps=FPS, rec=rec), open(out / "gerak.json", "w"))
step = int(sys.argv[sys.argv.index("--step") + 1]) if "--step" in sys.argv else 1
for f in range(1, len(keys) + 1, step):
    if (out / f"{f:04d}.png").exists(): continue
    scn.frame_set(f); scn.render.filepath = str(out / f"{f:04d}.png"); bpy.ops.render.render(write_still=True); print("[f]", f, flush=True)
