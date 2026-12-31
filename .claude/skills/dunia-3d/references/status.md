# Status kemampuan dunia 3D

TERUJI = video sudah dirender dan dilihat. GAMBAR = baru frame diam yang dilihat. EKSPERIMENTAL = kodenya ada, hasilnya belum dilihat atau belum layak.

| Kemampuan | Status | Catatan |
|---|---|---|
| Tokoh 2.5D di dalam 72 lingkungan (`lingkungan`) | GAMBAR | dermaga, hutan berkabut, atap kota dilihat 31 Des 2026 |
| Laut + kapal kargo, padang, rumah modern, pabrik, antariksa, judul 3D, grafik 3D, botol produk | GAMBAR | bahan hasil pindaian Poly Haven (CC0) |
| Kota neon, badai, api | GAMBAR | sebelum pembaruan bahan; api malam perlu dicek ulang |
| Bangunan runtuh, kain, banjir, penerbangan, bawah laut, sains, abstrak | EKSPERIMENTAL | belum dilihat |
| Hewan, orang 3D, gaya kartun/liat/rendah | EKSPERIMENTAL | bergaya mainan; tidak dipakai untuk karya realistis |

## Yang tidak didukung dan jalan keluarnya

| Tidak bisa | Sebab | Jalan keluar |
|---|---|---|
| Simulasi api, asap, cairan Blender | modul Mantaflow di paket `bpy` 4.5.4 gagal (`LevelsetGrid.setConst`) | api/asap/ledakan prosedural; laut memakai Ocean modifier |
| Render waktu nyata | tidak ada GPU | shot pendek, draf kecil, render latar |
| Manusia/hewan 3D fotoreal, motion capture | tidak ada model bertulang berlisensi bebas yang layak dan tidak ada perekam gerak | tokoh 2.5D RUANG GENESIS; sebaliknya perlu aset dari pengguna |
