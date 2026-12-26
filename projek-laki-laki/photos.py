import edit, film as F, numpy as np, cv2
from film import *
edit._i(True); F.Q = "high"
A = lambda c, x, y, a="diam", e="tersenyum", **k: dict(ch=c, pos=(x, y), act=a, ex=e, prm=dict(energy=.2), **k)
L = [("kafe", (0, .2), [A("ll_pria", -.32, .1), A("ll_istri", .32, .1, e="bahagia")], edit.SUN, 1.3), ("jalan_hujan", (0, -1.6), [A("ll_pria", -.7, -1.7), A("ll_istri", .7, -1.7), A("ll_bocah", -.22, -1.9, "wave", "tertawa"), A("ll_putri", .26, -1.9, "diam", "senang")], edit.WARM, 1.25), ("kelas", (0, 0), [A("ll_remaja", -.3, 0, "diam", "tersenyum"), A("ll_guru", .35, .1)], edit.WARM, 1.3), ("atap", (0, -1.2), [A("ll_putri", 0, -1.3, "clap", "tertawa"), A("ll_ibu", .62, -1.1), A("ll_bocah", -.55, -1.2, "jump", "senang")], edit.SUN, 1.2), ("dapur", (0, 0), [A("ll_istri", -.35, .1, e="bahagia"), A("ll_ibu", .4, .15)], edit.WARM, 1.3), ("kafe", (0, 0), [A("ll_kemeja", -.6, .1), A("ll_istri", 0, .15, e="bahagia"), A("ll_remaja", .62, .1, e="tertawa")], edit.WARM, 1.2)]
for i, (pn, c, cast, li, h) in enumerate(L):
    pl = plate(pn); cam = Cam(pl[2], tz=.2); d, inv = warp(pl, cam); d = d.copy()
    for a in sorted(cast, key=lambda q: -q["pos"][1]): actor(d, inv, pl, cam, a, 1.5, 4, li, .5)
    X = cam.out(*world(pl, (*c, .98))); wpx = min(F.W * .98, X[2] * 2.35); hpx = wpx * .75; x0 = int(clamp(X[0] - wpx / 2, 0, F.W - wpx)); y0 = int(X[1] - hpx * .5); im = d[max(0, y0):int(y0 + hpx), x0:int(x0 + wpx)]
    l = im.mean(2, keepdims=True); im = (l + (im - l) * .7) * np.array((1.12, 1.0, .82)); im = im * .9 / max(.35, np.percentile(im, 97)); im = cv2.resize(np.clip(im, 0, 1).astype(np.float32), (900, 675), interpolation=cv2.INTER_CUBIC); cv2.imwrite(f"img/foto{i+1}.jpg", (im[:, :, ::-1] * 255))
cv2.imwrite("build/ph.jpg", np.vstack([np.hstack([cv2.imread(f"img/foto{j}.jpg") for j in r]) for r in ((1, 2, 3), (4, 5, 6))])[::2, ::2])
