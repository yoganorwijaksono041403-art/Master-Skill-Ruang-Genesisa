"""Rig tokoh stickman 2.5D sebagai geometri 3D sungguhan: IK lengan/kaki panjang tetap, pinggul-paha-lutut saat duduk,
jari melingkari benda saat memegang. Koordinat lokal tokoh: +Y = depan, +X = kanan tokoh... (x kanan layar bila dilihat dari belakang), Z atas."""
import bpy,math,json
from mathutils import Vector as V,Matrix,Quaternion,Euler
R_HEAD=.205; UP=.30; LO=.285; TH=.44; SH=.43   # lengan atas/bawah, paha/betis (meter) - TETAP
IDX={'GENESIS':1,'DIMAS':2,'RAKA':3,'ANDRE':4,'CLARA':5,'TEMAN':6,'BARISTA':7,'TAMU1':8,'TAMU2':9,'W2':10,'W3':11}
def col(h):
    h=h.lstrip('#');h=h if len(h)==6 else ''.join(x*2 for x in h);c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(((x/12.92) if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
_m={}
def mat(name,color,rough=.6,metal=0,coat=0,bump=0,bscale=400,sheen=0,fabric=False,spec=.5,emit=0,trans=0):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=col(color);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.12;b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Specular IOR Level'].default_value=spec
    b.inputs['Transmission Weight'].default_value=trans
    if emit:b.inputs['Emission Color'].default_value=col(color);b.inputs['Emission Strength'].default_value=emit
    if fabric:   # tenunan halus + lipatan besar
        tc=n.new('ShaderNodeTexCoord');w=n.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=9;w.inputs['Detail'].default_value=1;w.inputs['Distortion'].default_value=1.2
        f=n.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=bscale;f.inputs['Detail'].default_value=0;l.new(tc.outputs['Object'],w.inputs['Vector']);l.new(tc.outputs['Object'],f.inputs['Vector'])
        b1=n.new('ShaderNodeBump');b1.inputs['Strength'].default_value=.55;b1.inputs['Distance'].default_value=.02;l.new(w.outputs['Fac'],b1.inputs['Height'])
        b2=n.new('ShaderNodeBump');b2.inputs['Strength'].default_value=bump or .2;b2.inputs['Distance'].default_value=.002;l.new(f.outputs['Fac'],b2.inputs['Height']);l.new(b1.outputs[0],b2.inputs['Normal']);l.new(b2.outputs[0],b.inputs['Normal'])
        mx=n.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs['A'].default_value=tuple(x*.72 for x in col(color)[:3])+(1,);mx.inputs['B'].default_value=tuple(min(1,x*1.12) for x in col(color)[:3])+(1,);l.new(w.outputs['Fac'],mx.inputs['Factor']);l.new(mx.outputs['Result'],b.inputs['Base Color'])
    return m
def mesh(name,vs,fs,m,smooth=True,sub=0):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in vs],[],fs);me.update()
    for p in me.polygons:p.use_smooth=smooth
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.materials.append(m)
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def tube(name,m,n=7):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=5;c.use_fill_caps=True;c.resolution_u=6
    s=c.splines.new('NURBS');s.points.add(n-1);s.use_endpoint_u=True;s.order_u=3;o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
_sp={}
def setp(o,ps,rs):
    k=tuple(round(x,5) for q in ps for x in q)+tuple(rs)
    if _sp.get(o.name)==k:return
    _sp[o.name]=k
    s=o.data.splines[0]
    if len(s.points)!=len(ps):
        o.data.splines.clear();s=o.data.splines.new('NURBS');s.points.add(len(ps)-1);s.use_endpoint_u=True;s.order_u=3
    for p,q,r in zip(s.points,ps,rs):p.co=(q[0],q[1],q[2],1);p.radius=r
