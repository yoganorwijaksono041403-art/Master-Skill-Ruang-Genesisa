# RUANG GENESIS — Character Bible

Sumber kebenaran: `references/characters.yaml` (data) + `scripts/animate.py` (rig & gerak) +
`scripts/character.py` (render, kostum, ekspresi, properti). Referensi visual asli dari pengguna:
`references/character-images/` (36 gambar).

Lembar hasil render (dibuat ulang dengan `scripts/character_sheets.py`): `assets/characters/sheets/`.

## 1. Identitas terkunci (berlaku untuk SEMUA karakter)

| Elemen | Aturan |
|---|---|
| Kepala | Bulat besar hitam (`HEAD_R = 13`, ±29% tinggi badan), rim light emas tipis, kilau kecil kiri atas |
| Mata | Putih, bersudut tajam, **tanpa pupil**. Bentuk hanya berubah lewat ekspresi |
| Proporsi | Konstanta di `animate.py` — jangan diubah per adegan |
| Palet | Hitam `#0A0A0C` · Abu gelap `#1C1C22` · Emas `#D4A73C` · Putih `#F5F2EA` |

Yang **boleh** berubah per karakter atau cerita: kostum, penutup kepala, kacamata, aksesori, properti.
Pengecualian terdokumentasi: helm ksatria menutup kepala (mata terlihat lewat celah visor);
figuran kerumunan bermata redup.

## 2. Karakter utama — `rg-main` "Sang Don" (TERKUNCI)

Narator utama bergaya **elite ala mafia / old money**, palet **hitam + MERAH** (atas permintaan pengguna:
aksen merah, bukan kuning/emas). Wibawa datang dari ketenangan, siluet, dan cahaya — bukan dari banyak gerak.

- **Siluet**: fedora hitam + mantel panjang hitam **disampirkan di bahu** (lengan mantel kosong) di atas
  jas tiga potong → bahu lebar, garis jatuh panjang, terbaca dari jauh dan di layar ponsel.
- **Kostum**: jas arang bergaris halus merah (pinstripe), rompi hitam berkancing merah, kemeja krem,
  dasi merah tua + penjepit dasi, saputangan saku krem, sarung tangan kulit hitam, sepatu hitam mengilap.
- **Aksesori khas**: cincin segel merah di tangan kanan; pin kerah RG merah; manset merah; jam di tangan kiri.
- **Mantel**: list merah tipis di bukaan & ujung bawah; mahkota + RG merah di punggung (tampak belakang).
- **Cahaya**: cahaya tepi (rim) merah tua di kepala & tepi kostum.
- **Bahasa gerak**: lambat, ease-in-out, jeda diam sebelum aksi; gerak kecil bermakna (tatapan naik,
  tangan di saku, menunjuk pelan). Hindari kekerasan grafis.
- Varian: `rg-main-nohat` (dalam ruangan, tanpa fedora), `rg-main-white` (Sang Don putih, aksen merah).
- Desain lama (mantel list emas, sabuk RG) disimpan sebagai `rg-main-classic`; varian `rg-main-cloak`,
  `-agent`, `-hermit`, `-scientist`, `-king`, `-commander` memakai dasar klasik itu. `-scarf`, `-hood`,
  `-glasses` memakai dasar Sang Don.
- Fitur rig yang dipakai: `coat_drape`, `waistcoat`, `pattern: pinstripe`, `accent` (warna logam aksen),
  `head_rim`, `lapel_pin`, `tie_bar`, aksesori `signet_ring`/`cufflinks`, fedora `band_trim`.
- Turnaround: `turnaround_rg-main.png` (Sang Don), `turnaround_rg-main-classic.png`, `turnaround_rg-main-cloak.png`,
  `turnaround_rg-partner.png` (Laras)

## 2b. Pasangan karakter utama — `rg-partner` "Laras" (TERKUNCI, disetujui pengguna)

Pasangan Sang Don untuk drama kehidupan (pacaran, rumah tangga, keluarga, konflik, rekonsiliasi). Palet
**merah anggur + rose-gold** (serasi dengan merah Sang Don, tidak menyamai). Kecantikan dibangun dalam identitas
RG (kepala bulat hitam, mata putih) lewat rambut, bulu mata, bibir, dan siluet — bukan wajah fotorealistik.

