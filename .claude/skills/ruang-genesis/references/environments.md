# RUANG GENESIS — Library Lingkungan 3D (Blender/Cycles)

Lingkungan dirender **realistis** di Blender (modul `bpy` 4.5.4 LTS; Cycles CPU, AgX, OpenImageDenoise); karakter tetap **animasi 2.5D**
dan di-composite di atasnya dengan perspektif yang benar. Tujuannya: dunia terasa nyata, karakter tetap
terbaca jelas sebagai karakter animasi RUANG GENESIS — bukan tempelan, bukan asal-asalan.

## Cara pakai

```bash
# dari root repo: BPY=.venv-blender/bin/python  RG=.claude/skills/ruang-genesis
# daftar lingkungan
$BPY $RG/scripts/blender/render_env.py --env list
# pratinjau cepat (1/3 resolusi, 24 sampel, ±10–40 dtk)
$BPY $RG/scripts/blender/render_env.py --env media_room --preview
# kualitas final, shot lebar & shot medium (karakter ±60% tinggi bingkai, latar blur DOF)
$BPY $RG/scripts/blender/render_env.py --env media_room --shot wide --samples 64
$BPY $RG/scripts/blender/render_env.py --env media_room --shot medium --samples 64
```

Output: `assets/environments/<env>/<fmt>[_medium][_preview]/`
- `plate.png` — latar penuh (overscan 12% untuk pan/zoom/parallax kamera 2.5D)
- `front.png` — lapisan depan transparan (tanaman, batu, kamera studio…) yang ditaruh DI ATAS karakter
- `meta.json` — posisi panggung: `foot_px` (titik kaki di piksel) & `height_px` (tinggi tubuh 1,8 m dalam piksel)

Compositing karakter: `scripts/compose.py` → `compose_still(env, [(char_id, pose, stage)], shot=...)`.
Karakter digambar langsung pada skala target (garis tetap tajam), lalu diberi bayangan kontak, grade warna
cahaya lingkungan, dan light wrap; lapisan `front.png` ditumpuk terakhir.

## Daftar lingkungan & genre

