"""Tata suara: dialog + ambience per lokasi + Foley/efek sinkron. Tanpa musik (aturan pengguna). Semua efek disintesis / dari SFX proyek pengguna."""
import json,os,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from waktu import B,T,TOTAL
W='/home/user/w';SR=48000;N=int((TOTAL+.3)*SR);MIX=np.zeros((N,2),np.float32);DLG=np.zeros((N,2),np.float32);AMB=np.zeros((N,2),np.float32);CUE=[]
R=np.random.default_rng(7)
def bp(x,lo,hi,o=2):
    if lo and hi:s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'high',fs=SR,output='sos')
    else:s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x).astype(np.float32)
nz=lambda d:R.standard_normal(int(d*SR)).astype(np.float32)
tt=lambda d:np.arange(int(d*SR))/SR
def env(d,a,k):t=tt(d);return (np.minimum(t/max(a,1e-4),1)*np.exp(-np.maximum(t-a,0)*k)).astype(np.float32)
def put(x,t,g=1.,pan=0.,buf=None,ket=None,vis=''):
    b=MIX if buf is None else buf;i=int(t*SR)
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i)
    if n<=0:return
    if x.ndim==1:l,r=np.cos((pan+1)*np.pi/4)*1.2,np.sin((pan+1)*np.pi/4)*1.2;b[i:i+n,0]+=x[:n]*g*l;b[i:i+n,1]+=x[:n]*g*r
    else:b[i:i+n]+=x[:n]*g
    if ket:CUE.append((t,vis,ket,g))
def ruang(d,k,lp=5000,seed=1):r=np.random.default_rng(seed).standard_normal(int(d*SR))*np.exp(-tt(d)*k);r=bp(r,120,lp);return (r/np.sqrt((r**2).sum())).astype(np.float32)
IR={'kafe':ruang(.55,9),'mobil':ruang(.12,45,3500,2),'kamar':ruang(.35,14,6000,3),'resto':ruang(.9,6,5000,4)}
def load(p,sr=SR):
    x,s=sf.read(p,always_2d=True);x=x.astype(np.float32);from math import gcd;g=gcd(s,sr);return resample_poly(x,sr//g,s//g,axis=0).astype(np.float32) if s!=sr else x
def mp3(p):q=f'{W}/out/_{os.path.basename(p)}.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ar',str(SR),q]);return load(q)
# ------------------------------------------------ sumber efek
def tok(f=180,k=38,n=.35,d=.25):t=tt(d);return (np.sin(2*np.pi*f*t*(1-.2*t))*np.exp(-t*k)+bp(nz(d),400,5000)*np.exp(-t*110)*n).astype(np.float32)
def pintu():
    x=np.zeros(int(1.5*SR),np.float32);h=tok(72,14,1.4,.6)*1.0;x[:len(h)]+=h;g=bp(nz(.35),900,6000)*env(.35,.002,16)*.5;x[:len(g)]+=g
    for i,dl in enumerate((.09,.17,.24)):q=tok(140+30*i,30,.5,.2)*(.5-.12*i);j=int(dl*SR);x[j:j+len(q)]+=q
    k=np.sin(2*np.pi*(410+90*np.sin(tt(.5)*9))*tt(.5))*env(.5,.12,7)*.05;j=int(.5*SR);x[j:j+len(k)]+=k.astype(np.float32);return x
def bel():t=tt(1.4);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*k)*a for f,k,a in((2093,4,.5),(2637,5,.4),(3951,7,.25))).astype(np.float32)*.5
def getar(d=.42):t=tt(d);return (np.sign(np.sin(2*np.pi*158*t))*.35+np.sin(2*np.pi*79*t)*.5).astype(np.float32)*np.minimum(1,np.minimum(t/.015,(d-t)/.03)).astype(np.float32)*.6
def denting(f=(1046,1568),k=9):
    x=np.zeros(int(.7*SR),np.float32)
    for i,q in enumerate(f):t=tt(.5);y=(np.sin(2*np.pi*q*t)+.3*np.sin(4*np.pi*q*t))*np.exp(-t*k)*.4;j=int(i*.09*SR);x[j:j+len(y)]+=y.astype(np.float32)
    return x
def dering():
    x=np.zeros(int(1.0*SR),np.float32)
    for i,f in enumerate((784,988,1175,988,784,988)):t=tt(.16);y=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2*t))*np.minimum(1,t/.006)*np.exp(-t*9)*.4;j=int(i*.13*SR);x[j:j+len(y)]+=y.astype(np.float32)
    return x
