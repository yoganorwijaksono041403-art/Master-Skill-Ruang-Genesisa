"""Tata suara BLACKOUT: dialog + ambience per lokasi + Foley tersinkron + mesin 6 silinder M3. Tanpa musik."""
import os,sys
_h=os.path.dirname(os.path.abspath(__file__));OLD=_h+'/../../film-the-fake-rich/engine';sys.path.insert(0,OLD);sys.path.insert(0,_h)
_s=open(OLD+'/suara_film.py').read();exec(_s[:_s.index('# ------------------------------------------------ dari susunan shot')])
import episode as E
O=W+'/bo/out';os.makedirs(O,exist_ok=True);SH=E.S;kf=mp3(W+'/ref/film-paling-sederhana/sfx/amb_kafe.mp3')
IR.update(kantor=ruang(.45,11,6000,5),gudang=ruang(1.1,5.5,4500,6),luar=ruang(.10,60,5000,7),studio=ruang(.16,34,7000,8))
def rms(x,v):return x/(np.sqrt((x**2).mean())+1e-6)*v
def st2(y,k=900):return np.stack([y,np.roll(y,k)],1)
def gumam(a,d,v,lo=180,hi=2600,s=0):
    n=int(d*SR);x=np.take(kf,np.arange(int((a+s)*SR),int((a+s)*SR)+n)%len(kf),axis=0);x=np.stack([bp(x[:,0],lo,hi),bp(x[:,1],lo,hi)],1);return rms(x,v)
def dengung(d,f,v):t=tt(d);return rms(sum(np.sin(2*np.pi*f*k*t+k)*a for k,a in((1,1),(2,.6),(3,.25),(4,.3))).astype(np.float32)+bp(nz(d),80,900)*.5,v)
def klik(d,rate,v):
    y=np.zeros(int(d*SR)+4000,np.float32)
    for _ in range(int(d*rate)):q=tok(R.uniform(1700,3400),130,.4,.03)*R.uniform(.3,1);j=int(R.random()*d*SR);y[j:j+len(q)]+=q
    return y[:int(d*SR)]*v
def hujan_(d,v):y=bp(nz(d),700,7500)*.8+bp(nz(d),90,500)*.6;tp=(R.random(int(d*SR))<22/SR).astype(np.float32);y+=bp(fftconvolve(tp,env(.02,.0005,260),'same').astype(np.float32),900,6000)*9;return rms(y,v)
LOK={'ny':'kota','jkt_pagi':'kota','b_':'bursa','x_koin':'bursa','x_emas':'brankas','st_':'studio','x_kurs':'toko','pabrik':'pabrik','pbr':'pabrik','rp_':'rapat','bk_':'bank','atm':'bank','p_bank':'bank','p_antre':'bank','server':'server','lg_':'gudang','gudang':'gudang','edc':'toko','spbu_m':'malam','spbu':'jalan','rs':'rs','otomotif':'pabrik','elektronik':'pabrik','bandara':'bandara','apron':'angin','apr':'angin','pelabuhan':'pelabuhan','konstruksi':'angin','tambang':'angin','energi':'listrik','teknologi':'kantor','tek_':'kantor','x_kerja':'kantor','pekerja':'stasiun','x_email':'kantor','gerbang':'angin','phk':'rapat','x_surat':'rapat','koridor':'koridor','bm':'hujan','l_m3':'hujan','k_':'kafe','p_gen':'kafe','jkt_malam':'malamkota','toko_tutup':'malam','toser':'toko','rumah':'rumah','podium':'studio','x_makan':'rumah','x_uang2':'rumah','x_sekolah':'rumah','g_':'kamar','p_g':'kamar','hitam':'diam'}
def lok(v):
    if v.endswith('_x'):return 'gelap'
    return LOK[max((k for k in LOK if v.startswith(k)),key=len)]
blok=[]
for s in SH:
    q=lok(s['view'])
    if blok and blok[-1][0]==q:blok[-1][2]=s['t1']
    else:blok.append([q,s['t0'],s['t1']])
