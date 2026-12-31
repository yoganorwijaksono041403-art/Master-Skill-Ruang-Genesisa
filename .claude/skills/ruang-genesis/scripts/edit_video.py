"""RUANG GENESIS — Alat pascaproduksi (ffmpeg, gratis & offline).

  python3 scripts/edit_video.py srt projects/<id>/build/timeline.json renders/<id>.srt
  python3 scripts/edit_video.py reformat renders/<id>.mp4 horizontal renders/<id>_16x9.mp4
  python3 scripts/edit_video.py concat renders/ep1.mp4 renders/ep2.mp4 -o renders/serial.mp4
  python3 scripts/edit_video.py trim renders/<id>.mp4 2.0 12.5 renders/<id>_klip.mp4
  python3 scripts/edit_video.py thumbnail renders/<id>.mp4 renders/<id>_thumb.jpg --t 1.2
  python3 scripts/edit_video.py normalize renders/<id>.mp4

Reformat TIDAK meregangkan gambar: video asli diletakkan utuh di tengah di atas versi dirinya yang
diperbesar + blur (aman untuk 9:16 -> 16:9 / 1:1). Untuk komposisi terbaik per format, render ulang proyek
dengan project.format yang sesuai (lingkungan Blender punya kamera per format).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import frame_size, render_cfg  # noqa: E402


def _run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg gagal: {' '.join(cmd[:6])} …\n{r.stderr[-1200:]}")
    return r


def _enc():
    rc = render_cfg()
    return ["-c:v", rc["video_codec"], "-preset", rc["preset"], "-crf", str(rc["crf"]), "-pix_fmt", rc["pixel_format"],
            "-c:a", rc["audio_codec"], "-b:a", rc["audio_bitrate"], "-ar", str(rc["audio_sample_rate"]),
            "-movflags", "+faststart"]


def _ts(t: float) -> str:
    h, rem = divmod(max(0.0, t), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}".replace(",1000", ",999")


def export_srt(timeline_json: Path, out: Path, max_words: int | None = None) -> Path:
    """Subtitle .srt dari timeline suara TERUKUR (waktu kata), dipecah per N kata seperti subtitle di video."""
    tl = json.loads(Path(timeline_json).read_text())
    n = max_words or int(render_cfg()["subtitle"].get("max_words_per_line", 4))
    cues = []
    for seg in tl["segments"]:
        cur = []
        for w in seg["words"]:
            cur.append(w)
            if len(cur) >= n or w["word"][-1] in ".,!?;:":
                cues.append(cur)
                cur = []
        if cur:
            cues.append(cur)
    lines = []
    for i, c in enumerate(cues, 1):
        end = c[-1]["end"] + 0.1
        if i < len(cues):
            end = min(end, cues[i][0]["start"] - 0.001)       # tanpa tumpang-tindih antar-cue
        lines += [str(i), f"{_ts(c[0]['start'])} --> {_ts(end)}", " ".join(w["word"] for w in c), ""]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text("\n".join(lines), encoding="utf-8")
    return Path(out)


def reformat(video: Path, fmt: str, out: Path) -> Path:
    W, H = frame_size(fmt)
    flt = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,eq=brightness=-0.12[bg];"
           f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v]")
    _run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-filter_complex", flt, "-map", "[v]", "-map", "0:a?"]
         + _enc() + [str(out)])
    return Path(out)


def concat(videos: list[Path], out: Path) -> Path:
    """Gabung beberapa video (format sama) — re-encode agar aman lintas sumber."""
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        for v in videos:
            f.write(f"file '{Path(v).resolve()}'\n")
        lst = f.name
    _run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst] + _enc() + [str(out)])
    return Path(out)


def trim(video: Path, start: float, end: float, out: Path) -> Path:
    _run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(video)] + _enc() + [str(out)])
    return Path(out)


def thumbnail(video: Path, out: Path, t: float = 1.0) -> Path:
    _run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", "-q:v", "3", str(out)])
    return Path(out)


def normalize_audio(video: Path, out: Path | None = None) -> Path:
    """Normalisasi loudness platform (-14 LUFS, puncak -1.5 dBTP) tanpa encode ulang gambar."""
    out = Path(out or video)
    tmp = out.with_suffix(".norm.mp4")
    rc = render_cfg()
    _run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=192000,alimiter=limit=0.78:attack=4:release=60:level=false,aresample=48000",
          "-c:a", rc["audio_codec"], "-b:a", rc["audio_bitrate"], "-ar", str(rc["audio_sample_rate"]),
          "-movflags", "+faststart", str(tmp)])
    tmp.replace(out)
    return out


def main():
    ap = argparse.ArgumentParser(description="RUANG GENESIS — pascaproduksi")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("srt"); p.add_argument("timeline"); p.add_argument("out")
    p = sub.add_parser("reformat"); p.add_argument("video"); p.add_argument("format", choices=["vertical", "horizontal", "square"]); p.add_argument("out")
    p = sub.add_parser("concat"); p.add_argument("videos", nargs="+"); p.add_argument("-o", "--out", required=True)
    p = sub.add_parser("trim"); p.add_argument("video"); p.add_argument("start", type=float); p.add_argument("end", type=float); p.add_argument("out")
    p = sub.add_parser("thumbnail"); p.add_argument("video"); p.add_argument("out"); p.add_argument("--t", type=float, default=1.0)
    p = sub.add_parser("normalize"); p.add_argument("video"); p.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.cmd == "srt":
        r = export_srt(Path(a.timeline), Path(a.out))
    elif a.cmd == "reformat":
        r = reformat(Path(a.video), a.format, Path(a.out))
    elif a.cmd == "concat":
        r = concat([Path(v) for v in a.videos], Path(a.out))
    elif a.cmd == "trim":
        r = trim(Path(a.video), a.start, a.end, Path(a.out))
    elif a.cmd == "thumbnail":
        r = thumbnail(Path(a.video), Path(a.out), a.t)
    else:
        r = normalize_audio(Path(a.video), Path(a.out) if a.out else None)
    print(r)


if __name__ == "__main__":
    main()
