# Laporan revisi — "Umur 20-an, Tuntutan Usia 40" Episode 1 (v2)

- v1 disimpan utuh (`v1/umur20-episode-1-final.mp4`).
- v2 dirender di folder versi baru: `v2/umur20-episode-1-v2.mp4`.
- Dialog, urutan cerita, suara, desain tokoh, dan durasi bicara tidak diubah. Audio v1 disalin apa adanya tanpa encode ulang.
- Yang dirender ulang hanya shot yang berubah. Shot montase yang tidak berubah (garis, tuntut, fondasi, jadi, m_kantor, m_baca, ortu) diambil frame-per-frame dari v1 tanpa filter.

## Spesifikasi akhir (diukur)

| Ukuran | v1 | v2 |
|---|---|---|
| Resolusi / fps / codec | 1080×1920, 30, H.264 + AAC 48 kHz | sama |
| Frame / durasi | 3.172 / 105,73 dtk | 3.172 / 105,73 dtk |
| Loudness / true peak | −14,9 LUFS / −1,2 dBTP | sama (audio tidak diubah) |
| Flicker, clipping, audio bolong | tidak ada | tidak ada |
| Frame hitam | 0 | 2 (fade-in dari hitam di 0,07 dtk pertama, disengaja) |
| Frame beku ≥ 1,5 dtk | **ada** (end card, frame 3101, ±3 dtk) | **tidak ada** |

## Temuan, penyebab, perbaikan

| No | Detik | Masalah | Penyebab | Perbaikan | Tingkat | Status |
|---|---|---|---|---|---|---|
| K1 | 73,0–73,5 | Lengan saling menembus saat berjabat tangan | Kedua tokoh memakai aksi gestur generik; target tangan bersilangan | Pose jabat khusus: tampak samping, tangan bertemu di tengah, guncangan kecil | KRITIS | LULUS (`audit/v2/banding_final.jpg`) |
| K2 | 16,7–17,2 | Tangan bola di samping ponsel, tidak menggenggam | Bola tangan di plate 3D diletakkan di sisi layar | Tangan dipindah ke depan sudut bawah ponsel + ibu jari di tepi layar (2 putaran) | KRITIS | LULUS sebagian: sudah memegang, tetapi tanpa jari (lihat catatan) |
| F3 | 11,6–12,5 | Siku Genesis terlipat ke atas (chicken wing) di meja kasir | Target tangan tampak depan tidak punya solusi IK alami | Gestur dibuang (tidak punya alasan cerita) | PENTING | LULUS |
| F6 | 76–79 | Punuk di bahu Riki | Dicek numerik: siku sudah di bawah; punuk adalah bahu jauh dalam tampak tiga perempat | Diturunkan menjadi POLES, tidak diubah | POLES | Bukan cacat IK |
| P1 | 1,8–4,5 | Judul menutupi kaki Genesis yang berjalan | Judul diletakkan di sepertiga bawah | Judul dipindah ke atas, di atas papan KAFE (3 putaran) | POLES | LULUS |
| P2 | 103–106 | End card beku 3 detik | Kartu statis | Dorongan kamera pelan (zoom 4%) | POLES | LULUS (QC: tidak ada frame beku) |
| L1 | semua dialog | Mulut buka-tutup tanpa bentuk fonem | Mulut digerakkan oleh volume suara saja | Rhubarb Lip Sync 1.13 (MIT): bentuk A–H per fonem (M/B/P tertutup, O/U membulat, A/E terbuka) | PENTING | LULUS: strip 15 frame (28,00–28,93 dtk) cocok dengan isyarat Rhubarb, A = garis tertutup, B = celah, C = terbuka, X = tanpa mulut; satu frame (28,47) sudah tertutup karena suara melemah (`audit/v2/lipsync_28s.jpg`) |
| B1 | 0–11 | **Cacat baru dari revisi sendiri:** tulisan "BERSAMBUNG" ikut muncul di adegan pembuka | Syarat penyembunyian logo saya gabungkan ke cabang end card | Syarat dipisah, 3 segmen (frame 0–450) dirender ulang | KRITIS | LULUS (frame 2,6 dtk bersih) |
| B2 | 0–105 | **Cacat proses:** 4 frame hilang saat perakitan | Penggabungan `-c copy` lalu mux dengan `-shortest` memotong video ke panjang audio (5 ms lebih pendek) | Gabung dengan encode ulang laju tetap, mux tanpa `-shortest` | KRITIS | LULUS (3.172 frame, sama dengan v1) |

## Nilai per shot penting (1–10, kategori: identitas · dunia 3D · gerak/kontak · ekspresi/lip-sync · material/cahaya · kamera/kontinuitas · cerita)

| Shot | Nilai | Bukti / alasan nilai di bawah 8 |
|---|---|---|
| Pembuka luar kafe (0–5 dtk) | 9 · 9 · 8 · 8 · 9 · 9 · 9 | Judul tidak lagi menutupi tokoh |
| Kasir (11–13 dtk) | 9 · 9 · 8 · 8 · 9 · 8 · 9 | Gestur janggal dibuang |
| Ponsel ECU (16–18 dtk) | 9 · 9 · **7** · 8 · 9 · 9 · 9 | Gerak/kontak 7: tangan sudah memegang sudut ponsel, tetapi masih bola tanpa jari |
| Dialog meja (20–60 dtk) | 9 · 9 · 8 · 8 · 9 · 8 · 9 | Lip-sync diverifikasi per frame terhadap isyarat fonem |
| Jabat tangan (73 dtk) | 9 · 9 · 8 · 8 · 9 · 8 · 9 | Tangan bertemu di tengah, tidak menembus |
| End card (103–106 dtk) | 9 · – · – · – · 9 · 9 · 9 | Tidak beku lagi |

Satu kategori masih di bawah 8 dan dilaporkan apa adanya: **jari pada close-up ponsel.** Ada konflik permintaan. Tanggal 27-12-2026 kamu menolak jari ("malah tambah jelek… biarkan tangannya bulat"), sedangkan directive terbaru meminta jari pada close-up saat memegang benda. Saya mengikuti penolakan yang eksplisit dan tetap memakai tangan bulat.

## Berkas
- Film final: `v2/umur20-episode-1-v2.mp4` (rilis 51,7 MB, H.264 dua tahap 3,7 Mbps setara v1; master CRF 16 berukuran 205 MB tidak di-commit karena batas GitHub 100 MB)
- Bukti: `audit/banding_final.jpg` (v1 vs v2 di titik perbaikan), `audit/lipsync_28s.jpg`, `audit/kontak_per_detik.jpg` (1 frame per detik, seluruh film)
