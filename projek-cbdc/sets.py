"""Set tambahan film CBDC. python sets.py <view|all> [--preview]"""
import sets_ll as S, sys, argparse, random
from sets_ll import *
IM = P / "img"
def s_kendali():
    """Ruang kendali: dinding monitor, konsol panjang dengan satu tombol merah, cahaya dingin."""
    K.world_color((.012, .016, .026), .6)
    walls(8, -5, 4.2, 3.6, K.mat_pbr("cf", "concrete_floor_painted", scale=.6, tint=(.3, .33, .38), rough_mult=.45), K.mat_pbr("cw", "concrete_wall_007", scale=.5, tint=(.3, .34, .4)))
    fr = K.mat_basic("fr", (.03, .03, .035), .3, .8)
    k = 0
    for r_ in range(3):
        for c_ in range(5):
            x, z = -2.9 + c_ * 1.45, 1.15 + r_ * .86; K.box("mb", (x, 4.1, z), (1.38, .08, .8), fr, .01); K.plane("ms", (x, 4.05, z), (1.3, .72), K.mat_image_emit("m%d" % k, IM / f"mon{k % 6}.png", 1.5), rot=(R(90), 0, 0)); k += 1
    dk = K.mat_basic("dk", (.05, .055, .065), .35, .7); K.box("con", (0, 1.7, .42), (5.2, .8, .84), dk, .03); K.box("con2", (0, 1.62, .9), (5.3, .95, .07), K.mat_basic("dk2", (.09, .1, .12), .3, .6), .02)
    rnd = random.Random(3)
    for i in range(46):
        x, y = rnd.uniform(-2.5, 2.5), rnd.uniform(1.3, 1.95)
        if abs(x) < .35: continue
        K.box("bt", (x, y, .945), (.07, .05, .025), K.mat_emit("be%d" % i, rnd.choice(((.2, .9, .5), (.2, .6, 1), (1, .6, .1), (.8, .85, .9))), 1.6), .004)
    K.cylinder("rb", (0, 1.55, .95), .17, .05, K.mat_basic("rbm", (.6, .6, .62), .25, 1), bevel=.01); K.cylinder("rr", (0, 1.55, 1.0), .125, .09, K.mat_basic("rbr", (.7, .02, .03), .25, emission=(1, .05, .05), estr=2.2), bevel=.02)
    area((0, 3.6, 2.2), (0, 0, .8), 6, 260, (.45, .68, 1), 2.4); spot((0, -.3, 3.5), (0, 1.5, .9), 190, (1, .3, .25), 40, .1); spot((-3.2, -2, 3.4), (0, 0, 1), 260, (1, .82, .62), 45, .2)
    for x in (-3.7, 3.7): fit("security_camera_01", (x * .93, 3.6, 3.05), rz=180, size=.42)
    fog(.012, (.7, .82, 1), (7.8, 9, 3.5), (0, -.4, 1.8))
