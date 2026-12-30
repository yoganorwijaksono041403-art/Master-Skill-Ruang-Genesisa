"""Isi layar bergerak BLACKOUT: grafik pasar, papan kurs, ATM, aplikasi bank, siaran berita, obrolan."""
import math,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from waktu import B,T
FD='/home/user/w/rg/RG/assets/fonts/'
@lru_cache(None)
def F(n,s):return ImageFont.truetype(FD+{'b':'Poppins-SemiBold.ttf','m':'Poppins-Medium.ttf','o':'Oswald-Bold.ttf','c':'Cinzel-Bold.ttf'}[n],s)
sm=lambda x:0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
M_=(240,58,50);H_=(60,205,125)
@lru_cache(None)
def deret(k,naik):
    r=np.random.default_rng(k);n=70;x=np.linspace(0,1,n);y=(.25+.10*np.sin(x*9)+.55*np.clip((x-.38)/.62,0,1)**1.35)+r.normal(0,.016,n);y=np.clip(y,.05,.95);return (1-y if naik else y),r.random(n)
def pasar(t,judul,a,b,k=1,naik=False,v0=0,v1=-9.8,sub='',W=960,H=709):
    """grafik lilin yang bergerak dari a ke b"""
    im=Image.new('RGB',(W,H),(8,10,15));d=ImageDraw.Draw(im);c=H_ if naik else M_;u=sm((t-a)/(b-a))*.62+.38 if t>a else .38;u=min(1,u+.006*math.sin(t*5))
    for i in range(1,9):d.line((0,i*H/9,W,i*H/9),fill=(22,27,36));d.line((i*W/9,0,i*W/9,H),fill=(22,27,36))
    y,rr=deret(k,naik);n=len(y);m=max(4,int(u*n));top=H*.30;hh=H*.60
    P=[]
    for i in range(m):
        x=24+i*(W-60)/n;p=top+y[i]*hh;q=top+y[max(0,i-1)]*hh;dn=(p>q)!=naik;col=c if (p>q)==(not naik) else (H_ if not naik else M_);s=6+rr[i]*16;d.line((x+5,min(p,q)-s,x+5,max(p,q)+s),fill=col,width=2);d.rectangle((x,min(p,q),x+10,max(p,q)+3),fill=col);P.append((x+5,p))
    d.line(P[-1]+(W,P[-1][1]),fill=c,width=2);v=v0+(v1-v0)*sm((t-a)/(b-a));d.rounded_rectangle((W-178,P[-1][1]-24,W-6,P[-1][1]+24),8,fill=c);d.text((W-92,P[-1][1]),f'{v:+.1f}%',font=F('b',32),fill=(255,255,255),anchor='mm')
    d.text((28,18),judul,font=F('o',66),fill=(240,240,242));d.text((30,104),sub,font=F('m',32),fill=(150,158,172));d.text((W-28,20),f'{v:+.1f}%',font=F('o',84),fill=c,anchor='ra');return im
def saham(t):
    q=[(T('1d')-9,'AMERIKA',1,-9.8),(T('1d:bursa'),'ASIA',2,-10.4),(max(T('1d:bursa')+1.2,[s for w,s in B['1d']['w'] if w.startswith('bursa')][1]),'EROPA',4,-8.9)];a,n,k,v=[x for x in q if t>=x[0]-.05][-1];a=max(a,T('1d')-.3);return pasar(t,n,a-.6,a+1.6,k,v1=v,sub='INDEKS SAHAM')
def uap(t):
    a=T('1e');im=pasar(t,'NILAI PASAR GLOBAL',a-1,a+3,7,v1=-14.2,sub='dalam hitungan jam');d=ImageDraw.Draw(im);u=sm((t-T('1e:menguap')+.3)/.7);d.rectangle((0,560,960,709),fill=(60,12,12));d.text((480,634),'TRILIUNAN DOLAR HILANG',font=F('o',int(60+14*u)),fill=(255,int(230-60*u),int(220-90*u)),anchor='mm');return im
