"""Mobil 3D realistis menurut lembar referensi pengguna: M3 (Genesis), Innova Reborn (Dimas), Avanza (Raka), Agya (Andre).
Mesh dasar CC0 -> poros roda & siluet ditarik mengikuti profil referensi -> detail diproyeksikan dari tampak samping/depan/belakang/atas.
Logo & tulisan merek dihapus (aturan pengguna: hindari logo merek nyata)."""
import bpy,math,os,json
import numpy as np,cv2
from mathutils import Vector as V
from dasar import *
from PIL import Image,ImageDraw,ImageFont
RD=W+'/refmobil'
def _s(P,ox,oy):return [(x/1.6+ox,y/1.6+oy) for x,y in P]
SPEK={
'innova':dict(img='6',mesh='blue-minivan',L=4.735,W=1.83,H=1.74,wb=(229.5,720),side=(53,887.5),gnd=1188,cy=1133,r=58,rw=.345,
  prof=_s([(85,800),(90,770),(100,750),(125,735),(250,705),(400,685),(450,675),(560,610),(680,568),(800,558),(960,556),(1200,562),(1345,582),(1385,690),(1410,740),(1420,860)],0,560),
  front=(39,432,581,900),rear=(514,906,584,900),top=(18,692,1441,1642),plat='B 2347 DMS',pf=(187,800,284,840),pr=(662,722,769,756),
  hapus=[(210,720,264,755),(695,683,735,714),(563,726,621,754),(815,727,862,745),(186,798,286,842),(660,720,771,758)],bawah=(0,0,0)),
'm3':dict(img='8',mesh='silver-sedan-car',L=4.797,W=1.903,H=1.45,wb=(190.6,723.8),side=(35.6,905),gnd=1149,cy=1087.5,r=61,rw=.345,
  prof=_s([(57,770),(62,710),(100,688),(180,655),(250,637),(400,625),(500,622),(560,590),(640,550),(700,525),(780,510),(860,505),(960,510),(1050,520),(1150,560),(1260,608),(1340,618),(1410,617),(1420,660),(1447,750)],0,580),
  front=(32.5,437.5,596,867),rear=(512.5,911,596,871),top=(22,690,1428,1642),plat='B 1 GNS',pf=(177,774,291,803),pr=(655,718,770,744),
  hapus=[(222,704,248,728),(271,736,304,753),(696,677,730,708),(783,689,819,705),(175,772,293,805),(653,716,772,746)]),
'avanza':dict(img='1',mesh='orange-minivan',L=4.395,W=1.73,H=1.69,wb=(224,719),side=(81,867),gnd=1148,cy=1092.5,r=56,rw=.325,
  prof=_s([(130,790),(132,750),(145,715),(180,690),(250,662),(390,645),(440,640),(500,605),(580,560),(650,528),(720,517),(850,512),(1000,513),(1150,517),(1310,530),(1340,610),(1360,650),(1378,690),(1385,800)],0,550),
  front=(25,403,568,853),rear=(531,917.5,559,861),top=None,plat='B 1705 RKA',pf=(161,760,267,795),pr=(673,707,781,744),
  hapus=[(191,688,239,723),(702,659,750,695),(578,708,634,724),(834,708,872,724),(159,758,269,797),(671,705,783,746)]),
'agya':dict(img='2',mesh='red-hot-hatchback',L=3.76,W=1.665,H=1.50,wb=(174,589),side=(59,672),gnd=1048,cy=999,r=49,rw=.30,
  prof=_s([(95,1740),(100,1700),(105,1665),(130,1635),(200,1605),(330,1580),(400,1540),(500,1490),(580,1470),(680,1465),(800,1467),(920,1482),(1000,1487),(1030,1565),(1055,1600),(1060,1650),(1072,1720)],0,500-975/1.6),
  front=(76,419,528,799),rear=(539,874,525,799),top=None,plat='B 88 ADR',pf=(197,697,302,738),pr=(660,702,757,742),
  hapus=[(228,645,271,678),(314,692,342,713),(689,605,728,638),(602,634,651,654),(781,634,810,657),(195,695,304,740),(658,700,759,744)]),
}
def siapkan(n):
    """bersihkan logo, pasang pelat fiksi, buat peta emisi lampu"""
    d=f'{W}/refmobil/{n}.png'
    s=SPEK[n];im=cv2.imread(f'{RD}/{s["img"]}.png')
    if os.path.exists(d):return d
    m=np.zeros(im.shape[:2],np.uint8)
    for x0,y0,x1,y1 in s['hapus']:m[y0:y1,x0:x1]=255
    im=cv2.inpaint(im,m,5,cv2.INPAINT_TELEA)
    cx=[s['wb'][0],s['wb'][1]]
    for x in cx:cv2.circle(im,(int(x),int(s['cy'])),5,(28,28,30),-1)
    for x in(200,723) if n=='m3' else ():pass
    p=Image.fromarray(im[:,:,::-1]);dr=ImageDraw.Draw(p);f='/home/user/w/rg/RG/assets/fonts/Oswald-Bold.ttf'
    if not os.path.exists(f):f=None
    for q in('pf','pr'):
        x0,y0,x1,y1=s[q];dr.rounded_rectangle((x0,y0+3,x1,y1-3),3,fill=(222,222,216),outline=(20,20,20),width=2);z=int((y1-y0)*.62)
        while f and dr.textlength(s['plat'],font=ImageFont.truetype(f,z))>(x1-x0)*.84:z-=1
        dr.text(((x0+x1)/2,(y0+y1)/2),s['plat'],font=ImageFont.truetype(f,z) if f else None,fill=(18,18,20),anchor='mm')
    p.save(d);a=np.asarray(p).astype(np.float32)/255;mx=a.max(2);mn=a.min(2);R=((a[...,0]>.45)&(a[...,0]-a[...,1]>.25)&(a[...,0]-a[...,2]>.22));Wt=(mn>.72)
    E=np.zeros_like(a);h,w=mx.shape
    def box(b,fr0,fr1):x0,x1,y0,y1=b;H=y1-y0;k=np.zeros((h,w),bool);k[int(y0+H*fr0):int(y0+H*fr1),int(x0):int(x1)]=True;return k
    fz=box(s['front'],.34,.60);rz=box(s['rear'],.0,.95);sx=s['side'];sd=np.zeros((h,w),bool);sd[int(s['prof'][5][1]-20):int(s['cy']),:]=True
    c0=(s['front'][0]+s['front'][1])/2;hw=(s['front'][1]-s['front'][0])/2;X=np.abs(np.arange(w)-c0)[None,:]>hw*.42;E[fz&Wt&X]=a[fz&Wt&X]
    E[rz&R]=a[rz&R]*[1,.25,.2];nose=np.zeros((h,w),bool);nose[:,int(sx[0]):int(sx[0]+(sx[1]-sx[0])*.17)]=True;tail=np.zeros((h,w),bool);tail[:,int(sx[1]-(sx[1]-sx[0])*.13):int(sx[1])+1]=True
    E[sd&nose&Wt]=a[sd&nose&Wt];E[sd&tail&R]=a[sd&tail&R]*[1,.25,.2];E=cv2.GaussianBlur(E.astype(np.float32),(0,0),.7);cv2.imwrite(d.replace('.png','_e.png'),(E[:,:,::-1]*255).astype(np.uint8));return d
