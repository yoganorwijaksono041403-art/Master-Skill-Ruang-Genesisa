"""Set 3D BLACKOUT. Properti PBR berskala nyata di dalam latar HDRI 8K, plus ruang penuh 3D (bursa, rapat, server, kantor, toko, dapur, kamar)."""
import bpy,math,random,sys,os
_h=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_h+'/../../film-the-fake-rich/engine')
import numpy as np
from mathutils import Vector as V,Matrix
from geo import *
from dasar import *
import dasar,mobil,set_kafe as K,set_lain as SL
teks=K.teks
TX=W+'/bo/tex/';FN=W+'/rg/RG/assets/fonts/'
LY={}   # nama -> 4 sudut layar dunia
def hijau():return mat('hijau','#00ff00',.9,emit=1.0,spec=0)
def gmb(n,p,e=1.6):
    if n in bpy.data.materials:return bpy.data.materials[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;b=N['Principled BSDF'];t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p if '/' in p else TX+p,check_existing=True);m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    if e:m.node_tree.links.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=e
    b.inputs['Roughness'].default_value=.35;return m
def bidang(c,w,h,rz=0,rx=0,m=None,nama=None):
    """bidang tegak menghadap -Y (rz memutar), titik tengah c; nama -> layar hidup (kunci hijau)"""
    M=Matrix.Translation(V(c))@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(rx),4,'X');P=[M@V(q) for q in((-w/2,0,h/2),(w/2,0,h/2),(w/2,0,-h/2),(-w/2,0,-h/2))]
    o=mesh('bidang',P,[(3,2,1,0)],m or hijau(),smooth=False);u=o.data.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=q
    if nama:LY[nama]=[list(map(float,p)) for p in P]
    if m is None:o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
    return o
def monitor(c,w=.56,rz=0,m=None,nama=None,kaki=True,tebal=.03):
    h=w*.585;r=link(bpy.data.objects.new('mon',None));hm=mat('plastikh','#0d0e11',.45)
    a=kotak('mb',(-w/2-.012,.004,-h/2-.014),(w/2+.012,tebal,h/2+.012),hm,.006);a.parent=r
    if kaki:
        b=kotak('mk',(-.03,.02,-h/2-.17),(.03,.045,-h/2+.06),hm,.004);b.parent=r;b=kotak('ma',(-.12,-.05,-h/2-.18),(.12,.12,-h/2-.168),hm,.004);b.parent=r
    r.location=c;r.rotation_euler=(0,0,math.radians(rz));bidang(V(c),w,h,rz,0,m,nama)
def meja(x0,x1,y0,y1,z,m,kaki=True):
    kotak('mj',(x0,y0,z-.035),(x1,y1,z),m,.006)
    if kaki:
        b=mat('besik','#1b1c20',.4,.8)
        for x in(x0+.06,x1-.06):
            for y in(y0+.06,y1-.06):kotak('k',(x-.02,y-.02,0),(x+.02,y+.02,z-.035),b)
def kursi(x,y,rz,c='#1a1b20',s=1):
    """kursi kantor beroda"""
    r=link(bpy.data.objects.new('kursi',None));k=mat('jok'+c,c,.75,fabric=True,bump=.3);b=mat('krom','#8d9097',.25,1);P=[]
    P.append(kotak('dd',(-.25,-.25,.43),(.25,.25,.51),k,.035));P.append(kotak('sd',(-.23,.22,.60),(.23,.29,1.12),k,.035));P.append(kotak('sg',(-.025,.24,.44),(.025,.28,.66),b,.004));P.append(silinder('tg',(0,0,.28),.028,.30,b,20))
    for i in range(5):a=i*2*math.pi/5;q=tube('kk',b,6);setp(q,[V((0,0,.12)),V((.30*math.cos(a),.30*math.sin(a),.06))],[.018,.013]);P.append(q);P.append(silinder('rd',(.30*math.cos(a),.30*math.sin(a),.03),.03,.03,mat('karet','#0b0b0c',.7),16))
    for sg in(-1,1):P.append(kotak('ar',(sg*.27-.025,-.12,.66),(sg*.27+.025,.18,.69),mat('plastikh','#0d0e11',.45),.008))
    for p in P:p.parent=r
    r.location=(x,y,0);r.rotation_euler=(0,0,math.radians(rz));r.scale=(s,)*3;return r
def tl(loc,to,p,s=1,c=(1,.95,.9)):return lampu(loc,to,p,s,c)
# ------------------------------------------------------------------ properti di latar HDRI
def meja_berita():
    d=mat('dsk','#0d1422',.12,coat=1);e=mat('grs','#2f8cff',emit=5);kotak('dt',(-1.15,.02,.96),(1.15,.62,1.0),mat('dskt','#dfe6ee',.10,coat=1),.01);kotak('db',(-1.05,.08,0),(1.05,.5,.96),d,.02);kotak('g1',(-1.05,.07,.80),(1.05,.078,.815),e,0);kotak('g2',(-1.05,.07,.12),(1.05,.078,.135),e,0)
    teks('KABAR DUNIA',(0,.065,.44),(math.pi/2,0,0),.23,mat('hrf','#dfe9f5',emit=1.4),.004,FN+'Oswald-Bold.ttf');tl((-1.6,-2.4,2.7),(0,.45,1.3),60,1);tl((1.8,-1.8,2.5),(0,.45,1.3),35,.8,(.85,.92,1))
def papan_kurs():
    kotak('pk',(-.72,.0,.98),(.72,.09,2.28),mat('pkb','#0c0d10',.35,.4),.015);bidang((0,-.006,1.63),1.34,1.20,nama='x_kurs');kotak('cn',(-1.8,-.25,0),(1.8,.30,.90),pbr('kn','oak_veneer_01',1.2,darken=.7),.01);kotak('cnt',(-1.85,-.32,.90),(1.85,.34,.94),mat('btu','#dcd9d2',.15,coat=.5),.006);aset('CashRegister_01',(-1.1,.0,.94),0,.62)
def gudang():
    for i,(x,y,z,s) in enumerate([(-1.15,.6,0,1.35),(-1.12,.62,.52,1.2),(-1.75,.9,0,1.5),(-1.7,.85,.56,1.2),(1.35,.9,0,1.5),(1.3,.88,.55,1.3),(1.95,.5,0,1.3),(-1.3,1.6,0,1.6)]):aset('cardboard_box_01',(x,y,z),i*37%25-12,s)
    aset('Barrel_01',(1.0,1.7,0),0,1);aset('barrel_03',(1.55,1.9,0),30,1);aset('hand_truck',(.95,.35,0),-30,1)
