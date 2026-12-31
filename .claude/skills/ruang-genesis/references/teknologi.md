# Teknologi, lisensi, dan kredit

Hanya yang benar-benar dijalankan yang ditulis **Dipakai**. EKSPERIMENTAL = kodenya ada, belum diuji ujung ke ujung di skill gabungan.

| Komponen | Teknologi | Lisensi | Status |
|---|---|---|---|
| Dunia 3D | Blender 4.5.4 LTS (bpy), Cycles CPU | GPL (hasil render bebas) | Dipakai |
| Model, tekstur, HDRI | Poly Haven | CC0 | Dipakai |
| Tokoh 2.5D, IK, komposit | mesin RUANG GENESIS, NumPy, OpenCV, Pillow | milik proyek / BSD / Apache-2.0 | Dipakai |
| Suara gratis + fonem | espeak-ng + MBROLA `id1` | GPL-3 / basis suara `id1`: hanya untuk dipakai dengan program MBROLA, tidak boleh dijual atau dimasukkan ke produk yang dijual tanpa izin pemiliknya | Dipakai untuk pratinjau dan uji |
| Suara gratis lebih alami | Supertonic 3 lewat sherpa-onnx | OpenRAIL-M | Dipakai di The Fake Rich; diuji ulang di skill gabungan (suara + waktu kata) |
| Penyelaras kata | Omnilingual CTC 300M (sherpa-onnx) | Apache-2.0 | Dipakai; diuji ulang: selisih awal kata terhadap fonem MBROLA median 52 ms, maks 86 ms |
| Suara rilis | ElevenLabs | berbayar, akun pengguna | perlu persetujuan |
| Musik opsional | FluidSynth + FluidR3_GM | LGPL-2.1 / MIT | EKSPERIMENTAL di sini |
| Video & audio | FFmpeg (libx264, AAC, ebur128) | LGPL/GPL | Dipakai |
| Foto kota malam (`kota:jkt_malam`) | Unsplash lewat Wikimedia Commons | CC0 | Dipakai |
| Huruf | Cinzel, Oswald, Poppins | SIL OFL | Dipakai |

## Kredit wajib di deskripsi video

- **Bila memakai mobil Car Concept:** "Car Concept" oleh Eric Chadwick / Darmstadt Graphics Group GmbH, CC BY 4.0, lewat Khronos glTF Sample Assets.

## Periksa sebelum monetisasi

- **MBROLA `id1`**: syaratnya melarang basis suara dimasukkan ke produk yang dijual tanpa izin pemiliknya, dan tidak menjelaskan status video bermonetisasi. Untuk rilis pakai rekaman sendiri atau suara berlisensi jelas.
- **`assets-film/sfx/amb_kafe.mp3`** dibuat di akun ElevenLabs pengguna. Periksa paket akun saat berkas itu dibuat.
- Bodi mobil dari gambar referensi menyerupai model nyata; logo dan nama merek harus tetap dihapus.

## Tambahan modul (31 Des 2026)

| Komponen | Dipakai untuk | Lisensi |
|---|---|---|
| skia-python | gambar vektor dan teks motion graphics | BSD-3-Clause |
| Natural Earth lewat world-atlas | peta (`gerak-grafis/data/`) | domain publik; paket world-atlas ISC |
| Poly Haven (HDRI, tekstur, model) | dunia 3D | CC0 |
