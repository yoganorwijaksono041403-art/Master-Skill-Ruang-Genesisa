"""Sisipan pembayaran: tangan 3D berjari mendekatkan ponsel ke mesin EDC (kontak, layar jadi hijau)"""
import sets as SS, sets_ll as S, sys, math
from sets_ll import *
N = 24; OUT = P / "edc"; OUT.mkdir(exist_ok=True)
if __name__ == "__main__":
    t = "--test" in sys.argv; K.reset(); K.setup_render(*((360, 640) if t else (720, 1280)), samples=12); sc = bpy.context.scene; cy = sc.cycles; cy.max_bounces = 4; cy.volume_bounces = 0; cy.use_light_tree = True; sc.render.use_persistent_data = True; SS._k(False)()
    bk = K.mat_basic("bk2", (.025, .025, .028), .4, .2, coat=.3); C = Vector((2.14, 2.06, 1.10))
    for o in list(bpy.data.objects):
        if o.name.startswith("edc"): bpy.data.objects.remove(o, do_unlink=True)
    rt = (R(16), 0, 0); K.box("e1", C + Vector((0, 0, .036)), (.082, .175, .034), bk, .010, rot=rt); ld = K.mat_emit("led", (.35, .62, 1), 1.0); K.plane("e2", C + Vector((0, .042, .0665)), (.062, .058), ld, rot=rt)
    ky = K.mat_basic("ky", (.55, .56, .58), .6)
    for r_ in range(4):
        for c_ in range(3): K.box("ky", C + Vector(((c_ - 1) * .021, -.012 - r_ * .0175, .0545 - r_ * .0050)), (.016, .0115, .005), ky if r_ < 3 else (K.mat_basic("km", (.6, .08, .06), .6) if c_ == 0 else K.mat_basic("kh", (.08, .45, .16), .6) if c_ == 2 else ky), .002, rot=rt)
    a0 = set(bpy.data.objects); hd = K.mat_basic("hnd", (.012, .012, .013), .38, coat=.3); sl = K.mat_pbr("wol", "painted_plaster_wall", scale=.2, tint=(.030, .030, .034)); q = Vector((0, 0, 0)); ph = K.box("ph", (.0, .055, .0), (.072, .150, .0085), K.mat_basic("hpk", (.02, .02, .023), .12, .7, coat=1), .004); K.plane("ps", (.0, .055, .0048), (.066, .140), K.mat_emit("psc", (.16, .32, .62), 1.1))
    K.sphere("palm", (.030, -.040, -.012), .038, hd)
    for k in range(4): jj = Vector((.040, -.012 + .024 * k, -.014)); SS.jari3d(jj, (.10, .25, -.2), (-1, 0, .1), hd, .95, .85)
    for k in range(4): SS.jari3d((-.041, .012 + .024 * k, -.006), (.05, .05, 1), (1, 0, 0), hd, .42, 1.0)
    SS.jari3d((.030, -.018, .012), (-.35, 1, .15), (-1, .2, -.3), hd, 1.15, .30); u = Vector((.030, -.040, -.012)); e = Vector((.16, -.36, .02)); d = e - u
    for nm, m, r_, f0, f1 in (("mns", K.mat_basic("mns", (.82, .81, .78), .8), .0345, .10, .24), ("lgn", sl, .041, .20, 1.0)): p0, p1 = u + d * f0, u + d * f1; o = K.cylinder(nm, (p0 + p1) / 2, r_, (p1 - p0).length, m, 40) or bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    gr = bpy.data.objects.new("tgn", None); sc.collection.objects.link(gr); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in a0 and o is not gr]:
        if o.parent is None: o.parent = gr
    area((1.7, 1.3, 1.9), C, .5, 9, (1, .80, .58)); K.camera((2.02, 1.44, 1.50), tuple(C + Vector((0, .02, .05))), 62, .58, 3.2); sc.camera.data.sensor_fit = "HORIZONTAL"; sc.view_settings.exposure = .8; K.compositor(bloom=.25)
    for o in sc.objects:
        if o.type == "LIGHT": o.visible_glossy = False; o.visible_camera = False
    for i in ([0, 12, 23] if t else range(N)):
        T = i / (N - 1) * 1.55; u_ = min(1, T / .62); k = u_ * u_ * (3 - 2 * u_); g = max(0, min(1, (T - .70) / .12)); gr.location = C + Vector((.13 - .10 * k, -.32 + .215 * k, .20 - .118 * k)); gr.rotation_euler = (R(24 - 8 * k), 0, R(14 - 8 * k)); em = [n_ for n_ in ld.node_tree.nodes if n_.type in ("EMISSION", "BSDF_PRINCIPLED")][0]
        cs = em.inputs["Color"] if "Color" in em.inputs else em.inputs["Emission Color"]; cs.default_value = (.35 - .25 * g, .62 + .30 * g, 1 - .65 * g, 1); sc.render.filepath = str(OUT / f"{'t' if t else ''}{i:03d}.png"); bpy.ops.render.render(write_still=True); print("[f]", i, flush=True)
