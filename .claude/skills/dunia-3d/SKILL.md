---
name: dunia-3d
description: >-
  Modul RUANG GENESIS untuk dunia 3D realistis dengan kamera sungguhan (Blender Cycles tanpa GPU): 72 lingkungan nyata, laut, kota neon,
  antariksa, pabrik, arsitektur, produk, judul 3D, sains, simulasi kain dan benda runtuh. Tokoh 2.5D bisa berada di dalam ruangnya. Pakai bila
  shot perlu orbit, tracking, crane, dolly, atau lingkungan yang bergerak. Dipanggil lewat skill utama `ruang-genesis`.
---

# DUNIA 3D (modul dari skill `ruang-genesis`)

Aturan utama ada di skill `ruang-genesis`; bila berbeda, skill utama yang menang.

**Gaya bawaan: realistis.** Tokoh tetap stickman 2.5D, dunianya 3D penuh. Gaya `kartun`, `liat`, `rendah` hanya bila pengguna memintanya dengan jelas.

## Dalam film (tokoh Genesis dan teman-teman)

Tulis `dunia` pada plat; akting, bibir, suara, subtitle, dan QC tetap dari mode film. Contoh lengkap: `projects/uji-dunia3d/film.yaml`.

```yaml
plat:
  dermaga: {dunia: {set: lingkungan, env: harbour_old, kamera: {jenis: lacak, ikut: G, geser: [.6, 0, 1.25], jarak: 5.2, tinggi: .35, sudut: 14, lensa: 32, bukaan: 2.8}}}
```

`pos` tokoh = meter dari titik panggung lingkungan. Tokoh menjadi bidang di dalam ruang: terkena lampu set, menjatuhkan bayangan, terpantul, tertutup
benda di depannya, dan ikut kabur di luar fokus. Tahap: `buat_film.py <proyek> dunia [--draf]` (bisa dilanjutkan; ikut dalam `semua`).

## Shot tanpa tokoh

`python dunia3d.py --daftar`, lalu tulis `shot.json` dan jalankan dengan `.venv-blender/bin/python scripts/dunia3d.py shot.json KELUAR/ --frame 0,30,60`.

## Kamera

`diam orbit dolly_masuk dolly_keluar lebar_ke_dekat crane drone genggam lacak pov pan tilt dolly_zoom rak_fokus`. Pilih menurut cerita:
berjalan = `lacak`; emosi = `dolly_masuk`; memperkenalkan tempat = `crane`/`drone`; tegang = `genggam`. `ikut` = nama tokoh; dengan `ikut`, `tinggi`
dihitung dari sasaran. `bukaan` kecil (2–2.8) = latar kabur.

## Urutan kerja

1. Dua frame kecil dulu (270x480, 16 sampel); lihat wajah, kontak telapak, arah bayangan, dan kepala tidak terpotong.
2. Draf 540x960, tonton gerak kameranya. 3. Baru 1080p. Tiap frame dirender penuh, jadi pakai shot pendek dan pratinjau.

Status tiap kemampuan dan keterbatasannya: `references/status.md`. Jangan menjanjikan yang tidak tercatat TERUJI di sana.