def bank():
    # muka kantor: panel batu, pintu kaca, papan nama
    st=pbr('btk','marble_01',.6,darken=.55,rough=.6);al=mat('alu','#a9adb3',.28,.9);y=.9;kotak('bt',(-4.2,y,2.75),(4.2,y+.35,4.3),mat('biruab','#0e2b4e',.35,coat=.4),.01)
    for a,b in((-4.2,-2.3),(2.3,4.2)):kotak('bs',(a,y,0),(b,y+.35,2.75),st,.005)
    for x in(-2.3,-1.15,0,1.15,2.3):kotak('ks',(x-.035,y+.05,0),(x+.035,y+.15,2.75),al,.004)
    kotak('kb',(-2.3,y+.05,2.2),(2.3,y+.15,2.27),al,.004);g=kotak('kc',(-2.3,y+.09,.02),(2.3,y+.10,2.75),K.kaca_mat(),0);g.visible_shadow=False
    kotak('dl',(-2.3,y+3.0,0),(2.3,y+3.1,2.8),mat('dlm','#c9c2b4',.7),0);kotak('lt',(-2.3,y+.2,0),(2.3,y+3,.01),mat('ltd','#8f8a80',.3),0);tl((0,y+1.6,2.7),(0,y+1.6,0),120,1.6);kotak('mjt',(-1.6,y+2.2,0),(1.6,y+2.7,1.1),pbr('kn','oak_veneer_01',1.2,darken=.7),.01)
    teks('BANK ARUNIKA',(0,y-.03,3.30),(math.pi/2,0,0),.62,mat('emasn','#ffd98a',emit=2.2),.03,FN+'Cinzel-Bold.ttf');teks('PELAYANAN DIHENTIKAN SEMENTARA',(0,y+.02,1.52),(math.pi/2,0,0),.115,mat('mrh','#d8231c',emit=.8),.002,FN+'Oswald-Bold.ttf');kotak('sp',(-1.0,y+.035,1.42),(1.0,y+.045,1.70),mat('sppt','#f2efe8',.7),0)
    for x in(-1.9,-1.0,1.0,1.9):silinder('tp',(x,.10,.48),.02,.96,al,16);silinder('ta',(x,.10,.01),.14,.02,al,32)
    for a,b in((-1.9,-1.0),(1.0,1.9)):q=tube('tl',mat('plt','#7a1420',.7),6);setp(q,[V((a,.10,.92)),V(((a+b)/2,.10,.78)),V((b,.10,.92))],[.018]*3)
    aset('potted_plant_01',(-2.9,.55,0),0,1.2);aset('potted_plant_01',(2.9,.55,0),80,1.2)
def atm():
    kotak('dd',(-2.6,.55,0),(2.6,.75,3.0),mat('biruab','#0e2b4e',.35,coat=.4),0);teks('ATM  BANK ARUNIKA',(0,.54,2.42),(math.pi/2,0,0),.24,mat('emasn','#ffd98a',emit=2.2),.01,FN+'Oswald-Bold.ttf')
    ab=mat('atmb','#c3c8cf',.35,.3,coat=.3);gl=mat('atmg','#22262e',.3)
    for i,x in enumerate((-1.1,0,1.1)):
        kotak('a1',(x-.33,.10,0),(x+.33,.56,.98),ab,.02);kotak('a2',(x-.33,.24,.98),(x+.33,.56,1.95),ab,.02);kotak('a3',(x-.27,.228,1.12),(x+.27,.245,1.62),gl,.006);bidang((x,.222,1.38),.44,.40,m=None if x==0 else gmb('gg','x0.png',1.2),nama='atm' if x==0 else None);kotak('a4',(x-.28,.02,.92),(x+.28,.26,.98),gl,.008)
        for r in range(4):
            for c in range(3):kotak('tb',(x-.16+c*.045,.06+r*.038,.98),(x-.13+c*.045,.09+r*.038,.988),mat('tbm','#d8dade',.4,.5),.003)
        kotak('sl',(x+.08,.05,.981),(x+.22,.08,.986),mat('hj','#28c66a',emit=1.5),0);kotak('a5',(x-.27,.22,1.70),(x+.27,.245,1.90),mat('emasn','#ffd98a',emit=2.2) if 0 else mat('biruab2','#17509a',.3,emit=.4),.004)
    tl((0,-1.0,2.8),(0,.3,1.2),50,1.5)
def ponsel():
    from arsip_rig3d import props as PR
    r=PR.ponsel('ponsel');r.location=(0,0,1.51);r.rotation_euler=(math.radians(70),0,0);bpy.context.view_layer.update();LY['ponsel']=[list(map(float,p)) for p in PR.sudut_layar(r.matrix_world)]
def logistik():
    t=pbr('mjl','wood_table_001',.9,darken=.8);meja(-1.05,.35,.20,.85,.74,t);monitor((-.62,.62,1.08),.56,-8);monitor((-.02,.62,1.08),.56,10,gmb('lg1','x1.png',1.4));LY.clear();bidang((-.62,.612,1.08),.56,.56*.585,-8,nama='logistik');kursi(-.50,-.20,180)
    kotak('kbd',(-.80,.32,.74),(-.38,.46,.757),mat('plastikh','#0d0e11',.45),.004);K.cangkir((.22,.35,.74),.4)
    for i,(x,y,z,s) in enumerate([(1.6,1.6,0,1.6),(1.55,1.62,.6,1.4),(1.6,1.6,1.1,1.2),(2.2,1.9,0,1.7),(-1.9,1.7,0,1.6),(-1.85,1.75,.6,1.4),(-2.4,2.2,0,1.8)]):aset('cardboard_box_01',(x,y,z),i*31%24-12,s)
    aset('industrial_storage_cart',(-1.7,.6,0),20,1)
def edc():
    kotak('cnt',(-1.6,-.28,.90),(1.6,.75,.94),mat('btu2','#3a3631',.22,coat=.5),.008);b=mat('edcb','#25282e',.4);r=[kotak('e1',(-.045,-.10,0),(.045,.09,.035),b,.012),kotak('e2',(-.04,.02,.035),(.04,.088,.05),b,.006)]
    e=link(bpy.data.objects.new('e',None));
    for q in r:q.parent=e
    for i in range(4):
        for c in range(3):q=kotak('t',(-.034+c*.024,-.088+i*.019,.035),(-.014+c*.024,-.074+i*.019,.040),mat('tbm2',['#d8dade','#d8dade','#d8dade'][c],.4),.002);q.parent=e
    e.location=(0,0,.98);e.rotation_euler=(math.radians(38),0,0);e.scale=(1.9,)*3;bpy.context.view_layer.update();M=e.matrix_world;P=[M@V(q) for q in((-.036,.085,.0525),(.036,.085,.0525),(.036,-.008,.0525),(-.036,-.008,.0525))]
    q=kotak('lyb',(-.04,-.012,.035),(.04,.09,.0515),b,.003);q.parent=e;o=mesh('ls',P,[(3,2,1,0)],hijau(),smooth=False);LY['edc']=[list(map(float,p)) for p in P]
    kotak('dk',(-.07,-.02,.94),(.07,.10,1.0),b,.01);k=kotak('krt',(-.043,-.027,0),(.043,.027,.0012),mat('krtb','#1c3f7a',.3,.3,coat=.6),0);k.location=(.22,-.08,.942);k.rotation_euler=(0,0,.4);aset('stationery_supplies',(-.42,.25,.94),0,1);aset('bananas',(.55,.35,.94),20,1)
def pompa(x,y,nama=None,ry=0):
    m=mat('pmp','#c9252b',.3,coat=.6);p=mat('pmpp','#e9e9ea',.35,coat=.4);g=mat('pmpg','#16181c',.4);kotak('p1',(x-.42,y-.26,.15),(x+.42,y+.26,1.05),p,.03);kotak('p2',(x-.42,y-.26,1.05),(x+.42,y+.26,1.95),m,.03);kotak('p3',(x-.34,y-.275,1.18),(x+.34,y-.258,1.72),g,.006);bidang((x,y-.28,1.45),.60,.46,m=None if nama else gmb('pl','x0.png',1.2),nama=nama);kotak('pi',(x-1.1,y-.5,0),(x+1.1,y+.5,.15),mat('btp','#8d8b86',.8),.02)
    for i,c in enumerate(('#1f8f4a','#e6b422','#2256b0')):
        q=kotak('nz',(x+.43,y-.18+i*.14,.95),(x+.50,y-.10+i*.14,1.20),mat('nz'+c,c,.4),.012);t=tube('sl',mat('karet','#0b0b0c',.7),6);setp(t,[V((x+.47,y-.14+i*.14,.95)),V((x+.62,y-.14+i*.14,.35)),V((x+.50,y-.14+i*.14,.55)),V((x+.44,y-.14+i*.14,1.9))],[.016]*4)
