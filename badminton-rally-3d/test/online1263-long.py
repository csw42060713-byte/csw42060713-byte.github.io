"""1:1 온라인 — 긴 랠리(10타 이상) + 상대 이탈 유예/기권 실측

  python3 test/online1263-long.py [--live]
"""
import argparse
import http.server
import json
import os
import socketserver
import threading
import time

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9097
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
ap.add_argument('--speed', type=float, default=4.0)
args = ap.parse_args()

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1263l&test=1'
else:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=1263l' % PORT

BOT = open(os.path.join(ROOT, 'test', '_bot.js'), encoding='utf-8').read()
STATE = """
() => { const S = window.__SR, G = S.G, m = G.match, O = window.__ONLINE;
  const res = document.getElementById('result');
  return { ph: G.phase, onl: O.state, pts: m ? [m.points.me, m.points.ai] : null,
           sets: m ? [m.sets.me, m.sets.ai] : null, ended: m ? !!m.ended : null,
           winner: m ? m.winner : null, rally: G.rallyShots || 0, best: (G.matchStats && G.matchStats.rallyBest) || 0,
           res: res ? !res.classList.contains('hidden') : null,
           banner: (document.getElementById('netbanner-txt') || {}).textContent || '',
           bannerShown: !document.getElementById('netbanner').classList.contains('hidden') }; }
"""
out = {}


def step_both(H, G, cap, mh, mg):
    H.evaluate(BOT, {'n': 1, 'miss': mh, 'cap': cap})
    G.evaluate(BOT, {'n': 1, 'miss': mg, 'cap': cap})


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    errs = []

    def mk():
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.goto(BASE, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(400)
        return pg

    H, G = mk(), mk()
    H.evaluate("() => window.__ONLINE.open()")
    H.wait_for_timeout(250)
    H.evaluate("() => window.__ONLINE._create()")
    time.sleep(2)
    code = H.evaluate("() => window.__ONLINE.code")
    G.evaluate("(c) => window.__ONLINE.open({ code: c })", code)
    time.sleep(2)
    G.evaluate("() => window.__ONLINE._toggleReady()")
    H.wait_for_timeout(200)
    H.evaluate("() => window.__ONLINE._toggleReady()")
    t0 = time.time()
    while time.time() - t0 < 20:
        step_both(H, G, 30, 0.03, 0.03)
        if H.evaluate("() => window.__ONLINE.state") == 'playing':
            break

    # ---- 긴 랠리 한 판 ----
    max_rally = 0
    ticks = 0
    while ticks < 24000:
        for _ in range(6):
            step_both(H, G, 30, 0.03, 0.03)
        ticks += 6
        s = H.evaluate(STATE)
        max_rally = max(max_rally, s['rally'])
        if s['best'] > max_rally:
            max_rally = s['best']
        if s['ph'] == 'over':
            break
        time.sleep(6 / 60.0 / args.speed)
    for _ in range(30):
        step_both(H, G, 30, 0.03, 0.03)
    hs, gs = H.evaluate(STATE), G.evaluate(STATE)
    out['longRally'] = {'maxRally': max_rally, 'hostBest': hs['best'], 'guestBest': gs['best'],
                        'hostSets': hs['sets'], 'guestSets': gs['sets'], 'ticks': ticks,
                        'sync': [hs['sets'][0], hs['sets'][1]] == [gs['sets'][1], gs['sets'][0]],
                        'hostWinner': hs['winner'], 'hostRes': hs['res'], 'guestRes': gs['res']}
    print('longRally', json.dumps(out['longRally'], ensure_ascii=False), flush=True)

    # ---- 이탈 유예 / 기권 ----
    # 재대결로 새 판을 시작한 뒤 게스트 페이지를 닫는다
    for pg in (G, H):
        pg.evaluate("() => { const b = document.querySelector('#rematch-btn'); const r = document.getElementById('result');"
                    " if (b && r && !r.classList.contains('hidden')) b.click(); }")
    t0 = time.time()
    while time.time() - t0 < 12:
        step_both(H, G, 20, 0.05, 0.05)
        if H.evaluate("() => window.__ONLINE.state") == 'playing':
            break
    started = H.evaluate("() => window.__ONLINE.state")
    time.sleep(0.4)
    G.close()
    t_leave = time.time()
    seen = []
    result_at = None
    while time.time() - t_leave < 14:
        H.evaluate(BOT, {'n': 1, 'miss': 0.05, 'cap': 6})
        time.sleep(1 / 60.0)
        st = H.evaluate(STATE)
        if not seen or seen[-1][1] != st['banner']:
            seen.append([round(time.time() - t_leave, 2), st['banner'], st['bannerShown']])
        if st['ph'] == 'over' and result_at is None:
            result_at = round(time.time() - t_leave, 2)
            break
    hs = H.evaluate(STATE)
    out['leave'] = {'stateBeforeLeave': started, 'bannerTimeline': seen[:6], 'resultAtSec': result_at,
                    'winner': hs['winner'], 'res': hs['res'], 'pts': hs['pts']}
    print('leave', json.dumps(out['leave'], ensure_ascii=False), flush=True)
    print('consoleErrors', errs[:6])
    with open(os.path.join(ROOT, 'online1263-long.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    browser.close()
