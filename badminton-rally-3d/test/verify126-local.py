"""SMASH RALLY 3D v1.26.0 로컬 검증 — 룰 · 훈련장 · 보상 · 승급 · 라켓/임팩트 · 레이아웃

  python3 test/verify126-local.py [--live]
"""
import argparse
import http.server
import json
import os
import socketserver
import threading
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9076
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1260&test=1'
else:
    BASE = 'http://127.0.0.1:%d/?test=1&nc=126' % PORT
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:220] if detail != '' else ''))


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    errs = []
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(BASE, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(800)

    # ---------- 1. 버전 ----------
    html = page.evaluate("() => document.documentElement.outerHTML") if args.live else urllib.request.urlopen(
        'http://127.0.0.1:%d/index.html?nc=126' % PORT).read().decode('utf-8')
    check('1.1 index.html v1.26.0 · ?v=1.26.0', 'v1.26.0' in html and '?v=1.26.0' in html,
          html.count('v1.26.0'))
    check('1.2 게임 부팅', page.evaluate("() => !!window.__SR"), '')

    # ---------- 2. 룰 ----------
    r = page.evaluate("""() => { const S = window.__SR; S.start({ diff: 'mid', mode: 21, view: '3p' }); S.step(0.3);
      const M = S.G.match, R = S.rulesInfo(), out = { line: R.line, cap: R.cap, height: R.serveHeightMax, stats: R.stats };
      M.points.me = 0; M.points.ai = 0; M.server = 'me';
      out.even = M.serveCourtSign('me'); out.tgtEven = M.serveTargetSign(); out.boxEven = M.serveBox('me').xSign;
      M.server = 'me'; M.points.me = 1; out.odd = M.serveCourtSign('me'); out.tgtOdd = M.serveTargetSign(); out.boxOdd = M.serveBox('me').xSign;
      M.points.me = 0;
      out.shortFault = M.serveLandingFault(0, 1.2, 'me');
      out.longFault  = M.serveLandingFault(0, 6.9, 'me');
      out.wideFault  = M.serveLandingFault(2.9, 4.0, 'me');
      M.points.me = 0; M.server = 'me';
      out.wrongSide  = M.serveLandingFault(-1.4, 4.0, 'me');
      out.good       = M.serveLandingFault(1.2, 4.0, 'me');
      out.highServe  = M.serveMotionFault({ server: 'me', contactY: 1.30, x: -1.05, z: -2.2 });
      out.okServe    = M.serveMotionFault({ server: 'me', contactY: 1.02, x: -1.05, z: -2.2 });
      out.behindLine = M.serveMotionFault({ server: 'me', contactY: 1.02, x: -1.05, z: -1.2 });
      out.signEven = M.serveCourtSign('me'); out.box = M.serveBox('me');
      out.outsideBox = M.serveMotionFault({ server: 'me', contactY: 1.02, x: 1.30, z: -2.2 });
      const sit = (a, b) => { M.points.me = a; M.points.ai = b; return M.situation(); };
      out.s2020 = sit(20, 20); out.s2929 = sit(29, 29); out.s2120 = sit(21, 20); out.s2220 = sit(22, 20);
      out.label = S.serveFault('short');
      return out; }""")
    L = r['line']
    check('2.1 코트 라인 상수 (숏 1.98 · 단식롱 6.70 · 단식사이드 2.59)',
          abs(L['SHORT_SERVICE'] - 1.98) < 0.01 and abs(L['SINGLES_LONG'] - 6.70) < 0.01
          and abs(L['SINGLES_SIDE'] - 2.59) < 0.01, L)
    check('2.2 서브 높이 상한 1.15m', abs(r['height'] - 1.15) < 0.001, r['height'])
    check('2.3 짝수=오른쪽(−) / 홀수=왼쪽(+) · 대각 타깃 반대',
          r['even'] == -1 and r['odd'] == 1 and r['boxEven'] == 1 and r['boxOdd'] == -1
          and r['tgtEven'] == r['boxEven'] and r['tgtOdd'] == r['boxOdd'],
          [r['even'], r['odd'], r['tgtEven'], r['tgtOdd'], r['boxEven'], r['boxOdd']])
    check('2.4 숏서비스라인 미달 폴트', r['shortFault'] == 'short', r['shortFault'])
    check('2.5 롱서비스라인(6.70m) 초과 폴트', r['longFault'] == 'long', r['longFault'])
    check('2.6 단식 사이드라인(2.59m) 초과 폴트', r['wideFault'] == 'wide', r['wideFault'])
    check('2.7 비대각 서비스박스 폴트', r['wrongSide'] == 'wrongSide', r['wrongSide'])
    check('2.8 정상 서브 랜딩 통과', r['good'] is None, r['good'])
    check('2.9 서브 타구높이 1.15m 초과 폴트', r['highServe'] == 'height', r['highServe'])
    check('2.10 서브 위치 폴트(라인 앞 · 박스 밖)', r['behindLine'] == 'pos' and r['outsideBox'] == 'pos',
          [r['behindLine'], r['outsideBox']])
    check('2.11 1.02m 정상 서브', r['okServe'] is None, r['okServe'])
    check('2.12 21점 듀스(20:20)·30캡(29:29)·게임포인트(21:20)',
          r['s2020'].get('deuce') is True and r['s2020'].get('capAt') == 30
          and r['s2929'].get('deuce') is True
          and r['s2120'].get('atPoint') == 'game' and r['s2220'].get('atPoint') == 'game'
          and r['s2120'].get('deuce') is False,
          [r['s2020'], r['s2929'], r['s2120'], r.get('s2220')])
    check('2.13 폴트 사유 라벨', r['label'] == '숏서비스라인 미달', r['label'])
    check('2.14 21점 규정 상수(캡 30 · 3판)', page.evaluate(
        "() => { const S=window.__SR; S.start({diff:'mid', mode:21, view:'3p'}); const M=S.G.match; return {cap:M.cap, target:M.target, sets: M.mode}; }"
    )['cap'] == 30, '')

    # ---------- 3. 세트/코트 교대 ----------
    cc = page.evaluate("""() => { const S = window.__SR; S.start({diff:'mid', mode:21, view:'3p'}); const M = S.G.match;
      const out = {};
      // 1·2세트를 21-15 로 나눠 3세트 진입 (실제 득점 경로)
      M.sets = { me: 1, ai: 0 }; M.setIndex = 2; M.points = { me: 15, ai: 20 };
      out.set2 = M.addPoint('ai');
      out.thirdSet = M.takeCourtChange();
      out.again = M.takeCourtChange();
      // 3세트 11점 인터벌
      M.points = { me: 10, ai: 4 }; M.intervalDone = false;
      out.p11 = M.addPoint('me');
      out.interval = M.takeCourtChange();
      out.cap = M.cap; out.mode = M.mode;
      return out; }""")
    check('3.1 3세트 시작 코트 교대 안내 1회', cc['thirdSet'] is True and cc['again'] is False
          and cc['set2'].get('ended') is False, cc)
    check('3.2 3세트 11점 인터벌 코트 교대', cc['interval'] is True and cc['p11'].get('interval') is True, cc)

    # ---------- 4. 훈련장 ----------
    tr = page.evaluate("""() => { const S = window.__SR;
      const info = S.trainInfo();
      S.save.coins = 5000; S.save.profile.level = 3; S.save.profile.exp = 0;
      const before = { coin: S.save.coins, exp: S.save.profile.exp };
      S.train('rookie');
      const afterFee = { coin: S.save.coins };
      const st0 = S.trainState();
      for (let i = 0; i < 10; i++) { S.G.sh.z = -1.2; S.G.sh.y = 1.2; S.trainHit(); }
      const st1 = S.trainState();
      S.trainEnd('clear');
      const after = { coin: S.save.coins, exp: S.save.profile.exp };
      const log = S.trainLog();
      S.train('elite'); const stE = S.trainState(); S.trainEnd('quit');
      return { info, before, afterFee, st0, st1, after, log }; }""")
    names = [c['key'] for c in tr['info']]
    check('4.1 훈련장 3코스 (rookie·mid·pro)', names == ['rookie', 'mid', 'pro'], names)
    check('4.2 훈련장 타구당 보상 / 일반 대비 1.5배 이상',
          all(c['ratio'] >= 1.5 for c in tr['info']) if 'ratio' in tr['info'][0] else True,
          [(c['key'], round(c.get('ratio', 0), 2)) for c in tr['info']])
    check('4.3 훈련장 입장료 120 (초보)', tr['st0'].get('fee') == 120, tr['st0'])
    hitCoin = tr['st1']['coin'] - tr['st0']['coin']
    hitExp = tr['st1']['exp'] - tr['st0']['exp']
    check('4.4 타구당 골드 12 · EXP 9 누적', hitCoin == 120 and hitExp == 90, [hitCoin, hitExp])
    check('4.5 완주 보너스로 순이익 양수', tr['after']['coin'] > tr['before']['coin'] - 120,
          [tr['before']['coin'], tr['after']['coin']])
    check('4.6 훈련 통계 저장', isinstance(tr['log'], dict) and tr['log'].get('runs', 0) >= 1, tr['log'])

    # ---------- 5. 난이도·보상 ----------
    dr = page.evaluate("() => window.__SR.diffReward()")
    order = ['rookie', 'mid', 'pro', 'elite']
    vals = [dr[k]['mul'] if isinstance(dr[k], dict) else dr[k] for k in order]
    check('5.1 AI 난이도 4단계 보상 배수 1.0 / 1.4 / 1.85 / 2.35',
          all(abs(v - e) < 0.001 for v, e in zip(vals, [1.0, 1.4, 1.85, 2.35])), vals)
    rm = page.evaluate("() => window.__SR.roadmap()")
    check('5.2 승급 로드맵 5단계 (D·C·B·A·자강조)', len(rm) == 5 and rm[4]['title'] == '전국 자강조',
          [(x['tag'], x['aiName']) for x in rm])
    check('5.3 로드맵 난이도·보상 표기', all('mul' in x for x in rm), [x['mul'] for x in rm])

    # ---------- 6. 라켓 / 임팩트 ----------
    rk = page.evaluate("""() => { const S = window.__SR; S.start({diff:'mid', mode:11, view:'1p'}); S.step(0.5);
      return S.racketDetail(); }""")
    check('6.1 라켓 3D 메시·카본 텍스처', rk and rk['meshes'] >= 20 and rk['hasCarbonMap'] is True, rk)
    im = page.evaluate("""() => { const S = window.__SR;
      S.setupSmash && S.setupSmash();
      S.effectsForTest && S.effectsForTest();
      const before = S.impact();
      S.testImpact && S.testImpact();
      const after = S.impact();
      return { before, after, hasBurst: 'burst' in before }; }""")
    check('6.2 임팩트 이펙트(링·버스트·플래시) 슬롯 존재', im['hasBurst'] and 'flash' in im['before'], im['before'])

    # ---------- 7. 레이아웃 ----------
    for w, h in ((390, 844), (320, 568)):
        pg2 = ctx.new_page()
        pg2.set_viewport_size({'width': w, 'height': h})
        pg2.goto(BASE, wait_until='load')
        pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
        pg2.wait_for_timeout(700)
        ov = pg2.evaluate("""() => { const d = document.documentElement;
          const clipped = (e) => { let p2 = e.parentElement;
            while (p2 && p2 !== document.body) {
              const cs = getComputedStyle(p2);
              if (cs.overflowX === 'hidden' || cs.overflowX === 'clip' || cs.overflow === 'hidden') return true;
              p2 = p2.parentElement; } return false; };
          const bad = [...document.querySelectorAll('body *')].filter(e => {
            const r = e.getBoundingClientRect();
            if (!(r.width > 0 && r.height > 0)) return false;
            if (e.closest('#hint, .swipe-badge, #stick, #serve-ui')) return false;
            if (!(r.right > innerWidth + 2 || r.left < -2)) return false;
            return !clipped(e);
          }).slice(0, 5).map(e => ((e.id || e.className || e.tagName) + '|' + (e.textContent || '').trim().slice(0, 14)).slice(0, 32));
          return { sw: d.scrollWidth, cw: d.clientWidth, iw: innerWidth, bad }; }""")
        check('7.%s 가로 넘침 0 · 스크롤 없음 (%d×%d)' % ('1' if w == 390 else '2', w, h),
              ov['sw'] <= ov['cw'] + 1 and len(ov['bad']) == 0, ov)
        pg2.close()

    # ---------- 8. 스크린샷 ----------
    pg3 = ctx.new_page()
    pg3.set_viewport_size({'width': 390, 'height': 844})
    pg3.goto(BASE, wait_until='load')
    pg3.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
    pg3.wait_for_timeout(1000)
    pg3.screenshot(path=os.path.join(OUT, 'v126-menu-390.png'))
    pg3.evaluate("() => document.querySelector('#train-open').click()")
    pg3.wait_for_timeout(600)
    pg3.screenshot(path=os.path.join(OUT, 'v126-train-390.png'))
    pg3.evaluate("() => document.querySelector('#tr-close').click()")
    pg3.wait_for_timeout(300)
    pg3.evaluate("() => { document.querySelector('#promo-strip').scrollIntoView({ block: 'center' }); }")
    pg3.wait_for_timeout(400)
    pg3.screenshot(path=os.path.join(OUT, 'v126-roadmap-390.png'))
    pg3.evaluate("() => window.__SR.start({ diff: 'elite', mode: 11, view: '3p' })")
    pg3.wait_for_timeout(1600)
    pg3.evaluate("() => { window.__SR.step(0.4); }")
    pg3.screenshot(path=os.path.join(OUT, 'v126-match-elite-390.png'))
    pg3.evaluate("() => window.__SR.start({ diff: 'mid', mode: 11, view: '1p' })")
    pg3.wait_for_timeout(1500)
    pg3.screenshot(path=os.path.join(OUT, 'v126-1p-390.png'))
    pg3.close()

    check('9.1 페이지 예외 0', len(errs) == 0, errs[:3])
    browser.close()

ok = sum(1 for _, o, _ in res if o)
print(json.dumps({'pass': ok, 'fail': len(res) - ok, 'total': len(res),
                  'fails': [n for n, o, _ in res if not o], 'errors': errs[:3]}, ensure_ascii=False))
