"""EPISODE 1 — CANTIK DI STORY, MISKIN DI REALITA. Daftar shot + komposit + encode.
python episode.py --prev --kontak 12        lembar kontak
python episode.py --shot 5,6 --prev         uji shot
python episode.py --bagian 1/4              render final per bagian (checkpoint per shot)"""
import os,sys,json,math,argparse,subprocess
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw
import film as F
from film import *
import akting as AK,layar as LY
from akting import sm,interp
from character import draw_character,foot_y
from animate import _shift_walk
from waktu import B,T,TOTAL
W_='/home/user/w';SQ=W_+'/seq'
G,D,R,A,C='fr_genesis','fr_dimas','fr_raka','fr_andre','fr_clara_d'
if os.environ.get('RGDESAIN')=='baru':D,R,A='rg_dimas','rg_raka','rg_andre'   # desain v4 (disetujui pengguna)
K={G:((-.93,-.02),1),D:((.93,-.02),-1),R:((-.42,.93),1),A:((.46,.93),-1)}
WARM=dict(key=(1.10,.86,.64),amb=(.40,.36,.35),rim=(1.0,.70,.40),dir=(.15,.82,.5));NIGHT=dict(key=(.86,.90,1.05),amb=(.26,.28,.36),rim=(.95,.70,.45),dir=(-.35,.7,.55));DAY=dict(key=(1.12,1.04,.98),amb=(.56,.52,.52),rim=(.9,.85,.8),dir=(.6,.6,.5));REST=dict(key=(1.10,.88,.68),amb=(.44,.38,.38),rim=(1,.75,.5),dir=(-.1,.8,.5));DUSK=dict(key=(.92,.98,1.08),amb=(.42,.45,.52),rim=(.7,.75,.85),dir=(0,.75,.6))
S=[]
def shot(a,view,cast=None,**o):S.append(dict(t0=T(*a) if isinstance(a,tuple) else T(a),view=view,cast=cast,o=o))
def duduk(ch,**k):
    (p,d)=K[ch];q=dict(ch=ch,pos=p,d=d,mode='duduk',seed=AK.zlib.crc32(ch.encode())%50);q.update(k);return q
