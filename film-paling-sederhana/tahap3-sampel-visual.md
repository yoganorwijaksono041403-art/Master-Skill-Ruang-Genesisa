# Tahap 3 — Lima sampel visual untuk persetujuan

Film: **Ternyata yang Paling Sederhana, Justru yang Paling Banyak Memberi**
Berkas video: `sampel-visual.mp4` (1080×1920, 30 fps, ±68 detik, audio stereo 48 kHz).
Sesuai master prompt, produksi massal baru dimulai setelah sampel ini disetujui.

## Isi sampel

| # | Sampel | Adegan naskah | Kamera | Isi |
|---|---|---|---|---|
| 1 | Opening, kafe 21.00 | Scene 1: "WOOY! Apa kabar, manusia-manusia sibuk?" → Riki "HAHAHA! Akhirnya muncul juga…" | Establishing wide, dolly maju dan bergeser pelan | Riki dan Dimas sudah duduk. Genesis masuk dari kanan, berhenti di sisi meja. Lampu mobil lewat di balik kaca. Ada pengunjung lain dan barista. |
| 2 | Percakapan Genesis–Riki | Scene 5: "Bro, gua duluan ya…" → "Lah, cepat banget?" → "HAHAHA! Kalau gua lanjut…" | Two-shot → close-up reaksi Riki → close-up Genesis tertawa | Genesis santai dan hangat. Riki kaget lalu ikut tertawa. |
| 3 | Close-up Genesis | Scene 4: "Jangan sampai kita lebih sibuk membangun penampilan daripada membangun kehidupan." + "Karena terlihat kaya…" | Close-up, push-in lambat | Riki di latar belakang dibuat blur. Ambience kafe diredam agar fokus ke kalimat Genesis. |
| 4 | Insert struk & grafis | Scene 6: Pelayan "Maaf, Mas. Tagihan… sudah dibayarkan." → Riki "Hah? Sama siapa?" → "Teman Mas yang tadi pergi…" | Insert dari atas meja, push-in pelan | Struk sebagai properti di permukaan meja 3D (mengikuti perspektif). Stempel **LUNAS** menekan tepat saat kalimat pelayan selesai. |
| 5 | Penutup | Scene 7 narator: "Dia memilih bertumbuh…" + kartu PENUTUP | Kamera rendah di belakang mobil, ikut lalu berhenti | Sedan hitam tanpa logo melaju menjauh di jalan kota basah. Lampu belakang memantul di aspal. Lalu judul RUANG GENESIS dan kutipan penutup dari naskah. |

Semua dialog memakai rekaman final (`suara/baris/`). Teksnya tidak diubah.

## Pemeran (character bible: `produksi/karakter.yaml`, `produksi/pemeran.png`)

- **Genesis**: desain stickman yang sama (kepala, proporsi, mata). Blazer hitam, kaus putih polos, kalung perak tipis, jam tangan perak.
- **Riki**: kemeja kasual biru keabuan, sepatu terang.
- **Dimas**: hoodie cokelat bata, topi hitam.
- **Andre** (baru): kemeja merah marun, celana biru tua, kacamata hitam, jam emas, sepatu putih baru. Tampilannya mencolok, sesuai sifat pamernya.
- **Pelayan** (baru): kemeja putih, rompi hitam, dasi kupu-kupu, celemek, name tag.
- Figuran kafe memakai karakter katalog yang sudah ada (karyawati, pria modern, pegawai kantoran, barista).

## Suara pemeran

Genesis = Bambang · Riki = Kholes · Dimas = Fry · Andre = Budi · Pelayan = Putra · Narator = Zacky (ElevenLabs v4). Ke-85 baris naskah sudah lengkap.

## Lapisan audio

1. **Dialog**: diberi akustik ruang kafe kecil dan posisi stereo sesuai letak tokoh.
2. **Ambience** (ElevenLabs SFX): kafe malam dengan obrolan samar, cangkir, dan mesin espresso. Di close-up ambience diredam (low-pass). Di penutup diganti suasana kota basah.
3. **Foley**: langkah sepatu kulit Genesis di lantai kayu, denting cangkir, gesekan struk, hentakan stempel.
4. **Kendaraan**: mobil lewat di balik kaca (teredam, terdengar dari luar ruangan) dan sedan menjauh di aspal basah (memudar sesuai jarak).
5. **Musik orisinal per emosi** (FluidSynth + soundfont FluidR3_GM lisensi MIT, aman untuk monetisasi):
   - jazz ringan untuk opening dan percakapan
   - piano dan string pad untuk close-up
   - denyut tegang lalu aksen pengungkapan saat stempel
   - tema piano + strings yang naik ke judul penutup
6. **Mixing**: musik di-duck saat dialog. Cue sheet lengkap ada di `produksi/cue_sheet_sampel.md`.

## Keterbatasan (jujur)

- **Lip-sync** mengikuti amplitudo suara, belum per fonem.
- **Lingkungan** dirender sebagai plate 3D (Cycles) dengan peta kedalaman. Kamera bergerak 2.5D dengan paralaks, bukan kamera 3D penuh. Saat push-in kuat, tepi meja terdekat bisa tampak bergerigi, jadi gerak kamera dibuat halus.
- **Mobil** dimodelkan sendiri secara sederhana tanpa merek atau logo. Siluetnya dari belakang masih agak kotak; bisa diperhalus di produksi penuh.
- **Kursi kafe**: meja utama di set ini masih untuk 2 orang. Produksi penuh perlu menambah 2 kursi agar keempat sahabat duduk bersama. Karena itu di sampel 2–3 hanya Genesis dan Riki yang terlihat.
- **Musik** bukan rekaman orkestra sungguhan. Konektor ElevenLabs ini tidak bisa membuat musik, jadi musik disintesis dari MIDI orisinal.

## Yang perlu Anda putuskan

Setujui gaya visual, suara, dan audio ini untuk produksi penuh (5 episode), atau sebutkan bagian yang perlu diubah.
