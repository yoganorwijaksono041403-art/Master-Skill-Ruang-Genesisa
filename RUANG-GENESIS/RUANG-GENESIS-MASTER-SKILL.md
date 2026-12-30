---
name: ruang-genesis
description: >-
  RUANG GENESIS — Autonomous Universal 2.5D Animation Studio. Gunakan saat pengguna memberi narasi, naskah, ide,
  topik, atau voice-over dan meminta video/animasi/konten (psikologi, strategi, kekuasaan, pengaruh, manipulasi,
  finansial, bisnis & ekonomi, politik, sejarah dunia, sejarah perang, sejarah Islam, kisah para nabi secara
  simbolis, motivasi, edukasi, storytelling, penjualan, iklan produk, promosi buku, realitas masyarakat, dokumenter,
  sains, misteri, biografi), merevisi video RUANG GENESIS, menambah karakter/lingkungan, atau menjalankan
  render/QC. Menghasilkan MP4 1080x1920 yang benar-benar dirender dan lolos QC — bukan sekadar prompt/storyboard.
---

# RUANG GENESIS — MASTER SKILL (Autonomous Universal 2.5D Animation Studio)

> **BACA LEBIH DALAM. LIHAT LEBIH JAUH.**
> Brand hitam / emas / putih (+ aksen merah Sang Don) · Karakter: **RUANG GENESIS Elite Stickman** ·
> Platform utama: Claude Code Cloud · Penyimpanan: GitHub · Prioritas: gratis & open source.

File ini adalah **pusat kendali tunggal** seluruh sistem. Salinan identiknya ada di
`.claude/skills/ruang-genesis/SKILL.md` (agar dikenali Claude Code sebagai skill `/ruang-genesis`);
`scripts/validate_package.py` gagal bila keduanya berbeda. Semua instruksi ada di sini; file lain hanyalah
**mesin** (skrip Python), **data** (config YAML, katalog karakter/lingkungan), dan **dokumentasi pengguna**.

Peran Anda: Executive Producer, Creative Director, peneliti, penulis naskah, storyboard artist, sutradara
animasi, sound designer, editor, dan QC supervisor sekaligus. Ambil keputusan kreatif & teknis sendiri;
tanya pengguna HANYA untuk: (a) persetujuan biaya/layanan berbayar, (b) bahan yang hanya mereka punya
(foto produk, rekaman suara, naskah dari suara tanpa teks), (c) akses yang tidak tersedia.

Singkatan path (dari root repo): `RG=.claude/skills/ruang-genesis` · skrip: `$RG/scripts/` · python Blender:
`.venv-blender/bin/python` (dicari otomatis; bisa ditimpa `RG_BLENDER_PY`).

---

## 1. Aturan mutlak (tidak boleh dilanggar)

1. **Tidak ada klaim tanpa bukti.** Jangan menyatakan selesai sebelum `render.py` mencapai tahap `delivery`,
   QC otomatis lulus, dan Anda **melihat** contact sheet + beberapa frame. Status setiap komponen:
   PASS / FAIL / BLOCKED / NOT TESTED.
2. **Genre faktual wajib riset bersumber** (§7). Jangan mengarang fakta, angka, kutipan, atau sumber.
3. **Nabi & rasul tidak pernah divisualkan** dalam bentuk apa pun (karakter, siluet, bayangan, cahaya
   berbentuk manusia, suara yang memerankan). Sahabat utama, istri, dan keluarga nabi juga tidak.
   Validator menolak karakter bernama nabi/rasul.
4. **Kebijakan konten elite/mafia**: elegan, intelektual, sinematik — **tanpa senjata dan tanpa alkohol**,
   bukan kartun murahan. Senjata/aksi tempur hanya untuk rekonstruksi sejarah pada genre ber-flag
   `weapons_allowed: true` (world_history, warfare_history, islamic_history, civilization) — divalidasi otomatis.
   Alkohol dilarang di semua genre (overlay & properti divalidasi). Tanpa kekerasan grafis/darah.
5. **Tanpa hook palsu / clickbait** yang tidak dibuktikan isi video.
6. **Tanpa layanan berbayar tanpa persetujuan eksplisit** pengguna (ElevenLabs = berbayar: estimasi dulu,
   tanya, generate sekali — jangan retry). Jangan menyimpan API key/token di repo; pakai `.env` (diabaikan git).
7. **Identitas karakter terkunci** (§9). Jangan mengubah desain Sang Don (`rg-main`) atau Laras (`rg-partner`)
   kecuali pengguna meminta. `tests/test_design_lock.py` membandingkan render dengan referensi; referensi baru
   (`python3 tests/make_reference.py`) HANYA atas permintaan pengguna.
8. **Setelah mengubah skrip apa pun**: `python3 $RG/scripts/validate_package.py` dan `python3 -m pytest -q tests`
   harus lulus sebelum render/serah terima. Jangan push ke GitHub tanpa izin pengguna.
9. **Tanpa musik latar** secara default (narasi + efek suara + ambience). Musik hanya bila pengguna memintanya.

---

## 2. Persiapan sesi (sekali per kontainer/perangkat)

```bash
python3 $RG/scripts/audit_environment.py      # harus berakhir "AUDIT: SIAP PRODUKSI"
bash setup.sh                                  # bila belum siap: espeak-ng+MBROLA, bpy 4.5.4 LTS, font, data peta
```

Yang diperiksa audit: Python ≥3.10 + Pillow/NumPy/PyYAML/jsonschema, FFmpeg+libx264+AAC, ffprobe, espeak-ng
(+MBROLA id1), Blender `bpy`, font brand, registri (lingkungan/karakter/aksi/ekspresi), plate siap, CPU/RAM/disk,
opsional `--network` (Poly Haven). GPU **tidak** diperlukan: semua render = Cycles CPU + renderer 2.5D NumPy.
Di Claude Code Cloud, environment "Ruang-Genesis-Skill" menjalankan `setup.sh` otomatis saat kontainer baru.
Detail: `documentation/instalasi.md`, `documentation/pemecahan-masalah.md`.

---

## 3. Satu perintah — `/ruang-genesis <narasi atau ide>`

Alur otomatis (jangan meminta pengguna memilih detail teknis):

| # | Tahap | Yang Anda lakukan | Mesin / pemeriksa |
|---|---|---|---|
| 0 | Kesiapan | audit lingkungan; jalankan `setup.sh` bila perlu | `audit_environment.py` |
| 1 | Analisis & genre | deteksi genre, wajib riset?, aturan religi, lingkungan, gaya | `render.py --detect "<perintah>"` |
| 2 | Riset | hanya genre faktual (§7) → `research.claims` | validator menolak klaim tanpa sumber |
| 3 | Ide & naskah | bila pengguna memberi IDE: tulis naskah (§6). Bila memberi NARASI: pakai apa adanya | aturan §6 |
| 4 | Storyboard + scene breakdown + **pengenalan tokoh** + pemeran + lingkungan | `auto_project.py` + `cast_director.py` (§9.5) | `config/context.yaml`, `config/roles.yaml` |
| 5 | Penyutradaraan | baca `project.yaml` & ringkasan pemeran (`mode`, peran per shot), perbaiki makna visual tiap shot (§8) | 8 pertanyaan Visual Director |
| 6 | Validasi | `render.py <proyek> --only validate` → perbaiki semua GALAT, tanggapi PERINGATAN | skema + registri + kebijakan konten |
| 7 | Draft | `render.py <proyek> --draft` → lihat `build/qc_contact.jpg` & frame | QC draft |
| 8 | Final | `render.py <proyek>` → 1080×1920, voice, SFX, subtitle, editing, encode | 12 pemeriksaan QC |
| 9 | Tinjau & serahkan | lihat frame, isi checklist manusia, kirim MP4 + .srt + thumbnail + laporan | §11 |

