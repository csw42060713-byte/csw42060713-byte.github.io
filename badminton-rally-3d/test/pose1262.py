import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
ROOT=sys.argv[1] if len(sys.argv)>1 else '/workspace/work/badminton-rally-3d/badminton-rally-3d'; PORT=9124
EXE='/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB='/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
socketserver.TCPServer.allow_reuse_address=True
httpd=socketserver.TCPServer(('127.0.0.1',PORT),lambda *a,**k: http.server.SimpleHTTPRequestHandler(*a,directory=ROOT,**k))
threading.Thread(target=httpd.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=EXE,env=dict(os.environ,LD_LIBRARY_PATH=LIB),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,locale='ko-KR')
    page=ctx.new_page(); errs=[]
    page.on('pageerror',lambda e: errs.append(str(e)))
    page.goto('http://127.0.0.1:%d/?test=1&nc=1262'%PORT,wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true',timeout=45000); page.wait_for_timeout(600)
    page.evaluate("() => { window.__SR.start({diff:'mid',view:'3p'}); window.__SR.step(0.4); }")
    out={}
    for tag, st in [
      ('smash pre p.24', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.24))),
      ('smash nop p.24', dict(ready=1,crouch=0.22,prep=0,swing=dict(type='smash',p=0.24))),
      ('smash pre p.34', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.34))),
      ('smash pre p.40', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.40))),
      ('smash pre p.50', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.50))),
      ('jsm nop p.26', dict(ready=1,crouch=0.2,jump=0.42,jumpVy=0.4,swing=dict(type='jumpSmash',p=0.26),scHold=0.26*0.56)),
      ('jsm pre p.40', dict(ready=1,crouch=0.2,jump=0.62,jumpVy=-0.6,prep=1,swing=dict(type='jumpSmash',p=0.40),scHold=0.40*0.56)),
      ('ready idle', dict(ready=1,crouch=0.12)),
      ('defend', dict(ready=1,crouch=0.5,defend=1)),
      ('clear p.3', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='clear',p=0.30))),
    ]:
        o=page.evaluate("(x)=>window.__SR.poseLab(x,55)",st)
        sw=page.evaluate("() => { const b=window.__SR.body(); return b.swingState ? {type:b.swingState.type, t:+b.swingState.t.toFixed(3), dur:b.swingState.dur, coil:+(b.coil||0).toFixed(3), pcoil:+(b.pelvisCoil||0).toFixed(3)} : null; }")
        out[tag]={'torsoY':round(o['torsoY']*57.2958,1),'torsoX':o['torsoX'],'rh':o['racketHead'],'shR':o['shoulder'][1],'sw':sw}
    print(json.dumps({'rows':out,'errors':errs[:3]},ensure_ascii=False,indent=1))
    ctx.close(); b.close()
