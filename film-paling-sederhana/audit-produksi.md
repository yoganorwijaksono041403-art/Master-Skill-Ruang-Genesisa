# Audit Total Produksi — "Ternyata yang Paling Sederhana" (sampel visual v2)

Tanggal: 28 Desember 2026 · Cakupan: seluruh isi repo (`film-paling-sederhana/`, `film-blackout/`), 85 klip suara, 4 SFX, skrip produksi, plate 3D, render mobil, video sampel, dan tes paket skill.

## 1. Cara audit

| Pemeriksaan | Alat | Hasil v1 | Hasil v2 |
|---|---|---|---|
| Kelengkapan suara: 85 baris naskah vs berkas | `suara/pratinjau.py` + cek manifest | 85/85 | 85/85, tidak ada yang hilang atau tak terdaftar |
| Klip terpotong (energi di 30 ms awal / 60 ms akhir) | skrip cek energi | 2 dicurigai | 1 diperbaiki, 1 aman (tawa Andre memang berakhir di situ) |
| Flicker, frame rusak/hitam, frame beku ≥1,5 dtk | `produksi/qc_video.py` | 0 flicker; 3 frame beku (kartu judul) | 0 flicker, 0 frame beku; frame hitam hanya di transisi antarsampel (disengaja) |
| Clipping & audio bolong | `qc_video.py` | 0 / 0 | 0 / 0 |
| Durasi video vs audio | `qc_video.py` | 67,83 / 67,82 dtk | 67,83 / 67,82 dtk |
| Loudness | ffmpeg EBU R128 | -14,3 LUFS, puncak -0,7 dBFS | -14,3 LUFS, puncak -0,7 dBFS |
| Tes paket skill | pytest | 832 lulus, 1 gagal | 834 lulus, 4 dilewati, 0 gagal |
| Visual per sampel | contact sheet 12 frame | lihat daftar masalah | lihat daftar masalah |

## 2. Daftar masalah per tingkat keparahan

| # | Keparahan | Masalah | Status | Bukti uji |
|---|---|---|---|---|
| 1 | **Kritis** | Sampel 4: suara Pelayan terdengar tanpa sumber visual (melanggar aturan "tidak ada suara tanpa sumber") | **Diperbaiki.** Pelayan kini berdiri di balik meja, ikut dalam komposisi insert struk, mulutnya bergerak saat bicara. | Contact sheet v2 detik 41 & 47 |
| 2 | **Kritis** | Meja utama hanya punya 2 kursi, sehingga 4 sahabat tidak bisa duduk bersama (bertentangan dengan naskah) | **Diperbaiki.** Set dirender ulang dengan 4 kursi (2 di sisi, 2 di seberang) dan 4 cangkir. Dimas duduk di kursi seberang dan terlihat di sampel 1–3. | Plate v2, contact sheet detik 4–31 |
| 3 | Tinggi | Lip-sync hanya mengikuti amplitudo (standar Anda meminta per fonem) | **Diperbaiki sebagian.** Viseme per vokal: a terbuka, i/e melebar, o/u membulat, dan bibir menutup pada m/b/p. Waktunya disejajarkan dengan bagian bersuara dari rekaman. Keterbatasannya ada di §3. | Uji urutan viseme "Ja-ngan sam-pai…" sesuai suku kata |
| 4 | Tinggi | Klip "Yang penting, jangan berhenti belajar…" membawa sisa kata "…berubah" di awal | **Diperbaiki.** Titik potong digeser. Rasio energi awal turun dari 1,26 ke 0,56. | Cek energi klip |
| 5 | Tinggi | Pipeline render: proses kehabisan memori lalu render macet tanpa error, dan satu render 70 menit hilang | **Diperbaiki.** Render per segmen (kegagalan hanya mengulang 1 segmen), worker didaur ulang tiap 10 frame, tokoh yang di-blur digambar 1× (bukan 2×). Close-up ±3× lebih cepat. | Render v2 penuh tanpa macet, memori stabil ±3–4 GB |
| 6 | Tinggi | Teks kutipan penutup muncul menumpuk dengan subtitle narator (teks beralfa 0 tetap tergambar) | **Diperbaiki** (ditemukan di v1, sebelum dikirim). | Frame detik 59 v2: hanya judul + subtitle |
| 7 | Sedang | Siluet sedan terlalu kotak, mirip pickup | **Diperbaiki sebagian.** Kap dan bagasi kini meruncing, kabin lebih rendah, kaca belakang lebih miring. Mobil masih model sederhana buatan sendiri. | Frame detik 53 |
| 8 | Sedang | Subtitle memotong frasa dan menyisakan satu kata menggantung ("orang / lain.", "jalan ke / sini.") | **Diperbaiki.** Subtitle dipotong per frasa, maksimal 2 baris yang panjangnya diseimbangkan. | Uji chunk pada 4 baris terpanjang |
| 9 | Sedang | Genesis berdiri kaku setelah masuk kafe | **Diperbaiki.** Berat badannya bergeser pelan dan kepalanya condong ke arah Riki saat Riki bicara. Gerak tetap minimal sesuai aturan Anda. | Contact sheet detik 4–9 |
| 10 | Sedang | Kartu judul penutup diam 4 detik (QC mendeteksi frame beku) | **Diperbaiki.** Ada partikel emas melayang dan dorongan kamera pelan 4,5%. | QC: frame beku 0 |
| 11 | Rendah | Tes paket skill gagal karena berkas log kosong di folder kerja | **Diperbaiki.** | pytest 834 lulus |
| 12 | Rendah | Tepi meja terjauh sedikit bergerigi saat kamera mendorong di insert struk | **Dikurangi.** Dorongan kamera diperhalus. Masih sedikit terlihat (lihat §3). | Frame detik 41–47 |
| 13 | Rendah | Label "SAMPEL x/5" di pojok kanan atas sampel 4 tertimpa kemeja putih Pelayan | **Belum diperbaiki.** Label ini hanya ada di video sampel dan tidak akan ada di episode final. | — |

