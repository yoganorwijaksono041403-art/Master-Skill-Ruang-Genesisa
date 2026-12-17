# Laporan Produksi — Pemerintah Bisa Menyandera Penunggak Pajak?

| Item | Nilai |
|---|---|
| ID proyek | `sandera-pajak` |
| Genre | politics |
| Format | vertical |
| Durasi | 82.61 dtk |
| Video | `renders/sandera-pajak.mp4` |
| Draft | tidak |
| Dibuat | 2026-12-17 14:21 |

## Status tahap produksi

| Tahap | Status | Detail |
|---|---|---|
| idea | done | genre Politik, 14 segmen, format vertical |
| research | done | 8 klaim bersumber |
| script | done | 14 segmen, 168 kata, perkiraan narasi 80 dtk |
| hook | done | hook 11 kata: “Kamu bisa kehilangan kebebasan, bukan karena mencuri, tapi karena utang pajak.” |
| storyboard | done | 14 baris (estimasi) |
| shot_design | done | 14 shot |
| assets | done | plate 8 lingkungan siap |
| voice | done | 82.61 dtk terukur, provider file; storyboard disinkronkan |
| render | done | sandera-pajak.mp4 (24.3 MB, 1295 dtk) |
| qc | done | 13/13 lulus; storyboard storyboard.yaml |
| delivery | done | sandera-pajak.mp4, sandera-pajak.srt, sandera-pajak_thumb.jpg, production_report.md |

## Quality control (otomatis)

| Pemeriksaan | Hasil | Detail |
|---|---|---|
| codec_video | LULUS | h264 yuv420p |
| resolusi | LULUS | 1080x1920 (target 1080x1920) |
| fps | LULUS | 30.00 |
| audio | LULUS | aac 48000Hz 2ch |
| durasi_sinkron | LULUS | video 82.63 dtk vs timeline 82.61 dtk |
| suara_per_segmen | LULUS | semua segmen bersuara |
| puncak_audio | LULUS | -1.3 dBFS |
| loudness | LULUS | -14.5 LUFS |
| frame_hitam | LULUS | tidak ada |
| gerak_nyata | LULUS | tidak ada gambar diam > 1,5 dtk |
| karakter_dalam_bingkai | LULUS | semua pemeran di dalam area aman sepanjang shot (simulasi lintasan); dikoreksi otomatis: ['s1:pengusaha geser_awal', 's2:rg-main geser_awal', 's8:pengusaha geser_awal', 's10:pengusaha jalan_di_tempat'] |
| riset_terverifikasi | LULUS | 8 klaim bersumber |
| gerak_proporsional | LULUS | sesuai takaran adegan |

Contact sheet (1 frame / 2 dtk): `build/qc_contact.jpg` — wajib ditinjau visual sebelum serah terima.

## Storyboard tersinkron (suara → visual)

