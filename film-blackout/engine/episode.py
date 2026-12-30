"""BLACKOUT PART 1 - daftar shot + komposit + encode. Memakai kompositor The Fake Rich (tokoh 2.5D, paralaks kedalaman, oklusi, relight).
python episode.py --kontak 12 [--prev] | --at t,.. | --shot i,.. | --bagian 1/4 | --daftar"""
import os,sys,json,math,argparse,subprocess,gc,re
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
_h=os.path.dirname(os.path.abspath(__file__));OLD=_h+'/../../film-the-fake-rich/engine'
sys.path.insert(0,OLD);sys.path.insert(0,_h)
import numpy as np,cv2
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw
import film as F
from film import *
F.PLATES=Path(os.environ.get('BOPL','/home/user/w/bo/plates'))
import akting as AK,layar_bo as LY
from akting import sm,interp
from character import draw_character,foot_y
from animate import _shift_walk
from waktu import B,T,TOTAL
from view_bo import VIEW
import importlib.util
_s=importlib.util.spec_from_file_location('pv_old',OLD+'/plat_view.py');_m=importlib.util.module_from_spec(_s);_s.loader.exec_module(_m)
VW=dict(_m.VIEW);VW.update({k:(v['set'],{},v['cam'],v['to'],v['l'],v['f'] or 99,v['fk']) for k,v in VIEW.items()})
W_='/home/user/w';SQ='/home/user/w/bo/seq'
# ------------------------------------------------ peran
AK.NAMA.clear();AK.NAMA.update(GENESIS='genesis',RAKA='raka',RISKY='risky',DIMAS='dimas',PEMBAWA='bo_pembawa',TRADER1='bo_tr1',TRADER2='bo_tr2',DIRKEU='bo_dk',DIROPS='bo_do',DIRUT='bo_du',NASABAH1='bo_n1',NASABAH2='bo_n2',NASABAH3='bo_n3',PETUGAS='bo_petugas',OPERATOR='bo_op',SUPERVISOR='bo_sv',MANPABRIK='bo_mp',KEPALAOPS='bo_ko',DIRTERBANG='bo_dp',HRD='bo_hr',PEKERJA='bo_pk',MANAJER='bo_mj',PEJABAT='bo_pejabat')
AK.EK.clear();AK.EK.update({'1i':'panik','1j':'melotot','1k':'panik','1n':'serius','2g':'gelisah','2h':'serius','2i':'tajam','2j':'gelisah','2k':'sedih','3h':'serius','3j':'marah','3k':'panik','3l':'gelisah','3m':'marah','4g':'panik','4h':'serius','4i':'panik','4j':'tajam','4k':'sedih','5k':'serius','5m':'marah','5o':'serius','5q':'sedih','6h':'sedih','6i':'sedih','6j':'sedih','7c':'serius','7d':'tenang','7e':'gelisah','7f':'gelisah','7g':'kaget','7h':'sedih','7i':'sedih','7j':'serius','7k':'tenang','7l':'gelisah','7m':'serius','7n':'kaget','7o':'gelisah','7p':'sedih','7q':'serius','7r':'serius','7s':'gelisah','7t':'tenang','7u':'sedih','7v':'tenang','8k':'serius','9a':'serius','9c':'tenang','9e':'sedih'})
AK.ALAMAT.clear();AK.ALAMAT.update({'7c':'GENESIS','7d':'RAKA','7e':'RAKA','7f':'RISKY','7g':'DIMAS','7h':'RAKA','7i':'GENESIS','7j':'DIMAS','7k':'RAKA','7l':'GENESIS','7q':'GENESIS','7r':'RAKA','7s':'GENESIS','7t':'RISKY','7u':'GENESIS','7v':'RAKA','2g':'bo_du','2h':'bo_du','2i':'bo_dk','2j':'bo_du','2k':'bo_dk','4g':'bo_sv','4i':'bo_sv','4k':'bo_sv','4h':'bo_op','4j':'bo_op','6h':'bo_mj','6j':'bo_mj','6i':'bo_pk'})
AK.DIAM.clear();AK.DIAM.update(genesis='t_tenang',raka='t_serius',risky='t_gelisah',dimas='t_gelisah');AK.LAWAN.clear();AK.LAWAN.update(genesis='raka',raka='genesis',risky='genesis',dimas='genesis',bo_dk='bo_du',bo_do='bo_du',bo_du='bo_dk')
AK.GES.clear();AK.GES.update({'1i':('sell',(20,-28),1.0),'1j':('liquidity',(18,-24),.9),'2g':('meledak',(18,-22),.7),'2i':('hentikan',(19,-22),1.0),'3j':('tabungan',(17,-24),1.0),'3k':('uangnya',(18,-24),1.1),'3l':('tenang',(22,-27),1.7),'3m':('kalian',(23,-26),1.2),'4j':('sekarang',(20,-23),.5),'5k':('kita',(17,-20),1.0),'5m':('kontainer',(20,-24),1.2),'6i':('keputusan',(15,-19),1.2),'7f':('kantor',(17,-21),1.1),'7j':('antreannya',(20,-24),1.0),'7l':('bayangin',(17,-21),1.2),'8k':('pemerintah',(16,-22),1.4)})
AK.AMP.update(risky=.75)
_pose=AK.pose
def _pose_siku(ch,d,mode,*a,**k):
    from dataclasses import replace
    p=_pose(ch,d,mode,*a,**k);return replace(p,bend_R=-1,bend_L=1) if mode=='depan' and ch not in('bo_pembawa','bo_pejabat','bo_hr') else p   # siku ke bawah saat tangan terangkat
