"""'5 Beban' v2: waktu kata terukur + 34 adegan. Pakai: build_v2.py <bambang.mp3> <words_raw.json>"""
import json,re,subprocess,sys,yaml
from pathlib import Path
P=Path(__file__).parent; src,wf=sys.argv[1:3]
nm=lambda w:"".join(c for c in w.lower() if c.isalnum())
log=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",src,"-af","silencedetect=noise=-38dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
sil=[(float(e)-float(d),float(e)) for e,d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)",log)]
ch=[];s=0.
for a,b in sil: ch.append((s,a)); s=b
# offset tiap frasa pada voice.wav (jeda antarkalimat dipanjangkan; lihat build_project.py)
G=[3,3,2,2,3,2,2,2,2,2,1,2,3,2,2,1,1,1,2,3,3,1,1,3]
SR=48000;off=[];pos=0;i=0
for k,n in enumerate(G):
    a,b=ch[i][0],ch[i+n-1][1]; p0=a-.06 if k else 0.
    off+=[pos/SR-p0]*n; pos+=int((b+.06)*SR)-int(p0*SR); i+=n
    if i<len(ch): pos+=int((max(.72,ch[i][0]-b)-.12+.06)*SR)
raw=[];tag=False
for w in json.load(open(wf))["words"]:
    if w["type"]!="word": continue
    x=w["text"]
    if x.startswith("["): tag=True
    if not tag: raw.append(w)
    if x.endswith("]"): tag=False
H="pria_modern"; ALL=["HARI ESOK","DOSA LALU","DI LUAR KUASA","HATI ORANG","HASIL"]
def c(char,action,expr,**k): return dict(char=char,action=action,expression=expr,**{"stage":"center","gestures":"none",**k})
def cam(m,a=.06,**k): return dict(move=m,amount=a,**k)
def kin(t,em,w,**k): return dict(type="kinetic",text=t,emphasis=em,at_word=w,**{"position":"top",**k})
def cap(t): return dict(type="caption",text=t,at=.1)
def ph(f,**k): return dict(type="photo",path=f"foto/{f}.jpg",**k)
def fx(t,w=None,g=1.,at=None): return {"type":t,"gain":g,**({"at_word":w} if w else {"at":at or 0})}
def E(env,shot="medium",waktu=None,cuaca=None,**k):
    d=dict(env=env,shot=shot,**k)
    if waktu: d["env_variant"]={"waktu":waktu,**({"cuaca":cuaca} if cuaca else {})}
    return d
SKY=dict(env="desert_night_camp",shot="wide",cast=[],ambience="none")          # latar cadangan di balik foto
def stage(n,w,cu,title,word,em,**k):
    b=dict(stack=ALL[n-2:] if n>1 else ALL,glow=ALL[n-1],glow_at=1.0 if n>1 else .2)
    if n>1: b["drop"]=dict(label=ALL[n-2],at=.0); b["ground"]=ALL[:n-2]
    return E("mountain_peak","wide",w,cu,cast=[c(H,"pikul_beban",em,burden=b,scale=SC,dy=DY)],camera=cam("push_in",.05),transition="dip",overlay=[dict(type="chapter",number=n,text=title,at_word=word)],**k)
