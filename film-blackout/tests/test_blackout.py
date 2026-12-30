import os,sys,re,json
D=os.path.dirname(os.path.abspath(__file__))+'/../engine';sys.path.insert(0,D)
import episode as E
from waktu import B,T,TOTAL
from naskah import L
N=open(D+'/../naskah-pengguna.txt',encoding='utf8').read();n=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
def test_naskah_utuh():
    t=n(N)
    for x in L:assert n(x[2]) in t,x[0]
def test_semua_baris_terpakai():
    """setiap kalimat dialog bertanda kutip di naskah ada di film"""
    f=''.join(n(x[2]) for x in L)
    for q in re.findall(r'["“]([^"”]+)["”]',N):assert n(q) in f,q
def test_tidak_tumpang_tindih():
    b=list(B.values())
    for x,y in zip(b,b[1:]):assert y['t']>=x['e']-.001,(x['id'],y['id'])
def test_shot_urut_dan_menutup():
    assert E.S[0]['t0']==0
    for a,b in zip(E.S,E.S[1:]):assert abs(a['t1']-b['t0'])<1e-6 and b['t1']-b['t0']>.5,(b['i'],b['view'])
def test_shot_maks():
    for s in E.S[:-1]:assert s['t1']-s['t0']<=8.6,(s['i'],s['view'],s['t1']-s['t0'])
def test_pembicara_terlihat():
    """dialog tatap muka: pembicara ada di bingkai pada awal kalimatnya (kecuali siaran TV, pesan, narator)"""
    for b in B.values():
        if b['who']=='NARATOR' or b['fx'] in('tv','pesan'):continue
        s=E.cari(b['t']+.2);assert E.AK.NAMA[b['who']] in [E.AK.dasar(c['ch']) for c in s['cast'] or []],(b['id'],s['view'])
def test_arah_jalan():
    for s in E.S:
        for c in s['cast'] or []:
            if c.get('jalur') and c['mode']=='jalan':
                q=c['jalur'];assert (q[-1][1]-q[0][1])*c['d']>0,(s['i'],c['ch'])
def test_plat_ada():
    for s in E.S:
        if s['view'] not in('hitam','bm'):assert (E.F.PLATES/s['view']/'cam.json').exists(),s['view']