| Timecode | Suara | Makna | Aksi visual | Lingkungan | Kamera | Transisi |
|---|---|---|---|---|---|---|
| 00:00.00–00:04.91 | Kamu bisa kehilangan kebebasan, bukan karena mencuri, tapi karena utang pajak. | HOOK: warga di balik jeruji — kebebasan hilang bukan karena kejahatan, tapi utang pajak. | pengusaha menunduk (cemas -> putus_asa) | prison_cell (medium) | push_in 0.09 + handheld | cut |
| 00:05.08–00:10.20 | Kedengarannya mustahil, tapi di Indonesia aturannya memang ada, dan namanya penyanderaan. | Sang Don membenarkan: aturannya nyata — memperkenalkan istilah penyanderaan. | rg-main menjelaskan (misterius) [lip-sync]; overlay kinetic | don_study (medium) | push_in 0.07 + handheld | whip |
| 00:10.37–00:19.72 | Dasarnya Undang-Undang Nomor 19 Tahun 1997, yang diubah dengan Undang-Undang Nomor 19 Tahun 2000. | Dasar hukum: UU PPSP 1997 diubah 2000 — garis waktu regulasi. | rg-main presentasi (serius) [lip-sync]; overlay timeline | parliament (medium) | pull_out 0.06 + handheld | dip |
| 00:19.90–00:26.58 | Aturan teknisnya kini ada di Peraturan Menteri Keuangan Nomor 61 Tahun 2023. | Aturan teknis terkini: PMK 61/2023 — garis waktu sampai titik ketiga. | menteri membaca (serius); overlay timeline | ceo_office (medium) | pan_right 0.06 + handheld | fade |
| 00:26.82–00:29.62 | Tapi tidak semua penunggak pajak bisa disandera. | Pembalikan: tidak semua penunggak bisa disandera. | rg-main menggeleng (tajam) [lip-sync]; overlay kinetic | courtroom (medium) | push_in 0.08 + handheld | zoom |
| 00:29.81–00:37.25 | Syaratnya dua sekaligus: utang pajaknya minimal seratus juta rupiah, dan iktikad baiknya untuk melunasi diragukan. | Dua syarat kumulatif: utang ≥ Rp100 juta DAN iktikad baik diragukan (UU 19/2000 Ps. 33). | rg-main count_fingers (strategis) [lip-sync]; overlay list | bank_vault (medium) | drift 0.05 + handheld | cut |
| 00:37.45–00:44.63 | Itu pun baru bisa dilakukan setelah surat paksa lewat empat belas hari, dan ada izin tertulis dari Menteri Keuangan. | Prosedur: lewat 14 hari sejak surat paksa + izin tertulis Menteri Keuangan (berkas diserahkan). | pejabat memberi (serius); menteri menerima (menilai); overlay icons | meeting_room (wide) | push_in 0.05 + handheld | fade |
| 00:44.80–00:49.56 | Masa penyanderaan paling lama enam bulan, dan bisa diperpanjang enam bulan lagi. | Batas waktu: paling lama 6 bulan, dapat diperpanjang 6 bulan. | pengusaha duduk (lelah); overlay stat | prison_cell (medium) | lower 0.06 + handheld | dip |
| 00:49.77–00:56.35 | Yang jarang disadari, ini bukan hukuman pidana, melainkan upaya terakhir agar utang pajak dilunasi. | Pembalikan utama: ini alat paksa penagihan, bukan pidana. | rg-main wag_finger (tajam) [lip-sync]; overlay kinetic; overlay kinetic | courtroom (medium) | orbit_left 0.07 + handheld | zoom |
| 00:56.53–01:00.61 | Begitu utang dan biaya penagihannya lunas, ia bisa dilepaskan. | Begitu utang + biaya penagihan lunas, penanggung pajak dilepas. | pengusaha walk_out (terharu); overlay icon | prison_cell (medium) | rise 0.06 + handheld | fade |
| 01:00.79–01:05.53 | Di satu sisi, negara butuh taring agar kewajiban pajak tidak diabaikan. | Sisi negara: perlu alat tegas agar kewajiban pajak dipatuhi. | politisi kepal_atas (determinasi); overlay icon | parliament (medium) | push_in 0.06 + handheld | whip |
| 01:05.70–01:12.13 | Di sisi lain, mengekang kebebasan warga adalah kewenangan besar, dan masyarakat berhak mempertanyakan batasnya. | Sisi warga: mengekang kebebasan = kewenangan besar; publik berhak mempertanyakan batasnya. | pria_modern rub_chin (skeptis); wanita_modern berpikir (curiga); overlay icon | kampung_gang (wide) | pan_left 0.06 + handheld | whip |
| 01:12.35–01:18.10 | Jadi menurutmu, ini penegakan hukum yang perlu, atau kewenangan yang harus diawasi sangat ketat? | Pertanyaan terbuka berimbang: dua pilihan tampil setara (tanpa memihak). | rg-main tilt_curious (bijaksana) [lip-sync]; overlay icons | don_study (medium) | orbit_right 0.07 + handheld | dip |
| 01:18.27–01:20.71 | Tulis pendapatmu di kolom komentar. | Ajakan komentar — Sang Don menunjuk ke penonton. | rg-main menunjuk (percaya_diri) [lip-sync]; overlay kinetic | don_study (medium) | rise 0.06 + handheld | cut |

