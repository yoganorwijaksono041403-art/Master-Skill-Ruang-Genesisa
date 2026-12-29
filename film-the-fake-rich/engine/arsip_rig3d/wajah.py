"""Wajah asli RUANG GENESIS (mata putih tanpa pupil, mulut putih) digambar di permukaan bola kepala 3D lalu diproyeksikan lewat kamera shot."""
import numpy as np,cv2,math
R=.205*1.004
VIS={ # huruf -> (lebar, buka, bulat)
 'a':(.92,.95,.1),'e':(1.0,.55,0),'i':(1.05,.34,0),'o':(.62,.80,1),'u':(.46,.52,1),'m':(.86,0,0),'b':(.86,0,0),'p':(.86,0,0),
 'f':(.84,.14,0),'v':(.84,.14,0),'w':(.5,.32,1),'s':(.95,.20,0),'z':(.95,.20,0),'c':(.86,.26,0),'j':(.8,.30,0),'y':(.95,.30,0),
 't':(.90,.24,0),'d':(.90,.26,0),'n':(.90,.22,0),'l':(.90,.34,0),'r':(.88,.32,0),'k':(.86,.34,0),'g':(.86,.34,0),'h':(.86,.45,0),'q':(.8,.3,0),'x':(.9,.2,0)}
EKS={ # open, slant(+ = tajam/marah, - = sedih), lengkung bawah, mulut senyum, buka lebar ekstra
 'tenang':(.62,.30,1,.10),'tajam':(.56,.52,1,-.02),'panik':(1.08,-.38,1,-.35),'gelisah':(.86,-.28,1,-.25),'sedih':(.60,-.55,1,-.45),'kaget':(1.35,-.10,1,-.1),
 'jahil':(.66,.12,1,.55),'senyum':(.58,.08,1,.45),'curiga':(.40,.35,1,-.12),'marah':(.70,.75,1,-.4),'bosan':(.36,.05,1,-.1),'angkuh':(.46,.18,1,.28),'tawa':(-1,0,1,.9),'lega':(.46,-.18,1,.22),'serius':(.60,.40,1,-.10),'datar':(.50,.12,1,-.04),'manis':(.80,.02,1,.5)}
def sph(az,el):return np.stack([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)*.985],-1)*R
def eye(sg,op,sl,gx,gy,fem=False):
    """poligon (az,el) satu mata"""
    cx=sg*.385+gx;cy=.02+gy;w=.245;t=np.linspace(-1,1,25)
    if op<0:   # mata tertawa ^
        up=np.stack([cx+t*w,cy+.10*(1-t**2)+.0*t],1);lo=np.stack([cx+t[::-1]*w*.93,cy-.062+.10*(1-t[::-1]**2)],1);return [np.concatenate([up,lo])]
    h=.172*max(op,.0)
    top=np.stack([cx+t*w,cy+h*.62*np.clip(1.12-np.abs(t)**3.2*.42,0,1)+sg*t*sl*.135*min(1,op*1.4+.2)*.62],1)
    b=t[::-1];lowr=np.stack([cx+b*w,cy-h*1.02*np.sqrt(np.clip(1-np.abs(b)**2.3,0,1))+sg*b*sl*.05*min(1,op*1.4)],1)
    lowr[:,1]=np.minimum(lowr[:,1],np.interp(lowr[:,0],top[:,0],top[:,1])-.014)
    P=[np.concatenate([top,lowr])]
    if fem:   # bulu mata
        x=cx+sg*w;y=float(top[-1 if sg>0 else 0,1])
        for k,(dx,dy) in enumerate([(.075,.075),(.090,.030)]):P.append(np.array([[x-sg*.045,y+.012-k*.02],[x+sg*dx,y+dy-k*.012],[x-sg*.0,y-.018-k*.018]]))
    return P
