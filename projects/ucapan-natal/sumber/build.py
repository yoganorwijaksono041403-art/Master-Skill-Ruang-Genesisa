"""'Selamat Natal: Antara Akidah dan Akhlak': voice.wav + waktu kata + 51 adegan (klip 3D Blender).
pakai: build.py <voice-bambang.mp3> <words_raw.json>"""
import json,re,subprocess,sys,yaml,numpy as np
from pathlib import Path
P=Path(__file__).parent; src,wf=sys.argv[1:3]; SR=48000
nm=lambda w:"".join(c for c in w.lower() if c.isalnum())
log=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",src,"-af","silencedetect=noise=-38dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
sil=[(float(e)-float(d),float(e)) for e,d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)",log)]
ch=[];s=0.
for a,b in sil: ch.append((s,a)); s=b
if len(ch)==79: ch.append((s,170.62))
GAP={}
af="highpass=f=65,bass=g=2.5:f=120,equalizer=f=3400:t=q:w=1.1:g=2.5,acompressor=threshold=-24dB:ratio=2.2:attack=12:release=160:makeup=2"
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-af",af,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32)
out=[];off=[];add=0.;last=0
for i,(a,b) in enumerate(ch):
    if i in GAP:
        g=a-ch[i-1][1]; e=max(0,GAP[i]-g)
        if e:
            m=int((ch[i-1][1]+g/2)*SR); out+=[x[last:m],np.zeros(int(e*SR),np.float32)]; last=m; add+=int(e*SR)/SR
    off.append(add)
out.append(x[last:int((ch[-1][1]+.25)*SR)]); v=np.concatenate(out); v=v*.89/np.abs(v).max()
f=int(.02*SR); v[-f:]*=np.linspace(1,0,f)
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-",str(P/"voice.wav")],input=v.astype(np.float32).tobytes(),check=True)
raw=[];tag=False
for w in json.load(open(wf)):
    t=w["text"]
    if t.startswith("["): tag=True
    if not tag: raw.append(w)
    if t.endswith("]"): tag=False
H="pria_modern"; WN="wanita_modern"
def c(char,action,expr,**k): return dict(char=char,action=action,expression=expr,**{"stage":"center","gestures":"none",**k})
def cam(m,a=.06,**k): return dict(move=m,amount=a,**k)
def kin(t,em,w,**k): return dict(type="kinetic",text=t,emphasis=em,at_word=w,**{"position":"top",**k})
def cap(t): return dict(type="caption",text=t,at=.1)
def ph(f,**k): return dict(type="photo",path=f"foto/{f}.jpg",**k)
def fx(t,w=None,g=1.,at=None): return {"type":t,"gain":g,**({"at_word":w} if w else {"at":at or 0})}
def it(icon,x,y,size,w=None,at=None,**k): return dict(icon=icon,x=x,y=y,size=size,**({"at_word":w} if w else {"at":at or .05}),**k)
def dis(items,fade=None,spread=.9): return dict(type="dissolve",items=items,spread=spread,**({"fade_word":fade} if fade else {}))
def crum(f,w,spread=1.4): return dict(type="crumble",path=f"foto/{f}.jpg",at_word=w,spread=spread)
def E(env,shot="medium",waktu=None,cuaca=None,**k):
    d=dict(env=env,shot=shot,**k)
    if waktu: d["env_variant"]={"waktu":waktu,**({"cuaca":cuaca} if cuaca else {})}
    return d