SC=2.2
DY=1.25
S=[
(3,"hook","Lima beban... yang Allah| tidak pernah memintamu pikul!","Lima batu berlabel jatuh satu per satu ke pundak tokoh",E("mountain_peak","wide","malam","badai",cast=[c(H,"pikul_beban","kaget_berat",scale=SC,dy=DY,burden=dict(stack=ALL,fall_in=[.42,.66,.90,1.14,1.38]))],camera=cam("push_in",.07),transition="cut",overlay=[kin("LIMA BEBAN YANG ALLAH TIDAK PERNAH MEMINTAMU PIKUL",["LIMA","BEBAN","TIDAK","PERNAH"],"Lima",max_lines=3,size=.074)],sfx=[fx("impact","tidak",.8)])),
(2,"konteks","Pernah nggak, kamu merasa lelah...","Tokoh letih di kamarnya",E("kamar_tidur","medium","malam",cast=[c(H,"exhausted","lelah",at_word="merasa")],camera=cam("push_in",.06),transition="dip")),
(1,"konteks","padahal tidak sedang melakukan apa-apa?","Hanya duduk; jam berdetak",E("kamar_tidur","wide","malam",cast=[c(H,"duduk","lelah",scale=1.25)],camera=cam("pull_out",.06),transition="fade",sfx=[fx("clock",at=.2,g=.9),fx("clock",at=1.2,g=.9)])),
(1,"konflik","Tubuhmu diam.","Diam total",E("kamar_tidur","medium","malam",cast=[c(H,"diam","lelah")],camera=cam("drift",.03),transition="cut",ambience="none")),
(1,"konflik","Tapi pikiranmu terus berperang.","Badai pikiran meledak di sekitar kepala",E("kamar_tidur","medium","malam",cast=[c(H,"cover_ears","cemas",expression_to="panik",change_word="berperang")],camera=cam("push_in",.1,handheld=1.4),transition="cut",light={"type":"flicker","strength":.3},overlay=[dict(type="storm",at_word="Tapi",peak_word="berperang",x=.5,y=.29,r=.25,words=["TAGIHAN?","GAGAL?","MASA LALU","BESOK?","KERJAAN","SALAHKU?"])],sfx=[fx("riser",at=0,g=.6),fx("heartbeat","pikiranmu",.9),fx("impact","berperang",.7)])),
(2,"konflik","Pertama. Kecemasan tentang hari esok.","Batu HARI ESOK menyala",stage(1,"malam","badai","KECEMASAN TENTANG HARI ESOK","Pertama","cemas")),
(3,"eskalasi","Takut gagal. Takut kehilangan. Takut masa depan.","Tiga ketakutan muncul saat disebut",E("office_open","medium","malam",cast=[c(H,"look_around","takut")],camera=cam("push_in",.07),transition="fade",overlay=[dict(type="icons",position="top",items=[dict(icon="x",label="TAKUT GAGAL",at_word="gagal"),dict(icon="heart_broken",label="TAKUT KEHILANGAN",at_word="kehilangan"),dict(icon="question",label="TAKUT MASA DEPAN",at_word="masa")])],sfx=[fx("heartbeat",at=.1,g=.7),fx("heartbeat",at=1.1,g=.7),fx("heartbeat",at=2.2,g=.8)])),
(1,"bukti","Padahal Allah mengingatkan:","Mushaf terbuka di bawah langit bintang",dict(SKY,transition="fade",overlay=[ph("bintang"),dict(type="mushaf",at=.05),cap("QS. LUQMAN: 34")])),
(1,"bukti","tidak ada seorang pun yang tahu pasti apa yang akan dikerjakannya besok.","Jalan berkabut; kalender esok hanya tanda tanya",dict(SKY,transition="fade",overlay=[ph("jalan_kabut"),cap("QS. LUQMAN: 34"),dict(type="calendar",at_word="tahu",flip_word="besok",y=.2,scale=.42)],sfx=[fx("wind",at=.1,g=.8)])),
(2,"konflik","Kedua. Dosa yang sudah kamu tobati.","Batu pertama jatuh; DOSA LALU menyala",stage(2,"malam","hujan","DOSA YANG SUDAH KAMU TOBATI","Kedua","sedih")),
(1,"eskalasi","Kamu sudah berhenti.","Tokoh berhenti melangkah di gang gelap",E("kampung_gang","wide","malam",cast=[c(H,"walk","serius",scale=1.35,params={"stop_at":1.0})],camera=cam("push_in",.06),transition="fade")),
(1,"eskalasi","Tapi masih terus menghukum dirimu sendiri.","Mengurung diri dalam penjara rasa bersalah",E("prison_cell","medium",cast=[c(H,"menunduk","sedih",dx=.3,scale=.82,expression_to="menangis",change_word="menghukum")],camera=cam("push_in",.05),transition="fade",sfx=[fx("impact",at=.05,g=.5)])),
(1,"bukti","Padahal Allah menerima tobat hamba-hamba-Nya,","Tokoh menengadahkan tangan, cahaya turun",E("sacred_courtyard","wide",cast=[c(H,"berdoa_duduk","tenang",scale=1.7,dy=-.2)],camera=cam("push_in",.08),transition="fade",light={"type":"sweep","strength":.32},particles={"type":"dust"},overlay=[cap("QS. ASY-SYURA: 25")],sfx=[fx("shimmer","menerima",.8)])),
(1,"bukti","dan memaafkan kesalahan-kesalahan.","Belenggu putus di langit terbuka",dict(SKY,transition="fade",overlay=[ph("langit_ampunan"),cap("QS. ASY-SYURA: 25"),dict(type="icon",icon="chain_broken",at_word="memaafkan",scale=.42,position="center",disc=True)])),
(2,"konflik","Ketiga. Segala sesuatu di luar kemampuanmu.","DOSA LALU jatuh; DI LUAR KUASA menyala",stage(3,"malam",None,"SEGALA SESUATU DI LUAR KEMAMPUANMU","Ketiga","stres")),
(1,"eskalasi","Tidak semua orang harus kamu selamatkan.","Semua orang menuntut; tokoh memberi batas",E("office_open","wide","malam",cast=[c(H,"stop_hand","determinasi",scale=1.6,at_word="harus"),c("karyawati","beckon","khawatir",dx=-.72,scale=1.4,dy=-.12),c("pegawai_kantoran","shake_fist","kesal",dx=.72,scale=1.4,dy=-.12,t_offset=.35)],camera=cam("push_in",.06),transition="fade",overlay=[dict(type="bubbles",fade_word="selamatkan",items=[dict(text="TOLONG AKU!",x=.25,y=.25,tail=0,at=.1),dict(text="SEKARANG!",x=.75,y=.21,tail=0,at=.4),dict(text="KAMU HARUS BISA!",x=.5,y=.13,tail=0,at=.7)])])),
(2,"bukti","Allah tidak membebani seseorang, melainkan sesuai dengan kesanggupannya.","Timbangan beban menjadi seimbang",dict(SKY,transition="fade",overlay=[ph("jalan_gunung"),cap("QS. AL-BAQARAH: 286"),dict(type="balance",at_word="membebani",level_word="sesuai",left="BEBAN",right="DAYAMU",y=.25)])),
(2,"konflik","Keempat. Dan ini yang paling berat...","DI LUAR KUASA jatuh; HATI ORANG menyala",stage(4,"dini_hari",None,"DAN INI YANG PALING BERAT","Keempat","sedih")),
(1,"konflik","mengubah hati orang yang kamu cintai.","Membujuk pasangan yang berpaling",E("ruang_keluarga","medium","malam",cast=[c(H,"talk_to","penuh_harap",dx=-.27,scale=.8,gestures="key"),c("wanita_modern","menyilang","dingin",dx=.27,scale=.78)],camera=cam("push_in",.05),transition="fade",overlay=[dict(type="icon",icon="heart",at_word="hati",scale=.24,position="top")])),
(1,"klimaks","Semakin keras kamu memaksanya,","Memaksa; pasangan makin menjauh",E("ruang_keluarga","medium","malam",cast=[c(H,"argue","marah",dx=-.27,scale=.8,partner=1),c("wanita_modern","stop_hand","kesal",dx=.29,scale=.78,params={"direction":-1})],camera=cam("push_in",.09,handheld=1.5),transition="cut",sfx=[fx("riser",at=.1,g=.6)])),
(1,"klimaks","semakin dalam kamu terluka.","Ditinggal sendiri, hati retak",E("ruang_keluarga","medium","malam",cast=[c(H,"hand_on_heart","sakit_hati",expression_to="menangis",change_word="terluka")],camera=cam("pull_out",.07),transition="cut",overlay=[dict(type="icon",icon="heart_broken",at_word="terluka",scale=.28,position="top")])),
(2,"bukti","Bahkan kepada Rasulullah, Allah berfirman:","Simbolis: gurun malam & mushaf, tanpa figur",E("desert_night_camp","wide",cast=[],camera=cam("push_in",.08),transition="fade",particles={"type":"stars"},overlay=[dict(type="mushaf",at_word="Allah",y=.4),cap("QS. AL-QASHASH: 56")])),
(1,"bukti","engkau tidak dapat memberi petunjuk kepada orang yang engkau kasihi,","Simbolis: hutan berkabut tanpa arah, tanpa figur",dict(SKY,transition="fade",overlay=[ph("hutan_kabut",zoom="out"),cap("QS. AL-QASHASH: 56")],sfx=[fx("wind",at=.2,g=.9)])),
(1,"bukti","tetapi Allah memberi petunjuk kepada orang yang Dia kehendaki.","Simbolis: jalan terang menuju matahari, tanpa figur",dict(SKY,transition="fade",overlay=[ph("jalan_terang"),cap("QS. AL-QASHASH: 56")],sfx=[fx("shimmer","petunjuk",.9)])),
(1,"klimaks","Lalu mengapa kamu merasa harus mengendalikan hati manusia?","Narator memegang tali kendali",E("city_rooftop","medium","malam","badai",cast=[c("rg-main","puppeteer","tajam",speaking=True,scale=.92,dy=-.06),c(H,"diam","sedih",dx=-.2,scale=.36,dy=.03),c("wanita_modern","diam","sedih",dx=.2,scale=.36,dy=.03)],camera=cam("push_in",.09),transition="zoom",sfx=[fx("impact","kamu",.7)])),
(2,"konflik","Kelima. Hasil dari perjuanganmu.","HATI ORANG jatuh; HASIL menyala",stage(5,"dini_hari","mendung","HASIL DARI PERJUANGANMU","Kelima","lelah")),
(1,"eskalasi","Kamu sudah berusaha.","Lembur mengetik",E("office_open","medium","malam",cast=[c(H,"mengetik","fokus")],camera=cam("push_in",.05),transition="fade",sfx=[{"type":"tick","at":.15+.17*i,"gain":.45} for i in range(7)])),
(1,"eskalasi","Sudah berdoa.","Menengadahkan tangan di kamar",E("kamar_tidur","medium","dini_hari",cast=[c(H,"berdoa","tenang")],camera=cam("push_in",.04),transition="fade")),
(1,"eskalasi","Tapi hasilnya belum juga datang.","Menunggu; pasir waktu habis",E("office_open","wide","malam",cast=[c(H,"menunggu_jam","kecewa",scale=1.7,at_word="belum")],camera=cam("pull_out",.06),transition="fade",overlay=[dict(type="icon",icon="hourglass",at_word="hasilnya",scale=.24,disc=True,position="top")],sfx=[fx("clock",at=.6,g=.9)])),
(1,"bukti","Allah berfirman:","Mushaf saat fajar",dict(SKY,transition="fade",overlay=[ph("fajar"),dict(type="mushaf",at=.0),cap("QS. ALI 'IMRAN: 159")])),
(1,"bukti","apabila engkau telah membulatkan tekad,","Tokoh mengepalkan tekad",E("mountain_peak","medium","dini_hari",cast=[c(H,"tekad","determinasi",at_word="membulatkan")],camera=cam("push_in",.08),transition="fade",overlay=[cap("QS. ALI 'IMRAN: 159")])),
(1,"bukti","maka bertawakallah kepada Allah.","Danau tenang, matahari terbit",dict(SKY,transition="fade",overlay=[ph("danau_fajar"),cap("QS. ALI 'IMRAN: 159")],sfx=[fx("shimmer","bertawakallah",.9)])),
(1,"pembalikan","Kamu bukan terlalu lemah.","Batu terakhir jatuh; tokoh tegak",E("mountain_peak","wide","pagi",cast=[c(H,"lepas_beban","lelah",scale=SC,dy=DY,burden=dict(stack=["HASIL"],ground=ALL[:4],drop=dict(label="HASIL",at=.35)))],camera=cam("push_in",.05),transition="dip",overlay=[kin("KAMU BUKAN TERLALU LEMAH",["BUKAN"],"Kamu")])),
(1,"pelajaran","Kamu hanya terlalu lama memikul yang bukan tanggung jawabmu.","Menatap lima batu yang tergeletak",E("mountain_peak","wide","pagi",cast=[c(H,"look_down","tenang",scale=SC,dy=.8,burden=dict(stack=[],ground=ALL))],camera=cam("pull_out",.06),transition="cut",overlay=[kin("BUKAN TANGGUNG JAWABMU",["BUKAN"],"bukan")],sfx=[fx("impact","bukan",.6)])),
(1,"penutup","Perjuangkan bagianmu.","Melangkah ringan di pagi hari",E("kampung_gang","wide","pagi",cast=[c(H,"walk_happy","yakin",scale=1.5)],camera=cam("pan_right",.05),transition="fade")),
(2,"penutup","Sisanya... serahkan kepada Allah.","Lengan terbuka menghadap fajar",E("mountain_peak","medium","pagi",cast=[c(H,"berdoa","tenang",at_word="serahkan")],camera=cam("rise",.09),transition="fade",overlay=[kin("SERAHKAN KEPADA ALLAH",["ALLAH"],"serahkan")],sfx=[fx("shimmer","serahkan",1.)])),
]
assert sum(x[0] for x in S)==len(ch)==49,(sum(x[0] for x in S),len(ch))
segs=[];wout=[];pi=0;wi=0
for k,(n,beat,t,m,sh) in enumerate(S,1):
    toks=t.split(); W=[]; phr=[[]]
    for x in toks:
        phr[-1].append(x.rstrip("|"))
        if re.search(r"[.,!?:|]$",x): phr.append([])
    phr=[p for p in phr if p]; assert len(phr)==n,(t,n,phr)
    for p in phr:
        a,b=ch[pi];o=off[pi]
        for j,x in enumerate(p):
            r=raw[wi]; assert nm(r["text"])==nm(x),(r,x); wi+=1
            st=max(a,r["start"]) if j or pi==0 else a
            en=b if j==len(p)-1 else min(b,max(st+.06,raw[wi]["start"]))
            W.append(dict(word=x,start=round(st+o,3),end=round(max(en,st+.05)+o,3)))
        pi+=1
    segs.append(dict(id=f"s{k:02d}",beat=beat,text=t.replace("|",""),meaning=m,shot=json.loads(json.dumps(sh)))); wout.append(dict(id=f"s{k:02d}",words=W))
