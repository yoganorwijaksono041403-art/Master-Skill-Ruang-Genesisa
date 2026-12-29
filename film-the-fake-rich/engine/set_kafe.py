"""Set kafe malam (skala nyata, meter). Meja utama di (0,0). Kamera selalu di sisi selatan (y<0) garis Genesis-Dimas."""
import bpy,math,random
from mathutils import Vector as V
from geo import *
from dasar import *
import mobil
TZ=.75;HR=0
KURSI={'GENESIS':((-.93,-.05),-72),'DIMAS':((.93,-.05),72),'RAKA':((-.40,.90),196),'ANDRE':((.44,.90),164)}
def teks(s,loc,rot,size,m,ex=.004,font=None):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.extrude=ex;c.align_x='CENTER';o=link(bpy.data.objects.new('t',c));o.location=loc;o.rotation_euler=rot;c.materials.append(m)
    if font:c.font=bpy.data.fonts.load(font,check_existing=True)
    return o
def cangkir(loc,isi=.6,s=1,saucer=True,handle=0):
    pm=mat('porselen','#e9e4da',.18,coat=.6);x,y,z=loc;out=[]
    pr=[(.020,0),(.026,.003),(.034,.022),(.039,.045),(.041,.066),(.0385,.066),(.036,.045),(.030,.020),(.004,.012)]
    o=loft('cangkir',[ring(h*s,r*s,r*s,0,32) for r,h in pr],pm,sub=1);o.location=(x,y,z+(.008 if saucer else 0));out.append(o)
    lv=.012+.05*isi;r=.030+.008*isi;bpy.ops.mesh.primitive_circle_add(radius=r*s,location=(0,0,lv*s),fill_type='NGON',vertices=40);k=bpy.context.object;k.parent=o;k.data.materials.append(mat('kopi','#2a1409',.08,spec=.6));k.name='kopi';out.append(k)
    h=tube('gagang',pm,7);a=math.radians(handle);setp(h,[V((math.cos(a)*q,math.sin(a)*q,w)) for q,w in((.037,.054),(.050,.058),(.062,.050),(.064,.036),(.057,.024),(.046,.018),(.034,.020))],[.0048]*7);h.parent=o;out.append(h)
    if saucer:
        t=loft('tatakan',[ring(h,r,r,0,40) for r,h in((.030,0),(.045,.002),(.068,.011),(.070,.013),(.066,.0125),(.044,.005),(.004,.004))],pm,sub=1);t.location=(x,y,z);out.append(t)
    o['bagian']=1;return o,out
def kaca_mat():
    m=bpy.data.materials.get('kaca')
    if m:return m
    m=bpy.data.materials.new('kaca');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();o=n.new('ShaderNodeOutputMaterial');t=n.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.92,.95,.96,1);g=n.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.02;x=n.new('ShaderNodeMixShader');f=n.new('ShaderNodeFresnel');f.inputs[0].default_value=1.35;l.new(f.outputs[0],x.inputs[0]);l.new(t.outputs[0],x.inputs[1]);l.new(g.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);return m
def tetes(x0,x1,z0,z1,y,n,seed=1,sumbu='x'):
    rd=random.Random(seed);vs=[];fs=[]
    for _ in range(n):
        r=rd.choice([.003,.004,.005,.007,.009]);cx,cz=rd.uniform(x0,x1),rd.uniform(z0,z1);st=rd.uniform(1,1.5);b=len(vs);N=8
        vs.append(V((cx,y-r*.6,cz)))
        for k in range(N):a=2*math.pi*k/N;vs.append(V((cx+r*math.cos(a),y,cz+r*st*math.sin(a))))
        fs+=[(b,b+1+k,b+1+(k+1)%N) for k in range(N)]
    m=mat('air','#ffffff',.0,trans=1);m.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.33;return mesh('tetes',vs,fs,m)
