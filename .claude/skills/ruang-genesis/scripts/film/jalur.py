"""Jalur bersama mode film. Proyek aktif = variabel lingkungan RG_FILM (folder proyek), jika tidak ada = folder kerja saat ini."""
import os, sys
from pathlib import Path
FILM = Path(__file__).resolve().parent; SCRIPTS = FILM.parent; SKILL = SCRIPTS.parent; RG = SKILL.parents[2]; ASET = SKILL / "assets-film"
P = Path(os.environ.get("RG_FILM") or os.getcwd()).resolve()
for _q in (FILM / "set", FILM, SCRIPTS / "blender", SCRIPTS):
    if str(_q) not in sys.path: sys.path.insert(0, str(_q))
def gambar(nama):
    """gambar proyek (<proyek>/img) didahulukan, lalu bawaan skill (assets-film/img)"""
    q = P / "img" / nama; return q if q.exists() else ASET / "img" / nama
