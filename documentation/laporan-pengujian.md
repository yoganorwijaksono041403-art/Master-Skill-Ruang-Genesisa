# Laporan Pengujian — RUANG GENESIS

## KONDISI TERKINI, versi 3.1.0 (31-12-2026)

Bagian ini yang berlaku. Bagian sesudahnya adalah riwayat putaran sebelumnya.

| Area | Status | Bukti |
|---|---|---|
| Seluruh uji otomatis | PASS | **1.106 lulus** (putaran gerakan bertujuan): 392 gerak, 426 karakter, 288 lainnya. Empat uji berat Blender/HDRI dilewati di putaran ini; terakhir lulus sebelum revisi gerak |
| Validasi paket dan audit lingkungan | PASS | `VALIDASI PAKET: LULUS`, `AUDIT: SIAP PRODUKSI` |
| Film utuh `projects/selamat-tinggal-2026` | PASS dengan 1 catatan | 2:45, 1080×1920, 4.961 frame, 20 adegan, 66 shot; −14,1 LUFS, −2,0 dBTP; QC 16/17 |
| Lonjakan kamera 2–3 frame di tiga adegan | diperbaiki | latar meloncat saat tokoh berjalan masuk bingkai; penjaga bingkai kini menguat perlahan, ada tes penjaganya |
| Catatan QC: shot 8,7 dtk | disengaja | puncak kembang api lebih panjang dari batas 7 dtk |
| Suara | diukur, tidak didengar | kekerasan, puncak, jeda, dan keselarasan kata diperiksa dengan alat |
| Layanan berbayar | dengan izin | narasi direkam dengan suara ElevenLabs pilihan pemilik |
| Set dunia 3D (laut, udara, pabrik, arsitektur, produk, sains, api, kain, runtuh) | GAMBAR | dilihat sebagai frame; belum menjadi video final |
| Windows, macOS | NOT TESTED | hanya diuji di Ubuntu |

Perbaikan yang lahir dari pemeriksaan film ini: kaki dan bayangan tubuh miring tidak lagi terpotong tanah; benda tidak lagi bertuliskan merek;
suara latar sintetis yang terdengar sebagai desis dibuang (`bunyi_latar: bersih`) dan kini diperiksa QC; ambang uji gerak dibedakan untuk berlari; isolasi antarberkas uji diperbaiki.

## RIWAYAT

Lingkungan uji: Claude Code Cloud, Ubuntu 24.04, 4 CPU, 15,7 GB RAM, **tanpa GPU**; Python 3.13 + venv 3.11
(bpy 4.5.4 LTS); FFmpeg 6.1.1; espeak-ng 1.51 + MBROLA id1.
Status: **PASS** (diuji, berhasil) · **FAIL** (diuji, gagal) · **BLOCKED** (tidak dapat diuji karena hambatan
eksternal) · **NOT TESTED** (belum diuji).

## HASIL AKHIR — Final Production Readiness Audit (17-12-2026)

Angka di bagian ini adalah angka **terkini** dan berlaku untuk paket final. Bagian "Pembaruan" dan "Ringkasan" di
bawahnya adalah catatan **historis** dari putaran sebelumnya (716 → 753 → 789 uji pada saat itu).

| Area | Status | Bukti |
|---|---|---|
| Uji cepat `python3 -m pytest -q tests` | PASS | **824 lulus, 4 dilewati** (4 = uji berat Blender, dijalankan terpisah di bawah); total 828 uji |
| Uji berat `RG_SLOW=1 pytest tests/test_environments.py` | PASS | 4/4 lulus (138 dtk) |
| Validasi paket `validate_package.py` | PASS | LULUS; master = `SKILL.md`; `motion_review.py` & `test_motion_direction.py` kini berkas wajib |
| Instalasi di sesi Claude Code Cloud **bersih** (kontainer baru, commit kode final `1504793`) | PASS | 6/6: `setup.sh` → `AUDIT: SIAP PRODUKSI` · validasi LULUS · pytest **824 lulus, 4 dilewati** · naskah finansial baru → `auto_project` → draft dari nol **126 dtk**, QC 11/12, `PRODUKSI: SELESAI` · `motion_review` TEMUAN 0 · skill `ruang-genesis` dikenali |
| Audit gerak pascarender `motion_review.py` (11 proyek bukti) | PASS | **TEMUAN 0** (berulang · gerak tanpa alasan · identik); siklus alami (berjalan, memasak, bertepuk) dikecualikan |
| Uji adversarial kata kunci (20 kalimat jebakan) | PASS | 19/20 sesuai; 1 sisanya ekspektasi uji yang keliru |
| Baterai lintas genre (14 naskah) | PASS | dibandingkan sebelum/sesudah tiap perbaikan; perubahan hanya yang disengaja |
| Layanan berbayar | PASS | tidak ada panggilan API berbayar di kode; ElevenLabs hanya disebut sebagai opsi berbayar yang butuh izin; sumber jaringan: Google Fonts, world.geo.json (GitHub), Poly Haven (CC0) |
| Rahasia di paket | PASS | pemindai `validate_package.py`; `.env` dikecualikan dari ZIP |

