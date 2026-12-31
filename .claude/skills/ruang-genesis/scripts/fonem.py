"""FONEM & BENTUK BIBIR bahasa Indonesia, dipakai mode narasi dan mode film.

  bentuk(c)                 satu bunyi -> bentuk bibir (lebar, tinggi); m/b/p menutup
  bunyi_ejaan(kata, a, b)   rentang waktu satu kata -> deret bunyi (dipakai bila mesin suara tidak memberi waktu fonem)
  bibir(TR, t, bukaan)      deret bunyi -> bentuk bibir halus pada waktu t; None = mulut diam
  mbrola(teks, ...)         suara gratis + waktu kata & fonem yang berasal dari berkas .pho yang sama (lip-sync paling tepat)
"""
import difflib, math, re, subprocess, tempfile, wave
from pathlib import Path
import numpy as np

SR = 48000
VOKAL = dict(a=(1.0, .92), i=(1.12, .30), e=(1.06, .52), o=(.70, .78), u=(.48, .46))      # (lebar, tinggi) bibir
suku = lambda w: max(1, len(re.findall(r"ai\b|au\b|[aiueo]", w.lower())))
FONEM = {"V": "a", "Q": "a", "A": "a", "a": "a", "i": "i", "u": "u", "e": "e", "E": "e", "@": "e", "o": "o", "O": "o", "I": "i", "U": "u", "aI": "a", "aU": "a", "OI": "o", "m": "m", "b": "b", "p": "p", "f": "f", "v": "v", "w": "w", "r": "r"}
ANGKA_EN = {"wifi": "waifai", "laptop": "leptop", "online": "onlain", "cafe": "kafe", "meeting": "miting", "deadline": "dedlain"}




def bentuk(c):
    """satu bunyi -> (bentuk bibir, bobot durasi, bibir_menutup)"""
    if c in VOKAL: return VOKAL[c], 1.7, 0
    if c in "mbp": return (.92, 0.), .95, 1
    if c in "fv": return (.90, .10), .9, 0
    if c in "wr": return (.72, .30), .8, 0
    return (.95, .20), .75, 0


def bunyi_ejaan(w, a, b):
    s = re.sub(r"[^a-z]", "", w.lower()).replace("ng", "9").replace("ny", "8")
    v = [bentuk(c) for c in s]; tot = sum(q[1] for q in v) or 1; x, o = a, []
    for sh, d, lip in v: y = x + (b - a) * d / tot; o.append((x, y, sh, lip)); x = y
    return o


def bibir(TR, t, bukaan=.86):
    """TR = [(mulai, selesai, (lebar, tinggi), menutup)]; campuran halus bunyi di sekitar t, bibir benar-benar menutup di m/b/p"""
    ws = [(math.exp(-(((x + y) / 2 - t) / max(.034, (y - x) * .55)) ** 2), sh, lip, x, y) for x, y, sh, lip in TR if x - .09 < t < y + .09]
    if not ws: return None
    for _, sh, lip, x, y in ws:
        if lip and x - .012 <= t <= y + .012: return (.95, 0.)
    n = sum(w[0] for w in ws)
    return (sum(w[0] * w[1][0] for w in ws) / n, sum(w[0] * w[1][1] for w in ws) / n * bukaan)


def _pho(teks, laju, tinggi=50):
    r = subprocess.run(["espeak-ng", "-v", "mb-id1", "-s", str(laju), "-p", str(tinggi), "-q", "--pho", teks], capture_output=True, text=True)
    if r.returncode or not r.stdout.strip(): raise RuntimeError("suara MBROLA id1 tidak tersedia: pasang mbrola mbrola-id1 (setup.sh)")
    return r.stdout


def _baris(pho): return [(q[0], float(q[1]) / 1000) for q in (l.split() for l in pho.splitlines() if l.strip() and not l.startswith(";")) if len(q) >= 2]


def mbrola(teks, laju=150, nada=1.0, tinggi=50):
    """-> (gelombang, [[kata,a,b]], [[a,b,(lebar,tinggi),tutup]]) ; fonem dan durasinya berasal dari berkas .pho yang juga menyuarakannya"""
    ucap = re.sub(r"[A-Za-z]+", lambda m: ANGKA_EN.get(m[0].lower(), m[0]), teks); pho = _pho(ucap, laju, tinggi); F = _baris(pho)
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "a.pho").write_text(pho); v = next((x for x in ("/usr/share/mbrola/id1/id1", "/usr/share/mbrola/id1") if Path(x).is_file()), None)
        if not v: raise RuntimeError("basis suara mbrola id1 tidak ditemukan di /usr/share/mbrola")
        subprocess.run(["mbrola", "-e", v, f"{d}/a.pho", f"{d}/a.wav"], check=True, capture_output=True)
        with wave.open(f"{d}/a.wav") as w: r = w.getframerate()
        g = f"asetrate={int(r * nada)},atempo={1 / nada:.5f}," if abs(nada - 1) > .01 else ""      # nada diubah, durasi tetap -> waktu fonem tetap benar
        y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{d}/a.wav", "-af", f"{g}aresample={SR}", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
    t = 0; Q = []
    for f, dd in F: Q.append((f, t, t + dd)); t += dd
    U = [q for q in Q if q[0] != "_"]; KW = []; milik = []; kata = teks.split(); ku = ucap.split()
    for i, w in enumerate(ku): z = [f for f, _ in _baris(_pho(re.sub(r"[^\w-]", "", w) or w, laju)) if f != "_"]; KW += z; milik += [i] * len(z)
    A = {}
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, KW, [u[0] for u in U], autojunk=False).get_opcodes():
        if a1 > a0 and b1 > b0:
            for j in range(b0, b1): A[j] = milik[min(a1 - 1, a0 + (j - b0) * (a1 - a0) // (b1 - b0))]
    ak = 0; W = {}
    for j, (_, a, b) in enumerate(U): ak = max(ak, A.get(j, ak)); W.setdefault(ak, [a, b])[1] = b
    out = []; akhir = U[0][1]
    for i, w in enumerate(kata): a, b = W.get(i, (akhir, akhir + .04)); out.append([w, round(a, 3), round(b, 3)]); akhir = b
    bn = [[round(a, 3), round(b, 3), *(lambda q: (q[0], q[2]))(bentuk(FONEM.get(f, "t")))] for f, a, b in U]
    return y, out, bn
