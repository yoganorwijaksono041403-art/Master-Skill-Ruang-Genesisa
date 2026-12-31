"""ADEGAN mode film: tokoh 2.5D bermain di plat 3D. Semua gerak punya alasan: bicara, menoleh ke pembicara, gestur yang ditulis, berjalan.

Aturan akting yang dikunci di sini (dari revisi pengguna): tubuh diam selain napas; hanya pembicara yang menggerakkan mulut; pendengar
menoleh ke pembicara sekali dengan jeda alami; tangan hanya bergerak bila ditulis di `gestur`; tangan bulat di semua ukuran shot.
"""
import math, zlib
from dataclasses import replace
import numpy as np
from PIL import Image, ImageDraw
import mesin as F
import fisika_mobil as FM, layar_set as LS
import character as CH
from animate import Pose
from common import font, clamp
from jalur import P
from naskah import FPS, Adegan, ez, gantung, potongan
from akting import REHAT, SAKU, Jalan, jalur, kedip, ke3d, lari, tokoh as akting

CH.EXPRESSIONS.setdefault("terkejut_s", CH.X(CH.E(h=2.9, kind="round"), mouth="o")); CH.EXPRESSIONS.setdefault("panik_s", CH.X(CH.E(1.5, 4.3, .0, kind="round"), mouth="flat")); CH.EXPRESSIONS.setdefault("bingung_s", CH.X(CH.E(-1.1, 3.2, .0), mouth="flat"))
CH.EXPRESSIONS.setdefault("sendu", CH.X(CH.E(-1.0, 2.0, .3), mouth="flat")); CH.EXPRESSIONS.setdefault("senyum_tipis", CH.X(CH.E(.4, 2.6, .1), mouth="smile"))
# target tangan 3D (keluar badan, bawah, depan, siku terangkat): berdiri
GESTUR = dict(tunjuk=(16.5, -20.0, 9.0, 14), buka=(14.0, -13.5, 10.0, 12), tekan=(9.5, -16.0, 12.0, 10), dada=(1.5, -20.0, 9.5, 14), minum=(-1.6, -25.6, 13.5, 26), angkat=(15.0, -23.0, 8.0, 16), saku=SAKU, rehat=REHAT)
# duduk di meja: posisi tangan 2D relatif pinggul (kontak meja tetap)
GESTUR_DUDUK = dict(tunjuk=(17, -27), buka=(15, -25), tekan=(13, -25), dada=(6, -27), minum=(7, -31), angkat=(15, -28))
SATUAN, SIKLUS_LARI = 50.0, 2 * 13.6 / .30           # satuan rig per meter; jarak satu siklus lari (kiri+kanan)
PEGANG = (3.0, -14.5, 11.5, 8); PONSEL = (-.6, -17.5, 12.0, 12)
CAHAYA = dict(
    interior=dict(key=(1.42, 1.12, .84), amb=(.44, .41, .43), rim=(1.75, 1.22, .68), dir=(-.25, .75, .6), refl=.10),
    malam=dict(key=(1.10, .88, .64), amb=(.36, .34, .36), rim=(1.45, .98, .55), dir=(-.35, .70, .62), refl=.16),
    siang=dict(key=(1.55, 1.45, 1.30), amb=(.62, .66, .74), rim=(1.6, 1.5, 1.3), dir=(-.45, .80, .45)),
    dingin=dict(key=(.90, .98, 1.15), amb=(.34, .38, .48), rim=(1.0, 1.2, 1.6), dir=(.35, .72, .55), refl=.10))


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
    for z in d.get("shot") or []: q_("plat", z.get("plat"), film.get("plat") or {})
    for k in (d.get("tokoh") or {}).values(): [q_("gestur", g.get("jenis"), GESTUR) for g in k.get("gestur") or []]
    if X: raise SystemExit(f"adegan {d.get('id', n + 1)}: " + "; ".join(dict.fromkeys(X)))


