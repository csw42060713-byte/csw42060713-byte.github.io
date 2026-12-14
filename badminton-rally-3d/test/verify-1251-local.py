"""SMASH RALLY 3D v1.25.1 검증 — 백핸드 숏서브 자세(내 자세 · AI 서브 자세) · 셔틀 인핸드 · 서브 스윙 연결

  로컬:  python3 test/verify-1251-local.py
  라이브: python3 test/verify-1251-local.py --live

확인
 A) 버전(index.html · main.js?v= · package.json 1.25.1)
 B) 게임이 부팅되고 콘솔 오류 0 · 가로 넘침 0 (390×844 · 320×568)
 C) 내 서브 자세 — 라켓 헤드가 몸 앞 가운데·배꼽~가슴, 셔틀 손 바로 뒤 / 그립은 허리 / 팔꿈치 몸 앞
 D) 내 서브 자세 — 라켓 발이 앞선 엇갈린 스탠스 · 뒷발 뒤꿈치 들림 · 어깨는 라켓 쪽으로 · 상체 살짝 숙임
 E) 서브 스윙 연결 — 준비 자세에서 끊김 없이 시작해 라켓 면을 앞으로 밀어 톡 쳐냄(shuttle 인핸드)
 F) AI 서브 자세 — 서브 차례 내내 나와 같은 백핸드 숏서브 자세(serveK 1.0) · 공을 칠 때까지 유지
 G) 리시브 자세 회귀 — 상대 서브 때 낮은 리시브 자세 유지
 H) 실제 플레이 — 내 서브·AI 서브가 정상 진행되고 랠리가 이어짐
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
PORT = 9095
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
PREFIX = 'live-1251' if LIVE else 'local-1251'
NC = '1251'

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
aijs = fetch('js/ai.js')

check('버전 index.html v1.25.1', '<span>v1.25.1</span>' in idx, '')
check('버전 main.js?v=1.25.1 로딩', 'js/main.js?v=1.25.1' in idx, '')
check('버전 package.json 1.25.1', pkg.get('version') == '1.25.1', pkg.get('version'))
check('버전 내부 import 캐시 키 ?v=1.25.1 (1.25.0 잔여 없음)',
      '?v=1.25.0' not in mainjs and '?v=1.25.0' not in athjs and '?v=1.25.0' not in aijs and '?v=1.25.0' not in idx, '')
check('athlete — 백핸드 숏서브 자세 값(라켓 sx 0.54 · sz 0.83)',
      'sx = L(sx, 0.54, w); sz = L(sz, 0.83, w)' in athjs, '')
check('athlete — 서브 어깨선 라켓 쪽(+0.42rad)', 'twistT * (1 - serveK) + 0.42 * serveK' in athjs, '')
check('athlete — 서브 스탠스 라켓 발 앞', "serveK * (key === 'L' ? 0.21 : -0.19)" in athjs, '')
check('athlete — 롱서브 = 언더핸드 리프트', "else if (key === 'serveLong') key = 'lift';" in athjs, '')
check('ai — 서브 차례 내내 서브 자세 유지', "serveHold: ctx.phase === 'serve' && !!ctx.serverIsAI" in aijs, '')
check('main — 셔틀 인핸드', 'function holdShuttleInHand()' in mainjs and 'holdShuttleInHand();' in mainjs, '')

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
  const S = window.__SR, b = S.body(), R = b.root, T = window.THREE;
  const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v);
    return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  const h = b.head.rotation;
  return {
    hipY: +b.hips.position.y.toFixed(3),
    torso: [+b.torso.rotation.x.toFixed(3), +b.torso.rotation.y.toFixed(3)],
    head: [+h.x.toFixed(3), +h.y.toFixed(3)],
    rh: b.racketHead ? wp(b.racketHead) : null,
    hL: wp(b.armL.hand), hR: wp(b.armR.hand),
    elL: wp(b.armL.elbow), elR: wp(b.armR.elbow),
    ankL: wp(b.legL.ankle), ankR: wp(b.legR.ankle),
    heel: [+b.heelL.toFixed(2), +b.heelR.toFixed(2)],
    serveK: +b.serveK.toFixed(2), recvK: +b.recvK.toFixed(2),
    phase: S.G.phase, server: S.G.match && S.G.match.server,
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
  return { serveK: +o.serveK.toFixed(2), recvK: +o.recvK.toFixed(2),
           rh: wp(o.racketHead), hL: wp(o.armL.hand), hR: wp(o.armR.hand),
           handW: (() => { const v = new T.Vector3(); o.armR.hand.getWorldPosition(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; })(),
           torso: [+o.torso.rotation.x.toFixed(2), +o.torso.rotation.y.toFixed(2)],
           sh: { x: S.G.sh.x, y: S.G.sh.y, z: S.G.sh.z, hold: !!S.G.sh.serveHold },
           phase: S.G.phase, server: S.G.match && S.G.match.server,
           serveAnim: +(S.opponent.serveAnim || 0).toFixed(2) };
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
        page.evaluate("""async () => { const T = await import('./vendor/three.module.js?v=1.25.1'); window.THREE = T; }""")
        boot = page.evaluate("() => ({ boot: !!window.__SR_BOOTED, err: window.__SR.errors ? window.__SR.errors() : null, "
                             "docW: document.documentElement.scrollWidth, vw: innerWidth })")
        check('[%s] 부팅' % tag, boot['boot'] is True, boot)
        check('[%s] 게임 내부 오류 0' % tag, not boot['err'], boot['err'])
        check('[%s] 가로 넘침 0' % tag, boot['docW'] <= w + 1, boot['docW'])

        if tag != '390':
            page.evaluate("() => { window.__SR.start({ diff: 'rookie', view: '3p' }); window.__SR.step(1.0); }")
            page.evaluate("() => window.__SR.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.14, serveHold: true }, 44)")
            page.evaluate("""() => { const P = window.__SR.state().p;
                window.__SR.camAt(P.x, 1.35, P.z + 2.9, P.x, 1.05, P.z, 46); }""")
            page.screenshot(path=os.path.join(OUT, '%s-serve-front-320.png' % PREFIX))
            page.evaluate("() => { window.__SR.award('me', 'IN'); window.__SR.step(1.4); }")
            page.evaluate("() => { window.__SR.testServe(); window.__SR.step(1.0); }")
            page.screenshot(path=os.path.join(OUT, '%s-ingame-serve-320.png' % PREFIX))
            ctx.close()
            continue

        page.screenshot(path=os.path.join(OUT, '%s-menu-390.png' % PREFIX))
        page.evaluate("() => { window.__SR.start({ diff: 'rookie', view: '3p' }); window.__SR.step(1.0); }")

        # ---------- C/D. 내 서브 자세 ----------
        page.evaluate("() => window.__SR.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.14 }, 44)")
        idle = page.evaluate(MEASURE)
        page.evaluate("() => window.__SR.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.14, serveHold: true }, 50)")
        srv = page.evaluate(MEASURE)
        print('  serve:', json.dumps(srv, ensure_ascii=False), flush=True)
        rh, hL, hR = srv['rh'], srv['hL'], srv['hR']
        check('서브 — 자세가 켜짐(serveK ≥ 0.8)', srv['serveK'] >= 0.8, srv['serveK'])
        check('서브 — 라켓 헤드가 배꼽~가슴 높이(1.05~1.30m)',
              rh is not None and 1.05 <= rh[1] <= 1.30, rh)
        check('서브 — 라켓 헤드가 몸 앞 가운데(|x| ≤ 0.16 · z ≥ 0.25)',
              rh is not None and abs(rh[0]) <= 0.16 and rh[2] >= 0.25, rh)
        check('서브 — 셔틀 든 손이 라켓 면 바로 앞(손이 헤드보다 앞·위, 간격 ≤ 0.22m)',
              hR[2] >= rh[2] + 0.02 and hR[1] >= rh[1] - 0.04
              and ((hR[0] - rh[0]) ** 2 + (hR[1] - rh[1]) ** 2 + (hR[2] - rh[2]) ** 2) ** 0.5 <= 0.22,
              [hR, rh])
        check('서브 — 셔틀 손이 가슴 앞(|x| ≤ 0.16 · 1.10~1.32m · z ≥ 0.35)',
              abs(hR[0]) <= 0.16 and 1.10 <= hR[1] <= 1.32 and hR[2] >= 0.35, hR)
        check('서브 — 그립 손은 허리 높이(0.85~1.10m · 몸 옆)',
              0.85 <= hL[1] <= 1.10 and hL[0] <= -0.20, hL)
        check('서브 — 라켓 팔꿈치가 몸 앞(z ≥ 0.0 · 어깨보다 낮음)',
              srv['elL'][2] >= 0.0 and srv['elL'][1] <= 1.32, srv['elL'])
        check('서브 — 라켓 발이 앞선 엇갈린 스탠스(앞뒤 ≥ 0.12m, 라켓 발 z > 비라켓 발 z)',
              srv['ankL'][2] - srv['ankR'][2] >= 0.12, [srv['ankL'], srv['ankR']])
        check('서브 — 뒷발 뒤꿈치 들림(heelR ≥ 0.10)', srv['heel'][1] >= 0.10, srv['heel'])
        check('서브 — 어깨선이 라켓 쪽으로(torso.y 0.30~0.55 · v1.25의 -0.6과 반대)',
              0.30 <= srv['torso'][1] <= 0.55, srv['torso'])
        check('서브 — 상체를 살짝 숙임(torso.x 0.20~0.45)', 0.20 <= srv['torso'][0] <= 0.45, srv['torso'])
        check('서브 — 머리는 네트/셔틀 쪽(|어깨+머리 yaw| ≤ 0.35 · 고개 살짝 숙임)',
              abs(srv['torso'][1] + srv['head'][1]) <= 0.35 and -0.20 <= srv['head'][0] <= 0.20,
              [srv['torso'][1] + srv['head'][1], srv['head'][0]])
        check('서브 — 그립 손이 몸 밖으로 벌어지지 않음(|x| ≤ 0.52)', abs(hL[0]) <= 0.52, hL)

        page.evaluate("""() => { const P = window.__SR.state().p;
            window.__SR.camAt(P.x, 1.35, P.z + 2.9, P.x, 1.05, P.z, 46); }""")
        page.screenshot(path=os.path.join(OUT, '%s-serve-front-390.png' % PREFIX))
        page.evaluate("""() => { const P = window.__SR.state().p;
            window.__SR.camAt(P.x + 3.0, 1.30, P.z + 0.15, P.x, 1.05, P.z, 46); }""")
        page.screenshot(path=os.path.join(OUT, '%s-serve-side-390.png' % PREFIX))
        page.evaluate("""() => { const P = window.__SR.state().p;
            window.__SR.camAt(P.x - 2.0, 1.45, P.z + 2.2, P.x, 1.05, P.z, 46); }""")
        page.screenshot(path=os.path.join(OUT, '%s-serve-q34-390.png' % PREFIX))

        # ---------- E. 서브 스윙 연결 ----------
        traj = page.evaluate(r"""
