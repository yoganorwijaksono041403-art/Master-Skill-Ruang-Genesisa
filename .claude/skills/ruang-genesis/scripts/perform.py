"""RUANG GENESIS — Mesin performa dari suara (voice-driven performance).

Gerak tubuh pembicara DIDORONG oleh naskah + waktu kata terukur + amplitudo audio, bukan pola acak:
  - setiap kata yang ditekankan memicu gestur yang memuncak tepat saat kata diucapkan
    (persiapan ±0,22 dtk sebelumnya, pukulan kecil + overshoot, lalu ditahan),
  - gestur dipilih dari MAKNA kata (aku/kita -> dada, kamu -> telapak ke penonton, tidak -> menggeleng tangan,
    semua/besar -> lengan terbuka, angka/pertama -> jari terangkat, tapi/padahal -> pindah sisi,
    tanya -> bahu terangkat, hati-hati -> telapak terangkat, pikir/ingat -> pelipis, naik/turun -> tangan bergerak),
  - jeda dalam suara -> tangan kembali ke posisi istirahat; akhir kalimat -> anggukan hanya bila params.angguk; pertanyaan -> kepala miring,
  - kepala mengangguk kecil pada tekanan kata, badan condong saat penekanan,
  - tangan yang memegang properti tetap memegangnya; hanya tangan bebas yang bergestur,
  - pendengar: menoleh ke pembicara dan diam (sesekali mengangguk; angguk: false = tidak).
Semua deterministik dari waktu -> aman untuk render paralel.
"""
from __future__ import annotations

import math
import re
from dataclasses import replace

from common import clamp, ease_in_out, lerp

# kata fungsi (tidak diberi tekanan gestur)
STOP = set("""yang dan di ke dari ini itu itu, dengan untuk pada adalah atau juga akan sudah telah bisa dapat
ada sebagai dalam oleh karena jika kalau maka agar supaya sangat lebih paling sering kali saja pun lah kah
tersebut mereka dia ia nya para sang si sebuah seorang suatu begitu seperti saat ketika lalu kemudian""".split())

R_L, R_R = (-10.0, 1.0), (10.0, 1.0)            # tangan istirahat: menggantung santai di sisi tubuh

# (pola regex kata, nama gestur)
SEMANTIC = [
    (r"^(aku|saya|kita|kami|diriku|diri)$", "self"),
    (r"^(kamu|anda|kalian|engkau)$|^(?!ilmu$|bertemu$|ketemu$)\w{4,}mu$", "you"),
    (r"^(tidak|bukan|jangan|tanpa|belum|tak|tiada|takkan)$", "no"),
    (r"^(semua|seluruh|besar|dunia|banyak|selalu|segala|luas|setiap)$", "wide"),
    (r"^(kecil|sedikit|detail|tepat|hanya|cuma|sempit)$", "small"),
    (r"^(pertama|kedua|ketiga|satu|dua|tiga|empat|lima)$|^(?!1[0-9]{3}$|20[0-9]{2}$)\d+[%.,]?\d*$", "count"),   # tahun bukan hitungan
    (r"^(tapi|tetapi|namun|padahal|sebaliknya|justru|sementara)$", "contrast"),
    (r"^(hati-hati|waspada|bahaya|awas|berhenti|stop)$", "warn"),
    (r"^(pikir|berpikir|pikiran|otak|ingat|mengingat|percaya|yakin|keyakinan|sadar|paham)$", "think"),
    (r"^(naik|tumbuh|meningkat|puncak|bangkit|tinggi|maju)$", "up"),
    (r"^(turun|jatuh|runtuh|rendah|hancur|tenggelam)$", "down"),
    (r"^(kekuasaan|kuasa|menguasai|kendali|mengendalikan|kontrol)$", "grip"),
]