AK.pose=_pose_siku
AK.DUDUK.update(risky=dict(lean=4,head_tilt=1,hand_L=(11,-15.6),hand_R=(16.5,-15.6)))
_ds=AK.dasar;AK.dasar=lambda ch:ch if ch.startswith('bo_') else _ds(ch)
G,D,R,K='fr_genesis','rg_dimas','rg_raka','rg_risky'
KU={G:((-.93,-.02),1),D:((.93,-.02),-1),R:((-.42,.93),1),K:((.46,.93),-1)}
# ------------------------------------------------ cahaya per suasana
WARM=dict(key=(1.10,.86,.64),amb=(.40,.36,.35),rim=(1.0,.70,.40),dir=(.15,.82,.5))
SIANG=dict(key=(1.05,1.03,1.02),amb=(.62,.62,.64),rim=(.8,.82,.86),dir=(-.3,.75,.55))
TERANG=dict(key=(1.12,1.10,1.06),amb=(.70,.69,.68),rim=(.95,.95,.95),dir=(.3,.7,.6))
BURSA=dict(key=(.82,.78,.92),amb=(.34,.30,.38),rim=(1.0,.30,.26),dir=(.1,.75,.6))
STUDIO=dict(key=(1.18,1.16,1.16),amb=(.66,.68,.74),rim=(.7,.85,1.1),dir=(-.35,.65,.65))
PABRIK=dict(key=(1.02,.96,.88),amb=(.52,.50,.48),rim=(1.0,.92,.78),dir=(.2,.8,.5))
MALAM=dict(key=(.92,.80,.72),amb=(.34,.35,.42),rim=(1.0,.74,.46),dir=(-.35,.75,.5))
KAMAR=dict(key=(.92,.70,.50),amb=(.26,.26,.34),rim=(1.0,.68,.38),dir=(.6,.45,.55))
GELAP=dict(key=(.20,.27,.44),amb=(.085,.11,.18),rim=(.36,.50,.85),dir=(-.1,.75,.45))
LAYARL=dict(key=(.52,.68,.95),amb=(.13,.16,.26),rim=(.45,.62,1.0),dir=(.35,-.25,.8))
SERVER=dict(key=(.62,.76,1.0),amb=(.24,.29,.40),rim=(1.0,.30,.28),dir=(0,.85,.45))
S=[]
def shot(a,view,cast=None,**o):S.append(dict(t0=T(*a) if isinstance(a,tuple) else T(a),view=view,cast=cast,o=o))
def st(ch,x,y=0,d=1,**k):return dict(dict(ch=ch,pos=(x,y),d=d,mode='depan',seed=AK.zlib.crc32(ch.encode())%50,ges=ch in PEM),**k)
def du(ch,x,y,d=1,**k):return dict(dict(ch=ch,pos=(x,y),d=d,mode='duduk',seed=AK.zlib.crc32(ch.encode())%50,ges=ch in PEM),**k)
def jl(ch,a,x0,y0,x1,y1=None,dur=None,**k):
    """berjalan ke arah wajah, laju ~0,95 m/dtk"""
    y1=y0 if y1 is None else y1;s=math.hypot(x1-x0,y1-y0);a=T(*a) if isinstance(a,tuple) else T(a);return dict(dict(ch=ch,pos=(x0,y0),d=1 if x1>x0 else -1,mode='jalan',seed=AK.zlib.crc32(ch.encode())%50,awal=a,jalur=[(((a),0),x0,y0),(((a+(dur or s/.95)),0),x1,y1)],lihat=(.45 if x1>x0 else -.45),ges=False),**k)
