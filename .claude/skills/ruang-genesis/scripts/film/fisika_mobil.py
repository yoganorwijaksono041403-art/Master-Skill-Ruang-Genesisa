"""Fisika kendaraan (tanpa Blender): satu sumber laju, jarak, dan suspensi untuk GAMBAR (set/uji_jalan.py) dan SUARA (suara_mobil.py), jadi keduanya selalu sinkron."""
import math
import numpy as np
FPS = 30


def fisika(n, v0, a, seed=2, kemudi=None):
    """integrasi 240 Hz: laju, jarak, dan suspensi (angguk karena akselerasi, guling karena menikung, naik-turun karena jalan)"""
    dt = 1 / 240; rng = np.random.default_rng(seed); T = np.arange(int(n * 240 / FPS) + 240) * dt; acc = np.array([a(t) for t in T]); v = np.maximum(0, v0 + np.cumsum(acc) * dt); s = np.cumsum(v) * dt; ph = rng.uniform(0, 6.28, 14); lam = np.geomspace(1.6, 28, 14); am = .0021 * (lam / 6) ** .55
    jln = lambda q: sum(k * np.sin(2 * np.pi * q / l + p) for k, l, p in zip(am, lam, ph)); wb = 2.8; dep, blk = jln(s), jln(s - wb); st = np.array([kemudi(t) if kemudi else 0 for t in T]); lat = v ** 2 / wb * np.tan(np.radians(st))
    def pegas(tgt, f, z): x = u = 0.; o = []; w = 2 * math.pi * f; x = tgt[0]; [o.append(x) or None for _ in ()]; out = np.zeros(len(tgt)); 
    def pg(tgt, f, z):
        w = 2 * math.pi * f; x, u = float(tgt[0]), 0.; out = np.zeros(len(tgt))
        for i, g in enumerate(tgt): u += (w * w * (g - x) - 2 * z * w * u) * dt; x += u * dt; out[i] = x
        return out
    angguk = pg(-acc * .26 + np.degrees((blk - dep) / wb) * .75, 1.55, .32); guling = pg(-lat * .33, 1.5, .34); naik = pg((dep + blk) / 2 * .85, 1.7, .30); i = (np.arange(n) * 240 / FPS).astype(int); return dict(s=s[i], v=v[i], angguk=angguk[i], guling=guling[i], naik=naik[i], belok=st[i])


SHOT = {   # durasi (dtk), laju awal m/s, percepatan(t), kemudi(t), pengemudi (sprite, sudut)
    "A": dict(d=2.6, v0=27, a=lambda t: 3.2, st=lambda t: .28 * math.sin(t * 1.3), sopir=("depan", 0)),
    "B": dict(d=1.9, v0=34, a=lambda t: 2.2, st=lambda t: 0, sopir=("samping", -90)),
    "C": dict(d=2.4, v0=38, a=lambda t: .6, st=lambda t: 0, sopir=("depan", 0)),
    "E": dict(d=1.6, v0=17, a=lambda t: 1.2, st=lambda t: .5 * math.sin(t * 1.6), sopir=("depan", 0)),
    "D": dict(d=2.2, v0=36, a=lambda t: 1.5 if t < 1.1 else -7.5, st=lambda t: 0, sopir=("belakang", 180))}
PARKIR = dict(datang=78, turun=30, pintu=42, tuang=96)          # jumlah frame urutan: BMW datang ke depan kafe, pintu mobil dibuka, pintu kafe dibuka, espresso dituang


def frame(d):
    """jumlah frame yang tersedia untuk plat bermobil d ({mobil, jalan} atau {urutan})"""
    if "urutan" in d: return PARKIR[d["urutan"]]
    return int(SHOT[d.get("jalan", "A")]["d"] * FPS)