def bokeh(y,seed=4,n=70,xr=(-16,16),zr=(.6,9)):
    rd=random.Random(seed)
    for i,(c,e) in enumerate([('#ffb55e',26),('#ffe2b0',22),('#ff5a3c',18),('#6fb6ff',18),('#8affc8',12),('#ff7ad0',12)]):
        vs=[];fs=[]
        for _ in range(int(n*[.36,.26,.14,.12,.06,.06][i])):
            x,z=rd.uniform(*xr),rd.uniform(*zr)**1;r=rd.uniform(.04,.10);b=len(vs);yy=y+rd.uniform(-3,3)
            for k in range(8):a=k*math.pi/4;vs.append(V((x+r*math.cos(a),yy,z+r*math.sin(a))))
            fs.append(tuple(range(b,b+8)))
        bm=mat(f'bk{i}',c,emit=e);bm.cycles.emission_sampling='NONE';o=mesh('bokeh',vs,fs,bm,smooth=False);o.visible_diffuse=False;o.visible_shadow=False
def buat(parkir=True,ramai=False,kursi=('GENESIS','DIMAS','RAKA','ANDRE'),catur=True,hdr=.75):
    S=bpy.context.scene;dunia_hdr('hansaplatz',hdr,HR)
    X0,X1,Y0,Y1,Z=-3.6,3.3,-3.6,2.9,3.15
    lantai=pbr('lantai','herringbone_parquet',.55,rough=1.05,darken=.75);bata=pbr('bata','dark_brick_wall',.45,darken=1.2);plas=pbr('plester','grey_plaster',.5,tint='#7d6a58');kayu=pbr('kayu','dark_wooden_planks',.7,darken=.9);besi=mat('besi','#17171a',.42,.8)
    kotak('lantai',(X0,Y0,-.1),(X1,Y1,0),lantai,0);kotak('langit',(X0,Y0,Z),(X1,Y1,Z+.1),mat('langit','#2a2521',.9),0)
    for k in range(5):kotak('balok',(X0,Y0+.6+k*1.4,Z-.18),(X1,Y0+.74+k*1.4,Z),kayu)
    kotak('dW',(X0-.15,Y0,0),(X0,Y1,Z),bata,0);kotak('dS',(X0,Y0-.15,0),(X1,Y0,Z),plas,0)
    # dinding utara: jendela besar
    kotak('ambang',(X0,Y1,0),(X1,Y1+.18,.48),bata,0);kotak('atasU',(X0,Y1,2.75),(X1,Y1+.18,Z),plas,0)
    n=4
    for i in range(n+1):x=X0+(X1-X0)*i/n;kotak('tiang',(x-.035,Y1+.02,.48),(x+.035,Y1+.12,2.75),besi)
    kotak('palang',(X0,Y1+.03,2.05),(X1,Y1+.10,2.10),besi);kotak('kusen',(X0,Y1-.12,.46),(X1,Y1+.03,.50),kayu)
    k=kotak('kacaU',(X0,Y1+.07,.5),(X1,Y1+.074,2.75),kaca_mat(),0);k.visible_shadow=False;tetes(X0,X1,.5,2.7,Y1+.075,1500)
    # dinding timur: pintu kaca di y -1.3..-.35
    kotak('dT1',(X1,Y0,0),(X1+.15,-1.55,Z),plas,0);kotak('dT2',(X1,-.45,0),(X1+.15,Y1,Z),bata,0);kotak('dT3',(X1,-1.55,2.3),(X1+.15,-.45,Z),plas,0)
    pv=link(bpy.data.objects.new('engsel',None));pv.location=(X1+.05,-1.52,0)
    for a,b in (((0,0,.02),(.04,.07,2.26)),((0,.97,.02),(.04,1.04,2.26)),((0,.07,.02),(.04,.97,.24)),((0,.07,2.14),(.04,.97,2.26)),((0,.07,.98),(.04,.97,1.03))):
        o=kotak('pintu',a,b,kayu);o.parent=pv
    o=kotak('kacaP',(.018,.07,.24),(.022,.97,2.14),kaca_mat(),0);o.parent=pv
    for sx in(-.05,.09):o=silinder('gagang',(sx,.93,1.05),.011,.34,mat('kuningan','#b08a4a',.25,1));o.parent=pv
    # konter barat + rak
    kotak('konter',(X0+.75,-2.6,0),(X0+1.25,1.1,1.02),pbr('konterkayu','wood_table_001',.8,darken=.55));kotak('kontertop',(X0+.70,-2.65,1.02),(X0+1.32,1.15,1.07),mat('batu','#1c1c1f',.18,coat=.4),.008)
    for z in(1.55,1.95,2.35):
        kotak('rak',(X0,-2.4,z),(X0+.26,.9,z+.035),kayu);rd=random.Random(int(z*100));y=-2.3
        while y<.8:
            t=rd.random();c=rd.choice(['#d9d2c4','#8c5a3a','#c9a063','#3d4a44','#7a2f26','#e9e3d6'])
            if t<.6:h=rd.uniform(.08,.2);r=rd.uniform(.03,.055);silinder('toples',(X0+.13,y,z+.035+h/2),r,h,mat('kr'+c,c,.3,coat=.3),20,.006)
            y+=rd.uniform(.12,.2)
        ml=mat('led','#ffb468',emit=7);ml.cycles.emission_sampling='NONE';s=kotak('led',(X0+.02,-2.4,z-.012),(X0+.05,.9,z-.004),mat('led','#ffb468',emit=7),0)
    aset('CoffeeCart_01',(X0+.42,-.2,0),90,.95);aset('CashRegister_01',(X0+1.0,.70,1.07),90,.62)
    for i,(y,h) in enumerate([(-.9,0),(-1.02,.0),(-.78,0)]):cangkir((X0+1.05,y,1.07),0,1,False)
    aset('potted_plant_04',(X0+1.05,-1.6,1.07),0,1);aset('strawberry_chocolate_cake',(X0+1.0,-.45,1.09),20,.9)
    # papan menu
    pm=mat('papan','#101312',.8);kotak('menu',(X0+.28,-2.1,2.52),(X0+.31,-.5,3.05),pm)
    # lampu gantung
    for x,y,p in((0,.15,52),(-2.0,1.75,26),(1.95,1.85,26),(-1.95,-1.3,24)):
        aset('hanging_industrial_lamp',(x,y,1.98),0,.72) if 0 else None
        silinder('kabel',(x,y,2.72),.006,.86,besi,8);sd=loft('kap',[ring(h,r,r,0,40) for r,h in((.03,.20),(.05,.19),(.09,.15),(.17,.05),(.19,0),(.185,0),(.165,.045),(.085,.14))],besi,sub=1);sd.location=(x,y,2.12);mt=mat('kapdlm','#e8c48a',.5)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,location=(x,y,2.17),segments=20,ring_count=12);bo=mat('bohlam','#ffc070',emit=28);bo.cycles.emission_sampling='NONE';bpy.context.object.data.materials.append(bo)
        lampu((x,y,2.10),(x,y,0),p,.16,(1,.70,.40),'SPOT',128).visible_glossy=False
    # meja utama
    oak=pbr('mejakayu','oak_veneer_01',1.6,rough=.6,darken=.55,tint='#e0b48a',coat=.25)
    silinder('meja',(0,.18,TZ-.018),.60,.036,oak,96,.008);silinder('kaki',(0,.18,.37),.035,.70,besi);silinder('alas',(0,.18,.012),.27,.024,besi,64,.006)
    for n_ in kursi:(x,y),yw=KURSI[n_];a=math.radians(yw);aset('dining_chair_02',(x+math.sin(a)*.05,y-math.cos(a)*.05,0),yw+180,.93)
    if catur:papan_catur((-.30,.02,TZ),-72)
    # tamu & meja lain
    for x,y in((-2.0,1.75),(1.95,1.85)):
        silinder('meja2',(x,y,TZ-.018),.40,.036,oak,64,.008);silinder('kaki2',(x,y,.37),.03,.70,besi);silinder('alas2',(x,y,.012),.22,.024,besi);cangkir((x-.1,y-.08,TZ),.5);aset('potted_plant_04',(x+.1,y+.12,TZ),0,.8)
        for sg in(1,-1):aset('dining_chair_02',(x+sg*.72,y,0),90*sg+0,.93)
    aset('pachira_aquatica_01',(9,9,-9),0,1) if 0 else None
    aset('potted_plant_01',(2.75,2.3,0),30,1.25);aset('potted_plant_02',(-.02,2.62,.50),0,.55);aset('standing_chalkboard_01',(2.75,-.05,0),-120,.85)
    aset('hanging_picture_frame_02',(3.28,.9,1.55),-90,.8);aset('wall_clock',(3.27,1.75,2.0),-90,1.0);aset('book_encyclopedia_set_01',(-3.2+.0,2.72,.50),0,.6)
    # cahaya pengisi / rim (tak terlihat kamera)
    lampu((-1.6,-3.0,2.5),(0,.2,1.1),70,1.6,(1,.80,.58));lampu((2.4,-2.6,2.2),(0,.2,1.1),46,1.2,(1,.72,.48))
    lampu((-2.2,2.6,2.5),(0,.1,1.15),46,.7,(.62,.76,1));lampu((2.4,2.6,2.5),(0,.1,1.15),46,.7,(.70,.80,1));lampu((X0+.6,-.8,2.9),(X0+.6,-.8,0),24,1.5,(1,.74,.46))
    if parkir:luar_kafe(ramai)
    else:bokeh(16)
