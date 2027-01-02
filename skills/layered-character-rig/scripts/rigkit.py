"""Helpers for a per-character build script. Coordinates are pixels of the full drawing unless noted.

    k=Kit('base.png')                                  reads reg.json if present
    k.landmarks('pack',[(73,8),..],[(306,78),..])      3+ matching points, piece px to drawing px
    vis=k.regions({'torso':[poly,..],'armL':[poly,..]},exclude=hair)   who owns each visible pixel
    k.parts['torso']=k.fit('torso',vis['torso'])       one complete painting, bent to match the drawing
    k.trim('armL',covers=vis['hairBack']|vis['pack'],own=vis['armL'])
    k.parts.update(k.face('face','faceShut',eyes=[..],..));  k.export(order,'site')
"""
import json,os,cv2,numpy as np
from scipy.interpolate import splprep,splev
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
INK=(26,22,24)
def curve(p,n=80):
    """smooth line through the points"""
    t,_=splprep(np.float32(p).T,s=0,k=min(3,len(p)-1));return [tuple(v) for v in np.array(splev(np.linspace(0,1,n),t)).T]
def grey(o,bg=128):a=o[...,3:]/255.;return cv2.cvtColor((o[...,:3]*a+bg*(1-a)).astype(np.uint8),cv2.COLOR_BGR2GRAY)
def biggest(m):n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8));return l==1+np.argmax(st[1:,4]) if n>1 else m.astype(bool)
class Kit:
    def __init__(s,base,z=1.5):
        s.base=cv2.imread(base,-1);s.H,s.W=s.base.shape[:2];s.z=z;s.parts={};s.solid=s.base[...,3]>40
        s.M={k:np.float64(v) for k,v in json.load(open('reg.json')).items()} if os.path.exists('reg.json') else {}
    def piece(s,k):
        """4x upscaled piece with a crisp edge; image models leave a soft dark fringe"""
        p=cv2.imread(f'u_{k}.png',-1)
        if p is None:raise SystemExit(f'u_{k}.png missing: run upscale.py p_{k}.png')
        p[...,3]=((p[...,3].astype(np.float32)-95)*2.6).clip(0,255).astype(np.uint8);return p
    def landmarks(s,k,src,dst):s.M[k]=np.linalg.lstsq(np.c_[np.float32(src),np.ones(len(src))],np.float32(dst),rcond=None)[0].T
    def mask(s,*polys,size=None,scale=1):
        h,w=size or (s.H,s.W);m=np.zeros((h,w),np.uint8);[cv2.fillPoly(m,[np.int32(np.float32(p)*scale)],1) for p in polys];return m.astype(bool)
    def regions(s,seeds,exclude=None):
        """Watershed from rough polygons drawn well inside each part; borders settle on the ink lines."""
        from skimage.segmentation import watershed
        free=s.solid if exclude is None else s.solid&~exclude;L=cv2.cvtColor(s.base[...,:3],cv2.COLOR_BGR2LAB)[...,0];S=np.zeros((s.H,s.W),np.int32)
        for i,ps in enumerate(seeds.values(),1):S[s.mask(*ps)&free]=i
        l=watershed(G(255-L,1.2),S,mask=free);return {k:cv2.morphologyEx((l==i).astype(np.uint8),cv2.MORPH_OPEN,E(7)).astype(bool) for i,k in enumerate(seeds,1)}
    def render(s,k,z=None,flow=None,img=None,warp=None):
        """Draw a piece at its place. warp(x,y) returns where to read from: use it to tuck or squeeze a piece."""
        z=z or s.z;p=(s.piece(k) if img is None else img).astype(np.float32);p[...,:3]*=p[...,3:]/255
        m=np.float64(s.M[k]).copy();m[:,:2]/=4;sc=np.sqrt(abs(np.linalg.det(m[:,:2])))*z
        if sc<.9:p=G(p,.42/sc)
        h,w=int(s.H*z),int(s.W*z);y,x=np.mgrid[0:h,0:w].astype(np.float32);x/=z;y/=z
        if flow is not None:f=cv2.resize(flow,(w,h));x,y=x+f[...,0],y+f[...,1]
        if warp:x,y=warp(x,y)
        i=cv2.invertAffineTransform(m).astype(np.float32);q=cv2.remap(p,(i[0,0]*x+i[0,1]*y+i[0,2]).astype(np.float32),(i[1,0]*x+i[1,1]*y+i[1,2]).astype(np.float32),cv2.INTER_CUBIC,borderValue=0).clip(0,255)
        a=q[...,3:];q[...,:3]=np.where(a>0,q[...,:3]*255/np.maximum(a,1),0).clip(0,255);return q.astype(np.uint8)
    def fit(s,k,own,rounds=5):
        """Bend the whole painting until its visible area matches the drawing; hidden areas follow smoothly."""
        d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(1);d.setPatchSize(12);d.setPatchStride(4)
        v=cv2.erode(own.astype(np.uint8),E(7)).astype(np.float32);F=np.zeros((s.H,s.W,2),np.float32);bg=grey(s.base);yy,xx=np.mgrid[0:s.H,0:s.W].astype(np.float32)
        for r in range(rounds):
            c=grey(s.render(k,1,F));b=[14,9,6,4,3][r];f=d.calc(G(np.where(own,bg,c).astype(np.uint8),b/3),G(c,b/3),None);wt=v*(np.abs(f).max(2)<45)
            avg=lambda q:(np.dstack([G(f[...,i]*wt,q) for i in(0,1)]),G(wt,q)[...,None]);a1,w1=avg([60,40,28,20,16][r]);a2,w2=avg(160)
            m=np.clip(w1*4,0,1);e=a1/np.maximum(w1,1e-3)*m+a2/np.maximum(w2,1e-3)*(1-m);F=cv2.remap(F,xx+e[...,0].astype(np.float32),yy+e[...,1].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)+e.astype(np.float32)
        err=np.abs(G(grey(s.render(k,1,F)),2).astype(int)-G(bg,2))[own].mean();print(f'{k}: mismatch {err:.1f} (under 10 is good), largest bend {np.abs(F).max():.0f}px');np.abs(F).max()>80 and print('  big bend: the visible area probably includes hair or another part in front, or the piece needs landmarks');return s.render(k,None,F)
    def trim(s,k,covers,own):
        """Remove whatever would cover something the drawing shows, then ink edges that were cut through paint."""
        o=s.parts[k];bad=(covers|~s.solid)&~own;bad[int(s.H*.97):]=False;bad=cv2.morphologyEx(cv2.erode(bad.astype(np.uint8),E(5)),cv2.MORPH_OPEN,E(5))
        b=G(cv2.resize(bad.astype(np.float32),(o.shape[1],o.shape[0])),2.2);o=o.copy();o[...,3]=(o[...,3]*(1-((b-.4)*5).clip(0,1))).astype(np.uint8)
        m=biggest(o[...,3]>128).astype(np.uint8);o[(m==0)&~cv2.dilate(m,E(5)).astype(bool)]=0
        big=cv2.copyMakeBorder(m,20,20,20,20,cv2.BORDER_REPLICATE);rim=lambda q:(big&~cv2.erode(big,E(q)))[20:-20,20:-20]
        near=cv2.dilate(((o[...,:3].max(2)<82)&(rim(15)>0)).astype(np.uint8),E(11));line=cv2.dilate(((rim(5)>0)&(near==0)).astype(np.uint8),E(13))&rim(11)
        w=G(line.astype(np.float32),1.1)[...,None].clip(0,1);o[...,:3]=(o[...,:3]*(1-w)+np.array(INK)*w).astype(np.uint8);s.parts[k]=o
    # hand touch-ups on a finished part, in drawing coordinates
    def _p(s,p):return np.int32([(x*s.z*8,y*s.z*8) for x,y in p])
    def area(s,p):m=np.zeros((int(s.H*s.z),int(s.W*s.z)),np.uint8);cv2.fillPoly(m,[s._p(p)],255,cv2.LINE_AA,3);return m
    def erase(s,k,p):o=s.parts[k];o[...,3]=np.minimum(o[...,3],255-s.area(p))
    def stroke(s,k,p,w=4):cv2.polylines(s.parts[k],[s._p(p)],False,(*INK,255),max(1,round(w*s.z)),cv2.LINE_AA,3)
    def paint(s,k,p,bgr):
        if k not in s.parts:s.parts[k]=np.zeros((int(s.H*s.z),int(s.W*s.z),4),np.uint8)
        cv2.fillPoly(s.parts[k],[s._p(p)],(*map(int,bgr),255),cv2.LINE_AA,3)
    def face(s,opened,shut,eyes,mouth,iris_top=(38,112,160),iris_low=(48,156,228)):
        """Split two identical heads (eyes open; eyes closed and smiling) into layers that can look around and blink.
        Coordinates here are pixels of p_<opened>.png. eyes: [{'hole':poly just outside the visible eyeball,
        'box':poly around lashes and lid, 'iris':(cx,cy,rx,ry), 'low':[(x,y),(x,y)] lower lid line}], mouth: poly."""
        fc,sh=s.piece(opened),s.piece(shut);h,w=min(fc.shape[0],sh.shape[0]),min(fc.shape[1],sh.shape[1]);fc,sh=fc[:h,:w],sh[:h,:w];pm=lambda *p:s.mask(*p,size=(h,w),scale=4).astype(np.uint8)
        la=cv2.cvtColor(fc[...,:3],cv2.COLOR_BGR2LAB).astype(int);sat=cv2.cvtColor(fc[...,:3],cv2.COLOR_BGR2HSV)[...,1];hole=np.zeros((h,w),np.uint8);ir=np.zeros_like(fc);yy,xx=np.mgrid[0:h,0:w]/4.
        ic=np.int32(cv2.cvtColor(np.uint8([[iris_top,iris_low]]),cv2.COLOR_BGR2LAB)[0]);I=lambda *v:tuple(int(round(q*4)) for q in v)
        for e in eyes:
            lite=((la[...,0]>128)&(sat<64))|(np.minimum(*[np.abs(la-c).sum(2) for c in ic])<70);m=cv2.morphologyEx((pm(e['hole'])&lite).astype(np.uint8),cv2.MORPH_OPEN,E(3))
            hole|=biggest(cv2.morphologyEx(cv2.copyMakeBorder(m,60,60,60,60,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,E(49))[60:-60,60:-60]).astype(np.uint8)
            cx,cy,rx,ry=e['iris'];el=lambda t,a,b,c,dx=0,dy=0:cv2.ellipse(t,I(cx+dx,cy+dy),I(a,b),0,0,360,c,-1,cv2.LINE_AA)
            el(ir,rx,ry,(*INK,255));el(ir,rx*.88,ry*.9,(*iris_top,255));inn=np.zeros((h,w),np.uint8);el(inn,rx*.88,ry*.9,1);ir[(inn>0)&(yy>cy+ry*.24)]=(*iris_low,255)
            for i in range(-5,6):cv2.line(ir,I(cx+i*rx*.107,cy+ry*.31),I(cx+i*rx*.138,cy+ry*.59-abs(i)*.4),(*[int(c*.82) for c in iris_low],255),2,cv2.LINE_AA)
            el(ir,rx*.18,ry*.22,(*INK,255));el(ir,rx*.125,ry*.095,(235,244,252,255),-rx*.31,-ry*.12)
            (x1,y1),(x2,y2)=e['low'];side=pm(e['box'])>0;ir[side&(yy>y1+(y2-y1)*(xx-x1)/(x2-x1)+5),3]=0   # never peek out under the lid
        hole=cv2.morphologyEx(hole,cv2.MORPH_OPEN,E(9));soft=G(hole.astype(np.float32),1.6).clip(0,1)
        wh=np.zeros_like(fc);wh[...,:3]=(230,227,238);low=np.zeros_like(hole);low[34:]=hole[:-34];wh[low==0]=(188,176,196,0);wh[...,3]=cv2.dilate(hole,E(25))*255
        box=pm(*[e['box'] for e in eyes]);mb=pm(mouth);skin=np.median(fc[(fc[...,3]>250)&(la[...,0]>170)][:,:3],0)
        def patch(img,m,n=14):o=img.copy();o[...,3]=(img[...,3]/255.*G(cv2.erode(m,E(n*2+1)).astype(np.float32),n/2).clip(0,1)*255).astype(np.uint8);return o
        sl=cv2.cvtColor(np.uint8([[skin]]),cv2.COLOR_BGR2LAB)[0,0].astype(int);inside=cv2.erode((fc[...,3]>200).astype(np.uint8),E(41))
        bad=cv2.dilate((np.abs(la-sl).max(2)>7).astype(np.uint8),E(19))&(box|mb)&inside;q=lambda t,i:cv2.resize(t,(w//4,h//4),interpolation=i)
        f=G(cv2.resize(cv2.inpaint(q(fc[...,:3],cv2.INTER_AREA),q(bad,cv2.INTER_NEAREST),7,cv2.INPAINT_TELEA),(w,h),interpolation=cv2.INTER_CUBIC),9);b=G(bad.astype(np.float32),2)[...,None]
        blank=fc.copy();blank[...,:3]=(fc[...,:3]*(1-b)+f*b).astype(np.uint8);lash=patch(fc,box);lash[...,3]=(lash[...,3]*(1-soft)).astype(np.uint8)
        s.lids=[[round(float(v),1) for p in e['low'] for v in s.M[opened]@np.array([*p,1.])] for e in eyes];print('lids for rig.js:',s.lids)
        return {k:s.render(opened,2,None,v) for k,v in dict(face=blank,whites=wh,irises=ir,lashes=lash,lids=patch(sh,box),mouth=patch(fc,mb),smile=patch(sh,mb)).items()}
    def export(s,order,site='site',hide=('lids','smile')):
        """Write site/parts/*.webp, print boxes for rig.js, and save compare.png and parts.png to look at."""
        os.makedirs(f'{site}/parts',exist_ok=True);box={};bg=np.array([90,140,60],np.float32);full=np.zeros((s.H,s.W,3),np.float32)+bg;tiles=[]
        for k in order:
            o=s.parts[k].copy();z=o.shape[1]/s.W
            if k not in('whites','irises','lashes','lids'):n,l,st,_=cv2.connectedComponentsWithStats((o[...,3]>20).astype(np.uint8));o[np.isin(l,[t for t in range(1,n) if st[t,4]<225*z*z])]=0   # specks
            ys,xs=np.where(o[...,3]>6);x0,x1,y0,y1=max(0,int(xs.min()/z)-3)&~1,min(s.W,int(xs.max()/z)+4)&~1,max(0,int(ys.min()/z)-3)&~1,min(s.H,int(ys.max()/z)+4)&~1
            c=o[int(y0*z):int(y1*z),int(x0*z):int(x1*z)];cv2.imwrite(f'{site}/parts/{k}.webp',c,[cv2.IMWRITE_WEBP_QUALITY,90]);box[k]=[x0,y0,x1,y1];print(f" {{id:'{k}',box:{box[k]}}},")
            if k not in hide:f=cv2.resize(o,(s.W,s.H),interpolation=cv2.INTER_AREA);a=f[...,3:]/255.;full=full*(1-a)+f[...,:3]*a
            a=c[...,3:]/255.;t=(c[...,:3]*a+bg*(1-a)).astype(np.uint8);q=min(300/t.shape[1],480/t.shape[0]);t=cv2.resize(t,None,fx=q,fy=q,interpolation=cv2.INTER_AREA);u=np.full((490,310,3),bg,np.uint8);u[:t.shape[0],:t.shape[1]]=t;tiles.append(u)
        tiles+=[tiles[0]*0]*(-len(tiles)%8);cv2.imwrite('parts.png',np.vstack([np.hstack(tiles[i:i+8]) for i in range(0,len(tiles),8)]))
        a=s.base[...,3:]/255.;cv2.imwrite('compare.png',np.hstack([(s.base[...,:3]*a+bg*(1-a)).astype(np.uint8),full.astype(np.uint8)]));return box
