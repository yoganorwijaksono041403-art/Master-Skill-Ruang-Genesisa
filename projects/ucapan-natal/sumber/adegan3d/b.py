import a,base
from a import *
ADA='/tmp/claude-0/s/483400124632/scratchpad/natal3d/'
def buku(loc,w=.34,h=.46,kitab=True):
    """kitab terbuka di atas rehal; halaman melengkung bergaris hiasan (tanpa meniru teks ayat)"""
    from PIL import Image,ImageDraw
    p=ADA+'halaman.png';im=Image.new('RGB',(700,950),(243,233,208));d=ImageDraw.Draw(im);d.rectangle([48,48,652,902],outline=(168,120,40),width=9);d.rectangle([68,68,632,882],outline=(28,92,66),width=5);random.seed(3)
    for r in range(13):
        y=130+r*56;x=100
        while x<590:ww=random.randint(26,84);d.line([(x+q*4,y+7*math.sin(q*.9+r)) for q in range(ww//4)],fill=(60,48,36),width=6);x+=ww+15
        d.ellipse([595,y-9,613,y+9],outline=(168,120,40),width=4)
    im.save(p);m=bpy.data.materials.new('hal');m.use_nodes=True;nt=m.node_tree;b=K._bsdf(m);t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.7
    pg=M('tepi',(.80,.72,.55),.8);cv=M('sampul',(.02,.10,.06),.4);wd=K.mat_pbr('rehal','wood_table',1.6);e=empty()
    for sx in(-1,1):
        N=22;prof=lambda u:.075*math.sin(math.pi*min(1,u*1.12))**.8*(1-u*.35)+u*.115
        for mat,off,k in((m,0,1),(pg,-.035,1.0),(cv,-.042,1.05)):
            me=bpy.data.meshes.new('h');v=[];f=[]
            for i in range(N+1):
                u=i/N;x=sx*w*u*k;z=prof(u)+off*(1 if mat is m else 1);v+=[(x,-h/2*k,z),(x,h/2*k,z)]
            for i in range(N):f.append((2*i,2*i+2,2*i+3,2*i+1) if sx>0 else (2*i,2*i+1,2*i+3,2*i+2))
            me.from_pydata(v,[],f);uv=me.uv_layers.new()
            for pl in me.polygons:
                pl.use_smooth=True
                for li in pl.loop_indices:
                    vi=me.loops[li].vertex_index;u=(vi//2)/N;uv.data[li].uv=(u if sx>0 else 1-u,vi%2)
            o=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(o);me.materials.append(mat)
            if mat is not m:md=o.modifiers.new('s','SOLIDIFY');md.thickness=.034 if mat is pg else .008
            parent(o,e)
        o=K.box('rehal',(sx*.10,0,-.12),(.46,h*.86,.018),wd,bevel=.006,rot=(0,R(-34*sx),0));parent(o,e)
    e.location=loc;e.rotation_euler=(R(24),0,0);return e
def kacatipis():
    m=bpy.data.materials.new('kaca');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');x=nt.nodes.new('ShaderNodeMixShader');f=nt.nodes.new('ShaderNodeLayerWeight');f.inputs[0].default_value=.22
    a_=nt.nodes.new('ShaderNodeBsdfTransparent');a_.inputs[0].default_value=(.97,.98,1,1);g_=nt.nodes.new('ShaderNodeBsdfGlossy');g_.inputs['Roughness'].default_value=.02;nt.links.new(f.outputs['Fresnel'],x.inputs[0]);nt.links.new(a_.outputs[0],x.inputs[1]);nt.links.new(g_.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0]);return m
def gereja_(X=0,Y=0):
    st=K.mat_pbr('batu','large_sandstone_blocks_01',.5,tint=(1,.90,.74));st2=K.mat_pbr('batu2','sandstone_blocks_05',.6,tint=(1,.92,.8));dk=M('gelap',(.02,.014,.01),.9)
    it=[(-3.3,0,3.2,3.0,1.2,6.4,0),(3.3,0,3.2,3.0,1.2,6.4,0),(0,0,5.4,3.7,1.2,2.0,0),(0,0,6.6,9.8,1.35,.28,1),(-4.95,0,3.6,.5,1.5,7.2,1),(4.95,0,3.6,.5,1.5,7.2,1)]
    N=13
    for rr,yy,mi in((1.62,-.58,1),(1.95,-.66,1),(2.28,-.74,0)):
        for i in range(N):a_=math.pi*(i+.5)/N;it.append((rr*math.cos(a_),yy,3.0+rr*math.sin(a_),.42,.22,.36,mi))
        for sx in(-1,1):it.append((sx*rr,yy,1.5,.24,.24,3.0,mi))
    for i in range(5):it.append((0,-1.0-.42*i,.42-.105*i,7.2+.7*i,.46,.12+.0*i,1));it.append((0,-1.0-.42*i,.18-.05*i,7.2+.7*i,.44,.42-.1*i,1))
    K.boxes_mesh('muka',it,[st,st2,dk]);K.boxes_mesh('puncak',[(0,.1,7.5,4.2,1.0,1.6,0),(0,-.44,7.5,1.3,.1,.9,2)],[st,st2,dk]);K.sphere('kubah',(0,1.4,8.3),1.75,K.mat_pbr('timah','rusty_metal_04',1,tint=(.5,.55,.6)) if 0 else M('timah',(.16,.19,.20),.5,.6))
    g=gold();K.box('s',(0,1.4,10.9),(.10,.10,1.5),g);K.box('s',(0,1.4,11.2),(.80,.10,.10),g)
    return st2
def daun(buka):
    wd=K.mat_pbr('pintu','wood_table_worn',.7,tint=(.75,.6,.48));ir=M('besi',(.05,.05,.055),.45,1.);P=[]
    for sx in(-1,1):
        p=empty((sx*1.5,-.35,0))
        d=K.box('daun',(sx*.75,-.35,2.2),(1.48,.12,4.5),wd,bevel=.02);parent(d,p)
        for z in(.7,2.1,3.5):
            b=K.box('b',(sx*.75,-.42,z),(1.40,.03,.12),ir,bevel=.01);parent(b,p)
            for q in range(5):n=K.sphere('paku',(sx*(.18+.28*q),-.44,z),.035,ir,seg=12);parent(n,p)
        r=None;bpy.ops.mesh.primitive_torus_add(major_radius=.11,minor_radius=.018,location=(sx*.16,-.46,1.7),rotation=(R(90),0,0));r=bpy.context.object;r.data.materials.append(ir);parent(r,p)
        key(p,'rotation_euler',[(t,-sx*R(v)*-1*(1)) for t,v in buka],2);P.append(p)
    return P
def dalam(e):
    K.boxes_mesh('ruangdalam',[(0,9,-.05,8,18,.1,0),(0,9,6.05,8,18,.2,0),(0,.5,5.6,3.4,.3,1.6,0),(-3,9,3,.4,18,6,0),(3,9,3,.4,18,6,0),(0,17.6,3,8,.4,6,0)]+[(sx*1.9,2+2.6*i,2.4,.5,.5,4.8,0) for sx in(-1,1) for i in range(6)],[K.mat_pbr('dl','plastered_stone_wall',.5,tint=(1,.85,.65))])
    l=K.light_area('dl',(0,5,4.6),3,0,(1,.66,.32),rot=(0,0,0));key(l.data,'energy',e);l2=K.light_area('dl2',(0,2.0,2.2),2.2,0,(1,.70,.38),rot=(R(90),0,0));key(l2.data,'energy',[(t,v*.75) for t,v in e])
    rnd(3)
    for i in range(9):flame((random.uniform(-1.2,1.2),9+random.uniform(-.5,.5),1.2+.12*(i%3)),.14,2,0,20+i,2)
def senja(e=.10,k=1.):
    start(exposure=e);K.world_hdri('kiara_1_dawn',.32*k,rot_deg=70);K.plane('halaman',(0,-10,-.03),(60,40),K.mat_pbr('halaman','cobblestone_floor_08',7,tint=(1,.9,.78)))
    K.light_area('langit',(-7,-9,9),5,900*k,(.62,.74,1),rot=(R(40),0,R(-38)))
def undang(dur):                                                  # pintu gereja terbuka, mempersilakan
    senja();gereja_();daun([(0,3),(.5,3),(2.9,80),(dur,84)]);dalam([(0,250),(.5,250),(2.8,1500),(dur,1600)])
    cam((-1.6,-14.5,1.6),(-.2,-9.5,1.7),(0,0,4.3),(0,0,3.3),dur,lens=33,fstop=8)
def sajadah(dur):                                                 # salat di luar: sajadah tergelar di tangga gereja
    senja(.2);gereja_();daun([(0,84),(dur,84)]);dalam([(0,1500),(dur,1500)])
    from PIL import Image,ImageDraw
    p=ADA+'sajadah.png';W,H=700,1250;im=Image.new('RGB',(W,H),(112,16,22));d=ImageDraw.Draw(im);G=(206,164,84);N_=(20,44,58)
    for i,(c,b) in enumerate(((G,14),(N_,34),(G,8),(112,16,22))[0:3]):pass
    d.rectangle([0,0,W,H],fill=N_);d.rectangle([22,22,W-22,H-22],outline=G,width=10)
    for x in range(60,W-40,44):
        for y in(66,H-66):d.polygon([(x,y-17),(x+17,y),(x,y+17),(x-17,y)],fill=G)
    for y in range(110,H-90,44):
        for x in(66,W-66):d.polygon([(x,y-17),(x+17,y),(x,y+17),(x-17,y)],fill=G)
    d.rectangle([110,110,W-110,H-110],fill=(118,18,24),outline=G,width=8);d.polygon([(150,H-150),(150,470),(W/2,190),(W-150,470),(W-150,H-150)],fill=(150,36,36),outline=G);d.line([(150,H-150),(150,470),(W/2,190),(W-150,470),(W-150,H-150)],fill=G,width=9)
    for r in(70,48,26):d.ellipse([W/2-r,640-r,W/2+r,640+r],outline=G,width=6)
    im.save(p);m=bpy.data.materials.new('saj');m.use_nodes=True;nt=m.node_tree;b=K._bsdf(m);t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.95
    L,w,N=1.55,.82,60;y0=-5.2;T=dur*.62
    pos=lambda t:y0+L*(1-(1-min(1,max(0,(t-.12)/T)))**2)
    fr=empty((0,0,0))
    for i in range(N):
        a_,c=y0+L*i/N,y0+L*(i+1)/N;me=bpy.data.meshes.new('s');z=lambda y:.03+.004*math.sin(y*22);me.from_pydata([(-w/2,a_,z(a_)),(w/2,a_,z(a_)),(w/2,c,z(c)),(-w/2,c,z(c))],[],[(0,1,2,3)]);uv=me.uv_layers.new()
        for lp,q in zip(uv.data,((0,i/N),(1,i/N),(1,(i+1)/N),(0,(i+1)/N))):lp.uv=q
        o=bpy.data.objects.new('s',me);bpy.context.scene.collection.objects.link(o);me.materials.append(m);parent(o,fr);f=next((q for q in range(int(dur*FPS_())+3) if pos(q/FPS_())>=a_),0)
        if f>0:o.hide_render=True;o.keyframe_insert('hide_render',frame=0);o.hide_render=False;o.keyframe_insert('hide_render',frame=1+f)
    r=K.cylinder('gul',(0,0,0),.085,w,m,rot=(0,R(90),0));n=int(dur*FPS_())+2;key(r,'location',[(q/FPS_(),(0,pos(q/FPS_())+.03,.03+.085*max(.05,1-(pos(q/FPS_())-y0)/L))) for q in range(n)],interp='LINEAR');key(r,'scale',[(q/FPS_(),(max(.05,1-(pos(q/FPS_())-y0)/L),)*2+(1,)) for q in range(n)],interp='LINEAR')
    K.light_area('ls',(1.6,-6.4,2.6),1,60,(1,.80,.56),rot=(R(28),R(28),0))
    cam((.75,-7.6,1.55),(.45,-7.2,1.35),(0,-3.2,1.05),(0,-3.0,1.1),dur,lens=30,fstop=4,focus=(0,-4.4,.05))
def bayangan(dur):                                                # bayang-bayang massa merayapi dinding gereja
    senja(.25,.16);gereja_();daun([(0,60),(dur,60)]);dalam([(0,900),(dur,700)]);dk=M('g',(.02,.018,.016),.9);rnd(6)
    l=K.light_spot('api',(-.6,-22.5,.75),(0,0,3.4),9000,(1,.52,.20),50,.5,.10);flicker(l,26000,dur,0,2,.10)
    for i in range(9):
        x=-2.6+.65*i+random.uniform(-.12,.12);p=person((x,-15,0),random.uniform(.95,1.15),dk);key(p,'location',[(q*.3,(x*(1-.012*q),-16.6+.10*q,.06*(q%2))) for q in range(int(dur/.3)+2)])
    cam((1.2,-13.0,2.0),(.5,-11.6,2.1),(0,0,3.8),(0,0,3.6),dur,lens=31,fstop=8)
def gembok(dur):                                                  # pintu menutup, rantai & gembok
    senja(.05);gereja_();daun([(0,46),(.55,0),(dur,0)]);dalam([(0,1400),(.55,900),(.7,0),(dur,0)]);ir=M('rantai',(.10,.10,.11),.38,1.);br=M('gb',(.70,.46,.16),.3,1.)
    e=empty((0,-.55,1.7));t0=.75
    for sg in(-1,1):
        for i in range(25):
            u=i/24;bpy.ops.mesh.primitive_torus_add(major_radius=.062,minor_radius=.016,major_segments=18,minor_segments=8,location=(-1.15+2.3*u,-.56,1.7+sg*(.62-1.24*u)),rotation=(R(90) if i%2 else 0,R(sg*28),0));o=bpy.context.object;o.scale=(1.35,.85,1);o.data.materials.append(ir);bpy.ops.object.shade_smooth();parent(o,e)
    b=K.box('gmb',(0,-.68,1.50),(.36,.15,.34),br,bevel=.03);parent(b,e);bpy.ops.mesh.primitive_torus_add(major_radius=.125,minor_radius=.026,location=(0,-.68,1.70),rotation=(R(90),0,0));o=bpy.context.object;o.data.materials.append(M('baja',(.6,.6,.62),.2,1.));parent(o,e);k=K.cylinder('lub',(0,-.76,1.50),.028,.01,M('h',(.01,.01,.01)),rot=(R(90),0,0));parent(k,e)
    key(e,'location',[(0,3.8),(t0,3.8),(t0+.24,1.62),(t0+.36,1.74),(t0+.5,1.7),(dur,1.7)],2)
    K.light_area('kk',(-2.2,-4.2,3.4),1.2,170,(1,.80,.58),rot=(R(50),0,R(-28)))
    cam((.6,-5.4,1.65),(.15,-3.7,1.6),(0,0,1.85),(0,0,1.65),dur,lens=33,fstop=3.5,focus=(0,-.6,1.6))
def pedang(dur):                                                  # kuasa yang diletakkan: pedang turun ke atas kain
    start(exposure=.15);studio(.28,140);K.plane('m',(0,0,0),(5,5),K.mat_pbr('meja','wood_table_worn',1.1));v=K.mat_pbr('beludru','velour_velvet',1.4,tint=(.28,.025,.035))
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=150,y_subdivisions=150,size=1,location=(0,0,.012));c=bpy.context.object;import mathutils
    for q in c.data.vertices:x,y=q.co.x*.95,q.co.y*1.7;q.co=(x,y,.020+.022*mathutils.noise.fractal(Vector((x*3.4,y*2.4,1)),.6,2,5)+.010*math.sin(x*22+y*5))
    bpy.ops.object.shade_smooth();c.data.materials.append(v)
    s=K.import_fit('antique_estoc',(0,0,0),size=1.45);e=empty();bpy.context.view_layer.update();lo,hi=K._bbox(s);cc=(lo+hi)/2
    for o in s:parent(o,e)
    dm=hi-lo;ax=max(range(3),key=lambda i:dm[i]);rot={0:(0,0,R(82)),1:(0,0,R(-8)),2:(R(90),0,R(-8))}[ax];h=empty();parent(e,h);e.location=-cc
    h.rotation_euler=rot;key(h,'location',[(0,(0,0,.95)),(dur*.52,(0,0,.075)),(dur*.56,(0,0,.088)),(dur*.62,(0,0,.075)),(dur,(0,0,.075))]);key(h,'rotation_euler',[(0,(rot[0]+R(16),rot[1],rot[2]+R(10))),(dur*.52,rot),(dur,rot)])
    l=K.light_area('k',(-1.4,.6,1.9),.8,75,(1,.82,.58),rot=(R(-18),R(-36),0));key(l.data,'energy',[(0,120),(dur*.6,110),(dur,45)]);K.light_area('r',(1.5,.4,1.),.8,22,(.5,.66,1),rot=(0,R(55),0))
    cam((.45,-1.95,1.35),(.1,-1.75,1.50),(0,0,.28),(0,0,.03),dur,lens=40,fstop=2.8,focus=(0,0,.1))
def bertetangga(dur):                                             # masjid & gereja berdampingan di bawah bulan
    start(exposure=.2);K.world_hdri('qwantani_moonrise',.05,rot_deg=200);st=K.mat_pbr('putih','white_plaster_02',.5,tint=(.95,.93,.88));sb=K.mat_pbr('bata','large_sandstone_blocks_01',.5,tint=(1,.86,.70));g=gold();gl=K.mat_emit('kaca',(1,.50,.14),1.7);gg=M('kubah',(.05,.26,.20),.35,.5);rf=M('atap',(.20,.075,.05),.7)
    K.plane('tanah',(0,20,0),(160,120),K.mat_pbr('tanah','cobblestone_floor_08',16,tint=(.8,.8,.85)));X=-3.5
    K.boxes_mesh('masjid',[(X,12,1.7,4.6,4.2,3.4,0),(X,12,3.5,4.9,4.5,.22,0),(X+2.55,10.2,3.6,.85,.85,7.2,0)]+[(X-1.6+1.07*i,9.88,1.55,.52,.04,1.7,1) for i in range(4) if i!=9],[st,gl]);K.sphere('k',(X,12,3.7),1.65,gg);lathe('pc',[(0,0),(.05,0),(.12,.12),(.03,.26),(.025,.7),(0,.72)],g,24,(X,12,5.3))
    for i in range(4):lathe('lk',[(.26,0),(.25,.16),(.17,.34),(0,.5)],gl,20,(X-1.6+1.07*i,9.90,2.38))
    K.cylinder('bal',(X+2.55,10.2,7.2),.72,.18,st);lathe('mn',[(.36,0),(.36,1.0),(.46,1.05),(.40,1.35),(.18,1.75),(0,2.0)],gg,24,(X+2.55,10.2,7.3))
    bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.034,location=(X,12,6.2),rotation=(R(90),0,0));bpy.context.object.data.materials.append(g)
    X=3.6
    K.boxes_mesh('gereja',[(X+.5,13,1.8,3.6,5.4,3.6,0),(X-.9,10.4,3.0,1.6,1.6,6.0,0),(X-.9,9.57,1.0,.72,.04,1.9,1),(X-.9,9.57,4.4,.42,.04,.95,1)]+[(X+.45+.95*i,10.27,1.9,.42,.04,1.7,1) for i in range(2)],[sb,gl])
    me=bpy.data.meshes.new('a');me.from_pydata([(X-1.45,10.1,3.6),(X+2.45,10.1,3.6),(X+.5,10.1,5.4),(X-1.45,15.9,3.6),(X+2.45,15.9,3.6),(X+.5,15.9,5.4)],[],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)]);o=bpy.data.objects.new('a',me);bpy.context.scene.collection.objects.link(o);me.materials.append(rf)
    lathe('mnr',[(1.18,0),(0,2.6)],rf,4,(X-.9,10.4,6.0)).rotation_euler=(0,0,R(45));K.box('s',(X-.9,10.4,8.95),(.07,.07,.85),g);K.box('s',(X-.9,10.4,9.1),(.48,.07,.07),g)
    rnd(4)
    for x,y in((-7.2,11),(7.6,12.5)):
        try:K.import_fit('island_tree_02',(x,y,0),height=5.2)
        except Exception as ex:print(ex)
    m=M('bulan',(1,1,1));mo=K.sphere('bln',(1.6,60,34),1.7,K.mat_emit('bl',(1,.93,.80),1.5));
    for x in(-3.5,3.3):l=K.light_point('h',(x,7.6,2.2),0,(1,.62,.28),.4);key(l.data,'energy',[(0,120),(1.2,260),(dur,300)])
    for i in range(7):flame((-1.5+.5*i,6.2+.25*abs(i-3),.16),.13,dur,.25*i,40+i,6)
    K.light_area('blr',(5,-4,14),7,1500,(.50,.64,1),rot=(R(32),0,R(20)))
    cam((0,-10.5,1.9),(0,-7.4,2.2),(0,12,5.6),(0,12,5.1),dur,lens=30,fstop=8)
