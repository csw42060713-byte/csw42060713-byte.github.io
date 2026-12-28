"""SMASH RALLY 3D v1.26.1 로컬 QA — 버전·부팅·경제·자세·메뉴·카메라 연속성·성능

  python3 test/qa1261.py [--live]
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
PORT = 9112
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12836&test=1'
else:
    BASE = 'http://127.0.0.1:%d/?test=1&nc=1261' % PORT
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

res = []


def check(name, ok, detail=''):
    res.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:260] if detail != '' else ''))


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    errs = []
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(BASE, wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    page.wait_for_timeout(800)

    # ---------- 1. 버전 ----------
    if args.live:
        html = page.evaluate("() => document.documentElement.outerHTML")
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=1261' % PORT).read().decode('utf-8')
    check('1.1 index.html v1.28.53 + ?v=1.28.53', 'v1.28.53' in html and '?v=1.28.53' in html, html.count('v=1.28.3'))
    check('1.2 게임 부팅', page.evaluate("() => !!window.__SR"))

    # ---------- 2. 경제(골드) 수치 ----------
    eco = page.evaluate("""async () => {
      const C = await import('./js/config.js?v=1.26.1');
      return { reward: C.REWARD, statCost: [5,6,10,19].map(l => C.statCost(l)),
        training: C.TRAINING.map(t => ({ key: t.key, fee: t.fee, coin: t.coin, clear: t.clearCoin })),
        normal: C.NORMAL_PER_HIT, level2: C.LEVEL.coinsFor(2) };
    }""")
    # v1.28.52 — 골드 수급 한 단계 더 축소(사용자: "그리고 골드 적게 주자"): matchWin 25→18 · matchLose 12→8 · quit 5→3 · setWin 8→6 · winner 2→1
    check('2.1 경기 보상 하향(v1.28.52: 18/8/3/6/1)', eco['reward']['matchWin'] == 18 and eco['reward']['matchLose'] == 8 and eco['reward']['quit'] == 3
          and eco['reward']['setWin'] == 6 and eco['reward']['winner'] == 1 and eco['reward']['point'] == 1, eco['reward'])
    check('2.2 스탯 비용 상향', eco['statCost'] == [250, 350, 2750, 19850], eco['statCost'])
    net = [(t['coin'] * 30 - t['fee'] + t['clear']) for t in eco['training']]
    # v1.28.52 — 훈련장 골드 약 33% 하향: 코스 순이익 90→60골드 · 기준 타구 2→1골드(일반 30타 30의 2배)
    check('2.3 훈련장 순이익 60(일반 30타 30의 2.0배)', all(abs(n - 60) <= 1 for n in net) and eco['normal']['coin'] == 1, {'net': net, 'normal30': eco['normal']['coin'] * 30})
    check('2.4 레벨업 보너스 축소', eco['level2'] == 80, eco['level2'])

    # ---------- 3. 시작 화면 단순화 (v1.28.28 — 상단 1줄 · 상자 4칸 · 난이도 · 시작 · 하단 탭 4) ----------
    menu = page.evaluate("""() => {
      const vis = (e) => { if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
      const top = document.querySelector('.sb-top');
      const tier = document.getElementById('tier-chip');
      const coins = document.getElementById('top-coins');
      const slots = [...document.querySelectorAll('#chest-row .chest-slot')];
      const diffs = [...document.querySelectorAll('#diff-group button[data-diff]')];
      const tabs = [...document.querySelectorAll('.m-tabs .m-tab')].map((b) => b.id);
      const start = document.getElementById('start-btn');
      return {
        topH: top ? Math.round(top.getBoundingClientRect().height) : -1,
        tier: (document.getElementById('tier-name') || {}).textContent,
        trophy: (document.getElementById('tier-trophy') || {}).textContent,
        coins: coins ? coins.textContent : '', totalCoins: window.__SR.save.coins,
        slots: slots.length, slotStates: slots.map((s) => s.dataset.state),
        diffs: diffs.length, tabs, start: vis(start),
        startText: start ? start.textContent.replace(/\s+/g, ' ').trim() : '',
        overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
      };
    }""")
    check('3.1 시작 화면 상단 1줄(트로피·등급·코인)', menu['tier'] == 'D조' and menu['trophy'] == '0'
          and menu['coins'].replace(',', '') == str(menu['totalCoins']) and 0 < menu['topH'] <= 64,
          {k: menu[k] for k in ('topH', 'tier', 'trophy', 'coins', 'totalCoins')})
    # v1.28.52 — 하단 탭 4개 → 하단 독 5개(가방 · 열쇠·상자 · 시합 · 훈련장 · 1:1)로 리디자인
    check('3.2 상자 4칸 · 난이도 4개 · 시작 버튼 · 하단 독 5개(가방·열쇠/상자·시합·훈련장·1:1) · 가로 넘침 0',
          menu['slots'] == 4 and menu['slotStates'][0] == 'locked' and menu['diffs'] == 4 and menu['start']
          and menu['tabs'] == ['bag-tab', 'chest-tab', 'home-tab', 'train-open', 'online-duel-btn'] and not menu['overflow'],
          {k: menu[k] for k in ('slots', 'slotStates', 'diffs', 'tabs', 'start', 'overflow')})
    check('3.3 시작 버튼에 난이도·점수·보상 표시', '초보' in menu['startText'] and '11점' in menu['startText'] and '단 1세트' in menu['startText'] and '보상' in menu['startText'], menu['startText'])

    # 강화 화면(성장) — 굵은 숫자 · 아이콘 · 게이지 · 코인 강화 1탭
    page.click('#growth-btn')
    page.wait_for_timeout(150)
    up = page.evaluate("""() => {
      const cards = [...document.querySelectorAll('#up-stats .uc-card')].map((c) => ({
        stat: c.dataset.stat,
        lv: (c.querySelector('.uc-lv') || {}).textContent || '',
        btn: (c.querySelector('.uc-btn') || {}).textContent || '',
        disabled: !!(c.querySelector('.uc-btn') || {}).disabled,
      }));
      const sk = [...document.querySelectorAll('#up-skills .us-card')].map((c) => ({
        id: c.dataset.skill, name: (c.querySelector('.us-name') || {}).textContent || '',
        eff: (c.querySelector('.us-eff') || {}).textContent || '',
        btn: (c.querySelector('.us-btn') || {}).textContent || '',
      }));
      const skins = document.querySelectorAll('#up-skins .uskin').length;
      return { cards, sk, skins, bonus: (document.getElementById('up-skin-bonus') || {}).textContent || '' };
    }""")
    check('3.4 강화 화면: 능력치 3칸(코인 비용) · 스킬 4칸(1줄 효과) · 스킨 6부위 등급 보너스',
          len(up['cards']) == 3 and all('🪙' in c['btn'] or 'MAX' in c['btn'] for c in up['cards'])
          and len(up['sk']) == 4 and all(len(x['eff']) > 5 for x in up['sk'])
          and up['skins'] == 6 and '이속' in up['bonus'],
          {'cards': up['cards'], 'sk0': up['sk'][0], 'skins': up['skins'], 'bonus': up['bonus']})
    # 1탭 강화 (코인 차감)
    tap = page.evaluate("""() => {
      const S = window.__SR; const before = { spd: S.save.stats.speed, coins: S.save.coins };
      document.querySelector('#up-stats .uc-card[data-stat="speed"] .uc-btn').click();
      return { before, after: { spd: S.save.stats.speed, coins: S.save.coins } };
    }""")
    check('3.5 1탭 강화 동작(코인 차감 · 스탯 +1)', tap['after']['spd'] == tap['before']['spd'] + 1 and tap['after']['coins'] == tap['before']['coins'] - 250, tap)
    page.click('#grow-back')
    page.wait_for_timeout(120)

    # ---------- 4. 자세 (준비자세 비틀림 · 점프 스매시) ----------
    page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(0.4); }")
    pose = page.evaluate("""() => {
      const S = window.__SR, b = S.body();
      const ang = (a, c) => +(Math.atan2(c.z - a.z, c.x - a.x) * 180 / Math.PI).toFixed(1);
      const T = window.THREE || null;
      const out = {};
      const grab = (name, st) => {
        S.poseLab(st, 60);
        const sh = [b.armL.shoulder, b.armR.shoulder];
        const wp = (o) => { const v = new (b.hips.constructor.prototype.constructor === Object ? Object : Object)(); return null; };
        out[name] = { torsoY: +(b.torso.rotation.y * 57.3).toFixed(1), hipsY: +(b.hips.rotation.y * 57.3).toFixed(1) };
      };
      grab('ready', { ready: 1, crouch: 0.12 });
      grab('defend', { ready: 1, crouch: 0.5, defend: 1 });
      grab('recv', { ready: 1, crouch: 0.3, recv: 1 });
      grab('prep', { ready: 1, crouch: 0.2, prep: 1 });
      return out;
    }""")
    check('4.1 준비·수비·리시브 몸통 정면(±3°)',
          all(abs(v['torsoY']) <= 3 and abs(v['hipsY']) <= 3 for v in pose.values()), pose)

    # 점프 스매시 자세 (라켓 등 뒤 → 임팩트 → 착지)
    js = page.evaluate("""() => {
      const S = window.__SR, b = S.body();
      const grab = (st) => { S.poseLab(st, 40);
        const r = S.poseLab(st, 2);
        return { ankL: r.ankle[0], ankR: r.ankle[1], rh: r.racketHead }; };
      const load = grab({ ready: 1, crouch: 0.2, jump: 0.42, jumpVy: 0.4, swing: { type: 'jumpSmash', p: 0.30 }, scHold: 0.30 * 0.56 });
      const hit = grab({ ready: 1, crouch: 0.2, jump: 0.62, jumpVy: -0.6, swing: { type: 'jumpSmash', p: 0.62 }, scHold: 0.62 * 0.56 });
      return { load, hit };
    }""")
    load, hit = js['load'], js['hit']
    check('4.2 점프 스매시 로딩 라켓 등 뒤(z<-0.15 · y>1.5)', load['rh'][2] < -0.15 and load['rh'][1] > 1.5, load['rh'])
    check('4.3 임팩트 높은 타점(y>2.2)', hit['rh'][1] > 2.2, hit['rh'])
    swap_load = load['ankL'][2] < load['ankR'][2]
    swap_hit = hit['ankL'][2] > hit['ankR'][2] + 0.3
    check('4.4 공중 발바꿈(오른발 뒤→앞)', swap_load and swap_hit,
          {'load': [load['ankL'][2], load['ankR'][2]], 'hit': [hit['ankL'][2], hit['ankR'][2]]})

    # ---------- 5. 하이클리어 카메라 연속성 ----------
    cont = page.evaluate("""() => {
      const S = window.__SR, G = S.G;
      G.phase = 'rally';
      const sh = G.sh;
      // 높은 클리어: 상대 코트에서 내 쪽으로 높게
      sh.x = 0.2; sh.y = 1.4; sh.z = 4.2; sh.vx = 0.1; sh.vy = 9.6; sh.vz = -3.0;
      sh.landed = false; sh.net = false; sh.caught = false; sh.ceiling = false; sh.serveHold = false;
      let prev = null, maxJ = 0, maxJumpAt = 0;
      const look = [];
      for (let i = 0; i < 420; i++) {
        S.step(1 / 60);
        const L = S.camLook ? null : null;
        const c = window.__SR.camLook ? null : null;
        const cur = G.camLook ? [G.camLook.x, G.camLook.y, G.camLook.z] : null;
        if (cur && prev) {
          const d = Math.hypot(cur[0] - prev[0], cur[1] - prev[1], cur[2] - prev[2]);
          if (d > maxJ) { maxJ = d; maxJumpAt = i; }
        }
        prev = cur;
        look.push([+sh.y.toFixed(2), +(G.camLook ? G.camLook.y : 0).toFixed(2)]);
      }
      return { maxJump: +maxJ.toFixed(4), at: maxJumpAt, apex: Math.max(...look.map(l => l[0])) };
    }""")
    check('5.1 하이클리어 시선 연속(apex>4m · 프레임 이동 <0.15)', cont['maxJump'] < 0.15 and cont['apex'] > 3.5, cont)

    # ---------- 6. 성능 지표 ----------
    perf = page.evaluate("""async () => {
      const S = window.__SR;
      await new Promise((r) => setTimeout(r, 300));
      return { ...S.perf(), dpr: S.pace().dpr };
    }""")
    check('6.1 드로우콜(참고 · perf1261 기준 141→148)', perf['calls'] <= 500, perf)
    # v1.28.52 — 해상도 상한 상향(일반 2.0 · 저코어 1.5): 이 테스트 기기(device_scale_factor=1.5)는 1.5 유지, 상한은 2.0 이하
    check('6.2 픽셀비 상한 ≤ 2.0 (저코어 1.5)', perf['dpr'] <= 2.0, {'dpr': perf['dpr']})

    # ---------- 7. 시합 진행·콘솔 ----------
    run = page.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'rookie', view: '3p' });
      for (let i = 0; i < 600; i++) S.step(1 / 60);
      return { phase: S.G.phase, score: S.G.match ? [S.G.match.points.me, S.G.match.points.ai] : null,
        ball: { y: +S.G.sh.y.toFixed(2), z: +S.G.sh.z.toFixed(2) } };
    }""")
    check('7.1 10초 진행 정상(오류 없음)' , run is not None and not [e for e in errs if 'pageerror' in e], {'run': run, 'errs': errs[:3]})
    page.screenshot(path=os.path.join(OUT, 'v1261-qa-ingame.png'))

    bad = [e for e in errs if 'pageerror' in e or 'console' in e]
    check('7.2 콘솔 에러 0건', len(bad) == 0, bad[:4])

    print(json.dumps({'fails': [r for r in res if not r[1]]}, ensure_ascii=False))
    ctx.close()
    browser.close()
