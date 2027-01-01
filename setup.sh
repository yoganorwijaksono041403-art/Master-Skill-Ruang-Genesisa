#!/usr/bin/env bash
# RUANG GENESIS — pasang semua dependensi produksi (idempoten; aman dijalankan ulang). Gratis, tanpa GPU.
# Sumber versi: apt-packages.txt, requirements.txt, requirements-blender.txt. Jalankan dari mana saja:
#   bash setup.sh
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"
SKILL="$ROOT/.claude/skills/ruang-genesis"
SUDO=""; [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null && SUDO="sudo"

echo "== 1/5 Paket sistem (apt-packages.txt): TTS espeak-ng + MBROLA Indonesia, FFmpeg"
need=()
while read -r p; do
  [ -z "$p" ] || [[ "$p" == \#* ]] && continue
  dpkg -s "$p" >/dev/null 2>&1 || need+=("$p")
done < apt-packages.txt
if [ ${#need[@]} -gt 0 ]; then
  if command -v apt-get >/dev/null; then
    export DEBIAN_FRONTEND=noninteractive
    $SUDO apt-get update -qq
    $SUDO apt-get install -y -qq "${need[@]}"
  else
    echo "   !! apt-get tidak ada: pasang manual ${need[*]} (lihat documentation/instalasi.md)"
  fi
fi

echo "== 2/5 Paket Python sistem (requirements.txt)"
python3 -c "import PIL, numpy, yaml, jsonschema, pytest, fontTools, cv2, scipy, soundfile" 2>/dev/null || \
  python3 -m pip install -q -r requirements.txt || python3 -m pip install -q --break-system-packages -r requirements.txt

echo "== 3/5 Blender bpy 4.5.4 LTS (Python 3.11) di .venv-blender (requirements-blender.txt)"
if ! .venv-blender/bin/python -c "import bpy, yaml, cv2, scipy, skimage" 2>/dev/null; then
  command -v uv >/dev/null || python3 -m pip install -q uv || python3 -m pip install -q --break-system-packages uv
  UV=$(command -v uv || echo "$HOME/.local/bin/uv")
  [ -x .venv-blender/bin/python ] || "$UV" venv -q -p 3.11 .venv-blender
  "$UV" pip install -q -p .venv-blender/bin/python -r requirements-blender.txt
fi
.venv-blender/bin/python -c "import bpy; print('   bpy', bpy.app.version_string)"

echo "== 4/5 Font brand (SIL OFL, Google Fonts) -> assets/fonts"
mkdir -p assets/fonts
GF=https://raw.githubusercontent.com/google/fonts/main/ofl
mkfont() {  # mkfont <out> <url-variable-font> <wght>
  [ -s "assets/fonts/$1" ] && return 0
  tmp=$(mktemp --suffix=.ttf)
  curl -sfL -o "$tmp" "$2"
  python3 -m fontTools.varLib.instancer -q "$tmp" "wght=$3" -o "assets/fonts/$1"
  rm -f "$tmp"
}
mkfont Cinzel-Bold.ttf   "$GF/cinzel/Cinzel%5Bwght%5D.ttf" 700
mkfont Oswald-Bold.ttf   "$GF/oswald/Oswald%5Bwght%5D.ttf" 700
mkfont Oswald-Medium.ttf "$GF/oswald/Oswald%5Bwght%5D.ttf" 500

echo "== 5/5 Data peta (overlay peta dunia)"
mkdir -p assets/cache/data
[ -s assets/cache/data/countries.geo.json ] || curl -sfL -o assets/cache/data/countries.geo.json \
  https://raw.githubusercontent.com/johan/world.geo.json/master/countries.geo.json || \
  echo "   !! data peta gagal diunduh (opsional)"

python3 "$SKILL/scripts/audit_environment.py"
