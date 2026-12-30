"""Shot penutup: sedan hitam (tanpa logo) melaju menjauh di jalan kota basah malam hari.
Blender/Cycles, sekuens 10 fps -> build/mobil/####.png. python mobil.py [--preview] [--frames N]"""
import sys, math, argparse
from pathlib import Path
P = Path(__file__).resolve().parent
BL = P.parents[1] / ".claude/skills/ruang-genesis/scripts/blender"
sys.path.insert(0, str(BL))
import bpy, bmesh
import envkit as K
import envs, envs2
envs.ENVS.update(envs2.ENVS2)
R = math.radians


def malam():
    """jalan malam: langit & kabut dibuat gelap (bawaan environment terlalu terang/berkabut abu)"""
    w = bpy.context.scene.world
    if w and w.use_nodes:
        for n in w.node_tree.nodes:
            if n.type == "BACKGROUND": n.inputs[1].default_value *= .18
            if n.type == "MIX_SHADER" or n.type == "LIGHT_PATH": pass
    for o in bpy.data.objects:
        if o.name.startswith("fog"):
            for sl in getattr(o, "material_slots", []):
                m = sl.material
                if m and m.use_nodes:
                    for n in m.node_tree.nodes:
                        if "Density" in n.inputs: n.inputs["Density"].default_value *= .35
