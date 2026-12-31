# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.92 — ① 상점(#keychest) 100vw×100dvh 완전 풀스크린 · ② 오늘의 상점 6칸 3열×2줄 ·
③ 새 가격표(일반 파츠 500G · 스킬 조각 ×2 350G / ×4 600G · 에픽 파츠 🔑15 / 전설 파츠 🔑35 · 히든 제외) ·
④ 보스 등장 배너 "BOSS 등장!" 고딕 폰트 교정 · ⑤ 상자 6종 skinChance 상향(40/60/80/100/100/100%) 검증."""
import hashlib
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import threading
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9602
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch92'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k))
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v92=%d' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))[:520] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e and 'KHR_parallel_shader_compile' not in e]


def cap(pg, path):
    for k in range(3):
        try:
            pg.screenshot(path=path, timeout=30000)
            return True
        except Exception as e:
            print('shot retry', k, str(e)[:60], flush=True)
            pg.wait_for_timeout(300)
    return False


def new_page(br, w, h, url, errs, dsf=1, init=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    return ctx, pg


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def text_contrast(im, W, H, box, rw=390.0, rh=844.0):
    if not box:
        return None
    sx, sy = W / rw, H / rh
    reg = im[int(box['t'] * sy):int(box['b'] * sy), int(box['l'] * sx):int(box['r'] * sx)]
    if reg.size == 0:
        return None
    lum = 0.2126 * reg[:, :, 0] + 0.7152 * reg[:, :, 1] + 0.0722 * reg[:, :, 2]
    flat = np.sort(lum.reshape(-1))
    bg = float(np.median(flat))
    hi = float(np.percentile(flat, 96))
    lo = float(np.percentile(flat, 4))
    return round(max(hi - bg, bg - lo), 1)


SHOP_JS = """() => {
  const cs=(s)=>{const e=document.querySelector(s); if(!e) return null; const c=getComputedStyle(e); const r=e.getBoundingClientRect(); return {fs:parseFloat(c.fontSize),fw:c.fontWeight,w:Math.round(r.width),h:Math.round(r.height),l:Math.round(r.left),r:Math.round(r.right),t:Math.round(r.top),b:Math.round(r.bottom),ff:c.fontFamily};};
  const ov=document.getElementById('keychest'); const card=ov.querySelector('.kc-card'); const cr=card.getBoundingClientRect(); const oc=getComputedStyle(ov); const cc=getComputedStyle(card);
  const grid=document.getElementById('kc-daily-grid'); const cols=getComputedStyle(grid).gridTemplateColumns.split(' ').length;
  const cells=[...grid.querySelectorAll('.kcd-cell')];
  const rows=new Set(cells.map(c=>Math.round(c.getBoundingClientRect().top))).size;
  const ovCells=cells.filter(c=>c.scrollWidth>c.clientWidth+1).length;
  const ovInner=[];
  cells.forEach((c,ci)=>{ c.querySelectorAll('.kcd-name,.kcd-price,.kcd-grade,.kcd-ico,.kcd-hot').forEach(e=>{ const er=e.getBoundingClientRect(), cr2=c.getBoundingClientRect(); if(er.right>cr2.right+1||er.left<cr2.left-1||e.scrollWidth>e.clientWidth+1) ovInner.push([ci,e.className,Math.round(er.left),Math.round(er.right),Math.round(cr2.left),Math.round(cr2.right),e.scrollWidth,e.clientWidth]); }); });
  const shops=[...document.querySelectorAll('#kc-shop-chests .kcc-shop')];
  const ovShop=shops.filter(c=>[...c.querySelectorAll('.kcs-name,.kcs-meta,.kcs-buy,.kcs-have,.kcs-grade')].some(e=>e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().right>c.getBoundingClientRect().right+1||e.getBoundingClientRect().left<c.getBoundingClientRect().left-1));
  const hd=ov.querySelector('.kc-head'); const hc=getComputedStyle(hd);
  return { vw:innerWidth, vh:innerHeight,
    ovRect:[Math.round(ov.getBoundingClientRect().left),Math.round(ov.getBoundingClientRect().top),Math.round(ov.getBoundingClientRect().width),Math.round(ov.getBoundingClientRect().height)],
    ovPad:[oc.paddingTop,oc.paddingLeft,oc.paddingRight,oc.paddingBottom],
    card:[Math.round(cr.left),Math.round(cr.top),Math.round(cr.width),Math.round(cr.height)], cardSW:card.scrollWidth, cardCW:card.clientWidth, cardSH:card.scrollHeight, cardCH:card.clientHeight,
    cardRadius:cc.borderTopLeftRadius, cardBorder:cc.borderTopWidth, cardMargin:cc.margin, cardShadow:cc.boxShadow,
    headPos:hc.position, headTop:hc.top, headRect:[Math.round(hd.getBoundingClientRect().top),Math.round(hd.getBoundingClientRect().height)],
    cols, rows, n:cells.length, cellW: cells.length?Math.round(cells[0].getBoundingClientRect().width):0, ovCells, ovInner, ovShop:ovShop.length,
    name:cs('#kc-daily-grid .kcd-name'), price:cs('#kc-daily-grid .kcd-price'), grade:cs('#kc-daily-grid .kcd-grade'), ico:cs('#kc-daily-grid .kcd-ico'),
    keyPrice:cs('#kc-daily-grid .kcd-cell.cur-key .kcd-price'), keyName:cs('#kc-daily-grid .kcd-cell.cur-key .kcd-name'),
    kcsName:cs('#kc-shop-chests .kcs-name'), kcsMeta:cs('#kc-shop-chests .kcs-meta'), kcsBuy:cs('#kc-shop-chests .kcs-buy'), kcsArt:cs('#kc-shop-chests .kcs-art'),
    nameBox:(()=>{const e=document.querySelector('#kc-daily-grid .kcd-name'); if(!e) return null; const r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom)};})(),
    keyBox:(()=>{const e=document.querySelector('#kc-daily-grid .kcd-cell.cur-key .kcd-price'); if(!e) return null; const r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom)};})(),
    cells: cells.map(c=>({cls:c.className, cur:c.dataset.currency||'', price:c.dataset.price||'', piece:c.dataset.piece||'', txt:c.innerText.replace(/\\s+/g,' ').trim()})),
    shopTxt: shops.map(c=>c.innerText.replace(/\\s+/g,' ').trim()),
    walletKeys: (document.getElementById('kc-keys')||{}).textContent, walletCoins: (document.getElementById('kc-coins')||{}).textContent,
    dateTxt: (document.getElementById('kc-daily-date')||{}).textContent
  };
}"""

SET_LEVEL20 = """() => { const S=window.__SR; S.toMenu(); S.save.profile.level=20; S.save.dailyShop={date:'',topGrade:'',offers:[]}; S.save.keys=40; S.save.coins=3000; S.save.skins={owned:[],pieces:[],equippedParts:{}}; S.ui.refreshMenu(); S.ui.openKeyChest(); }"""

# ============================================================
# Z — 정적 검사
# ============================================================
print('== Z static ==', flush=True)
orig_ok, orig_det = True, {}
for f in ['racket3d.js', 'racketshim.js', 'smashsound.js']:
    wp = os.path.join(SRC, 'js', f)
    h_now = sha(wp)
    try:
        out = subprocess.check_output(['git', '-C', REPO, 'show', 'HEAD:badminton-rally-3d/js/' + f], stderr=subprocess.DEVNULL)
        h_head = hashlib.sha256(out).hexdigest()
    except Exception as e:
        h_head = 'ERR:' + str(e)[:40]
    orig_det[f] = [h_now[:12], h_head[:12]]
    if h_now != h_head:
        orig_ok = False
check('Z1 원본 3파일(racket3d.js·racketshim.js·smashsound.js) diff 0', orig_ok, orig_det)

idx = open(os.path.join(DIR, 'index.html'), encoding='utf-8').read()
appmin = open(os.path.join(DIR, 'js/app.min.js'), encoding='utf-8').read()
dsw = open(os.path.join(DIR, 'sw.js'), encoding='utf-8').read()
ssw = open(os.path.join(SRC, 'sw.js'), encoding='utf-8').read()
dcss = open(os.path.join(DIR, 'css/style.min.css'), encoding='utf-8').read()
scss = open(os.path.join(SRC, 'css/style.css'), encoding='utf-8').read()
main_src = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
ui_src = open(os.path.join(SRC, 'js/ui.js'), encoding='utf-8').read()
store_src = open(os.path.join(SRC, 'js/store.js'), encoding='utf-8').read()
cfg_src = open(os.path.join(SRC, 'js/config.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))

z2 = ("1.28.92" in idx and "?v=1.28.91" not in idx and "1.28.91" not in appmin and "VERSION = '1.28.92'" in dsw
      and "VERSION = '1.28.92'" in ssw and str(pkg.get('version', '')).endswith('1.28.92') and "APP_VER = '1.28.92'" in main_src)
check('Z2 버전 1.28.92 — dist index/sw · 소스 sw/main APP_VER · package.json · 1.28.91 빌드 잔존 0', z2,
      {'idx': '1.28.92' in idx, 'app91': appmin.count('1.28.91'), 'dsw': "1.28.92" in dsw, 'ssw': "1.28.92" in ssw, 'pkg': pkg.get('version')})

# 상자 6종 skinChance (사용자 확정 40/60/80/100/100/100%)
sc_ok = (re.search(r"wood:\s*\{[^\n]*skinChance: 0\.40", cfg_src) and re.search(r"rare:\s*\{[^\n]*skinChance: 0\.60", cfg_src)
         and re.search(r"epic:\s*\{[^\n]*skinChance: 0\.80", cfg_src) and re.search(r"master:\s*\{[^\n]*skinChance: 1\.00", cfg_src)
         and re.search(r"pro:\s*\{[^\n]*skinChance: 1\.00", cfg_src) and re.search(r"legend:\s*\{[^\n]*skinChance: 1\.00", cfg_src))
check('Z3 CHEST_TYPES skinChance 상향(소스 config.js) — 일반 40 · 레어 60 · 에픽 80 · 마스터/선수/레전드 100% 확정', bool(sc_ok), {'ok': bool(sc_ok)})

# 오늘의 상점 새 가격표 (소스 store.js)
z4_ok = ("export const DAILY_SHOP_PART_PRICE = 500;" in store_src and "DAILY_SHOP_SHARD_PACKS = [{ n: 2, price: 350 }, { n: 4, price: 600 }]" in store_src
         and "DAILY_SHOP_KEY_PRICE = { e: 15, l: 35 }" in store_src and "DAILY_SHOP_KEY_GRADES = ['e', 'l']" in store_src
         and "currency: 'key'" in store_src and "currency: 'coin'" in store_src and "save.dailyShop = { date, topGrade" in store_src
         and "reason: 'key'" in store_src)
check('Z4 store.js 새 가격표 — 일반 500G · 조각 350/600 · 에픽 🔑15 / 전설 🔑35 · key/coin 통화 구분 · 당일 상점 고정 저장', z4_ok)

# 상점 풀스크린 CSS · 폰트
z5_ok = ("#keychest > .kc-card" in scss and "width: 100vw" in scss and "height: 100dvh" in scss and "border-radius: 0" in scss
         and "position: sticky" in scss and "repeat(3, minmax(0, 1fr))" in scss
         and '@font-face' in scss and 'CSBossGothic' in scss and 'boss-gothic.woff2' in scss
         and os.path.exists(os.path.join(SRC, 'assets/fonts/boss-gothic.woff2')) and os.path.exists(os.path.join(DIR, 'assets/fonts/boss-gothic.woff2'))
         and os.path.getsize(os.path.join(SRC, 'assets/fonts/boss-gothic.woff2')) > 5000
         and 'CSBossGothic' in dcss and 'boss-gothic.woff2' in dcss and 'boss-gothic.woff2' in dsw and 'boss-gothic.woff2' in ssw
         and "grid-template-columns:repeat(3,minmax(0,1fr))" in dcss.replace(' ', ''))
check('Z5 CSS/자산 — #keychest 100vw×100dvh · sticky 헤더 · 3열 그리드 · CSBossGothic(@font-face + woff2 서브셋 36KB · dist/sw 포함)', z5_ok)

# 픽스처/기능 소스 정적
z6_ok = ("fxKeySpark(fromEl, opts)" in ui_src and "keySparkState()" in ui_src and "currency === 'key'" in ui_src
         and "data-currency" in ui_src and "cf-spark" in scss and "buy: (i, ms) => buyDailyOffer(i, ms)" in main_src
         and "Math.min.apply(null, rows.map((r) => r.skinChance))" in ui_src)
check('Z6 ui.js/main.js — 열쇠 구매 fxKeySpark(스파클)·data-currency·shop.buy 브리지 · 확률표 문구 동적(40~100%)', z6_ok)

# ============================================================
# 컨텍스트 A — 390×844 · dsf=3
# ============================================================
with sync_playwright() as p:
    br = P.launch(p)
    errsA = []
    ctxA, pg = new_page(br, 390, 844, BASE + '&onboard=0', errsA, dsf=3)
    pg.wait_for_timeout(1500)

    try:
        # ---------- A. 상점 풀스크린 + 3열×2줄 + 가격표 UI ----------
        pg.evaluate(SET_LEVEL20)
        pg.wait_for_timeout(900)
        cap(pg, os.path.join(OUT, 'v12892-shop-fullscreen-390.png'))
        sh = pg.evaluate(SHOP_JS)
        im_s = np.asarray(Image.open(os.path.join(OUT, 'v12892-shop-fullscreen-390.png')).convert('RGB')).astype(np.float32)
        Hs, Ws, _ = im_s.shape
        con_name = text_contrast(im_s, Ws, Hs, sh['nameBox'])
        con_key = text_contrast(im_s, Ws, Hs, sh['keyBox'])
        # 풀스크린: 오버레이·카드가 뷰포트와 같고 바깥 여백/테두리/라운드 0
        full_ok = (sh['ovRect'] == [0, 0, 390, 844] and sh['card'][0] <= 1 and sh['card'][1] <= 1 and sh['card'][2] >= 388 and sh['card'][3] >= 842
                   and sh['ovPad'] == ['0px', '0px', '0px', '0px'] and sh['cardRadius'] == '0px' and sh['cardBorder'] == '0px'
                   and sh['cardMargin'] in ('0px', '0px 0px', '0px 0px 0px') and sh['cardShadow'] == 'none'
                   and sh['cardSW'] <= sh['cardCW'] + 1 and sh['headPos'] == 'sticky' and sh['headTop'] == '0px' and sh['headRect'][0] == 0)
        check('A1 상점 풀스크린 390×844 — 오버레이 %s · 카드 %s(라운드 %s·테두리 %s·여백 %s·그림자 %s) · 헤더 sticky(top %s) · 가로넘침 %d/%d' % (
            sh['ovRect'], sh['card'], sh['cardRadius'], sh['cardBorder'], sh['cardMargin'], sh['cardShadow'], sh['headTop'], sh['cardSW'], sh['cardCW']),
            full_ok, {'ovPad': sh['ovPad'], 'head': sh['headRect'], 'cardSW': sh['cardSW'], 'cardCW': sh['cardCW']})

        grid_ok = (sh['cols'] == 3 and sh['rows'] == 2 and sh['n'] == 6 and sh['cellW'] >= 100 and sh['ovCells'] == 0 and len(sh['ovInner']) == 0
                   and sh['name']['fs'] >= 12.5 and int(sh['name']['fw']) >= 700 and sh['price']['fs'] >= 12.5 and int(sh['price']['fw']) >= 800
                   and sh['keyPrice'] is not None and sh['keyPrice']['fs'] >= 12.5 and (con_name or 0) >= 60 and (con_key or 0) >= 45)
        check('A2 오늘의 상점 3열×2줄 — %d열×%d줄 6칸(칸폭 %dpx) · 이름 %.1fpx/%s · 가격 %.1fpx/%s · 열쇠칸 이름 %.1fpx · 넘침 %d/%d · 글씨 대비 이름 %.0f · 열쇠가격 %.0f' % (
            sh['cols'], sh['rows'], sh['cellW'], sh['name']['fs'], sh['name']['fw'], sh['price']['fs'], sh['price']['fw'], (sh['keyName'] or {}).get('fs', 0) or 0, sh['ovCells'], len(sh['ovInner']), con_name or 0, con_key or 0),
            grid_ok, {'ovInner': sh['ovInner'][:4], 'cellW': sh['cellW'], 'keyName': (sh['keyName'] or {}).get('fs'), 'keyPrice': (sh['keyPrice'] or {}).get('fs')})

        shop_ok = (sh['ovShop'] == 0 and sh['kcsName']['fs'] >= 14.5 and int(sh['kcsName']['fw']) >= 800 and sh['kcsMeta']['fs'] >= 11 and sh['kcsBuy']['fs'] >= 13
                   and sh['kcsArt']['w'] >= 82 and all('스킨 등장 100%' in t for t in sh['shopTxt']) and len(sh['shopTxt']) == 3)
        check('A3 상위 3등급 상자 — 이름 %.1fpx · 등장확률 %.1fpx · 열쇠버튼 %.1fpx · 상자그림 %dpx · 넘침 %d · 카드문구 3장 모두 "스킨 등장 100%%"' % (
            sh['kcsName']['fs'], sh['kcsMeta']['fs'], sh['kcsBuy']['fs'], sh['kcsArt']['w'], sh['ovShop']),
            shop_ok, {'shopTxt': sh['shopTxt'], 'art': sh['kcsArt']})

        # UI 텍스트: 새 가격표
        cells = sh['cells']
        key_cells = [c for c in cells if c['cur'] == 'key']
        gold_parts = [c for c in cells if c['cur'] == 'coin' and ' part' in c['cls']]
        shard_cells = [c for c in cells if 'shards' in c['cls']]
        key_txt_ok = (len(key_cells) == 1 and ('🔑 15' in key_cells[0]['txt'] or '🔑 35' in key_cells[0]['txt'])
                      and len(gold_parts) == 1 and '🪙 500' in gold_parts[0]['txt'] and len(shard_cells) == 4
                      and any('🪙 350' in c['txt'] for c in shard_cells) and any('🪙 600' in c['txt'] for c in shard_cells))
        check('A4 오늘의 상점 가격표 UI — 열쇠칸 1개(%s) · 일반 파츠 1칸(🪙 500) · 스킬 조각 4칸(×2 350 / ×4 600)' % (key_cells[0]['txt'] if key_cells else '-'),
              key_txt_ok, {'cells': [c['txt'] for c in cells]})

        # sticky 헤더: 스크롤해도 상단 고정 + 닫기 버튼
        pg.evaluate("() => { const c=document.querySelector('#keychest .kc-card'); c.scrollTop = c.scrollHeight; }")
        pg.wait_for_timeout(350)
        stk = pg.evaluate("""() => { const h=document.querySelector('#keychest .kc-head').getBoundingClientRect(); const x=document.querySelector('#keychest .kc-close').getBoundingClientRect(); const c=document.querySelector('#keychest .kc-card'); return {top:Math.round(h.top), closeTop:Math.round(x.top), closeR:Math.round(x.right), scrollTop:Math.round(c.scrollTop), vis: !document.getElementById('keychest').classList.contains('hidden')}; }""")
        pg.evaluate("() => { const c=document.querySelector('#keychest .kc-card'); c.scrollTop = 0; }")
        pg.wait_for_timeout(250)
        check('A5 스크롤 최하단에서도 상단 헤더 고정 — 헤더 top %d · 닫기 버튼 top %d(right %d) · scrollTop %d' % (stk['top'], stk['closeTop'], stk['closeR'], stk['scrollTop']),
              stk['top'] == 0 and stk['closeTop'] >= 0 and stk['closeR'] <= 390 and stk['scrollTop'] > 100, stk)

        # ---------- B. 가격표·구매 로직 ----------
        # B1 오늘의 6칸 구조 + 며칠치 결정 시드
        days = pg.evaluate("""() => { const S=window.__SR; const out=[]; const t0=Date.now(); for (let k=0;k<40;k++) { const d=S.shop.offers(t0 + k*86400000); out.push(d); } return out; }""")
        bad = []
        eN = lN = 0
        for d in days:
            os_ = d['offers']
            if len(os_) != 6:
                bad.append(('len', d['date'], len(os_)))
                continue
            kc = [o for o in os_ if o.get('currency') == 'key']
            if len(kc) != 1:
                bad.append(('keyslot', d['date'], len(kc)))
                continue
            o = kc[0]
            if o.get('kind') != 'part' or o.get('rarity') not in ('e', 'l') or o['price'] != {'e': 15, 'l': 35}[o['rarity']]:
                bad.append(('keyprice', d['date'], o))
            if o['rarity'] == 'e':
                eN += 1
            else:
                lN += 1
            for q in os_:
                if q.get('currency') != 'key':
                    if q.get('kind') == 'part' and (q['price'] != 500 or q.get('rarity') != 'n'):
                        bad.append(('goldpart', d['date'], q))
                    if q.get('kind') == 'shards' and not ((q['n'] == 2 and q['price'] == 350) or (q['n'] == 4 and q['price'] == 600)):
                        bad.append(('shards', d['date'], q))
                    if q.get('kind') == 'part' and q.get('rarity') in ('e', 'l', 'h'):
                        bad.append(('goldrank', d['date'], q))
                if q.get('rarity') == 'h':
                    bad.append(('hidden', d['date'], q))
        det = (days[0]['offers'] == days[0]['offers'])
        check('B1 오늘의 상점 40일치 — 매일 6칸 · 열쇠칸 정확히 1개(에픽 15 / 전설 35) · 에픽 %d일·전설 %d일 · 일반 500G · 조각 350/600 · 히든 0 · 위반 %d' % (eN, lN, len(bad)),
              len(bad) == 0 and eN >= 8 and lN >= 8, {'bad': bad[:4], 'e': eN, 'l': lN, 'today': {'date': days[0]['date'], 'top': days[0].get('topGrade')}})

        # 같은 날 같은 결과(결정적)
        same_day = pg.evaluate("""() => { const S=window.__SR; const a=S.shop.offers(1798761600000); const b=S.shop.offers(1798761600000 + 3600000); return JSON.stringify(a.offers)===JSON.stringify(b.offers); }""")
        check('B2 같은 날짜(KST) 다른 시각 호출 → 같은 6칸(결정적 시드)', same_day is True, {'same': same_day})

        # B3 열쇠 부족(보유 5 < 필요 35/15) → 차단, 골드 많아도 불가
        ki = [i for i, c in enumerate(cells) if c['cur'] == 'key'][0]
        kprice = int(cells[ki]['price'])
        pg.evaluate("() => { const S=window.__SR; S.save.keys=5; S.save.coins=999999; S.ui.renderKeyChest(); }")
        pg.wait_for_timeout(200)
        r_ins = pg.evaluate("""(i) => { const S=window.__SR; const before=S.ui.keySparkState(); const b=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); b.click(); return {keys:S.save.keys, coins:S.save.coins, owned:S.pieces.owned().length, spark:S.ui.keySparkState(), before:before.total, toast:(document.getElementById('toast')||{}).textContent||'', txt:document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]').innerText.replace(/\\s+/g,' ').trim()}; }""", ki)
        check('B3 열쇠 부족(보유 5 < 필요 %d · 골드 999,999 보유) → 구매 차단 · 열쇠 5 유지 · 골드 변화 0 · 파츠 미지급 · 스파클 0 · 토스트 "%s"' % (kprice, r_ins['toast'][:26]),
              r_ins['keys'] == 5 and r_ins['coins'] == 999999 and r_ins['owned'] == 0 and r_ins['spark']['total'] == r_ins['before'] and '열쇠가 부족' in r_ins['toast'], r_ins)

        # B4 열쇠 구매 성공(keys 40 → 40-price, coins 불변, 파츠 획득, 스파클 발동, 지갑 숫자 감소)
        pg.evaluate("() => { const S=window.__SR; S.save.keys=40; S.save.coins=3000; S.ui.renderKeyChest(); }")
        pg.wait_for_timeout(250)
        before_offers = pg.evaluate("() => window.__SR.shop.offers().offers.map((o) => o.pieceId || (o.skillId + ':' + o.n))")
        r_buy = pg.evaluate("""(i) => { const S=window.__SR; const b=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); const cell=b.closest('.kcd-cell'); const r=b.click(); const sp=S.ui.keySparkState(); const el=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); return {ret:typeof r, keys:S.save.keys, coins:S.save.coins, owned:S.pieces.owned().length, spark:sp, aliveNow: document.querySelectorAll('#coin-fly .cf-spark').length, ktext:document.getElementById('kc-keys').textContent, cls:el.className, txt:el.innerText.replace(/\\s+/g,' ').trim(), toast:(document.getElementById('toast')||{}).textContent||''}; }""", ki)
        after_offers = pg.evaluate("() => window.__SR.shop.offers().offers.map((o) => o.pieceId || (o.skillId + ':' + o.n))")
        check('B4 열쇠로 %s 파츠 확정 구매 — 🔑 40→%d · 🪙 3000 유지 · 파츠 보유 %d · 스파클 %d개(누적 %d · 40→%d) · 지갑 🔑 "%s" · 칸 "보유 중/owned" · 6칸 구성 고정 %s' % (
            cells[ki]['txt'][:14], r_buy['keys'], r_buy['owned'], r_buy['spark']['lastN'], r_buy['spark']['total'], r_buy['spark']['keysTo'], r_buy['ktext'], before_offers == after_offers),
            r_buy['keys'] == 40 - kprice and r_buy['coins'] == 3000 and r_buy['owned'] == 1 and r_buy['spark']['lastN'] >= 10 and r_buy['spark']['done'] == 1
            and r_buy['spark']['keysFrom'] == 40 and r_buy['spark']['keysTo'] == 40 - kprice and r_buy['aliveNow'] >= 10 and r_buy['ktext'] == str(40 - kprice)
            and 'owned' in r_buy['cls'] and 'cur-key' in r_buy['cls'] and before_offers == after_offers and '확정 획득' in r_buy['toast'], r_buy)

        # B5 이미 보유한 열쇠 파츠 재클릭 → 차단(열쇠 불변)
        r_own = pg.evaluate("""(i) => { const S=window.__SR; const b=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); const before=S.ui.keySparkState().total; b.click(); return {keys:S.save.keys, coins:S.save.coins, owned:S.pieces.owned().length, sparkDelta: S.ui.keySparkState().total-before, toast:(document.getElementById('toast')||{}).textContent||''}; }""", ki)
        check('B5 보유 중인 열쇠 파츠 다시 탭 → 중복 차단 · 열쇠 %d 유지 · 스파클 +%d · 토스트 "%s"' % (r_own['keys'], r_own['sparkDelta'], r_own['toast'][:20]),
              r_own['keys'] == 40 - kprice and r_own['owned'] == 1 and r_own['sparkDelta'] == 0 and '이미 보유' in r_own['toast'], r_own)

        # B6 골드 부족(보유 100 < 500) → 차단
        gi = [i for i, c in enumerate(cells) if c['cur'] == 'coin' and ' part' in c['cls']][0]
        pg.evaluate("() => { const S=window.__SR; S.save.coins=100; S.save.keys=50; S.ui.renderKeyChest(); }")
        pg.wait_for_timeout(200)
        r_gpoor = pg.evaluate("""(i) => { const S=window.__SR; const b=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); b.click(); return {coins:S.save.coins, keys:S.save.keys, owned:S.pieces.owned().length, toast:(document.getElementById('toast')||{}).textContent||''}; }""", gi)
        check('B6 골드 부족(🪙 100 < 500 · 🔑 50 보유) → 골드 파츠 차단 · 골드 100·열쇠 50 유지 · 열쇠로 못 삼 · 토스트 "%s"' % r_gpoor['toast'][:22],
              r_gpoor['coins'] == 100 and r_gpoor['keys'] == 50 and r_gpoor['owned'] == 1 and '골드가 부족' in r_gpoor['toast'], r_gpoor)

        # B7 일반 파츠 500G 구매 성공
        pg.evaluate("() => { const S=window.__SR; S.save.coins=3000; S.ui.renderKeyChest(); }")
        pg.wait_for_timeout(200)
        r_gbuy = pg.evaluate("""(i) => { const S=window.__SR; const k0=S.save.keys; const before=S.ui.keySparkState().total; const b=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); b.click(); const el=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); return {coins:S.save.coins, keys:S.save.keys, k0, owned:S.pieces.owned().length, ctext:document.getElementById('kc-coins').textContent, sparkDelta: S.ui.keySparkState().total-before, cls: el.className}; }""", gi)
        check('B7 일반(n) 파츠 500G 구매 — 🪙 3000→%d · 🔑 %d 유지 · 파츠 보유 %d · 지갑 🪙 "%s" · 칸 owned · 열쇠 스파클 +%d' % (r_gbuy['coins'], r_gbuy['keys'], r_gbuy['owned'], r_gbuy['ctext'], r_gbuy['sparkDelta']),
              r_gbuy['coins'] == 2500 and r_gbuy['keys'] == r_gbuy['k0'] and r_gbuy['owned'] == 2 and r_gbuy['ctext'] == '2,500' and 'owned' in r_gbuy['cls'] and r_gbuy['sparkDelta'] == 0, r_gbuy)

        # B8 스킬 조각 ×2 350G / ×4 600G 구매
        s2 = [i for i, c in enumerate(cells) if 'shards' in c['cls'] and c['price'] == '350'][0]
        s4 = [i for i, c in enumerate(cells) if 'shards' in c['cls'] and c['price'] == '600'][0]
        pg.evaluate("() => { const S=window.__SR; S.save.coins=1000; S.save.keys=0; S.ui.renderKeyChest(); }")
        pg.wait_for_timeout(200)
        r_s2 = pg.evaluate("""(i) => { const S=window.__SR; const st0=JSON.parse(JSON.stringify(S.save.skills.shards)); const b=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); b.click(); const st1=S.save.skills.shards; const dif={}; Object.keys(st1).forEach(k=>{ const d=(st1[k]||0)-(st0[k]||0); if(d) dif[k]=d; }); return {coins:S.save.coins, keys:S.save.keys, dif}; }""", s2)
        r_s4 = pg.evaluate("""(i) => { const S=window.__SR; const st0=JSON.parse(JSON.stringify(S.save.skills.shards)); const b=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); b.click(); const st1=S.save.skills.shards; const dif={}; Object.keys(st1).forEach(k=>{ const d=(st1[k]||0)-(st0[k]||0); if(d) dif[k]=d; }); return {coins:S.save.coins, keys:S.save.keys, dif}; }""", s4)
        check('B8 스킬 조각 팩 — ×2 350G(🪙 1000→%d · 조각 +%s) · ×4 600G(🪙 %d→%d · 조각 +%s) · 열쇠 0 유지' % (
            r_s2['coins'], r_s2['dif'], r_s2['coins'], r_s4['coins'], r_s4['dif']),
              r_s2['coins'] == 650 and list(r_s2['dif'].values()) == [2] and r_s4['coins'] == 50 and list(r_s4['dif'].values()) == [4] and r_s2['keys'] == 0 and r_s4['keys'] == 0,
              {'s2': r_s2, 's4': r_s4})

        # B9 스킬 조각 ×4 골드 부족(🪙 50 < 600) → 차단
        r_s4p = pg.evaluate("""(i) => { const S=window.__SR; const b=document.querySelector('#kc-daily-grid [data-daily-buy="'+i+'"]'); b.click(); return {coins:S.save.coins, toast:(document.getElementById('toast')||{}).textContent||''}; }""", s4)
        # 그 사이 s2/s4 둘 다 같은 스킬일 수 있음 → 부족 체크는 coins 50 < 600 이면 항상
        check('B9 스킬 조각 ×4 골드 부족(🪙 50 < 600) → 차단 · 골드 50 유지 · 토스트 "%s"' % r_s4p['toast'][:24],
              r_s4p['coins'] == 50 and '골드가 부족' in r_s4p['toast'], r_s4p)

        # B10 닫기 버튼
        pg.evaluate("() => { document.querySelector('#keychest .kc-close').click(); }")
        pg.wait_for_timeout(250)
        closed = pg.evaluate("() => document.getElementById('keychest').classList.contains('hidden')")
        check('B10 상점 닫기 버튼 → #keychest hidden', closed is True, {'closed': closed})
    except Exception:
        traceback.print_exc()
        check('A/B 상점 풀스크린·가격표 검증 예외', False, traceback.format_exc()[-400:])

    try:
        # ---------- D. 상자 확률(skinChance) · 확률표 UI · 100% 확정 ----------
        odds = pg.evaluate("""() => { const S=window.__SR; return { types: S.chests.types().map((t)=>({id:t.id, skinChance:t.skinChance})), table: S.chests.odds().map((r)=>({grade:r.grade, pct:r.pct, skin:r.skin.map((s)=>s.key+':'+s.pct)})) }; }""")
        tm = {t['id']: t['skinChance'] for t in odds['types']}
        tbl = odds['table']
        check('D1 CHEST_TYPES skinChance 런타임 — 일반 40 · 레어 60 · 에픽 80 · 마스터/선수/레전드 100%% (실측 %s)' % tm,
              tm == {'wood': 0.4, 'rare': 0.6, 'epic': 0.8, 'master': 1, 'pro': 1, 'legend': 1}, {'types': tm})

        # 등급별 비율표(CHEST_GRADE_SKIN_PCT) 그대로 유지 — 일반 등급 75/25, 3등급 a25/r55/e20
        grade_ok = len(tbl) == 6 and tbl[0]['skin'] == ['n:75', 'a:25'] and tbl[2]['skin'] == ['a:25', 'r:55', 'e:20']
        check('D2 등급별 스킨 비율표(CHEST_GRADE_SKIN_PCT) 유지 — 1등급 %s · 3등급 %s' % (tbl[0]['skin'], tbl[2]['skin']), grade_ok, {'t3': tbl[2]['skin']})

        # 100% 확정: rng 0.999999 → master/pro/legend 는 절대 none 아님 · 일반/레어/에픽은 확률대로
        roll = pg.evaluate("""() => { const S=window.__SR; const hi = () => 0.999999; const out = {}; for (const t of ['wood','rare','epic','master','pro','legend']) { const r = S.chests.rollSkin(t, hi); out[t] = { kind: r.kind, chance: r.chance }; } let s=12345; const rng = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; const N = 4000; const none = {}; for (const t of ['wood','rare','epic','master','pro','legend']) { let c = 0; for (let i=0;i<N;i++) { S.save.skins.pieces = []; const r = S.chests.rollSkin(t, rng); if (r.kind === 'none') c++; } none[t] = +(c/N).toFixed(3); } return { out, none }; }""")
        nn = roll['none']
        emp_ok = (nn['master'] == 0 and nn['pro'] == 0 and nn['legend'] == 0 and 0.56 <= nn['wood'] <= 0.64 and 0.36 <= nn['rare'] <= 0.44 and 0.16 <= nn['epic'] <= 0.24)
        rr_ok = all(roll['out'][t]['kind'] != 'none' for t in ['master', 'pro', 'legend']) and roll['out']['wood']['kind'] == 'none' and roll['out']['rare']['kind'] == 'none' and roll['out']['epic']['kind'] == 'none'
        check('D3 스킨(파츠) 등장 확률 실측 4000회 — 미등장률 일반 %.1f%% · 레어 %.1f%% · 에픽 %.1f%% · 마스터/선수/레전드 %.0f/%.0f/%.0f%% (100%% 확정) · rng 0.9999에서 세 상자 모두 등장' % (
            nn['wood'] * 100, nn['rare'] * 100, nn['epic'] * 100, nn['master'] * 100, nn['pro'] * 100, nn['legend'] * 100), emp_ok and rr_ok, {'none': nn, 'hi': roll['out']})

        # 확률 보기 모달 · 설정 확률표 문구 자동 반영
        pg.evaluate("() => { window.__SR.ui.openKeyChest(); }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { const b=document.getElementById('kc-odds-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(350)
        odds_ui = pg.evaluate("""() => { const rows=[...document.querySelectorAll('#odds-body .od-row')]; return rows.map((r)=>({id:r.dataset.chest, chance:(r.querySelector('.od-chance')||{}).textContent||'', foot:(r.querySelector('.od-foot span')||{}).textContent||''})); }""")
        om2 = {r['id']: r['chance'] for r in odds_ui}
        foot = {r['id']: r['foot'] for r in odds_ui}
        pg.evaluate("() => { window.__SR.ui.closeOddsSheet(); }")
        pg.wait_for_timeout(150)
        check('D4 상점 확률 보기 모달 — %s · 100%% 상자 문구 "%s" / "%s"' % (om2, foot.get('master', '')[:14], foot.get('wood', '')[:16]),
              om2.get('wood') == '스킨 40%' and om2.get('rare') == '스킨 60%' and om2.get('epic') == '스킨 80%' and om2.get('master') == '스킨 100%' and om2.get('pro') == '스킨 100%' and om2.get('legend') == '스킨 100%'
              and '100% 확정' in foot.get('master', '') and '미등장 60%' in foot.get('wood', ''), {'om': om2, 'foot': foot})

        sp2 = pg.evaluate("""() => { const S=window.__SR; S.ui.openSetup(); let out=null; try { const tabs=[...document.querySelectorAll('#setup [data-tab], #setup .seg-btn, #setup button')].filter((b)=>/확률/.test(b.textContent||'')); if (tabs[0]) tabs[0].click(); out = document.getElementById('kc-odds') ? [...document.querySelectorAll('#kc-odds tr[data-chest] .ko-pct')].map((e)=>e.textContent) : null; if (!out) { const html=S.ui._oddsHtml ? S.ui._oddsHtml() : ''; const dd=document.createElement('div'); dd.innerHTML=html; out=[...dd.querySelectorAll('tr[data-chest] .ko-pct')].map((e)=>e.textContent); window.__oddsHead=(dd.querySelector('.ko-head span')||{}).textContent; } } catch(e) { out='ERR:'+e.message; } S.ui.closeSetup(); return {pcts: out, head: window.__oddsHead||null}; }""")
        check('D5 설정 › 상자 확률표 자동 반영 — 스킨 확률 %s · 머리말 "%s"' % (sp2['pcts'], sp2['head']),
              sp2['pcts'] == ['40%', '60%', '80%', '100%', '100%', '100%'] and sp2['head'] == '상자 6종 · 스킨 등장 40~100%', sp2)
        pg.evaluate("() => { const S=window.__SR; S.ui.closeOddsSheet(); try { S.ui.closeSetup(); } catch (e) {} S.ui.closeKeyChest && S.ui.closeKeyChest(); }")
        pg.wait_for_timeout(200)
        left = pg.evaluate("() => [...document.querySelectorAll('.overlay')].filter((o)=>!o.classList.contains('hidden')).map((o)=>o.id)")
        check('D6 확률 모달·설정·상점 닫기 → 열린 오버레이 0 (%s)' % left, len(left) == 0, {'left': left})
    except Exception:
        traceback.print_exc()
        check('D 상자 확률 검증 예외', False, traceback.format_exc()[-400:])

    try:
        # ---------- C. 보스 등장 배너 "BOSS 등장!" 고딕 폰트 ----------
        pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.adaptive.pause(); S.setTrophy(300); S.setUnlockedLeague(0); S.save.keys=0; S.ui.refreshMenu(); S.boss.start(); }""")
        pg.wait_for_timeout(300)
        pg.evaluate("""() => { const S=window.__SR; const st=S.boss.state(); if (st.def) S.ui.showBossIntro(st.def, st.slot|0); S.G.pause = true; S.G.bossIntro = { boss: st.def, slot: st.slot|0, final: !!st.final, t0: performance.now() + 60000 }; const ov=document.getElementById('boss-intro'); window.__biAnims=[]; try { ov.getAnimations({subtree:true}).forEach((a)=>{ try { a.currentTime=430; a.pause(); window.__biAnims.push(a); } catch(e){} }); } catch(e){} }""")
        pg.wait_for_timeout(120)
        cover = pg.evaluate("""() => { const ov=document.getElementById('boss-intro'); const r=document.querySelector('.bi-title').getBoundingClientRect(); const om=document.getElementById('odds-modal'); return { overlays: [...document.querySelectorAll('.overlay')].filter((o)=>!o.classList.contains('hidden')).map((o)=>o.id), introVis: !ov.classList.contains('hidden') && getComputedStyle(ov).display !== 'none', oddsHidden: !om || om.classList.contains('hidden'), titleRect: [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)] }; }""")
        cap(pg, os.path.join(OUT, 'v12892-boss-intro-font-390.png'))
        cdp = ctxA.new_cdp_session(pg)
        cdp.send('DOM.enable'); cdp.send('CSS.enable')
        doc = cdp.send('DOM.getDocument', {'depth': -1})
        node = cdp.send('DOM.querySelector', {'nodeId': doc['root']['nodeId'], 'selector': '.bi-title'})
        pf = cdp.send('CSS.getPlatformFontsForNode', {'nodeId': node['nodeId']})
        fonts = pf.get('fonts', [])
        fdet = pg.evaluate("""() => { const c=document.querySelector('.bi-title'); const cs=getComputedStyle(c); const k=document.querySelector('.bi-kicker'); const n=document.querySelector('#bi-name'); const ov=document.getElementById('boss-intro'); return {ff:cs.fontFamily, fw:cs.fontWeight, fs:cs.fontSize, txt:c.textContent, kff:getComputedStyle(k).fontFamily, nff:getComputedStyle(n).fontFamily, vis: window.__SR.ui.bossIntroState().visible, check: document.fonts.check('900 47px CSBossGothic'), loaded: [...document.fonts].filter((f)=>f.family.indexOf('CSBossGothic')>=0).map((f)=>({status:f.status, w:f.weight})), text: ov.innerText.replace(/\\s+/g,' ').trim().slice(0,60)}; }""")
        custom = [f for f in fonts if f.get('isCustomFont')]
        korean_glyphs = sum(f.get('glyphCount', 0) for f in custom)
        check('C1 보스 등장 배너 — .bi-title "BOSS 등장!" 글꼴 CSBossGothic(임베드 폰트 · 한글 글리프 %d개 · fonts.check %s · loaded %s)' % (korean_glyphs, fdet['check'], fdet['loaded']),
              'CSBossGothic' in fdet['ff'] and 'CSBossGothic' in fdet['kff'] and 'CSBossGothic' in fdet['nff'] and int(fdet['fw']) == 900
              and fdet['txt'] == 'BOSS 등장!' and fdet['vis'] is True and fdet['check'] is True and len(custom) >= 1 and korean_glyphs >= 8 and cover['overlays'] == [] and cover['introVis'] is True and cover['oddsHidden'] is True and cover['titleRect'][0] >= 0 and cover['titleRect'][1] >= 0 and cover['titleRect'][2] <= 390 and cover['titleRect'][3] <= 844
              and any(f['status'] == 'loaded' for f in fdet['loaded']),
              {'fonts': fonts, 'ff': fdet['ff'][:40], 'loaded': fdet['loaded'], 'txt': fdet['txt'], 'cover': cover})
        # 캡처 픽셀: 제목 영역에 밝은 크림색 글씨가 충분히 밝고 대비가 큼(픽셀 폰트가 아니라도 읽힘 확인용 대비)
        im_b = np.asarray(Image.open(os.path.join(OUT, 'v12892-boss-intro-font-390.png')).convert('RGB')).astype(np.float32)
        Hb, Wb, _ = im_b.shape
        tb = pg.evaluate("""() => { const r=document.querySelector('.bi-title').getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom)}; }""")
        con_t = text_contrast(im_b, Wb, Hb, tb)
        check('C2 보스 제목 영역 픽셀 대비 %.0f (밝은 크림 글씨 · 어두운 붉은 배경)' % (con_t or 0), (con_t or 0) >= 90, {'box': tb, 'contrast': con_t})
        pg.evaluate("() => { const S=window.__SR; try { (window.__biAnims||[]).forEach((a)=>{ try{a.cancel();}catch(e){} }); } catch(e){} S.ui.showBossIntro(null); S.G.bossIntro=null; S.G.pause=false; S.boss.skipIntro(); S.tick(1/60); S.toMenu(); }")
        pg.wait_for_timeout(200)
    except Exception:
        traceback.print_exc()
        check('C 보스 배너 폰트 검증 예외', False, traceback.format_exc()[-400:])

    check('C3 A 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsA)), len(ERG(errsA)) == 0, ERG(errsA)[:4])
    ctxA.close()

    # ============================================================
    # 컨텍스트 S — 320×568 상점 풀스크린 · 3열×2줄 · 넘침 0
    # ============================================================
    try:
        errsS = []
        ctxS, pgS = new_page(br, 320, 568, BASE + '&onboard=0', errsS, dsf=2)
        pgS.wait_for_timeout(1400)
        pgS.evaluate(SET_LEVEL20)
        pgS.wait_for_timeout(800)
        cap(pgS, os.path.join(OUT, 'v12892-shop-fullscreen-320.png'))
        s320 = pgS.evaluate(SHOP_JS)
        s320_ok = (s320['ovRect'] == [0, 0, 320, 568] and s320['card'][0] <= 1 and s320['card'][1] <= 1 and s320['card'][2] >= 318 and s320['card'][3] >= 566
                   and s320['cardRadius'] == '0px' and s320['cardBorder'] == '0px' and s320['cardSW'] <= s320['cardCW'] + 1
                   and s320['cols'] == 3 and s320['rows'] == 2 and s320['n'] == 6 and s320['ovCells'] == 0 and len(s320['ovInner']) == 0 and s320['ovShop'] == 0
                   and s320['name']['fs'] >= 12 and int(s320['name']['fw']) >= 700 and s320['price']['fs'] >= 12 and int(s320['price']['fw']) >= 800
                   and s320['keyPrice'] is not None and s320['keyPrice']['fs'] >= 12)
        check('S1 상점 320×568 풀스크린 — 카드 %s · 3열×2줄 %d칸(칸폭 %dpx) · 이름 %.1fpx/%s · 가격 %.1fpx/%s · 넘침 %d/%d/%d' % (
            s320['card'], s320['n'], s320['cellW'], s320['name']['fs'], s320['name']['fw'], s320['price']['fs'], s320['price']['fw'], s320['ovCells'], len(s320['ovInner']), s320['ovShop']),
            s320_ok, {'ovInner': s320['ovInner'][:4], 'kcsName': s320['kcsName']['fs'], 'kcsMeta': s320['kcsMeta']['fs'], 'keyPrice': (s320['keyPrice'] or {}).get('fs')})
        check('S2 320 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsS)), len(ERG(errsS)) == 0, ERG(errsS)[:4])
        ctxS.close()
    except Exception:
        traceback.print_exc()
        check('S 320 상점 검증 예외', False, traceback.format_exc()[-300:])

    br.close()

# ============================================================
# 캡처 파일 · 최종
# ============================================================
caps = ['v12892-shop-fullscreen-390.png', 'v12892-shop-fullscreen-320.png', 'v12892-boss-intro-font-390.png']
sz = {c: (os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0) for c in caps}
check('Z7 필수 캡처 3장 ≥ 8KB', all(v >= 8000 for v in sz.values()), sz)

server.shutdown()
ok_n = len([r for r in res if r['ok']])
summary = {'ver': '1.28.92', 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
json.dump(summary, open(os.path.join(OUT, 'verify-v12892.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (ok_n, len(res), fails), flush=True)
