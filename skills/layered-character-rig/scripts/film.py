"""Look at a rig and test it in headless Chrome.
usage: film.py SITE strip.jpg 1 5 8.1 12     frames at those loop seconds, side by side
       film.py SITE --check                   jumps, pause, tap, drag, reduced motion, small phone, work per frame
needs: pip install playwright opencv-python-headless numpy && playwright install chromium"""
import sys,base64,functools,http.server,threading,cv2,numpy as np
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def main(site,args):
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=site));threading.Thread(target=srv.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{srv.server_port}/index.html'
    D=lambda u:cv2.imdecode(np.frombuffer(base64.b64decode(u.split(',')[1]),np.uint8),1);ok=True
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        def page(w,h,**k):
            g=b.new_context(viewport={'width':w,'height':h},**k).new_page();g.on('pageerror',lambda e:print('PAGE ERROR',e));g.goto(url)
            try:g.wait_for_function('window.ready',timeout=30000)
            except Exception:sys.exit('The page never became ready: check rig.js and that every part image exists.')
            return g
        def say(n,v,note=''):
            nonlocal ok;ok&=bool(v);print('ok  ' if v else 'FAIL',n,note)
        if args[0]!='--check':
            g=page(480,760);cv2.imwrite(args[0],np.hstack([D(g.evaluate("t=>{rigSeek(t);return document.getElementById('c').toDataURL('image/png')}",float(t))) for t in args[1:]]));print('saved',args[0]);return
        g=page(240,400);loop=g.evaluate('window.RIG.loop');fr=[D(u) for u in g.evaluate("n=>{rigSeek(0);const o=[];for(let i=0;i<n;i++){rigStep(1/30);o.push(document.getElementById('c').toDataURL('image/jpeg',.7))}return o}",int(loop*30*1.05))]
        d=np.array([cv2.absdiff(x,y).mean() for x,y in zip(fr,fr[1:])]);med=np.array([np.median(d[max(0,i-4):i+5]) for i in range(len(d))]);bad=[round((i+1)/30,2) for i in range(len(d)) if d[i]>2.2*med[i]+.6];say('no jumps in the loop',not bad,bad or '')
        ms=g.evaluate("()=>{const o=(self.WebGL2RenderingContext||WebGLRenderingContext).prototype,s={};for(const k of['drawElements','drawArrays','bufferData','clear']){s[k]=o[k];o[k]=()=>{}}const a=performance.now();for(let i=0;i<200;i++)rigStep(1/60);const r=(performance.now()-a)/200;Object.assign(o,s);return r}");say('script work per frame',ms<5,f'{ms:.1f} ms here, graphics card not included')
        clip={'x':0,'y':0,'width':320,'height':330};g=page(320,420);say('control bar fits a 320px phone',g.evaluate("document.getElementById('play').getBoundingClientRect().right<=document.getElementById('bar').getBoundingClientRect().right"))
        g.mouse.click(90,120);g.wait_for_timeout(200);say('tap keeps playing',g.inner_text('#play')=='Pause')
        g.click('#play');g.wait_for_timeout(400);x=g.screenshot(clip=clip);g.wait_for_timeout(700);say('pause freezes everything',x==g.screenshot(clip=clip));g.click('#play');g.wait_for_timeout(1500);say('play resumes',x!=g.screenshot(clip=clip))
        g.mouse.move(90,120);g.mouse.down();g.mouse.move(180,120,steps=5);g.mouse.up();say('drag takes the camera',g.inner_text('#play')=='Play')
        g=page(320,420,reduced_motion='reduce');g.mouse.move(90,120);g.mouse.down();g.mouse.move(180,120,steps=5);g.mouse.up();g.wait_for_timeout(300);x=g.screenshot(clip=clip);g.wait_for_timeout(600);say('reduced motion stays still, even after a drag',x==g.screenshot(clip=clip))
        b.close()
    sys.exit(0 if ok else 1)
if __name__=='__main__':
    if len(sys.argv)<3:sys.exit(__doc__)
    main(sys.argv[1],sys.argv[2:])
