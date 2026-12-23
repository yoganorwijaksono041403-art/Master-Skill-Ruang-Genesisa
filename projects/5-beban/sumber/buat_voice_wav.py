"""Rakit voice.wav (jeda antarsegmen dipastikan >= 0,72 dtk) dan project.yaml untuk '5 Beban'."""
import re,subprocess,sys,yaml,numpy as np
from pathlib import Path
P=Path(__file__).parent; SR=48000
src=sys.argv[1]
af="highpass=f=65,bass=g=2.5:f=120,equalizer=f=3400:t=q:w=1.1:g=2.5,acompressor=threshold=-24dB:ratio=2.2:attack=12:release=160:makeup=2"
raw=subprocess.run(["ffmpeg","-v","error","-i",src,"-af",af,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
x=np.frombuffer(raw,np.float32).copy()
log=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",src,"-af","silencedetect=noise=-38dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
sil=[(float(e)-float(d),float(e)) for e,d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)",log)]
ch=[];s=0.
for a,b in sil: ch.append((s,a)); s=b
V="malam"
def c(char,action,expr,**k): return dict(char=char,action=action,expression=expr,**{"stage":"center",**k})
def don(action,expr,**k): return c("rg-main",action,expr,speaking=True,**k)
def cap(t,w=None): 
    d=dict(type="caption",text=t); 
    if w:d["at_word"]=w
    return d
def kin(t,em,w,**k): return dict(type="kinetic",text=t,emphasis=em,at_word=w,**k)
def chap(n,t,w): return dict(type="chapter",number=n,text=t,at_word=w)
def cam(m,a): return dict(move=m,amount=a)
pm,wm="pria_modern","wanita_modern"
S=[ # jumlah frasa, beat, teks, makna, shot
(3,"hook","Lima beban... yang Allah tidak pernah memintamu pikul!","Narator menghentak penonton",dict(env="city_rooftop",shot="medium",env_variant={"waktu":V,"cuaca":"badai"},cast=[don("point","tajam")],camera=cam("push_in",.1),transition="cut",overlay=[kin("5 BEBAN",["5","BEBAN"],"Lima")],sfx=[{"type":"boom","at":0.1,"gain":1.2},{"type":"impact","at_word":"tidak"}])),
(3,"konteks","Pernah nggak, kamu merasa lelah... padahal tidak sedang melakukan apa-apa?","Orang terdiam kelelahan di kamar",dict(env="kamar_tidur",shot="medium",env_variant={"waktu":V},cast=[c(pm,"menunduk","lelah")],camera=cam("push_in",.06),transition="dip")),
(2,"konflik","Tubuhmu diam. Tapi pikiranmu terus berperang.","Isi kepala yang bising",dict(env="psych_lab",shot="medium",cast=[c(pm,"cover_ears","cemas",expression_to="panik",change_word="berperang",at_word="pikiranmu")],camera=cam("orbit_left",.07),transition="glitch",overlay=[kin("PIKIRANMU BERPERANG",["BERPERANG"],"pikiranmu")],light={"type":"flicker","strength":.3},sfx=[{"type":"heartbeat","at":0.2},{"type":"impact","at_word":"berperang"}])),
(2,"konflik","Pertama. Kecemasan tentang hari esok.","Bab 1: karyawan cemas lembur",dict(env="office_open",shot="wide",env_variant={"waktu":V},cast=[c("KARY","mondar_mandir","cemas")],camera=cam("push_in",.07),transition="dip",overlay=[chap(1,"HARI ESOK","Pertama")],sfx=[{"type":"boom","at_word":"Pertama"}])),
(3,"eskalasi","Takut gagal. Takut kehilangan. Takut masa depan.","Tiga ketakutan muncul satu per satu",dict(env="office_open",shot="medium",env_variant={"waktu":V},cast=[c("KARY","wipe_sweat","takut")],camera=cam("pan_right",.05),transition="cut",overlay=[dict(type="icons",items=[dict(icon="x",label="GAGAL",at_word="gagal"),dict(icon="heart_broken",label="KEHILANGAN",at_word="kehilangan"),dict(icon="question",label="MASA DEPAN",at_word="masa")])])),
(2,"bukti","Padahal Allah mengingatkan: tidak ada seorang pun yang tahu pasti apa yang akan dikerjakannya besok.","Simbolis: langit luas, tanpa figur",dict(env="desert_night_camp",shot="wide",cast=[],camera=cam("rise",.09),transition="fade",particles={"type":"stars"},overlay=[cap("QS. LUQMAN: 34","Allah")],sfx="shimmer")),
(2,"konflik","Kedua. Dosa yang sudah kamu tobati.","Bab 2: terpenjara masa lalu",dict(env="prison_cell",shot="wide",cast=[c(pm,"berlutut","sedih")],camera=cam("push_in",.07),transition="dip",overlay=[chap(2,"DOSA YANG SUDAH DITOBATI","Kedua")],sfx=[{"type":"boom","at_word":"Kedua"}])),
(2,"eskalasi","Kamu sudah berhenti. Tapi masih terus menghukum dirimu sendiri.","Menghukum diri sendiri",dict(env="prison_cell",shot="medium",cast=[c(pm,"facepalm","sakit_hati",at_word="menghukum")],camera=cam("lower",.05),transition="cut")),
(2,"bukti","Padahal Allah menerima tobat hamba-hamba-Nya, dan memaafkan kesalahan-kesalahan.","Simbolis: belenggu lepas, tanpa figur",dict(env="sacred_courtyard",shot="wide",cast=[],camera=cam("push_in",.09),transition="fade",particles={"type":"dust"},light={"type":"sweep","strength":.3},overlay=[cap("QS. ASY-SYURA: 25","Allah"),dict(type="icon",icon="chain_broken",at_word="memaafkan")],sfx="shimmer")),
(2,"konflik","Ketiga. Segala sesuatu di luar kemampuanmu.","Bab 3: ditekan tuntutan banyak orang",dict(env="meeting_room",shot="wide",cast=[c("ibu_pekerja","exhausted","stres"),c("KARY","point_at","kesal",dx=-.75,partner=0),c("BOS","point_at","marah",dx=.75,partner=0,t_offset=.4)],camera=cam("push_in",.08),transition="dip",overlay=[chap(3,"DI LUAR KEMAMPUANMU","Ketiga")],sfx=[{"type":"boom","at_word":"Ketiga"}])),
(1,"eskalasi","Tidak semua orang harus kamu selamatkan.","Berani menetapkan batas",dict(env="meeting_room",shot="medium",cast=[c("ibu_pekerja","stop_hand","determinasi")],camera=cam("pull_out",.05),transition="cut",overlay=[kin("TIDAK SEMUA ORANG",["TIDAK"],"Tidak")],sfx=[{"type":"impact","at_word":"Tidak"}])),
(2,"bukti","Allah tidak membebani seseorang, melainkan sesuai dengan kesanggupannya.","Simbolis: puncak saat fajar, tanpa figur",dict(env="mountain_peak",shot="wide",env_variant={"waktu":"pagi"},cast=[],camera=cam("rise",.09),transition="fade",particles={"type":"dust"},overlay=[cap("QS. AL-BAQARAH: 286","Allah")],sfx="shimmer")),
(3,"konflik","Keempat. Dan ini yang paling berat... mengubah hati orang yang kamu cintai.","Bab 4: pasangan berselisih",dict(env="ruang_keluarga",shot="medium",env_variant={"waktu":V,"cuaca":"hujan"},cast=[c(pm,"talk_to","penuh_harap",dx=-.32),c(wm,"menyilang","dingin",dx=.32)],camera=cam("push_in",.07),transition="dip",overlay=[chap(4,"HATI ORANG YANG KAMU CINTAI","Keempat")],sfx=[{"type":"boom","at_word":"Keempat"}])),
(2,"klimaks","Semakin keras kamu memaksanya, semakin dalam kamu terluka.","Memaksa berakhir luka",dict(env="ruang_keluarga",shot="medium",env_variant={"waktu":V,"cuaca":"hujan"},cast=[c(pm,"putus_asa","frustrasi",expression_to="menangis",change_word="terluka",at_word="dalam")],camera=cam("orbit_right",.07),transition="cut",overlay=[dict(type="icon",icon="heart_broken",at_word="terluka")],sfx=[{"type":"glass_crack","at_word":"terluka"}])),
(2,"bukti","Bahkan kepada Rasulullah, Allah berfirman:","Simbolis: gurun malam, tanpa figur apa pun",dict(env="desert_night_camp",shot="wide",cast=[],camera=cam("push_in",.08),transition="fade",particles={"type":"stars"},overlay=[cap("QS. AL-QASHASH: 56","Allah")])),
(1,"bukti","engkau tidak dapat memberi petunjuk kepada orang yang engkau kasihi,","Simbolis: api unggun, tanpa figur",dict(env="desert_night_camp",shot="medium",cast=[],camera=cam("pan_right",.07),transition="fade",particles={"type":"embers"},light={"type":"flicker","strength":.2})),
(1,"bukti","tetapi Allah memberi petunjuk kepada orang yang Dia kehendaki.","Simbolis: cahaya menyapu pelataran, tanpa figur",dict(env="sacred_courtyard",shot="wide",cast=[],camera=cam("rise",.09),transition="fade",particles={"type":"dust"},light={"type":"sweep","strength":.4},sfx="shimmer")),
(1,"klimaks","Lalu mengapa kamu merasa harus mengendalikan hati manusia?","Narator menantang penonton",dict(env="city_rooftop",shot="medium",env_variant={"waktu":V,"cuaca":"badai"},cast=[don("puppeteer","tajam")],camera=cam("push_in",.1),transition="zoom",overlay=[kin("MENGAPA KAMU?",["KAMU?"],"mengapa")],sfx=[{"type":"impact","at_word":"kamu"}])),
(2,"konflik","Kelima. Hasil dari perjuanganmu.","Bab 5: petani bekerja keras",dict(env="village_ricefield",shot="wide",env_variant={"waktu":"sore"},cast=[c("petani","dig","fokus")],camera=cam("push_in",.07),transition="dip",overlay=[chap(5,"HASIL PERJUANGANMU","Kelima")],sfx=[{"type":"boom","at_word":"Kelima"}])),
(3,"eskalasi","Kamu sudah berusaha. Sudah berdoa. Tapi hasilnya belum juga datang.","Usaha, doa, lalu penantian",dict(env="village_ricefield",shot="medium",env_variant={"waktu":"sore"},cast=[c("petani","sigh","lelah",at_word="hasilnya")],camera=cam("pan_left",.05),transition="cut",overlay=[dict(type="icons",items=[dict(icon="check",label="BERUSAHA",at_word="berusaha"),dict(icon="check",label="BERDOA",at_word="berdoa"),dict(icon="hourglass",label="MENUNGGU",at_word="belum")])])),
(3,"bukti","Allah berfirman: apabila engkau telah membulatkan tekad, maka bertawakallah kepada Allah.","Simbolis: laut senja, tanpa figur",dict(env="beach_sunset",shot="wide",cast=[],camera=cam("rise",.09),transition="fade",particles={"type":"dust"},overlay=[cap("QS. ALI 'IMRAN: 159","Allah")],sfx="shimmer")),
(1,"pembalikan","Kamu bukan terlalu lemah.","Bangkit dari jatuh",dict(env="mountain_peak",shot="medium",env_variant={"waktu":"pagi"},cast=[c(pm,"stand_up","determinasi")],camera=cam("push_in",.08),transition="zoom",sfx=[{"type":"impact","at_word":"bukan"}])),
(1,"pelajaran","Kamu hanya terlalu lama memikul yang bukan tanggung jawabmu.","Melangkah lebih ringan",dict(env="city_rooftop",shot="medium",env_variant={"waktu":"pagi"},cast=[c(pm,"hand_on_heart","tenang",at_word="memikul")],camera=cam("pull_out",.07),transition="fade",overlay=[kin("BUKAN TANGGUNG JAWABMU",["BUKAN"],"bukan")])),
(3,"penutup","Perjuangkan bagianmu. Sisanya... serahkan kepada Allah.","Narator menutup dengan harapan",dict(env="mountain_peak",shot="medium",env_variant={"waktu":"pagi"},cast=[don("kepal_atas","yakin",expression_to="tenang",change_word="serahkan")],camera=cam("rise",.09),transition="fade",overlay=[kin("SERAHKAN KEPADA ALLAH",["ALLAH"],"serahkan")],sfx="shimmer")),
]
assert sum(s[0] for s in S)==len(ch),(sum(s[0] for s in S),len(ch))
MIN=.72; out=[]; i=0
for k,(n,*_) in enumerate(S):
    a,b=ch[i][0],ch[i+n-1][1]; i+=n
    nxt=ch[i][0] if i<len(ch) else b
    pad=.06; p0=a-pad if k else 0.
    clip=x[int(p0*SR):int((b+pad)*SR)].copy(); f=int(.02*SR); clip[-f:]*=np.linspace(1,0,f); 
    if k: clip[:f]*=np.linspace(0,1,f)
    if k==0: clip*=10**(2/20)
    out+=[clip]
    if i<len(ch): out.append(np.zeros(int((max(MIN,nxt-b)-2*pad+.06)*SR),np.float32))
v=np.concatenate(out); v*=.89/np.abs(v).max()
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-",str(P/"voice.wav")],input=v.astype(np.float32).tobytes(),check=True)
A=lambda cid:{"KARY":"pegawai_kantoran","BOS":"ceo"}.get(cid,cid)
Q="terjemahan Indonesia dalam paket quran-json 3.1.2 (npmjs.com/package/quran-json)"
claims=[dict(claim=f"QS. {r}",type="fakta",sources=[f"Al-Qur'an {r}; {Q}"]) for r in ["Luqman 31:34","Asy-Syura 42:25","Al-Baqarah 2:286","Al-Qashash 28:56","Ali 'Imran 3:159"]]
segs=[]
for k,(n,beat,t,m,sh) in enumerate(S,1):
    for q in sh["cast"]: q["char"]=A(q["char"])
    segs.append(dict(id=f"s{k}",beat=beat,text=t,meaning=m,shot=sh))
proj=dict(project=dict(id="lima-beban",title="5 Beban yang Allah Tidak Pernah Memintamu Pikul",format="vertical",genre="motivation",voice=dict(provider="file",file="voice.wav",keep_timing=True,prosody_drive=True),music=dict(enabled=False),sfx=dict(auto=True,volume=1.0),motion=dict(energy=.55)),research=dict(verified=True,claims=claims),segments=segs)
class D(yaml.SafeDumper): ignore_aliases=lambda *a:True
(P/"project.yaml").write_text(yaml.dump(proj,Dumper=D,allow_unicode=True,sort_keys=False,width=110))
print(len(ch),"frasa",len(segs),"shot",round(len(v)/SR,2),"dtk")