def mouth(w,o,rd,sm,gx,gy):
    cx=gx*.8;cy=-.43+gy*.6;W=.185*w*(1-.12*rd);t=np.linspace(-1,1,29)
    if o<.09:
        th=.019;y=cy+sm*.075*(t**2-.35);n=np.stack([cx+t*W,y+th*(1-.35*t**2)],1);b=np.stack([cx+t[::-1]*W,(y-th*(1-.35*t**2))[::-1]],1);return np.concatenate([n,b]),None
    H=.150*o;a=np.linspace(0,2*np.pi,49)[:-1];e=1.0 if rd>.5 else .84
    f=lambda W_,H_:np.stack([cx+W_*np.sign(np.cos(a))*np.abs(np.cos(a))**e,cy+H_*np.sign(np.sin(a))*np.abs(np.sin(a))**e*np.where(np.sin(a)>0,.72,1.05)+sm*.05*(np.cos(a)**2-.4)],1)
    b=.030;return f(W+.012,H+.018),f(max(.02,W-b+.006),max(.004,H-b*.55))
def proj(P3,Mh,cam):
    """cam: dict(M=dunia->kamera 4x4, f=px, cx, cy)"""
    q=np.c_[P3,np.ones(len(P3))]@np.array(Mh).T@np.array(cam['M']).T;z=-q[:,2];return np.stack([cam['cx']+cam['f']*q[:,0]/z,cam['cy']-cam['f']*q[:,1]/z],1),z
def gambar(shape,Mh,cam,st,ss=3):
    """-> (alpha putih, alpha hitam) ukuran shape, ROI"""
    H,W=shape[:2];Mh=np.array(Mh);C=(np.array(cam['M'])@Mh@np.array([0,0,0,1.]))[:3];c,z=proj(np.zeros((1,3)),Mh,cam);r=int(cam['f']*R/z[0]*1.15)+3
    x0,x1,y0,y1=[int(v) for v in(max(0,c[0,0]-r),min(W,c[0,0]+r),max(0,c[0,1]-r),min(H,c[0,1]+r))]
    if x1<=x0+2 or y1<=y0+2:return None
    A=np.zeros(((y1-y0)*ss,(x1-x0)*ss),np.uint8);B=A.copy()
    Rm=(np.array(cam['M'])@Mh)[:3,:3]
    def fill(poly,img,val=255):
        n=6;seg=np.concatenate([np.linspace(poly[i],poly[(i+1)%len(poly)],n,endpoint=False) for i in range(len(poly))]) if len(poly)<20 else poly
        p3=sph(seg[:,0],seg[:,1]);nv=(p3/R)@Rm.T;pos=p3@Rm.T+C;vis=(nv*(-pos)).sum(1)>0
        if not vis.any():return
        # titik di balik bola ditarik ke tepi siluet
        if not vis.all():
            nn=nv-pos/np.linalg.norm(pos,axis=1,keepdims=True)*0;d=pos/np.linalg.norm(pos,axis=1,keepdims=True);t=nn-(nn*d).sum(1,keepdims=True)*d;t/=np.linalg.norm(t,axis=1,keepdims=True);pos=np.where(vis[:,None],pos,C+t*R)
        q=np.stack([cam['cx']+cam['f']*pos[:,0]/-pos[:,2],cam['cy']-cam['f']*pos[:,1]/-pos[:,2]],1)
        cv2.fillPoly(img,[np.round((q-[x0,y0])*ss*16).astype(np.int32)],val,cv2.LINE_AA,4)
    gx,gy=st.get('gx',0),st.get('gy',0);bl=st.get('blink',0);op=st['open'];op=op if op<0 else op*(1-bl)
    for sg in(1,-1):
        o=op
        for P in eye(sg,max(o,.07) if o>=0 else o,st['slant']+sg*st.get('asym',0),gx,gy,st.get('fem',False)):fill(P,A)
    m=st.get('mouth',(.86,0,0));out,inn=mouth(*m,st['smile'],gx,gy);fill(out,A)
    if inn is not None:fill(inn,B)
    rs=lambda I:cv2.resize(I,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    a,b=rs(A),rs(B);return a*(1-b),b,(x0,y0,x1,y1)
