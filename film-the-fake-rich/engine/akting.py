"""Akting 2.5D terkunci ke suara: bibir per huruf, tatapan ke pembicara, satu gestur per kalimat penting, selebihnya diam."""
import math,random,zlib
from dataclasses import replace
import character as CH
from animate import pose_at
from waktu import B,T
E,X=CH.E,CH.X
for v in CH.EXPRESSIONS.values():
    if isinstance(v,dict):v['extras']=()
CH.EXPRESSIONS.update({'t_tenang':X(E(1.2,2.2,.15)),'t_tajam':X(E(1.9,2.0,.1)),'t_panik':X(E(-1.8,3.4,-.1),mouth='wavy'),'t_gelisah':X(E(-1.1,2.6),mouth='flat'),'t_sedih':X(E(-2.0,2.0,.3),mouth='frown'),
 't_kaget':X(E(.0,4.0,-.3),mouth='o'),'t_melotot':X(E(kind='round',h=2.7),mouth='o_big'),'t_jahil':X(E(.6,2.3),mouth='smirk_small'),'t_senyum':X(E(.7,1.9,.2),mouth='smile'),'t_curiga':X(E(2.0,1.5,.1),mouth='flat'),'t_marah':X(E(3.0,2.4,.1),mouth='frown'),'t_bosan':X(E(.4,1.1,.3),mouth='flat'),
 't_angkuh':X(E(1.2,1.4,.1),mouth='smirk'),'t_tawa':X(E(kind='arc_up',h=2.3),mouth='smile'),'t_lega':X(E(-.8,1.6,.3),mouth='smirk_small'),'t_serius':X(E(1.7,2.1)),'t_datar':X(E(.7,1.7,.1),mouth='flat'),'t_manis':X(E(.3,2.8),mouth='smile'),'t_simak':X(E(-.5,2.2,.1)),'t_pejam':X(E(kind='line',h=1.0),mouth='flat')})
NAMA={'GENESIS':'genesis','DIMAS':'dimas','RAKA':'raka','ANDRE':'andre','CLARA':'clara','TEMAN':'teman'}
import re
_g=open(__file__.replace('akting.py','arsip_rig3d/gerak.py')).read();EK={}
exec(_g[_g.index("EK={"):_g.index("DIAM={")]);exec(_g[_g.index("ALAMAT={"):_g.index("EK={")])
DIAM={'genesis':'t_tenang','dimas':'t_gelisah','raka':'t_serius','andre':'t_simak','clara':'t_datar','teman':'t_senyum','w2':'t_senyum','tamu':'t_tenang','barista':'t_tenang'}
LAWAN={'genesis':'dimas','dimas':'genesis','raka':'dimas','andre':'dimas','clara':'dimas'}
ALIAS={'pw_clara':'clara','pw_clara_gaun':'clara','pw_nadya':'teman','pw_salma':'teman','pw_keisha':'teman','pw_viola':'w2'}
def dasar(ch):return ALIAS.get(ch) or ch.replace('fr_','').replace('pv_','').replace('rg_','').replace('_d','')
def bicara(t):
    for b in B.values():
        if b['t']-.02<=t<=b['e']:return b
def aktif(t):
    r=None
    for b in B.values():
        if b['t']-.2<=t:r=b
    return r
