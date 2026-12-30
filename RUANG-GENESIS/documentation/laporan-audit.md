# Laporan Audit & Perbaikan — RUANG GENESIS (17-12-2026)

Lingkup: repositori GitHub `Ruang-Genesis-Skill.`, ZIP pengguna `ruang-genesis-skill-final.zip`
(SHA-256 `cb6ec42a02af8c86313c2d5262f461c0e7583fb744d728fb35b218082aa80e33`, 112 berkas; diunggah 3× dengan isi
identik), plugin claude.ai lama yang aktif di sesi, dan lingkungan Claude Code Cloud (4 CPU, 15,7 GB RAM, tanpa GPU).

## 1. Hasil audit awal

| Hal | Kondisi awal |
|---|---|
| Repo GitHub | hanya `README.md` 22 byte; ZIP tidak ada di repo/Drive (diunggah langsung ke sesi) |
| ZIP | **skill saja**, bukan paket lengkap: `INSTALL.md` & `SKILL.md` merujuk `setup.sh`, `tests/`, `documentation/`, font, plate yang tidak disertakan |
| Mesin (29 skrip Python) | sintaks valid; registri 64 lingkungan, 190 karakter, 360 aksi, 64 ekspresi; render plate Blender & renderer karakter 2.5D berfungsi |
| Lingkungan cloud | FFmpeg ada; TTS, bpy, font tidak ada |
| Plugin lama | `ruang-genesis-3d` (3D penuh, "DON GENESIS") & `genesis-3d-animation-studio` (pria realistis) aktif bersamaan → konflik instruksi |

## 2. Masalah yang ditemukan

