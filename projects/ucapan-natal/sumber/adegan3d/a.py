from base import *
FT='/tmp/claude-0/s/483400124632/scratchpad/natal3d/Cinzel-bersih.ttf'
def rnd(s):random.seed(s)
def M(n,c,r=.5,m=0.,**k):return K.mat_basic(n,c,rough=r,metal=m,**k)
def gold():return M('emas',(.83,.56,.18),.25,1.)
def flicker(l,e,dur,t0=0,seed=1,amp=.12):
    rnd(seed);key(l.data,'energy',[(max(0,t0-.05),0)] * (t0>0)+[(t0+.12+i*.17,e*(1+random.uniform(-amp,amp))) for i in range(int((dur-t0)/.17)+2)])
def flame(loc,h=.05,dur=5,t0=0,seed=1,e=6,col=(1,.62,.25)):
    m=K.mat_emit('api%d'%seed,(1,.42,.08),5);m2=K.mat_emit('inti%d'%seed,(1,.78,.42),9)
    pr=lambda s:[(0,0)]+[(h*.26*s*math.sin(math.pi*v**.62)*(1-v*.35),h*v*s) for v in [i/14 for i in range(1,14)]]+[(0,h*s)]
    p=empty(loc);a=lathe('f',pr(1),m,24,loc);b=lathe('f2',pr(.55),m2,24,(loc[0],loc[1],loc[2]+h*.06));bpy.context.view_layer.update()
    for o in(a,b):parent(o,p);o.visible_shadow=False
    rnd(seed*7);ks=[]
    if t0>0:ks=[(0,(.001,.001,.001)),(t0,(.001,.001,.001))]
    ks+=[(t0+.15+i*.16,(1+random.uniform(-.08,.08),)*2+(1+random.uniform(-.13,.13),)) for i in range(int((dur-t0)/.16)+2)]
    key(p,'scale',ks);key(p,'rotation_euler',[(i*.3,R(random.uniform(-7,7))) for i in range(int(dur/.3)+2)],0)
    l=K.light_point('l',(loc[0],loc[1],loc[2]+h*.6),e,col,.015);flicker(l,e,dur,t0,seed);return p
def wax(loc,r,h,col,seed=1):
    rnd(seed);m=M('lilin%d'%seed,col,.42);b=K._bsdf(m)
    try:b.inputs['Subsurface Weight'].default_value=.35;b.inputs['Subsurface Radius'].default_value=(.03,.015,.008)
    except KeyError:pass
    lathe('lilin',[(0,0),(r,0),(r*1.01,h*.5),(r,h*.97),(r*.93,h),(r*.7,h*.985),(0,h*.96)],m,40,loc)
    for i in range(4):
        a=random.uniform(0,6.28);L=h*random.uniform(.15,.55)
        tube('tetes',[(loc[0]+r*math.cos(a),loc[1]+r*math.sin(a),loc[2]+h*.98),(loc[0]+r*1.02*math.cos(a),loc[1]+r*1.02*math.sin(a),loc[2]+h*.98-L)],r*.13,m)
    K.cylinder('sumbu',(loc[0],loc[1],loc[2]+h*.98),.0022,.02,M('hitam',(.01,.01,.01)))
def person(loc,s,mat,arms=True):
    """figur tanah liat/siluet: jubah + kepala bulat"""
    o=lathe('jubah',[(0,0),(.20,0),(.205,.02),(.185,.3),(.15,.62),(.145,.8),(.165,.98),(.14,1.08),(.06,1.13),(.05,1.17),(0,1.17)],mat,40)
    h=K.sphere('kepala',(0,0,1.33),.175,mat,seg=40);bpy.context.view_layer.update();e=empty()
    for x in(o,h):parent(x,e)
    if arms:
        for sx in(-1,1):
            t=tube('lengan',[(sx*.14,0,1.0),(sx*.21,-.02,.82),(sx*.2,-.07,.62)],.045,mat);parent(t,e)
    e.scale=(s,s,s);e.location=loc;return e