- **Ciri tetap (tidak berubah di adegan mana pun)**: rambut panjang bergelombang cokelat tua belah kiri dengan poni
  menyamping (`hair_wavy`), jepit rose-gold bermutiara di sisi kiri, bulu mata (`face.lashes`), bibir merah anggur
  (`face.lip`), build `wanita` + `figure: feminine` (bahu lebih sempit, pinggang ramping), rim rose-gold.
- **Busana (yang boleh berganti)**: `rg-partner` (bepergian: blus krem + rok merah anggur), `rg-partner-rumah`
  (kardigan & celana santai), `rg-partner-kerja` (blazer + rok), `rg-partner-formal` (gaun merah anggur).
- **Ekspresi khusus drama**: `tersenyum`, `terharu`, `rindu`, `cemburu`, `merajuk`, `jatuh_cinta` (+ seluruh 58
  ekspresi umum). Bibir mengikuti lip-sync saat `speaking: true`.
- **Interaksi dengan Sang Don**: `talk_to`/`listen_to`, `hug`/`berpelukan`, `handshake`, `give_item`/`receive_item`,
  `comfort`/`menghibur`, `pat_shoulder`, `argue`/`berdebat`, `whisper` — pakai `partner` atau 2 pemeran.
- Turnaround: `turnaround_rg-partner.png` (buat dengan `python3 scripts/character_sheets.py <folder> --only turnaround`).

## 3. Pemeran (190 karakter)

Tokoh dewasa generik untuk drama hubungan/rumah tangga (ditambahkan 16-12-2026): `wanita_modern` (rambut hitam lurus
panjang, blus zamrud, rok biru tua — sengaja berbeda dari Laras) dan `pria_modern` (kemeja biru tua, celana khaki,
tanpa topi). Pakai keduanya bila cerita butuh tokoh yang BUKAN Sang Don/Laras, mis. pasangan yang berselingkuh.

| Kategori | Karakter |
|---|---|
| Utama + variasi | 2 + 9 |
| Profesional & Intelektual | akademisi, analis, ekonom, psikolog, penulis, pembicara, ilmuwan, jurnalis, hakim, dokter |
| Politik & Kekuasaan | politisi, menteri, anggota_dpr, diplomat, jenderal, intelijen, pejabat, penguasa, presiden, polisi |
| Masyarakat | buruh, petani, pedagang, ibu_rumah_tangga, pelajar, anak_muda, supir, nelayan |
| Bisnis & Ekonomi | pengusaha, investor, salesman, marketer, konsumen, konsultan, trader |
| Militer & Aksi | prajurit, sniper, swat, komandan, pasukan_rg |
| Religi & Spiritual | ustadz, pendeta, biksu, pertapa, guru_bijak, santri |
| Kreatif & Digital | content_creator, youtuber, animator, desainer, programmer, ai_specialist |
| Konten & Pemasaran | host, influencer, reviewer, advertiser, customer_service |
| Manipulasi & Pengaruh | manipulator, propagandis, influencer_negatif, pakar_opini, pengaruh_sosial |
| Fantasi & Sejarah | ksatria, penyihir, ratu, ninja, pemanah, pengawal, strategis, kavaleri, pemberontak |
| Figuran | kerumunan |
| Sejarah Dunia & Nusantara (v3) | firaun, prajurit_mesir, juru_tulis_mesir, legiun_romawi, senator_romawi, filsuf_yunani, samurai, ronin, viking, raja_jawa, prajurit_majapahit, patih, sultan, pedagang_kafilah, ilmuwan_klasik, penjelajah_samudra, bangsawan_eropa, opsir_kolonial, pejuang_kemerdekaan, revolusioner |
| Profesi Sehari-hari (v3) | perawat, koki, pilot, astronot, pemadam_kebakaran, pengacara, satpam, ojol, guru, guru_perempuan, insinyur, arsitek, mekanik, tukang_bangunan, kasir, pegawai_kantoran, atlet, musisi, pelukis, fotografer, petugas_kebersihan, barista, pedagang_kaki_lima, dokter_bedah |
| Keluarga & Usia (v3) | anak_laki, anak_perempuan, anak_sd, balita, remaja_pria, remaja_putri, mahasiswi, ayah, ibu, ibu_pekerja, kakek, nenek, kakek_kota |
| Antagonis & Kriminal (v3) | koruptor, penipu_online, hacker, preman, bos_mafia, pencuri, tahanan |

