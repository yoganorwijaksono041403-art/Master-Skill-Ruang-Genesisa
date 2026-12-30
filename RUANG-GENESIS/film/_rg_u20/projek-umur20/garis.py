"""Garis waktu usia 20 -> 40: kamera 3D bergerak sungguhan (render per frame). python garis.py [n0 n1] [--test]"""
import sets_ll as S, sys, math, json, random
from sets_ll import *
N = 84; OUT = P / "garis"; OUT.mkdir(exist_ok=True)
def rumah(x, y, tahap):
    """0 fondasi, 1 dinding setengah, 2 rangka+dinding, 3 atap tanpa lampu, 4 rumah jadi menyala"""
    c = K.mat_pbr("bt", "concrete_wall_006", scale=.8, tint=(.5, .5, .52)); br = K.mat_pbr("bk", "red_brick_03", scale=1.1, tint=(.52, .42, .36)); wd = K.mat_pbr("wd", "dark_wood", scale=.8); pl = K.mat_pbr("pl", "painted_plaster_wall", scale=.8, tint=(.78, .74, .68))
    K.box("fd", (x, y, .08), (2.3, 1.9, .16), c, .015)
    if tahap == 0:
        for i in range(5): K.cylinder("rb", (x - 1 + i * .5, y - .8, .4), .014, .55, K.mat_basic("st", (.3, .16, .1), .5, .8), 8)
        return
    h = {1: .45, 2: 1.05, 3: 1.25, 4: 1.25}[tahap]; m = br if tahap < 3 else pl
    for a in ((x - 1.05, y, .1, 1.8, h), (x + 1.05, y, .1, 1.8, h)): K.box("wl", (a[0], a[1], .16 + h / 2), (a[2], a[3], a[4]), m)
    K.box("wb", (x, y + .85, .16 + h / 2), (2.2, .1, h), m)
    for q in (-.78, .78): K.box("wf", (x + q, y - .85, .16 + h / 2), (.64, .1, h), m)
    K.box("wf2", (x, y - .85, .16 + h * .9), (.95, .1, h * .2), m)
    if tahap >= 2:
        for q in (-1.05, 0, 1.05):
            for s in (-1, 1): K.box("rf", (x + q, y + s * .5, .16 + 1.25 + .33), (.06, 1.28, .06), wd, rot=(s * R(-33), 0, 0))
    if tahap >= 3:
        rt = K.mat_pbr("rt", "clay_roof_tiles", scale=.9, tint=(.42, .25, .2))
        for s in (-1, 1): K.box("rs", (x, y + s * .53, .16 + 1.25 + .36), (2.6, 1.38, .06), rt, rot=(s * R(-33), 0, 0))
        g = K.mat_emit("lit", (1, .68, .34), 9) if tahap == 4 else K.mat_basic("dkw", (.02, .025, .03), .1)
        for q in (-.78, .78): K.box("wd", (x + q, y - .905, .85), (.36, .02, .42), g)
        K.box("dr", (x, y - .86, .62), (.42, .05, .92), wd)
        if tahap == 4: K.light_point("hl", (x, y - 1.3, 1.1), 60, (1, .7, .4), .1); K.light_point("hi", (x, y, .8), 60, (1, .7, .4), .1)
def build():
    random.seed(3); K.world_color((.006, .007, .01), 1)
    K.plane("fl", (0, 14, 0), (40, 60), K.mat_pbr("mb", "marble_01", scale=.4, tint=(.07, .07, .075), rough_mult=.35), uv_scale=(12, 18)); g = K.mat_gold("g", .22); K.box("ln", (-.95, 12, .006), (.05, 44, .012), g)
    ft = bpy.data.fonts.load(str(P.parents[1] / "assets/fonts/Cinzel-Bold.ttf"))
    for k, a in enumerate((20, 25, 30, 35, 40)):
        y = 1.0 + k * 4.2; c = bpy.data.curves.new("t", "FONT"); c.body = str(a); c.font = ft; c.size = .92; c.extrude = .09; c.bevel_depth = .014; c.align_x = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.location = (-1.0, y, .02); o.rotation_euler = (R(90), 0, R(14)); c.materials.append(g)
        K.box("tk", (-.95, y - .35, .008), (.9, .05, .014), g); spot((-1.6, y - 2.2, 4.2), (-.9, y, .4), 900, (1, .8, .52), 40, .1); rumah(2.25, y + 1.4, k); spot((-.6, y - 2.6, 4.2), (2.25, y + 1.0, .7), 1300, (.95, .86, .78), 52, .2)
    fit("covered_car", (-2.3, 20.6, 0), rz=35, size=3.0)
    area((0, 26, 5), (0, 14, 0), 8, 260, (.55, .62, .9)); fog(.012, (.85, .88, 1), (38, 50, 9), (0, 16, 4.45))
    K.camera((0, 0, 1), (0, 1, 1), 50, None); sc = bpy.context.scene; sc.camera.data.sensor_fit = "HORIZONTAL"; sc.view_settings.exposure = .8; K.compositor(bloom=.35)
def campos(u):
    e = u * u * (3 - 2 * u); y = -5.2 + 18.5 * (e ** 1.12); return (-.05 - .35 * math.sin(e * 3.1), y, 1.35 + .55 * math.sin(e * 3.1) + .15 * e), (.35 + .5 * e, y + 7.2, .95 + .1 * e)
if __name__ == "__main__":
    ar = [a for a in sys.argv[1:] if not a.startswith("--")]; t = "--test" in sys.argv; K.reset(); K.setup_render(360 if t else 720, 640 if t else 1280, samples=10 if t else 14); cy = bpy.context.scene.cycles; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.volume_bounces = 0; cy.adaptive_threshold = .06; bpy.context.scene.render.use_persistent_data = True; build()
    sc = bpy.context.scene
    for o in sc.objects:
        if o.type == "LIGHT": o.visible_camera = False
    for i in ([0, 30, 55, 83] if t else range(int(ar[0]) if ar else 0, int(ar[1]) if ar else N)):
        l, g = campos(i / (N - 1)); sc.camera.location = l; sc.camera.data.lens = 46; K.look_at(sc.camera, g); bpy.context.view_layer.update(); M = sc.camera.matrix_world; f = sc.render.resolution_x * 46 / 36
        json.dump(dict(M=[list(r_) for r_ in M], f=f, w=sc.render.resolution_x, h=sc.render.resolution_y), open(OUT / f"{'t' if t else ''}{i:03d}.json", "w")); sc.render.filepath = str(OUT / f"{'t' if t else ''}{i:03d}.png"); import time; t0 = time.time(); bpy.ops.render.render(write_still=True); print("[f]", i, round(time.time() - t0, 1), flush=True)
