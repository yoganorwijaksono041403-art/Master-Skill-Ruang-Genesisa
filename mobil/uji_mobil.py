"""Uji gaya mobil glTF di jalan malam film kafe: 4 sudut still. python uji_mobil.py [--q]"""
import sys, math
from sets import *
import mobil_glb as M
from mathutils import Vector
q = "--q" in sys.argv
K.reset(); K.setup_render(540 if q else 720, 960 if q else 1280, samples=24 if q else 48, exposure=0.1)
c_ = bpy.context.scene.cycles; c_.max_bounces = 6; c_.glossy_bounces = 4; c_.transmission_bounces = 6
s_luar(mobil=False)
car = M.load(); X0, Y0 = -2.35, 6.2
car["root"].location = (X0, Y0, 0); car["root"].rotation_euler = (0, 0, math.pi)     # menghadap +Y (sepanjang jalan)
M.open_door(car["doorL"], 1, 1, 0)
out = P / "build/mobil_glb"; out.mkdir(parents=True, exist_ok=True)
bpy.context.view_layer.update()
st = car["steer"].matrix_world.translation.copy() if car["steer"] else Vector((X0, Y0, .9))
print("SETIR", tuple(round(v, 2) for v in st))
# lampu kabin: cahaya lembut hangat dari atap (seperti lampu baca) + pantulan layar
lk = K.light_area("kabin", (X0, Y0 - .1, 1.0), .6, 12, (1, .86, .7))
ld = K.light_point("dash", (X0, st.y - .2, st.z + .25), 12.0, (.55, .7, 1.0), .05)
for l_ in (lk, ld):
    l_.visible_camera = False; l_.visible_glossy = False
V_ = [("tiga_perempat", (X0 + 3.6, Y0 + 6.0, .95), (X0, Y0 + .2, .58), 34),
      ("samping", (X0 + 5.4, Y0 + .1, .85), (X0, Y0 + .1, .6), 17),
      ("belakang", (X0 - 3.8, Y0 - 7.4, 1.3), (X0, Y0, .62), 30),
      ("interior", (2 * X0 - st.x, st.y - .55, st.z + .22), (st.x, st.y + .25, st.z - .05), 16)]
import sys as _s
if "--interior" in _s.argv: V_ = [v for v in V_ if v[0] == "interior"]
for name, loc, tgt, lens in V_:
    K.camera(loc, tgt, lens=lens, dof_dist=(Vector(loc) - Vector(tgt)).length, fstop=4 if name != "interior" else 8)
    K.compositor(bloom=.45)
    bpy.context.scene.render.filepath = str(out / f"{name}.png"); bpy.ops.render.render(write_still=True); print("[uji]", name, flush=True)
