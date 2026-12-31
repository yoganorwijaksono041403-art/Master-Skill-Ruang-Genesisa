# Evolusi dan penyatuan

Catatan penyatuan 31 Desember 2026: dari mana kemampuan ini berasal, konflik apa yang diselesaikan, apa yang tidak ikut.

## 1. Perjalanan mutu

| Tahap | Karya | Yang dipelajari dan dipertahankan |
|---|---|---|
| Paket awal | studio narasi 2.5D (Sang Don) | orkestrasi, 28 genre, lingkungan Blender, riset, pengenalan tokoh, validator, tes |
| Video narasi 25–27 Des | motion graphics, sinematik | grafis bervolume, subtitle mengikuti kata, tanpa teks ganda |
| Film krisis rupiah 27 Des | dialog Genesis–Riki–Dimas | gerak minimal, wajah asli tanpa pupil, pengendara wajib, pejalan ke arah wajahnya |
| Umur 20-an EP1–EP2 28 Des | kafe, sekuens 3D | bibir per fonem, IK siku, audit per detik, larangan `-shortest` |
| BLACKOUT 28 Des | 11 menit, banyak tempat | tes naskah otomatis, larangan kedip cepat, pementasan ulang |
| The Fake Rich EP1 29–30 Des | 161 shot, ponsel, mobil | layar ponsel, tokoh perempuan, penyelarasan per huruf, pelat fiksi |
| Bertahun-Tahun Bersamamu 29–30 Des | 5 adegan, BMW, kafe | desain v4, rambut lukis, suara mobil terdengar di HP, limiter 192 kHz, pergantian ekspresi halus. **Standar mutu saat ini** |

## 2. Konflik aturan dan pemenangnya

| Hal | Versi lama | Yang berlaku | Dasar |
|---|---|---|---|
| Tangan close-up | jari sederhana di medium/close-up (directive 28 Des) | **bulat di semua ukuran** | "Tetap bulat" (30 Des), sesudah melihat uji jari |
| Tokoh | rig 3D penuh | **2.5D** | ditolak 29 Des |
| Musik | wajib tiap adegan (27 Des) | **hanya bila diminta** | directive 28 Des, diulang di naskah berikutnya |
| Raka | topi hitam | **tanpa topi** | 29 Des |
| Pendengar | mengangguk di akhir kalimat | **diam, menoleh** | aturan gerak minimal; anggukan otomatis dihapus dari mesin |
| Mulut mode narasi | bukaan dari volume | **bentuk per bunyi** | standar akting; mode narasi kini memakai fonem yang sama |
| Genesis | dingin, jarang tersenyum | **hangat dan tenang**, tetap minimal | karakter 27 dan 30 Des |
| Panjang shot | ≤ 9 dtk | **≤ 5 dtk tanpa perubahan bermakna** | directive 28 Des |
| Loudness | −20…−10 LUFS, puncak −0,5 | **−14 LUFS, ≤ −1 dBTP** | directive 28 Des |
| Suara tokoh | daftar rencana lama | **pilihan pengguna** | 30 Des, `config/suara-tokoh.yaml` |
| Mobil Genesis | bodi buatan sendiri | **Car Concept** pada film "Pakai Car Concept saja" | 30 Des; model M3 buatan sendiri tetap tersedia |
| Skill | dua plugin lama + salinan per sesi | **satu skill ini** | permintaan penyatuan |

## 3. Asal bagian

| Bagian | Sumber yang menang | Alasan |
|---|---|---|
| Rambut, busana pria, warna v4 | sesi desain tokoh yang disetujui | satu-satunya yang disetujui pengguna |
| Rambut & busana perempuan | The Fake Rich | paling lengkap dan sudah dirender |
| Grafis, overlay, genre | paket narasi terbaru | superset versi lain |
| Akting, komposit, suasana | Bertahun-Tahun Bersamamu | hasil akhir terbaik |
| Bibir | fonem MBROLA + CTC | geseran median 1 frame pada The Fake Rich |
| Layar ponsel | The Fake Rich, ditulis ulang generik | isi lama terikat satu episode |

## 4. Tidak ikut, beserta alasannya

| Hal | Alasan |
|---|---|
| Rig tokoh 3D | ditolak pengguna |
| Tangan berjari | ditolak dua kali; komposit selalu membuangnya |
| `burden.py` (metafora beban) | berkas sumber tidak ditemukan di repo mana pun |
| `story_graphics.py` asli | sumber hilang; `clip` dipulihkan dari patch, `photo` dan sinar **ditulis ulang**, jadi bisa berbeda dari aslinya |
| Set khusus satu film (ladang, lomba, papan) | terikat adegan dan skrip episodenya; masih ada di branch asal |
| Rhubarb Lip Sync | digantikan fonem MBROLA dan CTC yang lebih tepat untuk bahasa Indonesia; bisa dipasang lagi bila perlu |
| Skrip per episode (`film.py`, `episode.py`, …) | digantikan `film.yaml` + mesin umum |

## 5. Riwayat yang tidak bisa diakses

- Isi percakapan claude.ai biasa: tidak tersedia; yang terbaca hanya catatan memori.
- Transkrip sesi lain hanya terbaca sebagian. Penyatuan ini bersandar pada berkas di semua branch repo dan catatan memori proyek.
- Beberapa video jadi lama tidak tersimpan di repo, sehingga mutunya dinilai dari laporan dan kode, bukan dari videonya.

## 6. Perubahan berikutnya

Tulis di sini: tanggal · aturan/kemampuan · yang diganti · alasan · bukti uji.
