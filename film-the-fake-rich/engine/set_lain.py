"""Set 3D lain: kabin Innova, jalan malam basah, kamar Clara, restoran, latar sisipan."""
import bpy,math,random
import numpy as np
from mathutils import Vector as V
from geo import *
from dasar import *
import mobil,set_kafe as K
def kabin(hdr='hansaplatz',st=1.4,siang=False):
    dunia_hdr(hdr,st,200 if not siang else 40);a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=W+'/cars/focus_d.glb');new=[o for o in bpy.data.objects if o not in a];r=link(bpy.data.objects.new('kabin',None))
    for o in new:
        if o.parent is None:o.parent=r
        if o.name.startswith('Plane') or 'glass' in o.name:o.hide_render=o.hide_viewport=True
    r.scale=(-1,1,1);bpy.context.view_layer.update()
    for m in bpy.data.materials:
        b=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        if not b:continue
        if m.name=='primary':b.inputs['Base Color'].default_value=(.004,.004,.005,1);b.inputs['Coat Weight'].default_value=1;b.inputs['Roughness'].default_value=.25
        if m.name.startswith('Salon.0'):b.inputs['Metallic'].default_value=1;b.inputs['Roughness'].default_value=.28;b.inputs['Base Color'].default_value=(.42,.44,.48,1)
        if m.name.startswith(('Salon.5','Salon.6','interior.001')):b.inputs['Roughness'].default_value=.48
    # layar sentuh + konsol menutup radio lama, emblem setir ditutup
    pk=mat('piano','#08080a',.12,coat=1);dg=bpy.context.evaluated_depsgraph_get();S=bpy.context.scene;P=[]
    for z in[1.09-.035*i for i in range(13)]:
        ys=[]
        for x in(-.13,-.07,0,.07,.13):
            h,p,*_=S.ray_cast(dg,V((x,0,z)),V((0,1,0)))
            if h:ys.append(p.y)
        P.append((z,(min(ys) if ys else .8)-.012))
    vs=[V((x,y,z)) for z,y in P for x in(-.158,-.08,.08,.158)];mesh('panel',vs,[(i*4+k,i*4+k+1,i*4+5+k,i*4+4+k) for i in range(12) for k in range(3)],pk)
    z0,y0=P[1];z1,y1=P[5];mesh('layarmbl',[V((-.125,y1-.008,z1)),V((.125,y1-.008,z1)),V((.125,y0-.008,z0)),V((-.125,y0-.008,z0))],[(0,1,2,3)],mat('lcd','#17375f',emit=.9),smooth=False)
    for i in range(3):z,y=P[7+i];[silinder('knop',(x,y-.006,z),.013,.016,mat('perak','#aeb4bd',.22,1),24).rotation_euler.__setitem__(0,math.pi/2) for x in((-.10,.10) if i==0 else ())]
    for sg in(-1,1):t=tube('trim',mat('perak','#aeb4bd',.22,1),4);setp(t,[V((sg*.160,P[k][1]-.004,P[k][0])) for k in(0,4,8,12)],[.007]*4)
    silinder('emblem',(.38,.548,.905),.034,.012,pk,32).rotation_euler=(math.radians(62),0,0)
    for x in(-.76,.76):t=tube('ambient',mat('biru','#3f8cff',emit=5),3);setp(t,[V((x*.985,.55,.90)),V((x*.985,.1,.88)),V((x*.985,-.5,.90))],[.0035]*3)
    if siang:lampu((0,1.5,1.8),(0,0,1),60,1.2,(.82,.90,1));lampu((0,.45,1.38),(0,-.4,.9),5,.4,(1,.95,.9))
    else:lampu((0,.62,1.36),(.2,-.5,.95),9,.35,(.72,.83,1));lampu((.2,.80,1.02),(.3,-.5,1.05),3.2,.2,(.55,.72,1));lampu((1.6,.6,1.7),(.4,-.3,1),46,.4,(1,.72,.42));lampu((-1.8,-.4,1.8),(0,-.3,1),26,.5,(1,.66,.36))
