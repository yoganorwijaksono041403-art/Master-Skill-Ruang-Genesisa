"""Perender shot: plat penuh sekali + hanya daerah yang berubah per keadaan (10 pose/dtk), checkpoint per berkas.
pakai: python render.py <mode final|draf> <id shot,...|semua> [bagian/total]"""
import bpy,sys,os,json,math,time,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Vector as V,Matrix
MODE=sys.argv[1];SEL=sys.argv[2];PART=sys.argv[3] if len(sys.argv)>3 else '1/1'
W_='/home/user/w';RES=(720,1280) if MODE=='final' else (360,640);OUT=f'{W_}/render/{MODE}'
import gerak as G,shots as SH
from bpy_extras.object_utils import world_to_camera_view as w2c
FPS=30
GEO=('loc','yaw','hip','lean','side','twist','lh','rh','le','re','lf','rf','lgk','rgk','sit');KEP=('hy','hp','hr')
rnd=lambda v,n=4:tuple(round(x,n) for x in v) if isinstance(v,(tuple,list)) else round(v,n) if isinstance(v,(int,float)) else v
def kunci(n,p):
    a=tuple(rnd(p[k]) for k in GEO)+(json.dumps(p.get('lg')) if p['lgk']>.35 else 0,json.dumps(p.get('rg')) if p['rgk']>.35 else 0);b=() if n=='GENESIS' else tuple(round(p[k]*2)/2 for k in KEP);return a,b
def kotak_layar(pts,cam,S):
    u=[w2c(S,cam,V(q)) for q in pts];u=[q for q in u if q.z>0]
    return (min(q.x for q in u),min(q.y for q in u),max(q.x for q in u),max(q.y for q in u)) if u else None
def titik(n,p,bag):
    R=G.Rchar(p);H=G.headM(p).translation;o=[]
    r=.31 if n in('CLARA','W2','W3','TEMAN') else .26;lo=.50 if n in('CLARA','W3') else r
    for dx in(-r,r):
        for dy in(-r,r):o+=[H+V((dx,dy,.27)),H+V((dx,dy,-lo))]
    if bag!='kepala':
        for h in(p['lh'],p['rh']):
            q=R@V(h);o+=[q+V((a,b,c)) for a in(-.13,.13) for b in(-.13,.13) for c in(-.13,.13)]
        hp=p['hip'] or(.53 if p['sit'] else .965);o+=[R@V((a,b,c)) for a in(-.42,.42) for b in(-.32,.25) for c in(hp-.12,hp+.60)]
    if bag=='semua':o+=[R@V((a,b,0)) for a in(-.3,.3) for b in(-.55,.75)]
    return o
def main():
    S=bpy.context.scene;daftar=SH.daftar();sel=[s for s in daftar if SEL=='semua' or s['id'] in SEL.split(',') or any(x.endswith('*') and s['id'].startswith(x[:-1]) for x in SEL.split(','))]
    a,b=map(int,PART.split('/'));kelompok={}
    for s in sel:kelompok.setdefault(s['set'],[]).append(s)
    kerja=[s for g in kelompok.values() for s in g];kerja=kerja[a-1::b] if b>1 else kerja;kerja.sort(key=lambda s:s['set']);aktif=None
    for s in kerja:
        d=f'{OUT}/{s["id"]}';sig=hashlib.md5((json.dumps(s['sig'],default=str)+open(os.path.dirname(os.path.abspath(__file__))+'/shots.py').read()[:0]).encode()).hexdigest()
        if os.path.exists(d+'/ok') and open(d+'/ok').read()==sig:continue
        os.makedirs(d,exist_ok=True)
        if aktif!=s['set']:
            bpy.ops.wm.read_factory_settings(use_empty=True);import tokoh,dasar,set_kafe,mobil
            for m_ in(tokoh,dasar):
                for v in('_sp','_c'):
                    if hasattr(m_,v):getattr(m_,v).clear()
            ctx=SH.bangun(s['set']);aktif=s['set'];S=bpy.context.scene
        try:satu(s,ctx,d,S);open(d+'/ok','w').write(sig)
        except Exception as e:
            import traceback;traceback.print_exc();print('GAGAL',s['id'],e,flush=True)
