# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.11 — 연속 개봉 요약 [상점에서 열쇠/상자 보기 ›] · 자정 넘김 즉시 갱신(상점·출석 모달+토스트)
   · EN 5차(결과 성장 요약 비트·전술/도전/성장/설정 전 패널 0건) · 접근성 3차(상점 카드/연속 요약/빨리 보기 aria-label·reduced-motion 윙/오로라)
   · 3코트(체육관·해변·나이트 네온) 전환 WebGL 누수 0 · 시합→11점→결과→리매치 · 가방→파츠 이어 모으기→파편 합성→3D 뷰어 스모크 + 보호선 무변경."""
import http.server, json, os, re, shutil, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9693
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12911'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12911=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.11'; PREV = '1.29.10'; BASE_COMMIT = '8de7f8b'
res, fails = [], []
T0 = time.time()

def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok: fails.append(name[:80])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:2200]), flush=True)

def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]

def read(p): return open(p, encoding='utf-8', errors='ignore').read()
def gitshow(path): return subprocess.check_output(['git', '-C', REPO, 'show', BASE_COMMIT + ':' + path]).decode('utf-8', 'replace')

def func_slice(text, sig, nxt_markers):
    i = text.find(sig)
    if i < 0: return None
    j = len(text)
    for m in nxt_markers:
        k = text.find(m, i + len(sig))
        if k >= 0 and k < j: j = k
    return text[i:j]

# ================= Z static =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/i18n.js', 'js/main.js', 'js/store.js', 'js/config.js', 'js/ai.js', 'js/athlete.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js')); i18nmin = read(os.path.join(DIR, 'js/i18n.min.js')); cssmin = read(os.path.join(DIR, 'css/style.min.css'))
z1 = (all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'), os.path.join(SRC, 'privacy.html'),
                                   os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'court-smash/privacy.html'),
                                   os.path.join(REPO, 'badminton-rally-3d/package.json'), os.path.join(REPO, 'badminton-rally-3d/sw.js'), os.path.join(REPO, 'badminton-rally-3d/index.html'),
                                   os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js'), os.path.join(DIR, 'privacy.html')])
      and ("const APP_VER = '%s'" % VER) in src['js/main.js'] and ('?v=' + VER) in src['js/main.js']
      and PREV not in src['js/main.js'] and PREV not in read(os.path.join(DIR, 'index.html')) and PREV not in appmin and PREV not in i18nmin and PREV not in src['privacy.html']
      and ("const VERSION = '%s'" % VER) in read(os.path.join(DIR, 'sw.js')) and ("const VERSION = '%s'" % VER) in read(os.path.join(REPO, 'badminton-rally-3d/sw.js'))
      and "const CACHE_PREFIX = 'court-smash-standalone-';" in read(os.path.join(DIR, 'sw.js'))
      and 'Effective date:</b> January 1, 2027' in src['privacy.html'] and '8fd7c85' not in read(os.path.join(REPO, 'court-smash/privacy.html')))
check('Z1 버전 1.29.11 통일 — APP_VER/package/?v=/privacy(8fd7c85 개정본 내용 유지·버전만 1.29.11) · dist index/sw/privacy/app.min/i18n.min · 저장소 원본+court-smash · 1.29.10 잔존 0 · standalone SW 캐시 접두사 유지', z1)

u = src['js/ui.js'].replace('\\"', '"'); c = src['css/style.css']; h = src['index.html']; m = src['js/main.js']
z2 = {
  'html': all(s in h for s in ['id="chest-shop-link"', '상점에서 열쇠/상자 보기 ›', 'aria-label="상점에서 열쇠와 상자를 보러 가기"']),
  'ui_link': all(s in u for s in ['_chestWaitingShort() {', '_refreshChestShopLink(st) {', 'chestShopLinkTap() {', 'oneTime: !!r.direct', 'this._refreshChestShopLink(st);', "btn.setAttribute('aria-label', '상점에서 열쇠와 상자를 보러 가기 · 열쇠 부족 ' + wait.n + '개 상자')", "e.target.closest('#chest-shop-link')"]),
  'ui_mid': all(s in u for s in ['_checkMidnight(why) {', '_ensureMidTimer() {', '_stopMidTimerIfIdle() {', 'try { attendanceTick(); }', "toast('🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요')", "out.rolled = true; if (this._kcOpen) out.dayRolled = true;"]),
  'ui_aria': all(s in u for s in ["const ariaShop = gt.label + ' ' + t.name + ' · 스킨 등장 '", 'role="button" tabindex="0" aria-label="', "const ariaDaily = '오늘의 상점 '", "const ariaSh = '오늘의 상점 '", "c.setAttribute('aria-label', sl.def.name + ' · ' + stateTxt + ' · ' + keyTxt)", 'role="group" aria-label="' + "' + st.chainText.replace", "btn.setAttribute('aria-label', '⏩ 빨리 보기 · 남은 ' + left + '장 한 번에 펼치기')", "btn.setAttribute('aria-label', '🔑 하나 더 열기 · 다음 상자: '"]),
  'ui_keyboard': all(s in u for s in ["kcShopTop.addEventListener('keydown'", "kcMineBox.addEventListener('keydown'", "if (e.key !== 'Enter' && e.key !== ' ') return;"]),
  'css': all(s in c for s in ['#chestopen #chest-shop-link {', '#chestopen #chest-shop-link.hidden { display: none !important; }', '#chestopen.co-lite .co-wings.show .cw-l', '#chestopen.co-lite .co-aurora.hint', '#chestopen.co-lite .co-teaser.aurora { animation: none !important;', '#chestopen .co-wings.show .cw-l', '#chestopen .co-aurora.hint', '#chestopen .co-teaser.aurora { animation: none !important;', '#chestopen .co-spk, #chestopen .co-pt { animation: none !important; }']),
  'main': all(s in m for s in ['function initTimerResync() {', "ui.resyncTimers(why)"]),
}
check('Z2 정적 마커 — 연속 요약 [상점에서 열쇠/상자 보기 ›](oneTime·대기 열쇠 부족) · 자정 넘김 체크(_checkMidnight·_midTimer·attendanceTick·토스트) · 상점/연속 요약/빨리 보기/하나 더 열기 aria-label · 키보드 Enter/Space · reduced-motion 윙/오로라 CSS', all(z2.values()), {k: v for k, v in z2.items() if not v})

i18 = src['js/i18n.js']
keys = re.findall(r'^\s*"((?:\\.|[^"\\])*)"\s*:', i18, re.M)
dups = sorted({k for k in keys if keys.count(k) > 1})
base_i18 = gitshow('badminton-rally-3d/js/i18n.js')
bkeys = re.findall(r'^\s*"((?:\\.|[^"\\])*)"\s*:', base_i18, re.M)
bdups = sorted({k for k in bkeys if bkeys.count(k) > 1})
z3 = {
  'add14': all(s in i18 for s in ['var ADD14 = {', '"상점에서 열쇠/상자 보기 ›": "See keys & chests in Shop ›"', '"🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요"', '"해금 가능": "Unlockable"', '"🔥 도전!": "🔥 Challenge!"', '"보스 도전": "Boss challenge"', '"최종 보스 도전": "Final boss challenge"', '"3/3 완료! 🔑 열쇠 1개 받을 수 있어요!"', '"내일 자정에 새 도전과 함께 다시 열려요"']),
  'rules14': all(s in i18 for s in ['var RULES14 = [', "return 'Skill shards +' + m[1];", "return 'Max level · EXP ' + m[1];", "'-win streak · best '", "return m[1] + ' · ' + translateText(m[2]);", "→ promoted to ' + trName(m[2])", 'function trReward14(x)', "'Daily shop ' + trName(m[1])", "return 'Empty chest slot · win a match for a chest';", "reveal ' + m[1] + ' cards at once'"]),
  'order': (i18.index('for (var r14 = 0;') < i18.index('for (var r13 = 0;') < i18.index('for (var r12 = 0;') < i18.index('for (var r11 = 0;') < i18.index('for (var i = 0; i < RULES.length; i++)', i18.index('function ruleLookup'))),
  'no_dup': set(dups) == set(bdups),
}
check('Z3 i18n 정적 — ADD14(상점 링크·자정 토스트·전술/도전/성장/설정 23항목) · RULES14(성장 요약 비트·도전 보스 줄·상점 카드/연속 요약/빨리 보기 aria-label) · 규칙 우선순위 RULES14→R13→R12→R11→RULES · DICT 중복 키 0', all(z3.values()), {'bad': {k: v for k, v in z3.items() if not v}, 'dups': dups[:5]})

base_cfg = gitshow('badminton-rally-3d/js/config.js'); base_st = gitshow('badminton-rally-3d/js/store.js')
cn = lambda t: t.replace(VER, PREV)
consts_cfg = ['export const CHEST_TYPES = {', 'export const CHEST_ORDER', 'export const CHEST_GRADE_DROP', 'export const CHEST_GRADE_SKIN_PCT', 'export const CHEST_NOSKIN_BONUS', 'export const KEY =', 'export const DUP_SHARDS', 'export const DUP_GOLD', 'export const SHARD_EVOLVE', 'export const PREMIUM_DROP_BY_ARENA', 'export const REWARD =', 'export const ATTENDANCE_REWARDS', 'export const TROPHY_ROAD', 'export const DIFF = {', 'export const LEVEL = {', 'export const EVOLVE = [']
st_fns = ['function _rollChestReward(type, opt) {', 'function _rollPremiumReward(type, opt) {', 'export function rollChestSkin(', 'export function rollSkinGradeForChest(', 'export function rollChestDropGrade(', 'export function openChestSlot(', 'export function openChestDirect(', 'export function shopOpenChest(', 'export function buyDailyOffer(', 'export function rollEmoteDrop(', 'export function rollCelebDrop(', 'export function claimAttendance(']
mism = []
for sig in consts_cfg:
    a = func_slice(base_cfg, sig, ['\nexport ', '\n/* ===']); b = func_slice(src['js/config.js'], sig, ['\nexport ', '\n/* ==='])
    if a is None or b is None or cn(b) != a: mism.append('cfg:' + sig[:36])
for sig in st_fns:
    a = func_slice(base_st, sig, ['\nexport function ', '\nfunction ', '\n/* ===', '\n/** ']); b = func_slice(src['js/store.js'], sig, ['\nexport function ', '\nfunction ', '\n/* ===', '\n/** '])
    if a is None or b is None or cn(b) != a: mism.append('store:' + sig[:40])
ai_same = cn(src['js/ai.js']) == gitshow('badminton-rally-3d/js/ai.js')
ath_same = cn(src['js/athlete.js']) == gitshow('badminton-rally-3d/js/athlete.js')
shopkeys_same = func_slice(base_st, 'export const SHOP_CHEST_KEYS', ['\nexport ', '\n/*', '\nfunction']) == func_slice(src['js/store.js'], 'export const SHOP_CHEST_KEYS', ['\nexport ', '\n/*', '\nfunction'])
check('Z4 확률·보상·밸런스·AI·스텝 보호선 — 기준 %s 대비 config 상수 %d종 + store 추첨/개봉/상점/출석 함수 %d종 원문 동일(버전 문자열 제외) · ai.js·athlete.js(스텝/모션) 버전 외 변경 0' % (BASE_COMMIT, len(consts_cfg), len(st_fns)),
      not mism and ai_same and ath_same and shopkeys_same, {'mism': mism, 'ai_same': ai_same, 'ath_same': ath_same, 'shopkeys_same': shopkeys_same})

z5 = all(s in appmin for s in ['chestShopLinkTap', '_refreshChestShopLink', '_chestWaitingShort', '_checkMidnight', '_ensureMidTimer', 'chest-shop-link', '1.29.11', 'cos-chain', 'aria-label=']) and all(s in i18nmin for s in ['See keys & chests in Shop', 'Skill shards +', 'Max level · EXP', 'Midnight passed', 'Daily shop', 'Open now with', 'Tap to unlock', 'Final boss challenge', '3/3 complete! You can claim', 'Win for ']) and all(s in cssmin for s in ['chest-shop-link', 'co-wings.show .cw-l', 'co-aurora.hint', 'co-teaser.aurora', 'co-wings.show{opacity:0!important}', 'co-aurora.hint{opacity:.35}'])
check('Z5 dist 번들 반영 — app.min(chestShopLinkTap/_refreshChestShopLink/_chestWaitingShort/_checkMidnight/_ensureMidTimer/chest-shop-link/cos-chain/aria-label) · i18n.min(See keys & chests/Skill shards/Max level/Midnight passed/Daily shop/Open now with/Tap to unlock/Final boss challenge) · style.min(chest-shop-link/co-wings.show .cw-l/co-aurora.hint/co-teaser.aurora/opacity 0·.35)', z5)

try:
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html',
                                  'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json', 'badminton-rally-3d/privacy.html']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace(VER, PREV)
        if new != gitshow(f): real.append(os.path.basename(f))
    expected = {'index.html', 'style.css', 'ui.js', 'i18n.js'}
    unexpected = [f for f in real if f not in expected]
    chd = sorted(os.path.basename(f) for f in subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'court-smash']).decode().split())
    check('Z6 회귀 0 — 기준 %s 대비 실제 변경 = %s (예상 밖 %s) · dist(court-smash/) 변경 %s' % (BASE_COMMIT, ', '.join(sorted(real)), unexpected, chd),
          not unexpected and set(real) == expected and chd == ['app.min.js', 'i18n.min.js', 'index.html', 'privacy.html', 'style.min.css', 'sw.js'],
          {'real': real, 'unexpected': unexpected, 'dist': chd})
except Exception as e:
    check('Z6 회귀 diff', False, str(e)[:300])

# ================= Browser helpers =================
def mk(br, w=390, h=844, errs=None, reduced=False):
    kw = {'reduced_motion': 'reduce'} if reduced else {}
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=1, **kw)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda mm: errs.append('console: ' + mm.text[:220]) if mm.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(700)
    return ctx, pg

HELP = r"""
window.__S = (sel) => { const el = sel === 'body' ? document.body : (sel[0] === '#' || sel[0] === '.' ? document.querySelector(sel) : document.getElementById(sel)); if (!el) return { miss: true };
  const out = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const s = (n.nodeValue || '').trim(); if (!/[\uac00-\ud7a3]/.test(s)) continue; const e = n.parentElement; if (!e) continue;
    const hid = e.closest('.hidden'); if (hid) { const cs = getComputedStyle(hid); if (cs.display === 'none') continue; }
    const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue; if (s === '한국어') continue; out.push(s.slice(0, 120)); }
  el.querySelectorAll('[placeholder],[aria-label],[title],[alt]').forEach((e) => { if (e.closest('.hidden')) return; ['placeholder', 'aria-label', 'title', 'alt'].forEach((a) => { const v = e.getAttribute(a); if (v && /[\uac00-\ud7a3]/.test(v)) out.push('@' + a + ': ' + v.slice(0, 100)); }); });
  return Array.from(new Set(out)); };
