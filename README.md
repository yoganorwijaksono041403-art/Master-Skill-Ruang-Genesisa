# RUANG GENESIS — ULTIMATE ANIMATION MASTER SKILL

**Membedah sisi tersembunyi manusia & dunia.**

Satu skill Claude Code untuk membuat film dan video RUANG GENESIS: tokoh stickman 2.5D di dunia 3D realistis, dari
naskah sampai **MP4 1080×1920 30 fps** yang diperiksa. Gratis dan tanpa GPU; layanan berbayar hanya dengan izin Anda.

## Mulai

```bash
bash setup.sh      # sekali per mesin; berakhir "AUDIT: SIAP PRODUKSI"
```

Lalu di Claude Code: `/ruang-genesis <naskah, narasi, atau ide>`

## Satu pusat, dua cara berkarya

- **Mode A, signature (bawaan):** tokoh stickman 2.5D di dunia 3D realistis.
- **Mode B, universal:** motion graphics, produk, industri, sains, dan bentuk lain bila brief memintanya; tegak, mendatar, atau persegi.

```bash
python3 .claude/skills/ruang-genesis/scripts/studio.py rencana "film pendek Genesis dan Raka di kafe, 40 detik"
python3 .claude/skills/ruang-genesis/scripts/studio.py kemampuan     # yang teruji, yang belum, dan buktinya
```

Modul: `ruang-genesis` (pusat) · `dunia-3d` · `gerak-grafis` · `animasi-2d` (hanya bila diminta).

## Dua mesin utama

| Mode | Untuk | Contoh yang sudah diuji |
|---|---|---|
| **Film** | dialog antartokoh: Genesis, Dimas, Raka, Riki, Andre, Risky, Clara | `projects/selamat-tinggal-2026/film.yaml`, `projects/uji-film/film.yaml` |
| **Narasi** | satu suara bertutur: psikologi, bisnis, sejarah, iklan, edukasi (28 genre) | `projects/uji-e2e/project.yaml` |

## Dokumen

| Berkas | Isi |
|---|---|
| [`RUANG-GENESIS-MASTER-SKILL.md`](RUANG-GENESIS-MASTER-SKILL.md) | instruksi utama: aturan terkunci, standar, alur |
| [Mode film](.claude/skills/ruang-genesis/references/film-mode.md) · [Mode narasi](.claude/skills/ruang-genesis/references/mode-narasi.md) | cara menulis berkas proyek |
| [Standar mutu](.claude/skills/ruang-genesis/references/kualitas.md) | rubrik, hasil uji, status teruji/eksperimental |
| [Pemecahan masalah](.claude/skills/ruang-genesis/references/pemecahan-masalah.md) | cacat yang pernah terjadi dan obatnya |
| [Evolusi](.claude/skills/ruang-genesis/references/evolusi.md) | asal kemampuan, konflik yang diselesaikan, yang tidak ikut |
| [Teknologi & lisensi](.claude/skills/ruang-genesis/references/teknologi.md) | kredit wajib dan catatan monetisasi |
| [Instalasi](documentation/instalasi.md) · [Penggunaan](documentation/penggunaan.md) · [Dependensi](documentation/dependensi.md) | panduan alat |

## Struktur

```
RUANG-GENESIS-MASTER-SKILL.md     identik dengan .claude/skills/ruang-genesis/SKILL.md
.claude/skills/ruang-genesis/
  scripts/                        mesin tokoh, mode narasi, QC
  scripts/film/                   mode film · scripts/film/set/ = set 3D & mobil
  scripts/blender/                72 lingkungan 3D
  references/ config/ templates/ schemas/ assets-rambut/ assets-film/
projects/                         contoh uji
episode-bertahun-tahun-bersamamu/ sumber film jadi (acuan mutu)
arsip/                            riwayat; tidak dipakai
tests/  documentation/  assets/fonts/
```

## Uji

```bash
python3 .claude/skills/ruang-genesis/scripts/validate_package.py
python3 -m pytest -q tests
python3 .claude/skills/ruang-genesis/scripts/build_package.py      # ZIP dan PDF di dist/
python3 .claude/skills/ruang-genesis/scripts/build_pdf.py          # hanya buku PDF
```
