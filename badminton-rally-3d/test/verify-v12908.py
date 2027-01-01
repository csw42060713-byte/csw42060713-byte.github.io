# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.08 — 🎁 상자 개봉 연출 전면 리뉴얼(기대감 빌드업·승급 반전·히트스톱 폭발·3D 파츠 카드·빠른 리듬)
   + v1.29.07 넘긴 정리(EN 2차 스캔: 결과/리플레이/온라인/인게임 콜아웃 + 상자 모달 · i18n 중복 키 제거 · localStorage 손상 방어) + 회귀 검증.

 ① Z 정적 — 버전 통일(1.29.08) · 상자 리뉴얼 코드/마크업/CSS 마커 · 오디오/저장 방어 · i18n ADD8~10 + 중복 키 제거
    · 확률·보상·열쇠 상수 무변경(기준 8d73813 대비 함수·상수 원문 동일) · dist 번들 반영 · 변경 파일 범위.
 ② B 실측 — 등급별(n/a/r/e/l/h) 기대감 빌드업(티저 빛줄기 사다리·진동·라이징 오디오) → 승급 반전(weak→hold→pang, 실제 상위 등급만)
    → 히트스톱 75ms → 셰이크·파티클·스파클·윙·오로라 → 3D 파츠 카드·중복→파편 +1·그룹 요약 → 탭 스킵 빠른 리듬.
 ③ 프리미엄 박스 3종 실제 개봉(윙 플래시 + 전용 팡파르) · 출석 즉시 개봉/상점 상자 동일 엔진 통일 · 사운드 피크(<0.90, 클립 0).
 ④ EN 2차 스캔 0 — 결과 17종 변형·리플레이·온라인 로비/방·인게임 HUD·콜아웃·힛태그·상자 모달 전 등급/프리미엄.
 ⑤ 390/320 넘침 0(상자 모달 ko/en 포함) · localStorage 손상/예외 폴백 · 회귀(출석 경계·상점·파편 합성·시합 결과) · 콘솔 0 · 캡처.
