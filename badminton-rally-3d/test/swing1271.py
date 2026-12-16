"""v1.27.1 스윙 자세 실측 — 구질별 p 단계별 랜드마크(라켓헤드·손·어깨·발·몸통 회전)

  python3 test/swing1271.py [--live]
"""
import argparse, http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9133
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1271&test=1'
else:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=1271' % PORT

PS = [0.06, 0.16, 0.30, 0.42, 0.52, 0.62, 0.72, 0.84, 0.94]
TYPES = [
    ('smash', dict(ready=1, crouch=0.22)),
    ('jumpSmash', dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4)),
    ('clear', dict(ready=1, crouch=0.22)),
    ('drop', dict(ready=1, crouch=0.22)),
    ('drive', dict(ready=1, crouch=0.24)),
    ('serve', dict(ready=1, crouch=0.14, serveHold=True)),
    ('lift', dict(ready=1, crouch=0.3, front=1)),
    ('hairpin', dict(ready=1, crouch=0.3, front=1)),
    ('under', dict(ready=1, crouch=0.3, front=1)),
    ('push', dict(ready=1, crouch=0.24)),
]

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(BASE, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(500)
    page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.27.0'); window.THREE = T; }""")
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); }")

    out = {}
    for typ, base in TYPES:
        rows = {}
        for pp in PS:
            if base.get('jump') and pp >= 0.62:
                st = dict(base, jump=0.62, jumpVy=-0.6)
            elif base.get('jump') and pp >= 0.45:
                st = dict(base, jump=0.55, jumpVy=0.0)
            else:
                st = dict(base)
            st['swing'] = {'type': typ, 'p': pp}
            if typ in ('smash', 'jumpSmash', 'clear', 'drop', 'drive'):
                st['scHold'] = pp * (0.56 if typ == 'jumpSmash' else 0.46)
            r = page.evaluate("(st) => window.__SR.poseLab(st, 45)", st)
            b = page.evaluate("""() => { const b = window.__SR.body(), T = window.THREE, R = b.root;
              const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v); return [+(v.x - R.position.x).toFixed(2), +v.y.toFixed(2), +(v.z - R.position.z).toFixed(2)]; };
              const uh = new T.Vector3(0, 1, 0).transformDirection(b.armL.shoulder.matrixWorld);
              const hd0 = wp(b.racketHead), hd1v = new T.Vector3(0, 0.12, 0); b.racketHead.localToWorld(hd1v);
              return { hip: wp(b.hips), shL: wp(b.armL.shoulder), shR: wp(b.armR.shoulder), elL: wp(b.armL.elbow), elR: wp(b.armR.elbow),
                haL: wp(b.armL.hand), haR: wp(b.armR.hand), hd: hd0, hdDir: [+(hd1v.x-hd0[0]).toFixed(2), +(hd1v.y-hd0[1]).toFixed(2), +(hd1v.z-hd0[2]).toFixed(2)],
                torsoY: +(b.torso.rotation.y*57.3).toFixed(0), torsoX: +(b.torso.rotation.x*57.3).toFixed(0), torsoZ: +(b.torso.rotation.z*57.3).toFixed(0),
                hipsY: +(b.hips.rotation.y*57.3).toFixed(0), bodyY: +b.body.position.y.toFixed(2), bodyX: +(b.body.rotation.x*57.3).toFixed(0),
                ankL: wp(b.legL.ankle), ankR: wp(b.legR.ankle), kneeL: +b.legL.knee.rotation.x.toFixed(2), kneeR: +b.legR.knee.rotation.x.toFixed(2) };
            }""")
            rows['%.2f' % pp] = b
        out[typ] = rows
    for typ in out:
        print('=== %s ===' % typ)
        for pp, b in out[typ].items():
            print(' p=%s hd=%s dir=%s haL=%s haR=%s tY=%s tX=%s tZ=%s hipY=%s by=%s ankL=%s ankR=%s' % (
                pp, b['hd'], b['hdDir'], b['haL'], b['haR'], b['torsoY'], b['torsoX'], b['torsoZ'], b['hipsY'], b['bodyY'], b['ankL'], b['ankR']))
    print('errors', errs[:5])
    ctx.close(); browser.close()
