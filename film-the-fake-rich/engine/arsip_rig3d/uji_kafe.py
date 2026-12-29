import bpy,os,sys,math,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
from tokoh import *
from dasar import *
import set_kafe as K,mobil
W='/home/user/w';t=time.time();K.buat()
P={}
for n in('GENESIS','DIMAS','RAKA','ANDRE'):
    (x,y),yw=K.KURSI[n];P[n]=Tokoh(n);P[n].pose(dict(loc=(x,y,0),yaw=yw,sit=True))
print('BUILD',time.time()-t)
S=bpy.context.scene;w,h=(int(sys.argv[-2]),int(sys.argv[-1]))
CAM={'wide':((.0,-3.35,1.45),(0,.4,1.0),30,2.8,(0,0,1.1)),'gen':((.75,-1.35,1.30),(-.75,.05,1.12),45,2.0,(-.9,0,1.25)),'dim':((-.75,-1.35,1.30),(.78,.05,1.12),45,2.0,(.9,0,1.25)),'ra':((0,-1.5,1.35),(0,.9,1.12),42,2.0,(0,.85,1.25))}
for k in sys.argv[-3].split(','):
    a,b,l,f,fk=CAM[k];kamera(a,b,l,w,h,f,fk);render(f'{W}/out/kafe_{k}.png',20)
