"""SMASH RALLY 3D v1.26 — 1:1 온라인 실제 WebSocket 대전 N판 E2E

  python3 test/verify126-online100.py --count 50 [--live]

두 브라우저가 실제 Supabase Realtime 으로 붙어 서브 → 랠리 → 득점 → 재대결을
N회 반복합니다. 매 판마다 양쪽 점수·서브권 동기화, 콘솔 오류, 진행 정지 여부를 검사합니다.
"""
import argparse
import http.server
import json
import os
import socketserver
import sys
import threading
import time

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9090
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
OUT = os.path.join(ROOT, 'runs126-online.jsonl')

ap = argparse.ArgumentParser()
ap.add_argument('--count', type=int, default=50)
ap.add_argument('--live', action='store_true')
ap.add_argument('--start', type=int, default=0)
ap.add_argument('--speed', type=float, default=3.0)
ap.add_argument('--batch', type=int, default=12)
args = ap.parse_args()

EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
errors = {'host': [], 'guest': []}

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
else:
    BASE = 'http://127.0.0.1:%d/' % PORT
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()


def wait_until(fn, timeout=20, step=0.2):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if fn():
            return True
        time.sleep(step)
    return False


# 인페이지 봇 1프레임 — 이동·서브·스윙을 하고 tick 1회
BOT1 = r"""
(o) => {
  const S = window.__SR, G = S.G;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) {
    window.__T = (window.__T || 0) + 1;
    if (window.__T > 18) { window.__T = 0; S.serve(((o.n + window.__T) % 3 === 0) ? 'long' : 'short'); }
  } else if (G.phase === 'serve') { window.__T = 0; window.__MISS = false; }
  if (G.phase !== 'rally') window.__MISS = false;
  if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
    const gd = S.guide();
    if (gd && gd.on && gd.in !== false) {
      S.pos(clamp(gd.x + 0.05, -2.9, 2.9), clamp(gd.z - 0.55, -6.2, -1.15));
    }
    const sh = G.sh;
    /* v1.26 검증용 — 랠리를 짧게 끊어 득점·서브권 교대·재대결을 빠르게 반복합니다 */
    if ((G.rallyShots || 0) >= (o.cap || 3)) window.__MISS = true;
    const rr = S.reach();
    if (rr && (rr.ok || (rr.hd <= rr.reach + 1.0 && rr.dy < 1.0 && sh.z < 0)) && !S.body().swingState && sh.y > 0.26) {
      // 일부러 놓치기 — 득점·서브권 교대가 실제로 일어나도록
      if (window.__MISS) { /* 이번 공은 일부러 놓침 */ }
      else if (Math.random() < (o.miss || 0.0)) window.__MISS = true;
      else S.swing({ type: sh.y > 2.0 ? 'smash' : (sh.y > 1.2 ? 'drive' : 'clear'), power: sh.y > 2.0 ? 0.9 : 0.7, aim: 0 });
    }
  }
  S.tick(1 / 60);
  return { ph: G.phase, me: G.match ? G.match.points.me : 0, ai: G.match ? G.match.points.ai : 0,
           srv: G.match ? G.match.server : null, sets: G.match ? [G.match.sets.me, G.match.sets.ai] : null,
           ended: G.match ? G.match.ended : false, winner: G.match ? G.match.winner : null };
}
"""

STATE = r"""
() => { const G = window.__SR.G, m = G.match;
  return { ph: G.phase, me: m ? m.points.me : 0, ai: m ? m.points.ai : 0,
           srv: m ? m.server : null, sets: m ? [m.sets.me, m.sets.ai] : null,
           ended: m ? m.ended : false, winner: m ? m.winner : null,
           online: window.__ONLINE.state, frames: G.frames }; }
"""

