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

## 1b. Audit semua video yang tersimpan (31 Des 2026)

31 versi video ditemukan di 6 branch, termasuk yang sudah digantikan. 30 dapat dibuka dan diperiksa: diukur seluruhnya, dan 25 karya yang isinya berbeda
dilihat lewat 32 cuplikan merata per video. Satu (versi pertama BLACKOUT, 10,5 MB) berkasnya terpotong sejak diunggah; penggantinya utuh.
"Terang" = rata-rata 0–255, "gelap" = bagian video yang nyaris hitam, "potongan" = lompatan gambar per menit yang terdeteksi (perkiraan, 6 cuplikan/dtk).

| Karya | Durasi | Terang | Gelap | Potongan/mnt | Sudut terlama | Terbaik di | Kelemahan yang terlihat |
|---|---|---|---|---|---|---|---|
| Sandera Pajak (17 Des) | 83 dtk | 50 | 2% | 13 | 9,7 dtk | kait cerita, jeruji depan | tokoh berdiri diam, sudut lama, teks menimpa |
| Orang Tua & Gen Z (22 Des) | 133 dtk | 77 | 0% | 10 | 10,0 dtk | ruang rumah beragam | potongan paling jarang, tokoh pajangan |
| Tiga Warga Batam (23 Des) | 109 dtk | 63 | 1% | 21 | 5,5 dtk | kostum warga, kerumunan | garis tepi tokoh terlalu menyala |
| Kehidupan Laki-laki (26–29 Des) | 105 dtk | 73 | 1% | 27 | 5,5 dtk | **metafora 3D**, tempo | pembuka terlalu gelap |
| CBDC (27–29 Des) | 91 dtk | 71 | 3% | 26 | 4,3 dtk | **properti 3D**, simbol jelas | beberapa kata tertutup |
| Umur 20-an EP1 v1→v4 | 106 dtk | 51 | 2% | 18→23 | 8,7→6,8 dtk | percakapan kafe; v4 memberi Riki identitas | kafe cokelat seragam |
| Umur 20-an EP2, EP3 | 78, 88 dtk | 59, 49 | 3% | 17, 23 | 8,7, 8,2 dtk | set simbolis (cincin, lintasan) | sudut Genesis berulang |
| Paling Sederhana, sampel | 68 dtk | 50 | **16%** | 6 | 13,8 dtk | ide pembayaran tersembunyi | gelap, statis |
| The Fake Rich EP1 | 400 dtk | 57 | 4% | 26 | 14,7 dtk | **layar ponsel, kabin, perempuan** | garis tepi tebal di kabin |
| Uji mobil (30 Des) | 13 dtk | 43 | 0% | – | – | **fisika dan suara mobil** | – |
| BLACKOUT Part 1 (30 Des) | 683 dtk | **76** | 7% (listrik padam, disengaja) | 16 | 11,8 dtk | **ragam lokasi, siang hari, layar hidup** | tangan memegang ponsel |

**Yang paling menaikkan mutu**, terlihat dari perbandingan di atas:
1. Tempo: dari 10–13 menjadi 23–27 potongan per menit, dan sudut diam terlama dari 10 menjadi 4–7 detik.
2. Lokasi: dari satu ruang per adegan menjadi puluhan tempat nyata (HDRI + properti berskala nyata).
3. Identitas: rambut, busana, dan bentuk mata berbeda per tokoh, sehingga tokoh dikenali tanpa teks.
4. Cahaya: adegan gelap tetap punya satu sumber cahaya di wajah. Video dengan 16% frame nyaris hitam terasa kosong.
Video terbaru tidak otomatis terbaik: metafora 3D terbaik ada di "Laki-laki" dan CBDC, layar ponsel di The Fake Rich, lokasi di BLACKOUT.

## 1c. Dipulihkan pada putaran kedua (31 Des)

Penyatuan pertama melewatkan beberapa kemampuan karena dianggap terikat satu episode. Setelah semua kode di 7 branch dibandingkan per berkas, ini yang dibawa masuk:

| Kemampuan | Asal | Tempat sekarang |
|---|---|---|
| Lebih dari 110 sudut lokasi (`kota:`) | BLACKOUT, The Fake Rich | `scripts/film/set/kota/` |
| Layar hidup di dalam set | BLACKOUT | `scripts/film/layar_set.py` |
| 14 suasana suara lokasi | BLACKOUT | `scripts/film/suasana.py` |
| Lintasan lari, podium, ladang, cincin, daftar periksa | Umur 20-an EP2–EP3 | `scripts/film/set/sets_umur20b.py` |
| Properti metafora 3D | CBDC, "Laki-laki" | `scripts/film/set/properti.py` |
| Mobil bergerak di `film.yaml` | Bertahun-Tahun Bersamamu | `scripts/film/plat_mobil.py`, `fisika_mobil.py` |
| Lari, pengukur hentakan gerak | EP3; ambang dari The Fake Rich v2 | `adegan.py`, `ukur_gerak.py` |

