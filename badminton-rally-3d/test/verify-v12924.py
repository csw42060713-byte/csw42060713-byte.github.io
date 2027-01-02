# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.24 — 튜토리얼 전면 재제작 · 전 파츠 가격표 통일 · 6점 인터벌 카메라 가림 수정 검증.

  ① 🎓 튜토리얼 3막: 1막 5구질 실습(서브→클리어→드롭→언더→스매시, 1회 성공 즉시 통과 ✅+차임, 상단 1줄 진행 바,
     코트 위 반투명 스와이프 화살표, 우상단 [건너뛰기] 항상 노출, 옛 손가락 가이드·다중 설명 박스 0)
     → 2막 로비 일반 상자 슬롯 스포트라이트 + 말풍선 → 실제 버튼 1탭 개봉(히어로) → 3막 가방 → 🧩 내 파츠 탭 → 받은 파츠 카드 1탭 장착 → 축하
  ② 💰 전 파츠 가격표 통일: 일반 1,000 / 고급 2,000 / 레어 5,000 / 에픽 10,000 / 레전드 20,000 G (기본 0G 유지) · 오늘의 상점 · SKIN_HOWTO · i18n
  ③ 🚨 6점 인터벌 카메라: 네트(하얀 그물) 앞 내 진영 안으로 제한 — 3개 코트(실내·해변·네온) · 얼굴+물병+수건 선명 · 하단 서브 패널·감정 말풍선 숨김

  실행: python3 test/verify-v12924.py
"""
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
import traceback

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import static_scan_12913 as SC
from PIL import Image
import numpy as np

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
COURT = os.path.join(REPO, 'court-smash')
PORT = 9848
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12924'
os.makedirs(SCR, exist_ok=True)
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = ('/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu')
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12924=%d&test=1' % (PORT, int(time.time()))
VER = '1.29.24'
PREV = '1.29.23'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:120])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1600]), flush=True)


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def sha(p):
    import hashlib
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def HAN(s):
    return any('\uac00' <= ch <= '\ud7a3' for ch in (s or ''))


# ================= Z static =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/main.js', 'js/config.js', 'js/store.js', 'js/audio.js', 'js/i18n.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js'))
i18nmin = read(os.path.join(DIR, 'js/i18n.min.js'))
cssmin = read(os.path.join(DIR, 'css/style.min.css'))
swmin = read(os.path.join(DIR, 'sw.js'))
idxmin = read(os.path.join(DIR, 'index.html'))
court_idx = read(os.path.join(COURT, 'index.html'))
court_sw = read(os.path.join(COURT, 'sw.js'))
court_priv = read(os.path.join(COURT, 'privacy.html'))

z1_files = [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'), os.path.join(SRC, 'privacy.html'),
            os.path.join(COURT, 'index.html'), os.path.join(COURT, 'sw.js'), os.path.join(COURT, 'privacy.html'),
            os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js'), os.path.join(DIR, 'privacy.html')]
z1 = (all(VER in read(p) for p in z1_files)
      and ("const APP_VER = '%s'" % VER) in src['js/main.js'] and ('?v=' + VER) in src['js/main.js']
      and ('?v=' + PREV) not in src['js/main.js'] and PREV not in idxmin and PREV not in appmin and PREV not in i18nmin and PREV not in src['privacy.html']
      and ("const VERSION = '%s'" % VER) in swmin and ("const VERSION = '%s'" % VER) in src['sw.js']
      and "const CACHE_PREFIX = 'court-smash-standalone-';" in swmin
      and src['privacy.html'] == court_priv == read(os.path.join(DIR, 'privacy.html'))
      and ("const APP_VER = '%s'" % PREV) not in src['js/main.js']
      and ':root { --cs-css-ver: v%s; }' % VER in src['css/style.css'] and ('--cs-css-ver: v' + VER) in cssmin)
check('Z1 버전 1.29.24 통일 — APP_VER/package/?v=/sw VERSION/privacy/--cs-css-ver(원본·court-smash·dist 3곳 동일) · dist index/app.min/i18n.min에 1.29.23 잔존 0', z1)

jsfiles = sorted(os.path.join(SRC, 'js', f) for f in os.listdir(os.path.join(SRC, 'js')) if f.endswith('.js'))
sc_c = SC.scan_comments(jsfiles)
sc_s = SC.scan_syntax(jsfiles)
sc_e = SC.scan_esbuild(jsfiles)
sc_u = SC.scan_undeclared(jsfiles)
ok_scan = (len(jsfiles) == 29 and sc_c['comments'] > 5400 and sc_c['hits'] == [] and sc_s == [] and sc_e == [] and sc_u == {})
check('Z2 static_scan_12913 전수 스캔 — js/*.js %d개 · 주석 %d개 흡수 0 · esprima+esbuild 구문 오류 0 · 미선언 식별자 0' % (len(jsfiles), sc_c['comments']),
      ok_scan, {'hits': sc_c['hits'][:4], 'syntax': sc_s[:3], 'esbuild': sc_e[:2], 'undecl': sc_u})

diff_files = []
for root, _dirs, files in os.walk(DIR):
    for f in files:
        p = os.path.join(root, f)
        rel = os.path.relpath(p, DIR)
        cp = os.path.join(COURT, rel)
        if (not os.path.exists(cp)) or sha(p) != sha(cp):
            diff_files.append(rel)
check('Z3 dist → court-smash 완전 동기화 — 배포본 파일 전부 sha256 동일 (불일치 %d)' % len(diff_files), not diff_files, diff_files[:8])

# --- 가격표: PARTS 모든 줄이 등급표와 1:1 인지 ---
cfg = src['js/config.js']
m_tbl = re.search(r'export const PART_PRICE_BY_GRADE = \{([^}]*)\}', cfg)
tbl = {}
if m_tbl:
    for k, v in re.findall(r"(\w+):\s*(\d+)", m_tbl.group(1)):
        tbl[k] = int(v)
blk = cfg[cfg.index('export const PARTS = {'):cfg.index('export const CORE_PARTS')]
prow = re.findall(r"\['([^']+)',\s*'([^']*)',\s*'([^']*)',\s*'([^']*)',\s*(\d+),\s*'([a-z])'\]", blk)
bad_parts = [r for r in prow if int(r[4]) != 0 and int(r[4]) != tbl.get(r[5], -1)]
free_parts = [r[0] + ':' + r[5] for r in prow if int(r[4]) == 0]
bodies = dict(re.findall(r"(\w+):\s*\{ id: '\w+', name: '[^']+', note: '[^']+', price: (\d+)", cfg))
step_ids = re.findall(r"\{ id: '(\w+)', no: (\d+), title: '([^']+)', cue: '([^']+)'", cfg)
z4 = {
    'price_tbl': tbl == {'c': 1000, 'n': 1000, 'a': 2000, 'r': 5000, 'e': 10000, 'l': 20000, 'h': 20000},
    'parts_all_unified': len(prow) == 106 and not bad_parts and len(free_parts) == 6,
    'bodies_unified': bodies.get('power77') == '0' and bodies.get('aero') == '5000' and bodies.get('control') == '5000' and bodies.get('smash') == '10000',
    'daily_shop_1000': 'export const DAILY_SHOP_PART_PRICE = PART_PRICE_BY_GRADE.n;' in src['js/store.js'] and 'DAILY_SHOP_PART_PRICE = 500' not in src['js/store.js'],
    'howto_prices': all(x in cfg for x in ['오늘의 상점(1,000G)', '오늘의 상점(2,000G)', '오늘의 상점(5,000G)', '오늘의 상점(🔑15 · 10,000G)', '오늘의 상점(🔑35 · 20,000G)']) and '오늘의 상점(500G)' not in cfg and '오늘의 상점(500G)' not in src['js/i18n.js'],
    'tut_steps5': [s[0] for s in step_ids] == ['serve', 'clear', 'drop', 'under', 'smash'] and [s[2] for s in step_ids] == ['서브', '클리어', '드롭', '언더', '스매시'],
    'tut_cues': [s[3] for s in step_ids] == ['위로 쓱!', '위로 깊게 쭉!', '앞으로 살살 톡!', '낮은 공, 아래에서 위로!', '높이 뜬 찬스볼, 아래로 팍!'],
    'tut_expect': all(x in cfg for x in ["expect: ['serveLong']", "expect: ['clear']", "expect: ['drop', 'crossDrop', 'net']", "expect: ['under']", "expect: ['smash']"]) and "id: 'move'" not in cfg[cfg.index('export const TUTORIAL_STEPS'):cfg.index('ADMIN_AUTH')],
    'old_guide_gone_html': all(x not in src['index.html'] for x in ['ob-finger', 'ob-guide', 'tut-finger', 'tut-pad', 'tut-tip', 'tut-obtain', 'id="onboard"', 'tut-label', 'tut-hintline', 'tut-swipe']) and all(x not in idxmin for x in ['ob-finger', 'tut-finger', 'tut-pad', 'id="onboard"']),
    'old_guide_gone_js': all(x not in src['js/ui.js'] and x not in src['js/main.js'] for x in ['showObFinger', 'hideObFinger', 'obFingerState', 'onboardCta', 'onboardBagCardTap', '_obFingerRaf']) and 'requestAnimationFrame(loop)' not in src['js/ui.js'],
    'new_guide_dom': all(x in src['index.html'] and x in idxmin for x in ['id="tw-bar"', 'id="tw-prog"', 'id="tw-arrow"', 'id="tw-ok"', 'id="tw-hint"', 'id="tut-skip"']),
    'new_spot_dom': all(x in src['index.html'] and x in idxmin for x in ['id="ob-spot"', 'id="ob-sp-ring"', 'id="ob-sp-bubble"', 'id="ob-sp-text"', 'id="ob-sp-skip"']),
    'skip_always': "sk.classList.remove('hidden')" in src['js/ui.js'] and "if (reason === 'skip' && t.forced)" not in src['js/main.js'] and 'tutorialSkipBlocked' not in src['js/main.js'],
    'skip_marks_done': "save.flags.tutorialSkipped = true;\n    save.flags.tutorialDone = true;" in src['js/main.js'],
    'chime': 'chime(level) {' in src['js/audio.js'] and 'sfx.chime(' in src['js/main.js'] and 'chime(level)' in appmin or 'chime(' in appmin,
    'one_hit_pass': "tutorialClearStep(t, idx, st);" in src['js/main.js'] and 'TUTORIAL_AUTO_PASS_MISS = 3' in src['js/main.js'],
    'interval_cam_guard': 'const NAV = -0.45;' in src['js/main.js'] and 'fov: 46, maxZ: NAV' in src['js/main.js'] and 'G.camOrbit = { a: -0.30, d: 2.65, h: 1.50, lookY: 1.30, fov: 39 }' not in src['js/main.js'],
    'interval_hide_hud': 'ui.showServe(false);\n  G.emoteFxSelf = null;' in src['js/main.js'] and "if (G.restSeq || G.phase === 'setbreak')" in src['js/main.js'],
    'i18n24': 'v1.29.24 DICT 추가' in src['js/i18n.js'] and 'Flick up!' in i18nmin and 'Tap the chest you just got to open it!' in i18nmin and 'Flat # shots' not in i18nmin,
    'version_in_builds': VER in appmin and VER in cssmin and VER in idxmin and VER in swmin,
    'spot_css': '.ob-spot {' in src['css/style.css'] and '.ob-spot{' in cssmin.replace('\n', ''),
    'tut_css': '.tw-arrow {' in src['css/style.css'] and '.tw-bar {' in src['css/style.css'],
}
check('Z4 v1.29.24 소스·산출물 불변식 — 가격표(일반1,000·고급2,000·레어5,000·에픽10,000·레전드20,000 · PARTS 106줄 전수 · 기본 0G 6개 · BODIES) · 오늘의 상점 1,000G · SKIN_HOWTO 정합 · 5구질 단계/문구 · 옛 손가락 가이드 제거 · 새 가이드/스포트라이트 DOM · 건너뛰기 항상 노출 · 차임 · 1회 성공 즉시 통과 · 인터벌 카메라 가드/서브패널·말풍선 숨김 · i18n24 · 빌드 반영',
      all(z4.values()), {k: v for k, v in z4.items() if not v} or {'tbl': tbl, 'step_ids': step_ids})

# ================= 브라우저 =================
SETUP = r"""
() => { const S = window.__SR; try { S.adaptive.pause(); } catch (e) {}
  S.G.pause = false; S.toMenu();
  const save = S.save; save.coins = 6120; save.keys = 40; save.trophy = 350; save.unlockedLeague = 1;
  save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
  save.profile.level = 46; save.chests = save.chests || {}; save.chests.slots = [null, null, null, null];
  save.settings.lang = 'ko'; try { window.I18N.setLang('ko'); } catch (e) {}
  S.ui.refreshMenu(); return true; }
