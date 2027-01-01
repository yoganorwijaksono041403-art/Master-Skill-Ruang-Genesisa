"""RUANG GENESIS — Environment Kit (Blender / Cycles).

Dijalankan dengan Blender sebagai modul Python (`bpy` dari PyPI, build resmi dengan OpenImageDenoise):
    .venv-blender/bin/python .claude/skills/ruang-genesis/scripts/blender/render_env.py --env strategy_room --fmt vertical

Isi kit: reset scene, render setting realistis (Cycles + denoise + AgX), aset CC0 Poly Haven (HDRI, tekstur PBR,
model glTF) dengan cache lokal, material prosedural (emas, kaca, layar emisi, jendela kota), primitif ber-bevel,
lampu, kamera, kabut volumetrik, bloom, dan render berlapis (belakang + depan) + peta kedalaman untuk parallax 2.5D.
"""
from __future__ import annotations

import json
import math
import os
import random
import urllib.request
from pathlib import Path

import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[5]
CACHE = Path(os.environ.get("RG_ASSET_CACHE", REPO / "assets" / "cache" / "polyhaven"))
UA = {"User-Agent": "ruang-genesis-envkit/1.0"}

GOLD = (0.83, 0.62, 0.22)
GOLD_LIGHT = (1.0, 0.80, 0.45)

# ------------------------------------------------------------------ dasar


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.unit_settings.system = "METRIC"
    w = bpy.data.worlds.new("World")
    scn.world = w
    w.use_nodes = True
    return scn


def setup_render(w, h, samples=96, exposure=0.0, look="AgX - Medium High Contrast"):
    scn = bpy.context.scene
    r = scn.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    c = scn.cycles
    c.device = "CPU"
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 8
    c.glossy_bounces = 4
    c.transparent_max_bounces = 8
    c.volume_bounces = 1
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 1.0
    c.sample_clamp_indirect = 8.0
    scn.view_settings.view_transform = "AgX"
    try:
        scn.view_settings.look = look
    except TypeError:
        pass
    scn.view_settings.exposure = exposure
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.film_transparent = False
    bpy.context.view_layer.use_pass_mist = True
    return scn


# ------------------------------------------------------------------ Poly Haven (CC0)


def _get(url, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())
    return dest


def _files(asset):
    p = CACHE / "_meta" / f"{asset}.json"
    if not p.exists():
        _get(f"https://api.polyhaven.com/files/{asset}", p)
    return json.loads(p.read_text())


def ph_hdri(asset, res="2k"):
    f = _files(asset)["hdri"][res]["hdr"]["url"]
    return _get(f, CACHE / "hdri" / Path(f).name)


def ph_texture(asset, res="2k"):
    d = _files(asset)
    out = {}
    for key, name in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough"), ("Displacement", "disp"),
                      ("AO", "ao"), ("Metal", "metal")):
        if key in d and res in d[key]:
            fmt = "jpg" if "jpg" in d[key][res] else ("png" if "png" in d[key][res] else None)
            if fmt:
                u = d[key][res][fmt]["url"]
                out[name] = _get(u, CACHE / "tex" / asset / Path(u).name)
    return out


def ph_model(asset, res="1k"):
    d = _files(asset)["gltf"][res]["gltf"]
    root = CACHE / "models" / asset
    main = _get(d["url"], root / Path(d["url"]).name)
    for rel, info in d.get("include", {}).items():
        _get(info["url"], root / rel)
    return main


def import_model(asset, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, collection=None, res="1k"):
    path = ph_model(asset, res)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    objs = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in objs if o.parent is None or o.parent not in objs]
    for o in roots:
        o.location = Vector(loc)
        o.rotation_euler = rot
        o.scale = (scale, scale, scale)
    if collection:
        for o in objs:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            collection.objects.link(o)
    return roots


def _bbox(roots):
    bpy.context.view_layer.update()
    pts = []
    for r in roots:
        for o in [r] + list(r.children_recursive):
            if o.type == "MESH":
                pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    if not pts:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def import_fit(asset, loc=(0, 0, 0), height=None, size=None, rot=(0, 0, 0), collection=None, res="1k", keep=None):
    """Impor model Poly Haven lalu skalakan ke tinggi (atau dimensi terbesar) nyata dalam meter,
    dan dudukkan alasnya tepat di loc.z (banyak model punya origin tidak di alas).
    keep: substring nama varian yang dipertahankan (mis. "_c_" untuk pohon varian c); varian lain dihapus."""
    roots = import_model(asset, (0, 0, 0), rot, 1.0, collection, res)
    if keep:
        drop = [r for r in roots if keep not in r.name]
        roots = [r for r in roots if keep in r.name]
        for r in drop:
            for o in list(r.children_recursive) + [r]:
                bpy.data.objects.remove(o, do_unlink=True)
        for r in roots:
            r.location = (0, 0, 0)
    lo, hi = _bbox(roots)
    dim = hi - lo
    k = 1.0
    if height:
        k = height / max(1e-4, dim.z)
    elif size:
        k = size / max(1e-4, dim.x, dim.y, dim.z)
    for r in roots:
        r.scale = (k, k, k)
        r.location = Vector(loc) + Vector((0, 0, -lo.z * k))
    return roots