VIS={'a':(.95,0),'e':(.6,.6),'i':(.42,.95),'o':(.8,-.65),'u':(.55,-1),'m':(0,0),'b':(0,0),'p':(0,0),'f':(.16,.2),'v':(.16,.2),'w':(.35,-.8),'s':(.24,.6),'z':(.24,.6),'c':(.3,.2),'j':(.32,-.1),'y':(.34,.6),'t':(.28,.3),'d':(.3,.2),'n':(.26,.3),'l':(.4,.2),'r':(.38,.1),'k':(.4,.1),'g':(.4,.1),'h':(.5,0),'q':(.3,0),'x':(.24,.3)}
AMP={'genesis':.62,'dimas':.85,'andre':.92,'raka':.70,'clara':.80,'teman':.8}
def sm(x):return 0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
def bibir(who,t):
    b=bicara(t)
    if not b or NAMA.get(b['who'])!=who:return 0,0
    al=[(c,b['t']+s) for c,s in b['al'] if s is not None and c in VIS];tt=t+.04
    if not al or tt<al[0][1]-.06:return 0,0
    i=max([k for k,(c,s) in enumerate(al) if s<=tt] or [0]);c,s=al[i];nx=al[i+1] if i+1<len(al) else (None,b['e']+.05);v=VIS[c];n=VIS[nx[0]] if nx[0] else (0,0);g=nx[1]-s
    if g>.30:k=sm((tt-s-.13)/.12);k2=sm((tt-(nx[1]-.07))/.07);o=v[0]*(1-k)*(1-k2)+n[0]*k2;h=v[1]*(1-k2)+n[1]*k2
    else:
        k=sm((tt-s)/max(g,.03))**1.4;o=v[0]*(1-k)+n[0]*k;h=v[1]*(1-k)+n[1]*k
        if c in 'mbp' and tt-s<.05:o=0
    return o*AMP.get(who,.8),h
def kedip(who,t):
    rd=random.Random(zlib.crc32(who.encode()));x=rd.uniform(.6,2.6)
    while x<t+.3:
        if x<=t<=x+.19:u=(t-x)/.19;return 1-.96*(1-abs(u*2-1)**1.6)
        x+=rd.uniform(2.6,5.4)
    return 1
def eks(who,t,ov,diam=None):
    """-> (nama sekarang, nama sebelumnya, k transisi)"""
    def pilih(tt):
        if ov:
            q=[e for a,e in ov if T(*a)<=tt] if isinstance(ov,list) else [ov]
            if q and q[-1]:return q[-1]
        b=aktif(tt)
        if b and NAMA.get(b['who'])==who and tt<b['e']+.6:return 't_'+EK.get(b['id'],'tenang')
        return diam or DIAM.get(who,'t_tenang')
    now=pilih(t);ch=t
    for i in range(1,11):
        if pilih(t-.03*i)!=now:return now,pilih(t-.03*i),sm(i*.03/.3)
    return now,None,1.0
def interp(keys,t):
    """[(waktu,{f:v},dur)] -> nilai; transisi mulai di waktu, lama dur"""
    o={}
    for a,q,u in keys:
        a=T(*a) if isinstance(a,tuple) else T(a)
        if t<a and o:break
        k=sm((t-a)/u) if u else 1
        if t<a:k=1
        for f,v in q.items():
            p=o.get(f,v);o[f]=tuple(x+(y-x)*k for x,y in zip(p,v)) if isinstance(v,tuple) else p+(v-p)*k if isinstance(v,(int,float)) and isinstance(p,(int,float)) else v
    return o
