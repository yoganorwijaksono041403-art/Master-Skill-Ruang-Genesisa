# RUANG GENESIS PRODUCTION ENGINE — edisi "THE FAKE RICH"

Tokoh **2.5D asli RUANG GENESIS** di dalam **dunia 3D (Blender Cycles)**. Tanpa GPU, tanpa layanan berbayar.

## Modul

| # | Modul | Berkas | Fungsi |
|---|---|---|---|
| 01 | Project manager | `engine/episode.py` (`S`, `--daftar`) | daftar shot, checkpoint per shot |
| 02 | Script analyzer | `engine/naskah.py`, `engine/waktu.py` | naskah kata demi kata → garis waktu per baris, kata, huruf |
| 03 | Character system | `engine/karakter.yaml`, `engine/mesin25d/character.py` | tokoh 2.5D (Character Bible episode ini) |
| 04 | Character rigging | `engine/mesin25d/animate.py` | rangka, IK lengan, pose duduk, jalan |
| 05 | Animation engine | `engine/akting.py` | bibir per huruf, tatapan, ekspresi, satu gestur per kalimat |
| 06 | Environment | `engine/set_kafe.py`, `engine/set_lain.py` | kafe + parkiran, kabin mobil, kamar, restoran, jalan malam |
| 07 | Vehicle | `engine/mobil.py` | M3, Innova Reborn, Avanza, Agya menurut lembar referensi pengguna |
| 08 | Physics | `engine/urutan.py`, `engine/plat_view.py` | putaran roda = jarak/jari-jari, suspensi, bidak catur, gelas |
| 09 | Cinematography | `engine/plat_view.py`, `engine/film.py` | sudut kamera, lensa, paralaks kedalaman |
| 10 | Lighting & rendering | `engine/plat.py`, `engine/dasar.py` | Cycles + OIDN + peta kedalaman |
| 11 | Audio | `engine/suara.py`, `engine/suara_film.py` | TTS, pilih take dengan ASR, Foley, ambience, mastering |
| 12 | Compositor | `engine/episode.py`, `engine/layar.py` | tokoh + plat + layar ponsel + subtitle + grade |
| 13 | Quality control | `engine/qc.py`, `tests/` | flicker, beku, lompatan, sinkron bibir, loudness |
| 14 | Render manager | `engine/episode.py --bagian i/n` | render paralel, lanjut setelah terhenti |
| 15 | Final export | `engine/ekspor.sh` | H.264 + AAC, SRT |

`engine/arsip_rig3d/` = percobaan tokoh rig 3D penuh. **Ditolak pengguna**, disimpan sebagai arsip (bagian ponsel & gelas 3D masih dipakai).

## Menjalankan ulang

1. `engine/unduh_aset.py` (Poly Haven) dan model mobil (lihat `LISENSI.md`), didekode dengan `engine/dekode_glb.mjs`.
2. `python3 suara.py` → `python plat.py semua` → `python urutan.py j1|j2|j3|catur`
3. `python3 episode.py --prev --kontak 12` (periksa) → `python3 episode.py --bagian 1/4` … `4/4`
4. `python3 suara_film.py` → `bash ekspor.sh` → `python3 qc.py <film.mp4>`
