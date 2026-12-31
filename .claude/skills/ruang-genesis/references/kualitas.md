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
| Gerak & kontak | setiap gerak beralasan, siku benar, langkah terkunci | tokoh membeku, goyang terus, angguk berulang, gerak serempak, tangan menembus meja, kaki meluncur |
| Ekspresi & bibir | bentuk bibir ikut bunyi, m/b/p menutup, mulut pendengar diam | bibir pendengar bergerak, selisih > 1 frame, wajah meloncat |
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
964 dari 964 frame, −14,2 LUFS, −2,0 dBTP, selisih dialog 0 ms, tanpa frame beku/hitam/kedip, bibir hanya pembicara, gerak tanpa hentakan.
Dirender ulang penuh sesudah taman dibangun ulang: **QC 15 dari 15**.

| Shot | Identitas | Dunia 3D | Gerak | Bibir | Material | Kamera | Cerita |
|---|---|---|---|---|---|---|---|
| Kafe lebar | 9 | 8 | 8 | 8 | 9 | 8 | 8 |
| Kafe dekat (Raka, Dimas, Genesis) | 9 | 9 | 8 | 8 | 9 | 8 | 8 |
| Taman, Raka datang | 9 | 9 | 8 | 8 | 8 (dulu 7) | 8 | 8 |
| Taman, Genesis dekat | 9 | 9 | 8 | 8 | 8 (dulu 7) | 8 | 8 |

Dinilai pembuatnya dari lembar shot, lembar per detik, dan frame ukuran penuh; suara hanya diukur, tidak didengar.
Material taman tadinya 7 (rumput buram, gedung kelabu, batang polos). Taman kini memakai pohon, rumput, dan paving bertekstur nyata, dengan kabut tipis.

Ditemukan dan diperbaiki lewat uji ini: tokoh terlalu kecil di lingkungan `env:`, jendela gedung menyala di siang hari,
Dimas terpotong tepi, tubuh berputar dalam satu frame saat berhenti berjalan (cacat lama BLACKOUT), frame dan plat lama
terpakai setelah naskah berubah, angka `-.55` terbaca sebagai teks, dan pemeriksa menganggap pudar pembuka sebagai frame hitam.

**Mobil, lokasi, dan layar hidup**, `projects/uji-mobil` (3 adegan, 6 shot, 19,1 detik, **draf** 540×960): QC 15 dari 15, −14,1 LUFS, −2,0 dBTP.
BMW hitam datang, melintas, lalu mengerem dengan lampu rem menyala (97–142 km/jam); Raka di depan ATM yang menolak penarikan; Genesis dan Raka
di bandara saat papan penerbangan berubah menjadi "DIBATALKAN" satu per satu. Mobil baru dilihat pada resolusi pratinjau, belum dirender final di skill ini.

Cacat yang ditemukan uji ini dan sudah diperbaiki: tokoh hilang di semua lokasi `kota:` (matriks kamera terbalik), nama ekspresi yang salah menjadi wajah
marah tanpa peringatan, modul ponsel/gelas dan foto keluarga yang tertinggal di branch lama, dan huruf set yang hanya ditemukan bila proyek berada di folder tertentu.

**Film utuh (31 Des)**, `projects/selamat-tinggal-2026` ("Selamat Tinggal, 2026", 2:45, 1080×1920, 4.961 frame, 66 shot): 14 dari 16 butir QC lulus, −14,1 LUFS, −1,8 dBTP. Dua catatan disengaja: transisi sapuan kamera dan shot kembang api 8,7 detik.

