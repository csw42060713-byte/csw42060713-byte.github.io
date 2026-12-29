# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.67 검증 — 레벨 곡선 개편 · 5레벨 🔑 마일스톤 열쇠 · 레벨업 축하 팝업 · 초반 이동속도/초보 템포.

  · 레벨 경험치 곡선: expFor = 120 + 28 × level^1.65  (Lv.1→2 = 148 · Lv.2→3 = 208 · Lv.5 = 519 · Lv.10 = 1,371 · Lv.20 = 4,045 · Lv.49 = 17,338 · Lv.1→50 총합 332,907)
  · 5레벨 마일스톤 🔑 열쇠: LEVEL.keysFor(level) — level % 5 === 0 → 1개, level === 50 → 3개, 그 외 0
  · addExp: store.js addKeys() 로 레벨마다 열쇠 지급(다중 레벨업 시 지나간 마일스톤 모두 합산 · 중복 0) · levelUps 각 원소에 keys 필드
  · 레벨업 축하 팝업(#levelup): LV X → LV Y · 골드 총합 · 스킬 조각(이름·개수) · 🔑 열쇠 강조 배지(+1/+3) · 다음 🔑 마일스톤 안내 · 확인 버튼
  · 결과 요약(#res-progress)에 🔑 열쇠 +N 칩 · 강화 화면 레벨 바 아래 다음 🔑 힌트
  · 초반 이동 속도 상향: fx(s).moveSpeed = 4.05 + spd×0.115 (spd 5 → 4.63 m/s · spd 20 → 6.35 m/s)
  · 초보(D조) 템포 정속 통일: DIFF.rookie.tempo 0.82 → 1.0 (초보 배려 수치는 유지)

  python3 test/verify-v12861.py            # 로컬
  python3 test/verify-v12861.py --live     # 라이브 (?nocache=12867)

  A 정적: 버전 1.28.67 · config/progress/ui/css/index 마커 · 구 브랜드 0 · 회귀 테스트 버전 참조
  B 수치: 곡선 목표값 · keysFor/nextKeyLevel · moveSpeed(4.63/6.35) · rookie tempo 1.0
  C addExp: Lv.1→2 · Lv.4→6(열쇠 +1) · Lv.9→16(열쇠 +2) · Lv.49→50(열쇠 +3) · 중복 0 · 만렙 초과 0
  D 실전 정산: 일반 승리 Lv.1→2 1~2판 (settleMatch) · 강한 승리 1판 · 보통 승리 2판
  E 팝업: 실제 경기 종료 → 결과 → 레벨업 팝업(Lv.4→5 🔑 +1) · 비마일스톤(Lv.1→2) · 다중(Lv.9→16 🔑 +2) · 만렙(Lv.49→50 🔑 +3) · 확인 버튼 닫기 · 390/320 넘침·잘림 0 · v12861-*.png
  F 강화 화면 다음 🔑 힌트 · 콘솔 오류 0 · 한글 깨짐 0
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9362
VER = '1.28.67'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12867&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12867' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:560] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12867'
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read().decode('utf-8', 'replace')


def shot(pg, path):
    try:
        pg.screenshot(path=path)
    except Exception:
        pass


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/main.js', 'js/config.js', 'js/progress.js', 'js/ui.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, mn, cfg, prg, uij, pkg, prv = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/main.js'],
                                            texts['js/config.js'], texts['js/progress.js'], texts['js/ui.js'],
                                            texts['package.json'], texts['privacy.html'])
check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION/CACHE · privacy.html · css 에셋 쿼리' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('assets/lobby-bg.jpg?v=' + VER) in css and ('assets/keyart-splash.jpg?v=' + VER) in css
      and ('"version": "%s"' % VER) in pkg and ("VERSION = '%s'" % VER) in sw and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in prv,
      {'ver': html.count(VER)})

mk_c = {
    'expFor': 'expFor(level) { return Math.round(120 + 28 * Math.pow(Math.max(1, level), 1.65)); }' in cfg,
    'keyEvery': 'keyMilestoneEvery: 5,' in cfg,
    'keysFor_max3': 'if (lv === LEVEL.MAX) return 3;' in cfg and 'return lv % LEVEL.keyMilestoneEvery === 0 ? 1 : 0;' in cfg,
    'nextKeyLevel': 'nextKeyLevel(level) {' in cfg and 'Math.ceil((lv + 1) / LEVEL.keyMilestoneEvery) * LEVEL.keyMilestoneEvery' in cfg,
    'moveSpeed': 'moveSpeed: 4.05 + spd * 0.115,    // 4.625 → 6.35' in cfg and '3.45 + spd * 0.135' not in cfg,
    'rookie_tempo': 'perfectR: 0.64, goodR: 1.16, shuttle: 1.0, tempo: 1.0, aiErrMul: 1.0, netRescue: 0.95,' in cfg,
    'no_old_exp': '1120 * Math.pow' not in cfg,
}
check('A2 config.js v1.28.67 마커 — expFor 120+28×level^1.65 · keysFor(5레벨=1 · 50레벨=3) · nextKeyLevel · moveSpeed 4.05+0.115 · rookie tempo 1.0',
      all(mk_c.values()), {k: v for k, v in mk_c.items() if not v})

mk_p = {
    'addKeys_import': 'save, persist, addCoins, addKeys,' in prg,
    'keysFor_call': 'const keys = LEVEL.keysFor(p.level);' in prg and 'if (keys > 0) addKeys(keys);' in prg,
    'keys_field': 'levelUps.push({ level: p.level, coin, shard: shId, sp: 0, keys });' in prg,
    'expInfo_hint': 'nextKey: LEVEL.nextKeyLevel(lv)' in prg,
}
check('A3 progress.js v1.28.67 마커 — addKeys 지급(레벨 루프 안, 중복 0) · levelUps.keys 필드 · expInfo.nextKey',
      all(mk_p.values()), {k: v for k, v in mk_p.items() if not v})

