---
name: gerak-grafis
description: >-
  Modul RUANG GENESIS untuk motion graphics: tipografi kinetik, ungkap teks, judul, logo, infografis, diagram batang/garis/donat, grafik pasar,
  dasbor, antarmuka aplikasi, HUD, peta, lini masa, diagram, penjelas teknis, partikel, bentuk. Pakai bila pengguna meminta grafis bergerak, data,
  atau teks animasi tanpa tokoh. Dipanggil lewat skill utama `ruang-genesis`.
---

# GERAK GRAFIS (modul dari skill `ruang-genesis`)

Aturan utama ada di skill `ruang-genesis`. Modul ini untuk karya yang memang berupa grafis. Di dalam film bertokoh, grafis harus menyatu dengan dunia 3D
(layar, benda, atau `teks3d`/`grafik3d` dari modul `dunia-3d`), bukan bidang datar yang menggantikan adegan.

**Selalu ada narator utama** (Sang Don) yang tampil dan berbicara, di studio 3D dengan layar besar: `references/film-mode.md` bagian "Motion graphics bernarator". Contoh: `projects/uji-grafis/film.yaml`.

- `python scripts/grafis.py --daftar` : semua jenis dan kegunaannya.
- `python scripts/grafis.py pasar peta --tema korporat --ukuran 360x640 --keluar lihat.jpg` : lembar contoh.
- Dari kode: `gambar(nama, W, H, t, d, isi, tema)` menghasilkan satu frame RGB; contoh `isi` ada di `CONTOH`.

Aturan: angka dan teks berasal dari naskah atau riset, tidak dikarang; grafik tanpa data nyata wajib bertanda SIMULASI; hasil keluar tanpa logo
RUANG GENESIS karena pemilik memasangnya sendiri. Tujuh tema warna; pilih menurut cerita, tidak harus hitam-emas.

**Status: 21 jenis sudah dilihat sebagai rangkaian gambar diam pada format tegak, sebagian juga mendatar. Empat (kinetik, garis, batang, ungkap) sudah menjadi video bersuara: `projects/uji-grafis`.**
Peta memakai Natural Earth (domain publik) lewat world-atlas (ISC); lisensinya di `data/`.
