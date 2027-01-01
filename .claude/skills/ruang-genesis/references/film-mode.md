# MODE FILM — dialog antartokoh (film.yaml → MP4)

Untuk film cerita: beberapa tokoh berbicara, bereaksi, berjalan, duduk, menelepon, naik mobil. Audio menentukan waktu,
gambar mengikuti. Aturan dan standar ada di `SKILL.md`. Contoh lengkap yang sudah dirender: `projects/uji-film/film.yaml`;
titik awal proyek baru: `templates/film.yaml`.

## 1. Perintah

```bash
B="python3 .claude/skills/ruang-genesis/scripts/film/buat_film.py projects/<id>"
$B suara                      # suara tiap kalimat + waktu kata & bunyi
$B rencana                    # garis waktu dan daftar shot; tidak merender apa pun
$B plat --preview             # latar 3D kecil untuk memeriksa sudut (±45 dtk per plat)
$B uji 1 0.6,3.5,kata:2:kopi --draf    # frame pada waktu tertentu, adegan 1
$B draf --draf                # satu frame tengah tiap shot
$B plat                       # latar 3D ukuran penuh (±2 mnt per plat)
$B render --proses 4          # frame final, bisa dilanjutkan bila terputus
$B rakit                      # suara, ambience, Foley, -14 LUFS, MP4 + .srt
$B qc                         # laporan_qc.md, lembar_shot.jpg, lembar_detik.jpg
$B                            # semua tahap berurutan
```

`--adegan 1,3` membatasi adegan, `--ulang-suara` membuat suara lagi. Hasil di `projects/<id>/hasil/`.
Plat dan frame dibuat ulang otomatis bila naskah, kamera, suara, atau mesin berubah.

**Urutan wajib:** periksa `rencana`, lalu frame `uji` dari plat pratinjau, baru render plat dan frame penuh.

## 2. Susunan film.yaml

```yaml
judul: Kursi yang Disisakan
nama: kursi                      # nama berkas MP4
tokoh:                           # kunci pendek dipakai di seluruh berkas
  G: {ch: fg_genesis, bukaan: .70, suara: {mesin: mbrola, laju: 140, nada: .84}}
  R: {ch: sb_raka, suara: {mesin: mbrola, laju: 160, nada: 1.10}}
plat:                            # sudut kamera
  meja_lebar: {set: "kafe:s4_lebar", zoom: 1.42, sx: .10, grade: {ev: 1.22}}
  meja_raka: {set: "kafe:s4_kiri", fokus: R}
  taman: {set: "env:taman_kota", kamera: {loc: [.1, -3.6, 1.35], tgt: [.05, .5, 1.12], lens: 24, dof: 4.2, f: 2.8, m: 2.0}}
adegan:
  - id: 1
    cahaya: interior             # interior | malam | siang | senja | dingin, atau {dasar: malam, key: [..]}
    suasana: kafe
    tokoh:
      R: {pos: [-1.18, 1.46], hadap: 1, duduk: true}
      G: {pos: [.14, 1.50], hadap: -1, duduk: true}
    dialog:
      - {s: R, t: "Buat siapa?", jeda: 1.2, plat: meja_raka, ekspresi: bingung_s}
      - {s: G, t: "Buat orang yang malam ini pulang kerja.", jeda: .9, plat: meja_lebar, ekspresi: tenang, reaksi: {R: tersenyum}}
    akhir: 2.0                   # detik sesudah kalimat terakhir
```

### Waktu
Angka = detik adegan. Ungkapan lebih baik karena ikut bergeser saat suara diganti:
`awal:3`, `akhir:3+0.4`, `kata:5:harga-0.2` (kata berawalan "harga" di kalimat 5), `tamat-1.5`. Kalimat dihitung dari 0.