mk_u = {
    'popup_html': 'id="levelup"' in html and 'id="lu-ok"' in html and 'id="lu-lv"' in html and 'id="lu-rewards"' in html and 'id="lu-next"' in html,
    'hint_html': 'id="lv-key-hint"' in html,
    'show_up': 'showLevelUp(levelUps) {' in uij and 'if (data.levelUps && data.levelUps.length) this.showLevelUp(data.levelUps);' in uij,
    'hide_up': 'hideLevelUp() { const ov = $(\'#levelup\'); if (ov) ov.classList.add(\'hidden\'); }' in uij and 'this.hideLevelUp();' in uij,
    'res_progress_keys': "if (lvKeys > 0) bits.push('🔑 열쇠 <b>+' + lvKeys + '</b>');" in uij,
    'css_markers': '#levelup {' in css and '.lu-card {' in css and '.lu-key-badge {' in css and 'backdrop-filter: none;' in css
                   and 'box-shadow: 0 6px 0 #04121c, inset 0 3px 0 rgba(255, 255, 255, 0.14), inset 0 -5px 0 rgba(0, 0, 0, 0.28);' in css,
}
check('A4 레벨업 팝업 마커 — index #levelup/#lu-ok/#lv-key-hint · ui showLevelUp/hideLevelUp · #res-progress 🔑 칩 · CSS 하드 베벨(blur 0)',
      all(mk_u.values()), {k: v for k, v in mk_u.items() if not v})

OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in FILES for pat in OLD_BRAND if pat in (texts[f].replace("'smash-rally-3d-'", '') if f == 'sw.js' else texts[f])]
check('A5 구 브랜드 문구 잔존 0건', len(hits) == 0, {'hits': hits[:6]})
t60 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify-v12860.py'), encoding='utf-8').read()
check('A6 회귀 테스트 버전 참조 갱신 — verify-v12860.py VER %s / nocache 12861' % VER,
      ("VER = '%s'" % VER) in t60 and 'nocache=12867' in t60, None)

# ================= 브라우저 공통 =================
INIT = """(() => { const k='courtsmash.save.v1'; let s={}; try { s = JSON.parse(localStorage.getItem(k)||'{}'); } catch(e) {}
  s.trophy = 520; s.coins = 1280; s.keys = 2;
  s.equippedSkin = 'thunderGold';
  localStorage.setItem(k, JSON.stringify(s)); })()"""

CFG_JS = r"""async () => {
  const C = await import('./js/config.js?v=1.28.67');
  const L = C.LEVEL;
  const curve = {};
  for (const lv of [1, 2, 3, 4, 5, 10, 20, 49, 50]) curve[lv] = L.expFor(lv);
  let total = 0; for (let lv = 1; lv < L.MAX; lv++) total += L.expFor(lv);
  const keys = {}; for (const lv of [1, 4, 5, 9, 10, 15, 45, 49, 50]) keys[lv] = L.keysFor(lv);
  const next = {}; for (const lv of [1, 4, 5, 6, 45, 49, 50]) next[lv] = L.nextKeyLevel(lv);
  const ms = (spd) => C.fx({ stamina: 5, speed: spd, power: 5 }).moveSpeed;
  const R = C.DIFF.rookie;
  return { curve, total, keys, next, max: L.MAX, every: L.keyMilestoneEvery,
    ms5: ms(5), ms20: ms(20), ms1: ms(1), msMid: ms(12),
    rookie: { tempo: R.tempo, reaction: R.reaction, aimErr: R.aimErr, smashChance: R.smashChance, perfectR: R.perfectR, goodR: R.goodR, netRescue: R.netRescue, aiSpeed: R.aiSpeed, shuttle: R.shuttle },
    tempo: { rookie: C.DIFF.rookie.tempo, mid: C.DIFF.mid.tempo, pro: C.DIFF.pro.tempo, elite: C.DIFF.elite.tempo } };
}"""

ADDEXP_JS = r"""async () => {
  const P = await import('./js/progress.js?v=1.28.67');
  const C = await import('./js/config.js?v=1.28.67');
  const L = C.LEVEL;
  const S = window.__SR, sv = S.save;
  const snap = JSON.parse(JSON.stringify({ profile: sv.profile, keys: sv.keys, coins: sv.coins, skills: sv.skills }));
  const reset = (lv, exp, keys) => {
    sv.profile.level = lv; sv.profile.exp = exp || 0; sv.profile.totalExp = 0; sv.profile.tokens = 0;
    sv.keys = keys || 0; sv.coins = 0;
    sv.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step' };
  };
  const totalShards = () => Object.values(sv.skills.shards).reduce((a, b) => a + b, 0);
  const out = {};
  // C1 Lv.1→2 (148)
  reset(1, 0, 0);
  let e = P.addExp(L.expFor(1));
  out.c1 = { level: sv.profile.level, exp: sv.profile.exp, ups: e.levelUps, keys: sv.keys, coins: sv.coins, shards: totalShards() };
  // C2 Lv.4→6 통과 (Lv.5 마일스톤 +1)
  reset(4, 0, 0);
  e = P.addExp(L.expFor(4) + L.expFor(5));
  out.c2 = { level: sv.profile.level, exp: sv.profile.exp, ups: e.levelUps, keys: sv.keys, keysSum: e.levelUps.reduce((a, x) => a + (x.keys || 0), 0), coins: sv.coins, coinsSum: e.levelUps.reduce((a, x) => a + x.coin, 0) };
  // C3 다중 마일스톤 Lv.9→16 (Lv.10 + Lv.15 = +2)
  reset(9, 0, 0);
  let need = 0; for (let lv = 9; lv <= 15; lv++) need += L.expFor(lv);
  e = P.addExp(need);
  out.c3 = { need, level: sv.profile.level, ups: e.levelUps.length, lvs: e.levelUps.map((x) => x.level), keys: sv.keys, keysSum: e.levelUps.reduce((a, x) => a + (x.keys || 0), 0), keyUps: e.levelUps.filter((x) => x.keys > 0).map((x) => [x.level, x.keys]) };
  // C4 Lv.49→50 (열쇠 +3)
  reset(49, 0, 0);
  e = P.addExp(L.expFor(49));
  out.c4 = { level: sv.profile.level, exp: sv.profile.exp, ups: e.levelUps, keys: sv.keys };
  // C5 중복 지급 0 — Lv.4→5 마일스톤(+1) 정확히 통과 → 추가 소량 EXP → Lv.5→6 통과에도 키 추가 0
  reset(4, L.expFor(4) - 30, 0);
  e = P.addExp(40);
  const after1 = { level: sv.profile.level, expLeft: sv.profile.exp, keys: sv.keys, ups: e.levelUps };
  e = P.addExp(10);
  const after2 = { level: sv.profile.level, keys: sv.keys, ups: e.levelUps.length, keysSum: e.levelUps.reduce((a, x) => a + (x.keys || 0), 0) };
  e = P.addExp(L.expFor(5));
  const after3 = { level: sv.profile.level, keys: sv.keys, ups: e.levelUps.length, keysSum: e.levelUps.reduce((a, x) => a + (x.keys || 0), 0), upKeys: e.levelUps[0] && e.levelUps[0].keys };
  out.c5 = { after1, after2, after3 };
  // C6 만렙(Lv.50) 이후 초과 EXP → 추가 레벨업·열쇠 0
  reset(50, 0, 0);
  e = P.addExp(99999);
  out.c6 = { level: sv.profile.level, ups: e.levelUps.length, keys: sv.keys, exp: sv.profile.exp, need50: L.expFor(50) };
  // C7 Lv.45→50 한 번에 (Lv.50 만렙 보너스 +3 포함 · 45=+1, 50=+3 → +4)
  reset(44, 0, 0);
  let need7 = 0; for (let lv = 44; lv <= 49; lv++) need7 += L.expFor(lv);
  e = P.addExp(need7);
  out.c7 = { need: need7, level: sv.profile.level, ups: e.levelUps.length, keys: sv.keys, keyUps: e.levelUps.filter((x) => x.keys > 0).map((x) => [x.level, x.keys]) };
  // restore
  sv.profile = snap.profile; sv.keys = snap.keys; sv.coins = snap.coins; sv.skills = snap.skills;
  return out;
}"""

