# Standar mutu

## 1. Batas bawah

Hasil baru tidak boleh lebih buruk dari film acuan **"Bertahun-Tahun Bersamamu"**
(`episode-bertahun-tahun-bersamamu/preview/`, laporan `episode-bertahun-tahun-bersamamu/LAPORAN-QC.md`): 7 menit 10 detik,
12.909 frame, −14,1 LUFS, −1,8 dBTP. Bandingkan lembar shot baru dengan lembar shot film itu sebelum menyerahkan.

Yang harus terlihat setara: rambut lukis berjumput, latar kabur berlapis, cahaya tepi hangat, bayangan kontak, tangan di
meja, subtitle Poppins satu kata menyala, kepala utuh di dalam bingkai.

## 2. Rubrik (tiap shot penting, 1–10, minimal 8)

| Kategori | 8 berarti | Paling tinggi 6 bila |
|---|---|---|
| Identitas | desain, warna, proporsi sama di semua shot | wajah/kostum berubah, tangan berjari, Raka bertopi |
| Integrasi dunia 3D | kaki menapak, skala benar, tertutup benda di depannya, cahaya searah | tokoh melayang, tampak ditempel, terlalu kecil |
| Gerak & kontak | setiap gerak beralasan, siku benar, langkah terkunci | goyang, angguk berulang, tangan menembus meja, kaki meluncur |
| Ekspresi & bibir | bentuk bibir ikut bunyi, m/b/p menutup, pendengar diam | bibir pendengar bergerak, selisih > 1 frame, wajah meloncat |
| Material & cahaya | PBR, bekas kehidupan, tanpa bagian gosong | bidang polos seperti mainan, cahaya berkedip |
| Kamera & kontinuitas | bingkai utuh, garis 180°, ≤ 5 dtk atau ada perubahan bermakna | wajah terpotong, sudut sama 3× berturut |
| Cerita & emosi | niat dan reaksi terbaca tanpa suara | tokoh hanya berdiri berbicara |

Tulis skor dengan bukti (nama lembar, waktu). Jelaskan setiap nilai di bawah 8. Penilai adalah pembuatnya sendiri: katakan itu di laporan.

## 3. Yang harus dilihat mata

1. `lembar_shot.jpg`: bingkai, wajah, komposisi.
2. `lembar_detik.jpg`: kesinambungan, pergantian cahaya.
3. ≥ 3 frame ukuran penuh: tepi rambut, kacamata, tangan, teks.
4. ≥ 10 frame berurutan pada langkah, kontak benda, dan satu kalimat bicara.

## 4. Uji penyatuan skill (31 Desember 2026)

**Mode film**, `projects/uji-film` ("Kursi yang Disisakan", 2 adegan, 8 shot, 6 kalimat, 32,1 detik, final 1080×1920):
964 dari 964 frame, −14,2 LUFS, −2,0 dBTP, selisih dialog 0 ms, tanpa frame beku/hitam/kedip, bibir hanya pembicara.

| Shot | Identitas | Dunia 3D | Gerak | Bibir | Material | Kamera | Cerita |
|---|---|---|---|---|---|---|---|
| Kafe lebar | 9 | 8 | 8 | 8 | 9 | 8 | 8 |
| Kafe dekat (Raka, Dimas, Genesis) | 9 | 9 | 8 | 8 | 9 | 8 | 8 |
| Taman, Raka datang | 9 | 8 | 8 | 8 | **7** | 8 | 8 |
| Taman, Genesis dekat | 9 | 8 | 8 | 8 | **7** | 8 | 8 |

Dinilai pembuatnya dari lembar shot, lembar per detik, dan frame ukuran penuh; suara hanya diukur, tidak didengar.
**Di bawah 8:** material taman. Rumput buram dan gedung kelabu; lingkungan luar ruang siang hari belum setara kafe.

Ditemukan dan diperbaiki lewat uji ini: tokoh terlalu kecil di lingkungan `env:`, jendela gedung menyala di siang hari,
Dimas terpotong tepi, tubuh berputar dalam satu frame saat berhenti berjalan (cacat lama BLACKOUT), frame dan plat lama
terpakai setelah naskah berubah, angka `-.55` terbaca sebagai teks, dan pemeriksa menganggap pudar pembuka sebagai frame hitam.

**Mode narasi**, `projects/uji-gabungan` ("Berani Berkata Tidak", 4 shot, 17,4 detik, draf 540×960): semua butir QC lulus
kecuali resolusi, karena draf. −14,3 LUFS, −2,0 dBTP. Bibir berubah per bunyi dan menutup di m/b/p. Diperbaiki: judul
menyentuh topi, jendela kafe berupa siluet kotak datar, anggukan otomatis.

## 5. Status kemampuan

| Kemampuan | Status |
|---|---|
| Mode film: duduk, berdiri, berjalan, gestur, toleh, reaksi, subtitle, suasana, Foley, rakit, QC | teruji ujung ke ujung |
| Mode narasi: naskah → tokoh otomatis → suara → bibir per bunyi → grafis → QC | teruji ujung ke ujung (draf) |
| Suara Supertonic + penyelaras CTC | teruji sampai waktu kata |
| Layar ponsel (4 jenis) | teruji sebagai gambar; belum dipakai di film utuh |
| 304 karakter, 373 aksi, 64 ekspresi | tes otomatis; tokoh tetap dan perempuan juga dilihat mata |
| 72 lingkungan | terdaftar dan dipakai di karya sebelumnya; `env:` di mode film baru diuji pada `taman_kota` |
| `bmw_datang`, mobil M3/Innova/Car Concept | teruji di film acuan; belum dirender ulang di skill gabungan |
| Musik opsional (`musik_film.py`) | EKSPERIMENTAL di skill gabungan |
| Overlay `photo` layar penuh dan sinar (`story_graphics.py`) | EKSPERIMENTAL: ditulis ulang karena sumber hilang |
| Mobil Avanza dan Agya, urutan mobil di dalam `film.yaml` | EKSPERIMENTAL / belum tersambung |
| Film > 3 menit lewat `film.yaml` | EKSPERIMENTAL: baru diuji ±32 detik |

## 6. Kecepatan (4 CPU, tanpa GPU)

| Pekerjaan | Terukur |
|---|---|
| Plat pratinjau / penuh | ±45 dtk / ±135 dtk per sudut |
| Frame film 1080×1920, tiga tokoh duduk | ±0,9 frame/dtk (619 frame: 691 dtk) |
| Frame film 1080×1920, dua tokoh berdiri | ±1,9 frame/dtk (345 frame: 179 dtk) |
| Draf narasi 540×960 | ±13 frame/dtk (521 frame: 40 dtk) |

Perkiraan kasar: 1 menit film dialog = 15–35 menit render frame + ±2,5 menit per sudut kamera baru.
Memori: tiap proses render tumbuh sampai ±3 GB per 120 frame, jadi maksimal 4 proses pada 16 GB.
