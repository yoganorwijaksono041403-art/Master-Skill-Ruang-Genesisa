"""Garis waktu global: posisi tiap baris dialog, tiap kata, tiap huruf (dikunci ke suara final)."""
import json,os,re
from naskah import L
W=os.environ.get('RGW','/home/user/w');M=json.load(open(W+'/voice/meta.json'))
PRA={'1a':7.6,'2a':7.4,'3a':3.4,'4a':8.2,'5a':3.0,'6a':3.6,'7a':1.4,'8a':2.6,'9a':2.6,'9n':2.2}   # hening/aksi sebelum baris
PASCA={'1d':1.9,'1j':4.2,'2a':.55,'2d':3.6,'2k':1.0,'3d':3.4,'4a':8.2,'4d':2.2,'6d':3.0,'7f':2.8,'7m':2.0,'8k':1.4,'9g':3.4,'9l':2.6,'9m':1.6,'9n':3.0}
B={};t=0
for id,who,show,say,spd,gap,fx in L:
    t+=PRA.get(id,0);d=M[id]['dur'];B[id]=dict(id=id,who=who,show=show,t=t,d=d,e=t+d,fx=fx,al=M[id]['al']);t+=d+PASCA.get(id,gap)
TOTAL=t
URUT=[x[0] for x in L]
def _words():
    for b in B.values():
        W_=[];cur=None
        for c,s in b['al']:
            if c==' ':cur=None;continue
            if cur is None:cur=[c,s];W_.append(cur)
            else:cur[0]+=c
        b['w']=[(a,b['t']+(s or 0)) for a,s in W_]
_words()
def T(a,o=0.0):
    """'2g' -> awal baris; '2g$' -> akhir; '2g:kartu' -> awal kata; angka -> apa adanya"""
    if isinstance(a,(int,float)):return a+o
    if a.endswith('$'):return B[a[:-1]]['e']+o
    if ':' in a:
        i,k=a.split(':');return next(s for w,s in B[i]['w'] if w.startswith(k))+o
    return B[a]['t']+o
if __name__=='__main__':
    for b in B.values():print(b['id'],b['who'],round(b['t'],2),round(b['d'],2),b['show'])
    print('TOTAL',TOTAL)