# pose tangan (kiri, kanan), condong, gerak dinamis (dx, dy per detik selama kata)
# pose tangan (kiri, kanan), condong, gerak dinamis selama kata. Semua di DEPAN badan setinggi perut-dada:
# tangan tanpa jari tidak terbaca bila diangkat setinggi kepala (kecuali 'think' = dagu).
GEST = {
    "self":     ((-10, 1), (1, -18), 1.0, (0, 0)),        # tangan ke dada
    "you":      ((-10, 1), (12, -14), 2.0, (0, 0)),       # telapak terbuka ke depan
    "no":       ((-10, 1), (11, -12), 0.5, (10, 0)),      # menggeleng tangan pelan
    "wide":     ((-15, -12), (15, -12), 0.5, (0, 0)),     # kedua tangan terbuka
    "small":    ((-4, -13), (4, -13), 1.5, (0, 0)),       # kedua tangan mendekat
    "count":    ((-10, 1), (11, -16), 1.0, (0, 0)),       # tangan naik sedikit (penanda poin)
    "contrast": ((-12, -10), (10, 1), 0.5, (0, 0)),       # sisi lain
    "warn":     ((-10, 1), (12, -19), 1.5, (0, 0)),       # telapak terangkat setinggi dada
    "think":    ((-10, 1), (-1.5, -28), 0.0, (0, 0)),     # jari ke dagu
    "up":       ((-10, 1), (12, -12), 0.5, (0, -16)),
    "down":     ((-10, 1), (12, -18), 0.5, (0, 16)),
    "grip":     ((-10, 1), (9, -14), 2.0, (0, 0)),
}
# gestur ketukan (penekanan tanpa makna khusus): kebanyakan SATU tangan, rendah, di depan badan
BEAT = [((-10, 1), (9, -11)), ((-10, 1), (12, -13)), ((-8, -8), (8, -8)), ((-10, 1), (6, -14)),
        ((-6, -11), (10, 1)), ((-10, 1), (13, -9)), ((-7, -10), (7, -11)), ((-11, -9), (10, 1))]


def _norm(w: str) -> str:
    return re.sub(r"[^\w%-]", "", w.lower())


def _h(i: int, seed: float) -> float:
    v = math.sin(i * 12.9898 + seed * 78.233) * 43758.5453
    return v - math.floor(v)


SEM_PRIORITY = ["no", "contrast", "self", "you", "wide", "small", "warn", "count", "up", "down", "think", "grip"]


def events(words: list[dict], seed: float = 0.0, energy: float = 0.6, mode="key") -> list[dict]:
    """Gestur bicara menurut mode:
    - "none": tanpa gestur tangan;
    - "key" (DEFAULT): paling banyak 1 gestur per kalimat (2 bila > 6 dtk), HANYA pada kata yang benar-benar
      bermakna (tidak, tapi, kita, kamu, semua, kecil ...). Kalimat tanpa kata seperti itu = tangan diam natural;
    - daftar eksplisit [{word: "kecil", type: "small"}, ...]: ditentukan sutradara per kata;
    - "natural": gestur lebih sering (kuota per durasi) untuk gaya presenter yang ekspresif."""
    if mode == "none" or not words:
        return []
    if isinstance(mode, (list, tuple)):
        out = []
        for g in mode:
            target = _norm(str(g.get("word", "")))
            w = next((w for w in words if target and target in _norm(w["word"])), None)
            kind = g.get("type", "beat")
            if w is None or (kind not in GEST and kind != "beat"):
                continue
            L, R, lean, motion = GEST[kind] if kind in GEST else (BEAT[0][0], BEAT[0][1], 1.5, (0, 0))
            out.append(dict(t=w["start"], end=w["end"], kind=kind, L=L, R=R, lean=lean, motion=motion))
        return sorted(out, key=lambda e: e["t"])
    if mode == "key":
        if clamp(energy) < 0.15:
            return []
        dur = words[-1]["end"] - words[0]["start"]
        quota = max(1, int(dur / 3.4))          # kira-kira satu gestur bermakna per 3-4 detik
        cands = []
        for i, w in enumerate(words):
            nw = _norm(w["word"])
            sem = next((g for pat, g in SEMANTIC if re.search(pat, nw)), None)
            if sem:
                cands.append((SEM_PRIORITY.index(sem), i, sem))
        chosen = []
        for _, i, kind in sorted(cands):
            if len(chosen) >= quota:
                break
            if any(abs(words[i]["start"] - words[j]["start"]) < 2.5 for j, _ in chosen):
                continue
            if any(q == kind and abs(words[i]["start"] - words[j]["start"]) < 8 for j, q in chosen):
                continue                                      # gestur yang sama tidak diulang berdekatan
            chosen.append((i, kind))
        ev = []
        for i, kind in sorted(chosen):
            L, R, lean, motion = GEST[kind]
            ev.append(dict(t=words[i]["start"], end=words[i]["end"], kind=kind, L=L, R=R, lean=lean, motion=motion))
        return ev
    return _events_natural(words, seed, energy)


