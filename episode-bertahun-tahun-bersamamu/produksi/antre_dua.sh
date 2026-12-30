cd "$(dirname "$0")"; . /tmp/claude-0/s/577664983466/scratchpad/v/bin/activate; while pgrep -f antre_akhir.sh >/dev/null; do sleep 5; done
python ulang2.py > ulang2.log; bash rend.sh 2 > rend2.log 2>&1; echo ok > SELESAI_ULANG2