def ik(a,b,l1,l2,pole):
    """dua tulang; panjang tetap; target di luar jangkauan ditarik ke dalam."""
    d=b-a;L=d.length;mx=(l1+l2)*.995
    if L>mx:b=a+d*(mx/L);d=b-a;L=mx
    if L<1e-4:L=1e-4
    x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-x*x));u=d.normalized();p=pole-u*pole.dot(u);p=p.normalized() if p.length>1e-5 else V((0,0,-1))
    return a+u*x+p*h,b
def limb(a,k,b,n=4,soft=.22):
    """titik lentur halus di sendi, tetap melalui a..k..b"""
    P=[a.lerp(k,.33),a.lerp(k,1-soft),k,k.lerp(b,soft),k.lerp(b,.67)];return [a]+P+[b]
def ring(z,rx,ry,y0,n=28,a0=0,a1=2*math.pi,flat=.0):
    r=[];c=abs(a1-a0-2*math.pi)<1e-6
    for i in range(n):
        a=a0+(a1-a0)*i/(n if c else n-1);s,cc=math.sin(a),math.cos(a);e=.82
        r.append(V((rx*math.copysign(abs(s)**e,s),y0+ry*math.copysign(abs(cc)**e,cc),z)))
    return r
def loft(name,rings,m,closed=True,cap=False,thick=0,sub=1):
    n=len(rings[0]);vs=[v for r in rings for v in r];fs=[]
    for i in range(len(rings)-1):
        for j in range(n if closed else n-1):
            k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    if cap:fs+= [tuple(range(n))[::-1],tuple(range((len(rings)-1)*n,len(rings)*n))]
    o=mesh(name,vs,fs,m,sub=sub)
    if thick:s=o.modifiers.new('t','SOLIDIFY');s.thickness=thick;s.offset=1;o.modifiers.move(1,0) if sub else None
    return o