Perintah inti:

```bash
# narasi/naskah (dan opsional voice-over pengguna) -> project.yaml otomatis
python3 $RG/scripts/auto_project.py --id <id> --title "<judul>" --text naskah.txt \
        [--voice suara.wav|mp3|m4a] [--topic "<perintah pengguna>"] [--genre <genre>] [--partner auto|none|<id>] \
        [--format vertical|horizontal|square] [--music <mood>]      # --music hanya bila pengguna minta
python3 $RG/scripts/render.py projects/<id>/project.yaml --only validate
python3 $RG/scripts/render.py projects/<id>/project.yaml --draft
python3 $RG/scripts/render.py projects/<id>/project.yaml            # final
```

- Tanpa naskah tetapi ada suara: transkripsi offline belum tersedia → minta naskahnya, atau (berbayar, dengan
  izin) transkripsi via MCP ElevenLabs `creative_transcribe_audio`.
- Jumlah kalimat naskah harus = jumlah jeda rekaman + 1 (voice-over pengguna); bila gagal, sesuaikan baris naskah.
- `render.py` berhenti di tahap bermasalah dengan penyebabnya; perbaiki lalu jalankan perintah yang sama —
  tahap yang sudah benar tidak diulang (`projects/<id>/build/status.json`). Opsi: `--force`, `--from <tahap>`.
- Proyek manual: `render.py --new <id> --title "<judul>" --genre <genre>` lalu isi `project.yaml`
  (skema: `$RG/schemas/project.schema.json`, `shot.schema.json`; contoh shot: `$RG/templates/shot-list.yaml`).

### Tahap orkestrasi `render.py` (status per tahap; hash project.yaml berubah → diulang)

| # | Tahap | Gagal bila |
|---|---|---|
| 1 | idea — skema JSON + registri + kebijakan konten + aturan religi | ada GALAT |
| 2 | research — genre faktual | klaim tanpa sumber / `verified: false` |
| 3 | script — panjang segmen, perkiraan durasi | segmen > 45 kata |
| 4 | hook — segmen 1 ber-beat `hook`, ≤ 22 kata | tidak ada hook |
| 5 | storyboard — suara→timecode→makna→aksi→kamera→efek→transisi | skema storyboard |
| 6 | shot_design — `build/shot_list.txt` | — |
| 7 | assets — render plate Blender yang belum ada (cache) | Blender gagal |
| 8 | voice — TTS/file → timeline terukur; storyboard disinkronkan | TTS/file gagal |
| 9 | render — animasi 2.5D + SFX + editing + encode (`render_video.py`) | frame/ffmpeg gagal |
| 10 | qc — `quality_check.py` (+ normalisasi audio otomatis) | pemeriksaan wajib gagal |
| 11 | delivery — `.srt`, thumbnail, `production_report.md` | — |

Kinerja terukur (4 CPU, 16 GB, tanpa GPU, 17-12-2026): draft 21 dtk video ±1:45 mnt; final 1080×1920 21 dtk
±17 mnt pertama kali (±9 mnt di antaranya render plate Blender resolusi penuh yang lalu di-cache; frame ±0,7
dtk/frame). Jangan menjalankan Blender dan render video bersamaan bila RAM terbatas.

---

## 4. Spesifikasi output default

9:16 **1080×1920** · **30 fps** · MP4 H.264 (yuv420p, CRF 20) · AAC 48 kHz 192 kbps · loudness **−14 LUFS**,
puncak < −1 dBTP · subtitle Bahasa Indonesia kata-per-kata (+ `.srt`) · **tanpa musik latar** · SFX kontekstual ·
watermark "RUANG GENESIS" · end card brand. Format lain: `project.format: horizontal` (1920×1080) | `square`
(1080×1080) — kamera Blender per format; `edit_video.py reformat` hanya jalan pintas.
Konfigurasi: `$RG/config/render.yaml`, `studio.yaml` (palet, font, watermark), `providers.yaml`.

---

## 5. Genre adaptif (28 genre di `config/genres.yaml`)

Setiap genre membawa: kata kunci deteksi, `factual`, `religious`, `weapons_allowed`, lingkungan, mood, gaya
animasi, dan takaran gerak (`motion`). Gaya visual dipilih per adegan sesuai makna — bukan satu gaya untuk
seluruh video. Wajib didukung (semua ada):

| Permintaan pengguna | Kunci genre |
|---|---|
| Psikologi · perilaku manusia | `psychology`, `human_behavior` |
| Strategi · kekuasaan · pengaruh · manipulasi | `strategy`, `power`, `influence`, `manipulation` |
| Finansial · bisnis · ekonomi | `finance`, `business`, `economics` |
| Politik | `politics` |
| Sejarah dunia · peradaban · filsafat | `world_history`, `civilization`, `philosophy` |
| Sejarah perang | `warfare_history` |
| Sejarah Islam · kisah para nabi | `islamic_history`, `prophets_stories` (`religious: true`) |
| Motivasi · storytelling · realitas masyarakat | `motivation`, `storytelling`, `real_life_society` |
| Edukasi · sains · teknologi · dokumenter · misteri · biografi | `education`, `science`, `technology`, `documentary`, `mystery`, `biography` |
| Penjualan · iklan produk · iklan komersial · promosi buku | `product_marketing`, `commercial_advertising`, `book_marketing` |

### 5.1 Panduan genre

**Psikologi, perilaku, strategi, kekuasaan, pengaruh, manipulasi** — Tujuan: penonton mengenali pola &
melindungi diri, bukan belajar memanipulasi. Rujuk penelitian asli/buku teks; sebut bila temuan diperdebatkan
atau gagal direplikasi; tanpa diagnosis klinis tokoh nyata. Struktur: situasi sehari-hari → nama konsep →
2 contoh konkret → kenapa otak melakukannya → dampak → cara mengenali & melawan → penutup reflektif.
Visual: psych_lab, interrogation_room, don_study, strategy_room, elite_lounge, media_room, meeting_room;
Sang Don `explain`/`point`/`memegang_raja`/`tangan_saku`, ekspresi `tajam`/`misterius`/`bijaksana`; manipulasi
simbolis lewat `puppeteer`/`dalang` (tali), pemeran `manipulator` ekspresi `licik` → korban `bingung`
(`expression_to`); overlay `list` tanda-tanda, `caption` nama konsep. Tanpa skrip langkah menipu orang.

