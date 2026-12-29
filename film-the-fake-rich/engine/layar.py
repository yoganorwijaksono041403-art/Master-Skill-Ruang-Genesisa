"""Isi layar ponsel (grafis bergerak): obrolan, panggilan, feed, tagihan, rekening, story, alarm."""
import os,math,json
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from waktu import B,T
W_='/home/user/w';FD=W_+'/rg/RG/assets/fonts/';SW,SH=540,1156
@lru_cache(None)
def F(n,s):return ImageFont.truetype(FD+{'b':'Poppins-SemiBold.ttf','m':'Poppins-Medium.ttf','o':'Oswald-Bold.ttf','c':'Cinzel-Bold.ttf'}[n],s)
sm=lambda x:0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
eo=lambda x:1-(1-max(0,min(1,x)))**3
def dasar(bg=(14,15,19),jam='23.47'):
    im=Image.new('RGB',(SW,SH),bg);d=ImageDraw.Draw(im);d.text((38,20),jam,font=F('b',24),fill=(235,235,240));d.rounded_rectangle((SW-78,24,SW-38,44),5,outline=(235,235,240),width=2);d.rectangle((SW-74,28,SW-52,40),fill=(235,235,240));d.rounded_rectangle((SW/2-60,16,SW/2+60,46),15,fill=(0,0,0));return im,d
def bungkus(d,s,f,w):
    o=[];c=''
    for k in s.split():
        q=(c+' '+k).strip()
        if d.textlength(q,font=f)>w and c:o.append(c);c=k
        else:c=q
    return o+[c]
def avatar(im,x,y,r,kind='clara'):
    d=ImageDraw.Draw(im);bg={'clara':(200,120,135),'genesis':(196,160,84),'anon':(70,74,84),'raka':(224,130,70),'andre':(170,60,50)}[kind];d.ellipse((x-r,y-r,x+r,y+r),fill=bg);R=r*.62;d.ellipse((x-R,y-R*.9,x+R,y+R*1.1),fill=(8,8,10))
    if kind=='clara':d.chord((x-R*1.1,y-R*1.15,x+R*1.1,y+R*.6),180,360,fill=(107,58,36))
    if kind=='anon':d.text((x,y+2),'?',font=F('b',int(r*.9)),fill=(230,230,230),anchor='mm');return
    for s in(-1,1):d.polygon([(x+s*R*.18,y+R*.08),(x+s*R*.68,y-R*.08),(x+s*R*.58,y+R*.22),(x+s*R*.3,y+R*.26)],fill=(245,242,232))
def chat(t,pesan,nama,kind,jam='23.47'):
    """pesan: [(waktu,teks)]; gelembung muncul saat diucapkan"""
    im,d=dasar((11,20,26),jam);d.rectangle((0,62,SW,158),fill=(24,34,42));avatar(im,76,110,34,kind);d.text((126,80),nama,font=F('b',28),fill=(240,240,240));d.text((126,116),'online' if kind!='anon' else 'nomor tidak dikenal',font=F('m',19),fill=(140,170,160));y=196;els=[]
    for a,s in pesan:
        if t<a-1.0:break
        f=F('m',29);L=bungkus(d,s,f,372);h=len(L)*39+34;els.append((a,L,h,f))
    tot=sum(h+20 for *_,h,f in [(a,L,h,f) for a,L,h,f in els]);y=196-max(0,tot-(SH-196-150))
    for a,L,h,f in els:
        if t<a:   # sedang mengetik
            d.rounded_rectangle((30,y,150,y+56),24,fill=(32,46,55))
            for i in range(3):k=.5+.5*math.sin(t*9-i*.9);d.ellipse((58+i*24-6,y+22-4*k,58+i*24+6,y+34-4*k),fill=(150,165,172))
            break
        u=eo((t-a)/.22);w=max(d.textlength(q,font=f) for q in L)+48;yy=y+(1-u)*30;c=tuple(int(17+(v-17)*u) for v in(38,56,66));d.rounded_rectangle((30,yy,30+w,yy+h),22,fill=c)
        for i,q in enumerate(L):d.text((54,yy+16+i*39),q,font=f,fill=tuple(int(40+(v-40)*u) for v in(238,240,240)))
        y+=h+20
    d.rectangle((0,62,SW,158),fill=(24,34,42));avatar(im,76,110,34,kind);d.text((126,80),nama,font=F('b',28),fill=(240,240,240));d.text((126,116),'online' if kind!='anon' else 'nomor tidak dikenal',font=F('m',19),fill=(140,170,160));d.rectangle((0,0,SW,62),fill=(11,20,26));d.text((38,20),jam,font=F('b',24),fill=(235,235,240))
    d.rounded_rectangle((26,SH-92,SW-104,SH-34),28,fill=(32,46,55));d.text((52,SH-78),'Ketik pesan',font=F('m',23),fill=(120,135,142));d.ellipse((SW-92,SH-94,SW-30,SH-32),fill=(24,150,110));return im
