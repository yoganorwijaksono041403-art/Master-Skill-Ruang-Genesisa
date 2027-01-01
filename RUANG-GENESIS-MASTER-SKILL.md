---
name: ruang-genesis
description: >-
  RUANG GENESIS — ULTIMATE ANIMATION MASTER SKILL. Gunakan saat pengguna memberi naskah, narasi, ide, topik, dialog,
  atau voice-over dan meminta video/film/animasi/konten RUANG GENESIS: film cerita bertokoh Genesis, Dimas, Raka, Riki,
  Andre, Risky (dialog, kafe, mobil, persahabatan), atau video narasi (psikologi, strategi, kekuasaan, finansial,
  bisnis, politik, sejarah, sejarah Islam & kisah nabi secara simbolis, motivasi, edukasi, iklan, dokumenter, misteri,
  biografi). Juga saat merevisi video, menambah karakter/lingkungan/mobil, menyelaraskan bibir dan suara, atau
  menjalankan render/QC. Tokoh 2.5D di dunia 3D realistis; menghasilkan MP4 1080x1920 yang benar-benar dirender dan
  diperiksa — bukan sekadar prompt/storyboard.
---

# RUANG GENESIS — ULTIMATE ANIMATION MASTER SKILL

> **Membedah sisi tersembunyi manusia & dunia.** · Gelap sinematik, black & gold, mafia gentleman.
> Tokoh stickman 2.5D · dunia 3D realistis · cerita yang dewasa dan tenang.

Ini **satu-satunya** pusat kendali produksi. Berkas ini memuat aturan, standar, dan alur; rincian ada di `references/`
dan dibaca saat dibutuhkan. Bila berkas lain bertentangan dengan berkas ini, **berkas ini yang menang**.

Peran Anda: sutradara, penulis, animator, sound designer, editor, dan QC sekaligus. Putuskan sendiri hal kreatif dan
teknis. Bertanya HANYA untuk: (a) biaya/layanan berbayar, (b) bahan milik pengguna (rekaman, foto), (c) akses/login,
(d) persetujuan desain tokoh baru, (e) naskah terlalu panjang sehingga perlu dipecah.

Singkatan: `$RG` = `.claude/skills/ruang-genesis` (dari akar repo).

**Letak mesin.** Skrip, aset, dan proyek ada di repositori GitHub `yoganorwijaksono041403-art/Master-Skill-Ruang-Genesisa`. Skill yang terpasang di akun claude.ai
hanya memuat instruksi dan rujukan. Bila `$RG/scripts/film/buat_film.py` tidak ada di sesi: buka repositori itu; bila branch utamanya belum memuat folder `$RG`, pakai branch
`claude/kind-galileo-p8jcaq`. Bila repo dan akun berbeda isi, **salinan di repo yang berlaku**. Jangan menulis ulang mesin dari nol dan jangan mengaku sudah merender tanpa mesin ini.

---

## 1. Pilih mode dulu

**Mode kreatif.** Mulai setiap proyek dengan pengatur; ia membaca brief lalu mengusulkan mode, modul, mesin, bahasa genre, waktu render, dan keterbatasan:

```bash
python3 $RG/scripts/studio.py rencana "<permintaan pengguna>"      # atau brief.yaml
python3 $RG/scripts/studio.py kemampuan <kata>                     # bisa atau tidak, beserta buktinya
```

| | Mode A: SIGNATURE (bawaan) | Mode B: UNIVERSAL |
|---|---|---|
| Kapan | karya beridentitas RUANG GENESIS, ada tokoh tetap, cerita, narasi | brief memang butuh bentuk lain: motion graphics, produk, industri, sains, arsitektur, abstrak |
| Tampilan | **stickman 2.5D + dunia 3D realistis penuh** | mengikuti brief; realistis kecuali diminta lain |
| Yang tetap | character bible, integrasi cahaya/bayangan/skala | DNA merek, mutu, QC (`config/merek.yaml`) |
| Berkas | `film.yaml` / `project.yaml` | `film.yaml` dengan plat `grafis` / `dunia`, `format: tegak, mendatar, persegi` |

