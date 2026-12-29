# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.67 검증 — 화요일 2. 프로그래밍 딥다이브: 셔틀 물리 예측 정합성.

  · 낙하지점 예측(simulate)을 라이브 루프(advance)와 같은 고정 1/120 스텝으로 통일
  · simulate 의 네트 걸림 임계값(top-0.05)·테이프 스침(결정론적 해시 감속/방향 전환)·천장 감쇠(vx·vz×0.9)를 advance 와 1:1 일치
  · solveShot 내부 시뮬 1/150 → 1/120 (솔버가 고른 착지점 = 실제 착지점), 테이프 궤적은 해에서 제외
  · main.js 예측 호출부(AI 수신 예측·가이드 링·가이드 아크·incomingLanding·철벽수비) 전부 1/120
  · 회귀: 3구간 스와이프 판정(전위/중위/후위/체공) · 수비 커트 · 실제 스윙·착지 · 화면/콘솔

  python3 test/verify-v12861.py            # 로컬
  python3 test/verify-v12861.py --live     # 라이브 (?nocache=12867)

  A 정적: 버전 1.28.67 · physics.js/main.js v1.28.67 마커 · 예측 호출부 1/60 0건 · 테이프 거부 마커 · 구 브랜드 0
  B 물리 수치: 예측(1/120) = 실제(1/120) 그리드 192조합(최대 오차 0m · 테이프/네트 플래그 일치) · 테이프 언더/오버 결정론 · 솔버 목표 정확도
  C 인게임 낙하지점 예측: 가이드 링 = 실제 착지(5종 입구) · 가이드 아크 경로
  D 3구간 스와이프 공식 회귀: 전위·중위·후위·체공 · 수비 커트(상대 스매시)
  E 인게임 스윙·착지 회귀: 스매시 성립 · 실제 낙하지점이 상대 코트 안
  F 화면 390/320 캡처(v12861-*.png) · 드로우콜 ≤360 · 가로 넘침 0 · 콘솔 오류 0 · 한글 깨짐 0
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9361
VER = '1.28.67'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12867&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12867' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:520] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12867'
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read().decode('utf-8', 'replace')


def shot(pg, path):
    try:
        pg.screenshot(path=path)
    except Exception:
        pass


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/main.js', 'js/physics.js', 'js/shotmap.js', 'js/ui.js', 'js/config.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, mn, phy, shm, pkg, prv = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/main.js'],
                                          texts['js/physics.js'], texts['js/shotmap.js'], texts['package.json'], texts['privacy.html'])
check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION/CACHE · privacy.html · css 에셋 쿼리' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('assets/lobby-bg.jpg?v=' + VER) in css and ('assets/keyart-splash.jpg?v=' + VER) in css
      and ('"version": "%s"' % VER) in pkg and ("VERSION = '%s'" % VER) in sw and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in prv,
      {'ver': html.count(VER)})

mk_p = {
    'hit_thresh': ('const hit = yc < top - 0.05;' in phy and 'const tape = !hit && yc <= top + 0.11;' in phy),
    'tape_hash': ('const over = (Math.abs(Math.sin(xc * 12.9898 + yc * 78.233 + 3.7) * 43758.5453) % 1) < 0.55;' in phy
                  and 'x = xc; y = yc + 0.01; z = 0.001;' in phy and 'vz = over ? Math.abs(vz) * 0.22 + 0.6 : -Math.abs(vz) * 0.18 - 0.2;' in phy
                  and 'vy = over ? Math.max(vy * 0.3, 0.9) : -0.1;' in phy),
    'ceil_damp': ('vx *= 0.9; vz *= 0.9;' in phy),
    'solver_dt': ('simulate({ x: from.x, y: from.y, z: from.z }, v, { dt: 1 / 120, maxT: 10 })' in phy and 'dt: 1 / 150' not in phy),
    'tape_reject_phys': ('if (res.r.hitNet || res.r.tape) { lo = mid; continue; }' in phy and 'if (rr.hitNet || rr.tape) continue;' in phy
                         and '!res2.r.hitNet && !res2.r.tape' in phy),
    'tape_field': ('tapeHit = true;' in phy and 'hitNet: true, tape: false, ceiling: ceilingHit' in phy and 'hitNet: false, tape: tapeHit, ceiling: ceilingHit' in phy),
}
check('A2 physics.js v1.28.67 마커 — simulate 네트 임계 top-0.05·테이프 top+0.11·결정론 해시 감속·천장 vx/vz 0.9 · solver 1/120 · 테이프 궤적 해 제외 · tape 필드',
      all(mk_p.values()), {k: v for k, v in mk_p.items() if not v})

