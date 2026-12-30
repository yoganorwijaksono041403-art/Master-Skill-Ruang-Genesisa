cd "$(dirname "$0")"; for s in 4 2 5 1; do [ -f hasil/s$s.selesai ] || bash rend.sh $s > rend$s.log 2>&1; done
