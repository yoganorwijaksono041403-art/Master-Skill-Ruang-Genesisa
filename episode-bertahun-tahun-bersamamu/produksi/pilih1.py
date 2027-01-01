"""Scene 1: tandai frame yang potongan teksnya berubah, supaya hanya itu yang dirender ulang"""
import sys, pathlib; sys.argv = ["x"]
import scene1 as S
def lama(W_):
    fr = [[]]
    for w in W_:
        fr[-1].append(w)
        if len(fr[-1]) >= 6 or w[0][-1] in ".?!," and len(fr[-1]) >= 3: fr.append([])
    fr = [q for q in fr if q]
    if len(fr) > 1 and len(fr[-1]) == 1: a = fr.pop(); fr[-1] += a
    return fr
akt = lambda fr, T: next((r for r, nx in zip(fr, fr[1:] + [None]) if T < (nx[0][1] - .02 if nx else 1e9)), fr[-1])
d = pathlib.Path("hasil/s1"); o = pathlib.Path("hasil/s1_teks_lama"); o.mkdir(exist_ok=True); c = 0; n = int(S.END * 30)
for k in range(n):
    T = k / 30; i = next((j for j, q in enumerate(S.L) if q["a"] - .05 <= T <= min(q["b"] + .25, S.L[j + 1]["a"] - .24 if j + 1 < len(S.L) else 1e9)), None)
    if i is None: continue
    W = S.L[i]["w"]; a, b = akt(lama(W), T), akt(S.potongan(W), T)
    if a != b or len(a) > 5:
        f = d / f"{k:05d}.jpg"
        if f.exists(): f.rename(o / f.name); c += 1
print("Scene 1 teks berubah:", c, "dari", n)
