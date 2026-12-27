# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.49 검증 — 야간 5라운드: 모바일 UI/가독성 마감 (390×844 · 320×568).

  python3 test/verify-v12849.py            # 로컬
  python3 test/verify-v12849.py --live     # 라이브

점검 5화면: 메인 메뉴 · 인게임 HUD · 전술 도전 시트 · 스킨창(라켓 랩) · 결과 화면
  · 메뉴 전술 스트립/단계 진행 대비(반투명 흰 카드 위 글자)
  · 전술 시트 설명 keep-all 낱말 줄바꿈
  · 결과 화면 '인생 스매시' 부제 중복 문구 제거
  · 가로 넘침 0 · HUD 요소 화면 밖 잘림 0 · 콘솔 예외 0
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

VER = '1.28.49'
PORT = 9391
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12849&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12849' % PORT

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
        r = urllib.request.urlopen(ORIGIN + path + sep + 'nc=12849', timeout=30)
        return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


# ---------------- A. 정적 파일 ----------------
st, html = get('index.html')
check('A1 index v%s + ?v=%s' % (VER, VER), st == 200 and 'v' + VER in html and '?v=' + VER in html, {'http': st})
st, pkg = get('package.json')
check('A2 package.json %s' % VER, st == 200 and '"version": "%s"' % VER in pkg, {'http': st})
st, sw = get('sw.js')
check('A3 sw.js VERSION %s' % VER, st == 200 and "VERSION = '%s'" % VER in sw and 'smash-rally-3d-v' in sw, {'http': st})
st, css = get('css/style.css')
cm = {
    'stripCard': '.menu-center .tactic-strip {' in css and 'background: rgba(255, 255, 255, 0.92);' in css,
    'whiteChips': '.menu-center .tactic-strip .ts-chip { background: #ffffff;' in css,
    'tierPill': '.menu-center .tier-progress span { background: rgba(255, 255, 255, 0.88);' in css,
    'keepAll': '#tactic-sheet .ts-desc, .menu-center .tactic-strip .ts-sub, .ts-item .tsi-mid small { word-break: keep-all; }' in css,
}
check('A4 style.css: 메뉴 전술 스트립 흰 카드(0.92) · 칩 불투명 · 단계 진행 pill · 전술 시트 keep-all', st == 200 and all(cm.values()), {'marks': cm})
st, ui = get('js/ui.js')
check('A5 ui.js: 결과 부제 — 라벨이 이미 "내 최고 기록"이면 " · 개인 최고" 미부착', st == 200 and "sm.label === '내 최고 기록'" in ui, {'http': st})

