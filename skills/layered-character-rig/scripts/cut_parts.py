"""Cut part sheets into pieces and find where each piece sits in the full drawing.
usage: cut_parts.py base.png "body.png=hairBack,pack,torso/armL,jackL,jackR,armR" ["head.png=face,faceShut,bangs/lockL,lockR"]
Names run left to right, "/" starts the next row. Writes p_<name>.png and reg.json {name: 2x3 matrix, piece px to drawing px}.
Pieces reported WEAK need landmarks: use rigkit.landmarks()."""
import sys,json,cv2,numpy as np
def on_grey(im):a=im[...,3:]/255.;return cv2.cvtColor((im[...,:3]*a+128*(1-a)).astype(np.uint8),cv2.COLOR_BGR2GRAY)
def main(base,sheets):
    sift=cv2.SIFT_create(8000,contrastThreshold=.015);kb,db=sift.detectAndCompute(on_grey(cv2.imread(base,-1)),None);reg={}
    for sh in sheets:
        fn,names=sh.split('=');rows=[r.split(',') for r in names.split('/')];im=cv2.imread(fn,-1)
        if im is None or im.ndim<3 or im.shape[2]<4:sys.exit(f'{fn}: needs a transparent background')
        m=(im[...,3]>24).astype(np.uint8);n,l,st,c=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((9,9))))
        ids=sorted([i for i in range(1,n) if st[i,4]>2500*im.shape[0]/1360],key=lambda i:c[i][1]);want=sum(map(len,rows))
        if len(ids)!=want:sys.exit(f'{fn}: found {len(ids)} separate pieces, expected {want}. Pieces touch, or one is in several bits. Boxes: {[st[i,:4].tolist() for i in ids]}')
        for r in rows:
            row,ids=sorted(ids[:len(r)],key=lambda i:c[i][0]),ids[len(r):]
            for nm,i in zip(r,row):
                x,y,w,h,_=st[i];p=im[y:y+h,x:x+w].copy();p[l[y:y+h,x:x+w]!=i]=0;cv2.imwrite(f'p_{nm}.png',p)
                best=(0,None)
                for up in(1,1.5,2):
                    q=cv2.resize(p,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC);kp,d=sift.detectAndCompute(on_grey(q),cv2.erode((q[...,3]>200).astype(np.uint8),np.ones((3,3)))*255)
                    if d is None:continue
                    g=[a for a,b in cv2.BFMatcher().knnMatch(d,db,k=2) if a.distance<.85*b.distance]
                    if len(g)<6:continue
                    M,inl=cv2.estimateAffinePartial2D(np.float32([kp[a.queryIdx].pt for a in g])/up,np.float32([kb[a.trainIdx].pt for a in g]),ransacReprojThreshold=14,maxIters=20000,confidence=.999)
                    if M is not None and inl.sum()>best[0]:best=(int(inl.sum()),M)
                n_,M=best;sc=rot=None
                if M is not None:sc,rot=round(float(np.hypot(M[0,0],M[1,0])),2),round(float(np.degrees(np.arctan2(M[1,0],M[0,0]))),1);reg[nm]=M.tolist()
                print(f'{nm:10} {w}x{h}  matches {n_:3}  scale {sc}  turn {rot}',' WEAK: set landmarks' if n_<20 or abs(rot or 0)>5 else '')
    json.dump(reg,open('reg.json','w'),indent=1)
if __name__=='__main__':
    if len(sys.argv)<3:sys.exit(__doc__)
    main(sys.argv[1],sys.argv[2:])
