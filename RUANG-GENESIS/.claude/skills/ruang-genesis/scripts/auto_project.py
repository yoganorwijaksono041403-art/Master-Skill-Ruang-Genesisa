"""RUANG GENESIS — Sutradara otomatis: naskah (+ voice-over) -> projects/<id>/project.yaml siap render.

    python3 scripts/auto_project.py --id <id> --title "<judul>" --text naskah.txt [--voice suara.wav]
           [--genre <genre>] [--format vertical|horizontal|square] [--char rg-main] [--partner rg-partner]
           [--topic "<perintah pengguna>"] [--force]

Yang diputuskan otomatis (semuanya bisa disunting sesudahnya di project.yaml):
  - segmen      : 1 kalimat = 1 shot (kalimat < 4 kata digabung, > 30 kata dipecah di koma/titik koma)
  - genre       : --genre, atau deteksi kata kunci dari --topic + judul + naskah (config/genres.yaml)
  - beat cerita : hook, konteks, konflik/pembalikan/bukti/contoh/dampak/solusi/pelajaran, klimaks, penutup
  - karakter    : ekspresi + aksi dari makna kalimat (leksikon emosi Indonesia) dan — bila ada voice-over —
                  dari prosodi suara nyata (tempo, intensitas, nada, intonasi; scripts/voice_analysis.py)
  - pemeran     : tokoh dikenali dari naskah (cast_director.py + config/roles.yaml: peran, nama + gelar, bangsa,
                  morfologi, orang pertama, dialog, kata ganti) -> adegan ilustrasi/campuran/simbolis dengan satu
                  atau banyak karakter yang berinteraksi; kalimat tanpa tokoh = narator (perilaku lama).
                  --cast narrator = hanya narator
  - lingkungan  : lingkungan cocok genre, 1 lingkungan per adegan (2–3 kalimat), framing wide/medium bergantian
  - kamera      : gerak kamera sesuai beat (push_in untuk hook/klimaks, pull_out untuk penutup, dst.), tanpa
                  pengulangan berturut-turut; transisi cut di dalam adegan, fade antaradegan
  - grafis/efek : caption kata kunci di beat penting, stat untuk angka (sumber wajib diisi untuk genre faktual),
                  partikel & cahaya sesuai mood, sfx di hook & klimaks
  - audio       : voice-over pengguna dipakai utuh (keep_timing), musik sesuai mood genre
Genre faktual: klaim tiap kalimat ditulis ke research.claims dengan verified=false — render DITOLAK sampai
Claude/pengguna mengisi sumber nyata (aturan SKILL.md). Karakter nabi/rasul tidak pernah dipakai.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import REPO_ROOT  # noqa: E402

# ------------------------------------------------------------------ segmentasi
_ABBR = r"(?<!\bdr)(?<!\bsdr)(?<!\bdll)(?<!\bdsb)(?<!\bst)(?<!\bno)(?<!\bjl)(?<!\bprof)"


def split_segments(text: str, max_words: int = 30, min_words: int = 4) -> list[str]:
    """Pecah naskah menjadi kalimat-shot. Baris kosong/baris baru dihormati sebagai batas kalimat."""
    text = re.sub(r"[ \t]+", " ", text.replace("\r", "")).strip()
    raw = []
    for para in re.split(r"\n+", text):
        para = para.strip(" -•*")
        if not para:
            continue
        parts = re.split(_ABBR + r"(?<=[.!?…])\s+(?=[\"“'A-Z0-9À-ÿ])", para)
        raw += [p.strip() for p in parts if p.strip()]
    out = []
    for s in raw:
        words = s.split()
        if len(words) <= max_words:
            out.append(s)
            continue
        chunk = []
        for w in words:                         # pecah di koma/titik koma terdekat setelah separuh batas
            chunk.append(w)
            if len(chunk) >= max_words // 2 and re.search(r"[,;:]$", w):
                out.append(" ".join(chunk))
                chunk = []
            elif len(chunk) >= max_words:
                out.append(" ".join(chunk))
                chunk = []
        if chunk:
            out.append(" ".join(chunk))
    merged = []
    for s in out:                               # kalimat sangat pendek digabung ke berikutnya (kecuali terakhir)
        if merged and len(merged[-1].split()) < min_words and len(merged[-1].split()) + len(s.split()) <= max_words:
            merged[-1] = merged[-1] + " " + s
        else:
            merged.append(s)
    if len(merged) > 1 and len(merged[-1].split()) < 3:      # kalimat penutup sangat pendek -> gabung ke sebelumnya
        last = merged.pop()
        merged[-1] += " " + last
    return merged


# ------------------------------------------------------------------ makna -> beat / ekspresi / aksi
# (pola regex, beat, ekspresi, aksi, gestures) — urutan = prioritas
LEXICON = [
    (r"\b(tapi|tetapi|namun|padahal|ternyata|justru|sebaliknya|faktanya)\b", "pembalikan", "tajam", "menunjuk", "key"),
    (r"\b(rahasia|misteri|tersembunyi|diam-diam|tak terlihat|tidak terlihat)\b", "misteri", "misterius", "berbicara", "key"),
    (r"\b(bahaya|ancam|ancaman|hancur|runtuh|kehilangan|perang|krisis|bangkrut)\b", "konflik", "serius", "mengancam", "key"),
    (r"\b(takut|cemas|khawatir|panik|gelisah)\b", "konflik", "cemas", "menggeleng", "key"),
    (r"\b(sedih|menangis|luka|patah hati|kecewa|sendiri|kesepian|sepi|duka|wafat|meninggal|lupa|hampa|dingin)\b",
     "dampak", "sedih", "menunduk", "none"),
    (r"\b(mengalah|memaafkan|maaf|menerima|ikhlas|sabar)\b", "pelajaran", "bijaksana", "talk", "none"),
    (r"\b(memilih|memutuskan|berani|keputusan)\b", "solusi", "yakin", "explain", "key"),
    (r"\b(marah|benci|dendam|kesal)\b", "konflik", "marah", "kepal_atas", "key"),
    (r"\b(bukti|data|penelitian|studi|riset|survei|menurut)\b", "bukti", "yakin", "presentasi", "key"),
    (r"\b(misalnya|contohnya|bayangkan|seperti)\b", "contoh", "berpikir", "explain", "key"),
    (r"\b(akibat|dampak|sehingga|karena itu|maka)\b", "dampak", "serius", "explain", "key"),
    (r"\b(solusi|caranya|kuncinya|langkah|mulailah|cobalah|lakukan)\b", "solusi", "yakin", "explain", "key"),
    (r"\b(pelajaran|ingat|ingatlah|jadi|intinya|kesimpulannya)\b", "pelajaran", "bijaksana", "talk", "key"),
    (r"\b(menang|berhasil|sukses|bangkit|puncak|mimpi|bisa)\b", "klimaks", "percaya_diri", "kepal_atas", "key"),
    (r"\b(bahagia|senang|cinta|syukur|indah|tersenyum)\b", "pelajaran", "senang", "terbuka", "key"),
    (r"\b(kuasa|kekuasaan|kendali|mengendalikan|manipulasi|memanipulasi)\b", "eskalasi", "licik", "berkacak", "key"),
    (r"\b(berpikir|pikir|mengapa|kenapa|bagaimana|apakah)\b", "misteri", "berpikir", "think", "key"),
]
SFX_FOR = {"hook": "whoosh", "klimaks": "riser", "pembalikan": "impact"}
CAMERA_FOR = {"hook": [("push_in", 0.08)], "konteks": [("pan_right", 0.05), ("drift", 0.04), ("orbit_left", 0.05), ("pan_left", 0.05)],
              "misteri": [("push_in", 0.06), ("lower", 0.05)], "konflik": [("orbit_left", 0.06), ("push_in", 0.06)],
              "eskalasi": [("push_in", 0.07), ("orbit_right", 0.06)], "pembalikan": [("push_in", 0.09)],
              "bukti": [("drift", 0.04), ("pan_left", 0.05)], "contoh": [("pan_left", 0.05), ("orbit_right", 0.05)],
              "dampak": [("lower", 0.05), ("pull_out", 0.05)], "solusi": [("rise", 0.05), ("push_in", 0.05)],
              "pelajaran": [("orbit_right", 0.05), ("rise", 0.04)], "klimaks": [("push_in", 0.1)],
              "penutup": [("pull_out", 0.06), ("rise", 0.05)], "definisi": [("drift", 0.04)]}
FALLBACK_MOVES = ["drift", "pan_right", "orbit_left", "rise", "pan_left", "orbit_right", "lower"]
TRANSITION_FOR = {"pembalikan": "zoom", "konflik": "whip", "eskalasi": "whip", "misteri": "zoom", "klimaks": "zoom",
                  "bukti": "glitch", "dampak": "fade", "penutup": "fade", "pelajaran": "dip"}
MOOD_PARTICLES = {"dark": "dust", "mystery": "dust", "epic": "embers", "tense": "smoke", "hopeful": None,
                  "uplifting": None, "emotional": "dust", "romantic": None}
MOOD_LIGHT = {"dark": "flicker", "mystery": "pulse", "epic": "sweep", "tense": "flicker", "hopeful": "sweep",
              "uplifting": "sweep", "emotional": "pulse", "romantic": "pulse"}
NUM = re.compile(r"(\d[\d.,]*\s*(%|persen|juta|miliar|triliun|ribu|tahun|kali)?)", re.I)


def _classify(text: str, i: int, n: int):
    t = text.lower()
    if i == 0:
        beat, expr, act, gest = "hook", "misterius", "talk", "key"
        for pat, _b, e, a, g in LEXICON:          # ekspresi hook tetap mengikuti makna bila jelas
            if re.search(pat, t):
                expr, act, gest = e, a, g
                break
        return beat, expr, act, gest, True
    if i == n - 1:
        return "penutup", "tenang", "talk", "key", True
    for pat, b, e, a, g in LEXICON:
        if re.search(pat, t):
            return b, e, a, g, True
    return ("konteks" if i == 1 else "konteks"), "serius", "talk", "key", False


_CONNECT = {"tapi", "namun", "jadi", "dan", "lalu", "karena", "maka", "padahal", "bahkan", "ternyata", "sebab"}


_TURN = re.compile(r"\b(tapi|tetapi|namun|padahal|ternyata|justru|sebaliknya)\b", re.I)
_ADVERB_START = {"di", "ke", "dari", "pada", "dalam", "keesokan", "malam", "pagi", "siang", "sore", "suatu", "dulu",
                 "kemudian", "hari", "tahun", "terkadang", "kadang"}


def _key_phrase(text: str, max_words: int = 5) -> str:
    """Frasa layar = potongan kalimat yang BERSAMBUNG (tidak pernah memilih kata satu-satu, agar negasi seperti
    'bukan/tidak/jangan' tidak hilang dan makna tidak terbalik). Urutan: kutipan -> klausa SESUDAH kata balik
    (tapi/namun …: di situlah pesannya) -> kalimat pendek -> klausa pendek. Klausa yang hanya keterangan tempat/waktu
    ("di rumah", "keesokan paginya") ditolak. Kosong bila tidak ada yang layak: lebih baik tanpa caption daripada
    caption yang dangkal atau menyesatkan."""
    q = re.search(r"[\"“]([^\"”]{3,40})[\"”]", text)
    if q and len(q.group(1).split()) <= max_words:
        return q.group(1).upper()

    def clean(chunk):
        w = [x.strip(",.;:!?…\"“”") for x in chunk.split()]
        w = [x for x in w if x]
        while w and w[0].lower() in _CONNECT:
            w = w[1:]
        return w

    def ok(w, mx):
        return 2 <= len(w) <= mx and not (w[0].lower() in _ADVERB_START and len(w) <= 3)
    cands = []
    m = _TURN.search(text)
    if m:                                         # pesan ada sesudah kata balik: boleh sedikit lebih panjang
        after = text[m.end():]
        cands += [(c, max_words + 2) for c in [after] + re.split(r"[,;:]", after)]
    cands += [(c, max_words) for c in [text] + re.split(r"[,;:]", text)]
    for cand, mx in cands:
        w = clean(cand)
        if ok(w, mx):
            return " ".join(w).upper()
    return ""


# ------------------------------------------------------------------ pola naskah -> motion graphics
ORDINALS = {"pertama": 1, "kedua": 2, "ketiga": 3, "keempat": 4, "kelima": 5, "keenam": 6, "ketujuh": 7,
            "kedelapan": 8, "kesembilan": 9, "kesepuluh": 10}


def _chapter(text: str):
    """'Kedua, mekanisme pertahanan diri. ...' -> (2, 'Mekanisme pertahanan diri', 'kedua', kata pertama kalimat berikut)."""
    m = re.search(r"(?:^|[.!?]\s+)(pertama|kedua|ketiga|keempat|kelima|keenam|ketujuh|kedelapan|kesembilan|kesepuluh)"
                  r"\s*[,:]\s*([^.!?]{3,60})[.!?]?\s*(\S+)?", text.strip(), re.I)   # awal kalimat mana pun
    if not m:
        return None
    title = m.group(2).strip()
    nxt = re.sub(r"[^\w-]", "", m.group(3) or "")
    return ORDINALS[m.group(1).lower()], title[:1].upper() + title[1:], m.group(1).lower(), (nxt or None)


_TAIL_CUT = re.compile(r"\s+(?:yang|untuk|secara|di|ke|dari|dengan|agar|supaya|karena|sebagai|selama)\b.*$", re.I)


def _series(text: str, min_items: int = 3, max_words: int = 3):
    """Deret rincian 'a, b, c, dan d' -> butir inti. Bagian pertama diambil ujungnya ('Ada rangkaian keputusan' ->
    'keputusan'), bagian terakhir dipotong di kata penghubung ('tindakan yang dilakukan secara sadar' -> 'tindakan';
    'masa depan yang selama ini dimiliki' -> 'masa depan'). Butir tengah harus pendek (<= 3 kata). None bila bukan deret."""
    for clause in re.split(r"[.;:!?]", text):
        parts = [p_.strip() for p_ in re.split(r",\s*|\s+(?:dan|atau|serta)\s+", clause) if p_.strip()]
        if len(parts) < min_items:
            continue
        items = []
        for idx, p_ in enumerate(parts):
            p_ = re.sub(r"^(?:dan|atau|serta|ada)\s+", "", p_, flags=re.I)
            m = re.match(r"^(\S+(?:\s\S+)?)\s+yang\s+(\S+(?:\s\S+)?)$", p_)   # "batas yang dilanggar" -> "batas dilanggar"
            if m:
                p_ = f"{m.group(1)} {m.group(2)}"
            w = p_.split()
            if idx == 0:
                item = p_ if m else (w[-1] if len(w) > 1 else w[0])
            elif idx == len(parts) - 1:
                cut = p_.split() if m else _TAIL_CUT.sub("", p_).split()
                if not 1 <= len(cut) <= max_words:
                    break
                item = " ".join(cut)
            else:
                if len(w) > max_words:
                    items = []                      # butir tengah panjang: bukan deret rincian
                    break
                item = p_
            items.append(item.strip(",.;:"))
        if len(items) >= min_items:
            return items
    return None


_CMP = re.compile(r"([a-z][\w-]*)\s+(?:jauh\s+|selalu\s+)?lebih\s+([a-z]+)\s+(?:daripada|dari\s+pada|dibanding(?:kan)?|ketimbang)"
                  r"\s+([a-z][\w-]*)", re.I)
_CMP_SKIP = {"itu", "ini", "yang", "jauh", "selalu", "sebabnya", "adalah", "akan", "bisa", "dapat"}
_CMP_TIME = {"tahun", "bulan", "minggu", "hari", "dulu", "dahulu", "sebelumnya", "biasanya", "kemarin", "masa", "era"}
_CMP_LESS = {"ringan", "lemah", "kecil", "sedikit", "rendah", "murah", "pendek", "lambat", "buruk"}


def _comparison(text: str):
    """'Disiplin lebih kuat daripada motivasi' -> grafis timbangan (versus) memakai overlay yang sudah ada.
    None bila bukan perbandingan dua hal yang jelas."""
    m = _CMP.search(text)
    if not m or m.group(1).lower() in _CMP_SKIP or m.group(3).lower() in _CMP_SKIP | _CMP_TIME:
        return None                              # "lebih murah daripada tahun lalu" = perbandingan waktu, bukan dua hal
    left, adj, right = m.group(1), m.group(2).lower(), m.group(3)
    return {"type": "versus", "left": left.lower(), "right": right.lower(), "position": "top",
            "heavier": "right" if adj in _CMP_LESS else "left", "at_word": left.lower()}


def _is_year(text: str, m) -> bool:
    """'Tahun 1241', 'pada 1998', 'abad 13' adalah penanda waktu, bukan statistik (tidak dijadikan overlay stat)."""
    val, unit = m.group(1).strip().rstrip(",."), (m.group(2) or "").lower()
    if unit in ("tahun",) and re.search(r"(?<![a-z])(selama|sejak|lebih dari|hampir)\s+$", text[:m.start()].lower()):
        return False                              # "selama 20 tahun" = durasi, boleh jadi stat
    digits = re.sub(r"[^\d]", "", val)
    before = text[:m.start()].lower().rstrip()
    if re.search(r"(?<![a-z])(tahun|abad|pada|sejak|hingga|sampai|era)$", before) and len(digits) <= 4 and \
            not any(c in val for c in ",."):
        return True
    return False


# ------------------------------------------------------------------ konteks (config/context.yaml)
def _context() -> dict:
    from common import CONFIG_DIR, load_yaml
    return load_yaml(CONFIG_DIR / "context.yaml")


def _hits(text: str, words) -> int:
    t = " " + text.lower() + " "
    # kata utuh atau + akhiran Indonesia ("kantornya", "istriku"); BUKAN awalan kata lain ("teras" != "terasa")
    return sum(1 for w in words
               if re.search(r"(?<![a-z])" + re.escape(w.lower()) + r"(?:nya|ku|mu|lah|kah|pun)?(?![a-z])", t))


def _env_keywords(ctx: dict, script: str) -> dict:
    """env_keywords dengan kata bermakna ganda (keyword_senses) dipindah ke makna yang cocok dengan domain naskah."""
    kw = {e: list(v) for e, v in (ctx.get("env_keywords") or {}).items()}
    for word, senses in (ctx.get("keyword_senses") or {}).items():
        for s in senses:
            if script and _hits(script, s.get("when") or []):
                for e in kw:
                    kw[e] = [w for w in kw[e] if w != word]
                kw.setdefault(s["env"], []).append(word)
                break
    return kw


def _scene_env(text: str, allowed: list[str], genre_envs: list[str], prev: str | None, ctx: dict,
               script: str = "") -> str | None:
    """Lingkungan yang DISEBUT/disiratkan naskah adegan ini; None bila tidak ada petunjuk."""
    best, score = None, 0.0
    low = " " + text.lower() + " "
    for env, kws in _env_keywords(ctx, script).items():
        if env not in allowed:
            continue
        sc = _hits(text, kws)
        if sc == 0:
            continue
        # tempat yang ditunjuk kata depan ("ke pasar", "di ruang rapat") lebih kuat dari sekadar topik ("pemilu")
        sc += sum(1.0 for w in kws if re.search(r"(?<![a-z])(?:di|ke|dari|menuju|memasuki)\s+(?:sebuah\s+|dalam\s+)?"
                                                 + re.escape(w.lower()), low))
        sc += 0.5 if env in genre_envs else 0.0
        sc -= 0.75 if env == prev else 0.0              # variasi antaradegan kecuali naskah menegaskan
        if sc > score:
            best, score = env, sc
    return best if score > 0 else None


WIDE_MIN_FRAC = 0.18      # 9:16: narator tunggal di wide minimal 18% tinggi layar (terbaca di ponsel)


def _wide_char_frac(env: str, fmt: str) -> float:
    """Tinggi narator di shot wide sebagai fraksi tinggi layar, dari meta plate yang sudah dirender (data, bukan
    tebakan). Plate belum ada -> 0,22 (median 64 lingkungan)."""
    import json
    for sub in (fmt, fmt + "_preview"):
        m = REPO_ROOT / "assets" / "environments" / env / sub / "meta.json"
        if m.exists():
            d = json.loads(m.read_text())
            st = {x["name"]: x for x in d["stages"]}
            return st.get("center", d["stages"][0])["height_px"] / (d["size"][1] / d.get("overscan", 1.12))
    return 0.22


def _scene_variant(text: str, ctx: dict) -> dict:
    out = {}
    for key, opts in (ctx.get("variant_keywords") or {}).items():
        for val, kws in opts.items():
            if _hits(text, kws):
                out[key] = val
                break
    return out


# ------------------------------------------------------------------ penyusun
def build_project(pid: str, title: str, text: str, genre: str | None = None, voice: str | None = None,
                  fmt: str = "vertical", char: str = "auto", partner: str | None = "auto",
                  topic: str = "", music: str | None = None, casting: str = "auto") -> tuple[dict, dict]:
    import render as R
    segs = split_segments(text)
    if not segs:
        raise ValueError("Naskah kosong")
    G = R.genres()["genres"]
    if not genre:
        genre, _ = R.detect_genre(" ".join([topic, title, text]))
    if genre not in G:
        raise ValueError(f"Genre tidak dikenal: {genre} (lihat config/genres.yaml)")
    g = G[genre]
    envs_ok = set(R.env_registry())
    envs = [e for e in g.get("envs", []) if e in envs_ok] or ["elite_library"]
    acts, exprs = R.action_registry(), R.expression_registry()
    chars = R.char_registry()
    ctx = _context()
    if char == "auto":                           # varian resmi Sang Don sesuai genre (desain tetap)
        char = next((c for c, gs in (ctx.get("narrator_outfit") or {}).items() if genre in gs and c in chars), "rg-main")
    partner_forced = bool(partner) and partner != "auto"     # pilihan eksplisit pengguna selalu dihormati
    if partner == "auto":                        # Laras hadir bila naskah bercerita tentang pasangan/hubungan
        partner = "rg-partner" if _hits(text, ctx.get("partner_keywords") or []) else None
        if partner and _hits(text, ctx.get("partner_sensitive_keywords") or []):
            partner = ctx.get("partner_neutral", "wanita_modern")       # lindungi Laras dari peran negatif
    for c in (char, partner):
        if c and c not in chars:
            raise ValueError(f"Karakter tidak dikenal: {c} (render.py --list-chars)")
    religious = bool(g.get("religious"))
    mood = g.get("mood", "dark")

    prosody = [None] * len(segs)
    info = {"genre": genre, "segments": len(segs), "voice": None}
    if voice:
        import audio_sync as A
        import voice_analysis as VA
        x = A.read_wav_any(voice)
        try:
            bounds = A.split_by_silence(x, len(segs))
        except ValueError as e:
            raise ValueError(f"{e}\nNaskah punya {len(segs)} kalimat; pastikan ada jeda (±0,25 dtk) antar kalimat di "
                             f"rekaman, atau satukan baris naskah agar jumlah kalimat = jumlah jeda + 1.")
        stats = [VA.analyze_clip(x[a:b], s) for (a, b), s in zip(bounds, segs)]
        pa = [(bounds[i + 1][0] - bounds[i][1]) / A.SR for i in range(len(bounds) - 1)] + [0.0]
        prosody = VA.characterize(stats, pa)
        info["voice"] = {"duration": round(len(x) / A.SR, 2), "pauses": [round(p, 2) for p in pa[:-1]]}

    # adegan: batas mengikuti PERPINDAHAN TEMPAT di naskah (kalimat yang menyebut tempat lain membuka adegan baru);
    # tanpa petunjuk tempat: 2–3 kalimat per adegan, hook & penutup boleh berdiri sendiri
    n = len(segs)
    envs_ok_l = sorted(envs_ok)
    seg_env = [_scene_env(t, envs if religious else envs_ok_l, envs, None, ctx, text) for t in segs]
    scene_of, sc, run, cur_env = [], 0, 0, seg_env[0]
    limit = 2 if n <= 8 else 3
    for i in range(n):
        moved = seg_env[i] is not None and cur_env is not None and seg_env[i] != cur_env
        if i > 0 and (moved or run >= limit or i == n - 1 or i == 1):
            sc, run = sc + 1, 0
            cur_env = seg_env[i]
        elif cur_env is None:
            cur_env = seg_env[i]
        scene_of.append(sc)
        run += 1
    if casting == "auto":                        # kontinuitas: kalimat tanpa tempat di awal adegan baru yang tempatnya
        for k in sorted(set(scene_of))[1:]:      # disebut kalimat SESUDAHNYA tetap di adegan sebelumnya (cerita berlanjut)
            idx = [i for i in range(n) if scene_of[i] == k]
            prev_idx = [i for i in range(n) if scene_of[i] == k - 1]
            later = [seg_env[i] for i in idx if seg_env[i]]
            prev_env = next((seg_env[i] for i in reversed(prev_idx) if seg_env[i]), None)
            if seg_env[idx[0]] is None and later and prev_env and later[0] != prev_env:
                for i in idx:
                    if seg_env[i] is not None:
                        break
                    scene_of[i] = k - 1
        remap = {k: j for j, k in enumerate(sorted(set(scene_of)))}
        scene_of = [remap[k] for k in scene_of]
    # lingkungan per adegan: 1) yang disebut naskah (config/context.yaml), 2) rotasi lingkungan genre
    allowed = envs if religious else sorted(envs_ok)          # religi: hanya lingkungan simbolis genre
    scenes = sorted(set(scene_of))
    scene_text = {k: " ".join(t for t, sc_ in zip(segs, scene_of) if sc_ == k) for k in scenes}
    env_of_scene, variant_of_scene, ctx_env, prev = {}, {}, {}, None
    for k in scenes:
        firsts = [seg_env[i] for i in range(n) if scene_of[i] == k and seg_env[i]]
        e = firsts[0] if firsts else _scene_env(scene_text[k], allowed, envs, prev, ctx, text)
        ctx_env[k] = e is not None
        if e is None and casting == "auto" and prev and ctx_env.get(scenes[scenes.index(k) - 1]) \
                and k != scenes[-1]:
            e = prev                             # cerita berlanjut tanpa tempat baru: tetap di tempat sebelumnya
        if e is None:                            # rotasi merata: lingkungan genre yang paling jarang dipakai
            used = list(env_of_scene.values())
            cand = [x for x in envs if x != prev] or envs
            e = min(cand, key=lambda x: (used.count(x), envs.index(x)))
        env_of_scene[k] = e
        variant_of_scene[k] = _scene_variant(scene_text[k], ctx)
        prev = e
    if len(scenes) > 2 and not ctx_env[scenes[-1]]:   # penutup tanpa petunjuk: kembali ke pembuka (bingkai cerita)
        env_of_scene[scenes[-1]] = env_of_scene[scenes[0]]
    scene_len = {k: scene_of.count(k) for k in scenes}
    home = set((ctx.get("partner_outfit") or {}).get("rg-partner-rumah", []))
    partner_in = {k: bool(partner) and (partner_forced or _hits(scene_text[k], ctx.get("partner_keywords") or []) > 0
                                        or env_of_scene[k] in home) for k in scenes}
    info["scenes"] = [{"env": env_of_scene[k], "kontekstual": ctx_env[k], **variant_of_scene[k]} for k in scenes]
    est = sum(len(t.split()) for t in segs) / 2.1
    info["durasi_perkiraan"] = round(est, 1)
    if not voice and est > 90:
        info.setdefault("catatan", []).append(f"perkiraan {est:.0f} dtk > 90 dtk: pertimbangkan dipecah jadi serial")

    segments, claims, used_moves, used_actions, used_exprs = [], [], [], [], []
    director = None
    if casting == "auto":                        # Character Recognition + Multi-Character Scene (cast_director.py)
        import cast_director as CD
        director = CD.CastDirector(genre, g, chars, acts, exprs, char, partner, ctx.get("partner_keywords"),
                                   wide_frac=_wide_char_frac)
        info["pemahaman"] = director.understand(segs)      # pra-baca seluruh naskah: nama, peran, tokoh "aku", dialog
    info["cast"] = []
    VA_H = None
    if voice:
        import voice_analysis as VA
        VA_H = VA.MOOD_HINTS
    for i, text_i in enumerate(segs):
        beat, expr, act, gest, strong = _classify(text_i, i, n)
        pr = prosody[i]
        if pr and not strong and VA_H:           # makna lemah -> ikuti suasana suara
            h = VA_H.get(pr["mood"], {})
            expr, act = h.get("expression", expr), h.get("action", act)
        if pr and pr.get("mood") == "khidmat":
            gest = "none"
        if religious:
            gest = "none" if beat in ("penutup", "dampak") else gest
        if act in used_actions[-2:] and act not in ("talk",):   # jangan ulang aksi yang sama berturut-turut
            act = "talk" if act != "explain" else "berbicara"
        act = act if act in acts else "talk"
        expr = expr if expr in exprs else "serius"
        if len(used_exprs) >= 2 and used_exprs[-1] == used_exprs[-2] == expr and beat != "penutup":
            expr = {"serius": "yakin", "tenang": "bijaksana", "misterius": "tajam", "tajam": "yakin"}.get(expr, "serius")
        used_actions.append(act)
        used_exprs.append(expr)
        sc = scene_of[i]
        first_in_scene = i == 0 or scene_of[i - 1] != sc
        # 9:16: narator tunggal tampil MEDIUM (wajah & gestur terbaca di layar ponsel). Wide hanya untuk membuka
        # adegan yang berisi >= 2 kalimat (establishing), adegan berdua, dan penutup.
        two = partner_in[sc] and beat in ("konteks", "contoh", "dampak", "pelajaran")
        framing = "medium"
        if beat == "penutup" or (first_in_scene and (scene_len[sc] >= 2 or two) and
                                 beat not in ("hook", "klimaks", "pembalikan")):
            framing = "wide"
        if fmt != "vertical" and first_in_scene and beat != "hook":
            framing = "wide"                     # 16:9 / 1:1: ruang horizontal cukup untuk establishing
        if (framing == "wide" and fmt == "vertical" and not two and beat != "penutup"
                and _wide_char_frac(env_of_scene[sc], fmt) < WIDE_MIN_FRAC):
            framing = "medium"                   # lingkungan sangat luas: narator terlalu kecil di wide
        opts = CAMERA_FOR.get(beat, [("drift", 0.05)])
        recent = used_moves[-3:]
        move, amt = next(((m, a) for m, a in opts if m not in recent), opts[0])
        if move == (used_moves[-1] if used_moves else None):
            move = next(m for m in FALLBACK_MOVES if m not in recent)
        used_moves.append(move)
        cast = [{"char": char, "stage": "center", "action": act, "speaking": True, "expression": expr}]
        if gest != "key":
            cast[0]["gestures"] = gest
        if expr in ("serius", "tenang") and beat in ("pembalikan", "klimaks"):
            cast[0]["expression_to"], cast[0]["change_at"] = "tajam", 0.6
        planned = director.plan(text_i, beat, sc, env_of_scene[sc], fmt, dict(cast[0])) if director else None
        if planned is not None:                  # tokoh cerita / campuran / simbolis menggantikan shot narator tunggal
            cast, framing = planned["cast"], planned["framing"]
        info["cast"].append({"mode": planned["mode"] if planned else "narator",
                             "roles": planned["roles"] if planned else []})
        if planned is None and partner and two and framing == "wide":
            pid_ = partner
            if partner == "rg-partner":          # busana Laras mengikuti tempat (desain tetap)
                pid_ = next((c for c, es in (ctx.get("partner_outfit") or {}).items()
                             if env_of_scene[sc] in es and c in chars), partner)
            cast[0]["stage"] = "left"
            cast.append({"char": pid_, "stage": "right", "action": "idle", "speaking": False,
                         "expression": "berpikir" if beat != "dampak" else "sedih"})
        # hindari jump cut: shot lanjutan dengan lingkungan & framing sama -> komposisi sepertiga (kiri/kanan bergantian)
        if (len(cast) == 1 and segments and segments[-1]["shot"]["cast"]
                and segments[-1]["shot"]["env"] == env_of_scene[sc] and segments[-1]["shot"]["shot"] == framing):
            prev_dx = float(segments[-1]["shot"]["cast"][0].get("dx", 0.0))
            cast[0]["dx"] = -0.35 if prev_dx > 0 else 0.35
        shot = {"env": env_of_scene[sc], "shot": framing, "cast": cast,
                **({"formation": planned["formation"]} if planned and planned.get("formation") else {}),
                "camera": {"move": move, "amount": amt},
                "transition": "cut" if (i == 0 or not first_in_scene) else TRANSITION_FOR.get(beat, "fade")}
        if variant_of_scene[sc]:
            shot["env_variant"] = dict(variant_of_scene[sc])
            if variant_of_scene[sc].get("cuaca") in ("hujan", "badai"):
                shot.pop("particles", None)      # hujan/badai: partikel hujan & kilat ditambahkan otomatis oleh renderer
        chap = _chapter(text_i)
        series = _series(text_i)
        num = NUM.search(text_i)
        if chap:
            n_, title_, ordw, nxt = chap
            ov = {"type": "chapter", "number": n_, "text": title_, "at_word": ordw}
            if nxt:
                ov["until_word"] = nxt
            shot["overlay"] = [ov]
            shot["transition"] = "dip" if i else "cut"
        elif series:
            items = [{"text": it[:1].upper() + it[1:], "at_word": it.split()[0]} for it in series[:6]]
            shot["overlay"] = [{"type": "list", "position": "top", "at_word": series[0].split()[0], "items": items}]
        elif num and any(ch.isdigit() for ch in num.group(1)) and not _is_year(text_i, num):
            ov = {"type": "stat", "value": num.group(1).strip(), "label": _key_phrase(text_i, 4)[:28] or "FAKTA",
                  "position": "upper"}
            if g.get("factual"):
                ov["source"] = "ISI SUMBER (wajib)"
            shot["overlay"] = [ov]
        elif _comparison(text_i):                 # perbandingan dua hal -> timbangan, bukan narator saja
            shot["overlay"] = [_comparison(text_i)]
        elif beat in ("pembalikan", "klimaks", "pelajaran", "solusi") and i > 0:
            kp = _key_phrase(text_i)
            if kp:                                   # tipografi kinetik: kata muncul tepat saat diucapkan
                shot["overlay"] = [{"type": "kinetic", "text": kp.title(), "position": "top",
                                    "at_word": kp.split()[0].lower(), "emphasis": [kp.split()[-1].lower()]}]
        elif text_i.rstrip().endswith("?") and i > 0:
            shot["overlay"] = [{"type": "icon", "icon": "question", "position": "top", "scale": 0.22,
                                "at_word": text_i.split()[0].strip(",.?!").lower()}]
        if first_in_scene and MOOD_PARTICLES.get(mood) and "env_variant" not in shot:
            shot["particles"] = {"type": MOOD_PARTICLES[mood], "density": 0.8}
        if beat in ("hook", "klimaks", "misteri", "penutup") and MOOD_LIGHT.get(mood):
            shot["light"] = {"type": MOOD_LIGHT[mood], "strength": 0.25}
        if beat in SFX_FOR:
            shot["sfx"] = SFX_FOR[beat]
        who = ""
        if planned:
            who = f"[{planned['mode']}: " + ", ".join(r["role"] + ("×" + str(r["count"]) if r["count"] > 1 else "")
                                                     for r in planned["roles"]) + "] "
        seg = {"id": f"s{i + 1}", "beat": beat, "text": text_i,
               "meaning": f"{beat}: {who}{'suara ' + pr['mood'] + ', ' if pr else ''}{text_i[:70]}", "shot": shot}
        segments.append(seg)
        if g.get("factual"):
            claims.append({"claim": text_i, "type": "fakta", "sources": []})

    proj = {"project": {"id": pid, "title": title, "format": fmt, "genre": genre,
                        "audience": "Penonton umum 18–35, Indonesia",
                        "voice": ({"provider": "file", "file": "voice" + Path(voice).suffix.lower(), "keep_timing": True,
                                   "prosody_drive": True} if voice else {"provider": "mbrola", "prosody_drive": True}),
                        "music": ({"mood": music, "bpm": 72 if music in ("hopeful", "uplifting", "romantic") else 66,
                                   "volume": 0.18} if music else {"enabled": False}),
                        "sfx": {"auto": True, "volume": 1.0}},
            "research": {"verified": False, "claims": claims,
                         "notes": ("WAJIB: isi sumber nyata tiap klaim, pisahkan fakta/interpretasi/opini, hapus kalimat "
                                   "yang tidak bisa dibuktikan, lalu set verified: true." if g.get("factual")
                                   else "Genre non-faktual: tanpa klaim data.")},
            "segments": segments}
    info["prosody"] = [p and {k: p[k] for k in ("tempo", "intensity", "intonation", "mood", "energy_factor")}
                       for p in prosody]
    return proj, info


def write_project(proj: dict, voice: str | None, force: bool = False) -> Path:
    import yaml
    pid = proj["project"]["id"]
    pdir = REPO_ROOT / "projects" / pid
    pf = pdir / "project.yaml"
    if pf.exists() and not force:
        raise FileExistsError(f"{pf} sudah ada — pakai --force untuk menimpa (versi lama disimpan sebagai .bak)")
    pdir.mkdir(parents=True, exist_ok=True)
    if voice:
        dst = pdir / proj["project"]["voice"]["file"]
        if not (dst.exists() and Path(voice).resolve() == dst.resolve()):   # suara sudah di folder proyek: biarkan
            shutil.copy2(voice, dst)
    if pf.exists():
        shutil.copy2(pf, pf.with_suffix(".yaml.bak"))
    head = (f"# RUANG GENESIS — dibuat otomatis oleh auto_project.py. Sunting bebas, lalu:\n"
            f"#   python3 .claude/skills/ruang-genesis/scripts/render.py projects/{pid}/project.yaml --draft\n"
            f"#   python3 .claude/skills/ruang-genesis/scripts/render.py projects/{pid}/project.yaml\n")
    pf.write_text(head + yaml.safe_dump(proj, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
    return pf


def main():
    ap = argparse.ArgumentParser(description="Naskah (+ voice-over) -> project.yaml otomatis")
    ap.add_argument("--id", required=True)
    ap.add_argument("--title", required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="file naskah .txt/.md")
    src.add_argument("--script", help="naskah langsung sebagai teks")
    ap.add_argument("--voice", help="voice-over pengguna (wav/mp3/m4a)")
    ap.add_argument("--genre")
    ap.add_argument("--topic", default="", help="perintah pengguna, membantu deteksi genre")
    ap.add_argument("--format", default="vertical", choices=["vertical", "horizontal", "square"])
    ap.add_argument("--char", default="auto", help="auto = varian resmi Sang Don sesuai genre")
    ap.add_argument("--partner", default="auto", help="auto = Laras bila naskah tentang pasangan; 'none' = tanpa")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--music", default=None, help="mood musik latar (dark, mystery, hopeful, ...); default: tanpa musik")
    ap.add_argument("--cast", default="auto", choices=["auto", "narrator"],
                    help="auto = tokoh dikenali dari naskah (multi-karakter); narrator = hanya narator (perilaku lama)")
    a = ap.parse_args()
    text = Path(a.text).read_text(encoding="utf-8") if a.text else a.script
    partner = None if a.partner in ("none", "") else a.partner
    proj, info = build_project(a.id, a.title, text, a.genre, a.voice, a.format, a.char, partner, a.topic, a.music,
                               a.cast)
    pf = write_project(proj, a.voice, a.force)
    import render as R
    errs, warns = R.validate_project(proj, pf.parent)
    print(f"proyek : {pf}")
    print(f"genre  : {info['genre']} | {info['segments']} shot"
          + (f" | voice {info['voice']['duration']} dtk" if info["voice"] else " | voice: TTS"))
    for s, p, cm in zip(proj["segments"], info["prosody"], info["cast"]):
        who = " + ".join(f"{c['char']}:{c['action']}/{c['expression']}" for c in s["shot"]["cast"]) or "(tanpa figur)"
        if s["shot"].get("formation"):
            fm = s["shot"]["formation"][0]
            who += " + formasi " + "/".join(fm.get("chars") or [fm["char"]]) + f":{fm.get('action', 'still')}"
        print(f"  {s['id']:4s} {s['beat']:10s} {s['shot']['env']:18s} {s['shot']['shot']:6s} "
              f"{s['shot']['camera']['move']:11s} {cm['mode']:9s} {who}"
              + (f" [{p['mood']}, x{p['energy_factor']}]" if p else ""))
    for k, sc in enumerate(info.get("scenes", [])):
        extra = ", ".join(f"{a}={b}" for a, b in sc.items() if a not in ("env", "kontekstual"))
        print(f"  adegan {k + 1}: {sc['env']} ({'dari naskah' if sc['kontekstual'] else 'genre'})"
              + (f" [{extra}]" if extra else ""))
    for nt in info.get("catatan", []):
        print("  CATATAN:", nt)
    for w in warns:
        print("  PERINGATAN:", w)
    for e in errs:
        print("  GALAT:", e)
    if R.genres()["genres"][info["genre"]].get("factual"):
        print("  CATATAN: genre faktual — isi research.claims[].sources lalu verified: true sebelum render.")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
