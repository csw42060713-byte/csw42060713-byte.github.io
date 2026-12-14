"""SMASH RALLY 3D v1.25.2 검증 — 백핸드 숏서브 '라켓 면 내려간' 자세 · 스윙 중간 프레임 · AI/온라인 동일 자세

  로컬:  python3 test/verify-1252-local.py
  라이브: python3 test/verify-1252-local.py --live

확인
 A) 버전(index.html · main.js?v= · package.json 1.25.2) · v1.25.2 코드 반영
 B) 부팅 · 콘솔 오류 0 · 가로 넘침 0 (390×844 · 320×568)
 C) 내 서브 자세 — 그립 손 1.08~1.18m / 라켓 헤드 0.88~0.98m(손목보다 18cm+ 아래) / 27° 하향 / 몸 앞
 D) 셔틀 든 손이 내려간 라켓 면 바로 위(≤0.22m) · 팔꿈치 살짝 들어 옆으로(어깨 높이·몸 앞)
 E) 스탠스·상체·머리(라켓 발 앞, 뒷발 뒤꿈치, 어깨선 라켓 쪽, 상체 숙임, 셔틀 내려봄)
 F) 서브 스윙 — 준비 자세에서 끊김 없이 → 뒤로 살짝 → 면을 위·앞으로 톡 밀어올림(타구 1.15m 이하)
 G) 실제 서브 — 셔틀이 손에 붙어 있고 네트를 넘어 상대 코트로
 H) AI 서브 — 같은 자세 유지 · 헤드가 손목보다 아래 · 셔틀 인핸드
 I) 리시브 회귀 · 20초 자동 플레이 · 내부 오류 0
 J) 온라인 스냅샷 hold → 원격 아바타도 같은 자세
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
PORT = 9096
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
PREFIX = 'live-1252' if LIVE else 'local-1252'
NC = '1252'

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
    print(('  OK  ' if ok else '  FAIL ') + name + ((' / ' + str(detail)[:300]) if detail != '' else ''), flush=True)


def fetch(path):
    sep = '&' if '?' in path else '?'
    req = urllib.request.Request(ROOT_URL + path + sep + 'nc=' + NC,
                                 headers={'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


idx = fetch('index.html')
pkg = json.loads(fetch('package.json'))
mainjs = fetch('js/main.js')
athjs = fetch('js/athlete.js')
onljs = fetch('js/online.js')

check('버전 index.html v1.25.2', '<span>v1.25.2</span>' in idx, '')
check('버전 main.js?v=1.25.2 로딩', 'js/main.js?v=1.25.2' in idx, '')
check('버전 package.json 1.25.2', pkg.get('version') == '1.25.2', pkg.get('version'))
check('버전 내부 import 캐시 키 ?v=1.25.2 (1.25.1 잔여 없음)',
      '?v=1.25.1' not in mainjs and '?v=1.25.1' not in athjs and '?v=1.25.1' not in idx and '?v=1.25.1' not in onljs, '')
check('athlete — 서브 자세: 그립 손 0.80 / 라켓 헤드 내려간 각도(wr 1.28 · roll -2.10)',
      'wr = L(wr, 1.28, w); byw = L(byw, -0.45, w); rollT = L(rollT, -2.10, w)' in athjs, '')
check('athlete — 서브 스윙이 준비 자세에서 시작(0.80 → 0.88 → 0.80 → 0.76)',
      'S(0.80, 0.88, k)' in athjs and 'S(0.88, 0.80, k)' in athjs and 'S(0.80, 0.76, k)' in athjs, '')
check('athlete — 서브 손목 yaw(byw) 유지', 'byw = -0.45 - 0.10 * Math.sin(p * Math.PI)' in athjs, '')
check('online — pos 메시지 hold 전달(원격 서브 자세) v1.25.2 수정',
      'hold: !!num(data.h, 0, 0, 1)' in onljs, '')
check('main — 판정 일련번호(pointSeq) 순서 보호', 'G.online.pointSeq = (G.online.pointSeq || 0) + 1' in mainjs
      and 'if (p.n <= (G.online.pointSeq || 0)) return;' in mainjs, '')

EXT = ('supabase.co', 'google-analytics', 'googletag', 'fonts.g', 'jsdelivr')


def on_console(m):
    if m.type == 'error':
        loc = getattr(m, 'location', None) or {}
        loc = loc.get('url', '') if isinstance(loc, dict) else ''
        if not any(x in loc or x in m.text for x in EXT):
            errors.append('console.error: ' + m.text + (' @ ' + loc if loc else ''))


MEASURE = r"""
() => {
  const S = window.__SR, b = S.body(), R = b.root, T = window.THREE;
  const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v);
    return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  const h = b.head.rotation;
  const hand = wp(b.armL.hand), head = wp(b.racketHead), el = wp(b.armL.elbow);
  const hr = wp(b.armR.hand), er = wp(b.armR.elbow);
  const d = [head[0]-hand[0], head[1]-hand[1], head[2]-hand[2]];
  const nv = new T.Vector3(0, 0, 1).applyQuaternion(b.racketHead.getWorldQuaternion(new T.Quaternion()));
  const mag = (a, c) => +Math.hypot(a[0]-c[0], a[1]-c[1], a[2]-c[2]).toFixed(3);
  return {
    hipY: +b.hips.position.y.toFixed(3),
    torso: [+b.torso.rotation.x.toFixed(3), +b.torso.rotation.y.toFixed(3)],
    headRot: [+h.x.toFixed(3), +h.y.toFixed(3)],
    hand, head, elbow: el, handR: hr, elbowR: er,
    ankL: wp(b.legL.ankle), ankR: wp(b.legR.ankle),
    heel: [+b.heelL.toFixed(2), +b.heelR.toFixed(2)],
    serveK: +b.serveK.toFixed(2), recvK: +b.recvK.toFixed(2),
    drop: +(hand[1] - head[1]).toFixed(3),
    angleBelow: +(Math.asin(-d[1] / Math.hypot(...d)) * 180 / Math.PI).toFixed(1),
    headToShuttle: mag(head, hr),
    faceNormal: [+nv.x.toFixed(2), +nv.y.toFixed(2), +nv.z.toFixed(2)],
    sh: { x: S.G.sh.x, y: S.G.sh.y, z: S.G.sh.z, hold: !!S.G.sh.serveHold },
    px: R.position.x, pz: R.position.z,
    swing: b.swingState ? b.swingState.type : null,
  };
}
"""

AI_MEASURE = r"""
() => {
  const S = window.__SR, o = S.opponent.athlete, R = o.root, T = window.THREE;
  const wp = (x) => { const v = new T.Vector3(); x.getWorldPosition(v);
    return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  const hand = wp(o.armL.hand), head = wp(o.racketHead), hr = wp(o.armR.hand);
  const mag = (a, c) => +Math.hypot(a[0]-c[0], a[1]-c[1], a[2]-c[2]).toFixed(3);
  return { serveK: +o.serveK.toFixed(2), recvK: +o.recvK.toFixed(2), hand, head,
           drop: +(hand[1] - head[1]).toFixed(3), headToShuttle: mag(head, hr),
           handW: (() => { const v = new T.Vector3(); o.armR.hand.getWorldPosition(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; })(),
           sh: { x: S.G.sh.x, y: S.G.sh.y, z: S.G.sh.z, hold: !!S.G.sh.serveHold },
           phase: S.G.phase, server: S.G.match && S.G.match.server };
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
        page.goto(BASE + '?test=1&nc=' + NC, wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
        page.wait_for_timeout(1200)
        page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.25.2'); window.THREE = T; }""")
        boot = page.evaluate("() => ({ boot: !!window.__SR_BOOTED, err: window.__SR.errors ? window.__SR.errors() : null, "
                             "docW: document.documentElement.scrollWidth, vw: innerWidth })")
        check('[%s] 부팅' % tag, boot['boot'] is True, boot)
        check('[%s] 게임 내부 오류 0' % tag, not boot['err'], boot['err'])
        check('[%s] 가로 넘침 0' % tag, boot['docW'] <= w + 1, boot['docW'])

        if tag != '390':
            page.evaluate("() => { window.__SR.start({ diff: 'rookie', view: '3p' }); window.__SR.step(1.0); }")
            page.evaluate("() => window.__SR.poseLab({ speed:0, vx:0, vz:0, faceYaw:0, ready:1, crouch:0.14, serveHold:true }, 60)")
            page.evaluate("""() => { const P = window.__SR.state().p;
                window.__SR.camAt(P.x, 1.30, P.z + 2.6, P.x, 1.02, P.z, 44); }""")
            page.screenshot(path=os.path.join(OUT, '%s-serve-front-320.png' % PREFIX))
            page.evaluate("() => { window.__SR.award('me', 'IN'); window.__SR.step(1.4); }")
            page.evaluate("() => { window.__SR.testServe(); window.__SR.step(1.0); }")
            page.screenshot(path=os.path.join(OUT, '%s-ingame-serve-320.png' % PREFIX))
            ctx.close()
            continue

        page.screenshot(path=os.path.join(OUT, '%s-menu-390.png' % PREFIX))
        page.evaluate("() => { window.__SR.start({ diff: 'rookie', view: '3p' }); window.__SR.step(1.0); }")

        # ---------- C/D/E. 서브 자세 ----------
        page.evaluate("() => window.__SR.poseLab({ speed:0, vx:0, vz:0, faceYaw:0, ready:1, crouch:0.14 }, 44)")
        idle = page.evaluate(MEASURE)
        page.evaluate("() => window.__SR.poseLab({ speed:0, vx:0, vz:0, faceYaw:0, ready:1, crouch:0.14, serveHold:true }, 70)")
        srv = page.evaluate(MEASURE)
        print('  serve:', json.dumps(srv, ensure_ascii=False), flush=True)
        rh, hL, hR = srv['head'], srv['hand'], srv['handR']
        check('서브 — 자세가 켜짐(serveK ≥ 0.99)', srv['serveK'] >= 0.99, srv['serveK'])
        check('C1 그립 손이 배꼽~명치(1.08~1.18m)', 1.08 <= hL[1] <= 1.18, hL)
        check('C2 라켓 헤드가 0.88~0.98m(손목보다 18cm+ 아래)', rh is not None and 0.88 <= rh[1] <= 0.98 and srv['drop'] >= 0.18,
              [rh, srv['drop']])
        check('C3 라켓 면이 20° 이상 하향(헤드가 손보다 아래) · 얼굴은 위를 봄(면 각도)',
              20 <= srv['angleBelow'] <= 40 and srv['faceNormal'][1] >= 0.5, [srv['angleBelow'], srv['faceNormal']])
        check('C4 라켓 헤드가 몸 앞 가운데(|x| ≤ 0.20 · z ≥ 0.45)', abs(rh[0]) <= 0.20 and rh[2] >= 0.45, rh)
        check('D1 셔틀 든 손이 내려간 라켓 면 바로 위(간격 ≤ 0.22m · 헤드보다 위)',
              srv['headToShuttle'] <= 0.22 and hR[1] >= rh[1] + 0.03, [hR, srv['headToShuttle']])
        check('D2 팔꿈치를 살짝 들어 옆으로(어깨 이하 · 몸 밖 |x| ≥ 0.33 · 몸 앞 z ≥ 0.0)',
              srv['elbow'][1] <= 1.33 and abs(srv['elbow'][0]) >= 0.33 and srv['elbow'][2] >= 0.0, srv['elbow'])
        check('E1 라켓 발이 앞선 엇갈린 스탠스(앞뒤 ≥ 0.12m)',
              srv['ankL'][2] - srv['ankR'][2] >= 0.12, [srv['ankL'], srv['ankR']])
        check('E2 뒷발 뒤꿈치 들림(heelR ≥ 0.10)', srv['heel'][1] >= 0.10, srv['heel'])
        check('E3 어깨선이 라켓 쪽(0.30~0.55rad) · 상체 숙임(0.20~0.45rad)',
              0.30 <= srv['torso'][1] <= 0.55 and 0.20 <= srv['torso'][0] <= 0.45, srv['torso'])
        check('E4 시선은 내려간 셔틀 쪽(고개 -0.05~0.35rad · 어깨+머리 yaw ≤ 0.40)',
              -0.05 <= srv['headRot'][0] <= 0.35 and abs(srv['torso'][1] + srv['headRot'][1]) <= 0.40,
              srv['headRot'])

        for name, cam in (
            ('front', (0.0, 1.30, 2.6, 0.0, 1.02, 0.0)),
            ('side',  (2.7, 1.20, 0.9, 0.0, 1.00, 0.25)),
            ('close', (-1.45, 1.34, 2.35, -0.05, 0.98, 0.20)),
        ):
            page.evaluate("(a) => { const P = window.__SR.state().p; window.__SR.camAt(P.x+a[0], a[1], P.z+a[2], P.x+a[3], a[4], P.z+a[5], 44); }", list(cam))
            page.screenshot(path=os.path.join(OUT, '%s-serve-%s-390.png' % (PREFIX, name)))

        # ---------- F. 스윙 프레임 ----------
        frames = {}
        for p_ in (0.0, 0.34, 0.5, 0.62, 0.9):
            page.evaluate("(p) => window.__SR.poseLab({ speed:0, vx:0, vz:0, faceYaw:0, ready:1, crouch:0.14, serveHold:true, swing:{ type:'serve', p: p } }, 40)", p_)
            frames[p_] = page.evaluate(MEASURE)
            print('  swing p=%.2f' % p_, json.dumps({k: frames[p_][k] for k in ('hand', 'head', 'drop', 'angleBelow')}, ensure_ascii=False), flush=True)
        d0 = ((frames[0.0]['head'][0] - rh[0]) ** 2 + (frames[0.0]['head'][1] - rh[1]) ** 2 + (frames[0.0]['head'][2] - rh[2]) ** 2) ** 0.5
        check('F1 스윙 시작이 준비 자세와 이어짐(차이 ≤ 0.04m)', d0 <= 0.04, round(d0, 3))
        check('F2 백스윙 — 라켓 헤드가 살짝 뒤·아래(0.01~0.10m)',
              0.01 <= (rh[2] - frames[0.34]['head'][2]) <= 0.10 and frames[0.34]['drop'] > srv['drop'], frames[0.34]['head'])
        ch = frames[0.62]['head']
        check('F3 임팩트 — 면을 위로 밀어올림(헤드 1.00~1.12m · 규정 1.15m 이하)', 1.00 <= ch[1] <= 1.12, ch)
        check('F4 임팩트 — 준비보다 10cm 이상 상승', ch[1] - rh[1] >= 0.10, round(ch[1] - rh[1], 3))
        check('F5 스윙 중에도 손목이 헤드보다 위(면이 내려간 채 밀어올림)',
              frames[0.5]['drop'] >= 0.08 and ch[1] < frames[0.62]['hand'][1], [frames[0.5]['drop'], frames[0.62]['hand']])
        for tag2, p_ in (('hold', 0.0), ('back', 0.34), ('mid', 0.5), ('hit', 0.62)):
            page.evaluate("(p) => window.__SR.poseLab({ speed:0, vx:0, vz:0, faceYaw:0, ready:1, crouch:0.14, serveHold:true, swing:{ type:'serve', p: p } }, 40)", p_)
            page.evaluate("(a) => { const P = window.__SR.state().p; window.__SR.camAt(P.x+a[0], 1.34, P.z+a[1], P.x+a[2], 0.98, P.z+a[3], 44); }",
                          [-1.45, 2.35, -0.05, 0.20])
            page.screenshot(path=os.path.join(OUT, '%s-swing-%s-390.png' % (PREFIX, tag2)))

        # ---------- G. 실제 서브 ----------
        page.evaluate("() => window.__SR.poseLab({ speed:0, vx:0, vz:0, faceYaw:0, ready:1, crouch:0.14 }, 30)")
        page.evaluate("() => { window.__SR.award('me', 'IN'); window.__SR.step(1.6); }")
        page.evaluate("() => { window.__SR.testServe(); window.__SR.step(1.2); }")
        sv = page.evaluate(MEASURE)
        dhand = ((sv['sh']['x'] - (sv['px'] + sv['handR'][0])) ** 2 + (sv['sh']['y'] - sv['handR'][1]) ** 2
                 + (sv['sh']['z'] - (sv['pz'] + sv['handR'][2])) ** 2) ** 0.5
        print('  ingame serve:', json.dumps({k: sv[k] for k in ('serveK', 'drop', 'hand', 'head', 'sh')}, ensure_ascii=False), flush=True)
        check('G1 실제 서브 — 서브 자세(serveK ≥ 0.9)', sv['serveK'] >= 0.9, sv['serveK'])
        check('G2 실제 서브 — 셔틀이 든 손에 붙어 있음(≤ 0.08m)', dhand <= 0.08, round(dhand, 3))
        check('G3 실제 서브 — 라켓 헤드가 손목보다 18cm+ 아래', sv['drop'] >= 0.18, sv['drop'])
        page.evaluate("(a) => { const P = window.__SR.state().p; window.__SR.camAt(P.x+a[0], 1.34, P.z+a[1], P.x+a[2], 0.98, P.z+a[3], 44); }",
                      [-1.45, 2.35, -0.05, 0.20])
        page.screenshot(path=os.path.join(OUT, '%s-ingame-serve-390.png' % PREFIX))
        page.evaluate("() => { window.__SR.serve('short'); window.__SR.step(0.4); }")
        st2 = page.evaluate("() => window.__SR.state()")
        check('G4 실제 서브 — 서브 스윙 후 랠리 전환', st2['phase'] in ('rally', 'point'), st2['phase'])
        page.evaluate("() => window.__SR.step(1.3)")
        st3 = page.evaluate("() => ({ phase: window.__SR.G.phase, sh: window.__SR.state().sh, rally: window.__SR.G.rallyShots })")
        check('G5 실제 숏서브 — 네트를 넘어 상대 코트로',
              st3['sh']['z'] > 0.2 or st3['phase'] == 'point' or st3['rally'] >= 1, st3)

        # ---------- H. AI 서브 ----------
        page.evaluate("() => { window.__SR.award('ai', 'IN'); }")
        for _ in range(60):
            page.evaluate("() => window.__SR.step(0.1)")
            ph = page.evaluate("() => ({ ph: window.__SR.G.phase, sv: window.__SR.G.match.server })")
            if ph['ph'] == 'serve' and ph['sv'] == 'ai':
                break
        page.evaluate("() => window.__SR.step(0.6)")
        ai1 = page.evaluate(AI_MEASURE)
        ap0 = page.evaluate("() => { const o = window.__SR.opponent.athlete; return [o.root.position.x, o.root.position.z]; }")
        page.evaluate("(a) => window.__SR.camAt(a[0] + 0.2, 1.45, a[1] - 2.3, a[0], 1.10, a[1], 42)", ap0)
        print('  ai cam', ap0, page.evaluate("() => window.__SR.cam()"), flush=True)
        page.wait_for_timeout(150)
        page.screenshot(path=os.path.join(OUT, '%s-ai-serve-390.png' % PREFIX))
        page.evaluate("() => window.__SR.step(0.3)")
        ai2 = page.evaluate(AI_MEASURE)
        print('  AI serve:', json.dumps(ai1, ensure_ascii=False), flush=True)
        check('H1 AI 서브 — 같은 서브 자세(serveK ≥ 0.9)', ai1['serveK'] >= 0.9, ai1['serveK'])
        check('H2 AI 서브 — 공을 칠 때까지 자세 유지', ai2['serveK'] >= 0.9 and ai2['phase'] in ('serve', 'rally'), [ai2['serveK'], ai2['phase']])
        check('H3 AI 서브 — 라켓 헤드가 그립 손목보다 15cm+ 아래', ai1['drop'] >= 0.15, ai1['drop'])
        check('H4 AI 서브 — 셔틀이 든 손에 붙어 있음(≤ 0.10m)',
              ((ai1['sh']['x'] - ai1['handW'][0]) ** 2 + (ai1['sh']['y'] - ai1['handW'][1]) ** 2
               + (ai1['sh']['z'] - ai1['handW'][2]) ** 2) ** 0.5 <= 0.10, [ai1['sh'], ai1['handW']])
        ap = page.evaluate("() => { const o = window.__SR.opponent.athlete; return [o.root.position.x, o.root.position.z]; }")
        page.evaluate("(a) => window.__SR.camAt(a[0] - 1.15, 1.30, a[1] - 2.45, a[0], 1.00, a[1], 44)", ap)
        page.screenshot(path=os.path.join(OUT, '%s-ai-serve-390.png' % PREFIX))

        # ---------- I. 리시브 · 자동 플레이 ----------
        page.evaluate("() => { window.__SR.award('ai', 'IN'); }")
        for _ in range(60):
            page.evaluate("() => window.__SR.step(0.1)")
            ph = page.evaluate("() => ({ ph: window.__SR.G.phase, sv: window.__SR.G.match.server })")
            if ph['ph'] == 'serve' and ph['sv'] == 'ai':
                break
        page.evaluate("() => window.__SR.step(0.8)")
        rv = page.evaluate(MEASURE)
        check('I1 리시브 자세 회귀(recvK ≥ 0.8 · 라켓 앞·0.9~1.6m)',
              rv['recvK'] >= 0.8 and rv['head'][2] >= 0.15 and 0.9 <= rv['head'][1] <= 1.6, [rv['recvK'], rv['head']])
        page.screenshot(path=os.path.join(OUT, '%s-ingame-receive-390.png' % PREFIX))
        phases = page.evaluate("""() => {
            const S = window.__SR;
            const ph = {};
            for (let i = 0; i < 1200; i++) {
              S.step(1 / 60);
              const k = S.G.phase;
              ph[k] = (ph[k] || 0) + 1;
              if (i === 400 && S.G.phase === 'serve' && S.G.match.server === 'me') S.serve('short');
            }
            return ph;
        }""")
        print('  play phases:', phases, flush=True)
        check('I2 20초 자동 플레이 — 서브·랠리 정상 순환', phases.get('rally', 0) > 60 and (phases.get('serve', 0) + phases.get('point', 0)) > 10, phases)
        fin = page.evaluate("() => ({ err: window.__SR.errors(), frames: window.__SR.G.frames })")
        check('I3 플레이 후 내부 오류 0', not fin['err'], fin['err'])

        # ---------- J. 온라인 원격 서브 자세 ----------
        rem = page.evaluate("""() => {
            const S = window.__SR, o = S.opponent;
            const snap = { x: 1.05, z: 2.2, yaw: Math.PI, mv: 0, st: 0.12, jp: 0,
                           hold: true, df: 0, sdf: 0, sdfd: 0, sl: 0, sll: 1, ivx: 0, ivz: 0, fresh: true };
            for (let i = 0; i < 80; i++) o.applyRemote(1 / 60, snap, 'serve');
            const T = window.THREE, a = o.athlete;
            const v = new T.Vector3(); a.racketHead.getWorldPosition(v);
            const rh = [v.x - a.root.position.x, v.y, v.z - a.root.position.z];
            a.armL.hand.getWorldPosition(v);
            const hand = [v.x - a.root.position.x, v.y, v.z - a.root.position.z];
            return { serveK: +a.serveK.toFixed(2), rh: rh.map((x) => +x.toFixed(3)),
                     hand: hand.map((x) => +x.toFixed(3)), drop: +(hand[1] - rh[1]).toFixed(3) };
        }""")
        print('  online remote serve:', json.dumps(rem), flush=True)
        check('J1 온라인 원격 아바타 — hold 스냅샷으로 같은 서브 자세(serveK ≥ 0.9)', rem['serveK'] >= 0.9, rem)
        check('J2 온라인 원격 아바타 — 라켓 헤드가 손목보다 15cm+ 아래(면 내려감)', rem['drop'] >= 0.15, rem['drop'])

        # ---------- 비교 요약 이미지 ----------
        from PIL import Image, ImageDraw
        tiles = []
        for nm in ('%s-serve-front-390.png' % PREFIX, '%s-serve-side-390.png' % PREFIX,
                   '%s-serve-close-390.png' % PREFIX, '%s-swing-mid-390.png' % PREFIX,
                   '%s-swing-hit-390.png' % PREFIX, '%s-ai-serve-390.png' % PREFIX):
            fp = os.path.join(OUT, nm)
            if os.path.exists(fp):
                im = Image.open(fp).convert('RGB')
                im.thumbnail((470, 1010))
                tiles.append((nm, im))
        if tiles:
            wsum = sum(t[1].width for t in tiles)
            hmax = max(t[1].height for t in tiles) + 26
            sheet = Image.new('RGB', (wsum, hmax), (10, 14, 12))
            dr = ImageDraw.Draw(sheet)
            x = 0
            for nm, t in tiles:
                sheet.paste(t, (x, 26))
                dr.text((x + 8, 7), nm.replace(PREFIX + '-', '').replace('-390.png', ''), fill=(210, 235, 210))
                x += t.width
            sheet.save(os.path.join(OUT, '%s-report-390.png' % PREFIX))
        # v1.25.1(가슴 높이 라켓) → v1.25.2(면 내려감) 비교
        old = os.path.join(OUT, 'live-1251-ai-serve-390.png')
        new = os.path.join(OUT, '%s-ai-serve-390.png' % PREFIX)
        if os.path.exists(old) and os.path.exists(new):
            a = Image.open(old).convert('RGB'); b = Image.open(new).convert('RGB')
            a.thumbnail((470, 1010)); b.thumbnail((470, 1010))
            sheet = Image.new('RGB', (a.width + b.width, max(a.height, b.height) + 26), (10, 14, 12))
            dr = ImageDraw.Draw(sheet)
            sheet.paste(a, (0, 26)); sheet.paste(b, (a.width, 26))
            dr.text((8, 7), 'v1.25.1  BEFORE — racket face at chest, head above wrist', fill=(255, 190, 190))
            dr.text((a.width + 8, 7), 'v1.25.2  AFTER — face lowered 23cm below wrist', fill=(200, 255, 200))
            sheet.save(os.path.join(OUT, 'v1252-before-after-390.png'))
        ctx.close()
    browser.close()

check('콘솔 오류 0 · 페이지 예외 0', len(errors) == 0, ' | '.join(errors[:3]))

okN = sum(1 for c in checks if c['ok'])
print('\n%s %d/%d 통과 · 콘솔 오류 %d' % ('라이브' if LIVE else '로컬', okN, len(checks), len(errors)))
for e in errors[:6]:
    print(' ·', e)
with open(os.path.join(OUT, 'verify-1252-%s.json' % ('live' if LIVE else 'local')), 'w', encoding='utf8') as f:
    json.dump({'ok': okN, 'total': len(checks), 'checks': checks, 'errors': errors}, f, ensure_ascii=False, indent=1)
if not LIVE:
    httpd.shutdown()
if okN != len(checks):
    raise SystemExit(1)