def kafe(*siapa,**ov):return [duduk(c,**ov.get(AK.dasar(c),{})) for c in siapa]
EMP=(G,D,R,A)
def stand(ch,x,y,d=1,**k):return dict(dict(ch=ch,pos=(x,y),d=d,mode='depan',seed=5),**k)
TAMU=[dict(ch='fr_tamu',pos=(-2.72,1.75),d=1,mode='duduk',seed=11,ges=False),dict(ch='fr_teman_d',pos=(-1.28,1.75),d=-1,mode='duduk',seed=12,ges=False,diam='t_senyum'),dict(ch='fr_barista',pos=(-3.18,.55),d=1,mode='depan',seed=13,diam='t_tenang')]
# telepon di telinga (tangan kanan-layar)
TEL=dict(hand_R=(11.5,-37),head_tilt=5);TELD=dict(hand_L=(11,-15.6),hand_R=(13,-36),head_tilt=3)
def kunci(*q):return [((a if isinstance(a,tuple) else a),v,u) for a,v,u in q]
# =================================================================== SCENE 1 — jalan malam
shot(0,'j1',judul=('KAMIS, 23.47',.5,2.3))
shot(2.5,'m_smp',[dict(ch=D,pos=(.20,-.06),z=.0,potong=-8,d=-1,mode='duduk',seed=4,lihat=-.6,keys=[(0,dict(hand_L=(15,-17),hand_R=(20,-18),lean=2),0),(3.9,dict(lean=5,head_tilt=8),.5)],ex=[((0,),'t_gelisah')])],L=NIGHT,z=(1.10,1.16),sapu=1)
shot(5.1,'j2')
shot(('1a',-.55),'m_pov',layar=lambda t:LY.chat(t,[(T('1a')-.1,'Mas, kamu di mana?'),(T('1b')-.1,'Jangan bilang kamu nggak bisa bantu aku.'),(T('1c')-.1,'Aku malu banget kalau sampai masalah ini tersebar.')],'Clara','clara'),z=(1.30,1.62),sapu=.6,getar=[('1a',-.2),('1b',-.2),('1c',-.2)])
def dalam(**k):return dict(dict(ch=D,pos=(.27,-.12),z=-.36,potong=5,d=1,mode='depan',seed=4,hgt=.98,lihat=-.35,keys=[(0,dict(hand_L=(-12,-13),hand_R=(9,-14)),0)]),**k)
shot(('1c',1.0),'m_dpnc',[dalam(ex=[((0,),'t_gelisah'),(('1d',-.75),'t_pejam'),(('1d',.6),'t_sedih')],keys=[(0,dict(hand_L=(-12,-13),hand_R=(9,-14),head_tilt=2),0),(('1d',-.9),dict(shrug_L=-1.4,shrug_R=-1.4),.5),(('1d',-.3),dict(shrug_L=.8,shrug_R=.8,head_tilt=5),.6)])],L=NIGHT,z=(1.06,1.14),sapu=1)
shot(('1d:selama',-.1),'m_dpn',[dalam()],L=NIGHT,z=(1.12,1.18),sapu=1)
shot(('1d$',.2),'m_pov',layar=lambda t:LY.panggilan(t,'Genesis','genesis',None),z=(1.42,1.55),sapu=.6)
shot(('1e',-.12),'m_dpnc',[dalam(lihat=-.5)],L=NIGHT,z=(1.08,1.12),sapu=1)
shot(('1f',-.12),'k_gen',[duduk(G,keys=[(0,TELD,0)],propR='phone',lihat=.35)]+TAMU,z=(1.04,1.10))
shot(('1g',-.1),'m_dpnc',[dalam(lihat=-.5)],L=NIGHT,z=(1.10,1.15),sapu=1)
shot(('1h',-.1),'k_genc',[duduk(G,keys=[(0,TELD,0)],propR='phone',lihat=.3)],z=(1.06,1.14))
shot(('1i',-.1),'m_smp',[dict(ch=D,pos=(.20,-.06),z=.0,potong=-8,d=-1,mode='duduk',seed=4,lihat=-.6,keys=[(0,dict(hand_L=(15,-17),hand_R=(20,-18),lean=3),0)])],L=NIGHT,z=(1.14,1.18),sapu=1)
shot(('1i:hampir',-.1),'m_dpnc',[dalam(lihat=-.25,ex=[(('1i',0),'t_sedih')])],L=NIGHT,z=(1.10,1.20),sapu=1)
shot(('1i$',.12),'k_genc',[duduk(G,keys=[(0,TELD,0),(('1j$',.15),dict(hand_R=(16,-18),head_tilt=2),.6)],propR='phone',lihat=.2,ex=[((0,),'t_datar'),(('1j',-.1),'t_serius')])],z=(1.12,1.24))
shot(('1j$',.75),'j3',judulfilm=True)
# =================================================================== SCENE 2 — kafe
P2=T('2a')-7.4+4.2-4.2
shot(('2a',-6.2),'l_kafe',[dict(ch=G,pos=(-.93,-.02),z=0,d=1,mode='duduk',seed=4,lihat=.4,ges=False)],z=(1.0,1.10),judul=('KOPI MALAM — 00.05',.5,2.4))
shot(('2a',-3.6),'catur',z=(1.02,1.08),uap=[(-.05,.13,.80)])
shot(('2a',-1.35),'k_wide',[duduk(G,lihat=.4,keys=[(0,dict(head_tilt=6,look_y=.5),0)])]+TAMU,z=(1.02,1.05))
shot(('2a',-.42),'pintu',[dict(ch=D,pos=(3.7,-.95),d=-1,mode='jalan',seed=4,awal=T('2a',-.42),jalur=[(('2a',-.35),3.75,-.98),(('2a',1.2),1.75,-.75)],lihat=-.6,ex='t_panik',henti=('2a',1.2))],z=(1.03,1.06))
shot(('2a',.85),'k_genc',[duduk(G,lihat=None,keys=[(0,dict(head_tilt=6),0),(('2a',.95),dict(head_tilt=0,lean=1),.7)],ex=[((0,),'t_tenang'),(('2b',-.1),'t_bosan')],tatap=[(('2a',.95),.95)],lihat0=.1)],z=(1.08,1.14))
shot(('2b$',.02),'k_berdiri',[stand(D,1.05,-.42,-1,lihat=-.75,keys=[(0,dict(lean=-3,hand_L=(-9,2),hand_R=(8,-3)),0),(('2c',.05),dict(hand_R=(16,-22)),.25),(('2c$',0),dict(hand_R=(9,0)),.4)],napas=1.0)],z=(1.05,1.10))
shot(('2d',-.1),'k_gen',[duduk(G,lihat=.75)]+TAMU,z=(1.06,1.10))
shot(('2d$',.15),'k_dim',[duduk(D,propR=None,minum=('2d$',.7),ges=False,lihat=-.3,ex='t_gelisah')],z=(1.04,1.09))
shot(('2e',-.25),'k_dimc',[duduk(D,ex=[(('2e',-.3),'t_sedih'),(('2e:pacaran',0),'t_gelisah')])],z=(1.05,1.12))
shot(('2e:hidupnya',-.15),'p_kafe',layar=lambda t:LY.feed(t,T('2e:hidupnya')-.3),z=(1.10,1.24),tangan=1)
shot(('2f',-.3),'k_genc',[duduk(G,ex=[((0,),'t_tenang'),(('2f',-.1),'t_curiga')])],z=(1.14,1.18))
shot(('2g',-.12),'k_dim',[duduk(D)],z=(1.08,1.12))
shot(('2g:pei',-.15),'p_kafe',layar=lambda t:LY.utang2(t,[T('2g:pei')-.05,T('2g:kartu')-.05,T('2g:pinjaman')-.05,T('2g:tagihan')-.05]),z=(1.12,1.30),tangan=1)
shot(('2g:tapi',-.05),'p_kafe',layar=lambda t:LY.story(t,T('2g:tapi')),z=(1.20,1.34),tangan=1)
shot(('2g$',.1),'k_duo',[duduk(G,keys=[(0,dict(head_tilt=6,look_y=.4,hand_R=(20,-17)),0),(('2h',-.35),dict(head_tilt=0,look_y=0,hand_R=(17,-15.6)),.5)]),duduk(D)]+TAMU,z=(1.02,1.07))
shot(('2h$',.05),'k_dimc',[duduk(D,ex=[(('2h$',.2),'t_kaget')],keys=[(('2h$',.1),dict(head_tilt=8),.25),(('2h$',.4),dict(head_tilt=1),.3)])],z=(1.10,1.13))
shot(('2j',-.1),'k_genc',[duduk(G)],z=(1.10,1.15))
shot(('2j$',.25),'k_gen',[duduk(G,propR='phone',keys=[(('2j$',.2),dict(hand_R=(15,-16)),.01),(('2j$',.4),dict(hand_R=(15,-26),head_tilt=6),.5)],lihat=.35)]+TAMU,z=(1.05,1.09))
shot(('2k:kayaknya',-.1),'k_duo',[duduk(G,propR='phone',keys=[(0,dict(hand_R=(15,-26),head_tilt=5),0),(('2k$',-.6),dict(hand_R=(17,-16),head_tilt=0),.5)]),duduk(D)]+TAMU,z=(1.05,1.10))
# =================================================================== SCENE 3 — pasukan
shot(('3a',-3.1),'l_parkir',[dict(ch=R,pos=(-1,11.2),d=-1,mode='jalan',seed=6,awal=T('3a',-3.1),jalur=[(('3a',-3.2),-.95,11.3),(('3a',-.7),1.35,11.0)],lihat=-.4),dict(ch=A,pos=(-2,11.5),d=-1,mode='jalan',seed=9,awal=T('3a',-3.3),jalur=[(('3a',-3.2),-1.85,11.4),(('3a',-.7),.45,11.1)],lihat=-.4,diam='t_jahil')],z=(1.0,1.07),judul=('BEBERAPA MENIT KEMUDIAN',.3,2.2))
shot(('3a',-.75),'pintu2',[dict(ch=A,pos=(2.2,-.95),d=-1,mode='jalan',seed=9,awal=T('3a',-.8),jalur=[(('3a',-.8),3.5,-1.0),(('3a',1.0),1.75,-.95)],henti=('3a',1.0),lihat=-.5),dict(ch=R,pos=(3,-.75),d=-1,mode='jalan',seed=6,awal=T('3a',-.5),jalur=[(('3a',-.5),4.0,-.80),(('3a',1.5),2.15,-1.85)],henti=('3a',1.5),lihat=-.5)],z=(1.03,1.09))
shot(('3b',-.12),'k_berdiri',[stand(R,1.25,-.30,-1,lihat=-.6),stand(A,.35,-.05,1,lihat=.6)],z=(1.05,1.10))
shot(('3c',-.1),'k_berdiri',[stand(A,.75,-.30,1,lihat=.55,ges=True),stand(R,1.65,-.05,-1,lihat=-.6)],z=(1.14,1.20))
shot(('3c$',.2),'k_wide',kafe(*EMP)+TAMU,z=(1.0,1.05))
shot(('3d$',.15),'k_dim',[duduk(D,propR='phone',keys=[(('3d$',.1),dict(hand_R=(16,-16)),.01),(('3d$',.35),dict(hand_R=(18,-23),head_tilt=6),.5)],lihat=-.4)],z=(1.06,1.10))
shot(('3d$',1.35),'p_kafe',layar=lambda t:LY.feed(t,T('3d$')+1.2,[T('3d$')+2.35,T('3e')-.35+.5]),z=(1.12,1.22),tangan=1)
shot(('3e',.42),'k_andre',[duduk(A,ex='t_kaget',keys=[(('3e',.4),dict(lean=9),.4)])],z=(1.06,1.14))
shot(('3f',-.08),'k_dimc',[duduk(D)],z=(1.08,1.12))
shot(('3g',-.08),'k_ra',[duduk(R),duduk(A)],z=(1.05,1.09))
shot(('3h',-.2),'k_dimc',[duduk(D)],z=(1.14,1.22))
shot(('3h$',.05),'k_andre',[duduk(A,propR='coffee',ges=False,ex='t_melotot',keys=[(0,dict(hand_R=(13,-25.5),head_tilt=-4),0),(('3h$',.3),dict(hand_R=(15,-20),lean=12,head_tilt=10),.16),(('3h$',.75),dict(lean=5,head_tilt=3),.4)])],z=(1.10,1.14),sembur=('3h$',.32))
shot(('3i',-.12),'k_raka',[duduk(R)],z=(1.10,1.14))
shot(('3j',-.1),'k_dim',[duduk(D)],z=(1.06,1.10))
shot(('3j:setelah',-.1),'p_kafe',layar=lambda t:LY.chat(t,[(T('3j:setelah')-.3,'Sayang, bantuin dulu ya'),(T('3j:setelah')+.35,'Tagihan aku jatuh tempo hari ini'),(T('3j:setelah')+1.2,'Rp3.450.000 aja kok')],'Clara','clara','21.17'),z=(1.12,1.22),tangan=1)
shot(('3k',-.3),'k_genc',[duduk(G,keys=[(('3k',-.3),dict(head_tilt=6,look_y=.5),0),(('3k',.2),dict(head_tilt=0,look_y=0),.6)])],z=(1.10,1.20))
shot(('3k$',.05),'k_wide2',kafe(*EMP)+TAMU,z=(1.02,1.05))
shot(('3l',-.12),'k_dimc',[duduk(D,ex=[(('3l',-.2),'t_sedih')],lihat=-.15,keys=[(('3l',-.1),dict(head_tilt=9,look_y=.6),.5)])],z=(1.10,1.24))
# =================================================================== SCENE 4 — kehidupan Clara
q0=('4a',-8.0)
shot(q0,'c_lebar',[dict(ch=C,pos=(-.55,-.12),z=-.02,d=1,mode='duduk',seed=8,ex='t_pejam',lihat=0,ges=False,keys=[(0,dict(hand_L=(8,-8),hand_R=(12,-10),head_tilt=12,lean=8),0),(('4a',-7.6),dict(hand_L=(-9,-50),hand_R=(13,-52),head_tilt=-8,lean=-4),.8),(('4a',-6.4),dict(hand_L=(8,-8),hand_R=(12,-10),head_tilt=8,lean=6),.7)])],L=DAY,z=(1.0,1.06),judul=('FLASHBACK — 11.42 SIANG',.4,2.4),kilas=1)
shot(('4a',-5.6),'p_kamar',layar=lambda t:LY.alarm(t,T('4a')-5.6),L=DAY,z=(1.12,1.20),tangan=0,kilas=1,getar=[('4a',-5.5),('4a',-5.0),('4a',-4.5)])
shot(('4a',-4.2),'c_meja',L=DAY,z=(1.24,1.36),sx=-.11,kilas=1)
shot(('4a',-2.4),'c_kasur',[dict(ch=C,pos=(-.34,-.12),z=-.02,d=1,mode='duduk',seed=8,propR='phone',lihat=.4,keys=[(0,dict(hand_R=(14,-24),head_tilt=9,lean=6),0),(('4a',-1.2),dict(head_tilt=-2,lean=0),.6)],ex=[((0,),'t_bosan'),(('4a',-1.2),'t_manis')])],L=DAY,z=(1.05,1.12),kilas=1)
CR=dict(ch='fr_clara',pos=(-.55,-.35),d=-1,mode='depan',seed=8,lihat=-.6,propR='phone',tas='L')
shot(('4a',-.45),'c_cermin',[dict(CR,keys=[(0,dict(hand_R=(17,-31),hand_L=(-14,-3),head_tilt=-5),0)],ex=[(('4a',-.4),'t_curiga')])],L=DAY,z=(1.03,1.08),kilas=1)
shot(('4a$',.2),'c_cu',[dict(CR,pos=(-.45,-.05),lihat=-.3,keys=[(0,dict(hand_R=(13,-22),hand_L=(-12,-2),head_tilt=0),0),(('4a$',.5),dict(hand_R=(17,-31),head_tilt=-8),.5)],ex=[((0,),'t_datar'),(('4a$',.7),'t_manis')])],L=DAY,z=(1.0,1.05),kilas=1,kilat=('4a$',1.45))
shot(('4a$',1.75),'p_kamar',layar=lambda t:LY.story(t,T('4a$')+1.8),L=DAY,z=(1.14,1.26),tangan=1,kilas=1)
shot(('4a$',3.45),'c_cermin',[dict(CR,keys=[(0,dict(hand_R=(12,-22),hand_L=(-14,-3),head_tilt=6),0)],ex='t_angkuh')],L=DAY,z=(1.10,1.13),kilas=1)
shot(('4a$',4.15),'p_kamar',layar=lambda t:LY.bank(t,T('4a$')+4.15),L=DAY,z=(1.20,1.42),tangan=1,kilas=1)
shot(('4a$',6.5),'p_kamar',layar=lambda t:LY.notif(t,T('4a$')+6.7,T('4b')-.25),L=DAY,z=(1.12,1.22),tangan=1,kilas=1,getar=[('4a$',6.7)])
shot(('4b',-.05),'c_kasur',[dict(ch=C,pos=(-.34,-.12),z=-.02,d=1,mode='duduk',seed=8,propR='phone',lihat=.4,keys=[(0,dict(hand_R=(14,-24),head_tilt=6,lean=5),0)])],L=DAY,z=(1.12,1.17),kilas=1)
shot(('4c',-.65),'p_kamar',layar=lambda t:LY.panggilan(t,'Teman Clara','raka' if 0 else 'clara',T('4c')-.15,True,jam='12.03'),L=DAY,z=(1.14,1.20),tangan=1,kilas=1,getar=[('4c',-.6)])
shot(('4c',.35),'c_cu',[dict(CR,pos=(-.45,-.05),lihat=.4,keys=[(0,dict(hand_R=(16,-35),hand_L=(-11,-2),head_tilt=5),0)],ex=[((0,),'t_bosan'),(('4d',-.1),'t_datar')])],L=DAY,z=(1.0,1.06),kilas=1)
shot(('4d',-.12),'c_kasur',[dict(ch=C,pos=(-.34,-.12),z=-.02,d=1,mode='duduk',seed=8,propR='phone',lihat=.4,keys=[(0,dict(hand_R=(13,-37),head_tilt=3,lean=2),0)],ges=False)],L=DAY,z=(1.10,1.14),kilas=1)
shot(('4d$',.2),'c_cermin',[dict(CR,keys=[(0,dict(hand_R=(13,-24),hand_L=(-14,-3),head_tilt=2),0),(('4d$',.3),dict(hand_R=(17,-31),head_tilt=-7),.6)],ex=[((0,),'t_datar'),(('4d$',.7),'t_manis')])],L=DAY,z=(1.06,1.12),kilas=1,kilat=('4d$',1.5))
# =================================================================== SCENE 5 — kencan
RC=dict(ch=C,pos=(-.93,.0),d=1,mode='duduk',seed=8);RD=dict(ch=D,pos=(.93,.0),d=-1,mode='duduk',seed=4)
RT=[dict(ch='fr_tamu',pos=(1.62,1.75),d=1,mode='duduk',seed=21,ges=False),dict(ch='fr_teman_d',pos=(2.98,1.75),d=-1,mode='duduk',seed=22,ges=False,diam='t_senyum')]
shot(('5a',-2.8),'r_lebar',[RC,RD]+RT,L=REST,z=(1.0,1.06),kilas=1,judul=('FLASHBACK — MAKAN MALAM',.3,2.2))
shot(('5a',-.12),'r_cla',[RC],L=REST,z=(1.04,1.10),kilas=1)
shot(('5b',-.1),'r_dim',[RD],L=REST,z=(1.06,1.09),kilas=1)
shot(('5c',-.1),'r_cla',[dict(RC,ges=True)],L=REST,z=(1.10,1.14),kilas=1)
shot(('5c:mobil',-.2),'p_resto',layar=LY.impian,L=REST,z=(1.14,1.30),tangan=1,kilas=1)
shot(('5c:nggak',-.1),'r_cla',[dict(RC,ex=[((0,),'t_angkuh')])],L=REST,z=(1.16,1.20),kilas=1)
shot(('5d',-.15),'r_dim',[RD],L=REST,z=(1.05,1.12),kilas=1)
shot(('5d$',.05),'r_lebar',[dict(RC,propR='phone',keys=[(('5d$',.1),dict(hand_R=(14,-16)),.01),(('5d$',.2),dict(hand_R=(14,-25),head_tilt=8),.45)],lihat=.35,ges=False),RD]+RT,L=REST,z=(1.10,1.13),kilas=1)
shot(('5e:masa',-.1),'r_cla',[dict(RC,propR='phone',ges=False,keys=[(0,dict(hand_R=(15,-18)),0)])],L=REST,z=(1.12,1.17),kilas=1)
shot(('5f',-.1),'r_dim',[RD],L=REST,z=(1.10,1.16),kilas=1)
shot(('5g',-.35),'r_cla',[dict(RC,ex=[(('5f$',.1),'t_marah')])],L=REST,z=(1.12,1.20),kilas=1)
shot(('5g$',.05),'r_dim',[dict(RD,ex=[(('5g$',.0),'t_kaget'),(('5g$',.5),'t_sedih')],keys=[(('5g$',.45),dict(head_tilt=9,look_y=.6),.5)])],L=REST,z=(1.14,1.18),kilas=1)
# =================================================================== SCENE 6 — tagihan terbongkar
SD=dict(ch=D,pos=(.27,-.12),z=-.36,potong=5,d=1,mode='depan',seed=4,hgt=.98,lihat=-.6,ges=False,keys=[(0,dict(hand_L=(-10,-3),hand_R=(9,-8)),0)]);SC=dict(ch=C,pos=(-.27,-.12),z=-.36,potong=5,d=1,mode='depan',seed=8,hgt=.96,lihat=.25,ges=False,propR='phone',keys=[(0,dict(hand_L=(-7,-8),hand_R=(6,-15),head_tilt=5),0)])
WN=[T('6a')-2.4,T('6a')-1.75,T('6a')-1.45,T('6a')-1.0,T('6a')-.7]
shot(('6a',-3.4),'s_dua',[SD,dict(SC,lihat=.1)],L=DUSK,z=(1.10,1.15),kilas=1,hujan=1,judul=('FLASHBACK — DI MOBIL',.2,1.6))
shot(('6a',-1.9),'p_mobil',layar=lambda t:LY.tagihan(t,WN,'Notifikasi','17.36'),L=DUSK,z=(1.20,1.36),tangan=1,kilas=1,getar=[('6a',-1.75),('6a',-1.45),('6a',-1.0),('6a',-.7)])
shot(('6a',-.25),'s_dim',[SD],L=DUSK,z=(1.05,1.09),kilas=1,hujan=1)
shot(('6b',-.1),'s_cla',[dict(SC,keys=[(0,dict(hand_L=(-7,-8),hand_R=(6,-13),head_tilt=0),0)])],L=DUSK,z=(1.05,1.09),kilas=1,hujan=1)
shot(('6c',-.1),'s_dua',[SD,SC],L=DUSK,z=(1.14,1.18),kilas=1,hujan=1)
shot(('6d$',.1),'p_mobil',layar=lambda t:LY.tagihan(t,[T('6d$')+.2+i*.42 for i in range(5)],'Tagihan','17.38'),L=DUSK,z=(1.18,1.46),tangan=1,kilas=1)
shot(('6e',-.3),'s_dim',[dict(SD,ex='t_kaget')],L=DUSK,z=(1.10,1.18),kilas=1,hujan=1)
shot(('6f',-.1),'s_cla',[SC],L=DUSK,z=(1.08,1.13),kilas=1,hujan=1)
shot(('6g',-.1),'s_dua',[SD,dict(SC,lihat=-.4)],L=DUSK,z=(1.16,1.20),kilas=1,hujan=1)
shot(('6h',-.1),'s_cla',[dict(SC,lihat=.5)],L=DUSK,z=(1.12,1.17),kilas=1,hujan=1)
shot(('6i',-.2),'s_dim',[dict(SD,lihat=-.65)],L=DUSK,z=(1.10,1.15),kilas=1,hujan=1)
shot(('6i:gue',2.35),'s_dua',[dict(SD),dict(SC,lihat=.4)],L=DUSK,z=(1.18,1.22),kilas=1,hujan=1)
shot(('6i:malah',-.1),'s_dim',[dict(SD,lihat=-.65)],L=DUSK,z=(1.18,1.26),kilas=1,hujan=1)
shot(('6i$',.0),'s_cla',[dict(SC,tatap=[(('6i$',.15),-.95)],lihat0=.5,ex=[((0,),'t_marah')],keys=[(('6i$',.15),dict(head_tilt=-4),.5)])],L=DUSK,z=(1.10,1.16),kilas=1,hujan=1)
# =================================================================== SCENE 7 — permintaan
shot(('7a',-1.2),'k_dimc',[duduk(D,ex=[(('7a',-1.1),'t_pejam'),(('7a',-.2),'t_sedih')],keys=[(('7a',-1.1),dict(shrug_L=-1.5,shrug_R=-1.5),.5),(('7a',-.5),dict(shrug_L=.6,shrug_R=.6),.5)])],z=(1.06,1.14))
shot(('7a:dia',-.1),'p_kafe',layar=lambda t:LY.pinjam(t,T('7a:dia')-.1),z=(1.12,1.26),tangan=1)
shot(('7b',-.1),'k_raka',[duduk(R)],z=(1.10,1.13))
shot(('7c',-.15),'k_wide2',kafe(*EMP)+TAMU,z=(1.04,1.07))
shot(('7e',-.1),'k_dim',[duduk(D)],z=(1.08,1.11))
shot(('7f',-.25),'k_genc',[duduk(G)],z=(1.16,1.20))
shot(('7f$',.3),'k_dimc',[duduk(D,lihat=-.1,ex='t_sedih',keys=[(('7f$',.4),dict(lean=10,head_tilt=10,look_y=.5),.6)],bisik=('7f$',.75,.85))],z=(1.12,1.18))
shot(('7f$',1.75),'k_ra',[duduk(R,ex=[(('7f$',1.8),'t_kaget')]),duduk(A,ex=[(('7f$',1.95),'t_kaget')])],z=(1.06,1.10))
shot(('7g',-.12),'k_raka',[duduk(R)],z=(1.14,1.17))
shot(('7h',-.1),'k_dim',[duduk(D)],z=(1.10,1.13))
shot(('7i',-.1),'k_andre',[duduk(A)],z=(1.08,1.13))
shot(('7j',-.12),'k_dimc',[duduk(D)],z=(1.06,1.10))
shot(('7j:katanya',-.1),'p_kafe',layar=lambda t:LY.chat(t,[(T('7j:katanya')-.2,'Kalau kamu serius sama aku…'),(T('7j:gue',.0) if 0 else T('7j:harus')-.35,'kamu harus berani berkorban!')],'Clara','clara','21.09'),z=(1.14,1.24),tangan=1)
shot(('7k',-.3),'k_genc',[duduk(G)],z=(1.12,1.26))
shot(('7l',-.12),'k_dim',[duduk(D)],z=(1.10,1.12))
shot(('7m',-.1),'k_andre',[duduk(A)],z=(1.06,1.10))
shot(('7m:itu',.95),'k_ra',[duduk(R,ex=[(('7m:kredit',.2),'t_senyum')]),duduk(A)],z=(1.05,1.10))
shot(('7m$',.1),'k_wide',[duduk(G,ex=[(('7m$',.5),'t_senyum')]),duduk(D,ex='t_pejam',keys=[(('7m$',.3),dict(hand_R=(5,-42),hand_L=(3,-40),head_tilt=8),.45)]),duduk(R,ex='t_tawa'),duduk(A,ex='t_jahil')]+TAMU,z=(1.06,1.10))
# =================================================================== SCENE 8 — telepon terakhir
shot(('8a',-2.3),'p_meja',layar=lambda t:LY.panggilan(t,'Clara','clara',None,True,jam='00.18'),z=(1.10,1.20),getar=[('8a',-2.2),('8a',-1.4),('8a',-.6)])
shot(('8a',-1.05),'k_wide2',kafe(*EMP,andre=dict(tunjuk=1))+TAMU,z=(1.05,1.08))
shot(('8a',-.15),'k_andre',[duduk(A)],z=(1.10,1.13))
shot(('8a$',.15),'p_meja',layar=lambda t:LY.panggilan(t,'Clara','clara',T('8b')-.35,True,True,'00.18'),z=(1.16,1.22),ketuk=('8b',-.45))
shot(('8b',-.12),'k_dimc',[duduk(D)],z=(1.08,1.11))
CN=dict(ch=C,pos=(-.52,.20),z=-.02,d=1,mode='duduk',seed=8,propR='phone',lihat=.45,ges=False,keys=[(0,dict(hand_L=(11,-6),hand_R=(17,-33),lean=2,head_tilt=2),0)])
NL=dict(key=(1.0,.76,.66),amb=(.34,.30,.38),rim=(.7,.75,1.1),dir=(.5,.65,.5))
shot(('8c',-.15),'n_cu',[CN],L=NL,z=(1.05,1.12))
shot(('8d',-.12),'k_dim',[duduk(D,lihat=-.35,keys=[(0,dict(look_y=.4),0)])],z=(1.06,1.14))
shot(('8d:untuk',-.1),'k_genc',[duduk(G,lihat=.6)],z=(1.10,1.13))
shot(('8e',-.12),'n_cu',[CN],L=NL,z=(1.12,1.18))
shot(('8f',-.12),'k_dimc',[duduk(D,lihat=-.35)],z=(1.08,1.14))
shot(('8f:bukan',-.1),'k_wide',kafe(*EMP)+TAMU,z=(1.08,1.12))
shot(('8g',-.12),'n_cu',[dict(CN,keys=[(0,dict(hand_L=(16,-14),hand_R=(17,-33),lean=6,head_tilt=5),0)])],L=NL,z=(1.18,1.24))
shot(('8h',-.12),'k_dimc',[duduk(D,lihat=-.4)],z=(1.12,1.22))
shot(('8h:gaya',-.1),'k_ra',[duduk(R,ex='t_serius'),duduk(A,ex='t_kaget')],z=(1.06,1.09))
shot(('8h$',.1),'p_meja',layar=lambda t:LY.panggilan(t,'Clara','clara',T('8b')-.35,True,True,'00.19'),z=(1.22,1.30))
shot(('8h$',1.4),'k_wide2',kafe(*EMP)+TAMU,z=(1.08,1.11))
shot(('8i',-.25),'n_cu',[CN],L=NL,z=(1.20,1.30))
shot(('8i$',.05),'k_dimc',[duduk(D,lihat=-.2,ex=[(('8i$',.35),'t_pejam'),(('8j',-.1),'t_sedih')],keys=[(('8i$',.4),dict(head_tilt=8),.5),(('8j',-.1),dict(head_tilt=2),.6)])],z=(1.14,1.24))
shot(('8j:kehidupan',-.1),'k_raka',[duduk(R,ex='t_serius')],z=(1.08,1.12))
shot(('8j:jangan',-.15),'n_cu',[dict(CN,ex=[((0,),'t_marah'),(('8j:jangan',1.6),'t_sedih')])],L=NL,z=(1.14,1.20))
shot(('8j:untuk',-.1),'k_dimc',[duduk(D,lihat=-.35,ex='t_serius')],z=(1.18,1.26))
shot(('8j$',.1),'p_meja',layar=lambda t:LY.panggilan(t,'Clara','clara',T('8b')-.35,True,True,'00.20') if t<T('8j$')+.55 else LY.chat(t,[],'Clara','clara','00.20'),z=(1.18,1.24),ketuk=('8j$',.5))
shot(('8k',-.15),'k_duo',[duduk(G),duduk(D,ex=[(('8k',-.1),'t_lega')])]+[duduk(R),duduk(A)],z=(1.05,1.10))
# =================================================================== SCENE 9 — rahasia
shot(('9a',-1.9),'k_genc',[duduk(G,ex='t_tenang',tatap=[(('9a',-1.2),.3)],lihat0=.7,keys=[(('9a',-1.1),dict(head_tilt=8,look_y=.6),.5)])],z=(1.10,1.15),getar=[('9a',-1.45)])
shot(('9a',-.75),'p_gen',layar=LY.anon,z=(1.12,1.24),tangan=1)
shot(('9b',-.12),'k_raka',[duduk(R)],z=(1.10,1.13))
shot(('9b$',.1),'k_wide2',[duduk(G,propR='phone',keys=[(0,dict(hand_R=(16,-17)),0),(('9b$',.1),dict(hand_R=(23,-25)),.5)],lihat=.5),duduk(D,lihat=-.7),duduk(R,lihat=-.5),duduk(A,lihat=-.6)]+TAMU,z=(1.10,1.14))
shot(('9c',-.1),'p_gen',layar=LY.anon,z=(1.16,1.24),tangan=1)
W3=lambda x,y,ch,d,**k:dict(dict(ch=ch,pos=(x,y),d=d,mode='depan',seed=31,ges=False,ex='t_senyum'),**k)
shot(('9c:tas',-.45),'c_cermin',[W3(-1.0,-.45,'fr_teman',1,tas='R',lihat=.7,keys=[(0,dict(hand_R=(14,-8)),0),(('9c:tas',.0),dict(hand_R=(18,-13)),.35)]),W3(-.17,-.45,'fr_clara',-1,lihat=-.7,keys=[(0,dict(hand_L=(-11,-3)),0),(('9c:tas',.0),dict(hand_L=(-15,-12)),.35)])],L=DAY,z=(1.05,1.08),kilas=1)
shot(('9c:mobil',-.12),'j_mewah',[W3(-.30,-3.1,'fr_teman',1,ex='t_manis',lihat=.4,propR='phone',keys=[(0,dict(hand_R=(17,-30)),0)]),W3(.42,-3.4,'fr_clara',1,ex='t_angkuh',keys=[(0,dict(hand_R=(8,-4),hand_L=(-14,-13),head_tilt=5),0)]),W3(1.08,-3.0,'fr_w2',-1,ex='t_manis',lihat=-.3,keys=[(0,dict(hand_L=(-12,-28)),0)])],L=WARM,z=(1.02,1.05),kilas=1,kilat=('9c:mobil',.45))
shot(('9c:uang',-.12),'x_uang',L=WARM,z=(1.08,1.16),tangan=2,kilas=1)
shot(('9c:bahkan',-.1),'r_lebar',[dict(RC,propR='phone',ges=False,ex='t_manis',keys=[(0,dict(hand_R=(15,-30),head_tilt=-6),0)]),dict(ch='fr_teman_d',pos=(.93,0),d=-1,mode='duduk',seed=33,ges=False,propR='phone',ex='t_manis',keys=[(0,dict(hand_R=(15,-30),head_tilt=-6),0)]),W3(0,.95,'fr_w2',1,ex='t_senyum',propR='phone',keys=[(0,dict(hand_R=(16,-30)),0)])],L=REST,z=(1.10,1.15),kilas=1,kilat=('9c:tempat',.2))
shot(('9c:mereka',4.0) if 0 else ('9c:terlihat',-.5),'p_gen',layar=lambda t:LY.chat(t,[(T('9a')-9,'Mereka saling pinjam tas, mobil, uang, bahkan tempat untuk membuat konten.'),(T('9c:terlihat')-.45,'Mereka terlihat kaya karena saling meminjam kehidupan.')],'+62 8•• •••• 0194','anon','00.26'),z=(1.18,1.30),tangan=1)
shot(('9d',-.12),'k_andre',[duduk(A,ex=[((0,),'t_curiga'),(('9d',-.05),'t_melotot'),(('9d:jadi',.0),'t_kaget')])],z=(1.12,1.18))
shot(('9e',-.35),'p_gen',layar=LY.anon,z=(1.14,1.22),tangan=1)
shot(('9e:ada',-.1),'k_wide',[duduk(G,propR='phone',keys=[(0,dict(hand_R=(18,-22),head_tilt=6),0)],lihat=.4),duduk(D,lihat=-.8),duduk(R,lihat=-.7,keys=[(('9e:ada',0),dict(lean=-2),.6)]),duduk(A,lihat=-.8)]+TAMU,z=(1.12,1.17))
shot(('9f',-.12),'k_raka',[duduk(R,keys=[(('9f',0),dict(lean=8),.6)])],z=(1.12,1.18))
shot(('9g',-.12),'k_dimc',[duduk(D,geleng=('9g',.0))],z=(1.10,1.17))
shot(('9g$',.25),'k_wide2',[dict(duduk(G),berdiri=('9g$',.5)),duduk(D),duduk(R),duduk(A)]+TAMU,z=(1.06,1.10))
shot(('9g$',1.75),'k_jendela',z=(1.02,1.12))
shot(('9h',-.2),'k_jendg',[stand(G,-.58,2.15,1,lihat=.55,jaket=1)],z=(1.05,1.12))
shot(('9i',-.1),'k_andre',[duduk(A,lihat=-.6)],z=(1.08,1.12))
shot(('9j',-.1),'k_raka',[duduk(R)],z=(1.10,1.13))
shot(('9k',-.1),'k_ra',[duduk(R,lihat=.4),duduk(A,lihat=-.6)],z=(1.08,1.11))
shot(('9l',-.55),'k_jendg',[stand(G,-.58,2.15,1,lihat=.6,jaket=1,ex=[(('9k$',.1),'t_senyum' if 0 else 't_lega'),(('9l',.6),'t_tajam')])],z=(1.10,1.22))
shot(('9l:besok',-.1),'k_jendela',[dict(ch=G,pos=(-.75,2.05),d=1,mode='depan',seed=4,punggung=1,jaket=1,lihat=.3)],z=(1.04,1.10))
shot(('9l:siapa',-.1),'k_jendg',[stand(G,-.58,2.15,1,lihat=.35,jaket=1,ex='t_tajam')],z=(1.22,1.34))
shot(('9l$',.15),'k_wide',[duduk(D,lihat=-.5),duduk(R),duduk(A)]+TAMU,z=(1.16,1.0))
shot(('9m',-.55),'p_gen',layar=LY.anon,z=(1.14,1.42),tangan=1,getar=[('9m',-.5)])
shot(('9m$',.55),'hitam')
for s in S:
    for c in s['cast'] or []:
        if s['view']=='k_ra':c['pos']=(-.31,.93) if c['ch']==R else (.36,.93)
        if s['view']=='k_andre':c['pos']=(.37,.93)
        w_=AK.dasar(c['ch']);v_=s['view']
        if v_ in('k_wide','k_duo','r_lebar') and abs(c['pos'][0])>.9 and abs(c['pos'][0])<1 and c['pos'][1]<.5:c['pos']=((1 if c['pos'][0]>0 else -1)*{'k_wide':.80,'k_duo':.72,'r_lebar':.70}[v_],c['pos'][1])
        if v_=='k_wide2' and w_ in('dimas','raka','andre'):c['pos']={'dimas':(1.0,-.10),'raka':(-.60,.95),'andre':(.10,.95)}[w_]
