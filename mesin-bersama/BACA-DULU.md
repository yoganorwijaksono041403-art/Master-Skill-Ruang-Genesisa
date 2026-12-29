# Mesin bersama ketiga film

1. Unzip paket RUANG-GENESIS dan jalankan `setup.sh`-nya (Blender 4.5 + font).
2. Salin `character.py` dan `animate.py` ke `.claude/skills/ruang-genesis/scripts/`, `characters.yaml` ke `references/`, `Cinzel-Bold-Bersih.ttf` ke `assets/fonts/`, `musik_film.py` ke `projects/`.
3. Salin tiap `projek-<nama>` ke `projects/<nama>` (`projek-laki-laki` menjadi `projects/laki-laki`, dan seterusnya).
4. Render set: `python sets.py all` (python Blender), lalu `props.py`. Untuk EP1 juga `garis.py`, `luar3d.py mobil`, `luar3d.py latar`, `luar3d.py dalam`, `edc3d.py`.
5. EP1: `bash seg4.sh`, lalu `python3 audio1.py`. Film lain: `bash seg.sh`, lalu `python3 audio.py`.

Paket sistem: `fluidsynth` + `FluidR3_GM.sf2`; pip: `opencv-python-headless scipy librosa soundfile mido`.

## Karakter (29 Desember 2026)

- `gaya_pria.py`, `rambut.py`, `assets-rambut/`: rambut helai 3D (two block, quiff, comma, slick back, undercut, messy, versi topi), kacamata, busana. Asalnya dari sesi "Bertahun-Tahun Bersamamu"; di sini ditambah jari, pewarna rambut (`rambut_warna`), dan empat tokoh pendukung.
- `karakter-sahabat.yaml`: Riki, Dimas, Raka, Risky, Andre, Barista, Mentor, Relasi, Pengunjung 1 dan 2. GENESIS tidak ada di sana karena desainnya tetap `fg_genesis`.
- Salin `gaya_pria.py` dan `rambut.py` ke `scripts/`, `assets-rambut/` ke folder skill, yaml ke `references/`, lalu jalankan `pytest tests/test_gaya_pria.py`.
- Preview: `python projek-umur20/preview_tokoh.py lembar|baris|video`.
