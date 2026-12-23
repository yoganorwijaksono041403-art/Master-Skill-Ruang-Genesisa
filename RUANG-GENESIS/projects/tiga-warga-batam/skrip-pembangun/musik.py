"""Musik latar investigatif + versi B: python3 musik.py <video_A.mp4> <voice.wav> <out.mp4>"""
import sys,subprocess,json,numpy as np;sys.path.insert(0,'.claude/skills/ruang-genesis/scripts')
import audio_sync as A
va,vo,out=sys.argv[1:4]; SR=48000
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32)
a=rd(va);n=len(a);T=n/SR;t=np.arange(n)/SR
r=np.random.default_rng(5)
kf=lambda P:np.interp(t,[p[0] for p in P],[p[1] for p in P])
# drone + akor minor bergerak lambat (D minor), denyut jam, bas berdenyut
def pad(fr,seed):
    o=np.zeros(n)
    for f in fr:
        for d in(-.35,0,.4): o+=np.sin(2*np.pi*(f+d)*t+seed*f)+.35*np.sin(4*np.pi*(f+d)*t+f)
    return o/len(fr)/3
ch=[(73.42,110,146.83,174.61),(58.27,116.54,146.83,174.61),(65.41,98,130.81,155.56),(55,110,138.59,164.81)]
bar=6.0;P=np.zeros(n)
for i,c in enumerate(ch):
    ph=(t/bar)%4;w=np.clip(1-np.abs(((ph-i-.5+2)%4)-2)*1.0,0,1);P+=pad(c,i)*np.sin(w*np.pi/2)
drone=np.sin(2*np.pi*36.71*t)*(.8+.2*np.sin(2*np.pi*.11*t))
def hit(times,mk):
    o=np.zeros(n)
    for x,g in times:
        i=int(x*SR)
        if i<n: h=mk();m=min(len(h),n-i);o[i:i+m]+=h[:m]*g
    return o
q=np.arange(int(.5*SR))/SR
puls=lambda:np.sin(2*np.pi*(52-20*q)*q)*np.exp(-q*11)
tick=lambda:r.normal(0,1,int(.03*SR))*np.exp(-np.arange(int(.03*SR))/SR*260)
qp=np.arange(int(2.6*SR))/SR
def pn(f): return (np.sin(2*np.pi*f*qp)+.4*np.sin(4*np.pi*f*qp)+.15*np.sin(6*np.pi*f*qp))*np.exp(-qp*1.7)*np.minimum(1,qp/.004)
bt=[(x,1 if k%2==0 else .55) for k,x in enumerate(np.arange(14.5,96,.75))]
PU=hit(bt,puls);TK=hit([(x,.8) for x in np.arange(30,68,.75)],tick)
PI=np.zeros(n)
for k,x in enumerate(np.arange(0,T-3,3.0)):
    i=int(x*SR);f=[293.66,349.23,261.63,277.18][int(x/bar)%4]*(1 if k%2==0 else 1.5 if k%4==1 else 1.2);h=pn(f);m=min(len(h),n-i);PI[i:i+m]+=h[:m]
# alur: hening sesudah "diakhiri" (12.7-14.3), naik di 30, puncak 74-79 & 92-95, luruh ke harapan di 100
E1=kf([(0,.7),(9,.55),(12.5,.35),(12.9,.02),(14.2,.05),(17,.45),(30,.6),(42,.75),(50,.55),(58,.85),(72,.8),(79,1),(83,.5),(88,.55),(95,1),(98,.6),(101,.55),(T-3,.6),(T,0)])
E2=kf([(0,0),(14.5,.0),(20,.45),(30,.7),(56,.9),(66,.8),(79,1),(80,.0),(89,.4),(95,1),(95.6,0),(T,0)])
E3=kf([(0,.5),(12.5,.4),(13,0),(15,.6),(30,.5),(47,.8),(56,.4),(83,.9),(89,.6),(98,.8),(T-2,1),(T,.2)])
x=.55*P*E1+.38*drone*E1+.62*PU*E2+.045*TK*E2+.22*PI*E3
X=np.fft.rfft(x);F=np.fft.rfftfreq(n,1/SR);X*=1/(1+(F/2600)**4);X[(F>900)&(F<3200)]*=.7;x=np.fft.irfft(X,n)
x/=np.sqrt(np.mean(x**2))
v=np.abs(rd(vo));v=np.concatenate([np.zeros(int(.0*SR)),v])[:n];v=np.pad(v,(0,n-len(v)))
L=int(.05*SR);e=np.convolve(v,np.ones(L)/L,'same');k=int(.25*SR);e=np.convolve(e,np.ones(k)/k,'same');e=np.clip(e/(np.percentile(e,80)+1e-9),0,1)
va_r=np.sqrt(np.mean(a[np.abs(a)>.01]**2)); x=x*va_r*10**(-15/20)*(1-.42*e)
y=a+x;y=np.tanh(y*1.0/.93)*.93 if np.max(np.abs(y))>.93 else y
p=subprocess.run(['ffmpeg','-y','-loglevel','error','-i',va,'-f','f32le','-ar',str(SR),'-ac','1','-i','-','-map','0:v','-map','1:a','-c:v','copy','-af','aresample=192000,alimiter=limit=0.84:level=false,aresample=48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],input=y.astype(np.float32).tobytes())
print('ok',p.returncode,round(T,2))