def sky(cu="fade",**k): return dict(env="desert_night_camp",shot="wide",cast=[],ambience="none",transition=cu,**k)
def kl(n,**k): return dict(type="clip",path=f"klip/{n}",**k)
def K3(n,cu="fade",ov=(),covers=None,**k): return sky(cu,overlay=[kl(n,**({"covers":covers} if covers else {})),*ov],**k)
QS="QS. AL-MUMTAHANAH: 8"; D="rg-main"; N="rg-main-nohat"
S=[
(1,"hook","Dua kata sederhana,","Sang Don mengangkat dua jari",E("elite_lounge","medium",cast=[c(D,"count_fingers","serius",scale=.95)],camera=cam("push_in",.08),transition="cut",sfx=[fx("riser",at=.1,g=.45)])),
(1,"hook","yang bisa membuat sesama Muslim saling menghakimi:","Dua Muslim saling menuding",E("kampung_gang","medium","pagi",cast=[c("ayah","point_at","kesal",dx=-.29,scale=.84,partner=1),c("pengusaha","argue","marah",dx=.29,scale=.84,partner=0)],camera=cam("push_in",.08,handheld=.8),transition="whip")),
(1,"hook","Selamat Natal!","Prasasti SELAMAT NATAL terbelah",K3("retak","cut",covers="Selamat Natal!",sfx=[fx("impact",at=.12,g=.9),fx("glass_crack",at=.58,g=1.),fx("boom",at=.6,g=.8)])),
(1,"konteks","Setiap Desember,","Kalender berganti ke 25 Desember",K3("desember","dip",sfx=[fx("paper",at=.35,g=1.1)])),
(1,"konteks","dua kata ini kembali diperdebatkan.","Grup percakapan memanas",E("kafe_kencan","medium",cast=[c(D,"scroll_phone","khawatir",dx=0,scale=.62,dy=.10)],camera=cam("push_in",.05),transition="fade",overlay=[dict(type="chat",contact="Grup Keluarga",at=.05,messages=[{"text":"Haram! Jangan ucapkan!","at":.25,"from":"kiri"},{"text":"Boleh kok, demi tetangga","at":1.0,"from":"kanan"},{"text":"Kamu kurang ilmu!","at":1.75,"from":"kiri"}])])),
(2,"konteks","Ada yang mengatakan boleh. Ada yang mengatakan haram.","Dua papan kayu bergantung",K3("papan","cut",sfx=[fx("chain",at=.12,g=.45),fx("chain",at=1.72,g=.6),fx("impact",at=1.72,g=.4)])),
(2,"konteks","Tapi| pernahkah kita berhenti sejenak,","Sang Don menghentikan perdebatan",E("kampung_gang","medium","pagi",cast=[c("ayah","diam","netral",dx=-.40,scale=.70),c("pengusaha","diam","netral",dx=.40,scale=.70,t_offset=.6),c(D,"stop_hand","serius",scale=.86,at_word="berhenti")],camera=cam("push_in",.07),transition="dip",sfx=[fx("impact","berhenti",.55)])),
(1,"konteks","dan melihat bagaimana Islam memperlakukan manusia yang berbeda keyakinan?","Lilin berbeda bentuk, cahaya yang sama",K3("lilin","fade",sfx=[fx("shimmer",at=.2,g=.4),fx("shimmer",at=2.0,g=.5)])),
(1,"misteri","Mari kembali ke masa Rasulullah.","Permukiman bata lumpur saat fajar",K3("madinah","dip",sfx=[fx("wind",at=.0,g=.8)])),
(1,"misteri","Seorang anak Yahudi yang biasa melayani beliau,","Kendi dan mangkuk di atas meja",K3("kendi","fade")),
(3,"misteri","jatuh sakit. Rasulullah datang menjenguk. Duduk di dekatnya.","Anak di pembaringan; pintu terbuka, bangku di sisinya. Tanpa figur suci",K3("sakit","fade",sfx=[fx("creak",at=1.25,g=.8),fx("shimmer",at=2.1,g=.5)])),
(3,"misteri","Di hari lain, jenazah seorang Yahudi melintas. Rasulullah berdiri.","Iringan jenazah saat senja. Tanpa figur suci",K3("iringan","dip",sfx=[fx("wind",at=.1,g=.8),fx("step",at=.6,g=.6),fx("step",at=1.15,g=.6),fx("step",at=1.7,g=.6),fx("step",at=2.25,g=.6),fx("step",at=2.8,g=.6),fx("boom","berdiri",.6)])),
(4,"klimaks","Ketika dipertanyakan, beliau menjawab: bukankah ia juga| manusia?","Sosok berbeda warna, bayangan manusia yang sama",K3("patung","dip",ov=[kin("BUKANKAH IA JUGA MANUSIA?",["MANUSIA"],"bukankah")],sfx=[fx("heartbeat",at=.6,g=.6),fx("heartbeat",at=1.6,g=.65),fx("boom","bukankah",.5),fx("shimmer","manusia",.7)])),
(3,"eskalasi","Lalu,| lihat Umar bin Khattab. Ketika Yerusalem berada di bawah kepemimpinannya,","Gerbang Yerusalem terbuka. Tanpa figur sahabat",K3("yerusalem","dip",sfx=[fx("creak",at=1.6,g=.95),fx("wind",at=.2,g=.5)])),
(2,"bukti","riwayat mencatat, Umar menjamin keselamatan penduduk Kristennya.","Piagam jaminan digelar lalu disegel",K3("gulungan","fade",sfx=[fx("paper",at=.2,g=.9),fx("paper",at=1.2,g=.8),fx("stone",at=2.95,g=.8)])),
(3,"bukti","Jiwa mereka. Harta mereka. Rumah dan gereja mereka.","Tiga hal yang dijamin, disorot satu per satu",K3("harta","dip",sfx=[fx("boom",at=.05,g=.35),fx("coins",at=1.2,g=.8),fx("shimmer",at=2.4,g=.6)])),
(2,"eskalasi","Dikisahkan, Umar dipersilakan salat di dalam Gereja Makam Kudus.","Pintu gereja dibuka lebar",K3("undang","dip",sfx=[fx("creak",at=.55,g=1.)])),
(2,"klimaks","Tapi ia| menolak.","Sajadah tergelar di luar, di depan tangga gereja",K3("sajadah","cut",sfx=[fx("paper",at=.15,g=.9),fx("boom","menolak",.7)])),
(1,"klimaks","Mengapa?","Sang Don bertanya-tanya",E("elite_library","medium",cast=[c(D,"rub_chin","bingung",scale=1.25)],camera=cam("push_in",.08),transition="dip")),
(2,"eskalasi","Karena ia khawatir, generasi Muslim setelahnya menjadikan itu alasan,","Bayang-bayang massa merayapi dinding gereja",K3("bayangan","dip",sfx=[fx("wind",at=.0,g=.5),fx("step",at=1.5,g=.7),fx("step",at=1.9,g=.75),fx("step",at=2.3,g=.8),fx("step",at=2.7,g=.85),fx("step",at=3.1,g=.9),fx("riser",at=2.4,g=.5)])),
(1,"eskalasi","untuk mengambil alih gereja tersebut.","Pintu dibanting, dirantai, digembok",K3("gembok","cut",sfx=[fx("creak",at=.0,g=.6),fx("impact",at=.55,g=.9),fx("chain",at=.98,g=1.)])),
(1,"pembalikan","Ia tidak ingin kekuasaannya menjadi alasan untuk merampas hak orang lain.","Pedang kekuasaan diletakkan",K3("pedang","dip",sfx=[fx("swoosh",at=.6,g=.6),fx("metal",at=2.25,g=.8)])),
(1,"pelajaran","Dari sini kita belajar satu hal.","Sang Don menarik pelajaran",E("city_rooftop","medium","pagi",cast=[c(D,"point_up","yakin",scale=.95,at_word="satu")],camera=cam("push_in",.06),transition="dip")),
(2,"pelajaran","Menjaga keyakinan, tidak harus dengan merendahkan keyakinan orang lain.","Masjid dan gereja berdampingan di bawah bulan",K3("bertetangga","fade",sfx=[fx("shimmer",at=.6,g=.7)])),
(2,"konflik","Lalu,| bagaimana dengan ucapan Selamat Natal?","Sang Don menyalami tetangganya",E("ruang_keluarga","medium","siang",cast=[c(D,"handshake","serius",dx=-.24,scale=.82,partner=1),c("musisi","handshake","bahagia",dx=.24,scale=.80,partner=0)],camera=cam("push_in",.05),transition="dip")),
(1,"konflik","Apakah otomatis berarti kita mengakui keyakinan mereka?","Domino UCAPAN jatuh beruntun, tetapi AKIDAH tetap tegak",K3("domino","fade",sfx=[fx("tick",at=round(.42+.2*q,2),g=1.1) for q in range(9)]+[fx("impact",at=2.35,g=.6)])),
(1,"konflik","Persoalannya tidak sesederhana itu.","Tali yang bersimpul rumit",K3("simpul","fade",sfx=[fx("swoosh",at=.1,g=.6)])),
(1,"bukti","Para ulama berbeda pendapat.","Dua ulama berdiskusi dengan tenang",E("islamic_library","medium",cast=[c("guru_bijak","talk_to","bijaksana",dx=-.36,scale=1.25,partner=1),c("ilmuwan_klasik","listen_to","serius",dx=.36,scale=1.25,partner=0)],camera=cam("push_in",.05),transition="fade")),
(2,"bukti","Ada yang melarang, karena mempertimbangkan konsekuensi teologis dari ucapan tersebut.","Kitab dijaga di bawah sungkup kaca",K3("akidah","dip",sfx=[fx("swoosh",at=.5,g=.5),fx("metal",at=1.65,g=.4)])),
(2,"bukti","Ada yang membolehkan, selama dimaksudkan sebagai penghormatan dan hubungan sosial,","Berbagi hadiah dengan tetangga",E("kafe_kencan","medium",cast=[c(D,"give_item","bahagia",dx=-.27,scale=.84,partner=1),c("pilot","receive_item","bahagia",dx=.27,scale=.84,partner=0)],camera=cam("push_in",.07),transition="dip",sfx=[fx("shimmer","penghormatan",.5)])),
(1,"bukti","bukan pembenaran terhadap akidah agama lain.","Tetap beribadah menurut keyakinannya sendiri",E("sacred_courtyard","wide",cast=[c("ustadz","berdoa_duduk","tenang",dx=-.85,scale=1.35,dy=-.35),c("santri","berdoa_duduk","tenang",dx=.85,scale=1.35,dy=-.35,t_offset=.4),c(N,"berdoa_duduk_terbuka","tenang",scale=1.7,dy=-.2)],camera=cam("push_in",.06),transition="fade")),
(2,"bukti","Allah berfirman: Allah tidak melarang kamu berbuat baik dan berlaku adil,","Mushaf terbuka bermandi cahaya",K3("mushaf","dip",ov=[cap(QS)],sfx=[fx("shimmer",at=.3,g=.8)])),
(1,"bukti","terhadap orang-orang yang tidak memerangimu karena agama,","Perisai tergeletak, bunga tumbuh di sisinya",K3("perisai","fade",ov=[cap(QS)])),
(1,"bukti","dan tidak mengusir kamu dari negerimu.","Rumah yang pintunya tetap terbuka",K3("rumah","fade",ov=[cap(QS)],sfx=[fx("creak",at=.35,g=.6)])),
(2,"bukti","Sesungguhnya| Allah mencintai orang-orang yang berlaku adil.","Timbangan menjadi seimbang",K3("adil","fade",ov=[cap(QS)],sfx=[fx("metal",at=1.6,g=.3),fx("shimmer","adil",.6)])),
(1,"klimaks","Menghormati bukan berarti meyakini.","MENGHORMATI tidak sama dengan MEYAKINI, huruf logam",K3("kata","dip",covers="Menghormati bukan berarti meyakini.",sfx=[fx("impact",at=.38,g=.7),fx("metal",at=.4,g=.5),fx("impact",at=1.68,g=.7)])),
(2,"klimaks","Berbuat baik| bukan berarti mencampuradukkan ibadah.","Membantu kakek tetangga",E("kampung_gang","medium","pagi",cast=[c(D,"give_item","bahagia",dx=-.27,scale=.82,partner=1),c("kakek","receive_item","bahagia",dx=.27,scale=.8,partner=0)],camera=cam("push_in",.05),transition="fade")),
(2,"klimaks","Dan menjaga akidah, bukan berarti kehilangan kemanusiaan.","Satu pelita menyala, lalu menerangi yang lain",K3("pelita","dip",sfx=[fx("shimmer",at=1.6,g=.7)])),
(2,"pelajaran","Jika kamu memilih tidak mengucapkannya, karena mengikuti ulama yang melarang,","Menolak dengan santun",E("ruang_keluarga","medium","malam",cast=[c("musisi","listen_to","tenang",dx=.27,scale=.82,partner=1),c("ustadz","hand_on_heart","tenang",dx=-.27,scale=.84)],camera=cam("push_in",.06),transition="dip")),
(1,"pelajaran","pilihan itu harus dihormati.","Sang Don mengangkat topi tanda hormat",E("kampung_gang","wide","pagi",cast=[c("ustadz","nod","tenang",dx=.55,scale=1.35),c(D,"tip_hat","tenang",dx=-.45,scale=1.5,at_word="dihormati")],camera=cam("push_in",.05),transition="fade")),
(1,"pelajaran","Jika saudaramu mengucapkannya,~ karena mengikuti ulama yang membolehkan,","Bertukar salam hangat dengan tetangga",E("kafe_kencan","medium",cast=[c("ibu","handshake","bahagia",dx=-.25,scale=.82,partner=1),c("rg-partner-formal","handshake","bahagia",dx=.25,scale=.84,partner=0)],camera=cam("push_in",.06),transition="dip")),
(1,"pelajaran","jangan buru-buru menuduhnya kehilangan iman.","Sang Don menahan tuduhan",E("taman_kota","medium","malam","hujan",cast=[c("ibu","menunduk","sedih",dx=-.80,scale=.92),c("manipulator","wag_finger","kesal",dx=.84,scale=1.0,expression_to="netral",change_word="menuduhnya"),c(D,"stop_hand","tajam",dx=0,scale=1.06,at_word="jangan")],camera=cam("push_in",.07),transition="whip",sfx=[fx("impact","jangan",.6)])),
(1,"klimaks","Jangan sampai kita begitu sibuk menjaga identitas keagamaan,","Sibuk berswafoto, kakek terabaikan",E("street_night_rain","wide","malam",cast=[c("kakek","berlutut","sedih",dx=-.80,scale=1.35),c("influencer","selfie","yakin",dx=.38,scale=1.7)],camera=cam("push_in",.07),transition="dip",sfx=[fx("tick",at=1.0,g=1.),fx("tick",at=2.3,g=1.)])),
(1,"klimaks","sampai lupa menjaga akhlak.","Kakek sendirian di gang gelap",E("kampung_gang","wide","malam",cast=[c("kakek","putus_asa","sedih",scale=1.75,dy=.1)],camera=cam("pull_out",.08),transition="fade",sfx=[fx("heartbeat",at=.4,g=.6),fx("heartbeat",at=1.3,g=.5)])),
(2,"solusi","Kita boleh berbeda keyakinan. Berbeda ibadah.","Pemuka agama berbeda berdiri berdampingan",E("city_rooftop","medium","pagi",cast=[c("ustadz","berdiri_tegak","tenang",dx=-.40,scale=.84),c("biksu","nod","tenang",dx=.40,scale=.84,t_offset=.5),c("pendeta","berdiri_tegak","tenang",dx=0,scale=.88,t_offset=.9)],camera=cam("rise",.07),transition="dip")),
(1,"solusi","Bahkan berbeda memahami hukum agama.","Dua cendekiawan bertukar pendapat",E("elite_library","medium",cast=[c("akademisi","explain","serius",dx=-.36,scale=1.2),c("ilmuwan_klasik","listen_to","bijaksana",dx=.36,scale=1.2,partner=0)],camera=cam("push_in",.05),transition="fade")),
(2,"solusi","Tapi jangan biarkan perbedaan itu, menghilangkan rasa hormat dan keadilan.","Mangkuk pecah disatukan kembali dengan emas",K3("kintsugi","dip",sfx=[fx("glass_crack",at=.16,g=.9),fx("swoosh",at=1.7,g=.6),fx("metal",at=3.02,g=.5),fx("shimmer",at=3.1,g=.8)])),
(2,"penutup","Teguhlah dalam akidah, tapi jangan kehilangan akhlak.","Neraca AKIDAH dan AKHLAK seimbang",K3("neraca","dip",sfx=[fx("metal",at=1.9,g=.3),fx("shimmer","akhlak",.7)])),
(1,"penutup","Karena menjadi Muslim yang taat,","Bermunajat di antara kitab",E("islamic_library","medium",cast=[c(N,"berdoa_terbuka","tenang",scale=1.35)],camera=cam("push_in",.05),transition="dip",light={"type":"sweep","strength":.25})),
(1,"penutup","bukan alasan untuk berhenti menjadi manusia yang beradab.","Berjalan bersama warga di pagi hari",E("kampung_gang","wide","pagi",cast=[c("kakek","walk","bahagia",dx=-.95,scale=1.2,travel=.17,params={"in_place":True,"free":True}),c("ibu","walk","bahagia",dx=.45,scale=1.2,travel=.17,t_offset=.3,params={"in_place":True,"free":True}),c(N,"walk_happy","tenang",dx=-.25,scale=1.5,travel=.17,params={"in_place":True,"free":True})],camera=cam("push_in",.05),transition="fade",sfx=[fx("shimmer","beradab",.6)])),
(1,"penutup","Wallahu a'lam bish-shawab.","Fajar di atas danau",sky("fade",overlay=[ph("danau_fajar"),dict(type="birds",y=.25)],sfx=[fx("shimmer",at=.2,g=.8)])),
]
def Wd(hdr,yaw,mv="push_in",amt=.06,cast=(),**k): return dict(hdr=hdr,yaw=yaw,**k),dict(move=mv,amount=amt),cast
HANGAT=(1.0,.93,.82); MALAM=(.80,.90,1.18)
# dunia 3D (pindaian HDR lokasi nyata) + gerak kamera untuk tiap adegan bertokoh
WORLD={
1:Wd("christmas_photo_studio_01",30,"push_in",.08,ev=-1.3,tint=(1,.94,.86),ceil=3.2,wall=4.6,sat=.95),
2:Wd("stone_alley",2,"orbit_right",.06,ev=-1.1,tint=HANGAT,wall=9,con=1.05),
5:Wd("warm_restaurant_night",272,"push_in",.05,ev=-1.7,tint=(.82,.95,1.35),sat=.85,ceil=4.2,wall=7,gloss=.16),
7:Wd("stone_alley",186,"push_in",.07,ev=-1.1,tint=HANGAT,wall=9,dist=3.25,con=1.05),
19:Wd("rostock_arches",270,"orbit_left",.07,ev=-1.9,tint=(.86,.94,1.12),wall=9,gloss=.10),
23:Wd("sunset_jhbcentral",272,"rise",.07,ev=-.9,tint=(1.18,.97,.80),sat=1.25,wall=16),
25:Wd("reading_room",45,"orbit_right",.05,ev=-1.0,tint=HANGAT,ceil=3.6,wall=6,gloss=.14),
28:Wd("old_hall",358,"orbit_left",.05,ev=-1.2,tint=HANGAT,wall=8,dist=2.9,gloss=.12),
30:Wd("comfy_cafe",45,"push_in",.06,ev=-1.0,tint=(1.06,.98,.86),ceil=3.6,wall=5.5,gloss=.08),
31:Wd("old_room",335,"rise",.06,ev=-1.3,tint=(1.08,.95,.78),wall=8,ceil=4.6,dist=3.4,gloss=.12),
37:Wd("braustuble_alley",200,"pan_right",.06,ev=-.9,tint=HANGAT,wall=12),
39:Wd("lythwood_lounge",238,"push_in",.05,ev=-1.6,tint=(.90,.95,1.25),sat=.8,ceil=3.0,wall=6),
40:Wd("stone_alley_03",182,"push_in",.06,ev=-1.0,tint=HANGAT,wall=11,dist=3.9),
41:Wd("warm_restaurant",95,"orbit_right",.05,ev=-1.2,tint=(1,.97,.92),ceil=4.4,wall=7.5,gloss=.14),
42:Wd("street_lamp",250,"push_in",.06,ev=-2.6,tint=(.72,.86,1.35),sat=.55,wall=16,gloss=.12),
43:Wd("vignaioli_night",15,"pan_left",.07,ev=-2.1,tint=(.88,.95,1.2),sat=.8,wall=15,dist=4.4,gloss=.30),
44:Wd("cobblestone_street_night",228,"pull_out",.08,ev=-2.3,tint=(.78,.90,1.3),sat=.7,wall=14,dist=4.2),
45:Wd("venice_dawn_1",8,"rise",.07,ev=-.7,tint=(1.16,.98,.84),wall=22),
46:Wd("old_hall",272,"orbit_right",.05,ev=-1.3,tint=(1.02,.96,.86),wall=9,gloss=.14),
49:Wd("old_hall",92,"push_in",.05,ev=-1.7,tint=(1.08,.95,.80),wall=8,gloss=.16),
50:Wd("stone_alley_03",0,"pull_out",.06,ev=-1.0,tint=HANGAT,wall=13,dist=4.4),
}
SK={44:.92,28:1.0,19:1.0,31:.95,40:.92,42:.95,43:1.0,45:.95,46:1.0,49:1.0,50:.95}
DX={40:(.27,-.27),42:(-.40,.40,0),43:(-.30,.26),45:(-.40,.40,0),46:(-.30,.30),50:(-.72,.10,-.31)}; DS={40:3.0,42:3.3,43:3.4,44:3.4,45:3.4,46:2.9,50:3.9}
for i,d_ in DX.items():
    for q,x_ in zip(S[i-1][4]["cast"],d_): q["dx"]=x_
