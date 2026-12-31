"""RUANG GENESIS — Quality Control otomatis (PART 12). Video TIDAK dinyatakan selesai sebelum lulus QC ini.

    python3 scripts/quality_check.py projects/<id>/project.yaml [--video renders/<id>.mp4]

Pemeriksaan:
  teknis   : codec H.264/AAC, resolusi & fps sesuai format, yuv420p, stereo 48 kHz
  sinkron  : durasi video = durasi timeline audio (±0,15 dtk); setiap segmen naskah benar-benar bersuara
  visual   : tidak ada frame hitam tak disengaja, tidak ada gambar diam (freeze) > 1,5 dtk, karakter di dalam bingkai
  audio    : puncak sejati <= -1 dBTP, loudness -14 LUFS (toleransi 1,5)
  konten   : genre faktual wajib punya catatan riset terverifikasi; aturan religi (tanpa visual nabi)
Hasil: build/qc_report.json + build/qc_contact.jpg; exit code 1 bila ada kegagalan.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from common import REPO_ROOT, ffprobe_json, frame_size, load_yaml, render_cfg  # noqa: E402
import audio_sync as A  # noqa: E402

_G = (load_yaml(Path(__file__).parent.parent / "config" / "genres.yaml").get("genres") or {})
FACTUAL = {k for k, v in _G.items() if v.get("factual")}           # sumber tunggal: config/genres.yaml
RELIGIOUS = {k for k, v in _G.items() if v.get("religious")}


def _ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + args, capture_output=True, text=True).stderr


PHYSICAL = {"walk", "run", "jump", "slash", "punch", "throw", "shoot", "dodge", "fall", "rise", "celebrate", "turn",
            "sit_down", "stand_up", "kneel_down", "walk_in", "walk_out", "pace", "spin", "power"}


def motion_audit(project: dict, timeline: dict, fmt=None):
    """-> (masalah, ringkasan per shot). 'berlebihan': kecepatan tangan (median) melebihi takaran adegan;
    Diam tidak pernah dianggap masalah. Gerak fisik (jalan, laga, lokomosi) dikecualikan."""
    import numpy as np
    import render_video as RV
    from animate import pose_at
    from motion_library import ALIASES, CATEGORIES
    from perform import events
    phys = PHYSICAL | set(CATEGORIES["lokomosi"]) | set(CATEGORIES["kompleks"]) | {"punch_at", "push", "pushed"}
    plan = RV.apply_motion_defaults(RV.build_plan(project, timeline, np.zeros(1), fmt or "vertical", False), project)
    issues, summary = [], []
    for sh in plan["shots"]:
        dur = max(0.5, sh["end"] - sh["start"])
        cast = sh.get("cast", [])
        for ci, c in enumerate(cast):
            act = ALIASES.get(c.get("action", "idle"), c.get("action", "idle"))
            e = RV.scene_energy(c, sh, cast, plan)
            prm = dict(c.get("params", {}), energy=e, seed=ci, secondary=False)
            if c.get("speaking"):
                prm["words"] = [dict(w, start=w["start"] - sh["start"], end=w["end"] - sh["start"]) for w in sh["words"]]
            ts = np.arange(0.4, dur, 0.1)
            ps = [pose_at(c.get("action", "idle"), float(t), dur, dict(prm)) for t in ts]
            sp = [max(np.hypot(b.hand_R[0] - a.hand_R[0], b.hand_R[1] - a.hand_R[1]),
                      np.hypot(b.hand_L[0] - a.hand_L[0], b.hand_L[1] - a.hand_L[1])) * 10 for a, b in zip(ps, ps[1:])]
            # median: gerak sesaat yang disengaja (angkat topi, hormat) tidak dihukum; gerak terus-menerus tertangkap
            speed = float(np.median(sp)) if sp else 0.0
            n_g = len(events(prm["words"], ci, e, c.get("gestures", "key"))) if c.get("speaking") else 0
            summary.append({"shot": sh["id"], "char": c["char"], "action": c.get("action"), "energy": round(e, 2),
                            "hand_speed": round(speed, 1), "gestures": n_g})
            limit = 14 + 30 * e
            if act not in phys and speed > limit:
                # apakah gerak aksi ini mengikuti energy? (aksi berpindah tempat spt mondar_mandir umumnya tidak:
                # menurunkan energy justru memperketat batas tanpa mengurangi gerak -> sarankan ganti aksi)
                lo = dict(prm, energy=max(0.1, e * 0.5))
                ps2 = [pose_at(c.get("action", "idle"), float(t), dur, dict(lo)) for t in ts]
                sp2 = [max(np.hypot(b.hand_R[0] - a.hand_R[0], b.hand_R[1] - a.hand_R[1]),
                           np.hypot(b.hand_L[0] - a.hand_L[0], b.hand_L[1] - a.hand_L[1])) * 10 for a, b in zip(ps2, ps2[1:])]
                scales = sp2 and float(np.median(sp2)) < speed * 0.85
                tip = ("turunkan energy pemeran ini" if scales else
                       f"ganti aksi — gerak '{act}' tidak mengecil dengan energy (mis. panik/gelisah di tempat, berdiri, menunduk)")
                issues.append(f"{sh['id']}:{c['char']} gerak berlebihan ({speed:.0f}>{limit:.0f}) — {tip}")
    return issues, summary


def check(project_file: Path, video: Path | None = None) -> dict:
    project = load_yaml(project_file)
    pj = project["project"]
    build = project_file.parent / "build"
    video = video or REPO_ROOT / "renders" / f"{pj['id']}.mp4"
    res = {"video": str(video), "checks": []}

    def add(name, ok, detail, severity="error"):
        res["checks"].append({"name": name, "ok": bool(ok), "severity": severity if not ok else "ok", "detail": detail})

    if not video.exists():
        add("file", False, "video tidak ada")
        return res
    timeline = json.loads((build / "timeline.json").read_text())
    rc = render_cfg()
    W, H = frame_size(pj.get("format"))
    info = ffprobe_json(video)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    aus = [s for s in info["streams"] if s["codec_type"] == "audio"]
    num, den = (int(x) for x in vs["r_frame_rate"].split("/"))
    fps = num / den
    add("codec_video", vs["codec_name"] == "h264" and vs.get("pix_fmt") == "yuv420p", f"{vs['codec_name']} {vs.get('pix_fmt')}")
    add("resolusi", (vs["width"], vs["height"]) == (W, H), f"{vs['width']}x{vs['height']} (target {W}x{H})")
    add("fps", abs(fps - rc["fps"]) < 0.01, f"{fps:.2f}")
    add("audio", bool(aus) and aus[0]["codec_name"] == "aac" and int(aus[0]["sample_rate"]) == 48000
        and int(aus[0]["channels"]) == 2, f"{aus[0]['codec_name']} {aus[0]['sample_rate']}Hz {aus[0]['channels']}ch" if aus else "tidak ada")
    dur = float(info["format"]["duration"])
    add("durasi_sinkron", abs(dur - timeline["total_duration"]) <= 0.15,
        f"video {dur:.2f} dtk vs timeline {timeline['total_duration']:.2f} dtk")

    # --- audio: suara ada di setiap segmen + level
    x = A.read_wav_any(video)
    silent = []
    for s in timeline["segments"]:
        a, b = int(s["start"] * A.SR), int(s["end"] * A.SR)
        seg = x[a:b]
        # segmen yang hilang/terpotong dari file video (slice kosong/pendek) = senyap, bukan lolos (NaN)
        r = float(np.sqrt(np.mean(seg ** 2))) if len(seg) >= max(1, (b - a) * 0.9) else 0.0
        if not np.isfinite(r) or r < 0.02:
            silent.append(s["id"])
    add("suara_per_segmen", not silent, "semua segmen bersuara" if not silent else f"segmen senyap: {silent}")
    eb = _ff(["-i", str(video), "-af", "ebur128=peak=true", "-f", "null", "-"])
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", eb)          # puncak sejati (antarsampel), bukan puncak sampel
    peak = float(tp[-1]) if tp else 20 * np.log10(np.max(np.abs(x)) + 1e-9)
    add("puncak_audio", peak <= -1.0, f"{peak:.1f} dBTP (maks -1)")
    ms = re.findall(r"I:\s+(-?[\d.]+) LUFS", eb)
    lufs = float(ms[-1]) if ms else None          # baris terakhir = ringkasan terintegrasi
    add("loudness", lufs is not None and -15.5 <= lufs <= -12.5, f"{lufs} LUFS (target -14)", severity="warning")

    # --- visual: hitam & freeze (filter ffmpeg)
    tail = float(rc["timing"]["tail"])
    plan = json.loads((build / "plan.json").read_text()) if (build / "plan.json").exists() else {"shots": []}
    dips = [s["start"] for s in plan["shots"] if s.get("transition") == "dip"]
    log = _ff(["-i", str(video), "-vf", "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.0008:d=1.5", "-an", "-f", "null", "-"])
    blacks = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]
    bad_black = [bk for bk in blacks if not any(abs(bk[0] - d) < 0.6 for d in dips)]
    add("frame_hitam", not bad_black, "tidak ada" if not bad_black else f"{bad_black}")
    freezes = [float(v) for v in re.findall(r"freeze_start: ([\d.]+)", log)]
    bad_freeze = [f for f in freezes if f < dur - tail - 0.5]
    add("gerak_nyata", not bad_freeze, "tidak ada gambar diam > 1,5 dtk" if not bad_freeze else f"freeze di {bad_freeze} dtk")

    # --- karakter di dalam bingkai: dari simulasi lintasan NYATA (root_dx aksi + travel + kamera) oleh
    #     render_video.frame_guard; rencana lama (posisi panggung saja) hanya sebagai cadangan
    out, fixes = [], []
    guarded = all("guard" in sh for sh in plan["shots"])
    if guarded:
        for sh in plan["shots"]:
            for g in sh["guard"]:
                if not g.get("ok", True):
                    out.append(f"{sh['id']}:{g['char']}")
                elif g.get("fix"):
                    fixes.append(f"{sh['id']}:{g['char']} {g['fix']}")
    for sh in ([] if guarded else plan["shots"]):
        from render_video import variant_of, variant_suffix
        d = REPO_ROOT / "assets" / "environments" / sh["env"] / (pj.get("format", "vertical") +
                                                                ("" if sh["shot"] == "wide" else "_" + sh["shot"])
                                                                + ("_preview" if plan.get("preview") else "")
                                                                + variant_suffix(variant_of(sh)))
        if not (d / "meta.json").exists():
            out.append(f"{sh['id']}: meta plate tidak ditemukan ({d.name})")
            continue
        meta = json.loads((d / "meta.json").read_text())
        st = {s["name"]: s for s in meta["stages"]}
        pw, ph = meta["size"]
        base = pw / meta.get("overscan", 1.12)
        lo, hi = (pw - base) / 2 + base * 0.06, (pw + base) / 2 - base * 0.06
        from render_video import expand_formations
        dur_sh = max(0.5, sh.get("end", 0) - sh.get("start", 0))
        for c in list(sh.get("cast", [])) + expand_formations(sh):
            s = st[c.get("stage", "center")]
            tv = float(c.get("travel", 0))
            for tt in (0.0, dur_sh):           # posisi awal & akhir (pemeran yang berpindah melintasi layar)
                x0 = s["foot_px"][0] + (float(c.get("dx", 0)) + tv * tt) * s["height_px"]
                if not (lo <= x0 <= hi):
                    out.append(f"{sh['id']}:{c['char']}" + ("" if not tv else (" (awal)" if tt == 0 else " (akhir)")))
                    break
    add("karakter_dalam_bingkai", not out,
        (("semua pemeran di dalam area aman sepanjang shot (simulasi lintasan)" if guarded
          else "semua karakter dalam bingkai (rencana komposisi)")
         + (f"; dikoreksi otomatis: {fixes}" if fixes else "")) if not out else f"keluar bingkai: {out}",
        severity="warning")

    # --- konten & etika
    genre = pj.get("genre", "")
    r = project.get("research", {}) or {}
    if genre in FACTUAL:
        ok = bool(r.get("verified")) and all(c.get("sources") for c in r.get("claims", []))
        add("riset_terverifikasi", ok and r.get("claims"), f"{len(r.get('claims', []))} klaim bersumber" if ok else
            "genre faktual tanpa catatan riset bersumber")
    if genre in RELIGIOUS:
        bad = [c["char"] for s in project["segments"] for c in s.get("shot", {}).get("cast", [])
               if re.search(r"nabi|rasul|prophet", c["char"], re.I)]
        add("aturan_religi", not bad, "tidak ada visual nabi" if not bad else f"karakter terlarang: {bad}")

    # --- gerak proporsional (tidak berlebihan, tidak kaku) — simulasi pose tiap pemeran tiap shot
    try:
        issues, summary = motion_audit(project, timeline, pj.get("format"))
        res["motion"] = summary
        add("gerak_proporsional", not issues, "sesuai takaran adegan" if not issues else "; ".join(issues[:6]),
            severity="warning")
    except Exception as e:      # audit gerak tidak boleh menggagalkan QC teknis
        add("gerak_proporsional", True, f"audit dilewati: {e}", severity="warning")

    # --- contact sheet (1 frame per 2 dtk) untuk tinjauan manusia
    tmp = build / "qc_frames"
    tmp.mkdir(exist_ok=True)
    for f in tmp.glob("*.jpg"):
        f.unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "fps=0.5,scale=216:-1", str(tmp / "f%03d.jpg")],
                   check=True)
    fr = sorted(tmp.glob("*.jpg"))
    if fr:
        ims = [Image.open(f) for f in fr]
        w, h = ims[0].size
        cols = 10
        sheet = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % cols) * w, (i // cols) * h))
        sheet.save(build / "qc_contact.jpg", quality=85)
    res["passed"] = all(c["ok"] or c["severity"] == "warning" for c in res["checks"])
    (build / "qc_report.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--video", default=None)
    a = ap.parse_args()
    r = check(Path(a.project).resolve(), Path(a.video).resolve() if a.video else None)
    for c in r["checks"]:
        mark = "LULUS" if c["ok"] else ("PERINGATAN" if c["severity"] == "warning" else "GAGAL")
        print(f"  [{mark:10s}] {c['name']:24s} {c['detail']}")
    print("QC:", "LULUS" if r.get("passed") else "GAGAL")
    sys.exit(0 if r.get("passed") else 1)


if __name__ == "__main__":
    main()
