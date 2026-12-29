"""Suara kendaraan sintetis (bebas lisensi) yang dikunci ke fisika uji_jalan: rpm dari laju & gigi, bunyi ban basah, angin, Doppler.
python suara_mobil.py <urutan mobil:shot,...> <keluaran.wav>"""
import sys, math
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scipy.signal import butter, sosfilt, lfilter
from scipy.io import wavfile
import uji_jalan as U
SR = 48000; FPS = 30
MESIN = {"m3": dict(sil=6, gigi=(15.5, 25, 35, 46, 58), idle=900, naik=7000, kasar=1.0), "innova": dict(sil=4, gigi=(9, 17, 27, 38, 52), idle=800, naik=3600, kasar=.85), "avanza": dict(sil=4, gigi=(12, 21, 32, 45, 58), idle=800, naik=5200, kasar=.6), "agya_gr": dict(sil=3, gigi=(12, 21, 32, 45, 58), idle=850, naik=5600, kasar=.65)}
bp = lambda x, a, b, o=2: sosfilt(butter(o, (a, b), "band", fs=SR, output="sos"), x)
lp = lambda x, f, o=2: sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)


def suara(n, sh, seed):
    q = U.SHOT[sh]; NF = int(q["d"] * FPS) + 1; P = U.fisika(NF + 2, q["v0"], q["a"], 2, q["st"]); t = np.arange(int(NF / FPS * SR)) / SR; ti = np.arange(NF + 2) / FPS; v = np.interp(t, ti, P["v"]); s = np.interp(t, ti, P["s"]); a = np.gradient(v, t); m = MESIN[n]; rng = np.random.default_rng(seed)
    g = np.searchsorted(np.array(m["gigi"][:-1]) * .80, v); vg = np.array(m["gigi"])[g]; rpm = np.maximum(m["idle"], m["naik"] * v / vg); k = int(.09 * SR); rpm = np.convolve(np.pad(rpm, k // 2, "edge"), np.ones(k) / k, "valid")[:len(t)]
    # pendengar: di mobil kamera (A,B,D,E) atau di pinggir jalan (C) dengan Doppler
    if sh == "C": ys = P["s"][(NF - 1) // 2] + 1.0; dx = 3.15; r = np.sqrt((s - ys) ** 2 + dx ** 2); td = np.clip(t - (r - r[0]) / 343, 0, None); att = np.clip(4.2 / r, 0, 1) ** 1.1; pan = np.clip((s - ys) / 16, -1, 1) * .85; rpm_l = np.interp(td, t, rpm); dop = 1 / (1 + np.gradient(r, t) / 343); att *= np.where(s > ys, 1.12, .9)
    else: rpm_l, dop, att, pan = rpm, 1., np.ones(len(t)) * (.78 if sh in "AE" else .95 if sh == "B" else 1.0), np.zeros(len(t)) + (.12 if sh in "AE" else 0)
    f = rpm_l / 60 * m["sil"] / 2 * dop; jit = lp(rng.normal(0, 1, len(t)), 28); jit /= jit.std(); ph = 2 * np.pi * np.cumsum(f * (1 + .006 * jit)) / SR; beban = np.clip(.62 + a * .07, .25, 1.1); x = np.zeros(len(t))
    for h, amp in ((.5, .50), (1, 1.), (1.5, .42), (2, .62), (2.5, .22), (3, .40), (4, .26), (5, .17), (6, .12), (8, .07)): x += amp * np.sin(h * ph + .7 * h + .25 * np.sin(ph * .5)) * (1 + .12 * jit)
    x = np.tanh(x * (.75 + .75 * beban) * m["kasar"]); x += bp(rng.normal(0, 1, len(t)), 180, 1500) * (.5 + .5 * np.sin(ph)) * .55 * beban * m["kasar"]; x = lp(x, 2600 if n == "m3" else 1700) * (.55 + .45 * beban) * (1. if n == "m3" else .62)
    if sh in "D": x[t > 1.1] *= (.45 + .55 * np.exp(-(t[t > 1.1] - 1.1) * 5))        # lepas gas saat mengerem
    w = v / 38; ban = bp(rng.normal(0, 1, len(t)), 350, 5200) * .20 * w ** 1.6; air = bp(rng.normal(0, 1, len(t)), 2500, 9500) * .11 * w ** 2 * (1 + .35 * lp(rng.normal(0, 1, len(t)), 9) / .02 * .02); angin = lp(rng.normal(0, 1, len(t)), 420) * .55 * w ** 2 * (0 if sh == "C" else 1); y = (x * .42 + ban + air + angin) * att
    e = np.minimum(1, np.minimum(t / .03, (t[-1] - t) / .03)); y = y * e; L, R = y * np.cos((pan + 1) * np.pi / 4) * 1.414, y * np.sin((pan + 1) * np.pi / 4) * 1.414; print(n, sh, "rpm", int(rpm.min()), int(rpm.max()), "v", round(v.min() * 3.6), round(v.max() * 3.6), "km/j", round(t[-1], 2), "dtk"); return np.stack([L, R], 1)


if __name__ == "__main__":
    b = [suara(*q.split(":"), 10 + i) for i, q in enumerate(sys.argv[1].split(","))]; y = np.concatenate(b); amb = lp(np.random.default_rng(1).normal(0, 1, (len(y), 2)).T, 300).T * .05; y = y + amb; y = y / np.abs(y).max() * .85; wavfile.write(sys.argv[2], SR, (y * 32767).astype(np.int16))