**Proporsi tubuh (`build`)**: dewasa, ramping, kekar, remaja, anak, balita, lansia. Hanya panjang badan & anggota
badan yang berubah; kepala bulat hitam & mata RG tetap sama ukurannya (anak otomatis berkepala relatif besar).
Kaki tetap menapak (diuji di `test_builds_keep_feet_on_ground`). Lansia membungkuk ke arah hadap.

**Busana & detail baru (v3)**: busana bawah (kilt Mesir, rok, sarung kotak, hakama), motif kain (batik, kotak, garis),
aksesori (celemek, kalung usekh, stetoskop, strip reflektif, syal, dasi kupu-kupu, ransel), 16 penutup kepala baru
(nemes, helm Romawi, laurel, kabuto, helm viking, topi koki, topi perawat, helm astronot, helm pemadam, blangkon,
beanie, helm ojol, tricorn, ikat kepala, kuncir, rambut putih) dan turban sultan berpermata.

**Properti: 73** (37 lama + 36 baru: tongkat lansia, spatula, wajan, papan klip, labu kimia, tabung reaksi, kuas, palet,
gitar, bola, payung, lentera, kompas, teropong, peta, koran, kartu kredit, uang tunai, koin, borgol, keris, katana,
kapak, tongkat firaun, palu, sekop, joran, papan demo, kotak suara, balon, mangkuk nasi, kotak P3K, kunci, amplop,
cangkir teh, tongkat selfie).

**Aturan religi:** nabi dan rasul **tidak pernah** digambarkan secara visual. Karakter religi adalah
tokoh umum. Untuk kisah para nabi, gunakan pendekatan simbolis (lingkungan, cahaya, artefak, kaligrafi);
tidak ada sosok, siluet, atau bayangan yang mewakili nabi. Tes `tests/test_characters.py` memastikan tidak ada karakter bernama nabi/rasul.

## 4. Ekspresi (58)

Emosi utama, psikologis-strategis, emosi mendalam, dan variasi mata:
netral, serius, marah, senang, tertawa, sedih, terkejut, takut, bingung, menyindir, sinis, dingin, malu,
kesal, panik, yakin, curiga, manipulatif, skeptis, penuh_hitung, licik, bijaksana, percaya_diri, dominan,
misterius, tenang, frustrasi, cemas, stres, putus_asa, iri, khawatir, berpikir, renung, bahagia, bangga,
dendam, sakit_hati, kecewa, strategis, kaget_berat, menangis, marah_besar, sangar, mengantuk, lelah,
kalah, fokus, intimidasi, was_was, menilai, tajam, santai, penuh_harap, determinasi, bijak, menyala, ide.

Efek pendukung otomatis: keringat, urat marah, rona malu, air mata, `?`, `!`, kilau, mahkota mini, `zzz`,
bola lampu, uap, bayangan dramatis di dahi, mata merah menyala.

## 5. Pose & aksi (65)

- **Pose tahan:** berdiri, berdiri_tegak, tangan_saku, bersandar, berkacak, menyilang, berpikir, merenung,
  berbicara, menjelaskan, presentasi, terbuka, negosiasi, menunjuk, menyapa, memberi, menerima, menyerah,
  mengangkat, kepal_atas, mengancam, terkejut, panik, dalang, kekuatan, membaca, menulis, tablet, telepon,
  hologram, berkoper, megafon, mikrofon, laptop, memegang_raja, putus_asa, bersila, menunduk
- **Tampak samping/¾:** duduk, duduk_santai (singgasana), berlutut, membidik, bertahan (otomatis dicerminkan)
- **Aksi bergerak:** idle (bernapas + kedip), talk, walk, run, jump, point, think, shocked, puppeteer, wave,
  look_around, nod, bow, slash, punch, throw, shoot, dodge, fall, rise, power

Setiap pose bisa dipakai sebagai aksi (transisi halus dari berdiri, lalu bernapas). Kedip alami tiap ±3 detik.

## 6. Properti (37)

book, notepad, tablet, laptop, phone, briefcase, megaphone, microphone, camera, sword, spear, staff,
staff_gold, bow, shield, rifle, pistol, flag, scroll, chess_king, crown_held, pocket_watch, mask, magnifier,
globe, money_bag, gavel, torch, wrench, hoe, basket, shopping_bag, prayer_beads, hologram, coffee, pointer,
trophy. Tempat duduk: chair, throne.

## 6b. Realisme kostum, properti, gerak & ekspresi (v2)