for s in S:   # close-up: geser tokoh ke tengah bingkai (kursi di luar bingkai)
    if s['view'] in('k_genc','k_dimc') and s['cast']:s['cast'][0]['pos']=(-.78,-.02) if s['view']=='k_genc' else (.80,-.02)
if os.environ.get('RGDESAIN')=='baru':
    GANTI={'fr_clara_d':'pw_clara','fr_clara':'pw_clara_gaun','fr_teman':'pw_nadya','fr_teman_d':'pw_nadya','fr_w2':'pw_viola'}
    for s in S:
        tamu='pw_salma' if s['view'].startswith('k_') else 'pw_keisha' if s['view']=='r_lebar' and s['t0']<300 else 'pw_nadya'   # tamu kafe/restoran bukan teman Clara
        for c in s['cast'] or []:c['ch']=tamu if c['ch'] in('fr_teman','fr_teman_d') else GANTI.get(c['ch'],c['ch'])
S.sort(key=lambda s:s['t0'])
for s in S:s['t0']=round(s['t0']*30)/30
for i,s in enumerate(S):s['i']=i;s['t1']=S[i+1]['t0'] if i+1<len(S) else TOTAL
# =================================================================== PENGGAMBAR
POSISI={'genesis':(-.93,-.02),'dimas':(.93,-.02),'raka':(-.42,.93),'andre':(.46,.93),'clara':(-.93,0)}
class Cx:pass
@lru_cache(maxsize=2)
def pelat(v):
    d=F.PLATES/v;return plate(v),json.load(open(d/'cam.json'))