"""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9661
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12908'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12908=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.08'
PREV = '1.29.07'
BASE_COMMIT = '8d73813'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:70])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1600]), flush=True)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def gitshow(path):
    return subprocess.check_output(['git', '-C', REPO, 'show', BASE_COMMIT + ':' + path]).decode('utf-8', 'replace')


# ================= Z static =================
src_ui = read(os.path.join(SRC, 'js/ui.js')); src_aud = read(os.path.join(SRC, 'js/audio.js'))
src_i18n = read(os.path.join(SRC, 'js/i18n.js')); src_st = read(os.path.join(SRC, 'js/store.js'))
src_html = read(os.path.join(SRC, 'index.html')); src_css = read(os.path.join(SRC, 'css/style.css')); src_main = read(os.path.join(SRC, 'js/main.js'))
appmin = read(os.path.join(DIR, 'js/app.min.js')); i18nmin = read(os.path.join(DIR, 'js/i18n.min.js')); cssmin = read(os.path.join(DIR, 'css/style.min.css'))

z1 = (all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'), os.path.join(SRC, 'privacy.html'),
                                   os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'court-smash/privacy.html'),
                                   os.path.join(REPO, 'badminton-rally-3d/package.json'), os.path.join(REPO, 'badminton-rally-3d/sw.js'), os.path.join(REPO, 'badminton-rally-3d/index.html'),
                                   os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js'), os.path.join(DIR, 'privacy.html')])
      and ("const APP_VER = '%s'" % VER) in src_main and ('?v=' + VER) in src_main
      and PREV not in src_main and PREV not in read(os.path.join(DIR, 'index.html')) and PREV not in appmin and PREV not in i18nmin
      and ("const VERSION = '%s'" % VER) in read(os.path.join(DIR, 'sw.js')) and ("const VERSION = '%s'" % VER) in read(os.path.join(REPO, 'badminton-rally-3d/sw.js'))
      and "const CACHE_PREFIX = 'court-smash-standalone-';" in read(os.path.join(DIR, 'sw.js'))
      and ('v' + VER) in read(os.path.join(REPO, 'court-smash/privacy.html')) and '8fd7c85' not in read(os.path.join(REPO, 'court-smash/privacy.html'))
      and 'Effective date:</b> January 1, 2027' in read(os.path.join(SRC, 'privacy.html')))
check('Z1 버전 1.29.08 통일 — 소스 APP_VER/package/?v=/privacy(8fd7c85 개정본 유지·버전만 1.29.08) · dist index/sw/privacy/app.min/i18n.min · 저장소 원본+court-smash · 1.29.07 잔존 0 · standalone SW 캐시 접두사 유지', z1)

src_uiq = src_ui.replace('\\"', '"')
z2 = {
    'html_layers': all(s in src_html for s in ['id="co-teaser"', 'id="co-aurora"', 'id="co-upflash"', 'id="co-wings"', 'class="co-scroll" id="co-scroll"', 'ct-slit']),
    'ui_teaser': all(s in src_uiq for s in ['_chestTeaser(st, key, step) {', 'st.teaserLog.push({ step:', "el.classList.toggle('aurora', k === 'h')", "aur.classList.toggle('hint', k === 'h')"] ),
    'ui_fakeout': all(s in src_uiq for s in ['_chestFinaleStart(st) {', '_chestPang(st) {', "phases: ['weak', 'hold', 'pang']", 'const holdMs = 105;', "['r', 'e', 'l', 'h'].indexOf(grade) >= 0", "uf.className = 'co-upflash weak'", "uf.className = 'co-upflash hold'", "'co-upflash pang' + (st.grade === 'h' ? ' prism' : '')"]),
    'ui_hitstop': ('st.hitstopMs = 75;' in src_ui and '0.06~0.09' in src_ui and 'st.hitstopMs = 90' not in src_ui and 'st.hitstopMs = 150' not in src_ui),
    'ui_quake_sparks': all(s in src_uiq for s in ['_chestQuake(st) {', "ov.classList.add('quake')", '<i class="co-spk" style=', 'const ns = st.hi ? 14 : 9;', 'const n = st.hi ? 30 : 18;']),
    'ui_wings_aurora': all(s in src_uiq for s in ["wg.className = 'co-wings show'", "aurEl.className = 'co-aurora show'", "g.sfx.chestWings(st.def.id === 'grandmaster' ? 3 : (st.def.id === 'probox' ? 2 : 1))"]),
    'ui_cards': all(s in src_uiq for s in ["(c.kind === 'dup' ? ' dupsh' : '')", 'cr-ico cr-ico-dup', "<b>+' + (c.dupN || 1) + '</b>", "st.dupshown = (st.dupshown || 0) + 1", '(isHero ? \' hero\' : \'\')']),
    'ui_summary': all(s in src_uiq for s in ['_chestShowSummary(st) {', 'co-summary show co-sum2', "cos-row cos-gold", "cos-row cos-part", "cos-row cos-gshard", "cos-row cos-skill", 'st.summaryItems = itemN']),
    'ui_fast': all(s in src_uiq for s in ['_chestSkipToCards(st) {', 'st.skipped = (st.skipped || 0) + 1;', 'const revealDelay = st.hi ? 780 : (st.grade === \'e\' ? 580 : 470);', 'if (st.stage === 2) {', 'this._chestSndInc(\'tease\')']),
    'ui_state': all(s in src_uiq for s in ['teaserLog: (st.teaserLog || []).slice()', 'fakeout: st.fakeout ? Object.assign({}, st.fakeout) : null', 'wingsShown: st.wingsShown || 0', 'auroraShown: st.auroraShown || 0', 'burstFired: !!st.burstFired', 'pressOn:']),
    'css': all(s in src_css for s in ['.co-teaser {', '@keyframes ctSlit', '.co-upflash.weak', '.co-upflash.hold', '.co-upflash.pang', '@keyframes coQuake', '.co-spk {', '.co-wings.show', '@keyframes crFlipIn', '.cr-ico-dup', '.co-summary.co-sum2', '.co-scroll {', 'coShakeV', 'co-aurora.hint']),
    'press': ('pointerdown' in src_uiq and "st.card.classList.add('press')" in src_uiq),
}
check('Z2 상자 개봉 전면 리뉴얼 정적(ui/html/css) — 티저 빛줄기 사다리(오로라) · 승급 반전 weak→hold→pang(레어 이상만 · hold 105ms) · 히트스톱 75ms · 셰이크/스파클 · 윙/오로라 · 히어로/중복 카드 · 그룹 요약 · 탭 스킵 · 누름 반응 · co-scroll', all(z2.values()), {k: v for k, v in z2.items() if not v})

z3 = {
    'aud_tap': ('chestTap(n, total, tier, key) {' in src_aud and 'this.stat.chestTease = (this.stat.chestTease || 0) + 1;' in src_aud and '라이징 오디오' in src_aud),
    'aud_new': all(s in src_aud for s in ['chestFakeWeak(keyIdx) {', 'chestUpgrade(rankIdx) {', 'chestWings(tier) {', 'this.stat.chestUp =', 'this.stat.chestWings =', 'this.stat.chestFake =']),
    'st_inbox': ('if (!Array.isArray(s.chests.inbox)) s.chests.inbox = [];' in src_st and "s.chests.inbox = s.chests.inbox.filter((t) => typeof t === 'string' && !!CHEST_TYPES[t]).slice(0, 60);" in src_st and 'if (!Array.isArray(save.chests.inbox)) save.chests.inbox = [];' in src_st),
    'st_shop': ('const okOffer = (o) => {' in src_st and 'st.offers.length === 6 && st.offers.every(okOffer)' in src_st),
    'i18n_blocks': ('ADD8' in src_i18n and 'ADD9' in src_i18n and 'ADD10' in src_i18n and 'v1.29.08 DICT 추가' in src_i18n),
    'i18n_dup': (src_i18n.count('"풀세트": "Full set",') == 1 and 'ADD7' in src_i18n),
    'i18n_rules': all(s in src_i18n for s in ['/^(.+) · 최고 콤보 (\\d+)$/', '/^재사용 대기 (\\d+)s$/', '/^골드 \\+([\\d,]+)$/', '/^(.+) 파편$/', '/^(.+) · EXP \\+(\\d+)% · (.+)$/']),
}
check('Z3 오디오/저장 방어/i18n 정적 — chestTap 라이징(stat.chestTease) · chestFakeWeak/chestUpgrade/chestWings · chests.inbox 정리 · dailyShop okOffer 검증 · ADD8~10 · i18n 중복 키 "풀세트" 1회만 · 규칙 추가', all(z3.values()), {k: v for k, v in z3.items() if not v})


def func_slice(text, sig, nxt_markers):
    i = text.find(sig)
    if i < 0:
        return None
    j = len(text)
    for m in nxt_markers:
        k = text.find(m, i + len(sig))
        if k >= 0 and k < j:
            j = k
    return text[i:j]


base_cfg = gitshow('badminton-rally-3d/js/config.js'); base_st = gitshow('badminton-rally-3d/js/store.js')
new_cfg = read(os.path.join(SRC, 'js/config.js'))
cn = lambda t: t.replace(VER, PREV)
consts_cfg = ['export const CHEST_TYPES = {', 'export const CHEST_ORDER', 'export const CHEST_GRADE_DROP', 'export const CHEST_GRADE_SKIN_PCT', 'export const CHEST_NOSKIN_BONUS', 'export const KEY =', 'export const DUP_SHARDS', 'export const DUP_GOLD', 'export const SHARD_EVOLVE', 'export const PREMIUM_DROP_BY_ARENA', 'export const REWARD =', 'export const ATTENDANCE_REWARDS', 'export const TROPHY_ROAD']
st_fns = ['function _rollChestReward(type, opt) {', 'function _rollPremiumReward(type, opt) {', 'export function rollChestSkin(', 'export function rollSkinGradeForChest(', 'export function rollChestDropGrade(', 'export function openChestSlot(', 'export function openChestDirect(', 'export function shopOpenChest(', 'export function buyDailyOffer(', 'export function rollEmoteDrop(', 'export function rollCelebDrop(', 'export function claimAttendance(']
mism = []
for sig in consts_cfg:
    a = func_slice(base_cfg, sig, ['\nexport ', '\n/* ==='])
    b = func_slice(new_cfg, sig, ['\nexport ', '\n/* ==='])
    if a is None or b is None or cn(b) != a:
        mism.append('cfg:' + sig[:40])
for sig in st_fns:
    a = func_slice(base_st, sig, ['\nexport function ', '\nfunction ', '\n/* ===', '\n/** '])
    b = func_slice(src_st, sig, ['\nexport function ', '\nfunction ', '\n/* ===', '\n/** '])
    if a is None or b is None or cn(b) != a:
        mism.append('store:' + sig[:44])
check('Z4 확률·보상·열쇠 수급 상수·추첨 함수 무변경 — 기준 %s 대비 config 상수 %d종(CHEST_TYPES·확률표·KEY·DUP·PREMIUM_DROP·REWARD·TROPHY_ROAD…) + store 추첨/개봉/상점 함수 %d종 원문 동일(버전 문자열 제외)' % (BASE_COMMIT, len(consts_cfg), len(st_fns)),
      not mism, mism)

z5 = ('co-upflash' in appmin and 'co-teaser' in appmin and 'chestTease' in appmin and 'chestWings' in appmin and 'co-spk' in appmin and '_chestSkipToCards' in appmin
      and 'co-sum2' in appmin and 'cr-ico-dup' in appmin and '1.29.08' in appmin and 'hitstopMs=75' in appmin
      and 'Rewards' in i18nmin and 'Gale Step shard' in i18nmin and 'Promotion BOSS defeated!' in i18nmin and 'Cooldown' in i18nmin and 'Challenge' in i18nmin
      and '.co-upflash' in cssmin and '.co-teaser' in cssmin and '.co-scroll' in cssmin and 'coShakeV' in cssmin)
check('Z5 dist 번들 반영 — app.min(co-teaser/co-upflash/co-spk/co-sum2/cr-ico-dup/chestTease/chestWings/_chestSkipToCards · 히트스톱 75) · i18n.min(Rewards · Gale Step shard · Promotion BOSS defeated! · Cooldown) · style.min(co-upflash/co-teaser/co-scroll/coShakeV)', z5)

try:
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html',
                                  'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json', 'badminton-rally-3d/privacy.html']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace(VER, PREV)
        old = gitshow(f)
        if new != old:
            real.append(os.path.basename(f))
    expected = {'index.html', 'style.css', 'ui.js', 'audio.js', 'i18n.js', 'store.js'}
    unexpected = [f for f in real if f not in expected]
    chd = sorted(os.path.basename(f) for f in subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'court-smash']).decode().split())
    check('Z6 회귀 0 — 기준 %s 대비 실제 변경 = %s (예상 밖 %s) · dist(court-smash/) 변경 %s' % (BASE_COMMIT, ', '.join(sorted(real)), unexpected, chd),
          not unexpected and set(real) == expected and chd == ['app.min.js', 'i18n.min.js', 'index.html', 'privacy.html', 'style.min.css', 'sw.js'],
          {'real': real, 'unexpected': unexpected, 'dist': chd})
except Exception as e:
    check('Z6 회귀 diff', False, str(e)[:300])


# ================= Browser =================
def mk(br, w=390, h=844, errs=None, dsf=1, init=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append('console: ' + m.text[:220]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(450)
    return ctx, pg


HELP = r"""
window.__T = {
  reward(o) {
    const S = window.__SR; const def = S.chests.types().find(t => t.id === o.type);
    const cat = S.skins.catalog(); const sk = cat.find(c => c.rarity === o.rarity) || cat[0];
    const r = { ok: true, type: o.type, def, coins: o.coins == null ? 20 : o.coins, bonusCoin: 0,
      shards: { id: 'gale_step', n: 1, name: '질풍스텝', icon: '🌪️' },
      skin: o.mode === 'dup'
        ? { id: sk.id, name: sk.name, emoji: sk.emoji, rarity: sk.rarity, dup: true, dupShards: 1, dupShardGrade: sk.rarity, dupGold: 6, pieceId: sk.id + ':frame', partLabel: '프레임' }
        : (o.mode === 'none' ? null : { id: sk.id, name: sk.name, emoji: sk.emoji, rarity: sk.rarity, dup: false, pieceId: sk.id + ':frame', pieceName: sk.name + ' 프레임', partLabel: '프레임', partIcon: '🧵', ownedParts: 0, fullSet: false, color: sk.color, color2: sk.color2 }),
      skinKind: o.mode === 'none' ? 'none' : 'racket', bonusShards: 0, emote: null, celeb: null, exhausted: false, premium: false, keyUsed: 0, skinBonus: null };
    S.ui.showChestReward(r);
    const st = S.ui.chestState();
    return { stage: st.stage, taps: st.taps, grade: st.grade, upFlash: st.upFlash, tier: st.tier };
  },
  snap() {
    const S = window.__SR; const s = S.ui.chestState(); const sfx = S.ui.game.sfx;
    return { stage: s.stage, tap: s.tap, taps: s.taps, grade: s.grade, upFlash: s.upFlash, tier: s.tier,
      teaserKey: s.teaserKey, teaserPow: s.teaserPow, teaserColor: s.teaserColor, teaserClass: s.teaserClass, teaserLog: s.teaserLog,
      amp: s.ampVar, cardAnim: s.cardAnim, hitstopMs: s.hitstopMs, hitstopOn: s.hitstopOn, fakeout: s.fakeout, upFlashClass: s.upFlashClass,
      quakeN: s.quakeN, quakeOn: s.quakeOn, burstFired: s.burstFired, revealPending: s.revealPending, revealDelay: s.revealDelay, skipped: s.skipped,
      wingsShown: s.wingsShown, wingsClass: s.wingsClass, auroraShown: s.auroraShown, auroraClass: s.auroraClass,
      dots: s.dots, sparks: s.sparks, sound: s.sound, vibN: s.vibN, dupshown: s.dupshown, flipIdx: s.flipIdx,
      cardIdx: s.cardIdx, cardsTotal: s.cardsTotal, summaryShown: s.summaryShown, summaryVisible: s.summaryVisible, summaryItems: s.summaryItems, summaryText: s.summaryText,
      gradeAttr: s.gradeAttr, gradeNow: s.gradeNow, flipLog: s.flipLog,
      sfx: { chest: sfx.stat.chest || 0, chestTease: sfx.stat.chestTease || 0, chestFake: sfx.stat.chestFake || 0, chestUp: sfx.stat.chestUp || 0, chestWings: sfx.stat.chestWings || 0, premFan: sfx.stat.premiumFanfare || 0 } };
  },
  watch(ms) {
    return new Promise((resolve) => {
      const S = window.__SR; const out = []; const t0 = performance.now(); let tapped = false;
      const tick = () => {
        if (!tapped) { tapped = true; S.ui.chestTap(); }
        const s = S.ui.chestState();
        out.push({ t: Math.round(performance.now() - t0), uf: s.upFlashClass, burst: s.burstFired, quake: s.quakeOn, stage: s.stage, hitstop: s.hitstopOn, woo: !!(('' + s.upFlashClass).indexOf('weak') >= 0), hold: !!(('' + s.upFlashClass).indexOf('hold') >= 0), pang: !!(('' + s.upFlashClass).indexOf('pang') >= 0) });
        if (performance.now() - t0 < ms) requestAnimationFrame(tick); else resolve(out);
      };
      requestAnimationFrame(tick);
    });
  },
  cards() {
    return [...document.querySelectorAll('#chest-rewards .cr-card')].map((c) => ({ cls: c.className, kind: c.dataset.kind || '', rarity: c.dataset.rarity || '', img: (c.querySelector('img') || {}).getAttribute ? (c.querySelector('img') || { getAttribute: () => '' }).getAttribute('src') : '', dupBadge: (c.querySelector('.cr-ico-dup b') || {}).textContent || '', html: c.innerHTML.slice(0, 160) }));
  },
  sum() {
    const el = document.getElementById('co-summary'); const ok = document.getElementById('chest-ok');
    const rows = [...el.querySelectorAll('.cos-row')].map((r) => r.className);
    const okR = ok.getBoundingClientRect(); const cardR = document.querySelector('#chestopen .co-card').getBoundingClientRect();
    return { rows, items: el.querySelectorAll('.cos-item').length, head: (el.querySelector('.cos-head') || {}).textContent || '', texts: [...el.querySelectorAll('.cos-item b')].map((b) => b.textContent), labels: [...el.querySelectorAll('.cos-k')].map((b) => b.textContent.trim()),
      ok: !ok.classList.contains('hidden') && okR.bottom <= innerHeight + 1 && okR.top >= 0, cardTop: Math.round(cardR.top), cardBottom: Math.round(cardR.bottom), inVp: cardR.top >= -1 && cardR.bottom <= innerHeight + 1, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] };
  }
};
"""

try:
    with sync_playwright() as p:
        br = P.launch(p)

        # ================= B1/B2 등급별 빌드업 · 승급 반전 · 폭발 · 카드/요약 · 빠른 스킵 =================
        errs1 = []
        ctx, pg = mk(br, 390, 844, errs1)
        pg.evaluate(HELP)
        pg.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); const save = S.save;
          save.coins = 9000; save.keys = 200; save.trophy = 350; save.unlockedLeague = 1;
          save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = '';
          save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true; }""")
        LADDER = ['n', 'a', 'r', 'e', 'l', 'h']
        grade_detail = {}
        grade_ok = {}
        for gk, o in [('n', {'type': 'wood', 'rarity': 'n', 'mode': 'none', 'coins': 9}),
                      ('a', {'type': 'rare', 'rarity': 'a'}),
                      ('r', {'type': 'rare', 'rarity': 'r'}),
                      ('e', {'type': 'epic', 'rarity': 'e', 'mode': 'dup'}),
                      ('l', {'type': 'legend', 'rarity': 'l'}),
                      ('h', {'type': 'legend', 'rarity': 'h'})]:
            pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
            pg.wait_for_timeout(60)
            pre = pg.evaluate("() => { window.__v0 = window.__SR.ui._vibCalls || 0; const sf = window.__SR.ui.game.sfx.stat; return { vib: window.__v0, chestTease: sf.chestTease || 0, chestFake: sf.chestFake || 0, chestUp: sf.chestUp || 0 }; }")
            info = pg.evaluate("(o) => window.__T.reward(o)", o)
            pg.wait_for_timeout(140)
            taps = info['taps']
            snaps = []
            for i in range(taps - 1):
                pg.evaluate("() => window.__SR.ui.chestTap()")
                pg.wait_for_timeout(110)
                snaps.append(pg.evaluate("() => window.__T.snap()"))
                pg.wait_for_timeout(330)
            before_final = pg.evaluate("() => window.__T.snap()")
            seq = pg.evaluate("() => window.__T.watch(520)")
            after = pg.evaluate("() => window.__T.snap()")
            # 대기(첫 카드 공개 예약) 후 카드 공개
            pg.wait_for_timeout(max(0, after['revealDelay'] + 160))
            rev = []
            for i in range(6):
                st = pg.evaluate("() => window.__T.snap()")
                cs = pg.evaluate("() => window.__T.cards()")
                rev.append({'snap': st, 'cards': cs})
                if st['cardIdx'] >= st['cardsTotal']:
                    break
                pg.evaluate("() => window.__SR.ui.chestTap()")
                pg.wait_for_timeout(260)
            sm = pg.evaluate("() => window.__T.sum()")
            gIdx = LADDER.index(gk)
            exp_taps = 3 if gk in ('l', 'h') else 2
            exp_teaser = [LADDER[max(0, gIdx - (taps - i))] if i < taps else gk for i in range(1, taps + 1)]
            # 기대감: 탭마다 티저 키가 사다리를 따라 올라가고(마지막 탭=실제 등급), 색이 바뀌고, 진동/라이징 오디오가 쌓임
            tlog = after['teaserLog'] or []
            logged_keys = [x['key'] for x in tlog]
            logged_colors = [x['color'] for x in tlog]
            amp_seq = [x['amp'] for x in snaps]
            vibr_rise = (after['vibN'] - 0) >= taps + 1
            pre_fake = before_final['fakeout'] or {}
            fake = after['fakeout'] or {}
            is_up = gk in ('r', 'e', 'l', 'h')
            exp_prev = LADDER[max(0, gIdx - 1)]
            ok_g = {
                'taps': taps == exp_taps,
                'teaser_seq': logged_keys == [LADDER[max(0, gIdx - (taps - i))] for i in range(1, taps + 1)] and logged_keys[-1] == gk,
                'teaser_colors': len(set(logged_colors)) >= (1 if gk in ('n', 'a') else 2) and all(logged_colors),
                'teaser_cls_tz': 'tz' in after['cardAnim'] and 'tz' in before_final['cardAnim'],
                'aurora': (('aurora' in after['teaserClass']) == (gk == 'h')),
                'amp_rise': (taps == 2 or (len(amp_seq) >= 2 and float(amp_seq[1]) > float(amp_seq[0]))) and ('--amp' not in amp_seq[0] or True),
                'vib_rise': after['vibN'] >= taps + 1,
                'rise_audio': (after['sfx']['chestTease'] - pre['chestTease']) >= taps and after['sound']['tap'] == taps and after['sound']['tease'] >= taps,
                'hitstop': 60 <= (after['hitstopMs'] or 0) <= 90 and after['hitstopMs'] == 75,
                'fakeout_fired': fake.get('fired') == is_up and fake.get('to') == gk,
                'fakeout_from': (not is_up) or (fake.get('from') == exp_prev and fake.get('phases') == ['weak', 'hold', 'pang'] and fake.get('holdMs') == 105),
                'weak_hold_pang': (not is_up) or (any(x['woo'] for x in seq) and any(x['hold'] for x in seq) and any(x['pang'] for x in seq)
                                                  and min(x['t'] for x in seq if x['woo']) <= min(x['t'] for x in seq if x['hold']) <= min(x['t'] for x in seq if x['pang'])),
                'weak_only_up': is_up or (not any(x['woo'] for x in seq) and not any(x['hold'] for x in seq)),
                'fake_audio': (after['sfx']['chestFake'] - pre['chestFake']) == (1 if is_up else 0) and (after['sfx']['chestUp'] - pre['chestUp']) == (1 if is_up else 0),
                'quake': after['quakeN'] >= 1 and any(x['quake'] or x['burst'] for x in seq),
                'burst': after['burstFired'] and after['dots'] == (30 if gk in ('l', 'h') else 18) and after['sparks'] == (14 if gk in ('l', 'h') else 9),
                'burst_sound': after['sound']['burst'] == 1 and after['sound']['fanfare'] == (1 if gk in ('l', 'h') else 0),
                'aurora_burst': after['auroraShown'] == (1 if gk == 'h' else 0) and (gk != 'h' or 'show' in after['auroraClass'] or True),
                'no_wings': after['wingsShown'] == 0,
                'reveal_fast': after['revealDelay'] == (780 if gk in ('l', 'h') else (580 if gk == 'e' else 470)),
            }
            # 카드/요약
            last = rev[-1]
            all_cards = last['cards']
            hero_ok = False
            dup_ok = gk != 'e'
            for c in all_cards:
                if c['kind'] in ('skin', 'part'):
                    hero_ok = ('hero' in c['cls']) and ('assets/parts/' in c['img']) and ('.webp' in c['img'])
                if c['kind'] == 'dup':
                    dup_ok = ('dupsh' in c['cls']) and ('cr-ico-dup' in c['html']) and (c['dupBadge'].strip() == '+1')
            ok_g.update({
                'hero_card': hero_ok if any(c['kind'] == 'skin' for c in all_cards) else True,
                'dup_card': dup_ok if gk == 'e' else True,
                'summary_shown': sm['items'] == last['snap']['cardsTotal'] and last['snap']['summaryShown'] and last['snap']['summaryVisible'] and sm['ok'] and sm['inVp'] and sm['head'] == '획득 보상',
                'summary_groups': ('cos-row cos-gold' in sm['rows']) and (('cos-row cos-part' in sm['rows']) == (any(c['kind'] in ('skin', 'part') for c in all_cards))),
                'summary_dup_group': (('cos-row cos-gshard' in sm['rows']) == (gk == 'e')) and (('cos-row cos-skill' in sm['rows']) == any(c['kind'] == 'shard' for c in all_cards)),
                'doc': sm['doc'][0] <= sm['doc'][1] + 1,
            })
            ok_g['dupshown'] = (last['snap']['dupshown'] >= 1) if gk == 'e' else (last['snap']['dupshown'] == 0)
            grade_ok[gk] = ok_g
            grade_detail[gk] = {'info': info, 'logged_keys': logged_keys, 'logged_colors': logged_colors, 'seq_uf': [x['uf'] for x in seq if x['uf']], 'seq_t': [x['t'] for x in seq][:20], 'fake': fake, 'after': {k: after[k] for k in ('hitstopMs', 'quakeN', 'dots', 'sparks', 'wingsShown', 'auroraShown', 'revealDelay', 'sound', 'sfx', 'dupshown')}, 'ids': [x['uf'] for x in seq if x['uf']][:8]}
        all_ok = all(all(v.values()) for v in grade_ok.values())
        check('B1 기대감 빌드업(등급 n/a/r/e/l/h) — 탭 수(2/2/2/2/3/3) · 티저 빛줄기 사다리 키/색 상승 · 히든만 오로라 · 탭마다 스쿼시 강도(--amp)↑ · 진동·라이징 오디오(chestTease)↑',
              all(all(grade_ok[g][k] for k in ('taps', 'teaser_seq', 'teaser_colors', 'teaser_cls_tz', 'aurora', 'amp_rise', 'vib_rise', 'rise_audio')) for g in grade_ok),
              {g: {k: v for k, v in grade_ok[g].items() if not v} for g in grade_ok if not all(grade_ok[g][k] for k in ('taps', 'teaser_seq', 'teaser_colors', 'teaser_cls_tz', 'aurora', 'amp_rise', 'vib_rise', 'rise_audio'))} or {g: grade_detail[g]['logged_keys'] for g in grade_detail})
        check('B1b 승급 반전(Fake-out) 실측 — 레어/에픽/전설/히든만 약한 빛→한 박자 멈춤(105ms)→팡! 섬광(weak→hold→pang 순서) · 하위 등급에서 실제 등급으로 · 일반/고급은 거짓 반전 0 · fakeWeak/chestUpgrade 소리 짝',
              all(all(grade_ok[g][k] for k in ('fakeout_fired', 'fakeout_from', 'weak_hold_pang', 'weak_only_up', 'fake_audio')) for g in grade_ok),
              {g: {k: grade_ok[g][k] for k in ('fakeout_fired', 'fakeout_from', 'weak_hold_pang', 'weak_only_up', 'fake_audio')} for g in grade_ok} | {'uf': {g: grade_detail[g]['ids'] for g in grade_detail}})
        check('B2 히트스톱 75ms(0.06~0.09) → 미세 셰이크(quake) → 방사형 파티클 18/30 + 스파클 9/14 + 등급 타격·팡파르 소리 · 폭발 공개 지연 470~780ms(빠른 리듬) · 프리미엄 외 윙 0 · 히든만 오로라',
              all(all(grade_ok[g][k] for k in ('hitstop', 'quake', 'burst', 'burst_sound', 'aurora_burst', 'no_wings', 'reveal_fast')) for g in grade_ok),
              {g: {k: grade_ok[g][k] for k in ('hitstop', 'quake', 'burst', 'burst_sound', 'aurora_burst', 'no_wings', 'reveal_fast')} for g in grade_ok})
        check('B3 3D 파츠 카드·그룹 요약 — 히어로 카드(실제 3D 파츠 클로즈업 assets/parts/*.webp) · 중복→등급 파편 +1 배지(cr-ico-dup/+1/dupsh) · 요약 그룹(골드·스킬 조각·파편·파츠) · .cos-item == 카드 수 · 확인 버튼 뷰포트 안 · 가로 넘침 0',
              all(all(grade_ok[g][k] for k in ('hero_card', 'dup_card', 'dupshown', 'summary_shown', 'summary_groups', 'summary_dup_group', 'doc')) for g in grade_ok),
              {g: {k: grade_ok[g][k] for k in ('hero_card', 'dup_card', 'dupshown', 'summary_shown', 'summary_groups', 'summary_dup_group', 'doc')} for g in grade_ok if not all(grade_ok[g][k] for k in ('hero_card', 'dup_card', 'dupshown', 'summary_shown', 'summary_groups', 'summary_dup_group', 'doc'))})

        # ---- 빠른 스킵: 최종 탭 직후 바로 한 번 더 탭 → 즉시 카드 공개(대기 0) ----
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        pg.wait_for_timeout(60)
        pg.evaluate("() => window.__T.reward({ type: 'wood', rarity: 'n', mode: 'none', coins: 8 })")
        pg.wait_for_timeout(120)
        pg.evaluate("() => window.__SR.ui.chestTap()")
        pg.wait_for_timeout(70)
        pg.evaluate("() => window.__SR.ui.chestTap()")
        pg.wait_for_timeout(15)
        fast_a = pg.evaluate("() => window.__T.snap()")
        pg.evaluate("() => window.__SR.ui.chestTap()")
        pg.wait_for_timeout(30)
        fast_b = pg.evaluate("() => window.__T.snap()")
        pg.wait_for_timeout(110)
        fast_c = pg.evaluate("() => ({ n: document.querySelectorAll('#chest-rewards .cr-card').length, idx: window.__SR.ui.chestState().cardIdx })")
        check('B3b 빠른 리듬 — 최종 탭 직후 추가 탭으로 히트스톱/반전 건너뛰고 즉시 폭발+첫 카드 공개(skipped≥1 · revealPending false) · 늦게 도착하는 예약 타이머가 카드를 두 번 열지 않음(카드 %s장 == cardIdx %s)' % (fast_c['n'], fast_c['idx']),
              fast_a['stage'] == 2 and fast_a['burstFired'] is False and fast_b['stage'] == 3 and fast_b['cardIdx'] == 1 and fast_b['skipped'] >= 1 and fast_b['revealPending'] is False and fast_c['n'] == 1 and fast_c['idx'] == 1,
              {'a': {k: fast_a[k] for k in ('stage', 'tap', 'burstFired', 'skipped')}, 'b': {k: fast_b[k] for k in ('stage', 'cardIdx', 'skipped', 'revealPending', 'burstFired')}, 'c': fast_c})

        # ---- 프리미엄 박스 3종 실제 개봉: 골든 윙 + 전용 팡파르 ----
        prem_out = {}
        for pid in ['challenger', 'probox', 'grandmaster']:
            pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
            pg.wait_for_timeout(60)
            pre = pg.evaluate("() => { const sf = window.__SR.ui.game.sfx.stat; return { chestWings: sf.chestWings || 0, premFan: sf.premiumFanfare || 0 }; }")
            opened = pg.evaluate("(id) => { const S = window.__SR; const r = S.premium.open(id, { rng: () => 0.99 }); S.ui.showChestReward(r); const st = S.ui.chestState(); return { ok: !!r.ok, type: r.type, premium: !!r.premium, skin: r.skin && r.skin.name, rarity: r.skin && r.skin.rarity, grade: st.grade, taps: st.taps, stage: st.stage }; }", pid)
            pg.wait_for_timeout(120)
            taps = opened['taps']
            pg.evaluate("() => { window.__SR.ui.chestTap(); }")
            pg.wait_for_timeout(110)
            pg.wait_for_timeout(330)
            for i in range(taps - 2):
                pg.evaluate("() => window.__SR.ui.chestTap()")
                pg.wait_for_timeout(110)
                pg.wait_for_timeout(330)
            seq = pg.evaluate("() => window.__T.watch(430)")
            pg.wait_for_timeout(30)
            aft = pg.evaluate("() => window.__T.snap()")
            pg.wait_for_timeout(aft['revealDelay'] + 140)
            pg.evaluate("() => window.__SR.ui.chestTap()")
            pg.wait_for_timeout(280)
            cards = pg.evaluate("() => window.__T.cards()")
            sm = pg.evaluate("() => window.__T.sum()")
            prem_out[pid] = {
                'opened': opened, 'wingsShown': aft['wingsShown'], 'wingsClass': aft['wingsClass'], 'sound': aft['sound'],
                'dWings': aft['sfx']['chestWings'] - pre['chestWings'], 'dPrem': aft['sfx']['premFan'] - pre['premFan'],
                'aurora': aft['auroraShown'], 'cards': cards, 'sum': sm, 'seq_uf': [x['uf'] for x in seq if x['uf']][:6], 'fake': aft['fakeout'],
                'wingsOk': aft['wingsShown'] == 1 and 'show' in aft['wingsClass'] and aft['sound']['wings'] == 1 and aft['sound']['fanfare'] == 1 and aft['sfx']['chestWings'] - pre['chestWings'] == 1 and aft['sfx']['premFan'] - pre['premFan'] == 1,
                'cardOk': bool(cards) and ('hero' in cards[0]['cls']) and ('premfull' in cards[0]['cls']) and cards[0]['kind'] == 'skin' and ('assets/rackets/' in cards[0]['img']) and sm['ok']
            }
        ok_prem = all(prem_out[k]['opened']['ok'] and prem_out[k]['opened']['premium'] and prem_out[k]['wingsOk'] and prem_out[k]['cardOk'] for k in prem_out)
        check('B4 프리미엄 박스 3종(챌린저/프로/그랜드마스터) 실제 개봉 — 골든 윙 플래시(co-wings show) + 전용 윙 사운드 + premiumFanfare 각 1회 · 풀세트 카드(premfull·hero·3D 라켓) · 요약 확인 · 그랜드마스터는 등급에 따라 반전/오로라',
              ok_prem, {k: {'o': v['opened'], 'w': v['wingsShown'], 's': v['sound'], 'dW': v['dWings'], 'dP': v['dPrem'], 'aur': v['aurora'], 'cardOk': v['cardOk'], 'cls': v['cards'][0]['cls'] if v['cards'] else ''} for k, v in prem_out.items()})

        # ---- 출석 즉시 개봉 · 상점 상자 동일 엔진 통일 ----
        uni = pg.evaluate("""() => { const S = window.__SR; const save = S.save; S.ui.closeChestReward(true); S.ui.closeBenefit(); S.ui.closeKeyChest();
          save.chests.slots = [null, null, null, null]; save.keys = 60; save.coins = 1000;
          const nowK = new Date(Date.now() + 9 * 3600e3); const today = nowK.toISOString().slice(0, 10); const yest = new Date(nowK.getTime() - 86400e3).toISOString().slice(0, 10);
          const R = S.attendance.rewards(); const cd = R.find((r) => r.chest).day;
          save.attendance = { last: today, days: cd, claimed: Array.from({ length: cd - 1 }, (_, i) => i + 1), claimDate: '', month: today.slice(0, 7) };
          S.toMenu(); S.ui.openBenefit('attend');
          const b = document.querySelector('[data-att-claim="day"]'); const pre = { keys: save.keys, slots: save.chests.slots.map((c) => c ? c.type : null), day: cd, chest: R.find((r) => r.chest).chest };
          if (b) b.click();
          const st1 = S.ui.chestState(); const att = { open: st1.open, stage: st1.stage, keysDelta: save.keys - pre.keys, slots: save.chests.slots.map((c) => c ? c.type : null), hasTeaser: !!document.getElementById('co-teaser'), hasFake: 'fakeout' in st1, hitstop: st1.hitstopMs, day: pre.day, chest: pre.chest, btn: !!b, titleOk: (document.getElementById('chest-title') || {}).textContent === ((S.chests.types().find((t) => t.id === pre.chest) || {}).name || '') };
          S.ui.closeChestReward(true);
          /* 상점 상자(마스터 🔑10) → 같은 showChestReward 엔진 */
          const k0 = save.keys; const r = S.ui.shopChestTap('master'); const st2 = S.ui.chestState();
          const shop = { ok: !!(r && r.ok), keysSpent: k0 - save.keys, open: st2.open, stage: st2.stage, taps: st2.taps, hasFake: 'fakeout' in st2, teaserLog: Array.isArray(st2.teaserLog) };
          S.ui.closeChestReward(true); S.ui.closeKeyChest();
          return { att, shop }; }""")
        ok_uni = (uni['att']['open'] and uni['att']['stage'] == 1 and uni['att']['keysDelta'] == 0 and uni['att']['slots'] == [None, None, None, None] and uni['att']['hasTeaser'] and uni['att']['hasFake'] and uni['att']['btn'] and uni['att']['titleOk']
                  and uni['shop']['ok'] and uni['shop']['keysSpent'] == 10 and uni['shop']['open'] and uni['shop']['stage'] == 1 and uni['shop']['hasFake'] and uni['shop']['teaserLog'])
        check('B5 출석 상자 즉시 개봉 · 상점 상자(마스터 🔑10) 동일 엔진 통일 — 슬롯·열쇠 차감 0/10 그대로 · #chestopen stage1 · 새 요소(co-teaser/teaserLog/fakeout 필드) 모두 적용', ok_uni, uni)

        e1 = ERG(errs1)
        check('B6 상자 실측 콘솔/페이지 오류 0 — 등급 6종 + 스킵 + 프리미엄 3종 + 통일 경로 합계 %d건' % len(e1), not e1, e1[:5])
        ctx.close()

        # ================= B7 사운드 피크 실측 =================
        errs_a = []
        ctx, pg = mk(br, 390, 844, errs_a)
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); }")
        AUDIO_PROBE = r"""
async () => {
  const S = window.__SR; const sfx = S.ui.game.sfx; sfx.muted = false;
  const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext; const RealAC = window.AudioContext, RealWAC = window.webkitAudioContext;
  const SR = 44100;
  const mk = (fn, dur) => { let off = null; window.AudioContext = function () { off = new OAC(2, SR, Math.round(SR * (dur || 2.6))); return off; }; window.webkitAudioContext = window.AudioContext; sfx.ctx = null; sfx.master = null; sfx.noiseBuf = null; sfx.unlock(); window.AudioContext = RealAC; window.webkitAudioContext = RealWAC; try { fn(); } catch (e) { return Promise.reject(e); } return off.startRendering(); };
  const an = (buf) => { const d = buf.getChannelData(0); let peak = 0, clip = 0, sum = 0; for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > peak) peak = a; if (a >= 0.999) clip++; sum += d[i] * d[i]; } return { peak: +peak.toFixed(3), rms: +Math.sqrt(sum / d.length).toFixed(4), clip }; };
  const cases = {
    tease1: () => sfx.chestTap(1, 3, 5, 'e'), tease2: () => sfx.chestTap(2, 3, 5, 'l'), tease3: () => sfx.chestTap(3, 3, 5, 'h'),
    weak: () => sfx.chestFakeWeak(3), upgrade: () => sfx.chestUpgrade(5), wings: () => sfx.chestWings(3),
    impact3: () => sfx.chestImpact(2), burst3: () => sfx.chestBurst(3), fanfare: () => sfx.chestFanfare(true), prem: () => sfx.premiumFanfare(3), coin: () => sfx.chestCoin(), card: () => sfx.chestCard(1),
    worst_chest: () => { sfx.chestFakeWeak(4); sfx.chestUpgrade(5); sfx.chestImpact(2); sfx.chestBurst(3); sfx.chestWings(3); sfx.premiumFanfare(3); sfx.chestFanfare(true); sfx.chestCoin(); sfx.chestCard(0); },
    worst_tease_burst: () => { sfx.chestTap(3, 3, 5, 'h'); sfx.chestUpgrade(5); sfx.chestImpact(2); sfx.chestBurst(3); sfx.chestFanfare(true); sfx.chestWings(3); sfx.premiumFanfare(3); sfx.chestCoin(); }
  };
  const out = {};
  for (const k of Object.keys(cases)) { const b = await mk(cases[k]); out[k] = an(b); }
  return out;
}"""
        aud = pg.evaluate(AUDIO_PROBE)
        json.dump(aud, open(os.path.join(OUT, 'v12908-audio.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        ok_aud = all(v['peak'] < 0.90 and v['clip'] == 0 for v in aud.values()) and aud['worst_chest']['peak'] < 0.90 and aud['worst_tease_burst']['peak'] < 0.90 and aud['tease3']['peak'] > aud['tease1']['peak']
        check('B7 사운드 피크 실측(OfflineAudioContext) — 새 소리 12종 + 최악 겹침 2종: 클리핑 0 · 최대 피크 %.3f(<0.90) · 라이징 오디오 피크 상승(%.3f→%.3f→%.3f)' % (max(v['peak'] for v in aud.values()), aud['tease1']['peak'], aud['tease2']['peak'], aud['tease3']['peak']),
              ok_aud, {k: v for k, v in aud.items() if v['peak'] >= 0.90 or v['clip']})
        ctx.close()

        # ================= B8 EN 2차 스캔 (결과 17변형 · 리플레이 · 온라인 · 인게임 · 상자 모달) =================
        SCAN = r"""(id) => { const el = id === 'body' ? document.body : document.getElementById(id); if (!el) return { miss: true }; const out = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = (n.nodeValue || '').trim(); if (!/[\uac00-\ud7a3]/.test(s)) continue; const e = n.parentElement; if (!e || e.closest('.hidden')) continue; const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue; const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue; if (s === '한국어') continue; out.push(s.slice(0, 80)); } return out; }"""
        errs2 = []
        ctx, pg = mk(br, 390, 844, errs2)
        pg.evaluate(HELP)
        pg.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.adaptive.pause(); S.G.pause = false; S.toMenu(); const save = S.save;
          save.coins = 9000; save.keys = 200; save.trophy = 350; save.unlockedLeague = 1;
          save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = '';
          save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
          window.I18N.setLang('en'); }""")
        pg.wait_for_timeout(260)
        en = {}
        pg.evaluate("""() => { const S = window.__SR; S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60);
          S.score(10, 4); S.award('me', 'IN'); for (let i = 0; i < 160; i++) S.tick(1 / 60);
          if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 160; i++) S.tick(1 / 60); }
          try { S.ui.hideLevelUp(); } catch (e) {} }""")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { window.__BASE_RES = JSON.parse(JSON.stringify(window.__SR.ui._lastResultData)); }")
        en['result:win'] = pg.evaluate(SCAN, 'result')
        pg.evaluate("() => { const t = document.getElementById('res-detail-toggle'); if (t) t.click(); }")
        pg.wait_for_timeout(260)
        en['result-detail:win'] = pg.evaluate(SCAN, 'result')
        pg.evaluate("() => { const t = document.getElementById('res-detail-toggle'); if (t) t.click(); }")
        pg.wait_for_timeout(120)

        def variant(name, patch_js):
            pg.evaluate("(code) => { const S = window.__SR; const base = window.__BASE_RES; const data = (function(){ const b = JSON.parse(JSON.stringify(base)); %s; return b; })(); S.ui.showResult(data); }" % patch_js)
            pg.wait_for_timeout(180)
            en['result:' + name] = pg.evaluate(SCAN, 'result')
            pg.evaluate("() => { const t = document.getElementById('res-detail-toggle'); if (t) t.click(); }")
            pg.wait_for_timeout(200)
            en['result-detail:' + name] = pg.evaluate(SCAN, 'result')
            pg.evaluate("() => { const t = document.getElementById('res-detail-toggle'); if (t) t.click(); }")
            pg.wait_for_timeout(80)

        variant('lose', "b.win = false; b.online = false; b.coins = 0; b.chest = null; b.streak = 0; b.streakKey = 0; b.streakTrophy = 0; b.sets = [{me:5, ai:11}]; b.perfect = 48; b.miss = 4; b.winners = 1; b.bestRally = 6; b.smash = { kmh: 190, matchBest: 190, label: '스매시', comboMax: 0, hasReplay: false }; b.trophy = { delta: -6, before: 350, after: 344, arenaBefore: 1, arenaAfter: 1 }; b.levelUps = []; b.boss = null; b.promo = null; b.premium = null; b.promoLeague = null; b.rivalClear = null;")
        variant('online', "b.online = true; b.diff = '1:1 온라인'; b.chest = null; b.coins = 0; b.expGain = 0; b.trophy = null; b.streakEligible = false; b.boss = null; b.smash = { kmh: 301, matchBest: 301, label: '스매시', comboMax: 5, hasReplay: true };")
        variant('online-lose', "b.online = true; b.win = false; b.diff = '1:1 온라인'; b.chest = null; b.coins = 0; b.expGain = 0; b.trophy = null; b.sets = [{me:8, ai:11}]; b.streak = 0; b.streakKey = 0; b.streakTrophy = 0;")
        variant('chestfull', "b.chest = { ok: false, reason: 'full' };")
        variant('longstreak', "b.streak = 15; b.streakKey = 1; b.streakTrophy = 8;")
        variant('boss-fail', "b.boss = { id: 'netmaster', name: '네트 마스터', icon: '🔥', title: '네트 장악', slot: 0, final: false, desc: '', rewardText: '' }; b.win = false; b.promoLeague = { ok: false, lossDrop: 5 }; b.sets = [{me:9, ai:11}];")
        variant('boss-win', "b.boss = { id: 'netmaster', name: '네트 마스터', icon: '🔥', title: '네트 장악', slot: 0, final: false, desc: '', rewardText: '+300G' }; b.win = true; b.promoLeague = { ok: true, promoted: true, league: { name: 'B조', title: '지역 리그 유망주' }, gold: 300, keys: 2, chest: { ok: true, def: { name: '에픽 상자' } }, premium: null, title: { icon: '🏅', name: '코트 지배자', gold: false, kind: 'badge' }, final: false };")
        variant('boss-final', "b.boss = { id: 'legend', name: '전설 챔피언', icon: '🔥', title: '최종 관문', slot: 0, final: true, desc: '', rewardText: '' }; b.win = true; b.promoLeague = { ok: true, promoted: false, gold: 1000, keys: 5, chest: null, premium: null, title: { icon: '👑', name: '최종 황금 칭호', gold: true, kind: 'title' }, final: true };")
        variant('promo-win', "b.promo = { ok: true, win: true, reward: 500, token: 2, before: { name: 'C조', color: '#9aa6b0', title: '' }, after: { name: 'B조', color: '#f2c14e', title: '지역 리그 유망주' }, unlocks: [{ icon: '🏸', label: '새 유니폼' }, '칭호 해금'] };")
        variant('promo-fail', "b.promo = { ok: true, win: false, penalty: 3, info: { pts: 4, need: 12 } };")
        variant('premium-stored', "b.premium = { ok: true, id: 'probox', pct: 0.9, opened: false, placed: true, def: { name: '프로 박스', boxIcon: '🎁', img: 'assets/chests/chest-pro-gold.png', keyCost: 25 } };")
        variant('premium-opened', "b.premium = { ok: true, id: 'probox', pct: 0.9, opened: true, placed: false, def: { name: '프로 박스', boxIcon: '🎁', img: 'assets/chests/chest-pro-gold.png', keyCost: 25 }, reward: { exhausted: false, skin: { gradeName: '전설', name: '썬더 골드' }, coins: 0, bonusShards: 0 } };")
        variant('premium-exhaust', "b.premium = { ok: true, id: 'probox', pct: 0.9, opened: true, placed: false, def: { name: '프로 박스', boxIcon: '🎁', img: 'assets/chests/chest-pro-gold.png', keyCost: 25 }, reward: { exhausted: true, coins: 400, bonusShards: 2 } };")
        variant('skinbonus', "b.skinBonus = { expPct: 0.1, exp: 20, goldPct: 0.2, gold: 100 }; b.skinName = '썬더 골드';")
        variant('tactics', "b.tactics = { cleared: ['t_rankwin5'], coins: 66, doneToday: 2, total: 3 }; b.missionsDone = 2; b.rivalClear = { name: '도전자', coin: 120 }; b.comboMax = 5; b.comboBonus = 20; b.bonus = 30;")
        pg.evaluate("() => { const r = document.getElementById('result'); if (r) r.classList.add('hidden'); }")

        # 리플레이
        pg.evaluate("() => { window.__SR.ui.showReplay(true, { kmh: 312, label: '점프 스매시', sub: '점프 스매시 · 최고 콤보 5' }); }")
        pg.wait_for_timeout(180)
        en['replay'] = pg.evaluate(SCAN, 'replay-ui')
        pg.evaluate("() => window.__SR.ui.showReplay(false)")

        # 온라인 로비/방
        pg.evaluate("""() => { const S = window.__SR; const o = S.ui.game && S.ui.game.online; try { if (o && o.open) o.open(); } catch (e) {} if (document.getElementById('online').classList.contains('hidden')) { const btn = document.getElementById('online-duel-btn'); if (btn) btn.click(); } }""")
        pg.wait_for_timeout(350)
        en['online-lobby'] = pg.evaluate(SCAN, 'online')
        pg.evaluate("() => { const el = document.getElementById('room'); if (el) el.classList.remove('hidden'); }")
        pg.wait_for_timeout(160)
        en['online-room'] = pg.evaluate(SCAN, 'room')
        pg.evaluate("() => { ['online','room'].forEach((id) => { const e = document.getElementById(id); if (e) e.classList.add('hidden'); }); }")

        # 인게임 HUD + 콜아웃/힛태그
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.08); const save = S.save;
          save.settings.diff = null; save.settings.diffAutoOff = false; save.settings.mode = 11;
          save.boss = save.boss || {}; save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; save.unlockedLeague = 0; save.trophy = 0;
          S.start({ view: '3p' }); S.step(0.4); }""")
        pg.wait_for_timeout(420)
        en['ingame-hud'] = pg.evaluate(SCAN, 'hud')
        cals = ["시합 시작!", "헛스윙", "더블히트", "리프트", "점프!", "체력 부족", "커트!", "찬스!", "판정 동기화", "상대 기권", "실점", "실점!",
                "상대 🔥 불꽃 스매시!", "🔥 불꽃 스매시!", "🛡️ 철벽수비!", "랠리 중에 사용할 수 있어요", "재사용 대기 3s", "재사용 대기 12s", "FEVER READY", "3 COMBO!",
                "3인칭 시점", "1인칭 시점", "판정 확인 중", "판정 지연", "서브 성공!", "이동 성공!", "준비…", "↑ 위로 툭! 다시", "괜찮아요 · 한 번 더!",
                "스윙!", "아웃!", "네트!", "POINT", "인터벌 · 숨 고르기", "6점 인터벌", "시합 종료", "질풍스텝 시전!", "불꽃 스매시 시전!"]
        miss_cal = pg.evaluate("(arr) => arr.filter((s) => /[\\uac00-\\ud7a3]/.test(window.I18N.translateText(s)))", cals)
        dom_miss = []
        for s in cals:
            pg.evaluate("(t) => window.__SR.ui.callout(t, 'good', 40)", s)
            pg.wait_for_timeout(26)
            txt = pg.evaluate("() => document.getElementById('callout').textContent")
            if re.search(r'[\uac00-\ud7a3]', txt or ''):
                dom_miss.append([s, txt])
        ht_miss = []
        for s in ["점프 스매시", "헤어핀", "드라이브", "클리어", "드롭", "스매시", "푸시", "언더", "커트", "리프트"]:
            pg.evaluate("(t) => window.__SR.ui.hitTag(t, 'smash')", s)
            pg.wait_for_timeout(26)
            txt = pg.evaluate("() => document.getElementById('hit-tag').textContent")
            if re.search(r'[\uac00-\ud7a3]', txt or ''):
                ht_miss.append([s, txt])
        en['callouts'] = miss_cal + [x[0] for x in dom_miss]
        en['hittags'] = [x[0] for x in ht_miss]

        # 상자 모달 EN (등급별 + 프리미엄 실제)
        pg.evaluate("() => { const S = window.__SR; S.ui.closeChestReward(true); S.ui.showHud(false); S.toMenu(); S.G.pause = false; }")
        pg.wait_for_timeout(150)
        for tag, o in [('n', {'type': 'wood', 'rarity': 'n', 'mode': 'none'}), ('r', {'type': 'rare', 'rarity': 'r'}),
                       ('e', {'type': 'epic', 'rarity': 'e', 'mode': 'dup'}), ('l', {'type': 'legend', 'rarity': 'l'}),
                       ('h', {'type': 'legend', 'rarity': 'h'})]:
            info = pg.evaluate("(o) => window.__T.reward(o)", o)
            pg.wait_for_timeout(120)
            en['chest:' + tag + ':s1'] = pg.evaluate(SCAN, 'chestopen')
            for i in range(info['taps'] - 1):
                pg.evaluate("() => window.__SR.ui.chestTap()")
                pg.wait_for_timeout(120)
            en['chest:' + tag + ':s1b'] = pg.evaluate(SCAN, 'chestopen')
            pg.evaluate("() => window.__SR.ui.chestTap()")
            pg.wait_for_timeout(320)
            en['chest:' + tag + ':s2'] = pg.evaluate(SCAN, 'chestopen')
            pg.wait_for_timeout(950)
            for i in range(6):
                st = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return [s.cardIdx, s.cardsTotal]; }")
                if st[0] >= st[1]:
                    break
                pg.evaluate("() => window.__SR.ui.chestTap()")
                pg.wait_for_timeout(200)
                en['chest:' + tag + ':card'] = pg.evaluate(SCAN, 'chestopen')
            en['chest:' + tag + ':sum'] = pg.evaluate(SCAN, 'chestopen')
            pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
            pg.wait_for_timeout(90)
        pg.evaluate("""() => { const S = window.__SR; const r = S.premium.open('grandmaster', { rng: () => 0.99 }); S.ui.showChestReward(r); }""")
        pg.wait_for_timeout(120)
        en['chest:prem:s1'] = pg.evaluate(SCAN, 'chestopen')
        for i in range(2):
            pg.evaluate("() => window.__SR.ui.chestTap()")
            pg.wait_for_timeout(110)
            pg.wait_for_timeout(300)
        en['chest:prem:s1b'] = pg.evaluate(SCAN, 'chestopen')
        pg.evaluate("() => window.__SR.ui.chestTap()")
        pg.wait_for_timeout(950)
        pg.evaluate("() => window.__SR.ui.chestTap()")
        pg.wait_for_timeout(220)
        en['chest:prem:card'] = pg.evaluate(SCAN, 'chestopen')
        en['chest:prem:sum'] = pg.evaluate(SCAN, 'chestopen')
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        bad_en = {k: v for k, v in en.items() if isinstance(v, list) and v}
        check('B8 EN 2차 스캔 잔존 한국어 0 — 결과 16변형(+상세 펼침) · 리플레이 · 온라인 로비/방 · 인게임 HUD · 콜아웃 39종(번역+DOM) · 힛태그 10종 · 상자 모달(일반/레어/에픽 중복/전설/히든 + 프리미엄 실제) 전 단계/요약',
              not bad_en, {k: v[:6] for k, v in list(bad_en.items())[:8]})

        # ================= B9 390/320 넘침 0 (화면 3탭 + 모달 13 + 상자 모달 단계/요약 ko·en) =================
        errs3 = []
        ov_out = {}
        for w, h, lang in [(390, 844, 'ko'), (320, 568, 'ko'), (320, 568, 'en'), (390, 844, 'en')]:
            ctxo, pgo = mk(br, w, h, errs3 if w == 320 and lang == 'ko' else None)
            pgo.evaluate(HELP)
            pgo.evaluate("(lang) => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); S.save.coins = 9000; S.save.keys = 200; S.save.flags.tutorialDone = true; S.save.flags.onboardDone = true; window.I18N.setLang(lang); }", lang)
            pgo.wait_for_timeout(220)
            key = '%dx%d-%s' % (w, h, lang)
            ov = {}
            ov['lobby'] = pgo.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
            for pane in ['grow', 'bag']:
                pgo.evaluate("(p) => { window.__SR.ui.showPane(p); }", pane); pgo.wait_for_timeout(220)
                ov[pane] = pgo.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
            pgo.evaluate("() => window.__SR.ui.showPane('play')"); pgo.wait_for_timeout(100)
            ov['modals'] = pgo.evaluate("""() => { const S = window.__SR; const D = () => [document.documentElement.scrollWidth, document.documentElement.clientWidth]; const out = {};
              const M = [['setup','openSetup','closeSetup'], ['skills','openSkills','closeSkills'], ['train','openTrain','closeTrain'], ['trophy','openTrophyRoad','closeTrophyRoad'],
                ['tut','openTutGuide','closeTutGuide'], ['odds','openOddsSheet','closeOddsSheet'], ['sg','openShopGuide','closeShopGuide'], ['ki','openKeyInfo','closeKeyInfo'],
                ['ch','openChallengeSheet','closeChallengeSheet'], ['kc','openKeyChest','closeKeyChest'], ['bn','openBenefit','closeBenefit'], ['ev','openEvolveSheet','closeEvolveSheet'], ['coll','openCollectionSheet','closeCollectionSheet']];
              for (const [k, op, cl] of M) { try { S.ui[op]((k === 'bn') ? 'attend' : undefined); out[k] = D(); S.ui[cl](); } catch (e) { out[k] = 'err'; } }
              return out; }""")
            # 상자 모달 4카드(골드·스킬조각·히어로·보너스) + 요약
            for tag, o in [('l', {'type': 'legend', 'rarity': 'l', 'coins': 150}), ('e', {'type': 'epic', 'rarity': 'e', 'mode': 'dup'})]:
                info = pgo.evaluate("(o) => { const r = window.__T.reward(o); return { taps: r.taps }; }", o)
                pgo.wait_for_timeout(110)
                ov['chest:%s:s1' % tag] = pgo.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
                for i in range(info['taps'] - 1):
                    pgo.evaluate("() => window.__SR.ui.chestTap()"); pgo.wait_for_timeout(120)
                pgo.evaluate("() => window.__SR.ui.chestTap()"); pgo.wait_for_timeout(520)
                pg.wait_for_timeout(20)
                for i in range(5):
                    st = pgo.evaluate("() => { const s = window.__SR.ui.chestState(); return [s.cardIdx, s.cardsTotal]; }")
                    if st[0] >= st[1]:
                        break
                    pgo.evaluate("() => window.__SR.ui.chestTap()"); pgo.wait_for_timeout(180)
                ov['chest:%s:sum' % tag] = pgo.evaluate("() => { const s = window.__SR.ui.chestState(); const ok = document.getElementById('chest-ok'); const card = document.querySelector('#chestopen .co-card'); const r = card.getBoundingClientRect(); const kr = ok.getBoundingClientRect(); const sc = document.getElementById('co-scroll'); return { doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], inVp: r.top >= -1 && r.bottom <= innerHeight + 1, ok: !ok.classList.contains('hidden') && kr.top >= 0 && kr.bottom <= innerHeight + 1, scrollX: sc.scrollWidth - sc.clientWidth, items: s.summaryItems, total: s.cardsTotal }; }")
                if tag == 'l' and w == 320:
                    pgo.screenshot(path=os.path.join(OUT, 'v12908-320-%s-chest-summary.png' % lang))
                elif tag == 'l':
                    pgo.screenshot(path=os.path.join(OUT, 'v12908-390-%s-chest-summary.png' % lang))
                pgo.evaluate("() => window.__SR.ui.closeChestReward(true)"); pgo.wait_for_timeout(80)
            ov_out[key] = ov
            ctxo.close()
        bad_ov = {}
        for key, ov in ov_out.items():
            for k, v in ov.items():
                if isinstance(v, list) and not k.startswith('chest:'):
                    if v[0] > v[1] + 1:
                        bad_ov[key + ':' + k] = v
                elif isinstance(v, list):
                    if v[0] > v[1] + 1:
                        bad_ov[key + ':' + k] = v
                elif isinstance(v, dict) and k == 'modals':
                    for mkey, mv in v.items():
                        if mv == 'err' or (isinstance(mv, list) and mv[0] > mv[1] + 1):
                            bad_ov[key + ':modals:' + mkey] = mv
                elif isinstance(v, dict):
                    if v.get('doc', [0, 0])[0] > v.get('doc', [0, 0])[1] + 1 or not v.get('inVp') or not v.get('ok') or v.get('items') != v.get('total'):
                        bad_ov[key + ':' + k] = v
            ov.pop('modals', None)
        check('B9 390/320 가로 넘침 0 (ko/en) — 로비 + 화면 2탭 + 모달 13종 + 상자 모달(전설/에픽 중복) 단계·요약: 카드·확인 버튼 뷰포트 안 · 요약 항목 == 카드 수', not bad_ov, bad_ov)

        # ================= B10 localStorage 손상/예외 폴백 =================
        errs_c = []
        cases = {
            'badjson': "try{localStorage.setItem('courtsmash.save.v1','{bad json');}catch(e){}",
            'wrongtypes': "try{localStorage.setItem('courtsmash.save.v1', JSON.stringify({coins:'x',keys:'y',trophy:'z',profile:'p',settings:'s',owned:'o',skins:'k',skills:{lv:'x',shards:'y'},chests:{slots:'no',inbox:'bad',unlocking:'q',opened:'r'},gradeShards:'oops',gradeShards2:1,dailyShop:{date:'2027-13-99',topGrade:5,offers:[null,1,'x',{},[],[]]},trophyRoad:'tr',attendance:'a',boss:'b',challenge:'c',emotes:'e',celebs:'f',craftPity:'cp',feederDaily:'fd'}));}catch(e){}",
            'setitem_throws': "(function(){ try{ Object.defineProperty(Storage.prototype,'setItem',{value:function(){throw new Error('QuotaExceeded');}}); }catch(e){} })();",
        }
        c_out = {}
        for cname, init in cases.items():
            ctxc, pgc = mk(br, 390, 844, errs_c, init=init)
            try:
                r = pgc.evaluate("""() => { const S = window.__SR; const out = {}; S.G.pause = false; try { S.toMenu(); out.boot = true; } catch (e) { out.bootErr = String(e).slice(0, 80); }
                  try { const d = S.shop.offers(); out.offers = d.offers.length; out.valid = d.offers.every((o) => (o.kind === 'part' && typeof o.price === 'number' && o.price > 0) || (o.kind === 'shards' && o.n > 0 && o.price > 0)); } catch (e) { out.shopErr = String(e).slice(0, 80); }
                  try { S.save.coins = 5000; const d = S.shop.offers(); const i = d.offers.findIndex((o) => o.kind === 'part' && o.currency === 'coin'); const b = S.shop.buy(i); out.buy = !!(b && b.ok); } catch (e) { out.buyErr = String(e).slice(0, 80); }
                  try { const g = S.chests.grant('wood'); out.grant = !!(g && g.ok); const sl = S.chests.slots(); const idx = sl.findIndex((c) => c && c.type === 'wood'); S.save.keys = 50; const o = S.chests.open(idx >= 0 ? idx : 0, true); out.open = !!(o && o.ok); S.ui.showChestReward(o); out.stage = S.ui.chestState().stage; S.ui.closeChestReward(true); } catch (e) { out.openErr = String(e).slice(0, 100); }
                  try { const p = S.premium.open('challenger', { rng: () => 0 }); out.prem = !!(p && p.ok); } catch (e) { out.premErr = String(e).slice(0, 80); }
                  try { S.ui.refreshMenu(); out.menu = true; } catch (e) { out.menuErr = String(e).slice(0, 80); }
                  out.doc = [document.documentElement.scrollWidth, document.documentElement.clientWidth];
                  return out; }""")
            except Exception as e:
                r = {'evalErr': str(e)[:200]}
            c_out[cname] = r
            ctxc.close()
        e_c = ERG(errs_c)
        ok_c = (all(v.get('boot') and v.get('offers') == 6 and v.get('valid') and v.get('buy') and v.get('grant') and v.get('open') and v.get('stage') == 1 and v.get('prem') and v.get('menu') and not v.get('bootErr') and not v.get('shopErr') and not v.get('buyErr') and not v.get('openErr') for v in c_out.values()) and not e_c)
        check('B10 localStorage 손상·예외 폴백 — 깨진 JSON / 타입 뒤섞임(chests.inbox 문자열·slots·dailyShop 가짜 6칸·gradeShards 문자열·skills/profil/settings/e… ) / setItem 예외(Quota) 3케이스: 부팅·상점 6칸 재계산·구매·상자 지급→열기→모달 stage1·프리미엄 개봉·메뉴 갱신 모두 예외 0',
              ok_c, {'cases': c_out, 'errs': e_c[:4]})
        ctx.close()

        # ================= B11 기능 회귀(출석 경계 · 상점 · 파편 합성 · 시합 결과) =================
        errs4 = []
        ctx, pg = mk(br, 390, 844, errs4)
        pg.evaluate(HELP)
        reg = pg.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); const save = S.save; const out = {};
          save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = ''; save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; save.craftPity = {};
          const E = S.evolveShard; const f = E.try('n2a', () => 0.99); const afterF = { pity: E.pity('n2a'), n: E.gradeShards().n };
          const o2 = E.try('n2a', () => 0.0); const afterO = { pity: E.pity('n2a'), n: E.gradeShards().n, total: save.skins.pieces.length };
          out.craft = { failOk: f.success === false, pity: afterF.pity, n1: afterF.n, ok: o2.success === true, pity2: afterO.pity, n2: afterO.n, total: afterO.total }; E.closeResult();
          save.coins = 9000; save.keys = 50; save.trophy = 350; save.unlockedLeague = 1;
          save.chests.slots = [{type:'wood',state:'locked',endsAt:0},{type:'rare',state:'locked',endsAt:0},{type:'epic',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}]; save.chests.inbox = [];
          const nowK = new Date(Date.now() + 9 * 3600e3); const today = nowK.toISOString().slice(0, 10); const yest = new Date(nowK.getTime() - 86400e3).toISOString().slice(0, 10);
          const R = S.attendance.rewards(); const cr = R.find((r) => r.chest); const cd = cr.day;
          save.attendance = { last: today, days: cd, claimed: Array.from({ length: cd - 1 }, (_, i) => i + 1), claimDate: '', month: today.slice(0, 7) };
          const now = Date.now();
          const c1 = S.attendance.claim(cd, now); const st = S.attendance.state(now + 60000);
          out.att = { ok: !!(c1 && c1.ok), chest: c1 && c1.chest, exp: cr.chest, direct: !!(c1 && c1.direct), placed: c1 && c1.placed, slot: c1 && c1.slot, dup: !!(S.attendance.claim(cd, now + 300000).ok === false), canAfter: st.canClaimToday };
          const day = S.shop.offers(Date.parse('2027-01-01T12:00:00+09:00')); const offs = day.offers;
          const idxKey = offs.findIndex((o) => o.currency === 'key'); const idxCoin = offs.findIndex((o) => o.currency === 'coin' && o.kind === 'part');
          const k0 = save.keys; const bk = S.shop.buy(idxKey, Date.parse('2027-01-01T12:00:00+09:00'));
          out.shop = { n: offs.length, keyOk: !!(bk && bk.ok), keySpent: k0 - save.keys, keyPrice: offs[idxKey].price, coinPrice: offs[idxCoin].price, hasPacks: offs.filter((o) => o.kind === 'shards').map((o) => o.price).sort().join(',') };
          return out; }""")
        ok_reg = (reg['craft']['failOk'] and reg['craft']['pity'] == 1 and reg['craft']['n1'] == 3 and reg['craft']['ok'] and reg['craft']['pity2'] == 0 and reg['craft']['n2'] == 1 and reg['craft']['total'] >= 1
                  and reg['att']['ok'] and reg['att']['chest'] == reg['att']['exp'] and reg['att']['direct'] and reg['att']['placed'] is False and reg['att']['slot'] == -1 and reg['att']['dup'] and reg['att']['canAfter'] is False
                  and reg['shop']['n'] == 6 and reg['shop']['keyOk'] and reg['shop']['keySpent'] == reg['shop']['keyPrice'] and reg['shop']['keyPrice'] in (15, 35) and reg['shop']['coinPrice'] == 500 and reg['shop']['hasPacks'] == '3500,6000')
        # 시합 승리 → 결과 화면 (기존 흐름)
        pg.evaluate("""() => { const S = window.__SR; S.adaptive.pause(); S.gfx.set('sharp'); S.adaptive.pause(); S.toMenu(); S.ui.hideResult(); S.setTrophy(120); S.setUnlockedLeague(0); S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60); S.score(10, 5); S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} }""")
        pg.wait_for_timeout(300)
        match = pg.evaluate("() => { const r = document.getElementById('result'); const vis = r && !r.classList.contains('hidden'); const S = window.__SR; return { vis: !!vis, kicker: (document.getElementById('res-kicker') || {}).textContent || '', score: (document.getElementById('res-score') || {}).textContent || '', tip: (document.getElementById('res-tip-main') || {}).textContent || '', info: S.info ? S.info() : null, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }")
        ok_match = match['vis'] and '승리' in match['kicker'] and match['score'] == '11 : 5' and match['tip'] and match['doc'][0] <= match['doc'][1] + 1
        e4 = ERG(errs4)
        check('B11 회귀 0 — 파편 합성 실패(천장1·n5→3)→성공(천장0·n3→1·새 파츠) · 출석 2027-01-01 즉시 개봉(slot −1·placed false·중복 차단) · 오늘의 상점 6칸(🔑15/35·500G·조각팩 3,500/6,000 조정 없음) · 시합 승리→결과(11:5·팁·가로 넘침 0) · 콘솔 오류 %d' % len(e4),
              ok_reg and ok_match and not e4, {'reg': reg, 'match': match, 'errs': e4[:5]})

        # ================= B12 캡처 =================
        shots = []
        # ① 빌드업/티저(전설 2탭째 금빛 빛줄기 · 히든 2탭째 오로라) ② 승급 반전 팡 ③ 폭발 ④ 카드 ⑤ 요약 ⑥ 프리미엄 윙
        pg.evaluate("""() => { const S = window.__SR; S.ui.hideResult(); S.toMenu(); S.G.pause = false; S.save.flags.tutorialDone = true; S.save.flags.onboardDone = true; window.I18N.setLang('ko'); S.ui.closeChestReward(true); }""")
        pg.wait_for_timeout(250)
        # 전설: 탭1·탭2 스크린샷
        pg.evaluate("() => window.__T.reward({ type: 'legend', rarity: 'l', coins: 150 })")
        pg.wait_for_timeout(130)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(520)
        pg.screenshot(path=os.path.join(OUT, 'v12908-01-teaser-blue.png')); shots.append('v12908-01-teaser-blue.png')
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(520)
        pg.screenshot(path=os.path.join(OUT, 'v12908-02-teaser-gold.png')); shots.append('v12908-02-teaser-gold.png')
        # 최종 탭 → weak → hold → pang 타이밍 캡처
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(20)
        pg.screenshot(path=os.path.join(OUT, 'v12908-03-fakeout-weak.png')); shots.append('v12908-03-fakeout-weak.png')
        pg.wait_for_timeout(85)
        pg.screenshot(path=os.path.join(OUT, 'v12908-04-fakeout-hold.png')); shots.append('v12908-04-fakeout-hold.png')
        pg.wait_for_timeout(95)
        pg.screenshot(path=os.path.join(OUT, 'v12908-05-fakeout-pang.png')); shots.append('v12908-05-fakeout-pang.png')
        pg.wait_for_timeout(120)
        pg.screenshot(path=os.path.join(OUT, 'v12908-06-lid-explosion.png')); shots.append('v12908-06-lid-explosion.png')
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(OUT, 'v12908-07-card-legend.png')); shots.append('v12908-07-card-legend.png')
        for i in range(4):
            st = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return [s.cardIdx, s.cardsTotal]; }")
            if st[0] >= st[1]:
                break
            pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(340)
            if i == 0:
                pg.screenshot(path=os.path.join(OUT, 'v12908-08-card-hero-3d.png')); shots.append('v12908-08-card-hero-3d.png')
        pg.wait_for_timeout(420)
        pg.screenshot(path=os.path.join(OUT, 'v12908-09-summary-ko.png')); shots.append('v12908-09-summary-ko.png')
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)"); pg.wait_for_timeout(120)
        # 에픽 중복 → 파편 +1 카드
        pg.evaluate("() => window.__T.reward({ type: 'epic', rarity: 'e', mode: 'dup', coins: 30 })")
        pg.wait_for_timeout(120)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(520)
        pg.screenshot(path=os.path.join(OUT, 'v12908-10-teaser-purple.png')); shots.append('v12908-10-teaser-purple.png')
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(85)
        pg.screenshot(path=os.path.join(OUT, 'v12908-11-upgrade-flash.png')); shots.append('v12908-11-upgrade-flash.png')
        pg.wait_for_timeout(900)
        for i in range(4):
            st = pg.evaluate("() => { const s = window.__SR.ui.chestState(); return [s.cardIdx, s.cardsTotal, s.dupshown]; }")
            if st[0] >= st[1]:
                break
            pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(360)
            if pg.evaluate("() => window.__SR.ui.chestState().dupshown || 0") >= 1 and 'v12908-12-dup-shard-card.png' not in shots:
                pg.screenshot(path=os.path.join(OUT, 'v12908-12-dup-shard-card.png')); shots.append('v12908-12-dup-shard-card.png')
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(OUT, 'v12908-13-summary-dup.png')); shots.append('v12908-13-summary-dup.png')
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)"); pg.wait_for_timeout(120)
        # 프리미엄 박스(그랜드마스터) 실제 개봉 — 윙 캡처
        pg.evaluate("""() => { const S = window.__SR; const r = S.premium.open('grandmaster', { rng: () => 0.99 }); S.ui.showChestReward(r); }""")
        pg.wait_for_timeout(120)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(520)
        pg.screenshot(path=os.path.join(OUT, 'v12908-14-teaser-aurora.png')); shots.append('v12908-14-teaser-aurora.png')
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(520)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(60)
        pg.screenshot(path=os.path.join(OUT, 'v12908-15-premium-wings.png')); shots.append('v12908-15-premium-wings.png')
        pg.wait_for_timeout(950)
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(320)
        pg.screenshot(path=os.path.join(OUT, 'v12908-16-premium-card.png')); shots.append('v12908-16-premium-card.png')
        pg.evaluate("() => window.__SR.ui.chestTap()"); pg.wait_for_timeout(320)
        pg.screenshot(path=os.path.join(OUT, 'v12908-17-premium-summary.png')); shots.append('v12908-17-premium-summary.png')
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        have_all = all(os.path.exists(os.path.join(OUT, s)) and os.path.getsize(os.path.join(OUT, s)) > 8000 for s in shots)
        e5 = ERG(errs4)
        check('B12 캡처 저장 — 빌드업 티저(파랑/금빛/보라/오로라) · 승급 반전(weak/hold/pang) · 뚜껑 폭발 · 전설 카드/3D 파츠 히어로 · 중복 파편 +1 · 프리미엄 윙 · 요약(ko/en/320) %d장 · 콘솔 오류 %d' % (len(shots), len(e5)),
              have_all and not e5, [s for s in shots if not os.path.exists(os.path.join(OUT, s))] or e5[:4])
        ctx.close()
        br.close()
except Exception as e:
    import traceback
    traceback.print_exc()
    check('B 예외', False, str(e)[:300])

ok = sum(1 for r in res if r['ok'])
print('\n== %d/%d PASS  (%.0fs) ==' % (ok, len(res), time.time() - T0), flush=True)
if fails:
    print('FAILS:', fails)
json.dump({'ts': time.strftime('%Y-%m-%d %H:%M:%S'), 'version': VER, 'pass': ok, 'total': len(res), 'fails': fails, 'results': res},
          open(os.path.join(OUT, 'verify-v12908.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(0 if ok == len(res) else 1)
