import b,base
from b import *
def halamankal(n,bul,ang):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(900,1000),(246,242,232));d=ImageDraw.Draw(im);d.rectangle([0,0,900,230],fill=(128,18,24));d.text((450,122),bul,font=ImageFont.truetype(FT,118),anchor='mm',fill=(250,240,220));d.text((450,620),ang,font=ImageFont.truetype(FT,520),anchor='mm',fill=(44,34,30));p=ADA+f'kal{n}.png';im.save(p)
    m=bpy.data.materials.new('kal%d'%n);m.use_nodes=True;nt=m.node_tree;q=K._bsdf(m);t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);nt.links.new(t.outputs[0],q.inputs['Base Color']);q.inputs['Roughness'].default_value=.6;return m
def desember(dur):
    start(exposure=.15);studio(.4,40);K.plane('m',(0,0,0),(5,5),K.mat_pbr('meja','wood_table_worn',1.2));w=K.mat_pbr('dd','plastered_wall_02',.5,tint=(.25,.23,.24));K.plane('w',(0,2.0,1.5),(8,5),w,rot=(R(90),0,0),uv_scale=(2,1.4))
    tilt=R(-16);W,H=.60,.667;top=empty((0,0,.70));card=M('karton',(.10,.03,.03),.6)
    def lembar(m,y):
        me=bpy.data.meshes.new('h');me.from_pydata([(-W/2,y,-H),(W/2,y,-H),(W/2,y,0),(-W/2,y,0)],[],[(0,1,2,3)]);uv=me.uv_layers.new()
        for lp,c in zip(uv.data,((0,0),(1,0),(1,1),(0,1))):lp.uv=c
        o=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(o);me.materials.append(m);return o
    for sg in(1,-1):
        o=K.box('dudukan',(0,0,-H/2-.01),(W+.03,.012,H+.03),card,bevel=.004);p=empty();parent(o,p);p.location=(0,.012*(1 if sg<0 else 0),.70);p.rotation_euler=(tilt*sg*-1*-1 if sg>0 else -tilt,0,0)
    o=lembar(halamankal(1,'DESEMBER','25'),-.0095);p=empty();parent(o,p);p.location=(0,0,.70);p.rotation_euler=(tilt,0,0)
    f0=empty();key(f0,'rotation_euler',[(0,tilt),(.28,tilt),(.80,R(-172)),(1.12,R(-338)),(1.3,R(-330)),(dur,R(-334))],0);f0.location=(0,0,.70)
    a_=lembar(halamankal(2,'NOVEMBER','30'),-.0115);bpy.context.view_layer.update();a_.parent=f0
    ir=M('spiral',(.75,.76,.78),.2,1.)
    for i in range(15):
        bpy.ops.mesh.primitive_torus_add(major_radius=.022,minor_radius=.0035,major_segments=24,minor_segments=8,location=(-W/2+.03+i*(W-.06)/14,0,.703),rotation=(0,R(90),0));o=bpy.context.object;o.data.materials.append(ir);bpy.ops.object.shade_smooth()
    wax((-.52,.12,0),.04,.17,(.9,.86,.74),3);flame((-.52,.12,.184),.055,dur,0,3,4)
    K.light_area('k',(1.4,-1.6,1.9),.9,60,(1,.86,.66),rot=(R(45),0,R(42)));K.light_area('r',(-1.4,1.1,1.3),.8,34,(.5,.66,1),rot=(R(-55),0,R(50)))
    cam((.42,-2.05,.72),(.12,-1.80,.60),(0,0,.40),(0,0,.38),dur,lens=40,fstop=2.4,focus=(0,-.1,.4))
def domino(dur):                                                  # UCAPAN roboh beruntun, AKIDAH tetap berdiri
    start(exposure=.2);studio(.45,70);K.plane('m',(0,0,0),(6,6),K.mat_pbr('meja','wood_table_worn',1.1));w=K.mat_pbr('dd','plastered_wall_02',.5,tint=(.28,.26,.26));K.plane('w',(0,2.6,1.5),(9,5),w,rot=(R(90),0,0),uv_scale=(2,1.4))
    iv=K.mat_pbr('gading','marble_01',1.6,tint=(1,.95,.86));dk=M('titik',(.03,.02,.02),.3);H,T,G=.40,.075,.175;n=9;x0=-.98
    def sudut(i,t,tc=math.asin((G-T)/H)):                          # kontak nyata: sudut atas balok i bersandar di muka kiri balok i+1
        k=min(n-1,int(max(0,t-.40)/.20));u=(t-.40-.20*k)/.20
        if t<=.40:return 0
        f=tc*(.55*u+.45*u*u) if k<n-1 else min(R(90),R(90)*min(1,u/2.1)**1.9)
        if i>k:return 0
        for _ in range(k-i):f=f+math.asin(max(-1,min(1,(G*math.cos(f)-T)/H)))
        return f
    for i in range(n+1):
        x=x0+i*G+(.30 if i==n else 0);m=iv if i<n else K.mat_pbr('hijau','marble_cliff_03',1.2,tint=(.35,.75,.55));p=empty((x+T/2,0,0));yo=(-.004,.004)[i%2];o=K.box('dom',(x,yo,H/2),(T,.21,H),m,bevel=.012);parent(o,p)
        for (a,c) in ((0,.30),(0,.10)) if i<n else ():s=K.sphere('t',(x,yo-.106,c),.016,dk,seg=16);s.scale=(1,.25,1);parent(s,p)
        if i<n:
            key(p,'rotation_euler',[(q/30,sudut(i,q/30)) for q in range(int(dur*30)+3)],1,interp='LINEAR')
        else:key(p,'rotation_euler',[(0,0),(2.42,0),(2.52,R(2.2)),(2.64,R(-1.2)),(2.8,0),(dur,0)],1)
    br=M('pelat',(.72,.47,.17),.3,1.);ht=M('ukir',(.02,.015,.01),.5)
    for x,s in((x0+.02,'UCAPAN'),(x0+n*G+.34,'AKIDAH')):
        K.box('pl',(x,-.34,.07),(.50,.016,.14),br,bevel=.005,rot=(R(-18),0,0));text3d(s,(x,-.351,.071),.086,ht,.002,.0006,rot=(R(72),0,0),font=FT)
    K.light_area('k',(1.6,-1.6,2.0),1.,75,(1,.86,.66),rot=(R(45),0,R(45)));K.light_area('r',(-1.6,1.3,1.6),.9,55,(.5,.66,1),rot=(R(-52),0,R(-50)))
    c,f=cam((-.95,-2.35,.80),(.85,-2.25,.80),(-.70,0,.20),(.92,0,.22),dur,lens=42,fstop=2.8,focus=(0,-.1,.2))
    f.animation_data_clear();key(f,'location',[(0,(-.9,-.2,.2)),(dur*.7,(.85,-.2,.2)),(dur,(.9,-.2,.2))])
SC=dict(desember=(1.62,12),domino=(3.42,12))
if __name__=='__main__':
    import time
    for n in sys.argv[2].split(','):
        d,f=SC[n];base.FPS=f;t=time.time();globals()[n](d);s=bpy.context.scene;s.render.fps=f
        if sys.argv[1]=='uji':s.render.resolution_percentage=60;s.cycles.samples=12;render(n,d,[int(1+d*f*q) for q in(.08,.5,.95)],ADA+'uji')
        else:s.render.resolution_x,s.render.resolution_y=576,1024;s.cycles.samples=10;s.cycles.max_bounces=4;s.render.use_persistent_data=False;render(n,d)
        print('##',n,round(time.time()-t,1),flush=True)
