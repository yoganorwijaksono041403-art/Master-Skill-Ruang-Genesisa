cd /home/user/RG/projects/umur20; mkdir -p build/e4; N=$(python3 -c "import ep1;print(int(ep1.TAIL*30))" | tail -1)
for a in $(seq 0 240 $((N-1))); do f=build/e4/$(printf %05d $a).mp4; [ -f $f ] && continue; b=$((a+240)); s=$(date +%s); python3 ep1.py --out build/e4/tmp.mp4 --seg $a $b -j 4 2>build/e4/err.txt && mv build/e4/tmp.mp4 $f && echo "$a $(( $(date +%s)-s ))s"; done; echo SELESAI