def _events_natural(words: list[dict], seed: float = 0.0, energy: float = 0.6) -> list[dict]:
    """Kata -> peristiwa gestur. Kualitas, bukan kuantitas:
    1. kandidat: kata bermakna (semantik, prioritas tertinggi) & kata isi yang ditekankan (awal frasa / kata panjang);
    2. kuota per shot = 1 + durasi x (0,15 + 0,45 x energi) — energi < 0,15 berarti TANPA gestur (diam natural);
    3. dipilih menurut prioritas, lalu diurutkan waktu, dengan jarak minimal antar-gestur;
    4. gestur yang sama tidak diulang berturut-turut (semantik yang sama dalam 3 dtk digabung)."""
    e = clamp(energy)
    if e < 0.15 or not words:
        return []
    sem_gap = 0.45 + (1 - e) * 0.6
    beat_gap = 0.8 + (1 - e) * 1.2
    dur = words[-1]["end"] - words[0]["start"]
    quota = 1 + int(dur * (0.15 + 0.45 * e))
    cands = []
    for i, w in enumerate(words):
        nw = _norm(w["word"])
        sem = next((g for pat, g in SEMANTIC if re.search(pat, nw)), None)
        content = nw not in STOP and len(nw) >= 4
        first_of_phrase = i == 0 or re.search(r"[,;:.!?…]$", words[i - 1]["word"])
        if sem:
            cands.append((3.0, i, sem))
        elif content and (len(nw) >= 8 or (first_of_phrase and len(nw) >= 5 and e >= 0.4)):
            cands.append((1.0 + len(nw) / 20 + (0.5 if first_of_phrase else 0), i, "beat"))
    chosen = []
    for pr, i, kind in sorted(cands, key=lambda c: (-c[0], c[1])):
        if len(chosen) >= quota:
            break
        t = words[i]["start"]
        gap = sem_gap if kind != "beat" else beat_gap
        if any(abs(t - words[j]["start"]) < gap for _, j, _ in chosen):
            continue
        if kind != "beat" and any(k == kind and abs(t - words[j]["start"]) < 3.0 for _, j, k in chosen):
            continue                                      # makna sama berdekatan -> satu gestur cukup
        chosen.append((pr, i, kind))
    ev, recent = [], []
    for _, i, kind in sorted(chosen, key=lambda c: c[1]):
        w = words[i]
        if kind == "beat":
            j = int(_h(i, seed) * len(BEAT))
            while j in recent:
                j = (j + 5) % len(BEAT)
            recent = (recent + [j])[-3:]
            L, R = BEAT[j]
            lean, motion = 1.5, (0, 0)
        else:
            L, R, lean, motion = GEST[kind]
        ev.append(dict(t=w["start"], end=w["end"], kind=kind, L=L, R=R, lean=lean, motion=motion))
    return ev


def phrase_marks(words: list[dict]) -> tuple[list[float], list[float]]:
    """-> (akhir frasa, akhir pertanyaan) dalam detik relatif shot."""
    ends = [w["end"] for w in words if re.search(r"[,;:.!…]$", w["word"])]
    qs = [w["end"] for w in words if w["word"].endswith("?")]
    return ends, qs


def _silent(env, t, fps=30, win=0.3) -> bool:
    if not env:
        return False
    i0, i1 = int((t - win / 2) * fps), int((t + win / 2) * fps)
    seg = env[max(0, i0):max(0, i1)]
    return bool(seg) and max(seg) < 0.05