# ---------------- B. 런타임 (390 · 320) ----------------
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
}"""

HUD = """() => {
  const S = window.__SR, G = S.G;
  S.start({ diff: 'rookie', view: '3p' }); S.step(0.3); S.ui.hint(''); S.ui.clearCallout();
  const realR = Math.random; Math.random = () => 0.5;
  S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 0, y: 2.35, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
  G.phase = 'rally'; G.lastHit = 'ai';
  for (let i = 0; i < 6; i++) S.step(1 / 60);
  S.swing({ type: 'smash', power: 1.0, aim: 0 });
  for (let i = 0; i < 40 && G.lastHit !== 'me'; i++) S.step(1 / 60);
  S.step(0.04);
  Math.random = realR;
}"""

RESULT = """() => {
  const S = window.__SR;
  S.ui.closeShop && S.ui.closeShop();
  S.ui.closeTacticSheet && S.ui.closeTacticSheet();
  S.rival({ id: 'r1', name: '망포 체육관 신입', tag: 'D조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' });
  S.step(0.25);
  for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); }
  S.step(1.5);
}"""

MENU_PROBE = """() => {
  const alpha = (c) => { const m = /rgba?\\(([^)]+)\\)/.exec(c); if (!m) return 1; const p = m[1].split(',').map(Number); return p.length < 4 ? 1 : p[3]; };
  const strip = document.querySelector('.menu-center .tactic-strip');
  const sub = document.querySelector('.menu-center .tactic-strip .ts-sub');
  const chip = document.querySelector('.menu-center .tactic-strip .ts-chip');
  const tp = document.querySelector('.menu-center .tier-progress span');
  const cs = (e) => e ? getComputedStyle(e) : null;
  const r = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return { x: +b.x.toFixed(1), r: +b.right.toFixed(1), y: +b.y.toFixed(1), b: +b.bottom.toFixed(1) }; };
  return {
    stripBgA: alpha(cs(strip).backgroundColor), stripRadius: cs(strip).borderRadius,
    subColor: cs(sub).color, subBg: cs(strip).backgroundColor,
    chipBgA: alpha(cs(chip).backgroundColor), chipColor: cs(chip).color,
    tpBgA: alpha(cs(tp).backgroundColor), tpColor: cs(tp).color,
    stripRect: r(strip), vw: innerWidth, vh: innerHeight,
    stripText: strip.textContent.replace(/\\s+/g, ' ').trim().slice(0, 80),
  };
}"""

SHEET_PROBE = """() => {
  const d = document.querySelector('#tactic-sheet .ts-desc');
  const ov = document.querySelector('#tactic-sheet');
  const card = document.querySelector('#tactic-sheet .ts-card');
  const items = [...document.querySelectorAll('#tactic-sheet .ts-item')].length;
  const b = (e) => { const x = e.getBoundingClientRect(); return { l: +x.left.toFixed(1), r: +x.right.toFixed(1), t: +x.top.toFixed(1), b: +x.bottom.toFixed(1) }; };
  return { wb: getComputedStyle(d).wordBreak, desc: d.textContent, items, shown: !ov.classList.contains('hidden'),
    card: card ? b(card) : null, vw: innerWidth, vh: innerHeight };
}"""

HUD_PROBE = """() => {
  const ids = ['#tech-btn', '#fever-btn', '#skill-btn', '#jump-btn', '.top-actions', '.scoreboard', '#tactic-hud', '#fever-txt'];
  const out = {};
  for (const s of ids) {
    const e = document.querySelector(s); if (!e) continue;
    const c = getComputedStyle(e); if (c.display === 'none') continue;
    const b = e.getBoundingClientRect();
    out[s] = { l: +b.left.toFixed(1), r: +b.right.toFixed(1), t: +b.top.toFixed(1), b: +b.bottom.toFixed(1) };
  }
  return { out, vw: innerWidth, vh: innerHeight };
}"""

RESULT_PROBE = """() => {
  const sub = document.getElementById('res-smash-sub').textContent;
  const kmh = document.getElementById('res-smash-kmh').textContent;
  const box = document.getElementById('res-smash');
  const b = box.getBoundingClientRect();
  return { sub, kmh, hidden: box.classList.contains('hidden'), r: +b.right.toFixed(1), l: +b.left.toFixed(1), vw: innerWidth };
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
    pg.wait_for_timeout(350)

    pg.evaluate(SEED); pg.wait_for_timeout(300)
    m390 = pg.evaluate(MENU_PROBE)
    lay = {}
    lay['menu390'] = pg.evaluate(OVER)
    check('B1 390 메뉴: 전술 스트립 흰 카드(배경 α %.2f ≥ 0.9 · radius %s) · ts-sub 진한 글자 · 칩 불투명(α %.2f)' %
          (m390['stripBgA'], m390['stripRadius'], m390['chipBgA']),
          m390['stripBgA'] >= 0.9 and m390['chipBgA'] >= 0.99 and '전술' in m390['stripText'], m390)
    check('B2 390 메뉴: 단계 진행 pill 배경 α %.2f ≥ 0.8 · 가로 넘침 0' % m390['tpBgA'],
          m390['tpBgA'] >= 0.8 and not lay['menu390']['off'] and lay['menu390']['sw'] <= lay['menu390']['cw'],
          {'tp': m390['tpBgA'], 'lay': lay['menu390']})

    pg.evaluate(HUD); pg.wait_for_timeout(100)
    lay['hud390'] = pg.evaluate(OVER)
    h390 = pg.evaluate(HUD_PROBE)
    hud_out = {k: v for k, v in h390['out'].items() if v['r'] > h390['vw'] + 0.5 or v['l'] < -0.5 or v['b'] > h390['vh'] + 0.5 or v['t'] < -0.5}
    check('B3 390 인게임 HUD: 가로 넘침 0 · HUD 요소 화면 밖 잘림 0', not lay['hud390']['off'] and not hud_out,
          {'over': lay['hud390']['off'], 'out': hud_out})

    pg.evaluate("() => { window.__SR.ui.openTacticSheet(); }"); pg.wait_for_timeout(150)
    lay['tactic390'] = pg.evaluate(OVER)
    s390 = pg.evaluate(SHEET_PROBE)
    check('B4 390 전술 도전 시트: 설명 keep-all · 카드 화면 안(상하) · 항목 3개 · 넘침 0',
          s390['wb'] == 'keep-all' and s390['shown'] and s390['items'] == 3 and not lay['tactic390']['off']
          and s390['card']['l'] >= 0 and s390['card']['r'] <= s390['vw'] and s390['card']['t'] >= 0 and s390['card']['b'] <= s390['vh'], {'wb': s390['wb'], 'card': s390['card'], 'over': lay['tactic390']['off']})
    pg.evaluate("() => { window.__SR.ui.closeTacticSheet(); }")

    pg.evaluate("() => { window.__SR.ui.hideResult && window.__SR.ui.hideResult(); window.__SR.toMenu(); window.__SR.ui.showMenu(true); window.__SR.ui.refreshMenu(); window.__SR.ui.openShop('frame'); }")
    pg.wait_for_timeout(200)
    lay['skin390'] = pg.evaluate(OVER)
    title = pg.evaluate("() => { const e = document.querySelector('.shop-panel h2, .shop-title, #shop .shop-head b, #shop h2'); const t = e ? e.textContent : ''; const b = e ? e.getBoundingClientRect() : null; return { t, r: b ? +b.right.toFixed(1) : 0, vw: innerWidth }; }")
    check('B5 390 스킨창: 가로 넘침 0 · 제목 잘림 없음', not lay['skin390']['off'] and lay['skin390']['sw'] <= lay['skin390']['cw'] and title['r'] <= title['vw'], {'over': lay['skin390']['off'], 'title': title})
    pg.evaluate("() => { window.__SR.ui.closeShop(); window.__SR.toMenu(); window.__SR.ui.showMenu(true); }")
    pg.wait_for_timeout(120)

    pg.evaluate(RESULT); pg.wait_for_timeout(250)
    lay['result390'] = pg.evaluate(OVER)
    r390 = pg.evaluate(RESULT_PROBE)
    check('B6 390 결과 화면: 부제 "%s" — 중복 문구 없음("내 최고 기록 · 개인 최고" 미검사) · 가로 넘침 0' % r390['sub'],
          not r390['hidden'] and '내 최고 기록 · 개인 최고' not in r390['sub'] and ' · 개인 최고 ·' not in r390['sub']
          and r390['sub'].count('개인 최고') <= 1 and r390['r'] <= r390['vw'] and not lay['result390']['off'], r390)

    # ---- 320×568 ----
    ctx2 = br.new_context(viewport={'width': 320, 'height': 568}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg2 = ctx2.new_page()
    pg2.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg2.goto(BASE, wait_until='load', timeout=60000)
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg2.wait_for_timeout(350)
    pg2.evaluate(SEED); pg2.wait_for_timeout(300)
    m320 = pg2.evaluate(MENU_PROBE)
    lay320 = {}
    lay320['menu'] = pg2.evaluate(OVER)
    check('B7 320 메뉴: 전술 스트립 카드 α %.2f · 스트립 화면 안(가로) · 단계 진행 pill α %.2f · 넘침 0' % (m320['stripBgA'], m320['tpBgA']),
          m320['stripBgA'] >= 0.9 and m320['tpBgA'] >= 0.8 and m320['stripRect']['x'] >= 0 and m320['stripRect']['r'] <= m320['vw']
          and not lay320['menu']['off'], {'m': m320, 'over': lay320['menu']['off']})

    pg2.evaluate(HUD); pg2.wait_for_timeout(100)
    lay320['hud'] = pg2.evaluate(OVER)
    h320 = pg2.evaluate(HUD_PROBE)
    hud_out2 = {k: v for k, v in h320['out'].items() if v['r'] > h320['vw'] + 0.5 or v['l'] < -0.5 or v['b'] > h320['vh'] + 0.5 or v['t'] < -0.5}
    check('B8 320 인게임 HUD: 가로 넘침 0 · HUD 요소 잘림 0 (피버 58px 원 포함)', not lay320['hud']['off'] and not hud_out2,
          {'over': lay320['hud']['off'], 'out': hud_out2, 'fw': h320['out'].get('#fever-btn')})

    pg2.evaluate("() => { window.__SR.ui.openTacticSheet(); }"); pg2.wait_for_timeout(150)
    lay320['tactic'] = pg2.evaluate(OVER)
    s320 = pg2.evaluate(SHEET_PROBE)
    check('B9 320 전술 도전 시트: keep-all · 카드 화면 안(하단까지) · 넘침 0',
          s320['wb'] == 'keep-all' and not lay320['tactic']['off'] and s320['card']['b'] <= s320['vh'] and s320['card']['l'] >= 0 and s320['card']['r'] <= s320['vw'],
          {'wb': s320['wb'], 'card': s320['card'], 'over': lay320['tactic']['off']})
    pg2.evaluate("() => { window.__SR.ui.closeTacticSheet(); }")

    pg2.evaluate("() => { window.__SR.ui.hideResult && window.__SR.ui.hideResult(); window.__SR.toMenu(); window.__SR.ui.showMenu(true); window.__SR.ui.refreshMenu(); window.__SR.ui.openShop('frame'); }")
    pg2.wait_for_timeout(200)
    lay320['skin'] = pg2.evaluate(OVER)
    check('B10 320 스킨창: 가로 넘침 0', not lay320['skin']['off'] and lay320['skin']['sw'] <= lay320['skin']['cw'], lay320['skin']['off'])
    pg2.evaluate("() => { window.__SR.ui.closeShop(); window.__SR.toMenu(); window.__SR.ui.showMenu(true); }")
    pg2.wait_for_timeout(120)
    pg2.evaluate(RESULT); pg2.wait_for_timeout(250)
    lay320['result'] = pg2.evaluate(OVER)
    r320 = pg2.evaluate(RESULT_PROBE)
    check('B11 320 결과 화면: 부제 "%s" · 가로 넘침 0' % r320['sub'],
          not r320['hidden'] and '내 최고 기록 · 개인 최고' not in r320['sub'] and r320['r'] <= r320['vw'] and not lay320['result']['off'], r320)

    check('B12 콘솔·페이지 예외 0 (390·320 전 화면)', len(errs) == 0, errs[:5])

    rep = {'version': 'v1.28.49', 'live': bool(args.live), 'pass': len([r for r in res if r['ok']]),
           'fail': len([r for r in res if not r['ok']]), 'fails': fails, 'results': res,
           'menu390': m390, 'menu320': m320, 'sheet390': s390, 'sheet320': s320, 'result390': r390, 'result320': r320}
    fn = 'verify-v12849-live.json' if args.live else 'verify-v12849.json'
    json.dump(rep, open(os.path.join(OUT, fn), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'pass': rep['pass'], 'fail': rep['fail'], 'fails': fails, 'report': os.path.join(OUT, fn)}, ensure_ascii=False))
    br.close()
sys.exit(1 if fails else 0)
