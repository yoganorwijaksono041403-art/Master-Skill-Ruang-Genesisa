"""Tempelkan frame asli 30 fps (gerak cepat) menggantikan frame antara hasil tebakan."""
import os,sys,subprocess,glob,tempfile,shutil
SP='/tmp/claude-0/s/483400124632/scratchpad/';K=SP+'engine/RUANG-GENESIS/projects/ucapan-natal/klip/'
for n in sys.argv[1:] or sorted(os.listdir(SP+'natal3d/out30')):
    F=sorted(glob.glob(SP+f'natal3d/out30/{n}/*.jpg'));T=tempfile.mkdtemp()
    for i,f in enumerate(F):os.symlink(f,f'{T}/a{i+1:04d}.jpg')
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',T+'/a%04d.jpg','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.7:5:5:0,noise=alls=4:allf=t','-q:v','2',T+'/b%04d.jpg'],check=True)
    c=0
    for i,f in enumerate(F):
        d=K+n+'/'+os.path.basename(f)
        if os.path.exists(d):shutil.copyfile(f'{T}/b{i+1:04d}.jpg',d);c+=1
    print('tempel',n,len(F),c)
