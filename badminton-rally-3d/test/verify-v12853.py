# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.53 검증 — 클래시 로얄식 트로피 로드 스트립·승리 복귀 연출·세로 트랙 모달 + 시각 결함 2건.

  python3 test/verify-v12853.py            # 로컬
  python3 test/verify-v12853.py --live     # 라이브 (?nocache=12853)

  A 정적: 버전 1.28.53 · 스트립/모달 마크업·소스 마커 · 상자 등급명 통일(옛 나무/은/금 상자 0건)
  B 390×844: 트로피 로드 스트립(등급 메달·🏆굵은 숫자·진행 바·다음 보상 타일·빨간 배지·보기›) · 탭 → 세로 트랙 모달 자동 스크롤
             · 보상 타일 탭 → 첫 미수령으로 스크롤 · 비활성 난이도 버튼 대비 ≥4.5:1 실측 · 히어로 프레이밍(전신) · 넘침 0 · 캡처
  C 320×568: 프레이밍(상반신) · 스트립/모달 넘침 0 · 캡처
  D 승리 복귀 연출: 플라잉 트로피 3~5개 · '+N 🏆' 팝 · 숫자 카운트업(이전→새 값) · 진행 바 채움 · 구간 돌파 '받기!' 팝·보상 타일 글로우
             · 승급 배너/메달 전환 · 최종값 일치 · 패배 하강 연출 · 캡처
  E 트로피 로드 세로 타임라인 모달: 리그 헤더 5 · 노드 18 · ◀ 지금 여기 핀 · 받기/완료/잠김 · 받기 → 반영 → 중복 수령 차단 · 대비 실측 · 캡처
  F 🔑 열쇠·상자 시트: 등급명 일반/레어/에픽/마스터/선수 통일(옛 이름 0건) · 불투명 다크 글래스 · 배경/텍스트 대비 ≥4.5:1 실측 · 캡처
  G 콘솔 오류·페이지 예외 0 · 한글 깨짐 0
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9355
VER = '1.28.53'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12853&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12853' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:460] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12853'
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


def shot(pg, path):
    try:
        pg.screenshot(path=path)
    except Exception:
        pass


# 색 대비 실측 도우미 — 요소의 글자색 vs '가능한 모든 배경(그라데이션 스톱·반투명 층 합성)' 중 최악값
CONTRAST_JS = r"""
(sels) => {
  const parse = (s) => { const m = /rgba?\(([^)]+)\)/.exec(s || ''); if (!m) return null; const p = m[1].split(',').map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
  const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  const L = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  const comp = (fg, bg) => { const a = fg[3] == null ? 1 : fg[3]; return [fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a), 1]; };
  const ratio = (a, b) => { const la = L(a), lb = L(b); const hi = Math.max(la, lb), lo = Math.min(la, lb); return (hi + 0.05) / (lo + 0.05); };
  const stops = (img) => { const out = []; if (!img || img === 'none' || img.indexOf('gradient') < 0) return out; const re = /rgba?\([^)]+\)/g; let m; while ((m = re.exec(img))) { const c = parse(m[0]); if (c) out.push(c); } return out; };
  const bgStates = (el) => {
    const chain = []; for (let e = el; e; e = e.parentElement) chain.push(e); chain.reverse();
    let states = [[0, 0, 0, 1]];
    for (const e of chain) {
      const cs = getComputedStyle(e);
      const bgc = parse(cs.backgroundColor) || [0, 0, 0, 0];
      const gs = stops(cs.backgroundImage);
      let next = [];
      for (const st of states) {
        const base = comp(bgc, st);
        if (gs.length) { for (const g of gs) next.push(comp(g, base)); }
        else next.push(base);
      }
      next.sort((a, b) => L(a) - L(b));
      const lo = next[0], hi = next[next.length - 1];
      states = (Math.abs(L(lo) - L(hi)) < 1e-6) ? [lo] : [lo, hi];
    }
    return states;
  };
  const out = [];
  sels.forEach((sel) => {
    const els = [...document.querySelectorAll(sel)];
    els.forEach((el, i) => {
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      const r = el.getBoundingClientRect();
      if (r.width < 2 || r.height < 2) return;
      const txt = (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 24);
      if (!txt) return;
      const fgRaw = parse(cs.color) || [0, 0, 0, 1];
      const states = bgStates(el);
      let worst = 99, worstBg = null, worstFg = null;
      for (const bg of states) {
        const fg = comp(fgRaw, bg);
        const cr = ratio(fg, bg);
        if (cr < worst) { worst = cr; worstBg = bg.map(Math.round); worstFg = fg.map(Math.round); }
      }
      out.push({ sel, i, txt, ratio: +worst.toFixed(2), fg: worstFg, bg: worstBg, color: cs.color, bgc: cs.backgroundColor });
    });
  });
  return out;
}
"""

# ================= A. 정적: 버전 · 소스 마커 · 등급명 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/ui.js', 'js/config.js', 'js/main.js', 'js/store.js', 'js/card.js',
         'js/viewer.js', 'js/racket.js', 'js/effects.js', 'js/athlete.js', 'js/court.js', 'js/online.js', 'js/ai.js', 'js/audio.js', 'js/input.js',
         'js/net.js', 'js/physics.js', 'js/progress.js', 'js/rules.js', 'js/shuttle.js', 'js/shotmap.js', 'js/swipetrail.js', 'js/restview.js', 'js/merge.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})

html = texts['index.html']
check('A1 index.html v%s · ?v=%s · 트로피 스트립 마크업(#trophy-strip·#tro-big·#tro-next·#tro-badge·#tro-pop·#tro-fly·#tp-float·#tp-promo)' % (VER, VER),
      ('v' + VER) in html and ('?v=' + VER) in html and all(k in html for k in
      ('id="trophy-strip"', 'id="tro-big"', 'id="tro-next"', 'id="tro-badge"', 'id="tro-pop"', 'id="tro-fly"', 'id="tp-float"', 'id="tp-promo"', 'class="tro-medal"', 'class="tro-go"'))
      and 'id="tp-float"' in html and html.count('id="tp-float"') == 1, {'ver': html.count(VER)})
check('A2 package.json 1.28.53 · sw.js VERSION 1.28.53 / CACHE court-smash-v · privacy.html v1.28.53',
      '"version": "1.28.53"' in texts['package.json'] and "VERSION = '1.28.53'" in texts['sw.js'] and "CACHE = 'court-smash-v'" in texts['sw.js'] and 'v1.28.53' in texts['privacy.html'], None)
oldnames = []
OLD_RE = re.compile(r'(?<![가-힣])(나무|은|금) 상자')
for f in FILES:
    for m in OLD_RE.finditer(texts[f]):
        oldnames.append({'file': f, 'pat': m.group(0), 'at': texts[f][max(0, m.start() - 12):m.end() + 6]})
