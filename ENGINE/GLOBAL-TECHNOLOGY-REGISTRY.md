# RUANG GENESIS — Global Technology Registry

Dibuat 28–29 Desember 2026. Aturannya: **hanya teknologi yang benar-benar ditemukan dan diuji di lingkungan produksi ini.** Status "Dipakai" berarti dijalankan dan hasilnya terlihat di film. "Diuji" berarti dijalankan, tetapi belum dipakai di film final. "Ditemukan" berarti diperiksa sumber dan lisensinya, belum dijalankan.

Lingkungan: kontainer Linux tanpa GPU (CPU 4 inti, RAM 16 GB). Jaringan hanya mengizinkan host tertentu (GitHub, PyPI, Poly Haven, dll.). Sketchfab, Hugging Face, dan BlenderKit tidak bisa diakses.

| Komponen | Teknologi | Sumber | Lisensi | Status | Bukti / catatan |
|---|---|---|---|---|---|
| Rendering 3D | Blender 4.5.4 LTS, Cycles (CPU) | blender.org | GPL-2.0+ (output bebas dipakai komersial) | **Dipakai** | Semua plate set, mobil, dan sekuens garis waktu. ±105–170 dtk per plate 940×1670, ±35–60 dtk per frame mobil. |
| Aset lingkungan | Poly Haven (model, tekstur PBR, HDRI) | api.polyhaven.com | CC0 | **Dipakai** | Kursi, tanaman, lantai parket, bata, marmer, HDRI langit malam. Tidak ada kendaraan selain `covered_car`. |
| Rig karakter 2.5D | Rig RUANG GENESIS (`animate.py` + `character.py`), IK dua tulang | repo ini | milik pengguna | **Dipakai, diperbaiki** | Revisi 28/12: siku dipilih di sisi bawah dan tidak masuk badan; kalung Genesis; viseme. |
| Lip-sync fonem | Rhubarb Lip Sync 1.13.0 (recognizer `phonetic`) | github.com/DanielSWolf/rhubarb-lip-sync | MIT | **Dipakai** | 410 bentuk mulut dari rekaman Riki dalam 5 dtk; dipetakan ke rig (A = bibir tertutup M/B/P, E = O, F = U/W, D = A terbuka). Recognizer fonetik dipakai karena dialognya berbahasa Indonesia. |
| Lip-sync cadangan | Viseme dari ejaan + waktu per kata | repo ini | milik pengguna | **Dipakai** (film kafe) | Dipakai bila rekaman per tokoh tidak tersedia. |
| Rig mobil | Rigacar | github.com/digicreatures/rigacar | GPL-3.0 | **Ditemukan** | Diklon. Manifes menargetkan Blender 2.83, belum diuji di 4.5. Untuk roda berputar sesuai kecepatan, rencananya memakai keyframe rotasi = jarak ÷ jari-jari. |
| Model mobil realistis | — | — | — | **Tidak tersedia** | Tidak ada model mobil realistis berlisensi bebas tanpa logo yang bisa diakses dari jaringan ini. Sedan saat ini dimodelkan sendiri dari primitif. Butuh model berlisensi dari pengguna atau izin akses host lain. |
| Deteksi kaki meluncur | UnderPressure (InterDigital), Footskate Solver (UW) | github.com/InterDigitalInc/UnderPressure, research.cs.wisc.edu | lisensi riset | **Ditemukan** | Ditujukan untuk mocap 3D, tidak cocok langsung untuk rig 2.5D. QC kaki akan diukur dari posisi telapak rig sendiri. |
| Musik orisinal | FluidSynth 2.3.4 + soundfont FluidR3_GM | fluidsynth.org, paket Ubuntu | LGPL-2.1 (program), MIT (soundfont) | **Dipakai** | MIDI ditulis prosedural; aman untuk monetisasi. |
| Suara tokoh | ElevenLabs eleven_v4 | konektor MCP ElevenLabs | layanan berbayar, akun pengguna | **Dipakai** | 85 baris film kafe. Waktu per kata tersedia dari API. |
| Efek suara | ElevenLabs text-to-sound v3 + SFX prosedural (NumPy/SciPy) | konektor MCP ElevenLabs; repo ini | berbayar (akun pengguna) / milik pengguna | **Dipakai** | Ambience kafe, mobil, langkah, struk; prosedural untuk pintu, cangkir, kursi. |
| Komposit & grading | OpenCV 5.1, NumPy 2.5, Pillow | PyPI | Apache-2.0 / BSD | **Dipakai** | Warp 2.5D dengan peta kedalaman, relight tokoh, bayangan kontak, subtitle. |
| Encoding & audio QC | FFmpeg 6.1 (libx264, AAC, loudnorm, ebur128) | ffmpeg.org | LGPL/GPL | **Dipakai** | -14 LUFS, true peak ≤ -1 dBTP diukur per film. |
| QC video otomatis | `qc_video.py` (flicker, frame hitam/beku, clipping, audio bolong) | repo ini | milik pengguna | **Dipakai** | Dijalankan pada setiap video final. |

## Belum bisa diuji (hambatan nyata)

- **Model mobil berkualitas tinggi.** Dibutuhkan berkas model berlisensi (GLB/FBX/BLEND) dari pengguna, atau izin membuka akses ke situs aset seperti Sketchfab (filter CC0) atau BlenderKit.
- **Motion capture dan retargeting.** Model AI pose dan mocap umumnya ada di Hugging Face, yang tidak bisa diakses, dan tanpa GPU akan sangat lambat. Rig 2.5D saat ini juga tidak memakai rangka 3D yang bisa menerima data mocap.
- **Rig wajah 3D.** Tidak relevan untuk tokoh berkepala bola hitam. Ekspresi dikerjakan lewat bentuk mata dan mulut 2D.
