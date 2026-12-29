# Perbaikan gerak (29-12-2026)

| No | Masalah | Penyebab | Perbaikan | Bukti | Status |
|---|---|---|---|---|---|
| G1 | Kaki meluncur saat tokoh berhenti berjalan (0,72 unit/frame) | Pose jalan di-blend ke pose diam; kedua telapak ikut bergeser | Langkah penutup: kaki yang menapak dikunci, kaki lain meneruskan ayunan lalu mendarat di depan; telapak tetap dikunci selama diam | `audit_kaki.py`: 0,72 -> 0,33 unit/frame (0,33 = sentuhan tumit, sama dengan jalan biasa); `strip_jalan_berhenti_LULUS.png` | LULUS |
| G2 | Kaki meluncur di layar saat tokoh berjalan di film | `actor()` menggeser sprite mengikuti jalur 3D, tetapi langkah berputar di tempat dengan laju tetap 36 unit/dtk yang tidak terkait laju sprite | Fase langkah = jarak tempuh di layar (unit rig, per kedalaman) / laju acuan, jadi irama langkah mengikuti laju nyata | `analisa_kaki.py` pada 30 frame film: rata 4,96 -> 0,93 px/frame, maks 5,8 -> 1,3 px | LULUS |
| G3 | Rambut kaku saat kepala memantul | Tidak ada gerak sekunder | `Pose.hair_sway`: ujung jumput tertinggal dari pantulan kepala saat berjalan, plus sisa gerak kepala saat diam | Uji visual strip | Diterapkan |

Pengujian mesin: 840 lulus, 4 dilewati. Log kaki bisa dinyalakan dengan `RG_KAKI_LOG=<berkas>`; perbaikan G2 bisa dimatikan dengan `RG_KAKI_FIX=0` untuk perbandingan.