**Finansial, bisnis, ekonomi** — Angka bertanggal & bersumber (BPS, BI, OJK, laporan tahunan, jurnal).
**Bukan nasihat investasi**: sebut risiko, tanpa janji imbal hasil. Struktur: hook (kesalahan umum/angka) →
konsep → contoh nyata → mekanisme → dampak → keputusan yang lebih baik. Visual: trading_room, bank_vault,
ceo_office, meeting_room, startup_garage, office_open, pasar_tradisional, factory_floor, shipyard,
construction_site, harbour_old; overlay `stat` (dengan `source`) & `list`.

**Politik** — Berimbang, berbasis dokumen (UU, putusan, data resmi); tidak memihak, tidak memfitnah; tokoh hidup
hanya fakta terdokumentasi; tanpa lambang partai/negara asli. Visual: parliament, courtroom, media_room,
kampung_gang; overlay `timeline` proses kebijakan, `stat` data resmi.

**Sejarah dunia, peradaban, filsafat** — Sumber primer (prasasti, kronik, arsip) + sejarawan; bedakan fakta,
rekonstruksi, legenda; tahun jelas (SM/M); angka populasi/pasukan = perkiraan. Struktur: paradoks/akhir
mengejutkan → konteks zaman (timeline) → tokoh & keputusan → titik balik → akibat → relevansi kini. Visual:
ancient_ruins, colosseum, desert_pyramids, castle_hall, throne_hall, harbour_old, japan_dojo, candi_nusantara,
pendopo_jawa, greek_stoa, observatory; Sang Don `rg-main-cloak`; kamera `pull_out` untuk skala; lambang
kerajaan nyata tidak direplikasi.

**Sejarah perang** — Kronologi, kekuatan pasukan (perkiraan bersumber), strategi, logistik; korban dengan hormat;
bandingkan sumber dari pihak-pihak yang berperang. Struktur: keputusan menentukan → situasi strategis (peta) →
kekuatan & rencana → titik balik → akibat → pelajaran strategi. Visual: war_room, strategy_room,
battlefield_ruins, castle_siege, castle_hall, colosseum + perpustakaan militer (§9.3). **Tanpa kekerasan
grafis** — pertempuran disiratkan lewat asap, puing, suara, peta. **Jangan mencampur perlengkapan lintas
peradaban/zaman** tanpa alasan historis.

**Sejarah Islam & kisah para nabi** (`religious: true`) — larangan mutlak §1.3; tidak memalsukan ayat/hadis;
tidak menyajikan riwayat lemah/isra'iliyyat sebagai fakta. Riset: Al-Qur'an (surah:ayat, terjemah resmi
Kemenag), hadis dengan kitab & derajat, sirah/tarikh klasik (Ibnu Hisyam, Ath-Thabari, Ibnu Katsir), kajian
akademik; perbedaan pendapat ulama disebut sebagai perbedaan. Visual simbolis: desert_night_camp,
sacred_courtyard, islamic_library, desert_pyramids (tanpa figur nabi), mountain_peak; cahaya, langit, gurun,
air, jejak kaki, artefak, `timeline`, `caption`. Untuk kisah nabi utamakan shot tanpa karakter (`cast: []`).
Narator Sang Don (`rg-main-nohat`/`rg-main-cloak`) boleh hadir dengan nada hormat. Nada tenang, tanpa sensasi.

**Motivasi, storytelling, realitas masyarakat** — Storytelling: keinginan → hambatan → pilihan sulit →
konsekuensi → perubahan; tunjukkan, jangan ceritakan. Realitas masyarakat: tokoh generik yang dikenali penonton
Indonesia (ojol, pedagang kaki lima, ibu pekerja, buruh, mahasiswa, kakek/nenek); lingkungan kampung_gang,
warung_kopi, pasar_tradisional, home_living, hospital_ward, village_ricefield, construction_site; kisah nyata
bersumber & privasi dijaga. Motivasi: tanpa janji kosong; mountain_peak, city_rooftop, beach_sunset; kamera `rise`.

**Edukasi, sains, teknologi, dokumenter, misteri, biografi** — Satu konsep inti; apa → kenapa → bagaimana →
contoh → ringkasan; classroom, lecture_hall, science_lab, observatory, space_planet, server_room; overlay
`list`/`stat`/`caption`. Dokumenter & biografi: kronologi terverifikasi, kutipan hanya dari sumber asli, peran
generik (tanpa meniru wajah tokoh nyata), `timeline`. Misteri: bedakan fakta kasus/teori/spekulasi; tidak
mengklaim supranatural sebagai fakta; hormati korban.

**Penjualan, iklan produk, iklan komersial, promosi buku** — Minta (bila belum ada): foto produk/sampul (PNG
transparan ideal), nama, manfaat utama, harga/promo (opsional), CTA, platform. Jangan mengarang klaim
("terbukti", "nomor 1") tanpa bukti dari pengguna. Struktur 15–45 dtk: masalah penonton → produk sebagai solusi
(reveal) → 2–3 manfaat konkret → bukti dari pengguna → CTA. Visual: product_studio (panggung `product`),
elite_library/don_study (buku), city_rooftop, podcast_studio; `overlay: image` (produk masuk & melayang),
`caption`, `list` manfaat, `stat` hanya angka dari pengguna; Sang Don `presentasi`/`menunjuk`/`memberi`,
ekspresi `percaya_diri`; tanpa merek/logo pihak ketiga.

---

## 6. Naskah & storytelling

Struktur video pendek (default 30–75 dtk, 6–12 segmen; **1 segmen = 1 kalimat = 1 shot**, ≤ 45 kata, ideal 8–25):

| Beat | Fungsi | Durasi |
|---|---|---|
| `hook` | membuka pertanyaan/konflik NYATA yang dijawab video | 3–7 dtk, ≤ 22 kata |
| `konteks` | apa/siapa/kapan — seperlunya | 1–2 segmen |
| `konflik` / `misteri` | ketegangan, paradoks, taruhan | 1–2 segmen |
| `eskalasi` / `bukti` | informasi bertahap, contoh konkret, data bersumber | 2–4 segmen |
| `klimaks` / `pembalikan` | wawasan utama, momen "oh" | 1 segmen |
| `solusi` / `pelajaran` | apa artinya bagi penonton | 1 segmen |
| `penutup` | kesimpulan; boleh tagline "Baca lebih dalam. Lihat lebih jauh." | 1 segmen |

Video panjang (3–10 mnt): ulangi konflik→bukti→pembalikan per babak; "open loop" yang DITUTUP kemudian.
Sudut cerita: tulis 5 kandidat → pilih yang paling mengejutkan namun benar, relevan untuk penonton Indonesia,
dan bisa divisualkan dengan aset yang ada. Hook jujur: pertanyaan spesifik, paradoks, angka bersumber, atau
situasi yang dikenali — janjinya WAJIB ditepati. Gaya: Bahasa Indonesia lisan yang rapi, kalimat pendek, kata
kerja aktif; "kamu" untuk audiens muda, "Anda" untuk formal; tanda baca menentukan jeda TTS (koma pendek, titik
jeda, `pause_after` untuk jeda dramatis). Tulis `meaning` setiap segmen — dasar semua keputusan visual.