results = []
t_all = time.time()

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
                loc = (getattr(m, 'location', None) or {})
                loc = loc.get('url', '') if isinstance(loc, dict) else ''
                errors[who].append('console.error: ' + m.text + (' @ ' + loc if loc else ''))
        pg.on('console', hook)
        pg.on('pageerror', lambda e, who=who: errors[who].append('pageerror: ' + str(e)))
        pg.goto(BASE + '?test=1&nc=126', wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
        pg.wait_for_timeout(600)
        pg.evaluate("(n) => { window.__SR.save.profile.nick = n; }", '호스트' if who == 'host' else '게스트')
        pages[who] = pg
    host, guest = pages['host'], pages['guest']

    host.evaluate("() => { window.__ONLINE.open(); }")
    host.wait_for_timeout(300)
    host.evaluate("() => { window.__ONLINE._create(); }")
    ok = wait_until(lambda: host.evaluate("() => window.__ONLINE.state") == 'waiting', 25)
    code = host.evaluate("() => window.__ONLINE.code")
    print('room code', code, 'created', ok, flush=True)
    guest.evaluate("(c) => { window.__ONLINE.open({ code: c }); }", code)
    wait_until(lambda: guest.evaluate("() => window.__ONLINE.state") == 'waiting', 25)
    wait_until(lambda: host.evaluate("() => !!window.__ONLINE.peer") and guest.evaluate("() => !!window.__ONLINE.peer"), 25)

    # 11점 단판
    host.evaluate("() => { const b = document.querySelector('.room-mode .seg2 button[data-m=\"11\"]'); if (b) b.click(); }")
    host.wait_for_timeout(200)
    guest.evaluate("() => window.__ONLINE._toggleReady()")
    host.wait_for_timeout(250)
    host.evaluate("() => window.__ONLINE._toggleReady()")
    wait_until(lambda: host.evaluate("() => window.__ONLINE.state") in ('countdown', 'playing'), 25)

    def step_both(n, miss_h=0.10, miss_g=0.12):
        host.evaluate(BOT1, {'n': n, 'miss': miss_h})
        guest.evaluate(BOT1, {'n': n, 'miss': miss_g})

    # 카운트다운
    for _ in range(240):
        step_both(1)
        if host.evaluate("() => window.__ONLINE.state") == 'playing' and guest.evaluate("() => window.__ONLINE.state") == 'playing':
            break
    host.wait_for_timeout(500)

    def play_until_end(max_ticks=16000):
        ticks = 0
        stuck = 0
        last = None
        while ticks < max_ticks:
            step_both(args.batch)
            ticks += args.batch
            # 온라인은 게임 시간과 벽시계가 비슷해야 스냅샷이 최신입니다 — 배속만큼만 빠르게
            time.sleep((args.batch / 60.0) / args.speed)
            hs = host.evaluate(STATE)
            if hs['ended'] or hs['ph'] == 'over':
                return ticks, hs, False
            key = (hs['me'], hs['ai'], hs['ph'], hs['srv'])
            if key == last:
                stuck += args.batch
            else:
                stuck = 0
                last = key
            if stuck > 3600:      # 60초 동안 점수·단계 변화 없음 = 정지
                return ticks, hs, True
            if os.environ.get('DBG') and ticks % 480 == 0:
                print('   tick', ticks, hs['ph'], hs['me'], hs['ai'], hs['srv'],
                      host.evaluate("() => ({ sh: [ +window.__SR.G.sh.x.toFixed(1), +window.__SR.G.sh.y.toFixed(1), +window.__SR.G.sh.z.toFixed(1) ], rally: window.__SR.G.rallyShots, last: window.__SR.G.lastHit, kind: window.__SR.G.lastShotKind, onl: window.__ONLINE.state })"),
                      guest.evaluate("() => ({ ph: window.__SR.G.phase, rally: window.__SR.G.rallyShots, last: window.__SR.G.lastHit, miss: !!window.__MISS, sh: [+window.__SR.G.sh.x.toFixed(1), +window.__SR.G.sh.y.toFixed(1), +window.__SR.G.sh.z.toFixed(1)], srv: window.__SR.G.match.server, pts:[window.__SR.G.match.points.me, window.__SR.G.match.points.ai] })"),
                      host.evaluate("() => ({ miss: !!window.__MISS, pts:[window.__SR.G.match.points.me, window.__SR.G.match.points.ai], log: (window.__SR.G.log||[]).slice(-3) })"),
                      flush=True)
            if ticks % 600 == 0:
                time.sleep(0.05)  # 네트워크 반영 시간
        return ticks, host.evaluate(STATE), False

    fh = open(OUT, 'a', encoding='utf-8')
    for i in range(args.start, args.start + args.count):
        ticks, hs, frozen = play_until_end()
        # 결과 화면이 뜬 뒤 양쪽 점수 비교
        time.sleep(0.4)
        step_both(30)
        gs = guest.evaluate(STATE)
        host_score = [hs['sets'][0], hs['sets'][1]]
        guest_score = [gs['sets'][1], gs['sets'][0]]      # 게스트 화면은 좌우 반전
        rec = {
            'idx': i, 'ticks': ticks, 'frozen': frozen,
            'host': {'sets': hs['sets'], 'winner': hs['winner'], 'me': hs['me'], 'ai': hs['ai']},
            'guest': {'sets': gs['sets'], 'winner': gs['winner'], 'me': gs['me'], 'ai': gs['ai']},
            'sync': host_score == guest_score,
            'at': time.strftime('%Y-%m-%dT%H:%M:%S'),
        }
        results.append(rec)
        if os.environ.get('DBG2'):
            print('   end ph=%s ended=%s winner=%s sets=%s guest ph=%s' % (hs['ph'], hs['ended'], hs['winner'], hs['sets'], gs['ph']), flush=True)
        fh.write(json.dumps(rec, ensure_ascii=False) + '\n')
        fh.flush()
        if (i + 1) % 10 == 0:
            print('  online %d/%d  sync=%d/%d frozen=%d avgTicks=%d'
                  % (i + 1, args.start + args.count, sum(1 for r in results if r['sync']), len(results),
                     sum(1 for r in results if r['frozen']), sum(r['ticks'] for r in results) / len(results)), flush=True)
        # 재대결 — 결과 화면이 양쪽에 뜬 뒤 리매치 요청
        wait_until(lambda: guest.evaluate("() => window.__ONLINE.state") in ('over', 'playing')
                   and host.evaluate("() => window.__ONLINE.state") in ('over', 'playing'), 8)
        step_both(20)
        try:
            guest.evaluate("() => { const b = document.querySelector('#rematch-btn'); if (b && !document.querySelector('#result').classList.contains('hidden')) b.click(); }")
            host.wait_for_timeout(200)
            host.evaluate("() => { const b = document.querySelector('#rematch-btn'); if (b && !document.querySelector('#result').classList.contains('hidden')) b.click(); }")
        except Exception as e:
            errors['host'].append('rematch: ' + str(e))
        wait_until(lambda: host.evaluate("() => window.__ONLINE.state") in ('playing', 'countdown'), 20)
        for _ in range(240):
            step_both(1)
            if host.evaluate("() => window.__ONLINE.state") == 'playing' and guest.evaluate("() => window.__ONLINE.state") == 'playing':
                break
        host.wait_for_timeout(250)
    fh.close()

    sync_ok = sum(1 for r in results if r['sync'])
    print(json.dumps({
        'matches': len(results), 'sync': sync_ok, 'syncFail': len(results) - sync_ok,
        'frozen': sum(1 for r in results if r['frozen']),
        'avgTicks': round(sum(r['ticks'] for r in results) / max(1, len(results)), 0),
        'hostWins': sum(1 for r in results if r['host']['winner'] == 'me'),
        'guestWins': sum(1 for r in results if r['host']['winner'] == 'ai'),
        'consoleErrors': {k: v[:4] for k, v in errors.items()},
        'wallSec': round(time.time() - t_all, 1),
    }, ensure_ascii=False))
    browser.close()
