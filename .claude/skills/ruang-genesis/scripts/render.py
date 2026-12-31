"""RUANG GENESIS — Orkestrator produksi satu perintah (PART 10 & 14).

IDEA -> RESEARCH -> SCRIPT -> HOOK -> STORYBOARD -> SHOT DESIGN -> ASSET -> VOICE -> (ANIMATION, SOUND, EDITING,
RENDER) -> QUALITY CONTROL -> DELIVERY

Setiap tahap punya status di projects/<id>/build/status.json. Bila gagal: penyebab dicatat, progres disimpan,
dan perintah yang sama melanjutkan dari tahap yang gagal tanpa mengulang tahap yang sudah benar
(kecuali project.yaml berubah -> tahap setelah perubahan diulang).

Pemakaian:
  python3 scripts/render.py projects/<id>/project.yaml              # produksi penuh (1080x1920 default)
  python3 scripts/render.py projects/<id>/project.yaml --draft      # cek cepat 1/2 resolusi
  python3 scripts/render.py projects/<id>/project.yaml --only validate
  python3 scripts/render.py projects/<id>/project.yaml --force      # ulang semua tahap
  python3 scripts/render.py --detect "Buat animasi tentang manipulasi psikologis"
  python3 scripts/render.py --new <id> --title "Judul" --genre psychology [--format vertical]
  python3 scripts/render.py --list-envs | --list-chars
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import REPO_ROOT, SKILL_DIR, load_yaml, render_cfg  # noqa: E402

STAGES = ["idea", "research", "script", "hook", "storyboard", "shot_design", "assets", "voice", "render", "qc",
          "delivery"]
SCHEMAS = SKILL_DIR / "schemas"
BLENDER_DIR = Path(__file__).parent / "blender"
CAMERA_MOVES = {"drift", "push_in", "pull_out", "pan_left", "pan_right", "rise", "lower", "orbit_left", "orbit_right"}
WORDS_PER_SEC = 2.1          # perkiraan kecepatan narasi Indonesia (untuk storyboard sebelum suara diukur)


# ================================================================ registri (sumber kebenaran: kode & data nyata)
def genres() -> dict:
    return load_yaml(SKILL_DIR / "config" / "genres.yaml")


def env_registry() -> list[str]:
    """Nama lingkungan dari pembangun Blender (`def <nama>(fmt):`) — tanpa perlu mengimpor bpy."""
    names = []
    for f in sorted(BLENDER_DIR.glob("envs*.py")):
        names += re.findall(r"^def ([a-z][a-z0-9_]*)\(fmt\):", f.read_text(), re.M)
    return names


def char_registry() -> dict:
    from character import bible
    return bible()["characters"]


def action_registry() -> set:
    from animate import ACTIONS
    return set(ACTIONS)


def expression_registry() -> set:
    from character import EXPRESSIONS
    return set(EXPRESSIONS)


def detect_genre(text: str) -> tuple[str, list[tuple[str, int]]]:
    """Deteksi genre dari perintah pengguna (kata kunci berbobot panjang). -> (genre, skor urut)."""
    t = " " + text.lower() + " "
    g = genres()
    scores, first = [], {}
    for k, v in g["genres"].items():
        hits = sorted({kw.lower() for kw in v.get("keywords", []) if kw.lower() in t}, key=len, reverse=True)
        kept = [h for i, h in enumerate(hits) if not any(h in o for o in hits[:i])]   # tanpa hitung ganda
        if kept:
            scores.append((k, sum(len(h) for h in kept)))
            first[k] = min(t.find(h) for h in kept)
    scores.sort(key=lambda x: (-x[1], first[x[0]]))      # seri -> topik yang disebut lebih dulu
    return (scores[0][0] if scores else g.get("default_genre", "storytelling")), scores


# ================================================================ validasi
def _validator():
    import jsonschema
    from referencing import Registry, Resource
    shot = json.loads((SCHEMAS / "shot.schema.json").read_text())
    proj = json.loads((SCHEMAS / "project.schema.json").read_text())
    reg = Registry().with_resource(shot["$id"], Resource.from_contents(shot))
    return jsonschema.Draft202012Validator(proj, registry=reg)


# Kebijakan konten RUANG GENESIS: estetika elite/mafia yang elegan — TANPA senjata & alkohol, kecuali rekonstruksi
# sejarah pada genre ber-flag `weapons_allowed: true` di config/genres.yaml.
WEAPON_PROPS = {"sword", "spear", "bow", "rifle", "pistol", "bamboo_spear", "longsword", "greatsword", "xiphos", "dory",
                "dory_level", "javelin", "longbow", "arrow", "lance", "halberd", "gladius", "khopesh", "pilum",
                "persian_spear", "sarissa", "ji", "dane_axe", "crossbow", "bamboo_bow"}
WEAPON_ACTIONS = {"shoot", "tembak", "slash", "spear_thrust", "tusuk_tombak", "memanah", "draw_bow", "membidik",
                  "duel", "duel_pedang", "siaga_tombak", "phalanx", "strike_combo", "serbu", "serbu_berkuda",
                  "cavalry_charge", "charge"}
ALCOHOL_WORDS = re.compile(r"\b(wine|beer|bir|whiske?y|wiski|vodka|cocktail|koktail|martini|champagne|sampanye|"
                           r"alkohol|miras|mabuk)\b", re.I)


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _strings(v)


def content_policy(project: dict) -> list[str]:
    """-> daftar pelanggaran kebijakan konten (senjata di luar genre sejarah, alkohol di mana pun)."""
    g = genres()["genres"].get(project["project"]["genre"], {})
    allow_weapons = bool(g.get("weapons_allowed"))
    bad = []
    for s in project["segments"]:
        sh = s["shot"]
        for c in list(sh.get("cast", []) or []) + list(sh.get("formation", []) or []):
            vals = set(_strings(c))
            if not allow_weapons:
                w = sorted((vals & WEAPON_PROPS) | ({c.get("action")} & WEAPON_ACTIONS))
                if w:
                    bad.append(f"{s['id']}: senjata/aksi tempur {w} dilarang untuk genre ini "
                               f"(hanya genre sejarah ber-flag weapons_allowed)")
        for t in _strings(sh.get("overlay", [])):
            if ALCOHOL_WORDS.search(t):
                bad.append(f"{s['id']}: alkohol pada grafis/overlay dilarang ('{t[:40]}')")
        for c in sh.get("cast", []) or []:
            for t in _strings(c):
                if ALCOHOL_WORDS.search(t):
                    bad.append(f"{s['id']}: properti/aksi beralkohol dilarang ('{t}')")
    return bad


def validate_project(project: dict, project_dir: Path | None = None) -> tuple[list[str], list[str]]:
    """-> (errors, warnings). Skema JSON + registri (lingkungan, karakter, aksi, ekspresi) + aturan konten."""
    errors, warns = [], []
    for e in _validator().iter_errors(project):
        errors.append(f"skema: {'/'.join(str(p) for p in e.path)}: {e.message}")
    if errors:
        return errors, warns
    pj = project["project"]
    g = genres()["genres"]
    if pj["genre"] not in g:
        errors.append(f"genre '{pj['genre']}' tidak dikenal (lihat config/genres.yaml)")
    envs, chars = set(env_registry()), char_registry()
    acts, exprs = action_registry(), expression_registry()
    religious = g.get(pj["genre"], {}).get("religious", False)
    prev, prev_acts = None, {}
    errors += content_policy(project)
    for s in project["segments"]:
        sh = s["shot"]
        if sh["env"] not in envs:
            errors.append(f"{s['id']}: lingkungan '{sh['env']}' tidak ada")
        for c in sh.get("cast", []):
            if c["char"] not in chars:
                errors.append(f"{s['id']}: karakter '{c['char']}' tidak ada di Character Bible")
            if c.get("action", "idle") not in acts:
                errors.append(f"{s['id']}: aksi '{c.get('action')}' tidak ada (animate.ACTIONS)")
            for k in ("expression", "expression_to"):
                if c.get(k) and c[k] not in exprs:
                    errors.append(f"{s['id']}: ekspresi '{c[k]}' tidak ada")
            if religious and re.search(r"nabi|rasul|prophet", c["char"] + chars.get(c["char"], {}).get("name", ""), re.I):
                errors.append(f"{s['id']}: DILARANG menggambarkan nabi/rasul secara visual")
        for fm in sh.get("formation", []) or []:          # pasukan/kerumunan: karakter & aksi harus ada
            for cid in fm.get("chars") or [fm.get("char")]:
                if cid not in chars:
                    errors.append(f"{s['id']}: formasi memakai karakter '{cid}' yang tidak ada")
            if fm.get("action", "still") not in acts:
                errors.append(f"{s['id']}: formasi memakai aksi '{fm.get('action')}' yang tidak ada")
        for ov in sh.get("overlay", []) or []:
            if ov["type"] == "image":
                p = Path(ov.get("path", ""))
                if project_dir and not p.is_absolute():
                    p = project_dir / p
                if not p.exists():
                    errors.append(f"{s['id']}: gambar overlay tidak ditemukan: {ov.get('path')}")
            if ov["type"] == "stat" and g.get(pj["genre"], {}).get("factual") and not ov.get("source"):
                warns.append(f"{s['id']}: angka '{ov.get('value')}' tanpa sumber pada genre faktual")
        from motion_library import ALIASES as _AL, INTERACTIONS as _IN
        _berjarak = {"point_at", "argue", "bow_to", "talk_to", "listen_to"}   # tanpa sentuhan: wide mencegah tangan
        if sh.get("shot", "wide") == "wide" and any(                         # menutupi wajah lawan di 9:16
                _AL.get(c.get("action", ""), c.get("action", "")) in _IN - _berjarak for c in sh.get("cast", [])):
            warns.append(f"{s['id']}: interaksi 2 karakter di shot 'wide' — karakter kecil di layar ponsel; "
                         f"pertimbangkan shot: medium")
        for c in sh.get("cast", []):          # aksi sama pada karakter sama di shot berurutan = pengulangan tanpa alasan
            a = _AL.get(c.get("action", "idle"), c.get("action", "idle"))
            if a not in ("idle", "still", "talk", "explain") and prev_acts.get(c["char"]) == a:
                warns.append(f"{s['id']}: {c['char']} mengulang aksi '{c.get('action')}' dari shot sebelumnya — "
                             f"variasikan atau pakai 'talk'/'diam' bila tidak ada alasan cerita")
        prev_acts = {c["char"]: _AL.get(c.get("action", "idle"), c.get("action", "idle")) for c in sh.get("cast", [])}
        sig = (sh["env"], tuple(c.get("action", "idle") for c in sh.get("cast", [])), sh.get("shot", "wide"))
        if sig == prev:
            warns.append(f"{s['id']}: visual sama persis dengan shot sebelumnya (lingkungan+aksi+shot) — beri alasan atau variasikan")
        prev = sig
        if not s.get("meaning"):
            warns.append(f"{s['id']}: 'meaning' kosong — setiap shot wajib punya fungsi naratif")
    voice = pj.get("voice") or {}
    if voice.get("provider") == "file":
        vp = Path(voice.get("file", ""))
        if project_dir and not vp.is_absolute():
            vp = project_dir / vp
        if not vp.exists():
            errors.append(f"file voice-over tidak ditemukan: {voice.get('file')}")
    return errors, warns


def check_research(project: dict) -> tuple[bool, str]:
    g = genres()["genres"].get(project["project"]["genre"], {})
    if not g.get("factual"):
        return True, "genre non-faktual: riset opsional"
    r = project.get("research") or {}
    claims = r.get("claims") or []
    if not r.get("verified") or not claims or not all(c.get("sources") for c in claims):
        return False, "genre faktual: research.verified=true dan setiap klaim wajib bersumber (references/mode-narasi.md §7)"
    return True, f"{len(claims)} klaim bersumber"


def check_script(project: dict) -> tuple[bool, list[str]]:
    notes, ok = [], True
    segs = project["segments"]
    words = sum(len(s["text"].split()) for s in segs)
    est = words / WORDS_PER_SEC
    notes.append(f"{len(segs)} segmen, {words} kata, perkiraan narasi {est:.0f} dtk")
    for s in segs:
        n = len(s["text"].split())
        if n > 45:
            notes.append(f"{s['id']}: {n} kata — terlalu panjang untuk satu shot, pecah jadi dua segmen")
            ok = False
    if est > 180:
        notes.append("durasi > 3 menit: pertimbangkan format serial")
    return ok, notes


def check_hook(project: dict) -> tuple[bool, str]:
    s0 = project["segments"][0]
    n = len(s0["text"].split())
    if s0.get("beat", "").lower() != "hook":
        return False, "segmen pertama harus ber-beat 'hook' (references/mode-narasi.md §6)"
    if n > 22:
        return False, f"hook {n} kata — maksimal ±22 kata (±3–7 dtk)"
    return True, f"hook {n} kata: “{s0['text']}”"


# ================================================================ storyboard (PART 8)
def _tc(t: float) -> str:
    m = int(t // 60)
    return f"{m:02d}:{t - 60 * m:05.2f}"


def _visual_action(sh: dict) -> str:
    parts = []
    for c in sh.get("cast", []):
        a = f"{c['char']} {c.get('action', 'idle')}"
        if c.get("expression"):
            a += f" ({c['expression']}{' -> ' + c['expression_to'] if c.get('expression_to') else ''})"
        if c.get("speaking"):
            a += " [lip-sync]"
        parts.append(a)
    for ov in sh.get("overlay", []) or []:
        parts.append(f"overlay {ov['type']}")
    return "; ".join(parts) or "lingkungan saja"


def build_storyboard(project: dict, timeline: dict | None) -> dict:
    """Tabel VOICE -> TIMECODE -> MEANING -> VISUAL ACTION -> CAMERA -> EFFECT -> TRANSITION.
    Dengan timeline terukur bila sudah ada; bila belum, perkiraan dari jumlah kata (ditandai 'estimasi')."""
    rc = render_cfg()["timing"]
    rows = []
    tl = {s["id"]: s for s in (timeline or {}).get("segments", [])}
    t = float(rc["lead_in"])
    for i, s in enumerate(project["segments"]):
        sh = s["shot"]
        if s["id"] in tl:
            v0, v1 = tl[s["id"]]["start"], tl[s["id"]]["end"]
        else:
            v0, v1 = t, t + max(1.2, len(s["text"].split()) / WORDS_PER_SEC)
            t = v1 + float(rc["gap_between_segments"]) + float(s.get("pause_after", 0))
        b0 = 0.0 if i == 0 else v0 - 0.12
        cam = sh.get("camera") or {}
        eff = [f"sfx {sh['sfx']}"] if sh.get("sfx") else []
        eff += ["subtitle kata-per-kata", "parallax lapisan depan"]
        if i == 0:
            eff.append("kartu judul")
        rows.append({"segment": s["id"], "beat": s.get("beat", ""),
                     "timecode": {"start": _tc(b0), "end": _tc(v1 + 0.3), "voice_start": _tc(v0), "voice_end": _tc(v1)},
                     "voice": s["text"], "meaning": s.get("meaning", ""), "visual_action": _visual_action(sh),
                     "environment": f"{sh['env']} ({sh.get('shot', 'wide')})",
                     "camera": f"{cam.get('move', 'drift')} {cam.get('amount', 0.06)} + handheld",
                     "effect": ", ".join(eff), "transition": sh.get("transition", "fade" if i else "cut")})
    total = (timeline or {}).get("total_duration") or (t + float(rc["tail"]))
    return {"project_id": project["project"]["id"], "total_duration": round(float(total), 2),
            "synced_to_audio": bool(timeline), "rows": rows}


def validate_storyboard(sb: dict) -> list[str]:
    import jsonschema
    schema = json.loads((SCHEMAS / "storyboard.schema.json").read_text())
    return [e.message for e in jsonschema.Draft202012Validator(schema).iter_errors(sb)]


# ================================================================ status & orkestrasi
class Status:
    def __init__(self, build: Path, phash: str, force: bool):
        self.path = build / "status.json"
        old = json.loads(self.path.read_text()) if self.path.exists() and not force else {}
        self.data = old if old.get("project_hash") == phash else {"project_hash": phash, "stages": {}}
        self.data["project_hash"] = phash
        self.data.setdefault("stages", {})

    def done(self, stage):
        return self.data["stages"].get(stage, {}).get("status") == "done"

    def set(self, stage, status, detail=""):
        self.data["stages"][stage] = {"status": status, "detail": detail, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
        self.path.write_text(json.dumps(self.data, indent=1, ensure_ascii=False))
        mark = {"done": "SELESAI", "failed": "GAGAL", "skipped": "LEWAT", "running": "JALAN"}[status]
        print(f"[{stage:11s}] {mark:7s} {detail}", flush=True)


def _hash(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def produce(pfile: Path, draft=False, force=False, only=None, from_stage=None) -> int:
    pfile = pfile.resolve()
    project = load_yaml(pfile)
    pdir = pfile.parent
    build = pdir / "build"
    build.mkdir(parents=True, exist_ok=True)
    st = Status(build, _hash(pfile) + ("-draft" if draft else ""), force)
    if from_stage:
        for s in STAGES[STAGES.index(from_stage):]:
            st.data["stages"].pop(s, None)
    pid = project.get("project", {}).get("id", pdir.name)
    video = REPO_ROOT / "renders" / f"{pid}{'_draft' if draft else ''}.mp4"
    timeline = None

    def stage(name):
        return (only is None or name in only) and not st.done(name)

    # 1. IDEA — proyek terbaca, skema & registri valid
    if stage("idea"):
        errs, warns = validate_project(project, pdir)
        for w in warns:
            print("   peringatan:", w)
        if errs:
            st.set("idea", "failed", "; ".join(errs[:6]))
            return 2
        g = genres()["genres"][project["project"]["genre"]]
        st.set("idea", "done", f"genre {g['label']}, {len(project['segments'])} segmen, format "
                               f"{project['project'].get('format', 'vertical')}")
    if only == {"validate"} or only == {"idea"}:
        return 0
    # 2. RESEARCH
    if stage("research"):
        ok, msg = check_research(project)
        st.set("research", "done" if ok else "failed", msg)
        if not ok:
            return 3
    # 3. SCRIPT
    if stage("script"):
        ok, notes = check_script(project)
        st.set("script", "done" if ok else "failed", " | ".join(notes))
        if not ok:
            return 4
    # 4. HOOK
    if stage("hook"):
        ok, msg = check_hook(project)
        st.set("hook", "done" if ok else "failed", msg)
        if not ok:
            return 5
    # 5. STORYBOARD (perkiraan; disinkronkan ulang setelah suara diukur)
    if stage("storyboard"):
        sb = build_storyboard(project, None)
        errs = validate_storyboard(sb)
        (build / "storyboard.yaml").write_text(_yaml(sb))
        st.set("storyboard", "failed" if errs else "done", "; ".join(errs) or f"{len(sb['rows'])} baris (estimasi)")
        if errs:
            return 6
    # 6. SHOT DESIGN — sudah tervalidasi di IDEA; catat shot list
    if stage("shot_design"):
        rows = [f"{s['id']}: {s['shot']['env']}/{s['shot'].get('shot', 'wide')} — {_visual_action(s['shot'])}"
                for s in project["segments"]]
        (build / "shot_list.txt").write_text("\n".join(rows) + "\n")
        st.set("shot_design", "done", f"{len(rows)} shot")
    # 7. ASSETS — plate lingkungan Blender (render bila belum ada)
    if stage("assets"):
        import render_video as RV
        shots = [dict(s["shot"], env=s["shot"]["env"]) for s in project["segments"]]
        fmt = project["project"].get("format", render_cfg()["default_format"])
        try:
            RV.ensure_plates(shots, fmt, draft)
        except Exception as e:
            st.set("assets", "failed", str(e)[:400])
            return 7
        st.set("assets", "done", f"plate {len({(s['env'], s.get('shot', 'wide')) for s in shots})} lingkungan siap")
    # 8. VOICE — ukur audio nyata, sinkronkan storyboard
    if stage("voice"):
        import audio_sync as A
        try:
            timeline = A.build_voice(project, build)
        except Exception as e:
            st.set("voice", "failed", f"{e}")
            return 8
        sb = build_storyboard(project, timeline)
        (build / "storyboard.yaml").write_text(_yaml(sb))
        st.set("voice", "done", f"{timeline['total_duration']:.2f} dtk terukur, provider {timeline['provider']}; "
                                f"storyboard disinkronkan")
    # 9. RENDER (animasi + sound design + editing + encode)
    ulang = from_stage and STAGES.index(from_stage) <= STAGES.index("render")          # --from render berarti render ulang
    if stage("render") and not (force or ulang) and video.exists() and (build / "timeline.json").exists() \
            and video.stat().st_mtime > max(pfile.stat().st_mtime, (build / "timeline.json").stat().st_mtime):
        st.set("render", "done", f"{video.name} sudah ada & lebih baru dari project.yaml (pakai --force untuk render ulang)")
    if stage("render"):
        cmd = [sys.executable, str(Path(__file__).parent / "render_video.py"), str(pfile)] + (["--draft"] if draft else [])
        t0 = time.time()
        r = subprocess.run(cmd)
        if r.returncode != 0 or not video.exists():
            st.set("render", "failed", f"render_video.py exit {r.returncode}")
            return 9
        st.set("render", "done", f"{video.name} ({video.stat().st_size / 1e6:.1f} MB, {time.time() - t0:.0f} dtk)")
    # 10. QC (+ perbaikan otomatis yang aman: loudness/peak)
    if stage("qc"):
        import quality_check as Q
        res = Q.check(pfile, video)
        failed = [c for c in res["checks"] if not c["ok"] and c["severity"] != "warning"]
        if draft:
            failed = [c for c in failed if c["name"] != "resolusi"]
        audio_fail = [c for c in failed if c["name"] in ("loudness", "puncak_audio")]
        if audio_fail and len(audio_fail) == len(failed):
            from edit_video import normalize_audio
            normalize_audio(video, video)
            res = Q.check(pfile, video)
            failed = [c for c in res["checks"] if not c["ok"] and c["severity"] != "warning"
                      and not (draft and c["name"] == "resolusi")]
        sync = build / "storyboard.yaml"
        if failed:
            st.set("qc", "failed", "; ".join(f"{c['name']}: {c['detail']}" for c in failed))
            return 10
        st.set("qc", "done", f"{sum(c['ok'] for c in res['checks'])}/{len(res['checks'])} lulus"
                             f"{' (draft: resolusi diabaikan)' if draft else ''}; storyboard {sync.name}")
    # 11. DELIVERY — subtitle .srt, thumbnail, laporan produksi
    if stage("delivery"):
        from edit_video import export_srt, thumbnail
        out_dir = REPO_ROOT / "renders"
        srt = out_dir / f"{pid}{'_draft' if draft else ''}.srt"
        export_srt(build / "timeline.json", srt)
        thumb = out_dir / f"{pid}{'_draft' if draft else ''}_thumb.jpg"
        thumbnail(video, thumb, t=1.2)
        st.set("delivery", "done", f"{video.name}, {srt.name}, {thumb.name}, production_report.md")
        write_report(project, build, video, st, draft)
    return 0


def _yaml(d) -> str:
    import yaml
    return yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=110)


def write_report(project, build: Path, video: Path, st: Status, draft: bool) -> Path:
    """Laporan produksi Markdown (templates/production-report.md sebagai kerangka)."""
    pj = project["project"]
    qc = json.loads((build / "qc_report.json").read_text()) if (build / "qc_report.json").exists() else {"checks": []}
    sb = load_yaml(build / "storyboard.yaml") if (build / "storyboard.yaml").exists() else {"rows": []}
    tpl = (SKILL_DIR / "templates" / "production-report.md").read_text()
    stages = "\n".join(f"| {s} | {st.data['stages'].get(s, {}).get('status', '-')} | "
                       f"{st.data['stages'].get(s, {}).get('detail', '').replace('|', '/')} |" for s in STAGES)
    qcs = "\n".join(f"| {c['name']} | {'LULUS' if c['ok'] else ('PERINGATAN' if c['severity'] == 'warning' else 'GAGAL')} "
                    f"| {str(c['detail']).replace('|', '/')} |" for c in qc["checks"])
    rows = "\n".join(f"| {r['timecode']['start']}–{r['timecode']['end']} | {r['voice']} | {r['meaning']} | "
                     f"{r['visual_action']} | {r['environment']} | {r['camera']} | {r['transition']} |" for r in sb["rows"])
    research = project.get("research") or {}
    src = "\n".join(f"- {c['claim']}\n" + "\n".join(f"  - {s}" for s in c.get("sources", []))
                    for c in research.get("claims", [])) or "- (genre non-faktual / tidak ada klaim faktual)"
    rep = (tpl.replace("{{title}}", pj["title"]).replace("{{id}}", pj["id"]).replace("{{genre}}", pj["genre"])
           .replace("{{format}}", pj.get("format", "vertical")).replace("{{video}}", str(video.relative_to(REPO_ROOT)))
           .replace("{{draft}}", "YA (bukan hasil akhir)" if draft else "tidak")
           .replace("{{duration}}", f"{sb.get('total_duration', 0):.2f}")
           .replace("{{stages}}", stages).replace("{{qc}}", qcs).replace("{{storyboard}}", rows)
           .replace("{{research}}", src).replace("{{date}}", time.strftime("%Y-%m-%d %H:%M")))
    out = build / "production_report.md"
    out.write_text(rep)
    return out


def new_project(pid: str, title: str, genre: str, fmt: str = "vertical") -> Path:
    g = genres()["genres"]
    if genre not in g:
        raise SystemExit(f"genre '{genre}' tidak dikenal: {', '.join(g)}")
    d = REPO_ROOT / "projects" / pid
    if (d / "project.yaml").exists():
        raise SystemExit(f"proyek {pid} sudah ada")
    d.mkdir(parents=True, exist_ok=True)
    tpl = (SKILL_DIR / "templates" / "project.yaml").read_text()
    env = g[genre]["envs"]
    txt = (tpl.replace("{{id}}", pid).replace("{{title}}", title).replace("{{genre}}", genre).replace("{{format}}", fmt)
           .replace("{{mood}}", g[genre].get("mood", "dark")).replace("{{env1}}", env[0])
           .replace("{{env2}}", env[min(1, len(env) - 1)]).replace("{{env3}}", env[min(2, len(env) - 1)]))
    (d / "project.yaml").write_text(txt)
    return d / "project.yaml"


def main():
    ap = argparse.ArgumentParser(description="RUANG GENESIS — produksi satu perintah")
    ap.add_argument("project", nargs="?")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default=None, help="tahap dipisah koma, mis. validate atau idea,research")
    ap.add_argument("--from", dest="from_stage", choices=STAGES, default=None)
    ap.add_argument("--detect", default=None, help="deteksi genre dari teks perintah")
    ap.add_argument("--new", default=None, help="buat proyek baru dari template (id)")
    ap.add_argument("--title", default="Judul Proyek")
    ap.add_argument("--genre", default=None)
    ap.add_argument("--format", default="vertical", choices=["vertical", "horizontal", "square"])
    ap.add_argument("--list-envs", action="store_true")
    ap.add_argument("--list-chars", action="store_true")
    ap.add_argument("--list-actions", action="store_true")
    a = ap.parse_args()
    if a.list_envs:
        print("\n".join(env_registry()))
        return 0
    if a.list_actions:
        from motion_library import ALIASES, CATEGORIES
        print("dasar:", ", ".join(sorted(set(action_registry()) - set(ALIASES) - {x for v in CATEGORIES.values() for x in v})))
        for cat, acts in CATEGORIES.items():
            print(f"{cat}:", ", ".join(f"{x}/{next((k for k, v in ALIASES.items() if v == x), '')}" for x in acts))
        return 0
    if a.list_chars:
        for k, v in char_registry().items():
            print(f"{k:24s} {v.get('category', ''):14s} {v.get('name', '')}")
        return 0
    if a.detect:
        g, scores = detect_genre(a.detect)
        info = genres()["genres"][g]
        print(json.dumps({"genre": g, "label": info["label"], "factual": info.get("factual", False),
                          "religious": info.get("religious", False), "envs": info["envs"], "mood": info.get("mood"),
                          "styles": info.get("styles"), "guide": "references/mode-narasi.md " + info.get("guide", "§5.1"), "scores": scores},
                         ensure_ascii=False, indent=1))
        return 0
    if a.new:
        genre = a.genre or detect_genre(a.title)[0]
        p = new_project(a.new, a.title, genre, a.format)
        print(p)
        return 0
    if not a.project:
        ap.error("butuh path project.yaml")
    only = set(a.only.split(",")) if a.only else None
    if only == {"validate"}:
        project = load_yaml(Path(a.project))
        errs, warns = validate_project(project, Path(a.project).resolve().parent)
        for w in warns:
            print("PERINGATAN:", w)
        for e in errs:
            print("GALAT:", e)
        print("VALID" if not errs else "TIDAK VALID")
        return 0 if not errs else 2
    rc = produce(Path(a.project), a.draft, a.force, only, a.from_stage)
    print("PRODUKSI:", "SELESAI" if rc == 0 else f"BERHENTI (kode {rc}) — perbaiki penyebab di atas lalu jalankan ulang; "
                                                    "tahap yang sudah selesai tidak diulang")
    return rc


if __name__ == "__main__":
    sys.exit(main())