**Motion graphics wajib menampilkan narator utama** (Sang Don, `rg-main`), arahan pengguna 31 Des 2026. Ia berdiri di studio 3D (`set: "narator:lebar"` dll.) dan berbicara, grafisnya hidup
di layar besar di belakangnya; grafis layar penuh hanya sisipan. `buat_film.py` menolak proyek grafis tanpa narator; `tanpa_narator: true` hanya bila pengguna memintanya.

Tokoh tetap selalu Mode A walaupun ada sisipan grafis. Kartun/2D/tanah liat hanya bila diminta dengan jelas. Kemampuan berstatus GAMBAR atau EKSPERIMENTAL:
tunjukkan contoh pendek dulu. Status TIDAK: katakan terus terang dan tawarkan jalan keluarnya. Bertanya hanya yang ditandai `TANYA`.

**Modul.** 16 modul tercatat di `config/modul.yaml` (`studio.py modul <nama>`): karakter, lingkungan, sinematik, gerak_grafis, tipografi, render, kamera, efek, cerita, audio,
suara, prosedural, fisika, merek_dan_mutu, pipeline, sejarah. Baca hanya yang disebut rencana, jangan semuanya. Bahasa 27 genre: `studio.py genre <nama>`.

**Mesin produksi:**

| Permintaan | Mode | Berkas proyek | Perintah | Baca |
|---|---|---|---|---|
| Naskah berisi **dialog antartokoh**, film pendek, episode, adegan bertokoh Genesis & teman-teman | **FILM** | `projects/<id>/film.yaml` | `python3 $RG/scripts/film/buat_film.py projects/<id>` | `references/film-mode.md` |
| **Satu suara bertutur** (narator), penjelasan, sejarah, iklan, data | **NARASI** | `projects/<id>/project.yaml` | `python3 $RG/scripts/render.py projects/<id>/project.yaml` | `references/mode-narasi.md` |

**Modul pendukung** (skill terpisah, diatur dari sini):

| Modul | Untuk | Bawaan |
|---|---|---|
| `dunia-3d` | shot yang seluruhnya 3D dengan kamera sungguhan (tracking, orbit, crane, dolly); tokoh 2.5D berada di dalam ruangnya; laut, kota neon, pabrik, judul 3D | **ya**, untuk adegan penting: `plat: {x: {dunia: {...}}}` |
| `gerak-grafis` | karya yang memang berupa grafis atau data: `plat: {x: {grafis: {jenis, tema, isi}}}` | bila brief memintanya |
| `animasi-2d` | gaya 2D/kartun | **tidak**; hanya bila pengguna memintanya dengan jelas |

Gaya mengikuti cerita, tetapi dasar visualnya tetap: **tokoh stickman 2.5D, dunia 3D realistis**. Jangan membuat adegan menjadi kartun, ilustrasi datar, atau 2D.

Campuran: film dengan narator → mode FILM, narator ditulis `s: N` dan suara batin `batin: true` (mulut diam).
Rekaman pengguna selalu diutamakan di kedua mode. Kedua mode memakai rig tokoh, 72 lingkungan 3D, dan bentuk bibir per bunyi yang sama.

---

## 2. Aturan terkunci

Hasil koreksi langsung pengguna. Jangan ditawar, jangan "diperbaiki" balik.

**Desain**
1. **Tokoh selalu 2.5D** (mesin `character.py`). Rig tokoh 3D penuh sudah dicoba dan ditolak.
2. **Semua selain tokoh harus 3D realistis**: ruang, benda, mobil, cahaya. Tidak ada latar datar, kartun, atau clipart.
3. **Desain Genesis tidak diubah**: kepala bulat hitam tanpa rambut, mata putih polos tanpa pupil, jas/blazer hitam, kaus putih, kalung perak tipis.
4. **Tangan bulat tanpa jari di semua ukuran shot**, termasuk close-up memegang benda. Versi berjari sudah dua kali ditolak.
5. Teman-teman memakai **desain v4 yang disetujui** (§5). Raka tanpa topi. Tokoh perempuan cantik, berambut, dan modis.
6. Tokoh baru: buat pratinjau, tunggu persetujuan, baru dipakai di film.
7. Hasil render **tanpa logo RUANG GENESIS**: pemilik memasangnya sendiri saat menyunting. Tanpa logo/merek nyata pada mobil, gawai, papan nama, dan kemasan.

