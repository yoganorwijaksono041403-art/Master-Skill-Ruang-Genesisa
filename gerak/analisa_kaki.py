import sys, collections
for m in (0, 1):
    rows = [l.split() for l in open(f"/tmp/claude-0/s/549635331046/scratchpad/kaki_{m}.log")]
    D = collections.defaultdict(dict)
    for r in rows:
        t, ch, s, x, pl = r[:5]; D[(ch, s)][round(float(t) * 30)] = (float(x), int(pl))
    res = []
    for k, fr in D.items():
        for f in sorted(fr):
            if f - 1 in fr and fr[f][1] and fr[f - 1][1]: res.append(abs(fr[f][0] - fr[f - 1][0]))
    res.sort()
    print(("SEBELUM" if m == 0 else "SESUDAH"), f"sampel menapak {len(res)}; geser px/frame rata {sum(res)/max(1,len(res)):.2f}, maks {max(res) if res else 0:.2f}, median {res[len(res)//2] if res else 0:.2f}")
