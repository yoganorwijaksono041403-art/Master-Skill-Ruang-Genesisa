"""Plat 3D: tiap sudut kamera dirender sekali (Cycles) + peta kedalaman -> dipakai kamera paralaks saat komposit.
python plat.py <nama,...|semua> [spp] [w]"""
import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import bpy,sys,json,math,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2
from mathutils import Vector as V
G_=(-.90,-.05);D_=(.90,-.05)
kf=('kafe',{});kt=('kafe',{'catur':True})
VIEW={ # nama:(set,opsi,lokasi,tuju,lensa,f,fokus,khusus)
'k_wide':('kafe',{},(0,-3.45,1.28),(0,.4,1.02),28,4,(0,0,1.1)),
'k_wide2':('kafe',{},(1.75,-2.9,1.45),(-.05,.35,.98),27,3.5,(0,0,1.1)),
'k_duo':('kafe',{},(0,-3.0,1.20),(0,.05,1.0),29,2.8,(0,-.05,1.1)),
'k_gen':('kafe',{},(.62,-1.95,1.24),(-.72,.02,1.06),42,2,(-.9,-.05,1.2)),
'k_genc':('kafe',{},(.30,-1.70,1.26),(-.82,-.02,1.17),56,1.8,(-.9,-.05,1.2)),
'k_dim':('kafe',{},(-.62,-1.95,1.24),(.72,.02,1.06),42,2,(.9,-.05,1.2)),
'k_dimc':('kafe',{},(-.30,-1.70,1.26),(.82,-.02,1.17),56,1.8,(.9,-.05,1.2)),
'k_ra':('kafe',{},(0,-1.75,1.24),(.02,.9,1.08),42,2.2,(0,.9,1.2)),
'k_raka':('kafe',{},(.42,-1.15,1.24),(-.36,.9,1.12),52,2,(-.4,.9,1.2)),
'k_andre':('kafe',{},(-.40,-1.15,1.24),(.40,.9,1.12),52,2,(.44,.9,1.2)),
'k_catur':('kafe',{},(-.32,-.62,1.16),(-.30,.05,.77),42,2.8,(-.30,.02,.78)),
'k_pintu0':('kafe',{'pintu':0},(-1.7,-2.2,1.30),(2.5,-.75,1.08),30,4,(2.2,-.8,1.1)),
'k_pintu1':('kafe',{'pintu':38},(-1.7,-2.2,1.30),(2.5,-.75,1.08),30,4,(2.2,-.8,1.1)),
'k_pintu2':('kafe',{'pintu':82},(-1.7,-2.2,1.30),(2.5,-.75,1.08),30,4,(2.2,-.8,1.1)),
'k_berdiri':('kafe',{},(-.9,-2.5,1.32),(.95,-.1,1.20),34,2.8,(1.0,-.3,1.3)),
'k_jendela':('kafe',{},(.35,.55,1.42),(-.25,7,.45),33,5.6,(-.2,7.2,.6)),
'k_jendg':('kafe',{},(1.05,.55,1.40),(-1.1,2.4,1.32),40,2.2,(-.9,2.2,1.4)),
'p_kafe':('kafe',{'ponsel':((.10,-.62,1.06),72,0)},(.10,-1.02,1.17),(.10,-.62,1.055),44,2.2,(.10,-.62,1.06)),
'p_meja':('kafe',{'ponsel':((.12,-.06,.761),0,-6),'catur':False},(.12,-.50,1.10),(.12,-.055,.76),44,3.2,(.12,-.06,.76)),
'p_gen':('kafe',{'ponsel':((-.42,-.60,1.06),72,8)},(-.42,-1.02,1.17),(-.42,-.60,1.055),44,2.2,(-.42,-.60,1.06)),
'x_uang':('uang',{},(.05,-.52,1.18),(.03,.0,.76),40,2.8,(.03,0,.76)),
'l_kafe':('kafe',{'fasad':1},(-3.6,13.4,1.35),(-.35,4.2,1.15),30,5,(-.6,7.5,.8)),
'l_parkir':('kafe',{'fasad':1,'ramai':True},(.2,14.6,1.5),(-.2,5,1.0),27,5.6,(0,8,.8)),
'l_m3':('kafe',{'fasad':1},(-3.7,3.75,1.05),(-1.75,6.5,.62),30,4,(-2.2,5.4,.7)),
'l_agya':('kafe',{'fasad':1,'ramai':True},(3.4,12.6,.95),(1.4,7.6,.75),32,4,(2.6,8.5,.7)),
'm_dpn':('kabin',{},(-.16,.70,1.13),(.34,-.52,.98),19,2.8,(.38,-.32,1.1)),
'm_dpnc':('kabin',{},(.02,.66,1.10),(.38,-.45,1.05),26,2.4,(.38,-.32,1.1)),
'm_smp':('kabin',{},(-.70,.12,1.12),(.44,.06,.99),18,2.8,(.38,-.32,1.1)),
'm_pov':('kabin',{'ponsel':((-.21,.70,1.045),62,8)},(-.06,.10,1.22),(-.19,.75,1.03),36,2.6,(-.21,.70,1.05)),
's_dua':('kabins',{},(0,.74,1.13),(0,-.6,.98),17,3.2,(0,-.32,1.1)),
's_dim':('kabins',{},(-.30,.60,1.12),(.40,-.42,1.02),23,2.4,(.38,-.32,1.1)),
's_cla':('kabins',{},(.26,.60,1.12),(-.40,-.42,1.02),23,2.4,(-.38,-.32,1.1)),
'p_mobil':('kabins',{'ponsel':((-.30,.22,.98),66,-6)},(-.30,-.22,1.13),(-.30,.22,.972),40,2.4,(-.30,.22,.98)),
'c_lebar':('kamar',{},(.35,-3.3,1.45),(-.25,.9,.92),25,5,(-.4,.3,1)),
'c_kasur':('kamar',{},(.75,-1.35,1.12),(-.72,.75,.88),32,2.6,(-.6,.3,1)),
'c_cermin':('kamar',{},(.55,-1.95,1.28),(-.75,-.1,1.08),31,2.8,(-.6,-.25,1.2)),
'c_cu':('kamar',{},(.40,-1.55,1.36),(-.42,.05,1.28),46,2,(-.45,-.1,1.35)),
'c_meja':('kamar',{},(1.22,.92,1.28),(1.32,1.72,.76),32,3.2,(1.3,1.66,.76)),
'p_kamar':('kamar',{'ponsel':((-.15,-.35,1.12),70,0)},(-.15,-.77,1.24),(-.15,-.35,1.112),44,2.2,(-.15,-.35,1.12)),
'n_cu':('kamarn',{},(.75,-1.25,1.10),(-.62,.45,1.00),40,2.2,(-.5,.28,1.05)),
'r_lebar':('resto',{},(0,-3.2,1.30),(0,.4,1.05),30,3.5,(0,0,1.1)),
'r_cla':('resto',{},(.60,-1.9,1.24),(-.72,.0,1.08),42,2,(-.9,0,1.2)),
'r_dim':('resto',{},(-.60,-1.9,1.24),(.72,.0,1.08),42,2,(.9,0,1.2)),
'p_resto':('resto',{'ponsel':((-.10,-.62,1.06),72,0)},(-.10,-1.02,1.17),(-.10,-.62,1.055),44,2.2,(-.10,-.62,1.06)),
'j_mewah':('jalanfoto',{},(1.6,-7.2,1.25),(.1,-.4,1.05),36,3.2,(0,-2.6,1.1)),
}
def bangun(st,o):
    import dasar,geo,set_kafe as K,set_lain as L,mobil
    geo._sp.clear();dasar._c.clear();o=dict(o);ph=o.pop('ponsel',None);pt=o.pop('pintu',None);fs=o.pop('fasad',0);pts=None
    if st=='kafe':
        K.buat(**o)
        if fs:K.fasad()
        if pt:bpy.data.objects['engsel'].rotation_euler=(0,0,math.radians(pt))
    elif st=='uang':L.sisipan('uang')
    elif st=='kabin':L.kabin()
    elif st=='kabins':L.kabin('potsdamer_platz',1.0,True)
    elif st=='kamar':L.kamar()
    elif st=='kamarn':L.kamar(True)
    elif st=='resto':L.resto()
    elif st=='jalanfoto':
        L.jalan(40);r=mobil.polos('navy-blue-luxury-sedan',5.1);r.location=(-.2,.2,0);r.rotation_euler=(0,0,math.radians(52));dasar.lampu((-3,-5,4),(0,-2,.8),420,1.5,(1,.85,.7));dasar.lampu((4,-3,3.5),(0,-1,.8),300,1,(.6,.75,1))
    if ph:
        pts=L.ponsel(*ph)
        if st.startswith('kabin') :
            c=V(ph[0]);dasar.kotak('cradle',c+V((-.045,.012,-.095)),c+V((.045,.03,.02)),geo.mat('cr','#0c0c0e',.4),.006) if ph[0][1]>.5 else None
    return pts