def bitkoin(t):
    a=pasar(t,'BITCOIN',T('1f')-.6,T('1f')+2.6,11,v1=-41.0,sub='ASET KRIPTO',W=960,H=736).resize((800,613),Image.LANCZOS);im=Image.new('RGB',(960,736),(8,10,15));im.paste(a,(80,96));return im
def jual(t):
    a=T('1f:investor');im=Image.new('RGB',(960,709),(8,10,15));d=ImageDraw.Draw(im);d.text((28,18),'ANTREAN ORDER',font=F('o',60),fill=(240,240,242));d.text((70,104),'JUAL',font=F('b',38),fill=M_);d.text((560,104),'BELI',font=F('b',38),fill=H_);r=np.random.default_rng(3);u=sm((t-a)/4.2)
    for i in range(10):
        y=164+i*52;w=int(430*min(1,(.35+.65*r.random())*(.5+.9*u)));d.rectangle((40,y,40+w,y+40),fill=(120,26,24));d.text((54,y+1),f'{r.integers(100,999)}.{r.integers(100,999)}',font=F('b',28),fill=(255,220,216));b=max(0,(.6*r.random()+.2)*(1-u*1.25));d.rectangle((520,y,520+int(400*b),y+40),fill=(18,86,54))
        if b<.02:d.text((536,y+1),'—',font=F('b',28),fill=(90,96,108))
    return im
def henti(t):
    a=T('1l:beberapa');im=pasar(min(t,a+.8),'SPX',a-6,a+.8,5,v1=-13.0,sub='PERDAGANGAN',W=960,H=561);d=ImageDraw.Draw(im)
    if t>T('1l:dihentikan')-.15:
        k=.5+.5*math.sin((t-a)*7);d.rectangle((60,190,900,410),fill=(120+int(50*k),14,14));d.text((480,262),'DIHENTIKAN',font=F('o',104),fill=(255,255,255),anchor='mm');d.text((480,358),'SEMENTARA',font=F('o',62),fill=(255,220,214),anchor='mm')
    return im
def dolar(t):return pasar(t,'DOLAR AS',T('1p')-.4,T('1p')+2.0,9,naik=True,v1=7.6,sub='INDEKS DOLAR')
def kurs(t):
    im=Image.new('RGB',(1072,960),(10,11,14));d=ImageDraw.Draw(im);d.rectangle((0,0,1072,116),fill=(120,20,22));d.text((536,58),'KURS HARI INI',font=F('o',76),fill=(255,240,220),anchor='mm');a,b=T('2b'),T('2d:dua')+1.2;u=min(1,max(0,(t-a)/(b-a)));v=16200+(25040-16200)*u**1.25
    v=int(v/10)*10+(int(t*6)%4)*10*(u<1);dg=lambda s,x,y,f,c:d.text((x,y),s,font=f,fill=c,anchor='rm')
    d.text((40,250),'USD',font=F('o',150),fill=(240,240,240),anchor='lm');dg(f'{v:,}'.replace(',','.'),1034,250,F('o',190),(255,70,54) if (int(t*3)%2 or u>=1) else (255,130,90))
    for i,(n,k) in enumerate((('SGD',.745),('EUR',1.09),('JPY',.0066*100),('CNY',.139))):y=440+i*128;d.line((30,y-62,1042,y-62),fill=(40,42,50),width=3);d.text((40,y),n,font=F('o',82),fill=(200,204,212),anchor='lm');dg(f'{int(v*k*.98):,}'.replace(',','.'),1034,y,F('o',88),(255,150,70))
    return im
def dasar(bg=(16,19,27),jam='11.25'):
    im=Image.new('RGB',(540,1156),bg);d=ImageDraw.Draw(im);c=(20,20,24) if sum(bg)>400 else (235,235,240);d.text((38,20),jam,font=F('b',24),fill=c);d.rounded_rectangle((462,24,502,44),5,outline=c,width=2);d.rectangle((466,28,488,40),fill=c);d.rounded_rectangle((210,16,330,46),15,fill=(0,0,0));return im,d
