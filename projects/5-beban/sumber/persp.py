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
    ImageEnhance.Color(Image.fromarray(r)).enhance(sat).save(f'engine/RUANG-GENESIS/projects/lima-beban/foto/{out}.jpg',quality=93)
import sys
from concurrent.futures import ProcessPoolExecutor as P
J=[('misty_farm_road','jalan_kabut',.293,-2,70,.8,.8,(1,.98,.95)),('rogland_clear_night','bintang',.60,16,85,1.25,1.1,(1,1,1)),
('misty_pines','hutan_kabut',.5,2,75,.55,.7,(.92,.97,1.05)),('goegap_road','jalan_terang',.503,0,70,.92,1.1,(1.06,1,.9)),
('the_sky_is_on_fire','langit_ampunan',.69,12,75,1.05,1.1,(1,1,1)),('champagne_castle_1','jalan_gunung',.43,-2,72,.85,1.05,(1.05,1,.92)),
('lakeside_sunrise','danau_fajar',.60,2,72,.95,1.15,(1.08,1,.88)),('kiara_1_dawn','fajar',.62,6,75,.95,1.1,(1,1,1))]
with P(2) as e: list(e.map(go,*zip(*J)))
W2=Image.new('RGB',(8*200,356))
for i,j in enumerate(J): W2.paste(Image.open(f'engine/RUANG-GENESIS/projects/lima-beban/foto/{j[1]}.jpg').resize((198,352)),(i*200,0))
W2.save('ph2.png')
