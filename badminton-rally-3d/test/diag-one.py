"""한 판만 돌려 랠리 정지 지점을 자세히 본다 (진단용)."""
import http.server, os, socketserver, threading, time, json, sys
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9092
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
SPEED = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0
BATCH = 12

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
BOT = open(os.path.join(ROOT, 'test', '_bot.js'), encoding='utf-8').read()

DET = """
() => { const S = window.__SR, G = S.G, m = G.match, O = window.__ONLINE;
  return { ph: G.phase, onl: O.state, pts: m ? [m.points.me, m.points.ai] : null, srv: m ? m.server : null,
   sh: G.sh ? [+G.sh.x.toFixed(2), +G.sh.y.toFixed(2), +G.sh.z.toFixed(2), +G.sh.vy.toFixed(2), !!G.sh.landed, !!G.sh.live] : null,
   rally: G.rallyShots, last: G.lastHit, kind: G.lastShotKind, pend: !!S.P.pending, guide: !!(G.guide && G.guide.on),
   miss: !!window.__MISS, t: window.__T, peerLand: !!(O.game && G.online && G.online.peerLand), taken: !!G.serveTaken }; }
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pages = {}
    for who in ('host', 'guest'):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.on('console', lambda m, who=who: print('  [%s console]' % who, m.type, m.text[:160], flush=True) if m.type == 'error' else None)
        pg.on('pageerror', lambda e, who=who: print('  [%s pageerror]' % who, str(e)[:300], flush=True))
        pg.goto(BASE + '?test=1&nc=dbg', wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
        pg.wait_for_timeout(400)
        pages[who] = pg
    host, guest = pages['host'], pages['guest']
    host.evaluate("() => window.__ONLINE.open()")
    host.wait_for_timeout(250)
    host.evaluate("() => window.__ONLINE._create()")
    time.sleep(2)
    code = host.evaluate("() => window.__ONLINE.code")
    print('room', code, flush=True)
    guest.evaluate("(c) => window.__ONLINE.open({ code: c })", code)
    time.sleep(2)
    guest.evaluate("() => window.__ONLINE._toggleReady()")
    host.wait_for_timeout(200)
    host.evaluate("() => window.__ONLINE._toggleReady()")

    def step(pg, n):
        return pg.evaluate(BOT, {'n': n, 'miss': 0.10, 'cap': 3})

    for k in range(1600):
        step(host, 1); step(guest, 1)
        if k % 60 == 0:
            print(k, 'H', json.dumps(host.evaluate(DET), ensure_ascii=False), flush=True)
            print(k, 'G', json.dumps(guest.evaluate(DET), ensure_ascii=False), flush=True)
        if host.evaluate("() => window.__SR.G.phase") == 'over':
            print('END at', k, flush=True)
            break
        if k % 12 == 0:
            time.sleep(12 / 60.0 / SPEED)
    browser.close()