def alarm():
    x=np.zeros(int(1.2*SR),np.float32)
    for i in range(8):t=tt(.07);y=np.sign(np.sin(2*np.pi*(1960 if i%2 else 1568)*t))*.22;j=int(i*.14*SR);x[j:j+len(y)]+=bp(y.astype(np.float32),500,6000)
    return x
def jepret():x=np.zeros(int(.3*SR),np.float32);a=bp(nz(.03),1500,9000)*env(.03,.001,120);b=bp(nz(.05),900,7000)*env(.05,.001,80);x[:len(a)]+=a*.9;j=int(.085*SR);x[j:j+len(b)]+=b*.7;return x
def napas(d=.9,masuk=False):t=tt(d);e=np.sin(np.pi*np.clip(t/d,0,1))**(1.2);return bp(nz(d),500 if masuk else 350,3200 if masuk else 2200)*e.astype(np.float32)*.16
def teguk():
    x=np.zeros(int(1.5*SR),np.float32)
    for i in range(3):t=tt(.13);y=np.sin(2*np.pi*(260-900*t)*t)*np.sin(np.pi*t/.13)*.5;j=int((i*.42+.1)*SR);x[j:j+len(y)]+=y.astype(np.float32)
    return bp(x,90,1200)
def langkah(f=1.0):return (tok(95*f,42,.25,.16)*.6+np.pad(bp(nz(.05),700,3500)*env(.05,.002,70)*.35,(0,int(.16*SR)-int(.05*SR))))
def gesek():return bp(nz(.28),1200,7000)*np.sin(np.pi*tt(.28)/.28).astype(np.float32)*.10
def kain():return bp(nz(.45),500,4200)*np.sin(np.pi*tt(.45)/.45).astype(np.float32)**2*.12
def kursi():t=tt(.55);return bp((np.sign(np.sin(2*np.pi*(150+22*np.sin(t*31))*t))*.3+nz(.55)*.4).astype(np.float32),180,2400)*np.sin(np.pi*t/.55).astype(np.float32)*.30
def batuk():
    x=np.zeros(int(1.0*SR),np.float32)
    for i,(a,g) in enumerate(((0,1),(.30,.8),(.52,.55))):t=tt(.18);y=(bp(nz(.18),450,2600)*1.0+np.sign(np.sin(2*np.pi*165*t)).astype(np.float32)*.22)*env(.18,.008,20)*g;j=int(a*SR);x[j:j+len(y)]+=y
    return bp(x,250,3800)*.6
def tawa(f=150,n=4):
    x=np.zeros(int(1.3*SR),np.float32)
    for i in range(n):t=tt(.13);y=bp((np.sign(np.sin(2*np.pi*(f*(1.1-.05*i))*t))*.3+nz(.13)*.25).astype(np.float32),380,1700)*np.sin(np.pi*t/.13).astype(np.float32)*(.8-.13*i);j=int(i*.185*SR);x[j:j+len(y)]+=y
    return x*.55
def wus(d=.55):t=tt(d);return bp(nz(d),200,1800)*(np.sin(np.pi*t/d)**2).astype(np.float32)*.30
def mesin(d,r0=1700,r1=2300,g=1.):
    t=tt(d);rpm=np.interp(t,[0,d*.4,d*.45,d],[r0,r1,r0*1.05,r1*1.02]);ph=np.cumsum(rpm/60*2/SR)*2*np.pi;x=sum(a*np.sin(ph*k+p) for k,a,p in((1,1,0),(2,.55,.7),(3,.35,1.9),(.5,.45,.3),(4,.2,.5),(6,.10,.9)));x*=1+.12*np.sin(ph*.5);x=x.astype(np.float32)*.16+bp(nz(d),60,420)*.10;return bp(x,38,1500)*g
def ban(d,basah=1):x=bp(nz(d),300,2600)*.10;return x+bp(nz(d),2500,9000)*.055*basah
def fade(x,a=.05,b=.12):i,j=int(a*SR),int(b*SR);x=x.copy();e=np.ones(len(x),np.float32);e[:i]=np.linspace(0,1,i);e[-j:]*=np.linspace(1,0,j);return x*(e[:,None] if x.ndim==2 else e)
# ------------------------------------------------ dari susunan shot
import episode as E
SH=E.S;PJ=W+'/ref/film-paling-sederhana/sfx/';kf=mp3(PJ+'amb_kafe.mp3')
def lok(v):
    return 'jalan' if v in('j1','j2','j3') else 'mobil' if v[0]=='m' else 'hujan' if v[0]=='s' or v=='p_mobil' else 'kamar' if v[0]=='c' and v!='catur' or v=='p_kamar' else 'malam' if v=='n_cu' else 'resto' if v[0]=='r' or v=='p_resto' else 'luar' if v[0]=='l' else 'diam' if v=='hitam' else 'jalan2' if v=='j_mewah' else 'kafe'
