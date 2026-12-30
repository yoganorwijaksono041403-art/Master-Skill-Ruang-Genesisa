"""Generator mobil 3D realistis RUANG GENESIS (Blender/Cycles), tanpa logo merek.
Bodi = loft penampang sepanjang mobil (profil samping, denah, beltline, atap), subdivision, cat clearcoat; lengkung roda,
kaca gelap, lampu LED, velg palang + ban + cakram + kaliper, spion, interior (jok, dasbor, setir).
Tipe: sedan_sport (Genesis, proporsi referensi M3), mpv (proporsi Innova/Avanza), hatch (proporsi Agya GR).
python mobil3d.py preview <tipe> [--preview]"""
import sys, math
from pathlib import Path
P = Path(__file__).resolve().parent
BL = P.parents[1] / ".claude/skills/ruang-genesis/scripts/blender"
sys.path.insert(0, str(BL))
import bpy, bmesh
import envkit as K
from mathutils import Vector
R = math.radians

def lerp_tab(tab, u):
    for (a, x), (b, y) in zip(tab, tab[1:]):
        if a <= u <= b: k = (u - a) / (b - a); k = k * k * (3 - 2 * k); return x + (y - x) * k
    return tab[-1][1] if u > tab[-1][0] else tab[0][1]

SPECS = {
    # dimensi meter; tabel u (0 = ujung depan, 1 = ujung belakang)
    "sedan_sport": dict(L=4.80, W=1.90, H=1.43, WB=2.86, OHF=.90, RW=.355, paint=(.006, .006, .008), caliper=(.55, .02, .02), rim=(.02, .02, .022),
        top=[(0, .66), (.04, .80), (.10, .88), (.28, .97), (.33, 1.02), (.44, 1.40), (.50, 1.43), (.62, 1.42), (.74, 1.22), (.84, 1.02), (.95, 1.00), (1, .92)],
        belt=[(0, .62), (.05, .78), (.20, .86), (.33, .93), (.70, .98), (.90, .99), (1, .90)],
        bot=[(0, .20), (.05, .14), (.95, .16), (1, .30)],
        hw=[(0, .70), (.03, .86), (.10, .96), (.50, 1.0), (.88, .99), (.97, .92), (1, .82)],
        tw=[(.30, .78), (.44, .70), (.62, .70), (.80, .80)], glass=(.335, .80), pillars=[.47, .62]),
    "mpv": dict(L=4.735, W=1.83, H=1.795, WB=2.75, OHF=.92, RW=.34, paint=(.008, .008, .009), caliper=(.08, .08, .085), rim=(.55, .56, .58),
        top=[(0, .70), (.04, .86), (.12, .98), (.20, 1.06), (.32, 1.68), (.40, 1.78), (.90, 1.77), (.97, 1.70), (1, 1.40)],
        belt=[(0, .66), (.05, .82), (.20, 1.00), (.30, 1.07), (.95, 1.12), (1, 1.05)],
        bot=[(0, .26), (.05, .20), (.96, .22), (1, .40)],
        hw=[(0, .74), (.03, .88), (.10, .97), (.50, 1.0), (.95, .98), (1, .90)],
        tw=[(.22, .84), (.36, .80), (.95, .82), (1, .78)], glass=(.215, .985), pillars=[.42, .64, .84]),
    "hatch": dict(L=3.76, W=1.665, H=1.505, WB=2.525, OHF=.70, RW=.31, paint=(.007, .007, .008), caliper=(.5, .03, .03), rim=(.03, .03, .035),
        top=[(0, .66), (.05, .82), (.14, .92), (.27, 1.00), (.42, 1.46), (.50, 1.505), (.82, 1.48), (.92, 1.36), (.97, 1.10), (1, .96)],
        belt=[(0, .62), (.06, .80), (.25, .92), (.90, 1.00), (1, .95)],
        bot=[(0, .24), (.06, .17), (.95, .19), (1, .34)],
        hw=[(0, .72), (.04, .88), (.12, .97), (.50, 1.0), (.94, .97), (1, .88)],
        tw=[(.26, .82), (.40, .74), (.90, .76), (1, .80)], glass=(.27, .955), pillars=[.55, .80]),
}