"""

ONB_STATE = r"""
() => { const S = window.__SR; const o = S.onboarding.state(); const t = S.tutorialState(); const q = (id) => document.getElementById(id);
  const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; };
  return { step: o.step, stepNow: o.stepNow, tab: o.tab, bagMainTab: o.bagMainTab, flags: o.flags, newbie: o.newbie, chestSlot: o.chestSlot, pid: o.stepPieceId, gift: o.giftPieceId,
    spot: { vis: o.ui.visible, kind: o.ui.kind, textDom: (q('ob-sp-text') || {}).textContent || '', text: o.ui.text, target: o.ui.target, ring: o.ui.ring, bubble: o.ui.bubble, bubbleCls: o.ui.bubbleCls, skip: o.ui.skip, pe: o.ui.pe, iv: o.ui.iv },
    skipBtn: R(q('ob-sp-skip')), skipHidden: !!(q('ob-sp-skip') && q('ob-sp-skip').classList.contains('hidden')),
    tut: { active: t.active, step: t.step, stepId: t.stepId, forced: !!t.forced, gd: t.guideDom, lastResult: t.lastResult, chime: (S.sfxStat ? S.sfxStat() : null) },
    docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    old: { finger: !!q('ob-finger'), guide: !!q('ob-guide'), onboard: !!q('onboard'), tutFinger: !!q('tut-finger'), tutPad: !!q('tut-pad'), tutTip: !!q('tut-tip'), tutObtain: !!q('tut-obtain'), tutLabel: !!q('tut-label') } }; }
"""

GUIDE_STATE = r"""
() => { const S = window.__SR; const t = S.tutorialState(); const q = (id) => document.getElementById(id);
  const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; };
  const bar = q('tw-bar');
  return { active: t.active, step: t.step, stepId: t.stepId, stepIdNow: (S.tutorialDef()[t.step] || {}).id, gd: t.guideDom, bar: R(bar), skip: R(q('tut-skip')), arrow: R(q('tw-arrow')),
    barOver: bar ? bar.scrollWidth - bar.clientWidth : -1, cueOver: (() => { const c = q('tut-kicker'); return c ? c.scrollWidth - c.clientWidth : -1; })(),
    docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth, w: innerWidth, h: innerHeight,
    arrowBg: (() => { const a = q('tw-arrow'); if (!a) return null; const cs = getComputedStyle(a); return { opacity: cs.opacity, transform: cs.transform, anim: (() => { const d = a.querySelector('.tw-dot'); return d ? getComputedStyle(d).animationName : ''; })() }; })() }; }
