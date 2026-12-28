# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.52 검증 — 월요일 '1. 게임 기획' 딥다이브 + 메인 메뉴 3D 프레이밍 수정.

  python3 test/verify-v12850.py            # 로컬
  python3 test/verify-v12850.py --live     # 라이브

점검:
  A. 버전·정적 마커 (index/package/sw/privacy/css/main.js/ui.js)
  B. 390×844 메인 메뉴 — 실제 로비 카메라(step 후)로 3D 선수 전신이 '보이는 띠'(전술 카드 아래~하단 패널 위)에
     들어오고 카드·패널에 가리지 않음 + 전술 카드/단계 진행 텍스트 가독성 + 캡처 저장
  C. 320×568 메인 메뉴 — 좁은 띠에 상반신(얼굴·상체·라켓) 자동 전환 프레이밍
  D. 11점 단 1세트 듀스·게임 포인트 HUD 안내 (10:10 듀스 · 11:10 게임 포인트 · 14:14 15점 선취 · 12:10 종료)
  E. 일일 미션 '스매시로 3점 뽑기' — 점프 스매시·점프 컷도 스매시로 집계(드롭은 제외)
  F. 콘솔·페이지 예외 0
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

VER = '1.28.54'
PORT = 9381
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12854&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12854' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:420] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '&' if '?' in path else '?'
    try:
        r = urllib.request.urlopen(ORIGIN + path + sep + 'nc=12854', timeout=30)
        return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


# ---------------- A. 정적 파일 ----------------
st, html = get('index.html')
check('A1 index.html v%s + ?v=%s (구버전 1.28.49 없음)' % (VER, VER),
      st == 200 and ('v' + VER) in html and ('?v=' + VER) in html and '1.28.49' not in html, {'http': st})
st, pkg = get('package.json')
check('A2 package.json %s' % VER, st == 200 and '"version": "%s"' % VER in pkg, {'http': st})
st, sw = get('sw.js')
check('A3 sw.js VERSION %s · 캐시 court-smash-v%s · privacy.html 셸' % (VER, VER),
      st == 200 and "VERSION = '%s'" % VER in sw and './privacy.html' in sw, {'http': st})
st, priv = get('privacy.html')
check('A4 privacy.html %s' % VER, st == 200 and VER in priv and '1.28.49' not in priv, {'http': st})
st, css = get('css/style.css')
cm = {'deuce': '.sb-set-label.deuce' in css, 'gpoint': '.sb-set-label.gpoint' in css,
      'strip': '.menu-center .tactic-strip {' in css and 'background: rgba(255, 255, 255, 0.92);' in css}
check('A5 style.css: 듀스/게임포인트 배지(.sb-set-label.deuce/.gpoint) · 전술 카드 흰 배경 유지', st == 200 and all(cm.values()), cm)
st, mj = get('js/main.js')
mm = {
    'solver': 'function solveMenuFrame(' in mj and 'function menuFrame(' in mj and 'MENU_FACE_YAW' in mj,
    'order': 'updatePlayerBody(rawDt, 0);\n    updateMenuCam(rawDt);' in mj,
    'smashJump': mj.count('SPEED_BADGE.smashShots.indexOf(G.lastShotType)') == 2,
    'vq': '?v=%s' % VER in mj,
}
check('A6 main.js: 메뉴 프레이밍 솔버(실제 투영 이분 탐색) · updatePlayerBody→updateMenuCam 순서 · 점프 스매시 집계 2곳',
      st == 200 and all(mm.values()), mm)
st, uj = get('js/ui.js')
um = {'sit': 'm.situation()' in uj, 'deuce': "'듀스'" in uj, 'gp': "'게임 포인트'" in uj, 'cap': "sit.capAt + '점 선취'" in uj}
check('A7 ui.js: updateHud 가 Match.situation() 으로 듀스·게임 포인트·15점 선취 표시', st == 200 and all(um.values()), um)

