import glob,re,os,sys,json
import numpy as np
from PIL import Image
from multiprocessing import Pool
src=''.join(open(f'natal3d/{p}.py').read() for p in 'ab')
def f(n):
    m=re.search(r'\b'+n+r'=\(([\d.]+),(\d+)\)',src);d,fp=(float(m[1]),int(m[2])) if m else dict(desember=(1.62,12),domino=(3.42,12))[n]
    F=sorted(glob.glob(f'natal3d/out/{n}/*.jpg'));s=[np.asarray(Image.open(x).convert('L').resize((144,256),Image.BOX),float) for x in F]
    # beda lokal (blok 16px) dinormalkan kontras; kompensasi: selisih yang tersisa setelah geser terbaik ±4px
    def e(a,b):
        best=None
        for dy in range(-3,4):
            for dx in range(-3,4):
                q=abs(a[4:-4,4:-4]-np.roll(np.roll(b,dy,0),dx,1)[4:-4,4:-4]);q=q[:240,:128].reshape(15,16,8,16).mean((1,3));best=q if best is None else np.minimum(best,q)
        return best.max()
    E=[e(a,b) for a,b in zip(s,s[1:])];K=set()
    for i,v in enumerate(E):
        if v>float(sys.argv[1]):K|=set(range(int(i/fp*30)+1,int(np.ceil((i+1)/fp*30))+2))
    N=len(glob.glob(f'engine/RUANG-GENESIS/projects/ucapan-natal/klip/{n}/*.jpg'))
    return n,sorted(k for k in K if k<=min(N,int(np.ceil(d*30))+1)),max(E),np.median(E)
if __name__=='__main__':
    R={}
    with Pool(4) as p:
        for n,K,a,b in p.imap(f,sorted(os.listdir('natal3d/out'))):
            R[n]=K;print(n,len(K),'maks %.1f med %.1f'%(a,b),K[:1],K[-1:])
    json.dump(R,open('cepat.json','w'));print(sum(map(len,R.values())))
