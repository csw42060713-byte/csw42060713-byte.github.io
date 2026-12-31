# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.89 — 🛒 상점 풀 리디자인(배너·획득 방법·상위 3등급 상자 발광·별가루·오늘의 상점 HOT·내 상자 4칸) + #chestopen 등급별 발광 후광/별가루 + 상점 밝기 업 검증·캡처."""
import http.server
import json
import os
import socketserver
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
PORT = 9599
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch89'
SRC_BANNER = '/workspace/downloads/shop-banner-ref-v12889.png'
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
BASE = 'http://127.0.0.1:%d/?v89=%d' % (PORT, int(time.time()))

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
            pg.screenshot(path=path, timeout=25000)
            return True
        except Exception as e:
            print('shot retry', k, str(e)[:60], flush=True)
            pg.wait_for_timeout(300)
    return False


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(rgb):
    r, g, b = rgb[:3]
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def region_contrast(arr, box):
    """box=(l,t,r,b) 픽셀 영역에서 글자(가장 밝은 0.8%) vs 배경(어두운 25%) 실측 대비."""
    l, t, r, b = box
    reg = arr[max(0, int(t)):int(b), max(0, int(l)):int(r)].astype(np.float32)
    flat = reg.reshape(-1, 3)
    L = 0.2126 * reg[..., 0] + 0.7152 * reg[..., 1] + 0.0722 * reg[..., 2]
    fg = flat[L.ravel() >= np.percentile(L, 99.2)].mean(axis=0)
    bg = flat[L.ravel() <= np.percentile(L, 25)].mean(axis=0)
    la, lb = lum(fg), lum(bg)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05), [int(x) for x in fg], [int(x) for x in bg]


def new_page(br, w, h, url, errs):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=60000)
    return ctx, pg


SET_STATE = """() => { const S = window.__SR; S.save.keys = 6; S.save.coins = 3000; S.save.profile.level = 1;
  S.save.record.wins = 8; S.save.profile.streak = 22; S.attendance.setDays(2);
  S.save.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, { type: 'rare', state: 'unlocking', endsAt: Date.now() + 300000 }, null, null];
  S.ui._updateTopBar(); S.ui.refreshMenu(); S.ui.renderChests(); return true; }"""

MEASURE_LOBBY = """() => {
  const R = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom), w: Math.round(b.width), h: Math.round(b.height) }; };
  const q = (s) => document.querySelector(s);
  const t = q('#lc-tactic'), a = q('#lc-attend'), s = q('#lc-streak'), logo = q('#lobby-logo'), cta = q('#start-btn');
  const ch = [...document.querySelectorAll('#chest-row .chest-slot')];
  return {
    tactic: { R: R(t), txt: t ? t.textContent.replace(/\\s+/g, ' ').trim() : '', ico: !!(t && t.querySelector('.lc-ico svg')) },
    attend: { R: R(a), txt: a ? a.textContent.replace(/\\s+/g, ' ').trim() : '', ico: !!(a && a.querySelector('.lc-ico svg')) },
    streak: { R: R(s), txt: s ? s.textContent.replace(/\\s+/g, ' ').trim() : '', ico: !!(s && s.querySelector('.lc-ico svg')) },
    logo: { R: R(logo), text: logo ? [...logo.querySelectorAll('text')].map((x) => x.textContent).join(' ') : '', shuttle: !!(logo && logo.querySelector('use')), svg: !!(logo && logo.querySelector('svg.ll-svg')) },
    cta: { R: R(cta), main: q('#start-main') ? q('#start-main').textContent : '', shuttleSvg: !!(q('#start-btn .cta-shuttle') && q('#start-btn .cta-shuttle').querySelector('svg use')), chevSvg: !!(q('#start-btn .cta-chev') && q('#start-btn .cta-chev').querySelector('svg path')), bg: cta ? getComputedStyle(cta).backgroundImage.slice(0, 60) : '' },
    dock: [...document.querySelectorAll('#menu .m-dock .m-tab b')].map((x) => x.textContent),
    chestRow: { n: ch.length, filled: ch.filter((c) => c.classList.contains('filled')).length },
    foot: (q('#menu .m-foot') || {}).textContent || '',
    doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
  };
}"""

