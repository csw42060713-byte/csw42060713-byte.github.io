# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.03 — ✨ 도감 4/4 세트 완성 보유효과 + 후반 보스(2·3·4) 실전 밸런스 상향 검증."""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9644
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12903'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12903=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.03'
res, fails = [], []
T0 = time.time()
def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok: fails.append(name[:70])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:700]), flush=True)
def ERG(errs): return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]
def read(p): return open(p, encoding='utf-8', errors='ignore').read()

# ================= Z static =================
src_main = read(os.path.join(SRC, 'js/main.js')); src_ui = read(os.path.join(SRC, 'js/ui.js'))
src_i18n = read(os.path.join(SRC, 'js/i18n.js')); src_css = read(os.path.join(SRC, 'css/style.css'))
src_store = read(os.path.join(SRC, 'js/store.js')); src_cfg = read(os.path.join(SRC, 'js/config.js'))
src_ai = read(os.path.join(SRC, 'js/ai.js')); src_prog = read(os.path.join(SRC, 'js/progress.js'))
z1 = all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'),
     os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'badminton-rally-3d/package.json'),
     os.path.join(REPO, 'badminton-rally-3d/sw.js'), os.path.join(REPO, 'badminton-rally-3d/index.html'), os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js')]) \
     and "APP_VER = '%s'" % VER in src_main and ('?v=' + VER) in src_main \
     and '1.29.02' not in src_main and '1.29.02' not in read(os.path.join(DIR, 'index.html')) and '1.29.02' not in read(os.path.join(DIR, 'js/app.min.js'))
check('Z1 버전 1.29.03 통일 — 소스 APP_VER/package/?v= · dist index/sw/app.min · 저장소 원본+court-smash', z1)

z2 = {
  'cfg_bonus': all(s in src_cfg for s in [
    'export const COLLECTION_BONUS = {', "n: { gold: 0.008 }", "a: { stamina: 0.006 }", "r: { speed: 0.007 }", "e: { smash: 0.01 }",
    "l: { smash: 0.02, stamina: 0.015 }", "h: { smash: 0.015, speed: 0.015, stamina: 0.015, gold: 0.02 }",
    'export const COLLECTION_ONLINE_CAP = 0.05', 'export function collectionBonusOf(', 'export function collectionTotals(', 'export function collectionBonusText(', 'export function collectionGradeRuleText(', 'export function collectionTotalsText(']),
  'store_state': ('export function collectionOwnedIds()' in src_store and 'export function collectionState()' in src_store and 'export function takeCollectionToast()' in src_store
    and '_collToastQ.push({ skinId: pi.skinId' in src_store and 'if (have >= SKIN_PART_ORDER.length && save.skins.owned.indexOf(pi.skinId) < 0)' in src_store),
  'main_cap': ('G.collectionApplied = collApplied;' in src_main and 'const cc = (k) => (onlNow ? Math.min(coll[k] || 0, COLLECTION_ONLINE_CAP) : (coll[k] || 0));' in src_main
    and 'moveSpeed: base.moveSpeed * (1 + rb.speed + collApplied.speed),' in src_main and 'smashSpeed: base.smashSpeed * (1 + rb.smash + collApplied.smash),' in src_main
    and 'staminaMax: base.staminaMax * (1 + rb.stamina + collApplied.stamina),' in src_main),
  'main_gold': ('const collGoldPct = (collectionState().gold) || 0;' in src_main and 'collectionGoldPct: collGoldPct,' in src_main
    and '+ ((prog.collectionBonus && prog.collectionBonus.gold) || 0);' in src_main and 'collectionBonus: prog.collectionBonus || null,' in src_main),
  'progress_gold': ('const colGoldPct = Math.max(0, Math.min(1, +res.collectionGoldPct || 0));' in src_prog and 'out.collectionBonus = { goldPct: colGoldPct, gold: collGold };' in src_prog),
  'main_toast': ("toast('🏆 ' + _ct.name + ' 4/4 완성! 보유효과 활성화!')" in src_main and 'const _ct = takeCollectionToast();' in src_main),
  'ui_bar': ('id="bag-coll-bar"' in src_ui and 'data-coll-open="1"' in src_ui and 'collectionTotalsText(collNow)' in src_ui),
  'ui_chip': ("'<span class=\"bs-coll' + (fullSet ? ' on' : '')" in src_ui and "id=\"bsd-coll\"" in src_ui and "collectionBonusText(sk.id)" in src_ui),
  'ui_modal': ('openCollectionSheet() {' in src_ui and "ov.id = 'coll-modal';" in src_ui and 'renderCollectionSheet() {' in src_ui and 'closeCollectionSheet() {' in src_ui
    and 'const colOpen = e.target.closest' in src_ui and "case 'coll-modal'" in src_main),
  'i18n': ('"✨ 도감 보유효과": "✨ Collection Bonus"' in src_i18n and "'✨ Bonus: '" in src_i18n and "Collection bonus active!" in src_i18n and "(\\d+)\\/(\\d+)세트$" in src_i18n),
  'css': ('#menu .bag-coll {' in src_css and '#menu .bag-skin .bs-coll {' in src_css and '#coll-modal > .coll-card {' in src_css and '#menu .bag-coll.has {' in src_css),
  'sr': ('collection: {' in src_main and 'consts: () => ({ bonus: JSON.parse(JSON.stringify(COLLECTION_BONUS))' in src_main),
}
check('Z2 v1.29.03 보유효과 정적 마커 — config 상수·store 상태·main 캡/골드/토스트·ui 바/칩/모달·i18n·css', all(z2.values()), {k: v for k, v in z2.items() if not v})

z3 = {
  'ai_recov': ('const recK = diff.recov != null ? Math.max(0, Math.min(1, +diff.recov)) : 0;' in src_ai and 'target = { x: target.x, z: THREE.MathUtils.clamp(target.z + (this.habitZ || 0), 1.0, 6.6) };' in src_ai),
  'boss2': all(s in src_cfg for s in ["key: 'boss2'", 'recov: 1,', 'aiSpeed: 5.60, aiAccel: 21.0, reaction: 0.09, reach: 1.88,', 'aimErr: 0.24,', 'read: 0.90,', 'aiErrMul: 0.62,', 'missBase: 0.015,', 'staminaDrain: 0.66, staminaMax: 109, staminaRegen: 1.75,']),
  'boss3': all(s in src_cfg for s in ["key: 'boss3'", 'aiSpeed: 5.25, aiAccel: 17.0, reaction: 0.13, reach: 1.85,', 'aimErr: 0.41,', 'read: 0.77,', 'aiErrMul: 0.82,', 'missBase: 0.026,', 'staminaDrain: 0.70, staminaMax: 110, staminaRegen: 1.72,']),
  'boss4': all(s in src_cfg for s in ["key: 'boss4'", 'aiSpeed: 5.42, aiAccel: 19.5, reaction: 0.11, reach: 1.88,', 'aimErr: 0.35,', 'read: 0.85,', 'aiErrMul: 0.75,', 'missBase: 0.021,', 'staminaDrain: 0.72, staminaMax: 130, staminaRegen: 1.72,']),
}
# 보스0/1 · DIFF 4단계는 그대로(회귀 0) — HEAD 와 비교(버전 문자열 치환 정규화)
try:
    prev = 'c6797c3'
    def norm(s): return s.replace('1.29.03', '1.29.02')
    old_cfg = subprocess.check_output(['git', '-C', REPO, 'show', prev + ':badminton-rally-3d/js/config.js']).decode('utf-8', 'replace')
    old_ai = subprocess.check_output(['git', '-C', REPO, 'show', prev + ':badminton-rally-3d/js/ai.js']).decode('utf-8', 'replace')
    def block(src, start, end):
        i = src.index(start); j = src.index(end, i); return src[i:j]
    d_old = block(old_cfg, 'export const DIFF = {', 'export const DIFF_ORDER'); d_new = block(src_cfg, 'export const DIFF = {', 'export const DIFF_ORDER')
    b01_old = block(old_cfg, '  netmaster: {', '  smasher: {') + ''; b01_new = block(src_cfg, '  netmaster: {', '  smasher: {')
    z3['diff_same'] = (norm(d_new) == d_old)
    z3['boss01_same'] = (norm(b01_new) == b01_old)
    # ai.js: recov 블록을 걷어낸 나머지가 HEAD 와 동일해야 (기존 난이도 동작 무변화)
    s_now = src_ai
    i = s_now.index('      if (this.hitDone && shuttle && !shuttle.landed && shuttle.vz < 0) {')
    j = s_now.index('      }\n    }\n    if (this.swinging) {', i) + len('      }\n')
    old_blk = "      if (this.hitDone && shuttle && !shuttle.landed && shuttle.vz < 0) {\n        target = { x: target.x, z: THREE.MathUtils.clamp(target.z + (this.habitZ || 0), 1.0, 6.6) };\n      }\n"
    s_cut = norm(s_now[:i] + old_blk + s_now[j:])
    z3['ai_rest_same'] = (s_cut == old_ai)
