"""mobil 3D melintas di depan kamera (adegan pembuka): PNG alpha dari kamera set 'luar'"""
import sets as SS, sets_ll as S, json
from sets_ll import *
N = 40; X0, X1 = -3.8, 6.6; OUT = P / "mobil"; OUT.mkdir(exist_ok=True); c0 = json.load(open(P / "plates/luar/cam.json")); K.reset(); w, h = c0["w"] // 2, c0["h"] // 2; K.setup_render(w, h, samples=14); sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; K.world_color((.05, .06, .09), 1)
n = SS.grup(SS.mobil, (0, -5.2, -.07), 1.75); e = n[0].parent
while e.parent: e = e.parent
b = K._bsdf(bpy.data.materials["cr"]); b.inputs["Base Color"].default_value = (.022, .032, .055, 1)
hl = K.mat_emit("hl", (1, .86, .62), 22); tl = K.mat_emit("tl", (1, .05, .03), 9)
for y in (-.31, .31): a = K.box("l", (1.092, y, .405), (.02, .15, .055), hl); a.parent = e; q = K.box("t", (-1.10, y, .43), (.02, .17, .05), tl); q.parent = e
area((0, -.6, 3.2), (1, -5.2, .5), 4, 420, (1, .68, .38)); area((3, -9, 5), (1, -5.2, .4), 4, 160, (.5, .62, 1)); area((-4, -1.5, 4.3), (0, -5, .5), 1, 220, (1, .72, .42))
cm = SS.V["luar"][1]; cam(**cm, exp=1.0, bloom=.0); 
for o in sc.objects:
    if o.type == "LIGHT": o.visible_camera = False
for i in range(N): e.location.x = X0 + (X1 - X0) * i / (N - 1); sc.render.filepath = str(OUT / f"{i:03d}.png"); bpy.ops.render.render(write_still=True)
json.dump(dict(x0=X0, x1=X1, n=N), open(OUT / "i.json", "w")); print("[mobil] selesai", flush=True)