### Cakupan jenis narasi (draft dirender & setiap shot dilihat)

| Jenis | Proyek | Hasil yang diverifikasi di frame |
|---|---|---|
| Korporat / drama | `uji-korporat` | direksi (wide) · CEO memarahi karyawan dengan jarak lebar (tangan tidak menutupi wajah) · karyawan menunduk · rekan menghibur, yang dihibur menghela napas (tidak mengulang pose) · narator penutup |
| Dialog | `uji-nelayan` | Budi berbicara (`talk_to`) ke anaknya · anak menggeleng · berpelukan di dermaga saat hujan |
| Orang pertama | `uji-perawat` | "saya" = perawat · menangis sendiri · dokter menepuk bahu |
| Sejarah / perang | `uji-perang` | formasi Mongol berbaris di tempat (tidak identik) · ksatria Eropa · komandan memberi perintah |
| Iklan | `uji-iklan` | narator + Dewi · berjalan menjauh dari anak · memasak · anak bertepuk |
| Politik | `uji-politik` | politisi di pasar · calon menyalami pedagang · kerumunan |
| Psikologi | `uji-psiko` | Rina meminta maaf → dibentak (pose berganti) → menunduk menahan air mata · psikolog · narator; tempat cerita tetap di kantor |
| Finansial / storytelling | `uji-keuangan` | investor muda panik · trader tegang (fase berbeda) · investor **senior = tokoh lain** · "Pasar…" tetap ruang perdagangan |
| Abstrak / motivasi / metafora | `uji-abstrak` | narator saja (tanpa tokoh palsu "Waktu") · "disiplin lebih kuat daripada motivasi" → grafis timbangan |

Semua draft: QC 11/12 (resolusi 1080×1920 sengaja diabaikan untuk draft 540×960). Final 1080×1920 QC 12/12 telah
dibuktikan pada `uji-e2e` dan `uji-lingkungan` (lihat Ringkasan historis).

### Cacat yang ditemukan pada audit final & diperbaiki (dengan uji regresi)

| Cacat | Perbaikan | Uji regresi |
|---|---|---|
| Aksi mulai sebelum kata kerjanya diucapkan | `cast[].at_word` (renderer menunda awal aksi) | `test_verb_action_starts_when_verb_is_spoken` (simulasi pose) |
| Anggota kelompok mengangguk serempak tanpa alasan | responden non-sosial `diam`, fase bertingkat | `test_non_social_group_stays_still_not_nodding`, `test_repeated_members_are_staggered_not_in_unison` |
| 8 prajurit formasi bergerak identik (r = 1,0) | `sync: false` + `jitter` | `test_marching_formation_not_identical` |
| Tangan CEO yang menunjuk menutupi wajah karyawan | interaksi tanpa sentuhan → jarak lebar | `test_non_contact_interaction_keeps_distance` |
| Pose sama diulang di shot berurutan (juga tokoh bernama) | bahasa tubuh lanjutan | `test_continued_emotion_varies_pose_instead_of_repeating`, `test_named_character_pose_varies_across_consecutive_shots` |
| Emosi tanpa bahasa tubuh | `emotion_posture` | `test_emotion_has_its_own_body_language` (5) |
| Pembicara dialog berdiri kaku | pembicara → `talk`/`talk_to` | `test_dialog_speaker_talks_even_with_emotion_word` |
| Prajurit memberi hormat saat "tidak menyangka serangan" | frasa terkejut → tersentak | `test_surprise_phrase_gives_reaction_not_default_salute` |
| "Waktu adalah…" menjadi tokoh bernama | kapital awal kalimat butuh bukti nama | `test_capitalized_abstract_noun_is_not_a_name` (3), `test_known_name_at_sentence_start_is_still_a_character` |
| "investor senior" = karakter yang sama dengan "investor muda" | pembeda individu | `test_contrasting_modifier_makes_a_new_individual` |
| "Pasar…" di kisah saham → pasar tradisional | makna kata dari domain naskah | `test_ambiguous_market_word_follows_script_domain` |
| Kisah psikologi melompat ke lab di tengah cerita | kontinuitas tempat | `test_story_continuation_keeps_location` |
| Naskah abstrak hanya narator tanpa visual penjelas | perbandingan → grafis timbangan yang sudah ada | `test_abstract_comparison_becomes_versus_graphic` (4) |

