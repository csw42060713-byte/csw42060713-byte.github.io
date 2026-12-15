"""v1.26.3 매일 점검 — 기본 플레이(3구간 스와이프 판정·런지) + 온라인 핑/보간 품질

  python3 test/daily1263.py [--live]

1) 3구간(앞·가운데·뒤) × 방향(위·아래·수평) × 세기(살짝·세게) 판정 매트릭스
   (기대값은 js/shotmap.js 의 설계 규칙 — 후위 드라이브 없음, 살짝은 드롭, 등)
2) 실제 캔버스 포인터 스와이프로 앞·가운데·뒤 각 1회 → 실제로 나온 구질
3) 조이스틱(#stick) 실제 입력 — 전위 런지 / 대각 런지
4) 1:1 온라인 랠리에서 핑·지터·보간 지연·상대 아바타 프레임 점프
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
PORT = 9096
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1263&test=1'
else:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=1263' % PORT

res = []


def check(name, ok, detail=''):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:300] if detail != '' else ''), flush=True)


SWIPE = """
async (o) => {
  const c = document.querySelector('canvas');
  const fire = (type, x, y) => c.dispatchEvent(new PointerEvent(type, {
    pointerId: 7, pointerType: 'touch', isPrimary: true, bubbles: true, cancelable: true,
    clientX: x, clientY: y,
  }));
  fire('pointerdown', o.x0, o.y0);
  const n = o.steps || 5;
  for (let i = 1; i <= n; i++) {
    await new Promise((r) => setTimeout(r, o.gap));
    fire('pointermove', o.x0 + ((o.x1 - o.x0) * i) / n, o.y0 + ((o.y1 - o.y0) * i) / n);
  }
  fire('pointerup', o.x1, o.y1);
  return true;
}
"""

BOT = open(os.path.join(ROOT, 'test', '_bot.js'), encoding='utf-8').read()

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    errs = []
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    page = ctx.new_page()
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.goto(BASE, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(700)

    # ---------- 1. 판정 매트릭스 ----------
    M = page.evaluate("""async () => {
      const m = await import('./js/shotmap.js');
      const zones = ['front', 'mid', 'rear'], dirs = ['up', 'down', 'flat'];
      const out = {};
      for (const z of zones) for (const d of dirs) {
        out[z + '/' + d] = [0.35, 0.9].map((q) => m.SHOT[m.classifyShot({ zone: z, dir: d, power: q, contactY: 1.9 })].label);
      }
      out['mid/down-low'] = [m.SHOT[m.classifyShot({ zone: 'mid', dir: 'down', power: 0.9, contactY: 1.2 })].label];
      return out;
    }""")
    expect = {
        'front/up': ['헤어핀', '언더'], 'front/down': ['푸시', '푸시'], 'front/flat': ['헤어핀', '푸시'],
        'mid/up': ['드롭', '클리어'], 'mid/down': ['드롭', '스매시'], 'mid/flat': ['드라이브', '드라이브'],
        'rear/up': ['드롭', '클리어'], 'rear/down': ['드롭', '스매시'], 'rear/flat': ['드롭', '스매시'],
        'mid/down-low': ['드라이브'],
    }
    bad = {k: {'got': v, 'want': expect.get(k)} for k, v in M.items() if expect.get(k) != v}
    noDriveInRear = all('드라이브' not in M['rear/' + d] for d in ('up', 'down', 'flat'))
    softDrop = M['mid/up'][0] == '드롭' and M['rear/up'][0] == '드롭' and M['rear/down'][0] == '드롭'
    check('1.1 3구간 스와이프 판정 매트릭스(앞·가운데·뒤 × 위·아래·수평 × 살짝·세게)',
          not bad and noDriveInRear and softDrop, {'matrix': M, 'mismatch': bad, 'rearNoDrive': noDriveInRear, 'softIsDrop': softDrop})

    # ---------- 2. 실제 스와이프 ----------
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); }")
    page.wait_for_timeout(300)

    def setup(zone_z):
        return page.evaluate("""(pz) => {
          window.__SR.setupRally({ px: 0.2, pz, x: 0.3, y: 1.7, z: pz + 0.55, vx: 0, vy: -0.6, vz: -0.3, shots: 3 });
          window.__SR.step(0.05);
          return { reach: window.__SR.reach(), ph: window.__SR.G.phase };
        }""", zone_z)

    shots = {}
    for zone, pz in (('front', -0.9), ('mid', -3.0), ('rear', -5.6)):
        for label, y0, y1 in (('up-strong', 320, 150), ('down-strong', 150, 320)):
            r = setup(pz)
            page.wait_for_timeout(40)
            page.evaluate(SWIPE, {'x0': 215, 'y0': y0, 'x1': 217, 'y1': y1, 'gap': 11, 'steps': 5})
            page.evaluate("() => window.__SR.step(0.3)")
            shots[zone + '/' + label] = {'shot': page.evaluate("() => window.__SR.lastShot()"),
                                         'reachOk': r['reach']['ok'], 'zone': page.evaluate("() => window.__SR.lastShotInfo()")}
    got = {k: (v['shot'] or {}).get('label') for k, v in shots.items()}
    want = {
        'front/up-strong': '언더', 'front/down-strong': '푸시',
        'mid/up-strong': '클리어', 'mid/down-strong': '스매시',
        'rear/up-strong': '클리어', 'rear/down-strong': '스매시',
    }
    bad2 = {k: {'got': got.get(k), 'want': v} for k, v in want.items() if got.get(k) != v}
    check('2.1 실제 캔버스 스와이프 → 구질(앞/가운데/뒤 × 위/아래)', not bad2,
          {'got': got, 'mismatch': bad2, 'reachOk': {k: v['reachOk'] for k, v in shots.items()}})

    # ---------- 3. 런지 (실제 조이스틱 입력) ----------
    STICK = """() => { const r = document.getElementById('stick').getBoundingClientRect();
      return { cx: r.left + r.width / 2, cy: r.top + r.height / 2, w: r.width }; }"""

    def lunge_case(dx, dy):
        return page.evaluate("""async (o) => {
          const c = document.querySelector('canvas');
          const S = window.__SR;
          S.setupRally({ px: 0, pz: -3.2, x: 0.3, y: 2.6, z: -1.4, vz: -2.2, shots: 8 });
          S.step(0.03);
          const st = S.state();
          S.P.slide = null; S.P.slideCd = 0;
          const fire = (type, x, y) => c.dispatchEvent(new PointerEvent(type, {
            pointerId: 3, pointerType: 'touch', isPrimary: true, bubbles: true, cancelable: true, clientX: x, clientY: y }));
          fire('pointerdown', o.cx, o.cy);
          for (let i = 1; i <= 6; i++) {
            await new Promise((r) => setTimeout(r, 14));
            fire('pointermove', o.cx + (o.dx * i) / 6, o.cy + (o.dy * i) / 6);
          }
          const peak = { lunge: 0, crouch: 0, step: null };
          for (let i = 0; i < 30; i++) {
            S.tick(1 / 60);
            const s = S.state();
            peak.lunge = Math.max(peak.lunge, s.p.lunge);
            peak.crouch = Math.max(peak.crouch, s.p.camCrouch || 0);
            if (s.slide) peak.step = 'slide';
          }
          const a = S.state();
          fire('pointerup', o.cx + o.dx, o.cy + o.dy);
          return { dx: +(a.p.x - st.p.x).toFixed(2), dz: +(a.p.z - st.p.z).toFixed(2),
                   lunge: +peak.lunge.toFixed(2), crouch: +peak.crouch.toFixed(2), slide: peak.step };
        }""", {'cx': dx[0], 'cy': dx[1], 'dx': dy[0], 'dy': dy[1]})

    sk = page.evaluate(STICK)
    fwd = lunge_case((sk['cx'], sk['cy']), (2, -(sk['w'] * 0.42)))
    check('3.1 전위 런지 — 스틱 앞으로 밀면 앞으로 나가고 런지 자세', fwd['dz'] > 0.35 and fwd['lunge'] > 0.2,
          {'stick': sk, **fwd})
    diag = lunge_case((sk['cx'], sk['cy']), (sk['w'] * 0.40, -(sk['w'] * 0.30)))
    check('3.2 대각 런지 — 스틱 대각으로 밀면 좌우+앞 동시 이동', abs(diag['dx']) > 0.15 and diag['dz'] > 0.15,
          {**diag})

    # ---------- 4. 온라인 핑·보간 ----------
    two = []
    for who in ('h', 'g'):
        c2 = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        c2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = c2.new_page()
        pg.on('pageerror', lambda e, who=who: errs.append(who + ' pageerror: ' + str(e)))
        pg.goto(BASE, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(400)
        two.append(pg)
    H, G = two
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
        H.evaluate(BOT, {'n': 1, 'miss': 0.1, 'cap': 3})
        G.evaluate(BOT, {'n': 1, 'miss': 0.12, 'cap': 3})
        if H.evaluate("() => window.__ONLINE.state") == 'playing':
            break
    samp = {'rtt': [], 'jit': [], 'delay': [], 'jump': []}
    prev = None
    t0 = time.time()
    while time.time() - t0 < 14:
        H.evaluate(BOT, {'n': 1, 'miss': 0.1, 'cap': 3})
        G.evaluate(BOT, {'n': 1, 'miss': 0.12, 'cap': 3})
        s = H.evaluate("""() => ({ rtt: window.__ONLINE.rtt, jit: window.__SR.G.online ? window.__SR.G.online.jit : null,
          delay: window.__SR.G.online ? window.__SR.G.online.interpDelay : null,
          ox: window.__SR.opponent.x, oz: window.__SR.opponent.z })""")
        if s['rtt'] is not None:
            samp['rtt'].append(round(s['rtt'], 1))
        if s['jit'] is not None:
            samp['jit'].append(round(s['jit'], 1))
        if s['delay'] is not None:
            samp['delay'].append(round(s['delay'] * 1000, 1))
        if prev is not None:
            samp['jump'].append(round(((s['ox'] - prev[0]) ** 2 + (s['oz'] - prev[1]) ** 2) ** 0.5, 3))
        prev = (s['ox'], s['oz'])
        time.sleep(1 / 60.0)

    def stat(a):
        if not a:
            return None
        b = sorted(a)
        return {'min': b[0], 'p50': b[len(b) // 2], 'p95': b[int(len(b) * 0.95)], 'max': b[-1], 'n': len(b)}
    jumps = samp['jump']
    big = [j for j in jumps if j > 0.35]
    check('4.1 온라인 핑·보간 — rtt/지터/보간 지연 수집', len(samp['rtt']) > 30,
          {'rtt': stat(samp['rtt']), 'jit': stat(samp['jit']), 'interpDelayMs': stat(samp['delay'])})
    check('4.2 상대 아바타 프레임 점프 0.35m 초과 없음(보간 튐)', len(big) == 0,
          {'frames': len(jumps), 'maxJump': max(jumps) if jumps else None, 'over35cm': len(big)})
    H.screenshot(path=os.path.join(OUT, 'v1263-online-host-390.png'))
    G.screenshot(path=os.path.join(OUT, 'v1263-online-guest-390.png'))

    check('5.1 콘솔·페이지 예외 0', len(errs) == 0, errs[:6])
    print(json.dumps({'pass': sum(1 for r in res if r['ok']), 'fail': sum(1 for r in res if not r['ok']), 'total': len(res),
                      'fails': [r['name'] for r in res if not r['ok']]}, ensure_ascii=False))
    with open(os.path.join(ROOT, 'daily1263.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    browser.close()