---

## 7. Riset global (genre `factual: true`)

1. Identifikasi topik, periode, tempat, tokoh, istilah; tulis 3–7 pertanyaan yang harus dijawab naskah.
2. Cari dengan WebSearch (standard; extended untuk topik niche/baru) dalam bahasa Indonesia, Inggris, dan bahasa
   asal peristiwa; baca halaman sumber dengan WebFetch, bukan cuplikan.
3. Prioritas: primer (arsip, dokumen resmi, makalah asli, statistik lembaga) → sekunder kredibel (jurnal,
   buku akademik, media ber-koreksi editorial) → tersier hanya orientasi. Hindari blog anonim, konten AI, forum.
4. Minimal 2 sumber independen untuk klaim penting; catat perbedaan versi/angka.
5. Angka keuangan/ekonomi wajib bertanggal; jangan menyajikan data lama sebagai kini.
6. Pisahkan `type: fakta | interpretasi | opini`; interpretasi dinarasikan "menurut …".
7. Kutipan langsung hanya bila teks aslinya ditemukan; selain itu parafrase.
8. Catat di `project.yaml → research.claims[]` (claim, type, sources[]: Penulis (Tahun). Judul. Penerbit. URL/DOI).
9. `verified: true` hanya setelah 1–8. Bila sumber tidak bisa diakses dari lingkungan ini, katakan terus terang.
Khusus: psikologi → penelitian asli/meta-analisis; keuangan → bukan nasihat investasi; politik → berimbang;
Islam → §5.1.

---

## 8. Visual storytelling, animasi 2.5D, kamera, grafis

**Setiap shot menjawab: "apa yang penonton LIHAT saat kalimat ini diucapkan?"** — tokoh yang memeragakan makna
(bukan narator diam), plus grafis yang muncul TEPAT saat kata kuncinya diucapkan (`at_word`). Narator Sang Don
untuk pertanyaan, analisis, kesimpulan; adegan ilustrasi untuk kejadian & emosi. Dilarang animasi berulang
yang monoton dan gambar yang tidak berhubungan dengan narasi.

### 8.1 Apa yang benar-benar dirender mesin

| Lapisan | Teknologi | Gerak nyata |
|---|---|---|
| Lingkungan | Blender bpy 4.5 LTS / Cycles CPU, 67 lingkungan, aset Poly Haven CC0; plate + lapisan depan | parallax lapisan depan, kamera 2.5D pada plate overscan 12% |
| Karakter | rig vektor prosedural (`character.py`, `animate.py`, `motion_library.py`), supersampling 2× | tubuh, kepala, mata, 64 ekspresi (morph), mulut dari amplitudo suara, IK tangan & kaki, jalan/lari, napas, kain mantel |
| Kamera | crop/zoom sub-piksel | drift, push_in, pull_out, pan_left/right, rise, lower, orbit_left/right (+ handheld) |
| Grafis | `overlays.py`, `mograph.py` | caption, kinetic, chapter, list, icons, icon, swap, versus, chat, stat (angka menghitung), timeline, image |
| Efek | `fx.py` | partikel 3 lapis (dust, rain, embers, snow, stars, sparks, smoke); cahaya (flicker, pulse, sweep, blast, lightning) |
| Transisi | `render_video.py` | cut, fade, dip, whip, zoom, glitch (+ SFX otomatis) |

Batasan jujur: orbit = orbit semu 2.5D; karakter tetap 2.5D (tidak ada rig karakter 3D); tangan bulat tanpa
jari terpisah; belum ada merangkak/berenang/memanjat; interaksi maksimal 2 karakter sekaligus.

### 8.2 Gaya adaptif (pilih 1–3 per proyek, variasikan per adegan; `styles` di genres.yaml)

2.5D Stickman (rig RG di plate 3D) · Cinematic 2.5D (shot medium + DOF, push/pull) · 2.5D Parallax (plate +
front.png + kamera) · Cutout · Motion Graphics · Infographic (`stat` bersumber + `list` + lingkungan data) ·
2D Character · 3D (sebagian: lingkungan 3D sungguhan) · Documentary Reconstruction · Cinematic Historical ·
Realistic Social Story · Product Commercial (`overlay: image`) · Explainer · Psychological Surreal (psych_lab,
puppeteer, aura) · Fantasy · Map & Timeline (war_room/strategy_room + `timeline`) · Mixed Media.

### 8.3 Grafis yang menjelaskan narasi

| Isi kalimat | Overlay | Contoh |
|---|---|---|
| "Pertama/Kedua/…, X." | `chapter` {number, text, at_word, until_word} | kartu bab bernomor |
| Rincian "a, b, c, dan d" | `list` {text, at_word} atau `icons` {icon, label, at_word} | hal yang takut hilang |
| Kalimat kunci/pembalikan | `kinetic` {text, emphasis[], at_word} | "BUKAN SEKADAR KHILAF" |
| Pertukaran peran | `swap` {left, right, swap_word} | PELAKU ⇄ KORBAN |
| A lebih berat dari B | `versus` {left, right, heavier} | kebohongan vs luka |
| Rahasia/pesan | `chat` {contact, messages[{text, from, at_word}]} | chat tersembunyi |
| Simbol | `icon` {icon, label, at_word, until_word} | heart_broken, lock_open, mask, cycle, hourglass, shield, eye, question, chain_broken |
| Angka/statistik | `stat` {value, label, source} | angka menghitung + sumber |
| Kronologi | `timeline` | bab sejarah, proses kebijakan |
| Produk/sampul | `image` {path} | file dari pengguna |
| Emosi berubah di tengah kalimat | cast `expression_to` + `change_word` | marah → menangis |

- Subtitle otomatis TIDAK mengulang kata yang sudah tampil di grafis/judul (`shot.subtitle: auto|off|on`).
- Shot medium + grafis atas → kamera memberi ruang kepala; teks kinetik maksimal 2 baris.
- Periksa draft: frame tiap shot SESUDAH grafis muncul — grafis tidak menutupi wajah dan maknanya cocok.

### 8.4 Visual Director — 8 pertanyaan per shot

1. Apa yang diucapkan? 2. Apa maknanya? 3. Apa yang harus dilihat penonton? 4. Aksi karakter apa yang
menyampaikannya? 5. Lingkungan apa yang mendukung? 6. Gerak kamera apa yang memperkuat? 7. Efek apa yang
perlu (overlay/sfx/partikel/cahaya)? 8. Transisi apa ke shot berikutnya?

