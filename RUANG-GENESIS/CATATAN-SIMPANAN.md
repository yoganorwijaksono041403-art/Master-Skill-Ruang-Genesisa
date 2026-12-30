# Simpanan mesin & skill RUANG GENESIS (30-12-2026)

Folder ini berisi salinan lengkap mesin produksi yang dipakai di sesi kerja:
- `.claude/skills/ruang-genesis/` — skill utama: `SKILL.md`, rig karakter (`scripts/character.py`, `scripts/animate.py`), Character Bible (`references/characters.yaml`, termasuk desain tokoh v4 yang disetujui), pipeline render, QC, dan pustaka Blender (`scripts/blender/envkit.py`).
- `film/` — skrip semua film: kafe "Ternyata yang Paling Sederhana" (`projek-sederhana/`, termasuk `mobil_glb.py`), revisi "Umur 20-an" (`_rg_u20/`, salinan skill terpisah supaya film itu tidak berubah desain), preview desain tokoh, audit.
- `tests/` — 840 pengujian (lulus).
- `RUANG-GENESIS-MASTER-SKILL.md`, `CLAUDE.md`, `setup.sh`, `requirements*.txt`.

Sengaja TIDAK disimpan (besar dan bisa dibuat ulang):
- `.venv-blender/` (920 MB) → jalankan `bash setup.sh`.
- `assets/cache/` (1,1 GB, tekstur & HDRI Poly Haven CC0) → diunduh ulang otomatis saat render.
- Hasil render, plate, urutan frame, berkas `.mp4`/`.wav`, berkas di atas 3 MB.
- Model mobil "Car Concept" (11 MB, CC-BY-4.0) → `curl -L -o CarConcept.glb https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb`, lalu sesuaikan `GLB` di `film/projek-sederhana/mobil_glb.py`.

Tertunda karena butuh akses akun pengguna: unduhan model mobil dari Sketchfab (BMW M3 G80, Innova, Avanza berlisensi CC-BY sudah ditemukan) memerlukan token API Sketchfab milik pengguna, disimpan sebagai Network secret untuk `api.sketchfab.com` (header Authorization, awalan `Token`).