def _arc(d,x,y,r,t,c):d.arc((x-r,y-r,x+r,y+r),(t*300)%360,(t*300)%360+270,fill=c,width=9)
def app(t):
    im,d=dasar((238,241,246));d.rectangle((0,62,540,250),fill=(14,43,78));d.text((270,140),'BANK ARUNIKA',font=F('c',42),fill=(255,217,138),anchor='mm');d.text((270,196),'Mobile Banking',font=F('m',24),fill=(200,212,230),anchor='mm');a=T('3e:transfer')-.15
    if t<a:
        _arc(d,270,540,62,t,(14,43,78));d.text((270,660),'Memuat…',font=F('m',32),fill=(70,80,96),anchor='mm')
        if t>T('3e:bisa'):d.rounded_rectangle((40,760,500,930),24,fill=(250,226,224));d.text((270,815),'Aplikasi tidak dapat',font=F('b',30),fill=(170,30,28),anchor='mm');d.text((270,862),'dibuka saat ini',font=F('b',30),fill=(170,30,28),anchor='mm')
    else:
        u=sm((t-a)/.25);r=int(80*u);d.ellipse((270-r,470-r,270+r,470+r),fill=(206,44,38))
        if u>.8:
            for s in(-1,1):d.line((270-32*s,438,270+32*s,502),fill=(255,255,255),width=15)
        d.text((270,620),'TRANSFER GAGAL',font=F('o',62),fill=(170,30,28),anchor='mm');d.text((270,694),'Sistem sedang gangguan',font=F('m',29),fill=(70,80,96),anchor='mm');d.rounded_rectangle((60,800,480,884),20,fill=(14,43,78));d.text((270,842),'Coba lagi',font=F('b',32),fill=(255,255,255),anchor='mm')
    return im
def atm(t,awal=None):
    im=Image.new('RGB',(640,582),(14,43,78));d=ImageDraw.Draw(im);d.rectangle((0,0,640,96),fill=(10,30,58));d.text((320,48),'BANK ARUNIKA',font=F('c',44),fill=(255,217,138),anchor='mm');k=int(t*2)%2
    d.polygon([(320,130),(240,270),(400,270)],outline=(255,196,60),width=9);d.text((320,226),'!',font=F('b',84),fill=(255,196,60),anchor='mm');d.text((320,340),'TIDAK DAPAT',font=F('o',64),fill=(255,255,255),anchor='mm');d.text((320,414),'MELAYANI PENARIKAN',font=F('o',52),fill=(255,255,255),anchor='mm')
    if k:d.text((320,506),'Mohon maaf atas ketidaknyamanan ini',font=F('m',28),fill=(190,206,228),anchor='mm')
    return im
def saldo(t):
    im,d=dasar((250,250,252),'13.40');a=T('3r');d.rectangle((0,62,540,220),fill=(30,96,72));d.text((270,140),'TARIK SELURUH SALDO',font=F('o',44),fill=(255,255,255),anchor='mm');u=sm((t-a-.4)/2.2);v=int(48250000*(1-u));d.text((270,360),'Saldo',font=F('m',32),fill=(100,106,116),anchor='mm');d.text((270,440),f'Rp{v:,}'.replace(',','.'),font=F('o',78),fill=(206,44,38) if u>.05 else (30,34,40),anchor='mm')
    n=int(1+min(5,max(0,(t-a)*1.4)))
    for i in range(n):y=560+i*92;d.rounded_rectangle((36,y,504,y+76),16,fill=(240,242,245));d.text((58,y+20),['Penarikan tunai','Transfer keluar','Penarikan tunai','Tutup rekening','Transfer keluar'][i%5],font=F('b',27),fill=(40,46,56));d.text((486,y+22),'diproses',font=F('m',23),fill=(200,120,30),anchor='ra')
    return im