def panggilan(t,nama,kind,t0=None,masuk=False,speaker=False,jam='23.49'):
    im,d=dasar((16,18,26),jam);bg=Image.new('RGB',(SW,SH),(16,18,26));q=ImageDraw.Draw(bg);q.ellipse((-140,60,SW+140,760),fill={'clara':(72,34,44),'genesis':(66,54,28)}.get(kind,(40,44,60)));bg=bg.filter(ImageFilter.GaussianBlur(110));im.paste(bg,(0,0));d=ImageDraw.Draw(im);d.text((38,20),jam,font=F('b',24),fill=(235,235,240));k=1+.05*math.sin(t*6) if (masuk and t0 is None) else 1
    if masuk and (t0 is None or t<t0):
        for i in range(3):r=105+((t*70+i*45)%135);a=1-(r-105)/135;d.ellipse((SW/2-r,340-r,SW/2+r,340+r),outline=tuple(int(40+120*a) for _ in range(3)),width=3)
    avatar(im,SW/2,340,int(100*k),kind);d.text((SW/2,500),nama,font=F('b',50),fill=(245,245,245),anchor='mm');s='Panggilan masuk…' if masuk and (t0 is None or t<t0) else ('Memanggil…' if t0 is None or t<t0 else f'{int(t-t0)//60:02d}:{int(t-t0)%60:02d}');d.text((SW/2,560),s,font=F('m',27),fill=(190,195,205),anchor='mm')
    if masuk and (t0 is None or t<t0):
        for x,c in((150,(214,58,52)),(390,(44,176,92))):d.ellipse((x-52,900-52,x+52,900+52),fill=c);d.arc((x-24,888-14,x+24,888+34),200 if x>300 else 200,340,fill=(255,255,255),width=9)
    else:
        for i,(x,l) in enumerate(((120,'bisu'),(270,'speaker'),(420,'papan'))):on=speaker and l=='speaker';d.ellipse((x-42,740-42,x+42,740+42),fill=(236,236,240) if on else (52,56,68));d.text((x,800),l,font=F('m',20),fill=(200,204,212),anchor='mm');d.polygon([(x-14,732),(x-4,732),(x+8,720),(x+8,760),(x-4,748),(x-14,748)],fill=(30,30,34) if on else (225,228,235)) if l=='speaker' else d.ellipse((x-9,731,x+9,749),fill=(225,228,235))
        d.ellipse((SW/2-52,930-52,SW/2+52,930+52),fill=(214,58,52));d.arc((SW/2-24,918-6,SW/2+24,918+40),200,340,fill=(255,255,255),width=9)
    return im
# ---------------------------------------------------------------- foto: tokoh 2.5D di plat 3D / HDRI
def pandang(h,yaw,pitch,fov,w,hh,ev=1.0):
    im=cv2.imread(f'{W_}/ph/hdri/{h}.hdr',-1);H,W=im.shape[:2];f=.5*w/math.tan(math.radians(fov)/2);X,Y=np.meshgrid(np.arange(w)-w/2,np.arange(hh)-hh/2);d=np.stack([X,-Y,np.full_like(X,f)],-1).astype(np.float32);d/=np.linalg.norm(d,axis=-1,keepdims=True);p=math.radians(pitch);y=d[...,1]*math.cos(p)+d[...,2]*math.sin(p);z=-d[...,1]*math.sin(p)+d[...,2]*math.cos(p);lo=np.arctan2(d[...,0],z)+math.radians(yaw);la=np.arcsin(np.clip(y,-1,1));u=((lo/(2*math.pi)+.5)%1*W).astype(np.float32);v=((.5-la/math.pi)*H).astype(np.float32);o=cv2.remap(im,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);o=o*ev/max(1e-3,np.percentile(o,60))*.32;o=o/(1+o*.55);return (np.clip(o,0,1)**(1/2.2)*255).astype(np.uint8)[:,:,::-1]