MEJA=-15.6
DUDUK={'genesis':dict(lean=2,head_tilt=1,hand_L=(12.5,MEJA),hand_R=(17,MEJA)),'dimas':dict(lean=6,head_tilt=3,hand_L=(11,MEJA),hand_R=(16.5,MEJA)),'raka':dict(lean=3,head_tilt=0,hand_L=(12,MEJA),hand_R=(16,MEJA)),'andre':dict(lean=5,head_tilt=2,hand_L=(10.5,MEJA),hand_R=(17,MEJA)),'clara':dict(lean=2,head_tilt=-2,hand_L=(11,MEJA),hand_R=(15.5,MEJA)),'teman':dict(lean=3,head_tilt=1,hand_L=(12,MEJA),hand_R=(16,MEJA)),'tamu':dict(lean=5,head_tilt=5,hand_L=(12,MEJA),hand_R=(16,MEJA))}
# satu gestur terukur: baris -> (kata pemicu, tangan kanan tujuan, tahan)
GES={'2g':('mana',(21,-27),1.5),'2e':('ternyata',(17,-23),1.4),'3a':('musibah',(18,-24),.9),'3c':('solidaritas',(4,-22),1.0),'3e':('ini',(20,-26),1.0),'3h':('pinjaman',(20,-21),.8),'3j':('minta',(18,-22),1.1),'5c':('mobil',(17,-23),2.2),'5f':('sama',(17,-21),1.3),'5d':('rencana',(17,-20),1.0),'7a':('minta',(16,-20),1.2),'7h':('nggak',(20,-28),.7),'7i':('otak',(20,-27),1.0),'7j':('berkorban',(17,-22),.8),'7k':('utang',(18,-20),1.0),'7m':('pengajuan',(20,-25),1.5),'8a':('angkat',(23,-20),.9),'8h':('berbeda',(16,-20),1.6),'9i':('sultan',(18,-26),.8),'9f':('lebih',(17,-20),.9),'5e':('perempuan',(9,-22),.9)}
def pose(ch,d,mode,t,keys,ex,lihat,seed,propR=None,propL=None,both=None,diam=None,bicara_=True,ges=True,awal=0,energi=0):
    """d=+1 hadap kanan, -1 hadap kiri. lihat: -1..1 (kanan layar positif)"""
    w=dasar(ch)
    if mode=='duduk':p=pose_at('duduk',20,3,dict(direction=d,energy=0,seed=seed,secondary=False));q=dict(DUDUK.get(w,DUDUK['tamu']))
    elif mode=='jalan':p=pose_at('walk',max(0,t-awal),9,dict(direction=d,energy=.35,seed=seed));q={}
    elif mode=='depan':p=pose_at('diam',1,3,dict(energy=0,seed=seed));q=dict(hand_L=(-10,1),hand_R=(10,1),lean=0,head_tilt=0)
    else:p=pose_at(mode,max(0,t-awal),9,dict(direction=d,energy=energi,seed=seed));q={}
    if mode!='jalan':
        k=interp(keys,t) if keys else {}
        b=bicara(t)
        if b and NAMA.get(b['who'])==w and bicara_:
            kw=max(b['w'],key=lambda x:len(x[0]));u=(t-kw[1]+.1)/.8
            if 0<u<1:q['head_tilt']=q.get('head_tilt',0)+2.6*math.sin(math.pi*u)**2
        if ges and mode in('duduk','depan'):
            for i,(kt,h,th) in GES.items():
                if NAMA.get(B[i]['who'])!=w or abs(t-B[i]['t'])>12:continue
                a=T(i+':'+kt)-.30;u=sm((t-a)/.34)*(1-sm((t-a-.34-th)/.5))
                if u>0:
                    r=q['hand_R'];h=h if mode=='duduk' else (h[0]*.8,h[1]*.74);q['hand_R']=(r[0]+(h[0]-r[0])*u,r[1]+(h[1]-r[1])*u+3*math.sin(math.pi*u)*0)
        q.update(k)
        if d<0 and mode=='duduk':
            for h in('hand_L','hand_R'):q[h]=(-q[h][0],q[h][1])
            q['lean']=-q.get('lean',0)
            q['head_tilt']=-q.get('head_tilt',0)
        if mode=='duduk':q['bend_L']=q['bend_R']=-d
    e,ef,ek=eks(w,t,ex,diam);mo,ms=bibir(w,t) if bicara_ else (0,0)
    q['look']=lihat;q.setdefault('look_y',0)
    return replace(p,seat=None,fx=(),strings=False,expression=e,expr_from=ef if ek<1 else None,expr_k=ek,mouth_open=mo,mouth_shape=ms,eye_open=kedip(w,t),prop_R=propR,prop_L=propL,prop_both=both,**{k:v for k,v in q.items() if not k.startswith('_')})
