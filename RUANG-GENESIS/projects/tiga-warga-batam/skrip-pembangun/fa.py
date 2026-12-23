import json,re,sys,wave,numpy as np
from pocketsphinx import Decoder,Config,get_model_path
W=json.load(open('projects/tiga-warga-batam/words_sync.json'))
w=wave.open('../../v16.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16)
NUM={'2026.':'dua ribu dua puluh enam'}
def g2p(s):
    s=re.sub(r'[^a-z]','',s.lower());s=s.replace('euthanasia','yutanasia')
    o=[];i=0
    M={'ng':'NG','ny':'N Y','sy':'SH','kh':'K','ai':'AY','au':'AW'}
    S=dict(a='AA',i='IY',u='UW',e='AH',o='AO',b='B',c='CH',d='D',f='F',g='G',h='HH',j='JH',k='K',l='L',m='M',n='N',p='P',q='K',r='R',s='S',t='T',v='V',w='W',x='K S',y='Y',z='Z')
    while i<len(s):
        if s[i:i+2] in M and not(s[i:i+2] in('ai','au') and i+2<len(s)): o.append(M[s[i:i+2]]);i+=2
        elif s[i:i+3]=='ngg': o.append('NG G');i+=3
        else: o.append(S[s[i]]);i+=1
    return ' '.join(o)
c=Config();c.set_string('-hmm',get_model_path('en-us/en-us'));c.set_string('-dict',None);c.set_string('-logfn','/dev/null');c.set_float('-beam',1e-80);c.set_float('-wbeam',1e-60);c.set_float('-pbeam',1e-80)
d=Decoder(c)
P=[];cur=[]
for q in W:
    cur.append(q)
    if re.search(r'[,.?!:]$',q['w']): P.append(cur);cur=[]
n=0;bad=[];D=[]
for ph in P:
    a=max(0,ph[0]['s']-.12);b=min(len(x)/16000,ph[-1]['e']+.18);tk=[]
    for j,q in enumerate(ph):
        for y in NUM.get(q['w'],q['w']).split():
            t=f"w{n}";n+=1;d.add_word(t,g2p(y),True);tk.append((t,j))
    if len(tk)==1: continue
    try:
        d.set_align_text(' '.join(t for t,_ in tk));d.start_utt();d.process_raw(x[int(a*16000):int(b*16000)].tobytes(),full_utt=True);d.end_utt()
        R={s.word.split('(')[0]:(a+s.start_frame/100,a+(s.end_frame+1)/100) for s in d.seg()}
        for j,q in enumerate(ph):
            g=[R[t] for t,k in tk if k==j]
            D.append(abs(q['s']-g[0][0]));q['s'],q['e']=round(g[0][0],3),round(g[-1][1],3)
    except Exception as e: bad.append((ph[0]['w'],str(e)[:50]))
print('frasa',len(P),'gagal',bad);D=np.array(D);print('koreksi rata2 %.3f maks %.3f dtk; >0,15 dtk: %d kata'%(D.mean(),D.max(),(D>.15).sum()))
assert all(p['s']<=q['s']+1e-6 for p,q in zip(W,W[1:]))
json.dump(W,open('projects/tiga-warga-batam/words_sync.json','w'),ensure_ascii=False)
print(' '.join(f"{q['w']}@{q['s']:.2f}" for q in W[:40]))