def duplicate_linked(roots, loc, rot=(0, 0, 0), scale=1.0, collection=None):
    out = []
    for r in roots:
        n = r.copy()
        if r.data:
            n.data = r.data
        (collection or r.users_collection[0]).objects.link(n)
        for ch in r.children_recursive:
            c2 = ch.copy()
            (collection or ch.users_collection[0]).objects.link(c2)
            c2.parent = n
        n.location = Vector(loc)
        n.rotation_euler = rot
        n.scale = (scale, scale, scale)
        out.append(n)
    return out


# ------------------------------------------------------------------ world


def world_hdri(asset, strength=1.0, rot_deg=0.0, res="2k", bg_strength=None, tint=(1, 1, 1)):
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(ph_hdri(asset, res)))
    mp = nt.nodes.new("ShaderNodeMapping")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp.inputs["Rotation"].default_value[2] = math.radians(rot_deg)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1
    mix.inputs[2].default_value = (*tint, 1)
    nt.links.new(env.outputs["Color"], mix.inputs[1])
    if bg_strength is None:
        bg = nt.nodes.new("ShaderNodeBackground")
        bg.inputs["Strength"].default_value = strength
        nt.links.new(mix.outputs[0], bg.inputs["Color"])
        nt.links.new(bg.outputs[0], out.inputs["Surface"])
    else:   # pencahayaan dari HDRI, tapi latar kamera dengan kekuatan berbeda
        bg_l = nt.nodes.new("ShaderNodeBackground")
        bg_l.inputs["Strength"].default_value = strength
        bg_c = nt.nodes.new("ShaderNodeBackground")
        bg_c.inputs["Strength"].default_value = bg_strength
        lp = nt.nodes.new("ShaderNodeLightPath")
        ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mix.outputs[0], bg_l.inputs["Color"])
        nt.links.new(mix.outputs[0], bg_c.inputs["Color"])
        nt.links.new(lp.outputs["Is Camera Ray"], ms.inputs[0])
        nt.links.new(bg_l.outputs[0], ms.inputs[1])
        nt.links.new(bg_c.outputs[0], ms.inputs[2])
        nt.links.new(ms.outputs[0], out.inputs["Surface"])
    return w


def world_color(color=(0.01, 0.01, 0.012), strength=1.0):
    nt = bpy.context.scene.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])


def world_sky(sun_elev=4.0, sun_rot=200.0, strength=1.0, altitude=0.0, air=1.0, dust=1.0, ozone=1.0):
    nt = bpy.context.scene.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    sky = nt.nodes.new("ShaderNodeTexSky")
    for k, v in (("sky_type", "NISHITA"),):
        try:
            setattr(sky, k, v)
        except TypeError:
            pass
    for attr, val in (("sun_elevation", math.radians(sun_elev)), ("sun_rotation", math.radians(sun_rot)),
                      ("altitude", altitude), ("air_density", air), ("dust_density", dust), ("ozone_density", ozone)):
        if hasattr(sky, attr):
            setattr(sky, attr, val)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs[0], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])


def fog(density=0.01, color=(0.8, 0.75, 0.7), anisotropy=0.3, size=(80, 80, 30), loc=(0, 10, 10), collection=None):
    """Kabut volumetrik (sinar cahaya / atmosfer) dalam kotak."""
    bpy.ops.mesh.primitive_cube_add(location=loc)
    c = bpy.context.object
    c.name = "fog_volume"
    # sedikit lebih kecil agar sisi kotak tidak berimpit dengan lantai/dinding (artefak tembus pandang)
    c.scale = (size[0] / 2 - 0.05, size[1] / 2 - 0.05, size[2] / 2 - 0.05)
    m = bpy.data.materials.new("fog")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = (*color, 1)
    v.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    c.data.materials.append(m)
    c.visible_shadow = False
    _to(c, collection)
    return c


# ------------------------------------------------------------------ material


