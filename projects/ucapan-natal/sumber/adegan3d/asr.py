import sherpa_onnx as so,numpy as np,subprocess,json,sys,re
d='sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12/'
P='/home/user/Master-Skill-Ruang-Genesisa/projects/ucapan-natal/voice-bambang.mp3'
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',P,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
r=so.OfflineRecognizer.from_omnilingual_asr_ctc(model=d+'model.int8.onnx',tokens=d+'tokens.txt',num_threads=4) if hasattr(so.OfflineRecognizer,'from_omnilingual_asr_ctc') else print([a for a in dir(so.OfflineRecognizer) if 'from' in a])
# potong pada hening
e=np.sqrt(np.convolve(x**2,np.ones(1600)/1600,'same'));cuts=[0]
while cuts[-1]+20*16000<len(x):
    a=cuts[-1]+10*16000;b=min(len(x),a+10*16000);cuts.append(a+int(np.argmin(e[a:b])))
cuts.append(len(x));out=[]
for a,b in zip(cuts,cuts[1:]):
    s=r.create_stream();s.accept_waveform(16000,x[a:b]);r.decode_stream(s);q=s.result
    out+= [(t,ts+a/16000) for t,ts in zip(q.tokens,q.timestamps)]
json.dump(out,open('tok.json','w'));print(''.join(t for t,_ in out)[:900]);print(len(out),out[:6])
