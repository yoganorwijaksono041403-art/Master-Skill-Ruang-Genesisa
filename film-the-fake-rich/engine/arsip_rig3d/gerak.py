"""Akting: gabungkan pose dasar + kunci gerak + tatapan otomatis + gerak bibir/kedip -> parameter tiap frame. Prinsip: diam adalah ekspresi."""
import math,random,zlib
from mathutils import Vector as V,Matrix,Euler
from waktu import B,T,URUT
import wajah
FPS=30
sm=lambda x:0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
LAWAN={'GENESIS':'DIMAS','DIMAS':'GENESIS','RAKA':'DIMAS','ANDRE':'DIMAS','CLARA':'DIMAS'}
ALAMAT={'2g':'GENESIS','3b':'ANDRE','3c':'RAKA','3g':'DIMAS','3h':'ANDRE','3j':'RAKA','3f':'ANDRE','5b':'CLARA','5d':'CLARA','5f':'CLARA','6a':'CLARA','6c':'CLARA','6e':'CLARA','6g':'CLARA','6i':'CLARA','7c':'RAKA','7e':'ANDRE','7h':'RAKA','7l':'GENESIS','9b':'GENESIS','9d':'GENESIS','9f':'GENESIS','9h':'DIMAS','9i':'GENESIS','9j':'ANDRE','9k':'GENESIS','9l':'ANDRE'}
EK={ # baris: (ekspresi pembicara, {pendengar})
'1d':'gelisah','1e':'gelisah','1f':'tenang','1g':'panik','1h':'datar','1i':'gelisah','1j':'serius','2a':'panik','2b':'bosan','2c':'panik','2d':'tenang','2e':'gelisah','2f':'curiga','2g':'panik','2h':'tajam','2i':'kaget','2j':'datar','2k':'serius',
'3a':'jahil','3b':'bosan','3c':'angkuh','3d':'serius','3e':'kaget','3f':'panik','3g':'curiga','3h':'sedih','3i':'serius','3j':'panik','3k':'tajam','3l':'sedih','4a':'curiga','4b':'bosan','4d':'datar','5a':'angkuh','5b':'tenang','5c':'manis','5d':'serius','5e':'angkuh','5f':'serius','5g':'marah',
'6a':'curiga','6b':'datar','6c':'curiga','6d':'bosan','6e':'kaget','6f':'marah','6g':'gelisah','6h':'marah','6i':'marah','7a':'sedih','7b':'kaget','7c':'sedih','7d':'kaget','7e':'gelisah','7f':'serius','7g':'serius','7h':'panik','7i':'jahil','7j':'gelisah','7k':'tajam','7l':'panik','7m':'jahil',
'8a':'serius','8b':'gelisah','8c':'datar','8d':'serius','8e':'marah','8f':'serius','8g':'marah','8h':'tajam','8i':'marah','8j':'sedih','8k':'lega','9b':'curiga','9d':'kaget','9f':'serius','9g':'gelisah','9h':'tajam','9i':'jahil','9j':'datar','9k':'curiga','9l':'tajam'}
DIAM={'GENESIS':'tenang','DIMAS':'gelisah','RAKA':'serius','ANDRE':'curiga','CLARA':'datar','TEMAN':'senyum','W2':'senyum','W3':'senyum','BARISTA':'tenang','TAMU1':'tenang','TAMU2':'senyum'}
def bicara(t):
    for b in B.values():
        if b['t']-.02<=t<=b['e']:return b
def aktif(t):
    """baris yang sedang/terakhir diucapkan (untuk tatapan)"""
    r=None
    for b in B.values():
        if b['t']-.15<=t:r=b
    return r
def bibir(who,t):
    b=bicara(t)
    if not b or b['who']!=who:return (.86,0,0)
    al=[(c,b['t']+s) for c,s in b['al'] if s is not None and c in wajah.VIS];tt=t+.035
    if not al or tt<al[0][1]-.06:return (.86,0,0)
    i=max([k for k,(c,s) in enumerate(al) if s<=tt] or [0]);c,s=al[i];nx=al[i+1] if i+1<len(al) else (None,b['e']+.05)
    v=wajah.VIS[c];g=nx[1]-s;n=wajah.VIS[nx[0]] if nx[0] else (.86,0,0)
    if g>.32:  # jeda: bibir menutup
        k=sm((tt-s-.14)/.12);k2=sm((tt-(nx[1]-.07))/.07);v=tuple(a*(1-k)+c_*k for a,c_ in zip(v,(.86,0,0)));return tuple(a*(1-k2)+c_*k2 for a,c_ in zip(v,n))
    k=sm((tt-s)/max(g,.03));k=k**1.5;p=tuple(a*(1-k)+c_*k for a,c_ in zip(v,n))
    if c in 'mbp' and tt-s<.05:p=(.86,0,0)
    amp={'GENESIS':.80,'DIMAS':1.0,'ANDRE':1.08,'RAKA':.88,'CLARA':.95}.get(who,.9);return (p[0],p[1]*amp,p[2])
