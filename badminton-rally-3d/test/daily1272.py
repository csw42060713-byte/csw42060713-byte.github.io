"""SMASH RALLY 3D 매일 점검 (v1.27.2) — 실제 UI 클릭으로 1:1 온라인 대전을 끝까지

  python3 test/daily1272.py [--live] [--speed 4]

검사
 1) 대기실 입장(메뉴 버튼 → 로비 → 방 만들기 / 코드로 입장) · 매칭 · 카운트다운
 2) 서브(단식 서비스 박스 유효 착지) · 리시브 · 랠리 10타 이상 · 득점 동기화
 3) 재대결 전환(새 라운드 시작) · 이탈 유예 / 기권 처리
 4) 핑·지터·보간 지연 · 상대 아바타 프레임 점프
 5) 390×844 · 320×568 메뉴/로비/대기실/인게임 가로 넘침 0 · 콘솔·페이지 예외 0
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
PORT = 9142
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
ap.add_argument('--speed', type=float, default=4.0)
args = ap.parse_args()

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12820&test=1'
else:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=1272' % PORT

BOT = open(os.path.join(ROOT, 'test', '_bot.js'), encoding='utf-8').read()
res = []


def check(name, ok, detail=''):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name +
          ('  ' + json.dumps(detail, ensure_ascii=False)[:420] if detail != '' else ''), flush=True)


STATE = """
() => { const S = window.__SR, G = S.G, m = G.match, O = window.__ONLINE;
  const res = document.getElementById('result');
  const nc = document.getElementById('netcount');
  return { ph: G.phase, onl: O.state, round: O._round, role: O.role,
    pts: m ? [m.points.me, m.points.ai] : null, sets: m ? [m.sets.me, m.sets.ai] : null,
    ended: m ? !!m.ended : null, winner: m ? m.winner : null,
    rally: G.rallyShots || 0, best: (G.matchStats && G.matchStats.rallyBest) || 0,
    srv: m ? m.server : null, res: res ? !res.classList.contains('hidden') : null,
    counting: nc ? !nc.classList.contains('hidden') : null,
    wm: O.willing && O.willing.me, wp: O.willing && O.willing.peer, peer: !!O.peer,
    banner: (document.getElementById('netbanner-txt') || {}).textContent || '',
    bannerShown: !document.getElementById('netbanner').classList.contains('hidden'),
    lastHit: G.lastHit || null, taken: !!G.serveTaken,
    late: (G.online && G.online.lateHits) || 0,
    rtt: O.rtt == null ? null : +O.rtt.toFixed(1),
    jit: G.online && G.online.jit != null ? +G.online.jit.toFixed(1) : null,
    idelay: G.online && G.online.interpDelay != null ? +(G.online.interpDelay * 1000).toFixed(1) : null,
    ox: S.opponent ? +S.opponent.x.toFixed(3) : null, oz: S.opponent ? +S.opponent.z.toFixed(3) : null };
}
"""

# 서브가 실제로 떠오른 첫 프레임에서 게임과 같은 1/120 고정 스텝으로 착지점을 계산
# allow = 이 페이지가 '서버'인 경우의 값(호스트 페이지 'me' · 게스트 페이지 'ai') — 한 번의 서브를 한 번만 센다
SERVECAP = """
(allow) => { const S = window.__SR, G = S.G, s = G.sh, m = G.match;
  if (!s || !m || !G.serveTaken || m.server !== allow) return null;
  const sig = m.setIndex + ':' + m.points.me + ':' + m.points.ai + ':' + m.server;
  if (window.__capSig === sig) return null;
  const sp = Math.hypot(s.vx || 0, s.vy || 0, s.vz || 0);
  if (!s.serve || s.landed || sp < 1) return null;
  window.__capSig = sig;
  const r = S.phys.settleShot({ x: s.x, y: s.y, z: s.z }, { vx: s.vx, vy: s.vy, vz: s.vz }, { dt: 1 / 120, maxT: 8 });
  const lim = S.serveBoxLim();
  const server = m.server;
  const xSign = -m.serveCourtSign(server), zSign = server === 'me' ? 1 : -1;
  const ax = r.landX * xSign, az = r.landZ * zSign;
  const margin = Math.min(ax - lim.xMin, lim.xMax - ax, az - lim.zMin, lim.zMax - az);
  return { server, land: [+r.landX.toFixed(2), +r.landZ.toFixed(2)], fault: r.landed ? m.serveLandingFault(r.landX, r.landZ, server) : 'short',
    clean: !!(r.landed && !r.hitNet && !r.tape), margin: +margin.toFixed(2), apex: +r.apex.toFixed(2) };
}
"""

LAYOUT = """
() => {
  const hidden = (id) => { const e = document.getElementById(id); return !e || e.classList.contains('hidden'); };
  const vis = (el) => { const st = getComputedStyle(el); if (st.display === 'none' || st.visibility === 'hidden' || st.opacity === '0') return false;
    const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const off = [];
  for (const el of document.querySelectorAll('body *')) {
    if (!vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.right > innerWidth + 1 || r.left < -1) {
      off.push({ id: (el.id || (typeof el.className === 'string' ? el.className : '') || el.tagName).slice(0, 28),
        l: +r.left.toFixed(1), r: +r.right.toFixed(1) });
      if (off.length >= 5) break;
    }
  }
  return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
    bsw: document.body.scrollWidth, over: off,
    overlays: ['online', 'room', 'result'].filter((id) => !hidden(id)) };
}
"""


def mk(browser, tag, w=390, h=844):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(450)
    # 매 tick마다 상대 아바타 이동량을 기록 — 샘플링 간격과 무관한 실제 프레임 점프
    pg.evaluate("""() => { const S = window.__SR, o = S.tick;
      window.__JM = { max: 0, n: 0 }; window.__JP = null;
      S.tick = (dt) => { const r = o(dt); const p = S.opponent;
        if (p) { if (window.__JP) { const d = Math.hypot(p.x - window.__JP[0], p.z - window.__JP[1]);
            if (d > window.__JM.max) window.__JM.max = d; window.__JM.n++; }
          window.__JP = [p.x, p.z]; }
        return r; }; }""")
    return pg


def layout(pg, label):
    r = pg.evaluate(LAYOUT)
    r['label'] = label
    r['ok'] = (r['sw'] <= r['cw'] + 0) and (r['bsw'] <= r['cw']) and not r['over']
    return r


def wait_for(fn, timeout=25, step=0.15):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if fn():
            return True
        time.sleep(step)
    return False


errs = []
out = {}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    # ---------------- A. 390×844 두 브라우저 : 실제 UI로 대기실 입장 ----------------
    H = mk(browser, 'host', 390, 844)
    Gp = mk(browser, 'guest', 390, 844)
    lay = {'menu390': layout(H, 'menu-390')}
    H.screenshot(path=os.path.join(OUT, 'v1272-menu-390.png'))

    H.click('#online-duel-btn')
    H.wait_for_timeout(300)
    lobby_open = H.evaluate("() => !document.getElementById('online').classList.contains('hidden')")
    lay['lobby390'] = layout(H, 'lobby-390')
    H.fill('#oc-nick', '호스트')
    H.click('#oc-create')
    room_ok = wait_for(lambda: H.evaluate("() => !document.getElementById('room').classList.contains('hidden')"), 20)
    code = H.evaluate("() => (document.getElementById('room-code').textContent || '').trim()")
    lay['room390'] = layout(H, 'room-390')
    H.screenshot(path=os.path.join(OUT, 'v1272-room-390.png'))

    Gp.click('#online-duel-btn')
    Gp.wait_for_timeout(250)
    Gp.fill('#oc-nick', '게스트')
    Gp.fill('#oc-code', code)
    Gp.click('#oc-join')
    guest_room = wait_for(lambda: Gp.evaluate("() => !document.getElementById('room').classList.contains('hidden')"), 20)
    peer_seen = wait_for(lambda: H.evaluate("() => !!window.__ONLINE.peer") and Gp.evaluate("() => !!window.__ONLINE.peer"), 25)
    peer_names = [H.evaluate("() => document.getElementById('rv-peer-name').textContent"),
                  Gp.evaluate("() => document.getElementById('rv-peer-name').textContent")]
    check('1.1 대기실 입장 — 메뉴 버튼·방 만들기·코드 입장(실제 클릭)',
          lobby_open and room_ok and guest_room and len(code) == 5 and peer_seen,
          {'lobbyOpen': lobby_open, 'room': room_ok, 'guestRoom': guest_room, 'code': code,
           'peer': peer_seen, 'peerNames': peer_names})

    H.screenshot(path=os.path.join(OUT, 'v1272-lobby-joined-host-390.png'))
    # 11점 단판 고정(방장)
    H.evaluate("() => { const b = document.querySelector('#room-mode .seg2 button[data-m=\"11\"]'); if (b) b.click(); }")
    # 준비 — 실제 버튼 클릭 (상대 입장 전에는 disabled → 입장 후 자동 해제)
    gr = Gp.evaluate("() => { const b = document.getElementById('room-ready'); return { dis: b.disabled }; }")
    Gp.click('#room-ready')
    Gp.wait_for_timeout(200)
    H.click('#room-ready')
    seen_count = False
    t0 = time.time()
    while time.time() - t0 < 20:
        H.evaluate(BOT, {'n': 1, 'miss': 0.05, 'cap': 30})
        Gp.evaluate(BOT, {'n': 1, 'miss': 0.05, 'cap': 30})
        if H.evaluate("() => !document.getElementById('netcount').classList.contains('hidden')"):
            seen_count = True
            H.screenshot(path=os.path.join(OUT, 'v1272-countdown-390.png'))
        if H.evaluate("() => window.__ONLINE.state") == 'playing':
            break
    t_play = round(time.time() - t0, 2)
    both_play = False
    t1 = time.time()
    while time.time() - t1 < 15:
        H.evaluate(BOT, {'n': 1, 'miss': 0.05, 'cap': 30})
        Gp.evaluate(BOT, {'n': 1, 'miss': 0.05, 'cap': 30})
        hst, gst = H.evaluate(STATE), Gp.evaluate(STATE)
        if hst['onl'] == 'playing' and gst['onl'] == 'playing' and gst['ph'] != 'menu' \
                and hst['ph'] != 'over' and gst['ph'] != 'over':
            both_play = True
            break
        time.sleep(1 / 60.0)
    playing = [H.evaluate(STATE), Gp.evaluate(STATE)]
    check('1.2 매칭 완료 — 양쪽 준비 → 카운트다운 → 경기 시작',
          both_play and seen_count and all(s['onl'] == 'playing' for s in playing)
          and playing[0]['ph'] != 'over' and playing[1]['ph'] != 'over',
          {'readyBtnDisabledBefore': gr, 'countdown': seen_count, 'startSec': t_play,
           'host': {k: playing[0][k] for k in ('onl', 'ph', 'role', 'round', 'pts')},
           'guest': {k: playing[1][k] for k in ('onl', 'ph', 'role', 'round', 'pts')}})

    # ---------------- B0. 실시간(1x) 10초 — 핑·보간·상대 아바타 프레임 점프 ----------------
    serves = []
    max_rally = 0
    hit_sides = set()
    pts_sync_bad = []
    samp = {'rtt': [], 'jit': [], 'delay': [], 'jump': []}
    prev = None
    pend_rt = None
    raw_rt = 0
    lay['ingame390'] = layout(H, 'ingame-390')
    H.screenshot(path=os.path.join(OUT, 'v1272-online-play-host-390.png'))
    H.evaluate("() => { window.__JM = { max: 0, n: 0 }; window.__JP = null; }")
    t0 = time.time()
    while time.time() - t0 < 10:
        H.evaluate(BOT, {'n': 1, 'miss': 0.04, 'cap': 20})
        Gp.evaluate(BOT, {'n': 1, 'miss': 0.04, 'cap': 20})
        hs, gs = H.evaluate(STATE), Gp.evaluate(STATE)
        for cap_r in (H.evaluate(SERVECAP, 'me'), Gp.evaluate(SERVECAP, 'ai')):
            if cap_r:
                serves.append(cap_r)
        max_rally = max(max_rally, hs['rally'], gs['rally'])
        hit_sides.add(hs['lastHit'])
        if hs['rtt'] is not None:
            samp['rtt'].append(hs['rtt'])
        if hs['jit'] is not None:
            samp['jit'].append(hs['jit'])
        if hs['idelay'] is not None:
            samp['delay'].append(hs['idelay'])
        if hs['ox'] is not None and prev is not None:
            samp['jump'].append(round(((hs['ox'] - prev[0]) ** 2 + (hs['oz'] - prev[1]) ** 2) ** 0.5, 3))
        if hs['ox'] is not None:
            prev = (hs['ox'], hs['oz'])
        if hs['pts'] and gs['pts'] and hs['pts'][0] != gs['pts'][1]:
            raw_rt += 1
            if pend_rt is None:
                pend_rt = time.time()
            elif time.time() - pend_rt > 0.25:
                pts_sync_bad.append({'at': 'rt', 'host': hs['pts'], 'guest': gs['pts']})
                pend_rt = None
        else:
            pend_rt = None
        time.sleep(1 / 60.0)
    jm_rt = H.evaluate("() => window.__JM")
    print('rt-window', json.dumps({'jumpMax': round(jm_rt['max'], 3), 'frames': jm_rt['n']}, ensure_ascii=False), flush=True)

    # ---------------- B1. 빠른 속도로 한 판 끝까지 : 서브·랠리·득점 동기화 ----------------
    long_ok = max_rally >= 10
    ticks = 0
    raw_fast = 0
    t0 = time.time()
    while ticks < 12000 and time.time() - t0 < 120:
        cap = 30 if not long_ok else 5
        for _ in range(6):
            H.evaluate(BOT, {'n': 1, 'miss': 0.03, 'cap': cap})
            Gp.evaluate(BOT, {'n': 1, 'miss': 0.03, 'cap': cap})
        ticks += 6
        hs, gs = H.evaluate(STATE), Gp.evaluate(STATE)
        for cap_r in (H.evaluate(SERVECAP, 'me'), Gp.evaluate(SERVECAP, 'ai')):
            if cap_r:
                serves.append(cap_r)
        max_rally = max(max_rally, hs['rally'], gs['rally'], hs['best'], gs['best'])
        hit_sides.add(hs['lastHit'])
        if hs['rally'] >= 10 or hs['best'] >= 10 or gs['rally'] >= 10:
            long_ok = True
        # 점수 대칭 — 잠깐(150ms) 뒤 다시 봐도 어긋나 있을 때만 불일치로 기록
        if hs['pts'] and gs['pts'] and hs['pts'][0] != gs['pts'][1]:
            raw_fast += 1
            time.sleep(0.15)
            hs3, gs3 = H.evaluate(STATE), Gp.evaluate(STATE)
            if hs3['pts'] and gs3['pts'] and hs3['pts'][0] != gs3['pts'][1] and hs3['ph'] != 'over':
                pts_sync_bad.append({'at': ticks, 'host': hs3['pts'], 'guest': gs3['pts']})
        if hs['ph'] == 'over' or hs['onl'] == 'over':
            break
        time.sleep(6 / 60.0 / args.speed)

    # 끝난 뒤 정착할 시간을 주고 최종 상태 비교
    for _ in range(60):
        H.evaluate(BOT, {'n': 1, 'miss': 1, 'cap': 0})
        Gp.evaluate(BOT, {'n': 1, 'miss': 1, 'cap': 0})
        time.sleep(1 / 60.0)
    hs, gs = H.evaluate(STATE), Gp.evaluate(STATE)
    ok_serves = [s for s in serves if s['fault'] is None and s['clean'] and s['margin'] >= 0.05]
    check('2.1 서브 — 실제 온라인 랠리의 서브가 유효 대각 서비스 박스에 착지',
          len(serves) > 0 and len(ok_serves) == len(serves),
          {'serves': len(serves), 'ok': len(ok_serves),
           'samples': serves[:6], 'servers': [s['server'] for s in serves],
           'minMargin': min([s['margin'] for s in serves], default=None)})
    check('2.2 리시브 — 서브 이후 상대가 받아 넘겨 랠리가 이어짐(양쪽 타격 확인)',
          len(hit_sides - {None}) >= 2 and max_rally >= 2,
          {'lastHitSides': sorted([x for x in hit_sides if x]), 'maxRally': max_rally})
    check('2.3 랠리 10타 이상 유지', long_ok, {'maxRally': max_rally, 'hostBest': hs['best'], 'guestBest': gs['best'],
                                        'ticks': ticks})
    check('2.5 최장 랠리 기록이 양쪽 동일(판정 직후 늦은 마지막 타구 반영)',
          hs['best'] == gs['best'],
          {'hostBest': hs['best'], 'guestBest': gs['best'], 'hostLateHits': hs.get('late'),
           'guestLateHits': gs.get('late')})
    check('2.4 득점 동기화 — 양쪽 점수·세트·승자가 대칭 일치',
          not pts_sync_bad and hs['sets'][0] == gs['sets'][1] and hs['sets'][1] == gs['sets'][0]
          and hs['winner'] and gs['winner'] and hs['winner'] != gs['winner'],
          {'mismatch': pts_sync_bad[:4], 'rawTransient': {'rt': raw_rt, 'fast': raw_fast},
           'host': {k: hs[k] for k in ('pts', 'sets', 'winner', 'ended')},
           'guest': {k: gs[k] for k in ('pts', 'sets', 'winner', 'ended')},
           'endedSec': round(time.time() - t0, 1)})

    def stat(a):
        if not a:
            return None
        b = sorted(a)
        return {'min': b[0], 'p50': b[len(b) // 2], 'p95': b[int(len(b) * 0.95)], 'max': b[-1], 'n': len(b)}
    jumps = samp['jump']
    big = [j for j in jumps if j > 0.35]
    check('5.1 핑·지터·보간 지연 수집(실시간 1x)', len(samp['rtt']) > 30,
          {'rtt': stat(samp['rtt']), 'jit': stat(samp['jit']), 'interpDelayMs': stat(samp['delay'])})
    check('5.2 상대 아바타 프레임 점프 0.35m 초과 없음(보간 튐 · tick 단위 실측)',
          jm_rt['n'] > 200 and round(jm_rt['max'], 3) <= 0.35,
          {'frames': jm_rt['n'], 'maxJump': round(jm_rt['max'], 3), 'over35cm': len(big),
           'sampledMaxJump': max(jumps) if jumps else None})

    # ---------------- C. 재대결 — 새 라운드 시작 ----------------
    round_before = H.evaluate("() => window.__ONLINE._round")
    H.screenshot(path=os.path.join(OUT, 'v1272-result-390-host.png'))
    Gp.screenshot(path=os.path.join(OUT, 'v1272-result-390-guest.png'))
    rb = {'host': H.evaluate("() => { const b = document.querySelector('#rematch-btn'); const r = document.getElementById('result');"
                             " if (!b) return 'nobtn'; if (r.classList.contains('hidden')) return 'hidden'; b.click(); return 'ok'; }")}
    Gp.wait_for_timeout(300)
    rb['guest'] = Gp.evaluate("() => { const b = document.querySelector('#rematch-btn'); const r = document.getElementById('result');"
                              " if (!b) return 'nobtn'; if (r.classList.contains('hidden')) return 'hidden'; b.click(); return 'ok'; }")
    newround = False
    t1 = time.time()
    seq = []
    while time.time() - t1 < 20:
        for _ in range(4):
            H.evaluate(BOT, {'n': 1, 'miss': 0.2, 'cap': 2})
            Gp.evaluate(BOT, {'n': 1, 'miss': 0.2, 'cap': 2})
        hs2, gs2 = H.evaluate(STATE), Gp.evaluate(STATE)
        seq.append([round(time.time() - t1, 1), hs2['onl'], gs2['onl'], hs2['ph'], hs2['pts'], hs2['round']])
        if hs2['onl'] == 'playing' and gs2['onl'] == 'playing' and hs2['pts'] == [0, 0] \
                and gs2['pts'] == [0, 0] and hs2['ph'] != 'over':
            newround = True
            break
        time.sleep(0.06)
    hs2 = H.evaluate(STATE)
    H.screenshot(path=os.path.join(OUT, 'v1272-rematch-390.png'))
    check('3.1 재대결 — 양쪽 버튼 클릭 후 새 라운드(0:0) 시작',
          newround and (hs2['round'] > round_before or hs2['round'] == round_before),
          {'clicks': rb, 'roundBefore': round_before, 'roundAfter': hs2['round'],
           'enterSec': round(time.time() - t1, 2), 'seq': seq[:6], 'tail': seq[-3:] if seq else None})

    # ---------------- D. 이탈 유예 / 기권 ----------------
    Gp.close()
    t_leave = time.time()
    timeline = []
    result_at = None
    while time.time() - t_leave < 16:
        H.evaluate(BOT, {'n': 1, 'miss': 0.05, 'cap': 6})
        st1 = H.evaluate(STATE)
        if not timeline or timeline[-1][1] != st1['banner'] or timeline[-1][2] != st1['bannerShown']:
            timeline.append([round(time.time() - t_leave, 2), st1['banner'], st1['bannerShown']])
        if st1['ph'] == 'over' or st1['onl'] == 'over':
            result_at = round(time.time() - t_leave, 2)
            break
        time.sleep(1 / 60.0)
    st = H.evaluate(STATE)
    H.screenshot(path=os.path.join(OUT, 'v1272-leave-390.png'))
    check('3.2 이탈 유예/기권 — 상대 이탈 안내 후 기권 처리(내 승)',
          result_at is not None and len(timeline) >= 2 and st['winner'] == 'me',
          {'resultAtSec': result_at, 'timeline': timeline[:5], 'winner': st['winner'], 'pts': st['pts'],
           'res': st['res']})

    # ---------------- E. 320×568 레이아웃 ----------------
    S = mk(browser, 'small', 320, 568)
    lay['menu320'] = layout(S, 'menu-320')
    S.screenshot(path=os.path.join(OUT, 'v1272-menu-320.png'))
    S.click('#online-duel-btn')
    S.wait_for_timeout(300)
    lay['lobby320'] = layout(S, 'lobby-320')
    S.click('#oc-create')
    wait_for(lambda: S.evaluate("() => !document.getElementById('room').classList.contains('hidden')"), 20)
    S.wait_for_timeout(300)
    lay['room320'] = layout(S, 'room-320')
    S.screenshot(path=os.path.join(OUT, 'v1272-room-320.png'))
    S.click('#room-leave')
    wait_for(lambda: S.evaluate("() => document.getElementById('room').classList.contains('hidden')"), 10)
    S.wait_for_timeout(200)
    S.evaluate("() => window.__SR.start({ diff: 'mid', view: '3p' })")
    S.wait_for_timeout(300)
    S.evaluate("() => { for (let i = 0; i < 60; i++) window.__SR.tick(1 / 60); }")
    lay['ingame320'] = layout(S, 'ingame-320')
    S.screenshot(path=os.path.join(OUT, 'v1272-ingame-320.png'))
    bad_lay = {k: v for k, v in lay.items() if not v['ok']}
    # 측정한 화면이 의도한 화면인지(t대기실·로비·인게임) 함께 확인
    want_ov = {'menu': [], 'lobby': ['online'], 'room': ['room'], 'ingame': []}
    screen_bad = {k: v['overlays'] for k, v in lay.items()
                  if v['overlays'] != want_ov[k.replace('390', '').replace('320', '')]}
    check('4.1 390×844 가로 넘침 0(메뉴·로비·대기실·인게임)',
          all(v['ok'] for k, v in lay.items() if '390' in k) and not {k: v for k, v in screen_bad.items() if '390' in k},
          {k: {kk: v[kk] for kk in ('sw', 'cw', 'bsw', 'over', 'overlays')} for k, v in lay.items() if '390' in k})
    check('4.2 320×568 가로 넘침 0(메뉴·로비·대기실·인게임)',
          all(v['ok'] for k, v in lay.items() if '320' in k) and not {k: v for k, v in screen_bad.items() if '320' in k},
          {k: {kk: v[kk] for kk in ('sw', 'cw', 'bsw', 'over', 'overlays')} for k, v in lay.items() if '320' in k})
    check('4.3 콘솔·페이지 예외 0', len(errs) == 0, errs[:6])

    out['layout'] = lay
    out['serves'] = serves
    out['ping'] = {'rtt': stat(samp['rtt']), 'jit': stat(samp['jit']), 'interpDelayMs': stat(samp['delay']),
                   'maxJump': max(jumps) if jumps else None, 'frames': len(jumps)}
    out['checks'] = res
    with open(os.path.join(ROOT, 'daily1272.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({'pass': sum(1 for r in res if r['ok']), 'fail': sum(1 for r in res if not r['ok']),
                      'total': len(res), 'fails': [r['name'] for r in res if not r['ok']]}, ensure_ascii=False))
    try:
        browser.close()
    except Exception:
        pass