def spbu(malam=0):
    pompa(.75,1.0,'spbu');pompa(-3.0,1.2);kn=mat('knp','#e8e8ea',.4)
    for x in(-2.0,2.4):silinder('tg',(x,2.0,2.1),.13,4.2,kn,32)
    kotak('kn',(-6,-.6,4.2),(6,5.5,4.75),kn,.03);kotak('kl',(-6.02,-.64,4.36),(6.02,-.6,4.60),mat('lis','#c9252b',.4,emit=.6 if not malam else 1.6),0)
    for x in(-3,0,3):kotak('lp',(x-.5,.6,4.185),(x+.5,1.4,4.2),mat('lpk','#ffffff',emit=9 if malam else 3),0);lampu((x,1.0,4.1),(x,.5,0),150 if malam else 60,1,(1,.97,.92))
    a=mobil.buat('avanza',3 if malam else .4);a.location=(-1.25,.9,0);a.rotation_euler=(0,0,math.radians(12));b=mobil.buat('agya',3 if malam else .4);b.location=(-1.55,6.3,0);b.rotation_euler=(0,0,math.radians(6))
    if malam:c=mobil.buat('innova',3);c.location=(2.9,5.5,0);c.rotation_euler=(0,0,math.radians(8));kotak('lt',(-14,-6,-.02),(14,14,0),pbr('aspb','asphalt_02',.35,rough=.45,darken=.5),0)
    aset('korean_fire_extinguisher_01',(1.75,.7,.0),0,1)
def rs():
    aset('wheelchair_01',(-.95,.7,0),25,1);aset('medical_box',(1.25,.8,.88),10,1);kotak('tr',(.95,.55,.84),(1.65,1.05,.87),mat('trm','#b8bec6',.25,.9),.006)
    for x in(1.0,1.6):
        for y in(.6,1.0):silinder('tk',(x,y,.43),.013,.84,mat('trm','#b8bec6',.25,.9),16)
def rs2():
    b=mat('sprei','#8fb3c9',.8,fabric=True);kotak('kr',(-1.55,.55,.55),(.35,1.35,.72),mat('ksrr','#dfe6ea',.7),.05);kotak('sl',(-1.0,.50,.70),(.37,1.40,.79),b,.05);kotak('bn',(-1.5,.70,.72),(-1.12,1.2,.84),mat('ksrr','#dfe6ea',.7),.05);m=mat('trm','#b8bec6',.25,.9)
    for x in(-1.5,.3):
        for y in(.6,1.3):silinder('k',(x,y,.28),.02,.56,m,16)
    q=tube('pg',m,6);setp(q,[V((-1.3,.52,.72)),V((-1.3,.50,.98)),V((-.2,.50,.98)),V((-.2,.52,.72))],[.014]*4);silinder('iv',(-1.75,1.0,1.0),.012,2.0,m,16);kotak('ivb',(-1.82,.96,1.72),(-1.68,1.04,1.98),mat('ivm','#cfe3ee',.1,trans=.6),.02)
def otomotif():
    a=mobil.buat('innova',.3);a.location=(-.95,1.6,.0);a.rotation_euler=(0,0,math.radians(32));aset('metal_tool_chest' if 0 else 'industrial_storage_cart',(1.65,.6,0),-15,1);aset('metal_toolbox',(1.25,.1,0),30,1);aset('cardboard_box_01',(1.9,1.6,0),5,1.6);aset('hand_truck',(1.2,1.5,0),0,1)
def elektronik():
    t=mat('mjp','#cfd6da',.4);meja(-1.6,1.6,.15,.80,.86,t);b=mat('pcb','#12603a',.35,coat=.4)
    for i in range(9):
        x=-1.4+i*.35;q=kotak('pc',(x-.09,.32,.862),(x+.09,.56,.868),b,.002)
        for k in range(5):kotak('ic',(x-.07+.03*k,.36+.03*(k%3),.868),(x-.05+.03*k,.39+.03*(k%3),.876),mat('icm','#15161a',.4),.001)
    kotak('sb',(-1.7,.28,.845),(1.7,.60,.861),mat('sab','#22262b',.8),0);aset('desk_lamp_arm_01',(-1.35,.68,.86),0,1);aset('desk_lamp_arm_01',(.9,.68,.86),20,1);aset('plastic_crate_02',(1.25,.2,.0),0,1);kotak('gn',(-1.7,.78,1.9),(1.7,.80,2.5),mat('pmpg','#16181c',.4),.01);teks('LINI 3  —  BERHENTI',(0,.775,2.12),(math.pi/2,0,0),.24,mat('mrhe','#ff3b2f',emit=4),.002,FN+'Oswald-Bold.ttf')
def bandara():
    b=mat('pkb','#0c0d10',.35,.4);kotak('fd',(-1.25,1.1,2.10),(1.25,1.22,3.35),b,.015);bidang((0,1.09,2.72),2.36,1.16,nama='bandara')
    for x in(-1.0,1.0):silinder('g',(x,1.16,4.0),.02,1.4,mat('alu','#a9adb3',.28,.9),16)
    aset('vintage_suitcase',(-.95,-.1,0),25,1);kt=mat('kpr1','#22384f',.35,coat=.4)
    for x,y,c in((.95,.2,'#7a2430'),(1.2,.35,'#22384f')):kotak('kp',(x-.17,y-.12,.05),(x+.17,y+.12,.68),mat('kpr'+c,c,.4,coat=.3),.05);kotak('kh',(x-.09,y-.01,.68),(x+.09,y+.01,1.0),mat('alu','#a9adb3',.28,.9),.008)
def petikemas(x,y,z,c,p=6.06,rz=0,s=1):
    r=link(bpy.data.objects.new('ptk',None));m=pbr('ptk'+c,'box_profile_metal_sheet',.9,tint=c,darken=1.7,rough=.9);fr=mat('ptf'+c,c,.55,.3);w,h=2.44,2.59;P=[kotak('b',(-p/2+.05,-w/2+.03,.12),(p/2-.05,w/2-.03,h-.06),m,0)]
    for a in(-1,1):
        for b in(-1,1):P.append(kotak('t',(a*(p/2-.05)-.06,b*(w/2-.05)-.06,0),(a*(p/2-.05)+.06,b*(w/2-.05)+.06,h),fr,.01))
        for zz in(.06,h-.08):P.append(kotak('t',(-p/2,a*(w/2-.03)-.03,zz-.06),(p/2,a*(w/2-.03)+.03,zz+.06),fr,.008));P.append(kotak('t',(a*(p/2-.03)-.03,-w/2,zz-.06),(a*(p/2-.03)+.03,w/2,zz+.06),fr,.008))
    n=26
    for sg in(-1,1):
        for i in range(n):xx=-p/2+.2+(p-.4)*i/(n-1);P.append(kotak('u',(xx-.05,sg*(w/2-.01)-.02,.14),(xx+.05,sg*(w/2-.01)+.02,h-.1),m,0))
    for o in P:o.parent=r
    r.location=(x,y,z);r.rotation_euler=(0,0,math.radians(rz));return r
def kontainer():
    q=lampu((-4,-9,9),(0,3,1),3.2,.05,(1,.93,.84),'SUN')
    C=['#a8372a','#25527d','#c98a2a','#3d6b4a','#7d7f84','#8b2f3d'];h=2.60
    for k,(x,y,l) in enumerate([(-4.4,3.2,3),(2.6,4.2,4),(-5.0,6.6,5),(1.9,7.6,5),(8.8,5.6,4),(-11.5,6.4,4)]):
        for i in range(l):petikemas(x+(.05*(i%2)),y,i*h,C[(k*2+i)%6])
    aset('concrete_road_barrier_02',(-2.6,.3,0),0,1);aset('concrete_road_barrier_02',(2.9,.6,0),8,1)