def tekanan(t):
    """3s: beberapa bank, bilah dana turun"""
    im=Image.new('RGB',(960,709),(8,10,15));d=ImageDraw.Draw(im);d.text((28,18),'PENARIKAN DANA',font=F('o',60),fill=(240,240,242));a=T('3s');u=sm((t-a)/3.4);d.text((30,96),'sejumlah bank',font=F('m',32),fill=(150,158,172))
    for i,(n,e) in enumerate((('BANK A',.74),('BANK B',.62),('BANK C',.82),('BANK D',.55),('BANK E',.69))):y=170+i*104;d.text((30,y+8),n,font=F('b',40),fill=(220,224,232));d.rounded_rectangle((230,y,920,y+66),12,fill=(24,29,40));w=690*(1-e*u);c=(60,205,125) if 1-e*u>.7 else (240,170,50) if 1-e*u>.45 else M_;d.rounded_rectangle((230,y,230+max(24,w),y+66),12,fill=c)
    return im
def logistik(t):
    im=Image.new('RGB',(960,562),(10,14,22));d=ImageDraw.Draw(im);d.rectangle((0,0,960,70),fill=(150,34,30));d.text((26,10),'SISTEM PENGIRIMAN',font=F('b',38),fill=(255,255,255));p=T('4h');
    if p+.6<t<T('4i')+.2:_arc(d,480,270,80,t,(90,150,230));d.text((480,420),'Menyambung ulang…',font=F('m',44),fill=(200,206,216),anchor='mm')
    else:
        k=int(t*2.4)%2;c=(240,70,50) if k else (150,40,34);d.polygon([(480,110),(380,290),(580,290)],outline=c,width=12);d.text((480,236),'!',font=F('b',104),fill=c,anchor='mm');d.text((480,370),'TIDAK DAPAT DIAKSES',font=F('o',70),fill=(245,245,245),anchor='mm');d.text((480,452),'Data pengiriman: 0',font=F('m',38),fill=(170,176,188),anchor='mm')
    return im
def edc(t):
    im=Image.new('RGB',(480,620),(232,236,240));d=ImageDraw.Draw(im);a=T('4l:gagal')-.25
    if t<a:_arc(d,240,240,80,t,(30,90,160));d.text((240,420),'Memproses…',font=F('b',46),fill=(40,50,64),anchor='mm')
    else:d.rectangle((0,0,480,620),fill=(180,30,28));d.text((240,210),'TRANSAKSI',font=F('o',84),fill=(255,255,255),anchor='mm');d.text((240,320),'GAGAL',font=F('o',120),fill=(255,255,255),anchor='mm');d.text((240,470),'Tidak ada koneksi',font=F('m',38),fill=(255,214,208),anchor='mm')
    return im
def pompa(t):
    im=Image.new('RGB',(640,490),(12,14,18));d=ImageDraw.Draw(im);k=int(t*2)%2;d.text((320,90),'PEMBAYARAN',font=F('o',84),fill=(240,240,240),anchor='mm');d.rounded_rectangle((60,160,580,300),18,fill=(190,34,28) if k else (110,24,20));d.text((320,230),'GANGGUAN',font=F('o',104),fill=(255,255,255),anchor='mm');d.text((320,390),'HANYA TUNAI',font=F('o',72),fill=(255,190,60),anchor='mm');return im
def bandara(t):
    im=Image.new('RGB',(1200,590),(9,11,16));d=ImageDraw.Draw(im);d.rectangle((0,0,1200,84),fill=(24,46,86));d.text((26,8),'KEBERANGKATAN',font=F('o',56),fill=(255,255,255));a=T('5d')-.2
    for i,(j,k) in enumerate((('14.05','SINGAPURA'),('14.20','DENPASAR'),('14.45','TOKYO'),('15.10','SURABAYA'),('15.25','DUBAI'),('15.40','MEDAN'))):
        y=96+i*82;d.rectangle((0,y,1200,y+78),fill=(16,20,28) if i%2 else (12,15,22));d.text((26,y+10),j,font=F('b',46),fill=(255,206,90));d.text((230,y+10),k,font=F('b',46),fill=(236,238,242));b=a+.5+i*.42;x=t>b;d.text((1174,y+8),'DIBATALKAN' if x else 'TEPAT WAKTU',font=F('o',52),fill=(255,66,52) if x else (90,210,130),anchor='ra')
        if 0<t-b<.12:d.rectangle((760,y+30,1190,y+44),fill=(12,15,22))
    return im
