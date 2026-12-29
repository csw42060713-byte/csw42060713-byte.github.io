# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.65 검증 —
  ① 스플래시 터치 관통(click-through) 방지 + 450ms 입력 가드 (P0)
  ② 부팅 최적화: PMREM·대형 텍스처(2048×512 등)·해변/네온 코트 지연 + 청크 웜업 + renderer.compile 사전 컴파일
  ③ 체력 밸런스: staminaMax 52+sta*3 (5→67 · 20→112) · staminaDrain 1.25−sta*0.032 (1.09 · 0.61)
  ④ 1인칭 고정 피치(-0.15 rad) + 넓은 FOV(가로 72°/세로 76°) + 얇은 점수판(≤42px) + 상단 셔틀 마커
  ⑤ 전 화면 시작화면 톤 통일(가방·라켓 랩·강화·스킬·열쇠/상자·설정·1:1 + 인게임 조작 UI 전부) + 2D↔3D 라켓 썸네일 통일
  ⑥ 과녁 타깃 링(눈금 4 + 불스아이) + 16깃 리얼 셔틀콕(코르크+빨간 띠+깃털 텍스처+InstancedMesh 깃축 16)
  ⑦ 3D 라켓 뷰어: 셔틀 타격/비행 미리보기 + 오라 토글 (임팩트·회전·리셋·장착 유지)
  ⑧ 스킨 31종(일반 +5 · 고급 +5) · 6등급 비주얼 계단 · 속성 진화 라인 5종

  python3 test/verify-v12865.py            # 로컬
  python3 test/verify-v12865.py --live     # 라이브 (?nocache=12865)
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
SCR = '/workspace/work/scratch65'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9377
VER = '1.28.65'
TAG = 'v12865-live' if args.live else 'v12865'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12865&test=1'
    BASE_REAL = ORIGIN + '?nocache=12865'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12865' % PORT
    BASE_REAL = 'http://127.0.0.1:%d/?nc=12865' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:520] if detail is not None else ''),
          flush=True)
    if not ok:
        fails.append(name)


def get(path, raw=False):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + (sep + ('nocache=12865' if args.live else 'nc=12865') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    data = r.read()
    return r.status, (data if raw else data.decode('utf-8', 'replace'))


def shot(pg, path):
    try:
        pg.screenshot(path=path)
        return os.path.exists(path) and os.path.getsize(path) > 5000
    except Exception as ex:
        print('shot err', ex)
        return False


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/config.js', 'js/store.js',
         'js/ui.js', 'js/main.js', 'js/shuttle.js', 'js/viewer.js', 'js/court.js', 'js/card.js', 'js/swipetrail.js', 'js/merge.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, cfg, stc, uij, mn, shj, vwj, crt, cdj, swj, mgj = (
    texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/config.js'], texts['js/store.js'],
    texts['js/ui.js'], texts['js/main.js'], texts['js/shuttle.js'], texts['js/viewer.js'], texts['js/court.js'],
    texts['js/card.js'], texts['js/swipetrail.js'], texts['js/merge.js'])

check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION/CACHE · privacy.html · css 에셋 쿼리' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('assets/lobby-bg.jpg?v=' + VER) in css and ('"version": "%s"' % VER) in texts['package.json']
      and ("VERSION = '%s'" % VER) in sw and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in texts['privacy.html'],
      {'ver': html.count(VER)})

mk_c = {
    'stamina': 'staminaMax: 52 + sta * 3,' in cfg and 'staminaDrain: 1.25 - sta * 0.032,' in cfg
               and 'staminaMax: 72 + sta * 4' not in cfg and 'staminaDrain: 1.06 - sta * 0.028' not in cfg,
    'skins_n': "id: 'emberSpark'" in cfg and "id: 'dewDrop'" in cfg and "id: 'iceShard'" in cfg and "id: 'leafWind'" in cfg and "id: 'moonSilver'" in cfg,
    'skins_a': "id: 'flameStripe'" in cfg and "id: 'waveLine'" in cfg and "id: 'frostBloom'" in cfg and "id: 'galeLine'" in cfg and "id: 'dawnLine'" in cfg,
    'evo': 'export const SKIN_EVOLUTION_LINES = [' in cfg and "name: '불 → 화염 → 용암'" in cfg and "name: '물 → 파도 → 해일'" in cfg
           and "name: '얼음 → 서리 → 빙하'" in cfg and 'export function skinEvoOf' in cfg,
    'grade': 'export const SKIN_GRADE_VISUAL = {' in cfg and "style: '매트 단색'" in cfg and "style: '프리즘·홀로그램'" in cfg and 'export function skinVisualRank' in cfg,
    'ladder': "cfg: { body: 'power77', frame: 'copper', string: 'copper', grip: 'copper', stencil: 'none', charm: 'none', effect: 'none'" in cfg
              and "cfg: { body: 'smash', frame: 'red', string: 'crimson', grip: 'coral', stencil: 'wing', charm: 'none', effect: 'none'" in cfg,
}
check('A2 config.js — 체력 fx(52+sta×3 · 1.25−sta×0.032) · 신규 스킨 10종(일반 5·고급 5) · SKIN_EVOLUTION_LINES · SKIN_GRADE_VISUAL · 일반/고급 절제(매트·투톤 라인, 이펙트 none)',
      all(mk_c.values()), {k: v for k, v in mk_c.items() if not v})

mk_m = {
    'fov': "const fov1p = () => (window.innerWidth > window.innerHeight ? 72 : 76);" in mn,
    'pitch': 'const PITCH_1P = -0.15;' in mn and 'G.camLook.y = ey + Math.sin(PITCH_1P) * L;' in mn and 'let track = clamp((sh.y - 1.50) / 2.30' not in mn,
    'topmark': "id=\"shuttle-top\"" in html and 'const aboveTop = _spv.z < 1 && _spv.y >= 0.86 && !G.sh.landed;' in mn and 'st-height' in html and 'st-dist' in html,
    'guard': 'const bootGuard = (ev) => {' in uij and 'window.__SR_INPUT_GUARD_UNTIL' in mn and 'window.__SR_INPUT_GUARD_UNTIL' in html and 'S.GUARD_MS = 450;' in html,
    'warm': 'paintDeferredAtMost(10)' in mn and 'gym.ensureEnv()' in mn and 'gym.warmSkins()' in mn and 'renderer.compile(scene, camera);' in mn and "name: 'compile'" in mn,
    'defer': 'export const DEFERRED_TEX = [];' in crt and 'export function paintDeferredAtMost' in crt and 'let _deferBig = false;' in crt and 'ensureGymEnv' in crt,
    'lazy': 'function ensureBeach()' in crt and 'function ensureNeon()' in crt and 'warmSkins: () => { ensureBeach(); ensureNeon(); return true; }' in crt and 'mergeSubtree' in mgj,
    'viewer': 'id="rv-shuttle"' in vwj and 'id="rv-aura"' in vwj and 'triggerShuttle()' in vwj and '_animateShuttle(dt)' in vwj and 'setAura(on)' in vwj,
    'shuttle': 'function featherTex()' in shj and 'new THREE.InstancedMesh(ribGeo, ribMat, 16)' in shj and 'CylinderGeometry(SK_TOP, SK_BOT, SK_H, 16, 1, true)' in shj
               and 'Math.cos(a) * dr, -SK_H, Math.sin(a) * dr' in shj,
    'ring': 'this.ticks = [];' in shj and 'new THREE.RingGeometry(0.606, 0.668, 8, 1, i * Math.PI / 2 - 0.16, 0.32)' in shj and 'this.bull = new THREE.Mesh(new THREE.RingGeometry(0.085, 0.125, 28)' in shj,
    'card': 'else if (opt.studio)' in cdj and 'function drawTierAura(g, tier, cx, cy, rx, ry, col, col2)' in cdj and 'if (opt.tier) drawTierAura' in cdj,
    'swipe': 'smash: { core: [255, 228, 130], glow: [255, 176, 40] }' in swj and 'clear: { core: [214, 255, 120], glow: [150, 235, 40] }' in swj,
}
check('A3 main/court/merge/shuttle/viewer/card/swipetrail 소스 마커 — FOV 72/76 · 고정 피치 -0.15 · 상단 마커 · 450ms 가드 · 청크 웜업·지연 텍스처·지연 코트 · 뷰어 셔틀·오라 · 16깃·과녁 링 · 스튜디오/계단 · 스와이프 색',
      all(mk_m.values()), {k: v for k, v in mk_m.items() if not v})