| Lingkungan | Isi | Genre utama |
|---|---|---|
| strategy_room | markas elite, meja peta dunia, kota malam, karpet panggung | strategi, kekuasaan, perang |
| elite_library | rak buku setinggi dinding, jendela lengkung, meja baca | edukasi, filsafat, buku, biografi |
| city_rooftop | atap gedung blue hour, dek lounge, kota di bawah | motivasi, ambisi |
| mountain_peak | puncak berbatu, punggung gunung berlapis (gaya matte painting) | motivasi |
| trading_room | video wall grafik 3×5, meja trader | finansial, ekonomi |
| media_room | studio berita, dinding LED, meja anchor | media, pengaruh, manipulasi |
| ceo_office | kantor eksekutif golden hour, jendela ke kota | bisnis, penjualan |
| product_studio | cyclorama gelap, podium berlampu emas (`product` stage) | iklan produk/buku |
| street_night_rain | jalan ruko malam, aspal basah, papan neon berbahasa Indonesia | storytelling, kisah nyata, misteri |
| parliament | tribun kursi merah, podium, lambang emas **generik** | politik, kekuasaan |
| ancient_ruins | pilar marmer (sebagian patah), balok berserakan | sejarah dunia, peradaban, filsafat |
| desert_pyramids | gurun senja, piramida | sejarah kuno |
| sacred_courtyard | arkade lengkung runcing, lentera, kubah & bulan sabit | sejarah Islam (**simbolis**) |
| village_ricefield | sawah terasering berair, saung bambu, gunung | kisah masyarakat, desa |
| battlefield_ruins | kota runtuh, puing, api & asap | sejarah perang |
| psych_lab | hologram otak emas, panel data, lantai cermin | psikologi, perilaku |
| space_planet | permukaan bulan, planet bercincin | sains, teknologi, semesta |
| misty_forest | hutan konifer berkabut, jalan setapak | misteri, alam, dokumenter |
| lecture_hall | ruang kelas, papan tulis kapur, meja-kursi | edukasi |
| hospital_ward | bangsal RS malam, ranjang bertirai, monitor ECG | kesehatan, kisah nyata |
| pengadilan_negeri | ruang sidang pengadilan negeri: panel kayu, meja hakim berukir beralas hijau, bendera, pagar kayu | hukum Indonesia, dokumenter |
| kampung_batam | kampung papan beratap seng, tanah merah, jemuran, gedung kota di kejauhan | kemiskinan, realitas sosial |
| kampung_digusur | kampung dibongkar: puing, ekskavator, perabot di luar rumah | penggusuran, konflik lahan |
| kota_batam | kota pesisir dengan jembatan kabel, gedung, laut (stilasi) | pembangunan, ekonomi, kota |
| courtroom_us | ruang sidang federal Amerika 1930-an (papan "UNITED STATES COURT") | sejarah Amerika, hukum |
| courtroom | meja hakim tinggi, meja jaksa & pembela, pagar kayu | hukum, kriminal |
| office_open | kantor terbuka, deret meja & monitor, jendela kota | korporasi, pegawai |
| warung_kopi | warung kopi malam, terpal, bohlam, kursi plastik | masyarakat, obrolan |
| pasar_tradisional | lorong lapak beratap seng, hasil bumi | ekonomi rakyat |
| home_living | ruang keluarga, sofa, TV, foto keluarga | keluarga |
| candi_nusantara | candi andesit bertingkat & stupa (generik), gunung api | sejarah Nusantara |
| pendopo_jawa | pendopo joglo, soko guru, gamelan | kerajaan & budaya Jawa |
| colosseum | amfiteater Romawi senja | sejarah Romawi |
| throne_hall | aula singgasana, karpet merah, panji | kerajaan, kekuasaan, fantasi |
| harbour_old | dermaga kayu, kapal layar abad 17 | maritim, penjelajahan, kolonial |
| server_room | lorong rak server LED, layar kode | teknologi, kejahatan siber |
| prison_cell | sel penjara, jeruji = lapisan depan parallax | kriminal, konsekuensi |
| podcast_studio | panel akustik, 2 kursi, mikrofon, neon RG | konten kreator, wawancara |
| factory_floor | rangka baja, crane, mesin, berkas cahaya debu | industri, buruh |
| meeting_room | meja rapat kayu gelap bertepi emas, kursi kulit, layar grafik, jendela kota malam | rapat, direksi, negosiasi, korporat |
| shipyard | lambung kapal baja di dok, crane gantri, kontainer, dermaga beton, senja | galangan kapal, maritim modern, industri |
| construction_site | rangka gedung beton, perancah, tower crane, pagar pengaman, kota | konstruksi, infrastruktur, kontraktor |
| beach_sunset | pantai tropis senja, ombak, karang | refleksi, motivasi, alam |
| don_study | ruang kerja kayu Sang Don: meja kulit, catur, tirai merah, jendela kota malam | elite/mafia, kekuasaan, strategi |
| elite_lounge | lounge marmer, sofa kulit, bar berlampu, tirai beludru merah | pengaruh, negosiasi, old money |
| interrogation_room | beton, meja logam, satu lampu gantung, cermin satu arah | manipulasi, kriminal, psikologi |
| war_room | bunker komando, meja peta berpendar, lampu hijau, peti militer | sejarah perang, strategi militer |
| bank_vault | pintu brankas bundar, kotak deposit, emas batangan | keuangan, kekayaan, misteri |
| detective_office | papan bukti benang merah, krei bergaris cahaya, berkas | misteri, investigasi |
| science_lab | meja lab, gelas kimia berwarna, tabel unsur abstrak | sains, penemuan |
| observatory | kubah terbuka ke langit berbintang, teleskop besar | astronomi, sains, renungan |
| islamic_library | lengkung runcing, rak manuskrip, jendela kisi, lentera (generik) | sejarah Islam, ilmu, peradaban (**tanpa figur**) |
| desert_night_camp | kemah kafilah, api unggun, langit berbintang | sejarah Islam, kisah para nabi (**simbolis, tanpa figur**) |
| greek_stoa | serambi kolom marmer, pohon zaitun, laut | filsafat, Yunani kuno |
| castle_hall | aula kastil, meja panjang, perapian, panji & perisai | sejarah Eropa, dewan perang |
| japan_dojo | dojo kayu, shoji bercahaya, rak pedang, taman (generik) | sejarah Jepang, disiplin |
| classroom | kelas sekolah siang, papan tulis, meja-kursi | pendidikan, kisah sekolah |
| kampung_gang | gang permukiman padat senja, jemuran, kabel, atap seng | masyarakat nyata Indonesia |
| startup_garage | garasi rintisan, layar kode, papan ide, lampu tali | bisnis rintisan, teknologi, biografi |
| castle_siege | kastil batu tampak luar, tembok bergerigi, menara, gerbang berjeruji, panji | abad pertengahan, pengepungan, ksatria |
| greek_pass | celah gunung berbatu & laut, tembok batu rendah, zaitun (rekonstruksi umum) | Yunani kuno, phalanx |
| mongol_steppe | padang rumput, bukit landai, ger putih | Mongol, padang stepa |
| viking_fjord | pantai fjord berbatu, kapal panjang berlayar belang, tebing berhutan, kabut | Viking, Skandinavia |
| persian_palace | teras & aula bertiang tinggi (terinspirasi Persepolis), cahaya senja | Persia kuno, kekaisaran |
| qin_wall | tembok tanah padat & menara jaga di dataran loess | Tiongkok kuno (Qin) |
| india_stupa | stupa kubah tipe Sanchi, pagar & gerbang batu, dataran hijau | India kuno (Maurya) |
| kamar_tidur | kamar tidur pasangan: ranjang berselimut merah anggur, nakas & lampu tidur, lemari, jendela bertirai | drama rumah tangga, rindu, konflik malam |
| dapur_makan | dapur kabinet sage, meja marmer, kompor, ketel, meja makan 4 kursi, lampu gantung | keluarga, sarapan, obrolan rumah tangga |
| ruang_keluarga | ruang keluarga kecil yang hangat: sofa berbantal, meja kopi, rak buku, TV, foto keluarga, lampu lantai | keluarga, rekonsiliasi, momen hangat |
| teras_rumah | rumah sederhana tampak depan: teras bertiang, atap genteng, jendela bercahaya, pagar kayu | pulang, kedatangan, tetangga |
| kafe_kencan | kafe hangat: meja berlilin, lampu gantung & lampu tali, dinding bata, siluet kota senja | kencan, pertemuan, percakapan |
| taman_kota | taman kota: jalan setapak, bangku, lampu taman, jacaranda, air mancur, gedung kota | jalan bersama, refleksi, keluarga |