def simpul(dur):                                                  # persoalan yang kusut: tali bersimpul
    start(exposure=.2);studio(.35,30);K.plane('m',(0,0,0),(5,5),K.mat_pbr('meja','wood_table_worn',1.2));rp=K.mat_pbr('tali','denim_fabric_04',9,tint=(1.6,1.15,.62))
    pts=[]
    for i in range(260):
        t=i/259*2*math.pi;a_=3*t;pts.append(((.20+.085*math.cos(7*t))*math.cos(a_),.075*math.sin(7*t)+.045*math.sin(4*t),.36+(.20+.085*math.cos(7*t))*math.sin(a_)))
    n=len(pts)-1;P=[Vector(p) for p in pts[:n]];e=empty((0,0,.36));rp=K.mat_pbr('tali','fabric_pattern_07',14,tint=(1.0,.70,.38));up=Vector((0,1,0));NN=[]
    for i in range(n):
        T=(P[(i+1)%n]-P[i-1]).normalized();up=(up-T*up.dot(T)).normalized();NN.append((up.copy(),T.cross(up)))
    for s_ in range(3):
        q=[]
        for i in range(n*3):
            f=i/3;a0,b0=int(f)%n,(int(f)+1)%n;u=f-int(f);c=P[a0].lerp(P[b0],u);A=NN[a0][0].lerp(NN[b0][0],u);B=NN[a0][1].lerp(NN[b0][1],u);w_=f/n*2*math.pi*34+s_*2*math.pi/3;q.append(tuple(c+(A*math.cos(w_)+B*math.sin(w_))*.0135))
        o=tube('tali',q,.0142,rp,True);parent(o,e)
    key(e,'rotation_euler',[(0,(0,0,R(-35))),(dur,(R(14),R(20),R(50)))],interp='LINEAR')
    K.light_area('k',(-1.2,-1.2,1.6),.7,42,(1,.82,.6),rot=(R(45),0,R(-42)));K.light_area('r',(1.2,.9,1.),.7,34,(.45,.62,1),rot=(R(-60),0,R(-50)))
    cam((.1,-1.65,.52),(0,-1.35,.46),(0,0,.34),(0,0,.35),dur,lens=46,fstop=2.2,focus=(0,-.1,.36))
