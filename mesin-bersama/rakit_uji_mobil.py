import sys, glob, subprocess, os
sys.path.insert(0,'eng/RUANG-GENESIS/.claude/skills/ruang-genesis/scripts/blender')
import numpy as np, cv2; from scipy.io import wavfile; import suara_mobil as M
S=[('m3','A',2,77),('m3','B',2,56),('m3','C',12,56),('m3','D',2,65),('innova','E',2,47),('avanza','E',2,47),('agya_gr','E',2,47)]
os.makedirs('mobil/rakit',exist_ok=True); n=0; A=[]
for i,(m,s,a,b) in enumerate(S):
    y=M.suara(m,s,10+i); q=y[int(a/30*48000):int((b+1)/30*48000)].copy(); q=q[:round((b-a+1)*1600)]; f=np.minimum(1,np.minimum(np.arange(len(q))/900,(len(q)-1-np.arange(len(q)))/900))[:,None]; A.append(q*f*(1 if m=='m3' else 1.35))
    for k in range(a,b+1):
        im=cv2.imread(f'mobil/final/{m}_{s}_{k:04d}.png'); h,w=im.shape[:2]; z=1.10; cw,ch=int(w/z),int(h/z); x0=(w-cw)//2; y0=int((h-ch)*.45); im=im[y0:y0+ch,x0:x0+cw]; im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4); bl=cv2.GaussianBlur(im,(0,0),2.2); im=cv2.addWeighted(im,1.55,bl,-.55,0)
        g=np.random.default_rng(n).normal(0,1.5,(960,540)); im=np.clip(im+cv2.resize(g,(1080,1920))[...,None],0,255).astype('uint8'); cv2.imwrite(f'mobil/rakit/{n:04d}.jpg',im,[1,95]); n+=1
y=np.concatenate(A); y=y/np.abs(y).max()*.8; wavfile.write('mobil/rakit.wav',48000,(y*32767).astype('int16')); print(n,'frame',len(y)/48000)