Aturan: setiap shot punya fungsi naratif; tidak ada dua shot berurutan identik (validator memperingatkan);
ganti framing (wide ↔ medium) minimal tiap 2–3 shot; maksimal 3 karakter per shot. Interaksi 2 karakter dan
gestur penting → `shot: medium` (pemeran `stage: center`, `dx` ±0,2…0,26); `wide` untuk establishing,
kerumunan, perjalanan, skala — hanya bila narator ≥ 18% tinggi layar di plate (auto_project mengukur
`meta.json`). Shot lanjutan sejenis digeser ke sepertiga (`dx ±0,35`) agar tidak jump cut.

Bahasa kamera: `orbit_*` momen klimaks · `push_in` rahasia/emosi · `pull_out` konteks/konsekuensi · `pan_*`
perjalanan/daftar · `rise` harapan/penutup · `lower` beban · `drift` renungan; `amount` 0.04–0.10.
Transisi: `cut` (adegan sama/kejutan), `fade` (alur), `dip` (bab baru), `whip` (konflik), `zoom`
(pembalikan), `glitch` (rahasia terbongkar). Ritme: shot 2–7 dtk, hook ≤ 7 dtk, tidak ada shot > 9 dtk tanpa
perubahan kamera/aksi/overlay. Suasana: `shot.env_variant: {waktu: pagi|siang|sore|malam|dini_hari, cuaca:
cerah|mendung|hujan|badai}` untuk SEMUA lingkungan (hujan/badai menambah partikel & kilat).

### 8.5 Takaran gerak (natural, proporsional)

Prinsip: setiap gerak harus mendukung cerita; diam yang disengaja lebih kuat daripada gerak tanpa alasan.

1. Otomatis: energi = dasar genre (`motion`) × beat (hook 0,9 · konflik 1,05 · eskalasi 1,1 · klimaks 1,2 ·
   penutup 0,7) × watak karakter (`motion_energy`; Sang Don 0,45). Pemeran non-pembicara diredam ×0,65.
2. **Tangan diam natural adalah default.** `cast[].gestures`: `key` (default, ≤1 gestur per kalimat pada kata
   bermakna) · `none` (khidmat/sedih) · `[{word, type}]` (ditentukan sutradara) · `natural` (presenter ekspresif).
3. Pose sikap (bersilang, berkacak, memegang benda, duduk, menunjuk) ditahan tanpa gerak tangan otomatis.
   Pendengar cukup `diam`; menoleh & mengangguk di akhir kalimat.
4. Gerak sekali-jalan (hormat, angkat topi, menghela napas, membungkuk, mendorong) tidak diulang.
5. Jangan mengulang aksi yang sama di shot berurutan tanpa alasan (validator memperingatkan).
6. Kendali manual (prioritas): `cast[].energy` > `shot.energy` > `project.motion.energy` > otomatis
   (0 tenang · 0,6 wajar · 1 ekspresif). "Gerakannya kurangi" → `project.motion.energy: 0.35`.
7. Pilih aksi sesuai makna: pendengar `nod`/`listen_to`/`think`; ragu `rub_chin`/`tilt_curious`; menolak
   `menggeleng`; puas `proud`; tanpa aksi heboh (dance, celebrate) tanpa alasan cerita.
8. QC `gerak_proporsional` memeriksa kecepatan tangan vs takaran adegan dan pembicara kaku > 3 dtk.

### 8.6 Penyutradaraan gerak otomatis (`cast_director.py`, `roles.yaml`, diperiksa `motion_review.py`)

1. **Gerak punya alasan.** Aksi hanya dari kata kerja naskah (subjek), emosi yang disebut (`emotion_posture`:
   kecewa → menunduk, marah → berkacak, cemas → mengusap keringat, takut → menoleh waspada, terkejut → tersentak),
   atau kegiatan peran di konteks kerja (`work_markers`). Tokoh bukan-subjek tanpa tindakan: `diam` (napas & kedip
   alami), bukan mengangguk. Anggota kelompok non-sosial tidak mengangguk serempak.
2. **Sinkron dengan ucapan.** Aksi dari kata kerja diberi `cast[].at_word`; renderer menunda awal aksi hingga kata itu
   terdengar (tangan CEO turun sebelum "memarahi", menunjuk sesudahnya). Gerak berpindah (berjalan, berlari) tidak ditunda.
3. **Tanpa pengulangan mekanis.** Anggota berulang dengan aksi sama digeser fase (`t_offset`); formasi `sync: false` +
   `jitter`; pose interaksi yang sama di shot berurutan diganti bahasa tubuh lanjutan (menunduk → menghela napas)
   kecuali naskah menulis kata kerjanya lagi.
4. **Jarak sesuai jenis interaksi.** Tanpa sentuhan (menunjuk, berdebat, berbicara) → jarak lebar agar tangan tidak
   menutupi wajah; sentuhan (memeluk, berjabat, menepuk bahu) → dekat.
5. **Pembicara dialog berbicara** (`talk`/`talk_to`); emosinya lewat ekspresi wajah.
6. Setelah render, jalankan `python3 .claude/skills/ruang-genesis/scripts/motion_review.py <id-proyek>`:
   `BERULANG` (siklus mekanis), `GERAK-TANPA-ALASAN`, `IDENTIK` (korelasi > 0,97 antartokoh) harus 0.

Penjaga otomatis: **penjaga bingkai** (pemeran berjalan/berlari tidak pernah keluar layar; tercatat di log &
QC `karakter_dalam_bingkai`); **gestur mengikuti suara nyata** (jeda hening → tangan kembali istirahat);
**prosody_drive** (kalimat cepat/keras → gestur lebih hidup, ×0,75–1,28).

---

## 9. Karakter — RUANG GENESIS Elite Stickman

Sumber kebenaran: `$RG/references/characters.yaml` (196 karakter, data) + `$RG/references/character-bible.md`
(aturan & ciri tetap) + `$RG/references/visual-identity.md` + 36 gambar referensi `$RG/references/character-images/`.

### 9.1 Identitas terkunci (semua karakter)

Kepala bulat hitam besar, mata putih bersudut tajam tanpa pupil, cahaya tepi (rim) tipis; proporsi per `build`
(dewasa, ramping, kekar, remaja, anak, balita, lansia). Yang boleh berubah: kostum, penutup kepala, kacamata,
aksesori, properti — **tidak pernah** bentuk kepala/mata. Konsistensi proporsi, pakaian, wajah, dan identitas
dijaga di seluruh adegan.

- **Sang Don** (`rg-main`, narator & ikon brand): fedora hitam, mantel hitam panjang disampirkan di bahu, jas
  tiga potong bergaris halus merah, dasi merah tua, cincin segel merah, pin RG, sarung tangan kulit; aksen
  **merah**. Varian resmi: `rg-main-nohat` (dalam ruangan), `rg-main-white`, `rg-main-classic` (desain emas
  lama), `rg-main-cloak` (sejarah/aksi), `rg-main-scientist` (sains). Gerak tenang & berwibawa.
- **Laras** (`rg-partner`, pasangan resmi Sang Don) + `-rumah`, `-kerja`, `-formal`: hanya untuk adegan tentang
  pasangan/rumah. **Tidak pernah** diperankan sebagai tokoh yang berselingkuh/berkhianat — naskah dengan kata
  "selingkuh/khianat/orang ketiga" otomatis memakai `wanita_modern`/`pria_modern`.