## Riset & sumber

- Penanggung pajak dapat disandera (dikekang sementara kebebasannya) karena utang pajak — penyanderaan/gijzeling.
  - Republik Indonesia (2000). Undang-Undang Nomor 19 Tahun 2000 tentang Perubahan atas UU Nomor 19 Tahun 1997 tentang Penagihan Pajak dengan Surat Paksa, Pasal 33. JDIH Kemenkeu. https://jdih.kemenkeu.go.id/fullText/2000/19TAHUN2000UU.htm
  - Hukumonline (Klinik). Aturan Penyanderaan bagi yang Tak Bayar Pajak. https://www.hukumonline.com/klinik/a/aturan-penyanderaan-bagi-yang-tak-bayar-pajak-cl4361
  - Direktorat Jenderal Pajak. Mengenal Gijzeling, Upaya Terakhir Penagihan Pajak. https://www.pajak.go.id/en/node/100384
- Dasar hukumnya UU 19/1997 tentang PPSP sebagaimana diubah UU 19/2000; aturan teknis terkini PMK 61/2023.
  - Republik Indonesia (2000). Undang-Undang Nomor 19 Tahun 2000 tentang Perubahan atas UU Nomor 19 Tahun 1997 tentang Penagihan Pajak dengan Surat Paksa, Pasal 33. JDIH Kemenkeu. https://jdih.kemenkeu.go.id/fullText/2000/19TAHUN2000UU.htm
  - Kementerian Keuangan (2023). PMK Nomor 61 Tahun 2023 tentang Tata Cara Pelaksanaan Penagihan Pajak. JDIH BPK. https://peraturan.bpk.go.id/Details/254091/pmk-no-61-tahun-2023
  - Hukumonline (Klinik). Aturan Penyanderaan bagi yang Tak Bayar Pajak. https://www.hukumonline.com/klinik/a/aturan-penyanderaan-bagi-yang-tak-bayar-pajak-cl4361
- Syarat kumulatif: utang pajak sekurang-kurangnya Rp100.000.000 dan diragukan iktikad baiknya dalam melunasi.
  - Republik Indonesia (2000). Undang-Undang Nomor 19 Tahun 2000 tentang Perubahan atas UU Nomor 19 Tahun 1997 tentang Penagihan Pajak dengan Surat Paksa, Pasal 33. JDIH Kemenkeu. https://jdih.kemenkeu.go.id/fullText/2000/19TAHUN2000UU.htm
  - Katadata. DJP Bisa Sandera WP yang Punya Utang Pajak Minimal Rp 100 Juta. https://katadata.co.id/finansial/makro/6b1fc185064f0/djp-bisa-sandera-wp-yang-punya-utang-pajak-minimal-rp-100-juta
  - DDTCNews (2026). DJP Bisa Sandera Penunggak Pajak, Ini Syarat dan Ketentuannya. https://news.ddtc.co.id/berita/nasional/1824887/djp-bisa-sandera-penunggak-pajak-ini-syarat-dan-ketentuannya
  - Republik Indonesia (2000). PP Nomor 137 Tahun 2000 tentang Tempat dan Tata Cara Penyanderaan, Rehabilitasi Nama Baik Penanggung Pajak, dan Pemberian Ganti Rugi. pajak.go.id. https://www.pajak.go.id/en/node/57579
