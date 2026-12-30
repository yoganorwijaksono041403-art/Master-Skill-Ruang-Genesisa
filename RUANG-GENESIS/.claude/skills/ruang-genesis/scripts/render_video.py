"""RUANG GENESIS — Render video akhir dari project.yaml.

Alur:  naskah -> suara (TTS/file) -> timeline terukur -> plate lingkungan Blender (dirender bila belum ada)
       -> frame: plate + karakter animasi (pose, lip-sync dari audio, ekspresi) + lapisan depan parallax
       -> kamera 2.5D (push/pull/pan/drift) -> transisi -> subtitle kata-per-kata -> watermark -> end card
       -> ffmpeg H.264/AAC -> quality_check.

Pemakaian:
    python3 scripts/render_video.py projects/<id>/project.yaml [--draft] [--frames 0:120]
--draft : plate pratinjau + karakter kualitas draft + 1/2 resolusi (cek cepat, BUKAN hasil akhir)
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import time
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import audio_sync as A  # noqa: E402
from animate import pose_at  # noqa: E402
from common import (REPO_ROOT, clamp, color, ease_in_out, font, frame_size, load_yaml, render_cfg,  # noqa: E402
                    smooth_noise, worker_count)
from compose import BODY_UNITS, ENV_DIR, _ambient, place, render_figure  # noqa: E402
from generate_assets import logo_card  # noqa: E402
from overlays import draw_overlays  # noqa: E402
import fx as FX  # noqa: E402

from common import blender_python  # noqa: E402
BLENDER_PY = blender_python()       # $RG_BLENDER_PY atau lokasi standar (lihat common.blender_python)
RENDER_ENV = Path(__file__).parent / "blender" / "render_env.py"
FPS = int(render_cfg().get("fps", 30))

# ================================================================ persiapan
def variant_of(sh) -> tuple:
    """shot.env_variant {waktu, cuaca} -> (waktu|None, cuaca|None). Kosong = suasana sesuai desain lingkungan."""
    v = sh.get("env_variant") or {}
    return (v.get("waktu") or None, v.get("cuaca") or None)


def variant_suffix(variant) -> str:
    parts = [p for p in (variant or (None, None)) if p]
    return ("@" + "-".join(parts)) if parts else ""


def env_dir(env, fmt, shot, preview, variant=(None, None)):
    return ENV_DIR / env / (fmt + ("" if shot == "wide" else "_" + shot) + ("_preview" if preview else "")
                            + variant_suffix(variant))


def ensure_plates(shots, fmt, preview, samples=32):
    """Render plate Blender yang belum ada (sekali per lingkungan + shot + variasi waktu/cuaca), lalu dipakai ulang."""
    need = set()
    for s in shots:
        k = (s["env"], s.get("shot", "wide"), variant_of(s))
        if not (env_dir(k[0], fmt, k[1], preview, k[2]) / "plate.png").exists():
            need.add(k)
    need = sorted(need, key=lambda k: (k[0], k[1], str(k[2])))
    for env, shot, var in need:
        cmd = [BLENDER_PY, str(RENDER_ENV), "--env", env, "--fmt", fmt, "--shot", shot, "--samples", str(samples)]
        if preview:
            cmd.append("--preview")
        if var[0]:
            cmd += ["--waktu", var[0]]
        if var[1]:
            cmd += ["--cuaca", var[1]]
        print(f"[plate] render {env}/{shot}{variant_suffix(var)}{' (preview)' if preview else ''} …", flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not (env_dir(env, fmt, shot, preview, var) / "plate.png").exists():
            raise RuntimeError(f"Gagal render plate {env}/{shot}{variant_suffix(var)}:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    for s in shots:                     # pengaman: plate hitam/rusak (kamera di dalam objek, lampu mati) -> berhenti jelas
        pth = env_dir(s["env"], fmt, s.get("shot", "wide"), preview, variant_of(s)) / "plate.png"
        a = np.asarray(Image.open(pth).convert("L").resize((64, 112)), np.float32)
        if a.mean() < 4 or a.std() < 2:
            raise RuntimeError(f"Plate {s['env']}/{s.get('shot', 'wide')} hampir hitam/datar (rerata {a.mean():.1f}) — "
                               f"kamera kemungkinan di dalam objek; render ulang plate atau pakai shot lain")
        fr = pth.parent / "front.png"   # pengaman: lapisan depan berkabut menutupi tokoh (bug lama) -> tolak jelas
        if fr.exists():
            al = np.asarray(Image.open(fr).split()[3].resize((96, 170)), np.int16)
            semi = float(((al > 8) & (al < 200)).mean())
            if semi > 0.25:
                raise RuntimeError(f"Lapisan depan {s['env']} {semi:.0%} semi-transparan (kabut ikut terender) — "
                                   f"render ulang: render_env.py --env {s['env']} --front-only")


def mouth_envelope(voice_wav: Path, fps=FPS) -> np.ndarray:
    """Envelope bukaan mulut dari audio NYATA (RMS per frame, dinormalisasi, gerbang senyap, sedikit dihaluskan)."""
    x = A.read_wav_any(voice_wav)
    hop = A.SR // fps
    n = len(x) // hop
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1))
    ref = np.percentile(rms[rms > 1e-4], 95) if np.any(rms > 1e-4) else 1.0
    v = np.clip(rms / (ref + 1e-9), 0, 1.2)
    v = np.where(v < 0.08, 0.0, v)
    sm = np.convolve(v, [0.25, 0.5, 0.25], mode="same")      # halus tapi tidak telat (filter simetris)
    return np.clip(sm ** 0.8, 0, 1)


def build_plan(project: dict, timeline: dict, env_mouth: np.ndarray, fmt: str, preview: bool):
    """Gabungkan segmen naskah + timeline audio -> daftar shot dengan batas waktu frame-akurat."""
    rc = render_cfg()
    total = timeline["total_duration"]
    tail = float(rc["timing"]["tail"])
    segs = project["segments"]
    tl = {s["id"]: s for s in timeline["segments"]}
    shots = []
    for i, s in enumerate(segs):
        t = tl[s["id"]]
        b0 = 0.0 if i == 0 else t["start"] - 0.12          # potong sedikit sebelum kalimat (ritme editor)
        shots.append(dict(s.get("shot", {}), id=s["id"], start=b0, voice_start=t["start"], voice_end=t["end"],
                          words=t["words"], text=t["text"], beat=s.get("beat", ""),
                          prosody=t.get("prosody") or {}))
    for i, sh in enumerate(shots):
        sh["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else total - tail
        sh.setdefault("shot", "wide")
        sh.setdefault("transition", "fade" if i else "cut")
    title = project["project"].get("title", "")
    for i, sh in enumerate(shots):
        apply_headroom(sh)
        resolve_sync(sh)
        sh["_cover"] = subtitle_cover(sh, title if i == 0 else "")
    return dict(shots=shots, total=total, tail_start=total - tail, fmt=fmt, preview=preview,
                env_mouth=env_mouth.tolist(), title=project["project"].get("title", ""))


# ================================================================ sinkron grafis/efek <-> kata narasi
ORDINAL = {1: "pertama", 2: "kedua", 3: "ketiga", 4: "keempat", 5: "kelima", 6: "keenam", 7: "ketujuh",
           8: "kedelapan", 9: "kesembilan", 10: "kesepuluh"}


def _norm(w: str) -> str:
    return "".join(ch for ch in str(w).lower() if ch.isalnum())


def word_time(sh: dict, word: str, after: float = 0.0):
    """Detik (relatif awal shot) saat kata `word` mulai diucapkan; cocok awalan ("terbongkar" ~ "terbongkar.").
    after = cari mulai detik ini. None bila tidak ada."""
    key = _norm(word)
    if not key:
        return None
    for w in sh.get("words") or []:
        t = w["start"] - sh["start"]
        if t + 1e-6 >= after and _norm(w["word"]).startswith(key):
            return t
    return None


def resolve_sync(sh: dict):
    """at_word/until_word/swap_word/item.at_word/message.at_word/sfx.at_word -> detik relatif shot.
    Grafis muncul 0,1 dtk SEBELUM kata (mata menangkap sedikit lebih dulu dari telinga)."""
    warn = []

    def t_of(word, after=0.0, lead=0.1):
        t = word_time(sh, word, after)
        if t is None:
            warn.append(word)
            return None
        return max(0.0, t - lead)
    for ov in sh.get("overlay") or []:
        if ov.get("at_word"):
            t = t_of(ov["at_word"])
            if t is not None:
                ov["at"] = t
        if ov.get("until_word"):
            t = t_of(ov["until_word"], lead=0.0)
            if t is not None:
                ov["until"] = t
        if ov.get("swap_word"):
            t = t_of(ov["swap_word"], lead=0.0)
            if t is not None:
                ov["swap_at"] = t
        for coll in ("items", "messages"):
            for it in ov.get(coll) or []:
                if isinstance(it, dict) and it.get("at_word"):
                    t = t_of(it["at_word"])
                    if t is not None:
                        it["at"] = t
        if ov.get("type") == "kinetic":                 # tiap kata muncul saat diucapkan
            at0 = float(ov.get("at", 0.15))
            ats, cur = [], at0
            for tok in str(ov.get("text", "")).split():
                t = word_time(sh, tok, max(0.0, cur - 0.05))
                cur = (t - 0.05) if t is not None and t - cur < 2.5 else cur + 0.14
                ats.append(max(at0, cur))
            ov["_word_ats"] = ats
    for c in sh.get("cast") or []:                     # ekspresi berganti tepat saat kata diucapkan
        if c.get("change_word"):
            t = t_of(c["change_word"], lead=0.0)
            if t is not None:
                c["change_at"] = t
    sfx = sh.get("sfx")
    if isinstance(sfx, list):
        for e in sfx:
            if isinstance(e, dict) and e.get("at_word"):
                t = t_of(e["at_word"], lead=0.0)
                if t is not None:
                    e["at"] = t
    if warn:
        sh["_sync_warn"] = warn


TOP_OVERLAYS = {"caption", "chapter", "kinetic", "icon", "icons", "chat", "list", "versus", "swap", "stat", "timeline"}


def apply_headroom(sh: dict):
    """Grafis di sepertiga atas + shot medium -> kamera sedikit turun (offset_y -0,08) agar teks tidak menutupi kepala.
    Tidak mengubah kamera yang sudah diatur manual."""
    cam = sh.setdefault("camera", {})
    if sh.get("shot") != "medium" or "offset_y" in cam or not sh.get("cast"):
        return
    if any(ov.get("type") in TOP_OVERLAYS and ov.get("position", "top") in ("top", "upper")
           for ov in sh.get("overlay") or []):
        cam["offset_y"] = -0.08


def _cover_tokens(ov: dict) -> list[list[str]]:
    """Teks yang TAMPIL di layar oleh grafis ini (daftar frasa token)."""
    t = ov.get("type")
    if ov.get("subtitle") is False:
        return []
    out = []
    if t in ("caption", "kinetic"):
        out.append(ov.get("text", ""))
    elif t == "chapter":
        num = ov.get("number")
        ordw = ORDINAL.get(int(num)) if str(num).isdigit() else ""
        out.append(f"{ordw} {ov.get('text', '')}")
    elif t in ("list", "icons"):
        out += [it["text"] if isinstance(it, dict) and "text" in it else (it.get("label", "") if isinstance(it, dict) else it)
                for it in ov.get("items") or []]
    elif t == "icon":
        out.append(ov.get("label", ""))
    elif t in ("versus", "swap"):
        out += [ov.get("left", ""), ov.get("right", "")]
    return [[_norm(x) for x in str(o).split() if _norm(x)] for o in out if o]


def subtitle_cover(sh: dict, title: str = "") -> list:
    """Kata narasi yang SUDAH tampil sebagai teks grafis -> [indeks kata, dari detik (abs), sampai detik (abs)].
    Subtitle hanya menampilkan sisanya (tidak membaca ulang teks di layar)."""
    words = sh.get("words") or []
    sw = [_norm(w["word"]) for w in words]
    spans = []
    srcs = [(toks, float(ov.get("at", 0.15)), ov.get("until")) for ov in sh.get("overlay") or []
            for toks in _cover_tokens(ov)]
    if title:
        srcs.append(([_norm(x) for x in title.split() if _norm(x)], 0.0, None))
    end_abs = sh["end"] + 1.0
    for toks, at, until in srcs:
        if not toks:
            continue
        for i in range(len(sw)):
            for j in range(len(toks)):
                k = 0
                while i + k < len(sw) and j + k < len(toks) and sw[i + k] == toks[j + k]:
                    k += 1
                # frasa >= 2 kata; kata tunggal hanya bila grafisnya memang SATU kata (hindari subtitle bolong di tengah frasa)
                if k >= 2 or (k == 1 and len(toks) == 1 and len(toks[j]) >= 4):
                    t0 = sh["start"] + at
                    t1 = sh["start"] + float(until) if until is not None else end_abs
                    spans += [[i + q, t0, t1] for q in range(k)]
    best = {}                                          # satu entri per kata: rentang terlebar
    for i, a, b in spans:
        a0, b0 = best.get(i, (a, b))
        best[i] = (min(a0, a), max(b0, b))
    return [[i, a, b] for i, (a, b) in sorted(best.items())]


# ================================================================ transisi sinematik
def _hblur(img, amount, W, H):
    """Motion blur horizontal murah: perkecil lebar lalu besarkan lagi."""
    if amount < 1.5:
        return img
    w = max(8, int(W / amount))
    return img.resize((w, H), Image.BILINEAR).resize((W, H), Image.BILINEAR)


def tr_whip(a, b, u, W, H, fi):
    """Whip pan: frame lama tersapu ke kiri, baru masuk dari kanan, motion blur memuncak di tengah."""
    e = ease_in_out(u)
    off = int(e * W)
    blur = 1 + 18 * math.sin(math.pi * u)
    out = Image.new("RGB", (W, H))
    out.paste(_hblur(a, blur, W, H), (-off, 0))
    out.paste(_hblur(b, blur, W, H), (W - off, 0))
    return out


def tr_zoom(a, b, u, W, H, fi):
    """Zoom punch: lama membesar & memudar, baru datang dari skala besar; kilatan singkat di tengah."""
    def sc(img, s):
        cw, ch = W / s, H / s
        return img.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2), Image.BILINEAR)
    e = ease_in_out(u)
    if u < 0.5:
        img = sc(a, 1 + 0.35 * e)
    else:
        img = sc(b, 1 + 0.35 * (1 - e))
    flash = math.exp(-((u - 0.5) / 0.08) ** 2) * 0.55
    if flash > 0.02:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 244, 220)), flash)
    return img


def tr_glitch(a, b, u, W, H, fi):
    """Glitch digital: pemisahan kanal RGB + irisan bergeser, cocok untuk 'rahasia terbongkar'."""
    import random
    base = a if u < 0.5 else b
    amt = math.sin(math.pi * u)
    rng = random.Random(fi * 7919 + 13)
    r, g, bl = base.split()
    dx = int(amt * W * 0.03)
    r = ImageChops.offset(r, dx, 0)
    bl = ImageChops.offset(bl, -dx, 0)
    out = Image.merge("RGB", (r, g, bl))
    for _ in range(int(3 + 10 * amt)):
        y0 = rng.randint(0, H - 10)
        hh = rng.randint(4, max(5, H // 30))
        sx = int(rng.uniform(-1, 1) * W * 0.08 * amt)
        band = out.crop((0, y0, W, y0 + hh))
        out.paste(ImageChops.offset(band, sx, 0), (0, y0))
    return out


FANCY_TRANSITIONS = {"whip": tr_whip, "zoom": tr_zoom, "glitch": tr_glitch}


# ================================================================ rendering frame
@lru_cache(maxsize=6)
def _plate(env, fmt, shot, preview, variant=(None, None)):
    d = env_dir(env, fmt, shot, preview, variant)
    meta = json.loads((d / "meta.json").read_text())
    plate = Image.open(d / "plate.png").convert("RGB")
    front = Image.open(d / "front.png").convert("RGBA") if (d / "front.png").exists() else None
    stages = {s["name"]: s for s in meta["stages"]}
    amb = {k: _ambient(plate, s["foot_px"], s["height_px"]) for k, s in stages.items()}
    return plate, front, stages, meta, amb


def _camera(sh, k, t, W, H, pw, ph, overscan):
    """Jendela kamera di koordinat plate -> (cx, cy, cw, ch). k = progres shot 0..1 (eased)."""
    cam = sh.get("camera", {}) or {}
    mv = cam.get("move", "drift")
    amt = float(cam.get("amount", 0.06))
    base_w, base_h = pw / overscan, ph / overscan
    zoom, dx, dy = 1.0, 0.0, 0.0
    mx, my = (pw - base_w) / 2, (ph - base_h) / 2      # margin overscan
    if mv == "push_in":
        zoom = 1 + amt * k
    elif mv == "pull_out":
        zoom = 1 + amt * (1 - k)
    elif mv in ("pan_left", "pan_right"):
        s = 1 if mv == "pan_right" else -1
        dx = s * mx * 0.85 * (2 * k - 1)
    elif mv in ("orbit_left", "orbit_right"):     # orbit semu: geser + sedikit zoom, latar depan berlawanan arah
        s = 1 if mv == "orbit_right" else -1
        dx = s * mx * 0.8 * (2 * k - 1)
        zoom = 1 + amt * 0.6 * math.sin(math.pi * k)
    elif mv in ("rise", "lower"):
        s = -1 if mv == "rise" else 1
        dy = s * my * 0.85 * (2 * k - 1)
    # 'drift' / semua gerak: goyang halus ala kamera dipegang (bukan zoom statis)
    hand = float(cam.get("handheld", 0.35))
    dx += smooth_noise(t * 0.7, 3.1) * mx * 0.12 * hand
    dy += smooth_noise(t * 0.6, 7.7) * my * 0.10 * hand
    cw, ch = base_w / zoom, base_h / zoom
    cx = clamp(pw / 2 + dx + cam.get("offset_x", 0) * pw, cw / 2, pw - cw / 2)
    cy = clamp(ph / 2 + dy + cam.get("offset_y", 0) * ph, ch / 2, ph - ch / 2)
    return cx, cy, cw, ch


def _crop(img, cx, cy, cw, ch, W, H):
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return img.transform((W, H), Image.EXTENT, box, Image.BICUBIC)


# penyutradaraan gerak per beat cerita: hook tertahan, klimaks paling hidup, penutup paling tenang
BEAT_ENERGY = {"hook": 0.9, "konteks": 0.85, "definisi": 0.85, "konflik": 1.05, "misteri": 0.95, "eskalasi": 1.1,
               "bukti": 0.9, "contoh": 0.95, "dampak": 1.0, "klimaks": 1.2, "pembalikan": 1.15, "solusi": 0.95,
               "pelajaran": 0.9, "penutup": 0.7}


def apply_motion_defaults(plan: dict, project: dict) -> dict:
    """Takaran gerak dasar: genre (config/genres.yaml -> motion) atau project.motion.energy bila diisi."""
    g = (load_yaml(Path(__file__).parent.parent / "config" / "genres.yaml").get("genres") or {}).get(
        project["project"].get("genre"), {})
    plan["genre_motion"] = float(g.get("motion", 0.6))
    if (project["project"].get("motion") or {}).get("energy") is not None:
        plan["motion_energy"] = float(project["project"]["motion"]["energy"])
    plan["prosody_drive"] = bool((project["project"].get("voice") or {}).get("prosody_drive", True))
    mus = project["project"].get("music") or {}
    plan["music_enabled"] = bool(mus.get("enabled", True)) and mus.get("mood") != "none"
    plan["sfx_auto"] = bool((project["project"].get("sfx") or {}).get("auto", True))
    return plan


def scene_energy(c: dict, sh: dict, cast: list, plan: dict) -> float:
    """Takaran gerak satu pemeran di satu shot. Urutan: cast.energy > shot.energy > (proyek|genre) x beat x
    watak karakter; pemeran yang TIDAK bicara di shot yang ada pembicaranya diredam (fokus ke pembicara)."""
    if "energy" in c:
        return clamp(float(c["energy"]), 0.0, 1.0)
    if "energy" in sh:
        base = float(sh["energy"])
    else:
        base = float(plan.get("motion_energy", plan.get("genre_motion", 0.6)))
        base *= BEAT_ENERGY.get(str(sh.get("beat", "")).lower(), 1.0)
    base *= _char_energy(c["char"]) / 0.6
    if c.get("speaking") and plan.get("prosody_drive", True):
        # suara = fondasi: kalimat yang diucapkan cepat/keras/bernada lebar -> gerak lebih hidup; pelan/datar -> tenang
        base *= float((sh.get("prosody") or {}).get("energy_factor", 1.0))
    if not c.get("speaking") and any(o.get("speaking") for o in cast):
        base *= 0.65
    return clamp(base, 0.1, 1.0)


@lru_cache(maxsize=256)
def _char_energy(cid: str) -> float:
    from character import resolve
    return float(resolve(cid).get("motion_energy", 0.6))


def expand_formations(sh: dict) -> list:
    """shot.formation -> daftar pemeran tambahan (pasukan/kerumunan) yang tersusun dalam baris & kolom.

    formation: [{char | chars: [...], rows, cols, action, params, spacing (tinggi badan, default 0,42),
                 row_gap (default 0,10), dx, dy, stage, scale, travel, jitter (default 0,15), expression}]
    Baris belakang sedikit lebih kecil & lebih tinggi di layar (kedalaman); fase gerak tiap anggota digeser
    sedikit agar tidak serempak seperti robot, kecuali `sync: true` (mis. barisan berbaris)."""
    out = []
    for gi, g in enumerate(sh.get("formation") or []):
        chars = g.get("chars") or [g["char"]]
        rows, cols = int(g.get("rows", 1)), int(g.get("cols", 4))
        sp, rg = float(g.get("spacing", 0.42)), float(g.get("row_gap", 0.10))
        jit = 0.0 if g.get("sync") else float(g.get("jitter", 0.15))
        for r in range(rows):
            sc = float(g.get("scale", 1.0)) * (1 - 0.09 * r)
            for k in range(cols):
                n = r * cols + k
                m = dict(char=chars[n % len(chars)], stage=g.get("stage", "center"), action=g.get("action", "still"),
                         params=dict(g.get("params", {})), scale=sc,
                         dx=float(g.get("dx", 0)) + (k - (cols - 1) / 2) * sp * sc + (r % 2) * sp * 0.5 * sc,
                         dy=float(g.get("dy", 0)) - r * rg, travel=float(g.get("travel", 0)),
                         t_offset=((n * 0.37 + gi * 0.21) % 1.0) * jit * 2, energy=g.get("energy", 0.5))
                if g.get("expression"):
                    m["expression"] = g["expression"]
                m["params"].setdefault("seed", n * 13 + gi)
                out.append(m)
    return out


# ---------------------------------------------------------------- penjaga bingkai (lokomosi)
LOCO_SAFE = 0.30          # margin tepi bingkai, satuan tinggi badan (setengah lebar badan + ruang napas)


@lru_cache(maxsize=512)
def _leg_scale(char: str) -> float:
    """Faktor rig->piksel untuk root_dx per karakter (build anak/lansia punya kaki lebih pendek). Diukur, bukan ditebak."""
    from animate import _shift_walk
    base = pose_at("idle", 0.0, 1.0, {"seed": 0})

    def cx(p):
        img, foot, ppu = render_figure(p, char, 160, "draft")
        a = np.asarray(img)[..., 3]
        cols = np.where(a.max(0) > 20)[0]
        return ((cols.min() + cols.max()) / 2 - foot[0]) / ppu if len(cols) else 0.0
    return clamp((cx(_shift_walk(base, -10.0)) - cx(base)) / 10.0, 0.3, 1.5)


def frame_guard(plan: dict) -> list[str]:
    """Simulasikan lintasan tiap pemeran (root_dx aksi + travel + gerak kamera) di seluruh shot. Bila keluar area aman:
    1) geser posisi awal agar SELURUH lintasan muat (karakter tetap melintas natural); 2) bila lintasan lebih panjang
    dari layar: berjalan lalu berhenti (stop_at) di dalam bingkai; 3) aksi tanpa stop_at: jalan di tempat.
    Hasil disimpan di shot['guard'] (dibaca shot_frame & quality_check). -> daftar catatan perbaikan."""
    notes = []
    W, H = plan["W"], plan["H"]
    for sh in plan["shots"]:
        plate, _f, stages, meta, _a = _plate(sh["env"], plan["fmt"], sh["shot"], plan["preview"], variant_of(sh))
        pw, ph = plate.size
        dur = max(0.5, sh["end"] - sh["start"])
        ts = np.linspace(0, dur, max(6, int(dur * 8)))
        cams = [_camera(sh, ease_in_out(clamp(t / dur)), sh["start"] + t, W, H, pw, ph, meta.get("overscan", 1.12))
                for t in ts]
        setup = {id(c): prm for c, prm in _cast_setup(sh, plan, stages)}
        sh["guard"] = []
        for ci, c in enumerate(sh.get("cast", [])):
            st = stages[c.get("stage", "center")]
            h = st["height_px"] * float(c.get("scale", 1.0))
            ppu = h / BODY_UNITS
            kl = _leg_scale(c["char"])
            base = st["foot_px"][0] + float(c.get("dx", 0)) * st["height_px"]
            prm = dict(setup[id(c)])
            margin = LOCO_SAFE * h
            lo = np.array([cx - cw / 2 + margin for cx, cy, cw, ch in cams])
            hi = np.array([cx + cw / 2 - margin for cx, cy, cw, ch in cams])

            def path(p):
                return np.array([base + pose_at(c.get("action", "idle"), t + float(c.get("t_offset", 0.0)), dur, p).root_dx
                                 * kl * ppu + float(c.get("travel", 0)) * t * st["height_px"] for t in ts])
            g = {"char": c["char"], "offset_px": 0.0, "params": {}, "fix": None}
            x = path(prm)
            moving = float(np.ptp(x)) > 0.05 * h
            if moving or not (np.all(x >= lo) and np.all(x <= hi)):
                o_lo, o_hi = float(np.max(lo - x)), float(np.min(hi - x))
                if o_lo <= o_hi:
                    # pemeran yang melintas: lintasan dipusatkan di area aman (komposisi seimbang);
                    # pemeran diam yang keluar: geser seminimal mungkin dari panggungnya
                    g["offset_px"] = float((o_lo + o_hi) / 2 if moving else clamp(0.0, o_lo, o_hi))
                    g["fix"] = ("lintasan_dipusatkan" if moving else "geser_awal") if abs(g["offset_px"]) > 0.5 else None
                else:                                    # lintasan > lebar layar -> berhenti di dalam bingkai
                    fixed = False
                    for stop in np.arange(dur * 0.8, 0.4, -0.2):
                        p2 = dict(prm, stop_at=float(stop))
                        x2 = path(p2)
                        if np.ptp(x2) >= np.ptp(x) - 1e-6:
                            break                         # aksi ini tidak mengenal stop_at
                        o_lo, o_hi = float(np.max(lo - x2)), float(np.min(hi - x2))
                        if o_lo <= o_hi:
                            g.update(offset_px=float(clamp(0.0, o_lo, o_hi)), params={"stop_at": round(float(stop), 2)},
                                     fix=f"berhenti_{stop:.1f}s")
                            x, fixed = x2, True
                            break
                    if not fixed:
                        x2 = path(dict(prm, in_place=True))
                        o_lo, o_hi = float(np.max(lo - x2)), float(np.min(hi - x2))
                        g.update(offset_px=float(clamp(0.0, o_lo, o_hi)) if o_lo <= o_hi else float(o_lo),
                                 params={"in_place": True}, fix="jalan_di_tempat")
                        x = x2
            xs = x + g["offset_px"]
            g["ok"] = bool(np.all(xs >= lo - 1) and np.all(xs <= hi + 1))
            g["range_px"] = [round(float(xs.min()), 1), round(float(xs.max()), 1)]
            sh["guard"].append(g)
            if g["fix"]:
                notes.append(f"{sh['id']}:{c['char']} {g['fix']} ({g['offset_px']:+.0f}px)")
            if not g["ok"]:
                notes.append(f"{sh['id']}:{c['char']} MASIH di luar area aman")
    return notes


def _word_time(sh, word: str):
    """Waktu (relatif awal shot) kata pertama yang diawali `word` — dari waktu kata TERUKUR timeline."""
    w = re.sub(r"[^\w]", "", word.lower())
    for x in sh.get("words") or []:
        if re.sub(r"[^\w]", "", x["word"].lower()).startswith(w):
            return x["start"] - sh["start"]
    return None


def _cast_setup(sh, plan, stages):
    """Daftar pemeran (cast + formasi) berurutan kedalaman + parameter gerak masing-masing. Dipakai shot_frame DAN
    frame_guard agar simulasi lintasan identik dengan render."""
    dur = max(0.5, sh["end"] - sh["start"])
    raw_cast = list(sh.get("cast", [])) + expand_formations(sh)
    xpos = [stages[c.get("stage", "center")]["foot_px"][0] + float(c.get("dx", 0)) * stages[c.get("stage", "center")]["height_px"]
            for c in raw_cast]
    from motion_library import ALIASES, INTERACTIONS
    partner_of = {}
    for i, c in enumerate(raw_cast):          # interaksi: pasangan eksplisit atau satu-satunya pemeran lain
        act = ALIASES.get(c.get("action", ""), c.get("action", ""))
        if "partner" in c:
            partner_of[id(c)] = int(c["partner"])
        elif act in INTERACTIONS and len(raw_cast) == 2:
            partner_of[id(c)] = 1 - i
    cast = sorted(raw_cast, key=lambda c: stages[c.get("stage", "center")]["foot_px"][1]
                  + float(c.get("dy", 0)) * stages[c.get("stage", "center")]["height_px"])
    out = []
    for ci, c in enumerate(cast):
        st = stages[c.get("stage", "center")]
        if c.get("at_word") and "t_offset" not in c:    # aksi dimulai saat kata kerjanya diucapkan (sinkron narasi)
            w0 = _word_time(sh, c["at_word"])
            if w0 is not None and w0 - 0.25 > 0.3:
                c["t_offset"] = -round(w0 - 0.25, 3)    # antisipasi 0,25 dtk sebelum kata; sebelum itu pose awal aksi
        prm = dict(c.get("params", {}))
        prm.setdefault("seed", ci * 7 + sum(map(ord, sh["id"])) % 13)     # deterministik lintas proses
        # takaran gerak: pemeran > shot > proyek > karakter (mis. Sang Don tenang) > 0,6
        prm.setdefault("energy", scene_energy(c, sh, raw_cast, plan))
        if "gestures" in c:                       # none | key (default) | natural | [{word, type}]
            prm["gestures"] = c["gestures"]
        if c.get("expression"):
            prm["expression"] = c["expression"]
        if c.get("expression_to"):        # perubahan ekspresi di tengah shot (morph, bukan lompat)
            prm.update(expression=c["expression_to"], expression_from=c.get("expression", "netral"),
                       expr_t0=float(c.get("change_at", dur * 0.5)))
        if c.get("speaking"):
            f0 = int(round(sh["start"] * FPS))
            env = plan.get("env_mouth") or []
            prm["mouth_env"] = env[f0:f0 + int((dur + 2) * FPS)]
            prm["env_fps"] = FPS
            prm["beats"] = [w["start"] - sh["start"] for w in sh["words"] if len(w["word"]) > 5]
            # waktu kata TERUKUR relatif shot -> gestur, angguk, jeda (perform.py)
            prm["words"] = [dict(w, start=w["start"] - sh["start"], end=w["end"] - sh["start"]) for w in sh["words"]]
        elif any(o.get("speaking") for o in cast):       # pendengar: menoleh ke pembicara, angguk di akhir frasa
            spk = next(o for o in cast if o.get("speaking"))
            sx = stages[spk.get("stage", "center")]["foot_px"][0] + float(spk.get("dx", 0)) * st["height_px"]
            mx = st["foot_px"][0] + float(c.get("dx", 0)) * st["height_px"]
            prm["listen"] = {"dir": (1 if sx > mx else -1) if abs(sx - mx) > 5 else 0,
                             "phrase_ends": [w["end"] - sh["start"] for w in sh["words"]
                                             if w["word"][-1:] in ".!?"]}          # angguk hanya di akhir kalimat
        if id(c) in partner_of:                    # jarak ke pasangan (satuan rig) -> tangan bertemu di tengah
            j = partner_of[id(c)]
            me = raw_cast.index(c)
            ppu_c = st["height_px"] * float(c.get("scale", 1.0)) / BODY_UNITS
            prm["partner_dx"] = (xpos[j] - xpos[me]) / ppu_c
            prm.setdefault("direction", 1 if xpos[j] >= xpos[me] else -1)
        out.append((c, prm))
    return out


def shot_frame(sh, t, plan, W, H):
    """Satu frame shot pada waktu global t (boleh di luar batas shot untuk transisi)."""
    fmt, preview = plan["fmt"], plan["preview"]
    plate, front, stages, meta, amb = _plate(sh["env"], fmt, sh["shot"], preview, variant_of(sh))
    tl = t - sh["start"]
    dur = max(0.5, sh["end"] - sh["start"])
    frame = plate.copy()
    for c, prm in _cast_setup(sh, plan, stages):
        st = stages[c.get("stage", "center")]
        gi = next((k for k, o in enumerate(sh.get("cast", [])) if o is c), None)
        guard = (sh.get("guard") or [])[gi] if gi is not None and gi < len(sh.get("guard") or []) else {}
        prm.update(guard.get("params", {}))
        pose = pose_at(c.get("action", "idle"), tl + float(c.get("t_offset", 0.0)), dur, prm)
        swap = prm.get("prop_swap")              # ganti properti aksi (mis. notepad -> scroll untuk adegan sejarah)
        if swap:
            for attr in ("prop_R", "prop_L", "prop_both"):
                v = getattr(pose, attr, None)
                if v in swap:
                    setattr(pose, attr, swap[v])
        h = st["height_px"] * float(c.get("scale", 1.0))
        # perpindahan badan (root_dx) dipindah dari kanvas figur ke penempatan di frame: kanvas figur berukuran tetap,
        # sehingga root_dx besar (berjalan > 2 dtk) dulu membuat badan terpotong/hilang dari kanvasnya sendiri
        rd = pose.root_dx
        if abs(rd) > 1e-6:
            from animate import _shift_walk
            pose = _shift_walk(pose, rd)
        fig, foot, ppu = render_figure(pose, c["char"], h, "draft" if preview else "high")
        # dx/dy dalam satuan tinggi badan panggung; travel = perpindahan (tinggi badan per detik) sepanjang shot
        fx = (st["foot_px"][0] + (float(c.get("dx", 0)) + float(c.get("travel", 0)) * tl) * st["height_px"]
              + rd * _leg_scale(c["char"]) * ppu + float(guard.get("offset_px", 0.0)))
        fy = st["foot_px"][1] + float(c.get("dy", 0)) * st["height_px"]
        frame = place(frame, fig, foot, (fx, fy), ambient=amb[c.get("stage", "center")])
    k = ease_in_out(clamp(tl / dur))
    pw, ph = plate.size
    cx, cy, cw, ch = _camera(sh, k, t, W, H, pw, ph, meta.get("overscan", 1.12))
    out = _crop(frame, cx, cy, cw, ch, W, H).convert("RGBA")
    if front is not None:      # lapisan depan bergerak lebih jauh (parallax) & sedikit lebih besar
        orbit = str((sh.get("camera") or {}).get("move", "")).startswith("orbit")
        par = -0.9 if orbit else 1.35          # orbit: lapisan depan bergerak berlawanan -> kesan kamera mengitari
        fcx = pw / 2 + (cx - pw / 2) * par
        fcy = ph / 2 + (cy - ph / 2) * par
        out.alpha_composite(_crop(front, fcx, fcy, cw / 1.02, ch / 1.02, W, H))
    out = FX.apply(out.convert("RGB"), sh, tl)          # partikel & animasi cahaya lingkungan
    return draw_overlays(out, sh, tl, W, H, plan.get("project_dir"))


# ---------------------------------------------------------------- overlay
def _subtitle(img, words, t, W, H, sh=None):
    """Subtitle kata-per-kata (maks N kata/baris), kata aktif emas, di atas zona UI platform. Kata yang sedang
    tampil sebagai teks grafis (sh['_cover']) tidak diulang di subtitle."""
    rc = render_cfg()["subtitle"]
    mode = (sh or {}).get("subtitle", "auto")
    if not rc.get("enabled", True) or not words or mode == "off":
        return img
    if sh is not None and mode != "on" and sh.get("_cover"):
        hidden = {i for i, a, b in sh["_cover"] if a <= t <= b}
        words = [w for i, w in enumerate(words) if i not in hidden]
        if not words:
            return img
    n = int(rc.get("max_words_per_line", 4))
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or w["word"][-1] in ".,!?;:":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    act = None                     # potongan aktif: dari awal kata pertama sampai potongan berikutnya dimulai
    for ci, c in enumerate(chunks):  # (jeda pendek di tengah kalimat tidak membuat subtitle berkedip)
        nxt = chunks[ci + 1][0]["start"] - 0.05 if ci + 1 < len(chunks) else None
        hold = c[-1]["end"] + 0.25 if nxt is None or nxt - c[-1]["end"] > 0.7 else nxt
        if c[0]["start"] - 0.05 <= t < hold:
            act = c
    if not act:
        return img
    d = ImageDraw.Draw(img)
    from common import ui_unit, subtitle_bottom_ratio
    U = ui_unit(W, H)
    fs = int(U * 0.068)
    f = font("subtitle", fs)
    txt = [w["word"].upper() for w in act]
    sp = d.textlength(" ", font=f)
    widths = [d.textlength(x, font=f) for x in txt]
    total = sum(widths) + sp * (len(txt) - 1)
    if total > U * 0.9:        # perkecil bila terlalu panjang
        f = font("subtitle", int(fs * U * 0.9 / total))
        sp = d.textlength(" ", font=f)
        widths = [d.textlength(x, font=f) for x in txt]
        total = sum(widths) + sp * (len(txt) - 1)
    y = H * (1 - subtitle_bottom_ratio(W, H, float(rc.get("safe_bottom_ratio", 0.22)))) - fs * 1.1
    x = (W - total) / 2
    for w, x_txt, wd in zip(act, txt, widths):
        on = w["start"] <= t < w["end"] + 0.02
        d.text((x, y), x_txt, font=f, fill=color("gold_light") if on else color("white"),
               stroke_width=max(3, fs // 12), stroke_fill=(0, 0, 0))
        x += wd + sp
    return img


def _watermark(img, W, H):
    d = ImageDraw.Draw(img, "RGBA")
    from common import ui_unit
    d.text((W * 0.05 if W <= H else H * 0.05, H * 0.045), "RUANG GENESIS", font=font("title", int(ui_unit(W, H) * 0.03)),
           fill=color("gold", 170))
    return img


def _title_card(img, text, k, W, H):
    """Judul hook di atas (masuk-keluar halus)."""
    if not text or k <= 0:
        return img
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    from common import ui_unit
    U = ui_unit(W, H)
    f = font("title", int(U * 0.062))
    lines, cur = [], ""
    for w in text.split():
        if d.textlength((cur + " " + w).strip(), font=f) > U * 0.86:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    y = H * (0.12 if H > W else 0.07)        # format lebar: lebih tinggi agar tidak menabrak kepala tokoh
    a = int(255 * k)
    for ln in lines:
        d.text((W / 2, y), ln, font=f, fill=color("gold_light") + (a,), anchor="ma", stroke_width=4,
               stroke_fill=(0, 0, 0, a))
        y += U * 0.08
    img = img.convert("RGBA")
    img.alpha_composite(ov)
    return img.convert("RGB")


def _endcard(last: Image.Image, k: float, W, H):
    bg = last.filter(ImageFilter.GaussianBlur(18))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (6, 6, 8)), 0.55 + 0.35 * k)
    card = logo_card(W, H)
    card.putalpha(card.split()[3].point(lambda v: int(v * clamp(k * 1.6))))
    out = bg.convert("RGBA")
    out.alpha_composite(card)
    return out.convert("RGB")


# ---------------------------------------------------------------- frame global
_PLAN = None


_TRIM = None


def _init(plan):
    global _PLAN, _TRIM
    _PLAN = plan
    try:      # kembalikan memori heap glibc ke OS tiap frame (alokasi besar sementara -> fragmentasi, RSS membengkak)
        import ctypes
        _TRIM = ctypes.CDLL("libc.so.6").malloc_trim
    except Exception:
        _TRIM = None


def render_frame(fi: int) -> bytes:
    out = _render_frame(fi)
    import gc
    gc.collect()          # siklus Pen<->SoftFX menahan kanvas karakter besar; gc otomatis tidak melihat ukuran memori
    if _TRIM:
        _TRIM(0)
    return out


def _render_frame(fi: int) -> bytes:
    plan = _PLAN
    W, H = plan["W"], plan["H"]
    t = fi / FPS
    shots = plan["shots"]
    tr = float(render_cfg()["timing"]["transition"])
    if t >= plan["tail_start"]:      # end card di atas frame terakhir
        last = shot_frame(shots[-1], plan["tail_start"], plan, W, H)
        img = _endcard(last, clamp((t - plan["tail_start"]) / 0.8), W, H)
        return img.tobytes()
    i = max(j for j, s in enumerate(shots) if s["start"] <= t)
    sh = shots[i]
    img = shot_frame(sh, t, plan, W, H)
    # transisi masuk shot ini
    kind = sh.get("transition", "fade")
    if i > 0 and kind != "cut" and t - sh["start"] < tr / 2:
        prev = shot_frame(shots[i - 1], t, plan, W, H)
        u = (t - sh["start"]) / (tr / 2)            # 0..1 dalam paruh kedua transisi
        if kind == "dip":
            img = Image.blend(Image.new("RGB", (W, H)), img, ease_in_out(u))
        elif kind in FANCY_TRANSITIONS:
            img = FANCY_TRANSITIONS[kind](prev, img, 0.5 + 0.5 * u, W, H, fi)
        else:
            img = Image.blend(prev, img, 0.5 + 0.5 * ease_in_out(u))
    if i + 1 < len(shots) and shots[i + 1].get("transition", "fade") != "cut" and shots[i + 1]["start"] - t < tr / 2:
        nxt = shots[i + 1]
        u = 1 - (nxt["start"] - t) / (tr / 2)         # paruh pertama transisi
        nk = nxt.get("transition", "fade")
        if nk == "dip":
            img = Image.blend(img, Image.new("RGB", (W, H)), ease_in_out(u))
        elif nk in FANCY_TRANSITIONS:
            img = FANCY_TRANSITIONS[nk](img, shot_frame(nxt, t, plan, W, H), 0.5 * u, W, H, fi)
        else:
            img = Image.blend(img, shot_frame(nxt, t, plan, W, H), 0.5 * ease_in_out(u))
    if i == 0 and plan.get("title"):
        k = clamp(t / 0.4) * clamp((sh["end"] - 0.3 - t) / 0.4)
        img = _title_card(img, plan["title"], k, W, H)
    img = _subtitle(img, sh["words"], t, W, H, sh)
    img = _watermark(img, W, H)
    return img.tobytes()


# ================================================================ main
WALK_ACTIONS = {"walk", "walk_tired", "walk_happy", "march", "carry_box", "run", "walk_in", "walk_out", "sneak", "limp"}
ACTION_SFX = {"telepon": [("phone_buzz", 0.3, 0.8)], "terkejut": [("sting", 0.15, 0.5)], "panik": "heartbeat"}
TRANSITION_SFX = {"fade": [("swoosh", -0.22, 0.6)], "dip": [("boom", -0.05, 0.4)], "whip": [("whoosh", -0.28, 1.0)],
                  "zoom": [("swoosh", -0.2, 0.6), ("boom", -0.02, 0.35)], "glitch": [("sting", -0.1, 0.45)]}


def sfx_cues(plan):
    """Desain suara per shot. Eksplisit: shot.sfx (nama atau daftar {type, at|at_word, gain}). Otomatis (project.sfx.auto):
    transisi, kemunculan grafis (pop/tick/notif/retak), aksi (getar ponsel, detak jantung), cuaca (hujan, petir)
    dan room tone saat tanpa musik. -> [(detik, jenis, gain[, durasi])]"""
    cues = []
    auto = plan.get("sfx_auto", True)
    for i, sh in enumerate(plan["shots"]):
        st, en = sh["start"], sh["end"]
        dur = en - st
        ex = sh.get("sfx")
        if isinstance(ex, str):
            cues.append((max(0.0, st - (0.3 if ex == "whoosh" else 0)), ex, 1.0))
        elif isinstance(ex, list):
            for e in ex:
                cues.append((max(0.0, st + float(e.get("at", 0.0))), e["type"], float(e.get("gain", 1.0))))
        if not auto:
            if not ex and i and sh.get("transition", "fade") != "cut":
                cues.append((sh["start"] - 0.28, "whoosh", 1.0))
            continue
        if i:
            for kind, off, g in TRANSITION_SFX.get(sh.get("transition", "fade"), []):
                cues.append((max(0.0, st + off), kind, g))
        for ov in sh.get("overlay") or []:
            t, at = ov.get("type"), st + float(ov.get("at", 0.15))
            if t in ("caption", "kinetic"):
                cues.append((at, "swoosh", 0.5))
            elif t == "chapter":
                cues += [(at, "boom", 0.45), (at + 0.3, "tick", 0.7)]
            elif t == "icon":
                cues.append((at, "pop", 0.9))
                if ov.get("icon") in ("heart_broken", "chain_broken"):
                    cues.append((at + 0.45, "glass_crack", 0.8))
                elif ov.get("icon") == "lock_open":
                    cues.append((at + 0.45, "tick", 0.9))
            elif t in ("icons", "list", "chat"):
                for j, it in enumerate(ov.get("items") or ov.get("messages") or []):
                    ia = st + float(it.get("at", ov.get("at", 0.15) + 0.25 + 0.6 * j)) if isinstance(it, dict) else \
                        at + 0.25 + 0.6 * j
                    if t == "chat":
                        cues.append((ia, "notif", 0.7))
                    elif t == "list":
                        cues.append((ia, "tick", 0.9))
                    else:
                        cues.append((ia, "pop", 0.9))
                        if isinstance(it, dict) and it.get("icon") in ("heart_broken", "chain_broken"):
                            cues.append((ia + 0.45, "glass_crack", 0.7))
            elif t == "versus":
                cues += [(at, "tick", 0.7), (at + 0.85, "boom", 0.3)]
            elif t == "swap":
                cues.append((st + float(ov.get("swap_at", ov.get("at", 0.15) + 1.2)), "whoosh", 0.7))
        for c in sh.get("cast", []):
            spec = ACTION_SFX.get(c.get("action", ""))
            if spec == "heartbeat":
                k = st + 0.2
                while k < en - 0.5:
                    cues.append((k, "heartbeat", 0.75))
                    k += 0.9
            elif spec:
                cues += [(st + off, kind, g) for kind, off, g in spec]
        walkers = [c for c in sh.get("cast", []) if c.get("action") in WALK_ACTIONS]
        crowd = [g for g in sh.get("formation") or [] if g.get("action") in WALK_ACTIONS]
        if auto and (walkers or crowd):            # langkah kaki: satu orang atau kerumunan (pasir/batu)
            cues.append((st + 0.1, "amb:" + ("steps_crowd" if crowd else "steps"), 0.9, max(0.5, dur - 0.2)))
        amb = sh.get("ambience", "auto")
        cuaca = (sh.get("env_variant") or {}).get("cuaca")
        if amb == "auto":
            amb = {"hujan": "rain", "badai": "storm"}.get(cuaca, "room" if not plan.get("music_enabled", True) else "none")
        if amb != "none":
            cues.append((max(0.0, st - 0.2), "amb:" + amb, 1.0, dur + 0.4))
            if amb == "storm" or cuaca == "badai":
                cues.append((st + min(1.0, dur / 3), "thunder", 0.9))
            elif amb == "rain" and dur > 3:
                cues.append((st + dur * 0.55, "thunder", 0.45))
    cues.append((plan["tail_start"], "shimmer", 1.0))
    return cues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--frames", default=None, help="a:b (rentang frame untuk uji)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    t0 = time.time()
    pfile = Path(a.project).resolve()
    project = load_yaml(pfile)
    pdir = pfile.parent
    build = pdir / "build"
    build.mkdir(parents=True, exist_ok=True)
    fmt = project["project"].get("format", render_cfg()["default_format"])
    W, H = frame_size(fmt)
    if a.draft:
        W, H = W // 2, H // 2

    print("[1/5] suara & timeline …", flush=True)
    timeline = A.build_voice(project, build)
    env = mouth_envelope(build / "voice.wav")
    plan = build_plan(project, timeline, env, fmt, a.draft)
    plan.update(W=W, H=H, project_dir=str(pdir))
    apply_motion_defaults(plan, project)
    print(f"      durasi {timeline['total_duration']:.2f} dtk, {len(plan['shots'])} shot", flush=True)

    print("[2/5] plate lingkungan …", flush=True)
    ensure_plates(plan["shots"], fmt, a.draft)
    plan["guard_notes"] = frame_guard(plan)
    for nt in plan["guard_notes"]:
        print(f"      [penjaga bingkai] {nt}", flush=True)

    print("[3/5] audio mix …", flush=True)
    mixwav = A.mix(build, timeline, project, sfx_cues(plan))

    n = int(math.ceil(timeline["total_duration"] * FPS))
    fr = range(n)
    if a.frames:
        s, e = (int(v) for v in a.frames.split(":"))
        fr = range(s, min(e, n))
    out = Path(a.out) if a.out else (REPO_ROOT / "renders" / f"{project['project']['id']}{'_draft' if a.draft else ''}.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    rc = render_cfg()
    print(f"[4/5] render {len(fr)} frame {W}x{H} @ {FPS}fps dengan {worker_count()} proses …", flush=True)
    ss = fr.start / FPS
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-ss", f"{ss:.3f}", "-t", f"{len(fr) / FPS:.3f}", "-i", str(mixwav),
           "-map", "0:v", "-map", "1:a", "-c:v", rc["video_codec"], "-preset", rc["preset"], "-crf", str(rc["crf"]),
           "-pix_fmt", rc["pixel_format"], "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", rc["audio_codec"], "-b:a", rc["audio_bitrate"],
           "-ar", str(rc["audio_sample_rate"]), "-movflags", "+faststart", "-shortest", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    done = 0
    nw = worker_count()
    with Pool(nw, initializer=_init, initargs=(plan,), maxtasksperchild=80) as pool:
        if not a.draft and not a.frames:
            # PREFLIGHT: render sampel (tiap 3 dtk + awal setiap shot & jendela transisi) dulu, agar galat yang hanya
            # muncul di resolusi penuh ketahuan dalam ±1 menit, bukan setelah puluhan menit render
            pf = {f for f in range(0, n, FPS * 3)}
            for sh_ in plan["shots"]:
                for d_ in (-0.15, 0.0, 0.15, 0.5):
                    pf.add(min(n - 1, max(0, int((sh_["start"] + d_) * FPS))))
            print(f"      preflight {len(pf)} frame sampel …", flush=True)
            try:
                pool.map(render_frame, sorted(pf), chunksize=4)
            except Exception as e:
                ff.kill()
                raise RuntimeError(f"Preflight gagal (render dihentikan sebelum berjalan lama): {e!r}") from e
        # jendela geser berbatas: paling banyak nw*4 frame menunggu di RAM (imap tanpa batas bisa menumpuk
        # gigabyte frame bila ffmpeg lebih lambat dari worker -> proses dibunuh OOM)
        from collections import deque
        pending, it = deque(), iter(fr)
        for i in it:
            pending.append(pool.apply_async(render_frame, (i,)))
            if len(pending) >= nw * 4:
                break
        while pending:
            ff.stdin.write(pending.popleft().get(timeout=300))     # worker mati (OOM) -> gagal jelas, bukan macet
            nxt = next(it, None)
            if nxt is not None:
                pending.append(pool.apply_async(render_frame, (nxt,)))
            done += 1
            if done % (FPS * 5) == 0:
                el = time.time() - t0
                print(f"      {done}/{len(fr)} frame ({el:.0f} dtk)", flush=True)
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg gagal")
    (build / "plan.json").write_text(json.dumps({k: v for k, v in plan.items() if k != "env_mouth"}, indent=1,
                                                ensure_ascii=False, default=str))
    print(f"[5/5] selesai: {out} ({time.time() - t0:.0f} dtk). Jalankan quality_check.py untuk QC.", flush=True)
    return out


if __name__ == "__main__":
    main()
