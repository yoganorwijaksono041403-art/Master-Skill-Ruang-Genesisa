import sys;sys.path.insert(0,'.claude/skills/ruang-genesis/scripts')
from compose import render_figure
from animate import pose_at
from common import font,color
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
W,H=1080,1920
bg=Image.open('projects/ucapan-natal/klip/bertetangga/0150.jpg').convert('RGB').resize((W,H))
bg=ImageEnhance.Brightness(ImageEnhance.Contrast(bg).enhance(1.12)).enhance(1.12)
sh=Image.new('L',(W,H),0);d=ImageDraw.Draw(sh)
for y in range(H):d.line((0,y,W,y),fill=int(200*max(0,1-y/760)))
bg.paste((4,5,9),(0,0),sh)
a,foot,_=render_figure(pose_at('berdiri',.6,2,{}),'rg-main',1080)
x,y=int(W/2-foot[0]),int(1870-foot[1])
g=Image.new('RGBA',a.size,(230,170,80,0));g.putalpha(a.split()[3].filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(v*.5)))
bg.paste(g,(x,y),g);bg.paste(a,(x,y),a)
d=ImageDraw.Draw(bg)
def t(s,fs,y,c):
    f=font('title',fs)
    while d.textlength(s,font=f)>W*.92:fs-=2;f=font('title',fs)
    d.text(((W-d.textlength(s,font=f))/2,y),s,font=f,fill=c,stroke_width=max(3,fs//16),stroke_fill=(8,7,8))
t('SELAMAT NATAL?',150,150,(255,255,255));t('Antara Akidah & Akhlak'.upper(),84,310,color('gold'))
bg.save('../../kirim/ucapan-natal-thumbnail.jpg',quality=93)
bg.resize((540,960)).save('../../th.png')