def s_papan():
    """Ruang penyelidik: papan gabus penuh catatan, foto, dan benang merah; satu lampu gantung."""
    K.world_color((.015, .014, .014), .6)
    walls(6.4, -4.6, 2.2, 3.1, wood((.34, .23, .16), "wood_floor_worn", 1), K.mat_pbr("bw", "red_brick_03", scale=.7, tint=(.34, .29, .27)))
    K.box("bf", (0, 2.12, 1.72), (3.7, .06, 2.0), K.mat_pbr("wf", "dark_wood", scale=1), .015); ck = K.mat_pbr("ck", "plywood", scale=1.6, tint=(.72, .5, .3)); K.box("bd", (0, 2.08, 1.72), (3.5, .05, 1.82), ck)
    items = [("note_cbdc", 0, 1.78, .78, .46, 0), ("note_2030", -1.12, 2.25, .78, .46, -4), ("note_tunai", 1.12, 2.22, .78, .46, 3), ("foto1", -1.2, 1.42, .5, .38, 5), ("foto6", 1.22, 1.4, .5, .38, -5), ("mon1", -.45, 2.38, .42, .3, 4), ("mon3", .42, 2.36, .4, .28, -3), ("koran", -.45, 1.14, .5, .56, -3), ("koran", .5, 1.12, .48, .54, 5)]
    red = K.mat_basic("red", (.62, .01, .02), .6)
    def pin(x, z): K.sphere("pn", (x, 2.0, z), .024, K.mat_basic("pp", (.7, .02, .03), .25, coat=.5), seg=16)
    for n, x, z, w, h, a in items:
        m = bpy.data.materials.new("n"); m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); f = IM / (n + (".jpg" if n.startswith("foto") else ".png")); t.image = bpy.data.images.load(str(f)); m.node_tree.links.new(t.outputs[0], K._bsdf(m).inputs["Base Color"]); K._bsdf(m).inputs["Roughness"].default_value = .75
        K.box("bp", (x, 2.043, z), (w + .035, .006, h + .035), K.mat_basic("wh", (.85, .83, .76), .8), rot=(0, R(a), 0)); K.plane("np", (x, 2.036, z), (w, h), m, rot=(R(90), R(a), 0)); pin(x, z + h / 2 - .03)
    def string(a, b):
        A, B = Vector((a[0], 2.0, a[1])), Vector((b[0], 2.0, b[1])); d = B - A; c = K.cylinder("s", (A + B) / 2, .0065, d.length, red, 8); c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    C = (0, 1.98)
    for b in ((-1.12, 2.45), (1.12, 2.42), (-1.2, 1.58), (1.22, 1.56), (-.45, 1.39), (.5, 1.36)): string(C, b)
    string((-1.12, 2.45), (-.45, 2.5)); string((.42, 2.47), (1.12, 2.42)); string((-.45, 2.5), (.42, 2.47))
    fit("metal_office_desk", (-2.1, 1.2, 0), rz=90, size=1.5); fit("book_encyclopedia_set_01", (-2.2, 1.4, .78), rz=80, size=.4); fit("desk_lamp_arm_01", (-2.1, .8, .78), rz=30, height=.5); fit("cardboard_box_01", (2.35, 1.5, 0), rz=20, size=.7); fit("cardboard_box_01", (2.3, 1.45, .45), rz=-15, size=.55); fit("steel_frame_shelves_01", (2.95, .1, 0), rz=-90, height=2.0)
    K.light_point('lp', (0, .7, 2.9), 120, (1, .7, .4), .12); spot((0, .4, 3.0), (0, 2.1, 1.7), 170, (1, .74, .44), 75, .15)
    area((2.6, -3.8, 2.2), (0, 0, 1.2), 1.4, 45, (.5, .65, 1)); fog(.012, (1, .86, .68), (6.2, 6.6, 3), (0, -1.2, 1.55))
def s_toko():
    """Warung sembako malam/siang: rak penuh, meja kasir, lampu gantung."""
    K.world_color((.03, .03, .035), .5)
    walls(6.4, -4.8, 3.2, 3.0, K.mat_pbr("tf", "floor_tiles_06", scale=.8, tint=(.68, .62, .54), rough_mult=.6), plaster((.5, .56, .46), "painted_plaster_wall"))
    sw = K.mat_pbr("sw", "dark_wooden_planks", scale=1, tint=(.75, .6, .45)); rnd = random.Random(6); T = ("can_rusted", "russian_food_cans_01", "all_purpose_cleaner", "ceramic_pot", "jug_01", "plastic_thermos", "brass_pot_01", "multi_cleaner_bottle", "ceramic_vase_02", "plastic_container")
    for z in (.5, 1.0, 1.5, 2.0):
        K.box("sh", (0, 3.0, z), (5.6, .38, .04), sw, .005)
        x = -2.65
        while x < 2.65:
            w = rnd.uniform(.14, .24)
            if rnd.random() < .45: K.box("bx", (x + w / 2, 3.0, z + .02 + w * .75), (w, .2, w * 1.5), K.mat_basic("bxm", rnd.choice(((.55, .08, .07), (.75, .5, .1), (.12, .3, .42), (.2, .38, .18), (.72, .68, .58))), .55), .008)
            else: fit(T[rnd.randrange(len(T))], (x + w / 2, 3.0, z + .02), rz=rnd.uniform(0, 360), height=rnd.uniform(.2, .34))
            x += w + .05
    for x in (-2.8, 0, 2.8): K.box("up", (x, 3.0, 1.2), (.06, .4, 2.4), sw)
    K.box("ct", (.9, 1.3, .48), (2.4, .6, .96), K.mat_pbr("cw", "oak_veneer_01", scale=1, tint=(.6, .42, .28)), .015); K.box("ctt", (.9, 1.3, .98), (2.5, .7, .05), sw, .01); fit("CashRegister_01", (1.6, 1.35, 1.0), rz=180, height=.36); fit("wicker_basket_01", (.2, 1.3, 1.0), size=.36); fit("bananas", (.2, 1.3, 1.1), size=.26)
    fit("wooden_crate_01", (-2.5, 1.9, 0), size=.7); fit("food_apple_01", (-2.5, 1.9, .42), size=.1); fit("wooden_crate_02", (-2.45, .75, 0), rz=25, size=.65)
    for x in (-1.5, 1.4): K.cylinder("cd", (x, 1.2, 2.7), .007, .7, K.mat_basic("k", (.02,) * 3)); K.sphere("blb", (x, 1.2, 2.3), .06, K.mat_emit("be", (1, .66, .34), 20)); K.light_point("bp", (x, 1.2, 2.28), 70, (1, .7, .42), .06)
    window(-3.18, -1.2, 1.6, 1.6, 1.5, "x", 2.6, (.7, .82, 1), 230, 1, (.4, -.6, .4)); area((2, -4.2, 2.3), (0, 0, 1.1), 1.6, 60, (1, .82, .62)); fog(.008, (1, .9, .76), (6.2, 7.8, 2.9), (0, -.8, 1.5))
