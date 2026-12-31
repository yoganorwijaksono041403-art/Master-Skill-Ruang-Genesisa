# Instalasi RUANG GENESIS

RUANG GENESIS berjalan di **Linux x86-64** (Claude Code Cloud, server, WSL2, atau PC Linux). Semua komponen
**gratis & open source**; **tidak butuh GPU**.

## Cara 1 — Claude Code Cloud (disarankan, bisa dari HP)

1. Simpan repo ini di GitHub (atau unggah isi ZIP final ke repo GitHub baru).
2. Buka Claude Code di web/aplikasi → pilih repo ini.
3. Environment cloud: buat environment (mis. "Ruang-Genesis-Skill") dengan **setup script**:
   ```bash
   if [ -f "<nama-folder-repo>/setup.sh" ]; then (cd "<nama-folder-repo>" && bash setup.sh); fi
   ```
   Host jaringan yang dibutuhkan (umumnya sudah diizinkan sebagai "package managers" + GitHub):
   `archive.ubuntu.com`/`security.ubuntu.com` (apt), `pypi.org`/`files.pythonhosted.org` (pip/uv),
   `github.com`/`raw.githubusercontent.com` (font, data peta, Python 3.11 untuk uv),
   **`api.polyhaven.com` + `dl.polyhaven.org`** (tekstur & model 3D CC0 — tambahkan bila belum).
4. Mulai sesi, ketik: `/ruang-genesis <narasi atau ide>`. Claude memeriksa kesiapan sendiri dan menjalankan
   `setup.sh` bila perlu.

## Cara 2 — komputer Linux / WSL2

```bash
git clone <url-repo-anda> RUANG-GENESIS && cd RUANG-GENESIS     # atau: unzip RUANG-GENESIS-MASTER-SKILL.zip
bash setup.sh                                                   # akhir: "AUDIT: SIAP PRODUKSI"
python3 -m pytest -q tests                                      # semua uji lulus
```
Lalu buka folder ini dengan Claude Code (`claude`) dan pakai `/ruang-genesis`.

## Apa yang dipasang `setup.sh` (idempoten, aman diulang)

| Langkah | Isi | Sumber versi |
|---|---|---|
| 1 | espeak-ng, mbrola, mbrola-id1 (suara Indonesia), ffmpeg, libegl1 dan libgl1 (grafis) | `apt-packages.txt` |
| 2 | pillow, numpy, pyyaml, jsonschema, pytest, fonttools | `requirements.txt` |
| 3 | `.venv-blender` (Python 3.11 via `uv`) + **bpy 4.5.4 LTS** | `requirements-blender.txt` |
| 4 | Font brand Cinzel Bold, Oswald Bold/Medium (SIL OFL) → `assets/fonts/` (sudah ada di paket; diunduh ulang bila hilang) | Google Fonts |
| 5 | Data peta `countries.geo.json` (opsional) | GitHub |
| — | `audit_environment.py` → "SIAP PRODUKSI" | — |

Kebutuhan: Python 3.10+ dan akses ke Python 3.11 (uv mengunduhnya otomatis bila tidak ada), RAM 8 GB
(12 GB untuk `castle_siege`), disk ±5 GB (bpy ±1 GB + cache aset/plate).

## Tanpa apt (bukan Debian/Ubuntu)

Pasang padanan `espeak-ng`, `mbrola` + suara `id1`, dan `ffmpeg` (dengan libx264) dari manajer paket Anda,
lalu jalankan `bash setup.sh` (langkah apt dilewati dengan peringatan). Python Blender lain bisa dipakai:
`export RG_BLENDER_PY=/path/python-dengan-bpy`.

## Memperbarui tanpa kehilangan konfigurasi

Konfigurasi Anda ada di file (`.claude/skills/ruang-genesis/config/*.yaml`, `projects/*/project.yaml`).
Perbarui dengan `git pull` (atau timpa folder skill dari ZIP baru, kecuali `config/` yang sudah Anda ubah),
lalu `bash setup.sh` dan `python3 -m pytest -q tests`.
