"""SUARA mode film -> suara/<adegan>/<ii>.wav + kata.json (waktu tiap kata DAN tiap bunyi, relatif terhadap awal kalimat).

Mesin per tokoh (film.yaml: tokoh.<k>.suara.mesin):
  berkas      rekaman jadi (ElevenLabs / suara pengguna) di rekaman/<adegan>/<ii>.wav|mp3; paling diutamakan
  supertonic  TTS lokal gratis (Supertonic 3 lewat sherpa-onnx); perlu model, lihat references/film-mode.md
  mbrola      TTS lokal gratis (espeak-ng + MBROLA id1); waktu tiap fonem diambil langsung dari mesin suara = lip-sync paling tepat
Waktu kata untuk berkas/supertonic: rekaman/<adegan>/<ii>.json ([[kata, mulai, selesai], ..], mis. dari ElevenLabs) -> penyelaras CTC
(bila RG_ASR menunjuk model) -> perkiraan suku kata di dalam ucapan (paling lemah; dilaporkan).
"""
import json, os, re, subprocess, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
from jalur import P
import naskah as N
from fonem import mbrola

SR = 48000
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
def baca(f):
    with tempfile.TemporaryDirectory() as d: ff("-i", f, "-ar", SR, "-ac", 1, Path(d) / "a.wav"); return sf.read(Path(d) / "a.wav", dtype="float32")[0]


_T = {}
def supertonic(teks, sid=0, laju=1.0, seed=100):
    d = Path(os.environ.get("RG_SUPERTONIC", "/opt/rg-supertonic"))
    if not (d / "vocoder.int8.onnx").exists(): raise SystemExit("model Supertonic tidak ada: set RG_SUPERTONIC (lihat references/film-mode.md)")
    import sherpa_onnx as S
    if "m" not in _T:
        m = S.OfflineTtsSupertonicModelConfig(duration_predictor=str(d / "duration_predictor.int8.onnx"), text_encoder=str(d / "text_encoder.int8.onnx"), vector_estimator=str(d / "vector_estimator.int8.onnx"), vocoder=str(d / "vocoder.int8.onnx"), tts_json=str(d / "tts.json"), unicode_indexer=str(d / "unicode_indexer.bin"), voice_style=str(d / "voice.bin"))
        _T["m"] = S.OfflineTts(S.OfflineTtsConfig(model=S.OfflineTtsModelConfig(supertonic=m, num_threads=4)))
    g = S.GenerationConfig(); g.sid = int(sid); g.speed = float(laju); g.num_steps = 12; g.extra = {"lang": "id", "seed": str(seed)}; a = _T["m"].generate(teks, g); y = np.array(a.samples, np.float32)
    with tempfile.TemporaryDirectory() as q: sf.write(f"{q}/a.wav", y, a.sample_rate); return baca(f"{q}/a.wav")


def selaraskan(y, teks, bantu=None):
    """-> ([[kata,a,b]], cara)"""
    if bantu and bantu.exists(): return json.loads(bantu.read_text()), "waktu dari penyedia suara"
    if os.environ.get("RG_ASR"):
        from scipy.signal import resample_poly
        import selaras_ctc; w, _ = selaras_ctc.selaras(resample_poly(y, 1, SR // 16000).astype(np.float32), teks); return [[a, max(0, round(b, 3)), round(c, 3)] for a, b, c in w], "CTC"
    r = np.abs(y); i = np.where(np.convolve(r, np.ones(480) / 480, "same") > .02 * r.max())[0]; a, b = i[0] / SR, i[-1] / SR; w = teks.split(); d = np.array([.055 + .152 * N.suku(k) + (.2 if k[-1] in ".?!,;" else 0) for k in w]); c = a + np.r_[0, np.cumsum(d)] / d.sum() * (b - a)
    return [[k, round(float(c[j]), 3), round(float(c[j + 1] - (.2 * (b - a) / d.sum() if k[-1] in ".?!,;" and j < len(w) - 1 else 0)), 3)] for j, k in enumerate(w)], "PERKIRAAN suku kata"


def rata(y, kata, bunyi=None, target=-19.0):
    """pangkas hening tepi, samakan kekerasan antarkalimat, pudarkan ujung; waktu ikut digeser"""
    h = SR // 200; r = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)); p = np.percentile(r, 95); e = np.where(r > p * .05)[0]; a = max(0, e[0] / 200 - .03); b = min(len(y) / SR, e[-1] / 200 + .09); z = y[int(a * SR):int(b * SR)].copy()
    ak = r[r > p * .06]; z *= 10 ** (target / 20) / np.sqrt((ak ** 2).mean()); n = min(480, len(z) // 4); z[:n] *= np.linspace(0, 1, n); z[-n:] *= np.linspace(1, 0, n); L = len(z) / SR; c = lambda t: round(float(np.clip(t - a, 0, L)), 3)
    return np.clip(z, -.98, .98), [[w, c(u), max(c(v), c(u) + .03)] for w, u, v in kata], [[c(u), c(v), s, l] for u, v, s, l in bunyi] if bunyi else None


def buat(film, ulang=False):
    for n, ad in enumerate(film["adegan"]):
        id_ = str(ad.get("id", n + 1)); out = P / "suara" / id_; out.mkdir(parents=True, exist_ok=True); J = []; f = out / "kata.json"; lama = json.loads(f.read_text()) if f.exists() and not ulang else []
        for i, q in enumerate(ad.get("dialog") or []):
            v = (film["tokoh"].get(q["s"]) or {}).get("suara") or {}; kunci = json.dumps([q["t"], v], sort_keys=True)
            rek = next((r for e in ("wav", "mp3", "m4a") if (r := P / "rekaman" / id_ / f"{i:02d}.{e}").exists()), None)
            if i < len(lama) and lama[i].get("kunci") == kunci and (out / f"{i:02d}.wav").exists() and not rek: J.append(lama[i]); continue
            m = "berkas" if rek else v.get("mesin", "mbrola"); bn = None
            if m == "berkas":
                if not rek: raise SystemExit(f"rekaman/{id_}/{i:02d}.wav belum ada untuk: {q['s']}: {q['t']}")
                y = baca(rek); k, cara = selaraskan(y, q["t"], rek.with_suffix(".json"))
            elif m == "supertonic": y = supertonic(q["t"], v.get("sid", 0), v.get("laju", 1.0)); k, cara = selaraskan(y, q["t"])
            elif m == "mbrola": y, k, bn = mbrola(q["t"], int(v.get("laju", 150)), float(v.get("nada", 1.0))); cara = "fonem MBROLA"
            else: raise SystemExit(f"mesin suara '{m}' tidak dikenal")
            y, k, bn = rata(y, k, bn); sf.write(out / f"{i:02d}.wav", y, SR, subtype="PCM_24"); J.append(dict(kata=k, bunyi=bn, durasi=round(len(y) / SR, 3), mesin=m, cara=cara, kunci=kunci)); print(f"[suara] {id_}/{i:02d} {m} {len(y) / SR:.2f} dtk, {cara}", flush=True)
        f.write_text(json.dumps(J, ensure_ascii=False))
