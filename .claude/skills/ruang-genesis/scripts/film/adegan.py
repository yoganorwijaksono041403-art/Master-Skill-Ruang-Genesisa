"""ADEGAN mode film: tokoh 2.5D bermain di plat 3D. Semua gerak punya alasan: bicara, menoleh ke pembicara, gestur yang ditulis, berjalan.

Aturan akting (standar pengguna 31-12-2026): tokoh yang diam tetap hidup lewat lapisan hidup.py (napas, tumpuan, pandangan, reaksi), tidak serempak dan
tidak berulang; hanya pembicara yang menggerakkan mulut; gestur otomatis mengikuti makna kata, dan `gestur` di naskah selalu menang; tangan bulat di semua ukuran shot.
"""
import math, zlib
from dataclasses import replace
import numpy as np
from PIL import Image, ImageDraw
import mesin as F, alam as AL
import fisika_mobil as FM, layar_set as LS
import character as CH
from animate import Pose, rot
from common import font, clamp
from jalur import P
from naskah import FPS, Adegan, ez, gantung, potongan
from akting import REHAT, SAKU, SIKLUS_DAKI, SIKLUS_LURUS, Jalan, jalur, ke3d, lari, lurus, mendaki, mj, tokoh as akting
from hidup import Hidup
import hidup as HD

CH.EXPRESSIONS.setdefault("terkejut_s", CH.X(CH.E(h=2.9, kind="round"), mouth="o")); CH.EXPRESSIONS.setdefault("panik_s", CH.X(CH.E(1.5, 4.3, .0, kind="round"), mouth="flat")); CH.EXPRESSIONS.setdefault("bingung_s", CH.X(CH.E(-1.1, 3.2, .0), mouth="flat"))
CH.EXPRESSIONS.setdefault("sendu", CH.X(CH.E(-1.0, 2.0, .3), mouth="flat")); CH.EXPRESSIONS.setdefault("senyum_tipis", CH.X(CH.E(.4, 2.6, .1), mouth="smile"))
# target tangan 3D (keluar badan, bawah, depan, siku terangkat): berdiri
GESTUR = dict(dorong=(13.0, -19.0, 11.0, 16), tunjuk=(16.5, -20.0, 9.0, 14), buka=(14.0, -13.5, 10.0, 12), tekan=(9.5, -16.0, 12.0, 10), dada=(1.5, -20.0, 9.5, 14), minum=(-1.6, -25.6, 13.5, 26), angkat=(15.0, -23.0, 8.0, 16), saku=SAKU, rehat=REHAT,
              tawar=(12.8, -12.2, 11.0, 10), tolak=(12.4, -15.0, 11.0, 12), ukur=(7.2, -13.6, 12.6, 8), timbang=(13.8, -9.6, 9.0, 10), dagu=(-.4, -25.0, 11.0, 22))
# duduk di meja: posisi tangan 2D relatif pinggul (kontak meja tetap)
GESTUR_DUDUK = dict(dorong=(16.5, -24), tunjuk=(17, -27), buka=(15, -25), tekan=(13, -25), dada=(6, -27), minum=(7, -31), angkat=(15, -28), tawar=(16.5, -23.6), tolak=(14.5, -26), ukur=(11.5, -24), timbang=(16.5, -22.6), dagu=(6.0, -28.4))
LUAR = ("taman", "jalan", "pantai", "sawah", "hujan", "parkir", "kota", "atap")
SATUAN, SIKLUS_LARI = 50.0, 2 * 13.6 / .30           # satuan rig per meter; jarak satu siklus lari (kiri+kanan)
PEGANG = (3.0, -14.5, 11.5, 8); PONSEL = (-.6, -17.5, 12.0, 12)
CAHAYA = dict(
    interior=dict(key=(1.42, 1.12, .84), amb=(.44, .41, .43), rim=(1.75, 1.22, .68), dir=(-.25, .75, .6), refl=.10),
    malam=dict(key=(1.10, .88, .64), amb=(.36, .34, .36), rim=(1.45, .98, .55), dir=(-.35, .70, .62), refl=.16),
    siang=dict(key=(1.55, 1.45, 1.30), amb=(.62, .66, .74), rim=(1.6, 1.5, 1.3), dir=(-.45, .80, .45)),
    senja=dict(key=(1.35, .92, .62), amb=(.50, .42, .44), rim=(2.0, 1.12, .52), dir=(.30, .42, -.25), refl=.10),          # matahari rendah di belakang tokoh
    dingin=dict(key=(.90, .98, 1.15), amb=(.34, .38, .48), rim=(1.0, 1.2, 1.6), dir=(.35, .72, .55), refl=.10))


NARATOR = ("rg-main",)          # Sang Don, dipilih pengguna 31 Des 2026
def periksa_nama(film, n):
    """salah ketik nama harus ditolak: ekspresi tak dikenal dulu diam-diam menjadi wajah marah"""
    import difflib
    d = film["adegan"][n]; X = []; q_ = lambda jenis, v, ada: X.append(f"{jenis} '{v}' tidak ada (mungkin: {', '.join(difflib.get_close_matches(str(v), list(ada), 4, .4)) or ', '.join(sorted(ada)[:12])})") if v is not None and v not in ada else None
    for q in d.get("dialog") or []:
        q_("ekspresi", q.get("ekspresi"), CH.EXPRESSIONS); [q_("ekspresi", v, CH.EXPRESSIONS) for v in (q.get("reaksi") or {}).values() if isinstance(v, str)]
        for k in ("plat", "plat2"): q_("plat", q.get(k), film.get("plat") or {})
        if q["s"] != "N": q_("tokoh", q["s"], d.get("tokoh") or {})
        for g in q.get("gestur") or []: q_("gestur", g.get("jenis"), GESTUR)
    for w in d.get("wajah") or []: q_("ekspresi", w.get("ekspresi"), CH.EXPRESSIONS)
    if d.get("grafis_ruang"): import grafis_ruang; [q_("grafis_ruang", g.get("jenis"), grafis_ruang.JENIS) for g in d["grafis_ruang"]]
    from animate import ACTIONS as AK_
    for z in d.get("shot") or []:
        for k_, m_ in (z.get("main") or {}).items(): q_("tokoh", k_, d.get("tokoh") or {}); q_("aksi", (m_ or {}).get("aksi"), {**AK_, "lari": 1, "mendaki": 1, "menjauh": 1, "mendekat": 1}); [q_("ekspresi", e_, CH.EXPRESSIONS) for e_ in ([(m_ or {}).get("ekspresi")] if not isinstance((m_ or {}).get("ekspresi"), list) else (m_["ekspresi"][0], m_["ekspresi"][2]))]
    for z in d.get("shot") or []: q_("plat", z.get("plat"), film.get("plat") or {})
    for k in (d.get("tokoh") or {}).values(): [q_("gestur", g.get("jenis"), GESTUR) for g in k.get("gestur") or []]
    for q in d.get("dialog") or []:
        if q.get("grafis"): q_("jenis grafis", q["grafis"].get("jenis"), GR().JENIS)
    pakai_grafis = any("grafis" in q for q in (film.get("plat") or {}).values()) or any(q.get("grafis") for a in film["adegan"] for q in a.get("dialog") or [])
    if pakai_grafis and not film.get("tanpa_narator") and not any(str((film["tokoh"].get(k) or {}).get("ch", "")).startswith(NARATOR) for a in film["adegan"] for k in a.get("tokoh") or {}): X.append("motion graphics wajib menampilkan narator utama (ch: rg-main); `tanpa_narator: true` hanya bila pengguna memintanya")          # arahan pengguna 31 Des 2026
    for z in {q.get("plat") for q in [*(d.get("dialog") or []), *(d.get("shot") or [])]} & set(film.get("plat") or {}):
        q = film["plat"][z]
        if "grafis" in q: q_("jenis grafis", q["grafis"].get("jenis"), GR().JENIS)
        if film.get("format", "tegak") != "tegak" and not {"grafis", "dunia"} & set(q) and not str(q.get("set", "")).startswith("narator:m_"): X.append(f"plat '{z}': format {film['format']} hanya untuk plat dunia, grafis, dan narator:m_*")
    for z in d.get("shot") or []:          # setiap gerak punya tujuan: berlari tanpa arah ditolak sebelum dirender
        for k_, m_ in (z.get("main") or {}).items():
            if (m_ or {}).get("aksi") == "lari" and not ("ke" in m_ and m_.get("tujuan")): X.append(f"'{k_}' berlari tanpa tujuan di plat '{z.get('plat')}': isi `ke` dan `tujuan` (apa yang dikejar dan terlihat di layar), atau pilih aksi lain")
    if X: raise SystemExit(f"adegan {d.get('id', n + 1)}: " + "; ".join(dict.fromkeys(X)))


