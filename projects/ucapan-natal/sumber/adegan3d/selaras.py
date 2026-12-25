"""Penyelaras kata offline: DTW MFCC antara TTS espeak (batas kata diketahui) dan rekaman asli, per potongan suara."""
import numpy as np,subprocess,re,json,sys,wave,io
SR=16000;HOP=80;WIN=400
def load(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
def say(t,sp=165):
    b=subprocess.run(['espeak-ng','-v','id','-s',str(sp),'-g','0','--stdout',t],capture_output=True).stdout
    return load_bytes(b)
def load_bytes(b):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-ac','1','-ar',str(SR),'-f','f32le','-'],input=b,capture_output=True).stdout,np.float32)
def trim(x,th=.01):
    i=np.nonzero(np.abs(x)>th)[0];return x[i[0]:i[-1]+1] if len(i) else x
nf=26;mel=lambda f:2595*np.log10(1+f/700);im=lambda m:700*(10**(m/2595)-1)
P=im(np.linspace(mel(90),mel(7200),nf+2));bn=np.floor(513*2*P/SR).astype(int);FB=np.zeros((nf,513))
for i in range(nf):
    a,b,c=bn[i],max(bn[i+1],bn[i]+1),max(bn[i+2],bn[i+1]+1);FB[i,a:b]=(np.arange(a,b)-a)/(b-a);FB[i,b:c]=(c-np.arange(b,c))/(c-b)
D=np.cos(np.pi/nf*(np.arange(nf)+.5)[None]*np.arange(13)[:,None])
def mfcc(x):
    x=np.append(x[:1],x[1:]-.97*x[:-1]);n=max(1,1+(len(x)-WIN)//HOP);x=np.pad(x,(0,WIN));F=np.stack([x[i*HOP:i*HOP+WIN]*np.hanning(WIN) for i in range(n)])
    S=np.abs(np.fft.rfft(F,1024))**2;L=np.log(S@FB.T+1e-7);C=L@D.T;C[:,0]*=.35;C=(C-C.mean(0))/(C.std(0)+1e-3);d=np.gradient(C,axis=0)*1.5;return np.hstack([C,d])
def dtw(A,B):
    C=1-(A/np.linalg.norm(A,axis=1,keepdims=True))@(B/np.linalg.norm(B,axis=1,keepdims=True)).T;n,m=C.shape;T=np.full((n+1,m+1),1e9);T[0,0]=0;K=np.zeros((n+1,m+1),np.int8)
    i_,j_=np.arange(n)[:,None]/n,np.arange(m)[None]/m;C=C+.9*np.maximum(0,np.abs(i_-j_)-.16)*4
    for i in range(1,n+1):
        for j in range(1,m+1):
            o=(T[i-1,j-1],T[i-1,j]+.06,T[i,j-1]+.06);k=int(np.argmin(o));T[i,j]=C[i-1,j-1]+o[k];K[i,j]=k
    i,j=n,m;path=[]
    while i>0 and j>0:
        path.append((i-1,j-1));k=K[i,j]
        if k==0:i-=1;j-=1
        elif k==1:i-=1
        else:j-=1
    return path[::-1]
clean=lambda w:re.sub(r'[^\w\-\']','',w)
def bounds(ws):
    """batas kata pada TTS: panjang ucapan awalan 1..k kata"""
    full=say(' '.join(ws));i=np.nonzero(np.abs(full)>.01)[0];off=i[0];x=full[off:i[-1]+1];B=[0]
    for k in range(1,len(ws)):
        y=say(' '.join(ws[:k]));q=np.nonzero(np.abs(y)>.01)[0];B.append(min(len(x),q[-1]+1-q[0]))
    r=len(x)/max(1,B[-1]+1) if len(ws)>1 else 1
    return x,np.array(B+[len(x)])
def align(x,a,b,ws):
    if len(ws)==1:return [(a,b)]
    y=x[int(a*SR):int(b*SR)];s,B=bounds([clean(w) for w in ws]);sp=len(s)/len(y)
    A_,B_=mfcc(s),mfcc(y);p=dtw(A_,B_);m={}
    for i,j in p:m.setdefault(i,[]).append(j)
    t=[a]
    for q in B[1:-1]:
        i=min(len(A_)-1,int(q/HOP));t.append(a+np.median(m.get(i,[i/len(A_)*len(B_)]))*HOP/SR)
    t.append(b)
    for i in range(1,len(t)):t[i]=max(t[i],t[i-1]+.06)
    return [(t[i],min(b,t[i+1])) for i in range(len(ws))]
if __name__=='__main__':
    R='/home/user/Master-Skill-Ruang-Genesisa/projects/semua-sementara/';x=load(R+'voice-bambang.mp3');raw=[];tag=False
    for w in json.load(open(R+'words_raw.json')):
        if w['text'].startswith('['):tag=True
        if not tag:raw.append(w)
        if w['text'].endswith(']'):tag=False
    log=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",R+"voice-bambang.mp3","-af","silencedetect=noise=-38dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
    ch=[];s=0.
    for e,d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)",log):
        if float(e)-float(d)-s>.05:ch.append((s,float(e)-float(d)))
        s=float(e)
    ch.append((s,100.12));E1=[];E2=[]
    syl=lambda w:max(1,len(re.findall('[aiueo]',w.lower())))
    for a,b in ch:
        ws=[w for w in raw if a<=(w['start']+w['end'])/2<b]
        if len(ws)<2:continue
        r=align(x,a,b,[w['text'] for w in ws]);c=np.cumsum([0]+[syl(w['text']) for w in ws]);u=a+(b-a)*c/c[-1]
        E1+=[r[i][0]-ws[i]['start'] for i in range(1,len(ws))];E2+=[u[i]-ws[i]['start'] for i in range(1,len(ws))]
    for n,e in(('DTW',E1),('suku kata',E2)):e=np.array(e);print(n,len(e),'bias',round(e.mean()*1000),'ms; median |galat|',round(np.median(abs(e))*1000),'p90',round(np.percentile(abs(e),90)*1000),'maks',round(abs(e).max()*1000))
