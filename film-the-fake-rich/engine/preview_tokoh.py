"""Preview desain baru teman-teman Genesis -> ../pratinjau/"""
import film as F,layar as LY,cv2,numpy as np
from character import draw_character,foot_y
from animate import pose_at
from dataclasses import replace
from PIL import Image,ImageDraw,ImageFilter
import akting
def buat(N,judul,keluar):
    W,H=2400,1500;bg=Image.open('/home/user/w/plates/k_wide/plate.png').convert('RGB');w=bg.width;bg=bg.crop((0,int(bg.height*.30),w,int(bg.height*.30)+int(w*H/W))).resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(16));bg=Image.blend(bg,Image.new('RGB',(W,H),(14,12,12)),.38)
    d=ImageDraw.Draw(bg);d.text((W/2,78),'RUANG GENESIS',font=LY.F('c',64),fill=(232,192,108),anchor='mm');d.text((W/2,146),judul,font=LY.F('o',40),fill=(240,236,228),anchor='mm')
    for i,(c,n,r,b,e) in enumerate(N):
        x=int(W/len(N)*(i+.5));k=8.6 if c!='fr_genesis' else 9.4;p=replace(pose_at('diam',.5,3,dict(energy=0,seed=2)),expression=e,look=0,head_tilt=0,lean=0);a,(hx,hy)=draw_character(p,c,px_per_unit=k,ss=2,quality='high');y=1215
        ar=np.asarray(a,np.float32)/255;L=dict(key=(1.12,.95,.80),amb=(.62,.58,.56),rim=(1,.75,.45),dir=(-.2,.7,.65));key,amb,kd,rim=F.light_of(L);rgb=F.relight(ar[...,:3],ar[...,3],key,amb,kd,rim,.7);a=Image.fromarray((np.dstack([rgb,ar[...,3]]).clip(0,1)*255).astype(np.uint8))
        s=Image.new('RGBA',bg.size,(0,0,0,0));ImageDraw.Draw(s).ellipse((x-130,y-16,x+130,y+22),fill=(0,0,0,170));bg.paste(s.filter(ImageFilter.GaussianBlur(14)),(0,0),s.filter(ImageFilter.GaussianBlur(14)));bg.paste(a,(int(x-hx),int(y-hy-foot_y(c)*k)),a);d=ImageDraw.Draw(bg)
        d.text((x,1292),n,font=LY.F('o',46),fill=(232,192,108) if c=='fr_genesis' else (255,255,255),anchor='mm');d.text((x,1342),r,font=LY.F('b',27),fill=(255,206,104),anchor='mm')
        for j,q in enumerate(LY.bungkus(d,b,LY.F('m',23),300)):d.text((x,1384+j*32),q,font=LY.F('m',23),fill=(222,218,210),anchor='mm')
    bg.save(keluar,quality=92)
PRIA=[('pv_risky','RISKY','Slick Back','Kemeja hitam, jam emas','t_angkuh'),('pv_raka','RAKA','Two Block','Kaus putih premium, kalung perak','t_serius'),('pv_dimas','DIMAS','Comma Hair','Hoodie hitam, tali toska, kacamata','t_simak'),('fr_genesis','GENESIS','Tidak diubah','Desain ikonik asli','t_tenang'),('pv_andre','ANDRE','Textured Quiff','Kaus hitam, kalung emas','t_jahil'),('pv_riki','RIKI','Undercut','Jaket denim hitam','t_datar'),('pv_fajar','TOKOH TAMU','Messy Hair','Jaket cokelat, kacamata bulat','t_senyum')]
WANITA=[('pw_clara','CLARA','Gelombang panjang','Blazer krem, kalung emas','t_tenang'),('pw_clara_gaun','CLARA (STORY)','Gelombang + jepit mutiara','Gaun satin marun, sabuk emas','t_manis'),('pw_nadya','NADYA','Lurus, poni tirai','Jaket denim, rok plisket merah muda','t_senyum'),('pw_viola','VIOLA','Kuncir tinggi','Sweter rajut lilac, rok plisket','t_tenang'),('pw_keisha','KEISHA','Bob','Jaket kulit hitam, rok satin','t_angkuh'),('pw_salma','SALMA','Hijab pashmina','Outer cokelat susu, rok satin','t_senyum')]
if __name__=='__main__':
    buat(PRIA,'PREVIEW DESAIN TEMAN-TEMAN GENESIS','../pratinjau/preview-tokoh-baru.jpg');buat(WANITA,'PREVIEW DESAIN TOKOH PEREMPUAN','../pratinjau/preview-tokoh-perempuan.jpg')
