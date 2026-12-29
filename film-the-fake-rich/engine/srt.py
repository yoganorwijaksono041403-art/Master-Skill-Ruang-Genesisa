import film,episode as E
from waktu import B
f=lambda t:f'{int(t//3600):02d}:{int(t//60%60):02d}:{int(t%60):02d},{int(t%1*1000):03d}';n=0;o=[]
for i in B:
    for ks,tm,a,b in E.potongan(i):n+=1;o.append(f'{n}\n{f(a)} --> {f(b+.15)}\n{" ".join(ks)}\n')
open('../THE-FAKE-RICH_EP1.srt','w').write('\n'.join(o));print(n)