for q,a,b in blok:
    d=b-a+.30;t0=a-.15;x=None
    if q=='kota':y=rms(bp(nz(d),60,700),.012);m=mesin(d,1100,1500,1.);x=st2(y+rms(bp(m,40,500),.006)+rms(bp(nz(d),1500,6000),.0014)*(1+np.sin(tt(d)*.9)).astype(np.float32))
    elif q=='bursa':x=gumam(a,d,.016,200,3000,5)+st2(dengung(d,60,.004)+klik(d,9,.045))
    elif q=='brankas':x=st2(dengung(d,50,.006))
    elif q=='studio':x=st2(rms(bp(nz(d),90,700),.0035))
    elif q=='toko':x=gumam(a,d,.006,200,2200)+st2(dengung(d,100,.0035))
    elif q=='pabrik':y=dengung(d,48,.010);x=st2(y+rms(bp(nz(d),200,1800),.004))
    elif q=='rapat':x=st2(rms(bp(nz(d),70,520),.0055))
    elif q=='kantor':x=st2(rms(bp(nz(d),70,520),.005)+klik(d,5,.03))
    elif q=='bank':ramai=max([len(s['cast'] or []) for s in SH if s['t0']>=a-.01 and s['t1']<=b+.01]+[0]);x=gumam(a,d,.030 if ramai>4 else .010,160,3200,9)+st2(rms(bp(nz(d),60,600),.006))
    elif q=='server':x=st2(dengung(d,118,.012)+rms(bp(nz(d),300,3500),.010))
    elif q=='gudang':x=st2(rms(bp(nz(d),60,600),.006)+dengung(d,50,.004))
    elif q=='jalan':x=st2(rms(bp(nz(d),60,900),.012)+rms(bp(mesin(d,900,950),40,400),.007))
    elif q=='rs':
        x=st2(rms(bp(nz(d),80,500),.004)+dengung(d,100,.002));y=np.zeros((int(d*SR),2),np.float32)
        for k in range(int(d/.95)):t=tt(.10);c=(np.sin(2*np.pi*980*t)*np.minimum(1,np.minimum(t/.008,(.10-t)/.02))*.030).astype(np.float32);j=int(k*.95*SR);y[j:j+len(c)]+=c[:max(0,len(y)-j),None]
        x=x[:len(y)]+y
    elif q=='bandara':x=gumam(a,d,.013,150,2400,14)+st2(rms(bp(nz(d),60,420),.007))
    elif q=='angin':y=rms(bp(nz(d),70,700),.013)*(.6+.6*np.sin(np.linspace(a,a+d,int(d*SR))*.8)**2).astype(np.float32);x=st2(y,1500)
    elif q=='pelabuhan':y=rms(bp(nz(d),60,600),.012);x=st2(y+rms(bp(mesin(d,700,760),30,260),.008),1500)
    elif q=='listrik':x=st2(dengung(d,50,.014))
    elif q=='stasiun':x=gumam(a,d,.012,180,2600,20)+st2(rms(bp(nz(d),60,350),.006))
    elif q=='koridor':x=gumam(a,d,.006,150,1500,25)+st2(rms(bp(nz(d),80,500),.004))
    elif q=='hujan':x=st2(hujan_(d,.020),777)
    elif q=='kafe':x=gumam(a,d,.011,90,6000)+st2(rms(bp(hujan_(d,.01),150,1800),.006),777)
    elif q=='malamkota':x=st2(rms(bp(nz(d),50,420),.012),1700)
    elif q=='malam':x=st2(rms(bp(nz(d),60,600),.010)+rms(bp(np.sin(2*np.pi*4300*tt(d))*(np.sin(2*np.pi*11*tt(d))>.2),3000,6000),.0010),1500)
    elif q=='rumah':x=st2(rms(bp(nz(d),70,420),.004)+dengung(d,50,.0016))
    elif q=='kamar':x=st2(dengung(d,50,.0045)+rms(bp(nz(d),70,380),.004))
    elif q=='gelap':x=st2(rms(bp(nz(d),60,300),.0026)+rms(bp(np.sin(2*np.pi*4300*tt(d))*(np.sin(2*np.pi*11*tt(d))>.2),3000,6000),.0009))
    if x is not None:put(fade(x,.15,.15),t0,1,0,AMB);CUE.append((a,'lokasi: '+q,'AMBIENCE '+q,1))