def retak(dur):                                                   # SELAMAT NATAL terbelah
    start();studio(.9);st=K.mat_pbr('batu','marble_cliff_03',.9);g=gold();rnd(3)
    n=13;jag=[(-1.0+2.0*i/(n-1),random.uniform(-.045,.045)) for i in range(n)]
    def slab(up):
        o=[(1.0,.62),(-1.0,.62)] if up else [(1.0,-.62),(-1.0,-.62)]
        prof=jag+o;N=len(prof);v=[(x,-.09,z) for x,z in prof]+[(x,.09,z) for x,z in prof]
        f=[list(range(N)),list(range(2*N-1,N-1,-1))]+[(i,i+N,(i+1)%N+N,(i+1)%N) for i in range(N)]
        m=bpy.data.meshes.new('s');m.from_pydata(v,[],f);m.validate();o=bpy.data.objects.new('slab',m);bpy.context.scene.collection.objects.link(o)
        import bmesh;bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);K._uv_cube(o) if 0 else None
        bpy.context.view_layer.objects.active=o;o.select_set(True);K._uv_cube(o);o.data.materials.append(st);md=o.modifiers.new('b','BEVEL');md.width=.012;md.segments=2;return o
    e1,e2=empty((-1,0,0)),empty((1,0,0))
    for up,e,s,z in((1,e1,'SELAMAT',.31),(0,e2,'NATAL',-.31)):
        a=slab(up);t=text3d(s,(0,-.095,z),.36 if up else .46,g,.03,.006,font=FT);parent(a,e);parent(t,e)
    T=.55
    key(e1,'rotation_euler',[(0,0),(T,0),(T+.16,R(-5.5)),(dur,R(-6.5))],1);key(e2,'rotation_euler',[(0,0),(T,0),(T+.16,R(-6)),(dur,R(-8))],1)
    key(e1,'location',[(0,0),(T,0),(T+.16,.05),(dur,.07)],2);key(e2,'location',[(0,0),(T,0),(T+.2,-.07),(dur,-.13)],2)
    em=bara();K.plane('latar',(0,3.5,0),(14,14),K.mat_pbr('lt','rustic_stone_wall_02',1.,tint=(.10,.10,.12)),rot=(R(90),0,0),uv_scale=(5,5));o=K.plane('bara',(0,.30,-.03),(2.1,.7),em,rot=(R(90),0,0));o.hide_render=True;o.keyframe_insert('hide_render',frame=1);o.hide_render=False;o.keyframe_insert('hide_render',frame=1+T*FPS_())
    gm=K.mat_pbr('kerikil','marble_cliff_03',3)
    for i in range(46):
        x=random.uniform(-1,1);s=random.uniform(.008,.035);o=K.box('k',(x,-.05,0),(s,s*.8,s*.7),gm);vx,vz,vy=random.uniform(-.5,.5),random.uniform(.2,1.5),random.uniform(-1.6,-.2)
        for q in range(9):
            t=max(0,(dur-T)*q/8);o.location=(x+vx*t,-.05+vy*t,vz*t-2.6*t*t);o.rotation_euler=(t*9*vx,t*8,t*5*vz);o.keyframe_insert('location',frame=1+(T+t)*FPS_());o.keyframe_insert('rotation_euler',frame=1+(T+t)*FPS_())
        o.hide_render=True;o.keyframe_insert('hide_render',frame=1);o.hide_render=False;o.keyframe_insert('hide_render',frame=1+T*FPS_())
    K.light_area('k',(-1.8,-2.2,1.8),1.2,130,(1,.85,.65),rot=(R(55),0,R(-40)));K.light_area('r',(2,-.6,1.2),.6,70,(.5,.68,1),rot=(R(70),0,R(75)))
    cam((.15,-5.4,.1),(0,-4.7,0),(0,0,-.08),(0,0,-.1),dur,lens=44,fstop=2.8,focus=(0,-.1,0))
def studio(s=.35,rot=60,bg=(.010,.010,.013)):
    K.world_hdri('brown_photostudio_02',s,rot_deg=rot,bg_strength=0.0)
def bara():
    m=bpy.data.materials.new('bara');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=7;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.7
    c=nt.nodes.new('ShaderNodeValToRGB');el=c.color_ramp.elements;el[0].position=.38;el[0].color=(.02,.002,0,1);el[1].position=.66;el[1].color=(1,.30,.05,1);q=el.new(.52);q.color=(.55,.05,.004,1)
    tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],n.inputs['Vector']);nt.links.new(n.outputs[0],c.inputs[0]);nt.links.new(c.outputs[0],e.inputs[0]);e.inputs[1].default_value=2.6;nt.links.new(e.outputs[0],o.inputs[0]);return m
def fit(asset,loc,rz=0,**k):
    q=K.import_fit(asset,(0,0,0),**k);bpy.context.view_layer.update();e=empty()
    for o in q:parent(o,e)
    e.location=loc;e.rotation_euler=(0,0,R(rz));return e