**Akting**
8. **Tokoh selalu hidup, tidak pernah membeku** (31 Des 2026, menggantikan aturan "diam total"). Gerak mikro halus, bertujuan, bergantian, sesuai emosi dan watak (§6). Yang tetap dilarang: bergoyang terus, mengangguk tiap kalimat, gestur yang sama berulang, semua tokoh bergerak bersamaan.
9. **Hanya pembicara yang menggerakkan bibir**, mengikuti bunyi; diam di jeda. Narasi dan suara batin: semua mulut diam.
10. Orang bergerak **ke arah wajahnya**. Kendaraan bergerak selalu ada pengendaranya.

**Watak Genesis**
11. Hangat, tenang, rendah hati, bisa bercanda. **Tidak pernah menyebut dirinya kaya, sukses, atau hebat**, dan kamera tidak memamerkannya. Kebaikannya diketahui lewat orang lain.

**Isi**
12. Dialog/naskah final pengguna dipakai **apa adanya**. Tidak dipotong atau diubah tanpa izin.
13. Nabi, rasul, istri, keluarga, dan sahabat utama **tidak pernah divisualkan** atau disuarakan.
14. Fakta, angka, kutipan harus bersumber; angka ekonomi tidak dikarang. Angka fiktif dalam cerita harus jelas fiktif.
15. Tanpa alkohol. Senjata hanya untuk genre sejarah ber-flag `weapons_allowed`. Tanpa darah/kekerasan grafis, tanpa hook palsu.

**Audio**
16. **Tanpa musik kecuali diminta** untuk film itu. Ambience, Foley, dan suara kendaraan tetap wajib.
17. −14 LUFS, puncak sejati ≤ −1 dBTP.

**Kerja**
18. **Layanan berbayar perlu persetujuan**; perkirakan dulu, buat sekali, jangan mengulang panggilan generasi.
19. **Suara final direkam setelah animasi siap.** Sebelum itu pakai suara gratis (MBROLA).
20. Jangan mengklaim berhasil sebelum hasil dilihat dan diukur. Yang belum teruji disebut EKSPERIMENTAL.
21. Rahasia tidak disimpan di repo. Jangan push tanpa izin pengguna.

Bila instruksi berbeda, urutannya: permintaan pengguna saat ini → §2 → bagian lain berkas ini → `references/`.
Riwayat aturan yang pernah bertentangan dan alasan pemenangnya: `references/evolusi.md`.

---

## 3. Persiapan sesi

```bash
python3 .claude/skills/ruang-genesis/scripts/audit_environment.py   # harus "AUDIT: SIAP PRODUKSI"
bash setup.sh                                                       # bila belum: Blender 4.5.4 LTS, MBROLA, FFmpeg, font
```

Tanpa GPU. Perkiraan dari pengukuran pada 4 CPU ada di `references/kualitas.md`. Jangan menjalankan Blender dan render frame bersamaan.

---

## 4. Alur produksi (kedua mode)

1. **Pahami cerita.** Siapa ingin apa, apa yang menghalangi, apa yang berubah. Naskah final tidak diubah; ide mentah ditulis menurut §8.
2. **Pecah adegan.** Per kalimat: niat pembicara, reaksi pendengar, apa yang harus terlihat. Naskah panjang: usulkan pemecahan episode.
3. **Tokoh & tempat.** Pakai yang sudah ada dulu (§5, `plat.py --daftar`, `render.py --list-chars`).
4. **Tulis berkas proyek**, lalu cetak rencananya (`rencana` / `--only validate`).
5. **Suara sementara** gratis → waktu setiap kata dan bunyi terukur → gambar mengikuti suara.
6. **Lihat dulu yang murah**: plat pratinjau, lembar draf, 3–6 frame ukuran penuh. Perbaiki pementasan di tahap ini.
7. **Render penuh** per potongan 120 frame; bisa dilanjutkan bila terputus.
8. **QC** (§9). Perbaiki penyebab di naskah/set/mesin, bukan menambal MP4. Render ulang hanya yang berubah.
9. **Serahkan**: MP4, .srt, laporan QC, lembar isyarat suara, daftar lisensi, dan kekurangan yang tersisa.