blok=[]
for s in SH:
    q=lok(s['view'])
    if blok and blok[-1][0]==q:blok[-1][2]=s['t1']
    else:blok.append([q,s['t0'],s['t1']])
for q,a,b in blok:
    d=b-a+.24;x=None;t0=a-.12
    if q=='kafe':n=int(d*SR);x=np.take(kf,np.arange(int(a*SR),int(a*SR)+n)%len(kf),axis=0)*1.0;x=x/ (np.sqrt((x**2).mean())+1e-5)*.017;h=bp(nz(d),60,240)*.012;x=x+h[:n,None]
    elif q=='jalan':m=mesin(d,1900,2700,1.25);r=ban(d)*1.5;y=(m+r)*.9;x=np.stack([y,np.roll(y,int(.0006*SR))],1)
    elif q=='mobil':y=bp(mesin(d,1700,2300),30,420)*.75+bp(ban(d,.3),100,900)*.55;x=np.stack([y,np.roll(y,300)],1)
    elif q=='hujan':y=bp(nz(d),700,7500)*.012+bp(nz(d),90,500)*.010;tp=(R.random(int(d*SR))<14/SR).astype(np.float32);y+=bp(fftconvolve(tp,env(.02,.0005,260),'same').astype(np.float32),900,6000)*.22;x=np.stack([y,np.roll(y,777)],1)
    elif q=='kamar':
        y=bp(nz(d),80,500)*.007+bp(nz(d),1500,4000)*.0012
        for k in range(int(d/2.3)):t=tt(.18);c=np.sin(2*np.pi*(3400+900*np.sin(t*70))*t)*np.sin(np.pi*t/.18)*.008;j=int((k*2.3+R.random()*1.2)*SR);y[j:j+len(c)]+=c[:max(0,len(y)-j)].astype(np.float32)
        x=np.stack([y,np.roll(y,911)],1)
    elif q=='malam':y=bp(nz(d),70,320)*.009+bp(np.sin(2*np.pi*4300*tt(d))*(np.sin(2*np.pi*11*tt(d))>.2),3000,6000)*.0016;x=np.stack([y,np.roll(y,500)],1)
    elif q=='resto':n=int(d*SR);x=np.take(kf,np.arange(int(a*SR)+SR*3,int(a*SR)+SR*3+n)%len(kf),axis=0);x=x/(np.sqrt((x**2).mean())+1e-5)*.011
    elif q in('luar','jalan2'):y=bp(nz(d),60,600)*.020+bp(nz(d),2000,6000)*.0016;w_=np.sin(2*np.pi*.13*(tt(d)+a))**2;y=y*(.6+.7*w_).astype(np.float32);x=np.stack([y,np.roll(y,1500)],1)
    if x is not None:put(fade(x,.12,.12),t0,1,0,AMB);CUE.append((a,'lokasi: '+q,'AMBIENCE '+q,1))
# ------------------------------------------------ dialog
KAFE=IR['kafe']
def olah(x,i,fx,v):
    rm=np.sqrt((x[np.abs(x)>.02]**2).mean());x=x*(.105/rm);q=lok(v)
    if fx=='phone':y=bp(x,330,3300,3);y=np.tanh(y*3.2)/3.2*1.35;return y*(.82 if B[i]['who']!='CLARA' or i<'2' else .95)
    if fx=='anon':
        n=len(x);idx=np.arange(0,n,.90);lo=np.interp(idx,np.arange(n),x).astype(np.float32);lo=lo[:n] if len(lo)>=n else np.pad(lo,(0,n-len(lo)));y=bp(x,180,4200)*.9+0*lo;y=y+fftconvolve(y,ruang(1.1,5,2600,9))[:n]*.55;return y*1.0
    ir=IR.get({'mobil':'mobil','hujan':'mobil','kamar':'kamar','malam':'kamar','resto':'resto'}.get(q,'kafe'));w=.10 if q!='kafe' else .13;return x+fftconvolve(x,ir)[:len(x)]*w
