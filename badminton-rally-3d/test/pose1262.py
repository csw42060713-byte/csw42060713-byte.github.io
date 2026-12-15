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
      ('s p.10 takeback', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.10),scHold=0.05)),
      ('s p.20 takeback', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.20),scHold=0.10)),
      ('s p.25 drop', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.25),scHold=0.125)),
      ('s p.30 drop', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.30),scHold=0.15)),
      ('s p.35 accel', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.35),scHold=0.175)),
      ('s p.40 impact', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.40),scHold=0.20)),
      ('s p.44 hit2', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.44),scHold=0.22)),
      ('s p.50 follow', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.50),scHold=0.25)),
      ('s p.65 follow', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='smash',p=0.65),scHold=0.325)),
      ('s nop p.20', dict(ready=1,crouch=0.22,prep=0,swing=dict(type='smash',p=0.20),scHold=0.10)),
      ('j p.22 takeback', dict(ready=1,crouch=0.2,jump=0.42,jumpVy=0.4,swing=dict(type='jumpSmash',p=0.22),scHold=0.22*0.56)),
      ('j p.30 drop', dict(ready=1,crouch=0.2,jump=0.5,jumpVy=0.2,swing=dict(type='jumpSmash',p=0.30),scHold=0.30*0.56)),
      ('j p.36 impact', dict(ready=1,crouch=0.2,jump=0.6,jumpVy=-0.4,swing=dict(type='jumpSmash',p=0.36),scHold=0.36*0.56)),
      ('j p.50 follow', dict(ready=1,crouch=0.2,jump=0.68,jumpVy=-1.0,swing=dict(type='jumpSmash',p=0.50),scHold=0.50*0.56)),
      ('ready idle', dict(ready=1,crouch=0.12)),
      ('defend', dict(ready=1,crouch=0.5,defend=1)),
      ('recv', dict(ready=1,crouch=0.3,recv=1)),
      ('prep', dict(ready=1,crouch=0.2,prep=1)),
      ('clear p.20', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='clear',p=0.20),scHold=0.10)),
      ('clear p.32', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='clear',p=0.32),scHold=0.16)),
      ('clear p.44 hit', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='clear',p=0.44),scHold=0.22)),
      ('drop p.28', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='drop',p=0.28),scHold=0.14)),
      ('drop p.38 hit', dict(ready=1,crouch=0.22,prep=1,swing=dict(type='drop',p=0.38),scHold=0.19)),
      ('drive p.32', dict(ready=1,crouch=0.24,prep=1,swing=dict(type='drive',p=0.32),scHold=0.16)),
      ('drive p.56 hit', dict(ready=1,crouch=0.24,prep=1,swing=dict(type='drive',p=0.56),scHold=0.28)),
      ('hairpin p.36', dict(ready=1,crouch=0.3,front=1,swing=dict(type='hairpin',p=0.36),scHold=0.18)),
      ('hairpin p.64 hit', dict(ready=1,crouch=0.3,front=1,swing=dict(type='hairpin',p=0.64),scHold=0.32)),
      ('lift p.40', dict(ready=1,crouch=0.3,front=1,swing=dict(type='lift',p=0.40),scHold=0.2)),
      ('side def p.30', dict(ready=1,crouch=0.35,side=1,swing=dict(type='drive',p=0.30),scHold=0.15)),
    ]:
        o=page.evaluate("(x)=>window.__SR.poseLab(x,55)",st)
        sw=page.evaluate("() => { const b=window.__SR.body(); return b.swingState ? {type:b.swingState.type, t:+b.swingState.t.toFixed(3), dur:b.swingState.dur, coil:+(b.coil||0).toFixed(3), pcoil:+(b.pelvisCoil||0).toFixed(3)} : null; }")
        out[tag]={'torsoY':round(o['torsoY']*57.2958,1),'torsoX':o['torsoX'],'rh':o['racketHead'],'shR':o['shoulder'][1],'sw':sw}
    print(json.dumps({'rows':out,'errors':errs[:3]},ensure_ascii=False,indent=1))
    ctx.close(); b.close()
