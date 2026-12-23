"""RUANG GENESIS — Analisis prosodi voice-over (tempo, intensitas, nada, intonasi, jeda).

Suara pengguna adalah fondasi produksi: setiap segmen narasi diukur dari audio NYATA, lalu hasilnya dipakai
untuk menakar gerak karakter (render_video.scene_energy), memberi petunjuk ekspresi (auto_project.py), dan
dicatat di build/timeline.json -> segments[].prosody.

    python3 scripts/voice_analysis.py voice.wav --text naskah.txt      # laporan per kalimat (tanpa render)

Semua offline (NumPy). Nada (F0) diperkirakan dengan autokorelasi ternormalisasi per jendela 40 ms pada
bagian bersuara (70–400 Hz). Angka relatif dibandingkan rata-rata seluruh narasi, sehingga hasilnya tidak
bergantung pada jenis mikrofon atau warna suara.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

SR = 48000
_ASR = 16000          # analisis nada di 16 kHz (cukup untuk F0, jauh lebih cepat)


def syllables(text: str) -> int:
    return sum(max(1, len(re.findall(r"[aiueo]+", re.sub(r"[^a-z]", "", w.lower())))) for w in text.split()) or 1


def _frames(x: np.ndarray, sr: int, win: float, hop: float):
    w, h = int(win * sr), int(hop * sr)
    n = max(0, 1 + (len(x) - w) // h)
    if n == 0:
        return np.zeros((0, w), np.float32)
    idx = np.arange(w)[None, :] + h * np.arange(n)[:, None]
    return x[idx]


def pitch_track(x: np.ndarray, sr: int = SR) -> np.ndarray:
    """F0 (Hz) per 20 ms; 0 untuk bagian tak bersuara."""
    if sr != _ASR:
        n = int(len(x) * _ASR / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32) if n > 0 else x
    fr = _frames(x, _ASR, 0.04, 0.02)
    if len(fr) == 0:
        return np.zeros(0)
    rms = np.sqrt((fr ** 2).mean(1) + 1e-12)
    gate = max(0.006, np.percentile(rms, 60) * 0.35)
    lo, hi = int(_ASR / 400), int(_ASR / 70)
    out = np.zeros(len(fr))
    win = np.hanning(fr.shape[1]).astype(np.float32)
    for i, f in enumerate(fr):
        if rms[i] < gate:
            continue
        f = (f - f.mean()) * win
        spec = np.fft.rfft(f, 2 * len(f))
        ac = np.fft.irfft(spec * np.conj(spec))[: len(f)]
        if ac[0] <= 0:
            continue
        ac = ac / ac[0]
        seg = ac[lo:hi]
        k = int(np.argmax(seg))
        if seg[k] > 0.35:
            out[i] = _ASR / (lo + k)
    # buang loncatan oktaf terisolasi (median 5 titik)
    v = out.copy()
    for i in range(2, len(out) - 2):
        if out[i] > 0:
            nb = out[i - 2:i + 3]
            nb = nb[nb > 0]
            if len(nb) >= 3:
                v[i] = float(np.median(nb))
    return v


def _semitones(a, b):
    return 12 * math.log2(max(a, 1e-6) / max(b, 1e-6))


def analyze_clip(clip: np.ndarray, text: str, sr: int = SR) -> dict:
    """Ukuran mentah satu segmen."""
    dur = max(len(clip) / sr, 1e-3)
    fr = _frames(clip, sr, 0.03, 0.01)
    rms = np.sqrt((fr ** 2).mean(1) + 1e-12) if len(fr) else np.array([1e-6])
    voiced = rms > max(0.006, np.percentile(rms, 95) * 0.12)
    speech_t = max(voiced.sum() * 0.01, 0.05)
    loud = 20 * math.log10(float(np.sqrt(np.mean(rms[voiced] ** 2))) + 1e-9) if voiced.any() else -60.0
    f0 = pitch_track(clip, sr)
    f0v = f0[f0 > 0]
    med = float(np.median(f0v)) if len(f0v) >= 5 else 0.0
    rng = _semitones(np.percentile(f0v, 90), np.percentile(f0v, 10)) if len(f0v) >= 8 else 0.0
    end_slope = 0.0
    if len(f0v) >= 12:
        k = max(4, len(f0v) // 4)
        end_slope = _semitones(np.median(f0v[-k:]), np.median(f0v[:-k]))
    # jeda internal >= 150 ms
    pauses, run = 0, 0
    for v in voiced:
        run = run + 1 if not v else 0
        if run == 15:
            pauses += 1
    return dict(duration=round(dur, 3), syl_per_sec=round(syllables(text) / speech_t, 2),
                words_per_sec=round(len(text.split()) / dur, 2), loudness_db=round(loud, 2),
                pitch_hz=round(med, 1), pitch_range_st=round(rng, 2), end_slope_st=round(end_slope, 2),
                internal_pauses=pauses)


def characterize(stats: list[dict], pauses_after: list[float] | None = None) -> list[dict]:
    """Bandingkan tiap segmen dengan rata-rata narasi -> label tempo/intensitas/intonasi, energy_factor, emosi."""
    if not stats:
        return []
    sps = np.array([s["syl_per_sec"] for s in stats])
    ld = np.array([s["loudness_db"] for s in stats])
    ph = np.array([s["pitch_hz"] if s["pitch_hz"] > 0 else np.nan for s in stats])
    pr = np.array([s["pitch_range_st"] for s in stats])
    m_sps, m_ld = float(np.median(sps)), float(np.median(ld))
    m_ph = float(np.nanmedian(ph)) if np.any(~np.isnan(ph)) else 0.0
    m_pr = float(np.median(pr)) or 1.0
    out = []
    for i, s in enumerate(stats):
        z_tempo = (s["syl_per_sec"] - m_sps) / max(m_sps * 0.15, 0.3)
        z_loud = (s["loudness_db"] - m_ld) / 3.0
        z_pitch = _semitones(s["pitch_hz"], m_ph) / 2.0 if s["pitch_hz"] > 0 and m_ph > 0 else 0.0
        z_range = (s["pitch_range_st"] - m_pr) / max(m_pr * 0.4, 1.0)
        arousal = float(np.tanh(0.35 * z_tempo + 0.35 * z_loud + 0.2 * z_pitch + 0.25 * z_range))
        tempo = "cepat" if z_tempo > 0.8 else ("lambat" if z_tempo < -0.8 else "sedang")
        inten = "kuat" if z_loud > 0.8 else ("lembut" if z_loud < -0.8 else "normal")
        if s["end_slope_st"] > 2.0:
            inton = "naik"
        elif s["pitch_range_st"] < max(2.5, m_pr * 0.55):
            inton = "datar"
        elif s["end_slope_st"] < -2.0:
            inton = "turun"
        else:
            inton = "hidup"
        pa = (pauses_after or [0.0] * len(stats))[i]
        if arousal > 0.45:
            mood = "tegas" if inten == "kuat" else "bersemangat"
        elif arousal < -0.45:
            mood = "khidmat" if inton in ("datar", "turun") else "tenang"
        elif inton == "naik":
            mood = "bertanya"
        else:
            mood = "netral"
        out.append(dict(s, tempo=tempo, intensity=inten, intonation=inton, arousal=round(arousal, 3),
                        pause_after=round(pa, 3), mood=mood,
                        energy_factor=round(float(np.clip(1.0 + 0.28 * arousal, 0.75, 1.28)), 3)))
    return out


# petunjuk ekspresi & aksi dari suasana suara (dipakai auto_project.py bila teks tidak memberi petunjuk kuat)
MOOD_HINTS = {
    "tegas": dict(expression="yakin", action="menunjuk"),
    "bersemangat": dict(expression="menyala", action="explain"),
    "khidmat": dict(expression="renung", action="merenung"),
    "tenang": dict(expression="tenang", action="talk"),
    "bertanya": dict(expression="berpikir", action="think"),
    "netral": dict(expression="serius", action="talk"),
}


def main():
    import audio_sync as A
    ap = argparse.ArgumentParser(description="Analisis prosodi voice-over per kalimat")
    ap.add_argument("audio")
    ap.add_argument("--text", required=True, help="file naskah (satu kalimat/segmen per baris) atau teks langsung")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    p = Path(a.text)
    txt = p.read_text(encoding="utf-8") if p.exists() else a.text
    from auto_project import split_segments
    segs = split_segments(txt)
    x = A.read_wav_any(a.audio)
    bounds = A.split_by_silence(x, len(segs))
    stats = [analyze_clip(x[b0:b1], s) for (b0, b1), s in zip(bounds, segs)]
    pa = [(bounds[i + 1][0] - bounds[i][1]) / SR for i in range(len(bounds) - 1)] + [0.0]
    res = characterize(stats, pa)
    for s, r in zip(segs, res):
        print(f"{r['duration']:5.2f}s {r['tempo']:6s} {r['intensity']:6s} {r['intonation']:5s} "
              f"{r['mood']:11s} x{r['energy_factor']:.2f} | {s[:60]}")
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
