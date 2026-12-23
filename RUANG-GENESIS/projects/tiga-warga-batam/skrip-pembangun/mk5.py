import yaml
from pathlib import Path
ROOT=Path('projects/tiga-warga-batam').resolve(); G=str(ROOT/'gambar')+'/'
CR={'bpbatam':'Gedung BP Batam, 2019 · Henry Yansyah, CC BY-SA','centre':'Batam, 2012 · musnahterinjak, CC BY-SA','perumahan':'Permukiman Batam, 2012 · musnahterinjak, CC BY-SA','highrise':'Batam, 2012 · panoramio, CC BY-SA','batuaji':'Batu Aji, Batam, 2011 · F. Moeladi, CC BY-SA'}
def P(f,a,b,mode='full',**k): return dict(type='arsip',path=G+f+'.jpg',mode=mode,label=CR[f],head='FOTO',warna=True,**{'from':a,'to':b},**k)
def A(ch,act,ex,x,foot=.86,h=.52,**k): return dict(char=ch,stage='center',action=act,expression=ex,at=dict(x=x,foot=foot,h=h),speaking=False,**k)
def DON(act,ex,x=.5,foot=1.205,h=.68,front=True,**k): return dict(A('rg-main-sinematik',act,ex,x,foot,h,**k),speaking=True,**({'front':True} if front else {}))
K=lambda t,w,*e,**k: dict(type='kinetic',text=t,position='upper',at_word=w,emphasis=list(e),**k)
TAG=dict(type='tag',at=0,text='ILUSTRASI')
PH=lambda f,w,sc,y,**k: dict(type='photo',items=[dict(path=G+f+'.png',at_word=w)],scale=sc,y=y,**k)
ST=lambda v,l,s,w: dict(type='stat',value=v,label=l,source=s,at_word=w,position='upper')
s_=lambda t,g=1.0,**k: dict(type=t,gain=g,**k)
def E(env,cast,mv,amt,tr,ov=(),sfx=None,w=None,c=None): return dict(env=env,shot='medium',cast=cast,camera=dict(move=mv,amount=amt),transition=tr,overlay=list(ov),**({'sfx':sfx} if sfx else {}),**({'env_variant':dict(**({'waktu':w} if w else {}),**({'cuaca':c} if c else {}))} if w or c else {}))
C,KG='courtroom','kampung_gang'
F=lambda ov,tr='cut',sfx=None,cast=(): E('don_study',list(cast),'drift',.02,tr,ov if isinstance(ov,list) else [ov],sfx)
tiga=lambda h=.6,f=.95,**k:[A('id_ibu','diam','sedih',.22,f,h*.96,**k),A('id_pria','diam','sedih',.8,f,h,**k),A('id_lansia','diam','lelah',.51,f+.03,h*1.02,**k)]
R=[
('hook','Tiga warga miskin, meminta disuntik mati.','Tiga warga berdiri di ruang sidang',E(C,tiga(.72,1.12),'push_in',.1,'cut',[K('Tiga warga miskin','tiga','tiga',size=.1),TAG],[s_('boom',1.0,at=0.0),s_('impact',.8,at_word='meminta')])),
('hook','Bukan di rumah sakit.','Ruang rawat yang kosong',E('hospital_ward',[],'pull_out',.1,'cut',[TAG],[s_('clock',.7,at=.1)],'malam')),
('hook','Tapi di ruang sidang.','Hakim di mejanya',E(C,[A('id_hakim','diam','tenang',.5,1.04,.74)],'push_in',.09,'cut',[dict(type='photo',still=True,x=.5,y=.92,scale=1.0,items=[dict(path=G+'meja.png',at=0)]),TAG],[s_('gavel',1.0,at_word='sidang')])),
('konteks','Batam, Desember 2026.','Foto Batam dari udara',F([P('perumahan',[.5,.42,.5],[.42,.5,.34]),K('Batam, Desember 2026.','batam','2026')],'dip',[s_('type',.8,at_word='desember')])),
('misteri','Mereka meminta agar hidup mereka diakhiri.','Tiga sosok kecil di ruang yang luas',E(C,tiga(.34,.84),'pull_out',.12,'dip',[TAG],[s_('heartbeat',1.0,at_word='hidup'),s_('boom',.7,at_word='diakhiri')])),
('konteks','Amri, tujuh puluh dua tahun.','Seorang lansia di gang permukiman',E(KG,[A('id_lansia','diam','lelah',.5,1.2,.9)],'push_in',.07,'fade',[TAG,K('Amri, 72 tahun','amri','72',size=.09)],None,'sore')),
('konteks','Menurut kuasa hukumnya, ia tak punya penghasilan tetap.','Lansia menunduk sendirian',E(KG,[A('id_lansia','sigh','sedih',.42,.92,.6)],'drift',.06,'cut',[TAG],None,'sore')),
('konflik','Rumahnya pun terancam digusur.','Foto asli gedung BP Batam',F(P('bpbatam',[.62,.5,.42],[.42,.45,.3]),'cut',[s_('impact',.7,at_word='digusur')])),
('konflik','Suhartini mengaku, hak-haknya sebagai warga miskin belum ia terima.','Perempuan di depan rumah saat malam',E(KG,[A('id_ibu','hand_on_heart','sedih',.55,1.02,.74)],'push_in',.07,'fade',[TAG],None,'malam')),
('konflik','Sugiono merasa, kotanya sendiri tidak menginginkannya.','Pria memandangi kota dari kejauhan',E('city_rooftop',[A('id_pria','menunduk','sedih',.36,.9,.52)],'pull_out',.09,'cut',[TAG],None,None)),
('pembalikan','Padahal, pemerintah mengatakan Indonesia semakin sejahtera.','Sang Don di depan foto kota',F(P('highrise',[.5,.4,.6],[.5,.36,.44]),'whip',[s_('whoosh',.8,at=0.0)],[DON('menyilang','tajam',foot=1.235,h=.74)])),
('eskalasi','Ekonomi tumbuh lima koma empat tujuh persen.','Angka pertumbuhan menghitung naik',F([P('centre',[.4,.4,.5],[.6,.45,.4]),ST('5,47%','Pertumbuhan ekonomi, triwulan III 2026','BPS, November 2026','ekonomi')],'cut',None,[DON('diam','tenang')])),
('eskalasi','Kemiskinan turun ke delapan koma nol tujuh persen.','Angka kemiskinan',F([P('centre',[.6,.45,.4],[.45,.42,.34]),ST('8,07%','Penduduk miskin, Maret 2026','BPS, 5 Agustus 2026','kemiskinan')],'cut',None,[DON('rub_chin','berpikir')])),
('pembalikan','Indah sekali, di atas kertas.','Grafik di selembar kertas',E('don_study',[DON('smirk','sinis')],'push_in',.05,'cut',[PH('kertas','indah',.8,.29)],[s_('slide',.8,at_word='indah')])),
('eskalasi','Batam menganggarkan lebih dari delapan ratus miliar rupiah untuk kemiskinan.','Angka anggaran di atas foto Batam',F([P('batuaji',[.5,.5,.6],[.55,.5,.42]),ST('Rp864,95 miliar','Anggaran penanganan kemiskinan Batam, 2026','Pemko Batam, September 2026','menganggarkan')],'cut')),
('misteri','Lalu, mengapa masih ada yang merasa sendirian?','Lansia sendirian di gang malam hari',E(KG,[A('id_lansia','sigh','sedih',.5,.8,.36)],'pull_out',.12,'dip',[TAG],None,'malam')),
('misteri','Lihat lebih dalam.','Close-up Sang Don',E('don_study',[DON('diam','tajam',.5,1.5,1.12,front=False)],'push_in',.1,'cut',[],[s_('riser',.6,at=0.0)])),
('klimaks','Angka kecil itu masih hampir dua puluh tiga juta manusia.','Kerumunan orang di balik angka',dict(E(KG,[],'pull_out',.1,'zoom',[ST('22,93 juta','orang hidup di bawah garis kemiskinan','BPS, Maret 2026','dua'),TAG],[s_('boom',.8,at_word='manusia')],'sore'),formation=[dict(chars=['id_lansia','id_ibu','id_pria','hidup_kecil','sine_putri'],rows=3,cols=5,action='diam',spacing=.36,scale=.78,sync=False)])),
('misteri','Dan batasnya?','Sang Don bertanya',E('don_study',[DON('tilt_curious','curiga',.5,1.3,.9,front=False)],'push_in',.07,'cut')),
('klimaks','Sekitar dua puluh dua ribu rupiah per orang, sehari.','Garis kemiskinan per hari',F([P('perumahan',[.5,.5,.6],[.5,.55,.46]),ST('Rp22.300','per orang, per hari (Rp669.235 per bulan ÷ 30)','BPS, Maret 2026; dihitung ulang','sekitar')],'cut',[s_('impact',.8,at_word='dua')],[DON('point_up','tajam',at_word='sehari')])),
('eskalasi','Sedikit di atasnya, seseorang tak lagi dihitung miskin.','Grafik garis kemiskinan',E('don_study',[DON('menjelaskan','serius')],'drift',.04,'cut',[PH('garis','sedikit',.86,.31)])),
('konflik','Tapi bagaimana jika besok ia sakit?','Pria sakit di bangsal',E('hospital_ward',[A('id_pria','duduk','lelah',.46,.95,.6)],'push_in',.08,'fade',[TAG],None,'malam')),
('konflik','Atau kehilangan pekerjaan?','Pekerja membawa kotak barangnya',E('factory_floor',[A('buruh','carry_box','sedih',.5,.95,.66)],'pull_out',.08,'cut',[TAG])),
('pelajaran','Angka tidak selalu menceritakan manusia di baliknya.','Foto permukiman, Sang Don di depan',F(P('perumahan',[.35,.5,.36],[.62,.55,.36]),'fade',None,[DON('diam','bijaksana',foot=1.235,h=.74)])),
('klimaks','Konstitusi kita menulis: fakir miskin dipelihara oleh negara.','Bunyi Pasal 34 ayat 1',F([dict(type='arsip',path=G+'pasal.png',mode='panel',head='UUD 1945',label='Pasal 34 ayat (1)',warna=True,scale=.72,y=.31,hl=[.12,.41,.88,.70],hl_word='dipelihara',**{'from':[.5,.5,1.0],'to':[.5,.45,.92]})],'dip',None,[DON('menunduk','bijaksana',foot=1.26)])),
('klimaks','Itu bukan hiasan. Itu amanat.','Sang Don menegaskan',E('don_study',[DON('menggeleng','tajam',.5,1.42,1.06,front=False)],'push_in',.1,'cut',[K('Itu amanat.','itu','amanat',size=.12)],[s_('boom',.9,at_word='amanat')])),
('konteks','Hukum melarang permintaan mereka, dan hakim belum memutuskan.','Hakim dan status perkara',E(C,[A('id_hakim','diam','serius',.5,1.12,.74)],'push_in',.06,'fade',[dict(type='photo',still=True,x=.5,y=.95,scale=1.0,items=[dict(path=G+'meja.png',at=0)]),TAG,dict(type='list',items=[dict(text='Pasal 461 KUHP: maks. 9 tahun penjara',at_word='melarang'),dict(text='Perkara 662/Pdt.P/2026/PN Btm',at_word='hakim'),dict(text='Sidang lanjutan: 29 Desember 2026',at_word='belum')],position='upper')])),
('pembalikan','Mungkin, mereka ingin didengar.','Ketiga warga menatap ke depan',E(C,tiga(.62,.98),'push_in',.1,'dip',[TAG],[s_('shimmer',.6,at_word='didengar')])),
('solusi','Mungkin, mereka hanya ingin merasakan negara hadir.','Petugas mendatangi lansia di rumahnya',E(KG,[A('id_petugas','invite','tersenyum',.27,.95,.6,params=dict(direction=1)),A('id_lansia','diam','lelah',.7,.95,.6,expression_to='terharu',change_word='hadir')],'push_in',.07,'fade',[TAG],[s_('shimmer',.6,at_word='hadir')],'sore')),
('pelajaran','Negara tidak hanya diuji ketika ekonominya tumbuh.','Sang Don di atap kota',E('city_rooftop',[DON('berkacak','tenang',.5,.96,.62,front=False)],'pan_right',.09,'whip',[],None,'pagi')),
('klimaks','Negara diuji ketika rakyatnya jatuh.','Pria berlutut di gang malam',E(KG,[A('id_pria','berlutut','sedih',.5,.9,.6)],'push_in',.1,'cut',[TAG],[s_('impact',.9,at_word='jatuh')],'malam')),
('penutup','Jadi, bagaimana sebuah negara mengukur keberhasilannya?','Sang Don bertanya ke penonton',E('don_study',[DON('talk','tajam',.5,1.2,.86,front=False)],'push_in',.08,'dip')),
('penutup','Dari megahnya pembangunan?','Foto gedung tinggi Batam',F(P('highrise',[.5,.6,.5],[.5,.3,.4]),'cut')),
('penutup','Atau dari kemampuannya memastikan rakyatnya tidak kehilangan harapan untuk hidup?','Lansia dan cucu saat senja, harapan',E(KG,[A('id_lansia','diam','lelah',.36,.97,.62,expression_to='tersenyum',change_word='harapan'),A('hidup_kecil','diam','tersenyum',.7,.95,.56,from_word='rakyatnya')],'rise',.07,'fade',[TAG,K('Harapan untuk hidup?','harapan','harapan','hidup',size=.095)],[s_('shimmer',.7,at_word='harapan')],'sore')),
]
Tx=' '.join(t for _,t,_,_ in R).split(); N=open('../../batam/naskah.txt').read().split(); assert Tx==N,[(a,b) for a,b in zip(Tx,N) if a!=b][:3]
S=lambda c,t,*s: dict(claim=c,type=t,sources=list(s))
BP='Batam Pos (2026). Terhimpit Kemiskinan dan Ancaman Kehilangan Rumah, Tiga Warga Batam Ajukan Euthanasia. https://metropolis.batampos.co.id/terhimpit-kemiskinan-dan-ancaman-kehilangan-rumah-tiga-warga-batam-ajukan-euthanasia/'
AS='Aspek.id (2026). https://aspek.id/tiga-warga-dari-kampung-aceh-di-batam-ajukan-suntik-mati-ke-pengadilan/'
BPS='BPS (5-8-2026). https://www.bps.go.id/id/pressrelease/2026/08/05/2594/persentase-penduduk-miskin-maret-2026-turun-menjadi-8-07-persen-.html'
RS=dict(verified=True,claims=[S('Tiga warga Batam mengajukan permohonan euthanasia ke PN Batam, perkara 662/Pdt.P/2026/PN Btm; belum diputus; sidang lanjutan 29-12-2026','fakta',BP,AS),
 S('Kondisi Amri, Suhartini, Sugiono (penghasilan, hak, perasaan tidak diinginkan, ancaman penggusuran)','interpretasi','Pernyataan pemohon/kuasa hukum menurut: '+BP,AS),
 S('Ekonomi tumbuh 5,47 persen, triwulan III 2026','fakta','Antara (2026). https://jatim.antaranews.com/berita/1115587/bps-catat-ekonomi-ri-tumbuh-547-persen-pada-triwulan-iii-2026'),
 S('Kemiskinan 8,07 persen = 22,93 juta orang, Maret 2026; garis kemiskinan Rp669.235 per kapita per bulan (±Rp22.300 per hari)','fakta',BPS),
 S('Anggaran penanganan kemiskinan Batam 2026: Rp864,95 miliar','fakta','Pemko Batam (30-9-2026). https://dinkes.batam.go.id/2026/09/30/penanganan-kemiskinan-berkinerja-positif-pemko-batam-terus-perkuat-perlindungan-sosial-dan-pemberdayaan-ekonomi/'),
 S('Pasal 461 UU 1/2023 (KUHP): maksimal 9 tahun','fakta','UU 1/2023. https://id.wikisource.org/wiki/Halaman:UU_1_2023.pdf/160'),
 S('Pasal 34 ayat (1) UUD 1945','fakta','https://id.wikisource.org/wiki/Halaman:Undang-Undang_Dasar_Negara_Republik_Indonesia_Tahun_1945.djvu/26'),
 S('Mungkin mereka ingin didengar / merasakan negara hadir','opini','Naskah; ditandai kata mungkin')],
 notes='Diperiksa 23-12-2026 lewat kutipan hasil pencarian (halaman sumber tidak dapat dibuka dari lingkungan ini). Tidak ditemukan tanggapan resmi Pemko/BP Batam atas permohonan.')
import sys
mus=len(sys.argv)>1
doc=dict(project=dict(id='tiga-warga-batam',title='Tiga Warga Miskin Meminta Disuntik Mati',format='vertical',genre='documentary',grade='noir',audience='Penonton umum Indonesia',end_note=['Ikuti Ruang Genesis','Butuh teman bicara? Kamu tidak sendirian.','Healing119 · telepon 119 ekstensi 8'],voice=dict(provider='file',file='voice.wav',keep_timing=True,prosody_drive=True),music=dict(enabled=True,mood='tense',bpm=60,volume=.2) if mus else dict(enabled=False),sfx=dict(auto=True,volume=1.0)),research=RS,segments=[dict(id=f's{i+1}',beat=b,text=t,meaning=m,shot=sh) for i,(b,t,m,sh) in enumerate(R)])
yaml.safe_dump(doc,open(ROOT/'project.yaml','w'),allow_unicode=True,sort_keys=False,width=1000); print(len(R),'adegan')