PAN={'GENESIS':-.18,'DIMAS':.18,'RAKA':-.08,'ANDRE':.10,'CLARA':0,'TEMAN':0,'ANON':0,'NARATOR':0}
for i,b in B.items():
    x,s=sf.read(f'{W}/voice/{i}.wav');x=resample_poly(x,160,147).astype(np.float32);x=bp(x,75,None);v=E.cari(b['t']+.3)['view'];y=olah(x,i,b['fx'],v)
    if i=='2a':y=y*1.18
    put(y,b['t'],1.0,PAN[b['who']] if not b['fx'] else 0,DLG)
# bisikan jumlah (tidak terbaca, disengaja naskah: 'menyebutkan jumlahnya dengan suara pelan')
if os.path.exists(W+'/voice/bisik.wav'):x,s=sf.read(W+'/voice/bisik.wav');x=resample_poly(x,160,147).astype(np.float32);put(bp(x,150,620)*.5,T('7f$')+.75,1,.15,DLG)
# ------------------------------------------------ efek tersinkron
for s in SH:
    for g in s['o'].get('getar',[]):put(getar(),T(*g),.34,0,ket='getar ponsel',vis=s['view'])
    if s['o'].get('kilat'):put(jepret(),T(*s['o']['kilat'])-.04,.55,ket='jepret kamera',vis=s['view'])
    p=SH[s['i']-1] if s['i'] else None
    if p and bool(p['o'].get('kilas'))!=bool(s['o'].get('kilas')):put(wus(.9),s['t0']-.45,.42,ket='desir peralihan kilas balik',vis=s['view'])