### Dialog
| Kunci | Arti |
|---|---|
| `s`, `t` | tokoh dan kalimat. `s: N` = narator tak terlihat |
| `jeda` | hening sebelum kalimat (bawaan .45; pertama 1.2). Jeda adalah akting: .15 menyela, .9 berpikir, 1.5+ berat |
| `plat`, `plat2` | sudut saat bicara; `plat2` dipakai di paruh kedua bila shot itu lebih dari ±5 dtk |
| `ekspresi`, `reaksi: {D: tersenyum}` | wajah pembicara; wajah pendengar sesudah maksud kalimat terdengar |
| `gestur: [{kata: teman, jenis: tekan, tahan: .8}]` | `tunjuk buka tekan dada minum angkat dorong tawar tolak ukur timbang dagu`. Tanpa kunci ini gestur dipilih otomatis dari makna kata; `gestur: []` = kalimat tanpa gestur. `tangan: kiri/kanan`, `ke: [x, y]` |
| `kepada` | lawan bicara bila lebih dari dua orang |
| `batin: true` | suara batin: semua mulut diam |

### Tokoh dalam adegan
`pos: [x, y]` meter (y menjauh dari kamera), `hadap: 1/-1`, `duduk: true` atau waktu mulai duduk, `meja` (tinggi meja,
bawaan −19.5), `tangan_duduk: [[paha], [meja]]`, `saku: kiri/kanan/dua`, `benda: {kanan: phone}`, `masuk`/`keluar`,
`tampak: back`, `tinggi`, `berbalik: [{mulai, hadap}]`, `lihat: [{mulai, sampai, tunduk: 14, toleh: 0}]`,
`gestur: [{mulai, jenis}]` (di luar dialog), `ch` (kostum khusus adegan ini).

### Aksi per shot (`main`): cara utama supaya film tidak monoton
Pustaka 392 aksi (daftar: `cd …/scripts && python3 -c "from animate import ACTIONS; print(*sorted(ACTIONS))"`) dapat dipakai langsung di tiap shot. Hanya tokoh yang tertulis di `main` yang hadir di shot itu.
```yaml
shot:
  - mulai: "awal:0"
    plat: dermaga
    kam: {putar: [30, 8], jarak: [1.5, 1.15], tinggi: [1.9, 1.4]}
    main:
      G: {aksi: memancing, di: [-.35, .1], ekspresi: tenang}
      D: {aksi: give_item, di: [.42, .1], hadap: -1, dengan: G, lalu: [["kata:0:kasih", laugh]]}
```
| Kunci | Arti |
|---|---|
| `aksi` | nama di pustaka, atau `lari` (dengan `ke` dan `laju`); salah nama ditolak beserta saran |
| `di` / `ke` | letak meter; `ke` = berpindah selama shot (`terus: true` tidak berhenti di tujuan) |
| `ekspresi` | satu nama, atau `[awal, waktu, sesudah]` |
| `lalu` | aksi berikutnya di shot yang sama, dicampur .28 dtk |
| `dengan`, `peran: b` | interaksi berpasangan: `handshake hug give_item receive_item pat_shoulder comfort high_five`; jarak tangan dihitung ke pasangannya |
| `sejak`, `cepat`, `mulai` | detik aksi yang sudah berjalan saat gambar dipotong (.45), kecepatan, waktu mulai |
| `benda: {dua: book, kanan: briefcase}` / `null` | menambah atau membuang benda di tangan |
| `kursi: false`, `z: -.17`, `tunduk`, `lirik_y` | memakai kursi nyata di set; menurunkan tokoh yang duduk di balik meja; arah kepala |

**Aturan:** setiap shot satu kegiatan yang berbeda dan bertujuan; berjalan paling banyak satu dari sepuluh shot; tiap adegan punya reaksi (tokoh kedua menanggapi).
Aksi yang nyaris tidak terbaca sebagai gambar dan jangan diandalkan sendirian: `double_take look_around cough sigh menghela_napas shake_head`. `take_photo` belum berfungsi.

