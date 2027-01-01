"""hapus garis sambungan daerah render: di luar kotak, piksel dikembalikan ke plate; tepi dalam dibaurkan halus"""
import json, math, cv2, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parent; M3P = (-5.75, -4.25, math.radians(80)); maju = np.array([math.sin(M3P[2]), -math.cos(M3P[2]), 0]); c_, s_ = math.cos(M3P[2]), math.sin(M3P[2]); R = np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1]])
for j, v in (("datang", "s1_datang"), ("turun", "s1_turun")):
    c = json.load(open(P / f"plates/{v}/cam.json")); inv = np.linalg.inv(np.array(c["M"])); w, h = c["w"], c["h"]; pl = cv2.imread(str(P / f"plates/{v}/plate.png"))[:, :, :3].astype(np.float32); o = P / "urut" / (j + "_bersih"); o.mkdir(exist_ok=True)
    for f in sorted((P / "urut" / j).glob("[0-9][0-9][0-9].png")):
        i = int(f.stem); D = 11.5; u = min(1, i / 66); sj = D * (1 - (1 - u) ** 2.1); p = np.array([M3P[0], M3P[1], 0.]) if j == "turun" else np.array([M3P[0], M3P[1], -.07]) - maju * (D - sj); lb = (1.05, 2.6) if j == "datang" else (2.3, 2.5); X, Y = [], []; bl = False
        for a in (-1, 1):
            for b in (-1, 1):
                for z in (-1.3, 1.75):
                    q = p + R @ np.array([a * lb[0], b * lb[1] + (-3.2 if j == "datang" and b < 0 else 0), 0]) + np.array([0, 0, z]); k = inv @ np.append(q, 1); d = -k[2]; X.append((c["cx"] + c["f"] * k[0] / d) / w); Y.append((c["cy"] - c["f"] * k[1] / d) / h)
        x0, x1, y0, y1 = max(0, min(X) - .02), min(1, max(X) + .02), max(0, min(Y) - .02), min(1, max(Y) + .03); im = cv2.imread(str(f)).astype(np.float32); m = np.zeros((h, w), np.float32); e = 16; m[int(y0 * h) + (e if y0 > 0 else 0):int(y1 * h) - (e if y1 < 1 else 0), int(x0 * w) + (e if x0 > 0 else 0):int(x1 * w) - (e if x1 < 1 else 0)] = 1; m = cv2.GaussianBlur(m, (0, 0), 4.5)[..., None]; cv2.imwrite(str(o / f.name), (im * m + pl * (1 - m)).astype(np.uint8))
    print(j, len(list(o.glob("*.png"))))
