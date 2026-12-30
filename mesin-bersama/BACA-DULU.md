# Mesin bersama ketiga film

1. Unzip paket RUANG-GENESIS dan jalankan `setup.sh`-nya (Blender 4.5 + font).
2. Salin `character.py` dan `animate.py` ke `.claude/skills/ruang-genesis/scripts/`, `characters.yaml` ke `references/`, `Cinzel-Bold-Bersih.ttf` ke `assets/fonts/`, `musik_film.py` ke `projects/`.
3. Salin tiap `projek-<nama>` ke `projects/<nama>` (`projek-laki-laki` menjadi `projects/laki-laki`, dan seterusnya).
4. Render set: `python sets.py all` (python Blender), lalu `props.py`. Untuk EP1 juga `garis.py`, `luar3d.py mobil`, `luar3d.py latar`, `luar3d.py dalam`, `edc3d.py`.
5. EP1: `bash seg4.sh`, lalu `python3 audio1.py`. Film lain: `bash seg.sh`, lalu `python3 audio.py`.

Paket sistem: `fluidsynth` + `FluidR3_GM.sf2`; pip: `opencv-python-headless scipy librosa soundfile mido`.

## Karakter (29 Desember 2026)

- `gaya_pria.py`, `rambut.py`, `assets-rambut/`: rambut helai 3D (two block, quiff, comma, slick back, undercut, messy, versi topi), kacamata, busana. Asalnya dari sesi "Bertahun-Tahun Bersamamu"; di sini ditambah jari, pewarna rambut (`rambut_warna`), dan empat tokoh pendukung.
- `karakter-sahabat.yaml`: Riki, Dimas, Raka, Risky, Andre, Barista, Mentor, Relasi, Teman A dan B (identitas mengikuti desain v4 yang disetujui). GENESIS tidak ada di sana karena desainnya tetap `fg_genesis`.
- Salin `gaya_pria.py` dan `rambut.py` ke `scripts/`, `assets-rambut/` ke folder skill, yaml ke `references/`, lalu jalankan `pytest tests/test_gaya_pria.py`.
- Preview: `python projek-umur20/preview_tokoh.py lembar|baris|video`.

## Gerak natural (29 Desember 2026)

- `projek-umur20/akting.py`: lengan IK 3D (`Pose.arm3_L/R`, siku tidak pernah membalik), tangan menempuh busur, toleh kepala mulus (`head_yaw`, `head_pitch`), tumpuan berat badan, jalan dengan telapak terkunci (`Jalan`). `gerak.py`: daftar akting dan sikap diam khas tiap tokoh.
- `assets-rambut/v2/`: rambut tiap 18 derajat; sudut di antaranya diputar di permukaan bola lalu dicampur.
- Tangan tetap bulat. Uji: `pytest tests/test_gaya_pria.py` (4 tes, termasuk kemulusan gerak) dan `python uji_gerak.py`.

## Episode 1 versi 4 (30 Desember 2026)

- `projek-umur20/ep1.py`: `F.HOOK["peta"]` mengganti tokoh lama ke desain v4, `F.HOOK["pose"]` mengubah pose lama ke lengan IK 3D (`akting.ke3d`, titik sentuh tangan tidak bergeser). `Tempuh` = jalan di lantai 3D dengan telapak terkunci.
- Latar baru `kantor2` dan `taman2` di `sets.py`; panorama CC0 Poly Haven (sunset_jhbcentral, sunny_vondelpark) di `projek-umur20/img/`.

## Episode 2 (30 Desember 2026)

- `ladang3d.py`: set ladang, cincin, ruang keluarga, serta animasi 3D `tumbuh` dan `timbang` (48 frame, diinterpolasi). `ep2.py` = film, `audio2.py` = suara. Urutan: `ladang3d.py plate ladang janji keluarga`, `ladang3d.py tumbuh`, `ladang3d.py timbang`, `seg_ep2.sh`, `audio2.py`.
- Waktu kata suara diambil dari hasil ElevenLabs (`ep2/waktu2.py`), dirapikan dengan energi audio.
