"""BMW M3 Genesis datang dan parkir di depan kafe (3D penuh). python urutan_m3.py i/n w spp"""
import bpy,sys,os,math,time,json
_h=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_h+'/../../film-the-fake-rich/engine')
from mathutils import Vector as V
a,b=map(int,sys.argv[1].split('/'));w=int(sys.argv[2]);spp=int(sys.argv[3]);LS=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
out='/home/user/w/bo/seq/bm';os.makedirs(out,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
import dasar,geo,mobil,set_kafe as K
K.buat(parkir=False);K.fasad();S=bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith('bokeh'):bpy.data.objects.remove(o)
asp=dasar.pbr('aspal2','asphalt_02',.35,rough=.30,darken=.45);dasar.kotak('aspal',(-26,4.3,-.32),(22,30,-.12),asp,0);dasar.kotak('trotoar',(-26,3.08,-.2),(22,4.3,-.02),dasar.pbr('trot','concrete_pavement',.5,darken=.5,rough=.6),0)
i=mobil.buat('innova',0.6);i.location=(1.55,7.7,-.12);i.rotation_euler=(0,0,math.radians(10));av=mobil.buat('avanza',.6);av.location=(-5.2,7.6,-.12);av.rotation_euler=(0,0,math.radians(8))
dasar.lampu((-1,5.2,4.2),(-1,7.6,.5),260,.8,(1,.80,.55));dasar.lampu((4,8,5),(1.4,7.6,.4),240,.6,(.75,.85,1));dasar.lampu((-4,16,6),(-2,8,.4),330,1,(.62,.75,1))
m=mobil.buat('m3',6);mobil.sorot(m,'m3',.55);roda=[bpy.data.objects[k] for k in json.loads(m['roda'])];RR=m['R']
P=[V((-11.0,11.5,0)),V((-5.5,11.6,0)),V((-1.9,11.4,0)),V((-1.75,7.5,0))]
def bz(u):return P[0]*(1-u)**3+P[1]*3*u*(1-u)**2+P[2]*3*u*u*(1-u)+P[3]*u**3
N=400;tb=[0];pr=bz(0)
for k in range(1,N+1):q=bz(k/N);tb.append(tb[-1]+(q-pr).length);pr=q
LT=tb[-1];TS=2.95
def pos(s):
    s=min(LT,max(0,s));k=next(k for k in range(1,N+1) if tb[k]>=s-1e-9);u=(k-1+(s-tb[k-1])/max(1e-9,tb[k]-tb[k-1]))/N;p=bz(u);d=(bz(min(1,u+.004))-bz(max(0,u-.004))).normalized();return p,d
def jarak(t):x=min(1,t/TS);return LT*(1-(1-x)**2.1)
NF=93
dasar.setel(spp);S.cycles.adaptive_threshold=.05;S.cycles.max_bounces=3;S.view_settings.exposure=.45;S.render.image_settings.file_format='PNG'
for f in (LS or range(a-1,NF,b)):
    p_=f'{out}/{f:04d}.png'
    if os.path.exists(p_):continue
    t=f/30;s=jarak(t);p,d=pos(s);rem=(jarak(t+.03)-2*s+jarak(max(0,t-.03)))/.0009;m.location=(p.x,p.y,-.12);m.rotation_euler=(max(-.018,min(.0,rem*.0016))*-1,0,math.atan2(d.x,-d.y))
    for q in roda:q.rotation_euler=(-s/RR if 0 else s/RR,0,0)
    u=min(1,t/3.1);u=u*u*(3-2*u);c=(.55-.65*u,15.7-.5*u,1.05+.10*u);g=(-3.7+2.0*u,8.4-.8*u,1.10+.12*u);dasar.kamera(c,g,29,w,w*16//9,4.5,(p.x,p.y-1,.7));z=time.time();S.render.filepath=p_;bpy.ops.render.render(write_still=True);print('F',f,round(time.time()-z,1),flush=True)
