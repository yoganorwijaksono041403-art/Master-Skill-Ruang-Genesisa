"""latar 3D horizontal utk foto bersama tokoh"""
import sets as SS, sets_ll as S, json, sys
from sets_ll import *
def go(n, loc, tgt, lens, exp, pv, tegak=False):
    K.reset(); w, h = ((376, 668) if pv else (1210, 2150)) if tegak else ((640, 360) if pv else (1920, 1080)); K.setup_render(w, h, samples=16 if pv else 24); c = bpy.context.scene.cycles; c.max_bounces = 4; c.volume_bounces = 0; c.use_light_tree = True; SS._k(False)()
    for o in list(bpy.data.objects):       # kosongkan meja utama agar barisan tokoh terlihat
        if o.type == "MESH" and o.name.split(".")[0] in ("tt", "tr", "tp", "tb", "gl", "gi", "gt", "sb", "sk", "rm", "lp", "hpm", "sc", "cu", "cf", "Torus") and -1.1 < o.matrix_world.translation.x < 0 and .9 < o.matrix_world.translation.y < 2.2: bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.parent is None and o.type != "LIGHT" and abs(o.location.x + .6) < .85 and 1.6 < o.location.y < 1.85 and o.location.z < .1: [bpy.data.objects.remove(q, do_unlink=True) for q in [*o.children_recursive, o]]
    area((-.4, -3.4, 2.7), (-.4, 1, 1), 3, 120, (1, .84, .68))
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT": o.visible_glossy = False
    K.camera(loc, tgt, lens, None); bpy.context.scene.camera.data.sensor_fit = "HORIZONTAL"; bpy.context.scene.view_settings.exposure = exp; K.compositor(bloom=.35)
    out = P / ("plates_prev" if pv else "plates") / n; out.mkdir(parents=True, exist_ok=True); sc = bpy.context.scene; bpy.context.view_layer.update(); M = sc.camera.matrix_world
    json.dump(dict(M=[list(r) for r in M], f=w * lens / 36, cx=w / 2, cy=h / 2, w=w, h=h), open(out / "cam.json", "w")); sc.render.filepath = str(out / "plate.png"); bpy.ops.render.render(write_still=True); S.depth_pass(out); print("[set]", n, flush=True)
A = sys.argv[1:]
if "tegak" in A: go("panggung", (.55, -4.3, 1.38), (.75, 2.0, 1.20), 38, 1.35, "--preview" in A, True)
else: go("barisan", (-.25, -5.0, 1.45), (-.25, 2.0, 1.28), 26, 1.35, "--preview" in A)