def FPS_():return bpy.context.scene.render.fps
def papan(dur,t2=1.7):                                              # dua papan kayu bergantung
    start(exposure=.35);studio(.55);w=K.mat_pbr('kayu','wood_table_worn',1.1);ir=M('besi',(.06,.06,.065),.45,1.)
    wall=K.mat_pbr('dinding','rustic_stone_wall_02',1.2,tint=(.6,.6,.62));K.plane('d',(0,1.1,0),(6,6),wall,rot=(R(90),0,0),uv_scale=(3,3))
    for s,z,y,t0,c in(('BOLEH',.42,0,0,(.62,1,.70)),('HARAM',-.30,-.25,t2,(1,.42,.34))):
        p=empty((0,y,z+1.5));b=K.box('p',(0,y,z),(1.25,.07,.44),w,bevel=.012);parent(b,p)
        t=text3d(s,(0,y-.036,z),.30,M('ukir'+s,(.80,.58,.24),.3,1.),.012,.004,font=FT);parent(t,p)
        for sx in(-1,1):
            for i in range(17):
                bpy.ops.mesh.primitive_torus_add(major_radius=.030,minor_radius=.0065,major_segments=20,minor_segments=8,location=(sx*.5,y,z+.25+i*.046),rotation=(R(90),0,R(90*(i%2))));o=bpy.context.object;o.scale=(.72,1.05,1);o.data.materials.append(ir);bpy.ops.object.shade_smooth();parent(o,p)
        A=R(7);key(p,'rotation_euler',[(0,A*.4)]+[(max(.01,t0)+.42*q,A*math.exp(-.35*q)*(-1)**q) for q in range(10)],1)
        key(p,'rotation_euler',[(0,0)]+[(t0+.5*q+.05,R(3.5)*math.exp(-.3*q)*(-1)**q) for q in range(8)],0)
        l=K.light_spot('s',(0,y-1.5,z+1.0),(0,y,z),0,c,46,.6,.12);key(l.data,'energy',[(0,20 if t0 else 0),(t0,20),(t0+.18,330),(dur,300)])
    K.light_area('r',(1.8,.6,1.3),.8,30,(.5,.65,1),rot=(R(60),0,R(110)))
    cam((-.35,-4.2,.1),(.3,-3.9,.05),(0,0,.02),(0,0,-.05),dur,lens=44,fstop=2.4,focus=(0,-.1,.1))
def lilin(dur):                                                   # bentuk berbeda, cahaya yang sama
    start();K.world_color((.006,.006,.009));K.plane('m',(0,0,0),(5,4),K.mat_pbr('meja','wood_table_worn',1.2))
    D=[(-.27,.05,.042,.20,(.86,.80,.66)),(-.12,-.10,.034,.12,(.55,.10,.08)),(.02,.10,.05,.30,(.90,.88,.82)),(.15,-.06,.030,.17,(.16,.28,.42)),(.29,.06,.045,.24,(.30,.42,.22))]
    for i,(x,y,r,h,c) in enumerate(D):
        lathe('tatakan',[(0,0),(r*1.7,0),(r*1.85,.012),(r*1.7,.012),(r*1.5,.006),(0,.006)],M('k%d'%i,(.7,.45,.17),.3,1.),40,(x,y,0));wax((x,y,.006),r,h,c,i+1);flame((x,y,h+.014),.062,dur,.15+.42*i,i+1,2.2)
    K.light_area('r',(-1.2,1.3,.9),.9,7,(.45,.6,1),rot=(R(-60),0,R(40)))
    cam((.42,-1.95,.46),(-.12,-1.70,.36),(.01,0,.19),(.01,0,.19),dur,lens=46,fstop=1.8,focus=(.02,0,.2))
def madinah(dur):                                                 # permukiman bata lumpur di gurun, fajar
    start(exposure=-.2);K.world_sky(5,-28+180,.32,dust=3.2,air=1.4);sand=K.mat_pbr('pasir','sand_01',26,tint=(1,.86,.68))
    K.terrain('gurun',260,220,3.2,.75,(0,60,-.3),sand,flatten_center=1,flat_radius=36);ad=K.mat_pbr('lumpur','clay_plaster',.45,tint=(1,.80,.6));dk=M('gelap',(.012,.008,.006),.9)
    rnd(5);it=[]
    for i in range(34):
        x=random.uniform(-15,15);y=random.uniform(9,44)
        if abs(x)<1.9+y*.02:x+=math.copysign(2.6,x)
        w,d,h=random.uniform(2.4,4.6),random.uniform(2.4,4.6),random.uniform(2.1,3.7);it.append((x,y,h/2,w,d,h,0))
        it.append((x,y,h+.12,w+.12,d+.12,.10,0));it.append((x+random.uniform(-.5,.5),y-d/2-.004,.85,.75,.03,1.7,1));it.append((x+w*.32,y-d/2-.004,h*.66,.34,.03,.42,1))
        for q in range(4):it.append((x-w/2+.4+q*(w-.8)/3,y-d/2-.16,h-.22,.09,.36,.09,0))
    K.boxes_mesh('rumah',it,[ad,dk])
    for x,y,h in((-3.4,8,1.),(4.1,12,.9)):
        for a in('jug_01','wicker_basket_01'):
            try:K.import_fit(a,(x+random.uniform(-.6,.6),y-2.2,0),height=.55)
            except Exception as e:print(a,e)
    K.light_sun((78,0,208-180),2.4,(1,.62,.36),1.2)
    cam((-.9,-3,1.75),(.4,2.2,1.65),(.2,20,2.1),(.1,24,2.2),dur,lens=34,fstop=8)