for i in('1a','1b','1c'):put(denting(),B[i]['t']-.20,.20,ket='notifikasi pesan',vis='gelembung obrolan')
def suaraponsel(x,t,g,k,v):put(bp(x,400,6000),t,g,0,ket=k,vis=v)
j=SH[0];lew=mp3(PJ+'mobil_menjauh.mp3')
put(fade(ban(2.4)*np.interp(tt(2.4),[0,1.1,2.4],[.2,1.6,.3]).astype(np.float32),.2,.4),.1,1.3,ket='MPV melintas di aspal basah',vis='Innova lewat')
put(napas(.55,True),T('1d')-1.35,.9,ket='tarik napas',vis='Dimas');put(napas(.95),T('1d')-.85,1.2,ket='hela napas panjang',vis='Dimas')
for k in range(3):put(bp(np.sin(2*np.pi*425*tt(.55)).astype(np.float32),300,1200)*.10*np.minimum(1,np.minimum(tt(.55)/.02,(.55-tt(.55))/.02)).astype(np.float32),T('1f')-1.05+k*.62*1.0 if k<1 else 0-9,.8) if k<1 else None
put(tok(900,90,.3,.08),T('1j$')+.55,.12,ket='telepon ditutup',vis='ponsel Genesis')
sj=[s for s in SH if s['view']=='j3'][0];put(lew*1.0,sj['t0'],.55,ket='mobil menjauh',vis='Innova menjauh')
c=[s for s in SH if s['view']=='catur'][0]['t0'];put(gesek(),c+.62,.7,-.1,ket='bidak diangkat',vis='papan catur');put(tok(620,60,.5,.15),c+1.62,.42,-.1,ket='bidak kuda diletakkan',vis='papan catur')
put(tok(1900,60,.2,.2),T('2a')-1.0,.05,.2)
put(pintu(),T('2a')-.36,1.35,.55,ket='BRAKK! pintu kafe',vis='pintu terbuka');put(bel(),T('2a')-.30,.16,.55,ket='bel pintu',vis='pintu')
for k in range(5):put(langkah(1.1),T('2a')-.28+k*.27,.55,.5-.08*k,ket='langkah lari' if k==0 else None,vis='Dimas masuk')
for k in range(3):put(napas(.42,k%2==0),T('2a$')+.15+k*.55,1.0,.2,ket='terengah' if k==0 else None,vis='Dimas')
put(kursi(),T('2d$')+.05,.55,.3,ket='kursi ditarik',vis='Dimas duduk');put(tok(1500,45,.3,.2),T('2d$')+.62,.12,.25,ket='gelas diangkat',vis='gelas');put(teguk(),T('2d$')+1.15,.65,.25,ket='meneguk air',vis='Dimas minum');put(tok(520,40,.5,.2),T('2d$')+3.05,.40,.25,ket='gelas diletakkan',vis='gelas')
for a in(('2g:pei',-.05),('2g:kartu',-.05),('2g:pinjaman',-.05),('2g:tagihan',-.05)):suaraponsel(denting((880,660),14),T(*a),.17,'kartu tagihan masuk','layar ponsel')
put(tok(620,60,.5,.15),T('2h')-.42,.36,-.2,ket='bidak diletakkan',vis='Genesis')
for k in range(7):put(langkah(),T('3a')-2.9+k*.36,.28,-.4+.09*k,ket='langkah Raka & Andre' if k==0 else None,vis='parkiran')
put(pintu()*.35,T('3a')-.72,.6,.5,ket='pintu dibuka',vis='pintu');put(bel(),T('3a')-.68,.14,.5,ket='bel pintu',vis='pintu')
for k in range(5):put(langkah(),T('3a')-.55+k*.40,.38,.45-.07*k)
for k in range(2):put(kursi(),T('3c$')+.05+k*.28,.42,-.1+.25*k,ket='kursi ditarik' if k==0 else None,vis='mereka duduk')
for a in(T('3d$')+2.35,T('3e')+.15):put(gesek(),a,.6,0,ket='usap layar',vis='feed')
put(batuk(),T('3h$')+.30,1.0,.1,ket='Andre tersedak',vis='semburan kopi')
for d_ in(-.3,.35,1.2):suaraponsel(denting(),T('3j:setelah')+d_-.05,.13,'pesan masuk','obrolan')
for k in range(2):put(alarm(),T('4a')-7.6+k*1.3,.10 if k==0 else .10,ket='alarm ponsel' if k==0 else None,vis='kamar Clara')
put(alarm(),T('4a')-5.55,.30,ket='alarm ponsel dekat',vis='layar alarm');put(kain(),T('4a')-7.4,1.0,ket='gemerisik selimut',vis='Clara menggeliat');put(napas(.9),T('4a')-7.3,.9,ket='menguap',vis='Clara')
put(kain(),T('4a')-.35,.8,ket='tas diambil',vis='Clara di cermin');put(kain(),T('4a$')+.5,.6)
suaraponsel(denting((1318,1760),10),T('4a$')+2.1,.15,'story terunggah','layar story')
for k in range(9):suaraponsel(tok(2200,140,.1,.05),T('4a$')+4.2+k*.095,.10,'saldo turun' if k==0 else None,'layar bank')
suaraponsel(denting((740,554),7),T('4a$')+5.1,.16,'saldo Rp47.000','layar bank');suaraponsel(denting((988,740),8),T('4a$')+6.72,.22,'notifikasi PayLater','layar');put(gesek(),T('4b')-.25,.8,ket='notifikasi digeser',vis='layar')
suaraponsel(dering(),T('4c')-.72,.22,'telepon masuk','layar');put(tok(900,90,.3,.08),T('4d$')+.12,.14,ket='telepon dimatikan',vis='Clara')
for k in range(5):put(tok(2300+R.integers(0,700),40,.25,.2),T('5a')-2.5+k*7.1+R.random()*2,.045,R.uniform(-.6,.6),ket='denting alat makan' if k==0 else None,vis='restoran')
for w_ in('mobil','rumah','sering'):put(gesek(),T('5c:'+w_)-.12,.6,ket='usap foto',vis='wishlist')
put(kain(),T('5d$')+.15,.6,ket='ponsel diambil',vis='Clara')
for a in E.WN:suaraponsel(denting((880,660),14),a,.20,'notifikasi tagihan','layar');put(getar(.3),a,.22)
for k in range(5):suaraponsel(denting((880-40*k,660-30*k),14),T('6d$')+.2+k*.42,.17,'kartu tagihan' if k==0 else None,'layar')
put(napas(.6,True),T('7a')-1.15,.9,.15,ket='tarik napas panjang',vis='Dimas');put(napas(1.0),T('7a')-.6,1.1,.15)
suaraponsel(denting(),T('7j:katanya')-.15,.13,'pesan masuk','obrolan');suaraponsel(denting(),T('7j:harus')-.3,.13,'pesan masuk','obrolan')
put(tawa(140,4),T('7m$')+.25,.75,-.1,ket='Raka tertawa kecil',vis='Raka');put(kain(),T('7m$')+.35,.5,.2,ket='mengusap wajah',vis='Dimas')
for k in range(3):suaraponsel(dering(),T('8a')-2.25+k*1.15 if k<2 else T('8a$')+.05,.30,'dering telepon Clara' if k==0 else None,'ponsel di meja')
put(tok(1300,90,.4,.08),T('8b')-.42,.22,ket='ketuk angkat',vis='layar');put(tok(1300,90,.4,.08),T('8j$')+.5,.22,ket='ketuk tutup',vis='layar')
for k in range(3):put(np.sin(2*np.pi*480*tt(.18)).astype(np.float32)*.12*np.minimum(1,np.minimum(tt(.18)/.01,(.18-tt(.18))/.01)).astype(np.float32),T('8j$')+.62+k*.30 if k<1 else T('8j$')+.62+k*.30,.5,ket='nada putus' if k==0 else None,vis='telepon terputus')
put(napas(1.1),T('8k')-.95,1.0,.1,ket='hela napas lega',vis='Dimas');put(tok(420,45,.5,.18),T('8k')-.15,.30,.15,ket='ponsel diletakkan',vis='meja')
for i in('9a','9c','9e','9m'):suaraponsel(denting((523,392),6),B[i]['t']-.42,.20,'pesan misterius','ponsel Genesis')
put(kain(),T('9c:tas')-.05,.8,ket='tas berpindah tangan',vis='cermin');put(bp(nz(.25),1500,8000)*env(.25,.03,14)*.3,T('9c:uang')+.05,.7,ket='lembar uang',vis='uang')
put(kursi(),T('9g$')+.62,.60,-.25,ket='kursi bergeser',vis='Genesis berdiri');put(kain(),T('9g$')+1.2,.9,-.2,ket='jas diambil',vis='Genesis')
for k in range(3):put(langkah(.9),T('9g$')+1.35+k*.48,.42,-.3)
put(fade(bp(nz(2.4),35,110)*.8*np.interp(tt(2.4),[0,2.0,2.4],[0,1,0]).astype(np.float32),.3,.2),T('9m$')-1.75,.5,ket='gemuruh rendah',vis='pesan terakhir')
put(tok(48,4.5,.15,1.6),T('9m$')+.55,1.1,ket='hentakan CUT TO BLACK',vis='layar hitam')
# ------------------------------------------------ campur: ambience & efek menunduk saat dialog
e=np.abs(DLG).max(1);k=int(.05*SR);e=np.convolve(e[::48],np.ones(120)/120,'same');duck=1-.45*np.clip(e/.03,0,1);duck=np.interp(np.arange(N),np.arange(len(duck))*48,duck).astype(np.float32)[:,None]
x=DLG*1.0+AMB*1.55*duck+MIX*(.72+.28*duck);f=int(.6*SR);x[-f:]*=np.linspace(1,0,f)[:,None]
sf.write(W+'/out/pra.wav',x/ max(1,np.abs(x).max()/.98),SR,subtype='PCM_24')
def ukur(p):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;return json.loads(r[r.rindex('{'):r.rindex('}')+1])
m=ukur(W+'/out/pra.wav');g=-14-float(m['input_i']);y,_=sf.read(W+'/out/pra.wav');y=y*10**(g/20)
def batas(y,c=10**(-1.8/20)):   # limiter lookahead 4x oversampling
    up=np.abs(resample_poly(y,4,1,axis=0)).max(1);up=up[:len(y)*4].reshape(-1,4).max(1);from scipy.ndimage import minimum_filter1d,uniform_filter1d;gr=np.minimum(1,c/np.maximum(up,1e-6));gr=uniform_filter1d(minimum_filter1d(gr,int(.006*SR)),int(.005*SR));return y*gr[:,None]
y=batas(y);sf.write(W+'/out/film.wav',y,SR,subtype='PCM_24');m2=ukur(W+'/out/film.wav');d_=-14-float(m2['input_i'])
if abs(d_)>.15:y=batas(y*10**(d_/20));sf.write(W+'/out/film.wav',y,SR,subtype='PCM_24');m2=ukur(W+'/out/film.wav')
print('LUFS',m2['input_i'],'TP',m2['input_tp'],'LRA',m2['input_lra'],'durasi',len(y)/SR)
with open(W+'/out/cue_sheet.md','w') as f_:
    f_.write('# AUDIO CUE SHEET — THE FAKE RICH EP.1\n\n| TIMESTAMP | VISUAL ACTION | SOUND EFFECT / AMBIENCE | MUSIC | MIXING NOTES |\n|---|---|---|---|---|\n')
    for t,v,k,g in sorted(CUE):f_.write(f'| {int(t//60):02d}:{t%60:05.2f} | {v} | {k} | tidak ada | {"dasar, menunduk 45% saat dialog" if k.startswith("AMB") else f"gain {g:.2f}"} |\n')