def akidah(dur):                                                  # menjaga akidah: kitab dijaga cahaya, pintu kaca pelindung
    start(exposure=.1);studio(.12,90);K.plane('m',(0,0,0),(5,5),K.mat_pbr('meja','wood_table_worn',1.1));buku((0,.05,.30))
    gs=kacatipis();o=lathe('sungkup',[(.62,.02),(.62,.55),(.58,.80),(.44,1.02),(.22,1.14),(0,1.17)],gs,72);g=gold();lathe('alas',[(0,.0),(.68,0),(.68,.025),(.63,.035),(0,.035)],g,72);lathe('kn',[(0,0),(.02,0),(.045,.04),(.02,.08),(0,.085)],g,24,(0,0,1.17))
    key(o,'location',[(0,.9),(dur*.36,0),(dur,0)],2);
    k=[x for x in bpy.data.objects if x.name.startswith('kn')][0];key(k,'location',[(0,2.07),(dur*.36,1.17),(dur,1.17)],2)
    l=K.light_spot('atas',(0,-.3,2.6),(0,0,.3),60,(1,.80,.48),34,.6,.08);key(l.data,'energy',[(0,60),(dur*.5,190),(dur,210)]);K.light_area('r',(1.5,1.0,1.1),.8,26,(.45,.62,1),rot=(R(-55),0,R(-55)))
    cam((.9,-2.9,1.15),(.2,-2.6,1.05),(0,0,.60),(0,0,.52),dur,lens=42,fstop=2.8,focus=(0,-.1,.45))