PEM=set('bo_tr1 bo_tr2 bo_dk bo_do bo_du bo_n1 bo_n2 bo_n3 bo_petugas bo_op bo_sv bo_mp bo_ko bo_dp bo_hr bo_pk bo_mj bo_pejabat'.split())|{G,D,R,K}
def meja(*w,**ov):return [dict(dict(ch=c,pos=KU[c][0],d=KU[c][1],mode='duduk',seed=AK.zlib.crc32(c.encode())%50),**ov.get(AK.dasar(c),{})) for c in w]
EMP=(G,D,R,K)
TAMU=[dict(ch='fr_tamu',pos=(-2.72,1.75),d=1,mode='duduk',seed=11,ges=False),dict(ch='pw_salma',pos=(-1.28,1.75),d=-1,mode='duduk',seed=12,ges=False,diam='t_gelisah'),dict(ch='fr_barista',pos=(-3.18,.55),d=1,mode='depan',seed=13,ges=False,diam='t_tenang')]
HP=lambda **k:dict(propR='phone',keys=[(0,dict(hand_R=(12,-24),head_tilt=5,look_y=.45),0)],**k)
HPT=dict(propR='phone',keys=[(0,dict(hand_R=(15.5,-34),head_tilt=5),0)])      # menelepon
REK=dict(propR='phone',keys=[(0,dict(hand_R=(18,-27)),0)])      # merekam
from daftar_shot import susun
susun(globals())
S.sort(key=lambda s:s['t0'])
for s in S:s['t0']=round(s['t0']*30)/30
for s in S:
    v_=s['view'];k_=s['cast'] or []
    for c in k_:
        w_=AK.dasar(c['ch'])
        if v_=='k_ra':c['pos']=(-.31,.93) if w_=='raka' else (.36,.93)
        if v_=='k_andre':c['pos']=(.37,.93)
        if v_ in('k_wide','k_duo') and .9<abs(c['pos'][0])<1 and c['pos'][1]<.5:c['pos']=((1 if c['pos'][0]>0 else -1)*{'k_wide':.80,'k_duo':.72}[v_],c['pos'][1])
        if v_=='k_wide2' and w_ in('dimas','raka','risky'):c['pos']={'dimas':(1.0,-.10),'raka':(-.60,.95),'risky':(.10,.95)}[w_]
        if v_=='k_genc' and w_=='genesis':c['pos']=(-.78,-.02)
        if v_=='k_dimc' and w_=='dimas':c['pos']=(.80,-.02)
        if '_x' in v_ and 'ev' not in s['o']:s['o']['ev']=1.35
    if v_=='g_tv_x':s['o']['ev']=2.4
for i,s in enumerate(S):s['i']=i;s['t1']=S[i+1]['t0'] if i+1<len(S) else round(TOTAL*30)/30
# ------------------------------------------------ pinjam penggambar tokoh dari kompositor lama
_src=open(OLD+'/episode.py').read();_a=_src.index('POSISI={');_b=_src.index('def lalu_lintas');exec(_src[_a:_b]);POSISI.clear()
exec(_src[_src.index('def pasang_layar'):_src.index('@lru_cache(maxsize=6)\ndef _seq')])
exec(_src[_src.index('def lalu_lintas'):_src.index('def luar_jalan')])
@lru_cache(maxsize=3)
def pelat(v):return plate(v),json.load(open(F.PLATES/v/'cam.json'))
@lru_cache(maxsize=8)
def _seq(n,i):return cv2.imread(f'{SQ}/{n}/{i:04d}.png')[:,:,:3]
def seqf(n,u):
    N=sorted(int(x[:4]) for x in os.listdir(f'{SQ}/{n}') if x.endswith('.png'));i=min(N,key=lambda k:abs(k-min(max(N),max(0,round(u*30)))));im=cv2.resize(_seq(n,i)[:,:,::-1].astype(np.float32)/255,(F.W,F.H),interpolation=cv2.INTER_CUBIC);return np.clip(im+(im-cv2.GaussianBlur(im,(0,0),1.6*F.W/1080))*.45,0,1)
