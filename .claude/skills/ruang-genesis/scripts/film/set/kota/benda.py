"""Benda kecil di dalam set lokasi: ponsel (layar kunci hijau, diisi saat komposit) dan gelas air."""
import bpy,math
from mathutils import Vector as V,Matrix
from dasar import *
PW,PH_=.0725,.150
def mat_layar(st=1.6):
    m=bpy.data.materials.get('layar')
    if m:return m
    m=bpy.data.materials.new('layar');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();o=n.new('ShaderNodeOutputMaterial');lp=n.new('ShaderNodeLightPath');a=n.new('ShaderNodeEmission');a.inputs[0].default_value=(.80,.88,1,1);a.inputs[1].default_value=st;b=n.new('ShaderNodeEmission');b.inputs[0].default_value=(0,1,0,1);b.inputs[1].default_value=.8;x=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Camera Ray'],x.inputs[0]);l.new(a.outputs[0],x.inputs[1]);l.new(b.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);return m
def ponsel(nama='ponsel',case='#16161a'):
    r=link(bpy.data.objects.new(nama,None));vs=[];n=8;R=.011
    def rr(w,h,R,z):
        o=[]
        for cx,cy,a0 in((w/2-R,h/2-R,0),(-w/2+R,h/2-R,90),(-w/2+R,-h/2+R,180),(w/2-R,-h/2+R,270)):
            for i in range(n):a=math.radians(a0+90*i/(n-1));o.append(V((cx+R*math.cos(a),cy+R*math.sin(a),z)))
        return o
    ri=[rr(PW-.003,PH_-.003,R-.0015,-.0085),rr(PW,PH_,R,-.007),rr(PW,PH_,R,-.0015),rr(PW-.002,PH_-.002,R-.001,0)];b=loft(nama+'_b',ri,mat('casing'+case,case,.3,coat=.4),cap=True,sub=0);b.parent=r
    sc=mesh(nama+'_s',rr(PW-.0045,PH_-.0045,R-.002,.0004),[tuple(range(4*n))],mat_layar(),smooth=False);sc.parent=r
    c=kotak(nama+'_kam',(-.030,.040,-.0115),(-.008,.066,-.008),mat('casing2','#0a0a0c',.2,coat=.5),.002);c.parent=r;r['layar']=sc.name;return r
def sudut_layar(M):
    w,h=(PW-.0045)/2,(PH_-.0045)/2;return [tuple(M@V(q)) for q in((-w,h,.0004),(w,h,.0004),(w,-h,.0004),(-w,-h,.0004))]
def gelas(nama='gelas',r=.034,h=.115,isi='#e9f3f6'):
    e=link(bpy.data.objects.new(nama,None));g=mat('kacagelas','#ffffff',.02,trans=1);g.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.45
    a=loft(nama+'_g',[ring(z,q,q,0,36) for z,q in((.0,r*.86),(.004,r*.90),(h*.5,r*.96),(h,r),(h,r-.0022),(h*.5,r*.96-.0022),(.010,r*.86-.002),(.008,.002))],g,cap=False,sub=1);a.parent=e
    w=loft(nama+'_a',[ring(z,q,q,0,36) for z,q in((0,r*.80),(.5*h,r*.90),(h,r*.93))],mat('air'+isi,isi,.0,trans=.95),cap=True,sub=0);w.parent=e;w.location=(0,0,.011);e['air']=w.name;return e