check('A3 옛 상자 이름(나무 상자/은 상자/금 상자) 잔존 0건 (앱 소스 28개 파일)', not oldnames, oldnames[:6])
cfg = texts['js/config.js']
names = re.findall(r"name: '([^']+ 상자)'", cfg)
check('A4 config.js 상자 등급명 = 일반 상자·레어 상자·에픽 상자·마스터 상자·선수 상자 (5종)',
      names == ['일반 상자', '레어 상자', '에픽 상자', '마스터 상자', '선수 상자'], {'names': names})
ujs = texts['js/ui.js']; css = texts['css/style.css']; mjs = texts['js/main.js']
um = {
    'strip': 'tier-progress tro-strip' in html and 'renderTrophyRoad()' in ujs,
    'modal': "ov.id = 'trophyroad'" in ujs and 'id="tro-road"' in ujs and 'tr-here' in ujs and '_scrollTrophyRoad()' in ujs,
    'fly': '_spawnFlyingTrophies(' in ujs and "s.textContent = '🏆'" in ujs,
    'count': 'COUNT_DELAY' in ujs and 'COUNT_DUR' in ujs and 'hitIds' in ujs and "pop.textContent = '받기! ' + m.text" in ujs,
    'api': 'trophyFx: () => ui._tpFx' in mjs and 'openTrophyRoad:' in mjs,
}
check('A5 소스 마커: 스트립·세로 트랙 모달(#trophyroad/#tro-road/tr-here/_scrollTrophyRoad) · 플라잉 트로피(_spawnFlyingTrophies) · 카운트업(COUNT_DELAY/COUNT_DUR/hitIds) · __SR API',
      all(um.values()), um)
cm = {
    'stripCss': '#menu .tier-progress.tro-strip {' in css and '.tro-medal' in css and '.tro-next.claim' in css and '.tro-badge' in css and 'trStripGlow' in css,
    'flyCss': '#menu .tro-fly' in css and 'tpPromoRibbon' in css and 'tpFloatRise' in css,
    'modalCss': '#trophyroad' in css and '.tr-track' in css and '.tr-here' in css and '.tr-league' in css,
    'diffCss': '#menu .m-seg.four button b { color: #f4f9ff;' in css and '#menu .m-seg.four button span { color: #c6dbee; }' in css,
    'kcCss': '#keychest > .kc-card' in css and '#keychest .kcc-name { color: #f4f9ff;' in css and 'csPopSolid' in css,
}
check('A6 style.css 마커: 트로피 스트립(메달·보상 타일 claim·배지·글로우) · 플라잉/승급 배너 · 세로 트랙 모달 · 난이도 버튼 대비 · 열쇠 시트 다크 글래스',
      all(cm.values()), cm)

W = 390
H = 844

