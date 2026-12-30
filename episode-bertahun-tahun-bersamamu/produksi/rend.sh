# render final satu scene, 4 proses berselang: rend.sh <scene>
cd "$(dirname "$0")"; . /tmp/claude-0/s/577664983466/scratchpad/v/bin/activate; export OMP_NUM_THREADS=1 OPENCV_NUM_THREADS=1
for k in 0 1 2 3; do if [ $1 = 1 ]; then python scene1.py render $k 99999 4; else python adegan.py $1 render $k 99999 4; fi > r$1_$k.txt 2>&1 & done; wait; echo "scene $1: $(ls hasil/s$1 | wc -l) frame"; grep -hE "Error" r$1_*.txt