def arah(c,cast,t):
    """tatapan -1..1 ke lawan bicara (dirata-rata 0,35 dtk)"""
    if c.get('geleng'):
        a=T(*c['geleng']);u=(t-a)/1.5
        if 0<u<1:return -.55+.42*math.sin(u*4*math.pi)*math.sin(math.pi*u)
    if c.get('tatap'):
        v=c.get('lihat0',0)
        for a,x in c['tatap']:v=v+(x-v)*sm((t-T(*a))/.5)
        return v
    if c.get('lihat') is not None:return c['lihat']
    w=AK.dasar(c['ch']);px={AK.dasar(q['ch']):q['pos'][0] for q in cast};me=c['pos'][0];s=0
    for i in range(6):
        b=AK.aktif(t-.07*i-(AK.zlib.crc32(w.encode())%20)/100);tg=None
        if b:
            sp=AK.NAMA.get(b['who']);tg=(AK.ALAMAT.get(b['id'],'').lower() or AK.LAWAN.get(w)) if sp==w else sp
        x=px.get(tg,POSISI.get(tg)[0] if tg in POSISI else None);s+=clamp((x-me)/1.1,-.85,.85) if x is not None else .3*c['d']
    return s/6
def tutup_lubang(rgb,a,ppu):
    """kilap yang digambar semi-transparan tidak boleh melubangi rambut/kepala"""
    n=max(3,int(ppu*3.2)|1);h=int(min(a.shape[0],ppu*34));A=a[:h];o=(A>.985).astype(np.uint8);c=cv2.morphologyEx(cv2.copyMakeBorder(o,n,n,n,n,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)))[n:-n,n:-n];c=cv2.erode(c,np.ones((3,3),np.uint8));m=(c>0)&(A<.985)
    if m.any():
        k=max(1.5,ppu*1.6);f=cv2.GaussianBlur(rgb[:h]*o[...,None],(0,0),k)/np.maximum(cv2.GaussianBlur(o.astype(np.float32),(0,0),k),1e-3)[...,None];rgb=rgb.copy();a=a.copy();x=A[...,None];rgb[:h]=np.where(m[...,None],rgb[:h]*x*.6+f*(1-x*.6),rgb[:h]);a[:h][m]=1
    return rgb,a