except Exception as e:
    z3['diff_err'] = str(e)[:200]
check('Z3 보스 밸런스 정적 — recov 게이트(boss2/3/4 만 recov:1) · 기존 DIFF 4단계·보스0/1·ai.js 나머지 코드 회귀 0', all(z3.values()), z3)


# ---------- Z6 v1.29.03 — 👆 손가락 가이드 수명주기 · 초간단 1줄 설명 · 획득 방법 마커 ----------
src_idx = read(os.path.join(SRC, 'index.html'))
z6 = {
  'dom': ('id="ob-guide"' in src_idx and 'id="tut-tip"' in src_idx and 'id="tut-obtain"' in src_idx and 'id="ob-finger"' in src_idx),
  'ui_finger': ("showObFinger(target, opt) {" in src_ui and 'cancelAnimationFrame(this._obFingerRaf)' in src_ui and 'requestAnimationFrame(loop)' in src_ui
    and "if (!onb || onb.classList.contains('hidden')) { this.hideObFinger(); return; }" in src_ui and 'r.bottom < 8 || r.top > vh() - 8' in src_ui
    and 'clearTimeout(this._obFingerDelay)' in src_ui and "document.addEventListener('pointerdown', () => { if (this._obFingerOn) this.hideObFinger(); }, true);" in src_ui
    and 'this.showTutorialGuide(false); this.hideObFinger();' in src_ui),
  'ui_tips': ("const tp = $('#tut-tip'); if (tp) tp.textContent = st.tip || '';" in src_ui and "const ob = $('#tut-obtain'); if (ob) { ob.textContent = OBTAIN_LINE;" in src_ui
    and "if (g) { g.textContent = tip;" in src_ui and "skinHowToGet, OBTAIN_LINE," in src_ui and "skinHowToGet(sk.id)" in src_ui),
  'cfg_tips': ("tip: '① 동그란 버튼을 밀어서 움직여요!'" in src_cfg and "tip: '② 위로 쓱! 밀어서 서브해요!'" in src_cfg and "tip: '③ 공 오면 화면을 위로 쓱! 밀어요!'" in src_cfg
    and "tip: '④ 높은 공은 아래로 팡! 내려쳐요!'" in src_cfg and 'export const SKIN_HOWTO = {' in src_cfg and 'export const OBTAIN_LINE' in src_cfg and 'export function skinHowToGet(' in src_cfg),
  'main_tips': ("tip: '① 아래 시작 버튼을 눌러요!'" in src_main and "tip: '② 열쇠로 바로 열기! 🔑 열쇠는 출석·15연승·보스에서 받아요!'" in src_main
    and "tip: '③ 여기 가방을 눌러요! 🎒 파츠는 상자·상점에서 받아요!'" in src_main and "tip: '④ 빛나는 라켓을 눌러요! 🎁 상자·상점에서 더 받아요!'" in src_main
    and "tip: '⑤ 새로 받은 파츠의 장착을 눌러요!'" in src_main and "tip: '⑥ 시합 시작을 눌러요! 이기면 골드·상자를 받아요!'" in src_main),
  'i18n_tips': ('"① 동그란 버튼을 밀어서 움직여요!": "① Push the round button to move!"' in src_i18n and '"🔓 획득 방법": "🔓 How to get"' in src_i18n
    and '"⑤ 새로 받은 파츠의 장착을 눌러요!": "⑤ Tap Equip on the new part!"' in src_i18n),
  'css': ('.ob-guide {' in src_css and '#tut-guide .tut-tip {' in src_css and '#tut-guide .tut-obtain {' in src_css and '.bsd-how' in src_css),
}
check('Z6 👆 손가락·설명 배지·획득 안내 — DOM(#ob-guide·#tut-tip·#tut-obtain) · rAF 스크롤 추적·숨김 가드·pointerdown 숨김 · 팁 문구 · ko/en 사전 · css', all(z6.values()), {k: v for k, v in z6.items() if not v})

