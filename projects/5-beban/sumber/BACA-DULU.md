# Sumber video "5 Beban"

- `build_v2.py` — daftar 36 adegan; menghasilkan `project.yaml` dan `words.json` dari `voice-bambang.mp3` + `words_raw.json`.
- `foto/` — latar foto dari HDRI Poly Haven (CC0), dibuat dengan `persp.py`.
- `mesin-tambahan.patch` — tambahan untuk skill RUANG GENESIS (batu beban, mushaf, timbangan, subtitle berwaktu kata, dst.).
  Terapkan di folder `.claude/skills/ruang-genesis` hasil ekstrak ZIP: `patch -p1 < mesin-tambahan.patch`.

Untuk render ulang: salin isi folder ini ke `projects/lima-beban/`, jalankan `build_v2.py`, lalu `render.py`.
`voice.wav` (versi olahan: EQ + jeda) dibuat oleh `buat_voice_wav.py` dari `voice-bambang.mp3`; jalankan sebelum `build_v2.py`.
- `buat_musik.py` — musik asli (sintesis, bebas lisensi) untuk versi bermusik; memakai `timeline.json`, `voice.wav`, dan `mix.wav` hasil render.
