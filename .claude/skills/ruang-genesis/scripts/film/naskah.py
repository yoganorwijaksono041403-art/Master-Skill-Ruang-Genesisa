"""NASKAH mode film: film.yaml -> garis waktu dialog, bibir per bunyi, ekspresi, shot. Audio menentukan waktu; gambar mengikuti.

Waktu di film.yaml boleh ditulis sebagai angka (detik) atau ungkapan yang mengikuti dialog:
  "awal:3"  awal kalimat ke-3 (mulai 0)     "akhir:3+0.4"  0,4 dtk sesudah kalimat ke-3 selesai
  "kata:5:harga-0.2"  0,2 dtk sebelum kata berawalan 'harga' di kalimat ke-5     "tamat-1.5"  dihitung dari ujung adegan
"""
import json, math, re
import yaml
from jalur import P
from common import clamp
from fonem import bentuk, bibir, bunyi_ejaan, suku  # noqa: F401  (dipakai bersama mode narasi)

FPS = 30
ez = lambda u: (lambda x: x * x * (3 - 2 * x))(clamp(u))


def angka(v):
    """YAML 1.1 membaca -.55 sebagai teks; jadikan angka supaya posisi/kamera tidak gagal diam-diam"""
    if isinstance(v, dict): return {k: angka(x) for k, x in v.items()}
    if isinstance(v, list): return [angka(x) for x in v]
    return float(v) if isinstance(v, str) and re.fullmatch(r"[-+]\.\d+", v) else v


def muat(p=None):
    p = p or P / "film.yaml"
    d = angka(yaml.safe_load(p.read_text(encoding="utf-8"))); d.setdefault("tokoh", {}); return d


class Adegan:
    def __init__(s, film, n):
        s.film = film; s.n = n; s.d = d = film["adegan"][n]; s.id = str(d.get("id", n + 1)); s.B = d.get("dialog") or []
        f = P / "suara" / s.id / "kata.json"; J = json.loads(f.read_text()) if f.exists() else None; s.rekaman = bool(J)
        if J and len(J) != len(s.B): raise SystemExit(f"suara/{s.id}/kata.json berisi {len(J)} kalimat, naskah {len(s.B)}: jalankan ulang tahap suara")
        t = 0.0; s.L = []; s.TR = []
        for i, q in enumerate(s.B):
            t += float(q.get("jeda", .45 if i else 1.2))
            if J: W = [(w, t + a, t + b) for w, a, b in J[i]["kata"]]; bn = J[i].get("bunyi")
            else:
                W, x, bn = [], t, None
                for w in q["t"].split(): dd = .055 + .152 * suku(w); W.append((w, x, x + dd)); x += dd + (.30 if w[-1] in ".?!" else .16 if w[-1] in ",;:" else .012)
            s.L.append(dict(s=q["s"], t=q["t"], a=t, b=W[-1][2], w=W, plat=q.get("plat"), ex=q.get("ekspresi", "tenang"), batin=bool(q.get("batin")), d=q))
            if not q.get("batin") and q["s"] != "N":      # narasi & suara batin: mulut diam
                for x, y, sh, lip in ([(t + a, t + b, tuple(sh), lip) for a, b, sh, lip in bn] if bn else [z for w in W for z in bunyi_ejaan(*w)]): s.TR.append((x, y, sh, lip, q["s"]))
            t = W[-1][2]
        s.A = [q["a"] for q in s.L]; s.Z = [q["b"] for q in s.L]; s.END = (s.Z[-1] if s.L else 0) + float(d.get("akhir", 1.6)); s.END = math.ceil(s.END * FPS) / FPS
        s.SH = s._shot(); s._run = {}

    # ---------------------------------------------------------------- waktu
    def t(s, v, bawaan=None):
        if v is None: return bawaan
        if isinstance(v, (int, float)): return float(v)
        m = re.fullmatch(r"\s*(awal|akhir|kata|tamat)(?::(-?\d+))?(?::([\w]+))?\s*([+-]\s*[\d.]+)?\s*", str(v))
        if not m: raise SystemExit(f"adegan {s.id}: waktu '{v}' tidak dikenali")
        k, i, kata, g = m[1], int(m[2] or 0), m[3], float((m[4] or "0").replace(" ", ""))
        if k == "tamat": return s.END + g
        if k == "awal": return s.A[i] + g
        if k == "akhir": return s.Z[i] + g
        c = next((w[1] for w in s.L[i]["w"] if re.sub(r"\W", "", w[0].lower()).startswith((kata or "").lower())), None)
        if c is None: raise SystemExit(f"adegan {s.id}: kata '{kata}' tidak ada di kalimat {i}")
        return c + g

    def _shot(s):
        """shot otomatis per kalimat + shot tambahan. Kalimat panjang dipotong di jeda kata supaya tidak ada sudut diam > ~5 dtk."""
        O = []; mx = float(s.d.get("shot_maks", 5.2))
        for i, q in enumerate(s.L):
            if q["plat"]: O.append(dict(t=q["a"] - .22, plat=q["plat"], auto=True))
            alt = q["d"].get("plat2"); lama = q["b"] - q["a"]
            sampai = (s.L[i + 1]["a"] if i + 1 < len(s.L) else s.END) - q["a"]          # plat2 yang ditulis juga dipakai bila kalimat + jedanya yang membuat shot kepanjangan
            if alt and lama > 2.4 and max(lama, sampai) > mx: c = min((w[1] for w in q["w"][1:]), key=lambda x: abs(x - q["a"] - lama * .52)); O.append(dict(t=c - .06, plat=alt, auto=True))
        for z in s.d.get("shot") or []: O.append(dict(z, t=s.t(z["mulai"])))
        O.sort(key=lambda z: (z["t"], z.get("auto", False)))
        if not O: raise SystemExit(f"adegan {s.id}: tidak ada shot (isi 'plat' pada dialog atau daftar 'shot')")
        O[0]["t"] = 0.0; r = []
        for z in O:          # shot manual menang atas otomatis yang jatuh < 0,7 dtk di dekatnya; sudut sama berurutan digabung
            if r and z["t"] - r[-1]["t"] < .7 and r[-1] is not O[0] and r[-1].get("auto") and not z.get("auto"): r[-1] = z; continue
            if r and z["t"] - r[-1]["t"] < .7 and z.get("auto") and not r[-1].get("auto"): continue
            if r and z["plat"] == r[-1]["plat"] and z.get("auto"): continue
            r.append(z)
        return [z for z in r if z["t"] < s.END - .2]

    def shot_di(s, T):
        k = max(i for i, q in enumerate(s.SH) if q["t"] <= T + 1e-6); return k, s.SH[k], (s.SH[k + 1]["t"] if k + 1 < len(s.SH) else s.END)

    def bicara(s, T): return next((i for i, q in enumerate(s.L) if q["a"] - .05 <= T <= q["b"] + .12), None)

    # ---------------------------------------------------------------- wajah
    def mulut(s, k, T):
        """bentuk bibir tokoh k pada waktu T; None = diam. Hanya pembicara yang bergerak, m/b/p menutup penuh."""
        if not any(q["s"] == k and not q["batin"] and any(a - .03 <= T <= b + .04 for _, a, b in q["w"]) for q in s.L): return None
        return bibir([q[:4] for q in s.TR if q[4] == k and q[0] - .09 < T < q[1] + .09], T, float(s.film["tokoh"][k].get("bukaan", .86)))

    def ekspresi(s, k, T):
        i = s.bicara(T)
        for z in s.d.get("wajah") or []:
            if z["s"] == k and s.t(z["mulai"]) <= T <= s.t(z["sampai"]): return z["ekspresi"]
        if i is not None:
            if s.L[i]["s"] == k and not s.L[i]["batin"]: return s.L[i]["ex"]
            r = (s.L[i]["d"].get("reaksi") or {}).get(k)
            if r and T > s.L[i]["a"] + min(.6, .4 * (s.L[i]["b"] - s.L[i]["a"])): return r      # reaksi menyusul setelah maksud kalimat terdengar
        return (s.d["tokoh"].get(k) or {}).get("ekspresi", "tenang")

    def wajah(s, k, T, maju=.12, lama=.35):
        """ekspresi sebagai urutan: mulai sedikit sebelum bicara, berganti lewat morf; keadaan yang terlalu singkat dilewati"""
        if k not in s._run:
            r = []
            for j in range(-30, int(s.END * 30) + 30):
                e = s.ekspresi(k, j / 30 + maju)
                if not r or r[-1][1] != e: r.append([j / 30, e])
            while True:
                i = next((i for i in range(1, len(r) - 1) if r[i + 1][0] - r[i][0] < lama + .05), None)
                if i is None: break
                r[i][1] = r[i + 1][1]; del r[i + 1]
                if r[i][1] == r[i - 1][1]: del r[i]
            s._run[k] = r
        r = s._run[k]; i = max((i for i, q in enumerate(r) if q[0] <= T + 1e-6), default=0)
        return [(-99, r[i - 1][1]), tuple(r[i])] if i and T - r[i][0] <= lama + .04 else r[i][1]


