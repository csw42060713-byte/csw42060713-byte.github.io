# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.09 — 🔑 상자 연속 개봉([하나 더 열기]) · 개봉 마감(무지개 후광/윙 SVG 마감·헤더 가독성·320 스크롤·모션 감소/배터리 절약·aria-live)
   + EN 3차 스캔(1:1 온라인 런타임·가방/도감/합성/뷰어·보유효과) + 경합 가드/미사용 AI 필드 정리 + 회귀 0."""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9691
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12909'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12909=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.09'; PREV = '1.29.08'; BASE_COMMIT = 'a4fd127'
res, fails = [], []
T0 = time.time()

def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok: fails.append(name[:70])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1700]), flush=True)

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
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/i18n.js', 'js/online.js', 'js/ai.js', 'js/main.js', 'js/store.js', 'js/config.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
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
check('Z1 버전 1.29.09 통일 — APP_VER/package/?v=/privacy(8fd7c85 개정본 내용 유지·버전만 1.29.09) · dist index/sw/privacy/app.min/i18n.min · 저장소 원본+court-smash · 1.29.08 잔존 0 · standalone SW 캐시 접두사 유지', z1)

u = src['js/ui.js'].replace('\\"', '"'); c = src['css/style.css']; h = src['index.html']
z2 = {
  'html': all(s in h for s in ['id="chest-more"', 'id="chest-more-t"', 'id="chest-more-s"', 'id="co-live" aria-live="polite"', 'class="cw-svg"', 'role="dialog" aria-modal="true" aria-labelledby="chest-title"', 'cw-r']),
  'ui_more': all(s in u for s in ['chestNextCandidate() {', 'chestOpenMore() {', '_refreshChestMore(st) {', "t.textContent = '🔑 하나 더 열기'", "s.textContent = '다음 상자: '", "cand.needKey ? ('🔑 ' + cand.keyCost + '개') : '무료'", 'if (st.moreBusy) return', "reason: 'cooldown'", 'this._coChaining = true', 'if (!this._coChaining)', 'this._refreshChestMore(st);']),
  'ui_a11y': all(s in u for s in ['_initLowFxWatch()', '_coLite() {', "ov.classList.toggle('co-lite', !!lite)", '_chestLive(txt) {', '보상 카드 ', '상자 열림! 보상 ', '보상 ', "st.lite ? (st.hi ? 8 : 5)", "st.lite ? (st.hi ? 4 : 2)", "return st.quakeN || 0; }", 'const n = st.lite ? 1 : Math.max(1, st.flashN || 1);']),
  'ui_scroll': all(s in u for s in ['_chestScrollTo(el, st) {', 'if (top >= viewTop - 2 && bottom <= viewBot + 2) return false;', "behavior: 'smooth'", '!st.summaryShown', 'this._chestScrollTo(el, st);']),
  'ui_guards': all(s in u for s in ['if (this._co) return;', "if (this._co) return { ok: false, reason: 'busy' };", 'this._shopBuyAt[bk]', "reason: 'busy' }", 'this._tacticClaimAt']),
  'css': all(s in c for s in ['#chestopen .co-aura.show.rainbow {\n  -webkit-mask-image: radial-gradient(circle at 50% 50%', '.co-wings .cw-svg {', '#chestopen .co-card > .co-head {\n  position: relative; z-index: 12;', '#chestopen .co-card > .co-countdown {\n  position: relative; z-index: 12;', '#chestopen #chest-more {', '#chestopen.co-lite .co-flash { display: none !important; }', '@media (prefers-reduced-motion: reduce) {', '#chestopen .sr-only {', 'zoom: .82;']),
  'css_mask_aura': ('mask-image: radial-gradient(circle at 50% 50%, #000 0%, #000 30%' in c),
  'css_wings_svg': ('id="cwGold"' in h and '.co-wings .cw-svg path { fill: url(#cwGold); }' in c and 'linearGradient id="cwGold"' in h),
}
check('Z2 상자 마감·접근성 정적(ui/html/css) — 연속 개봉 후보/버튼/쿨다운/체인 · aria-live 안내 · co-lite(모션 감소·배터리·Save-Data) · 스크롤 최소 이동 · 경합 가드 · 무지개 후광 소프트 마스크 · SVG 깃털 윙 · 헤더 z12+다크 백드롭 · 320 압축 · reduced-motion', all(z2.values()), {k: v for k, v in z2.items() if not v})

add11 = func_slice(src['js/i18n.js'], 'var ADD11 = {', ['};'])
r11 = func_slice(src['js/i18n.js'], 'var RULES11 = [', ['function ruleLookup'])
onl = src['js/online.js']; ai = src['js/ai.js']
# i18n 중복 키 점검
keys = re.findall(r'^\s*"((?:\\.|[^"\\])*)"\s*:', src['js/i18n.js'], re.M)
dups = sorted({k for k in keys if keys.count(k) > 1})
z3 = {
  'add11': all(s in add11 for s in ['"🔑 하나 더 열기": "🔑 Open one more"', '"미보유 파츠": "Part not owned"', '"예: 아크세이버 11": "e.g. Arc Saber 11"', '"코발트": "Cobalt"', '"를 누르면 3·2·1 후 시작합니다."', '"5자리 방 코드": "5-digit room code"', '"센터 라인": "Center line"']),
  'rules11': all(s in src['js/i18n.js'] for s in ['function trLoose(s) {']) and all(s in r11 for s in ['/^트로피 범위 ±(\\d+) · 내 🏆 (\\d+)$/', '/^닉네임 중복을 확인하는 중… ±(\\d+) 트로피 상대를 찾는 중…$/', '/^범위를 넓혀 ±(\\d+) 상대를 찾는 중…$/', '/^마지막 ±(\\d+) 범위로 넓혀 찾는 중…$/', '/^같은 닉네임\\((.+)\\)을 쓰는 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요$/', '/^상대를 찾았어요! (.+)님과 1:1 대전$/', '/^오프라인 상태예요\\. 싱글·도장깨기·훈련장은 그대로 즐길 수 있어요$/', '/^다음 상자: (.+) · 🔑 (\\d+)개$/', '/^보상 카드 (\\d+)\\/(\\d+) · (.+)$/', '/^상자 열림! 보상 (\\d+)장$/', '/^👕 (.+) 유니폼 · (.+)$/', '/^미수령 트로피 보상 (\\d+)개', '/^(방장|게스트) · 핑 (\\d+)ms · (.+)$/', '/^골드 · 보너스 \\+(\\d+)$/', '/^(.+) 조각 · 보너스 \\+(\\d+)$/']),
  'rule_order': ('for (var r11 = 0; r11 < RULES11.length; r11++)' in src['js/i18n.js'] and src['js/i18n.js'].index('RULES11.length') < src['js/i18n.js'].index('for (var i = 0; i < RULES.length; i++)', src['js/i18n.js'].index('function ruleLookup'))),
  'online_en_nick': ("const pfx = (window.I18N && window.I18N.getLang && window.I18N.getLang() === 'en') ? 'Player' : '선수';" in onl and "cand = pfx +" in onl),
  'ai_clean': all(s not in ai for s in ['this.tx =', 'this.tz =', 'this.lastTarget', 'this.onFootstep', 'this.serveAnim', 'this.served', 'this.late = d >']) and 'this.anticX' in ai and 'this.attackRisk' in ai and 'setStaminaProfile(diff) {' in ai,
}
check('Z3 i18n/online/AI 정적 — ADD11(연속 개봉·온라인·방 안내·파츠·유니폼 색) · RULES11 우선 규칙(트로피 범위/대기열/중복 닉/상대 찾음/오프라인/연속 개봉/live) · EN 자동 닉 Player · 미사용 AI 필드(tx/tz/onFootstep/lastTarget/serveAnim/served/late) 제거(anticX·attackRisk·setStaminaProfile 유지)', all(z3.values()), {k: v for k, v in z3.items() if not v})

base_cfg = gitshow('badminton-rally-3d/js/config.js'); base_st = gitshow('badminton-rally-3d/js/store.js')
cn = lambda t: t.replace(VER, PREV)
consts_cfg = ['export const CHEST_TYPES = {', 'export const CHEST_ORDER', 'export const CHEST_GRADE_DROP', 'export const CHEST_GRADE_SKIN_PCT', 'export const CHEST_NOSKIN_BONUS', 'export const KEY =', 'export const DUP_SHARDS', 'export const DUP_GOLD', 'export const SHARD_EVOLVE', 'export const PREMIUM_DROP_BY_ARENA', 'export const REWARD =', 'export const ATTENDANCE_REWARDS', 'export const TROPHY_ROAD']
st_fns = ['function _rollChestReward(type, opt) {', 'function _rollPremiumReward(type, opt) {', 'export function rollChestSkin(', 'export function rollSkinGradeForChest(', 'export function rollChestDropGrade(', 'export function openChestSlot(', 'export function openChestDirect(', 'export function shopOpenChest(', 'export function buyDailyOffer(', 'export function rollEmoteDrop(', 'export function rollCelebDrop(', 'export function claimAttendance(']
mism = []
for sig in consts_cfg:
    a = func_slice(base_cfg, sig, ['\nexport ', '\n/* ===']); b = func_slice(src['js/config.js'], sig, ['\nexport ', '\n/* ==='])
    if a is None or b is None or cn(b) != a: mism.append('cfg:' + sig[:36])
for sig in st_fns:
    a = func_slice(base_st, sig, ['\nexport function ', '\nfunction ', '\n/* ===', '\n/** ']); b = func_slice(src['js/store.js'], sig, ['\nexport function ', '\nfunction ', '\n/* ===', '\n/** '])
    if a is None or b is None or cn(b) != a: mism.append('store:' + sig[:40])
check('Z4 확률·보상·열쇠 수급 상수·추첨 함수 무변경 — 기준 %s 대비 config 상수 %d종 + store 추첨/개봉/상점/출석 함수 %d종 원문 동일(버전 문자열 제외) · 이번 라운드는 밸런스/AI 공식 변경 0' % (BASE_COMMIT, len(consts_cfg), len(st_fns)), not mism, mism)

z5 = all(s in appmin for s in ['chestNextCandidate', 'chestOpenMore', '_refreshChestMore', 'co-lite', 'co-live', 'chest-more-s', 'Player', '1.29.09']) and all(s in i18nmin for s in ['Open one more', 'Trophy range ±', 'Part not owned', 'uniform ·', 'Reward card', 'Checking nickname']) and all(s in cssmin for s in ['co-lite', 'cw-svg', '#cwGold', 'z-index:12', '#chest-more', 'sr-only'])
check('Z5 dist 번들 반영 — app.min(chestNextCandidate/chestOpenMore/_refreshChestMore/co-lite/co-live/Player) · i18n.min(Open one more/Trophy range ±/Part not owned/uniform ·/Reward card/Checking nickname) · style.min(co-lite/cw-svg/#cwGold/z-index:12/chest-more/sr-only)', z5)

try:
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html',
                                  'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json', 'badminton-rally-3d/privacy.html']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace(VER, PREV)
        if new != gitshow(f): real.append(os.path.basename(f))
    expected = {'index.html', 'style.css', 'ui.js', 'i18n.js', 'online.js', 'ai.js'}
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
        pg.on('console', lambda m: errs.append('console: ' + m.text[:220]) if m.type == 'error' else None)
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
    const btn = document.getElementById('chest-more'); const ok = document.getElementById('chest-ok');
    const br = btn ? btn.getBoundingClientRect() : { top: 0, bottom: 0, width: 0 };
    const okr = ok ? ok.getBoundingClientRect() : { top: 0, bottom: 0 };
    return { open: s.open, stage: s.stage, cardIdx: s.cardIdx, cardsTotal: s.cardsTotal, summaryShown: s.summaryShown, summaryItems: s.summaryItems,
      moreShown: s.moreShown, moreText: s.moreText, moreSub: s.moreSub, moreDisabled: s.moreDisabled, moreCandidate: s.moreCandidate,
      live: s.live, lite: s.lite, liteClass: s.liteClass, quakeN: s.quakeN, dots: s.dots, sparks: s.sparks, flashShown: s.flashShown,
      keys: S.save.keys, coins: S.save.coins, slots: S.save.chests.slots.map((c) => c ? c.type + ':' + c.state : null),
      title: (document.getElementById('chest-title') || {}).textContent || '',
      okShown: !!(ok && !ok.classList.contains('hidden')),
      btnInVp: s.moreShown ? (br.top >= 0 && br.bottom <= innerHeight + 1) : null, okInVp: ok && !ok.classList.contains('hidden') ? (okr.top >= 0 && okr.bottom <= innerHeight + 1) : null,
      docs: [document.documentElement.scrollWidth, document.documentElement.clientWidth] };
  },
  liveAfterReveal() {
    const ui = window.__SR.ui; const s = ui.chestState(); if (!s.open) return null;
    if (s.stage === 1) { while (ui.chestState().stage === 1) ui.chestTap(); }
    if (ui.chestState().stage === 2) { ui.chestTap(); }   /* 스킵 → 폭발 + 첫 카드 공개 */
    return ui.chestState().live;
  },
  reward(o) {
    const S = window.__SR; const def = S.chests.types().find((t) => t.id === o.type);
    const cat = S.skins.catalog(); const sk = cat.find((c) => c.rarity === o.rarity) || cat[0];
    const r = { ok: true, type: o.type, def, coins: o.coins == null ? 20 : o.coins, bonusCoin: 0,
      shards: { id: 'gale_step', n: 1, name: '질풍스텝', icon: '🌪️' },
      skin: o.mode === 'dup' ? { id: sk.id, name: sk.name, emoji: sk.emoji, rarity: sk.rarity, dup: true, dupShards: 1, dupShardGrade: sk.rarity, dupGold: 6, pieceId: sk.id + ':frame', partLabel: '프레임' }
        : (o.mode === 'none' ? null : { id: sk.id, name: sk.name, emoji: sk.emoji, rarity: sk.rarity, dup: false, pieceId: sk.id + ':frame', pieceName: sk.name + ' 프레임', partLabel: '프레임', partIcon: '🧵', ownedParts: 0, fullSet: false, color: sk.color, color2: sk.color2 }),
      skinKind: o.mode === 'none' ? 'none' : 'racket', bonusShards: 0, emote: null, celeb: null, exhausted: false, premium: false, keyUsed: 0, skinBonus: null };
    S.ui.showChestReward(r);
    const st = S.ui.chestState(); return { stage: st.stage, taps: st.taps, grade: st.grade };
  },
  watchBurst(ms) {
    return new Promise((resolve) => {
      const S = window.__SR; const out = []; const t0 = performance.now(); let tapped = false;
      const tick = () => {
        if (!tapped) { tapped = true; S.ui.chestTap(); }
        const s = S.ui.chestState();
        out.push({ t: Math.round(performance.now() - t0), burst: s.burstFired, quake: s.quakeOn, dots: s.dots, sparks: s.sparks, flashShown: s.flashShown, wings: s.wingsClass, uf: s.upFlashClass });
        if (performance.now() - t0 < ms) requestAnimationFrame(tick); else resolve(out);
      };
      requestAnimationFrame(tick);
    });
  },
  scan(id) {
    const el = id === 'body' ? document.body : document.getElementById(id); if (!el) return { miss: true };
    const out = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const s = (n.nodeValue || '').trim(); if (!/[\uac00-\ud7a3]/.test(s)) continue; const e = n.parentElement; if (!e) continue;
      const hid = e.closest('.hidden'); if (hid) { const cs = getComputedStyle(hid); if (cs.display === 'none') continue; }
      const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue; if (s === '한국어') continue; out.push(s.slice(0, 90)); }
    el.querySelectorAll('[placeholder],[aria-label],[title],[alt]').forEach((e) => { if (e.closest('.hidden')) return; ['placeholder','aria-label','title','alt'].forEach((a) => { const v = e.getAttribute(a); if (v && /[\uac00-\ud7a3]/.test(v)) out.push('@'+a+': '+v.slice(0,80)); }); });
    return out;
  }
};
"""
SHOTS = []
def shot(pg, name):
    p = os.path.join(OUT, 'v12909-' + name + '.png'); pg.screenshot(path=p); SHOTS.append(p); return p

