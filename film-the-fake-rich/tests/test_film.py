"""Uji struktur episode. jalankan: cd engine && python3 -m pytest -q ../tests"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','engine'))
import film,naskah,waktu,akting as AK,episode as E
from plat_view import VIEW,kuda
def test_naskah_utuh():
    assert len(naskah.L)==91 and set(waktu.B)=={x[0] for x in naskah.L}
def test_waktu_naik_tanpa_tumpang_tindih():
    b=list(waktu.B.values());assert all(x['e']<=y['t'] for x,y in zip(b,b[1:]))
def test_shot_menyambung():
    assert E.S[0]['t0']==0 and all(abs(a['t1']-b['t0'])<1e-9 for a,b in zip(E.S,E.S[1:])) and all(s['t1']-s['t0']>=.45 for s in E.S)
def test_shot_dialog_maks():
    for s in E.S:
        if s['view'][:2] not in('p_','hi','m_'):assert s['t1']-s['t0']<=5.6,(s['i'],s['view'])
def test_komposisi_identik_maks_dua():
    v=[s['view'] for s in E.S];assert not any(a==b==c for a,b,c in zip(v,v[1:],v[2:]))
def test_semua_sudut_terdaftar():
    khusus={'j1','j2','j3','catur','pintu','pintu2','hitam'};assert {s['view'] for s in E.S}-khusus<=set(VIEW)
def test_hanya_pembicara_yang_bergerak_bibir():
    for b in waktu.B.values():
        t=b['t']+b['d']/2;w=AK.NAMA.get(b['who'])
        for o in('genesis','dimas','raka','andre','clara'):
            if o!=w:assert AK.bibir(o,t)==(0,0)
def test_bibir_menutup_pada_mbp():
    n=ok=0
    for b in waktu.B.values():
        w=AK.NAMA.get(b['who'])
        for c,s in b['al']:
            if w and s and c in 'mbp':n+=1;ok+=AK.bibir(w,b['t']+s-.03)[0]<.12
    assert n>150 and ok/n>.9
def test_pembicara_terlihat_atau_beralasan():
    """tiap baris dialog tokoh menampilkan pembicaranya minimal sekali (kecuali suara lewat telepon/pesan)"""
    for i,b in waktu.B.items():
        if b['fx'] or b['who'] in('NARATOR','TEMAN','ANON'):continue
        w=AK.NAMA[b['who']];assert any(s['t0']<b['e'] and s['t1']>b['t'] and any(AK.dasar(c['ch'])==w for c in s['cast'] or []) for s in E.S),i
def test_bidak_tidak_melompat():
    p=[kuda(i/30) for i in range(85)];assert max(max(abs(a-b) for a,b in zip(x,y)) for x,y in zip(p,p[1:]))<.02 and p[0]==(0,0,0) and abs(p[-1][2])<1e-9
