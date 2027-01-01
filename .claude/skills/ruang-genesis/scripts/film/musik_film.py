"""Musik orisinal per suasana (FluidR3 GM, lisensi MIT). segs=[(t0, suasana)], dipakai semua film."""
import subprocess, mido, numpy as np, soundfile as sf
SR = 48000
CH = dict(  # progresi (nada dasar D minor / F mayor)
 gelap=[(38, (50, 53, 57)), (34, (46, 53, 58)), (31, (43, 50, 58)), (33, (45, 49, 52))], tegang=[(38, (50, 53, 57)), (39, (51, 55, 58)), (38, (50, 53, 57)), (33, (45, 49, 55))],
 sedih=[(38, (57, 62, 65)), (34, (58, 62, 65)), (41, (57, 60, 65)), (36, (55, 60, 64)), (31, (55, 58, 62)), (33, (57, 61, 64))], hangat=[(41, (57, 60, 65)), (36, (55, 60, 64)), (38, (57, 62, 65)), (34, (58, 62, 65))],
 selidik=[(38, (50, 57, 62)), (38, (50, 57, 63)), (34, (50, 58, 62)), (33, (49, 57, 61))], harap=[(41, (60, 65, 69)), (36, (60, 64, 67)), (38, (62, 65, 69)), (34, (62, 65, 70)), (41, (60, 65, 69)), (36, (60, 64, 67)), (34, (58, 62, 65)), (41, (60, 65, 69))])
BAR = dict(gelap=3.4, tegang=2.4, sedih=3.0, hangat=2.8, selidik=2.6, harap=3.0)
def buat(segs, akhir, out):
    ev = []; r = np.random.default_rng(7); tk = lambda s: int(s * 960)
    def n(c, k, t, d, v): ev.append((tk(max(0, t)), "note_on", c, int(k), int(np.clip(v, 1, 110)))); ev.append((tk(max(0, t) + d), "note_off", c, int(k), 0))
    for j, (a, md) in enumerate(segs):
        b = segs[j + 1][0] if j + 1 < len(segs) else akhir; B = BAR[md]; nb = max(1, round((b - a) / B)); B = (b - a) / nb
        for i in range(nb):
            t = a + i * B; bs, ch = CH[md][i % len(CH[md])]; g = i / max(1, nb - 1)
            if md == "gelap": [n(2, k, t, B * 1.05, 44 + 10 * g) for k in ch]; n(3, bs, t, B, 50); n(0, ch[2] + 12, t + B * .5, 2, 30)
            elif md == "tegang":
                [n(2, k, t, B * 1.02, 40 + 16 * g) for k in ch]; [n(5, bs + (12 if q % 4 == 3 else 0), t + q * B / 8, B / 9, 46 + (8 if q % 4 == 0 else 0) + 10 * g) for q in range(8)]; n(6, 36, t, .8, 58 + 14 * g) if i % 2 == 0 else None
            elif md == "sedih": [n(0, k, t + q * B / 6, 2.6, 42 + (5 if q == 2 else 0) + r.integers(0, 5)) for q, k in enumerate((bs + 12, ch[0], ch[1], ch[2], ch[1], ch[0] + (12 if i % 2 else 0)))]; [n(2, k, t, B * 1.05, 26 + 12 * g) for k in ch]
            elif md == "hangat": [n(0, k, t + q * B / 4, 2.2, 44 + r.integers(0, 6)) for q, k in enumerate((bs + 12, ch[0], ch[1], ch[2]))]; [n(4, k, t, B, 30) for k in ch]
            elif md == "selidik": [n(5, k, t + q * B / 4, .3, 50 - 6 * (q % 2)) for q, k in enumerate((bs + 12, ch[1], ch[2], ch[1]))]; n(3, bs, t, B, 42); [n(2, k, t, B, 26) for k in ch[1:]]
            else: [n(0, k, t + q * B / 6, 2.4, 46 + 12 * g + r.integers(0, 5)) for q, k in enumerate((bs + 12, ch[0], ch[1], ch[2], ch[0] + 12, ch[1]))]; [n(2, k, t, B * 1.05, 40 + 22 * g) for k in ch]; n(3, bs, t, B, 50 + 10 * g); n(4, ch[2] + (12 if i % 2 else 7), t, B, 30 + 16 * g)
    ev.sort(key=lambda e: e[0]); m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000))
    for c, p in ((0, 0), (2, 48), (3, 43), (4, 89), (5, 45), (6, 47)): tr.append(mido.Message("program_change", channel=c, program=p))
    last = 0
    for t, ty, c, k, v in ev: tr.append(mido.Message(ty, channel=c, note=k, velocity=v, time=t - last)); last = t
    m.save(out + ".mid"); subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", str(SR), "-F", out + ".wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", out + ".mid"], check=True, capture_output=True); return sf.read(out + ".wav")[0]
