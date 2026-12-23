"""RUANG GENESIS — Sutradara Pemeran Universal (Script Understanding + Character Recognition + Character Mapping +
Multi-Character Scene). Berlaku untuk SEMUA jenis narasi: sejarah, perang, bisnis, ekonomi, politik, psikologi,
motivasi, agama, pendidikan, storytelling fiksi, berita, investigasi, tutorial, iklan, orang pertama, dialog, …

Pengenalan tokoh berlapis (data di config/roles.yaml; tidak bergantung pada satu daftar kata kunci):
  1. Peran terkurasi (sinonim profesi/jabatan/peran sosial) + makna tersirat ("memeriksa pasien" -> dokter).
  2. Indeks Character Bible otomatis: setiap nama/ID karakter di references/characters.yaml dikenali
     ("pemadam kebakaran", "astronot", "samurai", …) — menambah karakter = menambah kosakata, tanpa kode.
  3. Peradaban/bangsa dari field `civ` Character Bible: "pasukan Mongol" -> pemanah berkuda Mongol,
     "raja Sparta" -> raja_sparta; kelompok kolonial dari `peoples`.
  4. Morfologi kata pelaku bahasa Indonesia: pe-/peN- ("penari", "pendaki"), -wan/-wati ("relawan",
     "budayawan"), frasa kepala ("ahli gizi", "kepala desa", "pemain biola") -> ranah makna -> karakter terdekat.
  5. Nama orang: gelar ("Pak Budi", "Bu Siti", "Jenderal Sudirman", "Sultan Agung"), nama tanpa gelar sebagai
     subjek, aposisi yang mengikat nama ke peran untuk seluruh naskah ("Budi, seorang nelayan", "Budi bekerja
     sebagai sopir", "nelayan bernama Budi"); setiap nama mendapat karakter tetap yang berbeda dari nama lain.
  6. Narasi orang pertama: "aku/saya" dalam kalimat naratif = tokoh utama (perannya dari "Saya seorang perawat").
  7. Dialog: pembicara dari atribusi ("…," kata Budi / Budi berkata, "…" / BUDI: …) -> berbicara.
  8. Rujukan kata ganti (ia/dia/beliau/mereka) <= 2 kalimat; negasi & kiasan diabaikan; tempat bukan tokoh.
  9. Tanpa tokoh disebut pada kalimat naratif: orang yang wajar ada di lingkungan itu (`env_roles`).
Komposisi: narator / ilustrasi / campuran / simbolis (nabi & rasul tidak pernah divisualkan), interaksi 2 tokoh,
kelompok kecil, kerumunan; kegiatan & ekspresi dari makna kalimat; satu peran/nama = satu karakter tetap.
Semua tokoh memakai karakter Stickman 2.5D RUANG GENESIS (Character Bible) — renderer tidak diubah.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from common import CONFIG_DIR, load_yaml

SUFFIX = r"(?:nya|ku|mu|lah|kah|pun)?"
PRONOUN_SINGLE = re.compile(r"(?<![a-z])(ia|dia|beliau)(?![a-z])")
# pembeda individu sesudah nama peran: "investor muda" lalu "investor senior" = dua orang berbeda
DISTINCT_MODS = {"muda", "senior", "tua", "junior", "baru", "lama", "veteran", "lain", "lainnya", "kedua", "pertama"}
PRONOUN_GROUP = re.compile(r"(?<![a-z])(mereka|keduanya|ketiganya|semuanya)(?![a-z])")
QUOTE = re.compile(r"[\"“”]")
DISTRESS = {"menunduk", "cry", "sigh", "putus_asa", "menyerah", "gasp", "wipe_sweat", "panik"}
NO_CONTACT = {"point_at", "argue", "bow_to", "talk_to", "listen_to"}   # interaksi berjarak (tanpa sentuhan)
LOCOMOTION = {"walk", "run", "march", "jog", "stroll", "sneak", "tiptoe", "limp", "stomp", "walk_tired", "walk_happy",
              "stumble", "walk_in", "walk_out", "pace", "jump_forward"}
VERBISH = re.compile(r"^(me|ber|ter|di|men|mem|meng|meny|se)[a-z]{3,}$")
AUX = {"adalah", "sedang", "masih", "sudah", "telah", "tidak", "tak", "pun", "selalu", "akhirnya", "lalu", "kemudian",
       "pernah", "baru", "hanya", "juga", "segera", "langsung", "tetap", "mulai", "ingin", "harus", "bisa", "akan",
       "yang", "berkata", "bertanya", "menjawab"}
# kata umum berhuruf kapital di awal kalimat yang bukan nama orang
COMMON = {"malam", "pagi", "siang", "sore", "hari", "suatu", "sementara", "mereka", "ia", "dia", "di", "ke", "dari",
          "dan", "tetapi", "tapi", "namun", "ketika", "saat", "setelah", "sebelum", "kemudian", "lalu", "akhirnya",
          "itulah", "inilah", "ini", "itu", "para", "seorang", "sang", "semua", "setiap", "banyak", "kita", "kamu",
          "anda", "kami", "aku", "saya", "pertama", "kedua", "ketiga", "keputusan", "orang", "jangan", "mari",
          "jadi", "maka", "karena", "sebab", "bahkan", "ternyata", "justru", "dalam", "pada", "bagi", "untuk",
          "dengan", "tanpa", "apa", "siapa", "mengapa", "kenapa", "bagaimana", "apakah", "dulu", "kini", "sekarang",
          "tahun", "bulan", "abad", "zaman", "era", "kisah", "cerita", "inilah", "begitulah", "tidak", "bukan",
          "hanya", "sejak", "hingga", "sampai", "selama", "tiba-tiba", "perlahan", "sejarah", "bab", "episode",
          "setahun", "sebulan", "seminggu", "sehari", "semalam", "tadi", "besok", "kemarin", "nanti", "pukul",
          "jam", "dahulu", "kelak", "esok", "lusa", "dengan", "tanpa", "kini", "percayalah", "ingatlah", "lihatlah"}
CLITIC = re.compile(r"(nya|lah|kah|pun|ku|mu)$")


def _rx(phrase: str) -> re.Pattern:
    return re.compile(r"(?<![a-z])" + re.escape(phrase) + SUFFIX + r"(?![a-z])")


def load_roles() -> dict:
    return load_yaml(CONFIG_DIR / "roles.yaml")


@dataclass
class Mention:
    role: str                     # peran roles.yaml, atau dinamis: char:<id> civ:<id> morph:<frasa> name:<Nama> __aku
    pos: int                      # urutan sebutan (subjek lebih dulu)
    count: int = 1                # 1 tunggal, 2–3 kelompok kecil
    crowd: bool = False           # kerumunan besar -> formation
    female: bool = False
    source: str = "keyword"       # keyword | cue | bible | civ | morph | name | aku | coref | narrator | partner | env
    generic: bool = False
    text: str = ""
    chain: list = field(default_factory=list)    # rantai karakter khusus (peran dinamis)
    action: str | None = None     # aksi khas ranah (morfologi)
    speaking: bool = False        # pembicara dialog
    chars: list = field(default_factory=list)    # karakter terpilih (1 per anggota)


class CastDirector:
    def __init__(self, genre: str, genre_cfg: dict, chars: dict, actions: set, expressions: set, narrator: str,
                 partner: str | None, partner_keywords: list | None = None, wide_frac=None, roles: dict | None = None):
        self.R = roles or load_roles()
        self.genre, self.g = genre, genre_cfg
        self.chars, self.acts, self.exprs = chars, actions, expressions
        self.narrator, self.partner = narrator, partner
        self.partner_keywords = [k for k in (partner_keywords or []) if len(k.split()) <= 2]
        self.wide_frac = wide_frac or (lambda env, fmt: 0.22)
        self.religious = bool(genre_cfg.get("religious"))
        self.binding: dict[tuple, str] = {}          # (peran, perempuan) -> karakter (konsisten satu proyek)
        self.last_action: dict[str, str] = {}        # karakter -> aksi shot sebelumnya
        self.window: list[list[Mention]] = []        # tokoh 3 kalimat terakhir, terbaru dulu (rujukan kata ganti)
        self.scene = None
        self.names: dict[str, dict] = {}             # Nama -> {role, female, char} dari pemahaman naskah
        self.mid_names: set = set()
        self.role_mod: dict[str, str] = {}           # peran -> pembeda pertama ("muda") untuk mengenali tokoh kedua                  # kata kapital di TENGAH kalimat (bukti kuat sebuah nama)
        self.protagonist: dict | None = None         # tokoh "aku/saya"
        self.active_civ: tuple | None = None         # (civ, umur kalimat) peradaban yang sedang diceritakan
        self.head_bind: dict[str, list] = {}         # kata kepala -> karakter yang sudah disebut ("ksatria" -> ksatria_norman)
        self._compile()

    # ------------------------------------------------------------------ kompilasi leksikon
    def _compile(self):
        R = self.R
        self.kw = []                                   # (frasa, peran, kolektif?, perempuan?)
        for role, d in R["roles"].items():
            groups = set(d.get("group_words") or [])
            fem = set(d.get("female_words") or [])
            for k in dict.fromkeys(list(d.get("keywords") or []) + list(fem)):
                self.kw.append((k, role, k in groups, k in fem))
            for k in groups - set(d.get("keywords") or []):
                self.kw.append((k, role, True, False))
        if self.partner:
            for k in self.partner_keywords:
                self.kw.append((k, "__partner", False, True))
        self.kw.sort(key=lambda x: -len(x[0]))
        self.kw_rx = [(_rx(k), k, r, gr, fe) for k, r, gr, fe in self.kw]
        self.cues = sorted(((c, r) for r, d in R["roles"].items() for c in d.get("cues") or []), key=lambda x: -len(x[0]))
        self.cue_rx = [(_rx(c), c, r) for c, r in self.cues]
        self.ignore_rx = [_rx(p) for p in R.get("ignore_phrases") or []]
        self.nofig_rx = [_rx(p) for p in R.get("no_figure") or []]
        self.narr_rx = [_rx(p) for p in R.get("narrator_refs") or []]
        self.inter = []
        for it in R.get("interactions") or []:
            for v in it["verbs"]:
                self.inter.append((_rx(v), v, it, False))
            for v in it.get("passive") or []:
                self.inter.append((_rx(v), v, it, True))
        self.inter.sort(key=lambda x: -len(x[1]))
        self.activ = [(_rx(v), v, a["action"]) for a in R.get("activities") or [] for v in a["verbs"]]
        self.emo = sorted(((_rx(w), w, e) for w, e in (R.get("emotions") or {}).items()), key=lambda x: -len(x[1]))
        self.ana_rx = [_rx(w) for w in R.get("analytic_markers") or []]
        self.nar_rx = [_rx(w) for w in R.get("narrative_markers") or []]
        # Indeks Character Bible: nama & ID setiap karakter -> karakter itu sendiri
        bible = []
        for cid, c in self.chars.items():
            if cid.startswith("rg-") or c.get("category") in ("utama", "utama_variasi", "figuran"):
                continue
            name = re.sub(r"\(.*?\)", " ", str(c.get("name", ""))).lower()
            phrases = {cid.replace("_", " ")} | {p.strip() for p in re.split(r"[/—–,]| - ", name)}
            for p in phrases:
                p = re.sub(r"[^a-z ]", " ", p)
                p = re.sub(r"\s+", " ", p).strip()
                if len(p) >= 4 and p not in COMMON:
                    bible.append((p, cid))
        bible.sort(key=lambda x: -len(x[0]))
        self.bible_rx = [(_rx(p), p, cid) for p, cid in bible]
        self.bible_multi = [(rx, p, cid) for rx, p, cid in self.bible_rx if len(p.split()) >= 2]
        # satu daftar gabungan: frasa terpanjang menang lintas sumber ("ibu rumah tangga" > "ibu")
        self.lex_rx = sorted([(rx, k, "role", r, gr, fe) for rx, k, r, gr, fe in self.kw_rx] +
                             [(rx, p, "bible", cid, False, False) for rx, p, cid in self.bible_rx],
                             key=lambda x: (-len(x[1]), x[2] != "role"))
        # Peradaban/bangsa dari field civ
        self.civ_chars: dict[str, list] = {}
        for cid, c in self.chars.items():
            if c.get("civ"):
                self.civ_chars.setdefault(c["civ"], []).append((cid, str(c.get("unit", ""))))
        aliases = dict(R.get("civ_aliases") or {})
        for civ in self.civ_chars:
            for tok in civ.split("_"):
                if len(tok) >= 4 and tok not in ("kerajaan", "kekaisaran", "dinasti", "baru", "barat", "ordo", "islam"):
                    aliases.setdefault(tok, civ)
        self.civ_rx = sorted(((_rx(a), a, civ) for a, civ in aliases.items() if civ in self.civ_chars),
                             key=lambda x: -len(x[1]))
        self.peoples_rx = [(_rx(a), a, cs) for a, cs in (R.get("peoples") or {}).items()]
        # kosakata dikenal (untuk membedakan nama orang dari kata umum)
        known = set(COMMON)
        for k, *_ in self.kw:
            known.update(k.split())
        for p, _ in bible:
            known.update(p.split())
        for lst in ("analytic_markers", "narrative_markers", "plural_markers", "negations", "similes", "female_hints"):
            for k in R.get(lst) or []:
                known.update(k.split())
        self.known = known
        self.domains = R.get("domains") or []
        self.male_names = set(R.get("male_names") or [])

    # ------------------------------------------------------------------ util
    @staticmethod
    def _norm(text: str) -> str:
        t = text.lower().replace("’", "'")
        t = re.sub(r"[“”\"]", " ", t)
        t = re.sub(r"[^\w\s'-]", " ", t)
        return re.sub(r"\s+", " ", t).strip()

    @staticmethod
    def _before(t: str, pos: int, n: int = 3) -> list[str]:
        return t[:pos].split()[-n:]

    def no_figure(self, text: str) -> bool:
        t = self._norm(text)
        if any(rx.search(t) for rx in self.nofig_rx):
            return True
        if self.religious:                                   # nama nabi di genre religi: tidak pernah divisualkan
            return any(_rx(n).search(t) for n in self.R.get("prophet_names") or [])
        return False

    def _domain(self, *words) -> dict | None:
        for d in self.domains:
            for w in words:
                if w and any(r in w for r in d["roots"]):
                    return d
        return None

    def _role_of_phrase(self, phrase: str) -> dict | None:
        """Frasa peran bebas ("nelayan", "penari muda", "ahli gizi") -> {role, chain, action, female}."""
        p = self._norm(phrase)
        if not p:
            return None
        for rx, k, role, _g, fem in self.kw_rx:
            if role != "__partner" and rx.match(p):
                return {"role": role, "chain": [], "action": None, "female": fem}
        for rx, k, cid in self.bible_rx:
            if rx.match(p):
                return {"role": "char:" + cid, "chain": [cid], "action": None, "female": False}
        w = p.split()
        d = self._domain(*w[:2])
        if d and (w[0].startswith("pe") or w[0].endswith(("wan", "wati", "man")) or w[0] in (self.R.get("agent_heads") or [])):
            return {"role": "morph:" + w[0], "chain": d["chars"], "action": d.get("action"), "female": w[0].endswith("wati")}
        return None

    def _pool_char(self, female: bool, avoid: set) -> str:
        pool = self.R.get("person_pool_f" if female else "person_pool_m") or ["pria_modern"]
        pool = [c for c in pool if c in self.chars]
        taken = {v.get("char") for v in self.names.values()} | avoid
        return next((c for c in pool if c not in taken), pool[0])

    # ------------------------------------------------------------------ pemahaman naskah (pra-baca seluruh naskah)
    def understand(self, sentences: list[str]) -> dict:
        """Baca seluruh naskah dulu: nama + perannya (aposisi), tokoh 'aku', dialog, sudut pandang."""
        R = self.R
        full = " ".join(sentences)
        titles = R.get("titles") or {}
        for s in sentences:                                   # kata kapital di tengah kalimat = bukti nama
            for m in re.finditer(r"(?<=[a-z,]\s)([A-Z][a-z]{2,})", s):
                if m.group(1).lower() not in self.known and m.group(1).lower() not in set(R.get("ne_stop") or []):
                    self.mid_names.add(m.group(1))
        fem_names = set(R.get("female_names") or [])
        for s in sentences:
            for name, title, _pos in self._names_in(s):
                info = self.names.setdefault(name, {"role": None, "female": None, "char": None, "title": title})
                tt = titles.get((title or "").lower(), {}) if title else {}
                if tt.get("role") and not info["role"]:
                    info["role"] = {"role": tt["role"], "chain": [], "action": None, "female": tt.get("gender") == "f"}
                if tt.get("gender"):
                    info["female"] = tt["gender"] == "f"
                elif info["female"] is None and name.split()[0].lower() in fem_names:
                    info["female"] = True
        # aposisi: "Budi, seorang nelayan" / "Budi adalah guru" / "Budi bekerja sebagai sopir" / "nelayan bernama Budi"
        for name, info in self.names.items():
            esc = re.escape(name)
            pats = [esc + r"\s*,\s*(?:seorang|sang|si)?\s*([a-z]+(?:\s[a-z]+)?)",
                    esc + r"\s+(?:adalah|merupakan)\s+(?:seorang\s+)?([a-z]+(?:\s[a-z]+)?)",
                    esc + r"[^.]{0,20}?(?:bekerja|berprofesi|menjabat)\s+sebagai\s+(?:seorang\s+)?([a-z]+(?:\s[a-z]+)?)",
                    r"([a-z]+(?:\s[a-z]+)?)\s+(?:yang\s+)?bernama\s+" + esc]
            for pat in pats:
                m = re.search(pat, full)
                if m:
                    r = self._role_of_phrase(m.group(1)) or self._role_of_phrase(m.group(1).split()[-1])
                    if r:
                        info["role"] = r
                        if r.get("female"):
                            info["female"] = True
                        break
        fp = "|".join(R.get("first_person") or ["aku", "saya"])
        narr = " ".join(re.sub(r"[\"“][^\"”]*[\"”]", " ", s) for s in sentences
                        if not re.match(r"^\s*[A-Z][A-Z]+(?:\s[A-Z][A-Z]+)?\s*:", s))   # tanpa ucapan tokoh
        m = re.search(r"(?<![a-z])(?:" + fp + r")\s+(?:adalah\s+|bekerja\s+sebagai\s+|berprofesi\s+sebagai\s+)?"
                      r"(?:seorang\s+)?([a-z]+(?:\s[a-z]+)?)", self._norm(narr))
        n_fp = len(re.findall(r"(?<![a-z])(?:" + fp + r")(?![a-z])", self._norm(narr)))
        if n_fp:
            r = (self._role_of_phrase(m.group(1)) if m else None) or (self._role_of_phrase(m.group(1).split()[0]) if m else None)
            self.protagonist = r or {"role": "__aku", "chain": [], "action": None, "female": False}
        quotes = sum(1 for s in sentences if QUOTE.search(s) or re.match(r"^[A-Z][A-Za-z]+\s*:", s))
        pov = "orang pertama" if n_fp >= 2 else ("banyak sudut pandang" if len(self.names) >= 3 and quotes else
                                                 "orang ketiga")
        return {"tokoh_bernama": {n: {"peran": (i["role"] or {}).get("role", "orang"), "perempuan": bool(i["female"])}
                                  for n, i in self.names.items()},
                "tokoh_aku": (self.protagonist or {}).get("role"), "kalimat_dialog": quotes, "sudut_pandang": pov}

    def _names_in(self, text: str) -> list[tuple[str, str | None, int]]:
        """Nama orang di kalimat: [(Nama, gelar|None, posisi)]. Tempat, hari, bangsa & kata umum disaring."""
        R = self.R
        titles = {k.lower() for k in (R.get("titles") or {})}
        fem_names = set(R.get("female_names") or [])
        stop = set(R.get("ne_stop") or [])
        places = set(R.get("place_preps") or [])
        out = []
        sm = re.match(r"^\s*([A-Z][A-Z]+(?:\s[A-Z][A-Z]+)?)\s*:", text)          # format naskah: "BUDI: ..."
        if sm and sm.group(1).lower() not in stop:
            out.append((sm.group(1).title(), None, 0))
        toks = [(m.group(0), m.start()) for m in re.finditer(r"[A-Za-z][A-Za-z'’]*\.?", text)]
        i = 0
        while i < len(toks):
            w, pos = toks[i]
            wl = w.lower().rstrip(".")
            title = None
            j = i
            if wl in titles and i + 1 < len(toks) and toks[i + 1][0][:1].isupper():
                title, j = w.rstrip("."), i + 1
            if not toks[j][0][:1].isupper() or toks[j][0].isupper() and len(toks[j][0]) > 1 and title is None:
                i += 1
                continue
            k = j
            parts = []
            while k < len(toks) and toks[k][0][:1].isupper() and len(parts) < 3:
                lw = toks[k][0].lower().rstrip(".")
                if lw in stop or (lw in self.known and not parts and title is None):
                    break
                if title is None and not parts and (
                        (len(lw) > 5 and CLITIC.search(lw)) or                   # "Atasannya", "Percayalah"
                        (lw.startswith("pe") and len(lw) >= 6 and lw not in fem_names) or   # "Penonton", "Pedagang"
                        VERBISH.match(lw)):                                       # "Menjelang", "Berbeda"
                    break
                parts.append(toks[k][0].rstrip("."))
                k += 1
            if not parts:
                i = max(i + 1, k)
                continue
            prev = toks[i - 1][0].lower() if i > 0 else ""
            name = " ".join(parts)
            if any(p.lower() in stop for p in parts) or (prev in places and title is None):
                i = k
                continue
            if i == 0 and title is None and name not in self.names:          # awal kalimat (kapital bukan bukti nama):
                nxt = toks[k][0].lower() if k < len(toks) else ""              # nama umum, aposisi, "dan Nama", atau
                after = text[toks[k - 1][1] + len(toks[k - 1][0]):][:2]        # nama yang juga muncul di tengah kalimat
                joined = nxt in ("dan", "bersama", "serta", "beserta") and k + 1 < len(toks) and toks[k + 1][0][:1].isupper()
                first = parts[0].lower()
                known_name = first in fem_names or first in self.male_names or name in self.mid_names
                if not ((known_name and (VERBISH.match(nxt) or nxt in AUX)) or after.startswith(",") or joined):
                    i = k
                    continue
            out.append((name, title, pos))
            i = k
        return out

    # ------------------------------------------------------------------ pengenalan per kalimat
    def recognize(self, text: str, scene=None) -> list[Mention]:
        """Tokoh yang disebut/disiratkan/dirujuk kalimat, urut kemunculan. Memperbarui memori rujukan."""
        self.scene = scene
        R = self.R
        t = self._norm(text)
        dialog_line = re.match(r"^\s*[A-Z][A-Z]+(?:\s[A-Z][A-Z]+)?\s*:", text)
        # kalimat di dalam kutipan/ucapan tokoh: "aku/saya" milik pembicara, bukan tokoh utama
        narr_part = self._norm(re.sub(r"[\"“][^\"”]*[\"”]", " ", text)) if not dialog_line else ""
        redup = {m.group(1) for m in re.finditer(r"(?<![a-z])([a-z]+)-\1(?![a-z])", t)}
        t = re.sub(r"(?<![a-z])([a-z]+)-\1(?![a-z])", r"\1", t)          # "pekerja-pekerja" -> "pekerja" (jamak)
        taken = [False] * len(t)

        def take(a, b):
            taken[a:b] = [True] * (b - a)

        def free(a, b):
            return not any(taken[a:b])

        for rx in self.ignore_rx:
            for m in rx.finditer(t):
                take(m.start(), m.end())
        neg, sim = set(R.get("negations") or []), set(R.get("similes") or [])
        plural, crowd = set(R.get("plural_markers") or []), set(R.get("crowd_markers") or [])
        fem_hint, nums = set(R.get("female_hints") or []), R.get("numbers") or {}
        found: list[Mention] = []

        def count_of(prev, k="", group=False):
            cnt = 3 if (group or (k and k.split()[0] in redup) or any(w in plural for w in prev[-2:])) else 1
            for w in prev[-2:]:
                if w in nums:
                    cnt = int(nums[w])
            return cnt

        absent = set(R.get("absence_markers") or [])
        abstract, events = set(R.get("abstract_heads") or []), set(R.get("event_heads") or [])
        copulas = set(R.get("copulas") or [])

        def modifier(prev):
            """Kata peran sebagai pewatas kata benda abstrak/nominalisasi: "ekonomi rakyat", "pendapatan petani"."""
            if not prev:
                return False
            h = prev[-1]
            if h in events:
                return False
            return h in abstract or (len(h) > 6 and h.endswith("an") and h.startswith(("ke", "pe", "per")))

        def metaphor(pos):
            """"Pikiranmu adalah raja": kopula sebelum peran dan subjek sebelum kopula bukan tokoh/kata ganti orang."""
            words = t[:pos].split()
            cop = [i for i, w in enumerate(words) if w in copulas]
            if not cop:
                return False
            subj = " ".join(words[:cop[-1]])
            if re.search(r"(?<![a-z])(ia|dia|beliau|mereka|aku|saya|kamu|anda|kita|kami)(?![a-z])", subj):
                return False
            return not any(f.pos < pos for f in found) and not re.search(r"[A-Z]", text[:max(1, text.lower().find(
                words[cop[-1]]))][1:])

        def figurative(prev, pos=None):
            return any(w in neg for w in prev[-2:]) or any(w in sim for w in prev[-2:]) or \
                any(w in absent for w in prev[-2:]) or modifier(prev) or (pos is not None and metaphor(pos))

        # 0) Sang Don sebagai tokoh cerita
        for rx in self.narr_rx:
            m = rx.search(t)
            if m and free(m.start(), m.end()):
                take(m.start(), m.end())
                found.append(Mention("__narrator", m.start(), source="narrator", text=m.group(0)))
        # 1) peradaban/bangsa ("pasukan Mongol", "raja Sparta") — sebelum kata peran umum agar "pasukan" tidak ganda
        person_w = set(R.get("civ_person_words") or [])
        leader_w = set(R.get("civ_leader_words") or [])
        if self.active_civ:
            self.active_civ = (self.active_civ[0], self.active_civ[1] + 1)
        sent_civ = None
        for rx, alias, civ in self.civ_rx:
            for m in rx.finditer(t):
                if not free(m.start(), m.end()):
                    continue
                prev = self._before(t, m.start(), 3)
                if any(brx.search(t) and brx.search(t).start() <= m.start() < brx.search(t).end()
                       for brx, p, _cid in self.bible_multi if alias in p):
                    continue                                                 # frasa katalog lebih panjang menang
                if not any(w in person_w for w in prev[-2:]) or figurative(prev):
                    continue
                members = self.civ_chars[civ]
                lead = any(w in leader_w for w in prev[-2:])
                pick = [c for c, u in members if ("pemimpin" in u or "komandan" in u or "perwira" in u)] if lead else \
                       [c for c, u in members if not ("pemimpin" in u or "komandan" in u)]
                pick = pick or [c for c, _ in members]
                start = m.start() - len(" ".join(prev[-1:])) - 1
                take(max(0, start), m.end())
                cnt = 1 if lead else max(3, count_of(prev))
                head = prev[-1] if prev else ""
                found = [f for f in found if not (f.source == "keyword" and f.text.startswith(head))]
                found.append(Mention("civ:" + civ + (":lead" if lead else ""), max(0, start), cnt,
                                     any(w in crowd for w in prev) and not lead, False, "civ", False, m.group(0), pick))
                if head and head not in ("para", "orang", "bangsa", "rakyat", "kaum"):
                    self.head_bind[head] = pick                              # "para ksatria Eropa" -> "ksatria" nanti
                sent_civ = civ
        if sent_civ:
            self.active_civ = (sent_civ, 0)
        for rx, alias, cs in self.peoples_rx:
            for m in rx.finditer(t):
                prev = self._before(t, m.start(), 2)
                if free(m.start(), m.end()) and (any(w in person_w for w in prev) or alias in ("penjajah", "samurai")):
                    take(m.start(), m.end())
                    found.append(Mention("people:" + alias, m.start(), count_of(prev, group=alias == "penjajah"), False,
                                         False, "civ", False, m.group(0), list(cs)))
        # 2+3) peran terkurasi & indeks Character Bible — satu daftar, frasa terpanjang menang
        for rx, k, kind, role, group, fem in self.lex_rx:
            for m in rx.finditer(t):
                if not free(m.start(), m.end()):
                    continue
                prev = self._before(t, m.start(), 3)
                take(m.start(), m.end())
                if figurative(prev, m.start()):
                    continue                                                 # negasi/kiasan/pewatas: bukan tokoh
                hw = k.split()[0]
                if hw in self.head_bind and len(k.split()) == 1:            # tokoh yang sama dengan sebutan sebelumnya
                    found.append(Mention("head:" + hw, m.start(), count_of(prev, k, group), False, False, "coref",
                                         False, m.group(0), list(self.head_bind[hw])))
                    continue
                civ_ctx = sent_civ or (self.active_civ[0] if self.active_civ and self.active_civ[1] <= 3 else None)
                if civ_ctx and kind == "role" and role in ("tentara", "komandan"):     # pasukan peradaban aktif
                    units = self.civ_chars[civ_ctx]
                    lead_u = [c_ for c_, u in units if ("pemimpin" in u or "komandan" in u or "perwira" in u)]
                    sold_u = [c_ for c_, u in units if c_ not in lead_u]
                    found.append(Mention("civ:" + civ_ctx + (":lead" if role == "komandan" else ""), m.start(),
                                         1 if role == "komandan" else max(3, count_of(prev, k, group)), False, False,
                                         "civ", False, m.group(0), (lead_u if role == "komandan" else sold_u) or
                                         [c_ for c_, _ in units]))
                    continue
                if kind == "bible":
                    found.append(Mention("char:" + role, m.start(), count_of(prev, k), False, False, "bible", False,
                                         m.group(0), [role]))
                    continue
                d = R["roles"].get(role, {})
                if group and d.get("group_size"):
                    nums = dict(nums, __g=d["group_size"])
                    prev = prev + ["__g"]                                    # ukuran kelompok bawaan peran
                bound = any(b[0] == role for b in self.binding)
                mod = next((w for w in t[m.end():].split()[:1] if w.strip(".,;:!?") in DISTINCT_MODS), "")
                mod = mod.strip(".,;:!?")
                if role != "__partner" and (prev[-1:] == ["seorang"] and bound or
                                            mod and self.role_mod.get(role, mod) != mod):
                    role = role + "#2"                                       # "seorang X" lagi / "X senior" setelah
                elif mod:                                                    # "X muda" = orang lain (tokoh baru)
                    self.role_mod.setdefault(role, mod)
                cnt = count_of(prev, k, group)
                is_crowd = bool(d.get("crowd")) and (group or cnt > 1) or any(w in crowd for w in prev[-2:]) \
                    or k in crowd
                nxt = t[m.end():].split()[:2]
                female = fem or any(w in fem_hint for w in prev[-1:] + nxt[:1])
                found.append(Mention(role, m.start(), cnt, is_crowd, female, "partner" if role == "__partner" else "keyword",
                                     bool(d.get("generic")), m.group(0)))
        # 4) morfologi kata pelaku (pe-/peN-, -wan/-wati, "ahli/tukang/kepala X")
        stopw = set(R.get("agent_stopwords") or [])
        heads = set(R.get("agent_heads") or [])
        before_ok, after_ok = set(R.get("agent_context_before") or []), set(R.get("agent_context_after") or [])
        for m in re.finditer(r"[a-z][a-z'-]*", t):
            w, a, b = m.group(0), m.start(), m.end()
            if not free(a, b) or w in stopw or w in COMMON or (len(w) > 5 and CLITIC.search(w) and not
                                                                  w.endswith(("ku", "mu"))) or w.startswith("pernah"):
                continue
            if a >= 2 and taken[a - 2]:                                     # pewatas tokoh sebelumnya ("mahasiswa relawan")
                continue
            prev = self._before(t, a, 2)
            nxt_m = re.match(r"\s+([a-z][a-z'-]*)", t[b:])
            nxt = nxt_m.group(1) if nxt_m else ""
            if w in heads and nxt and nxt not in stopw and nxt not in COMMON:
                phrase, end = f"{w} {nxt}", b + nxt_m.end()
            elif (w.startswith("pe") and len(w) >= 6 and not w.endswith("an")) or \
                    (w.endswith(("wan", "wati")) and len(w) >= 6) or w in ("seniman", "teman", "paman", "bibi"):
                phrase, end = w, b
            else:
                continue
            nxt3 = t[b:].split()[:3]
            strong = any(p in before_ok for p in prev) or nxt in ("itu", "tersebut", "yang")
            ctx_ok = strong or any(x in after_ok or VERBISH.match(x) or x in AUX for x in nxt3)
            if not ctx_ok or figurative(prev, a):
                continue
            d = self._domain(*phrase.split()[::-1])
            if d is None and not strong and w not in heads:
                continue                                                     # pe-/-wan tanpa ranah & penentu: bukan pelaku
            fem = w.endswith("wati") or nxt in fem_hint
            take(a, end)
            cnt = 3 if d and d.get("group") else count_of(prev, w)
            found.append(Mention("morph:" + phrase, a, cnt, False, fem, "morph", False, phrase,
                                 list(d["chars"]) if d else [], d.get("action") if d else None))
        # 5) nama orang (+ gelar; peran dari aposisi di mana pun di naskah)
        for name, title, pos in self._names_in(text):
            info = self.names.setdefault(name, {"role": None, "female": None, "char": None, "title": title})
            if self.religious and name.split()[0].lower() in set(R.get("prophet_names") or []):
                continue
            nl = name.lower()
            for mm in re.finditer(re.escape(nl), t):                        # nama tidak dihitung ulang sebagai peran
                take(mm.start(), mm.end())
            r = info["role"] or {}
            found = [f for f in found if not (r and f.role == r.get("role") and f.source in ("keyword", "bible", "morph"))]
            found.append(Mention("name:" + name, t.find(nl) if nl in t else pos, 1, False, bool(info["female"]), "name",
                                 False, name, list(r.get("chain") or []), r.get("action")))
        # 6) narasi orang pertama ("aku/saya") dalam kalimat naratif (bukan di dalam ucapan tokoh lain)
        fp = set(R.get("first_person") or [])
        if any(re.search(r"(?<![a-z])" + w + r"(?![a-z])", narr_part) for w in fp) and not self.is_analytic(text, ""):
            pr = self.protagonist or {"role": "__aku", "chain": [], "action": None, "female": False}
            pos = min((t.find(w) for w in fp if re.search(r"(?<![a-z])" + w + r"(?![a-z])", t)), default=0)
            found = [f for f in found if f.role != pr.get("role")]
            found.append(Mention("__aku", pos, 1, False, bool(pr.get("female")), "aku", False, "aku",
                                 list(pr.get("chain") or []) or ([] if pr["role"] == "__aku" else ["__role:" + pr["role"]]),
                                 pr.get("action")))
        # 7) rujukan kata ganti: subjek "ia/dia/beliau/mereka" di awal kalimat selalu dirujuk (walau ada tokoh lain)
        head = t.split()[:4]
        subj_single = any(w in ("ia", "dia", "beliau") for w in head)
        subj_group = any(w in ("mereka", "keduanya", "ketiganya") for w in head)
        coref = []
        if subj_group or (not [f for f in found if not f.generic] and PRONOUN_GROUP.search(t)):
            coref = self._coref_group()
        elif subj_single or (not [f for f in found if not f.generic] and PRONOUN_SINGLE.search(t)):
            one = self._coref_single()
            coref = [one] if one else []
        have = {f.role for f in found}
        found += [Mention(m.role, -1, m.count if subj_group else 1, m.crowd and subj_group, m.female, "coref",
                          m.generic, m.text, m.chain, m.action) for m in coref if m.role not in have]
        # "mengejar mereka": kata ganti objek merujuk kelompok/tokoh kalimat sebelumnya
        if not coref and [f for f in found if not f.generic] and PRONOUN_GROUP.search(t):
            have = {f.role for f in found}
            found += [Mention(m.role, 999, max(2, m.count), False, m.female, "coref", m.generic, m.text, m.chain,
                              m.action) for m in self._coref_group() if m.role not in have][:1]
            coref = [None]
        # "Atasannya menekannya": klitik -nya pada tokoh/kata kerja merujuk tokoh utama kalimat sebelumnya (objek)
        if not coref and [f for f in found if not f.generic]:
            toks = t.split()
            ref = any(x.endswith("nya") and len(x) > 6 and (VERBISH.match(x[:-3]) or x[:-3] in self.known)
                      for x in toks)
            one = self._coref_single() if ref else None
            # aksi menenangkan (menghibur, menepuk bahu, memeluk…) merujuk tokoh yang sedang tertekan, bukan pelaku
            consoling = any(rx.search(t) and it["a"] in ("comfort", "pat_shoulder", "hug") for rx, _v, it, _p in self.inter)
            if ref and consoling:
                distressed = [m for ms in self.window[:2] for m in ms if m.count == 1 and self.last_action.get(
                    self.binding.get((m.role, m.female)) or ((self.names.get(m.role[5:]) or {}).get("char")
                                                             if m.role.startswith("name:") else "")) in DISTRESS]
                one = distressed[0] if distressed else one
            if one and one.role not in {f.role for f in found}:
                found.append(Mention(one.role, 999, 1, False, one.female, "coref", one.generic, one.text, one.chain,
                                     one.action))
        # 8) makna tersirat: mengisi peran tokoh bernama/"aku" yang belum berperan ("Bu Siti mengajar" -> guru),
        #    atau menjadi tokoh hanya bila tak ada subjek yang dikenali
        subjects = [f for f in found if not f.generic]
        roleless = next((f for f in found if (f.role.startswith("name:") and not (self.names.get(f.role[5:]) or {})
                         .get("role")) or (f.role == "__aku" and (self.protagonist or {}).get("role") in (None, "__aku"))), None)
        named_roles = {((self.names.get(f.role[5:]) or {}).get("role") or {}).get("role") for f in found
                       if f.role.startswith("name:")}
        has_crowd = any(f.crowd for f in found)
        for rx, c, role in self.cue_rx:
            m = rx.search(t)
            if not m or not free(m.start(), m.end()) or role in have or role in named_roles:
                continue
            if any(w in neg for w in self._before(t, m.start(), 2)) or (has_crowd and R["roles"][role].get("crowd")):
                continue
            if roleless is not None and not R["roles"][role].get("crowd"):
                r = {"role": role, "chain": [], "action": None, "female": roleless.female}
                if roleless.role == "__aku":
                    self.protagonist = r
                    roleless.chain = ["__role:" + role]
                else:
                    self.names[roleless.role[5:]]["role"] = r
                break
            if not subjects:
                found.append(Mention(role, m.start(), source="cue", text=m.group(0),
                                     crowd=bool(R["roles"][role].get("crowd"))))
            break
        specific = [f for f in found if not f.generic]
        if specific:                                                     # orang umum hanya bila tak ada peran lain
            found = specific
        merged: dict[str, Mention] = {}
        for f in sorted(found, key=lambda x: x.pos):
            key = f.role + ("/f" if f.female else "")
            if key in merged:
                merged[key].count = max(merged[key].count, f.count)
                merged[key].crowd = merged[key].crowd or f.crowd
            else:
                merged[key] = f
        out = list(merged.values())
        self._mark_speakers(text, t, out)
        if self.religious:
            allowed = set(self.g.get("cast_roles") or ["ulama", "santri", "pedagang", "ilmuwan", "raja", "warga",
                                                         "orang", "pria", "wanita", "__narrator", "__aku"])
            out = [m for m in out if m.role in allowed or m.role.startswith(("civ:", "people:"))
                   or (m.role.startswith("name:") and self._name_allowed(m))
                   or (m.role.startswith("char:") and self.chars.get(m.role[5:], {}).get("category") in
                       ("religi", "sejarah", "masyarakat", "profesional"))]
        if dialog_line and len([m for m in out if m.role.startswith("name:")]) == 1:   # lawan bicara di naskah dialog
            me = next(m for m in out if m.role.startswith("name:"))
            other = next((m for ms in self.window[:2] for m in ms if m.role.startswith("name:") and m.role != me.role), None)
            if other:
                out.append(Mention(other.role, 999, 1, False, other.female, "coref", False, other.text, other.chain,
                                   other.action))
        self.window = ([out] + self.window)[:3]
        return out

    def _coref_single(self) -> Mention | None:
        """'ia/dia/beliau': tokoh TUNGGAL paling menonjol dalam 3 kalimat terakhir (nama/aku dulu, lalu yang terbaru)."""
        for prefer in (("name", "aku", "narrator"), None):
            for ms in self.window:
                for m in ms:
                    if m.count == 1 and not m.crowd and (prefer is None or m.source in prefer
                                                         or m.role.startswith(("name:", "__aku", "__narrator"))):
                        return m
        return None

    def _coref_group(self) -> list[Mention]:
        """'mereka': kelompok di kalimat terakhir, atau gabungan tokoh berbeda 2 kalimat terakhir."""
        if self.window:
            grp = [m for m in self.window[0] if m.count > 1 or m.crowd]
            if grp:
                return grp[:1]
        out, seen = [], set()
        for ms in self.window[:2]:
            for m in ms:
                if m.role not in seen and not m.crowd:
                    seen.add(m.role)
                    out.append(m)
        return out[:3]

    def _name_allowed(self, m: Mention) -> bool:
        """Genre religi: tokoh bernama hanya bila perannya jelas tokoh umum (ulama, sultan, pedagang, ilmuwan…)."""
        r = (self.names.get(m.role[5:]) or {}).get("role") or {}
        return r.get("role") in ("ulama", "raja", "pedagang", "ilmuwan", "santri", "dosen", "komandan")

    def _mark_speakers(self, raw: str, t: str, ms: list[Mention]):
        """Dialog: tandai pembicara dari atribusi di sekitar kutipan atau format 'NAMA: …'."""
        if not ms:
            return
        if re.match(r"^\s*[A-Z][A-Z]+(?:\s[A-Z][A-Z]+)?\s*:", raw):
            for m in ms:
                if m.role.startswith("name:"):
                    m.speaking = True
                    return
        if not QUOTE.search(raw):
            return
        verbs = [mm.start() for v in self.R.get("speech_verbs") or [] for mm in _rx(v).finditer(t)]
        if verbs:
            best = min(ms, key=lambda m: min(abs(m.pos - v) for v in verbs))
            best.speaking = True
        else:
            ms[0].speaking = True

    # ------------------------------------------------------------------ pemetaan karakter
    def _chain(self, m: Mention) -> list[str]:
        if m.role == "__narrator":
            return [self.narrator]
        if m.role == "__partner":
            return [self.partner] if self.partner else []
        if "#" in m.role:                                                # tokoh kedua dengan peran sama: karakter lain
            base = Mention(m.role.split("#")[0], 0, female=m.female)
            first = self.binding.get((base.role, m.female))
            d = self.R["roles"].get(base.role, {})
            alt = (d.get("chars") or []) + (d.get("female") or []) + \
                (self.R.get("person_pool_f" if m.female else "person_pool_m") or [])
            return [c for c in dict.fromkeys(alt) if c in self.chars and c != first] or self._chain(base)
        chain = []
        for c in m.chain:
            if c.startswith("__role:"):                                  # tokoh "aku" berperan (mis. perawat)
                sub = Mention(c[7:], 0, female=m.female)
                chain += self._chain(sub)
            else:
                chain.append(c)
        d = self.R["roles"].get(m.role, {})
        chain += list((d.get("genre_chars") or {}).get(self.genre, []))
        if m.female:
            chain += d.get("female") or []
        chain += d.get("chars") or []
        if m.role.startswith(("name:", "__aku", "morph:")) and not chain:
            return [self._pool_char(m.female, set())]
        return [c for c in dict.fromkeys(chain) if c in self.chars and not c.startswith("rg-partner")] or \
            [self._pool_char(m.female, set())]

    def assign(self, m: Mention, used: set) -> list[str]:
        """Karakter untuk setiap anggota peran; konsisten lintas shot, berbeda dari peran lain di shot yang sama."""
        if m.role.startswith("name:"):                                   # satu nama = satu karakter tetap & unik
            info = self.names.setdefault(m.role[5:], {"role": None, "female": m.female, "char": None})
            if not info.get("char"):
                r = info.get("role") or {}
                base = Mention(r["role"], 0, female=bool(info.get("female"))) if r.get("role") else None
                chain = (list(r.get("chain") or []) + (self._chain(base) if base else []))
                chain = [c for c in chain if c in self.chars]
                taken = {v.get("char") for k, v in self.names.items() if k != m.role[5:]} | used
                info["char"] = next((c for c in chain if c not in taken), None) or \
                    self._pool_char(bool(info.get("female")), used)
            m.chars = [info["char"]]
            used.add(info["char"])
            return m.chars
        chain = self._chain(m)
        key = (m.role, m.female)
        lead = self.binding.get(key)
        if lead is None or lead in used:
            lead = next((c for c in chain if c not in used), chain[0])
            self.binding.setdefault(key, lead)
        members = [lead]
        alts = [c for c in chain if c != lead] or [lead]
        varied = bool(self._role_cfg(m).get("varied")) or m.role.startswith(("civ:", "people:"))
        for k in range(1, max(1, min(m.count, 3))):
            members.append(alts[(k - 1) % len(alts)] if varied else lead)
        m.chars = members
        used.update(members)
        return members

    # ------------------------------------------------------------------ aksi & ekspresi
    def _role_cfg(self, m: Mention) -> dict:
        if m.role.split("#")[0] in self.R["roles"]:
            return self.R["roles"][m.role.split("#")[0]]
        if m.role.startswith("name:"):
            r = (self.names.get(m.role[5:]) or {}).get("role") or {}
            return self.R["roles"].get(r.get("role", ""), {})
        if m.role == "__aku" and self.protagonist:
            return self.R["roles"].get(self.protagonist.get("role", ""), {})
        return {}

    def _activity(self, t: str, m: Mention, char: str, subject: bool = True) -> str:
        """Kata kerja kalimat berlaku untuk SUBJEK; tokoh lain melakukan kegiatan bawaan perannya."""
        d = self._role_cfg(m)
        if not subject and not any(_rx(w).search(t) for w in self.R.get("work_markers") or []):
            return "diam"                                 # tokoh bukan-subjek tanpa tindakan: diam alami
        act = None
        for rx, _v, a in (self.activ if subject else []):
            if rx.search(t) and a in self.acts:
                act = a
                break
        base = list(d.get("activities") or []) or ([m.action] if m.action else []) or ["idle", "nod"]
        if m.role.startswith(("civ:", "people:")) and not d:
            base = ["march", "salute"] if any(k in char for k in ("prajurit", "legiun", "infanteri", "hoplite",
                                                                   "phalangite", "sparabara", "pemanah"))\
                else ["menunjuk", "welcome_arms"]
        opts = [a for a in base if a in self.acts] or ["idle"]
        if self.chars.get(char, {}).get("category") in set(self.R.get("historical_categories") or []):
            mod = self.R.get("modern_actions") or {}                  # tokoh sejarah: tanpa aksi modern
            act = mod.get(act, act) if act else None
            opts = [mod.get(a, a) for a in opts]
        if act:
            return act                                    # kata kerja tertulis di naskah selalu dihormati
        if subject:                                       # emosi disebut tanpa tindakan: tubuh mengikuti emosi
            for rx, _w, e in self.emo:
                if rx.search(t):
                    post = (self.R.get("emotion_posture") or {}).get(e)
                    if post and post in self.acts:
                        return post
                    break
        act = opts[0]
        if self.last_action.get(char) == act and act not in ("idle", "duduk"):   # variasi hanya untuk kegiatan bawaan
            act = next((a for a in opts if a != act), "diam")
        return act

    def _emotion(self, t: str, m: Mention, subject: bool = True) -> str:
        """Kata emosi kalimat berlaku untuk SUBJEK; tokoh lain memakai ekspresi bawaan perannya."""
        for rx, _w, e in (self.emo if subject else []):
            if rx.search(t) and e in self.exprs:
                return e
        e = self._role_cfg(m).get("expression", "serius")
        return e if e in self.exprs else "serius"

    def _verb_words(self, t: str) -> dict:
        """aksi -> kata kerja di kalimat yang memicunya (kata pertama frasa), untuk sinkron awal aksi (at_word)."""
        out = {}
        for rx, _v, it, _p in self.inter:
            m = rx.search(t)
            if m:
                w = m.group(0).split()[0]
                out.setdefault(it["a"], w)
                out.setdefault(it["b"], w)
        for rx, _v, a in self.activ:
            m = rx.search(t)
            if m:
                out.setdefault(a, m.group(0).split()[0])
        return out

    def _interaction(self, t: str, a: Mention, b: Mention):
        for rx, v, it, passive in self.inter:
            m = rx.search(t)
            if m:
                if passive:                                   # "B dimarahi A": yang disebut lebih dulu = penerima
                    return it, b, a
                return it, a, b
        return None, a, b

    # ------------------------------------------------------------------ komposisi shot
    def _three_fit(self, env: str, fmt: str) -> bool:
        """Tiga tokoh berjajar butuh shot wide; di 9:16 hanya bila tokoh di wide tetap >= 18% tinggi layar."""
        return fmt != "vertical" or self.wide_frac(env, fmt) >= 0.18

    def is_analytic(self, text: str, beat: str) -> bool:
        t = self._norm(text)
        ana = sum(1 for rx in self.ana_rx if rx.search(t)) + (1 if text.rstrip().endswith("?") else 0)
        nar = sum(1 for rx in self.nar_rx if rx.search(t))
        return ana > nar

    def plan(self, text: str, beat: str, scene, env: str, fmt: str, narrator_cast: dict) -> dict | None:
        """-> None (pakai shot narator lama) atau {mode, cast, formation, framing, roles}."""
        if self.no_figure(text):
            self.window = []
            return {"mode": "simbolis", "cast": [], "framing": "wide", "roles": []}
        if self.genre == "prophets_stories":
            return None                                       # kisah nabi: narator/lingkungan saja (aturan religi)
        ms = self.recognize(text, scene)
        if not ms:
            er = (self.R.get("env_roles") or {}).get(env)
            if not er or beat in ("hook", "penutup") or self.is_analytic(text, beat) or self.religious:
                return None
            ms = [Mention(er, 0, source="env")]               # orang yang wajar ada di tempat itu
            mode_env = True
        else:
            mode_env = False
        t = self._norm(text)
        dialog = any(m.speaking for m in ms)
        analytic = self.is_analytic(text, beat) and not dialog
        mode = "campuran" if (mode_env or analytic) else "ilustrasi"   # penutup naratif tetap ilustrasi
        if mode == "ilustrasi" and beat == "hook" and ms[0].source == "coref":
            mode = "campuran"
        used = {self.narrator} if mode == "campuran" else set()
        if any(m.role == "__narrator" for m in ms):
            mode, used = "ilustrasi", set()                   # Sang Don sebagai tokoh cerita
        cast, formation, framing = [], None, "medium"

        def member(char, role_m, act, expr, **kw):
            c = {"char": char, "stage": "center", "action": act if act in self.acts else "idle",
                 "speaking": bool(role_m.speaking), "expression": expr if expr in self.exprs else "serius"}
            post = set((self.R.get("emotion_posture") or {}).values())
            if role_m.speaking and (c["action"] in ("idle", "nod", "diam") or
                                    c["action"] in post and not any(rx.search(t) for rx, _v, a_ in self.activ if a_ == c["action"])):
                c["action"] = "talk"                          # pembicara dialog berbicara; emosi lewat wajah
            c.update(kw)
            return c

        if mode == "campuran":
            m = ms[0]
            ch = self.assign(m, used)[0]
            nc = dict(narrator_cast)
            side = 0.35 if self._three_fit(env, fmt) else 0.17                 # wide: berdampingan lega; medium: rapat
            framing = "wide" if side > 0.2 else "medium"
            nc["stage"], nc["dx"] = "center", -side
            cast = [nc, member(ch, m, self._activity(t, m, ch), self._emotion(t, m), dx=side)]
            cast[1]["speaking"] = False                       # narator yang bersuara
            if m.crowd:
                formation = [{"char": self.assign(m, set())[0], "rows": 1, "cols": 4, "action": "look_around",
                              "dx": 0.0, "dy": 0.12, "scale": 0.8, "expression": self._emotion(t, m)}]
        else:
            people = [m for m in ms if not m.crowd][:3]
            crowds = [m for m in ms if m.crowd]
            if len(people) >= 2:
                if any(p.speaking for p in people[1:]) and not people[0].speaking:   # pembicara di depan
                    sp = next(p for p in people if p.speaking)
                    people.remove(sp)
                    people.insert(0, sp)
                it, a, b = self._interaction(t, people[0], people[1])
                if dialog and it is None:
                    it = next(x for x in self.R["interactions"] if x["a"] == "talk_to")
                ca, cb = self.assign(a, used)[0], self.assign(b, used)[0]
                if it and it["a"] in self.acts and it["b"] in self.acts:
                    vary = {"menunduk": "sigh", "nod": "diam", "point_at": "berkacak"}  # bahasa tubuh lanjutan,
                    it = dict(it)                                              # bukan pengulangan pose yang sama
                    for side, who_char in (("a", ca), ("b", cb)):          # karakter nyata (juga tokoh bernama)
                        prev_act = self.last_action.get(who_char)
                        explicit = any(rx.search(t) for rx, _v, a_ in self.activ if a_ == it[side])
                        if prev_act == it[side] and it[side] in vary and not explicit:
                            it[side] = vary[it[side]]
                    gap = 0.24                                # bersentuhan (jabat tangan, pelukan, memberi): rapat
                    if it["a"] in NO_CONTACT and self._three_fit(env, fmt):
                        gap, framing = 0.34, "wide"           # berjarak: tangan tidak menutupi wajah lawan
                    cast = [member(ca, a, it["a"], it.get("expr_a") or self._emotion(t, a), dx=-gap, partner=1),
                            member(cb, b, it["b"], it.get("expr_b") or self._emotion(t, b), dx=gap, partner=0)]
                else:                                         # berdampingan tanpa interaksi: wide bila muat (tidak berhimpit)
                    side = 0.35 if self._three_fit(env, fmt) else 0.17
                    framing = "wide" if side > 0.2 else "medium"
                    cast = [member(ca, a, self._activity(t, a, ca), self._emotion(t, a), dx=-side),
                            member(cb, b, self._activity(t, b, cb, subject=False), self._emotion(t, b, False), dx=side)]
                if len(people) == 3 and self._three_fit(env, fmt):          # 3 tokoh hanya muat di shot wide (9:16)
                    c3 = self.assign(people[2], used)[0]
                    cast[0]["dx"], cast[1]["dx"] = -0.45, 0.0
                    cast.append(member(c3, people[2], "diam", self._emotion(t, people[2], False), dx=0.45))
                    framing = "wide"
            elif len(people) == 1 and people[0].count >= 3 and \
                    self._activity(t, people[0], self.assign(people[0], set())[0]) in LOCOMOTION:
                m = people[0]                                 # kelompok bergerak (pasukan berbaris, rombongan berjalan):
                act = self._activity(t, m, m.chars[0])        # formasi barisan di shot wide, bukan 3 orang bertumpuk
                formation = [{"chars": list(dict.fromkeys(m.chars)), "rows": 2, "cols": 4, "action": act,
                              "sync": False, "jitter": 0.35, "dx": 0.0, "dy": 0.0, "expression": self._emotion(t, m),
                              "params": {"direction": 1, "in_place": True}}]   # melangkah di tempat: tetap di bingkai
                framing = "wide"
            elif len(people) == 1:
                m = people[0]
                members = self.assign(m, used)
                if len(members) == 1:
                    cast = [member(members[0], m, self._activity(t, m, members[0]), self._emotion(t, m))]
                else:                                         # kelompok kecil: satu memimpin, lainnya merespons
                    it, _, _ = self._interaction(t, m, m)
                    social = it is not None and it["a"] in ("talk_to", "argue", "handshake", "hug")
                    if social and it["a"] in ("handshake", "hug") and len(members) > 2:
                        members = members[:2]                       # jabat tangan/pelukan: berpasangan
                    if len(members) > 2 and not self._three_fit(env, fmt):
                        members = members[:2]                       # 3 orang tidak muat berjajar di medium 9:16
                    lead_act = it["a"] if social else self._activity(t, m, members[0])
                    reply = {"talk_to": "listen_to", "argue": "argue", "handshake": "handshake", "hug": "hug"}.get(lead_act, "diam")
                    if lead_act in LOCOMOTION:
                        reply = lead_act                              # kelompok bergerak bersama (berbaris, berjalan)
                    xs = [-0.45, 0.0, 0.45] if len(members) == 3 else [-0.24, 0.24]
                    lead_i = 1 if len(members) == 3 else 0          # pemimpin di tengah (3) atau kiri (2)
                    others = [s for s in range(len(members)) if s != lead_i]
                    cast = [None] * len(members)
                    cast[lead_i] = member(members[0], m, lead_act, self._emotion(t, m), dx=xs[lead_i])
                    if social:
                        cast[lead_i]["partner"] = others[0]
                    for k, slot in enumerate(others, start=1):
                        cast[slot] = member(members[k], m, reply, self._emotion(t, m), dx=xs[slot])
                        cast[slot]["speaking"] = False
                        if social:
                            cast[slot]["partner"] = lead_i
                    framing = "wide" if len(members) == 3 else "medium"   # 3 orang: wide; 2: medium (terbaca)
            for cm in crowds[:1] if not formation else []:   # kerumunan: barisan di belakang
                ch = self.assign(cm, set())[0]
                act = next((a for _rx, _v, a in self.activ if _rx.search(t) and a in ("protest", "clap", "celebrate",
                                                                                      "look_around", "march")),
                           "march" if cm.role.startswith("civ:") else "look_around")
                formation = [{"char": ch, "rows": 2, "cols": 4, "action": act, "dx": 0.0,
                              "dy": 0.15 if cast else 0.0, "scale": 0.85 if cast else 1.0,
                              "expression": self._emotion(t, cm)}]
                framing = "wide"
            if QUOTE.search(text) and cast and not any(c["speaking"] for c in cast):
                cast[0]["speaking"] = True                    # kutipan tanpa atribusi: tokoh pertama berbicara
        if framing == "wide" and fmt == "vertical" and self.wide_frac(env, fmt) < 0.18 and cast:
            framing = "medium"
            for c in cast:
                c["dx"] = round(float(c.get("dx", 0)) * 0.7, 2)
        verb_at = self._verb_words(t)
        seen_act: dict = {}
        for c in cast:
            if c["char"] == self.narrator and c.get("speaking"):
                continue                                          # narator: gestur mengikuti ucapannya sendiri
            if c["action"] in verb_at and c["action"] not in LOCOMOTION:
                c["at_word"] = verb_at[c["action"]]               # mulai saat kata kerjanya diucapkan
            k = seen_act.get(c["action"], 0)
            if k and c["action"] not in ("hug", "handshake"):     # anggota ke-2/3 dengan aksi sama: jeda berbeda
                c["t_offset"] = round(0.35 * k, 2)                # (tidak serempak seperti robot)
            seen_act[c["action"]] = k + 1
        if len(cast) > 1:                                     # pejalan di adegan bersama: tidak saling menabrak
            movers = [c for c in cast if c["action"] in LOCOMOTION]
            together = len(movers) == len(cast) and len({c["action"] for c in movers}) == 1
            for c in movers:                                  # bergerak bersama: satu arah; sendiri: menjauh dari yang lain
                c.setdefault("params", {})["direction"] = 1 if together else (-1 if float(c.get("dx", 0)) < 0 else 1)
        for c in cast:
            self.last_action[c["char"]] = c["action"]
        roles = [{"role": m.role.strip("_"), "chars": m.chars or [], "via": m.source, "count": m.count,
                  "crowd": m.crowd, **({"bicara": True} if m.speaking else {})} for m in ms]
        out = {"mode": mode, "cast": cast, "framing": framing, "roles": roles}
        if formation:
            out["formation"] = formation
        return out
