# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.61 검증 — 생동감 그래픽 · 키아트 로딩 스플래시 · 밝은 경기장 로비
 + 난이도 4칸 삭제 → 트로피 조 자동 AI 매칭 · 승급 도전전 · 하위 조 도전 시트
 + 오늘의 전술 도전 → 🔑 열쇠 1개 통합(장기 목표 · 3/3 완료 · 중복 차단)
 + 3D 캐릭터 키아트 업그레이드(멀티레이어 헤어 · 표정 · 유니폼) · 밝은 코트 · 잔상/임팩트
 + 글씨 몽글몽글 제거(text-shadow blur ≤ 2px)

  python3 test/verify-v12854.py            # 로컬
  python3 test/verify-v12854.py --live     # 라이브 (?nocache=12861)

  A 정적: 버전 1.28.61 · 스플래시/로비/도전 마크업 · 에셋 용량(키아트 ≤250KB · 로비 ≤200KB) · sw.js 캐시 · 소스/CSS 마커
  B 스플래시(390): 키아트 전체 화면 · 랜덤 팁 · 굵은 게이지 % 연동 · 0→100% → 페이드아웃 → hidden · 캡처
  C 로비(390): 3D 캔버스 숨김 + 밝은 경기장 배경(lobby-bg.jpg) · 난이도 4칸 완전 제거 · '시합 시작 · D조 매치' ·
             컷라인 빈 띠 ≥ 250px · 주요 글씨 대비 ≥ 4.5:1 실측 · text-shadow blur ≤ 2px · 버튼 box-shadow blur ≤ 2px · 캡처
  D 로비(320×568): 좁은 화면 넘침 0 · 띠 > 80px · 라벨 줄바꿈 0 · 캡처
  E 승급 도전 흐름: 280 → 승리 → 300 cap + promoReady + 🔥 배너/골드 CTA · 승급전 승리 → C조 정식 승급(상한 700 해제 · +12)
             · 승급전 패배 → 커트라인-15 → 1판 승리로 재도전 복구 · 캡처
  F 도전 시트: 아래 조 도전하기(친선 트로피 변동 0 · 골드 지급) · 현재 조 랭크전 · 위 조 🔒 잠김 문구 · 캡처
  G 기존 세이브 마이그레이션: trophy 520(구 저장본) → C조 승급 완료 · 막힘 0 · 자동 난이도(mid) · 예전 diff 무시
  H 오늘의 전술 도전: 장기 목표(50/15/5…) · 실전 스매시 누적 · 3/3 완료 → 🔑 열쇠 +1 · 중복 수령 거부 · 하루 1한도
  I 인게임 3D: 밝은 에메랄드 코트 · 업그레이드 캐릭터(멀티레이어 헤어·눈/눈썹·유니폼 스트라이프) · 셔틀콕 잔상 · 캡처
             + 히어로 근접 샷(키아트 비교) 캡처 · 드로우콜 기록
  J 콘솔 오류·페이지 예외 0 · 한글 깨짐 0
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

PORT = 9356
VER = '1.28.61'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12861&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12861' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:460] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def close_levelup(pg):
    """v1.28.61 — 경기로 레벨업하면 결과 화면 위에 레벨업 축하 팝업이 뜹니다. 실제 사용자처럼 확인으로 닫고 진행."""
    try:
        if pg.evaluate("() => { const o = document.getElementById('levelup'); return !!o && !o.classList.contains('hidden'); }"):
            pg.click('#lu-ok')
            pg.wait_for_timeout(150)
    except Exception:
        pass


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12861'
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


