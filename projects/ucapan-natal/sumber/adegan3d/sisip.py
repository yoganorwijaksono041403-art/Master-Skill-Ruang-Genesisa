"""Render ulang rentang satu shot lalu sisipkan ke video jadi."""
import sys,subprocess;sys.path.insert(0,'.claude/skills/ruang-genesis/scripts')
from pathlib import Path
import render_video as R, audio_sync as A, tempfile
from common import load_yaml
from multiprocessing import Pool
sid=sys.argv[1];pf=Path('projects/ucapan-natal/project.yaml').resolve();p=load_yaml(pf);b=pf.parent/'build'
tl=A.build_voice(p,b);plan=R.build_plan(p,tl,R.mouth_envelope(b/'voice.wav'),'vertical',False)
W,H=1080,1920;plan.update(W=W,H=H,project_dir=str(pf.parent));R.apply_motion_defaults(plan,p);plan['guard_notes']=R.frame_guard(plan)
s=next(s for s in plan['shots'] if s['id']==sid);F=list(range(int(s['start']*30)-12,int(s['end']*30)+13))
if __name__=='__main__':
    print(sid,F[0],F[-1],flush=True)
    N={}
    with Pool(4,R._init,(plan,)) as q:
        for f,r in zip(F,q.imap(R.render_frame,F,chunksize=2)):N[f]=r
    d=subprocess.Popen(['ffmpeg','-v','error','-i','../../asal.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=10**8)
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','../../asal.mp4','-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-color_range','tv','-movflags','+faststart','../../baru.mp4'],stdin=subprocess.PIPE)
    i=0
    while True:
        x=d.stdout.read(W*H*3)
        if len(x)<W*H*3:break
        e.stdin.write(N.get(i,x));i+=1
    e.stdin.close();e.wait();print('frame',i,'exit',e.returncode)
