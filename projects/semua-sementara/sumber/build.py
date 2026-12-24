"""'Semua Hanyalah Sementara': voice.wav (jeda diatur) + waktu kata terukur + 38 adegan.
pakai: build.py <voice-bambang.mp3> <words_raw.json>"""
import json,re,subprocess,sys,yaml,numpy as np
from pathlib import Path
P=Path(__file__).parent; src,wf=sys.argv[1:3]; SR=48000
nm=lambda w:"".join(c for c in w.lower() if c.isalnum())
log=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",src,"-af","silencedetect=noise=-38dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
sil=[(float(e)-float(d),float(e)) for e,d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)",log)]
ch=[];s=0.
for a,b in sil: ch.append((s,a)); s=b
if len(ch)==53: ch.append((s,100.12))
# jeda minimum SEBELUM frasa ke-i (dtk); jeda lain dibiarkan asli
GAP={2:.85,13:.75,18:.72,28:.7,31:1.0,34:1.2,37:.72,42:.72,45:.72,50:.75,52:.72}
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
_w=[w for w in raw if nm(w["text"]) in ("jadi","tinggalkan")]; STOP=round(_w[-1]["start"]-_w[0]["start"]+.12,2)
S=[
(2,"hook","Semua yang ada di dunia ini... hanyalah sementara!","Kota gemerlap runtuh menjadi debu, tersisa padang tandus",E("city_rooftop","wide","malam",cast=[c("pasukan_rg","berdiri_tegak","serius",dx=-.95,scale=1.9,dy=.3),c("pasukan_rg","berdiri_tegak","serius",dx=.95,scale=1.9,dy=.3,t_offset=.7),c("rg-main","terbuka","yakin",scale=2.3,dy=.45)],camera=cam("push_in",.08),transition="cut",overlay=[crum("gurun_senja","hanyalah",1.5),kin("SEMUA YANG ADA DI DUNIA INI HANYALAH SEMENTARA",["SEMENTARA"],"Semua",max_lines=3,size=.074)],sfx=[fx("riser",at=.5,g=.6),fx("impact","sementara",1.)])),
(2,"konteks","Masalahmu, sementara.","Awan masalah di atas kepala lenyap",E("trading_room","medium",cast=[c("manipulator","wag_finger","kesal",expression_to="netral",change_word="sementara",dx=.27,scale=.8),c("trader","cover_ears","stres",dx=-.25,scale=.84,expression_to="tenang",change_word="sementara")],camera=cam("push_in",.05),transition="dip",overlay=[dis([it("problem",.5,.105,.3,"Masalahmu")],"sementara")])),
(2,"konteks","Kesedihanmu, sementara.","Hati yang patah ikut lenyap",E("kamar_tidur","medium","malam",cast=[c("anak_perempuan","comfort","sedih",dx=-.3,scale=.8),c("rg-partner-formal","menunduk","menangis",dx=.17,scale=.86,expression_to="tenang",change_word="sementara")],camera=cam("push_in",.05),transition="fade",overlay=[dis([it("heart_broken",.5,.105,.26,"Kesedihanmu")],"sementara")])),
(2,"pembalikan","Bahkan bahagiamu pun... sementara.","Hati bahagia pun menjadi debu",E("beach_sunset","medium",cast=[c("musisi","laugh","bahagia",dx=.25,scale=.95,t_offset=.4),c("anak_perempuan","laugh","bahagia",dx=-.25,scale=1.1,expression_to="sedih",change_word="sementara")],camera=cam("pull_out",.05),transition="fade",overlay=[dis([it("heart",.5,.105,.26,"bahagiamu")],"sementara")],sfx=[fx("impact","sementara",.5)])),
(4,"eskalasi","Hartamu. Jabatanmu. Popularitasmu. Kesombonganmu.","Empat kebanggaan muncul; raja dan samurai menunduk",E("throne_hall","wide",cast=[c("penguasa","bow_to","serius",dx=-.82,scale=1.35,dy=.2,params={"direction":1}),c("samurai","bow_to","serius",dx=.82,scale=1.35,dy=.2,params={"direction":-1},t_offset=.3),c("rg-main","berkacak","dominan",scale=1.75,dy=.3)],camera=cam("push_in",.09),transition="dip",overlay=[dis([it("coins",.17,.24,.25,"Hartamu"),it("chair",.39,.15,.25,"Jabatanmu"),it("phone",.62,.15,.25,"Popularitasmu"),it("crown",.84,.24,.25,"Kesombonganmu")])],sfx=[fx("impact","kesombonganmu",.7)])),
(1,"pembalikan","Tidak satu pun akan bertahan.","Semua runtuh; raja dan samurai pergi meninggalkannya",E("throne_hall","wide",cast=[c("penguasa","walk","serius",dx=-.72,scale=1.35,dy=.2,travel=-.38,params={"direction":-1,"in_place":True,"free":True}),c("samurai","walk","serius",dx=.72,scale=1.35,dy=.2,travel=.38,params={"direction":1,"in_place":True,"free":True}),c("rg-main","gasp","dominan",scale=1.75,dy=.3,at_word="akan",expression_to="kaget_berat",change_word="satu")],camera=cam("pull_out",.09),transition="cut",overlay=[dis([it("coins",.17,.24,.25,at=.0,hold=True),it("chair",.39,.15,.25,at=.0,hold=True),it("phone",.62,.15,.25,at=.0,hold=True),it("crown",.84,.24,.25,at=.0,hold=True)],"satu",1.1)],sfx=[fx("boom","satu",.55)])),
(1,"bukti","Allah berfirman:","Mushaf di bawah bimasakti",sky("dip",overlay=[ph("bimasakti"),dict(type="mushaf",at=.0),cap("QS. AR-RAHMAN: 26–27")])),
(2,"bukti","semua yang ada di bumi itu| akan binasa.","Bumi runtuh menjadi debu di angkasa",sky("fade",overlay=[ph("bimasakti",zoom="out"),dis([it("globe",.5,.37,.62,at=.0)],"binasa",1.0),cap("QS. AR-RAHMAN: 26–27")],sfx=[fx("boom","binasa",.6)])),
(2,"bukti","Dan tetap kekal Zat Tuhanmu, yang mempunyai kebesaran dan kemuliaan.","Bumi telah lenyap; langit terus berputar, tanpa figur",sky("fade",overlay=[ph("bimasakti",zoom="out"),dict(type="startrails",at=.0,y=.27,horizon=.54,grow=4.2),cap("QS. AR-RAHMAN: 26–27")],sfx=[fx("shimmer","kekal",.8)])),
(1,"konflik","Tapi kita terlalu sibuk mengejar dunia.","Tokoh berlari mengejar dunia yang selalu selangkah di depan",E("street_night_rain","wide","malam",cast=[c("hacker","run","serius",dx=-1.02,scale=1.15,dy=-.1,t_offset=.21,travel=.24,params={"in_place":True,"free":True}),c("bangsawan_eropa","run","serius",dx=.18,scale=1.1,dy=-.14,t_offset=.37,travel=.3,params={"in_place":True,"free":True}),c("rg-main","run","serius",dx=-.48,scale=1.5,travel=.27,params={"in_place":True,"free":True})],camera=cam("pan_right",.09),transition="cut",overlay=[dis([it("globe",.62,.31,.3,at=.0,drift=.085)])],sfx=[fx("step",at=.15,g=.8),fx("step",at=.45,g=.8),fx("step",at=.75,g=.8),fx("step",at=1.05,g=.8),fx("step",at=1.35,g=.8),fx("step",at=1.65,g=.8)])),
(1,"konflik","Terlalu bangga atas apa yang kita capai.","Memamerkan piala",E("elite_lounge","medium",cast=[c("intelijen","clap","bahagia",dx=-.4,scale=.66),c("rg-partner-kerja","clap","bahagia",dx=.4,scale=.66,t_offset=.35),c("rg-main","proud","yakin",scale=.8,dy=.02)],camera=cam("push_in",.05),transition="fade",overlay=[dis([it("trophy",.5,.10,.27,"bangga")])],sfx=[fx("applause",at=.1,g=.55)])),
(2,"eskalasi","Padahal lima jam lagi pun, kita tidak tahu.","Jarum melaju lima jam lalu angka lenyap",sky("fade",overlay=[ph("jalan_kabut"),dict(type="clock5",at=.05,fade_word="tidak",scale=.34,y=.33)],sfx=[fx("sting","tidak",.6)])),
(1,"eskalasi","Hari ini tertawa,","Tertawa di rumah",E("kafe_kencan","medium",cast=[c("pilot","laugh","bahagia",dx=.27,scale=.8,t_offset=.45),c("rg-partner","laugh","bahagia",dx=-.25,scale=.86)],camera=cam("push_in",.04),transition="cut")),
(1,"eskalasi","besok mungkin menangis.","Menangis sendirian di tengah hujan malam",E("taman_kota","medium","malam","hujan",cast=[c("rg-partner","menunduk","menangis")],camera=cam("push_in",.06),transition="whip")),
(1,"eskalasi","Hari ini punya segalanya,","Dikelilingi harta",E("ceo_office","wide","siang",cast=[c("manipulator","clap","bahagia",dx=-.85,scale=1.45,dy=.25),c("rg-partner-formal","clap","bahagia",dx=.85,scale=1.45,dy=.25,t_offset=.3),c("rg-main","welcome_arms","bahagia",scale=1.9,dy=.5)],sfx=[fx("applause",at=.1,g=.5)],camera=cam("push_in",.05),transition="cut",overlay=[dis([it("coins",.17,.23,.25,at=.05),it("house",.5,.14,.32,at=.2),it("car",.82,.23,.31,at=.35)])])),
(1,"eskalasi","besok mungkin kehilangan.","Semuanya lenyap, tangan kosong",E("ceo_office","wide","malam",cast=[c("rg-main","shocked","kaget_berat",scale=1.9,dy=.5,expression_to="sedih",change_word="kehilangan")],camera=cam("pull_out",.07),transition="whip",overlay=[dis([it("coins",.17,.23,.25,at=.0,hold=True),it("house",.5,.14,.32,at=.0,hold=True),it("car",.82,.23,.31,at=.0,hold=True)],"mungkin",.8)])),
(1,"eskalasi","Hari ini kuat,","Berdiri gagah di puncak",E("war_room","medium",cast=[c("swat","hormat","serius",dx=-.41,scale=.64),c("swat","hormat","serius",dx=.41,scale=.64,t_offset=.12),c("jenderal","tekad","determinasi",scale=.78,dy=.02)],camera=cam("push_in",.05),transition="cut",sfx=[fx("impact","kuat",.5)])),
(1,"eskalasi","besok mungkin butuh pertolongan.","Lemah di rumah sakit, ditopang orang lain",E("hospital_ward","medium",cast=[c("jenderal","duduk","lelah",dx=.2,scale=.85),c("dokter_bedah","pat_shoulder","tenang",dx=-.24,scale=.88)],camera=cam("push_in",.05),transition="whip",sfx=[fx("heartbeat",at=.2,g=.8),fx("heartbeat",at=1.1,g=.6)])),
(1,"misteri","Bahkan dirimu tidak tahu...","Menatap langit yang gelap",E("misty_forest","medium",cast=[c("rg-main","look_up","khawatir",scale=.84)],camera=cam("push_in",.05),transition="dip",overlay=[dict(type="calendar",at_word="Bahkan",flip_word="tidak",y=.075,scale=.3)])),
(1,"misteri","apakah besok kamu masih melihat cahaya matahari,","Matahari di atas lembah",sky("fade",overlay=[ph("matahari"),dict(type="sunfade",y=.295,fade_word="matahari")],sfx=[fx("shimmer","cahaya",.7)])),
(1,"klimaks","atau menghadap kematian.","Gundukan tanah, nisan polos, dan fedora yang tertinggal",sky("dip",overlay=[ph("makam_malam"),dict(type="grave",at=.0)],sfx=[fx("wind",at=.0,g=.55),fx("boom","kematian",.5)])),
(3,"klimaks","Satu hal yang pasti... setiap yang bernyawa| akan merasakan mati.","Lilin menyala dalam gelap, padam tepat di kata mati",sky("dip",overlay=[dict(type="candle",fade_word="mati"),cap("QS. ALI 'IMRAN: 185")],sfx=[fx("heartbeat",at=.3,g=.7),fx("heartbeat",at=1.4,g=.75),fx("heartbeat",at=2.5,g=.8),fx("heartbeat",at=3.5,g=.9)])),
(1,"klimaks","Jabatan tidak bisa menundanya.","Pejabat menahan waktu, pasir tetap jatuh",E("castle_hall","medium",cast=[c("penguasa","stop_hand","panik",scale=.84)],camera=cam("push_in",.07),transition="dip",overlay=[dict(type="icon",icon="hourglass",at_word="Jabatan",scale=.25,position="top",disc=True)],sfx=[fx("impact",at=.05,g=.7),fx("clock",at=.5,g=.8)])),
(1,"klimaks","Kekayaan tidak bisa menyuapnya.","Harta yang disodorkan menjadi debu",E("bank_vault","medium",cast=[c("rg-main","memberi","khawatir",dx=-.12,scale=.86)],camera=cam("push_in",.07),transition="cut",overlay=[dis([it("coins",.79,.385,.3,"Kekayaan")],"tidak",.9)],sfx=[fx("impact",at=.05,g=.7)])),
(1,"klimaks","Kecerdasan tidak bisa menebak kapan ia datang.","Ilmuwan dikepung hitungan yang tak terjawab",E("elite_library","medium",cast=[c("akademisi","rub_chin","bingung")],camera=cam("push_in",.08),transition="cut",overlay=[dict(type="storm",at_word="Kecerdasan",peak_word="kapan",x=.5,y=.36,r=.25,words=["23:59?","2031?","07:15?","JUMAT?","2058?","SUBUH?"])],sfx=[fx("impact",at=.05,g=.7),fx("sting","kapan",.6)])),
(1,"pelajaran","Maka jangan sombong saat di atas.","Di puncak gedung, kepala tertunduk rendah hati",E("city_rooftop","medium","pagi",cast=[c("petugas_kebersihan","sweep","netral",dx=.3,scale=.84),c("rg-main","tip_hat","dominan",dx=-.25,scale=.88,at_word="sombong",expression_to="tenang",change_word="sombong")],camera=cam("rise",.07),transition="dip")),
(1,"pelajaran","Jangan putus asa saat di bawah.","Terpuruk, lalu cahaya turun dan ia bangkit",E("construction_site","wide","sore",cast=[c("pemadam_kebakaran","comfort","tenang",dx=-.6,scale=1.6),c("buruh","bangkit_pelan","sedih",dx=.35,scale=1.6,expression_to="tenang",change_word="bawah")],camera=cam("push_in",.06),transition="fade",light={"type":"sweep","strength":.45},particles={"type":"dust"},sfx=[fx("shimmer","bawah",.6)])),
(1,"pelajaran","Jangan lupa bersyukur saat bahagia.","Keluarga berkumpul, menengadahkan tangan",E("ruang_keluarga","medium","siang",cast=[c("ayah","berdoa","bahagia",dx=-.34,scale=.74),c("ibu","berdoa","bahagia",dx=.34,scale=.72,t_offset=.9),c("anak_laki","berdoa","bahagia",dx=0,scale=.72,t_offset=.3)],camera=cam("push_in",.04),transition="fade",sfx=[fx("shimmer","bersyukur",.8)])),
(2,"pembalikan","Sebab dunia hanya tempat singgah. Bukan tempat tinggal.","Musafir berkoper di perkemahan; perkemahannya runtuh menjadi debu",E("desert_night_camp","wide",cast=[c("ilmuwan_klasik","bersila","tenang",dx=-.85,scale=1.4,dy=.1),c("sultan","bersila","tenang",dx=.95,scale=1.35,dy=.1),c("pedagang_kafilah","carry_lantern","tenang",scale=1.8,dy=.25)],camera=cam("push_in",.07),transition="fade",overlay=[crum("gurun_senja","Bukan",1.1)],sfx=[fx("wind",at=.1,g=.6),fx("boom","Bukan",.6)])),
(1,"bukti","Allah mengingatkan:","Mushaf saat fajar",sky("fade",overlay=[ph("fajar_pohon"),dict(type="mushaf",at=.0),cap("QS. AL-A'LA: 17")])),
(2,"bukti","kehidupan akhirat itu lebih baik, dan lebih kekal.","Danau tenang, cahaya fajar",sky("fade",overlay=[ph("danau_fajar"),dict(type="birds",y=.25),cap("QS. AL-A'LA: 17")],sfx=[fx("shimmer","kekal",.9)])),
(2,"pembalikan","Jadi jangan habiskan hidupmu, mengejar yang pasti kamu tinggalkan.","Dunia yang dikejar runtuh; ia berhenti berlari",E("street_night_rain","wide","malam",cast=[c("rg-main","run","serius",scale=1.7,dx=-.5,params={"speed":13,"stop_at":STOP},expression_to="sedih",change_word="tinggalkan")],camera=cam("push_in",.07),transition="dip",overlay=[dis([it("globe",.62,.25,.32,at=.0,drift=.045)],"pasti",1.1)],sfx=[fx("step",at=round(.15+.32*q,2),g=.75) for q in range(int((STOP-.1)/.32))])),
(1,"solusi","Perbaiki dirimu.","Berdoa di pelataran",E("sacred_courtyard","wide",cast=[c("ustadz","berdoa_duduk","tenang",dx=-.85,scale=1.35,dy=-.35),c("santri","berdoa_duduk","tenang",dx=.85,scale=1.35,dy=-.35,t_offset=.4),c("rg-main-nohat","berdoa_duduk_terbuka","tenang",scale=1.7,dy=-.2)],camera=cam("push_in",.06),transition="fade",light={"type":"sweep","strength":.3})),
(1,"solusi","Jaga hatimu.","Tangan di dada",E("islamic_library","medium",cast=[c("rg-partner-formal","hand_on_heart","tenang")],camera=cam("push_in",.05),transition="fade",overlay=[dict(type="icon",icon="heart",at_word="hatimu",scale=.22,position="top")])),
(1,"solusi","Perbanyak kebaikanmu.","Memberi bantuan kepada kakek di gang",E("kampung_gang","medium","pagi",cast=[c("rg-main-nohat","give_item","bahagia",dx=-.3,partner=1,scale=.82),c("kakek","receive_item","bahagia",dx=.3,scale=.8,partner=0)],camera=cam("push_in",.05),transition="fade",sfx=[fx("shimmer","kebaikanmu",.7)])),
(2,"klimaks","Karena yang menentukan akhirmu, bukan seberapa banyak milikmu.","Timbangan: amal lebih berat daripada harta",sky("dip",overlay=[ph("gurun_senja"),dict(type="balance",at_word="menentukan",level_word="bukan",left="HARTA",right="AMAL",final=-13,y=.27)],sfx=[fx("boom","bukan",.7)])),
(1,"penutup","Tapi bagaimana kamu menjalani hidup...","Melangkah ringan di pagi hari",E("kampung_gang","wide","pagi",cast=[c("musisi","wave","bahagia",dx=-1.0,scale=1.25),c("rg-main-nohat","walk_happy","tenang",scale=1.5)],camera=cam("push_in",.05),transition="fade")),
(1,"penutup","yang Allah titipkan kepadamu.","Menengadah syukur menghadap fajar",E("mountain_peak","medium","pagi",cast=[c("ibu","berdoa","tenang",dx=-.4,scale=.8),c("santri","berdoa","tenang",dx=.4,scale=.82,t_offset=.3),c("rg-main-nohat","berdoa_terbuka","tenang",scale=.96,dy=.03)],camera=cam("rise",.08),transition="fade",overlay=[kin("YANG ALLAH TITIPKAN KEPADAMU",["ALLAH"],"yang")],sfx=[fx("shimmer","Allah",1.)])),
]
assert sum(x[0] for x in S)==len(ch)==54,(sum(x[0] for x in S),len(ch))
segs=[];wout=[];pi=0;wi=0
for k,(n,beat,t,m,sh) in enumerate(S,1):
    phr=[[]]
    for w in t.split():
        phr[-1].append(w.rstrip("|"))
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
    segs.append(dict(id=f"s{k:02d}",beat=beat,text=t.replace("|",""),meaning=m,shot=json.loads(json.dumps(sh)))); wout.append(dict(id=f"s{k:02d}",words=W))
assert wi==len(raw)
(P/"words.json").write_text(json.dumps(wout,ensure_ascii=False,indent=1))
Q="terjemahan Indonesia dalam paket quran-json 3.1.2 (npmjs.com/package/quran-json)"
claims=[dict(claim=f"QS. {r}",type="fakta",sources=[f"Al-Qur'an {r}; {Q}"]) for r in ["Ar-Rahman 55:26-27","Ali 'Imran 3:185","Al-A'la 87:17"]]
proj=dict(project=dict(id="semua-sementara",title="Semua yang Ada di Dunia Ini Hanyalah Sementara",title_card=False,format="vertical",genre="motivation",voice=dict(provider="file",file="voice.wav",words_file="words.json",prosody_drive=True),music=dict(enabled=False),sfx=dict(auto=True,volume=1.0),motion=dict(energy=.45)),research=dict(verified=True,claims=claims),segments=segs)
class D(yaml.SafeDumper): ignore_aliases=lambda *a:True
(P/"project.yaml").write_text(yaml.dump(proj,Dumper=D,allow_unicode=True,sort_keys=False,width=110))
print(len(segs),"shot; voice",round(len(v)/SR,2),"dtk")