1. Komponen hilang: `setup.sh`, `tests/` (uji kunci desain wajib menurut aturan #7–8), `documentation/`, font brand,
   data peta, `.env.example`, `CLAUDE.md`, CI, manifest dependensi.
2. Tiga skill RUANG GENESIS saling bertentangan (desain karakter, pipeline, aturan overlay/lip-sync).
3. Instruksi terpecah di 1 SKILL + 8 engine + 9 panduan genre; angka basi (147 karakter, 65 aksi, 58 ekspresi,
   64 lingkungan, "Blender 5") dan path tidak konsisten (`/opt/rg-blender` vs `.venv-blender`).
4. Rujukan ke berkas yang tidak ada (panduan instalasi & pemecahan masalah di folder documentation, gambar
   rancangan Laras, peta jalan perpustakaan universal, seluruh folder tests).
5. Kategori lingkungan wajib belum ada: **ruang rapat, galangan kapal, proyek konstruksi**.
6. Visual alkohol: `elite_lounge` memiliki rak botol bar. Tidak ada pemeriksaan senjata di luar genre sejarah.
7. Template `render.py --new` menyalakan musik latar (bertentangan dengan default tanpa musik).
8. Deteksi genre: "promosi buku" terdeteksi sebagai iklan produk; kata kunci "penjualan" belum ada.
9. `providers.yaml` memuat provider `reference_image` berstatus "belum_diimplementasikan" (fitur konsep).
10. TTS gratis (espeak-ng/MBROLA) terdengar sintetis; TTS neural gratis butuh host `huggingface.co` (diblokir).
11. Container cloud bersifat sementara → instalasi hilang tiap sesi tanpa setup script.

## 3. Perbaikan yang dilakukan

| # | Perbaikan | Berkas |
|---|---|---|
| 1 | Backup ZIP asli + checksum | `backup/` |
| 2 | Skill dipasang di lokasi yang diwajibkan `common.py` | `.claude/skills/ruang-genesis/` |
| 3 | **Master skill tunggal** — SKILL + 8 engine + 9 panduan genre dilebur, angka & path dikoreksi, konflik dihapus; `SKILL.md` = salinan identik (divalidasi) | `RUANG-GENESIS-MASTER-SKILL.md`, `SKILL.md`; `engines/`, `genres/`, `INSTALL.md` lama dihapus |
| 4 | `setup.sh` idempoten dari manifest | `setup.sh`, `apt-packages.txt`, `requirements*.txt` |
| 5 | bpy 4.5.4 LTS (versi target ZIP) di `.venv-blender`; espeak-ng + MBROLA id1; font Cinzel/Oswald (OFL, statis dari variabel) + lisensi | `assets/fonts/` |
| 6 | 3 lingkungan baru + pemilihan otomatis (kata kunci naskah, genre, katalog) | `scripts/blender/envs8.py`, `render_env.py`, `config/context.yaml`, `config/genres.yaml`, `references/environments.md` |
| 7 | Kebijakan konten di validator: senjata/aksi tempur hanya genre `weapons_allowed`; alkohol ditolak | `scripts/render.py`, `config/genres.yaml` |
| 8 | `elite_lounge`: rak botol → rak buku bersampul kulit; helper botol dihapus | `scripts/blender/envs4.py` |
| 9 | Template proyek: `music: {enabled: false}` | `templates/project.yaml` |
| 10 | Kata kunci genre buku & penjualan | `config/genres.yaml` |
| 11 | Provider konsep `reference_image` dihapus (overlay `image` yang berfungsi tetap ada) | `config/providers.yaml` |
| 12 | Rujukan basi diperbaiki (path Blender, dokumen hilang, rujukan engine/genre → bagian master) | `references/*.md`, `render.py`, `audit_environment.py`, `envkit.py`, `templates/project.yaml` |
| 13 | Alat validasi paket (struktur, Markdown, YAML, JSON, Python, referensi, registri, rahasia, placeholder) | `scripts/validate_package.py` |
| 14 | Pembuat paket + uji ekstrak | `scripts/build_package.py` |
| 15 | Uji otomatis: pipeline, karakter, gerak, kunci desain (+ referensi), lingkungan (berat) | `tests/` |
| 16 | CI GitHub Actions | `.github/workflows/validate.yml` |
| 17 | Dokumentasi: README, CLAUDE.md, instalasi, penggunaan (HP/perangkat baru), dependensi, pemecahan masalah, `.env.example` | root & `documentation/` |
| 18 | Environment cloud "Ruang-Genesis-Skill": setup script menjalankan `setup.sh` | pengaturan Claude Code (bukan berkas repo) |

Kode karakter (`character.py`, `animate.py`, `motion_library.py`, `perform.py`, `characters.yaml`) **tidak diubah**
— identik byte-per-byte dengan ZIP asli; referensi kunci desain dibuat dari desain asli tersebut.

## 4. Yang tidak bisa diperbaiki dari dalam repo

- Plugin lama di claude.ai hanya bisa dinonaktifkan pemilik akun (pengaturan plugin). `CLAUDE.md` menginstruksikan
  Claude memakai skill proyek.
- Suara natural gratis: BLOCKED oleh jaringan (model neural di `huggingface.co`). Alternatif yang berfungsi:
  rekaman suara pengguna (gratis) atau ElevenLabs (berbayar, dengan izin).

## 5. Pembaruan: Pengenalan Tokoh Otomatis (Character Recognition)

**Masalah:** `auto_project.py` selalu membuat shot berisi narator Sang Don saja (baris pembuat `cast`); satu-satunya
pemeran tambahan otomatis hanya Laras. Tidak ada pemetaan kata/makna naskah → tokoh, sehingga "para direksi",
"pekerja", "dokter", nama tokoh, atau "saya" dalam narasi orang pertama tidak pernah tampil.

**Perbaikan (implementasi, bukan hanya instruksi):**
- `scripts/cast_director.py` (baru): pra-baca naskah (nama + peran lewat aposisi, tokoh "aku", dialog, sudut pandang)
  dan pengenalan berlapis per kalimat: peran terkurasi, indeks Character Bible otomatis, peradaban (`civ`),
  morfologi kata pelaku, nama + gelar, makna tersirat, orang pertama, pembicara dialog, rujukan kata ganti & klitik
  -nya, orang yang wajar di lokasi; penyaring negasi/kiasan/ketiadaan/tempat/nama nabi.
- Komposisi adegan: narator / ilustrasi / campuran / simbolis; interaksi 2 tokoh (pasif membalik pelaku), kelompok,
  kerumunan; kegiatan & ekspresi dari kata kerja/emosi untuk subjek; konsistensi peran/nama → karakter;
  framing yang benar-benar muat di 9:16 (dibuktikan render).
- `config/roles.yaml` (baru): seluruh pengetahuan pemetaan sebagai data yang dapat diperluas.
- `auto_project.py`: memanggil sutradara pemeran; `--cast narrator` mempertahankan perilaku lama; kontinuitas
  lingkungan bila cerita berlanjut tanpa tempat baru; ringkasan mencetak mode & pemeran tiap shot.
- `references/characters.yaml`: 6 karakter peran baru (turunan karakter yang ada).
- `validate_package.py`: integritas `roles.yaml`. `tests/test_cast.py`: 31 uji lintas jenis narasi.
- Renderer, rig, animasi, dan fitur lain tidak diubah.

## 6. Pembaruan 2: Relevansi konteks (17-12-2026)

Uji adversarial menemukan karakter yang muncul hanya karena kata kunci (9/20). Diperbaiki di `cast_director.py` +
`roles.yaml`: pewatas kata benda abstrak & nominalisasi, kiasan kopula, idiom & institusi, cues hanya berupa aksi,
kata klitik bukan pelaku, kata pe- tanpa ranah butuh penentu, ajakan → narator, peradaban aktif & pengikatan kata kepala
lintas kalimat, kata ganti objek, larangan aksi modern untuk tokoh sejarah, ukuran & variasi kelompok sebagai data
(`group_size`, `varied`), pejalan menjauh/serempak, pasukan bergerak sebagai formasi di tempat. `auto_project.py`:
tempat berkata depan mengalahkan tempat topik, tahun tidak lagi menjadi overlay statistik. Engine animasi/renderer tidak
diubah.


## 7. Final Production Readiness Audit (17-12-2026)

**Cakupan:** seluruh kode, konfigurasi, engine, dependensi, struktur skill; konsistensi tokoh; relevansi visual;
kualitas render (komposisi, gerak, kamera, transisi, pencahayaan, subtitle); instalasi di lingkungan bersih;
layanan berbayar; konsistensi laporan; kelengkapan paket. Metode: uji otomatis, baterai naskah lintas genre, uji
adversarial, simulasi pose identik renderer (`motion_review.py`), render draft, dan pemeriksaan frame per shot.

**Audit gerak (aturan 1–10).** Pengukuran awal pada proyek bukti menemukan: anggukan serempak tanpa alasan,
formasi identik (r = 1,0), aksi tidak sinkron dengan kata kerjanya, pose diulang antar-shot, tangan menunjuk menutupi
wajah lawan bicara, pembicara dialog kaku, dan hormat militer tanpa alasan. Semua diperbaiki di sutradara pemeran
(`cast_director.py` + `roles.yaml`) dengan satu tambahan kecil di renderer (`at_word` → `t_offset`, alasan teknis:
aturan 4 sinkron ucapan tidak dapat dipenuhi tanpa itu). Rig, pustaka gerak, dan gaya Stickman 2.5D tidak diubah.
Hasil: `motion_review.py` **TEMUAN 0** pada 11 proyek; bukti frame (CEO: tangan turun sebelum "memarahi", menunjuk
sesudahnya).

**Audit naratif.** Abstrak, metafora, idiom, dialog, sejarah, politik, finansial, iklan, psikologi, storytelling
diuji; cacat yang ditemukan (nama palsu dari kata benda abstrak, dua investor menjadi satu, makna "pasar", lompatan
tempat, naskah abstrak tanpa visual) diperbaiki — rincian & uji regresi di `laporan-pengujian.md` (HASIL AKHIR).
Perbandingan abstrak memakai overlay `versus` yang sudah ada di engine (tanpa fitur grafis baru).

**Instalasi bersih.** Sesi Claude Code Cloud baru dari commit kode final `1504793`: SIAP PRODUKSI, validasi LULUS,
824 uji lulus, draft dari nol 126 dtk `PRODUKSI: SELESAI`, `motion_review` TEMUAN 0, skill dikenali.

**Layanan berbayar & rahasia.** Tidak ada panggilan API berbayar; tidak ada kunci/token di repo; User-Agent generik.

**Kebersihan repo.** `projects/*/project.yaml.bak` (salinan otomatis `--force`) dikeluarkan dari git dan diabaikan.

**Keterbatasan yang tersisa (bukan kritis):** TTS MBROLA terdengar sintetis (gunakan rekaman sendiri/ElevenLabs
dengan izin); shot wide 9:16 membuat tokoh kecil (terbaca, sesuai `WIDE_MIN_FRAC`); pengenalan tokoh berbasis aturan
+ data — hasil otomatis tetap ditinjau Claude sebelum render final.