**Gerak yang menuju sesuatu.** `di` dan `ke` boleh bertiga angka `[x, y, z]` untuk medan miring. `pindah` = saat mulai berpindah bila aksinya sudah berjalan lebih dulu.
```yaml
main: {G: {aksi: mendaki, di: [-.75, 0, -.41], ke: [1.6, 0, .88], laju: .62, berat: .6}}      # telapak menapak di lereng, tongkat tertancap; berat 0..1 = kelelahan
main: {G: {aksi: menjauh, di: [0, -.4], ke: [0, 3.2], laju: 1.1}}                             # punggung ke kamera, menuju cahaya; `mendekat` = ke arah kamera
main: {G: {aksi: lari, di: [-2, 0], ke: [2, 0], tujuan: "kereta di peron"}}                   # tanpa `tujuan` ditolak
main:
  G: {aksi: raih_tangan, di: [-.34, 0, 0], ke: [.36, 0, .62], pindah: "awal:2+1.35", laju: .52, dengan: D}
  D: {aksi: ulur_tangan, di: [.55, 0, .62], ke: [1.22, 0, .62], pindah: "awal:2+1.35", laju: .38, hadap: -1, dengan: G}
```
Aksi bertujuan lain: `doa_berdiri doa_duduk tangan_terbuka melihat_foto melihat_foto_duduk berlutut_bunga bangkit jatuh_berlutut tahan_badai tancap_bendera cari_arah berpikir_dagu lihat_jam_tangan memancing_sabar memandang makan_duduk menyapu_lantai`. `barang: coffee` mengganti benda pada `give_item`/`receive_item`.

### Kamera bebas (`kam`, khusus plat `foto360:`)
`orbit orbit_balik crane crane_naik rendah atas masuk keluar vertigo geser geser_balik miring genggam dekat diam`, dapat digabung dan ditimpa:
`kam: [rendah, {jarak: [1.15, 1.0], putar: [-30, 10]}]`. Kunci: `putar` (derajat), `jarak`/`lensa` (kali), `tinggi`/`bidik` (meter), `samping`, `geser_x`, `guling`, `goyang`.
`sapu_masuk: 1` / `sapu_keluar: -1` = kamera menyapu cepat di potongan (whip pan). `ikuti: G` bila ada tokoh lain yang bergerak jauh. Jangan memakai gerak kamera yang sama dua shot berturut-turut.
`gaya: genesis | dingin | hangat` pada film = tampilan merek (bayangan teal, cahaya emas, berkas cahaya). Cahaya tokoh diambil otomatis dari pindaian lokasinya.

### Akting hidup (`hidup.py`)
Otomatis untuk semua tokoh; tidak perlu ditulis. Yang menentukan hasilnya adalah `ekspresi`: tiap ekspresi masuk ke satu kelas tubuh
(tenang, santai, senang, percaya, pikir, sedih, kecewa, marah, bingung, gugup, terkejut) yang mengatur postur, napas, tempo, pandangan, dan gestur.
- `hidup: 0…1.3` pada tokoh, adegan, atau film = takaran (bawaan 1; 0 = patung/manekin). "Kurangi gerakannya" → `hidup: .6`.
- `angin: .35` pada adegan: rambut dan kain tertiup (otomatis di suasana luar ruang).
- Watak tetap ada di tabel `WATAK`, emosi di `EMOSI`. Tambah tokoh baru di sana, bukan di naskah.
- Periksa tanpa render: `python3 …/film/ukur_gerak.py projects/<id>` mencetak gerak patah, tokoh membeku, serempak, atau berulang.

### Lain-lain per adegan
- `cara: lari` pada `gerak` = berlari (laju bawaan 3,4 m/dtk). Ekspresi `panik_s` untuk panik yang tetap wajar.
- `gerak: [{s: R, mulai: 0, dari: [-2.6, .9], ke: [-.55, .55], laju: .95, hadap: 1}]`: berjalan; gerak menyamping memakai langkah terencana: telapak terkunci di tanah, berangkat dan berhenti dari sikap berdiri, bunyi tepat saat telapak mendarat (panjang/tempo langkah dibulatkan, jadi waktu tiba bisa bergeser sedikit dari `laju`).
- `shot: [{mulai: 0, plat: meja_lebar, gerak_kamera: pembuka}]`: shot tambahan; menang atas shot otomatis yang terlalu dekat.
  Kunci shot/plat: `gerak_kamera` (`pembuka dorong geser ayun ikut mundur naskah`; `naskah` = hanya angka yang ditulis), `pegang: 0…1` (handheld), `transisi: larut` + `lama_transisi`,
  `dorong`/`geser`/`maju` (angka sendiri, mematikan pilihan otomatis), `tunda`/`balik` (untuk plat `urutan`).
