"""재대결 경계 상황 E2E — 이번 수정(v1.26.3)의 원인이던 상황을 실제 두 브라우저로 재현/검증

  python3 test/diag-rematch-edge.py

S1 결과 화면 직후 양쪽 동시 클릭
S2 한쪽만 클릭(상대는 4초 뒤에 응답)
S3 재대결 브로드캐스트 1회 유실 → 재전송으로 회복
S4 게스트가 옛 판을 끝내지 못한 채(점수 메시지 유실) 호스트가 새 판 시작 → 게스트도 새 판으로
"""
import http.server
import json
import os
import socketserver
import threading
import time

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9094
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
SPEED = 4.0
BATCH = 12

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
BOT = open(os.path.join(ROOT, 'test', '_bot.js'), encoding='utf-8').read()

STATE = """
() => { const S = window.__SR, G = S.G, m = G.match, O = window.__ONLINE;
  const res = document.getElementById('result');
  return { ph: G.phase, onl: O.state, role: O.role, round: O._round,
           pts: m ? [m.points.me, m.points.ai] : null, srv: m ? m.server : null,
           ended: m ? !!m.ended : null, res: res ? !res.classList.contains('hidden') : null,
           wm: O.willing.me, wp: O.willing.peer, cd: O._countStep,
           note: (document.getElementById('res-online') || {}).textContent || '' }; }
"""

out = {'scenarios': [], 'errors': {'host': [], 'guest': []}}


