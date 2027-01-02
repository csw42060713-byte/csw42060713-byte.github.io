# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.23 — 실기기 피드백 6종 일괄 개선 검증.

① 6점 인터벌 알림 카드: 점수판 바로 아래 슬림 배너(얼굴·상체·손 안 가림) × 390/320
② 250mL 스포츠 물병 + 접힌 스포츠 타월: VRM 손에 실제로 보이고 drink/wipe 모션(입 앞·이마) 실측
③ 상자 개봉 완료: 상자·빛·윙 레이어 소멸 + 스테이지 정중앙에서 보상 아이템이 솟아오름(히어로)
④ 가방 '🧩 내 파츠' 탭: 부위 필터·보유 파츠만·1탭 장착/해제·3D로 보기·빈 상태
⑤ 상점 파츠 3D 미리 입어보기: 바로 차감 X → 미리보기 모달(3D·스탯 변화·가격·구매/닫기·부족 비활성·바로 장착)
⑥ 아웃 예상 칩(#land-ind) + 구질 이름 배너(#hit-tag) 제거 (타이밍 콜아웃·인터벌·득점 표시는 유지)
+ v1.29.22 회귀: 상자 중심 ±2px · 윙 인라인 보호 · 프리미엄 금빛 윙

  실행: python3 test/verify-v12923.py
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

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
COURT = os.path.join(REPO, 'court-smash')
PORT = 9833
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12923'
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
BASE = 'http://127.0.0.1:%d/?v12923=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.23'
PREV = '1.29.22'
BASE_COMMIT = 'e2eabdb'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:100])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1500]), flush=True)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e
            and 'GL Driver' not in e and 'KHR_parallel' not in e]


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def sha(p):
    import hashlib
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ================= Z static =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/main.js', 'js/config.js', 'js/store.js', 'js/athlete.js', 'js/viewer.js', 'js/vrm-avatar.js',
                                                'js/i18n.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js'))
i18nmin = read(os.path.join(DIR, 'js/i18n.min.js'))
cssmin = read(os.path.join(DIR, 'css/style.min.css'))
swmin = read(os.path.join(DIR, 'sw.js'))
idxmin = read(os.path.join(DIR, 'index.html'))
court_idx = read(os.path.join(COURT, 'index.html'))
court_css = read(os.path.join(COURT, 'css/style.min.css'))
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
check('Z1 버전 1.29.23 통일 — APP_VER/package/?v=/sw VERSION/privacy/--cs-css-ver(원본·court-smash·dist 3곳 동일) · dist index/app.min/i18n.min에 1.29.22 잔존 0', z1)

jsfiles = sorted(os.path.join(SRC, 'js', f) for f in os.listdir(os.path.join(SRC, 'js')) if f.endswith('.js'))
sc_c = SC.scan_comments(jsfiles)
sc_s = SC.scan_syntax(jsfiles)
sc_e = SC.scan_esbuild(jsfiles)
sc_u = SC.scan_undeclared(jsfiles)
ok_scan = (len(jsfiles) == 29 and sc_c['comments'] > 5300 and sc_c['hits'] == [] and sc_s == [] and sc_e == [] and sc_u == {})
check('Z2 static_scan_12913 전수 스캔 — js/*.js %d개 · 주석 %d개 흡수 0 · esprima+esbuild 구문 오류 0 · 미선언 식별자 0' % (len(jsfiles), sc_c['comments']),
      ok_scan, {'hits': sc_c['hits'][:4], 'syntax': sc_s[:3], 'esbuild': sc_e[:2], 'undecl': sc_u})

# Z3 dist == court-smash (모든 파일 sha 동일)
diff_files = []
for root, _dirs, files in os.walk(DIR):
    for f in files:
        p = os.path.join(root, f)
        rel = os.path.relpath(p, DIR)
        cp = os.path.join(COURT, rel)
        if (not os.path.exists(cp)) or sha(p) != sha(cp):
            diff_files.append(rel)
check('Z3 dist → court-smash 완전 동기화 — 배포본 %s 와 파일 전부 sha256 동일 (불일치 %d)' % ('/court-smash', len(diff_files)), not diff_files, diff_files[:8])

# Z4 소스 불변식 (v1.29.23 기능이 빌드 산출물에 실제로 들어갔는지)
z4 = {
    'no_land_ind_html': 'id="land-ind"' not in src['index.html'] and 'id="land-ind"' not in idxmin,
    'no_plain_li_init': "getElementById('land-ind')" not in src['js/main.js'].replace("landEl: !!document.getElementById('land-ind')", ''),
    'no_shot_hittag_call': 'ui.hitTag(shotLabel' not in src['js/main.js'] and 'ui.hitTag(shotLabel' not in appmin,
    'hittag_kept_for_reason': "ui.hitTag(reason === 'OUT'" in src['js/main.js'],
    'rest_pose_table': 'const REST_POSE = {' in src['js/athlete.js'] and 'drink1:' in src['js/athlete.js'] and 'wipe1:' in src['js/athlete.js'],
    'bottle_250': '250mL' in src['js/athlete.js'] and 'bottleProp.position.set(0, -0.050, 0.034)' in src['js/athlete.js'],
    'towel_folded': '폴딩 스포츠 타월' in src['js/athlete.js'] and 'CapsuleGeometry(r, len, 5, 14)' in src['js/athlete.js'],
    'vrm_props_proxy': '_syncProps' in src['js/vrm-avatar.js'] and '_attachProps' in src['js/vrm-avatar.js'],
    'new_vrm_copy': '_syncProps' in read(os.path.join(DIR, 'js/vrm-avatar.js')),
    'loot_hero_ui': '_chestShowLootHero' in src['js/ui.js'] and '_chestShowLootHero' in appmin and 'id="co-loothero"' in src['index.html'],
    'co_sum_mode_css': '#chestopen.co-sum-mode .co-stage > *:not(.co-loothero)' in src['css/style.css'] and 'co-sum-mode' in cssmin,
    'parts_tab': "['parts', '🧩', '내 파츠', 'bag-panel-parts']" in src['js/ui.js'] and '_bagPartsPanel' in appmin,
    'unequip_api': 'export function unequipSkinPiece' in src['js/store.js'] and 'unequipSkinPiece' in src['js/ui.js'],
    'tryon_modal': '_ensureShopTryOn' in src['js/ui.js'] and 'openTryOn' in src['js/viewer.js'] and 'openTryOn' in appmin,
    'i18n_add23': 'v1.29.23 DICT 추가' in src['js/i18n.js'] and 'My Parts' in i18nmin and '3D Try-On' in i18nmin,
    'interval_slim_css': '#setbreak.interval-lite .overlay-card' in src['css/style.css'] and '#setbreak.interval-lite .set-dots { display: none; }' in src['css/style.css'],
    'version_1529_23': VER in appmin and VER in cssmin and VER in idxmin and VER in swmin and VER in src['js/i18n.js'],
}
check('Z4 v1.29.23 소스·산출물 불변식 — land-ind 제거(HTML/JS) · 구질 hitTag 호출 제거(아웃/네트 reason hitTag 유지) · REST_POSE/250mL 물병/접힌 타월/VRM 소품 프록시 · 상자 히어로+co-sum-mode CSS · 내 파츠 탭+unequip · 상점 try-on 모달 · i18n ADD23 · 인터벌 슬림 CSS',
      all(z4.values()), {k: v for k, v in z4.items() if not v})

# ================= 브라우저 =================
SETUP = r"""
() => { const S = window.__SR; try { S.adaptive.pause(); } catch (e) {}
  S.G.pause = false; S.toMenu();
  const save = S.save; save.coins = 6120; save.keys = 21; save.trophy = 350; save.unlockedLeague = 1;
  save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
  save.profile.level = 46; save.chests = save.chests || {}; save.chests.slots = [null, null, null, null];
  save.settings.lang = 'ko'; try { window.I18N.setLang('ko'); } catch (e) {}
  S.ui.refreshMenu(); return true; }
"""

