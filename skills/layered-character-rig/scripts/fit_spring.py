"""Turn tracked motion into spring numbers for rig.js.
usage: fit_spring.py track.json LEADER AXIS FIRST LAST [FOLLOWER:AXIS ...]
track.json is what probe.track() returned. LEADER is usually a point on top of the head, AXIS is x or y, FIRST and LAST are
list positions around ONE move: FIRST at the end of the wind-up, LAST once it has settled."""
import sys,json,numpy as np
from scipy.optimize import least_squares
def sim(u,w,z,x0,fps,n=16):
    x,v,o=x0,0.,[]
    for a in u:
        o.append(x)
        for _ in range(n):v+=(w*w*(a-x)-2*z*w*v)/fps/n;x+=v/fps/n
    return np.array(o)
def main(f,lead,ax,a,b,follow):
    d=json.load(open(f));fps=d['fps'];h=np.float64(d[lead][ax])[a:b+1];end=h[-3:].mean();sg=np.sign(end-h[0]);go=abs(end-h[0]);q=(h-h[0])*sg;t=np.arange(len(h))
    r=min((least_squares(lambda p:sim(np.where(t<k,h[0],end),p[0],p[1],h[0],fps)-h,[7,.5],bounds=([2,.03],[40,2])) for k in range(6)),key=lambda r:r.cost)
    print(f"{lead}: move {go:.1f}px, 10-90% in {(np.argmax(q>.9*go)-np.argmax(q>.1*go))/fps:.2f}s, overshoot {max(0,(q.max()-go)/go*100):.0f}%  ->  [{r.x[0]:.1f},{r.x[1]:.2f}]")
    for s in follow:
        n,ax=s.split(':');y=np.float64(d[n][ax])[a:b+1]
        r=min((least_squares(lambda p:p[3]+sim(p[2]*h,p[0],p[1],p[2]*h[0],fps)-y,[w,.3,g,0],bounds=([2,.03,-4,-200],[40,2,4,200])) for w in(4,7,12) for g in(.5,-.5)),key=lambda r:r.cost)
        print(f"{n}: [{r.x[0]:.1f},{r.x[1]:.2f}] follows at {r.x[2]:+.2f}x, leftover error {np.sqrt(2*r.cost/len(y)):.1f}px")
if __name__=='__main__':
    if len(sys.argv)<6:sys.exit(__doc__)
    main(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6:])
