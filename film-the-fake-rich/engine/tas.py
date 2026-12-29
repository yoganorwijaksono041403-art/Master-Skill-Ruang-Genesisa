import bpy,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
from dasar import *
import set_lain as L
dunia_warna((.5,.48,.46),.8);L.tas((0,0,0),18);lampu((-1,-1.5,1.5),(0,0,.15),40,.8,(1,.95,.9));lampu((1.2,.4,1),(0,0,.15),30,.5)
kamera((0,-1.6,.30),(0,0,.155),50,420,520);bpy.data.objects['kam'].data.lens=140;S=bpy.context.scene;S.render.film_transparent=True;setel(24);S.render.image_settings.color_mode='RGBA';S.render.filepath=W+'/out/tas.png';bpy.ops.render.render(write_still=True)
