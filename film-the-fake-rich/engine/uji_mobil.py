import bpy,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
from dasar import *
import mobil
dunia_hdr('hansaplatz',1.3,60);bpy.ops.mesh.primitive_plane_add(size=80);bpy.context.object.data.materials.append(pbr('aspal','asphalt_02',.35,rough=.4,darken=.6))
for i,n in enumerate(sys.argv[2].split(',')):
    r=mobil.buat(n);r.location=((i%2)*5.4-2.7,(i//2)*7,0);r.rotation_euler=(0,0,math.radians(float(sys.argv[3])))
lampu((-3,-7,5),(0,0,.5),700,3,(1,.86,.7));lampu((6,-2,4),(0,0,.5),500,2,(.7,.82,1))
kamera((0,-12.5,2.3),(0,1.2,.75),52,1200,620);render(f'{W}/out/{sys.argv[1]}.png',12)