def konstruksi():
    aset('concrete_road_barrier_02',(-1.9,1.0,0),5,1);aset('cement_bag',(1.5,.7,0),20,1);aset('cement_bag',(1.55,.75,.16),-10,1);aset('cement_bag',(1.9,1.1,0),60,1);aset('flood_lights',(-1.5,2.2,0),20,1);y=mat('rbr','#e3a81c',.5);kotak('pg',(-6,3.4,0),(6,3.45,1.9),pbr('sg','corrugated_iron_02',.8,tint='#5d86a6',darken=1.6),0);teks('PROYEK DIHENTIKAN',(0.2,3.38,1.05),(math.pi/2,0,0),.42,mat('pth','#f4f1e8',.7,emit=.5),.003,FN+'Oswald-Bold.ttf')
def tambang():
    aset('Barrel_01',(-1.6,1.3,0),0,1);aset('barrel_03',(-1.1,1.6,0),0,1);aset('portable_generator',(1.6,1.2,0),-25,1);aset('flood_lights',(2.1,2.4,0),-20,1)
    vs=[];fs=[];rd=random.Random(2);n=46;bt=pbr('btb','concrete_floor_worn_001',.8,tint='#2a2826',darken=.5,rough=1)
    for j in range(13):
        for i in range(n):a=i*2*math.pi/n;r=(1-j/12)**.8*2.1;vs.append(V((r*math.cos(a)*1.25,r*math.sin(a)*.8,1.5*(j/12)**1.15))+V((rd.uniform(-.09,.09),rd.uniform(-.09,.09),rd.uniform(-.05,.05))))
    for j in range(12):
        for i in range(n):k=(i+1)%n;fs.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    o=mesh('batubara',vs,fs,bt,smooth=False);o.location=(-3.0,5.2,0)
def peti():aset('wooden_crate_01' if 0 else 'cardboard_box_01',(1.15,1.0,0),10,1.7);aset('cardboard_box_01',(-1.2,1.2,0),-12,1.7);aset('metal_toolbox',(-1.2,1.2,.62),10,1)
def laptop():
    meja(-1.2,1.2,-.35,.60,.74,pbr('mjl2','oak_veneer_01',1.4,darken=.75));lp=mat('lap','#9a9ca2',.3,.9);kotak('lb',(-.17,-.14,.74),(.17,.10,.756),lp,.005);kotak('ky',(-.15,-.03,.756),(.15,.08,.758),mat('kyb','#17181b',.6),0)
    e=link(bpy.data.objects.new('e',None));q=kotak('ls',(-.17,0,0),(.17,.007,.222),lp,.004);q.parent=e;q=kotak('lb2',(-.166,-.0012,.004),(.166,0,.218),mat('plastikh','#0d0e11',.45),0);q.parent=e;e.location=(0,.105,.752);e.rotation_euler=(math.radians(-17),0,0);bpy.context.view_layer.update();M=e.matrix_world;P=[M@V(q) for q in((-.158,-.0022,.211),(.158,-.0022,.211),(.158,-.0022,.012),(-.158,-.0022,.012))];q=mesh('l',P,[(3,2,1,0)],hijau(),smooth=False);q.visible_diffuse=q.visible_glossy=False;LY['laptop']=[list(map(float,p)) for p in P]
    K.cangkir((.33,.02,.74),.35);aset('binder_notebook',(-.42,.05,.74),12,1)
def gerbang():
    b=mat('gbt','#3c4046',.55,.7);bt=pbr('tbk','concrete_wall_008',.5,darken=.8)
    for x in(-2.7,2.7):kotak('pl',(x-.32,.2,0),(x+.32,.85,2.9),bt,.02);kotak('pt',(x-.40,.12,2.9),(x+.40,.93,3.05),bt,.02)
    for a,c in((-2.38,-.03),(.03,2.38)):
        for z in(.12,1.25,2.35):kotak('h',(a,.48,z-.035),(c,.53,z+.035),b,.004)
        n=13
        for i in range(n+1):x=a+(c-a)*i/n;silinder('j',(x,.505,1.25),.016,2.35,b,12)
    for sg in(-1,1):kotak('dn',(sg*3.02 if sg>0 else -9,.35,0),(9 if sg>0 else -3.02,.60,2.5),bt,0)
    t=tube('rantai',mat('rt','#8a8d93',.35,1),6);setp(t,[V((-.12,.44,1.30)),V((.10,.42,1.18)),V((-.10,.42,1.10)),V((.12,.44,1.22)),V((-.12,.44,1.30))],[.018]*5);kotak('gb',(-.05,.38,1.0),(.05,.43,1.12),mat('kng','#b08a3a',.3,1),.01)
    kotak('pp',(-.95,.42,1.50),(.95,.45,2.10),mat('sppt','#f2efe8',.7),.004);teks('PABRIK DITUTUP',(0,.415,1.72),(math.pi/2,0,0),.27,mat('mrh','#d8231c',emit=.25),.002,FN+'Oswald-Bold.ttf')
def ruang_hrd():
    meja(-.62,.62,-.36,.42,.74,pbr('mjl2','oak_veneer_01',1.4,darken=.75));kursi(-.98,.06,90,'#2a2f3a');kursi(.98,.06,-90,'#15161a');SL.kertas((-.30,-.02,.742),-6,'x',[],w=.105,h=.148) if 0 else None
    o=bidang((-.30,-.02,.7425),.21,.297,0,-90,gmb('phk','phk.png',0));monitor((.40,.22,1.02),.42,60,gmb('p1','p1.png',1.0));aset('stationery_supplies',(.05,.28,.74),0,1);K.cangkir((.42,-.15,.74),.5);aset('potted_plant_01',(-1.75,1.6,0),0,1.2);aset('drawer_cabinet',(1.75,1.5,0),-10,1)
def koridor():
    for x in(-.72,.72):
        for k in range(2):aset('dining_chair_02',(x+(.5*k if x>0 else -.5*k),.75+.05*k,0),(-14 if x>0 else 14),.93)
    aset('cardboard_box_01',(1.55,.35,0),12,1.0);aset('potted_plant_02',(1.55,.35,.36),0,.55);aset('korean_fire_extinguisher_01',(2.0,1.5,0),0,1)
def rolling():
    kotak('dd',(-3.4,.9,0),(3.4,1.1,3.6),pbr('plt','painted_plaster_wall',.5,darken=.6),0);[kotak('bl',(a,.80,.02+k*.095),(b,.885,.02+k*.095+.088),pbr('shut'+str(n),'painted_metal_shutter' if os.path.exists(PH+'/tex/painted_metal_shutter/diff.jpg') else 'metal_plate',.7,tint=['#8fa3a8','#a39a86'][n],darken=1.2),.014) for n,(a,b) in enumerate(((-2.55,-.12),(.12,2.55))) for k in range(29)];[kotak('rl',(x-.05,.74,0),(x+.05,.92,2.85),mat('alu','#a9adb3',.28,.9),.006) for x in(-2.6,0,2.6)];[silinder('gk',(x,.77,.12),.03,.05,mat('kng','#b08a3a',.3,1),16) for x in(-1.33,1.33)];kotak('kn',(-3.4,.15,2.95),(3.4,.95,3.08),mat('kns','#7d2a22',.7),.01);aset('trashbag',(-2.0,.35,0),0,1);aset('cardboard_box_01',(2.0,.3,0),14,1.2)
    kotak('tt',(-1.85,.765,1.45),(-.80,.785,1.72),mat('sppt','#f2efe8',.7),0);teks('TUTUP',(-1.325,.76,1.51),(math.pi/2,0,0),.20,mat('mrh','#d8231c',emit=.4),.002,FN+'Oswald-Bold.ttf');lampu((-1.8,-.6,3.2),(-1.0,.9,.9),160,.2,(1,.72,.42),'SPOT',95)
def gudang2():
    for i,(x,y,z,s) in enumerate([(-1.5,.9,0,1.8),(-1.45,.95,.68,1.6),(-1.5,.9,1.28,1.4),(-2.3,1.2,0,1.9),(1.5,.9,0,1.8),(1.55,.95,.68,1.6),(2.3,1.3,0,1.9),(2.25,1.3,.72,1.6),(.6,2.0,0,1.8),(-.5,2.2,0,1.8),(-.45,2.2,.68,1.6)]):aset('cardboard_box_01',(x,y,z),i*29%22-11,s)
    aset('hand_truck',(.75,.4,0),-20,1)
