"""Kendaraan: MPV & sedan (mesh CC0, tanpa logo) dicat hitam, lampu menyala, roda dipisah agar berputar."""
import bpy,math
from mathutils import Vector as V
from dasar import *
def cat_hitam(o,hue=None):
    """tekstur asli dipertahankan (kaca, krom, velg); hanya piksel bodi yang dijadikan cat hitam mengilap"""
    m=o.data.materials[0];n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket
    sp=n.new('ShaderNodeSeparateColor');sp.mode='HSV';l.new(src,sp.inputs[0]);k=n.new('ShaderNodeMath')
    if hue=='biru':k.operation='GREATER_THAN';k.inputs[1].default_value=.28;l.new(sp.outputs[1],k.inputs[0])
    else:k.operation='GREATER_THAN';k.inputs[1].default_value=.42;l.new(sp.outputs[2],k.inputs[0])
    x=n.new('ShaderNodeMix');x.data_type='RGBA';l.new(k.outputs[0],x.inputs['Factor']);l.new(src,x.inputs['A']);x.inputs['B'].default_value=(.004,.004,.005,1);l.new(x.outputs['Result'],b.inputs['Base Color'])
    for q in('Metallic','Roughness'):
        for lk in list(b.inputs[q].links):l.remove(lk)
    b.inputs['Metallic'].default_value=.0;b.inputs['Roughness'].default_value=.22;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.03
def _muat(f,L,nama):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{W}/cars/{f}_d.glb');o=[x for x in bpy.data.objects if x not in a and x.type=='MESH'][0]
    bpy.context.view_layer.update();M=o.matrix_world.copy();o.parent=None;o.data.transform(M);o.matrix_world.identity()
    vs=[v.co for v in o.data.vertices];lo=V([min(v[i] for v in vs) for i in range(3)]);hi=V([max(v[i] for v in vs) for i in range(3)]);k=L/(hi.y-lo.y);c=(lo+hi)/2
    for v in o.data.vertices:v.co=(v.co-V((c.x,c.y,lo.z)))*k
    o.name=nama;r=link(bpy.data.objects.new(nama+'_akar',None));o.parent=r;return o,r
def _roda(o,r,cs,R,tw):
    """pisahkan muka dalam silinder roda -> objek sendiri berputar pada poros"""
    import bmesh;out=[]
    for i,(cx,cy) in enumerate(cs):
        bm=bmesh.new();bm.from_mesh(o.data);sel=[f for f in bm.faces if (f.calc_center_median()-V((f.calc_center_median().x,cy,R))).length<R*1.0 and (f.calc_center_median().x*cx>0) and abs(f.calc_center_median().x)>abs(cx)-tw]
        w=bmesh.new();mp={}
        uv=bm.loops.layers.uv.active;u2=w.loops.layers.uv.new('UVMap')
        for f in sel:
            vs=[]
            for v in f.verts:
                if v not in mp:mp[v]=w.verts.new(v.co-V((0,cy,R)))
                vs.append(mp[v])
            try:g=w.faces.new(vs)
            except ValueError:continue
            g.smooth=True
            for a,b in zip(f.loops,g.loops):b[u2].uv=a[uv].uv
        me=bpy.data.meshes.new('roda');w.to_mesh(me);me.materials.append(o.data.materials[0]);h=link(bpy.data.objects.new('roda',me));h.parent=r;h.location=(0,cy,R);out.append(h)
        bmesh.ops.delete(bm,geom=sel,context='FACES');bm.to_mesh(o.data);bm.free()
    return out
def lampu_mobil(r,front,rear,p=1):
    for (x,y,z),w,h in front:
        m=mat('lampudpn','#fff1d8',emit=30*p);q=kotak('ld',(x-w/2,y-.01,z-h/2),(x+w/2,y+.01,z+h/2),m,.004);q.parent=r
    for (x,y,z),w,h in rear:
        m=mat('lampublk','#ff1c10',emit=9*p);q=kotak('lb',(x-w/2,y-.01,z-h/2),(x+w/2,y+.01,z+h/2),m,.004);q.parent=r
def mpv(menyala=False,roda=False):
    o,r=_muat('blue-minivan',4.74,'MPV');cat_hitam(o,'biru');r['o']=o.name;return r
def sedan(menyala=False,roda=False):
    o,r=_muat('silver-sedan-car',4.65,'SEDAN');cat_hitam(o);r['o']=o.name;return r