def kedip(who,t):
    rd=random.Random(zlib.crc32(who.encode()));x=rd.uniform(.5,2.5)
    while x<t+.3:
        if x<=t<=x+.20:u=(t-x)/.20;return 1-abs(u*2-1)**1.5
        x+=rd.uniform(2.4,5.2)
    return 0
def headM(p,sit=None):
    """matriks kepala dunia dari parameter pose (identik dengan Tokoh.pose)"""
    hip=V((0,0,p['hip'] or (.53 if p['sit'] else .965)));cr=Euler((math.radians(-p['lean']),math.radians(p['side']),math.radians(p['twist'])),'XYZ').to_matrix().to_4x4();M=Matrix.Translation(hip)@cr;hc=M@V((0,.012,.530+.205*.95))
    he=Euler((math.radians(-p['hp']),math.radians(p['hr']),math.radians(p['hy'])),'YXZ').to_matrix().to_euler().to_matrix().to_4x4();R=Matrix.Translation(V(p['loc']))@Matrix.Rotation(math.radians(p['yaw']),4,'Z');return R@Matrix.Translation(hc)@he
def tatap(p,target):
    """-> hy,hp,gx,gy agar kepala+mata mengarah ke titik dunia"""
    q={**p,'hy':0,'hp':0,'hr':0};M=headM(q);l=(Matrix.Translation(M.translation)@Matrix.Rotation(math.radians(p['yaw']),4,'Z')).inverted()@V(target);y=math.degrees(math.atan2(-l.x,l.y));e=math.degrees(math.atan2(l.z,math.hypot(l.x,l.y)))
    y=max(-100,min(100,y));hy=max(-62,min(62,y*.80));hp=max(-24,min(34,-e*.72));gx=max(-.17,min(.17,-math.radians(y-hy)*.55));gy=max(-.10,min(.09,math.radians(e+hp)*.6));return hy,hp,gx,gy
def lerp(a,b,k):
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return a+(b-a)*k
    if isinstance(a,(tuple,list)):return tuple(x+(y-x)*k for x,y in zip(a,b))
    return b if k>.5 else a
def rest(sit,meja=True,hip=0):
    h=hip or (.53 if sit else .965)
    if sit:return ((-.15,.415,.797),(.15,.415,.797)) if meja else ((-.13,.30,h+.075),(.13,.30,h+.075))
    return ((-.245,.045,h-.115),(.245,.045,h-.115))
NOL=dict(loc=(0,0,0),yaw=0,hip=0,sit=False,meja=1,lean=0,side=0,twist=0,hy=0,hp=0,hr=0,lh=None,rh=None,le=None,re=None,lf=None,rf=None,lg=None,rg=None,lgk=0,rgk=0,shr=0,gx=0,gy=0,look=None,ex=None)
class Aktor:
    """urutan kunci: (waktu, parsial, durasi)"""
    def __init__(s,nama,dasar,kunci,t0,semua):
        s.n=nama;d={**NOL,**dasar};l,r=rest(d['sit'],d['meja'],d['hip']);d['lh']=d['lh'] or l;d['rh']=d['rh'] or r
        for k,sg in(('le',-1),('re',1)):
            if d[k] is None:d[k]=(sg*.55,-.45,-.75) if d['sit'] or d['lh' if k=='le' else 'rh']!=(l if k=='le' else r) else (sg*.12,-1,-.1)
        s.d=d;s.k=sorted([(T(*a) if isinstance(a,tuple) else T(a),p,u) for a,p,u in kunci],key=lambda x:x[0]);s.t0=t0;s.semua=semua;s.auto=dasar.get('auto',True)
    def mentah(s,t):
        p=dict(s.d)
        for a,q,u in s.k:
            if t<a:break
            k=sm((t-a)/max(u,1e-3))
            for n,v in q.items():
                if n in('lg','rg','sit','look','ex','lf','rf') and not(n in('lf','rf') and p[n] is not None and v is not None):p[n]=v
                elif v is None and n in('lh','rh'):p[n]=lerp(p[n],rest(p['sit'],p['meja'],p['hip'])[0 if n=='lh' else 1],k)
                else:p[n]=lerp(p[n],v,k)
        return p
    def kepala_titik(s,t):
        p=s.mentah(t);return headM({**p,'hy':0,'hp':0,'hr':0}).translation
    def sasaran(s,t):
        p=s.mentah(t);lk=p['look']
        if lk is None:
            if not s.auto:return None
            b=aktif(t-(.12+.25*(zlib.crc32(s.n.encode())%100)/100))
            if not b:return None
            w=b['who'];lk=(ALAMAT.get(b['id']) or LAWAN.get(s.n)) if w==s.n else w
            if lk not in s.semua or lk==s.n:lk=LAWAN.get(s.n)
        if isinstance(lk,str):
            if lk not in s.semua:return None
            return tuple(s.semua[lk].kepala_titik(t))
        return tuple(lk)
    def pada(s,t):
        """pose lengkap pada waktu t; tatapan dihaluskan 0,30 dtk"""
        p=s.mentah(t);N=7;ac=[0,0,0,0];w=0;P=p
        for i in range(N):
            u=max(s.t0,t-.34*i/(N-1));g=s.sasaran(u);q=tatap(p,g) if g else (0,0,0,0);k=1-abs(2*i/(N-1)-1)*.8;w+=k;ac=[a+x*k for a,x in zip(ac,q)]
        hy,hp,gx,gy=[a/w for a in ac];p['hy']+=hy;p['hp']+=hp;p['gx']+=gx;p['gy']+=gy
        b=bicara(t)
        if b and b['who']==s.n and s.auto:   # satu penekanan kepala pada kata terpanjang
            kw=max(b['w'],key=lambda x:len(x[0]));u=t-kw[1]+.08
            if 0<u<.75:p['hp']+=3.8*math.sin(math.pi*min(1,u/.75))**2
        return p
    def muka(s,t):
        b=bicara(t);p=s.mentah(t);e=p['ex']
        def pilih(tt):
            q=s.mentah(tt)['ex']
            if q:return q
            b=aktif(tt)
            if b and b['who']==s.n and tt<b['e']+.5:return EK.get(b['id'],DIAM.get(s.n,'tenang'))
            return s.d.get('diam') or DIAM.get(s.n,'tenang')
        a=[wajah.EKS[pilih(max(s.t0,t-.03*i))] for i in range(6)]
        if any(x[0]<0 for x in a):o,sl,_,sm_=a[0]
        else:o,sl,_,sm_=[sum(x[i] for x in a)/6 for i in range(4)]
        q=s.pada(t);return dict(open=o,slant=sl,smile=sm_,mouth=bibir(s.n,t),blink=kedip(s.n,t),gx=q['gx'],gy=q['gy'],fem=s.n in('CLARA','TEMAN','W2','W3','TAMU2'))