- `wajah: [{s: G, mulai: "akhir:1", sampai: tamat, ekspresi: senyum_tipis}]`: ekspresi di luar dialog.
- `hujan: .8`, `debu: .4`, `buka`/`tutup` (pudar), `bayang`, `grade: {ev, sat, warm, con}`, `gema`.

## 3. Plat (sudut kamera)

`set` menerima tujuh bentuk:
1. **Siap pakai**: `kafe:… parkir:… umur20:… ll:…`. Sudut ini sudah dipakai di film jadi, jadi pilihan pertama.
   `umur20:` juga berisi `start kosong` (lintasan lari), `podium`, `ladang`, `keluarga`, `janji` (cincin), `cek0…cek5` (daftar periksa).
2. **`kota:<sudut>`**: lebih dari 110 sudut lokasi nyata dari BLACKOUT dan The Fake Rich, diunduh sendiri (Poly Haven, CC0) saat pertama dipakai:
   bank `bk_lebar atm`, bursa `b_lebar`, studio TV `st_lebar`, rapat `rp_lebar`, kantor `teknologi`, RS `rs rs_ops`, `bandara`, `pelabuhan`, `pabrik otomotif`,
   `gerbang`, `spbu spbu_m`, `toserba`, gudang `lg_lebar`, `server`, `tambang`, `konstruksi`, `podium`, rumah `rumah c_lebar g_lebar`, kafe bata `k_wide k_gen l_parkir`,
   restoran `r_lebar`, `jkt_pagi jkt_malam`. Titik (0, 0) adalah tempat tokoh utama. `kamera: {loc, tgt, lens, f, fokus}` dan `ev` (terang ±) boleh ditimpa.
3. **`env:<lingkungan>`**: salah satu dari 72 lingkungan. **Beri `kamera` sendiri**; kamera bawaannya untuk mode narasi dan membuat tokoh terlalu kecil.
4. **`<modul>.<fungsi>`** set sendiri di `scripts/film/set/`, wajib dengan `kamera`.
5. **`foto360:<nama>`** (tercepat, ±2 dtk per sudut, tanpa Blender): pindaian 360° tempat nyata dari Poly Haven (CC0, lebih dari 1.000: stasiun, dermaga, teater,
   terowongan, gurun, air terjun, museum, …; daftar: `https://api.polyhaven.com/assets?t=hdris`). `arah: 0..1` = letak tengah bingkai, `kamera: {jarak: 3, naik: -8}`
   (jarak 1.6 = medium, 3 = utuh, 4.4 = lebar; `naik` negatif menunduk), `jauh` = jarak dinding/kaki langit, `ev`, `kabut`, `warna_kabut`, `basah: .9` (genangan memantul), `malam: .75`, `kabur`, `warna`.
   Contoh 48 lokasi: `projects/selamat-tinggal-2026/film.yaml`. Lihat dulu tempat kakinya: jangan berdiri di air, di kursi, atau di rel; hindari papan iklan yang terbaca.
6. **`rg:<ruangan>`** ruangan RUANG GENESIS dan area kerja kantornya: `ruang ruang_dekat` (karya relief emas tanpa tulisan, rak buku, jam lantai), `catur` (pemain duduk di
   `[∓.70, -.08]` dengan `aksi: duduk, kursi: false`), `kerja kerja_samping` (pekerja di balik meja: `[-.85, 1.0]`, `[1.0, 1.2]`, `[-1.75, 3.2]` dengan `aksi: laptop, z: -.17, benda: {dua: null}`),
   `papan` (papan strategi; penjelas `[-.74, .95]`). Tanpa logo.