def surel(t):
    im=Image.new('RGB',(960,604),(246,247,250));d=ImageDraw.Draw(im);d.rectangle((0,0,960,72),fill=(36,44,60));d.text((26,14),'Kotak Masuk',font=F('b',36),fill=(255,255,255));a=T('6d')+.5;u=sm((t-a)/.3)
    if u<1:
        for i in range(5):y=96+i*92+int(92*u);d.rectangle((0,y,960,y+86),fill=(255,255,255));d.text((30,y+22),['Rapat mingguan','Laporan produksi','Jadwal lembur','Info koperasi','Notulen'][i],font=F('m',34),fill=(90,96,108))
        if u>0:d.rectangle((0,96,960,96+int(86*u)),fill=(255,232,228));d.text((30,112),'Pemutusan Hubungan Kerja',font=F('b',36),fill=(170,30,28))
    else:
        d.text((40,100),'Pemutusan Hubungan Kerja',font=F('o',62),fill=(170,30,28));d.text((40,190),'Dari: Manajemen',font=F('m',30),fill=(110,116,128));d.line((40,240,920,240),fill=(210,213,220),width=3)
        for i,x in enumerate(('Kepada Saudara,','Dengan berat hati kami sampaikan bahwa','hubungan kerja Saudara berakhir hari ini.','','Terima kasih atas pengabdian Saudara.')):d.text((40,268+i*58),x,font=F('m',36),fill=(40,44,54))
    return im
def kerja(t):
    """pesan dari tempat kerja Genesis"""
    im,d=dasar((11,20,26),'21.46');d.rectangle((0,62,540,158),fill=(24,34,42));d.ellipse((42,76,110,144),fill=(70,90,130));d.text((76,110),'HR',font=F('b',28),fill=(255,255,255),anchor='mm');d.text((126,80),'Info Karyawan',font=F('b',28),fill=(240,240,240));d.text((126,116),'grup kerja',font=F('m',19),fill=(140,170,160));a=T('7p$')+1.2;u=sm((t-a)/.25)
    if u>0:
        L=['Kepada seluruh karyawan,','mohon tunggu pengumuman','manajemen terkait','penyesuaian operasional','perusahaan.'];h=len(L)*46+36;y=230+(1-u)*30;d.rounded_rectangle((30,y,510,y+h),22,fill=(38,56,66))
        for i,x in enumerate(L):d.text((54,y+16+i*46),x,font=F('b' if i==3 else 'm',29),fill=(255,206,104) if i in(3,4) else (238,240,240))
    return im