def silence_level(env, t, fps=30, win=0.6) -> float:
    """0 = sedang bersuara .. 1 = hening penuh di sekitar t (dari envelope suara NYATA, halus tanpa loncatan).
    Dipakai agar pembicara tidak bergestur/beraksen saat jeda dramatis: tangan turun, tubuh 'menahan napas'."""
    if not env:
        return 0.0
    i0, i1 = int((t - win / 2) * fps), int((t + win / 2) * fps)
    seg = env[max(0, i0):max(0, i1)]
    if not seg:
        return 0.0
    return clamp(1.0 - max(seg) / 0.12)


def speaker_pose(base, t: float, prm: dict, busy=(False, False)):
    """Pose pembicara pada waktu t (relatif shot). base = pose dasar (Pose); busy = (tangan kiri, kanan) memegang properti."""
    words = prm.get("words") or []
    seed = prm.get("seed", 0)
    ev = prm.get("_events")
    if ev is None:
        ev = events(words, seed, prm.get("energy", 0.6), prm.get("gestures", "key"))
        prm["_events"] = ev
    env = prm.get("mouth_env")
    ends, qs = phrase_marks(words)
    # gestur aktif: peristiwa terakhir yang persiapannya sudah mulai (stroke memuncak tepat di onset kata)
    PREP = 0.22
    HOLD, BACK = 0.45, 0.45          # gestur: persiapan -> puncak di kata -> tahan sebentar -> kembali turun

    def retract_at(i):               # kapan gestur i kembali ke istirahat (None = mengalir ke gestur berikutnya)
        r0 = ev[i]["end"] + HOLD
        if i + 1 < len(ev) and ev[i + 1]["t"] - PREP < r0 + BACK:
            return None
        return r0

    cur = [e for e in ev if e["t"] - PREP <= t]
    tgtL, tgtR, lean, prevL, prevR, k, accent = R_L, R_R, 0.0, R_L, R_R, 1.0, 0.0
    if cur:
        e = cur[-1]
        ie = ev.index(e)
        prev = cur[-2] if len(cur) > 1 else None
        flows = prev is not None and retract_at(ie - 1) is None       # gestur sebelumnya mengalir langsung
        prevL, prevR = (prev["L"], prev["R"]) if flows else (R_L, R_R)
        k = ease_in_out(clamp((t - (e["t"] - PREP)) / PREP))
        tgtL, tgtR, lean = e["L"], e["R"], e["lean"]
        dt = t - e["t"]
        if 0 <= dt <= e["end"] - e["t"] + 0.2:                       # gerak dinamis selama kata
            u = clamp(dt / max(0.2, e["end"] - e["t"]))
            mx, my = e["motion"]
            if e["kind"] == "no":
                tgtR = (tgtR[0] + math.sin(u * math.pi * 2) * 4.0, tgtR[1])
            else:
                tgtR = (tgtR[0] + mx * u * 0.25, tgtR[1] + my * u * 0.25)
        accent = math.exp(-max(0.0, dt) * 6) * math.sin(clamp(dt / 0.25) * math.pi) if dt >= 0 else 0.0
        # kembali turun setelah ditahan sebentar (tangan tidak menggantung di udara menunggu gestur berikutnya)
        r0 = retract_at(ie)
        if r0 is not None and t > r0:
            r = ease_in_out(clamp((t - r0) / BACK))
            tgtL = (lerp(tgtL[0], R_L[0], r), lerp(tgtL[1], R_L[1], r))
            tgtR = (lerp(tgtR[0], R_R[0], r), lerp(tgtR[1], R_R[1], r))
            lean *= 1 - r
    en = clamp(prm.get("energy", 0.6))
    amp = 0.8 + 0.2 * en                        # gestur utuh (posisi setengah jalan terlihat seperti berkacak pinggang)
    tgtL = (lerp(R_L[0], tgtL[0], amp), lerp(R_L[1], tgtL[1], amp))
    tgtR = (lerp(R_R[0], tgtR[0], amp), lerp(R_R[1], tgtR[1], amp))
    prevL = (lerp(R_L[0], prevL[0], amp), lerp(R_L[1], prevL[1], amp))
    prevR = (lerp(R_R[0], prevR[0], amp), lerp(R_R[1], prevR[1], amp))
    accent *= 0.3 + 0.7 * en
    lean *= 0.4 + 0.6 * en
    sl = silence_level(env, t)                 # jeda nyata di rekaman -> tanpa aksen, tangan menuju istirahat
    accent *= 1.0 - sl
    hl = (lerp(prevL[0], tgtL[0], k), lerp(prevL[1], tgtL[1], k) + accent * 1.8)
    hr = (lerp(prevR[0], tgtR[0], k), lerp(prevR[1], tgtR[1], k) + accent * 2.6)
    if sl > 0:
        hl = (lerp(hl[0], R_L[0], 0.6 * sl), lerp(hl[1], R_L[1], 0.6 * sl))
        hr = (lerp(hr[0], R_R[0], 0.6 * sl), lerp(hr[1], R_R[1], 0.6 * sl))
    # kepala: angguk kecil pada tekanan, angguk lebih dalam di akhir frasa, miring saat bertanya
    nod = accent * 2.2
    for pe in ends if prm.get("angguk") else ():      # angguk di akhir frasa hanya bila diminta sutradara (cast.params.angguk)
        d = t - pe
        if -0.05 <= d <= 0.6:
            nod += math.sin(clamp(d / 0.55) * math.pi) * (1.8 + 1.7 * en)
    tilt_q = 0.0
    for q in qs:
        d = t - (q - 0.4)
        if 0 <= d <= 1.4:
            tilt_q = math.sin(clamp(d / 1.4) * math.pi) * 7
    p = replace(base, lean=base.lean + lean * k * 0.6 + accent * 0.9, head_tilt=base.head_tilt - tilt_q, head_pitch=base.head_pitch + nod * 1.5, miring=base.miring + tilt_q * .75,
                shrug_L=base.shrug_L - accent * 0.4, shrug_R=base.shrug_R - accent * 0.6, look=base.look * 0.3)
    if tilt_q > 2:      # tanya: bahu sedikit terangkat, telapak terbuka
        q = tilt_q / 7
        p = replace(p, shrug_L=p.shrug_L - 1.2 * q, shrug_R=p.shrug_R - 1.2 * q)
        if not cur or cur[-1]["kind"] == "beat":
            hl = (lerp(hl[0], -14, q), lerp(hl[1], -10, q))
            hr = (lerp(hr[0], 14, q), lerp(hr[1], -10, q))
    # lengan yang sedang bergestur mengarah ke depan (foreshortening), bukan siku mengepak ke samping
    lift = lambda h, r: clamp((r[1] - h[1]) / 10.0)
    p = replace(p, fore_L=max(p.fore_L, 0.85 * lift(hl, R_L)), fore_R=max(p.fore_R, 0.85 * lift(hr, R_R)))
    if base.view != "front" and base.facing < 0:      # menghadap kiri (ke lawan bicara): gestur dicerminkan
        hl, hr = (-hr[0], hr[1]), (-hl[0], hl[1])
        busy = (busy[1], busy[0])
    if not busy[0]:
        p = replace(p, hand_L=hl)
    if not busy[1]:
        p = replace(p, hand_R=hr)
    return p


