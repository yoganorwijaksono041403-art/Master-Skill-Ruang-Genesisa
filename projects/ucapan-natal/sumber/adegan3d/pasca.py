"""Frame antara (optical flow) -> 30 fps, lalu perbesar ke 1080x1920."""
import re,sys,subprocess,os
SP='/tmp/claude-0/s/483400124632/scratchpad/';O=SP+'engine/RUANG-GENESIS/projects/ucapan-natal/klip/'
src=''.join(open(SP+f'natal3d/{p}.py').read() for p in 'ab')
for n in sys.argv[1:]:
    m=re.search(chr(92)+'b'+n+r'=\(([\d.]+),(\d+)\)',src);f=m[2] if m else '12';os.makedirs(O+n,exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',f,'-i',SP+f'natal3d/out/{n}/%04d.jpg','-vf','tpad=stop_mode=clone:stop_duration=0.5,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale=1080:1920:flags=lanczos,unsharp=5:5:0.7:5:5:0,noise=alls=4:allf=t','-q:v','2',O+n+'/%04d.jpg'],check=True)
    print(n,f,len(os.listdir(O+n)))
