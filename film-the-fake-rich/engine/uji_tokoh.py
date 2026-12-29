import bpy,os,sys,math,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector as V
W='/home/user/w';bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
from tokoh import *
from dasar import *
import wajah,numpy as np,cv2
dunia_hdr('lythwood_room',.5);bpy.ops.mesh.primitive_plane_add(size=30);bpy.context.object.data.materials.append(mat('lt','#77706a',.7))
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,-3,0),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(mat('lt','#77706a',.7))
lampu((-2.5,4,3.2),(0,0,1.2),160,1.2,(1,.93,.84));lampu((3,-2,2.8),(0,0,1.4),240,.5,(1,.75,.45));lampu((-3,-2,2.5),(0,0,1.4),160,.5,(.6,.75,1))
T=[];names=sys.argv[-1].split(',')
for i,n in enumerate(names):
    t=Tokoh(n);x=(i-(len(names)-1)/2)*-.74
    if i%2==0:t.pose(dict(loc=(x,0,0),yaw=0))
    else:
        gx=dict(o=(.10,.335,1.10),ax=(0,.2,1),r=.036);t.pose(dict(loc=(x,0,0),yaw=-28,rh=(.115,.27,1.10),rg=gx,re=(.8,-.2,-.8)))
        bpy.ops.mesh.primitive_cylinder_add(radius=.035,depth=.085,location=t.dunia(gx['o']));bpy.context.object.data.materials.append(mat('cup','#eee9df',.25,coat=.5))
    T.append(t)
cam=kamera((0,6.2,1.25),(0,0,.90),62,1200,700)
render(W+'/out/tokoh.png',16)
im=cv2.imread(W+'/out/tokoh.png');c=cam_data(cam,1200,700)
ex=['tajam','panik','datar','jahil','angkuh','senyum'];mo=[(.86,0,0),VIS['a'] if 0 else wajah.VIS['a'],(.86,0,0),wajah.VIS['e'],wajah.VIS['o'],wajah.VIS['i']]
for t,e,m in zip(T,ex,mo):
    o,s,_,sm=wajah.EKS[e];r=wajah.gambar(im.shape,np.array(t.kepala()),c,dict(open=o,slant=s,smile=sm,mouth=m,fem=t.n in('CLARA','TEMAN')))
    if r is None:continue
    a,b,(x0,y0,x1,y1)=r;R_=im[y0:y1,x0:x1].astype(np.float32);a=a[...,None];R_=R_*(1-a)+np.array([214,236,244.])*a;im[y0:y1,x0:x1]=R_
cv2.imwrite(W+'/out/tokoh.png',im)
