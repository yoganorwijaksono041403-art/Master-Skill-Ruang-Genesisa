"""Pelukis rambut 2.5D RUANG GENESIS: ratusan helai mengikuti arah sisir + volume + kilap. Satuan: jari-jari kepala = 1, y ke bawah, hadap +1 = kanan."""
import math
import numpy as np,cv2
from functools import lru_cache
EX=1.95;PX=300     # kanvas +-EX, piksel per jari-jari (supersampling saat dipakai)
def bez(P,n=26):
    P=np.array(P,float);t=np.linspace(0,1,n)[:,None]
    if len(P)==3:return (1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2]
    # Catmull-Rom melalui semua titik
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);m=len(P)-1;o=[]
    for u in np.linspace(0,m-1e-6,n):
        i=int(u);f=u-i;a,b,c,d=Q[i:i+4];o.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return np.array(o)
class K:
    def __init__(s,warna,kilap=.55,seed=1):s.S=int(2*EX*PX);s.rgb=np.zeros((s.S,s.S,3),np.float32);s.a=np.zeros((s.S,s.S),np.float32);s.c=np.array(warna,np.float32)/255;s.k=kilap;s.r=np.random.default_rng(seed)
    def p(s,q):return np.round((np.asarray(q)+EX)*PX*16).astype(np.int32)
    def isi(s,poly,gelap=.42):
        m=np.zeros((s.S,s.S),np.uint8);cv2.fillPoly(m,[s.p(poly)],255,cv2.LINE_AA,4);m=cv2.GaussianBlur(m,(0,0),2).astype(np.float32)/255;Y=np.linspace(-EX,EX,s.S)[:,None];g=(gelap+.18*np.clip(-Y-.3,0,1));s.rgb=s.rgb*(1-m[...,None])+(s.c*g[...,None])*m[...,None];s.a=np.maximum(s.a,m)
    def helai(s,G,n,w=.040,acak=.03,cerah=1.0,pita=(.40,.13),ujung=.12,dasar=True,gelap=.40):
        """G: daftar kurva pemandu (dari pangkal ke ujung), helai = interpolasi antar-pemandu"""
        C=[bez(g) for g in G];m=len(C)-1
        if dasar and m>0:
            z=int(len(C[0])*.80);s.isi(np.vstack([C[0][:z]]+[c[z-1:z] for c in C[1:-1]]+[C[-1][:z][::-1]]+[c[:1] for c in C[1:-1]][::-1]),gelap)
        us=s.r.permutation(np.linspace(0,m,n));N=len(C[0]);t=np.linspace(0,1,N)
        for j,u in enumerate(us):
            i=min(int(u),max(m-1,0));f=u-i;c=C[i]*(1-f)+C[min(i+1,m)]*f;ph=s.r.uniform(0,6);amp=acak*s.r.uniform(.3,1);d=np.gradient(c,axis=0);nn=np.stack([-d[:,1],d[:,0]],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-6
            c=c+nn*(amp*np.sin(t*s.r.uniform(2,4.5)+ph)*t)[:,None]+s.r.normal(0,acak*.25,2);cut=int(N*(1-abs(s.r.normal(0,ujung))));c=c[:max(8,cut)];L=len(c);v=s.r.normal(1,.13)*cerah*(.62+.38*(j/n));W=w*s.r.uniform(.65,1.25)
            top=np.clip(.62+.42*(-c[:,1]),.45,1.18);gl=s.k*np.exp(-((np.linspace(0,1,L)-pita[0]-.05*math.sin(u*2.3))/pita[1])**2)
            q=s.p(c)
            for k in range(L-1):
                z=k/(L-1);th=W*(math.sin(math.pi*min(1,z*.80+.22))**.8)*PX*(1 if z<.75 else (1-z)/.25*.9+.1);col=s.c*(v*top[k])+gl[k]*v*np.array([1,.94,.86])*.55
                cv2.line(s.rgb,tuple(map(int,q[k])),tuple(map(int,q[k+1])),tuple(float(x) for x in np.clip(col,0,1)),max(1,int(th)),cv2.LINE_AA,4);cv2.line(s.a,tuple(map(int,q[k])),tuple(map(int,q[k+1])),1.0,max(1,int(th)),cv2.LINE_AA,4)
    def cukur(s,a0,a1,r0=.93,r1=1.035,g=.50):
        """sisi tipis/fade: gradasi dari rambut ke kulit"""
        Y,X=np.mgrid[0:s.S,0:s.S].astype(np.float32)/PX-EX;r=np.hypot(X,Y);an=np.degrees(np.arctan2(Y,X));m=np.clip((r1-r)*60,0,1)*np.clip((r-r0)*22,0,1);lo,hi=min(a0,a1),max(a0,a1);x=(an-lo)%360;w=(hi-lo)%360;e=np.clip(x/14,0,1)*np.clip((w-x)/14,0,1)*(x<=w);m=m*e;n=cv2.GaussianBlur(s.r.random((s.S,s.S)).astype(np.float32),(0,0),1.6);n=(n-n.mean())/n.std();c=s.c*np.clip(g+.10*n,.2,.9)[...,None];m*=.92;s.rgb=s.rgb*(1-m[...,None])+c*m[...,None];s.a=np.maximum(s.a,m)
    def hasil(s):
        a=np.clip(s.a,0,1);b=cv2.GaussianBlur(a,(0,0),7);tepi=np.clip((1-b)*2.2,0,1)*a;Y=np.linspace(-EX,EX,s.S)[:,None];tepi*=np.clip(-Y*.9+.1,0,1);rgb=np.clip(s.rgb+tepi[...,None]*np.array([.42,.33,.20]),0,1);rgb=np.where(s.a[...,None]>.02,rgb,s.c*.4);return np.dstack([rgb,a]).astype(np.float32)
P=lambda a,r=1.0:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def garis(x,k=.74):return -math.sqrt(max(0,1-min(1,abs(x))**2))*k
def two_block(k):
    k.cukur(-206,-150);k.cukur(-30,24);tengkorak(k,(.0,-1.05),.72,-.20,.60)
    k.helai([[(-.02,-1.20),(-.62,-1.23),(-1.08,-.84),(-1.08,-.06)],[(-.02,-1.20),(-.54,-1.17),(-.96,-.76),(-.95,-.08)],[(-.02,-1.19),(-.42,-1.10),(-.78,-.72),(-.78,-.22)],[(-.02,-1.18),(-.30,-1.03),(-.52,-.70),(-.50,-.30)],[(-.02,-1.17),(-.14,-1.0),(-.22,-.70),(-.14,-.42)]],420,.040,.035,.98,(.36,.12),.13)
    k.helai([[(.02,-1.20),(.64,-1.24),(1.10,-.84),(1.08,-.06)],[(.02,-1.20),(.56,-1.18),(.98,-.76),(.96,-.08)],[(.02,-1.19),(.44,-1.11),(.80,-.72),(.80,-.20)],[(.02,-1.18),(.32,-1.04),(.54,-.70),(.54,-.28)],[(.02,-1.17),(.14,-1.0),(.20,-.72),(.10,-.44)]],420,.040,.035,1.04,(.36,.12),.13)
def quiff(k):
    k.cukur(-212,-140);k.cukur(-40,22);tengkorak(k,(-.30,-1.02),.70,-.20,.58)
    k.helai([[P(-150,1.0),P(-138,1.13),P(-112,1.20)],[P(-168,1.0),P(-155,1.08),P(-128,1.16)]],90,.045,.02,.72)
    G=[]
    for i in range(8):
        x=-.80+.222*i;h=(.30,.46,.60,.74,.84,.86,.72,.48)[i];y=garis(x);G.append([(x,y),(x+.17,y-.40*h-.08),(x+.15,y-.76*h-.10),(x-.04,y-.98*h-.09),(x-.24,y-.94*h-.02)])
    k.helai(G,430,.040,.035,.96,(.46,.14),.10)
    for i in range(16):   # rumpun bertekstur
        x=-.62+1.28*(i/15);h=.50+.36*math.sin(math.pi*(i+2)/19);y=garis(x)-.06;j=k.r.uniform(-.05,.05);g=[(x,y),(x+.19+j,y-.40*h-.08),(x+.17+j,y-.80*h-.10),(x+.02+2*j,y-1.06*h-.10)];k.helai([g,[(a+.075,b+.012) for a,b in g[:-1]]+[(g[-1][0]+.015,g[-1][1])]],15,.030,.012,1.16,(.50,.14),.06,False)
def comma(k):
    k.cukur(-206,-150);k.cukur(-30,24);tengkorak(k,(-.16,-1.04),.70,-.20,.58)
    k.helai([[(-.18,-1.19),(-.62,-1.21),(-1.08,-.82),(-1.07,-.10)],[(-.20,-1.14),(-.52,-1.10),(-.86,-.74),(-.84,-.34)],[(-.20,-1.14),(-.34,-1.03),(-.50,-.80),(-.54,-.52)],[(-.18,-1.14),(-.22,-1.02),(-.27,-.86),(-.26,-.70)]],330,.041,.03,.90,(.38,.12),.12)
    k.helai([[(-.18,-1.18),(.48,-1.34),(1.10,-.90),(1.08,-.08)],[(-.18,-1.15),(.48,-1.24),(.96,-.80),(.95,-.12)]],170,.042,.03,.86)
    # koma: poni besar menggulung ke dalam
    k.helai([[(-.18,-1.15),(.42,-1.24),(.88,-.74),(.76,-.28),(.50,-.20)],[(-.18,-1.15),(.34,-1.14),(.70,-.74),(.62,-.40),(.40,-.27)],[(-.18,-1.15),(.24,-1.04),(.50,-.76),(.46,-.52),(.30,-.36)],[(-.18,-1.14),(.10,-.98),(.28,-.78),(.27,-.62),(.17,-.48)]],310,.043,.022,1.08,(.38,.12),.05)
def slick(k):
    k.cukur(-214,-150,.92,1.04,.60);k.cukur(-30,24,.92,1.04,.60);tengkorak(k,(-.45,-.98),.70,-.16,.55,r=1.03);G=[]
    for i in range(8):x=-.88+.245*i;y=garis(x,.70);z=i/7;G.append([(x,y),(x*.96-.05,y-.20-.12*math.sin(math.pi*z)),(x*.80-.26,-(.80+.36*math.sin(math.pi*min(1,z*.86+.12)))),(-1.03+.34*z,-.44-.52*z)])
    k.helai(G,620,.034,.006,.95,(.34,.10),.04,True,.34)
    for i in range(9):   # alur sisir mengilap
        x=-.66+.17*i;y=garis(x,.72);k.helai([[(x,y),(x*.96-.05,y-.24),(x*.80-.24,-.88-.24*math.cos(x*1.3)),(-.88+.2*i/8,-.62-.3*i/8)],[(x+.05,y),(x*.96+.0,y-.24),(x*.80-.19,-.89-.24*math.cos(x*1.3)),(-.84+.2*i/8,-.64-.3*i/8)]],9,.022,.004,1.35,(.26,.09),.10,False)
def undercut(k):
    k.cukur(-216,-128,.88,1.035,.50);k.cukur(-40,28,.88,1.035,.50);tengkorak(k,(-.45,-.92),.74,-.42,.55,260)
    k.helai([[(-.60,-.86),(-.30,-1.32),(.44,-1.40),(1.06,-.96),(1.17,-.42)],[(-.60,-.84),(-.22,-1.18),(.44,-1.24),(.95,-.84),(1.02,-.40)],[(-.58,-.82),(-.16,-1.04),(.40,-1.04),(.78,-.74),(.84,-.44)],[(-.56,-.78),(-.12,-.90),(.28,-.86),(.54,-.66),(.60,-.44)]],560,.040,.026,1.0,(.42,.13),.11)
    k.helai([[(-.58,-.85),(-.18,-1.24),(.42,-1.30),(.98,-.90),(1.24,-.60)],[(-.58,-.84),(-.16,-1.19),(.42,-1.24),(.95,-.86),(1.20,-.55)]],22,.026,.03,1.2,(.42,.12),.1,False)
def messy(k):
    k.cukur(-205,-150);k.cukur(-30,22);tengkorak(k,(.0,-1.05),.70,-.16,.60)
    k.helai([[(.0,-1.12),(-.70,-1.24),(-1.16,-.80),(-1.10,-.12)],[(.0,-1.12),(-.40,-1.0),(-.62,-.72),(-.60,-.46)],[(.02,-1.12),(.0,-.95),(.02,-.72),(-.04,-.50)],[(.0,-1.12),(.44,-1.02),(.62,-.72),(.60,-.44)],[(.0,-1.12),(.70,-1.26),(1.16,-.80),(1.09,-.16)]],300,.046,.05,.84,(.4,.14),.15)
    for i in range(26):   # rumpun acak besar, helai halus
        a=-168+156*((i*7)%26)/25;b=P(a,.93);d=k.r.uniform(-30,30);r=1.13+.10*math.sin(math.radians(-a));m_=P(a+d*.45,r);e=P(a+d,r+k.r.uniform(.02,.17));w_=13;k.helai([[P(a-w_,.95),P(a-w_*.6+d*.45,r-.02),e],[P(a+w_,.95),P(a+w_*.6+d*.45,r-.02),(e[0]+.01,e[1])]],46,.024,.02,.95+.22*(i%3)/2,(.52,.16),.10,True,.40)
    for i in range(11):   # poni jatuh tak beraturan
        x=-.66+1.30*((i*4)%11)/10;t=k.r.uniform(-.20,.20);l=k.r.uniform(.34,.52);y=-1.0*math.sqrt(max(.1,1-x*x*.8));k.helai([[(x-.13,y),(x-.10+t*.4,y+l*.6),(x+t,y+l+.12)],[(x+.13,y),(x+.13+t*.4,y+l*.6),(x+t+.02,y+l+.12)]],44,.024,.018,1.02+.12*(i%2),(.45,.15),.10,True,.42)
def tengkorak(k,crown=(-.10,-1.02),dahi=.66,samping=.12,cerah=.66,n=420,r=1.055,w=.040):
    """lapisan dasar yang memeluk kepala dari ubun-ubun ke garis rambut"""
    E_=[(-1.0*r,samping),(-1.0*r,-.12),(-.93*r,-.34),(-.80,-.50),(-.56,-dahi+.05),(-.25,-dahi),(.12,-dahi-.01),(.45,-dahi+.03),(.72,-.52),(.93*r,-.34),(1.0*r,-.12),(1.0*r,samping)];G=[]
    for x,y in E_:
        a=math.atan2(y,x);cx,cy=crown;mx,my=(x+cx)/2,(y+cy)/2;q=math.hypot(mx,my);t=1.0+.075*(1-abs(x));f=max(q,.86+.18*min(1,abs(x)));G.append([crown,(mx/q*f*t,my/q*f*t),(x,y)])
    ol=[(r*1.0*math.cos(math.radians(d)),r*1.02*math.sin(math.radians(d))) for d in range(-186,7,4)];k.isi(np.array(ol+[(x,y) for x,y in E_[::-1]]),.36);k.helai(G,n,w,.018,cerah,(.42,.16),.10,False)
GAYA=dict(two_block=two_block,quiff=quiff,comma=comma,slick=slick,undercut=undercut,messy=messy)
@lru_cache(maxsize=12)
def rambut(gaya,warna,hadap=1):
    k=K(warna,{'slick':.95,'comma':.62}.get(gaya,.50),sum(map(ord,gaya)));GAYA[gaya](k);o=k.hasil();return o if hadap>=0 else o[:,::-1].copy()
@lru_cache(maxsize=6)
def rambut_px(gaya,warna,hadap,R):
    """premultiplied RGBA float, ukuran untuk jari-jari kepala R piksel"""
    o=rambut(gaya,warna,hadap);p=np.dstack([o[...,:3]*o[...,3:],o[...,3]]);n=max(4,int(round(2*EX*R)));return cv2.resize(p,(n,n),interpolation=cv2.INTER_AREA)
LENTUR=dict(slick=.45,undercut=.8,two_block=.85,quiff=.9,comma=1.0,messy=1.15)
@lru_cache(maxsize=4)
def _bobot(n,R,gaya):
    """seberapa bebas tiap bagian rambut: pangkal di kulit kepala 0, ujung jumput dan poni 1"""
    v,u=np.mgrid[0:n,0:n].astype(np.float32);u=(u-n/2)/R;v=(v-n/2)/R;r=np.hypot(u,v);S=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    luar=S((r-.98)/.34)*S((-v-.05)/.55);poni=S((v+.95)/.55)*S((.90-np.abs(u))/.35)*.55;return np.maximum(luar,poni)*LENTUR.get(gaya,1.0)
def ayun(im,px,R,gaya):
    """goyangan rambut: ujung bergeser px piksel, sedikit melengkung ke bawah; pangkal diam"""
    from PIL import Image
    a=np.asarray(im).astype(np.float32);n=a.shape[0];a[...,:3]*=a[...,3:]/255;w=_bobot(n,int(round(R)),gaya);v,u=np.mgrid[0:n,0:n].astype(np.float32)
    a=cv2.remap(a,u-w*px,v-w*abs(px)*.18,cv2.INTER_LINEAR);a[...,:3]*=255/np.maximum(a[...,3:],1);return Image.fromarray(a.clip(0,255).astype(np.uint8))
if __name__=='__main__':
    W=[('two_block',(56,46,42)),('quiff',(74,54,42)),('comma',(58,48,46)),('slick',(58,60,70)),('undercut',(86,74,64)),('messy',(66,46,40))];o=[]
    for g,c in W:
        im=np.zeros((560,560,3),np.float32)+np.array([.36,.31,.27]);R=140;cv2.circle(im,(280,310),R+4,(.62,.50,.30),-1,cv2.LINE_AA);cv2.circle(im,(280,310),R,(.02,.02,.025),-1,cv2.LINE_AA)
        for s in(-1,1):x=280+16+s*52;cv2.fillPoly(im,[np.int32([(x-s*30,312),(x+s*34,296),(x+s*18,326),(x-s*8,332)])],(.96,.95,.90),cv2.LINE_AA)
        h=rambut_px(g,c,1,R);n=h.shape[0];x0,y0=280-n//2,310-n//2;q=im[max(0,y0):y0+n,max(0,x0):x0+n];h=h[max(0,-y0):,max(0,-x0):][:q.shape[0],:q.shape[1]];q=q[:h.shape[0],:h.shape[1]];q[:]=q*(1-h[...,3:])+h[...,:3];o.append(im)
    cv2.imwrite('/home/user/w/out/rambut.png',np.vstack([np.hstack(o[:3]),np.hstack(o[3:])])[:,:,::-1]*255)