## 1d. Akting sinematik (31 Des)

Audit sebelum perubahan: tokoh duduk hanya bernapas ±3 piksel, berdiri hanya sekali pindah tumpuan, pendengar membeku di antara tolehan, kepala tidak
bisa miring (nilai miring hanya menggeser 0,08 satuan per derajat), rambut lukis diam, lingkungan diam, kamera hanya zoom lurus 4,5%.
Ditambahkan: `hidup.py` (jadwal gerak per adegan, emosi, watak, pegas susulan), kepala miring sungguhan, `alam.py`, gerak kamera per isi shot, urutan 3D pintu dan
espresso, pemeriksaan membeku/serempak/berulang. Desain tokoh tidak berubah: tes kunci desain memakai pose beku dari versi sebelumnya dan lulus.

## 2. Konflik aturan dan pemenangnya

| Hal | Versi lama | Yang berlaku | Dasar |
|---|---|---|---|
| Tangan close-up | jari sederhana di medium/close-up (directive 28 Des) | **bulat di semua ukuran** | "Tetap bulat" (30 Des), sesudah melihat uji jari |
| Tokoh | rig 3D penuh | **2.5D** | ditolak 29 Des |
| Musik | wajib tiap adegan (27 Des) | **hanya bila diminta** | directive 28 Des, diulang di naskah berikutnya |
| Raka | topi hitam | **tanpa topi** | 29 Des |
| Gerak tubuh | seminimal mungkin, tubuh diam total (27–28 Des) | **selalu hidup: gerak mikro bergantian menurut emosi dan watak** | standar ADVANCED CINEMATIC CHARACTER ANIMATION, 31 Des. Yang dipertahankan dari aturan lama: halus, bertujuan, tidak seperti robot |
| Pendengar | mengangguk di akhir kalimat → lalu diam total | **tetap bergerak halus, sesekali mengangguk** | 31 Des: "tidak boleh terlihat membeku seperti patung" |
| Gestur tangan | hanya bila ditulis | **otomatis dari makna kata; yang ditulis menang** | 31 Des |
| Kamera | dorongan kecil seragam | **jenis gerak dipilih dari isi shot** | 31 Des: "Jangan menggunakan kamera statis terus-menerus" |
| Mulut mode narasi | bukaan dari volume | **bentuk per bunyi** | standar akting; mode narasi kini memakai fonem yang sama |
| Genesis | dingin, jarang tersenyum | **hangat dan tenang**, tetap minimal | karakter 27 dan 30 Des |
| Panjang shot | ≤ 9 dtk | **≤ 5 dtk tanpa perubahan bermakna** | directive 28 Des |
| Loudness | −20…−10 LUFS, puncak −0,5 | **−14 LUFS, ≤ −1 dBTP** | directive 28 Des |
| Suara tokoh | daftar rencana lama | **pilihan pengguna** | 30 Des, `config/suara-tokoh.yaml` |
| Logo merek | tampil di The Fake Rich atas permintaan pengguna | **tanpa logo** untuk karya lain | aturan umum pengguna; pengecualian hanya film itu |
| Mobil Genesis | bodi buatan sendiri | **Car Concept** pada film "Pakai Car Concept saja" | 30 Des; model M3 buatan sendiri tetap tersedia |
| Skill | dua plugin lama, lalu satu skill tanpa modul | **satu pusat + modul terpisah** | 31 Des: "Bangun ekosistem skill modular" |
| Gaya 2D kartun | modul uji | **tidak dipakai kecuali diminta** | ditolak pengguna 31 Des |
| Motion graphics tanpa tokoh | uji-grafis versi pertama | **narator utama selalu tampil** | 31 Des: "setiap animasi motion grapich harus ada narator utama ruang genesis" |
| Logo di hasil render | tanda air dan kartu penutup | **bersih, tanpa logo** | 31 Des: pengguna memasang logo sendiri |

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
| Kabin mobil The Fake Rich, properti uang/dompet/ponsel CBDC | model kabin (BHP3D) dan sebagian gambarnya tidak lengkap di repo; `layar.py` dan kabin tampak depan `parkir:` menggantikan |
| Kode The Fake Rich v2 dan "Enam Tahun" (menyetir, tampak belakang Genesis, gelas kaca, cermin) | hanya ada di kontainer sesi masing-masing, belum pernah masuk GitHub |
| Rhubarb Lip Sync | digantikan fonem MBROLA dan CTC yang lebih tepat untuk bahasa Indonesia; bisa dipasang lagi bila perlu |
| Skrip per episode (`film.py`, `episode.py`, …) | digantikan `film.yaml` + mesin umum |