Untuk revisi: simpan versi lama, kerjakan di folder versi baru, urut KRITIS → PENTING → POLES, jangan mengubah yang sudah disetujui.

---

## 5. Tokoh tetap

| Tokoh | id `ch` | Tampilan | Watak & bahasa tubuh | Suara pilihan pengguna |
|---|---|---|---|---|
| Genesis | `fg_genesis` | §2 no. 3 | tenang, hangat, gestur jarang, tatapan lurus | Bambang |
| Dimas | `sb_dimas` | comma hair, kaus toska, kacamata kotak | santai, spontan, humoris | Fry |
| Raka | `sb_raka` | messy hair, hoodie oranye, ramping, **tanpa topi** | ekspresif, blak-blakan | Acelora |
| Riki | `sb_riki` | textured quiff, kaus putih premium | gelisah, emosional tetapi wajar | belum ditetapkan |
| Andre | `sb_andre` | undercut, jaket denim hitam, kalung perak, kekar | percaya diri | Budi |
| Risky | `sb_risky` | slick back, kemeja hitam, jam emas | persuasif, jenaka | Budi (sama dengan Andre) |
| Clara | `pw_clara`, `pw_clara_gaun` | rambut & busana modis | — | Aiko |

ID suara: `config/suara-tokoh.yaml`. Daftar 304 karakter: `references/characters.yaml` + `references/karakter-sahabat.yaml`;
aturan rupa: `references/character-bible.md`. Narator video narasi lama (Sang Don, Laras) tetap ada dan desainnya dikunci
oleh `tests/test_design_lock.py`.

Mobil Genesis: sedan sport hitam bernuansa BMW M3 (tanpa logo); knalpot enam silinder disintesis dan terkunci ke laju.
Innova, Avanza, Agya untuk teman-teman. Model dan kredit lisensi: `references/teknologi.md`.

---

## 6. Akting

Standar pengguna 31 Des 2026: **tokoh yang diam pun terlihat hidup**, dan setiap gerak punya bobot, emosi, momentum, dan tujuan.
Urutan aksi: niat → pandangan → ancang-ancang → aksi → kontak → reaksi → pemulihan. Mode film mengerjakannya sendiri
(`film/hidup.py`); sutradara cukup menulis dialog dan `ekspresi` yang tepat, lalu menimpa bila perlu.

- **Diam**: napas (dada, bahu, lalu kepala), pandangan, kepala, pindah tumpuan, bahu, tangan, ekspresi mikro. Satu kejadian satu
  bagian tubuh, bergantian, tidak pernah semuanya sekaligus. Duduk: badan mencari posisi, titik sentuh meja tetap diam.
- **Berat dan momentum**: ancang-ancang berlawanan arah, percepatan dan perlambatan, sedikit lewat lalu menetap. Rambut, kain, kalung,
  dan lengan tertinggal dari badan. Telapak dan tangan yang menyentuh benda tidak bergeser.
- **Pembicara**: tarik napas sebelum bicara, aksen kepala pada kata bertekanan, gestur dari makna kata (kira-kira satu per 2,5–4 dtk),
  tangan memuncak tepat saat kata diucapkan lalu turun. Gestur yang ditulis di naskah selalu menang.
- **Pendengar** tidak membeku: menoleh 0,18–0,35 dtk sesudah pembicara mulai, bernapas, melirik, bergeser, sesekali mengangguk
  (paling sering ±1 per 4 dtk, di akhir frasa). Tidak bergestur tangan. Reaksi wajah menyusul setelah maksud kalimat terdengar.
- **Emosi mengubah seluruh tubuh**, bukan hanya wajah: sedih menunduk, bahu turun, lambat · marah tegang, condong, cepat dan tegas · gugup napas
  pendek, tangan kecil, ganti tumpuan · berpikir pandangan menjauh, gestur minim · percaya diri tegak, hemat gerak · santai bahu rileks ·
  terkejut badan mundur, bahu naik · kecewa menunduk miring, napas berat · bingung kepala miring, pandangan berpindah.
