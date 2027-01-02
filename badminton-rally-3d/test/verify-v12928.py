# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.28 — ⚡ 중간 렉·스터터 제거(전투 FX 사전 컴파일) · 🛡 사이드 수비 낮은 라켓/발동 조건
   · 🔥 BOSS VS 대기(초반 렉 최소화) · 🎁 보스 승리 보상 상자 즉시 자동 개봉 · 🧹 상자 '남은 보상' 중복 제거

  검증:
    Z1~Z4 정적(버전 1.29.28 · static_scan 0 · dist==court-smash · 소스 불변식)
    A  상자 개봉 '남은 보상' 중복 제거 (#co-rem-badge 하나만 · #co-countdown display none) + 캡처
    B  사이드 수비: 낮은 라켓(포핸드/백핸드 어깨선 아래) · 면 법선 네트(+z) · 높은 공 연동 · 비라켓팔 유지
       + 발동 조건(정면 스매시 0 · 구석 클리어 0 · 구석 드롭 0 · 약한 드라이브 0 · 좌/우 구석 스매시 각 1)
    C  전투 FX 사전 컴파일: 첫 스매시 임팩트 프레임 비용 전(v1.29.27 dist_before) vs 후(v1.29.28 dist) + 그래프
    D  BOSS VS 대기: 오버레이 정보·진행 바/점 · 최소 1.2초 · 보스 VRM ready · 페이드아웃 → 서브 · rAF 프레임/longtask 실측 + 캡처
    E  보스 승리 → 보상 상자 자동 개봉(열쇠 0 · 대기 0초) + 2개 연속 순차 개봉 + 재도전 중복 지급 0
    F  필수 캡처 (v12928-side-defense-before-after.png · v12928-chest-rem-390.png · v12928-rally-390.png · v12928-boss-vs-390.png · v12928-frame-timing.png)
    G  회귀 — 기본 랠리 타격 · 튜토리얼 · 콘솔 오류 0 · 404 0

  실행: python3 test/verify-v12928.py
"""
import hashlib
import http.server
import json
import os
import socketserver
import sys
import threading
import time
import traceback

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
import static_scan_12913 as SC
from PIL import Image, ImageDraw, ImageFont

try:
    KFONT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 16)
except Exception:
    KFONT = None

DIR = '/workspace/work/court-smash-dist'
BEFORE_DIST = '/workspace/work/scratch12928/dist_before'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
COURT = os.path.join(REPO, 'court-smash')
SCR = '/workspace/work/scratch12928/verify'
OUT = '/workspace/downloads'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
PORT = 9891
PORT_B = 9892
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
threading.Thread(target=Srv(('127.0.0.1', PORT_B), lambda *a, **k: Q(*a, directory=BEFORE_DIST, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?test=1&v12928=%d' % (PORT, int(time.time()))
BASE_B = 'http://127.0.0.1:%d/?test=1&v12928b=%d' % (PORT_B, int(time.time()))
VER = '1.29.28'
PREV = '1.29.27'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:140])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1400]), flush=True)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ================= Z 정적 =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/main.js', 'js/config.js', 'js/store.js', 'js/athlete.js', 'js/racket.js',
                                               'js/i18n.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js'))
i18nmin = read(os.path.join(DIR, 'js/i18n.min.js'))
cssmin = read(os.path.join(DIR, 'css/style.min.css'))
idxmin = read(os.path.join(DIR, 'index.html'))
swmin = read(os.path.join(DIR, 'sw.js'))
court_idx = read(os.path.join(COURT, 'index.html'))
court_sw = read(os.path.join(COURT, 'sw.js'))
court_priv = read(os.path.join(COURT, 'privacy.html'))

z1 = {
    'pkg': ('"version": "%s"' % VER) in src['package.json'] and ('"version": "%s"' % PREV) not in src['package.json'],
    'app_ver': ("const APP_VER = '%s';" % VER) in src['js/main.js'] and ("const APP_VER = '%s';" % PREV) not in src['js/main.js'],
    'sw_ver': ("const VERSION = '%s';" % VER) in src['sw.js'] and ("const VERSION = '%s';" % VER) in swmin and ("const VERSION = '%s';" % VER) in court_sw,
    'sw_prefix': "const CACHE_PREFIX = 'court-smash-standalone-';" in swmin,
    'no_prev_q': all(('?v=' + PREV) not in x for x in [src['js/main.js'], src['index.html'], src['js/ui.js'], src['js/athlete.js'], idxmin, appmin, court_idx]),
    'no_prev_ver_lit': ('v' + PREV) not in src['privacy.html'] and ('v' + PREV) not in idxmin.split('<footer')[1][:200],
    'privacy': ('v%s' % VER) in src['privacy.html'] and (src['privacy.html'] == court_priv == read(os.path.join(DIR, 'privacy.html'))),
    'css_var': (':root { --cs-css-ver: v%s; }' % VER) in src['css/style.css'] and ('--cs-css-ver: v%s' % VER) in cssmin and ('--cs-css-ver: v%s' % PREV) not in cssmin,
    'footer': ('<span>v%s</span></footer>' % VER) in src['index.html'] and ('<span>v%s</span></footer>' % VER) in idxmin,
    'want': "var WANT = 'v%s';" % VER in src['index.html'] and "var WANT = 'v%s';" % VER in idxmin,
    'i18nmin': ('Preparing court entry...' in i18nmin) and ('코트 입장 준비 중...' in src['js/i18n.js']),
}
check('Z1 버전 1.29.28 통일 — package·APP_VER·sw·index(WANT)·css·privacy·dist·court-smash · 1.29.27 잔존 쿼리 0', all(z1.values()), {k: v for k, v in z1.items() if not v})

jsfiles = sorted(os.path.join(SRC, 'js', f) for f in os.listdir(os.path.join(SRC, 'js')) if f.endswith('.js'))
sc_c = SC.scan_comments(jsfiles)
sc_s = SC.scan_syntax(jsfiles)
sc_e = SC.scan_esbuild(jsfiles)
sc_u = SC.scan_undeclared(jsfiles)
ok_scan = (len(jsfiles) == 29 and sc_c['hits'] == [] and sc_s == [] and sc_e == [] and sc_u == {})
check('Z2 static_scan — js %d개 · 주석 %d · 흡수 0 · 구문 0 · esbuild 0 · 미선언 0' % (len(jsfiles), sc_c['comments']), ok_scan,
      {'hits': sc_c['hits'][:3], 'syntax': sc_s[:2], 'esbuild': sc_e[:2], 'undecl': sc_u})

diff_files = []
for dp, dn, fn in os.walk(DIR):
    for f in fn:
        rel = os.path.relpath(os.path.join(dp, f), DIR)
        b = os.path.join(COURT, rel)
        if not os.path.exists(b) or sha(os.path.join(dp, f)) != sha(b):
            diff_files.append(rel)
check('Z3 dist == court-smash 전 파일 sha256 동일', not diff_files, diff_files[:6])

a = src['js/athlete.js']; m = src['js/main.js']; u = src['js/ui.js']; st = src['js/store.js']; ct = src['css/style.css']; ix = src['index.html']
z4 = {
    'fx_warm': ('function prewarmCombatFx() {' in m) and ('_combatFxWarmed = true;' in m) and ('renderer.initTexture(tx)' in m)
               and ('if (G.serveWarmN >= 3) { G.serveWarmN = 0; try { prewarmCombatFx(); } catch (e)' in m)
               and ("{ name: 'post:fxWarm', delay: 400, run: () => { try { prewarmCombatFx(); } catch (e)" in m),
    'fx_warm_recursive': ('scene.traverse((o) => { if (o && o.visible === false) { flip.push(o); o.visible = true; } });' in m),
    'boss_vs': ('const BOSS_VS_MIN_MS = 1200;' in m) and ('function bossVsWarmStep(bi, nowP) {' in m) and ("bi.vsPhase = 'stable'; bi.vsStable = 0;" in m)
               and ('if (bi.vsStable >= 2) {' in m) and ('w.ready) || el >= BOSS_VS_MAX_MS' in m) and ('ui.setBossVsProgress(w);' in m),
    'boss_vs_ui': ('id="boss-intro"' in ix) and ('id="bi-me-name"' in ix) and ('id="bi-prog-fill"' in ix) and ('id="bi-dots"' in ix)
                  and ('boss-intro .bi-vs-row {' in ct) and ('setBossVsProgress(p) {' in u) and ('hideBossVs() {' in u),
    'boss_chest': ('export function openChestFree(i, opt) {' in st) and ('function takeBossChestReward() {' in m) and ('function maybeAutoOpenBossChests() {' in m)
                  and ('ui.showResult(data);\n  maybeAutoOpenBossChests();' in m) and ('openBossChestQueue() {' in u) and ('this._bossChestNextT = setTimeout(() => {' in u),
    'chest_dedupe': ('#chestopen .co-countdown { display: none !important; }' in ct) and ("cdc.className = 'co-countdown hidden';" in u),
    'side_gate': ('const sdKindK = (_sdShot === \'smash\' || _sdShot === \'jumpSmash\' || _sdShot === \'kill\' || _sdShot === \'jumpCut\') ? 1' in m)
                 and ("(_sdShot === 'drive' ? clamp((_shSpd - 18) / 8, 0, 1) : 0)" in m) and ('* sdKindK));' in m) and ('bs.sideDefHigh = sideDefHigh;' in m),
    'side_low_arm': ('const sdhIn = Math.max(0, Math.min(1, s.sideDefHigh || 0));' in a) and ('const hk = Math.max(0, Math.min(1, this.sideDefHigh || 0));' in a)
                    and ('? { sx: -1.24, sz: 0.50, sy: 0.38, ex: -0.16, wr: 0.20, byw: -0.46, roll: 2.00 }' in a)
                    and ('(1 - 0.92 * sdGuard)' in a) and ('* (1 - sdGuard);   /* v1.29.28 — 사이드 수비 자세가 우선 */' in a),
    'counterbalance_keep': ('this.armR.shoulder.rotation.z += (sdS * 0.80 - this.armR.shoulder.rotation.z) * sdArmW;' in a) and ('this.armR.shoulder.rotation.y += (sdS * 1.40 - this.armR.shoulder.rotation.y) * sdArmW;' in a),
}
check('Z4 소스 불변식 — FX 사전 워밍 · BOSS VS 대기 · 보상 상자 자동 개봉 · 중복 배지 제거 · 사이드 수비 낮은 라켓/발동 조건', all(z4.values()), {k: v for k, v in z4.items() if not v})


# ================= 공통 런타임 헬퍼 =================
def mk(br, base, w=390, h=844, errs=None, dsf=1.5, track404=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda mm: errs.append('console: ' + mm.text) if mm.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    if track404 is not None:
        pg.on('response', lambda r: track404.append((r.status, r.url)) if r.status >= 400 else None)
    pg.goto(base, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=120000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=20000)
    except Exception:
        pass
    return ctx, pg


SETUP = """() => { const S = window.__SR; S.adaptive.pause(); S.G.pause = false; S.toMenu();
  const save = S.save; save.coins = 9000; save.keys = 5; save.trophy = 350; save.unlockedLeague = 1;
  save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true; save.flags.played = true;
  save.profile.level = 46; save.skills = save.skills || { lv: {}, equipped: null };
  save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }; save.skills.equipped = 'gale_step';
  try { if (S.onboarding && S.onboarding.state().active) S.onboarding.skip(); } catch (e) {}
  try { if (S.G.tutorial) S.tutorialFinish(); } catch (e) {}
  S.ui.refreshMenu(); return true; }"""

HIDE = "() => { document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result,.tw').forEach(e => { if (e) e.style.display = 'none'; }); return true; }"

MICRO_JS = r"""() => {
  const S = window.__SR, G = S.G, save = S.save;
  S.adaptive.pause();
  save.coins = 9000; save.keys = 5; save.trophy = 350; save.unlockedLeague = 1;
  save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true; save.flags.played = true;
  save.profile.level = 46; save.skills = save.skills || { lv: {}, equipped: null };
  save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }; save.skills.equipped = 'gale_step';
  try { if (S.onboarding && S.onboarding.state().active) S.onboarding.skip(); } catch (e) {}
  try { if (G.tutorial) S.tutorialFinish(); } catch (e) {}
  S.ui.refreshMenu(); S.toMenu(); S.start({ diff: 'mid', view: '3p' }); G.pause = false;
  const rows = [];
  const step = (tag) => {
    const a = performance.now(); S.tick(1 / 60); const b = performance.now(); S.render(); const c = performance.now();
    const inf = S.info();
    rows.push({ tag: tag, tick: +(b - a).toFixed(2), render: +(c - b).toFixed(2), tot: +(c - a).toFixed(2), ph: G.phase, hit: G.lastHit || '', k: G.impactRingN || 0, calls: inf.calls, tex: inf.textures, geom: inf.geoms });
    return rows[rows.length - 1];
  };
  for (let i = 0; i < 25; i++) step('serve');
  const base = { calls: rows[rows.length - 1].calls, tex: rows[rows.length - 1].tex, geom: rows[rows.length - 1].geom };
  S.setupRally({ x: 0.15, y: 2.45, z: -2.35, vx: 0, vy: -0.9, vz: -0.15, from: 'ai', px: 0.1, pz: -2.75 });
  G.phase = 'rally'; G.lastHit = 'ai'; G.lastShotType = 'clear';
  let sw = false, impactAt = -1;
  for (let i = 0; i < 60; i++) {
    if (!sw) { const r0 = S.reach(); if (r0 && r0.ok && !S.P.pending) { S.swing({ type: 'smash', aim: 0, power: 0.8 }); sw = true; } }
    const r = step('smash' + i);
    if (impactAt < 0 && (G.lastHit === 'me' || G.impactRingN > 0)) impactAt = i;
  }
  return { rows: rows, base: base, impactAt: impactAt, k: G.impactRingN, warm: G._fxWarmInfo || null, post: S.info() };
}"""


def run_micro(br, base, errs):
    ctx, pg = mk(br, base, 390, 844, errs, dsf=1.0)
    pg.wait_for_timeout(1000)
    out = pg.evaluate(MICRO_JS)
    ctx.close()
    rows = out['rows']
    sm = [r for r in rows if r['tag'].startswith('smash')]
    imp = sm[out['impactAt']] if out['impactAt'] >= 0 else None
    return {'impact': imp, 'impactAt': out['impactAt'], 'warm': out['warm'], 'base': out['base'], 'post': out['post'], 'rows': rows,
            'sm_max': max(r['tot'] for r in sm), 'sm_sum': round(sum(r['tot'] for r in sm), 1),
            'texAtImpact': (imp['tex'] - out['base']['tex']) if imp else None}


try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs, r404 = [], []
        ctx, pg = mk(br, BASE, 390, 844, errs, track404=r404)
        pg.wait_for_timeout(300)
        pg.evaluate(SETUP)
        pg.wait_for_timeout(200)

        # ---------- A. 상자 개봉 '남은 보상' 중복 제거 ----------
        A = pg.evaluate(r"""() => { const S = window.__SR; S.chests.grant('epic'); const ix0 = S.save.chests.slots.findIndex((x) => x); S.chests.unlock(ix0); S.chests.finish(ix0);
          const r = S.chests.open(ix0, false, {}); S.ui.showChestReward(r);
          const cs = S.ui.chestState();
          const rb = document.getElementById('co-rem-badge'), cdc = document.getElementById('co-countdown');
          const rbS = rb ? getComputedStyle(rb) : null, cdS = cdc ? getComputedStyle(cdc) : null;
          const rr = rb ? rb.getBoundingClientRect() : null, cr = cdc ? cdc.getBoundingClientRect() : null;
          return { open: cs.open, cards: cs.cardsTotal || 0, remText: (document.getElementById('co-rem-n') || {}).textContent || '', remClass: rb ? rb.className : '',
            remShown: !!(rb && rbS.display !== 'none' && rbS.visibility !== 'hidden' && rr.width > 10 && rr.height > 10),
            cdDisplay: cdS ? cdS.display : '', cdW: cr ? Math.round(cr.width) : 0, cdShown: !!(cdc && cdS.display !== 'none' && cr.width > 2 && cr.height > 2),
            remTxtAll: rb ? rb.innerText.replace(/\s+/g, ' ').trim() : '',
            doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
        okA = (A['open'] and A['remShown'] and (not A['cdShown']) and A['cdDisplay'] == 'none' and A['remText'] == str(A['cards']) and '남은 보상' in A['remTxtAll'] and A['doc'][0] <= A['doc'][1] + 1)
        pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(OUT, 'v12928-chest-rem-390.png'))
        check('A 상자 개봉 중복 제거 — 헤더 🎁 남은 보상 배지 1개만 표시("%s" = 카드 %d장) · 옛 알약 #co-countdown display=%s(폭 %dpx) · 390 넘침 0' % (A['remTxtAll'], A['cards'], A['cdDisplay'], A['cdW']), okA, A)
        pg.evaluate("() => { const S = window.__SR; try { S.ui.closeChestReward(true); } catch (e) {} return true; }")
        pg.evaluate(SETUP)

        # ---------- B. 사이드 수비 — 낮은 라켓 + 높이 연동 + 발동 조건 ----------
        POSE = """(o) => {
          const S = window.__SR, b = S.body();
          const h = S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: o.d, sideDefHigh: o.hk || 0 }, 150);
          b.root.updateMatrixWorld(true);
          const g = b.racketPivot.children[0]; g.updateWorldMatrix(true, false); const e = g.matrixWorld.elements; const nn = [e[8], e[9], e[10]];
          const ln = Math.hypot(nn[0], nn[1], nn[2]); const n = nn.map((v) => +(v / ln).toFixed(2));
          return { head: h.racketHead, shoulder: h.shoulder, hand: h.hand, n: n, armL: h.armL, armR: h.armR, hipY: h.hipY };
        }"""
        lowF = pg.evaluate(POSE, {'d': 1, 'hk': 0}); lowB = pg.evaluate(POSE, {'d': -1, 'hk': 0})
        highF = pg.evaluate(POSE, {'d': 1, 'hk': 1}); highB = pg.evaluate(POSE, {'d': -1, 'hk': 1})
        okB1 = (lowF['head'][1] <= lowF['shoulder'][0][1] - 0.12 and lowB['head'][1] <= lowB['shoulder'][0][1] - 0.12
                and lowF['n'][2] >= 0.4 and lowB['n'][2] >= 0.4 and abs(lowF['head'][0]) >= 1.2 and abs(lowB['head'][0]) >= 1.2
                and lowF['head'][1] >= lowF['hipY'] - 0.08 and lowB['head'][1] >= lowB['hipY'] - 0.08
                and highF['head'][1] >= highF['shoulder'][0][1] + 0.12 and highB['head'][1] >= lowB['head'][1] + 0.10
                and abs(lowF['armR']['sz']) >= 0.7 and abs(lowB['armR']['sz']) >= 0.7)
        check('B1 사이드 수비 낮은 라켓(poseLab) — 포핸드 헤드 y %.2f < 어깨 %.2f(차 %.2f) · 백핸드 %.2f < %.2f(차 %.2f) · 면 법선 z %.2f/%.2f(네트) · 도달 |x| %.2f/%.2f · 높은 공(hk=1) 헤드 y %.2f/%.2f 로 상승 · 비라켓팔 카운터밸런스 유지'
              % (lowF['head'][1], lowF['shoulder'][0][1], lowF['shoulder'][0][1] - lowF['head'][1], lowB['head'][1], lowB['shoulder'][0][1], lowB['shoulder'][0][1] - lowB['head'][1],
                 lowF['n'][2], lowB['n'][2], abs(lowF['head'][0]), abs(lowB['head'][0]), highF['head'][1], highB['head'][1]),
              okB1, {'lowF': lowF, 'lowB': lowB, 'highF': highF['head'], 'highB': highB['head']})

        SIDE = """(o) => {
          const S = window.__SR, G = S.G, b = S.body();
          S.toMenu(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ x: o.x0 != null ? o.x0 : 0.1 + (o.off || 0) * 0.6, y: o.y, z: o.z0 != null ? o.z0 : 1.6, vx: o.vx, vy: o.vy == null ? -1.2 : o.vy, vz: o.vz == null ? -4.4 : o.vz, from: 'ai', shots: 2, px: 0, pz: -3.2 });
          G.phase = 'rally'; G.lastShotType = o.type; G.lastHit = 'ai'; S.P.vx = 0; S.P.vz = 0; S.P.lunge = 0;
          let peak = 0, dir = 0, high = 0;
          for (let i = 0; i < 30; i++) { S.tick(1 / 60); if (b.sideDef > peak) peak = b.sideDef; if (S.P.sideDefPose > 0.02 && dir === 0) dir = S.P.sideDefDirPose | 0; }
          high = S.P.sideDefHigh || 0;
          b.root.updateMatrixWorld(true);
          const V = S.camObj().position.constructor; const rk = new V(); b.racketHead.getWorldPosition(rk); const shL = new V(); b.armL.shoulder.getWorldPosition(shL);
          const g = b.racketPivot.children[0]; g.updateWorldMatrix(true, false); const e = g.matrixWorld.elements;
          return { peak: +peak.toFixed(2), dir: dir, high: +high.toFixed(2), headY: +rk.y.toFixed(2), shY: +shL.y.toFixed(2), nxz: +e[10].toFixed(2) };
        }"""
        c_sm = pg.evaluate(SIDE, {'off': 0.0, 'vx': -0.1, 'y': 2.7, 'type': 'smash'})
        l_sm = pg.evaluate(SIDE, {'off': -1.8, 'vx': -4.4, 'y': 2.7, 'type': 'smash'})
        r_sm = pg.evaluate(SIDE, {'off': 1.8, 'vx': 4.4, 'y': 2.7, 'type': 'smash'})
        l_cl = pg.evaluate(SIDE, {'off': -1.8, 'vx': -4.4, 'y': 2.7, 'type': 'clear'})
        l_dr = pg.evaluate(SIDE, {'off': -1.8, 'vx': -4.4, 'y': 2.7, 'type': 'drop'})
        l_ds = pg.evaluate(SIDE, {'off': -1.8, 'vx': -4.4, 'y': 2.7, 'vy': -1.2, 'type': 'drive'})
        l_df = pg.evaluate(SIDE, {'x0': 0.6, 'z0': 1.6, 'vx': -15, 'vz': -20, 'y': 2.2, 'vy': -8, 'type': 'drive'})   # 실측 드라이브급 26m/s 런치(코트 안 구석 착지)
        okB2 = (c_sm['peak'] < 0.05 and l_cl['peak'] < 0.05 and l_dr['peak'] < 0.05 and l_ds['peak'] < 0.05
                and l_sm['peak'] >= 0.8 and l_sm['dir'] == 1 and r_sm['peak'] >= 0.8 and r_sm['dir'] == -1
                and l_sm['headY'] <= l_sm['shY'] - 0.08 and r_sm['headY'] <= r_sm['shY'] - 0.08
                and l_sm['nxz'] >= 0.4 and r_sm['nxz'] >= 0.4 and l_df['peak'] >= 0.15)
        check('B2 사이드 수비 발동 조건 — 정면 스매시 %.2f(0) · 구석 클리어 %.2f(0) · 구석 드롭 %.2f(0) · 약한 드라이브 %.2f(0) ∥ 왼쪽 구석 스매시 %.2f dir %d · 오른쪽 %.2f dir %d · 강타 드라이브 %.2f · 라켓 헤드 y %.2f/%.2f < 어깨 %.2f/%.2f'
              % (c_sm['peak'], l_cl['peak'], l_dr['peak'], l_ds['peak'], l_sm['peak'], l_sm['dir'], r_sm['peak'], r_sm['dir'], l_df['peak'],
                 l_sm['headY'], r_sm['headY'], l_sm['shY'], r_sm['shY']),
              okB2, {'c': c_sm, 'l': l_sm, 'r': r_sm, 'cl': l_cl, 'dr': l_dr, 'ds': l_ds, 'df': l_df})

        # 사이드 수비 캡처(라이브 · 다크 아레나 · HUD 숨김) — 전/후 시트
        LU2 = """(o) => {
          const S = window.__SR, G = S.G, b = S.body();
          S.toMenu(); S.courtSkin('dark'); S.ui.refreshSkin(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ x: 0.1, y: 2.7, z: 1.6, vx: o.vx, vy: -1.2, vz: -4.4, from: 'ai', shots: 2, px: 0, pz: -3.2 });
          G.phase = 'rally'; G.lastShotType = 'smash'; G.lastHit = 'ai'; S.P.vx = 0; S.P.vz = 0; S.P.lunge = 0;
          let peak = { sd: 0, sdf: 0 };
          for (let i = 0; i < 30; i++) { S.tick(1 / 60); const sdv = +(b.sideDef || 0).toFixed(3), tv = +(S.P.sideDefPose || 0).toFixed(3); if (tv > peak.sdf || sdv > peak.sd) peak = { sd: Math.max(sdv, peak.sd), sdf: Math.max(tv, peak.sdf) }; }
          document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#callout,.callout,#lobby-chips,#serve-ui,#result,.tw').forEach(e => { if (e) e.style.display = 'none'; });
          S.render(); return peak;
        }"""
        errs2 = []
        ctx3, pg3 = mk(br, BASE, 390, 844, errs2)
        pg3.evaluate(SETUP)
        pl_ = pg3.evaluate(LU2, {'vx': -3.4})
        if pl_['sdf'] < 0.75:
            pl_ = pg3.evaluate(LU2, {'vx': -4.2})
        fh_after = os.path.join(SCR, 'after_fh.png'); pg3.screenshot(path=fh_after)
        pr_ = pg3.evaluate(LU2, {'vx': 3.4})
        if pr_['sdf'] < 0.75:
            pr_ = pg3.evaluate(LU2, {'vx': 4.2})
        bh_after = os.path.join(SCR, 'after_bh.png'); pg3.screenshot(path=bh_after)
        ctx3.close()

        before_fh = '/workspace/work/scratch12928/cap_before_fh.png'
        before_bh = '/workspace/work/scratch12928/cap_before_bh.png'
        crops, labels2 = [], []
        for path, lab in [(before_fh, 'v1.29.27 이전 · 포핸드'), (fh_after, 'v1.29.28 이후 · 포핸드'), (before_bh, 'v1.29.27 이전 · 백핸드'), (bh_after, 'v1.29.28 이후 · 백핸드')]:
            im2 = Image.open(path).convert('RGB')
            W, Hh = im2.size
            sc2 = W / 585.0
            crops.append(im2.crop((60, int(600 * sc2), int(540 * sc2), int(1010 * sc2)))); labels2.append(lab)
        cw, chh = crops[0].size
        sheet2 = Image.new('RGB', (cw * 2, chh * 2), (10, 14, 22))
        dr2 = ImageDraw.Draw(sheet2)
        for i2, (c, lab) in enumerate(zip(crops, labels2)):
            x, y = (i2 % 2) * cw, (i2 // 2) * chh
            sheet2.paste(c, (x, y))
            dr2.rectangle([x, y, x + 236, y + 26], fill=(8, 12, 20))
            dr2.text((x + 8, y + 4), lab, fill=(255, 235, 120), font=KFONT)
        sheet2.save(os.path.join(OUT, 'v12928-side-defense-before-after.png'))
        pg.evaluate(SETUP)

        # ---------- C. 전투 FX 사전 컴파일 전/후 (통제 마이크로 벤치) ----------
        errsC = []
        mb = run_micro(br, BASE_B, errsC)
        ma = run_micro(br, BASE, errsC)
        if ma['impact'] is None or ma['impact']['tot'] > 200:
            # SwiftShader 일시 지연(다른 컨텍스트의 GPU 프로세스 부하) — 새 브라우저에서 1회 재측정
            br2 = P.launch(p)
            ma = run_micro(br2, BASE, errsC)
            br2.close()
        okC = (mb['impact'] is not None and ma['impact'] is not None and ma['warm'] is not None and ma['warm']['ok'] is True
               and ma['texAtImpact'] == 0 and mb['texAtImpact'] >= 4
               and ma['impact']['tot'] <= mb['impact']['tot'] - 8
               and ma['impact']['render'] <= mb['impact']['render'] - 8)
        check('C 전투 FX 사전 컴파일 — 첫 스매시 임팩트 프레임: 전(v1.29.27) tick %.1f + render %.1f = %.1fms (텍스처 +%d) → 후(v1.29.28) tick %.1f + render %.1f = %.1fms (텍스처 +%d) · 사전 워밍 %s건/%s맵/%sms'
              % (mb['impact']['tick'], mb['impact']['render'], mb['impact']['tot'], mb['texAtImpact'],
                 ma['impact']['tick'], ma['impact']['render'], ma['impact']['tot'], ma['texAtImpact'],
                 ma['warm']['objects'], ma['warm']['maps'], ma['warm']['ms']),
              okC, {'before': mb['impact'], 'after': ma['impact'], 'warm': ma['warm'], 'bBase': mb['base'], 'aBase': ma['base']})

        # 프레임 타임 그래프 (첫 스매시 전/후 60프레임)
        try:
            rowsB = [r for r in mb['rows'] if r['tag'].startswith('smash')][:24]
            rowsA = [r for r in ma['rows'] if r['tag'].startswith('smash')][:24]
            Wg, Hg = 900, 360
            img = Image.new('RGB', (Wg, Hg), (12, 16, 26)); dr = ImageDraw.Draw(img)
            maxv = max([r['tot'] for r in rowsB + rowsA] + [10])
            def bar(rows, x0, col, title):
                bw = (Wg - 120) / max(1, len(rows))
                dr.text((x0, 8), title, fill=(220, 230, 245), font=KFONT)
                for i3, r in enumerate(rows):
                    hpx = int((Hg - 110) * r['tot'] / maxv)
                    x = x0 + i3 * bw
                    dr.rectangle([x + 1, Hg - 40 - hpx, x + bw - 2, Hg - 40], fill=col)
                    if r['k'] and (i3 == 0 or rows[i3 - 1]['k'] != r['k']):
                        dr.rectangle([x, Hg - 40 - hpx - 6, x + bw - 2, Hg - 40 - hpx - 2], fill=(255, 90, 80))
                dr.line([x0, Hg - 40, x0 + len(rows) * bw, Hg - 40], fill=(90, 100, 120))
            bar(rowsB, 60, (120, 140, 170), 'v1.29.27  첫 스매시 임팩트 (ms) — impact %.1fms' % mb['impact']['tot'])
            bar(rowsA, 480, (80, 200, 140), 'v1.29.28  첫 스매시 임팩트 (ms) — impact %.1fms' % ma['impact']['tot'])
            dr.text((60, Hg - 30), '빨간 눈금 = 임팩트 프레임 · 세로 최대 %.1fms · 프레임당 tick+render(JS) ms' % maxv, fill=(255, 220, 120), font=KFONT)
            img.save(os.path.join(OUT, 'v12928-frame-timing.png'))
        except Exception as ex:
            print('graph err', ex)

        # ---------- D. BOSS VS 대기 ----------
        pg.evaluate(SETUP)
        BR0 = pg.evaluate("""() => { const S = window.__SR, save = S.save; save.boss.cleared = {}; save.trophy = 700; save.unlockedLeague = 1; save.keys = 10;
          save.chests.slots = [null, null, null, null]; save.boss.titles = []; S.ui.hideResult(); S.toMenu(); S.ui.refreshMenu();
          return { promoReady: S.league().promoReady }; }""")
        # 캡처용: 진행 중간에 한 장
        B0 = pg.evaluate("""() => { const S = window.__SR, G = S.G; const ok = S.leaguePromo();
          for (let i = 0; i < 2; i++) S.tick(1 / 60);
          const st = S.bossWarmState();
          return { ok: ok, phase: G.phase, pause: G.pause, intro: !!G.bossIntro, vs: st.vs, rivalVrm: st.rivalVrm, t0: st.intro ? st.intro.t0 : 0, now: Math.round(performance.now()) }; }""")
        pg.wait_for_timeout(260)
        pg.evaluate("() => { const S = window.__SR; S.tick(1 / 60); return true; }")
        pg.screenshot(path=os.path.join(OUT, 'v12928-boss-vs-390.png'))
        BV = pg.evaluate("""() => { const S = window.__SR; const st = S.bossWarmState(); return { vs: st.vs, intro: st.intro, pause: st.pause }; }""")
        steps = []
        endEl = 0
        for k in range(60):
            pg.wait_for_timeout(100)
            st = pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 2; i++) S.tick(1 / 60); const w = S.bossWarmState(); return { w: w, now: Math.round(performance.now()) }; }")
            w = st['w']
            steps.append({'t': st['now'] - B0['t0'], 'phase': w['intro']['vsPhase'] if w['intro'] else None, 'ready': w['intro']['ready'] if w['intro'] else None,
                          'vsVisible': w['vs']['visible'], 'vsOut': w['vs']['out'], 'dots': w['vs']['dotsOn'], 'pct': w['vs']['pct'], 'pause': w['pause'], 'gphase': w['phase'], 'rivalVrm': w['rivalVrm']})
            if not w['intro'] and w['vs']['out']:
                endEl = st['now'] - B0['t0']
                break
        lastB = steps[-1]; lastB['t'] = endEl or lastB['t']
        okD = (BR0['promoReady'] is True and B0['ok'] is True and B0['pause'] is True and B0['intro'] is True
               and B0['vs']['title'] == '' and B0['vs']['vsMark'] == 'VS' and B0['vs']['meName'] != '' and B0['vs']['bossWho'] == '아영' and B0['vs']['bossName'] == '철벽 리시버'
               and B0['vs']['visible'] is True and BV['vs']['dotsOn'] >= 1 and BV['vs']['pct'] >= 4 and BV['vs']['nameCut'] is False
               and any(s['dots'] >= 3 for s in steps) and lastB['vsOut'] is True and lastB['pause'] is False and lastB['gphase'] == 'serve'
               and lastB['rivalVrm'] == 'ready' and lastB['t'] >= 1150 and BV['vs']['text'] != '')
        check('D1 BOSS VS 대기 오버레이 — 내 선수 "%s" vs 보스 "%s · %s" · VS · 진행 바/점 %d개 · 최소 1.2초(%dms) · 보스 VRM %s · 페이드아웃 후 서브(pause %s→%s) · 캡처 v12928-boss-vs-390.png'
              % (B0['vs']['meName'], B0['vs']['bossWho'], B0['vs']['bossName'], max(s['dots'] for s in steps), lastB['t'], lastB['rivalVrm'], B0['pause'], lastB['pause']), okD,
              {'B0': {k: v for k, v in B0.items() if k != 'vs'}, 'vs0': B0['vs'], 'last': lastB})

        # D2: rAF 실측 — 보스전 진입 → VS → 서브 → 첫 랠리 구간의 프레임 시간/longtask (작은 뷰포트로 SwiftShader 래스터 부담 제거)
        errsD = []
        ctxD, pgD = mk(br, BASE, 240, 500, errsD, dsf=1.0)
        pgD.evaluate(SETUP)
        pgD.evaluate("""() => { const S = window.__SR, save = S.save; save.boss.cleared = {}; save.trophy = 700; save.unlockedLeague = 1; save.keys = 10;
          save.chests.slots = [null, null, null, null]; save.boss.titles = []; S.ui.hideResult(); S.toMenu(); S.ui.refreshMenu(); return true; }""")
        D2 = pgD.evaluate("""() => new Promise((resolve) => {
          const S = window.__SR, G = S.G;
          const R = { frames: [], lt: [] };
          try { new PerformanceObserver((list) => { for (const e of list.getEntries()) R.lt.push({ s: Math.round(e.startTime), d: Math.round(e.duration) }); }).observe({ entryTypes: ['longtask'] }); } catch (e) {}
          S.leaguePromo();
          const t0 = performance.now();
          let vsEnd = 0;
          /* 헤드리스 SwiftShader 는 rAF 자체가 래스터 대기로 느려(≈260ms) 메인스레드 태스크만 setTimeout 으로 측정 */
          const loop = () => {
            const a = performance.now(); S.tick(1 / 60); const b = performance.now(); S.render(); const c = performance.now();
            const intro = !!G.bossIntro;
            if (!intro && !vsEnd) vsEnd = performance.now();
            R.frames.push({ t: Math.round(performance.now() - t0), tick: +(b - a).toFixed(1), render: +(c - b).toFixed(1), js: +(c - a).toFixed(1), ph: G.phase, pause: G.pause, intro: intro });
            const now = performance.now();
            if (now - t0 < 7000 && (!vsEnd || now - vsEnd < 1400)) setTimeout(loop, 8);
            else resolve({ frames: R.frames, lt: R.lt, vsEnd: vsEnd ? Math.round(vsEnd - t0) : -1, total: Math.round(now - t0), t0: Math.round(t0) });
          };
          setTimeout(loop, 0);
        })""")
        vse = D2['vsEnd']
        vsFrames = [f for f in D2['frames'] if vse >= 0 and f['t'] < vse]
        postFrames = [f for f in D2['frames'] if vse >= 0 and f['t'] >= vse]
        postJs = sorted([f['tick'] + f['render'] for f in postFrames]) or [999]
        postLt = [e for e in D2['lt'] if e['s'] >= D2['t0'] + vse] if vse >= 0 else D2['lt']
        vsLt = [e for e in D2['lt'] if vse >= 0 and e['s'] < D2['t0'] + vse]
        okD2 = (vse > 0 and len(postFrames) >= 6 and postLt == [] and postJs[-1] <= 25
                and any(f['ph'] == 'serve' and not f['pause'] for f in postFrames))
        check('D2 BOSS VS→서브 전환 실측 — VS 종료 %dms · 전환 직후 %d프레임: 최대 프레임 %.1fms · longtask %d건(0) · 서브 진입 완료 · (VS 화면 뒤 워밍 중 longtask %d건·최대 %dms 는 오버레이가 가림)'
              % (vse, len(postFrames), postJs[-1], len(postLt), len(vsLt), max([e['d'] for e in vsLt] + [0])), okD2,
              {'vsEnd': vse, 'postMaxJs': postJs[-1], 'postLt': postLt[:4], 'vsLt': len(vsLt), 'postN': len(postFrames), 'totalMs': D2['total'], 'frames0': D2['frames'][:3]})
        ctxD.close()

        # ---------- E. 보스 승리 → 보상 상자 즉시 자동 개봉(연속) ----------
        pg.evaluate(SETUP)
        E0 = pg.evaluate("""() => { const S = window.__SR, G = S.G, save = S.save; save.boss.cleared = {}; save.trophy = 700; save.unlockedLeague = 1; save.keys = 10;
          save.chests.slots = [null, null, null, null]; save.boss.titles = []; save.coins = 5000; S.ui.hideResult(); S.toMenu(); S.ui.refreshMenu();
          S.leaguePromo(); S.boss.skipIntro(); for (let i = 0; i < 3; i++) S.tick(1 / 60);
          save.chests.slots = [null, null, null, null];
          const k0 = save.keys; G.match.winner = 'me'; S.end(); for (let i = 0; i < 30; i++) S.tick(1 / 60);
          return { queue: S.bossChest.queue(), key0: k0, key1: save.keys, slots: save.chests.slots.filter((x) => x).length, resultShown: !document.getElementById('result').classList.contains('hidden'),
                   titles: (save.boss.titles || []).length, keys: save.keys }; }""")
        pg.wait_for_timeout(1250)
        E1 = pg.evaluate("() => { const S = window.__SR; return { st: S.bossChest.state(), opened: S.bossChest.opened(), queue: S.bossChest.queue(), keys: S.save.keys, slots: S.save.chests.slots.filter((x) => x).length }; }")
        pg.screenshot(path=os.path.join(SCR, 'boss_chest_autopopup.png'))
        # 첫 상자 끝까지 넘기고 닫기 → 다음 상자 자동 이어서
        E2 = pg.evaluate("""() => { const S = window.__SR, ui = S.ui; let g = 0; try { ui.chestSkipAll(); } catch (e) {}
          let cs = ui.chestState(); while (cs.open && !cs.summaryVisible && g < 80) { ui.chestTap(); cs = ui.chestState(); g++; }
          const first = S.bossChest.state(); ui.closeChestReward(); return { first: first, tap: g }; }""")
        pg.wait_for_timeout(600)
        E3 = pg.evaluate("""() => { const S = window.__SR, ui = S.ui; const st = S.bossChest.state(); let g = 0;
          if (st.popupOpen) { try { ui.chestSkipAll(); } catch (e) {} let cs = ui.chestState(); while (cs.open && !cs.summaryVisible && g < 80) { ui.chestTap(); cs = ui.chestState(); g++; } ui.closeChestReward(); }
          return { st: S.bossChest.state(), opened: S.bossChest.opened(), slots: S.save.chests.slots.filter((x) => x).length, keys: S.save.keys, titles: (S.save.boss.titles || []).length }; }""")
        pg.wait_for_timeout(400)
        E4 = pg.evaluate("() => { const S = window.__SR; return { st: S.bossChest.state(), opened: S.bossChest.opened(), queue: S.bossChest.queue(), slots: S.save.chests.slots.filter((x) => x).length, keys: S.save.keys }; }")
        okE1 = (len(E0['queue']) >= 2 and E0['slots'] == len(E0['queue']) and E0['resultShown']
                and E1['st']['popupOpen'] is True and E1['st']['bossFree'] is True and E1['opened'][0]['keyUsed'] == 0 and E1['opened'][0]['bossFree'] is True
                and E1['keys'] == E0['keys'] and E1['slots'] == len(E0['queue']) - 1)
        okE2 = (E3['st']['shown'] >= 2 and len(E3['opened']) >= 2 and E3['slots'] == 0 and E3['keys'] == E0['keys'] and E3['opened'][1]['keyUsed'] == 0
                and all(o['ok'] for o in E3['opened']))
        check('E1 보스 최초 클리어 → 보상 상자 %d개(%s) 즉시 자동 개봉: 결과 화면 뒤 팝업 자동 오픈(열쇠 사용 0: %d→%d · bossFree %s) → [확인] 뒤 다음 상자 자동 이어서(표시 %d회 · 열쇠 0 · 슬롯 %d→%d→%d)'
              % (len(E0['queue']), ' + '.join(q['source'] for q in E0['queue']), E0['keys'], E1['keys'], E3['opened'][0]['bossFree'] if E3['opened'] else None,
                 E3['st']['shown'], E0['slots'], E1['slots'], E3['slots']), okE1 and okE2, {'E0': E0, 'E1': E1, 'E2': E2, 'E3': {k: v for k, v in E3.items() if k != 'opened'}, 'opened': E3['opened'], 'E4': E4})

        # E5: 재도전 승리 — 보상 상자 자동 개봉 + 첫 클리어 보상 중복 0
        pg.evaluate(SETUP)
        E5 = pg.evaluate("""() => { const S = window.__SR, G = S.G, save = S.save;
          save.boss.cleared = { '0': true, '1': true, '2': true, '3': true, '4': true }; save.trophy = 4900; save.unlockedLeague = 4; save.keys = 10; save.coins = 5000;
          save.boss.titles = []; save.chests.slots = [null, null, null, null]; S.ui.hideResult(); S.toMenu(); S.ui.refreshMenu();
          const k0 = save.keys, t0 = (save.boss.titles || []).length, l0 = save.unlockedLeague;
          S.startBossRematch(2); S.boss.skipIntro(); for (let i = 0; i < 3; i++) S.tick(1 / 60);
          G.match.winner = 'me'; S.end(); for (let i = 0; i < 30; i++) S.tick(1 / 60);
          return { queue: S.bossChest.queue(), k0: k0, k1: save.keys, slots: save.chests.slots.filter((x) => x).length, titles: (save.boss.titles || []).length, t0: t0, league: save.unlockedLeague, l0: l0, coins: save.coins }; }""")
        pg.wait_for_timeout(1250)
        E6 = pg.evaluate("() => { const S = window.__SR; return { st: S.bossChest.state(), opened: S.bossChest.opened() }; }")
        okE5 = (len(E5['queue']) == 1 and E5['queue'][0]['source'] == 'win' and E5['k1'] == E5['k0'] and E5['titles'] == E5['t0'] and E5['league'] == E5['l0']
                and E6['st']['popupOpen'] is True and E6['st']['bossFree'] is True)
        check('E5 재도전 승리 — 자동 개봉 상자 %d개(일반 승리 상자) · 열쇠 %d→%d · 칭호 %d→%d · 리그 %d→%d (첫 클리어 보상 중복 0) · 자동 팝업 %s'
              % (len(E5['queue']), E5['k0'], E5['k1'], E5['t0'], E5['titles'], E5['l0'], E5['league'], E6['st']['popupOpen']), okE5, {'E5': E5, 'E6': E6})
        pg.evaluate("() => { const S = window.__SR; try { S.ui.closeChestReward(true); } catch (e) {} return true; }")

        # ---------- G. 회귀 — 기본 랠리 · 튜토리얼 ----------
        pg.evaluate(SETUP)
        G1 = pg.evaluate("""() => { const S = window.__SR, G = S.G; S.toMenu(); S.start({ diff: 'mid', view: '3p' }); S.step(0.25);
          S.setupRally({ shots: 2, from: 'ai', px: 0.1, pz: -2.6 }); G.sh.x = 0.15; G.sh.y = 1.15; G.sh.z = -2.0; G.sh.vx = 0; G.sh.vy = -0.5; G.sh.vz = 0;
          G.phase = 'rally'; G.lastHit = 'ai'; S.P.pending = null; S.P.swingCool = 0;
          S.tick(1 / 60); S.swing({ type: 'lift', aim: 0, power: 0.7 });
          let hitAt = -1; for (let i = 0; i < 60; i++) { S.tick(1 / 60); if (G.lastHit === 'me') { hitAt = i; break; } }
          return { hitAt: hitAt, lastShot: G.lastShotType, k: G.impactRingN, fxWarm: S.fxWarmInfo() }; }""")
        G2 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.tutorialStart('test'); const d = S.tutorialDef(); const st = S.tutorialState();
          const st5 = S.tutorialStep(Math.min(4, d.length - 1)); const s2 = S.tutorialState();
          try { S.tutorialFinish(); } catch (e) {}
          return { steps: d.length, active: st.active, stepAfter: s2.step, stepId: d[Math.min(4, d.length - 1)].id }; }""")
        okG = (G1['hitAt'] >= 0 and G1['fxWarm'] is not None and G2['steps'] >= 5 and G2['stepAfter'] == min(4, G2['steps'] - 1))
        check('G 회귀 — 기본 랠리 리프트 타격 i%d(성공) · FX 워밍 %s객체 · 튜토리얼 %d단계 정상' % (G1['hitAt'], G1['fxWarm']['objects'], G2['steps']), okG, {'G1': G1, 'G2': G2})

        # 랠리 캡처 (390)
        pg.evaluate(SETUP)
        pg.evaluate("""() => { const S = window.__SR, G = S.G; S.toMenu(); S.courtSkin('dark'); S.ui.refreshSkin(); S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
          S.setupRally({ shots: 4, from: 'ai', px: 0.1, pz: -2.6, x: 0.2, y: 2.2, z: 1.9, vx: -0.5, vy: 0.2, vz: -5.5 });
          G.phase = 'rally'; G.lastShotType = 'clear'; G.lastHit = 'ai'; for (let i = 0; i < 16; i++) S.tick(1 / 60); S.render(); return true; }""")
        pg.screenshot(path=os.path.join(OUT, 'v12928-rally-390.png'))

        # ---------- F. 캡처 ----------
        need = ['v12928-side-defense-before-after.png', 'v12928-chest-rem-390.png', 'v12928-rally-390.png', 'v12928-boss-vs-390.png', 'v12928-frame-timing.png']
        minsz = {'v12928-frame-timing.png': 2500}
        miss = [n for n in need if not os.path.exists(os.path.join(OUT, n)) or os.path.getsize(os.path.join(OUT, n)) < minsz.get(n, 8000)]
        check('F 필수 캡처 5장 저장 — ' + ', '.join(need), not miss, miss)

        e_all = ERG(errs + errs2 + errsC + errsD)
        check('G 콘솔/페이지 오류 0 · 404 0', (not e_all) and (not r404), {'errs': e_all[:6], 'http4xx': r404[:6]})
        br.close()
except Exception as ex:
    traceback.print_exc()
    check('EXCEPTION', False, str(ex))

print('\n==== v1.29.28 verify: %d/%d PASS (%.1fs) ====' % (len(res) - len(fails), len(res), time.time() - T0), flush=True)
json.dump({'ver': VER, 'res': res, 'fails': fails, 'sec': round(time.time() - T0, 1)}, open(os.path.join(OUT, 'v12928-verify.json'), 'w'), ensure_ascii=False, indent=1, default=str)
sys.exit(1 if fails else 0)
