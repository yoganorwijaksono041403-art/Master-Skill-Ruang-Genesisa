# Desain tokoh v4 (disetujui pengguna 29-12-2026)

- `preview_tokoh_v4.jpg`: lembar desain yang disetujui (depan, tiga perempat, samping, close-up).
- `mesin/character.py`: rig karakter dengan sistem rambut baru (`outfit.hair`), variasi mata (`outfit.face.eye`), kemeja (`collar`), jaket denim (`jacket`), postur `atletis`. Kilau dahi tidak lagi melubangi kepala.
- `mesin/characters.yaml`: Character Bible, berisi blok `rg_dimas`, `rg_raka`, `rg_riki`, `rg_andre`, `rg_risky`, `rg_teman_a`, `rg_teman_b` (terkunci). `fg_riki`, `fg_dimas`, `fg_andre` (film kafe) mewarisi desain ini.
- Genesis (`fg_genesis`, `rg-main`) tidak diubah.
- `uji_arah_hadap_LULUS.png`: uji semua tokoh menghadap kiri/kanan, tiga perempat, samping, kepala miring.
- `uji_adegan_kafe.jpg`: 6 frame film kafe EP1 dengan desain baru.

Pengujian mesin: 840 lulus, 4 dilewati. Satu uji validator paket gagal hanya karena berkas log render kosong yang sedang ditulis.
