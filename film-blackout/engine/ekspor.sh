#!/usr/bin/env bash
# satukan shot + audio -> MP4 akhir. bash ekspor.sh [folder_video] [keluaran]
set -euo pipefail; V=${1:-/home/user/w/bo/video}; O=${2:-../BLACKOUT_PART-1_MASTER.mp4}; A=${3:-/home/user/w/bo/out/film.wav}
ls "$V"/s[0-9][0-9][0-9].mp4 | sed "s/.*/file '&'/" > "$V/daftar.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$V/daftar.txt" -i "$A" -map 0:v -map 1:a -c:v libx264 -preset faster -crf ${CRF:-22} -maxrate ${MAXR:-4500k} -bufsize 12M -profile:v high -pix_fmt yuv420p -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "$O"
ffprobe -v error -show_entries format=duration,size -of csv "$O"
