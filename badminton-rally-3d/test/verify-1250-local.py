"""SMASH RALLY 3D v1.25.0 검증 — 구질(뒤·점프 드라이브 제거) · 런지 · 머리 · 서브/리시브 자세

  로컬:  python3 test/verify-1250-local.py
  라이브: python3 test/verify-1250-local.py --live

확인
 A) 버전(index.html · main.js?v= · package.json 1.25.0)
 B) 게임이 부팅되고 콘솔 오류 0 · 가로 넘침 0
 C) 서브 자세 — 엇갈린 스탠스(비라켓 발 앞) · 라켓 몸 앞 · 라켓 높이 · 셔틀 든 손
 D) 리시브 자세 — 무릎 낮춤 · 앞발 무게 · 라켓 네트 높이 앞 · 머리 고정
 E) 런지 자세 — 앞 무릎 깊게 · 뒷다리 펴짐 · 골반 낮아짐 · 라켓팔 전방
 F) 머리 움직임 — 시선 따라가되 목 범위(±0.95rad) 안 · 스윙 중에도 유지
 G) 실제 플레이 — 대각선 전위 런지 스텝이 발동하고 2단 리커버리로 돌아온다
 H) 실제 플레이 — 상대 서브 때 리시브 자세, 내 서브 때 서브 자세
 I) 구질 — 브라우저에서도 뒤·점프살짝 드라이브 0건
"""
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

LIVE = '--live' in sys.argv
ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9093
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
PREFIX = 'live-1250' if LIVE else 'local-1250'

import urllib.request

if LIVE:
    ROOT_URL = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ROOT_URL
else:
    ROOT_URL = 'http://127.0.0.1:%d/' % PORT
    BASE = ROOT_URL
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

errors = []
checks = []


def check(name, ok, detail=''):
    checks.append({'name': name, 'ok': bool(ok), 'detail': str(detail)[:600]})
    print(('  OK  ' if ok else '  FAIL ') + name + ((' / ' + str(detail)[:260]) if detail != '' else ''), flush=True)