- Penyanderaan baru dapat dilakukan bila utang tidak dilunasi setelah lewat 14 hari sejak Surat Paksa diberitahukan, dan berdasarkan Surat Perintah Penyanderaan setelah izin tertulis Menteri Keuangan (pajak pusat) atau Gubernur (pajak daerah).
  - Republik Indonesia (2000). PP Nomor 137 Tahun 2000 tentang Tempat dan Tata Cara Penyanderaan, Rehabilitasi Nama Baik Penanggung Pajak, dan Pemberian Ganti Rugi. pajak.go.id. https://www.pajak.go.id/en/node/57579
  - Direktorat Jenderal Pajak (2015). Siaran Pers: penyanderaan berdasarkan Surat Izin Penyanderaan dari Menteri Keuangan. https://www.pajak.go.id/sites/default/files/d7//Siaran%20Pers%20Penunggak%20Pajak%20di%20Kelapa%20Gading%20Disandera%20di%20Lapas%20Salemba.pdf
  - Hukumonline (Klinik). Aturan Penyanderaan bagi yang Tak Bayar Pajak. https://www.hukumonline.com/klinik/a/aturan-penyanderaan-bagi-yang-tak-bayar-pajak-cl4361
- Masa penyanderaan paling lama 6 bulan sejak ditempatkan dan dapat diperpanjang paling lama 6 bulan.
  - Republik Indonesia (2000). Undang-Undang Nomor 19 Tahun 2000 tentang Perubahan atas UU Nomor 19 Tahun 1997 tentang Penagihan Pajak dengan Surat Paksa, Pasal 33. JDIH Kemenkeu. https://jdih.kemenkeu.go.id/fullText/2000/19TAHUN2000UU.htm
  - Republik Indonesia (2000). PP Nomor 137 Tahun 2000 tentang Tempat dan Tata Cara Penyanderaan, Rehabilitasi Nama Baik Penanggung Pajak, dan Pemberian Ganti Rugi. pajak.go.id. https://www.pajak.go.id/en/node/57579
  - DDTCNews (2026). DJP Bisa Sandera Penunggak Pajak, Ini Syarat dan Ketentuannya. https://news.ddtc.co.id/berita/nasional/1824887/djp-bisa-sandera-penunggak-pajak-ini-syarat-dan-ketentuannya
- Penyanderaan bukan hukuman pidana, melainkan upaya terakhir penagihan pajak.
  - DDTCNews (2026). Bukan Hukuman Pidana, Ini Kata DJP soal Penyanderaan untuk Tagih Pajak. https://news.ddtc.co.id/berita/nasional/1823091/bukan-hukuman-pidana-ini-kata-djp-soal-penyanderaan-untuk-tagih-pajak
  - Direktorat Jenderal Pajak. Mengenal Gijzeling, Upaya Terakhir Penagihan Pajak. https://www.pajak.go.id/en/node/100384
- Penanggung pajak dilepas bila utang pajak dan biaya penagihan telah dibayar lunas (Pasal 35 UU PPSP; Pasal 73 PMK 61/2023).
  - Hukumonline (Klinik). Aturan Penyanderaan bagi yang Tak Bayar Pajak. https://www.hukumonline.com/klinik/a/aturan-penyanderaan-bagi-yang-tak-bayar-pajak-cl4361
  - DDTCNews (2026). Sempat Disandera, WP Ini Bebas setelah Bayar Utang Pajak Rp25,4 M. https://news.ddtc.co.id/berita/daerah/1816622/sempat-disandera-wp-ini-bebas-setelah-bayar-utang-pajak-rp254-m
- Perdebatan kewenangan negara vs perlindungan hak warga.
  - Framing editorial berimbang RUANG GENESIS; tidak menyatakan posisi.

## Checklist QC manusia (PART 12)

- [ ] Hook menarik dan dibuktikan isi video (tanpa clickbait palsu)
- [ ] Cerita logis, klimaks & kesimpulan jelas
- [ ] Fakta terverifikasi, tidak ada kutipan karangan
- [ ] Karakter konsisten dengan Character Bible
- [ ] Visual relevan dengan narasi di setiap shot
- [ ] Karakter benar-benar bergerak; kamera bergerak sesuai makna
- [ ] Subtitle tepat & terbaca; audio–visual sinkron
- [ ] Tidak ada visual berulang tanpa alasan, frame rusak, atau kosong
- [ ] File final dapat diputar