def ruang_tv():
    aset('sofa_02',(0,.65,0),180 if 0 else 0,1.0);aset('side_table_01',(1.55,.7,0),0,1);aset('desk_lamp_arm_01',(1.55,.7,.55),0,1);lampu((0,-2.4,1.2),(0,.6,.9),16,.9,(.55,.70,1))
def podium():
    k=pbr('pdk','dark_wooden_planks',.9,darken=.9);kotak('pd',(-.42,-.05,0),(.42,.35,1.02),k,.02);kotak('pt',(-.48,-.12,1.02),(.48,.40,1.07),k,.012);kotak('lb',(-.22,-.062,.52),(.22,-.05,.84),mat('emasn2','#c99a3a',.25,1),.01)
    for x in(-.08,.08):q=tube('mc',mat('plastikh','#0d0e11',.45),6);setp(q,[V((x,.05,1.07)),V((x*.9,.08,1.20)),V((x*.5,.14,1.30))],[.006,.006,.012])
    for x in(-.92,.62):
        silinder('tb',(x,.9,1.25),.018,2.5,mat('kng','#b08a3a',.3,1),16);n=14;vs=[];fs=[]
        for i in range(n):
            for j,z in enumerate((2.40,2.0,1.6)):vs.append(V((x+.02+i*.030,.9+.045*math.sin(i*1.1)+.02*j,z-.012*i)))
        for i in range(n-1):
            for j in range(2):fs.append((i*3+j,i*3+3+j,i*3+4+j,i*3+1+j))
        o=mesh('bdr',vs,fs,mat('mrhk','#c4161c',.7));o.data.materials.append(mat('pthk','#efece6',.7))
        for p in o.data.polygons:p.material_index=p.index%2
    tl((-1.4,-2.2,2.6),(0,.4,1.4),45,1)
PROP=globals()
# ------------------------------------------------------------------ ruang penuh 3D
def ruang(X,Y0,Y1,Z,lt,dd,pl='#c9c9c7',utara=True):
    kotak('lt',(-X,Y0,-.08),(X,Y1,0),lt,0);kotak('pl',(-X,Y0,Z),(X,Y1,Z+.08),mat('plf'+pl,pl,.9),0);kotak('db',(-X-.1,Y0,0),(-X,Y1,Z),dd,0);kotak('dt',(X,Y0,0),(X+.1,Y1,Z),dd,0)
    if utara:kotak('du',(-X,Y1,0),(X,Y1+.1,Z),dd,0)
def panel_lampu(xs,ys,z,e=6,p=40,c=(1,.98,.95),w=.6,d=.6):
    for x in xs:
        for y in ys:kotak('pn',(x-w/2,y-d/2,z-.012),(x+w/2,y+d/2,z-.004),mat('pnl','#ffffff',emit=e),0);lampu((x,y,z-.05),(x,y,0),p,w,c)
def bursa(ly=None):
    dunia_warna((.02,.03,.05),1);ruang(4.2,-6,3.0,3.4,pbr('lantai','concrete_floor_painted',.4,tint='#3a4250',darken=.8,rough=.5),mat('dgl','#141922',.7),'#0f1218')
    for x in(-2.6,0,2.6):kotak('ld',(x-.03,-5.5,3.36),(x+.03,2.8,3.39),mat('ledp','#cfe2ff',emit=10),0);lampu((x,-1,3.3),(x,-1,0),190,1.6,(.80,.88,1))
    # dinding layar
    k=0
    for z in(1.55,2.42):
        for i in range(5):
            x=-3.0+i*1.5;monitor((x,2.88,z),1.42,0,gmb(f'g{k%10}',f'g{k%10}.png',1.5),kaki=False);k+=1
    LY.clear();bidang((-.62,2.60,1.52),1.30,.96,0,0,m=None if ly=='dinding' else gmb('gd','g2.png',1.7),nama='dinding');kotak('bz',(-1.30,2.605,1.02),(.06,2.64,2.02),mat('plastikh','#0d0e11',.45),.01)
    kotak('tk',(-4.1,2.6,3.02),(4.1,2.66,3.26),mat('tkr','#120505',.5),0);teks('SPX -9.84%   NDX -11.27%   DAX -8.90%   NIKKEI -10.45%   JKSE -7.92%',(0,2.59,3.08),(math.pi/2,0,0),.16,mat('mrhe','#ff3b2f',emit=4),.001,FN+'Oswald-Bold.ttf')
    t=mat('mjb','#23272f',.35)
    for y,xs in((.55,(-.55,.65)),(-1.9,(-2.3,2.3)),(.6,(-2.4,2.5))):
        for x in xs:
            kotak('m',(x-.62,y-.02,.70),(x+.62,y+.62,.735),t,.006);kotak('m2',(x-.58,y+.02,0),(x-.54,y+.58,.70),t,.004);kotak('m3',(x+.54,y+.02,0),(x+.58,y+.58,.70),t,.004)
            for j,(dx,r) in enumerate(((-.29,-9),(.29,9))):monitor((x+dx,y+.40,1.04),.52,r,gmb(f't{(k+j)%4}',f't{(k+j)%4}.png',1.4) if j else gmb(f'g{(k*3)%10}',f'g{(k*3)%10}.png',1.5));k+=1
            kotak('kb',(x-.2,y+.08,.735),(x+.2,y+.2,.75),mat('plastikh','#0d0e11',.45),.004);kursi(x+.05,y-.75,180+12*(k%3-1))
    bidang((-.84,.93,1.04),.50,.29,-9,m=None if ly=='meja' else gmb('gm','g4.png',1.5),nama='meja');lampu((-.5,.3,1.5),(-.5,-.3,1.2),16,.5,(1,.45,.40));lampu((.6,.3,1.5),(.6,-.3,1.2),16,.5,(1,.45,.40));lampu((0,-3.4,2.8),(0,0,1.2),150,1.6,(.9,.94,1))
def koin():
    dunia_warna((.02,.03,.05),1);kotak('mj',(-1.5,-.8,.70),(1.5,1.0,.74),mat('mjb','#15171c',.16,coat=.6),0);g=mat('emask','#e0a23a',.22,1);g2=mat('emask2','#b87a22',.35,1);rd=random.Random(5)
    def c(x,y,z,rx=0,ry=0,rz=0,s=1):
        r=link(bpy.data.objects.new('kn',None));a=silinder('kn',(0,0,0),.036,.0052,g,64,.001);b=silinder('kr',(0,0,0),.0325,.0058,g2,64);q=teks('B',(0,-.0145,.0029),(0,0,0),.042,g,.0009,FN+'Poppins-SemiBold.ttf');bb=[kotak('bb',(a-.0014,c_-.0035,.0026),(a+.0014,c_+.0035,.0040),g,0) for a in(-.006,.002) for c_ in(-.017,.0175)]
        for o in(a,b,q,*bb):o.parent=r
        r.location=(x,y,z);r.rotation_euler=(rx,ry,rz);r.scale=(s,)*3
    for i in range(6):c(-.115,.04,.743+.0062*i,0,0,rd.random()*6)
    for i in range(3):c(.12,.02,.743+.0062*i,0,0,rd.random()*6)
    c(.02,-.05,.775,math.radians(74),0,.25);c(-.03,-.14,.743,0,0,.4);c(.10,-.13,.743,0,0,-.5);c(.055,.10,.744,0,0,.9)
    bidang((0,.42,1.04),.60,.46,nama='koin');kotak('bz',(-.32,.425,.79),(.32,.46,1.29),mat('plastikh','#0d0e11',.45),.01);lampu((-.5,-.7,1.5),(0,0,.76),26,.5,(1,.88,.66)).visible_glossy=True;lampu((.6,-.1,1.25),(0,0,.76),12,.4,(1,.34,.28)).visible_glossy=True;lampu((0,.36,1.5),(0,0,.76),7,.5,(.7,.8,1)).visible_glossy=True
