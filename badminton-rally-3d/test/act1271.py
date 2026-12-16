"""v1.27.1 실제 동작 캡처 — (1) 3인칭 스윙 연속 프레임 (2) 서브 비행·착지·코트 화면 (3) 1인칭 라켓 스윙

  python3 test/act1271.py
"""
import http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9137
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    errs = []

    # ---------- 1. 3인칭 스윙 연속 프레임 ----------
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto('http://127.0.0.1:%d/?test=1&nc=1271' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(600)
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); document.querySelector('#hud').classList.add('hidden'); }")

    def live_swing(tag, typ, jump=None):
        page.evaluate("""(o) => { const S = window.__SR;
          S.setupRally({ x: 0.2, y: 3.4, z: 0.4, vx: 0, vy: 1.2, vz: 1.6, px: 0.15, pz: -3.2, from: 'ai' });
          S.step(0.02);
          S.body().swing(o.typ);
        }""", {'typ': typ, 'jump': jump})
        for i in range(12):
            page.evaluate("""() => { const S = window.__SR;
              S.step(1/18); const P = S.state().p;
              S.camAt(P.x + 3.9, 1.55, P.z + 0.5, P.x, 1.35, P.z, 50);
            }""")
            page.screenshot(path=os.path.join(OUT, 'v1271-live-%s-%02d.png' % (tag, i)))
    live_swing('smash', 'smash')

    # ---------- 2. 서브 + 코트 화면 (390) ----------
    page.evaluate("""() => { const S = window.__SR, G = S.G;
      document.querySelector('#hud').classList.remove('hidden');
      S.setDiff('rookie');
      S.score(0, 0);
      S.testServe('me');
      S.step(1.5);
      if (S.opp()) { const o = S.opp(); o._os = o.swing; o.swing = function () { return; }; }
    }""")
    page.wait_for_timeout(120)
    page.screenshot(path=os.path.join(OUT, 'v1271-serve-ready-390.png'))
    page.evaluate("() => { document.querySelector('#serve-short').click(); }")
    page.evaluate("() => window.__SR.step(0.25)")
    page.wait_for_timeout(60)
    page.screenshot(path=os.path.join(OUT, 'v1271-serve-flight-390.png'))
    # FIRS 착지 전후 프레임 — 착지하면 그 순간 화면
    landed = page.evaluate("""() => { const S = window.__SR, G = S.G;
      let n = 0;
      while (!G.sh.landed && G.phase === 'rally' && n < 240) { S.ff(1/60); n++; } S.render();
      return { landed: !!G.sh.landed, phase: G.phase, x: G.sh.x, z: G.sh.z, frames: n,
        fault: G.match.serveLandingFault(G.sh.x, G.sh.z, 'me'), last: G.lastHit,
        score: [G.match.points.me, G.match.points.ai] };
    }""")
    page.wait_for_timeout(80)
    page.screenshot(path=os.path.join(OUT, 'v1271-serve-land-390.png'))
    print('serve land', json.dumps(landed, ensure_ascii=False))
    page.evaluate("() => { const S = window.__SR; if (S.opp() && S.opp()._os) { S.opp().swing = S.opp()._os; S.opp()._os = null; } }")

    # ---------- 3. 320 서브/코트 화면 ----------
    ctx2 = browser.new_context(viewport={'width': 320, 'height': 568}, device_scale_factor=2,
                               is_mobile=True, has_touch=True, locale='ko-KR')
    pg2 = ctx2.new_page()
    pg2.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg2.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg2.goto('http://127.0.0.1:%d/?test=1&nc=1271' % PORT, wait_until='load')
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg2.wait_for_timeout(500)
    pg2.evaluate("""() => { const S = window.__SR;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.4);
      S.testServe('me'); S.step(1.5);
      if (S.opp()) { const o = S.opp(); o._os = o.swing; o.swing = function () { return; }; }
      document.querySelector('#serve-long').click();
      S.step(0.42);
    }""")
    pg2.wait_for_timeout(80)
    pg2.screenshot(path=os.path.join(OUT, 'v1271-serve-flight-320.png'))
    r320 = pg2.evaluate("""() => { const S = window.__SR, G = S.G;
      let n = 0; while (!G.sh.landed && G.phase === 'rally' && n < 240) { S.ff(1/60); n++; } S.render();
      return { landed: !!G.sh.landed, x: +G.sh.x.toFixed(2), z: +G.sh.z.toFixed(2), fault: G.match.serveLandingFault(G.sh.x, G.sh.z, 'me'),
        sw: document.documentElement.scrollWidth, cw: window.innerWidth };
    }""")
    pg2.wait_for_timeout(60)
    pg2.screenshot(path=os.path.join(OUT, 'v1271-serve-land-320.png'))
    print('serve 320', json.dumps(r320, ensure_ascii=False))
    ctx2.close()

    # ---------- 4. 1인칭 라켓 스윙 (rig.swing) ----------
    ctx3 = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                               is_mobile=True, has_touch=True, locale='ko-KR')
    pg3 = ctx3.new_page()
    pg3.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg3.goto('http://127.0.0.1:%d/?test=1&nc=1271' % PORT, wait_until='load')
    pg3.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg3.wait_for_timeout(500)
    pg3.evaluate("""() => { const S = window.__SR; S.start({ diff: 'mid', view: '1p' }); S.step(0.3);
      S.setupRally({ x: 0.1, y: 1.9, z: 0.9, vx: 0, vy: 0, vz: 1.5, px: 0.1, pz: -3.2, from: 'ai' });
      S.step(0.03); document.querySelector('#hud').classList.add('hidden');
    }""")
    frames = []
    pg3.evaluate("""() => { const S = window.__SR; S.rigSwing('smash'); S.rigUpdate(1/120); }""")
    for i in range(7):
        r = pg3.evaluate("""(i) => { const S = window.__SR;
          if (i > 0) { S.rigUpdate(1/18); S.step(1/18); }
          return { anim: S.poseInfo().rig };
        }""", i)
        frames.append(r)
        pg3.screenshot(path=os.path.join(OUT, 'v1271-1p-smash-%02d.png' % i))
    print('errors', errs[:5])
    ctx.close(); ctx3.close(); browser.close()