SETTLE_JS = r"""async () => {
  const P = await import('./js/progress.js?v=1.28.67');
  const C = await import('./js/config.js?v=1.28.67');
  const S = window.__SR, sv = S.save;
  const snap = JSON.parse(JSON.stringify({ profile: sv.profile, keys: sv.keys, coins: sv.coins, skills: sv.skills, daily: sv.daily, ach: sv.ach, record: sv.record }));
  const reset = () => {
    sv.profile.level = 1; sv.profile.exp = 0; sv.profile.totalExp = 0; sv.profile.streak = 0; sv.profile.bestStreak = 0; sv.profile.tokens = 0;
    sv.keys = 0; sv.coins = 0;
    sv.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step' };
    sv.daily = { date: '', c: {}, claimed: [] };
    sv.ach = { unlocked: [], claimed: [] };
  };
  const need = C.LEVEL.expFor(1);
  const out = { need };
  // D1 보통 승리(초보 · perfect 5 · rally 10 · winners 4) → 1판 차 108 EXP, 2판째 Lv.2
  reset();
  const r1 = P.settleMatch({ win: true, perfect: 5, bestRally: 10, winners: 4, smashes: 6, smashWinners: 2, mul: 1.0 });
  const a1 = { exp: r1.expGain, level: sv.profile.level, expLeft: sv.profile.exp, ups: r1.levelUps.length, keys: sv.keys };
  const r2 = P.settleMatch({ win: true, perfect: 5, bestRally: 10, winners: 4, smashes: 6, smashWinners: 2, mul: 1.0 });
  const a2 = { exp: r2.expGain, level: sv.profile.level, expLeft: sv.profile.exp, ups: r2.levelUps.length, keys: sv.keys, upKeys: r2.levelUps.reduce((a, x) => a + (x.keys || 0), 0), coin: r2.levelUps[0] && r2.levelUps[0].coin };
  out.d1 = { a1, a2 };
  // D2 잘한 승리(초보 · perfect 16 · rally 20 · winners 12) → 1판 164 EXP ≥ 148 → 1판에 Lv.2
  reset();
  const r3 = P.settleMatch({ win: true, perfect: 16, bestRally: 20, winners: 12, smashes: 10, smashWinners: 4, mul: 1.0 });
  out.d2 = { exp: r3.expGain, level: sv.profile.level, expLeft: sv.profile.exp, ups: r3.levelUps.length, keys: sv.keys };
  sv.profile = snap.profile; sv.keys = snap.keys; sv.coins = snap.coins; sv.skills = snap.skills; sv.daily = snap.daily; sv.ach = snap.ach; sv.record = snap.record;
  return out;
}"""

HIDE_TOAST = """() => { const t = document.getElementById('toast'); if (t) { t.classList.remove('show'); t.style.display = 'none'; } }"""

# 실제 경기 종료 → 결과 → 레벨업 팝업 (Lv.4, exp=expFor(4)-40, keys=0 → 승리 후 Lv.5 · 🔑 +1)
REAL_END_JS = r"""async () => {
  const C = await import('./js/config.js?v=1.28.67');
  const S = window.__SR, G = S.G, sv = S.save;
  S.toMenu(); S.step(0.2);
  sv.profile.level = 4; sv.profile.exp = C.LEVEL.expFor(4) - 40; sv.profile.totalExp = 0;
  sv.keys = 0; sv.coins = 500;
  sv.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 9, flame_smash: 9, iron_defense: 9, time_freeze: 9 }, equipped: 'gale_step' };
  S.start({ view: '3p', diff: 'rookie' }); S.step(0.3); S.ui.hint('');
  S.score(10, 0);
  S.award('me', 'IN');
  S.step(1.3);
  const tt = document.getElementById('toast'); if (tt) tt.classList.remove('show');   // 첫 랠리 온보딩 토스트(z 120)를 캡처 전 정리
  const ov = document.getElementById('levelup'), rv = document.getElementById('result');
  const q = (id) => document.getElementById(id);
  return {
    phase: G.phase, resultOpen: !rv.classList.contains('hidden'), popupOpen: !ov.classList.contains('hidden'),
    level: sv.profile.level, exp: sv.profile.exp, keys: sv.keys,
    lvText: q('lu-lv') ? q('lu-lv').innerText.replace(/\s+/g, ' ').trim() : null,
    coin: q('lu-coin') ? q('lu-coin').textContent : null,
    shards: q('lu-shards') ? q('lu-shards').innerText.replace(/\s+/g, ' ').trim() : null,
    keyRow: q('lu-key') ? { text: q('lu-key').innerText.replace(/\s+/g, ' ').trim(), badge: q('lu-key-badge') ? q('lu-key-badge').textContent : null } : null,
    next: q('lu-next') ? q('lu-next').innerText.replace(/\s+/g, ' ').trim() : null,
    progress: q('res-progress') ? q('res-progress').innerText.replace(/\s+/g, ' ').trim() : null,
    progressHtml: q('res-progress') ? q('res-progress').innerHTML : null,
  };
}"""