def ruang(dur,pintu=None):
    ad=K.mat_pbr('dinding','clay_plaster',.6,tint=(1,.82,.63));fl=K.mat_pbr('lantai','brown_mud_dry',1.2,tint=(1,.85,.7));wd=K.mat_pbr('kayu','wood_table_worn',.8)
    K.plane('lantai',(0,0,0),(7,7),fl,uv_scale=(3,3))
    K.boxes_mesh('tembok',[(0,2.0,1.5,5,.25,3,0),(-1.9,1.35,1.5,.25,1.5,3,0),(-1.9,-1.75,1.5,.25,2.7,3,0),(-1.9,.1,2.55,.25,1.1,.9,0),(0,0,3.05,6,6,.1,0),(2.3,0,1.5,.25,5,3,0)],[ad])
    for i in range(6):K.cylinder('balok',(0,-1.8+i*.72,2.92),.065,5,wd,rot=(0,R(90),0))
    d=K.box('daun',(-1.9,.1,1.05),(.06,1.0,2.1),wd,bevel=.01);p=empty((-1.9,.6,1.05));parent(d,p)
    key(p,'rotation_euler',[(0,0)]+([(pintu,0),(pintu+.9,R(-88))] if pintu is not None else []),2)
    K.light_area('luar',(-4.6,-.5,2.6),1.6,480,(1,.80,.55),rot=(0,R(-62),R(6)),spread=60)
def kendi(dur):                                                   # anak yang biasa melayani: kendi, mangkuk, kain
    start(exposure=.1);K.world_color((.02,.022,.03));ruang(dur,-1);wd=K.mat_pbr('k2','wood_table',.9);K.box('meja',(.1,.5,.42),(1.1,.62,.05),wd,bevel=.012)
    for x in(-.42,.62):K.box('kaki',(x,.5,.2),(.06,.5,.4),wd,bevel=.008)
    K.import_fit('brass_pot_01',(-.12,.50,.445),height=.30,rot=(0,0,R(30)))
    b=K.import_fit('wooden_bowl_01',(.24,.42,.445),size=.24)
    aq=K.mat_glass('air',(.8,.92,1),.02);top=K.cylinder('muka',(.24,.42,.485),.082,.003,aq)
    K.import_fit('brass_diya_lantern',(-.42,.62,.445),height=.2)
    K.light_area('isi',(.9,-1.5,1.7),1.2,55,(1,.86,.68),rot=(R(50),0,R(25)));flame((-.42,.55,.66),.04,dur,0,6,3)
    l=K.light_spot('sinar',(-1.4,-1.2,1.9),(.1,.5,.5),0,(1,.80,.52),34,.6,.1);key(l.data,'energy',[(0,40),(dur*.6,160),(dur,170)])
    cam((.75,-1.0,.95),(.45,-.82,.82),(.08,.5,.56),(.12,.47,.55),dur,lens=46,fstop=2.0,focus=(.15,.45,.56))
def sakit(dur,buka=1.25):                                              # anak di pembaringan; pintu terbuka, bangku di sisinya
    start(exposure=.15);K.world_color((.016,.020,.034));ruang(dur,buka)
    fab=K.mat_pbr('kain','denim_fabric_03',2.2,tint=(1.,.62,.42));mat=K.mat_pbr('tikar','fabric_pattern_05',1.0,tint=(.9,.75,.6));pil=K.mat_pbr('bantal','fabric_leather_01',1,tint=(1,.95,.85))
    wd=K.mat_pbr('k2','wood_table',.9);K.box('dipan',(.35,1.05,.2),(1.9,.92,.12),wd,bevel=.015)
    for x in(-.5,1.2):
        for y in(.68,1.42):K.box('kaki',(x,y,.08),(.09,.09,.2),wd,bevel=.01)
    K.box('kasur',(.35,1.05,.31),(1.84,.86,.12),mat,bevel=.05)
    p=K.sphere('bantal',(-.33,1.05,.42),.2,pil);p.scale=(.8,1.45,.36)
    h=K.sphere('kepala',(-.28,1.02,.56),.145,M('kepala',(.012,.012,.014),.32,0,coat=.5));ew=M('mata',(.95,.93,.88),.5)
    hd=empty((-.28,1.02,.56));parent(h,hd);k=.146
    F=Vector((.42,-.66,.62)).normalized();U=Vector((-1,0,0));U=(U-F*U.dot(F)).normalized();Q=F.cross(U)
    for sx in(-1,1):
        pts=[]
        for q in range(11):
            u=(q/10-.5);d=(F+Q*(sx*.36+u*.40)+U*(-.10-.13*math.cos(u*math.pi))).normalized();pts.append(tuple(Vector((-.28,1.02,.56))+d*k))
        t=tube('mata',pts,.0062,ew);parent(t,hd)
    key(hd,'rotation_euler',[(0,0),(buka+.5,0),(buka+1.3,R(-9)),(dur,R(-9))],2)
    import mathutils
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120,y_subdivisions=90,size=1,location=(.52,1.05,.37));b=bpy.context.object
    for v in b.data.vertices:
        x,y=v.co.x*1.5,v.co.y*1.12;r=.20*math.exp(-(y/.25)**2)*(1-.35*max(0,x))+.018*mathutils.noise.fractal(Vector((x*3.5,y*6,2)),.6,2,5)+.012*math.sin(y*26+3*x)*math.exp(-(y/.4)**2)
        fall=max(0,abs(y)-.46);v.co=(x,math.copysign(min(abs(y),.47+fall*.12),y),r-fall*2.4)
    bpy.ops.object.shade_smooth();b.data.materials.append(fab);md=b.modifiers.new('s','SOLIDIFY');md.thickness=.014
    key(b,'scale',[(i*.8,(1,1,1+.035*(i%2))) for i in range(int(dur/.8)+2)])
    K.import_fit('wooden_stool_01',(-.55,.28,0),height=.42);K.box('meja',(-.92,1.5,.25),(.36,.36,.5),wd,bevel=.01)
    lathe('pelita',[(0,0),(.05,0),(.065,.02),(.06,.045),(.03,.05),(0,.046)],M('tanah',(.42,.2,.1),.7),32,(-.92,1.5,.5));flame((-.92,1.45,.55),.05,dur,0,4,3.2)
    K.light_area('bulan',(1.6,-1.8,2.4),1,42,(.50,.64,1),rot=(R(45),0,R(35)))
    cam((1.0,-1.55,1.35),(.45,-1.75,1.12),(-.05,1.0,.5),(-.3,.72,.44),dur,lens=33,fstop=2.8,focus=(-.25,.9,.5))
