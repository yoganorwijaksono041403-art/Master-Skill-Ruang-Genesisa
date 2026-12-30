"""tiap kalimat asli dicari lagi di audio film jadi: selisih waktu terhadap naskah waktu"""
import subprocess, sys, json, numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import correlate, resample_poly
import film_utuh_baris as B
P = Path(__file__).resolve().parent; subprocess.run(["ffmpeg","-v","error","-y","-i",sys.argv[1],"-ac","1","-ar","8000","/tmp/_f.wav"],check=True)
F,_ = sf.read("/tmp/_f.wav"); t0=0
for s in "12345":
    end,L = B.baris(s); d=[]; k=[]
    for i,(a,b,t) in enumerate(L):
        f=P/f"suara/s{s}/{i:02d}.wav"
        if not f.exists(): print("hilang",s,i,t); continue
        y,sr=sf.read(f); y=y.mean(1) if y.ndim>1 else y; y=resample_poly(y,1,sr//8000); i0=int((t0+a-.5)*8000); seg=F[max(i0,0):i0+len(y)+8000]; c=correlate(seg,y,"valid"); j=int(np.argmax(np.abs(c))); d.append((j/8000-.5+(0 if i0>=0 else -i0/8000))*1000); k.append(abs(c[j])/np.sqrt((y**2).sum()*(seg[j:j+len(y)]**2).sum()))
    print("scene",s,"kalimat",len(d),"selisih ms maks",round(max(map(abs,d)),1),"kemiripan min",round(min(k),2)); t0+=int(end*30)/30