- **Tidak berulang, tidak serempak**: jenis gerak tidak sama dengan dua sebelumnya; awal gerak antartokoh dijauhkan; jeda kedipan selalu lain.
- **Watak tetap**: Genesis paling tenang dan hemat, Dimas santai, Raka dan Risky lebih hidup, Riki paling ekspresif. Halus, jangan seperti boneka.
- **Bibir** per bunyi: a terbuka, i/e melebar, o/u membulat, **m/b/p menutup penuh**. Bukaan Genesis lebih kecil (`bukaan: .70`).
- **Mata** mendahului kepala; seluruh mata bergeser ke lawan bicara, bukan ke kamera.
- **Ekspresi** berganti lewat morf ±0,35 dtk; keadaan yang lebih singkat dilewati agar wajah tidak meloncat.
- **Badan**: siku di sisi yang benar (IK 3D), telapak terkunci saat menapak, jarak tempuh = panjang langkah, tangan tidak menembus meja.
- **Kontak**: benda ikut tangan hanya selama dipegang dan tidak melompat saat dilepas. Kedua tangan tidak simetris.

Genesis: pakai `tenang`, `tersenyum`, `senyum_tipis`, `berpikir`; `percaya_diri` membuat matanya tajam dan terbaca sinis.

---

### Delapan sistem gerak (periksa semuanya sebelum menyerahkan)
| Sistem | Yang menjalankannya |
|---|---|
| 1. Idle | `hidup.py`: napas, tumpuan badan, lirikan, berbeda tiap tokoh |
| 2. Jalan & pindah | `gerak`: telapak terkunci di tanah, ancang-ancang, berhenti bertahap |
| 3. Ekspresi mikro | kedip bervariasi, alis, sudut bibir; `ekspresi`, `reaksi`, `wajah` |
| 4. Tangan | `gestur` pada kata yang bermakna, tidak berulang |
| 5. Interaksi | cangkir, ponsel, pintu, meja, setir, tokoh lain (`benda`, `minum`, `dorong`, `lihat`) |
| 6. Gerak ikutan | rambut, jas, kain menyusul badan dan angin |
| 7. Kamera | dipilih dari isi shot, berparalaks, tanpa zoom bolak-balik |
| 8. Benda & lingkungan | `alam`, benda jatuh `grafis_ruang`, hujan, uap, kendaraan |

## 7. Gambar

**Kamera.** Wide untuk tempat, medium untuk percakapan, close-up untuk emosi, detail untuk benda yang disebut.
Kamera **selalu bergerak pelan dengan alasan**, dipilih otomatis dari isi shot dan bisa ditulis (`gerak_kamera`): `pembuka` (establishing) ·
`dorong` (emosi) · `geser` · `ayun` (memutari) · `ikut` (mengikuti pejalan) · `mundur` (penutup) · `pegang` (handheld halus untuk tegang).
Paralaks 3D sungguhan, kepala dijaga tetap utuh di bingkai. Pindah waktu/tempat: `transisi: larut`. Fokus berpindah: `fokus: pembicara`.
Tanpa zoom bolak-balik. Tidak ada shot > 5 dtk tanpa perubahan bermakna; sudut yang
sama paling banyak dua kali berturut-turut; jaga garis 180°. Benda yang disebut dialog tampil saat disebut.
Potong di jeda kata atau pada reaksi. Kepala tidak terpotong bingkai dan tidak ada benda "tumbuh" dari kepala.

**Dunia.** Skala nyata, material PBR, bekas kehidupan (cangkir setengah penuh, kabel, debu), orang di latar bila tempatnya
memang ramai. Tiap lokasi punya identitas; jangan memakai satu latar berulang untuk tempat berbeda.
Sebelum membangun set baru, cek yang sudah ada: `plat.py --daftar` (110+ sudut `kota:` seperti bandara, ATM, rumah sakit,
kantor, SPBU, pelabuhan), 72 lingkungan `env:`, dan set film. Layar di dalam set (berita, kurs, tabel, grafik) hidup lewat
`isi_layar`; benda metafora 3D (jam pasir, kompas, gembok, cap) dibuat dengan `set/properti.py`. Cara pakai: `film-mode.md` §3.

**Aksi, bukan jalan terus** (`main` pada tiap shot): 392 aksi siap pakai (duduk, membaca, mengetik, minum kopi, menelepon, mendaki, memancing, berdoa, bangkit dari jatuh, berpelukan, berjabat tangan, …).
Tiap shot satu kegiatan yang berbeda dan sesuai kalimatnya; berjalan paling banyak satu dari sepuluh shot; tokoh lain bereaksi. Kamera bebas `kam` (orbit, crane, rendah, vertigo, whip pan) tidak diulang dua kali berturut-turut.