def satu(s,ctx,d,S):
    import tokoh,dasar;t00=time.time();T=ctx['T']
    for n in s['tokoh']:
        if n not in T:T[n]=tokoh.Tokoh(n)
    A={};
    for n,(das,ks) in s['tokoh'].items():A[n]=G.Aktor(n,das,ks,s['t0'],A)
    for n,tk in T.items():
        on=n in A or n in ctx.get('tetap',())
        for o in tk.obs:o.hide_render=o.hide_viewport=not on
    if s.get('siap'):s['siap'](ctx,s)
    N=max(1,round((s['t1']-s['t0'])*FPS));st=s.get('step',3) if MODE=='final' else max(6,s.get('step',3)) if s.get('step',3)>1 else 5
    c=s['cam'];cam=dasar.kamera(c[0],c[1],c[2],*RES,*(c[3:5] if len(c)>3 else (0,None)));CD=dasar.cam_data(cam,1080,1920)
    fr=[]
    for f in range(N):
        t=s['t0']+f/FPS;P={n:G.turunan(k.pada(t)) for n,k in A.items()};fr.append(P)
    knots=sorted(set(list(range(0,N,st))+[N-1]));states=[];idx={};ks=[];base=None
    meta=dict(id=s['id'],N=N,cam=CD,knots=[],heads=[],muka=[],layar=[],ket=[])
    for f in range(N):
        t=s['t0']+f/FPS;meta['heads'].append({n:[list(map(float,r)) for r in G.headM(p)] for n,p in fr[f].items()});meta['muka'].append({n:k.muka(t) for n,k in A.items()})
        if s.get('layar'):meta['layar'].append(s['layar'](fr[f],ctx,t))
    spp0,spp1=(24,12) if MODE=='final' else (6,4);spp0=int(spp0*s.get('q',1));S.render.use_border=False;S.render.use_crop_to_border=False
    dep=bpy.context.evaluated_depsgraph_get
    for f in knots:
        P=fr[f];t=s['t0']+f/FPS;pk=s['prop'](ctx,t,P,True) if s.get('prop') else None;key=(tuple((n,)+kunci(n,P[n]) for n in P),rnd(pk[0]) if pk else None)
        k=repr(key)
        if k not in idx:
            i=len(states);idx[k]=i
            for n in P:T[n].pose(P[n])
            if s.get('prop'):s['prop'](ctx,t,P,False)
            pts=[];full=base is None or s.get('penuh')
            if not full:
                for (n,ga,gb),(m,ba,bb) in zip(key[0],base[0][0]):
                    if ga!=ba:
                        g='semua' if ga[0]!=ba[0] or ga[1]!=ba[1] or ga[10:12]!=ba[10:12] else 'atas';pts+=titik(n,P[n],g)+titik(n,base[1][n],g)
                    elif gb!=bb:pts+=titik(n,P[n],'kepala')+titik(n,base[1][n],'kepala')
                if pk and key[1]!=base[0][1]:pts+=[V(q) for q in pk[1]]+[V(q) for q in base[2]]
                bx=kotak_layar(pts,cam,S) if pts else (0,0,.01,.01)
                if bx is None or bx[2]<=0 or bx[3]<=0 or bx[0]>=1 or bx[1]>=1:bx=(0,0,.02,.02)
                x0,y0,x1,y1=max(0,bx[0]-.015),max(0,bx[1]-.012),min(1,bx[2]+.015),min(1,bx[3]+.012);full=(x1-x0)*(y1-y0)>.72
            if base is None:base=(key,P,pk[1] if pk else [])
            if full:x0,y0,x1,y1=0,0,1,1
            S.render.use_border=S.render.use_crop_to_border=not full;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,y0,y1
            fn=f'{d}/k{i:03d}.png';dasar.render(fn,spp0 if i==0 else spp1);dg=dep();oc={}
            C=cam.matrix_world.translation
            for n in P:
                if s.get('tanpa_muka') and n in s['tanpa_muka']:continue
                Mh=G.headM(P[n]);h=Mh.translation;ff=CD['f'];z=(Matrix(CD['M'])@h);
                if z.z>-.1:continue
                cx=CD['cx']+ff*z.x/-z.z;cy=CD['cy']-ff*z.y/-z.z;r=ff*.215/-z.z
                if cx+r<0 or cx-r>1080 or cy+r<0 or cy-r>1920:continue
                g=40 if MODE=='final' else 20;m=np.zeros((g,g),np.uint8);inv=cam.matrix_world.to_3x3();dist=(h-C).length
                for a in range(g):
                    for b in range(g):
                        px=cx-r+2*r*(b+.5)/g;py=cy-r+2*r*(a+.5)/g;dr=(inv@V(((px-CD['cx'])/ff,-(py-CD['cy'])/ff,-1))).normalized();o=C+dr*.05;ok=1
                        for _ in range(6):
                            hit,loc,_n,_i,ob,_m=S.ray_cast(dg,o,dr)
                            if not hit or (loc-C).length>dist-.02 and not ob.name.startswith(n):break
                            if ob.name.startswith(n+'_bola'):break
                            if any(q in ob.name for q in('kaca','tetes','lensa','gagang_','_jembatan','bokeh','Object.006_glass','glass','gelas')) or ob.hide_render:o=loc+dr*.004;continue
                            ok=0;break
                        m[a,b]=ok
                oc[n]=dict(box=[cx-r,cy-r,cx+r,cy+r],m=m.tolist())
            json.dump(dict(reg=[x0,y0,x1,y1],oc=oc),open(f'{d}/k{i:03d}.json','w'));states.append(k)
        ks.append(idx[k])
    meta['knots']=[[f,k] for f,k in zip(knots,ks)];meta['step']=st;json.dump(meta,open(d+'/meta.json','w'));print('SHOT',s['id'],N,'frame',len(states),'keadaan',round(time.time()-t00,1),'dtk',flush=True)
main()
