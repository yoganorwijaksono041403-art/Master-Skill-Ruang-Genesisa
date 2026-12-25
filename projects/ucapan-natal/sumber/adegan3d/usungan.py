import sys;sys.path.insert(0,'/tmp/claude-0/s/483400124632/scratchpad/natal3d')
from b import *
import mathutils
O='/tmp/claude-0/s/483400124632/scratchpad/engine/RUANG-GENESIS/projects/ucapan-natal/foto/'
start(exposure=.0);K.world_hdri('kiara_1_dawn',.35,rot_deg=60);K.light_sun((-62,0,-58),3.6,(1,.80,.58),1.5);kn=K.mat_pbr('kain','rough_linen',3,tint=(.95,.88,.74));wd=K.mat_pbr('k','wood_table_worn',1)
for y in(-.3,.3):K.cylinder('pikul',(0,y,0),.035,3.0,wd,rot=(0,R(90),0))
K.box('u',(0,0,.04),(1.95,.62,.06),wd,bevel=.01)
for x in(-.7,0,.7):K.cylinder('p',(x,0,0),.028,.66,wd,rot=(R(90),0,0))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=160,y_subdivisions=90,size=1,location=(0,0,.08));c=bpy.context.object
for v in c.data.vertices:
    x,y=v.co.x*2.04,v.co.y*1.25;f=max(0,abs(y)-.345);q=min(1,f/.12);r=.20*math.exp(-(y/.2)**2)*(1 if abs(x)<.8 else max(0,1-(abs(x)-.8)/.2))+.012*mathutils.noise.noise(mathutils.Vector((x*5,y*6,0)));w=math.sin(x*19+1.3*math.sin(x*5))
    v.co=(x,math.copysign(min(abs(y),.345)+q*(.028+.030*w+.012*math.sin(x*43)),y),r-f*1.2+.010*w*q)
bpy.ops.object.shade_smooth();c.data.materials.append(kn)
cam((0,-9,.5),(0,-9,.5),(0,0,.02),(0,0,.02),1,lens=95,fstop=16,focus=(0,0,0))
s=bpy.context.scene;s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.resolution_x,s.render.resolution_y=1500,520;s.cycles.samples=48;s.render.filepath=O+'usungan.png';s.frame_set(1);bpy.ops.render.render(write_still=True)