with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, W, H, errs, tag='390')

    # ---------- B. 390×844 시작 화면: 트로피 스트립 ----------
    SEED = """() => {
      const S = window.__SR, sv = S.save;
      sv.flags.played = true; sv.flags.onboarded = true; sv.flags.crosshint = true;
      sv.coins = 1280; sv.trophy = 520; sv.keys = 1;
      sv.trophyRoad = { claimed: ['tr100', 'tr200', 'tr300', 'tr400'] };
      S.skins.grant('thunderGold'); S.skins.grant('frostIce'); S.skins.grant('cyber'); S.skins.equip('thunderGold');
      sv.chests.slots = [{ type: 'rare', state: 'unlocking', endsAt: Date.now() + 74000 }, { type: 'epic', state: 'locked', endsAt: 0 },
                         { type: 'wood', state: 'ready', endsAt: 0 }, null];
      sv.chests.unlocking = 0;
      S.toMenu(); S.ui.showMenu(true); S.ui.refreshMenu(); S.step(0.25);
      return true;
    }"""
    pg.evaluate(SEED)
    pg.wait_for_timeout(450)
    strip = pg.evaluate("""() => {
      const r = (sel) => { const e = document.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect();
        return { t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1), w: +b.width.toFixed(1), h: +b.height.toFixed(1) }; };
      const cs = (sel, k) => { const e = document.querySelector(sel); return e ? getComputedStyle(e)[k] : null; };
      const st = document.getElementById('trophy-strip'), bg = document.getElementById('tro-big'), nx = document.getElementById('tro-next'), bd = document.getElementById('tro-badge');
      const fill = document.getElementById('tp-fill');
      const over = [];
      for (const el of document.querySelectorAll('body *')) {
        const c = getComputedStyle(el);
        if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue;
        const b = el.getBoundingClientRect();
        if (b.width < 2 || b.height < 2) continue;
        if (b.right > window.innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40) + ':' + Math.round(b.left) + '..' + Math.round(b.right));
      }
      return { strip: r('#trophy-strip'), big: r('#tro-big'), tile: r('#tro-next'), badgeR: r('#tro-badge'), buy: r('.tro-buy, #start-btn'), body: r('.m-body'),
        stripBg: cs('#trophy-strip', 'backgroundImage'), stripBorder: cs('#trophy-strip', 'borderTopColor'), stripRadius: cs('#trophy-strip', 'borderRadius'),
        cursor: cs('#trophy-strip', 'cursor'), pe: cs('#trophy-strip', 'pointerEvents'),
        cls: st.className, bigTxt: bg.textContent, bigSize: cs('#tro-big', 'fontSize'), bigColor: cs('#tro-big', 'color'), bigWeight: cs('#tro-big', 'fontWeight'),
        medal: (document.getElementById('tro-medal-ico') || {}).textContent, medalBg: cs('.tro-medal', 'backgroundColor'),
        fillW: Math.round(parseFloat(fill.style.width || '0')), marks: document.querySelectorAll('#tp-marks i').length,
        marksCls: [...document.querySelectorAll('#tp-marks i')].map((d) => d.className),
        nextTxt: (document.getElementById('tp-next') || {}).textContent, nextOver: (() => { const e = document.getElementById('tp-next'); return e ? e.scrollWidth - e.clientWidth : 0; })(),
        go: (document.querySelector('.tro-go') || {}).textContent,
        tileCls: nx.className, tileTr: nx.dataset.tr, tileIco: (document.getElementById('tro-next-ico') || {}).textContent, tileTxt: (document.getElementById('tro-next-txt') || {}).textContent,
        badgeTxt: bd.textContent, badgeHidden: bd.classList.contains('hidden'), badgeBg: getComputedStyle(bd).backgroundImage.slice(0, 60), badgeColor: getComputedStyle(bd).color,
        overflowX: st.scrollWidth - st.clientWidth, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        topBarBottom: r('.sb-top').b, tactic: r('.tactic-strip') };
    }""")
    proj = pg.evaluate('() => window.__SR.menuProj()')
    fr = proj['frame']
    face = proj['chin']['y'] - proj['headTop']['y']
    stl = strip['strip']
    check('B1 390×844 트로피 로드 스트립: 상단(상단바 아래~전술 카드 위) · 폭 ≥340 · 높이 ≥54 · 금 테두리·다크 글래스 그라데이션 · pointer-events auto · 안쪽 넘침 0',
          stl and strip['tactic'] and stl['t'] >= strip['topBarBottom'] - 1 and stl['b'] <= strip['tactic']['t'] + 1 and stl['w'] >= 340 and stl['h'] >= 54
          and 'gradient' in (strip['stripBg'] or '') and 'pointer-events' not in ('') and strip['pe'] == 'auto' and strip['cursor'] == 'pointer' and strip['overflowX'] <= 1,
          {'strip': stl, 'tacticT': strip['tactic']['t'] if strip['tactic'] else None, 'h': stl['h'] if stl else None, 'bg': (strip['stripBg'] or '')[:50]})
    check('B2 스트립 내용: 🥈 등급 메달(불투명 원형) · 🏆 520 굵은 숫자(≥21px·900) · 진행 바 55% · 마커 4개(완료 2·받기가능 1·잠김 1) · 다음 등급 문구 · "보기 ›" 힌트',
          strip['medal'] == '🥈' and strip['bigTxt'] == '520' and float(strip['bigSize'].replace('px', '')) >= 21 and strip['bigWeight'] == '900'
          and strip['fillW'] == 55 and strip['marks'] == 4 and strip['marksCls'] == ['done', 'done', 'ready', '']
          and 'B~A조' in strip['nextTxt'] and '180' in strip['nextTxt'] and strip['nextOver'] <= 1 and '보기' in (strip['go'] or '')
          and strip['medalBg'].startswith('rgb('),
          {'medal': strip['medal'], 'big': strip['bigTxt'], 'size': strip['bigSize'], 'fill': strip['fillW'], 'marks': strip['marksCls'], 'next': strip['nextTxt'], 'go': strip['go'], 'medalBg': strip['medalBg']})
    check('B3 미수령 보상 표시: 스트립 claim-glow · 다음 보상 타일 금색 claim(🪙 +20G · tr500) · 빨간 숫자 배지 "1" 표시 + 배지 흰 글씨',
          'claim-glow' in strip['cls'] and 'claim' in strip['tileCls'] and strip['tileTr'] == 'tr500' and strip['tileIco'] == '🪙' and strip['tileTxt'] == '+20G'
          and strip['badgeHidden'] is False and strip['badgeTxt'] == '1' and 'gradient' in (strip['badgeBg'] or '') and '255, 255, 255' in strip['badgeColor'],
          {'cls': strip['cls'], 'tile': strip['tileCls'], 'tr': strip['tileTr'], 'txt': strip['tileTxt'], 'badge': strip['badgeTxt'], 'hidden': strip['badgeHidden']})
    check('B4 390×844 히어로 프레이밍 유지: 스팬=full(전신) · px/m ≥175 · 얼굴 ≥40px · 머리끝 ≥ 전술 카드 아래+2 · 발 ≤ 하단 패널 위 · 띠 > 300px',
          fr['span'] == 'full' and fr['pxPerM'] >= 175 and face >= 40 and proj['headTop']['y'] >= strip['tactic']['b'] + 2 and proj['foot']['y'] <= strip['body']['t'] - 1 and (fr['bottom'] - fr['top']) > 300,
          {'span': fr['span'], 'pxPerM': fr['pxPerM'], 'face': round(face, 1), 'head': round(proj['headTop']['y'], 1), 'stripB': strip['tactic']['b'], 'foot': round(proj['foot']['y'], 1), 'bodyT': strip['body']['t'], 'band': fr['bottom'] - fr['top']})
    check('B5 390×844 가로 넘침 0 · 콘솔 예외 0', strip['sw'] <= strip['cw'] + 1 and not strip['over'] and len(errs) == 0, {'over': strip['over'][:4], 'errs': errs[:2]})
    shot(pg, OUT + '/v12853-menu-390.png')

    # 비활성 난이도 버튼 글씨 대비 실측
    dc = pg.evaluate(CONTRAST_JS, ['#diff-group button b', '#diff-group button span'])
    dc_map = {}
    for it in dc:
        key = it['sel'].split()[-1]
        idx = it['i']
        dc_map.setdefault(idx, {})[key] = it
    diffs = pg.evaluate("""() => [...document.querySelectorAll('#diff-group button')].map((b) => ({ diff: b.dataset.diff, active: b.classList.contains('active'),
      bColor: getComputedStyle(b.querySelector('b')).color, sColor: getComputedStyle(b.querySelector('span')).color, bg: getComputedStyle(b).backgroundImage }))""")
    inact = [i for i, d in enumerate(diffs) if not d['active']]
    act = [i for i, d in enumerate(diffs) if d['active']]
    inact_ratios = [dc_map[i]['b']['ratio'] for i in inact] + [dc_map[i]['span']['ratio'] for i in inact]
    act_ratios = [dc_map[i]['b']['ratio'] for i in act] + [dc_map[i]['span']['ratio'] for i in act]
    check('B6 비활성 난이도 버튼(중수·고수·선수) 글씨 대비 ≥4.5:1 실측 — 최소 %.2f:1 (이름·배율 모두) · 활성(초보) 대비 최소 %.2f:1 · 활성/비활성 배경 명확히 구분' % (min(inact_ratios), min(act_ratios)),
          len(inact) == 3 and min(inact_ratios) >= 4.5 and min(act_ratios) >= 4.5 and 'rgb(244, 249, 255)' in diffs[inact[0]]['bColor']
          and '238, 255, 158' in diffs[act[0]]['bg'] and '238, 255, 158' not in diffs[inact[0]]['bg'],
          {'inactive': {diffs[i]['diff']: dc_map[i] for i in inact}, 'active': {diffs[act[0]]['diff']: dc_map[act[0]]}})

    # 스트립 탭 → 세로 트랙 모달 자동 스크롤
    pg.click('#trophy-strip')
    pg.wait_for_timeout(500)
    rd = pg.evaluate("""() => {
      const ov = document.getElementById('trophyroad');
      if (!ov) return null;
      const track = document.getElementById('tro-road');
      const tr = track.getBoundingClientRect();
      const here = track.querySelector('.tr-here');
      const hr = here ? here.getBoundingClientRect() : null;
      const nodes = [...track.querySelectorAll('.tr-node')].map((n) => ({ id: n.dataset.node, cls: n.className }));
      const leagues = [...track.querySelectorAll('.tr-league')].map((l) => l.textContent.replace(/\\s+/g, ' ').trim());
      const card = ov.querySelector('.tr-card');
      const cc = getComputedStyle(card);
      return { open: !ov.classList.contains('hidden'), opacity: cc.opacity, bgColor: cc.backgroundColor, bgImg: cc.backgroundImage.slice(0, 70),
        sh: track.scrollHeight, ch: track.clientHeight, st: track.scrollTop, hereTxt: here ? here.textContent : '', hereIn: hr ? (hr.top >= tr.top && hr.bottom <= tr.bottom) : false,
        nodes, leagues, overflowX: card.scrollWidth - card.clientWidth, ovOver: ov.scrollWidth - ov.clientWidth,
        title: (ov.querySelector('h2') || {}).textContent, kicker: (ov.querySelector('.tr-kicker') || {}).textContent,
        now: (document.getElementById('tr-now-trophy') || {}).textContent, nowArena: (document.getElementById('tr-now-arena') || {}).textContent,
        nowNext: (document.getElementById('tr-now-next') || {}).textContent, chip: (track.querySelector('.tr-node.claimable .tr-chip') || {}).textContent,
        chipCls: (track.querySelector('.tr-node.claimable .tr-chip') || {}).className, scrollable: getComputedStyle(track).overflowY };
    }""")
    cls_by = {n['id']: n['cls'] for n in (rd['nodes'] if rd else [])}
    check('B7 스트립 탭 → 트로피 로드 모달: 불투명(opacity 1) 다크 카드 · 세로 스크롤 트랙(scrollHeight %s > %s · overflow-y auto) · 현재 위치(🏆520)로 자동 스크롤(scrollTop %s) · ◀ 지금 여기 핀 트랙 안' % (
          rd['sh'] if rd else '-', rd['ch'] if rd else '-', rd['st'] if rd else '-'),
          rd and rd['open'] and float(rd['opacity']) == 1 and rd['bgColor'].startswith('rgb(') and rd['sh'] > rd['ch'] + 200 and rd['scrollable'] == 'auto'
          and rd['st'] > 40 and rd['hereIn'] and '지금 여기' in rd['hereTxt'] and '520' in rd['hereTxt'] and rd['overflowX'] <= 1 and rd['ovOver'] <= 1,
          {'sh': rd['sh'], 'ch': rd['ch'], 'st': rd['st'], 'here': rd['hereTxt'], 'hereIn': rd['hereIn'], 'opacity': rd['opacity'], 'bg': rd['bgColor']})
    check('B8 타임라인 구성: 리그 헤더 5개(D조~선수, 내 리그 C조 강조) · 노드 18개 · 100~400 완료 · 500 받기 · 600 잠김 · 현재 내 위치 핀',
          rd and len(rd['leagues']) == 5 and len(rd['nodes']) == 18 and sum(1 for l in rd['leagues'] if '내 리그' in l) == 1
          and all(k in cls_by.get('tr' + t, '') for t, k in (('100', 'claimed'), ('200', 'claimed'), ('300', 'claimed'), ('400', 'claimed'), ('500', 'claimable'), ('600', 'locked')))
          and '미수령 보상' in (rd['nowNext'] or '') and rd['chip'] == '받기!' and 'claimable' in (rd['chipCls'] or ''),
          {'leagues': rd['leagues'] if rd else None, 'n': len(rd['nodes']) if rd else 0, 'states': {k: cls_by.get(k) for k in ('tr400', 'tr500', 'tr600')}, 'chip': rd['chip'] if rd else None, 'next': rd['nowNext'] if rd else None})
    shot(pg, OUT + '/v12853-trophy-road-390.png')
    # 모달 안 대비 실측
    rc = pg.evaluate(CONTRAST_JS, ['#trophyroad h2', '.tr-kicker', '.tr-now-txt small', '.tr-now-txt b', '.tr-now-next', '.tr-league.cur b', '.tr-league.cur em', '.tr-league b',
                                   '.tr-league small', '.tr-goal b', '.tr-reward b', '.tr-chip.claimable', '.tr-chip.locked', '.tr-here-pin', '.tr-note'])
    rc_min = min(rc, key=lambda x: x['ratio']) if rc else None
    check('B9 트로피 로드 모달 글씨 대비 ≥4.5:1 실측 — 최소 %.2f:1 ("%s")' % (rc_min['ratio'] if rc_min else 0, rc_min['txt'] if rc_min else ''),
          bool(rc) and rc_min['ratio'] >= 4.5, {'min': rc_min, 'n': len(rc)})
    # 받기 칩 탭 → 코인 +15 → 완료 → 중복 차단 → 스크롤 위치 유지
    cl = pg.evaluate("""() => { const S = window.__SR; const track = document.getElementById('tro-road'); const st0 = track.scrollTop; const c0 = S.save.coins;
      const chip = track.querySelector('.tr-chip[data-tr="tr500"]'); chip.click();
      const n = track.querySelector('.tr-node[data-node="tr500"]');
      const after = { c1: S.save.coins, cls: n.className, chipTxt: (n.querySelector('.tr-chip') || {}).textContent, chipDis: (n.querySelector('.tr-chip') || {}).disabled,
        st1: track.scrollTop, open: !document.getElementById('trophyroad').classList.contains('hidden'),
        badge: document.getElementById('tro-badge').textContent, badgeHidden: document.getElementById('tro-badge').classList.contains('hidden'),
        tileTr: document.getElementById('tro-next').dataset.tr, tileTxt: document.getElementById('tro-next-txt').textContent, tileCls: document.getElementById('tro-next').className,
        dup: S.claimTrophyRoad('tr500'), c2: S.save.coins };
      return { c0, st0, after }; }""")
    check('B10 모달 "받기!" 탭: tr500(+20G) 수령 → 코인 %d→%d · 노드 claimed(✓ 완료·비활성) · 배지 1→0 숨김 · 타일 다음 보상 tr600(+20G·잠금) 으로 · 스크롤 위치 유지 · 중복 수령 거부(코인 불변)' % (cl['c0'], cl['after']['c1']),
          cl['after']['c1'] == cl['c0'] + 20 and 'claimed' in cl['after']['cls'] and '✓ 완료' in (cl['after']['chipTxt'] or '') and cl['after']['chipDis'] is True
          and cl['after']['open'] and cl['after']['badgeHidden'] is True and cl['after']['tileTr'] == 'tr600' and cl['after']['tileTxt'] == '+20G' and 'locked' in cl['after']['tileCls']
          and cl['after']['dup']['ok'] is False and cl['after']['dup']['reason'] == 'claimed' and cl['after']['c2'] == cl['after']['c1']
          and abs(cl['after']['st1'] - cl['st0']) <= 1,
          cl)
    pg.click('.tr-close')
    pg.wait_for_timeout(200)
    closed = pg.evaluate("() => ({ hidden: document.getElementById('trophyroad').classList.contains('hidden'), open: window.__SR.roadOpen() })")
    # 보상 타일 탭 → 첫 미수령 보상으로 바로 스크롤
    pg.evaluate("() => { window.__SR.setTrophy(520); window.__SR.save.trophyRoad = { claimed: ['tr100', 'tr200'] }; window.__SR.ui.refreshMenu(); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => document.getElementById('tro-next').click()")
    pg.wait_for_timeout(500)
    tf = pg.evaluate("""() => { const track = document.getElementById('tro-road'); const tr = track.getBoundingClientRect();
      const first = track.querySelector('.tr-node.claimable'); const fr = first.getBoundingClientRect();
      return { hidden: document.getElementById('trophyroad').classList.contains('hidden'), st: track.scrollTop, firstId: first.dataset.node,
        visible: fr.top >= tr.top - 1 && fr.top <= tr.top + tr.height * 0.5, tileTr: document.getElementById('tro-next').dataset.tr }; }""")
    check('B11 모달 닫기(.tr-close) → 숨김 · 보상 타일 탭 → 모달 열림 + 첫 미수령 보상(tr300)이 트랙 위쪽에 바로 보이게 스크롤',
          closed['hidden'] and closed['open'] is False and tf['hidden'] is False and tf['firstId'] == 'tr300' and tf['visible'] and tf['tileTr'] == 'tr300',
          {'closed': closed, 'tf': tf})
    pg.click('.tr-close')
    pg.wait_for_timeout(150)

    # ---------- C. 320×568 ----------
    pg2 = P.page(br, BASE, 320, 568, errs, tag='320')
    pg2.evaluate(SEED)
    pg2.wait_for_timeout(400)
    p3 = pg2.evaluate('() => window.__SR.menuProj()')
    r3 = pg2.evaluate("""() => {
      const r = (sel) => { const e = document.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect();
        return { t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1), w: +b.width.toFixed(1), h: +b.height.toFixed(1) }; };
      const st = document.getElementById('trophy-strip'), nx = document.getElementById('tro-next');
      const over = [];
      for (const el of document.querySelectorAll('body *')) {
        const c = getComputedStyle(el);
        if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue;
        const b = el.getBoundingClientRect();
        if (b.width < 2 || b.height < 2) continue;
        if (b.right > window.innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40) + ':' + Math.round(b.left) + '..' + Math.round(b.right));
      }
      const go = document.querySelector('.tro-go');
      return { strip: r('#trophy-strip'), tactic: r('.tactic-strip'), body: r('.m-body'), tile: r('#tro-next'), goR: go ? go.getBoundingClientRect().right : 0,
        stripOver: st.scrollWidth - st.clientWidth, tileIn: (() => { const a = st.getBoundingClientRect(), b = nx.getBoundingClientRect(); return b.right <= a.right + 1 && b.top >= a.top - 10; })(),
        tileOver: nx.scrollWidth - nx.clientWidth, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        badge: (document.getElementById('tro-badge') || {}).textContent, badgeR: r('#tro-badge') };
    }""")
    f3 = p3['frame']
    face3 = p3['chin']['y'] - p3['headTop']['y']
    band3 = r3['body']['t'] - r3['tactic']['b']
    check('C1 320×568 프레이밍 유지: 스팬=chest/hip · 띠 > 60px · 얼굴 ≥ 34px · 머리끝 ≥ 전술 카드 아래+2 · 가슴 ≤ 패널 위+1 · 라켓 띠 안',
          f3['span'] in ('chest', 'hip') and band3 > 60 and face3 >= 34 and p3['headTop']['y'] >= r3['tactic']['b'] + 2
          and p3['chest']['y'] <= r3['body']['t'] + 1 and r3['tactic']['b'] <= p3['racket']['y'] <= r3['body']['t'],
          {'span': f3['span'], 'pxPerM': f3['pxPerM'], 'band': round(band3, 1), 'face': round(face3, 1), 'head': round(p3['headTop']['y'], 1), 'stripB': r3['tactic']['b'], 'bodyT': r3['body']['t'], 'chest': round(p3['chest']['y'], 1)})
    check('C2 320×568 트로피 스트립: 압축 높이 ≤ 48px · 타일·배지 스트립 안 · 넘침 0 · 전체 가로 넘침 0',
          r3['strip']['h'] <= 48 and r3['tileIn'] and r3['stripOver'] <= 1 and r3['tileOver'] <= 1 and r3['sw'] <= r3['cw'] + 1 and not r3['over'],
          {'stripH': r3['strip']['h'], 'stripOver': r3['stripOver'], 'tileIn': r3['tileIn'], 'badge': r3['badge'], 'over': r3['over'][:3]})
    shot(pg2, OUT + '/v12853-menu-320.png')
    pg2.click('#trophy-strip')
    pg2.wait_for_timeout(500)
    rm = pg2.evaluate("""() => { const ov = document.getElementById('trophyroad'); const card = ov.querySelector('.tr-card'); const track = document.getElementById('tro-road');
      const cr = card.getBoundingClientRect(); const here = track.querySelector('.tr-here'); const tr = track.getBoundingClientRect(); const hr = here ? here.getBoundingClientRect() : null;
      return { open: !ov.classList.contains('hidden'), cardL: Math.round(cr.left), cardR: Math.round(cr.right), over: card.scrollWidth - card.clientWidth, sh: track.scrollHeight, ch: track.clientHeight,
        hereIn: hr ? (hr.top >= tr.top && hr.bottom <= tr.bottom) : false, h2: (ov.querySelector('h2') || {}).getBoundingClientRect().height }; }""")
    check('C3 320×568 트로피 로드 모달: 화면 안(카드 %s~%s) · 가로 넘침 0 · 세로 스크롤(%s>%s) · 지금 여기 핀 보임 · 제목 한 줄' % (rm['cardL'], rm['cardR'], rm['sh'], rm['ch']),
          rm['open'] and rm['cardL'] >= 0 and rm['cardR'] <= 320 and rm['over'] <= 0 and rm['sh'] > rm['ch'] + 100 and rm['hereIn'] and rm['h2'] <= 26,
          rm)
    shot(pg2, OUT + '/v12853-trophy-road-320.png')
    pg2.context.close()

    # ---------- D. 승리 복귀 연출 (390) ----------
    pg.evaluate("""() => { const S = window.__SR; S.ui.closeTrophyRoad(); S.toMenu(); S.setTrophy(280);
      S.save.trophyRoad = { claimed: ['tr100', 'tr200'] }; S.save.chests.slots = [null, null, null, null]; S.save.chests.unlocking = -1;
      S.rival({ id: 'r1', name: '테스트 상대', tag: 'D조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' }); S.step(0.25); }""")
    win = pg.evaluate("""() => { const S = window.__SR; const before = S.trophy().trophy;
      for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); } S.step(1.5);
      return { before, after: S.trophy().trophy, anim: S.trophyAnim() }; }""")
    pg.click('#to-menu-btn')
    pg.wait_for_timeout(110)
    snap1 = pg.evaluate("""() => { const S = window.__SR; const f = document.getElementById('tp-float'); const fly = document.getElementById('tro-fly');
      const kids = [...fly.children];
      return { menu: !document.getElementById('menu').classList.contains('hidden'), floatCls: f.className, floatTxt: f.textContent,
        floatVisible: (() => { const r = f.getBoundingClientRect(); const n = document.querySelector('#trophy-strip .tro-num').getBoundingClientRect(); return r.width > 0 && r.left >= n.left && r.left <= n.right + 120; })(),
        flyN: kids.length, flyPlaying: kids.filter((k) => k.getAnimations().some((a) => a.playState === 'running')).length, flyGlyph: kids.map((k) => k.textContent).join(''),
        flyInView: kids.every((k) => { const r = k.getBoundingClientRect(); return r.top > 150 && r.bottom < 844 && r.left > 0 && r.right < 390; }),
        big: document.getElementById('tro-big').textContent, tier: document.getElementById('tier-trophy').textContent,
        promoHidden: document.getElementById('tp-promo').classList.contains('hidden'), promo: document.getElementById('tp-promo').textContent,
        promoInMenu: (() => { const p = document.getElementById('tp-promo').getBoundingClientRect(); return p.width > 0 && p.top >= 40 && p.bottom <= 80; })(),
        fill: Math.round(parseFloat(document.getElementById('tp-fill').style.width || '0')), fx: S.trophyFx(), anim: S.trophyAnim() }; }""")
    shot(pg, OUT + '/v12853-trophy-rise-390.png')
    check('D1 승리 복귀 직후(약 0.11초): 플라잉 트로피 %s개(🏆·애니메이션 진행·화면 안) · "+%d 🏆" 팝(스트립 숫자 옆) · 승급 배너 "🎉 승급! 🥈 C조 · 실버" · 숫자는 아직 이전 값 %d · 바 93%% · 예약 소비' % (
          snap1['flyN'], win['anim']['delta'], win['before']),
          snap1['menu'] and 3 <= snap1['flyN'] <= 5 and snap1['flyPlaying'] >= 1 and set(snap1['flyGlyph']) == {'🏆'} and snap1['flyInView']
          and 'show' in snap1['floatCls'] and snap1['floatTxt'] == '+%d 🏆' % win['anim']['delta'] and snap1['floatVisible']
          and snap1['promoHidden'] is False and '승급' in snap1['promo'] and 'C조' in snap1['promo'] and snap1['promoInMenu']
          and snap1['big'] == str(win['before']) and snap1['tier'] == str(win['before']) and snap1['fill'] == 93
          and snap1['fx'] and snap1['fx']['flyCount'] == snap1['flyN'] and snap1['fx']['done'] is False and snap1['anim'] is None,
          snap1)
    # 카운트업 중간값 + 구간 돌파 팝 관찰
    mid = None
    for _ in range(40):
        pg.wait_for_timeout(40)
        mid = pg.evaluate("""() => { const S = window.__SR; const big = document.getElementById('tro-big'); const pop = document.getElementById('tro-pop'); const tile = document.getElementById('tro-next');
          return { big: big.textContent, tier: document.getElementById('tier-trophy').textContent, popHidden: pop.classList.contains('hidden'), popTxt: pop.textContent, popCls: pop.className,
            tileCls: tile.className, tileTxt: document.getElementById('tro-next-txt').textContent, badge: document.getElementById('tro-badge').textContent, badgeHidden: document.getElementById('tro-badge').classList.contains('hidden'),
            fill: Math.round(parseFloat(document.getElementById('tp-fill').style.width || '0')), fx: S.trophyFx(), done: S.trophyFx() && S.trophyFx().done }; }""")
        if (not mid['done']) and mid['popHidden'] is False and win['before'] < int(mid['big']) < win['after']:
            break
    if mid and mid['popHidden'] is False:
        shot(pg, OUT + '/v12853-trophy-pop-390.png')
    check('D2 카운트업 중간: 숫자 %s(이전 %d < 중간 < 새 값 %d) · 구간 돌파 팝 "%s" 표시 · 보상 타일 hit+claim(🎁 일반 상자?) · 배지 표시 · fx.hitIds %s' % (
          mid['big'] if mid else '-', win['before'], win['after'], mid['popTxt'] if mid else '-', mid['fx']['hitIds'] if mid and mid['fx'] else '-'),
          mid is not None and win['before'] < int(mid['big']) < win['after'] and int(mid['tier']) == int(mid['big'])
          and mid['popHidden'] is False and mid['popTxt'].startswith('받기!') and 'hit' in mid['tileCls'] and 'claim' in mid['tileCls']
          and mid['badgeHidden'] is False and int(mid['badge']) >= 1 and 'tr300' in (mid['fx']['hitIds'] if mid['fx'] else []),
          mid)
    # 완료 대기
    pg.wait_for_function("() => { const f = window.__SR.trophyFx(); return f && f.done; }", timeout=8000)
    pg.wait_for_timeout(250)
    e3 = pg.evaluate("""() => { const S = window.__SR, ti = S.trophy(); const fill = document.getElementById('tp-fill');
      return { big: document.getElementById('tro-big').textContent, tier: document.getElementById('tier-trophy').textContent, tierName: document.getElementById('tier-name').textContent,
        medal: document.getElementById('tro-medal-ico').textContent, fill: Math.round(parseFloat(fill.style.width || '0')), exp: Math.round(ti.arena.pct * 100),
        save: ti.trophy, floatCls: document.getElementById('tp-float').className, flyLeft: document.getElementById('tro-fly').children.length,
        tileCls: document.getElementById('tro-next').className, tileTr: document.getElementById('tro-next').dataset.tr, badge: document.getElementById('tro-badge').textContent,
        claimGlow: document.getElementById('trophy-strip').className, fx: S.trophyFx() }; }""")
    check('D3 연출 종료: 최종값 일치 — 🏆 %s(저장 %s) · C조 🥈 · 진행 바 %d%%(기대 %d%%) · 플라잉 트로피 정리(%d) · 보상 타일 → tr300 일반 상자 받기 대기(배지 %s) · fx %s' % (
          e3['big'], e3['save'], e3['fill'], e3['exp'], e3['flyLeft'], e3['badge'], e3['fx']['hitIds']),
          e3['big'] == str(win['after']) and e3['tier'] == str(win['after']) and e3['tierName'] == 'C조' and e3['medal'] == '🥈' and e3['save'] == win['after']
          and e3['fill'] == e3['exp'] and e3['flyLeft'] == 0 and 'show' not in e3['floatCls']
          and e3['tileTr'] == 'tr300' and 'claim' in e3['tileCls'] and e3['badge'] == '1' and 'claim-glow' in e3['claimGlow']
          and e3['fx']['done'] is True and e3['fx']['hitIds'] == ['tr300'] and e3['fx']['arenaUp'] is True and 3 <= e3['fx']['flyCount'] <= 5,
          e3)
    shot(pg, OUT + '/v12853-trophy-done-390.png')
    # 같은 화면에서 받기 → 상자 지급
    pg.evaluate("() => document.getElementById('tro-next').click()")
    pg.wait_for_timeout(450)
    pg.evaluate("() => { const c = document.querySelector('#tro-road .tr-chip[data-tr=\"tr300\"]'); if (c) c.click(); }")
    pg.wait_for_timeout(350)
    ch3 = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('trophyroad');
      return { slots: S.save.chests.slots.map((c) => c ? c.type : null), rows: S.trophyRoad().filter((r) => r.id === 'tr300' || r.id === 'tr400').map((r) => r.id + ':' + r.state),
        badgeHidden: document.getElementById('tro-badge').classList.contains('hidden'), modalOpen: ov && !ov.classList.contains('hidden'), coins: S.save.coins }; }""")
    pg.click('.tr-close')
    pg.wait_for_timeout(200)
    # 패배 하강 연출
    pg.evaluate("""() => { const S = window.__SR; S.setTrophy(420); S.save.chests.slots = [null, null, null, null]; S.save.chests.unlocking = -1;
      S.rival({ id: 'r1', name: '테스트 상대', tag: 'C조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' }); S.step(0.25); }""")
    lo = pg.evaluate("""() => { const S = window.__SR; const b = S.trophy().trophy;
      for (let i = 0; i < 11; i++) { S.award('ai', 'IN'); S.step(0.35); } S.step(1.5);
      return { before: b, after: S.trophy().trophy, anim: S.trophyAnim() }; }""")
    pg.click('#to-menu-btn')
    pg.wait_for_timeout(140)
    d4 = pg.evaluate("""() => { const S = window.__SR; return { cls: document.getElementById('tp-float').className, txt: document.getElementById('tp-float').textContent,
      flyN: document.getElementById('tro-fly').children.length, promoHidden: document.getElementById('tp-promo').classList.contains('hidden'), big: document.getElementById('tro-big').textContent }; }""")
    pg.wait_for_function("() => { const f = window.__SR.trophyFx(); return f && f.done; }", timeout=8000)
    pg.wait_for_timeout(200)
    e4 = pg.evaluate("""() => ({ big: document.getElementById('tro-big').textContent, tier: document.getElementById('tier-trophy').textContent, tierName: document.getElementById('tier-name').textContent,
      fill: Math.round(parseFloat(document.getElementById('tp-fill').style.width || '0')), exp: Math.round(window.__SR.trophy().arena.pct * 100) })""")
    check('D4 패배(420→%d): "−N 🏆" .down 팝 · 플라잉 트로피 0 · 승급 배너 숨김 · 최종값 %d · 진행 바 %d%%' % (lo['after'], lo['after'], e4['exp']),
          lo['anim'] and lo['anim']['delta'] < 0 and 'down' in d4['cls'] and 'show' in d4['cls'] and d4['txt'].startswith('−') and d4['txt'].endswith('🏆')
          and d4['flyN'] == 0 and d4['promoHidden'] is True and e4['big'] == str(lo['after']) and e4['tier'] == str(lo['after']) and e4['fill'] == e4['exp'],
          {'lo': lo['anim'], 'd4': d4, 'e4': e4})

    # ---------- E. 트로피 로드: 상자 구간 수령 · 영구 저장 ----------
    pg.evaluate("""() => { const S = window.__SR; S.setTrophy(705); S.save.trophyRoad = { claimed: ['tr100', 'tr200', 'tr300', 'tr400', 'tr500', 'tr600'] };
      S.save.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, null, null, null]; S.save.chests.unlocking = -1; S.ui.refreshMenu(); S.ui.openTrophyRoad({ focus: 'claim' }); }""")
    pg.wait_for_timeout(450)
    ec = pg.evaluate("""() => { const S = window.__SR; const track = document.getElementById('tro-road'); const n700 = track.querySelector('.tr-node[data-node="tr700"]');
      const before = { cls: n700.className, chip: (n700.querySelector('.tr-chip') || {}).textContent, reward: (n700.querySelector('.tr-reward') || {}).textContent };
      n700.querySelector('.tr-chip').click();
      const n2 = track.querySelector('.tr-node[data-node="tr700"]'); const after = { cls: n2.className, chip: (n2.querySelector('.tr-chip') || {}).textContent,
        slots: S.save.chests.slots.map((c) => c ? c.type : null), dup: S.claimTrophyRoad('tr700'), here: (document.querySelector('#tro-road .tr-here') || {}).textContent };
      return { before, after, st: S.trophyRoad().find((r) => r.id === 'tr700').state }; }""")
    check('E1 상자 구간(700 레어 상자) 받기: 모달 칩 탭 → 레어 상자 지급(슬롯) · 노드 claimed(✓ 완료) · 중복 수령 차단(claimed) · 지금 여기 핀 유지',
          'claimable' in ec['before']['cls'] and '레어 상자' in ec['before']['reward'] and ec['before']['chip'] == '받기!'
          and 'claimed' in ec['after']['cls'] and '✓ 완료' in ec['after']['chip'] and ec['after']['slots'][1] == 'rare' and ec['after']['dup']['ok'] is False and ec['st'] == 'claimed'
          and '지금 여기' in (ec['after']['here'] or '') and '705' in ec['after']['here'],
          ec)
    pg.reload(wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(500)
    pr = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); const r = S.trophyRoad();
      return { tr400: r.find((x) => x.id === 'tr400').state, tr700: r.find((x) => x.id === 'tr700').state, dup: S.claimTrophyRoad('tr400').reason, trophy: S.save.trophy,
        badgeHidden: document.getElementById('tro-badge').classList.contains('hidden'), tile: document.getElementById('tro-next').dataset.tr }; }""")
    check('E2 새로고침 후 수령 기록 영구 유지: tr400·tr700 claimed · 재수령 거부(claimed) · 트로피 705 · 스트립 미수령 배지 없음 · 타일 = tr800 다음 보상',
          pr['tr400'] == 'claimed' and pr['tr700'] == 'claimed' and pr['dup'] == 'claimed' and pr['trophy'] == 705 and pr['badgeHidden'] is True and pr['tile'] == 'tr800',
          pr)

    # ---------- F. 🔑 열쇠·상자 시트 ----------
    pg.evaluate("""() => { const S = window.__SR, sv = S.save; S.ui.closeTrophyRoad(); sv.keys = 1; sv.coins = 900;
      sv.chests.slots = [{ type: 'rare', state: 'unlocking', endsAt: Date.now() + 70000 }, { type: 'epic', state: 'locked', endsAt: 0 }, { type: 'wood', state: 'ready', endsAt: 0 }, null]; sv.chests.unlocking = 0;
      S.ui.refreshMenu(); document.getElementById('chest-tab').click(); }""")
    pg.wait_for_timeout(700)
    kc = pg.evaluate("""() => { const ov = document.getElementById('keychest'); const card = ov.querySelector('.kc-card'); const cc = getComputedStyle(card);
      const names = [...ov.querySelectorAll('.kcc-name')].map((e) => e.textContent.trim());
      return { open: !ov.classList.contains('hidden'), opacity: cc.opacity, bgc: cc.backgroundColor, bgImg: cc.backgroundImage.slice(0, 80), color: cc.color, radius: cc.borderRadius,
        names, txt: ov.innerText, overflow: card.scrollWidth - card.clientWidth, keys: document.getElementById('kc-keys').textContent, coins: document.getElementById('kc-coins').textContent,
        buy: document.getElementById('kc-buy').textContent, sizes: [...ov.querySelectorAll('.kc-chest')].map((c) => Math.round(c.getBoundingClientRect().width)) }; }""")
    old_hit = [p for p in ('나무 상자', '은 상자', '금 상자') if p in kc['txt']]
    check('F1 열쇠·상자 시트 등급명 통일: 카드 이름 = [%s] · 옛 이름(나무/은/금 상자) 0건 · 빈 칸 유지' % ', '.join(kc['names']),
          kc['open'] and kc['names'] == ['레어 상자', '에픽 상자', '일반 상자', '빈 칸'] and not old_hit and kc['keys'] == '1' and kc['coins'] == '900' and '400' in kc['buy'] and kc['overflow'] <= 0,
          {'names': kc['names'], 'old': old_hit, 'overflow': kc['overflow']})
    check('F2 시트 배경: 불투명(opacity %s · 배경색 %s) 다크 글래스 그라데이션 카드 — 흐릿한 반투명 해소' % (kc['opacity'], kc['bgc']),
          float(kc['opacity']) == 1 and kc['bgc'].startswith('rgb(') and 'gradient' in kc['bgImg'] and float(kc['radius'].replace('px', '')) >= 18,
          {'opacity': kc['opacity'], 'bgc': kc['bgc'], 'bg': kc['bgImg'], 'radius': kc['radius']})
    kcont = pg.evaluate(CONTRAST_JS, ['#keychest .kc-kicker', '#keychest .kc-head h2', '#keychest .kc-w span', '#keychest .kc-w b', '#keychest .kc-note', '#keychest .kcc-name',
                                      '#keychest .kcc-state', '#keychest .kcc-key', '#keychest .kc-close'])
    kmin = min(kcont, key=lambda x: x['ratio']) if kcont else None
    check('F3 열쇠·상자 시트 글씨 대비 ≥4.5:1 실측 (제목·지갑·안내·상자 이름·상태·열쇠 버튼) — 최소 %.2f:1 ("%s")' % (kmin['ratio'] if kmin else 0, kmin['txt'] if kmin else ''),
          bool(kcont) and kmin['ratio'] >= 4.5 and len(kcont) >= 9, {'min': kmin, 'n': len(kcont)})
    shot(pg, OUT + '/v12853-key-chest-390.png')
    # 확인 시트 · 개봉 모달 이름도 등급명으로 통일됐는지
    pg.click('#keychest .kcc-key[data-kc-key="0"]')
    pg.wait_for_timeout(300)
    cf = pg.evaluate("() => ({ title: document.getElementById('cc-title').textContent, ok: document.getElementById('cc-ok').textContent })")
    pg.click('#cc-ok')
    pg.wait_for_timeout(500)
    op = pg.evaluate("() => ({ title: document.getElementById('chest-title').textContent, open: !document.getElementById('chestopen').classList.contains('hidden'), keys: window.__SR.save.keys })")
    check('F4 확인 시트·개봉 모달 이름도 등급명 통일: "%s" → "%s" · 열쇠 -1(→%d)' % (cf['title'], op['title'], op['keys']),
          '레어 상자' in cf['title'] and '남음' in cf['title'] and '열쇠로 열기' in cf['ok'] and op['open'] and '레어 상자' in op['title'] and '열쇠로 열림' in op['title'] and op['keys'] == 0,
          {'cf': cf, 'op': op})
    pg.evaluate("() => { const b = document.getElementById('chest-ok'); if (b) b.click(); }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { const S = window.__SR; if (S.viewerState().open) document.getElementById('rv-close').click(); S.ui.closeKeyChest(); }")
    pg.wait_for_timeout(150)
    # 열린 일반(ready) 상자 제목도 '일반 상자'
    wd = pg.evaluate("""() => { const S = window.__SR; const slot = S.save.chests.slots[2]; const before = slot ? slot.type : null; S.ui.onChestTap(2); const t = document.getElementById('chest-title').textContent; const open = !document.getElementById('chestopen').classList.contains('hidden');
      document.getElementById('chest-ok').click(); if (S.viewerState().open) document.getElementById('rv-close').click(); return { before, t, open }; }""")
    check('F5 준비된 일반 상자 열기: 개봉 모달 제목이 등급명 "일반 상자"(옛 "나무 상자" 아님)', wd['before'] == 'wood' and wd['open'] and wd['t'].startswith('일반 상자'), wd)

    # ---------- G. 콘솔 · 한글 ----------
    alltxt = pg.evaluate("() => document.body.innerText")
    check('G1 콘솔 오류·페이지 예외 0 (390·320 전 흐름)', len(errs) == 0, errs[:6])
    check('G2 한글 깨짐 0(대체 문자 \ufffd 없음 · 화면 한글 정상 표시)', '\ufffd' not in (alltxt or '') and len(re.findall('[가-힣]', alltxt or '')) > 50, {'hangul': len(re.findall('[가-힣]', alltxt or ''))})
    br.close()

print('\n==== SUMMARY v%s (%s) ====' % (VER, 'live' if args.live else 'local'), flush=True)
print('pairs %d/%d' % (len(res) - len(fails), len(res)), flush=True)
print('fails', fails, flush=True)
rep = {'version': 'v' + VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'checks': res}
with open(os.path.join(OUT, 'verify-v12853%s.json' % ('-live' if args.live else '')), 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
ok = (not fails) and (not errs)
print('RESULT', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