### Belum/tidak diuji (jujur)

- Suara neural gratis: **BLOCKED** (model di `huggingface.co`, host tidak diizinkan). ElevenLabs: **NOT TESTED** (berbayar).
- Format 16:9 / 1:1 dan instalasi Windows/macOS: **NOT TESTED**.
- Render final 1080×1920 untuk 9 proyek bukti putaran ini: **NOT TESTED** (draft saja; ±17–33 mnt per video di CPU).

## (Historis) Pembaruan 2: Pemahaman Konteks (relevansi tokoh)

| Area | Status | Bukti |
|---|---|---|
| Uji adversarial kata kunci (20 kalimat jebakan) | PASS | sebelum perbaikan **9/20 salah** (karakter muncul hanya karena kata kunci); sesudah: 19/20 sesuai, 1 sisanya ekspektasi uji yang keliru ("Setiap pemimpin pasti pernah gagal" memang divisualkan: narator menjelaskan + pemimpin menunduk kecewa) |
| Bukan tokoh (`test_keyword_alone_does_not_create_character`, 13 kasus) | PASS | kiasan kopula, pewatas kata benda abstrak, idiom, institusi, kata benda peristiwa |
| Tetap tokoh (`test_real_participants_still_recognized`, 7 kasus) | PASS | anak perusahaan → investor tetap, kepala sekolah → guru, kepala negara → presiden, orang tua → ayah + ibu, "kedatangan presiden" |
| Konteks lintas kalimat (cerita perang 5 kalimat) | PASS | pasukan mewarisi peradaban aktif (Mongol), "ksatria" terikat pada ksatria Eropa yang disebut sebelumnya, "mengejar mereka" → pasukan Mongol, frasa katalog utuh "pemanah berkuda Mongol" |
| Tanpa anakronisme | PASS | tokoh sejarah tidak melihat jam/laptop/ponsel |
| Ajakan & kata benda peristiwa | PASS | "Coba sekarang…" → narator; "Setelah pemilu…" → tanpa tokoh; "Pernahkah…" → tanpa tokoh |
| Tempat berkata depan | PASS | "turun ke pasar tradisional" → pasar (bukan parlemen dari kata "pemilu") |
| Tahun bukan statistik | PASS | "Tahun 1241", "Pada 1998", "abad 13" tidak lagi menjadi kartu angka; "70 persen", "1500 pekerja", "selama 20 tahun" tetap stat |
| Draft visual: perang (`uji-perang`) | PASS | formasi pasukan Mongol berbaris di tempat (wide, tetap di bingkai) · ksatria Eropa berzirah · komandan Mongol memberi perintah ke pemanah · ksatria mengejar pasukan Mongol · narator penutup; QC 11/12 |
| Draft visual: iklan produk (`uji-iklan`) | PASS | narator + Dewi · Dewi berjalan menjauh dari anaknya (tidak bertumpuk) · Dewi memasak · anak bertepuk tangan · ajakan oleh narator; QC 11/12 |
| Draft visual: politik (`uji-politik`) | PASS | politisi di pasar · calon legislatif menyalami pedagang · pedagang tersenyum · narator + pedagang · rakyat (kerumunan); QC 11/12 |
| Cacat yang hanya terlihat di render & diperbaiki | PASS | tahun "1241,0 FAKTA" · pejalan menabrak/menutupi tokoh lain · dua prajurit berbaris bertumpuk · formasi berbaris keluar bingkai |
| Regresi proyek bukti sebelumnya | PASS | korporat, nelayan, perawat dibuat ulang dengan kode terbaru → pemeran & lingkungan identik |
| Uji cepat keseluruhan | PASS | 789 lulus; uji berat Blender 4/4; validasi paket LULUS |

## (Historis) Pembaruan: Pengenalan Tokoh & Adegan Multi-Karakter Universal

