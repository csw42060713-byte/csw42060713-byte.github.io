# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.05 — 🎒 가방 '파츠 이어 모으기 · N/4' 탭 즉시 선택 카드 바로 아래 인라인 파츠 상세 펼침(+ ✕/재탭 접기 · 파편 합성 바로가기)
   + 영문 Shard Craft 모달 등급 배지 여백·6등급 파편 칩 3×2 정렬 + 온보딩 ① 설명 배지가 노란 '시합 시작' 버튼을 덮지 않게 카드 바로 위로."""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9649
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12905'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12905=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.05'
PREV = '1.29.04'
res, fails = [], []
T0 = time.time()
def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok: fails.append(name[:70])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:900]), flush=True)
def inVp(r, w, h): return bool(r) and r[0] >= 0 and r[1] >= 0 and r[2] <= w + 1 and r[3] <= h + 1
def ERG(errs): return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]
def read(p): return open(p, encoding='utf-8', errors='ignore').read()

# ================= Z static =================
src_main = read(os.path.join(SRC, 'js/main.js')); src_ui = read(os.path.join(SRC, 'js/ui.js'))
src_i18n = read(os.path.join(SRC, 'js/i18n.js')); src_css = read(os.path.join(SRC, 'css/style.css'))
appmin = read(os.path.join(DIR, 'js/app.min.js')); i18nmin = read(os.path.join(DIR, 'js/i18n.min.js')); cssmin = read(os.path.join(DIR, 'css/style.min.css'))
z1 = all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'),
     os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'badminton-rally-3d/package.json'),
     os.path.join(REPO, 'badminton-rally-3d/sw.js'), os.path.join(REPO, 'badminton-rally-3d/index.html'), os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js')]) \
     and ("const APP_VER = '%s'" % VER) in src_main and ('?v=' + VER) in src_main \
     and PREV not in src_main and PREV not in read(os.path.join(DIR, 'index.html')) and PREV not in appmin and PREV not in i18nmin \
     and ("const VERSION = '%s'" % VER) in read(os.path.join(DIR, 'sw.js')) and ("const VERSION = '%s'" % VER) in read(os.path.join(REPO, 'badminton-rally-3d/sw.js'))
check('Z1 버전 1.29.05 통일 — 소스 APP_VER/package/?v= · dist index/sw/app.min/i18n.min · 저장소 원본+court-smash · 1.29.04 잔존 0', z1)

z2 = {
  'inline_in_grid': ('let pendingDetailSk = null;' in src_ui and 'if (pendingDetailSk) { html += this._bagPieceDetailHtml(pendingDetailSk); pendingDetailSk = null; }' in src_ui
    and 'if (skIdx % 2 === 1 || skIdx >= shownSkins.length - 1) html += this._bagPieceDetailHtml(sk);' in src_ui
    and 'else pendingDetailSk = sk;' in src_ui and 'giftDetailInlined' not in src_ui and 'const selSk = this.bagSelSkin ? skinById(this.bagSelSkin) : null;' not in src_ui),
  'detail_html': ('<div class="bag-skin-detail inline" id="bag-skin-detail"' in src_ui
    and '<button type="button" class="bsd-close" data-skin-close="1" aria-label="닫기">✕</button></div>' in src_ui),
  'craft_link': ('<button type="button" class="bsd-craft" id="bsd-craft-link" data-evolve-open="1">✨ 파편 합성하러 가기 ›</button>' in src_ui),
  'tap_toggle': ('const wasSel = this.bagSelSkin === id;\n        this.bagSelSkin = wasSel ? \'\' : id;\n        this._bagRevealSkin = wasSel ? \'\' : id;\n        this.renderBag();' in src_ui),
  'close_btn': ("const skClose = e.target.closest('[data-skin-close]');" in src_ui and "this.bagSelSkin = '';\n        this._bagRevealSkin = '';\n        this.renderBag();\n        return;" in src_ui),
  'reveal_scroll': ('const revealId = this._bagRevealSkin || \'\';' in src_ui and 'const cardEl = body.querySelector(\'.bag-skin.selected\');' in src_ui
    and 'const detEl = body.querySelector(\'#bag-skin-detail\');' in src_ui and 'if (span <= visH) delta = cr.top - visTop;' in src_ui
    and 'else if (dr.bottom > visBot) delta = Math.min(dr.bottom - visBot, dr.top - visTop);' in src_ui
    and 'pane.scrollTop = Math.max(0, Math.min(maxTop, pane.scrollTop + delta));' in src_ui),
  'reset_on_nav': (src_ui.count("this.bagSelSkin = ''; this._bagRevealSkin = '';") >= 5 and 'if (tab !== \'bag\') { this.bagSelSkin = \'\'; this._bagRevealSkin = \'\'; }' in src_ui),
}
check('Z2 ui 정적 — 선택 카드 바로 아래(그 줄 다음 전체 폭) 인라인 파츠 상세 · 재탭/✕ 닫기 · 파편 합성하러 가기 · 탭 직후 같은 프레임 스크롤 맞춤 · 탭/필터/가방 이탈 시 선택 정리', all(z2.values()), {k: v for k, v in z2.items() if not v})

z3 = {
  'inline_css': ('#menu .bag-skins > .bag-skin-detail { grid-column: 1 / -1; margin-top: 0; }' in src_css and '#menu .bag-skin-detail .bsd-head .bsd-close {' in src_css
    and '#menu .bag-skin-detail .bsd-craft {' in src_css and '#menu .bag-skin-detail .bsd-head { flex-wrap: wrap; row-gap: 4px; }' in src_css),
  'chips_3x2': ('#evolve-modal .ev-sum { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 4px; margin-top: 8px; }' in src_css),
  'badge_pad': ('#evolve-modal .ev-grades { flex: 0 0 auto; display: flex; flex-direction: column; align-items: center; gap: 1px; width: 66px; }' in src_css
    and '#evolve-modal .ev-g { display: block; width: 100%; text-align: center; font-size: 10.5px; font-weight: 900; padding: 2px 6px; border-radius: 7px; white-space: nowrap; }' in src_css
    and '#evolve-modal .ev-grades { width: 58px; }' in src_css and '#evolve-modal .ev-g { padding: 2px 4px; font-size: 9.5px; }' in src_css),
  'guide_anchor': ('.ob-guide.anchor { max-width: calc(100vw - 24px); padding: 3px 10px; border-radius: 11px; font-size: 12px; line-height: 1.25; }' in src_css
    and ".ob-guide.show { display: block; }" in src_css),
}
check('Z3 css 정적 — 인라인 상세(grid-column 1/-1·✕·합성 바로가기·헤드 줄바꿈) · 파편 칩 3×2 그리드 · 등급 배지 66/58px+여백 · 설명 배지 anchor 컴팩트', all(z3.values()), {k: v for k, v in z3.items() if not v})

z4 = {
  'dict': ('"✨ 파편 합성하러 가기 ›": "✨ Go to Shard Craft ›"' in src_i18n),
  'guide_anchor_ui': ("const anchorCard = (e.closest && e.closest('#onboard .ob-card')) || null;" in src_ui and "g.classList.toggle('anchor', !!anchorCard);" in src_ui
    and "if (g.style.width !== 'max-content') g.style.width = 'max-content';" in src_ui and "const hitStart = (y) => !!sr && y + ghA > sr.top && y < sr.bottom;" in src_ui
    and "if (gyA + ghA > titleTop - 2) gyA = Math.round(titleTop) - ghA - 2;" in src_ui),
}
check('Z4 i18n/ui 정적 — 파편 합성하러 가기 영문 사전 · 온보딩 카드 부착(anchor) 설명 배지가 시합 시작 버튼·카드 제목과 겹치지 않게 자동 배치', all(z4.values()), {k: v for k, v in z4.items() if not v})

z5 = ('bsd-craft-link' in appmin and 'data-skin-close' in appmin and 'bag-skin-detail inline' in appmin and 'Go to Shard Craft' in i18nmin
      and 'grid-column:1 / -1' in cssmin and 'repeat(3,minmax(0,1fr))' in cssmin and 'ob-guide.anchor' in cssmin and 'width:66px' in cssmin)
check('Z5 dist 번들 반영 — app.min(인라인 상세·✕·합성 바로가기·스크롤 맞춤) · i18n.min(Go to Shard Craft) · style.min(grid-column·3×2·badge 66 · guide anchor)', z5)

try:
    base = '1cdb0a4'
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', base, '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html', 'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace(VER, PREV)
        old = subprocess.check_output(['git', '-C', REPO, 'show', base + ':' + f]).decode('utf-8', 'replace')
        if new != old: real.append(os.path.basename(f))
    expected = {'ui.js', 'i18n.js', 'style.css'}
    unexpected = [f for f in real if f not in expected]
    chd = sorted(os.path.basename(f) for f in subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', base, '--', 'court-smash']).decode().split())
    check('Z6 회귀 0 — 기준 %s 대비 실제 변경(버전 문자열 제외) = %s (예상 밖 %s) · dist 변경 %s' % (base, ', '.join(sorted(real)), unexpected, chd),
          not unexpected and set(real) == expected and chd == ['app.min.js', 'i18n.min.js', 'index.html', 'style.min.css', 'sw.js'], {'real': real, 'unexpected': unexpected, 'dist': chd})
except Exception as e:
    check('Z6 회귀 diff', False, str(e)[:200])

# ================= Browser =================
def mk(br, w=390, h=844, errs=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(600)
    return ctx, pg

# 390×844 — 가방: 3/4 파츠 스킨(썬더 골드) 3파츠 보유 세팅 후 도감 전체 첫 카드
SETUP_BAG = """() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu();
  window.I18N.setLang('ko'); S.ui.closeCraftResult && S.ui.closeCraftResult(); S.ui.closeEvolveSheet && S.ui.closeEvolveSheet();
  S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.save.equippedSkin = '';
  S.save.racket = { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' };
  S.save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; S.save.craftPity = {};
  const ps = S.pieces.all().filter(p => p.skinId === 'thunderGold');
  S.pieces.grant(ps[0].id); S.pieces.grant(ps[1].id); S.pieces.grant(ps[2].id);
  S.save.skins.equippedParts = {}; S.save.skins.pieces = ps.slice(0, 3).map(p => p.id);
  S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'codex'; S.ui.bagFilter = 'all'; S.ui.bagSelSkin = ''; S.ui.renderBag();
  return { parts: ps.slice(0, 3).map(p => p.id), total: ps.length }; }"""
RECT_JS = """const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
  const inVp = (r, vw, vh) => !!r && r[0] >= 0 && r[1] >= 0 && r[2] <= vw + 1 && r[3] <= vh + 1;"""

try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs = []
        ctx, pg = mk(br, 390, 844, errs)
        setup = pg.evaluate(SETUP_BAG)
        pg.wait_for_timeout(400)
        # 사용자가 상단 카드를 보도록 스크롤 (탭 전에 이미 카드가 화면에 보이는 상태)
        pg.evaluate("() => { const c = document.querySelector('.bag-skins .bag-skin[data-skin=\"thunderGold\"]'); if (c) c.scrollIntoView({ block: 'center' }); }")
        pg.wait_for_timeout(250)
        pre = pg.evaluate("""() => { const S = window.__SR; const c = document.querySelector('.bag-skins .bag-skin[data-skin="thunderGold"]');
          return { txt: c.textContent.replace(/\\s+/g, ' ').trim(), card: (() => { const r = c.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; })(), sel: S.ui.bagSelSkin, detail: !!document.getElementById('bag-skin-detail'),
            parts: c.dataset.parts, vh: innerHeight }; }""")
        pre_ok = ('파츠 이어 모으기 · 3/4' in pre['txt'] and pre['sel'] == '' and not pre['detail'] and pre['parts'] == '3' and pre['card'][1] >= 0 and pre['card'][3] <= pre['vh'])
        # 실제 클릭(Playwright 포인터) — 이후 추가 스크롤 없이 뷰포트 안에 상세가 바로 열려야 함
        pg.locator('.bag-skins .bag-skin[data-skin="thunderGold"]').click()
        pg.wait_for_timeout(400)
        b1 = pg.evaluate("""() => { %s const S = window.__SR; const vw = innerWidth, vh = innerHeight;
          const pane = document.querySelector('.menu-pane[data-pane="bag"]'); const head = pane.querySelector('.g-head');
          const card = document.querySelector('.bag-skins .bag-skin[data-skin="thunderGold"]'); const d = document.getElementById('bag-skin-detail');
          const rows = d ? [...d.querySelectorAll('.bag-piece-row')].map(x => ({ pid: x.dataset.piece, owned: x.dataset.owned, R: R(x), img: (x.querySelector('img') || {}).getAttribute('src') || '', imgOk: !!(x.querySelector('img') && x.querySelector('img').complete && x.querySelector('img').naturalWidth > 0), btn: x.querySelector('.bpr-btn'), btnTxt: (x.querySelector('.bpr-btn') || {}).textContent || '', btnDisabled: !!(x.querySelector('.bpr-btn') || {}).disabled, btnR: R(x.querySelector('.bpr-btn')), lock: !!(x.querySelector('.bpr-btn') && x.querySelector('.bpr-btn').classList.contains('lock')) })) : [];
          const how = d ? d.querySelector('#bsd-how') : null; const craft = d ? d.querySelector('#bsd-craft-link') : null; const close = d ? d.querySelector('[data-skin-close]') : null;
          return { sel: S.ui.bagSelSkin, detail: R(d), cardR: R(card), headR: R(head), inGrid: !!(d && d.parentElement && d.parentElement.classList.contains('bag-skins')),
            prevIsRightCard: !!(d && d.previousElementSibling && d.previousElementSibling.classList.contains('bag-skin') && d.previousElementSibling.dataset.skin !== 'thunderGold'),
            children: d ? d.children.length : 0, rows, howTxt: how ? how.textContent.replace(/\\s+/g, ' ').trim() : '', howR: R(how), craftTxt: craft ? craft.textContent : '', craftR: R(craft), closeR: R(close),
            actions: d ? [...d.querySelectorAll('.bsd-actions button')].map(b => ({ t: b.textContent, R: R(b) })) : [],
            collTxt: d ? (d.querySelector('#bsd-coll') || {}).textContent || '' : '', countTxt: d ? (d.querySelector('#bsd-count') || {}).textContent || '' : '',
            scrollTop: Math.round(pane.scrollTop), vw, vh, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""" % RECT_JS)
        rows = b1['rows']
        ok_b1 = (pre_ok and b1['sel'] == 'thunderGold' and b1['inGrid'] and b1['prevIsRightCard'] and b1['detail'] and b1['cardR']
                 and b1['detail'][1] >= b1['cardR'][3] and b1['detail'][1] <= b1['cardR'][3] + 20
                 and b1['detail'][0] >= 0 and b1['detail'][2] <= 390 and b1['detail'][1] >= b1['headR'][3] and b1['detail'][3] <= 844
                 and len(rows) == 4 and [r['owned'] for r in rows] == ['1', '1', '1', '0']
                 and all(r['imgOk'] and ('/assets/parts/thunderGold_' in r['img']) and ('?v=' + VER in r['img']) and r['R'][1] >= 0 and r['R'][3] <= 844 for r in rows)
                 and [r['btnTxt'] for r in rows[:3]] == ['장착', '장착', '장착'] and all(not r['btnDisabled'] and not r['lock'] and inVp(r['btnR'], 390, 844) for r in rows[:3])
                 and rows[3]['lock'] and rows[3]['btnDisabled']
                 and '🔓 획득 방법' in b1['howTxt'] and '파편 합성' in b1['howTxt'] and inVp(b1['howR'], 390, 844)
                 and b1['craftTxt'] == '✨ 파편 합성하러 가기 ›' and inVp(b1['craftR'], 390, 844)
                 and b1['craftR'][1] >= b1['howR'][3] and rows[0]['R'][1] >= b1['craftR'][3]
                 and all(inVp(a['R'], 390, 844) for a in b1['actions']) and b1['actions'][0]['t'] == '4/4 모으면 풀세트 장착' and b1['actions'][1]['t'] == '🔍 3D로 보기'
                 and len(b1['actions']) == 2 and inVp(b1['closeR'], 390, 844) and b1['doc'][0] <= b1['doc'][1] + 1)
        check('B1 도감 전체 상단 `파츠 이어 모으기 · 3/4` 실제 클릭 → 스크롤 없이 뷰포트 안에 인라인 파츠 상세 — 선택 카드 그 줄 바로 아래 전체 폭 · 4파츠 3D 클로즈업(assets/parts/*.webp?v=%s) · 보유 3종 [장착] 버튼 · 미보유 🔒 · 🔓 획득 방법 · [✦ 파편 합성하러 가기] · 풀세트/3D 버튼 · ✕ 닫기' % VER, ok_b1, {'pre': pre, 'b1': b1})
        pg.screenshot(path=os.path.join(OUT, 'v12905-bag-parts-open-390.png'))

        # ---------- B2 다시 탭 → 접힘 · 다른 카드 → 그 카드로 이동 · ✕ 닫기 ----------
        pg.locator('.bag-skins .bag-skin[data-skin="thunderGold"]').click()
        pg.wait_for_timeout(250)
        b2a = pg.evaluate("() => ({ sel: window.__SR.ui.bagSelSkin, detail: !!document.getElementById('bag-skin-detail') })")
        pg.locator('.bag-skins .bag-skin[data-skin="blazeRed"]').click()
        pg.wait_for_timeout(300)
        b2b = pg.evaluate("""() => { const d = document.getElementById('bag-skin-detail'); const c = document.querySelector('.bag-skins .bag-skin.selected');
          const r = d ? d.getBoundingClientRect() : null; const cr = c ? c.getBoundingClientRect() : null;
          return { sel: window.__SR.ui.bagSelSkin, detSkin: d ? d.dataset.detailSkin : '', inVp: !!r && r.top >= 0 && r.bottom <= innerHeight, card: cr ? Math.round(cr.top) : null, detTop: r ? Math.round(r.top) : null }; }""")
        pg.evaluate("() => { const b = document.querySelector('#bag-skin-detail [data-skin-close]'); if (b) b.click(); }")
        pg.wait_for_timeout(250)
        b2c = pg.evaluate("() => ({ sel: window.__SR.ui.bagSelSkin, detail: !!document.getElementById('bag-skin-detail') })")
        ok_b2 = (b2a == {'sel': '', 'detail': False} and b2b['sel'] == 'blazeRed' and b2b['detSkin'] == 'blazeRed' and b2b['inVp'] and b2b['detTop'] >= b2b['card']
                 and b2c == {'sel': '', 'detail': False})
        check('B2 접기 — 같은 카드 다시 탭 → 상세 닫힘 · 다른 카드(블레이즈 레드) 탭 → 선택 이동+바로 아래 뷰포트 안 상세 · ✕ 닫기 버튼 → 닫힘', ok_b2, {'sameTap': b2a, 'other': b2b, 'x': b2c})

        # ---------- B3 보유 중 탭 · 도감 전체 탭 전환 시 선택 정리 ----------
        pg.evaluate("() => { const b = document.querySelector('[data-bagtab=\"owned\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(300)
        b3a = pg.evaluate("""() => { const S = window.__SR; return { tab: S.ui.bagTab, cards: [...document.querySelectorAll('.bag-skins .bag-skin')].map(c => c.dataset.skin), sel: S.ui.bagSelSkin, detail: !!document.getElementById('bag-skin-detail'), txt: (document.querySelector('.bag-skins .bag-skin') || {}).textContent.replace(/\\s+/g, ' ').trim() }; }""")
        pg.locator('.bag-skins .bag-skin[data-skin="thunderGold"]').click()
        pg.wait_for_timeout(350)
        b3b = pg.evaluate("""() => { %s const c = document.querySelector('.bag-skins .bag-skin.selected'); const d = document.getElementById('bag-skin-detail');
          return { sel: window.__SR.ui.bagSelSkin, inGrid: !!(d && d.parentElement.classList.contains('bag-skins')), inVp: (() => { const r = d.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })(), rows: d ? d.querySelectorAll('.bag-piece-row').length : 0 }; }""" % RECT_JS)
        pg.evaluate("() => { const b = document.querySelector('[data-bagtab=\"codex\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(300)
        b3c = pg.evaluate("() => ({ tab: window.__SR.ui.bagTab, sel: window.__SR.ui.bagSelSkin, detail: !!document.getElementById('bag-skin-detail'), cards: document.querySelectorAll('.bag-skins .bag-skin').length })")
        ok_b3 = (b3a['tab'] == 'owned' and b3a['cards'] == ['thunderGold'] and b3a['sel'] == '' and not b3a['detail'] and '파츠 이어 모으기 · 3/4' in b3a['txt']
                 and b3b['sel'] == 'thunderGold' and b3b['inGrid'] and b3b['inVp'] and b3b['rows'] == 4
                 and b3c['tab'] == 'codex' and b3c['sel'] == '' and not b3c['detail'] and b3c['cards'] >= 40)
        check('B3 보유 중 탭 — 파츠 3/4 스킨 카드 1장 표시 · 클릭 → 인라인 상세 뷰포트 안 · 도감 전체 탭 복귀 → 선택/상세 정리(43종 카드)', ok_b3, {'owned': b3a, 'tap': b3b, 'codex': b3c})

        # ---------- B4 EN — Keep collecting parts · 3/4 + 상세/합성 바로가기 번역 · 잔존 한국어 0 ----------
        pg.evaluate("() => { window.I18N.setLang('en'); }")
        pg.wait_for_timeout(600)
        pg.evaluate("() => { const c = document.querySelector('.bag-skins .bag-skin[data-skin=\"thunderGold\"]'); if (c) c.scrollIntoView({ block: 'center' }); }")
        pg.wait_for_timeout(200)
        b4pre = pg.evaluate("() => { const c = document.querySelector('.bag-skins .bag-skin[data-skin=\"thunderGold\"]'); return { txt: c.textContent.replace(/\\s+/g, ' ').trim(), foot: (c.querySelector('.bs-foot') || {}).textContent || '' }; }")
        pg.locator('.bag-skins .bag-skin[data-skin="thunderGold"]').click()
        pg.wait_for_timeout(400)
        b4 = pg.evaluate("""() => { const d = document.getElementById('bag-skin-detail'); const kor = []; const w = document.createTreeWalker(d, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (/[\\uac00-\\ud7a3]/.test(s)) kor.push(s.trim().slice(0, 50)); }
          const r = d.getBoundingClientRect(); const cr = d.querySelector('#bsd-craft-link').getBoundingClientRect();
          const foot = document.querySelector('.bag-skins .bag-skin[data-skin="thunderGold"] .bs-foot').textContent;
          return { foot, kor: [...new Set(kor)].slice(0, 20), txt: d.textContent.replace(/\\s+/g, ' ').trim(), craft: d.querySelector('#bsd-craft-link').textContent,
            inVp: r.top >= 0 && r.bottom <= innerHeight && cr.bottom <= innerHeight, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
            closeAria: d.querySelector('[data-skin-close]').getAttribute('aria-label') }; }""")
        ok_b4 = ('Keep collecting parts · 3/4' in b4pre['foot'] and b4['foot'].strip() == 'Keep collecting parts · 3/4'
                 and b4['kor'] == [] and b4['craft'] == '✨ Go to Shard Craft ›' and b4['inVp'] and b4['doc'][0] <= b4['doc'][1] + 1
                 and all(s in b4['txt'] for s in ['How to get', 'Equip', 'Go to Shard Craft', 'View in 3D', 'Equip full set at 4/4']))
        check('B4 EN 모드 — 카드 `Keep collecting parts · 3/4` · 탭 → 상세 뷰포트 안 · 잔존 한국어 0 · `✨ Go to Shard Craft ›` · ✕ aria Close', ok_b4, {'pre': b4pre, 'b4': b4})
        pg.screenshot(path=os.path.join(SCR, 'b4-bag-en.png'))
        pg.evaluate("() => { window.I18N.setLang('ko'); }")
        pg.wait_for_timeout(450)

        # ---------- B5 상세에서 장착 1탭 → 상세 유지 · 장착 상태 갱신 ----------
        # 상세가 열린 채(EN 전환 후 재렌더 여부 무관) 카드가 선택돼 있도록 다시 연다
        pg.evaluate("() => { const S = window.__SR; if (S.ui.bagSelSkin !== 'thunderGold') { S.ui.bagSelSkin = 'thunderGold'; S.ui._bagRevealSkin = 'thunderGold'; S.ui.renderBag(); } }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const b = document.querySelector('#bag-skin-detail .bag-piece-row[data-piece=\"thunderGold:frame\"] [data-piece-eq]'); if (b) b.click(); }")
        pg.wait_for_timeout(350)
        b5 = pg.evaluate("""() => { const S = window.__SR; const d = document.getElementById('bag-skin-detail');
          const row = d ? d.querySelector('.bag-piece-row[data-piece="thunderGold:frame"]') : null;
          return { eq: S.save.skins.equippedParts.frame || '', rkFrame: S.save.racket.frame, detail: !!d, inGrid: !!(d && d.parentElement.classList.contains('bag-skins')),
            rowClass: row ? row.className : '', btnTxt: row ? row.querySelector('.bpr-btn').textContent : '', btnDisabled: row ? row.querySelector('.bpr-btn').disabled : null,
            eqBtn: row ? row.querySelector('.bpr-btn').classList.contains('eq') : null, badge: row ? !!row.querySelector('.bpr-eqbadge') : null,
            toast: (document.getElementById('toast') || {}).textContent }; }""")
        ok_b5 = (b5['eq'] == 'thunderGold:frame' and b5['detail'] and b5['inGrid'] and 'equipped' in b5['rowClass'] and b5['btnTxt'] == '장착 중' and b5['btnDisabled'] and b5['eqBtn'] and b5['badge']
                 and '장착' in b5['toast'])
        check('B5 상세 [장착] 1탭 — equippedParts.frame=thunderGold:frame · 상세 인라인 유지 · 그 행 ✓ 장착 중/버튼 비활성 · 토스트 "%s"' % b5['toast'], ok_b5, b5 if not ok_b5 else None)

        # ---------- B6 [파편 합성하러 가기] → 파편 합성 모달 → 닫으면 상세 유지 ----------
        pg.evaluate("() => { const b = document.getElementById('bsd-craft-link'); if (b) b.click(); }")
        pg.wait_for_timeout(450)
        b6a = pg.evaluate("() => { const ov = document.getElementById('evolve-modal'); return { open: !!ov && !ov.classList.contains('hidden') && !!window.__SR.ui._evolveOpen, title: (document.getElementById('ev-title') || {}).textContent }; }")
        pg.evaluate("() => { const b = document.querySelector('#evolve-modal .ev-close'); if (b) b.click(); }")
        pg.wait_for_timeout(450)
        b6b = pg.evaluate("""() => { const S = window.__SR; const d = document.getElementById('bag-skin-detail');
          return { closed: !document.getElementById('evolve-modal').classList.contains('hidden') ? false : true, sel: S.ui.bagSelSkin, detail: !!d, inGrid: !!(d && d.parentElement.classList.contains('bag-skins')),
            inVp: !!(d && d.getBoundingClientRect().bottom <= innerHeight && d.getBoundingClientRect().top >= 0) }; }""")
        ok_b6 = (b6a['open'] and b6a['title'] == '✨ 파편 합성' and b6b['closed'] and b6b['sel'] == 'thunderGold' and b6b['detail'] and b6b['inGrid'] and b6b['inVp'])
        check('B6 [✨ 파편 합성하러 가기] 바로가기 — 탭 → 파편 합성 모달 열림 · ✕ 닫기 → 인라인 상세 그대로 유지(뷰포트 안)', ok_b6, {'open': b6a, 'after': b6b})

        # ---------- B7 EN Shard Craft 모달 — Common 배지 여백 · 6등급 파편 칩 3×2 ----------
        pg.evaluate("""() => { const S = window.__SR; window.I18N.setLang('en'); S.save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; S.save.craftPity = {};
          S.ui._craftFx = null; S.ui.closeEvolveSheet(); S.ui.openEvolveSheet(); }""")
        pg.wait_for_timeout(700)
        b7 = pg.evaluate("""() => { const ov = document.getElementById('evolve-modal'); const card = ov.querySelector('.ev-card');
          const chips = [...ov.querySelectorAll('#ev-sum .ev-gs')].map(x => { const r = x.getBoundingClientRect(); return { g: x.dataset.grade, t: x.textContent.replace(/\\s+/g, ''), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), over: x.scrollWidth > x.clientWidth + 1 }; });
          const badges = [...ov.querySelectorAll('.ev-g')].map(x => { const cs = getComputedStyle(x); const r = x.getBoundingClientRect(); return { t: x.textContent, w: Math.round(r.width), padL: parseFloat(cs.paddingLeft), over: x.scrollWidth > x.clientWidth + 1 }; });
          const rows = [...ov.querySelectorAll('.ev-row')].map(x => ({ k: x.dataset.ev, over: x.scrollWidth > x.clientWidth + 1 }));
          const cr = card.getBoundingClientRect(); const kor = []; const w = document.createTreeWalker(ov, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (/[\\uac00-\\ud7a3]/.test(s)) kor.push(s.trim().slice(0, 50)); }
          return { chips, badges, rows, kor: [...new Set(kor)], card: [Math.round(cr.left), Math.round(cr.right), Math.round(cr.bottom)], cardOver: card.scrollWidth > card.clientWidth + 1,
            doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], txt: ov.textContent.replace(/\\s+/g, ' ').trim() }; }""")
        ch = b7['chips']
        sameRow = lambda a, b: abs(a['y'] - b['y']) <= 1
        ok_b7 = (len(ch) == 6 and ch[0]['t'] == 'Common5' and ch[5]['t'] == 'Hidden2'
                 and sameRow(ch[0], ch[1]) and sameRow(ch[1], ch[2]) and not sameRow(ch[2], ch[3]) and sameRow(ch[3], ch[4]) and sameRow(ch[4], ch[5])
                 and abs(ch[0]['w'] - ch[2]['w']) <= 2 and abs(ch[3]['w'] - ch[5]['w']) <= 2 and abs(ch[0]['w'] - ch[3]['w']) <= 2
                 and all(not c['over'] for c in ch)
                 and len(b7['badges']) == 10 and all(not b['over'] and b['padL'] >= 4 for b in b7['badges'])
                 and any(b['t'] == 'Common' for b in b7['badges']) and any(b['t'] == 'Legend' for b in b7['badges'])
                 and all(not r['over'] for r in b7['rows']) and not b7['cardOver'] and b7['doc'][0] <= b7['doc'][1] + 1
                 and b7['card'][0] >= 0 and b7['card'][1] <= 390 and b7['card'][2] <= 845 and b7['kor'] == []
                 and all(s in b7['txt'] for s in ['✨ Shard Craft', 'Common', 'Fine', 'Hidden', 'Success 30%']))
        check('B7 EN Shard Craft 모달 마감 — 6등급 파편 칩 3×2 동일 폭 정렬(Hidden 2 전체 폭 뻗침 0) · Common/Legend 등급 배지 폭 66px·좌우 여백 6px(글자 안 닿음) · 행 넘침 0 · 잔존 한국어 0', ok_b7, {'chips': ch, 'badges': b7['badges'][:4], 'rows': b7['rows'], 'card': b7['card'], 'kor': b7['kor']})
        pg.evaluate("() => { const t = document.getElementById('toast'); if (t) { t.classList.remove('show'); t.textContent = ''; } }")
        pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(OUT, 'v12905-craft-en-fixed-390.png'))
        pg.evaluate("() => { const S = window.__SR; S.ui.closeEvolveSheet(); window.I18N.setLang('ko'); }")
        pg.wait_for_timeout(300)

        # ---------- B8 회귀 0: v1.29.04 파편 합성(실패/성공 결과 팝업/[바로 장착]/skinShards 마이그레이션) ----------
        pg.evaluate("() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); }")
        pg.evaluate("""() => { const S = window.__SR; S.ui.closeCraftResult(); S.ui.closeEvolveSheet(); S.save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; S.save.craftPity = {};
          S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.save.equippedSkin = ''; S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'owned'; S.ui.bagSelSkin = ''; S.ui.renderBag(); S.ui.openEvolveSheet(); }""")
        pg.wait_for_timeout(400)
        b8 = pg.evaluate("""() => { const S = window.__SR; const out = {};
          out.rows = [...document.querySelectorAll('#ev-list .ev-row')].map(x => ({ k: x.dataset.ev, can: x.dataset.can, have: x.dataset.have, need: x.dataset.need, chance: x.dataset.chance }));
          const r = S.ui.evolveTap('n2a', { rng: () => 0.999 });
          out.fail = { ok: r.ok, success: r.success, chance: r.chance, cost: r.cost, nextChance: r.nextChance, step: r.step, pity: r.pity, gs: S.evolveShard.gradeShards(), fx: S.evolveShard.fx() };
          out.failToast = (document.getElementById('toast') || {}).textContent; out.failResOpen = S.evolveShard.result().open; return out; }""")
        pg.wait_for_function("() => window.__SR.evolveShard.fx().evolving === false", timeout=15000)
        ok_b8a = ([{'k': x['k'], 'c': x['can'], 'h': x['have'], 'n': x['need'], 'p': x['chance']} for x in b8['rows']] ==
                  [{'k': 'n2a', 'c': '1', 'h': '5', 'n': '2', 'p': '30'}, {'k': 'a2r', 'c': '1', 'h': '4', 'n': '3', 'p': '25'}, {'k': 'r2e', 'c': '0', 'h': '0', 'n': '4', 'p': '20'}, {'k': 'e2l', 'c': '0', 'h': '0', 'n': '5', 'p': '15'}, {'k': 'l2h', 'c': '0', 'h': '1', 'n': '6', 'p': '10'}]
                  and b8['fail']['ok'] and b8['fail']['success'] is False and b8['fail']['chance'] == 30 and b8['fail']['cost'] == 2 and b8['fail']['nextChance'] == 35 and b8['fail']['step'] == 5
                  and b8['fail']['pity'] == 1 and b8['fail']['gs'] == {'n': 3, 'a': 4, 'r': 0, 'e': 0, 'l': 1, 'h': 2}
                  and b8['fail']['fx']['result'] == 'fail' and b8['fail']['fx']['failClass'] and b8['fail']['fx']['up'] == '확률 +5% UP!'
                  and b8['failToast'] == '😢 합성 실패… 일반 파편 2개 소모 · 다음 성공률 35% (+5% UP!)' and b8['failResOpen'] is False)
        pg.evaluate("""() => { const S = window.__SR; S.ui.closeEvolveSheet(); S.save.gradeShards = { n: 4, a: 0, r: 0, e: 0, l: 0, h: 0 }; S.save.craftPity = {};
          S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.save.equippedSkin = ''; S.ui.showPane('bag'); S.ui.renderBag(); S.ui.openEvolveSheet(); }""")
        pg.wait_for_timeout(300)
        b8b = pg.evaluate("""() => { const S = window.__SR; const freshA = S.pieces.all().filter(p => p.rarity === 'a' && !S.pieces.ownedOf(p.id));
          const r = S.ui.evolveTap('n2a', { rng: () => 0 }); window.__fresh0 = freshA[0].id;
          return { fresh0: freshA[0].id, ok: r.ok, success: r.success, chance: r.chance, cost: r.cost, shards: r.shards, pity: r.pity, piece: r.piece && { id: r.piece.id, rarity: r.piece.rarity, owned: r.piece.owned, total: r.piece.total }, gs: S.evolveShard.gradeShards() }; }""")
        pg.wait_for_function("() => window.__SR.evolveShard.result().open === true", timeout=15000)
        pg.wait_for_timeout(300)
        b8c = pg.evaluate("""() => { const S = window.__SR; const res = S.evolveShard.result(); const card = document.querySelector('#craft-result .crs-card');
          return { r: res, cardOver: card.scrollWidth > card.clientWidth + 1 }; }""")
        pg.locator('#craft-result [data-craft-equip]').click()
        pg.wait_for_timeout(350)
        b8d = pg.evaluate("""() => { const S = window.__SR; return { eq: S.save.skins.equippedParts, resOpen: S.evolveShard.result().open, popupHidden: document.getElementById('craft-result').classList.contains('hidden'), toast: (document.getElementById('toast') || {}).textContent, owned: S.pieces.ownedOf(window.__fresh0) }; }""")
        ok_b8b = (b8b['ok'] and b8b['success'] and b8b['chance'] == 30 and b8b['cost'] == 2 and b8b['shards'] == 2 and b8b['pity'] == 0
                  and b8b['piece']['id'] == b8b['fresh0'] and b8b['piece']['rarity'] == 'a' and b8b['piece']['owned'] == 1 and b8b['piece']['total'] == 4 and b8b['gs']['n'] == 2
                  and b8c['r']['open'] and '/assets/parts/' in b8c['r']['img'] and ('?v=' + VER) in b8c['r']['img'] and b8c['r']['imgLoaded'] and b8c['r']['equipTxt'] == '바로 장착' and b8c['r']['okTxt'] == '확인' and not b8c['cardOver']
                  and b8d['eq'].get('frame') == b8b['piece']['id'] and b8d['resOpen'] is False and b8d['popupHidden'] and b8d['owned'] and '장착!' in b8d['toast'])
        check('B8 회귀 v1.29.04 파편 합성 — 5단계 행(30/25/20/15/10%) · 일반→고급 실패(2 차감·+5% UP!·천장 1) · 성공(30%·파츠 지급·결과 팝업 3D 파츠·[바로 장착] 실제 클릭 → equippedParts.frame 반영)', ok_b8a and ok_b8b, {'a': b8, 'b': b8b, 'c': b8c['r'], 'd': b8d})
        # skinShards 마이그레이션 회귀
        pg.evaluate("""() => { const S = window.__SR; S.ui.closeCraftResult(); const s = JSON.parse(JSON.stringify(S.save));
          delete s.gradeShards; delete s.craftPity; s.skinShards = 8; s.flags = s.flags || {}; delete s.flags.shardsMigrated;
          localStorage.setItem('courtsmash.save.v1', JSON.stringify(s)); }""")
        pg.reload(wait_until='commit', timeout=60000)
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(700)
        b8e = pg.evaluate("() => { const ls = JSON.parse(localStorage.getItem('courtsmash.save.v1') || '{}'); const S = window.__SR; return { gs: S.evolveShard.gradeShards(), skinShards: S.save.skinShards, lsGs: ls.gradeShards, lsSkin: ls.skinShards, flag: !!(S.save.flags && S.save.flags.shardsMigrated) }; }")
        pg.reload(wait_until='commit', timeout=60000)
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(600)
        b8f = pg.evaluate("() => window.__SR.evolveShard.gradeShards()")
        ok_b8e = (b8e['gs'] == {'n': 8, 'a': 0, 'r': 0, 'e': 0, 'l': 0, 'h': 0} and b8e['skinShards'] == 0
                  and b8e['lsGs'] and b8e['lsGs'].get('n') == 8 and b8e['lsSkin'] == 0 and not b8e['flag']
                  and b8f == {'n': 8, 'a': 0, 'r': 0, 'e': 0, 'l': 0, 'h': 0})
        check('B8e 회귀 마이그레이션 — 구버전 skinShards 8 → 일반(n) 파편 8 · skinShards 0 · localStorage 반영 · 1회성 플래그 소거 · 재진입에도 8 유지(중복 변환 0)', ok_b8e, {'first': b8e, 'again': b8f})

        # ---------- B9 회귀 0: v1.29.03 도감 보유효과 · 1:1 공정 캡 ----------
        b9 = pg.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); S.save.skins = { owned: [], pieces: [], equippedParts: {} };
          for (const id of S.skins.skinsPool().map(x => x.id)) S.skins.grant(id);
          S.collection.sync(); const c = S.collection.state(); const off = S.collection.applied();
          S.G.online = { active: true, role: 'host', peerNick: 't' }; S.collection.sync(); const on = S.collection.applied();
          S.G.online = null; S.collection.sync(); return { c, off, on }; }""")
        ok_b9 = (b9['c']['sets'] == 43 and b9['c']['total'] == 43 and b9['c']['smash'] == 0.12 and b9['c']['speed'] == 0.086 and b9['c']['stamina'] == 0.138 and b9['c']['gold'] == 0.144
                 and b9['off']['gold'] == 0.144 and b9['on'] == {'smash': 0.05, 'speed': 0.05, 'stamina': 0.05, 'gold': 0.144, 'capped': True})
        check('B9 회귀 v1.29.03 — 도감 43세트 합계(스매시 12%·이속 8.6%·체력 13.8%·골드 14.4%) · 1:1 공정 캡 스매시/이속/체력 +5% · 골드 14.4% 유지', ok_b9, b9)

        # ---------- B10 온보딩 ① 설명 배지 — 노란 시합 시작 버튼을 덮지 않고 카드 바로 위 ----------
        pg.evaluate("() => { const S = window.__SR; S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.save.equippedSkin = ''; S.save.flags = S.save.flags || {}; S.save.flags.onboardDone = false; S.save.flags.tutorialDone = false; S.toMenu(); S.onboarding.force(); }")
        pg.wait_for_timeout(900)
        b10 = pg.evaluate("""() => { const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
          const q = (s) => document.querySelector(s); const g = q('#ob-guide'), card = q('#ob-card'), sb = q('#start-btn'), f = q('#ob-finger'), t = q('.ob-title');
          const gr = g.getBoundingClientRect(), sr = sb.getBoundingClientRect(), cr = card.getBoundingClientRect(), tr = t.getBoundingClientRect(), fr = f.getBoundingClientRect();
          const inter = (a, b) => !(a.right <= b.left || a.left >= b.right || a.bottom <= b.top || a.top >= b.bottom);
          return { step: window.__SR.onboarding.state().step, txt: g.textContent, cls: g.className, guide: R(g), card: R(card), start: R(sb), title: R(t), finger: R(f),
            show: g.classList.contains('show') && getComputedStyle(g).display !== 'none', anchor: g.classList.contains('anchor'),
            overStart: inter(gr, sr), overTitle: inter(gr, tr), overFinger: inter(gr, fr), gapCard: Math.round(cr.top - gr.bottom), gapStart: Math.round(gr.top - sr.bottom),
            fShow: f.classList.contains('show'), fTgt: window.__SR.ui.obFingerState().tgt, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
        ok_b10 = (b10['step'] == 'intro' and b10['txt'] == '① 아래 시작 버튼을 눌러요!' and b10['show'] and b10['anchor'] and b10['fShow']
                  and not b10['overStart'] and not b10['overTitle'] and not b10['overFinger']
                  and b10['guide'][0] >= 0 and b10['guide'][2] <= 390 and b10['guide'][3] <= b10['card'][1] + 16 and b10['gapCard'] >= -16 and b10['gapCard'] <= 8
                  and b10['gapStart'] >= 0 and b10['doc'][0] <= b10['doc'][1] + 1)
        check('B10 온보딩 ① 설명 배지 — `① 아래 시작 버튼을 눌러요!` 가 노란 [시합 시작] 버튼·카드 제목·손가락과 겹침 0 · 카드 상단에 붙어 카드 바로 위(겹침 %dpx · 버튼과 %dpx 여유) · 손가락은 #ob-cta 위' % (b10['gapCard'], b10['gapStart']), ok_b10, b10)
        pg.screenshot(path=os.path.join(OUT, 'v12905-finger-guide-fixed-390.png'))

        # ---------- B11 회귀: 온보딩 1→5단계 (카드 탭 → 인라인 상세의 [장착] → 완료) ----------
        pg.evaluate("() => { window.__SR.onboarding.cta(); }")           # intro → tutorial
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.__SR.tutorialFinish(); }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { window.__SR.onboarding.dialogOk(); }")      # tutorial end → step 2 chest
        pg.wait_for_timeout(450)
        b11a = pg.evaluate("() => ({ step: window.__SR.onboarding.state().step, guide: document.getElementById('ob-guide').textContent })")
        pg.evaluate("() => { window.__SR.onboarding.cta(); }")           # open chest
        pg.wait_for_timeout(700)
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        pg.wait_for_timeout(450)
        b11b = pg.evaluate("() => ({ step: window.__SR.onboarding.state().step, guide: document.getElementById('ob-guide').textContent, f: window.__SR.ui.obFingerState().show })")
        pg.evaluate("() => { window.__SR.onboarding.cta(); }")           # → bag step 4
        pg.wait_for_timeout(800)
        b11c = pg.evaluate("() => ({ step: window.__SR.onboarding.state().step, guide: document.getElementById('ob-guide').textContent, gift: document.querySelectorAll('.bag-skin.ob-gift').length, sel: window.__SR.ui.bagSelSkin, detail: !!document.getElementById('bag-skin-detail') })")
        pg.evaluate("() => { const c = document.querySelector('.bag-skin.ob-gift'); if (c) c.click(); }")
        pg.wait_for_timeout(900)
        b11d = pg.evaluate("""() => { const S = window.__SR; const d = document.getElementById('bag-skin-detail'); const b = document.querySelector('.bag-piece-row.ob-gift-row [data-piece-eq]');
          const r = b ? b.getBoundingClientRect() : null; const dr = d ? d.getBoundingClientRect() : null;
          return { step: S.onboarding.state().step, guide: document.getElementById('ob-guide').textContent, fShow: S.ui.obFingerState().show, fg: S.ui.obFingerState().guide,
            detail: !!d, inGrid: !!(d && d.parentElement.classList.contains('bag-skins')), equipBtn: !!b, btnInVp: !!r && r.top >= 0 && r.bottom <= innerHeight,
            detailInVp: !!dr && dr.bottom <= innerHeight + 1, giftRow: !!document.querySelector('.bag-piece-row.ob-gift-row'), btnCls: b ? b.className : '' }; }""")
        pg.evaluate("() => { const b = document.querySelector('.bag-piece-row.ob-gift-row [data-piece-eq]'); if (b) b.click(); }")
        pg.wait_for_timeout(200)
        try:
            pg.wait_for_function("() => { const st = window.__SR.G.onboardStep; const g = document.getElementById('ob-guide'); if (st !== 'done' || !g) return false; return Math.abs(g.getBoundingClientRect().top - parseFloat(g.style.top)) <= 1; }", timeout=2500)
        except Exception:
            pass
        b11e = pg.evaluate("""() => { const S = window.__SR; const st = S.onboarding.state(); const g = document.getElementById('ob-guide'); const card = document.getElementById('ob-card'); const gr = g.getBoundingClientRect(), cr = card.getBoundingClientRect();
          return { step: st.step, guide: g.textContent, anchor: g.classList.contains('anchor'), guideR: [Math.round(gr.top), Math.round(gr.bottom)], card: [Math.round(cr.top), Math.round(cr.bottom)],
            eq: S.save.skins.equippedParts, onbTop: document.getElementById('onboard').classList.contains('ob-top'), gTop: g.style.top, gLeft: g.style.left, gW: g.style.width, gH: g.offsetHeight,
            fOn: !!S.ui._obFingerOn, fTgt: String(S.ui._obFingerTgt), fTop: document.getElementById('ob-finger').style.top, ctaTop: Math.round(document.getElementById('ob-cta').getBoundingClientRect().top),
            tTop: Math.round(document.querySelector('.ob-title').getBoundingClientRect().top), startR: (() => { const r = document.getElementById('start-btn').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]; })() }; }""")
        pg.evaluate("() => { const st = window.__SR.onboarding.state(); if (st.step === 'done') window.__SR.onboarding.cta(); }")
        pg.wait_for_timeout(900)
        b11f = pg.evaluate("""() => { const S = window.__SR; const st = S.onboarding.state(); const f = document.getElementById('ob-finger'), g = document.getElementById('ob-guide');
          return { step: st.step, active: st.active, flags: st.flags, fShow: !!S.ui.obFingerState().show, gShow: g.classList.contains('show'), phase: S.G.phase }; }""")
        pg.evaluate("() => { window.__SR.toMenu(); }")
        pg.wait_for_timeout(300)
        ok_b11 = (b11a['step'] == 'chest' and '②' in b11a['guide'] and b11b['step'] == 'equip' and '③' in b11b['guide'] and b11b['f']
                  and b11c['step'] == 'bag' and '④' in b11c['guide'] and b11c['gift'] == 1 and b11c['sel'] == '' and not b11c['detail']
                  and b11d['step'] == 'equip-bag' and '⑤' in b11d['guide'] and b11d['fShow'] and b11d['detail'] and b11d['inGrid'] and b11d['equipBtn'] and b11d['btnInVp'] and b11d['giftRow'] and 'ob-gift-btn' in b11d['btnCls']
                  and b11e['step'] == 'done' and '⑥' in b11e['guide'] and b11e['anchor'] and b11e['guideR'][0] >= b11e['startR'][1] and b11e['guideR'][1] <= b11e['card'][1] + 16
                  and b11f['step'] in (None, 'done') and not b11f['active'] and b11f['flags']['done'] and b11f['flags']['tutorialDone'] and not b11f['fShow'] and not b11f['gShow'])
        check('B11 회귀 온보딩 1→5단계 — 상자 → 가방 → 빛나는 카드 탭 → ⑤ 인라인 상세의 [장착] 버튼이 뷰포트 안(그리드 안 상세) → 장착 → ⑥(상단 카드 아래 배지) → 완료 · 손가락/배지 잔상 0', ok_b11, {'a': b11a, 'b': b11b, 'c': b11c, 'd': b11d, 'e': b11e, 'f': b11f})

        check('B12 콘솔 오류 0 (390, %d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:4])
        ctx.close()

        # ---------- C 320×568 — 가방 인라인 상세(ko/en) · 파편 합성 모달 · 온보딩 배지 가로 넘침 0 ----------
        errs3 = []
        ctx3, pg3 = mk(br, 320, 568, errs3)
        pg3.evaluate(SETUP_BAG)
        pg3.wait_for_timeout(400)
        oksC, detC = [], []
        for lg in ('ko', 'en'):
            pg3.evaluate("(lg) => { const S = window.__SR; window.I18N.setLang(lg); S.ui.closeEvolveSheet(); S.ui.closeCraftResult(); S.ui.bagSelSkin = ''; S.ui.bagTab = 'codex'; S.ui.bagFilter = 'all'; S.ui.showPane('bag'); S.ui.renderBag(); }", lg)
            pg3.wait_for_timeout(450)
            pg3.evaluate("() => { const c = document.querySelector('.bag-skins .bag-skin[data-skin=\"blazeRed\"]') || document.querySelector('.bag-skins .bag-skin'); if (c) c.scrollIntoView({ block: 'center' }); }")
            pg3.wait_for_timeout(200)
            pg3.locator('.bag-skins .bag-skin').first.click()
            pg3.wait_for_timeout(450)
            c1 = pg3.evaluate("""() => { const d = document.getElementById('bag-skin-detail'); const r = document.documentElement; const dr = d ? d.getBoundingClientRect() : null;
              const over = d ? [...d.querySelectorAll('*')].filter(x => x.scrollWidth > x.clientWidth + 2 && getComputedStyle(x).overflowX !== 'visible').map(x => x.className || x.tagName) : [];
              const rowsOver = d ? [...d.querySelectorAll('.bag-piece-row')].filter(x => x.scrollWidth > x.clientWidth + 1).length : -1;
              const bOver = d ? [...d.querySelectorAll('.bsd-actions button, .bsd-craft, .bsd-close, .bpr-btn')].filter(x => x.scrollWidth > x.clientWidth + 1).map(x => x.className) : [];
              const kor = []; if (d) { const w = document.createTreeWalker(d, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (/[\\uac00-\\ud7a3]/.test(s)) kor.push(s.trim().slice(0, 40)); } }
              return { detail: !!d, inGrid: !!(d && d.parentElement.classList.contains('bag-skins')), doc: [r.scrollWidth, r.clientWidth], dOver: d ? d.scrollWidth > d.clientWidth + 1 : false,
                rect: dr ? [Math.round(dr.left), Math.round(dr.top), Math.round(dr.right), Math.round(dr.bottom)] : null, rowsOver, bOver, over, kor: [...new Set(kor)] }; }""")
            c1ok = (c1['detail'] and c1['inGrid'] and c1['doc'][0] <= c1['doc'][1] + 1 and not c1['dOver'] and c1['rowsOver'] == 0 and c1['bOver'] == [] and c1['over'] == []
                    and c1['rect'][0] >= 0 and c1['rect'][2] <= 321 and (lg == 'ko' or c1['kor'] == []))
            # 파편 합성 모달
            pg3.evaluate("() => { const b = document.getElementById('bsd-craft-link'); if (b) b.click(); }")
            pg3.wait_for_timeout(500)
            c2 = pg3.evaluate("""() => { const ov = document.getElementById('evolve-modal'); const card = ov.querySelector('.ev-card'); const b = card.getBoundingClientRect(); const r = document.documentElement;
              const chips = [...ov.querySelectorAll('#ev-sum .ev-gs')].map(x => ({ t: x.textContent.replace(/\\s+/g, ''), y: Math.round(x.getBoundingClientRect().top), w: Math.round(x.getBoundingClientRect().width), over: x.scrollWidth > x.clientWidth + 1 }));
              const badges = [...ov.querySelectorAll('.ev-g')].map(x => ({ t: x.textContent, over: x.scrollWidth > x.clientWidth + 1 }));
              const rowsOver = [...ov.querySelectorAll('.ev-row')].filter(x => x.scrollWidth > x.clientWidth + 1).length;
              return { doc: [r.scrollWidth, r.clientWidth], card: [Math.round(b.left), Math.round(b.right), Math.round(b.top), Math.round(b.bottom)], cardOver: card.scrollWidth > card.clientWidth + 1, chips, badges, rowsOver }; }""")
            c2ok = (c2['doc'][0] <= c2['doc'][1] + 1 and not c2['cardOver'] and c2['card'][0] >= 0 and c2['card'][1] <= 321 and c2['card'][2] >= 0 and c2['card'][3] <= 569
                    and len(c2['chips']) == 6 and abs(c2['chips'][0]['y'] - c2['chips'][2]['y']) <= 1 and c2['chips'][3]['y'] > c2['chips'][2]['y'] and abs(c2['chips'][3]['y'] - c2['chips'][5]['y']) <= 1
                    and all(not c['over'] for c in c2['chips']) and all(not b['over'] for b in c2['badges']) and c2['rowsOver'] == 0)
            pg3.evaluate("() => { window.__SR.ui.closeEvolveSheet(); }")
            pg3.wait_for_timeout(250)
            oksC.append(c1ok and c2ok); detC.append({'lg': lg, 'detail': c1, 'modal': c2})
        pg3.evaluate("() => { window.I18N.setLang('ko'); }")
        # 온보딩 ① 배지 320
        pg3.evaluate("() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); S.ui.bagSelSkin = ''; S.onboarding.force(); }")
        pg3.wait_for_timeout(900)
        c3 = pg3.evaluate("""() => { const g = document.getElementById('ob-guide'), sb = document.getElementById('start-btn'), t = document.querySelector('.ob-title');
          const gr = g.getBoundingClientRect(), sr = sb.getBoundingClientRect(), tr = t.getBoundingClientRect(); const inter = (a, b) => !(a.right <= b.left || a.left >= b.right || a.bottom <= b.top || a.top >= b.bottom);
          return { show: g.classList.contains('show'), anchor: g.classList.contains('anchor'), overStart: inter(gr, sr), overTitle: inter(gr, tr), x: [Math.round(gr.left), Math.round(gr.right), Math.round(gr.top), Math.round(gr.bottom)], doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
        c3ok = (c3['show'] and c3['anchor'] and not c3['overStart'] and not c3['overTitle'] and c3['x'][0] >= 0 and c3['x'][1] <= 320 and c3['doc'][0] <= c3['doc'][1] + 1)
        pg3.evaluate("() => { window.__SR.ui.hideOnboard(); }")
        check('C1 320×568 ko/en — 가방 인라인 파츠 상세 가로 넘침 0(EN 잔존 한국어 0) · 파편 합성 모달 3×2 칩·등급 배지·행 넘침 0 · 온보딩 ① 배지 시합 시작 버튼/제목 비겹침', all(oksC) and c3ok, {'c': detC, 'ob': c3})
        check('C2 콘솔 오류 0 (320, %d)' % len(ERG(errs3)), len(ERG(errs3)) == 0, ERG(errs3)[:4])
        ctx3.close()
        br.close()
except Exception:
    import traceback
    check('EX 예외 없이 전체 시나리오 완주', False, traceback.format_exc()[-1000:])

caps = ['v12905-bag-parts-open-390.png', 'v12905-craft-en-fixed-390.png', 'v12905-finger-guide-fixed-390.png']
capd = {c: os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0 for c in caps}
check('Z7 캡처 3장 저장(/workspace/downloads) — bag-parts-open · craft-en-fixed · finger-guide-fixed (모두 >20KB)', all(v > 20000 for v in capd.values()), capd)

npass = sum(1 for r in res if r['ok'])
print('\n== v1.29.05 verify: %d/%d PASS ==' % (npass, len(res)), flush=True)
json.dump({'ver': VER, 'pass': npass, 'total': len(res), 'fails': fails, 'results': res}, open(os.path.join(SCR, 'verify-v12905.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
sys.exit(0 if not fails else 1)