# -------------------------------------------------------------------- subtitle
GANTUNG = set("yang dan untuk di dari ke kalau dengan seperti tidak pas atau jika hanya lu gue aku kami sudah belum akan bisa harus".split())
gantung = lambda w: w.lower() in GANTUNG


def potongan(W, mx=6):
    """kalimat -> potongan teks yang enak dibaca: putus di tanda baca, tanpa kata sambung menggantung atau satu kata sendirian"""
    sg = [[]]
    for w in W:
        sg[-1].append(w)
        if w[0][-1] in ".?!" or w[0][-1] == "," and len(sg[-1]) >= 3: sg.append([])
    o = []
    for r in [r for r in sg if r]:
        n = -(-len(r) // mx)
        while n > 1:
            t = round(len(r) / n); k = min(range(max(2, t - 2), max(3, min(len(r) - 1, t + 2, mx + 1) + 1)), key=lambda k: abs(k - t) + 3 * gantung(r[k - 1][0]) + 5 * (len(r) - k < 2)); o.append(r[:k]); r = r[k:]; n = -(-len(r) // mx)
        o.append(r)
    g = []
    for r in o:
        if g and (len(r) == 1 or len(g[-1]) == 1) and len(g[-1]) + len(r) <= mx: g[-1] = g[-1] + r
        else: g.append(r)
    return g


def srt(daftar):
    tc = lambda t: (lambda m: f"{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}")(round(t * 1000)); o, t0, n = [], 0.0, 0
    for s in daftar:
        for i, q in enumerate(s.L):
            for j, r in enumerate(fr := potongan(q["w"])):
                n += 1; b = fr[j + 1][0][1] - .02 if j + 1 < len(fr) else min(q["b"] + .25, s.A[i + 1] - .02 if i + 1 < len(s.L) else s.END); o.append(f"{n}\n{tc(t0 + r[0][1])} --> {tc(t0 + b)}\n{' '.join(w[0] for w in r)}\n")
        t0 += s.END
    return "\n".join(o)
