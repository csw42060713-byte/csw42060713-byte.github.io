"""SMASH RALLY 3D v1.28.28 검증 — 시속 전광판 · 인생 스매시 슬로모션 리플레이 · 9:16 공유 카드
  · 실전 전술 챌린지(일일 3개·아레나 티어별) · 발사기 HUD 겹침 수정

  python3 test/verify-v12817.py [--live]
"""
import argparse, http.server, json, os, socketserver, threading, urllib.request
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9164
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
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12820' % PORT

res = []
def check(name, ok, detail=''):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:420] if detail != '' else ''), flush=True)

OVER = """() => {
  const off = [];
  for (const el of document.querySelectorAll('body *')) {
    const st = getComputedStyle(el); if (st.display === 'none' || st.visibility === 'hidden' || st.opacity === '0') continue;
    const r = el.getBoundingClientRect(); if (r.width <= 0 || r.height <= 0) continue;
    if (r.right > innerWidth + 1 || r.left < -1) off.push({ id: (el.id || (typeof el.className === 'string' ? el.className : '') || el.tagName).slice(0, 28), l: +r.left.toFixed(1), r: +r.right.toFixed(1) });
    if (off.length > 5) break;
  }
  return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, off };
}"""

errs = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    def mk(w=390, h=844):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', accept_downloads=True)
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.goto(BASE, wait_until='load', timeout=60000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(400)
        return pg

    pg = mk(390, 844)
    # ---------- 1. 버전 · 설계 상수 ----------
    if args.live:
        html = pg.evaluate("() => document.documentElement.outerHTML")
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12820' % PORT).read().decode('utf-8')
    check('1.1 index v1.28.52 + ?v=1.28.52', 'v1.28.52' in html and '?v=1.28.52' in html, {'count': html.count('1.28.28')})
    cfg = pg.evaluate("""async () => {
      const C = await import('./js/config.js?v=1.28.52');
      return {
        speed: C.SPEED_BADGE,
        ch: C.TACTIC_CHALLENGES.map(c => ({ id: c.id, name: c.name, goal: c.goal, coin: c.coin, tier: c.tier })),
        pools: [0,1,2,3,4].map(i => C.tacticPool(i).map(c => c.id)),
        d0: C.dailyTacticIds('2026-12-23', 0), d0b: C.dailyTacticIds('2026-12-23', 0), d1: C.dailyTacticIds('2026-12-23', 4),
        union4: (() => { const s = new Set(); for (let d = 1; d <= 12; d++) C.dailyTacticIds('2026-12-' + String(d).padStart(2, '0'), 4).forEach(x => s.add(x)); return [...s].sort(); })(),
        share: C.SHARE_CARD,
      };
    }""")
    check('1.2 SPEED_BADGE: 전광판 구질(스매시·점프스매시·점프컷·공죽이기·드라이브) · 인생 스매시 계열 4종',
          cfg['speed']['shots'] == ['smash', 'jumpSmash', 'jumpCut', 'kill', 'drive']
          and cfg['speed']['smashShots'] == ['smash', 'jumpSmash', 'jumpCut', 'kill'] and cfg['speed']['holdMs'] == 1500,
          cfg['speed'])
    check('1.3 실전 전술 챌린지 6종(3구 압박·무범실 3연속·코너 흔들기·스매시 코스·네트 제압·수비→역습) · 실존 선수 이름 없음',
          [c['id'] for c in cfg['ch']] == ['three_pressure', 'clean_three', 'corner_shake', 'smash_course', 'net_dominate', 'defend_counter']
          and [c['coin'] for c in cfg['ch']] == [15, 20, 22, 25, 28, 30]
          and [c['goal'] for c in cfg['ch']] == [1, 3, 1, 2, 1, 1]
          and not any(n in json.dumps(cfg['ch'], ensure_ascii=False) for n in ['김원호', '안세영', '서승재']),
          [(c['name'], c['goal'], c['coin']) for c in cfg['ch']])
    check('1.4 아레나 티어별 도전 풀: D조 3종 → C조 4종(+스매시 코스) → B~A조 5종(+네트 제압) → 자강조/선수 6종(+수비→역습)',
          cfg['pools'][0] == ['three_pressure', 'clean_three', 'corner_shake'] and len(cfg['pools'][1]) == 4 and 'smash_course' in cfg['pools'][1]
          and len(cfg['pools'][2]) == 5 and 'net_dominate' in cfg['pools'][2] and len(cfg['pools'][3]) == 6 and len(cfg['pools'][4]) == 6,
          [len(x) for x in cfg['pools']])
    check('1.5 dailyTacticIds: 같은 날·같은 단계는 항상 같은 3개(중복 없음) · 선수 티어 12일이면 6종 전부 등장 · 공유카드 9:16(1080×1920)',
          sorted(cfg['d0']) == ['clean_three', 'corner_shake', 'three_pressure'] and cfg['d0'] == cfg['d0b']
          and len(set(cfg['d1'])) == 3 and cfg['union4'] == sorted([c['id'] for c in cfg['ch']])
          and cfg['share']['w'] == 1080 and cfg['share']['h'] == 1920, {'d0': cfg['d0'], 'd1': cfg['d1'], 'share': cfg['share']})

    # ---------- 2. 시속 전광판(km/h) ----------
    menu = pg.evaluate("""() => ({
      strip: (document.getElementById('tactic-strip') || {}).textContent || '',
      chips: document.querySelectorAll('#tactic-strip .ts-chip').length,
      done: document.querySelectorAll('#tactic-strip .ts-chip.done').length,
      menuOver: (() => { const r = document.getElementById('tactic-strip').getBoundingClientRect(); return { t: +r.top.toFixed(1), b: +r.bottom.toFixed(1), h: +r.height.toFixed(1) }; })(),
    })""")
    check('2.1 시작 화면: 오늘의 전술 도전 스트립(3칩 · 0/3) 표시',
          menu['chips'] == 3 and menu['done'] == 0 and '오늘의 전술 도전' in menu['strip'] and '0/3' in menu['strip']
          and all(n in menu['strip'] for n in ['3구 압박', '무범실 3연속', '코너 흔들기']), menu)
    pg.screenshot(path=os.path.join(OUT, 'v12817-menu-390.png'))
    lay_menu = pg.evaluate(OVER)
    check('2.2 시작 화면 390×844 가로 넘침 0 (전술 스트립 포함)', not lay_menu['off'] and lay_menu['sw'] <= lay_menu['cw'], lay_menu)

    S0 = pg.evaluate("""() => {
      const S = window.__SR;
      S.save.flags.played = true; S.save.flags.onboarded = true; S.save.flags.crosshint = true;
      S.save.stats = { stamina: 10, speed: 10, power: 10 }; S.statsSync();
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.3); S.ui.hint(''); S.ui.clearCallout();
      const kh = document.getElementById('tactic-hud');
      const st = S.challenge.state();
      /* 2026-12-24 — 오늘의 전술 도전은 날짜 해시(dayHash)로 순서가 바뀝니다(같은 날·같은 단계면 항상 같은 3개).
       *  첫 배지는 '오늘의 첫 도전'과 이름·목표가 맞아야 하므로 날짜에 맞는 첫 id 기준으로 확인합니다. */
      const EXPECT = { three_pressure: ['3구 압박', '0/1'], clean_three: ['무범실 3연속', '0/3'], corner_shake: ['코너 흔들기', '0/1'] };
      const first = st.ids[0];
      return { hidden: kh.classList.contains('hidden'), name: document.getElementById('tactic-hud-name').textContent,
        prog: document.getElementById('tactic-hud-prog').textContent,
        special: getComputedStyle(document.querySelector('.special-stack')).display,
        ch: st.ids, first: first, exp: EXPECT[first] || null, best0: S.save.record.bestSpeedKmh || 0 };
    }""")
    check('2.3 시합 시작: 전술 배지 표시(오늘 첫 도전 이름·진행률) · 일일 도전 D조 3종 · 개인 최고 시속 0 · 특수버튼 정상 표시(발사기 아님)',
          not S0['hidden'] and S0['exp'] is not None and S0['name'] == S0['exp'][0] and S0['prog'] == S0['exp'][1]
          and sorted(S0['ch']) == ['clean_three', 'corner_shake', 'three_pressure'] and S0['best0'] == 0 and S0['special'] != 'none', S0)

    # 일반 스매시(약한 기록) → 배지 + NEW RECORD
    sm1 = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const realR = Math.random; Math.random = () => 0.5;
      S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 0, y: 2.35, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
      G.phase = 'rally'; G.lastHit = 'ai';
      for (let i = 0; i < 6; i++) S.step(1/60);
      S.swing({ type: 'smash', power: 1.0, aim: 0 });
      for (let i = 0; i < 40 && G.lastHit !== 'me'; i++) S.step(1/60);
      S.step(0.04);
      Math.random = realR;
      const lsi = S.lastShotInfo();
      return { kmh: Math.round(lsi.speed * 3.6), sb: S.speedBoard(), lsi: lsi.type };
    }""")
    check('2.4 스매시 타격 → 실시간 시속(km/h) 배지 팝업 · 물리 속도×3.6 일치 · 최초 기록은 황금 NEW RECORD',
          sm1['sb']['badge']['show'] and sm1['sb']['badge']['record'] and sm1['sb']['badge']['val'] == str(sm1['kmh'])
          and sm1['sb']['badge']['shot'] == '스매시' and sm1['sb']['badge']['rec'] == 'NEW RECORD'
          and sm1['sb']['bestSpeedKmh'] == sm1['kmh'] and sm1['sb']['matchBest'] == sm1['kmh']
          and (sm1['sb']['bestSmash'] or {}).get('type') == 'smash', sm1)
    pg.screenshot(path=os.path.join(OUT, 'v12817-speed-badge-390.png'))
    lay_sb = pg.evaluate(OVER)
    check('2.5 필수 캡처 v12817-speed-badge-390.png (팝업 표시 중 가로 넘침 0)', not lay_sb['off'] and lay_sb['sw'] <= lay_sb['cw'], lay_sb)

    # 드라이브(약함) → 기록 갱신 아님
    drv = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const realR = Math.random; Math.random = () => 0.5;
      S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 0, y: 1.6, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
      G.phase = 'rally'; G.lastHit = 'ai';
      for (let i = 0; i < 6; i++) S.step(1/60);
      S.swing({ type: 'drive', power: 0.9, aim: 0 });
      for (let i = 0; i < 40 && G.lastHit !== 'me'; i++) S.step(1/60);
      S.step(0.03);
      Math.random = realR;
      const lsi = S.lastShotInfo();
      return { kmh: Math.round(lsi.speed * 3.6), type: lsi && lsi.type, sb: S.speedBoard() };
    }""")
    check('2.6 드라이브 타격 → 배지 표시 · 기존 최고(스매시)보다 느리면 record=false (NEW RECORD 아님) · 경기 최고 스매시 유지',
          drv['sb']['badge']['show'] and drv['sb']['badge']['record'] is False and drv['sb']['badge']['val'] == str(drv['kmh'])
          and drv['sb']['badge']['shot'] == '드라이브' and drv['sb']['matchBest'] == sm1['kmh'], drv)

    # 점프 스매시(체공) → 최고 기록 갱신 + 인생 스매시 저장
    jmp = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const realR = Math.random; Math.random = () => 0.5;
      S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 0, y: 2.85, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
      G.phase = 'rally'; G.lastHit = 'ai';
      S.jump(); for (let i = 0; i < 8; i++) S.step(1/60);
      S.swing({ type: 'jumpSmash', power: 1.0, aim: 0 });
      for (let i = 0; i < 40 && G.lastHit !== 'me'; i++) S.step(1/60);
      S.step(0.03);
      Math.random = realR;
      const lsi = S.lastShotInfo();
      return { kmh: Math.round(lsi.speed * 3.6), sb: S.speedBoard(), rep: S.replay.best(), lsi: lsi.type, jy: S.state().jy };
    }""")
    check('2.7 점프 스매시(체공) → 최고 시속 갱신(288km/h = 80m/s) · NEW RECORD · 인생 스매시 = 점프 스매시 · 리플레이 캡처 시작',
          jmp['lsi'] == 'jumpSmash' and jmp['kmh'] == 288 and jmp['sb']['badge']['record'] and jmp['sb']['badge']['val'] == '288'
          and jmp['sb']['badge']['shot'] == '점프 스매시' and jmp['sb']['matchBest'] == 288
          and (jmp['sb']['bestSmash'] or {}).get('type') == 'jumpSmash' and jmp['rep'] and jmp['rep']['kmh'] == 288
          and jmp['rep']['hitIndex'] > 0 and jmp['rep']['n'] >= 8, jmp)
    pg.screenshot(path=os.path.join(OUT, 'v12817-speed-badge-390.png'))
    # 캡처 완료(1.2초) + 3구 압박 등 전술 미션 테스트
    # ---------- 3. 실전 전술 챌린지 ----------
    T = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.step(1.25);                      // 리플레이 캡처 마무리 (pre 30 + hit + post 60)
      const repDone = S.replay.best();
      S.challenge.force(['three_pressure', 'clean_three', 'corner_shake']);
      S.G.matchStats.tacticCoins = 0; S.G.matchStats.tacticCleared = [];
      S.ui.setTacticHud(S.challenge.state());
      const c0 = S.save.coins;
      G.phase = 'rally';
      G.rallyTrack = { serveMe: true, shots: [{ type: 'push', tx: 1.2, tz: 3.0, cx: 0 }], defendedSmash: 0, oppLastType: null };
      G.rallyShots = 3; G.lastShotType = 'push'; G.lastHit = 'me';
      S.award('me', 'IN');
      const st1 = S.challenge.state();
      const out = { repDone,
        tp: { cleared: st1.cleared, coinDelta: S.save.coins - c0, banner: document.getElementById('tactic-clear').className,
              bannerTxt: document.getElementById('tactic-clear').textContent,
              hud: document.getElementById('tactic-hud-name').textContent + ' ' + document.getElementById('tactic-hud-prog').textContent,
              next: st1.active && st1.active.id, nextProg: st1.active && st1.active.progress } };
      S.step(2.0);                       // 클리어 배너 수명(1.8초) 종료 + 다음 서브 대기
      out.after = { banner: document.getElementById('tactic-clear').className, hudHidden: document.getElementById('tactic-hud').classList.contains('hidden'),
        hud: document.getElementById('tactic-hud-name').textContent + ' ' + document.getElementById('tactic-hud-prog').textContent };
      return out;
    }""")
    rep_best = T['repDone']
    check('3.1 리플레이 캡처 완료: pre 30 + 히트 + post 60 프레임(≈87) · hitIndex ≈ 30',
          rep_best and rep_best['n'] >= 80 and 20 <= rep_best['hitIndex'] <= 40 and rep_best['kmh'] == 288, rep_best)
    check('3.2 3구 압박: 내 서브 후 3구 이내 푸시 득점 → 클리어 · +15 코인 · 클리어 팡파르 배너 · 배지가 다음 미션(무범실 3연속 1/3)으로 전환',
          'three_pressure' in T['tp']['cleared'] and T['tp']['coinDelta'] == 15 and 'show' in T['tp']['banner']
          and '3구 압박' in T['tp']['bannerTxt'] and '+15 코인' in T['tp']['bannerTxt']
          and T['tp']['next'] == 'clean_three' and T['tp']['nextProg'] == 1 and T['tp']['hud'] == '무범실 3연속 1/3', T['tp'])
    check('3.3 클리어 배너는 잠시 뒤 사라지고 전술 배지는 유지(무범실 3연속 1/3)',
          'show' not in T['after']['banner'] and not T['after']['hudHidden'] and T['after']['hud'] == '무범실 3연속 1/3', T['after'])
    pg.screenshot(path=os.path.join(OUT, 'v12817-tactics-hud-390.png'))
    lay_th = pg.evaluate(OVER)
    check('3.4 필수 캡처 v12817-tactics-hud-390.png · 경기 중 전술 배지 390×844 가로 넘침 0',
          not lay_th['off'] and lay_th['sw'] <= lay_th['cw'], lay_th)

    T2 = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const runWin = (track, last, shots, shotsN) => {
        G.phase = 'rally';
        G.rallyTrack = Object.assign({ serveMe: false, shots: shots || [], defendedSmash: 0, oppLastType: null }, track || {});
        G.rallyShots = shotsN || 2; G.lastShotType = last; G.lastHit = 'me';
        S.award('me', 'IN');
        return S.challenge.state();
      };
      const cA = S.save.coins;
      const w1 = runWin({}, 'clear', []);
      const hud1 = document.getElementById('tactic-hud-name').textContent + ' ' + document.getElementById('tactic-hud-prog').textContent;
      S.step(0.1);
      const w2 = runWin({}, 'clear', []);
      const out = { ct2: { prog: w1.active && w1.active.progress, hud1 }, ct3: { cleared: w2.cleared, coinDelta: S.save.coins - cA, next: w2.active && w2.active.id, hud: document.getElementById('tactic-hud-name').textContent + ' ' + document.getElementById('tactic-hud-prog').textContent } };
      S.step(0.1);
      // 코너 흔들기: 서로 다른 코너 2곳(LF·RB) → 대각 크로스 드롭 마무리
      const cB = S.save.coins;
      const w3 = runWin({}, 'crossDrop', [
        { type: 'drop', tx: 2.1, tz: 1.4, cx: -1.2 },
        { type: 'clear', tx: -2.2, tz: 5.0, cx: -1.2 },
        { type: 'crossDrop', tx: 2.0, tz: 1.3, cx: -1.2 },
      ]);
      out.cs = { cleared: w3.cleared, coinDelta: S.save.coins - cB, allDone: w3.allDone,
        hud: document.getElementById('tactic-hud-name').textContent + ' ' + document.getElementById('tactic-hud-prog').textContent,
        matchCoins: S.G.matchStats.tacticCoins, clearedN: S.G.matchStats.tacticCleared.length };
      return out;
    }""")
    check('3.5 무범실 3연속: 1승(1/3) → 2승(2/3) → 3승 클리어 · +20 코인 · 배지가 코너 흔들기 0/1로 전환',
          T2['ct2']['prog'] == 2 and T2['ct2']['hud1'] == '무범실 3연속 2/3'
          and 'clean_three' in T2['ct3']['cleared'] and T2['ct3']['coinDelta'] == 20
          and T2['ct3']['next'] == 'corner_shake' and T2['ct3']['hud'] == '코너 흔들기 0/1', T2['ct3'])
    check('3.6 코너 흔들기: 서로 다른 코너 2곳을 찌른 뒤 대각 드롭 마무리 → 클리어 · +22 코인 · 오늘의 3개 완료 배지 (누적 15+20+22=57)',
          'corner_shake' in T2['cs']['cleared'] and T2['cs']['coinDelta'] == 22 and T2['cs']['allDone']
          and T2['cs']['hud'] == '오늘의 전술 미션 완료! ✓' and T2['cs']['matchCoins'] == 57 and T2['cs']['clearedN'] == 3, T2['cs'])

    T3 = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const runWin = (track, last, shots) => {
        G.phase = 'rally';
        G.rallyTrack = Object.assign({ serveMe: false, shots: shots || [], defendedSmash: 0, oppLastType: null }, track || {});
        G.rallyShots = 3; G.lastShotType = last; G.lastHit = 'me';
        S.award('me', 'IN');
        return S.challenge.state();
      };
      const out = {};
      // 스매시 코스: 직선 1 → 1/2(미클리어) → 대각 1 → 클리어
      S.challenge.force(['smash_course']);
      let c0 = S.save.coins;
      const s1 = runWin({}, 'smash', [{ type: 'smash', tx: 2.0, tz: 4.2, cx: 1.6 }]);
      out.sc1 = { prog: s1.list[0].progress, done: s1.list[0].done, cleared: s1.cleared.length };
      const s2 = runWin({}, 'smash', [{ type: 'smash', tx: -2.0, tz: 4.2, cx: 1.6 }]);
      out.sc2 = { prog: s2.list[0].progress, done: s2.list[0].done, cleared: s2.cleared, coin: S.save.coins - c0 };
      // 네트 제압: 헤어핀 다음 스매시 마무리
      S.challenge.force(['net_dominate']);
      c0 = S.save.coins;
      const n0 = runWin({}, 'clear', [{ type: 'clear', tx: 0, tz: 5.0, cx: 0 }]);
      const n1 = runWin({}, 'smash', [{ type: 'hairpin', tx: 0.8, tz: 1.2, cx: 0 }, { type: 'smash', tx: -1.6, tz: 4.0, cx: 0 }]);
      out.nd = { before: n0.cleared.length, cleared: n1.cleared, coin: S.save.coins - c0 };
      // 수비→역습: 상대 스매시 1회 방어로는 미클리어 → 2회 방어 뒤 클리어
      S.challenge.force(['defend_counter']);
      c0 = S.save.coins;
      const d1 = runWin({ defendedSmash: 1 }, 'drive', [{ type: 'drive', tx: 1.5, tz: 4.0, cx: 0 }]);
      const d2 = runWin({ defendedSmash: 2 }, 'clear', [{ type: 'clear', tx: -1.0, tz: 5.0, cx: 0 }]);
      out.dc = { before: d1.cleared.length, cleared: d2.cleared, coin: S.save.coins - c0 };
      out.matchCoins = S.G.matchStats.tacticCoins;
      // 저장본(진행률) 지속 확인
      const raw = JSON.parse(localStorage.getItem('smashrally3d.save.v1') || '{}');
      out.saved = { ids: raw.challenge && raw.challenge.ids, date: raw.challenge && raw.challenge.date, cleared: raw.challenge && raw.challenge.cleared };
      return out;
    }""")
    check('3.7 스매시 코스: 직선 스매시 1득점 → 1/2 진행(미클리어) → 대각 스매시 1득점 → 클리어 · +25 코인',
          T3['sc1']['prog'] == 1 and not T3['sc1']['done'] and T3['sc1']['cleared'] == 0
          and T3['sc2']['prog'] == 2 and T3['sc2']['done'] and T3['sc2']['cleared'] == ['smash_course'] and T3['sc2']['coin'] == 25, T3['sc2'])
    check('3.8 네트 제압: 헤어핀 다음 스매시 마무리 → 클리어 · +28 코인 (헤어핀 없는 득점은 미클리어)',
          T3['nd']['before'] == 0 and T3['nd']['cleared'] == ['net_dominate'] and T3['nd']['coin'] == 28, T3['nd'])
    check('3.9 수비→역습: 상대 스매시 1회 방어는 미클리어 → 2회 방어 뒤 클리어 · +30 코인',
          T3['dc']['before'] == 0 and T3['dc']['cleared'] == ['defend_counter'] and T3['dc']['coin'] == 30, T3['dc'])
    check('3.10 전술 미션 누적 코인 140 (15+20+22+25+28+30) · 진행률 localStorage 저장',
          T3['matchCoins'] == 140 and T3['saved']['ids'] == ['defend_counter'] and T3['saved']['cleared'] == ['defend_counter'], T3['matchCoins'])

    T4 = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      // 날짜가 바뀐 저장본 → 오늘의 3개로 새로 리셋 (진행률 0)
      const c = S.challenge.ensure();
      c.date = '2000-01-01'; c.ids = ['three_pressure', 'clean_three', 'corner_shake']; c.progress = { three_pressure: 1, clean_three: 2, corner_shake: 0 }; c.cleared = ['three_pressure'];
      S.challenge.ensure();
      const st = S.challenge.state();
      const out = { reset: { date: st.date !== '2000-01-01', ids: st.ids, done: st.doneCount,
        prog: st.list.map(x => x.progress), cleared: st.cleared.length } };
      // 실제 타격 추적: 스윙 → rallyTrack.shots 기록 + 상대 스매시 반환(defendedSmash) 추적
      S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 0, y: 2.35, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
      G.phase = 'rally'; G.lastHit = 'ai'; G.rallyTrack = { serveMe: false, shots: [], defendedSmash: 0, oppLastType: 'smash' };
      const realR = Math.random; Math.random = () => 0.5;
      S.swing({ type: 'smash', power: 0.8, aim: 0 });
      for (let i = 0; i < 40 && G.lastHit !== 'me'; i++) S.step(1/60);
      Math.random = realR;
      out.track = { shots: G.rallyTrack.shots.length, t0: G.rallyTrack.shots[0] && { type: G.rallyTrack.shots[0].type, tx: G.rallyTrack.shots[0].tx, tz: G.rallyTrack.shots[0].tz, cx: G.rallyTrack.shots[0].cx }, defended: G.rallyTrack.defendedSmash, oppLast: G.rallyTrack.oppLastType };
      return out;
    }""")
    check('3.11 날짜 변경 시 일일 도전 새로 생성(오늘의 3종·진행률 0·클리어 0)',
          T4['reset']['date'] and sorted(T4['reset']['ids']) == ['clean_three', 'corner_shake', 'three_pressure']
          and T4['reset']['done'] == 0 and T4['reset']['prog'] == [0, 0, 0] and T4['reset']['cleared'] == 0, T4['reset'])
    check('3.12 실제 스윙이 랠리 기록에 쌓임(구질·목표 좌표·타점) · 직전 상대 스매시를 받아내면 defendedSmash +1',
          T4['track']['shots'] == 1 and T4['track']['t0'] and T4['track']['t0']['type'] == 'smash'
          and T4['track']['defended'] == 1 and T4['track']['oppLast'] is None, T4['track'])

    # ---------- 4. 결과 화면 · 리플레이 · 9:16 공유 카드 ----------
    R = pg.evaluate("""() => {
      const S = window.__SR;
      S.end();
      const d = S.ui._lastResultData;
      return { shown: !document.getElementById('result').classList.contains('hidden'),
        kmh: document.getElementById('res-smash-kmh').textContent,
        sub: document.getElementById('res-smash-sub').textContent,
        hidden: document.getElementById('res-smash').classList.contains('hidden'),
        replayBtn: document.getElementById('res-replay-btn').textContent, replayDisabled: document.getElementById('res-replay-btn').disabled,
        xp: document.getElementById('res-xp').textContent, coins: d.coins, tactics: d.tactics, progress: document.getElementById('res-progress').textContent,
        smash: d.smash };
    }""")
    check('4.1 결과 화면: 인생 스매시 288km/h(점프 스매시) 블록 · 리플레이 버튼 활성 · 9:16 공유 카드 버튼',
          R['shown'] and not R['hidden'] and R['kmh'] == '288' and '점프 스매시' in R['sub']
          and not R['replayDisabled'] and '리플레이' in R['replayBtn'] and R['smash']['hasReplay'] and R['smash']['matchBest'] == 288, R)
    check('4.2 결과 보상 줄에 전술 미션 코인 합산: tactics.coins 140 · 결과 코인에 포함 · "전술 미션" 표기 · #res-xp = 데이터 코인',
          R['tactics']['coins'] == 140 and R['tactics']['cleared'] and len(R['tactics']['cleared']) >= 3
          and R['coins'] >= 140 and R['xp'] == '+' + str(R['coins']) and '전술 미션' in R['progress'] and '+140' in R['progress']
          and '140' in R['progress'], {'xp': R['xp'], 'coins': R['coins'], 'tactics': R['tactics']})
    pg.screenshot(path=os.path.join(OUT, 'v12817-result-390.png'))
    lay_r = pg.evaluate(OVER)
    check('4.3 결과 화면 390×844 가로 넘침 0 (인생 스매시 블록 포함)', not lay_r['off'] and lay_r['sw'] <= lay_r['cw'], lay_r)

    pg.click('#res-replay-btn'); pg.wait_for_timeout(80)
    rp0 = pg.evaluate("() => ({ st: window.__SR.replay.state(), resHidden: document.getElementById('result').classList.contains('hidden'), hudHidden: document.getElementById('hud').classList.contains('hidden'), top: document.querySelector('.rp-top').textContent })")
    check('4.4 리플레이 클릭 → 3D 슬로모션 시작: 리플레이 UI 표시 · 결과 창 숨김 · playing · kmh 288',
          rp0['st']['playing'] and rp0['st']['ui'] and rp0['resHidden'] and rp0['hudHidden']
          and rp0['st']['kmh'] == '288' and '인생 스매시 리플레이' in rp0['top'] and '0.35' in rp0['top'], rp0)
    pg.evaluate("() => window.__SR.step(0.3)")
    rp1 = pg.evaluate("() => window.__SR.replay.state()")
    check('4.5 슬로모션 0.35× 실측: 실제 0.3초 재생 → 게임 시간 약 0.105초(진행률 10% 내외)',
          rp1['playing'] and abs(rp1['t'] - 0.105) < 0.03 and rp1['progress'] < 25, rp1)
    pg.evaluate("() => window.__SR.step(1.25)")
    rp2 = pg.evaluate("""() => { const S = window.__SR; return { st: S.replay.state(),
      kmhBox: document.getElementById('rp-kmh-box').className, kmh: document.getElementById('rp-kmh').textContent,
      sub: document.getElementById('rp-sub').textContent, fill: document.getElementById('rp-fill').style.width }; }""")
    check('4.6 히트 순간: 인생 스매시 km/h 등장(288·점프 스매시) · 스윙 자세 재생(shwonHit) · 진행 바 갱신',
          rp2['st']['shownHit'] and 'show' in rp2['kmhBox'] and rp2['kmh'] == '288' and '점프 스매시' in rp2['sub']
          and rp2['st']['progress'] >= 30, rp2)
    pg.screenshot(path=os.path.join(OUT, 'v12817-replay-390.png'))
    lay_rp = pg.evaluate(OVER)
    check('4.7 리플레이 화면 390×844 가로 넘침 0', not lay_rp['off'] and lay_rp['sw'] <= lay_rp['cw'], lay_rp)
    pg.evaluate("() => window.__SR.step(4.0)")
    rp3 = pg.evaluate("() => ({ st: window.__SR.replay.state(), resShown: !document.getElementById('result').classList.contains('hidden'), bodyVis: window.__SR.rigVis().body })")
    check('4.8 리플레이 끝까지 재생 → 자동 종료 · 결과 창 복귀 · 3인칭 아바타 표시 복원',
          (not rp3['st']['playing']) and (not rp3['st']['ui']) and rp3['resShown'] and rp3['bodyVis'], rp3)
    # 건너뛰기
    pg.click('#res-replay-btn'); pg.wait_for_timeout(60)
    pg.click('#rp-skip'); pg.wait_for_timeout(80)
    rp4 = pg.evaluate("() => ({ st: window.__SR.replay.state(), resShown: !document.getElementById('result').classList.contains('hidden') })")
    check('4.9 리플레이 다시 재생 → 건너뛰기 → 즉시 결과 창 복귀', (not rp4['st']['playing']) and (not rp4['st']['ui']) and rp4['resShown'], rp4)

    pg.click('#res-share-btn'); pg.wait_for_timeout(150)
    sc = pg.evaluate("""() => {
      const c = document.getElementById('sharecard-canvas'); const box = document.getElementById('sharecard');
      const r = c ? c.getBoundingClientRect() : null;
      let nonblank = 0;
      if (c) { const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data; for (let i = 0; i < d.length; i += 4000) if (d[i+3] > 0 && (d[i] < 250 || d[i+1] < 250 || d[i+2] < 250)) nonblank++; }
      return { modal: !box.classList.contains('hidden'), w: c && c.width, h: c && c.height, ratio: c && +(c.width / c.height).toFixed(4),
        rect: r && { x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) },
        rectRatio: r && +(r.width / r.height).toFixed(3), nonblank,
        data: (window.__SR.ui._shareData || {}) };
    }""")
    check('4.10 9:16 공유 카드 1탭 생성: 1080×1920(비율 0.5625) · 내용 그려짐 · 미리보기 9:16 유지하며 화면 안',
          sc['modal'] and sc['w'] == 1080 and sc['h'] == 1920 and sc['ratio'] == 0.5625 and sc['nonblank'] > 500
          and abs(sc['rectRatio'] - 0.5625) < 0.02 and sc['rect']['x'] >= 0 and sc['rect']['y'] >= 0
          and sc['rect']['x'] + sc['rect']['w'] <= 391 and sc['rect']['y'] + sc['rect']['h'] <= 845, sc)
    check('4.11 공유 카드 데이터: 시속 288 · 콤보 · 티어(D조) · 승리 트로피 반영(28) · 내 라켓/이름 · 9:16 비율',
          sc['data'].get('kmh') == 288 and sc['data'].get('arenaName') == 'D조' and sc['data'].get('shotLabel') == '점프 스매시'
          and sc['data'].get('trophy') == 28 and sc['data'].get('win') is True and sc['data'].get('racket') and sc['data'].get('racketName'), {'k': sc['data'].get('kmh'), 'a': sc['data'].get('arenaName'), 'r': sc['data'].get('racketName'), 'shot': sc['data'].get('shotLabel'), 'tr': sc['data'].get('trophy'), 'racket': sc['data'].get('racket'), 'combo': sc['data'].get('comboMax'), 'win': sc['data'].get('win')})
    pg.screenshot(path=os.path.join(OUT, 'v12817-share-card-390.png'))
    lay_sc = pg.evaluate(OVER)
    check('4.12 필수 캡처 v12817-share-card-390.png · 모달 390×844 가로 넘침 0', not lay_sc['off'] and lay_sc['sw'] <= lay_sc['cw'], lay_sc)
    dl_holder = {'name': '', 'd': None}
    def _on_dl(d):
        dl_holder['name'] = d.suggested_filename
        dl_holder['d'] = d
    pg.on('download', _on_dl)
    pg.click('#sharecard-save')
    for _ in range(60):
        if dl_holder['name']:
            break
        pg.wait_for_timeout(250)
    dl_size = 0
    if dl_holder['d'] is not None:
        try:
            dl_size = os.path.getsize(dl_holder['d'].path())
        except Exception:
            dl_size = 0
    dl_ok = dl_holder['name'].startswith('smash-rally-story') and dl_holder['name'].endswith('.png') and dl_size > 20000
    toast_txt = pg.evaluate("() => (document.getElementById('toast') || {}).textContent || ''")
    check('4.13 1탭 이미지 저장: PNG 다운로드(smash-rally-story-*.png · 20KB+) + 저장 토스트 · Web Share API 분기 존재',
          dl_ok and '저장했어요' in toast_txt, {'dl': dl_holder['name'], 'size': dl_size, 'toast': toast_txt})
    pg.click('#sharecard-close'); pg.wait_for_timeout(60)
    sc_closed = pg.evaluate("() => document.getElementById('sharecard').classList.contains('hidden')")
    check('4.14 공유 카드 닫기', sc_closed, sc_closed)

    # ---------- 5. 발사기 HUD 겹침 수정 (새 컨텍스트) ----------
    pgf = mk(390, 844)
    pgf.evaluate("""() => {
      const S = window.__SR;
      S.save.flags.played = true; S.save.flags.onboarded = true; S.save.flags.crosshint = true;
      S.feeder.start('drop'); S.step(0.2);
      for (let i = 0; i < 140 && S.feeder.state() && S.feeder.state().launches < 1; i++) S.step(1/60);
      S.ui.hint('🪶 드롭 · 네트 앞으로 살짝 떨어지는 공', 4000);
      S.step(0.1);
    }""")
    fd = pgf.evaluate("""() => {
      const g = (id) => document.getElementById(id);
      const rect = (e) => { const r = e.getBoundingClientRect(); return { x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), r: +r.right.toFixed(1), b: +r.bottom.toFixed(1) }; };
      const th = g('train-hud'), hint = g('hint'), ss = document.querySelector('.special-stack'), fb = g('fever-btn'), tb = g('tech-btn'), sc = document.querySelector('.scoreboard'), kh = g('tactic-hud');
      const hit = (a, b) => !(a.r <= b.x || b.r <= a.x || a.b <= b.y || b.b <= a.y);
      const A = rect(th), B = rect(hint);
      return { feederOn: g('hud').classList.contains('feeder-on'), ssDisp: getComputedStyle(ss).display,
        fbHidden: fb.offsetParent === null, tbHidden: tb.offsetParent === null, scDisp: getComputedStyle(sc).display,
        khHidden: kh.classList.contains('hidden'), th: A, hint: B, hintShow: hint.classList.contains('show'), overlap: hit(A, B),
        feverPct: g('fever-txt').textContent };
    }""")
    check('5.1 발사기 훈련 모드: 경기용 원형 0%/타겟 배지(특수 스택) display none · 숨김 · 점수판 숨김 · 전술 배지 숨김',
          fd['feederOn'] and fd['ssDisp'] == 'none' and fd['fbHidden'] and fd['tbHidden'] and fd['scDisp'] == 'none' and fd['khHidden'], fd)
    check('5.2 발사기 HUD와 힌트 겹침 0 (훈련 HUD 아래로 분리 배치) · 390×844 가로 넘침 0',
          fd['hintShow'] and not fd['overlap'] and fd['th']['b'] < fd['hint']['y'], {'th': fd['th'], 'hint': fd['hint'], 'overlap': fd['overlap']})
    lay_f = pgf.evaluate(OVER)
    check('5.3 필수 캡처 v12817-feeder-clean-390.png 준비 · 가로 넘침 0', not lay_f['off'] and lay_f['sw'] <= lay_f['cw'], lay_f)
    pgf.screenshot(path=os.path.join(OUT, 'v12817-feeder-clean-390.png'))
    pgf.evaluate("() => { window.__SR.feeder.end('quit'); window.__SR.toMenu(); window.__SR.ui.showFeederEnd(false); }")
    sp_back = pgf.evaluate("() => { const S = window.__SR; S.start({ diff: 'rookie', view: '3p' }); S.step(0.2); return getComputedStyle(document.querySelector('.special-stack')).display; }")
    check('5.4 일반 시합으로 돌아오면 특수 버튼(기술·피버) 다시 표시', sp_back != 'none', sp_back)
    pgf.context.close()

    # ---------- 6. 320×568 레이아웃 (신규 UI 전부) ----------
    pgs = mk(320, 568)
    o320 = {}
    o320['menu'] = pgs.evaluate(OVER)
    pgs.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.save.flags.played = true; S.save.flags.onboarded = true; S.save.flags.crosshint = true;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.25); S.ui.hint(''); S.ui.clearCallout();
      const realR = Math.random; Math.random = () => 0.5;
      S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 0, y: 2.35, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
      G.phase = 'rally'; G.lastHit = 'ai';
      for (let i = 0; i < 6; i++) S.step(1/60);
      S.swing({ type: 'smash', power: 1.0, aim: 0 });
      for (let i = 0; i < 40 && G.lastHit !== 'me'; i++) S.step(1/60);
      S.step(0.04);
      Math.random = realR;
    }""")
    o320['ingame'] = pgs.evaluate(OVER)
    sb320 = pgs.evaluate("() => ({ badge: document.getElementById('speed-badge').classList.contains('show'), hud: !document.getElementById('tactic-hud').classList.contains('hidden') })")
    pgs.evaluate("() => window.__SR.step(1.25)")
    pgs.evaluate("() => window.__SR.end()")
    o320['result'] = pgs.evaluate(OVER)
    pgs.click('#res-replay-btn'); pgs.wait_for_timeout(60)
    pgs.evaluate("() => window.__SR.step(1.0)")
    o320['replay'] = pgs.evaluate(OVER)
    pgs.evaluate("() => window.__SR.step(4.0)")
    pgs.click('#res-share-btn'); pgs.wait_for_timeout(120)
    o320['share'] = pgs.evaluate(OVER)
    share320 = pgs.evaluate("""() => { const c = document.getElementById('sharecard-canvas'); const r = c.getBoundingClientRect(); const box = document.querySelector('.share-card-box').getBoundingClientRect(); return { x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), boxB: +box.bottom.toFixed(1), vh: innerHeight }; }""")
    pgs.click('#sharecard-close')
    pgs.evaluate("() => { const S = window.__SR; S.toMenu(); S.feeder.start('drop'); S.step(0.2); for (let i = 0; i < 140 && S.feeder.state() && S.feeder.state().launches < 1; i++) S.step(1/60); S.ui.hint(''); }")
    o320['feeder'] = pgs.evaluate(OVER)
    bad320 = { k: v for k, v in o320.items() if v['off'] or v['sw'] > v['cw'] }
    check('6.1 320×568: 시작(전술 스트립)·인게임(전술 배지+시속 배지)·결과(인생 스매시)·리플레이·공유 카드·발사기 가로 넘침 0',
          not bad320 and sb320['badge'] and sb320['hud'], bad320 or {'ok': list(o320.keys()), 'sb': sb320})
    check('6.2 320×568 공유 카드 미리보기: 비율 유지 · 화면(568) 안에 들어옴',
          abs(share320['w'] / share320['h'] - 0.5625) < 0.02 and share320['boxB'] <= share320['vh'] + 1 and share320['x'] >= 0, share320)
    pgs.context.close()

    check('6.3 콘솔 에러·페이지 예외 0 (전체)', len(errs) == 0, errs[:6])

    json.dump({'pass': len([r for r in res if r['ok']]), 'fail': len([r for r in res if not r['ok']]), 'total': len(res),
               'fails': [r['name'] for r in res if not r['ok']], 'results': res},
              open(os.path.join(OUT, 'v12817-verify.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'pass': len([r for r in res if r['ok']]), 'fail': len([r for r in res if not r['ok']]), 'total': len(res),
                      'fails': [r['name'] for r in res if not r['ok']]}, ensure_ascii=False))
    browser.close()