def iringan(dur):                                                 # iringan jenazah melintas saat senja
    start(exposure=.1);K.world_hdri('kiara_1_dawn',.42,rot_deg=100,tint=(1,.62,.40));sand=K.mat_pbr('pasir','sand_01',30,tint=(1,.8,.6));K.terrain('g',240,200,3.6,.7,(0,70,-.2),sand,flatten_center=1,flat_radius=48)
    K.light_sun((-78,0,24),4.2,(1,.50,.20),1.5);dk=M('jubah',(.055,.042,.034),.9);kn=M('kain',(.62,.58,.50),.9);wd=K.mat_pbr('k','wood_table_worn',1)
    g=empty();rnd(2)
    def add(x,y,s,ph,m=dk):
        p=person((x,y,0),s,m);p.parent=g
        for i in range(int(dur/.28)+3):p.location=(x,y,.028*(i%2));p.rotation_euler=(0,R(3+2*(i%2)),R(90+2*(-1)**i));p.keyframe_insert('location',frame=1+(i*.28+ph)*FPS_());p.keyframe_insert('rotation_euler',frame=1+(i*.28+ph)*FPS_())
    for x in(-1.0,1.0):
        for y in(-.36,.36):add(x,y,1.12,.05+.1*(x>0)+.06*(y>0))
    for i,(x,y) in enumerate(((-2.1,.1),(-2.8,-.45),(-3.0,.6),(-3.8,.1),(2.1,.0))):add(x,y,random.uniform(.98,1.15),.09*i)
    for y in(-.3,.3):b=K.cylinder('pikul',(0,y,1.60),.035,2.9,wd,rot=(0,R(90),0));b.parent=g
    b=K.box('usungan',(0,0,1.64),(1.9,.62,.06),wd,bevel=.01);b.parent=g
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90,y_subdivisions=50,size=1,location=(0,0,1.68));c=bpy.context.object;import mathutils
    for v in c.data.vertices:
        x,y=v.co.x*2.0,v.co.y*1.25;f=max(0,abs(y)-.33);r=.20*math.exp(-(y/.2)**2)*(1 if abs(x)<.8 else max(0,1-(abs(x)-.8)/.18))+.02*mathutils.noise.noise(Vector((x*4,y*5,0)));v.co=(x,math.copysign(min(abs(y),.34),y),r-f*1.25+.02*math.sin(x*18)*(f>0))
    bpy.ops.object.shade_smooth();c.data.materials.append(kn);c.parent=g
    key(g,'location',[(0,(-3.0,13,0)),(dur,(1.6,13,0))],interp='LINEAR')
    cam((0,1.2,1.5),(.25,2.2,1.4),(0,13,2.1),(.2,13,2.0),dur,lens=58,fstop=4,focus=(0,13,1.4))
