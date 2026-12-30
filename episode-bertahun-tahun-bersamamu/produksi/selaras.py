"""penyelaras paksa: selaras(wav16k, teks) -> [[kata, mulai, selesai]] (CTC Omnilingual)"""
import re,numpy as np,onnxruntime as ort,os
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),"sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12/")
V={}
for l in open(A+"tokens.txt",encoding="utf8"):
    p=l.rstrip("\n").rsplit(" ",1)
    if len(p)==2: V[p[0] if p[0] else " "]=int(p[1])
o=ort.SessionOptions(); o.intra_op_num_threads=2; M=ort.InferenceSession(A+"model.int8.onnx",o)
def logp(x):
    x=(x-x.mean())/(x.std()+1e-6); y=M.run(None,{M.get_inputs()[0].name:x[None].astype(np.float32)})[0][0]; return y-np.logaddexp.reduce(y,axis=1,keepdims=True)
def selaras(x,teks,blok=20.0):
    sr=16000; h=320; r=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); cut=[0]
    while len(x)/sr-cut[-1]>blok*1.3: a=int((cut[-1]+blok*.7)*50); b=int((cut[-1]+blok*1.3)*50); w=np.convolve(r,np.ones(11)/11,"same")[a:b]; cut.append((a+int(w.argmin()))/50)
    cut.append(len(x)/sr); Y=[];T=[]
    for a,b in zip(cut,cut[1:]): y=logp(x[int(a*sr):int(b*sr)]); Y.append(y); T.append(a+(np.arange(len(y))+.5)*(b-a)/len(y))
    y=np.concatenate(Y); T=np.concatenate(T); W=teks.split(); ch=[];ow=[]
    for i,w in enumerate(W):
        for c in re.sub(r"[^a-z]","",w.lower()): ch.append(V[c]); ow.append(i)
        ch.append(V[" "]); ow.append(-1)
    ch=ch[:-1]; ow=ow[:-1]; z=np.zeros(2*len(ch)+1,int); z[1::2]=ch; n,m=len(y),len(z); D=np.full(m,-1e9); D[0]=y[0,0]; D[1]=y[0,z[1]]; B=np.zeros((n,m),np.int8); ok2=np.zeros(m,bool); ok2[3::2]=z[3::2]!=z[1:-2:2]
    for t in range(1,n):
        c1=np.r_[-1e9,D[:-1]]; c2=np.where(ok2,np.r_[-1e9,-1e9,D[:-2]],-1e9); C=np.stack([D,c1,c2]); k=C.argmax(0); B[t]=k; D=C[k,np.arange(m)]+y[t,z]
    s=m-1 if D[-1]>D[-2] else m-2; P=np.zeros(n,int)
    for t in range(n-1,-1,-1): P[t]=s; s-=B[t,s]
    out=[]
    for i,w in enumerate(W):
        f=[t for t in range(n) if P[t]%2 and ow[P[t]//2]==i]; out.append([w,float(T[f[0]])-.02,float(T[f[-1]])+.06])
    for a,b in zip(out,out[1:]): a[2]=min(max(a[2],a[1]+.05),b[1])
    return out,float(max(D[-1],D[-2])/n)
