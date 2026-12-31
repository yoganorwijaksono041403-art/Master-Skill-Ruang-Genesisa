#!/usr/bin/env python3
"""RUANG GENESIS — validasi integritas paket (tanpa render, tanpa jaringan, ±5 dtk).

  python3 .claude/skills/ruang-genesis/scripts/validate_package.py [--sync] [--json out.json]

Memeriksa: struktur direktori wajib · Markdown (tidak kosong, frontmatter skill, blok kode seimbang, tautan &
path lokal yang dirujuk ada) · YAML · JSON · sintaks semua Python · master skill == SKILL.md · konsistensi
registri (lingkungan di genres/context/katalog, aksi senjata) · rahasia/API key · file kosong/placeholder.
--sync menyalin RUANG-GENESIS-MASTER-SKILL.md ke SKILL.md sebelum memeriksa.
Kode keluar 0 hanya bila tidak ada FAIL.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import REPO_ROOT, SKILL_DIR  # noqa: E402

import yaml  # noqa: E402

MASTER = REPO_ROOT / "RUANG-GENESIS-MASTER-SKILL.md"
SKILL_MD = SKILL_DIR / "SKILL.md"
SKIP_DIRS = {".git", ".venv-blender", "__pycache__", ".pytest_cache", "assets/cache", "assets/environments", "renders",
             "logs", "dist", "backup", "arsip", "episode-bertahun-tahun-bersamamu"}

REQUIRED = [
    "RUANG-GENESIS-MASTER-SKILL.md", "CLAUDE.md", "README.md", ".env.example", ".gitignore", "setup.sh",
    "apt-packages.txt", "requirements.txt", "requirements-blender.txt", ".github/workflows/validate.yml",
    "documentation/instalasi.md", "documentation/penggunaan.md", "documentation/dependensi.md",
    "documentation/pemecahan-masalah.md", "tests/conftest.py", "tests/test_design_lock.py", "tests/make_reference.py",
    "tests/test_characters.py", "tests/test_motion.py", "tests/test_pipeline.py", "tests/test_cast.py",
    "tests/test_motion_direction.py", ".claude/skills/ruang-genesis/scripts/motion_review.py",
    ".claude/skills/ruang-genesis/config/roles.yaml", ".claude/skills/ruang-genesis/scripts/cast_director.py",
    "assets/fonts/Cinzel-Bold.ttf", "assets/fonts/Oswald-Bold.ttf", "assets/fonts/Oswald-Medium.ttf",
    ".claude/skills/ruang-genesis/SKILL.md",
    *[f".claude/skills/ruang-genesis/config/{n}.yaml" for n in ("studio", "render", "providers", "genres", "context")],
    *[f".claude/skills/ruang-genesis/schemas/{n}.schema.json" for n in ("project", "shot", "storyboard")],
    ".claude/skills/ruang-genesis/references/characters.yaml", ".claude/skills/ruang-genesis/references/character-bible.md",
    ".claude/skills/ruang-genesis/references/environments.md", ".claude/skills/ruang-genesis/references/visual-identity.md",
    ".claude/skills/ruang-genesis/scripts/render.py", ".claude/skills/ruang-genesis/scripts/blender/render_env.py",
    *[f".claude/skills/ruang-genesis/references/{n}.md" for n in ("film-mode", "mode-narasi", "kualitas", "pemecahan-masalah", "teknologi", "evolusi")],
    *[f".claude/skills/ruang-genesis/scripts/film/{n}.py" for n in ("buat_film", "naskah", "adegan", "akting", "mesin", "suara", "suasana",
                                                                    "plat", "layar", "qc_film", "jalur", "sfx_dasar")],
    ".claude/skills/ruang-genesis/scripts/fonem.py", ".claude/skills/ruang-genesis/scripts/pratinjau_tokoh.py",
    ".claude/skills/ruang-genesis/references/karakter-sahabat.yaml", ".claude/skills/ruang-genesis/config/suara-tokoh.yaml",
    *[f".claude/skills/ruang-genesis/config/{n}.yaml" for n in ("kemampuan", "modul", "bahasa_genre", "merek")], ".claude/skills/ruang-genesis/scripts/studio.py", "tests/test_studio.py",
    *[f".claude/skills/{n}/SKILL.md" for n in ("dunia-3d", "gerak-grafis", "animasi-2d")], ".claude/skills/ruang-genesis/scripts/film/dunia_film.py",
    ".claude/skills/ruang-genesis/templates/film.yaml", "projects/uji-film/film.yaml", "tests/test_film.py",
]

SECRET_PATTERNS = [
    (r"sk-[A-Za-z0-9_\-]{20,}", "kunci bergaya sk-…"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"gh[pousr]_[A-Za-z0-9]{30,}", "token GitHub"),
    (r"xox[abpr]-[A-Za-z0-9\-]{10,}", "token Slack"),
    (r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----", "kunci privat"),
    (r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]", "nilai rahasia di config"),
]

RESULTS: list[dict] = []


def add(area, status, detail=""):
    RESULTS.append({"area": area, "status": status, "detail": detail})


def files(*exts):
    out = []
    for p in REPO_ROOT.rglob("*"):
        rel = p.relative_to(REPO_ROOT).as_posix()
        if any(rel == d or rel.startswith(d + "/") or f"/{d}/" in f"/{rel}" for d in SKIP_DIRS):
            continue
        if rel.startswith("projects/") and any(f"/{q}/" in rel for q in ("build", "plates", "plates_prev", "hasil", "suara", "rekaman")):
            continue
        if p.is_file() and (not exts or p.suffix.lower() in exts):
            out.append(p)
    return sorted(out)


def check_structure():
    miss = [r for r in REQUIRED if not (REPO_ROOT / r).exists()]
    add("struktur direktori", "FAIL" if miss else "PASS", f"hilang: {miss}" if miss else f"{len(REQUIRED)} berkas wajib ada")
    empty = [p.relative_to(REPO_ROOT).as_posix() for p in files() if p.stat().st_size == 0 and p.name != "__init__.py"]
    add("berkas kosong", "FAIL" if empty else "PASS", str(empty) if empty else "tidak ada")


PATH_RE = re.compile(r"`((?:\$RG/|\.claude/|documentation/|tests/|scripts/|config/|schemas/|templates/|references/|assets/fonts/)"
                     r"[A-Za-z0-9_./\-]+\.(?:md|py|yaml|yml|json|sh|txt|ttf|png))`")
LINK_RE = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def _resolve(ref: str, md: Path) -> bool:
    ref = ref.replace("$RG/", ".claude/skills/ruang-genesis/")
    for base in (md.parent, REPO_ROOT, SKILL_DIR, SKILL_DIR / "scripts"):
        if (base / ref).exists():
            return True
    return False


def check_markdown():
    bad, broken = [], []
    mds = files(".md")
    for md in mds:
        t = md.read_text(encoding="utf-8")
        rel = md.relative_to(REPO_ROOT).as_posix()
        if not t.strip():
            bad.append(f"{rel}: kosong")
        if t.count("```") % 2:
            bad.append(f"{rel}: blok kode ``` tidak seimbang")
        for ref in LINK_RE.findall(t):
            if ref.startswith(("http://", "https://", "mailto:")):
                continue
            if not _resolve(ref, md):
                broken.append(f"{rel} -> {ref}")
        for ref in PATH_RE.findall(t):
            if "<" in ref or "*" in ref:
                continue
            if not _resolve(ref, md):
                broken.append(f"{rel} -> {ref}")
    for p in (MASTER, SKILL_MD):
        t = p.read_text(encoding="utf-8") if p.exists() else ""
        m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
        fm = yaml.safe_load(m.group(1)) if m else {}
        if not (fm and fm.get("name") == "ruang-genesis" and len(str(fm.get("description", ""))) > 50):
            bad.append(f"{p.name}: frontmatter skill (name: ruang-genesis + description) tidak valid")
    add("Markdown", "FAIL" if bad else "PASS", "; ".join(bad) if bad else f"{len(mds)} berkas")
    add("referensi berkas di dokumen", "FAIL" if broken else "PASS",
        "; ".join(sorted(set(broken))) if broken else "semua tautan & path lokal ditemukan")


def check_yaml_json():
    bad = []
    ys = files(".yaml", ".yml")
    for p in ys:
        try:
            t = p.read_text(encoding="utf-8")
            if "{{" in t:                       # template: isi placeholder {{nama}} dulu, baru diurai
                t = re.sub(r"\{\{(\w+)\}\}", lambda m: f"x_{m.group(1)}", t)
            yaml.safe_load(t)
        except Exception as e:  # noqa: BLE001
            bad.append(f"{p.relative_to(REPO_ROOT)}: {e}")
    add("YAML", "FAIL" if bad else "PASS", "; ".join(bad) if bad else f"{len(ys)} berkas valid")
    bad = []
    js = files(".json")
    for p in js:
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            bad.append(f"{p.relative_to(REPO_ROOT)}: {e}")
    add("JSON", "FAIL" if bad else "PASS", "; ".join(bad) if bad else f"{len(js)} berkas valid")


def check_python():
    bad = []
    ps = files(".py")
    for p in ps:
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        except SyntaxError as e:
            bad.append(f"{p.relative_to(REPO_ROOT)}:{e.lineno}: {e.msg}")
    add("sintaks Python", "FAIL" if bad else "PASS", "; ".join(bad) if bad else f"{len(ps)} skrip")


def check_master(sync: bool):
    if sync and MASTER.exists():
        shutil.copyfile(MASTER, SKILL_MD)
    same = MASTER.exists() and SKILL_MD.exists() and MASTER.read_bytes() == SKILL_MD.read_bytes()
    add("master skill == SKILL.md", "PASS" if same else "FAIL",
        "identik" if same else "berbeda — jalankan dengan --sync setelah mengedit master")


def check_registry():
    sys.path.insert(0, str(SKILL_DIR / "scripts"))
    import render  # noqa: E402
    from animate import ACTIONS  # noqa: E402
    envs = set(render.env_registry())
    g = yaml.safe_load((SKILL_DIR / "config" / "genres.yaml").read_text())["genres"]
    ctx = yaml.safe_load((SKILL_DIR / "config" / "context.yaml").read_text())
    problems = []
    for k, v in g.items():
        for e in v.get("envs", []):
            if e not in envs:
                problems.append(f"genres.{k}: lingkungan '{e}' tidak ada")
    for sect in ("env_keywords",):
        if isinstance(ctx.get(sect), dict):
            for e in ctx[sect]:
                if e not in envs:
                    problems.append(f"context.{sect}: lingkungan '{e}' tidak ada")
    cat = (SKILL_DIR / "references" / "environments.md").read_text()
    undocumented = sorted(e for e in envs if f"| {e} |" not in cat)
    if undocumented:
        problems.append(f"lingkungan tanpa entri di references/environments.md: {undocumented}")
    # roles.yaml (Character Recognition): semua karakter, aksi, ekspresi, lingkungan yang dirujuk harus ada
    rl = yaml.safe_load((SKILL_DIR / "config" / "roles.yaml").read_text())
    chars = set(render.char_registry())
    from character import EXPRESSIONS
    for rid, d in rl["roles"].items():
        for c in (d.get("chars") or []) + (d.get("female") or []) + \
                [x for v in (d.get("genre_chars") or {}).values() for x in v]:
            if c not in chars:
                problems.append(f"roles.{rid}: karakter '{c}' tidak ada")
        for a_ in d.get("activities") or []:
            if a_ not in ACTIONS:
                problems.append(f"roles.{rid}: aksi '{a_}' tidak ada")
        if d.get("expression") and d["expression"] not in EXPRESSIONS:
            problems.append(f"roles.{rid}: ekspresi '{d['expression']}' tidak ada")
    for it in rl.get("interactions") or []:
        for k in ("a", "b"):
            if it[k] not in ACTIONS:
                problems.append(f"roles.interactions: aksi '{it[k]}' tidak ada")
    for a_ in rl.get("activities") or []:
        if a_["action"] not in ACTIONS:
            problems.append(f"roles.activities: aksi '{a_['action']}' tidak ada")
    for w, e in (rl.get("emotions") or {}).items():
        if e not in EXPRESSIONS:
            problems.append(f"roles.emotions.{w}: ekspresi '{e}' tidak ada")
    for d in rl.get("domains") or []:
        problems += [f"roles.domains: karakter '{c}' tidak ada" for c in d["chars"] if c not in chars]
        if d.get("action") and d["action"] not in ACTIONS:
            problems.append(f"roles.domains: aksi '{d['action']}' tidak ada")
    for env, role in (rl.get("env_roles") or {}).items():
        if env not in envs or role not in rl["roles"]:
            problems.append(f"roles.env_roles: {env} -> {role} tidak valid")
    for t_, d in (rl.get("titles") or {}).items():
        if d.get("role") and d["role"] not in rl["roles"]:
            problems.append(f"roles.titles.{t_}: peran '{d['role']}' tidak ada")
    for k in ("person_pool_m", "person_pool_f"):
        problems += [f"roles.{k}: karakter '{c}' tidak ada" for c in rl.get(k) or [] if c not in chars]
    for a_, cs in (rl.get("peoples") or {}).items():
        problems += [f"roles.peoples.{a_}: karakter '{c}' tidak ada" for c in cs if c not in chars]
    civs = {v.get("civ") for v in render.char_registry().values()}
    problems += [f"roles.civ_aliases.{a_}: civ '{c}' tidak ada" for a_, c in (rl.get("civ_aliases") or {}).items()
                 if c not in civs]
    unknown = sorted(render.WEAPON_ACTIONS - set(ACTIONS))
    if unknown:
        problems.append(f"WEAPON_ACTIONS tidak dikenal: {unknown}")
    add("konsistensi registri", "FAIL" if problems else "PASS",
        "; ".join(problems) if problems else f"{len(envs)} lingkungan, {len(g)} genre, {len(ACTIONS)} aksi, "
        f"{len(rl['roles'])} peran, {len(render.char_registry())} karakter")


def check_secrets():
    hits = []
    for p in files(".py", ".md", ".yaml", ".yml", ".json", ".sh", ".txt", ".example", ""):
        if p.suffix.lower() in (".png", ".jpg", ".webp", ".ttf", ".zip", ".mp4", ".wav"):
            continue
        try:
            t = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for rx, what in SECRET_PATTERNS:
            if re.search(rx, t):
                hits.append(f"{p.relative_to(REPO_ROOT)}: {what}")
    if (REPO_ROOT / ".env").exists():
        gi = (REPO_ROOT / ".gitignore").read_text()
        if not re.search(r"^\.env$", gi, re.M):
            hits.append(".env ada tetapi tidak diabaikan .gitignore")
    add("rahasia/API key", "FAIL" if hits else "PASS", "; ".join(hits) if hits else "tidak ditemukan")


def check_placeholders():
    hits = []
    for p in files(".py", ".md", ".yaml", ".json"):
        if p.name == "validate_package.py" or "documentation/laporan" in p.as_posix():
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
        for rx in (r"\bTODO\b", r"\bFIXME\b", r"belum_diimplementasikan", r"lorem ipsum", r"\bTBD\b"):
            if re.search(rx, t, re.I):
                hits.append(f"{p.relative_to(REPO_ROOT)}: {rx}")
    add("placeholder/konsep belum jadi", "FAIL" if hits else "PASS", "; ".join(hits) if hits else "tidak ada")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sync", action="store_true", help="salin master ke SKILL.md dulu")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    check_master(a.sync)
    check_structure()
    check_markdown()
    check_yaml_json()
    check_python()
    check_registry()
    check_secrets()
    check_placeholders()
    w = max(len(r["area"]) for r in RESULTS)
    for r in RESULTS:
        print(f"  [{r['status']:4s}] {r['area']:{w}s}  {r['detail']}")
    ok = all(r["status"] == "PASS" for r in RESULTS)
    print("VALIDASI PAKET:", "LULUS" if ok else "GAGAL")
    if a.json:
        Path(a.json).write_text(json.dumps({"ok": ok, "results": RESULTS}, indent=1, ensure_ascii=False))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
