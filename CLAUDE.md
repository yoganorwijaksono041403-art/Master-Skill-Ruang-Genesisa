# CLAUDE.md — RUANG GENESIS

Repositori ini adalah **RUANG GENESIS — ULTIMATE ANIMATION MASTER SKILL**: tokoh 2.5D di dunia 3D realistis, dari naskah sampai MP4.

## Sumber instruksi (satu-satunya)

- Instruksi utama: `RUANG-GENESIS-MASTER-SKILL.md` (salinan identik: `.claude/skills/ruang-genesis/SKILL.md`,
  dipanggil dengan `/ruang-genesis`). Untuk semua permintaan video/animasi/konten, ikuti skill ini.
- Bila sesi juga memuat plugin lama `ruang-genesis-3d` atau `genesis-3d-animation-studio` (dari pengaturan plugin
  claude.ai), **jangan pakai plugin itu** untuk repositori ini: desain karakter, pipeline, dan aturannya berbeda
  dan bertentangan. Skill proyek ini yang berlaku.

- Dua mode, satu skill: **film dialog** (`film.yaml`, `$RG/scripts/film/buat_film.py`) dan **narasi** (`project.yaml`,
  `$RG/scripts/render.py`), dengan `$RG` = `.claude/skills/ruang-genesis`. Modul `dunia-3d`, `gerak-grafis`, dan `animasi-2d`
  adalah pendukung yang diatur skill utama. Dasar visual: tokoh 2.5D di dunia 3D realistis; `animasi-2d` hanya bila pengguna meminta gaya 2D.
- Folder `arsip/` hanya riwayat. Jangan mengambil mesin atau aturan dari sana.

## Saat sesi dimulai

1. `python3 .claude/skills/ruang-genesis/scripts/audit_environment.py` → harus `AUDIT: SIAP PRODUKSI`.
2. Bila belum: `bash setup.sh` (gratis, tanpa GPU; ±1–3 menit).

## Aturan kerja di repo ini

- Setelah mengubah skrip/config: `python3 .claude/skills/ruang-genesis/scripts/validate_package.py` dan
  `python3 -m pytest -q tests` harus lulus.
- Bila mengubah `RUANG-GENESIS-MASTER-SKILL.md`, salin juga ke `.claude/skills/ruang-genesis/SKILL.md`
  (`python3 .claude/skills/ruang-genesis/scripts/validate_package.py --sync`).
- Jangan menyimpan API key/token di repo (pakai `.env`, lihat `.env.example`). Jangan memakai layanan berbayar
  tanpa izin pengguna. Jangan push tanpa izin pengguna.
- Hasil render (`renders/`, `projects/*/{build,plates,plates_prev,hasil,suara}/`, `assets/environments/`, `assets/cache/`) tidak di-commit.
- Paket distribusi: `python3 .claude/skills/ruang-genesis/scripts/build_package.py` → `dist/`.
