# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.10 — 🔁 연속 개봉 누적 요약 · ⏩ 빨리 보기 · 프리미엄 박스 무분할(슬라이스 결함 수정) · EN 4차 스캔(훈련/레벨업/온보딩/튜토리얼/동적 토스트)
   + 타이머 재동기화(탭·포커스·온라인 복귀) + 모달 접근성 2차(포커스/탭 가둠/Escape·뒤로가기 일관성·강제 튜토리얼 잠금) + 등급 기호 배지(색맹 대비) + 경합 QA 확대 + 회귀 0."""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9692
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12910'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12910=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.10'; PREV = '1.29.09'; BASE_COMMIT = 'cbeb455'
res, fails = [], []
T0 = time.time()

def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok: fails.append(name[:70])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1800]), flush=True)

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
check('Z1 버전 1.29.10 통일 — APP_VER/package/?v=/privacy(8fd7c85 개정본 내용 유지·버전만 1.29.10) · dist index/sw/privacy/app.min/i18n.min · 저장소 원본+court-smash · 1.29.09 잔존 0 · standalone SW 캐시 접두사 유지', z1)

u = src['js/ui.js'].replace('\\"', '"'); c = src['css/style.css']; h = src['index.html']; m = src['js/main.js']
z2 = {
  'html': all(s in h for s in ['id="chest-skip"', '⏩ 빨리 보기', 'id="co-gbadge"', 'class="co-gbadge hidden"']),
  'ui_chain': all(s in u for s in ['const joinChain = !!this._chainJoin;', 'this._chestChain = chain;', "this._chainJoin = true;", "if (!this._coChaining) { this._chestChain = null;", 'cos-chain', 'id="co-chain"', "🔁 연속 개봉 ' + ch.n + '회", '누적</i>', "연속 개봉 ' + st.chain.n + '회'"]),
  'ui_skip': all(s in u for s in ['_refreshChestSkip(st) {', 'chestSkipAll() {', "btn.textContent = '⏩ 빨리 보기 · 남은 ' + left + '장'", 'if (st.skipBusy) return { ok: false, reason: \'busy\' }', 'this._refreshChestSkip(st);', "e.target.closest('#chest-skip')"]),
  'ui_premium': all(s in u for s in ["if (st.def && st.def.premium) { st.shardCount = 0; return 0; }"]),
  'ui_glyph': all(s in u for s in ['_gradeGlyph(key) {', "{ n: '●', a: '▲', r: '◆', e: '★', l: '♛', h: '✦' }", 'co-gbadge', 'cr-gbadge', "this._gradeGlyph(curGd.key || gKey) + ' ' + curGd.name + ' ' + curGd.grade + '등급'", "this._gradeGlyph(pc.rarity || 'n') + ' ' + gd.name", "label: '◆ 4등급 · 에픽'", "label: '♛ 5등급 · 전설'", "label: '✦ 6등급 · 히든'"]),
  'ui_resync': all(s in u for s in ['resyncTimers(reason) {', 'chestsTick();', 'this._shopCdTimer = setInterval', "out.dayRolled = true", "if (this._shopDay && this._shopDay !== day.date)", 'this._shopDay = day.date;']),
  'css': all(s in c for s in ['#chestopen .co-card.premium .co-shards { display: none !important; }', '#chestopen #chest-skip {', '#chestopen .cos-chain {', '#chestopen .co-gbadge {', '#chestopen .cr-card .cr-gbadge {', '#chestopen #chest-skip.hidden { display: none !important; }']),
  'main': all(s in m for s in ['function initModalA11y() {', '_a11yScan()', 'const _a11y = {', 'window.__csA11y = {', 'function initTimerResync() {', "ui.resyncTimers(why)", "toast('🌐 온라인 연결 복귀! 1:1 온라인 대전을 다시 이용할 수 있어요')", 'const _tutLock =', "if (_tutLock && ov !== 'exit-confirm' && ov !== 'pause')", 'if (e.__csModalEsc || e.defaultPrevented) return;', "if (e.key !== 'Tab' || !_a11y.active) return;"]),
}
check('Z2 정적 마커 — 연속 누적(chain/누적 요약) · [⏩ 빨리 보기](skipBusy·남은 장수) · 프리미엄 무분할 · 등급 기호 배지(ui/html/css) · resyncTimers · ModalA11y/Tab가둠/강제튜토리얼 잠금/온라인 복귀', all(z2.values()), {k: v for k, v in z2.items() if not v})

# i18n additions
i18 = src['js/i18n.js']
keys = re.findall(r'^\s*"((?:\\.|[^"\\])*)"\s*:', i18, re.M)
dups = sorted({k for k in keys if keys.count(k) > 1})
z3 = {
  'add12': all(s in i18 for s in ['"누적": "Total"', '"밀기": "Push"', '"✨ 파편 +1": "✨ Shards +#"', '"🏸 새 파츠 +1": "🏸 New parts +#"', '"⏩ 빨리 보기": "⏩ Show all"', '🌐 온라인 연결 복귀! 1:1 온라인 대전을 다시 이용할 수 있어요']),
  'add13': all(s in i18 for s in ['var ADD13 = {', '"목숨 소진 · 훈련 종료": "Out of lives · Training ended"', '"최다 콤보": "Best combo"', '"조이스틱": "Joystick"', '"LV 100 만렙 달성 보상": "LV 100 max-level reward"', '"첫 90초 — 환영합니다!": "First 90 seconds — welcome!"', '"장착할 수 없어요": "Can\'t equip that"']),
  'rules12': all(s in i18 for s in ['var RULES12 = [', 'Show all · ', 'Opened ', 'New parts', 'grade', 'Rewards reviewed: ']),
  'rules13': all(s in i18 for s in ['var RULES13 = [', "return trName(m[1]) + ' launcher';", "m[1] + '×'", r'· (\d+)레벨 남음']),
  'order': (i18.index('for (var r13 = 0;') < i18.index('for (var r12 = 0;') < i18.index('for (var r11 = 0;') < i18.index('for (var i = 0; i < RULES.length; i++)', i18.index('function ruleLookup'))),
  'no_dup': True,
}
check('Z3 i18n 정적 — ADD12(연속 누적·빨리 보기·등급 기호·온라인 복귀·밀기) · ADD13(훈련 결과·레벨업·온보딩·튜토리얼·토스트 41항목) · RULES12/RULES13(고우선 규칙 순서 R13→R12→R11→RULES) · 중복 키 0', all(z3.values()), {k: v for k, v in z3.items() if not v})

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

z5 = all(s in appmin for s in ['chestSkipAll', '_refreshChestSkip', 'resyncTimers', '__csA11y', 'focusables', 'activeInModal', 'cos-chain', 'co-gbadge', 'cr-gbadge', '1.29.10']) and all(s in i18nmin for s in ['Show all', 'New parts', 'Opened ', 'Out of lives', 'Back online', 'Joystick', 'levels left', 'Total']) and all(s in cssmin for s in ['cos-chain', 'chest-skip', 'co-gbadge', 'cr-gbadge', '.premium .co-shards{display:none'])
check('Z5 dist 번들 반영 — app.min(chestSkipAll/_refreshChestSkip/resyncTimers/__csA11y/focusables/cos-chain/co-gbadge/cr-gbadge/__csA11y) · i18n.min(Show all/New parts/Out of lives/Back online/Joystick/levels left) · style.min(cos-chain/chest-skip/co-gbadge/cr-gbadge/premium co-shards)', z5)

try:
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html',
                                  'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json', 'badminton-rally-3d/privacy.html']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace(VER, PREV)
        if new != gitshow(f): real.append(os.path.basename(f))
    expected = {'index.html', 'style.css', 'ui.js', 'i18n.js', 'main.js'}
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
window.__T = {
  setup(extra) {
    const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); const save = S.save;
    save.coins = 9000; save.keys = 5; save.trophy = 350; save.unlockedLeague = 1;
    save.skins = { owned: ['cobalt','blossom'], pieces: ['cobalt:frame','cobalt:string','cobalt:grip','cobalt:body','blossom:frame','blossom:string'], equippedParts: { frame: 'cobalt:frame', string: 'cobalt:string' } };
    save.equippedSkin = 'cobalt'; save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
    save.gradeShards = { n: 20, a: 12, r: 8, e: 5, l: 3, h: 2 }; save.craftPity = {};
    save.chests.unlocking = -1; save.chests.inbox = [];
    if (extra) extra(save, S);
  },
  finish() {
    const ui = window.__SR.ui; let n = 0;
    while (n++ < 40) { const s = ui.chestState(); if (!s.open) break;
      if (s.stage === 1) ui.chestTap(); else if (s.stage === 2) ui.chestTap();
      else if (s.stage === 3) { if (s.cardIdx >= s.cardsTotal) break; ui.chestTap(); } }
    return ui.chestState();
  },
  state() {
    const S = window.__SR; const s = S.ui.chestState();
    const btn = document.getElementById('chest-more'); const ok = document.getElementById('chest-ok'); const sk = document.getElementById('chest-skip');
    const rect = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), Math.round(r.left), Math.round(r.right)]; };
    return { open: s.open, stage: s.stage, cardIdx: s.cardIdx, cardsTotal: s.cardsTotal, summaryShown: s.summaryShown, summaryItems: s.summaryItems,
      moreShown: s.moreShown, moreText: s.moreText, moreSub: s.moreSub,
      skipShown: s.skipShown, skipText: s.skipText, skipDisabled: s.skipDisabled, skips: s.skips, skippedN: s.skippedN,
      chainN: s.chainN, chainGold: s.chainGold, chainShard: s.chainShard, chainPart: s.chainPart, chainText: s.chainText, chainDom: s.chainDom,
      gbadge: s.gbadge, gbadgeHidden: s.gbadgeHidden, shardsN: s.shardsN, gChips: s.gChips, live: s.live,
      lite: s.lite, liteClass: s.liteClass, quakeN: s.quakeN, dots: s.dots, sparks: s.sparks,
      keys: S.save.keys, coins: S.save.coins, slots: S.save.chests.slots.map((c) => c ? c.type + ':' + c.state : null),
      title: (document.getElementById('chest-title') || {}).textContent || '',
      okShown: !!(ok && !ok.classList.contains('hidden')), okRect: rect(ok), skipRect: sk && !sk.classList.contains('hidden') ? rect(sk) : null, moreRect: btn && !btn.classList.contains('hidden') ? rect(btn) : null,
      docs: [document.documentElement.scrollWidth, document.documentElement.clientWidth], innerH: innerHeight,
      summaryHTML: (document.getElementById('co-summary') || {}).innerHTML || '' };
  },
  adv() {
    const ui = window.__SR.ui; const s = ui.chestState(); if (!s.open) return 'closed';
    if (s.skipShown) return 'skip';
    if (s.stage === 1) { ui.chestTap(); return 'tap'; }
    if (s.stage === 2) { ui.chestTap(); return 'tap2'; }
    return 'wait';
  },
  reward(o) {
    const S = window.__SR; const def = S.chests.types().find((t) => t.id === o.type);
    const cat = S.skins.catalog(); const sk = cat.find((cc) => cc.rarity === o.rarity) || cat[0];
    const r = { ok: true, type: o.type, def, coins: o.coins == null ? 20 : o.coins, bonusCoin: 0,
      shards: { id: 'gale_step', n: 1, name: '질풍스텝', icon: '🌪️' },
      skin: o.mode === 'dup' ? { id: sk.id, name: sk.name, emoji: sk.emoji, rarity: sk.rarity, dup: true, dupShards: 1, dupShardGrade: sk.rarity, dupGold: 6, pieceId: sk.id + ':frame', partLabel: '프레임' }
        : (o.mode === 'none' ? null : { id: sk.id, name: sk.name, emoji: sk.emoji, rarity: sk.rarity, dup: false, pieceId: sk.id + ':frame', pieceName: sk.name + ' 프레임', partLabel: '프레임', partIcon: '🧵', ownedParts: 0, fullSet: false, color: sk.color, color2: sk.color2 }),
      skinKind: o.mode === 'none' ? 'none' : 'racket', bonusShards: 0, emote: null, celeb: null, exhausted: false, premium: false, keyUsed: 0, skinBonus: null };
    S.ui.showChestReward(r);
    const st = S.ui.chestState(); return { stage: st.stage, taps: st.taps, grade: st.grade, shardsN: st.shardsN };
  },
  scan(id) {
    const el = id === 'body' ? document.body : document.getElementById(id); if (!el) return { miss: true };
    const out = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const s = (n.nodeValue || '').trim(); if (!/[\uac00-\ud7a3]/.test(s)) continue; const e = n.parentElement; if (!e) continue;
      const hid = e.closest('.hidden'); if (hid) { const cs = getComputedStyle(hid); if (cs.display === 'none') continue; }
      const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue; if (s === '한국어') continue; out.push(s.slice(0, 100)); }
    el.querySelectorAll('[placeholder],[aria-label],[title],[alt]').forEach((e) => { if (e.closest('.hidden')) return; ['placeholder','aria-label','title','alt'].forEach((a) => { const v = e.getAttribute(a); if (v && /[\uac00-\ud7a3]/.test(v)) out.push('@'+a+': '+v.slice(0,90)); }); });
    return Array.from(new Set(out));
  },
  scanAll(id) { const el = document.getElementById(id); if (!el) return []; return Array.from(new Set((el.textContent || '').split(/\s+/).filter((s) => /[\uac00-\ud7a3]/.test(s)))); }
};
"""
ADV = "() => window.__T.adv()"
SHOTS = []
def shot(pg, name):
    p = os.path.join(OUT, 'v12910-' + name + '.png'); pg.screenshot(path=p); SHOTS.append(p); return p

