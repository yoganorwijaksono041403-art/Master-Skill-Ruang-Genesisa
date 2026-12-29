# LAPORAN QC — THE FAKE RICH, EPISODE 1 (versi 1)

29 Desember 2026 · 161 shot · 11.991 frame · 6 menit 40 detik · 1080×1920, 30 fps, H.264 + AAC

## Hasil ukur

| Pemeriksaan | Alat | Hasil |
|---|---|---|
| Jumlah frame | `qc.py` | 11.991, sama dengan yang diharapkan |
| Frame hitam / flicker | `qc.py` | 0 / 0 (1 tanda di 02:50 = foto wishlist berganti, disengaja) |
| Frame beku ≥ 1 dtk | `qc.py` | 3, semuanya di kartu penutup berteks |
| Lompatan gambar di luar potongan | `qc.py` | semua ditelusuri: gulir feed, ganti foto, peralihan kilas balik |
| Loudness / puncak | ffmpeg EBU R128 | −14,2 LUFS / −1,2 dBTP |
| Kejelasan dialog | ASR per baris | 91 baris; 89 terbaca hampir sempurna. "Iya" dan "Berapa" terlalu pendek untuk dinilai pasti |
| Lip-sync | posisi per huruf | geseran median 1 frame; bibir menutup di >90% bunyi m/b/p |
| Uji struktur | `tests/` | 10 dari 10 lulus |

## Cacat yang ditemukan dan diperbaiki

| # | Tingkat | Cacat | Bukti |
|---|---|---|---|
| 1 | Kritis | Kilap dahi melubangi kepala, latar tembus (bug lama mesin tokoh, ada juga di film sebelumnya) | uji resolusi penuh |
| 2 | Kritis | Papan catur menjadi hitam di luar daerah bidak | strip shot 16 |
| 3 | Kritis | Raka meloncat ke kiri satu saat di pintu | strip shot 35 |
| 4 | Kritis | Interpolasi merobek jendela di shot mobil | strip shot 2; frame ganjil dirender sungguhan |
| 5 | Penting | Subtitle bertumpuk saat dialog bersambung | 42 shot dirender ulang |
| 6 | Penting | Dimas tidak terlihat saat bicara; komposisi sama tiga kali | tes otomatis |
| 7 | Penting | Pantulan belang di cat Innova; mobil di lajur kanan | strip shot 0 dan 2 |
| 8 | Penting | Tangan menutup wajah, tokoh tepi terpotong, Andre tertutup Dimas | lembar kontak |
| 9 | Poles | Tepi tokoh bergerigi, tepi ponsel robek | uji resolusi penuh |

## Nilai (penilaian sendiri dari lembar kontak dan strip frame, bukan alat ukur)

| Kategori | Nilai | Alasan |
|---|---|---|
| Identitas karakter | 9 | mesin 2.5D asli, konsisten di semua shot |
| Integrasi dunia 3D | 8 | oklusi, bayangan kontak, dan cahaya set; belum ada pantulan tokoh di lantai |
| Gerakan dan kontak | 7 | **di bawah target 8.** Tangan bola memegang gelas dan cangkir tanpa jari; menurut memori, versi berjari pernah ditolak |
| Ekspresi dan lip-sync | 8 | per huruf, hanya pembicara |
| Material dan cahaya | 9 | Cycles, PBR, HDRI |
| Kamera dan kontinuitas | 8 | garis 180° terjaga; kamera hanya mendorong pelan, tanpa gerak 3D besar di adegan dialog |
| Cerita dan emosi | 8 | naskah utuh; suara sintetis kurang emosional dibanding aktor |

## Yang belum sesuai arahan

- Suara Genesis bukan "Bambang" karena kredit ElevenLabs tidak cukup.
- Saat Genesis mengambil jas, pengambilannya terjadi di balik potongan gambar, bukan ditampilkan.
- Tidak ada pejalan kaki di jalan malam.
- Mobil di jalan malam tidak memperlihatkan pengemudi dari luar (kaca gelap).
