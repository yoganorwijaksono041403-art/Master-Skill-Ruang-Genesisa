"""cari kedipan/lompatan: beda antarframe yang melonjak di luar potongan shot. cek_gerak.py <scene>"""
import sys,cv2,numpy as np; sc=sys.argv[1]; sys.argv=["x",sc]
import importlib; S=importlib.import_module("scene1" if sc=="1" else "adegan"); from concurrent.futures import ThreadPoolExecutor
n=int(S.END*30); G=list(ThreadPoolExecutor(4).map(lambda k:cv2.resize(cv2.imread(f"hasil/s{sc}/{k:05d}.jpg",cv2.IMREAD_REDUCED_COLOR_4),(135,240),interpolation=cv2.INTER_AREA).astype(np.float32),range(n)))
d=np.array([np.abs(a-b).mean() for a,b in zip(G,G[1:])]); cut={round(q[0]*30)+e for q in S.SH for e in(-2,-1,0,1)}
bad=[]
for k in range(3,n-4):
    if k in cut or k+1 in cut: continue
    m=np.median(d[max(0,k-6):k+7]); 
    if d[k]>max(1.2,3.5*m): bad.append((k+1,round(k/30,2),round(float(d[k]),2),round(float(m),2)))
print("scene",sc,"frame",n,"lonjakan di luar potongan:",len(bad),bad[:20])
