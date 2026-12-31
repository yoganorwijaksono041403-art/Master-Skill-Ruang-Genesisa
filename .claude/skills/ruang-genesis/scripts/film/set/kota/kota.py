"""PUSTAKA LOKASI `kota:` - 120-an sudut kamera siap pakai dari BLACKOUT dan The Fake Rich (kantor bank, ATM, bursa, studio TV, RS, bandara, pelabuhan, pabrik, minimarket,
kafe bata, restoran, kamar, ...). Dipanggil plat.py:   bank: {set: "kota:bk_lebar"}   |   kamera/ev boleh ditimpa: {set: "kota:k_wide", kamera: {loc: [..], tgt: [..], lens: 30, f: 2.8}}
Latar foto 360 derajat (HDRI) + properti 3D berskala nyata + penangkap bayangan. Layar (ponsel, ATM, TV) keluar di cam.json `layar`."""
import os; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv2, numpy as np
import view_bo, view_fr
FR = {n: dict(set="fr", s=v[0], o=v[1], cam=v[2], to=v[3], l=v[4], f=v[5], fk=v[6], ev=.25) for n, v in view_fr.VIEW.items()}
VIEW = {**FR, **view_bo.VIEW}


def _fr(st, o):
    import bpy, set_kafe as K, set_lain as L, mobil, dasar
    o = dict(o); ph = o.pop("ponsel", None); pt = o.pop("pintu", None); fs = o.pop("fasad", 0)
    if st == "kafe":
        K.buat(**o)
        if fs: K.fasad()
        if pt: bpy.data.objects["engsel"].rotation_euler = (0, 0, math.radians(pt))
    elif st == "uang": L.sisipan("uang")
    elif st in ("kamar", "kamarn"): L.kamar(st == "kamarn")
    elif st == "resto": L.resto()
    elif st == "jalanfoto":
        L.jalan(40); r = mobil.buat("m3", 2.5); r.location = (-.2, .2, 0); r.rotation_euler = (0, 0, math.radians(52)); dasar.lampu((-3, -5, 4), (0, -2, .8), 420, 1.5, (1, .85, .7)); dasar.lampu((4, -3, 3.5), (0, -1, .8), 300, 1, (.6, .75, 1))
    return L.ponsel(*ph) if ph else None


def _dalam(d, S):
    import bpy
    S.view_layers[0].use_pass_z = True; S.use_nodes = True; N = S.node_tree.nodes; N.clear(); rl = N.new("CompositorNodeRLayers"); fo = N.new("CompositorNodeOutputFile"); fo.base_path = str(d); fo.format.file_format = "OPEN_EXR"; fo.format.color_depth = "32"; fo.file_slots[0].path = "z"; S.node_tree.links.new(rl.outputs["Depth"], fo.inputs[0])
    S.cycles.samples = 1; S.cycles.use_denoising = False; S.cycles.max_bounces = 0; S.cycles.transparent_max_bounces = 12; S.render.filepath = str(d / "_t.png"); bpy.ops.render.render(write_still=True)
    f = next(d.glob("z*.exr")); z = cv2.imread(str(f), -1); f.unlink(); (d / "_t.png").unlink(); return (z[..., 0] if z.ndim == 3 else z).astype(np.float32)