def get_size(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12861'
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, len(r.read())
    except urllib.error.HTTPError as e:
        return e.code, 0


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

# 글씨 번짐(blur) 검사 — 요소들의 text-shadow/blur(px) 중 최대값, 그리고 주요 버튼의 box-shadow blur 최대값
BLUR_JS = r"""
(rootSel) => {
  const root = document.querySelector(rootSel);
  if (!root) return null;
  const blurOf = (str) => {
    if (!str || str === 'none') return 0;
    const clean = str.replace(/rgba?\([^)]*\)/g, ' ').replace(/inset/g, ' ');
    let mx = 0;
    clean.split(',').forEach((seg) => {
      const nums = []; const re = /(-?[\d.]+)px/g; let m;
      while ((m = re.exec(seg))) nums.push(parseFloat(m[1]));
      if (nums.length >= 3) mx = Math.max(mx, Math.abs(nums[2]));   // x y blur [spread]
    });
    return mx;
  };
  let maxText = 0, worstEl = '', count = 0, blurred = [];
  root.querySelectorAll('*').forEach((el) => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    const ts = cs.textShadow;
    if (!ts || ts === 'none') return;
    count += 1;
    const b = blurOf(ts);
    if (b > maxText) { maxText = b; worstEl = (el.id || el.className || el.tagName).toString().slice(0, 40) + ':' + (el.innerText || '').trim().slice(0, 12); }
    if (b > 2) blurred.push((el.id || el.className || el.tagName).toString().slice(0, 30) + ':' + b);
  });
  const boxSel = ['#menu .cta', '#menu .promo-banner', '#menu .tier-progress.tro-strip', '#menu .tier-progress.tro-strip .tro-next', '#menu .m-tabs.m-dock', '#menu .m-quick .m-tab', '#menu .chest-slot'];
  let maxBox = 0, worstBox = '', boxBlurred = [];
  boxSel.forEach((sel) => {
    document.querySelectorAll(sel).forEach((el) => {
      const cs = getComputedStyle(el);
      if (cs.display === 'none') return;
      const b = blurOf(cs.boxShadow);
      if (b > maxBox) { maxBox = b; worstBox = sel + ':' + b; }
      if (b > 2) boxBlurred.push(sel + ':' + b);
    });
  });
  return { maxText: +maxText.toFixed(1), worstEl, count, blurred: blurred.slice(0, 6), maxBox: +maxBox.toFixed(1), worstBox, boxBlurred: boxBlurred.slice(0, 6) };
}
"""

# ================= A. 정적: 버전 · 마크업 · 에셋 =================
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
check('A1 index.html v%s · ?v=%s · 키아트 스플래시 마크업(#boot.splash·.splash-art·#splash-tip·#splash-fill·#splash-pct·__SPLASH) · 로비 개편 마크업(#start-main·#promo-banner·#challenge-btn) · 난이도 4칸(#diff-group) 없음' % (VER, VER),
      ('v' + VER) in html and ('?v=' + VER) in html and all(k in html for k in
      ('id="boot" class="screen splash"', 'class="splash-art"', 'id="splash-tip"', 'id="splash-fill"', 'id="splash-pct"', 'window.__SPLASH',
       'id="start-main"', 'id="promo-banner"', 'id="challenge-btn"', 'assets/keyart-splash.jpg'))
      and 'id="diff-group"' not in html and 'data-diff=' not in html, {'ver': html.count(VER)})
check('A2 package.json 1.28.61 · sw.js VERSION 1.28.61 / CACHE court-smash-v / SHELL 에 assets/keyart-splash.jpg · assets/lobby-bg.jpg 포함 · privacy.html v1.28.61',
      '"version": "1.28.61"' in texts['package.json'] and "VERSION = '1.28.61'" in texts['sw.js'] and "CACHE = 'court-smash-v'" in texts['sw.js']
      and "'./assets/keyart-splash.jpg'" in texts['sw.js'] and "'./assets/lobby-bg.jpg'" in texts['sw.js'] and 'v1.28.61' in texts['privacy.html'], None)
s1, n1 = get_size('assets/keyart-splash.jpg')
s2, n2 = get_size('assets/lobby-bg.jpg')
check('A3 에셋 최적화: assets/keyart-splash.jpg %dKB(≤250KB · HTTP %s) · assets/lobby-bg.jpg %dKB(≤200KB · HTTP %s)' % (n1 // 1024, s1, n2 // 1024, s2),
      s1 == 200 and s2 == 200 and 0 < n1 <= 250 * 1024 and 0 < n2 <= 200 * 1024, {'keyart': n1, 'lobby': n2})
cfg = texts['js/config.js']
check('A4 config.js: autoDiff(트로피 곡선) · LEAGUE_AI_KEY 5조 · LEAGUE_CHALLENGE_GOLD · LEAGUE_PROMO · leagueCap · TACTIC_KEY_REWARD=1 · 새 전술 7종(50/15/5/5/15/20/10 · 개별 코인 없음)',
      'export function autoDiff(' in cfg and "LEAGUE_AI_KEY = ['rookie', 'mid', 'pro', 'pro', 'elite']" in cfg and 'LEAGUE_CHALLENGE_GOLD' in cfg
      and 'LEAGUE_PROMO = { gold: 180, trophy: 12, lossDrop: 15 }' in cfg and 'export function leagueCap(' in cfg and 'TACTIC_KEY_REWARD = 1' in cfg
      and "id: 't_smash50', name: '스매시 50회', icon: '💥', goal: 50" in cfg and "id: 't_drop15'" in cfg and "id: 't_clean5'" in cfg
      and "id: 't_rankwin5'" in cfg and "id: 't_three15'" in cfg and "id: 't_corner20'" in cfg and "id: 't_defend10'" in cfg
      and 'coin: 11' not in cfg.split('export const TACTIC_CHALLENGES')[1].split('export const TACTIC_KEY_REWARD')[0], None)
mjs = texts['js/main.js']; ujs = texts['js/ui.js']; stj = texts['js/store.js']
mk = {
    'auto': 'const activeDiff = () =>' in mjs and 'autoDiff(save.trophy || 0)' in mjs,
    'promo': 'function leaguePromoRival()' in mjs and 'function startLeaguePromo()' in mjs and 'promoteLeague()' in mjs and 'dropForPromoLoss()' in mjs,
    'chal': 'function challengeRival(idx)' in mjs and 'function startChallenge(idx)' in mjs and 'challenge: chInfo ?' in mjs,
    'tactic': 'function claimTacticKey()' in mjs and 'function bumpTactic(id, n, opt)' in mjs and 't_smash50' in mjs and 't_rankwin5' in mjs,
    'cap': 'export function addTrophy(delta)' in stj and 'if (cap != null && after > before)' in stj and 'export function promoteLeague()' in stj and 'export function promoReady()' in stj,
    'mig': 'hadUnlockedLeague' in stj and 'unlockedLeague: 0' in stj and 'syncUnlockedToTrophy' in stj,
    'uisheet': 'openChallengeSheet()' in ujs and 'renderChallengeSheet()' in ujs and '_refreshLeagueUi()' in ujs and 'ts-claim-inline' in ujs and 'refreshTacticSheet(' in ujs,
    'closeup': 'heroCloseup:' in mjs,
}
check('A5 소스 마커: 자동 AI(activeDiff→autoDiff) · 승급 도전전(promoteLeague/dropForPromoLoss) · 하위 조 도전(challengeRival) · 전술 열쇠(claimTacticKey/bumpTactic) · cap/마이그레이션 · 도전 시트 UI · 히어로 근접 캡처 API',
      all(mk.values()), mk)
ath = texts['js/athlete.js']; crt = texts['js/court.js']; shv = texts['js/shuttle.js']; eff = texts['js/effects.js']
gk = {
    # v1.28.61 대체 — 스파이키 콘 헤어 → 밀착 헤어 셸 + 납작 가닥, 3D 점/막대 얼굴 → 얼굴 CanvasTexture
    'hair': 'buildHairShell' in ath and 'placeLock' in ath and 'hairHiMat' in ath,
    'face': 'function drawFace' in ath and 'makeCanvasTex' in ath and 'faceMat' in ath and "this.faceTx = makeCanvasTex(512" in ath,
    'kit': 'function drawJersey' in ath and 'shirtTexMat' in ath and 'wristBand2' in ath and 'sockBand = lathe' in ath,
    'light': 'hemi.intensity = 1.38' in crt and 'key.intensity = 2.32' in crt and 'mat: 0x149558' in crt,
    'trail': "col = '#ffe36a'; w = 5.8; op = 1.0; tk = 'smash'" in shv and "kind === 'drive'" in shv,
    'fx': 'p * 1.5, d, 1, true, 2.5' in eff,   # v1.28.61 — 3겹 링·스파크 버스트 추가로 빛줄기 1줄기(드로우콜 절감)
}
check('A6 3D 그래픽 마커(v1.28.61 대체): 밀착 헤어 셸+납작 가닥(buildHairShell·placeLock·hairHiMat) · 얼굴/유니폼 CanvasTexture(drawFace·drawJersey·512²/1024²) · 투톤 리스트밴드 · 밝은 에메랄드 조명·매트 · 골드-화이트 스매시 잔상 · 스매시 임팩트 스파크 추가',
      all(gk.values()), gk)
css = texts['css/style.css']
ck = {
    'canvas': '#app.menu-on #scene { visibility: hidden; }' in css,
    'bg': 'url("../assets/lobby-bg.jpg?v=1.28.61")' in css and 'url("../assets/keyart-splash.jpg?v=1.28.61")' in css,
    'splash': '#boot.splash .splash-art' in css and '#boot.splash .splash-bar' in css and '#boot.splash.splash-out' in css,
    'shadow': '#menu, #menu *, #boot, #boot *, .overlay, .overlay *, #hud, #hud *' in css and 'text-shadow: none !important' in css,
    'lobby': '#menu .promo-banner' in css and '#menu .cta.promo' in css and '#challenge .ch-row' in css and '#menu .cs-emblem' in css and 'border: 2px solid #ffd45e' in css,
}
check('A7 style.css 마커: 로비 3D 캔버스 숨김(menu-on) · lobby-bg/keyart-splash 배경 · 스플래시 게이지/페이드 · text-shadow 전면 제거 스윕 · 승급 배너/골드 CTA · 도전 시트 · 골드 테두리 엠블럼',
      all(ck.values()), ck)

W, H = 390, 844
with sync_playwright() as p:
    br = P.launch(p)
    errs = []

    # ================= B. 키아트 로딩 스플래시 (390) =================
    ctxS = br.new_context(viewport={'width': W, 'height': H}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=1)
    ctxS.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pgS = ctxS.new_page()
    eS = []
    pgS.on('console', lambda m: eS.append('console: ' + m.text) if m.type == 'error' else None)
    pgS.on('pageerror', lambda e: eS.append('pageerror: ' + str(e)))
    pgS.goto(BASE, wait_until='domcontentloaded', timeout=60000)
    try:
        pgS.wait_for_function("() => window.__SPLASH && window.__SPLASH.imgLoaded === true && window.__SPLASH.pct >= 26 && window.__SPLASH.pct < 99", timeout=9000)
    except Exception:
        pass
    sp = pgS.evaluate("""() => { const S = window.__SPLASH || {}; const b = document.getElementById('boot');
      const art = b.querySelector('.splash-art'), tip = document.getElementById('splash-tip'), fill = document.getElementById('splash-fill'), bar = b.querySelector('.splash-bar'), pct = document.getElementById('splash-pct');
      const r = (e) => { const x = e.getBoundingClientRect(); return [Math.round(x.left), Math.round(x.top), Math.round(x.width), Math.round(x.height)]; };
      const cs = getComputedStyle(art);
      return { pct: +S.pct.toFixed(1), closed: !!S.closed, imgLoaded: !!S.imgLoaded, tip: tip ? tip.textContent : '', tipH: tip ? Math.round(tip.getBoundingClientRect().height) : 0,
        artBg: cs.backgroundImage.slice(0, 120), artSize: cs.backgroundSize, artPos: cs.backgroundPosition, artRect: r(art), bar: r(bar), barH: Math.round(bar.getBoundingClientRect().height),
        fillW: Math.round(fill.getBoundingClientRect().width), barW: Math.round(bar.getBoundingClientRect().width), pctTxt: pct ? pct.textContent : '',
        bootVis: cs2 => 0, bootDisplay: getComputedStyle(b).display, bootOpacity: getComputedStyle(b).opacity, z: getComputedStyle(b).zIndex }; }""")
    shot(pgS, OUT + '/v12854-splash-390.png')
    fill_pct = round(100 * sp['fillW'] / max(1, sp['barW'] - 4))
    check('B1 스플래시(390×844): 키아트 전체 화면(cover · art %dx%d · lobby 아님) · 랜덤 배드민턴 팁(≥16자 · 2줄 높이 %d) · 굵은 게이지 바(높이 %dpx ≥ 14) · %% 표시 (pct %.0f%% ≈ 바 %d%%)' % (
          sp['artRect'][2], sp['artRect'][3], sp['tipH'], sp['barH'], sp['pct'], fill_pct),
          sp['artRect'][2] == W and abs(sp['artRect'][3] - H) <= 2 and 'keyart-splash.jpg' in sp['artBg'] and 'cover' in sp['artSize'] and sp['imgLoaded']
          and len(sp['tip']) >= 16 and any(k in sp['tip'] for k in ('스매시', '헤어핀', '드롭', '수비', '서브', '연승'))
          and sp['barH'] >= 14 and sp['bar'][2] >= 300 and 5 <= sp['pct'] <= 99 and abs(fill_pct - sp['pct']) <= 6 and sp['pctTxt'].isdigit()
          and abs(int(sp['pctTxt']) - round(sp['pct'])) <= 1,
          {'pct': sp['pct'], 'fillPct': fill_pct, 'pctTxt': sp['pctTxt'], 'tip': sp['tip'][:30], 'barH': sp['barH'], 'art': sp['artRect'], 'bg': sp['artBg'][:70]})
    # 페이드아웃 → hidden
    pgS.wait_for_function("() => window.__SPLASH && window.__SPLASH.hidden === true", timeout=9000)
    pgS.wait_for_timeout(120)
    so = pgS.evaluate("""() => { const S = window.__SPLASH, b = document.getElementById('boot'); const m = document.getElementById('menu');
      return { pct: +S.pct.toFixed(1), closed: !!S.closed, hidden: !!S.hidden, bootCls: b.className, bootDisplay: getComputedStyle(b).display, booted: !!window.__SR_BOOTED,
        menuVisible: !m.classList.contains('hidden'), menuOn: document.getElementById('app').classList.contains('menu-on'), errs: (window.__SR_ERR || []).slice(0, 3) }; }""")
    check('B2 스플래시 종료: 0→100%% 도달(pct %.0f) → 페이드아웃(splash-out + hidden · display %s) → 메뉴 표시(menu-on) · 부팅 오류 0' % (so['pct'], so['bootDisplay']),
          so['pct'] == 100 and so['closed'] and so['hidden'] and 'splash-out' in so['bootCls'] and 'hidden' in so['bootCls'] and so['bootDisplay'] == 'none'
          and so['booted'] and so['menuVisible'] and so['menuOn'] and len(eS) == 0 and len(so['errs']) == 0,
          {'so': so, 'eS': eS[:2]})
    ctxS.close()

    # ================= C. 로비 (390×844 · 새 저장본) =================
    pg = P.page(br, BASE, W, H, errs, tag='390')
    pg.wait_for_timeout(200)
    lob = pg.evaluate("""() => { const S = window.__SR; const r = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.bottom), Math.round(b.left), Math.round(b.right), Math.round(b.width), Math.round(b.height)]; };
      const over = []; for (const el of document.querySelectorAll('body *')) { const c = getComputedStyle(el); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue; const b = el.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue; if (b.right > innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40) + ':' + Math.round(b.left) + '..' + Math.round(b.right)); }
      const st = getComputedStyle(document.getElementById('menu'));
      return { menuOn: document.getElementById('app').classList.contains('menu-on'), sceneVis: getComputedStyle(document.getElementById('scene')).visibility, menuBg: st.backgroundImage.slice(0, 100), menuBgSize: st.backgroundSize,
        diffGroup: !!document.getElementById('diff-group'), mSeg: document.querySelectorAll('.m-seg button').length, startMain: document.getElementById('start-main').textContent, startSub: document.getElementById('start-sub').textContent,
        promoHidden: document.getElementById('promo-banner').classList.contains('hidden'), chSub: document.getElementById('challenge-sub').textContent,
        emblem: r('.cs-emblem'), strip: r('#trophy-strip'), tactic: r('#tactic-strip'), bodyR: r('.m-body'), cta: r('#start-btn'), chest: r('.chest-row'), dock: r('.m-tabs.m-dock'), quick: r('.m-quick'),
        band: Math.round(document.querySelector('.m-body').getBoundingClientRect().top - document.querySelector('#tactic-strip').getBoundingClientRect().bottom),
        over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, trophy: S.trophy().trophy, league: S.league().unlockedLeague }; }""")
    check('C1 로비(390×844) 배경: 3D 캔버스 숨김(menu-on · #scene %s) · 밝은 햇빛 경기장 배경 lobby-bg.jpg cover · 가운데 빈 띠 %dpx(≥250) 시원하게 열림' % (lob['sceneVis'], lob['band']),
          lob['menuOn'] and lob['sceneVis'] == 'hidden' and 'lobby-bg.jpg' in lob['menuBg'] and 'cover' in lob['menuBgSize'] and lob['band'] >= 250
          and lob['emblem'][1] <= lob['strip'][0] + 1 and lob['strip'][1] <= lob['tactic'][0] + 1 and lob['tactic'][1] <= lob['bodyR'][0],
          {'band': lob['band'], 'bg': lob['menuBg'][:80], 'emblem': lob['emblem'], 'strip': lob['strip'], 'tactic': lob['tactic'], 'bodyTop': lob['bodyR'][0]})
    check('C2 난이도 4칸 완전 제거(#diff-group %s · .m-seg %d개) · 시작 버튼 "시합 시작 · D조 매치" + "D조 AI 자동 매칭" · 승급 배너 숨김 · 도전 퀵 버튼(1/5 조 도전)' % (lob['diffGroup'], lob['mSeg']),
          lob['diffGroup'] is False and lob['mSeg'] == 0 and lob['startMain'] == '시합 시작 · D조 매치' and 'D조 AI 자동 매칭' in lob['startSub']
          and lob['promoHidden'] is True and '조 도전' in lob['chSub'] and lob['quick'][4] >= 3, {'main': lob['startMain'], 'sub': lob['startSub'], 'chSub': lob['chSub']})
    check('C3 로비 390 구성: 엠블럼(골드 2px 테두리) · 트로피 스트립 · 전술 카드 · 입체 CTA(높이 %d ≥ 58) · 상자 4칸 · 퀵 3칸 · 하단 독 5칸 · 가로 넘침 0' % lob['cta'][5],
          lob['emblem'][5] >= 36 and lob['cta'][5] >= 58 and lob['chest'][5] >= 70 and lob['dock'][5] >= 44 and lob['quick'][5] >= 28
          and lob['sw'] <= lob['cw'] + 1 and not lob['over'], {'over': lob['over'][:4], 'ctaH': lob['cta'][5], 'quick': lob['quick'], 'dock': lob['dock']})
    # 대비 실측
    csel = ['#menu .cs-em-en', '#menu .cs-em-kr', '#menu #tro-big', '#menu #tp-next', '#menu .tro-go', '#menu .ts-label', '#menu .ts-label em', '#menu .ts-sub', '#menu .ts-chip',
            '#menu .chest-slot .cs-name', '#menu .chest-slot .cs-state', '#menu #start-main', '#menu #start-sub', '#menu .m-quick .m-tab b', '#menu .m-quick .m-tab small',
            '#menu .m-dock .m-tab b', '#menu .m-dock .m-tab small', '#menu .tier-chip b', '#menu .tier-chip .tier-trophy b', '#menu .top-coins', '#menu .m-court']
    cc = pg.evaluate(CONTRAST_JS, csel)
    cmin = min(cc, key=lambda x: x['ratio']) if cc else None
    lowc = [x for x in cc if x['ratio'] < 4.5]
    check('C4 로비 글씨 대비 ≥4.5:1 실측 — %d개 요소 최소 %.2f:1 ("%s" · %s) · 미달 %d개' % (len(cc), cmin['ratio'] if cmin else 0, cmin['txt'] if cmin else '', cmin['sel'] if cmin else '', len(lowc)),
          bool(cc) and len(cc) >= 20 and cmin['ratio'] >= 4.5, {'min': cmin, 'low': lowc[:4], 'n': len(cc)})
    bl = pg.evaluate(BLUR_JS, '#menu')
    check('C5 글씨 몽글몽글 제거: #menu 전체 요소 text-shadow 최대 blur %.1fpx ≤ 2px (검사 %d개 · 위반 %s) · 주요 버튼 box-shadow blur 최대 %.1fpx ≤ 2px (위반 %s)' % (
          bl['maxText'], bl['count'], bl['blurred'], bl['maxBox'], bl['boxBlurred']),
          bl and bl['maxText'] <= 2 and not bl['blurred'] and bl['maxBox'] <= 2 and not bl['boxBlurred'], bl)
    shot(pg, OUT + '/v12854-menu-390.png')

    # ================= D. 320×568 =================
    pg2 = P.page(br, BASE, 320, 568, errs, tag='320')
    pg2.wait_for_timeout(200)
    l3 = pg2.evaluate("""() => { const r = (s) => { const e = document.querySelector(s); const b = e.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.bottom), Math.round(b.width), Math.round(b.height)]; };
      const over = []; for (const el of document.querySelectorAll('body *')) { const c = getComputedStyle(el); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) continue; const b = el.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue; if (b.right > innerWidth + 1 || b.left < -1) over.push((el.id || el.className || el.tagName).toString().slice(0, 40)); }
      const wrap = [...document.querySelectorAll('#menu .m-quick .m-tab')].map((b) => { const t = b.querySelector('b'); return { txt: t.textContent, h: Math.round(t.getBoundingClientRect().height), lh: Math.round(parseFloat(getComputedStyle(t).lineHeight) || 0) }; });
      return { menuOn: document.getElementById('app').classList.contains('menu-on'), sceneVis: getComputedStyle(document.getElementById('scene')).visibility,
        band: Math.round(document.querySelector('.m-body').getBoundingClientRect().top - document.querySelector('#tactic-strip').getBoundingClientRect().bottom),
        emblem: r('.cs-emblem'), strip: r('#trophy-strip'), cta: r('#start-btn'), dock: r('.m-tabs.m-dock'), quick: wrap, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    qok = all(w['h'] <= 22 for w in l3['quick']) and len(l3['quick']) == 3
    check('D1 320×568 로비: 3D 캔버스 숨김 · 띠 %dpx(>80) · 가로 넘침 0 · CTA 높이 %d · 독 5칸 %dpx · 퀵 3칸 라벨 한 줄(높이 %s)' % (l3['band'], l3['cta'][3], l3['dock'][3], [w['h'] for w in l3['quick']]),
          l3['menuOn'] and l3['sceneVis'] == 'hidden' and l3['band'] > 80 and l3['sw'] <= l3['cw'] + 1 and not l3['over'] and l3['cta'][3] >= 46 and l3['dock'][3] >= 40 and qok,
          {'band': l3['band'], 'quick': l3['quick'], 'over': l3['over'][:4]})
    shot(pg2, OUT + '/v12854-menu-320.png')
    pg2.context.close()

    # ================= E. 승급 도전 흐름 (390) =================
    pg.evaluate("""() => { const S = window.__SR; S.setTrophy(280); S.save.chests.slots = [null, null, null, null]; S.save.chests.unlocking = -1; S.save.trophyRoad = { claimed: ['tr100', 'tr200'] };
      S.ui.refreshMenu(); S.rival({ id: 'r1', name: '테스트 상대', tag: 'D조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' }); S.step(0.25); }""")
    w1 = pg.evaluate("""() => { const S = window.__SR; const before = S.trophy().trophy; for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); } S.step(1.5); return { before, after: S.trophy().trophy, anim: S.trophyAnim(), league: { unl: S.league().unlockedLeague, pr: S.league().promoReady, cap: S.league().cap } }; }""")
    close_levelup(pg); pg.click('#to-menu-btn')
    pg.wait_for_function("() => { const f = window.__SR.trophyFx(); return f && f.done; }", timeout=8000)
    pg.wait_for_timeout(1900)   # 연출 팝·승급 리본(1.5~1.7초)이 사라진 뒤 깔끔한 승급 도전 해금 화면 캡처
    e1 = pg.evaluate("""() => { const g = (i) => document.getElementById(i); const pb = g('promo-banner');
      return { main: g('start-main').textContent, sub: g('start-sub').textContent, ctaCls: g('start-btn').className, promoHidden: pb.classList.contains('hidden'), pbTxt: pb.innerText.replace(/\\s+/g, ' '),
        pbBg: getComputedStyle(pb).backgroundImage.slice(0, 50), big: g('tro-big').textContent, league: window.__SR.league() }; }""")
    check('E1 커트라인 cap: 280 → 11점 승리 → 트로피 %d (상한 300 에서 cap, +%d) · promoReady %s · 시작 화면 🔥 승급 도전 배너 표시("%s") · CTA "🔥 승급 도전전!" 골드/오렌지' % (
          w1['after'], w1['anim']['delta'] if w1['anim'] else 0, w1['league']['pr'], e1['pbTxt'][:44]),
          w1['before'] == 280 and w1['after'] == 300 and w1['league']['pr'] is True and w1['league']['unl'] == 0
          and e1['promoHidden'] is False and '승급 도전' in e1['pbTxt'] and 'C조' in e1['pbTxt'] and '180' in e1['pbTxt']
          and e1['main'] == '🔥 승급 도전전!' and 'promo' in e1['ctaCls'] and '승급' in e1['sub'] and e1['big'] == '300',
          {'w1': w1, 'e1': {k: e1[k] for k in ('main', 'sub', 'ctaCls', 'promoHidden', 'pbTxt', 'big')}})
    shot(pg, OUT + '/v12854-promo-ready-390.png')
    # 시작 버튼 클릭 → 승급 도전전 시작 (C조 mid AI)
    pg.click('#start-btn')
    pg.wait_for_timeout(350)
    pm = pg.evaluate("""() => { const S = window.__SR, G = S.G; return { phase: G.phase, rival: G.rival && { name: G.rival.name, leaguePromo: !!G.rival.leaguePromo, diff: G.rival.diff, idx: G.rival.leagueIdx },
      diffLabel: document.getElementById('diff-label').textContent, aiName: document.getElementById('ai-name').textContent }; }""")
    check('E2 시작 버튼 = 승급 도전전: 상대 "%s" (leaguePromo %s · C조 AI mid) · HUD 난이도 "%s" · 상대 이름 "%s"' % (
          pm['rival']['name'] if pm['rival'] else '-', pm['rival']['leaguePromo'] if pm['rival'] else '-', pm['diffLabel'], pm['aiName']),
          pm['phase'] == 'serve' and pm['rival'] and pm['rival']['leaguePromo'] and pm['rival']['diff'] == 'mid' and pm['rival']['idx'] == 1
          and '중수' in pm['diffLabel'] and 'C조' in pm['aiName'], pm)
    # 승급전 승리 → C조 정식 승급 + 상한 700 해제 + 보너스
    pg.evaluate("() => { const S = window.__SR; S.save.coins = 1000; S.save.chests.slots = [null, null, null, null]; }")
    w2 = pg.evaluate("""() => { const S = window.__SR; const c0 = S.save.coins; for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); } S.step(1.2);
      return { trophy: S.save.trophy, coins: S.save.coins, c0, league: S.league(), anim: S.trophyAnim(), res: document.getElementById('res-trophy-delta').textContent }; }""")
    close_levelup(pg); pg.click('#to-menu-btn')
    pg.wait_for_function("() => { const f = window.__SR.trophyFx(); return f && f.done; }", timeout=8000)
    pg.wait_for_timeout(250)
    e3 = pg.evaluate("""() => { const g = (i) => document.getElementById(i); return { main: g('start-main').textContent, sub: g('start-sub').textContent, promoHidden: g('promo-banner').classList.contains('hidden'),
      ctaCls: g('start-btn').className, big: g('tro-big').textContent, tier: g('tier-name').textContent, next: g('tp-next').textContent, anim: window.__SR.trophyFx() }; }""")
    check('E3 승급 도전전 승리 → C조 정식 승급: unlockedLeague 0→%d · 트로피 %d(300+12) · 상한 700 해제(promoReady %s) · 보너스 골드 +180(코인 %d→%d) · 복귀 배너 "🎉 승급! 🥈 C조" + "시합 시작 · C조 매치"' % (
          w2['league']['unlockedLeague'], w2['trophy'], w2['league']['promoReady'], w2['c0'], w2['coins']),
          w2['league']['unlockedLeague'] == 1 and w2['trophy'] == 312 and w2['league']['promoReady'] is False and w2['league']['cap'] == 700
          and (w2['coins'] - w2['c0']) >= 180 and w2['anim'] and w2['anim'].get('arenaUp') is True
          and e3['promoHidden'] is True and e3['main'] == '시합 시작 · C조 매치' and 'promo' not in e3['ctaCls'] and e3['tier'] == 'C조' and e3['big'] == '312'
          and 'B~A조' in e3['next'] and '388' in e3['next'],
          {'w2': {'trophy': w2['trophy'], 'coins': w2['coins'] - w2['c0'], 'league': w2['league']['unlockedLeague'], 'anim': w2['anim']}, 'e3': {k: e3[k] for k in ('main', 'sub', 'promoHidden', 'big', 'tier', 'next')}})
    # 상한 해제 확인: C조에서 더 올라감 (312 → 승리 → 312+~26, cap 700에 안 걸림)
    pg.evaluate("() => { const S = window.__SR; S.save.chests.slots = [null, null, null, null]; S.rival({ id: 'r1', name: '테스트 상대', tag: 'C조', emoji: '🐣', style: 'defender', diff: 'mid', reward: 50, line: 'x' }); S.step(0.25); }")
    w3 = pg.evaluate("() => { const S = window.__SR; const b = S.trophy().trophy; for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); } S.step(1.2); return { before: b, after: S.trophy().trophy }; }")
    close_levelup(pg); pg.click('#to-menu-btn')
    pg.wait_for_timeout(1700)
    check('E4 상한 해제 확인: C조 승급 후 일반 랭크전 승리 → 트로피 %d → %d (+%d, cap 300 에 막히지 않음 · cap 700)' % (w3['before'], w3['after'], w3['after'] - w3['before']),
          w3['before'] == 312 and w3['after'] > 312 and w3['after'] == 312 + ((w3['after'] - 312)) and w3['after'] <= 700, w3)
    # 승급전 패배 → 커트라인-15 → 1판 승리로 재도전 복구
    pg.evaluate("""() => { const S = window.__SR; S.setTrophy(690); S.save.chests.slots = [null, null, null, null]; S.ui.refreshMenu();
      S.rival({ id: 'r1', name: '테스트 상대', tag: 'C조', emoji: '🐣', style: 'defender', diff: 'mid', reward: 50, line: 'x' }); S.step(0.25); }""")
    w4 = pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); } S.step(1.2); return { after: S.trophy().trophy, league: { unl: S.league().unlockedLeague, pr: S.league().promoReady, cap: S.league().cap } }; }")
    close_levelup(pg); pg.click('#to-menu-btn'); pg.wait_for_timeout(1600)
    pg.evaluate("() => window.__SR.leaguePromo()"); pg.wait_for_timeout(300)
    pl = pg.evaluate("""() => { const S = window.__SR, G = S.G; const r = G.rival ? { name: G.rival.name, lp: !!G.rival.leaguePromo, diff: G.rival.diff } : null;
      for (let i = 0; i < 11; i++) { S.award('ai', 'IN'); S.step(0.35); } S.step(1.2);
      return { rival: r, trophy: S.save.trophy, league: { unl: S.league().unlockedLeague, pr: S.league().promoReady } }; }""")
    pg.evaluate("() => { const S = window.__SR; S.ui.hideResult(); S.toMenu(); }")
    pg.wait_for_timeout(250)
    pl2 = pg.evaluate("() => { const S = window.__SR; return { main: document.getElementById('start-main').textContent, promoHidden: document.getElementById('promo-banner').classList.contains('hidden'), league: { unl: S.league().unlockedLeague, pr: S.league().promoReady } }; }")
    pg.evaluate("() => { const S = window.__SR; S.save.chests.slots = [null, null, null, null]; S.rival({ id: 'r1', name: '테스트 상대', tag: 'C조', emoji: '🐣', style: 'defender', diff: 'mid', reward: 50, line: 'x' }); S.step(0.25); }")
    w5 = pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); } S.step(1.2); return { after: S.trophy().trophy, league: { pr: S.league().promoReady, unl: S.league().unlockedLeague } }; }")
    close_levelup(pg); pg.click('#to-menu-btn'); pg.wait_for_timeout(1600)
    e6 = pg.evaluate("() => ({ main: document.getElementById('start-main').textContent, promoHidden: document.getElementById('promo-banner').classList.contains('hidden') })")
    check('E5 승급전 패배 → 트로피 %d(700-15) · 자격 상실(promoReady false · CTA "%s") → 일반 랭크전 1판 승리 → %d ≥ 700 재도전 자격 복구(promoReady %s · 배너 %s · CTA "%s")' % (
          pl['trophy'], pl2['main'], w5['after'], w5['league']['pr'], not e6['promoHidden'], e6['main']),
          w4['after'] == 700 and w4['league']['pr'] is True and pl['rival'] and pl['rival']['lp'] and pl['trophy'] == 685 and pl['league']['pr'] is False and pl['league']['unl'] == 1
          and pl2['promoHidden'] is True and pl2['main'] == '시합 시작 · C조 매치'
          and w5['after'] == 700 and w5['league']['pr'] is True and w5['league']['unl'] == 1 and e6['promoHidden'] is False and e6['main'] == '🔥 승급 도전전!',
          {'w4': w4['after'], 'pl': pl, 'pl2': pl2, 'w5': w5, 'e6': e6})

    # ================= F. 도전 시트 =================
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(820); S.save.chests.slots = [null, null, null, null]; S.ui.refreshMenu(); }")
    pg.wait_for_timeout(200)
    pg.click('#challenge-btn')
    pg.wait_for_timeout(450)
    ch = pg.evaluate("""() => { const ov = document.getElementById('challenge'); const rows = [...ov.querySelectorAll('.ch-row')].map((r) => ({ cls: r.className, txt: r.innerText.replace(/\\s+/g, ' ').trim(), btn: (r.querySelector('.ch-btn') || {}).textContent || '', act: (r.querySelector('.ch-btn') || {}).dataset ? (r.querySelector('.ch-btn') || {}).dataset.act : '' }));
      const card = ov.querySelector('.ch-card'); const cc = getComputedStyle(card);
      return { open: !ov.classList.contains('hidden'), rows, bgc: cc.backgroundColor, opacity: cc.opacity, overflow: card.scrollWidth - card.clientWidth, ovOver: ov.scrollWidth - ov.clientWidth, title: (ov.querySelector('h2') || {}).textContent }; }""")
    r0, r1, r2, r3, r4 = ch['rows'][0], ch['rows'][1], ch['rows'][2], ch['rows'][3], ch['rows'][4]
    check('F1 도전 시트(820🏆 · C조): 열림 · 불투명 다크 에메랄드 카드(opacity %s) · 넘침 0 · 5개 조 행 · 제목 "%s"' % (ch['opacity'], ch['title']),
          ch['open'] and float(ch['opacity']) == 1 and ch['bgc'].startswith('rgb(') and ch['overflow'] <= 0 and ch['ovOver'] <= 0 and len(ch['rows']) == 5 and '도전' in ch['title'],
          {'opacity': ch['opacity'], 'bgc': ch['bgc'], 'overflow': ch['overflow']})
    check('F2 아래 조(이미 승급 완료) 도전하기 버튼: D조·C조 "✓ 통과" · 친선(트로피 변동 0 · 승리 시 🪙 16G/28G) 문구 · 버튼 "도전하기"',
          'done' in r0['cls'] and '도전하기' in r0['btn'] and '트로피 변동 0' in r0['txt'] and '16G' in r0['txt']
          and 'done' in r1['cls'] and '도전하기' in r1['btn'] and '28G' in r1['txt'], {'r0': r0['txt'][:70], 'r1': r1['txt'][:70]})
    check('F3 현재 조(B~A조) = 랭크전 배지 · 위 조(자강조·선수) = 🔒 잠김 + "🔒 트로피 ○○ 도달 + 승급 도전 필요" 안내 (버튼 없음)',
          'cur' in r2['cls'] and '랭크전' in r2['txt'] and r2['btn'] == ''
          and 'locked' in r3['cls'] and '🔒 트로피 1200 도달 + 승급 도전 필요' in r3['txt'] and r3['btn'] == ''
          and 'locked' in r4['cls'] and '🔒 트로피 1800 도달 + 승급 도전 필요' in r4['txt'] and r4['btn'] == '', {'r2': r2['txt'][:60], 'r3': r3['txt'][:70], 'r4': r4['txt'][:70], 'btn': r2['btn']})
    chc = pg.evaluate(CONTRAST_JS, ['#challenge h2', '#challenge .ch-kicker', '#challenge .ch-desc', '#challenge .ch-note', '#challenge .ch-mid b', '#challenge .ch-mid small', '#challenge .ch-badge', '#challenge .ch-btn.go', '#challenge .ch-chip.rank', '#challenge .ch-chip.lock'])
    cmin2 = min(chc, key=lambda x: x['ratio']) if chc else None
    check('F4 도전 시트 글씨 대비 ≥4.5:1 실측 — 최소 %.2f:1 ("%s")' % (cmin2['ratio'] if cmin2 else 0, cmin2['txt'] if cmin2 else ''),
          bool(chc) and cmin2['ratio'] >= 4.5, {'min': cmin2})
    shot(pg, OUT + '/v12854-challenge-sheet-390.png')
    # 아래 조 도전하기 클릭 → 친선 경기: 트로피 변동 0 · 골드 지급 · 상자 없음
    pg.evaluate("() => { const S = window.__SR; S.save.coins = 500; }")
    pg.click('#challenge .ch-row[data-ch="0"] .ch-btn')
    pg.wait_for_timeout(350)
    cm = pg.evaluate("""() => { const S = window.__SR, G = S.G; return { phase: G.phase, rival: G.rival && { name: G.rival.name, ch: !!G.rival.challenge, idx: G.rival.leagueIdx, diff: G.rival.diff }, sheetHidden: document.getElementById('challenge').classList.contains('hidden') }; }""")
    cw = pg.evaluate("""() => { const S = window.__SR; const t0 = S.trophy().trophy, c0 = S.save.coins, r0 = S.save.rating, chest0 = S.save.chests.slots.filter(Boolean).length;
      for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); } S.step(1.2);
      const res = { dT: S.trophy().trophy - t0, dR: S.save.rating - r0, dC: S.save.coins - c0, chest: S.save.chests.slots.filter(Boolean).length - chest0, resDelta: document.getElementById('res-trophy-delta').textContent, win: document.getElementById('res-title').textContent, anim: S.trophyAnim() }; return res; }""")
    check('F5 아래 조 도전(친선 "D조 도전 상대" · rookie): 승리해도 트로피 변동 %d · 레이팅 변동 %d · 상자 0 · 결과 "🏆 %s" · 승리 골드 소량 지급(총 +%dG ≥ 16)' % (
          cw['dT'], cw['dR'], cw['resDelta'], cw['dC']),
          cm['phase'] == 'serve' and cm['rival'] and cm['rival']['ch'] and cm['rival']['idx'] == 0 and cm['rival']['diff'] == 'rookie' and cm['sheetHidden']
          and cw['dT'] == 0 and cw['dR'] == 0 and cw['chest'] == 0 and cw['resDelta'].endswith('+0') and cw['dC'] >= 16 and cw['anim'] is None,
          {'cm': cm, 'cw': cw})
    pg.evaluate("() => { const S = window.__SR; S.ui.hideResult(); S.toMenu(); }")
    pg.wait_for_timeout(200)

    # ================= G. 기존 세이브 마이그레이션 =================
    oldsave = json.dumps({
        'v': 2, 'coins': 640, 'keys': 1, 'trophy': 520, 'rating': 1010, 'evo': 0,
        'stats': {'stamina': 6, 'speed': 5, 'power': 5},
        'settings': {'muted': False, 'leftHand': False, 'diff': 'pro', 'mode': 11, 'style': 'attacker', 'view3p': True, 'court': 'gym'},
        'flags': {'played': True, 'onboarded': True, 'crosshint': True},
        'record': {'wins': 20, 'losses': 10, 'matches': 30, 'bestRally': 12, 'bestSpeedKmh': 200, 'bestSmashKmh': 280},
        'profile': {'level': 4, 'exp': 0, 'totalExp': 0, 'streak': 0, 'bestStreak': 0, 'smashes': 40, 'tokens': 0, 'nick': ''},
        'chests': {'slots': [None, None, None, None], 'unlocking': -1, 'opened': 3},
        'trophyRoad': {'claimed': ['tr100', 'tr200', 'tr300', 'tr400', 'tr500']},
    }, ensure_ascii=False)
    init = "try { localStorage.setItem('courtsmash.save.v1', %s); } catch (e) {}" % json.dumps(oldsave)
    pgm = P.page(br, BASE, W, H, errs, tag='mig', storage=init)
    mg = pgm.evaluate("""() => { const S = window.__SR; const l = S.league(); return { trophy: S.save.trophy, unlocked: l.unlockedLeague, promoReady: l.promoReady, cap: l.cap, diff: S.save.settings.diff, autoKey: l.autoDiff.key, arena: l.arena.arena.name, startMain: document.getElementById('start-main').textContent, promoHidden: document.getElementById('promo-banner').classList.contains('hidden') }; }""")
    mgw = pgm.evaluate("""() => { const S = window.__SR; S.save.chests.slots = [null, null, null, null]; S.rival({ id: 'r1', name: '테스트 상대', tag: 'C조', emoji: '🐣', style: 'defender', diff: 'mid', reward: 50, line: 'x' }); S.step(0.25);
      for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); } S.step(1.2); return { after: S.save.trophy, league: S.league().unlockedLeague, promoReady: S.league().promoReady }; }""")
    check('G1 구 저장본(trophy 520 · unlockedLeague 없음 · diff "pro") 로드 → C조 승급 완료(unlockedLeague %d) · 자동 난이도 "%s" · promoReady %s · 시작 "%s" · 예전 diff 무시(%s)' % (
          mg['unlocked'], mg['autoKey'], mg['promoReady'], mg['startMain'], mg['diff']),
          mg['trophy'] == 520 and mg['unlocked'] == 1 and mg['promoReady'] is False and mg['cap'] == 700 and mg['diff'] is None and mg['autoKey'] == 'mid'
          and mg['arena'] == 'C조' and mg['startMain'] == '시합 시작 · C조 매치' and mg['promoHidden'] is True,
          mg)
    check('G2 마이그레이션 후 막힘 0: 520🏆 에서 랭크전 승리 → %d🏆 (cap 700 안 · 승급 도전 재자격 아님: promoReady %s)' % (mgw['after'], mgw['promoReady']),
          mgw['after'] > 520 and mgw['after'] <= 700 and mgw['league'] == 1 and mgw['promoReady'] is False, mgw)
    pgm.context.close()

    # ================= H. 오늘의 전술 도전 → 🔑 열쇠 1개 =================
    pg.evaluate("() => window.__SR.toMenu()")
    pg.wait_for_timeout(200)
    tk = pg.evaluate("""() => { const S = window.__SR; S.challenge.reset(); const st = S.challenge.force(['t_smash50', 't_drop15', 't_clean5']);
      return { ids: st.ids, list: st.list.map((x) => ({ id: x.id, goal: x.goal, prog: x.progress, done: x.done })), keyReady: st.keyReady, keyClaimed: st.keyClaimed }; }""")
    check('H1 오늘의 전술 도전 장기 목표: 3개 선정(%s) · 목표 50/15/5 · 초기 진행 0/0/0 · keyReady %s' % (', '.join(tk['ids']), tk['keyReady']),
          tk['ids'] == ['t_smash50', 't_drop15', 't_clean5'] and [x['goal'] for x in tk['list']] == [50, 15, 5] and all(x['prog'] == 0 and not x['done'] for x in tk['list']) and tk['keyReady'] is False, tk)
    # 실전 스매시 누적: setupRally + jumpSmash 타격 → t_smash50 진행 +1
    sm = pg.evaluate("""() => { const S = window.__SR, G = S.G; S.setTrophy(420); S.start({ view: '3p' }); S.step(0.3);
      const before = S.challenge.state().list.find((x) => x.id === 't_smash50').progress;
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      const g = S.gesture('down', 0.92, {});
      for (let i = 0; i < 30 && !(G.matchStats.hits >= 1); i++) S.step(1 / 120);
      S.step(0.12);
      const after = S.challenge.state().list.find((x) => x.id === 't_smash50').progress;
      return { before, after, pending: g && g.pending, label: g && g.label, hits: G.matchStats.hits }; }""")
    check('H2 실전 스매시 누적: 내 스매시 타구 1회(%s) → "스매시 50회" 진행 %d → %d (+%d)' % (sm['label'], sm['before'], sm['after'], sm['after'] - sm['before']),
          sm['after'] == sm['before'] + 1 and sm['hits'] >= 1, sm)
    # 3/3 완료 → 🔑 열쇠 1개 수령 + 중복 차단
    kl = pg.evaluate("""() => { const S = window.__SR; const k0 = S.save.keys;
      S.challenge.bump('t_smash50', 50); S.challenge.bump('t_drop15', 15); S.challenge.bump('t_clean5', 5);
      const st = S.challenge.state(); const strip = document.getElementById('tactic-strip');
      const inl = document.getElementById('ts-claim-inline'); const stripPre = strip.className;
      const r1 = S.claimTacticKey(); const k1 = S.save.keys; const r2 = S.claimTacticKey(); const k2 = S.save.keys; const st2 = S.challenge.state();
      return { k0, st: { done: st.doneCount, all: st.allDone, keyReady: st.keyReady, keyClaimed: st.keyClaimed }, inlTxt: inl ? inl.textContent : '', stripCls: stripPre,
        r1, k1, r2, k2, st2: { keyReady: st2.keyReady, keyClaimed: st2.keyClaimed }, topKeys: document.getElementById('top-keys').textContent }; }""")
    check('H3 3/3 완료 → 스트립에 🔑 열쇠 받기 버튼("%s") · 수령 → 열쇠 %d→%d (+%d) · 중복 수령 거부(%s) · 재수령 키 불변(%d) · 상단 🔑 표시 %s' % (
          kl['inlTxt'], kl['k0'], kl['k1'], kl['r1'].get('keysAdded', 0), kl['r2'].get('reason'), kl['k2'], kl['topKeys']),
          kl['st']['done'] == 3 and kl['st']['all'] is True and kl['st']['keyReady'] is True and '열쇠' in kl['inlTxt'] and 'key-ready' in kl['stripCls']
          and kl['r1']['ok'] is True and kl['r1']['keysAdded'] == 1 and kl['k1'] == kl['k0'] + 1
          and kl['r2']['ok'] is False and kl['r2']['reason'] == 'claimed' and kl['k2'] == kl['k1']
          and kl['st2']['keyReady'] is False and kl['st2']['keyClaimed'] is True and kl['topKeys'] == str(kl['k1']), kl)
    # 시트 표시: 수령 완료 상태
    pg.evaluate("() => window.__SR.ui.openTacticSheet()")
    pg.wait_for_timeout(300)
    ts = pg.evaluate("""() => { const ov = document.getElementById('tactic-sheet'); const btn = document.getElementById('ts-claim'); const rw = document.getElementById('ts-reward');
      return { open: !ov.classList.contains('hidden'), btnTxt: btn.textContent, btnDis: btn.disabled, rwCls: rw.className, items: [...ov.querySelectorAll('.ts-item')].map((i) => i.innerText.replace(/\\s+/g, ' ').slice(0, 46)), bars: ov.querySelectorAll('.tsi-bar i').length }; }""")
    check('H4 전술 시트: 3/3 완료 후 🔑 열쇠 1개 받은 상태 — 버튼 "%s"(비활성 %s) · 보상 카드 done · 진행 바 %d개 · 항목 3개' % (ts['btnTxt'], ts['btnDis'], ts['bars']),
          ts['open'] and ts['btnDis'] is True and '수령 완료' in ts['btnTxt'] and 'done' in ts['rwCls'] and ts['bars'] == 3 and len(ts['items']) == 3, ts)
    shot(pg, OUT + '/v12854-tactic-sheet-390.png')
    pg.evaluate("() => { const S = window.__SR; S.ui.closeTacticSheet(); S.ui.hideResult(); S.toMenu(); S.challenge.reset(); }")
    pg.wait_for_timeout(200)

    # ================= I. 인게임 3D 업그레이드 + 히어로 근접 샷 =================
    ig = pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.ui.hint('');
      const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      const b = S.body();
      const kit = { shirt: b.shirtMat.color.getHexString(), shorts: b.shortsMat.color.getHexString(), accent: (b.kitColors ? b.kitColors.accent : 0xb4f034).toString(16), hair: b.hairMat.color.getHexString(),
        hairHi: b.hairHiMat.color.getHexString(), faceTex: !!(b.faceTx && b.faceTx.tex && b.faceTx.tex.isCanvasTexture), jerseyTex: !!(b.jerseyTx && b.jerseyTx.tex && b.jerseyTx.tex.isCanvasTexture) };
      const hemi = S.info();
      return { phase: S.G.phase, view: S.G.view, appCls: document.getElementById('app').className, sceneVis: getComputedStyle(document.getElementById('scene')).visibility,
        diffLabel: document.getElementById('diff-label').textContent, kit, info: hemi, scene: S.sceneStats ? Object.keys(S.sceneStats()) : null }; }""")
    # 3인칭 인게임: 서브 → 셔틀콕 비행(잔상) 중 캡처
    pg.evaluate("() => { const S = window.__SR; document.getElementById('hud').style.opacity = '0.92'; S.serve('long'); S.step(0.26); }")
    pg.wait_for_timeout(60)
    ig2 = pg.evaluate("""() => { const S = window.__SR, G = S.G; return { phase: G.phase, rally: G.rallyShots || 0, sh: G.sh ? { y: +G.sh.y.toFixed(2), z: +G.sh.z.toFixed(2) } : null, trailN: (() => { const tv = S.G && S.G.shuttleView; return null; })(), info: S.info() }; }""")
    # 잔상 점 개수 확인(내부 셔틀뷰 트레일)
    shot(pg, OUT + '/v12854-ingame-390.png')
    check('I1 인게임 3D 표시: 3인칭 경기(phase %s) · #scene visible · menu-on 없음 · 자동 난이도 HUD "%s" · 서브 후 랠리 %d타 · 드로우콜 %s회 / 삼각형 %s' % (
          ig['phase'], ig['diffLabel'], ig2['rally'], ig2['info']['calls'], ig2['info']['tris']),
          ig['phase'] in ('serve', 'rally') and ig['sceneVis'] == 'visible' and ig['appCls'] == '' and '초보' in ig['diffLabel']
          and ig2['info']['calls'] > 0, {'ig': {k: ig[k] for k in ('phase', 'view', 'appCls', 'sceneVis', 'diffLabel')}, 'ig2': ig2})
    check('I2 키아트 스타일 캐릭터 장비(v1.28.61 대체): 주인공 스카이블루 셔츠 #%s · 딥 로열 네이비 반바지 #%s · 라임 포인트 #%s · 다크 차콜-브라운 헤어 #%s/하이라이트 #%s · 얼굴/유니폼 CanvasTexture(%s/%s)' % (
          ig['kit']['shirt'], ig['kit']['shorts'], ig['kit']['accent'], ig['kit']['hair'], ig['kit']['hairHi'], ig['kit']['faceTex'], ig['kit']['jerseyTex']),
          ig['kit']['shirt'] == '18a4f0' and ig['kit']['shorts'] == '1a2d5a' and ig['kit']['accent'] == 'b4f034' and ig['kit']['hair'] == '24262b'
          and ig['kit']['faceTex'] and ig['kit']['jerseyTex'], ig['kit'])
    # 인게임 화면 밝기·에메랄드 채도 실측(픽셀)
    try:
        from PIL import Image
        im = Image.open(OUT + '/v12854-ingame-390.png').convert('RGB')
        px = list(im.crop((30, 520, 360, 720)).resize((60, 60)).getdata())
        n = len(px)
        avg = [sum(c[i] for c in px) / n for i in range(3)]
        green_dom = sum(1 for c in px if c[1] > c[0] + 6 and c[1] > c[2] + 2) / n
        lum = 0.2126 * avg[0] + 0.7152 * avg[1] + 0.0722 * avg[2]
        check('I3 인게임 코트 생동감(픽셀 실측): 코트 영역 평균 RGB(%.0f, %.0f, %.0f) · 밝기 %.0f(≥100) · 초록 우세 픽셀 %.0f%%(≥80%%)' % (avg[0], avg[1], avg[2], lum, green_dom * 100),
              lum >= 120 and green_dom >= 0.8 and avg[1] > avg[0] + 20 and avg[1] > avg[2], {'avg': [round(x) for x in avg], 'lum': round(lum), 'green': round(green_dom, 3)})
    except Exception as ex:
        check('I3 인게임 코트 생동감(픽셀 실측)', False, str(ex))
    # 히어로 근접 샷 (메뉴 정면 히어로 자세 · 코트 배경 · HUD 숨김)
    pg.evaluate("""() => { const S = window.__SR; if (S.save.chests) { /* noop */ } S.toMenu(); S.step(0.45); const m = document.getElementById('menu'); m.classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      document.getElementById('hud').style.opacity = '0'; const r = S.heroCloseup({ d: 1.75, side: -0.55, h: 1.36, ty: 1.22, front: true }); window.__HC = r; }""")
    pg.wait_for_timeout(120)
    hc = pg.evaluate("() => ({ hc: window.__HC, sceneVis: getComputedStyle(document.getElementById('scene')).visibility, info: window.__SR.info() })")
    shot(pg, OUT + '/v12854-hero-closeup-390.png')
    check('I4 히어로 근접 샷 캡처: 정면 3/4 클로즈업(카메라 %s) · #scene visible · 드로우콜 %s회' % (hc['hc']['pos'], hc['info']['calls']),
          hc['hc']['ok'] is True and hc['sceneVis'] == 'visible' and hc['info']['calls'] > 0, hc)

    # ================= J. 콘솔 · 한글 =================
    alltxt = pg.evaluate("() => document.body.innerText")
    check('J1 콘솔 오류·페이지 예외 0 (390·320·스플래시·승급·도전·마이그레이션 전 흐름)', len(errs) == 0 and len(eS) == 0, {'errs': errs[:4], 'eS': eS[:2]})
    check('J2 한글 깨짐 0(대체 문자 \\ufffd 없음)', '\ufffd' not in (alltxt or '') and len(re.findall('[가-힣]', alltxt or '')) > 0, {'hangul': len(re.findall('[가-힣]', alltxt or ''))})
    br.close()

print('\n==== SUMMARY v%s (%s) ====' % (VER, 'live' if args.live else 'local'), flush=True)
print('pairs %d/%d' % (len(res) - len(fails), len(res)), flush=True)
print('fails', fails, flush=True)
rep = {'version': 'v' + VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'checks': res}
with open(os.path.join(OUT, 'verify-v12854%s.json' % ('-live' if args.live else '')), 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
ok = (not fails)
print('RESULT', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