MEASURE_SHOP = """() => {
  const R = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom), w: Math.round(b.width), h: Math.round(b.height), cx: Math.round(b.left + b.width / 2) }; };
  const q = (s) => document.querySelector(s);
  const card = q('#keychest > .kc-card');
  const im = q('#kc-banner-img');
  const cs = (el, p) => el ? getComputedStyle(el)[p] : '';
  const chests = [...document.querySelectorAll('#kc-shop-chests .kcc-shop')];
  return {
    open: !q('#keychest').classList.contains('hidden'),
    doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
    card: R(card), cardBg: cs(card, 'backgroundImage').slice(0, 160), cardBorder: cs(card, 'borderTopColor'),
    h2: { txt: (q('#keychest .kc-head h2') || {}).textContent || '', R: R(q('#keychest .kc-head h2')), color: cs(q('#keychest .kc-head h2'), 'color') },
    kicker: (q('#keychest .kc-kicker') || {}).textContent || '',
    banner: { R: R(q('#kc-banner')), imgR: R(im), src: im ? im.getAttribute('src') : '', complete: im ? im.complete : false, nat: im ? [im.naturalWidth, im.naturalHeight] : null, fit: im ? cs(im, 'objectFit') : '', border: cs(q('#kc-banner'), 'borderTopColor') },
    wallet: { R: R(q('#keychest .kc-wallet')), keys: (q('#kc-keys') || {}).textContent, coins: (q('#kc-coins') || {}).textContent, wR: [...document.querySelectorAll('#keychest .kc-w')].map(R), guideR: R(q('#kc-guide-btn')), guideTxt: (q('#kc-guide-btn') || {}).textContent || '', guideBg: cs(q('#kc-guide-btn'), 'backgroundImage').slice(0, 80) },
    heads: [...document.querySelectorAll('#keychest .kc-sec-head b')].map((x) => x.textContent),
    secTitleR: R(q('#keychest .kc-shop-top .kc-sec-title b')), secSmall: (q('#keychest .kc-shop-top .kc-sec-title small') || {}).textContent || '',
    oddsBtn: { R: R(q('#kc-odds-btn')), txt: (q('#kc-odds-btn') || {}).textContent || '' },
    cd: { txt: (q('#kc-daily-cd') || {}).textContent || '', R: R(q('#kc-daily-cd')), bg: cs(q('#kc-daily-cd'), 'backgroundImage').slice(0, 70) },
    date: (q('#kc-daily-date') || {}).textContent || '',
    chests: chests.map((c) => ({
      id: c.dataset.shopChest, R: R(c), poor: c.classList.contains('poor'),
      grade: c.querySelector('.kcs-grade').textContent, gradeR: R(c.querySelector('.kcs-grade')), crown: !!c.querySelector('.kcs-crown'),
      name: c.querySelector('.kcs-name').textContent, meta: c.querySelector('.kcs-meta').textContent,
      buy: c.querySelector('.kcs-buy').textContent, buyCls: c.querySelector('.kcs-buy').className, buyR: R(c.querySelector('.kcs-buy')),
      have: c.querySelector('.kcs-have').textContent,
      border: cs(c, 'borderTopColor'), bg: cs(c, 'backgroundImage').slice(0, 110), anim: cs(c, 'animationName'), shadow: cs(c, 'boxShadow').slice(0, 80),
      halo: { anim: cs(c.querySelector('.kcs-halo'), 'animationName'), dur: cs(c.querySelector('.kcs-halo'), 'animationDuration'), bg: cs(c.querySelector('.kcs-halo'), 'backgroundImage').slice(0, 150), opacity: cs(c.querySelector('.kcs-halo'), 'opacity') },
      stars: { n: c.querySelectorAll('.kcs-stars i').length, anim: cs(c.querySelector('.kcs-stars i'), 'animationName'), clip: cs(c.querySelector('.kcs-stars i'), 'clipPath').slice(0, 24) },
    })),
    daily: [...document.querySelectorAll('#kc-daily-grid .kcd-cell')].map((c) => ({
      i: c.dataset.dailyBuy, cls: c.className, R: R(c), hot: !!c.querySelector('.kcd-hot'), hotTxt: c.querySelector('.kcd-hot') ? c.querySelector('.kcd-hot').textContent : '',
      hotBg: c.querySelector('.kcd-hot') ? cs(c.querySelector('.kcd-hot'), 'backgroundImage').slice(0, 60) : '',
      grade: c.querySelector('.kcd-grade').textContent, name: c.querySelector('.kcd-name').textContent, price: c.querySelector('.kcd-price').textContent,
      priceBg: cs(c.querySelector('.kcd-price'), 'backgroundImage').slice(0, 70), border: cs(c, 'borderTopColor'), bg: cs(c, 'backgroundImage').slice(0, 80),
    })),
    mine: [...document.querySelectorAll('#kc-chests .kc-chest')].map((c) => ({
      R: R(c), st: c.dataset.kcState, name: (c.querySelector('.kcc-name') || {}).textContent || '', state: (c.querySelector('.kcc-state') || {}).textContent || '',
      key: c.querySelector('.kcc-key') ? c.querySelector('.kcc-key').textContent : null, keyCls: c.querySelector('.kcc-key') ? c.querySelector('.kcc-key').className : '',
      keyBg: c.querySelector('.kcc-key') ? cs(c.querySelector('.kcc-key'), 'backgroundImage').slice(0, 70) : '', bar: !!c.querySelector('.kcc-bar'), box: !!c.querySelector('.kcc-box'),
      border: cs(c, 'borderTopColor'), bg: cs(c, 'backgroundImage').slice(0, 80),
    })),
    buttons: [...document.querySelectorAll('#keychest button')].map((b) => b.textContent.replace(/\\s+/g, ' ').trim()),
    adNodes: document.querySelectorAll('#keychest [data-ad], #keychest [data-ad-refresh], #keychest .kc-ad, #keychest #kc-buy, #shop-guide [data-ad], #shop-guide .kc-ad').length,
  };
}"""