def tempel(bg,ch,x,y,k,**kw):
    import akting as AK;from character import draw_character,foot_y;mode=kw.pop('mode','depan');d=kw.pop('d',1);p=AK.pose(ch,d,mode,-50,kw.pop('keys',None),kw.pop('ex','t_angkuh'),kw.pop('look',.3),3,bicara_=False,ges=False,**kw);from dataclasses import replace;p=replace(p,eye_open=1);a,(hx,hy)=draw_character(p,ch,px_per_unit=k,ss=2,quality='high');sh=Image.new('RGBA',a.size,(0,0,0,0));bg.paste(a,(int(x-hx),int(y-hy-foot_y(ch)*k)),a);return bg
KL='pw_clara_gaun' if os.environ.get('RGDESAIN')=='baru' else 'fr_clara'
FOTO=['resto','mobil','tas','hotel','rumah','pantai','jet']
@lru_cache(None)
def foto(n):
    p=f'{W_}/out/foto_{n}.png'
    if os.path.exists(p):return Image.open(p).convert('RGB')
    s=(540,620);P_=W_+'/plates'
    def plat(v,x0,y0,w):
        i=Image.open(f'{P_}/{v}/plate.png').convert('RGB');W=i.width;h=int(w*W*s[1]/s[0]);return i.crop((int(x0*W),int(y0*i.height),int(x0*W+w*W),int(y0*i.height)+h)).resize(s,Image.LANCZOS)
    if n=='resto':im=tempel(plat('r_lebar',.12,.30,.76),KL,270,790,7.4,keys=[(-99,dict(hand_R=(14,-22),hand_L=(-9,-4),head_tilt=-5),0)],propR='teacup')
    elif n=='mobil':im=tempel(plat('j_mewah',.0,.30,1.0),KL,150,640,5.0,keys=[(-99,dict(hand_R=(8,-4),hand_L=(-15,-14),head_tilt=5),0)])
    elif n=='tas':im=plat('c_cu',.30,.52,.70)
    elif n=='hotel':im=tempel(Image.fromarray(pandang('hotel_room',20,-6,80,*s,1.1)),KL,330,700,6.0,keys=[(-99,dict(hand_R=(17,-31),hand_L=(-9,-4),head_tilt=6),0)],propR='phone')
    elif n=='rumah':im=Image.fromarray(pandang('suburban_garden',172,1,58,*s,1.0))
    elif n=='pantai':im=Image.fromarray(pandang('umhlanga_sunrise',40,2,75,*s,1.0))
    else:im=Image.fromarray(pandang('ballroom',0,4,85,*s,1.0))
    im.save(p);return im
def feed(t,t0,geser=(),cap=True,zoom=0):
    """profil media sosial generik (tanpa merek)"""
    im,d=dasar((250,250,251),'23.58');im.paste((250,250,251),(0,0,SW,SH));d.text((38,20),'23.58',font=F('b',24),fill=(20,20,24));d.rounded_rectangle((SW/2-60,16,SW/2+60,46),15,fill=(0,0,0));off=sum(sm((t-a)/.55)*870 for a in geser)+0
    y=70-off
    for i,n in enumerate(['resto','tas','hotel','mobil']):
        yy=y+i*870+ (0)
        if yy>SH or yy<-800:continue
        avatar(im,54,yy+44,28,'clara');d=ImageDraw.Draw(im);d.text((94,yy+16),'clara.luxe',font=F('b',25),fill=(20,20,24));d.text((94,yy+46),['Skyline Dining','Private Collection','Grand Suite','Night Drive'][i],font=F('m',18),fill=(110,110,118));im.paste(foto(n),(0,int(yy+84)))
        yb=yy+84+620;q=sm((t-t0-.6-i*.9)/.2);hc=(225,48,70)
        d.polygon([(38,yb+30),(52,yb+18),(62,yb+28),(72,yb+18),(86,yb+30),(62,yb+58)],fill=hc);d.text((104,yb+18),f'{[12841,20317,17902,31264][i]:,}'.replace(',','.')+' suka',font=F('b',23),fill=(20,20,24))
        if cap and i==0:d.text((36,yb+66),'Born to live expensive.',font=F('b',25),fill=(20,20,24));d.text((36,yb+98),'Never settle for less.',font=F('b',25),fill=(20,20,24))
    d.rectangle((0,0,SW,62),fill=(250,250,251));d.text((38,20),'23.58',font=F('b',24),fill=(20,20,24));d.rounded_rectangle((SW/2-60,16,SW/2+60,46),15,fill=(0,0,0))
    if zoom:z=1+zoom;w,h=SW/z,SH/z;im=im.crop((int((SW-w)/2),int((SH-h)*.30),int((SW+w)/2),int((SH-h)*.30+h))).resize((SW,SH),Image.BICUBIC)
    return im