def vault():
    envs.ENVS["bank_vault"]("vertical")
    for o in bpy.context.scene.objects:
        if o.name.startswith("fog_volume") and o.active_material:
            for n in o.active_material.node_tree.nodes:
                if n.type == "PRINCIPLED_VOLUME": n.inputs["Density"].default_value *= .35
    b = K.mat_pbr("mb", "marble_01", scale=.6, tint=(.62, .58, .55), rough_mult=.5); g = K.mat_gold("gd", .28)
    for x in (-2.35, 2.35):
        for y in (.6, 2.6): K.cylinder("pl", (x, y, 1.9), .23, 3.8, b); K.cylinder("pb", (x, y, .12), .32, .24, g, bevel=.03); K.cylinder("pt", (x, y, 3.3), .3, .2, g, bevel=.03)
    spot((-1.9, -2.2, 3.6), (-.6, 1.5, 1.2), 420, (1, .8, .55), 55, .2); spot((2.0, -1.8, 3.6), (.8, 2.5, 1.2), 320, (1, .74, .45), 50, .2); K.light_point("in", (0, 5.2, 1.7), 420, (1, .72, .36), .4); area((0, 4.6, 1.7), (0, 0, 1), 1.6, 260, (1, .74, .4))
V = {
 "kendali": (s_kendali, dict(loc=(-1.0, -4.5, 1.35), tgt=(.05, 1.4, 1.35), lens=32, dof=5.2, f=2.8), dict(exp=.5)),
 "kendali_jauh": (s_kendali, dict(loc=(.3, -4.8, 1.6), tgt=(0, 2, 1.55), lens=31, dof=4.5, f=2.4, m=1.6), dict(exp=.5)),
 "papan": (s_papan, dict(loc=(-.4, -3.6, 1.55), tgt=(.02, 2.0, 1.6), lens=33, dof=5.4, f=4, m=1.5), dict(exp=.55, bloom=.15)),
 "toko": (s_toko, dict(loc=(-.9, -4.2, 1.4), tgt=(.2, 1, 1.22), lens=34, dof=4.4, f=2.2), {}),
 "toko_b": (s_toko, dict(loc=(1.5, -3.9, 1.35), tgt=(.1, 1, 1.2), lens=36, dof=4.2, f=2.0), {}),
 "brankas": (vault, dict(loc=(-.3, -5.5, 1.3), tgt=(0, 2, 1.55), lens=31, dof=4.6, f=2.8, m=1.7), dict(exp=.4)),
 "server": (ex("server_room"), dict(loc=(.35, -5.8, 1.35), tgt=(0, 2, 1.3), lens=33, dof=4.8, f=2.4, m=1.8), dict(exp=.6)),
 
}
S.V.clear(); S.V.update(V)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("v", nargs="+"); ap.add_argument("--preview", action="store_true"); a = ap.parse_args()
    for v in (list(V) if a.v == ["all"] else a.v):
        try: S.render(v, a.preview)
        except Exception: import traceback; traceback.print_exc(); print("[GAGAL]", v, flush=True)