"""


def mk(br, w, h, tag, errs, dpr=2):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dpr)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(400)
    try:
        pg.evaluate("() => { try { window.__SR.adaptive.pause(); } catch (e) {} }")
    except Exception:
        pass
    return ctx, pg


def swipe(pg, x0, y0, dx, dy, ms, steps=5):
    pg.mouse.move(x0, y0)
    pg.mouse.down()
    for i in range(1, steps + 1):
        pg.mouse.move(x0 + dx * i / steps, y0 + dy * i / steps)
        pg.wait_for_timeout(max(1, int(ms / steps)))
    pg.mouse.up()


def clean(pg):
    pg.evaluate("() => { const S = window.__SR; S.ui.hint(''); S.ui.callout('', '', 10); S.render(); }")


def advance_to(pg, cond):
    return pg.evaluate("""(cond) => { const S = window.__SR; const f = new Function('S', 'G', 'P', 'sh', 'return (' + cond + ')');
        for (let k = 0; k < 700; k++) { const G = S.G, P = S.P, sh = S.G.sh; if (f(S, G, P, sh)) return { k, y: +sh.y.toFixed(2), z: +sh.z.toFixed(2), vy: +sh.vy.toFixed(2) }; S.tick(1 / 60); } return null; }""", cond)


def after_swipe(pg, wait_next=True):
    return pg.evaluate("""(wn) => { const S = window.__SR; let t = S.tutorialState(); for (let k = 0; k < 90 && t.active && t.lastResult == null; k++) { S.tick(1 / 60); t = S.tutorialState(); }
        const r = t.lastResult; if (wn) { for (let k = 0; k < 80; k++) { S.tick(1 / 60); t = S.tutorialState(); if (!t.active || (t.lastResult == null && !t.busy && t.step !== undefined && r && t.step > (S.tutorialDef().findIndex((d) => d.id === r.step)))) break; } t = S.tutorialState(); }
        return { result: r, step: t.active ? t.step : null, stepId: t.active ? t.stepId : null, active: t.active, gd: t.active ? t.guideDom : null, chime: S.sfxStat ? S.sfxStat().chime : null, hitInfo: S.G.lastShotInfo || null }; }""", wait_next)


errors = []
meas = {}

try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                               args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])

        # ============================================================
        # A: 390 · 1막 5구질 실전 스와이프 완주 → 2막 상자 → 3막 가방 장착 (실제 제스처·탭)
        # ============================================================
        a_bad = []
        ctx, pg = mk(br, 390, 844, 'A', errors)
        pre = pg.evaluate("() => { const S = window.__SR; return { coins: S.save.coins, keys: S.save.keys, n: (S.save.gradeShards || {}).n || 0 }; }")
        meas['a_pre'] = pre
        pg.evaluate("() => { const S = window.__SR; S.onboarding.force(); S.ui.hint(''); S.ui.callout('', '', 10); }")
        pg.wait_for_timeout(350)
        clean(pg)
        g0 = pg.evaluate(GUIDE_STATE)
        o0 = pg.evaluate(ONB_STATE)
        gs = {'serve': g0}
        meas['act1_serve'] = {'guide': g0, 'old': o0['old']}
        # 옛 가이드 흔적 0 · 새 가이드 구성
        if any(o0['old'].values()):
            a_bad.append({'why': 'old-guide-dom', 'old': o0['old']})
        gd = g0['gd']
        if not (g0['active'] and g0['step'] == 0 and g0['stepId'] == 'serve' and gd and not gd['hidden'] and gd['no'] == '1/5' and gd['title'] == '서브' and gd['cue'] == '위로 쓱!' and gd['skip'] and gd['prog'] == 'cxxxx' and gd['dir'] == 'up' and not gd['strong'] and not gd['oldFinger'] and not gd['oldTip'] and not gd['oldPad'] and not gd['oldLabel']):
            a_bad.append({'why': 'serve-guide', 'gd': gd})
        if not (0.2 <= gd['arrowOp'] <= 0.5 and g0['arrowBg'] and g0['arrowBg']['anim'] == 'twDotUp' and g0['arrow'] and g0['arrow'][0] >= 0 and g0['arrow'][2] <= 390):
            a_bad.append({'why': 'arrow', 'gd': gd, 'bg': g0['arrowBg'], 'rect': g0['arrow']})
        if not (g0['bar'][0] >= 0 and g0['skip'][2] <= 390 and g0['bar'][2] <= g0['skip'][0] and g0['barOver'] <= 0 and g0['cueOver'] <= 0 and g0['docOver'] == 0):
            a_bad.append({'why': 'bar-layout', 'bar': g0['bar'], 'skip': g0['skip']})
        pg.screenshot(path=os.path.join(OUT, 'v12924-tut-1-serve-390.png'))

        # ---- 1/5 서브: 실제 위로 스와이프 ----
        ch0 = pg.evaluate("() => window.__SR.sfxStat ? window.__SR.sfxStat().chime : null")
        swipe(pg, 195, 560, 0, -260, 110, 6)
        r1 = pg.evaluate("""() => { const S = window.__SR; let out = { last: null, okShown: false, chime: null }; for (let k = 0; k < 120 && out.last == null; k++) { S.tick(1 / 60); const t = S.tutorialState(); out.last = t.lastResult; out.okShown = out.okShown || (t.guideDom && t.guideDom.okShown); } out.chime = S.sfxStat ? S.sfxStat().chime : null; for (let k = 0; k < 80; k++) { S.tick(1 / 60); if (S.tutorialState().step === 1) break; } out.step = S.tutorialState().step; out.stepId = S.tutorialState().stepId; return out; }""")
        meas['serve'] = r1
        if not (r1['last'] and r1['last'].get('ok') and r1['last'].get('type') == 'serveLong' and r1['okShown'] and r1['chime'] and (ch0 is None or r1['chime'] > ch0) and r1['step'] == 1):
            a_bad.append({'why': 'serve-swipe', 'r': r1, 'ch0': ch0})

        # ---- 2/5 클리어 (강한 위 스와이프) ----
        clean(pg)
        gs['clear'] = pg.evaluate(GUIDE_STATE)
        meas['clear_guide'] = gs['clear']
        if not (gs['clear']['stepId'] == 'clear' and gs['clear']['gd']['no'] == '2/5' and gs['clear']['gd']['prog'] == 'dcxxx' and gs['clear']['gd']['strong'] and gs['clear']['gd']['title'] == '클리어' and gs['clear']['gd']['cue'] == '위로 깊게 쭉!'):
            a_bad.append({'why': 'clear-guide', 'g': gs['clear']})
        at = advance_to(pg, "sh.y < 2.0 && sh.vy < 0 && !sh.landed && G.phase === 'rally'")
        swipe(pg, 195, 560, 0, -280, 80, 4)
        r2 = after_swipe(pg)
        meas['clear'] = {'at': at, 'r': r2}
        if not (at and r2['result'] and r2['result'].get('ok') and r2['result'].get('type') == 'clear' and r2['step'] == 2 and r2['stepId'] == 'drop' and r2['gd'] and r2['gd']['prog'] == 'ddcxx' and r2['gd']['title'] == '드롭' and r2['gd']['no'] == '3/5' and not r2['gd']['strong']):
            a_bad.append({'why': 'clear', 'r': r2, 'at': at})

        # ---- 3/5 드롭 (살살 위 스와이프) ----
        clean(pg)
        gs['drop_guide'] = pg.evaluate(GUIDE_STATE)
        at = advance_to(pg, "sh.y < 1.9 && sh.vy < 0 && !sh.landed")
        clean(pg)
        pg.screenshot(path=os.path.join(OUT, 'v12924-tut-3-drop-390.png'))
        swipe(pg, 195, 560, 0, -120, 220, 6)
        r3 = after_swipe(pg)
        meas['drop'] = {'at': at, 'r': r3}
        if not (at and r3['result'] and r3['result'].get('ok') and r3['result'].get('type') in ('drop', 'crossDrop', 'net') and r3['step'] == 3 and r3['stepId'] == 'under' and r3['gd'] and r3['gd']['prog'] == 'dddcx' and r3['gd']['title'] == '언더' and r3['gd']['strong'] and r3['gd']['no'] == '4/5'):
            a_bad.append({'why': 'drop', 'r': r3, 'at': at})
        gs['drop'] = r3['gd']

        # ---- 4/5 언더 (낮은 공을 앞에서 아래→위 강하게) ----
        clean(pg)
        gs['under_guide'] = pg.evaluate(GUIDE_STATE)
        at = advance_to(pg, "sh.y < 1.0 && sh.vy < 0 && !sh.landed")
        swipe(pg, 195, 600, 0, -300, 80, 4)
        r4 = after_swipe(pg)
        meas['under'] = {'at': at, 'r': r4}
        if not (at and r4['result'] and r4['result'].get('ok') and r4['result'].get('type') == 'under' and r4['step'] == 4 and r4['stepId'] == 'smash' and r4['gd'] and r4['gd']['prog'] == 'ddddc' and r4['gd']['title'] == '스매시' and r4['gd']['dir'] == 'down' and r4['gd']['strong'] and r4['gd']['no'] == '5/5'):
            a_bad.append({'why': 'under', 'r': r4, 'at': at})
        gs['under'] = r4['gd']

        # ---- 5/5 스매시 (높은 공을 아래로 강하게) ----
        clean(pg)
        at = advance_to(pg, "sh.y < 2.3 && sh.vy < 0 && !sh.landed")
        clean(pg)
        pg.screenshot(path=os.path.join(OUT, 'v12924-tut-5-smash-390.png'))
        swipe(pg, 195, 400, 0, 300, 80, 4)
        r5 = after_swipe(pg, wait_next=False)
        meas['smash'] = {'at': at, 'r': r5}
        if not (at and r5['result'] and r5['result'].get('ok') and r5['result'].get('type') == 'smash' and r5['hitInfo'] and r5['hitInfo'].get('contactY', 0) >= 1.5 and r5['gd'] and r5['gd']['prog'] == 'ddddc' and r5['gd']['dir'] == 'down'):
            a_bad.append({'why': 'smash', 'r': r5, 'at': at})
        # 5/5 성공 뒤 → 완료 처리(보상 + 2막)
        pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 90 && S.tutorialState().active; k++) S.tick(1 / 60); }")
        pg.wait_for_timeout(380)
        clean(pg)
        o1 = pg.evaluate(ONB_STATE)
        meas['after_tut'] = o1
        fl = o1['flags']
        if not (o1['step'] == 'chest' and o1['tut']['active'] is False and fl['tutorialDone'] and not fl['done']):
            a_bad.append({'why': 'after-tut', 'step': o1['step'], 'flags': fl})
        # 2막: 상자 슬롯만 스포트라이트 + 말풍선
        sp = o1['spot']
        if not (sp['vis'] and sp['kind'] == 'chest' and sp['textDom'] == '방금 받은 상자를 눌러 열어 보세요!' and sp['text'] == '방금 받은 상자를 눌러 열어 보세요!' and sp['skip'] and sp['pe'] == 'none' and sp['iv'] and sp['target'] and sp['ring'] and o1['skipBtn'] and o1['skipBtn'][2] <= 390 and o1['skipBtn'][1] >= 0):
            a_bad.append({'why': 'chest-spot', 'sp': sp, 'skip': o1['skipBtn']})
        # 스포트라이트가 실제 상자 슬롯과 일치하고 그 상자가 일반(wood) 상자
        slot_ok = pg.evaluate("""() => { const S = window.__SR; const o = S.onboarding.state(); const el = document.querySelector('#chest-row .chest-slot[data-slot="' + o.chestSlot + '"]'); if (!el) return { ok: false }; const b = el.getBoundingClientRect(); const sl = S.chests ? null : null; return { ok: true, slot: o.chestSlot, rect: [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)], cls: el.className, coins: S.save.coins, keys: S.save.keys, shards: (S.save.gradeShards || {}).n || 0, chest: (S.save.chests.slots[o.chestSlot] || {}).type }; }""")
        tgt = sp['target']
        rg = sp['ring']
        if not (slot_ok['ok'] and slot_ok['chest'] == 'wood' and abs(tgt[0] - slot_ok['rect'][0]) <= 1 and abs(tgt[1] - slot_ok['rect'][1]) <= 1 and abs(tgt[2] - slot_ok['rect'][2]) <= 1 and abs(tgt[3] - slot_ok['rect'][3]) <= 1
                and rg and abs(rg[0] - (tgt[0] - 8)) <= 1 and abs(rg[2] - (tgt[2] + 8)) <= 1
                and slot_ok['coins'] == pre['coins'] + 150 and slot_ok['shards'] == pre['n'] + 8 and slot_ok['keys'] == pre['keys'] + 1):
            a_bad.append({'why': 'chest-slot', 'so': slot_ok, 'tgt': tgt, 'ring': rg, 'pre': pre})
        # 말풍선은 타깃 위 · 화면 안 · 타깃을 가리지 않음
        bub = sp['bubble']
        if not (bub and 'above' in sp['bubbleCls'] and bub[1] >= 0 and bub[0] >= 0 and bub[2] <= 390 and bub[3] <= tgt[1] + 2):
            a_bad.append({'why': 'chest-bubble', 'bub': bub, 'cls': sp['bubbleCls'], 'tgt': tgt})
        if o1['docOver'] != 0:
            a_bad.append({'why': 'chest-overflow', 'd': o1['docOver']})
        pg.screenshot(path=os.path.join(OUT, 'v12924-tut-6-open-chest-390.png'))

        # ---- 2막: 실제 상자 버튼 1탭 → 바로 개봉(확인 모달 없이) + 히어로 ----
        pg.click('#chest-row .chest-slot[data-slot="%d"]' % slot_ok['slot'])
        pg.wait_for_timeout(450)
        o2 = pg.evaluate(ONB_STATE)
        cs = pg.evaluate("() => { const S = window.__SR; const s = S.ui.chestState(); return { stage: s.stage, summary: s.summaryVisible, loot: s.lootHero, confirm: !!document.querySelector('#chest-confirm:not(.hidden)'), open: !document.getElementById('chestopen').classList.contains('hidden'), keys: S.save.keys, gift: S.onboarding.state().giftPieceId, pid: S.onboarding.state().stepPieceId, pieceOwned: S.onboarding.state().giftPieceId ? S.pieces.ownedOf(S.onboarding.state().giftPieceId) : false }; }")
        meas['chest_open'] = {'o2': o2, 'cs': cs}
        if not (o2['step'] == 'opening' and not o2['spot']['vis'] and cs['open'] and not cs['confirm'] and cs['stage'] >= 1 and cs['keys'] == 0 and cs['gift'] and cs['pieceOwned'] and cs['gift'] == cs['pid']):
            a_bad.append({'why': 'chest-open', 'o2': o2['step'], 'cs': cs})
        # 개봉 연출 탭 → 요약 히어로(기존 v1.29.23 연출 유지)
        hero = None
        for i in range(24):
            st = pg.evaluate("() => { const ui = window.__SR.ui; const s = ui.chestState(); if (!s.summaryVisible) { if (s.stage === 1 || s.stage === 2) ui.chestTap(); else if (s.stage === 3) ui.chestTap(); } return s; }")
            pg.wait_for_timeout(360)
            if st.get('summaryVisible'):
                hero = st
                break
        pg.wait_for_timeout(700)
        hero2 = pg.evaluate("""() => { const S = window.__SR; const s = S.ui.chestState(); const q = (x) => document.querySelector(x); const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; };
          const st = R(q('#co-stage')); const h = R(q('#co-loothero')); const lh = s.lootHero || {};
          const art = q('#co-artwrap'); return { summary: s.summaryVisible, summaryMode: s.summaryMode, loot: lh, stage: st, hero: h, artOp: art ? getComputedStyle(art).opacity : null, ok: R(q('#chest-ok')) }; }""")
        meas['chest_hero'] = hero2
        hc = ((hero2['hero'][0] + hero2['hero'][2]) / 2) if hero2['hero'] else -1
        sc = ((hero2['stage'][0] + hero2['stage'][2]) / 2) if hero2['stage'] else -2
        if not (hero2['summary'] and hero2['summaryMode'] and hero2['artOp'] == '0' and hero2['hero'] and abs(hc - sc) <= 2.0 and hero2['ok']):
            a_bad.append({'why': 'chest-hero', 'h': hero2})
        pg.screenshot(path=os.path.join(SCR, 'v12924-chest-summary-390.png'))
        # [확인] 탭 → 3막 가방 스포트라이트
        pg.click('#chest-ok')
        pg.wait_for_timeout(500)
        clean(pg)
        o3 = pg.evaluate(ONB_STATE)
        meas['act3_bag'] = o3
        bgt = pg.evaluate("() => { const b = document.getElementById('bag-tab').getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; }")
        sp3 = o3['spot']
        if not (o3['step'] == 'bag' and sp3['vis'] and sp3['kind'] == 'bag' and sp3['textDom'] == '🎒 가방에서 받은 파츠를 장착해 보세요!' and sp3['skip'] and sp3['target'] and abs(sp3['target'][0] - bgt[0]) <= 1 and abs(sp3['target'][1] - bgt[1]) <= 1 and abs(sp3['target'][2] - bgt[2]) <= 1 and abs(sp3['target'][3] - bgt[3]) <= 1 and abs(sp3['ring'][0] - (bgt[0] - 8)) <= 1 and 'above' in sp3['bubbleCls'] and sp3['bubble'][3] <= sp3['target'][1] + 2 and sp3['bubble'][1] >= 0 and sp3['bubble'][2] <= 390):
            a_bad.append({'why': 'bag-spot', 'step': o3['step'], 'sp': sp3, 'bgt': bgt})
        pg.screenshot(path=os.path.join(SCR, 'v12924-tut-8-bag-spot-390.png'))

        # ---- 3막: 가방 버튼 탭 → 🧩 내 파츠 탭 하이라이트 ----
        pg.click('#bag-tab')
        pg.wait_for_timeout(550)
        clean(pg)
        o4 = pg.evaluate(ONB_STATE)
        pt = pg.evaluate("() => { const b = document.querySelector('.bag-main-tabs .bmt[data-bagmain=\"parts\"]').getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; }")
        sp4 = o4['spot']
        if not (o4['step'] == 'bag-parts' and o4['tab'] == 'bag' and sp4['vis'] and sp4['kind'] == 'parts' and sp4['textDom'] == '🧩 내 파츠 탭을 눌러요!' and sp4['skip'] and sp4['target'] and abs(sp4['target'][0] - pt[0]) <= 1 and abs(sp4['target'][1] - pt[1]) <= 1 and abs(sp4['target'][2] - pt[2]) <= 1 and abs(sp4['target'][3] - pt[3]) <= 1 and abs(sp4['ring'][0] - (pt[0] - 5)) <= 1 and sp4['bubble'][0] >= 0 and sp4['bubble'][2] <= 390):
            a_bad.append({'why': 'parts-tab-spot', 'step': o4['step'], 'tab': o4['tab'], 'sp': sp4, 'pt': pt})
        pg.screenshot(path=os.path.join(SCR, 'v12924-tut-9-parts-tab-390.png'))

        # ---- 🧩 내 파츠 탭 탭 → 받은 파츠 카드 하이라이트 → 1탭 장착 ----
        pg.click('.bag-main-tabs .bmt[data-bagmain="parts"]')
        pg.wait_for_timeout(1000)
        clean(pg)
        o5 = pg.evaluate(ONB_STATE)
        cd = pg.evaluate("""() => { const S = window.__SR; const p = S.onboarding.state().stepPieceId; const el = document.querySelector('.bpc-card[data-ob-gift="1"]'); if (!el) return { ok: false, p }; const b = el.getBoundingClientRect(); return { ok: true, pid: el.dataset.partsequip, part: el.dataset.part, rect: [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)], inView: b.top >= 0 && b.bottom <= innerHeight, eq: el.dataset.eq, first: el === document.querySelector('.bpc-card'), n: document.querySelectorAll('.bpc-card').length }; }""")
        sp5 = o5['spot']
        if not (o5['step'] == 'bag-card' and o5['bagMainTab'] == 'parts' and cd['ok'] and cd['pid'] == o5['pid'] and cd['inView'] and cd['first'] and sp5['vis'] and sp5['kind'] == 'card' and sp5['textDom'] == '👆 받은 파츠를 눌러 바로 장착!' and sp5['skip'] and sp5['target'] and abs(sp5['target'][0] - cd['rect'][0]) <= 1 and abs(sp5['target'][1] - cd['rect'][1]) <= 1 and abs(sp5['target'][2] - cd['rect'][2]) <= 1 and abs(sp5['target'][3] - cd['rect'][3]) <= 1 and abs(sp5['ring'][0] - (cd['rect'][0] - 6)) <= 1 and sp5['bubble'][2] <= 390 and sp5['bubble'][1] >= 0):
            a_bad.append({'why': 'card-spot', 'step': o5['step'], 'cd': cd, 'sp': sp5})
        if o5['docOver'] != 0:
            a_bad.append({'why': 'card-overflow', 'd': o5['docOver']})
        pg.screenshot(path=os.path.join(OUT, 'v12924-tut-7-equip-bag-390.png'))
        pid = o5['pid']
        part = cd.get('part')
        pg.click('.bpc-card[data-ob-gift="1"]')
        pg.wait_for_timeout(500)
        o6 = pg.evaluate(ONB_STATE)
        eq = pg.evaluate("(a) => { const S = window.__SR; return { eqPart: S.save.skins.equippedParts[a.part] || '', pid: a.pid, toast: (document.querySelector('.toast') || {}).textContent || '', guideEnded: S.tutorialState().active === false }; }", {'part': part, 'pid': pid})
        meas['equip'] = {'o6': o6, 'eq': eq}
        if not (o6['step'] is None and o6['flags']['done'] and o6['flags']['tutorialDone'] and not o6['spot']['vis'] and eq['eqPart'] == pid and eq['toast'] == '🎉 준비 완료! 이제 D조 매치에 도전해 보세요!' and o6['tab'] == 'play'):
            a_bad.append({'why': 'equip-done', 'o6': o6, 'eq': eq})
        pg.screenshot(path=os.path.join(SCR, 'v12924-tut-10-done-390.png'))

        # 새로고침 후 0건 재등장
        pg.reload(wait_until='commit')
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(1500)
        o7 = pg.evaluate(ONB_STATE)
        meas['reload'] = o7
        if not (o7['step'] is None and o7['newbie'] is False and not o7['tut']['active'] and not o7['spot']['vis'] and o7['flags']['done'] and o7['flags']['tutorialDone']):
            a_bad.append({'why': 'reload', 'o7': o7})
        ctx.close()
        check('A 390 튜토리얼 3막 실전 완주 — ① 1막 5구질 실제 스와이프: 서브(serveLong) · 클리어(clear) · 드롭(drop) · 언더(under) · 스매시(smash, contactY %.2f) 모두 1회 성공 즉시 통과 ✅·차임(증가)·진행 바 cxxxx→ddddc · 상단 1줄 바/우상단 건너뛰기 겹침 0 · 코트 위 반투명 화살표(방향·세기·점 애니 twDotUp) · 옛 손가락/설명 박스 DOM 0  ② 2막 로비 일반 상자 슬롯만 스포트라이트+말풍선(위치 == 슬롯 ±2px·화면 안) → 실제 1탭에 확인 모달 없이 개봉·키 1→0·파츠 확정 지급 → 히어로 정중앙(±2px)·상자 opacity 0  ③ 3막 가방 → 내 파츠 탭 → 받은 파츠 카드(맨 앞·화면 안) 1탭 장착 → 축하 토스트 · 자유 플레이 전환 · 새로고침 후 0건 재등장'
              % (meas.get('smash', {}).get('r', {}).get('hitInfo', {}).get('contactY') or 0),
              not a_bad, a_bad[:6])

        # ============================================================
        # B: 320×568 — 가이드 바·말풍선 레이아웃 (넘침 0) + API 로 3막 흐름 확인
        # ============================================================
        b_bad = []
        ctx, pg = mk(br, 320, 568, 'B', errors)
        pg.evaluate("() => { const S = window.__SR; S.onboarding.force(); S.ui.hint(''); S.ui.callout('', '', 10); }")
        pg.wait_for_timeout(350)
        clean(pg)
        g320 = pg.evaluate(GUIDE_STATE)
        meas['b320'] = {'serve': g320}
        if not (g320['active'] and g320['stepId'] == 'serve' and g320['gd']['skip'] and g320['bar'][0] >= 0 and g320['skip'][2] <= 320 and g320['bar'][2] <= g320['skip'][0] and g320['barOver'] <= 0 and g320['cueOver'] <= 0 and g320['docOver'] == 0 and g320['arrow'][0] >= 0 and g320['arrow'][2] <= 320 and g320['arrow'][1] >= 0 and g320['arrow'][3] <= 568):
            b_bad.append({'why': 'guide-320', 'g': g320})
        pg.screenshot(path=os.path.join(SCR, 'v12924-320-serve.png'))
        # 각 단계 진행 바/문구 320 확인
        for i in range(5):
            pg.evaluate("(i) => { window.__SR.tutorialStep(i); }", i)
            pg.wait_for_timeout(140)
            gi = pg.evaluate(GUIDE_STATE)
            meas['b320']['s%d' % i] = gi
            if not (gi['gd']['no'] == '%d/5' % (i + 1) and gi['barOver'] <= 0 and gi['cueOver'] <= 0 and gi['bar'][2] <= gi['skip'][0] and gi['skip'][2] <= 320 and gi['arrow'][2] <= 320):
                b_bad.append({'why': 'step-320', 'i': i, 'g': gi})
                break
        # 2막/3막 스포트라이트 320 (API로 빠르게)
        pg.evaluate("() => { const S = window.__SR; S.tutorialFinish(); }")
        pg.wait_for_timeout(600)
        clean(pg)
        o = pg.evaluate(ONB_STATE)
        meas['b320']['chest'] = o
        if not (o['step'] == 'chest' and o['spot']['vis'] and o['spot']['skip'] and o['skipBtn'][2] <= 320 and o['spot']['bubble'] and o['spot']['bubble'][0] >= 0 and o['spot']['bubble'][2] <= 320 and o['docOver'] == 0):
            b_bad.append({'why': 'chest-320', 'o': o})
        pg.screenshot(path=os.path.join(SCR, 'v12924-320-chest-spot.png'))
        # 320에서도 실제 슬롯 탭으로 개봉
        pg.click('#chest-row .chest-slot[data-slot="%d"]' % o['chestSlot'])
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        pg.wait_for_timeout(450)
        clean(pg)
        o2 = pg.evaluate(ONB_STATE)
        meas['b320']['bag'] = o2
        if not (o2['step'] == 'bag' and o2['spot']['vis'] and o2['spot']['bubble'] and o2['spot']['bubble'][0] >= 0 and o2['spot']['bubble'][2] <= 320 and o2['spot']['target'][2] <= 320):
            b_bad.append({'why': 'bag-320', 'o': o2})
        pg.click('#bag-tab')
        pg.wait_for_timeout(500)
        clean(pg)
        o3 = pg.evaluate(ONB_STATE)
        meas['b320']['parts'] = o3
        if not (o3['step'] == 'bag-parts' and o3['spot']['vis'] and o3['spot']['bubble'] and o3['spot']['bubble'][2] <= 320 and o3['spot']['target'][2] <= 320):
            b_bad.append({'why': 'parts-320', 'o': o3})
        pg.click('.bag-main-tabs .bmt[data-bagmain="parts"]')
        pg.wait_for_timeout(1000)
        clean(pg)
        o4 = pg.evaluate(ONB_STATE)
        meas['b320']['card'] = o4
        if not (o4['step'] == 'bag-card' and o4['spot']['vis'] and o4['spot']['bubble'] and o4['spot']['bubble'][0] >= 0 and o4['spot']['bubble'][2] <= 320 and o4['docOver'] == 0 and o4['spot']['target'][0] >= 0 and o4['spot']['target'][2] <= 320):
            b_bad.append({'why': 'card-320', 'o': o4})
        pg.screenshot(path=os.path.join(SCR, 'v12924-320-card-spot.png'))
        ctx.close()
        check('B 320×568 레이아웃 — 1막: 5단계 모두 진행 바·건너뛰기 겹침 0(cue 말줄임 없음)·화살표 화면 안·가로 넘침 0 / 2막·3막: 스포트라이트 링·말풍선·건너뛰기 버튼 전부 화면 안(넘침 0) · 실제 슬롯/가방/탭 탭으로 진행',
              not b_bad, b_bad[:6])

        # ============================================================
        # C: 건너뛰기(1막/2막) · 완료 저장 · 재실행 · 막힘 방지(3회) · 한 줄 힌트
        # ============================================================
        c_bad = []
        # C1: 1막에서 건너뛰기 → tutorialDone+onboardDone 저장 · 새로고침 후 0건
        ctx, pg = mk(br, 390, 844, 'C1', errors)
        pg.evaluate("() => { window.__SR.onboarding.force(); }")
        pg.wait_for_timeout(300)
        c_skip0 = pg.evaluate("() => { const S = window.__SR; const g = S.tutorialState().guideDom; return { skip: g && g.skip, forced: S.tutorialState().forced }; }")
        pg.click('#tut-skip')
        pg.wait_for_timeout(450)
        c1 = pg.evaluate("() => { const S = window.__SR; const o = S.onboarding.state(); return { step: o.step, flags: o.flags, tut: S.tutorialState().active, phase: S.G.phase, toast: (document.querySelector('.toast') || {}).textContent || '' }; }")
        meas['c1'] = {'pre': c_skip0, 'post': c1}
        if not (c_skip0['skip'] and c_skip0['forced'] and c1['step'] is None and c1['flags'] == {'done': True, 'tutorialDone': True, 'skipped': True} and c1['tut'] is False and c1['toast'] == '튜토리얼을 건너뛰었어요 — 로비에서 자유롭게 플레이해요!'):
            c_bad.append({'why': 'skip-act1', 'p': c_skip0, 'c': c1})
        pg.reload(wait_until='commit')
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(1500)
        c2 = pg.evaluate("() => { const S = window.__SR; const o = S.onboarding.state(); return { step: o.step, newbie: o.newbie, flags: o.flags, tut: S.tutorialState().active, spot: o.ui.visible }; }")
        meas['c2'] = c2
        if not (c2['step'] is None and c2['newbie'] is False and c2['tut'] is False and c2['spot'] is False and c2['flags']['tutorialDone']):
            c_bad.append({'why': 'skip-reload', 'c': c2})
        ctx.close()

        # C2: 2막에서 건너뛰기 · 재실행 튜토리얼(5구질 완료 모달) · 3회 빗나감 자동 통과 · 한 줄 힌트
        ctx, pg = mk(br, 390, 844, 'C2', errors)
        pg.evaluate("() => { window.__SR.onboarding.force(); }")
        pg.wait_for_timeout(300)
        # 한 줄 힌트: 클리어 단계에서 살살(드롭) → 힌트 표시
        pg.evaluate("() => { window.__SR.tutorialStep(1); }")
        pg.wait_for_timeout(120)
        # 발사 대기 후 tutorialHitKey('drop') 로 오구질 1회
        pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 200; k++) { S.tick(1 / 60); } S.tutorialHitKey('drop'); }")
        pg.wait_for_timeout(60)
        hint = pg.evaluate("() => { const S = window.__SR; const t = S.tutorialState(); return { gd: t.guideDom, last: t.lastResult, hint: t.lastHint }; }")
        meas['c_hint'] = hint
        if not (hint['last'] and hint['last'].get('ok') is False and hint['gd']['hintShown'] and hint['gd']['hint'] == '조금 더 세게, 길게!'):
            c_bad.append({'why': 'hint', 'h': hint})
        # 3회째 빗나감 → 자동으로 다음 단계
        pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 70; k++) S.tick(1 / 60); }")
        pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 200; k++) S.tick(1 / 60); S.tutorialHitKey('drop'); }")
        pg.wait_for_timeout(50)
        pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 70; k++) S.tick(1 / 60); }")
        pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 200; k++) S.tick(1 / 60); S.tutorialHitKey('drop'); }")
        m3 = pg.evaluate("() => { const S = window.__SR; const t0 = S.tutorialState(); for (let k = 0; k < 90; k++) S.tick(1 / 60); const t = S.tutorialState(); return { missResult: t.lastResult, step: t.step, stepId: t.stepId, next: (S.tutorialDef()[t.step] || {}).id }; }")
        meas['c_auto'] = m3
        if not (m3['step'] == 2 and m3['next'] == 'drop'):
            c_bad.append({'why': 'autopass', 'm': m3})
        # 완료(API) → 2막 → 2막 건너뛰기
        pg.evaluate("() => { window.__SR.tutorialFinish(); }")
        pg.wait_for_timeout(550)
        o = pg.evaluate(ONB_STATE)
        if not (o['step'] == 'chest' and o['spot']['vis'] and o['spot']['skip'] and not o['skipHidden']):
            c_bad.append({'why': 'act2-pre', 'o': o})
        pg.click('#ob-sp-skip')
        pg.wait_for_timeout(400)
        c3 = pg.evaluate("() => { const S = window.__SR; const o = S.onboarding.state(); return { step: o.step, flags: o.flags, spot: o.ui.visible }; }")
        meas['c3'] = c3
        if not (c3['step'] is None and c3['flags']['done'] and c3['flags']['tutorialDone'] and c3['spot'] is False):
            c_bad.append({'why': 'skip-act2', 'c': c3})
        # 재실행(설정·로비 배너 경로) — 5구질 · 강제 아님 · 건너뛰기 노출
        pg.evaluate("() => { window.__SR.tutorialStart('menu'); }")
        pg.wait_for_timeout(300)
        tr = pg.evaluate("() => { const S = window.__SR; const t = S.tutorialState(); return { active: t.active, stepId: t.stepId, forced: t.forced, skip: t.guideDom.skip, total: t.total }; }")
        pg.evaluate("() => { window.__SR.tutorialFinish(); }")
        pg.wait_for_timeout(250)
        td = pg.evaluate("() => { const S = window.__SR; const t = S.tutorialState(); return { active: t.active, doneTut: t.doneTut, text: t.doneText.replace(/\\s+/g, ' ').slice(0, 140) }; }")
        meas['c_replay'] = {'tr': tr, 'td': td}
        if not (tr['active'] and tr['stepId'] == 'serve' and tr['forced'] is False and tr['skip'] and tr['total'] == 5 and td['doneTut'] and '5단계 다시 완주 성공' in td['text'] and '완료 보상은 이미 받은 튜토리얼' in td['text']):
            c_bad.append({'why': 'replay', 'tr': tr, 'td': td})
        pg.click('#tutend-ok')
        pg.wait_for_timeout(250)
        tr2 = pg.evaluate("() => { const S = window.__SR; return { phase: S.G.phase, active: S.tutorialState().active, tutEnd: S.tutorialState().doneTut }; }")
        if not (tr2['active'] is False and tr2['tutEnd'] is False and tr2['phase'] == 'menu'):
            c_bad.append({'why': 'replay-ok', 'r': tr2})
        ctx.close()
        check('C 건너뛰기·저장·재실행 — 1막 [건너뛰기] 항상 노출(forced 에서도) → tutorialDone+onboardDone+skipped 저장·자유 플레이·새로고침 후 0건 / 오구질 1회에 한 줄 힌트("조금 더 세게, 길게!") · 3회 연속 빗나가면 막히지 않고 다음 구질로 / 2막 [건너뛰기] → 온보딩 종료 / 재실행 튜토리얼은 5구질·건너뛰기 노출·완료 모달(5단계 다시 완주) → 확인 → 로비',
              not c_bad, c_bad[:6])

        # ============================================================
        # D: 💰 전 파츠 가격표 통일 — 표·오늘의 상점·상점 UI/3D 미리보기·SKIN_HOWTO(ko/en)
        # ============================================================
        d_bad = []
        ctx, pg = mk(br, 390, 844, 'D', errors)
        pg.evaluate(SETUP)
        pg.wait_for_timeout(200)
        pr = pg.evaluate("() => { const S = window.__SR; const s = S.shop; const all = s.allParts(); const tbl = s.priceByGrade(); const bad = all.filter((x) => x.price !== 0 && x.price !== tbl[x.rarity]); const free = all.filter((x) => x.price === 0).map((x) => x.id + ':' + x.slot); return { tbl, n: all.length, bad: bad.slice(0, 5), nBad: bad.length, free, bodies: s.bodies(), coin: s.partCoinPrice(), howto: s.howto() }; }")
        meas['prices'] = {'tbl': pr['tbl'], 'n': pr['n'], 'nBad': pr['nBad'], 'free': pr['free'], 'bodies': pr['bodies'], 'coin': pr['coin']}
        if not (pr['tbl'] == {'c': 1000, 'n': 1000, 'a': 2000, 'r': 5000, 'e': 10000, 'l': 20000, 'h': 20000} and pr['n'] == 106 and pr['nBad'] == 0 and len(pr['free']) == 6 and pr['coin'] == 1000):
            d_bad.append({'why': 'table', 'pr': {k: pr[k] for k in ['tbl', 'n', 'nBad', 'free', 'coin']}})
        bd = {b['id']: b['price'] for b in pr['bodies']}
        if not (bd.get('power77') == 0 and bd.get('aero') == 5000 and bd.get('control') == 5000 and bd.get('smash') == 10000):
            d_bad.append({'why': 'bodies', 'bd': bd})
        if not all(x in pr['howto']['n'] for x in ['1,000G']) or not all(x in pr['howto'][k] for k, x in [('a', '2,000G'), ('r', '5,000G'), ('e', '10,000G'), ('l', '20,000G')]):
            d_bad.append({'why': 'howto', 'h': pr['howto']})
        # 오늘의 상점 6칸: 일반 파츠 골드 1,000G · 에픽/전설 열쇠 유지(15/35) · 조각팩 3,500/6,000
        off = pg.evaluate("() => window.__SR.shop.offers()")
        coin_off = [o for o in off['offers'] if o['kind'] == 'part' and o.get('currency') == 'coin']
        key_off = [o for o in off['offers'] if o['kind'] == 'part' and o.get('currency') == 'key']
        sh_off = [o for o in off['offers'] if o['kind'] == 'shards']
        meas['offers'] = off['offers']
        if not (len(coin_off) >= 1 and all(o['price'] == 1000 for o in coin_off) and len(key_off) == 1 and key_off[0]['price'] == (15 if key_off[0]['rarity'] == 'e' else 35) and all(o['price'] in (3500, 6000) for o in sh_off) and len(off['offers']) == 6):
            d_bad.append({'why': 'offers', 'off': off['offers']})
        # 상점 UI: 칸 가격 🪙 1,000 · 3D 미리보기 가격 🪙 1,000 · 잔액 부족 안내 1,000
        ci = [i for i, o in enumerate(off['offers']) if o['kind'] == 'part' and o.get('currency') == 'coin'][0]
        pg.evaluate("() => { window.__SR.ui.openKeyChest(); }")
        pg.wait_for_timeout(450)
        ui_price = pg.evaluate("(i) => { const c = document.querySelector('#kc-daily-grid [data-daily-buy=\"' + i + '\"]'); return { txt: c ? c.textContent.replace(/\\s+/g, ' ').trim() : '', has: c ? c.textContent.includes('1,000') : false }; }", ci)
        pg.evaluate("(i) => { document.querySelector('#kc-daily-grid [data-daily-buy=\"' + i + '\"]').click(); }", ci)
        pg.wait_for_timeout(1500)
        tstate = pg.evaluate("() => { const s = window.__SR.shop.tryOnState(); return { open: s.open, mounted: s.mounted, price: s.price, buyLabel: s.buyLabel, buyDisabled: s.buyDisabled, pieceId: s.pieceId }; }")
        pg.evaluate("() => { const S = window.__SR; S.save.coins = 120; S.ui.closeShopTryOn(); }")
        pg.wait_for_timeout(250)
        pg.evaluate("(i) => { window.__SR.shop.tryOn(i); }", ci)
        pg.wait_for_timeout(1300)
        pg.evaluate("() => { window.__SR.ui._tryOnRender(); }")
        poor = pg.evaluate("() => { const s = window.__SR.shop.tryOnState(); return { price: s.price, note: s.note, buyDisabled: s.buyDisabled }; }")
        meas['shop_ui'] = {'ui_price': ui_price, 'tryon': tstate, 'poor': poor}
        if not (ui_price['has'] and tstate['open'] and tstate['mounted'] and tstate['price'] == '🪙 1,000' and tstate['buyLabel'] == '구매하기' and poor['buyDisabled'] and '골드가 부족해요' in poor['note'] and '1,000' in poor['note'] and '120' in poor['note']):
            d_bad.append({'why': 'shop-ui', 'u': ui_price, 't': tstate, 'p': poor})
        pg.evaluate("() => { window.__SR.shop.tryOnClose(); window.__SR.ui.closeKeyChest ? window.__SR.ui.closeKeyChest() : null; }")
        # SKIN_HOWTO EN 번역 (1,000G 등 숫자 자리표시 정확)
        en_howto = pg.evaluate("() => [window.I18N.translateText('일반·레어 상자 · 오늘의 상점(1,000G) · 파편 합성'), window.I18N.translateText('일반·레어·에픽 상자 · 오늘의 상점(2,000G) · 파편 합성'), window.I18N.translateText('레어·에픽·마스터 상자 · 오늘의 상점(5,000G) · 파편 합성'), window.I18N.translateText('에픽·마스터·선수 상자 · 오늘의 상점(🔑15 · 10,000G) · 파편 합성'), window.I18N.translateText('마스터(8%)·선수(20%)·레전드(40%) 상자 · 오늘의 상점(🔑35 · 20,000G) · 파편 합성 · 프리미엄 박스')]")
        meas['howto_en'] = en_howto
        if not (all(not HAN(x) for x in en_howto) and '1,000G' in en_howto[0] and '2,000G' in en_howto[1] and '5,000G' in en_howto[2] and '🔑15' in en_howto[3] and '10,000G' in en_howto[3] and '🔑35' in en_howto[4] and '20,000G' in en_howto[4] and '8%' in en_howto[4] and '20%' in en_howto[4] and '40%' in en_howto[4]):
            d_bad.append({'why': 'howto-en', 'e': en_howto})
        ctx.close()
        check('D 전 파츠 가격표 통일 — 등급표 %s · PARTS %d줄 전부 등급가와 일치(불일치 %d) · 기본 0G %d개 유지 · BODIES(파워77 0 / 에어로·컨트롤 5,000 / 스매시 맥스 10,000) · 오늘의 상점 일반 파츠 1,000G · 열쇠 칸 유지 · 상점 칸·3D 미리보기 🪙 1,000 · 잔액 부족 안내 "필요 1,000 / 보유 120" · SKIN_HOWTO ko/en 1,000/2,000/5,000/10,000/20,000G'
              % (pr['tbl'], pr['n'], pr['nBad'], len(pr['free'])), not d_bad, d_bad[:6])

        # ============================================================
        # E: 🚨 6점 인터벌 카메라·HUD — 실내(기본/네트앞/중간) · 해변 · 네온 + 320
        # ============================================================
        e_bad = []
        ctx, pg = mk(br, 390, 844, 'E', errors)
        pg.evaluate(SETUP)
        pg.wait_for_timeout(200)

        def whitefrac(path, box):
            a = np.asarray(Image.open(path).convert('RGB')).astype(int)
            x0, y0, x1, y1 = [int(v) for v in box]
            r = a[y0:y1, x0:x1]
            white = (r[:, :, 0] > 225) & (r[:, :, 1] > 225) & (r[:, :, 2] > 225)
            return float(white.mean())

        def skin_frac(path, box):
            a = np.asarray(Image.open(path).convert('RGB')).astype(int)
            x0, y0, x1, y1 = [int(v) for v in box]
            r = a[y0:y1, x0:x1]
            sk = (r[:, :, 0] > 180) & (r[:, :, 1] > 140) & (r[:, :, 1] < 228) & (r[:, :, 2] > 120) & (r[:, :, 2] < 205) & ((r[:, :, 0] - r[:, :, 2]) > 30)
            return float(sk.mean())

        INTERVAL_PROBE = r"""
        () => { const S = window.__SR, G = S.G; const cam = S.camObj(); const ath = S.body(); const V = ath.root.position.constructor;
          const wp = (o) => { const v = new V(); o.getWorldPosition(v); return v; };
          const pj = (v) => { const p = S.proj(v.x, v.y, v.z); return [Math.round((p.x * 0.5 + 0.5) * innerWidth), Math.round((-p.y * 0.5 + 0.5) * innerHeight)]; };
          const head = wp(ath.head), hand = wp(ath.armR.hand); ath.bottleProp.updateWorldMatrix(true, false); ath.towelProp.updateWorldMatrix(true, false);
          const bottle = wp(ath.bottleProp), towel = wp(ath.towelProp);
          const iv = S.interval(); const sv = document.getElementById('serve-ui');
          const em = [...document.querySelectorAll('#emote-bubble-me, #emote-bubble-ai, .emote-bubble')].filter((e) => getComputedStyle(e).display !== 'none' && e.className.indexOf('show') >= 0).length;
          return { phase: G.phase, orbit: iv.orbit, cam: cam.position.toArray().map((v) => +v.toFixed(2)), camZ: +cam.position.z.toFixed(2), fov: +cam.fov.toFixed(1), camFwdIsNet: cam.position.z > -0.30,
            pz: +S.P.z.toFixed(2), rest: iv.rest ? (iv.rest.kind + ':' + iv.rest.t.toFixed(2)) : null,
            headScr: pj(head), handScr: pj(hand), bottleScr: pj(bottle), towelScr: pj(towel), head: head.toArray().map((v) => +v.toFixed(2)),
            bottleVis: ath.bottleProp.visible, towelVis: ath.towelProp.visible,
            serveHidden: !sv || sv.classList.contains('hidden') || getComputedStyle(sv).display === 'none', emoteShown: em, cardTop: (() => { const c = document.querySelector('#setbreak .overlay-card'); return c ? Math.round(c.getBoundingClientRect().top) : null; })() }; }
        """
        cases = [('gym', None, 390), ('gym', -1.5, 390), ('gym', -0.6, 390), ('beach', None, 390), ('neon', None, 390), ('gym', None, 320)]
        e_cap = {}
        for (skin, pz, W) in cases:
            if W == 390:
                pg.set_viewport_size({'width': W, 'height': 844})
            else:
                pg.set_viewport_size({'width': W, 'height': 568})
            pg.wait_for_timeout(120)
            pg.evaluate("(sk) => { const S = window.__SR; if (sk !== 'gym') { if (!S.courtSkin(sk).ok) S.unlockCourt(sk); S.courtSkin(sk); } else S.courtSkin('gym'); S.save.flags.played = true; S.toMenu(); S.step(0.1); S.start({ view: '3p' }); S.step(0.3); S.ui.hint(''); S.ui.callout('', '', 10); }", skin)
            pg.wait_for_timeout(180)
            pg.evaluate("""(pz) => { const S = window.__SR, G = S.G; S.score(5, 3); G.phase = 'rally'; if (pz != null) { S.P.z = pz; G.sh.landed = true; }
              S.award('me', 'IN'); for (let i = 0; i < 240; i++) { S.tick(1 / 60); if (G.phase === 'setbreak') break; }
              for (let i = 0; i < 72; i++) { S.ui.hint(''); S.ui.callout('', '', 10); S.tick(1 / 30); } S.render(); }""", pz)
            pg.wait_for_timeout(120)
            d1 = pg.evaluate(INTERVAL_PROBE)
            f_d = os.path.join(SCR, 'v12924-iv-%s-%s-%d-drink.png' % (skin, pz, W))
            if W == 390 and skin == 'gym' and pz is None:
                pg.screenshot(path=os.path.join(OUT, 'v12924-interval-drink-390.png'))
            pg.screenshot(path=f_d)
            wf1 = whitefrac(f_d, (0, int(f_d and Image.open(f_d).size[1] * 0.28), W * 2, int(Image.open(f_d).size[1] * 0.72)))
            # wipe 단계
            pg.evaluate("""() => { const S = window.__SR, G = S.G; for (let i = 0; i < 150; i++) { S.ui.hint(''); S.ui.callout('', '', 10); S.tick(1 / 30); if (S.interval().rest && S.interval().rest.kind === 'wipe' && S.interval().rest.t > 0.75) break; } S.render(); }""")
            pg.wait_for_timeout(110)
            d2 = pg.evaluate(INTERVAL_PROBE)
            f_w = os.path.join(SCR, 'v12924-iv-%s-%s-%d-wipe.png' % (skin, pz, W))
            if W == 390 and skin == 'gym' and pz is None:
                pg.screenshot(path=os.path.join(OUT, 'v12924-interval-wipe-390.png'))
            pg.screenshot(path=f_w)
            wf2 = whitefrac(f_w, (0, int(Image.open(f_w).size[1] * 0.28), W * 2, int(Image.open(f_w).size[1] * 0.72)))
            key = '%s|%s|%d' % (skin, pz, W)
            e_cap[key] = {'drink': d1, 'wipe': d2, 'white': [round(wf1, 3), round(wf2, 3)]}
            H2 = 844 if W == 390 else 568
            for tag, d in [('drink', d1), ('wipe', d2)]:
                if not (d['phase'] == 'setbreak' and d['orbit'] and d['orbit'].get('maxZ') == -0.45 and d['orbit'].get('fov') == 46):
                    e_bad.append({'k': key, 'tag': tag, 'why': 'orbit', 'o': d['orbit']})
                # 카메라가 네트(0) 앞 내 진영 안 · 전방이 네트가 아님
                if not (d['camZ'] <= -0.30 and d['camZ'] > -1.2 and d['camFwdIsNet'] is False):
                    e_bad.append({'k': key, 'tag': tag, 'why': 'camZ', 'camZ': d['camZ'], 'cam': d['cam']})
                # 얼굴·손·물병/수건이 화면 안(가림 없음)
                hs = d['headScr']
                if not (0 < hs[0] < W and 0 < hs[1] < H2 and 0 < d['handScr'][0] < W and 0 < d['handScr'][1] < H2):
                    e_bad.append({'k': key, 'tag': tag, 'why': 'onscreen', 'h': hs, 'hand': d['handScr']})
                if tag == 'drink' and not (d['bottleVis'] and 0 < d['bottleScr'][0] < W and 0 < d['bottleScr'][1] < H2):
                    e_bad.append({'k': key, 'tag': tag, 'why': 'bottle', 'b': d['bottleScr'], 'vis': d['bottleVis']})
                if tag == 'wipe' and not (d['towelVis'] and 0 < d['towelScr'][0] < W and 0 < d['towelScr'][1] < H2):
                    e_bad.append({'k': key, 'tag': tag, 'why': 'towel', 't': d['towelScr'], 'vis': d['towelVis']})
                # 하단 서브 패널·감정 말풍선 숨김
                if not d['serveHidden'] or d['emoteShown'] != 0:
                    e_bad.append({'k': key, 'tag': tag, 'why': 'hud', 'serveHidden': d['serveHidden'], 'emote': d['emoteShown']})
            # 하얀 그물 가림: 화면 중앙 띠 흰 픽셀 비율(이전 0.6~0.7 → 지금 < 0.30) + 얼굴 주변 피부색 픽셀 존재
            if max(wf1, wf2) > 0.30:
                e_bad.append({'k': key, 'why': 'white', 'wf': [round(wf1, 3), round(wf2, 3)]})
            sc_d = d1['headScr']
            box = (max(0, sc_d[0] * 2 - 90), max(0, sc_d[1] * 2 - 130), min(W * 2, sc_d[0] * 2 + 90), min(H2 * 2, sc_d[1] * 2 + 40))
            sf = skin_frac(f_d, box)
            e_cap[key]['skin'] = round(sf, 3)
            if sf < 0.08:
                e_bad.append({'k': key, 'why': 'face-skin', 'sf': round(sf, 3), 'box': box})
            print('  E %s white %s skin %.2f cam %s head %s' % (key, e_cap[key]['white'], sf, d1['cam'], d1['headScr']), flush=True)
        meas['interval'] = e_cap
        ctx.close()
        g390 = e_cap.get('gym|None|390', {})
        check('E 🚨 6점 인터벌 카메라·HUD (실내 기본/네트앞(-0.6)/중간(-1.5) · 해변 · 네온 · 320) — 카메라 z %s(내 진영, 네트 앞) · fov 46 · maxZ -0.45 · 흰 그물 가림 없음(중앙 띠 흰 픽셀 최대 %.2f < 0.30, 이전 0.6~0.7) · 얼굴 피부 픽셀 %.2f — 시우 얼굴+250mL 물병+접힌 수건 전부 화면 안 · 하단 서브 패널 숨김 · 감정 말풍선 0 · 슬림 배너 유지'
              % (g390.get('drink', {}).get('camZ'), max([max(v['white']) for v in e_cap.values()], default=0), max([v.get('skin', 0) for v in e_cap.values()], default=0)),
              not e_bad and len(e_cap) == 6, e_bad[:6])

        # ============================================================
        # F: 회귀 0 — v1.29.23 내 파츠 탭 · 상점 3D 미리보기 · 상자 히어로 · 아웃/구질 배너 삭제 · v1.29.22 윙
        # ============================================================
        f_bad = []
        ctx, pg = mk(br, 390, 844, 'F', errors)
        pg.evaluate(SETUP)
        pg.wait_for_timeout(200)
        # F1: 내 파츠 탭 (5탭·보유 카드·1탭 장착/해제)
        PIECES = ['thunderGold:frame', 'thunderGold:grip', 'frostIce:frame', 'frostIce:string', 'darkOnyx:body', 'aquaRipple:frame']
        pg.evaluate("(list) => { const S = window.__SR; S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.ui.showPane('bag'); S.ui.bagMainTab = 'parts'; S.ui.renderBag({ resetScroll: true }); list.forEach((id) => S.pieces.grant(id)); S.ui.renderBag({ resetScroll: true }); }", PIECES)
        pg.wait_for_timeout(350)
        f1 = pg.evaluate("() => ({ tabs: [...document.querySelectorAll('.bmt')].map((b) => b.textContent.replace(/\\s+/g, ' ').trim()), cards: document.querySelectorAll('.bpc-card').length, count: (document.getElementById('bag-parts-count') || {}).textContent || '' })")
        pg.evaluate("() => { const el = document.querySelector('.bpc-card[data-partsequip=\"frostIce:frame\"]'); if (el) el.click(); }")
        pg.wait_for_timeout(250)
        f1b = pg.evaluate("() => ({ eq: window.__SR.save.skins.equippedParts.frame || '', cards: [...document.querySelectorAll('.bpc-card.equipped')].map((c) => c.dataset.partsequip) })")
        meas['reg_myparts'] = {'f1': f1, 'eq': f1b}
        if not (len(f1['tabs']) == 5 and any('내 파츠' in t for t in f1['tabs']) and f1['cards'] == 6 and f1['count'] == '보유 6 / 172' and f1b['eq'] == 'frostIce:frame' and 'frostIce:frame' in f1b['cards']):
            f_bad.append({'why': 'myparts', 'f1': f1, 'eq': f1b})
        # F2: 상점 3D 미리보기 (열기 → 마운트 · 차감 0)
        off = pg.evaluate("() => window.__SR.shop.offers().offers")
        ci = [i for i, o in enumerate(off) if o['kind'] == 'part' and o.get('currency') == 'coin'][0]
        before = pg.evaluate("() => ({ c: window.__SR.save.coins, p: window.__SR.pieces.ownedCount() })")
        pg.evaluate("() => { window.__SR.ui.openKeyChest(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("(i) => { document.querySelector('#kc-daily-grid [data-daily-buy=\"' + i + '\"]').click(); }", ci)
        pg.wait_for_timeout(1400)
        f2 = pg.evaluate("() => { const s = window.__SR.shop.tryOnState(); return { open: s.open, mounted: s.mounted, calls: s.vw ? s.vw.calls : 0, price: s.price, stats: s.stats }; }")
        mid = pg.evaluate("() => ({ c: window.__SR.save.coins, p: window.__SR.pieces.ownedCount() })")
        sm = [x for x in (f2['stats'] or []) if x['stat'] == 'smash']
        meas['reg_tryon'] = {'f2': f2, 'before': before, 'mid': mid}
        if not (f2['open'] and f2['mounted'] and f2['calls'] > 5 and f2['price'] == '🪙 1,000' and before == mid and (not sm or sm[0]['next'] - sm[0]['cur'] > 0)):
            f_bad.append({'why': 'tryon', 'f2': f2, 'b': before, 'm': mid})
        pg.evaluate("() => { window.__SR.shop.tryOnClose(); }")
        # F3: 상자 완료 히어로 (일반·레어 2등급)
        PART_REW = {'ok': True, 'type': 'rare', 'coins': 18, 'shards': {'id': 'gale_step', 'n': 1, 'name': '질풍스텝', 'icon': '🌪️'},
                    'skin': {'id': 'frostIce', 'name': '프로스트 아이스', 'emoji': '❄', 'rarity': 'r', 'dup': False, 'ownedParts': 2, 'pieceId': 'frostIce:frame', 'partLabel': '프레임', 'pieceName': '프로스트 아이스 프레임', 'partIcon': '❄', 'color': '#a9e8ff', 'color2': '#e6f6ff'},
                    'skinKind': 'piece', 'emote': None, 'celeb': None, 'exhausted': False, 'premium': False, 'keyUsed': 0, 'bonusCoin': 0, 'bonusShards': 0}
        pg.evaluate("(r) => { window.__SR.ui.closeKeyChest ? window.__SR.ui.closeKeyChest() : null; window.__SR.ui.showChestReward(r); }", PART_REW)
        pg.wait_for_timeout(420)
        for i in range(18):
            st = pg.evaluate("() => { const ui = window.__SR.ui; const s = ui.chestState(); if (!s.summaryVisible) { if (s.stage === 1 || s.stage === 2 || s.stage === 3) ui.chestTap(); } return s; }")
            pg.wait_for_timeout(340)
            if st.get('summaryVisible'):
                break
        pg.wait_for_timeout(750)
        f3 = pg.evaluate("""() => { const q = (x) => document.querySelector(x); const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; };
          const s = window.__SR.ui.chestState(); const st = R(q('#co-stage')), h = R(q('#co-loothero')); const art = q('#co-artwrap'); const wg = q('#co-wings');
          return { summary: s.summaryVisible, summaryMode: s.summaryMode, loot: s.lootHero, stage: st, hero: h, artOp: art ? getComputedStyle(art).opacity : null, wOp: wg ? getComputedStyle(wg).opacity : null, wPos: wg ? getComputedStyle(wg).position : null }; }""")
        meas['reg_hero'] = f3
        hcx = (f3['hero'][0] + f3['hero'][2]) / 2 if f3['hero'] else -1
        scx = (f3['stage'][0] + f3['stage'][2]) / 2 if f3['stage'] else -2
        if not (f3['summary'] and f3['summaryMode'] and f3['artOp'] == '0' and f3['wOp'] == '0' and f3['wPos'] == 'absolute' and f3['hero'] and abs(hcx - scx) <= 2.0 and f3['loot'] and f3['loot'].get('imgLoaded')):
            f_bad.append({'why': 'hero', 'f3': f3})
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        # F4: #land-ind 없음 · hit-tag 은 아웃 사유로만
        f4 = pg.evaluate("""() => { const q = (x) => document.querySelector(x); const el = q('#land-ind'); window.__SR.ui.hitTag('아웃'); const a = { cls: q('#hit-tag').className, txt: q('#hit-tag').textContent }; window.__SR.ui.hitTag(''); return { landInd: !!el, tagKept: !!a.cls && a.txt === '아웃' }; }""")
        meas['reg_tag'] = f4
        if not (f4['landInd'] is False and f4['tagKept']):
            f_bad.append({'why': 'tag', 'f4': f4})
        ctx.close()
        check('F v1.29.23/v1.29.22 회귀 0 — 🧩 내 파츠 탭(5탭·보유 6/172·카드 6·1탭 장착 frostIce:frame) · 상점 파츠 3D 미리보기(마운트 calls %d · 차감 0 · 🪙 1,000 · 스탯 변화) · 상자 완료 히어로(중심 %.1f=%.1f · 상자 opacity 0 · 윙 absolute/opacity 0 · 3D 파츠 로드) · #land-ind 없음 · hit-tag 아웃 사유만 유지'
              % (meas.get('reg_tryon', {}).get('f2', {}).get('calls') or 0, hcx, scx), not f_bad, f_bad[:6])

        br.close()
except Exception:
    traceback.print_exc()
    fails.append('EXCEPTION')

ok_n = sum(1 for r in res if r['ok'])
print('\n==== v1.29.24 verify: %d/%d PASS · %.1fs ====' % (ok_n, len(res), time.time() - T0), flush=True)
print('console/page errors:', len([e for e in errors if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]), flush=True)
print('FAILS:', fails, flush=True)
try:
    json.dump({'version': VER, 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'errors': errors[:20], 'meas': meas}, open(os.path.join(OUT, 'v12924-verify.json'), 'w', encoding='utf-8'), ensure_ascii=False, default=str)
except Exception:
    traceback.print_exc()
sys.exit(0 if (ok_n == len(res) and not fails) else 1)
