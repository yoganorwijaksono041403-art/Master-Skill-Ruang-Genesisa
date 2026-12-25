import json,re,numpy as np
T=json.load(open('tok.json'));raw=json.load(open('/home/user/Master-Skill-Ruang-Genesisa/projects/ucapan-natal/words_raw.json'));raw=raw.get('words',raw) if isinstance(raw,dict) else raw
A=[(c.lower(),t) for tk,t in T for c in tk if c.isalpha()]
B=[];
for i,w in enumerate(raw):
    for j,c in enumerate(re.sub(r'[^a-z]','',w['text'].lower())):B.append((c,i,j))
a=''.join(x[0] for x in A);b=''.join(x[0] for x in B);n,m=len(b),len(a)
D=np.zeros((n+1,m+1),np.int32);D[:,0]=range(n+1);D[0]=range(m+1)
for i in range(1,n+1):
    for j in range(1,m+1):D[i,j]=min(D[i-1,j]+1,D[i,j-1]+1,D[i-1,j-1]+(b[i-1]!=a[j-1]))
i,j=n,m;M={}
while i and j:
    if D[i,j]==D[i-1,j-1]+(b[i-1]!=a[j-1]):
        if b[i-1]==a[j-1]:M[i-1]=j-1
        i-=1;j-=1
    elif D[i,j]==D[i-1,j]+1:i-=1
    else:j-=1
st={};en={}
for k,(c,w,p) in enumerate(B):
    if k in M:
        if p==0:st[w]=A[M[k]][1]
        en[w]=A[M[k]][1]
print('beda huruf',D[n,m],'dari',n)
E_=np.array([(w,raw[w]['start']-st[w]) for w in st]);d=E_[:,1]*1000
print('kata',len(raw),'terukur',len(d),'bias med %.0f'%np.median(d),'|med| %.0f p90 %.0f maks %.0f'%tuple(np.percentile(abs(d-np.median(d)),[50,90,100])))
for w,x in E_[np.argsort(-abs(d-np.median(d)))][:28]:w=int(w);print(w,raw[w]['text'],'sub %.2f asr %.2f selisih %.2f'%(raw[w]['start'],st[w],x))
json.dump({str(k):[st.get(k),en.get(k)] for k in range(len(raw))},open('asrkata.json','w'))
