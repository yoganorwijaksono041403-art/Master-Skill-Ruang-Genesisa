# Dependensi RUANG GENESIS

Semua gratis & open source. Tidak ada layanan berbayar yang dipakai tanpa izin. Tidak butuh GPU.

| Komponen | Versi teruji (17-12-2026) | Fungsi | Wajib | Lisensi |
|---|---|---|---|---|
| Linux x86-64 (Ubuntu 24.04) | — | sistem | ya | — |
| Python | 3.13 (sistem) + 3.11 (venv Blender) | semua skrip | ya | PSF |
| Pillow · NumPy · PyYAML · jsonschema | 13.0 · 2.5 · 6.0 · 4.26 | renderer 2.5D, config, validasi | ya | open source |
| OpenCV · SciPy · SoundFile | 5.x · 1.x · 0.1x | mode film: komposit, audio, QC | ya | Apache-2.0 · BSD · BSD |
| pytest · fonttools | 9.1 · 4.x | uji otomatis, pembuatan font statis | ya (uji/setup) | MIT |
| Blender `bpy` | 4.5.4 LTS (venv `.venv-blender`) | render lingkungan 3D (Cycles CPU) | ya | GPL |
| uv | 0.x | membuat venv Python 3.11 + memasang bpy | setup | MIT/Apache |
| FFmpeg + ffprobe | 6.1.1 (libx264, aac, subtitles, xfade, ebur128, sidechaincompress) | audio, encode, QC | ya | LGPL/GPL |
| espeak-ng | 1.51 | TTS offline | ya (kecuali hanya rekaman pengguna) | GPL |
| MBROLA + mbrola-id1 | 3.3 | suara Indonesia lebih alami untuk TTS | disarankan | AGPL (program) · lisensi FPMS (suara)* |
| Font Cinzel Bold, Oswald Bold/Medium | Google Fonts (variabel → statis) | identitas brand | disarankan (fallback DejaVu) | SIL OFL 1.1 |
| Aset Poly Haven (HDRI, tekstur, model) | diunduh saat dipakai | lingkungan 3D | otomatis | CC0 |
| `countries.geo.json` | github.com/johan/world.geo.json | overlay peta | opsional | lihat repo sumber (tidak disertakan di paket) |

\* Menurut `/usr/share/doc/mbrola-id1/copyright` (diperiksa 17-12-2026): database suara `id1` boleh dipakai
untuk menyintesis ucapan dengan program MBROLA; database itu sendiri tidak boleh dijual/didistribusikan berbayar
tanpa izin pemiliknya (Faculté Polytechnique de Mons). Paket RUANG GENESIS tidak menyertakan database ini — apt
memasangnya di tiap mesin. Ini bukan nasihat hukum; untuk kanal yang dimonetisasi, baca lisensi lengkapnya atau
pakai rekaman suara Anda sendiri.

## Layanan eksternal opsional

| Layanan | Status | Catatan |
|---|---|---|
| ElevenLabs (MCP) | berbayar, **hanya dengan persetujuan** | suara natural & transkripsi; hasil disimpan sebagai file lalu dipakai provider `file` |
| WebSearch/WebFetch Claude | gratis di Claude Code | riset genre faktual |

Lisensi lengkap dan kredit wajib mode film: `.claude/skills/ruang-genesis/references/teknologi.md`.

## Jaringan (Claude Code Cloud)

apt (Ubuntu), PyPI, GitHub/raw.githubusercontent.com, **api.polyhaven.com**, **dl.polyhaven.org**.
Tanpa akses Poly Haven, lingkungan yang belum ter-cache tidak dapat dirender.

## Alternatif TTS natural gratis (belum terpasang)

Model neural offline (Piper, MMS-TTS) membutuhkan unduhan model dari `huggingface.co`, yang tidak diizinkan di
environment cloud saat pengujian. Status: BLOCKED (jaringan). Bisa ditambahkan di kemudian hari sebagai provider
baru di `config/providers.yaml` + `scripts/audio_sync.py` bila host tersebut diizinkan dan lisensi modelnya sesuai.