def mushaf(dur):                                                  # ayat: kitab terbuka bermandi cahaya
    start(exposure=.1);K.world_color((.010,.010,.014));K.plane('m',(0,0,0),(6,6),K.mat_pbr('karpet','quatrefoil_jacquard_fabric',1.5,tint=(.75,.22,.2)));e=buku((0,0,.32));dd=K.mat_pbr('d','plastered_wall',.5,tint=(.8,.7,.55));K.plane('w',(0,2.4,1.5),(7,5),dd,rot=(R(90),0,0),uv_scale=(2,1.5))
    l=K.light_spot('sinar',(-1.7,1.5,2.7),(0,0,.35),0,(1,.80,.46),36,.5,.05);key(l.data,'energy',[(0,40),(1.0,300),(dur,340)]);flame((.72,.35,.31),.055,dur,0,5,3);wax((.72,.35,0),.045,.30,(.9,.86,.74),5);flame((-.80,.55,.22),.055,dur,0,6,3);wax((-.80,.55,0),.045,.21,(.9,.86,.74),6)
    rnd(5);dm=K.mat_emit('debu',(1,.82,.5),1.5)
    for i in range(20):
        x,y,z=random.uniform(-.8,.8),random.uniform(-.5,.9),random.uniform(.3,1.6);o=K.sphere('d',(x,y,z),random.uniform(.0010,.0022),dm,seg=8);key(o,'location',[(0,(x,y,z)),(dur,(x+random.uniform(-.1,.1),y,z+random.uniform(.03,.2)))],interp='LINEAR')
    cam((.55,-1.55,1.15),(-.15,-1.35,1.05),(0,0,.40),(0,0,.40),dur,lens=38,fstop=2.0,focus=(0,-.1,.38))