# ------------------------------------------------ siaran dalam layar TV
@lru_cache(4)
def _stu(v,W,H):
    a=cv2.imread(str(F.PLATES/v/'plate.png'))[:,:,::-1];h,w=a.shape[:2];ch=int(w*H/W);y0=int(h*(.38 if v=='st_cu' else .36));y0=min(y0,h-ch);return cv2.resize(a[y0:y0+ch],(W,H),interpolation=cv2.INTER_AREA)
def studio(t,i,W=960,H=540):
    gov=i=='8k';bg=_stu('podium' if gov else 'st_cu',W,H).astype(np.float32)/255;ch='bo_pejabat' if gov else 'bo_pembawa';p=AK.pose(ch,1,'depan',t,[(0,dict(hand_L=(-9,-6),hand_R=(9,-6)),0)],None,0,3,ges=False);u=H/50;pr,hx,hy=_spr0(ch,bulat(p),min(12.5,u*.9),tuple(sorted({k:tuple(v) for k,v in STUDIO.items()}.items())),.9);k=u*.9/min(12.5,u*.9);X,Y=W*.5,H*(1.02 if not gov else 1.04)
    M=np.float32([[k,0,X-hx*k],[0,k,Y-hy*k]]);o=cv2.warpAffine(pr,M,(W,H),flags=cv2.INTER_LINEAR);bg=bg*(1-o[...,3:])+o[...,:3];return Image.fromarray((np.clip(bg,0,1)*255).astype(np.uint8))
