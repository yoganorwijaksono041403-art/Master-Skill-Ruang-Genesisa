"""QC film: python3 qc.py film.mp4 -> frame, hitam, beku, kilat, loudness, sinkron bibir (energi mulut vs audio tidak diukur di sini)."""
import sys,subprocess,json,numpy as np,re
sys.path.insert(0,'.')
from waktu import TOTAL,T
p=sys.argv[1];w,h=54,96;x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout,np.uint8).reshape(-1,h,w).astype(np.float32);n=len(x);m=x.mean((1,2));d=np.abs(np.diff(x,axis=0)).mean((1,2))
import episode as E
cut={round(s['t0']*30) for s in E.S};hit=[i for i in range(n) if m[i]<1.2 and i<T('9i$')*30-5 and not any(s['t0']*30-2<=i<=s['t1']*30+2 and (s['o'].get('keluar') or s['o'].get('fade')) for s in E.S)]
b=0;beku=[]
for i,q in enumerate(d):
    b=b+1 if q<.02 else 0
    if b==30:beku.append(i)
fl=[i for i in range(2,n-2) if abs(m[i]-m[i-1])>9 and abs(m[i+1]-m[i])>9 and (m[i]-m[i-1])*(m[i+1]-m[i])<0 and not any(abs(i-c)<=2 for c in cut)]
lo=[i+1 for i in range(len(d)) if d[i]>14 and not any(abs(i+1-c)<=1 for c in cut)]
r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','loudnorm=I=-14:TP=-1:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;q=json.loads(r[r.rindex('{'):r.rindex('}')+1])
o=dict(frame=n,harapan=round(TOTAL*30),hitam=hit[:20],n_hitam=len(hit),beku=beku,kilat=fl,lompat=lo,lufs=q['input_i'],tp=q['input_tp']);print(json.dumps(o));json.dump(o,open('/home/user/w/bo/out/qc.json','w'))
