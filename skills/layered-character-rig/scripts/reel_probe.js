// Run in the page that plays the reference video (a browser JavaScript tool). Plays nothing, sends nothing anywhere.
// 1. await probe.grab(5, 6.6)                    store every frame between two times (grey, 540 px wide). Keep spans under ~4 s:
//                                                the first attempt held the whole video in memory and the tab died.
// 2. probe.show([150,170,190],400)               overlay those frames with a pixel grid, then take a screenshot to pick points
// 3. probe.track({hair:[300,150],chin:[300,352]})  how far each point moved per frame, ready for fit_spring.py
window.probe={f:{},fps:30,W:540,H:0,
 async grab(a,b,fps=30){const v=document.querySelector('video');v.pause();v.muted=true;this.fps=fps;this.H=Math.round(540*v.videoHeight/v.videoWidth);const{W,H}=this,x=new OffscreenCanvas(W,H).getContext('2d',{willReadFrequently:true});this.f={};
  for(let i=Math.round(a*fps);i<b*fps;i++){v.currentTime=(i+.5)/fps;await new Promise(r=>{const t=setTimeout(r,1500);v.addEventListener('seeked',()=>{clearTimeout(t);r()},{once:true})});x.drawImage(v,0,0,W,H);const d=x.getImageData(0,0,W,H).data,g=new Uint8Array(W*H);for(let k=0;k<g.length;k++)g[k]=(d[k*4]*77+d[k*4+1]*150+d[k*4+2]*29)>>8;this.f[i]=g}
  return Object.keys(this.f).length+' frames'},
 show(ids,cw=400){document.getElementById('probe')?.remove();const{W,H}=this,z=cw/W,c=document.createElement('canvas');c.id='probe';c.width=ids.length*cw;c.height=H*z;c.style.cssText='position:fixed;left:0;top:0;z-index:2147483647';const x=c.getContext('2d'),t=new OffscreenCanvas(W,H),tx=t.getContext('2d');x.font='11px sans-serif';
  ids.forEach((id,i)=>{const g=this.f[id],m=tx.createImageData(W,H);for(let k=0;k<g.length;k++){m.data[k*4]=m.data[k*4+1]=m.data[k*4+2]=g[k];m.data[k*4+3]=255}tx.putImageData(m,0,0);x.drawImage(t,i*cw,0,cw,H*z);x.strokeStyle='#08f8';x.fillStyle='#ff0';
   for(let q=50;q<W;q+=50){x.strokeRect(i*cw+q*z,0,0,H*z);x.fillText(q,i*cw+q*z+2,22)}for(let q=50;q<H;q+=50){x.strokeRect(i*cw,q*z,cw,0);x.fillText(q,i*cw+2,q*z-2)}x.fillText((id/this.fps).toFixed(2)+'s',i*cw+cw-44,11)});document.body.append(c);return[c.width,c.height]},
 track(pts,r=15){const{W,H,f}=this,ids=Object.keys(f).map(Number).sort((a,b)=>a-b),o={fps:this.fps,start:ids[0]};for(const[n,[px,py]]of Object.entries(pts)){const T=f[ids[0]];let x=px,y=py,X=[],Y=[],E=0;
  const sc=(g,cx,cy)=>{let s=0,c=0;for(let j=-r;j<=r;j+=2)for(let i=-r;i<=r;i+=2){const u=cx+i,v=cy+j,p=px+i,q=py+j;if(u<0||v<0||u>=W||v>=H||p<0||q<0||p>=W||q>=H)continue;const d=g[v*W+u]-T[q*W+p];s+=d*d;c++}return c>60?s/c:1e9};
  for(const k of ids){const g=f[k];let m=1e9,bx=x,by=y;for(let j=-9;j<=9;j++)for(let i=-9;i<=9;i++){const s=sc(g,x+i,y+j);if(s<m){m=s;bx=x+i;by=y+j}}x=bx;y=by;X.push(x-px);Y.push(y-py);E=Math.max(E,Math.round(Math.sqrt(m)))}
  o[n]={x:X,y:Y,worst:E}}return o}};   // worst above ~45 means the point was probably lost
