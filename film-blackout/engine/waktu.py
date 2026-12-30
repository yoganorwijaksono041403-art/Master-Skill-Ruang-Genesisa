"""Garis waktu global BLACKOUT, dikunci ke suara final."""
import json
from naskah import L
W='/home/user/w/bo';M=json.load(open(W+'/voice/meta.json'))
PRA={'1a':1.6,'1n':.5,'2a':.5,'2g':.5,'3a':.4,'3h':.4,'3j':.8,'4a':.4,'5a':.3,'6a':.4,'6h':1.2,'7a':8.4,'7c':1.2,'7m':1.0,'8a':1.4,'8k':.4,'9a':3.0,'9b':1.0,'9f':1.6}
B={};t=0
for id,who,show,say,spd,gap,fx in L:
    t+=PRA.get(id,0);d=M[id]['dur'];B[id]=dict(id=id,who=who,show=show,t=t,d=d,e=t+d,fx=fx,al=M[id]['al']);t+=d+gap
TOTAL=t+7.0
def _w():
    for b in B.values():
        O=[];cur=None
        for c,s in b['al']:
            if c==' ':cur=None;continue
            if cur is None:cur=[c,s];O.append(cur)
            else:cur[0]+=c
        b['w']=[(a,b['t']+(s or 0)) for a,s in O]
_w()
def T(a,o=0.0):
    if isinstance(a,(int,float)):return a+o
    if a.endswith('$'):return B[a[:-1]]['e']+o
    if ':' in a:
        i,k=a.split(':');q=[s for w,s in B[i]['w'] if w.startswith(k)]
        if not q:raise KeyError(a)
        return q[0]+o
    return B[a]['t']+o
if __name__=='__main__':print('TOTAL',TOTAL,TOTAL/60)