# ---------------- B/C. 메인 메뉴 프레이밍 ----------------
OVER = """() => {
  const off = [];
  for (const el of document.querySelectorAll('body *')) {
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || st.opacity === '0') continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) continue;
    if (r.right > innerWidth + 1 || r.left < -1) off.push({ id: (el.id || (typeof el.className === 'string' ? el.className : '') || el.tagName).slice(0, 26), l: +r.left.toFixed(1), r: +r.right.toFixed(1) });
    if (off.length > 5) break;
  }
  return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, off };
}"""

SEED = """() => {
  const S = window.__SR;
  S.save.flags.played = true; S.save.flags.onboarded = true; S.save.flags.crosshint = true;
  S.save.stats = { stamina: 10, speed: 10, power: 10 }; S.statsSync();
  S.save.coins = 480; S.setTrophy(320);
  S.toMenu(); S.ui.showMenu(true); S.ui.refreshMenu();
  S.step(0.25);            // v1.28.52 — 실제 로비 카메라(updateMenuCam)가 도는 상태로 캡처
  return window.__SR.menuProj();
}"""

MENU_RECTS = """() => {
  const r = (sel) => { const e = document.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect(); return { t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1) }; };
  const alpha = (c) => { const m = /rgba?\\(([^)]+)\\)/.exec(c); if (!m) return 1; const p = m[1].split(',').map(Number); return p.length < 4 ? 1 : p[3]; };
  const strip = document.querySelector('.menu-center .tactic-strip');
  const sub = document.querySelector('.menu-center .tactic-strip .ts-sub');
  const chip = document.querySelector('.menu-center .tactic-strip .ts-chip');
  const tp = document.querySelector('.menu-center .tier-progress span');
  return {
    strip: r('#tactic-strip'), tier: r('.tier-progress'), body: r('.m-body'), top: r('.sb-top'),
    stripBgA: alpha(getComputedStyle(strip).backgroundColor), chipBgA: alpha(getComputedStyle(chip).backgroundColor),
    tpBgA: alpha(getComputedStyle(tp).backgroundColor), subColor: getComputedStyle(sub).color,
    stripText: strip.textContent.replace(/\\s+/g, ' ').trim(),
    tpText: document.querySelector('#tp-next') ? document.querySelector('#tp-next').textContent : '',
  };
}"""

