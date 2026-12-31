"""Registri, deteksi genre, validator, kebijakan konten, template, dan auto_project (tanpa render)."""
import copy
import subprocess
import sys

import pytest
import yaml

from conftest import REPO, SCRIPTS

import render  # noqa: E402

EXAMPLE = REPO / "projects" / "uji-e2e" / "project.yaml"


def test_registry_counts():
    assert len(render.env_registry()) >= 67
    assert len(render.char_registry()) >= 190
    assert len(render.action_registry()) >= 360
    assert len(render.expression_registry()) >= 64


@pytest.mark.parametrize("env", ["meeting_room", "shipyard", "construction_site", "don_study", "courtroom",
                                 "factory_floor", "pasar_tradisional", "trading_room", "islamic_library"])
def test_required_environments_registered(env):
    assert env in render.env_registry()


REQUIRED_GENRES = {
    "Buat animasi tentang psikologi kecemasan": "psychology",
    "Strategi catur jangka panjang": "strategy",
    "Bagaimana kekuasaan bekerja": "power",
    "Cara membangun pengaruh": "influence",
    "Taktik manipulasi psikologis": "manipulation",
    "Investasi saham untuk pemula": "finance",
    "Model bisnis startup": "business",
    "Inflasi dan ekonomi rakyat": "economics",
    "Pemilu dan parlemen": "politics",
    "Sejarah dunia kerajaan Romawi": "world_history",
    "Sejarah perang Mongol": "warfare_history",
    "Sejarah Islam masa keemasan Baghdad": "islamic_history",
    "Kisah Nabi Yusuf": "prophets_stories",
    "Motivasi bangun pagi": "motivation",
    "Edukasi tentang fotosintesis untuk pelajar": "education",
    "Promosi buku baru saya": "book_marketing",
    "Buat video penjualan untuk closing lebih banyak": "product_marketing",
    "Video realitas masyarakat tentang ojol": "real_life_society",
}


@pytest.mark.parametrize("text,genre", REQUIRED_GENRES.items())
def test_genre_detection(text, genre):
    assert render.detect_genre(text)[0] == genre


def test_ambiguous_strategy_negotiation():
    # "negosiasi" adalah kata kunci persuasi -> influence; keduanya memakai panduan & lingkungan yang sama
    assert render.detect_genre("Strategi memenangkan negosiasi")[0] in ("strategy", "influence")


def test_storytelling_genre_exists():
    g = render.genres()["genres"]
    for k in ("storytelling", "commercial_advertising", "product_marketing", "book_marketing"):
        assert k in g


def _example():
    return yaml.safe_load(EXAMPLE.read_text())


def test_example_project_valid():
    errors, _ = render.validate_project(_example(), EXAMPLE.parent)
    assert errors == []


def test_weapons_rejected_outside_history_and_allowed_in_war():
    p = _example()
    p["project"]["genre"] = "power"
    c = p["segments"][0]["shot"]["cast"][0]
    c["action"], c["params"] = "shoot", {"prop_R": "pistol"}
    errors, _ = render.validate_project(p)
    assert any("senjata" in e for e in errors)
    p["project"]["genre"] = "warfare_history"
    errors, _ = render.validate_project(p)
    assert not any("senjata" in e for e in errors)


def test_alcohol_rejected():
    p = _example()
    p["segments"][1]["shot"].setdefault("overlay", []).append({"type": "kinetic", "text": "Segelas whiskey",
                                                                "at_word": "tahu"})
    errors, _ = render.validate_project(p)
    assert any("alkohol" in e for e in errors)


def test_prophet_character_rejected():
    chars = render.char_registry()
    assert not [k for k, v in chars.items() if "nabi" in (k + str(v.get("name", ""))).lower()
                or "rasul" in (k + str(v.get("name", ""))).lower()]


def test_weapon_actions_exist():
    assert render.WEAPON_ACTIONS <= render.action_registry()


def test_new_project_template_valid_and_no_music(tmp_path, monkeypatch):
    monkeypatch.setattr(render, "REPO_ROOT", tmp_path)
    path = render.new_project("uji-template", "Uji Template Proyek", "power", "vertical")
    proj = yaml.safe_load(path.read_text())
    assert proj["project"]["music"] == {"enabled": False}
    errors, _ = render.validate_project(proj, path.parent)
    assert errors == []


@pytest.mark.parametrize("line,env", [
    ("Para direksi berkumpul di ruang rapat untuk mengambil keputusan.", "meeting_room"),
    ("Di galangan kapal, sebuah kapal tanker baru sedang dibangun.", "shipyard"),
    ("Mandor proyek konstruksi memeriksa pembangunan gedung.", "construction_site"),
])
def test_auto_project_picks_environment_from_script(tmp_path, line, env):
    txt = tmp_path / "naskah.txt"
    txt.write_text(line + "\nItulah sebabnya kita harus memahami prosesnya.\n")
    import auto_project
    proj, _ = auto_project.build_project("uji-ctx", "Uji Konteks Lingkungan", txt.read_text(), "business", None,
                                         "vertical", "auto", None, "", None)
    assert proj["segments"][0]["shot"]["env"] == env
    assert proj["project"]["music"] == {"enabled": False}


def test_detect_cli_runs():
    out = subprocess.run([sys.executable, str(SCRIPTS / "render.py"), "--detect", "Sejarah perang Mongol"],
                         capture_output=True, text=True, check=True).stdout
    assert "warfare_history" in out and "mode-narasi.md" in out


def test_package_validator_passes():
    r = subprocess.run([sys.executable, str(SCRIPTS / "validate_package.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_master_and_skill_identical():
    assert (REPO / "RUANG-GENESIS-MASTER-SKILL.md").read_bytes() == \
           (REPO / ".claude/skills/ruang-genesis/SKILL.md").read_bytes()
