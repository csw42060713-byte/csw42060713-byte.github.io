"""재대결 전환 진단 — 1판 끝난 뒤 양쪽 클릭 타이밍별로 다음 판이 실제로 시작되는지 기록

  python3 test/diag-rematch.py --cycles 12

두 브라우저를 실제 Supabase Realtime 방에 붙이고, 매 판 종료 후
(1) 결과 화면이 뜬 시각, (2) 재대결 클릭 시각, (3) 온라인 상태 전이를 50~100ms 간격으로 남깁니다.
"""
import argparse
import http.server
import json
import os
import random
import socketserver
import threading
import time

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9091
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

ap = argparse.ArgumentParser()
ap.add_argument('--cycles', type=int, default=12)
ap.add_argument('--speed', type=float, default=4.0)
ap.add_argument('--batch', type=int, default=12)
ap.add_argument('--cap', type=int, default=3)
ap.add_argument('--seed', type=int, default=7)
ap.add_argument('--live', action='store_true')
args = ap.parse_args()
random.seed(args.seed)

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
else:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/' % PORT

BOT = open(os.path.join(ROOT, 'test', '_bot.js'), encoding='utf-8').read()

STATE = """
() => { const S = window.__SR, G = S.G, m = G.match, O = window.__ONLINE;
  const res = document.getElementById('result');
  return { ph: G.phase, onl: O.state, role: O.role, srv: m ? m.server : null,
           pts: m ? [m.points.me, m.points.ai] : null, sets: m ? [m.sets.me, m.sets.ai] : null,
           ended: m ? !!m.ended : null, res: res ? !res.classList.contains('hidden') : null,
           wm: O.willing.me, wp: O.willing.peer, peer: !!O.peer, cd: O._countStep,
           note: (document.getElementById('res-online')||{}).textContent || '',
           sh: G.sh ? [+G.sh.x.toFixed(2), +G.sh.y.toFixed(2), +G.sh.z.toFixed(2), !!G.sh.landed] : null,
           rally: G.rallyShots, taken: !!G.serveTaken }; }
"""


def wait_until(fn, timeout=20, step=0.1):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if fn():
            return True
        time.sleep(step)
    return False