def emas():
    kotak('mj',(-1.2,-.5,.66),(1.2,.7,.72),pbr('mtl','metal_plate',1.2,darken=.6,metal=.8),.006);g=mat('emasb','#e3a63a',.20,1)
    def b(x,y,z,rz):
        p=[(-.125,-.036),(.125,-.036),(.125,.036),(-.125,.036)];q=[(-.112,-.026),(.112,-.026),(.112,.026),(-.112,.026)];o=mesh('btg',[V((a,c,0)) for a,c in p]+[V((a,c,.036)) for a,c in q],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g,smooth=False);m=o.modifiers.new('b','BEVEL');m.width=.004;m.segments=3;o.location=(x,y,z);o.rotation_euler=(0,0,math.radians(rz));t=teks('999.9',(0,-.008,.0362),(0,0,0),.024,mat('emasb2','#a87420',.4,1),.0006,FN+'Oswald-Bold.ttf');t.parent=o
    for i in range(4):b(-.0,-.12+.08*i,.72,2*(i%2))
    for i in range(3):b(.0,-.08+.08*i,.757,-3)
    for i in range(2):b(.02,-.04+.08*i,.794,3)
    b(.0,.0,.831,-6);b(.30,-.12,.72,38);b(-.32,-.10,.72,-30);lampu((-.8,-.8,1.8),(0,0,.8),30,.4,(1,.88,.66));lampu((.9,.3,1.5),(0,0,.8),16,.3,(1,.8,.5))
def rapat():
    dunia_hdr('homecoming_center_rooftop' if 0 else 'potsdamer_platz',.55);im=bpy.data.images.load(W+'/ph/h8/sunset_jhbcentral.hdr');n=bpy.context.scene.world.node_tree.nodes;e=[x for x in n if x.type=='TEX_ENVIRONMENT'][0];e.image=im;[x for x in n if x.type=='MAPPING'][0].inputs['Rotation'].default_value[2]=math.radians((.5-.45)*360-90);n['Background'].inputs[1].default_value=2.2
    dd=mat('ddr','#b9b4aa',.8);ruang(3.2,-4.8,3.0,3.0,pbr('ltr','large_floor_tiles_02',.5,tint='#8a8880',darken=.9,rough=.8),dd,'#d8d6d0',utara=False);al=mat('alh','#1f2125',.4,.7);kotak('am',(-3.2,3.0,0),(3.2,3.12,.35),dd,0)
    for x in(-3.18,-1.6,0,1.6,3.18):kotak('tg',(x-.03,2.98,.35),(x+.03,3.08,3.0),al)
    kotak('hz',(-3.2,2.98,2.25),(3.2,3.06,2.30),al);g=kotak('kc',(-3.2,3.02,.35),(3.2,3.025,3.0),K.kaca_mat(),0);g.visible_shadow=False
    w=pbr('mjr','dark_wooden_planks',.9,darken=1.1,coat=.4,rough=.6);kotak('mt',(-.72,-.95,.71),(.72,.78,.75),w,.012);kotak('mk',(-.35,-.6,0),(.35,.5,.71),w,.01)
    kursi(0,1.22,0);kursi(-1.02,.05,90);kursi(1.02,.05,-90);kursi(-1.02,-.75,95);kursi(1.02,-.75,-95)
    for x,y,r in((-.5,.05,84),(.5,.05,-96),(0,.58,176)):
        for k in range(2):bidang((x*(1-.1*k),y-.10+.05*k,.752+.0012*k),.21,.297,r+k*9,-90,gmb(f'lap{k}',f'lap{k}.png',0))
        K.cangkir((x*.72+.12,y-.05 if y<.5 else y-.16,.75),.4)
    kotak('tvb',(-3.18,-.6,1.2),(-3.12,1.0,2.15),mat('plastikh','#0d0e11',.45),.01);bidang((-3.115,.2,1.67),1.54,.88,90,0,gmb('g7','g7.png',1.3));panel_lampu((-1.3,1.3),(-2.2,.3),3.0,5,38);aset('potted_plant_01',(2.75,2.5,0),0,1.3)
def server():
    dunia_warna((.01,.015,.03),1);ruang(2.6,-4.5,7.5,2.9,pbr('lts','large_floor_tiles_02',.8,tint='#5a6272',darken=.7,rough=.4),mat('dgl','#141922',.7),'#10141b');b=mat('rakb','#0b0d11',.38,.5);rd=random.Random(1)
    ln={c:mat('l'+c,c,emit=9) for c in('#ff2a22','#28d06a','#2f8cff','#ffb020')}
    for sg in(-1,1):
        for i in range(9):
            y=-2.6+i*1.02;x0,x1=(sg*.85,sg*1.75);kotak('rk',(min(x0,x1),y-.48,0),(max(x0,x1),y+.48,2.25),b,.012)
            for k in range(17):
                z=.18+k*.12;kotak('un',(min(x0,x0-sg*.012),y-.42,z),(max(x0,x0-sg*.012),y+.42,z+.10),mat('un','#171b22',.45,.4),.003)
                for q in range(rd.randint(2,6)):c=rd.choice(['#ff2a22','#ff2a22','#ffb020','#28d06a','#2f8cff']);yy=y-.38+rd.random()*.74;kotak('ld',(min(x0-sg*.013,x0-sg*.017),yy,z+.04),(max(x0-sg*.013,x0-sg*.017),yy+.018,z+.055),ln[c],0)
    for y in(-2.4,.2,2.8,5.4):kotak('lp',(-.5,y-.06,2.885),(.5,y+.06,2.895),mat('lps','#a8ccff',emit=9),0);lampu((0,y,2.8),(0,y,0),34,.7,(.62,.78,1))
    lampu((0,5.5,1.6),(0,0,1.2),60,.8,(1,.16,.12));lampu((0,-3.8,2.4),(0,0,1.2),24,.8,(.8,.88,1))
def kantor(kosong=0):
    rapat_=0;dunia_hdr('potsdamer_platz',1.1,60);dd=mat('ddk','#cfd2d6',.8);ruang(3.8,-5,3.2,3.1,pbr('ltr2','concrete_floor_02',.4,darken=1.0,rough=.7),dd,'#e4e5e6',utara=False);al=mat('alh','#1f2125',.4,.7)
    for x in(-3.78,-1.9,0,1.9,3.78):kotak('tg',(x-.03,3.18,0),(x+.03,3.28,3.1),al)
    g=kotak('kc',(-3.8,3.22,0),(3.8,3.225,3.1),K.kaca_mat(),0);g.visible_shadow=False;t=mat('mjw','#e4e2dc',.35);k=0
    for y,xs in((1.0,(-1.1,1.1)),(-1.0,(-2.4,2.4)),(1.1,(-3.0,3.0))) if not kosong else ((.45,(0,)),(1.9,(-1.6,1.6))):
        for x in xs:
            meja(x-.68,x+.68,y-.05,y+.62,.74,t);monitor((x,y+.42,1.09),.60,0,gmb(f'p{k%4}',f'p{k%4}.png',.9 if not kosong else 0));kotak('kb',(x-.2,y+.06,.74),(x+.2,y+.19,.755),mat('plastikh','#0d0e11',.45),.004);k+=1
            kursi(x+(.0 if not kosong else .18),y-.55 if not kosong else y-.62,180 if not kosong else 150,'#2b3a55')
    if kosong:aset('cardboard_box_01',(-.44,.55,.74),12,.7);K.cangkir((.45,.55,.74),.1);aset('potted_plant_04',(.55,.95,.74),0,.7)
    panel_lampu((-1.6,1.6),(-2.4,.2),3.1,4,34 if not kosong else 14);aset('potted_plant_01',(-3.3,2.6,0),0,1.4);aset('potted_plant_01',(3.3,2.6,0),50,1.4)