7. **`gunung:<sudut>`** satu gunung dari bawah sampai puncak: `lereng lereng_jauh lereng_dekat` (jalur menanjak ke kanan, tinggi pijakan `z = 0,55 x`, puncak berbendera di latar), `tebing` (undakan 0,62 m di x = 0,25: penolong di `z = .62`, pendaki di `z = 0`), `puncak puncak_dekat` (dataran di atas awan saat fajar).
8. **`panggung:<sudut>`** panggung motion graphics bertokoh: satu ruang batu gelap yang berubah menjadi metafora: `cermin` (bertemu diri sendiri), `arena` (diserang), `runtuh` (kehancuran), `kosong kosong_dekat` (kursi kosong; duduk di (0, .02)), `sumur` (titik terendah), `tempa` (retakan berisi emas), `meja` (makan sendirian; duduk di (-.60, 0)), `pintu` (ditolak), `simpang` (arah), `jembatan` (perpisahan), `sorot` (perhatian), `topeng` (salah paham), `gantung` (kendali), `orbit` (pusat hidup), `batu` (melangkah), `bangku` (berdua; duduk di (-.36, 0) dan (.38, 0)), `utuh` (penutup). Pakai untuk narasi pengembangan diri tanpa lokasi nyata; contoh lengkap: `projects/selesai-dengan-diri/film.yaml`.

8. **`dunia3d:<set>`** satu gambar diam dari modul `dunia-3d` tanpa tokoh: `{set: "dunia3d:laut", isi: {badai: true}, detik: 1.5, sembunyi: [G]}`.

Kunci plat lain: `suasana` (bunyi lokasi, bersilang halus di potongan), `cahaya` (nama), `subtitle_y`, `asal: [x, 0]` (menggeser tokoh di bingkai) atau `asal: otomatis`
(tokoh yang berjalan lewat beberapa lokasi berturut-turut selalu melintas di tengah; laju ±.6–.7 dan shot < 3 dtk supaya tidak keluar bingkai).

Daftar: `.venv-blender/bin/python .claude/skills/ruang-genesis/scripts/film/plat.py --daftar`

Sesudah mengubah isi sebuah set, render ulang platnya: `RG_FILM=projects/<id> .venv-blender/bin/python .claude/skills/ruang-genesis/scripts/film/plat.py --ulang <nama plat>`. Perubahan di `film.yaml` dan pada sudut `kota:` terdeteksi sendiri.

Kamera untuk tokoh setinggi 1,78 m: jarak 3,8 m dengan `lens: 24, m: 2.0` memberi dua orang utuh; jarak 2,3 m dengan
`lens: 26` memberi satu orang medium. `dof` = jarak fokus (meter), `f` kecil = latar lebih kabur.
Di plat: `zoom`, `sx`/`sy` (geser bingkai; sx positif memindahkan gambar ke kanan), `fokus: R` (yang lain kabur dan
gelap) atau `fokus: pembicara` (fokus berpindah halus saat pembicara berganti), `sembunyi: [D]`, `hanya: [G]`, `cahaya`, `grade`.

### Alam dan benda bergerak (`alam.py`, `set/urutan_benda.py`)
Di plat: `alam: {daun: 1, uap: [[x, y, z]], lampu: 1, sorot: 1, kain: [[x0, y0, x1, y1, kuat]], air: [[…]], diam: [[…]]}`; `alam: 0` mematikan semuanya. Wilayah memakai
pecahan 0..1 gambar plat. Otomatis: daun/rumput, uap cangkir set `kafe:`, lampu jauh, sorot kendaraan. Tiang yang ikut bergoyang bersama daun ditahan dengan `diam`.
| Plat | Isi | Panjang |
|---|---|---|
| `{urutan: pintu}` | pintu kaca kafe bata terbuka; kedalaman tiap frame, jadi orang datang dari balik pintu | 42 frame |
| `{urutan: tuang}` | espresso mengalir ke cangkir, permukaan kopi naik; shot sisipan tanpa tokoh | 96 frame |

Supaya tangan tampak mendorong pintu: `gestur: [{mulai: …, jenis: dorong, tangan: kiri}]` pada tokoh yang masuk. Contoh lengkap keduanya: `projects/uji-akting/film.yaml`. Render sekali per proyek (±5 dtk/frame pratinjau), frame yang sudah ada tidak diulang.

