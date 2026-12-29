"""Alat dasar Blender: kamera, cahaya, material PBR, impor aset, render."""
import bpy,math,os,time
from mathutils import Vector as V,Matrix
W=os.environ.get('RGW','/home/user/w');PH=W+'/ph'
from geo import mat,mesh,tube,setp,loft,ring,col
def link(o):bpy.context.scene.collection.objects.link(o);return o
def dunia_hdr(n,st=1,rot=0,tint=None):
    S=bpy.context.scene;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(f'{PH}/hdri/{n}.hdr')
    m=t.nodes.new('ShaderNodeMapping');c=t.nodes.new('ShaderNodeTexCoord');m.inputs['Rotation'].default_value[2]=math.radians(rot);t.links.new(c.outputs['Generated'],m.inputs[0]);t.links.new(m.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=st;return w
def dunia_warna(c,st=1):
    S=bpy.context.scene;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=tuple(c)+(1,);b.inputs[1].default_value=st
def lampu(loc,to,p,size=.5,c=(1,1,1),kind='AREA',cone=60,grup=None):
    d=bpy.data.lights.new('l',kind);d.energy=p;d.color=c
    if kind=='AREA':d.size=size
    else:d.shadow_soft_size=size
    if kind=='SPOT':d.spot_size=math.radians(cone);d.spot_blend=.6
    o=link(bpy.data.objects.new('l',d));o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=kind!='AREA'
    if grup:o.lightgroup=grup
    return o
def kamera(loc,to,lens,w=1080,h=1920,fstop=0,fokus=None,roll=0):
    S=bpy.context.scene;c=bpy.data.cameras.get('kam') or bpy.data.cameras.new('kam');o=bpy.data.objects.get('kam') or link(bpy.data.objects.new('kam',c));S.camera=o
    c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_start=.03;c.clip_end=500;o.location=loc;q=(V(to)-V(loc)).to_track_quat('-Z','Y');o.rotation_euler=q.to_euler();o.rotation_euler.rotate_axis('Z',math.radians(roll))
    c.dof.use_dof=bool(fstop)
    if fstop:c.dof.aperture_fstop=fstop;c.dof.focus_distance=(V(fokus)-V(loc)).dot(q@V((0,0,-1))) if fokus is not None else (V(to)-V(loc)).length
    S.render.resolution_x=w;S.render.resolution_y=h;bpy.context.view_layer.update();return o
def cam_data(o,w,h):
    f=o.data.lens/36*h;return dict(M=[list(r) for r in o.matrix_world.inverted()],f=f,cx=w/2,cy=h/2,fstop=o.data.dof.aperture_fstop if o.data.dof.use_dof else 0,fd=o.data.dof.focus_distance,lens=o.data.lens,h=h)
def setel(spp=48,fast=True):
    S=bpy.context.scene;S.world.cycles.sampling_method='MANUAL';S.world.cycles.sample_map_resolution=512;S.render.engine='CYCLES';c=S.cycles;c.samples=spp;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=4;c.transparent_max_bounces=8;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=4;c.sample_clamp_direct=0;c.seed=3
    c.use_light_tree=True;S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.threads_mode='AUTO'
def render(path,spp=48):
    S=bpy.context.scene;setel(spp);S.render.filepath=path;S.render.image_settings.file_format='PNG';t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',os.path.basename(path),round(time.time()-t,1),flush=True)
def bbox(obs):
    bpy.context.view_layer.update();p=[o.matrix_world@V(c) for o in obs if o.type=='MESH' for c in o.bound_box];return V([min(q[i] for q in p) for i in range(3)]),V([max(q[i] for q in p) for i in range(3)])
_c={}
def aset(n,loc=(0,0,0),rz=0,s=1,path=None,size=None,rx=0):
    """impor glTF sekali, lalu instans; loc = titik tengah alas"""
    if n not in _c:
        a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=path or f'{PH}/models/{n}/{n}.gltf');new=[o for o in bpy.data.objects if o not in a];lo,hi=bbox(new);c=bpy.data.collections.new(n)
        for o in new:
            for k in list(o.users_collection):k.objects.unlink(o)
            c.objects.link(o)
        c.instance_offset=((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z);_c[n]=(c,hi-lo)
    c,d=_c[n];e=bpy.data.objects.new(n,None);link(e);e.instance_type='COLLECTION';e.instance_collection=c;e.location=loc;e.rotation_euler=(rx,0,math.radians(rz));k=s if not size else size/max(d);e.scale=(k,)*3;return e
def pbr(name,tex,scale=1,rough=1,bump=1,tint=None,coat=0,metal=0,mode='box',darken=1):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3;l.new(tc.outputs['Object'],mp.inputs[0])
    def im(f,cs):
        p=f'{PH}/tex/{tex}/{f}.jpg'
        if not os.path.exists(p):return None
        t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p,check_existing=True);t.image.colorspace_settings.name=cs;t.projection='BOX';t.projection_blend=.15;l.new(mp.outputs[0],t.inputs[0]);return t
    d=im('diff','sRGB');h=d.outputs[0]
    if tint or darken!=1:
        x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;c=col(tint) if tint else (1,1,1,1);x.inputs['B'].default_value=(c[0]*darken,c[1]*darken,c[2]*darken,1);l.new(h,x.inputs['A']);h=x.outputs['Result']
    l.new(h,b.inputs['Base Color']);r=im('rough','Non-Color')
    if r:
        q=n.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=rough;l.new(r.outputs[0],q.inputs[0]);l.new(q.outputs[0],b.inputs['Roughness'])
    k=im('nor','Non-Color')
    if k:q=n.new('ShaderNodeNormalMap');q.inputs[0].default_value=bump;l.new(k.outputs[0],q.inputs[1]);l.new(q.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Metallic'].default_value=metal;return m
def kotak(name,lo,hi,m,bev=.004):
    lo,hi=V(lo),V(hi);bpy.ops.mesh.primitive_cube_add(size=1,location=(lo+hi)/2);o=bpy.context.object;o.name=name;o.scale=hi-lo;bpy.ops.object.transform_apply(location=False,scale=True);o.data.materials.append(m)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
def silinder(name,loc,r,h,m,n=48,bev=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,vertices=n);o=bpy.context.object;o.name=name;bpy.ops.object.shade_auto_smooth(angle=.6);o.data.materials.append(m)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2;b.limit_method='ANGLE'
    return o
