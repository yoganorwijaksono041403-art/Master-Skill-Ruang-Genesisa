# Pemecahan Masalah

| Gejala | Penyebab | Solusi |
|---|---|---|
| `AUDIT: ADA KOMPONEN WAJIB YANG HILANG` | dependensi belum terpasang (kontainer baru) | `bash setup.sh` |
| `blender:bpy ... tidak ada` | venv Blender belum dibuat | `bash setup.sh`, atau `export RG_BLENDER_PY=/path/python-dengan-bpy` |
| `tts:espeak-ng` gagal | paket TTS belum ada | `bash setup.sh` (apt: espeak-ng mbrola mbrola-id1) |
| Render plate gagal / `HTTP Error` saat render lingkungan | host Poly Haven diblokir | izinkan `api.polyhaven.com` & `dl.polyhaven.org` di environment |
| Tahap `research` gagal | genre faktual tanpa sumber | isi `research.claims[].sources`, `verified: true` setelah dicek |
| `senjata/aksi tempur ... dilarang` | kebijakan konten | ganti aksi/properti; senjata hanya untuk genre sejarah (`weapons_allowed`) |
| `alkohol ... dilarang` | kebijakan konten | hapus dari overlay/properti |
| `jumlah kalimat ≠ jeda + 1` (voice-over) | naskah tidak cocok dengan rekaman | samakan baris naskah dengan kalimat yang diucapkan |
| Video terlalu lama dirender | plate pertama kali + CPU saja | wajar (±9 mnt plate final pertama; lalu cache). Pakai `--draft` untuk iterasi |
| Kehabisan RAM | Blender + render video bersamaan | jalankan satu per satu; `workers` di `config/render.yaml` |
| Teks memakai DejaVu, bukan font brand | font hilang | `bash setup.sh` (langkah 4) |
| Skill lama ikut terpicu (`ruang-genesis-3d`, `genesis-3d-animation-studio`) | plugin claude.ai lama masih aktif | nonaktifkan di pengaturan plugin claude.ai; `CLAUDE.md` sudah menginstruksikan Claude memakai skill proyek |
| `validate_package.py`: SKILL.md berbeda dari master | master diubah tanpa sinkron | `python3 .claude/skills/ruang-genesis/scripts/validate_package.py --sync` |
| `test_design_lock` gagal | perubahan kode mengubah tampilan karakter utama | kembalikan perubahan; referensi baru hanya atas permintaan pemilik (`python3 tests/make_reference.py`) |
| Status render tersangkut | `build/status.json` lama | `render.py <proyek> --force` atau `--from <tahap>` |