def gedung(x,y0,p,h,seed,sisi):
    rd=random.Random(seed);tx=['brick_wall_001','red_brick_03','grey_plaster','beige_wall_001','concrete_wall_008','dark_brick_wall'][seed%6];m=pbr('gd'+tx,tx,.35,darken=.55);x1=x+sisi*7;kotak('gd',(min(x,x1),y0,0),(max(x,x1),y0+p,h),m,0)
    kaca=mat('kgelap','#0b0f14',.08,.2,coat=1);hang=[mat('jh1','#ffcf8a',emit=2.6),mat('jh2','#fff0d0',emit=1.8),mat('jh3','#ffb060',emit=3.2)]
    for q in hang:q.cycles.emission_sampling='NONE'
    n=int(p//1.9)
    for lt in range(1,int(h//3.1)):
        for i in range(n):
            yy=y0+.55+i*p/n;z=lt*3.1+.7;kotak('jd',(x-sisi*.02-.01,yy,z),(x-sisi*.02+.01,yy+1.0,z+1.5),rd.choice(hang) if rd.random()<.33 else kaca,0);kotak('bs',(x-sisi*.07-.05,yy-.07,z-.08),(x-sisi*.07+.05,yy+1.07,z),mat('bsn','#3a3630',.8),0)
    # toko lantai dasar
    c=rd.choice(['#ffd9a0','#cfe4ff','#ffe9c8','#ffc27a']);t=mat('tk'+c,c,emit=2.2)
    if seed%3!=0:
        kotak('toko',(x-sisi*.02-.01,y0+.7,.45),(x-sisi*.02+.01,y0+p-.7,2.6),t,0);kotak('knp',(min(x,x-sisi*.9),y0+.5,2.75),(max(x,x-sisi*.9),y0+p-.5,2.83),mat('kn'+str(seed%4),['#5a1f1c','#1f3d38','#30313a','#6a4a1f'][seed%4],.7))
        for i in range(1,4):kotak('mlt',(x-sisi*.05-.02,y0+.7+(p-1.4)*i/4-.03,.45),(x-sisi*.05+.02,y0+.7+(p-1.4)*i/4+.03,2.6),mat('besi','#17171a',.42,.8),0)
    else:aset('rollershutter_door',(x-sisi*.05,y0+p/2,0),90*sisi,1.1)
def jalan(pj=72):
    dunia_hdr('moonless_golf',.35);r=link(bpy.data.objects.new('dunia',None));a=set(bpy.data.objects)
    kotak('jln',(-4.2,-pj,-.1),(4.2,pj,0),pbr('basah','asphalt_track',.30,rough=.30,darken=.55),0)
    for sg in(-1,1):kotak('ttr',(min(sg*4.2,sg*6.9),-pj,0),(max(sg*4.2,sg*6.9),pj,.15),pbr('ttr','brick_pavement_02',.5,darken=.55,rough=.7),.01)
    pt=mat('marka','#c9c9c2',.5)
    for i in range(-int(pj//6),int(pj//6)):kotak('mk',(-.07,i*6,.001),(.07,i*6+3,.004),pt,0)
    for sg in(-1,1):
        y=-pj;k=11 if sg<0 else 40
        while y<pj:p=[9.6,12,7.2][k%3];gedung(sg*6.9,y,p-.05,[12.6,9.5,15.7,18][k%4],k,sg);y+=p;k+=1
        for i in range(-int(pj//12),int(pj//12)+1):
            aset('street_lamp_01',(sg*4.7,i*12+(3 if sg>0 else 9),.15),0,1.25);o=lampu((sg*4.55,i*12+(3 if sg>0 else 9),4.75),(sg*3.2,i*12+(3 if sg>0 else 9),0),430,.22,(1,.70,.38),'SPOT',140)
        for i in range(-3,4):aset('metal_trash_can',(sg*5.3,i*19+2,.15),0,.9);aset('planter_box_01',(sg*6.3,i*17+7,.15),90,1)
    for o in bpy.data.objects:
        if o not in a and o.parent is None and o is not r:o.parent=r
    return r
def kain(loc,sz,c,seed,tex='cotton_jersey',h=.10):
    """tumpukan pakaian kusut"""
    rd=random.Random(seed);n=26;vs=[];fs=[];ph=[rd.uniform(0,6) for _ in range(6)]
    for i in range(n):
        for j in range(n):
            u,v=i/(n-1)*2-1,j/(n-1)*2-1;r=math.hypot(u,v);e=max(0,1-r**3);z=.012+h*e*(.55+.45*math.sin(u*6+ph[0]+2*math.sin(v*4+ph[1]))*math.cos(v*5+ph[2]))+.012*math.sin(u*17+ph[3]+v*9)*e;w=1+.12*math.sin(math.atan2(v,u)*5+ph[4]);vs.append(V((u*sz*w,v*sz*w*.8,max(0,z))))
    rr=lambda i,j:math.hypot(i/(n-1)*2-1,j/(n-1)*2-1)<1.0+.05*math.sin(i*1.3+j)
    for i in range(n-1):
        for j in range(n-1):
            if rr(i+.5,j+.5):fs.append((i*n+j,i*n+n+j,i*n+n+1+j,i*n+1+j))
    o=mesh('kain',vs,fs,pbr('kn'+c+tex,tex,2.5,tint=c,darken=1.7),sub=1);o.location=loc;o.rotation_euler=(0,0,rd.uniform(0,6));return o
def tas(loc,rz=0,s=1,c='#7a1f2b'):
    """tas tangan mewah tanpa merek"""
    r=link(bpy.data.objects.new('tas',None));k=pbr('kt'+c,'fabric_leather_02',5,tint=c,darken=2.2,rough=.55,coat=.4);g=mat('emas','#d9a441',.18,1);b=loft('bt',[[V((x*w,y*d,z)) for x,y in[(math.copysign(abs(math.cos(a))**.35,math.cos(a)),math.copysign(abs(math.sin(a))**.35,math.sin(a))) for a in[i*2*math.pi/40 for i in range(40)]]] for z,w,d in((0,.150,.060),(.01,.155,.064),(.12,.145,.055),(.20,.130,.036),(.205,.127,.033))],k,cap=True);b.parent=r
    fl=loft('fl',[[V((x,-.066+.0*z-(.0),z)) for x in np.linspace(-w,w,14)] for z,w in((.205,.130),(.16,.136),(.10,.120),(.085,.06))],k,closed=False,thick=.008);fl.parent=r;q=kotak('gsp',(-.022,-.082,.082),(.022,-.066,.112),g,.004);q.parent=r
    t=tube('hdl',k,9);setp(t,[V((.085*math.cos(a),0,.20+.115*math.sin(a))) for a in[math.pi*i/8 for i in range(9)]],[.0075]*9);t.parent=r
    for sg in(-1,1):bpy.ops.mesh.primitive_torus_add(major_radius=.013,minor_radius=.003,location=(sg*.085,0,.205),rotation=(math.pi/2,0,0));o=bpy.context.object;o.data.materials.append(g);o.parent=r
    r.location=loc;r.rotation_euler=(0,0,math.radians(rz));r.scale=(s,)*3;return r
def kertas(loc,rz,judul,isi,merah=None,w=.105,h=.148):
    from PIL import Image,ImageDraw,ImageFont
    f='/home/user/w/rg/RG/assets/fonts/';im=Image.new('RGB',(620,877),(236,233,226));d=ImageDraw.Draw(im);d.rectangle((0,0,620,110),fill=(38,52,78));d.text((30,30),judul,font=ImageFont.truetype(f+'Oswald-Bold.ttf',46),fill=(240,240,240))
    for i,x in enumerate(isi):d.text((34,160+i*66),x,font=ImageFont.truetype(f+'Poppins-Medium.ttf',32),fill=(40,40,44));d.line((34,208+i*66,586,208+i*66),fill=(190,188,180),width=2)
    if merah:d.rounded_rectangle((120,650,500,770),16,outline=(180,30,30),width=9);d.text((310,710),merah,font=ImageFont.truetype(f+'Oswald-Bold.ttf',62),fill=(180,30,30),anchor='mm')
    p=f'{W}/out/krt_{judul[:6].strip()}.png';im.save(p);m=bpy.data.materials.new('kr');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
    o=mesh('kertas',[(-w,-h,0),(w,-h,.002),(w,h,.0),(-w,h,.003)],[(0,1,2,3)],m,smooth=False);u=o.data.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=q
    o.location=loc;o.rotation_euler=(0,0,math.radians(rz));return o
def ponsel(loc,rx=0,rz=0,dudukan=None,nama='ponsel'):
    from arsip_rig3d import props as PR
    r=PR.ponsel(nama);r.location=loc;r.rotation_euler=(math.radians(rx),0,math.radians(rz));bpy.context.view_layer.update();return [list(map(float,p)) for p in PR.sudut_layar(r.matrix_world)]
def kamar(malam=False):
    dunia_hdr('wide_street_01' if not malam else 'hansaplatz',1.0 if not malam else .5);X,Y,Z=2.2,2.1,2.75;din=pbr('dk','painted_plaster_wall',.6,tint='#e6cfc6',darken=1.25)
    kotak('l',(-X,-Y-1.6,-.08),(X,Y,0),pbr('lt','laminate_floor_02',.8,darken=1.0),0);kotak('a',(-X,-Y-1.6,Z),(X,Y,Z+.08),mat('pl','#cfc8c0',.9),0);kotak('u',(-X,Y,0),(X,Y+.1,Z),din,0);kotak('b',(-X-.1,-Y-1.6,0),(-X,Y,Z),din,0)
    # jendela kanan
    kotak('t1',(X,-Y-1.6,0),(X+.1,-.6,Z),din,0);kotak('t2',(X,1.1,0),(X+.1,Y,Z),din,0);kotak('t3',(X,-.6,0),(X+.1,1.1,.85),din,0);kotak('t4',(X,-.6,2.25),(X+.1,1.1,Z),din,0);wf=mat('kusenp','#ded8cf',.4);kotak('m1',(X-.02,.22,.85),(X+.08,.28,2.25),wf);kotak('m2',(X-.05,-.65,.82),(X+.05,1.15,.87),wf)
    for y0,y1 in((-.95,-.45),(.95,1.45)):
        n=40;vs=[];fs=[]
        for i in range(n):
            for z in(.05,1.2,2.42):vs.append(V((X-.10+.030*math.sin(i*1.25),y0+(y1-y0)*i/(n-1),z)))
        for i in range(n-1):
            for k in range(2):fs.append((i*3+k,i*3+3+k,i*3+4+k,i*3+1+k))
        mesh('tirai',vs,fs,pbr('tr','rough_linen',2,tint='#d8b9ae',darken=1.6),sub=1)
    # kasur
    kotak('dipan',(-1.95,.0,.0),(.05,1.95,.26),pbr('dp','oak_veneer_01',1.5,darken=.8),.02);kotak('ksr',(-1.92,.03,.26),(.02,1.92,.48),pbr('sp','cotton_jersey',2,darken=1.5),.07);kotak('hb',(-1.98,1.93,.0),(.08,2.06,1.15),pbr('hb','fabric_pattern_07' if 0 else 'rough_linen',2,tint='#b98a86',darken=1.5),.05)
    s=kain((-.75,.75,.47),.85,'#cfa3a6',5,'rough_linen',.17);s.scale=(1.15,1.1,1)
    for x in(-1.4,-.5):p=kain((x,1.62,.50),.27,'#efe6de',int(x*10)+30,'cotton_jersey',.17);p.rotation_euler=(.25,0,0);p.scale=(1.25,.8,1)
    # berantakan
    for i,(x,y,c) in enumerate([(-1.2,-.55,'#39476b'),(.55,-.35,'#8b3a4a'),(-.35,-.95,'#d9c39a'),(1.15,1.45,'#3f6b5c'),(1.4,.9,'#e0d7cf')]):kain((x,y,.0),.26+.05*(i%3),c,i+3,'denim_fabric' if i==0 else 'cotton_jersey',.15)
    kain((-1.6,.35,.50),.22,'#26262e',21,h=.13)
    # meja rias + laptop + bungkus makanan + tagihan
    kt=pbr('mj','oak_veneer_01',1.8,darken=1.1);kotak('mj',(.75,1.50,.70),(2.1,2.02,.74),kt,.008)
    for x in(.80,2.05):kotak('km',(x-.02,1.55,0),(x+.02,1.98,.70),kt)
    lp=mat('lap','#9a9ca2',.3,.9);kotak('lb',(1.05,1.62,.74),(1.38,1.85,.752),lp,.004);q=kotak('ls',(1.05,1.86,.75),(1.38,1.868,.97),lp,.004);kotak('lss',(1.06,1.857,.765),(1.37,1.861,.96),mat('lsc','#8fb4d8',emit=.8),0)
    kertas((.90,1.62,.742),12,'TAGIHAN',['PayLater','Jatuh tempo: 12','Rp3.450.000'],'TERLAMBAT');kertas((1.55,1.60,.743),-18,'KARTU KREDIT',['Minimum bayar','Rp1.980.000'],'TUNGGAKAN');kertas((1.75,1.70,.746),25,'PINJAMAN',['Cicilan 4 / 12','Rp1.250.000'])
    aset('hamburger_buns',(1.90,1.90,.74),0,.8) if 0 else None;aset('cardboard_box_01',(1.98,1.82,.74),20,.35);K.cangkir((1.48,1.86,.74),.3)
    for i in range(6):kain((.6+.23*i,1.2-.1*(i%2),.0),.06,['#d8d2c2','#c43f36','#e5b64c'][i%3],50+i,h=.07)
    # cermin berdiri + ring light
    wm=mat('ck','#c79f5a',.3,.9);c=link(bpy.data.objects.new('cermin',None));m=kotak('kc',(-.36,-.004,.10),(.36,0,1.78),mat('cerminm','#ffffff',.01,1),0);m.parent=c
    for a,b in(((-.40,-.02,.06),(-.36,.03,1.82)),((.36,-.02,.06),(.40,.03,1.82)),((-.40,-.02,1.78),(.40,.03,1.82)),((-.40,-.02,.06),(.40,.03,.10))):o=kotak('bk',a,b,wm);o.parent=c
    c.location=(-1.72,-.55,0);c.rotation_euler=(math.radians(-4),0,math.radians(62))
    aset('potted_plant_01',(1.85,-1.0,0),0,1.1);aset('fancy_picture_frame_01',(-.95,2.07,1.62),0,1.15);aset('hanging_picture_frame_03',(-.2,2.08,1.7),0,.8) if 0 else None;aset('ClassicNightstand_01',(.42,1.72,0),0,1);aset('alarm_clock_01',(.42,1.66,.60),0,1.2)
    tas((-.25,.35,.62),-20,1.0)
    if malam:lampu((.42,1.6,1.3),(0,0,.8),26,.25,(1,.70,.42));lampu((0,-2.6,2.2),(0,.5,1),20,1.5,(1,.76,.55));lampu((2.0,.2,1.9),(-1,0,.8),34,1,(.45,.58,1));lampu((-1.7,1.6,1.9),(0,0,1),22,.6,(1,.62,.5))
    else:lampu((3.2,.25,2.4),(-.6,.2,.4),620,1.3,(1,.93,.82));lampu((0,-3.0,2.3),(0,.6,1),75,2,(1,.93,.88));lampu((-1.9,1.7,2.4),(0,.3,1),30,.8,(1,.88,.84))
def resto():
    dunia_hdr('shanghai_bund',.62,95);X,Y0,Y1,Z=3.6,-3.6,2.7,3.3;kotak('l',(-X,Y0,-.1),(X,Y1,0),pbr('lr','herringbone_parquet',.6,darken=.5,rough=.8),0);kotak('a',(-X,Y0,Z),(X,Y1,Z+.1),mat('plr','#1d1917',.9),0)
    pn=pbr('pn','dark_wooden_planks',.5,darken=.65);kotak('dB',(-X-.1,Y0,0),(-X,Y1,Z),pn,0);kotak('dT',(X,Y0,0),(X+.1,Y1,Z),pn,0);bs=mat('besi','#17171a',.42,.8);kotak('amb',(-X,Y1,0),(X,Y1+.1,.35),pn,0);kotak('atas',(-X,Y1,2.95),(X,Y1+.1,Z),pn,0)
    for i in range(6):x=-X+2*X*i/5;kotak('tg',(x-.03,Y1,.35),(x+.03,Y1+.08,2.95),mat('emasb','#8d6a34',.35,1))
    kl=pbr('taplak','rough_linen',2.2,tint='#efe7da',darken=1.7)
    def mj(x,y,r=.52,isi=True):
        n=72;vs=[];fs=[];pr=[(0,.0,0),(r*.6,.0,0),(r,.0,0),(r+.012,-.02,.0),(r+.02,-.16,.35),(r+.035,-.33,1)]
        for q,dz,a in pr:
            for j in range(n):t=2*math.pi*j/n;k=1+a*.055*math.sin(t*13);vs.append(V((x+q*k*math.cos(t),y+q*k*math.sin(t),.755+dz)))
        for i in range(len(pr)-1):
            for j in range(n):k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
        mesh('tpl',vs,fs,kl);silinder('kk',(x,y,.36),.05,.72,bs)
        if isi:
            pt=mat('porselen','#e9e4da',.18,coat=.6)
            for sg in(-1,1):
                loft('prg',[[V((x+sg*.30+q*math.cos(t),y-.02+q*math.sin(t),.757+h)) for t in[2*math.pi*j/40 for j in range(40)]] for q,h in((.07,0),(.10,.004),(.13,.016),(.128,.019),(.09,.008),(.004,.007))],pt)
                for dx,w in((-.16,.008),(.16,.010)):kotak('alat',(x+sg*.30+dx-w,y-.11,.757),(x+sg*.30+dx+w,y+.08,.760),mat('perak','#aeb4bd',.22,1),.002)
                from arsip_rig3d import props as PR
                g=PR.gelas('gls',isi='#f0b03a' if sg>0 else '#e9f3f6');g.location=(x+sg*.17,y+.22,.757)
            aset('strawberry_chocolate_cake',(x-.30,y-.02,.772),20,.72);aset('croissant',(x+.30,y-.02,.775),40,.9)
        aset('brass_candleholders',(x,y+.10,.757),0,.55);fl=mat('api','#ffb95a',emit=30);fl.cycles.emission_sampling='NONE';lampu((x,y+.1,1.15),(x,y,.7),7,.06,(1,.66,.32),'POINT')
    mj(0,.12);mj(-2.3,1.7,.42,False);mj(2.3,1.75,.42,False);mj(2.4,-1.2,.42,False)
    for x,y,r in((-.92,.0,90),(.92,.0,-90),(-3.0,1.7,90),(-1.6,1.7,-90),(1.6,1.75,90),(3.0,1.75,-90)):aset('dining_chair_02',(x,y,0),r+0,.93)
    for x,y in((0,.9),(-2.3,1.7),(2.3,1.75)):aset('Chandelier_03',(x,y,2.25),0,.75);lampu((x,y,2.35),(x,y-.2,0),46,.35,(1,.74,.46),'SPOT',140)
    aset('potted_plant_01',(-3.1,2.2,0),0,1.3);aset('potted_plant_01',(3.1,.4,0),70,1.2);aset('fancy_picture_frame_01',(-3.56,.6,1.7),90,1.5)
    lampu((-1.7,-3,2.4),(0,0,1.1),60,1.6,(1,.82,.62));lampu((2.2,-2.6,2.2),(0,0,1.1),42,1.2,(1,.76,.52));lampu((-2,2.4,2.4),(0,0,1.2),44,.7,(.62,.70,1));lampu((2,2.4,2.4),(0,0,1.2),44,.7,(.8,.72,1))
def sisipan(kind):
    """latar buram kafe + benda sisipan"""
    if kind=='uang':
        K.buat(parkir=False,catur=False);d=mat('dompet','#3a2417',.55)
        from PIL import Image,ImageDraw,ImageFont
        f='/home/user/w/rg/RG/assets/fonts/'
        for i in range(9):
            c,nom=[('#b8424c','100'),('#3f5f9e','50'),('#b8424c','100'),('#4f8f5b','20')][i%4];q=f'{W}/out/uang{i%4}.png';im=Image.new('RGB',(900,396),c);d=ImageDraw.Draw(im)
            for k in range(60):d.arc((-200+k*14,-300+k*6,700+k*9,520+k*5),0,360,fill=tuple(min(255,int(v*1.22)) for v in im.getpixel((1,1))),width=1)
            d.rectangle((16,16,884,380),outline=(240,230,215),width=5);d.ellipse((600,60,850,340),outline=(240,230,215),width=5);d.text((50,40),nom+'.000',font=ImageFont.truetype(f+'Oswald-Bold.ttf',120),fill=(245,238,225));d.text((52,250),'PROPERTI FILM',font=ImageFont.truetype(f+'Poppins-SemiBold.ttf',44),fill=(245,238,225));im.save(q)
            m=bpy.data.materials.new('u');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(q,check_existing=True);m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.75
            vs=[V((-.075+.15*a/8,-.033+.066*b,.0007+.004*math.sin(a*.8+i)**2)) for a in range(9) for b in(0,1)];o=mesh('uang',vs,[(a*2,a*2+2,a*2+3,a*2+1) for a in range(8)],m);u=o.data.uv_layers.new()
            for lp in o.data.loops:a,b=divmod(lp.vertex_index,2);u.data[lp.index].uv=(a/8,b)
            rd=random.Random(i);o.location=(rd.uniform(-.13,.13),.02+rd.uniform(-.08,.08),.7505+i*.0016);o.rotation_euler=(0,0,rd.uniform(-.7,.7))
        for i,c in enumerate(('#20242e','#8a6a2c','#5b2430')):o=kotak('kartu',(-.043,-.027,0),(.043,.027,.0012),mat('krt'+c,c,.3,.3,coat=.6),0);o.location=(.17+.03*i,-.05+.045*i,.752+i*.0015);o.rotation_euler=(0,0,.3-i*.25)