def main():
    sel=sys.argv[1];spp=int(sys.argv[2]) if len(sys.argv)>2 else 20;w=int(sys.argv[3]) if len(sys.argv)>3 else 1152;h=w*16//9;out=os.environ['RGPL'] if 'RGPL' in os.environ else '/home/user/w/plates'
    import dasar
    for n in (VIEW if sel=='semua' else sel.split(',')):
        d=f'{out}/{n}'
        if os.path.exists(d+'/cam.json'):continue
        t=time.time();st,o,a,b,l,f,fk=VIEW[n][:7];bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            pts=bangun(st,o);os.makedirs(d,exist_ok=True);S=bpy.context.scene;cam=dasar.kamera(a,b,l,w,h,f,fk);dasar.setel(spp);S.view_settings.exposure=.25
            S.use_nodes=False;dasar.render(d+'/plate.png',spp)
            cam.data.dof.use_dof=False;S.view_layers[0].use_pass_z=True;S.use_nodes=True;N=S.node_tree.nodes;N.clear();rl=N.new('CompositorNodeRLayers');fo=N.new('CompositorNodeOutputFile');fo.base_path=d;fo.format.file_format='OPEN_EXR';fo.format.color_depth='32';fo.file_slots[0].path='z';S.node_tree.links.new(rl.outputs['Depth'],fo.inputs[0])
            S.cycles.samples=1;S.cycles.use_denoising=False;S.cycles.max_bounces=0;S.cycles.transparent_max_bounces=12;S.render.filepath=d+'/_t.png';bpy.ops.render.render(write_still=True)
            zf=[x for x in os.listdir(d) if x.startswith('z') and x.endswith('.exr')][0];z=cv2.imread(f'{d}/{zf}',-1);z=z[...,0] if z.ndim==3 else z;np.save(d+'/depth.npy',np.clip(z,.05,400).astype(np.float32));os.remove(f'{d}/{zf}');os.remove(d+'/_t.png')
            json.dump(dict(f=l/36*h,cx=w/2,cy=h/2,w=w,h=h,wref=w,M=[list(r) for r in cam.matrix_world.inverted()],layar=pts,fokus=(cam.location-V(fk)).length),open(d+'/cam.json','w'));print('PLAT',n,round(time.time()-t,1),flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('GAGAL',n,e,flush=True)
main()
