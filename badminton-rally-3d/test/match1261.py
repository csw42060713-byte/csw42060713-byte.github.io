"""v1.26.1 경기 1판 끝까지 — 정산·보상·결과 화면 확인(자동: 가만히 두고 AI가 이김)"""
import http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9113
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto('http://127.0.0.1:%d/?test=1&nc=1261' % PORT, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(600)
    out = page.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'rookie', view: '3p' });
      const before = { coins: S.save.coins, lv: S.save.profile.level, exp: S.save.profile.exp, wins: S.save.record.wins };
      let i = 0;
      // 서브는 내가 넣고, 랠리는 가만히 둡니다(AI가 득점). 21점 3판 2승.
      for (i = 0; i < 20000; i++) {
        if (S.G.phase === 'serve' && S.G.match && S.G.match.server === 'me') { try { S.serve('short'); } catch (e) {} }
        S.step(1 / 60);
        if (S.G.phase === 'menu' || (S.G.result && S.G.result.shown)) break;
        if (document.querySelector('#result') && !document.querySelector('#result').classList.contains('hidden')) break;
      }
      const res = document.querySelector('#result');
      return { steps: i, phase: S.G.phase, coinsBefore: before.coins, coinsAfter: S.save.coins,
        level: S.save.profile.level, exp: S.save.profile.exp, losses: S.save.record.losses,
        resultShown: !!(res && !res.classList.contains('hidden')),
        resultText: (res ? res.innerText.replace(/\\n+/g, ' | ').slice(0, 300) : null) };
    }""")
    page.screenshot(path='/workspace/downloads/v1261-result-screen.png')
    print(json.dumps({'out': out, 'errors': errs[:5]}, ensure_ascii=False))
    ctx.close(); browser.close()
