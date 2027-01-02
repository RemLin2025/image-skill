"""Sharpen line art 4x for free with Real-ESRGAN's anime model (BSD-3, xinntao/Real-ESRGAN). Runs on CPU.
usage: upscale.py IN.png [IN2.png ...]     writes u_<name>.png beside each input ("p_arm.png" becomes "u_arm.png")
needs: pip install torch opencv-python-headless numpy"""
import sys,os,time,hashlib,urllib.request
import cv2,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
URL='https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth'
SHA='f872d837d3c90ed2e05227bed711af5671a6fd1c9f7d7e91c911a61f155e99da'
W=os.path.expanduser('~/.cache/claude-image-skills/anime6b.pth')
lr=lambda x:F.leaky_relu(x,.2)
class RDB(nn.Module):
    def __init__(s):
        super().__init__()
        for i in range(5):setattr(s,f'conv{i+1}',nn.Conv2d(64+32*i,64 if i==4 else 32,3,1,1))
    def forward(s,x):
        f=[x]
        for i in range(1,5):f.append(lr(getattr(s,f'conv{i}')(torch.cat(f,1))))
        return s.conv5(torch.cat(f,1))*.2+x
class RRDB(nn.Module):
    def __init__(s):super().__init__();s.rdb1,s.rdb2,s.rdb3=RDB(),RDB(),RDB()
    def forward(s,x):return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s):
        super().__init__();c=lambda a,b:nn.Conv2d(a,b,3,1,1)
        s.conv_first=c(3,64);s.body=nn.Sequential(*[RRDB() for _ in range(6)]);s.conv_body=c(64,64);s.conv_up1=c(64,64);s.conv_up2=c(64,64);s.conv_hr=c(64,64);s.conv_last=c(64,3)
    def forward(s,x):
        f=s.conv_first(x);f=f+s.conv_body(s.body(f));u=lambda t:F.interpolate(t,scale_factor=2,mode='nearest')
        f=lr(s.conv_up1(u(f)));f=lr(s.conv_up2(u(f)));return s.conv_last(lr(s.conv_hr(f)))
def net():
    if not os.path.exists(W):
        os.makedirs(os.path.dirname(W),exist_ok=True);urllib.request.urlretrieve(URL,W+'.part');os.replace(W+'.part',W)
    if hashlib.sha256(open(W,'rb').read()).hexdigest()!=SHA:os.remove(W);sys.exit('Model file did not match its checksum and was removed. Run again.')
    n=Net();n.load_state_dict(torch.load(W,weights_only=True)['params_ema']);return n.eval()
def upscale(n,img,T=240,P=12):
    """BGRA uint8 in, BGRA uint8 out at 4x. Clear areas are filled with ink first, so edges get no pale fringe."""
    img=img.astype(np.float32);a=img[...,3:]/255;ink=np.array([26,22,24],np.float32);im=img[...,:3]*a+ink*(1-a);h,w=im.shape[:2]
    im=np.pad(im,((P,P),(P,P),(0,0)),constant_values=24);out=np.zeros((h*4,w*4,3),np.uint8)
    with torch.inference_mode():
        for y in range(0,h,T):
            for x in range(0,w,T):
                b,r=min(h,y+T),min(w,x+T);q=torch.from_numpy(im[y:b+2*P,x:r+2*P,::-1].copy()/255).permute(2,0,1)[None].float()
                out[y*4:b*4,x*4:r*4]=(n(q)[0].permute(1,2,0).numpy()[P*4:-P*4,P*4:-P*4,::-1]*255).clip(0,255).round()
    return np.dstack([out,cv2.resize(img[...,3],(w*4,h*4),interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8)])
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit(__doc__)
    n=net()
    for f in sys.argv[1:]:
        p=cv2.imread(f,cv2.IMREAD_UNCHANGED)
        if p is None:sys.exit(f'cannot read {f}')
        if p.ndim==2:p=cv2.cvtColor(p,cv2.COLOR_GRAY2BGR)
        if p.shape[2]==3:p=np.dstack([p,np.full(p.shape[:2],255,np.uint8)])
        t=time.time();d,b=os.path.split(f);b=b[2:] if b.startswith('p_') else b
        cv2.imwrite(os.path.join(d,'u_'+os.path.splitext(b)[0]+'.png'),upscale(n,p));print(f,round(time.time()-t),'s',flush=True)