sim_lines = [l.strip() for l in mn.split('\n') if 'simulate(' in l]
sim_60 = [l[:90] for l in sim_lines if '1 / 60' in l]
sim_120 = [l for l in sim_lines if '1 / 120' in l]
mk_m = {
    'no_60': len(sim_60) == 0,
    'has_120': len(sim_120) >= 12,
    'push': ('if (r.hitNet || r.tape) continue;' in mn),
    'rescue': ('if (chk.hitNet || chk.tape || (chk.net && chk.net.y < chk.net.top + 0.10)) {' in mn),
    'cutdrive': ('if (c2.hitNet || c2.tape || (c2.net && c2.net.y < c2.net.top + 0.12)) continue;' in mn),
    'flame': (mn.count('if (rr.hitNet || rr.tape) continue;') >= 2),
    'guide_arc_120': ('simulate({ x: G.sh.x, y: G.sh.y, z: G.sh.z }, G.sh, { dt: 1 / 120, maxT: 2.4, path: gp, pathStep: 0.04 });' in mn),
}
check('A3 main.js 예측 스텝 통일 — simulate 호출에 dt 1/60 %d건(0이어야 함) · 1/120 %d건 · 가이드 아크 1/120 · 테이프 궤적 거부(pushFaster·구제·cutDrive·불꽃×2)' % (len(sim_60), len(sim_120)),
      all(mk_m.values()), {'sim60': sim_60[:3], 'n120': len(sim_120), 'bad': {k: v for k, v in mk_m.items() if not v}})

OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in FILES for pat in OLD_BRAND if pat in (texts[f].replace("'smash-rally-3d-'", '') if f == 'sw.js' else texts[f])]
check('A4 구 브랜드 문구 잔존 0건', len(hits) == 0, {'hits': hits[:6]})
check('A5 회귀 테스트 버전 참조 갱신 — verify-v12859.py VER %s / nocache 12861' % VER,
      ("VER = '%s'" % VER) in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify-v12859.py'), encoding='utf-8').read()
      and 'nocache=12867' in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify-v12859.py'), encoding='utf-8').read(), None)

# ================= 브라우저 공통 =================
INIT = """(() => { const k='courtsmash.save.v1'; let s={}; try { s = JSON.parse(localStorage.getItem(k)||'{}'); } catch(e) {}
  s.trophy = 520; s.coins = 1280; s.keys = 2;
  s.equippedSkin = 'thunderGold';
  localStorage.setItem(k, JSON.stringify(s)); })()"""

PHYS_JS = r"""() => {
  const S = window.__SR, ph = S.phys;
  const contacts = [
    {x: 0, y: 2.3, z: -4.4}, {x: 1.2, y: 2.0, z: -5.5}, {x: -0.8, y: 2.45, z: -3.2},
    {x: 0.4, y: 1.7, z: -2.5}, {x: 0, y: 1.1, z: -1.2}, {x: 1.4, y: 1.25, z: -0.9},
    {x: -1.5, y: 2.8, z: -4.6}, {x: 0.3, y: 1.9, z: -3.4},
  ];
  const kinds = ['smash', 'clear', 'drop', 'drive', 'lift', 'cut'];
  const targets = [[0,2.5],[1.6,4.8],[-1.4,1.2],[0.6,5.4]];
  let n = 0, nok = 0, maxE = 0, sumE = 0, tapeDiff = 0, netDiff = 0, tapeSol = 0, netSol = 0;
  const eTgts = [];
  for (const c of contacts) for (const k of kinds) for (const t of targets) {
    n++;
    const opt = k === 'cut' ? {angle: 5, passNeed: 0.14, pick: 'clearance'}
      : (k === 'smash' ? {angle: -22} : {angle: k === 'drop' ? 4 : (k === 'clear' ? 47 : (k === 'drive' ? 4 : 52))});
    const sol = ph.solveShot(c, {x: t[0], z: t[1]}, k, opt);
    if (!sol.ok) continue;
    nok++;
    const v = sol.vel;
    const act = ph.settleShot(c, v, {dt: 1/120, maxT: 8});
    const p = ph.simulate(c, v, {dt: 1/120, maxT: 8});
    const e = Math.hypot(p.landX - act.landX, p.landZ - act.landZ);
    if (e > maxE) maxE = e; sumE += e;
    if (!!act.tape !== !!p.tape) tapeDiff++;
    if (!!act.hitNet !== !!p.hitNet) netDiff++;
    if (act.tape) tapeSol++;
    if (act.hitNet) netSol++;
    eTgts.push(Math.hypot(act.landX - t[0], act.landZ - t[1]));
  }
  eTgts.sort((a, b) => a - b);
  const avg = eTgts.reduce((a, b) => a + b, 0) / eTgts.length;
  const p95 = eTgts[Math.floor(eTgts.length * 0.95)];
  // 테이프 결정론 — 언더(7°·8.5m/s) · 오버(3°·9.5m/s) 같은 속도를 예측과 라이브에 각각 넣어 비교
  const c = {x: -0.8, y: 2.45, z: -3.2}, tg = {x: -1.4, z: 1.2};
  const dx = tg.x - c.x, dz = tg.z - c.z, dist = Math.hypot(dx, dz), ux = dx / dist, uz = dz / dist;
  const mk = (deg, sp) => { const a = deg * Math.PI / 180; return {vx: ux * Math.cos(a) * sp, vy: Math.sin(a) * sp, vz: uz * Math.cos(a) * sp}; };
  const tape = {};
  for (const [name, deg, sp] of [['under', 7, 8.5], ['over', 3, 9.5]]) {
    const v = mk(deg, sp);
    const a = ph.settleShot(c, v, {dt: 1/120, maxT: 8});
    const p = ph.simulate(c, v, {dt: 1/120, maxT: 8});
    tape[name] = { aTape: !!a.tape, pTape: !!p.tape, aNet: !!a.hitNet, pNet: !!p.hitNet,
      aZ: +a.landZ.toFixed(4), pZ: +p.landZ.toFixed(4), aX: +a.landX.toFixed(4), pX: +p.landX.toFixed(4),
      aT: +a.t.toFixed(3), pT: +p.t.toFixed(3),
      err: +Math.hypot(a.landX - p.landX, a.landZ - p.landZ).toFixed(5) };
  }
  return { n, nok, maxE: +maxE.toFixed(5), avgE: +(sumE / Math.max(1, nok)).toFixed(5), tapeDiff, netDiff, tapeSol, netSol,
    eTgtAvg: +avg.toFixed(4), eTgtP95: +p95.toFixed(4), eTgtMax: +eTgts[eTgts.length - 1].toFixed(4),
    eTgtOver30: eTgts.filter((x) => x > 0.3).length, tape };
}"""

GUIDE_JS = r"""() => {
  const S = window.__SR, G = S.G;
  const setups = [
    {name:'smash-in', x:0.6, y:2.6, z:2.2, vx:0.4, vy:-3.5, vz:-22},
    {name:'smash-cross', x:-0.8, y:2.5, z:1.0, vx:1.6, vy:-2.0, vz:-26},
    {name:'clear-in', x:0.2, y:2.4, z:3.0, vx:-0.5, vy:6.5, vz:-12},
    {name:'drop-in', x:0.8, y:1.6, z:1.5, vx:-0.3, vy:1.2, vz:-7},
    {name:'drive-in', x:-1.2, y:1.5, z:2.0, vx:0.8, vy:0.2, vz:-16},
  ];
  const out = [];
  for (const s of setups) {
    S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({view:'3p'}); S.step(0.3); S.ui.hint('');
    S.setupRally(Object.assign({from:'ai'}, s));
    G.guide.on = true; G.guideLive = 0;
    let guard = 0, lastGuide = null, arcLen = 0, arcLast = null;
    while (!G.sh.landed && guard < 400) {
      S.step(1/60); guard++;
      if (G.guide.t != null && G.sh.z < 0.2) lastGuide = {x:+G.guide.x.toFixed(3), z:+G.guide.z.toFixed(3), t:+G.guide.t.toFixed(3)};
      if (G.guidePath && G.guidePath.length > 0) { arcLen = Math.max(arcLen, G.guidePath.length); const lp = G.guidePath[G.guidePath.length-1]; arcLast = {x:+lp[0].toFixed(3), z:+lp[2].toFixed(3)}; }
    }
    out.push({name:s.name, landed:!!G.sh.landed, actual:{x:+G.sh.x.toFixed(3), z:+G.sh.z.toFixed(3)}, guide:lastGuide,
      err: lastGuide ? +Math.hypot(lastGuide.x - G.sh.x, lastGuide.z - G.sh.z).toFixed(4) : null,
      arcLen, arcErr: arcLast ? +Math.hypot(arcLast.x - G.sh.x, arcLast.z - G.sh.z).toFixed(3) : null});
  }
  return out;
}"""

CLASS_JS = r"""() => {
  const C = window.__SR.classify;
  const r = {};
  r.front_gy = C({zone:'front', dir:'up', power:0.45, dist:120, aim:0}).type;
  r.front_gs = C({zone:'front', dir:'up', power:0.95, dist:220, aim:0}).type;
  r.front_short = C({zone:'front', dir:'up', power:0.95, dist:120, aim:0}).type;
  r.front_down = C({zone:'front', dir:'down', power:0.9, dist:180, aim:0}).type;
  r.front_flat = C({zone:'front', dir:'flat', power:0.3, dist:120, aim:0}).type;
  r.front_flat_s = C({zone:'front', dir:'flat', power:0.9, dist:200, aim:0}).type;
  r.front_diag = C({zone:'front', dir:'up', power:0.45, dist:120, aim:0.8, dy:-40}).type;
  r.mid_up_s = C({zone:'mid', dir:'up', power:0.75, dist:160, aim:0}).type;
  r.mid_up_g = C({zone:'mid', dir:'up', power:0.4, dist:120, aim:0}).type;
  r.mid_flat = C({zone:'mid', dir:'flat', power:0.3, dist:120, aim:0}).type;
  r.mid_dn_s = C({zone:'mid', dir:'down', power:0.85, dist:180, aim:0, contactY:2.0}).type;
  r.mid_dn_low = C({zone:'mid', dir:'down', power:0.85, dist:180, aim:0, contactY:1.2}).type;
  r.mid_dn_g = C({zone:'mid', dir:'down', power:0.35, dist:120, aim:0}).type;
  r.rear_up_s = C({zone:'rear', dir:'up', power:0.75, dist:160, aim:0}).type;
  r.rear_up_g = C({zone:'rear', dir:'up', power:0.4, dist:120, aim:0}).type;
  r.rear_dn_s = C({zone:'rear', dir:'down', power:0.85, dist:180, aim:0}).type;
  r.rear_dn_g = C({zone:'rear', dir:'down', power:0.35, dist:120, aim:0}).type;
  r.rear_flat_s = C({zone:'rear', dir:'flat', power:0.9, dist:200, aim:0}).type;
  r.rear_flat_g = C({zone:'rear', dir:'flat', power:0.35, dist:120, aim:0}).type;
  r.air_mid_dn_s = C({zone:'mid', dir:'down', power:0.85, dist:180, aim:0, air:true}).type;
  r.air_mid_dn_x = C({zone:'mid', dir:'down', power:0.85, dist:180, aim:0.8, air:true}).type;
  r.air_mid_dn_g = C({zone:'mid', dir:'down', power:0.35, dist:120, aim:0, air:true}).type;
  r.air_mid_up_g = C({zone:'mid', dir:'up', power:0.35, dist:120, aim:0, air:true}).type;
  r.air_mid_up_s = C({zone:'mid', dir:'up', power:0.8, dist:180, aim:0, air:true}).type;
  r.air_mid_flat_g = C({zone:'mid', dir:'flat', power:0.35, dist:120, aim:0, air:true}).type;
  r.air_front_dn_s = C({zone:'front', dir:'down', power:0.85, dist:180, aim:0, air:true}).type;
  r.air_front_dn_g = C({zone:'front', dir:'down', power:0.35, dist:120, aim:0, air:true}).type;
  r.air_rear_flat_g = C({zone:'rear', dir:'flat', power:0.35, dist:120, aim:0, air:true}).type;
  r.cross_drop = C({zone:'rear', dir:'up', power:0.4, dist:120, aim:0.8}).type;
  r.cross_hp = C({zone:'front', dir:'up', power:0.45, dist:120, aim:0.8}).type;
  r.zone_f = window.__SR.zone(-1.5); r.zone_m = window.__SR.zone(-3.0); r.zone_r = window.__SR.zone(-4.5);
  return r;
}"""

CUT_JS = r"""() => {
  const S = window.__SR, G = S.G;
  S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({view:'3p'}); S.step(0.3); S.ui.hint('');
  /* 상대 스매시를 낮게 받아내는 상황: lastHit ai · lastShotType smash · 낮은 타점(z -2.6) */
  S.setupRally({ x: 0.10, y: 1.15, z: -2.55, vx: 0, vy: -0.6, vz: -0.4, px: 0.10, pz: -2.45, from: 'ai' });
  G.lastShotType = 'smash'; G.lastHit = 'ai';
  const before = { hits: G.matchStats.hits || 0 };
  S.gesture('up', 0.34, {});
  for (let i = 0; i < 60 && !((G.matchStats.hits || 0) > before.hits); i++) S.step(1/120);
  return { hit: (G.matchStats.hits || 0) - before.hits, type: G.lastShotType, info: G.lastShotInfo && { type: G.lastShotInfo.type, speed: G.lastShotInfo.speed, targetX: G.lastShotInfo.targetX, targetZ: G.lastShotInfo.targetZ, q: G.lastShotInfo.q } };
}"""

SMASH_JS = r"""() => {
  const S = window.__SR, G = S.G;
  S.toMenu(); S.step(0.2); S.save.racket.effect = 'goldbolt'; S.applyRacket(); S.setTrophy(120); S.start({view:'3p'}); S.step(0.3); S.ui.hint('');
  S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
  G.lastShotType = 'clear'; G.lastHit = 'ai';
  const before = { hits: G.matchStats.hits || 0 };
  S.gesture('down', 0.92, {});
  let guard = 0;
  for (let i = 0; i < 80 && !((G.matchStats.hits || 0) > before.hits); i++) { S.step(1/120); guard++; }
  const info = G.lastShotInfo ? { type: G.lastShotInfo.type, speed: G.lastShotInfo.speed, targetX: G.lastShotInfo.targetX, targetZ: G.lastShotInfo.targetZ, q: G.lastShotInfo.q, aimErrX: G.lastShotInfo.aimErrX } : null;
  const hit = (G.matchStats.hits || 0) - before.hits;
  /* 타구 직후(발사 상태)를 그대로 1/120 라이브 스텝으로 굴려 실제 착지 예측 = 상대 코트 안 확인 (AI가 받아치기 전) */
  const st = { x: G.sh.x, y: G.sh.y, z: G.sh.z, vx: G.sh.vx, vy: G.sh.vy, vz: G.sh.vz };
  const ph = S.phys;
  const r = ph.settleShot(st, st, {dt: 1/120, maxT: 8});
  const p = ph.simulate(st, st, {dt: 1/120, maxT: 8});
  return { hit, info, launch: { x:+st.x.toFixed(2), y:+st.y.toFixed(2), z:+st.z.toFixed(2), sp:+Math.hypot(st.vx, st.vy, st.vz).toFixed(1) },
    landed: !!r.landed, land: { x: +r.landX.toFixed(3), z: +r.landZ.toFixed(3) }, hitNet: !!r.hitNet, tape: !!r.tape,
    predErr: +Math.hypot(r.landX - p.landX, r.landZ - p.landZ).toFixed(5), lastShotType: G.lastShotType };
}"""

with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg.wait_for_timeout(500)

    # ================= B. 물리 수치 =================
    ph = pg.evaluate(PHYS_JS)
    tape = ph['tape']
    check('B1 낙하지점 예측(1/120) = 실제(1/120) 그리드 %d조합(해 %d): 최대 오차 %.4fm · 평균 %.5fm · 테이프 플래그 불일치 %d · 네트 플래그 불일치 %d' % (
          ph['n'], ph['nok'], ph['maxE'], ph['avgE'], ph['tapeDiff'], ph['netDiff']),
          ph['nok'] >= 160 and ph['maxE'] <= 0.001 and ph['tapeDiff'] == 0 and ph['netDiff'] == 0, ph)
    check('B2 네트 테이프 결정론 일치 — 언더: 예측 tape %s·실제 tape %s·z %.3f(내 코트/네트쪽) / 오버: 예측 tape %s·실제 tape %s·z %.3f(상대 코트) · 좌표 오차 %.4f/%.4f · 시간 %.3f=%.3f / %.3f=%.3f' % (
          tape['under']['pTape'], tape['under']['aTape'], tape['under']['aZ'], tape['over']['pTape'], tape['over']['aTape'], tape['over']['aZ'],
          tape['under']['err'], tape['over']['err'], tape['under']['aT'], tape['under']['pT'], tape['over']['aT'], tape['over']['pT']),
          tape['under']['aTape'] and tape['under']['pTape'] and not tape['under']['aNet'] and not tape['under']['pNet'] and tape['under']['aZ'] < 0
          and tape['under']['err'] <= 0.001 and abs(tape['under']['aT'] - tape['under']['pT']) < 1e-6
          and tape['over']['aTape'] and tape['over']['pTape'] and not tape['over']['aNet'] and not tape['over']['pNet'] and tape['over']['aZ'] > 0
          and tape['over']['err'] <= 0.001 and abs(tape['over']['aT'] - tape['over']['pT']) < 1e-6, tape)
    check('B3 solveShot 목표 정확도(실제 1/120 착지 vs 목표): 평균 %.4fm · p95 %.4fm · 최대 %.3fm(허용 tol 0.85) · 0.3m 초과 %d건 · 테이프 해 %d · 네트 해 %d' % (
          ph['eTgtAvg'], ph['eTgtP95'], ph['eTgtMax'], ph['eTgtOver30'], ph['tapeSol'], ph['netSol']),
          ph['eTgtAvg'] <= 0.03 and ph['eTgtP95'] <= 0.03 and ph['eTgtMax'] <= 0.85 and ph['eTgtOver30'] <= 6 and ph['tapeSol'] == 0 and ph['netSol'] == 0,
          {'avg': ph['eTgtAvg'], 'p95': ph['eTgtP95'], 'max': ph['eTgtMax'], 'over30': ph['eTgtOver30'], 'tapeSol': ph['tapeSol'], 'netSol': ph['netSol']})

    # ================= C. 인게임 낙하지점 예측 =================
    guides = pg.evaluate(GUIDE_JS)
    g_ok = all(g['landed'] and g['guide'] and g['err'] <= 0.002 and g['arcLen'] >= 5 and g['arcErr'] <= 0.05 for g in guides)
    check('C1 인게임 가이드 링 = 실제 착지 (5종 입구): ' + ' · '.join('%s err %.3f(arc %d점·%.3f)' % (g['name'], g['err'] if g['err'] is not None else -1, g['arcLen'], g['arcErr'] if g['arcErr'] is not None else -1) for g in guides),
          g_ok, guides)

    # ================= D. 3구간 스와이프 공식 회귀 =================
    cls = pg.evaluate(CLASS_JS)
    exp = {
        'front_gy': 'hairpin', 'front_gs': 'under', 'front_short': 'hairpin', 'front_down': 'push', 'front_flat': 'hairpin', 'front_flat_s': 'push',
        'front_diag': 'crossHairpin',
        'mid_up_s': 'clear', 'mid_up_g': 'drop', 'mid_flat': 'drive', 'mid_dn_s': 'smash', 'mid_dn_low': 'drive', 'mid_dn_g': 'drop',
        'rear_up_s': 'clear', 'rear_up_g': 'drop', 'rear_dn_s': 'smash', 'rear_dn_g': 'drop', 'rear_flat_s': 'smash', 'rear_flat_g': 'drop',
        'air_mid_dn_s': 'jumpSmash', 'air_mid_dn_x': 'jumpCut', 'air_mid_dn_g': 'jumpDrop', 'air_mid_up_g': 'jumpDrop', 'air_mid_up_s': 'clear',
        'air_mid_flat_g': 'jumpDrop', 'air_front_dn_s': 'kill', 'air_front_dn_g': 'push', 'air_rear_flat_g': 'jumpDrop',
        'cross_drop': 'crossDrop', 'cross_hp': 'crossHairpin', 'zone_f': 'front', 'zone_m': 'mid', 'zone_r': 'rear',
    }
    bad = {k: (cls.get(k), v) for k, v in exp.items() if cls.get(k) != v}
    check('D1 3구간 스와이프 공식 33항목 — 전위(헤어핀/언더/푸시/대각) · 중위(클리어/드롭/드라이브/스매시/저타점 드라이브) · 후위(드라이브 0: 수평 강타=스매시) · 체공(점프 스매시/컷/드롭) · 구역 경계',
          len(bad) == 0, {'bad': bad})
    cut = pg.evaluate(CUT_JS)
    check('D2 상대 스매시 수비 커트 회귀: 상대 스매시(lastShotType smash)·낮은 타점(z -2.55)에서 살살 위 스와이프 → hit %d · type %s · speed %s' % (
          cut['hit'], cut['type'], (cut['info'] or {}).get('speed')),
          cut['hit'] == 1 and cut['type'] == 'cut', cut)

    # ================= E. 인게임 스윙·착지 회귀 =================
    sm = pg.evaluate(SMASH_JS)
    info = sm['info'] or {}
    check('E1 스매시 스윙 성립: hit %d · type %s · 구속 %s m/s(%d km/h) · targetZ %s → 실제 착지 x %.2f z %.2f(상대 코트 z>0 안 · 네트 %s · 테이프 %s) · 예측=실제 오차 %.4fm' % (
          sm['hit'], info.get('type'), info.get('speed'), round((info.get('speed') or 0) * 3.6), info.get('targetZ'), sm['land']['x'], sm['land']['z'], sm['hitNet'], sm['tape'], sm['predErr']),
          sm['hit'] == 1 and info.get('type') == 'smash' and (info.get('speed') or 0) >= 35 and sm['landed'] and not sm['hitNet'] and not sm['tape']
          and 0.45 < sm['land']['z'] <= 6.71 and abs(sm['land']['x']) <= 2.6 and sm['predErr'] <= 0.001, sm)
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.2); document.getElementById('menu').classList.remove('hidden'); }")
    pg.wait_for_timeout(250)

    # ================= F. 화면 390 / 320 · 오류 =================
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.25); }")
    pg.wait_for_timeout(250)
    shot(pg, OUT + '/v12861-menu-390.png')
    m390 = pg.evaluate("""() => { const S = window.__SR; const d = document.documentElement; return { calls: S.info().calls, sw: d.scrollWidth, cw: d.clientWidth, foot: (document.querySelector('.m-foot') || {}).textContent || '' }; }""")
    check('F1 390×844 메뉴 캡처(v12861-menu-390.png): 드로우콜 %d(≤360) · 가로 넘침 %d/%d · footer "%s"' % (m390['calls'], m390['sw'], m390['cw'], m390['foot'].strip()),
          m390['calls'] <= 360 and m390['sw'] <= m390['cw'] + 1 and ('v' + VER) in m390['foot'], m390)

    ing = pg.evaluate("""() => { const S = window.__SR, G = S.G; S.toMenu(); S.step(0.2); S.save.racket.effect = 'goldbolt'; S.applyRacket();
      S.setTrophy(120); S.start({view:'3p'}); S.step(0.35); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26);
      const d = document.documentElement; const over = []; document.querySelectorAll('#hud *').forEach((e) => { if (e.closest('#shuttle-ind, #land-ind')) return; const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      return { phase: G.phase, calls: S.info().calls, over: over.slice(0, 5), sw: d.scrollWidth, cw: d.clientWidth }; }""")
    pg.wait_for_timeout(120)
    shot(pg, OUT + '/v12861-ingame-390b.png')
    # 위 390 페이지는 여러 테스트로 상태가 누적됐을 수 있어, 캡처·레이아웃은 새 390 컨텍스트로 깨끗하게 한 번 더 잡습니다
    ctx3 = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx3.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx3.add_init_script(INIT)
    pg3 = ctx3.new_page()
    errs3 = []
    pg3.on('console', lambda m: errs3.append(m.text) if m.type == 'error' else None)
    pg3.on('pageerror', lambda e: errs3.append(str(e)))
    pg3.goto(BASE, wait_until='load')
    pg3.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg3.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg3.wait_for_timeout(450)
    ing = pg3.evaluate("""() => { const S = window.__SR, G = S.G; S.toMenu(); S.step(0.2); S.save.racket.effect = 'goldbolt'; S.applyRacket();
      S.setTrophy(120); S.start({view:'3p'}); S.step(0.35); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26);
      const d = document.documentElement; const over = []; document.querySelectorAll('#hud *').forEach((e) => { if (e.closest('#shuttle-ind, #land-ind')) return; const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      return { phase: G.phase, calls: S.info().calls, over: over.slice(0, 5), sw: d.scrollWidth, cw: d.clientWidth, canvas: (() => { const c = document.getElementById('scene'); const r = c.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), vis: getComputedStyle(c).visibility, op: getComputedStyle(c).opacity }; })() }; }""")
    pg3.wait_for_timeout(160)
    shot(pg3, OUT + '/v12861-ingame-390.png')
    check('F2 인게임 3인칭 390 캡처(v12861-ingame-390.png): phase %s · 드로우콜 %d(≤360) · 가로 넘침 0(%d/%d · %s) · 캔버스 %dx%d vis %s op %s' % (
          ing['phase'], ing['calls'], ing['sw'], ing['cw'], ing['over'] or '-', ing['canvas']['w'], ing['canvas']['h'], ing['canvas']['vis'], ing['canvas']['op']),
          ing['phase'] in ('serve', 'rally') and ing['calls'] <= 360 and ing['sw'] <= ing['cw'] + 1 and len(ing['over']) == 0
          and ing['canvas']['w'] == 390 and ing['canvas']['h'] == 844 and ing['canvas']['vis'] == 'visible' and float(ing['canvas']['op']) > 0.9, ing)

    ctx2 = br.new_context(viewport={'width': 320, 'height': 568}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx2.add_init_script(INIT)
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append(m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append(str(e)))
    pg2.goto(BASE, wait_until='load')
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg2.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg2.wait_for_timeout(400)
    i32 = pg2.evaluate("""() => { const S = window.__SR, G = S.G; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({view:'3p'}); S.step(0.35); S.ui.hint('');
      const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26);
      const d = document.documentElement; const over = []; document.querySelectorAll('#hud *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      return { phase: G.phase, calls: S.info().calls, sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 6) }; }""")
    shot(pg2, OUT + '/v12861-ingame-320.png')
    check('F3 320×568 인게임 캡처(v12861-ingame-320.png): phase %s · 드로우콜 %d(≤360) · 가로 넘침 0(%d/%d · %s)' % (
          i32['phase'], i32['calls'], i32['sw'], i32['cw'], i32['over'] or '-'),
          i32['phase'] in ('serve', 'rally') and i32['calls'] <= 360 and i32['sw'] <= i32['cw'] + 1 and len(i32['over']) == 0, i32)

    # 320에서도 물리 예측=실제 동일한지 (bundle 환경 차이 없음 확인)
    ph32 = pg2.evaluate("""() => { const ph = window.__SR.phys; const c = {x: 0, y: 2.3, z: -4.4}, t = {x: 0.6, z: 5.4};
      const sol = ph.solveShot(c, t, 'smash', {angle: -22}); if (!sol.ok) return { ok: false };
      const a = ph.settleShot(c, sol.vel, {dt: 1/120, maxT: 8}); const p = ph.simulate(c, sol.vel, {dt: 1/120, maxT: 8});
      return { ok: true, err: +Math.hypot(a.landX - p.landX, a.landZ - p.landZ).toFixed(5), eTgt: +Math.hypot(a.landX - t.x, a.landZ - t.z).toFixed(4), sp: +Math.hypot(sol.vel.vx, sol.vel.vy, sol.vel.vz).toFixed(1) }; }""")
    check('F4 320 컨텍스트 물리 표본(스매시 후위→5.4m): 예측=실제 오차 %s m · 목표 오차 %s m · 구속 %s m/s' % (ph32.get('err'), ph32.get('eTgt'), ph32.get('sp')),
          ph32.get('ok') and ph32['err'] <= 0.001 and ph32['eTgt'] <= 0.05, ph32)

    allerr = errs + errs2 + errs3
    check('F5 콘솔 오류·페이지 예외 0 (390·320 · 물리 그리드 192 · 가이드 5종 · 스윙·커트·스매시·서브)', len(allerr) == 0, {'errs': allerr[:6]})
    hg = pg.evaluate("""() => { const t = document.body.innerText || ''; let bad = 0; for (const ch of t) if (ch === '\\ufffd' || ch === '\\u25a1') bad++; return { len: t.length, bad: bad, hangul: (t.match(/[가-힣]/g) || []).length }; }""")
    check('F6 한글 깨짐 0: 대체문자·□ %d개 · 한글 %d자' % (hg['bad'], hg['hangul']), hg['bad'] == 0 and hg['hangul'] > 20, hg)

    br.close()

print('\n==== RESULT: %s (%d/%d) ====' % ('PASS' if not fails else 'FAIL', len(res) - len(fails), len(res)))
for f in fails:
    print('  FAIL:', f)
try:
    with open(OUT + '/verify-v12861.json' if not args.live else OUT + '/verify-v12861-live.json', 'w') as fp:
        json.dump({'ver': VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'res': res}, fp, ensure_ascii=False)
except Exception:
    pass
sys.exit(1 if fails else 0)