def luar_kafe(ramai=False):
    asp=pbr('aspal','asphalt_02',.35,rough=.38,darken=.45);kotak('aspal',(-18,3.09,-.32),(18,30,-.12),asp,0);kotak('trotoar',(-18,3.08,-.2),(18,4.3,-.02),pbr('trot','concrete_pavement',.5,darken=.5,rough=.6),0)
    
    for n,x,y,r in (('m3',-1.75,7.6,24),('innova',1.15,7.9,24))+((('agya',4.0,8.0,24),('avanza',-4.7,7.9,24)) if ramai else ()):a=mobil.buat(n,2.5);a.location=(x,y,-.12);a.rotation_euler=(0,0,math.radians(r))

    bokeh(24);lampu((-1,5.2,4.2),(-1,7.6,.5),260,.8,(1,.80,.55));lampu((4,8,5),(1.4,7.6,.4),240,.6,(.75,.85,1))
def fasad():
    d=mat('fasad','#1a1816',.7);kotak('fas',(-6.5,3.081,2.76),(6.2,3.2,4.6),pbr('fbata','dark_brick_wall',.45,darken=1.3),0);kotak('fasL',(-6.5,3.081,-.1),(-3.63,3.2,2.76),pbr('fbata','dark_brick_wall',.45),0);kotak('fasR',(3.45,3.081,-.1),(6.2,3.2,2.76),pbr('fbata','dark_brick_wall',.45),0)
    kotak('kanopi',(-3.9,3.2,2.72),(3.6,4.15,2.80),d);m=mat('neon','#ffb54a',emit=9);teks('KOPI MALAM',(-.1,3.30,3.05),(math.pi/2,0,math.pi),.62,m,.02,W+'/rg/RG/assets/fonts/Cinzel-Bold.ttf')
    for x in(-3,-1,1,3):lampu((x,3.9,2.7),(x,3.7,0),26,.1,(1,.72,.42),'SPOT',110)
    aset('potted_plant_01',(-3.3,3.6,-.02),0,1.3);aset('planter_box_01',(3.2,3.6,-.02),0,1.2);aset('street_lamp_01',(-5.4,5.2,-.1),0,1.15);lampu((-5.4,5.2,4.2),(-3,7,0),420,.25,(1,.74,.42),'SPOT',150)
def papan_catur(loc,rz):
    """papan + bidak dari Poly Haven, semua bidak bisa digerakkan satu per satu"""
    if 'chess_set_ok' in bpy.data.collections:return
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{PH}/models/chess_set/chess_set.gltf');new=[o for o in bpy.data.objects if o not in a];r=link(bpy.data.objects.new('catur',None))
    for o in new:
        if o.parent is None:o.parent=r
    r.scale=(.66,)*3;r.location=loc;r.rotation_euler=(0,0,math.radians(rz));return r
