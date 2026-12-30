# Daftar teknologi yang dipakai

Hanya yang benar-benar dijalankan untuk episode ini. Lingkungan: CPU 4 inti, tanpa GPU.

| Teknologi | Versi | Dipakai untuk |
|---|---|---|
| Blender (bpy), Cycles CPU | 4.5.4 LTS | Set, mobil, rambut |
| OpenCV | 4.11.0 | Kamera virtual, komposit, bayangan |
| NumPy / SciPy | 1.26.4 / 1.17.1 | Geometri mobil, efek suara |
| Pillow | 13.0.0 | Tokoh 2.5D, subtitle |
| soundfile | 0.14.0 | Dialog dan campuran suara |
| FFmpeg | 6.1.1 | Encode, loudness, pemeriksaan |
| ElevenLabs | eleven_v4 | Dialog dan waktu tiap kata |

Kecepatan terukur: ±0,7–2 detik per frame per proses pada 1080×1920, ±1 GB memori per proses.
