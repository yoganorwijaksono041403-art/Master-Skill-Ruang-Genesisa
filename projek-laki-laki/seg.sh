cd /home/user/RG/projects/laki-laki
for i in $(seq 0 20); do f=build/seg/$(printf %02d $i).mp4; [ -f $f ] && continue
timeout 240 python3 edit.py --range $((i*5)):$((i*5+5)) --out build/seg/tmp.mp4 > build/seg/log 2>&1 && mv build/seg/tmp.mp4 $f || { sleep 3; timeout 300 python3 edit.py -j 2 --range $((i*5)):$((i*5+5)) --out build/seg/tmp.mp4 && mv build/seg/tmp.mp4 $f; }; done; echo OK > build/seg/DONE