# ------------------------------------------------ dialog
RU={'rapat':'kantor','kantor':'kantor','gudang':'gudang','pabrik':'gudang','kafe':'kafe','bank':'luar','angin':'luar','pelabuhan':'luar','bursa':'kantor','studio':'studio','koridor':'kantor'}
def olah(x,i,fx,v,who):
    x=x*(.105/np.sqrt((x[np.abs(x)>.02]**2).mean()));q=lok(v)
    if who=='NARATOR':return x
    if fx=='tv' and v[:2] not in('st','po'):y=bp(x,220,5200);ir=IR['kafe' if q=='kafe' else 'kantor'];return (y+fftconvolve(y,ir)[:len(y)]*.35)*.92
    if fx=='pesan':y=bp(x,160,6500);return (y+fftconvolve(y,ruang(.5,9,3500,9))[:len(y)]*.22)*.86
    return x+fftconvolve(x,IR[RU.get(q,'studio')])[:len(x)]*(.16 if q in('gudang','pabrik') else .12)
PAN=dict(GENESIS=-.18,DIMAS=.18,RAKA=-.08,RISKY=.10,DIRKEU=.22,DIROPS=-.22,OPERATOR=-.15,SUPERVISOR=.18,PEKERJA=-.18,MANAJER=.18)
for i,b in B.items():
    x,s=sf.read(f'{W}/bo/voice/{i}.wav');x=resample_poly(x,160,147).astype(np.float32);x=bp(x,70,None);y=olah(x,i,b['fx'],E.cari(b['t']+.3)['view'],b['who'])
    if b['who'] in('NASABAH1','NASABAH2','NASABAH3','TRADER1','TRADER2','KEPALAOPS'):y=y*1.10
    put(y,b['t'],1.0,PAN.get(b['who'],0) if b['fx']!='pesan' else 0,DLG)
# ------------------------------------------------ efek
def m3(d,k):
    """segaris 6: urutan nyala = rpm/60*3; k=[(t,rpm,gas)]"""
    t=tt(d);rpm=np.interp(t,[q[0] for q in k],[q[1] for q in k]);gas=np.interp(t,[q[0] for q in k],[q[2] for q in k]);rpm=rpm*(1+.006*np.sin(2*np.pi*7*t)+.004*R.standard_normal(len(t)).cumsum()/np.sqrt(len(t)));ph=2*np.pi*np.cumsum(rpm/60*3)/SR
    x=np.sin(ph)+.70*np.sin(ph*.5+.4)+.34*np.sin(ph*1.5+1.1)+.55*np.sin(ph*2+.7)+.30*np.sin(ph*3+2)*gas+.22*np.sin(ph*4+.2)*gas+.16*np.sin(ph*6)*gas+.10*np.sin(ph*8+1)*gas;x=np.tanh(x*(.8+1.5*gas))
    n=R.standard_normal(len(t)).astype(np.float32);pul=np.clip(np.sin(ph),0,1)**6;x=x*(.42+.75*gas)+bp(n,120,1600)*pul*(.5+1.2*gas)+bp(n,1800,6000)*.05*gas
    x=x.astype(np.float32);y=bp(x,32,2600)+bp(x,85,170)*.9+bp(x,420,760)*.45;g=np.gradient(gas)
    for q0,q1 in zip(k[:-1],k[1:]):
        if q0[2]-q1[2]>.35:
            for _ in range(9):j=int((q0[0]+.10+R.random()*.75)*SR);c=(bp(nz(.05),160,2600)*env(.05,.001,70)+tok(88,55,.2,.05))*R.uniform(.7,1.7);n_=min(len(c),len(y)-j);y[j:j+n_]+=c[:n_] if n_>0 else 0
    return rms(y,.10)*np.interp(t,[0,.02,d-.05,d],[0,1,1,0]).astype(np.float32)
