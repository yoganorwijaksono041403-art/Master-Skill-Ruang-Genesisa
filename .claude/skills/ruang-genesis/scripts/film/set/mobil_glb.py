"""Sistem kendaraan RUANG GENESIS berbasis model glTF berlisensi (Blender/Cycles).

Model: "Car Concept" — Khronos glTF Sample Assets, CC-BY-4.0, Eric Chadwick / Darmstadt Graphics Group GmbH (2024),
dari model domain publik "Unity Fan". Atribusi wajib dicantumkan di deskripsi/kredit video.

Yang dikerjakan modul ini:
  * hierarki ulang: MOBIL (lintasan) -> SUSPENSI (anggukan/oleng bodi) -> bodi; roda & kaliper di bawah MOBIL
    (roda tidak ikut terangkat saat bodi menukik; kaliper tidak ikut berputar),
  * material: cat hitam metalik ber-clearcoat, interior kulit hitam + aksen, kaca gelap, lampu menyala,
  * logo/merek pihak ketiga (Khronos pada plat & setir) dihapus,
  * animasi: posisi = profil percepatan/pengereman halus, roda berputar = jarak / jari-jari,
    suspensi = pegas teredam yang digerakkan percepatan (menukik saat mengerem, jongkok saat menekan gas),
    setir berputar mengikuti belokan, pintu pengemudi bisa dibuka (engsel).
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

GLB = Path(__file__).resolve().parents[6] / "assets/cache/mobil/CarConcept.glb"      # unduh lewat unduh_aset.py; CC-BY-4.0, kredit wajib
R_WHEEL = 0.385          # jari-jari ban (m), diukur dari model (diameter 0,77)
WHEELS = ("WheelFrontL", "WheelFrontR", "WheelRearL", "WheelRearR")


def _bsdf(m):
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _set(b, key, val):
    for k in ([key] if isinstance(key, str) else key):
        if k in b.inputs:
            inp = b.inputs[k]
            for l in list(inp.links):
                inp.id_data.links.remove(l)
            inp.default_value = val
            return


def _paint(m, rgb, metal=0.55, rough=0.24, coat=1.0, coat_rough=0.025):
    b = _bsdf(m)
    if not b:
        return
    _set(b, "Base Color", (*rgb, 1)); _set(b, "Metallic", metal); _set(b, "Roughness", rough)
    _set(b, ("Coat Weight", "Clearcoat"), coat); _set(b, ("Coat Roughness", "Clearcoat Roughness"), coat_rough)


def load(name="MOBIL", paint=(0.006, 0.006, 0.008), accent=(0.02, 0.02, 0.024), interior=(0.025, 0.024, 0.026),
         stitch=(0.55, 0.05, 0.05), coll=None):
    """Impor mobil, susun ulang hierarki, terapkan gaya. -> dict(root, susp, wheels, steer, doorL, doorR)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(GLB))
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    root = bpy.data.objects.new(name, None); (coll or bpy.context.scene.collection).objects.link(root)
    susp = bpy.data.objects.new(name + "_suspensi", None); (coll or bpy.context.scene.collection).objects.link(susp)
    susp.parent = root
    for o in roots:
        mw = o.matrix_world.copy(); o.parent = susp; o.matrix_world = mw
    if coll:
        for o in new:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            coll.objects.link(o)
    bpy.context.view_layer.update()
    # roda & kaliper keluar dari bodi -> langsung di bawah MOBIL
    wheels = {}
    for w in WHEELS:
        o = bpy.data.objects.get(w)
        if not o:
            continue
        mw = o.matrix_world.copy()
        ax = mw.col[0].xyz.normalized(); yaw = -math.atan2(ax.y, ax.x)     # roda depan model tersimpan berbelok -> luruskan
        if abs(yaw) > 1e-3 and abs(abs(yaw) - math.pi) > 1e-3:
            t_ = mw.translation.copy(); mw = Matrix.Translation(t_) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Translation(-t_) @ mw
        o.parent = root; o.matrix_world = mw; o.rotation_mode = "XYZ"; wheels[w] = o
        for ch in list(o.children):
            if "BrakePad" in ch.name:
                mw2 = ch.matrix_world.copy(); ch.parent = root; ch.matrix_world = mw2
    # pusat suspensi di tengah jarak sumbu roda, setinggi poros
    bpy.context.view_layer.update()
    if wheels:
        c = sum((o.matrix_world.translation for o in wheels.values()), Vector()) / len(wheels)
        for o in susp.children:
            mw = o.matrix_world.copy(); o.matrix_world = mw
        off = c - susp.matrix_world.translation
        susp.location = off
        for o in susp.children:
            o.matrix_parent_inverse = Matrix.Translation(-off) @ o.matrix_parent_inverse
    # gaya
    for m in bpy.data.materials:
        n = m.name
        if not m.use_nodes:
            continue
        if n.startswith("Paint 1"):
            _paint(m, paint)
        elif n.startswith("Paint 2"):
            _paint(m, accent, metal=0.2, rough=0.12)
        elif n.startswith("Interior 3"):
            _paint(m, interior, metal=0.0, rough=0.55, coat=0.0)
        elif n in ("Interior 1", "Interior 2"):
            _paint(m, (0.035, 0.035, 0.038), metal=0.0, rough=0.6, coat=0.0)
        elif n == "Glass":
            b = _bsdf(m); _set(b, "Base Color", (0.012, 0.014, 0.016, 1)); _set(b, "Roughness", 0.0)
            _set(b, ("Transmission Weight", "Transmission"), 0.55); _set(b, ("Coat Weight", "Clearcoat"), 1.0)
        elif n == "Rim1":
            _paint(m, (0.03, 0.03, 0.032), metal=0.9, rough=0.3, coat=0.6)
        elif n == "Rim2":
            _paint(m, (0.55, 0.56, 0.58), metal=1.0, rough=0.2, coat=0.0)
        elif n == "Brake":
            _paint(m, stitch, metal=0.1, rough=0.35, coat=0.6)        # kaliper merah
        elif n == "License":
            b = _bsdf(m); _set(b, "Base Color", (0.03, 0.03, 0.035, 1)); _set(b, "Roughness", 0.45)
            _set(b, ("Emission Strength",), 0.0)
        elif n == "Headlight":
            b = _bsdf(m); _set(b, ("Emission Color", "Emission"), (0.85, 0.92, 1.0, 1)); _set(b, "Emission Strength", 6.0)
        elif n == "Brakelight":
            b = _bsdf(m); _set(b, ("Emission Color", "Emission"), (1.0, 0.03, 0.02, 1)); _set(b, "Emission Strength", 3.0)
    for o in new:                                   # emblem pihak ketiga di setir disembunyikan
        if "Emblem" in o.name:
            o.hide_render = o.hide_viewport = True
    steer = bpy.data.objects.get("InteriorSteeringCylinder") or bpy.data.objects.get("InteriorSteeringBase")
    return dict(root=root, susp=susp, wheels=wheels, steer=steer,
                doorL=bpy.data.objects.get("BodyDoorLColor1"), doorR=bpy.data.objects.get("BodyDoorRColor1"), objs=new)


