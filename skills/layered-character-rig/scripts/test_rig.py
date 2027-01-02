"""Checks the parts that need no image model or browser: python3 test_rig.py"""
import json,os,subprocess,sys,tempfile
import cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
from fit_spring import sim
def run(*a):return subprocess.run([sys.executable,os.path.join(HERE,a[0]),*a[1:]],capture_output=True,text=True)
os.chdir(tempfile.mkdtemp())

# cut_parts finds where two textured pieces sit in the full drawing
rng=np.random.default_rng(1);tex=lambda h,w:cv2.resize(rng.integers(0,255,(h//8,w//8,3),np.uint8),(w,h),interpolation=cv2.INTER_CUBIC)
base=np.zeros((900,700,4),np.uint8);sheet=np.zeros((500,800,4),np.uint8)
for (x,y),(u,v) in(((60,80),(40,50)),((380,500),(450,60))):
    t=np.dstack([tex(320,240),np.full((320,240),255,np.uint8)]);base[y:y+320,x:x+240]=t;sheet[v:v+320,u:u+240]=t
cv2.imwrite('base.png',base);cv2.imwrite('sheet.png',sheet);r=run('cut_parts.py','base.png','sheet.png=a,b');assert r.returncode==0,r.stderr
reg=json.load(open('reg.json'))   # pieces keep a 4px clear border, so they start 4px earlier
for n,want in(('a',(56,76)),('b',(376,496))):M=np.array(reg[n]);assert abs(M[:,2]-want).max()<2 and abs(M[0,0]-1)<.02,(n,M)
r=run('cut_parts.py','base.png','sheet.png=a,b,c');assert r.returncode and 'expected 3' in r.stderr,'a wrong piece count must stop with a clear message'

# fit_spring recovers the spring that made the motion
h=sim(np.r_[np.zeros(4),np.full(60,50.)],5.1,.47,0,30);json.dump(dict(fps=30,head=dict(x=h.tolist(),y=[]),hair=dict(x=sim(h,7.1,.15,0,30).tolist(),y=[])),open('t.json','w'))
r=run('fit_spring.py','t.json','head','x','2','63','hair:x');assert '[5.1,0.47]' in r.stdout and '[7.1,0.15]' in r.stdout,r.stdout+r.stderr
print('all checks passed')