def perisai(dur):                                                 # tidak memerangi: perisai tergeletak, bunga tumbuh
    start(exposure=.1);K.world_hdri('kiara_1_dawn',.5,rot_deg=60,tint=(1,.90,.78));gd=K.mat_pbr('tanah','forrest_ground_01',3,tint=(.8,.95,.7));K.terrain('t',12,140,.55,3.,(0,0,-.02),gd,flatten_center=1,flat_radius=.8)
    ir=M('baja',(.42,.42,.44),.34,1.);wd=K.mat_pbr('kw','wood_table_worn',1.6,tint=(.8,.55,.42));br=M('krg',(.70,.45,.16),.3,1.);h=empty()
    for o in(lathe('papan',[(0,.075),(.18,.066),(.34,.035),(.42,.0),(.42,-.02),(.34,.012),(0,.05)],wd,72),lathe('bibir',[(.40,.012),(.425,.018),(.445,.004),(.44,-.022),(.41,-.022)],ir,72),lathe('bos',[(0,.165),(.05,.155),(.09,.12),(.105,.085),(.135,.078),(.14,.068)],br,48)):parent(o,h)
    for q in range(16):n=K.sphere('pk',(.425*math.cos(q*.3927),.425*math.sin(q*.3927),.012),.012,br,seg=12);parent(n,h)
    for q in range(4):
        b=K.box('lis',(.24*math.cos(q*1.5708),.24*math.sin(q*1.5708),.060),(.27,.035,.010),ir,bevel=.003,rot=(0,R(9),q*1.5708));parent(b,h)
    h.rotation_euler=(R(52),R(-7),R(8));h.location=(0,.16,.30);fit('boulder_01',(.05,.62,-.05),40,height=.52)
    rnd(2)
    for i,(n,x,y,sz) in enumerate((('flower_gazania',.34,-.22,.24),('flower_ursinia',-.36,-.16,.26),('flower_gazania',.05,-.42,.20),('grass_medium_01',-.62,.35,.3),('grass_medium_02',.66,.32,.3),('flower_empodium',.52,.12,.24))):
        try:
            q=K.import_fit(n,(x,y,0),height=sz)
            for o in q:
                b=o.scale[0];key(o,'scale',[(0,(b*.08,)*3),(.15+.22*i,(b*.08,)*3),(1.1+.24*i,(b,)*3),(dur,(b*1.03,)*3)])
        except Exception as ex:print(n,ex)
    K.light_sun((62,0,-55),3.4,(1,.74,.48),1.5)
    cam((.7,-1.9,.85),(.25,-1.6,.70),(0,.05,.22),(0,.02,.24),dur,lens=38,fstop=2.4,focus=(0,-.1,.18))
