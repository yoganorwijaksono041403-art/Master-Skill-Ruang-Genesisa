# Status kemampuan dunia 3D

TERUJI = video sudah dirender dan dilihat. GAMBAR = baru frame diam yang dilihat. EKSPERIMENTAL = kodenya ada, hasilnya belum dilihat atau belum layak.

| Kemampuan | Status | Catatan |
|---|---|---|
| Tokoh 2.5D di dalam 72 lingkungan (`lingkungan`) | GAMBAR | dermaga, hutan berkabut, atap kota dilihat 31 Des 2026 |
| Laut + kapal kargo, padang, rumah modern, pabrik, antariksa, judul 3D, grafik 3D, botol produk | GAMBAR | bahan hasil pindaian Poly Haven (CC0) |
| Kota neon hujan, badai, banjir, api malam dan ledakan, bangunan runtuh, kain, DNA | GAMBAR | dilihat 31 Des 2026 dengan bahan baru |
| Pesawat, bawah laut | GAMBAR | dibuat ulang 31 Des 2026: badan pesawat tabung dengan kokpit dan mesin berkipas, bumi dari foto udara; ikan berbadan mulus, karang dan pasir bertekstur |
| Abstrak 3D, musim salju (`alam`, `cuaca: salju`) | GAMBAR | dilihat 31 Des 2026; hutan cemara dan batu berselimut salju |
| Hewan, orang 3D, gaya kartun/liat/rendah | EKSPERIMENTAL | bergaya mainan; tidak dipakai untuk karya realistis |

## Yang tidak didukung dan jalan keluarnya

| Tidak bisa | Sebab | Jalan keluar |
|---|---|---|
| Simulasi api, asap, cairan Blender | modul Mantaflow di paket `bpy` 4.5.4 gagal (`LevelsetGrid.setConst`) | api/asap/ledakan prosedural; laut memakai Ocean modifier |
| Render waktu nyata | tidak ada GPU | shot pendek, draf kecil, render latar |
| Manusia/hewan 3D fotoreal, motion capture | tidak ada model bertulang berlisensi bebas yang layak dan tidak ada perekam gerak | tokoh 2.5D RUANG GENESIS; sebaliknya perlu aset dari pengguna |
