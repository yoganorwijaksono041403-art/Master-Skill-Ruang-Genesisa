import sys,math,random,os
E='/tmp/claude-0/s/483400124632/scratchpad/engine/RUANG-GENESIS'
sys.path.insert(0,E+'/.claude/skills/ruang-genesis/scripts/blender')
import bpy,envkit as K
from mathutils import Vector
R=math.radians
FPS=12
def start(w=720,h=1280,spp=24,exposure=0.,look="AgX - Medium High Contrast"):
    s=K.reset();K.setup_render(w,h,spp,exposure,look)
    s.cycles.adaptive_threshold=.05;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=4
    s.render.use_persistent_data=True;s.render.image_settings.file_format='JPEG';s.render.image_settings.color_mode='RGB';s.render.image_settings.quality=95
    s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';s.cycles.denoising_prefilter='FAST'
    s.render.fps=FPS;return s
def key(o,path,vals,index=-1,interp='BEZIER'):
    """vals: [(detik, nilai)]"""
    for t,v in vals:
        if index>=0: getattr(o,path)[index]=v
        else: setattr(o,path,v)
        o.keyframe_insert(path,index=index,frame=1+t*FPS)
    ad=o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path==path and (index<0 or fc.array_index==index):
                for k in fc.keyframe_points:k.interpolation=interp
def cam(p0,p1,t0,t1,dur,lens=50,fstop=2.8,focus=None):
    c=K.camera(p0,t0,lens=lens,dof_dist=(Vector(focus or t0)-Vector(p0)).length,fstop=fstop)
    e=bpy.data.objects.new('tgt',None);bpy.context.scene.collection.objects.link(e);e.location=t0
    c.rotation_euler=(0,0,0)
    for cs in list(c.constraints):c.constraints.remove(cs)
    k=c.constraints.new('TRACK_TO');k.target=e;k.track_axis='TRACK_NEGATIVE_Z';k.up_axis='UP_Y'
    f=bpy.data.objects.new('foc',None);bpy.context.scene.collection.objects.link(f);f.location=focus or t0
    c.data.dof.focus_object=f
    key(c,'location',[(0,p0),(dur,p1)],interp='SINE');key(e,'location',[(0,t0),(dur,t1)],interp='SINE')
    return c,f
def lathe(name,prof,mat,seg=64,loc=(0,0,0)):
    """prof: [(r,z)]"""
    v=[];fc=[]
    for r,z in prof:
        for i in range(seg):a=2*math.pi*i/seg;v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(seg):a=j*seg+i;b=j*seg+(i+1)%seg;fc.append((a,b,b+seg,a+seg))
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],fc);m.update();o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    for p in m.polygons:p.use_smooth=True
    o.data.materials.append(mat);o.location=loc;return o
def text3d(s,loc,size,mat,ext=.02,bev=.004,rot=(R(90),0,0),font=None,align='CENTER'):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=2;c.align_x=align;c.align_y='CENTER'
    if font:c.font=bpy.data.fonts.load(font)
    o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me)
    for p in me.polygons:p.use_smooth=False
    o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    me.materials.clear();me.materials.append(mat);return o
def tube(name,pts,r,mat,cyc=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3
    sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts):p.co=(*q,1)
    sp.use_cyclic_u=cyc;o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);c.materials.append(mat);return o
def parent(ch,p):
    ch.parent=p;ch.matrix_parent_inverse=p.matrix_world.inverted()
def empty(loc=(0,0,0)):
    e=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(e);e.location=loc;bpy.context.view_layer.update();return e
def render(name,dur,frames=None,out='/tmp/claude-0/s/483400124632/scratchpad/natal3d/out'):
    s=bpy.context.scene;os.makedirs(f'{out}/{name}',exist_ok=True)
    n=int(math.ceil(dur*FPS))+1
    for f in (frames or range(1,n+1)):
        p=f'{out}/{name}/{f:04d}.jpg'
        if frames is None and os.path.exists(p):continue
        s.frame_set(f);s.render.filepath=p;bpy.ops.render.render(write_still=True)