def rumah(dur):                                                   # tidak mengusir: rumah yang lampunya tetap menyala
    start(exposure=.15);K.world_hdri('qwantani_moonrise',.05,rot_deg=160);wl=K.mat_pbr('dd','clay_plaster',.5,tint=(1,.84,.66));wd=K.mat_pbr('pt','wood_table_worn',.8);K.plane('g',(0,-3,0),(16,12),K.mat_pbr('jl','cobblestone_floor_08',3,tint=(.85,.85,.9)))
    K.boxes_mesh('t',[(-2.7,0,1.8,4.2,.3,3.6,0),(1.55,0,.5,1.9,.3,1.0,0),(1.55,0,3.0,1.9,.3,1.2,0),(3.6,0,1.8,2.2,.3,3.6,0),(0,0,2.9,1.25,.3,1.4,0),(0,2.6,1.8,9,.2,3.6,0),(0,1.3,3.6,9,3,.1,0),(1.55,-.17,1.0,2.1,.4,.08,0)],[wl])
    for i in range(4):K.box('k',(.95+.4*i,-.05,1.7),(.045,.07,1.4),wd)
    for z in(1.35,2.05):K.box('k',(1.55,-.05,z),(1.5,.06,.045),wd)
    p=empty((-.55,0,0));d=K.box('dn',(0,-.02,1.1),(1.08,.07,2.2),wd,bevel=.012);parent(d,p);key(p,'rotation_euler',[(0,0),(.35,0),(1.7,R(64)),(dur,R(68))],2)
    l=K.light_area('dl',(.4,1.3,3.2),2.4,0,(1,.64,.30),rot=(0,0,0));key(l.data,'energy',[(0,120),(dur,260)]);K.box('mj',(1.4,1.5,.4),(1,.7,.8),wd,bevel=.02)
    K.import_fit('Lantern_01',(-1.05,-.42,0),height=.42);l=K.light_point('ln',(-1.05,-.5,.26),0,(1,.58,.22),.05);flicker(l,14,dur,0,3,.1)
    for n,x in(('potted_plant_01',2.4),):K.import_fit(n,(x,-.5,0),height=.8)
    K.light_area('bln',(-3,-6,5),3,480,(.48,.62,1),rot=(R(48),0,R(-28)))
    cam((-.4,-5.6,1.45),(.15,-4.5,1.45),(.35,0,1.55),(.4,0,1.5),dur,lens=36,fstop=4,focus=(0,0,1.4))
