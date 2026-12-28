cd /home/user/RG/projects/umur20; mkdir -p build/e2; N=$(python3 -c "import ep1;print(int(ep1.TAIL*30))" | tail -1)
for a in $(seq 0 240 $((N-1))); do f=build/e2/$(printf %05d $a).mp4; [ -f $f ] && continue; b=$((a+240)); s=$(date +%s); python3 ep1.py --out build/e2/tmp.mp4 --seg $a $b -j 4 2>build/e2/err.txt && mv build/e2/tmp.mp4 $f && echo "$a $(( $(date +%s)-s ))s"; done; echo SELESAI
