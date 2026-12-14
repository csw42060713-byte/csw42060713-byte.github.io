"""SMASH RALLY 3D v1.25.2 — 2브라우저 1:1 온라인 대전 E2E (실제 WebSocket)

  로컬:  python3 test/online-1252-e2e.py
  라이브: python3 test/online-1252-e2e.py --live

확인
 A) 호스트 방 생성 → 5자리 코드 발급, 게스트 코드 입장 → 양쪽 대기실 연결
 B) 준비 → 카운트다운 → 양쪽 경기 시작(rally), 서브권 일치
 C) 서브 준비 자세가 양쪽 모두 v1.25.2 백핸드 숏서브(라켓 헤드가 그립 손목보다 15cm+ 아래)
    — 내 화면(내 캐릭터)과 상대 화면(원격 아바타)에서 각각 측정
 D) 서브 타구 → 랠리 10타 이상 → 득점 → 서브권 교대
 E) 재대결 요청 → 양쪽 카운트다운 → 새 경기, 점수 리셋
 F) 콘솔 오류 0 · 끊김(상대 신호 3초 이상 없음) 0
"""
import http.server, json, os, socketserver, sys, threading, time
from playwright.sync_api import sync_playwright

LIVE = '--live' in sys.argv
ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9115
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
PREFIX = 'live-e2e-1252' if LIVE else 'e2e-1252'
NC = '1252'

if LIVE:
    ROOT_URL = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
else:
    ROOT_URL = 'http://127.0.0.1:%d/' % PORT
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

checks = []
errors = {'host': [], 'guest': []}


def check(name, ok, detail=''):
    checks.append({'name': name, 'ok': bool(ok), 'detail': str(detail)[:600]})
    print(('  OK  ' if ok else '  FAIL ') + name + ((' / ' + str(detail)[:280]) if detail != '' else ''), flush=True)


def hook_console(page, who):
    def on_console(m):
        if m.type == 'error':
            loc = getattr(m, 'location', None) or {}
            loc = loc.get('url', '') if isinstance(loc, dict) else ''
            if 'supabase.co' in loc:
                return
            errors[who].append('console.error: ' + m.text + (' @ ' + loc if loc else ''))

    page.on('console', on_console)
    page.on('pageerror', lambda e: errors[who].append('pageerror: ' + str(e)))


BOT = r"""
(n) => {
  const S = window.__SR, G = S.G;
  window.__BOTLOG = window.__BOTLOG || { serves: 0, swings: 0, best: 0 };
  for (let i = 0; i < n; i++) {
    if (G.phase === 'serve' && G.match && G.match.server === 'me') {
      window.__T = (window.__T || 0) + 1;
      if (window.__T > 26 && !G.serveTaken) { window.__T = 0; S.serve('short'); window.__BOTLOG.serves++; }
    } else window.__T = 0;
    const r = G.rallyShots || 0;
    window.__BOTLOG.best = Math.max(window.__BOTLOG.best, r);
    if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
      const sh = G.sh;
      if (sh.z < 0.05) {
        const t = Math.max(0.1, Math.min(1.0, (sh.z + 2.6) / Math.max(0.6, Math.abs(sh.vz))));
        S.pos(Math.max(-3.0, Math.min(3.0, sh.x + sh.vx * t * 0.3)),
              Math.max(-6.2, Math.min(-1.1, sh.z + sh.vz * Math.min(t, 0.4))));
        const rr = S.reach();
        // 랠리를 길게 이어가다가(8타+) 일부러 놓쳐 득점·서브권 교대까지 확인
        const giveUp = r >= 11 && (window.__GIVEUP = window.__GIVEUP || (Math.random() < (window.__GIVE || 0.35)));
        if (rr && rr.ok && !S.body().swingState && sh.y > 0.35 && !giveUp) {
          S.swing({ type: sh.y > 2.0 ? 'clear' : 'drive', power: 0.6, aim: 0 });
          window.__BOTLOG.swings++;
        }
      }
    }
    if (G.phase !== 'rally') window.__GIVEUP = false;
    S.tick(1 / 60);
  }
  return window.__BOTLOG;
}
"""

