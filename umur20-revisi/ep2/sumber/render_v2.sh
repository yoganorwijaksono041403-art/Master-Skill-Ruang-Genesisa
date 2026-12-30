#!/bin/bash
cd /tmp/claude-0/s/549635331046/scratchpad/RUANG-GENESIS/film/_rg_u20e2/w/projek-umur20-ep2
V1=/tmp/claude-0/s/549635331046/scratchpad/RUANG-GENESIS/film/umur20-revisi/ep2/v1/umur20-episode-2-final.mp4
python3 -c "
import json
for s,a,b in json.load(open('build/rencana_v2.json')):
    step=150 if s=='baru' else b-a
    for x in range(a,b,step): print(s,x,min(b,x+step))" | while read s a b; do
  o=build/v2/seg_$(printf %04d $a).mp4; [ -f $o.done ] && continue
  if [ "$s" = "baru" ]; then /usr/bin/python3 ep2.py --seg $a $b --out $o -j 3 > $o.log 2>&1 < /dev/null
  else ffmpeg -nostdin -v error -y -i $V1 -vf "select=between(n\,$a\,$((b-1))),setpts=N/30/TB" -r 30 -an -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p $o; fi
  n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $o); [ "$n" = "$((b-a))" ] && echo "$n" > $o.done
done
python3 -c "import json,os,sys
ok=all(os.path.exists(f'build/v2/seg_{x:04d}.mp4.done') for s,a,b in json.load(open('build/rencana_v2.json')) for x in range(a,b,150 if s=='baru' else b-a))
sys.exit(0 if ok else 1)" && echo OK > build/v2/semua.done