def GR():
    import sys; from pathlib import Path; p = str(Path(__file__).resolve().parents[3] / "gerak-grafis" / "scripts"); p in sys.path or sys.path.append(p); import grafis; return grafis


class Panggung:
    def __init__(s, film, n):
        periksa_nama(film, n); s.a = Adegan(film, n); s.film = film; s.d = s.a.d; s.urut = list(s.d["tokoh"]); s._gerak = {}; s._rencana = {k: s._susun(k) for k in s.urut}; s.hidup = s._hidupkan()
        for z, y in zip(s.a.SH, s.a.SH[1:] + [dict(t=s.a.END)]):
            q = film.get("plat", {}).get(z["plat"], {})
            if "mobil" in q and (y["t"] - z["t"]) * FPS > FM.frame(q) + .5: raise SystemExit(f"adegan {s.a.id}: shot {z['plat']} {y['t'] - z['t']:.2f} dtk, urutan mobilnya hanya {FM.frame(q) / FPS:.2f} dtk; pendekkan shot atau potong ke jalan lain")
        s.isi_layar = {n: dict(q["isi_layar"], mulai=s.a.t(q["isi_layar"].get("mulai", 0))) for n, q in film.get("plat", {}).items() if q.get("isi_layar") and any(z["plat"] == n for z in s.a.SH)}
        c = s.d.get("cahaya", "interior"); s.cahaya = dict(CAHAYA[c]) if isinstance(c, str) else {**CAHAYA[c.get("dasar", "interior")], **{a: tuple(b) if isinstance(b, list) else b for a, b in c.items() if a != "dasar"}}

    # ------------------------------------------------------------ rencana akting (dihitung sekali)
    def _susun(s, k):
        a, q = s.a, s.d["tokoh"][k]; sd = s.urut.index(k); h0 = int(q.get("hadap", 1)); G = dict(L=[], R=[])
        for i, l in enumerate(a.L):
            for g in l["d"].get("gestur") or []:
                if g.get("s", l["s"]) != k: continue
                t = a.t(f"kata:{i}:{g['kata']}" if g.get("kata") else f"awal:{i}+0.1") - float(g.get("maju", .28)); sisi = {"kiri": "L", "kanan": "R"}.get(g.get("tangan"), "R" if h0 > 0 else "L"); G[sisi].append((t, float(g.get("naik", .42)), float(g.get("tahan", .9)), float(g.get("turun", .6)), g.get("jenis", "buka"), g.get("ke")))
        for g in q.get("gestur") or []:
            sisi = {"kiri": "L", "kanan": "R"}.get(g.get("tangan"), "R" if h0 > 0 else "L"); G[sisi].append((a.t(g["mulai"]), float(g.get("naik", .5)), float(g.get("tahan", .9)), float(g.get("turun", .6)), g.get("jenis", "buka"), g.get("ke")))
        for z in G.values(): z.sort(key=lambda g: g[0])
        # tolehan: menghadap pembicara terbaru, mulai 0,18-0,34 dtk sesudah ia mulai (tidak serempak); lirikan mata mendahului kepala
        x0 = q["pos"][0]; arah = []; sebelum = None
        for i, l in enumerate(a.L):
            lawan = l["s"] if l["s"] != k else l["d"].get("kepada") or next((m["s"] for m in reversed(a.L[:i]) if m["s"] not in (k, "N")), None)
            if lawan is None or lawan not in s.d["tokoh"] or l["batin"]: continue
            dx = s.pos(lawan, l["a"])[0] - s.pos(k, l["a"])[0]; y = 0.0 if abs(dx) < .05 else math.copysign(min(26.0, 10 + 14 * abs(dx)), dx)
            if sebelum is None or abs(y - sebelum) > 7: arah.append((max(0.0, l["a"] + .18 + .055 * sd), y)); sebelum = y
        return dict(sd=sd, G=G, arah=arah, h0=h0)

    def _hidupkan(s):
        """lapisan hidup seluruh adegan: dihitung sekali untuk semua tokoh supaya gerak mereka saling menghindari"""
        O = {}; su = str(s.d.get("suasana", "")); angin = float(s.d.get("angin", .35 if any(x in su for x in LUAR) or s.d.get("hujan") else 0))
        for k in s.urut:
            q, r = s.d["tokoh"][k], s._rencana[k]; bd = q.get("benda") or {}; sibuk = {x for x, n in (("L", "kiri"), ("R", "kanan")) if bd.get(n) or q.get("saku") in (n, "dua")}
            if q.get("duduk"): sibuk.add("L" if r["h0"] > 0 else "R")          # duduk: tangan jauh tetap bersandar
            O[k] = dict(ch=q.get("ch") or s.film["tokoh"][k]["ch"], duduk=lambda t, k=k: s.duduk(k, t), hadap=lambda t, k=k: s.hadap(k, t), kadar=float(q.get("hidup", s.d.get("hidup", s.film.get("hidup", 1)))), sibuk=sibuk, jalan=[(g["a"], g["b"]) for g in s.gerak(k)], arah=r["arah"], arah0=16.0 * r["h0"])
        h = Hidup(s.a.id, O, s.a.L, s.a.END, s.a.ekspresi, angin)
        for k in s.urut:
            G = s._rencana[k]["G"]; tulis = [(g[0] - .3, sum(g[:4]) + .3) for z in G.values() for g in z] + [(a - .3, b + .3) for a, b in O[k]["jalan"]] + [(s.a.t(g["mulai"]) - .2, s.a.t(g["sampai"]) + .2) for g in s.d["tokoh"][k].get("lihat") or []]
            for t, sisi, u, hd, dn, jn, v in h.gestur[k]:
                if any(t < b and t + u + hd + dn > a for a, b in tulis): continue          # yang ditulis sutradara menang
                dd = s.duduk(k, t); kecil = jn.endswith("_kecil"); p = np.array((GESTUR_DUDUK if dd else GESTUR)[jn.replace("_kecil", "")], float); n = len(p); p[:min(n, 3)] += np.array(v[:min(n, 3)]) * ((1.3, 1.1) if dd else (1.3, 1.4, 1.2)); d0 = np.array(REHAT, float)
                if not dd and sisi != ("R" if s.hadap(k, t) > 0 else "L"): p = np.array((18.5 + v[0], -8.4 + 1.6 * v[1], 9.0 + v[2], 4.0))          # lengan sisi jauh: gestur rendah dan terbuka; target tinggi terbaca seperti berkacak pinggang
                if not dd: p = d0 + (p - d0) * (.60 if kecil else 1) * (.86 + .14 * min(1.2, O[k]["wt"][0]))
                j_ = float(np.linalg.norm((p - np.array([13.5, -19.5]) if dd else p[:3] - d0[:3]))); u2, dn = max(u, j_ * .043), max(dn, j_ * .044); t -= (u2 - u) * .82; u = u2          # jarak jauh butuh waktu lebih: laju puncak tangan tetap wajar
                G[sisi].append((t, u, hd, dn, jn, tuple(float(x) for x in p)))
            for z in G.values(): z.sort(key=lambda g: g[0])
        return h

    def gerak(s, k):
        """perjalanan tokoh k, terurut. J = langkah terencana (telapak terkunci, berangkat dan berhenti dari sikap berdiri); None = berjalan menjauh/mendekat"""
        if k in s._gerak: return s._gerak[k]
        o = []; awal = s.d["tokoh"][k]["pos"]
        for g in s.d.get("gerak") or []:
            if g["s"] != k: continue
            q0, q1 = [float(v) for v in g.get("dari", awal)], [float(v) for v in g["ke"]]; a = s.a.t(g["mulai"]); D = math.dist(q0, q1); v = float(g.get("laju", 3.4 if g.get("cara") == "lari" else 1.0)); J = None; b = a + D / v; dx = abs(q1[0] - q0[0])
            if g.get("cara") != "lari" and dx > .3 and dx >= .8 * abs(q1[1] - q0[1]):
                sat = 50.0 / float(s.d["tokoh"][k].get("tinggi", 1.0)); lk = min(21.0, 9 + 12.5 * v); n = max(2, round(dx * sat / lk + .2)); lk = dx * sat / (n - .2); tp = max(.36, lk / (v * dx / D * sat)); b = a + tp * (n + 1.08) + .1; J = Jalan(b, n=n, langkah=lk, tempo=tp, arah=1 if q1[0] > q0[0] else -1, dari_diam=True)
            o.append(dict(g, a=a, b=b, q0=q0, q1=q1, J=J)); awal = q1
        s._gerak[k] = o; return o

    def _main(s, k, T):
        """blocking per shot: `main: {G: {aksi, di: [x, y], ke: [x, y], hadap, ekspresi, sejak, cepat, benda, dengan}}`. Hanya yang tertulis di `main` yang hadir di shot itu"""
        i, z, b = s.a.shot_di(T); m = z.get("main"); return None if m is None else (dict(m[k] or {}), z["t"], b) if k in m else ()

    def pos(s, k, T):
        q = s._main(k, T)
        if q and "di" in q[0]:
            m, t0, t1 = q; d0 = np.array(m["di"], float)
            if "ke" in m:
                a_ = s.a.t(m.get("pindah", m.get("mulai")), t0); D = math.dist(m["di"], m["ke"]); v = float(m.get("laju", 3.3 if m.get("aksi") == "lari" else .95)); w = max(0.0, T - a_) * v / max(D, .01); w = w if m.get("terus") else min(1.0, w); d0 = d0 + (np.array(m["ke"], float) - d0) * w
            return tuple(float(v) for v in d0)
        p = np.array(s.d["tokoh"][k]["pos"], float)
        for i, g in enumerate(s.gerak(k)):
            if T < g["a"] and (i or "dari" not in g): break
            q0, q1 = np.array(g["q0"]), np.array(g["q1"])
            if g["J"]: x0 = g["J"].x(g["a"] - 1); p = q0 + (q1 - q0) * (1 - g["J"].x(T) / x0)
            else: p = q0 + (q1 - q0) * clamp((T - g["a"]) / max(g["b"] - g["a"], .01))
        return tuple(float(v) for v in p)

    def _tinggi(s, k, T): p = s.pos(k, T); q = s._main(k, T); return p[2] if len(p) > 2 else float(q[0].get("z", 0)) if q else 0.0

    def hadir(s, k, T):
        q = s._main(k, T)
        if q is not None: return bool(q)
        q = s.d["tokoh"][k]; return s.a.t(q.get("masuk"), -1) <= T <= s.a.t(q.get("keluar"), 1e9)

    def duduk(s, k, T):
        v = s.d["tokoh"][k].get("duduk"); return False if not v else True if v is True else T >= s.a.t(v)

    def hadap(s, k, T):
        h = s._rencana[k]["h0"]
        for g in s.d["tokoh"][k].get("berbalik") or []:
            if T >= s.a.t(g["mulai"]): h = int(g["hadap"])
        for g in s.gerak(k):
            f = 1 if g["q1"][0] > g["q0"][0] else -1
            if (g["a"] <= T or "dari" in g) and T < g["b"] and abs(g["q1"][0] - g["q0"][0]) > .05: return f
            if T >= g["b"]: h = int(g.get("hadap", f if abs(g["q1"][0] - g["q0"][0]) > .05 else h))
        return h

    # ------------------------------------------------------------ satu tokoh pada waktu T
    def pemeran(s, k, T):
        q = s._main(k, T); return s._beraksi(k, T, *q) if q and (q[0].get("aksi") or "di" in q[0]) else s._pemeran(k, T)

    def _beraksi(s, k, T, m, t0, t1):
        """tokoh menjalankan satu aksi dari pustaka gerak (392 aksi) selama shot: sudah bergerak saat gambar dipotong, wajah dan bibir tetap mengikuti naskah"""
        a, q = s.a, s.d["tokoh"][k]; ch = m.get("ch") or q.get("ch") or s.film["tokoh"][k]["ch"]; pos = s.pos(k, T); K = s.hidup.di(k, T); sd = s._rencana[k]["sd"]; h = int(m.get("hadap", s.hadap(k, T))); nama = m.get("aksi", "still"); v = float(m.get("cepat", 1)); hg = float(m.get("tinggi", q.get("tinggi", 1.0)))
        ex = m.get("ekspresi"); W = a.wajah(k, T) if not ex else [(-9, ex[0] if isinstance(ex, list) else ex)] + ([(a.t(ex[1]), ex[2])] if isinstance(ex, list) else []); bicara = a.mulut(k, T); eo = s.hidup.buka(k, T)
        c = dict(ch=ch, pos=pos[:2], z=pos[2] if len(pos) > 2 else float(m.get("z", 0)), seed=sd + 3, ex=W, hgt=hg, kunci_nama=k); bd = m.get("benda") or {}
        if nama == "lari":
            c0 = {**c, "act": "diam", "t0": -3, "prm": dict(energy=0, in_place=False)}; D = max(.1, math.dist(m["di"], m.get("ke", m["di"]))); laju = float(m.get("laju", 3.3)); f = 1 if m.get("ke", m["di"])[0] >= m["di"][0] else -1; p0 = akting(max(0.0, T), view="three_quarter", facing=f, napas=0, kiri=(REHAT,), kanan=(REHAT,), seed=sd); p0 = lari(p0, (T - t0) * laju * SATUAN / hg / SIKLUS_LARI, arah=f, lelah=float(m.get("lelah", 0)))
            c0["post"] = lambda p, t: replace(p0, expression=p.expression, expr_from=p.expr_from, expr_k=p.expr_k, eye_open=eo, mouth_shape=bicara, hair_sway=K["rambut"] - .5 * f, coat_wind=-K["kain"] - .6 * f, prop_R=bd.get("kanan"), prop_L=bd.get("kiri"), fx=()); return c0
        if nama in ("mendaki", "menjauh", "mendekat"):          # berjalan ke tujuan yang terlihat: siklus kaki mengikuti jarak tempuh, berhenti wajar di ujung
            A, B = np.array(m["di"], float), np.array(m.get("ke", m["di"]), float); D = max(.05, float(np.hypot(*(B - A)[:2]))); laju = float(m.get("laju", .95)) * D / max(.05, math.dist(m["di"], m.get("ke", m["di"]))); a_ = s.a.t(m.get("mulai"), t0); jauh = min(D, max(0.0, T - a_) * laju) if not m.get("terus") else max(0.0, T - a_) * laju; f = 1 if B[0] >= A[0] else -1
            c0 = {**c, "act": "diam", "t0": -3, "prm": dict(energy=0, in_place=False)}; p0 = akting(max(0.0, T), view="three_quarter", facing=f, napas=0, kiri=(REHAT,), kanan=(REHAT,), seed=sd)
            if nama == "mendaki": p0 = mendaki(p0, jauh * SATUAN / hg / SIKLUS_DAKI + float(m.get("fase", 0)), f, float(m.get("miring", (B[2] - A[2]) / D if len(A) > 2 else .3)), float(m.get("berat", .5)), m.get("tongkat", True))
            else:
                p0 = lurus(p0, jauh * SATUAN / hg / SIKLUS_LURUS, nama == "menjauh")
                if not m.get("terus") and jauh >= D - 1e-6: q0 = akting(max(0.0, T), view="back" if nama == "menjauh" else "front", facing=1, napas=0, kiri=(REHAT,), kanan=(REHAT,), seed=sd); u = mj((T - a_ - D / laju) / .35); mx = lambda x, y: tuple(i + (j - i) * u for i, j in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u; p0 = replace(q0, **{k_: mx(getattr(p0, k_), getattr(q0, k_)) for k_ in ("root_dx", "root_dy", "lean", "foot_L", "foot_R", "arm3_L", "arm3_R", "shrug_L", "shrug_R", "head_tilt")})
                if bd.get("dua"): p0 = replace(p0, arm3_L=(6.5, -9.0, 13.0), arm3_R=(6.5, -9.0, 13.0), prop_both=bd["dua"])
                p0 = replace(p0, prop_R=bd.get("kanan"), prop_L=bd.get("kiri"))
            tn_ = float(m.get("tunduk", 0)); c0["post"] = lambda p, t: replace(p0, expression=p.expression, expr_from=p.expr_from, expr_k=p.expr_k, eye_open=eo, mouth_shape=bicara, head_pitch=p0.head_pitch + tn_, dada=K["dada"], hair_sway=K["rambut"], coat_wind=p0.coat_wind - K["kain"], fx=()); return c0
        prm = dict(direction=h, energy=float(m.get("energi", .5)), in_place=True, seed=sd + 3)
        if m.get("dengan"): x2 = s.pos(m["dengan"], T)[0]; prm["partner_dx"] = (x2 - pos[0]) * SATUAN / hg; prm["role"] = m.get("peran", "a"); prm["partner_dz"] = (s._tinggi(m["dengan"], T) - s._tinggi(k, T)) * SATUAN / hg
        if m.get("barang"): prm["item"] = m["barang"]
        c.update(act=nama, t0=s.a.t(m.get("mulai"), t0) - float(m.get("sejak", .45)), lambat=v, prm=prm); jalan = "ke" in m and nama in ("walk", "walk_tired", "walk_happy", "stroll", "march", "sneak", "limp")
        if nama == "walk" and "ke" in m: D = math.dist(m["di"], m["ke"]); c["path"] = [(t0, *m["di"]), (t0 + D / float(m.get("laju", .95)), *m["ke"])]
        if jalan: prm["direction"] = 1 if m["ke"][0] >= m["di"][0] else -1
        if m.get("lalu"): c["acts"] = [(s.a.t(w), n) for w, n in m["lalu"]]          # aksi berikutnya di shot yang sama
        kursi = m.get("kursi", True); ly = float(m.get("lirik_y", 0)); tn = float(m.get("tunduk", 0))
        def post(p, t):
            u = dict(eye_open=p.eye_open * eo, dada=K["dada"], alis=s.hidup.alis(k, T, K["mikro_k"]), hair_sway=p.hair_sway + K["rambut"], coat_wind=p.coat_wind - K["kain"], fx=(), head_pitch=p.head_pitch + tn, look_y=max(-.9, min(.95, p.look_y + ly)), miring=p.miring - 1.0 * K["miring"], look=max(-.85, min(.85, p.look + .5 * K["lx"])))
            if bicara is not None or not m.get("mulut"): u["mouth_shape"] = bicara if bicara is not None else p.mouth_shape
            if bicara is None and p.mouth_open and nama not in ("yawn", "menguap", "eat", "makan", "laugh", "tertawa", "bersorak", "giggle"): u["mouth_open"] = 0
            if not kursi: u["seat"] = None
            if nama == "walk" and bd.get("dua"): u.update(arm3_L=(6.5, -9.0, 13.0), arm3_R=(6.5, -9.0, 13.0), pole_L=6, pole_R=6)          # membawa barang sambil berjalan
            if not jalan: u["root_dx"] = max(-7.0, min(7.0, p.root_dx))          # aksi di tempat tidak hanyut keluar bingkai
            for sisi, kc in (("kiri", "prop_L"), ("kanan", "prop_R"), ("dua", "prop_both")):
                if sisi in bd: u[kc] = bd[sisi]
            return replace(p, **u)
        c["post"] = post; return c

    def _pemeran(s, k, T):
        a, q, r = s.a, s.d["tokoh"][k], s._rencana[k]; ch = q.get("ch") or s.film["tokoh"][k]["ch"]; x, y = s.pos(k, T)[:2]; h = s.hadap(k, T); sd = r["sd"]; bd = q.get("benda") or {}
        c = dict(ch=ch, pos=(x, y), z=float(q.get("z", 0)), t0=-3, seed=sd + 3, ex=a.wajah(k, T), prm=dict(energy=0), hgt=float(q.get("tinggi", 1.0)), kunci_nama=k)
        ms = a.mulut(k, T); K = s.hidup.di(k, T); eo = s.hidup.buka(k, T) * (1 + K["mata"])
        toleh = [r["arah"][0][1] if r["arah"] and r["arah"][0][0] <= .4 else 16.0 * h] + [(t, .55, v) for t, v in r["arah"]]; yaw = jalur(toleh, T); dulu = jalur(toleh, T + .14); mata = max(-.6, min(.6, (dulu - yaw) * .09 + .10 * h))
        lihat = next((g for g in q.get("lihat") or [] if a.t(g["mulai"]) <= T <= a.t(g["sampai"])), None); tunduk = 0.0; ly = 0.0
        for g in q.get("lihat") or []:        # melihat ponsel/benda/langit: tunduk positif ke bawah
            t0, t1 = a.t(g["mulai"]), a.t(g["sampai"]); w = ez((T - t0) / .45) * (1 - ez((T - t1) / .5)); tunduk += w * float(g.get("tunduk", 14)); ly += w * .05 * float(g.get("tunduk", 14)); yaw += w * (float(g.get("toleh", yaw)) - yaw)
        yaw = max(-46.0, min(46.0, yaw + K["yaw"])); tunduk += K["tunduk"]; mata = max(-.85, min(.85, mata + K["lx"])); ly = max(-.9, min(.95, ly + K["ly"]))
        umum = dict(eye_open=eo, mouth_open=0, mouth_shape=ms, dada=K["dada"], miring=-1.25 * K["miring"], alis=s.hidup.alis(k, T, K["mikro_k"]), hair_sway=K["rambut"], coat_wind=-K["kain"])
        jl = next((g for g in s.gerak(k) if not g["J"] and g.get("cara") != "lari" and g["a"] <= T < g["b"]), None); lr = next((g for g in s.gerak(k) if g.get("cara") == "lari" and g["a"] <= T < g["b"]), None); lk = next((g["J"] for g in reversed(s.gerak(k)) if g["J"] and (g["a"] <= T or ("dari" in g and g is s.gerak(k)[0]))), None)
        if jl:
            q0 = tuple(jl["q0"]); t1 = jl["b"]; f = 1 if jl["ke"][0] >= q0[0] else -1; pg = bd.get("kiri") or bd.get("kanan")
            c.update(act="walk", t0=jl["a"], prm=dict(direction=f, energy=.32), path=[(jl["a"], *q0), (t1, *jl["ke"])], post=lambda p, t: replace(p, **umum, prop_L=pg if f > 0 else None, prop_R=pg if f < 0 else None)); return c
        if s.duduk(k, T):
            ps = q.get("tangan_duduk") or [[5.5, -4.6], [13.5, float(q.get("meja", -19.5))]]; bawah, atas = ps      # tangan jauh di paha, tangan dekat di meja (bukan simetris)
            v = np.array(atas, float); depan = "R" if h > 0 else "L"
            for t, u, hd, dn, jn, ke in r["G"]["R"] + r["G"]["L"]:
                if t <= T <= t + u + hd + dn: w = mj((T - t) / u) if T < t + u else 1 if T < t + u + hd else 1 - mj((T - t - u - hd) / dn); v = v + (np.array(ke or GESTUR_DUDUK[jn], float) - v) * w + np.array([1.5, .5]) * math.sin(math.pi * w) ** 2          # busur di sekitar siku, bukan garis lurus
            naik = min(1.0, float(np.hypot(*(v - np.array(atas, float)))) / 5); q_ = "R" if h > 0 else "L"; v = v + np.array([K["tx" + q_] * (.35 + .65 * naik), K["ty" + q_] * naik])          # di meja tangan hanya bergeser, tidak melayang
            cd = 2.4 * h - h * K["condong"]; dx = K["x"]; pr = bd.get("kanan") or bd.get("kiri"); near, far = tuple(v), tuple(bawah); L_, R_ = (far, near) if depan == "R" else ((-near[0], near[1]), (-far[0], far[1]))
            def tetap(p): X, Y = rot(p, -2.4 * h); return rot((X - dx, Y), cd)          # titik kontak meja diam walau badan condong atau bergeser
            L_, R_ = tetap(L_), tetap(R_)
            c.update(act="duduk", t0=-20, vol=.95, prm=dict(direction=h, energy=0, secondary=False, in_place=False))
            c["post"] = lambda p, t: replace(p, **umum, seat=None, fx=(), head_yaw=yaw, head_pitch=tunduk, look=mata, look_y=ly, root_dx=dx, lean=cd, head_tilt=K["miring"], hand_L=L_, hand_R=R_, bend_L=-h, bend_R=-h, arm_over=True, prop_L=pr if depan == "L" else None, prop_R=pr if depan == "R" else None, shrug_L=K["bahuL"], shrug_R=K["bahuR"])
            return c
        def lintasan(sisi):
            benda = bd.get({"L": "kiri", "R": "kanan"}[sisi]); saku = q.get("saku", "") in ({"L": "kiri", "R": "kanan"}[sisi], "dua"); d0 = SAKU if saku else PONSEL if benda in ("ponsel", "phone") else PEGANG if benda else REHAT; o = [d0]
            for t, u, hd, dn, jn, ke in r["G"][sisi]: o += [(t, u, tuple(ke) if ke else GESTUR[jn]), (t + u + hd, dn, d0)]
            return o, ((0 if not r["G"][sisi] else -9, 1e9) if saku and not any(g[0] <= T <= g[0] + g[1] + g[2] + g[3] for g in r["G"][sisi]) else None)
        kr, sl = lintasan("L"); kn, sr = lintasan("R")
        tb = q.get("tampak", "three_quarter"); tb = "front" if tb == "three_quarter" and s.hadap(k, T - .09) != s.hadap(k, T + .09) else tb      # berbalik lewat tampak depan, tidak membalik dalam satu frame
        p0 = akting(max(0.0, T), view=tb, langkah=lk, facing=h, berat=(K["w"],), miring=(K["miring"],), condong=(K["condong"],), napas=0, kiri=kr, kanan=kn, saku_L=sl, saku_R=sr, prop_L=bd.get("kiri"), prop_R=bd.get("kanan"), seed=sd)
        g3 = lambda a3, q_, pk: a3 if pk else (a3[0] + K["tx" + q_], a3[1] + K["ty" + q_] - .16 * K["dada"], a3[2] + K["tz" + q_])
        p0 = replace(p0, **umum, shrug_L=p0.shrug_L + K["bahuL"], shrug_R=p0.shrug_R + K["bahuR"], root_dx=p0.root_dx + K["x"], arm3_L=g3(p0.arm3_L, "L", p0.pocket_L), arm3_R=g3(p0.arm3_R, "R", p0.pocket_R))
        if lr:                # laju siklus = laju tanah, jadi telapak tidak meluncur
            D = math.dist(lr["q0"], lr["q1"]); v = D / (lr["b"] - lr["a"]); p0 = lari(p0, (T - lr["a"]) * v * SATUAN / float(q.get("tinggi", 1.0)) / SIKLUS_LARI, arah=h, lelah=float(lr.get("lelah", 0)))
        c.update(act="diam", prm=dict(energy=0, in_place=False), post=lambda p, t: replace(p0, head_yaw=None if p0.view == "back" else yaw, head_pitch=tunduk, look=mata, look_y=ly, expression=p.expression, expr_from=p.expr_from, expr_k=p.expr_k, foot_L=p0.foot_L, foot_R=p0.foot_R, fx=()))
        return c

    def _waktu_layar(s, q):
        w = lambda v: {**v, "pada": s.a.t(v["pada"])}; return {**q, **{k: [w(v) for v in q[k]] for k in ("pesan", "kartu") if k in q}, **{k: s.a.t(q[k]) for k in ("mulai", "diangkat") if k in q}}

    # ------------------------------------------------------------ satu frame
    def kamera(s, k):
        """gerak kamera shot ke-k. Ditulis (`gerak_kamera`) atau dipilih dari isi shot; arah pada sudut yang sama tidak bolak-balik, jenis tidak sama dengan shot sebelumnya"""
        if not hasattr(s, "_kam"):
            s._kam = []; a = s.a
            for i, z in enumerate(a.SH):
                b = a.SH[i + 1]["t"] if i + 1 < len(a.SH) else a.END; d = s.film.get("plat", {}).get(z["plat"], {}); m = z.get("gerak_kamera", d.get("gerak_kamera")); r = np.random.default_rng(zlib.crc32(f"kam{a.id}{i}{z['plat']}".encode()))
                jalan = [g for q in s.urut for g in s.gerak(q) if min(b, g["b"]) - max(z["t"], g["a"]) > .5 and s.hadir(q, max(z["t"], g["a"]))]; L_ = [l for l in a.L if l["b"] > z["t"] and l["a"] < b]; emosi = {HD.kelas(l["ex"]) for l in L_}; lalu = s._kam[-1]["m"] if s._kam else ""
                if m is None:
                    if any(n in z or n in d for n in ("dorong", "geser", "maju", "layar")): m = "naskah"
                    elif jalan: m = "ikut"
                    elif i == 0 and b - z["t"] > 1.6: m = "pembuka"
                    elif i == len(a.SH) - 1 and i and b - z["t"] > 1.6: m = "mundur"
                    elif emosi & {"marah", "sedih", "kecewa", "terkejut", "pikir"}: m = "dorong"
                    else: m = str(r.choice([q for q in ("dorong", "geser", "ayun") if q != lalu]))
                sama = next((q for q in reversed(s._kam) if q["plat"] == z["plat"] and q["m"] == m), None); sg = sama["sg"] if sama else int(r.choice((-1, 1))); s._kam.append(dict(m=m, sg=sg, plat=z["plat"], jalan=jalan, a=z["t"], b=b, pegang=float(z.get("pegang", d.get("pegang", s.d.get("pegang", .55 if emosi & {"marah", "gugup"} else 0))))))
        return s._kam[k]

    def _cam(s, pl, k, u, T, zoom, sx, sy, g_):
        """kamera virtual pada waktu T: dolly/truck berparalaks, laju hampir tetap, berangkat dan berhenti lembut"""
        K = s.kamera(k); lama = K["b"] - K["a"]; e = .7 * u + .3 * ez(u); q = min(1.0, .45 + lama / 7); tx, ty, tz = float(g_("geser", 0)) * (u - .5), 0.0, float(g_("maju", 0)) * ez(u); gaib = set(g_("sembunyi", []) or []); hanya = g_("hanya", None); tepi = pl[2].get("wref", pl[2]["w"]) / pl[2]["f"] * .55; Z = [v[2] for v in (F.world(pl, (*s.pos(n, T)[:2], 1.2 + s._tinggi(n, T))) for n in s.urut if s.hadir(n, T) and n not in gaib and (not hanya or n in hanya)) if v[2] > .8 and abs(v[0]) < v[2] * tepi]
        if not Z: h_, w_ = pl[5].shape[:2]; Z = [float(np.clip(np.percentile(pl[5][h_ // 3:2 * h_ // 3:8, w_ // 3:2 * w_ // 3:8], 25), .2, 8.0))]          # shot tanpa tokoh: jarak benda di tengah bingkai
        Z = min(Z)
        lebar = F.W / (pl[2]["f"] / Z * F.W / pl[2].get("wref", pl[2]["w"]) * 1.12 * zoom); m = K["m"]          # lebar bidang tokoh dalam meter: gerak kamera sebanding dengan ukuran shot
        if m == "dorong": tz += .055 * Z * e * q; tx += .012 * lebar * K["sg"] * (e - .5)
        elif m == "mundur": tz += .05 * Z * (1 - e) * q
        elif m == "pembuka": tz += .075 * Z * e * q; ty += .030 * lebar * (1 - e); tx += .02 * lebar * K["sg"] * (e - .5)
        elif m == "geser": tx += .055 * lebar * K["sg"] * (e - .5) * q; tz += .012 * Z * e
        elif m == "ayun": tx += .032 * lebar * K["sg"] * (e - .5) * q; sx -= .020 * K["sg"] * (e - .5) * q; tz += .022 * Z * e          # memutari tokoh: menggeser sambil membingkai ulang
        elif m == "ikut" and K["jalan"]:          # mengikuti pejalan, terlambat sedikit seperti operator sungguhan
            g = K["jalan"][0]; n = g["s"]; X = lambda t: s.pos(n, t)[0]; xs = np.mean([X(T - .30 + .1 * j) for j in range(-3, 4)]); x1 = X(min(K["b"], g["b"])); tx += float(np.clip((xs - x1) * .22, -.050 * lebar, .050 * lebar)); tz += .02 * Z * e
        if "urutan" in s.film.get("plat", {}).get(s.a.SH[k]["plat"], {}):          # benda 3D yang bergerak punya tepi tajam dekat kamera: paralaks dibatasi 1,4% lebar supaya tidak melengkung; sisa geraknya dari zoom
            i_ = F.plate(s.a.SH[k]["plat"])[1][::24, ::24]; di = float(np.percentile(i_, 97) - np.percentile(i_, 3)) + 1e-3; w_ = pl[2].get("wref", pl[2]["w"]); lx = .014 * w_ / pl[2]["f"] / di; lz = .028 / di; z0 = tz; tx, ty, tz = lx * math.tanh(tx / lx), lx * math.tanh(ty / lx), lz * math.tanh(tz / lz); zoom *= 1 + .7 * max(0.0, z0 - tz) / Z
        cam = F.Cam(pl[2], tx=tx, ty=ty, tz=tz, zoom=zoom, sx=sx, sy=sy); c0 = F.Cam(pl[2], zoom=zoom, sx=float(g_("sx", 0)), sy=float(g_("sy", 0))); kr, kn = 0.0, 0.0          # penjaga bingkai: kepala yang utuh di bingkai asli tetap utuh selama kamera bergerak
        for n in s.urut:
            if n in set(g_("sembunyi", []) or []) or not s.hadir(n, T): continue
            q = F.world(pl, (*s.pos(n, T)[:2], s._tinggi(n, T) + (1.12 if s.duduk(n, T) else 1.5) * float(s.d["tokoh"][n].get("tinggi", 1)))); r = .27
            if q[2] < .8: continue
            a0, _y, m0 = c0.out(*q); a1, _y, m1 = cam.out(*q)
            dalam = (min(a0 - r * m0, F.W - a0 - r * m0) / F.W - .015) / .10
            if dalam > 0:
                gerak = abs(s.pos(n, K["b"] - .04)[0] - s.pos(n, K["a"] + .01)[0]) > .02; w = ez(min(1.0, dalam)) if gerak else 1.0          # tokoh yang sedang masuk/keluar bingkai: penjaga menguat perlahan, latar tidak meloncat
                kr, kn = max(kr, w * (.02 * F.W - a1 + r * m1)), max(kn, w * (a1 + r * m1 - .98 * F.W))
        sx += (kr - kn) / F.W
        if K["pegang"]: P = lambda f, n: math.sin(2 * math.pi * f * T + n) * .6 + math.sin(2 * math.pi * f * 1.83 * T + n * 2.3) * .4; sx += .0030 * K["pegang"] * P(.31, 1 + k); sy += .0024 * K["pegang"] * P(.43, 2.7 + k)
        return F.Cam(pl[2], tx=tx, ty=ty, tz=tz, zoom=zoom, sx=sx, sy=sy)

    def _fokus(s, n, k, T):
        """fokus: pembicara -> 0 tajam .. 1 kabur, berpindah halus (rack focus) saat pembicara berganti"""
        L_ = [l for l in s.a.L if l["s"] in s.urut and not l["batin"]]
        if not L_: return 0.0
        kunci = [0.0 if L_[0]["s"] == n else 1.0] + [(l["a"] - .15, .55, 0.0 if l["s"] == n else 1.0) for l in L_]; return jalur(kunci, T)

    def gambar(s, T, fi=0, teks=True, paksa=None):
        a = s.a; k, z, b = paksa or a.shot_di(T)
        if paksa is None and k and z.get("transisi") == "larut" and T - z["t"] < (lr := float(z.get("lama_transisi", .6))):          # larut: dua shot bertumpuk, gerak tetap berjalan di keduanya
            w = ez((T - z["t"]) / lr); x = s.gambar(T, fi, False, (k - 1, a.SH[k - 1], z["t"] + lr)).astype(np.float32); y = s.gambar(T, fi, False, (k, z, b)).astype(np.float32); return s._teks((x + (y - x) * w).astype(np.uint8), T) if teks else (x + (y - x) * w).astype(np.uint8)
        u = clamp((T - z["t"]) / max(.1, b - z["t"])); d = s.film.get("plat", {}).get(z["plat"], {}); mb = "mobil" in d or "dunia" in d or "grafis" in d; bebas = str(d.get("set", "")).startswith("foto360:"); pl = None if mb or bebas else F.plate(z["plat"]); g_ = lambda n, v: z.get(n, d.get(n, v)); ulang = sum(1 for q in a.SH[:k] if q["plat"] == z["plat"])
        zoom = float(g_("zoom", 1.0)) + float(g_("dorong", 0)) * (.7 * u + .3 * ez(u)) + (0 if "zoom" in z else (0, .05, .025, .07)[ulang % 4]) * float(g_("variasi", 1))
        if "dunia" in d: import dunia_film as DF; im = DF.frame(s, k, T)          # tokoh, cahaya, dan kamera sudah menyatu di ruang 3D
        elif "grafis" in d: im = s._grafis({**d["grafis"], **(z.get("grafis") or {})}, T - z["t"], b - z["t"])
        elif mb: im = F.cv2.resize(F.urutan(z["plat"], int(clamp((T - z["t"]) * FPS + 1e-4, 0, FM.frame(d) - 1))), (F.W, F.H), interpolation=F.cv2.INTER_CUBIC); im = np.clip(im, 0, 1)      # kamera dan tokoh (pengemudi) sudah ada di urutan 3D
        elif "urutan" in d: q_ = int(clamp((T - z["t"] - float(z.get("tunda", 0))) * FPS + 1e-4, 0, FM.frame(d) - 1)); q_ = FM.frame(d) - 1 - q_ if z.get("balik") else q_; dl = F.urutan_dalam(z["plat"], q_); pl = (F.urutan(z["plat"], q_), dl[0] if dl else pl[1], *pl[2:6], dl[1] if dl else pl[6])
        if bebas: im, inv, pl, cam, guling, kstate = s._bebas(d, z, u, T, b - z["t"]); al = dict(uap=()); fokus = g_("fokus", None); smb = set(g_("sembunyi", []) or []); hanya = g_("hanya", None)
        pl0 = pl; as_ = None if bebas else g_("asal", None)
        if as_ is not None and not mb:          # titik tokoh dipindah ke tengah bingkai: tokoh yang berjalan menembus beberapa lokasi (potongan bersambung) tetap di tempat yang tepat
            if as_ == "otomatis": n_ = g_("fokus", None) or s.urut[0]; as_ = (s.pos(n_, z["t"] + (b - z["t"]) * .55)[0] - float(g_("geser_asal", 0)), 0)
            G_ = np.eye(4); G_[0, 3], G_[1, 3] = float(as_[0]), float(as_[1]); pl = (*pl[:3], G_ @ pl[3], np.linalg.inv(G_ @ pl[3]), *pl[5:])
        if not mb and not bebas: cam = s._cam(pl, k, u, T, zoom, float(g_("sx", 0)), float(g_("sy", 0)), g_); al = AL.bawaan(d); im, inv, p3 = F.warp(pl, cam, AL.geser(z["plat"], al, T), True); im = AL.cahaya(im, p3, z["plat"], al, T, F); im = AL.kembang_api(im, inv, pl, cam, [{**q_, "t": s.a.t(q_["pada"])} for q_ in s.d["kembang_api"]], T, F) if s.d.get("kembang_api") and z["plat"] in (s.d.get("langit_plat") or [z["plat"]]) else im; im = LS.pasang(im, pl, cam, (dict(s._papan(T), samar=float(g_("samar_layar", 0))) if s._papan(T) else s.isi_layar.get(z["plat"])), T, F); fokus = g_("fokus", None); smb = set(g_("sembunyi", []) or []); hanya = g_("hanya", None)
        if z.get("layar"):            # shot sisipan ponsel: tanpa tokoh, waktu pesan mengikuti dialog
            import layar; im = layar.sisipan(im, T, u, s._waktu_layar(z["layar"]))
        if bebas and s.d.get("kembang_api"): im = AL.kembang_api(im, inv, pl, cam, [{**q_, "t": s.a.t(q_["pada"])} for q_ in s.d["kembang_api"]], T, F)
        C = [] if z.get("layar") or mb else [s.pemeran(q, T) for q in s.urut if s.hadir(q, T) and q not in smb and (hanya is None or q in hanya)]; L = {**s.cahaya, **{a_: tuple(b_) if isinstance(b_, list) else b_ for a_, b_ in (CAHAYA[g_("cahaya", {})] if isinstance(g_("cahaya", {}), str) else g_("cahaya", {}) or {}).items()}}
        RG_ = [] if mb else [{**q_, "t": s.a.t(q_.get("mulai", 0)), "s": s.a.t(q_.get("sampai", "tamat")), **({"nyala_": [s.a.t(v) - s.a.t(q_.get("mulai", 0)) for v in q_["nyala"]]} if q_.get("nyala") else {}), **{w_ + "_": s.a.t(q_[w_]) - s.a.t(q_.get("mulai", 0)) for w_ in ("putus", "belah") if q_.get(w_) is not None}} for q_ in s.d.get("grafis_ruang") or [] if not q_.get("plat") or z["plat"] in q_["plat"]]
        if RG_: import grafis_ruang as GX; bt_ = min((F.world(pl, (*c["pos"], 1.0))[2] for c in C), default=None); im = GX.gambar(im, inv, pl0, cam, RG_, T, F, bt_)
        if bebas and (g_("cahaya", None) in (None, "otomatis")): import gaya_sinema as GS; L = {**L, **GS.cahaya_lokasi(d, kstate["arah"])}
        for c in sorted(C, key=lambda c: -F.world(pl, (*c["pos"], 1.0))[2] if c["pos"] else 0):
            if fokus == "pembicara": w = s._fokus(c["kunci_nama"], k, T); c["focus"] = 5 * w if w > .06 else 0; c["dim"] = 1 - .22 * w
            elif fokus and c["kunci_nama"] != fokus: c["focus"] = 5; c["dim"] = .74
            F.actor(im, inv, pl, cam, c, T, a.END, L, float(s.d.get("bayang", .6)))
        if RG_ and bt_ is not None: im = GX.gambar(im, inv, pl0, cam, RG_, T, F, bt_, True)
        if not mb and not z.get("layar") and al["uap"]: AL.uap(im, inv, pl, cam, al["uap"], T, F)
        g = dict(sat=1.06, warm=.012, con=1.06, ev=1.0, **{}); g.update(s.d.get("grade") or {}); g.update(g_("grade", {}) or {}); du = 0 if "dunia" in d or "grafis" in d else float(s.d.get("debu", .4))
        if du: F.dust(im, T, 30, 5, (1, .84, .60), du)
        if s.d.get("hujan") and not {"dunia", "grafis"} & set(d): F.rain(im, T, k=float(s.d["hujan"]))
        im = im if "grafis" in d else F.grade(im, T, fi=fi, **g)
        if g_("gaya", s.d.get("gaya", s.film.get("gaya"))) and "grafis" not in d: import gaya_sinema as GS; im = GS.terapkan(np.clip(im, 0, 1), g_("gaya", s.d.get("gaya", s.film.get("gaya"))), F.W, F.H)
        if bebas and abs(guling) > 1e-3: q_ = abs(math.sin(guling)) * F.H / F.W + math.cos(guling); im = F.cv2.warpAffine(im, F.cv2.getRotationMatrix2D((F.W / 2, F.H / 2), math.degrees(guling), q_), (F.W, F.H), flags=F.cv2.INTER_LINEAR, borderMode=F.cv2.BORDER_REFLECT)
        r = min(1, T / float(s.d.get("buka", .5)) if s.d.get("buka", .5) else 1) * min(1, max(0, (a.END - T) / float(s.d.get("tutup", .5))) if s.d.get("tutup", .5) else 1)
        im = (np.clip(im * r, 0, 1) * 255).astype(np.uint8)
        return s._teks(im, T) if teks else im

    def _bebas(s, d, z, u, T, lama):
        """kamera bebas di pindaian 360 derajat (foto360.kamera/hidup); sasaran = tokoh yang hadir, diikuti dengan sedikit tertinggal"""
        import foto360 as Q; t0, t1 = z["t"], z["t"] + lama; N_ = [n for n in ([z["ikuti"]] if z.get("ikuti") else s.urut) if s.hadir(n, clamp(T, t0, t1 - 1e-3))]
        def ks(T_):
            T_ = clamp(T_, t0, t1 - 1e-3); X = [np.mean([s.pos(n, clamp(T_ - j, t0, t1 - 1e-3))[:2] for n in N_], 0) if N_ else np.zeros(2) for j in (0, .10, .20, .30)]; return Q.kamera(d, z, clamp((T_ - t0) / max(.1, lama)), T_, lama, tuple(np.mean(X, 0)))
        k = ks(T); im, inv, M, f = Q.hidup(d, k, F.W, F.H, ks(T - 1 / FPS) if T - 1 / FPS > t0 else ks(T + 1 / FPS) if z.get("sapu_masuk") else None); c = dict(f=f / 1.12, cx=F.W / 2, cy=F.H / 2, w=F.W, wref=F.W, h=F.H); return im, inv, (im, inv, c, M, np.linalg.inv(M), 1 / inv, inv), F.Cam(c), k["guling"], k

    def _papan(s, T):
        """grafis di layar studio narator: ditulis pada kalimat (`grafis: {jenis, tema, isi}`), tampil sampai grafis berikutnya, tetap berjalan walau kamera berpindah"""
        G = [(max(0.0, l["a"] - .22), l["d"]["grafis"]) for l in s.a.L if l["d"].get("grafis")]; i = max((k for k, g in enumerate(G) if g[0] <= T + 1e-6), default=0)          # -.22 = saat shot otomatis berpindah, jadi isi layar berganti tepat di potongan
        return None if not G else dict(jenis="grafis", isi=G[i][1], dari=G[i][0], lama=(G[i + 1][0] if i + 1 < len(G) else s.a.END + 1) - G[i][0])

    def _grafis(s, q, t, d):
        """plat motion graphics (modul gerak-grafis): {jenis, tema, isi}; masuk dan keluar mengikuti panjang shot"""
        return GR().gambar(q["jenis"], F.W, F.H, t, d, q.get("isi"), q.get("tema", "emas")).astype(np.float32) / 255

    def _teks(s, im, T):
        im = s.subtitel(im, T); p = Image.fromarray(im); dr = ImageDraw.Draw(p, "RGBA"); m = s.film.get("tanda_air", "")          # bawaan bersih: pengguna memasang logo sendiri
        if m: dr.text((F.W * .05, F.H * .045), m, font=font("title", int(F.W * .028)), fill=(226, 190, 104, 165))
        return np.asarray(p)

    def subtitel(s, im, T):
        L = s.a.L; i = next((k for k, q in enumerate(L) if q["a"] - .05 <= T <= min(q["b"] + .25, L[k + 1]["a"] - .24 if k + 1 < len(L) else 1e9)), None)
        if i is None or s.film.get("subtitle", True) is False or L[i]["d"].get("subtitle") is False or (s.film.get("plat", {}).get(s.a.shot_di(T)[1]["plat"], {}).get("grafis") or {}).get("jenis") in ("kinetik", "ungkap", "judul", "ruang", "pembuka", "penutup"): return im          # kalimat yang sudah tampil sebagai grafis tidak diulang
        fr = potongan(L[i]["w"]); q = next((r for r, nx in zip(fr, fr[1:] + [None]) if T < (nx[0][1] - .02 if nx else 1e9)), fr[-1]); 
        if T > q[-1][2] + .7: return im          # kalimat sudah selesai walau rekamannya masih bergema
        p = Image.fromarray(im); d = ImageDraw.Draw(p, "RGBA"); f = font("subtitle", int(min(F.W, F.H) * .050 * float(s.film.get("subtitle_ukuran", 1)))); pj = lambda r: d.textlength(" ".join(w[0] for w in r), font=f)
        ln = [q] if pj(q) <= F.W * .80 or len(q) < 3 else min(([q[:k], q[k:]] for k in range(1, len(q))), key=lambda z: max(pj(z[0]), pj(z[1])) + (F.W * .12 if gantung(z[0][-1][0]) else 0) + (F.W * .3 if len(z[1]) == 1 else 0)); y = int(F.H * (float(s.film.get("plat", {}).get(s.a.shot_di(T)[1]["plat"], {}).get("subtitle_y") or s.film.get("subtitle_y", .905 if F.H <= F.W else .89 if "grafis" in s.film.get("plat", {}).get(s.a.shot_di(T)[1]["plat"], {}) else .845)) - .006 * (len(ln) - 1)))
        kini = max((w[1] for w in q if w[1] - .02 <= T), default=None)          # satu kata menyala pada satu waktu
        for r in ln:
            x = (F.W - pj(r)) / 2
            for w in r: d.text((x, y), w[0], font=f, fill=(247, 206, 110, 255) if w[1] == kini and T <= w[2] + .04 else (250, 247, 240, 255), stroke_width=max(1 if s.film.get("subtitle_ukuran") else 2, round(min(F.W, F.H) / 270 * min(1, float(s.film.get("subtitle_ukuran", 1))) ** 1.5)), stroke_fill=(10, 8, 6, 235), anchor="lm"); x += d.textlength(w[0] + " ", font=f)
            y += int(max(F.H * .040, min(F.W, F.H) * .062) * float(s.film.get("subtitle_ukuran", 1)))
        return np.asarray(p)


def _ik(p, c, t):
    """tangan duduk (2D di meja) -> IK 3D: siku selalu di sisi yang benar, titik kontak tidak bergeser"""
    return ke3d(p) if c["act"] == "duduk" and p.arm3_L is None else p
F.HOOK["pose"] = _ik