def patung(dur,t1=2.9):                                              # sosok berbeda warna, bayangan manusia yang sama
    start();studio(.10);K.plane('m',(0,0,0),(6,3),K.mat_pbr('meja','wood_table_worn',1.));w=K.mat_pbr('plester','worn_plaster_wall',.7,tint=(.95,.9,.82));K.plane('d',(0,.75,1.5),(6,4),w,rot=(R(90),0,0),uv_scale=(2,1.4))
    C=[(.50,.17,.08),(.12,.20,.34),(.72,.62,.44),(.10,.22,.13),(.30,.10,.16)]
    for i,c in enumerate(C):
        m=K.mat_pbr('tl%d'%i,'clay_plaster',1.4,tint=tuple(q*1.6 for q in c));e=person((-.44+.22*i,.08*(i%2),0),.30 if i!=2 else .33,m);key(e,'rotation_euler',[(0,R(-10+7*i)),(dur,R(10-4*i))],2)
    l=K.light_spot('utama',(0,-2.6,.30),(0,.7,.42),0,(1,.80,.52),62,.35,.02);key(l.data,'energy',[(0,0),(t1,0),(t1+.9,300),(dur,320)])
    l=K.light_spot('awal',(1.3,-.6,1.5),(0,.1,.2),45,(.55,.7,1),46,.8,.15);key(l.data,'energy',[(0,60),(t1,60),(t1+1,12)])
    cam((.45,-1.95,.42),(0,-2.35,.52),(.1,.1,.24),(0,.3,.42),dur,lens=40,fstop=2.8,focus=(0,.1,.3))
def yerusalem(dur,buka=1.6):                                          # tembok kota & gerbang yang terbuka
    start(exposure=-.1);K.world_sky(7,160,.34,dust=2.6,air=1.3);st=K.mat_pbr('batu','large_sandstone_blocks_01',.34,tint=(1,.90,.74));wd=K.mat_pbr('pintu','wood_table_worn',.8,tint=(.65,.55,.45));ir=M('besi',(.05,.05,.055),.5,1.)
    gr=K.mat_pbr('jalan','cobblestone_floor_08',9,tint=(1,.9,.76));K.plane('g',(0,20,0),(120,120),gr,uv_scale=(1,1))
    it=[]
    def wall(x0,x1,h,y=10,d=1.6):
        it.append(((x0+x1)/2,y,h/2,x1-x0,d,h,0));n=int((x1-x0)/1.25)
        for i in range(n):it.append((x0+.62+i*(x1-x0-.6)/max(1,n-1),y-d/2+.25,h+.38,.68,.45,.76,0))
    wall(-30,-4.2,7.2);wall(4.2,30,7.2);wall(-4.3,-1.75,9.6,9.6,2.6);wall(1.75,4.3,9.6,9.6,2.6);it.append((0,10,7.0,3.7,1.8,3.2,0))
    for i in range(4):it.append((-1.3+i*.87,9.4,9.0,.55,.45,.7,0))
    N=9                                                                 # lengkung gerbang
    for i in range(N):
        a=math.pi*(i+.5)/N;it.append((1.95*math.cos(a),9.05,3.75+1.95*math.sin(a),.55,.5,.62,0))
    K.boxes_mesh('tembok',it,[st])
    rnd(4);cit=[]
    for i in range(46):
        x=random.uniform(-15,15);y=random.uniform(17,42);h=random.uniform(4,7.5)+max(0,y-20)*.24;w=random.uniform(2.5,4.5);cit.append((x,y,h/2,w,w,h,0))
        if random.random()<.34:K.sphere('kubah',(x,y,h),w*.40,st,seg=32)
        cit.append((x-.5,y-w/2-.01,h*.75,.4,.03,.7,1))
    K.boxes_mesh('kota',cit,[st,M('jendela',(.02,.014,.01),.8)])
    for sx in(-1,1):
        p=empty((sx*1.72,9.5,2.6))
        d=K.box('daun',(sx*.87,9.5,2.75),(1.68,.16,5.5),wd,bevel=.02);parent(d,p)
        for z in(.7,1.9,3.1,4.3):b=K.box('b',(sx*.87,9.40,z),(1.66,.05,.12),ir,bevel=.01);parent(b,p)
        for z in(.7,1.9,3.1,4.3):
            for q in range(4):n=K.sphere('paku',(sx*(.25+.4*q),9.37,z),.045,ir,seg=12);parent(n,p)
        key(p,'rotation_euler',[(0,0),(buka,0),(buka+2.4,R(82*sx)*-1*-1 if sx>0 else R(-82))],2)
    l=K.light_area('dalam',(0,14,3.5),4,0,(1,.72,.40),rot=(R(90),0,0));key(l.data,'energy',[(0,200),(buka,200),(buka+2,2600)])
    K.light_sun((62,0,-38),3.2,(1,.70,.45),1.)
    cam((-1.6,-7.5,1.5),(.2,-1.6,1.6),(0,10,4.6),(0,10,4.0),dur,lens=29,fstop=8)
