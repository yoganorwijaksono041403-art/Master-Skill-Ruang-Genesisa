"""python lihat.py out.jpg lebar_kolom t1,t2,.. [x0,y0,x1,y1] : frame penuh berjajar"""
import sys, ep1 as E, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor as PX
def f(t): im = np.asarray(E.frame(int(round(t * 30))))[:, :, ::-1]; return im
if __name__ == "__main__":
    o, w, T = sys.argv[1], int(sys.argv[2]), [float(x) for x in sys.argv[3].split(",")]; c = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else (0, 0, 1, 1)
    with PX(3, initializer=E._i, initargs=(False,)) as p: a = list(p.map(f, T))
    a = [x[int(c[1] * 1920):int(c[3] * 1920), int(c[0] * 1080):int(c[2] * 1080)] for x in a]; a = [cv2.resize(x, (w, int(w * x.shape[0] / x.shape[1])), interpolation=cv2.INTER_AREA) for x in a]; n = min(len(a), max(1, 2400 // w)); a += [a[0] * 0] * (-len(a) % n); cv2.imwrite("build/" + o, np.vstack([np.hstack(a[i:i + n]) for i in range(0, len(a), n)]), [1, 92])