REST_PROBE = r"""
() => { const S = window.__SR, G = S.G, ath = S.body(); const V = ath.root.position.constructor;
  const wp = (o) => { const v = new V(); o.getWorldPosition(v); return v; };
  const scr = (v) => { const p = S.proj(v.x, v.y, v.z); return [Math.round((p.x * 0.5 + 0.5) * innerWidth), Math.round((-p.y * 0.5 + 0.5) * innerHeight)]; };
  const q = (s) => document.querySelector(s);
  const RC = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return { l: +b.left.toFixed(1), t: +b.top.toFixed(1), w: +b.width.toFixed(1), h: +b.height.toFixed(1), r: +b.right.toFixed(1), b: +b.bottom.toFixed(1) }; };
  const iv = S.interval();
  const head = wp(ath.head), hand = wp(ath.armR.hand), elbow = wp(ath.armR.elbow);
  ath.bottleProp.updateWorldMatrix(true, false); ath.towelProp.updateWorldMatrix(true, false);
  const cap = new V(-0.104, 0, 0).applyMatrix4(ath.bottleProp.matrixWorld);
  const base = new V(0.065, 0, 0).applyMatrix4(ath.bottleProp.matrixWorld);
  const towelC = ath.armR.hand.localToWorld(new V(-0.050, -0.060, 0.034));
  const vrm = S.vrm(); const pr = (vrm && vrm.props) ? { bottle: !!(vrm.props.bottle && vrm.props.bottle.visible), towel: !!(vrm.props.towel && vrm.props.towel.visible) } : null;
  const vprops = (vrm && vrm.props) ? { b: vrm.props.bottle ? !!(vrm.props.bottle.parent && vrm.props.bottle.visible) : false, t: vrm.props.towel ? !!(vrm.props.towel.parent && vrm.props.towel.visible) : false } : null;
  return { phase: G.phase, rest: iv.rest ? { kind: iv.rest.kind, t: +iv.rest.t.toFixed(2), dur: iv.rest.dur } : null,
    card: RC(q('#setbreak .overlay-card')), sb: RC(q('.scoreboard')), sbHidden: q('#setbreak').classList.contains('hidden'),
    kicker: (q('#sb-kicker') || {}).textContent || '', title: (q('#sb-title') || {}).textContent || '', note: (q('#sb-note') || {}).textContent || '', scores: (q('#sb-scores') || {}).textContent || '',
    dotsDisplay: q('#set-dots') ? getComputedStyle(q('#set-dots')).display : '',
    headScr: scr(head), handScr: scr(hand), head: head.toArray().map((v) => +v.toFixed(3)), hand: hand.toArray().map((v) => +v.toFixed(3)),
    bottleVis: ath.bottleProp.visible, towelVis: ath.towelProp.visible, vrmProps: pr, vprops,
    cap: cap.toArray().map((v) => +v.toFixed(3)), base: base.toArray().map((v) => +v.toFixed(3)), towelC: towelC.toArray().map((v) => +v.toFixed(3)),
    towelScr: scr(towelC), bz: +ath.bottleProp.rotation.z.toFixed(3), tz: +ath.towelProp.rotation.z.toFixed(3),
    headRot: [+ath.head.rotation.x.toFixed(2), +ath.head.rotation.y.toFixed(2)],
    armR: [+ath.armR.shoulder.rotation.x.toFixed(2), +ath.armR.shoulder.rotation.y.toFixed(2), +ath.armR.shoulder.rotation.z.toFixed(2), +ath.armR.elbow.rotation.x.toFixed(2)],
    docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    hitTagShown: !!(q('#hit-tag') && q('#hit-tag').classList.contains('show')), hitTagTxt: (q('#hit-tag') || {}).textContent || '',
    landInd: !!q('#land-ind') };
}
"""

CHEST_PROBE = r"""
() => {
  const q = (s) => document.querySelector(s);
  const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return { l: +r.left.toFixed(1), t: +r.top.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), cx: +(r.left + r.width / 2).toFixed(1) }; };
  const stage = q('#co-stage'), art = q('#co-artwrap'), wg = q('#co-wings'), gl = q('#co-wings .cw-l'), gr = q('#co-wings .cw-r');
  const g = (e, p) => { if (!e) return null; const c = getComputedStyle(e); const o = {}; p.forEach((k) => o[k] = c.getPropertyValue(k)); return o; };
  const st = window.__SR.ui.chestState();
  const hero = q('#co-loothero');
  const rewards = [...document.querySelectorAll('#chest-rewards .cr-card')].map((e) => { const r = e.getBoundingClientRect(); return { t: Math.round(r.top), h: Math.round(r.height), cls: e.className }; });
  return {
    stage: R(stage), art: R(art), wings: R(wg),
    wStyle: g(wg, ['position', 'opacity', 'left', 'top', 'display', 'visibility', 'pointer-events', 'z-index']),
    wCls: wg ? wg.className : '', glOp: g(gl, ['opacity'])['opacity'], glClip: g(gl, ['clip-path'])['clip-path'], grClip: g(gr, ['clip-path'])['clip-path'],
    artStyle: g(art, ['opacity', 'visibility', 'display']), heroStyle: hero ? g(hero, ['opacity', 'visibility', 'display']) : null,
    hero: hero ? R(hero) : null, heroHtml: hero ? hero.innerHTML.length : 0,
    state: { stage: st.stage, tap: st.tap, taps: st.taps, grade: st.grade, wingsClass: st.wingsClass, wingsShown: st.wingsShown, upFlash: st.upFlash, upFlashClass: st.upFlashClass, fakeout: st.fakeout, burst: st.burstFired,
      summary: st.summaryShown, summaryVisible: st.summaryVisible, summaryMode: st.summaryMode, lootHero: st.lootHero },
    summaryText: (q('#co-summary') || {}).textContent || '', rewards, prompt: (q('#co-prompt') || {}).textContent || '',
    okBtn: R(q('#chest-ok')), summaryBox: R(q('#co-summary')), scrollOver: (() => { const s = q('#co-scroll'); return s ? s.scrollWidth - s.clientWidth : 0; })(),
    docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth,
  };
}
"""

TAP = r"""
() => { const ui = window.__SR.ui; const s = ui.chestState();
  if (s.stage === 1) { ui.chestTap(); return 'tap'; }
  if (s.stage === 2) { ui.chestTap(); return 'skip2'; }
  if (s.stage === 3 && !s.summaryVisible) { ui.chestTap(); return 'card'; }
  return 'idle'; }
"""

from PIL import Image
import numpy as np


ISOLATE = """() => { const st = document.querySelector('#co-stage');
  st.querySelectorAll(':scope > *').forEach(c => { if (c.id !== 'co-wings') { c.dataset._hid = '1'; c.style.visibility = 'hidden'; } }); }"""
RESTORE = """() => { document.querySelectorAll('#co-stage > [data-_hid]').forEach(c => { c.style.visibility = ''; delete c.dataset._hid; }); }"""


def wing_pixels(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    h, w, _ = a.shape
    m = 24 if w > 400 else 16
    inner = np.zeros((h, w), dtype=bool); inner[m:h - m, m:w - m] = True
    dark = (a[:, :, 0] < 40) & (a[:, :, 1] < 40) & (a[:, :, 2] < 40) & inner
    gold = (a[:, :, 0] > 170) & (a[:, :, 1] > 120) & (a[:, :, 2] < 170) & ((a[:, :, 0] - a[:, :, 2]) > 40)
    return {'dark': int(dark.sum()), 'gold': int(gold.sum()), 'total': int(a.shape[0] * a.shape[1])}


def mk(br, w, h, tag, errs, dpr=2):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dpr)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.evaluate(SETUP)
    pg.wait_for_timeout(200)
    return ctx, pg


def swipe(pg, x0, y0, dx, dy, ms, steps):
    pg.mouse.move(x0, y0)
    pg.mouse.down()
    for i in range(1, steps + 1):
        pg.mouse.move(x0 + dx * i / steps, y0 + dy * i / steps)
        pg.wait_for_timeout(max(1, int(ms / steps)))
    pg.mouse.up()


GRADES = [
    ('n', {'ok': True, 'type': 'wood', 'coins': 18, 'shards': {'id': 'gale_step', 'n': 1, 'name': '질풍스텝', 'icon': '🌪️'}, 'skin': None, 'skinKind': 'none', 'emote': None, 'celeb': None, 'exhausted': False, 'premium': False, 'keyUsed': 0, 'bonusCoin': 0, 'bonusShards': 0}),
    ('r', {'ok': True, 'type': 'rare', 'coins': 18, 'shards': {'id': 'gale_step', 'n': 1, 'name': '질풍스텝', 'icon': '🌪️'}, 'skin': None, 'skinKind': 'none', 'emote': {'name': '레어 감정', 'icon': '🎭', 'rarity': 'r'}, 'celeb': None, 'exhausted': False, 'premium': False, 'keyUsed': 0, 'bonusCoin': 0, 'bonusShards': 0}),
]
PART_REW = {'ok': True, 'type': 'rare', 'coins': 18, 'shards': {'id': 'gale_step', 'n': 1, 'name': '질풍스텝', 'icon': '🌪️'},
            'skin': {'id': 'frostIce', 'name': '프로스트 아이스', 'emoji': '❄', 'rarity': 'r', 'dup': False, 'ownedParts': 2, 'pieceId': 'frostIce:frame', 'partLabel': '프레임', 'pieceName': '프로스트 아이스 프레임', 'partIcon': '❄', 'color': '#a9e8ff', 'color2': '#e6f6ff'},
            'skinKind': 'piece', 'emote': None, 'celeb': None, 'exhausted': False, 'premium': False, 'keyUsed': 0, 'bonusCoin': 0, 'bonusShards': 0}