with sync_playwright() as p:
    br = P.launch(p)

    # ============================================================
    # 컨텍스트 A — 390×844
    # ============================================================
    errsA = []
    ctx, pg = new_page(br, 390, 844, BASE + '&onboard=0', errsA)
    pg.wait_for_timeout(1500)
    pg.evaluate(SET_STATE)
    pg.wait_for_timeout(450)
    lob = pg.evaluate(MEASURE_LOBBY)

    # ── 상점 열기 + 390 캡처 ──
    pg.click('#chest-tab')
    pg.wait_for_timeout(650)
    shop390 = os.path.join(OUT, 'v12889-shop-390.png')
    cap(pg, shop390)
    m = pg.evaluate(MEASURE_SHOP)

    # S1 배너 (원본 참조 사진에서 잘라 둔 shop-banner-ref.png → webp 그대로)
    bn = m['banner']
    arr390 = np.asarray(Image.open(shop390).convert('RGB')).astype(np.float32)
    try:
        src_im = Image.open(SRC_BANNER).convert('RGB')
        webp_path = os.path.join(DIR, 'assets/shop-banner-ref.webp')
        web_im = Image.open(webp_path).convert('RGB')
        same_size = web_im.size == src_im.size == (885, 193)
        diff = np.abs(np.asarray(web_im).astype(np.float32) - np.asarray(src_im).astype(np.float32)).mean()
        webp_kb = round(os.path.getsize(webp_path) / 1024, 1)
    except Exception as e:
        same_size, diff, webp_kb = False, 999, 0
    card_inner_w = m['card']['w'] - 2 * 13 - 4
    ok_s1 = (bn['complete'] and bn['nat'] == [885, 193] and bn['src'] == 'assets/shop-banner-ref.webp'
             and same_size and diff < 8
             and abs(bn['imgR']['w'] - card_inner_w) <= 8 and abs(bn['imgR']['h'] / bn['imgR']['w'] - 193 / 885) < 0.02
             and 'rgb(212, 248, 255)' in bn['border'])
    check('S1 상점 맨 위 배너(390) — assets/shop-banner-ref.webp 로드 %s · 원본 %s · 렌더 %dx%d (카드 안쪽 폭 %d에 꽉 참) · 원본 PNG(885×193)와 픽셀 평균차 %.2f(WebP %skB) · 밝은 시안 테두리 %s' % (
        bn['complete'], bn['nat'], bn['imgR']['w'], bn['imgR']['h'], card_inner_w, diff, webp_kb, bn['border']),
          ok_s1, {'banner': bn, 'diff': round(float(diff), 2), 'webp_kb': webp_kb, 'src': bn['src']})

    # S2 지갑 바 (보유 열쇠 · 골드 · 획득 방법 ›)
    wl = m['wallet']
    ok_s2 = (wl['keys'] == '6' and wl['coins'] == '3,000' and wl['guideTxt'] == '획득 방법 ›'
             and wl['R']['h'] <= 46 and all(x and x['h'] <= 44 for x in wl['wR'])
             and wl['wR'][0]['l'] < wl['wR'][1]['l'] < wl['guideR']['l']
             and abs(wl['guideR']['r'] - m['card']['r'] + 13) <= 4
             and 'gradient' in wl['guideBg'])
    check('S2 배너 아래 지갑 바(390) — "보유 열쇠 %s" · "골드 %s" · 우측 하늘색 글로우 "획득 방법 ›"(%s · x%d..%d, 카드 우측 정렬 · 그라데이션 %s) · 바 높이 %d' % (
        wl['keys'], wl['coins'], wl['guideTxt'], wl['guideR']['l'], wl['guideR']['r'], 'gradient' in wl['guideBg'], wl['R']['h']),
          ok_s2, {'wallet': wl})

    # S3 획득 방법 › 모달
    pg.click('#kc-guide-btn')
    pg.wait_for_timeout(450)
    g1 = pg.evaluate("""() => { const ov = document.getElementById('shop-guide'); if (!ov) return { open: false };
      const r = ov.querySelector('.sg-card').getBoundingClientRect();
      return { open: !ov.classList.contains('hidden'), items: [...ov.querySelectorAll('.sg-list li b')].map((b) => b.textContent),
        srcs: [...ov.querySelectorAll('.sg-list li')].map((li) => li.dataset.src),
        note: (ov.querySelector('.sg-note') || {}).textContent || '', wallet: (ov.querySelector('.sg-wallet') || {}).textContent || '',
        R: { l: Math.round(r.left), t: Math.round(r.top), r: Math.round(r.right), b: Math.round(r.bottom) }, vw: innerWidth, vh: innerHeight }; }""")
    cap(pg, os.path.join(SCR, 'v89_guide_modal_390.png'))
    pg.click('#shop-guide .sg-close')
    pg.wait_for_timeout(200)
    g2 = pg.evaluate("() => document.getElementById('shop-guide').classList.contains('hidden')")
    pg.click('#kc-guide-btn')
    pg.wait_for_timeout(350)
    pg.click('#sg-close-btn')
    pg.wait_for_timeout(200)
    g3 = pg.evaluate("() => document.getElementById('shop-guide').classList.contains('hidden')")
    NEED_ITEMS = ['시합 승리', '연승 보너스', '출석 보상', '전술 미션', '훈련장', '상자 개봉']
    ok_s3 = (g1['open'] and g1['items'] == NEED_ITEMS and g1['R']['l'] >= 0 and g1['R']['r'] <= 390 and g1['R']['b'] <= 844
             and '열쇠는 골드로 살 수 없어요' in g1['note'] and g2 and g3)
    check('S3 "획득 방법 ›" 안내 모달(390) — 열림 %s · 6개 경로 %s · ✕ 닫힘 %s · 닫기 버튼 닫힘 %s · 모달 x%d..%d y%d..%d · 안내 "%s…"' % (
        g1['open'], g1['items'], g2, g3, g1['R']['l'], g1['R']['r'], g1['R']['t'], g1['R']['b'], g1['note'][:28]),
          ok_s3, g1)

    # S4 확률 보기 › 모달 (기존 확률표)
    pg.click('#kc-odds-btn')
    pg.wait_for_timeout(450)
    o1 = pg.evaluate("""() => { const ov = document.getElementById('odds-modal'); return { open: !!ov && !ov.classList.contains('hidden'), rows: ov ? ov.querySelectorAll('.od-row').length : 0,
      title: ov ? (ov.querySelector('#odds-title') || {}).textContent : '', shopOpen: !document.getElementById('keychest').classList.contains('hidden') }; }""")
    cap(pg, os.path.join(SCR, 'v89_odds_modal_390.png'))
    pg.click('#odds-modal .od-close')
    pg.wait_for_timeout(220)
    o2 = pg.evaluate("() => ({ oddsHidden: document.getElementById('odds-modal').classList.contains('hidden'), shopOpen: !document.getElementById('keychest').classList.contains('hidden') })")
    ok_s4 = o1['open'] and o1['rows'] == 6 and '확률표' in o1['title'] and o1['shopOpen'] and o2['oddsHidden'] and o2['shopOpen']
    check('S4 "확률 보기 ›" 모달(390) — 열림 %s · 상자 %d종 %s · 닫힘 %s · 상점 유지 %s' % (o1['open'], o1['rows'], o1['title'], o2['oddsHidden'], o2['shopOpen']),
          ok_s4, {'o1': o1, 'o2': o2})

    # S5 상위 3등급 상자 3카드 — 등급색 · 발광 후광 · 별가루
    chs = m['chests']
    def has_rgb(s, rgb):
        return ('rgb(%d, %d, %d)' % rgb) in s or ('color(srgb' in s)
    ok_s5 = (len(chs) == 3 and [c['id'] for c in chs] == ['master', 'pro', 'legend']
             and chs[0]['grade'] == '4등급 · 에픽' and chs[1]['grade'].endswith('5등급 · 전설') and chs[1]['crown'] and not chs[0]['crown'] and not chs[2]['crown']
             and chs[2]['grade'] == '6등급 · 히든'
             and chs[0]['buy'] == '🔑 10 필요' and chs[1]['buy'] == '🔑 25 필요' and chs[2]['buy'] == '🔑 40 필요'
             and all(c['have'] == '보유 🔑 6' for c in chs)
             and chs[0]['border'] == 'rgb(226, 204, 255)' and chs[1]['border'] == 'rgb(255, 233, 163)' and chs[2]['border'] == 'rgb(212, 251, 255)'
             and all(c['halo']['anim'] == 'kcsBreath' and 'gradient' in c['halo']['bg'] for c in chs)
             and all(c['stars']['n'] == 5 and c['stars']['anim'] == 'kcsStar' and 'polygon' in c['stars']['clip'] for c in chs)
             and all(c['anim'] == 'none' for c in chs)
             and chs[0]['R']['l'] >= m['card']['l'] and chs[2]['R']['r'] <= m['card']['r']
             and chs[0]['R']['r'] < chs[1]['R']['l'] and chs[1]['R']['r'] < chs[2]['R']['l'])
    check('S5 상위 3등급 상자 3카드(390) — 마스터(에픽 보라 #E2CCFF)/선수(전설 골드 #FFE9A3 + 👑왕관)/레전드(히든 시안 #D4FBFF) · 가격 🔑10·25·40 필요 + 보유 🔑 6 · 후광 kcsBreath(radial) + 별가루 5개 kcsStar(별 모양) · 카드 자체 애니 없음 · 3장 나란히 (x%d..%d / %d..%d / %d..%d)' % (
        chs[0]['R']['l'], chs[0]['R']['r'], chs[1]['R']['l'], chs[1]['R']['r'], chs[2]['R']['l'], chs[2]['R']['r']),
          ok_s5, [{k: c[k] for k in ('id', 'R', 'grade', 'crown', 'buy', 'have', 'border', 'anim', 'stars')} for c in chs])
    check('S5b 상점 섹션 헤더 — "%s" + 확률 보기 ›(%s) · "%s" + ⏱ 갱신까지(%s) · "%s"' % (
        m['heads'][0] if len(m['heads']) > 0 else '', m['oddsBtn']['txt'], m['heads'][1] if len(m['heads']) > 1 else '', m['cd']['txt'], m['heads'][2] if len(m['heads']) > 2 else ''),
          '🏆 상위 3등급 상자 · 열쇠로 바로 열기' in m['heads'][0] and m['oddsBtn']['txt'] == '확률 보기 ›'
          and '📅 오늘의 상점' in m['heads'][1] and '갱신까지' in m['cd']['txt']
          and '🎁 내 상자 4칸' in m['heads'][2],
          {'heads': m['heads'], 'odds': m['oddsBtn'], 'cd': m['cd']['txt'], 'sub': m['secSmall']})

    # S6 오늘의 상점 6칸 + HOT + 갱신까지 HH:MM:SS + 구매
    import re
    d = m['daily']
    cd_txt = m['cd']['txt']
    cd_ok = bool(re.match(r'^⏱ 갱신까지 \d{2}:\d{2}:\d{2}$', cd_txt)) and 'gradient' in m['cd']['bg']
    cd_txt2 = pg.evaluate("() => { return new Promise((res) => setTimeout(() => res(document.getElementById('kc-daily-cd').textContent), 1300)); }")
    cd_tick = cd_txt2 != cd_txt and bool(re.match(r'^⏱ 갱신까지 \d{2}:\d{2}:\d{2}$', cd_txt2))
    hot_cells = [c for c in d if c['hot']]
    ok_s6a = (len(d) == 6 and len(hot_cells) == 1 and hot_cells[0]['hotTxt'] == 'HOT' and 'gradient' in hot_cells[0]['hotBg']
              and all(v['border'].replace(' ', '').startswith(('rgb(150,232,255)', 'rgba(150,232,255')) for v in d)
              and all('gradient' in v['priceBg'] for v in d)
              and all(v['R']['r'] <= m['card']['r'] for v in d) and cd_ok and cd_tick and (d[0]['R']['l'] < d[1]['R']['l'] < d[2]['R']['l']))
    check('S6 오늘의 상점 6칸(390) — 3×2 · HOT 빨간 배지 1개("%s" %s) · 시안 테두리 유리 %s · 골드 가격 알약 %s · 갱신 "%s" → "%s"(1.3s 뒤 갱신 %s)' % (
        hot_cells[0]['hotTxt'] if hot_cells else '-', hot_cells[0]['name'] if hot_cells else '-',
        all(v['border'].replace(' ', '').startswith(('rgb(150,232,255)', 'rgba(150,232,255')) for v in d), all('gradient' in v['priceBg'] for v in d), cd_txt, cd_txt2, cd_tick),
          ok_s6a, {'daily': [{'i': v['i'], 'name': v['name'], 'price': v['price'], 'hot': v['hot']} for v in d], 'cd': [cd_txt, cd_txt2]})

    # 구매 동작: HOT(스킬 조각) 1칸 → 골드 차감 · 파츠 1칸 → 골드 차감 + 보유 파츠 +1
    before = pg.evaluate("() => ({ coins: window.__SR.save.coins, owned: window.__SR.pieces.ownedCount() })")
    hot_price = int(re.sub(r'[^0-9]', '', hot_cells[0]['price']))
    pg.click('#kc-daily-grid .kcd-hot')
    pg.wait_for_timeout(380)
    after_hot = pg.evaluate("() => ({ coins: window.__SR.save.coins, toast: (document.getElementById('toast') || {}).textContent || '' })")
    part_cell = next((v for v in d if 'part' in v['cls'] and 'owned' not in v['cls']), None)
    part_price = int(re.sub(r'[^0-9]', '', part_cell['price'])) if part_cell else 0
    if part_cell:
        pg.click('#kc-daily-grid [data-daily-buy="%s"]' % part_cell['i'])
        pg.wait_for_timeout(380)
    after_part = pg.evaluate("() => ({ coins: window.__SR.save.coins, owned: window.__SR.pieces.ownedCount(), cells: document.querySelectorAll('#kc-daily-grid .kcd-cell').length })")
    ok_s6b = (after_hot['coins'] == before['coins'] - hot_price and '구매 완료' in after_hot['toast']
              and part_cell is not None and after_part['coins'] == after_hot['coins'] - part_price and after_part['owned'] == before['owned'] + 1 and after_part['cells'] == 6)
    check('S6b 오늘의 상점 구매 동작 — HOT "%s" 🪙%d 구매(골드 %d→%d · "%s") · 파츠 "%s" 🪙%d 구매(골드→%d · 보유 파츠 %d→%d) · 칸 수 유지 %d' % (
        hot_cells[0]['name'] if hot_cells else '-', hot_price, before['coins'], after_hot['coins'], after_hot['toast'][:22],
        part_cell['name'] if part_cell else '-', part_price, after_part['coins'], before['owned'], after_part['owned'], after_part['cells']),
          ok_s6b, {'before': before, 'afterHot': after_hot, 'afterPart': after_part, 'part': part_cell})

    # S7 내 상자 4칸 + 로비 4칸 상태 연동 + 열쇠 버튼으로 실제 열기
    mine = m['mine']
    ok_s7a = (len(mine) == 4 and [x['st'] for x in mine] == ['locked', 'unlocking', 'empty', 'empty']
              and mine[0]['key'] == '열쇠 1개로 열기 🔑' and 'ok' in mine[0]['keyCls'] and 'gradient' in mine[0]['keyBg']
              and mine[1]['bar'] and '남음' in mine[1]['state'] and mine[1]['key'] == '열쇠 1개로 열기 🔑'
              and '빈 칸' in mine[2]['name'] and '시합 승리' in mine[2]['state'] and mine[2]['box']
              and mine[3]['st'] == 'empty'
              and lob['chestRow']['n'] == 4 and lob['chestRow']['filled'] == 2)
    check('S7 내 상자 4칸(390) — 잠김(열쇠 1개로 열기 🔑 하늘색 버튼) · 해금 중(진행 바 + 남음) · 빈 칸 2개(＋) · 로비 4칸 상자와 동일 상태(채움 %d = %d/%d)' % (
        sum(1 for x in mine if x['st'] != 'empty'), lob['chestRow']['filled'], lob['chestRow']['n']),
          ok_s7a, {'mine': [{'st': x['st'], 'name': x['name'], 'key': x['key'], 'state': x['state'][:16]} for x in mine], 'lobby': lob['chestRow']})

    pg.click('#kc-chests [data-kc-key]')
    pg.wait_for_timeout(420)
    conf = pg.evaluate("() => ({ open: !document.getElementById('chest-confirm').classList.contains('hidden'), title: (document.querySelector('#chest-confirm h2') || {}).textContent || '', ok: (document.getElementById('cc-ok') || {}).textContent || '' })")
    pg.click('#cc-ok')
    pg.wait_for_timeout(500)
    opened = pg.evaluate("() => ({ chestOpen: !document.getElementById('chestopen').classList.contains('hidden'), keys: window.__SR.save.keys, shopHidden: document.getElementById('keychest').classList.contains('hidden'), lastGrade: window.__SR.ui._lastChestReward ? window.__SR.ui._lastChestReward.grade : '' })")
    pg.evaluate("() => { const S = window.__SR; window.__T_REW = JSON.parse(JSON.stringify(S.ui._lastChestReward)); S.ui.closeChestReward(true); }")
    pg.wait_for_timeout(450)
    synced = pg.evaluate("""() => ({ shopOpen: !document.getElementById('keychest').classList.contains('hidden'),
      mine: [...document.querySelectorAll('#kc-chests .kc-chest')].map((c) => c.dataset.kcState),
      lobbyFilled: document.querySelectorAll('#chest-row .chest-slot.filled').length, lobbyAll: document.querySelectorAll('#chest-row .chest-slot').length,
      keys: document.getElementById('kc-keys').textContent })""")
    ok_s7b = (conf['open'] and '일반 상자' in conf['title'] and '열쇠 1개' in conf['ok']
              and opened['chestOpen'] and opened['keys'] == 5 and opened['shopHidden']
              and synced['shopOpen'] and synced['mine'] == ['empty', 'unlocking', 'empty', 'empty'] and synced['lobbyFilled'] == 1 and synced['lobbyAll'] == 4 and synced['keys'] == '5')
    check('S7b 상자 열기 연동 — 열쇠 버튼 → 확인 시트("%s" / %s) → #chestopen 열림 %s · 열쇠 6→%d · 닫으면 상점 복귀 %s · 내 상자 상태 %s = 로비 채움 %d/4 · 상점 열쇠 표시 "%s"' % (
        conf['title'], conf['ok'], opened['chestOpen'], opened['keys'], synced['shopOpen'], synced['mine'], synced['lobbyFilled'], synced['keys']),
          ok_s7b, {'conf': conf, 'opened': opened, 'synced': synced})

    # S8 #chestopen 등급별 발광 후광·별가루 (6등급 모두) + 실제 손맛 유지(3→2→1·히트스톱·진동)
    pg.evaluate("() => window.__SR.ui.closeKeyChest()")   # body 레이어 상점(#keychest)이 #chestopen(#app 안)을 가리지 않게 닫기
    pg.wait_for_timeout(260)
    grades = [('n', '#ffd9a8', '#b5752f', False), ('a', '#9df5c4', '#2fa565', False), ('r', '#a8d8ff', '#2f7fe8', False),
              ('e', '#d4bcff', '#7a45e8', False), ('l', '#ffe9a0', '#e0a01a', False), ('h', '#b8f6ff', '#ff6bd6', True)]
    fx_out = []
    for k, f1, f2, rb in grades:
        ou = pg.evaluate("""([k]) => { const S = window.__SR; const r = JSON.parse(JSON.stringify(window.__T_REW));
          const IDS = { a: 'blazeRed', r: 'frostIce', e: 'aquaRipple', l: 'thunderGold', h: 'celestialCrown' };
          if (k === 'n') { r.skin = null; r.emote = null; r.celeb = null; r.skinKind = 'none'; }
          else { r.skin = Object.assign({}, r.skin || {}, { id: IDS[k], name: '테스트 스킨', rarity: k, dup: false, exhausted: false, pieceId: null, fullSet: false }); r.emote = null; r.celeb = null; }
          if (k === 'h') { r.def = Object.assign({}, r.def, { name: '레전드 상자', img: 'assets/chests/chest-legend.png', color: '#ffd24a', edge: '#a86a10' }); r.type = 'legend'; }
          r.exhausted = false;
          S.ui.showChestReward(r);
          const st = S.ui.chestState();
          const au = document.getElementById('co-aura'); const auC = getComputedStyle(au);
          const star = document.querySelector('#co-dust .co-star'); const sc = star ? getComputedStyle(star) : null;
          const card = document.querySelector('#chestopen .co-card');
          return { grade: st.grade, gattr: st.gradeAttr, cardCls: card.className, cardGrade: card.dataset.grade,
            aura: st.auraClass, auraAnim: auC.animationName, auraBg: auC.backgroundImage.slice(0, 140), fx1: st.fx1, fx2: st.fx2,
            dustN: st.dustN, dustCls: st.dustClass, starAnim: sc ? sc.animationName : '', starDur: sc ? sc.animationDuration : '', starClip: sc ? sc.clipPath.slice(0, 24) : '',
            cdNum: (document.getElementById('co-cd-num') || {}).textContent || '', cdShown: st.cdShown, taps: st.taps }; }""", [k])
        fx_out.append(ou)
        if k == 'h':
            # 캡처용: 히든 등급 상자 1탭(균열·빛줄기 + 후광 + 별가루)
            pg.mouse.click(195, 370)
            pg.wait_for_timeout(320)
            cap(pg, os.path.join(OUT, 'v12889-chestopen-glow-390.png'))
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        pg.wait_for_timeout(280)
    clean = pg.evaluate("() => ({ dust: document.querySelectorAll('#co-dust .co-star').length, aura: document.getElementById('co-aura').className, cardG: document.querySelector('#chestopen .co-card').dataset.grade || '' })")
    ok_s8 = all(o['grade'] == k and o['cardGrade'] == k and ('grade-' + k) in o['cardCls']
                and o['aura'] == ('co-aura show rainbow' if rb else 'co-aura show')
                and ('coAuraBreath' in o['auraAnim']) and (('coAuraSpin' in o['auraAnim']) if rb else True)
                and 'gradient' in o['auraBg']
                and o['fx1'] == f1 and o['fx2'] == f2
                and o['dustN'] == 16 and 'show' in o['dustCls'] and o['starAnim'] == 'coDust' and 'polygon' in o['starClip']
                and o['cdNum'] in ('2', '3') and o['cdShown']
                for o, (k, f1, f2, rb) in zip(fx_out, grades)) and clean['dust'] == 0 and clean['aura'] == 'co-aura' and clean['cardG'] == ''
    check('S8 #chestopen 등급별 발광 후광·별가루 — 일반 브론즈·고급 그린·레어 블루·에픽 보라·전설 골드·히든 시안-무지개 모두: 후광 coAuraBreath(히든=무지개 conic + coAuraSpin) · 별가루 16개 coDust · 카드 등급 data-grade/grade-* · 남은 보상 배지 표시 · 닫으면 정리(별 %d, 후광 "%s")' % (
        clean['dust'], clean['aura']),
          ok_s8, [{k: o[k] for k in ('grade', 'aura', 'auraAnim', 'fx1', 'fx2', 'dustN', 'starAnim', 'cdNum')} for o in fx_out])

    # S8b 실제 상점 마스터 상자(🔑10) 구매 → 3단계 개봉: 3→2→1 카운트다운 · 히트스톱 · 진동 · 등급 승급 탭 반전 유지
    pg.evaluate("() => { window.__SR.ui.openKeyChest(); window.__SR.save.keys = 100; window.__SR.ui.renderKeyChest(); }")
    pg.wait_for_timeout(450)
    pg.click('#kc-shop-chests [data-shop-chest="master"] .kcs-buy')
    pg.wait_for_timeout(500)
    st0 = pg.evaluate("() => window.__SR.ui.chestState()")
    taps = st0['taps']
    for i in range(taps):
        pg.mouse.click(195, 360)
        pg.wait_for_timeout(240)
    st_mid = pg.evaluate("() => window.__SR.ui.chestState()")
    pg.wait_for_timeout(1200)
    st1 = pg.evaluate("() => window.__SR.ui.chestState()")
    pg.evaluate("() => { const S = window.__SR; window.__T_DEF = S.ui._lastChestReward.def; S.ui.closeChestReward(true); }")
    pg.wait_for_timeout(400)
    flip_n = len(st_mid['flipLog'])
    ok_s8b = (st0['open'] and st0['cdShown'] and st0['cdText'] == str(st0['cardsTotal']) and st0['cardsTotal'] in (1, 2, 3) and st0['taps'] in (2, 3) and st0['dustN'] == 16 and 'show' in st0['auraClass']
              and st_mid['hitstopMs'] > 0 and flip_n >= taps and st_mid['vibN'] >= taps and st_mid['sound']['tap'] == taps
              and st1['stage'] == 3 and st1['cdText'] != str(st0['cardsTotal']))
    check('S8b 상점 마스터 상자 실제 개봉(390) — 열림 %s · 카운트 %d장→"%s" · 탭 %d/%d · 히트스톱 %dms · 등급 승급 탭 반전 기록 %d · 진동 %d · 탭 사운드 %d · 후광/별가루 %d개' % (
        st0['open'], st0['cardsTotal'], st1['cdText'], st_mid['tap'], st_mid['taps'], st_mid['hitstopMs'], flip_n, st_mid['vibN'], st_mid['sound']['tap'], st0['dustN']),
          ok_s8b, {'st0': {k: st0[k] for k in ('open', 'cdText', 'cardsTotal', 'taps', 'dustN', 'auraClass', 'grade')}, 'mid': {'hitstopMs': st_mid['hitstopMs'], 'flipN': flip_n, 'vibN': st_mid['vibN'], 'sound': st_mid['sound']}, 'st1': {k: st1[k] for k in ('stage', 'cdText', 'cardIdx')}})

    # S9 결과 화면 상자 획득 카드(등급별 발광 후광 + 별가루)
    pg.evaluate("() => window.__SR.ui.closeKeyChest()")
    pg.wait_for_timeout(250)
    res9 = pg.evaluate("""() => { try { const S = window.__SR; const def = Object.assign({}, window.__T_DEF, { grade: 4, name: '마스터 상자' });
        S.ui.showResult({ win: true, opponent: '테스트 상대', diff: '에이스', date: '2026-12-31', gradeName: '고수', rating: '1,250', sets: [{ me: 11, ai: 7 }], perfect: 72, bestRally: 14, dna: { smashMax: 312 }, racket: {}, racketName: '내 라켓', level: 12, levelFrac: 0.4, coins: 50, expGain: 20, streak: 3,
          chest: { ok: true, type: 'master', def } });
        const el = document.getElementById('res-chest'); const gl = el.querySelector('.rc-glow'); const star = el.querySelector('.rc-stars i');
        return { open: !document.getElementById('result').classList.contains('hidden'), cls: el.className, grade: el.dataset.grade,
          glow: !!gl, glowAnim: gl ? getComputedStyle(gl).animationName : '', glowBg: gl ? getComputedStyle(gl).backgroundImage.slice(0, 90) : '',
          stars: el.querySelectorAll('.rc-stars i').length, starAnim: star ? getComputedStyle(star).animationName : '', txt: el.textContent.replace(/\\s+/g, ' ').slice(0, 44) }; } catch (e) { return { err: String(e) }; } }""")
    pg.wait_for_timeout(350)
    cap(pg, os.path.join(SCR, 'v89_result_chest_390.png'))
    pg.evaluate("() => { document.getElementById('result').classList.add('hidden'); }")
    ok_s9 = ('err' not in res9 and res9['open'] and 'got' in res9['cls'] and res9['grade'] == 'e' and res9['glow'] and res9['glowAnim'] == 'rcBreath'
             and 'gradient' in res9['glowBg'] and res9['stars'] == 6 and res9['starAnim'] == 'rcStar' and '획득' in res9['txt'])
    check('S9 결과 화면 상자 획득 카드(390) — "%s" · 등급 %s(에픽 보라) · 발광 후광 rcBreath %s · 별가루 %d개 rcStar %s' % (
        res9.get('txt', res9.get('err', '')), res9.get('grade'), res9.get('glowAnim'), res9.get('stars', 0), res9.get('starAnim')),
          ok_s9, res9)

    # S10 다이아 · 열쇠 골드 구매 · 가짜 광고 버튼 0건
    pg.evaluate("() => window.__SR.ui.openKeyChest()")
    pg.wait_for_timeout(350)
    pg.evaluate("() => window.__SR.ui.openShopGuide()")
    pg.wait_for_timeout(250)
    txt = pg.evaluate("() => (document.getElementById('keychest').innerText + '\\n' + document.getElementById('shop-guide').innerText)")
    btns = pg.evaluate("() => [...document.querySelectorAll('#keychest button, #shop-guide button')].map((b) => b.textContent.replace(/\\s+/g, ' ').trim())")
    m2 = pg.evaluate(MEASURE_SHOP)
    bad_dia = '다이아' in txt
    bad_buy = ('열쇠는 골드로 살 수 있어요' in txt) or bool(re.search(r'열쇠[^\\n]{0,8}골드[^\\n]{0,8}(구매|사기)|골드로\\s*열쇠', txt))
    bad_ad = any(re.search(r'광고|AD|다이아', b) for b in btns) or m2['adNodes'] > 0
    ok_s10 = (not bad_dia) and (not bad_buy) and (not bad_ad) and ('골드로 살 수 없' in txt)
    check('S10 재화·정책 규칙 — 다이아 문구 %s · "열쇠 골드 구매" 문구 %s · 가짜 광고/구매 버튼·노드 %d건 · "열쇠는 골드로 살 수 없어요" 안내 %s · 상점 버튼 %s' % (
        bad_dia, bad_buy, m2['adNodes'], '골드로 살 수 없' in txt, btns),
          ok_s10, {'dia': bad_dia, 'buy': bad_buy, 'ad': bad_ad, 'adNodes': m2['adNodes'], 'btns': btns})
    pg.click('#sg-close-btn')
    pg.wait_for_timeout(180)

    # S11 상점 전체 밝기/대비 (참조 사진 톤: 환한 로열 블루·스카이 시안) — 스크린샷 실측
    arr = arr390
    cardR = m['card']
    region = arr[cardR['t']:cardR['b'], cardR['l']:cardR['r']]
    mean_rgb = region.reshape(-1, 3).mean(axis=0)
    mean_bright = float(mean_rgb.mean())
    # 기준: v1.28.86 다크 테마 실측 대비(평균 RGB 약 70)
    h2b = m['h2']['R']
    cr_h2, fg_h2, bg_h2 = region_contrast(arr, (h2b['l'], h2b['t'], h2b['r'], h2b['b']))
    cr_sec, fg_sec, bg_sec = region_contrast(arr, (m['secTitleR']['l'], m['secTitleR']['t'], m['secTitleR']['r'], m['secTitleR']['b']))
    cr = arr.copy()
    crn = m['chests'][0]
    cr_chest, fg_c, bg_c = region_contrast(arr, (crn['R']['l'] + 4, crn['R']['t'] + 44, crn['R']['r'] - 4, crn['R']['t'] + 76))
    ok_s11 = (mean_bright >= 88 and mean_rgb[2] > mean_rgb[1] > mean_rgb[0]
              and 'gradient' in m['cardBg'] and 'rgb(29, 104, 224)' in m['cardBg']
              and cr_h2 >= 4.5 and cr_sec >= 4.5 and cr_chest >= 4.5
              and m['cardBorder'] == 'rgb(143, 230, 255)' and m['banner']['border'] == 'rgb(212, 248, 255)')
    check('S11 상점 전체 밝기·대비(390) — 카드 평균 RGB (%d,%d,%d) 밝기 %.1f (≥88 · 로열 블루) · 배경 그라데이션 %s · 밝은 시안 테두리 %s · 실측 대비 h2 %.1f:1 · 섹션 제목 %.1f:1 · 상자 이름 %.1f:1 (모두 ≥4.5)' % (
        mean_rgb[0], mean_rgb[1], mean_rgb[2], mean_bright, 'gradient' in m['cardBg'], m['cardBorder'], cr_h2, cr_sec, cr_chest),
          ok_s11, {'mean_rgb': [round(float(x), 1) for x in mean_rgb], 'bright': round(mean_bright, 1), 'cr': [round(cr_h2, 2), round(cr_sec, 2), round(cr_chest, 2)]})

    # S12 기존 로비 v1.28.88 (전술·출석·연승 칩 · COURT SMASH 로고 · 골드 CTA · 독 순서 · 버전 바)
    ok_s12 = ('전술' in lob['tactic']['txt'] and '0/3' in lob['tactic']['txt'] and lob['tactic']['ico']
              and '출석' in lob['attend']['txt'] and '2일' in lob['attend']['txt'] and lob['attend']['ico']
              and '연승' in lob['streak']['txt'] and '22' in lob['streak']['txt'] and '8승' in lob['streak']['txt'] and lob['streak']['ico']
              and lob['logo']['svg'] and lob['logo']['shuttle'] and 'COURT' in lob['logo']['text'] and 'SMASH' in lob['logo']['text']
              and lob['cta']['shuttleSvg'] and lob['cta']['chevSvg'] and '시합 시작' in lob['cta']['main']
              and lob['dock'] == ['상점', '가방', '시합', '훈련장', '1:1']
              and 'v1.28.89' in lob['foot'] and lob['doc'][0] <= lob['doc'][1])
    check('S12 기존 로비 v1.28.88 보존(390) — 칩 "%s" / "%s" / "%s" · 로고 "%s" · 골드 CTA 셔틀콕+쉐브론 · 독 %s · 버전 바 "%s"' % (
        lob['tactic']['txt'], lob['attend']['txt'], lob['streak']['txt'], lob['logo']['text'], lob['dock'], lob['foot']),
          ok_s12, {'lobby': lob})
    check('C1 콘솔 오류 0 (390) — %d' % len(ERG(errsA)), len(ERG(errsA)) == 0, {'errs': ERG(errsA)[:4]})
    ctx.close()

    # ============================================================
    # 컨텍스트 B — 320×568
    # ============================================================
    errsB = []
    ctx2, pg2 = new_page(br, 320, 568, BASE + '&onboard=0&w=320', errsB)
    pg2.wait_for_timeout(1500)
    pg2.evaluate(SET_STATE)
    pg2.wait_for_timeout(450)
    pg2.click('#chest-tab')
    pg2.wait_for_timeout(650)
    shop320 = os.path.join(OUT, 'v12889-shop-320.png')
    cap(pg2, shop320)
    m3 = pg2.evaluate(MEASURE_SHOP)
    c3 = m3['card']
    fits = all(v['l'] >= c3['l'] and v['r'] <= c3['r'] for ch in m3['chests'] for v in [ch['R'], ch['gradeR'], ch['buyR']]) \
        and all(v['R']['l'] >= c3['l'] and v['R']['r'] <= c3['r'] for v in m3['daily']) \
        and m3['banner']['complete'] and m3['banner']['nat'] == [885, 193] \
        and m3['doc'][0] <= m3['doc'][1]
    ok_t1 = (m3['open'] and fits and len(m3['chests']) == 3 and len(m3['daily']) == 6 and len(m3['mine']) == 4
             and all(ch['halo']['anim'] == 'kcsBreath' and ch['stars']['n'] == 5 for ch in m3['chests'])
             and sum(1 for v in m3['daily'] if v['hot']) == 1 and '갱신까지' in m3['cd']['txt']
             and m3['cd']['R']['r'] <= c3['r'] and m3['oddsBtn']['R']['r'] <= c3['r']
             and 'gradient' in m3['wallet']['guideBg'] and m3['wallet']['guideTxt'] == '획득 방법 ›')
    check('T1 상점 320×568 — 배너 %dx%d(원본 885×193) · 3카드 x %d..%d/%d..%d/%d..%d · 오늘의 상점 6칸 · 내 상자 4칸 · HOT 1 · 갱신 "%s" · 문서 넘침 %s · 카드 내부 벗어남 0 %s' % (
        m3['banner']['imgR']['w'], m3['banner']['imgR']['h'], m3['chests'][0]['R']['l'], m3['chests'][0]['R']['r'], m3['chests'][1]['R']['l'], m3['chests'][1]['R']['r'], m3['chests'][2]['R']['l'], m3['chests'][2]['R']['r'], m3['cd']['txt'], m3['doc'], fits),
          ok_t1, {'card': c3, 'chests': [ch['R'] for ch in m3['chests']], 'cd': m3['cd']['R'], 'doc': m3['doc']})

    pg2.click('#kc-guide-btn')
    pg2.wait_for_timeout(420)
    g320 = pg2.evaluate("""() => { const ov = document.getElementById('shop-guide'); const r = ov.querySelector('.sg-card').getBoundingClientRect();
      return { open: !ov.classList.contains('hidden'), items: ov.querySelectorAll('.sg-list li').length, l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom), w: innerWidth }; }""")
    cap(pg2, os.path.join(SCR, 'v89_guide_modal_320.png'))
    pg2.click('#sg-close-btn')
    pg2.wait_for_timeout(200)
    ok_t2 = g320['open'] and g320['items'] == 6 and g320['l'] >= 0 and g320['r'] <= 320 and g320['t'] >= 0 and g320['b'] <= 568
    check('T2 320 획득 방법 모달 — 열림 %s · 6개 · x%d..%d y%d..%d (화면 안)' % (g320['open'], g320['l'], g320['r'], g320['t'], g320['b']), ok_t2, g320)
    pg2.click('#kc-odds-btn')
    pg2.wait_for_timeout(420)
    o320 = pg2.evaluate("() => ({ open: !document.getElementById('odds-modal').classList.contains('hidden'), rows: document.querySelectorAll('#odds-modal .od-row').length })")
    pg2.click('#odds-modal .od-close')
    pg2.wait_for_timeout(200)
    check('T3 320 확률 보기 모달 — 열림 %s · 상자 %d종' % (o320['open'], o320['rows']), o320['open'] and o320['rows'] == 6, o320)
    check('C2 콘솔 오류 0 (320) — %d' % len(ERG(errsB)), len(ERG(errsB)) == 0, {'errs': ERG(errsB)[:4]})
    ctx2.close()
    br.close()