FIT_JS = r"""() => {
  const ov = document.getElementById('levelup');
  const card = ov.querySelector('.lu-card');
  const d = document.documentElement;
  const cr = card.getBoundingClientRect();
  const clip = [];
  card.querySelectorAll('*').forEach((e) => {
    const r = e.getBoundingClientRect();
    if (r.width <= 0) return;
    if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX !== 'visible') clip.push((e.id || e.className || e.tagName) + ' sw' + e.scrollWidth + '>cw' + e.clientWidth);
    if (r.right > cr.right + 0.5 || r.left < cr.left - 0.5) clip.push((e.id || e.className || e.tagName) + ' out');
  });
  const cs = getComputedStyle(card), os = getComputedStyle(ov);
  const blur = [];
  const sh = cs.boxShadow;
  (sh.match(/-?[\d.]+px/g) || []).forEach((v, i) => { if (i % 4 === 2 && parseFloat(v) !== 0) blur.push(v); });
  const okBtn = document.getElementById('lu-ok').getBoundingClientRect();
  return {
    sw: d.scrollWidth, cw: d.clientWidth, card: { x: +cr.x.toFixed(1), y: +cr.y.toFixed(1), w: +cr.width.toFixed(1), h: +cr.height.toFixed(1), right: +cr.right.toFixed(1), bottom: +cr.bottom.toFixed(1) },
    vw: innerWidth, vh: innerHeight, clip: clip.slice(0, 6), shadow: sh, blur: blur, backdrop: os.backdropFilter,
    ok: { w: +okBtn.width.toFixed(1), h: +okBtn.height.toFixed(1) },
    scrolled: card.scrollHeight > card.clientHeight + 1,
    lv: (document.getElementById('lu-lv') || {}).innerText,
    text: card.innerText.replace(/\s+/g, ' ').trim(),
    wordBreak: cs.wordBreak,
  };
}"""

MULTI_JS = r"""async () => {
  const P = await import('./js/progress.js?v=1.28.67');
  const C = await import('./js/config.js?v=1.28.67');
  const S = window.__SR, sv = S.save;
  const L = C.LEVEL;
  const snap = JSON.parse(JSON.stringify({ profile: sv.profile, keys: sv.keys, coins: sv.coins, skills: sv.skills }));
  sv.profile.level = 9; sv.profile.exp = 0; sv.profile.totalExp = 0; sv.keys = 0; sv.coins = 0;
  sv.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step' };
  let need = 0; for (let lv = 9; lv <= 15; lv++) need += L.expFor(lv);
  const e = P.addExp(need);
  const base = S.ui._lastResultData;
  const data = Object.assign({}, base, { levelUps: e.levelUps, level: sv.profile.level });
  S.ui.showResult(data);
  const q = (id) => document.getElementById(id);
  const out = {
    level: sv.profile.level, keys: sv.keys, n: e.levelUps.length,
    open: !document.getElementById('levelup').classList.contains('hidden'),
    lvText: q('lu-lv').innerText.replace(/\s+/g, ' ').trim(),
    coin: q('lu-coin').textContent,
    shards: q('lu-shards').innerText.replace(/\s+/g, ' ').trim(),
    keyRow: q('lu-key') ? q('lu-key').innerText.replace(/\s+/g, ' ').trim() : null,
    badge: q('lu-key-badge') ? q('lu-key-badge').textContent : null,
    next: q('lu-next').innerText.replace(/\s+/g, ' ').trim(),
    progress: q('res-progress').innerText.replace(/\s+/g, ' ').trim(),
  };
  sv.profile = snap.profile; sv.keys = snap.keys; sv.coins = snap.coins; sv.skills = snap.skills;
  return out;
}"""

CRAFT_JS = r"""() => {
  const S = window.__SR;
  const base = S.ui._lastResultData;
  const q = (id) => document.getElementById(id);
  const run = (ups, level) => {
    S.ui.showResult(Object.assign({}, base, { levelUps: ups, level }));
    const r = {
      open: !document.getElementById('levelup').classList.contains('hidden'),
      lv: q('lu-lv').innerText.replace(/\s+/g, ' ').trim(),
      coin: q('lu-coin').textContent,
      shards: q('lu-shards').innerText.replace(/\s+/g, ' ').trim(),
      keyRow: q('lu-key') ? q('lu-key').innerText.replace(/\s+/g, ' ').trim() : null,
      badge: q('lu-key-badge') ? q('lu-key-badge').textContent : null,
      next: q('lu-next').innerText.replace(/\s+/g, ' ').trim(),
      progress: q('res-progress').innerText.replace(/\s+/g, ' ').trim(),
      progressHtml: q('res-progress').innerHTML,
    };
    S.ui.hideLevelUp();
    return r;
  };
  const out = {};
  out.noKey = run([{ level: 2, coin: 80, shard: 'gale_step', sp: 0, keys: 0 }], 2);
  out.max = run([{ level: 50, coin: 800, shard: 'time_freeze', sp: 0, keys: 3 }], 50);
  out.none = (() => { S.ui.showResult(Object.assign({}, base, { levelUps: [], level: 12 })); return { open: !document.getElementById('levelup').classList.contains('hidden') }; })();
  return out;
}"""

HINT_JS = r"""async () => {
  const C = await import('./js/config.js?v=1.28.67');
  const P = await import('./js/progress.js?v=1.28.67');
  const S = window.__SR, sv = S.save;
  const snap = JSON.parse(JSON.stringify({ profile: sv.profile, keys: sv.keys }));
  const out = {};
  S.ui.hideResult();
  S.toMenu(); S.step(0.2);
  S.ui.showPane('grow');
  const hint = () => (document.getElementById('lv-key-hint') || {}).textContent;
  sv.profile.level = 4; sv.profile.exp = 0; S.ui.renderGrowth();
  out.lv4 = hint();
  sv.profile.level = 5; sv.profile.exp = 0; S.ui.renderGrowth();
  out.lv5 = hint();
  sv.profile.level = 50; sv.profile.exp = 0; S.ui.renderGrowth();
  out.lv50 = hint();
  const hero = document.querySelector('.up-hero');
  const hr = hero.getBoundingClientRect();
  out.heroOver = [...hero.querySelectorAll('*')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > hr.right + 0.5 || r.left < hr.left - 0.5); }).length;
  out.meta = document.getElementById('lv-meta').textContent;
  out.badge = document.getElementById('lv-badge').textContent;
  sv.profile = snap.profile; sv.keys = snap.keys;
  sv.profile.level = 5; sv.profile.exp = 0; S.ui.renderGrowth();   // 캡처용: Lv.5 힌트 화면
  return out;
}"""