# ------------------------------------------------------------------ gerak
def profile_stop(t, T, dist):
    """posisi 0..dist dalam T detik: masuk sudah melaju v0 = 2*dist/T, lalu mengerem dengan perlambatan yang naik
    dan turun halus (v = v0 (1 - 3u^2 + 2u^3)); puncak perlambatan 1,5 v0/T di tengah, berhenti tanpa sentakan."""
    u = min(max(t / T, 0.0), 1.0)
    return dist * (2 * u - 2 * u ** 3 + u ** 4)          # integral dari v; s(1) = dist


def animate_drive(car, keys, fps=30, frame0=1, heading=0.0, spring=(6.5, 0.45), pitch_gain=0.010, squat=0.004):
    """keys: list (t, x, y) lintasan di dunia (heading tetap) — atau fungsi pos(t)->(x,y).
    Roda: sudut = jarak/jari-jari. Suspensi: pegas teredam (omega, zeta) digerakkan percepatan memanjang."""
    root, susp = car["root"], car["susp"]
    pos = keys if callable(keys) else None
    if pos is None:
        ts = [k[0] for k in keys]
        def pos(t):
            import numpy as np
            return float(np.interp(t, ts, [k[1] for k in keys])), float(np.interp(t, ts, [k[2] for k in keys]))
    tmax = keys[-1][0] if not callable(keys) else car.get("T", 5.0)
    n = int(tmax * fps) + 1; dt = 1 / fps
    xs = [pos(i * dt) for i in range(n + 2)]
    dist = 0.0; ang = 0.0; th = 0.0; thd = 0.0; w, z = spring
    fwd = Vector((math.cos(heading), math.sin(heading)))   # arah gerak di dunia; model menghadap -Y -> putar heading+90 derajat
    for i in range(n):
        f = frame0 + i
        x, y = xs[i]
        if i:
            d = (Vector(xs[i]) - Vector(xs[i - 1])).dot(fwd); dist += d
        v1 = (Vector(xs[i + 1]) - Vector(xs[i])).dot(fwd) / dt
        v0 = (Vector(xs[i]) - Vector(xs[i - 1])).dot(fwd) / dt if i else v1      # masuk bingkai sudah melaju
        acc = (v1 - v0) / dt
        target = -acc * pitch_gain                   # mengerem (acc<0) -> hidung turun (pitch positif = hidung turun)
        thdd = w * w * (target - th) - 2 * z * w * thd; thd += thdd * dt; th += thd * dt
        root.location = (x, y, 0); root.rotation_euler = (0, 0, heading + math.pi / 2); root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        susp.rotation_euler = (th, 0, 0); susp.location.z = susp.location.z if i else susp.location.z
        susp.keyframe_insert("rotation_euler", frame=f)
        ang = dist / R_WHEEL
        for wo in car["wheels"].values():
            wo.rotation_mode = "XYZ"; base = wo.get("_rx0")
            if base is None:
                wo["_rx0"] = base = wo.rotation_euler.x
            wo.rotation_euler.x = base + ang; wo.keyframe_insert("rotation_euler", index=0, frame=f)
    for o in [root, susp] + list(car["wheels"].values()):
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    return dist


def open_door(door, f0, f1, ang_deg=58, side=1):
    """Pintu berayun pada engsel depan (sumbu vertikal) dengan ease-out."""
    if not door:
        return
    door.rotation_mode = "XYZ"; r0 = door.rotation_euler.copy()
    for k in range(f0, f1 + 1):
        u = (k - f0) / max(1, f1 - f0); e = 1 - (1 - u) ** 3
        door.rotation_euler = r0; door.rotation_euler.y = r0.y + side * math.radians(ang_deg) * e
        door.keyframe_insert("rotation_euler", frame=k)