def uvsisi(o):
    me=o.data;u=me.uv_layers.active or me.uv_layers.new();lo=[min(v.co[i] for v in me.vertices) for i in range(3)];hi=[max(v.co[i] for v in me.vertices) for i in range(3)];f=lambda c,i:(c[i]-lo[i])/max(hi[i]-lo[i],1e-6)
    for p in me.polygons:
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co
            if abs(p.normal.x)>.5:u.data[li].uv=(f(c,1) if p.normal.x>0 else 1-f(c,1),f(c,2))
            elif abs(p.normal.y)>.5:u.data[li].uv=(f(c,0),f(c,2))
            else:u.data[li].uv=(f(c,0),f(c,1)*.1)
def toko():
    dunia_warna((.05,.05,.055),1);ruang(3.2,-5,6,3.0,pbr('ltt','large_floor_tiles_02',.5,tint='#b9b9b4',darken=1.0,rough=.6),mat('ddt','#d3d5d3',.8),'#e2e4e2');b=mat('rkt','#e6e7e8',.4);rd=random.Random(8);C=['#b8322a','#2a5fa8','#e0a92c','#3a8a4a','#d8d2c4','#8a3a6a','#e06a2c']
    for sg in(-1,1):
        x0,x1=sg*.95,sg*1.45;kotak('rb',(min(x1,x1+sg*.03),-1.4,0),(max(x1,x1+sg*.03),5.4,1.95),b,0)
        for z in(.12,.52,.92,1.32,1.72):
            kotak('ra',(min(x0,x1),-1.4,z-.03),(max(x0,x1),5.4,z),b,.003);kotak('hg',(min(x0,x0-sg*.01),-1.4,z-.045),(max(x0,x0-sg*.01),5.4,z-.005),mat('hgm','#f2d24a',.5),0);y=-1.3
            while y<5.3:
                w=rd.uniform(.08,.16)
                if rd.random()<.34:   # sebagian besar rak sudah kosong
                    c=rd.choice(C);h=rd.uniform(.14,.30);d=rd.uniform(.10,.3)
                    q=rd.randrange(9)
                    if rd.random()<.6:
                        w=max(w,.11);kotak('br',(min(x0+sg*.03,x0+sg*(.03+d)),y,z),(max(x0+sg*.03,x0+sg*(.03+d)),y+w,z+h),gmb(f'km{q}',f'km{q}.png',0),0);uvsisi(bpy.context.object)
                    else:silinder('kl',(x0+sg*.10,y+w/2,z+h*.35),w*.36,h*.7,gmb(f'km{q}',f'km{q}.png',0),28);silinder('klt',(x0+sg*.10,y+w/2,z+h*.7+.002),w*.355,.006,mat('trm','#b8bec6',.25,.9),28)
                y+=w+.02
    for x,y,r in((-.62,2.1,20),(.6,3.0,-14)):aset('cardboard_box_01',(x,y,0),r,.8)
    kotak('du',(-3,5.6,0),(3,5.7,3),mat('ddt','#d3d5d3',.8),0);teks('BAHAN POKOK',(0,1.6,2.52),(math.pi/2,0,0),.24,mat('hjt','#f4f4ee',emit=1.2),.004,FN+'Oswald-Bold.ttf');kotak('pp',(-.95,1.62,2.40),(.95,1.66,2.82),mat('hjp','#1d6a3a',.5),.01);panel_lampu((0,),(-3,-.8,1.4,3.6),3.0,7,42,(.95,1,.97),.3,1.2)
def dapur(k='makan'):
    dunia_hdr('lythwood_room',.12,30);bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.35;kotak('mj',(-1.4,-.7,.70),(1.4,.9,.74),pbr('mjd','oak_veneer_01',1.1,darken=1.0,rough=.8),.01);kotak('dd',(-3,1.9,0),(3,2.0,3),pbr('ddd','painted_plaster_wall',.6,tint='#8d8a80',darken=.8),0);lampu((0,.1,2.0),(0,0,.74),95,.25,(1,.78,.52),'SPOT',95);lampu((-1.6,-1.2,1.8),(0,0,.8),22,.6,(.6,.72,1));aset('dining_chair_02',(-.75,1.05,0),170,.93);aset('dining_chair_02',(.8,1.05,0),190,.93)
    if k=='makan':
        p=mat('pir','#e9e6df',.2,coat=.6)
        for x,y in((-.16,.0),(.20,.06)):loftp=loft('pr',[[V((x+r*math.cos(a),y+r*math.sin(a),.742+h)) for a in[i*2*math.pi/48 for i in range(48)]] for r,h in((.02,.004),(.075,.004),(.115,.018),(.112,.021),(.074,.008),(.02,.008))],p,sub=1) if 0 else silinder('pr',(x,y,.748),.115,.010,p,64,.004)
        rd=random.Random(3);n=mat('nasi','#f3f0e8',.6);vs=[]
        mesh('gn',[V((-.16+.052*math.cos(a)*c,.052*math.sin(a)*c,.752+.026*(1-c*c))) for c in(1,.7,.35,.05) for a in[k*math.pi/12 for k in range(24)]],[(j*24+k,j*24+(k+1)%24,j*24+24+(k+1)%24,j*24+24+k) for j in range(3) for k in range(24)],n)
        for _ in range(620):a=rd.random()*6.28;r=.058*rd.random()**.55;h=.027*max(0,1-(r/.056)**2);q=kotak('ns',(-.0045,-.0014,-.0014),(.0045,.0014,.0014),n,0);q.location=(-.16+r*math.cos(a),0+r*math.sin(a),.756+h);q.rotation_euler=(rd.random()*.6,rd.random()*.6,a*3)
        aset('russian_food_cans_01',(.44,.22,.74),20,1);K.cangkir((.06,-.16,.74),.15)
    elif k=='uang':
        from PIL import Image,ImageDraw,ImageFont
        for i,(c,nom) in enumerate((('#4f8f5b','20'),('#3f5f9e','50'),('#8a6a4a','5'))):
            q=f'{TX}uang{i}.png';im=Image.new('RGB',(900,396),c);d=ImageDraw.Draw(im)
            for j in range(60):d.arc((-200+j*14,-300+j*6,700+j*9,520+j*5),0,360,fill=tuple(min(255,int(v*1.22)) for v in im.getpixel((1,1))),width=1)
            d.rectangle((16,16,884,380),outline=(240,230,215),width=5);d.ellipse((600,60,850,340),outline=(240,230,215),width=5);d.text((50,40),nom+'.000',font=ImageFont.truetype(FN+'Oswald-Bold.ttf',120),fill=(245,238,225));d.text((52,250),'PROPERTI FILM',font=ImageFont.truetype(FN+'Poppins-SemiBold.ttf',44),fill=(245,238,225));im.save(q)
        for i in range(4):bidang((.12+.02*i,-.03+.028*i,.743+.0015*i),.15,.066,-14+11*i,-90,gmb(f'u{i%3}',f'uang{i%3}.png',0))
        SL.kertas((-.15,.02,.743),6,'CICILAN',['Angsuran ke-7','Jatuh tempo besok','Rp2.350.000'],'BELUM LUNAS');b=mat('klk','#1d2026',.4);kotak('kl',(.17,.13,.74),(.27,.29,.756),b,.006);kotak('kll',(.18,.25,.756),(.26,.28,.758),mat('kls','#9fb5a4',.2),0)
        for r in range(4):
            for c in range(4):kotak('t',(.181+c*.021,.142+r*.024,.756),(.197+c*.021,.160+r*.024,.761),mat('tbk2','#cfd2d6',.5),.002)
    else:
        aset('binder_notebook',(-.12,.02,.74),-10,1);aset('stationery_supplies',(.22,.12,.74),0,1);t=mat('tsb','#234a86',.8,fabric=True);kotak('ts',(-.55,.28,.74),(-.17,.52,1.12),t,.06);kotak('tsk',(-.50,.24,.78),(-.22,.30,.95),t,.03);SL.kertas((.10,-.12,.743),9,'SPP SEKOLAH',['Bulan Januari','Batas bayar: besok','Rp850.000'],'BELUM BAYAR',.09,.127)
