# render final: rend.sh <scene>; potongan 120 frame, 4 proses, bisa dilanjutkan; gagal -> diulang hingga 3x
cd "$(dirname "$0")"; . /tmp/claude-0/s/577664983466/scratchpad/v/bin/activate; export S=$1 OMP_NUM_THREADS=1 OPENCV_NUM_THREADS=1 MALLOC_ARENA_MAX=2; mkdir -p hasil/s$S
N=$(python -c "import sys;sys.argv=['x','$S'];import $([ $S = 1 ] && echo scene1 || echo adegan) as M;print(int(M.END*30))" | tail -1)
for r in 1 2 3; do seq 0 120 $((N-1)) | xargs -P4 -I{} sh -c 'if [ $S = 1 ]; then python scene1.py render {} $(({}+120)); else python adegan.py $S render {} $(({}+120)); fi >> r$S.txt 2>&1'; [ $(ls hasil/s$S | grep -c "^[0-9]*.jpg") = $N ] && break; done
echo "SELESAI scene $S: $(ls hasil/s$S | grep -c "^[0-9]*.jpg") dari $N frame" | tee hasil/s$S.selesai