def body_mesh(S, name="body"):
    L, W = S["L"], S["W"]; N, M = 64, 22
    wpos = [S["OHF"] / L, (S["OHF"] + S["WB"]) / L]; ra = S["RW"] + .06
    verts, faces, mats = [], [], []
    def section(u):
        y = L * (.5 - u); hw = W / 2 * lerp_tab(S["hw"], u); zt = lerp_tab(S["top"], u); zb0 = lerp_tab(S["bot"], u); zs = min(lerp_tab(S["belt"], u), zt - .015)
        zb = zb0
        for wu in wpos:                                   # lengkung roda: tepi bawah bodi mengikuti busur di atas roda
            dx = (u - wu) * L
            if abs(dx) < ra: zb = max(zb, S["RW"] + math.sqrt(ra * ra - dx * dx) * .98)
        tw = hw * lerp_tab(S["tw"], u) if zt > zs + .12 else hw * .93
        pts = []
        # setengah penampang: bawah tengah -> sisi -> bahu -> greenhouse -> atap tengah (kanan, x > 0)
        prof = [(0, zb0), (hw * .72, zb0 + .005), (hw * .94, zb + .02), (hw, zb + .09), (hw * 1.0, (zb + zs) / 2), (hw * .995, zs - .06), (hw * .975, zs),
                (hw * .94, zs + .015), (tw * 1.0, zs + .03 + (zt - zs) * .12), (tw * .93, zs + (zt - zs) * .55), (tw * .82, zt - .035), (tw * .55, zt - .006), (0, zt)]
        if zb > zb0 + .05:                               # di lengkung roda: sisi bawah naik, bagian dalam tetap rendah (rongga roda)
            prof[1] = (hw * .60, zb0 + .005); prof[2] = (hw * .62, zb - .02); prof[3] = (hw * .99, zb)
        return y, prof
    for i in range(N + 1):
        u = i / N; y, prof = section(u)
        full = [(-x, z) for x, z in reversed(prof[1:])] + [(x, z) for x, z in prof]          # kiri -> kanan, menutup lingkaran
        for x, z in full: verts.append((x, y, z))
    ring = len(full)
    for i in range(N):
        for j in range(ring - 1):
            a = i * ring + j; b = a + 1; c = b + ring; d = a + ring; faces.append((a, b, c, d))
            # material: kaca di area greenhouse (di atas belt, di dalam rentang kaca, bukan pilar)
            u = (i + .5) / N; x, y, z = verts[a]
            zs = lerp_tab(S["belt"], u); zt = lerp_tab(S["top"], u); g0, g1 = S["glass"]
            side = abs(x) > .25 * W / 2
            glass = zt > zs + .12 and z > zs + .045 and g0 < u < g1 and (z < zt - .05 or not side) and not any(abs(u - p) < .012 for p in S["pillars"])
            if glass and not side and (g0 + .09 < u < g1 - .10): glass = False              # atap tetap cat
            mats.append(1 if glass else 0)
    # tutup ujung depan & belakang
    for i in (0, N):
        ids = [i * ring + j for j in range(ring)]; faces.append(tuple(ids if i == N else reversed(ids))); mats.append(0)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for p in ob.data.polygons: p.use_smooth = True
    return ob, mats

