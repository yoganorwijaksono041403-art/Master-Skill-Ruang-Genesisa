"""QC otomatis film jadi: flicker, frame hitam/beku, lompatan, durasi, sinkron bibir vs audio, loudness. -> qc.json"""
import subprocess,json,sys,numpy as np,cv2,soundfile as sf
import episode as E,akting as AK
from waktu import B,TOTAL
f=sys.argv[1];W,H=180,320
p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE);n=0;prev=None;mean=[];dif=[]
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H:break
    a=np.frombuffer(b,np.uint8).reshape(H,W).astype(np.float32);mean.append(a.mean());dif.append(0 if prev is None else np.abs(a-prev).mean());prev=a;n+=1
mean,dif=np.array(mean),np.array(dif);cuts={round(s['t0']*30) for s in E.S};r={}
near=lambda i,k=1:any(i+d in cuts for d in range(-k,k+1))
kil=[round(E.T(*s['o']['kilat'])*30) for s in E.S if s['o'].get('kilat')]
r['frame']=n;r['frame_diharapkan']=round(TOTAL*30)
d2=mean[2:]+mean[:-2]-2*mean[1:-1];r['flicker']=[int(i+1) for i in np.where(np.abs(d2)>6)[0] if not near(i+1,2) and not any(-3<i-k<14 for k in kil)]
r['hitam']=[int(i) for i in np.where(mean<3)[0] if i<E.S[-1]['t0']*30-1]
beku=[];c=0
for i in range(n):
    c=c+1 if dif[i]<.03 else 0
    if c==30:beku.append(int(i))
r['beku_1dtk']=beku
r['lompatan']=[int(i) for i in np.where(dif>14)[0] if not near(i) and not any(-3<i-k<14 for k in kil)]
# sinkron bibir: bukaan mulut hitung vs energi audio dialog
co=[]
for i,b in B.items():
    if b['who'] in('ANON','NARATOR','TEMAN') or b['d']<1:continue
    x,sr=sf.read(f'/home/user/w/voice/{i}.wav');m=int(sr/30);e_=np.sqrt((x[:len(x)//m*m].reshape(-1,m)**2).mean(1));w=AK.NAMA[b['who']];o=np.array([AK.bibir(w,b['t']+k/30)[0] for k in range(len(e_))]);best=max(range(-6,7),key=lambda s:np.corrcoef(np.roll(o,s)[6:-6],e_[6:-6])[0,1] if len(e_)>20 else 0);co.append((i,best,round(float(np.corrcoef(o,e_)[0,1]),2)))
r['bibir_geser_frame_median']=float(np.median([c[1] for c in co]));r['bibir_korelasi_median']=float(np.median([c[2] for c in co]))
q=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;q=q[q.rindex('Summary'):];r['loudness']=' '.join(q.split())
r['probe']=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,pix_fmt,sample_rate','-of','json',f],capture_output=True,text=True).stdout)
json.dump(r,open(sys.argv[2] if len(sys.argv)>2 else '/home/user/w/out/qc.json','w'),indent=1);print(json.dumps({k:(v if not isinstance(v,list) else (len(v),v[:20])) for k,v in r.items() if k!='probe'},indent=1))
