#!/bin/bash
set -e
cd /tmp/claude-0/s/549635331046/scratchpad/RUANG-GENESIS/film/_rg_u20e2/w/projek-umur20-ep2
V1=/tmp/claude-0/s/549635331046/scratchpad/RUANG-GENESIS/film/umur20-revisi/ep2/v1/umur20-episode-2-final.mp4
OUT=/tmp/claude-0/s/549635331046/scratchpad/RUANG-GENESIS/film/umur20-revisi/ep2/v2; mkdir -p $OUT
python3 -c "
import json
for s,a,b in json.load(open('build/rencana_v2.json')):
    step=150 if s=='baru' else b-a
    for x in range(a,b,step): print(f\"file 'v2/seg_{x:04d}.mp4'\")" > build/daftar_v2.txt
[ -f build/v2_video.mp4 ] || ffmpeg -nostdin -v error -y -f concat -safe 0 -i build/daftar_v2.txt -fps_mode cfr -r 30 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p build/v2_video.mp4
# audio v1 apa adanya, hanya diturunkan 0,5 dB (-13,5 -> -14 LUFS)
ffmpeg -nostdin -v error -y -i build/v2_video.mp4 -i $V1 -map 0:v:0 -map 1:a:0 -c:v copy -af volume=-0.5dB -c:a aac -b:a 256k -ar 48000 -movflags +faststart $OUT/umur20-episode-2-v2-master.mp4
BR=$(ffprobe -v error -select_streams v -show_entries stream=bit_rate -of csv=p=0 $V1)
ffmpeg -nostdin -v error -y -i $OUT/umur20-episode-2-v2-master.mp4 -c:v libx264 -preset slow -b:v $BR -maxrate $((BR*16/10)) -bufsize $((BR*3)) -pass 1 -passlogfile build/x264p -an -f mp4 /dev/null
ffmpeg -nostdin -v error -y -i $OUT/umur20-episode-2-v2-master.mp4 -c:v libx264 -preset slow -b:v $BR -maxrate $((BR*16/10)) -bufsize $((BR*3)) -pass 2 -passlogfile build/x264p -pix_fmt yuv420p -c:a copy -movflags +faststart $OUT/umur20-episode-2-v2.mp4
for f in $V1 $OUT/umur20-episode-2-v2.mp4; do echo "$(basename $f): $(ffprobe -v error -select_streams v -count_frames -show_entries stream=nb_read_frames,width,height,r_frame_rate,codec_name -of csv=p=0 $f) | $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $f)"; done
ffmpeg -nostdin -hide_banner -i $OUT/umur20-episode-2-v2.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tail -2
python3 /tmp/claude-0/s/549635331046/scratchpad/qc_video.py $OUT/umur20-episode-2-v2.mp4 | tail -1
