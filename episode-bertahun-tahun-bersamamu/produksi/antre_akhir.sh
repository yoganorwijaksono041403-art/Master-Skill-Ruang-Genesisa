cd "$(dirname "$0")"; until [ -f hasil/s1.selesai ]; do sleep 5; done
for s in 2 3 4 5; do [ -f hasil/s$s.selesai ] || bash rend.sh $s > rend$s.log 2>&1; done
