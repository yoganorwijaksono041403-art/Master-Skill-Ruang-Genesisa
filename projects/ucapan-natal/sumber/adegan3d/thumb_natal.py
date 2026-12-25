import sys;sys.path.insert(0,'.claude/skills/ruang-genesis/scripts')
import dunia as DU,numpy as np,math
from compose import render_figure
from animate import pose_at
from common import font,color
from PIL import Image,ImageDraw
W,H=1080,1920
w=DU.spec(dict(hdr="palermo_square",yaw=196,ev=-1.5,tint=(1.18,.95,.76),wall=26,dist=2.9,pitch=2.5,sat=1.15,con=1.25))
cs=DU.camera(w,dict(move="push_in",amount=.02,handheld=0),1,0);img,_=DU.background(w,cs,0,W,H);foc=W/2/math.tan(math.radians(18))
for ch,act,x,d,s in (("ustadz","diam",-.78,.55,.95),("pendeta","diam",.78,.55,.95),("rg-main","berdiri",0,0,1.08)):
    P=(x,w["dist"]+d,0.);z=DU.project(P,cs,w,W,H)[2];h=foc*1.8*s/z
    f,ft,_=render_figure(pose_at(act,.6,2,{}),ch,h);img=DU.place(img,w,cs,f,ft,P,h,W,H)
im=DU.finish(img,W,H);sh=Image.new('L',(W,H));d=ImageDraw.Draw(sh)
for y in range(700):d.line((0,y,W,y),fill=int(190*(1-y/700)))
im.paste((5,5,9),(0,0),sh);d=ImageDraw.Draw(im)
def t(s,fs,y,c):
    f=font('title',fs)
    while d.textlength(s,font=f)>W*.92:fs-=2;f=font('title',fs)
    d.text(((W-d.textlength(s,font=f))/2,y),s,font=f,fill=c,stroke_width=max(3,fs//14),stroke_fill=(8,7,8))
t('SELAMAT NATAL?',150,190,(255,255,255));t('ANTARA AKIDAH & AKHLAK',84,350,color('gold'))
im.save('../../kirim/ucapan-natal-v2-thumbnail.jpg',quality=93);im.resize((405,720)).save('../../th.png')