for i,d_ in DS.items(): WORLD[i][0]["dist"]=d_
WORLD[50][1].update(move="pan_right",amount=.07)
for i in (1,19,28,31,46,49): S[i-1][4].setdefault("particles",dict(type="dust",density=.5))
for i,s_ in SK.items():
    for q in S[i-1][4]["cast"]: q["scale"]=s_
for j,q in enumerate(S[30][4]["cast"]): q.update(action="berdoa_terbuka",t_offset=.4*j,dx=(-.42,.42,0)[j],depth=(.5,.5,0)[j])
for i,(wd,cm_,_) in WORLD.items():
    sh=S[i-1][4]; hh=(sh.get("camera") or {}).get("handheld"); sh["world"]=wd; sh["camera"]={**cm_,**({"handheld":hh} if hh else {})}

# ===== revisi 2: pemeran & lokasi nyata menggantikan maket, komposisi bervariasi, kerumunan =====
def WS(w,cast,cu="fade",mv="push_in",amt=.06,**k): return dict(env="desert_night_camp",shot="wide",cast=cast,world=w,camera=dict(move=mv,amount=amt),transition=cu,**k)
def g(char,action="diam",expr="netral",dx=0,depth=0,scale=.95,**k): return c(char,action,expr,dx=dx,depth=depth,scale=scale,**k)
def ganti(i,meaning,sh): S[i-1]=(*S[i-1][:3],meaning,sh)
def ramai(i,*L): S[i-1][4]["world"]["crowd"]=list(L)
SENJA=(1.14,.97,.80)
ganti(8,"Tuan rumah Muslim membagi makanan kepada tetangga berbeda keyakinan",WS(dict(hdr="palermo_square",yaw=196,ev=-1.0,tint=HANGAT,wall=26,dist=3.3,crowd=[g("biksu","diam","tersenyum",.62,1.0),g("nenek","tepuk_tangan","senang",-.66,1.1,.88),g("anak_perempuan","diam","senang",.30,1.5,.7),g("pria_modern","diam","tersenyum",-.30,1.7)]),[g("ustadz","give_item","tersenyum",-.27,partner=1),g("pendeta","receive_item","senang",.27,partner=0)],"fade","orbit_right",.07,ambience="ramai",sfx=[fx("step",at=.1,g=.5)]))
ganti(9,"Kafilah melintasi gurun saat fajar. Tanpa figur suci",WS(dict(hdr="goegap",yaw=158,ev=-1.0,tint=(1.10,.95,.80),wall=30,dist=5.6,camz=1.1,pitch=1.0,haze=.03,crowd=[g("pedagang_kafilah","walk","netral",-1.25,.9,.95,t_offset=.3)]),[g("pedagang_kafilah","walk","netral",-.62,0),g("warga_kuno_c","walk","netral",-.05,.5,.95,t_offset=.5)],"dip","pan_right",.05,ambience="gurun",overlay=[cap("MADINAH, ABAD KE-7")],sfx=[fx("wind",at=0,g=.8),fx("step",at=.4,g=.4),fx("step",at=.9,g=.4)]))
ganti(10,"Seorang anak membawa kotak bekal di lorong rumah batu",WS(dict(hdr="bellapais_abbey_cloister",yaw=92,ev=-1.2,tint=HANGAT,wall=11,dist=3.1,camz=1.0,pitch=-1),[g("anak_kuno","carry_box","tersenyum",-.12,0,.80)],"fade","orbit_left",.06,ambience="kota",sfx=[fx("step",at=.2,g=.6),fx("step",at=.75,g=.6),fx("step",at=1.3,g=.6)]))
ganti(12,"Iringan orang memikul usungan jenazah saat senja. Tanpa figur suci",WS(dict(hdr="kourion_stadium",yaw=34,ev=-1.15,tint=SENJA,sat=1.35,con=1.28,wall=30,dist=5.0,camz=1.15,pitch=.5,haze=.03,
  props=[dict(path="foto/usungan.png",wm=3.41,anchor=.5,z=1.42,dx=-.55,depth=.18,travel=.13)],
  crowd=[g("kakek_kuno","walk","sedih",-1.55,.1,.95,travel=0,t_offset=.2,params=dict(in_place=True)),g("ibu_kuno","walk","sedih",-1.95,.5,.92,t_offset=.6,params=dict(in_place=True)),g("warga_kuno_b","walk","sedih",-2.35,.1,.95,t_offset=.1,params=dict(in_place=True))]),
  [g("warga_kuno_a","walk","sedih",-1.13,.0,.95,t_offset=.0,params=dict(in_place=True)),g("warga_kuno_b","walk","sedih",.03,.0,.95,t_offset=.45,params=dict(in_place=True)),g("warga_kuno_c","walk","sedih",-1.03,.4,.95,t_offset=.25,params=dict(in_place=True)),g("pedagang_kafilah","walk","sedih",.13,.4,.95,t_offset=.65,params=dict(in_place=True))],"fade","rise",.05,ambience="gurun",sfx=[fx("step",at=.3+.55*k,g=.45) for k in range(7)]))