def kamarg(padam=0,hp=None):
    dunia_warna((.012,.016,.03),1);din=pbr('dkg','grey_plaster',.6,tint='#7f858c',darken=.8);X=2.3;kotak('l',(-X,-4.2,-.08),(X,1.9,0),pbr('ltg','laminate_floor_02',.8,darken=.55),0);kotak('a',(-X,-4.2,2.8),(X,1.9,2.88),mat('plg','#8d8f92',.9),0);kotak('b',(-X-.1,-4.2,0),(-X,1.9,2.8),din,0);kotak('t',(X,-4.2,0),(X+.1,1.9,2.8),din,0);kotak('s',(-X,-4.3,0),(X,-4.2,2.8),din,0)
    # jendela besar utara
    kotak('u1',(-X,1.9,0),(-1.35,2.0,2.8),din,0);kotak('u2',(.95,1.9,0),(X,2.0,2.8),din,0);kotak('u3',(-1.35,1.9,0),(.95,2.0,.85),din,0);kotak('u4',(-1.35,1.9,2.3),(.95,2.0,2.8),din,0);kf=mat('ksn','#22242a',.4)
    for x in(-1.35,-.2,.95):kotak('m',(x-.025,1.92,.85),(x+.025,1.98,2.3),kf)
    for z in(.85,2.3):kotak('m',(-1.37,1.90,z-.03),(.97,2.0,z+.03),kf)
    g=kotak('kc',(-1.35,1.95,.85),(.95,1.953,2.3),K.kaca_mat(),0);g.visible_shadow=False
    rd=random.Random(6)
    for i in range(26):   # rumah tetangga di luar
        x=-13+(i%9)*3.2+rd.uniform(-.5,.5);y=8+(i//9)*5+rd.uniform(-.6,.6);h=rd.uniform(2.2,4.4);kotak('rm',(x-1.35,y,-3),(x+1.35,y+3,h-1.6),mat(f'rm{i%4}',['#23262c','#2b2a2a','#1f2329','#2d2b27'][i%4],.9),0);v=[V((x-1.55,y-.2,h-1.6)),V((x+1.55,y-.2,h-1.6)),V((x+1.55,y+3.2,h-1.6)),V((x-1.55,y+3.2,h-1.6)),V((x-1.55,y+1.5,h-.7)),V((x+1.55,y+1.5,h-.7))];mesh('at',v,[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],mat('gtg','#1a1512',.85),smooth=False)
        for k in range(2):
            on=(not padam or i in(11,20)) and rd.random()<.72;kotak('jd',(x-.9+k*1.05,y-.02,h-2.9),(x-.25+k*1.05,y,h-2.15),mat('jdn','#ffc06a',emit=7) if on else mat('jdm','#0a0c10',.2),0)
    lampu((0,9,14),(0,9,0),500 if not padam else 220,6,(.45,.58,1))
    for i in range(3):
        silinder('tlj',(-7+i*6.5,7.0,.2),.05,6.4,mat('besik','#1b1c20',.4,.8),12)
        if not padam:kotak('ljl',(-7+i*6.5-.2,6.7,3.3),(-7+i*6.5+.2,7.0,3.4),mat('ljn','#ffb25a',emit=30),0);lampu((-7+i*6.5,6.6,3.2),(-7+i*6.5,6,-3),260,.3,(1,.68,.36),'SPOT',130)
    # kasur, nakas, meja, TV
    kotak('dp',(-2.15,-.35,0),(-.05,1.35,.24),pbr('dpg','dark_wooden_planks',1,darken=.9),.02);kotak('ks',(-2.10,-.32,.24),(-.08,1.32,.47),pbr('spg','cotton_jersey',2,tint='#8a909c',darken=1.1),.07);kotak('hd',(-2.25,-.40,0),(-2.14,1.40,1.05),pbr('dpg','dark_wooden_planks',1,darken=.9),.02)
    for y in(.15,.90):p=SL.kain((-1.78,y,.50),.27,'#b9bcc4',int(y*10)+30,'cotton_jersey',.17);p.scale=(.8,1.2,1)
    s=SL.kain((-.62,.55,.46),.72,'#2c3340',5,'rough_linen',.15);aset('modern_wooden_cabinet',(1.35,-1.95,0),180,1.0) if 0 else kotak('kbt',(.55,-2.2,0),(2.1,-1.80,.52),pbr('kbk','oak_veneer_01',1.4,darken=.55),.012)
    kotak('tv',(.70,-1.98,.60),(1.95,-1.93,1.33),mat('plastikh','#0d0e11',.45),.01);kotak('tvk',(1.15,-2.05,.52),(1.5,-1.85,.60),mat('plastikh','#0d0e11',.45),.01)
    if padam:bidang((1.325,-1.925,.965),1.19,.67,180,0,mat('tvm','#050506',.08,coat=1));LY.pop('tvg',None)
    else:bidang((1.325,-1.925,.965),1.19,.67,180,0,nama='tvg')
    aset('ClassicNightstand_01',(-1.85,1.62,0),0,1) if 0 else kotak('nk',(.05,1.35,0),(.55,1.80,.50),pbr('kbk','oak_veneer_01',1.4,darken=.55),.012);aset('alarm_clock_01',(.18,1.52,.50),0,1.1);aset('book_encyclopedia_set_01',(.42,1.6,.50),20,.5);silinder('lk',(.36,1.45,.70),.012,.40,mat('kng','#b08a3a',.3,1),16);loft('kap',[ring(z,r,r,0,40) for r,z in((.13,.86),(.09,1.05),(.086,1.05),(.126,.86))],mat('kplm','#e9d2a4' if not padam else '#2b2721',.7,emit=2.6 if not padam else 0),sub=0).location=(.36,1.45,0)
    aset('hanging_picture_frame_02',(-2.28,-1.4,1.5),90,.8);aset('potted_plant_01',(1.95,1.45,0),0,1.2);kotak('kp',(-1.5,-2.2,0),(1.0,-.55,.012),pbr('krp','rough_linen',1.2,tint='#5b6470',darken=.9),.004)
    if not padam:lampu((.36,1.45,1.12),(-.6,.3,.8),62,.14,(1,.66,.36));lampu((.36,1.45,1.12),(.6,2.2,1.9),26,.12,(1,.66,.36));lampu((1.32,-1.7,1.0),(-.5,.5,1.0),46,.7,(.55,.72,1));lampu((0,-3.4,2.3),(-.3,.3,1),52,1.2,(1,.80,.62))
    else:lampu((-.2,1.7,2.0),(-.4,-.6,.6),60,1.4,(.42,.56,1));lampu((.4,-2.8,2.2),(-.3,.4,1),26,1.2,(.45,.58,.95))
    if hp:
        from arsip_rig3d import props as PR
        r=PR.ponsel('ponsel');r.location=hp;r.rotation_euler=(math.radians(72),0,0);bpy.context.view_layer.update();LY['ponsel']=[list(map(float,p)) for p in PR.sudut_layar(r.matrix_world)]
def kafe(tv=1):
    K.buat();kotak('tvb',(3.19,.62,1.62),(3.25,1.78,2.30),mat('plastikh','#0d0e11',.45),.01);bidang((3.186,1.2,1.96),1.12,.63,-90,0,nama='tvkafe');lampu((3.0,1.2,1.9),(1,.6,1.1),7,.6,(.6,.75,1))