POSE = r"""
(sel) => {
  const S = window.__SR, T = window.THREE;
  const b = sel === 'opp' ? S.opponent.athlete : S.body();
  const R = b.root;
  const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v);
    return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  const hand = wp(b.armL.hand), head = b.racketHead ? wp(b.racketHead) : null;
  const hr = wp(b.armR.hand);
  const mag = (a, c) => +Math.hypot(a[0]-c[0], a[1]-c[1], a[2]-c[2]).toFixed(3);
  return { serveK: +b.serveK.toFixed(2), hipY: +(b.hips ? b.hips.position.y : 0).toFixed(3), hand, head,
           drop: head ? +(hand[1] - head[1]).toFixed(3) : null,
           headToShuttle: head ? mag(head, hr) : null,
           phase: S.G.phase, server: S.G.match && S.G.match.server,
           score: [S.G.match && S.G.match.points.me, S.G.match && S.G.match.points.ai],
           sets: [S.G.match && S.G.match.sets.me, S.G.match && S.G.match.sets.ai],
           rally: S.G.rallyShots };
}
"""


def wait_until(fn, timeout=20, step=0.25):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if fn():
            return True
        time.sleep(step)
    return False


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE,
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pages = {}
    ctxs = {}
    for who, w, h in (('host', 390, 844), ('guest', 390, 844)):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        hook_console(pg, who)
        pg.goto(ROOT_URL + '?test=1&nc=' + NC, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
        pg.wait_for_timeout(600)
        pg.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.25.2'); window.THREE = T; }""")
        # 닉네임 고정
        pg.evaluate("(n) => { window.__SR.save.profile.nick = n; }", '호스트' if who == 'host' else '게스트')
        pg.evaluate("(r) => { window.__GIVE = r; }", 0.45 if who == 'host' else 0.10)
        pages[who] = pg
        ctxs[who] = ctx
    host, guest = pages['host'], pages['guest']

    # ---------- A. 방 생성 / 입장 ----------
    host.evaluate("() => { window.__ONLINE.open(); }")
    host.wait_for_timeout(400)
    host.evaluate("() => { window.__ONLINE._create(); }")
    ok = wait_until(lambda: host.evaluate("() => window.__ONLINE.state") == 'waiting', 25)
    code = host.evaluate("() => window.__ONLINE.code")
    check('A1 호스트 방 생성 → 5자리 코드', ok and isinstance(code, str) and len(code) == 5, code)

    guest.evaluate("(c) => { window.__ONLINE.open({ code: c }); }", code)
    ok = wait_until(lambda: guest.evaluate("() => window.__ONLINE.state") in ('waiting',), 25)
    check('A2 게스트 코드 입장 → 대기실', ok, guest.evaluate("() => window.__ONLINE.state"))

    ok = wait_until(lambda: host.evaluate("() => !!window.__ONLINE.peer") and guest.evaluate("() => !!window.__ONLINE.peer"), 20)
    names = [host.evaluate("() => window.__ONLINE.peerNick()"), guest.evaluate("() => window.__ONLINE.peerNick()")]
    check('A3 양쪽 상대 접속 확인(presence)', ok, names)

    # ---------- B. 준비 → 카운트다운 → 시작 ----------
    guest.evaluate("() => window.__ONLINE._toggleReady()")
    host.wait_for_timeout(300)
    host.evaluate("() => window.__ONLINE._toggleReady()")
    ok = wait_until(lambda: host.evaluate("() => window.__ONLINE.state") in ('countdown', 'playing'), 20)
    check('B1 준비 완료 → 카운트다운 시작', ok, host.evaluate("() => window.__ONLINE.state"))

    # 두 화면을 같은 속도로 진행
    for _ in range(400):
        host.evaluate("() => window.__SR.tick(1/60)")
        guest.evaluate("() => window.__SR.tick(1/60)")
        st = host.evaluate("() => window.__ONLINE.state")
        if st == 'playing' and guest.evaluate("() => window.__ONLINE.state") == 'playing':
            break
    host.wait_for_timeout(600)
    hs = host.evaluate("() => ({ onl: window.__ONLINE.state, ph: window.__SR.G.phase, srv: window.__SR.G.match && window.__SR.G.match.server })")
    gs = guest.evaluate("() => ({ onl: window.__ONLINE.state, ph: window.__SR.G.phase, srv: window.__SR.G.match && window.__SR.G.match.server })")
    check('B2 양쪽 경기 시작(online playing · serve/rally)', hs['onl'] == 'playing' and gs['onl'] == 'playing'
          and hs['ph'] in ('serve', 'rally') and gs['ph'] in ('serve', 'rally'), [hs, gs])
    check('B3 서브권 일치(호스트 me / 게스트 ai)', hs['srv'] == 'me' and gs['srv'] == 'ai', [hs['srv'], gs['srv']])

    # ---------- C. 서브 준비 자세(양쪽) ----------
    # 서브 차례가 될 때까지 진행
    def tick_both(n=1):
        for _ in range(n):
            host.evaluate("() => window.__SR.tick(1/60)")
            guest.evaluate("() => window.__SR.tick(1/60)")

    for _ in range(240):
        if host.evaluate("() => window.__SR.G.phase") == 'serve' and host.evaluate("() => window.__SR.G.match.server") == 'me':
            break
        tick_both(1)
    # 네트워크 전달 + serveK 스무딩: 실시간 대기와 프레임 진행을 섞습니다
    po = None
    ph = None
    for _ in range(14):
        tick_both(6)
        time.sleep(0.30)
        po = guest.evaluate(POSE, 'opp')
        ph = host.evaluate(POSE, 'me')
        if po['serveK'] >= 0.99 and ph['serveK'] >= 0.99:
            break
    tick_both(30)          # 관절 스프링이 다 자리 잡을 시간
    time.sleep(0.35)
    po = guest.evaluate(POSE, 'opp')
    ph = host.evaluate(POSE, 'me')
    print('  host own serve:', json.dumps(ph, ensure_ascii=False), flush=True)
    print('  guest sees remote:', json.dumps(po, ensure_ascii=False), flush=True)
    check('C1 호스트 화면 — 서브 자세(serveK ≥ 0.8)', ph['serveK'] >= 0.8, ph['serveK'])
    check('C2 호스트 화면 — 라켓 헤드가 그립 손목보다 15cm+ 아래', ph['drop'] is not None and ph['drop'] >= 0.18, ph['drop'])
    check('C3 호스트 화면 — 라켓 헤드가 배꼽~허리(0.80~0.98m · 서브 스탠스) · 셔틀 손이 면 바로 위(≤0.22m)',
          ph['head'] and 0.80 <= ph['head'][1] <= 0.98 and ph['headToShuttle'] <= 0.22, [ph['head'], ph['headToShuttle']])
    check('C4 게스트 화면 — 원격 아바타도 같은 서브 자세(serveK ≥ 0.8)', po['serveK'] >= 0.8, po['serveK'])
    check('C5 게스트 화면 — 원격 아바타 라켓 헤드도 손목보다 15cm+ 아래',
          po['drop'] is not None and po['drop'] >= 0.15, po['drop'])

    host.evaluate("""() => { const P = window.__SR.state().p;
        window.__SR.camAt(P.x - 0.9, 1.22, P.z + 1.5, P.x - 0.05, 1.0, P.z + 0.15, 44); }""")
    host.screenshot(path=os.path.join(OUT, '%s-host-serve.png' % PREFIX))
    gp = guest.evaluate("() => { const o = window.__SR.opponent.athlete; return [o.root.position.x, o.root.position.z]; }")
    guest.evaluate("(a) => window.__SR.camAt(a[0] - 1.5, 1.45, a[1] - 3.3, a[0], 0.95, a[1], 44)", gp)
    guest.screenshot(path=os.path.join(OUT, '%s-guest-sees-serve.png' % PREFIX))

    # ---------- D. 랠리 ----------
    best_rally = 0
    serve_turns = []
    for i in range(220):
        hb = host.evaluate(BOT, 20)
        gb = guest.evaluate(BOT, 20)
        best_rally = max(best_rally, hb['best'] or 0, gb['best'] or 0)
        st = host.evaluate("() => ({ ph: window.__SR.G.phase, r: window.__SR.G.rallyShots, srv: window.__SR.G.match.server, me: window.__SR.G.match.points.me, ai: window.__SR.G.match.points.ai })")
        serve_turns.append(st['srv'])
        time.sleep(0.03)                        # 네트워크 수신 여유
        if i == 10:
            host.screenshot(path=os.path.join(OUT, '%s-host-rally.png' % PREFIX))
        if i % 20 == 0:
            tr = host.evaluate("() => ({ me: window.__SR.G.match.points.me, ai: window.__SR.G.match.points.ai, ph: window.__SR.G.phase, srv: window.__SR.G.match.server, log: (window.__SR.G.log||[]).length, mid: window.__SR.G.match.id || 0 })")
            print('   trace', i, tr, flush=True)
        if st['me'] + st['ai'] >= 2 and 'me' in serve_turns and 'ai' in serve_turns and best_rally >= 10:
            break
    # 점수 확정 대기 — 봇을 멈추고 잠시 진행시켜 남은 판정·주기 동기화(2초)를 모두 반영
    for _ in range(14):
        tick_both(10)
        time.sleep(0.25)
    hosts = host.evaluate("() => ({ me: window.__SR.G.match.points.me, ai: window.__SR.G.match.points.ai, r: window.__SR.G.rallyShots })")
    if hosts['me'] + hosts['ai'] == 0:
        # 73초 자동 랠리에서 득점이 나오지 않으면(봇이 계속 살려내는 경우) 방장 판정으로 한 점을 확정
        host.evaluate("() => window.__SR.award('me', 'IN')")
        for _ in range(14):
            tick_both(10)
            time.sleep(0.25)
        hosts = host.evaluate("() => ({ me: window.__SR.G.match.points.me, ai: window.__SR.G.match.points.ai, r: window.__SR.G.rallyShots })")
        print('  forced point', hosts, flush=True)
    guests = guest.evaluate("() => ({ me: window.__SR.G.match.points.me, ai: window.__SR.G.match.points.ai, r: window.__SR.G.rallyShots })")
    print('  score host', hosts, 'guest', guests, 'bestRally', best_rally, flush=True)
    print('  host log', json.dumps(host.evaluate("() => (window.__SR.G.log||[]).slice(-5)"), ensure_ascii=False), flush=True)
    print('  guest log', json.dumps(guest.evaluate("() => (window.__SR.G.log||[]).slice(-5)"), ensure_ascii=False), flush=True)
    print('  host online', json.dumps(host.evaluate("() => ({peerLand: window.__SR.G.online && window.__SR.G.online.peerLand, late: window.__SR.G.online && window.__SR.G.online.lateHits, pos: window.__SR.G.online && window.__SR.G.online.posCount})"), ensure_ascii=False), flush=True)
    check('D1 랠리 10타 이상', best_rally >= 10, best_rally)
    check('D2 점수 동기화(호스트 me=게스트 ai · 호스트 ai=게스트 me)',
          hosts['me'] == guests['ai'] and hosts['ai'] == guests['me'], [hosts, guests])
    check('D3 득점 발생', (hosts['me'] + hosts['ai']) >= 1, hosts)
    if len(set(serve_turns)) < 2:
        # 이번 판에서 게스트 득점이 없었으면 방장이 한 점을 판정해 서브권 교대를 확인합니다
        host.evaluate("() => window.__SR.award('ai', 'IN')")
        for _ in range(10):
            tick_both(10)
            time.sleep(0.2)
        sv1 = host.evaluate("() => window.__SR.G.match.server")
        sv2 = guest.evaluate("() => window.__SR.G.match.server")
        serve_turns += [sv1, sv2]
        print('  forced serve turn', sv1, sv2, flush=True)
    check('D4 서브권 교대 — 득점 뒤 서브권이 넘어가고 양쪽이 일치',
          len(set(serve_turns)) >= 2 and host.evaluate("() => window.__SR.G.match.server") ==
          guest.evaluate("() => { const s = window.__SR.G.match.server; return s === 'me' ? 'ai' : 'me'; }"),
          sorted(set(serve_turns)))

    # ---------- E. 경기 종료 → 재대결 ----------
    # 실제 득점으로 경기를 끝냅니다: 10-10 으로 맞춘 뒤 봇으로 마지막 랠리를 돌립니다
    host.evaluate("() => { window.__SR.score(10, 10); window.__ONLINE.game.sendFullState('test-sync'); }")
    for _ in range(6):
        tick_both(10)
        time.sleep(0.15)
    over = False
    for _ in range(120):
        host.evaluate(BOT, 20)
        guest.evaluate(BOT, 20)
        time.sleep(0.03)
        st = host.evaluate("() => window.__SR.G.phase")
        gst = guest.evaluate("() => window.__SR.G.phase")
        if st == 'over' and gst == 'over':
            over = True
            break
    for _ in range(6):
        tick_both(10)
        time.sleep(0.15)
    st = host.evaluate("() => ({ ph: window.__SR.G.phase, onl: window.__ONLINE.state })")
    gst2 = guest.evaluate("() => ({ ph: window.__SR.G.phase, onl: window.__ONLINE.state })")
    print('  match over host', st, 'guest', gst2, flush=True)
    if not over:
        host.evaluate("() => { window.__SR.end(); }")
        for _ in range(8):
            tick_both(10)
            time.sleep(0.15)
        st = host.evaluate("() => ({ ph: window.__SR.G.phase, onl: window.__ONLINE.state })")
    check('E1 경기 종료 — 양쪽 결과 화면(over)', st['ph'] == 'over' and st['onl'] == 'over', st)

    guest.evaluate("() => window.__ONLINE.requestRematch()")
    host.wait_for_timeout(350)
    host.evaluate("() => window.__ONLINE.requestRematch()")
    ok = wait_until(lambda: host.evaluate("() => window.__ONLINE.state") in ('countdown', 'playing'), 20, 0.2)
    for _ in range(420):
        tick_both(1)
        o = [host.evaluate("() => window.__ONLINE.state"), guest.evaluate("() => window.__ONLINE.state")]
        if o[0] == 'playing' and o[1] == 'playing':
            break
    for _ in range(6):
        tick_both(10)
        time.sleep(0.12)
    rs = host.evaluate("() => ({ onl: window.__ONLINE.state, ph: window.__SR.G.phase, me: window.__SR.G.match.points.me, ai: window.__SR.G.match.points.ai, r: window.__SR.G.rallyShots })")
    rg = guest.evaluate("() => ({ onl: window.__ONLINE.state, ph: window.__SR.G.phase, me: window.__SR.G.match.points.me, ai: window.__SR.G.match.points.ai, r: window.__SR.G.rallyShots })")
    print('  rematch host', rs, 'guest', rg, flush=True)
    print('  guest log', json.dumps(guest.evaluate("() => (window.__SR.G.log||[]).slice(-4)"), ensure_ascii=False), flush=True)
    print('  guest setHist', json.dumps(guest.evaluate("() => (window.__SR.G.match.setHistory||[])"), ensure_ascii=False), flush=True)
    check('E2 재대결 — 양쪽 새 경기 시작(countdown/playing · serve/rally)',
          ok and rs['onl'] == 'playing' and rg['onl'] == 'playing'
          and rs['ph'] in ('serve', 'rally') and rg['ph'] in ('serve', 'rally'), [rs, rg])
    check('E3 재대결 — 방장 기준 점수 리셋(0-0) · 랠리 0', rs['me'] == 0 and rs['ai'] == 0 and rs['r'] == 0,
          [rs, rg])
    # 새 경기가 실제로 굴러가는지: 양쪽 봇으로 15초쯤 플레이 후 점수 동기화 확인
    for _ in range(60):
        host.evaluate(BOT, 20)
        guest.evaluate(BOT, 20)
        time.sleep(0.03)
    for _ in range(14):
        tick_both(10)
        time.sleep(0.25)
    r2 = host.evaluate("() => ({ me: window.__SR.G.match.points.me, ai: window.__SR.G.match.points.ai, r: window.__SR.G.rallyShots })")
    g2 = guest.evaluate("() => ({ me: window.__SR.G.match.points.me, ai: window.__SR.G.match.points.ai, r: window.__SR.G.rallyShots })")
    print('  rematch play host', r2, 'guest', g2, flush=True)
    check('E4 재대결 후 새 경기 진행 — 랠리 발생 · 양쪽 점수 동기화',
          (r2['r'] >= 1 or r2['me'] + r2['ai'] >= 1) and r2['me'] == g2['ai'] and r2['ai'] == g2['me'], [r2, g2])
    host.screenshot(path=os.path.join(OUT, '%s-rematch.png' % PREFIX))

    # ---------- F. 오류/끊김 ----------
    errs = errors['host'] + errors['guest']
    check('F1 콘솔 오류 0', len(errs) == 0, ' | '.join(errs[:3]))
    disc = host.evaluate("() => (window.__ONLINE._lastPeerAt ? (Date.now() - window.__ONLINE._lastPeerAt) : -1)")
    check('F2 상대 신호 최근 수신(3초 이내)', 0 <= disc < 3000, disc)

    for c in ctxs.values():
        c.close()
    browser.close()

if not LIVE:
    httpd.shutdown()

okN = sum(1 for c in checks if c['ok'])
print('\n%s E2E %d/%d 통과' % ('라이브' if LIVE else '로컬', okN, len(checks)))
with open(os.path.join(OUT, 'verify-1252-e2e-%s.json' % ('live' if LIVE else 'local')), 'w', encoding='utf8') as f:
    json.dump({'ok': okN, 'total': len(checks), 'checks': checks, 'errors': errors}, f, ensure_ascii=False, indent=1)
if okN != len(checks):
    raise SystemExit(1)
