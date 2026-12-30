"""Set film 'Umur 20-an': kafe malam. python sets.py <view|all> [--preview]"""
import sets_ll as S, sys, argparse, random
from sets_ll import *
IM = P / "img"
GOLDM = lambda: K.mat_gold("gm", .3)
def pendant(x, y, z=2.05, e=48):
    K.cylinder("cd", (x, y, (z + 3.2) / 2), .006, 3.2 - z, K.mat_basic("k", (.02,) * 3)); K.cylinder("sh", (x, y, z), .15, .2, K.mat_basic("shd", (.025, .024, .022), .35, .6), 48); K.cylinder("shg", (x, y, z - .101), .146, .006, GOLDM(), 48); K.sphere("bl", (x, y, z - .12), .05, K.mat_emit("be", (1, .66, .34), 34), seg=24); K.light_spot("ps", (x, y, z - .1), (x, y, 0), e * 5, (1, .69, .4), 105, .8, .06); K.light_point("pp", (x, y, z - .16), e * .45, (1, .68, .4), .06)
def cup(x, y, z=.76, coffee=True, s=1.0):
    w = K.mat_basic("cw", (.86, .84, .8), .22, coat=.5); K.cylinder("sc", (x, y, z + .006), .075 * s, .012, w, 48, bevel=.003); K.cylinder("cu", (x, y, z + .05 * s), .042 * s, .075 * s, w, 48, bevel=.004); K.cylinder("cf", (x, y, z + .0885 * s), .037 * s, .002, K.mat_basic("cof", (.035, .014, .006), .08, coat=1), 48)
    bpy.ops.mesh.primitive_torus_add(major_radius=.022 * s, minor_radius=.006 * s, location=(x + .05 * s, y, z + .052 * s), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(w)
def meja(x, y, r=.42):
    K.cylinder("tt", (x, y, .745), r, .035, K.mat_pbr("tw", "european_walnut_veneer_04", scale=1.2, tint=(.62, .46, .34), rough_mult=.45), 96, bevel=.008); K.cylinder("tr", (x, y, .725), r + .003, .02, GOLDM(), 96); K.cylinder("tp", (x, y, .37), .035, .72, K.mat_basic("bk", (.02,) * 3, .3, .8)); K.cylinder("tb", (x, y, .015), .24, .03, K.mat_basic("bk", (.02,) * 3, .3, .8), 64, bevel=.008)
def kursi(x, y, rz): fit("dining_chair_02", (x, y, 0), rz=rz, height=.88)
def s_kafe(buka=None):
    random.seed(4); K.world_color((.012, .014, .02), .7); W, D0, D1, H = 9.0, -5.2, 4.4, 3.2; cy, L = (D0 + D1) / 2, D1 - D0
    K.box("floor", (0, cy, -.05), (W, L, .1), K.mat_pbr("fl", "herringbone_parquet", scale=.9, tint=(.34, .27, .22), rough_mult=.8)); K.box("ceil", (0, cy, H + .05), (W, L, .1), K.mat_basic("ce", (.035, .034, .034), .8))
    dk = K.mat_pbr("dw", "dark_paneled_wood" if False else "painted_plaster_wall", scale=.7, tint=(.13, .135, .13), bump=.5); br = K.mat_pbr("br", "brick_wall_006" if False else "red_brick_03", scale=.7, tint=(.30, .24, .21)); bk = K.mat_basic("blk", (.018, .018, .02), .35, .6)
    K.box("left", (-W / 2 - .06, cy, H / 2), (.12, L, H), dk); K.box("right", (W / 2 + .06, cy, H / 2), (.12, L, H), br)
    # dinding kaca ke jalan
    x0, x1 = -4.5, 1.35; K.box("sill", ((x0 + x1) / 2, D1, .22), (x1 - x0, .16, .44), bk); K.box("head", ((x0 + x1) / 2, D1, 2.98), (x1 - x0, .16, .5), bk); K.box("bw", (2.95, D1 + .02, H / 2), (3.2, .16, H), br)
    for k in range(5): xx = x0 + (x1 - x0) * k / 4; K.box("mu", (xx, D1, 1.6), (.07, .12, 3.2), bk)
    K.box("mh", ((x0 + x1) / 2, D1, 2.2), (x1 - x0, .08, .045), bk)
    gl = K.mat_basic("gls", (.5, .6, .7), .02, 0, alpha=.07, coat=1); K.box("glass", ((x0 + x1) / 2, D1, 1.6), (x1 - x0, .012, 2.6), gl)
    K.plane("night", (-1.6, 11.5, 2.7), (22, 8.2), K.mat_image_emit("nt", IM / "malam.png", 1.0), rot=(R(90), 0, 0)); K.plane("road", (-1.6, 8, -.02), (22, 7), K.mat_basic("rd", (.02, .022, .026), .12, 0, coat=1)); K.light_area("st", (-3.4, 6.2, 3.2), 1.2, 240, (1, .62, .32), rot=(R(-60), 0, 0)); K.light_area("st2", (.2, 6.5, 3.2), 1.4, 130, (.5, .66, 1), rot=(R(-62), 0, 0))
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT": o.visible_glossy = False
    # bar
    K.box("bar", (3.1, 2.35, .53), (2.6, .62, 1.06), K.mat_pbr("bar", "dark_wooden_planks", scale=1, tint=(.42, .34, .28)), .015); K.box("bart", (3.05, 2.33, 1.08), (2.8, .76, .05), K.mat_pbr("mar", "marble_01", scale=.8, tint=(.16, .15, .15), rough_mult=.4), .012); K.box("barg", (3.05, 1.945, 1.045), (2.8, .012, .02), GOLDM())
    st = K.mat_basic("ste", (.62, .62, .64), .2, 1); K.box("esp", (3.35, 2.4, 1.32), (.72, .42, .42), st, .03); K.box("espt", (3.35, 2.4, 1.56), (.76, .46, .05), GOLDM(), .01); K.box("espf", (3.35, 2.18, 1.3), (.6, .03, .16), bk, .01)
    for x in (3.18, 3.5): K.cylinder("grp", (x, 2.15, 1.27), .035, .08, st); K.cylinder("hnd", (x, 2.06, 1.24), .013, .16, bk, rot=(R(80), 0, 0))
    fit("CashRegister_01", (2.25, 2.35, 1.1), rz=180, height=.32); cup(2.75, 2.15, 1.1); cup(2.92, 2.2, 1.1)
    for z in (1.62, 2.1):
        K.box("sf", (3.1, 4.18, z), (2.6, .26, .035), K.mat_pbr("sfw", "dark_wooden_planks", scale=1, tint=(.6, .45, .34)))
        for i in range(10): fit(("jug_01", "brass_pot_01", "ceramic_vase_02", "brass_vase_01", "ceramic_pot")[(i * 3 + int(z * 7)) % 5], (1.95 + i * .255, 4.17, z + .02), rz=i * 50, height=.16 + .05 * (i % 3))
        K.light_area("sfl", (3.1, 4.02, z + .4), .06, 9, (1, .7, .4), size_y=None)
    K.box("tvb", (1.95, 4.24, 2.72), (.98, .06, .58), bk, .012); K.plane("tv", (1.95, 4.2, 2.72), (.92, .52), K.mat_image_emit("tvm", IM / "tv.png", 1.4), rot=(R(90), 0, 0)); K.plane("menu", (4.42, .6, 1.8), (.9, 1.2), K.mat_image_emit("mn", IM / "menu.png", .35), rot=(R(90), 0, R(-90)))
    # meja utama & lainnya
    meja(-.6, 1.6); kursi(-1.32, 1.72, 90); kursi(.12, 1.72, -90); kursi(-.86, 2.34, 12); kursi(-.30, 2.34, -12); cup(-.82, 1.46); cup(-.33, 1.72); cup(-.72, 1.88); cup(-.44, 1.9); pendant(-.6, 1.65, 2.12, 62)
    meja(-3.2, 2.7, .36); kursi(-3.85, 2.8, 90); kursi(-2.55, 2.8, -90); cup(-3.1, 2.6); pendant(-3.2, 2.7, 2.1, 34)
    meja(1.15, 3.2, .34); kursi(.6, 3.25, 90); cup(1.1, 3.1); pendant(1.15, 3.2, 2.12, 26); meja(2.6, -.6, .4); kursi(3.3, -.5, -90); pendant(2.6, -.6, 2.1, 34)
    for x in (2.45, 3.1, 3.75): pendant(x, 2.2, 2.25, 26)
    fit("potted_plant_04", (-4.05, 3.85, 0), height=1.3); fit("potted_plant_01", (1.0, 4.0, 0), height=.8)
    area((-1.8, -2.6, 2.6), (-.6, 1.6, 1.0), 1.4, 42, (1, .8, .6)); fog(.010, (1, .86, .7), (8.8, 9.4, 3.1), (0, cy, 1.6))
def s_luar(mobil=True, door=55):
    """Jalan kota basah malam + fasad KOPI MALAM + sedan hitam terparkir di tepi jalan (pintu pengemudi terbuka)."""
    import envs2, mobil as MB0; envs2.street_night_rain("vertical"); MB0.malam()
    for o in bpy.data.objects:            # papan neon sisi kiri jalan tercermin dari arah jalan: balik sumbu-x
        if o.name.startswith("sign-1"): o.scale.x *= -1
    K.plane("papan", (-6.6, 8.2, 2.42), (3.1, .8), K.mat_image_emit("pp", IM / "papan_kafe.png", 3.2), rot=(R(90), 0, R(90)))
    K.plane("etalase", (-6.62, 8.2, 1.12), (3.0, 1.75), K.mat_image_emit("et", IM / "etalase_kafe.png", 1.4), rot=(R(90), 0, R(90)))
    K.light_area("etl", (-5.6, 8.2, 2.4), 2.2, 160, (1, .72, .42), rot=(0, R(-90), 0))
    if mobil:
        import mobil as MB; car = MB.sedan(on=False, door=door); car.location = (-2.35, 6.2, 0)
V = {
 "kota": (lambda: s_luar(mobil=False), dict(loc=(1.5, -26, 17), tgt=(-2.5, 14, 0), lens=28, dof=30, f=8, m=1.7), dict(exp=-.45, bloom=.6)),
 "trotoar": (s_luar, dict(loc=(-3.9, 3.0, 1.25), tgt=(-6.6, 8.4, 1.7), lens=30, dof=3.4, f=2.4, m=1.8), dict(exp=.1, bloom=.55)),
 "aspal": (s_luar, dict(loc=(-.85, 4.2, .28), tgt=(-1.7, 6.6, .42), lens=36, dof=1.5, f=1.4, m=1.8), dict(exp=.1, bloom=.55)),
 "cu_dimas": (s_kafe, dict(loc=(-.48, .25, 1.22), tgt=(-.86, 2.3, 1.05), lens=34, dof=2.1, f=1.6, m=2.1), dict(exp=.85, bloom=.35)),
 "cu_andre": (s_kafe, dict(loc=(-.78, .25, 1.22), tgt=(-.30, 2.3, 1.05), lens=34, dof=2.1, f=1.6, m=2.1), dict(exp=.85, bloom=.35)),
 "ots_dimas": (s_kafe, dict(loc=(-1.78, 1.22, 1.28), tgt=(-.84, 2.32, 1.02), lens=34, dof=1.45, f=1.8, m=2.0), dict(exp=.85, bloom=.35)),
 "luar": (s_kafe, dict(loc=(-1.4, 7.2, 1.35), tgt=(-.6, 1.6, 1.0), lens=30, dof=5.7, f=3.2, m=1.9), dict(exp=.2, bloom=.45)),
 "cangkir": (s_kafe, dict(loc=(-1.02, 1.12, .93), tgt=(-.82, 1.46, .8), lens=42, dof=.42, f=1.4, m=1.8), dict(exp=.8, bloom=.3)),
 "lebar": (s_kafe, dict(loc=(1.45, -4.1, 1.5), tgt=(-.25, 2.4, 1.18), lens=30, dof=6.0, f=5.6, m=1.95), dict(exp=.95, bloom=.35)),
 "kasir": (s_kafe, dict(loc=(.9, -1.5, 1.45), tgt=(2.9, 2.4, 1.2), lens=32, dof=4.2, f=2.4, m=1.8), dict(exp=.9, bloom=.35)),
 "meja_dekat": (s_kafe, dict(loc=(-.55, .55, 1.32), tgt=(-.58, 1.62, .76), lens=34, dof=1.2, f=2.8, m=1.8), dict(exp=.8, bloom=.3)),
 "dua": (s_kafe, dict(loc=(-.45, -1.75, 1.22), tgt=(-.6, 1.65, 1.0), lens=30, dof=3.25, f=2.4, m=1.8), dict(exp=.8, bloom=.35)),
 "cu_riki": (s_kafe, dict(loc=(-1.75, -.55, 1.28), tgt=(.05, 1.6, 1.1), lens=34, dof=2.8, f=1.4, m=2.2), dict(exp=.85, bloom=.35)),
 "cu_gen": (s_kafe, dict(loc=(.45, -.6, 1.2), tgt=(-1.18, 1.6, 1.1), lens=34, dof=2.75, f=1.4, m=2.2), dict(exp=.85, bloom=.35)),
}
S.V.clear(); S.V.update(V)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("v", nargs="+"); ap.add_argument("--preview", action="store_true"); a = ap.parse_args()
    for v in (list(V) if a.v == ["all"] else a.v):
        try: S.render(v, a.preview)
        except Exception: import traceback; traceback.print_exc(); print("[GAGAL]", v, flush=True)