### Grafis cahaya di dalam lokasi (`grafis_ruang.py`)
Motion graphics yang berada di ruang yang sama dengan tokoh: terhalang benda, melingkari tokoh, memantul di lantai, bergeser bersama kamera.
```yaml
grafis_ruang:
  - {jenis: angka, teks: "2026", mulai: .3, sampai: "awal:1", pos: [0, 1.5, 2.35], r: .78, urai: 1.5, plat: [kota_malam]}
```
| Jenis | Untuk gagasan |
|---|---|
| `angka` | tahun, angka, kata pendek yang terbentuk dari cahaya lalu luruh |
| `jam` / `tanjakan` | waktu berjalan / naik-turun perjuangan (lambang; angka nyata memakai `grafis` di layar Sang Don) |
| `jalur` / `gelombang` | tujuan, perjalanan / ketenangan |
| `nadi` (`henti: dtk`) / `orbit` (`nyala: [..]`) | hidup dan mati / hal yang mengelilingi seseorang |
| `tanya` / `susun` / `naik` | pertanyaan / pikiran yang tersusun / doa, harapan |
| `jampasir` `matahari` `kupu` `burung` `sayap` `roda` `gunung` `kompas` `teratai` `jantung` `dna` `api` `otak` `pohon` | lambang bergambar tanpa huruf, pilihan utama; `r`, `tumbuh` (laju terbentuk), `redup` 0–.85 (latar di sekitarnya digelapkan) |
| `sosok` (`titik`, `laju`, `putus`, `sela`) `tatasurya` (`putus`) `dunia` (`putus`, `tinggi`) `serbu` `pulih` (`putus`) `lingkar` `gema` (`arah`, `capai`) | keutuhan diri dan hubungan: orang yang luruh, hidup yang mengorbit satu orang lalu buyar, dunia yang pecah, serangan yang terpental, hati retak yang disatukan emas, lingkar yang merakit diri, suara yang menjauh lalu pecah. `putus` = waktu peristiwa, mis. `kata:1:pergi` |
| `kata` (`warna: emas/perak/merah`, `lebar`) | hanya bila pengguna meminta tulisan: tipografi logam 3D yang bangkit huruf demi huruf; samakan `mulai` dengan `kata:<dialog>:<kata>` |
| `raja` / `timbangan` (`berat: [.9, 0]`) | strategi, kekuasaan / nilai, keputusan |
| `benang` (`titik`, `putus`) / `topeng` (`belah`) | manipulasi lalu lepas / sisi tersembunyi manusia |
| `jaringan` (`simpul`) / `pasar` (`arah: -.06`) | pengaruh antarorang / finansial (lambang, bukan data) |
| `daun salju kertas konfeti` | benda jatuh dengan hambatan udara, ayunan, putaran, lalu mendarat |

Satu grafis per gagasan, letakkan di atas atau di belakang tokoh, jangan menutup wajah. Bunyi halusnya otomatis. Karya yang memuat motion graphics tetap menampilkan Sang Don minimal di satu adegan.
Kembang api: `kembang_api: [{pada: "akhir:1", pos: [0, 120, 60], r: 11, teks: "2027", tahan: 5}]`; ledakannya terdengar menyusul cahayanya. Beri ruang langit di bingkai.
Subtitle di tengah dan kecil: `subtitle_y: .53`, `subtitle_ukuran: .68` pada film; kamera menunduk (`naik: -8`) supaya wajah berada di atasnya.

### Layar hidup di dalam set
Plat `kota:` yang punya layar (`atm x_kurs bandara st_* lg_* edc spbu k_tv g_tv x_email b_layar p_*`) diisi lewat `isi_layar`; tanpa itu layarnya mati (gelap).
`isi_layar: {jenis: tabel, judul: KEBERANGKATAN, mulai: "awal:0", baris: [["14.05", SINGAPURA, TEPAT WAKTU, DIBATALKAN]]}`.
`jenis`: `grafik` {judul, sub, akhir: -9.8} · `kurs` {utama: [USD, dari, ke], lain} · `tabel` · `peringatan` {judul, besar: "BARIS|BARIS", kecil} ·
`berita` {judul, sub, jalan} · `gambar` {berkas}. Angka hanya dari naskah atau riset.