**Kostum (`scripts/shading.py`)** — setiap kain dirender dengan material, bukan warna datar:
wol (jas/mantel, serat twill), katun, drape (jubah/gamis), satin (lapel, dasi, gaun, jubah raja), rajut (hoodie),
denim, kanvas (rompi kerja), kulit (sepatu, sabuk, sarung tangan), felt (topi), plastik (helm proyek), logam (zirah),
emas (list, kancing, sabuk). Komponen: volume/oklusi tepi, cahaya kunci kiri-atas, kilap sesuai bahan,
pantulan rim hangat, tekstur serat yang menempel pada kain (tidak berkedip).
Detail jahitan: lapel berlekuk (notch), kerah kemeja, simpul dasi, kancing, saku berpenutup, saku dada, manset
kemeja di pergelangan, lipatan siku/lutut/pinggang/ujung mantel, garis setrika celana, belahan & jahitan punggung,
lipatan jatuh jubah & gamis. Bayangan kontak: kepala ke kerah, lengan ke badan, mantel ke kaki.
Material bisa ditimpa per karakter: `material:` (badan) dan `pants_material:`. Opsi `pocket_square: <warna>`.
`draw_character(..., quality="draft")` = warna datar untuk pratinjau cepat.

**Properti & penutup kepala** — material ditebak dari warna (emas, logam, kulit, plastik, satin).

**Gerak (`scripts/animate.py`)**
- Kaki menapak dengan IK (tidak meluncur); jalan/lari memakai siklus stance–swing, tumit terangkat, pinggul naik-turun,
  bahu & lengan berayun berlawanan kaki. Kecepatan default jalan 36 unit/dtk, lari ~105 (`speed`, `in_place`, `stop_at`).
- Lapisan "hidup" pada semua pose: napas (bahu naik), pindah tumpuan berat badan (contrapposto), lirikan mata yang
  ditahan lalu berpindah cepat dengan kepala menyusul, mikro-gerak tangan. Ritme berbeda per `seed` (tiap karakter).
- Transisi bertahap: badan dulu, lengan menyusul, kepala terakhir, dengan sedikit overshoot + antisipasi.
- Gerak sekunder otomatis dari kecepatan badan: mantel berkibar ke belakang, kepala & tangan sedikit tertinggal.
- Bicara: gestur berbasis ketukan (11 gestur, tidak berulang monoton), aksen tangan, anggukan; `beats=[...]` untuk
  sinkron dengan tekanan kata. `idle` punya `mood`: tenang | gelisah | percaya_diri | lelah.
- Kedip tidak teratur (kadang ganda).

**Ekspresi**
- Transisi halus: mata almond bermorf (kemiringan/tinggi), bentuk berbeda berganti lewat kedip transisi.
  Di tengah shot: `params={"expression": "marah", "expression_from": "netral", "expr_t0": 1.2, "expr_dur": 0.35}`.
- Mulut bicara (lip-sync): `mouth_open` 0..1 — dari amplitudo suara (`mouth_env` @30fps) atau suku kata prosedural;
  bentuk mulut mengikuti suasana (senyum terbuka vs. bulat).

## 7. Cara memakai

```python
from animate import pose_at
from character import draw_character
pose = pose_at("puppeteer", t=1.2, dur=4.0, params={"expression": "manipulatif"})
img, hip_xy = draw_character(pose, "rg-main", px_per_unit=9.0)
```

Kostum sekali pakai tanpa mengubah Bible: `draw_character(pose, "rg-main", outfit_override={...})`.
Karakter baru: tambahkan entri di `characters.yaml` (boleh `extends`), lalu jalankan
`python3 scripts/character_sheets.py` dan `pytest tests/test_characters.py`.

## 8. Batasan saat ini (jujur)

- Karakter adalah 2.5D vektor ber-shading (rig prosedural) — sengaja TETAP bergaya animasi, bukan manusia 3D
  fotorealistis. Lingkungan dirender realistis di Blender/Cycles (lihat `environments.md`) lalu karakter
  di-composite dengan skala perspektif, bayangan kontak, grade cahaya & light wrap (`scripts/compose.py`).
  Keunggulannya: identitas karakter konsisten 100% di setiap frame dan benar-benar bergerak.
- Render kualitas tinggi ±0,35–0,45 dtk/frame/inti (paralel di semua inti CPU).
- Kuda (kavaleri berkuda), kerumunan besar berformasi, dan efek magis kompleks belum dibuat sebagai aset.
- Tampak samping memakai satu mata; ekspresi asimetris disederhanakan di tampak samping.
