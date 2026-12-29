# GLOBAL TECHNOLOGY REGISTRY

Hanya yang benar-benar ditemukan **dan diuji** pada produksi ini (28–29 Desember 2026, 4 CPU, 15 GB RAM, tanpa GPU).

| Komponen | Teknologi | Sumber | Lisensi | Status |
|---|---|---|---|---|
| Tokoh 2.5D | mesin RUANG GENESIS (`character.py`, `animate.py`) | repo pengguna | milik pengguna | Dipakai; bug kilap yang melubangi kepala diperbaiki |
| Tokoh rig 3D | rig prosedural Blender buatan sendiri | `engine/arsip_rig3d` | milik proyek | Teruji, **ditolak pengguna**, tidak dipakai |
| Rendering | Blender `bpy` 4.5.4 LTS (Cycles CPU) + Open Image Denoise | https://pypi.org/project/bpy/ | GPL (hasil render bebas) | Dipakai |
| Lingkungan | Poly Haven (model, tekstur, HDRI) | https://polyhaven.com | CC0 | Dipakai |
| Kendaraan | Mint free-3d-models (mesh dasar) | https://github.com/mintdotgg/free-3d-models | CC0 | Dipakai |
| Kabin mobil | "Ford Focus Sedan" oleh BHP3D | https://sketchfab.com/3d-models/ford-focus-sedan-9bc5e9e5edd5487f97d8501a22c3c8b5 | CC BY 4.0 | Dipakai, wajib kredit |
| Dekode model | glTF-Transform + meshoptimizer + Draco | https://github.com/donmccurdy/glTF-Transform | MIT | Dipakai |
| Suara | Supertonic 3 lewat sherpa-onnx | https://github.com/supertone-inc/supertonic | kode MIT, model OpenRAIL-M | Dipakai, 91/91 baris |
| Suara (berbayar) | ElevenLabs | akun pengguna | — | Tidak dipakai: sisa kredit 528 karakter, naskah ±4.400 |
| Lip-sync | Omnilingual ASR 300M CTC + forced alignment sendiri | https://github.com/k2-fsa/sherpa-onnx | Apache 2.0 | Dipakai, waktu per huruf |
| Video & loudness | FFmpeg | https://ffmpeg.org | LGPL/GPL | Dipakai |
| Mobil demo Blender | BMW27 | download.blender.org | — | Tidak diuji: host diblokir jaringan sesi |
