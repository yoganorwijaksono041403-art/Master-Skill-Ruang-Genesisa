"""Isi layar statis (grafik, peta, tabel) untuk monitor di set 3D. python3 tekstur.py"""
import os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
O='/home/user/w/bo/tex';os.makedirs(O,exist_ok=True);FD='/home/user/w/rg/RG/assets/fonts/'
F=lambda n,s:ImageFont.truetype(FD+{'b':'Poppins-SemiBold.ttf','m':'Poppins-Medium.ttf','o':'Oswald-Bold.ttf','c':'Cinzel-Bold.ttf'}[n],s)
def grafik(k,turun=True,w=960,h=560):
    r=np.random.default_rng(k);im=Image.new('RGB',(w,h),(8,10,14));d=ImageDraw.Draw(im);c=(236,54,48) if turun else (60,200,120)
    for i in range(1,8):d.line((0,i*h/8,w,i*h/8),fill=(24,28,36));d.line((i*w/8,0,i*w/8,h),fill=(24,28,36))
    n=64;y=np.cumsum(r.normal(.9 if turun else -.6,1.7,n));y=(y-y.min())/(y.max()-y.min());y=h*.24+y*h*.62
    for i in range(n):
        x=20+i*(w-40)/n;a=y[i];b=y[min(n-1,i+1)];q=c if (b>a)==turun or r.random()<.25 else (60,190,120) if turun else (236,54,48);t=abs(r.normal(0,14));d.line((x+5,min(a,b)-t,x+5,max(a,b)+t),fill=q,width=2);d.rectangle((x,min(a,b),x+10,max(a,b)+3),fill=q)
    d.text((22,14),['DOW','NDX','SPX','NIKKEI','HSI','DAX','FTSE','JKSE','STOXX','KOSPI'][k%10],font=F('b',46),fill=(230,230,232));d.text((w-22,14),f'-{r.uniform(4,13):.2f}%' if turun else '+0.8%',font=F('b',46),fill=c,anchor='ra');return im
def tabel(k,w=960,h=560):
    r=np.random.default_rng(k+50);im=Image.new('RGB',(w,h),(6,8,12));d=ImageDraw.Draw(im)
    for i in range(12):
        y=12+i*45;m=r.random()<.88;c=(240,58,50) if m else (60,200,120);d.rectangle((0,y,w,y+42),fill=(14,17,23) if i%2 else (9,11,16));d.text((20,y+4),''.join(chr(65+int(x)) for x in r.integers(0,26,4)),font=F('b',28),fill=(220,220,224));d.text((520,y+4),f'{r.uniform(8,980):.2f}',font=F('m',28),fill=(220,220,224),anchor='ra');d.text((w-24,y+4),f"{'-' if m else '+'}{r.uniform(.4,18):.2f}%",font=F('b',28),fill=c,anchor='ra')
    return im
def panel(k,judul,c,w=960,h=560,galat=False):
    r=np.random.default_rng(k+9);im=Image.new('RGB',(w,h),(12,16,24));d=ImageDraw.Draw(im);d.rectangle((0,0,w,64),fill=c);d.text((22,8),judul,font=F('b',34),fill=(255,255,255))
    if galat:
        d.polygon([(w/2,150),(w/2-90,310),(w/2+90,310)],outline=(240,70,50),width=10);d.text((w/2,262),'!',font=F('b',90),fill=(240,70,50),anchor='mm');d.text((w/2,390),'KONEKSI TERPUTUS',font=F('o',62),fill=(240,240,240),anchor='mm');d.text((w/2,460),'Server tidak merespons',font=F('m',34),fill=(170,175,185),anchor='mm')
    else:
        for i in range(9):y=90+i*50;d.rounded_rectangle((22,y,w-22,y+40),8,fill=(24,30,42));d.rectangle((36,y+14,36+r.integers(120,420),y+26),fill=(80,96,124));d.ellipse((w-70,y+10,w-50,y+30),fill=(80,200,130))
    return im
if __name__=='__main__':
    for k in range(10):grafik(k).save(f'{O}/g{k}.png')
    for k in range(4):tabel(k).save(f'{O}/t{k}.png');panel(k,'PENGIRIMAN',(28,72,130)).save(f'{O}/p{k}.png')
    panel(1,'SISTEM LOGISTIK',(150,34,30),galat=True).save(f'{O}/x0.png');panel(2,'PENGIRIMAN',(28,72,130),galat=True).save(f'{O}/x1.png')
    a=np.asarray(Image.open('/home/user/w/bo/foto/jkt_malam.jpg').convert('L'),np.float32)/255;s=np.clip((a-.05)/.95,0,1);m=np.clip((s-.30)/.42,0,1)[...,None];m=m*m*(3-2*m);w=(s**.92)[...,None]*(np.array([.62,.80,1.22])*(1-m)+np.array([1.10,.90,.62])*m);Image.fromarray((np.clip(w,0,1)*255).astype(np.uint8)).save(f'{O}/jkt.jpg',quality=93)
    im=Image.new('RGB',(620,877),(240,238,232));d=ImageDraw.Draw(im);d.rectangle((40,40,150,58),fill=(40,60,100));d.text((40,80),'SURAT PEMBERHENTIAN',font=F('o',50),fill=(30,30,34));d.text((40,146),'Pemutusan Hubungan Kerja',font=F('m',30),fill=(60,60,66))
    for i,x in enumerate(['Dengan berat hati kami','menyampaikan bahwa hubungan','kerja Saudara berakhir','terhitung hari ini.','','Masa kerja: 8 tahun','','Hormat kami,','Manajemen']):d.text((40,230+i*52),x,font=F('m',31),fill=(50,50,56))
    d.line((40,760,260,740),fill=(30,50,130),width=5);im.save(f'{O}/phk.png')
    M=[('#c8342b','MIE','GORENG'),('#2a62ad','SUSU','UHT'),('#e3a92a','MINYAK','SAWIT'),('#3b8c4c','TEH','HIJAU'),('#7a4a2a','KOPI','BUBUK'),('#d9d3c6','BERAS','5 KG'),('#e2702f','BISKUIT','GANDUM'),('#5a3a7c','SABUN','CUCI'),('#1f7f86','GARAM','HALUS')]
    for k,(c,a,b) in enumerate(M):
        im=Image.new('RGB',(400,400),c);d=ImageDraw.Draw(im);tx=(250,246,236) if k!=5 else (50,46,40);d.rectangle((0,0,400,46),fill=tuple(int(v*.7) for v in im.getpixel((5,5))));d.ellipse((60,190,340,470),fill=tuple(min(255,int(v*1.25)+18) for v in im.getpixel((5,100))));d.text((200,112),a,font=F('o',92),fill=tx,anchor='mm');d.text((200,184),b,font=F('b',44),fill=tx,anchor='mm');d.ellipse((130,250,270,390),fill=(236,214,160));d.rectangle((0,372,400,400),fill=(245,240,228));im.save(f'{O}/km{k}.png')
    for k in range(2):
        im=Image.new('RGB',(620,877),(243,242,238));d=ImageDraw.Draw(im);d.text((44,40),['LAPORAN KAS','BIAYA IMPOR'][k],font=F('o',54),fill=(30,34,44))
        for i in range(12):d.line((44,140+i*34,560-(i*53%160),140+i*34),fill=(150,152,158),width=8)
        for i in range(6):h=[210,180,150,110,70,40][i];d.rectangle((60+i*88,820-h,120+i*88,820),fill=(196,58,48) if i>2 else (70,100,150))
        im.save(f'{O}/lap{k}.png')