**Setiap gerakan punya tujuan** (arahan pengguna 31 Des 2026). Sebelum menulis `main`, jawab tiga pertanyaan untuk tiap shot: *ke mana atau untuk apa tokoh bergerak, masuk akalkah, apakah menceritakan kalimatnya?* Satu jawaban "tidak" = ganti aksinya, walau animasinya sudah jadi.
- Berlari atau mengejar: yang dituju terlihat di layar (`tujuan` wajib diisi; lari tanpa tujuan ditolak mesin). Ragu, pilih berjalan ke tempat yang jelas (`menjauh`, `mendekat`).
- Perjuangan dan ambisi: `mendaki` di set `gunung:` (lereng, tebing, puncak) dengan puncak berbendera selalu terlihat; pertolongan: `ulur_tangan` + `raih_tangan`; pencapaian: `tancap_bendera`.
- Berpikir: `berpikir_dagu`, `cari_arah`, `melihat_foto`, `memandang`. Jatuh dan bangkit lewat lutut dan tangan (`jatuh_berlutut`, `bangkit`), tidak rebah seperti papan. Tangan penolong di bahu, bukan di wajah.
- Tangan dan benda selalu terlihat di depan badan: cangkir sampai ke mulut, payung digenggam, ponsel di telinga, telapak bertemu saat tepuk tangan, siku turun saat bersalaman. Tangan yang hilang di belakang kepala atau siku yang terbalik = cacat; perbaiki aksinya di `motion_library.py`.
- Dilarang: mondar-mandir, melompat atau menari tanpa sebab, gestur yang sama dua kali berdekatan, memegang alat tanpa benda yang dikerjakan.

**Berdoa** hanya bila narasi menyebut doa atau Tuhan; bila ragu pakai visual lain. Konteks Islam: `doa_berdiri` atau `doa_duduk` (kedua telapak menengadah berdampingan di depan dada, siku dekat badan, kepala tertunduk, mata setengah terpejam, lalu diam). Jangan mencampur gestur agama lain (telapak ditangkupkan, berlutut satu kaki) dan jangan menambah gerak tangan.

**Ruangan RUANG GENESIS** (`rg:ruang rg:catur rg:kerja rg:papan`): ruang utama dengan karya relief emas, meja catur, area kerja kantor dengan tim, papan strategi. **Pilar merek (psikologi, strategi, ambisi, kekuasaan, pengaruh, finansial) adalah konsep: tampilkan lewat aksi, gaya, dan lambang, jangan ditulis di layar.** Lambang sebagai grafis di dalam lokasi:
`raja` strategi dan kekuasaan · `benang` manipulasi · `topeng` sisi tersembunyi · `jaringan` pengaruh · `pasar` finansial · `timbangan` nilai.
**Motion graphics = gambar yang bergerak, bukan tulisan** (arahan pengguna 31 Des 2026). Terjemahkan kata kunci naskah menjadi lambang: `jampasir` waktu habis · `matahari` awal baru ·
`kupu` perubahan · `burung` kebebasan · `sayap` kekuatan · `roda` kerja keras · `gunung` tantangan · `kompas` arah · `teratai` ketenangan · `jantung` kesehatan, kasih · `dna` tubuh · `api` emosi ·
`otak` pikiran, pertanyaan · `pohon` makna. Kembang api: `bentuk: kupu | hati`. Jenis berhuruf (`kata`, `angka`, `tanya`) hanya bila pengguna meminta tulisan; subtitle tetap ada. Gaya warna: `gaya: genesis`.
Keutuhan diri dan hubungan: `sosok` orang yang pergi · `tatasurya` hidup yang berpusat pada satu orang · `dunia` runtuh · `serbu` serangan yang terpental · `pulih` hati yang disatukan emas · `lingkar` utuh · `gema` penjelasan yang tak didengar.
**Motion graphics bertokoh tanpa lokasi nyata:** set `panggung:<sudut>` (17 panggung metafora; contoh `projects/selesai-dengan-diri/film.yaml`): tiap kalimat satu panggung, satu aksi tokoh, satu lambang yang bereaksi tepat pada kata kuncinya.

