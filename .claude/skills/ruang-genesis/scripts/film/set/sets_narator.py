"""STUDIO NARATOR: ruang kerja 3D realistis milik narator utama dengan dinding layar besar. Motion graphics tampil di layar itu (dialog: `grafis`), narator berdiri di depannya.
Sudut tegak: lebar, medium, samping, dekat. Sudut mendatar: m_lebar, m_medium, m_samping. Titik berdiri narator = (0, 0)."""
import bpy, math, random
import sets_ll as S
import envkit as K
from mathutils import Vector
R = math.radians; V = {}
def layar(c, w, h):
    """dinding layar: hijau hanya bagi kamera (diisi saat komposit); bagi ruangan ia sumber cahaya dingin, jadi lantai dan dinding ikut menyala"""
    m = bpy.data.materials.new("layar"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o = n.new("ShaderNodeOutputMaterial"); lp = n.new("ShaderNodeLightPath"); a, b = n.new("ShaderNodeEmission"), n.new("ShaderNodeEmission"); mx = n.new("ShaderNodeMixShader"); a.inputs[0].default_value = (.42, .62, 1, 1); a.inputs[1].default_value = 1.5; b.inputs[0].default_value = (0, 1, 0, 1); b.inputs[1].default_value = 1
    l.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); l.new(a.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0]); K.plane("LAYAR", c, (w, h), m, rot=(R(90), 0, 0)); x, y, z = c; S.LAYAR = [[x - w / 2, y, z + h / 2], [x + w / 2, y, z + h / 2], [x + w / 2, y, z - h / 2], [x - w / 2, y, z - h / 2]]
def aset(nama, loc, rz=0, **k):
    try: return K.import_fit(nama, loc, rot=(0, 0, R(rz)), **k)
    except Exception as e: print("[set] aset dilewati:", nama, e, flush=True)
def studio(w=3.10, h=2.95, z=3.60):
    K.world_color((.010, .012, .018)); r = random.Random(4); L = max(w + 1.9, 6.4)
    lantai = K.mat_pbr("lt", "herringbone_parquet", scale=1.0, tint=(.42, .34, .30), rough_mult=.62); dd = K.mat_pbr("dd", "concrete_wall_006", scale=1.0, tint=(.24, .24, .26)); ky = K.mat_pbr("ky", "dark_wood", scale=1.0, tint=(.62, .48, .40)); ht = K.mat_basic("ht", (.012, .012, .014), .28, coat=.5); km = K.mat_basic("km", (.42, .27, .12), .30, metal=1.0); lampu = K.mat_emit("lampu", (1, .66, .34), 7)
    K.plane("lantai", (0, -1.5, 0), (L * 2, 11), lantai); K.box("dinding", (0, 2.75, 3), (L * 2, .2, 6), dd); K.box("plafon", (0, -1.5, 6), (L * 2, 11, .1), K.mat_basic("pl", (.02, .018, .017), .95))
    for s in (-1, 1): K.box("samping", (s * L, -1.5, 3), (.2, 11, 6), dd)
    x = -L + .2          # bilah kayu tegak di kiri-kanan layar, diterangi dari celah
    while x < L:
        if abs(x) > w / 2 + .20: K.box("bilah", (x, 2.60, 3), (.055, .11, 6), ky, .006)
        x += .125
    K.box("bingkai", (0, 2.50, z), (w + .12, .10, h + .12), ht, .012); layar((0, 2.44, z), w, h)
    for s in (-1, 1): q = K.box("celah", (s * (w / 2 + .13), 2.56, z), (.03, .02, h + .1), lampu); q.visible_camera = False          # cahaya celah tanpa garis tipis: garis tipis bergelombang saat paralaks
    zb = z - h / 2 - .55; K.box("rak", (0, 2.40, .36), (w + .5, .42, .06), ky, .008); K.box("rak2", (0, 2.45, .16), (w + .4, .34, .32), ht, .01); K.box("list", (0, 2.185, .325), (w + .5, .012, .012), km)
    X = -w / 2
    while X < w / 2 - .5:          # buku dan benda di atas credenza
        for _ in range(r.randint(3, 6)): t, hh = r.uniform(.022, .045), r.uniform(.19, .27); K.box("buku", (X, 2.42, .39 + hh / 2), (t, .16, hh), K.mat_basic(f"bk{r.random():.3f}", r.choice([(.10, .02, .02), (.02, .03, .05), (.10, .08, .05), (.03, .05, .03), (.16, .13, .09)]), .65), .003, rot=(0, r.uniform(-.03, .03), 0)); X += t + .004
        X += r.uniform(.30, .55)
    aset("ArmChair_01", (-w / 2 - .95, 1.25, 0), 38, height=1.0); aset("potted_plant_04", (w / 2 + .75, 2.05, 0), 20, height=1.15); aset("side_table_01", (-w / 2 - .25, 1.75, 0), 0, height=.55)
    K.light_point("lampu_meja", (-w / 2 - .25, 1.7, .95), 26, (1, .66, .36), .07)
    S.area((-2.3, -2.6, 3.5), (0, 0, 1.4), 1.3, 170, (1, .80, .58)); S.area((2.6, -1.2, 2.8), (0, .1, 1.3), .9, 46, (.62, .74, 1)); S.area((1.2, 2.2, 5.2), (0, 0, 1.6), .7, 90, (1, .42, .30)); S.area((0, 1.0, 5.7), (0, 2.6, 2.0), 3.2, 46, (1, .74, .50)); S.fog(.006, (.86, .90, 1), (16, 12, 6), (0, -1, 3))
def studio_m(): studio(5.0, 2.85, 2.45)
_k = dict(exp=.55, bloom=.30)
V["lebar"] = (studio, dict(loc=(.10, -4.3, 1.55), tgt=(.02, 1.0, 2.20), lens=23.5, dof=5.2, f=5.6, m=2.0), _k)
V["medium"] = (studio, dict(loc=(-.25, -3.1, 1.62), tgt=(.06, 1.0, 2.36), lens=21.5, dof=4.2, f=5.6, m=2.0), _k)
V["samping"] = (studio, dict(loc=(1.75, -3.1, 1.45), tgt=(-.16, 1.2, 2.34), lens=21, dof=4.4, f=5.6, m=2.0), _k)
V["dekat"] = (studio, dict(loc=(-.55, -1.9, 1.55), tgt=(.06, .3, 1.68), lens=24, dof=2.4, f=4.0, m=2.0), _k)
V["m_lebar"] = (studio_m, dict(loc=(-.2, -5.0, 1.55), tgt=(.55, 1.0, 1.75), lens=17, dof=5.6, f=5.6, m=2.0), _k)
V["m_medium"] = (studio_m, dict(loc=(.2, -3.3, 1.50), tgt=(.85, 1.0, 1.80), lens=16, dof=4.2, f=5.6, m=2.0), _k)
V["m_samping"] = (studio_m, dict(loc=(-2.2, -3.6, 1.45), tgt=(.65, 1.2, 1.82), lens=17, dof=4.6, f=5.6, m=2.0), _k)