def _bahan(n,lampu):
    s=SPEK[n];p=siapkan(n);m=bpy.data.materials.new('cat_'+n);m.use_nodes=True;N=m.node_tree.nodes;l=m.node_tree.links;b=N['Principled BSDF'];at=N.new('ShaderNodeAttribute');at.attribute_name='bobot';sp=N.new('ShaderNodeSeparateColor');l.new(at.outputs['Color'],sp.inputs[0]);acc=None;ace=None
    for i,(nm,w) in enumerate((('sisi',sp.outputs[0]),('depan',sp.outputs[1]),('blkg',sp.outputs[2]),('atas',at.outputs['Alpha']))):
        uv=N.new('ShaderNodeUVMap');uv.uv_map=nm
        for em in(0,1):
            if nm=='atas' and(em or not s['top']):continue
            t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p.replace('.png','_e.png') if em else p,check_existing=True);t.interpolation='Cubic';t.extension='EXTEND';l.new(uv.outputs[0],t.inputs[0]);v=N.new('ShaderNodeVectorMath');v.operation='SCALE';l.new(t.outputs[0],v.inputs[0]);l.new(w,v.inputs['Scale'])
            if em:
                if ace:q=N.new('ShaderNodeVectorMath');l.new(ace,q.inputs[0]);l.new(v.outputs[0],q.inputs[1]);ace=q.outputs[0]
                else:ace=v.outputs[0]
            else:
                if acc:q=N.new('ShaderNodeVectorMath');l.new(acc,q.inputs[0]);l.new(v.outputs[0],q.inputs[1]);acc=q.outputs[0]
                else:acc=v.outputs[0]
    g=N.new('ShaderNodeVectorMath');g.operation='SCALE';g.inputs['Scale'].default_value=.62;l.new(acc,g.inputs[0]);l.new(g.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.30;b.inputs['Specular IOR Level'].default_value=.45;b.inputs['Coat Weight'].default_value=.55;b.inputs['Coat Roughness'].default_value=.13
    l.new(ace,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=lampu;m.cycles.emission_sampling='NONE';return m
def buat(n,lampu=5.0):
    s=SPEK[n];a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{W}/cars/{s["mesh"]}_d.glb');o=[x for x in bpy.data.objects if x not in a and x.type=='MESH'][0]
    for x in[x for x in bpy.data.objects if x not in a and x is not o]:bpy.data.objects.remove(x)
    bpy.context.view_layer.update();o.data.transform(o.matrix_world);o.parent=None;o.matrix_world.identity();me=o.data
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(me);bm.free()
    v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0);v[:,0]-=(lo[0]+hi[0])/2;v[:,2]-=lo[2];v[:,1]-=lo[1];LM=hi[1]-lo[1];HM=hi[2]-lo[2]
    WM=2*np.percentile(np.abs(v[(v[:,2]<HM*.45)][:,0]),99.7)
    lw=np.sort(v[v[:,2]<HM*.025][:,1]);g=np.argmax(np.diff(lw));wf,wr=np.median(lw[:g+1]),np.median(lw[g+1:])   # titik tapak roda mesh (hidung di y kecil)
    k=s['L']/(s['side'][1]-s['side'][0]);yF=0;Y=lambda x:(x-s['side'][0])*k
    ry=np.interp(v[:,1],[0,wf,wr,LM],[0,Y(s['wb'][0]),Y(s['wb'][1]),s['L']])
    P=np.array(s['prof']);kz=s['H']/(s['gnd']-P[:,1].min());ty=np.array([Y(x) for x in P[:,0]]);tz=(s['gnd']-P[:,1])*kz
    z=v[:,2]*s['H']/HM;x=v[:,0]*s['W']/WM;B=np.linspace(0,s['L'],72);tm=np.zeros(72);c=np.abs(x)<s['W']*.30
    for i,b in enumerate(B):q=c&(np.abs(ry-b)<s['L']/90);tm[i]=np.percentile(z[q],99) if q.sum()>4 else np.nan
    ok=~np.isnan(tm);tm=np.interp(B,B[ok],tm[ok]);tm=np.convolve(np.pad(tm,2,'edge'),np.ones(5)/5,'valid');rf=np.interp(B,ty,tz);z0=.30;rat=np.clip((rf-z0)/np.maximum(tm-z0,.05),.6,1.5);rat=np.convolve(np.pad(rat,2,'edge'),np.ones(5)/5,'valid')
    z=np.where(z>z0,z0+(z-z0)*np.interp(ry,B,rat),z);co=np.stack([x,ry-s['L']/2,z],1);me.vertices.foreach_set('co',co.ravel());me.update()
    # buang roda lama
    R=s['rw'];wy=[Y(q)-s['L']/2 for q in s['wb']];bm=bmesh.new();bm.from_mesh(me);dl=[]
    for f in bm.faces:
        q=f.calc_center_median()
        if any((q.y-y)**2+(q.z-R)**2<(R*1.03)**2 for y in wy) and abs(q.x)>s['W']*.5-.30:dl.append(f)
    bmesh.ops.delete(bm,geom=dl,context='FACES');bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    bm=bmesh.new();bm.from_mesh(me)
    for _ in range(7):bmesh.ops.smooth_vert(bm,verts=[q for q in bm.verts if not q.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(me);bm.free()
    me.materials.clear();me.materials.append(_bahan(n,lampu));bpy.context.view_layer.objects.active=o
    me.update();nl=len(me.loops);vi=np.empty(nl,int);me.loops.foreach_get('vertex_index',vi);nn=np.empty(nl*3);me.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3);co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)[vi]
    im=cv2.imread(f'{RD}/{s["img"]}.png');ih,iw=im.shape[:2]
    def uv(nm,px,py):
        while nm in me.uv_layers:me.uv_layers.remove(me.uv_layers[nm])
        u=me.uv_layers.new(name=nm);u.data.foreach_set('uv',np.stack([px/iw,1-py/ih],1).ravel())
    for u in list(me.uv_layers):me.uv_layers.remove(u)
    ins=lambda a,l,h:np.clip(a,l,h);zt=co[:,2]/kz
    uv('sisi',ins((co[:,1]+s['L']/2)/k+s['side'][0],s['side'][0]+4,s['side'][1]-4),np.maximum(s['gnd']-zt,np.interp((co[:,1]+s['L']/2)/k+s['side'][0],P[:,0],P[:,1])+5))
    def fr(b,sg):
        x0,x1,y0,y1=b;u=np.clip(co[:,0]/s['W']*sg,-.488,.488);zz=np.clip(co[:,2]/s['H'],.02,.975);lim=np.interp(zz,[0,.55,.72,1],[.488,.485,.40,.30]);u=np.clip(u,-lim,lim);return (x0+x1)/2+u*(x1-x0),y1-zz*(y1-y0)
    uv('depan',*fr(s['front'],1));uv('blkg',*fr(s['rear'],-1))
    t=s['top'] or (0,1,0,1);uv('atas',ins(t[0]+(co[:,1]/s['L']+.5)*(t[1]-t[0]),t[0]+4,t[1]-4),(t[2]+t[3])/2+np.clip(co[:,0]/s['W'],-.44,.44)*(t[3]-t[2]))
    yy=co[:,1];w=np.stack([np.abs(nn[:,0])**5,np.where(yy<0,np.clip(-nn[:,1],0,1),0)**3*2.2,np.where(yy>0,np.clip(nn[:,1],0,1),0)**3*2.2,np.clip(nn[:,2],0,1)**6*(1.0)],1)
    kaca=(yy>-s['L']*.26)&(yy<0);w[:,1]+=np.where(kaca,np.clip(-nn[:,1],0,1)*1.5,0)     # kaca depan dari tampak depan
    w[:,2]*=np.clip((yy/s['L']-.27)/.06,0,1);w[:,1]*=np.where(kaca,1,np.clip((-yy/s['L']-.24)/.06,0,1));kos=w.sum(1)<.02;w[kos,0]=1
    w/=np.maximum(w.sum(1,keepdims=True),1e-4);ca=me.color_attributes.new('bobot','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',w.ravel())
    r=link(bpy.data.objects.new(n,None));o.parent=r;o.name=n+'_bodi'
    dk=mat('kolong','#030303',.9);q=kotak('kolong',(-s['W']*.40,wy[0]-R*1.05,.20),(s['W']*.40,wy[1]+R*1.05,.62),dk,0);q.parent=r
    karet=mat('karet','#0b0b0c',.72);wm=bpy.data.materials.new('velg_'+n);wm.use_nodes=True;N=wm.node_tree.nodes;ti=N.new('ShaderNodeTexImage');ti.image=bpy.data.images.load(siapkan(n),check_existing=True);ti.interpolation='Cubic';wm.node_tree.links.new(ti.outputs[0],N['Principled BSDF'].inputs['Base Color']);N['Principled BSDF'].inputs['Metallic'].default_value=.35;N['Principled BSDF'].inputs['Roughness'].default_value=.35
    roda=[]
    for y,px in zip(wy,s['wb']):
        for sg in(-1,1):
            e=link(bpy.data.objects.new('roda',None));e.parent=r;e.location=(sg*(s['W']/2-.125),y,R)
            ps=[(-.10,R*.70),(-.105,R*.90),(-.085,R*.985),(0,R),(.085,R*.985),(.105,R*.90),(.10,R*.70)];t=loft('ban',[[V((h*sg,q*math.cos(a),q*math.sin(a))) for a in[i*2*math.pi/56 for i in range(56)]] for h,q in ps],karet,sub=0);t.parent=e
            M=8;vs=[];fs=[];uvv=[]
            for i in range(M+1):
                q=i/M*R*.93;dp=.100-.022*math.cos(min(1,i/M)*math.pi/2)*(1 if i/M<.68 else 0)
                for j in range(56):a=j*2*math.pi/56;vs.append(V((dp*sg,q*math.cos(a),q*math.sin(a))));uvv.append(((px+q*math.cos(a)/R*s['r'])/iw,1-(s['cy']-q*math.sin(a)/R*s['r'])/ih))
            for i in range(M):
                for j in range(56):jj=(j+1)%56;fs.append((i*56+j,i*56+jj,(i+1)*56+jj,(i+1)*56+j))
            d=mesh('velg',vs,fs,wm);u=d.data.uv_layers.new(name='UVMap')
            for lp in d.data.loops:u.data[lp.index].uv=uvv[lp.vertex_index]
            d.parent=e;roda.append(e.name)
    r['roda']=json.dumps(roda);r['R']=R;return r     # hidung menghadap -Y
def sorot(r,n,p=1.0):
    """cahaya lampu depan nyata ke jalan"""
    s=SPEK[n]
    for sg in(-1,1):
        o=lampu((sg*s['W']*.36,-s['L']/2-.05,.72),(sg*s['W']*.36,-s['L']/2-9,-.1),420*p,.06,(1,.95,.86),'SPOT',58);o.parent=r

def polos(f,L):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{W}/cars/{f}_d.glb');o=[x for x in bpy.data.objects if x not in a and x.type=='MESH'][0];lo,hi=bbox([o]);r=link(bpy.data.objects.new('plain',None));o.parent=r;k=L/(hi.y-lo.y);r.scale=(k,)*3;o.location.z-=lo.z
    b=o.data.materials[0].node_tree.nodes['Principled BSDF'];b.inputs['Coat Weight'].default_value=1;return r