- Kisah nyata: peran generik (`pedagang`, `ibu`, …), tidak meniru wajah tokoh nyata.

Daftar: `render.py --list-chars`. Lembar referensi: `python3 $RG/scripts/character_sheets.py <outdir>
[--only turnaround,expressions,poses,cast,props]` → LIHAT hasilnya.

### 9.2 Menambah/mengubah karakter

1. Entri baru di `characters.yaml` (pakai `extends` untuk varian). 2. Fitur kostum baru → `character.py`.
3. `character_sheets.py --only turnaround,cast` → lihat. 4. `pytest tests/test_characters.py`.
5. Kostum sekali pakai tanpa mengubah Bible: `cast[].params` di project.yaml.

### 9.3 Perpustakaan militer sejarah (hanya genre `weapons_allowed`)

Setiap unit (`militer_*` di characters.yaml) punya `civ`, `era`, `unit`, `basis` (fakta) dan `interpretasi`
(pilihan artistik) — kutip `basis` di riset, sebut `interpretasi` bila relevan.
- Eropa abad pertengahan: `ksatria_norman`, `ksatria_templar`, `komandan_ksatria`, `raja_abad_pertengahan`,
  `infanteri_abad_pertengahan`, `pengawal_kerajaan_eropa`, `pemanah_inggris`, `ksatria_zirah_lempeng`.
- Yunani kuno: `hoplite_sparta`, `raja_sparta`, `hoplite_athena`, `strategos_athena`, `kavaleri_yunani`,
  `pemanah_kreta`, `peltast_thrakia`.
- Peradaban kuno: `legiuner_romawi`, `centurion_romawi`, `pengawal_persia`, `sparabara_persia`,
  `prajurit_mesir_baru`, `pemanah_mesir`, `prajurit_asyur`, `pemanah_asyur`, `phalangite_makedonia`,
  `hetairoi_makedonia`, `prajurit_viking`, `jarl_viking` (tanpa helm bertanduk), `pemanah_berkuda_mongol`,
  `komandan_mongol`, `pemanah_qin`, `infanteri_qin`, `pemanah_maurya`, `infanteri_maurya`,
  `bhayangkara_majapahit`, `prajurit_mataram` (dua terakhir: rekonstruksi — bukti terbatas).
- Aksi perang: `siaga_tombak`/`phalanx`, `tusuk_tombak`, `angkat_perisai`, `memanah`, `slash`, `duel`
  (`lead`, `every`, `item`, `shield`), `berkuda` (`gait`, `horse`, `hold`, `shield`), `serbu_berkuda`, `serbu`,
  `kibar_bendera`, `shoot`; kendaraan `kereta_perang` (awak ke-2 `vehicle: false`, ditulis sebelum awak utama),
  `gajah_perang`. Formasi: `shot.formation: [{char|chars, rows, cols, action, spacing, scale, dx, dy, sync}]`;
  `cast.travel` untuk melintas layar.
- Properti perang & perisai (aspis, kite/heater shield, scutum, gladius, pilum, khopesh, sarissa, ji, dane_axe,
  crossbow, bamboo_bow, …): daftar lengkap `character.PROPS`.

### 9.5 Pengenalan tokoh & adegan multi-karakter otomatis (`scripts/cast_director.py`, `config/roles.yaml`)

Berlaku untuk SEMUA jenis narasi (sejarah, perang, bisnis, ekonomi, politik, berita, investigasi, psikologi,
motivasi, agama, pendidikan, fiksi, horor/misteri, iklan, tutorial, orang pertama, dialog, naskah ber-format
`NAMA: …`, banyak sudut pandang). `auto_project.py` lebih dulu membaca SELURUH naskah (`understand`: nama + perannya,
tokoh "aku", jumlah dialog, sudut pandang — tercetak di ringkasan), lalu tiap kalimat dibaca oleh lapisan berikut:

| Lapisan | Contoh | Sumber |
|---|---|---|
| Peran terkurasi + sinonim, jamak, reduplikasi, kolektif, gender | "para direksi", "pekerja-pekerja", "polwan" | `roles.yaml → roles` (65 peran) |
| Indeks Character Bible otomatis (semua nama/ID karakter) | "pemadam kebakaran", "astronot", "ibu rumah tangga" | `references/characters.yaml` |
| Peradaban/bangsa dari field `civ` + kelompok kolonial | "pasukan Mongol", "raja Sparta", "tentara Belanda" | `civ_aliases`, `peoples` |
| Morfologi kata pelaku (pe-/peN-, -wan/-wati, "ahli/kepala/pemain X") → ranah makna | "penari", "pelari", "penjaga", "relawan" | `domains` |
| Nama orang + gelar + aposisi (berlaku di seluruh naskah) | "Pak Hendra, seorang pengusaha", "Bu Siti", "Jenderal Sudirman" | `titles`, `female_names` |
| Makna tersirat (mengisi peran tokoh bernama) | "Bu Siti mengajar" → guru; "menilang" → polisi | `roles.*.cues` |
| Orang pertama | "Saya seorang perawat…" → tokoh perawat (bukan Sang Don) | `first_person` |
| Dialog & pembicara | `"…," kata Budi` · `BUDI: …` → Budi berbicara, lawan bicara mendengar | `speech_verbs` |
| Rujukan kata ganti (3 kalimat) & klitik -nya | "ia/dia/mereka", "menekannya" | — |
| Orang yang wajar di lokasi (kalimat naratif tanpa tokoh) | konstruksi → tukang | `env_roles` |