def wait_until(fn, timeout=20, step=0.1):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if fn():
            return True
        time.sleep(step)
    return False


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pages = {}
    for who in ('host', 'guest'):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.on('console', lambda m, who=who: out['errors'][who].append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e, who=who: out['errors'][who].append(str(e)))
        pg.goto(BASE + '?test=1&nc=edge', wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
        pg.wait_for_timeout(400)
        pg.evaluate("(n) => { window.__SR.save.profile.nick = n; }", '호스트' if who == 'host' else '게스트')
        pages[who] = pg
    host, guest = pages['host'], pages['guest']

    host.evaluate("() => window.__ONLINE.open()")
    host.wait_for_timeout(250)
    host.evaluate("() => window.__ONLINE._create()")
    wait_until(lambda: host.evaluate("() => window.__ONLINE.state") == 'waiting', 25)
    code = host.evaluate("() => window.__ONLINE.code")
    print('room', code, flush=True)
    guest.evaluate("(c) => window.__ONLINE.open({ code: c })", code)
    wait_until(lambda: guest.evaluate("() => window.__ONLINE.state") == 'waiting', 25)
    wait_until(lambda: host.evaluate("() => !!window.__ONLINE.peer") and guest.evaluate("() => !!window.__ONLINE.peer"), 25)
    guest.evaluate("() => window.__ONLINE._toggleReady()")
    host.wait_for_timeout(220)
    host.evaluate("() => window.__ONLINE._toggleReady()")

    def st():
        return host.evaluate(STATE), guest.evaluate(STATE)

    def pump(n):
        for _ in range(n):
            host.evaluate(BOT, {'n': 1, 'miss': 0.10, 'cap': 3})
            guest.evaluate(BOT, {'n': 1, 'miss': 0.12, 'cap': 3})

    def playing():
        h, g = st()
        return h['onl'] == 'playing' and g['onl'] == 'playing'

    def wait_playing(timeout=15):
        t0 = time.time()
        while time.time() - t0 < timeout:
            pump(2)
            if playing():
                return True
            time.sleep(0.03)
        return False

    def play_match(max_ticks=20000):
        ticks = 0
        while ticks < max_ticks:
            pump(BATCH)
            ticks += BATCH
            time.sleep((BATCH / 60.0) / SPEED)
            h, g = st()
            if h['ph'] == 'over':
                return ticks
        return ticks

    def click(pg):
        return pg.evaluate("() => { const b = document.querySelector('#rematch-btn'); const r = document.getElementById('result');"
                           " if (!b) return 'nobtn'; if (r && r.classList.contains('hidden')) return 'hidden'; b.click(); return 'clicked'; }")

    # 첫 판 시작
    wait_playing(20)
    print('first round', [s['onl'] for s in st()], flush=True)

    def record(name, ok, detail):
        out['scenarios'].append({'name': name, 'ok': ok, 'detail': detail})
        print(('PASS ' if ok else 'FAIL ') + name, json.dumps(detail, ensure_ascii=False), flush=True)

    # ---- S1: 결과 화면 직후 양쪽 동시 클릭 ----
    play_match()
    wait_until(lambda: st()[0]['res'] and st()[1]['res'], 10)
    pump(15)
    before = st()[0]['round']
    c = {'guest': click(guest), 'host': click(host)}
    ok = wait_playing(15)
    h, g = st()
    record('S1 동시 클릭', ok and h['pts'] == [0, 0] and g['pts'] == [0, 0] and h['round'] == before + 1,
           {'clicks': c, 'roundBefore': before, 'roundAfter': h['round'], 'pts': [h['pts'], g['pts']], 'onl': [h['onl'], g['onl']]})

    # ---- S2: 한쪽(호스트)만 클릭, 게스트는 4초 뒤 응답 ----
    play_match()
    wait_until(lambda: st()[0]['res'] and st()[1]['res'], 10)
    pump(15)
    c = {'host': click(host)}
    time.sleep(1.2)
    pump(20)
    gnote = st()[1]['note']
    c['guestAfter4s'] = 'pending'
    time.sleep(2.8)
    pump(20)
    c['guestAfter4s'] = click(guest)
    ok = wait_playing(15)
    h, g = st()
    record('S2 한쪽만 클릭 → 상대가 나중에 응답', ok and bool(gnote) and h['pts'] == [0, 0],
           {'clicks': c, 'guestNote': gnote, 'pts': [h['pts'], g['pts']], 'onl': [h['onl'], g['onl']]})

    # ---- S3: 재대결 브로드캐스트 1회 유실 → 재전송으로 회복 ----
    play_match()
    wait_until(lambda: st()[0]['res'] and st()[1]['res'], 10)
    pump(15)
    # 게스트의 첫 rematch 송신만 삼킨다
    guest.evaluate("""() => { const O = window.__ONLINE; window.__dropRematch = 1;
      const room = O.room; if (!room.__wrapped) { const s = room.send.bind(room); room.__wrapped = 1;
        room.send = (n, d, o) => { if (n === 'rematch' && window.__dropRematch) { window.__dropRematch = 0; return; } s(n, d, o); }; } }""")
    c = {'guest': click(guest)}
    time.sleep(1.8)
    pump(30)
    hmid = st()[0]
    c['host'] = click(host)
    ok = wait_playing(15)
    h, g = st()
    record('S3 재대결 요청 1회 유실 → 재전송 회복', ok and h['pts'] == [0, 0],
           {'clicks': c, 'hostNoteBeforeAnswer': hmid['note'], 'hostWp': hmid['wp'], 'pts': [h['pts'], g['pts']]})

    # ---- S4: 'start' 유실 → 게스트는 결과 화면에 남고, 재요청 시 방장이 start 재전송 ----
    play_match()
    wait_until(lambda: st()[0]['res'] and st()[1]['res'], 10)
    pump(15)
    # 게스트가 'start'를 못 듣는 상태로 만든 뒤 재대결 성사
    guest.evaluate("""() => { const O = window.__ONLINE; const orig = O._onMsg.bind(O); window.__dropStart = 1;
      O._onMsg = (n, d) => { if (window.__dropStart && n === 'start') return; orig(n, d); }; }""")
    c = {'guest': click(guest), 'host': click(host)}
    time.sleep(2.0)
    pump(30)
    hs1, gs1 = st()
    c['guestRetry'] = 'wait'
    # 게스트가 다시 누른다(화면이 남아 있으니 실제 사용자도 누를 수 있는 동작) → 방장이 start 재전송
    guest.evaluate("() => { window.__dropStart = 0; }")
    time.sleep(1.5)
    c['guestRetry'] = click(guest)
    ok = wait_playing(18)
    h, g = st()
    record('S4 start 유실 → 재요청 시 재전송으로 복구', ok and h['pts'] == [0, 0] and g['pts'] == [0, 0],
           {'hostAfterLostStart': [hs1['onl'], hs1['round']], 'guestAfterLostStart': [gs1['onl'], gs1['round'], gs1['res']],
            'clicks': c, 'round': [h['round'], g['round']], 'onl': [h['onl'], g['onl']], 'pts': [h['pts'], g['pts']]})

    print(json.dumps({'consoleErrors': {k: v[:5] for k, v in out['errors'].items()}}, ensure_ascii=False))
    with open(os.path.join(ROOT, 'diag-rematch-edge.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    browser.close()