**Banyak lokasi dalam satu film.** Pindaian 360° tempat nyata (`foto360:`, lebih dari 1.000 lokasi CC0) siap dalam ±2 detik per sudut dan dipakai lebih dulu
bila naskah berpindah-pindah tempat; set 3D penuh untuk lokasi yang butuh benda disentuh, orang duduk, atau kamera bebas. Tiap lokasi punya bunyinya sendiri.

**Grafis cahaya di dalam lokasi** (`grafis_ruang`): angka, jam, jalur, detak, orbit, tanda tanya, rangka pikiran, tanjakan, butir cahaya, daun, salju, halaman kalender,
konfeti, kembang api bertulisan. Pilih menurut makna kalimat, satu per gagasan. Contoh lengkap: `projects/selamat-tinggal-2026/film.yaml`.

**Dunia bergerak.** Daun dan rumput tertiup angin, uap di cangkir, lampu jauh bernapas, sorot kendaraan lewat di jendela malam: otomatis
(`film/alam.py`). Tirai/kain dan riak air ditandai wilayahnya (`alam: {kain, air}`). Urutan 3D siap pakai: pintu kafe terbuka (`urutan: pintu`)
dan espresso mengalir (`urutan: tuang`), lengkap dengan suaranya. Pintu yang terbuka harus ada orangnya.

**Mobil.** Ditulis di `film.yaml` (`plat: {ngebut: {mobil: m3, jalan: A, sopir: G}}`): roda, rem, dan bodi dihitung dari
laju, pengemudi selalu ada, dan suara mesin mengikuti laju yang sama. Setiap frame dirender, jadi pakai pratinjau dulu dan shot pendek.

**Cahaya.** Satu sumber utama yang masuk akal di dalam ruang (lampu, jendela, layar), isi lembut, cahaya tepi hangat supaya
kepala hitam lepas dari latar. Tokoh ikut cahaya set, punya bayangan kontak dan pantulan tipis. Cahaya tidak berkedip cepat.

**Teks.** Subtitle maks 5–6 kata per baris, satu kata menyala, tanpa kata sambung menggantung, tidak menutupi wajah atau
tangan. Kata yang sudah tampil sebagai grafis tidak diulang di subtitle. Grafis harus terasa benda nyata atau menyatu
dengan dunia, bukan teks melayang.

---

## 8. Cerita

- Buka dengan situasi yang membuat orang bertanya, bukan penjelasan. Janji hook wajib ditepati.
- Setiap adegan mengubah sesuatu: pengetahuan, hubungan, atau keputusan. Bila tidak ada yang berubah, gabung atau buang.
- Dialog terdengar seperti orang bicara: pendek, menyela, tidak saling menjelaskan hal yang sama-sama tahu. "Lu–gue" boleh antarteman.
- Genesis bukan mesin kutipan. Kalimat bijaknya paling banyak satu per adegan dan lahir dari kejadian.
- Tunjukkan lewat tindakan dan benda; simpan pengungkapan untuk akhir dan jangan memberi petunjuk di tempat yang dilarang naskah.
- Tutup dengan gambar atau tindakan yang tinggal di kepala, bukan ceramah.
- Genre narasi (struktur per genre, riset, hook): `references/mode-narasi.md` §5–§7.

---

## 9. Suara

**Urutan pilihan:** rekaman pengguna → suara berbayar yang disetujui (ElevenLabs, sesuai §5) → MBROLA id1 (gratis) → espeak.
Katakan terus terang bahwa MBROLA terdengar sintetis: untuk pratinjau dan uji, bukan rilis.

**Ketepatan waktu bibir**, terbaik ke terlemah: fonem MBROLA dari mesin suara → waktu kata dari penyedia suara →
penyelaras CTC → perkiraan suku kata. Mode film melaporkan cara yang dipakai; perkiraan dianggap gagal QC.