() => {
  const S = window.__SR, b = S.body(), R = b.root, T = window.THREE;
  const wp = (o) => { const v = new T.Vector3(); o.getWorldPosition(v);
    return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  const out = [];
  for (const p of [0, 0.34, 0.5, 0.62, 1.0]) {
    S.poseLab({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.14, serveHold: true,
                swing: { type: 'serve', p: p } }, 26);
    out.push({ p, rh: wp(b.racketHead) });
  }
  return out;
}
""")
        print('  swing:', json.dumps(traj, ensure_ascii=False), flush=True)
        d0 = ((traj[0]['rh'][0] - rh[0]) ** 2 + (traj[0]['rh'][1] - rh[1]) ** 2 + (traj[0]['rh'][2] - rh[2]) ** 2) ** 0.5
        check('스윙 — 준비 자세에서 끊김 없이 시작(시작점 차이 ≤ 0.10m)', d0 <= 0.10, d0)
        push = max(t['rh'][2] for t in traj) - rh[2]
        check('스윙 — 라켓 면을 앞으로 밀어냄(앞으로 0.08~0.35m)', 0.08 <= push <= 0.35, push)
        ch = [t for t in traj if abs(t['p'] - 0.62) < 0.01][0]['rh']
        check('스윙 — 타구점이 배꼽~가슴 높이(0.95~1.30m)', 0.95 <= ch[1] <= 1.30, ch)

        # ---------- 실제 서브: 셔틀이 손에 붙어 있는지 ----------
        page.evaluate("() => { window.__SR.award('me', 'IN'); window.__SR.step(1.4); }")
        page.evaluate("() => { window.__SR.testServe(); window.__SR.step(1.0); }")
        sv = page.evaluate(MEASURE)
        dhand = ((sv['sh']['x'] - (sv['px'] + sv['hR'][0])) ** 2 + (sv['sh']['y'] - sv['hR'][1]) ** 2
                 + (sv['sh']['z'] - (sv['pz'] + sv['hR'][2])) ** 2) ** 0.5
        print('  ingame serve:', json.dumps({k: sv[k] for k in ('serveK', 'phase', 'sh')}, ensure_ascii=False),
              'hand', sv['hR'], 'dist', round(dhand, 3), flush=True)
        check('실제 서브 — 서브 자세(serveK ≥ 0.7)', sv['serveK'] >= 0.7, sv['serveK'])
        check('실제 서브 — 셔틀콕이 든 손에 붙어 있음(≤ 0.08m)', dhand <= 0.08, round(dhand, 3))
        page.screenshot(path=os.path.join(OUT, '%s-ingame-serve-390.png' % PREFIX))
        page.evaluate("() => { window.__SR.serve('short'); window.__SR.step(0.4); }")
        st2 = page.evaluate("() => window.__SR.state()")
        check('실제 서브 — 서브 스윙 후 랠리 전환', st2['phase'] in ('rally', 'point'), st2['phase'])
        page.evaluate("() => window.__SR.step(1.2)")
        st3 = page.evaluate("() => ({ phase: window.__SR.G.phase, sh: window.__SR.state().sh, rally: window.__SR.G.rallyShots })")
        check('실제 숏서브 — 셔틀이 네트를 넘어 상대 코트로(z > 0.2 또는 랠리 진행)',
              st3['sh']['z'] > 0.2 or st3['phase'] == 'point' or st3['rally'] >= 1, st3)

        # ---------- F. AI 서브 자세 ----------
        page.evaluate("() => { window.__SR.award('ai', 'IN'); }")
        for _ in range(60):
            page.evaluate("() => window.__SR.step(0.1)")
            ph = page.evaluate("() => ({ ph: window.__SR.G.phase, sv: window.__SR.G.match.server })")
            if ph['ph'] == 'serve' and ph['sv'] == 'ai':
                break
        page.evaluate("() => window.__SR.step(0.5)")
        ai1 = page.evaluate(AI_MEASURE)
        page.evaluate("() => window.__SR.step(0.4)")
        ai2 = page.evaluate(AI_MEASURE)
        print('  AI serve t0.5:', json.dumps(ai1, ensure_ascii=False), flush=True)
        print('  AI serve t0.9:', json.dumps(ai2, ensure_ascii=False), flush=True)
        check('AI 서브 — 서브 자세가 켜짐(serveK ≥ 0.8)', ai1['serveK'] >= 0.8, ai1['serveK'])
        check('AI 서브 — 공을 칠 때까지 자세 유지(0.4초 뒤에도 serveK ≥ 0.8)',
              ai2['serveK'] >= 0.8 and ai2['phase'] == 'serve', [ai2['serveK'], ai2['phase']])
        check('AI 서브 — 라켓 헤드가 배꼽~가슴·몸 앞(1.00~1.30m · 자기 코트 쪽 z ≤ -0.25)',
              ai1['rh'] is not None and 1.00 <= ai1['rh'][1] <= 1.30 and ai1['rh'][2] <= -0.25, ai1['rh'])
        check('AI 서브 — 셔틀 손이 라켓 면 바로 앞(간격 ≤ 0.24m)',
              ((ai1['hR'][0] - ai1['rh'][0]) ** 2 + (ai1['hR'][1] - ai1['rh'][1]) ** 2
               + (ai1['hR'][2] - ai1['rh'][2]) ** 2) ** 0.5 <= 0.24, [ai1['hR'], ai1['rh']])
        check('AI 서브 — 어깨선이 라켓 쪽(상대는 반대로 서므로 |torso.y| ≥ 0.30)',
              abs(ai1['torso'][1]) >= 0.30, ai1['torso'])
        dsh = 0
        ai_hand_world = ai1['handW']
        dsh2 = ((ai1['sh']['x'] - ai_hand_world[0]) ** 2 + (ai1['sh']['y'] - ai_hand_world[1]) ** 2
                + (ai1['sh']['z'] - ai_hand_world[2]) ** 2) ** 0.5
        check('AI 서브 — 든 셔틀이 AI 손에 붙어 있음(≤ 0.08m)', dsh2 <= 0.08, round(dsh2, 3))

        ap = page.evaluate("() => { const o = window.__SR.opponent.athlete; return [o.root.position.x, o.root.position.z]; }")
        page.evaluate("(a) => window.__SR.camAt(a[0] + 0.2, 1.45, a[1] - 2.3, a[0], 1.10, a[1], 42)", ap)
        page.screenshot(path=os.path.join(OUT, '%s-ai-serve-390.png' % PREFIX))

        # ---------- G. 리시브 자세 회귀 (AI가 서브한 뒤 내 리시브는 다음 서브 때) ----------
        page.evaluate("() => { window.__SR.award('ai', 'IN'); }")
        for _ in range(60):
            page.evaluate("() => window.__SR.step(0.1)")
            ph = page.evaluate("() => ({ ph: window.__SR.G.phase, sv: window.__SR.G.match.server })")
            if ph['ph'] == 'serve' and ph['sv'] == 'ai':
                break
        page.evaluate("() => window.__SR.step(0.6)")
        rv = page.evaluate(MEASURE)
        print('  recv:', json.dumps({k: rv[k] for k in ('recvK', 'serveK', 'hipY', 'rh')}, ensure_ascii=False), flush=True)
        check('리시브 — 상대 서브 때 리시브 자세(recvK ≥ 0.8)', rv['recvK'] >= 0.8, rv['recvK'])
        check('리시브 — 무릎 낮춤(대기보다 골반 ≥ 0.02m 낮음)', rv['hipY'] <= idle['hipY'] - 0.02,
              'recv %s / idle %s' % (rv['hipY'], idle['hipY']))
        check('리시브 — 라켓을 앞에 세움(헤드 z ≥ 0.15 · 0.9~1.6m)',
              rv['rh'] is not None and rv['rh'][2] >= 0.15 and 0.9 <= rv['rh'][1] <= 1.6, rv['rh'])
        page.screenshot(path=os.path.join(OUT, '%s-ingame-receive-390.png' % PREFIX))

        # ---------- H. 실제 플레이 이어짐 ----------
        phases = page.evaluate("""() => {
            const S = window.__SR;
            let phases = {};
            for (let i = 0; i < 600; i++) {
              S.step(1 / 30);
              const ph = S.G.phase;
              phases[ph] = (phases[ph] || 0) + 1;
              if (i === 240) { if (S.G.phase === 'serve' && S.G.match.server === 'me') { S.serve('short'); } }
            }
            return phases;
        }""")
        print('  play phases:', phases, flush=True)
        check('실제 플레이 — 20초 시뮬레이션에서 랠리·서브가 정상 순환',
              phases.get('rally', 0) > 60 and (phases.get('serve', 0) > 0 or phases.get('point', 0) > 0), phases)
        fin = page.evaluate("() => ({ err: window.__SR.errors(), frames: window.__SR.G.frames })")
        check('실제 플레이 후 내부 오류 0', not fin['err'], fin['err'])

        # ---------- 온라인 상대 스냅샷: hold → 같은 서브 자세 ----------
        rem = page.evaluate("""() => {
            const S = window.__SR, o = S.opponent;
            const snap = { x: 1.05, z: 2.2, yaw: Math.PI, mv: 0, st: 0.12, jp: 0,
                           hold: true, ivx: 0, ivz: 0, fresh: true };
            for (let i = 0; i < 50; i++) o.applyRemote(1 / 60, snap, 'serve');
            const T = window.THREE, v = new T.Vector3();
            const a = o.athlete;
            a.racketHead.getWorldPosition(v);
            const rh = [v.x - a.root.position.x, v.y, v.z - a.root.position.z];
            return { serveK: +a.serveK.toFixed(2), rh: rh.map((x) => +x.toFixed(3)),
                     recvK: +a.recvK.toFixed(2) };
        }""")
        print('  online remote serve:', json.dumps(rem), flush=True)
        check('온라인 상대 — 스냅샷 hold로 같은 백핸드 숏서브 자세(serveK ≥ 0.8)', rem['serveK'] >= 0.8, rem)
        check('온라인 상대 — 라켓 헤드 위치도 동일(배꼽~가슴 · 몸 앞)',
              1.00 <= rem['rh'][1] <= 1.30 and rem['rh'][2] <= -0.25, rem['rh'])
        check('온라인 스냅샷 — 서브 중 hold 값 전송', 'hold: !!(G.phase === \'serve\'' in mainjs, '')

        # 라이브 한 장 요약(서브 정면 + 인게임 + AI)
        from PIL import Image
        imgs = ['%s-serve-front-390.png' % PREFIX, '%s-serve-side-390.png' % PREFIX,
                '%s-ingame-serve-390.png' % PREFIX, '%s-ai-serve-390.png' % PREFIX,
                '%s-ingame-receive-390.png' % PREFIX]
        tiles = []
        for nm in imgs:
            fp = os.path.join(OUT, nm)
            if not os.path.exists(fp):
                continue
            im = Image.open(fp).convert('RGB')
            im.thumbnail((520, 1120))
            tiles.append(im)
        if tiles:
            wsum = sum(t.width for t in tiles)
            hmax = max(t.height for t in tiles)
            sheet = Image.new('RGB', (wsum, hmax), (10, 14, 12))
            x = 0
            for t in tiles:
                sheet.paste(t, (x, 0))
                x += t.width
            sheet.save(os.path.join(OUT, 'v1251-report-390.png'))
        ctx.close()
    browser.close()

check('콘솔 오류 0 · 페이지 예외 0', len(errors) == 0, ' | '.join(errors[:3]))

okN = sum(1 for c in checks if c['ok'])
print('\n%s %d/%d 통과 · 콘솔 오류 %d' % ('라이브' if LIVE else '로컬', okN, len(checks), len(errors)))
for e in errors[:6]:
    print(' ·', e)
with open(os.path.join(OUT, 'verify-1251-%s.json' % ('live' if LIVE else 'local')), 'w', encoding='utf8') as f:
    json.dump({'ok': okN, 'total': len(checks), 'checks': checks, 'errors': errors}, f, ensure_ascii=False, indent=1)
if not LIVE:
    httpd.shutdown()
if okN != len(checks):
    raise SystemExit(1)