## 4. Suara

- **Rekaman** (`rekaman/<adegan>/<ii>.wav|mp3|m4a`, `ii` mulai 00) selalu menang. Taruh juga `<ii>.json` berisi
  `[[kata, mulai, selesai], …]` bila penyedia suara memberi waktu kata.
- **`mbrola`** (gratis, `laju`, `nada`): bibir paling tepat karena fonem berasal dari mesin yang sama. Terdengar sintetis.
- **`supertonic`** (gratis, lebih alami; dipakai penuh di The Fake Rich EP1): setel `RG_SUPERTONIC` ke folder model, `sid`
  memilih suara. Lisensi OpenRAIL-M. Pakai bersama penyelaras CTC.
- **Penyelaras CTC**: setel `RG_ASR` ke folder model Omnilingual CTC (sherpa-onnx) agar rekaman tanpa waktu kata tetap tepat.
- Pasang keduanya (gratis): `pip install sherpa-onnx onnxruntime`, lalu unduh dan ekstrak dari rilis GitHub `k2-fsa/sherpa-onnx`:
  `tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2` dan
  `asr-models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12.tar.bz2`.
- Tanpa keduanya, waktu kata hanya PERKIRAAN dan QC sengaja menggagalkannya.
- ElevenLabs: ID di `config/suara-tokoh.yaml`; minta izin, rekam setelah animasi siap, simpan ke `rekaman/`, jalankan `suara` lagi.

**Suasana:** `kafe jalan_malam ruang kantor taman hujan malam ramai angin pantai hening` dan suasana lokasi
`bursa brankas studio toko pabrik kantor_ramai bank server gudang rumah_sakit bandara pelabuhan stasiun koridor`, bisa digabung `[[kafe, -38], [hujan, -44]]`.
**Foley:** `foley: [{pada: "kata:2:kopi", bunyi: cangkir, gain: .1, pan: .2, aksi: cangkir diletakkan}]`. Bunyi: `cangkir kursi
napas tarik_napas pintu_mobil_buka pintu_mobil_tutup` dan semua efek mode narasi.
**Mobil datang:** `{pada: "awal:0-6", bunyi: mobil_datang, sampai: "awal:0-1"}`: mendekat, letupan, langsam, lalu mati di waktu `sampai`.
**`bunyi_latar: bersih`** (tingkat film): hanya suara bicara, ditambah bunyi nada yang jelas asalnya (detak jantung, dentum jauh). Pakai untuk film narasi: suasana sintetis (angin, ramai, pasir, ombak) terdengar sebagai desis di HP. QC "Desis latar" menolak derau di jeda kalimat.

**Musik** hanya bila diminta: `musik: [{mulai: 0, suasana: sedih}]` (perlu `fluidsynth` + soundfont FluidR3_GM).

## 5. Layar ponsel

Shot sisipan dengan ponsel di tangan bulat, isi layar mengikuti dialog:

```yaml
shot:
  - mulai: "awal:3"
    plat: meja_raka
    layar: {jenis: chat, nama: Clara, jam: "23.47", pesan: [{pada: "kata:3:halo", t: "Masih bangun?"}, {pada: "akhir:3+.4", t: "Masih.", saya: true}]}
```

`jenis`: `chat` · `panggilan` {masuk, diangkat} · `tagihan` {judul, kartu: [{pada, judul, sub, nilai, tag}]} ·
`rekening` {nama, dari, ke, mulai, riwayat}. Nama aplikasi generik; angka harus berasal dari naskah.

## 6. Mobil

- Genesis: `scripts/film/set/mobil_glb.py` memakai model Car Concept. Unduh dulu: `python3 .claude/skills/ruang-genesis/scripts/film/unduh_aset.py mobil`. **Kredit wajib**, lihat `references/teknologi.md`.
- Bodi menyerupai referensi pengguna (M3, Innova, Avanza, Agya): `scripts/film/set/mobil2.py`, `scripts/film/set/kendaraan.py`; tanpa logo.
- Sudut parkir siap pakai: `parkir:…`.
- **Mobil bergerak langsung di `film.yaml`** (pengemudi 2.5D wajib ada dan digambar otomatis dari `sopir`):