server.shutdown()

# ============================================================
# 정적 검사
# ============================================================
REPO = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
orig = subprocess.run(['git', '-C', '/workspace/work/badminton-rally-3d', 'diff', '--stat', 'HEAD', '--', 'badminton-rally-3d/js/racket3d.js', 'badminton-rally-3d/js/racketshim.js', 'badminton-rally-3d/js/smashsound.js'], capture_output=True, text=True)
check('Z1 원본 3파일 무수정(racket3d.js · racketshim.js · smashsound.js diff 0)', orig.stdout.strip() == '', {'diff': orig.stdout.strip()[:200]})
src_ver = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
check('Z2 버전 표기 v1.28.89 — index.html(v1.28.89·?v=1.28.89) · sw.js VERSION · package.json · main.js APP_VER',
      'v1.28.89' in src_ver and '1.28.89' in open(os.path.join(REPO, 'js/main.js'), encoding='utf-8').read()
      and "VERSION = '1.28.89'" in open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
      and '"1.28.89"' in open(os.path.join(REPO, 'package.json'), encoding='utf-8').read())
banner_ok = os.path.exists(os.path.join(REPO, 'assets/shop-banner-ref.webp')) and os.path.exists(os.path.join(DIR, 'assets/shop-banner-ref.webp'))
check('Z3 상점 배너 자산 — assets/shop-banner-ref.webp (소스·dist 양쪽) · AI 새 이미지 아님(원본 PNG 변환) %s' % banner_ok, banner_ok)
need = ['v12889-shop-390.png', 'v12889-shop-320.png', 'v12889-chestopen-glow-390.png']
missing = [n for n in need if not os.path.exists(os.path.join(OUT, n)) or os.path.getsize(os.path.join(OUT, n)) < 8000]
check('Z4 필수 캡처 3장 저장(/workspace/downloads) — 누락 %s' % missing, len(missing) == 0, {'need': need, 'missing': missing})

out = {'ver': '1.28.89', 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res}
json.dump(out, open(os.path.join(OUT, 'verify-v12889.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (len(res) - len(fails), len(res), fails), flush=True)