assert wi==len(raw)
T=[w["start"] for w in wout[6]["words"] if w["word"]=="Takut"]            # ikon ketakutan muncul di awal kata 'Takut'
for it,t in zip(segs[6]["shot"]["overlay"][0]["items"],T): it.pop("at_word"); it["at"]=round(t-T[0]+.02,3)
(P/"words.json").write_text(json.dumps(wout,ensure_ascii=False,indent=1))
Q="terjemahan Indonesia dalam paket quran-json 3.1.2 (npmjs.com/package/quran-json)"
claims=[dict(claim=f"QS. {r}",type="fakta",sources=[f"Al-Qur'an {r}; {Q}"]) for r in ["Luqman 31:34","Asy-Syura 42:25","Al-Baqarah 2:286","Al-Qashash 28:56","Ali 'Imran 3:159"]]
proj=dict(project=dict(id="lima-beban",title="5 Beban yang Allah Tidak Pernah Memintamu Pikul",title_card=False,format="vertical",genre="motivation",voice=dict(provider="file",file="voice.wav",words_file="words.json",prosody_drive=True),music=dict(enabled=False),sfx=dict(auto=True,volume=1.0),motion=dict(energy=.45)),research=dict(verified=True,claims=claims),segments=segs)
class D(yaml.SafeDumper): ignore_aliases=lambda *a:True
(P/"project.yaml").write_text(yaml.dump(proj,Dumper=D,allow_unicode=True,sort_keys=False,width=110))
print(len(segs),"shot; panjang voice",round(pos/SR,2))
