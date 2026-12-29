"""TTS (Supertonic 3) banyak take -> skor kejelasan dgn CTC Omnilingual -> take terbaik + waktu per huruf (forced alignment)."""
import sys,re,json,os,numpy as np,soundfile as sf
from multiprocessing import Pool
from scipy.signal import resample_poly
W=os.environ.get('RGW','/home/user/w');sys.path.insert(0,W+'/tts')
from naskah import L,SUARA
OUT=W+'/voice';os.makedirs(OUT,exist_ok=True)
A=W+'/asr/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12/'
norm=lambda s:re.sub(r' +',' ',re.sub(r'[^a-z ]',' ',s.lower())).strip()
def init():
    global T,S,V,lib
    import lib,onnxruntime as ort
    T=lib.make(1);o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession(A+'model.int8.onnx',o)
    V={}
    for l in open(A+'tokens.txt',encoding='utf8'):
        p=l.rstrip('\n').rsplit(' ',1)
        if len(p)==2:V[p[0] if p[0] else ' ']=int(p[1])
def logits(a,sr):
    x=resample_poly(a,160,441).astype(np.float32) if sr==44100 else a
    x=(x-x.mean())/(x.std()+1e-6)
    y=S.run(None,{S.get_inputs()[0].name:x[None]})[0][0]
    return y-np.logaddexp.reduce(y,axis=1,keepdims=True)
def greedy(y):
    inv={v:k for k,v in V.items()};p=y.argmax(1);o=[];q=-1
    for t in p:
        if t!=q and t!=0:o.append(inv.get(int(t),''))
        q=t
    return norm(''.join(o))
def cer(a,b):
    a,b=a.replace(' ',''),b.replace(' ','');d=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        p=d[:];d[0]=i
        for j,e in enumerate(b,1):d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(c!=e))
    return d[-1]/max(1,len(a))
def align(y,txt):
    ch=[c for c in txt];ids=[V.get(c,V.get(' ',0)) for c in ch];z=[0]
    for i in ids:z+=[i,0]
    n,m=len(y),len(z);D=np.full((n,m),-1e9);B=np.zeros((n,m),int);D[0,0]=y[0,0];D[0,1]=y[0,z[1]]
    for t in range(1,n):
        for s in range(m):
            b,k=D[t-1,s],s
            if s and D[t-1,s-1]>b:b,k=D[t-1,s-1],s-1
            if s>1 and z[s]!=0 and z[s]!=z[s-2] and D[t-1,s-2]>b:b,k=D[t-1,s-2],s-2
            D[t,s]=b+y[t,z[s]];B[t,s]=k
    s=m-1 if D[-1,-1]>D[-1,-2] else m-2;P=[s]
    for t in range(n-1,0,-1):s=B[t,s];P.append(s)
    P=P[::-1];r=[]
    for i in range(len(ch)):
        f=[t for t,q in enumerate(P) if q==2*i+1];r.append((ch[i],f[0]*.02 if f else None))
    return r
def job(k):
    id,who,show,say,spd,gap,fx=k;say=say or show;best=None;log=[]
    for sd in range(int(os.environ.get('TK',4))):
        a,sr=lib.say(T,say,SUARA[who],speed=spd,steps=12,seed=100+sd*17)
        i=np.where(np.abs(a)>.012)[0];a=a[max(0,i[0]-int(.03*sr)):i[-1]+int(.08*sr)]
        pad=len(a)/sr<1.5;y=logits(np.concatenate([np.zeros(int(.6*sr),np.float32),a,np.zeros(int(.6*sr),np.float32)]) if pad else a,sr);h=greedy(y);c=cer(norm(say),h);log.append(round(c,3))
        if best is None or c<best[0]-1e-6:best=(c,a,sr,y[29:-28] if pad else y,h,sd)
        if c<.02 and sd>=1:break
    c,a,sr,y,h,sd=best;a=a/np.abs(a).max()*.8;f=int(.012*sr);a[:f]*=np.linspace(0,1,f);a[-f:]*=np.linspace(1,0,f)
    sf.write(f'{OUT}/{id}.wav',a,sr)
    return id,dict(who=who,dur=len(a)/sr,cer=c,takes=log,asr=h,al=align(y,norm(say)))
if __name__=='__main__':
    ids=sys.argv[1:];J=[k for k in L if not ids or k[0] in ids];p=OUT+'/meta.json';M=json.load(open(p)) if os.path.exists(p) else {}
    with Pool(4,init) as P:
        for i,m in P.imap_unordered(job,J):M[i]=m;print(i,round(m['dur'],2),round(m['cer'],2),m['takes'],m['asr'] if m['cer']>.08 else '',flush=True);json.dump(M,open(p,'w'))
    print('TOTAL ucap',sum(m['dur'] for m in M.values()),'+jeda',sum(k[5] for k in L))
