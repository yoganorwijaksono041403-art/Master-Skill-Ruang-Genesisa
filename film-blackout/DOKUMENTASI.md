# BLACKOUT Part 1 - cara membuat ulang

| Tahap | Berkas | Perintah |
|---|---|---|
| Naskah & jeda | `naskah.py`, `waktu.py` | `python3 waktu.py` |
| Suara | `suara.py` | `python3 suara.py` |
| Tekstur layar | `tekstur.py` | `python3 tekstur.py` |
| Set 3D & kamera | `set_bo.py`, `view_bo.py`, `plat_bo.py` | `python plat_bo.py semua 24 1080` (Blender/bpy) |
| Kedatangan M3 | `urutan_m3.py` | `python urutan_m3.py 1/1 720 10` |
| Pementasan | `daftar_shot.py` | `python3 episode.py --daftar` |
| Render | `episode.py` | `python3 episode.py --bagian 1/4` (checkpoint per shot) |
| Tata suara | `suara_film.py` | `python3 suara_film.py` |
| Ekspor, subtitle, QC | `ekspor.sh`, `srt.py`, `qc.py` | `bash ekspor.sh`; `python3 qc.py film.mp4` |
| Tes | `../tests` | `python3 -m pytest ../tests` |

Tokoh digambar mesin 2.5D RUANG GENESIS yang sama dengan `film-the-fake-rich/engine/mesin25d`. Plat dan video per shot terlalu besar untuk GitHub dan dibuat ulang dengan perintah di atas.