def pindah(x,vol,pan):
    n=len(x);v=np.interp(np.arange(n)/SR,*zip(*vol));p=np.interp(np.arange(n)/SR,*zip(*pan));return np.stack([x*v*np.cos((p+1)*np.pi/4)*1.2,x*v*np.sin((p+1)*np.pi/4)*1.2],1).astype(np.float32)
t0=T('7a',-8.3);e=m3(5.0,[(0,2500,.75),(.75,2050,.7),(.95,2000,.05),(1.55,3150,.85),(1.85,2900,.10),(2.7,1300,.15),(3.2,830,.06),(4.25,790,.05),(4.42,300,0),(4.5,60,0),(5,60,0)]);e[int(4.5*SR):]=0
put(pindah(e,[(0,.25),(1.2,1.0),(2.4,.95),(3.2,.62),(5,.55)],[(0,.75),(1.4,.2),(3,-.1),(5,-.1)]),t0,1.35,0,ket='BMW M3 datang: raungan 6 silinder, letupan lepas gas, langsam, mati',vis='M3 parkir');put(pindah(fade(ban(3.1),.1,.4)*2.0,[(0,.3),(1.3,1),(3,.1)],[(0,.7),(1.4,.1),(3,-.1)]),t0,1,ket='ban di aspal basah',vis='M3')
put(tok(82,20,1.1,.4),T('7a',-3.55),.75,.2,ket='pintu mobil ditutup',vis='di luar kafe');put(pintu()*.30,T('7a',-3.35),.5,.5,ket='pintu kafe dibuka',vis='pintu');put(bel(),T('7a',-3.30),.13,.5,ket='bel pintu',vis='pintu')
for k in range(4):put(langkah(.95),T('7a',-3.35)+k*.5,.42,.45-.1*k,ket='langkah Genesis' if k==0 else None,vis='Genesis masuk')
def bip(f=880,d=.09,g=.3):t=tt(d);return (np.sin(2*np.pi*f*t)*np.minimum(1,np.minimum(t/.004,(d-t)/.01))*g).astype(np.float32)
def gemuruh(d):return fade(bp(nz(d),32,95),.3,.3)*np.interp(tt(d),[0,d*.8,d],[0,1,0]).astype(np.float32)
def hantam():return tok(46,4.0,.2,1.8)
def mati():t=tt(1.3);return (np.sin(2*np.pi*np.cumsum(120*np.exp(-t*2.2))/SR)*np.exp(-t*2.6)*.8).astype(np.float32)+np.pad(tok(150,60,1.2,.12),(0,int(1.3*SR)-int(.12*SR)))
put(gemuruh(2.4),.2,.5,ket='gemuruh rendah',vis='judul');put(hantam(),.45,.55,ket='hentakan judul',vis='BLACKOUT')
sud=lambda a,o=0:T(*a) if isinstance(a,tuple) else T(a,o)
for a in('1d:amerika','1d:asia','1d:eropa','1e:triliunan','1f','1l:dihentikan'):put(bip(420,.14,.25)+0,sud(a)-.05,.5,ket='nada layar turun',vis='grafik')
for k in range(7):put(tok(2600,90,.2,.06),T('1f')+.3+k*.19,.13,R.uniform(-.3,.3),ket='koin beradu' if k==0 else None,vis='koin')
put(tok(320,18,.5,.35),T('1g')+.1,.35,ket='batang emas',vis='emas')
for k in range(4):put(dering()*.8,T('1h')+.3+k*1.5,.10,(-1)**k*.6,ket='telepon meja berdering' if k==0 else None,vis='lantai bursa')
for k in range(4):put(alarm()[:int(.5*SR)],T('1l:dihentikan')-.1+k*.55,.10,ket='alarm penghentian' if k==0 else None,vis='layar')
def jingle():
    x=np.zeros(int(1.5*SR),np.float32)
    for i,f in enumerate((392,523,659)):t=tt(.9);y=(np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*4)*.28;j=int(i*.16*SR);x[j:j+len(y)]+=y.astype(np.float32)
    return x
