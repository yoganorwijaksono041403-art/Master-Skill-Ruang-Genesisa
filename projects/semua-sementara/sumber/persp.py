import numpy as np
from PIL import Image,ImageEnhance
Image.MAX_IMAGE_PIXELS=None
W,H=1240,2204
def go(n,out,yaw,pitch,vf,bright=1.,sat=1.,tint=(1,1,1)):
    im=Image.open(f'photos/{n}.jpg').convert('RGB')
    if im.width>12000: im=im.resize((12000,6000),Image.LANCZOS)
    a=np.asarray(im);h,w=a.shape[:2]
    f=H/2/np.tan(np.radians(vf/2));x,y=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)-H/2+.5)
    p=np.radians(pitch);X=x;Y=-y*np.cos(p)+f*np.sin(p);Z=f*np.cos(p)+y*np.sin(p)
    lon=np.arctan2(X,Z)/(2*np.pi)+yaw;lat=np.arctan2(Y,np.hypot(X,Z))
    u=(lon%1)*w-.5;v=(.5-lat/np.pi)*h-.5
    u0=np.floor(u).astype(int);v0=np.clip(np.floor(v).astype(int),0,h-2);fu=(u-u0)[...,None];fv=np.clip(v-v0,0,1)[...,None]
    g=lambda i,j:a[j,i%w].astype(np.float32)
    r=(g(u0,v0)*(1-fu)+g(u0+1,v0)*fu)*(1-fv)+(g(u0,v0+1)*(1-fu)+g(u0+1,v0+1)*fu)*fv
    r=np.clip(r*np.array(tint)*bright,0,255).astype(np.uint8)
    ImageEnhance.Color(Image.fromarray(r)).enhance(sat).save(f'engine/RUANG-GENESIS/projects/semua-sementara/foto/{out}.jpg',quality=93)
import sys
from concurrent.futures import ProcessPoolExecutor as P
JJ=[('drakensberg_solitary_mountain','gurun_senja',.33,2,75,.72,.75,(1.2,.96,.74)),('drakensberg_solitary_mountain','matahari',.6,18,72,.98,1.3,(1.18,1,.76)),
('dikhololo_night','bimasakti',.545,17,85,1.0,1.1,(.98,.98,1.08)),('misty_dawn','fajar_pohon',.232,8,62,.95,1.15,(1.05,.98,1)),
('misty_dawn','makam_malam',.13,3,66,.34,.45,(.8,.92,1.2)),('blouberg_sunrise_2','langit_luas',.45,12,75,1.05,1.25,(1.08,1,.95)),
('misty_farm_road','jalan_kabut',.293,-2,70,.8,.8,(1,.98,.95)),('lakeside_sunrise','danau_fajar',.60,2,72,.95,1.15,(1.08,1,.88))]
J=[j for j in JJ if j[1]=='matahari']
with P(2) as e: list(e.map(go,*zip(*J)))