def listener_pose(base, t: float, prm: dict):
    """Pendengar: menoleh ke pembicara, tetap bernapas dan sesekali mengangguk di akhir frasa."""
    lis = prm.get("listen") or {}
    direction = lis.get("dir", 0)
    ends = lis.get("phrase_ends", [])
    nod = 0.0
    seed = prm.get("seed", 0); lalu = -9.0
    for i, pe in enumerate(ends if prm.get("angguk", True) else []):      # sesekali, di akhir frasa, tidak pernah tiap kalimat; angguk: false = tanpa angguk
        if pe - lalu < 4.5 or _h(i, seed + 3) > 0.55:
            continue
        lalu = pe; d = t - (pe + 0.12 + 0.25 * _h(i, seed + 5)); lama = 0.62 + 0.25 * _h(i, seed + 6)
        if 0 <= d <= lama:
            u = d / lama; nod += (math.sin(math.pi * min(1.0, u / 0.36) / 2) if u < 0.36 else 0.5 + 0.5 * math.cos(math.pi * (u - 0.36) / 0.64)) * (3.2 + 2.4 * _h(i, seed + 7))          # turun cepat, naik lambat
    return replace(base, look=clamp(base.look * 0.4 + direction * 0.7, -1, 1), head_pitch=base.head_pitch + nod)