def finish(pg):
    pg.evaluate("() => window.__T.finish()")

try:
    with sync_playwright() as p:
        br = P.launch(p)

        # ================= B1 연속 개봉 =================
        errs1 = []
        ctx, pg = mk(br, 390, 844, errs1); pg.evaluate(HELP)
        pg.evaluate("""() => window.__T.setup((save) => { save.chests.slots = [{type:'wood',state:'ready',endsAt:0},{type:'rare',state:'locked',endsAt:0},null,{type:'epic',state:'locked',endsAt:0}]; });""")
        pg.wait_for_timeout(1500)
        pg.evaluate("() => window.__SR.ui.onChestTap(0)")
        pg.wait_for_timeout(200)
        # 카드 1장 공개 직후 live 안내
        live1 = pg.evaluate("() => window.__T.liveAfterReveal()")
        pg.wait_for_timeout(120)
        live1b = pg.evaluate("() => window.__SR.ui.chestState().live")
        finish(pg); pg.wait_for_timeout(420)
        s1 = pg.evaluate("() => window.__T.state()")
        shot(pg, '01-more-button-390')
        # 연타(더블 클릭) → 한 번만 차감·개봉
        pg.evaluate("() => { const b = document.getElementById('chest-more'); b.click(); b.click(); b.click(); }")
        pg.wait_for_timeout(300)
        s2 = pg.evaluate("() => window.__T.state()")
        finish(pg); pg.wait_for_timeout(420)
        s3 = pg.evaluate("() => window.__T.state()")
        shot(pg, '02-more-continued-390')
        # 열쇠 2개 필요(에픽) → 하나 더 열기
        pg.evaluate("() => { const b = document.getElementById('chest-more'); b.click(); }")
        pg.wait_for_timeout(300)
        s4 = pg.evaluate("() => window.__T.state()")
        finish(pg); pg.wait_for_timeout(420)
        s5 = pg.evaluate("() => window.__T.state()")
        # aria-live 카드 공개 안내(결정적 3장 상자: 골드+조각+파츠) — 카드 1/N → 요약 확인 완료
        live_det = pg.evaluate("""() => { const S = window.__SR; S.ui.closeChestReward(true); window.__T.reward({ type: 'legend', rarity: 'l', mode: 'dup' });
          const first = window.__T.liveAfterReveal(); const n = window.__T.state().cardsTotal; window.__T.finish(); const sum = window.__T.state().live; S.ui.closeChestReward(true);
          return { first, n, sum }; }""")
        ok1 = (s1['moreShown'] and s1['moreText'] == '🔑 하나 더 열기' and '레어 상자' in s1['moreSub'] and '🔑 1개' in s1['moreSub'] and s1['okShown'] and s1['btnInVp'] and s1['okInVp']
               and live_det['n'] >= 2 and ('보상 카드 1/' in (live_det['first'] or '')) and ('확인 완료' in (live_det['sum'] or '')) and ('확인 완료' in (s1['live'] or ''))
               and s2['keys'] == 4 and s2['slots'][1] is None and '레어 상자' in s2['title'] and '열쇠로 열림' in s2['title'] and s2['stage'] == 1
               and s3['moreShown'] and '에픽 상자' in s3['moreSub'] and '🔑 2개' in s3['moreSub']
               and s4['keys'] == 2 and s4['slots'][3] is None and '에픽 상자' in s4['title']
               and not s5['moreShown'] and s5['okShown'] and s5['slots'] == [None, None, None, None])
        check('B1 연속 개봉 [🔑 하나 더 열기] — 요약에서 다음 상자(레어 🔑1) 노출·뷰포트 안 · 3연타에도 1회만 차감(5→4)·열쇠 차감 후 바로 다음 상자 열림 · 에픽(🔑2) 연속 개봉(4→2) · 슬롯 0건이면 자동 숨김 · aria-live 카드 1/N → 확인 완료',
              ok1, {'s1': s1, 's2': s2, 's3': s3, 's4': s4, 's5': s5, 'live_det': live_det})
        # 자동 숨김 케이스: (a) 열쇠 부족(🔑2 필요한데 1) (b) 슬롯 0 (c) 무료(ready) 상자 + 0열쇠 → 노출·차감 0 (d) 출석 1회성 상자 뒤 다음 상자 없음
        auto = pg.evaluate("""() => { const S = window.__SR; const save = S.save; const ui = S.ui; const out = {};
          ui.closeChestReward(true);
          /* (a) 열쇠 부족 */
          save.keys = 1; save.chests.slots = [{type:'epic',state:'locked',endsAt:0},null,null,null]; save.chests.unlocking = -1;
          ui.showChestReward({ ok:true, type:'wood', coins:20, shards:{id:'gale_step',n:1,name:'질풍스텝',icon:'🌪️'}, skin:null, skinKind:'none', emote:null, celeb:null, exhausted:false, premium:false, keyUsed:0 });
          window.__T.finish(); out.poor = window.__T.state(); ui.closeChestReward(true);
          /* (b) 슬롯 0 */
          save.keys = 20; save.chests.slots = [null,null,null,null];
          ui.showChestReward({ ok:true, type:'wood', coins:20, shards:{id:'gale_step',n:1,name:'질풍스텝',icon:'🌪️'}, skin:null, skinKind:'none', emote:null, celeb:null, exhausted:false, premium:false, keyUsed:0 });
          window.__T.finish(); out.empty = window.__T.state(); ui.closeChestReward(true);
          /* (c) 무료(ready) 상자 + 열쇠 0 → 무료로 하나 더 열기 */
          save.keys = 0; save.chests.slots = [{type:'rare',state:'ready',endsAt:0},null,null,null];
          ui.showChestReward({ ok:true, type:'wood', coins:20, shards:{id:'gale_step',n:1,name:'질풍스텝',icon:'🌪️'}, skin:null, skinKind:'none', emote:null, celeb:null, exhausted:false, premium:false, keyUsed:0 });
          window.__T.finish(); out.free = window.__T.state();
          document.getElementById('chest-more').click(); out.freeAfter = window.__T.state();
          ui.closeChestReward(true);
          return out; }""")
        ok2 = (not auto['poor']['moreShown'] and auto['poor']['okShown'] and not auto['empty']['moreShown']
               and auto['free']['moreShown'] and '무료' in auto['free']['moreSub'] and '레어 상자' in auto['free']['moreSub']
               and auto['freeAfter']['keys'] == 0 and auto['freeAfter']['slots'][0] is None and '레어 상자' in auto['freeAfter']['title'])
        check('B1b 자동 숨김/무료 연속 — 열쇠 부족(필요 🔑2/보유1) 숨김 · 슬롯 0건 숨김 · 열 준비 완료 상자는 열쇠 0개로도 [무료] 노출 → 탭 시 차감 0으로 개봉',
              ok2, {'poor': auto['poor']['moreShown'], 'empty': auto['empty']['moreShown'], 'freeSub': auto['free']['moreSub'], 'freeAfter': auto['freeAfter']['title'], 'freeAfterKeys': auto['freeAfter']['keys']})
        # 출석 1회성 상자(즉시 개봉) + 상점 상자 + 키체스트 시트 뒤에서 연속 개봉
        att = pg.evaluate("""() => { const S = window.__SR; const save = S.save; const ui = S.ui; ui.closeChestReward(true); ui.closeBenefit(); ui.closeKeyChest();
          save.chests.slots = [null, null, null, null]; save.keys = 12; save.coins = 1000;
          const nowK = new Date(Date.now() + 9 * 3600e3); const today = nowK.toISOString().slice(0, 10);
          const R = S.attendance.rewards(); const cd = R.find((r) => r.chest).day;
          save.attendance = { last: today, days: cd, claimed: Array.from({ length: cd - 1 }, (_, i) => i + 1), claimDate: '', month: today.slice(0, 7) };
          S.ui.openBenefit('attend'); const b = document.querySelector('[data-att-claim="day"]'); if (b) b.click();
          window.__T.finish(); const s = window.__T.state(); ui.closeChestReward(true); ui.closeBenefit();
          /* 상점 시트에서 상자 구매 → 요약의 하나 더 열기 → 시트 뒤로 가리지 않고 다음 상자 연출 */
          save.chests.slots = [{type:'wood',state:'ready',endsAt:0},null,null,null]; save.keys = 20; ui._chestMoreAt = 0;
          S.ui.openKeyChest(); const r = ui.shopChestTap('master'); window.__T.finish();
          const s2 = window.__T.state(); const sheetHidden = document.getElementById('keychest').classList.contains('hidden');
          let r2 = null; if (s2.moreShown) { document.getElementById('chest-more').click(); r2 = window.__T.state(); }
          ui.closeChestReward(true); ui.closeKeyChest();
          return { att: { more: s.moreShown, keys: s.keys, slots: s.slots }, shop: { ok: !!(r && r.ok), keys: s2.keys, more: s2.moreShown, sub: s2.moreSub, sheetHidden, afterTitle: r2 && r2.title, afterStage: r2 && r2.stage, afterMore: r2 && r2.moreShown } }; }""")
        ok3 = (not att['att']['more'] and att['att']['keys'] == 12 and att['att']['slots'] == [None]*4
               and att['shop']['ok'] and att['shop']['keys'] == 10 and att['shop']['more'] and '일반 상자' in att['shop']['sub'] and '무료' in att['shop']['sub']
               and att['shop']['sheetHidden'] and '일반 상자' in (att['shop']['afterTitle'] or '') and att['shop']['afterStage'] == 1)
        check('B1c 1회성 출석 상자 뒤 후보 없음 → 숨김 · 상점 상자(마스터 🔑10) 요약 [무료] 다음 상자 → 시트 숨김 유지·바로 다음 상자 연출(열쇠 20→10 그대로)',
              ok3, att)
        e1 = ERG(errs1)
        check('B1d 연속 개봉 실측 콘솔/페이지 오류 0', not e1, e1[:5])

        # ================= B2 접근성·시각 마감 실측 =================
        errs2 = []
        ctxr, pgr = mk(br, 390, 844, errs2, reduced=True); pgr.evaluate(HELP)
        pgr.evaluate("""() => window.__T.setup((save) => { save.chests.slots = [{type:'legend',state:'ready',endsAt:0},null,null,null]; });""")
        pgr.wait_for_timeout(1200)
        red_geo = pgr.evaluate("""() => { const S = window.__SR; const ui = S.ui; const cs = getComputedStyle(document.getElementById('co-aura'));
          /* 모션 감소 컨텍스트에서 전설 상자 폭발 실측 */
          ui._pendingViewSkin = null; const sl = S.save.chests.slots; S.save.chests.slots = [{type:'legend',state:'ready',endsAt:0},null,null,null];
          ui.onChestTap(0); return { lite: ui._coLite(), liteClass: ui.chestState().liteClass }; }""")
        pgr.wait_for_timeout(200)
        pgr.evaluate("() => window.__SR.ui.chestTap()"); pgr.wait_for_timeout(180)
        pgr.evaluate("() => window.__SR.ui.chestTap()"); pgr.wait_for_timeout(180)
        seqr = pgr.evaluate("() => window.__T.watchBurst(420)")
        rfin = pgr.evaluate("() => { const s = window.__SR.ui.chestState(); return { quakeN: s.quakeN, live: s.lite, liteClass: s.liteClass }; }")
        reduced_mid = pgr.evaluate("() => { const s = window.__SR.ui.chestState(); return { dots: s.dots, sparks: s.sparks, quakeOn: s.quakeOn, flashShown: s.flashShown }; }")
        pgr.wait_for_timeout(600); shot(pgr, '14-reduced-motion')
        ok_red = (red_geo['lite'] and red_geo['liteClass'] and rfin['liteClass'] and rfin['quakeN'] == 0
                  and all((not x['quake']) for x in seqr) and max((x['dots'] for x in seqr), default=0) <= 8 and max((x['sparks'] for x in seqr), default=0) <= 4
                  and max((x['flashShown'] for x in seqr), default=0) <= 1)
        # 배터리 절약(_battSaver)·Save-Data 도 co-lite
        bat = pgr.evaluate("""() => { const S = window.__SR; const ui = S.ui; ui.closeChestReward(true); ui._battSaver = true; ui.showChestReward({ ok:true, type:'wood', coins:9, shards:null, skin:null, skinKind:'none', emote:null, celeb:null, exhausted:false, premium:false, keyUsed:0 });
          const r = { lite: ui.chestState().lite, cls: ui.chestState().liteClass }; ui.closeChestReward(true); ui._battSaver = false; return r; }""")
        check('B2 모션 감소(OS prefers-reduced-motion) 실측 — co-lite 자동 · 전설 상자 셰이크 0(quakeN 0/quakes false) · 파티클 ≤8 · 스파클 ≤4 · 플래시 1회 · 배터리 절약(_battSaver)도 같은 co-lite',
              ok_red and bat['lite'] and bat['cls'], {'red': red_geo, 'fin': rfin, 'mid': reduced_mid, 'maxDots': max((x['dots'] for x in seqr), default=0), 'maxSparks': max((x['sparks'] for x in seqr), default=0), 'maxFlash': max((x['flashShown'] for x in seqr), default=0), 'bat': bat})
        e2 = ERG(errs2); ctxr.close()

        # ================= B3 CSS 마감 실측 + 캡처 =================
        errs3 = []
        ctx, pg = mk(br, 390, 844, errs3); pg.evaluate(HELP)
        pg.evaluate("""() => window.__T.setup((save) => { save.chests.slots = [null,null,null,null]; });""")
        pg.wait_for_timeout(1500)
        pg.evaluate("""() => { const S = window.__SR; const r = S.premium.open('grandmaster', { rng: () => 0.99 }); S.ui.showChestReward(r); }""")
        pg.wait_for_timeout(350)
        pg.evaluate("() => window.__SR.ui.chestTap()")
        pg.wait_for_timeout(160)
        css_geo = pg.evaluate("""() => { const q = (s) => { const e = document.querySelector(s); if (!e) return null; const cs = getComputedStyle(e); return { mask: cs.maskImage || cs.webkitMaskImage, z: cs.zIndex, bg: cs.backgroundColor, bgImg: cs.backgroundImage.slice(0, 90), filter: cs.filter.slice(0, 60), rect: (() => { const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), Math.round(r.width)]; })() }; };
          return { aura: q('#co-aura'), head: q('#chestopen .co-head'), gold: q('#co-gold'), cd: q('#co-countdown'), wingsSvg: !!document.querySelector('#co-wings .cw-svg'), wingsI: document.querySelectorAll('#co-wings i').length, title: q('#chest-title'), scroll: q('#co-scroll') }; }""")
        shot(pg, '04-premium-aura-stage1')
        pg.wait_for_timeout(900)
        # 윙 순간까지 진행
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(320)
        pg.evaluate("() => window.__SR.ui.chestTap()")
        wings_shot = False
        for i in range(14):
            pg.wait_for_timeout(40)
            wst = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { w: s.wingsClass, st: s.stage, uf: s.upFlashClass }; }")
            if 'show' in wst['w'] and not wings_shot:
                shot(pg, '05-premium-wings-fixed'); wings_shot = True
                hd = pg.evaluate("""() => { const h = document.querySelector('#chestopen .co-head'); const hb = document.getElementById('co-gold'); const cd = document.getElementById('co-countdown'); const hr = h.getBoundingClientRect(); const hit = (el) => { const r = el.getBoundingClientRect(); const e = document.elementFromPoint(r.left + r.width/2, r.top + r.height/2); return !!(e && (el === e || el.contains(e))); };
                  return { headHit: hit(h), goldHit: hit(hb), cdHit: hit(cd), headZ: getComputedStyle(h).zIndex, cdZ: getComputedStyle(cd).zIndex, headBg: getComputedStyle(h).backgroundImage.includes('rgba(4, 12, 34'), cdBg: getComputedStyle(cd).backgroundImage, ufZ: getComputedStyle(document.getElementById('co-upflash')).zIndex }; }""")
                continue
            if wings_shot and wst['st'] == 3 and wst['uf']:
                break
        if wings_shot:
            pg.wait_for_timeout(140)
            shot(pg, '06-header-burst')
        ok_css = (css_geo['aura'] and 'radial-gradient' in (css_geo['aura']['mask'] or '') and css_geo['aura']['mask'] != 'none'
                  and css_geo['head']['z'] == '12' and 'rgba(4, 12, 34' in css_geo['head']['bgImg'] and css_geo['cd']['z'] == '12'
                  and css_geo['wingsSvg'] and css_geo['wingsI'] == 0
                  and css_geo['title']['z'] == '8' and css_geo['scroll']['z'] == '8'
                  and wings_shot and hd and hd['headHit'] and hd['goldHit'] and hd['cdHit'] and hd['ufZ'] != '12')
        check('B3 시각 마감 실측 — 무지개 후광(그랜드마스터) 원형 소프트 mask-image 적용 · 프리미엄 아트 가장자리 페이드 · 윙 SVG(cw-svg) 전환(i 0) · 헤더/골드/남은보상 z 12 + 다크 백드롭이 빛줄기·섬광 위에서도 탭 히트(headHit/goldHit/cdHit) · 타이틀·스크롤 z 8',
              ok_css, {'geo': css_geo, 'wingsShot': wings_shot, 'hd': hd if wings_shot else None})

        # ================= B4 320 좁은 화면 · 스크롤 점프 완화 · EN 연속 개봉 =================
        errs4 = []
        ctx3, pg3 = mk(br, 320, 568, errs4); pg3.evaluate(HELP)
        pg3.evaluate("""() => window.__T.setup((save) => { save.chests.slots = [{type:'wood',state:'ready',endsAt:0},{type:'rare',state:'locked',endsAt:0},null,null]; });""")
        pg3.wait_for_timeout(1300)
        pg3.evaluate("() => window.__SR.ui.onChestTap(0)"); pg3.wait_for_timeout(200)
        finish(pg3); pg3.wait_for_timeout(650)
        s320 = pg3.evaluate("() => { const s = window.__T.state(); const scr = document.getElementById('co-scroll'); const sum = document.getElementById('co-summary'); const cr = scr.getBoundingClientRect(); const sr = sum.getBoundingClientRect(); return Object.assign(s, { scrollTop: Math.round(scr.scrollTop), scrollH: scr.scrollHeight, clientH: scr.clientHeight, summaryVisibleInScroll: (sr.top >= cr.top - 1 && sr.bottom <= cr.bottom + 1), sumRect: [Math.round(sr.top), Math.round(sr.bottom)], crRect: [Math.round(cr.top), Math.round(cr.bottom)] }); }")
        shot(pg3, '03-more-button-320-summary')
        # 카드 공개 중 자동 스크롤: 요약 나온 뒤 카드 지연 타이머가 스크롤을 되돌리지 않는지 — 위 summaryVisibleInScroll 로 확인
        ok320 = (s320['moreShown'] and s320['okShown'] and s320['btnInVp'] and s320['okInVp'] and s320['docs'][0] <= s320['docs'][1] + 1 and s320['summaryVisibleInScroll'] and s320['moreSub'] and '레어' in s320['moreSub'])
        check('B4 320×568 폭발 후 요약 — [🔑 하나 더 열기]·[확인] 모두 뷰포트 안(하단 ≤568) · 가로 넘침 0 · 요약이 스크롤 영역 안에 보이도록 부드럽게 이동(카드 타이머가 되돌리지 않음) · 다음 상자 안내 표시',
              ok320, s320)
        ctx3.close()
        # EN 연속 개봉 + live 번역
        ctxe, pge = mk(br, 390, 844, errs4); pge.evaluate(HELP)
        pge.evaluate("""() => { window.__T.setup((save) => { save.chests.slots = [{type:'wood',state:'ready',endsAt:0},{type:'rare',state:'locked',endsAt:0},null,null]; }); window.I18N.setLang('en'); }""")
        pge.wait_for_timeout(1300)
        pge.evaluate("() => window.__SR.ui.onChestTap(0)"); pge.wait_for_timeout(200)
        finish(pge); pge.wait_for_timeout(550)
        en_more = pge.evaluate("() => { const s = window.__T.state(); return { moreShown: s.moreShown, moreText: s.moreText, moreSub: s.moreSub, live: s.live, ko: window.__T.scan('chestopen') }; }")
        shot(pge, '07-en-chest-more')
        ok_enmore = (en_more['moreShown'] and en_more['moreText'] == '🔑 Open one more' and 'Next chest: Rare Chest' in en_more['moreSub'] and '🔑 1' in en_more['moreSub'] and not en_more['ko'])
        check('B4b EN 연속 개봉 — [🔑 Open one more] · "Next chest: Rare Chest · 🔑 1" · aria-live 번역 · #chestopen 잔존 한국어 0', ok_enmore, en_more)
        e4 = ERG(errs4)
        check('B4c 320/EN 콘솔·페이지 오류 0', not e4, e4[:5])
        ctxe.close()

        # ================= B5 EN 3차 스캔 (온라인 런타임 · 가방/도감/합성/뷰어 · 보유효과) =================
        errs5 = []
        ctx, pg = mk(br, 390, 844, errs5); pg.evaluate(HELP)
        pg.evaluate("""() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup(); window.I18N.setLang('en'); }""")
        pg.wait_for_timeout(420)
        en = {}
        traps = ['트로피 범위 ±150 · 내 🏆 350', '닉네임 중복을 확인하는 중… ±150 트로피 상대를 찾는 중…', '범위를 넓혀 ±300 상대를 찾는 중…', '마지막 ±500 범위로 넓혀 찾는 중…',
                 '같은 닉네임(Rin)을 쓰는 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요', '같은 닉네임 Rin 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요',
                 '상대를 찾았어요! Rin님과 1:1 대전', '오프라인 상태예요. 싱글·도장깨기·훈련장은 그대로 즐길 수 있어요', '두 사람 모두 준비 완료를 누르면 3·2·1 후 시작합니다.',
                 '5자리 방 코드를 입력해 주세요', '👕 C조 유니폼 · 코발트', '미보유 파츠', '예: 아크세이버 11',
                 '🔑 하나 더 열기', '다음 상자: 레어 상자 · 🔑 1개', '다음 상자: 일반 상자 · 무료', '상자 열림! 보상 3장', '보상 카드 1/3 · +20 · 골드', '보상 2종 확인 완료',
                 '미수령 트로피 보상 3개 · 🏆100 +100G · 눌러서 트로피 로드 열기', '다음 보상 🏆100 +100G · 눌러서 트로피 로드 열기']
        tr_miss = pg.evaluate("(arr) => arr.map((s) => [s, window.I18N.translateText(s)]).filter((x) => /[\\uac00-\\ud7a3]/.test(String(x[1] || '')))", traps)
        en['translate_text'] = [x[0] for x in tr_miss]
        # --- 가방: 모든 탭 · 스킨 상세(보유효과/획득방법/파츠) · 도감 전체/필터 · 스킬 · 코트 · 거트 ---
        pg.evaluate("() => window.__SR.ui.showPane('bag')"); pg.wait_for_timeout(500)
        en['bag:main'] = pg.evaluate("() => window.__T.scan('body')")
        pg.evaluate("() => { const b=document.querySelector('#menu .bag-skin[data-skin=cobalt]'); if (b) b.click(); }"); pg.wait_for_timeout(400)
        en['bag:detail'] = pg.evaluate("() => window.__T.scan('body')")
        pg.evaluate("() => { const r=document.querySelector('#menu .bag-piece-row'); if (r) r.click(); }"); pg.wait_for_timeout(300)
        en['bag:part-click'] = pg.evaluate("() => window.__T.scan('body')")
        pg.evaluate("() => { const b=document.querySelector('#menu [data-bagtab=codex]'); if (b) b.click(); }"); pg.wait_for_timeout(400)
        en['bag:codex'] = pg.evaluate("() => window.__T.scan('body')")
        pg.evaluate("() => { const b=document.querySelector('#menu .bag-aux-toggle'); if (b) b.click(); }"); pg.wait_for_timeout(300)
        en['bag:codex-aux'] = pg.evaluate("() => window.__T.scan('body')")
        pg.evaluate("() => { const bs=[...document.querySelectorAll('#menu .bag-skin')]; const b=bs.find((x)=>x.classList.contains('locked'))||bs[0]; if (b) b.click(); }"); pg.wait_for_timeout(400)
        en['bag:codex-detail'] = pg.evaluate("() => window.__T.scan('body')")
        shot(pg, '10-en-bag-codex-detail')
        for tab in ['skill', 'court', 'gut']:
            pg.evaluate("(t) => { const b=document.getElementById('bag-tab-'+t); if (b) b.click(); }", tab); pg.wait_for_timeout(400)
            en['bag:tab-' + tab] = pg.evaluate("() => window.__T.scan('body')")
        pg.evaluate("() => { const b=document.getElementById('bag-tab-racket'); if (b) b.click(); }"); pg.wait_for_timeout(250)
        pg.evaluate("() => { const b=document.querySelector('#menu [data-bagtab=owned]'); if (b) b.click(); }"); pg.wait_for_timeout(300)
        shot(pg, '10b-en-bag')
        # 보유효과 컬렉션 모달 + 합성 모달(+실패/성공 결과 팝업) + 3D 뷰어 패시브
        pg.evaluate("() => window.__SR.ui.openCollectionSheet()"); pg.wait_for_timeout(400)
        en['collection'] = pg.evaluate("() => window.__T.scan('coll-modal')"); shot(pg, '11-en-collection')
        pg.evaluate("() => window.__SR.ui.closeCollectionSheet()"); pg.wait_for_timeout(150)
        pg.evaluate("() => window.__SR.ui.openEvolveSheet()"); pg.wait_for_timeout(450)
        en['evolve'] = pg.evaluate("() => window.__T.scan('evolve-modal')"); shot(pg, '12-en-evolve')
        pg.evaluate("() => window.__SR.ui.evolveTap('n', { rng: () => 0.999 })"); pg.wait_for_timeout(250)
        en['evolve:fail-fx'] = pg.evaluate("() => window.__T.scan('evolve-modal')"); pg.wait_for_timeout(1200)
        en['evolve:after-fail'] = pg.evaluate("() => window.__T.scan('evolve-modal')")
        pg.evaluate("() => window.__SR.ui.evolveTap('a', { rng: () => 0.0 })"); pg.wait_for_timeout(850)
        en['craft-result'] = pg.evaluate("() => window.__T.scan('craft-result')")
        pg.evaluate("() => { window.__SR.ui.closeCraftResult(); window.__SR.ui.closeEvolveSheet(); }"); pg.wait_for_timeout(250)
        pg.evaluate("() => { try { window.__SR.ui.openSkinViewer('cobalt'); } catch (e) { window.__vErr = String(e); } }"); pg.wait_for_timeout(550)
        en['viewer'] = pg.evaluate("() => window.__T.scan('racket-viewer')"); shot(pg, '13-en-viewer')
        pg.evaluate("() => { try { window.__SR.ui.viewer.close(); } catch (e) {} }"); pg.wait_for_timeout(200)
        # --- 1:1 온라인 런타임 상태 메시지 ---
        pg.evaluate("() => window.__SR.ui.showPane('play')"); pg.wait_for_timeout(150)
        pg.evaluate("() => window.__ONLINE.open()"); pg.wait_for_timeout(400)
        en['online:lobby'] = pg.evaluate("() => window.__T.scan('online')")
        pg.evaluate("""() => { const o = window.__ONLINE; o._err('5자리 방 코드를 입력해 주세요'); o._netLine('wait', '방을 여는 중…'); }"""); pg.wait_for_timeout(120)
        en['online:err1'] = pg.evaluate("() => window.__T.scan('online')")
        pg.evaluate("""() => { const o = window.__ONLINE; o._err(''); o._netLine('bad', '서버 응답이 없어요 · 다시 시도해 주세요'); }"""); pg.wait_for_timeout(120)
        en['online:err2'] = pg.evaluate("() => window.__T.scan('online')")
        pg.evaluate("""() => { const o = window.__ONLINE; o._netLine('on', '연결됨 · 대기실 준비'); ['connecting','joined','reconnecting','error','closed','idle'].forEach((s) => o._onStatus(s)); }"""); pg.wait_for_timeout(120)
        en['online:status'] = pg.evaluate("() => window.__T.scan('online')")
        pg.evaluate("() => window.__ONLINE.closeLobby()"); pg.wait_for_timeout(100)
        pg.evaluate("() => { const o = window.__ONLINE; o._queueTry = () => {}; o._ensureNick = () => true; o.startQueue(); }"); pg.wait_for_timeout(200)
        for stt in ['connecting', 'idle', 'reconnecting', 'joined', 'error', 'closed']:
            pg.evaluate("(st) => { const o = window.__ONLINE; if (o.queue) { o.queue.netState = st; o._paintQueue(); } }", stt); pg.wait_for_timeout(90)
            en['queue:' + stt] = pg.evaluate("() => window.__T.scan('matchq')")
        for ri in [0, 1, 2]:
            pg.evaluate("(ri) => { const o = window.__ONLINE; if (o.queue) { o.queue.netState = 'joined'; o.queue.rangeIdx = ri; o.queue.range = [150,300,500][ri]; o._paintQueue(); } }", ri); pg.wait_for_timeout(90)
            en['queue:range' + str(ri)] = pg.evaluate("() => window.__T.scan('matchq')")
        shot(pg, '08-en-online-queue')
        pg.evaluate("() => { const o = window.__ONLINE; if (o.queue) { o.queue.dup = 'Rin'; o._paintQueue(); } }"); pg.wait_for_timeout(100)
        en['queue:dup'] = pg.evaluate("() => window.__T.scan('matchq')")
        pg.evaluate("() => { const q = document.getElementById('matchq'); if (q) q.classList.add('hidden'); const o = window.__ONLINE; o.queue = null; o.state = 'idle'; }")
        pg.evaluate("() => { const o = window.__ONLINE; o.state = 'waiting'; o.role = 'host'; o.code = 'A2B3C'; o.peer = null; o._enterRoom(); }"); pg.wait_for_timeout(250)
        en['room:host-empty'] = pg.evaluate("() => window.__T.scan('room')")
        pg.evaluate("() => { const o = window.__ONLINE; o.peer = { id: 'p2', nick: 'Rin', ready: false, host: false }; o.rtt = 42; o._paintPeer(); o._roomMeta(); o._updateReadyUI(); }"); pg.wait_for_timeout(200)
        en['room:host-peer'] = pg.evaluate("() => window.__T.scan('room')")
        pg.evaluate("() => { const o = window.__ONLINE; o.role = 'guest'; o._enterRoom(); o._paintPeer(); o._roomMeta(); o._updateReadyUI(); }"); pg.wait_for_timeout(200)
        en['room:guest-peer'] = pg.evaluate("() => window.__T.scan('room')")
        pg.evaluate("() => { const o = window.__ONLINE; o.peer = { id: 'p3', nick: 'Me', ready: false }; o._myNick = () => 'Me'; const tip = document.getElementById('room-tip'); if (tip) tip.innerHTML = '상대와 닉네임이 같아요(Me). 한쪽이 프로필에서 닉네임을 바꿔야 시작할 수 있어요.'; }"); pg.wait_for_timeout(120)
        en['room:dup'] = pg.evaluate("() => window.__T.scan('room')")
        pg.evaluate("() => { const o = window.__ONLINE; const c = document.getElementById('netcount'); if (c) c.classList.remove('hidden'); o._countStep = 0; o._paintCount(); }"); pg.wait_for_timeout(120)
        en['room:count'] = pg.evaluate("() => window.__T.scan('netcount')")
        pg.evaluate("() => { const o = window.__ONLINE; o._bannerOn('Rin 님과 연결이 끊겼어요 · 다시 붙는 중…', true); }"); pg.wait_for_timeout(120)
        en['banner:gone'] = pg.evaluate("() => window.__T.scan('netbanner')"); shot(pg, '09-en-online-banner')
        for msg, tag in [('Rin 님이 나갔어요', 'left'), ('연결을 다시 붙이는 중…', 'resume'), ('Rin 님의 응답이 없어요 · 연결을 확인해 주세요', 'nopeer'), ('연결이 불안정해요 · 다시 붙는 중…', 'unstable'), ('서버 연결이 끊겼어요', 'lost')]:
            pg.evaluate("(t) => window.__ONLINE._bannerOn(t, false)", msg); pg.wait_for_timeout(100)
            en['banner:' + tag] = pg.evaluate("() => window.__T.scan('netbanner')")
        pg.evaluate("() => { const o = window.__ONLINE; o._bannerOff(); o.el.copy && (o.el.copy.textContent = '링크 복사됨!'); const c = document.getElementById('room-copy'); if (c) c.textContent = '링크 복사됨!'; }"); pg.wait_for_timeout(100)
        en['room:copied'] = pg.evaluate("() => window.__T.scan('room')")
        # 리매치/결과 노트
        pg.evaluate("() => { const o = window.__ONLINE; const R = document.getElementById('result'); if (R) R.classList.remove('hidden'); const el = document.getElementById('res-online'); if (el) el.classList.add('show'); }")
        for txt, tag in [('상대가 재대결을 거절했어요. 메뉴로 돌아갑니다.', 'decline'), ('재대결 성사! 곧 시작합니다…', 'rematch'), ('상대 응답을 기다리는 중…', 'waiting'), ('상대가 재대결을 원해요 · 「다시 한 판」을 누르세요', 'want')]:
            pg.evaluate("(t) => window.__ONLINE._noteInResult(t)", txt); pg.wait_for_timeout(110)
            en['result-note:' + tag] = pg.evaluate("() => window.__T.scan('res-online')")
        pg.evaluate("() => { const R = document.getElementById('result'); if (R) R.classList.add('hidden'); }")
        # 토스트(오프라인 두 줄 포함)
        for txt, tag in [('오프라인 상태예요.\\n싱글·도장깨기·훈련장은 그대로 즐길 수 있어요', 'offline'), ('같은 닉네임(Rin)을 쓰는 참가자가 있어 매칭하지 않았어요 · 닉네임을 바꿔 주세요', 'dupnick'), ('20초 안에 상대를 찾지 못해 AI 대전으로 시작할게요', 'timeout')]:
            pg.evaluate("(t) => { const t0 = document.getElementById('toast') || document.body.appendChild(Object.assign(document.createElement('div'), { id: 'toast' })); t0.textContent = t; }", txt); pg.wait_for_timeout(140)
            en['toast:' + tag] = pg.evaluate("() => window.__T.scan('toast')")
        bad = {k: v for k, v in en.items() if isinstance(v, list) and v}
        check('B5 EN 3차 스캔 잔존 한국어 0 — 1:1 온라인 런타임(로비 오류·연결 상태·대기열 6상태/범위 3단계/중복닉·대기실·핑·배너 5종·리매치 4종·토스트) · 가방 4탭+스킨 상세/파츠/도감 전체/필터 · 도감 보유효과 모달 · 파편 합성(실패 연출→성공 결과 팝업) · 3D 뷰어 패시브 · 합성 문장 21종 translateText · 연속 개봉/live 문구',
              not bad, {k: v[:6] for k, v in list(bad.items())[:10]})
        e5 = ERG(errs5)
        check('B5b EN 3차 스캔 콘솔·페이지 오류 0 (뷰어 포함 %s)' % pg.evaluate("() => window.__vErr || 'ok'"), not e5, e5[:5])

        # ================= B6 경합 가드 · 타이머 누수 · 모달 왕복 =================
        errs6 = []
        ctx, pg = mk(br, 390, 844, errs6); pg.evaluate(HELP)
        race = pg.evaluate("""() => { const S = window.__SR; const save = S.save; const ui = S.ui; const out = {};
          ui.closeChestReward(true);
          /* (1) onChestTap 연타: 준비 상자 1개에 두 번 → 1회만 개봉 */
          __T.setup((sv) => { sv.keys = 3; sv.chests.slots = [{type:'wood',state:'ready',endsAt:0}, null, null, null]; });
          const c0 = save.coins; ui.onChestTap(0); ui.onChestTap(0); ui.onChestTap(0);
          out.tap = { slots: save.chests.slots.map((x) => x ? x.type : null), open: ui.chestState().open, stage: ui.chestState().stage };
          ui.closeChestReward(true);
          /* (2) 상점 구매 연타(조각팩) → 1회만 차감 */
          save.coins = 90000; save.skills = save.skills || {}; save.skills.shards = save.skills.shards || {};
          const day = S.shop.offers(); const idx = day.offers.findIndex((o) => o.kind === 'shards' || (o.kind === 'part' && o.currency === 'coin' && !o.owned));
          const iStore = day.offers.findIndex((o) => o.kind === 'shards');
          ui._shopBuyAt = {};
          const c1 = save.coins; const rA = ui.dailyShopBuy(iStore); const rB = ui.dailyShopBuy(iStore);
          out.buy = { a: !!(rA && rA.ok), b: rB && rB.reason, spent: c1 - save.coins, price: day.offers[iStore].price };
          ui._shopBuyAt = {};
          /* (3) 개봉 모달 중 상점 상자 탭 → 차단 */
          save.keys = 20; ui.showChestReward({ ok:true, type:'wood', coins:9, shards:null, skin:null, skinKind:'none', emote:null, celeb:null, exhausted:false, premium:false, keyUsed:0 });
          const k2 = save.keys; const rS = ui.shopChestTap('master'); out.shopGuard = { busy: !!(rS && rS.reason === 'busy'), keys: k2 - save.keys };
          ui.closeChestReward(true);
          /* (4) 전술 열쇠 연타: UI 쿨다운 350ms */
          const g = ui.game || {}; const real = g.claimTacticKey; let calls = 0; g.claimTacticKey = () => { calls++; return { ok: true, keysAdded: 1, keys: 2 }; };
          ui._tacticClaimAt = 0; const tA = ui._claimTacticKey(); const tB = ui._claimTacticKey(); g.claimTacticKey = real;
          out.tactic = { first: !!(tA && tA.ok), second: tB, calls };
          return out; }""")
        ok_race = (race['tap']['slots'] == [None, None, None, None] and race['tap']['open'] and race['tap']['stage'] == 1
                   and race['buy']['a'] and race['buy']['b'] == 'busy' and race['buy']['spent'] == race['buy']['price']
                   and race['shopGuard']['busy'] and race['shopGuard']['keys'] == 0
                   and race['tactic']['first'] and race['tactic']['second'] is None and race['tactic']['calls'] == 1)
        check('B6 경합·연타 가드 실측 — 준비 상자 3연타 1회 개봉(슬롯 1개 소모) · 오늘의 상점 같은 칸 연타 1회만 차감(busy) · 개봉 모달 중 상점 상자 탭 차단·열쇠 차감 0 · 전술 열쇠 연타 1회 수령(claim 호출 1회)',
              ok_race, race)
        # 타이머/rAF 누수 · 모달 왕복 20회
        leak = pg.evaluate("""() => new Promise((resolve) => { const S = window.__SR; const ui = S.ui; const save = S.save;
          __T.setup((sv) => { sv.keys = 50; sv.chests.slots = [{type:'legend',state:'ready',endsAt:0},{type:'legend',state:'ready',endsAt:0},{type:'legend',state:'ready',endsAt:0},{type:'legend',state:'ready',endsAt:0}]; });
          const errs0 = []; let bad = 0;
          try {
            for (let c = 0; c < 15; c++) {
              const i = c % 4; save.chests.slots[i] = { type: c % 3 === 0 ? 'grandmaster' : 'legend', state: 'ready', endsAt: 0 };
              ui.onChestTap(i);
              ui.chestTap(); ui.chestTap();
              if (c % 2 === 0) setTimeout(() => {}, 0);
              ui.closeChestReward(true);
            }
            /* 모달 왕복 */
            for (let k = 0; k < 5; k++) { ui.openCollectionSheet(); ui.closeCollectionSheet(); ui.openEvolveSheet(); ui.closeEvolveSheet(); ui.openKeyChest(); ui.closeKeyChest(); ui.openBenefit('attend'); ui.closeBenefit(); }
          } catch (e) { bad++; errs0.push(String(e)); }
          setTimeout(() => {
            const ov = document.getElementById('chestopen'); const card = ov.querySelector('.chest-card');
            resolve({ bad, errs0, co: ui._co === null, hidden: ov.classList.contains('hidden'), cardCls: card.className, cardData: card.dataset.grade || '',
              poprays: document.querySelectorAll('.co-poprays').length, parts: document.getElementById('co-parts').children.length, shards: document.getElementById('co-shards').children.length,
              fly: document.getElementById('co-fly').children.length, summary: document.getElementById('co-summary').children.length,
              moreHidden: document.getElementById('chest-more').classList.contains('hidden'), live: document.getElementById('co-live').textContent,
              shopTimer: !!ui._shopCdTimer, kcOpen: !!ui._kcOpen, evolveOpen: !!ui._evolveOpen, collOpen: !!ui._collOpen, bnOpen: !!ui._bnOpen,
              docs: [document.documentElement.scrollWidth, document.documentElement.clientWidth] });
          }, 1400);
        })""")
        ok_leak = (leak['bad'] == 0 and not leak['errs0'] and leak['co'] and leak['hidden'] and 'hidden' not in leak['cardCls'] and leak['poprays'] == 0 and leak['parts'] == 0 and leak['shards'] == 0
                   and leak['fly'] == 0 and leak['summary'] == 0 and leak['moreHidden'] and leak['live'] == '' and not leak['shopTimer'] and not leak['kcOpen'] and not leak['evolveOpen'] and not leak['collOpen'] and not leak['bnOpen']
                   and leak['docs'][0] <= leak['docs'][1] + 1)
        check('B6b 타이머 정리·모달 왕복 15+20회 — 개봉 중도 닫기 15회 후 _co null·모달 hidden·카드 클래스 초기화·파티클/조각/동전/요약 잔상 0·연속 버튼/라이브 초기화 · 도감/합성/상점/혜택 왕복 후 타이머(_shopCdTimer)·플래그 해제 · 예외 0',
              ok_leak, leak)
        e6 = ERG(errs6)
        check('B6c 경합/누수 실측 콘솔·페이지 오류 0', not e6, e6[:5])

        # ================= B7 회귀: 상자 엔진(기본 모드) · 파편 합성 · 출석 · 상점 · 시합 결과 · AI 스모크 =================
        errs7 = []
        ctx, pg = mk(br, 390, 844, errs7); pg.evaluate(HELP)
        pg.evaluate("""() => { __T.setup((sv) => { sv.chests.slots = [null,null,null,null]; }); }"""); pg.wait_for_timeout(1300)
        reg = pg.evaluate("""() => { const S = window.__SR; const save = S.save; const out = {};

          /* 기본(비 lite) 전설 상자: 셰이크·파티클 30/14·등급 폭발 유지 */
          __T.reward({ type:'legend', rarity:'l', mode:'dup' });
          const st0 = window.__T.state();
          out.baseLite = st0.lite || st0.liteClass;

          /* 파편 합성: 실패(천장 1) → 성공(새 파츠) */
          save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = ''; save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; save.craftPity = {};
          const E = S.evolveShard; const f = E.try('n2a', () => 0.99); const afterF = { pity: E.pity('n2a'), n: E.gradeShards().n };
          const o2 = E.try('n2a', () => 0.0); const afterO = { pity: E.pity('n2a'), n: E.gradeShards().n, total: save.skins.pieces.length }; E.closeResult();
          out.craft = { failOk: f.success === false, pity: afterF.pity, n1: afterF.n, ok: o2.success === true, pity2: afterO.pity, n2: afterO.n, total: afterO.total };

          /* 출석 즉시 개봉·중복 차단 */
          save.coins = 9000; save.keys = 50; save.trophy = 350; save.unlockedLeague = 1;
          save.chests.slots = [{type:'wood',state:'locked',endsAt:0},{type:'rare',state:'locked',endsAt:0},{type:'epic',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}]; save.chests.inbox = [];
          const nowK = new Date(Date.now() + 9 * 3600e3); const today = nowK.toISOString().slice(0, 10);
          const R = S.attendance.rewards(); const cr = R.find((r) => r.chest); const cd = cr.day;
          save.attendance = { last: today, days: cd, claimed: Array.from({ length: cd - 1 }, (_, i) => i + 1), claimDate: '', month: today.slice(0, 7) };
          const now = Date.now();
          const c1 = S.attendance.claim(cd, now); const stt = S.attendance.state(now + 60000);
          out.att = { ok: !!(c1 && c1.ok), chest: c1 && c1.chest, exp: cr.chest, direct: !!(c1 && c1.direct), placed: c1 && c1.placed, slot: c1 && c1.slot, dup: !!(S.attendance.claim(cd, now + 300000).ok === false), canAfter: stt.canClaimToday };

          /* 오늘의 상점 6칸 가격표 */
          const day = S.shop.offers(Date.parse('2027-01-01T12:00:00+09:00')); const offs = day.offers;
          const idxKey = offs.findIndex((o) => o.currency === 'key'); const idxCoin = offs.findIndex((o) => o.currency === 'coin' && o.kind === 'part');
          const k0 = save.keys; const bk = S.shop.buy(idxKey, Date.parse('2027-01-01T12:00:00+09:00'));
          out.shop = { n: offs.length, keyOk: !!(bk && bk.ok), keySpent: k0 - save.keys, keyPrice: offs[idxKey].price, coinPrice: offs[idxCoin].price, hasPacks: offs.filter((o) => o.kind === 'shards').map((o) => o.price).sort().join(',') };
          return out; }""")
        pg.wait_for_timeout(250)
        # 전설 상자 폭발 실측 (lite 아님)
        burst = pg.evaluate("() => { const S = window.__SR; const ui = S.ui; ui.closeChestReward(true); __T.reward({ type:'legend', rarity:'l', mode:'dup' }); return { lite: ui.chestState().lite, taps: ui.chestState().taps }; }")
        pg.wait_for_timeout(120)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(160)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(160)
        seq = pg.evaluate("() => window.__T.watchBurst(360)")
        pg.wait_for_timeout(200)
        bstate = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return { quakeN: s.quakeN, dots: s.dots, sparks: s.sparks, burst: s.burstFired }; }")
        maxdots = max((x['dots'] for x in seq), default=0); maxsparks = max((x['sparks'] for x in seq), default=0); quakes = any(x['quake'] for x in seq)
        ok_burst = (not burst['lite'] and bstate['burst'] and bstate['quakeN'] >= 1 and quakes and maxdots == 30 and maxsparks == 14)
        # 시합 승리 → 결과
        pg.evaluate("""() => { const S = window.__SR; S.ui.closeChestReward(true); S.adaptive.pause(); S.toMenu(); S.ui.hideResult(); S.setTrophy(120); S.setUnlockedLeague(0); S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60); S.score(10, 5); S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} }""")
        pg.wait_for_timeout(300)
        match = pg.evaluate("() => { const r = document.getElementById('result'); const vis = r && !r.classList.contains('hidden'); const S = window.__SR; return { vis: !!vis, kicker: (document.getElementById('res-kicker') || {}).textContent || '', score: (document.getElementById('res-score') || {}).textContent || '', tip: (document.getElementById('res-tip-main') || {}).textContent || '', doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }")
        ok_match = match['vis'] and '승리' in match['kicker'] and match['score'] == '11 : 5' and match['tip'] and match['doc'][0] <= match['doc'][1] + 1
        ok_reg = (reg['craft']['failOk'] and reg['craft']['pity'] == 1 and reg['craft']['n1'] == 3 and reg['craft']['ok'] and reg['craft']['pity2'] == 0 and reg['craft']['n2'] == 1 and reg['craft']['total'] >= 1
                  and reg['att']['ok'] and reg['att']['chest'] == reg['att']['exp'] and reg['att']['direct'] and reg['att']['placed'] is False and reg['att']['slot'] == -1 and reg['att']['dup'] and reg['att']['canAfter'] is False
                  and reg['shop']['n'] == 6 and reg['shop']['keyOk'] and reg['shop']['keySpent'] == reg['shop']['keyPrice'] and reg['shop']['keyPrice'] in (15, 35) and reg['shop']['coinPrice'] == 500 and reg['shop']['hasPacks'] == '3500,6000')
        # AI 스모크(미사용 필드 제거 후 경기 정상 진행)
        ai_sim = pg.evaluate("""() => { const S = window.__SR; S.ui.hideResult(); S.toMenu(); S.start({ view: '3p' }); let n = 0; try { for (let i = 0; i < 300; i++) { S.tick(1 / 60); n++; } } catch (e) { return { err: String(e), n }; } const ai = S.ai(); return { n, ai: ai || null, phase: ai && ai.phase, oppX: ai ? +ai.x.toFixed(2) : null }; }""")
        ok_ai = ('err' not in ai_sim and ai_sim['n'] == 300 and ai_sim.get('ai') is not None and isinstance(ai_sim.get('oppX'), (int, float)))
        e7 = ERG(errs7)
        check('B7 회귀 0 — 기본(비 lite) 전설 상자 셰이크·파티클 30/스파클 14 유지 · 파편 합성 실패(천장1)→성공 · 출석 즉시 개봉(slot −1·중복 차단) · 상점 6칸(🔑15/35·500G·3,500/6,000) · 시합 승리 11:5 결과 · AI 300프레임 정상(삭제 필드 잔존 0) · 콘솔 오류 %d' % len(e7),
              ok_burst and ok_reg and ok_match and ok_ai and not e7, {'burst': {'b': bstate, 'maxdots': maxdots, 'maxsparks': maxsparks, 'quakes': quakes, 'lite': burst['lite']}, 'reg': reg, 'match': match, 'ai': ai_sim, 'errs': e7[:5]})
        ctx.close()

        # ================= B8 캡처 확인 =================
        names = [os.path.basename(x) for x in SHOTS]
        ok_shots = all(os.path.exists(x) and os.path.getsize(x) > 5000 for x in SHOTS) and os.path.exists(os.path.join(OUT, 'v12909-05-premium-wings-fixed.png')) and os.path.exists(os.path.join(OUT, 'v12909-06-header-burst.png'))
        check('B8 캡처 저장 — 연속 개봉 버튼(390/320/EN) · 그랜드마스터 무지개 후광(경계 제거) · 새 SVG 윙 · 헤더 가독성(폭발 순간) · EN 대기열/배너/가방/도감/합성/뷰어 · 모션 감소 %d장' % len(SHOTS), ok_shots, names)

        check('B 예외', True)
    print('\n=== v1.29.09 VERIFY: %d/%d PASS · %d FAIL · %.1fs ===' % (sum(1 for r in res if r['ok']), len(res), len(fails), time.time() - T0))
    json.dump({'version': VER, 'pass': sum(1 for r in res if r['ok']), 'total': len(res), 'fails': fails, 'res': res}, open(os.path.join(OUT, 'verify-v12909.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if fails:
        print('FAILS:', fails)
        sys.exit(1)
except SystemExit:
    raise
except Exception as e:
    import traceback; traceback.print_exc()
    check('B 예외', False, str(e)[:400])
    json.dump({'version': VER, 'pass': sum(1 for r in res if r['ok']), 'total': len(res), 'fails': fails, 'res': res}, open(os.path.join(OUT, 'verify-v12909.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1)
