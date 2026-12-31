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

HASIL_UJI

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

KECEPATAN