## 5. Cakupan pemeriksaan (17–31 Des 2026)

| Sumber | Ditemukan | Diperiksa |
|---|---|---|
| Sesi Claude Code | 6 | 6: tiga lewat laporan lengkapnya; dua dibaca mundur sebagian (sampai 30 Des pagi); satu sesi penyatuan ini |
| Branch GitHub | 9 | 9; 1.953 entri berkas didaftar |
| Kode Python | 199 berkas berbeda di 7 branch lain | dibandingkan menurut nama dan isi; yang terkait mutu dibaca |
| Video | 31 versi | 30 diukur, 25 karya dilihat lewat 32 cuplikan per video |
| Skill | 3: ZIP 17 Des, `SKILL.md` 45 KB dari ZIP itu (3 salinan), skill ini | 3; plugin di akun claude.ai masih versi 17 Des |
| Memori proyek | 17 | 17 |

**Berkas asli tidak diubah.** Semua branch lama tetap utuh di GitHub, ZIP skill pertama tersimpan di `arsip/`, dan mesin lama ada di `arsip/mesin-bersama/`.
Untuk melihat karya lama: `git ls-tree -r --name-only origin/<branch>` lalu `git show origin/<branch>:<berkas>`.

**Yang tidak bisa diakses**
- Isi percakapan claude.ai biasa: hanya catatan memorinya.
- Seluruh transkrip sesi kata demi kata: hanya sebagian yang dibaca.
- Kode The Fake Rich v2 dan "Enam Tahun": hanya ada di kontainer sesinya.
- Video "Ucapan Natal", "5 Beban", dan "Semua Hanyalah Sementara": tidak tersimpan; hanya kode dan naskahnya.
- Audio: diukur, tidak didengar.

## 6. Ekosistem modular (31 Des 2026)

Versi sebelum perubahan ini tersimpan utuh di riwayat Git (commit `93512b2`). Tidak ada berkas lama yang dihapus.

| Yang berubah | Sebelumnya | Sekarang | Bukti |
|---|---|---|---|
| Pemilihan cara kerja | dipilih manual dari tabel | `scripts/studio.py` membaca brief: mode, modul, mesin, genre, waktu, keterbatasan | `tests/test_studio.py` |
| Dua mode kreatif | tidak dipisah | A signature (2.5D + 3D realistis) dan B universal | arahan pemilik 31 Des |
| Klaim kemampuan | tersebar di beberapa dokumen | satu registri berbukti `config/kemampuan.yaml` | tes menolak status tanpa bukti |
| Bahasa genre | 28 genre narasi (topik) | ditambah 27 genre cerita dengan alur, tempo, kamera, cahaya, suara, larangan, akhir | `config/bahasa_genre.yaml`; baru dipakai sebagai panduan, belum diuji lewat 27 film |
| Tokoh dan dunia | tokoh ditempel di atas plat dengan paralaks | bisa berada di dalam ruang 3D: cahaya, bayangan, halangan, kedalaman, kamera sama | `projects/uji-dunia3d` |
| Grafis | gambar lepas | plat `grafis` di mesin film: suara, subtitle, audio, QC, tiga format | `projects/uji-grafis` |

**Pelajaran putaran ini**
- Kartun 2D datar dinilai jelek oleh pemilik; tidak pernah dipilih otomatis.
- Bahan polos membuat dunia 3D tampak seperti mainan. Yang memperbaikinya: cahaya langit HDRI, bahan hasil pindaian, noda, dan kekasaran tak rata.
- Simulasi cairan/asap bawaan Blender rusak di paket `bpy` 4.5.4; fisika benda tegar dan kain jalan.
- Kabut volume menghabiskan separuh waktu render. 8 sampel + penghilang derau sudah layak untuk draf (±9 dtk/frame, dulu ±20).
- Angka yang berjalan jangan diberi motion blur: angkanya berbayang.
- Kata tunggal menyesatkan pengatur ("rumah" pada "rumah sakit"); pakai frasa.

**Sumber yang masih tidak tersedia dan cara mengimpornya**

| Sumber | Cara |
|---|---|
| Percakapan claude.ai biasa | Setelan akun claude.ai > ekspor data, lalu unggah berkasnya ke sesi ini |
| The Fake Rich v2, "Enam Tahun" | buka sesi asalnya dan minta ia menyimpan kodenya ke branch GitHub |
| Video "Ucapan Natal", "5 Beban", "Semua Hanyalah Sementara" | unggah MP4-nya |
| Logo resmi berbentuk berkas | unggah SVG/PNG bila suatu saat ingin animasi logo |

## 7. Perubahan berikutnya

Tulis di sini: tanggal · aturan/kemampuan · yang diganti · alasan · bukti uji.