| Area | Status | Bukti |
|---|---|---|
| Pengenalan tokoh lintas 17 jenis narasi (`tests/test_cast.py`) | PASS | sejarah, perang, bisnis, korporat, konstruksi, ekonomi, politik, berita, psikologi, motivasi, agama, pendidikan, storytelling dialog, iklan produk, orang pertama, horor/misteri, naskah dialog ber-format `NAMA:` |
| Aturan & batas (`tests/test_cast.py`) | PASS | narator tidak selalu tampil · narator tetap untuk analisis · kalimat tanpa tokoh = perilaku lama · nabi/rasul tanpa figur · negasi/kiasan bukan tokoh · tempat & frasa umum bukan tokoh · profesi di luar daftar via morfologi ("penari") · indeks Character Bible ("pemadam kebakaran", "astronot") · nama konsisten & berbeda · peran konsisten lintas adegan · tanpa aksi senjata di luar sejarah · `--cast narrator` = perilaku lama |
| Integritas `roles.yaml` (`validate_package.py`) | PASS | 65 peran, 196 karakter; semua karakter/aksi/ekspresi/lingkungan/civ yang dirujuk ada |
| Karakter baru (CEO, direktur, karyawati, mandor, kontraktor, mahasiswa) | PASS | dirender & dilihat; turunan karakter yang ada (`extends`), gaya Stickman 2.5D sama |
| Draft visual: drama korporat (`projects/uji-korporat`) | PASS | 3 direksi berdiskusi (wide) · CEO memarahi karyawan · karyawan menunduk takut · karyawati menghibur rekan · penutup narator + direktur; QC 11/12 (resolusi diabaikan untuk draft) |
| Draft visual: nelayan + dialog (`projects/uji-nelayan`) | PASS | Budi memancing · Budi berbicara (mulut bergerak) kepada anaknya · anak menggeleng · berpelukan di dermaga saat badai; lingkungan tetap di pantai antar-adegan |
| Draft visual: orang pertama (`projects/uji-perawat`) | PASS | tokoh "saya" = perawat (bukan Sang Don) · menangis sendiri (pasien yang hilang tidak ditampilkan) · dokter menepuk bahu |
| Bug ditemukan saat uji visual & diperbaiki | PASS | 3 orang bertumpuk di medium 9:16 → wide; narator + tokoh berhimpit (penjaga bingkai menggeser ±100 px) → wide ±0,35 |
| Uji cepat keseluruhan | PASS | 753 lulus (4 uji berat dilewati di mode cepat) |

Keterbatasan jujur: pengenalan berbasis aturan + data (tanpa model bahasa berbayar). Nama tanpa gelar di awal
kalimat dikenali bila diikuti kata kerja/koma/"dan Nama"; jenis kelamin nama tanpa gelar ditebak dari daftar nama
perempuan umum (default laki-laki). Hasil otomatis tetap titik awal yang ditinjau Claude (SKILL §3 langkah 5).

## (Historis) Ringkasan putaran pertama

| Area | Status | Bukti |
|---|---|---|
| Audit lingkungan (`audit_environment.py`) | PASS | `AUDIT: SIAP PRODUKSI` (semua komponen wajib & opsional OK) |
| `setup.sh` (idempoten) | PASS | dijalankan 3× (pemasangan awal + ulang dari folder induk + versi berbasis manifest) → SIAP PRODUKSI |
| Validasi paket (`validate_package.py`) | PASS | struktur, Markdown, tautan & path lokal, YAML, JSON, sintaks Python, master = SKILL.md, registri, rahasia, placeholder |
| Uji cepat (`pytest -q tests`) | PASS | lihat tabel di bawah; 4 uji berat dilewati di mode cepat |
| Uji berat lingkungan (`RG_SLOW=1`) | PASS | 4/4: meeting_room, shipyard, construction_site, elite_lounge dirender & diperiksa kecerahan/kontras/meta (151 dtk) |
| Kunci desain karakter | PASS | 8 karakter × 3 sudut identik referensi; uji negatif: perubahan aksen terdeteksi (selisih 14,9 > ambang 3,0) |
| Skill dikenali Claude Code | PASS | setelah SKILL.md diganti, daftar skill sesi langsung memuat `ruang-genesis` dengan deskripsi baru |
| Produksi end-to-end #1 (`projects/uji-e2e`, don_study) | PASS | draft 1:45 mnt; **final 1080×1920 QC 12/12** (21,3 dtk, −14,0 LUFS), dilihat frame & contact sheet. Dirender sebelum perubahan validator/lingkungan |
| Produksi end-to-end #2 (`projects/uji-lingkungan`, lingkungan baru) | PASS | dengan kode final: draft 3:13 mnt (QC 11/12, resolusi diabaikan untuk draft); **final 1080×1920 QC 12/12** (26,4 dtk, −14,2 LUFS, penjaga bingkai mengoreksi s3), frame dilihat |
| Gerbang riset genre faktual | PASS | proyek `business` tanpa sumber → `TIDAK VALID` (render ditolak) |
| Kebijakan konten senjata/alkohol | PASS | pistol+shoot di `power` ditolak; di `warfare_history` diizinkan; overlay "whiskey" ditolak |
| Larangan visual nabi/rasul | PASS | tidak ada karakter bernama nabi/rasul (uji); validator menolak |
| Tanpa musik latar (default) | PASS | auto_project & template `render.py --new` → `music: {enabled: false}` |
| Deteksi genre (19 genre wajib) | PASS | 18 frasa uji + 1 frasa ambigu (strategi/negosiasi → strategy atau influence) |
| Pemilihan lingkungan dari naskah | PASS | "ruang rapat" → meeting_room, "galangan kapal" → shipyard, "proyek konstruksi" → construction_site |
| Paket ZIP (CRC, ekstrak, validasi salinan) | PASS | `build_package.py`: 142 berkas ±18,6 MB, CRC OK, tanpa `.env`/`.git`/venv, kedua nama ZIP identik; diekstrak ke folder baru → validasi LULUS, audit SIAP PRODUKSI, **716 uji lulus di salinan hasil ekstrak** |
| CI GitHub Actions (`validate.yml`) | PASS | run pertama di GitHub (branch `claude/relaxed-bohr-fq217y`, Python 3.12, tanpa Blender): `success` — validasi paket + uji cepat |
| Suara natural gratis (TTS neural offline) | BLOCKED | model (Piper/MMS) di `huggingface.co` — host tidak diizinkan jaringan |
| ElevenLabs (suara/transkripsi berbayar) | NOT TESTED | sengaja: berbayar, butuh persetujuan pemilik |
| Voice-over rekaman pengguna (`provider: file`) | NOT TESTED | tidak ada rekaman + naskah yang cocok di sesi ini |
| Format 16:9 / 1:1 | NOT TESTED | kode ada (kamera per format); belum dirender di sesi ini |
| Instalasi di luar Ubuntu/apt, Windows, macOS | NOT TESTED | panduan alternatif di `instalasi.md` |
| Lingkungan lama lainnya (60 dari 64) dalam render penuh | NOT TESTED | registri & builder valid; hanya don_study & elite_lounge yang dirender di sesi ini |

