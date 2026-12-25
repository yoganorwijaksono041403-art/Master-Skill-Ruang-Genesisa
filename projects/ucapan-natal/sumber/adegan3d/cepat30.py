import json,sys,time,b,a,c,base
from b import *
R_=json.load(open('/tmp/claude-0/s/483400124632/scratchpad/cepat.json'));SS={**a.S,**b.S,**c.SC}
O='/tmp/claude-0/s/483400124632/scratchpad/natal3d/out30'
for n in sorted((k for k in R_ if R_[k]),key=lambda k:k!='domino'):
    F=R_[n]
    F=[k for k in F if not os.path.exists(f'{O}/{n}/{k:04d}.jpg')]
    if not F:continue
    d=SS[n][0];base.FPS=30;t=time.time()
    (getattr(c,n) if n in c.SC else getattr(b,n,None) or getattr(a,n))(d)
    s=bpy.context.scene;s.render.fps=30;s.render.resolution_x,s.render.resolution_y=576,1024;s.cycles.samples=10;s.render.use_persistent_data=False;s.cycles.max_bounces=4;s.cycles.adaptive_min_samples=6;s.cycles.adaptive_threshold=.08
    for k in F:render(n,d,[k],O)
    print('##',n,len(F),round(time.time()-t,1),flush=True)
