"""재대결 관련 상태 처리의 구멍을 화이트박스로 확인 (수정 전/후 비교용).

  python3 test/diag-white.py

A. 상대의 재대결 요청이 내 결과 화면이 뜨기 '전'에 도착하면 살아남는가
B. 새 판 'start'가 내가 아직 경기 중('playing')일 때 도착하면 새 판이 시작되는가
"""
import http.server, json, os, socketserver, threading, time
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9093
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=white' % PORT, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)

    A = pg.evaluate("""() => {
      const O = window.__ONLINE;
      O.state = 'over';
      O.willing = { me: false, peer: false };
      O._noteInResult('');
      O._onMsg('rematch', {});
      const wishAfterMsg = O.willing.peer;
      const noteAfterMsg = (document.getElementById('res-online') || {}).textContent || '';
      O.matchEnded();                       // 결과 화면이 조금 늦게 뜨는 상황
      return { wishAfterMsg, noteAfterMsg,
               wishAfterEnd: O.willing.peer,
               noteAfterEnd: (document.getElementById('res-online') || {}).textContent || '' };
    }""")

    B = pg.evaluate("""() => {
      const O = window.__ONLINE;
      O.state = 'playing';
      O._round = O._round || 1;
      O._onMsg('start', { mode: 11, firstServer: 1, round: (O._round || 1) + 1 });
      return { state: O.state, round: O._round || 1, cd: O._countStep };
    }""")
    # 같은 판 재전송은 무시해야 한다
    C = pg.evaluate("""() => {
      const O = window.__ONLINE;
      O._onMsg('start', { mode: 11, firstServer: 1, round: (O._round || 1) });
      return { state: O.state };
    }""")

    # D. 21점 방으로 재대결 → 새 판 모드가 21점으로 유지되는가
    D = pg.evaluate("""() => {
      const O = window.__ONLINE, G = window.__SR.G;
      O.state = 'over'; O.mode = 21; O._round = 3;
      O._onMsg('start', { mode: 21, firstServer: 1, round: 4 });
      for (let i = 0; i < 240; i++) window.__SR.tick(1 / 60);
      return { mode: G.match ? G.match.mode : null, target: G.match ? G.match.target : null,
               state: O.state, round: O._round };
    }""")

    # E. 지난 판의 start(늦게 도착)는 무시
    E = pg.evaluate("""() => {
      const O = window.__ONLINE;
      const before = O.state;
      O._onMsg('start', { mode: 21, firstServer: 1, round: 2 });
      return { before, after: O.state, round: O._round };
    }""")

    # F. 지난 판의 rematch 는 새 판을 건드리지 않는다
    F = pg.evaluate("""() => {
      const O = window.__ONLINE;
      O.state = 'over'; O.willing = { me: false, peer: false }; O._round = 6;
      O._onMsg('rematch', { r: 5 });
      const stale = { peer: O.willing.peer };
      O._onMsg('rematch', { r: 6 });
      return { staleWish: stale.peer, sameRoundWish: O.willing.peer };
    }""")

    print(json.dumps({'A_peerWish': A, 'B_newRoundWhilePlaying': B, 'C_sameRoundRetransmit': C,
                      'D_mode21Rematch': D, 'E_staleStart': E, 'F_staleRematch': F,
                      'consoleErrors': errs[:5]}, ensure_ascii=False, indent=1))
    browser.close()
