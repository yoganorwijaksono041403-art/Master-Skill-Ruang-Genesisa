"""RUANG GENESIS — Voice & Audio Sync Engine (PART 8).

Audio voice-over AKTUAL adalah acuan utama penyuntingan:
  VOICE SEGMENT -> TIMECODE -> NARRATIVE MEANING -> VISUAL ACTION -> CAMERA -> EFFECT -> TRANSITION

Provider suara:
  - mbrola / espeak : TTS offline gratis, dibuat per segmen -> batas segmen persis.
  - file            : satu file voice-over (rekaman pengguna / ElevenLabs). Dipecah menjadi
                      segmen naskah dengan deteksi jeda (silence) pada audio nyata.
Durasi tiap shot diturunkan dari durasi audio terukur, bukan tebakan.
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from common import providers, render_cfg

SR = 48000


# ================================================================ I/O
def read_wav_any(path: Path | str, sr: int = SR) -> np.ndarray:
    """Baca audio apa pun (via ffmpeg) -> mono float32 @ sr."""
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32768.0


def write_wav(path: Path | str, data: np.ndarray, sr: int = SR):
    data = np.clip(data, -1, 1)
    if data.ndim == 1:
        data = data[:, None]
    pcm = (data * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def trim_silence(x: np.ndarray, thr: float = 0.012, pad: float = 0.04) -> np.ndarray:
    env = np.abs(x)
    idx = np.where(env > thr)[0]
    if len(idx) == 0:
        return x
    p = int(pad * SR)
    return x[max(0, idx[0] - p): min(len(x), idx[-1] + p)]


# ================================================================ TTS
def tts_espeak(text: str, voice: str, speed: int, pitch: int) -> np.ndarray:
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "v.wav"
        subprocess.run(["espeak-ng", "-v", voice, "-s", str(speed), "-p", str(pitch), "-w", str(wav), text],
                       check=True, capture_output=True)
        return read_wav_any(wav)


def synth_segment(text: str, provider: str) -> np.ndarray:
    return synth_segment_words(text, provider)[0]


def synth_segment_words(text: str, provider: str):
    """-> (suara, kata). kata = [{word, start, end, bunyi}] terukur dari fonem MBROLA, atau None (diselaraskan ke audio)."""
    cfg = providers()["voice"]["providers"][provider]
    if str(cfg.get("voice", "")).startswith("mb-id1"):
        try:
            import fonem
            x, kata, bn = fonem.mbrola(text, cfg["speed"], float(cfg.get("nada", 1.0)), cfg["pitch"])
        except (RuntimeError, OSError, subprocess.CalledProcessError) as e:
            print(f"      [voice] waktu fonem tidak tersedia ({e}); memakai penyelarasan biasa")
        else:
            idx = np.where(np.abs(x) > 0.012)[0]
            i0, i1 = (max(0, idx[0] - int(.04 * SR)), idx[-1] + int(.04 * SR)) if len(idx) else (0, len(x))
            z = x[i0:i1]
            g = lambda t: round(min(max(t - i0 / SR, 0), len(z) / SR), 3)
            ws = [dict(word=w, start=g(a), end=g(b), bunyi=[[g(p), g(q), s, l] for p, q, s, l in bn if a - .001 <= p < b - .001])
                  for w, a, b in kata]
            return z / (np.max(np.abs(z)) or 1) * 0.9, ws
    return _synth_plain(text, provider), None


def _synth_plain(text: str, provider: str) -> np.ndarray:
    cfg = providers()["voice"]["providers"][provider]
    if cfg["type"] != "espeak":
        raise ValueError(f"Provider '{provider}' tidak mensintesis per segmen")
    try:
        x = tts_espeak(text, cfg["voice"], cfg["speed"], cfg["pitch"])
    except subprocess.CalledProcessError:
        fb = providers()["voice"]["providers"]["espeak"]   # fallback otomatis
        x = tts_espeak(text, fb["voice"], fb["speed"], fb["pitch"])
    x = trim_silence(x)
    peak = np.max(np.abs(x)) or 1
    return x / peak * 0.9


# ================================================================ split VO file
def split_by_silence(x: np.ndarray, n: int, min_sil: float = 0.22) -> list[tuple[int, int]]:
    """Bagi satu voice-over menjadi n segmen berdasarkan n-1 jeda terpanjang (urutan dijaga)."""
    hop = int(0.01 * SR)
    frames = len(x) // hop
    rms = np.sqrt(np.mean(x[:frames * hop].reshape(frames, hop) ** 2, axis=1) + 1e-12)
    thr = max(0.008, np.percentile(rms, 30) * 1.5)
    voiced = rms > thr
    idx = np.where(voiced)[0]
    if len(idx) == 0:
        raise ValueError("Voice-over tidak berisi suara")
    first, last = idx[0], idx[-1]
    gaps, i = [], first
    while i <= last:
        if not voiced[i]:
            j = i
            while j <= last and not voiced[j]:
                j += 1
            if (j - i) * 0.01 >= min_sil:
                gaps.append((j - i, i, j))
            i = j
        else:
            i += 1
    if len(gaps) < n - 1:
        raise ValueError(f"Hanya ditemukan {len(gaps)} jeda, butuh {n - 1}. Tambah jeda di rekaman "
                         f"atau gabungkan segmen naskah.")
    chosen = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1])
    bounds, start = [], first
    for _, gs, ge in chosen:
        bounds.append((start * hop, gs * hop))
        start = ge
    bounds.append((start * hop, (last + 1) * hop))
    return bounds


# ================================================================ word timing
def syllables(word: str) -> int:
    w = re.sub(r"[^a-zA-Z]", "", word.lower())
    return max(1, len(re.findall(r"[aiueo]+", w)))


def word_timings(text: str, start: float, dur: float) -> list[dict]:
    """Estimasi waktu kata proporsional suku kata + jeda tanda baca (Bahasa Indonesia)."""
    words = text.split()
    weights = []
    for w in words:
        wt = syllables(w) + 0.35
        if re.search(r"[,;:]$", w):
            wt += 1.2
        elif re.search(r"[.!?…]$", w):
            wt += 1.8
        weights.append(wt)
    total = sum(weights) or 1
    t, out = start, []
    for w, wt in zip(words, weights):
        d = dur * wt / total
        out.append({"word": w, "start": round(t, 3), "end": round(t + d, 3)})
        t += d
    return out


def align_words(text: str, clip: np.ndarray, start: float) -> list[dict]:
    """Waktu kata yang DISELARASKAN ke audio nyata: jeda di dalam rekaman (>= 90 ms) dicocokkan dengan batas
    frasa (tanda baca); di dalam tiap frasa, kata dibagi menurut suku kata pada rentang bersuara.
    Bila jumlah jeda kurang dari batas frasa, kembali ke estimasi suku kata (word_timings)."""
    words = text.split()
    dur = len(clip) / SR
    if len(words) < 2 or dur < 0.4:
        return word_timings(text, start, dur)
    hop = int(0.01 * SR)
    n = len(clip) // hop
    rms = np.sqrt(np.mean(clip[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    thr = max(0.006, np.percentile(rms, 95) * 0.12)
    voiced = rms > thr
    idx = np.where(voiced)[0]
    if len(idx) == 0:
        return word_timings(text, start, dur)
    first, last = idx[0], idx[-1] + 1
    gaps, i = [], first
    while i < last:
        if not voiced[i]:
            j = i
            while j < last and not voiced[j]:
                j += 1
            if (j - i) >= 9:
                gaps.append((j - i, i, j))
            i = j
        else:
            i += 1
    phrases, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[,;:.!?…]$", w):
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)
    if len(phrases) < 2 or len(gaps) < len(phrases) - 1:
        return word_timings(text, start, dur)
    chosen = sorted(sorted(gaps, reverse=True)[:len(phrases) - 1], key=lambda g: g[1])
    spans, s0 = [], first
    for _, gs, ge in chosen:
        spans.append((s0, gs))
        s0 = ge
    spans.append((s0, last))
    out = []
    for ph, (a_, b_) in zip(phrases, spans):
        t0, t1 = a_ * 0.01, b_ * 0.01
        wts = [syllables(w) + 0.35 for w in ph]
        tot = sum(wts)
        t = t0
        for w, wt in zip(ph, wts):
            d = (t1 - t0) * wt / tot
            out.append({"word": w, "start": round(start + t, 3), "end": round(start + t + d, 3)})
            t += d
    return out


# ================================================================ timeline
def build_voice(project: dict, build_dir: Path) -> dict:
    segs = project["segments"]
    vcfg = project.get("project", {}).get("voice", {}) or {}
    provider = vcfg.get("provider") or providers()["voice"]["default"]
    timing = render_cfg()["timing"]
    clips, terukur = [], []
    if provider == "file":
        src = Path(vcfg["file"])
        if not src.is_absolute():
            src = build_dir.parent / src
        if not src.exists():
            raise FileNotFoundError(f"File voice-over tidak ada: {src}")
        x = read_wav_any(src)
        wf_ = vcfg.get("words_file") and build_dir.parent / vcfg["words_file"]
        if wf_ and wf_.exists() and "words" in (json.loads(wf_.read_text()) or [{}])[0]:     # format per segmen [{id, words}]: waktu terukur menang atas deteksi jeda
            return _build_voice_from_words(project, build_dir, x, wf_, timing)
        wf_ = build_dir.parent / "words_sync.json"
        if wf_.exists():                         # batas kalimat dari waktu kata terukur (tidak menebak dari jeda)
            ws_, k_, bounds = json.loads(wf_.read_text()), 0, []
            for s_ in segs:
                n_ = len(s_["text"].split())
                bounds.append((int(ws_[k_]["s"] * SR), int(ws_[k_ + n_ - 1]["e"] * SR)))
                k_ += n_
        else:
            bounds = split_by_silence(x, len(segs))
        if vcfg.get("keep_timing", True):
            return _build_voice_keep_timing(project, build_dir, x, bounds, timing)
        for a, b in bounds:
            clips.append(x[a:b])
    else:
        for s in segs:
            c_, w_ = synth_segment_words(s["text"], provider)
            clips.append(c_)
            terukur.append(w_)

    t = float(timing["lead_in"])
    gap = float(timing["gap_between_segments"])
    voice = np.zeros(int((t + sum(len(c) / SR + gap + 1.5 for c in clips) + timing["tail"] + 2) * SR), np.float32)
    tl = []
    for k_, (s, c) in enumerate(zip(segs, clips)):
        dur = len(c) / SR
        i0 = int(t * SR)
        voice[i0:i0 + len(c)] += c
        tl.append({"id": s["id"], "start": round(t, 3), "end": round(t + dur, 3), "duration": round(dur, 3),
                   "text": s["text"], "meaning": s.get("meaning", ""), "beat": s.get("beat", ""),
                   "words": ([dict(word=w["word"], start=round(t + w["start"], 3), end=round(t + w["end"], 3),
                                  bunyi=[[round(t + p, 3), round(t + q, 3), z_, l_] for p, q, z_, l_ in w["bunyi"]])
                             for w in terukur[k_]] if k_ < len(terukur) and terukur[k_] else align_words(s["text"], c, t))})
        t += dur + gap + float(s.get("pause_after", 0))
    total = t - gap + float(timing["tail"])
    voice = voice[:int(total * SR)]
    _attach_prosody(tl, clips, [gap + float(s.get("pause_after", 0)) for s in segs[:-1]] + [0.0])
    write_wav(build_dir / "voice.wav", voice)
    timeline = {"provider": provider, "sample_rate": SR, "total_duration": round(total, 3), "segments": tl}
    (build_dir / "timeline.json").write_text(json.dumps(timeline, indent=2, ensure_ascii=False))
    return timeline


def _attach_prosody(tl: list[dict], clips: list[np.ndarray], pauses_after: list[float]):
    """Tempelkan analisis prosodi (tempo, intensitas, nada, intonasi, energy_factor, mood) ke tiap segmen."""
    try:
        import voice_analysis as VA
        stats = [VA.analyze_clip(c, s["text"], SR) for c, s in zip(clips, tl)]
        for s, p in zip(tl, VA.characterize(stats, pauses_after)):
            s["prosody"] = p
    except Exception as e:                      # analisis bersifat penunjang: jangan gagalkan produksi
        for s in tl:
            s["prosody"] = {"error": str(e), "energy_factor": 1.0}


def _build_voice_from_words(project: dict, build_dir: Path, x: np.ndarray, words_file: Path, timing) -> dict:
    """Rekaman utuh + berkas waktu kata [{id, words: [{word, start, end}]}] (detik pada rekaman). Teks tiap segmen
    harus sama persis dengan naskah, sehingga subtitle/grafis/SFX memakai waktu ucapan sebenarnya."""
    lead, tail = float(timing["lead_in"]), float(timing["tail"])
    data = {d["id"]: d["words"] for d in json.loads(words_file.read_text())}
    tl, clips = [], []
    for s in project["segments"]:
        ws = data[s["id"]]
        if [w["word"] for w in ws] != s["text"].split():
            raise ValueError(f"{s['id']}: kata pada {words_file.name} berbeda dari naskah")
        a, b = ws[0]["start"], ws[-1]["end"]
        clips.append(x[int(a * SR):int(b * SR)])
        tl.append({"id": s["id"], "start": round(lead + a, 3), "end": round(lead + b, 3), "duration": round(b - a, 3),
                   "text": s["text"], "meaning": s.get("meaning", ""), "beat": s.get("beat", ""),
                   "words": [dict(word=w["word"], start=round(lead + w["start"], 3), end=round(lead + w["end"], 3)) for w in ws]})
    last = tl[-1]["end"]
    total = last + 0.9 + tail
    voice = np.zeros(int(total * SR) + 1, np.float32)
    i0 = int(lead * SR)
    n = min(len(x), len(voice) - i0)
    voice[i0:i0 + n] = x[:n]
    _attach_prosody(tl, clips, [tl[i + 1]["start"] - tl[i]["end"] for i in range(len(tl) - 1)] + [0.0])
    write_wav(build_dir / "voice.wav", voice)
    timeline = {"provider": "file", "keep_timing": True, "sample_rate": SR, "total_duration": round(total, 3), "segments": tl}
    (build_dir / "timeline.json").write_text(json.dumps(timeline, indent=2, ensure_ascii=False))
    return timeline


def _load_word_file(project: dict, build_dir: Path, segs: list):
    """voice.words_file: JSON [{word, start, end}] dalam detik pada file voice-over (urutan = naskah).
    Dibagi per segmen menurut jumlah kata. Tidak cocok dengan naskah -> None (kembali ke penyelarasan otomatis)."""
    vcfg = project.get("project", {}).get("voice", {}) or {}
    wf = vcfg.get("words_file")
    if not wf:
        return None
    p = Path(wf)
    if not p.is_absolute():
        p = build_dir.parent / p
    try:
        ws = json.loads(p.read_text())
    except Exception as e:
        print(f"      [voice] words_file diabaikan: {e}")
        return None
    out, i = [], 0
    for s in segs:
        n = len(s["text"].split())
        part = ws[i:i + n]
        if len(part) != n or [_wnorm(w["word"]) for w in part] != [_wnorm(w) for w in s["text"].split()]:
            print(f"      [voice] words_file tidak cocok dengan naskah di {s['id']} -> penyelarasan otomatis")
            return None
        out.append(part)
        i += n
    return out


def _wnorm(w: str) -> str:
    return re.sub(r"[^\w]", "", w.lower())


def _build_voice_keep_timing(project: dict, build_dir: Path, x: np.ndarray, bounds, timing) -> dict:
    """Voice-over pengguna dipakai UTUH: jeda, tempo, dan napas asli dipertahankan (tidak dipotong lalu diberi
    jeda seragam). Hanya senyap di awal yang dipangkas agar kalimat pertama mulai di lead_in."""
    segs = project["segments"]
    lead = float(timing["lead_in"])
    a0 = bounds[0][0]
    body = x[a0:bounds[-1][1]]
    off = lead - a0 / SR
    tail = float(timing["tail"])
    total = lead + len(body) / SR + float(timing.get("hold_end", 0.0)) + tail    # hold_end: tahan gambar terakhir sebelum end card
    voice = np.zeros(int(total * SR) + 1, np.float32)
    voice[int(lead * SR):int(lead * SR) + len(body)] = body
    exact = _load_word_file(project, build_dir, segs)   # timestamp kata asli (mis. dari ElevenLabs), bila ada
    tl, clips = [], []
    for si, (s, (a, b)) in enumerate(zip(segs, bounds)):
        c = x[a:b]
        clips.append(c)
        st = off + a / SR
        words = ([{"word": w["word"], "start": round(off + float(w["start"]), 3), "end": round(off + float(w["end"]), 3)}
                  for w in exact[si]] if exact else align_words(s["text"], c, st))
        tl.append({"id": s["id"], "start": round(st, 3), "end": round(st + len(c) / SR, 3),
                   "duration": round(len(c) / SR, 3), "text": s["text"], "meaning": s.get("meaning", ""),
                   "beat": s.get("beat", ""), "words": words})
    wf = build_dir.parent / "words_sync.json"     # waktu kata TERUKUR [{w,s,e}] (detik pada berkas suara) -> menggantikan estimasi
    if wf.exists():
        ws, k = json.loads(wf.read_text()), 0
        for s in tl:
            toks = s["text"].split()
            part = ws[k:k + len(toks)]
            if [p["w"] for p in part] != toks:
                raise ValueError(f"words_sync.json tidak cocok dengan naskah pada segmen {s['id']}")
            s["words"] = [{"word": p["w"], "start": round(p["s"] + off, 3), "end": round(p["e"] + off, 3)} for p in part]
            k += len(toks)
    pauses = [(bounds[i + 1][0] - bounds[i][1]) / SR for i in range(len(bounds) - 1)] + [0.0]
    _attach_prosody(tl, clips, pauses)
    write_wav(build_dir / "voice.wav", voice)
    timeline = {"provider": "file", "keep_timing": True, "sample_rate": SR, "total_duration": round(total, 3),
                "segments": tl}
    (build_dir / "timeline.json").write_text(json.dumps(timeline, indent=2, ensure_ascii=False))
    return timeline


# ================================================================ musik & sfx prosedural
def _lowpass(x, k):
    if k <= 1:
        return x
    c = np.cumsum(np.concatenate([np.zeros(k // 2 + 1), x, np.zeros(k)]))   # moving average O(n)
    y = (c[k:] - c[:-k]) / k
    return y[:len(x)].astype(np.float32)


MOODS = {   # akar akor (Hz) per mood
    "dark": [[73.4, 87.3, 110.0], [65.4, 82.4, 98.0], [58.3, 73.4, 87.3], [69.3, 82.4, 103.8]],
    "epic": [[65.4, 98.0, 130.8], [58.3, 87.3, 116.5], [69.3, 103.8, 138.6], [77.8, 98.0, 116.5]],
    "hopeful": [[87.3, 110.0, 130.8], [98.0, 123.5, 146.8], [73.4, 92.5, 110.0], [82.4, 103.8, 123.5]],
    "mystery": [[73.4, 87.3, 103.8], [69.3, 87.3, 98.0], [73.4, 92.5, 103.8], [65.4, 77.8, 98.0]],
    # drama kehidupan: progresi akor yang dikenal telinga + arpeggio petik (seperti piano), tanpa denyut tegang
    "emotional": [[110.0, 130.8, 164.8], [87.3, 110.0, 130.8], [130.8, 164.8, 196.0], [98.0, 123.5, 146.8]],   # Am F C G
    "romantic": [[130.8, 164.8, 196.0], [110.0, 130.8, 164.8], [87.3, 110.0, 130.8], [98.0, 123.5, 146.8]],    # C Am F G
    "uplifting": [[130.8, 164.8, 196.0], [98.0, 123.5, 146.8], [110.0, 130.8, 164.8], [87.3, 110.0, 130.8]],   # C G Am F
    "tense": [[73.4, 87.3, 103.8], [77.8, 92.5, 110.0], [73.4, 87.3, 103.8], [69.3, 82.4, 98.0]],
}
ARPEGGIO_MOODS = ("emotional", "romantic", "uplifting")
CALM_MOODS = ARPEGGIO_MOODS          # tanpa denyut rendah bawaan (pulse) kecuali diminta


def music_bed(total: float, mood: str = "dark", bpm: float = 70, pulse: bool = True) -> np.ndarray:
    n = int(total * SR)
    t = np.arange(n) / SR
    chords = MOODS.get(mood, MOODS["dark"])
    bar = 60 / bpm * 4
    out = np.zeros(n, np.float32)
    for i, ch in enumerate(chords * int(total // (bar * len(chords)) + 2)):
        a, b = int(i * bar * SR), int((i + 1) * bar * SR + SR)
        if a >= n:
            break
        b = min(b, n)
        tt = t[a:b] - t[a]
        env = np.minimum(1, tt / 1.2) * np.minimum(1, np.maximum(0, (b - a) / SR - tt) / 1.0)
        for k, f in enumerate(ch):
            for h, amp in ((1, 1.0), (2, 0.35), (0.5, 0.5)):
                out[a:b] += (np.sin(2 * np.pi * f * h * tt + k) * amp * env * 0.08).astype(np.float32)
    out *= (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * t)).astype(np.float32)
    if mood in ARPEGGIO_MOODS:     # arpeggio petik 1/8 nada: nada akor naik-turun, peluruhan seperti senar/piano
        step = bar / 8
        pattern = (0, 1, 2, 1, 0, 2, 1, 2)
        for i, ch in enumerate(chords * int(total // (bar * len(chords)) + 2)):
            for j, idx in enumerate(pattern):
                t0 = i * bar + j * step
                a = int(t0 * SR)
                if a >= n:
                    break
                ln = min(int(1.6 * SR), n - a)
                tt = np.arange(ln) / SR
                f = ch[idx] * 2
                tone = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 3.0)
                out[a:a + ln] += (tone * 0.05 * np.minimum(1, tt / 0.005)).astype(np.float32)
    if pulse and mood not in CALM_MOODS:   # denyut rendah (tegang, sinematik)
        beat = 60 / bpm
        for bt in np.arange(0, total, beat):
            i0 = int(bt * SR)
            ln = min(int(0.35 * SR), n - i0)
            if ln <= 0:
                continue
            tt = np.arange(ln) / SR
            out[i0:i0 + ln] += (np.sin(2 * np.pi * (55 - 25 * tt) * tt) * np.exp(-tt * 14) * 0.22).astype(np.float32)
    fade = int(min(2.0, total / 4) * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out / (np.max(np.abs(out)) or 1)


def sfx(kind: str, rng=np.random.default_rng(3)) -> np.ndarray:
    if kind == "whoosh":
        d = 0.55
        n = int(d * SR)
        tt = np.linspace(0, 1, n)
        noise = rng.standard_normal(n).astype(np.float32)
        x = _lowpass(noise, 6) * np.sin(np.pi * tt) ** 2
        return (x / np.max(np.abs(x)) * 0.6).astype(np.float32)
    if kind == "impact":
        d = 1.4
        n = int(d * SR)
        tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (60 - 30 * np.minimum(tt, 1)) * tt) * np.exp(-tt * 3.2)
        x += _lowpass(rng.standard_normal(n), 30) * np.exp(-tt * 9) * 0.6
        return (x / np.max(np.abs(x)) * 0.9).astype(np.float32)
    if kind == "riser":
        d = 1.6
        n = int(d * SR)
        tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (200 + 500 * (tt / d) ** 2) * tt) * (tt / d) ** 2 * 0.4
        x += _lowpass(rng.standard_normal(n), 4) * (tt / d) ** 3 * 0.3
        return x.astype(np.float32)
    if kind == "shimmer":
        d = 1.2
        n = int(d * SR)
        tt = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * f * tt) for f in (1318, 1568, 1976, 2637)) * np.exp(-tt * 3) * 0.12
        return x.astype(np.float32)
    return sfx2(kind, rng)


# ---------------------------------------------------------------- pustaka efek suara sinematik (prosedural, bebas lisensi)
def _env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def _bp(x, lo_k, hi_k):
    """Band-pass kasar: lowpass(hi) - lowpass(lo)."""
    return _lowpass(x, hi_k) - _lowpass(x, lo_k)


def sfx2(kind: str, rng=None) -> np.ndarray:
    if kind in ("stone", "paper", "step", "wind"):          # batu jatuh, kertas dibalik, langkah, angin
        r = np.random.default_rng(11)
        d = {"stone": 1.1, "paper": 0.42, "step": 0.22, "wind": 2.4}[kind]
        n = int(d * SR)
        tt = np.arange(n) / SR
        w = r.standard_normal(n).astype(np.float32)
        if kind == "stone":
            y = np.sin(2 * np.pi * (74 * tt - 26 * np.minimum(tt, .35) ** 2)) * np.exp(-tt * 9) + _lowpass(w, 26) * np.exp(-tt * 11) * 2.6
            for t0, g in ((.05, .5), (.13, .32), (.24, .2), (.37, .12)):                      # kerikil susulan
                m = tt >= t0
                y[m] += (_lowpass(w, 7)[m] * np.exp(-(tt[m] - t0) * 42)) * g * 1.8
        elif kind == "paper":
            y = (w - _lowpass(w, 9)) * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt)) * .5
        elif kind == "step":
            y = _lowpass(w, 22) * np.exp(-tt * 34) * 2 + _lowpass(w, 5) * np.exp(-tt * 60) * .4
        else:
            y = _lowpass(_lowpass(w, 40), 24) * np.sin(np.pi * tt / d) ** 2
        return (y / np.max(np.abs(y)) * {"stone": .95, "paper": .35, "step": .4, "wind": .45}[kind]).astype(np.float32)
    rng = rng if rng is not None else np.random.default_rng(7)
    if kind == "creak":                                         # pintu kayu besar: derit engsel + geseran berat
        n = int(1.9 * SR); tt = np.arange(n) / SR
        f = 74 + 34 * np.sin(tt * 2.1) + 9 * np.sin(tt * 13)
        ph = 2 * np.pi * np.cumsum(f) / SR
        saw = sum(np.sin(k * ph) / k ** .8 for k in range(1, 14))
        gate = np.clip(.45 + .55 * np.sin(tt * 31 + 5 * np.sin(tt * 3)), 0, 1)
        rub = _bp(rng.standard_normal(n).astype(np.float32), 24, 260)
        y = (saw * gate * .16 + rub * 2.2) * np.clip(tt / .15, 0, 1) * np.clip((1.9 - tt) / .5, 0, 1)
        return (y / np.abs(y).max() * .6).astype(np.float32)
    if kind == "chain":                                         # rantai & gembok menghantam pintu
        n = int(1.1 * SR); y = np.zeros(n, np.float32)
        for q in range(17):
            m = int(.16 * SR); u = np.arange(m) / SR; f0 = rng.uniform(1500, 4600)
            c = sum(np.sin(2 * np.pi * f0 * r * u) * np.exp(-u * d_) for r, d_ in ((1, 38), (1.51, 55), (2.27, 80)))
            i0 = int(min(.92, abs(rng.normal(.10, .16))) * SR); y[i0:i0 + m] += (c * rng.uniform(.2, 1))[:n - i0]
        u = np.arange(n) / SR; y += 2.4 * np.sin(2 * np.pi * 88 * u) * np.exp(-u * 13)
        return (y / np.abs(y).max() * .7).astype(np.float32)
    if kind == "metal":                                         # logam diletakkan: dentang panjang
        n = int(1.8 * SR); u = np.arange(n) / SR
        y = sum(a_ * np.sin(2 * np.pi * f_ * u + p_) * np.exp(-u * d_) for f_, a_, d_, p_ in
                ((612, 1, 3.4, 0), (1490, .7, 4.6, 1), (2718, .5, 6.5, 2), (4205, .3, 9, .4), (5630, .18, 12, 1.2)))
        y = y + _bp(rng.standard_normal(n).astype(np.float32), 4, 60) * np.exp(-u * 60) * 3
        return (y / np.abs(y).max() * .55).astype(np.float32)
    if kind == "coins":                                         # koin bergemerincing
        n = int(1.0 * SR); y = np.zeros(n, np.float32)
        for q in range(13):
            m = int(.22 * SR); u = np.arange(m) / SR; f0 = rng.uniform(3200, 6800); i0 = int(rng.random() ** 1.4 * .7 * SR)
            y[i0:i0 + m] += ((np.sin(2 * np.pi * f0 * u) + .5 * np.sin(2 * np.pi * f0 * 1.47 * u)) * np.exp(-u * 26) * rng.uniform(.3, 1))[:n - i0]
        return (y / np.abs(y).max() * .5).astype(np.float32)
    if kind == "applause":                                      # tepuk tangan beberapa orang
        n = int(1.9 * SR)
        y = np.zeros(n, np.float32)
        for who in range(5):
            t0, per = rng.random() * 0.2, 0.21 + 0.05 * rng.random()
            while t0 < 1.7:
                m = int(0.045 * SR)
                c = _bp(rng.standard_normal(m).astype(np.float32), 5 + who, 34) * np.exp(-np.arange(m) / SR * 95)
                i0 = int(t0 * SR)
                y[i0:i0 + m] += c * (0.6 + 0.4 * rng.random()) * min(1, (1.8 - t0) / 0.6)
                t0 += per * (0.9 + 0.2 * rng.random())
        return (y / (np.abs(y).max() or 1) * 0.7).astype(np.float32)
    if kind in ("dust", "blowout"):                             # butiran debu runtuh tertiup / lilin padam
        n = int((1.7 if kind == "dust" else 0.9) * SR)
        x = rng.standard_normal(n).astype(np.float32)
        tt = np.arange(n) / SR
        if kind == "dust":
            hiss = _bp(x, 3, 40) * np.clip(tt / 0.25, 0, 1) * np.exp(-tt * 2.1)
            grit = (rng.random(n) > 0.9965) * rng.standard_normal(n) * np.exp(-tt * 1.8)
            y = hiss * 1.1 + _bp(grit.astype(np.float32), 2, 24) * 3.5
        else:
            y = _bp(x, 6, 90) * np.clip(tt / 0.04, 0, 1) * np.exp(-tt * 7)
        return (y / (np.abs(y).max() or 1) * 0.8).astype(np.float32)
    if kind == "boom":                        # dentum sinematik dalam (sub-bass + udara)
        n = int(2.2 * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * (48 - 18 * np.minimum(t, 1.5)) * t) * np.exp(-t * 1.8)
        x += _lowpass(rng.standard_normal(n), 60) * np.exp(-t * 4) * 0.5
        return (x / np.max(np.abs(x)) * 0.9).astype(np.float32)
    if kind == "heartbeat":                   # dua denyut "lub-dub", 1 siklus ±0,9 dtk
        n = int(0.95 * SR); out = np.zeros(n, np.float32)
        for off, amp in ((0.0, 1.0), (0.26, 0.7)):
            i0 = int(off * SR); m = int(0.22 * SR); t = np.arange(m) / SR
            b = np.sin(2 * np.pi * (58 - 20 * t) * t) * np.exp(-t * 22) * amp
            out[i0:i0 + m] += b[:n - i0]
        return (out / np.max(np.abs(out)) * 0.9).astype(np.float32)
    if kind == "phone_buzz":                  # getar ponsel: 2 dengung pendek
        n = int(1.1 * SR); t = np.arange(n) / SR
        gate = (((t % 0.55) < 0.32)).astype(np.float32)
        x = np.sign(np.sin(2 * np.pi * 165 * t)) * 0.5 + np.sin(2 * np.pi * 330 * t) * 0.3
        x = _lowpass(x * gate * (0.8 + 0.2 * np.sin(2 * np.pi * 21 * t)), 3)
        return (x / np.max(np.abs(x)) * 0.55).astype(np.float32)
    if kind == "notif":                       # notifikasi chat: dua nada lembut naik
        n = int(0.6 * SR); out = np.zeros(n, np.float32)
        for off, f in ((0.0, 880.0), (0.11, 1318.5)):
            i0 = int(off * SR); m = n - i0; t = np.arange(m) / SR
            out[i0:] += (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * _env(m, 0.003, 0.12)
        return (out / np.max(np.abs(out)) * 0.5).astype(np.float32)
    if kind == "door":                        # pintu kayu/jeruji besi ditutup: benturan berat + derit + gema
        n = int(1.8 * SR); t = np.arange(n) / SR
        thud = np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t * 7) + _lowpass(rng.standard_normal(n), 25) * np.exp(-t * 12)
        cr_n = int(0.5 * SR)
        creak = np.zeros(n); tc = np.arange(cr_n) / SR
        creak[:cr_n] = np.sin(2 * np.pi * (240 + 80 * np.sin(2 * np.pi * 9 * tc)) * tc) * np.exp(-((tc - 0.25) ** 2) / 0.01) * 0.25
        x = np.roll(thud, int(0.35 * SR)) + creak
        x[:int(0.35 * SR)] = creak[:int(0.35 * SR)]
        for d, a in ((0.12, 0.4), (0.27, 0.2)):
            x += np.roll(x, int(d * SR)) * a
        return (x / np.max(np.abs(x)) * 0.85).astype(np.float32)
    if kind == "pop":                         # elemen grafis muncul
        n = int(0.18 * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * (620 - 1400 * t) * t) * _env(n, 0.002, 0.04)
        return (x * 0.5).astype(np.float32)
    if kind == "tick":                        # butir daftar / poin
        n = int(0.09 * SR)
        x = _bp(rng.standard_normal(n), 12, 2) * _env(n, 0.001, 0.012)
        x += np.sin(2 * np.pi * 1900 * np.arange(n) / SR) * _env(n, 0.001, 0.02) * 0.4
        return (x / np.max(np.abs(x)) * 0.45).astype(np.float32)
    if kind == "glass_crack":                 # retakan: serpih frekuensi tinggi + dentum kecil
        n = int(1.2 * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
        for k in range(14):
            i0 = int((k * 0.018 + rng.random() * 0.01) * SR); m = int(0.08 * SR)
            if i0 + m >= n:
                break
            g = _bp(rng.standard_normal(m), 8, 1) * _env(m, 0.0005, 0.015) * (1 - k / 16)
            out[i0:i0 + m] += g
        out += np.sin(2 * np.pi * 95 * t) * np.exp(-t * 9) * 0.35
        out += _bp(rng.standard_normal(n), 10, 2) * np.exp(-t * 5) * 0.08
        return (out / np.max(np.abs(out)) * 0.7).astype(np.float32)
    if kind == "thunder":                     # guntur jauh bergemuruh
        n = int(3.2 * SR); t = np.arange(n) / SR
        x = _lowpass(rng.standard_normal(n), 140) * (np.minimum(1, t / 0.08) * np.exp(-t * 1.2))
        x += _lowpass(rng.standard_normal(n), 25) * np.exp(-t * 6) * 0.4 * (t < 0.4)
        return (x / np.max(np.abs(x)) * 0.8).astype(np.float32)
    if kind == "swoosh":                      # sapuan halus (judul/caption)
        n = int(0.45 * SR); tt = np.linspace(0, 1, n)
        x = _bp(rng.standard_normal(n), 30, 3) * np.sin(np.pi * tt) ** 3
        return (x / np.max(np.abs(x)) * 0.4).astype(np.float32)
    if kind == "sting":                       # sengat ketegangan (klaster disonan + gesek)
        n = int(1.8 * SR); t = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((233.1, 246.9, 349.2, 370.0)))
        x = x * np.minimum(1, t / 0.02) * np.exp(-t * 1.6) * 0.25
        x += _bp(rng.standard_normal(n), 20, 3) * np.exp(-t * 3) * 0.15
        return (x / np.max(np.abs(x)) * 0.6).astype(np.float32)
    if kind == "clock":                       # detak jam (4 tik)
        n = int(2.0 * SR); out = np.zeros(n, np.float32)
        for k in range(4):
            i0 = int(k * 0.5 * SR); m = int(0.05 * SR)
            out[i0:i0 + m] += (_bp(rng.standard_normal(m), 6, 1) * _env(m, 0.0005, 0.008)).astype(np.float32)
        return (out / np.max(np.abs(out)) * 0.4).astype(np.float32)
    if kind == "beep":                        # monitor jantung
        n = int(0.16 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 988 * t) * np.minimum(1, t / 0.004) * np.minimum(1, (0.16 - t) / 0.03) * 0.3).astype(np.float32)
    if kind == "flatline":                    # monitor jantung berhenti
        n = int(1.9 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 988 * t) * np.minimum(1, t / 0.01) * np.minimum(1, (1.9 - t) / 0.9) * 0.26).astype(np.float32)
    if kind == "step":                        # langkah kaki
        n = int(0.16 * SR); t = np.arange(n) / SR
        x = _lowpass(rng.standard_normal(n), 22) * np.exp(-t * 45) + np.sin(2 * np.pi * 85 * t) * np.exp(-t * 38) * 0.6
        return (x / np.max(np.abs(x)) * 0.45).astype(np.float32)
    if kind == "shutter":                     # kamera pers: klik mekanis + letupan lampu kilat
        n = int(0.75 * SR); t = np.arange(n) / SR; x = np.zeros(n, np.float32)
        for off, amp in ((0.0, 1.0), (0.045, 0.7)):
            i0 = int(off * SR); m = int(0.03 * SR)
            x[i0:i0 + m] += (_bp(rng.standard_normal(m), 9, 1) * _env(m, 0.0004, 0.006) * amp).astype(np.float32)
        x = x / np.max(np.abs(x))
        x += (_lowpass(rng.standard_normal(n), 9) * np.minimum(1, t / 0.004) * np.exp(-t * 9) * 1.6).astype(np.float32)
        return (x / np.max(np.abs(x)) * 0.8).astype(np.float32)
    if kind == "slide":                       # proyektor slide berganti foto
        n = int(0.3 * SR); x = np.zeros(n, np.float32)
        for off, amp, k_ in ((0.0, 0.8, 14), (0.11, 1.0, 20)):
            i0 = int(off * SR); m = int(0.07 * SR); t = np.arange(m) / SR
            x[i0:i0 + m] += (_lowpass(rng.standard_normal(m), k_) * 3 * np.exp(-t * 70) * amp + np.sin(2 * np.pi * 170 * t) * np.exp(-t * 60) * 0.4 * amp).astype(np.float32)
        return (x / np.max(np.abs(x)) * 0.5).astype(np.float32)
    if kind == "marker":                      # goresan spidol
        n = int(0.42 * SR); t = np.linspace(0, 1, n)
        x = _bp(rng.standard_normal(n), 16, 2) * (np.sin(np.pi * t) ** 0.7) * (0.7 + 0.3 * np.sin(t * 60))
        return (x / np.max(np.abs(x)) * 0.32).astype(np.float32)
    if kind == "gavel":                       # palu hakim
        n = int(0.7 * SR); x = np.zeros(n, np.float32)
        for off, amp in ((0.0, 1.0), (0.24, 0.85)):
            i0 = int(off * SR); m = n - i0; t = np.arange(m) / SR
            x[i0:] += ((np.sin(2 * np.pi * 235 * t) + 0.6 * np.sin(2 * np.pi * 410 * t)) * np.exp(-t * 26) * amp + _lowpass(rng.standard_normal(m), 5) * np.exp(-t * 90) * amp).astype(np.float32)
        return (x / np.max(np.abs(x)) * 0.8).astype(np.float32)
    if kind == "type":                        # mesin tik
        n = int(0.7 * SR); x = np.zeros(n, np.float32)
        for q in range(7):
            i0 = int((q * 0.095 + rng.random() * 0.02) * SR); m = int(0.035 * SR)
            if i0 + m < n:
                x[i0:i0 + m] += (_bp(rng.standard_normal(m), 7, 1) * _env(m, 0.0004, 0.007) * (0.7 + 0.3 * rng.random())).astype(np.float32)
        return (x / np.max(np.abs(x)) * 0.42).astype(np.float32)
    if kind == "baby_cry":                    # rekaman assets/audio/bayi_menangis.wav; tanpa berkas -> hening
        fp = Path(__file__).resolve().parents[4] / "assets/audio/bayi_menangis.wav"
        return read_wav_any(fp) if fp.exists() else np.zeros(10, np.float32)
    raise KeyError(kind)


def ambience(kind: str, dur: float, rng=None) -> np.ndarray:
    """Suara latar berulang: room, rain, storm, wind (angin gurun), cave (sumur/penjara batu), palace (aula). Fade 0,4 dtk."""
    rng = rng if rng is not None else np.random.default_rng(11)
    n = max(1, int(dur * SR))
    if kind == "room":
        x = _lowpass(rng.standard_normal(n), 220) * 0.6 + _bp(rng.standard_normal(n), 60, 12) * 0.15
        lvl = 0.05
    elif kind in ("rain", "storm"):
        x = _bp(rng.standard_normal(n), 14, 2) * 0.7 + _lowpass(rng.standard_normal(n), 40) * 0.3
        drops = (rng.random(n) > (0.9993 if kind == "rain" else 0.998)).astype(np.float32)
        x += _lowpass(drops * rng.standard_normal(n) * 8, 3)
        lvl = 0.16 if kind == "rain" else 0.24
    elif kind == "gurun":                                         # angin gurun naik-turun
        g = 0.55 + 0.45 * np.sin(np.arange(n) / SR * 1.1 + 0.6) * np.sin(np.arange(n) / SR * 0.37)
        x = (_bp(rng.standard_normal(n), 90, 24) * 0.8 + _lowpass(rng.standard_normal(n), 260) * 0.7) * g
        lvl = 0.11
    elif kind == "kota":                                          # luar ruang siang: udara + kicau burung jauh
        x = _lowpass(rng.standard_normal(n), 160) * 0.5
        x = x / (np.max(np.abs(x)) or 1) * 0.35
        t = 0.3
        while t < dur - 0.5:
            f0 = rng.uniform(2600, 4200)
            for j in range(int(rng.integers(2, 5))):
                m = int(rng.uniform(0.05, 0.10) * SR); i0 = int((t + j * 0.13) * SR); m = min(m, n - i0)
                if m > 50:
                    k = np.arange(m) / SR
                    x[i0:i0 + m] += (np.sin(2 * np.pi * (f0 * k + rng.uniform(-9000, 9000) * k * k)) * np.sin(np.pi * np.arange(m) / m) ** 2 * rng.uniform(.3, .8)).astype(np.float32)
            t += rng.uniform(0.9, 2.2)
        lvl = 0.075
    elif kind == "malam":                                         # jangkrik malam
        k = np.arange(n) / SR
        x = np.sin(2 * np.pi * 4350 * k) * (np.sin(2 * np.pi * 27 * k) > 0) * (np.sin(2 * np.pi * 1.35 * k) > -0.1) * 0.7
        x = _lowpass(x.astype(np.float32), 5) + _lowpass(rng.standard_normal(n), 200) * 0.6
        lvl = 0.05
    elif kind == "ramai":                                         # gumam orang banyak (tanpa kata)
        x = np.zeros(n, np.float32)
        for j in range(9):
            f0 = rng.uniform(95, 210); k = np.arange(n) / SR
            car = sum(np.sin(2 * np.pi * f0 * h * k + rng.uniform(0, 6)) / h for h in range(1, 9))
            syl = np.clip(np.sin(2 * np.pi * rng.uniform(2.6, 4.4) * k + rng.uniform(0, 6)) + 0.35 * np.sin(2 * np.pi * rng.uniform(.4, .9) * k + rng.uniform(0, 6)), 0, 1)
            x += _bp((car * syl).astype(np.float32), int(rng.integers(30, 60)), 9)
        x = _lowpass(x, 14); lvl = 0.10
    elif kind == "wind":                       # angin gurun: desis pita lebar + hembusan (gust) lambat
        t = np.arange(n) / SR
        gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t + 1.3) * np.sin(2 * np.pi * 0.047 * t + 0.4)
        x = (_bp(rng.standard_normal(n), 30, 4) * 0.6 + _lowpass(rng.standard_normal(n), 90) * 0.4) * gust
        lvl = 0.13
    elif kind == "cave":                       # sumur/penjara batu: dengung rendah + tetes air bergema
        x = _lowpass(rng.standard_normal(n), 300) * 0.8
        for k in range(int(dur / 2.3) + 1):
            i0 = int((0.7 + k * 2.3 + rng.uniform(-0.4, 0.4)) * SR)
            m = int(0.9 * SR)
            if i0 + m >= n:
                break
            tt = np.arange(m) / SR
            f = rng.uniform(900, 1500)
            drip = np.sin(2 * np.pi * (f + 600 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 9)
            for d, a in ((0.0, 1.0), (0.09, 0.45), (0.21, 0.25)):   # gema dinding batu
                j = i0 + int(d * SR)
                x[j:j + m] += (drip * a * 3.0)[:max(0, n - j)]
        lvl = 0.11
    elif kind in ("steps", "steps_crowd"):     # langkah kaki di pasir/batu: hentak rendah + gemerisik
        x = np.zeros(n)
        people = 1 if kind == "steps" else 6
        for pi in range(people):
            t0 = rng.uniform(0, 0.5)
            period = rng.uniform(0.5, 0.62)
            gain = 1.0 if pi == 0 else rng.uniform(0.35, 0.7)
            k = t0
            while k < dur - 0.1:
                i0 = int(k * SR); m = int(0.16 * SR)
                if i0 + m >= n:
                    break
                tt = np.arange(m) / SR
                thud = np.sin(2 * np.pi * (95 - 40 * tt) * tt) * np.exp(-tt * 38)
                grit = _bp(rng.standard_normal(m), 18, 3) * np.exp(-tt * 30) * 0.8
                x[i0:i0 + m] += (thud + grit) * gain * rng.uniform(0.8, 1.1)
                k += period * rng.uniform(0.93, 1.07)
        lvl = 0.12 if kind == "steps" else 0.15
    elif kind == "palace":                     # aula istana luas: udara rendah + gema samar
        x = _lowpass(rng.standard_normal(n), 160) * 0.7 + _bp(rng.standard_normal(n), 25, 6) * 0.12
        lvl = 0.06
    else:
        return np.zeros(n, np.float32)
    x = x / (np.max(np.abs(x)) or 1) * lvl
    f = min(n // 2, int(0.4 * SR))
    if f > 0:
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
    return x.astype(np.float32)


SFX_NAMES = ("whoosh", "impact", "riser", "shimmer", "boom", "heartbeat", "phone_buzz", "notif", "pop", "tick",
             "glass_crack", "thunder", "swoosh", "sting", "clock", "door", "beep", "flatline", "step", "baby_cry", "shutter", "slide", "marker", "gavel", "type")


def mix(build_dir: Path, timeline: dict, project: dict, cues: list[tuple[float, str]]) -> Path:
    voice = read_wav_any(build_dir / "voice.wav")
    total = len(voice) / SR
    mcfg = project.get("project", {}).get("music", {}) or {}
    scfg = project.get("project", {}).get("sfx", {}) or {}
    # ducking: musik & efek turun saat narasi berbicara (narasi selalu terdengar jelas)
    env = _lowpass(np.abs(voice), int(0.25 * SR))
    env = np.clip(env / (np.max(env) or 1) * 3, 0, 1)
    if mcfg.get("enabled", True) and mcfg.get("mood") != "none":
        music = music_bed(total, mcfg.get("mood", "dark"), mcfg.get("bpm", 70), mcfg.get("pulse", True))[:len(voice)]
        bed = music * float(mcfg.get("volume", 0.22)) * (1 - 0.55 * env)
    else:
        bed = np.zeros_like(voice)
    fx = np.zeros_like(voice)
    fvol = float(scfg.get("volume", 1.0))
    for cue in cues:                                   # (t, kind) atau (t, kind, gain) atau (t0, "amb:<jenis>", gain, dur)
        t, kind = cue[0], cue[1]
        gain = float(cue[2]) if len(cue) > 2 else 1.0
        if kind.startswith("amb:"):
            s = ambience(kind[4:], float(cue[3]))
        else:
            s = sfx(kind)
        i0 = max(0, int(t * SR))
        ln = min(len(s), len(fx) - i0)
        if ln > 0:
            fx[i0:i0 + ln] += s[:ln] * 0.35 * gain * fvol
    fx = fx * (1 - 0.35 * env)
    vrms = np.sqrt(np.mean(voice[voice != 0] ** 2)) if np.any(voice) else 0.1
    voice_n = voice * (0.16 / max(vrms, 1e-4))   # ~ -16 dBFS RMS
    out = voice_n + bed + fx
    peak = np.max(np.abs(out)) or 1
    if peak > 0.95:
        out = out / peak * 0.95
    stereo = np.stack([out, out], axis=1)
    p = build_dir / "mix.wav"
    write_wav(p, stereo)
    return p