**Akting hidup (31 Des)**, `projects/uji-film` dirender ulang 1080×1920 (32,1 detik, 964 frame): 16 dari 16 butir QC lulus, −14,2 LUFS, −2,0 dBTP.
`projects/uji-akting` (40,2 detik, draf 540×960): enam emosi, pintu didorong, espresso, larut. Cacat yang ditemukan dan diperbaiki lewat uji ini: orang tampak menembus daun pintu, cangkir
meleleh karena dorongan kamera, kusen melengkung, tangan mendorong terlalu mendadak (tertangkap QC), frame lama terpakai sesudah mesin berubah, memori 3 GB per proses.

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
| 304 karakter, 373 aksi, 65 ekspresi | tes otomatis; tokoh tetap dan perempuan juga dilihat mata |
| 72 lingkungan `env:` | terdaftar dan dipakai di karya sebelumnya; di mode film diuji pada `taman_kota` |
| 110+ sudut lokasi `kota:` | 48 sudut, mewakili setiap set dan lokasi utama, dirender pratinjau dan dilihat; ATM dan bandara teruji di video. Sisanya variasi sudut dari set yang sama |
| Set simbolis `umur20:` (lintasan, podium, ladang, cincin, keluarga, daftar periksa) | 7 set baru dirender pratinjau dan dilihat |
| Layar hidup di set (grafik, kurs, tabel, peringatan, berita, gambar) | peringatan dan tabel teruji di video; jenis lain teruji sebagai gambar |
| Properti metafora 3D (`properti.py`) | 17 dari 19 jenis dirender dan dilihat; `kompas` dan `berkas` belum: EKSPERIMENTAL. Belum dipakai di film utuh di skill ini |
| Mobil di `film.yaml`: M3 ngebut, melintas, rem + suara mesin | teruji ujung ke ujung sebagai draf |
| Mobil datang ke kafe (`urutan: datang`) | 51 dari 78 frame pratinjau dirender dan dilihat; benar |
| Tokoh turun (`urutan: turun`), Innova, Avanza, Agya, Car Concept bergerak | model teruji di film acuan dan set diam; gerakannya belum dirender ulang di sini: EKSPERIMENTAL |
| Akting hidup (`hidup.py`): gerak mikro, pendengar, 11 kelas emosi, gestur otomatis, kedipan, susulan rambut/kain/kalung | dirender dan dilihat di `projects/uji-akting` dan `uji-film`; tes otomatis dan butir QC "Tokoh tetap hidup" |
| Kamera otomatis (pembuka, dorong, geser, ayun, ikut, mundur), larut | dirender dan dilihat; `fokus: pembicara` dan `pegang` baru dilihat pada frame lepas |
| Alam: daun, rumput, uap, lampu jauh, sorot kendaraan | dirender dan dilihat (kafe, taman) |
| Alam: `kain` (tirai) dan `air` | tes angka saja, belum dilihat pada set yang memilikinya: EKSPERIMENTAL |
| `urutan: pintu`, `urutan: tuang` | pratinjau penuh dirender dan dilihat; plat final belum |
| Berlari, ekspresi `panik_s` | tes otomatis; belum dipakai di film utuh |
| Musik opsional (`musik_film.py`) | EKSPERIMENTAL di skill gabungan |
| Overlay `photo` layar penuh dan sinar (`story_graphics.py`) | EKSPERIMENTAL: ditulis ulang karena sumber hilang |
| Film > 3 menit lewat `film.yaml` | EKSPERIMENTAL: baru diuji ±32 detik |

## 6. Kecepatan (4 CPU, tanpa GPU)

| Pekerjaan | Terukur |
|---|---|
| Plat pratinjau / penuh | ±45 dtk / ±135 dtk per sudut |
| Frame film 1080×1920, tiga tokoh duduk | ±0,9 frame/dtk (619 frame: 691 dtk) |
| Frame film 1080×1920, dua tokoh berdiri | ±1,9 frame/dtk (345 frame: 179 dtk) |
| Mobil pratinjau, per frame | ±6–8 dtk (satu shot 2,5 dtk ≈ 8–10 menit); mutu final jauh lebih lama |
| Draf narasi 540×960 | ±13 frame/dtk (521 frame: 40 dtk) |
| Urutan 3D pratinjau `pintu` (42 frame) / `tuang` (96 frame) | ±5–7 dtk/frame per proses |

Perkiraan kasar: 1 menit film dialog = 15–35 menit render frame + ±2,5 menit per sudut kamera baru.
Memori: ±0,6 GB per proses saat draf dan ±1,3 GB saat 1080p (dulu sampai 3 GB; gambar rambut tiap ukuran tidak lagi ditumpuk). Tetap maksimal 4 proses pada 4 CPU.
Tokoh yang selalu hidup digambar ulang tiap frame: ±0,64 dtk CPU per frame draf, ±3,2 dtk CPU per frame 1080p dengan tiga tokoh di kafe.
