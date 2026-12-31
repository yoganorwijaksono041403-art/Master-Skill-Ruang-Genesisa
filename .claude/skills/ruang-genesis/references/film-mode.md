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
    cahaya: interior             # interior | malam | siang | dingin, atau {dasar: malam, key: [..]}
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
| `plat`, `plat2` | sudut saat bicara; `plat2` dipakai di paruh kedua kalimat panjang |
| `ekspresi`, `reaksi: {D: tersenyum}` | wajah pembicara; wajah pendengar sesudah maksud kalimat terdengar |
| `gestur: [{kata: teman, jenis: tekan, tahan: .8}]` | `tunjuk buka tekan dada minum angkat`; `tangan: kiri/kanan`, `ke: [x, y]` |
| `kepada` | lawan bicara bila lebih dari dua orang |
| `batin: true` | suara batin: semua mulut diam |

### Tokoh dalam adegan
`pos: [x, y]` meter (y menjauh dari kamera), `hadap: 1/-1`, `duduk: true` atau waktu mulai duduk, `meja` (tinggi meja,
bawaan −19.5), `tangan_duduk: [[paha], [meja]]`, `saku: kiri/kanan/dua`, `benda: {kanan: phone}`, `masuk`/`keluar`,
`tampak: back`, `tinggi`, `berbalik: [{mulai, hadap}]`, `lihat: [{mulai, sampai, tunduk: 14, toleh: 0}]`,
`gestur: [{mulai, jenis}]` (di luar dialog), `ch` (kostum khusus adegan ini).

### Lain-lain per adegan
- `gerak: [{s: R, mulai: 0, dari: [-2.6, .9], ke: [-.55, .55], laju: .95, hadap: 1}]`: berjalan; gerak menyamping memakai langkah terencana: telapak terkunci di tanah, berangkat dan berhenti dari sikap berdiri, bunyi tepat saat telapak mendarat (panjang/tempo langkah dibulatkan, jadi waktu tiba bisa bergeser sedikit dari `laju`).
- `shot: [{mulai: 0, plat: meja_lebar, dorong: .06}]`: shot tambahan; menang atas shot otomatis yang terlalu dekat.
- `wajah: [{s: G, mulai: "akhir:1", sampai: tamat, ekspresi: senyum_tipis}]`: ekspresi di luar dialog.
- `hujan: .8`, `debu: .4`, `buka`/`tutup` (pudar), `bayang`, `grade: {ev, sat, warm, con}`, `gema`.

## 3. Plat (sudut kamera)

`set` menerima tiga bentuk:
1. **Siap pakai**: `kafe:… parkir:… umur20:… ll:…`. Sudut ini sudah dipakai di film jadi, jadi pilihan pertama.
2. **`env:<lingkungan>`**: salah satu dari 72 lingkungan. **Beri `kamera` sendiri**; kamera bawaannya untuk mode narasi dan membuat tokoh terlalu kecil.
3. **`<modul>.<fungsi>`** set sendiri di `scripts/film/set/`, wajib dengan `kamera`.

Daftar: `.venv-blender/bin/python .claude/skills/ruang-genesis/scripts/film/plat.py --daftar`

Kamera untuk tokoh setinggi 1,78 m: jarak 3,8 m dengan `lens: 24, m: 2.0` memberi dua orang utuh; jarak 2,3 m dengan
`lens: 26` memberi satu orang medium. `dof` = jarak fokus (meter), `f` kecil = latar lebih kabur.
Di plat: `zoom`, `sx`/`sy` (geser bingkai; sx positif memindahkan gambar ke kanan), `dorong`, `fokus: R` (yang lain kabur dan
gelap), `sembunyi: [D]`, `hanya: [G]`, `cahaya`, `grade`.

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

**Suasana:** `kafe jalan_malam ruang kantor taman hujan malam ramai angin hening`, bisa digabung `[[kafe, -38], [hujan, -44]]`.
**Foley:** `foley: [{pada: "kata:2:kopi", bunyi: cangkir, gain: .1, pan: .2, aksi: cangkir diletakkan}]`. Bunyi: `cangkir kursi
napas tarik_napas pintu_mobil_buka pintu_mobil_tutup` dan semua efek mode narasi.
**Mobil datang:** `{pada: "awal:0-6", bunyi: mobil_datang, sampai: "awal:0-1"}`: mendekat, letupan, langsam, lalu mati di waktu `sampai`.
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
- Sudut parkir siap pakai: `parkir:…`. Shot mobil bergerak dirender sebagai urutan Blender; rujukan fisika jalan, roda, dan suspensi:
  `scripts/film/set/uji_jalan.py`. Urutan mobil belum terhubung ke `film.yaml`: render terpisah lalu sambung dengan `edit_video.py concat`.

## 7. Batas yang diketahui

- Tokoh tampak belakang tidak punya wajah; perempuan berambut panjang dari belakang belum rapi. Pilih samping atau depan.
- Naik-turun kursi, memeluk, dan berjabat tangan belum tersedia di `film.yaml`; potong di antara dua sikap atau pakai mode narasi untuk interaksi.
- Kamera bergerak pada plat diam (dorongan dan geser kecil dengan paralaks). Orbit besar perlu urutan Blender.
- Kerumunan > 6 tokoh memperlambat render; pakai sosok kabur di plat.