class Panggung:
    def __init__(s, film, n):
        periksa_nama(film, n); s.a = Adegan(film, n); s.film = film; s.d = s.a.d; s.urut = list(s.d["tokoh"]); s._gerak = {}; s._rencana = {k: s._susun(k) for k in s.urut}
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
        return dict(sd=sd, G=G, arah=arah, h0=h0, kedip=s._kedipan(k, sd))

    def _kedipan(s, k, sd):
        r = np.random.default_rng(zlib.crc32(f"{s.a.id}{k}".encode())); t, o = .9 + .8 * r.random(), []
        while t < s.a.END + 1: o.append(t); t += 2.9 + 2.4 * r.random()
        return o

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

    def pos(s, k, T):
        p = np.array(s.d["tokoh"][k]["pos"], float)
        for i, g in enumerate(s.gerak(k)):
            if T < g["a"] and (i or "dari" not in g): break
            q0, q1 = np.array(g["q0"]), np.array(g["q1"])
            if g["J"]: x0 = g["J"].x(g["a"] - 1); p = q0 + (q1 - q0) * (1 - g["J"].x(T) / x0)
            else: p = q0 + (q1 - q0) * clamp((T - g["a"]) / max(g["b"] - g["a"], .01))
        return tuple(float(v) for v in p)

    def hadir(s, k, T):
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
        a, q, r = s.a, s.d["tokoh"][k], s._rencana[k]; ch = q.get("ch") or s.film["tokoh"][k]["ch"]; x, y = s.pos(k, T); h = s.hadap(k, T); sd = r["sd"]; bd = q.get("benda") or {}
        c = dict(ch=ch, pos=(x, y), z=float(q.get("z", 0)), t0=-3, seed=sd + 3, ex=a.wajah(k, T), prm=dict(energy=0), hgt=float(q.get("tinggi", 1.0)), kunci_nama=k)
        ms = a.mulut(k, T); eo = kedip(T, r["kedip"]); nyala = lambda t: math.sin(2 * math.pi * T / (3.9 + sd * .23) + sd)
        toleh = [r["arah"][0][1] if r["arah"] and r["arah"][0][0] <= .4 else 16.0 * h] + [(t, .55, v) for t, v in r["arah"]]; yaw = jalur(toleh, T); dulu = jalur(toleh, T + .14); mata = max(-.6, min(.6, (dulu - yaw) * .09 + .10 * h))
        lihat = next((g for g in q.get("lihat") or [] if a.t(g["mulai"]) <= T <= a.t(g["sampai"])), None); tunduk = 0.0; ly = 0.0
        for g in q.get("lihat") or []:        # melihat ponsel/benda/langit: tunduk positif ke bawah
            t0, t1 = a.t(g["mulai"]), a.t(g["sampai"]); w = ez((T - t0) / .45) * (1 - ez((T - t1) / .5)); tunduk += w * float(g.get("tunduk", 14)); ly += w * .05 * float(g.get("tunduk", 14)); yaw += w * (float(g.get("toleh", yaw)) - yaw)
        jl = next((g for g in s.gerak(k) if not g["J"] and g.get("cara") != "lari" and g["a"] <= T < g["b"]), None); lr = next((g for g in s.gerak(k) if g.get("cara") == "lari" and g["a"] <= T < g["b"]), None); lk = next((g["J"] for g in reversed(s.gerak(k)) if g["J"] and (g["a"] <= T or ("dari" in g and g is s.gerak(k)[0]))), None)
        if jl:
            q0 = tuple(jl["q0"]); t1 = jl["b"]; f = 1 if jl["ke"][0] >= q0[0] else -1; pg = bd.get("kiri") or bd.get("kanan")
            c.update(act="walk", t0=jl["a"], prm=dict(direction=f, energy=.32), path=[(jl["a"], *q0), (t1, *jl["ke"])], post=lambda p, t: replace(p, mouth_open=0, mouth_shape=ms, eye_open=eo, prop_L=pg if f > 0 else None, prop_R=pg if f < 0 else None)); return c
        if s.duduk(k, T):
            mj = float(q.get("meja", -19.5)); ps = q.get("tangan_duduk") or [[5.5, -4.6], [13.5, mj]]; bawah, atas = ps      # tangan jauh di paha, tangan dekat di meja (bukan simetris)
            v = np.array(atas, float); depan = "R" if h > 0 else "L"
            for t, u, hd, dn, jn, ke in r["G"]["R"] + r["G"]["L"]:
                if t <= T <= t + u + hd + dn: w = ez((T - t) / u) if T < t + u else 1 if T < t + u + hd else 1 - ez((T - t - u - hd) / dn); v = v + (np.array(ke or GESTUR_DUDUK[jn], float) - v) * w
            maju = max([ez((T - l["a"] + .35) / .55) * ez((l["b"] + .6 - T) / .55) for l in a.L if l["s"] == k and l["a"] - .4 < T < l["b"] + .7] or [0]); bh = .22 * nyala(T); pr = bd.get("kanan") or bd.get("kiri"); near, far = tuple(v), tuple(bawah); L_, R_ = (far, near) if depan == "R" else ((-near[0], near[1]), (-far[0], far[1]))
            c.update(act="duduk", t0=-20, vol=.95, prm=dict(direction=h, energy=0, secondary=False))
            c["post"] = lambda p, t: replace(p, seat=None, fx=(), eye_open=eo, mouth_open=0, mouth_shape=ms, head_yaw=yaw, head_pitch=tunduk, look=mata, look_y=ly, lean=(3.2 + 1.6 * maju) * h, head_tilt=1.2 * h, hand_L=L_, hand_R=R_, bend_L=-h, bend_R=-h, arm_over=True, prop_L=pr if depan == "L" else None, prop_R=pr if depan == "R" else None, shrug_L=bh, shrug_R=bh)
            return c
        def lintasan(sisi):
            benda = bd.get({"L": "kiri", "R": "kanan"}[sisi]); saku = q.get("saku", "") in ({"L": "kiri", "R": "kanan"}[sisi], "dua"); d0 = SAKU if saku else PONSEL if benda in ("ponsel", "phone") else PEGANG if benda else REHAT; o = [d0]
            for t, u, hd, dn, jn, ke in r["G"][sisi]: o += [(t, u, tuple(ke) if ke else GESTUR[jn]), (t + u + hd, dn, d0)]
            return o, ((0 if not r["G"][sisi] else -9, 1e9) if saku and not any(g[0] <= T <= g[0] + g[1] + g[2] + g[3] for g in r["G"][sisi]) else None)
        kr, sl = lintasan("L"); kn, sr = lintasan("R"); berat = [.45 * (1 if sd % 2 else -1)]
        if a.END > 9: berat.append((4.0 + sd * 1.7, 1.6, -.45 * (1 if sd % 2 else -1)))        # pindah tumpuan satu kali, pelan
        tb = q.get("tampak", "three_quarter"); tb = "front" if tb == "three_quarter" and s.hadap(k, T - .09) != s.hadap(k, T + .09) else tb      # berbalik lewat tampak depan, tidak membalik dalam satu frame
        p0 = akting(max(0.0, T), view=tb, langkah=lk, facing=h, berat=berat, kiri=kr, kanan=kn, saku_L=sl, saku_R=sr, prop_L=bd.get("kiri"), prop_R=bd.get("kanan"), seed=sd, kedipan=r["kedip"])
        if lr:                # laju siklus = laju tanah, jadi telapak tidak meluncur
            D = math.dist(lr["q0"], lr["q1"]); v = D / (lr["b"] - lr["a"]); p0 = lari(p0, (T - lr["a"]) * v * SATUAN / float(q.get("tinggi", 1.0)) / SIKLUS_LARI, arah=h, lelah=float(lr.get("lelah", 0)))
        c.update(act="diam", post=lambda p, t: replace(p0, head_yaw=None if p0.view == "back" else yaw, head_pitch=tunduk, look=mata, look_y=ly, mouth_open=0, mouth_shape=ms, eye_open=eo, expression=p.expression, expr_from=p.expr_from, expr_k=p.expr_k, foot_L=p0.foot_L, foot_R=p0.foot_R, fx=()))
        return c

    def _waktu_layar(s, q):
        w = lambda v: {**v, "pada": s.a.t(v["pada"])}; return {**q, **{k: [w(v) for v in q[k]] for k in ("pesan", "kartu") if k in q}, **{k: s.a.t(q[k]) for k in ("mulai", "diangkat") if k in q}}

    # ------------------------------------------------------------ satu frame
    def gambar(s, T, fi=0, teks=True):
        a = s.a; k, z, b = a.shot_di(T); u = clamp((T - z["t"]) / max(.1, b - z["t"])); d = s.film.get("plat", {}).get(z["plat"], {}); mb = "mobil" in d; pl = None if mb else F.plate(z["plat"]); g_ = lambda n, v: z.get(n, d.get(n, v)); ulang = sum(1 for q in a.SH[:k] if q["plat"] == z["plat"])
        zoom = float(g_("zoom", 1.0)) + float(g_("dorong", .045)) * u + (0 if "zoom" in z else (0, .05, .025, .07)[ulang % 4]) * float(g_("variasi", 1))
        if mb: im = F.cv2.resize(F.urutan(z["plat"], int(clamp((T - z["t"]) * FPS + 1e-4, 0, FM.frame(d) - 1))), (F.W, F.H), interpolation=F.cv2.INTER_CUBIC); im = np.clip(im, 0, 1)      # kamera dan tokoh (pengemudi) sudah ada di urutan 3D
        elif "urutan" in d: pl = (F.urutan(z["plat"], int(clamp((T - z["t"]) * FPS + 1e-4, 0, FM.frame(d) - 1))),) + tuple(pl[1:])
        if not mb: cam = F.Cam(pl[2], tx=float(g_("geser", 0)) * (u - .5), tz=float(g_("maju", 0)) * ez(u), zoom=zoom, sx=float(g_("sx", 0)), sy=float(g_("sy", 0))); im, inv = F.warp(pl, cam); im = im.copy(); im = LS.pasang(im, pl, cam, s.isi_layar.get(z["plat"]), T, F); fokus = g_("fokus", None); smb = set(g_("sembunyi", []) or []); hanya = g_("hanya", None)
        if z.get("layar"):            # shot sisipan ponsel: tanpa tokoh, waktu pesan mengikuti dialog
            import layar; im = layar.sisipan(im, T, u, s._waktu_layar(z["layar"]))
        C = [] if z.get("layar") or mb else [s.pemeran(q, T) for q in s.urut if s.hadir(q, T) and q not in smb and (hanya is None or q in hanya)]; L = {**s.cahaya, **{a_: tuple(b_) if isinstance(b_, list) else b_ for a_, b_ in (g_("cahaya", {}) or {}).items()}}
        for c in sorted(C, key=lambda c: -c["pos"][1]):
            if fokus and c["kunci_nama"] != fokus: c["focus"] = 5; c["dim"] = .74
            F.actor(im, inv, pl, cam, c, T, a.END, L, float(s.d.get("bayang", .6)))
        g = dict(sat=1.06, warm=.012, con=1.06, ev=1.0, **{}); g.update(s.d.get("grade") or {}); g.update(g_("grade", {}) or {}); du = float(s.d.get("debu", .4))
        if du: F.dust(im, T, 30, 5, (1, .84, .60), du)
        if s.d.get("hujan"): F.rain(im, T, k=float(s.d["hujan"]))
        im = F.grade(im, T, fi=fi, **g); r = min(1, T / float(s.d.get("buka", .5)) if s.d.get("buka", .5) else 1) * min(1, max(0, (a.END - T) / float(s.d.get("tutup", .5))) if s.d.get("tutup", .5) else 1)
        im = (np.clip(im * r, 0, 1) * 255).astype(np.uint8)
        if not teks: return im
        im = s.subtitel(im, T); p = Image.fromarray(im); dr = ImageDraw.Draw(p, "RGBA"); m = s.film.get("tanda_air", "RUANG GENESIS")
        if m: dr.text((F.W * .05, F.H * .045), m, font=font("title", int(F.W * .028)), fill=(226, 190, 104, 165))
        return np.asarray(p)

    def subtitel(s, im, T):
        L = s.a.L; i = next((k for k, q in enumerate(L) if q["a"] - .05 <= T <= min(q["b"] + .25, L[k + 1]["a"] - .24 if k + 1 < len(L) else 1e9)), None)
        if i is None or s.film.get("subtitle", True) is False: return im
        fr = potongan(L[i]["w"]); q = next((r for r, nx in zip(fr, fr[1:] + [None]) if T < (nx[0][1] - .02 if nx else 1e9)), fr[-1]); p = Image.fromarray(im); d = ImageDraw.Draw(p, "RGBA"); f = font("subtitle", int(F.W * .050)); pj = lambda r: d.textlength(" ".join(w[0] for w in r), font=f)
        ln = [q] if pj(q) <= F.W * .80 or len(q) < 3 else min(([q[:k], q[k:]] for k in range(1, len(q))), key=lambda z: max(pj(z[0]), pj(z[1])) + (F.W * .12 if gantung(z[0][-1][0]) else 0) + (F.W * .3 if len(z[1]) == 1 else 0)); y = int(F.H * (float(s.film.get("subtitle_y", .845)) - .006 * (len(ln) - 1)))
        kini = max((w[1] for w in q if w[1] - .02 <= T), default=None)          # satu kata menyala pada satu waktu
        for r in ln:
            x = (F.W - pj(r)) / 2
            for w in r: d.text((x, y), w[0], font=f, fill=(247, 206, 110, 255) if w[1] == kini and T <= w[2] + .04 else (250, 247, 240, 255), stroke_width=max(2, F.W // 270), stroke_fill=(10, 8, 6, 235), anchor="lm"); x += d.textlength(w[0] + " ", font=f)
            y += int(F.H * .040)
        return np.asarray(p)


def _ik(p, c, t):
    """tangan duduk (2D di meja) -> IK 3D: siku selalu di sisi yang benar, titik kontak tidak bergeser"""
    return ke3d(p) if c["act"] == "duduk" and p.arm3_L is None else p
F.HOOK["pose"] = _ik