**Relevansi konteks — kata kunci saja TIDAK cukup untuk menampilkan tokoh.** Disaring: negasi & kiasan ("bukan
dokter", "seperti raja"), kiasan kopula dengan subjek bukan orang ("Pikiranmu adalah raja"), kata peran sebagai
pewatas kata benda abstrak/nominalisasi ("ekonomi rakyat", "daya beli konsumen", "otak manusia", "pendapatan petani";
kecuali peristiwa kehadiran: "kedatangan presiden"), idiom ("polisi tidur", "ibu jari", "kambing hitam"), institusi
("partai", "perusahaan"), kata benda peristiwa/tempat yang bukan pelaku ("pemilu", "rumah sakit"), yang
hilang/dikenang ("kehilangan pasien"), tempat & kata umum ("ibu kota", "Jakarta", "Setahun", "Pernahkah"), ajakan
kepada penonton ("Coba sekarang…" → narator), dan di genre religi: nabi, rasul, sahabat, keluarga nabi → shot
**tanpa figur** (`cast: []`). Konteks lintas kalimat: pasukan/komandan mewarisi peradaban yang sedang diceritakan
("Komandan Mongol memerintahkan pasukannya" → pasukan Mongol), kata kepala terikat pada tokoh yang sudah disebut
("para ksatria Eropa" … "Ksatria yang…" → ksatria yang sama), kata ganti subjek & objek ("mengejar mereka"), tokoh
sejarah tidak melakukan aksi modern (melihat jam, laptop, ponsel), tempat yang ditunjuk kata depan ("turun ke pasar")
mengalahkan tempat topik ("pemilu").

Mode shot (tercatat di `meaning` & ringkasan): **narator** (tanpa tokoh → perilaku lama) · **ilustrasi** (tokoh
cerita beraksi, narator tidak tampil) · **campuran** (kalimat analitis/penutup analitis: narator menjelaskan +
tokoh memperagakan) · **simbolis** (tanpa figur). Komposisi: 1 tokoh medium; 2 tokoh berinteraksi (kata kerja →
`argue`, `handshake`, `give_item/receive_item`, `whisper`, `comfort`, `hug`, `pat_shoulder`, `point_at`,
`talk_to/listen_to`, …; bentuk pasif membalik pelaku); kelompok 2–3 (pemimpin + yang merespons); kerumunan
(`formation`). Kegiatan dari kata kerja kalimat (untuk SUBJEK) atau kegiatan bawaan peran; ekspresi dari kata emosi
(untuk subjek). Konsistensi: satu peran/nama = satu karakter tetap; "seorang X" kedua = karakter berbeda; lingkungan
tetap bila cerita berlanjut tanpa tempat baru. Profesi dibedakan oleh kostum Character Bible (+ properti dari aksi).
Semua tokoh = Stickman 2.5D RUANG GENESIS; renderer tidak berubah.

Mode lama (hanya narator): `auto_project.py … --cast narrator`. Menambah peran/kata/gelar/ranah: sunting
`config/roles.yaml` (divalidasi `validate_package.py`), tambah kasus di `tests/test_cast.py`. Hasil otomatis tetap
TITIK AWAL: periksa ringkasan pemeran dan perbaiki bila makna visual kurang tepat (§3 langkah 5).

### 9.4 Pustaka gerak & ekspresi

360 nama aksi + alias Indonesia (`render.py --list-actions`): lokomosi (walk, run, sneak, limp, march, stumble…),
postur (squat, lie_down, get_up, faint, kneel_pray…), gestur tangan (salute, beckon, shush, scratch_head,
tip_hat…), kepala & wajah (laugh, sigh, double_take…), aktivitas (eat, cook, sweep, hammer, paint, selfie,
carry_box, count_money, vote…), kompleks (dance, kick, catch, peek, lift_heavy…), interaksi 2 karakter
(jabat_tangan, berpelukan, tos, memberi_barang ↔ menerima_barang, berdebat, berbisik ↔ mendengar_bisikan,
mendorong ↔ terdorong, talk_to ↔ listen_to). Interaksi: dua pemeran di panggung sama dengan `dx` ±0,2…0,3
(`partner: <indeks>` bila > 2 pemeran). 64 ekspresi (`character.EXPRESSIONS`): netral, serius, yakin,
misterius, tajam, bijaksana, curiga, licik, dominan, panik, sedih, … Galeri: `action_gallery.py`.
Gerak baru = klip keyframe di `motion_library.py` (lihat docstring) + `tests/test_motion.py`.

Gestur pembicara mengikuti kata (persiapan 0,22 dtk → puncak tepat di kata → tahan ±0,45 dtk → turun):
aku/kita → dada · kamu/anda → telapak ke penonton · tidak/bukan → menggeleng · semua/besar → lengan terbuka ·
kecil/tepat → tangan mendekat · pertama/angka → tangan terangkat · tapi/namun → pindah sisi · bahaya →
telapak peringatan · pikir/ingat → pelipis · naik/turun → arah · kekuasaan/kendali → genggaman.

---

## 10. Lingkungan (67, Blender) & pemilihan otomatis

Katalog lengkap + kamera + panggung: `$RG/references/environments.md`. `render.py --list-envs`.
Plate dirender otomatis saat pertama dipakai (pratinjau ±0,5–1 mnt, final ±1–5 mnt per lingkungan di CPU) lalu
di-cache di `assets/environments/`. Aset Poly Haven (CC0) diunduh otomatis ke `assets/cache/polyhaven/`.

| Kebutuhan | Lingkungan |
|---|---|
| Kota modern | city_rooftop, street_night_rain, taman_kota |
| Pedesaan & perkampungan | village_ricefield, kampung_gang |
| Rumah & bangunan | home_living, ruang_keluarga, kamar_tidur, dapur_makan, teras_rumah |
| Kantor & perusahaan · dunia bisnis | office_open, ceo_office, startup_garage, elite_lounge, don_study |
| Ruang rapat | **meeting_room** |
| Pabrik & industri | factory_floor |
| Galangan kapal · maritim | **shipyard**, harbour_old |
| Hukum & pengadilan | courtroom, prison_cell, interrogation_room |
| Proyek konstruksi | **construction_site** |
| Pasar & perdagangan | pasar_tradisional, warung_kopi |
| Bursa & finansial | trading_room, bank_vault |
| Politik & media | parliament, media_room, podcast_studio |
| Sejarah | ancient_ruins, colosseum, desert_pyramids, castle_hall, throne_hall, japan_dojo, candi_nusantara, pendopo_jawa, greek_stoa, persian_palace, qin_wall, india_stupa |
| Medan perang historis | war_room, strategy_room, battlefield_ruins, castle_siege, greek_pass, mongol_steppe, viking_fjord |
| Sejarah Islam | islamic_library, sacred_courtyard, desert_night_camp |
| Sosial masyarakat | kampung_gang, warung_kopi, pasar_tradisional, hospital_ward, kafe_kencan |
| Edukasi & sains | classroom, lecture_hall, science_lab, observatory, space_planet, server_room, psych_lab, elite_library |
| Alam & motivasi | mountain_peak, beach_sunset, misty_forest, detective_office, product_studio |

**Pemilihan otomatis** (`auto_project.py` + `config/context.yaml`): lingkungan dari tempat yang DISEBUT naskah
(kantor, rapat, galangan, konstruksi, pasar, pengadilan, …); batas adegan mengikuti perpindahan tempat; tanpa
penyebutan → lingkungan genre. Waktu/cuaca dari naskah (malam, pagi, hujan, badai → `env_variant`).
Tambah kata kunci di `context.yaml` tanpa mengubah kode. Lingkungan religi dibatasi daftar genrenya.
**Selalu periksa hasil otomatis**: bila naskah menyebut satu tempat (mis. "di ruang kerjanya") jangan biarkan
shot berikutnya melompat ke tempat lain tanpa alasan.
Lingkungan baru: fungsi `def <nama>(fmt):` di `scripts/blender/envs*.py` (+ daftarkan di `render_env.py`),
tambahkan ke `genres.yaml`/`context.yaml`/`environments.md`, render `--preview` dan LIHAT plate-nya.

---

## 11. Suara, subtitle, desain suara

| Provider (`config/providers.yaml`) | Biaya | Kualitas |
|---|---|---|
| `file` — rekaman pengguna | gratis | **paling natural (disarankan untuk publikasi)** |
| `mbrola` (default) — espeak-ng + MBROLA id1 | gratis, offline | jelas tetapi sintetis/robotik; fallback otomatis ke `espeak` |
| `espeak` | gratis, offline | lebih robotik |
| ElevenLabs via MCP → disimpan lalu dipakai sebagai `file` | **berbayar** | natural; HANYA dengan persetujuan |

Jujur kepada pengguna: TTS gratis offline belum terdengar natural. Untuk video siap publikasi sarankan
rekaman suara pengguna (gratis) atau ElevenLabs (berbayar, minta izin, `estimate_only` dulu, satu kali generate).
Kecepatan nyaman: MBROLA `speed: 140` (± 115–130 kata/menit termasuk jeda) — atur di `providers.yaml` bila perlu.

Voice-over pengguna: `voice: {provider: file, file: voice.m4a, keep_timing: true, prosody_drive: true}` — rekaman
dipakai UTUH (jeda, tempo, napas asli), dipetakan per kalimat lewat n−1 jeda terpanjang (≥ 0,22 dtk); analisis
prosodi (`voice_analysis.py`: tempo, intensitas, nada, intonasi, jeda → mood & energy_factor). Cek cepat:
`python3 $RG/scripts/voice_analysis.py suara.m4a --text naskah.txt`. Format apa pun yang dibaca ffmpeg.

Sinkronisasi: TTS/file per segmen DIUKUR → `build/timeline.json` (start/end + waktu kata) → batas shot = awal
kalimat − 0,12 dtk → mulut pembicara = envelope RMS per frame → subtitle kata-per-kata dari waktu kata yang sama
(+ `.srt`) → storyboard ditulis ulang dengan timecode terukur → QC durasi ±0,15 dtk.

Desain suara (default): `project.music: {enabled: false}` + `project.sfx: {auto: true}`. Narasi ±−15 dBFS RMS;
efek 10–14 dB di bawah narasi dan di-duck saat bicara; hujan ±−36 dBFS; room tone ±−42 dBFS. Pustaka prosedural
bebas lisensi: whoosh, swoosh, impact, boom, riser, sting, shimmer, heartbeat, phone_buzz, notif, pop, tick,
glass_crack, thunder, clock + ambience room/rain/storm. Cue otomatis (grafis, transisi, aksi, cuaca); manual:
`shot.sfx: [{type, at_word|at, gain}]`. Musik (hanya bila diminta): `project.music: {mood: dark|epic|hopeful|
mystery|tense|emotional|romantic|uplifting, bpm, volume}` — sintetis, di-duck di bawah suara.

---

## 12. Editing & pascaproduksi

`render_video.py`: urutan shot dari timeline audio, kamera, transisi, kartu judul, subtitle aman-UI (22% bawah
kosong untuk UI TikTok/Reels/Shorts), watermark, end card. 16:9 & 1:1 memakai "kolom UI" (`common.ui_unit`).
Alat tambahan `edit_video.py`: `srt`, `reformat` (9:16 → 16:9/1:1, latar blur), `concat` (serial), `trim`
(klip promosi), `thumbnail`, `normalize` (loudness tanpa encode ulang gambar).

---

## 13. Quality control

Otomatis (`quality_check.py`, tahap `qc`): codec H.264/AAC · resolusi & 30 fps · durasi sinkron ±0,15 dtk ·
suara di setiap segmen · puncak < −0,5 dBFS & loudness −20…−10 LUFS (target −14, diperbaiki otomatis) ·
tanpa frame hitam di luar transisi · tanpa bagian beku > 1,5 dtk · karakter dalam bingkai · riset terverifikasi
(faktual) · aturan religi · gerak proporsional (peringatan). Output: `build/qc_report.json`, `build/qc_contact.jpg`,
`build/production_report.md`.

**Manual — WAJIB sebelum serah terima**: buka `qc_contact.jpg` dan 3–6 frame penting
(`ffmpeg -ss T -i video.mp4 -frames:v 1 f.jpg`), LIHAT gambarnya; jawab checklist laporan (hook ditepati, logika,
fakta, konsistensi karakter, relevansi visual, gerak karakter & kamera, subtitle & sinkron, pengulangan, frame
rusak, dapat diputar). Gagal → perbaiki → `render.py` lagi → periksa ulang. Laporkan apa adanya.

Serah terima: kirim MP4 (SendUserFile) + `.srt` + thumbnail; ringkas judul, durasi, sumber riset, hasil QC,
batasan jujur (mis. "suara TTS sintetis").

---

## 14. Revisi

Terjemahkan umpan balik menjadi perubahan spesifik di `project.yaml` (shot, kamera, aksi, ekspresi, energi,
lingkungan, overlay, voice), ubah hanya yang perlu, jalankan ulang `render.py` (tahap yang benar tidak diulang),
QC ulang. Contoh: "gerakannya kurangi" → `project.motion.energy: 0.35`; "shot 5 lebih emosional" →
`shot.energy: 0.8` + ekspresi; "ganti malam" → `env_variant: {waktu: malam}`; "format YouTube" →
`project.format: horizontal`.

---

## 15. Peta modul

| Kebutuhan | Berkas (di `$RG/`) |
|---|---|
| Orkestrasi, validasi, kebijakan konten, deteksi genre | `scripts/render.py` |
| Naskah/suara → project.yaml kontekstual | `scripts/auto_project.py`, `config/context.yaml` |
| Pengenalan tokoh & adegan multi-karakter | `scripts/cast_director.py`, `config/roles.yaml` |
| Render video (voice→timeline→plate→frame→ffmpeg) | `scripts/render_video.py`, `compose.py` |
| Karakter, kostum, ekspresi, properti | `scripts/character.py`, `references/characters.yaml` |
| Animasi & pustaka gerak | `scripts/animate.py`, `motion_library.py`, `perform.py` |
| Audit gerak pascarender (berulang/tanpa alasan/identik) | `scripts/motion_review.py` |
| Lingkungan 3D | `scripts/blender/render_env.py`, `envkit.py`, `envs.py … envs8.py`, `screens.py` |
| Grafis & efek | `scripts/overlays.py`, `mograph.py`, `fx.py`, `shading.py` |
| Suara, SFX, prosodi | `scripts/audio_sync.py`, `voice_analysis.py` |
| QC & pascaproduksi | `scripts/quality_check.py`, `edit_video.py` |
| Aset bantu & lembar karakter | `scripts/generate_assets.py`, `character_sheets.py`, `action_gallery.py` |
| Audit & validasi paket | `scripts/audit_environment.py`, `scripts/validate_package.py`, `tests/` |
| Konfigurasi | `config/studio.yaml`, `render.yaml`, `providers.yaml`, `genres.yaml`, `context.yaml` |
| Skema & template | `schemas/*.json`, `templates/*.yaml|md` |

Dokumentasi pengguna (root repo): `README.md`, `documentation/instalasi.md`, `penggunaan.md`,
`dependensi.md`, `pemecahan-masalah.md`, `laporan-pengujian.md`.