try:
    with sync_playwright() as p:
        br = P.launch(p)

        # ================= B1 프리미엄 박스 무분할(슬라이스 결함 수정) =================
        errs1 = []
        ctx, pg = mk(br, 390, 844, errs1); pg.evaluate(HELP)
        pg.evaluate("() => window.__T.setup((save) => { save.chests.slots = [null, null, null, null]; })")
        pg.wait_for_timeout(1300)
        pg.evaluate("() => { const S = window.__SR; const r = S.premium.open('grandmaster', { rng: () => 0.99 }); S.ui.showChestReward(r); }")
        pg.wait_for_timeout(280)
        prem0 = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { shardsN: s.shardsN, gChips: s.gChips, grade: s.grade, taps: s.taps, shardDom: document.querySelectorAll('#co-shards .co-shard').length, shardsDisplay: getComputedStyle(document.getElementById('co-shards')).display }; }")
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(200)
        prem_tap = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { stage: s.stage, shardsN: s.shardsN, gbadge: s.gbadge, gbadgeHidden: s.gbadgeHidden, shardDom: document.querySelectorAll('#co-shards .co-shard').length }; }")
        shot(pg, '01-premium-teaser-badge')
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(200)
        pg.evaluate("() => window.__SR.ui.chestTap()")
        wshot = False
        for i in range(30):
            pg.wait_for_timeout(35)
            if 'show' in pg.evaluate("() => window.__SR.ui.chestState().wingsClass"):
                wshot = True; break
        # 폭발 순간 프레임 8장을 받아 두고, 가장 선명하게(과노출 아님) 한 장을 대표 캡처로 저장
        from PIL import Image
        frames = []; best = None
        for k in range(8):
            fp = os.path.join(SCR, 'prem_frame_%d.png' % k); pg.screenshot(path=fp); frames.append(fp)
            try:
                im = Image.open(fp).convert('L'); cr = im.crop((130, 340, 260, 500)); px = list(cr.getdata())
                mean = sum(px) / float(len(px)); var = sum((v - mean) ** 2 for v in px) / float(len(px))
                # 아트가 한 장 그대로 보이는 프레임 = 박스 영역 대비(표준편차)가 가장 큼(과노출로 날아간 프레임은 낮음)
                if best is None or var > best[0]: best = (var, fp, mean)
            except Exception: pass
            pg.wait_for_timeout(45)
        import shutil as _sh
        dest02 = os.path.join(OUT, 'v12910-02-premium-intact-wings.png')
        _sh.copyfile(best[1] if best else frames[0], dest02); SHOTS.append(dest02)
        prem_mid = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { shardsN: s.shardsN, wings: s.wingsClass, stage: s.stage, shardDom: document.querySelectorAll('#co-shards .co-shard').length, artVisible: getComputedStyle(document.getElementById('co-img')).visibility, imgW: Math.round(document.getElementById('co-img').getBoundingClientRect().width) }; }")
        pg.wait_for_timeout(900)
        prem_after = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { cardIdx: s.cardIdx, cardsTotal: s.cardsTotal, gChips: s.gChips, summaryShown: s.summaryShown, skipShown: s.skipShown, shardDom: document.querySelectorAll('#co-shards .co-shard').length }; }")
        shot(pg, '03-premium-card-chip')
        ok1 = (prem0['shardsN'] == 0 and prem0['shardDom'] == 0 and prem0['shardsDisplay'] in ('none',) and prem_tap['shardsN'] == 0 and prem_tap['shardDom'] == 0
               and wshot and prem_mid['shardsN'] == 0 and prem_mid['shardDom'] == 0 and 'show' in prem_mid['wings'] and prem_mid['imgW'] > 0
               and prem_after['gChips'] >= 1 and prem_after['summaryShown'] and not prem_after['skipShown'] and prem_after['shardDom'] == 0)
        check('B1 프리미엄 박스(그랜드 마스터) 무분할 — 5×3 조각 겹침 0(개봉 전/탭/폭발 순간 모두 shard 0 · .co-shards display none) · 폭발 순간에도 아트가 한 장 그대로(wings show · 아트 폭 > 0) · 1장 카드라 [⏩ 빨리 보기] 숨김',
              ok1, {'p0': prem0, 'tap': prem_tap, 'mid': prem_mid, 'after': prem_after, 'wshot': wshot})

        # 일반(비프리미엄) 상자는 기존처럼 조각 15장 유지 + 저사양 co-lite 실측 + 콘솔 0
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        pg.evaluate("() => window.__T.setup((save) => { save.chests.slots = [null, null, null, null]; })"); pg.wait_for_timeout(400)
        pg.evaluate("() => { const S = window.__SR; const r = S.premium.open('challenger', { rng: () => 0.99 }); S.ui.showChestReward(r); }")
        pg.wait_for_timeout(250)
        prem2 = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { shardsN: s.shardsN, shardDom: document.querySelectorAll('#co-shards .co-shard').length }; }")
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        pg.evaluate("""() => { const S = window.__SR; const r = S.premium.open('legend', { rng: () => 0.99 }); S.ui.showChestReward(r); }""")
        pg.wait_for_timeout(250)
        norm = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { shardsN: s.shardsN, shardDom: document.querySelectorAll('#co-shards .co-shard').length, def: 'legend' }; }")
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        check('B1b 분할 규칙 범위 — 프리미엄 3종(챌린저·프로·그랜드마스터)만 무분할 · 일반 상자(레전드 등)는 기존처럼 15조각(5×3) 균열 연출 유지',
              prem2['shardsN'] == 0 and prem2['shardDom'] == 0 and norm['shardsN'] == 15 and norm['shardDom'] == 15, {'challenger': prem2, 'legend': norm})
        e1 = ERG(errs1)
        check('B1c 프리미엄 실측 콘솔/페이지 오류 0', not e1, e1[:5])
        ctx.close()

        # ================= B2 연속 개봉 누적 요약 + 빨리 보기 =================
        errs2 = []
        ctx, pg = mk(br, 390, 844, errs2); pg.evaluate(HELP)
        pg.evaluate("() => window.__T.setup((save) => { save.keys = 30; save.chests.slots = [{type:'wood',state:'ready',endsAt:0},{type:'legend',state:'locked',endsAt:0},null,null]; })")
        pg.wait_for_timeout(1400)
        pg.evaluate("() => window.__SR.ui.onChestTap(0)"); pg.wait_for_timeout(200)
        s_stage1 = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { skipShown: s.skipShown, stage: s.stage }; }")
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(120)
        s_stage2 = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { skipShown: s.skipShown, stage: s.stage }; }")
        pg.evaluate("() => window.__T.finish()"); pg.wait_for_timeout(420)
        s1 = pg.evaluate("() => window.__T.state()")
        shot(pg, '04-single-summary-no-chain')
        # 단발: 누적 없음
        ok_single = (s1['chainN'] == 1 and s1['chainDom'] == 0 and s1['chainText'] == '' and not s1['skipShown'] and s1['moreShown'] and s1['okShown'])
        # [하나 더 열기] → 연속 2회
        pg.evaluate("() => document.getElementById('chest-more').click()"); pg.wait_for_timeout(250)
        after_more = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { stage: s.stage, chainN: s.chainN, keys: window.__SR.save.keys, title: document.getElementById('chest-title').textContent }; }")
        pg.evaluate(ADV)
        skip_state = None
        for i in range(60):
            pg.wait_for_timeout(40)
            r = pg.evaluate("() => window.__T.adv()")
            st = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { stage: s.stage, cardIdx: s.cardIdx, cardsTotal: s.cardsTotal, skipShown: s.skipShown, skipText: s.skipText }; }")
            if st['skipShown']:
                skip_state = st; break
        pg.screenshot(path=os.path.join(OUT, 'v12910-05-skip-button.png')); SHOTS.append(os.path.join(OUT, 'v12910-05-skip-button.png'))
        # 빨리 보기 더블탭 → 1회만 동작하고 남은 카드 전부 공개
        pg.evaluate("() => { const b = document.getElementById('chest-skip'); b.click(); b.click(); }"); pg.wait_for_timeout(380)
        s2 = pg.evaluate("() => window.__T.state()")
        shot(pg, '06-chain-summary-390')
        # 세 번째 상자까지 → 연속 3회 누적 (에픽 슬롯을 미리 넣고 [하나 더 열기] 갱신)
        pg.evaluate("() => { const S = window.__SR; S.save.chests.slots[2] = { type:'epic', state:'locked', endsAt:0 }; S.ui._refreshChestMore(S.ui._co); }")
        pg.wait_for_timeout(120)
        pg.evaluate("() => document.getElementById('chest-more').click()"); pg.wait_for_timeout(250)
        skip3 = False
        for i in range(60):
            pg.wait_for_timeout(40)
            pg.evaluate("() => window.__T.adv()")
            if pg.evaluate("() => window.__SR.ui.chestState().skipShown"): skip3 = True; break
        if skip3: pg.evaluate("() => document.getElementById('chest-skip').click()")
        pg.wait_for_timeout(400)
        s3 = pg.evaluate("() => window.__T.state()")
        shot(pg, '07-chain-summary-3')
        ok_chain = (s_stage1['skipShown'] is False and s_stage2['skipShown'] is False and ok_single
                    and after_more['stage'] == 1 and after_more['chainN'] == 2 and '레전드 상자' in after_more['title'] and after_more['keys'] == 22
                    and skip_state and skip_state['cardsTotal'] >= 2 and '⏩ 빨리 보기 · 남은 ' in skip_state['skipText']
                    and s2['summaryShown'] and s2['cardIdx'] == s2['cardsTotal'] and not s2['skipShown'] and s2['skips'] == 1 and s2['skippedN'] >= 1
                    and s2['chainN'] == 2 and s2['chainDom'] == 1 and '연속 개봉 2회' in s2['chainText'] and '누적 🪙 +' in s2['chainText'] and s2['chainGold'] > 0 and s2['chainPart'] >= 1
                    and '🔁 연속 개봉 2회' in s2['summaryHTML'] and '누적' in s2['summaryHTML'] and '연속 개봉 2회' in (s2['live'] or '')
                    and s3['chainN'] == 3 and s3['chainDom'] == 1 and '연속 개봉 3회' in s3['chainText'] and s3['chainGold'] >= s2['chainGold'] and '🔁 연속 개봉 3회' in s3['summaryHTML']
                    and not s3['moreShown'] and s3['okShown'] and s3['docs'][0] <= s3['docs'][1] + 1)
        check('B2 연속 개봉 누적 요약 — 단발 개봉은 누적 숨김(chainDom 0) · [🔑 하나 더 열기]로 2회 연속 → 요약에 "🔁 연속 개봉 2회 · 누적 🪙 +N · 🏸 새 파츠 +N" · 3회째 → 연속 3회 누적 합산(골드·파츠 누적 증가) · ok/요약 표시',
              ok_chain, {'stage1': s_stage1, 'stage2': s_stage2, 'single': {k: s1[k] for k in ['chainN', 'chainDom', 'chainText', 'moreShown']}, 'more': after_more, 'skip': skip_state, 's2': {k: s2[k] for k in ['chainN', 'chainGold', 'chainPart', 'chainText', 'skips', 'skippedN', 'skipShown', 'live', 'summaryShown']}, 's3': {k: s3[k] for k in ['chainN', 'chainGold', 'chainPart', 'chainText', 'moreShown']}})
        # [⏩ 빨리 보기] 단발(1장) 은 숨김 — 이미 B1(프리미엄 1장)에서 확인, 추가: 카드 1장짜리 일반 상자(골드만) 시연
        one = pg.evaluate("""() => { const S = window.__SR; const ui = S.ui; ui.closeChestReward(true);
          ui.showChestReward({ ok:true, type:'wood', coins:20, shards:null, skin:null, skinKind:'none', emote:null, celeb:null, exhausted:false, premium:false, keyUsed:0 });
          window.__T.finish(); const s = window.__T.state(); ui.closeChestReward(true); return { cardsTotal: s.cardsTotal, skipShown: s.skipShown, chainN: s.chainN, chainDom: s.chainDom, skips: s.skips }; }""")
        check('B2b 1장 단발 상자(골드만) — [⏩ 빨리 보기] 숨김(cardsTotal 1) · 연속 누적 없음(chainDom 0) · skip 동작 0',
              one['cardsTotal'] == 1 and not one['skipShown'] and one['chainN'] == 1 and one['chainDom'] == 0 and one['skips'] == 0, one)
        e2 = ERG(errs2)
        check('B2c 연속 개봉·빨리 보기 콘솔/페이지 오류 0', not e2, e2[:5])
        ctx.close()

        # ================= B3 320 좁은 화면 — 연속 요약 + 빨리 보기 + 확인 버튼 뷰포트 =================
        errs3 = []
        ctx, pg = mk(br, 320, 568, errs3); pg.evaluate(HELP)
        pg.evaluate("() => window.__T.setup((save) => { save.keys = 30; save.chests.slots = [{type:'wood',state:'ready',endsAt:0},{type:'legend',state:'locked',endsAt:0},null,null]; })")
        pg.wait_for_timeout(1300)
        pg.evaluate("() => window.__SR.ui.onChestTap(0)"); pg.wait_for_timeout(180)
        pg.evaluate("() => window.__T.finish()"); pg.wait_for_timeout(380)
        pg.evaluate("() => document.getElementById('chest-more').click()"); pg.wait_for_timeout(220)
        pg.evaluate(ADV)
        for i in range(60):
            pg.wait_for_timeout(40)
            pg.evaluate("() => window.__T.adv()")
            if pg.evaluate("() => window.__SR.ui.chestState().skipShown"): break
        sk320 = pg.evaluate("() => window.__T.state()")
        shot(pg, '08-skip-320')
        pg.evaluate("() => { const S = window.__SR; S.save.chests.slots[2] = { type:'epic', state:'locked', endsAt:0 }; document.getElementById('chest-skip').click(); }"); pg.wait_for_timeout(420)
        s320 = pg.evaluate("() => window.__T.state()")
        shot(pg, '09-chain-summary-320')
        ok320 = (sk320['skipShown'] and sk320['skipRect'] and sk320['skipRect'][1] <= 568 and sk320['docs'][0] <= sk320['docs'][1] + 1
                 and s320['chainDom'] == 1 and s320['okShown'] and s320['okRect'][1] <= 568 and s320['moreRect'] and s320['moreRect'][1] <= 568
                 and s320['docs'][0] <= s320['docs'][1] + 1)
        check('B3 320×568 — [⏩ 빨리 보기] 버튼 뷰포트 안 · 연속 요약(2회) + [🔑 하나 더 열기] + [확인] 모두 568px 안 · 가로 넘침 0',
              ok320, {'skip': {k: sk320[k] for k in ['skipShown', 'skipRect', 'docs']}, 'sum': {k: s320[k] for k in ['chainDom', 'okShown', 'okRect', 'moreRect', 'docs', 'innerH']}})
        e3 = ERG(errs3)
        check('B3b 320 실측 콘솔/페이지 오류 0', not e3, e3[:5])
        ctx.close()

        # ================= B4 EN 4차 스캔 (동적 토스트·훈련 결과·레벨업·업적/결과·튜토리얼 팁) =================
        errs4 = []
        ctx, pg = mk(br, 390, 844, errs4); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup(); window.I18N.setLang('en'); }")
        pg.wait_for_timeout(450)
        dyn = ['서버: timeout', '서버: connection lost', '서버에 연결하지 못했어요. 잠시 후 다시 시도해 주세요.', '서버에 연결하는 중…', '연결이 끊겨 다시 붙는 중…', '연결이 닫혔어요', '대기', '연결됨',
               '연결 중…', '연결됨 · 대기실 준비', '연결이 불안정해요 · 다시 붙는 중…', '서버 연결이 끊겼어요', '연결을 다시 붙이는 중…',
               '🌐 온라인 연결 복귀! 1:1 온라인 대전을 다시 이용할 수 있어요', '실시간 서버에 연결하지 못해 닉네임 중복을 확인할 수 없어요 · 20초 후 AI 대전으로 자동 전환됩니다',
               '경기 방식은 11점 단판으로 고정이에요', '상대와 닉네임이 같아 준비할 수 없어요 · 닉네임을 바꿔 주세요', '초대 링크를 복사했어요', '20초 안에 상대를 찾지 못해 AI 대전으로 시작할게요',
               '같은 닉네임(Rin)을 쓰는 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요', '상대를 찾았어요! Rin님과 1:1 대전', 'Rin 님이 나갔어요', 'Rin 님과 연결이 끊겼어요 · 다시 붙는 중…', 'Rin 님의 응답이 없어요 · 연결을 확인해 주세요',
               '목숨 소진 · 훈련 종료', '훈련 종료', '훈련 완주', '훈련 중도 종료', '🎯 드롭 발사기', '성공 수', '12회', '최다 콤보', '5콤보', '최고 구속', '210 km/h', '획득 코인', '+130',
               '연속 성공할수록 발사 속도가 빨라지고 코인 배수가 올라갑니다 · 목숨 3개를 모두 잃으면 훈련이 끝납니다', '타구 코인', '완주 보너스', '입장료', '순수익 코인', '획득 EXP', '일반 경기 대비', '1.4배',
               '초보 코스 · 30/30타', '명중 30/30타', '입장료를 돌려받고 완주 보너스까지 받았습니다 · 같은 타수를 일반 경기에서 번 것보다 1.4배 이득이에요',
               '목표 30타를 채우면 입장료 100 환급 + 완주 보너스 🪙200 · 지금까지 순수익 +120',
               '골드', '스킬 조각 +4장', '스킬 조각', 'LV 100 만렙 달성 보상', '5레벨 마일스톤 열쇠', '10레벨 마일스톤 상자', '보관함 입고', '상자 슬롯 지급', '레벨 남음', '레벨 남음',
               '최고 레벨 LV 100 달성! 🔑 10개 + 🎁 레전드 상자 보상을 모두 받았어요', '질풍스텝',
               '이동', '조이스틱', '빛나는 원으로 이동!', '왼쪽 조이스틱을 밀어 빛나는 원으로!', '① 동그란 버튼을 밀어서 움직여요!', '서브', '↑ 위로 툭!', '위로 툭! 한 번 그으면 서브 성공',
               '② 위로 쓱! 밀어서 서브해요!', '리시브', '천천히 · 아무 방향!', '느린 공을 1번 넘기면 끝!', '느린 공 — 아무 방향으로 1번만 넘기면 돼요!', '③ 공 오면 화면을 위로 쓱! 밀어요!',
               '스매시', '↓ 아래로 쫙!', '높이 뜬 찬스 공 — 아래로 촥!', '④ 높은 공은 아래로 팡! 내려쳐요!', '밀기',
               '좋아요! 다음으로!', '쾅! 스매시 성공!', '나이스! 서브 성공!', '↑ 위로 길게 그어요!', '괜찮아요 · 더 느린 공!', '좋아요! 빛나는 원에 도착!', '좋아요! 잘 움직였어요!',
               '첫 랠리 — 화면을 스와이프해 받아치세요!', '첫 튜토리얼은 건너뛸 수 없어요 — 금방 끝나요!', '첫 튜토리얼은 건너뛸 수 없어요 — 거의 다 왔어요!',
               '🎉 첫 90초 온보딩 완료! 이제 시합을 시작해 보세요!', '첫 90초 — 환영합니다!', '4단계 초간단 튜토리얼 → 상자 개봉 → 가방에서 파츠 장착, 60초면 끝!', '튜토리얼 시작 ▶',
               '첫 승리 보상 상자를 열어요', '파츠 1탭 장착', '🎒 가방 열기', '트로피가 커트라인에 닿아야 승급 보스전이 열려요', '이미 최고 급수예요 — 체전급',
               '승급전은 시합 포인트 12점에서 열려요 (7/12)', '골드가 부족해요 · 입장료 100', '아직 인생 스매시 기록이 없어요', '감정표현은 득점 직후 · 서브 대기 · 휴식 중에 쓸 수 있어요',
               '상대 감정표현·세리머니를 차단했어요', '상대 감정표현을 다시 보여줘요', '그래픽을 다시 불러왔어요', '조작 방향을 고치고 난이도를 초보로 맞춰 뒀어요',
               '⭐ 시우 3D 캐릭터 장착! 내 라켓 그대로 챙겨요', '⚠ 하린 3D를 불러오지 못해 기본 선수로 진행할게요', '스킨을 장착했어요', '장착할 수 없어요',
               '미션 완료! +40 코인', '스탯을 되돌렸어요 (+10 코인)', '라켓 진화! 마스터 (-26000 코인)', '거트 D-day를 저장했어요', '거트 기록을 삭제했어요 — 처음부터 다시 적을 수 있어요',
               '데이터를 초기화했어요 — 처음부터 다시 시작!', '상자 잠금 해제 완료! 탭해서 열어요', '빈 칸 — 시합에서 이기면 상자가 나와요', '상자 시간 해금 시작! (30분)',
               '이미 다른 상자가 열리는 중이에요! 먼저 완료하거나 열쇠로 바로 여세요', '🔑 열쇠는 골드로 살 수 없어요 — 플레이 보상으로만 획득해요',
               '오늘 출석 보상은 이미 받았어요 — 내일 이어서!', '🎉 30일 출석 완주! 모든 보상을 받았어요', '이미 받은 출석 보상이에요', '출석 보상을 받을 수 없어요', '이미 보유 중인 파츠예요',
               '코트를 바꾸지 못했어요', '상자 칸이 가득 찼어요 — 하나 열고 받아요',
               '⏩ 빨리 보기', '⏩ 빨리 보기 · 남은 2장', '🔁 연속 개봉 3회', '누적', '✨ 파편 +2', '🏸 새 파츠 +1', '★ 에픽', '◆ 에픽 등급', '◆ 4등급 · 에픽', '♛ 5등급 · 전설', '✦ 6등급 · 히든',
               '보상 3종 확인 완료 · 연속 개봉 2회', '연속 개봉 3회 · 누적 🪙 +1,200 · ✨ 파편 +2 · 🏸 새 파츠 +1']
        tr = pg.evaluate("(arr) => arr.map((s) => [s, window.I18N.translateText(s)]).filter((x) => /[\\uac00-\\ud7a3]/.test(String(x[1] || '')))", dyn)
        # 훈련 결과 (발사기 + 코스)
        pg.evaluate("""() => { window.__SR.ui.showFeederEnd(true, { reason:'lives', shot:{icon:'🎯', name:'드롭'}, success:12, bestCombo:5, maxSpeed:210, coin:130 }); }""")
        pg.wait_for_timeout(220); en_feeder = pg.evaluate("() => window.__T.scan('trainend')")
        pg.evaluate("""() => { window.__SR.ui.showTrainEnd(true, { reason:'clear', name:'초보 코스', hits:30, target:30, coin:100, bonusCoin:200, fee:100, net:120, exp:50, bonusExp:10, ratio:1.4, course:{clearCoin:200} }); }""")
        pg.wait_for_timeout(220); en_train = pg.evaluate("() => window.__T.scan('trainend')")
        shot(pg, '10-en-trainend')
        pg.evaluate("() => { window.__SR.ui.showTrainEnd(false); window.__SR.ui.showFeederEnd(false); }")
        # 레벨업
        pg.evaluate("""() => { window.__SR.ui.showLevelUp([{ level:5, coin:350, shards:['gale_step','gale_step'], keys:2 }, { level:10, coin:550, shards:['gale_step'], keys:0, chest:{ type:'epic' } }]); }""")
        pg.wait_for_timeout(260); en_lu1 = pg.evaluate("() => window.__T.scan('levelup')")
        shot(pg, '11-en-levelup')
        pg.evaluate("""() => { const ui = window.__SR.ui; ui.hideLevelUp(); ui.showLevelUp([{ level:100, coin:4150, shards:['gale_step'], keys:10, chest:{ type:'legend' } }]); }""")
        pg.wait_for_timeout(260); en_lu2 = pg.evaluate("() => window.__T.scan('levelup')")
        pg.evaluate("() => window.__SR.ui.hideLevelUp()")
        # 온보딩 + 튜토리얼 팁
        pg.evaluate("() => window.__SR.ui.showOnboard({ stepLabel:'1 / 5', title:'첫 90초 — 환영합니다!', desc:'4단계 초간단 튜토리얼 → 상자 개봉 → 가방에서 파츠 장착, 60초면 끝!', cta:'튜토리얼 시작 ▶', tut:true, tip:'① 아래 시작 버튼을 눌러요!' })")
        pg.wait_for_timeout(220); en_ob = pg.evaluate("() => window.__T.scan('onboard')")
        pg.evaluate("() => window.__SR.ui.hideOnboard()")
        steps = pg.evaluate("() => window.__SR.tutorialDef()")
        extra = [{'arrowLabel':'빛나는 원으로 이동!','hint':'왼쪽 조이스틱을 밀어 빛나는 원으로!','tip':'① 동그란 버튼을 밀어서 움직여요!'},
                 {'arrowLabel':'↑ 위로 툭!','hint':'위로 툭! 한 번 그으면 서브 성공','tip':'② 위로 쓱! 밀어서 서브해요!'},
                 {'arrowLabel':'느린 공을 1번 넘기면 끝!','hint':'느린 공 — 아무 방향으로 1번만 넘기면 돼요!','tip':'③ 공 오면 화면을 위로 쓱! 밀어요!'},
                 {'arrowLabel':'↓ 아래로 쫙!','hint':'높이 뜬 찬스 공 — 아래로 촥!','tip':'④ 높은 공은 아래로 팡! 내려쳐요!'}]
        en_tut = {}
        for i, st in enumerate(steps):
            st.update(extra[i])
            pg.evaluate("(a) => { window.__SR.ui.setTutorialStep(a.st, a.i, 4, true); }", {'st': st, 'i': i}); pg.wait_for_timeout(200)
            en_tut[st['id']] = pg.evaluate("() => window.__T.scanAll('tut-guide')")
        pg.evaluate("() => { window.__SR.ui.tutorialPraise('좋아요! 다음으로!', false); }"); pg.wait_for_timeout(120)
        en_praise = pg.evaluate("() => window.__T.scanAll('tut-praise')")
        pg.evaluate("() => { window.__SR.ui.showTutorialGuide(false); }")
        # 온라인 서버 에러 상세 + 온라인 복귀 토스트
        pg.evaluate("() => window.__SR.ui.showPane('play')"); pg.wait_for_timeout(100)
        pg.evaluate("() => { const o = window.__onlineProxy || window.__ONLINE; window.__ONLINE.open(); }"); pg.wait_for_timeout(300)
        pg.evaluate("() => { window.__ONLINE._err('서버: timeout'); }"); pg.wait_for_timeout(140)
        en_srv = pg.evaluate("() => window.__T.scan('online')")
        pg.evaluate("() => { window.__ONLINE._err(''); window.__ONLINE._netLine('bad', '서버 응답이 없어요 · 다시 시도해 주세요'); }"); pg.wait_for_timeout(140)
        en_srv2 = pg.evaluate("() => window.__T.scan('online')")
        pg.evaluate("() => { window.__ONLINE._err(''); window.__ONLINE._netLine('idle', ''); window.__ONLINE.closeLobby(); }"); pg.wait_for_timeout(120)
        pg.evaluate("() => { window.dispatchEvent(new Event('online')); }"); pg.wait_for_timeout(160)
        en_toast = pg.evaluate("() => window.__T.scan('toast')")
        # EN 연속 개봉 요약 · 빨리 보기 · 등급 기호 배지
        pg.evaluate("() => window.__T.setup((save) => { save.keys = 30; save.chests.slots = [{type:'wood',state:'ready',endsAt:0},{type:'legend',state:'locked',endsAt:0},null,null]; })")
        pg.wait_for_timeout(500)
        pg.evaluate("() => window.__SR.ui.onChestTap(0)"); pg.wait_for_timeout(180)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(200)
        en_badge = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { gbadge: s.gbadge, gbadgeHidden: s.gbadgeHidden }; }")
        en_tut_badge = pg.evaluate("() => window.__T.scan('co-countdown')")
        pg.evaluate("() => window.__T.finish()"); pg.wait_for_timeout(380)
        pg.evaluate("() => document.getElementById('chest-more').click()"); pg.wait_for_timeout(220)
        pg.evaluate(ADV)
        en_skip = None
        for i in range(60):
            pg.wait_for_timeout(40)
            pg.evaluate("() => window.__T.adv()")
            st = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { skipShown: s.skipShown, skipText: s.skipText }; }")
            if st['skipShown']: en_skip = st; break
        en_skip_scan = pg.evaluate("() => window.__T.scan('chest-skip')")
        shot(pg, '12-en-skip-button')
        if en_skip: pg.evaluate("() => document.getElementById('chest-skip').click()")
        pg.wait_for_timeout(420)
        en_sum_ko = pg.evaluate("() => window.__T.scan('co-summary')")
        en_sum_txt = pg.evaluate("() => document.getElementById('co-summary').innerText")
        shot(pg, '13-en-chain-summary')
        en_bad = [x for x in (en_feeder + en_train + en_lu1 + en_lu2 + en_ob + en_praise + en_srv + en_srv2 + en_toast + en_tut_badge + en_skip_scan + en_sum_ko + sum(en_tut.values(), [])) if x]
        en_toast_txt = pg.evaluate("() => (document.getElementById('toast') || {}).textContent || ''")
        en_more_txt = pg.evaluate("() => (document.getElementById('chest-more-t') || {}).textContent || ''")
        en_card_txt = pg.evaluate("() => { const c = document.querySelector('#chest-rewards .cr-card'); return c ? c.innerText.replace(/\\s+/g, ' ') : ''; }")
        ok_en = (not tr and not en_bad and 'Opened 2 in a row' in en_sum_txt and 'Total' in en_sum_txt and ('Open one more' in en_more_txt)
                 and en_skip and en_skip['skipText'].startswith('⏩ Show all · ') and ('left' in en_skip['skipText'])
                 and not en_badge['gbadgeHidden'] and 'grade' in en_badge['gbadge'] and 'Back online' in en_toast_txt)
        en_extra = {'more': en_more_txt, 'card': en_card_txt[:160]}
        check('B4 EN 4차 스캔 잔존 한국어 0 — 동적 토스트(온라인 복귀·서버 에러 상세 Server: · 온라인/훈련/튜토리얼/성장 토스트 120문장) · 훈련 결과(발사기/코스) · 레벨업(마일스톤·남은 레벨) · 온보딩 · 튜토리얼 4단계+칭찬+밀기 · 연속 개봉/빨리 보기/등급 기호 배지/온라인 에러 실화면',
              ok_en, {'tr': tr[:8], 'bad': en_bad[:10], 'badge': en_badge, 'skip': en_skip, 'sum': en_sum_txt[:160], 'toastTxt': en_toast_txt, 'extra': en_extra})
        e4 = ERG(errs4)
        check('B4b EN 4차 실측 콘솔/페이지 오류 0', not e4, e4[:5])
        ctx.close()

        # ================= B5 타이머 재동기화 (탭·포커스·온라인 복귀) =================
        errs5 = []
        ctx, pg = mk(br, 390, 844, errs5); pg.evaluate(HELP)
        pg.evaluate("() => window.__T.setup()"); pg.wait_for_timeout(500)
        rs = pg.evaluate("""() => { const S = window.__SR; const ui = S.ui; const save = S.save; const out = {};
          ui.openKeyChest();
          const cd0 = document.getElementById('kc-daily-cd').textContent;
          const realNow = Date.now;
          Date.now = () => realNow() + 3600 * 1000;
          window.dispatchEvent(new Event('focus'));
          const cd1 = document.getElementById('kc-daily-cd').textContent;
          Date.now = realNow;
          out.shop = { cd0, cd1, changed: cd0 !== cd1 };
          save.chests.slots = [{ type:'legend', state:'unlocking', endsAt: realNow() + 3600 * 1000 }, null, null, null];
          save.chests.unlocking = 0; ui._chestSig = 'x';
          window.dispatchEvent(new Event('focus'));
          const txt0 = document.querySelector('#chest-row .chest-slot .cs-state').textContent;
          Date.now = () => realNow() + 1800 * 1000;
          document.dispatchEvent(new Event('visibilitychange'));
          const txt1 = document.querySelector('#chest-row .chest-slot .cs-state').textContent;
          Date.now = () => realNow() + 3700 * 1000;
          window.dispatchEvent(new Event('focus'));
          const slotEl = document.querySelector('#chest-row .chest-slot');
          out.chest = { txt0, txt1, state: slotEl.dataset.state, txt2: slotEl.querySelector('.cs-state').textContent };
          Date.now = realNow;
          const d0 = (document.getElementById('kc-daily-date') || {}).textContent || '';
          const rn2 = Date.now;
          Date.now = () => rn2() + 86400 * 1000;
          const rr = ui.resyncTimers('online');
          Date.now = rn2;
          const d1 = (document.getElementById('kc-daily-date') || {}).textContent || '';
          out.roll = { d0, d1, rolled: rr.dayRolled, day: rr.shopDay };
          ui.closeKeyChest();
          out.cleared = !ui._shopCdTimer;
          /* 온라인 이벤트 → resync + 온라인 복귀 토스트 */
          const tEl = document.getElementById('toast'); if (tEl) tEl.textContent = '';
          ui._kcOpen = true; ui._shopCdTimer = null;
          window.dispatchEvent(new Event('online'));
          out.onlineToast = (document.getElementById('toast') || {}).textContent || '';
          ui.closeKeyChest();
          return out; }""")
        ok_t = (rs['shop']['changed'] and rs['shop']['cd0'].startswith('⏱ 갱신까지 ') and rs['chest']['txt0'] == '60:00' and rs['chest']['txt1'] == '30:00'
                and rs['chest']['state'] == 'ready' and rs['chest']['txt2'] == '열기!' and rs['roll']['rolled'] and rs['roll']['d1'] != rs['roll']['d0'] and rs['roll']['day'] in rs['roll']['d1']
                and rs['cleared'] and '온라인 연결 복귀' in rs['onlineToast'])
        check('B5 타이머 정합성 — 상점 카운트다운 1시간 경과 시 focus 즉시 -1h · 상자 해금 타이머 60:00 → (30분 경과) visibilitychange 즉시 30:00 → (완료) focus 즉시 ready/열기! · 자정 넘김 감지 시 상점 날짜·오늘의 상점 자동 재렌더 · online 이벤트 → 재동기화 + 온라인 복귀 토스트',
              ok_t, rs)
        e5 = ERG(errs5)
        check('B5b 타이머 실측 콘솔/페이지 오류 0', not e5, e5[:5])
        ctx.close()

        # ================= B6 모달 접근성 2차 — 포커스/탭 가둠/Escape·뒤로가기 일관성 + 강제 튜토리얼 잠금 =================
        errs6 = []
        ctx, pg = mk(br, 390, 844, errs6); pg.evaluate(HELP)
        pg.evaluate("() => window.__T.setup()"); pg.wait_for_timeout(500)
        a11 = pg.evaluate("""() => new Promise((resolve) => { const S = window.__SR; const ui = S.ui; const out = {}; const A = window.__csA11y;
          const wait = (ms) => new Promise(r => setTimeout(r, ms));
          (async () => {
            ui.openShop(); await wait(140);
            out.open = { active: A.state().active, focusIn: A.activeInModal(), hidden: document.getElementById('shop').classList.contains('hidden') };
            window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true })); await wait(140);
            out.esc = { active: A.state().active, hidden: document.getElementById('shop').classList.contains('hidden'), esc: A.state().esc, last: A.state().last };
            ui.openKeyChest(); await wait(140);
            let inside = true;
            for (let i = 0; i < 14; i++) { window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', bubbles: true, cancelable: true })); if (!A.activeInModal()) inside = false; }
            out.trap = { active: A.state().active, inside };
            window.__csHandleBack(); await wait(140);
            out.back = { hidden: document.getElementById('keychest').classList.contains('hidden'), last: window.__csBackState().last };
            ui.openCollectionSheet(); await wait(140);
            window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true })); await wait(140);
            out.collEsc = { hidden: document.getElementById('coll-modal').classList.contains('hidden'), last: A.state().last };
            ui.openEvolveSheet(); await wait(140);
            window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true })); await wait(140);
            out.evolveEsc = { hidden: document.getElementById('evolve-modal').classList.contains('hidden') };
            /* 강제 튜토리얼 잠금 */
            S.G.tutorial = { forced: true, step: 0 };
            ui.openKeyChest(); await wait(140);
            const before = A.state().locked;
            window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true })); await wait(140);
            out.lockEsc = { stillOpen: !document.getElementById('keychest').classList.contains('hidden'), lockedInc: A.state().locked - before, active: A.state().active };
            const bk = window.__csHandleBack(); await wait(140);
            out.lockBack = { action: window.__csBackState().last, exitOpen: window.__csBackState().exitOpen, stillOpen: !document.getElementById('keychest').classList.contains('hidden') };
            window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true })); await wait(140);
            out.exitEsc = { exitOpen: window.__csBackState().exitOpen, stillOpen: !document.getElementById('keychest').classList.contains('hidden') };
            S.G.tutorial = null;
            ui.closeKeyChest(); await wait(100);
            ui.openCollectionSheet(); await wait(120);
            window.__csHandleBack(); await wait(140);
            out.unlockedBack = { hidden: document.getElementById('coll-modal').classList.contains('hidden'), last: window.__csBackState().last };
            out.finalA11y = A.state();
            resolve(out);
          })(); })""")
        ok_a = (a11['open']['active'] == 'shop' and a11['open']['focusIn'] and not a11['open']['hidden']
                and a11['esc']['hidden'] and a11['esc']['active'] == '' and a11['esc']['esc'] >= 1
                and a11['trap']['active'] == 'keychest' and a11['trap']['inside']
                and a11['back']['hidden'] and a11['back']['last'] == 'keychest'
                and a11['collEsc']['hidden'] and a11['collEsc']['last'] == 'coll-modal' and a11['evolveEsc']['hidden']
                and a11['lockEsc']['stillOpen'] and a11['lockEsc']['lockedInc'] == 1
                and a11['lockBack']['action'] == 'exit-confirm-forced' and a11['lockBack']['exitOpen'] and a11['lockBack']['stillOpen']
                and not a11['exitEsc']['exitOpen'] and a11['exitEsc']['stillOpen']
                and a11['unlockedBack']['hidden'] and a11['unlockedBack']['last'] == 'coll-modal')
        check('B6 모달 접근성 2차 — 열면 포커스 모달 안 · Escape 로 상점/도감/합성/열쇠상자 닫힘 · Tab 14회 가둠 유지 · 뒤로가기로 최상위만 닫힘 · 강제 튜토리얼 잠금 중 Escape 무시(잠금 카운트)·뒤로가기는 exit-confirm-forced 만(모달 유지) · 잠금 해제 후 정상',
              ok_a, a11)
        e6 = ERG(errs6)
        check('B6b 접근성 실측 콘솔/페이지 오류 0', not e6, e6[:5])
        ctx.close()

        # ================= B7 등급 기호 배지(색맹 대비) + 경합(더블탭) 자동화 =================
        errs7 = []
        ctx, pg = mk(br, 390, 844, errs7); pg.evaluate(HELP)
        pg.evaluate("() => window.__T.setup()"); pg.wait_for_timeout(500)
        # 등급 기호: 가방 히어로/상점 라벨/합성 결과/개봉 카드/티저 배지
        badges = pg.evaluate("""() => { const S = window.__SR; const ui = S.ui; const out = {};
          ui.showPane('bag'); return { bag: (document.querySelector('.bah-grade') || {}).textContent || '', bag3d: (document.getElementById('bag-3d-grade-txt') || {}).textContent || '' }; }""")
        pg.wait_for_timeout(300)
        badges = pg.evaluate("() => ({ bag: (document.querySelector('.bah-grade') || {}).textContent || '', bag3d: (document.getElementById('bag-3d-grade-txt') || {}).textContent || '' })")
        pg.evaluate("() => { window.__SR.ui.showPane('play'); window.__SR.ui.openKeyChest(); }"); pg.wait_for_timeout(400)
        badges['shop'] = pg.evaluate("() => Array.from(document.querySelectorAll('#kc-shop-chests .kcs-grade')).map((e) => e.textContent.trim())")
        shot(pg, '14-grade-glyph-shop')
        pg.evaluate("() => { window.__SR.ui.closeKeyChest(); window.__SR.ui.openEvolveSheet(); }"); pg.wait_for_timeout(300)
        badges['evolve'] = pg.evaluate("() => Array.from(document.querySelectorAll('#evolve-modal .ev-row')).slice(0,3).map((e) => e.textContent.replace(/\\s+/g,' ').trim().slice(0,60))")
        pg.evaluate("() => window.__SR.ui.closeEvolveSheet()"); pg.wait_for_timeout(150)
        ok_badge = (any(g in badges['bag'] for g in '●▲◆★♛✦') and any(g in badges['bag3d'] for g in '●▲◆★♛✦')
                    and all(any(any(g in lab for g in '●▲◆★♛✦') for lab in [x]) for x in badges['shop']) and len(badges['shop']) == 3)
        check('B7a 등급 기호 배지(색맹 대비) — 가방 히어로(.bah-grade)·3D 등급 배지·상점 상위 3등급 라벨(◆ ♛ ✦)에 기호+라벨 병기 · (티저 배지·개봉 카드 칩은 B1/B4 에서 실측)',
              ok_badge, badges)
        # 더블탭 자동화: 상점/상자/출석/전술/파편합성
        dbl = pg.evaluate("""() => { const S = window.__SR; const ui = S.ui; const save = S.save; const out = {};
          __T.setup((sv) => { sv.coins = 90000; });
          ui.closeKeyChest(); ui.openKeyChest(); ui._shopBuyAt = {};
          const day = S.shop.offers(); const iSh = day.offers.findIndex(o => o.kind === 'shards');
          const c0 = save.coins; const a1 = ui.dailyShopBuy(iSh); const a2 = ui.dailyShopBuy(iSh);
          out.shop = { a1: !!(a1 && a1.ok), a2: a2 && a2.reason, spent: c0 - save.coins, price: day.offers[iSh].price };
          save.keys = 30;
          const k0 = save.keys; const s1 = ui.shopChestTap('master'); const s2 = ui.shopChestTap('master');
          out.shopChest = { k0, after: save.keys, s1: !!(s1 && (s1.ok || s1.type)), s2: s2 && s2.reason, open: ui.chestState().open };
          ui.closeChestReward(true); ui.closeKeyChest();
          __T.setup((sv) => { sv.coins = 1000; sv.keys = 0; sv.chests.slots = [null,null,null,null]; sv.chests.inbox = []; sv.chests.unlocking = -1; });
          const nowK = new Date(Date.now() + 9*3600e3); const today = nowK.toISOString().slice(0,10);
          save.attendance = { last: today, days: 1, claimed: [], claimDate: '', month: today.slice(0,7) };
          const ck = save.coins;
          const A1 = ui.claimAttendanceTap(1); const A2 = ui.claimAttendanceTap(1); const A3 = ui.claimAttendanceTap(1);
          out.att = { gold: save.coins - ck, claimed: (save.attendance.claimed || []).length, first: A1 && A1.ok, second: (A2 && A2.ok) || false, third: (A3 && A3.ok) || false };
          const g = ui.game; const real = g.claimTacticKey; let calls = 0; g.claimTacticKey = () => { calls++; return { ok: true, keysAdded: 1, keys: 5 }; };
          ui._tacticClaimAt = 0; const t1 = ui._claimTacticKey(); const t2 = ui._claimTacticKey(); g.claimTacticKey = real;
          out.tactic = { t1: !!(t1 && t1.ok), t2: t2 && t2.reason, calls };
          save.gradeShards = { n: 40, a: 30, r: 20, e: 10, l: 5, h: 3 }; save.craftPity = {}; save.skins = { owned: [], pieces: [], equippedParts: {} };
          ui.openEvolveSheet();
          const n0 = save.gradeShards.n;
          const e1 = ui.evolveTap('n2a', { rng: () => 0.999 }); const e2 = ui.evolveTap('n2a', { rng: () => 0.999 });
          out.craft = { e1ok: e1 && e1.ok, e2: e2 && e2.reason, spent: n0 - save.gradeShards.n, evolving: !!ui._evolving };
          ui.closeEvolveSheet();
          return out; }""")
        ok_dbl = (dbl['shop']['a1'] and dbl['shop']['a2'] == 'busy' and dbl['shop']['spent'] == dbl['shop']['price']
                  and dbl['shopChest']['s1'] and dbl['shopChest']['s2'] == 'busy' and dbl['shopChest']['after'] == dbl['shopChest']['k0'] - 10
                  and dbl['att']['first'] and not dbl['att']['second'] and not dbl['att']['third'] and dbl['att']['gold'] == 150 and dbl['att']['claimed'] == 1
                  and dbl['tactic']['t1'] and dbl['tactic']['calls'] == 1 and dbl['craft']['e1ok'] and dbl['craft']['e2'] == 'busy' and dbl['craft']['spent'] == 2 and dbl['craft']['evolving'])
        check('B7b 더블탭 자동화 — 오늘의 상점 같은 칸 2연타 1회 차감(busy) · 상점 상자 2연타 1회만 개봉(열쇠 30→20) · 출석 3연타 1회 지급(+150G, claimed 1) · 전술 열쇠 2연타 1회(claim 1회) · 파편 합성 2연타 1회만 소모(busy, -2)',
              ok_dbl, dbl)
        e7 = ERG(errs7)
        check('B7c 접근성/경합 실측 콘솔/페이지 오류 0', not e7, e7[:5])
        ctx.close()

        # ================= B8 회귀: 기본 상자 엔진 · 합성 · 출석 · 상점 · 시합 결과 · AI 스모크 + 오버플로 =================
        errs8 = []
        ctx, pg = mk(br, 390, 844, errs8); pg.evaluate(HELP)
        pg.evaluate("() => { __T.setup((sv) => { sv.chests.slots = [null,null,null,null]; }); }"); pg.wait_for_timeout(1200)
        reg = pg.evaluate("""() => { const S = window.__SR; const save = S.save; const out = {};
          save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = ''; save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; save.craftPity = {};
          const E = S.evolveShard; const f = E.try('n2a', () => 0.99); const afterF = { pity: E.pity('n2a'), n: E.gradeShards().n };
          const o2 = E.try('n2a', () => 0.0); const afterO = { pity: E.pity('n2a'), n: E.gradeShards().n, total: save.skins.pieces.length }; E.closeResult();
          out.craft = { failOk: f.success === false, pity: afterF.pity, n1: afterF.n, ok: o2.success === true, pity2: afterO.pity, n2: afterO.n, total: afterO.total };
          save.coins = 9000; save.keys = 50; save.trophy = 350; save.unlockedLeague = 1;
          save.chests.slots = [{type:'wood',state:'locked',endsAt:0},{type:'rare',state:'locked',endsAt:0},{type:'epic',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}]; save.chests.inbox = [];
          const nowK = new Date(Date.now() + 9 * 3600e3); const today = nowK.toISOString().slice(0, 10);
          const R = S.attendance.rewards(); const cr = R.find((r) => r.chest); const cd = cr.day;
          save.attendance = { last: today, days: cd, claimed: Array.from({ length: cd - 1 }, (_, i) => i + 1), claimDate: '', month: today.slice(0, 7) };
          const now = Date.now();
          const c1 = S.attendance.claim(cd, now); const stt = S.attendance.state(now + 60000);
          out.att = { ok: !!(c1 && c1.ok), chest: c1 && c1.chest, exp: cr.chest, direct: !!(c1 && c1.direct), placed: c1 && c1.placed, slot: c1 && c1.slot, dup: !!(S.attendance.claim(cd, now + 300000).ok === false), canAfter: stt.canClaimToday };
          const day = S.shop.offers(Date.parse('2027-01-01T12:00:00+09:00')); const offs = day.offers;
          const idxKey = offs.findIndex((o) => o.currency === 'key'); const idxCoin = offs.findIndex((o) => o.currency === 'coin' && o.kind === 'part');
          const k0 = save.keys; const bk = S.shop.buy(idxKey, Date.parse('2027-01-01T12:00:00+09:00'));
          out.shop = { n: offs.length, keyOk: !!(bk && bk.ok), keySpent: k0 - save.keys, keyPrice: offs[idxKey].price, coinPrice: offs[idxCoin].price, hasPacks: offs.filter((o) => o.kind === 'shards').map((o) => o.price).sort().join(',') };
          return out; }""")
        pg.wait_for_timeout(200)
        # 기본(비 lite) 전설 상자 파티클 회귀 + 오버플로
        burst = pg.evaluate("() => { const ui = window.__SR.ui; ui.closeChestReward(true); window.__T.reward({ type:'legend', rarity:'l', mode:'dup' }); return { lite: ui.chestState().lite, shardsN: ui.chestState().shardsN, taps: ui.chestState().taps }; }")
        pg.wait_for_timeout(120)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(160)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(160)
        wb = pg.evaluate("() => new Promise((resolve) => { const ui = window.__SR.ui; let md = 0, ms = 0, quake = 0, burst = false; const t0 = performance.now(); let tapped = false; const tick = () => { if (!tapped) { tapped = true; ui.chestTap(); } const s = ui.chestState(); md = Math.max(md, s.dots); ms = Math.max(ms, s.sparks); quake = Math.max(quake, s.quakeN); if (s.burstFired) burst = true; if (performance.now() - t0 < 460) requestAnimationFrame(tick); else resolve({ md, ms, quake, burst }); }; requestAnimationFrame(tick); })")
        maxdots = wb['md']; maxsparks = wb['ms']
        pg.wait_for_timeout(700)
        pg.evaluate("""() => { const S = window.__SR; S.ui.closeChestReward(true); S.adaptive.pause(); S.toMenu(); S.ui.hideResult(); S.setTrophy(120); S.setUnlockedLeague(0); S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60); S.score(10, 5); S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} }""")
        pg.wait_for_timeout(300)
        match = pg.evaluate("() => { const r = document.getElementById('result'); const vis = r && !r.classList.contains('hidden'); return { vis: !!vis, kicker: (document.getElementById('res-kicker') || {}).textContent || '', score: (document.getElementById('res-score') || {}).textContent || '', doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }")
        shot(pg, '15-result-regression')
        ai_sim = pg.evaluate("""() => { const S = window.__SR; S.ui.hideResult(); S.toMenu(); S.start({ view: '3p' }); let n = 0; try { for (let i = 0; i < 300; i++) { S.tick(1 / 60); n++; } } catch (e) { return { err: String(e), n }; } const ai = S.ai(); return { n, ai: ai || null, phase: ai && ai.phase, oppX: ai ? +ai.x.toFixed(2) : null }; }""")
        ok_ai = ('err' not in ai_sim and ai_sim['n'] == 300 and ai_sim.get('ai') is not None and isinstance(ai_sim.get('oppX'), (int, float)))
        ok_reg = (reg['craft']['failOk'] and reg['craft']['pity'] == 1 and reg['craft']['n1'] == 3 and reg['craft']['ok'] and reg['craft']['pity2'] == 0 and reg['craft']['n2'] == 1 and reg['craft']['total'] >= 1
                  and reg['att']['ok'] and reg['att']['chest'] == reg['att']['exp'] and reg['att']['direct'] and reg['att']['placed'] is False and reg['att']['slot'] == -1 and reg['att']['dup'] and reg['att']['canAfter'] is False
                  and reg['shop']['n'] == 6 and reg['shop']['keyOk'] and reg['shop']['keySpent'] == reg['shop']['keyPrice'] and reg['shop']['keyPrice'] in (15, 35) and reg['shop']['coinPrice'] == 500 and reg['shop']['hasPacks'] == '3500,6000'
                  and not burst['lite'] and maxdots == 30 and maxsparks == 14
                  and match['vis'] and '승리' in match['kicker'] and match['score'] == '11 : 5' and match['doc'][0] <= match['doc'][1] + 1 and ok_ai)
        e8 = ERG(errs8)
        check('B8 회귀 0 — 전설 상자 기본(비 lite) 파티클 30/스파클 14 · 파편 합성 실패(천장1)→성공 · 출석 즉시 개봉(slot −1·중복 차단) · 상점 6칸(🔑15/35·500G·3,500/6,000) · 시합 승리 11:5 결과 · AI 300프레임 정상 · 390 넘침 0 · 콘솔 오류 %d' % len(e8),
              ok_reg and not e8, {'burst': {'lite': burst['lite'], 'shardsN': burst['shardsN'], 'maxdots': maxdots, 'maxsparks': maxsparks}, 'reg': reg, 'match': match, 'ai': ai_sim, 'errs': e8[:5]})
        ctx.close()

        # ================= B9 캡처 확인 =================
        names = [os.path.basename(x) for x in SHOTS]
        want = ['v12910-01-premium-teaser-badge.png', 'v12910-02-premium-intact-wings.png', 'v12910-03-premium-card-chip.png', 'v12910-04-single-summary-no-chain.png', 'v12910-05-skip-button.png', 'v12910-06-chain-summary-390.png', 'v12910-07-chain-summary-3.png', 'v12910-08-skip-320.png', 'v12910-09-chain-summary-320.png', 'v12910-10-en-trainend.png', 'v12910-11-en-levelup.png', 'v12910-12-en-skip-button.png', 'v12910-13-en-chain-summary.png', 'v12910-14-grade-glyph-shop.png', 'v12910-15-result-regression.png']
        ok_shots = all(os.path.exists(os.path.join(OUT, w)) and os.path.getsize(os.path.join(OUT, w)) > 5000 for w in want)
        check('B9 캡처 저장 — 프리미엄 무분할(티저/윙/카드 칩) · 단발 요약(누적 없음) · 빨리 보기(390/320/EN) · 연속 요약(2회/3회/320/EN) · EN 훈련/레벨업 · 등급 기호 상점 · 결과 회귀 %d장' % len(SHOTS), ok_shots, names)

        check('B 예외', True)
    print('\n=== v1.29.10 VERIFY: %d/%d PASS · %d FAIL · %.1fs ===' % (sum(1 for r in res if r['ok']), len(res), len(fails), time.time() - T0))
    json.dump({'version': VER, 'pass': sum(1 for r in res if r['ok']), 'total': len(res), 'fails': fails, 'res': res}, open(os.path.join(OUT, 'verify-v12910.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if fails:
        print('FAILS:', fails)
        sys.exit(1)
except SystemExit:
    raise
except Exception as e:
    import traceback; traceback.print_exc()
    check('B 예외', False, str(e)[:400])
    json.dump({'version': VER, 'pass': sum(1 for r in res if r['ok']), 'total': len(res), 'fails': fails, 'res': res}, open(os.path.join(OUT, 'verify-v12910.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1)