with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg.wait_for_timeout(500)

    # ================= B. 곡선·상수 수치 =================
    c = pg.evaluate(CFG_JS)
    cv = c['curve']
    check('B1 레벨 곡선 expFor = 120 + 28×level^1.65 — Lv.1 %d(Lv.1→2) · Lv.2 %d · Lv.5 %d · Lv.10 %d · Lv.20 %d · Lv.49 %d · Lv.50 %d · Lv.1→50 총합 %d' % (
          cv['1'], cv['2'], cv['5'], cv['10'], cv['20'], cv['49'], cv['50'], c['total']),
          cv['1'] == 148 and cv['2'] == 208 and cv['3'] == 292 and cv['4'] == 396 and cv['5'] == 519 and cv['10'] == 1371
          and cv['20'] == 4045 and cv['49'] == 17338 and cv['50'] == 17922 and c['total'] == 332907, c['curve'] | {'total': c['total']})

    kk = c['keys']
    nn = c['next']
    check('B2 🔑 keysFor / nextKeyLevel — keys: Lv.1 %d · Lv.4 %d · Lv.5 %d · Lv.9 %d · Lv.10 %d · Lv.15 %d · Lv.45 %d · Lv.49 %d · Lv.50 %d / next: Lv.1→%d · Lv.4→%d · Lv.5→%d · Lv.6→%d · Lv.45→%d · Lv.49→%d · Lv.50→%d' % (
          kk['1'], kk['4'], kk['5'], kk['9'], kk['10'], kk['15'], kk['45'], kk['49'], kk['50'],
          nn['1'], nn['4'], nn['5'], nn['6'], nn['45'], nn['49'], nn['50']),
          kk['1'] == 0 and kk['4'] == 0 and kk['5'] == 1 and kk['9'] == 0 and kk['10'] == 1 and kk['15'] == 1 and kk['45'] == 1 and kk['49'] == 0 and kk['50'] == 3
          and nn['1'] == 5 and nn['4'] == 5 and nn['5'] == 10 and nn['6'] == 10 and nn['45'] == 50 and nn['49'] == 50 and nn['50'] == 0
          and c['max'] == 50 and c['every'] == 5, {'keys': kk, 'next': nn})

    ms5, ms20 = c['ms5'], c['ms20']
    check('B3 초반 이동 속도 상향 moveSpeed = 4.05 + spd×0.115 — spd 5 = %.3f m/s(≈4.63 · 이전 4.13 → +%.1f%%) · spd 20 = %.2f m/s(이전 6.15 → +%.1f%%) · 성장 폭 +%.1f%%(4.625→6.35)' % (
          ms5, (ms5 / 4.13 - 1) * 100, ms20, (ms20 / 6.15 - 1) * 100, (ms20 / ms5 - 1) * 100),
          abs(ms5 - 4.625) < 1e-9 and abs(ms20 - 6.35) < 1e-9 and abs(ms5 / 4.13 - 1.1199) < 0.002 and abs(ms20 / 6.15 - 1.0325) < 0.002
          and abs(ms20 / ms5 - 1.3730) < 0.002 and abs(c['ms1'] - 4.625) < 1e-9, {'spd5': ms5, 'spd20': ms20, 'spd1': c['ms1'], 'spd12': c['msMid']})

    rk = c['rookie']
    check('B4 초보(D조) 템포 정속 통일 — DIFF.rookie.tempo %.2f (mid %.1f · pro %.1f · elite %.1f) · 초보 배려 유지: reaction %s · aimErr %s · smashChance %s · perfectR %s · goodR %s · netRescue %s' % (
          rk['tempo'], c['tempo']['mid'], c['tempo']['pro'], c['tempo']['elite'], rk['reaction'], rk['aimErr'], rk['smashChance'], rk['perfectR'], rk['goodR'], rk['netRescue']),
          rk['tempo'] == 1.0 and c['tempo']['mid'] == 1.0 and c['tempo']['pro'] == 1.0 and c['tempo']['elite'] == 1.0
          and rk['reaction'] == 0.45 and rk['aimErr'] == 0.88 and rk['smashChance'] == 0.03 and rk['perfectR'] == 0.64 and rk['goodR'] == 1.16
          and rk['netRescue'] == 0.95 and rk['aiSpeed'] == 3.85 and rk['shuttle'] == 1.0, rk)

    # ================= C. addExp 열쇠 지급 =================
    ae = pg.evaluate(ADDEXP_JS)
    c1 = ae['c1']
    check('C1 addExp Lv.1→2(%d EXP): level %d · exp %d · levelUps %d · keys 필드 %s · coins +%d(coinsFor(2)=80) · 스킬 조각 +%d · 🔑 %d' % (
          148, c1['level'], c1['exp'], len(c1['ups']), c1['ups'][0].get('keys') if c1['ups'] else None, c1['coins'], c1['shards'], c1['keys']),
          c1['level'] == 2 and c1['exp'] == 0 and len(c1['ups']) == 1 and c1['ups'][0].get('keys') == 0 and c1['coins'] == 80
          and c1['shards'] == 1 and c1['keys'] == 0 and c1['ups'][0].get('coin') == 80 and c1['ups'][0].get('shard'), c1)

    c2 = ae['c2']
    check('C2 단일 마일스톤 Lv.4→6 통과(Lv.5): level %d · levelUps %d(LV %s) · keys 필드 합 %d · 🔑 보유 %d · 골드 합 %d' % (
          c2['level'], len(c2['ups']), [x['level'] for x in c2['ups']], c2['keysSum'], c2['keys'], c2['coins']),
          c2['level'] == 6 and len(c2['ups']) == 2 and [x['level'] for x in c2['ups']] == [5, 6]
          and c2['keysSum'] == 1 and c2['keys'] == 1 and c2['keys'] == c2['keysSum']
          and [(x['level'], x['keys']) for x in c2['ups']] == [(5, 1), (6, 0)] and c2['coins'] == c2['coinsSum'], c2)

    c3 = ae['c3']
    check('C3 다중 레벨업 Lv.9→16(%d EXP): level %d · levelUps %d개(LV %s) · 마일스톤 %s · 🔑 보유 %d(필드 합 %d) — 지나간 Lv.10·Lv.15 빠짐없이 합산' % (
          c3['need'], c3['level'], c3['ups'], c3['lvs'], c3['keyUps'], c3['keys'], c3['keysSum']),
          c3['level'] == 16 and c3['ups'] == 7 and c3['lvs'] == list(range(10, 17)) and c3['keyUps'] == [[10, 1], [15, 1]]
          and c3['keys'] == 2 and c3['keysSum'] == 2, c3)

    c4 = ae['c4']
    check('C4 최고 레벨 Lv.49→50: level %d · exp %d · levelUps %d · keys 필드 %s · 🔑 보유 %d(만렙 보너스 +3)' % (
          c4['level'], c4['exp'], len(c4['ups']), c4['ups'][0].get('keys') if c4['ups'] else None, c4['keys']),
          c4['level'] == 50 and len(c4['ups']) == 1 and c4['ups'][0].get('keys') == 3 and c4['keys'] == 3 and c4['exp'] == 0, c4)

    c5 = ae['c5']
    check('C5 중복 지급 0 — Lv.4→5 마일스톤(+1) 통과 시 🔑 %d(levelUps %d: LV %d keys %s) · 이후 +10 EXP → level %d · 🔑 %d · levelUps %d · Lv.5→6 통과(keys %s)에도 🔑 %d 그대로' % (
          c5['after1']['keys'], len(c5['after1']['ups']), c5['after1']['ups'][0]['level'], c5['after1']['ups'][0].get('keys'),
          c5['after2']['level'], c5['after2']['keys'], c5['after2']['ups'], c5['after3']['upKeys'], c5['after3']['keys']),
          c5['after1']['level'] == 5 and c5['after1']['keys'] == 1 and c5['after1']['ups'][0].get('keys') == 1
          and c5['after2']['level'] == 5 and c5['after2']['keys'] == 1 and c5['after2']['ups'] == 0 and c5['after2']['keysSum'] == 0
          and c5['after3']['level'] == 6 and c5['after3']['keys'] == 1 and c5['after3']['ups'] == 1 and c5['after3']['keysSum'] == 0
          and c5['after3']['upKeys'] == 0, c5)

    c6 = ae['c6']
    check('C6 만렙(Lv.50) 이후 초과 EXP 99,999 → level %d · levelUps %d · 🔑 %d · exp %d(≤ need50 %d) — 추가 지급 0' % (
          c6['level'], c6['ups'], c6['keys'], c6['exp'], c6['need50']),
          c6['level'] == 50 and c6['ups'] == 0 and c6['keys'] == 0 and c6['exp'] <= c6['need50'], c6)

    c7 = ae['c7']
    check('C7 한 번에 Lv.44→50(%d EXP): level %d · levelUps %d · 마일스톤 %s(45=+1 · 50=+3) · 🔑 보유 %d' % (
          c7['need'], c7['level'], c7['ups'], c7['keyUps'], c7['keys']),
          c7['level'] == 50 and c7['ups'] == 6 and c7['keyUps'] == [[45, 1], [50, 3]] and c7['keys'] == 4, c7)

    # ================= D. 실전 정산: Lv.1→2 1~2판 =================
    st = pg.evaluate(SETTLE_JS)
    d1 = st['d1']
    d2 = st['d2']
    check('D1 초보 일반 승리(perfect 5 · rally 10 · winners 4) 실전 정산: 판당 %d EXP → 1판째 Lv.%d(exp %d) · 2판째 %d EXP로 Lv.%d(남은 exp %d · levelUps %d · 키 %d · 골드 +%s)' % (
          d1['a1']['exp'], d1['a1']['level'], d1['a1']['expLeft'], d1['a2']['exp'], d1['a2']['level'], d1['a2']['expLeft'], d1['a2']['ups'], d1['a2']['keys'], d1['a2']['coin']),
          st['need'] == 148 and d1['a1']['exp'] == d1['a2']['exp'] and d1['a1']['level'] == 1 and d1['a1']['expLeft'] < 148
          and d1['a2']['level'] == 2 and d1['a2']['ups'] == 1 and d1['a2']['keys'] == 0 and d1['a2']['upKeys'] == 0
          and d1['a2']['expLeft'] == d1['a1']['expLeft'] + d1['a2']['exp'] - 148 and d1['a2']['coin'] == 80, st)

    check('D2 초보 잘한 승리(perfect 16 · rally 20 · winners 12): %d EXP ≥ 148 → 1판 만에 Lv.%d(남은 exp %d · levelUps %d · 키 %d · 이전 1,120이면 12승 필요하던 구간)' % (
          d2['exp'], d2['level'], d2['expLeft'], d2['ups'], d2['keys']),
          d2['exp'] == 164 and d2['level'] == 2 and d2['ups'] == 1 and d2['keys'] == 0 and d2['expLeft'] == 16, d2)

    # ================= E. 레벨업 축하 팝업 =================
    # E1 실제 경기 종료 → 결과 → Lv.4→5 🔑 +1 팝업
    re = pg.evaluate(REAL_END_JS)
    pg.wait_for_timeout(350)
    pg.evaluate(HIDE_TOAST)
    pg.wait_for_timeout(60)
    shot(pg, OUT + '/v12861-levelup-key-390.png')
    check('E1 실제 경기 종료(초보 승리 · Lv.4 exp 356+→) → 결과 화면 위 레벨업 팝업: phase %s · 결과 열림 %s · 팝업 열림 %s · LV %s · 골드 %s · 조각 "%s" · 🔑 "%s" 배지 %s · 다음 "%s"' % (
          re['phase'], re['resultOpen'], re['popupOpen'], re['lvText'], re['coin'], re['shards'],
          (re['keyRow'] or {}).get('text'), (re['keyRow'] or {}).get('badge'), re['next']),
          re['phase'] == 'over' and re['resultOpen'] and re['popupOpen'] and re['level'] == 5 and re['keys'] == 1
          and re['lvText'] == 'LV 4 → LV 5' and re['coin'] == '+125'
          and '×1' in (re['shards'] or '') and any(nm in (re['shards'] or '') for nm in ('질풍스텝', '불꽃스매시', '철벽수비', '시간정지'))
          and re['keyRow'] and re['keyRow']['badge'] == '+1' and '마일스톤' in re['keyRow']['text']
          and re['next'].startswith('다음 🔑 열쇠 보상: LV 10') and '5레벨 남음' in re['next']
          and '🔑 열쇠 +1' in (re['progress'] or ''), re)

    fit = pg.evaluate(FIT_JS)
    check('E2 390×844 팝업 레이아웃: 문서 가로 넘침 %d/%d · 카드 %sx%s(x %s→%s · y %s→%s) 화면 안 · 잘림 0(%s) · 버튼 %sx%s · blur %s · box-shadow blur(%s) · backdrop %s · word-break %s' % (
          fit['sw'], fit['cw'], fit['card']['w'], fit['card']['h'], fit['card']['x'], fit['card']['right'], fit['card']['y'], fit['card']['bottom'],
          fit['clip'] or '-', fit['ok']['w'], fit['ok']['h'], fit['blur'], fit['blur'], fit['backdrop'], fit['wordBreak']),
          fit['sw'] <= fit['cw'] + 1 and fit['card']['x'] >= 0 and fit['card']['right'] <= fit['vw'] + 1 and fit['card']['y'] >= 0
          and fit['card']['bottom'] <= fit['vh'] + 1 and len(fit['clip']) == 0 and fit['ok']['h'] >= 44 and fit['ok']['w'] >= 200
          and fit['backdrop'] == 'none' and len(fit['blur']) == 0 and fit['wordBreak'] == 'keep-all' and not fit['scrolled'], fit)

    # E3 확인 버튼(실제 클릭) → 팝업 닫힘 · 결과 화면 유지 · 다시 열리지 않음
    pg.click('#lu-ok')
    pg.wait_for_timeout(200)
    closed = pg.evaluate("() => ({ popup: !document.getElementById('levelup').classList.contains('hidden'), result: !document.getElementById('result').classList.contains('hidden') })")
    check('E3 확인 버튼 실제 클릭 → 팝업 닫힘(%s) · 결과 화면 유지(%s)' % (not closed['popup'], closed['result']),
          (not closed['popup']) and closed['result'], closed)

    # E4 비마일스톤 Lv.1→2 팝업 (키 행 없음 · 다음 LV 5 · 3레벨 남음)
    cr = pg.evaluate(CRAFT_JS)
    nk = cr['noKey']
    check('E4 비마일스톤 Lv.1→2 팝업: 열림 %s · LV "%s" · 골드 %s · 조각 "%s" · 🔑 행 없음(%s) · 다음 "%s" · 요약 "%s"' % (
          nk['open'], nk['lv'], nk['coin'], nk['shards'], nk['keyRow'], nk['next'], nk['progress']),
          nk['open'] and nk['lv'] == 'LV 1 → LV 2' and nk['coin'] == '+80' and '질풍스텝' in nk['shards'] and '×1' in nk['shards']
          and nk['keyRow'] is None and nk['next'] == '다음 🔑 열쇠 보상: LV 5 · 3레벨 남음' and '레벨업!' in nk['progress'] and '열쇠' not in nk['progress'], nk)

    mk = cr['max']
    check('E5 만렙 Lv.49→50 팝업: LV "%s" · 🔑 배지 %s · 행 "%s" · 다음 "%s" · 요약 "%s"' % (
          mk['lv'], mk['badge'], mk['keyRow'], mk['next'], mk['progress']),
          mk['lv'] == 'LV 49 → LV 50' and mk['badge'] == '+3' and '최고 레벨 달성 보상' in (mk['keyRow'] or '') and 'LV 50 · 만렙' in (mk['keyRow'] or '')
          and mk['next'].startswith('최고 레벨 달성!') and '🔑 열쇠 +3' in mk['progress'], mk)

    check('E6 levelUps 비었을 때 결과 화면 → 팝업 안 뜸(%s)' % (not cr['none']['open']), (not cr['none']['open']), cr['none'])

    # E7 다중 레벨업 Lv.9→16 (키 +2) 팝업 — 실제 addExp 결과
    mu = pg.evaluate(MULTI_JS)
    pg.wait_for_timeout(300)
    pg.evaluate(HIDE_TOAST)
    pg.wait_for_timeout(60)
    shot(pg, OUT + '/v12861-levelup-multi-390.png')
    check('E7 다중 레벨업 Lv.9→16 팝업(실제 addExp 7레벨): 열림 %s · LV "%s" · 골드 %s(=1,715) · 조각 "%s" · 🔑 %s 배지 %s · 다음 "%s" · 요약 "%s"' % (
          mu['open'], mu['lvText'], mu['coin'], mu['shards'], mu['keyRow'], mu['badge'], mu['next'], mu['progress']),
          mu['open'] and mu['level'] == 16 and mu['keys'] == 2 and mu['n'] == 7 and mu['lvText'] == 'LV 9 → LV 16'
          and mu['coin'] == '+1,715' and '질풍스텝' in mu['shards'] and '×1' in mu['shards'] and '시간정지' not in mu['shards'] and '철벽수비' not in mu['shards'] and mu['keyRow'] and mu['badge'] == '+2'
          and mu['next'] == '다음 🔑 열쇠 보상: LV 20 · 4레벨 남음' and '🔑 열쇠 +2' in mu['progress'], mu)
    pg.click('#lu-ok')
    pg.wait_for_timeout(150)

    # E8 비마일스톤 Lv.1→2 팝업 캡처 (390)
    pg.evaluate("""() => { const S = window.__SR; const b = S.ui._lastResultData;
      S.ui.showResult(Object.assign({}, b, { levelUps: [{ level: 2, coin: 80, shard: 'gale_step', sp: 0, keys: 0 }], level: 2 })); }""")
    pg.wait_for_timeout(300)
    pg.evaluate(HIDE_TOAST)
    pg.wait_for_timeout(60)
    shot(pg, OUT + '/v12861-levelup-popup-390.png')
    fit2 = pg.evaluate(FIT_JS)
    check('E8 Lv.1→2 팝업 390 캡처(v12861-levelup-popup-390.png): 가로 넘침 %d/%d · 잘림 0(%s) · 카드 %sx%s' % (
          fit2['sw'], fit2['cw'], fit2['clip'] or '-', fit2['card']['w'], fit2['card']['h']),
          fit2['sw'] <= fit2['cw'] + 1 and len(fit2['clip']) == 0, fit2)
    pg.click('#lu-ok')
    pg.wait_for_timeout(150)

    # ================= F. 강화 화면 다음 🔑 힌트 =================
    hi = pg.evaluate(HINT_JS)
    pg.wait_for_timeout(250)
    shot(pg, OUT + '/v12861-growth-hint-390.png')
    pg.evaluate("() => { const S = window.__SR; S.save.profile.level = 12; S.save.profile.exp = 0; S.ui.renderGrowth(); S.ui.showPane('play'); }")
    pg.wait_for_timeout(100)
    check('F1 강화 화면 레벨 바 아래 다음 🔑 힌트: Lv.4 "%s" · Lv.5 "%s" · Lv.50 "%s" · hero 가로 넘침 %d · meta "%s" · badge "%s"' % (
          hi['lv4'], hi['lv5'], hi['lv50'], hi['heroOver'], hi['meta'], hi['badge']),
          hi['lv4'] == '다음 🔑 열쇠 보상: LV 5 · 1레벨 남음' and hi['lv5'] == '다음 🔑 열쇠 보상: LV 10 · 5레벨 남음'
          and hi['lv50'] == '최고 레벨 달성 · 🔑 열쇠 보상 완료' and hi['heroOver'] == 0 and hi['badge'] == 'LV 50', hi)

    # ================= G. 320×568 =================
    ctx2 = br.new_context(viewport={'width': 320, 'height': 568}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx2.add_init_script(INIT)
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append(m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append(str(e)))
    pg2.goto(BASE, wait_until='load')
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg2.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg2.wait_for_timeout(450)
    re32 = pg2.evaluate(REAL_END_JS)
    pg2.wait_for_timeout(350)
    pg2.evaluate(HIDE_TOAST)
    pg2.wait_for_timeout(60)
    shot(pg2, OUT + '/v12861-levelup-key-320.png')
    fit32 = pg2.evaluate(FIT_JS)
    check('G1 320×568 실제 경기 종료 → 레벨업 팝업(v12861-levelup-key-320.png): 열림 %s · LV "%s" · 🔑 배지 %s · 문서 가로 넘침 %d/%d · 카드 %sx%s(x %s→%s · y %s→%s) · 잘림 0(%s) · 버튼 %sx%s · 스크롤 필요 %s' % (
          re32['popupOpen'], re32['lvText'], (re32['keyRow'] or {}).get('badge'), fit32['sw'], fit32['cw'],
          fit32['card']['w'], fit32['card']['h'], fit32['card']['x'], fit32['card']['right'], fit32['card']['y'], fit32['card']['bottom'],
          fit32['clip'] or '-', fit32['ok']['w'], fit32['ok']['h'], fit32['scrolled']),
          re32['popupOpen'] and re32['lvText'] == 'LV 4 → LV 5' and re32['level'] == 5 and re32['keys'] == 1
          and fit32['sw'] <= fit32['cw'] + 1 and len(fit32['clip']) == 0 and fit32['card']['x'] >= 0
          and fit32['card']['right'] <= fit32['vw'] + 1 and fit32['card']['y'] >= 0 and fit32['card']['bottom'] <= fit32['vh'] + 1
          and fit32['ok']['h'] >= 44 and not fit32['scrolled'], {'re': re32, 'fit': fit32})

    # 320 터치 탭으로 확인 닫기
    pg2.tap('#lu-ok')
    pg2.wait_for_timeout(200)
    c32 = pg2.evaluate("() => ({ popup: !document.getElementById('levelup').classList.contains('hidden'), result: !document.getElementById('result').classList.contains('hidden') })")
    check('G2 320 터치 탭으로 확인 닫기: 팝업 닫힘(%s) · 결과 유지(%s)' % (not c32['popup'], c32['result']),
          (not c32['popup']) and c32['result'], c32)

    # 320 다중 레벨업 팝업 핏 확인
    mu32 = pg2.evaluate(MULTI_JS)
    pg2.wait_for_timeout(250)
    fit32b = pg2.evaluate(FIT_JS)
    pg2.evaluate(HIDE_TOAST)
    pg2.wait_for_timeout(60)
    shot(pg2, OUT + '/v12861-levelup-multi-320.png')
    check('G3 320 다중 레벨업(Lv.9→16 · 🔑 +2) 팝업: LV "%s" · 가로 넘침 %d/%d · 잘림 0(%s) · 스크롤 필요 %s' % (
          mu32['lvText'], fit32b['sw'], fit32b['cw'], fit32b['clip'] or '-', fit32b['scrolled']),
          mu32['lvText'] == 'LV 9 → LV 16' and mu32['badge'] == '+2' and fit32b['sw'] <= fit32b['cw'] + 1 and len(fit32b['clip']) == 0, {'mu': mu32, 'fit': fit32b})
    pg2.tap('#lu-ok')
    pg2.wait_for_timeout(150)

    # ================= H. 콘솔·한글 =================
    allerr = errs + errs2
    check('H1 콘솔 오류·페이지 예외 0 (390 · 320)', len(allerr) == 0, {'errs': allerr[:6]})
    hg = pg.evaluate("""() => { const t = document.body.innerText || ''; let bad = 0; for (const ch of t) if (ch === '\\ufffd' || ch === '\\u25a1') bad++; return { len: t.length, bad: bad, hangul: (t.match(/[가-힣]/g) || []).length }; }""")
    hg2 = pg2.evaluate("""() => { const t = document.body.innerText || ''; let bad = 0; for (const ch of t) if (ch === '\\ufffd' || ch === '\\u25a1') bad++; return { len: t.length, bad: bad, hangul: (t.match(/[가-힣]/g) || []).length }; }""")
    check('H2 한글 깨짐 0: 대체문자·□ %d+%d개 · 한글 %d+%d자' % (hg['bad'], hg2['bad'], hg['hangul'], hg2['hangul']),
          hg['bad'] == 0 and hg2['bad'] == 0 and hg['hangul'] > 20 and hg2['hangul'] > 20, {'a': hg, 'b': hg2})

    br.close()

print('\n==== RESULT: %s (%d/%d) ====' % ('PASS' if not fails else 'FAIL', len(res) - len(fails), len(res)))
for f in fails:
    print('  FAIL:', f)
try:
    with open(OUT + '/verify-v12861.json' if not args.live else OUT + '/verify-v12861-live.json', 'w') as fp:
        json.dump({'ver': VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'res': res}, fp, ensure_ascii=False)
except Exception:
    pass
sys.exit(1 if fails else 0)