# 기대 변경 파일 집합 (버전 문자열 치환 + 실제 수정 파일)
try:
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', 'c6797c3', '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html', 'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace('1.29.03', '1.29.02')
        old = subprocess.check_output(['git', '-C', REPO, 'show', 'c6797c3:' + f]).decode('utf-8', 'replace')
        if new != old: real.append(os.path.basename(f))
    expected = {'config.js', 'ai.js', 'store.js', 'progress.js', 'main.js', 'ui.js', 'i18n.js', 'style.css', 'index.html'}
    unexpected = [f for f in real if f not in expected]
    chd = sorted(os.path.basename(f) for f in subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', 'c6797c3', '--', 'court-smash']).decode().split())
    check('Z4 회귀 0 — 기준 c6797c3 대비 실제 변경(버전 문자열 제외) = %s (예상 밖 %s) · dist 변경 %s' % (', '.join(sorted(real)), unexpected, chd),
          not unexpected and set(real) == expected and chd == ['app.min.js', 'i18n.min.js', 'index.html', 'style.min.css', 'sw.js'], {'real': real, 'unexpected': unexpected, 'dist': chd})
except Exception as e:
    check('Z4 회귀 diff', False, str(e)[:200])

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

try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs = []
        ctx, pg = mk(br, 390, 844, errs)
        pg.evaluate("() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); }")

        # ---------- C1 설정 상수·43세트 합계·등급별 규칙 ----------
        c1 = pg.evaluate("""() => { const S = window.__SR; const C = S.collection; const out = {};
          out.consts = C.consts();
          const all = S.skins.skinsPool().map((x) => x.id);
          const ids = S.collection.state().ownedIds || [];
          out.total = all.length;
          // 합계는 완성 세트 id 배열로 직접 계산(config collectionTotals 노출 없음 → 전부 부여 후 state)
          S.save.skins = { owned: [], pieces: [], equippedParts: {} };
          for (const id of all) S.skins.grant(id);
          const st = C.state();
          out.sets = st.sets; out.total42 = st.total; out.sum = { smash: st.smash, speed: st.speed, stamina: st.stamina, gold: st.gold };
          out.byGrade = Object.keys(st.byGrade).reduce((a, k) => { const g = st.byGrade[k]; a[k] = { sets: g.sets, total: g.total, smash: g.smash, speed: g.speed, stamina: g.stamina, gold: g.gold }; return a; }, {});
          out.rules = {}; ['n', 'a', 'r', 'e', 'l', 'h'].forEach((k) => { out.rules[k] = C.ruleOf(k); });
          out.spot = { copperForge: C.bonusOf('copperForge'), blazeRed: C.bonusOf('blazeRed'), frostIce: C.bonusOf('frostIce'), aquaRipple: C.bonusOf('aquaRipple'), thunderGold: C.bonusOf('thunderGold'), champion: C.bonusOf('champion') };
          out.texts = { copperForge: C.textOf('copperForge'), thunderGold: C.textOf('thunderGold'), champion: C.textOf('champion') };
          return out; }""")
        exp_sum = {'smash': 0.12, 'speed': 0.086, 'stamina': 0.138, 'gold': 0.144}
        ok1 = (c1['total'] == 43 and c1['sets'] == 43 and c1['total42'] == 43 and c1['sum'] == exp_sum
               and c1['byGrade']['n'] == {'sets': 13, 'total': 13, 'smash': 0, 'speed': 0, 'stamina': 0, 'gold': 0.104}
               and c1['byGrade']['a'] == {'sets': 13, 'total': 13, 'smash': 0, 'speed': 0, 'stamina': 0.078, 'gold': 0}
               and c1['byGrade']['r'] == {'sets': 8, 'total': 8, 'smash': 0, 'speed': 0.056, 'stamina': 0, 'gold': 0}
               and c1['byGrade']['e'] == {'sets': 5, 'total': 5, 'smash': 0.05, 'speed': 0, 'stamina': 0, 'gold': 0}
               and c1['byGrade']['l'] == {'sets': 2, 'total': 2, 'smash': 0.04, 'speed': 0, 'stamina': 0.03, 'gold': 0}
               and c1['byGrade']['h'] == {'sets': 2, 'total': 2, 'smash': 0.03, 'speed': 0.03, 'stamina': 0.03, 'gold': 0.04}
               and c1['rules'] == {'n': '골드 +0.8%', 'a': '체력 +0.6%', 'r': '이속 +0.7%', 'e': '스매시 +1%', 'l': '스매시 +2% · 체력 +1.5%', 'h': '스매시 +1.5% · 이속 +1.5% · 체력 +1.5% · 골드 +2%'}
               and c1['texts']['copperForge'] == '골드 +0.8%' and c1['texts']['champion'] == '스매시 +1.5% · 이속 +1.5% · 체력 +1.5% · 골드 +2%'
               and c1['spot']['thunderGold']['smash'] == 0.02 and c1['spot']['thunderGold']['stamina'] == 0.015 and c1['spot']['thunderGold']['speed'] == 0
               and c1['spot']['champion']['smash'] == 0.015 and c1['spot']['champion']['speed'] == 0.015 and c1['spot']['champion']['stamina'] == 0.015 and c1['spot']['champion']['gold'] == 0.02
               and c1['texts']['thunderGold'] == '스매시 +2% · 체력 +1.5%')
        check('C1 보유효과 상수·합계 — 43세트 완성 시 스매시 +12% · 이속 +8.6% · 체력 +13.8% · 골드 +14.4% (등급별 6계단·문구 일치)', ok1, c1)

        # ---------- C2 4/4 미달 시 미적용 · 4/4 완성 시 즉시 적용(장착 무관) · 장착 해제해도 유지 ----------
        c2 = pg.evaluate("""() => { const S = window.__SR; const out = {};
          S.save.stats = { stamina: 20, speed: 20, power: 20 }; S.save.profile.level = 100; S.save.evo = 0;
          S.save.racket = { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' };
          S.save.equippedSkin = ''; S.save.skins = { owned: [], pieces: [], equippedParts: {} };
          S.collection.sync();
          out.stats0 = S.collection.stats(); out.app0 = S.collection.applied(); out.state0 = { sets: S.collection.state().sets };
          // 썬더 골드(전설) 3/4 → 효과 없음
          const tg = S.pieces.ofSkin('thunderGold');
          for (const pid of tg.slice(0, 3)) S.pieces.grant(pid);
          S.collection.sync();
          out.pre3 = { sets: S.collection.state().sets, applied: S.collection.applied(), stats: S.collection.stats() };
          // 4번째 파츠 → 4/4 완성(장착은 하지 않음) → 스매시 +2% 체력 +1.5%
          S.pieces.grant(tg[3]);
          S.collection.sync();
          out.post4 = { sets: S.collection.state().sets, applied: S.collection.applied(), stats: S.collection.stats(), equipped: S.save.equippedSkin };
          // 코퍼 포지(일반) 4/4 → 골드 +0.8% 만 (전투 스탯 0)
          for (const pid of S.pieces.ofSkin('copperForge')) S.pieces.grant(pid);
          S.collection.sync();
          out.afterN = { sets: S.collection.state().sets, applied: S.collection.applied(), stats: S.collection.stats() };
          // 장착과 무관: 썬더 골드 풀세트 장착 → 다른 기본 파츠로 교체(사실상 해제) → 보유효과 유지
          S.skins.equip('thunderGold');
          S.collection.sync();
          out.equipped = { appl: S.collection.applied(), stats: S.collection.stats() };
          S.save.racket = { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' };
          S.save.equippedSkin = ''; S.save.skins.equippedParts = {};
          S.collection.sync();
          out.unequipped = { sets: S.collection.state().sets, appl: S.collection.applied(), stats: S.collection.stats() };
          return out; }""")
        ok2 = (c2['pre3']['sets'] == 0 and c2['pre3']['applied'] == {'smash': 0, 'speed': 0, 'stamina': 0, 'gold': 0, 'capped': False}
               and c2['pre3']['stats'] == c2['stats0']
               and c2['post4']['sets'] == 1 and c2['post4']['applied'] == {'smash': 0.02, 'speed': 0, 'stamina': 0.015, 'gold': 0, 'capped': False}
               and c2['post4']['equipped'] == ''
               and abs(c2['post4']['stats']['smashSpeed'] - 93 * 1.02) < 0.01 and abs(c2['post4']['stats']['staminaMax'] - 112 * 1.015) < 0.01 and c2['post4']['stats']['moveSpeed'] == 6.35
               and c2['afterN']['sets'] == 2 and c2['afterN']['applied'] == {'smash': 0.02, 'speed': 0, 'stamina': 0.015, 'gold': 0.008, 'capped': False}
               and c2['afterN']['stats'] == c2['post4']['stats']
               and c2['unequipped']['sets'] == 2 and c2['unequipped']['appl'] == {'smash': 0.02, 'speed': 0, 'stamina': 0.015, 'gold': 0.008, 'capped': False}
               and c2['unequipped']['stats'] == c2['post4']['stats'] and c2['equipped']['stats']['smashSpeed'] > c2['post4']['stats']['smashSpeed'])
        check('C2 4/4 게이팅 — 3/4 미적용(0%) · 4/4 완성 즉시 적용(장착 X) · 일반=골드만/전설=스매시·체력 · 장착 해제해도 유지', ok2, c2)

        # ---------- C3 풀스택 스탯(기준선 vs 43세트) ----------
        c3 = pg.evaluate("""() => { const S = window.__SR; const out = {};
          S.save.stats = { stamina: 20, speed: 20, power: 20 }; S.save.profile.level = 100; S.save.evo = 0;
          S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.save.equippedSkin = '';
          const cc = S.skins.catalog().find((x) => x.id === 'celestialCrown').cfg;
          S.save.racket = { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' };
          S.collection.sync(); out.noRacketBase = S.collection.stats();
          S.save.racket = { body: cc.body, frame: cc.frame, string: cc.string, grip: cc.grip, stencil: cc.stencil, charm: cc.charm, effect: cc.effect, initial: '' };
          S.collection.sync(); out.base0 = { stats: S.collection.stats(), rk: S.racketBonus(), appl: S.collection.applied() };
          for (const id of S.skins.skinsPool().map((x) => x.id)) S.skins.grant(id);
          S.collection.sync(); out.full0 = { stats: S.collection.stats(), appl: S.collection.applied(), sets: S.collection.state().sets };
          return out; }""")
        b0, f0 = c3['base0'], c3['full0']
        ok3 = (c3['noRacketBase'] == {'moveSpeed': 6.35, 'smashSpeed': 93, 'staminaMax': 112}
               and abs(b0['stats']['moveSpeed'] - 6.985) < 0.002 and abs(b0['stats']['smashSpeed'] - 102.3) < 0.01 and abs(b0['stats']['staminaMax'] - 123.2) < 0.01
               and b0['appl'] == {'smash': 0, 'speed': 0, 'stamina': 0, 'gold': 0, 'capped': False}
               and f0['sets'] == 43 and f0['appl'] == {'smash': 0.12, 'speed': 0.086, 'stamina': 0.138, 'gold': 0.144, 'capped': False}
               and abs(f0['stats']['moveSpeed'] - 6.35 * 1.186) < 0.002 and abs(f0['stats']['smashSpeed'] - 93 * 1.22) < 0.01 and abs(f0['stats']['staminaMax'] - 112 * 1.238) < 0.01)
        check('C3 풀스택 스탯 — 최상급 라켓(+10%) 기준선 6.985/102.3/123.2 → 43세트 7.531/113.46/138.656 (이속 +7.8%·스매시 +10.9%·체력 +12.5% 상대 증가)', ok3, c3)

        # ---------- C4 1:1 온라인 +5% 공정 캡 ----------
        c4 = pg.evaluate("""() => { const S = window.__SR; const out = {};
          S.G.online = null; S.toMenu();
          S.G.online = { active: true, role: 'host', peerNick: 'test' };
          S.collection.sync();
          out.online = { appl: S.collection.applied(), stats: S.collection.stats() };
          S.G.online = null; S.collection.sync();
          out.offline = { appl: S.collection.applied(), stats: S.collection.stats() };
          return out; }""")
        on, off = c4['online'], c4['offline']
        ok4 = (on['appl'] == {'smash': 0.05, 'speed': 0.05, 'stamina': 0.05, 'gold': 0.144, 'capped': True}
               and abs(on['stats']['moveSpeed'] - 6.35 * 1.15) < 0.002 and abs(on['stats']['smashSpeed'] - 93 * 1.15) < 0.01 and abs(on['stats']['staminaMax'] - 112 * 1.15) < 0.01
               and off['appl'] == {'smash': 0.12, 'speed': 0.086, 'stamina': 0.138, 'gold': 0.144, 'capped': False}
               and abs(off['stats']['moveSpeed'] - 6.35 * 1.186) < 0.002)
        check('C4 1:1 온라인 공정 캡 — 전투 스탯 보유효과 항목당 +5% 캡(적용 0.05/0.05/0.05 · capped) · 골드 +14.4% 그대로 · 온라인 종료 시 전량 복귀', ok4, c4)

        # ---------- C5 골드 보너스 정산(경기 종료) ----------
        pg.evaluate("""() => { const S = window.__SR; S.G.online = null; S.admin.unlock();
          S.save.boss = S.save.boss || {}; S.save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; S.save.boss.retry = null;
          S.save.unlockedLeague = 0; S.save.trophy = 0; S.save.settings.diff = 'rookie'; S.save.settings.diffAutoOff = true;
          S.save.profile.streak = 3; S.save.chests.slots = [null, null, null, null];
          S.toMenu(); S.step(0.1); S.start({ view: '3p' }); S.step(0.2); S.score(10, 2); S.award('me', 'IN'); for (let i = 0; i < 90; i++) S.tick(1 / 60); }""")
        pg.wait_for_timeout(900)
        c5 = pg.evaluate("""() => { const S = window.__SR; const d = S.ui._lastResultData || {};
          return { ok: !!S.G.match, winner: S.G.match && S.G.match.winner, bonus: d.collectionBonus || null, stats: d.collectionStats || null,
            c: d.coins, m: d.matchCoins, vis: !document.getElementById('result').classList.contains('hidden') }; }""")
        exp_gold = round((c5.get('m') or 0) * 0.144) if c5.get('m') else -1
        ok5 = (c5['winner'] == 'me' and c5['bonus'] and abs(c5['bonus']['goldPct'] - 0.144) < 1e-9 and c5['bonus']['gold'] == exp_gold and c5['bonus']['gold'] > 0
               and c5['stats'] and c5['stats']['gold'] == 0.144 and c5['stats']['smash'] == 0.12 and c5['vis'])
        check('C5 경기 보상 골드 보너스 — 승리 정산에 보유효과 골드 +%d (+14.4%%, 기준 골드 %s) 반영 · 결과 데이터 collectionBonus/Stats 기록' % (c5['bonus']['gold'] if c5.get('bonus') else -1, c5.get('m')), ok5, c5)

        # ---------- C6 UI: 요약 바 · 카드 칩(미완성/완성) · 상세 칩 · 모달 · 뒤로가기 ----------
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.ui.hideResult && S.ui.hideResult();
          S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.save.skinShards = 0;
          for (const pid of S.pieces.ofSkin('copperForge')) S.pieces.grant(pid);
          for (const pid of S.pieces.ofSkin('aquaRipple')) S.pieces.grant(pid);
          for (const pid of S.pieces.ofSkin('thunderGold').slice(0, 3)) S.pieces.grant(pid);
          S.collection.sync(); S.ui.closeCollectionSheet && S.ui.closeCollectionSheet();
          S.ui.showPane('bag'); S.ui.bagTab = 'codex'; S.ui.bagFilter = 'all'; S.ui.bagSelSkin = ''; S.ui.renderBag(); }""")
        pg.wait_for_timeout(500)
        c6 = pg.evaluate("""() => { const S = window.__SR; const bar = document.getElementById('bag-coll-bar');
          const cardT = document.querySelector('.bag-skin[data-skin=\"thunderGold\"] .bs-coll'); const cardC = document.querySelector('.bag-skin[data-skin=\"copperForge\"] .bs-coll');
          return { bar: bar ? { txt: bar.textContent.replace(/\\s+/g, ' ').trim(), sets: (document.getElementById('bag-coll-sets') || {}).textContent, stats: (document.getElementById('bag-coll-stats') || {}).textContent } : null,
            cardT: cardT ? { txt: cardT.textContent, on: cardT.classList.contains('on'), dc: cardT.dataset.coll } : null,
            cardC: cardC ? { txt: cardC.textContent, on: cardC.classList.contains('on'), dc: cardC.dataset.coll } : null }; }""")
        ok6a = (c6['bar'] and c6['bar']['sets'] == '2/43세트' and c6['bar']['stats'] == '스매시 +1% · 이속 +0% · 체력 +0% · 골드 +0.8%' and '도감 보유효과' in c6['bar']['txt']
                and c6['cardT'] == {'txt': '✨ 보유효과: 스매시 +2% · 체력 +1.5%', 'on': False, 'dc': '0'}
                and c6['cardC'] == {'txt': '✨ 보유효과: 골드 +0.8%', 'on': True, 'dc': '1'})
        check('C6a 가방/도감 상단 ✨ 보유효과 요약 바(2/43세트 · 스매시 +1% · 이속 +0% · 체력 +0% · 골드 +0.8%) · 카드 칩: 3/4 회색(on=false) vs 4/4 금색(on=true)', ok6a, c6)
        pg.evaluate("() => { const S = window.__SR; S.ui.bagSelSkin = 'thunderGold'; S.ui.renderBag(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const S = window.__SR; S.ui.bagSelSkin = 'copperForge'; S.ui.renderBag(); }")
        pg.wait_for_timeout(400)
        c6d = pg.evaluate("""() => { const S = window.__SR; const d = document.getElementById('bsd-coll');
          return d ? { on: d.classList.contains('on'), dc: d.dataset.coll, txt: d.textContent.replace(/\\s+/g, ' ').trim() } : null; }""")
        pg.evaluate("() => { const S = window.__SR; S.ui.bagSelSkin = 'thunderGold'; S.ui.renderBag(); }")
        pg.wait_for_timeout(400)
        c6d2 = pg.evaluate("""() => { const d = document.getElementById('bsd-coll'); return d ? { on: d.classList.contains('on'), dc: d.dataset.coll, txt: d.textContent.replace(/\\s+/g, ' ').trim() } : null; }""")
        ok6b = (c6d and c6d['on'] and c6d['dc'] == '1' and '보유효과' in c6d['txt'] and '골드 +0.8%' in c6d['txt'] and '활성' in c6d['txt'] and '4/4 완성 시' not in c6d['txt']
                and c6d2 and (not c6d2['on']) and c6d2['dc'] == '0' and '4/4 완성 시 활성' in c6d2['txt'] and '스매시 +2% · 체력 +1.5%' in c6d2['txt'])
        check('C6b 스킨 상세 시트 보유효과 칩 — 4/4(코퍼 포지)=금색 활성 · 3/4(썬더 골드)=회색 "4/4 완성 시 활성"', ok6b, {'full': c6d, 'part': c6d2})
        # 요약 바 탭 → 모달 열림(실제 클릭)
        pg.evaluate("() => { const S = window.__SR; S.ui.bagSelSkin = ''; S.ui.renderBag(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const b = document.getElementById('bag-coll-bar'); if (b) b.click(); }")
        pg.wait_for_timeout(450)
        c6m = pg.evaluate("""() => { const ov = document.getElementById('coll-modal'); const rows = [...(ov ? ov.querySelectorAll('.coll-row') : [])].map((r) => ({ g: r.dataset.grade, on: r.classList.contains('on'), txt: r.textContent.replace(/\\s+/g, ' ').trim() }));
          return { open: !!ov && !ov.classList.contains('hidden'), opened: !!window.__SR.ui._collOpen, sum: (document.getElementById('coll-sum') || {}).textContent.replace(/\\s+/g, ' ').trim(),
            title: (document.getElementById('coll-title') || {}).textContent, rows: rows }; }""")
        ok6c = (c6m['open'] and c6m['opened'] and c6m['title'] == '✨ 도감 보유효과' and len(c6m['rows']) == 6
                and c6m['sum'].startswith('2/43세트 완성') and '스매시 +1% · 이속 +0% · 체력 +0% · 골드 +0.8%' in c6m['sum']
                and c6m['rows'][0]['g'] == 'n' and c6m['rows'][0]['on'] and '1/13세트' in c6m['rows'][0]['txt'] and '세트당 골드 +0.8%' in c6m['rows'][0]['txt'] and '합계 골드 +0.8%' in c6m['rows'][0]['txt']
                and c6m['rows'][1]['g'] == 'a' and (not c6m['rows'][1]['on']) and '0/13세트' in c6m['rows'][1]['txt'] and '세트당 체력 +0.6%' in c6m['rows'][1]['txt'] and '아직 미완성' in c6m['rows'][1]['txt']
                and c6m['rows'][4]['g'] == 'l' and '세트당 스매시 +2% · 체력 +1.5%' in c6m['rows'][4]['txt'])
        check('C6c 요약 바 탭 → 등급별 상세 모달 — 6등급 행(완성 n/total·세트당·합계/미완성) · 상단 2/43세트 완성·총합', ok6c, c6m)
        # 캡처 2장 (모달 · 390)
        pg.screenshot(path=os.path.join(OUT, 'v12903-collection-modal-390.png'))
        pg.evaluate("() => { window.__SR.ui.closeCollectionSheet(); }")
        pg.wait_for_timeout(300)
        # 뒤로가기 → 모달 닫힘
        c6bk = pg.evaluate("""() => { const S = window.__SR; S.ui.openCollectionSheet(); const before = S.ui._collOpen; const r = S.back.step(); return { before, after: !!S.ui._collOpen, action: r && r.action, top: S.back.state().topModal }; }""")
        check('C6d 보유효과 상세 모달 뒤로가기 → coll-modal 닫힘 처리', c6bk['before'] and (not c6bk['after']) and c6bk['action'] == 'coll-modal', c6bk)

        # ---------- C7 4/4 축하 토스트 ----------
        c7 = pg.evaluate("""() => { const S = window.__SR; S.ui.closeCollectionSheet();
          S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.collection.sync();
          for (const pid of S.pieces.ofSkin('copperForge').slice(0, 3)) S.pieces.grant(pid);
          for (let i = 0; i < 3; i++) S.tick(1 / 60);
          const before = (document.getElementById('toast') || {}).textContent || '';
          S.pieces.grant(S.pieces.ofSkin('copperForge')[3]);
          const q = S.collection.queue().length;
          for (let i = 0; i < 3; i++) S.tick(1 / 60);
          const t1 = (document.getElementById('toast') || {}).textContent;
          for (let i = 0; i < 3; i++) S.tick(1 / 60);
          const q2 = S.collection.queue().length;
          return { before, q, t1, q2 }; }""")
        ok7 = (c7['q'] == 1 and c7['t1'] == '🏆 코퍼 포지 4/4 완성! 보유효과 활성화!' and c7['q2'] == 0)
        check('C7 새 4/4 세트 완성 축하 토스트 — "🏆 코퍼 포지 4/4 완성! 보유효과 활성화!" (1회 · 큐 소진)', ok7, c7)

        # ---------- C8 v1.29.02 회귀 0 — 출석 상자 즉시 개봉 ----------
        c8 = pg.evaluate("""() => { const S = window.__SR; S.ui.closeChestReward(true); S.ui.closeBenefit(); S.ui.closeKeyChest(); S.ui.closeCollectionSheet();
          S.toMenu(); S.save.chests.slots = [null, null, null, null]; S.save.keys = 5; S.save.coins = 1000;
          S.save.attendance = { last: '2027-01-01', days: 10, claimed: [1], claimDate: '', month: '2027-01' };
          S.ui.openBenefit('attend');
          const b = document.querySelector('#bn-attend [data-att-claim]'); const k0 = S.save.keys, c0 = S.save.coins;
          if (b) b.click();
          const vis = (id) => { const e = document.getElementById(id); return !!e && !e.classList.contains('hidden'); };
          return { kd: S.save.keys - k0, cd: S.save.coins - c0, chestopen: vis('chestopen'), benefit: vis('benefit'),
            title: (document.getElementById('chest-title') || {}).textContent, toast: (document.getElementById('toast') || {}).textContent,
            slots: S.save.chests.slots.map((c) => c ? c.type : null), claimed: S.save.attendance.claimed.slice(), keys: S.save.keys }; }""")
        ok8 = (c8['kd'] == 0 and c8['keys'] == 5 and c8['chestopen'] and (not c8['benefit']) and c8['title'] == '일반 상자'
               and c8['toast'] == '📅 2일차 출석 보상! 일반 상자 · 즉시 개봉!' and c8['slots'] == [None, None, None, None] and c8['claimed'] == [1, 2])
        check('C8 v1.29.02 회귀 0 — 출석 2일차 즉시 개봉(슬롯 그대로·🔑 차감 0·#chestopen · 토스트)', ok8, c8)
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); window.__SR.ui.closeBenefit(); }")

        # ---------- C9 ko/en 390 — 영문 잔존 한국어 0 · 가로 넘침 0 · 영문 화면 캡처 ----------
        pg.evaluate("""() => { const S = window.__SR; S.toMenu();
          S.save.skins = { owned: [], pieces: [], equippedParts: {} };
          for (const pid of S.pieces.ofSkin('copperForge')) S.pieces.grant(pid);
          for (const pid of S.pieces.ofSkin('aquaRipple')) S.pieces.grant(pid);
          for (const pid of S.pieces.ofSkin('thunderGold').slice(0, 3)) S.pieces.grant(pid);
          S.collection.sync(); window.I18N.setLang('ko'); S.ui.showPane('bag'); S.ui.bagTab = 'codex'; S.ui.bagSelSkin = ''; S.ui.renderBag(); }""")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { const bar = document.getElementById('bag-coll-bar'); const pane = document.querySelector('.menu-pane[data-pane=\"bag\"]'); if (bar && bar.scrollIntoView) bar.scrollIntoView({ block: 'center' }); }")
        pg.wait_for_timeout(350)
        pg.screenshot(path=os.path.join(OUT, 'v12903-collection-bar-390.png'))
        c9ko = pg.evaluate("""() => { const r = document.documentElement; const bar = document.getElementById('bag-coll-bar');
          return { doc: [r.scrollWidth, r.clientWidth], barOver: bar ? bar.scrollWidth > bar.clientWidth + 1 : null }; }""")
        pg.evaluate("() => { window.I18N.setLang('en'); }")
        pg.wait_for_timeout(600)
        c9en = pg.evaluate("""() => { const root = document.getElementById('bag-body'); const out = []; const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (!/[\\uac00-\\ud7a3]/.test(s)) continue; const e = n.parentElement; if (!e) continue; if (e.closest('.hidden')) continue; const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue; const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue; out.push(s.trim().slice(0, 60)); }
          const bar = document.getElementById('bag-coll-bar'); const r2 = document.documentElement;
          return { kor: [...new Set(out)].slice(0, 30), bar: bar ? bar.textContent.replace(/\\s+/g, ' ').trim() : null, doc: [r2.scrollWidth, r2.clientWidth] }; }""")
        ok9a = (not c9en['kor'] and c9en['bar'] and 'Collection Bonus' in c9en['bar'] and '2/43 sets' in c9en['bar'] and 'Smash +1%' in c9en['bar'] and 'Gold +0.8%' in c9en['bar']
                and c9en['doc'][0] <= c9en['doc'][1] + 1 and c9ko['doc'][0] <= c9ko['doc'][1] + 1 and c9ko['barOver'] is False)
        check('C9a ko→en 도감 보유효과 화면 — 잔존 한국어 0 · "Collection Bonus · 2/43 sets · Smash +1% · Speed +0% · Stamina +0% · Gold +0.8%" · 390 넘침 0', ok9a, {'en': c9en, 'ko': c9ko})
        pg.evaluate("() => { const bar = document.getElementById('bag-coll-bar'); if (bar && bar.scrollIntoView) bar.scrollIntoView({ block: 'start' }); }")
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(OUT, 'v12903-collection-en-390.png'))
        pg.evaluate("() => { window.__SR.ui.openCollectionSheet(); }")
        pg.wait_for_timeout(450)
        c9m = pg.evaluate("""() => { const ov = document.getElementById('coll-modal'); const out = []; const w = document.createTreeWalker(ov, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (/[\\uac00-\\ud7a3]/.test(s)) out.push(s.trim().slice(0, 50)); }
          const c = ov.querySelector('.coll-card'); const r = document.documentElement;
          return { kor: [...new Set(out)], doc: [r.scrollWidth, r.clientWidth], over: c.scrollWidth > c.clientWidth + 1, title: (document.getElementById('coll-title') || {}).textContent,
            txt: ov.textContent.replace(/\\s+/g, ' ').slice(0, 260) }; }""")
        ok9b = (not c9m['kor'] and c9m['doc'][0] <= c9m['doc'][1] + 1 and not c9m['over'] and c9m['title'] == '✨ Collection Bonus' and 'sets complete' in c9m['txt'] and 'Per set' in c9m['txt'])
        check('C9b 영문 상세 모달 — 잔존 한국어 0 · "✨ Collection Bonus" · sets complete / Per set / Total · 390 넘침 0', ok9b, c9m)
        pg.evaluate("() => { window.__SR.ui.closeCollectionSheet(); window.I18N.setLang('ko'); }")
        ctx.close()

        # ---------- C10 320 ko/en 넘침 0 ----------
        ctx3, pg3 = mk(br, 320, 568, errs)
        oks10 = []; det10 = []
        for lg in ('ko', 'en'):
            pg3.evaluate("(l) => { const S = window.__SR; window.I18N.setLang(l); S.admin.unlock(); S.save.skins = { owned: [], pieces: [], equippedParts: {} }; for (const id of S.skins.skinsPool().map((x) => x.id)) S.skins.grant(id); S.collection.sync(); S.G.pause = false; S.toMenu(); S.ui.showPane('bag'); S.ui.bagTab = 'codex'; S.ui.bagSelSkin = 'copperForge'; S.ui.renderBag(); }", lg)
            pg3.wait_for_timeout(500)
            q1 = pg3.evaluate("""() => { const r = document.documentElement; const bar = document.getElementById('bag-coll-bar'); const cards = [...document.querySelectorAll('.bag-skin')].slice(0, 6);
              return { doc: [r.scrollWidth, r.clientWidth], bar: bar ? { w: Math.round(bar.getBoundingClientRect().width), over: bar.scrollWidth > bar.clientWidth + 1 } : null,
                cardChipOver: cards.filter((c) => { const ch = c.querySelector('.bs-coll'); return ch && ch.scrollWidth > ch.clientWidth + 1; }).length }; }""")
            pg3.evaluate("() => { window.__SR.ui.openCollectionSheet(); }")
            pg3.wait_for_timeout(400)
            q2 = pg3.evaluate("""() => { const ov = document.getElementById('coll-modal'); const c = ov.querySelector('.coll-card'); const b = c.getBoundingClientRect(); const r = document.documentElement;
              return { doc: [r.scrollWidth, r.clientWidth], over: c.scrollWidth > c.clientWidth + 1, box: [Math.round(b.x), Math.round(b.right), Math.round(b.bottom)] }; }""")
            pg3.evaluate("() => { window.__SR.ui.closeCollectionSheet(); }")
            oks10.append(q1['doc'][0] <= q1['doc'][1] + 1 and q1['bar'] and not q1['bar']['over'] and q1['cardChipOver'] == 0 and q2['doc'][0] <= q2['doc'][1] + 1 and not q2['over'] and q2['box'][0] >= 0 and q2['box'][1] <= 321)
            det10.append({'lg': lg, 'bag': q1, 'modal': q2})
        check('C10 320×568 ko/en — 보유효과 바·카드 칩·상세 모달 가로 넘침 0', all(oks10), det10)
        ctx3.close()

        # ---------- C11 풀스택 vs 보스4 전설 챔피언 인게임 캡처 ----------
        ctx2, pg2 = mk(br, 390, 844, errs)
        pg2.evaluate("""() => { const S = window.__SR; S.admin.unlock();
          S.save.stats = { stamina: 20, speed: 20, power: 20 }; S.save.profile.level = 100; S.save.evo = 0;
          S.save.skins = { owned: [], pieces: [], equippedParts: {} };
          for (const id of S.skins.skinsPool().map((x) => x.id)) S.skins.grant(id);
          S.skins.equip('celestialCrown'); S.collection.sync();
          S.save.boss = S.save.boss || {}; S.save.boss.cleared = {}; S.save.boss.retry = null; S.save.boss.titles = S.save.boss.titles || [];
          S.save.trophy = 1800; S.save.unlockedLeague = 4; S.G.pause = false;
          S.toMenu(); S.step(0.1); S.boss.start(); }""")
        pg2.wait_for_timeout(300)
        b4 = pg2.evaluate("""() => { const S = window.__SR, G = S.G; for (let i = 0; i < 3; i++) S.tick(1 / 60); S.boss.skipIntro(); S.tick(1 / 60); S.boss.skipIntro(); S.tick(1 / 60);
          if (G.pause) G.pause = false; for (let i = 0; i < 30; i++) S.tick(1 / 60);
          if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('long');
          for (let i = 0; i < 58; i++) S.tick(1 / 60);
          S.render();
          const ap = S.collection.applied(); const st = S.collection.stats();
          return { rival: G.rival && G.rival.name, boss: !!(G.rival && G.rival.boss), phase: G.phase, applied: ap, stats: st, sets: S.collection.state().sets }; }""")
        pg2.wait_for_timeout(500)
        pg2.screenshot(path=os.path.join(OUT, 'v12903-boss4-fullstack-390.png'))
        ok11 = (b4['boss'] and b4['rival'] == '전설 챔피언' and b4['sets'] == 43 and b4['applied']['capped'] is False
                and abs(b4['applied']['smash'] - 0.12) < 1e-9 and abs(b4['applied']['speed'] - 0.086) < 1e-9 and abs(b4['applied']['stamina'] - 0.138) < 1e-9)
        check('C11 풀스택(43세트+최상급 라켓+만렙) vs 보스4 전설 챔피언 인게임 — 보스 매치·보유효과 12/8.6/13.8% 적용·캡처', ok11, b4)
        ctx2.close()


        # ---------- D — 👆 손가락 가이드: '지금 누를 타깃 위에만' · 전환/완료/스크롤/새로고침 후 잔상 0 ----------
        FURL = 'http://127.0.0.1:%d/?v12903=%d&test=1' % (PORT, int(time.time()))
        ctxF = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        ctxF.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pgF = ctxF.new_page()
        pgF.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        pgF.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
        pgF.goto(FURL, wait_until='commit', timeout=60000)
        pgF.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pgF.wait_for_timeout(700)
        pgF.evaluate("() => { try { window.__SR.onboarding.force(); } catch (e) { /* \u001a */ } }")
        pgF.wait_for_timeout(420)
        FS = """() => { const S = window.__SR; const f = S.ui.obFingerState(); const tg = document.getElementById('tut-guide'); const tf = document.getElementById('tut-finger');
          const vis = (e) => { if (!e) return false; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 1; };
          return { f, obStep: (S.onboarding.state() || {}).step, obActive: !!(S.onboarding.state() || {}).active, onbVis: !document.getElementById('onboard').classList.contains('hidden'),
            tutHidden: tg ? tg.classList.contains('hidden') : true, tutFingerVis: vis(tf), padVis: vis(document.getElementById('tut-pad')),
            obFingerVis: vis(document.getElementById('ob-finger')), guideVis: vis(document.getElementById('ob-guide')), guideTxt: (document.getElementById('ob-guide') || {}).textContent || '',
            tutTip: (document.getElementById('tut-tip') || {}).textContent || '', tutObtain: (document.getElementById('tut-obtain') || {}).textContent || '' }; }"""
        d1 = pgF.evaluate(FS)
        pgF.wait_for_timeout(260)
        d1b = pgF.evaluate(FS)
        ok_d1 = (d1['obActive'] and d1['obStep'] == 'intro' and d1b['f']['show'] and d1b['obFingerVis'] and d1b['f']['onbVisible']
                 and d1b['f']['guide'] == '① 아래 시작 버튼을 눌러요!' and d1b['guideVis']
                 and d1b['f']['tgt'] and abs((d1b['f']['rect'][0] + d1b['f']['rect'][2]) / 2 - (d1b['f']['tgt'][0] + d1b['f']['tgt'][2]) / 2) < 26
                 and d1b['f']['rect'][1] <= d1b['f']['tgt'][1] + 6 and not d1b['obFingerVis'] is False and d1b['f']['guideShow'])
        zz = pgF.evaluate("""() => { const f = document.getElementById('ob-finger'); const r = f.getBoundingClientRect(); const cx = Math.round((r.left + r.right) / 2), cy = Math.round((r.top + r.bottom) / 2);
          const stack = document.elementsFromPoint(cx, cy).slice(0, 5).map((e) => (e.id || e.className || e.tagName));
          const chain = []; let e = f; while (e && e !== document.documentElement) { const cs = getComputedStyle(e); chain.push((e.id || e.tagName) + ':' + cs.zIndex + ':' + cs.position + ':' + cs.transform.slice(0, 12)); e = e.parentElement; }
          return { stack, chain, z: getComputedStyle(f).zIndex, rect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)] }; }""")
        pgF.screenshot(path=os.path.join(OUT, '_probe_finger_clip.png'), clip={'x': 180, 'y': 660, 'width': 210, 'height': 184})
        check('D1 신규 설치 온보딩 ① — 손가락이 실제로 누를 #ob-cta(시작 버튼) 바로 위에만 표시 + 1줄 설명 "① 아래 시작 버튼을 눌러요!" [z ' + str(zz.get('stack')[:2]) + ']', ok_d1, {'a': d1, 'b': d1b, 'z': zz})
        pgF.screenshot(path=os.path.join(OUT, 'v12903-finger-guide-390.png'))
        # 누르는 순간 손가락 즉시 숨김(pointerdown) → 튜토리얼 시작
        pgF.evaluate("() => { document.getElementById('ob-cta').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); }")
        pgF.wait_for_timeout(90)
        d2a = pgF.evaluate(FS)
        pgF.evaluate("() => { window.__SR.onboarding.cta(); }")
        pgF.wait_for_timeout(500)
        d2 = pgF.evaluate(FS)
        ok_d2 = ((not d2a['f']['show']) and (not d2a['obFingerVis']) and (not d2a['guideVis'])
                 and d2['obStep'] == 'tutorial' and (not d2['f']['show']) and (not d2['obFingerVis']) and (not d2['onbVis']) and (not d2['tutHidden'])
                 and d2['tutTip'] == '① 동그란 버튼을 밀어서 움직여요!' and '🔑 열쇠 = 출석·15연승·보스에서 받아요!' in d2['tutObtain'])
        check('D2 손가락을 누르는 순간 즉시 숨김 → 튜토리얼 시작: 온보딩 손가락 visible 0 · 튜토리얼 1줄 팁 "① 동그란 버튼을 밀어서 움직여요!" + 재화 안내 1줄', ok_d2, {'press': d2a, 'tut': d2})
        # 튜토리얼 4단계 팁 문구
        tips = []
        for i in range(4):
            pgF.evaluate("(i) => { window.__SR.tutorialStep(i); }", i)
            pgF.wait_for_timeout(160)
            st = pgF.evaluate(FS)
            tips.append(st['tutTip'])
        exp_tips = ['① 동그란 버튼을 밀어서 움직여요!', '② 위로 쓱! 밀어서 서브해요!', '③ 공 오면 화면을 위로 쓱! 밀어요!', '④ 높은 공은 아래로 팡! 내려쳐요!']
        check('D3 튜토리얼 4단계 — 단계마다 번호 붙은 초간단 1줄 팁(#tut-tip) 표시', tips == exp_tips, tips)
        # 튜토리얼 종료 → 가이드·손가락 잔상 0 → 온보딩 2단계(상자) 손가락이 #ob-cta 위에 다시
        pgF.evaluate("() => { window.__SR.tutorialFinish(); }")
        pgF.wait_for_timeout(350)
        d4a = pgF.evaluate(FS)
        pgF.evaluate("() => { window.__SR.onboarding.dialogOk(); }")
        pgF.wait_for_timeout(420)
        d4b = pgF.evaluate(FS)
        ok_d4 = (d4a['tutHidden'] and (not d4a['tutFingerVis']) and (not d4a['padVis']) and (not d4a['f']['show'])
                 and d4b['obStep'] == 'chest' and d4b['f']['show'] and d4b['guideTxt'] == '② 열쇠로 바로 열기! 🔑 열쇠는 출석·15연승·보스에서 받아요!' and d4b['guideVis'])
        check('D4 튜토리얼 완료 직후 — #tut-guide·#tut-finger·pad·#ob-finger 모두 visible 0 · 다음 단계(상자)에서만 손가락+설명 "②" 표시', ok_d4, {'afterFinish': d4a, 'chest': d4b})
        # 상자 열기 → 온보딩 숨김(손가락 0) → 상자 보상 닫기 → 3단계 가방 손가락(#bag-tab)
        pgF.evaluate("() => { window.__SR.onboarding.cta(); }")
        pgF.wait_for_timeout(650)
        d5a = pgF.evaluate(FS)
        pgF.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        pgF.wait_for_timeout(420)
        d5b = pgF.evaluate(FS)
        ok_d5 = ((not d5a['f']['show']) and (not d5a['obFingerVis']) and d5a['obStep'] in ('opening', 'equip')
                 and d5b['obStep'] == 'equip' and d5b['f']['show'] and d5b['guideTxt'] == '③ 여기 가방을 눌러요! 🎒 파츠는 상자·상점에서 받아요!'
                 and d5b['f']['tgt'] and abs((d5b['f']['rect'][0] + d5b['f']['rect'][2]) / 2 - (d5b['f']['tgt'][0] + d5b['f']['tgt'][2]) / 2) < 26)
        check('D5 상자 열기(손가락 0) → 보상 닫기 → 3단계 손가락이 #bag-tab(가방 버튼) 위에 + "③ 여기 가방을 눌러요!"', ok_d5, {'opening': d5a, 'bagbtn': d5b})
        # 스크롤 추적: 4단계(카드) — 타깃이 스크롤돼도 손가락이 따라가고, 화면 밖으로 나가면 숨김
        pgF.evaluate("() => { window.__SR.onboarding.cta(); }")
        pgF.wait_for_timeout(700)
        d6a = pgF.evaluate(FS)
        # 상세 시트(장착 버튼)로: 카드 클릭
        pgF.evaluate("() => { const c = document.querySelector('.bag-skin.ob-gift'); if (c) c.click(); }")
        pgF.wait_for_timeout(500)
        # 사용자가 상세로 스크롤한 상황: 장착 버튼이 화면에 들어오면 그때 손가락이 위에 붙는다
        pgF.evaluate("() => { const d = document.getElementById('bag-skin-detail'); if (d && d.scrollIntoView) d.scrollIntoView({ block: 'center' }); }")
        pgF.wait_for_timeout(350)
        d6b = pgF.evaluate(FS)
        ok_d6 = (d6a['obStep'] == 'bag' and d6a['f']['show'] and d6a['guideTxt'] == '④ 빛나는 라켓을 눌러요! 🎁 상자·상점에서 더 받아요!'
                 and d6b['obStep'] == 'equip-bag' and d6b['f']['show'] and d6b['guideTxt'] == '⑤ 새로 받은 파츠의 장착을 눌러요!'
                 and d6b['f']['tgt'] and abs((d6b['f']['rect'][0] + d6b['f']['rect'][2]) / 2 - (d6b['f']['tgt'][0] + d6b['f']['tgt'][2]) / 2) < 26)
        check('D6 가방 4단계(빛나는 라켓 카드) → 카드 탭 → 5단계(장착 버튼)로 손가락·설명 자동 이동', ok_d6, {'card': d6a, 'equip': d6b})
        # 스크롤 추적 유닛: 손가락 top - 타깃 top 차이가 스크롤 후에도 일정(±2px) · 타깃이 뷰포트 밖이면 숨김
        pgF.wait_for_timeout(250)
        d6s = pgF.evaluate("""() => { const S = window.__SR;
          const tgt = document.querySelector('.bag-piece-row.ob-gift-row [data-piece-eq]') || document.getElementById('bsd-how');
          const f1 = document.getElementById('ob-finger'); const t1 = tgt ? tgt.getBoundingClientRect() : null;
          const d0 = t1 ? parseFloat(f1.style.top) - t1.top : null;
          let sc = tgt; while (sc && sc !== document.body) { const cs = getComputedStyle(sc); if (sc.scrollHeight > sc.clientHeight + 4 && /(auto|scroll)/.test(cs.overflowY)) break; sc = sc.parentElement; }
          if (sc === document.body) sc = null;
          const sc0 = sc ? sc.scrollTop : -1; if (sc) sc.scrollTop = Math.max(0, sc.scrollTop - 180);
          window.__SC6 = sc ? { el: sc.id || sc.className, top: sc.scrollTop } : null;
          return { hasTgt: !!tgt, d0, scId: sc ? (sc.id || sc.className) : null, scBefore: sc0, scAfter: sc ? sc.scrollTop : null, tTop0: t1 ? t1.top : null }; }""")
        pgF.wait_for_timeout(220)
        d6s2 = pgF.evaluate("""() => { const S = window.__SR; const st = S.ui.obFingerState(); const f1 = document.getElementById('ob-finger');
          const tgt = document.querySelector('.bag-piece-row.ob-gift-row [data-piece-eq]'); const t1 = tgt ? tgt.getBoundingClientRect() : null;
          let sc = tgt; while (sc && sc !== document.body) { const cs = getComputedStyle(sc); if (sc.scrollHeight > sc.clientHeight + 4 && /(auto|scroll)/.test(cs.overflowY)) break; sc = sc.parentElement; }
          if (sc === document.body) sc = null;
          return { show: st.show, fTop: parseFloat(f1.style.top) || null, tTop: t1 ? Math.round(t1.top) : null, scTop: sc ? sc.scrollTop : null,
            d: (t1 && f1.style.top) ? parseFloat(f1.style.top) - t1.top : null, vh: window.innerHeight }; }""")
        moved = (d6s['tTop0'] - d6s2['tTop']) if (d6s['tTop0'] is not None and d6s2['tTop'] is not None) else 0
        ok_d6s = (d6s['hasTgt'] and (d6s2['scTop'] or 0) > 0 and ((d6s2['show'] and abs(d6s2['d'] - d6s['d0']) <= 4)
                  or ((not d6s2['show']) and (d6s2['tTop'] < 0 or d6s2['tTop'] > d6s2['vh'] - 8 or d6s2['tTop'] > d6s['tTop0']))))
        check('D6s 스크롤 추적 — 스크롤(%spx 이동)해도 손가락이 타깃을 따라 이동(finger−target 차이 %s→%s) · 타깃이 화면 밖이면 숨김' % (moved, d6s.get('d0'), d6s2.get('d')), ok_d6s, {'a': d6s, 'b': d6s2})
        # 5단계 장착 → 완료 단계 → 시합 시작 → 손가락·가이드 0
        pgF.evaluate("() => { window.__SR.ui.renderBag(); }")
        pgF.wait_for_timeout(250)
        pgF.evaluate("() => { const b = document.querySelector('.bag-piece-row.ob-gift-row [data-piece-eq]') || document.querySelector('#bag-skin-detail [data-piece-eq]'); if (b) b.click(); }")
        pgF.wait_for_timeout(500)
        d7a = pgF.evaluate(FS)
        pgF.evaluate("() => { const st = window.__SR.onboarding.state(); if (st.step === 'done') window.__SR.onboarding.cta(); }")
        pgF.wait_for_timeout(900)
        d7b = pgF.evaluate(FS)
        d7s = pgF.evaluate("() => { const S = window.__SR; const st = S.onboarding.state(); return { step: st.step, flags: st.flags, active: st.active, phase: S.G.phase }; }")
        ok_d7 = (d7a['obStep'] == 'done' and d7a['f']['show'] and d7a['guideTxt'] == '⑥ 시합 시작을 눌러요! 이기면 골드·상자를 받아요!'
                 and (d7s['step'] in (None, 'done')) and d7s['flags']['done'] and d7s['flags']['tutorialDone'] and (not d7s['active'])
                 and (not d7b['f']['show']) and (not d7b['obFingerVis']) and (not d7b['guideVis']) and d7b['tutHidden'] and (not d7b['tutFingerVis']))
        check('D7 온보딩 완료 단계 "⑥ 시합 시작…" → [시합 시작!] 누르면 온보딩 종료 · 손가락/설명/튜토리얼 가이드 visible 0 · flags 완료', ok_d7, {'done': d7a, 'after': d7b, 'st': d7s})
        # 화면 전환(가방/성장/시합/로비) + 새로고침 후 — 손가락 0
        d8 = pgF.evaluate("""() => { const S = window.__SR; const out = {};
          const vis = () => { const f = document.getElementById('ob-finger'); const g = document.getElementById('ob-guide'); const cs = getComputedStyle(f);
            return (cs.display !== 'none' && f.classList.contains('show')) || (g && g.classList.contains('show')); };
          S.toMenu(); out.menu = vis(); S.ui.showPane('bag'); out.bag = vis(); S.ui.showPane('grow'); out.grow = vis(); S.ui.showPane('play'); out.play = vis();
          out.f = S.ui.obFingerState(); out.tutHidden = document.getElementById('tut-guide').classList.contains('hidden'); return out; }""")
        pgF.reload(wait_until='commit', timeout=60000)
        pgF.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pgF.wait_for_timeout(900)
        d9 = pgF.evaluate("""() => { const S = window.__SR; const f = document.getElementById('ob-finger'); const g = document.getElementById('ob-guide');
          const cs = getComputedStyle(f); const tf = document.getElementById('tut-finger');
          const vr = (e) => { if (!e) return false; const r = e.getBoundingClientRect(); const c = getComputedStyle(e); return c.display !== 'none' && c.visibility !== 'hidden' && r.width > 0 && r.height > 1; };
          const st = S.onboarding.state();
          return { show: !!f.classList.contains('show') && cs.display !== 'none', guideShow: !!(g && g.classList.contains('show')), guideHid: !!(g && g.classList.contains('hidden')),
            obFingerVis: vr(f), guideVis: vr(g), onbVis: !document.getElementById('onboard').classList.contains('hidden'), tutHidden: document.getElementById('tut-guide').classList.contains('hidden'),
            tutFinger: vr(tf), newbie: st.newbie, active: st.active, flags: st.flags }; }""")
        ok_d8 = ((not d8['menu']) and (not d8['bag']) and (not d8['grow']) and (not d8['play']) and (not d8['f']['show']) and d8['tutHidden']
                 and (not d9['show']) and (not d9['guideShow']) and d9['guideHid'] and (not d9['onbVis']) and d9['tutHidden'] and (not d9['tutFinger']) and (not d9['obFingerVis']) and (not d9['guideVis'])
                 and (not d9['newbie']) and (not d9['active']) and d9['flags']['done'] and d9['flags']['tutorialDone'])
        check('D8 화면 전환(로비·가방·성장·시합) 후 0 + 새로고침(온보딩 완료 유저) 후 👆 손가락·설명 배지·온보딩 재출현 0', ok_d8, {'panes': d8, 'reload': d9})
        ctxF.close()

        # ---------- D9 🔓 미보유 스킨 탭 → "이건 뭘 하면 얻을 수 있어요?" 1줄 (ko/en) ----------
        ctx9, pg = mk(br, 390, 844, errs)
        pg.evaluate("() => { window.__SR.admin.unlock(); window.__SR.G.pause = false; window.__SR.toMenu(); }")
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.ui.closeCollectionSheet && S.ui.closeCollectionSheet();
          S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.collection.sync(); window.I18N.setLang('ko');
          S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'codex'; S.ui.bagFilter = 'all'; S.ui.bagSelSkin = 'thunderGold'; S.ui.renderBag(); }""")
        pg.wait_for_timeout(500)
        h1 = pg.evaluate("""() => { const S = window.__SR; const out = {};
          const rd = () => { const e = document.getElementById('bsd-how'); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; };
          out.l = rd(); S.ui.bagSelSkin = 'celestialCrown'; S.ui.renderBag(); out.h = rd();
          S.ui.bagSelSkin = 'copperForge'; S.ui.renderBag(); out.n = rd();
          S.ui.bagSelSkin = 'aquaRipple'; S.ui.renderBag(); out.e = rd();
          return out; }""")
        pg.wait_for_timeout(300)
        h1en = pg.evaluate("""() => { const S = window.__SR; window.I18N.setLang('en'); S.ui.bagSelSkin = 'thunderGold'; S.ui.renderBag(); return new Promise((res) => setTimeout(() => { const e = document.getElementById('bsd-how'); res(e ? e.textContent.replace(/\\s+/g, ' ').trim() : null); }, 500)); }""")
        pg.evaluate("() => { window.I18N.setLang('ko'); }")
        ok_d9 = (h1['l'] == '🔓 획득 방법마스터(8%)·선수(20%)·레전드(40%) 상자 · 오늘의 상점(🔑35) · 파편 합성 · 프리미엄 박스'
                 and h1['h'] == '🔓 획득 방법레전드 상자(60%) · 마스터(2%)·선수(5%) 상자 · 그랜드마스터 박스 · 파편 합성'
                 and h1['n'] == '🔓 획득 방법일반·레어 상자 · 오늘의 상점(500G) · 파편 합성'
                 and h1['e'] == '🔓 획득 방법에픽·마스터·선수 상자 · 오늘의 상점(🔑15 확정) · 파편 합성'
                 and h1en and 'How to get' in h1en and "Legend (40%) chests" in h1en)
        check('D9 미보유/미완성 스킨 탭 → 🔓 획득 방법 1줄(전설·히든·일반·에픽 등급별 정확) + 영문 "How to get"', ok_d9, {'ko': h1, 'en': h1en})
        check('C12 콘솔 오류 0 (%d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:4])
        br.close()
except Exception:
    import traceback
    check('EX 예외 없이 전체 시나리오 완주', False, traceback.format_exc()[-700:])

caps = ['v12903-collection-bar-390.png', 'v12903-collection-modal-390.png', 'v12903-collection-en-390.png', 'v12903-boss4-fullstack-390.png']
capd = {c: os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0 for c in caps}
check('Z5 캡처 4장 저장(/workspace/downloads) — bar · modal · en · boss4 fullstack (모두 >20KB)', all(v > 20000 for v in capd.values()), capd)

npass = sum(1 for r in res if r['ok'])
print('\n== v1.29.03 verify: %d/%d PASS ==' % (npass, len(res)), flush=True)
json.dump({'ver': VER, 'pass': npass, 'total': len(res), 'fails': fails, 'results': res}, open(os.path.join(SCR, 'verify-v12903.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
sys.exit(0 if not fails else 1)