def kartu(im,y,u,judul,sub,rp,c,tag='JATUH TEMPO'):
    if u<=0:return
    d=ImageDraw.Draw(im);x=30+(1-eo(u))*SW;d.rounded_rectangle((x,y,x+SW-60,y+150),24,fill=(38,40,50));d.rounded_rectangle((x,y,x+12,y+150),6,fill=c);d.text((x+34,y+18),judul,font=F('b',30),fill=(245,245,248));d.text((x+34,y+60),sub,font=F('m',21),fill=(170,174,186));d.text((x+34,y+94),rp,font=F('b',33),fill=(255,214,120));w=d.textlength(tag,font=F('b',17))+24;d.rounded_rectangle((x+SW-84-w,y+20,x+SW-84,y+52),14,fill=(190,44,44));d.text((x+SW-84-w/2,y+36),tag,font=F('b',17),fill=(255,240,240),anchor='mm')
def tagihan(t,W,judul='Notifikasi',jam='23.59'):
    im,d=dasar((16,17,22),jam);d.text((34,84),judul,font=F('b',38),fill=(245,245,248));n=sum(t>=a for a in W);d.rounded_rectangle((SW-100,88,SW-34,132),20,fill=(214,48,48));d.text((SW-67,110),str(n),font=F('b',26),fill=(255,255,255),anchor='mm')
    D=[('PayLater','Tagihan bulan ini','Rp3.450.000',(80,150,255),'TERLAMBAT'),('Kartu Kredit','Minimum pembayaran','Rp1.980.000',(240,120,60),'JATUH TEMPO'),('Cicilan Barang','Cicilan ke-4 dari 12','Rp1.250.000',(150,110,255),'JATUH TEMPO'),('Pinjaman Pribadi','Angsuran tertunggak','Rp2.700.000',(230,70,90),'TERLAMBAT'),('Rani','“Clar, uangku kapan dibalikin?”','Rp800.000',(90,200,140),'PESAN')]
    for i,(a,q) in enumerate(zip(W,D)):kartu(im,156+i*168,(t-a)/.35,*q)
    return im
def utang2(t,a):   # paylater, kartu kredit, pinjaman, tagihan (ep. 2g)
    return tagihan(t,a,'Tagihan Clara')
def story(t,t0):
    im=foto('cermin' if os.path.exists(W_+'/out/foto_cermin.png') else 'hotel').copy();k=SH/im.height;im=im.resize((int(im.width*k),SH),Image.LANCZOS);x=(im.width-SW)//2;im=im.crop((x,0,x+SW,SH));o=Image.new('RGB',(SW,SH),(0,0,0));im=Image.blend(im,o,.12);d=ImageDraw.Draw(im);p=max(0,min(1,(t-t0)/4));d.rounded_rectangle((20,18,SW-20,24),3,fill=(150,150,150));d.rounded_rectangle((20,18,20+(SW-40)*p,24),3,fill=(255,255,255));avatar(im,56,70,28,'clara');d.text((98,50),'clara.luxe',font=F('b',25),fill=(255,255,255));d.text((98,80),'baru saja',font=F('m',18),fill=(225,225,225))
    u=eo((t-t0-.2)/.4);s=['Another day,','another luxury.']
    for i,q in enumerate(s):w=d.textlength(q,font=F('b',44));d.rounded_rectangle((SW/2-w/2-18,820+i*66+(1-u)*60,SW/2+w/2+18,880+i*66+(1-u)*60),12,fill=(250,246,240));d.text((SW/2,850+i*66+(1-u)*60),q,font=F('b',44),fill=(30,24,26),anchor='mm')
    return im
def bank(t,t0):
    im,d=dasar((12,32,60),'11.58');d.text((36,90),'Halo, Clara',font=F('m',28),fill=(190,206,230));d.rounded_rectangle((30,150,SW-30,430),30,fill=(28,72,132));d.text((60,184),'Saldo rekening',font=F('m',26),fill=(190,210,236));u=eo((t-t0)/.9);v=int(4700000*(1-u)+47000*u) if u<1 else 47000;d.text((60,232),'Rp'+f'{v:,}'.replace(',','.'),font=F('b',68),fill=(255,255,255) if u<1 else (255,120,110));d.text((60,350),'Tabungan  ••••  0417',font=F('m',23),fill=(170,196,230))
    for i,(a,b) in enumerate((('Sewa gaun','-Rp650.000'),('Kafe rooftop','-Rp485.000'),('Taksi premium','-Rp212.000'),('Cicilan kartu','-Rp1.200.000'))):y=480+i*104;d.rounded_rectangle((30,y,SW-30,y+88),20,fill=(20,48,88));d.text((56,y+26),a,font=F('m',26),fill=(225,232,244));d.text((SW-56,y+26),b,font=F('b',26),fill=(255,150,140),anchor='ra')
    return im