def fetch(path):
    sep = '&' if '?' in path else '?'
    req = urllib.request.Request(ROOT_URL + path + sep + 'nc=1250',
                                 headers={'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


idx = fetch('index.html')
pkg = json.loads(fetch('package.json'))
mainjs = fetch('js/main.js')
athjs = fetch('js/athlete.js')
shotjs = fetch('js/shotmap.js')

check('버전 index.html v1.25.0', '<span>v1.25.0</span>' in idx, '')
check('버전 main.js?v=1.25.0 로딩', 'js/main.js?v=1.25.0' in idx, '')
check('버전 package.json 1.25.0', pkg.get('version') == '1.25.0', pkg.get('version'))
check('버전 내부 import 캐시 키 ?v=1.25.0 (1.24.2 잔여 없음)',
      '?v=1.24.2' not in mainjs and '?v=1.24.2' not in athjs and '?v=1.24.2' not in idx, '')
check('shotmap — 후위 드라이브 분기 제거', "if (dir === 'flat') {\n    if (!strong) return cross ? 'crossDrop' : 'drop';\n    return 'smash';" in shotjs, '')
check('main.js — 대각 런지(fwdFrac)', 'fwdFrac > 0.32' in mainjs, '')
check('main.js — 2단 런지 리커버리', 'P.lungeHold' in mainjs and 'dt * 1.7' in mainjs, '')
check('athlete.js — 리시브 자세(recvK)', 'recvK' in athjs and 'this.recvK' in athjs, '')

EXT = ('supabase.co', 'google-analytics', 'googletag', 'fonts.g', 'jsdelivr')


def on_console(m):
    if m.type == 'error':
        loc = getattr(m, 'location', None) or {}
        loc = loc.get('url', '') if isinstance(loc, dict) else ''
        if not any(x in loc or x in m.text for x in EXT):
            errors.append('console.error: ' + m.text + (' @ ' + loc if loc else ''))


# ---------- 계측 JS ----------
MEASURE = r"""
() => {
  const S = window.__SR, b = S.body(), R = b.root;
  const wp = (o) => { const v = new THREE.Vector3(); o.getWorldPosition(v);
    return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  const legAnk = (o) => wp(o.ankle);
  const head = b.head.rotation;
  return {
    rootY: R.rotation.y,
    hipY: +b.hips.position.y.toFixed(3),
    hipRotX: [+b.legL.hip.rotation.x.toFixed(3), +b.legR.hip.rotation.x.toFixed(3)],
    knee: [+b.legL.knee.rotation.x.toFixed(3), +b.legR.knee.rotation.x.toFixed(3)],
    ankleL: legAnk(b.legL), ankleR: legAnk(b.legR),
    stance: +Math.hypot(legAnk(b.legL)[0] - legAnk(b.legR)[0], legAnk(b.legL)[2] - legAnk(b.legR)[2]).toFixed(3),
    stanceZ: +(legAnk(b.legR)[2] - legAnk(b.legL)[2]).toFixed(3),
    heel: [+b.heelL.toFixed(2), +b.heelR.toFixed(2)],
    head: { y: +head.y.toFixed(3), x: +head.x.toFixed(3), z: +head.z.toFixed(3) },
    torso: [+b.torso.rotation.x.toFixed(3), +b.torso.rotation.y.toFixed(3)],
    gaze: [+b.gazeYaw.toFixed(3), +b.gazePitch.toFixed(3)],
    racketHead: b.racketHead ? wp(b.racketHead) : null,
    handL: wp(b.armL.hand), handR: wp(b.armR.hand),
    armL: [+b.armL.shoulder.rotation.x.toFixed(2), +b.armL.shoulder.rotation.z.toFixed(2), +b.armL.elbow.rotation.x.toFixed(2)],
    armR: [+b.armR.shoulder.rotation.x.toFixed(2), +b.armR.shoulder.rotation.z.toFixed(2), +b.armR.elbow.rotation.x.toFixed(2)],
    serveK: +b.serveK.toFixed(2), recvK: +b.recvK.toFixed(2), lungeK: +b.lunge.toFixed(2),
    foot: { kind: S.P.stepKind, t: +(S.P.stepT || 0).toFixed(2) },
    lunge: +(S.P.lunge || 0).toFixed(2),
    phase: S.G.phase, server: S.G.match && S.G.match.server,
    shop: S.save.settings.view3p,
  };
}
"""

SHOTCHECK = r"""
async () => {
  const m = await import('./js/shotmap.js?v=1.25.0');
  const rear = [], airSoft = [];
  for (const air of [false, true]) for (const zone of ['front', 'mid', 'rear']) for (const dir of ['up', 'down', 'flat'])
    for (const power of [0.2, 0.4, 0.55, 0.7, 0.9]) for (const aim of [0, 0.7, -0.7]) for (const contactY of [0.9, 1.4, 2.2]) {
      const k = m.classifyShot({ air, zone, dir, power, aim, contactY });
      if (zone === 'rear' && k === 'drive') rear.push({ air, dir, power, contactY });
      const strong = power >= (dir === 'down' ? m.POWER_STRONG_DOWN : (dir === 'flat' ? m.POWER_STRONG_FLAT : m.POWER_STRONG_UP));
      if (air && !strong && k === 'drive') airSoft.push({ zone, dir, power });
    }
  return { rear: rear.length, airSoft: airSoft.length,
    jumpSoftFlat: m.classifyShot({ air: true, zone: 'mid', dir: 'flat', power: 0.4 }),
    rearFlatHard: m.classifyShot({ zone: 'rear', dir: 'flat', power: 0.95 }) };
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE,
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for w, h, tag in ((390, 844, '390'), (320, 568, '320')):
        ctx = browser.new_context(viewport={'width': w, 'height': h},
                                  device_scale_factor=2 if w == 390 else 1,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        page = ctx.new_page()
        page.on('console', on_console)
        page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        page.add_init_script('window.THREE_PROBE = 1;')
        url = BASE + '?test=1&nc=1250'
        page.goto(url, wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
        page.wait_for_timeout(1200)
        # THREE 전역이 없으면 모듈 스코프에서 가져옵니다
        page.evaluate("""async () => {
          const T = await import('./vendor/three.module.js?v=1.25.0');
          window.THREE = T;
        }""")
        boot = page.evaluate("() => ({ boot: !!window.__SR_BOOTED, err: window.__SR.errors ? window.__SR.errors() : null, "
                             "docW: document.documentElement.scrollWidth, vw: innerWidth })")
        check('[%s] 부팅' % tag, boot['boot'] is True, boot)
        check('[%s] 게임 내부 오류 0' % tag, not boot['err'], boot['err'])
        check('[%s] 가로 넘침 0' % tag, boot['docW'] <= w + 1, boot['docW'])

        shot = page.evaluate(SHOTCHECK)
        print('  shot:', json.dumps(shot, ensure_ascii=False), flush=True)
        check('[%s] 구질 — 뒤에서 드라이브 0건' % tag, shot['rear'] == 0, shot['rear'])
        check('[%s] 구질 — 점프 살짝 드라이브 0건' % tag, shot['airSoft'] == 0, shot['airSoft'])
        check('[%s] 구질 — 점프 수평 살짝 = 점프 드롭' % tag, shot['jumpSoftFlat'] == 'jumpDrop', shot['jumpSoftFlat'])
        check('[%s] 구질 — 뒤 수평 세게 = 스매시' % tag, shot['rearFlatHard'] == 'smash', shot['rearFlatHard'])

        if tag == '390':
            page.screenshot(path=os.path.join(OUT, '%s-menu-390.png' % PREFIX))
            page.evaluate("() => { window.__SR.start({ diff: 'rookie', view: '3p' }); }")
            page.evaluate("() => { window.__SR.step(1.0); }")
            st0 = page.evaluate("() => window.__SR.state()")
            check('시합 시작(3인칭)', st0['phase'] in ('serve', 'rally', 'point'), st0['phase'])

            CX, CZ = st0['p']['x'], st0['p']['z']
            # ---- 서브 자세 ----
            page.evaluate("() => { window.__SR.testServe(); }")
            page.evaluate("() => { window.__SR.step(1.2); }")
            page.evaluate("""() => { window.__SR.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0,
                ready: 1, crouch: 0.34 }, 40); }""")
            idle = page.evaluate(MEASURE)
            page.evaluate("""() => window.__SR.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0,
                ready: 1, crouch: 0.14, serveHold: true }, 44)""")
            srv = page.evaluate(MEASURE)
            print('  serve:', json.dumps(srv, ensure_ascii=False), flush=True)
            check('서브 — 서브 자세가 켜짐(serveK ≥ 0.8)', srv['serveK'] >= 0.8, srv['serveK'])
            check('서브 — 엇갈린 스탠스(앞뒤 발 간격 ≥ 0.10m)', abs(srv['stanceZ']) >= 0.10, srv['stanceZ'])
            check('서브 — 비라켓 발이 앞(legR z > legL z)', srv['stanceZ'] > 0, srv['stanceZ'])
            check('서브 — 라켓을 몸 앞에 세움(라켓 헤드 z > 0.15m)',
                  srv['racketHead'] is not None and srv['racketHead'][2] > 0.15, srv['racketHead'])
            check('서브 — 라켓 헤드 가슴 높이(0.9~1.6m)',
                  srv['racketHead'] is not None and 0.9 <= srv['racketHead'][1] <= 1.6, srv['racketHead'])
            check('서브 — 비라켓손으로 셔틀을 가슴 앞에(손 z > 0.10m)',
                  srv['handR'][2] > 0.10, srv['handR'])
            check('서브 — 뒷발 뒤꿈치 들림(heelL ≥ 0.10)', srv['heel'][0] >= 0.10, srv['heel'])
            check('서브 — 어깨는 돌아가고(torso.y ≤ -0.30) 머리는 네트를 봄(|head.y| ≤ 0.35)',
                  srv['torso'][1] <= -0.30 and abs(srv['head']['y']) <= 0.35, [srv['torso'], srv['head']])
            check('서브 — 고개가 든 셔틀 쪽으로 조금 숙음(몸통+머리 0.10~0.60rad)',
                  0.10 <= srv['torso'][0] + srv['head']['x'] <= 0.60, srv['torso'][0] + srv['head']['x'])
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x - 2.8, 1.5, P.z + 1.9, P.x, 1.0, P.z, 46); }")
            page.screenshot(path=os.path.join(OUT, '%s-serve-front-390.png' % PREFIX))
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x + 3.4, 1.4, P.z + 0.2, P.x, 1.0, P.z, 46); }")
            page.screenshot(path=os.path.join(OUT, '%s-serve-side-390.png' % PREFIX))

            # ---- 리시브 자세 ----
            page.evaluate("() => { window.__SR.award('ai', 'IN'); }")
            page.evaluate("() => { window.__SR.step(1.6); }")
            st1 = page.evaluate("() => window.__SR.state()")
            print('  after award:', json.dumps({k: st1[k] for k in ('phase', 'server', 'p')}, ensure_ascii=False), flush=True)
            check('상대 서브 상황으로 전환(server=ai)', st1['server'] == 'ai' and st1['phase'] == 'serve',
                  '%s/%s' % (st1['phase'], st1['server']))
            page.evaluate("() => { window.__SR.step(0.8); }")
            recv = page.evaluate(MEASURE)
            print('  recv:', json.dumps(recv, ensure_ascii=False), flush=True)
            RX, RZ = st1['p']['x'], st1['p']['z']
            check('리시브 — 자세가 켜짐(recvK ≥ 0.8)', recv['recvK'] >= 0.8, recv['recvK'])
            check('리시브 — 무릎을 낮춤(대기보다 골반 ≥ 0.02m 낮음)', recv['hipY'] <= idle['hipY'] - 0.02,
                  'recv %s / idle %s' % (recv['hipY'], idle['hipY']))
            check('리시브 — 앞 무릎 굽힘(knee[R] ≥ 0.5)', recv['knee'][1] >= 0.5, recv['knee'])
            check('리시브 — 엇갈린 스탠스(앞뒤 발 간격 ≥ 0.10m)', abs(recv['stanceZ']) >= 0.10, recv['stanceZ'])
            check('리시브 — 앞발(비라켓 발)이 앞', recv['stanceZ'] > 0, recv['stanceZ'])
            check('리시브 — 라켓을 네트 높이 앞에(헤드 y 0.9~1.6 · z > 0.15)',
                  recv['racketHead'] is not None and 0.9 <= recv['racketHead'][1] <= 1.6 and recv['racketHead'][2] > 0.15,
                  recv['racketHead'])
            check('리시브 — 머리가 서버 셔틀 쪽(시선 yaw 계산됨)', recv['gaze'][0] != 0 or recv['gaze'][1] != 0, recv['gaze'])
            check('리시브 — 상체를 살짝 숙임(몸통 0.30~0.65rad)', 0.30 <= recv['torso'][0] <= 0.65, recv['torso'][0])
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x - 2.8, 1.45, P.z + 1.9, P.x, 1.0, P.z, 46); }")
            page.screenshot(path=os.path.join(OUT, '%s-receive-front-390.png' % PREFIX))
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x + 3.4, 1.3, P.z + 0.2, P.x, 0.95, P.z, 46); }")
            page.screenshot(path=os.path.join(OUT, '%s-receive-side-390.png' % PREFIX))

            # ---- 런지 자세 (자세 고정) ----
            page.evaluate("() => { window.__SR.setupRally({ px: 0.2, pz: -1.7 }); }")
            page.evaluate("() => window.__SR.poseLab({ speed: 0, vx: 0, vz: 0, ready: 1, crouch: 0.46, lunge: 0.95 }, 44)")
            lg1 = page.evaluate(MEASURE)
            print('  lunge:', json.dumps(lg1, ensure_ascii=False), flush=True)
            check('런지 — 앞 무릎 깊게 굽힘(legL knee ≥ 1.0)', lg1['knee'][0] >= 1.0, lg1['knee'])
            check('런지 — 앞 허벅지 앞으로(hipL ≤ -0.7)', lg1['hipRotX'][0] <= -0.7, lg1['hipRotX'])
            check('런지 — 뒷다리 펴짐(hipR ≥ 0.35 · kneeR ≤ 0.45)', lg1['hipRotX'][1] >= 0.35 and lg1['knee'][1] <= 0.45,
                  [lg1['hipRotX'][1], lg1['knee'][1]])
            check('런지 — 골반이 대기보다 낮음(≥ 0.03m)', lg1['hipY'] <= idle['hipY'] - 0.03,
                  'lunge %s / idle %s' % (lg1['hipY'], idle['hipY']))
            check('런지 — 앞뒤로 벌어진 런지 스탠스(발 간격 ≥ 0.45m)', lg1['stance'] >= 0.45, lg1['stance'])
            check('런지 — 뒷발 뒤꿈치 들림(heelR ≥ 0.25)', lg1['heel'][1] >= 0.25, lg1['heel'])
            check('런지 — 라켓팔 앞으로 뻗음(armL.sx ≤ -0.8)', lg1['armL'][0] <= -0.8, lg1['armL'])
            check('런지 — 앞발은 코트에 닿고(0.06~0.14m) 뒷발은 발끝으로 디딤(0.10~0.20m)',
                  0.06 <= lg1['ankleL'][1] <= 0.14 and 0.10 <= lg1['ankleR'][1] <= 0.20,
                  [lg1['ankleL'], lg1['ankleR']])
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.body().root.position.set(P.x, 0, P.z); }")
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x + 3.4, 1.25, P.z, P.x, 0.9, P.z, 46); }")
            page.screenshot(path=os.path.join(OUT, '%s-lunge-side-390.png' % PREFIX))
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x - 2.6, 1.35, P.z + 2.0, P.x, 0.85, P.z, 46); }")
            page.screenshot(path=os.path.join(OUT, '%s-lunge-front-390.png' % PREFIX))

            # ---- 머리 움직임(시선) ----
            page.evaluate("() => window.__SR.poseLab({ speed: 0, ready: 1, crouch: 0.34, gaze: { yaw: 0.85, pitch: -0.5 } }, 50)")
            hd1 = page.evaluate(MEASURE)
            page.evaluate("() => window.__SR.poseLab({ speed: 0, ready: 1, crouch: 0.34, gaze: { yaw: -0.85, pitch: 0.45 } }, 50)")
            hd2 = page.evaluate(MEASURE)
            print('  head+:', json.dumps(hd1['head'], ensure_ascii=False), ' head-:', json.dumps(hd2['head'], ensure_ascii=False), flush=True)
            check('머리 — 오른쪽 시선(0.2 < head.y ≤ 0.95)', 0.2 < hd1['head']['y'] <= 0.95, hd1['head'])
            check('머리 — 왼쪽 시선(-0.95 ≤ head.y < -0.2)', -0.95 <= hd2['head']['y'] < -0.2, hd2['head'])
            check('머리 — 위를 봄(head.x < -0.1)', hd1['head']['x'] < -0.1, hd1['head'])
            check('머리 — 아래를 봄(head.x > 0.1)', hd2['head']['x'] > 0.1, hd2['head'])
            check('머리 — 목 범위 안(|x| ≤ 0.62 · |y| ≤ 0.95)',
                  abs(hd1['head']['x']) <= 0.62 and abs(hd2['head']['x']) <= 0.62
                  and abs(hd1['head']['y']) <= 0.95 and abs(hd2['head']['y']) <= 0.95, [hd1['head'], hd2['head']])
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x + 1.0, 1.62, P.z + 1.0, P.x, 1.45, P.z, 34); }")
            page.screenshot(path=os.path.join(OUT, '%s-head-390.png' % PREFIX))

            # ---- 실제 플레이: 대각선 전위 런지 발동 + 2단 리커버리 ----
            page.evaluate("() => { window.__SR.setupRally({ px: 0.2, pz: -1.65, x: 0.55, y: 2.0, z: -0.7, vx: 0, vy: -2.4, vz: -2.2 }); }")
            page.evaluate("() => { window.__SR.input.move.x = -0.42; window.__SR.input.move.y = -0.91; }")
            steps = []
            for i in range(14):
                page.evaluate("() => { window.__SR.step(1/30); }")
                lg = page.evaluate("() => ({ kind: window.__SR.P.stepKind, t: window.__SR.P.stepT, lunge: window.__SR.P.lunge, x: window.__SR.P.x, z: window.__SR.P.z, body: window.__SR.body().lunge })")
                steps.append(lg)
            kinds = [s['kind'] for s in steps if s['kind']]
            print('  walk kinds:', kinds[:10], flush=True)
            check('런지 — 대각선 전진에서 런지 스텝 발동(전에는 side)',
                  'lunge' in kinds, kinds[:8])
            check('런지 — 스텝 중 몸 런지 값 ≥ 0.4', max(s['body'] for s in steps) >= 0.4,
                  max(s['body'] for s in steps))
            page.evaluate("() => window.__SR.poseLab({ speed: 0, ready: 1, crouch: 0.4, lunge: 1 }, 26)")
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.body().root.position.set(P.x, 0, P.z); }")
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x + 3.2, 1.3, P.z + 0.5, P.x, 0.9, P.z, 46); }")
            page.screenshot(path=os.path.join(OUT, '%s-lunge-live-390.png' % PREFIX))
            # 입력을 놓고 2단 복귀 측정
            page.evaluate("() => { window.__SR.input.move.x = 0; window.__SR.input.move.y = 0; }")
            curve = []
            for i in range(12):
                page.evaluate("() => { window.__SR.step(0.1); }")
                curve.append(round(page.evaluate("() => window.__SR.P.lunge"), 3))
            print('  lunge decay:', curve, flush=True)
            check('런지 — 디딘 뒤에도 자세가 남음(+0.2s 값 ≥ 0.35)', curve[1] >= 0.35, curve[:4])
            check('런지 — 1단(빠른 들기) → 2단(느린 정착)', curve[2] > curve[5] > 0.05, curve[:7])
            check('런지 — 1.2초 안에 완전히 풀림(≤ 0.05)', curve[-1] <= 0.05, curve[-1])

            # ---- 발 미끄러짐(달리는 중 런지) — 코트에 삼은 발이 몸에 붙어 미끄러지면 안 됩니다 ----
            page.evaluate("() => { window.__SR.setupRally({px: 0.2, pz: -3.6, x: 0.4, y: 3.0, z: 6.0, vx: 0, vy: 0, vz: 1}); }")
            page.evaluate("() => { window.__SR.input.move.x = 0; window.__SR.input.move.y = -1; }")
            slip = page.evaluate("""() => {
              const S = window.__SR, b = S.body(), T = window.THREE;
              const a = new T.Vector3(), c = new T.Vector3();
              let worstL = 0, worstR = 0, prev = null, maxLunge = 0, lungeFrames = 0;
              for (let i = 0; i < 54; i++) {
                S.step(1 / 60);
                b.legL.ankle.getWorldPosition(a); b.legR.ankle.getWorldPosition(c);
                maxLunge = Math.max(maxLunge, S.P.lunge || 0);
                if ((S.P.stepKind === 'lunge') && (S.P.stepT || 0) > 0) lungeFrames++;
                const cur = { lx: a.x, ly: a.y, lz: a.z, rx: c.x, ry: c.y, rz: c.z,
                              sl: b.ik.L.swing > 0, sr: b.ik.R.swing > 0 };
                if (prev) {
                  if (!prev.sl && !cur.sl && Math.abs(prev.ly - 0.10) < 0.004 && Math.abs(cur.ly - 0.10) < 0.004)
                    worstL = Math.max(worstL, Math.hypot(cur.lx - prev.lx, cur.lz - prev.lz));
                  if (!prev.sr && !cur.sr && Math.abs(prev.ry - 0.10) < 0.004 && Math.abs(cur.ry - 0.10) < 0.004)
                    worstR = Math.max(worstR, Math.hypot(cur.rx - prev.rx, cur.rz - prev.rz));
                }
                prev = cur;
              }
              return { worstL: +(worstL * 1000).toFixed(1), worstR: +(worstR * 1000).toFixed(1),
                       maxLunge: +maxLunge.toFixed(2), lungeFrames: lungeFrames,
                       ikW: +b.ik.w.toFixed(2) };
            }""")
            print('  slip:', slip, flush=True)
            page.evaluate("() => { window.__SR.input.move.x = 0; window.__SR.input.move.y = 0; }")
            check('런지 — 달리는 중 발 미끄러짐이 v1.24.2(최대 99mm/프레임)보다 나빠지지 않음(≤ 70mm)',
                  max(slip['worstL'], slip['worstR']) <= 70, slip)
            check('런지 — 달리면서도 런지 스텝이 나감', slip['lungeFrames'] >= 4 and slip['maxLunge'] >= 0.5, slip)

            # ---- 실제 플레이: 내 서브 자세 ----
            page.evaluate("() => { window.__SR.award('me', 'IN'); }")
            page.evaluate("() => { window.__SR.step(1.4); }")
            page.evaluate("() => { window.__SR.testServe(); window.__SR.step(0.9); }")
            sv = page.evaluate(MEASURE)
            check('실제 서브 — 서브 자세로 서 있음(serveK ≥ 0.7)', sv['serveK'] >= 0.7, sv['serveK'])
            page.screenshot(path=os.path.join(OUT, '%s-ingame-serve-390.png' % PREFIX))
            page.evaluate("() => { window.__SR.serve('short'); window.__SR.step(0.35); }")
            st2 = page.evaluate("() => window.__SR.state()")
            check('실제 서브 — 서브 스윙 후 랠리 전환', st2['phase'] in ('rally', 'point'), st2['phase'])
            page.screenshot(path=os.path.join(OUT, '%s-ingame-after-serve-390.png' % PREFIX))

            # ---- 실제 플레이: 상대 서브 리시브 자세 ----
            page.evaluate("() => { window.__SR.award('ai', 'IN'); }")
            page.evaluate("() => { window.__SR.step(2.2); }")
            rv = page.evaluate(MEASURE)
            print('  in-game recv:', json.dumps({k: rv[k] for k in ('recvK', 'serveK', 'phase', 'server', 'hipY', 'stanceZ')}, ensure_ascii=False), flush=True)
            check('실제 리시브 — 상대 서브 때 리시브 자세(recvK ≥ 0.6)', rv['recvK'] >= 0.6, rv['recvK'])
            page.screenshot(path=os.path.join(OUT, '%s-ingame-receive-390.png' % PREFIX))

            fin = page.evaluate("() => ({ err: window.__SR.errors(), phase: window.__SR.G.phase, fps: window.__SR.G.frames })")
            check('실제 플레이 후 내부 오류 0', not fin['err'], fin['err'])
        ctx.close()
    browser.close()

check('콘솔 오류 0 · 페이지 예외 0', len(errors) == 0, ' | '.join(errors[:3]))

okN = sum(1 for c in checks if c['ok'])
print('\n%s %d/%d 통과 · 콘솔 오류 %d' % ('라이브' if LIVE else '로컬', okN, len(checks), len(errors)))
for e in errors[:6]:
    print(' ·', e)
with open(os.path.join(OUT, 'verify-1250-%s.json' % ('live' if LIVE else 'local')), 'w', encoding='utf8') as f:
    json.dump({'ok': okN, 'total': len(checks), 'checks': checks, 'errors': errors}, f, ensure_ascii=False, indent=1)
if not LIVE:
    httpd.shutdown()
if okN != len(checks):
    raise SystemExit(1)