def timbangan(dur,kiri=None,kanan=None,seq=None,rot=0):
    start(exposure=.2);studio(.55,120+rot);wood=K.mat_pbr('meja','wood_table_worn',1.2);brass=M('kuningan',(.80,.52,.18),.22,1.);K.plane('m',(0,0,0),(5,5),wood)
    w=K.mat_pbr('dd','plastered_wall_02',.5,tint=(.35,.32,.30));K.plane('w',(0,2.2,1.5),(8,5),w,rot=(R(90),0,0),uv_scale=(2,1.4))
    lathe('kaki',[(0,0),(.24,0),(.24,.022),(.21,.04),(.10,.06),(.045,.11),(.028,.19),(.042,.25),(.026,.31),(.020,.9),(.038,.95),(.02,1.0),(.032,1.05),(0,1.09)],brass)
    beam=empty((0,0,.98));A=.36;b=tube('pal',[(-A+A/25*i,0,.98+.04*math.sin(math.pi*i/50)) for i in range(51)],.014,brass);parent(b,beam);H=[]
    clay=(K.mat_pbr('b1','marble_cliff_03',2.4,tint=(.75,.78,.85)),K.mat_pbr('b2','clay_plaster',1.5,tint=(1,.62,.40)))
    for sx,lab in((-1,kiri),(1,kanan)):
        h=empty((sx*A,0,.98));parent(h,beam);H.append(h)
        for q in range(3):
            a_=2*math.pi*q/3+.5;t=tube('r',[(sx*A,0,.97),(sx*A+.15*math.cos(a_),.15*math.sin(a_),.56)],.0032,brass);parent(t,h)
        p=lathe('pr',[(0,.52),(.08,.523),(.13,.54),(.158,.565),(.163,.565),(.14,.533),(.08,.514),(0,.511)],brass,loc=(sx*A,0,0));parent(p,h)
        if lab:
            o=K.box('blk',(sx*A,-.01,.625),(.30,.10,.17),clay[sx>0],bevel=.014);parent(o,h);t=text3d(lab,(sx*A,-.064,.625),.074,M('hrf',(1,.72,.28),.3,.6,emission=(1,.62,.2),estr=.5),.005,.0018,font=FT);parent(t,h)
        else:
            q=person((sx*A,0,.525),.115,clay[sx>0]);parent(q,h)
    key(beam,'rotation_euler',seq,1)
    for h in H:key(h,'rotation_euler',[(t,-v) for t,v in seq],1)
    K.light_area('k',(1.6,-1.6,2.2),1.0,80,(1,.86,.66),rot=(R(45),0,R(45)));K.light_area('r',(-1.6,1.4,1.8),.8,60,(.55,.7,1),rot=(R(-50),0,R(-50)))
    cam((.40,-2.75,1.0),(-.1,-2.3,.92),(0,0,.66),(0,0,.67),dur,lens=43,fstop=2.2,focus=(0,-.05,.65))
def adil(dur):timbangan(dur,None,None,[(0,R(11)),(1.3,R(12)),(2.3,R(-3)),(2.9,R(1.3)),(3.5,0),(dur,0)])
def neraca(dur):timbangan(dur,'AKIDAH','AKHLAK',[(0,R(-11)),(1.6,R(-12)),(2.5,R(2.8)),(3.0,R(-1.2)),(3.5,0),(dur,0)],70)
def kata(dur,t2=1.25):                                            # MENGHORMATI ≠ MEYAKINI, huruf logam di atas batu
    start(exposure=.15);studio(.8,50);fl=K.mat_pbr('lantai','marble_01',1.,rough_mult=.45,tint=(.16,.16,.18));K.plane('m',(0,0,0),(8,8),fl)
    si=M('perak',(.86,.88,.92),.16,1.);g=M('emas2',(.90,.58,.17),.18,1.);rd=M('merah',(.45,.02,.02),.25,.6,coat=.5)
    a1=text3d('MENGHORMATI',(0,.55,.62+.30),.215,g,.035,.006,font=FT);a2=text3d('MEYAKINI',(0,.0,.12),.27,si,.035,.006,font=FT)
    e=empty((0,.28,.56))
    for z in(-.065,.065):o=K.box('sm',(0,.28,.56+z),(.42,.06,.055),rd,bevel=.01);parent(o,e)
    o=K.box('gs',(0,.26,.56),(.055,.055,.40),rd,bevel=.01,rot=(0,R(28),0));parent(o,e)
    K.box('rak',(0,.62,.77),(2.4,.34,.05),K.mat_pbr('rk','marble_01',1.,tint=(.4,.38,.36)),bevel=.01)
    key(a1,'location',[(0,(0,.55,1.35)),(.38,(0,.55,.90)),(.46,(0,.55,.915)),(dur,(0,.55,.90))]);key(e,'rotation_euler',[(0,R(-90)),(.75,R(-90)),(1.15,R(8)),(1.3,0),(dur,0)],2);key(e,'scale',[(0,(.001,)*3),(.7,(.001,)*3),(1.1,(1.08,)*3),(1.25,(1,)*3)])
    key(a2,'location',[(0,(3.2,0,.12)),(t2,(3.2,0,.12)),(t2+.45,(0,0,.12)),(dur,(0,0,.12))])
    l=K.light_area('sapu',(-3,-1.6,2.0),.5,120,(1,.86,.62),rot=(R(45),0,R(-30)),size_y=1.6);key(l,'location',[(0,(-3,-1.6,2)),(dur,(2.4,-1.6,2))],interp='LINEAR');K.light_area('r',(2.2,1.6,1.6),1,70,(.45,.62,1),rot=(R(-50),0,R(-60)))
    cam((.3,-3.7,.85),(-.1,-3.4,.78),(0,0,.52),(0,0,.50),dur,lens=44,fstop=4,focus=(0,.25,.5))
def pelita(dur,t2=1.5):                                           # menjaga api keyakinan, tetap menghangatkan sesama
    start(exposure=.1);K.world_color((.006,.007,.010));K.plane('m',(0,0,0),(5,5),K.mat_pbr('meja','wood_table_worn',1.2));K.import_fit('vintage_oil_lamp',(0,.1,0),height=.46);flame((0,.1,.235),.055,dur,0,4,5)
    rnd(3)
    for i,(x,y) in enumerate(((-.36,-.14),(.34,-.10),(-.20,-.32),(.20,-.34),(0,-.42),(-.46,.18),(.48,.2))):
        wax((x,y,0),.032,.06+.02*(i%3),((.9,.85,.72),(.55,.12,.1),(.2,.3,.44))[i%3],i+11);flame((x,y,.072+.02*(i%3)),.05,dur,t2+.2*i,i+11,1.7)
    cam((.3,-1.55,.62),(-.08,-1.38,.52),(0,-.05,.20),(0,-.08,.18),dur,lens=40,fstop=2.0,focus=(0,0,.2))