def alarm(t,t0):
    im,d=dasar((10,10,14),'11.42');k=1+.04*math.sin(t*22);d.text((SW/2,330),'11.42',font=F('b',int(140*k)),fill=(255,255,255),anchor='mm');d.text((SW/2,440),'Alarm ke-7',font=F('m',32),fill=(200,200,210),anchor='mm');d.rounded_rectangle((90,820,SW-90,910),45,fill=(240,150,40));d.text((SW/2,865),'Tunda',font=F('b',34),fill=(20,14,8),anchor='mm');d.rounded_rectangle((90,940,SW-90,1030),45,fill=(48,48,58));d.text((SW/2,985),'Matikan',font=F('b',32),fill=(230,230,236),anchor='mm');return im
def notif(t,a,geser):
    """beranda feed + notifikasi PayLater turun lalu digeser pergi"""
    im=feed(t,a-3);d=ImageDraw.Draw(im);u=eo((t-a)/.35);g=sm((t-geser)/.4)
    x=20+g*620;y=-170+u*236;d.rounded_rectangle((x,y,x+SW-40,y+158),28,fill=(34,36,46));d.rounded_rectangle((x+22,y+30,x+92,y+100),18,fill=(80,150,255));d.text((x+57,y+65),'P',font=F('b',44),fill=(255,255,255),anchor='mm');d.text((x+112,y+22),'PayLater',font=F('b',26),fill=(245,245,248))
    for i,q in enumerate(('Tagihan PayLater Anda','telah jatuh tempo.')):d.text((x+112,y+58+i*36),q,font=F('m',27),fill=(230,232,240))
    return im
def impian(t):
    k=[('mobil',T('5c:mobil')),('rumah',T('5c:rumah')),('pantai',T('5c:sering'))];im,d=dasar((250,248,246),'20.14');n='mobil'
    for a,b in k:
        if t>=b-.12:n=a
    q=foto(n);h=int(q.height*1.45);z=q.resize((int(q.width*1.45),h),Image.LANCZOS);im.paste(z.crop(((z.width-SW)//2,0,(z.width-SW)//2+SW,h)),(0,120));d.rectangle((0,0,SW,120),fill=(250,248,246));d.text((36,58),'Wishlist #calonsuami',font=F('b',32),fill=(30,24,28));l={'mobil':'Mobil bagus','rumah':'Rumah bagus','pantai':'Sering liburan'}[n];d.rounded_rectangle((30,150,SW-30,240),24,fill=(255,255,255));d.text((56,168),'✓' if 0 else l,font=F('b',38),fill=(176,60,90));return im
def pinjam(t,t0):
    im,d=dasar((240,243,248),'21.05');d.rectangle((0,0,SW,150),fill=(26,94,170));d.text((36,78),'Pengajuan Pinjaman',font=F('b',36),fill=(255,255,255))
    for i,(a,b) in enumerate((('Nama peminjam','DIMAS'),('Penjamin','—'),('Digunakan oleh','Clara'),('Tenor','24 bulan'))):
        y=190+i*142;u=eo((t-t0-i*.22)/.3);d.text((40,y),a,font=F('m',24),fill=(110,118,130));d.rounded_rectangle((36,y+36,SW-36,y+108),14,fill=(255,255,255),outline=(200,30,40) if i==0 else (205,210,220),width=5 if i==0 else 2);d.text((58,y+72),b if u>.5 else '',font=F('b',32),fill=(200,30,40) if i==0 else (30,34,44),anchor='lm')
    k=1+.03*math.sin(t*7);d.rounded_rectangle((60,860,SW-60,960),30,fill=(30,150,96));d.text((SW/2,910),'AJUKAN',font=F('b',int(36*k)),fill=(255,255,255),anchor='mm');return im
def anon(t):
    P=[('9a','Kalau kalian pikir Clara satu-satunya yang hidup seperti itu, kalian salah.'),('9c','Teman-temannya juga begitu. Mereka saling pinjam tas, mobil, uang, bahkan tempat untuk membuat konten.'),('9e','Besok kalau mau tahu kenyataannya, datang ke tempat mereka biasa berkumpul. Ada sesuatu yang harus kalian lihat.'),('9m','Jangan datang sendirian. Clara sudah tahu ada orang yang mulai mencari tahu.')]
    return chat(t,[(T(a)-.15,s) for a,s in P],'+62 8•• •••• 0194','anon','00.26')