report = {'cycles': [], 'errors': {'host': [], 'guest': []}}

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pages = {}
    for who in ('host', 'guest'):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = ctx.new_page()
        def hook(m, who=who):
            if m.type == 'error':
                report['errors'][who].append('console.error: ' + m.text)
        pg.on('console', hook)
        pg.on('pageerror', lambda e, who=who: report['errors'][who].append('pageerror: ' + str(e)))
        pg.goto(BASE + '?test=1&nc=diag', wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
        pg.wait_for_timeout(500)
        pg.evaluate("(n) => { window.__SR.save.profile.nick = n; }", '호스트' if who == 'host' else '게스트')
        pages[who] = pg
    host, guest = pages['host'], pages['guest']

    host.evaluate("() => window.__ONLINE.open()")
    host.wait_for_timeout(300)
    host.evaluate("() => window.__ONLINE._create()")
    wait_until(lambda: host.evaluate("() => window.__ONLINE.state") == 'waiting', 25)
    code = host.evaluate("() => window.__ONLINE.code")
    print('room', code, flush=True)
    guest.evaluate("(c) => window.__ONLINE.open({ code: c })", code)
    wait_until(lambda: guest.evaluate("() => window.__ONLINE.state") == 'waiting', 25)
    wait_until(lambda: host.evaluate("() => !!window.__ONLINE.peer") and guest.evaluate("() => !!window.__ONLINE.peer"), 25)
    host.evaluate("() => { const b = document.querySelector('.room-mode .seg2 button[data-m=\"11\"]'); if (b) b.click(); }")
    host.wait_for_timeout(200)
    guest.evaluate("() => window.__ONLINE._toggleReady()")
    host.wait_for_timeout(250)
    host.evaluate("() => window.__ONLINE._toggleReady()")

    def states():
        return host.evaluate(STATE), guest.evaluate(STATE)

    def both_playing():
        h, g = states()
        return h['onl'] == 'playing' and g['onl'] == 'playing' and h['ph'] != 'over' and g['ph'] != 'over'

    def pump(ticks, miss_h=0.10, miss_g=0.12):
        for _ in range(ticks):
            host.evaluate(BOT, {'n': 1, 'miss': miss_h, 'cap': args.cap})
            guest.evaluate(BOT, {'n': 1, 'miss': miss_g, 'cap': args.cap})

    def pump_play(max_ticks=20000):
        ticks = 0
        stuck = 0
        last = None
        while ticks < max_ticks:
            for _ in range(args.batch):
                host.evaluate(BOT, {'n': 1, 'miss': 0.10, 'cap': args.cap})
                guest.evaluate(BOT, {'n': 1, 'miss': 0.12, 'cap': args.cap})
            ticks += args.batch
            time.sleep((args.batch / 60.0) / args.speed)
            hs, gs = states()
            if hs['ph'] == 'over' and gs['ph'] == 'over':
                return ticks, False
            key = (hs['pts'], hs['ph'], hs['srv'])
            if key == last:
                stuck += args.batch
            else:
                stuck = 0
                last = key
            if stuck > 2400:
                return ticks, True
        return ticks, False

    def click_rematch(pg):
        return pg.evaluate("() => { const b = document.querySelector('#rematch-btn'); const r = document.getElementById('result');"
                           " if (!b) return 'nobtn'; if (r && r.classList.contains('hidden')) return 'hidden'; b.click(); return 'clicked'; }")

    # 첫 판 카운트다운
    for _ in range(500):
        pump(1)
        if both_playing():
            break
    print('start states', [s['onl'] for s in states()], flush=True)

    for c in range(args.cycles):
        ticks, frozen = pump_play()
        h0, g0 = states()
        prep = {'ticks': ticks, 'frozen': frozen, 'host': {k: h0[k] for k in ('ph', 'onl', 'res', 'pts', 'wm', 'wp')},
                'guest': {k: g0[k] for k in ('ph', 'onl', 'res', 'pts', 'wm', 'wp')}}
        if frozen:
            print('   STUCK mid-match', json.dumps(prep, ensure_ascii=False), flush=True)
        ok_res = wait_until(lambda: states()[0]['res'] and states()[1]['res'], 10)
        pump(20)
        h0, g0 = states()
        prep['resBoth'] = ok_res
        mode = ['guest_first', 'host_first', 'simul'][c % 3]
        delay = random.uniform(0.05, 1.2)
        tr = {}
        if mode == 'guest_first':
            tr['guest'] = click_rematch(guest)
            guest.wait_for_timeout(int(delay * 1000))
            tr['host'] = click_rematch(host)
        elif mode == 'host_first':
            tr['host'] = click_rematch(host)
            host.wait_for_timeout(int(delay * 1000))
            tr['guest'] = click_rematch(guest)
        else:
            tr['guest'] = click_rematch(guest)
            tr['host'] = click_rematch(host)
        seq = []
        ok = False
        t1 = time.time()
        while time.time() - t1 < 15:
            pump(4)
            hs, gs = states()
            seq.append([round(time.time() - t1, 2), hs['onl'], gs['onl'], hs['ph'], gs['ph'],
                        hs['pts'], gs['pts'], hs['wm'], hs['wp'], hs['note'][:24]])
            if hs['onl'] == 'playing' and gs['onl'] == 'playing' and hs['ph'] != 'over' and gs['ph'] != 'over' \
                    and hs['pts'] == [0, 0]:
                ok = True
                break
            time.sleep(0.05)
        rec = {'cycle': c, 'mode': mode, 'delay': round(delay, 2), 'prep': prep, 'clicks': tr, 'ok': ok,
               'seq': seq[:24], 'enter': seq[-1] if seq else None}
        report['cycles'].append(rec)
        print(json.dumps({'c': c, 'mode': mode, 'ok': ok, 'frozen': frozen, 'clicks': tr,
                          'host0': [h0['ph'], h0['onl'], h0['res'], h0['pts']], 'guest0': [g0['ph'], g0['onl'], g0['res'], g0['pts']],
                          'enter': seq[-1] if seq else None}, ensure_ascii=False), flush=True)
        if not ok:
            host.screenshot(path=os.path.join('/workspace/downloads', 'diag-rematch-fail-host-%d.png' % c))
            guest.screenshot(path=os.path.join('/workspace/downloads', 'diag-rematch-fail-guest-%d.png' % c))
            tr2 = {'guest': click_rematch(guest), 'host': click_rematch(host)}
            rec['reclick'] = tr2
            rec['recovered'] = wait_until(lambda: both_playing(), 12)
            print('   reclick', tr2, 'recovered', rec['recovered'], 'states', [s['onl'] for s in states()], flush=True)
        if not both_playing():
            print('   ABORT', flush=True)
            break

    print(json.dumps({'errors': {k: v[:6] for k, v in report['errors'].items()}}, ensure_ascii=False))
    with open(os.path.join(ROOT, 'diag-rematch.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    browser.close()