for i in('1n','3h','7m','8k','9a'):put(jingle(),T(i)-(.55 if i!='7m' else .75),.34 if i in('1n','3h','8k') else .20,ket='tanda berita darurat',vis='siaran')
for k in range(12):a=T('2b')+k*(T('2d:dua')+1.2-T('2b'))/12;put(tok(1500+60*k,120,.2,.04),a,.16,ket='angka kurs berganti' if k==0 else None,vis='papan kurs')
put(hantam(),T('2d:dua')+1.1,.45,ket='hentakan',vis='Rp25.000');put(kain(),T('2f')+.5,.5,ket='gerak kertas',vis='rapat');put(tok(900,60,.3,.1),T('2k$')+.5,.10,ket='cangkir',vis='rapat')
put(denting((660,440),8),T('3e:bisa')+.1,.25,ket='galat aplikasi',vis='ponsel');put(denting((520,390),8),T('3e:transfer')+.05,.25,ket='transfer gagal',vis='ponsel')
for k in range(3):put(bip(980,.10,.3),T('3e:mesin')+.4+k*.28,.5,ket='bunyi galat ATM' if k==0 else None,vis='ATM')
for a in(('3j',-.3),('3m',-.25),('3n',.1)):put(fade(rms(bp(nz(.9),260,2600),.08)*np.sin(np.pi*tt(.9)/.9).astype(np.float32),.1,.2),T(*a),.55,R.uniform(-.4,.4),ket='seruan kerumunan',vis='nasabah')
for k in range(2):put(jepret(),T('3o')+.4+k*.8,.22,(-1)**k*.4,ket='kamera ponsel' if k==0 else None,vis='warga merekam')
for k in range(8):put(denting((1046,1318),14),T('3p')+.2+k*.30*(1-.05*k),.07+.008*k,R.uniform(-.5,.5),ket='notifikasi beruntun' if k==0 else None,vis='video viral')
for k in range(5):put(tok(2200,140,.1,.05),T('3r')+.5+k*.33,.16,ket='saldo berkurang' if k==0 else None,vis='ponsel')
put(mati(),T('4p:mulai')+.4,.8,ket='server mati bertahap',vis='pusat data')
put(bip(1250,.09,.3),T('4b')+.4,.45,ket='mesin kartu',vis='EDC')
for k in range(3):put(bip(520,.12,.3),T('4l:gagal')-.2+k*.18,.5,ket='transaksi gagal' if k==0 else None,vis='EDC')
for k in range(5):put(tok(1900,100,.5,.04),T('4h$')-.1+k*.12,.22,-.2,ket='ketikan' if k==0 else None,vis='operator')
for k in range(2):put(bip(420,.20,.3),T('4i')-.25+k*.24,.35,-.2,ket='galat sistem' if k==0 else None,vis='layar')
for k in range(6):put(tok(700,70,.8,.06),T('5d')+.3+k*.42,.20,ket='papan jadwal berganti' if k==0 else None,vis='bandara')
put(tok(70,9,.7,.8),T('5e')+.2,.6,.2,ket='peti kemas diturunkan',vis='pelabuhan');put(tok(64,9,.7,.8),T('5m')-.3,.45,-.2,ket='peti kemas',vis='pelabuhan');put(mati()*.8,T('5b')+.5,.45,ket='mesin lini berhenti',vis='pabrik')
put(denting((880,660),9),T('6d')+.55,.35,ket='surel masuk',vis='laptop')
for k in range(3):put(tok(1300+200*k,26,.7,.25),T('6f:gerbang')-.1+k*.16,.22,.1,ket='rantai gerbang' if k==0 else None,vis='gerbang')
put(kain(),T('6g')+.4,.9,ket='kertas surat',vis='surat');put(napas(1.1),T('6j$')+1.0,.9,.2,ket='manajer menghela napas',vis='manajer')
put(tok(520,40,.4,.2),T('7b$')+.95,.35,-.2,ket='ponsel diletakkan di meja',vis='Genesis');put(napas(1.0),T('7h$')+.45,1.1,.1,ket='Risky menghela napas',vis='Risky')
for k in range(4):put(langkah(1.05),T('7l$')+.15+k*.42,.30,-.6+.12*k,ket='langkah pelayan' if k==0 else None,vis='pelayan')
for k in range(3):put(tok(1700-250*k,45,.3,.18),T('7l$')+1.95+k*.2,.20,-.2+.2*k,ket='pesanan diletakkan' if k==0 else None,vis='meja')
put(getar(),T('7p$')+1.2,.40,ket='getar ponsel',vis='pesan kerja');put(denting(),T('7p$')+1.2,.20,ket='notifikasi',vis='pesan kerja')
put(tok(520,40,.4,.2),T('7r$')+.1,.30,-.2,ket='ponsel diletakkan',vis='Genesis');put(mati(),T('8b')+.7,.7,ket='listrik padam per wilayah',vis='kota');put(mati(),T('8f')+.9,.55,ket='listrik padam',vis='kota')
for k in range(3):put(langkah(),T('8c')+k*.55,.25,-.2+.2*k,ket='langkah' if k==0 else None,vis='pejalan')
for a in(('9a',-2.0),('9a',-1.2)):put(getar(.35),T(*a),.30,ket='ponsel terus bergetar',vis='kamar')
pd=T('9a$',.30+1.15-.42)
for k in range(5):put(tok(3200,160,1.0,.03),pd+k*.07,.30,ket='lampu berkedip' if k==0 else None,vis='kamar')
put(mati(),pd+.36,1.0,ket='LISTRIK PADAM',vis='kamar gelap')
for a in(('9b',-.12),('9d',-.12)):put(getar(),T(*a),.42,ket='getar ponsel',vis='pesan Raka')
for i,n in(('9c',5),('9e',9)):
    for k in range(n):put(tok(1500+R.integers(0,300),170,.2,.03),T(i)-(.72 if i=='9c' else 1.7)+k*.13,.17,ket='mengetik' if k==0 else None,vis='obrolan')