_SP={}
def _spr(ch,p,ppu,Lk,vol):
    k=(ch,repr(p),ppu,Lk)
    if k not in _SP:
        while _SP and sum(v[0].nbytes for v in _SP.values())>2.2e8:_SP.pop(next(iter(_SP)))
        _SP[k]=_spr0(ch,p,ppu,Lk,vol)
    return _SP[k]
def _spr0(ch,p,ppu,Lk,vol):
    L=dict(Lk);im,(hx,hy)=draw_character(p,ch,px_per_unit=ppu,ss=2,quality=F.Q);bb=im.getchannel('A').getbbox();ar=np.asarray(im.crop(bb),np.float32)/255;rgb,a=tutup_lubang(ar[...,:3],ar[...,3],ppu);key,amb,kd,rim=light_of(L);rgb=relight(rgb,a,key,amb,kd,rim,vol);pr=np.dstack([rgb*a[...,None],a]);return pr,hx-bb[0],hy-bb[1]
def bulat(p):
    from dataclasses import fields;kv={}
    for f in fields(p):
        v=getattr(p,f.name)
        if f.name in('mouth_open','mouth_shape','eye_open') and isinstance(v,float):v=round(round(v/.09)*.09,2) if f.name!='mouth_shape' else round(round(v/.2)*.2,1)
        elif f.name in('look','look_y','expr_k') and isinstance(v,float):v=round(round(v/.04)*.04,2)
        elif isinstance(v,float):v=round(v,1)
        elif isinstance(v,tuple) and v and isinstance(v[0],(int,float)):v=tuple(round(float(x),1) for x in v)
        kv[f.name]=v
    return type(p)(**kv)
def tempel(cx,pr,ax,ay,X,Y,k,Z,blur=0,gelap=1.0,al=1.0,soft=.10):
    """tempel sprite premultiplied: jangkar (ax,ay) -> (X,Y) subpiksel, skala k, oklusi kedalaman"""
    h,w=pr.shape[:2];pad=int(blur*2.5)+3;x0=int(max(0,X-ax*k-pad));x1=int(min(F.W,X+(w-ax)*k+pad));y0=int(max(0,Y-ay*k-pad));y1=int(min(F.H,Y+(h-ay)*k+pad))
    if x1-x0<2 or y1-y0<2:return
    o=cv2.warpAffine(pr,np.float32([[k,0,X-ax*k-x0],[0,k,Y-ay*k-y0]]),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR if k>.6 else cv2.INTER_AREA)
    if blur>.4:o=cv2.GaussianBlur(o,(0,0),blur)
    if o.ndim==2:o=np.dstack([np.zeros((*o.shape,3),np.float32),o])
    m=al
    if Z is not None:zb=1/np.maximum(cx.inv[y0:y1,x0:x1],1e-4);m=np.clip((zb-(Z-soft-.14))/soft,0,1)[...,None]*al
    R_=cx.d[y0:y1,x0:x1];R_[:]=R_*(1-o[...,3:]*m)+o[...,:3]*gelap*m
def coc(cx,Z):
    c=cx.cj
    zf=c.get('fokus',2);N_=cx.fs;f=cx.lens/1000.;return f/N_*f/max(zf-f,.1)*abs(Z-zf)/Z*1000/36*1920*cx.zoom*F.W/1080*.30
def bola(cx,x,y,r,Z=None):
    """bola tangan khas (2.5D) dengan rim emas & kilap"""
    n=int(r*2.6);pr=np.zeros((n,n,4),np.float32);Y,X=np.mgrid[0:n,0:n].astype(np.float32);q=np.hypot(X-n/2,Y-n/2)/r;a=np.clip((1-q)*r,0,1);c=np.zeros((n,n,3),np.float32)+.030;ed=np.clip((q-.86)/.14,0,1)*np.clip((-(Y-n/2)/r+.6),0,1);c+=ed[...,None]*np.array([.75,.55,.26]);hl=np.exp(-(((X-n/2+r*.34)/(r*.22))**2+((Y-n/2+r*.42)/(r*.14))**2));c+=hl[...,None]*.42;pr[...,:3]=c*a[...,None];pr[...,3]=a;tempel(cx,pr,n/2,n/2,x,y,1,Z)
def jempol(cx,x0,y0,x1,y1,r):
    x,y=min(x0,x1)-r*2,min(y0,y1)-r*2;w,h=int(abs(x1-x0)+r*4),int(abs(y1-y0)+r*4);s=8;L=np.zeros((h,w),np.uint8);cv2.line(L,(int((x0-x)*s),int((y0-y)*s)),(int((x1-x)*s),int((y1-y)*s)),255,int(r*2),cv2.LINE_AA,3);a=L.astype(np.float32)/255;I=np.zeros((h,w),np.uint8);cv2.line(I,(int((x0-x)*s),int((y0-y)*s)),(int((x1-x)*s),int((y1-y)*s)),255,int(r*1.62),cv2.LINE_AA,3);i=cv2.GaussianBlur(I.astype(np.float32)/255,(0,0),r*.12);c=np.array([.70,.52,.26],np.float32)*(1-i[...,None])*.8+.030*i[...,None];tempel(cx,np.dstack([c*a[...,None],a]),0,0,x,y,1,None)
@lru_cache(maxsize=4)
def png(n):
    a=cv2.imread(f'{W_}/out/{n}.png',-1).astype(np.float32)/255;b=a[...,2::-1]*a[...,3:];return np.dstack([b,a[...,3]])
def gelas(cx,x,y,u,isi,mir,Z):
    w,h=int(7.2*u),int(13*u);n=int(h*1.8);L=Image.new('RGBA',(n,n),(0,0,0,0));d=ImageDraw.Draw(L);x0,y0=(n-w)/2,(n-h)/2;d.rounded_rectangle((x0,y0,x0+w,y0+h),int(w*.14),fill=(205,220,230,58),outline=(235,244,250,190),width=max(1,int(u*.45)));t=y0+h*(1-isi*.86);d.rounded_rectangle((x0+u*.6,t,x0+w-u*.6,y0+h-u*.7),int(w*.10),fill=(150,190,215,115));d.ellipse((x0+u*.6,t-u*.7,x0+w-u*.6,t+u*.7),fill=(205,230,245,150));d.line((x0+w*.22,y0+h*.1,x0+w*.22,y0+h*.85),fill=(255,255,255,150),width=max(1,int(u*.6)));L=L.rotate(mir,Image.BICUBIC);a=np.asarray(L,np.float32)/255;tempel(cx,np.dstack([a[...,:3]*a[...,3:],a[...,3]]),n/2,n/2,x,y,1,Z)
