# RUANG GENESIS — Autonomous Universal 2.5D Animation Studio

**BACA LEBIH DALAM. LIHAT LEBIH JAUH.**

Studio produksi animasi 2.5D otomatis untuk Claude Code. Berikan narasi atau ide → Claude meriset, menulis
naskah, menyusun storyboard, memilih karakter & lingkungan, menganimasikan, mengisi suara, subtitle, efek suara,
mengedit, menjalankan QC, dan merender **MP4 1080×1920 30 fps** yang siap diunggah.

- Karakter: **RUANG GENESIS Elite Stickman** — Sang Don (narator) + 196 karakter (profesi, keluarga, sejarah,
  militer per peradaban) · 360 gerak · 64 ekspresi
- 67 lingkungan 3D (Blender Cycles, aset CC0) + parallax, kamera 2.5D, motion graphics, partikel, transisi
- 28 genre adaptif (psikologi → sejarah Islam → iklan produk) · riset bersumber untuk genre faktual
- Pengenalan tokoh otomatis untuk semua jenis narasi (profesi, nama + gelar, bangsa/peradaban, orang pertama,
  dialog) → adegan satu/banyak karakter yang berinteraksi, narator hanya saat dibutuhkan
- Gratis & open source · tanpa GPU · layanan berbayar hanya dengan izin Anda

## Mulai

```bash
bash setup.sh                    # sekali per mesin/kontainer → "AUDIT: SIAP PRODUKSI"
```
Lalu di Claude Code: `/ruang-genesis <narasi atau ide>`

| Dokumen | Isi |
|---|---|
| [`RUANG-GENESIS-MASTER-SKILL.md`](RUANG-GENESIS-MASTER-SKILL.md) | **Instruksi utama** (pusat kendali seluruh sistem) |
| [`documentation/instalasi.md`](documentation/instalasi.md) | instalasi di Claude Code Cloud, Linux/WSL2 |
| [`documentation/penggunaan.md`](documentation/penggunaan.md) | cara pakai, revisi, suara, HP/perangkat baru |
| [`documentation/dependensi.md`](documentation/dependensi.md) | daftar dependensi, versi, lisensi, jaringan |
| [`documentation/pemecahan-masalah.md`](documentation/pemecahan-masalah.md) | masalah umum & solusi |
| [`documentation/laporan-pengujian.md`](documentation/laporan-pengujian.md) | hasil pengujian (PASS/FAIL/BLOCKED/NOT TESTED) |
| [`documentation/laporan-audit.md`](documentation/laporan-audit.md) | audit awal, masalah, perbaikan |

## Struktur

```
RUANG-GENESIS-MASTER-SKILL.md        instruksi utama (identik dengan .claude/skills/ruang-genesis/SKILL.md)
CLAUDE.md                            aturan proyek untuk Claude Code
setup.sh · apt-packages.txt · requirements.txt · requirements-blender.txt   instalasi & manifest dependensi
.env.example                         variabel opsional (tanpa rahasia)
.claude/skills/ruang-genesis/
  SKILL.md                           skill /ruang-genesis
  config/   schemas/   templates/    konfigurasi, skema JSON, template proyek & laporan
  references/                        Character Bible, 196 karakter (YAML), 67 lingkungan, identitas visual, 36 gambar referensi
  scripts/                           mesin produksi (Python) + scripts/blender/ (lingkungan 3D)
tests/                               uji otomatis (pytest) + referensi kunci desain
documentation/                       panduan & laporan
assets/fonts/                        font brand (SIL OFL)
projects/uji-e2e/project.yaml        contoh proyek yang sudah diuji end-to-end
.github/workflows/validate.yml       CI: validasi paket + uji cepat
backup/                              ZIP asli pengguna + checksum
```

Dibuat ulang saat dipakai (tidak di-commit): `.venv-blender/`, `assets/cache/`, `assets/environments/`,
`projects/*/build/`, `renders/`, `logs/`.

## Uji

```bash
python3 .claude/skills/ruang-genesis/scripts/validate_package.py   # struktur, Markdown, YAML, JSON, Python, referensi, rahasia
python3 -m pytest -q tests                                          # registri, validator, kebijakan konten, karakter, gerak, kunci desain
```