errs = []
with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=8000)   # v1.28.54 스플래시 페이드아웃 완료 대기
    pg.wait_for_timeout(350)

    proj390 = pg.evaluate(SEED)
    pg.wait_for_timeout(200)
    r390 = pg.evaluate(MENU_RECTS)
    o390 = pg.evaluate(OVER)
    pg.screenshot(path=os.path.join(OUT, 'v12850-menu-390.png'))

    fr = proj390['frame']
    head = proj390['headTop']; eyes = proj390['eyes']; chin = proj390['chin']; foot = proj390['foot']; rack = proj390['racket']; hip = proj390['hip']
    check('B1 390×844 메뉴: 로비 카메라 가동(cam z %.1f, d=%.2f) · 프레이밍 스팬=%s(전신) · px/m %.0f' %
          (proj390['cam']['pos'][2], fr['d'], fr['span'], fr['pxPerM']),
          fr['span'] == 'full' and abs(proj390['cam']['pos'][2] - fr['d'] * -1) > 0.5 or (fr['span'] == 'full' and fr['d'] > 2.0 and proj390['cam']['pos'][2] < -4.0), fr)
    check('B2 390×844: 머리끝 %.1f ≥ 전술 카드 아래 %.1f · 발 %.1f ≤ 하단 패널 위 %.1f — 카드/패널에 가림 없음' %
          (head['y'], r390['strip']['b'], foot['y'], r390['body']['t']),
          head['y'] >= r390['strip']['b'] + 2 and foot['y'] <= r390['body']['t'] - 2,
          {'head': head['y'], 'stripB': r390['strip']['b'], 'foot': foot['y'], 'bodyT': r390['body']['t']})
    check('B3 390×844: 얼굴·상체·라켓이 띠 안 — 눈 %.1f · 어깨 %.1f · 가슴 %.1f · 골반 %.1f · 라켓 %.1f (모두 %.1f~%.1f)' %
          (eyes['y'], proj390['shoulder']['y'], proj390['chest']['y'], hip['y'], rack['y'], r390['strip']['b'], r390['body']['t']),
          all(r390['strip']['b'] <= v['y'] <= r390['body']['t'] for v in (eyes, proj390['shoulder'], proj390['chest'], hip, rack)), proj390['bbox'])
    check('B4 390×844: 얼굴 크기(머리끝→턱) %.1fpx ≥ 40px · 가로 화면 안(%s)' % (chin['y'] - head['y'], proj390['bbox']),
          (chin['y'] - head['y']) >= 40 and proj390['bbox']['x0'] >= 0 and proj390['bbox']['x1'] <= 390, {'face': round(chin['y'] - head['y'], 1)})
    check('B5 390×844: 전술 카드 가독성 유지 — 배경 α %.2f · 칩 α %.2f · 단계 진행 pill α %.2f · 카드문구 "%s" · 넘침 0' %
          (r390['stripBgA'], r390['chipBgA'], r390['tpBgA'], r390['stripText'][:24]),
          r390['stripBgA'] >= 0.8 and r390['chipBgA'] >= 0.08 and r390['tpBgA'] >= 0.8 and '오늘의 전술 도전' in r390['stripText']
          and '단계' not in r390['stripText'] and r390['tpText'] != '' and not o390['off'] and o390['sw'] <= o390['cw'],
          {'off': o390['off']})

    # ---------------- D. 듀스 · 게임 포인트 HUD 안내 ----------------
    HUD = """(pts) => {
      const S = window.__SR, G = S.G;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.3);
      const m = G.match;
      m.points.me = pts[0]; m.points.ai = pts[1];
      S.ui.updateHud(m);
      const lab = document.getElementById('set-label');
      const mid = document.querySelector('.sb-mid');
      return { txt: lab.textContent, cls: lab.className, deuce: lab.classList.contains('deuce'), gpoint: lab.classList.contains('gpoint'),
               l: +lab.getBoundingClientRect().left.toFixed(1), r: +lab.getBoundingClientRect().right.toFixed(1),
               sw: mid.scrollWidth, cw: mid.clientWidth, sit: m.situation() };
    }"""
    d1 = pg.evaluate(HUD, [9, 3])
    check('D1 HUD 9:3 → 라벨 "%s" (평소 1세트 · 강조 없음)' % d1['txt'], d1['txt'] == '1세트' and not d1['deuce'] and not d1['gpoint'], d1)
    d2 = pg.evaluate(HUD, [10, 10])
    check('D2 HUD 10:10 → 라벨 "%s" + deuce 배지 (10:10부터 2점 차가 나야 종료)' % d2['txt'], d2['txt'] == '듀스' and d2['deuce'] and d2['sit']['deuce'], d2)
    d3 = pg.evaluate(HUD, [11, 10])
    check('D3 HUD 11:10 → 라벨 "%s" + gpoint 배지 (다음 1점이 승부)' % d3['txt'], d3['txt'] == '게임 포인트' and d3['gpoint'] and d3['sit']['atPoint'] == 'match', d3)
    d4 = pg.evaluate(HUD, [14, 14])
    check('D4 HUD 14:14 → 라벨 "%s" (15점 선취 캡)' % d4['txt'], d4['txt'] == '15점 선취' and d4['deuce'], d4)
    check('D5 듀스 라벨 가로 넘침 없음 (.sb-mid 안) — 11:10 라벨 폭 %.1fpx ≤ 중앙칸 %dpx' % (d3['r'] - d3['l'], d3['cw']), d3['l'] >= 0 and d3['r'] <= 390 and d3['sw'] <= d3['cw'] + 1, d3)

    # 실제 흐름: 10:10 → 11:10(게임 포인트) → 12:10 승리 종료
    FLOW = """() => {
      const S = window.__SR, G = S.G;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.3);
      G.match.points.me = 10; G.match.points.ai = 10;
      S.award('me', 'IN'); S.step(0.35);
      const a = { txt: document.getElementById('set-label').textContent, me: G.match.points.me, ai: G.match.points.ai, ended: G.match.ended };
      S.award('me', 'IN'); S.step(0.35);
      const b = { me: G.match.points.me, ai: G.match.points.ai, ended: G.match.ended, winner: G.match.winner };
      return { a, b };
    }"""
    fl = pg.evaluate(FLOW)
    check('D6 실제 흐름 10:10 → 11:10 "%s"(계속) → 12:10 종료·winner=%s' % (fl['a']['txt'], fl['b']['winner']),
          fl['a']['txt'] == '게임 포인트' and not fl['a']['ended'] and fl['b']['ended'] and fl['b']['winner'] == 'me', fl)

    # ---------------- E. 일일 미션 '스매시로 3점 뽑기' — 점프 스매시 포함 ----------------
    SMASH = """(kind) => {
      const S = window.__SR, G = S.G;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.3);
      const before = (G.matchStats.smashWinners || 0);
      S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 2.25, y: 0.42, z: 5.9, vx: 0, vy: -1.0, vz: 0.15, from: 'me' });
      G.lastShotType = kind; G.lastHit = 'me';
      for (let i = 0; i < 30 && G.phase === 'rally'; i++) S.step(1 / 60);
      return { kind, before, after: (G.matchStats.smashWinners || 0), winners: G.matchStats.winners || 0,
               me: G.match.points.me, ai: G.match.points.ai, log: (G.log || []).slice(-1)[0] || null };
    }"""
    e1 = pg.evaluate(SMASH, 'jumpSmash')
    check('E1 점프 스매시로 득점 → smashWinners %d→%d (스매시 미션 집계)' % (e1['before'], e1['after']),
          e1['after'] == e1['before'] + 1 and e1['me'] == 1, e1)
    e2 = pg.evaluate(SMASH, 'jumpCut')
    check('E2 점프 컷으로 득점 → smashWinners %d→%d' % (e2['before'], e2['after']), e2['after'] == e2['before'] + 1 and e2['me'] == 1, e2)
    e3 = pg.evaluate(SMASH, 'drop')
    check('E3 드롭으로 득점 → smashWinners 변화 없음(%d→%d, 스매시 아님)' % (e3['before'], e3['after']),
          e3['after'] == e3['before'] and e3['me'] == 1, e3)

    MISSION = """() => {
      const S = window.__SR, G = S.G;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.3);
      const c0 = S.save.daily && S.save.daily.c ? (S.save.daily.c.smash || 0) : 0;
      for (const kind of ['jumpSmash', 'jumpSmash']) {
        S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 2.25, y: 0.42, z: 5.9, vx: 0, vy: -1.0, vz: 0.15, from: 'me' });
        G.lastShotType = kind; G.lastHit = 'me';
        for (let i = 0; i < 30 && G.phase === 'rally'; i++) S.step(1 / 60);
        G.phase = 'serve'; G.match.points.me = G.match.points.me; // 다음 랠리 준비
      }
      const sw = G.matchStats.smashWinners || 0;
      for (let i = 0; i < 12 && !G.match.ended; i++) { S.award('me', 'IN'); S.step(0.35); }
      S.step(1.2);
      return { sw, c0, c1: S.save.daily.c.smash || 0, rows: S.progress.missionRows().filter(r => r.id === 'smash').map(r => ({ val: r.val, target: r.target })) };
    }"""
    ms = pg.evaluate(MISSION)
    check('E4 경기 정산 → 일일 미션 카운터 smash %d→%d (점프 스매시 2득점 반영 · 목표 %s)' % (ms['c0'], ms['c1'], ms['rows']),
          ms['sw'] == 2 and ms['c1'] >= ms['c0'] + 2 and ms['rows'] and ms['rows'][0]['val'] >= min(2, ms['rows'][0]['target']), ms)

    # ---------------- C. 320×568 ----------------
    ctx2 = br.new_context(viewport={'width': 320, 'height': 568}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg2 = ctx2.new_page()
    pg2.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg2.goto(BASE, wait_until='load', timeout=60000)
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg2.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=8000)
    pg2.wait_for_timeout(350)
    proj320 = pg2.evaluate(SEED)
    pg2.wait_for_timeout(200)
    r320 = pg2.evaluate(MENU_RECTS)
    o320 = pg2.evaluate(OVER)
    pg2.screenshot(path=os.path.join(OUT, 'v12850-menu-320.png'))
    fr2 = proj320['frame']
    h2 = proj320['headTop']; e2 = proj320['eyes']; c2 = proj320['chin']; ck2 = proj320['chest']; rk2 = proj320['racket']
    check('C1 320×568 메뉴: 띠 %.0f~%.0f(%.0fpx) → 프레이밍 스팬=%s · px/m %.0f' % (fr2['top'], fr2['bottom'], fr2['bottom'] - fr2['top'], fr2['span'], fr2['pxPerM']),
          fr2['span'] in ('chest', 'hip') and fr2['bottom'] > fr2['top'] + 60, fr2)
    check('C2 320×568: 머리끝 %.1f ≥ 카드 아래 %.1f · 가슴 %.1f ≤ 패널 위 %.1f — 얼굴·상체·라켓 보임' %
          (h2['y'], r320['strip']['b'], ck2['y'], r320['body']['t']),
          h2['y'] >= r320['strip']['b'] + 2 and ck2['y'] <= r320['body']['t'] + 1 and rk2['y'] >= r320['strip']['b'] and rk2['y'] <= r320['body']['t'],
          {'head': h2['y'], 'stripB': r320['strip']['b'], 'chest': ck2['y'], 'bodyT': r320['body']['t'], 'racket': rk2['y']})
    lob3 = pg2.evaluate("""() => ({ appCls: document.getElementById('app').className, sceneVis: getComputedStyle(document.getElementById('scene')).visibility,
      bg: getComputedStyle(document.getElementById('menu')).backgroundImage,
      band: Math.round(document.querySelector('.m-body').getBoundingClientRect().top - document.querySelector('#tactic-strip').getBoundingClientRect().bottom) })""")
    check('C3 (v1.28.54 대체) 320×568 로비: 3D 캔버스 숨김 + 밝은 경기장 배경(lobby-bg.jpg) + 전술 카드~하단 패널 띠 > 80px',
          'menu-on' in lob3['appCls'] and lob3['sceneVis'] == 'hidden' and 'lobby-bg.jpg' in lob3['bg'] and lob3['band'] > 80, lob3)
    check('C4 320×568: 전술 카드/단계 진행 텍스트 표시 · 가독성(카드 α %.2f · pill α %.2f) · 넘침 0' % (r320['stripBgA'], r320['tpBgA']),
          '오늘의 전술 도전' in r320['stripText'] and r320['tpText'] != '' and r320['stripBgA'] >= 0.8 and r320['tpBgA'] >= 0.8 and not o320['off'] and o320['sw'] <= o320['cw'],
          {'off': o320['off']})

    # 320 HUD 듀스 라벨 넘침
    d320 = pg2.evaluate(HUD, [11, 10])
    check('C5 320×568 HUD 11:10 → "%s" 라벨이 중앙칸(%dpx) 안에 들어감 (폭 %.1fpx)' % (d320['txt'], d320['cw'], d320['r'] - d320['l']),
          d320['txt'] == '게임 포인트' and d320['l'] >= 0 and d320['r'] <= 320 and d320['sw'] <= d320['cw'] + 1, d320)

    check('F1 콘솔·페이지 예외 0 (390·320 전 점검)', len(errs) == 0, errs[:5])

    rep = {'version': 'v' + VER, 'live': bool(args.live), 'pass': len([r for r in res if r['ok']]),
           'fail': len([r for r in res if not r['ok']]), 'fails': fails, 'results': res,
           'menu390': {'proj': proj390, 'rects': r390}, 'menu320': {'proj': proj320, 'rects': r320}}
    fn = 'verify-v12850-live.json' if args.live else 'verify-v12850.json'
    json.dump(rep, open(os.path.join(OUT, fn), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'pass': rep['pass'], 'fail': rep['fail'], 'fails': fails, 'report': os.path.join(OUT, fn)}, ensure_ascii=False))
    br.close()
sys.exit(1 if fails else 0)