def obrolan(t,jam='02.14',gelap=False):
    """9b-9e: Raka (kiri) dan Genesis (kanan)"""
    im,d=dasar((9,16,21),jam);f=F('m',31);y=200;S=[('9b',0,'Gen, lu masih bangun?'),('9c',1,'Masih.'),('9d',0,'Gue takut keadaan ini nggak bakal cepat selesai.'),('9e',1,'Gue juga, bro.')]
    def wr(s,w=350):
        o=[];c=''
        for k in s.split():
            q=(c+' '+k).strip()
            if d.textlength(q,font=f)>w and c:o.append(c);c=k
            else:c=q
        return o+[c]
    kt=None
    for i,me,s in S:
        a=T(i)-.12
        if t<a:
            if me and t>a-(1.9 if i=='9e' else .75):kt=s[:max(0,int(len(s)*min(1,(t-(a-(1.7 if i=='9e' else .7)))/(1.5 if i=='9e' else .6))))]
            elif not me and t>a-.9:
                d.rounded_rectangle((30,y,150,y+56),24,fill=(32,46,55))
                for k in range(3):e=.5+.5*math.sin(t*9-k*.9);d.ellipse((58+k*24-6,y+22-4*e,58+k*24+6,y+34-4*e),fill=(150,165,172))
            break
        L=wr(s);h=len(L)*42+32;w=max(d.textlength(x,font=f) for x in L)+48;u=sm((t-a)/.2);x0=(540-30-w) if me else 30;d.rounded_rectangle((x0,y+(1-u)*24,x0+w,y+h+(1-u)*24),22,fill=(20,92,78) if me else (38,56,66))
        for k,x in enumerate(L):d.text((x0+24,y+14+k*42+(1-u)*24),x,font=f,fill=(240,242,242))
        y+=h+22
    d.rectangle((0,62,540,158),fill=(24,34,42));d.ellipse((42,76,110,144),fill=(224,130,70));d.ellipse((55,90,97,132),fill=(8,8,10));[d.polygon([(76+s*4,112),(76+s*15,107),(76+s*13,116)],fill=(245,242,232)) for s in(-1,1)];d.text((126,80),'Raka',font=F('b',30),fill=(240,240,240));d.text((126,118),'online',font=F('m',19),fill=(140,170,160))
    d.rounded_rectangle((26,1064,436,1122),28,fill=(32,46,55));d.text((52,1075),(kt+('|' if int(t*2.5)%2 else '')) if kt else 'Ketik pesan',font=F('m',25),fill=(235,238,238) if kt else (120,135,142));d.ellipse((448,1062,510,1124),fill=(24,150,110));d.polygon([(468,1078),(468,1108),(494,1093)],fill=(255,255,255));return im
# ------------------------------------------------ siaran TV
JD={'1n':('KRISIS KEUANGAN GLOBAL','Pasar dunia di bawah tekanan ekstrem'),'3h':('BANK ARUNIKA HENTIKAN LAYANAN','Sejumlah transaksi dihentikan sementara'),'7m':('BANK ARUNIKA TIDAK BEROPERASI NORMAL','Pemerintah menggelar rapat darurat'),'8k':('PERNYATAAN PEMERINTAH','"Jangan melakukan pembelian berlebihan"'),'9a':('SITUASI GLOBAL MENGKHAWATIRKAN','Pemimpin dunia jadwalkan pertemuan darurat')}
def grafis(im,t,i,W,H,y,k):
    """judul bawah + teks berjalan; y = garis atas"""
    d=ImageDraw.Draw(im,'RGBA');a,b=JD[i];e=sm((t-T(i)+.3)/.4)
    if e<=0:return im
    x=-W*(1-e);d.rectangle((x,y,x+W,y+int(92*k)),fill=(176,22,26,238));d.text((x+26*k,y+12*k),a,font=F('o',max(8,int(52*k*min(1,(W-52*k)/max(1,d.textlength(a,font=F('o',max(8,int(52*k))))))))),fill=(255,255,255));d.rectangle((x,y+92*k,x+W,y+156*k),fill=(244,244,246,240));d.text((x+26*k,y+100*k),b,font=F('b',max(8,int(34*k))),fill=(24,28,40));d.rectangle((0,y+156*k,W,y+206*k),fill=(10,18,36,245));s='BERITA DARURAT   •   Bursa global anjlok   •   Kurs rupiah tembus Rp25.000   •   Layanan perbankan terganggu   •   ';f=F('m',max(8,int(29*k)));w=d.textlength(s,font=f);o=-(t*120*k)%w-w
    while o<W:d.text((o,y+162*k),s,font=f,fill=(255,214,120));o+=w
    return im
def tv(t,i='7m'):
    """siaran di layar TV (16:9) dengan pembawa berita berbicara"""
    import episode as E;W,H=960,540;im=E.studio(t,i,W,H);return grafis(im,t,i,W,H,H-int(206*.80),.80)