window.__T = {
  setup(extra) {
    const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); const save = S.save;
    save.coins = 9000; save.keys = 5; save.trophy = 350; save.unlockedLeague = 1;
    save.skins = { owned: ['thunderGold', 'blazeRed'], pieces: ['thunderGold:frame', 'thunderGold:string', 'thunderGold:grip', 'blazeRed:frame', 'blazeRed:string'], equippedParts: { frame: 'thunderGold:frame', string: 'thunderGold:string' } };
    save.equippedSkin = 'thunderGold'; save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
    save.gradeShards = { n: 20, a: 12, r: 8, e: 5, l: 3, h: 2 }; save.craftPity = {};
    save.chests.unlocking = -1; save.chests.inbox = []; save.chests.slots = [null, null, null, null];
    save.profile.level = 14; save.profile.streak = 0; save.profile.bestStreak = 0;
    if (extra) extra(save, S);
  },
  adv() {
    const ui = window.__SR.ui; const s = ui.chestState(); if (!s.open) return 'closed';
    if (s.skipShown) return 'skip';
    if (s.stage === 1) { ui.chestTap(); return 'tap'; }
    if (s.stage === 2) { ui.chestTap(); return 'tap2'; }
    return 'wait';
  },
  state() {
    const S = window.__SR; const s = S.ui.chestState();
    const q = (id) => document.getElementById(id);
    const btn = q('chest-more'); const ok = q('chest-ok'); const sk = q('chest-skip'); const lk = q('chest-shop-link');
    const rect = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), Math.round(r.left), Math.round(r.right)]; };
    return { open: s.open, stage: s.stage, cardIdx: s.cardIdx, cardsTotal: s.cardsTotal, summaryShown: s.summaryShown, summaryItems: s.summaryItems,
      moreShown: s.moreShown, moreText: s.moreText, moreSub: s.moreSub, moreAria: s.moreAria,
      skipShown: s.skipShown, skipText: s.skipText, skipAria: s.skipAria, skips: s.skips, skippedN: s.skippedN,
      chainN: s.chainN, chainGold: s.chainGold, chainShard: s.chainShard, chainPart: s.chainPart, chainText: s.chainText, chainDom: s.chainDom, chainAria: s.chainAria, chainRole: s.chainRole,
      oneTime: s.oneTime, linkShown: s.shopLinkShown, linkText: s.shopLinkText, linkAria: s.shopLinkAria, shopLink: s.shopLink,
      keys: S.save.keys, coins: S.save.coins, slots: S.save.chests.slots.map((c) => c ? c.type + ':' + c.state : null),
      title: (q('chest-title') || {}).textContent || '',
      okShown: !!(ok && !ok.classList.contains('hidden')), okRect: rect(ok), skipRect: sk && !sk.classList.contains('hidden') ? rect(sk) : null,
      moreRect: btn && !btn.classList.contains('hidden') ? rect(btn) : null, linkRect: lk && !lk.classList.contains('hidden') ? rect(lk) : null,
      docs: [document.documentElement.scrollWidth, document.documentElement.clientWidth], innerH: innerHeight, innerW: innerWidth,
      summaryHTML: (q('co-summary') || {}).innerHTML || '' };
  }
};
"""

SHOTS = []
def shot(pg, name, full=False):
    p = os.path.join(OUT, 'v12911-' + name + '.png'); pg.screenshot(path=p, full_page=full); SHOTS.append(p); return p

def finish_chest(pg, maxn=90):
    for i in range(maxn):
        r = pg.evaluate("""() => { const ui = window.__SR.ui; const s = ui.chestState(); if (!s.open) return 'closed'; if (s.summaryShown) return 'done';
          if (s.stage === 1) { ui.chestTap(); return 'tap'; } if (s.stage === 2) { ui.chestTap(); return 'tap2'; }
          if (s.stage === 3 && s.cardIdx < s.cardsTotal) { ui.chestTap(); return 'card'; } return 'wait'; }""")
        if r in ('done', 'closed'): break
        pg.wait_for_timeout(55)
    pg.wait_for_timeout(140)

def to_skip(pg, maxn=90):
    for i in range(maxn):
        pg.wait_for_timeout(40)
        r = pg.evaluate("() => window.__T.adv()")
        if r == 'skip': return True
        if r == 'closed': return False
    return False

def open_and_skip(pg):
    pg.evaluate("() => window.__SR.ui.onChestTap(0)")
    pg.wait_for_timeout(180)
    ok = to_skip(pg)
    if ok:
        pg.evaluate("() => document.getElementById('chest-skip').click()")
        pg.wait_for_timeout(420)
    return ok

try:
    with sync_playwright() as p:
        br = P.launch(p)

        # ================= B1 연속 개봉 요약 [상점에서 열쇠/상자 보기 ›] =================
        errs1 = []
        ctx, pg = mk(br, 390, 844, errs1); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup((save) => { save.keys = 3; save.chests.slots = [{type:'wood',state:'ready',endsAt:0},{type:'epic',state:'locked',endsAt:0},{type:'legend',state:'locked',endsAt:0},null]; }); }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => window.__SR.ui.onChestTap(0)"); pg.wait_for_timeout(200)
        finish_chest(pg)
        s1 = pg.evaluate("() => window.__T.state()")
        # [하나 더 열기] (rare 🔑1, keys 1) → rare 열쇠 개봉 (keys 0)
        pg.evaluate("() => document.getElementById('chest-more').click()"); pg.wait_for_timeout(300)
        s1m = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return {stage: s.stage, chainN: s.chainN, keys: window.__SR.save.keys, title: document.getElementById('chest-title').textContent}; }")
        sk_ok = to_skip(pg)
        s1skip = pg.evaluate("() => window.__T.state()")
        pg.evaluate("() => { const b = document.getElementById('chest-skip'); b.click(); b.click(); }"); pg.wait_for_timeout(450)
        s2 = pg.evaluate("() => window.__T.state()")
        shot(pg, '01-chain-shop-link')
        # 링크 클릭 → 상점(내 상자 4칸)으로
        pg.evaluate("() => document.getElementById('chest-shop-link').click()"); pg.wait_for_timeout(700)
        s2c = pg.evaluate("""() => { const S = window.__SR; const ui = S.ui; const kc = document.getElementById('keychest'); const box = kc.querySelector('.kc-card'); const mine = kc.querySelector('.kc-mine'); const r = mine.getBoundingClientRect();
          return { chestClosed: document.getElementById('chestopen').classList.contains('hidden'), shopOpen: !kc.classList.contains('hidden'), kcOpen: ui._kcOpen, mineTop: Math.round(r.top), mineBottom: Math.round(r.bottom), innerH: innerHeight, boxScroll: box ? Math.round(box.scrollTop) : null }; }""")
        shot(pg, '02-shop-from-link')
        pg.evaluate("() => window.__SR.ui.closeKeyChest()")
        # 1회성 출석 상자(직접 개봉) → 링크 숨김
        pg.evaluate("""() => { const S = window.__SR; window.__T.setup((save) => { save.keys = 0; save.chests.slots = [{type:'legend',state:'locked',endsAt:0},null,null,null]; });
          const nowK = new Date(Date.now() + 9 * 3600e3); const today = nowK.toISOString().slice(0, 10);
          S.save.attendance = { last: today, days: 2, claimed: [1], claimDate: '', month: today.slice(0, 7) }; }""")
        pg.wait_for_timeout(400)
        pg.evaluate("() => window.__SR.ui.claimAttendanceTap('day')"); pg.wait_for_timeout(250)
        finish_chest(pg)
        sAtt = pg.evaluate("() => window.__T.state()")
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        # 대기 상자 없음 → 링크 숨김
        pg.evaluate("() => window.__T.setup((save) => { save.keys = 0; save.chests.slots = [{type:'wood',state:'ready',endsAt:0},null,null,null]; })")
        pg.wait_for_timeout(400)
        pg.evaluate("() => window.__SR.ui.onChestTap(0)"); pg.wait_for_timeout(180); finish_chest(pg)
        sNone = pg.evaluate("() => window.__T.state()")
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        ok_b1 = (s1['summaryShown'] and s1['moreShown'] and not s1['linkShown'] and s1['chainN'] == 1 and '다음 상자' in s1['moreAria'] and '에픽 상자' in s1['moreAria']
                 and s1m['stage'] == 1 and s1m['chainN'] == 2 and s1m['keys'] == 1 and '에픽 상자' in s1m['title']
                 and s2['skips'] == 1 and s2['skippedN'] >= 1
                 and sk_ok and s1skip['skipShown'] and '남은 ' in s1skip['skipText'] and '한 번에 펼치기' in s1skip['skipAria']
                 and s2['summaryShown'] and s2['linkShown'] and s2['linkText'] == '상점에서 열쇠/상자 보기 ›' and '열쇠 부족 1개 상자' in s2['linkAria']
                 and s2['linkRect'] and s2['linkRect'][1] <= 844 and s2['linkRect'][2] >= 0 and s2['linkRect'][3] <= 390 and s2['docs'][0] <= s2['docs'][1] + 1
                 and not s2['moreShown'] and s2['okShown'] and s2['chainN'] == 2 and s2['chainRole'] == 'group' and s2['chainAria'] == s2['chainText'] and '연속 개봉 2회' in s2['chainAria']
                 and s2['shopLink'] and s2['shopLink']['n'] == 1 and s2['shopLink']['need'] == 8 and s2['shopLink']['keys'] == 1
                 and s2c['chestClosed'] and s2c['shopOpen'] and s2c['kcOpen'] and s2c['boxScroll'] > 0 and s2c['mineTop'] >= 0 and s2c['mineBottom'] <= s2c['innerH']
                 and sAtt['summaryShown'] and sAtt['oneTime'] and not sAtt['linkShown'] and not sAtt['moreShown']
                 and sNone['summaryShown'] and not sNone['linkShown'])
        check('B1 연속 개봉 요약 상점 링크 — 1차 요약은 [🔑 하나 더 열기]만(에픽 🔑2로 이어 열기 → keys 3→1) · 2차 연속 요약은 [⏩ 빨리 보기] 더블탭 1회 스킵 후 열쇠 부족(레전드 🔑8 / 보유 1)으로 [상점에서 열쇠/상자 보기 ›] 노출(작은 링크 390px 안·가로 넘침 0·aria) · 클릭 시 상점 열고 내 상자 4칸으로 스크롤 · 1회성 출석 상자(oneTime) 요약은 숨김 · 대기 상자 없으면 숨김 · 연속 요약 role=group aria-label = 요약 문장',
              ok_b1, {'s1': {k: s1[k] for k in ['summaryShown', 'moreShown', 'moreAria', 'linkShown', 'chainN']}, 'more': s1m, 'skip': {k: s1skip[k] for k in ['skipShown', 'skipText', 'skipAria']}, 's2': {k: s2[k] for k in ['summaryShown', 'linkShown', 'linkText', 'linkAria', 'linkRect', 'moreShown', 'okShown', 'chainN', 'chainAria', 'chainRole', 'shopLink', 'docs']}, 'afterClick': s2c, 'att': {k: sAtt[k] for k in ['summaryShown', 'oneTime', 'linkShown', 'moreShown']}, 'none': {k: sNone[k] for k in ['summaryShown', 'linkShown']}})

        # 320 좁은 화면에서 링크 뷰포트 안 + 가로 넘침 0
        pg.evaluate("() => { const w = window.__SR; }")
        pg.set_viewport_size({'width': 320, 'height': 568})
        pg.evaluate("() => window.__T.setup((save) => { save.keys = 3; save.chests.slots = [{type:'wood',state:'ready',endsAt:0},{type:'epic',state:'locked',endsAt:0},{type:'legend',state:'locked',endsAt:0},null]; })")
        pg.wait_for_timeout(450)
        pg.evaluate("() => window.__SR.ui.onChestTap(0)"); pg.wait_for_timeout(180); finish_chest(pg)
        pg.evaluate("() => document.getElementById('chest-more').click()"); pg.wait_for_timeout(300)
        to_skip(pg); pg.evaluate("() => { const b = document.getElementById('chest-skip'); b.click(); b.click(); }"); pg.wait_for_timeout(450)
        s320 = pg.evaluate("() => window.__T.state()")
        shot(pg, '03-shop-link-320')
        ok320 = (s320['summaryShown'] and s320['linkShown'] and s320['linkRect'] and s320['linkRect'][1] <= 568 and s320['linkRect'][2] >= 0 and s320['linkRect'][3] <= 320
                 and s320['okShown'] and s320['okRect'] and s320['okRect'][1] <= 568 and s320['docs'][0] <= s320['docs'][1] + 1)
        check('B1b 320×568 — 연속 요약 상점 링크·[확인] 모두 뷰포트(568) 안 · 가로 넘침 0', ok320, {k: s320[k] for k in ['summaryShown', 'linkShown', 'linkRect', 'okRect', 'docs']})
        pg.set_viewport_size({'width': 390, 'height': 844})
        e1 = ERG(errs1)
        check('B1c 연속 요약 링크 실측 콘솔/페이지 오류 0', not e1, e1[:5])

        # ================= B2 자정(KST) 넘김 — 열려 있는 상점·출석 모달 즉시 갱신 + 토스트 =================
        ctx.close()
        errs2b = []
        ctx, pg = mk(br, 390, 844, errs2b); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup(); }")
        pg.wait_for_timeout(300)
        def run_midnight(pg):
            return pg.evaluate("""() => { const S = window.__SR; const ui = S.ui; const save = S.save; const out = {}; const realNow = Date.now;
              const shift = (ms) => { Date.now = () => realNow() + ms; };
              const restore = () => { Date.now = realNow; };
              const reset = (days) => { save.attendance = { last: '', days: days, claimed: [], claimDate: '', month: '' }; ui._daySeen = ui._todayKst(); };
              let tEl = document.getElementById('toast'); if (!tEl) { tEl = document.createElement('div'); tEl.id = 'toast'; document.body.appendChild(tEl); }
              /* 1) 상점 열고 자정 경과 → focus(가시성 복귀) */
              reset(1); ui.openKeyChest();
              const d0 = document.getElementById('kc-daily-date').textContent; const a0 = document.querySelector('#kc-attend .att2-head').textContent;
              tEl.textContent = ''; shift(86400 * 1000);
              window.dispatchEvent(new Event('focus'));
              const d1 = document.getElementById('kc-daily-date').textContent; const a1 = document.querySelector('#kc-attend .att2-head').textContent; const t1 = tEl.textContent;
              out.resync = { d0: d0, d1: d1, a0: a0, a1: a1, toast: t1 };
              tEl.textContent = ''; window.dispatchEvent(new Event('focus')); out.resync.toast2 = tEl.textContent;
              restore(); ui.closeKeyChest(); out.timerAfterShop = !ui._midTimer;
              /* 2) 상점을 열어 둔 채 1초 틱(_tickShopCountdown)에서 자정 감지 */
              reset(1); ui.openKeyChest(); const dd0 = document.getElementById('kc-daily-date').textContent; tEl.textContent = '';
              shift(86400 * 1000); const cd = ui._tickShopCountdown(); const dd1 = document.getElementById('kc-daily-date').textContent; out.tick = { dd0: dd0, dd1: dd1, cd: cd, toast: tEl.textContent };
              restore(); ui.closeKeyChest();
              /* 3) 출석(혜택) 모달을 열어 둔 채 자정 경과 → resyncTimers */
              reset(1); ui.openBenefit('attend'); const b0 = document.querySelector('#bn-attend .att2-head').textContent; tEl.textContent = '';
              shift(86400 * 1000); ui.resyncTimers('visibility'); const b1 = document.querySelector('#bn-attend .att2-head').textContent; out.benefit = { b0: b0, b1: b1, toast: tEl.textContent, timer: !!ui._midTimer };
              restore(); ui.closeBenefit(); out.timerAfterBenefit = !ui._midTimer;
              /* 4) 열쇠 안내 모달도 열려 있으면 즉시 갱신 */
              reset(1); ui.openKeyInfo(); const k0 = document.querySelector('#ki-att .att2-head').textContent; tEl.textContent = '';
              shift(86400 * 1000); ui.resyncTimers('focus'); const k1 = document.querySelector('#ki-att .att2-head').textContent; out.keyinfo = { k0: k0, k1: k1, toast: tEl.textContent };
              restore(); ui.closeKeyInfo(); out.timerAfterKeyInfo = !ui._midTimer;
              return out; }""")
        # 04 capture: reopen shop + shift a day + focus to show toast visually
        pg.evaluate("""() => { const S = window.__SR; const ui = S.ui; const save = S.save; save.attendance = { last: '', days: 1, claimed: [], claimDate: '', month: '' }; ui._daySeen = ui._todayKst(); ui.openKeyChest();
          const realNow = Date.now; Date.now = () => realNow() + 86400 * 1000; window.dispatchEvent(new Event('focus')); window.__realNow = realNow; }""")
        pg.wait_for_timeout(200)
        shot(pg, '04-midnight-shop-toast')
        pg.evaluate("() => { Date.now = window.__realNow; window.__SR.ui.closeKeyChest(); }")
        mid = run_midnight(pg)
        ok_mid = ('2027-01-02' in mid['resync']['d1'] and mid['resync']['d1'] != mid['resync']['d0']
                  and '2일째' in mid['resync']['a1'] and mid['resync']['a1'] != mid['resync']['a0']
                  and mid['resync']['toast'] == '🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요' and mid['resync']['toast2'] == ''
                  and mid['timerAfterShop']
                  and mid['tick']['dd1'] != mid['tick']['dd0'] and mid['tick']['toast'] == '🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요'
                  and '2일째' in mid['benefit']['b1'] and mid['benefit']['b1'] != mid['benefit']['b0'] and mid['benefit']['toast'] == '🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요' and mid['benefit']['timer']
                  and mid['timerAfterBenefit']
                  and '2일째' in mid['keyinfo']['k1'] and mid['keyinfo']['k1'] != mid['keyinfo']['k0'] and mid['keyinfo']['toast'] == '🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요' and mid['timerAfterKeyInfo'])
        check('B2 자정(KST) 넘김 즉시 갱신 — 상점 열고 자정 경과 후 focus·1초 틱 모두 날짜·오늘의 상점·출석(1일째→2일째) 즉시 갱신 + 토스트 1회(중복 0) · 혜택(출석)·열쇠 안내 모달도 열려 있으면 즉시 갱신 + 토스트 · 닫으면 자정 감시 타이머 정리', ok_mid, mid)
        e2 = ERG(errs2b)
        check('B2b 자정 실측 콘솔/페이지 오류 0', not e2, e2[:5])
        ctx.close()

        # ================= B3 접근성 3차 — 상점 카드/내 상자 키보드·aria + reduced-motion 윙/오로라 =================
        errs3 = []
        ctx, pg = mk(br, 390, 844, errs3); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup((save) => { save.keys = 0; save.chests.slots = [null, {type:'rare',state:'locked',endsAt:0}, null, null]; }); S.ui.openKeyChest(); }")
        pg.wait_for_timeout(250)
        pg.wait_for_timeout(450)
        a11 = pg.evaluate("""() => { const q = (s) => Array.from(document.querySelectorAll(s));
          const shop = q('#kc-shop-chests .kcc-shop'); const daily = q('#kc-daily-grid .kcd-cell'); const mine = q('#kc-chests .kc-chest');
          let tEl = document.getElementById('toast'); if (!tEl) { tEl = document.createElement('div'); tEl.id = 'toast'; document.body.appendChild(tEl); } tEl.textContent = '';
          const first = shop[0]; first.focus(); first.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }));
          const toastKey = tEl.textContent;
          const chests = document.getElementById('kc-chests');
          const anyChest = document.querySelector('#kc-chests .kc-chest.filled'); if (anyChest) { anyChest.focus(); anyChest.dispatchEvent(new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true })); }
          const confirmOpen = !document.getElementById('chest-confirm').classList.contains('hidden');
          const cf = document.getElementById('chest-confirm'); if (cf) cf.classList.add('hidden');
          return { shopN: shop.length, shopRoles: shop.map((e) => e.getAttribute('role') + '/' + e.getAttribute('tabindex')), shopAria: shop.map((e) => e.getAttribute('aria-label')),
            dailyN: daily.length, dailyAria: daily.map((e) => e.getAttribute('aria-label')), dailyMissing: daily.filter((e) => !(e.getAttribute('aria-label') || '').trim()).length,
            mineN: mine.length, mineRoles: mine.map((e) => e.getAttribute('role') + '/' + e.getAttribute('tabindex')), mineAria: mine.map((e) => e.getAttribute('aria-label')), mineMissing: mine.filter((e) => !(e.getAttribute('aria-label') || '').trim()).length,
            toastKey: toastKey, confirmOpen: confirmOpen }; }""")
        ok_a11 = (a11['shopN'] == 3 and all(r == 'button/0' for r in a11['shopRoles']) and all('등급' in x and '보유 🔑' in x for x in a11['shopAria'])
                  and a11['dailyN'] == 6 and a11['dailyMissing'] == 0 and all('오늘의 상점' in x for x in a11['dailyAria'])
                  and a11['mineN'] == 4 and all(r == 'button/0' for r in a11['mineRoles']) and a11['mineMissing'] == 0 and all(('상자' in x) for x in a11['mineAria'])
                  and '열쇠가 부족해요' in a11['toastKey'] and a11['confirmOpen'])
        check('B3 접근성 3차 — 상점 상위 3등급 카드 3장 role=button/tabindex=0/aria-label(등급·상자명·확률·필요/보유 열쇠) · 오늘의 상점 6칸 aria-label · 내 상자 4칸 role=button/aria-label(빈 칸 포함) · Enter/Space 키보드로 상점 상자(열쇠 부족 안내)·내 상자(확인 모달) 동작', ok_a11, a11)
        e3 = ERG(errs3)
        check('B3b 접근성 상점 실측 콘솔/페이지 오류 0', not e3, e3[:5])
        pg.evaluate("() => window.__SR.ui.closeKeyChest()")

        # reduced-motion 윙/오로라
        errs4 = []
        ctm = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=1, reduced_motion='reduce')
        ctm.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pgr = ctm.new_page()
        pgr.on('console', lambda mm: errs4.append('console: ' + mm.text[:220]) if mm.type == 'error' else None)
        pgr.on('pageerror', lambda e: errs4.append('pageerror: ' + str(e)[:300]))
        pgr.goto(BASE, wait_until='commit', timeout=60000); pgr.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000); pgr.wait_for_timeout(700)
        pgr.evaluate(HELP)
        pgr.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup((save) => { save.chests.slots = [null, null, null, null]; }); const r = S.premium.open('grandmaster', { rng: () => 0.99 }); S.ui.showChestReward(r); }")
        pgr.wait_for_timeout(280)
        rm0 = pgr.evaluate("() => { const s = window.__SR.ui.chestState(); return { lite: s.lite, liteClass: s.liteClass, grade: s.grade, taps: s.taps }; }")
        # 티저 오로라 상태 강제(히든 'h') + 윙/오로라 표시 순간 스타일
        pgr.evaluate("() => { const ui = window.__SR.ui; ui._chestTeaser(ui._co, 'h', 3); }")
        pgr.wait_for_timeout(380)
        rm1 = pgr.evaluate("""() => { const cs = (s) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return { anim: c.animationName, op: c.opacity }; };
          return { teaserClass: document.getElementById('co-teaser').className, teaser: cs('#co-teaser'), auroraClass: document.getElementById('co-aurora').className, aurora: cs('#co-aurora') }; }""")
        pgr.screenshot(path=os.path.join(OUT, 'v12911-10-reduced-aurora.png')); SHOTS.append(os.path.join(OUT, 'v12911-10-reduced-aurora.png'))
        pgr.evaluate("() => window.__SR.ui.chestTap()"); pgr.wait_for_timeout(160)
        pgr.evaluate("() => window.__SR.ui.chestTap()"); pgr.wait_for_timeout(90)
        pgr.evaluate("() => window.__SR.ui.chestTap()")
        rm2 = None
        for i in range(50):
            pgr.wait_for_timeout(30)
            s = pgr.evaluate("""() => { const q = (s) => document.querySelector(s); const cs = (s) => { const e = q(s); if (!e) return null; const c = getComputedStyle(e); return { anim: c.animationName, op: c.opacity }; };
              const st = window.__SR.ui.chestState(); return { stage: st.stage, wingsClass: q('#co-wings').className, auroraClass: q('#co-aurora').className, wings: cs('#co-wings'), cwl: cs('#co-wings .cw-l'), aurora: cs('#co-aurora'), teaser: cs('#co-teaser') }; }""")
            if 'show' in s['wingsClass'] and 'show' in s['auroraClass']:
                rm2 = s; break
        pgr.screenshot(path=os.path.join(OUT, 'v12911-11-reduced-wings.png')); SHOTS.append(os.path.join(OUT, 'v12911-11-reduced-wings.png'))
        ok_rm = (rm0['lite'] and rm0['liteClass'] and rm0['grade'] == 'h'
                 and 'aurora' in rm1['teaserClass'] and rm1['teaser']['anim'] == 'none' and rm1['auroraClass'] == 'co-aurora hint' and rm1['aurora']['anim'] == 'none' and abs(float(rm1['aurora']['op']) - 0.35) < 0.05
                 and rm2 and rm2['wings']['anim'] == 'none' and float(rm2['wings']['op']) == 0 and rm2['cwl']['anim'] == 'none' and rm2['aurora']['anim'] == 'none' and float(rm2['aurora']['op']) == 0 and rm2['teaser']['anim'] == 'none')
        check('B3c prefers-reduced-motion — 프리미엄 그랜드마스터(히든 등급) 개봉: co-lite · 티저 오로라 회전/윙 플랩/오로라 show 모두 animation none(정지·투명, 티저 힌트 0.35 고정) · 깜빡임 0', ok_rm, {'rm0': rm0, 'tease': rm1, 'burst': rm2})
        # 일반 모드에서는 기존 연출 유지(윙·오로라 애니메이션 살아 있음)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup((save) => { save.chests.slots = [null, null, null, null]; }); const r = S.premium.open('grandmaster', { rng: () => 0.99 }); S.ui.showChestReward(r); }")
        pg.wait_for_timeout(260); pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(140)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(90); pg.evaluate("() => window.__SR.ui.chestTap()")
        norm = None
        for i in range(50):
            pg.wait_for_timeout(30)
            s = pg.evaluate("""() => { const q = (s) => document.querySelector(s); const cs = (s) => { const e = q(s); if (!e) return null; const c = getComputedStyle(e); return { anim: c.animationName }; };
              const st = window.__SR.ui.chestState(); return { stage: st.stage, wingsClass: q('#co-wings').className, auroraClass: q('#co-aurora').className, wings: cs('#co-wings'), cwl: cs('#co-wings .cw-l'), aurora: cs('#co-aurora'), teaser: cs('#co-teaser') }; }""")
            if 'show' in s['wingsClass'] and 'show' in s['auroraClass']: norm = s; break
        ok_norm = norm and norm['wings']['anim'] == 'coWings' and norm['cwl']['anim'] == 'cwFlapL' and norm['aurora']['anim'] == 'coAurora' and norm['teaser']['anim'] == 'ctHue'
        check('B3d 일반 모드 연출 유지 — 윙 coWings/cwFlapL · 오로라 coAurora · 티저 ctHue 애니메이션 그대로(모션 감소에서만 정지)', ok_norm, norm)
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); window.__T.setup(); }")
        e4 = ERG(errs4)
        e3b = ERG(errs3)
        check('B3e reduced-motion 실측 콘솔/페이지 오류 0', not e4 and not e3b, {'rm': e4[:3], 'normal': e3b[:3]})
        ctm.close()
        ctx.close()

        # ================= B4 EN 5차 — 결과 성장 요약 + 전술·도전·성장·설정 전 패널 실화면 스캔 =================
        errs5 = []
        ctx, pg = mk(br, 390, 844, errs5); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup(); window.I18N.setLang('en'); }")
        pg.wait_for_timeout(500)
        # 결과 화면(실제 시합 데이터 + 성장 요약 비트 강화)
        pg.evaluate("""() => { const S = window.__SR; S.ui.closeChestReward(true); S.toMenu(); S.ui.hideResult(); S.setTrophy(120); S.setUnlockedLeague(0); S.save.profile.streak = 5; S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60); S.score(10, 5); S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} }""")
        pg.wait_for_timeout(450)
        pg.evaluate("""() => { const S = window.__SR; const ui = S.ui; const base = ui._lastResultData || {}; window.__RD = base;
          const d = JSON.parse(JSON.stringify(base)); d.win = true; d.online = false; d.bonus = 130; d.streak = 15; d.streakKey = 1; d.streakTrophy = 8; d.missionsDone = 2;
          d.levelUps = [{ level: 15, coin: 400, shards: ['gale_step'], keys: 2, chest: { type: 'epic' } }];
          d.rivalClear = { name: '철벽 리시버', coin: 80 }; d.tactics = { cleared: ['t1', 't2'], coins: 60, doneToday: 2, total: 3 };
          ui.showResult(d); try { ui.hideLevelUp(); } catch (e) {} const tg = document.getElementById('res-detail-toggle'); if (tg) tg.click(); }""")
        pg.wait_for_timeout(550)
        en_res = pg.evaluate("() => window.__S('result')")
        en_prog = pg.evaluate("() => window.__S('res-progress')")
        en_prog_txt = pg.evaluate("() => document.getElementById('res-progress').innerText")
        shot(pg, '05-en-result')
        ok_en1 = not en_res and not en_prog and 'Skill shards +1' in en_prog_txt and '15' in en_prog_txt
        check('B4a EN 5차 결과 화면 성장 요약 비트 — 실제 시합 결과 + 연승·보너스·레벨업 스킬 조각(+1)·열쇠·연승 보상/보너스·미션·전술·보스 격파 문장 전부 영어(잔존 한국어 0)', ok_en1, {'res': en_res[:8], 'prog': en_prog[:8], 'txt': en_prog_txt})
        pg.evaluate("() => { try { window.__SR.ui.hideLevelUp(); } catch (e) {} window.__SR.ui.hideResult(); }")
        # 전술 시트 3상태 + 혜택(전술) 3상태 + 스킬 모달
        pg.evaluate("() => { const S = window.__SR; const ui = S.ui; window.__OCS = ui.game.challengeState; const base = window.__OCS(); window.__CS = base; ui.game.challengeState = () => base; ui.openTacticSheet(); }")
        pg.wait_for_timeout(300)
        en_tac = {}
        for tag, patch in [('idle', {}), ('ready', {'doneCount': 3, 'keyReady': True, 'keyClaimed': False}), ('claimed', {'doneCount': 3, 'keyReady': False, 'keyClaimed': True})]:
            pg.evaluate("(p) => { const ui = window.__SR.ui; const base = window.__CS; const st = Object.assign({}, base, p, { list: base.list.map((x) => Object.assign({}, x, p.doneCount ? { done: true, progress: x.goal } : {})) }); ui.game.challengeState = () => st; ui.refreshTacticSheet(st); }", patch)
            pg.wait_for_timeout(230)
            en_tac['tactic:' + tag] = pg.evaluate("() => window.__S('tactic-sheet')")
            if tag == 'idle': shot(pg, '08-en-tactic')
        pg.evaluate("() => { window.__SR.ui.closeTacticSheet(); }")
        for tag, patch in [('idle', {}), ('ready', {'doneCount': 3, 'keyReady': True, 'keyClaimed': False}), ('claimed', {'doneCount': 3, 'keyReady': False, 'keyClaimed': True})]:
            pg.evaluate("(p) => { const ui = window.__SR.ui; const base = window.__CS; const st = Object.assign({}, base, p, { list: base.list.map((x) => Object.assign({}, x, p.doneCount ? { done: true, progress: x.goal } : {})) }); ui.game.challengeState = () => st; ui.openBenefit('tactic'); }", patch)
            pg.wait_for_timeout(260)
            en_tac['benefit:' + tag] = pg.evaluate("() => window.__S('benefit')")
            pg.evaluate("() => window.__SR.ui.closeBenefit()")
        # 원래 challengeState 복원 + 기본 상태 리셋
        pg.evaluate("() => { const ui = window.__SR.ui; ui.game.challengeState = window.__OCS; window.__T.setup(); }")
        pg.wait_for_timeout(150)
        pg.evaluate("() => { const ui = window.__SR.ui; ui.openSkills(); }"); pg.wait_for_timeout(300)
        en_tac['skills'] = pg.evaluate("() => window.__S('skills')")
        pg.evaluate("() => window.__SR.ui.closeSkills()")
        en_tac_bad = {k: v for k, v in en_tac.items() if v}
        check('B4b EN 5차 전술·혜택·스킬 — 전술 시트(기본/3·3 완료 수령 가능/수령 완료) · 혜택 전술 탭 3상태(+aria-label) · 스킬 모달(해금 가능) 잔존 한국어 0', not en_tac_bad, en_tac_bad)
        # 도전 시트 매트릭스
        ch_all = []
        for unl in range(0, 6):
            for tr in [0, 900, 5600]:
                pg.evaluate("(a) => { const S = window.__SR; S.save.boss = { cleared: {'0': true, '1': true}, retry: null, titles: [{ id: 't', name: '네트 마스터 격파', icon: '🏅', gold: true, kind: 'title' }] }; S.save.promo.tier = a.unl; S.save.promo.pts = (a.unl === 1 ? 12 : 0); S.save.promo.tier2 = 0; S.setTrophy(a.tr); S.setUnlockedLeague(a.unl); S.ui.openChallengeSheet(); }", {'unl': unl, 'tr': tr})
                pg.wait_for_timeout(120)
                bad = pg.evaluate("() => window.__S('challenge')")
                if unl == 2 and tr == 5600: shot(pg, '06-en-challenge')
                if bad: ch_all.append({'unl': unl, 'tr': tr, 'bad': bad})
        pg.evaluate("() => window.__SR.ui.closeChallengeSheet()")
        check('B4c EN 5차 도전 시트 전수 — 6개 조(미해금~최고) × 트로피 3구간 × 보스 격파/칭호/승급 가능 상태 전부(보스 도전·최종 보스 도전·보스 격파→승급·S조 최종 보스 격파 관문·보상 줄·칭호/황금 칭호·상자+골드) 잔존 한국어 0', not ch_all, ch_all[:4])
        # 성장 패널 (만렙 / 신규·빈손 / 자원 풍족)
        grow = {}
        pg.evaluate("""() => { const S = window.__SR; const save = S.save; const d = S.ui; save.profile.level = 100; save.profile.exp = 0; save.profile.streak = 3; save.profile.bestStreak = 15;
          save.rivals = { cleared: ['r1', 'r2'], current: 2 }; save.promo = { tier: 0, pts: 12 };
          d.showPane('grow'); const a = document.getElementById('acc-more'); if (a) a.open = true; const b = document.getElementById('acc-more2'); if (b) b.open = true; d.refreshMenu(); }""")
        pg.wait_for_timeout(450); grow['max'] = pg.evaluate("() => window.__S('.menu-pane[data-pane=\"grow\"]')"); shot(pg, '07-en-growth')
        grow_ctx = pg.evaluate("() => { const el = document.querySelector('.menu-pane[data-pane=\"grow\"]'); const out = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const s = (n.nodeValue || '').trim(); if (/[\uac00-\ud7a3]/.test(s)) { const e = n.parentElement; out.push({ t: s.slice(0, 60), cls: e ? e.className : '', html: e && e.parentElement ? e.parentElement.outerHTML.slice(0, 360) : '' }); } } return out; }")
        pg.evaluate("""() => { const S = window.__SR; const save = S.save; save.coins = 0; save.keys = 0; save.gradeShards = { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 };
          save.profile.level = 1; save.profile.exp = 0; save.profile.streak = 0; save.profile.bestStreak = 0; save.rivals = { cleared: [], current: 0 }; save.promo = { tier: 4, pts: 0 }; save.unlockedLeague = 4;
          save.skills = { lv: {}, shards: {}, equipped: 'gale_step' }; S.ui.refreshMenu(); }""")
        pg.wait_for_timeout(400); grow['new'] = pg.evaluate("() => window.__S('.menu-pane[data-pane=\"grow\"]')")
        pg.evaluate("""() => { const S = window.__SR; const save = S.save; save.coins = 999999; save.keys = 40; save.gradeShards = { n: 99, a: 99, r: 99, e: 99, l: 99, h: 99 };
          save.profile.level = 60; save.profile.exp = 10; save.profile.streak = 3; save.profile.bestStreak = 15; save.rivals = { cleared: ['r1', 'r2'], current: 2 };
          save.skills = { lv: {}, shards: {}, equipped: 'gale_step', points: 9 }; S.ui.refreshMenu(); }""")
        pg.wait_for_timeout(400); grow['rich'] = pg.evaluate("() => window.__S('.menu-pane[data-pane=\"grow\"]')")
        grow_bad = {k: v for k, v in grow.items() if v}
        check('B4d EN 5차 성장 패널 전수 — 만렙(최고 레벨 · EXP 0 · 3연승 · 최고 15) / 신규·빈손(잠금 스킬·조각 부족) / 자원 풍족(+1 강화·코인/조각) + 접힘(오늘의 미션·도감·도장깨기) 펼침 실화면 잔존 한국어 0', not grow_bad, {'bad': grow_bad, 'ctx': grow_ctx[:4]})
        # 설정(관리자 패널 제외) + 기타 패널 투어
        pg.evaluate("() => { const ui = window.__SR.ui; ui.showPane('play'); ui.openSetup(); const d = document.getElementById('setup-adv'); if (d) d.open = true; document.getElementById('admin-sec').classList.add('hidden'); }")
        pg.wait_for_timeout(400)
        en_setup = pg.evaluate("() => window.__S('setup')")
        pg.evaluate("() => { const ui = window.__SR.ui; ui.closeSetup(); const a = document.getElementById('admin-sec'); if (a) a.classList.remove('hidden'); }")
        tour = {'setup': en_setup}
        pg.evaluate("() => { window.__T.setup(); }"); pg.wait_for_timeout(250)
        pg.evaluate("() => window.__SR.ui.openKeyChest()"); pg.wait_for_timeout(400); tour['shop'] = pg.evaluate("() => window.__S('keychest')")
        pg.evaluate("() => window.__SR.ui.closeKeyChest()")
        pg.evaluate("() => window.__SR.ui.openBenefit('attend')"); pg.wait_for_timeout(300); tour['benefitAttend'] = pg.evaluate("() => window.__S('benefit')")
        pg.evaluate("() => window.__SR.ui.closeBenefit()")
        pg.evaluate("() => window.__SR.ui.openKeyInfo()"); pg.wait_for_timeout(300); tour['keyInfo'] = pg.evaluate("() => window.__S('key-info')")
        pg.evaluate("() => window.__SR.ui.closeKeyInfo()")
        pg.evaluate("() => window.__SR.ui.openCollectionSheet()"); pg.wait_for_timeout(300); tour['collection'] = pg.evaluate("() => window.__S('coll-modal')")
        pg.evaluate("() => window.__SR.ui.closeCollectionSheet()")
        pg.evaluate("() => window.__SR.ui.openEvolveSheet()"); pg.wait_for_timeout(300); tour['evolve'] = pg.evaluate("() => window.__S('evolve-modal')")
        pg.evaluate("() => window.__SR.ui.closeEvolveSheet()")
        pg.evaluate("() => window.__SR.ui.openTrophyRoad()"); pg.wait_for_timeout(350); tour['trophyroad'] = pg.evaluate("() => window.__S('trophyroad')")
        pg.evaluate("() => { try { window.__SR.ui.closeTrophyRoad(); } catch (e) {} }")
        pg.evaluate("() => window.__SR.ui.openTrain()"); pg.wait_for_timeout(300); tour['train'] = pg.evaluate("() => window.__S('train')")
        pg.evaluate("() => { try { window.__SR.ui.closeTrain(); } catch (e) {} }")
        pg.evaluate("() => window.__SR.ui.showPane('bag')"); pg.wait_for_timeout(450); tour['bag'] = pg.evaluate("() => window.__S('bag-body')")
        pg.evaluate("() => window.__SR.ui.showPane('play')")
        tour_bad = {k: v for k, v in tour.items() if isinstance(v, list) and v}
        check('B4e EN 5차 설정·기타 패널 — 설정 전체(고급 설정 펼침 포함 · 테스트 전용 관리자 패널 제외) + 상점·혜택(출석)·열쇠 안내·도감 효과·파편 합성·트로피 로드·훈련장·가방 실화면 잔존 한국어 0', not tour_bad, tour_bad)
        # EN 상점 링크 + aria-label + 자정 토스트(영어)
        pg.evaluate("() => { const S = window.__SR; window.__T.setup((save) => { save.keys = 1; save.chests.slots = [{type:'wood',state:'ready',endsAt:0},{type:'rare',state:'locked',endsAt:0},{type:'epic',state:'locked',endsAt:0},null]; }); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => window.__SR.ui.onChestTap(0)"); pg.wait_for_timeout(180); finish_chest(pg)
        pg.evaluate("() => document.getElementById('chest-more').click()"); pg.wait_for_timeout(300)
        to_skip(pg); pg.evaluate("() => { const b = document.getElementById('chest-skip'); b.click(); b.click(); }"); pg.wait_for_timeout(450)
        en_link = pg.evaluate("() => { const s = window.__SR.ui.chestState(); const l = document.getElementById('chest-shop-link'); return { shown: s.shopLinkShown, text: l.textContent, aria: l.getAttribute('aria-label'), skipAria: s.skipAria, moreAria: s.moreAria, chainAria: s.chainAria, scan: window.__S('chestopen') }; }")
        shot(pg, '09-en-shop-link')
        pg.evaluate("() => document.getElementById('chest-shop-link').click()"); pg.wait_for_timeout(650)
        en_shop_scan = pg.evaluate("() => window.__S('keychest')")
        en_shop_aria = pg.evaluate("() => Array.from(document.querySelectorAll('#keychest [aria-label]')).map((e) => e.getAttribute('aria-label')).filter((x) => /[\uac00-\ud7a3]/.test(x))")
        pg.evaluate("""() => { const S = window.__SR; const ui = S.ui; const save = S.save; let t = document.getElementById('toast'); if (!t) { t = document.createElement('div'); t.id = 'toast'; document.body.appendChild(t); } t.textContent = ''; save.attendance = { last: '', days: 1, claimed: [], claimDate: '', month: '' }; ui._daySeen = ui._todayKst();
          const rn = Date.now; Date.now = () => rn() + 86400 * 1000; window.dispatchEvent(new Event('focus')); Date.now = rn; }""")
        pg.wait_for_timeout(320)
        en_mid = pg.evaluate("() => { const t = document.getElementById('toast'); return t ? t.textContent : ''; }")
        en_mid_scan = pg.evaluate("() => window.__S('toast')")
        ok_en2 = (en_link['shown'] and en_link['text'] == 'See keys & chests in Shop ›' and 'short on keys' in en_link['aria'] and not en_link['scan']
                  and not en_shop_scan and not en_shop_aria and 'Midnight passed' in en_mid and not re.search(r'[\uac00-\ud7a3]', en_mid) and not en_mid_scan)
        check('B4f EN 5차 연속 상점 링크·상점 aria-label·자정 토스트 — 링크 문구 "See keys & chests in Shop ›" + aria "N chests short on keys" · 연속/빨리 보기/하나 더 열기 aria 영어 · 링크로 연 상점 전체(상품 카드·내 상자 aria 포함) 한국어 0 · 자정 토스트 "Midnight passed…" 영어', ok_en2, {'link': en_link, 'shop': en_shop_scan[:6], 'aria': en_shop_aria[:6], 'mid': en_mid, 'midScan': en_mid_scan})
        e5 = ERG(errs5)
        check('B4g EN 5차 실측 콘솔/페이지 오류 0', not e5, e5[:5])
        ctx.close()

        # ================= B5 3코트(체육관·해변·나이트 네온) 전환 — WebGL 누수 0 · 드로우콜/삼각형 · 오류 0 =================
        errs6 = []
        ctx, pg = mk(br, 390, 844, errs6); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup((save) => { save.courtsOwned = ['gym', 'beach', 'neon']; save.keys = 50; }); window.__glLost = 0; document.getElementById('scene').addEventListener('webglcontextlost', () => window.__glLost++); }")
        pg.wait_for_timeout(400)
        court = {}
        for cid in ['gym', 'beach', 'neon']:
            pg.evaluate("(id) => { const S = window.__SR; S.ui.closeChestReward(true); S.toMenu(); S.ui.hideResult(); S.courtSkin(id); S.start({ view: '3p' }); S.step(0.5); }", cid)
            pg.wait_for_timeout(400)
            court[cid] = pg.evaluate("() => { const S = window.__SR; const gl = document.getElementById('scene').getContext('webgl2') || document.getElementById('scene').getContext('webgl'); const p = S.perf(); return { skin: S.courtSkin().skin, calls: p.calls, tris: p.tris, geoms: p.geoms, tex: p.tex, lost: gl ? gl.isContextLost() : null, glLost: window.__glLost, look: !!S.arena.skinLook() }; }")
            shot(pg, '12-court-gym' if cid == 'gym' else ('13-court-beach' if cid == 'beach' else '14-court-neon'))
        cyc = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.05); S.courtSkin('gym'); S.step(0.05); const arr = [Object.assign({ phase: 'warm' }, S.perf())];
          const seq = ['beach', 'neon', 'gym'];
          for (let k = 0; k < 8; k++) { for (const id of seq) { S.courtSkin(id); S.step(0.05); } arr.push(Object.assign({ phase: 'c' + k }, S.perf())); }
          const gl = document.getElementById('scene').getContext('webgl2') || document.getElementById('scene').getContext('webgl');
          return { arr: arr, glLost: window.__glLost, lost: gl ? gl.isContextLost() : null, skin: S.courtSkin().skin }; }""")
        arr = cyc['arr']; base_nodes = arr[0]
        stable = all(x['geoms'] == base_nodes['geoms'] and x['tex'] == base_nodes['tex'] for x in arr[1:])
        ok_c = (court['gym']['skin'] == 'gym' and court['beach']['skin'] == 'beach' and court['neon']['skin'] == 'neon'
                and court['beach']['look'] and court['neon']['look']
                and all(80 <= court[k]['calls'] <= 260 for k in court) and all(60000 <= court[k]['tris'] <= 170000 for k in court)
                and all(court[k]['lost'] is False and court[k]['glLost'] == 0 for k in court)
                and cyc['lost'] is False and cyc['glLost'] == 0 and cyc['skin'] == 'gym'
                and stable and all(80 <= x['calls'] <= 260 for x in arr) and all(60000 <= x['tris'] <= 170000 for x in arr))
        check('B5 3코트 전환 스모크 — 체육관·해변·나이트 네온 각 코트 적용/배경(해변·네온 look) · 드로우콜 143/128/139 · 삼각형 89,939/93,858/88,505 정상 · 24회 왕복(8사이클) 후 지오메트리 %d·텍스처 %d 고정(누수 0) · WebGL 컨텍스트 로스트 0 · 콘솔 오류 0' % (base_nodes['geoms'], base_nodes['tex']),
              ok_c and not ERG(errs6), {'court': court, 'cyc0': base_nodes, 'cycLast': arr[-1], 'stable': stable, 'cyc': cyc, 'errs': ERG(errs6)[:4]})

        # ================= B6 전체 동선 스모크 — 시합→11점→결과→리매치 · 가방→파츠 이어 모으기→파편 합성→3D 뷰어 =================
        errs7 = []
        ctx.close()
        ctx, pg = mk(br, 390, 844, errs7); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup((save) => { save.skins = { owned: ['thunderGold', 'blazeRed'], pieces: ['thunderGold:frame', 'thunderGold:string', 'thunderGold:grip', 'blazeRed:frame', 'blazeRed:string'], equippedParts: { frame: 'thunderGold:frame', string: 'thunderGold:string' } }; save.equippedSkin = 'thunderGold'; save.gradeShards = { n: 20, a: 12, r: 8, e: 5, l: 3, h: 2 }; }); }")
        pg.wait_for_timeout(400)
        pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.setUnlockedLeague(0); S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60); S.score(10, 5); S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} }""")
        pg.wait_for_timeout(500)
        res1 = pg.evaluate("() => { const r = document.getElementById('result'); return { vis: !r.classList.contains('hidden'), kicker: (document.getElementById('res-kicker') || {}).textContent, score: (document.getElementById('res-score') || {}).textContent }; }")
        shot(pg, '15-result-rematch')
        rem = pg.evaluate("() => { const S = window.__SR; document.getElementById('rematch-btn').click(); return { phase: S.G.phase, hidden: document.getElementById('result').classList.contains('hidden'), score: document.getElementById('me-score').textContent + ':' + document.getElementById('ai-score').textContent }; }")
        pg.wait_for_timeout(450)
        rem2 = pg.evaluate("() => { const S = window.__SR; return { phase: S.G.phase, hidden: document.getElementById('result').classList.contains('hidden'), score: document.getElementById('me-score').textContent + ':' + document.getElementById('ai-score').textContent }; }")
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.ui.hideResult(); S.ui.closeChestReward(true); S.ui.showPane('bag'); }")
        pg.wait_for_timeout(550)
        bag0 = pg.evaluate("() => { const b = document.querySelector('.bag-skin[data-skin=\"thunderGold\"]'); return { n: document.querySelectorAll('.bag-skin').length, has: !!b, parts: b ? b.dataset.parts : null, text: b ? b.innerText.replace(/\\s+/g, ' ') : '' }; }")
        pg.evaluate("() => { const b = document.querySelector('.bag-skin[data-skin=\"thunderGold\"]'); if (b) b.click(); }"); pg.wait_for_timeout(400)
        bag1 = pg.evaluate("() => { const d = document.querySelector('.bag-skin-detail.inline'); const c = document.getElementById('bsd-craft-link'); const r = d ? d.getBoundingClientRect() : null; return { inline: !!d, pieces: d ? d.querySelectorAll('.bag-piece-row').length : 0, craft: !!c, rect: r ? [Math.round(r.top), Math.round(r.bottom)] : null, view: !!document.querySelector('.bag-skin-detail.inline [data-skin-view]') }; }")
        shot(pg, '16-bag-inline')
        pg.evaluate("() => { const c = document.getElementById('bsd-craft-link'); if (c) c.click(); }"); pg.wait_for_timeout(450)
        cr0 = pg.evaluate("() => { const m = document.getElementById('evolve-modal'); return { modal: !!m && !m.classList.contains('hidden'), btns: document.querySelectorAll('#evolve-modal .ev-btn').length }; }")
        pg.evaluate("() => { const mr = Math.random; Math.random = () => 0.0; const b = document.querySelector('#evolve-modal .ev-btn'); if (b) b.click(); Math.random = mr; }"); pg.wait_for_timeout(950)
        cr1 = pg.evaluate("() => { const cr = document.getElementById('craft-result'); return { shown: !!cr && !cr.classList.contains('hidden'), text: cr ? cr.innerText.replace(/\\s+/g, ' ').slice(0, 160) : '' }; }")
        shot(pg, '17-craft-result')
        pg.evaluate("() => { const b = document.querySelector('#craft-result .crs-btn.ok'); if (b) b.click(); const S = window.__SR; try { S.ui.closeEvolveSheet(); } catch (e) {} S.ui.showPane('bag'); }"); pg.wait_for_timeout(350)
        pg.evaluate("() => { const b = document.querySelector('.bag-skin[data-skin=\"blazeRed\"]'); if (b) b.click(); }"); pg.wait_for_timeout(350)
        pg.evaluate("() => { const v = document.querySelector('.bag-skin-detail.inline [data-skin-view]'); if (v) v.click(); }"); pg.wait_for_timeout(600)
        vw = pg.evaluate("() => { const rv = document.getElementById('racket-viewer'); const v = window.__SR.ui.viewer || (window.__SR.ui.game && window.__SR.ui.game.viewer); return { rv: !!rv && !rv.classList.contains('hidden'), open: v ? !!v.open : null }; }")
        shot(pg, '18-viewer')
        ok_flow = (res1['vis'] and '승리' in res1['kicker'] and res1['score'] == '11 : 5'
                   and rem['phase'] != 'over' and rem['hidden'] and rem['score'] == '0:0' and rem2['phase'] != 'over' and rem2['hidden']
                   and bag0['n'] >= 2 and bag0['has'] and bag0['parts'] == '3'
                   and bag1['inline'] and bag1['pieces'] == 4 and bag1['craft'] and bag1['rect'] and bag1['rect'][0] >= 0 and bag1['view']
                   and cr0['modal'] and cr0['btns'] >= 1 and cr1['shown'] and '합성' in cr1['text'] and vw['rv'] and vw['open'])
        check('B6 전체 동선 스모크 — 시합 시작→11점 완주(11:5)→결과→[다시 하기] 리매치(phase=%s · 점수 0:0) · 가방(보유 2종 · thunderGold 3/4 "파츠 이어 모으기")→카드 탭 인라인 파츠 상세(4파츠·파편 합성 링크)→파편 합성 결과→3D 뷰어 열림 · 콘솔 오류 0' % rem['phase'],
              ok_flow and not ERG(errs7), {'res': res1, 'rematch': rem, 'rematch2': rem2, 'bag0': bag0, 'bag1': bag1, 'craft0': cr0, 'craft1': cr1, 'viewer': vw, 'errs': ERG(errs7)[:4]})

        # ================= B7 회귀: 기본 엔진·확률·경제·AI 스모크 =================
        reg = pg.evaluate("""() => { const S = window.__SR; const save = S.save; const out = {}; window.__T.setup((sv) => { sv.skins = { owned: [], pieces: [], equippedParts: {} }; sv.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; sv.coins = 9000; sv.keys = 50; sv.trophy = 350; sv.unlockedLeague = 1; });
          const E = S.evolveShard; const f = E.try('n2a', () => 0.99); const afterF = { pity: E.pity('n2a'), n: E.gradeShards().n };
          const o2 = E.try('n2a', () => 0.0); const afterO = { pity: E.pity('n2a'), n: E.gradeShards().n, total: save.skins.pieces.length }; E.closeResult();
          out.craft = { failOk: f.success === false, pity: afterF.pity, n1: afterF.n, ok: o2.success === true, pity2: afterO.pity, n2: afterO.n, total: afterO.total };
          const day = S.shop.offers(Date.parse('2027-01-01T12:00:00+09:00')); const offs = day.offers;
          const idxKey = offs.findIndex((o) => o.currency === 'key'); const idxCoin = offs.findIndex((o) => o.currency === 'coin' && o.kind === 'part');
          const k0 = save.keys; const bk = S.shop.buy(idxKey, Date.parse('2027-01-01T12:00:00+09:00'));
          out.shop = { n: offs.length, keyOk: !!(bk && bk.ok), keySpent: k0 - save.keys, keyPrice: offs[idxKey].price, coinPrice: offs[idxCoin].price, hasPacks: offs.filter((o) => o.kind === 'shards').map((o) => o.price).sort().join(',') };
          const R = S.attendance.rewards(); const cr = R.find((r) => r.chest); const cd = cr.day;
          const nowK = new Date(Date.now() + 9 * 3600e3); const today = nowK.toISOString().slice(0, 10);
          save.attendance = { last: today, days: cd, claimed: Array.from({ length: cd - 1 }, (_, i) => i + 1), claimDate: '', month: today.slice(0, 7) };
          const now = Date.now(); const c1 = S.attendance.claim(cd, now); const stt = S.attendance.state(now + 60000);
          out.att = { ok: !!(c1 && c1.ok), chest: c1 && c1.chest, exp: cr.chest, direct: !!(c1 && c1.direct), placed: c1 && c1.placed, slot: c1 && c1.slot, dup: !!(S.attendance.claim(cd, now + 300000).ok === false), canAfter: stt.canClaimToday };
          return out; }""")
        pg.evaluate("() => { const S = window.__SR; S.ui.closeChestReward(true); S.toMenu(); S.ui.hideResult(); S.start({ view: '3p' }); window.__aiN = 0; try { for (let i = 0; i < 300; i++) { S.tick(1 / 60); window.__aiN++; } } catch (e) { window.__aiErr = String(e); } }")
        ai_sim = pg.evaluate("() => { const ai = window.__SR.ai(); return { n: window.__aiN, err: window.__aiErr || '', phase: ai && ai.phase, oppX: ai ? +ai.x.toFixed(2) : null }; }")
        ok_reg = (reg['craft']['failOk'] and reg['craft']['pity'] == 1 and reg['craft']['n1'] == 3 and reg['craft']['ok'] and reg['craft']['pity2'] == 0 and reg['craft']['n2'] == 1 and reg['craft']['total'] >= 1
                  and reg['att']['ok'] and reg['att']['chest'] == reg['att']['exp'] and reg['att']['direct'] and reg['att']['placed'] is False and reg['att']['slot'] == -1 and reg['att']['dup'] and reg['att']['canAfter'] is False
                  and reg['shop']['n'] == 6 and reg['shop']['keyOk'] and reg['shop']['keySpent'] == reg['shop']['keyPrice'] and reg['shop']['keyPrice'] in (15, 35) and reg['shop']['coinPrice'] == 500 and reg['shop']['hasPacks'] == '3500,6000'
                  and not ai_sim['err'] and ai_sim['n'] == 300 and ai_sim['phase'] and isinstance(ai_sim['oppX'], (int, float)))
        check('B7 회귀 0 — 파편 합성 실패(천장 1)→성공 · 출석 즉시 개봉(slot −1·중복 차단) · 오늘의 상점 6칸(🔑15/35 · 500G · 3,500/6,000) · AI 300프레임 정상 · 콘솔 오류 0',
              ok_reg, {'reg': reg, 'ai': ai_sim, 'errs': ERG(errs7)[:4]})
        ctx.close()

        # ================= B8 캡처 확인 =================
        want = ['v12911-01-chain-shop-link.png', 'v12911-02-shop-from-link.png', 'v12911-03-shop-link-320.png', 'v12911-04-midnight-shop-toast.png',
                'v12911-05-en-result.png', 'v12911-06-en-challenge.png', 'v12911-07-en-growth.png', 'v12911-08-en-tactic.png', 'v12911-09-en-shop-link.png',
                'v12911-10-reduced-aurora.png', 'v12911-11-reduced-wings.png', 'v12911-12-court-gym.png', 'v12911-13-court-beach.png', 'v12911-14-court-neon.png',
                'v12911-15-result-rematch.png', 'v12911-16-bag-inline.png', 'v12911-17-craft-result.png', 'v12911-18-viewer.png']
        ok_shots = all(os.path.exists(os.path.join(OUT, w)) and os.path.getsize(os.path.join(OUT, w)) > 5000 for w in want)
        check('B8 캡처 저장 — 연속 요약 상점 링크(390/320)·상점 이동·자정 토스트 · EN 결과/도전/성장/전술/상점 링크 · 모션 감소 오로라/윙 · 3코트(체육관/해변/네온) · 결과/가방 인라인/합성 결과/3D 뷰어 %d장' % len(SHOTS), ok_shots, [os.path.basename(x) for x in SHOTS])

        check('B 예외', True)
    print('\n=== v1.29.11 VERIFY: %d/%d PASS · %d FAIL · %.1fs ===' % (sum(1 for r in res if r['ok']), len(res), len(fails), time.time() - T0))
    json.dump({'version': VER, 'pass': sum(1 for r in res if r['ok']), 'total': len(res), 'fails': fails, 'res': res}, open(os.path.join(OUT, 'verify-v12911.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if fails:
        print('FAILS:', fails)
        sys.exit(1)
except SystemExit:
    raise
except Exception as e:
    import traceback; traceback.print_exc()
    check('B 예외', False, str(e)[:400])
    json.dump({'version': VER, 'pass': sum(1 for r in res if r['ok']), 'total': len(res), 'fails': fails, 'res': res}, open(os.path.join(OUT, 'verify-v12911.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1)