def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat_basic(name, color, rough=0.5, metal=0.0, spec=0.5, emission=None, estr=0.0, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def mat_gold(name="gold", rough=0.22):
    return mat_basic(name, (1.0, 0.72, 0.32), rough=rough, metal=1.0)


def mat_glass(name="glass", tint=(0.9, 0.95, 1.0), rough=0.02):
    m = mat_basic(name, tint, rough=rough)
    b = _bsdf(m)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.45
    return m


def mat_emit(name, color, strength=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


def mat_image_emit(name, image_path, strength=3.0, extension="CLIP"):
    """Layar/monitor/peta bercahaya dari gambar (grafik, berita, peta)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(image_path))
    tex.extension = extension
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = strength
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Roughness"].default_value = 0.08
    glossy.inputs["Color"].default_value = (0.045, 0.045, 0.05, 1)    # pantulan kaca layar ~4,5%
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tex.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs[0], add.inputs[0])
    nt.links.new(glossy.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def mat_pbr(name, asset, scale=1.0, res="2k", tint=None, rough_mult=1.0, disp=0.0, bump=0.6):
    """Material PBR dari tekstur Poly Haven (diffuse/normal/roughness[/displacement])."""
    tx = ph_texture(asset, res)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    def img(key, non_color=False):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(tx[key]))
        if non_color:
            n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n
    if "diff" in tx:
        d = img("diff")
        col = d.outputs["Color"]
        if tint:
            mx = nt.nodes.new("ShaderNodeMixRGB")
            mx.blend_type = "MULTIPLY"
            mx.inputs[0].default_value = 1
            mx.inputs[2].default_value = (*tint, 1)
            nt.links.new(col, mx.inputs[1])
            col = mx.outputs[0]
        nt.links.new(col, b.inputs["Base Color"])
    if "rough" in tx:
        r = img("rough", True)
        if rough_mult != 1.0:
            mm = nt.nodes.new("ShaderNodeMath")
            mm.operation = "MULTIPLY"
            mm.inputs[1].default_value = rough_mult
            nt.links.new(r.outputs["Color"], mm.inputs[0])
            nt.links.new(mm.outputs[0], b.inputs["Roughness"])
        else:
            nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    if "nor" in tx:
        n = img("nor", True)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs[0], b.inputs["Normal"])
    if disp and "disp" in tx:
        dp = img("disp", True)
        dn = nt.nodes.new("ShaderNodeDisplacement")
        dn.inputs["Scale"].default_value = disp
        nt.links.new(dp.outputs["Color"], dn.inputs["Height"])
        out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
        nt.links.new(dn.outputs[0], out.inputs["Displacement"])
        try:
            m.displacement_method = "BOTH"
        except AttributeError:
            pass
    return m


def mat_city_windows(name="city", base=(0.02, 0.022, 0.03), lit=(1.0, 0.72, 0.4), lit2=(0.75, 0.85, 1.0),
                     density=0.45, cell=(1.6, 3.2), strength=6.0, seed=0.0):
    """Fasad gedung malam: jendela menyala acak (per-sel), kaca gelap memantul."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = 0.18
    b.inputs["Metallic"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    # koordinat sel: u = (x+y) / cell_w (tampak dari dua sisi), v = z / cell_h
    addxy = nt.nodes.new("ShaderNodeMath"); addxy.operation = "ADD"
    nt.links.new(sep.outputs[0], addxy.inputs[0]); nt.links.new(sep.outputs[1], addxy.inputs[1])
    u = nt.nodes.new("ShaderNodeMath"); u.operation = "DIVIDE"; u.inputs[1].default_value = cell[0]
    nt.links.new(addxy.outputs[0], u.inputs[0])
    v = nt.nodes.new("ShaderNodeMath"); v.operation = "DIVIDE"; v.inputs[1].default_value = cell[1]
    nt.links.new(sep.outputs[2], v.inputs[0])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    fu = nt.nodes.new("ShaderNodeMath"); fu.operation = "FLOOR"; nt.links.new(u.outputs[0], fu.inputs[0])
    fv = nt.nodes.new("ShaderNodeMath"); fv.operation = "FLOOR"; nt.links.new(v.outputs[0], fv.inputs[0])
    nt.links.new(fu.outputs[0], cmb.inputs[0]); nt.links.new(fv.outputs[0], cmb.inputs[1])
    cmb.inputs[2].default_value = seed
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"
    nt.links.new(cmb.outputs[0], wn.inputs["Vector"])
    on = nt.nodes.new("ShaderNodeMath"); on.operation = "LESS_THAN"; on.inputs[1].default_value = density
    nt.links.new(wn.outputs["Value"], on.inputs[0])
    # bingkai jendela: fract(u) dan fract(v) di dalam margin
    def frac_in(src, lo, hi):
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(src.outputs[0], fr.inputs[0])
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "GREATER_THAN"; a.inputs[1].default_value = lo
        nt.links.new(fr.outputs[0], a.inputs[0])
        bb = nt.nodes.new("ShaderNodeMath"); bb.operation = "LESS_THAN"; bb.inputs[1].default_value = hi
        nt.links.new(fr.outputs[0], bb.inputs[0])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        nt.links.new(a.outputs[0], mm.inputs[0]); nt.links.new(bb.outputs[0], mm.inputs[1])
        return mm
    fu_in, fv_in = frac_in(u, 0.15, 0.85), frac_in(v, 0.2, 0.75)
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    nt.links.new(fu_in.outputs[0], m1.inputs[0]); nt.links.new(fv_in.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(on.outputs[0], m2.inputs[1])
    # warna hangat / dingin acak + variasi kecerahan
    wn2 = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn2.noise_dimensions = "3D"
    off = nt.nodes.new("ShaderNodeVectorMath"); off.operation = "ADD"; off.inputs[1].default_value = (17.3, 4.1, 9.7)
    nt.links.new(cmb.outputs[0], off.inputs[0]); nt.links.new(off.outputs[0], wn2.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*lit, 1)
    ramp.color_ramp.elements[1].color = (*lit2, 1)
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[1].position = 0.7
    nt.links.new(wn2.outputs["Value"], ramp.inputs["Fac"])
    br = nt.nodes.new("ShaderNodeMath"); br.operation = "MULTIPLY_ADD"
    br.inputs[1].default_value = strength; br.inputs[2].default_value = strength * 0.3
    nt.links.new(wn.outputs["Value"], br.inputs[0])
    es = nt.nodes.new("ShaderNodeMath"); es.operation = "MULTIPLY"
    nt.links.new(m2.outputs[0], es.inputs[0]); nt.links.new(br.outputs[0], es.inputs[1])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(es.outputs[0], b.inputs["Emission Strength"])
    return m


def mat_noise_rock(name, c1=(0.18, 0.16, 0.14), c2=(0.42, 0.38, 0.33), scale=3.0, rough=0.85, bump=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 12
    n.inputs["Roughness"].default_value = 0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ geometri


def _to(obj, coll):
    if coll is None:
        return obj
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def box(name, loc, size, mat=None, bevel=0.0, coll=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 3
        md.limit_method = "ANGLE"
    if mat:
        o.data.materials.append(mat)
    _uv_cube(o)
    return _to(o, coll)


def _uv_cube(o):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=1.0)
    bpy.ops.object.mode_set(mode="OBJECT")


def boxes_mesh(name, items, mats, coll=None):
    """Banyak balok dalam SATU mesh (cepat): items = [(cx, cy, cz, sx, sy, sz, mat_index), ...]."""
    import bmesh
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for cx, cy, cz, sx, sy, sz, mi in items:
        res = bmesh.ops.create_cube(bm, size=1.0)
        vs = res["verts"]
        for v in vs:
            v.co.x = cx + v.co.x * sx
            v.co.y = cy + v.co.y * sy
            v.co.z = cz + v.co.z * sz
        faces = {f for v in vs for f in v.link_faces}
        for f in faces:
            f.material_index = mi
            n = f.normal
            for lp in f.loops:
                co = lp.vert.co
                if abs(n.z) > 0.5:
                    lp[uv].uv = (co.x, co.y)
                elif abs(n.x) > 0.5:
                    lp[uv].uv = (co.y, co.z)
                else:
                    lp[uv].uv = (co.x, co.z)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def plane(name, loc, size, mat=None, rot=(0, 0, 0), coll=None, uv_scale=None):
    bpy.ops.mesh.primitive_plane_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, 1)
    bpy.ops.object.transform_apply(scale=True)
    if uv_scale:
        for lp in o.data.uv_layers.active.data:
            lp.uv = (lp.uv[0] * uv_scale[0], lp.uv[1] * uv_scale[1])
    if mat:
        o.data.materials.append(mat)
    return _to(o, coll)


def cylinder(name, loc, r, h, mat=None, verts=48, coll=None, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    if mat:
        o.data.materials.append(mat)
    return _to(o, coll)


def sphere(name, loc, r, mat=None, coll=None, seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    if mat:
        o.data.materials.append(mat)
    return _to(o, coll)


def _ubin_medan(o, m, size, ubin=2.4):
    """Tekstur tanah berukuran nyata: dulu satu gambar direntangkan ke seluruh medan (200 m) sehingga buram dan bergaris.
    Bila skala bahan membuat satu ubin > 12 m, UV diulang tiap 2,4 m; noda lebar mematahkan pengulangannya."""
    if not m.use_nodes:
        return
    nt = m.node_tree
    peta = [n for n in nt.nodes if n.type == "MAPPING" and any(k.to_node.type == "TEX_IMAGE" for k in n.outputs[0].links)]
    if not peta or size / max(peta[0].inputs["Scale"].default_value[0], 1e-6) <= 12:
        return
    k = size / ubin / peta[0].inputs["Scale"].default_value[0]
    for lp in o.data.uv_layers.active.data:
        lp.uv = (lp.uv[0] * k, lp.uv[1] * k)
    b = _bsdf(m)
    if not b.inputs["Base Color"].links:
        return
    asal = b.inputs["Base Color"].links[0].from_socket
    tc, mx = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMixRGB")
    mx.blend_type, mx.inputs[0].default_value = "MULTIPLY", 1
    lalu = None
    for skala in (.07, .55):
        n, r = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = skala, 5
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = .32, .68
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .68, 1.16
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs[0], r.inputs["Value"])
        if lalu is None:
            lalu = r.outputs[0]
        else:
            q = nt.nodes.new("ShaderNodeMath")
            q.operation = "MULTIPLY"
            nt.links.new(lalu, q.inputs[0])
            nt.links.new(r.outputs[0], q.inputs[1])
            lalu = q.outputs[0]
    nt.links.new(asal, mx.inputs[1])
    nt.links.new(lalu, mx.inputs[2])
    nt.links.new(mx.outputs[0], b.inputs["Base Color"])


def tepi_samar(m, lebar=.16, skala=1.3):
    """Tepi kiri-kanan bidang (UV x 0..1) melebur tak beraturan ke tanah: jalan setapak bukan karpet."""
    nt, b = m.node_tree, _bsdf(m)
    tc, sp, n = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = skala, 6
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    def mat(op, x, y):
        q = nt.nodes.new("ShaderNodeMath")
        q.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                nt.links.new(v, q.inputs[i])
        return q.outputs[0]
    jarak = mat("SUBTRACT", .5, mat("ABSOLUTE", mat("SUBTRACT", sp.outputs[0], .5), 0))          # 0 di tepi, .5 di tengah
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = .02, .02 + lebar
    nt.links.new(mat("ADD", jarak, mat("MULTIPLY", mat("SUBTRACT", n.outputs[0], .55), .55)), r.inputs["Value"])
    nt.links.new(r.outputs[0], b.inputs["Alpha"])
    return m


def terrain(name, size=200, res=200, height=8.0, noise_scale=0.6, loc=(0, 0, 0), mat=None, coll=None, seed=1,
            flatten_center=0.0, flat_radius=6.0):
    """Medan bergelombang (displacement noise); pusat bisa diratakan untuk tempat berdiri karakter."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res, y_subdivisions=res, size=size, location=loc)
    o = bpy.context.object
    o.name = name
    rnd = random.Random(seed)
    ox, oy = rnd.uniform(0, 100), rnd.uniform(0, 100)
    from mathutils import noise
    for v in o.data.vertices:
        x, y = v.co.x, v.co.y
        h = noise.fractal(Vector(((x + ox) * noise_scale / 10, (y + oy) * noise_scale / 10, 0)), 0.7, 2.0, 6)
        r = math.hypot(x, y)
        k = 1.0
        if flatten_center:
            k = min(1.0, max(0.0, (r - flat_radius) / (flat_radius * 1.5)))
        v.co.z = h * height * k
    bpy.ops.object.shade_smooth()
    if mat:
        _ubin_medan(o, mat, size)
        o.data.materials.append(mat)
    return _to(o, coll)


def ridge(name, y, x_span=(-1200, 1200), base_z=-80, height=120, seed=0, n=400, depth=60, roughness=0.5,
          mat=None, coll=None, peaks=5):
    """Siluet punggung gunung yang HALUS (bukan noise runcing): jumlah puncak gaussian + noise lembut.
    Gaya 'matte painting' — terbaca jelas sebagai gunung di film animasi."""
    import bmesh
    rnd = random.Random(seed)
    reach = min(abs(x_span[0]), abs(x_span[1]))
    cs = [(rnd.uniform(-reach, reach) * 0.9, rnd.uniform(0.45, 1.0) * height, rnd.uniform(0.12, 0.35) * max(y, 200))
          for _ in range(peaks)]
    from mathutils import noise
    def prof(x):
        # puncak runcing dengan lereng cekung (eksponensial pada |dx|), seperti siluet gunung sungguhan
        h = height * 0.12
        for cx, ph, w in cs:
            d = abs(x - cx) / w
            h = max(h, ph * math.exp(-1.5 * d ** 1.15))
        h += sum(ph * 0.1 * math.exp(-abs(x - cx) / (w * 2.5)) for cx, ph, w in cs) * 0.3
        h += noise.noise(Vector((x / 120.0 + seed, seed * 0.37, 0))) * height * 0.12 * roughness
        h += noise.noise(Vector((x / 30.0 + seed, 1.3, 0))) * height * 0.04 * roughness
        h += noise.noise(Vector((x / 9.0 + seed, 2.7, 0))) * height * 0.012 * roughness
        return h
    bm = bmesh.new()
    xs = [x_span[0] + (x_span[1] - x_span[0]) * i / n for i in range(n + 1)]
    rows = [[bm.verts.new((x, y - depth * 2.5, base_z - 5)) for x in xs],
            [bm.verts.new((x, y + noise.noise(Vector((x / 80.0, seed, 2))) * depth * 0.6, base_z + prof(x))) for x in xs],
            [bm.verts.new((x, y + depth, base_z + prof(x) * 0.55)) for x in xs]]
    for a, b in ((0, 1), (1, 2)):
        for i in range(n):
            bm.faces.new((rows[a][i], rows[a][i + 1], rows[b][i + 1], rows[b][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons:
        f.use_smooth = True
    if mat:
        me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def light_area(name, loc, size, energy, color=(1, 0.9, 0.8), rot=(0, 0, 0), shape="RECTANGLE", size_y=None, coll=None,
               spread=180):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    l = bpy.context.object
    l.name = name
    l.data.energy = energy
    l.data.color = color
    l.data.shape = shape
    l.data.size = size
    if size_y:
        l.data.size_y = size_y
    l.data.spread = math.radians(spread)
    return _to(l, coll)


def light_point(name, loc, energy, color=(1, 0.8, 0.55), radius=0.1, coll=None):
    bpy.ops.object.light_add(type="POINT", location=loc)
    l = bpy.context.object
    l.name = name
    l.data.energy = energy
    l.data.color = color
    l.data.shadow_soft_size = radius
    return _to(l, coll)


def light_spot(name, loc, target, energy, color=(1, 0.85, 0.6), angle=40, blend=0.4, radius=0.05, coll=None):
    bpy.ops.object.light_add(type="SPOT", location=loc)
    l = bpy.context.object
    l.name = name
    l.data.energy = energy
    l.data.color = color
    l.data.spot_size = math.radians(angle)
    l.data.spot_blend = blend
    l.data.shadow_soft_size = radius
    look_at(l, target)
    return _to(l, coll)


def light_sun(rot_deg=(50, 0, 30), energy=3.0, color=(1, 0.85, 0.7), angle=1.0):
    bpy.ops.object.light_add(type="SUN")
    l = bpy.context.object
    l.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    l.data.energy = energy
    l.data.color = color
    l.data.angle = math.radians(angle)
    return l


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=35, dof_dist=None, fstop=2.8, sensor=36):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    c.data.lens = lens
    c.data.sensor_width = sensor
    c.data.clip_start = 0.05
    c.data.clip_end = 20000.0
    look_at(c, target)
    if dof_dist:
        c.data.dof.use_dof = True
        c.data.dof.focus_distance = dof_dist
        c.data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = c
    return c


def mist(start=1.0, depth=60.0):
    w = bpy.context.scene.world
    w.mist_settings.start = start
    w.mist_settings.depth = depth
    w.mist_settings.falloff = "QUADRATIC"


# ------------------------------------------------------------------ compositor (bloom + grading)


def compositor(bloom=0.6, bloom_size=0.55, threshold=1.0, **_):
    """Bloom (glare fog-glow) pada sumber cahaya terang. Vignette & grading dilakukan di editor video."""
    scn = bpy.context.scene
    if hasattr(scn, "compositing_node_group"):          # Blender 5.x
        nt = bpy.data.node_groups.new("RG_Comp", "CompositorNodeTree")
        nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        scn.compositing_node_group = nt
        out_in = nt.nodes.new("NodeGroupOutput").inputs[0]
    else:                                                # Blender 4.x
        scn.use_nodes = True
        nt = scn.node_tree
        nt.nodes.clear()
        out_in = nt.nodes.new("CompositorNodeComposite").inputs[0]
    if hasattr(scn.render, "compositor_device"):
        scn.render.compositor_device = "CPU"
    rl = nt.nodes.new("CompositorNodeRLayers")
    cur = rl.outputs["Image"]
    if bloom > 0:
        g = nt.nodes.new("CompositorNodeGlare")
        if "Type" in g.inputs:
            for nm, val in (("Type", "Fog Glow"), ("Quality", "High"), ("Threshold", threshold), ("Strength", bloom),
                            ("Size", bloom_size)):
                try:
                    g.inputs[nm].default_value = val
                except (TypeError, KeyError):
                    pass
        else:
            g.glare_type, g.quality, g.threshold, g.size = "FOG_GLOW", "HIGH", threshold, 7
            g.mix = bloom - 1.0
        nt.links.new(cur, g.inputs[0])
        cur = g.outputs[0]
    nt.links.new(cur, out_in)
    return nt


# ------------------------------------------------------------------ render berlapis + metadata


def project(pt):
    from bpy_extras.object_utils import world_to_camera_view
    scn = bpy.context.scene
    bpy.context.view_layer.update()      # matriks kamera (constraint/look_at) harus ter-evaluasi dulu
    cam = scn.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co = world_to_camera_view(scn, cam, Vector(pt))
    k = scn.render.resolution_percentage / 100.0
    return co.x * scn.render.resolution_x * k, (1 - co.y) * scn.render.resolution_y * k, co.z


def stage_meta(stages, human_h=1.8):
    """Posisi berdiri karakter (koordinat dunia) -> piksel telapak & tinggi piksel tubuh 1.8 m."""
    out = []
    for name, p in stages.items():
        fx, fy, depth = project(p)
        hx, hy, _ = project((p[0], p[1], p[2] + human_h))
        out.append(dict(name=name, world=list(p), foot_px=[round(fx, 1), round(fy, 1)],
                        height_px=round(fy - hy, 1), depth=round(depth, 2)))
    return out


def render_layers(out_dir: Path, fg_collection=None, meta: dict | None = None, front_only=False):
    """Render: plate (tanpa foreground) + lapisan foreground transparan untuk parallax 2.5D."""
    out_dir.mkdir(parents=True, exist_ok=True)
    scn = bpy.context.scene
    for o in scn.objects:              # lampu area tidak boleh tampak sebagai persegi putih di kamera
        if o.type == "LIGHT":
            o.visible_camera = False
            # pantulan persegi dari lampu area besar terlihat palsu di lantai/kaca -> matikan pantulan langsungnya
            if o.data.type == "AREA" and max(o.data.size, getattr(o.data, "size_y", 0)) > 1.5:
                o.visible_glossy = False
    vl = bpy.context.view_layer
    lc_fg = vl.layer_collection.children.get(fg_collection.name) if fg_collection is not None else None
    if lc_fg:
        lc_fg.exclude = True
    scn.render.film_transparent = False
    if not (front_only and (out_dir / "plate.png").exists()):
        scn.render.filepath = str(out_dir / "plate.png")
        bpy.ops.render.render(write_still=True)
    elif not (lc_fg and len(fg_collection.all_objects)) and (out_dir / "front.png").exists():
        (out_dir / "front.png").unlink()          # tak ada foreground -> lapisan depan lama (berkabut) dibuang
    if lc_fg and len(fg_collection.all_objects):
        lc_fg.exclude = False
        for lc in vl.layer_collection.children:
            if lc.name != fg_collection.name:
                lc.holdout = True
        # Lapisan depan HANYA berisi objek foreground. Kabut volumetrik & objek di koleksi akar (bukan anak
        # layer collection) dulu ikut terender semi-transparan di atas karakter -> karakter tampak tembus pandang.
        fg_objs = set(fg_collection.all_objects)
        hidden, held = [], []
        for o in scn.objects:
            if o in fg_objs:
                continue
            if o.name.startswith("fog_volume") or (o.type == "MESH" and o.active_material is not None
                                                     and o.active_material.name.startswith("fog")):
                if not o.hide_render:
                    o.hide_render = True
                    hidden.append(o)
            elif hasattr(o, "is_holdout") and not o.is_holdout:
                o.is_holdout = True
                held.append(o)
        world_vol = None
        if scn.world is not None and scn.world.use_nodes:        # volume dunia juga dimatikan saat render depan
            wo = next((n for n in scn.world.node_tree.nodes if n.type == "OUTPUT_WORLD"), None)
            if wo is not None and wo.inputs["Volume"].is_linked:
                lk = wo.inputs["Volume"].links[0]
                world_vol = (lk.from_socket, wo.inputs["Volume"])
                scn.world.node_tree.links.remove(lk)
        scn.render.film_transparent = True
        scn.render.filepath = str(out_dir / "front.png")
        bpy.ops.render.render(write_still=True)
        for o in hidden:
            o.hide_render = False
        for o in held:
            o.is_holdout = False
        if world_vol:
            scn.world.node_tree.links.new(*world_vol)
        for lc in vl.layer_collection.children:
            lc.holdout = False
        scn.render.film_transparent = False
    if meta is not None:
        (out_dir / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))


# ------------------------------------------------------------------ variasi waktu & cuaca
WAKTU = {   # (pengali langit, warna langit, pengali matahari, warna matahari, tambahan eksposur)
    "pagi": (0.85, (1.0, 0.93, 0.84), 0.85, (1.0, 0.86, 0.70), 0.0),
    "siang": (1.0, (1.0, 1.0, 1.0), 1.0, (1.0, 0.97, 0.92), 0.0),
    "sore": (0.55, (1.0, 0.72, 0.50), 0.65, (1.0, 0.58, 0.32), 0.1),
    "malam": (0.05, (0.42, 0.52, 0.90), 0.05, (0.55, 0.65, 1.0), 0.7),
    "dini_hari": (0.12, (0.58, 0.58, 0.95), 0.10, (0.75, 0.72, 1.0), 0.5),
}
CUACA = {   # (pengali langit, warna, pengali matahari, sudut matahari (lembut), pengali kabut, basah)
    "cerah": (1.0, (1.0, 1.0, 1.0), 1.0, None, 1.0, False),
    "mendung": (0.6, (0.86, 0.89, 0.93), 0.25, 0.6, 1.4, False),
    "hujan": (0.42, (0.76, 0.81, 0.88), 0.10, 0.8, 1.8, True),
    "badai": (0.25, (0.62, 0.66, 0.76), 0.04, 0.9, 2.2, True),
}


def _tint_world(tint, mult):
    w = bpy.context.scene.world
    if w is None or not w.use_nodes:
        return
    nt = w.node_tree
    for bg in [n for n in nt.nodes if n.type == "BACKGROUND"]:
        bg.inputs["Strength"].default_value *= mult
        col = bg.inputs["Color"]
        if col.is_linked:                             # HDRI: sisipkan pengali warna antara tekstur & background
            src = col.links[0].from_socket
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            nt.links.new(src, mix.inputs[6])
            mix.inputs[7].default_value = (*tint, 1.0)
            nt.links.new(mix.outputs[2], col)
        else:
            c = col.default_value
            col.default_value = (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2], 1.0)


def apply_variant(waktu=None, cuaca=None):
    """Ubah suasana lingkungan yang SUDAH dibangun: langit/HDRI, matahari/bulan, eksposur, kabut, permukaan basah.
    Lampu buatan (point/spot/area) tidak dikurangi → malam hari ruangan & jalan tetap diterangi lampunya."""
    scn = bpy.context.scene
    if waktu and waktu in WAKTU:
        wm, wt, sm, sc, ev = WAKTU[waktu]
        _tint_world(wt, wm)
        for o in scn.objects:
            if o.type == "LIGHT" and o.data.type == "SUN":
                o.data.energy *= sm
                o.data.color = sc
        scn.view_settings.exposure += ev
        if waktu in ("malam", "dini_hari"):            # kabut malam gelap & dingin (tidak berpendar jingga)
            for o in scn.objects:
                if o.name.startswith("fog_volume") and o.active_material:
                    for n in o.active_material.node_tree.nodes:
                        if n.type == "PRINCIPLED_VOLUME":
                            n.inputs["Color"].default_value = (0.22, 0.26, 0.36, 1)
                            n.inputs["Density"].default_value *= 0.6
    if cuaca and cuaca in CUACA:
        wm, wt, sm, ang, fm, wet = CUACA[cuaca]
        _tint_world(wt, wm)
        for o in scn.objects:
            if o.type == "LIGHT" and o.data.type == "SUN":
                o.data.energy *= sm
                if ang is not None:
                    o.data.angle = max(o.data.angle, ang)
            if o.name.startswith("fog_volume") and o.active_material:
                for n in o.active_material.node_tree.nodes:
                    if n.type == "PRINCIPLED_VOLUME":
                        n.inputs["Density"].default_value *= fm
                        if cuaca != "cerah":           # kabut hujan/mendung: abu kebiruan, bukan warna hangat asli
                            c = n.inputs["Color"].default_value
                            n.inputs["Color"].default_value = (c[0] * 0.3 + 0.45, c[1] * 0.3 + 0.5, c[2] * 0.3 + 0.58, 1)
        if wet:                                       # lantai/tanah basah: permukaan rendah jadi lebih mengilap
            done = set()
            for o in scn.objects:
                if o.type != "MESH" or not o.data.materials:
                    continue
                zs = [(o.matrix_world @ v.co).z for v in o.data.vertices[:400]] if len(o.data.vertices) else [0]
                if max(zs) - min(zs) > 0.6 or min(zs) > 0.4:
                    continue
                for m in o.data.materials:
                    if not m or m.name in done or not m.use_nodes:
                        continue
                    done.add(m.name)
                    for n in m.node_tree.nodes:
                        if n.type == "BSDF_PRINCIPLED" and not n.inputs["Roughness"].is_linked:
                            n.inputs["Roughness"].default_value *= 0.35
                        elif n.type == "BSDF_PRINCIPLED":
                            try:
                                n.inputs["Coat Weight"].default_value = 0.6
                                n.inputs["Coat Roughness"].default_value = 0.05
                            except KeyError:
                                pass


def variant_suffix(waktu=None, cuaca=None):
    parts = [p for p in (waktu, cuaca) if p]
    return ("@" + "-".join(parts)) if parts else ""