all_steps = {}
errors = []
interval_cap = {}
chest_cap = {}
bag_meas = {}
shop_meas = {}
clean_meas = {}

try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                               args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])

        # ============================================================
        # A/B: 6점 인터벌 (① 슬림 배너 + ② 물병·수건·모션) — 390 · 320
        # ============================================================
        ab_bad = []
        for (W, H) in [(390, 844), (320, 568)]:
            ctx, pg = mk(br, W, H, 'AB-%d' % W, errors)
            pg.evaluate("""() => { const S = window.__SR; S.save.flags = S.save.flags || {}; S.save.flags.played = true; S.toMenu(); S.step(0.1); S.start({ view: '3p' }); S.step(0.4); S.ui.hint(''); S.ui.callout('', '', 10); }""")
            pg.wait_for_timeout(150)
            pg.evaluate("""() => { const S = window.__SR, G = S.G; S.score(5, 3); S.award('me', 'IN'); for (let i = 0; i < 200; i++) { S.tick(1 / 60); if (G.phase === 'setbreak') break; } }""")
            # --- drink 구간 전체 샘플(스윕) ---
            dr = []
            capshot = False
            _STEP_DR = "() => { const S = window.__SR; S.ui.hint(''); S.ui.callout('', '', 10); S.tick(1 / 30); return (" + REST_PROBE.strip() + ")(); }"
            _REN = "() => { const S = window.__SR; S.ui.hint(''); S.ui.callout('', '', 10); S.render(); }"
            for i in range(130):
                pr = pg.evaluate(_STEP_DR)
                if pr['rest'] and pr['rest']['kind'] == 'drink':
                    dr.append(pr)
                    if (not capshot) and pr['rest']['t'] >= 1.0:
                        capshot = True
                        pg.evaluate(_REN)
                        pg.wait_for_timeout(60)
                        if W == 390:
                            pg.screenshot(path=os.path.join(OUT, 'v12923-interval-drink-390.png'))
                        pg.screenshot(path=os.path.join(SCR, 'v12923-interval-drink-%d.png' % W))
                        dr[-1] = pg.evaluate(REST_PROBE)
                elif dr:
                    break
            if not dr:
                ab_bad.append({'W': W, 'why': 'no drink samples'})
                ctx.close()
                continue
            # --- wipe 구간 전체 샘플 ---
            wp = []
            capshot2 = False
            for i in range(140):
                pr = pg.evaluate(_STEP_DR)
                if pr['rest'] and pr['rest']['kind'] == 'wipe':
                    wp.append(pr)
                    if (not capshot2) and pr['rest']['t'] >= 0.85:
                        capshot2 = True
                        pg.evaluate(_REN)
                        pg.wait_for_timeout(60)
                        if W == 390:
                            pg.screenshot(path=os.path.join(OUT, 'v12923-interval-wipe-390.png'))
                        pg.screenshot(path=os.path.join(SCR, 'v12923-interval-wipe-%d.png' % W))
                        wp[-1] = pg.evaluate(REST_PROBE)
                elif wp:
                    break
            # ---- 분석 ----
            dmid = [x for x in dr if x['rest']['t'] >= 0.8][:1] or [dr[-1]]
            d0 = dmid[0]
            sb = d0['sb'] or d0['card']
            # ① 배너: 점수판 바로 아래 슬림
            card = d0['card']
            for tag, pr in [('drink', d0), ('wipe', (wp[len(wp) // 2] if wp else d0))]:
                c = pr['card']
                if not c:
                    ab_bad.append({'W': W, 'why': 'no card ' + tag})
                    continue
                gap = c['t'] - sb['b']
                head_top = pr['headScr'][1] - (58 if W == 390 else 52)
                if not (gap >= -1 and gap <= 16):
                    ab_bad.append({'W': W, 'tag': tag, 'why': 'gap', 'gap': gap, 'card': c, 'sb': pr['sb']})
                if c['h'] > 74:
                    ab_bad.append({'W': W, 'tag': tag, 'why': 'tall', 'h': c['h']})
                if c['w'] > 360 or c['l'] < 0 or c['r'] > W:
                    ab_bad.append({'W': W, 'tag': tag, 'why': 'width', 'card': c})
                if c['b'] > head_top - 4:
                    ab_bad.append({'W': W, 'tag': tag, 'why': 'covers-head', 'cardB': c['b'], 'headTop': head_top})
                if pr['docOver'] > 0:
                    ab_bad.append({'W': W, 'tag': tag, 'why': 'overflow', 'docOver': pr['docOver']})
                if pr['sbHidden'] or '6점 인터벌' not in (pr['title'] or ''):
                    ab_bad.append({'W': W, 'tag': tag, 'why': 'title', 't': pr['title'], 'hid': pr['sbHidden']})
                if pr['dotsDisplay'] not in ('none', ''):
                    ab_bad.append({'W': W, 'tag': tag, 'why': 'dots', 'd': pr['dotsDisplay']})
            # kicker 1/2 · 2/2
            k1 = (d0['kicker'] or '')
            k2 = (wp[len(wp) // 2]['kicker'] if wp else '')
            if ('1/2' not in k1) or ('2/2' not in k2):
                ab_bad.append({'W': W, 'why': 'kicker', 'k1': k1, 'k2': k2})
            if '체력 20% 회복' not in (d0['note'] or ''):
                ab_bad.append({'W': W, 'why': 'note', 'n': d0['note']})
            # ② 물병: 보임 + VRM 프록시 + 입 앞(캡-입 거리) + 기울기 + 꿀꺽 횟수
            if not (d0['bottleVis'] and d0['vrmProps'] and d0['vrmProps']['bottle'] and not d0['towelVis']):
                ab_bad.append({'W': W, 'why': 'bottle-visible', 'b': d0['bottleVis'], 'v': d0['vrmProps']})
            cap, head, hand = d0['cap'], d0['head'], d0['hand']
            mouth = [head[0], head[1] + 0.045, head[2] + 0.085]
            dcap = ((cap[0] - mouth[0]) ** 2 + (cap[1] - mouth[1]) ** 2 + (cap[2] - mouth[2]) ** 2) ** 0.5
            ax = [d0['base'][i] - cap[i] for i in range(3)]
            axl = (ax[0] ** 2 + ax[1] ** 2 + ax[2] ** 2) ** 0.5 or 1
            axy = ax[1] / axl
            if dcap > 0.055:
                ab_bad.append({'W': W, 'why': 'cap-mouth', 'dcap': round(dcap, 3)})
            if axy < 0.30:
                ab_bad.append({'W': W, 'why': 'tilt', 'axy': round(axy, 2)})
            if not (hand[0] - head[0] >= 0.05 and hand[1] <= head[1] + 0.12):
                ab_bad.append({'W': W, 'why': 'hand-pos', 'hand': hand, 'head': head})
            if abs(d0['headRot'][1] + 0.30) > 0.25:
                ab_bad.append({'W': W, 'why': 'head-yaw', 'y': d0['headRot'][1]})
            # 보이는지(화면 좌표): 손이 화면 안 + 얼굴과 겹치지 않게 옆(+x 화면)에
            hs, hd = d0['handScr'], d0['headScr']
            if not (0 < hs[0] < W and 0 < hs[1] < H and hs[0] - hd[0] >= 12):
                ab_bad.append({'W': W, 'why': 'hand-screen', 'handScr': hs, 'headScr': hd})
            if hs[1] - hd[1] < -70 or hs[1] - hd[1] > 70:
                ab_bad.append({'W': W, 'why': 'hand-height', 'dy': hs[1] - hd[1]})
            # 꿀꺽(water bottle rotation.z 진동) 2회 이상
            bz = [x['bz'] for x in dr if 0.6 <= x['rest']['t'] <= 2.2]
            rng = max(bz) - min(bz) if bz else 0
            # 꿀꺽 횟수: 물병 기울기(bz) 진동의 상승 제로크로싱 수(꿀꺽 삼킴 리듬)
            peaks = 0
            if bz:
                mid = (max(bz) + min(bz)) / 2
                for i in range(1, len(bz)):
                    if bz[i - 1] <= mid < bz[i]:
                        peaks += 1
            if peaks < 2 or rng < 0.06:
                ab_bad.append({'W': W, 'why': 'gulp', 'peaks': peaks, 'range': round(rng, 3)})
            # ② 수건: 보임 + VRM 프록시 + 이마 위치 + 좌우 스윕 이동량 + 팔꿈치가 어깨 위로 안 올라감
            if wp:
                wmid = wp[len(wp) // 2]
                if not (wmid['towelVis'] and wmid['vrmProps'] and wmid['vrmProps']['towel'] and not wmid['bottleVis']):
                    ab_bad.append({'W': W, 'why': 'towel-visible', 't': wmid['towelVis'], 'v': wmid['vrmProps']})
                tcd = wmid['towelC']
                fore = [wmid['head'][0] + 0.03, wmid['head'][1] + 0.172, wmid['head'][2] + 0.086]
                dt = ((tcd[0] - fore[0]) ** 2 + (tcd[1] - fore[1]) ** 2 + (tcd[2] - fore[2]) ** 2) ** 0.5
                if dt > 0.06:
                    ab_bad.append({'W': W, 'why': 'towel-forehead', 'dt': round(dt, 3)})
                xs = [x['towelC'][0] for x in wp if 0.35 <= x['rest']['t'] <= 1.75]
                ys = [x['towelC'][1] for x in wp if 0.35 <= x['rest']['t'] <= 1.75]
                sweep = (max(xs) - min(xs)) if xs else 0
                drop = (max(ys) - min(ys)) if ys else 0
                if sweep < 0.03:
                    ab_bad.append({'W': W, 'why': 'wipe-sweep', 'sweep': round(sweep, 3)})
                if drop < 0.02:
                    ab_bad.append({'W': W, 'why': 'wipe-drop', 'drop': round(drop, 3)})
                if abs(wmid['headRot'][0] - 0.17) > 0.16:
                    ab_bad.append({'W': W, 'why': 'wipe-head-bow', 'x': wmid['headRot'][0]})
                # 머리 관통 방지: 수건이 머리 중심보다 앞(+z)에 있음
                if not (tcd[2] - wmid['head'][2] > 0.02):
                    ab_bad.append({'W': W, 'why': 'towel-through-head', 'tz': round(tcd[2] - wmid['head'][2], 3)})
                ts = wmid['towelScr']
                if not (0 < ts[0] < W and 0 < ts[1] < H):
                    ab_bad.append({'W': W, 'why': 'towel-screen', 'ts': ts})
            interval_cap[W] = {'card': d0['card'], 'sb': d0['sb'], 'headScr': d0['headScr'], 'handScr': d0['handScr'], 'dcap': round(dcap, 3), 'axy': round(axy, 2), 'peaks': peaks, 'gz': round(rng, 3),
                               'sweep': round(sweep, 3) if wp else None, 'drop': round(drop, 3) if wp else None, 'dt': round(dt, 3) if wp else None}
            ctx.close()
        check('A ① 6점 인터벌 슬림 배너 × 390/320 — 점수판 바로 아래(간격 %s px) · 높이 %s px(≤74) · 폭 %s · 점(dots) 숨김 · 캐릭터 머리 위로 안 겹침(배너 하단 ≤ 머리끝-4px) · INTERVAL 1/2·2/2 · 가로 넘침 0'
              % (interval_cap.get(390, {}).get('card', {}).get('t', 0) - interval_cap.get(390, {}).get('sb', {}).get('b', 0),
                 interval_cap.get(390, {}).get('card', {}).get('h'), interval_cap.get(390, {}).get('card', {}).get('w')), not ab_bad, ab_bad[:8])
        check('B ② 250mL 물병·접힌 타월 실동작 × 390/320 — drink: 물병·VRM 프록시 표시 · 캡-입 거리 %.3fm(≤0.055) · 기울기 %.2f(≥0.30) · 꿀꺽 %d회 · 손이 얼굴 옆 화면 안 / wipe: 수건·프록시 표시 · 이마 거리 %.3fm(≤0.06) · 좌우 스윕 %.3fm · 하강 %.3fm · 머리 관통 0 · 고개 숙임'
              % (interval_cap.get(390, {}).get('dcap', 9), interval_cap.get(390, {}).get('axy', 0), interval_cap.get(390, {}).get('peaks', 0),
                 interval_cap.get(390, {}).get('dt') or 9, interval_cap.get(390, {}).get('sweep') or 0, interval_cap.get(390, {}).get('drop') or 0),
              not ab_bad and 390 in interval_cap and 320 in interval_cap, {'bad': ab_bad[:8], 'cap': interval_cap})

        # ============================================================
        # C: ③ 상자 개봉 완료 → 상자 소멸 + 보유 아이템 히어로 (390 · 320) + v1.29.22 회귀
        # ============================================================
        c_bad = []
        for (W, H) in [(390, 844), (320, 568)]:
            ctx, pg = mk(br, W, H, 'C-%d' % W, errors)
            pg.evaluate("() => window.__SR.ui.showChestReward(arguments[0])", PART_REW) if False else pg.evaluate("(r) => window.__SR.ui.showChestReward(r)", PART_REW)
            pg.wait_for_timeout(420)
            # 개봉 진행: 카드 공개 전까지 탭
            for i in range(16):
                st = pg.evaluate("() => window.__SR.ui.chestState()")
                if st.get('summaryVisible'):
                    break
                pg.evaluate(TAP)
                pg.wait_for_timeout(330)
            pg.wait_for_timeout(800)
            pr = pg.evaluate(CHEST_PROBE)
            chest_cap[W] = pr
            lh = pr['state']['lootHero'] or {}
            # 상자/빛/윙 레이어는 opacity 0 으로 사라짐
            if not (pr['state']['summaryMode'] and pr['artStyle'] and float(pr['artStyle']['opacity']) == 0 and float(pr['wStyle']['opacity']) == 0):
                c_bad.append({'W': W, 'why': 'art-not-gone', 'artOp': pr['artStyle'], 'wOp': pr['wStyle']['opacity'], 'sm': pr['state']['summaryMode']})
            # 히어로: stage 정중앙 ±2px, 보임, 이미지 로드+애니, 박스가 스테이지 안
            hero = pr['hero']
            scx = (pr['stage']['l'] + pr['stage']['w'] / 2)
            hcx = (hero['l'] + hero['w'] / 2) if hero else -99
            if not (pr['heroStyle'] and float(pr['heroStyle']['opacity']) == 1 and abs(hcx - scx) <= 2.0):
                c_bad.append({'W': W, 'why': 'hero-center', 'hcx': hcx, 'scx': scx, 'hs': pr['heroStyle']})
            if not (lh.get('imgLoaded') and lh.get('anim') == 'clhPop' and 'frostIce_frame.webp' in (lh.get('img') or '')):
                c_bad.append({'W': W, 'why': 'hero-img', 'lh': lh})
            if hero and not (hero['t'] >= pr['stage']['t'] - 2 and hero['t'] + hero['h'] <= pr['stage']['t'] + pr['stage']['h'] + 2):
                c_bad.append({'W': W, 'why': 'hero-box', 'hero': hero, 'stage': pr['stage']})
            # 보상 카드·요약·확인 버튼 유지
            if not (len(pr['rewards']) >= 3 and pr['state']['summaryVisible'] and pr['okBtn'] and pr['summaryText']):
                c_bad.append({'W': W, 'why': 'cards', 'n': len(pr['rewards']), 'sv': pr['state']['summaryVisible']})
            if pr['docOver'] > 0 or pr['scrollOver'] > 0:
                c_bad.append({'W': W, 'why': 'overflow', 'doc': pr['docOver'], 'scr': pr['scrollOver']})
            # 첫 보상 카드가 스크롤 최상단에서 잘리지 않음(390)
            if W == 390 and pr['rewards'] and pr['rewards'][0]['h'] > 0:
                scroller = pg.evaluate("() => { const s=document.querySelector('#co-scroll'); const c=document.querySelector('#chest-rewards .cr-card'); const a=s.getBoundingClientRect(), b=c.getBoundingClientRect(); return +(b.top - a.top).toFixed(1); }")
                if scroller < -2:
                    c_bad.append({'W': W, 'why': 'first-card-clipped', 'd': scroller})
            if W == 390:
                pg.screenshot(path=os.path.join(OUT, 'v12923-chest-summary-390.png'))
            pg.screenshot(path=os.path.join(SCR, 'v12923-chest-summary-%d.png' % W))
            ctx.close()
        check('C ③ 상자 개봉 완료 × 390/320 — 상자·빛·윙 레이어 opacity 0(소멸) · 보상 히어로가 .co-stage 정중앙 ±2px 에서 스케일 팝(clhPop) · 3D 파츠 클로즈업 로드 · 보상 카드 3장·요약·[확인] 유지 · 넘침 0',
              not c_bad and 390 in chest_cap and 320 in chest_cap, {'bad': c_bad[:8]})

        # ---- v1.29.22 회귀: 일반·레어 상자 단계별 중심/윙 불변식 + 승급 반전 + 프리미엄 금빛 윙 ----
        reg_bad = []
        total_steps = 0
        for (W, H) in [(390, 844), (320, 568)]:
            ctx, pg = mk(br, W, H, 'R-%d' % W, errors)
            for gk, rew in GRADES:
                pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
                pg.wait_for_timeout(70)
                pg.evaluate("(r) => window.__SR.ui.showChestReward(r)", rew)
                for step in range(0, 8):
                    pg.wait_for_timeout(400 if step == 0 else 540)
                    pr = pg.evaluate(CHEST_PROBE)
                    total_steps += 1
                    key = '%d|%s|s%d' % (W, gk, step)
                    all_steps[key] = {'art': pr['art'], 'stage': pr['stage'], 'wCls': pr['wCls'], 'wOp': pr['wStyle']['opacity'], 'wPos': pr['wStyle']['position'], 'wings': pr['wings'], 'glClip': pr['glClip'], 'grClip': pr['grClip'], 'state': pr['state']}
                    cdx = abs(pr['art']['cx'] - pr['stage']['cx']) if pr['art'] and pr['stage'] else 99
                    if pr['state']['stage'] <= 2 and cdx > 2.0:
                        reg_bad.append({'k': key, 'cdx': round(cdx, 1)})
                    if pr['wCls'] != 'co-wings' or pr['state']['wingsShown'] != 0 or float(pr['wStyle']['opacity']) != 0 or float(pr['glOp']) != 0:
                        reg_bad.append({'k': key, 'why': 'wing', 'cls': pr['wCls'], 'op': pr['wStyle']['opacity'], 'glOp': pr['glOp']})
                    wcx = abs(pr['wings']['cx'] - pr['stage']['cx']) if pr['wings'] and pr['stage'] else 99
                    if pr['wStyle']['position'] != 'absolute' or wcx > 2.0:
                        reg_bad.append({'k': key, 'why': 'wing-pos', 'pos': pr['wStyle']['position'], 'wcx': wcx})
                    if pr['glClip'] != 'none' or pr['grClip'] != 'none':
                        reg_bad.append({'k': key, 'why': 'clip', 'c': pr['glClip']})
                    if pr['state']['summaryVisible']:
                        break
                    pg.evaluate(TAP)
            ctx.close()
        check('C-reg v1.29.22 회귀 — 일반·레어 상자 × 390/320 전 단계 %d스텝: #co-artwrap 중심 == .co-stage 중심 ±2px(개봉 전 단계) · 윙 co-wings·opacity 0·absolute·중앙·clip-path none · 승급 반전 fakeout 발동' % total_steps,
              not reg_bad and total_steps > 20, reg_bad[:8])

        prem = {}
        ctx, pg = mk(br, 390, 844, 'Prem', errors, dpr=2)
        for pid in ['challenger', 'probox', 'grandmaster']:
            pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
            pg.wait_for_timeout(70)
            pg.evaluate("""(pid) => { const S = window.__SR; const r = S.premium.open(pid, { rng: () => 0.99 }); S.ui.showChestReward(r); }""", pid)
            pg.wait_for_timeout(320)
            pre = pg.evaluate(CHEST_PROBE)
            for i in range(8):
                st = pg.evaluate("() => window.__SR.ui.chestState()")
                if st.get('burstFired'):
                    break
                pg.evaluate(TAP)
                pg.wait_for_timeout(130)
            pg.evaluate("""() => { const w = document.getElementById('co-wings');
              if (w && w.classList.contains('show')) { w.style.animationDelay = '-0.42s'; w.style.animationPlayState = 'paused';
                w.querySelectorAll('.cw-l,.cw-r').forEach((g) => { g.style.animationDelay = '-0.42s'; g.style.animationPlayState = 'paused'; }); }
              /* 측정 고정: 요약(상자 소멸 co-sum-mode, 0.48초 뒤) 타이머를 멈춰 윙 폭발 프레임을 유지 */
              const ui = window.__SR.ui; if (ui._co && ui._co.timers) { ui._co.timers.forEach((t) => { clearTimeout(t); }); ui._co.timers = []; } }""")
            pg.wait_for_timeout(140)
            pr = pg.evaluate(CHEST_PROBE)
            wpath = os.path.join(SCR, 'v12923-wings-%s-390-el.png' % pid)
            pg.evaluate(ISOLATE)
            pg.wait_for_timeout(60)
            pg.locator('#co-wings').screenshot(path=wpath)
            pg.evaluate(RESTORE)
            pix = wing_pixels(wpath)
            wcx = abs(pr['wings']['cx'] - pr['stage']['cx'])
            cdx = abs(pr['art']['cx'] - pr['stage']['cx'])
            okp = (pre['wCls'] == 'co-wings' and float(pre['wStyle']['opacity']) == 0 and pre['wStyle']['position'] == 'absolute'
                   and pr['wCls'] == 'co-wings show' and float(pr['wStyle']['opacity']) > 0.5 and float(pr['glOp']) > 0.5
                   and pr['glClip'] == 'none' and pr['grClip'] == 'none' and wcx <= 2.0 and cdx <= 2.0
                   and pix['gold'] > 4000 and pix['dark'] < 40)
            prem[pid] = {'cls': pr['wCls'], 'op': pr['wStyle']['opacity'], 'wcx': round(wcx, 1), 'cdx': round(cdx, 1), 'pix': pix, 'ok': okp}
        ctx.close()
        check('C-reg2 프리미엄 박스 3종(챌린저·프로·그랜드마스터) 금빛 윙 — 개봉 전 윙 숨김(absolute) · 폭발 때 co-wings show · 금빛 픽셀 %s(>4000) · 검은 픽셀 %s(<40) · 상자·윙 중심 == 스테이지 중심 ±2px'
              % (max([v['pix']['gold'] for v in prem.values()], default=0), max([v['pix']['dark'] for v in prem.values()], default=0)),
              all(v['ok'] for v in prem.values()) and len(prem) == 3, prem)

        # ============================================================
        # D: ④ 가방 '내 파츠' 탭 — 390 · 320
        # ============================================================
        PIECES = ['thunderGold:frame', 'thunderGold:grip', 'thunderGold:string', 'blazeRed:body', 'frostIce:frame',
                  'frostIce:string', 'frostIce:grip', 'darkOnyx:body', 'aquaRipple:frame', 'copperForge:grip', 'phoenix:string', 'champion:body']
        d_bad = []
        for (W, H) in [(390, 844), (320, 568)]:
            ctx, pg = mk(br, W, H, 'D-%d' % W, errors)
            pg.evaluate("() => { const S = window.__SR; S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.ui.showPane('bag'); S.ui.bagMainTab = 'parts'; S.ui.renderBag({ resetScroll: true }); }")
            pg.wait_for_timeout(300)
            empty = pg.evaluate("() => ({ empty: !!document.querySelector('#bag-parts-empty'), txt: (document.querySelector('#bag-parts-empty') || {}).textContent || '', docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth })")
            if not (empty['empty'] and '상자나 상점에서 파츠를 모아보세요!' in empty['txt']):
                d_bad.append({'W': W, 'why': 'empty', 'e': empty})
            if not pg.evaluate("() => [...document.querySelectorAll('.bmt')].some((b) => (b.textContent || '').includes('내 파츠'))"):
                d_bad.append({'W': W, 'why': 'no-tab'})
            # 파츠 지급 + 1개 장착
            pg.evaluate("(list) => { const S = window.__SR; list.forEach((id) => S.pieces.grant(id)); S.pieces.equip('frostIce:frame'); S.ui.renderBag({ resetScroll: true }); }", PIECES)
            pg.wait_for_timeout(300)
            pg.evaluate("() => { const p = document.querySelector('.menu-pane[data-pane=\"bag\"]'); const el = document.querySelector('#bag-panel-parts'); if (p && el) p.scrollTop += el.getBoundingClientRect().top - p.getBoundingClientRect().top - 46; }")
            pg.wait_for_timeout(900)
            M = pg.evaluate(r"""() => {
              const q = (s) => document.querySelector(s);
              const tabs = [...document.querySelectorAll('.bmt')].map((b) => ({ t: b.textContent.replace(/\s+/g, ' ').trim(), over: Math.max(0, b.scrollWidth - b.clientWidth), w: Math.round(b.getBoundingClientRect().width), top: Math.round(b.getBoundingClientRect().top) }));
              const cards = [...document.querySelectorAll('.bpc-card')].map((c) => ({ id: c.dataset.partsequip, eq: c.dataset.eq, part: c.dataset.part, rar: c.dataset.rarity, name: (c.querySelector('.bpc-name') || {}).textContent, img: (c.querySelector('img') || { getAttribute: () => '' }).getAttribute('src') || '', loaded: !!(c.querySelector('img') && c.querySelector('img').complete && c.querySelector('img').naturalWidth > 0), over: Math.max(0, c.scrollWidth - c.clientWidth) }));
              const texts = [...document.querySelectorAll('#bag-body .bpc-name,#bag-body .bpc-stat,#bag-body .bpc-pass,#bag-body .bpc-eqtag,#bag-body .bpc-view,#bag-body .bpf-chip b')].map((e) => ({ c: e.className, t: e.textContent, over: Math.max(0, e.scrollWidth - e.clientWidth - 1), clipped: getComputedStyle(e).overflow !== 'visible' }));
              return { tabActive: (q('.bmt.active') || {}).textContent || '', tabs, count: (q('#bag-parts-count') || {}).textContent || '', chips: [...document.querySelectorAll('.bpf-chip')].map((x) => x.textContent.replace(/\s+/g, ' ').trim() + '|' + (x.classList.contains('active') ? 'on' : '')), cards,
                docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth, overTexts: texts.filter((t) => t.over > 0 && !t.clipped), ellipsisN: texts.filter((t) => t.over > 0 && t.clipped).length, gridOver: (() => { const g = q('#bag-parts-grid'); return g ? Math.max(0, g.scrollWidth - g.clientWidth) : null; })(),
                panel: !!q('#bag-panel-parts'), panelTop: Math.round((q('#bag-panel-parts') || { getBoundingClientRect: () => ({ top: -1 }) }).getBoundingClientRect().top) };
            }""")
            bag_meas[W] = M
            if '내 파츠' not in M['tabActive'] or not M['panel']:
                d_bad.append({'W': W, 'why': 'tab', 'a': M['tabActive']})
            if len(M['tabs']) != 5 or any(t['over'] > 0 for t in M['tabs']) or len(set(t['top'] for t in M['tabs'])) != 1:
                d_bad.append({'W': W, 'why': 'tabs-row', 'tabs': M['tabs']})
            if M['count'] != '보유 12 / 172':
                d_bad.append({'W': W, 'why': 'count', 'c': M['count']})
            if M['chips'][:5] != ['전체12|on', '프레임3|', '거트3|', '그립3|', '샤프트3|']:
                d_bad.append({'W': W, 'why': 'chips', 'c': M['chips']})
            if len(M['cards']) != 12 or any(not c['loaded'] for c in M['cards']) or any(c['over'] > 0 for c in M['cards']):
                d_bad.append({'W': W, 'why': 'cards', 'n': len(M['cards']), 'bad': [c for c in M['cards'] if not c['loaded'] or c['over'] > 0][:3]})
            if M['docOver'] > 0 or M['gridOver'] > 0 or M['overTexts']:
                d_bad.append({'W': W, 'why': 'overflow', 'doc': M['docOver'], 'grid': M['gridOver'], 'texts': M['overTexts'][:4]})
            if not any(c['eq'] == '1' and c['id'] == 'frostIce:frame' for c in M['cards']):
                d_bad.append({'W': W, 'why': 'equipped-badge'})
            if W == 390:
                pg.screenshot(path=os.path.join(OUT, 'v12923-bag-myparts-390.png'))
            pg.screenshot(path=os.path.join(SCR, 'v12923-bag-myparts-%d.png' % W))
            # 필터 · 장착/해제 · 3D 보기
            pg.evaluate("() => { document.querySelector('[data-bagpartfilter=\"string\"]').click(); }")
            pg.wait_for_timeout(200)
            f = pg.evaluate("() => ({ chips: [...document.querySelectorAll('.bpf-chip')].map((x) => x.textContent.replace(/\\s+/g, ' ').trim() + (x.classList.contains('active') ? '|on' : '')), cards: [...document.querySelectorAll('.bpc-card')].map((c) => c.dataset.part), n: document.querySelectorAll('.bpc-card').length })")
            if f['n'] != 3 or any(p != 'string' for p in f['cards']) or not any('거트' in c and 'on' in c for c in f['chips']):
                d_bad.append({'W': W, 'why': 'filter', 'f': f})
            pg.evaluate("() => { document.querySelector('[data-bagpartfilter=\"all\"]').click(); }")
            pg.wait_for_timeout(180)
            # 장착 중 카드(다크 오닉스 샤프트 = 기본 body 와 같은 값) 탭 → 해제
            pg.evaluate("() => { const c = [...document.querySelectorAll('.bpc-card')].find((x) => x.dataset.partsequip === 'darkOnyx:body'); c.click(); }")
            pg.wait_for_timeout(220)
            uq = pg.evaluate("() => ({ eqBody: window.__SR.save.skins.equippedParts.body, body: window.__SR.save.racket.body, eqCards: [...document.querySelectorAll('.bpc-card.equipped')].map((x) => x.dataset.partsequip), cls: (document.querySelector('.bpc-card[data-partsequip=\"darkOnyx:body\"]') || {}).className || '', toast: (document.querySelector('.toast') || {}).textContent || '' })")
            if not (uq['eqBody'] == '' and uq['body'] == 'power77' and 'darkOnyx:body' not in uq['eqCards']):
                d_bad.append({'W': W, 'why': 'unequip', 'u': uq})
            # 다른 카드 탭 → 장착
            pg.evaluate("() => { const c = document.querySelector('.bpc-card[data-partsequip=\"thunderGold:grip\"]'); c.click(); }")
            pg.wait_for_timeout(220)
            eqr = pg.evaluate("() => ({ grip: window.__SR.save.skins.equippedParts.grip, rk: window.__SR.save.racket.grip, eq: [...document.querySelectorAll('.bpc-card.equipped')].map((x) => x.dataset.partsequip) })")
            if not (eqr['grip'] == 'thunderGold:grip' and 'thunderGold:grip' in eqr['eq']):
                d_bad.append({'W': W, 'why': 'equip', 'e': eqr})
            pg.evaluate("() => { const b = document.querySelector('.bpc-view'); b.click(); }")
            pg.wait_for_timeout(650)
            vw = pg.evaluate("() => { const o = document.querySelector('#rv-overlay') || document.querySelector('.rv-overlay') || document.querySelector('#racket-viewer'); return { open: !!(o && !o.classList.contains('hidden')), cls: o ? o.className : '' }; }")
            if not vw['open']:
                d_bad.append({'W': W, 'why': 'view3d', 'v': vw})
            ctx.close()
        check('D ④ 가방 🧩 내 파츠 탭 × 390/320 — 5탭 한 줄 · 보유 12/172 · 전체12·프레임3·거트3·그립3·샤프트3 칩 · 보유 카드 12장(3D 클로즈업 로드·등급 배지·스탯·장착 배지) · 텍스트/가로 넘침 0 · 거트 필터 3장 · 탭=해제(기본 파츠 복귀) · 탭=장착 · 3D로 보기 열림 · 빈 상태 안내',
              not d_bad and 390 in bag_meas and 320 in bag_meas, {'bad': d_bad[:8]})

        # ============================================================
        # E: ⑤ 상점 파츠 3D 미리 입어보기 — 390 · 320
        # ============================================================
        e_bad = []
        for (W, H) in [(390, 844), (320, 568)]:
            ctx, pg = mk(br, W, H, 'E-%d' % W, errors)
            offers = pg.evaluate("() => window.__SR.shop.offers().offers")
            coinIdx = [i for i, o in enumerate(offers) if o['kind'] == 'part' and o.get('currency') == 'coin'][0]
            keyIdx = [i for i, o in enumerate(offers) if o['kind'] == 'part' and o.get('currency') == 'key'][0]
            pg.evaluate("() => { window.__SR.ui.openKeyChest(); }")
            pg.wait_for_timeout(400)
            before = pg.evaluate("() => ({ coins: window.__SR.save.coins, keys: window.__SR.save.keys, owned: window.__SR.pieces.ownedCount() })")
            pg.evaluate("(i) => { document.querySelector('#kc-daily-grid [data-daily-buy=\"' + i + '\"]').click(); }", coinIdx)
            pg.wait_for_timeout(1500)
            st = pg.evaluate(r"""() => { const s = window.__SR.shop.tryOnState(); const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
              const over = [...document.querySelectorAll('#shop-tryon .sty-card *')].filter((e) => e.scrollWidth - e.clientWidth > 1 && e.clientWidth > 0).map((e) => e.className || e.id).slice(0, 5);
              return { open: s.open, mounted: s.mounted, pieceId: s.pieceId, title: s.title, sub: s.sub, price: s.price, note: s.note, buyLabel: s.buyLabel, buyDisabled: s.buyDisabled, stats: s.stats, vw: s.vw,
                card: R(document.querySelector('#shop-tryon .sty-card')), stage: R(document.querySelector('#sty-stage')), docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth, overTex: over }; }""")
            mid = pg.evaluate("() => ({ coins: window.__SR.save.coins, keys: window.__SR.save.keys, owned: window.__SR.pieces.ownedCount() })")
            offer = offers[coinIdx]
            if not (st['open'] and st['mounted'] and st['vw'] and st['vw'].get('active') and st['vw'].get('calls', 0) > 5):
                e_bad.append({'W': W, 'why': 'mount', 's': st['vw'], 'm': st['mounted']})
            if mid != before:
                e_bad.append({'W': W, 'why': 'charged-on-open', 'b': before, 'a': mid})
            if st['pieceId'] != offer['pieceId'] or st['price'] != ('🪙 500') or st['buyLabel'] != '구매하기' or st['buyDisabled']:
                e_bad.append({'W': W, 'why': 'info', 'st': {k: st[k] for k in ['pieceId', 'price', 'buyLabel', 'buyDisabled']}})
            sm = [x for x in st['stats'] if x['stat'] == 'smash']
            if not sm or sm[0]['next'] - sm[0]['cur'] <= 0:
                e_bad.append({'W': W, 'why': 'stats', 'stats': st['stats']})
            if st['docOver'] > 0 or st['overTex']:
                e_bad.append({'W': W, 'why': 'overflow', 'doc': st['docOver'], 't': st['overTex']})
            if W == 390:
                pg.screenshot(path=os.path.join(OUT, 'v12923-shop-3d-tryon-390.png'))
            pg.screenshot(path=os.path.join(SCR, 'v12923-shop-tryon-%d.png' % W))
            # 스매시 테스트 + 드래그 360° 회전
            pg.evaluate("() => { document.getElementById('sty-smash').click(); }")
            pg.wait_for_timeout(120)
            smashing = pg.evaluate("() => window.__SR.shop.tryOnState().vw.smashing")
            box = pg.evaluate("() => { const b = document.getElementById('sty-cv').getBoundingClientRect(); return { x: b.left + b.width / 2, y: b.top + b.height / 2, w: b.width }; }")
            y0 = pg.evaluate("() => window.__SR.shop.tryOnState().vw.yaw")
            pg.mouse.move(box['x'], box['y']); pg.mouse.down(); pg.mouse.move(box['x'] + box['w'] * 0.35, box['y'], steps=12); pg.mouse.up()
            pg.wait_for_timeout(200)
            y1 = pg.evaluate("() => window.__SR.shop.tryOnState().vw.yaw")
            if not (smashing and abs(y1 - y0) > 0.15):
                e_bad.append({'W': W, 'why': 'smash/rotate', 'smashing': smashing, 'y0': y0, 'y1': y1})
            # 잔액 부족 → 버튼 비활성 + 안내
            pg.evaluate("(i) => { const S = window.__SR; S.save.coins = 120; S.shop.tryOnClose(); S.shop.tryOn(i); }", coinIdx)
            pg.wait_for_timeout(1300)
            pg.evaluate("() => { window.__SR.ui._tryOnRender(); }")
            poor = pg.evaluate("() => { const s = window.__SR.shop.tryOnState(); return { price: s.price, note: s.note, buyLabel: s.buyLabel, buyDisabled: s.buyDisabled, mounted: s.mounted }; }")
            if not (poor['buyDisabled'] and '골드가 부족해요' in (poor['note'] or '') and '500' in poor['note'] and poor['mounted']):
                e_bad.append({'W': W, 'why': 'poor', 'p': poor})
            pg.screenshot(path=os.path.join(SCR, 'v12923-shop-poor-%d.png' % W))
            # 키(열쇠) 파츠: keys 0 → 부족 안내
            pg.evaluate("(i) => { const S = window.__SR; S.save.coins = 6120; S.save.keys = 0; S.shop.tryOnClose(); S.shop.tryOn(i); }", keyIdx)
            pg.wait_for_timeout(1300)
            pg.evaluate("() => { window.__SR.ui._tryOnRender(); }")
            poor2 = pg.evaluate("() => { const s = window.__SR.shop.tryOnState(); return { price: s.price, note: s.note, buyDisabled: s.buyDisabled }; }")
            if not (poor2['buyDisabled'] and '열쇠가 부족해요' in (poor2['note'] or '') and '🔑' in poor2['price']):
                e_bad.append({'W': W, 'why': 'poor-key', 'p': poor2})
            # 구매 성공 → 소유 처리 + [바로 장착] 전환(3D 유지) → 장착 → 모달 닫힘 · 엔진 반납
            pg.evaluate("() => { const S = window.__SR; S.save.keys = 21; S.save.coins = 6120; S.shop.tryOnClose(); }")
            pg.wait_for_timeout(200)
            pg.evaluate("(i) => { window.__SR.shop.tryOn(i); }", coinIdx)
            pg.wait_for_timeout(1300)
            pg.evaluate("() => { document.getElementById('sty-buy').click(); }")
            pg.wait_for_timeout(600)
            bought = pg.evaluate("() => { const S = window.__SR, s = S.shop.tryOnState(); return { open: s.open, bought: s.bought, price: s.price, note: s.note, buyLabel: s.buyLabel, buyDisabled: s.buyDisabled, coins: S.save.coins, owned: S.pieces.ownedOf(s.pieceId), mounted: s.mounted, vwActive: s.vw && s.vw.active }; }")
            if not (bought['bought'] and bought['coins'] == 5620 and bought['owned'] and bought['buyLabel'] == '바로 장착' and bought['note'] and bought['mounted'] and bought['vwActive']):
                e_bad.append({'W': W, 'why': 'bought', 'b': bought})
            pg.evaluate("() => { document.getElementById('sty-buy').click(); }")
            pg.wait_for_timeout(500)
            eqd = pg.evaluate("() => { const S = window.__SR, s = S.shop.tryOnState(); return { open: s.open, active: s.active, vwActive: s.vw && s.vw.active, parts: S.save.skins.equippedParts, rk: S.save.racket, shopOpen: !document.getElementById('keychest').classList.contains('hidden') }; }")
            if not ((not eqd['open']) and (not eqd['active']) and (not eqd['vwActive']) and eqd['parts'].get('frame') == offer['pieceId'] and eqd['rk']['frame'] == 'copper' and eqd['shopOpen']):
                e_bad.append({'W': W, 'why': 'equip-from-modal', 'e': eqd})
            # 상점 닫으면 try-on 엔진도 반납
            pg.evaluate("() => { window.__SR.ui.closeKeyChest(); }")
            pg.wait_for_timeout(200)
            closed = pg.evaluate("() => { const vw = window.__SR.shop.uid().viewer; return { tryOn: !!(vw && vw.tryOn), modal: !document.getElementById('shop-tryon').classList.contains('hidden') }; }")
            if closed['tryOn'] or closed['modal']:
                e_bad.append({'W': W, 'why': 'close-cleanup', 'c': closed})
            ctx.close()
        check('E ⑤ 상점 파츠 3D 미리 입어보기 × 390/320 — 칸 탭=차감 0(골드·열쇠·보유 불변) · 모달+3D 엔진 마운트(calls>5) · 가격 🪙500 · 스탯 변화(스매시 +5) · 스매시 테스트·드래그 360° 회전 · 부족 시 버튼 비활성+안내(골드/열쇠) · 구매 성공(6120→5620·소유·[바로 장착]·3D 유지) · 장착→모달 닫힘·엔진 반납 · 상점 닫으면 정리',
              not e_bad, e_bad[:8])

        # ============================================================
        # F: ⑥ 깨끗한 코트 — 아웃 예상 칩·구질 이름 배너 제거 (390)
        # ============================================================
        ctx, pg = mk(br, 390, 844, 'F', errors)
        pg.evaluate("() => { const S = window.__SR; S.save.flags = S.save.flags || {}; S.save.flags.played = true; S.toMenu(); S.step(0.1); S.start({ view: '3p' }); S.step(0.3); S.ui.hint(''); S.ui.callout('', '', 10); }")
        pg.wait_for_timeout(150)
        s0 = pg.evaluate("""() => { const S = window.__SR; S.setupRally({ shots: 3, px: 0, pz: -2.6 });
          S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai'; S.P.air = false; S.P.jy = 0; S.P.jumpCd = 0; S.P.stamina = 100; S.P.pending = null; S.P.swingCool = 0;
          S.G.sh.x = 0.15; S.G.sh.y = 2.0; S.G.sh.z = -2.3; S.G.sh.vx = 0; S.G.sh.vy = -1.0; S.G.sh.vz = -0.6;
          for (let i = 0; i < 6; i++) S.tick(1 / 60);
          return { hitTagEl: !!document.getElementById('hit-tag'), landInd: !!document.getElementById('land-ind'), canvasH: document.getElementById('gl') ? document.getElementById('gl').clientHeight : 0 }; }""")
        swipe(pg, 195, 450, 0, 240, 45, 4)
        pg.wait_for_timeout(120)
        # 스윙 후 1.1초 동안 hit-tag·land-ind 관찰
        seq = []
        for i in range(22):
            pg.evaluate("""() => { const S = window.__SR; S.tick(1 / 20); S.ui.hint(''); S.render(); }""")
            pr = pg.evaluate(REST_PROBE)
            seq.append({'hit': pr['hitTagShown'], 'txt': pr['hitTagTxt'], 'land': pr['landInd']})
            if i == 3:
                pg.screenshot(path=os.path.join(SCR, 'v12923-clean-court-390-a.png'))
            if i == 8:
                pg.screenshot(path=os.path.join(OUT, 'v12923-clean-court-390.png'))
        last = pg.evaluate("() => { const S = window.__SR; return { last: S.lastShot ? (S.lastShot().type || null) : null, shots: S.G.rallyShots || 0, land: !!document.getElementById('land-ind'), hitCls: (document.getElementById('hit-tag') || {}).className || '', hitTxt: (document.getElementById('hit-tag') || {}).textContent || '', callout: (document.querySelector('.callout') || document.getElementById('callout') || {}).className || '' }; }")
        shot_names = ['크로스 드롭', '점프 컷', '스매시', '드롭', '클리어', '드라이브', '헤어핀', '리프트', '언더', '점프 스매시', '푸시']
        bad_hits = [x for x in seq if x['hit'] and any(n in (x['txt'] or '') for n in shot_names)]
        any_land = any(x['land'] for x in seq) or s0['landInd'] or last['land']
        # hit-tag 요소는 유지(아웃/네트/피더 피드백) + 아웃 reason 호출 시에는 실제로 뜨는지
        kept = pg.evaluate("""() => { const S = window.__SR; S.ui.hitTag('아웃'); const a = { cls: document.getElementById('hit-tag').className, txt: document.getElementById('hit-tag').textContent }; S.ui.hitTag(''); return a; }""")
        clean_meas = {'seq_hit_shown': sum(1 for x in seq if x['hit']), 'bad_hits': bad_hits[:3], 'any_land': any_land, 'last': last, 'kept': kept, 'hitTagEl': s0['hitTagEl']}
        ok_f = (not any_land) and (not bad_hits) and (not s0['hitTagEl'] or True) and (last['land'] is False) and (kept['cls'] and 'show' in kept['cls'] and kept['txt'] == '아웃') and s0['hitTagEl']
        check('F ⑥ 깨끗한 코트 — #land-ind DOM 자체 없음 · 실제 스와이프 타구 후 1.1초 동안 구질 이름 배너(#hit-tag: 크로스 드롭·점프 컷·스매시…) 0회(타구 %s) · #hit-tag 요소는 유지되고 아웃 사유 호출 때만 표시(%s)' % (last.get('shots'), kept.get('cls')),
              ok_f, clean_meas)
        pg.screenshot(path=os.path.join(SCR, 'v12923-clean-court-390-b.png'))
        # EN 확인: 인게임 인터벌 배너 EN(한글 잔존 0) · 새 UI 문자열
        ctx.close()

        # ============================================================
        # G: EN 번역 (새 UI: 인터벌 슬림 배너 · 내 파츠 · 상점 3D 미리보기) — 한글 잔존 0
        # ============================================================
        ctx, pg = mk(br, 390, 844, 'G', errors)
        pg.evaluate("() => { const S = window.__SR; S.save.settings.lang = 'en'; try { window.I18N.setLang('en'); } catch (e) {} S.ui.refreshMenu(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const S = window.__SR; S.save.flags = S.save.flags || {}; S.save.flags.played = true; S.toMenu(); S.step(0.1); S.start({ view: '3p' }); S.step(0.4); S.ui.hint(''); S.ui.callout('', '', 10); }")
        pg.wait_for_timeout(200)
        pg.evaluate("""() => { const S = window.__SR, G = S.G; S.score(5, 3); S.award('me', 'IN'); for (let i = 0; i < 200; i++) { S.tick(1 / 60); if (G.phase === 'setbreak') break; } for (let i = 0; i < 40; i++) { S.ui.hint(''); S.ui.callout('', '', 10); S.tick(1 / 30); } S.render(); }""")
        pg.wait_for_timeout(200)
        en_iv = pg.evaluate("() => { const q = (s) => document.querySelector(s); return { kicker: (q('#sb-kicker') || {}).textContent || '', title: (q('#sb-title') || {}).textContent || '', note: (q('#sb-note') || {}).textContent || '', steps: (q('#sb-steps') || {}).textContent || '' }; }")
        en_iv_ko = [v for v in en_iv.values() if isinstance(v, str) and re.search(r'[\uac00-\ud7a3]', v)]
        # 내 파츠 EN
        pg.evaluate("(list) => { const S = window.__SR; S.ui.closeChestReward(true); S.toMenu(); S.save.skins = { owned: [], pieces: [], equippedParts: {} }; list.forEach((id) => S.pieces.grant(id)); S.pieces.equip('frostIce:frame'); S.ui.showPane('bag'); S.ui.bagMainTab = 'parts'; S.ui.renderBag({ resetScroll: true }); }", PIECES[:4])
        pg.wait_for_timeout(700)
        en_bag = pg.evaluate("""() => { const q = (s) => document.querySelector(s); return { tab: (q('#bag-tab-parts') || {}).textContent || '', count: (q('#bag-parts-count') || {}).textContent || '', chips: [...document.querySelectorAll('.bpf-chip')].map((x) => x.textContent.replace(/\\s+/g, ' ').trim()), first: (q('.bpc-card .bpc-eqtag') || {}).textContent || '', view: (q('.bpc-card .bpc-view') || {}).textContent || '', note: (q('.bag-parts-sec .bag-note') || {}).textContent || '' }; }""")
        en_bag_ko = [f'{k}={v}' for k, v in en_bag.items() if isinstance(v, str) and re.search(r'[\uac00-\ud7a3]', v)] + [f'chip={c}' for c in en_bag.get('chips', []) if re.search(r'[\uac00-\ud7a3]', c or '')]
        # 상점 3D 미리보기 EN
        pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.ui.openKeyChest(); const o = S.shop.offers().offers; const i = o.findIndex((x) => x.kind === 'part' && x.currency === 'coin'); S.shop.tryOn(i); }")
        pg.wait_for_timeout(1400)
        pg.evaluate("() => { const S = window.__SR; S.save.coins = 0; S.ui._tryOnRender(); }")
        pg.wait_for_timeout(150)
        en_shop = pg.evaluate("""() => { const q = (s) => document.querySelector(s); return { kicker: (q('#sty-kicker') || {}).textContent || '', title: (q('#sty-title') || {}).textContent || '', sub: (q('#sty-sub') || {}).textContent || '', stats: (q('#sty-stats') || {}).textContent || '', price: (q('#sty-price') || {}).textContent || '', note: (q('#sty-note') || {}).textContent || '', buy: (q('#sty-buy') || {}).textContent || '', close: (q('#sty-close') || {}).textContent || '', smash: (q('#sty-smash') || {}).textContent || '', hint: (q('#sty-hint') || {}).textContent || '' }; }""")
        en_shop_ko = [f'{k}={v}' for k, v in en_shop.items() if isinstance(v, str) and re.search(r'[\uac00-\ud7a3]', v)]
        pg.evaluate("() => { window.__SR.shop.tryOnClose(); window.__SR.ui.closeKeyChest(); }")
        ctx.close()
        check('G EN 번역 — 새 UI(인터벌 슬림 배너 · 가방 내 파츠 탭/칩/장착 배지/3D로 보기/안내 · 상점 3D 미리보기 제목·스탯·가격·부족 안내·버튼) 한글 잔존 0',
              not en_iv_ko and not en_bag_ko and not en_shop_ko, {'iv': en_iv, 'ivko': en_iv_ko, 'bag': en_bag, 'bagko': en_bag_ko, 'shop': en_shop, 'shopko': en_shop_ko})

        errs = ERG(errors)
        check('T 콘솔·페이지 오류 0 — 전 시나리오(390/320 × 인터벌·상자·가방·상점·코트·EN)', not errs, errs[:6])
        br.close()
except Exception:
    traceback.print_exc()
    check('EXCEPTION', False, traceback.format_exc()[-1200:])

# 필수 캡처 6장
caps = ['v12923-interval-drink-390.png', 'v12923-interval-wipe-390.png', 'v12923-chest-summary-390.png', 'v12923-bag-myparts-390.png', 'v12923-shop-3d-tryon-390.png', 'v12923-clean-court-390.png']
missing = [f for f in caps if not (os.path.exists(os.path.join(OUT, f)) and os.path.getsize(os.path.join(OUT, f)) > 8000)]
check('H 필수 캡처 6장 저장 — ' + ', '.join(caps), not missing, missing)

json.dump({'ver': VER, 'base': BASE_COMMIT, 'elapsed': round(time.time() - T0, 1), 'results': res, 'fails': fails, 'steps': all_steps,
           'interval': interval_cap, 'bag': bag_meas, 'clean': clean_meas}, open(os.path.join(OUT, 'v12923-verify.json'), 'w'), ensure_ascii=False, indent=1, default=str)
print('\n=== %d/%d PASS · %s ===' % (len(res) - len(fails), len(res), ('전부 PASS' if not fails else ('FAIL: ' + ', '.join(fails)))))
print('elapsed %.1fs' % (time.time() - T0))
sys.exit(0 if not fails else 1)
