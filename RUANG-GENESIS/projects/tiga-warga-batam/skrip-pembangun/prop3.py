import sys,math;sys.path.insert(0,'.claude/skills/ruang-genesis/scripts')
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from common import font
D=Path('projects/al-capone/gambar').resolve(); R=np.random.default_rng(4)
def kayu(w,h,c=(62,42,30)):
    y=np.linspace(0,1,h)[:,None]; n=np.repeat(R.normal(0,1,(1,w)),h,0); n=np.cumsum(n,1); n=(n-n.mean())/n.std()
    g=1.15-.5*y+0.05*np.sin(np.arange(h)[:,None]*.11+n*1.4)+.03*R.normal(0,1,(h,w))
    return Image.fromarray(np.clip(np.array(c)[None,None]*g[...,None],0,255).astype('uint8')).convert('RGBA')
def kertas(w,h,c=(236,224,196)):
    n=np.asarray(Image.fromarray((R.random((h//24+2,w//24+2))*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255
    yy,xx=np.mgrid[0:h,0:w]; e=np.minimum.reduce([xx,yy,w-xx,h-yy])/ (min(w,h)*.16)
    g=.9+.14*n-.16*np.clip(1-e,0,1)**2+R.normal(0,.012,(h,w)); return Image.fromarray(np.clip(np.array(c)[None,None]*g[...,None],0,255).astype('uint8')).convert('RGBA')
# bangku penonton (sandaran depan)
b=kayu(1200,420); d=ImageDraw.Draw(b); d.rectangle([0,0,1200,34],fill=(98,68,46)); d.line([(0,36),(1200,36)],fill=(20,14,10),width=6)
for x in range(20,1200,232): d.rounded_rectangle([x,74,x+196,400],8,outline=(28,18,12),width=8); d.line([(x+6,80),(x+190,80)],fill=(110,78,54),width=3)
b.save(D/'bangku.png')
# meja hakim
b=kayu(1200,520,(56,36,26)); d=ImageDraw.Draw(b); d.rectangle([0,0,1200,46],fill=(104,72,48)); d.line([(0,50),(1200,50)],fill=(16,10,8),width=8); d.rounded_rectangle([420,110,780,480],10,outline=(120,88,52),width=8)
b.save(D/'meja.png')
# buku kas
p=kertas(1300,1000,(232,220,190)); d=ImageDraw.Draw(p); d.line([(650,0),(650,1000)],fill=(120,96,70),width=10)
f=font('title',40); hw=font('subtitle',30)
for s in (0,650):
    d.text((s+325,58),'BUKU KAS' if s==0 else 'KEUNTUNGAN HARIAN',font=f,fill=(70,40,30),anchor='mm')
    for i in range(15): d.line([(s+40,120+i*54),(s+610,120+i*54)],fill=(120,140,170),width=2)
    for x in (170,400,520): d.line([(s+x,100),(s+x,930)],fill=(190,70,70),width=2)
def coret(x,y,n,a=7):
    pts=[(x+i*6,y+math.sin(i*1.3+R.random()*2)*a*(.4+.6*R.random())) for i in range(n)]; d.line(pts,fill=(34,34,66),width=3,joint='curve')
for s in (0,650):
    for i in range(14):
        coret(s+52,152+i*54,14); coret(s+186,152+i*54,int(18+R.random()*16)); coret(s+418,152+i*54,14); coret(s+535,152+i*54,10)
p.save(D/'bukukas.png')
# daftar calon juri (nama disamarkan)
p=kertas(820,1040); d=ImageDraw.Draw(p); d.text((410,90),'DAFTAR',font=font('title',64),fill=(50,34,26),anchor='mm'); d.text((410,160),'CALON JURI',font=font('title',64),fill=(50,34,26),anchor='mm'); d.line([(90,215),(730,215)],fill=(80,60,44),width=4)
for i in range(10):
    y=270+i*70; d.text((100,y),f'{i+1}.',font=font('subtitle',34),fill=(60,44,34)); d.rectangle([170,y+4,170+int(260+R.random()*260),y+40],fill=(22,20,22))
p.save(D/'daftar.png')
s=Image.new('RGB',(1500,1000),(70,68,72))
for (n,x,y,w) in (('bangku',10,10,600),('meja',10,240,600),('bukukas',630,10,850),('daftar',10,520,360)):
    q=Image.open(D/(n+'.png')); q.thumbnail((w,700)); s.paste(q,(x,y),q)
q=Image.open('assets/environments/courtroom/vertical_medium_preview/plate.png').convert('RGB'); q.thumbnail((400,480)); s.paste(q,(420,510))
q=Image.open('assets/environments/detective_office/vertical_medium_preview/plate.png').convert('RGB'); q.thumbnail((400,480)); s.paste(q,(760,700) if 0 else (720,680))
s.save('../prop3.jpg')
# koran (rekonstruksi, nama generik)
from cinematic import draw as _d
p=kertas(1000,1240,(226,218,200)); d=ImageDraw.Draw(p); d.text((500,80),'KORAN PAGI',font=font('title',104),fill=(24,22,22),anchor='mm'); d.line([(50,150),(950,150)],fill=(24,22,22),width=6); d.text((500,176),'CHICAGO  ·  OKTOBER 1931',font=font('subtitle',26),fill=(40,36,34),anchor='mm'); d.line([(50,202),(950,202)],fill=(24,22,22),width=3)
d.text((500,275),'SIAPA PRIA INI?',font=font('title',92),fill=(24,22,22),anchor='mm')
from render_video import render_figure,pose_at
fg,ft,_=render_figure(pose_at('diam',1.2,5,dict(expression='takut',seed=1,energy=.3)),'c31_topi3',1100,'high')
b=Image.new('RGBA',(560,560),(104,100,96,255)); b.alpha_composite(fg,(0,0),(int(ft[0]-280),int(ft[1]-1150))) ; b=b.convert('L').convert('RGBA'); p.paste(b,(220,350)); d.rectangle([220,350,780,910],outline=(24,22,22),width=5)
for x0 in (50,360,670):
    for i in range(15): d.line([(x0,950+i*17),(x0+(280 if i%5<4 else 170),950+i*17)],fill=(90,84,78),width=5)
for x0,x1 in ((50,195),(805,950)):
    for i in range(33): d.line([(x0,352+i*17),(x1 if i%6<5 else x1-60,352+i*17)],fill=(90,84,78),width=5)
p.save(D/'koran.png')
for n in ('bangku','meja'):
    q=Image.open(D/(n+'.png')); a=np.asarray(q.convert('RGB'),float); g=a@np.array((.32,.56,.12)); Image.fromarray(np.clip(a*.35+np.stack([g*1.05,g*.98,g*.88],-1)*.6,0,255).astype('uint8')).save(D/(n+'.png'))
