"""v1.26.3 재대결 안내·새 판 시작 캡처 (증빙용 스크린샷)"""
import http.server, json, os, socketserver, threading, time
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
OUT = '/workspace/downloads'
PORT = 9098
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
BASE = ('https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1263c&test=1' if os.environ.get('LIVE') else 'http://127.0.0.1:9098/?test=1&nc=1263c')
if not os.environ.get('LIVE'):
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

BOT = open(os.path.join(ROOT, 'test', '_bot.js'), encoding='utf-8').read()

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pgs = []
    for who in ('h', 'g'):
        c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        c.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = c.new_page()
        pg.goto(BASE, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(500)
        pgs.append(pg)
    H, G = pgs
    H.evaluate("() => window.__ONLINE.open()")
    H.wait_for_timeout(250)
    H.evaluate("() => window.__ONLINE._create()")
    time.sleep(2)
    code = H.evaluate("() => window.__ONLINE.code")
    G.evaluate("(c) => window.__ONLINE.open({ code: c })", code)
    time.sleep(2)
    H.screenshot(path=os.path.join(OUT, 'v1264-live-room-host.png'))
    G.evaluate("() => window.__ONLINE._toggleReady()")
    H.wait_for_timeout(200)
    H.evaluate("() => window.__ONLINE._toggleReady()")

    def step(cap=3):
        H.evaluate(BOT, {'n': 1, 'miss': 0.1, 'cap': cap})
        G.evaluate(BOT, {'n': 1, 'miss': 0.12, 'cap': cap})

    t0 = time.time()
    while time.time() - t0 < 20:
        step()
        if H.evaluate("() => window.__ONLINE.state") == 'playing':
            break
    t0 = time.time()
    while time.time() - t0 < 90:
        for _ in range(6):
            step()
        time.sleep(6 / 60.0 / 4)
        if H.evaluate("() => window.__SR.G.phase") == 'over' and G.evaluate("() => window.__SR.G.phase") == 'over':
            break
    for _ in range(30):
        step()
    H.screenshot(path=os.path.join(OUT, 'v1264-rematch-1-result-host.png'))
    G.screenshot(path=os.path.join(OUT, 'v1264-rematch-1-result-guest.png'))
    # 방장이 먼저 재대결을 누른다 → 게스트 결과 화면에 안내가 떠야 함(수정 전엔 지워졌음)
    H.evaluate("() => document.querySelector('#rematch-btn').click()")
    time.sleep(1.0)
    for _ in range(20):
        step()
    print('hostNote', H.evaluate("() => document.getElementById('res-online').textContent"))
    print('guestNote', G.evaluate("() => document.getElementById('res-online').textContent"))
    print('guestBtn', G.evaluate("() => { const b = document.getElementById('rematch-btn'); return [b.textContent, b.className]; }"))
    print('hostBtn', H.evaluate("() => { const b = document.getElementById('rematch-btn'); return [b.textContent, b.className]; }"))
    H.screenshot(path=os.path.join(OUT, 'v1264-rematch-2-host-wait.png'))
    G.screenshot(path=os.path.join(OUT, 'v1264-rematch-2-guest-prompt.png'))
    G.evaluate("() => document.querySelector('#rematch-btn').click()")
    time.sleep(0.5)
    for _ in range(25):
        step()
    H.screenshot(path=os.path.join(OUT, 'v1264-rematch-3-countdown-host.png'))
    t0 = time.time()
    while time.time() - t0 < 20:
        step()
        if H.evaluate("() => window.__ONLINE.state") == 'playing' and G.evaluate("() => window.__ONLINE.state") == 'playing':
            break
    for _ in range(20):
        step()
    print('newRound', json.dumps({'host': H.evaluate("() => window.__SR.state()['me']") ,
                                  'hostPts': H.evaluate("() => window.__SR.G.match.points"),
                                  'guestPts': G.evaluate("() => window.__SR.G.match.points"),
                                  'online': [H.evaluate("() => window.__ONLINE.state"), G.evaluate("() => window.__ONLINE.state")],
                                  'round': [H.evaluate("() => window.__ONLINE._round"), G.evaluate("() => window.__ONLINE._round")]}, ensure_ascii=False))
    H.screenshot(path=os.path.join(OUT, 'v1264-rematch-4-newround-host.png'))
    G.screenshot(path=os.path.join(OUT, 'v1264-rematch-4-newround-guest.png'))
    b.close()