def render(nama, sudut, o, prev=False, kamera=None, ev=None):
    import bpy, unduh
    from mathutils import Vector as V
    if sudut not in VIEW: raise SystemExit(f"lokasi 'kota:{sudut}' tidak ada; daftar: python plat.py --daftar")
    v = dict(VIEW[sudut]); km = kamera or {}; v["cam"] = km.get("loc", v["cam"]); v["to"] = km.get("tgt", v["to"]); v["l"] = km.get("lens", v["l"]); v["f"] = km.get("f", v["f"]); v["fk"] = km.get("fokus", v["fk"] if not km.get("tgt") else km["tgt"]); v["ev"] = v["ev"] + (ev or 0)
    w, spp = (396, 12) if prev else (1188, 32); h = w * 16 // 9; o = Path(o); o.mkdir(parents=True, exist_ok=True); TX = unduh.layar()
    if v["set"] == "foto":
        if not os.path.exists(TX + "jkt.jpg"): import tekstur; tekstur.jakarta()
        a = cv2.imread(TX + "jkt.jpg"); H_, W_ = a.shape[:2]; cw = H_ * 9 // 16; x0 = int(W_ * .52 - cw / 2); cv2.imwrite(str(o / "plate.png"), cv2.resize(a[:, x0:x0 + cw], (w, h), interpolation=cv2.INTER_CUBIC)); y = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
        np.save(o / "depth.npy", np.where(y < .30, 900, np.interp(y, [.30, .45, .7, 1], [700, 260, 110, 60])).astype(np.float32)); json.dump(dict(f=v["l"] / 36 * h, cx=w / 2, cy=h / 2, w=w, h=h, wref=w, M=[[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], layar=None, fokus=100), open(o / "cam.json", "w")); return
    bpy.ops.wm.read_factory_settings(use_empty=True); import set_bo as SB, dasar, geo; geo._sp.clear(); dasar._c.clear(); SB.LY.clear(); S = bpy.context.scene; pts = None; hd = v["set"] == "hdr"; g = None
    if hd:
        wd = bpy.data.worlds.new("w"); S.world = wd; wd.use_nodes = True; t = wd.node_tree; e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(unduh.hdri(v["h"])); m = t.nodes.new("ShaderNodeMapping"); c = t.nodes.new("ShaderNodeTexCoord")
        m.inputs["Rotation"].default_value[2] = math.radians((.5 - v["u"]) * 360 - 90); t.links.new(c.outputs["Generated"], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], t.nodes["Background"].inputs[0]); t.nodes["Background"].inputs[1].default_value = v["st"]
        P = v["p"]; i = 0
        while i < len(P):
            kw = P[i + 1] if i + 1 < len(P) and isinstance(P[i + 1], dict) else {}; SB.PROP[P[i]](**kw); i += 2 if kw else 1
        J = v["jauh"]; g = dasar.kotak("tanah", (-J * 1.5, -9, -.012), (J * 1.5, J, -.002), dasar.pbr("tnh", v["lantai"], .35, darken=.9) if v.get("lantai") else geo.mat("tnh", "#8a8a88", .7), 0); g.is_shadow_catcher = not v.get("lantai")
    elif v["set"] == "fr": pts = _fr(v["s"], v["o"])
    else: kw = {k: v[k] for k in ("padam", "kosong", "k", "hp", "tv") if k in v}; kw.update({"ly": v["ly"]} if v.get("lyset") else {}); getattr(SB, v["set"])(**kw)
    cam = dasar.kamera(v["cam"], v["to"], v["l"], w, h, v["f"], v["fk"]); dasar.setel(spp); S.view_settings.exposure = v["ev"]; S.use_nodes = False; S.render.image_settings.file_format = "PNG"
    if hd:
        S.render.film_transparent = True; S.render.image_settings.color_mode = "RGBA"; S.render.filepath = str(o / "_a.png"); bpy.ops.render.render(write_still=True); S.render.film_transparent = False; S.render.image_settings.color_mode = "RGB"
        ob = [q for q in bpy.data.objects if q.type != "CAMERA"]; st = {q: q.hide_render for q in ob}
        for q in ob: q.hide_render = True
        cam.data.dof.use_dof = False; S.cycles.samples = 4; S.cycles.use_denoising = False; S.render.filepath = str(o / "_b.png"); bpy.ops.render.render(write_still=True)
        for q in ob: q.hide_render = st[q]
        a = cv2.imread(str(o / "_a.png"), -1).astype(np.float32) / 255; b = cv2.imread(str(o / "_b.png")).astype(np.float32) / 255; fd = max(.3, (V(v["fk"]) - V(v["cam"])).length); fl = v["l"] / 1000; cd = fl * fl / (v["f"] * (fd - fl)) * (1 - fd / max(v["jauh"], fd + 1)) / .036 * h
        if cd > 1: b = cv2.GaussianBlur(b, (0, 0), cd * .30)
        cv2.imwrite(str(o / "plate.png"), np.clip((a[..., :3] * a[..., 3:] + b * (1 - a[..., 3:])) * 255 + .5, 0, 255).astype(np.uint8)); (o / "_a.png").unlink(); (o / "_b.png").unlink(); g.is_shadow_catcher = False
    else: S.render.image_settings.color_mode = "RGB"; S.render.filepath = str(o / "plate.png"); bpy.ops.render.render(write_still=True)
    cam.data.dof.use_dof = False; z = np.clip(_dalam(o, S), .05, max(v["jauh"], 1) if hd else 400); np.save(o / "depth.npy", z); k = v.get("ly"); pts = pts or (SB.LY.get(k) or next(iter(SB.LY.values()), None))
    json.dump(dict(f=v["l"] / 36 * h, cx=w / 2, cy=h / 2, w=w, h=h, wref=w, M=[list(r) for r in cam.matrix_world.inverted()], layar=pts, fokus=(cam.location - V(v["fk"])).length), open(o / "cam.json", "w"))