def langkah(jarak,v0t,kecep,L_=.52,arah=1):
    """fungsi kaki terkunci: s=jarak ditempuh -> (lf,rf,hip,ayun). tapak tetap di tanah selama menapak."""
    def f(s):
        o=[]
        for off in(0,1):
            u=(s/L_+off)/2;n=math.floor(u);fr=u-n   # satu siklus = 2 langkah; 0-.6 menapak, .6-1 mengayun
            base=(2*n-off+1.0)*L_*1.0
            if fr<.6:y=base-s+0;z=0;pt=0
            else:k=sm((fr-.6)/.4);y=base+2*L_*k-s;z=.085*math.sin(math.pi*k);pt=-22*math.sin(math.pi*k)*(1-k)+14*k*(1-k)
            o.append((y-.30*L_,z,pt))
        return o
    return f
def turunan(p):
    """tangan mengikuti benda yang dipegang (ponsel/gelas/bidak): kontak = posisi benda, jadi tak ada lompatan."""
    p=dict(p)
    def pakai(sd,h,g,k):
        a='rh' if sd=='R' else 'lh';p[a]=lerp(p[a],tuple(h),k);p['rg' if sd=='R' else 'lg']=g;p['rgk' if sd=='R' else 'lgk']=k
    if p.get('pp'):
        sd=p.get('ps','R');s=1 if sd=='R' else -1;c=V(p['pp']);n=V(p['pn']).normalized();u=V(p['pu']);u=(u-n*u.dot(n)).normalized();x=u.cross(n);c2=c-u*.030
        if p.get('pc'):h=c-n*.045+u*.0+x*0;g=dict(o=tuple(c2),ax=tuple(u),r=.036,fl=1,arc=1.9)     # di telinga
        else:h=c-n*.047-u*.038;g=dict(o=tuple(c2-n*.004),ax=tuple(u),r=.036,fl=1,arc=2.15,tu=1.2)
        pakai(sd,h,g,p.get('ph',1))
    if p.get('gp') and p.get('gh',0)>0:
        sd=p.get('gs','R');s=1 if sd=='R' else -1;c=V(p['gp']);r=p.get('gr',.034);ax=V((0,-math.sin(math.radians(p.get('gt',0))),math.cos(math.radians(p.get('gt',0)))));o=c+ax*.055;h=o+V((s*.62,-.78,0)).normalized()*(r+.040);pakai(sd,h,dict(o=tuple(o),ax=tuple(ax),r=r,fl=-s,arc=2.5),p['gh'])
    if p.get('bp') and p.get('bh',0)>0:
        sd=p.get('bs','R');c=V(p['bp'])+V((0,0,.040));pakai(sd,c+V((0,-.045,.052)),dict(o=tuple(c),ax=(0,0,1),r=.009,pinch=True),p['bh'])
    return p
def Rchar(p):return Matrix.Translation(V(p['loc']))@Matrix.Rotation(math.radians(p['yaw']),4,'Z')
def Mponsel(p):
    n=V(p['pn']).normalized();u=V(p['pu']);u=(u-n*u.dot(n)).normalized();x=u.cross(n);return Rchar(p)@Matrix(((x.x,u.x,n.x,p['pp'][0]),(x.y,u.y,n.y,p['pp'][1]),(x.z,u.z,n.z,p['pp'][2]),(0,0,0,1)))