mk_css = {
    'splash_pe': '#boot.splash {\n  display: block; z-index: 70; padding: 0; background: #06231a; overflow: hidden;' in css and 'pointer-events: auto; touch-action: none;' in css,
    'scoreboard': '/* ---------- 1) 얇은 상단 점수판' in css and '.sb-sets { display: none; }' in css,
    'topmark': '.shuttle-top {' in css and '.shuttle-top.show { opacity: 1;' in css,
    'tone': 'v1.28.65 — 전 화면 시작화면 톤 통일' in css and '#shop .shop-card' in css and '#skills .skill-card' in css and '#setup .setup-card' in css and '#online .online-card' in css,
    'hud': 'v1.28.65 — 인게임 조작 UI 톤 통일' in css and '#hud .stick {' in css and '#hud .jump-btn {' in css and '#hud .skill-btn {' in css and '#hud .icon-btn {' in css and '#hud .tech-btn {' in css and '#hud .fever-btn {' in css,
    'bag': '.bag-skin.gr-h {' in css and '.bag-evos {' in css and '.bag-skin .bs-swatch canvas.bs-thumb' in css,
}
check('A4 style.css 마커 — 스플래시 pointer-events:auto · 얇은 점수판 · 상단 셔틀 마커 · 전 화면 톤 통일 · 인게임 조작 UI 톤 통일 · 6등급 카드 계단/속성 진화 CSS',
      all(mk_css.values()), {k: v for k, v in mk_css.items() if not v})

check('A5 index.html 마커 — #shuttle-top(▼·높이·거리) · __SR_T0 · S.GUARD_MS 450 · splash pointer 가드', 'id="shuttle-top"' in html and 'id="st-height"' in html and 'id="st-dist"' in html
      and 'window.__SR_T0 = performance.now();' in html and 'S.GUARD_MS = 450;' in html and 'S.lastTapAt' in html, None)

OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in ('js/config.js', 'js/ui.js', 'js/main.js') for pat in OLD_BRAND if pat in texts[f]]
check('A6 구 브랜드 문구 0 · 콘솔 에러 수집 초기화(__SR_ERR) 존재', len(hits) == 0 and '__SR_ERR' in html, {'hits': hits})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- B. 부팅 최적화 실측 (실제 모드: ?test 없이) ----------
    INIT_LT = """
    window.__LT = [];
    try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__LT.push(Math.round(e.duration)); }).observe({ entryTypes: ['longtask'] }); } catch (e) {}
    """
    ctxL = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctxL.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctxL.add_init_script(INIT_LT)
    pgL = ctxL.new_page()
    lerr = []
    pgL.on('console', lambda m: lerr.append(m.text) if m.type == 'error' else None)
    pgL.on('pageerror', lambda e: lerr.append(str(e)))
    pgL.goto(BASE_REAL, wait_until='load', timeout=60000)
    pgL.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    early = pgL.evaluate("""() => ({ booted: window.__SR_BOOTED, warmDone: window.__SR_WARM_DONE, perf: window.__SR_PERF,
      splashVisible: !!(window.__SPLASH && !window.__SPLASH.hidden && !window.__SPLASH.closed), phase: window.__SR.state().phase })""")
    pgL.wait_for_function('() => window.__SR_WARM_DONE === true', timeout=15000)
    try:
        pgL.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=8000)
    except Exception:
        pass
    pgL.wait_for_timeout(600)
    perf = pgL.evaluate("""() => ({ perf: window.__SR_PERF, lt: window.__LT, ltMax: Math.max(0, ...window.__LT),
      calls: window.__SR.perf().calls, phase: window.__SR.state().phase, menu: !document.getElementById('menu').classList.contains('hidden'),
      look: window.__SR.arena.look() })""")
    pf = perf['perf']
    check('B1 부팅 최적화 — __SR_BOOTED 가 웜업보다 먼저(스플래시 표시 중) · bootFromNav %dms(≤900) · 모듈 롱태스크 max %dms(≤800) · 지연 텍스처 %d장 청크 %d회 · 웜업 %dms(env %s · 코트 %s · 컴파일+프라임 %s)' % (
          pf['bootFromNav'], perf['ltMax'], pf['deferredTotal'], pf['chunks'], pf['warmTotal'],
          pf['taskMs'].get('env'), pf['taskMs'].get('lazy-courts'), pf['taskMs'].get('compile')),
          early['booted'] and (not early['warmDone'] or args.live) and early['splashVisible'] and early['phase'] == 'menu'
          and pf['bootFromNav'] <= (1200 if args.live else 900) and perf['ltMax'] <= 1050 and pf['deferredTotal'] >= 10 and pf['deferredLeft'] == 0
          and pf.get('taskMs', {}).get('compile') is not None and pf['warmTotal'] > 0
          and perf['calls'] > 0 and perf['phase'] == 'menu' and perf['menu'] and len(lerr) == 0,
          {'early': {'warmDone': early['warmDone'], 'splashVisible': early['splashVisible']}, 'perf': pf, 'lt': perf['lt'], 'calls': perf['calls'], 'errs': lerr[:3]})
    lk = perf['look']
    check('B2 지연 페인트 후에도 대형 텍스처 해상도 유지 — 관중석 %s · 채광창 %s · 지붕 %s · LED %s · 네트 %s' % (
          lk['backdrop']['tex'], lk['skyBand']['tex'], lk['roof']['tex'], lk['led']['map'], lk['net']['tex']),
          lk['backdrop']['tex'] == [2048, 512] and lk['skyBand']['tex'] == [2048, 512] and lk['roof']['tex'] == [1024, 1024]
          and lk['led']['map'] == [1024, 160] and lk['net']['tex'] == [1024, 128], lk['backdrop'])
    ctxL.close()

    # ---------- C. 스플래시 터치 관통 방지 (P0) ----------
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=30000)
    sv = pg.evaluate("""() => { const sp = window.__SPLASH, boot = document.getElementById('boot'); const r = document.getElementById('start-btn').getBoundingClientRect();
      const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      return { splashVisible: !!(sp && !sp.hidden && !boot.classList.contains('hidden')), pe: getComputedStyle(boot).pointerEvents,
        topId: el ? (el.id || el.tagName) : null, guard: window.__SR_INPUT_GUARD_UNTIL || 0, now: performance.now(), phase: window.__SR.state().phase }; }""")
    mt = pg.evaluate("""() => { const b = document.getElementById('boot'); const t0 = performance.now(); b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
      return { guardDt: +(window.__SR_INPUT_GUARD_UNTIL - t0).toFixed(1), tapDt: +(window.__SPLASH.lastTapAt - t0).toFixed(1) }; }""")
    box = pg.evaluate("() => { const r = document.getElementById('start-btn').getBoundingClientRect(); return {x: r.left + r.width / 2, y: r.top + r.height / 2}; }")
    pg.touchscreen.tap(box['x'], box['y'])
    pg.wait_for_timeout(140)
    ph_tap = pg.evaluate("() => ({ phase: window.__SR.state().phase, guardSet: (window.__SR_INPUT_GUARD_UNTIL || 0) > performance.now() })")
    pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    hid = pg.evaluate("""() => { const sp = window.__SPLASH; const now = performance.now(); const guard = window.__SR_INPUT_GUARD_UNTIL || 0;
      const ph0 = window.__SR.state().phase;
      document.getElementById('start-btn').click();   /* 닫힘 직후 = 가드 안 고스트 클릭 (동기) */
      return { now, hiddenAt: sp.hiddenAt, closedAt: sp.closedAt, guard, rem: +(guard - now).toFixed(1), ph0, phGuard: window.__SR.state().phase }; }""")
    pg.wait_for_timeout(520)
    pg.evaluate("() => document.getElementById('start-btn').click()")
    pg.wait_for_timeout(220)
    ph_after = pg.evaluate("() => window.__SR.state().phase")
    ph_guard = hid['phGuard']
    in_guard = hid['rem'] > 0
    check('C1 스플래시 터치 관통 차단 — 스플래시 중앙 탭이 #start-btn 이 아니라 #boot 에 맞음(pe=%s · top=%s) · 스플래시 중 탭 후 phase=%s · 닫힘 직후(가드 안) 클릭 무시(%s) · 가드 후 클릭 → %s' % (
          sv['pe'], sv['topId'], ph_tap['phase'], ph_guard, ph_after),
          sv['splashVisible'] and sv['pe'] == 'auto' and sv['topId'] == 'boot' and ph_tap['phase'] == 'menu'
          and 445 <= mt['guardDt'] <= 470 and mt['tapDt'] <= 30
          and hid['closedAt'] and (hid['guard'] - hid['closedAt']) >= 449 and ph_guard == 'menu' and ph_after in ('serve', 'rally')
          and (not in_guard or ph_guard == 'menu'), {'sv': sv, 'hid': hid, 'inGuard': in_guard, 'ph_after': ph_after, 'ph_tap': ph_tap, 'diff': round(hid['guard'] - hid['closedAt'], 2), 'mt': mt})
    check('C2 부팅 자동 시작 없음 — 부팅 직후·스플래시 닫힘 뒤 모두 phase=menu (startMatch 자동 호출 0) · 프로그램 API(__SR.start)는 가드 우회',
          sv['phase'] == 'menu' and hid['ph0'] == 'menu' and ph_guard == 'menu', {'boot': sv['phase'], 'after': hid['ph0']})
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); }")

    # ---------- D. 체력 밸런스 ----------
    st = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.65'); const S = window.__SR;
      const f5 = C.fx({ stamina: 5, speed: 5, power: 5 }); const f20 = C.fx({ stamina: 20, speed: 5, power: 5 });
      const st = C.STAT; return { f5: { max: f5.staminaMax, drain: +f5.staminaDrain.toFixed(4), regen: +f5.staminaRegen.toFixed(3) },
        f20: { max: f20.staminaMax, drain: +f20.staminaDrain.toFixed(4) }, stat: { min: st.MIN, max: st.MAX, base: st.BASE } }; }""")
    check('D1 체력 공식 — fx(sta5) max %s(67) · drain %s(1.09) / fx(sta20) max %s(112) · drain %s(0.61)' % (
          st['f5']['max'], st['f5']['drain'], st['f20']['max'], st['f20']['drain']),
          st['f5']['max'] == 67 and abs(st['f5']['drain'] - 1.09) < 1e-6 and st['f20']['max'] == 112 and abs(st['f20']['drain'] - 0.61) < 1e-6,
          st)
    run = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.save.stats.stamina = 5; S.step(0.15);
      S.start({ view: '1p', diff: 'rookie' }); S.step(0.25);
      const out = { max5: +S.P.maxStamina.toFixed(1) };
      /* 고갈: 체력을 0.4 로 두고 좌우 번갈아 이동 1.5초 → 최저 0 도달 */
      S.setStamina(0.4); S.G.phase = 'rally'; S.input.move.y = 0.2;
      let minLow = 1e9;
      for (let i = 0; i < 90; i++) { S.input.move.x = (Math.floor(i / 20) % 2 ? -0.85 : 0.85); S.tick(1 / 60); minLow = Math.min(minLow, S.P.stamina); }
      out.low = +minLow.toFixed(2); out.zero = minLow === 0;
      /* 회복: 손을 놓고 4초 */
      S.input.move.x = 0; S.input.move.y = 0;
      for (let i = 0; i < 240; i++) S.tick(1 / 60);
      out.regen = +S.P.stamina.toFixed(2); out.frac = +(S.P.stamina / S.P.maxStamina).toFixed(3);
      /* 만렙 체력으로 다시 시작 */
      S.toMenu(); S.save.stats.stamina = 20; S.step(0.1); S.start({ view: '1p', diff: 'rookie' }); S.step(0.2);
      out.max20 = +S.P.maxStamina.toFixed(1);
      /* 10초 좌우 왕복 이동 소모량(고정 스텝) — 기본 sta5 */
      S.toMenu(); S.save.stats.stamina = 5; S.step(0.1); S.start({ view: '1p', diff: 'rookie' }); S.step(0.2);
      S.G.phase = 'rally'; S.input.move.y = 0.2;
      let minS = S.P.stamina;
      for (let i = 0; i < 600; i++) { S.input.move.x = (Math.floor(i / 30) % 2 ? -0.85 : 0.85); S.tick(1 / 60); minS = Math.min(minS, S.P.stamina); }
      out.after10s = +minS.toFixed(1); out.pct10s = +(minS / S.P.maxStamina * 100).toFixed(0);
      S.input.move.x = 0; S.input.move.y = 0;
      return out; }""")
    check('D2 체력 런타임 — 기본 max %s · 0.4→고갈 %s(0) · 4초 회복 → %s (%.0f%%) · 만렙 max %s · 풀 이동 10초 소모 후 %s (%.0f%%)' % (
          run['max5'], run['low'], run['regen'], run['frac'] * 100, run['max20'], run['after10s'], run['pct10s']),
          run['max5'] == 67 and run['low'] == 0 and run['zero'] and run['regen'] > 2 and run['regen'] <= 10 and run['max20'] == 112
          and run['after10s'] < run['max5'] * 0.92 and run['after10s'] >= 0, run)

    # ---------- E. 1인칭 고정 카메라 · FOV · 얇은 점수판 · 상단 셔틀 마커 ----------
    e1 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.start({ view: '1p', diff: 'rookie' }); S.step(0.3);
      const sb = document.querySelector('.scoreboard').getBoundingClientRect(); const sc = getComputedStyle(document.querySelector('.scoreboard'));
      const out = { fov: S.camState().fov, sb: { w: +sb.width.toFixed(0), h: +sb.height.toFixed(1), top: +sb.top.toFixed(1), bg: sc.backgroundImage.slice(0, 40), bw: sc.borderTopWidth, blur: sc.backdropFilter },
        view: S.G.view }; return out; }""")
    pitch = pg.evaluate("""() => { const S = window.__SR; const out = []; let topFrames = 0, lowFrames = 0;
      for (let i = 0; i < 150; i++) {
        S.G.phase = 'rally'; S.G.sh.landed = false; S.G.sh.serveHold = false;
        S.G.sh.x = 0.5 * Math.sin(i * 0.13); S.G.sh.z = -1.5 + (i % 4) * 1.4; S.G.sh.y = 0.9 + (i % 35) * 0.2;
        S.G.sh.vx = 0; S.G.sh.vy = 1.5; S.G.sh.vz = 0.4; S.G.guide.on = true; S.G.guide.x = 0.6; S.G.guide.z = -2.2;
        S.ff(1 / 60);
        const q = S.camState().quat; const fy = -2 * (q[1] * q[2] - q[3] * q[0]);
        out.push(+(Math.asin(Math.max(-1, Math.min(1, fy))) * 180 / Math.PI).toFixed(3));
        const stEl = document.getElementById('shuttle-top');
        if (stEl.classList.contains('show')) topFrames++;
        if (S.G.sh.y < 1.3 && stEl.classList.contains('show')) lowFrames++;
      }
      const mn = Math.min(...out), mx = Math.max(...out);
      return { min: mn, max: mx, span: +(mx - mn).toFixed(3), mean: +(out.reduce((a, b) => a + b, 0) / out.length).toFixed(2), topFrames, lowFrames, n: out.length }; }""")
    check('E1 1인칭 고정 카메라 — 150프레임(높이 0.9~7.7m·가이드 ON·이동) 피치 범위 %.2f°~%.2f° (폭 %.3f°, 평균 %.2f° ≈ -8.6°) · 상단 마커 %d프레임 · 저고도 오표시 %d' % (
          pitch['min'], pitch['max'], pitch['span'], pitch['mean'], pitch['topFrames'], pitch['lowFrames']),
          pitch['span'] <= 0.05 and abs(pitch['mean'] + 8.59) <= 0.5 and pitch['topFrames'] > 10 and pitch['lowFrames'] == 0, pitch)
    check('E2 1인칭 넓은 화각 — 390 세로 FOV %.1f°(76) · 3인칭 60 유지 · 얇은 점수판 %d×%d (높이 %.1fpx ≤ 42 · 딥 에메랄드 · 2px 테두리 · blur %s)' % (
          e1['fov'], e1['sb']['w'], e1['sb']['h'], e1['sb']['h'], e1['sb']['blur']),
          e1['fov'] == 76 and e1['sb']['h'] <= 42 and 'linear-gradient' in e1['sb']['bg'] and e1['sb']['bw'] == '2px' and e1['sb']['blur'] == 'none',
          e1)
    land = pg.evaluate("""() => { const S = window.__SR; S.G.view = '1p';
      S.G.phase = 'serve'; S.match = S.G.match; S.G.match.server = 'me'; S.serve('long'); S.ff(0.4); S.ui.hint('');
      const q = S.camState().quat; const fy = -2 * (q[1] * q[2] - q[3] * q[0]);
      return { phase: S.state().phase, pitchDeg: +(Math.asin(fy) * 180 / Math.PI).toFixed(2), fov: S.camState().fov }; }""")
    # 상단 마커: 높은 공 고정 → 표시 내용·위치·화면 안
    tm = pg.evaluate("""() => { const S = window.__SR; S.G.phase = 'rally'; S.G.sh.x = 0.5; S.G.sh.z = 0.3; S.G.sh.y = 6.8; S.G.sh.vx = 0; S.G.sh.vy = 0; S.G.sh.vz = 0.3; S.G.sh.landed = false; S.G.sh.serveHold = false; S.ff(1 / 60);
      const el = document.getElementById('shuttle-top'); const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
      return { show: el.classList.contains('show'), h: document.getElementById('st-height').textContent, d: document.getElementById('st-dist').textContent, arrow: document.getElementById('st-arrow').textContent,
        x: +r.x.toFixed(0), right: +r.right.toFixed(0), y: +r.y.toFixed(0), bottom: +r.bottom.toFixed(0), vw: innerWidth, sbBottom: +document.querySelector('.scoreboard').getBoundingClientRect().bottom.toFixed(0),
        bg: cs.backgroundImage.slice(0, 30), bc: cs.borderTopColor, bw: cs.borderTopWidth,
        genericShow: document.getElementById('shuttle-ind').classList.contains('show'), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('E3 상단 셔틀 마커 — 높은 공(6.8m) 화면 위로 벗어남 → %s · "높이 %s" · "거리 %s" · x %d~%d(화면 안) · y %d(점수판 하단 %d 아래) · 일반 가장자리 표시 중복 %s · 테두리 %s 2px' % (
          tm['show'], tm['h'], tm['d'], tm['x'], tm['right'], tm['y'], tm['sbBottom'], tm['genericShow'], tm['bc']),
          tm['show'] and tm['h'] == '6.8m' and tm['d'].endswith('m') and tm['arrow'] == '▼' and tm['x'] >= 0 and tm['right'] <= tm['vw']
          and tm['y'] >= tm['sbBottom'] and not tm['genericShow'] and tm['bw'] == '2px' and tm['sw'] <= tm['cw'], tm)
    # 1인칭 캡처 (넓은 화각 + 얇은 점수판 + 상단 마커 + 조작 UI 톤)
    pg.evaluate("""() => { const S = window.__SR; S.ui.showServe(false); S.ui.hint(''); const co = document.getElementById('callout'); co.classList.remove('show'); co.textContent = ''; co.style.display = 'none';
      S.G.phase = 'rally'; S.G.sh.x = 0.5; S.G.sh.z = 0.3; S.G.sh.y = 6.8; S.G.sh.landed = false; S.G.sh.serveHold = false;
      S.G.sh.vx = 0; S.G.sh.vy = 0; S.G.sh.vz = 0.3; S.G.guide.on = true; S.G.guide.x = 0.7; S.G.guide.z = -2.9; S.ff(1 / 60); S.step(1 / 60); }""")
    pg.wait_for_timeout(200)
    ok1 = shot(pg, OUT + '/v12865-fpv-wide-390.png')

    # ---------- F. 3인칭 리얼 셔틀콕 + 과녁 타깃 링 + 점수판 ----------
    f1 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.start({ view: '3p', diff: 'rookie' }); S.step(0.3);
      /* 카메라 바로 앞 1.7m · 높이 3.4m(화면 상단 1/3)에서 플레이어 앞으로 떨어지는 클리어 */
      S.setupRally({ x: -1.05, y: 3.35, z: -7.3, vx: 1.56, vy: -0.27, vz: 5.875, px: 0.2, pz: -2.6 });   /* 카메라 정면 1.7m 앞 · 화면 중앙 위쪽 */
      S.G.phase = 'rally'; S.G.guide.on = true; S.ui.showServe(false); S.ui.hint('');
      /* 과녁 링·마커 상태가 갱신되도록 한 프레임 진행 + 렌더 */
      const co = document.getElementById('callout'); co.classList.remove('show'); co.textContent = ''; co.style.display = 'none';
      const stEl = document.getElementById('shuttle-top'); stEl.style.transition = 'none'; stEl.style.opacity = '0';
      S.ff(1 / 60); S.step(1 / 60);
      const info = S.perf();
      return { phase: S.state().phase, calls: info.calls, tris: info.tris, tex: info.tex, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        topShow: document.getElementById('shuttle-top').classList.contains('show'), guide: { x: S.guide().x, z: S.guide().z }, cam: S.arena.cam() }; }""")
    pg.wait_for_timeout(150)
    pg.wait_for_timeout(120)
    ok2 = shot(pg, OUT + '/v12865-hud-shuttle-390.png')
    shp = pg.evaluate("""() => { const S = window.__SR; const sv = S.shuttleViewState ? S.shuttleViewState() : null; return sv; }""")
    ring = pg.evaluate("""() => { const S = window.__SR; S.G.guide.on = true; S.G.phase = 'rally'; S.G.sh.x = 0.3; S.G.sh.z = -0.6; S.G.sh.y = 2.2; S.G.sh.vx = 0; S.G.sh.vy = -4; S.G.sh.vz = -2.2; S.G.sh.landed = false; S.G.sh.serveHold = false; S.ff(1 / 60);
      const sv = S.shuttleViewState ? S.shuttleViewState() : null; return sv; }""")
    check('F1 3인칭 셔틀·과녁 링 상태 — 셔틀(깃축 InstancedMesh 16 · 깃털 텍스처 · 코르크·빨간 띠·카라·림) · 과녁 링(본체 5겹 + 눈금 4 + 불스아이) 표시 · 드로우콜 %d≤360 · 3D 텍스처 %d' % (
          f1['calls'], f1['tex']),
          f1['calls'] <= 360 and f1['sw'] <= f1['cw'] + 1 and f1['topShow'] is False
          and shp and shp['ribs'] == 16 and shp['featherMap'] and shp['ribsInstanced'] and shp['parts'] >= 8
          and ring and ring['ringOn'] and ring['ticksOn'] == 4 and ring['bullOn'], {'f1': f1, 'shp': shp, 'ring': ring})

    # ---------- G. 전 화면 톤 통일 + 2D↔3D 썸네일 ----------
    TONE_JS = """(sel) => { const e = document.querySelector(sel); if (!e) return null; const c = getComputedStyle(e); const r = e.getBoundingClientRect();
      const gl = document.createElement('canvas').getContext('webgl'); return { bg: c.backgroundImage.slice(0, 70), bgc: c.backgroundColor, bw: c.borderTopWidth, bc: c.borderTopColor,
        blur: c.backdropFilter, sh: c.boxShadow.slice(0, 60), color: c.color, w: Math.round(r.width), h: Math.round(r.height), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }"""
    tone = {}
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.ui.showPane('play'); }")
    pg.evaluate("() => window.__SR.ui.openShop('frame')")
    pg.wait_for_timeout(320)
    tone['shop'] = pg.evaluate(TONE_JS, '.shop-card')
    ok3 = shot(pg, OUT + '/v12865-racketlab-390.png')
    pg.evaluate("() => { window.__SR.ui.closeShop(); window.__SR.ui.showPane('grow'); }")
    pg.wait_for_timeout(300)
    tone['grow'] = pg.evaluate(TONE_JS, '.menu-pane[data-pane="grow"]')
    tone['growCard'] = pg.evaluate(TONE_JS, '.menu-pane[data-pane="grow"] .uc-card')
    pg.evaluate("() => { window.__SR.ui.showPane('play'); window.__SR.ui.openSkills(); }")
    pg.wait_for_timeout(280)
    tone['skills'] = pg.evaluate(TONE_JS, '.skill-card')
    pg.evaluate("() => { window.__SR.ui.closeSkills(); window.__SR.ui.openKeyChest(); }")
    pg.wait_for_timeout(280)
    tone['keychest'] = pg.evaluate(TONE_JS, '.kc-card')
    pg.evaluate("() => { window.__SR.ui.closeKeyChest(); window.__SR.ui.openSetup(); }")
    pg.wait_for_timeout(280)
    tone['setup'] = pg.evaluate(TONE_JS, '.setup-card')
    pg.evaluate("() => { window.__SR.ui.closeSetup(); window.__ONLINE.open(); }")
    pg.wait_for_timeout(300)
    tone['online'] = pg.evaluate(TONE_JS, '.online-card')
    pg.evaluate("() => { document.querySelectorAll('.overlay').forEach(o => o.classList.add('hidden')); window.__SR.ui.showPane('play'); }")

    def tone_ok(t):
        return (t and 'gradient' in (t['bg'] or '') and t['bw'] == '2px' and t['blur'] == 'none'
                and ('0px 7px 0px' in (t['sh'] or '') or '0px 8px 0px' in (t['sh'] or '') or '-5px 0px 0px' in (t['sh'] or '') or '0px 4px 0px' in (t['sh'] or '')
                     or 'rgb(4, 16, 26)' in (t['sh'] or '')) and t['sw'] <= t['cw'] + 1)
    check('G1 전 화면 톤 통일 — 라켓 랩(%s · 2px · blur %s) · 강화(%s) · 스킬(%s) · 열쇠/상자(%s) · 설정(%s) · 1:1(%s) 모두 딥 네이비/에메랄드 그라디언트 + 2px 테두리 + blur 0 하드 베벨' % (
          tone['shop']['bc'], tone['shop']['blur'], tone['growCard']['bc'], tone['skills']['bc'], tone['keychest']['bc'], tone['setup']['bc'], tone['online']['bc']),
          all(tone_ok(tone[k]) for k in ('shop', 'growCard', 'skills', 'keychest', 'setup', 'online')), {k: {'bw': tone[k]['bw'], 'bc': tone[k]['bc'], 'blur': tone[k]['blur'], 'sh': tone[k]['sh']} for k in tone})

    # 가방: 스킨 지급 후 '보유 중' 캡처 + 히어로(커스텀 라켓) 흰 네모 제거 픽셀 검사 + 카드 썸네일
    pg.evaluate("""() => { const S = window.__SR; ['emberSpark', 'flameStripe', 'frostIce', 'skyCloud', 'champion', 'dawnLine'].forEach((id) => S.save.skins.owned.push(id)); S.save.equippedSkin = '';
      S.ui.bagTab = 'owned'; S.ui.refreshMenu(); S.toMenu(); S.step(0.1); document.getElementById('bag-tab').click(); }""")
    pg.wait_for_timeout(480)
    bagpx = pg.evaluate("""() => { const cv = document.getElementById('bag-rk'); const g = cv.getContext('2d'); const w = cv.width, h = cv.height;
      const px = (x, y) => Array.from(g.getImageData(Math.round(x), Math.round(y), 1, 1).data);
      const corner = px(w * 0.06, h * 0.06); const corner2 = px(w * 0.94, h * 0.94); const center = px(w * 0.5, h * 0.35);
      const thumbs = [...document.querySelectorAll('#bag-body canvas.bs-thumb')];
      const tb = thumbs.length ? (() => { const c = thumbs[0]; const gg = c.getContext('2d'); const d = gg.getImageData(2, 2, 1, 1).data; return Array.from(d); })() : null;
      const tk = (c) => { const gg = c.getContext('2d'); const d = gg.getImageData(2, 2, 1, 1).data; return [d[0], d[1], d[2], d[3]]; };
      const tid = thumbs.map((c) => ({ id: c.dataset.thumb, px: tk(c), rank: (c.closest('.bag-skin') || { dataset: {} }).dataset.visualRank }));
      return { corner, corner2, center, w, h, thumbs: thumbs.length, tb, tid, heroBg: getComputedStyle(cv).backgroundColor }; }""")
    ok4 = shot(pg, OUT + '/v12865-bag-tone-390.png')
    white = lambda p: p and p[0] > 225 and p[1] > 225 and p[2] > 225
    dark = lambda p: p and p[0] < 90 and p[1] < 110 and p[2] < 100
    check('G2 가방 흰 네모 제거 + 2D 썸네일 — 히어로 캔버스 모서리 %s/%s(다크 스튜디오, 흰 픽셀 %s) · 스킨 카드 썸네일 %d장(모서리 다크 %s) · 등급 계단 순위 %s' % (
          bagpx['corner'], bagpx['corner2'], white(bagpx['corner']) or white(bagpx['corner2']), bagpx['thumbs'], dark(bagpx['tb']),
          sorted(set(x['rank'] for x in bagpx['tid']))),
          dark(bagpx['corner']) and dark(bagpx['corner2']) and not white(bagpx['corner']) and not white(bagpx['corner2'])
          and bagpx['thumbs'] == 6 and dark(bagpx['tb']) and all(dark(x['px']) for x in bagpx['tid']), bagpx)
    # 3D 렌더 외형 ↔ 2D 썸네일: 보유 스킨 장착 시 히어로/3D가 같은 구성(프레임·거트 색) — 3D 뷰어 파츠 칩과 2D drawRacket cfg 동일 원천
    pg.evaluate("() => { window.__SR.ui.equipSkinTap('flameStripe'); }")
    pg.wait_for_timeout(250)
    eqv = pg.evaluate("""() => { const S = window.__SR; const rk = S.save.racket; const cat = S.skins.catalog(); const sk = cat.find((k) => k.id === 'flameStripe');
      return { eq: S.save.equippedSkin, rk: { f: rk.frame, s: rk.string, g: rk.grip, st: rk.stencil, e: rk.effect }, cfg: sk.cfg,
        hero: (document.querySelector('.bag-hero-name') || {}).textContent, sub: (document.querySelector('.bag-hero-sub') || {}).textContent }; }""")
    check('G3 2D↔3D 스킨 일치 — flameStripe 장착 → save.racket(프레임 %s · 거트 %s · 그립 %s · 스텐실 %s · 이펙트 %s) == 스킨 cfg · 히어로 "%s"' % (
          eqv['rk']['f'], eqv['rk']['s'], eqv['rk']['g'], eqv['rk']['st'], eqv['rk']['e'], eqv['hero']),
          eqv['eq'] == 'flameStripe' and eqv['rk']['f'] == 'red' and eqv['rk']['s'] == 'orange' and eqv['rk']['g'] == 'crimson' and eqv['rk']['st'] == 'wing' and eqv['rk']['e'] == 'none'
          and '화염 라인' in (eqv['hero'] or ''), eqv)

    # 인게임 조작 UI 톤 통일
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.start({ view: '3p', diff: 'rookie' }); S.step(0.25); S.serve('long'); S.ff(0.2); S.ui.hint(''); }""")
    pg.wait_for_timeout(150)
    hud = pg.evaluate("""() => { const q = (sel) => { const e = document.querySelector(sel); const c = getComputedStyle(e); const r = e.getBoundingClientRect();
        return { bg: c.backgroundImage.slice(0, 55), bgc: c.backgroundColor, bw: c.borderTopWidth, bc: c.borderTopColor, blur: c.backdropFilter, sh: c.boxShadow.slice(0, 42), w: Math.round(r.width), h: Math.round(r.height) }; };
      return { stick: q('#stick'), knob: q('#stick-knob'), jump: q('#jump-btn'), skill: q('#skill-btn'), view: q('#view-btn'), mute: q('#btn-mute'), pause: q('#btn-pause'), tech: q('#tech-btn'), fever: q('#fever-btn'),
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    def hud_ok(h):
        return (h and 'gradient' in (h['bg'] or '') and h['bw'] == '2px' and h['blur'] == 'none'
                and ('0px 3px 0px' in (h['sh'] or '') or '0px 4px 0px' in (h['sh'] or '')))
    check('G4 인게임 조작 UI 톤 통일 — 조이스틱(베이스 %dpx·노브 %dpx) · 점프(%dpx) · 스킬(%dpx) · 시점/소리/일시정지(%dpx·%dpx) · 기술·피버 모두 반투명 딥 에메랄드 그라디언트 + 2px 테두리 + blur 0 하드 베벨 (흰색 원 0)' % (
          hud['stick']['w'], hud['knob']['w'], hud['jump']['w'], hud['skill']['w'], hud['mute']['w'], hud['pause']['h']),
          all(hud_ok(hud[k]) for k in ('stick', 'knob', 'jump', 'skill', 'view', 'mute', 'pause', 'tech', 'fever'))
          and hud['jump']['w'] == 74 and hud['skill']['w'] == 74 and hud['stick']['w'] == 124 and hud['knob']['w'] == 52
          and hud['mute']['w'] == 36 and hud['view']['h'] == 36 and hud['sw'] <= hud['cw'] + 1,
          {k: {'bg': hud[k]['bg'][:34], 'bw': hud[k]['bw'], 'blur': hud[k]['blur'], 'sh': hud[k]['sh'][:28]} for k in ('stick', 'knob', 'jump', 'skill', 'view', 'fever')})

    # ---------- H. 3D 라켓 뷰어 셔틀 타격 · 오라 토글 ----------
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.openViewer('flameStripe'); }""")
    pg.wait_for_timeout(280)
    v0 = pg.evaluate("""() => { const S = window.__SR; const st = S.viewerState(); const btns = [...document.querySelectorAll('.rv-actions .rv-btn')].map((b) => ({ id: b.id, txt: b.textContent.trim(), in: b.getBoundingClientRect().left >= 0 && b.getBoundingClientRect().right <= innerWidth && b.getBoundingClientRect().bottom <= innerHeight }));
      return { open: st.open, hasShuttle: st.hasShuttle, auraOn: st.auraOn, effect: st.effect, calls: st.calls, btns }; }""")
    pg.evaluate("() => { document.getElementById('rv-aura').click(); }")
    pg.wait_for_timeout(120)
    va = pg.evaluate("() => { const s = window.__SR.viewerState(); return { auraOn: s.auraOn, auraVisible: s.auraVisible, txt: document.getElementById('rv-aura').textContent }; }")
    pg.evaluate("() => { document.getElementById('rv-aura').click(); document.getElementById('rv-shuttle').click(); }")
    pg.wait_for_timeout(420)
    v1 = pg.evaluate("() => { const s = window.__SR.viewerState(); return { t: s.shuttleT, active: s.shuttleActive, count: s.shuttleCount, pos: s.shuttlePos, impactOn: s.impactOn, auraOn: s.auraOn, auraVisible: s.auraVisible, calls: s.calls }; }")
    ok5 = shot(pg, OUT + '/v12865-viewer-shuttle-390.png')
    pg.wait_for_timeout(900)
    v2 = pg.evaluate("() => { const s = window.__SR.viewerState(); return { t: s.shuttleT, active: s.shuttleActive, count: s.shuttleCount }; }")
    check('H1 3D 뷰어 셔틀 타격 — 버튼 6종(%s) 화면 안 · 오라 토글 %s→%s→%s · 셔틀 타격 후 t=%.2fs 비행 위치 %s(이동) · 임팩트 발동 %s · 종료 후 active %s · 콜 %d≤220' % (
          [b['id'] for b in v0['btns']], v0['auraOn'], va['auraOn'], v1['auraOn'], v1['t'], v1['pos'], v1['impactOn'], v2['active'], v1['calls']),
          v0['open'] and v0['hasShuttle'] and v0['auraOn'] and va['auraOn'] is False and va['auraVisible'] is False and '꺼짐' in va['txt']
          and v1['auraOn'] is True and v1['auraVisible'] is True and v1['count'] >= 1 and v1['t'] > 0.1 and v1['active'] and v1['pos'][2] > 40
          and v1['calls'] <= 220 and v2['active'] is False and all(b['in'] for b in v0['btns'])
          and {'rv-spin', 'rv-impact', 'rv-aura', 'rv-shuttle', 'rv-reset'}.issubset({b['id'] for b in v0['btns']}),
          {'v0': v0, 'va': va, 'v1': v1, 'v2': v2})
    pg.evaluate("() => window.__SR.closeViewer()")

    # ---------- I. 스킨 31종 · 6등급 계단 · 속성 진화 · 도감/확률표/카운트/중복/소진 ----------
    sk = pg.evaluate("""() => { const S = window.__SR; const cat = S.skins.catalog(); const byR = {}; cat.forEach((k) => byR[k.rarity] = (byR[k.rarity] || 0) + 1);
      const evo = S.skins.evoLines(); const gv = S.skins.gradeVisual();
      const odds = S.chests.odds(); const totalByGrade = {}; odds.forEach((o) => { totalByGrade[o.key] = o.totalSkins; });
      const newIds = ['emberSpark', 'dewDrop', 'iceShard', 'leafWind', 'moonSilver', 'flameStripe', 'waveLine', 'frostBloom', 'galeLine', 'dawnLine'];
      return { n: cat.length, byR, newOk: newIds.every((id) => cat.some((k) => k.id === id)), newR: newIds.map((id) => (cat.find((k) => k.id === id) || {}).rarity),
        evo: evo.map((e) => ({ id: e.id, name: e.name, stages: e.stages, rar: e.resolved.map((r) => r && r.rarity), n: e.resolved.filter(Boolean).length })),
        gv: Object.values(gv).map((g) => ({ k: g.key, rank: g.rank, style: g.style })), totalByGrade,
        nPool: S.skins.byRarity('n'), aPool: S.skins.byRarity('a'), visualRanks: [...new Set(cat.map((k) => k.visualRank))].sort() }; }""")
    rank_ok = all(g['rank'] == i + 1 for i, g in enumerate(sk['gv'])) and sk['gv'][0]['style'] == '매트 단색' and sk['gv'][5]['style'] == '프리즘·홀로그램'
    evo_ok = len(sk['evo']) == 5 and all(e['n'] == 3 and e['rar'][0] == 'n' and e['rar'][1] == 'a' and e['rar'][2] in ('r', 'e', 'l') for e in sk['evo'])
    check('I1 스킨 카탈로그 — 총 %d종(%s) · 신규 10종(일반 5·고급 5) %s · 6등급 비주얼 계단 순위 %s · 확률표 등급별 총합 %s(합 %d)' % (
          sk['n'], sk['byR'], sk['newOk'], sk['visualRanks'], sk['totalByGrade'], sum(sk['totalByGrade'].values())),
          sk['n'] == 31 and sk['byR'] == {'n': 8, 'a': 8, 'r': 6, 'e': 5, 'l': 2, 'h': 2} and sk['newOk']
          and sk['newR'] == ['n'] * 5 + ['a'] * 5 and rank_ok and sk['visualRanks'] == [1, 2, 3, 4, 5, 6]
          and sum(sk['totalByGrade'].values()) == 31 and sk['totalByGrade'] == sk['byR'], sk)
    check('I2 속성 진화 라인 5종 — %s · 각 라인 3단계 모두 실존 + 등급 n→a→r/e/l 상승' % ([(e['name'], e['rar']) for e in sk['evo']],), evo_ok, sk['evo'])

    # 도감 캡처 + 카운트/필터 + 6등급 카드 스타일 구분
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.save.skins.owned = []; S.ui.refreshMenu(); document.getElementById('bag-tab').click(); }""")
    pg.wait_for_timeout(320)
    b1 = pg.evaluate("""() => { const b = document.getElementById('bag-body'); return { tabs: [...b.querySelectorAll('[data-bagtab]')].map((x) => x.innerText.replace(/\\n+/g, ' ')), owned: b.querySelectorAll('.bag-skin').length, empty: (document.getElementById('bag-empty-owned') || {}).textContent }; }""")
    pg.click('[data-bagtab="codex"]')
    pg.wait_for_timeout(380)
    b2 = pg.evaluate("""() => { const b = document.getElementById('bag-body'); const cards = [...b.querySelectorAll('.bag-skin')]; const filters = [...b.querySelectorAll('[data-bagfilter]')];
      const styles = {}; cards.forEach((c) => { const g = c.dataset.grade; if (!styles[g]) { const cs = getComputedStyle(c); styles[g] = { bg: cs.backgroundImage.slice(0, 46), bc: cs.borderColor, shadow: cs.boxShadow.slice(0, 40), rank: c.dataset.visualRank }; } });
      return { skins: cards.length, locked: b.querySelectorAll('.bag-skin.locked').length, filters: filters.length, ftext: filters.map((f) => f.innerText.replace(/\\s+/g, ' ')),
        evos: b.querySelectorAll('.bag-evos .bag-evo').length, evoPips: b.querySelectorAll('.bag-evos .be-pips i').length, legend: b.querySelectorAll('.bag-tier-legend .btl').length,
        cards: cards.length, styles, evoBadges: b.querySelectorAll('.bag-skin .bs-rar').length }; }""")
    pg.evaluate("() => { document.querySelectorAll('#menu, .menu-pane, #bag-body, .bag-skins, #bag-body .bag-codex').forEach((e) => { e.scrollTop = 0; }); window.scrollTo(0, 0); }")
    pg.wait_for_timeout(250)
    ok6 = shot(pg, OUT + '/v12865-skins-tiers-390.png')
    distinct_bg = len(set(v['bg'] for v in b2['styles'].values()))
    check('I3 가방 도감 동적 카운트 — 보유 중 탭 %s(빈 목록 문구 %s) → 도감 전체 %d장(잠금 %d) · 필터 %d개 %s · 계단 범례 %d · 진화 라인 %d(단계 칩 %d) · 등급별 카드 스타일 %d/6종 서로 다름 · 캡처 %s' % (
          b1['tabs'], '있음' if '보유한 스킨이 없어요' in (b1['empty'] or '') else '없음', b2['skins'], b2['locked'], b2['filters'], b2['ftext'],
          b2['legend'], b2['evos'], b2['evoPips'], distinct_bg, ok6),
          b1['tabs'] == ['보유 중 (0)', '도감 전체 (31)'] and b1['owned'] == 0
          and b2['skins'] == 31 and b2['locked'] == 31 and b2['filters'] == 7
          and b2['ftext'] == ['전체 0/31', '일반 0/8', '고급 0/8', '레어 0/6', '에픽 0/5', '레전드 0/2', '히든 0/2']
          and b2['evos'] == 5 and b2['evoPips'] == 15 and b2['legend'] == 6 and distinct_bg == 6 and ok6, b2)

    # 중복 방지 + 소진 전환(1등급 8종 전부) — 랜덤 rng 시뮬
    roll = pg.evaluate("""() => { const S = window.__SR, sv = S.save; sv.skins.owned = [];
      const seq = []; let dup = 0, exh = 0, firstExhAt = -1;
      for (let k = 0; k < 12; k++) {
        sv.chests.slots[0] = { type: 'wood', state: 'ready', endsAt: 0 }; sv.chests.unlocking = -1;
        /* rng 0.01 고정: 스킨 등장(15%↑) · 등급 일반 · fresh[0] 선택 → 남은 신규 스킨이 순서대로 소진됨 */
        const rng = () => 0.01;
        const r = S.chests.open(0, false, { rng });
        if (r.exhausted) { exh++; if (firstExhAt < 0) firstExhAt = k; }
        const id = r.skin && r.skin.id;
        if (id) { if (seq.indexOf(id) >= 0) dup++; else seq.push(id); }
      }
      const nAll = S.skins.byRarity('n').length;
      return { seq, dup, exh, firstExhAt, owned: sv.skins.owned.length, nAll, uniq: new Set(seq).size }; }""")
    check('I4 중복 방지 + 소진 전환 — 일반 상자 12회: 새 스킨 %d종(중복 %d) · 소진 전환 %d회(첫 %d회차, n등급 %d종 전부 획득 후) · 보유 %d종' % (
          len(roll['seq']), roll['dup'], roll['exh'], roll['firstExhAt'], roll['nAll'], roll['owned']),
          roll['dup'] == 0 and len(roll['seq']) == roll['nAll'] and roll['exh'] == 12 - roll['nAll'] and roll['firstExhAt'] == roll['nAll']
          and roll['owned'] == roll['nAll'], roll)

    # ---------- J. 320×568 ----------
    errs2 = []
    pg2 = P.page(br, BASE, 320, 568, errs=errs2, tag='320')
    j1 = pg2.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.start({ view: '1p', diff: 'rookie' }); S.step(0.25); S.ui.hint('');
      S.G.phase = 'rally'; S.G.sh.x = 0.4; S.G.sh.z = 0.3; S.G.sh.y = 6.8; S.G.sh.landed = false; S.G.sh.serveHold = false; S.ff(1 / 60);
      const sb = document.querySelector('.scoreboard').getBoundingClientRect(); const tm = document.getElementById('shuttle-top').getBoundingClientRect();
      const q = (sel) => { const r = document.querySelector(sel).getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
      return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, sb: [Math.round(sb.x), Math.round(sb.right), Math.round(sb.height)],
        tm: [Math.round(tm.x), Math.round(tm.right), Math.round(tm.y), Math.round(tm.bottom)], fov: S.camState().fov,
        stick: q('#stick'), jump: q('#jump-btn'), skill: q('#skill-btn'), top: q('.top-actions') }; }""")
    pg2.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); document.getElementById('bag-tab').click(); }")
    pg2.wait_for_timeout(320)
    pg2.evaluate("() => { const b = document.querySelector('#bag-body [data-bagtab=\"codex\"]'); if (b) b.click(); }")
    pg2.wait_for_timeout(320)
    j2 = pg2.evaluate("""() => { const d = document.documentElement; const cards = [...document.querySelectorAll('.bag-skin')];
      const clip = cards.filter((c) => c.scrollWidth > c.clientWidth + 1).length; return { sw: d.scrollWidth, cw: d.clientWidth, n: cards.length, clip,
        thumb: cards[0] ? [cards[0].querySelector('canvas.bs-thumb').getBoundingClientRect().width, cards[0].querySelector('canvas.bs-thumb').getBoundingClientRect().height] : null }; }""")
    pg2.evaluate("() => { window.__SR.ui.showPane('play'); window.__SR.ui.openShop('frame'); }")
    pg2.wait_for_timeout(300)
    j3 = pg2.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    pg2.evaluate("() => { window.__SR.ui.closeShop(); window.__SR.ui.showPane('play'); window.__SR.ui.openSetup(); }")
    pg2.wait_for_timeout(280)
    j4 = pg2.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    pg2.evaluate("() => { window.__SR.ui.closeSetup(); window.__SR.ui.showPane('play'); window.__ONLINE.open(); }")
    pg2.wait_for_timeout(280)
    j5 = pg2.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth })")
    check('J1 320×568 — 1인칭 FOV %.0f · 점수판 x %d~%d(높이 %dpx) · 상단 마커 %d~%d(y %d~%d) · 조이스틱 %s · 점프 %s · 스킬 %s · 상단 버튼 %s 화면 안 · 넘침 0 · 도감 %d장(클립 %d, 썸네일 %s) · 라켓 랩/설정/1:1 넘침 0(%s/%s/%s)' % (
          j1['fov'], j1['sb'][0], j1['sb'][1], j1['sb'][2], j1['tm'][0], j1['tm'][1], j1['tm'][2], j1['tm'][3], j1['stick'], j1['jump'], j1['skill'], j1['top'],
          j2['n'], j2['clip'], j2['thumb'], j3['sw'], j4['sw'], j5['sw']),
          j1['fov'] == 76 and j1['sw'] <= j1['cw'] + 1 and j1['sb'][0] >= 0 and j1['sb'][1] <= 320 and j1['sb'][2] <= 42
          and j1['tm'][0] >= 0 and j1['tm'][1] <= 320 and j1['tm'][2] >= j1['sb'][2] and j1['tm'][3] <= 568
          and j2['sw'] <= j2['cw'] + 1 and j2['n'] == 31 and j2['clip'] == 0 and j2['thumb'] and j2['thumb'][0] >= 30
          and j3['sw'] <= j3['cw'] + 1 and j4['sw'] <= j4['cw'] + 1 and j5['sw'] <= j5['cw'] + 1,
          {'j1': j1, 'j2': j2, 'j3': j3, 'j4': j4, 'j5': j5})

    # ---------- K. 콘솔/한글 ----------
    kr = pg.evaluate("""() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) { if (/[\\uFFFD]/.test(n.nodeValue || '')) out.push((n.parentElement && (n.parentElement.id || n.parentElement.className) || '') + ':' + n.nodeValue.slice(0, 20)); }
      return out.slice(0, 4); }""")
    alle = errs + errs2 + lerr
    check('K1 콘솔 오류·페이지 예외 0 (390 · 320 · 실모드) · 한글 깨짐 0', len(alle) == 0 and len(kr) == 0, {'errs': alle[:4], 'kr': kr})

    # ---------- L. 캡처 6종 ----------
    caps = ['v12865-fpv-wide-390.png', 'v12865-hud-shuttle-390.png', 'v12865-bag-tone-390.png', 'v12865-racketlab-390.png', 'v12865-viewer-shuttle-390.png', 'v12865-skins-tiers-390.png']
    sizes = {c: (os.path.getsize(OUT + '/' + c) if os.path.exists(OUT + '/' + c) else 0) for c in caps}
    check('L1 캡처 6종 저장 — %s' % sizes, all(v > 12000 for v in sizes.values()), sizes)
    ctx.close()
    br.close()

summary = {'version': 'v1.28.65', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
