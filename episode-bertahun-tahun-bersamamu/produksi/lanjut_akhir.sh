# render ulang shot yang diperbaiki, lalu rakit sampai film final
cd "$(dirname "$0")"; . /tmp/claude-0/s/577664983466/scratchpad/v/bin/activate
mkdir -p hasil/bingkai_lama; python - <<'P'
import subprocess, json, os, shutil
for s, ks in (("2", (18, 20, 22)), ("4", (27, 29)), ("5", None)):
    r = json.loads(subprocess.run(["python", "-c", f"import sys,json;sys.argv=['x','{s}'];import adegan as S;print(json.dumps([[q[0] for q in S.SH]+[S.END],int(S.END*30)]))"], capture_output=True, text=True).stdout.splitlines()[-1]); T, n = r
    f = range(n) if ks is None else sorted({k for i in ks for k in range(int(T[i] * 30) - 2, min(n, int(T[i + 1] * 30) + 3))}); d = f"hasil/bingkai_lama/s{s}"; os.makedirs(d, exist_ok=True)
    for k in f:
        p = f"hasil/s{s}/{k:05d}.jpg"
        if os.path.exists(p) and not os.path.exists(f"{d}/{k:05d}.jpg"): shutil.move(p, d)
    print(s, len(f))
P
for s in 2 4 5; do bash rend.sh $s; done
for s in 2 4 5; do python cek_gerak.py $s; python audio_film.py $s; bash rakit.sh $s; done
python film_utuh.py && python master_audio.py && python cek_sinkron.py hasil/film_final.mp4
O=hasil/RUANG-GENESIS-Bertahun-Tahun-Bersamamu; ffmpeg -v error -y -i hasil/film_final.mp4 -c:v libx264 -preset slow -crf 25 -pix_fmt yuv420p -c:a copy -movflags +faststart $O.mp4; cp hasil/film.srt $O.srt; ls -la $O.*; ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv=p=0 $O.mp4
for s in 2 4 5; do python lembar_shot.py $s /tmp/claude-0/s/577664983466/scratchpad/cek/shot$s.png; done