```yaml
plat:
  ngebut: {mobil: m3, jalan: A, sopir: G}     # mobil: m3 innova avanza agya_gr agya
  datang: {urutan: datang}                     # BMW datang lalu berhenti di depan kafe
adegan:
  - {id: 1, suasana: jalan_malam, shot: [{mulai: 0, plat: ngebut}], akhir: 2.5}
```

| `jalan` | Gambar | Laju | Maks |
|---|---|---|---|
| A | depan serong | 97–128 km/j | 2,6 dtk |
| B | samping, roda dekat | 94–107 km/j | 1,9 dtk |
| C | melintas | 140 km/j | 2,4 dtk |
| D | belakang lalu mengerem | 122→83 km/j | 2,2 dtk |
| E | pelan | 61–68 km/j | 1,6 dtk |

  Suara mesin, ban, dan angin dibuat otomatis dari laju yang sama (`fisika_mobil.py`), jadi tidak perlu `foley`. Shot yang lebih panjang dari urutannya ditolak saat `rencana`.
  Setiap frame dirender 3D sungguhan: pratinjau ±4 dtk/frame, final jauh lebih lama. Render di latar; frame yang sudah ada tidak diulang.
  Bodi tiap mobil dipahat sekali (±1 menit), lalu tersimpan di `assets/cache/mobil`.

## 7. Batas yang diketahui

- Tokoh tampak belakang tidak punya wajah; perempuan berambut panjang dari belakang belum rapi. Pilih samping atau depan.
- Naik-turun kursi, memeluk, dan berjabat tangan belum tersedia di `film.yaml`; potong di antara dua sikap atau pakai mode narasi untuk interaksi.
- Kamera bergerak pada plat diam (dorong, geser, ayun, ikut dengan paralaks; jarak kecil). Orbit besar perlu urutan Blender.
- Kerumunan > 6 tokoh memperlambat render; pakai sosok kabur di plat.

## Plat tanpa tokoh dan dunia 3D penuh

```yaml
format: mendatar            # tegak (bawaan) | mendatar 1920x1080 | persegi; selain tegak hanya untuk plat dunia/grafis
plat:
  grafik: {grafis: {jenis: garis, tema: korporat, isi: {judul: ..., seri: [[nama, [angka]]], label: [...], sumber: ...}}}
  dermaga: {dunia: {set: lingkungan, env: harbour_old, kamera: {jenis: lacak, ikut: G, geser: [.6, 0, 1.25], jarak: 5.2, tinggi: .35, sudut: 14, lensa: 32}}}
```

### Motion graphics bernarator (wajib untuk karya grafis)

```yaml
tokoh: {S: {ch: rg-main, suara: {...}}}
plat: {lebar: {set: "narator:lebar"}, medium: {set: "narator:medium"}, samping: {set: "narator:samping"}, dekat: {set: "narator:dekat", samar_layar: 9}}
dialog:
  - {s: S, t: "...", plat: medium, grafis: {jenis: garis, tema: korporat, isi: {...}}}     # tampil di layar studio sampai `grafis` berikutnya, terus berjalan walau kamera berpindah
```

Sudut mendatar (`format: mendatar`): `narator:m_lebar`, `m_medium`, `m_samping`. Layar hampir persegi di sudut tegak: satu pesan per layar, teks besar.

- `grafis`: jenis dan contoh isi di skill `gerak-grafis`. Kalimat yang sudah tampil sebagai tipografi (`kinetik`, `ungkap`, `judul`, …) tidak diulang di subtitle. Matikan subtitle satu
  kalimat dengan `subtitle: false`.
- `dunia`: tahap `dunia` merender setiap frame di Blender dengan tokoh berada di dalam ruang. Skill `dunia-3d`. `sampel` (final) dan `sampel_draf` mengatur mutu dan waktu.
- Contoh: `projects/uji-grafis/film.yaml`, `projects/uji-dunia3d/film.yaml`.
