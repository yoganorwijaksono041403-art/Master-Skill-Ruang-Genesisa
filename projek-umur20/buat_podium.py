import ep3 as E, numpy as np, cv2
from film import *
pl=E.plate("podium"); cam=E.Cam(pl[2]); d,inv=E.warp(pl,cam); d=d.copy()
ps=E.tokoh(5.0,toleh=(12,),kanan=((3.4,-17.,12.,14),),kiri=(E.SAKU,),saku_L=(0,999),prop_R="trophy",ekspresi=((0,"g_senyum"),),kedipan=(0.,),seed=4)
E.actor(d,inv,pl,cam,dict(ch="sb_relasi",pos=(0,3.35),z=.45,act="diam",t0=-3,seed=4,prm=dict(energy=0),post=lambda p,t:ps),1.,5,dict(key=(1.5,1.2,.9),amb=(.32,.34,.42),rim=(1.5,1.1,.6),dir=(-.35,.75,.45),refl=.2),.5)
cv2.imwrite("img/podium_orang.png",(np.clip(d,0,1)[...,::-1]*255).astype(np.uint8))
im=E.linimasa(); im.resize((im.width//3,im.height//3)).save("build/c.jpg")