Pemetaan genre → lingkungan otomatis: `GENRE_ENVS` (envs2.py), `GENRE_ENVS3` (envs3.py), `GENRE_ENVS4` (envs4.py).
Total **67 lingkungan** (envs.py … envs8.py; `meeting_room`, `shipyard`, `construction_site` ditambahkan 17-12-2026).

### Variasi waktu & cuaca (semua lingkungan)

`shot.env_variant: {waktu: pagi|siang|sore|malam|dini_hari, cuaca: cerah|mendung|hujan|badai}` — plate dirender sekali
per kombinasi (folder `vertical_medium@malam-hujan`, dst.) lalu dipakai ulang. Langit/HDRI, matahari/bulan, eksposur,
warna & kepadatan kabut, serta lantai basah (hujan/badai) disesuaikan di Blender (`envkit.apply_variant`); lampu buatan
tetap menyala. Partikel hujan & kilat badai ditambahkan otomatis (`fx.WEATHER_FX`). Tanpa `env_variant` = suasana asli.

### Cakupan 27 kategori konten (blueprint) → lingkungan

| Kategori | Lingkungan |
|---|---|
| Psikologi / Perilaku manusia | psych_lab, interrogation_room, office_open, kampung_gang |
| Strategi / Kekuasaan | strategy_room, don_study, throne_hall, war_room |
| Pengaruh / Manipulasi | elite_lounge, media_room, interrogation_room, podcast_studio |
| Keuangan / Bisnis / Ekonomi | trading_room, bank_vault, ceo_office, meeting_room, startup_garage, pasar_tradisional, factory_floor, shipyard, construction_site |
| Sejarah dunia / Peradaban | ancient_ruins, desert_pyramids, colosseum, castle_hall, japan_dojo, candi_nusantara, harbour_old |
| Sejarah perang | battlefield_ruins, war_room, castle_hall |
| Politik | parliament, courtroom |
| Motivasi | mountain_peak, city_rooftop, beach_sunset |
| Edukasi | lecture_hall, classroom, elite_library |
| Dokumenter / Storytelling / Masyarakat nyata | village_ricefield, warung_kopi, kampung_gang, street_night_rain, home_living, hospital_ward |
| Pemasaran produk/buku / Iklan | product_studio, podcast_studio |
| Sejarah Islam / Kisah para nabi (simbolis) | sacred_courtyard, islamic_library, desert_night_camp |
| Filsafat | greek_stoa, elite_library, observatory |
| Sains / Teknologi | science_lab, observatory, space_planet, server_room |
| Misteri / Kriminal | detective_office, misty_forest, street_night_rain, prison_cell, courtroom |
| Biografi | don_study, startup_garage, home_living, ceo_office |

## Aturan seni (wajib untuk lingkungan baru)

1. **Satu fokus, panggung bersih**: area berdiri karakter (sepertiga bawah) tidak boleh ramai atau memantulkan
   cahaya aneh (pakai karpet/lantai matte bila perlu).
2. **Cahaya terarah**: key hangat dari depan-kiri, rim dari belakang; lampu area tidak boleh terlihat kamera
   atau memantul sebagai persegi putih (otomatis dimatikan di `render_layers`).
3. **Skala nyata**: model Poly Haven diimpor dengan `import_fit(..., height=/size=)` — tidak menebak skala.
4. **Perspektif udara**: lapisan jauh makin pucat; gunung dibuat dengan `ridge()` (siluet halus), bukan noise runcing.
5. **Agama**: tidak pernah ada figur nabi; sejarah Islam memakai lingkungan, cahaya, arsitektur & artefak.
6. **Lambang/merek**: tidak memakai lambang negara atau merek nyata; teks papan nama generik berbahasa Indonesia.

## Aset & lisensi

Tekstur, HDRI, dan model dari **Poly Haven (CC0)**, diunduh otomatis ke `assets/cache/polyhaven/` (di-gitignore).
Peta dunia: Natural Earth via `johan/world.geo.json` (domain publik). Tidak ada layanan berbayar.

## Batasan jujur

- Karakter tidak ikut dirender 3D (tidak saling menutupi dengan objek 3D kecuali lewat `front.png`).
- Render final CPU: ±3–8 menit per plate; pakai `--preview` untuk iterasi.
- Pohon Poly Haven sangat berat (jutaan poligon) — gunakan `keep=` varian ringan + konifer prosedural untuk latar jauh.