def sedan(coll=None, on=True, door=0.0):
    """sedan eksekutif hitam: badan, kabin meruncing, kaca gelap, velg, lampu belakang menyala (tanpa logo/merek)."""
    root = bpy.data.objects.new("CAR", None); bpy.context.scene.collection.objects.link(root)
    paint = K.mat_basic("paint", (.012, .012, .014), .18, .6, coat=1.0)
    glass = K.mat_basic("cglass", (.01, .012, .015), .04, .3, coat=1.0)
    trim = K.mat_basic("ctrim", (.55, .56, .58), .25, 1.0)
    tyre = K.mat_basic("tyre", (.015, .015, .015), .85)
    rim_ = K.mat_basic("rim", (.18, .18, .2), .3, 1.0)
    tail = K.mat_emit("tail", (1, .05, .03), 5) if on else K.mat_basic("tailoff", (.25, .02, .02), .2, coat=1)
    head = K.mat_emit("head", (1, .95, .85), 14) if on else K.mat_basic("headoff", (.6, .6, .62), .1, coat=1)
    plate = K.mat_basic("plate", (.03, .03, .035), .6)
    parts = []
    # badan bawah (panjang 4.9 m, lebar 1.86 m)
    parts.append(K.box("body", (0, 0, .56), (1.86, 4.95, .5), paint, bevel=.2))
    # kap mesin & bagasi meruncing ke ujung (siluet sedan, bukan kotak)
    for nm, y0, sgn in (("hood", 1.55, 1), ("trunk", -1.75, -1)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y0, .86)); o = bpy.context.object; o.name = nm; o.scale = (1.78, 1.5 if sgn > 0 else 1.0, .1); bpy.ops.object.transform_apply(scale=True)
        bm = bmesh.new(); bm.from_mesh(o.data)
        for v in bm.verts:
            if v.co.y * sgn > 0 and v.co.z > 0: v.co.z -= .07
        bm.to_mesh(o.data); bm.free(); o.data.materials.append(paint); m_ = o.modifiers.new("bv", "BEVEL"); m_.width = .05; m_.segments = 3; parts.append(o)
    # kap & bagasi sedikit lebih rendah tidak perlu; kabin: kotak yang atasnya dipersempit (greenhouse)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.25, 1.0)); cab = bpy.context.object; cab.name = "cabin"
    cab.scale = (1.62, 2.75, .40); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(cab.data)
    for v in bm.verts:
        if v.co.z > 0:
            v.co.x *= .86; v.co.y = v.co.y * .5 + (-.25 if v.co.y > 0 else .22)
    bm.to_mesh(cab.data); bm.free(); cab.data.materials.append(glass)
    m = cab.modifiers.new("bv", "BEVEL"); m.width = .07; m.segments = 4; parts.append(cab)
    bpy.ops.object.shade_smooth()
    # atap cat (menutup bagian atas kabin)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.27, 1.205)); roof = bpy.context.object; roof.name = "roof"
    roof.scale = (1.34, 1.3, .03); bpy.ops.object.transform_apply(scale=True); roof.data.materials.append(paint)
    m = roof.modifiers.new("bv", "BEVEL"); m.width = .05; m.segments = 3; parts.append(roof)
    # garis krom jendela
    parts.append(K.box("chrome", (0, -.2, .82), (1.7, 3.1, .025), trim))
    # roda
    for sx in (-1, 1):
        for sy in (-1.55, 1.5):
            parts.append(K.cylinder("tyre", (sx * .86, sy, .36), .36, .26, tyre, 48, rot=(0, R(90), 0), bevel=.04))
            parts.append(K.cylinder("rim", (sx * .995, sy, .36), .25, .02, rim_, 48, rot=(0, R(90), 0)))
    # lampu belakang: bar tipis menyambung + dua blok samping
    parts.append(K.box("tailbar", (0, -2.48, .8), (1.5, .03, .05), tail))
    for sx in (-1, 1):
        parts.append(K.box("tailL", (sx * .72, -2.475, .8), (.34, .05, .1), tail))
        parts.append(K.box("head", (sx * .7, 2.48, .72), (.36, .04, .07), head))
    parts.append(K.box("plate", (0, -2.49, .55), (.52, .02, .12), plate))
    if door:     # pintu pengemudi (kanan, setir kanan) terbuka pada engsel depan
        import math as _m
        d = K.box("door", (0, 0, 0), (.06, 1.15, .52), paint, bevel=.02); dw = K.box("doorwin", (0, 0, .42), (.05, .95, .36), glass)
        piv = bpy.data.objects.new("DOORPIV", None); bpy.context.scene.collection.objects.link(piv); piv.location = (.93, .55, .62)
        for o, z in ((d, 0), (dw, .4)): o.parent = piv; o.location = (0, -.575, z)
        piv.rotation_euler = (0, 0, _m.radians(-door)); parts.append(piv)
    for p in parts: p.parent = root
    # cahaya merah lampu belakang ke aspal basah + sorot lampu depan
    for sx in ((-1, 1) if on else ()):
        lp = K.light_point("tl", (sx * .7, -2.95, .82), 3.5, (1, .08, .04), .08); lp.parent = root
        ls = K.light_spot("hl", (sx * .7, 2.5, .78), (sx * .7, 14, 0), 900, (1, .93, .8), 50, .5, .05); ls.parent = root
    return root


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--preview", action="store_true"); ap.add_argument("--frames", type=int, default=56)
    ap.add_argument("--only", type=int, default=0); ap.add_argument("--tiba", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    K.reset(); w, h = (720, 1280) if not a.preview else (360, 640)
    K.setup_render(w, h, samples=14 if not a.preview else 8)
    c = bpy.context.scene.cycles; c.max_bounces = 4; c.glossy_bounces = 2; c.volume_bounces = 0; c.adaptive_threshold = .05
    envs.ENVS["street_night_rain"]("vertical"); malam()
    car = sedan()
    N = a.frames; scn = bpy.context.scene; scn.frame_start, scn.frame_end = 1, N
    if a.tiba:      # kedatangan: mobil mendekat, menepi, berhenti di depan KOPI MALAM; kamera rendah di trotoar seberang
        import mathutils
        for o in bpy.data.objects:
            if o.name.startswith("sign-1"): o.scale.x *= -1
        IM = P / "img"; K.plane("papan", (-6.6, 8.2, 2.42), (3.1, .8), K.mat_image_emit("pp", IM / "papan_kafe.png", 3.2), rot=(R(90), 0, R(90)))
        K.plane("etalase", (-6.62, 8.2, 1.12), (3.0, 1.75), K.mat_image_emit("et", IM / "etalase_kafe.png", 1.4), rot=(R(90), 0, R(90)))
        for f, (x, y) in ((1, (-1.6, -16.0)), (int(N * .7), (-2.2, 4.6)), (N, (-2.35, 6.2))):
            car.location = (x, y, 0); car.keyframe_insert("location", frame=f)
        for fc in car.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = "SINE"; k.easing = "EASE_OUT"
        K.camera((1.6, 14.5, .75), (-1.9, 3.0, .9), lens=32, dof_dist=9.5, fstop=3.2)
    else:
        # Indonesia: lajur kiri. Mobil menjauh dari kamera menyusuri jalan.
        for f, y in ((1, 2.0), (N, 24.0)):
            car.location = (-1.65, y, 0); car.keyframe_insert("location", frame=f)
        for fc in car.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = "SINE"; k.easing = "EASE_IN"
        # kamera rendah di belakang, sedikit mengikuti lalu berhenti (mobil menjauh)
        K.camera((-.6, -6.0, .9), (-1.4, 12, 1.25), lens=30, dof_dist=9.0, fstop=4.0)
        cam = scn.camera
        for f, y in ((1, -6.0), (N, -4.4)):
            cam.location.y = y; cam.keyframe_insert("location", frame=f)
    scn.view_settings.exposure = -.35; K.compositor(bloom=.6)
    out = P / ("build/" + ("tiba" if a.tiba else "mobil") + ("_prev" if a.preview else "")); out.mkdir(parents=True, exist_ok=True)
    frames = [a.only] if a.only else range(1, N + 1)
    for f in frames:
        scn.frame_set(f); scn.render.filepath = str(out / f"{f:04d}.png"); bpy.ops.render.render(write_still=True); print("[mobil]", f, N, flush=True)


if __name__ == "__main__":
    main()