for q in S[11][4]["cast"]+S[11][4]["world"]["crowd"]: q["travel"]=.13
sh13=S[12][4]; ov13=[o for o in sh13["overlay"] if o.get("type")!="clip"]
ganti(13,"Beragam manusia, berbeda pakaian dan keyakinan, muncul dari gelap ke cahaya",WS(dict(hdr="bellapais_abbey_ruins",yaw=182,ev=-1.0,tint=HANGAT,wall=12,dist=3.7,pitch=1.0,terang=[2.6,3.6,.22],crowd=[g("anak_perempuan","diam","tersenyum",-.21,-.35,.66),g("biksu","diam","tenang",.72,.9),g("wanita_modern","diam","tersenyum",-.74,.9)]),[g("kakek","diam","tersenyum",-.46,.1,.92),g("ibu","diam","tersenyum",.02,.35),g("pendeta","diam","tenang",.46,.1)],"fade","push_in",.07,ambience="kota",overlay=ov13,sfx=sh13.get("sfx",[])))
ganti(14,"Penduduk kota batu tua berjalan di antara reruntuhan. Tanpa figur sahabat",WS(dict(hdr="bellapais_abbey_ruins",yaw=48,ev=-.9,tint=(1.12,.96,.80),wall=13,dist=4.8,camz=1.2,pitch=2.5,crowd=[g("ibu_kuno","diam","netral",.70,1.6,.9),g("anak_kuno","walk","tersenyum",-.95,1.2,.72)]),[g("pedagang_kafilah","walk","netral",-.75,0),g("pendeta","listen_to","tenang",.24,.5,partner=2),g("warga_kuno_c","talk_to","netral",.62,.4,partner=1)],"dip","orbit_right",.08,ambience="kota",overlay=[cap("YERUSALEM, ABAD KE-7")],sfx=[fx("boom",at=.05,g=.6),fx("step",at=.5,g=.4),fx("step",at=1.05,g=.4)]))
ganti(17,"Dari sudut pandang tamu: para pemuka gereja mempersilakan masuk. Umar tidak digambarkan",WS(dict(hdr="small_cathedral",yaw=312,ev=-1.2,tint=(1.04,.97,.88),wall=9,ceil=9,dist=3.0,gloss=.10,crowd=[g("ibu_kuno","diam","tersenyum",-.72,1.7,.9),g("kakek_kuno","diam","tersenyum",.72,1.6,.9)]),[g("pendeta","invite","tersenyum",-.30),g("penguasa","bow_to","tersenyum",.34,.5) if False else g("pendeta","diam","tersenyum",.36,.7,.92)],"dip","push_in",.09,ambience="room",sfx=[fx("creak",at=.0,g=.8),fx("step",at=1.2,g=.4),fx("step",at=1.75,g=.4)]))
ganti(18,"Sajadah tergelar di luar gereja",WS(dict(hdr="small_cathedral_02",yaw=352,ev=-1.0,tint=HANGAT,wall=20,dist=3.4,camz=1.55,pitch=-12,decal=[dict(path="foto/sajadah.png",x=-.05,y=3.05,w=1.05,l=1.80,rot=-5,unroll=[.15,1.0])]),[],"cut","push_in",.05,ambience="kota",sfx=[fx("paper",at=.15,g=.9),fx("boom","menolak",.7)]))
ganti(20,"Generasi berikutnya berdatangan dan menunjuk gereja itu",WS(dict(hdr="small_cathedral_02",yaw=2,ev=-1.7,tint=(1.12,.88,.76),wall=20,dist=4.4,camz=1.0,pitch=3.5,con=1.22,crowd=[g("warga_kuno_c","walk","serius",-1.30,.9,.95,t_offset=.3,travel=-.04),g("ilmuwan_klasik","diam","serius",.30,1.7),g("warga_kuno_b","talk_to","serius",.72,1.0,partner=1)]),[g("warga_kuno_a","walk","serius",-1.05,0,travel=-.02),g("pedagang_kafilah","point_at","serius",.02,.7,partner=2),g("guru_bijak","listen_to","serius",.42,.3,partner=1)],"dip","push_in",.06,ambience="ramai",sfx=[fx("step",at=.2+.45*k,g=.4) for k in range(6)]))
ganti(24,"Ustaz dan pendeta berjalan dan berjabat tangan di alun-alun",WS(dict(hdr="palermo_square",yaw=152,ev=-1.1,tint=SENJA,wall=28,dist=2.9,crowd=[g("ibu","diam","tersenyum",-.72,1.8),g("biksu","diam","tersenyum",.75,1.6),g("anak_laki","diam","senang",-.44,1.9,.72),g("mahasiswi","diam","tersenyum",.46,2.2)]),[g("ustadz","handshake","tersenyum",-.25,partner=1),g("pendeta","handshake","tersenyum",.25,partner=0)],"fade","orbit_left",.09,ambience="kota",sfx=[fx("shimmer",at=.4,g=.4)]))
ganti(34,"Keluarga berkumpul aman di rumahnya sendiri, pintu terbuka",WS(dict(hdr="small_empty_house",yaw=4,ev=-1.0,tint=HANGAT,wall=4.6,ceil=2.7,dist=2.75,crowd=[g("anak_laki","diam","senang",-.05,-.25,.66)]),[g("ayah","welcome_arms","tersenyum",-.34,.1),g("ibu","diam","senang",.34,.1)],"fade","push_in",.06,ambience="kota",overlay=[cap(QS)],sfx=[fx("creak",at=.2,g=.6)]))
ganti(51,"Sang Don menatap fajar di bukit",WS(dict(hdr="kourion_stadium",yaw=50,ev=-1.25,tint=SENJA,sat=1.45,con=1.3,wall=40,dist=4.6,camz=1.0,pitch=5,haze=.03),[g(D,"diam","tenang",-.36)],"fade","rise",.08,ambience="kota",sfx=S[50][4].get("sfx",[])))
S[50][4]["overlay"]=[dict(type="birds",y=.25)]
S[5][4]["overlay"][0]["covers"]=["boleh","haram"]
# kerumunan & pemeran pendukung
ramai(2,g("mahasiswa","diam","khawatir",-.17,3.2),g("nenek","diam","khawatir",.13,2.6,.9))
ramai(5,g("mahasiswi","scroll_phone","kesal",-.58,2.3),g("pria_modern","scroll_phone","kesal",.60,2.1))
ramai(7,g("mahasiswi","diam","khawatir",-.30,2.2),g("kakek","diam","khawatir",.34,2.5,.9))
ramai(25,g("ibu","diam","senang",-.66,1.6,.9),g("anak_perempuan","diam","senang",.62,1.5,.68))
ramai(28,g("santri","listen_to","netral",-.16,1.3,.88),g("mahasiswa","listen_to","netral",.17,1.6,.88))
ramai(30,g("wanita_modern","diam","tersenyum",-.70,1.8),g("barista","diam","tersenyum",.05,2.2))
ramai(37,g("ibu","diam","tersenyum",-.70,2.6),g("ojol","diam","tersenyum",.18,3.0))
ramai(41,g("nenek","diam","senang",.02,1.7,.85),g("anak_perempuan","diam","senang",.62,1.5,.66))
ramai(43,g("pria_modern","scroll_phone","netral",-.82,2.4),g("wanita_modern","scroll_phone","netral",.02,2.8))
ramai(45,g("ibu","diam","tersenyum",-.20,1.2),g("mahasiswa","diam","tersenyum",.22,1.3),g("nenek","diam","tersenyum",-.72,1.7,.9),g("pria_modern","diam","tersenyum",.74,1.7))
ramai(46,g("mahasiswa","listen_to","netral",.0,1.6,.9),g("mahasiswi","listen_to","netral",-.62,1.9,.9))
ramai(50,g("mahasiswa","walk","tersenyum",-.55,1.5,t_offset=.3),g("ustadz","walk","tersenyum",-.02,1.8,t_offset=.55),g("pendeta","walk","tersenyum",.40,1.4,t_offset=.15))
# jarak & sudut kamera bervariasi
for i,kv in {5:dict(pitch=4.5,camz=1.2),1:dict(dist=2.0,camz=1.5,pitch=1),19:dict(dist=1.55,camz=1.62,pitch=2),23:dict(dist=3.6,camz=.85,pitch=6),42:dict(camz=1.0,pitch=3),44:dict(camz=1.9,pitch=-9),49:dict(dist=3.4,camz=.9,pitch=5),39:dict(dist=2.15,camz=1.5,pitch=0),41:dict(dist=2.3),40:dict(camz=1.0,pitch=2),46:dict(dist=2.6,camz=1.5)}.items(): S[i-1][4]["world"].update(kv)
AMB={2:"kota",5:"ramai",7:"kota",19:"malam",23:"kota",28:"room",30:"ramai",31:"kota",37:"kota",40:"kota",41:"ramai",43:"malam",44:"malam",45:"kota",46:"room",50:"kota"}
for i,a in AMB.items(): S[i-1][4]["ambience"]=a
S[49][4]["sfx"]=S[49][4].get("sfx",[])+[fx("step",at=.2+.5*k,g=.4) for k in range(5)]
# "Jiwa mereka. Harta mereka. Rumah dan gereja mereka." -> tiga gambar nyata
b16=S[15]; h16=b16[4]
S[15:16]=[(1,b16[1],"Jiwa mereka.","Satu keluarga Kristen, dari kakek sampai cucu",WS(dict(hdr="bellapais_abbey_cloister",yaw=4,ev=-1.2,tint=HANGAT,wall=12,dist=2.9,crowd=[g("anak_kuno","diam","senang",.02,-.3,.66)]),[g("warga_kuno_b","diam","tersenyum",-.30),g("ibu_kuno","diam","tersenyum",.32),g("kakek_kuno","diam","tersenyum",.02,.8,.92)],"fade","push_in",.06,ambience="kota",sfx=[fx("boom",at=.05,g=.5)])),
(1,b16[1],"Harta mereka.","Peti berisi koin",sky("fade",overlay=[{**kl("harta"),"start":1.22}],sfx=[fx("coins",at=.15,g=.9)])),
(1,b16[1],"Rumah dan gereja mereka.","Gereja batu yang tetap berdiri, jemaatnya di halaman",WS(dict(hdr="small_cathedral_02",yaw=344,ev=-.9,tint=HANGAT,wall=22,dist=4.6,camz=.9,pitch=6),[g("pendeta","menyapa","tersenyum",-.42),g("ibu_kuno","diam","tersenyum",.38,.5),g("anak_kuno","diam","senang",.62,.2,.72)],"fade","rise",.07,ambience="kota",sfx=[fx("shimmer",at=.2,g=.4)]))]
assert sum(x[0] for x in S)==len(ch)==80,(sum(x[0] for x in S),len(ch))
segs=[];wout=[];pi=0;wi=0
for k,(n,beat,t,m,sh) in enumerate(S,1):
    phr=[[]]
    for w in t.split():
        phr[-1].append(w.rstrip("|~"))
        if re.search(r"[.,!?:|]$",w): phr.append([])
    phr=[p for p in phr if p]; assert len(phr)==n,(t,n,phr)
    W=[]
    for p in phr:
        a,b=ch[pi];o=off[pi]
        for j,w in enumerate(p):
            r=raw[wi]; assert nm(r["text"])==nm(w),(r,w); wi+=1
            st=max(a,r["start"]) if j or pi==0 else a
            en=b if j==len(p)-1 else min(b,max(st+.06,raw[wi]["start"]))
            W.append(dict(word=w,start=round(st+o,3),end=round(max(en,st+.05)+o,3)))
        pi+=1
    segs.append(dict(id=f"s{k:02d}",beat=beat,text=t.replace("|","").replace("~",""),meaning=m,shot=json.loads(json.dumps(sh)))); wout.append(dict(id=f"s{k:02d}",words=W))