LOOK={
 'GENESIS':dict(top='blazer',c='#15151a',shirt='#ece9e2',pants='#141418',shoe='#0b0b0d',necklace='#c9ced8',watch='#b9bdc6',rim=(1,.78,.42)),
 'DIMAS':dict(top='overshirt',c='#1f8f86',shirt='#d9dcd6',pants='#2a3040',shoe='#d8d4ca',glasses=True,hair='short',hc='#3a2a20',rim=(.55,.95,.9)),
 'RAKA':dict(top='tee',c='#e9e6df',pants='#3b4a63',shoe='#e6e2d8',cap='#1b1b20',capacc='#e0702a',rim=(1,.72,.45)),
 'ANDRE':dict(top='tee',c='#24242a',pants='#5b5348',shoe='#a32a2a',hair='curly',hc='#4a2f1d',watch='#d9ab45',necklace='#d9ab45',rim=(1,.62,.4)),
 'CLARA':dict(top='blouse',c='#c9828d',pants='#2a2230',shoe='#caa58a',hair='long',hc='#6b3a24',ear='#e7c46a',necklace='#e7c46a',skirt=False,rim=(1,.75,.75)),
 'TEMAN':dict(top='blouse',c='#7a86b8',pants='#2b2b35',shoe='#ddd',hair='bob',hc='#2c2026',ear='#ddd'),
 'W2':dict(top='blouse',c='#d7b45a',pants='#231f2a',shoe='#ddd',hair='bob',hc='#8a5a32',ear='#e7c46a'),
 'W3':dict(top='blouse',c='#4f9a86',pants='#231f2a',shoe='#ddd',hair='long',hc='#241a1c',ear='#e7c46a'),
 'BARISTA':dict(top='tee',c='#3b2c22',pants='#17171b',shoe='#111111',hair='short',hc='#59402c'),
 'TAMU1':dict(top='overshirt',c='#54616e',shirt='#cfc9bd',pants='#262a33',shoe='#222222',hair='short',hc='#6a4c33'),
 'TAMU2':dict(top='blouse',c='#8a5a4a',pants='#22202a',shoe='#222222',hair='bob',hc='#3a2620'),
}
REST=dict(lgk=1,rgk=1,loc=(0,0,0),yaw=0,hip=.0,sit=False,lean=0,side=0,twist=0,hy=0,hp=0,hr=0,lh=None,rh=None,lf=None,rf=None,lg=None,rg=None,le=None,re=None,shr=0)
class Tokoh:
    def __init__(s,nama):
        s.n=nama;L=LOOK[nama];s.L=L;s.obs=[];s.root=bpy.data.objects.new(nama,None);bpy.context.scene.collection.objects.link(s.root)
        s.chest=bpy.data.objects.new(nama+'_dada',None);s.headE=bpy.data.objects.new(nama+'_kepala',None)
        for e in (s.chest,s.headE):bpy.context.scene.collection.objects.link(e);e.parent=s.root
        skin=mat('kulit','#060607',.36,coat=.35,spec=.45);s.skin=skin;top=mat(nama+'_atas',L['c'],.82 if L['top']!='blouse' else .38,fabric=True,sheen=.3 if L['top']!='blouse' else .1,bump=.35)
        pan=mat(nama+'_celana',L['pants'],.85,fabric=True,bump=.35,sheen=.2);sho=mat(nama+'_sepatu',L['shoe'],.35,coat=.3)
        # ---- badan (lokal dada: z=0 pinggul .. .50 bahu)
        w=.86 if L['top']=='blouse' else 1.0
        prof=[(-.105,.176,.134,0),(-.09,.177,.134,0),(-.03,.168,.126,0),(.08,.150,.112,.002),(.20,.150,.110,.006),(.32,.170,.118,.008),(.41,.178,.112,.004),(.462,.158,.096,0),(.492,.098,.072,0),(.505,.060,.052,0),(.53,.048,.046,0)]
        P=[(z,rx*w*(1 if z<.15 or z>.45 else 1.0),ry*w,y) for z,rx,ry,y in prof]
        inner=mat(nama+'_dalam',L.get('shirt',L['c']),.85,fabric=True,bump=.25) if L['top'] in('blazer','overshirt') else top
        body=loft(nama+'_badan',[ring(z,rx*(.93 if inner is not top else 1),ry*(.93 if inner is not top else 1),y) for z,rx,ry,y in P[:-1]],inner,cap=True);s.add(body,s.chest)
        pel=loft(nama+'_pinggul',[ring(z,rx*w,ry*w,0) for z,rx,ry in((-.17,.06,.05),(-.155,.12,.085),(-.12,.152,.112),(-.06,.160,.118),(.02,.140,.102))],pan,cap=True);s.add(pel,s.chest)
        neck=loft(nama+'_leher',[ring(z,r,r,0,16) for z,r in((.47,.046),(.53,.040),(.62,.038))],skin,sub=1);s.add(neck,s.chest)
        if L['top'] in('blazer','overshirt'):
            g=[.66,.64,.58,.52,.50,.60,.72,.80,.70] if L['top']=='blazer' else [.42,.42,.42,.42,.44,.46,.50,.60,.70]
            rr=[]
            for (z,rx,ry,y),q in zip(P[:-1],g):
                k=1.07;rr.append(ring(z-(.05 if z<-.05 else 0),rx*k,ry*k+.004,y,30,q,2*math.pi-q))
            s.add(loft(nama+'_jas',rr,top,closed=False,thick=.012,sub=2),s.chest)
            if L['top']=='blazer':
                lap=mat(nama+'_kerah','#1d1d24',.4,sheen=.3)
                for sg in(1,-1):
                    e=[ (r[0] if sg>0 else r[-1]) for r in rr];pts=[(e[8],.02),(e[7],.040),(e[6],.055),(e[5],.045),(e[4],.012)]
                    vs=[];
                    for p,wd in pts:
                        o1=p+V((0,.010,0));o2=p+V((sg*wd,.012-abs(wd)*.25,.012 if wd>.05 else 0));vs+=[o1,o2]
                    s.add(mesh(nama+'_lapel',vs,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(4)],lap,sub=2),s.chest);bpy.data.objects[-1] if 0 else None
                    s.obs[-1].modifiers.new('t','SOLIDIFY').thickness=.006
        else:
            coll=tube(nama+'_kerah',top,9);setp(coll,[V((.066*math.sin(a),.056*math.cos(a)+.006,.497+.012*(-math.cos(a)))) for a in [i*2*math.pi/8 for i in range(9)]],[.008]*9);s.add(coll,s.chest)
        if L.get('print'):
            pm=mat(nama+'_sablon',L['print'],.7);vs=[];fs=[]
            for i in range(9):
                for j in range(4):
                    a=-.42+.84*i/8;z=.27+.022*j+.006*math.sin(i*1.7);vs.append(V((.172*math.sin(a),.008+.1215*max(0,math.cos(a))**.82+.0025,z)))
            for i in range(8):
                for j in range(3):fs.append((i*4+j,i*4+4+j,i*4+5+j,i*4+1+j))
            s.add(mesh(nama+'_print',vs,fs,pm,sub=1),s.chest)
        if L.get('necklace'):
            ne=tube(nama+'_kalung',mat(nama+'_logam',L['necklace'],.18,1),13);A=[-1.9+3.8*i/12 for i in range(13)];dz=.115 if nama!='CLARA' else .08
            setp(ne,[V((.074*math.sin(a),(.058+.056*max(0,math.cos(a))**.6)*math.cos(a)+.019,.500-dz*max(0,math.cos(a))**1.3)) for a in A],[.0034]*13);s.add(ne,s.chest)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.0095,location=(0,.124 if dz>.1 else .122,.505-dz-.006),segments=16,ring_count=8);o=bpy.context.object;o.data.materials.append(mat(nama+'_logam','#fff'));s.add(o,s.chest)
        # ---- kepala
        bpy.ops.mesh.primitive_uv_sphere_add(radius=R_HEAD,segments=64,ring_count=40);h=bpy.context.object;h.name=nama+'_bola';bpy.ops.object.shade_smooth();h.data.materials.append(skin);h.scale=(1,1,.985);s.add(h,s.headE);h.pass_index=IDX[nama];s.ball=h
        if L.get('hair'):s.hair(L['hair'],L['hc'])
        if L.get('cap'):s.cap(L['cap'],L['capacc'])
        if L.get('glasses'):s.glasses()
        if L.get('ear'):
            for sg in(1,-1):
                bpy.ops.mesh.primitive_torus_add(major_radius=.022,minor_radius=.0035,location=(sg*(R_HEAD+.004),.03,-.085),rotation=(0,math.pi/2,0));o=bpy.context.object;o.data.materials.append(mat(nama+'_anting',L['ear'],.2,1));s.add(o,s.headE)
        # ---- anggota gerak
        long=L['top'] in('blazer','overshirt','blouse');s.long=long
        s.arm={};s.leg={};s.fing={}
        for sd in 'LR':
            a=tube(f'{nama}_lengan{sd}',skin);sl=tube(f'{nama}_kain{sd}',top)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.047,segments=28,ring_count=18);hd=bpy.context.object;bpy.ops.object.shade_smooth();hd.data.materials.append(skin);hd.name=f'{nama}_tangan{sd}'
            cf=tube(f'{nama}_manset{sd}',inner if L['top']=='blazer' else top,3)
            f=[tube(f'{nama}_jari{sd}{i}',skin,6) for i in range(5)]
            for o in[a,sl,hd,cf]+f:s.add(o,s.root)
            s.arm[sd]=(a,sl,hd,cf);s.fing[sd]=f
            lg=tube(f'{nama}_kaki{sd}',pan);sh=s.shoe(sho,sd);an=tube(f'{nama}_mata_kaki{sd}',skin,3);s.add(lg,s.root);s.add(an,s.root);s.leg[sd]=(lg,sh,an)
            if L.get('watch') and sd=='L':
                bpy.ops.mesh.primitive_torus_add(major_radius=.031,minor_radius=.0065);w_=bpy.context.object;w_.data.materials.append(mat(nama+'_jam',L['watch'],.2,1));s.add(w_,s.root);s.watch=w_
        s.pose({})
    def add(s,o,par):o.parent=par;o.pass_index=o.pass_index or 100+IDX[s.n];s.obs.append(o);return o
    def shoe(s,m,sd):
        vs=[];fs=[];R=[(-.055,.028,.045),(-.03,.036,.062),(.03,.037,.058),(.09,.041,.042),(.135,.036,.032),(.165,.018,.018)]
        n=14
        for y,w,h in R:
            for j in range(n):
                a=2*math.pi*j/n;z=math.sin(a);vs.append(V((w*math.cos(a),y,max(0,h*.5+h*.5*z) if z>-.6 else 0)))
        for i in range(len(R)-1):
            for j in range(n):k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
        fs+=[tuple(range(n)),tuple(range((len(R)-1)*n,len(R)*n))]
        return s.add(mesh(f'{s.n}_sepatu{sd}',vs,fs,m,sub=2),s.root)
    def hair(s,kind,c):
        import random;rd=random.Random(s.n);m=mat(s.n+'_rambut',c,.42,sheen=.2,coat=.25)
        n=m.node_tree.nodes;l=m.node_tree.links
        def lock(p0,p1,p2,r,tip=.25):
            t=tube(s.n+'_helai',m,5);q=[p0.lerp(p1,.0),p0.lerp(p1,.6),p1,p1.lerp(p2,.5),p2];setp(t,q,[r*.55,r,r,r*.8,r*tip]);s.add(t,s.headE)
        def sp(az,el,k=1.0):return V((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))*R_HEAD*k
        # cangkang rambut: bagian belakang & atas bola
        vs=[];fs=[];N=40;K=12
        def edge(az):   # batas bawah rambut (elevasi) menurut azimut; 0 = depan
            f=abs(math.atan2(math.sin(az),math.cos(az)))/math.pi
            return {'short':1.02-1.25*min(1,f*1.7),'curly':.98-1.15*min(1,f*1.7),'long':.98-1.5*min(1,f*2.0),'bob':.95-1.5*min(1,f*2.0)}[kind]
        for i in range(N):
            az=2*math.pi*i/N;e=edge(az)
            for j in range(K):
                el=e+(math.pi/2-e)*j/(K-1);vs.append(sp(az,el,1.035+.05*math.sin(j/(K-1)*math.pi*.5)))
        for i in range(N):
            for j in range(K-1):k=(i+1)%N;fs.append((i*K+j,k*K+j,k*K+j+1,i*K+j+1))
        o=mesh(s.n+'_cangkang',vs,fs,m,sub=1);o.modifiers.new('t','SOLIDIFY').thickness=.012;s.add(o,s.headE)
        if kind=='short':
            for i in range(46):   # sapuan ke samping
                u=rd.random();az=-1.25+2.5*(i%23)/22+rd.uniform(-.05,.05);el=.98+.12*(i//23)+rd.uniform(-.04,.05)
                a=sp(az*.75+.25,1.32,1.09);b=sp(az+.08,el+.12,1.17+.04*u);d=sp(az-.16,el-.10*abs(math.cos(az)),1.10);lock(a,b,d,.017)
            for i in range(40):
                az=1.2+(2*math.pi-2.4)*i/39;e=edge(az);lock(sp(az,e+.75,1.07),sp(az+.05,e+.35,1.10),sp(az+.08,e-.02,1.04),.018)
        if kind=='curly':
            for i in range(150):
                az=rd.uniform(0,2*math.pi);e=edge(az);el=rd.uniform(e,1.5);p=sp(az,el,1.09);t=tube(s.n+'_ikal',m,8);r=rd.uniform(.020,.030);ax=p.normalized();u=ax.orthogonal().normalized();w=ax.cross(u);ph=rd.uniform(0,6)
                setp(t,[p+(u*math.cos(ph+k*1.05)+w*math.sin(ph+k*1.05))*r+ax*(.004*k) for k in range(8)],[.0105]*8);s.add(t,s.headE)
        if kind in('long','bob'):
            ln=-.40 if kind=='long' else -.17
            for i in range(64):
                az=1.05+(2*math.pi-2.1)*i/63;q=rd.uniform(-.02,.02);a=sp(az,1.15,1.06);b=sp(az,.12+q,1.13);z=ln+rd.uniform(-.03,.03);k=(.86 if kind=='long' else 1.02);e=V((b.x*k*(1.0+.06*math.sin(i*1.9)),b.y*(.82 if b.y<0 else .95)-.02,z))
                t=tube(s.n+'_helai',m,7);mid=b.lerp(e,.45)+V((.014*math.sin(i*2.1),.012*math.cos(i*1.7),0));setp(t,[a,sp(az,.7,1.10),b,mid,mid.lerp(e,.5)-V((.012*math.sin(i*2.1),0,0)),e.lerp(mid,.15),e],[.012,.019,.021,.021,.019,.015,.004]);s.add(t,s.headE)
            for sg in(1,-1):   # poni belah
                for i in range(11):
                    u=i/10;lock(sp(sg*.12,1.40,1.08),sp(sg*(.35+.55*u),.98-.12*u,1.13),sp(sg*(.62+.62*u),.60-.55*u,1.10),.018)
    def cap(s,c,acc):
        m=mat(s.n+'_topi',c,.8,fabric=True,bump=.4,sheen=.3);R=R_HEAD*1.045
        vs=[];fs=[];N=44;K=12
        for i in range(N):
            for j in range(K):
                az=2*math.pi*i/N;el=.50+(math.pi/2-.50)*j/(K-1);k=1+.05*math.sin(j/(K-1)*math.pi);vs.append(V((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)*1.03))*R*k)
        for i in range(N):
            for j in range(K-1):k=(i+1)%N;fs.append((i*K+j,k*K+j,k*K+j+1,i*K+j+1))
        o=mesh(s.n+'_topi',vs,fs,m,sub=1);o.modifiers.new('t','SOLIDIFY').thickness=.008;s.add(o,s.headE)
        vs=[];fs=[];n=17
        for i in range(n):
            a=-1.05+2.1*i/(n-1)
            for j in range(5):
                u=j/4;r=R*math.cos(.50)*(1.0)+u*.105*math.cos(a*.85)**.8;vs.append(V((math.sin(a)*r,math.cos(a)*r,math.sin(.50)*R+.004-u*.022-.018*(math.sin(a)**2)*u)))
        for i in range(n-1):
            for j in range(4):fs.append((i*5+j,i*5+5+j,i*5+6+j,i*5+1+j))
        o=mesh(s.n+'_lidah',vs,fs,m,sub=1);o.modifiers.new('t','SOLIDIFY').thickness=.007;s.add(o,s.headE)
        am=mat(s.n+'_aksen',acc,.6);bpy.ops.mesh.primitive_uv_sphere_add(radius=.012,location=(0,0,R*1.075));b=bpy.context.object;b.data.materials.append(am);s.add(b,s.headE)
    def glasses(s):
        m=mat(s.n+'_bingkai','#b9a27c',.3,.6);ps=lambda az,el,k=1.045:V((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))*R_HEAD*k
        for sg in(1,-1):
            w,h=.29,.235;c=(sg*.375,.0);P=[]
            for k in range(33):
                a=2*math.pi*k/32;x=math.copysign(abs(math.cos(a))**.35,math.cos(a))*w;y=math.copysign(abs(math.sin(a))**.35,math.sin(a))*h;P.append(ps(c[0]+x,c[1]+y))
            t=tube(s.n+'_lensa',m,33);setp(t,P,[.0058]*33);s.add(t,s.headE)
            t=tube(s.n+'_gagang',m,4);setp(t,[ps(sg*.66,.10),ps(sg*.95,.10,1.05),ps(sg*1.3,.08,1.04),ps(sg*1.7,.0,1.03)],[.005]*4);s.add(t,s.headE)
        t=tube(s.n+'_jembatan',m,3);setp(t,[ps(-.09,.04),ps(0,.07,1.06),ps(.09,.04)],[.0055]*3);s.add(t,s.headE)
    # -------------------------------------------------- pose
    def pose(s,p):
        p={**REST,**p};s.p=p;s.root.location=p['loc'];s.root.rotation_euler=(0,0,math.radians(p['yaw']))
        hip=V((0,0,p['hip'] or (.53 if p['sit'] else .965)));s.hip=hip
        cr=Euler((math.radians(-p['lean']),math.radians(p['side']),math.radians(p['twist'])),'XYZ');s.chest.location=hip;s.chest.rotation_euler=cr;M=Matrix.Translation(hip)@cr.to_matrix().to_4x4()
        hc=M@V((0,.012,.530+R_HEAD*.95));s.headE.location=hc;he=Euler((math.radians(-p['hp']),math.radians(p['hr']),math.radians(p['hy'])),'YXZ');s.headE.rotation_euler=he.to_matrix().to_euler()
        s.Mh=Matrix.Translation(hc)@he.to_matrix().to_4x4()
        for sd,sg in(('L',-1),('R',1)):
            sh=M@V((sg*(.150 if s.L['top']=='blouse' else .172),0,.445+p['shr']*.02));t=p['lh' if sd=='L' else 'rh'];grip=p['lg' if sd=='L' else 'rg']
            if t is None:t=(sg*.245,.045,hip.z-.115) if not p['sit'] else ((sg*.15,.415,.797) if p.get('meja',1) else (sg*.13,.30,hip.z+.075))
            t=V(t);el=p['le' if sd=='L' else 're'];pole=V(el) if el else (V((sg*.55,-.45,-.75)) if p['sit'] or p['lh' if sd=='L' else 'rh'] else V((sg*.12,-1,-.1)))
            k,b=ik(sh,t,UP,LO,pole);arm,sl,hd,cf=s.arm[sd];d=(b-k).normalized();wr=b-d*.035
            Q=limb(sh,k,wr);r=[.036,.036,.034,.033,.031,.028,.026];setp(arm,Q,r)
            if s.long:setp(sl,limb(sh+(M.to_3x3()@V((-sg*.03,0,.012))),k,k.lerp(wr,.93)),[.062,.057,.052,.050,.048,.044,.043] if s.L['top']!='blouse' else [.052,.052,.048,.047,.047,.050,.040])
            else:setp(sl,[sh+(M.to_3x3()@V((-sg*.055,0,.012))),sh.lerp(k,.12),sh.lerp(k,.28),sh.lerp(k,.44),sh.lerp(k,.58),sh.lerp(k,.66),sh.lerp(k,.70)],[.050,.058,.060,.060,.061,.062,.060])
            e0,e1=k.lerp(wr,.86),k.lerp(wr,1.0);setp(cf,[e0,e0.lerp(e1,.5),e1],[.036]*3 if s.long else [.0001]*3)
            if sd=='L' and hasattr(s,'watch'):s.watch.location=k.lerp(wr,.80 if not s.long else .97);s.watch.rotation_euler=d.to_track_quat('Z','Y').to_euler()
            hd.location=b;hd.rotation_euler=d.to_track_quat('Y','Z').to_euler();hd.scale=(1,1,1)
            s.grip(sd,b,d,grip,sg,p.get('lgk' if sd=='L' else 'rgk',1))
            # kaki
            hj=hip+V((sg*.078,0,-.03));f=p['lf' if sd=='L' else 'rf']
            if f is None:f=(sg*.095,.40,.0,0,0) if p['sit'] else (sg*.095,.02,.0,0,0)
            f=tuple(f)+(0,)*(5-len(f));an=V((f[0],f[1]-.0,f[2]+.075));kn,an2=ik(hj,an,TH,SH,V((sg*.12,1,.15)));lg,so,ak=s.leg[sd]
            wd=1.18 if s.L['top']!='blouse' else .92;setp(lg,limb(hj,kn,an2+V((0,0,-.005))),[.082*wd,.076*wd,.066*wd,.062*wd,.060*wd,.052*wd,.050*wd]);setp(ak,[an2,an2+V((0,0,-.02)),an2+V((0,.005,-.045))],[.028]*3)
            so.location=an2+V((0,0,-.075));so.rotation_euler=(math.radians(f[3]),0,math.radians(f[4] or -sg*8))
        return s
    def grip(s,sd,b,d,g,sg,gk=1):
        if g and gk<.999:
            if gk<.35:g=None
        s._gk=max(0,min(1,(gk-.35)/.65)) if g else 0;s._b=b
        s._grip(sd,b,d,g,sg)
    def _grip(s,sd,b,d,g,sg):
        k=s._gk
        def setp(o,ps,rs):
            globals()['setp'](o,[b.lerp(V(q),k) for q in ps],rs)
        """g=None: bola polos (tangan khas). g=dict(o=pusat benda lokal, ax=sumbu, r=jari-jari, pinch=bool): 4 jari + ibu jari melingkari sumbu benda."""
        F=s.fing[sd]
        if not g:
            for f in F:setp(f,[b]*6,[.0001]*6)
            return
        o=V(g['o']);ax=V(g['ax']).normalized();r=g['r'];fr=.0125
        rad=(b-o);rad-=ax*rad.dot(ax);rad=rad.normalized() if rad.length>1e-4 else V((0,-1,0));tg=ax.cross(rad)*(1 if g.get('fl',1)>0 else -1)
        if g.get('pinch'):
            for i,f in enumerate(F):
                a=[-.5,.35,.0][min(i,2)] if i<3 else 0
                if i>2:setp(f,[b+tg*(.02*(i-2))+ax*-.02,b+rad*-.02+tg*.02*(i-2),b+rad*-.03+tg*.018*(i-2),b+rad*-.035+tg*.012*(i-2)-ax*.01,b+rad*-.03+tg*.01*(i-2)-ax*.02,b+rad*-.025-ax*.02],[fr]*5+[fr*.8]);continue
                tip=o+(tg*(1 if i else -1)*(r+fr*.7) if i<2 else -rad*(-r-fr*.7)+tg*(r*.4))+ax*(.0);st=b+(o-b)*.35+tg*(.022*(1 if i else -1));mid=st.lerp(tip,.5)+ax*.022+tg*(.012*(1 if i else -1));setp(f,[b,st,mid,mid.lerp(tip,.5),tip,tip-ax*.012],[fr]*5+[fr*.8])
            return
        R=r+fr*.85;sp=g.get('sp',.0235)
        for i in range(4):
            off=ax*((i-1.5)*sp+g.get('off',0));st=b+off*.8-rad*.012+tg*.018;arc=g.get('arc',2.7);q=[o+off+rad*R*math.cos(a)+tg*R*math.sin(a) for a in(.35,arc*.42,arc*.66,arc*.86,arc)];setp(F[i],[st]+q,[fr*1.05,fr*1.05,fr,fr,fr*.95,fr*.8])
        off=ax*(1.6*sp*g.get('tu',1));st=b+off*.5-tg*.02;q=[o+off*u+rad*R*math.cos(a)-tg*R*math.sin(a) for a,u in((.35,.6),(.8,.85),(1.2,1.0),(1.55,1.1),(1.8,1.15))];setp(F[4],[st]+q,[fr*1.2,fr*1.2,fr*1.15,fr*1.1,fr*1.05,fr*.9])
    def dunia(s,p):
        """titik lokal tokoh -> dunia"""
        return Matrix.Translation(V(s.p['loc']))@Matrix.Rotation(math.radians(s.p['yaw']),4,'Z')@V(p)
    def lokal(s,p):
        return (Matrix.Translation(V(s.p['loc']))@Matrix.Rotation(math.radians(s.p['yaw']),4,'Z')).inverted()@V(p)
    def kepala(s):
        return Matrix.Translation(V(s.p['loc']))@Matrix.Rotation(math.radians(s.p['yaw']),4,'Z')@s.Mh
