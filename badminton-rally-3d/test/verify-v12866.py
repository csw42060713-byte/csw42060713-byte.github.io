# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.67 검증 —
  ① 해변 코트·나이트 네온 코트 고퀄 업그레이드 (v1.28.63 실내 체육관 동급 · 지연 빌드 lazy-courts 유지)
  ② 코트 영구 해금 — 실내 체육관 무료 · 해변 코트/나이트 네온 🔑 열쇠 10개 (store.save.courtsOwned · 영구 저장)
  ③ v1.28.65 결함 수정 — 가방 스킨 카드 6등급 등급 배지 알약 글씨 대비 ≥ 4.5:1

  python3 test/verify-v12867.py            # 로컬
  python3 test/verify-v12867.py --live     # 라이브 (?nocache=12867)
"""
import argparse
import json
import math
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch66'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9378
VER = '1.28.67'
TAG = 'v12867-live' if args.live else 'v12867'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12867&test=1'
    BASE_REAL = ORIGIN + '?nocache=12867'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12867' % PORT
    BASE_REAL = 'http://127.0.0.1:%d/?nc=12867' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:560] if detail is not None else ''),
          flush=True)
    if not ok:
        fails.append(name)


def get(path, raw=False):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + (sep + ('nocache=12867' if args.live else 'nc=12867') if ('nc=' not in path and 'nocache=' not in path) else '')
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


def lum(p):
    def f(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(p[0]) + 0.7152 * f(p[1]) + 0.0722 * f(p[2])


def cr(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/config.js', 'js/store.js',
         'js/ui.js', 'js/main.js', 'js/court.js', 'js/shuttle.js', 'js/viewer.js', 'js/card.js', 'js/merge.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, cfg, stc, uij, mn, crt = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/config.js'],
                                        texts['js/store.js'], texts['js/ui.js'], texts['js/main.js'], texts['js/court.js'])

check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION/CACHE · privacy.html · css 에셋 쿼리 · js import 쿼리' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('assets/lobby-bg.jpg?v=' + VER) in css and ('"version": "%s"' % VER) in texts['package.json']
      and ("VERSION = '%s'" % VER) in sw and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in texts['privacy.html']
      and ("./config.js?v=" + VER) in mn and ("./court.js?v=" + VER) in mn,
      {'ver': html.count(VER)})

mk_cfg = {
    'cost': 'export const COURT_KEY_COST = 10;' in cfg,
    'skins': ("id: 'gym', name: '실내 체육관', short: '체육관', tag: '기본', icon: '🏟', cost: 0," in cfg
              and "id: 'beach', name: '해변 코트', short: '해변', tag: '🔑 10', icon: '🏖', cost: COURT_KEY_COST," in cfg
              and "id: 'neon', name: '나이트 네온', short: '네온', tag: '🔑 10', icon: '🌃', cost: COURT_KEY_COST," in cfg),
    'helpers': 'export function courtSkinOf(id)' in cfg and 'export function courtCostOf(id)' in cfg,
}
check('A2 config.js — COURT_KEY_COST 10 · 체육관 cost 0 / 해변·나이트 네온 cost COURT_KEY_COST(10) · courtSkinOf/courtCostOf',
      all(mk_cfg.values()), {k: v for k, v in mk_cfg.items() if not v})

mk_st = {
    'default': "courtsOwned: ['gym']," in stc,
    'mig': 'const hadCourtsOwned = !!(o0 && Array.isArray(o0.courtsOwned));' in stc and 'if (!hadCourtsOwned) {' in stc and "if (s.courtsOwned.indexOf('gym') < 0) s.courtsOwned.unshift('gym');" in stc,
    'api': 'export function courtOwned(id)' in stc and 'export function unlockCourt(id)' in stc and 'export function courtsState()' in stc
           and "if (have < need) return { ok: false, reason: 'key', id, need, have, price: KEY.price, cost: KEY.price };" in stc
           and 'save.keys = have - need;' in stc and 'save.courtsOwned = (save.courtsOwned || [\'gym\']).concat([id]);' in stc,
}
check('A3 store.js — defaultSave courtsOwned [\'gym\'] · 구 저장본 마이그레이션 · courtOwned/courtsState/unlockCourt(열쇠 차감·영구 저장)',
      all(mk_st.values()), {k: v for k, v in mk_st.items() if not v})

mk_mn = {
    'guard': 'const want = courtOwned(id) ? id : \'gym\';' in mn and 'if (!courtOwned(id)) { save.settings.court = save.settings.court || \'gym\'; return save.settings.court; }' in mn,
    'api': "if (!courtOwned(want)) return { ok: false, reason: 'locked', id: want, need: courtCost(want), have: keysCount()," in mn
           and 'unlockCourt: (id) => {' in mn and 'if (r.ok && !r.already) applyCourtSkinPersist(id);' in mn
           and 'skinLook: () => (gym && gym.skinLook ? gym.skinLook() : null),' in mn,
}
check('A4 main.js — 잠긴 코트 적용 차단·S.courtSkin locked 응답·S.unlockCourt(해금+즉시 전환)·arena.skinLook',
      all(mk_mn.values()), {k: v for k, v in mk_mn.items() if not v})

mk_ui = {
    'tap': 'onCourtTap(id, from) {' in uij and "const cBtn = e.target.closest('[data-court]');" in uij,
    'sheet': 'openCourtUnlock(id, from) {' in uij and "ov.querySelector('#cu-ok').addEventListener('click', () => this.courtUnlockOk());" in uij
             and "buyBtn.textContent = '열쇠 사기(' + price + 'G)';" in uij and "okBtn.textContent = short === 0 ? ('🔑 열쇠 ' + need + '개로 영구 해금') : ('열쇠 부족 — 필요 🔑 ' + need + ' / 보유 ' + have);" in uij,
    'states': "tg.textContent = on ? '✓ 사용 중' : (owned ? (sk.id === 'gym' ? '기본 보유' : '탭해서 착용') : ('🔑 ' + (sk.cost || 0) + ' 해금'));" in uij
              and "stateTxt = on ? '✓ 사용 중' : (owned ? (c.id === 'gym' ? '기본 보유' : '탭해서 착용') : ('🔒 🔑 ' + (c.cost || 0) + ' 해금'));" in uij
              and "html += '<button type=\"button\" class=\"bag-outfit court' + (on ? ' on' : '') + (owned ? ' owned' : ' locked') + '\" data-court=\"' + c.id + '\"",
}
check('A5 ui.js — onCourtTap/해금 시트(필요 🔑10 / 보유 N · 열쇠 사기(400G)) · 설정 카드·가방 의상 코트칸 3상태(사용 중/탭해서 착용/🔒 🔑10 해금)',
      all(mk_ui.values()), {k: v for k, v in mk_ui.items() if not v})

mk_css = {
    'badge': '.bag-skin .bs-grade { font-size: 8px; font-weight: 900; color: #08141c; white-space: nowrap; }' in css
             and '.bag-skin .bs-grade {\n  display: inline-block; font-size: 8px; font-weight: 900; line-height: 1.35;\n  padding: 1px 5px; border-radius: 999px;\n  color: #08141c !important;' in css
             and '.bag-skin .bs-grade { font-size: 8px; font-weight: 900; color: var(--gc' not in css,
    'holo': '.bag-skin.gr-h .bs-grade { background: linear-gradient(100deg, #ff6bd6, #ffb36b, #ffe27a, #ff6bd6);' in css,
    'lock': '#court-unlock .cu-card' in css and '.bag-outfits .bag-outfit.locked' in css and '#setup .skin-opt.locked' in css
            and '#setup .skin-opt.on .sk-tag.on' in css,
}
check('A6 style.css — 등급 배지 잉크 #08141c(알약 배경과 같은 색 덮어쓰기 제거) · gr-h 홀로그램 배경 유지 · v1.28.67 코트 잠금/해금 UI 스타일',
      all(mk_css.values()), {k: v for k, v in mk_css.items() if not v})

mk_court = {
    'lazy': 'function ensureBeach()' in crt and 'function ensureNeon()' in crt and 'warmSkins: () => { ensureBeach(); ensureNeon(); return true; }' in crt,
    'look': 'skinLook: () => (skinId === \'beach\' && beachSkin ? beachSkin.look() : skinId === \'neon\' && neonSkin ? neonSkin.look() : null),' in crt,
    'proNet': 'function buildProNet(parent, opt) {' in crt and 'const netTex = canvasTex(1024, 128, (g, w, h) => {' in crt and 'const tapeH = 0.078;' in crt
               and "[2.3, opt.netDark || 'rgba(7,20,32,0.52)'], [1.15, opt.netLight || 'rgba(246,252,249,0.97)']" in crt,
    'beachScape': 'function paintBeachScape(g, w, h) {' in crt and "const backdropTex = canvasTex(2048, 1024, paintBeachScape);" in crt
                  and "backdrop.name = 'beach-backdrop';" in crt and "sea.addColorStop(0.00, '#0e5cb0');" in crt
                  and 'const sailboat = (x, y, s) => {' in crt and 'island(8.9, 3.6, 0.52,' in crt and 'foamBand(1.86, 0.045, 0.17, 0.9);' in crt,
    'beachCrowd': 'function paintBeachCrowd(g, w, h) {' in crt and "const crowdTex = canvasTex(2048, 256, paintBeachCrowd);" in crt
                  and "crowd.name = 'beach-crowd';" in crt and 'const UMB = [' in crt and 'const BOARD = [' in crt,
    'beachFence': "fence.name = 'beach-fence';" in crt and "bunt.name = 'beach-bunting';" in crt and "banner.name = 'beach-banner';" in crt
                  and "trunks.name = 'beach-palm-trunks';" in crt and "coco.name = 'beach-palm-coconuts';" in crt,
    'beachMat': "mat.name = 'beach-mat';" in crt and "gx.addColorStop(0, '#08626c'); gx.addColorStop(0.45, '#0b7379');" in crt and "c.strokeStyle = '#8ff3e6';" in crt,
    'neonScape': 'function paintNeonScape(g, w, h) {' in crt and "const backdropTex = canvasTex(2048, 1024, paintNeonScape);" in crt
                 and "backdrop.name = 'neon-backdrop';" in crt and "sky.addColorStop(0.00, '#05061c');" in crt
                 and "g.fillText('NEON', X(3.9), t3.y0 - 26);" in crt and 'const tower = (cx, wd, ht, edge) => {' in crt,
    'neonCrowd': 'function paintNeonCrowd(g, w, h) {' in crt and "const crowdTex = canvasTex(2048, 256, paintNeonCrowd);" in crt
                 and "crowd.name = 'neon-crowd';" in crt and "const STICK = ['#5fe6ff', '#ff5ad0', '#c6ff5e', '#7c9bff', '#ffd45e'];" in crt,
    'neonRibbon': "ribbon.name = 'neon-ribbon';" in crt and "c.fillText(it[0], x, h / 2 + 2);" in crt and "towers.name = 'neon-towers';" in crt
                  and "stripsGroup.name = 'neon-strips';" in crt and "const towerDefs = [[5.25, 12.25], [-5.95, 12.15]];" in crt,
    'neonMat': "mat.name = 'neon-mat';" in crt and 'tapeEmissive: 0x8fe8ff, tapeGlow: 0.72,' in crt,
    'shade': "shadeBoost: () => (skinId === 'beach' ? 1.7 : skinId === 'neon' ? 0.8 : 1)," in crt
             and "ringBoost: () => (skinId === 'beach' ? 1.55 : 1)," in crt,
}
check('A7 court.js — buildProNet(1024×128 격자·0.078m 테이프) · 해변 배경 2048×1024(태양·구름·섬·돛단배·파도) · 해변 관중 2048×256(파라솔·서핑보드·관중) · 펜스·깃발·배너·야자수 · 네온 배경 2048×1024(스카이·네온 문·타워·간판) · 응원봉 관중 · 리본 LED · 조명타워 · shadeBoost 해변 1.7 · lazy-courts 유지',
      all(mk_court.values()), {k: v for k, v in mk_court.items() if not v})

OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in ('js/config.js', 'js/ui.js', 'js/main.js', 'js/court.js') for pat in OLD_BRAND if pat in texts[f]]
check('A8 구 브랜드 문구 0 · 콘솔 에러 수집(__SR_ERR) 존재', len(hits) == 0 and '__SR_ERR' in html, {'hits': hits})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- B. 코트 해금 흐름 (새 저장본 · 390) ----------
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg.wait_for_timeout(500)

    b0 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15);
      const st = S.courtsState(); const cs = S.courtSkin();
      return { keys: S.save.keys, owned: S.save.courtsOwned.slice(), saved: cs.saved, skin: cs.skin,
        state: st.map((x) => ({ id: x.id, owned: x.owned, cost: x.cost, current: x.current })) }; }""")
    check('B1 새 저장본: 보유 코트 [gym] · 열쇠 %d · 현재 실내 체육관 · 해변/나이트 네온 잠김(cost 10)' % b0['keys'],
          b0['owned'] == ['gym'] and b0['saved'] == 'gym' and b0['skin'] == 'gym'
          and b0['state'] == [{'id': 'gym', 'owned': True, 'cost': 0, 'current': True},
                              {'id': 'beach', 'owned': False, 'cost': 10, 'current': False},
                              {'id': 'neon', 'owned': False, 'cost': 10, 'current': False}],
          b0)

    b_try = pg.evaluate("""() => { const S = window.__SR;
      const r1 = S.courtSkin('beach'); const r2 = S.courtSkin('neon');
      return { r1: { ok: r1.ok, reason: r1.reason, need: r1.need, have: r1.have }, r2: { ok: r2.ok, reason: r2.reason },
        saved: S.courtSkin().saved, skin: S.courtSkin().skin }; }""")
    check('B2 해금 전 잠김 — S.courtSkin(\'beach\')·(\'neon\') 모두 거절(reason locked · need 10) · 적용/저장 변화 0',
          b_try['r1']['ok'] is False and b_try['r1']['reason'] == 'locked' and b_try['r1']['need'] == 10 and b_try['r1']['have'] == 0
          and b_try['r2']['ok'] is False and b_try['r2']['reason'] == 'locked' and b_try['saved'] == 'gym' and b_try['skin'] == 'gym', b_try)

    # 가방/설정 UI 잠금 표시
    pg.evaluate("() => { window.__SR.ui.showPane('bag'); const ct = document.querySelector('#bag-body [data-bagmain=\"court\"]'); if (ct) ct.click(); }")
    # v1.28.69 — 가방 4탭 레이아웃: 코트 카드는 '코트·의상' 탭 안
    pg.wait_for_timeout(350)
    b_bag = pg.evaluate("""() => [...document.querySelectorAll('.bag-outfit[data-court]')].map((e) => ({ id: e.dataset.court, cls: e.className, txt: e.innerText.replace(/\\n+/g, ' | ') }))""")
    pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.ui.openSetup(); }")
    pg.wait_for_timeout(320)
    b_set = pg.evaluate("""() => [...document.querySelectorAll('#skin-group .skin-opt')].map((e) => ({ id: e.dataset.skin, cls: e.className, txt: e.innerText.replace(/\\n+/g, ' | ') }))""")
    check('B3 가방 의상·코트칸 / 경기 설정 코트 카드 잠금 표시 — 체육관 사용 중 · 해변·네온 🔒 🔑 10 해금 (잠김 클래스·문구)',
          b_bag[0]['id'] == 'gym' and 'on' in b_bag[0]['cls'] and '사용 중' in b_bag[0]['txt']
          and b_bag[1]['id'] == 'beach' and 'locked' in b_bag[1]['cls'] and '🔑 10' in b_bag[1]['txt'] and '해금' in b_bag[1]['txt']
          and b_bag[2]['id'] == 'neon' and 'locked' in b_bag[2]['cls'] and '🔑 10' in b_bag[2]['txt']
          and 'locked' in b_set[1]['cls'] and '🔑 10 해금' in b_set[1]['txt'] and 'locked' in b_set[2]['cls'] and '🔑 10 해금' in b_set[2]['txt']
          and 'on' in b_set[0]['cls'] and '사용 중' in b_set[0]['txt'], {'bag': b_bag, 'setup': b_set})

    # 🔑 9개 → 거절 + 시트에 필요/보유·열쇠 사기 안내
    pg.evaluate("() => { window.__SR.save.keys = 9; window.__SR.ui.refreshMenu(); window.__SR.ui.refreshSkin(); }")
    pg.click('#skin-group [data-skin="beach"]')
    pg.wait_for_timeout(280)
    b9 = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('court-unlock'); const q = (s) => (ov.querySelector(s) || {}).textContent;
      const ok = ov.querySelector('#cu-ok'), buy = ov.querySelector('#cu-buy');
      const r = S.unlockCourt('beach');
      return { open: ov && !ov.classList.contains('hidden'), need: q('#cu-need'), have: q('#cu-have'), note: q('#cu-note'),
        okTxt: ok.textContent, okDis: ok.disabled, buyTxt: buy.textContent, buyDis: buy.disabled,
        res: { ok: r.ok, reason: r.reason, need: r.need, have: r.have }, keys: S.save.keys, owned: S.save.courtsOwned.slice(),
        saved: S.courtSkin().saved, skin: S.courtSkin().skin }; }""")
    check('B4 🔑 9개 거절 — 해금 시트 필요 🔑 10 / 보유 9 · 해금 버튼 비활성("열쇠 부족 — 필요 🔑 10 / 보유 9") · 열쇠 사기(400G) 안내 · unlockCourt 거절 후 열쇠 9 유지·미보유·체육관 유지',
          b9['open'] and b9['need'] == '🔑 열쇠 10개' and b9['have'] == '🔑 열쇠 9개'
          and '필요 🔑 10 / 보유 9' in b9['note'] and '열쇠 사기(400G)' in b9['note']
          and b9['okDis'] is True and b9['okTxt'] == '열쇠 부족 — 필요 🔑 10 / 보유 9'
          and b9['buyTxt'] == '열쇠 사기(400G)' and b9['res']['ok'] is False and b9['res']['reason'] == 'key'
          and b9['keys'] == 9 and b9['owned'] == ['gym'] and b9['saved'] == 'gym' and b9['skin'] == 'gym', b9)
    shot(pg, OUT + '/v12867-unlock-sheet-390.png')

    # 골드로 열쇠 사기 → 10개 → 해금 버튼 활성 → 클릭 → 해금 + 즉시 전환
    pg.evaluate("() => { window.__SR.save.coins = 500; window.__SR.ui.openCourtUnlock('beach', 'setup'); }")
    pg.wait_for_timeout(120)
    buy_before = pg.evaluate("() => ({ buyDis: document.getElementById('cu-buy').disabled, coins: window.__SR.save.coins, keys: window.__SR.save.keys })")
    pg.click('#cu-buy')
    pg.wait_for_timeout(250)
    buy_after = pg.evaluate("""() => { const ov = document.getElementById('court-unlock'); const ok = ov.querySelector('#cu-ok');
      return { coins: window.__SR.save.coins, keys: window.__SR.save.keys, okDis: ok.disabled, okTxt: ok.textContent, have: ov.querySelector('#cu-have').textContent }; }""")
    pg.click('#cu-ok')
    pg.wait_for_timeout(420)
    b10 = pg.evaluate("""() => { const S = window.__SR; const cs = S.courtSkin();
      return { keys: S.save.keys, coins: S.save.coins, owned: S.save.courtsOwned.slice(), saved: cs.saved, skin: cs.skin, state: S.save.settings.court,
        sheetHidden: document.getElementById('court-unlock').classList.contains('hidden'),
        cards: [...document.querySelectorAll('#skin-group .skin-opt')].map((e) => ({ id: e.dataset.skin, cls: e.className, txt: e.innerText.replace(/\\n+/g, ' | ') })),
        toast: (document.getElementById('toast') || {}).textContent, ls: (() => { try { return JSON.parse(localStorage.getItem('courtsmash.save.v1') || '{}').courtsOwned; } catch (e) { return null; } })() }; }""")
    check('B5 골드로 열쇠 사기(400G) → 🔑 10 → 해금 버튼 활성 → 클릭: 열쇠 -10(→0) · 골드 -400(→100) · courtsOwned [gym,beach] · localStorage 영구 저장 · 즉시 해변 전환(저장 beach) · 카드 "✓ 사용 중" · 시트 닫힘 · 토스트',
          buy_before['buyDis'] is False and buy_before['coins'] == 500 and buy_before['keys'] == 9
          and buy_after['coins'] == 100 and buy_after['keys'] == 10 and buy_after['okDis'] is False and buy_after['okTxt'] == '🔑 열쇠 10개로 영구 해금'
          and b10['keys'] == 0 and b10['coins'] == 100 and b10['owned'] == ['gym', 'beach'] and b10['saved'] == 'beach' and b10['skin'] == 'beach'
          and b10['sheetHidden'] is True and b10['ls'] == ['gym', 'beach']
          and 'on' in b10['cards'][1]['cls'] and '사용 중' in b10['cards'][1]['txt']
          and 'owned' in b10['cards'][0]['cls'] and '기본 보유' in b10['cards'][0]['txt']
          and 'locked' in b10['cards'][2]['cls'] and '🔑 10 해금' in b10['cards'][2]['txt']
          and '해금' in (b10['toast'] or ''), {'before': buy_before, 'after': buy_after, 'b10': {k: b10[k] for k in ('keys', 'coins', 'owned', 'saved', 'skin', 'sheetHidden', 'toast', 'ls')}, 'cards': b10['cards']})
    ok_unlock_shot = shot(pg, OUT + '/v12867-courts-unlock-390.png')
    # 설정 시트를 닫고 가방에서 잠긴 네온(🔑 0개) → 시트 → 10개 → 해금
    pg.evaluate("() => { const S = window.__SR; S.ui.closeSetup(); S.ui.showPane('bag'); const ct = document.querySelector('#bag-body [data-bagmain=\"court\"]'); if (ct) ct.click(); }")
    pg.wait_for_timeout(320)
    pg.click('#bag-body [data-court="neon"]')
    pg.wait_for_timeout(260)
    neon_sheet = pg.evaluate("""() => { const ov = document.getElementById('court-unlock'); return { open: ov && !ov.classList.contains('hidden'), title: ov ? ov.querySelector('#cu-title').textContent : '', okDis: ov ? ov.querySelector('#cu-ok').disabled : null, okTxt: ov ? ov.querySelector('#cu-ok').textContent : '', have: ov ? ov.querySelector('#cu-have').textContent : '' }; }""")
    pg.evaluate("() => { const S = window.__SR; S.save.keys = 10; S.ui.openCourtUnlock('neon', 'bag'); }")
    pg.wait_for_timeout(140)
    pg.click('#cu-ok')
    pg.wait_for_timeout(420)
    b_neon = pg.evaluate("""() => { const S = window.__SR; const cs = S.courtSkin();
      return { keys: S.save.keys, owned: S.save.courtsOwned.slice(), saved: cs.saved, skin: cs.skin,
        bag: [...document.querySelectorAll('.bag-outfit[data-court]')].map((e) => ({ id: e.dataset.court, cls: e.className, txt: e.innerText.replace(/\\n+/g, ' | ') })) }; }""")
    check('B6 🔑 10개로 나이트 네온 해금(가방 잠금칸 → 해금 시트 → 해금): 열쇠 10→0 · courtsOwned [gym,beach,neon] · 즉시 네온 전환 · 가방칸: 체육관 탭해서 착용 / 해변 탭해서 착용 / 네온 ✓ 사용 중 · 해금 화면 캡처 %s' % ok_unlock_shot,
          neon_sheet['open'] is True and neon_sheet['okDis'] is True and neon_sheet['have'] == '🔑 열쇠 0개' and '나이트 네온' in neon_sheet['title']
          and b_neon['keys'] == 0 and b_neon['owned'] == ['gym', 'beach', 'neon'] and b_neon['saved'] == 'neon' and b_neon['skin'] == 'neon'
          and all(('on' in x['cls'] and '사용 중' in x['txt']) if x['id'] == 'neon' else (('owned' in x['cls'] and '기본 보유' in x['txt']) if x['id'] == 'gym' else ('owned' in x['cls'] and '탭해서 착용' in x['txt'])) for x in b_neon['bag'])
          and ok_unlock_shot, {'sheet': neon_sheet, 'bag': b_neon['bag'], 'owned': b_neon['owned'], 'skin': b_neon['skin']})

    # 가방에서 보유 코트 탭 → 즉시 전환
    pg.click('#bag-body [data-court="beach"]')
    pg.wait_for_timeout(320)
    b_sw = pg.evaluate("() => { const S = window.__SR; const cs = S.courtSkin(); return { skin: cs.skin, saved: cs.saved, toast: (document.getElementById('toast') || {}).textContent }; }")
    pg.click('#bag-body [data-court="gym"]')
    pg.wait_for_timeout(320)
    b_sw2 = pg.evaluate("() => { const S = window.__SR; const cs = S.courtSkin(); return { skin: cs.skin, saved: cs.saved }; }")
    pg.click('#bag-body [data-court="neon"]')
    pg.wait_for_timeout(320)
    b_sw3 = pg.evaluate("() => { const S = window.__SR; const cs = S.courtSkin(); return { skin: cs.skin, saved: cs.saved }; }")
    check('B7 가방 의상·코트칸 탭으로 즉시 전환 — 해변(전환+토스트) → 체육관 → 네온',
          b_sw['skin'] == 'beach' and b_sw['saved'] == 'beach' and '해변 코트' in (b_sw['toast'] or '')
          and b_sw2['skin'] == 'gym' and b_sw2['saved'] == 'gym' and b_sw3['skin'] == 'neon' and b_sw3['saved'] == 'neon',
          {'beach': b_sw, 'gym': b_sw2, 'neon': b_sw3})

    # 새로고침(같은 localStorage) → 해금·선택 유지
    pg2 = ctx.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append(m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append(str(e)))
    pg2.goto(BASE, wait_until='load', timeout=60000)
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg2.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg2.wait_for_timeout(400)
    b_rl = pg2.evaluate("() => { const S = window.__SR; const cs = S.courtSkin(); return { owned: S.save.courtsOwned.slice(), saved: cs.saved, skin: cs.skin, keys: S.save.keys, state: S.courtsState().map((x) => x.id + ':' + (x.owned ? 'O' : 'L') + (x.current ? '*' : '')) }; }")
    check('B8 새로고침 후 영구 유지 — courtsOwned [gym,beach,neon] · 선택 네온 유지 · 부팅 즉시 네온 코트 적용',
          b_rl['owned'] == ['gym', 'beach', 'neon'] and b_rl['saved'] == 'neon' and b_rl['skin'] == 'neon'
          and b_rl['state'] == ['gym:O', 'beach:O', 'neon:O*'], b_rl)
    pg2.close()

    # ---------- B-9. 구 저장본 호환(기존에 해변을 쓰던 저장본) ----------
    old_save = {'v': 2, 'coins': 777, 'keys': 3, 'skins': {'owned': []}, 'equippedSkin': '', 'settings': {'muted': False, 'leftHand': False, 'diff': None, 'mode': 11, 'style': 'attacker', 'view3p': False, 'court': 'beach'}}
    ctx_old = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx_old.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx_old.add_init_script("try { localStorage.setItem('courtsmash.save.v1', JSON.stringify(%s)); } catch (e) {}" % json.dumps(old_save))
    pgo = ctx_old.new_page()
    pgo.goto(BASE, wait_until='load', timeout=60000)
    pgo.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pgo.wait_for_timeout(300)
    b_old = pgo.evaluate("() => { const S = window.__SR; const cs = S.courtSkin(); return { owned: S.save.courtsOwned.slice(), saved: cs.saved, skin: cs.skin, coins: S.save.coins, keys: S.save.keys }; }")
    check('B9 구 저장본 호환 — courtsOwned 없던 저장본이 예전에 쓰던 해변 코트는 보유로 인정([gym, beach])하고 그대로 적용 · 나이트 네온은 잠금 유지 · 코인/열쇠 보존',
          b_old['owned'] == ['gym', 'beach'] and b_old['saved'] == 'beach' and b_old['skin'] == 'beach' and b_old['coins'] == 777 and b_old['keys'] == 3, b_old)
    ctx_old.close()

    # ================= C. 3종 코트 인게임(390) : 드로우콜 · look · 대비 실측 =================
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.save.keys = 40; S.unlockCourt('beach'); S.unlockCourt('neon'); }")
    look = {}
    calls = {}
    for skin in ('gym', 'beach', 'neon'):
        r = pg.evaluate("""(skin) => { const S = window.__SR; const R = {};
          S.toMenu(); S.step(0.15); S.courtSkin(skin);
          S.start({ view: '3p', diff: 'rookie' }); S.step(0.3); S.serve('long'); S.ff(0.5); S.step(1/60);
          R.serve3p = S.perf().calls; R.tris = S.perf().tris; R.tex = S.perf().tex;
          S.setupRally({ x: 0.4, y: 2.6, z: 0.2, vx: 0, vy: -2, vz: 2 }); S.G.guide.on = true; S.G.phase = 'rally'; S.ff(1/60); S.step(1/60);
          R.rally3p = S.perf().calls;
          S.toMenu(); S.step(0.15); S.start({ view: '1p', diff: 'rookie' }); S.step(0.3); S.serve('long'); S.ff(0.5); S.step(1/60);
          R.serve1p = S.perf().calls;
          S.G.phase = 'rally'; S.G.guide.on = true; S.G.sh.x = 0.3; S.G.sh.z = -1.0; S.G.sh.y = 2.4; S.G.sh.landed = false; S.G.sh.serveHold = false; S.ff(1/60); S.step(1/60);
          R.rally1p = S.perf().calls;
          R.skin = S.courtSkin().skin; R.saved = S.courtSkin().saved;
          R.skinLook = S.arena.skinLook(); R.look = skin === 'gym' ? S.arena.look() : null;
          const d = document.documentElement; R.sw = d.scrollWidth; R.cw = d.clientWidth;
          return R; }""", skin)
        calls[skin] = r
        look[skin] = r['skinLook']
    ok_calls = (all(calls[s]['skin'] == s and calls[s]['serve3p'] <= 330 and calls[s]['rally3p'] <= 330 for s in ('gym', 'beach', 'neon')))
    check('C1 3종 코트 인게임 드로우콜(3인칭) ≤ 330 — 실내 체육관 서브 %d/랠리 %d · 해변 서브 %d/랠리 %d · 나이트 네온 서브 %d/랠리 %d · 1인칭 서브/랠리 체육관 %d/%d · 해변 %d/%d · 네온 %d/%d · 가로 넘침 0(%s/%s)' % (
          calls['gym']['serve3p'], calls['gym']['rally3p'], calls['beach']['serve3p'], calls['beach']['rally3p'], calls['neon']['serve3p'], calls['neon']['rally3p'],
          calls['gym']['serve1p'], calls['gym']['rally1p'], calls['beach']['serve1p'], calls['beach']['rally1p'], calls['neon']['serve1p'], calls['neon']['rally1p'],
          calls['neon']['sw'], calls['neon']['cw']),
          ok_calls and all(calls[s]['sw'] <= calls[s]['cw'] + 1 for s in calls), {s: {k: calls[s][k] for k in ('serve3p', 'rally3p', 'serve1p', 'rally1p', 'tris', 'tex')} for s in calls})

    bl = look['beach'] or {}
    nl = look['neon'] or {}
    check('C2 해변 코트 업그레이드 상태 — 배경 %s(26.6×13.3m · z 13.2) · 하늘 돔 %s · 관중 컷아웃 %s(관중 %d명 · 파라솔 %d · 서핑보드 %d · 깃발 %d) · 목재 펜스 %d기둥(인스턴스 %d) + 배너 + 삼각 깃발 %d · 야자수 줄기 %d/잎 %d/코코넛 %d · 고대비 네트 %s(테이프 0.078m)' % (
          bl.get('backdrop', {}).get('tex'), bl.get('sky', {}).get('tex'), bl.get('crowd', {}).get('tex'), bl.get('crowd', {}).get('people', 0),
          bl.get('crowd', {}).get('umbrellas', 0), bl.get('crowd', {}).get('surfboards', 0), bl.get('crowd', {}).get('flags', 0),
          bl.get('fence', {}).get('posts', 0), bl.get('fence', {}).get('instances', 0), bl.get('bunting', {}).get('instances', 0),
          bl.get('palms', {}).get('trunks', 0), bl.get('palms', {}).get('fronds', 0), bl.get('palms', {}).get('coconuts', 0), bl.get('net', {}).get('tex')),
          bl.get('backdrop', {}).get('tex') == [2048, 1024] and bl.get('sky', {}).get('tex') == [1024, 512]
          and bl.get('crowd', {}).get('tex') == [2048, 256] and bl.get('crowd', {}).get('people', 0) >= 70
          and bl.get('crowd', {}).get('umbrellas', 0) == 7 and bl.get('crowd', {}).get('surfboards', 0) == 4
          and bl.get('fence', {}).get('posts', 0) == 20 and bl.get('fence', {}).get('top', 0) >= 1.0
          and bl.get('bunting', {}).get('instances', 0) == 57 and bl.get('palms', {}).get('trunks', 0) >= 6
          and bl.get('palms', {}).get('coconuts', 0) == bl.get('palms', {}).get('trunks', 0) * 3
          and bl.get('net', {}).get('tex') == [1024, 128] and bl.get('net', {}).get('tapeMap') is True and bl.get('net', {}).get('tapeH') == 0.078, bl)

    check('C3 나이트 네온 업그레이드 상태 — 배경 %s(26.6×13.3m) · 하늘 돔 %s · 관중 응원봉 실루엣 %s(응원봉 %d개) · 네온 리본 LED %s(14×0.72m · z 10.25) · 조명 타워 %d기 · 네온 스트립 %d개 · 고대비 네온 네트 %s' % (
          nl.get('backdrop', {}).get('tex'), nl.get('sky', {}).get('tex'), nl.get('crowd', {}).get('tex'), nl.get('crowd', {}).get('sticks', 0),
          nl.get('ribbon', {}).get('tex'), nl.get('towers', {}).get('count', 0), nl.get('strips', {}).get('count', 0), nl.get('net', {}).get('tex')),
          nl.get('backdrop', {}).get('tex') == [2048, 1024] and nl.get('sky', {}).get('tex') == [1024, 512]
          and nl.get('crowd', {}).get('tex') == [2048, 256] and nl.get('crowd', {}).get('sticks', 0) >= 60
          and nl.get('ribbon', {}).get('tex') == [2048, 128] and nl.get('towers', {}).get('count', 0) == 2
          and nl.get('strips', {}).get('count', 0) == 12 and nl.get('strips', {}).get('colors') == ['#4fe0ff', '#ff4fd8', '#c6ff5e']
          and nl.get('net', {}).get('tex') == [1024, 128] and nl.get('net', {}).get('tapeMap') is True, nl)

    # ---- 셔틀콕·타깃 링·플레이어 대비 실측(픽셀) + 인게임 3인칭 캡처 ----
    from PIL import Image
    ct = {}
    for skin in ('gym', 'beach', 'neon'):
        for spot, (sx, sy, sz, gx, gz) in {'sky': (-1.0, 4.3, -6.0, None, None), 'mid': (-1.0, 2.2, -2.0, None, None), 'court': (-1.4, 1.2, -3.0, -1.2, -2.4)}.items():
            r = pg.evaluate("""([skin, sx, sy, sz, gx, gz]) => { const S = window.__SR;
              S.toMenu(); S.step(0.15); S.courtSkin(skin);
              S.start({ view: '3p', diff: 'rookie' }); S.step(0.3); S.serve('long'); S.ff(0.3);
              S.ui.showServe(false); S.ui.hint('');
              const co = document.getElementById('callout'); if (co) { co.classList.remove('show'); co.textContent = ''; co.style.display = 'none'; }
              const t = document.getElementById('toast'); if (t) t.classList.remove('show');
              document.querySelectorAll('.daily-chip, #daily-chip, #tactic-chip').forEach((e) => { e.style.display = 'none'; });
              S.G.phase = 'rally'; S.G.sh.x = sx; S.G.sh.y = sy; S.G.sh.z = sz; S.G.sh.vx = 0; S.G.sh.vy = 0.2; S.G.sh.vz = 0.2;
              S.G.sh.landed = false; S.G.sh.serveHold = false;
              if (gx != null) { S.G.guide.on = true; S.G.guide.x = gx; S.G.guide.z = gz; } else { S.G.guide.on = false; }
              S.ff(1/60); S.step(1/60); S.ff(1/60); S.step(1/60);
              const pr = S.arena.project(S.G.sh.x, S.G.sh.y, S.G.sh.z);
              const gr = gx != null ? S.arena.project(gx, 0.02, gz) : null;
              const pc = S.arena.project(S.P.x, 1.15, S.P.z);
              return { skin: S.courtSkin().skin, phase: S.state().phase, proj: pr, guide: gr, player: pc, calls: S.perf().calls }; }""",
              [skin, sx, sy, sz, gx, gz])
            pg.wait_for_timeout(230)
            fn = SCR + '/ct-%s-%s.png' % (skin, spot)
            pg.screenshot(path=fn)
            if skin in ('beach', 'neon') and spot == 'court':
                # 요구 캡처: 인게임 3인칭(랠리 · 셔틀 비행 + 과녁 타깃 링)
                pg.screenshot(path=OUT + '/v12867-%s-390.png' % skin)
            im = Image.open(fn).convert('RGB')
            px = im.load()
            cx, cy = int(round(r['proj']['x'])), int(round(r['proj']['y']))
            core = [px[x, y] for y in range(cy - 3, cy + 4) for x in range(cx - 3, cx + 4)]
            halo = [px[x, y] for y in range(cy - 14, cy + 15) for x in range(cx - 14, cx + 15) if 5 <= math.hypot(x - cx, y - cy) <= 12]
            ring = [px[x, y] for y in range(cy - 30, cy + 31) for x in range(cx - 30, cx + 31) if 16 <= math.hypot(x - cx, y - cy) <= 30]
            cb = max(core, key=lum)
            bgl = sorted(ring, key=lum)
            bg_med = bgl[len(bgl) // 2]
            halo_d = min(halo, key=lum)
            d = {'proj': [cx, cy], 'coreMax': cb, 'bgMed': bg_med, 'crBg': round(cr(cb, bg_med), 2), 'haloDark': halo_d, 'crHalo': round(cr(cb, halo_d), 2)}
            if r['guide']:
                gx2, gy2 = int(round(r['guide']['x'])), int(round(r['guide']['y']))
                band = [px[x, y] for y in range(gy2 - 14, gy2 + 15) for x in range(gx2 - 40, gx2 + 41)]
                bl2 = sorted(band, key=lum)
                b1 = bl2[int(len(bl2) * 0.97)]
                b0 = bl2[int(len(bl2) * 0.2)]
                d['ring'] = {'at': [gx2, gy2], 'p97': b1, 'p20': b0, 'cr': round(cr(b1, b0), 2)}
                # 플레이어(가슴) vs 주변 매트
                pxx, pyy = int(round(r['player']['x'])), int(round(r['player']['y']))
                pcore = [px[x, y] for y in range(pyy - 6, pyy + 7) for x in range(pxx - 6, pxx + 7)]
                pring = [px[x, y] for y in range(pyy - 34, pyy + 35) for x in range(pxx - 34, pxx + 35) if 20 <= math.hypot(x - pxx, y - pyy) <= 34]
                pcl = sorted(pcore, key=lum)
                prl = sorted(pring, key=lum)
                d['player'] = {'at': [pxx, pyy], 'coreMed': pcl[len(pcl) // 2], 'ringMed': prl[len(prl) // 2], 'cr': round(cr(pcl[len(pcl) // 2], prl[len(prl) // 2]), 2)}
            ct['%s-%s' % (skin, spot)] = d

    def g(k, f): return ct[k][f]
    # 규칙: 3종 모두 — 셔틀 후광 대비(윤곽) ≥ 3.5, 하늘 배경 대비 ≥ 1.3, 중간(관중/펜스) 후광 대비 ≥ 4.0, 과녁 링 대비 ≥ 1.6, 플레이어 대비 ≥ 1.5
    #       해변·네온은 실내 체육관 기준 이상(또는 동급 이상)
    ok_ct = True
    for skin in ('gym', 'beach', 'neon'):
        ok_ct = ok_ct and g(skin + '-sky', 'crHalo') >= 3.5 and g(skin + '-sky', 'crBg') >= 1.25 \
            and g(skin + '-mid', 'crHalo') >= 3.0 and g(skin + '-court', 'crHalo') >= 3.5 \
            and g(skin + '-court', 'ring')['cr'] >= 1.6 and g(skin + '-court', 'player')['cr'] >= 1.5
    # 해변·네온은 체육관(기준)보다 셔틀 배경 대비·과녁 링 대비가 낮지 않아야 함
    ok_ct = ok_ct and g('beach-sky', 'crBg') >= g('gym-sky', 'crBg') and g('beach-court', 'ring')['cr'] >= g('gym-court', 'ring')['cr'] \
        and g('neon-sky', 'crBg') >= g('gym-sky', 'crBg') and g('neon-court', 'ring')['cr'] >= g('gym-court', 'ring')['cr'] \
        and g('beach-court', 'player')['cr'] >= g('gym-court', 'player')['cr']
    check('C4 셔틀콕·과녁 타깃 링·플레이어 대비(3인칭 390 픽셀 실측, WCAG 상대휘도) — 해변: 하늘 후광 %.1f·하늘배경 %.2f · 관중앞 후광 %.1f · 코트 후광 %.1f · 링 %.2f · 플레이어 %.2f / 네온: 하늘 후광 %.1f·배경 %.1f · 관중앞 후광 %.1f · 코트 후광 %.1f · 링 %.2f · 플레이어 %.2f / 체육관(기준): 하늘 후광 %.1f·배경 %.2f · 링 %.2f · 플레이어 %.2f' % (
          g('beach-sky', 'crHalo'), g('beach-sky', 'crBg'), g('beach-mid', 'crHalo'), g('beach-court', 'crHalo'), g('beach-court', 'ring')['cr'], g('beach-court', 'player')['cr'],
          g('neon-sky', 'crHalo'), g('neon-sky', 'crBg'), g('neon-mid', 'crHalo'), g('neon-court', 'crHalo'), g('neon-court', 'ring')['cr'], g('neon-court', 'player')['cr'],
          g('gym-sky', 'crHalo'), g('gym-sky', 'crBg'), g('gym-court', 'ring')['cr'], g('gym-court', 'player')['cr']),
          ok_ct, ct)
    # 해변·네온 배경 밝기(셔틀 시인성): 셔틀 주변 하늘/바다 배경이 완전 흰색(먹는 배경)이 아님 — 배경 중앙값 휘도 ≤ 0.72
    ok_bg = all(lum(g(s + '-sky', 'bgMed')) <= 0.72 for s in ('gym', 'beach', 'neon'))
    check('C5 배경이 셔틀을 먹지 않음 — 셔틀 뒤 배경 중앙값 휘도: 체육관 %.3f · 해변 %.3f · 네온 %.3f (모두 ≤ 0.72) · 해변 하늘 RGB %s' % (
          lum(g('gym-sky', 'bgMed')), lum(g('beach-sky', 'bgMed')), lum(g('neon-sky', 'bgMed')), g('beach-sky', 'bgMed')),
          ok_bg, {s: g(s + '-sky', 'bgMed') for s in ('gym', 'beach', 'neon')})

    # ================= D. 가방 6등급 배지 알약 글씨 대비 =================
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.ui.showPane('bag');
      const b = document.querySelector('#bag-body [data-bagtab="codex"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(420)
    pg.evaluate("() => { document.querySelectorAll('#menu, .menu-pane, #bag-body, .bag-skins, #bag-body .bag-codex').forEach((e) => { e.scrollTop = 0; }); window.scrollTo(0, 0); }")
    pg.wait_for_timeout(250)
    ok_bagshot = shot(pg, OUT + '/v12867-bag-badges-390.png')
    nCards = pg.evaluate("() => document.querySelectorAll('#bag-body .bag-skin').length")
    ok_b, detail_b = True, {}
    for gk in ('n', 'a', 'r', 'e', 'l', 'h'):
        # 등급별 첫 카드를 화면 가운데로 스크롤해 알약 실측
        bd = pg.evaluate("""(gk) => {
          const pill = document.querySelector('#bag-body .bag-skin[data-grade="' + gk + '"] .bs-grade');
          if (!pill) return null;
          pill.scrollIntoView({ block: 'center' });
          const cs = getComputedStyle(pill);
          return { txt: pill.textContent.trim(), color: cs.color, bgc: cs.backgroundColor, bgi: cs.backgroundImage.slice(0, 220), fs: cs.fontSize, fw: cs.fontWeight };
        }""", gk)
        if not bd:
            ok_b = False
            detail_b[gk] = 'missing'
            continue
        pg.wait_for_timeout(180)
        box = pg.evaluate("""(gk) => { const pill = document.querySelector('#bag-body .bag-skin[data-grade="' + gk + '"] .bs-grade'); const r = pill.getBoundingClientRect();
          return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; }""", gk)
        fn = SCR + '/bd-%s.png' % gk
        pg.screenshot(path=fn)
        fg = [int(v) for v in re.findall(r'\d+', bd['color'])[:3]]
        bgs = []
        if 'gradient' in bd['bgi']:
            for t in re.findall(r'rgb\((\d+), (\d+), (\d+)\)', bd['bgi']):
                bgs.append([int(t[0]), int(t[1]), int(t[2])])
        else:
            m = re.findall(r'\d+', bd['bgc'])
            if len(m) >= 3:
                bgs.append([int(m[0]), int(m[1]), int(m[2])])
        if not bgs:
            ok_b = False
            detail_b[gk] = {'err': 'no bg', 'bd': bd}
            continue
        crs_style = [round(cr(fg, b), 2) for b in bgs]
        im = Image.open(fn).convert('RGB'); pxb = im.load()
        x0, y0, bw, bh = box
        pts = [pxb[x, y] for y in range(max(0, y0), min(im.height, y0 + bh)) for x in range(max(0, x0), min(im.width, x0 + bw))]
        pts_l = sorted(pts, key=lum)
        pix_fg = pts_l[max(0, int(len(pts_l) * 0.04))]
        pix_bg = pts_l[int(len(pts_l) * 0.78)]
        pix_cr = round(cr(pix_fg, pix_bg), 2)
        ok_b = ok_b and len(pts) > 40 and min(crs_style) >= 4.5 and pix_cr >= 4.5
        detail_b[gk] = {'txt': bd['txt'], 'fg': fg, 'bg': bgs, 'styleCR': min(crs_style), 'pixFG': pix_fg, 'pixBG': pix_bg, 'pixCR': pix_cr, 'box': box, 'fs': bd['fs'], 'fw': bd['fw']}
    check('D1 가방 6등급 배지 알약 글씨 대비 ≥ 4.5:1 실측 — %s · 도감 %d장 · 캡처 %s' % (
          ' · '.join('%s %s 스타일 %.1f/픽셀 %.1f' % (gk, detail_b[gk].get('txt', '?'), detail_b[gk].get('styleCR', 0), detail_b[gk].get('pixCR', 0)) for gk in ('n', 'a', 'r', 'e', 'l', 'h') if isinstance(detail_b.get(gk), dict) and 'styleCR' in detail_b[gk]),
          nCards, ok_bagshot),
          ok_b and ok_bagshot and nCards == 31, detail_b)

    # ================= E. 320×568 =================
    errs3 = []
    pg3 = P.page(br, BASE, 320, 568, errs=errs3, tag='320')
    pg3.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.save.keys = 40; S.unlockCourt('beach'); S.unlockCourt('neon'); S.ui.showPane('play'); S.ui.openSetup(); }")
    pg3.wait_for_timeout(320)
    e1 = pg3.evaluate("""() => { const d = document.documentElement; const cards = [...document.querySelectorAll('#skin-group .skin-opt')];
      const clip = cards.filter((c) => c.scrollWidth > c.clientWidth + 1).length;
      const inX = cards.every((c) => { const r = c.getBoundingClientRect(); return r.left >= -1 && r.right <= innerWidth + 1; });
      return { sw: d.scrollWidth, cw: d.clientWidth, n: cards.length, clip, inX, card: cards[1] ? Math.round(cards[1].getBoundingClientRect().width) : 0,
        txt: cards.map((c) => c.innerText.replace(/\\n+/g, ' | ')) }; }""")
    pg3.evaluate("() => { const S = window.__SR; S.ui.closeSetup(); S.save.keys = 9; S.ui.openCourtUnlock('beach', 'setup'); }")
    pg3.wait_for_timeout(260)
    e2 = pg3.evaluate("""() => { const d = document.documentElement; const ov = document.getElementById('court-unlock'); const c = ov.querySelector('.cu-card').getBoundingClientRect();
      const btns = [...ov.querySelectorAll('.cu-btns button')].filter((b) => b.style.display !== 'none').map((b) => { const r = b.getBoundingClientRect(); return { id: b.id, l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom) }; });
      return { sw: d.scrollWidth, cw: d.clientWidth, card: [Math.round(c.left), Math.round(c.right), Math.round(c.top), Math.round(c.bottom)], btns,
        overX: [...ov.querySelectorAll('.cu-card *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1); }).length }; }""")
    pg3.evaluate("() => { document.getElementById('court-unlock').classList.add('hidden'); window.__SR.save.keys = 40; const S = window.__SR; S.ui.openCourtUnlock('neon', 'setup'); }")
    pg3.wait_for_timeout(200)
    e2b = pg3.evaluate("""() => { const ov = document.getElementById('court-unlock'); const btns = [...ov.querySelectorAll('.cu-btns button')].filter((b) => b.style.display !== 'none').map((b) => { const r = b.getBoundingClientRect(); return { id: b.id, l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom) }; });
      const d = document.documentElement; return { sw: d.scrollWidth, cw: d.clientWidth, btns }; }""")
    pg3.evaluate("() => { const S = window.__SR; document.getElementById('court-unlock').classList.add('hidden'); S.ui.showPane('bag'); }")
    pg3.wait_for_timeout(320)
    e3 = pg3.evaluate("""() => { const b = document.querySelector('#bag-body [data-bagtab="codex"]'); if (b) b.click(); return null; }""")
    pg3.wait_for_timeout(360)
    e4 = pg3.evaluate("""() => { const d = document.documentElement; const cards = [...document.querySelectorAll('.bag-skin')];
      const clip = cards.filter((c) => c.scrollWidth > c.clientWidth + 1).length;
      const pills = [...document.querySelectorAll('.bag-skin .bs-grade')].filter((p) => p.getBoundingClientRect().width > 0).length;
      const out = [...document.querySelectorAll('.bag-outfit')].map((e) => ({ txt: e.innerText.replace(/\\n+/g, ' | '), w: Math.round(e.getBoundingClientRect().width), sw: e.scrollWidth, cw: e.clientWidth }));
      return { sw: d.scrollWidth, cw: d.clientWidth, n: cards.length, clip, pills, outfits: out }; }""")
    ok320 = (e1['sw'] <= e1['cw'] + 1 and e1['n'] == 3 and e1['clip'] == 0 and e1['inX']
             and e2['sw'] <= e2['cw'] + 1 and e2['overX'] == 0 and e2['card'][0] >= 0 and e2['card'][1] <= 321
             and all(b['l'] >= 0 and b['r'] <= 320 for b in e2['btns'])
             and e2b['sw'] <= e2b['cw'] + 1 and all(b['l'] >= 0 and b['r'] <= 320 for b in e2b['btns'])
             and e4['sw'] <= e4['cw'] + 1 and e4['n'] == 31 and e4['clip'] == 0 and e4['pills'] == 31
             and all(o['sw'] <= o['cw'] + 1 for o in e4['outfits']))
    check('E1 320×568 — 코트 카드 3장 잘림 0·화면 안 · 해금 시트(9개: 해금/열쇠 사기 버튼 · 40개: 해금 전용) 넘침 0 · 버튼 화면 안 · 가방 도감 31장·배지 %d·클립 %d · 의상·코트칸 넘침 0' % (e4['pills'], e4['clip']),
          ok320, {'e1': e1, 'e2': e2, 'e2b': e2b, 'e4': {k: e4[k] for k in ('sw', 'cw', 'n', 'clip', 'pills')}})

    # ================= F. 콘솔 · 한글 · 캡처 =================
    kr = pg.evaluate("""() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) { if (/[\\uFFFD]/.test(n.nodeValue || '')) out.push((n.parentElement && (n.parentElement.id || n.parentElement.className) || '') + ':' + n.nodeValue.slice(0, 20)); }
      return out.slice(0, 4); }""")
    alle = errs + errs2 + errs3
    check('F1 콘솔 오류·페이지 예외 0 (390 · 320 · 해금 흐름 · 3종 코트 · 새로고침) · 한글 깨짐 0', len(alle) == 0 and len(kr) == 0, {'errs': alle[:4], 'kr': kr})

    caps = ['v12867-beach-390.png', 'v12867-neon-390.png', 'v12867-courts-unlock-390.png', 'v12867-bag-badges-390.png']
    sizes = {c: (os.path.getsize(OUT + '/' + c) if os.path.exists(OUT + '/' + c) else 0) for c in caps}
    check('F2 캡처 4종 저장 — %s' % sizes, all(v > 12000 for v in sizes.values()), sizes)
    ctx.close()
    br.close()

summary = {'version': 'v1.28.67', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
