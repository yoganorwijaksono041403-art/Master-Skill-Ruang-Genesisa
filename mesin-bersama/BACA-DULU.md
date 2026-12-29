# Mesin bersama ketiga film

1. Unzip paket RUANG-GENESIS dan jalankan `setup.sh`-nya (Blender 4.5 + font).
2. Salin `character.py` dan `animate.py` ke `.claude/skills/ruang-genesis/scripts/`, `characters.yaml` ke `references/`, `Cinzel-Bold-Bersih.ttf` ke `assets/fonts/`, `musik_film.py` ke `projects/`.
3. Salin tiap `projek-<nama>` ke `projects/<nama>` (`projek-laki-laki` menjadi `projects/laki-laki`, dan seterusnya).
4. Render set: `python sets.py all` (python Blender), lalu `props.py`. Untuk EP1 juga `garis.py`, `luar3d.py mobil`, `luar3d.py latar`, `luar3d.py dalam`, `edc3d.py`.
5. EP1: `bash seg4.sh`, lalu `python3 audio1.py`. Film lain: `bash seg.sh`, lalu `python3 audio.py`.

Paket sistem: `fluidsynth` + `FluidR3_GM.sf2`; pip: `opencv-python-headless scipy librosa soundfile mido`.