put(napas(1.3),T('9e$')+.9,.8,ket='hela napas Genesis',vis='kamar');put(mati(),T('9h:runtuh')+.3,.9,ket='semua sistem padam',vis='server')
put(gemuruh(3.4),T('9i'),.55,ket='gemuruh naik',vis='kota padam');put(hantam(),T('9k$')+1.35,1.2,ket='hentakan akhir',vis='BLACKOUT');put(mati(),T('9k$')+1.35,.6)
# ------------------------------------------------ campuran akhir
i0=_s.index("e=np.abs(DLG).max(1)");i1=_s.index("with open(W+'/out/cue_sheet.md'");exec(_s[i0:i1].replace("W+'/out/","O+'/").replace("AMB*1.55*duck","AMB*1.35*duck"))
with open(O+'/cue_sheet.md','w') as f_:
    f_.write('# AUDIO CUE SHEET - BLACKOUT PART 1\n\n| TIMESTAMP | VISUAL ACTION | SOUND EFFECT / AMBIENCE | MUSIC | MIXING NOTES |\n|---|---|---|---|---|\n')
    for t,v,k,g in sorted(CUE):f_.write(f'| {int(t//60):02d}:{t%60:05.2f} | {v} | {k} | tidak ada | {"dasar, menunduk saat dialog" if k.startswith("AMB") else f"gain {g:.2f}"} |\n')
