# -*- coding: utf-8 -*-
"""v1.28.83 — 라이브/로컬 dist 부팅 응답성 측정 (longtask·TBT·스플래시·VRM·evaluate 왕복)"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

URL = sys.argv[1] if len(sys.argv) > 1 else 'https://csw42060713-byte.github.io/court-smash/?nocache=probe83'
THR = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0   # CPU throttle
PORT = int(sys.argv[3]) if len(sys.argv) > 3 else 9535
LOCAL = sys.argv[4] if len(sys.argv) > 4 else None

if LOCAL:
    import socketserver, threading, http.server
    socketserver.TCPServer.allow_reuse_address = True
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=LOCAL, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    URL = 'http://127.0.0.1:%d/?nc=probe83' % PORT

INIT = r"""
window.__LT = []; window.__T0 = performance.now();
try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__LT.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ entryTypes: ['longtask'] }); } catch (e) {}
"""

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    if THR and THR > 1:
        pg.context.new_cdp_session(pg)['send'] if False else None
        try:
            cdp = ctx.new_cdp_session(pg)
            cdp.send('Emulation.setCPUThrottlingRate', {'rate': THR})
        except Exception as ex:
            print('throttle err', ex)
    t0 = time.time()
    pg.goto(URL, wait_until='commit', timeout=90000)
    print('commit after %.2fs' % (time.time() - t0))
    # evaluate 왕복 응답 시간을 12초간 0.5초 간격 측정
    lat = []
    tA = time.time()
    while time.time() - tA < 25:
        ts = time.time()
        try:
            pg.evaluate('1')
            lat.append((round(time.time() - tA, 2), round((time.time() - ts) * 1000)))
        except Exception as ex:
            lat.append((round(time.time() - tA, 2), 'ERR'))
            break
        try:
            st = pg.evaluate("""() => ({ b: !!window.__SR_BOOTED, w: !!window.__SR_WARM_DONE, sp: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)),
                v: window.__SR && window.__SR.vrmState ? (() => { try { const s = window.__SR.vrmState(); return s.status + '/' + s.bodyVisible + '/' + s.bootVrmDone; } catch (e) { return 'err'; } })() : null,
                now: Math.round(performance.now()), lt: (window.__LT || []).slice(-8) })""")
        except Exception as ex:
            st = {'err': str(ex)[:80]}
        print(round(time.time() - tA, 2), 'lat_ms', lat[-1][1], json.dumps(st))
        if st.get('b') and st.get('sp') and st.get('w'):
            break
        time.sleep(0.5)
    print('ERRS', errs[:6])
    ctx.close(); br.close()
