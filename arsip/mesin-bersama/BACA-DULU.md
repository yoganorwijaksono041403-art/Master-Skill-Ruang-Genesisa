# Mesin bersama (tambahan 29 Desember 2026)

1. Unzip paket RUANG-GENESIS, jalankan `setup.sh`. Python Blender juga perlu: `opencv-python-headless scipy scikit-image`.
2. Salin ke `.claude/skills/ruang-genesis/`:
   - `scripts/`: `character.py`, `animate.py`, `gaya_pria.py`
   - `scripts/blender/`: `rambut.py`, `kendaraan.py`
   - `references/`: `characters.yaml`, `karakter-sahabat.yaml`
   - folder `assets-rambut/` utuh
   Font `Cinzel-Bold-Bersih.ttf` ke `assets/fonts/` di akar proyek. `test_gaya_pria.py` ke `tests/`.
3. Salin `episode-bertahun-tahun-bersamamu/produksi` ke `projects/bertahun-bersamamu`.
4. Set 3D: `python sets.py jajar|toko|parkir [--preview]`. Preview: `python preview_karakter.py lembar|jajar|gaya`, `video 0 180`.

## Isi
- `gaya_pria.py`: busana, kacamata, dan rambut teman-teman Genesis. Aktif hanya bila `outfit.gaya` ada; Genesis tetap `fg_genesis` tanpa perubahan (`pytest tests/test_gaya_pria.py`).
- `rambut.py`: 42.000 helai rambut 3D per model -> sprite 6 sudut. Model: two_block, comma, quiff, slick_back, undercut, messy, dan messy dengan topi.
- `kendaraan.py`: bodi mobil dari siluet referensi, roda geometri penuh. `m3`, `innova` sudah diperiksa; `avanza`, `agya_gr`, `agya` baru terdaftar dan belum dirender. Agya TRD memakai siluet samping Agya GR karena referensinya tidak memuat tampak samping.

## Belum ada
Interior mobil, pintu yang bisa dibuka, suspensi, dan jari tangan untuk close-up.

## Lisensi aset
Tekstur dan model lingkungan: Poly Haven (CC0). Mobil, gaun, jas, rambut: dibuat di proyek ini. Tekstur mobil diproyeksikan dari gambar referensi pengguna; lambang merek dihapus dan pelatnya fiksi.

## Mobil versi 2 (menggantikan bodi `kendaraan.py`)
- `mobil2.py`: `python mobil2.py <m3|innova|avanza|agya_gr|agya> <folder crop+mask> <kerja> <keluaran> <sudut> <lebar> <sampel> <utas>`. Memakai roda dan tabel ukuran dari `kendaraan.py`, jadi keduanya wajib ada.
- `uji_jalan.py`: uji jalan malam (shot A depan, B samping, C melintas, D belakang, E santai). Render bisa dilanjutkan: frame yang sudah ada dilewati.
- `suara_mobil.py`: suara mesin dari data laju yang sama. `rakit_uji_mobil.py`: menyatukan frame dan suara.
- Buang frame 0 tiap shot (blur geraknya belum penuh).
- Jangan jalankan dua proses pertama kali bersamaan untuk Agya dan Agya GR: tekstur sampingnya satu berkas.
