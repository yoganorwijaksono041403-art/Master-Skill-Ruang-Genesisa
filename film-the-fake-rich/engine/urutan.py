"""Urutan 3D penuh (tiap frame dirender): j1/j2/j3 Innova di jalan malam, dan bidak catur. python urutan.py j1|j2|j3|catur [bagian/total] [w] [spp]"""
import bpy,sys,os,math,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector as V
import json
n=sys.argv[1];a,b=map(int,(sys.argv[2] if len(sys.argv)>2 else '1/1').split('/'));w=int(sys.argv[3]) if len(sys.argv)>3 else 720;spp=int(sys.argv[4]) if len(sys.argv)>4 else 8
out=f'/home/user/w/seq/{n}';os.makedirs(out,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
import dasar,geo,mobil,set_kafe as K,set_lain as L
S=bpy.context.scene;S.render.fps=30
sm=lambda x:0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
if n=='catur':
    import plat_view as PV
    K.buat();r=bpy.data.objects['catur'];_,_,la,lb,ln,fs,fk=PV.VIEW['k_catur'][:7];dasar.kamera(la,lb,ln,w,w*16//9,fs,fk);N=80
    q=bpy.data.objects['piece_knight_black_02'];p0=q.location.copy();cam=bpy.data.objects['kam']
    def setf(i):x,y,z=PV.kuda(i/30);q.location=p0+V((x,y,z))
else:
    r=L.jalan(72);m=mobil.buat('innova',7);sp={'j1':14.5,'j2':14.5,'j3':12.5}[n];N={'j1':78,'j2':96,'j3':128}[n];x0=-1.9 if 0 else 2.0
    # mobil melaju ke -Y; dunia tetap, mobil & kamera bergerak
    m.location=(x0*-1,0,0);mobil.sorot(m,'innova',.42);roda=[bpy.data.objects[k] for k in json.loads(m['roda'])];R=m['R'];cam=None
    lain=[mobil.buat('avanza',5),mobil.buat('agya',5)]
    for o,k in zip(lain,('avanza','agya')):o.rotation_euler=(0,0,math.pi);mobil.sorot(o,k,.35)
    def setf(i):
        t=i/30;y=34-sp*t if n!='j3' else 18-sp*t-1.2*t*t;bob=.010*math.sin(t*9.1)+.006*math.sin(t*15.7);m.location=(2.0,y,bob);m.rotation_euler=(.004*math.sin(t*7.3),.005*math.sin(t*5.1),0)
        for q in roda:q.rotation_euler=(-(34-y)/R*-1 if 0 else (34-y)/R,0,0);q.location.z=R-bob
        lain[0].location=(-2.0,-30+12*t if n!='j3' else -40+11*t,0);lain[1].location=(-2.0,-58+13*t if n!='j3' else -66+12*t,0)
        if n=='j1':c=(4.05-.2*t,y-6.8+.75*t,.62+.05*t);g=(1.95,y+.2,.80);l=29
        elif n=='j2':c=(-3.3,y-3.2+.9*t,1.10);g=(2.0,y-.2,.86);l=30;lain[0].location.y=lain[1].location.y=-300
        else:c=(.8,18+4.6-6.2*t,1.45+.18*t);g=(1.8,y-1,.95);l=30
        k=dasar.kamera(c,g,l,w,w*16//9,3.5,(m.location.x,y-1.2,.8))
tr={};dasar.setel(spp);S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.06;S.view_settings.exposure=.45 if n!='catur' else .25
if n!='catur':S.render.use_motion_blur=False
S.cycles.max_bounces=3
if n=='j2':N=62
if n=='j1':N=76
for i in range(a-1,N,b):
    f=f'{out}/{i:04d}.png'
    if os.path.exists(f):continue
    setf(i);bpy.context.view_layer.update()
    if n=='catur' and i>0:
        S.render.use_border=True;S.render.use_crop_to_border=False;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=.05,.62,.36,.78
    if n=='catur':
        import shutil;ky=tuple(round(v,4) for v in PV.kuda(i/30))
        if ky in tr:shutil.copy(tr[ky],f);continue
        tr[ky]=f
    t=time.time();S.render.filepath=f;S.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True);print('F',n,i,round(time.time()-t,1),flush=True)