# ------------------------------------------------ gambar
_KT=None
def padam_kota(d,t,a,b):
    """petak kota kehilangan listrik satu demi satu"""
    global _KT
    if _KT is None or _KT.shape!=(F.H,F.W):
        r=np.random.default_rng(5);P=np.stack([r.random(150),.24+.76*r.random(150)],1);X,Y=np.meshgrid(np.linspace(0,1,F.W//4),np.linspace(0,1,F.H//4));q=((X[...,None]-P[:,0])**2*.6+(Y[...,None]-P[:,1])**2*1.3).argmin(-1);o=r.permutation(150)/150;_KT=cv2.resize(o[q].astype(np.float32),(F.W,F.H),interpolation=cv2.INTER_NEAREST)
    u=(t-a)/(b-a);m=np.clip((u-_KT)*150/5,0,1);fl=np.where((m>0)&(m<1),.55+.45*math.sin(t*46),1);k=(1-m)*fl;k=cv2.resize(cv2.GaussianBlur(cv2.resize(k.astype(np.float32),(F.W//4,F.H//4)),(0,0),5.5*F.W/1080),(F.W,F.H));Y=np.linspace(0,1,F.H)[:,None];k=k+(1-k)*np.clip((.31-Y)/.05,0,1);k=k[...,None].astype(np.float32);l=d.mean(2,keepdims=True);g=np.minimum(l,.30)*.34*np.array([.55,.75,1.25],np.float32);d[:]=d*k+g*(1-k)
def gambar(s,t):
    o=s['o'];v=s['view'];u=(t-s['t0'])/max(.1,s['t1']-s['t0']);cx=Cx();cx.t=t;cx.v=v;fi=int(round(t*30));kecil=F.W/1080
    if v=='hitam':d=np.zeros((F.H,F.W,3),np.float32);dust(d,t,46,11,(1,.78,.42),.4,up=.002);return d
    if v=='bm' and not os.path.exists(SQ+'/bm/0000.png'):v='l_kafe'
    if v=='bm':cx.d=np.clip(seqf('bm',t-s['t0']),0,1).copy()
    else:
        pl,cj=pelat(v);fr=VW[v];cx.cj=cj;cx.lens,cx.fs=fr[4],fr[5];z=o.get('z',(1.0,1.06));e=u*.6+sm(u)*.4;z=tuple(q*(1.42 if v[:2]=='p_' else 1) for q in z);cx.zoom=z[0]+(z[1]-z[0])*e
        tz=0 if v[:2]=='p_' or v=='jkt_malam' else cj['fokus']*(1-1/cx.zoom)*.5;gt=0
        for g in o.get('getar',[]):
            q=t-T(*g)
            if 0<q<.42:gt+=math.sin(q*150)*.0016*(1-q/.42)
        if o.get('tangan_kamera'):gt+=.0022*math.sin(t*2.3)+.0014*math.sin(t*5.1)
        zz=cx.zoom*(1-tz/cj['fokus']);x0,x1=o.get('x',(0,0));cam=Cam(pl[2],tz=float(tz),zoom=float(max(zz,.93)),sx=gt+o.get('sx',0),ty=0,tx=(x0+(x1-x0)*e));cx.cam=cam;cx.pl=pl
        d,inv=warp(pl,cam);cx.d,cx.inv=d.copy(),inv;cx.P=lambda p:cx.cam.out(*world(cx.pl,p))
        if o.get('gelap') is not None:cx.d*=np.array(o['gelap'],np.float32)
        if o.get('padamkota'):padam_kota(cx.d,t,T(*o['padamkota'][0]),T(*o['padamkota'][1]))
        if v.startswith('k_') and v not in('k_tv','k_tv2'):lalu_lintas(cx,t)
        if o.get('pra'):o['pra'](cx,t)
        L=o.get('L',SIANG);L_={k:tuple(q) for k,q in L.items()}
        for c in sorted(s['cast'] or [],key=lambda c:-world(pl,(*(c['pos']),0))[2]):
            if c.get('dari') and t<T(*c['dari']):continue
            aktor(cx,c,s['cast'],t,L_)
        if o.get('layar'):
            q=pasang_layar(cx,o['layar'](t),t);wd=np.linalg.norm(q[1]-q[0])
            if o.get('tangan')==1:br=q[2];bola(cx,br[0]+wd*.17,br[1]-wd*.10,wd*.25);jempol(cx,br[0]+wd*.10,br[1]-wd*.22,br[0]-wd*.10,br[1]-wd*.52,wd*.085)
        if o.get('kedip'):   # lampu cadangan berkedip
            cx.d*=1-.38*max(0,math.sin(t*2.1))**4
        if o.get('dep'):o['dep'](cx,t)
    d=cx.d
    if o.get('hujan'):rain(d,t,130,.34)
    if v[0] in 'kg' and v!='gerbang':dust(d,t,22,s['i'],(1,.84,.6),.28)
    if o.get('berita'):
        im=Image.fromarray((np.clip(d,0,1)*255).astype(np.uint8));LY.grafis(im,t,o['berita'],F.W,F.H,F.H*.845-int(206*1.12*kecil),1.12*kecil);d=np.asarray(im,np.float32)/255
    d=grade(d,t,sat=o.get('sat',1.0),warm=o.get('warm',0),con=1.07,lift=0,fi=fi,ev=o.get('ev',1.18 if v[0]=='k' and v[1]=='_' else 1.0))
    if o.get('kilat'):
        q=t-T(*o['kilat'])
        if 0<=q<.4:d=d+(1-d)*math.exp(-q*11)*.5
    a=o.get('fade')
    if a:d=d*sm((t-s['t0'])/a)
    a=o.get('keluar')
    if a:d=d*(1-sm((t-T(*a[0]))/a[1]))
    return np.clip(d,0,1)
# ------------------------------------------------ teks
@lru_cache(None)
def fo(n,s):return LY.F(n,max(8,int(s*F.W/1080)))
exec(_src[_src.index('@lru_cache(None)\ndef potongan'):_src.index('def teks(im,s,t)')])
def teks(im,s,t):
    d=ImageDraw.Draw(im);W,H=F.W,F.H;v=s['view'];o=s['o'];k=W/1080
    if v!='hitam':d.text((56*k,92*k),'RUANG GENESIS',font=fo('c',30),fill=(214,176,96),stroke_width=max(1,int(2*k)),stroke_fill=(10,10,12))
    for i,b in B.items():
        if not b['t']-.08<=t<=b['e']+.28 or b['fx']=='pesan' or i in('9j','9k'):continue
        if any(q is not b and b['t']<q['t']<=t+.08 for q in B.values()):continue
        P=potongan(i);g=[p for p in P if p[2]-.08<=t]
        if not g:continue
        g=g[-1]
        if t>g[3]+.30:continue
        ks,tm=g[0],g[1];f=fo('o',58);tw=[d.textlength(q+' ',font=f) for q in ks];tot=sum(tw);cut=len(ks)
        if tot>W*.80:cut=min(range(1,len(ks)),key=lambda c:abs(sum(tw[:c])-sum(tw[c:]))) if len(ks)>1 else 1
        yb=(1650 if o.get('berita') else 900 if v=='hitam' else 1530)
        for r,(a,z) in enumerate(((0,cut),(cut,len(ks)))):
            if a>=z:continue
            x=(W-sum(tw[a:z])+d.textlength(' ',font=f))/2;y=(yb+r*76-(38 if cut<len(ks) else 0))*k
            for j in range(a,z):akt=tm[j]-.03<=t<(tm[j+1] if j+1<len(tm) else g[3]+.05);d.text((x,y),ks[j],font=f,fill=(255,206,104) if akt else (255,255,255),stroke_width=max(1,int(5*k)),stroke_fill=(8,8,10));x+=tw[j]
    def lapis(al):return Image.new('RGBA',im.size,(0,0,0,0))
    if o.get('judul'):
        L1,L2,a,z=o['judul'];u=t-s['t0'];al=sm((u-a)/.4)*(1-sm((u-z)/.4))
        if al>0:lay=lapis(al);q=ImageDraw.Draw(lay);fs=78;fs=int(min(78,78*(930*k)/max(1,d.textlength(L1,font=fo('o',78)))));[q.line((0,yy,W,yy),fill=(0,0,0,int(120*al*max(0,1-abs(yy/k-300)/170)))) for yy in range(int(130*k),int(470*k))];q.rectangle((56*k,236*k,62*k,372*k),fill=(214,176,96,int(255*al)));q.text((84*k,(226+(78-fs)*.8)*k),L1,font=fo('o',fs),fill=(250,246,236,int(255*al)),stroke_width=max(1,int(4*k)),stroke_fill=(0,0,0,int(190*al)));q.text((86*k,326*k),L2,font=fo('m',36),fill=(236,206,140,int(255*al)),stroke_width=max(1,int(3*k)),stroke_fill=(0,0,0,int(190*al)));im.paste(lay,(0,0),lay)
    if o.get('utama'):
        u=t-s['t0'];al=sm((u-.3)/.8)*(1-sm((t-T('1a')+.45)/.35))
        if al>0:
            lay=lapis(al);q=ImageDraw.Draw(lay)
            for y,s_,f,c in((620,'BLACKOUT',fo('c',150),(240,236,228)),(740,'WHEN THE WORLD FALLS APART',fo('o',50),(214,60,50)),(830,'PART 1  —  THE DAY THE WORLD STOPPED',fo('m',38),(226,196,130))):q.text((W/2,y*k),s_,font=f,fill=(*c,int(255*al)),anchor='mm',stroke_width=max(1,int(4*k)),stroke_fill=(0,0,0,int(200*al)))
            im.paste(lay,(0,0),lay)
    if v=='hitam':
        c=lambda col,al:tuple(int(x*max(0,min(1,al))) for x in col);q=ImageDraw.Draw(im)
        for i,y in(('9j',900),('9k',900)):
            b=B[i];al=sm((t-b['t']+.1)/.25)*(1-sm((t-b['e']-(.5 if i=='9j' else .7))/.3))
            if al>0:q.text((W/2,y*k),b['show'],font=fo('o',84),fill=c((250,246,238),al),anchor='mm')
        e=T('9k$')+1.35;al=sm((t-e)/.12);fl=1 if t>e+.5 else (.35+.65*(int((t-e)*24)%2))
        if t>e:q.text((W/2,820*k),'BLACKOUT',font=fo('c',156),fill=c((240,236,228),al*fl),anchor='mm');al=sm((t-e-1.1)/.6);q.text((W/2,960*k),'TO BE CONTINUED...',font=fo('o',60),fill=c((214,60,50),al),anchor='mm');q.text((W/2,1090*k),'RUANG GENESIS',font=fo('c',44),fill=c((214,176,96),sm((t-e-1.8)/.6)),anchor='mm')
        if t>e+1.8:q.text((W/2,1770*k),'Cerita fiktif. Seluruh angka, bank, dan perusahaan adalah rekaan.',font=fo('m',26),fill=c((130,128,122),sm((t-e-1.8)/.6)),anchor='mm')
    return im
def cari(t):
    for s in reversed(S):
        if t>=s['t0']-1e-6:return s
    return S[0]
def frame(t):
    s=cari(t);a=gambar(s,t);return np.asarray(teks(Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)),s,t))
def rshot(s,out):
    p=f'{out}/s{s["i"]:03d}.mp4';f0,f1=round(s['t0']*30),round(s['t1']*30)
    if f1<=f0:return p
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{F.W}x{F.H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','15','-threads','2','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',p+'.tmp.mp4'],stdin=subprocess.PIPE)
    for f in range(f0,f1):
        q.stdin.write(frame(f/30).tobytes())
        if f%6==0:gc.collect()
    q.stdin.close();q.wait();os.replace(p+'.tmp.mp4',p);return p
if __name__=='__main__':
    sys.modules['episode']=sys.modules['__main__']
    ap=argparse.ArgumentParser();ap.add_argument('--prev',action='store_true');ap.add_argument('--kontak',type=int);ap.add_argument('--shot');ap.add_argument('--at');ap.add_argument('--bagian');ap.add_argument('--out',default='/home/user/w/bo/video');ap.add_argument('--daftar',action='store_true');ap.add_argument('--titik',type=float,default=.6);a=ap.parse_args();F.setup(a.prev)
    if a.daftar:
        for s in S:print(s['i'],round(s['t0'],2),round(s['t1']-s['t0'],2),s['view'],[AK.dasar(c['ch']) for c in (s['cast'] or [])])
        print('jumlah',len(S),'terpanjang',max(s['t1']-s['t0'] for s in S))
    elif a.kontak or a.shot or a.at:
        ids=[int(x) for x in a.shot.split(',')] if a.shot else range(len(S));L_=[(S[i],S[i]['t0']+(S[i]['t1']-S[i]['t0'])*a.titik) for i in ids] if not a.at else [(cari(float(x)),float(x)) for x in a.at.split(',')];o=[]
        for s,t in L_:
            try:im=frame(t)
            except Exception as e:
                import traceback;tb=traceback.format_exc().splitlines();print(s['i'],s['view'],tb[-1],tb[-3]);im=np.zeros((F.H,F.W,3),np.uint8)
            im=im.copy();cv2.putText(im,f"{s['i']} {s['view']} {t:.1f}",(6,F.H-8),0,.55*F.W/540,(255,220,0),max(1,F.W//540));o.append(cv2.resize(im,(F.W//2,F.H//2),interpolation=cv2.INTER_AREA) if a.kontak else im)
        c=a.kontak or 4
        while len(o)%c:o.append(np.zeros_like(o[0]))
        cv2.imwrite(a.out+'.jpg',np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)])[:,:,::-1],[1,88])
    elif a.bagian:
        i,n=map(int,a.bagian.split('/'));os.makedirs(a.out,exist_ok=True);jml=0
        for s in S:
            p=f'{a.out}/s{s["i"]:03d}.mp4'
            if s['i']%n!=i-1 or os.path.exists(p):continue
            if s['view']=='bm' and len(os.listdir(SQ+'/bm'))<93 or s['view'] not in('bm','hitam') and not (F.PLATES/s['view']/'cam.json').exists():print('tunda',s['i']);continue
            rshot(s,a.out);print('ok',s['i'],s['view'],round(s['t1']-s['t0'],2),flush=True);jml+=1
            if jml>=4:break
