cd "$(dirname "$0")"; for s in 2 3 4 5 1; do [ -f hasil/s$s.selesai ] || bash rend.sh $s > rend$s.log 2>&1; done