def paint_mat(rgb):
    m = bpy.data.materials.new("cat"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Metallic"].default_value = .55; b.inputs["Roughness"].default_value = .22
    for k in ("Coat Weight", "Clearcoat"):
        if k in b.inputs: b.inputs[k].default_value = 1.0
    for k in ("Coat Roughness", "Clearcoat Roughness"):
        if k in b.inputs: b.inputs[k].default_value = .03
    return m
def glass_mat():
    m = bpy.data.materials.new("kaca"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.01, .012, .014, 1); b.inputs["Roughness"].default_value = .02; b.inputs["Metallic"].default_value = .2
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = 1
    return m

def wheel(S, pos, side, parent, spin_name):
    rw = S["RW"]; tire = K.mat_basic("ban", (.018, .018, .019), .78); rimm = K.mat_basic("velg", S["rim"], .28, 1.0); disc = K.mat_basic("cakram", (.35, .35, .37), .35, 1.0)
    hub = bpy.data.objects.new(spin_name, None); bpy.context.scene.collection.objects.link(hub); hub.location = pos; hub.parent = parent
    o = K.cylinder("ban", (0, 0, 0), rw, .245, tire, 64, rot=(0, R(90), 0), bevel=.06); o.parent = hub
    o = K.cylinder("velg_dalam", (side * .02, 0, 0), rw * .70, .22, K.mat_basic("vd", (.02, .02, .022), .5, .6), 48, rot=(0, R(90), 0)); o.parent = hub
    o = K.cylinder("bibir", (side * .118, 0, 0), rw * .72, .012, rimm, 64, rot=(0, R(90), 0)); o.parent = hub
    for k in range(10):                                   # 5 palang ganda
        a = R(k * 36 + (6 if k % 2 else -6)); r0, r1 = .045, rw * .70
        mid = Vector((side * .122, math.cos(a) * (r0 + r1) / 2, math.sin(a) * (r0 + r1) / 2))
        o = K.box("palang", (0, 0, 0), (.022, r1 - r0, .026), rimm, bevel=.006); o.parent = hub; o.location = mid; o.rotation_euler = (a - R(90), 0, 0)
    o = K.cylinder("tutup", (side * .126, 0, 0), .045, .02, rimm, 32, rot=(0, R(90), 0)); o.parent = hub
    o = K.cylinder("cakram", (side * .07, 0, 0), rw * .62, .03, disc, 48, rot=(0, R(90), 0)); o.parent = hub
    cal = K.box("kaliper", (pos[0] + side * .085, pos[1] - .02, pos[2] + rw * .38), (.05, .14, .09), K.mat_basic("kal", S["caliper"], .35), bevel=.015); cal.parent = parent
    return hub

def lights(S, car):
    L, W = S["L"], S["W"]; hl = K.mat_emit("led", (.82, .9, 1.0), 18); tl = K.mat_emit("rem", (1, .04, .02), 7); dark = K.mat_basic("hitam", (.01, .01, .012), .2, .3, coat=1)
    zf = lerp_tab(S["belt"], .05) - .06; zr = lerp_tab(S["belt"], .985) - .05
    for s in (-1, 1):
        o = K.box("lampu_dpn", (s * W / 2 * .64, L / 2 - .045, zf), (W * .24, .05, .06), dark, bevel=.02); o.parent = car
        o = K.box("led_dpn", (s * W / 2 * .64, L / 2 - .02, zf + .018), (W * .22, .01, .012), hl); o.parent = car; o.rotation_euler = (0, s * R(-6), 0)
        o = K.box("lampu_blk", (s * W / 2 * .70, -L / 2 + .03, zr), (W * .25, .04, .07), K.mat_basic("merah", (.25, .01, .01), .1, .2, coat=1), bevel=.02); o.parent = car
        o = K.box("led_blk", (s * W / 2 * .70, -L / 2 + .012, zr), (W * .23, .01, .016), tl); o.parent = car
        o = K.box("spion", (s * (W / 2 + .07), L / 2 - S["OHF"] - .55, lerp_tab(S["belt"], .34) + .1), (.16, .09, .09), paint_mat(S["paint"]), bevel=.035); o.parent = car
    o = K.box("gril", (0, L / 2 - .03, lerp_tab(S["bot"], 0) + .2), (W * .42, .04, .2), K.mat_basic("gril", (.012, .012, .014), .35, .4), bevel=.03); o.parent = car
    o = K.box("plat_d", (0, L / 2 + .002, lerp_tab(S["bot"], 0) + .14), (.52, .01, .11), K.mat_basic("plat", (.03, .03, .035), .5)); o.parent = car
    o = K.box("plat_b", (0, -L / 2 + .002, zr - .22), (.52, .01, .11), K.mat_basic("plat", (.03, .03, .035), .5)); o.parent = car

def interior(S, car):
    L, W = S["L"], S["W"]; ys = L / 2 - S["OHF"] - 1.05; zb = lerp_tab(S["belt"], .5); seat = K.mat_basic("jok", (.03, .03, .032), .55)
    for s in (-1, 1):
        o = K.box("jok", (s * .38, ys, zb - .38), (.5, .5, .14), seat, bevel=.05); o.parent = car
        o = K.box("sandaran", (s * .38, ys - .26, zb - .05), (.48, .12, .62), seat, bevel=.06); o.parent = car; o.rotation_euler = (R(-12), 0, 0)
    o = K.box("dasbor", (0, ys + .72, zb - .02), (W * .86, .32, .16), K.mat_basic("dsb", (.02, .02, .022), .5), bevel=.05); o.parent = car
    o = K.cylinder("setir", (.38, ys + .52, zb + .02), .18, .03, K.mat_basic("str", (.02, .02, .02), .4), 32, rot=(R(62), 0, 0)); o.parent = car
    o = K.box("layar", (0, ys + .66, zb + .1), (.3, .02, .14), K.mat_emit("lyr", (.25, .45, 1.0), 1.5)); o.parent = car; o.rotation_euler = (R(-20), 0, 0)

def mobil(tipe, loc=(0, 0, 0), rz=0.0, door_open=0.0):
    S = SPECS[tipe]; root = bpy.data.objects.new("MOBIL_" + tipe, None); bpy.context.scene.collection.objects.link(root)
    body, mats = body_mesh(S); body.parent = root
    body.data.materials.append(paint_mat(S["paint"])); body.data.materials.append(glass_mat())
    for p, m in zip(body.data.polygons, mats): p.material_index = m
    sd = body.modifiers.new("halus", "SUBSURF"); sd.levels = 2; sd.render_levels = 2
    lights(S, root); interior(S, root)
    L = S["L"]; yf = L / 2 - S["OHF"]; yr = yf - S["WB"]; hubs = []
    for s in (-1, 1):
        for y, n in ((yf, "F"), (yr, "B")):
            hubs.append(wheel(S, (s * (S["W"] / 2 - .14), y, S["RW"]), s, root, f"roda_{n}{'L' if s < 0 else 'R'}"))
    root.location = loc; root.rotation_euler = (0, 0, rz); root["hubs"] = [h.name for h in hubs]; root["RW"] = S["RW"]
    return root

def jalan_roda(root, f0, f1, y0, y1):
    """roda berputar sesuai jarak tempuh (sudut = jarak / jari-jari)"""
    rw = root["RW"]
    for n in root["hubs"]:
        h = bpy.data.objects[n]
        for f, y in ((f0, y0), (f1, y1)): h.rotation_euler = (-(y - y0) / rw, 0, 0); h.keyframe_insert("rotation_euler", frame=f)

def studio():
    K.world_hdri("qwantani_night_puresky", strength=.6, bg_strength=.25)
    K.plane("lantai", (0, 0, 0), (40, 40), K.mat_basic("aspal", (.02, .02, .022), .08, 0, coat=1))
    for x, e, c in ((-4, 900, (.75, .85, 1)), (4, 600, (1, .85, .7))):
        K.light_area("soft", (x, 3, 4), 3, e, c, rot=(R(-40), 0, R(-60 if x < 0 else 60)))
    K.light_area("rim", (0, -5, 3), 4, 500, (.6, .75, 1), rot=(R(55), 0, 0))
    for i in range(14):                                   # siluet gedung jauh dengan jendela menyala
        x = -14 + i * 2.2; h = 4 + (i * 7 % 5) * 1.6
        K.box("gdg", (x, 16, h / 2), (1.8, 1.8, h), K.mat_emit("gdgw", (.9, .75, .5), .25 + .15 * (i % 3)))

if __name__ == "__main__":
    a = sys.argv; tipe = a[a.index("preview") + 1] if "preview" in a else "sedan_sport"; prev = "--preview" in a
    K.reset(); K.setup_render(720 if not prev else 480, 1280 if not prev else 854, samples=24 if not prev else 12)
    studio(); mobil(tipe, (0, 0, 0), R(0))
    out = P / "build/mobil3d"; out.mkdir(parents=True, exist_ok=True)
    for name, loc, tgt, lens in (("tiga_perempat", (4.4, 5.6, 1.35), (0, .3, .65), 42), ("samping", (7.5, 0, 1.0), (0, 0, .7), 45), ("belakang", (-3.6, -6.0, 1.5), (0, 0, .7), 45)):
        K.camera(loc, tgt, lens=lens, dof_dist=(Vector(loc) - Vector(tgt)).length, fstop=8)
        bpy.context.scene.view_settings.exposure = 0.0; K.compositor(bloom=.4)
        bpy.context.scene.render.filepath = str(out / f"{tipe}_{name}.png"); bpy.ops.render.render(write_still=True); print("[mobil3d]", tipe, name, flush=True)
