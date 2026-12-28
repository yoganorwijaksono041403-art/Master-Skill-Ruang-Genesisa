import subprocess,io,numpy as np,librosa,json,re,soundfile as sf
S="/tmp/claude-0/s/386443553874/scratchpad/"
sr=16000;hop=160
y,_=librosa.load("ep1/r.wav",sr=sr); y=y/np.abs(y).max()
words=[w for l in open("ep1/riki.txt") for w in l.split()]
eng={"bitcoin":"bitkoin","cbdc":"si-bi-di-si","gopay":"gopei","2030":"dua ribu tiga puluh"}
clips=[];cache={}
for w in words:
    k=re.sub(r"[^\w-]","",w).lower()
    if k not in cache:
        o=subprocess.run(["espeak-ng","-v","id","-s","165","-p","25","--stdout",eng.get(k,k)],capture_output=True).stdout
        a,r=sf.read(io.BytesIO(o)); a=librosa.resample(a.astype(np.float32),orig_sr=r,target_sr=sr)
        a,_=librosa.effects.trim(a,top_db=35); cache[k]=a/np.abs(a).max()*.8
    clips.append(cache[k])
ref=[];bounds=[];pos=0
sil=np.random.default_rng(0).normal(0,1e-4,int(.3*sr)).astype(np.float32)
for w,c in zip(words,clips):
    bounds.append((pos,pos+len(c)));ref.append(c);pos+=len(c)
    if w[-1] in ",.?…": ref.append(sil);pos+=len(sil)
ref=np.concatenate(ref).astype(np.float32)
def feat(x):
    m=librosa.feature.mfcc(y=x,sr=sr,n_mfcc=14,hop_length=hop,n_fft=512,n_mels=40)
    e=librosa.feature.rms(y=x,hop_length=hop,frame_length=512)[0]
    sp=e>0.03*np.percentile(e,95)
    m=m[1:]; mu=m[:,sp].mean(1,keepdims=True);sd=m[:,sp].std(1,keepdims=True)
    m=(m-mu)/sd; m[:,~sp]=0
    return np.vstack([m,np.where(sp,4.,-4.)[None]*1.2])
A,B=feat(ref),feat(y)
D,wp=librosa.sequence.dtw(A,B,metric="euclidean",step_sizes_sigma=np.array([[1,1],[1,2],[2,1],[1,0],[0,1]]),weights_mul=np.array([1,1.2,1.2,1.3,1.1]))
wp=wp[::-1]
def m(fr):
    j=wp[wp[:,0]==fr,1]; return j if len(j) else np.array([wp[np.searchsorted(wp[:,0],fr),1]])
e=librosa.feature.rms(y=y,hop_length=hop,frame_length=512)[0]; act=e>10**(-38/20)
# silences
sils=[];i=0
while i<len(act):
    if not act[i]:
        j=i
        while j<len(act) and not act[j]: j+=1
        if j-i>=18: sils.append((i,j))
        i=j
    else:i+=1
out=[]
for k,(w,(a,b)) in enumerate(zip(words,bounds)):
    s=int(np.median(m(min(a//hop,A.shape[1]-1)))); t=int(np.median(m(min(b//hop,A.shape[1]-1))))
    out.append([w,s*hop/sr,t*hop/sr])
# snap punctuation to silences: assign each punct word end to nearest silence start
S2=[(a*hop/sr,b*hop/sr) for a,b in sils]
json.dump(dict(words=out,sil=S2),open("ep1/align_raw.json","w"))
print(len(S2));used=0
for k,o in enumerate(out):
    if o[0][-1] in ",.?…":
        n=min(S2,key=lambda s:abs(s[0]-o[2])); print(f"{o[0]:20s} end {o[2]:.2f} next {out[k+1][1] if k+1<len(out) else 0:.2f}  sil {n[0]:.2f}-{n[1]:.2f} d={o[2]-n[0]:+.2f}")
