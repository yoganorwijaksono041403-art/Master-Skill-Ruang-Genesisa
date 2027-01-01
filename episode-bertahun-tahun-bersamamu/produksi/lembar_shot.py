"""satu frame tengah tiap shot, bernomor. lembar_shot.py <scene> <out.png>"""
import sys; sc, out = sys.argv[1:3]; sys.argv = ["x", sc]; import importlib, cv2, numpy as np
S = importlib.import_module("scene1" if sc == "1" else "adegan"); T = [q[0] for q in S.SH] + [S.END]; I = []
for i, (a, b) in enumerate(zip(T, T[1:])):
    if b - a < .05: continue
    m = cv2.resize(cv2.imread(f"hasil/s{sc}/{int((a + b) / 2 * 30):05d}.jpg"), (243, 432), interpolation=cv2.INTER_AREA); cv2.putText(m, f"{i+1} {S.SH[i][1]}", (6, 426), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); I.append(m); print(i + 1, S.SH[i][1], round(a, 1), round(b - a, 1), end=" | ")
while len(I) % 8: I.append(I[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(I[k:k + 8]) for k in range(0, len(I), 8)]))
