# Sumber video "Semua Hanyalah Sementara"

- `build.py` — 38 adegan; membuat `voice.wav`, `words.json`, dan `project.yaml` dari `voice-bambang.mp3` + `words_raw.json`.
- `foto/` — latar dari HDRI Poly Haven (CC0), dibuat dengan `persp.py`.
- `mesin-tambahan.patch` — semua tambahan untuk skill RUANG GENESIS (juga mencakup video "5 Beban").
  Terapkan di folder `.claude/skills/ruang-genesis` hasil ekstrak ZIP: `patch -p1 < mesin-tambahan.patch`.

Render ulang: salin folder ini ke `projects/semua-sementara/`, jalankan `build.py`, lalu `render.py`.
