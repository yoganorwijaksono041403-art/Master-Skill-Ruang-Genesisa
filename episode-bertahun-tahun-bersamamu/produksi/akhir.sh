# tunggu semua scene lengkap, rakit, periksa, gabungkan
cd "$(dirname "$0")"; . /tmp/claude-0/s/577664983466/scratchpad/v/bin/activate
until [ -f hasil/s2.selesai ] && [ -f hasil/s3.selesai ] && [ -f hasil/s4.selesai ] && [ -f hasil/s5.selesai ] && [ -f hasil/s1.selesai ]; do pgrep -f antre_akhir.sh >/dev/null || { sleep 15; [ -f hasil/s1.selesai ] || { echo ANTREAN BERHENTI; exit 1; }; }; sleep 10; done
cat hasil/s?.selesai; for s in 1 2 3 4 5; do python audio_film.py $s; done; for s in 1 2 3 4 5; do bash rakit.sh $s; done; for s in 1 2 3 4 5; do python cek_gerak.py $s; done; python film_utuh.py; ls -la hasil/film.mp4 hasil/film.srt