## Uji cepat (pytest) — jumlah per berkas (terkini)

| Berkas | Jumlah | Isi |
|---|---|---|
| `test_motion.py` | 360 | setiap aksi menghasilkan pose valid dan benar-benar bergerak |
| `test_cast.py` | 77 | pengenalan tokoh lintas jenis narasi, konteks, tempat, tahun, perbandingan |
| `test_motion_direction.py` | 25 | penyutradaraan gerak: alasan, sinkron ucapan, variasi, jarak, simulasi pose |
| `test_characters.py` | 312 (karakter + properti + 2) | setiap karakter dirender; tidak ada karakter nabi/rasul; identitas kepala hitam + mata putih Sang Don; setiap properti digambar |
| `test_design_lock.py` | 8 | kunci desain Sang Don & Laras + varian |
| `test_pipeline.py` | 42 | registri, lingkungan wajib, deteksi genre, validator, kebijakan konten, template, auto_project, CLI, validator paket, master = SKILL.md |
| `test_environments.py` | 4 (berat) | render Blender lingkungan baru + elite_lounge |

## Kinerja terukur (CPU, tanpa GPU)

| Pekerjaan | Waktu |
|---|---|
| Pratinjau plate 1 lingkungan | 23–62 dtk |
| Draft video 21–26 dtk | 1:45–3:13 mnt (termasuk plate pratinjau baru) |
| Final 1080×1920 21 dtk, 1 lingkungan (plate baru) | ±17 mnt (±9 mnt plate final, 7 mnt frame) |
| Final 1080×1920 26 dtk, 3 lingkungan + 1 varian (plate baru) | ±33 mnt (±16 mnt plate final, 8,4 mnt frame) |
| Final ulang bila plate sudah ada di cache | ≈ waktu frame saja (±0,6 dtk/frame) |

## Temuan kualitas (jujur)

- TTS default (MBROLA) jelas tetapi terdengar sintetis → untuk publikasi gunakan rekaman suara sendiri atau
  ElevenLabs (dengan izin).
- (Teratasi) `auto_project` kini memunculkan tokoh dari naskah lewat `cast_director.py`; hasilnya tetap ditinjau
  Claude di langkah penyutradaraan (master §3 langkah 5).
- `construction_site` (siang): gedung latar memakai helper kota yang jendelanya menyala (kesan malam).
  `meeting_room` dengan varian `pagi` tetap menampilkan kota bercahaya malam di jendela. Kosmetik; dapat
  diperbaiki dengan parameter waktu pada `city_blocks`.
- Orbit kamera = orbit semu 2.5D; karakter 2.5D (bukan rig 3D) — sesuai desain sistem.
