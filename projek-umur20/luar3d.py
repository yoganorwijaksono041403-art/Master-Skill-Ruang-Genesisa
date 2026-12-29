"""Pembuka: kamera 3D sungguhan. python luar3d.py latar|mobil [--test]"""
import sets as SS, sets_ll as S, sys, json, math, time
from sets_ll import *
N = 48; TE = 5.5; OUT = P / "luar3d"; OUT.mkdir(exist_ok=True)
def jalur(T):
    u = min(1, max(0, T / TE)); e = u * .5 + u * u * (3 - 2 * u) * .5; return (2.75 - .65 * e, -8.35 + 1.75 * e, 1.42 + .10 * e), (-.45 + .15 * e, .1, 1.66 - .04 * e)
def pasang(T): sc = bpy.context.scene; l, g = jalur(T); sc.camera.location = l; K.look_at(sc.camera, g); bpy.context.view_layer.update()
def meta(f): sc = bpy.context.scene; json.dump(dict(M=[list(r_) for r_ in sc.camera.matrix_world], f=sc.render.resolution_x * LENS / 36, w=sc.render.resolution_x, h=sc.render.resolution_y), open(f, "w"))
LENS = 46
if __name__ == "__main__":
    t = "--test" in sys.argv; K.reset(); w, h = (360, 640) if t else (720, 1280); K.setup_render(w, h, samples=12); sc = bpy.context.scene; cy = sc.cycles; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.volume_bounces = 0; cy.adaptive_threshold = .06; cy.use_light_tree = True; sc.render.use_persistent_data = True
    if sys.argv[1] == "latar":
        SS.s_luar(); K.camera((0, -8, 1), (0, 1, 1), 50, None); sc.camera.data.sensor_fit = "HORIZONTAL"; sc.camera.data.lens = LENS; sc.view_settings.exposure = 1.3; K.compositor(bloom=.45)
        for o in sc.objects:
            if o.type == "LIGHT": o.visible_camera = False
        for i in ([0, 40, 63] if t else range(N)):
            f = OUT / f"{'t' if t else ''}{i:03d}.png"
            if f.exists() and not t: continue
            t0 = time.time(); pasang(TE * i / (N - 1)); meta(str(f)[:-3] + "json"); sc.render.filepath = str(f); bpy.ops.render.render(write_still=True); print("[f]", i, round(time.time() - t0, 1), flush=True)
    elif sys.argv[1] == "dalam":                       # kedalaman per frame utk halangan kusen
        SS.s_luar(); K.camera((0, -8, 1), (0, 1, 1), 50, None); sc.camera.data.sensor_fit = "HORIZONTAL"; sc.camera.data.lens = LENS; import shutil
        for i in range(N): pasang(TE * i / (N - 1)); d = OUT / "z"; d.mkdir(exist_ok=True); S.depth_pass(d); shutil.move(str(d / "depth.npy"), str(OUT / f"{i:03d}.npy"))
        print("[z] ok", flush=True)
    else:
        sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; K.world_color((.05, .06, .09), 1); n = SS.grup(lambda: SS.mobil((.016, .020, .030), 0, True), (0, -5.0, -.07), 1.75); e = n[0].parent
        while e.parent: e = e.parent
        VL = {}                                                     # velg berputar sesuai laju: sudut = jarak / jari-jari ban
        for o in n:
            if o.name.startswith("pl") and not o.name.startswith("plat"): VL[o.name] = (o, .69 if sum(v.co.x for v in o.data.vertices) > 0 else -.69)
        area((0, -.6, 3.2), (1, -5, .5), 4, 420, (1, .68, .38)); area((3, -9, 5), (1, -5, .4), 4, 120, (.5, .62, 1)); area((-4, -1.5, 4.3), (0, -5, .5), 1, 220, (1, .72, .42)); K.camera((0, -8, 1), (0, 1, 1), 50, None); sc.camera.data.sensor_fit = "HORIZONTAL"; sc.camera.data.lens = LENS; sc.view_settings.exposure = 1.3
        for o in sc.objects:
            if o.type == "LIGHT": o.visible_camera = False
        for k in ([24, 33] if t else range(0, 66)): 
            T = k / 30; pasang(T); e.location.x = -3.8 + 5.2 * T; e.rotation_euler = (0, R(.25 * math.sin(T * 9)), 0); th = 5.2 * T / (.19 * 1.75)
            for o, xc in VL.values(): o.rotation_euler = (0, th, 0); o.location = (xc - (xc * math.cos(th) + .19 * math.sin(th)), 0, .19 - (-xc * math.sin(th) + .19 * math.cos(th)))
            sc.render.filepath = str(P / f"mobil/{'t' if t else 'm'}{k:03d}.png"); bpy.ops.render.render(write_still=True)
        print("[mobil] ok", flush=True)