assert wi==len(raw)
(P/"words.json").write_text(json.dumps(wout,ensure_ascii=False,indent=1))
Q="terjemahan Indonesia dalam paket quran-json 3.1.2 (npmjs.com/package/quran-json)"
claims=[dict(claim=f"QS. {r}",type="fakta",sources=[f"Al-Qur'an {r}; {Q}"]) for r in ["Al-Mumtahanah 60:8"]]
claims+=[dict(claim=a,type="fakta",sources=[b]) for a,b in (("Nabi menjenguk anak Yahudi yang sakit","Shahih al-Bukhari 1356; https://en.tohed.com/hadith/bukhari/1356"),("Nabi berdiri ketika jenazah Yahudi lewat","Shahih al-Bukhari 1312, https://sunnah.com/bukhari:1312; Shahih Muslim 961"),("Jaminan Umar dan kisah penolakan salat di gereja (riwayat; keaslian teks diperdebatkan)","https://en.wikipedia.org/wiki/Umar%27s_Assurance; https://en.wikipedia.org/wiki/Mosque_of_Omar_(Jerusalem)"))]
proj=dict(project=dict(id="ucapan-natal",title="Selamat Natal: Antara Akidah dan Akhlak",title_card=False,format="vertical",genre="motivation",voice=dict(provider="file",file="voice.wav",words_file="words.json",prosody_drive=True),music=dict(enabled=False),sfx=dict(auto=True,volume=1.0),motion=dict(energy=.45)),research=dict(verified=True,claims=claims),segments=segs)
class D(yaml.SafeDumper): ignore_aliases=lambda *a:True
(P/"project.yaml").write_text(yaml.dump(proj,Dumper=D,allow_unicode=True,sort_keys=False,width=110))
print(len(segs),"shot; voice",round(len(v)/SR,2),"dtk")