def aktor(cx,c,cast,t,L,sb=.42):
    from dataclasses import replace
    ch=c['ch'];pos=c['pos'];mode=c['mode'];awal=c.get('awal',0);keys=list(c.get('keys') or []);tangan=None
    if c.get('jalur'):
        q=[(T(*a),x,y) for a,x,y in c['jalur']];ts=[e[0] for e in q];pos=(float(np.interp(t,ts,[e[1] for e in q])),float(np.interp(t,ts,[e[2] for e in q])))
        if c.get('henti') and t>T(*c['henti']):mode='depan'
        elif t<ts[0]:return
    if c.get('minum'):
        a=T(*c['minum']);keys=[(0,dict(hand_R=(17,-18)),0),(a-.45,dict(hand_R=(15,-19.5)),.4),(a,dict(hand_R=(5.5,-27.6),head_tilt=-7),.55),(a+1.75,dict(hand_R=(15,-19.5),head_tilt=3),.55),(a+2.4,dict(hand_R=(16.5,-15.6)),.4)]
    if c.get('berdiri'):
        a=T(*c['berdiri']);keys+=[(0,dict(root_dy=18,leg_L=(86,-88),leg_R=(80,-84)),0),(a,dict(lean=14,hand_L=(15,-13),hand_R=(20,-13)),.35),(a+.3,dict(root_dy=0,leg_L=(4,-2),leg_R=(-3,2),lean=0,hand_L=(3,0),hand_R=(7,1)),.65)]
    if c.get('tunjuk'):keys+=[(('8a',-.7),dict(hand_R=(24,-19),lean=8),.35)]
    p=AK.pose(ch,c['d'],mode,t,keys,c.get('ex'),arah({**c,'pos':pos},cast,t),c.get('seed',3),c.get('propR'),c.get('propL'),None,c.get('diam'),True,c.get('ges',True),T(*awal) if isinstance(awal,tuple) else awal)
    if c.get('henti') and mode=='depan':
        u=sm((t-T(*c['henti']))/.3)
        if u<1:w=AK.pose(ch,c['d'],'jalan',t,[],c.get('ex'),arah(c,cast,t),c.get('seed',3),awal=T(*awal) if isinstance(awal,tuple) else awal);p=replace(p,lean=w.lean*(1-u)+p.lean*u) if u>.5 else w
    if c.get('napas'):k=c['napas']*math.sin(t*7.5);p=replace(p,shrug_L=p.shrug_L-k*.8,shrug_R=p.shrug_R-k*.8,lean=p.lean+k*.4)
    if c.get('punggung'):p=replace(p,view='back')
    if c.get('jaket'):p=replace(p,hand_L=(-8,-13.5),bend_L=-1)
    if c.get('bisik'):
        a=T(*c['bisik'][:2]);u=(t-a)/c['bisik'][2]
        if 0<u<1:p=replace(p,mouth_open=.30*abs(math.sin(u*13)),mouth_shape=.6*math.sin(u*9))
    X,Y,Z=world(cx.pl,(pos[0],pos[1],c.get('z',0)));dz=Z-cx.cam.tz;ZO=Z-(.42 if cx.v[:2]=='s_' or cx.v in('m_dpn','m_dpnc') else 0)
    if dz<.2:return
    fx,fy,_=cx.cam.out(X,Y,Z);ux,uy,_=cx.cam.out(*world(cx.pl,(pos[0],pos[1],c.get('z',0)+1)));ppu=(fy-uy)*1.78*c.get('hgt',1)/BODY;pq=round(ppu*1.04*2)/2 or .5
    pq=min(max(pq,.6),12.5)
    if (mode=='jalan' or c.get('henti')) and abs(p.root_dx)>1e-6:p=_shift_walk(p,p.root_dx)
    pr,hx,hy=_spr(ch,bulat(p),pq,tuple(sorted(L.items())),.9);k=ppu/pq;fy_=foot_y(ch)*pq;blur=coc(cx,Z)
    if c.get('potong') is not None:   # duduk di jok: tubuh berakhir di dudukan
        yy=int(hy+(c['potong']+p.root_dy)*pq);pr=pr.copy();n=int(4*pq);pr[max(0,yy):]=0;q0=max(0,yy-n);pr[q0:yy]*=np.linspace(1,0,max(1,yy-q0),dtype=np.float32)[:,None,None]
    # bayangan kontak
    ww=ppu*30;e=np.zeros((int(ppu*7)+8,int(ww)+8),np.float32);cv2.ellipse(e,(e.shape[1]//2,e.shape[0]//2),(int(ww*.36),int(ppu*1.5)+1),0,0,360,1,-1);e=cv2.GaussianBlur(e,(0,0),ppu*1.1+1)
    if c.get('z',0)>-.2:tempel(cx,np.dstack([np.zeros((*e.shape,3),np.float32),e]),e.shape[1]/2,e.shape[0]/2,fx,fy,1,Z,al=sb*1.3,soft=.5)
    tempel(cx,pr,hx,hy+fy_,fx,fy,k,ZO,blur)
    # titik tangan di layar
    hip=(fx,fy-foot_y(ch)*ppu+(p.root_dy*0))
    H_=lambda h:(hip[0]+h[0]*ppu,hip[1]+(h[1]+p.root_dy)*ppu)
    if c.get('minum'):
        a=T(*c['minum']);u=t-a;isi=.92-.52*sm((u-.65)/1.0);g=(17 if c['d']>0 else -17);hx_,hy_=H_(p.hand_R);r_=(hip[0]-15*ppu,hip[1]+(-19.5+18)*ppu)
        if -.08<=u<=2.32:gx,gy=hx_-2.2*ppu,hy_-1.0*ppu
        else:gx,gy=r_[0]-2.2*ppu,r_[1]-1.0*ppu
        gelas(cx,gx,gy,ppu*.62,isi,-46*sm((u-.35)/.35)*(1-sm((u-1.7)/.35)),None);bola(cx,hx_,hy_,ppu*3.4)
    if c.get('tas'):
        h=H_(p.hand_L if c['tas']=='L' else p.hand_R);b=png('tas');s=ppu*25/b.shape[1];tempel(cx,b,b.shape[1]*.5,b.shape[0]*.07,h[0],h[1],s,None);bola(cx,h[0],h[1],ppu*3.1)
    if c.get('jaket'):
        h=H_((-8,-13.5));w=ppu*13;hh=ppu*24;n=Image.new('RGBA',(int(w*2),int(hh*1.5)),(0,0,0,0));d=ImageDraw.Draw(n);cx0=w;pts=[(cx0-w*.52,hh*.10),(cx0+w*.50,hh*.05),(cx0+w*.60,hh*.95),(cx0+w*.18,hh*1.06),(cx0-w*.15,hh*.98),(cx0-w*.60,hh*1.04)];d.polygon(pts,fill=(21,21,26,255))
        for q in(-.30,-.05,.22,.42):d.line((cx0+w*q,hh*.12,cx0+w*(q*1.15),hh*.96),fill=(42,42,50,255),width=max(1,int(ppu*.5)))
        d.line(pts[:2],fill=(150,118,60,255),width=max(1,int(ppu*.35)));d.line((pts[0],pts[5]),fill=(120,95,50,200),width=max(1,int(ppu*.3)));a=np.asarray(n,np.float32)/255;a=cv2.GaussianBlur(np.dstack([a[...,:3]*a[...,3:],a[...,3]]),(0,0),.8);tempel(cx,a,w,hh*.08,h[0],h[1],1,None,blur);bola(cx,h[0]+ppu*5.5,h[1]-ppu*.2,ppu*3.3)
def lalu_lintas(cx,t):
    """lampu kendaraan lewat di luar jendela"""
    lay=np.zeros((F.H//2,F.W//2,3),np.float32);z=1/np.maximum(cv2.resize(cx.inv,(F.W//2,F.H//2)),1e-4)
    for y0,v,off,col in((13.5,3.4,.4,(1,.86,.62)),(15,-2.9,5.2,(1,.20,.12)),(14.2,2.6,9.1,(.92,.95,1))):
        x=-13+((t+off)*abs(v))%26;x=x if v>0 else -x
        for dx in(-.62,.62):
            q=world(cx.pl,(x+dx,y0,.55))
            if q[2]-cx.cam.tz<1:continue
            a=cx.cam.out(*q);x_,y_,r=a[0]/2,a[1]/2,a[2]*.12/2;x0,x1,ya,yb=int(max(0,x_-r*4)),int(min(F.W//2,x_+r*4)),int(max(0,y_-r*4)),int(min(F.H//2,y_+r*4))
            if x1<=x0 or yb<=ya:continue
            X,Y=np.meshgrid(np.arange(x0,x1),np.arange(ya,yb));g=np.exp(-((X-x_)**2+(Y-y_)**2)/(r*r)).astype(np.float32)+.25*np.exp(-((X-x_)**2+(Y-y_)**2)/(r*r*5)).astype(np.float32);g*=(z[ya:yb,x0:x1]>q[2]-.5);lay[ya:yb,x0:x1]+=g[...,None]*np.array(col,np.float32)
    cx.d+=cv2.resize(cv2.GaussianBlur(lay,(0,0),1.6*F.W/1080),(F.W,F.H))
def luar_jalan(cx,t,view):
    """dunia bergerak di luar kaca mobil: bokeh melaju"""
    h,w=F.H//2,F.W//2;z=1/np.maximum(cv2.resize(cx.inv,(w,h)),1e-4);m=cv2.GaussianBlur(np.clip((z-12)/8,0,1).astype(np.float32),(0,0),1.5)
    if m.max()<.05:return
    lay=np.zeros((h,w,3),np.float32);r_=np.random.default_rng(9).random((46,6));v=.95 if view=='m_smp' else -.16;C_=[(1,.72,.38),(1,.86,.66),(1,.32,.22),(.55,.75,1),(1,.62,.3)]
    ys=np.where(m.max(1)>.4)[0];y0,y1=ys.min(),ys.max()
    for a,b,c,d_,e,f in r_:
        x=(a+t*v*(.5+b)*.55)%1.3-.15;y=y0+(y1-y0)*(.15+.7*c);rad=(6+16*d_)*F.W/1080;co=np.array(C_[int(e*5)%5],np.float32);cv2.circle(lay,(int(x*w*8),int(y*8)),int(rad*8),tuple(float(q) for q in co*(.18+.32*f)),-1,cv2.LINE_AA,3)
    lay=cv2.GaussianBlur(lay,(0,0),1.8*F.W/1080 if view!='m_smp' else 3);M_=cv2.resize(m,(F.W,F.H))[...,None];cx.d[:]=cx.d*(1-M_*.80)+cv2.resize(lay,(F.W,F.H))*M_
def sapu(cx,t,k):
    """lampu jalan menyapu kabin"""
    u=(t%1.55)/1.55;X=np.linspace(0,1,F.W,dtype=np.float32)[None,:];Y=np.linspace(0,1,F.H,dtype=np.float32)[:,None];g=np.exp(-((X+.25*Y-(1.7-2.4*u))/.26)**2)*math.sin(math.pi*u);cx.d[:]=cx.d*(1+g[...,None]*np.array([.95,.62,.30],np.float32)*k)+g[...,None]*np.array([.030,.019,.008],np.float32)*k
def pasang_layar(cx,im,t):
    pts=cx.cj['layar'];q=np.float32([cx.P(p)[:2] for p in pts]);a=np.asarray(im,np.float32)/255;h,w=a.shape[:2];src=np.float32([[0,0],[w,0],[w,h],[0,h]]);
    wd=np.linalg.norm(q[1]-q[0]);s=w/wd
    if s>1.4:a=cv2.GaussianBlur(a,(0,0),.42*s)
    M=cv2.getPerspectiveTransform(src,q);R_=cv2.warpPerspective(a,M,(F.W,F.H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);d=cx.d;key=d[...,1]-np.maximum(d[...,0],d[...,2]);x0,y0=np.maximum(q.min(0).astype(int)-14,0);x1,y1=np.minimum(q.max(0).astype(int)+14,[F.W,F.H]);k=np.zeros_like(key);ref=np.percentile(key[max(y0,0):y1,max(x0,0):x1],70);k[y0:y1,x0:x1]=np.clip(key[y0:y1,x0:x1]/max(ref,.05)*1.12-.06,0,1);k=k[...,None]
    d[...,1]=np.where(key>.02,np.minimum(d[...,1],np.maximum(d[...,0],d[...,2])*1.02+.01),d[...,1]);cx.d[:]=d*(1-k)+(R_*.94+.006)*k;return q
def uap(cx,pos,t):
    p=cx.P(pos);m=p[2];lay=np.zeros((F.H,F.W),np.float32)
    for i in range(16):
        a=((t*.30+i/16)%1);x=p[0]+m*(.012*math.sin(a*6+i*1.9+t*.8)+.02*a*math.sin(i*2.3));y=p[1]-m*.24*a;cv2.circle(lay,(int(x*8),int(y*8)),int(m*(.007+.02*a)*8),float(.5*math.sin(math.pi*a)**1.2),-1,cv2.LINE_AA,3)
    lay=cv2.GaussianBlur(lay,(0,0),max(1.5,m*.010))*.34;cx.d+=lay[...,None]*np.array((1,.93,.84),np.float32)*(1-cx.d)
@lru_cache(maxsize=6)
def _seq(n,i):return cv2.imread(f'{SQ}/{n}/{i:04d}.png')[:,:,:3]
@lru_cache(maxsize=4)
def _alir(n,a,b):
    A,B_=[cv2.cvtColor(_seq(n,k),cv2.COLOR_BGR2GRAY) for k in(a,b)];D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);return D.calc(A,B_,None),D.calc(B_,A,None)
@lru_cache(maxsize=8)
def _ada(n):return sorted(int(x[:4]) for x in os.listdir(f'{SQ}/{n}') if x.endswith('.png'))
def seqf(n,u):
    """urutan 3D; frame ganjil diinterpolasi dengan aliran optik dua arah"""
    N=_ada(n);i=min(max(N),max(0,int(round(u*30))))
    if i in N:im=_seq(n,i).astype(np.float32)
    else:
        a=max(k for k in N if k<i);b=min(k for k in N if k>i);t=(i-a)/(b-a);fa,fb=_alir(n,a,b);h,w=fa.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));A=cv2.remap(_seq(n,a),X-t*fa[...,0],Y-t*fa[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);B_=cv2.remap(_seq(n,b),X-(1-t)*fb[...,0],Y-(1-t)*fb[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);im=A*(1-t)+B_*t
    im=cv2.resize(im[:,:,::-1]/255,(F.W,F.H),interpolation=cv2.INTER_CUBIC)
    return np.clip(im+(im-cv2.GaussianBlur(im,(0,0),1.6*F.W/1080))*.45,0,1)
def catur(u):
    """bidak kuda diangkat, dipindah, diletakkan (urutan 3D)"""
    return seqf('catur',u)
def gambar(s,t):
    o=s['o'];v=s['view'];u=(t-s['t0'])/max(.1,s['t1']-s['t0']);cx=Cx();cx.t=t;cx.v=v;fi=int(round(t*30))
    if v=='hitam':
        d=np.zeros((F.H,F.W,3),np.float32);dust(d,t,46,11,(1,.78,.42),.5,up=.002);return d
    if v in('j1','j2','j3'):
        d=np.clip(seqf(v,t-s['t0']),0,1).copy();cx.d=d
    else:
        view=v
        if v=='pintu':a=t-T('2a',-.35);view='k_pintu0' if a<.03 else 'k_pintu1' if a<.13 else 'k_pintu2'
        if v=='pintu2':view='k_pintu2' if t<T('3a',1.7) else 'k_pintu1' if t<T('3a',1.95) else 'k_pintu0'
        pv='k_catur' if v=='catur' else view
        pl,cj=pelat(pv);from_=VW[pv];cx.cj=cj;cx.lens,cx.fs=from_[4],from_[5];z=o.get('z',(1.0,1.06));e=u*.55+sm(u)*.45;z=tuple(q*(1.72 if v=='p_meja' else 1.42 if v[:2]=='p_' else 1.10 if v=='m_pov' else 1) for q in z);cx.zoom=z[0]+(z[1]-z[0])*e
        tz=0 if v[:2] in('p_','x_') or v=='m_pov' else cj['fokus']*(1-1/cx.zoom)*.5;gt=0
        for g in o.get('getar',[]):
            q=t-T(*g)
            if 0<q<.42:gt+=math.sin(q*150)*.0016*(1-q/.42)
        zz=cx.zoom*(1-tz/cj['fokus']);cam=Cam(pl[2],tz=float(tz),zoom=float(max(zz,.93)),sx=gt+o.get('sx',.13 if v=='m_pov' else 0),ty=0);cx.cam=cam;cx.pl=pl
        if v=='catur':   # urutan sudah berupa gambar penuh; kedalaman tetap
            im=catur(t-s['t0']);pl=(cv2.resize(im,(pl[0].shape[1],pl[0].shape[0])),)+pl[1:]
        d,inv=warp(pl,cam);cx.d,cx.inv=d.copy(),inv;cx.P=lambda p:cx.cam.out(*world(cx.pl,p))
        if view.startswith(('k_w','k_g','k_d','k_r','k_a','k_j','n_x')):lalu_lintas(cx,t)
        if view.startswith('m_'):luar_jalan(cx,t,view)
        L=o.get('L',WARM);cast=s['cast'] or [];L_={k:(tuple(q) if isinstance(q,(list,tuple)) else q) for k,q in L.items()}
        for c in sorted(cast,key=lambda c:-world(pl,(*(c['pos']),0))[2]):aktor(cx,c,cast,t,L_)
        if o.get('layar'):
            q=pasang_layar(cx,o['layar'](t),t);wd=np.linalg.norm(q[1]-q[0]);tg=o.get('tangan')
            if tg==1:
                br=q[2];bl=q[3];sw=0
                bola(cx,br[0]+wd*.17,br[1]-wd*.10,wd*.25);jempol(cx,br[0]+wd*.10,br[1]-wd*.22,br[0]-wd*.10,br[1]-wd*.52,wd*.085)
        if v=='catur':
            import plat_view as PV;q=cx.P(PV.tangan_kuda(t-s['t0']));bola(cx,q[0]-q[2]*.012,q[1],q[2]*.036)
        if o.get('tangan')==2:bola(cx,F.W*(.86-.10*sm(u*1.5)),F.H*(.60-.03*sm(u*1.5)),F.W*.105)
        if o.get('ketuk'):
            a=T(*o['ketuk']);k=(t-a)/.22
            if -2.2<k<3:q=[cx.P(p)[:2] for p in cj['layar']];tx,ty=(np.array(q[2])*.5+np.array(q[3])*.5)*.80+(np.array(q[0])*.5+np.array(q[1])*.5)*.20;r=F.W*.085;y=ty+r*.95+(1-math.exp(-max(0,abs(k)-.3)**2))*F.H*.16;jempol(cx,tx+r*.5,y+r*.2,tx,y-r*.95,r*.26);bola(cx,tx+r*.75,y+r*.55,r)
        if o.get('sapu'):sapu(cx,t,o['sapu'])
        for p in o.get('uap',[]):uap(cx,p,t)
        if o.get('sembur'):
            a=t-T(*o['sembur'])
            if 0<a<.7:
                rr=np.random.default_rng(3).random((34,4));A0=[c for c in cast if c['ch']==A][0];q=cx.P((A0['pos'][0]-.12,A0['pos'][1],1.13))
                for i,(b,c_,e_,f_) in enumerate(rr):x=q[0]-(60+420*b)*a*F.W/1080*1.4;y=q[1]+(-150+300*c_)*a*F.W/1080+900*a*a*F.W/1080;cv2.circle(cx.d,(int(x),int(y)),max(1,int((2+4*e_)*F.W/1080*(1-a))),(.80,.62,.45),-1,cv2.LINE_AA)
    d=cx.d
    if o.get('hujan'):rain(d,t,120,.34)
    if v[0] in 'kr' or v=='catur':dust(d,t,26,s['i'],(1,.84,.6),.32)
    kl=o.get('kilas')
    d=grade(d,t,sat=.88 if kl else 1.06,warm=.025 if kl else .0,con=1.02 if kl else 1.07,lift=.018 if kl else 0,fi=fi,ev=1.75 if v[:2]=='s_' else 1.35 if v=='p_mobil' else 1.32 if v[:2]=='l_' else 1.18 if v[0] in 'km' else 1.05 if not kl else 1.0)
    if o.get('kilat'):
        q=t-T(*o['kilat'])
        if 0<=q<.38:d=d+(1-d)*(math.exp(-q*11)*.92)
    # peralihan kilas balik: kilau lembut
    i=s['i'];pr=S[i-1] if i else None
    if pr is not None and bool(pr['o'].get('kilas'))!=bool(kl) or (pr is not None and kl and pr['o'].get('L') is not o.get('L') and v not in('c_cermin','j_mewah','x_uang','r_lebar') ):
        q=(t-s['t0'])/min(.55,.28*(s['t1']-s['t0']))
        if q<1:d=cv2.GaussianBlur(d,(0,0),1+26*(1-q)**2*F.W/1080);d=d+(np.array([1,.95,.88],np.float32)-d)*(.62*(1-q)**2)
    return np.clip(d,0,1)
# ---------------------------------------------------------------- teks
@lru_cache(None)
def fo(n,s):return LY.F(n,max(8,int(s*F.W/1080)))
PESAN={'1a','1b','1c','9a','9c','9e','9m'}
@lru_cache(None)
def potongan(i):
    """subtitle per frasa (maks 2 baris ~26 huruf), waktu per kata"""
    b=B[i];ks=b['show'].split();import re as _r
    w=[x for x in b['w']];n=len(ks);tm=[];ns=lambda q:_r.sub(r'[^a-z]','',q.lower())
    # petakan kata tampil -> waktu ucap memakai posisi huruf kumulatif
    L1=[max(1,len(ns(q))) for q in ks];L2=[max(1,len(q[0])) for q in w];c1=np.cumsum([0]+L1)/sum(L1);c2=np.cumsum([0]+L2)/sum(L2);tw=[x[1] for x in w]+[b['e']];tm=[float(np.interp(c,c2,tw)) for c in c1]
    o=[];cur=[]
    for j,k in enumerate(ks):
        cur.append(j);tot=sum(len(ks[q])+1 for q in cur)
        if k[-1] in '.?!' and tot>8 or k[-1] in ',' and tot>22 or tot>38 or (tot>30 and n-j>3):o.append(cur);cur=[]
    if cur:
        if o and len(cur)==1 and sum(len(ks[q])+1 for q in o[-1])<34:o[-1]+=cur
        else:o.append(cur)
    return [([ks[q] for q in g],[tm[q] for q in g],tm[g[0]],tm[g[-1]+1]) for g in o]
def teks(im,s,t):
    d=ImageDraw.Draw(im);W,H=F.W,F.H;v=s['view'];o=s['o'];k=W/1080
    if v!='hitam':d.text((56*k,92*k),'RUANG GENESIS',font=fo('c',30),fill=(214,176,96))
    for i,b in B.items():
        if not b['t']-.08<=t<=b['e']+.28 or v=='hitam':continue
        if any(q is not b and b['t']<q['t']<=t+.08 for q in B.values()):continue      # hanya satu subtitle pada satu waktu
        if i in PESAN and (v.startswith('p_') or v=='m_pov'):continue
        P=potongan(i);g=[p for p in P if p[2]-.08<=t]
        if not g:continue
        g=g[-1]
        if t>g[3]+.30:continue
        ks,tm=g[0],g[1];f=fo('o',58);tw=[d.textlength(q+' ',font=f) for q in ks];tot=sum(tw);cut=len(ks)
        if tot>W*.80:cut=min(range(1,len(ks)),key=lambda c:abs(sum(tw[:c])-sum(tw[c:]))) if len(ks)>1 else 1
        for r,(a,z) in enumerate(((0,cut),(cut,len(ks)))):
            if a>=z:continue
            x=(W-sum(tw[a:z])+d.textlength(' ',font=f))/2;y=(1530+r*76-(38 if cut<len(ks) else 0))*k
            for j in range(a,z):akt=tm[j]-.03<=t<(tm[j+1] if j+1<len(tm) else g[3]+.05);d.text((x,y),ks[j],font=f,fill=(255,206,104) if akt else (255,255,255),stroke_width=max(1,int(5*k)),stroke_fill=(8,8,10));x+=tw[j]
    if o.get('judul'):
        s_,a,z=o['judul'];u=t-s['t0'];al=sm((u-a+.0)/.35)*(1-sm((u-z)/.35))
        if al>0:lay=Image.new('RGBA',im.size,(0,0,0,0));q=ImageDraw.Draw(lay);q.rectangle((56*k,236*k,62*k,(236+58)*k),fill=(214,176,96,int(255*al)));q.text((82*k,240*k),s_,font=fo('o',44),fill=(246,240,228,int(255*al)),stroke_width=int(3*k),stroke_fill=(0,0,0,int(170*al)));im.paste(lay,(0,0),lay)
    if o.get('judulfilm'):
        u=t-s['t0'];al=sm((u-.5)/.6)*(1-sm((u-(s['t1']-s['t0'])+.35)/.3))
        if al>0:
            lay=Image.new('RGBA',im.size,(0,0,0,0));q=ImageDraw.Draw(lay)
            for y,s_,f,c in((560,'THE FAKE RICH',fo('c',112),(232,192,108)),(720,'EPISODE 1',fo('o',46),(246,240,228)),(782,'CANTIK DI STORY, MISKIN DI REALITA',fo('o',46),(246,240,228))):q.text((W/2,y*k),s_,font=f,fill=(*c,int(255*al)),anchor='mm',stroke_width=int(4*k),stroke_fill=(0,0,0,int(200*al)))
            q.line((W/2-240*k*al,650*k,W/2+240*k*al,650*k),fill=(214,176,96,int(255*al)),width=max(1,int(3*k)));im.paste(lay,(0,0),lay)
    if v=='hitam':
        a=s['t0'];b=B['9n'];e=sm((t-a-.2)/.5);q=ImageDraw.Draw(im)
        c=lambda col,al:tuple(int(x*max(0,min(1,al))) for x in col)
        ou=1-sm((t-b['e']-.55)/.45)
        q.text((W/2,560*k),'CANTIK DI STORY,',font=fo('c',78),fill=c((232,192,108),e*ou),anchor='mm');q.text((W/2,660*k),'BERANTAKAN DI REALITA.',font=fo('c',62),fill=c((232,192,108),e*ou),anchor='mm')
        ks=b['show'].split();P=potongan('9n');y=850
        for g in P:
            f=fo('m',44);tw=[q.textlength(w+' ',font=f) for w in g[0]];lines=[];cur=[];acc=0
            for j,w in enumerate(tw):
                if acc+w>W*.82 and cur:lines.append(cur);cur=[];acc=0
                cur.append(j);acc+=w
            lines.append(cur)
            for ln in lines:
                x=(W-sum(tw[j] for j in ln))/2
                for j in ln:q.text((x,y*k),g[0][j],font=f,fill=c((240,238,232),sm((t-g[1][j]+.05)/.15)*ou));x+=tw[j]
                y+=66
            y+=12
        e2=sm((t-b['e']-1.0)/.5)
        if e2>0:q.text((W/2,860*k),'BERSAMBUNG',font=fo('c',96),fill=c((232,192,108),e2),anchor='mm');q.text((W/2,980*k),'RUANG GENESIS',font=fo('c',44),fill=c((200,196,188),e2),anchor='mm');q.text((W/2,1780*k),'Kabin mobil: "Ford Focus Sedan" oleh BHP3D, CC BY 4.0 (dimodifikasi)',font=fo('m',24),fill=c((130,128,122),e2),anchor='mm')
    return im
import re as _re
from plat_view import VIEW
VW=VIEW
def cari(t):
    for s in reversed(S):
        if t>=s['t0']-1e-6:return s
    return S[0]
def frame(t):
    s=cari(t);a=gambar(s,t);im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8));return np.asarray(teks(im,s,t))
SIAP={'j1':76,'j2':62,'j3':126,'catur':79}
def rshot(s,out):
    p=f'{out}/s{s["i"]:03d}.mp4'
    f0,f1=round(s['t0']*30),round(s['t1']*30);n=f1-f0
    if n<=0:return p
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{F.W}x{F.H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',p+'.tmp.mp4'],stdin=subprocess.PIPE)
    import gc
    for f in range(f0,f1):
        q.stdin.write(frame(f/30).tobytes())
        if f%6==0:gc.collect()
    q.stdin.close();q.wait();os.replace(p+'.tmp.mp4',p);return p
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--prev',action='store_true');ap.add_argument('--kontak',type=int);ap.add_argument('--shot');ap.add_argument('--at');ap.add_argument('--bagian');ap.add_argument('--out',default=W_+'/video');ap.add_argument('--daftar',action='store_true');ap.add_argument('--titik',type=float,default=.55);a=ap.parse_args();F.setup(a.prev)
    if a.daftar:
        for s in S:print(s['i'],round(s['t0'],2),round(s['t1']-s['t0'],2),s['view'],[AK.dasar(c['ch']) for c in (s['cast'] or [])])
        print('jumlah',len(S),'terpanjang',max(s['t1']-s['t0'] for s in S))
    elif a.kontak or a.shot or a.at:
        ids=[int(x) for x in a.shot.split(',')] if a.shot else range(len(S));L_=[(s:=S[i],s['t0']+(s['t1']-s['t0'])*a.titik) for i in ids] if not a.at else [(cari(float(x)),float(x)) for x in a.at.split(',')];o=[]
        for s,t in L_:
            try:im=frame(t)
            except Exception as e:
                import traceback;tb=traceback.format_exc().splitlines();print(s['i'],s['view'],tb[-1],tb[-3]);im=np.zeros((F.H,F.W,3),np.uint8)
            im=im.copy();cv2.putText(im,f"{s['i']} {s['view']} {t:.1f}",(6,F.H-8),0,.55*F.W/540,(255,220,0),max(1,F.W//540));o.append(cv2.resize(im,(F.W//2,F.H//2),interpolation=cv2.INTER_AREA) if a.kontak else im)
        c=a.kontak or 4
        while len(o)%c:o.append(np.zeros_like(o[0]))
        cv2.imwrite(a.out+'.jpg',np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)])[:,:,::-1],[1,88])
    elif a.bagian:
        i,n=map(int,a.bagian.split('/'));os.makedirs(a.out,exist_ok=True)
        for s in S:
            p=f'{a.out}/s{s["i"]:03d}.mp4'
            if s['i']%n!=i-1 or os.path.exists(p):continue
            if s['view'] in SIAP and not os.path.exists(f"{SQ}/{s['view']}/{SIAP[s['view']]:04d}.png"):print('tunda',s['view']);continue
            rshot(s,a.out);print('ok',s['i'],s['view'],round(s['t1']-s['t0'],2),flush=True);jml=globals().get('jml',0)+1
            if jml>=4:break
