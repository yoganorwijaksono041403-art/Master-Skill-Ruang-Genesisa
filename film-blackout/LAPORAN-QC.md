# Laporan audit & QC - BLACKOUT Part 1

Film BLACKOUT sebelumnya **belum ada** (hanya skenario), jadi tidak ada versi lama untuk dibandingkan. Audit dilakukan pada film ini sendiri: pratinjau -> render -> satu frame per detik dari seluruh video akhir -> pengukuran -> perbaikan.

## Temuan dan perbaikan
Timecode menurut film akhir.

| No | Timecode | Bukti | Masalah | Penyebab | Perbaikan | Prioritas | Status |
|---|---|---|---|---|---|---|---|
| 1 | Scene 2 | tes `test_pembicara_terlihat` | Bibir tiga direktur tidak akan bergerak | id `bo_dk` terpotong menjadi `bok` | pengenal tokoh dikoreksi | KRITIS | selesai |
| 2 | 04:25-04:29, 09:24-09:28 | `qc.py`: 27 lonjakan terang, 6x per detik | Lampu RS berkedip cepat, berisiko fotosensitif | fungsi `kedip` | meredup perlahan; shot 68 & 153 dirender ulang | KRITIS | selesai |
| 3 | 10:30-10:33 | shot 172 | Rumah tetangga padam tidak terlihat, tertutup Genesis | pementasan | jendela padam satu per satu, Genesis digeser | PENTING | selesai |
| 4 | 08:01-08:04 | shot 126 | Pelayan mengantar pesanan nyaris tak tampak | jalur di belakang Genesis | jalur di belakang meja | PENTING | selesai |
| 5 | Scene 1, 3 | pratinjau | Siku terbalik saat tangan terangkat | arah tekuk IK | dikunci ke bawah | PENTING | selesai |
| 6 | Scene 6 | pratinjau | Sandaran kursi menutupi wajah | kursi terbalik | set diperbaiki, plat dirender ulang | PENTING | selesai |
| 7 | Scene 5, 6 | pratinjau | Tokoh perempuan tampak belakang berwajah kosong | rambut/hijab tak punya tampak belakang | pementasan diubah | PENTING | dihindari, mesin belum |
| 8 | Scene 9 | plat | Kap lampu menyala saat listrik padam | bahan | bahan versi padam | PENTING | selesai |
| 9 | Scene 1, 2, 5 | plat | Langit putih polos | pencahayaan | pencahayaan diturunkan | PENTING | selesai |
| 10 | Scene 8 | plat | Kemasan toko polos seperti mainan | tekstur | 9 label kemasan | PENTING | selesai |
| 11 | 07:12-07:14 | urutan M3 | Kaliper merah ikut berputar | menyatu di tekstur velg | belum | POLES | **belum** |
| 12 | 02:25-02:27 | shot 35 | Tokoh terpotong tepi kiri | layar ATM diprioritaskan | belum | POLES | **belum** |
| 13 | 08:03 | shot 126 | Pelayan berputar menghadap depan dalam satu frame | pose jalan ke berdiri | belum | POLES | **belum** |

## Ukuran akhir
| Ukuran | Hasil |
|---|---|
| Format | 1080x1920, 30 fps, H.264, AAC, 11:23 |
| Frame | 20492 dari 20492 yang diharapkan |
| Frame hitam | 48 (1,6 dtk): server padam di akhir Scene 4, disengaja |
| Frame beku >1 dtk | 3, semuanya kartu teks penutup |
| Kilat | 2, momen listrik padam di kamar Genesis, disengaja |
| Loudness | -14.03 LUFS |
| True peak | -1.41 dBTP |
| Tes otomatis | 8 dari 8 lulus |

## Nilai (dari frame yang dilihat, bukan otomatis)

| Kategori | Nilai | Alasan |
|---|---|---|
| Konsistensi tokoh | 9 | desain terkunci; Raka, Risky, Dimas memakai v4 |
| Gerak tubuh | 8 | satu gestur per kalimat penting, pendengar diam |
| Ekspresi | 8 | berganti halus per baris |
| Lip-sync | 8 | per huruf dari ASR; hanya pembicara |
| Interaksi tangan | **6** | tangan bola tanpa jari saat memegang ponsel; versi berjari pernah ditolak pengguna |
| Realisme fisik | 8 | roda, ban, langkah, bayangan kontak |
| Kesatuan lingkungan | 8 | tokoh diberi cahaya per set |
| Cahaya & material | 9 | HDRI 8K, PBR |
| Sinematografi | 8 | 188 shot; beberapa sudut kafe berulang |
| Cerita & emosi | 8 | tiap kalimat punya gambar |

**Interaksi tangan di bawah target 8**, jadi menurut aturan ketat film ini belum lulus penuh di kategori itu.

Keputusan pengguna 30-12-2026: tangan **tetap bulat** di semua ukuran shot. Jadi bentuk bola adalah gaya yang disengaja, bukan cacat yang harus diperbaiki. Nilai 6 dibiarkan apa adanya karena dinilai sebelum keputusan itu.

## Batasan yang perlu diketahui
- Penilaian audio dari pengukuran dan ASR, bukan didengar manusia.
- Tempat asing: jalan "New York" dan "Jakarta pagi" memakai HDRI kota lain; hanya udara Jakarta malam yang foto asli Jakarta.
- Hanya Genesis bersuara ElevenLabs; suara lain sintetis gratis dan emosinya di bawah aktor.
