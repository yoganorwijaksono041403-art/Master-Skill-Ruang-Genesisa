"""Render plat + kedalaman. python plat_bo.py nama,... [spp] [w] [folder]"""
import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import bpy,sys,json,time,math,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from view_bo import VIEW
from mathutils import Vector as V
def kedalaman(d,S):
    S.view_layers[0].use_pass_z=True;S.use_nodes=True;N=S.node_tree.nodes;N.clear();rl=N.new('CompositorNodeRLayers');fo=N.new('CompositorNodeOutputFile');fo.base_path=d;fo.format.file_format='OPEN_EXR';fo.format.color_depth='32';fo.file_slots[0].path='z';S.node_tree.links.new(rl.outputs['Depth'],fo.inputs[0])
    S.cycles.samples=1;S.cycles.use_denoising=False;S.cycles.max_bounces=0;S.cycles.transparent_max_bounces=12;S.render.filepath=d+'/_t.png';bpy.ops.render.render(write_still=True);zf=[x for x in os.listdir(d) if x.startswith('z') and x.endswith('.exr')][0];z=cv2.imread(f'{d}/{zf}',-1);z=z[...,0] if z.ndim==3 else z;os.remove(f'{d}/{zf}');os.remove(d+'/_t.png');return z.astype(np.float32)
def main():
    A=[a for a in sys.argv[1:]];nm=list(VIEW) if A[0]=='semua' else A[0].split(',');spp=int(A[1]) if len(A)>1 else 48;w=int(A[2]) if len(A)>2 else 1188;out=A[3] if len(A)>3 else '/home/user/w/bo/plates';h=w*16//9
    for n in nm:
        d=f'{out}/{n}'
        if os.path.exists(d+'/cam.json'):continue
        v=VIEW[n];t=time.time();os.makedirs(d,exist_ok=True)
        if v['set']=='foto':
            a=cv2.imread('/home/user/w/bo/tex/jkt.jpg');H_,W_=a.shape[:2];cw=H_*9//16;x0=int(W_*.52-cw/2);a=cv2.resize(a[:,x0:x0+cw],(w,h),interpolation=cv2.INTER_CUBIC);cv2.imwrite(d+'/plate.png',a);y=np.linspace(0,1,h)[:,None]*np.ones((1,w));z=np.where(y<.30,900,np.interp(y,[.30,.45,.7,1],[700,260,120,70])).astype(np.float32);np.save(d+'/depth.npy',z);json.dump(dict(f=28/36*h,cx=w/2,cy=h/2,w=w,h=h,wref=w,M=[[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],layar=None,fokus=200),open(d+'/cam.json','w'));print('PLAT',n,flush=True);continue
        bpy.ops.wm.read_factory_settings(use_empty=True);import set_bo as SB,dasar,geo;geo._sp.clear();dasar._c.clear();SB.LY.clear();S=bpy.context.scene
        try:
            hd=v['set']=='hdr'
            if hd:
                b=SB;w_=bpy.data.worlds.new('w');S.world=w_;w_.use_nodes=True;tt=w_.node_tree;e=tt.nodes.new('ShaderNodeTexEnvironment');p8=f"{dasar.PH}/h8/{v['h']}.hdr";e.image=bpy.data.images.load(p8 if os.path.exists(p8) else f"{dasar.PH}/hdri/{v['h']}.hdr");m=tt.nodes.new('ShaderNodeMapping');c=tt.nodes.new('ShaderNodeTexCoord');m.inputs['Rotation'].default_value[2]=math.radians((.5-v['u'])*360-90);tt.links.new(c.outputs['Generated'],m.inputs[0]);tt.links.new(m.outputs[0],e.inputs[0]);tt.links.new(e.outputs[0],tt.nodes['Background'].inputs[0]);tt.nodes['Background'].inputs[1].default_value=v['st']
                P=v['p'];i=0
                while i<len(P):
                    kw=P[i+1] if i+1<len(P) and isinstance(P[i+1],dict) else {};SB.PROP[P[i]](**kw);i+=2 if kw else 1
                J=v['jauh'];g=dasar.kotak('tanah',(-J*1.5,-9,-.012),(J*1.5,J,-.002),dasar.pbr('tnh',v['lantai'],.35,darken=.9) if v.get('lantai') else geo.mat('tnh','#8a8a88',.7),0);g.is_shadow_catcher=not v.get('lantai')
            else:
                kw={k:v[k] for k in('padam','kosong','k','hp','tv') if k in v};kw.update({'ly':v['ly']} if v.get('lyset') else {});getattr(SB,v['set'])(**kw)
            cam=dasar.kamera(v['cam'],v['to'],v['l'],w,h,v['f'],v['fk']);dasar.setel(spp);S.view_settings.exposure=v['ev'];S.use_nodes=False;S.render.image_settings.file_format='PNG'
            if hd:
                S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';S.render.filepath=d+'/_a.png';bpy.ops.render.render(write_still=True)
                S.render.film_transparent=False;S.render.image_settings.color_mode='RGB';hid=[o for o in bpy.data.objects if o.type!='CAMERA'];st={o:o.hide_render for o in hid}
                for o in hid:o.hide_render=True
                dof=cam.data.dof.use_dof;cam.data.dof.use_dof=False;S.cycles.samples=4;S.cycles.use_denoising=False;S.render.filepath=d+'/_b.png';bpy.ops.render.render(write_still=True)
                for o in hid:o.hide_render=st[o]
                a=cv2.imread(d+'/_a.png',-1).astype(np.float32)/255;b=cv2.imread(d+'/_b.png').astype(np.float32)/255;fd=max(.3,(V(v['fk'])-V(v['cam'])).length);fl=v['l']/1000;cd=fl*fl/(v['f']*(fd-fl))*(1-fd/max(v['jauh'],fd+1))/.036*h
                if cd>1:b=cv2.GaussianBlur(b,(0,0),cd*.30)
                q=a[...,:3]*a[...,3:]+b*(1-a[...,3:]);cv2.imwrite(d+'/plate.png',np.clip(q*255+.5,0,255).astype(np.uint8));os.remove(d+'/_a.png');os.remove(d+'/_b.png')
            else:S.render.image_settings.color_mode='RGB';S.render.filepath=d+'/plate.png';bpy.ops.render.render(write_still=True)
            cam.data.dof.use_dof=False
            if hd:g.is_shadow_catcher=False
            z=kedalaman(d,S);z=np.clip(z,.05,400 if not hd else max(v['jauh'],1));np.save(d+'/depth.npy',z);k=v.get('ly');pts=(SB.LY.get(k) or (list(SB.LY.values())[0] if SB.LY else None)) if (k or SB.LY) else None
            json.dump(dict(f=v['l']/36*h,cx=w/2,cy=h/2,w=w,h=h,wref=w,M=[list(r) for r in cam.matrix_world.inverted()],layar=pts,fokus=(cam.location-V(v['fk'])).length),open(d+'/cam.json','w'));print('PLAT',n,round(time.time()-t,1),flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('GAGAL',n,e,flush=True)
main()