## 3. Yang belum bisa diperbaiki (kendala teknis spesifik)

- **Lip-sync per fonem penuh.** Konektor ElevenLabs di sesi ini hanya mengembalikan waktu per *kata*. Data per kata dari rekaman awal juga tidak tersimpan, karena saya hanya menyimpan waktu per baris. Bentuk mulut v2 diturunkan dari ejaan bahasa Indonesia yang hampir fonemis. Hasilnya lebih baik daripada amplitudo saja, tapi bukan analisis fonem akustik. Untuk episode produksi saya akan menyimpan waktu per kata di setiap take baru.
- **Kamera 3D penuh.** Lingkungan dirender sebagai plate 3D dengan peta kedalaman, lalu kamera digerakkan 2.5D. Gerak besar (orbit, crane tinggi) akan memperlihatkan sisi yang tidak ada di plate, termasuk tepi bergerigi di masalah #12. Gerak semacam itu butuh render sekuens Blender per shot seperti pada adegan mobil. Bisa dilakukan, tetapi butuh ±1 menit per frame di mesin ini.
- **Mobil realistis.** Tidak ada model mobil berlisensi bebas di pustaka aset (Poly Haven tidak menyediakan kendaraan). Sedan dibuat dari primitif dan tanpa merek, sesuai larangan memakai logo.
- **Musik orkestra sungguhan.** Konektor ElevenLabs di sesi ini tidak bisa membuat musik. Musik disintesis dari MIDI orisinal dengan FluidSynth (soundfont lisensi MIT), aman untuk monetisasi, tetapi kualitasnya di bawah rekaman orkestra.

## 4. Berkas

- Video: `sampel-visual.mp4` (v2, menggantikan v1)
- Skrip produksi: `produksi/` (sampel.py, film.py, audio_sampel.py, mobil.py, sets.py, character_dengan_kalung.py, animate_viseme.py, qc_video.py)
- Cue sheet audio: `produksi/cue_sheet_sampel.md`
