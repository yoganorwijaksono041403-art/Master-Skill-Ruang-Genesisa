"""Rambut panjang & hijab 2.5D (helai halus). Dua lapis: belakang (di balik badan) dan depan (membingkai wajah). Kanvas +-3.1 jari-jari kepala."""
import math
import numpy as np,cv2
from functools import lru_cache
import rambut_lukis as RB
EX=3.1;PX=170
def bez(P,n=46):
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);m=len(P)-1;o=[]
    for u in np.linspace(0,m-1e-6,n):
        i=int(u);f=u-i;a,b,c,d=Q[i:i+4];o.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return np.array(o)
class K(RB.K):
    def __init__(s,warna,kilap=.55,seed=1):s.S=int(2*EX*PX);s.rgb=np.zeros((s.S,s.S,3),np.float32);s.a=np.zeros((s.S,s.S),np.float32);s.c=np.array(warna,np.float32)/255;s.k=kilap;s.r=np.random.default_rng(seed)
    def p(s,q):return np.round((np.asarray(q)+EX)*PX*16).astype(np.int32)
    def isi(s,poly,g):
        m=np.zeros((s.S,s.S),np.uint8);cv2.fillPoly(m,[s.p(poly)],255,cv2.LINE_AA,4);m=cv2.GaussianBlur(m,(0,0),1.5).astype(np.float32)/255;s.rgb=s.rgb*(1-m[...,None])+s.c*g*m[...,None];s.a=np.maximum(s.a,m)
    def alir(s,G,n,w=.034,acak=.02,cerah=1.0,pita=((.22,.07,1.0),(.62,.10,.55)),ujung=.05,ombak=(0,2),gelap=.38,dasar=True,runcing=True):
        """ombak=(amplitudo, jumlah gelombang) membesar ke ujung"""
        C=[bez(g) for g in G];m=len(C)-1;N=len(C[0]);t=np.linspace(0,1,N);env=np.clip((t-.30)/.45,0,1)**1.2
        def wv(c,u):
            if not ombak[0]:return c
            d=np.gradient(c,axis=0);nn=np.stack([-d[:,1],d[:,0]],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-6;return c+nn*(ombak[0]*env*np.sin(2*math.pi*ombak[1]*t+.55*u))[:,None]
        if dasar and m>0:
            z=int(N*.95);A,B=wv(C[0],0),wv(C[-1],m);s.isi(np.vstack([A[:z],B[:z][::-1]]),gelap)
        for j,u in enumerate(s.r.permutation(np.linspace(0,m,n))):
            i=min(int(u),max(m-1,0));f=u-i;c=wv(C[i]*(1-f)+C[min(i+1,m)]*f,u);c=c+s.r.normal(0,acak,2)*np.linspace(.3,1.2,N)[:,None];L=max(10,int(N*(1-abs(s.r.normal(0,ujung)))));c=c[:L];v=s.r.normal(1,.12)*cerah*(.60+.40*j/n);W_=w*s.r.uniform(.6,1.25);z=np.linspace(0,1,L);ph=.05*math.sin(u*2.1)
            gl=sum(a*np.exp(-((z-p-ph)/q)**2) for p,q,a in pita)*s.k
            if ombak[0]:gl=gl+s.k*.45*np.clip(np.sin(2*math.pi*ombak[1]*t[:L]+.55*u+1.2),0,1)**3*env[:L]
            q=s.p(c);bd=np.clip(1.06-.13*np.clip(c[:,1],-1,3),.62,1.16)
            for k in range(L-1):
                th=W_*PX*(1 if not runcing or z[k]<.86 else (1-z[k])/.14*.85+.15);col=np.clip(s.c*(v*bd[k])+gl[k]*v*np.array([1,.93,.84])*.42,0,1);cv2.line(s.rgb,tuple(map(int,q[k])),tuple(map(int,q[k+1])),tuple(map(float,col)),max(1,int(round(th))),cv2.LINE_AA,4);cv2.line(s.a,tuple(map(int,q[k])),tuple(map(int,q[k+1])),1.0,max(1,int(round(th))),cv2.LINE_AA,4)
    def hasil(s):
        a=np.clip(s.a,0,1);b=cv2.GaussianBlur(a,(0,0),5);t=np.clip((1-b)*2,0,1)*a;Y=np.linspace(-EX,EX,s.S)[:,None];t*=np.clip(.75-Y*.35,.15,1);return np.dstack([np.clip(s.rgb+t[...,None]*np.array([.36,.27,.17]),0,1),a]).astype(np.float32)
def sisi(s,px,ye,dalam=.90,luar=1.32,naik=1.20,yi=None):
    """pemandu dari belahan ke samping lalu jatuh"""
    yi=yi or ye-.12;return [[(px,-1.10),(s*.42,-1.02),(s*.80,-.62),(s*.965,-.10),(s*dalam,.55),(s*(dalam-.06),(yi+.55)/2),(s*(dalam-.10),yi)],[(px,-1.13),(s*.52,-1.12),(s*1.02,-.66),(s*1.15,.0),(s*(dalam+luar)/2,.62),(s*(dalam+luar)/2,(ye+.6)/2),(s*(dalam+luar)/2-.02*s,ye)],[(px,-1.16),(s*.60,-1.0-naik*.20),(s*1.16,-.72),(s*(luar-.04),.02),(s*luar,.70),(s*(luar+.02),(ye+.7)/2),(s*(luar-.12),ye-.10)]]
def belakang(k,ye,lebar,ombak,n=520,cerah=.62):
    G=[]
    for i in range(7):x=-1+2*i/6;G.append([(x*.35,-1.02),(x*1.02,-.70),(x*(lebar-.02),.15),(x*lebar,.95),(x*(lebar-.02),(ye+.95)/2),(x*(lebar-.16),ye-.10*abs(x))])
    k.alir(G,n,.050,.02,cerah,((.2,.1,.4),(.6,.1,.5)),.05,ombak,.30)
def tutup(k,dahi=.60,r=1.10,g=.40):
    """isi celah kulit kepala di bawah lapisan rambut"""
    o=[(r*math.cos(math.radians(a)),r*1.03*math.sin(math.radians(a))) for a in range(-196,17,4)];i=[(.95*math.cos(math.radians(a)),(dahi*1.12)*math.sin(math.radians(a)) if math.sin(math.radians(a))<0 else .95*math.sin(math.radians(a))) for a in range(16,-197,-4)];k.isi(np.array(o+i),g)
def gelombang(k,lp):
    if lp=='b':return belakang(k,2.40,1.24,(.10,2.1))
    tutup(k,.78)
    k.alir(sisi(-1,.24,2.08,.90,1.25),500,.030,.014,.98,ombak=(.115,2.1),ujung=.09);k.alir(sisi(1,.24,2.22,.90,1.25),460,.030,.014,1.0,ombak=(.115,2.1),ujung=.09)
    k.alir([[(.24,-1.13),(-.10,-1.06),(-.52,-.80),(-.84,-.42),(-.96,.10),(-1.02,.62)],[(.24,-1.12),(-.02,-.98),(-.34,-.74),(-.66,-.46),(-.88,-.05),(-.97,.45)],[(.24,-1.11),(.10,-.94),(-.12,-.74),(-.42,-.54),(-.74,-.24),(-.92,.20)]],300,.032,.012,1.10,ombak=(.02,1.0),pita=((.34,.10,1.0),))
    k.alir([[(.26,-1.12),(.50,-1.0),(.74,-.72),(.91,-.36),(.97,.05)],[(.26,-1.11),(.42,-.94),(.60,-.70),(.78,-.44),(.91,-.08)]],140,.032,.01,1.05,pita=((.36,.12,1.0),))
def lurus(k,lp):
    if lp=='b':return belakang(k,2.30,1.16,(0,1))
    tutup(k,.80)
    for s in(-1,1):
        k.alir(sisi(s,.0,2.12,.88,1.17,1.0),470,.030,.008,1.0,pita=((.20,.06,1.2),(.52,.07,.7)))
        # poni tirai
        k.alir([[(.0,-1.12),(s*.10,-.92),(s*.24,-.62),(s*.52,-.34),(s*.84,-.14),(s*1.0,.22)],[(.0,-1.13),(s*.18,-.98),(s*.40,-.70),(s*.68,-.42),(s*.93,-.12),(s*1.04,.34)],[(.0,-1.14),(s*.30,-1.04),(s*.62,-.76),(s*.88,-.42),(s*1.03,.0),(s*1.08,.42)]],330,.030,.010,1.08,pita=((.36,.10,1.0),))
def bob(k,lp):
    if lp=='b':
        return k.alir([[(x*.35,-1.02),(x*1.0,-.72),(x*1.24,.0),(x*1.22,.62),(x*1.02,1.02)] for x in(-1,-.6,-.2,.2,.6,1)],430,.050,.02,.60,((.2,.1,.4),))
    tutup(k,.80)
    for s,px in((-1,-.28),(1,-.28)):
        k.alir([[(px,-1.10),(s*.44,-1.02),(s*.82,-.60),(s*.97,-.05),(s*.93,.50),(s*.72,.92)],[(px,-1.13),(s*.54,-1.13),(s*1.06,-.66),(s*1.18,.05),(s*1.16,.60),(s*.90,1.06)],[(px,-1.16),(s*.62,-1.22),(s*1.18,-.70),(s*1.31,.05),(s*1.30,.62),(s*1.06,1.02)]],470,.031,.008,1.0,pita=((.26,.07,1.25),(.62,.08,.6)),ujung=.02)
    k.alir([[(-.28,-1.13),(.12,-1.02),(.52,-.74),(.82,-.38),(.96,.05)],[(-.28,-1.12),(.04,-.94),(.36,-.68),(.68,-.40),(.90,-.05)],[(-.28,-1.11),(-.04,-.90),(.18,-.68),(.48,-.48),(.80,-.20)]],320,.030,.010,1.08,pita=((.38,.10,1.1),))
def kuncir(k,lp):
    if lp=='b':
        k.alir([[(.34,-1.30),(.90,-1.62),(1.42,-1.10),(1.52,-.20),(1.42,.70),(1.52,1.45)],[(.34,-1.24),(.98,-1.34),(1.62,-.90),(1.78,-.10),(1.70,.80),(1.66,1.55)],[(.34,-1.16),(.80,-1.10),(1.24,-.78),(1.30,-.05),(1.22,.70),(1.40,1.35)]],480,.040,.018,.92,ombak=(.06,1.4));return k.alir([[(x*.3,-1.0),(x*1.0,-.66),(x*1.07,-.1),(x*1.02,.25)] for x in(-1,0,1)],200,.05,.01,.6)
    G=[]
    for x,y in((-1.04,.14),(-.98,-.30),(-.72,-.58),(-.36,-.72),(.0,-.76),(.36,-.72),(.72,-.58),(.98,-.30),(1.04,.14)):
        a=math.atan2(y,x);G.append([(x,y),((x*.86+.05)*1.05,(y-.40)*1.0 if abs(x)>.5 else y-.24),(x*.45+.18,-1.14+.05*abs(x)),(.34,-1.22)])
    tutup(k,.70,1.06,.62);k.alir(G,560,.030,.006,.98,pita=((.34,.12,1.2),),ujung=.01,runcing=False,dasar=False)
    k.alir([[(-.44,-.92),(-.36,-.70),(-.44,-.52),(-.66,-.34)],[(.30,-.96),(.06,-.72),(-.14,-.56),(-.40,-.44)]],120,.026,.010,1.06,pita=((.4,.14,1.0),));k.alir([[(.30,-.96),(.40,-.72),(.52,-.54),(.72,-.36)],[(.12,-.98),(.18,-.74),(.26,-.60),(.44,-.46)]],90,.026,.010,1.06,pita=((.4,.14,1.0),))
    for s in(-1,1):k.alir([[(s*.70,-.66),(s*.95,-.30),(s*1.04,.25),(s*.99,.80)],[(s*.78,-.62),(s*1.03,-.24),(s*1.10,.30),(s*1.03,.90)]],46,.026,.010,1.06,ombak=(.03,1.2),pita=((.4,.12,.9),))
    k.alir([[(.26,-1.30),(.32,-1.24),(.40,-1.12)],[(.42,-1.36),(.46,-1.24),(.52,-1.14)]],60,.03,.004,1.35)
def hijab(k,lp):
    if lp=='b':return k.alir([[(x*.4,-1.05),(x*1.12,-.6),(x*1.20,.3),(x*1.28,1.15),(x*1.34,1.75)] for x in(-1,-.5,0,.5,1)],420,.075,.01,.72,((.3,.2,.3),),runcing=False)
    k.k*=.55;tutup(k,.80,1.14,.80)
    # kerudung membingkai wajah
    for s in(-1,1):
        k.alir([[(0,-.86),(s*.44,-.78),(s*.80,-.46),(s*.90,.06),(s*.78,.52),(s*.36,.90),(-s*.10,.99)],[(0,-1.02),(s*.55,-.95),(s*.98,-.52),(s*1.07,.10),(s*.96,.66),(s*.50,1.08),(-s*.10,1.20)],[(0,-1.17),(s*.64,-1.10),(s*1.13,-.58),(s*1.22,.14),(s*1.14,.78),(s*.68,1.30),(-s*.10,1.46)]],430,.070,.004,.98,((.22,.14,.8),(.62,.14,.5)),ujung=.004,runcing=False,gelap=.7)
    # lilitan jatuh di dada
    k.alir([[(-1.05,.62),(-.66,1.12),(-.10,1.36),(.52,1.34),(1.12,1.10)],[(-1.18,.86),(-.74,1.44),(-.08,1.70),(.60,1.64),(1.24,1.30)],[(-1.26,1.14),(-.80,1.82),(-.04,2.06),(.66,1.94),(1.30,1.56)]],420,.075,.004,1.02,((.3,.2,.8),(.75,.12,.5)),ujung=.004,runcing=False,gelap=.72)
    k.alir([[(.86,.70),(.70,1.10),(.62,1.62),(.66,2.22)],[(1.16,.80),(1.02,1.26),(.98,1.76),(1.04,2.34)]],150,.07,.004,1.08,((.4,.2,.8),),ujung=.004,runcing=False,gelap=.75)
GAYA=dict(gelombang=gelombang,lurus=lurus,bob=bob,kuncir=kuncir,hijab=hijab)
@lru_cache(maxsize=24)
def _dasar(g,c,lp,h):
    k=K(c,{'lurus':.85,'bob':.80}.get(g,.62),sum(map(ord,g)));GAYA[g](k,lp);o=k.hasil();o=np.dstack([o[...,:3]*o[...,3:],o[...,3]]);return o if h>=0 else o[:,::-1].copy()
@lru_cache(maxsize=40)
def px(g,c,lp,h,R):n=max(4,int(round(2*EX*R)));return cv2.resize(_dasar(g,c,lp,h),(n,n),interpolation=cv2.INTER_AREA)
