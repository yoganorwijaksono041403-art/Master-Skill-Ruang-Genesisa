"""TTS gratis banyak take -> pilih paling jelas lewat ASR -> waktu per huruf. Genesis = rekaman ElevenLabs 'Bambang' (dipotong per baris)."""
import sys,os,json,re,importlib.util,numpy as np,soundfile as sf
from multiprocessing import Pool
from scipy.signal import resample_poly
W='/home/user/w';OUT=W+'/bo/voice';os.makedirs(OUT,exist_ok=True)
from naskah import L,SUARA
sp=importlib.util.spec_from_file_location('sf0',os.path.dirname(os.path.abspath(__file__))+'/../../film-the-fake-rich/engine/suara.py')
import types
src=open(sp.origin).read().replace('from naskah import L,SUARA','L=[];SUARA={}').split("if __name__")[0].replace("W+'/voice'","W+'/bo/voice'");ns={'__name__':'sf0','__file__':sp.origin};exec(src,ns)
def ini():ns['init']()
def nada(a,p):
    if abs(p-1)<.004:return a
    from math import gcd
    n=int(round(p*100));g=gcd(n,100);return resample_poly(a,100//g,n//g).astype(np.float32)
GEN={'7d':(.10,2.36),'7k':(3.52,6.14),'7r':(7.25,9.90),'7t':(10.56,11.42),'7v':(12.24,13.10),'9c':(13.82,14.72),'9e':(15.34,16.48)}
def ukur(a,sr,say):
    pad=len(a)/sr<1.5;y=ns['logits'](np.concatenate([np.zeros(int(.6*sr),np.float32),a,np.zeros(int(.6*sr),np.float32)]) if pad else a,sr);h=ns['greedy'](y);return y[29:-28] if pad else y,h,ns['cer'](ns['norm'](say),h)
def job(k):
    id,who,show,say,spd,gap,fx=k;say=say or show;sr=44100;best=None;log=[]
    if who=='GENESIS':
        g,_=sf.read(W+'/bo/gen.wav',dtype='float32');a,b=GEN[id];x=g[int(a*sr):int(b*sr)];i=np.where(np.abs(x)>.012)[0];x=x[max(0,i[0]-int(.03*sr)):i[-1]+int(.08*sr)];y,h,c=ukur(x,sr,say);best=(c,x,y,h);log=[round(c,3)]
    else:
        sid,p=SUARA[who];T=ns['T'];import sherpa_onnx
        for sd in range(int(os.environ.get('TK',4))):
            g=sherpa_onnx.GenerationConfig();g.sid=sid;g.speed=spd/p;g.num_steps=12;g.extra={'lang':'en' if fx=='en' else 'id','seed':str(100+sd*17)}
            r=T.generate(say,g);a=nada(np.array(r.samples,np.float32),p);i=np.where(np.abs(a)>.012)[0];a=a[max(0,i[0]-int(.03*sr)):i[-1]+int(.08*sr)];y,h,c=ukur(a,sr,say);log.append(round(c,3))
            if best is None or c<best[0]-1e-6:best=(c,a,y,h)
            if c<.02 and sd>=1:break
    c,a,y,h=best;a=a/np.abs(a).max()*.8;f=int(.012*sr);a[:f]*=np.linspace(0,1,f);a[-f:]*=np.linspace(1,0,f);sf.write(f'{OUT}/{id}.wav',a,sr)
    return id,dict(who=who,dur=len(a)/sr,cer=c,takes=log,asr=h,al=ns['align'](y,ns['norm'](say)))
if __name__=='__main__':
    ids=sys.argv[1:];J=[k for k in L if not ids or k[0] in ids];p=OUT+'/meta.json';M=json.load(open(p)) if os.path.exists(p) else {}
    with Pool(4,ini) as P_:
        for i,m in P_.imap_unordered(job,J):
            M[i]=m;json.dump(M,open(p,'w'))
            if m['cer']>.06:print(i,round(m['dur'],2),round(m['cer'],2),m['takes'],m['asr'],flush=True)
    print('TOTAL ucap',sum(m['dur'] for m in M.values()),'+jeda',sum(k[5] for k in L))