def gulungan(dur):                                                # piagam jaminan terbuka, lalu disegel
    from PIL import Image,ImageDraw,ImageFont
    W,H=1100,1800;tx=K.ph_texture('worn_plaster_wall','2k')['diff'];im=Image.open(tx).convert('L').resize((W,H));im=Image.merge('RGB',[im.point(lambda v,a=a:int(min(255,(v*.35+165)*a))) for a in(1.0,.86,.62)])
    d=ImageDraw.Draw(im);f=ImageFont.truetype(FT,92);rnd(8)
    for i,s in enumerate(('JAMINAN','KEAMANAN')):d.text((W/2,170+i*110),s,font=f,anchor='mm',fill=(74,34,16))
    d.line([(180,365),(W-180,365)],fill=(120,60,30),width=5)
    for r in range(19):
        y=450+r*58;x=150
        while x<W-170:
            w=random.randint(30,120);pts=[(x+q*5,y+random.uniform(-9,9)) for q in range(w//5)];d.line(pts,fill=(70,44,28),width=5,joint='curve');x+=w+26
    p='/tmp/claude-0/s/483400124632/scratchpad/natal3d/piagam.png';im.save(p)
    start(exposure=.1);K.world_color((.012,.010,.010));K.plane('m',(0,0,0),(5,5),K.mat_pbr('meja','wood_table_worn',1.3))
    m=bpy.data.materials.new('perkamen');m.use_nodes=True;nt=m.node_tree;b=K._bsdf(m);t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.75
    L,w,N=1.42,.86,96;y0=.70;roll=[(0,y0-.05),(.15,y0-.10),(dur*.66,y0-L+.02),(dur,y0-L)]
    def pos(t):
        for (a,x),(c,z) in zip(roll,roll[1:]):
            if a<=t<=c:u=(t-a)/(c-a);u=u*u*(3-2*u);return x+(z-x)*u
        return roll[-1][1]
    for i in range(N):
        v0,v1=i/N,(i+1)/N;ya,yb=y0-L*v0,y0-L*v1;zz=lambda y:.012+.006*math.sin(y*7)
        me=bpy.data.meshes.new('s');me.from_pydata([(-w/2,ya,zz(ya)),(w/2,ya,zz(ya)),(w/2,yb,zz(yb)),(-w/2,yb,zz(yb))],[],[(3,2,1,0)]);uv=me.uv_layers.new();
        for lp,c in zip(uv.data,((0,1-v1),(1,1-v1),(1,1-v0),(0,1-v0))):lp.uv=c
        o=bpy.data.objects.new('s',me);bpy.context.scene.collection.objects.link(o);me.materials.append(m)
        if ya<y0-.06:
            fr=next((q for q in range(int(dur*FPS_())+3) if pos(q/FPS_())<=ya),9999);o.hide_render=True;o.keyframe_insert('hide_render',frame=0);o.hide_render=False;o.keyframe_insert('hide_render',frame=1+fr)
    wd=K.mat_pbr('rol','wood_table',2);br=M('kuningan',(.78,.50,.17),.25,1.)
    def rod(r):
        e=empty();c=K.cylinder('r',(0,0,0),r,w+.02,m,rot=(0,R(90),0));parent(c,e);c=K.cylinder('r',(0,0,0),.02,w+.26,wd,rot=(0,R(90),0));parent(c,e)
        for sx in(-1,1):c=K.sphere('u',(sx*(w/2+.14),0,0),.036,br);parent(c,e)
        return e
    a=rod(.034);a.location=(0,y0,.04);e=rod(.062);key(e,'location',[(q/FPS_(),(0,pos(q/FPS_()),.062)) for q in range(int(dur*FPS_())+2)],interp='LINEAR');key(e,'rotation_euler',[(q/FPS_(),(y0-pos(q/FPS_()))/.055) for q in range(int(dur*FPS_())+2)],0,'LINEAR')
    sm=M('lak',(.36,.02,.018),.28,coat=.6);s=empty((.20,-.52,.02));ts=dur*.72
    o=lathe('segel',[(0,.028),(.05,.026),(.062,.036),(.078,.034),(.09,.018),(.094,0)],sm,40,(.20,-.52,.012));parent(o,s);q=text3d('U',(.20,-.52,.042),.075,sm,.004,.002,rot=(0,0,0),font=FT);parent(q,s)
    key(s,'location',[(0,.9),(ts,.9),(ts+.18,.012),(dur,.012)],2)
    for x in(o,q):
        x.hide_render=True;x.keyframe_insert('hide_render',frame=0);x.hide_render=False;x.keyframe_insert('hide_render',frame=1+ts*FPS_())
    K.light_area('k',(-1.3,.6,1.6),.7,42,(1,.78,.50),rot=(R(-20),R(-38),0));K.light_area('r',(1.5,.9,1.),.7,14,(.5,.65,1),rot=(R(-35),R(50),0));flame((-.62,.62,.14),.06,dur,0,3,3.);wax((-.62,.62,0),.04,.13,(.88,.82,.68),3)
    cam((.10,-1.75,1.55),(0,-1.55,1.42),(0,.18,0),(0,-.12,0),dur,lens=42,fstop=2.8,focus=(0,0,.02))
def harta(dur,t2=1.12,t3=2.25):                                        # jiwa, harta, rumah & gereja
    start(exposure=.05);K.world_color((.008,.008,.011));K.plane('m',(0,0,0),(9,4),K.mat_pbr('meja','wood_table_worn',1.));cl=K.mat_pbr('tl','clay_plaster',1.3,tint=(1,.62,.42))
    person((-1.15,0,0),.36,cl);person((-.98,.12,0),.25,K.mat_pbr('tl2','clay_plaster',1.3,tint=(1,.85,.65)));person((-1.35,.10,0),.31,K.mat_pbr('tl3','clay_plaster',1.3,tint=(.7,.6,.6)))
    fit('treasure_chest',(0,.12,-.052),174,size=.52);g=gold();rnd(3)
    for i in range(70):
        a=random.uniform(0,6.28);r=random.uniform(0,.24)**1;K.cylinder('koin',(r*1.3*math.cos(a),-.24+r*.55*math.sin(a),.004+.007*random.randint(0,3)),.021,.004,g,verts=28,rot=(R(random.uniform(-14,14)),R(random.uniform(-14,14)),0),bevel=.0008)
    for i in range(120):K.cylinder('koin',(random.uniform(-.13,.13),.12+random.uniform(-.055,.055),.115+random.uniform(0,.035)),.021,.004,g,verts=28,rot=(R(random.uniform(-40,40)),R(random.uniform(-40,40)),0),bevel=.0008)
    st=K.mat_pbr('batu','large_sandstone_blocks_01',2.2,tint=(1,.9,.76));rf=M('atap',(.28,.09,.05),.7);dk=K.mat_emit('jd',(1,.6,.22),5)
    X=1.18
    K.boxes_mesh('gereja',[(X,.05,.16,.26,.40,.32,0),(X,-.17,.27,.15,.12,.54,0),(X,-.232,.09,.07,.006,.17,1),(X,-.232,.40,.035,.006,.07,1),(X+.131,.0,.19,.004,.045,.11,1),(X+.131,.13,.19,.004,.045,.11,1),(X-.34,.0,.10,.24,.26,.20,0),(X-.34,-.133,.075,.055,.005,.13,1),(X-.42,-.133,.13,.04,.005,.045,1)],[st,dk])
    def roof(x,y,z,w,l,h):
        me=bpy.data.meshes.new('a');me.from_pydata([(x-w/2,y-l/2,z),(x+w/2,y-l/2,z),(x,y-l/2,z+h),(x-w/2,y+l/2,z),(x+w/2,y+l/2,z),(x,y+l/2,z+h)],[],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)]);o=bpy.data.objects.new('a',me);bpy.context.scene.collection.objects.link(o);me.materials.append(rf)
    roof(X,.05,.32,.31,.44,.14);roof(X-.34,0,.20,.30,.32,.11);lathe('menara',[(.105,0),(0,.19)],rf,4,(X,-.17,.54))
    c=empty((X,-.17,.76));o=K.box('s',(X,-.17,.76),(.010,.010,.09),g);o=K.box('s',(X,-.17,.775),(.052,.010,.010),g)
    for x,t,cl2 in((-1.15,0,(1,.8,.55)),(0,t2,(1,.8,.5)),(X-.12,t3,(1,.82,.6))):
        l=K.light_spot('s',(x+.5,-1.2,1.5),(x,0,.15),0,cl2,30,.7,.06);key(l.data,'energy',[(0,0),(max(.01,t),0),(t+.3,110),(dur,110)])
    K.light_area('r',(0,1.6,1.),3,16,(.45,.6,1),rot=(R(-65),0,0))
    c,f=cam((-1.0,-1.75,.62),(1.15,-1.75,.70),(-1.15,0,.24),(X-.12,0,.32),dur,lens=44,fstop=2.4)
    tg=c.constraints[0].target
    for o,P in((c,((-1.0,-1.75,.62),(.12,-1.75,.62),(X,-1.95,.72))),(tg,((-1.15,0,.24),(0,0,.16),(X-.12,0,.32))),(f,((-1.15,0,.24),(0,-.1,.12),(X-.12,-.1,.3)))):
        o.animation_data_clear();key(o,'location',[(0,P[0]),(t2-.25,P[0]),(t2+.25,P[1]),(t3-.25,P[1]),(t3+.3,P[2]),(dur,P[2])])
S=dict(retak=(1.62,12),papan=(3.72,8),lilin=(4.8,8),madinah=(2.2,8),kendi=(2.85,8),sakit=(4.8,8),iringan=(5.62,8),patung=(6.06,8),yerusalem=(5.07,8),gulungan=(3.95,10),harta=(4.48,10))
if __name__=='__main__':
    import base
    mode,names=sys.argv[1],sys.argv[2].split(',') if len(sys.argv)>2 else list(S)
    for n in names:
        d,f=S[n];base.FPS=f
        import time;t=time.time();globals()[n](d);bpy.context.scene.render.fps=f
        if mode=='uji':
            s=bpy.context.scene;s.render.resolution_percentage=45;s.cycles.samples=16;N=int(d*f);render(n,d,[int(1+N*q) for q in(.12,.55,.95)],'/tmp/claude-0/s/483400124632/scratchpad/natal3d/uji')
        else:render(n,d)
        print('##',n,round(time.time()-t,1),flush=True)