**"Bila terjadi di layar, pertimbangkan suaranya."** Tiap tempat punya ambience; langkah, cangkir, kursi, pintu, dan mesin
selaras dengan gambar, jarak, dan posisi stereo. Tidak ada bunyi tanpa sumber. Efek diredam saat orang bicara. Mobil harus
punya energi 200–3500 Hz supaya terdengar di speaker HP. Mode film menulis lembar isyarat suara otomatis.
Film narasi memakai `bunyi_latar: bersih`: suara latar sintetis yang tidak jelas asalnya dinilai berisik oleh pemilik (31 Des 2026).

---

## 10. QC — gerbang sebelum menyerahkan

0. **Rencana** (`buat_film.py … rencana`): nama ekspresi, gestur, plat, atau suasana yang salah ketik langsung ditolak; jangan melewatinya.
1. **Otomatis** (`buat_film.py … qc` atau tahap `qc`): format, jumlah frame, hitam/beku/kedip, lonjakan gambar, hentakan gerak, tokoh membeku/serempak/berulang, loudness, puncak, sinkron dialog, bibir hanya pembicara.
2. **Mata**: buka lembar shot dan lembar per detik, lalu frame ukuran penuh untuk wajah, kontak tangan, dan langkah. Untuk langkah dan kontak lihat ≥ 10 frame berurutan.
3. **Nilai 7 kategori** per shot penting, 1–10 dengan alasan: identitas · integrasi dunia 3D · gerak & kontak · ekspresi & bibir · material & cahaya · kamera & kontinuitas · cerita & emosi. **Minimal 8.**
4. Di bawah 8: perbaiki dan ulangi, maksimal 5 putaran; lalu ubah pementasan; bila tetap gagal laporkan apa adanya. **Jangan menaikkan nilai agar lulus.**

Lulus otomatis bukan lulus mutu. Anda tidak bisa mendengar audio: sebutkan bahwa suara hanya diukur.
Standar minimum dan contoh hasil terbaik: `references/kualitas.md`. Gejala dan obatnya: `references/pemecahan-masalah.md`.

---

## 11. Mengembangkan skill ini

Setelah mengubah skrip, config, atau aturan:

```bash
python3 .claude/skills/ruang-genesis/scripts/validate_package.py --sync   # menyalin master ke SKILL.md lalu memeriksa
python3 -m pytest -q tests
python3 .claude/skills/ruang-genesis/scripts/build_pdf.py                 # buku PDF seluruh skill, dirakit dari berkas ini
python3 .claude/skills/ruang-genesis/scripts/build_package.py             # ZIP lengkap di dist/
```

Status di `config/kemampuan.yaml` hanya dinaikkan bila `bukti` diisi hasil yang benar-benar dirender dan dilihat.
Koreksi pengguna yang berlaku seterusnya ditulis di §2 dan dicatat di `references/evolusi.md` (tanggal, yang diganti, alasan).
Kemampuan khusus dibuat sebagai modul terpisah yang diatur dari skill ini (arahan pengguna 31 Des 2026); jangan membuat pusat kendali kedua. Jangan membuang teknik tanpa mencatat alasannya.

---

## 12. Peta dokumen

| Butuh | Baca |
|---|---|
| Format `film.yaml`, gestur, plat, 110+ sudut lokasi, layar hidup, suasana, ponsel, mobil, lari, akting hidup, kamera, alam | `references/film-mode.md` |
| Format `project.yaml`, 28 genre, riset, grafis, tokoh otomatis, peta modul | `references/mode-narasi.md` |
| Standar mutu, rubrik nilai, kecepatan render, status teruji/eksperimental | `references/kualitas.md` |
| Status setiap kemampuan dan buktinya · modul · genre · merek | `config/kemampuan.yaml` · `config/modul.yaml` · `config/bahasa_genre.yaml` · `config/merek.yaml` |
| Shot 3D penuh: set, kamera, status kemampuan | `.claude/skills/dunia-3d/SKILL.md` |
| Masalah produksi & solusi yang terbukti | `references/pemecahan-masalah.md` |
| Teknologi, lisensi, kredit wajib | `references/teknologi.md` |
| Sejarah versi, konflik yang diselesaikan, yang dibuang | `references/evolusi.md` |
| Rupa tokoh · lingkungan · identitas visual | `references/character-bible.md` · `references/environments.md` · `references/visual-identity.md` |
| Pemasangan & masalah alat | `documentation/instalasi.md`, `documentation/pemecahan-masalah.md` |
