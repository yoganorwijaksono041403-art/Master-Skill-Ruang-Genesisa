# Panduan Penggunaan RUANG GENESIS

## Satu perintah

Di Claude Code (web, aplikasi HP, desktop, atau terminal) pada repo ini:

```
/ruang-genesis Buat animasi tentang manipulasi psikologis di tempat kerja
```
atau berikan narasi lengkap:
```
/ruang-genesis
Malam itu, Sang Don duduk sendirian di ruang kerjanya.
Ia tahu, orang yang paling tenang di ruangan biasanya yang paling berkuasa.
...
```

Claude otomatis: menganalisis & menentukan genre → riset (genre faktual) → naskah (bila Anda memberi ide) →
storyboard & pemecahan adegan → karakter & lingkungan → animasi 2.5D & kamera → suara → subtitle → efek suara →
editing → QC → render final → mengirim MP4 + subtitle `.srt` + thumbnail + laporan produksi.

Default: 9:16 1080×1920, 30 fps, MP4, tanpa musik latar, SFX kontekstual, subtitle sinkron.
Minta format lain cukup dengan kata-kata: "versi YouTube 16:9", "format kotak".

## Film dengan dialog

Tempel naskah berisi nama tokoh dan ucapannya. Claude memilih **mode film**, menulis `projects/<id>/film.yaml`, lalu
mengirim frame contoh dulu dan MP4 sesudahnya:

```
/ruang-genesis
RAKA: Kursi itu dari tadi kosong. Kita pakai saja buat tas, ya?
GENESIS: Buat orang yang malam ini pulang kerja, dan tidak punya teman bicara.
```

Dialog dipakai apa adanya. Musik hanya ditambahkan bila Anda memintanya. Perintah manual:
`python3 .claude/skills/ruang-genesis/scripts/film/buat_film.py projects/<id>`.

## Suara

| Pilihan | Cara | Biaya |
|---|---|---|
| Rekaman suara Anda (paling natural) | lampirkan file (wav/mp3/m4a) + naskahnya | gratis |
| TTS offline (default) | tidak perlu apa-apa | gratis, terdengar sintetis |
| ElevenLabs | minta "pakai suara ElevenLabs"; Claude menghitung biaya & minta izin dulu | berbayar |

Rekam dengan jeda ±0,3–1 detik antar kalimat; jumlah kalimat naskah harus sama dengan rekaman.

## Revisi dengan bahasa biasa

"Gerakannya kurangi", "shot 3 terlalu gelap", "ganti jadi malam hujan", "subtitle lebih besar", "tambahkan
grafik untuk angka 70%", "versi 16:9". Claude mengubah `projects/<id>/project.yaml` dan merender ulang hanya
tahap yang perlu.

## Produk, buku, iklan

Lampirkan foto produk/sampul (PNG transparan ideal), nama, manfaat, harga/promo (opsional), dan CTA.
Klaim produk hanya dari data yang Anda berikan.

## Memakai di HP baru atau perangkat lain

Sistem tidak bergantung pada riwayat percakapan: semua instruksi, konfigurasi, dan skrip ada di repo.
1. Pastikan repo ada di GitHub (push dari sesi sebelumnya, atau unggah isi ZIP final ke repo baru).
2. Di HP: buka aplikasi Claude → Claude Code → pilih repo → pilih environment yang menjalankan `setup.sh`
   (lihat `instalasi.md`, Cara 1). Di komputer: `git clone` → `bash setup.sh`.
3. Ketik `/ruang-genesis ...`. Selesai — tidak perlu membangun ulang.

Hasil render tidak disimpan di git (terlalu besar). Unduh MP4 dari pesan Claude, atau minta Claude menyimpannya
ke tempat lain yang Anda tentukan.

## Perintah teknis (opsional)

```bash
RG=.claude/skills/ruang-genesis
python3 $RG/scripts/render.py --detect "<perintah>"           # genre yang terdeteksi
python3 $RG/scripts/auto_project.py --id demo --title "Judul" --text naskah.txt [--voice suara.m4a]
python3 $RG/scripts/render.py projects/demo/project.yaml --draft # cepat, 540x960
python3 $RG/scripts/render.py projects/demo/project.yaml         # final 1080x1920 + QC
python3 $RG/scripts/render.py --list-envs | --list-chars | --list-actions
python3 $RG/scripts/edit_video.py reformat renders/demo.mp4 horizontal renders/demo_16x9.mp4
python3 $RG/scripts/validate_package.py                          # cek integritas paket
python3 -m pytest -q tests                                       # uji otomatis
```
