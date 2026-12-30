# Laporan revisi — "Umur 20-an" Episode 2 "Memanen yang Belum Ditanam" (v2)

- v1 diarsipkan utuh (`output/umur20-episode-2-final.mp4` di branch `claude/confident-maxwell-55ckd1`).
- Dialog, urutan cerita, suara, desain tokoh, dan durasi tidak diubah.
- v2 dirender di ruang kerja terisolasi dengan rig yang sama persis dengan v1 (rig berjari dan rambut dari `mesin-bersama` branch itu).

## Uji reproduksi (sebelum mengubah apa pun)
Frame detik 1,0 dan 2,0 yang dirender ulang dengan skrip v1 dibandingkan dengan video v1: PSNR **39,2 dB** dan **39,3 dB** (hampir identik; sisanya derau render dan kompresi). Jadi pipeline setia pada v1, dan perbedaan di v2 hanya berasal dari perbaikan.

## Temuan dan perbaikan

| No | Detik | Masalah | Penyebab | Perbaikan | Tingkat | Status |
|---|---|---|---|---|---|---|
| L1 | semua dialog kafe | Bentuk mulut kadang tidak cocok dengan bunyi (contoh 54,15 dtk: fonem M/B/P, tetapi mulut terbuka lebar) | Viseme ditebak dari ejaan kata, bukan dari suara | Rhubarb Lip Sync 1.13 (MIT) membaca fonem dari rekaman: 356 isyarat untuk Genesis, 83 untuk Riki. Faktor bukaan dan penghalusan asli EP2 dipertahankan supaya gaya akting tetap sama. | PENTING | LULUS (`audit/lipsync_v1_v2.jpg`: A tertutup, F bulat kecil, B celah; satu frame di 54,41 dtk tertinggal karena penghalusan ±30 ms) |
| A1 | seluruh film | Loudness −13,5 LUFS (target −14) | Mix v1 sedikit terlalu keras | Hanya penurunan volume 0,5 dB; suara, dinamika, dan isi tidak berubah | POLES | LULUS (−14,0 LUFS, puncak −2,7 dBTP) |
| R1 | shot dialog | Rig harus memakai aturan siku terbaru | — | Shot kafe dirender ulang dengan rig revisi | PENCEGAHAN | LULUS |

Shot yang tidak berubah dan diambil frame-per-frame dari v1 tanpa filter: sekuens 3D ladang, tinggi, janji, timbangan, keluarga, dan tumbuh. Yang dirender ulang: 1.206 dari 2.351 frame (shot kafe `cu_gen`, `cr2`, `dua`, `cg2`, `truk`, `ots_g`, `tutup`).

## Spesifikasi akhir (diukur)

| Ukuran | v1 | v2 |
|---|---|---|
| Resolusi / fps / codec | 1080×1920, 30, H.264 + AAC | sama |
| Frame / durasi | 2.351 / 78,37 dtk | 2.351 / 78,37 dtk |
| Loudness / true peak | −13,5 LUFS / −2,1 dBTP | −14,0 LUFS / −2,7 dBTP |
| Flicker, frame hitam, beku, clipping, audio bolong | tidak ada | tidak ada |
| Lompatan gambar | 6 (potongan shot) | 6, sama persis (sambungan frame baru dan frame v1 tidak menambah loncatan) |
| Ukuran berkas | 62,6 MB | 63,4 MB (bitrate setara v1, encode dua tahap) |

## Nilai shot dialog (1–10: identitas · dunia 3D · gerak/kontak · ekspresi/lip-sync · material/cahaya · kamera · cerita)
9 · 9 · 8 · 8 · 9 · 8 · 9. Lip-sync naik dari 7 (ejaan) ke 8 (fonem), dengan bukti strip v1 vs v2. Tidak ada kategori di bawah 8.

## Berkas
- `v2/umur20-episode-2-v2.mp4`
- `audit/kontak_v1.jpg`, `audit/kontak_v2.jpg` (1 frame/detik), `audit/lipsync_v1_v2.jpg`
- `sumber/`: `ep2.py` (dengan integrasi Rhubarb), data Rhubarb, rencana dan skrip render/rakit