def kintsugi(dur):                                                # mangkuk retak disatukan emas
    start(exposure=.2);studio(.6,80);K.plane('m',(0,0,0),(5,5),K.mat_pbr('meja','wood_table_worn',1.2));import bmesh
    cr=M('keramik',(.055,.16,.20),.16,0,coat=.8);g=K.mat_gold();e2=K.mat_emit('nyala',(1,.62,.2),4);rnd(9)
    seg,ri=144,44;cut=[0,19,41,62,86,109,127,144];cx=(0,0,.0)
    def pt(i,j,dr=0):
        v=j/ri;a_=2*math.pi*i/seg;ph=v*R(82);r=(.30+dr)*math.sin(ph)*1.0+.02;z=.30*(1-math.cos(ph))*.92+.02-dr*.4;return (r*math.cos(a_),r*math.sin(a_),z)
    off=lambda c,j:c+int(round(2.2*math.sin(j*.55+c)+1.4*math.sin(j*1.3+c*2)))
    T0,T1=dur*.34,dur*.66
    for k in range(len(cut)-1):
        bm=bmesh.new();V={};c0,c1=cut[k],cut[k+1]
        for j in range(1,ri+1):
            a0,a1=off(c0%seg,j)+(c0//seg)*seg,off(c1%seg,j)+(c1//seg)*seg
            n=c1-c0
            for q in range(n+1):V[(q,j)]=bm.verts.new(pt(a0+(a1-a0)*q/n,j))
        for j in range(1,ri):
            for q in range(c1-c0):bm.faces.new((V[(q,j)],V[(q+1,j)],V[(q+1,j+1)],V[(q,j+1)]))
        me=bpy.data.meshes.new('p');bm.to_mesh(me);o=bpy.data.objects.new('p',me);bpy.context.scene.collection.objects.link(o);me.materials.append(cr);me.materials.append(g)
        for f in me.polygons:f.use_smooth=True
        md=o.modifiers.new('s','SOLIDIFY');md.thickness=.016;md.material_offset_rim=1
        am=2*math.pi*(c0+c1)/2/seg;d=random.uniform(.13,.24);out=(math.cos(am)*d,math.sin(am)*d,random.uniform(-.0,.05));rr=(random.uniform(-.5,.5),random.uniform(-.5,.5),random.uniform(-.3,.3))
        key(o,'location',[(0,(0,0,0)),(.16,(0,0,0)),(.62,out),(T0,tuple(x*1.05 for x in out)),(T1,(0,0,0)),(dur,(0,0,0))]);key(o,'rotation_euler',[(0,(0,0,0)),(.16,(0,0,0)),(.62,rr),(T0,rr),(T1,(0,0,0)),(dur,(0,0,0))])
        s=tube('emas',[pt(off(c0%seg,j),j,.003) for j in range(1,ri+1)],.0048,g);s.hide_render=True;s.keyframe_insert('hide_render',frame=0);s.hide_render=False;s.keyframe_insert('hide_render',frame=1+(T1-.05)*FPS_())
        l=None
    K.cylinder('dasar',(0,0,.016),.075,.03,cr)
    l=K.light_point('kilat',(0,0,.22),0,(1,.62,.22),.1);key(l.data,'energy',[(0,0),(T1-.2,0),(T1+.05,26),(T1+.8,5),(dur,4)])
    K.light_area('k',(-1.3,-1.2,1.7),.8,46,(1,.86,.66),rot=(R(45),0,R(-45)));K.light_area('r',(1.3,1.1,1.1),.8,40,(.5,.66,1),rot=(R(-55),0,R(-50)))
    cam((.3,-1.75,1.05),(0,-1.5,.95),(0,0,.12),(0,0,.14),dur,lens=42,fstop=2.8,focus=(0,-.15,.18))
S=dict(undang=(4.39,8),sajadah=(1.97,10),bayangan=(4.36,8),gembok=(2.3,12),pedang=(4.35,8),bertetangga=(4.85,8),simpul=(2.37,10),akidah=(4.67,8),mushaf=(4.88,8),perisai=(3.11,8),rumah=(2.36,8),adil=(4.59,10),kata=(2.76,12),pelita=(3.92,8),kintsugi=(4.61,10),neraca=(3.91,10))
if __name__=='__main__':
    import time
    mode,names=sys.argv[1],sys.argv[2].split(',') if len(sys.argv)>2 else list(S)
    for n in names:
        SS=S if n in S else a.S;d,f=SS[n];base.FPS=f;t=time.time();(globals().get(n) or getattr(a,n))(d);bpy.context.scene.render.fps=f
        if mode=='uji':
            s=bpy.context.scene;s.render.resolution_percentage=45;s.cycles.samples=16;N=int(d*f);render(n,d,[int(1+N*q) for q in(.12,.55,.95)],ADA+'uji')
        else:
            s=bpy.context.scene;s.render.resolution_x,s.render.resolution_y=576,1024;s.cycles.samples=10;s.render.use_persistent_data=False;s.cycles.max_bounces=4;s.cycles.adaptive_min_samples=6;s.cycles.adaptive_threshold=.08;render(n,d)
        print('##',n,round(time.time()-t,1),flush=True)
