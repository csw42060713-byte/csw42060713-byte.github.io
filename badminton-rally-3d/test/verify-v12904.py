# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.04 — ✨ 등급별 중복 파편 합성 (실패 시 쨍그랑 부서짐 연출 + 확률 UP! · 성공 시 합체 섞광 + 가방 자동 저장 + [바로 장착]/[확인] 팝업)."""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9645
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12904'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12904=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.04'
PREV = '1.29.03'
res, fails = [], []
T0 = time.time()
def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok: fails.append(name[:70])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:800]), flush=True)
def ERG(errs): return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]
def read(p): return open(p, encoding='utf-8', errors='ignore').read()

# ================= Z static =================
src_main = read(os.path.join(SRC, 'js/main.js')); src_ui = read(os.path.join(SRC, 'js/ui.js'))
src_i18n = read(os.path.join(SRC, 'js/i18n.js')); src_css = read(os.path.join(SRC, 'css/style.css'))
src_store = read(os.path.join(SRC, 'js/store.js')); src_cfg = read(os.path.join(SRC, 'js/config.js'))
appmin = read(os.path.join(DIR, 'js/app.min.js')); i18nmin = read(os.path.join(DIR, 'js/i18n.min.js')); cssmin = read(os.path.join(DIR, 'css/style.min.css'))
z1 = all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'),
     os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'badminton-rally-3d/package.json'),
     os.path.join(REPO, 'badminton-rally-3d/sw.js'), os.path.join(REPO, 'badminton-rally-3d/index.html'), os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js')]) \
     and ("const APP_VER = '%s'" % VER) in src_main and ('?v=' + VER) in src_main \
     and PREV not in src_main and PREV not in read(os.path.join(DIR, 'index.html')) and PREV not in appmin and PREV not in i18nmin \
     and ("const VERSION = '%s'" % VER) in read(os.path.join(DIR, 'sw.js')) and ("const VERSION = '%s'" % VER) in read(os.path.join(REPO, 'badminton-rally-3d/sw.js'))
check('Z1 버전 1.29.04 통일 — 소스 APP_VER/package/?v= · dist index/sw/app.min/i18n.min · 저장소 원본+court-smash', z1)

z2 = {
  'recipe': all(s in src_cfg for s in ["{ key: 'n2a', from: 'n', to: 'a', cost: 2, base: 30, step: 5 }", "{ key: 'a2r', from: 'a', to: 'r', cost: 3, base: 25, step: 4 }",
    "{ key: 'r2e', from: 'r', to: 'e', cost: 4, base: 20, step: 3 }", "{ key: 'e2l', from: 'e', to: 'l', cost: 5, base: 15, step: 2 }", "{ key: 'l2h', from: 'l', to: 'h', cost: 6, base: 10, step: 2 }"]),
  'dup1': "export const DUP_SHARDS = { n: 1, a: 1, r: 1, e: 1, l: 1, h: 1 };" in src_cfg and src_cfg.count('shard: 1,') >= 6,
  'grade_keys': "export const GRADE_SHARD_KEYS = ['n', 'a', 'r', 'e', 'l', 'h'];" in src_cfg and 'export const GRADE_SHARD_NAME = ' in src_cfg,
  'no_full_refund': 'SHARD_EVOLVE_FULL' not in src_cfg and 'SHARD_EVOLVE_FULL' not in src_store,
  'tutorial': "export const TUTORIAL_REWARD = { keys: 1, coins: 150, chest: 'wood', gradeShards: { n: 8 } };" in src_cfg,
  'chance_fn': 'return Math.min(100, tier.base + tier.step * Math.max(0, Math.round(pity || 0)));' in src_cfg,
}
check('Z2 config 정적 — 5단계 레시피(2/3/4/5/6 · 30/25/20/15/10 · +5/4/3/2/2) · DUP_SHARDS 전 등급 1 · CHEST_GRADE_BONUS 1 · 환급 로직 제거 · 튜토리얼 일반 파편 8', all(z2.values()), {k: v for k, v in z2.items() if not v})

z3 = {
  'default': "gradeShards: { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 }," in src_store and "craftPity: {}," in src_store and 'skinShards: 0,' in src_store,
  'migrate': ('const legacyShards = Math.max(0, Math.round(num(s.skinShards, 0)));' in src_store and 's.gradeShards.n = Math.max(0, Math.round(num(s.gradeShards.n, 0))) + legacyShards;' in src_store
    and 's.flags.shardsMigrated = true;' in src_store and 's.skinShards = 0;' in src_store and 'const oldPity = (o0 && obj(o0.evolvePity)) ? o0.evolvePity : null;' in src_store and 'if (s.evolvePity) delete s.evolvePity;' in src_store),
  'api': all(s in src_store for s in ['export function gradeShardsSnapshot()', 'export function gradeShardCount(key)', 'export function gradeShardTotal()', 'export function addGradeShard(key, n)', 'export function addGradeShards(map)', 'export function craftPityOf(key)']),
  'info': ('have, shards: have, gradeShards: gs, allOwned, can: have >= t.cost && !allOwned,' in src_store and 'cost: t.cost, need: t.cost, base: t.base, step: t.step, pity, chance, guaranteed: chance >= 100,' in src_store),
  'craft': ('if (!fresh.length) return { ok: false, reason: \'full\', key: t.key, from: t.from, to: t.to, grade: t.from, allOwned: true, gradeShards: gradeShardsSnapshot() };' in src_store
    and 'const have = gradeShardCount(t.from);' in src_store and 'if (have < t.cost) return { ok: false, reason: \'shard\', need: t.cost - have, cost: t.cost, shards: have, grade: t.from, key: t.key };' in src_store
    and 'save.gradeShards[t.from] = have - t.cost;' in src_store and 'save.craftPity[t.key] = Math.min(999, pityBefore + 1);' in src_store and 'save.craftPity[t.key] = 0;' in src_store
    and 'const success = chance >= 100 ? true : roll < chance;' in src_store and 'const pc = fresh[Math.floor(rnd() * fresh.length) % fresh.length];' in src_store and 'const gr = _grantPieceRaw(pc.id);' in src_store),
  'dup_branch': ('save.gradeShards[dGrade] = Math.max(0, Math.round(Number(save.gradeShards[dGrade]) || 0)) + (rolled.dupShards || 1);' in src_store and 'dupShardGrade: dGrade' in src_store
    and 'dupShardGrade: gDef2.key' in src_store and 'save.skinShards = Math.max(0, Math.round(save.skinShards || 0)) + (rolled.dupShards || 0);' not in src_store
    and 'dupShardGrade: (skin && skin.dup) ? (skin.dupShardGrade || \'n\') : \'\',' in src_store and 'gradeShards: gradeShardsSnapshot(),' in src_store),
}
check('Z3 store 정적 — gradeShards/craftPity 기본값 · skinShards→일반 파편 1:1 1회 마이그레이션 · 5단계 allOwned/차감/보정/천장 리셋 · 중복 그 등급 파편 +1', all(z3.values()), {k: v for k, v in z3.items() if not v})

z4 = {
  'modal': ('ev-sum' in src_ui and 'ev-stage' in src_ui and '✨ 등급별 파편' in src_ui and '중복 파츠 1개 = 같은 등급 파편 1개 · 보유 파츠는 절대 사라지지 않아요' in src_ui),
  'rows': (">성공률 ' + pct + '%" in src_ui and "실패 시 +' + t.step + '%" in src_ui and '내 보유</span>' in src_ui and '/ 필요</span>' in src_ui
    and ">모든 ' + t.toName + ' 파츠 완성!" in src_ui and "t.allOwned ? '완성' : (t.can ? '합성' : '파편 부족')" in src_ui and 'data-can="' in src_ui and 'aria-disabled="true"' in src_ui),
  'toast': "toast('중복 ' + nm + ' 파츠를 얻으면 쌓여요!');" in src_ui,
  'fx': all(s in src_ui for s in ['_craftFxStart(key, r) {', "mk('ev-sh half ' + (h ? 'r' : 'l'))", "sp.className = 'ev-spark'", "fl.className = 'ev-flash'", "up.className = 'ev-up'", "core.className = 'ev-core'",
    "up.textContent = '확률 +' + (r.nextChance - r.chance) + '% UP!';", "card.classList.add('ev-win')", "card.classList.add('ev-fail')", 'craftFxState() {', "phase: 'gather'", "phase: 'shatter'"]),
  'result': all(s in src_ui for s in ["ov.id = 'craft-result'", "card.innerHTML = '<div class=\"crs-head\"><div class=\"crs-kicker\">✨ 합성 성공!</div>", "class=\"crs-part\" src=\"' + partIconSrc(pc.skinId, pc.part)",
    "data-craft-equip=\"' + pc.id + '\">바로 장착</button>'", 'data-craft-ok="1">확인</button>', '🎒 가방에 자동 저장됐어요', 'openCraftResult(r) {', 'closeCraftResult() {', 'equipCraftResult(pieceId) {', 'craftResultState() {',
    'const r = equipSkinPiece(pieceId);', 'if (g.applyRacket) g.applyRacket();']),
  'bar': ('const gsNow = gradeShardsSnapshot();' in src_ui and 'const shardNow = gradeShardTotal();' in src_ui and 'data-grade-shards="' in src_ui and '내 파편' in src_ui),
  'dup_card': "sub: dgn + ' 파편 +' + (r.skin.dupShards || 1) + ' · 🪙 +' + (r.skin.dupGold || 0) + ' 전환'" in src_ui,
  'perf': ('this.menuTab !== \'bag\' || this._evolveOpen' in src_ui and 'if (vw0.closeInline) vw0.closeInline();' in src_ui),
  'tutorial': "rw.gradeShards && rw.gradeShards.n" in src_ui and '✨ 일반 파편으로 첫 파편 합성도' in src_ui,
}
check('Z4 ui 정적 — 모달 행(보유/필요·성공률·실패 시 +X%·완성/부족) · 부족 탭 안내 토스트 · 부서짐(반쪽 2×N·스파크·+X% UP! 배지) · 합체 섬광/코어 · 결과 팝업(3D 파츠·바로 장착/확인) · 중복 카드', all(z4.values()), {k: v for k, v in z4.items() if not v})

z5 = {
  'dict': all(s in src_i18n for s in ['"✨ 등급별 파편": "✨ Grade Shards"', '"내 파편": "My shards"', '"내 보유": "Have"', '"/ 필요": "/ Need"', '"확정!": "Guaranteed!"',
    '"✨ 합성 성공!": "✨ Craft Success!"', '"🎒 가방에 자동 저장됐어요": "🎒 Saved to your bag automatically"', '"바로 장착": "Equip Now"', '"🏆 4/4 풀세트 완성!": "🏆 4/4 Full Set Complete!"']),
  'rules': all(s in src_i18n for s in ['[/^성공률 (\\d+)%$/', "[/^실패 시 \\+(\\d+)%$/", '[/^실패 (\\d+)회 보정$/', '[/^(.+) 파츠 (\\d+)\\/(\\d+)$/', '[/^모든 (.+) 파츠 완성!$/', '[/^중복 (.+) 파츠를 얻으면 쌓여요!$/',
    '[/^확률 \\+(\\d+)% UP!$/', "[/^(.+) 파편 \\+(\\d+) · 🪙 \\+(\\d+) 전환$/", '[/^😢 합성 실패… (.+) 파편 (\\d+)개 소모 · 다음 성공률 (\\d+)% \\(\\+(\\d+)% UP!\\)$/']),
}
check('Z5 i18n 정적 — ko/en 사전(등급별 파편·합성 성공·가방 자동 저장·바로 장착·UP 배지 등) + 동적 규칙 9종', all(z5.values()), {k: v for k, v in z5.items() if not v})

z6 = all(s in src_css for s in ['#evolve-modal .ev-gs {', '#evolve-modal .ev-btn.on {', '#evolve-modal .ev-stage {', '#evolve-modal .ev-sh {', '#evolve-modal .ev-sh.half.l i {', '#evolve-modal .ev-spark {',
    '#evolve-modal .ev-flash {', '#evolve-modal .ev-core {', '#evolve-modal .ev-up {', '@keyframes evShake', '#craft-result > .crs-card {', '#craft-result .crs-part {', '#craft-result .crs-btn.equip {'])
check('Z6 css 정적 — 등급 칩·발광 버튼·파편 반쪽/스파크/섬광/코어/UP 배지·흔들림·결과 팝업(카드/3D 파츠/버튼) · min css 반영', z6 and ('#craft-result' in cssmin) and ('ev-sh' in cssmin))

z7 = {
  'main_imports': ('GRADE_SHARD_KEYS, GRADE_SHARD_NAME, shardEvolveChance,' in src_main and 'gradeShardsSnapshot, gradeShardCount, gradeShardTotal, addGradeShard, addGradeShards, craftPityOf, evolveInfo, evolveByShards' in src_main),
  'mig_persist': "if (save.flags && save.flags.shardsMigrated) {" in src_main and 'save.flags.shardsMigrated = false;\n    persist();' in src_main,
  'tutorial': 'if (TUTORIAL_REWARD.gradeShards) addGradeShards(TUTORIAL_REWARD.gradeShards);' in src_main and 'gradeShards: Object.assign({}, TUTORIAL_REWARD.gradeShards || {}), first: true' in src_main,
  'back': "case 'craft-result': if (ui.closeCraftResult) ui.closeCraftResult();" in src_main,
  'sr': all(s in src_main for s in ['addMany: (map) =>', 'fx: () => (ui.craftFxState ? ui.craftFxState() : null),', 'result: () => (ui.craftResultState ? ui.craftResultState() : null),',
    'gradeShardName: Object.assign({}, GRADE_SHARD_NAME),', 'closeResult: () => { try { return ui.closeCraftResult(); } catch (e) { return false; } },']),
}
check('Z7 main 정적 — 새 import · 마이그레이션 즉시 persist · 튜토리얼 일반 파편 8 · 뒤로가기 craft-result · __SR evolveShard(fx/result/addMany/setPity)', all(z7.values()), {k: v for k, v in z7.items() if not v})

# 실제 변경 파일 집합 (버전 문자열 제외) — 예상 밖 파일 0
try:
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', '84bacd8', '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html', 'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace(VER, PREV)
        old = subprocess.check_output(['git', '-C', REPO, 'show', '84bacd8:' + f]).decode('utf-8', 'replace')
        if new != old: real.append(os.path.basename(f))
    expected = {'config.js', 'store.js', 'main.js', 'ui.js', 'i18n.js', 'style.css'}
    unexpected = [f for f in real if f not in expected]
    chd = sorted(os.path.basename(f) for f in subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', '84bacd8', '--', 'court-smash']).decode().split())
    check('Z8 회귀 0 — 기준 84bacd8 대비 실제 변경(버전 문자열 제외) = %s (예상 밖 %s) · dist 변경 %s' % (', '.join(sorted(real)), unexpected, chd),
          not unexpected and set(real) == expected and chd == ['app.min.js', 'i18n.min.js', 'index.html', 'style.min.css', 'sw.js'], {'real': real, 'unexpected': unexpected, 'dist': chd})
except Exception as e:
    check('Z8 회귀 diff', False, str(e)[:200])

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

RESET_EV = """() => { const S = window.__SR; S.ui.closeCraftResult(); S.ui.closeEvolveSheet && S.ui.closeEvolveSheet();
  S.save.gradeShards = { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 }; S.save.craftPity = {}; S.save.skinShards = 0;
  S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.save.equippedSkin = '';
  S.save.racket = { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' };
  S.save.coins = 1000; return true; }"""

try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs = []
        ctx, pg = mk(br, 390, 844, errs)
        pg.evaluate("() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); }")
        pg.evaluate(RESET_EV)

        # ---------- B1 레시피·확률 수지 ----------
        b1 = pg.evaluate("""() => { const S = window.__SR; const B = S.balance(); const P = S.evolveShard.info();
          return { shardEvolve: B.shardEvolve, testChance: B.testChance, dupShards: B.dupShards, keys: B.gradeShardKeys, names: B.gradeShardName,
            info: P.map(t => ({ key: t.key, from: t.from, to: t.to, cost: t.cost, base: t.base, step: t.step, nextToMax: t.nextToMax, total: t.total })) }; }""")
        exp_tbl = [{'key': 'n2a', 'from': 'n', 'to': 'a', 'cost': 2, 'base': 30, 'step': 5}, {'key': 'a2r', 'from': 'a', 'to': 'r', 'cost': 3, 'base': 25, 'step': 4},
                   {'key': 'r2e', 'from': 'r', 'to': 'e', 'cost': 4, 'base': 20, 'step': 3}, {'key': 'e2l', 'from': 'e', 'to': 'l', 'cost': 5, 'base': 15, 'step': 2},
                   {'key': 'l2h', 'from': 'l', 'to': 'h', 'cost': 6, 'base': 10, 'step': 2}]
        ok1 = (b1['shardEvolve'] == exp_tbl and b1['testChance'] == [[30, 35, 100], [25, 29, 100], [20, 23, 100], [15, 17, 100], [10, 12, 100]]
               and b1['dupShards'] == {'n': 1, 'a': 1, 'r': 1, 'e': 1, 'l': 1, 'h': 1} and b1['keys'] == ['n', 'a', 'r', 'e', 'l', 'h']
               and b1['names'] == {'n': '일반', 'a': '고급', 'r': '레어', 'e': '에픽', 'l': '레전드', 'h': '히든'}
               and [t['nextToMax'] for t in b1['info']] == [14, 19, 27, 43, 45] and [t['total'] for t in b1['info']] == [52, 32, 20, 8, 8])
        check('B1 5단계 레시피·확률 정확성 — 일반→고급 2개 30%+5 · 3개 25%+4 · 4개 20%+3 · 5개 15%+2 · 6개 10%+2 · 다음 100%까지 14/19/27/43/45회 · 중복 파편 전 등급 +1 · 대상 파츠 52/32/20/8/8', ok1, b1)

        # ---------- B2 성공률 진행·천장(100%) ----------
        b2 = pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard; const out = { rows: [] };
          for (const t of E.info()) {
            const nt = t.nextToMax;
            E.setPity(t.key, nt - 1); const near = E.info().find(x => x.key === t.key);
            E.setPity(t.key, nt); const ceil = E.info().find(x => x.key === t.key);
            E.setPity(t.key, nt + 3); const over = E.info().find(x => x.key === t.key);
            out.rows.push({ key: t.key, near: [Math.round(near.chance), near.guaranteed], ceil: [Math.round(ceil.chance), ceil.guaranteed], over: [Math.round(over.chance), over.guaranteed] });
          }
          E.info().forEach(t => E.setPity(t.key, 0));
          return out; }""")
        ok2 = all(r['near'][1] is False and r['near'][0] < 100 and r['ceil'] == [100, True] and r['over'] == [100, True] for r in b2['rows'])
        check('B2 실패 보정 천장 — 각 단계 nextToMax-1회차 <100% · nextToMax 회차 정확히 100% 확정 · 초과 누적도 100% 캡', ok2, b2)

        # ---------- B3 중복 당첨 = 그 등급 파편 +1 (일반 n · 레어 r) ----------
        pg.evaluate(RESET_EV)
        b3 = pg.evaluate("""() => { const S = window.__SR; const out = {};
          S.keys.add(5);
          const ra = S.chests.rollSkin('wood', () => 0); S.pieces.grant(ra.pieceId);
          S.chests.grant('wood'); const i1 = S.chests.slots().findIndex(c => c && c.type === 'wood');
          const r1 = S.chests.open(i1, true, { rng: () => 0 });
          out.n = { kind: r1.skinKind, dup: !!(r1.skin && r1.skin.dup), dupShards: r1.skin && r1.skin.dupShards, dupGrade: r1.dupShardGrade, dupName: r1.dupShardName, dupGold: r1.dupGold,
            gs: S.evolveShard.gradeShards(), skinShards: S.save.skinShards, gsField: r1.gradeShards, part: ra.pieceId };
          const rm = S.chests.rollSkin('master', () => 0); S.pieces.grant(rm.pieceId);
          S.chests.grant('master'); const i2 = S.chests.slots().findIndex(c => c && c.type === 'master');
          const r2 = S.chests.open(i2, true, { rng: () => 0 });
          out.r = { kind: r2.skinKind, dup: !!(r2.skin && r2.skin.dup), dupShards: r2.skin && r2.skin.dupShards, dupGrade: r2.dupShardGrade, dupGold: r2.dupGold,
            gs: S.evolveShard.gradeShards(), gsField: r2.gradeShards, rolled: rm.pieceId, rolled2: S.chests.rollSkin('master', () => 0).pieceId };
          return out; }""")
        ok3 = (b3['n']['kind'] == 'dup' and b3['n']['dup'] and b3['n']['dupShards'] == 1 and b3['n']['dupGrade'] == 'n' and b3['n']['dupName'] == '일반' and b3['n']['dupGold'] == 6
               and b3['n']['gs'] == {'n': 1, 'a': 0, 'r': 0, 'e': 0, 'l': 0, 'h': 0} and b3['n']['skinShards'] == 0 and b3['n']['gsField']['n'] == 1
               and b3['r']['kind'] == 'dup' and b3['r']['dupShards'] == 1 and b3['r']['dupGrade'] == 'r' and b3['r']['dupGold'] == 20
               and b3['r']['gs'] == {'n': 1, 'a': 0, 'r': 1, 'e': 0, 'l': 0, 'h': 0} and b3['r']['gsField']['r'] == 1)
        check('B3 중복 당첨 = 그 등급 파편 +1 — 일반 상자 중복 → 일반 파편 +1(🪙+6) · 마스터 상자 레어 중복 → 레어 파편 +1(🪙+20) · skinShards 0 유지 · 다른 등급 파편 불변', ok3, b3)

        # ---------- B4 구버전 skinShards 1:1 무손실 이전 · 재진입 중복 변환 0 ----------
        pg.evaluate("""() => { const S = window.__SR; const s = JSON.parse(JSON.stringify(S.save));
          delete s.gradeShards; delete s.craftPity; delete s.evolvePity;
          s.skinShards = 8; s.evolvePity = { n2a: 2, l2h: 5 };
          s.flags = s.flags || {}; delete s.flags.shardsMigrated;
          localStorage.setItem('courtsmash.save.v1', JSON.stringify(s)); }""")
        pg.reload(wait_until='commit', timeout=60000)
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(700)
        m1 = pg.evaluate("""() => { const S = window.__SR; const ls = JSON.parse(localStorage.getItem('courtsmash.save.v1') || '{}');
          return { gs: S.evolveShard.gradeShards(), skinShards: S.save.skinShards, pity: { n2a: S.evolveShard.pity('n2a'), l2h: S.evolveShard.pity('l2h'), a2r: S.evolveShard.pity('a2r') },
            evolvePity: S.save.evolvePity === undefined ? null : S.save.evolvePity, lsSkinShards: ls.skinShards, lsGs: ls.gradeShards, lsPity: ls.craftPity,
            info: S.evolveShard.info().map(t => [t.key, Math.round(t.chance), t.pity]) }; }""")
        ok4a = (m1['gs'] == {'n': 8, 'a': 0, 'r': 0, 'e': 0, 'l': 0, 'h': 0} and m1['skinShards'] == 0
                and m1['pity'] == {'n2a': 2, 'l2h': 5, 'a2r': 0} and m1['evolvePity'] is None
                and m1['lsSkinShards'] == 0 and m1['lsGs'] is not None and m1['lsGs']['n'] == 8 and m1['lsPity']['n2a'] == 2 and m1['lsPity']['l2h'] == 5
                and [t[1] for t in m1['info']] == [40, 25, 20, 15, 20])
        pg.reload(wait_until='commit', timeout=60000)
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(600)
        m2 = pg.evaluate("() => ({ gs: window.__SR.evolveShard.gradeShards(), skinShards: window.__SR.save.skinShards, pity: window.__SR.evolveShard.pity('n2a') })")
        pg.evaluate("""() => { const S = window.__SR; const s = JSON.parse(JSON.stringify(S.save));
          s.gradeShards = { n: 3, a: 2, r: 0, e: 0, l: 0, h: 0 }; s.skinShards = 5; s.craftPity = { n2a: 1 };
          localStorage.setItem('courtsmash.save.v1', JSON.stringify(s)); }""")
        pg.reload(wait_until='commit', timeout=60000)
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(600)
        m3 = pg.evaluate("() => ({ gs: window.__SR.evolveShard.gradeShards(), skinShards: window.__SR.save.skinShards, pity: window.__SR.evolveShard.pity('n2a') })")
        ok4 = (ok4a and m2['gs']['n'] == 8 and m2['skinShards'] == 0 and m2['pity'] == 2
               and m3['gs'] == {'n': 8, 'a': 2, 'r': 0, 'e': 0, 'l': 0, 'h': 0} and m3['skinShards'] == 0 and m3['pity'] == 1)
        check('B4 구버전 skinShards 무손실 1회 이전 — 8 → 일반 파편 8 · skinShards 0 정리 · evolvePity→craftPity 승계(40%/20%) · 재진입 시 8 유지(중복 변환 0) · 남은 skinShards 5 + n3 → n8', ok4, {'m1': m1, 'm2': m2, 'm3': m3})

        pg.evaluate("() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); }")
        pg.evaluate(RESET_EV)
        pg.wait_for_timeout(200)

        # ---------- B5 실패 연출 + 파편 차감·보정·라켓 유지 ----------
        pg.evaluate("""() => { const S = window.__SR; S.save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; S.save.craftPity = {};
          S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'owned'; S.ui.bagSelSkin = ''; S.ui.renderBag(); window.__pre = JSON.stringify({ rk: S.save.racket, pieces: S.save.skins.pieces }); }""")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const b = document.querySelector('#bag-shard-bar [data-evolve-open]'); if (b) b.click(); }")
        pg.wait_for_timeout(350)
        b5 = pg.evaluate("""() => { const S = window.__SR; const out = {};
          out.open0 = !!document.getElementById('evolve-modal') && !document.getElementById('evolve-modal').classList.contains('hidden') && !!S.ui._evolveOpen;
          out.bar = (document.getElementById('bag-shard-bar') || {}).textContent;
          out.rows0 = [...document.querySelectorAll('#ev-list .ev-row')].map(x => ({ key: x.dataset.ev, can: x.dataset.can, have: x.dataset.have, need: x.dataset.need, chance: x.dataset.chance, txt: x.textContent.replace(/\\s+/g, ' ').trim() }));
          const r = S.ui.evolveTap('n2a', { rng: () => 0.999 });
          out.r = { ok: r.ok, success: r.success, chance: r.chance, cost: r.cost, from: r.from, grade: r.grade, shards: r.shards, nextChance: r.nextChance, step: r.step, pity: r.pity, gs: r.gradeShards };
          out.fx = S.evolveShard.fx();
          out.toast = (document.getElementById('toast') || {}).textContent;
          out.gs = S.evolveShard.gradeShards(); out.pity = S.evolveShard.pity('n2a');
          out.keep = (window.__pre === JSON.stringify({ rk: S.save.racket, pieces: S.save.skins.pieces }));
          out.row1 = (() => { const x = document.querySelector('#ev-list .ev-row[data-ev="n2a"]'); return x ? { chance: x.dataset.chance, have: x.dataset.have, txt: x.textContent.replace(/\\s+/g, ' ').trim() } : null; })();
          out.resOpen = S.evolveShard.result().open;
          return out; }""")
        exp_fx = [{'key': 'n2a', 'can': '1', 'have': '5', 'need': '2', 'chance': '30'}, {'key': 'a2r', 'can': '1', 'have': '4', 'need': '3', 'chance': '25'},
                  {'key': 'r2e', 'can': '0', 'have': '0', 'need': '4', 'chance': '20'}, {'key': 'e2l', 'can': '0', 'have': '0', 'need': '5', 'chance': '15'}, {'key': 'l2h', 'can': '0', 'have': '1', 'need': '6', 'chance': '10'}]
        ok5 = (b5['open0'] and '내 파편' in (b5['bar'] or '') and [{k: x[k] for k in ('key', 'can', 'have', 'need', 'chance')} for x in b5['rows0']] == exp_fx
               and all(k in b5['rows0'][0]['txt'] for k in ['일반', '고급', '성공률 30%', '실패 시 +5%', '내 보유 5 / 필요 2', '고급 파츠 0/52', '합성'])
               and b5['r']['ok'] and b5['r']['success'] is False and b5['r']['chance'] == 30 and b5['r']['cost'] == 2 and b5['r']['nextChance'] == 35 and b5['r']['step'] == 5 and b5['r']['pity'] == 1
               and b5['gs'] == {'n': 3, 'a': 4, 'r': 0, 'e': 0, 'l': 1, 'h': 2} and b5['pity'] == 1 and b5['keep']
               and b5['fx']['result'] == 'fail' and b5['fx']['failClass'] and b5['fx']['halves'] == 4 and b5['fx']['sparks'] == 6 and b5['fx']['up'] == '확률 +5% UP!'
               and b5['fx']['stageNodes'] == 12 and b5['fx']['busyClass'] and b5['fx']['evolving'] and b5['fx']['phase'] == 'shatter'
               and b5['toast'] == '😢 합성 실패… 일반 파편 2개 소모 · 다음 성공률 35% (+5% UP!)'
               and b5['row1']['chance'] == '35' and b5['row1']['have'] == '3' and '실패 1회 보정' in b5['row1']['txt']
               and (b5['resOpen'] is False))
        check('B5 합성 실패 — 일반 파편 2 차감(5→3) · 보정 +5% UP!(30→35%) · 기존 라켓·파츠 유지 · 부서짐 연출(반쪽 4·스파크 6·"확률 +5% UP!"·ev-fail·shake 노드 12) · 행 갱신(성공률 35%·실패 1회 보정) · 토스트', ok5, b5)
        pg.wait_for_function("() => window.__SR.evolveShard.fx().evolving === false", timeout=15000)

        # 실패 순간 고정 캡처
        pg.evaluate("""() => { const S = window.__SR; S.ui.closeEvolveSheet(); S.save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; S.save.craftPity = {};
          S.ui.showPane('bag'); S.ui.renderBag(); S.ui.openEvolveSheet(); }""")
        pg.wait_for_timeout(300)
        pg.evaluate("""() => { const S = window.__SR; S.ui.evolveTap('a2r', { rng: () => 0.999 });
          clearTimeout(S.ui._evTimer); clearTimeout(S.ui._evUpTimer); S.ui._evTimer = 0; S.ui._evUpTimer = 0;
          document.getAnimations().filter(a => a.effect && a.effect.target && a.effect.target.closest && a.effect.target.closest('#evolve-modal')).forEach((a) => { try { a.pause(); a.currentTime = 500; } catch (e) {} }); }""")
        pg.wait_for_timeout(150)
        pg.screenshot(path=os.path.join(OUT, 'v12904-craft-fail-390.png'))
        b5shot = pg.evaluate("""() => { const S = window.__SR; const stage = document.getElementById('ev-stage');
          const up = stage.querySelector('.ev-up'); const sh = [...stage.querySelectorAll('.ev-sh')]; const sp = [...stage.querySelectorAll('.ev-spark')];
          const out = { upTxt: up ? up.textContent : '', upOp: up ? +getComputedStyle(up).opacity : 0, sh: sh.length, sparks: sp.length,
            failClass: document.querySelector('#evolve-modal .ev-card').classList.contains('ev-fail') };
          document.getAnimations().forEach((a) => { try { a.cancel(); } catch (e) {} });
          stage.innerHTML = ''; document.querySelector('#evolve-modal .ev-card').classList.remove('ev-fail', 'ev-busy'); S.ui._evolving = false; S.ui._craftFx = null;
          S.ui.closeEvolveSheet(); return out; }""")
        check('B5c 실패 연출 캡처 — v12904-craft-fail-390.png (고급→레어 부서진 파편 %d조각·스파크 %d개·UP 배지 "%s" opacity %.1f·흔들림 클래스)' % (b5shot['sh'], b5shot['sparks'], b5shot['upTxt'], b5shot['upOp']),
              b5shot['upTxt'] == '확률 +4% UP!' and b5shot['upOp'] > 0.5 and b5shot['sh'] == 6 and b5shot['sparks'] == 6 and b5shot['failClass'], b5shot)

        # ---------- B6 5단계 전수 실패: 차감·보정 +5/4/3/2/2 ----------
        b6 = pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard; const out = [];
          const keys = ['n2a', 'a2r', 'r2e', 'e2l', 'l2h']; const expStep = [5, 4, 3, 2, 2]; const expBase = [30, 25, 20, 15, 10];
          for (let i = 0; i < keys.length; i++) {
            S.save.gradeShards = { n: 10, a: 10, r: 10, e: 10, l: 10, h: 10 }; S.save.craftPity = {};
            const before = Object.assign({}, S.save.gradeShards); const own0 = S.pieces.owned().length;
            const t0 = E.info().find(x => x.key === keys[i]);
            const r = E.try(keys[i], () => 0.999);
            const gs = E.gradeShards();
            const fromDec = gs[t0.from] === before[t0.from] - t0.cost;
            const othersSame = ['n', 'a', 'r', 'e', 'l', 'h'].every(k => k === t0.from || gs[k] === before[k]);
            out.push({ key: keys[i], ok: r.ok, success: r.success, chance: r.chance, base: expBase[i], nextChance: r.nextChance, step: r.step, delta: r.nextChance - r.chance,
              expStep: expStep[i], fromDec, othersSame, pity: E.pity(keys[i]), ownedSame: S.pieces.owned().length === own0, cost: r.cost });
          }
          return out; }""")
        ok6 = all(x['ok'] and x['success'] is False and x['chance'] == x['base'] and x['nextChance'] == x['base'] + x['expStep'] and x['delta'] == x['expStep'] and x['step'] == x['expStep']
                  and x['fromDec'] and x['othersSame'] and x['pity'] == 1 and x['ownedSame'] for x in b6)
        check('B6 5단계 실패 전수 — 일반→고급 +5 · 고급→레어 +4 · 레어→에픽 +3 · 에픽→전설 +2 · 전설→히든 +2 · 해당 등급 파편만 cost 만큼 차감 · 다른 등급 불변 · 보유 파츠 수 불변', ok6, b6)

        # ---------- B7 천장 100% 확정 성공 + 천장 리셋 ----------
        pg.evaluate(RESET_EV)
        b7 = pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard; const out = {};
          S.save.gradeShards = { n: 4, a: 0, r: 0, e: 0, l: 8, h: 0 };
          E.setPity('n2a', 14); E.setPity('l2h', 45);
          out.infoN = (() => { const t = E.info().find(x => x.key === 'n2a'); return [Math.round(t.chance), t.guaranteed]; })();
          out.infoL = (() => { const t = E.info().find(x => x.key === 'l2h'); return [Math.round(t.chance), t.guaranteed]; })();
          const rn = E.try('n2a', () => 0.999);
          out.n = { ok: rn.ok, success: rn.success, chance: rn.chance, roll: rn.roll, pity: rn.pity, piece: rn.piece && { id: rn.piece.id, rarity: rn.piece.rarity }, gsN: E.shards('n') };
          const rl = E.try('l2h', () => 0.999);
          out.l = { ok: rl.ok, success: rl.success, chance: rl.chance, roll: rl.roll, pity: rl.pity, piece: rl.piece && { id: rl.piece.id, rarity: rl.piece.rarity }, gsL: E.shards('l') };
          out.owned = S.pieces.owned();
          return out; }""")
        ok7 = (b7['infoN'] == [100, True] and b7['infoL'] == [100, True] and b7['n']['ok'] and b7['n']['success'] and b7['n']['chance'] == 100 and b7['n']['roll'] == 99.9
               and b7['n']['pity'] == 0 and b7['n']['piece']['rarity'] == 'a' and b7['n']['gsN'] == 2
               and b7['l']['ok'] and b7['l']['success'] and b7['l']['chance'] == 100 and b7['l']['pity'] == 0 and b7['l']['piece']['rarity'] == 'h' and b7['l']['gsL'] == 2
               and b7['n']['piece']['id'] in b7['owned'] and b7['l']['piece']['id'] in b7['owned'])
        check('B7 100% 천장 — 일반 14회차·전설 45회차 성공률 100% 확정(주사위 0.999도 성공) · 성공 후 천장 0 리셋 · 상위 등급 미보유 파츠 지급 · 파편 차감', ok7, b7)

        # ---------- B8 성공 연출 → 결과 팝업(3D 파츠 클로즈업 · 자동 저장 · [바로 장착]/[확인]) ----------
        pg.evaluate(RESET_EV)
        pg.evaluate("""() => { const S = window.__SR; S.save.gradeShards = { n: 5, a: 3, r: 0, e: 0, l: 0, h: 0 }; S.save.craftPity = { n2a: 2 };
          S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'owned'; S.ui.bagSelSkin = ''; S.ui.renderBag(); S.ui.openEvolveSheet(); }""")
        pg.wait_for_timeout(300)
        b8 = pg.evaluate("""() => { const S = window.__SR; const out = {};
          const freshA = S.pieces.all().filter(p => p.rarity === 'a' && !S.pieces.ownedOf(p.id));
          const r = S.ui.evolveTap('n2a', { rng: () => 0 });
          out.fresh0 = freshA[0].id; out.freshN = freshA.length;
          out.r = { ok: r.ok, success: r.success, chance: r.chance, cost: r.cost, shards: r.shards, pity: r.pity, nextChance: r.nextChance, piece: r.piece && { id: r.piece.id, rarity: r.piece.rarity, skinId: r.piece.skinId, part: r.piece.part, name: r.piece.name, owned: r.piece.owned, total: r.piece.total, fullSet: r.piece.fullSet } };
          out.fx = S.evolveShard.fx();
          out.ownedNow = S.pieces.owned();
          out.lsHas = (localStorage.getItem('courtsmash.save.v1') || '').indexOf(r.piece.id) >= 0;
          out.gs = S.evolveShard.gradeShards(); out.pityNow = S.evolveShard.pity('n2a');
          out.popupNow = S.evolveShard.result().open;
          return out; }""")
        ok8a = (b8['r']['ok'] and b8['r']['success'] and b8['r']['chance'] == 40 and b8['r']['cost'] == 2 and b8['r']['shards'] == 3 and b8['r']['pity'] == 0 and b8['r']['nextChance'] == 30
                and b8['r']['piece']['id'] == b8['fresh0'] and b8['r']['piece']['rarity'] == 'a' and b8['r']['piece']['owned'] == 1 and b8['r']['piece']['total'] == 4
                and b8['r']['piece']['id'] in b8['ownedNow'] and b8['lsHas'] and b8['gs']['n'] == 3 and b8['pityNow'] == 0
                and b8['fx']['result'] == 'success' and b8['fx']['winClass'] and b8['fx']['flash'] and b8['fx']['shards'] == 2 and b8['fx']['phase'] == 'gather' and b8['fx']['evolving'])
        check('B8a 합성 성공 — 40%% 판정 성공 · 일반 파편 2 차감(5→3) · 천장 0 리셋 · 미보유 고급 파츠 "%s" 지급 · 가방 자동 저장(localStorage persist) · 합체 연출(파편 2·섬광·ev-win)' % b8['r']['piece']['id'], ok8a, b8)
        pg.wait_for_function("() => window.__SR.evolveShard.result().open === true", timeout=15000)
        pg.wait_for_timeout(300)
        b8b = pg.evaluate("""() => { const S = window.__SR; const r = S.evolveShard.result(); const ov = document.getElementById('craft-result'); const card = ov.querySelector('.crs-card');
          return { r, stageChildren: document.getElementById('ev-stage').children.length, cardOver: card.scrollWidth > card.clientWidth + 1, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
        ok8b = (b8b['r']['open'] and b8b['r']['title'] == b8['r']['piece']['name'] and '/assets/parts/' in b8b['r']['img'] and b8['r']['piece']['skinId'] in b8b['r']['img']
                and ('_' + b8['r']['piece']['part'] + '.webp') in b8b['r']['img'] and ('v=' + VER) in b8b['r']['img'] and b8b['r']['imgLoaded']
                and b8b['r']['equipTxt'] == '바로 장착' and b8b['r']['okTxt'] == '확인'
                and all(s in b8b['r']['txt'] for s in ['합성 성공!', '고급 2등급', 'NEW!', '1/4 파츠', '가방에 자동 저장됐어요', '바로 장착', '확인'])
                and b8b['stageChildren'] == 0 and not b8b['cardOver'] and b8b['doc'][0] <= b8b['doc'][1] + 1)
        check('B8b 결과 팝업 — 새 3D 파츠 클로즈업(assets/parts/%s) 로드 · "%s" · 고급 2등급 NEW! · 1/4 파츠 · "가방에 자동 저장됐어요" · [바로 장착]/[확인]' % (b8b['r']['img'].split('/')[-1], b8b['r']['title']), ok8b, b8b)
        pg.screenshot(path=os.path.join(OUT, 'v12904-craft-success-390.png'))
        pid = b8['r']['piece']['id']; part = b8['r']['piece']['part']; pname = b8['r']['piece']['name']
        b8c = pg.evaluate("""(pid) => { const S = window.__SR; const before = { eq: JSON.stringify(S.save.skins.equippedParts), rk: JSON.stringify(S.save.racket) };
          const b = document.querySelector('#craft-result [data-craft-equip]'); if (b) b.click();
          return { before, after: { eq: S.save.skins.equippedParts, rk: S.save.racket, eqSkin: S.save.equippedSkin }, res: S.evolveShard.result(),
            toast: (document.getElementById('toast') || {}).textContent, owned: S.pieces.ownedOf(pid), popupHidden: document.getElementById('craft-result').classList.contains('hidden') }; }""", pid)
        ok8c = (b8c['before']['eq'] == '{}' and b8c['after']['eq'].get(part) == pid and json.loads(b8c['before']['rk'])[part] != b8c['after']['rk'][part]
                and b8c['res']['open'] is False and b8c['res']['piece']['equipped'] is True and b8c['owned'] and b8c['popupHidden']
                and b8c['toast'] == '🏸 ' + pname + ' 장착!')
        check('B8c [바로 장착] 실제 클릭 — equippedParts.%s=%s · save.racket.%s 갱신 · 팝업 닫힘 · 토스트 "%s" · 결과 equipped=true' % (part, pid, part, b8c['toast']), ok8c, b8c)

        # [확인](가방에 보관) + 랜덤 추첨(다른 미보유 파츠)
        b8d = pg.evaluate("""() => { const S = window.__SR; const freshB = S.pieces.all().filter(p => p.rarity === 'a' && !S.pieces.ownedOf(p.id));
          const seq = [0, 0.999]; let i = 0; const rng = () => seq[i++] || 0;
          const eqBefore = JSON.stringify(S.save.skins.equippedParts);
          const r = S.ui.evolveTap('n2a', { rng });
          return { fresh: freshB.map(p => p.id), expect: freshB[freshB.length - 1].id, got: r.piece && r.piece.id, ok: r.ok, success: r.success, eqBefore }; }""")
        ok8d1 = (b8d['ok'] and b8d['success'] and len(b8d['fresh']) > 0 and b8d['got'] == b8d['expect'] and b8d['got'] not in b8['ownedNow'])
        pg.wait_for_function("() => window.__SR.evolveShard.result().open === true", timeout=15000)
        pg.wait_for_timeout(250)
        b8e = pg.evaluate("""() => { const S = window.__SR; const r = S.evolveShard.result(); const eqBefore = JSON.stringify(S.save.skins.equippedParts);
          const ok = document.querySelector('#craft-result [data-craft-ok]'); if (ok) ok.click();
          return { r, eqBefore, eqAfter: JSON.stringify(S.save.skins.equippedParts), popupOpen: S.evolveShard.result().open,
            owned: S.pieces.ownedOf(r.pieceId), lsHas: (localStorage.getItem('courtsmash.save.v1') || '').indexOf(r.pieceId) >= 0,
            toast: (document.getElementById('toast') || {}).textContent }; }""")
        ok8d = (ok8d1 and b8e['r']['open'] and b8e['popupOpen'] is False and b8e['eqBefore'] == b8e['eqAfter'] and b8e['owned'] and b8e['lsHas'])
        check('B8d 랜덤 미보유 지급 + [확인](가방에 보관) — 두 번째 성공은 다른 미보유 고급 파츠 "%s"(추첨 0.999 → 마지막 후보) · [확인]은 장착 변경 0 · 팝업 닫힘 · 파츠는 가방에 유지' % b8d['got'], ok8d, {'d': b8d, 'e': b8e})

        # ---------- B9 상위 등급 완성 시 차감 차단 (모든 [등급] 파츠 완성!) ----------
        pg.evaluate(RESET_EV)
        b9 = pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard; const out = {};
          const allA = S.pieces.all().filter(p => p.rarity === 'a');
          allA.forEach(p => S.pieces.grant(p.id));
          S.save.gradeShards = { n: 10, a: 0, r: 0, e: 0, l: 0, h: 0 }; S.save.craftPity = {};
          const t = E.info().find(x => x.key === 'n2a');
          out.info = { owned: t.owned, total: t.total, left: t.left, allOwned: t.allOwned, can: t.can, have: t.have, cost: t.cost };
          S.ui._craftFx = null; S.ui.showPane('bag'); S.ui.renderBag(); S.ui.openEvolveSheet();
          const row = document.querySelector('#ev-list .ev-row[data-ev="n2a"]'); const btn = row.querySelector('.ev-btn');
          out.row = { txt: row.textContent.replace(/\\s+/g, ' ').trim(), can: row.dataset.can, btnTxt: btn.textContent, aria: btn.getAttribute('aria-disabled'), btnAll: btn.classList.contains('all'), hasDone: !!row.querySelector('.ev-done') };
          const r = E.try('n2a', () => 0);
          out.storeTry = { ok: r.ok, reason: r.reason, allOwned: r.allOwned, gs: E.gradeShards() };
          const r2 = S.ui.evolveTap('n2a', { rng: () => 0 });
          out.uiTap = { ok: r2.ok, reason: r2.reason, gs: E.gradeShards(), toast: (document.getElementById('toast') || {}).textContent, resOpen: E.result().open, fx: E.fx() };
          out.pity = E.pity('n2a'); out.owned = S.pieces.ownedOf(allA[0].id);
          return out; }""")
        ok9 = (b9['info'] == {'owned': 52, 'total': 52, 'left': 0, 'allOwned': True, 'can': False, 'have': 10, 'cost': 2}
               and '모든 고급 파츠 완성!' in b9['row']['txt'] and b9['row']['can'] == '0' and b9['row']['btnTxt'] == '완성' and b9['row']['aria'] == 'true' and b9['row']['btnAll'] and b9['row']['hasDone']
               and b9['storeTry'] == {'ok': False, 'reason': 'full', 'allOwned': True, 'gs': {'n': 10, 'a': 0, 'r': 0, 'e': 0, 'l': 0, 'h': 0}}
               and b9['uiTap']['ok'] is False and b9['uiTap']['reason'] == 'full' and b9['uiTap']['gs']['n'] == 10 and b9['uiTap']['toast'] == '모든 고급 파츠 완성!'
               and b9['uiTap']['resOpen'] is False and b9['uiTap']['fx'].get('running') is not True and b9['uiTap']['fx']['evolving'] is False
               and b9['uiTap']['fx']['winClass'] is False and b9['uiTap']['fx']['failClass'] is False and b9['uiTap']['fx']['up'] == '' and b9['pity'] == 0)
        check('B9 상위 등급 완성 시 차단 — 고급 52/52 보유 → "모든 고급 파츠 완성!" · 버튼 "완성" aria-disabled · 합성 시도 {ok:false, reason:"full"} · 일반 파편 10 그대로(차감 0)·천장 0·연출/팝업 0', ok9, b9)

        # ---------- B10 모달 UI · 부족 버튼 탭 안내 · 캡처 ----------
        pg.evaluate(RESET_EV)
        pg.evaluate("""() => { const S = window.__SR; S.save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; S.save.craftPity = {};
          S.ui._craftFx = null; S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'owned'; S.ui.bagSelSkin = ''; S.ui.renderBag(); window.I18N.setLang('ko'); }""")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const b = document.querySelector('#bag-shard-bar [data-evolve-open]'); if (b) b.click(); }")
        pg.wait_for_timeout(450)
        b10 = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('evolve-modal'); const card = ov.querySelector('.ev-card');
          const chips = [...ov.querySelectorAll('#ev-sum .ev-gs')].map(x => ({ g: x.dataset.grade, n: x.querySelector('b').textContent, t: x.textContent.replace(/\\s+/g, ' ') }));
          const rows = [...ov.querySelectorAll('#ev-list .ev-row')].map(x => ({ key: x.dataset.ev, can: x.dataset.can, ready: x.classList.contains('ready'), chance: x.dataset.chance, txt: x.textContent.replace(/\\s+/g, ' ').trim(), btn: x.querySelector('.ev-btn').className }));
          const r0 = document.getElementById('bag-shard-bar');
          const title = document.getElementById('ev-title').textContent; const kicker = ov.querySelector('.ev-kicker').textContent;
          const note = document.getElementById('ev-note').textContent; const foot = document.getElementById('ev-foot').textContent;
          // 부족 버튼 실제 탭 → 안내 토스트 · 차감 0
          const poorBtn = ov.querySelector('.ev-row[data-ev="r2e"] .ev-btn'); if (poorBtn) poorBtn.click();
          const toast = (document.getElementById('toast') || {}).textContent;
          return { chips, rows, title, kicker, note, foot, bar: r0 ? { txt: r0.textContent.replace(/\\s+/g, ' ').trim(), ds: r0.dataset.gradeShards, dsTotal: r0.dataset.shards } : null,
            toast, gs: S.evolveShard.gradeShards(), resOpen: S.evolveShard.result().open, fx: S.evolveShard.fx(),
            doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], card: { over: card.scrollWidth > card.clientWidth + 1, w: Math.round(card.getBoundingClientRect().width), right: Math.round(card.getBoundingClientRect().right), bottom: Math.round(card.getBoundingClientRect().bottom) },
            rowOver: rows.filter(x => { const e = ov.querySelector('.ev-row[data-ev="' + x.key + '"]'); return e.scrollWidth > e.clientWidth + 1; }).length }; }""")
        ok10 = (b10['title'] == '✨ 파편 합성' and b10['kicker'] == '✨ 등급별 파편'
                and b10['note'] == '중복 파츠 1개 = 같은 등급 파편 1개 · 보유 파츠는 절대 사라지지 않아요'
                and b10['chips'] == [{'g': 'n', 'n': '5', 't': '일반5'}, {'g': 'a', 'n': '4', 't': '고급4'}, {'g': 'r', 'n': '0', 't': '레어0'}, {'g': 'e', 'n': '0', 't': '에픽0'}, {'g': 'l', 'n': '1', 't': '레전드1'}, {'g': 'h', 'n': '2', 't': '히든2'}]
                and len(b10['rows']) == 5 and b10['rows'][0]['ready'] and b10['rows'][1]['ready'] and (not b10['rows'][2]['ready']) and b10['rows'][2]['btn'].endswith('poor')
                and all(k in b10['rows'][0]['txt'] for k in ['성공률 30%', '실패 시 +5%', '내 보유 5 / 필요 2'])
                and all(k in b10['rows'][4]['txt'] for k in ['레전드', '히든', '성공률 10%', '실패 시 +2%', '내 보유 1 / 필요 6', '파편 부족'])
                and b10['bar'] and '내 파편 12' in b10['bar']['txt'] and b10['bar']['ds'] == 'n:5,a:4,r:0,e:0,l:1,h:2' and b10['bar']['dsTotal'] == '12'
                and b10['toast'] == '중복 레어 파츠를 얻으면 쌓여요!' and b10['gs'] == {'n': 5, 'a': 4, 'r': 0, 'e': 0, 'l': 1, 'h': 2}
                and b10['resOpen'] is False and b10['fx'].get('running') is not True and b10['fx']['evolving'] is False and b10['fx']['winClass'] is False and b10['fx']['failClass'] is False and b10['fx']['up'] == ''
                and b10['doc'][0] <= b10['doc'][1] + 1 and not b10['card']['over'] and b10['card']['right'] <= 390 and b10['card']['bottom'] <= 845 and b10['rowOver'] == 0)
        check('B10 모달 UI — 6등급 파편 칩(5/4/0/0/1/2) · 5행(성공률 30/25/20/15/10%·실패 시 +5/4/3/2/2%·내 보유 N/필요 M) · 합성 가능 행 발광(ready) · 부족 버튼 탭 → "중복 레어 파츠를 얻으면 쌓여요!" · 차감 0 · 390 넘침 0', ok10, b10)
        pg.screenshot(path=os.path.join(OUT, 'v12904-craft-modal-390.png'))

        # 뒤로가기: 결과 팝업 → 모달 → 닫힘
        b10bk = pg.evaluate("""() => { const S = window.__SR; const out = {};
          S.ui.openCraftResult({ piece: { id: 'blazeRed:frame', skinId: 'blazeRed', skinName: '블레이즈 레드', name: '블레이즈 레드 프레임', part: 'frame', label: '프레임', rarity: 'a', owned: 1, total: 4, fullSet: false } });
          out.top1 = S.back.state().topModal; out.b1 = S.back.step(); out.after1 = S.evolveShard.result().open;
          out.top2 = S.back.state().topModal; out.b2 = S.back.step(); out.after2 = !!S.ui._evolveOpen;
          S.ui.openEvolveSheet(); return out; }""")
        ok10bk = (b10bk['top1'] == 'craft-result' and b10bk['b1']['action'] == 'craft-result' and b10bk['after1'] is False
                  and b10bk['top2'] == 'evolve-modal' and b10bk['b2']['action'] == 'evolve-modal' and b10bk['after2'] is False)
        check('B10b 뒤로가기 — 결과 팝업(craft-result) 먼저 닫힘 → 파편 합성 모달(evolve-modal) 닫힘(내부 _evolveOpen 정리)', ok10bk, b10bk)

        # ---------- B11 EN 모달·결과 팝업: 잔존 한국어 0 · 번역 문구 · 캡처 ----------
        pg.wait_for_timeout(300)
        pg.evaluate("() => { window.I18N.setLang('en'); }")
        pg.wait_for_timeout(700)
        b11 = pg.evaluate("""() => { const ov = document.getElementById('evolve-modal'); const out = []; const w = document.createTreeWalker(ov, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (/[\\uac00-\\ud7a3]/.test(s)) out.push(s.trim().slice(0, 60)); }
          const card = ov.querySelector('.ev-card'); const r = document.documentElement;
          return { kor: [...new Set(out)].slice(0, 30), txt: ov.textContent.replace(/\\s+/g, ' ').trim(), doc: [r.scrollWidth, r.clientWidth], over: card.scrollWidth > card.clientWidth + 1,
            bar: (document.getElementById('bag-shard-bar') || {}).textContent.replace(/\\s+/g, ' ').trim() }; }""")
        ok11a = (not b11['kor'] and b11['doc'][0] <= b11['doc'][1] + 1 and not b11['over']
                 and all(s in b11['txt'] for s in ['✨ Grade Shards', '✨ Shard Craft', 'Success 30%', 'On fail +5%', 'Have 5 / Need 2', 'Fine parts 0/52', 'Not enough shards', 'Craft', 'Common', 'Fine', 'Rare', 'Epic', 'Legend', 'Hidden'])
                 and 'My shards' in b11['bar'])
        check('B11a EN 파편 합성 모달 — 잔존 한국어 0 · "✨ Grade Shards / ✨ Shard Craft / Success 30% / On fail +5% / Have 5 · Need 2 / Fine parts 0/52 / Not enough shards / Craft" · 390 넘침 0', ok11a, b11)
        pg.evaluate("() => { const t = document.getElementById('toast'); if (t) { t.classList.remove('show'); t.textContent = ''; } }")
        pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(OUT, 'v12904-craft-en-390.png'))
        # EN 결과 팝업
        pg.evaluate("() => { const S = window.__SR; S.save.gradeShards = { n: 4, a: 0, r: 0, e: 0, l: 0, h: 0 }; S.save.craftPity = {}; S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.ui.renderBag(); S.ui.openEvolveSheet(); S.ui.evolveTap('n2a', { rng: () => 0 }); }")
        pg.wait_for_function("() => window.__SR.evolveShard.result().open === true", timeout=15000)
        pg.wait_for_timeout(300)
        b11b = pg.evaluate("""() => { const ov = document.getElementById('craft-result'); const out = []; const w = document.createTreeWalker(ov, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (/[\\uac00-\\ud7a3]/.test(s)) out.push(s.trim().slice(0, 60)); }
          const card = ov.querySelector('.crs-card'); const r = document.documentElement; const res = window.__SR.evolveShard.result();
          return { kor: [...new Set(out)].slice(0, 30), txt: res.txt, equipTxt: res.equipTxt, okTxt: res.okTxt, doc: [r.scrollWidth, r.clientWidth], over: card.scrollWidth > card.clientWidth + 1 }; }""")
        ok11b = (not b11b['kor'] and b11b['equipTxt'] == 'Equip Now' and b11b['okTxt'] == 'OK' and b11b['doc'][0] <= b11b['doc'][1] + 1 and not b11b['over']
                 and all(s in b11b['txt'] for s in ['Craft Success!', 'Fine Grade 2', 'NEW!', '1/4 parts', 'Saved to your bag automatically', 'Equip Now', 'OK']))
        check('B11b EN 결과 팝업 — 잔존 한국어 0 · "Craft Success! · Fine Grade 2 · 1/4 parts · Saved to your bag automatically · Equip Now · OK" · 390 넘침 0', ok11b, b11b)
        pg.evaluate("() => { const S = window.__SR; S.ui.closeCraftResult(); S.ui.closeEvolveSheet(); window.I18N.setLang('ko'); }")
        pg.wait_for_timeout(200)

        # ---------- B12 회귀 0: v1.29.03 도감 보유효과 · v1.29.02 출석 즉시 개봉 ----------
        b12 = pg.evaluate("""() => { const S = window.__SR; const out = {};
          S.admin.unlock(); S.toMenu(); S.save.skins = { owned: [], pieces: [], equippedParts: {} }; S.save.gradeShards = { n: 0, a: 0, r: 0, e: 0, l: 0, h: 0 };
          for (const id of S.skins.skinsPool().map(x => x.id)) S.skins.grant(id);
          S.collection.sync(); const c = S.collection.state(); out.coll = { sets: c.sets, total: c.total, smash: c.smash, speed: c.speed, stamina: c.stamina, gold: c.gold };
          out.collApplied = S.collection.applied();
          // 1:1 온라인 공정 캡 +5% (회귀 0)
          S.G.online = { active: true, role: 'host', peerNick: 'test' }; S.collection.sync(); out.online = S.collection.applied();
          S.G.online = null; S.collection.sync(); out.offline = S.collection.applied();
          S.ui.openCollectionSheet(); out.collOpen = !!(S.ui._collOpen && !document.getElementById('coll-modal').classList.contains('hidden')); S.ui.closeCollectionSheet(); out.collClosed = !S.ui._collOpen;
          // v1.29.02 출석 즉시 개봉
          S.ui.closeChestReward(true); S.ui.closeBenefit(); S.toMenu();
          S.save.chests.slots = [null, null, null, null]; S.save.keys = 5; S.save.coins = 1000;
          S.save.attendance = { last: '2027-01-01', days: 10, claimed: [1], claimDate: '', month: '2027-01' };
          S.ui.openBenefit('attend'); const b = document.querySelector('#bn-attend [data-att-claim]'); const k0 = S.save.keys;
          if (b) b.click();
          const vis = (id) => { const e = document.getElementById(id); return !!e && !e.classList.contains('hidden'); };
          out.att = { kd: S.save.keys - k0, chestopen: vis('chestopen'), slots: S.save.chests.slots.map(x => x ? x.type : null), claimed: S.save.attendance.claimed.slice(), toast: (document.getElementById('toast') || {}).textContent };
          S.ui.closeChestReward(true); S.ui.closeBenefit();
          // 손가락 가이드 잔상 0 (onboard=0 · 완료 유저)
          const f = document.getElementById('ob-finger'); const g = document.getElementById('ob-guide');
          out.finger = { show: !!S.ui.obFingerState().show, vis: !!(f && getComputedStyle(f).display !== 'none' && f.classList.contains('show')), guide: !!(g && g.classList.contains('show')) };
          return out; }""")
        ok12 = (b12['coll'] == {'sets': 43, 'total': 43, 'smash': 0.12, 'speed': 0.086, 'stamina': 0.138, 'gold': 0.144} and b12['collApplied']['gold'] == 0.144
                and b12['online'] == {'smash': 0.05, 'speed': 0.05, 'stamina': 0.05, 'gold': 0.144, 'capped': True}
                and b12['offline'] == {'smash': 0.12, 'speed': 0.086, 'stamina': 0.138, 'gold': 0.144, 'capped': False}
                and b12['collOpen'] and b12['collClosed']
                and b12['att']['kd'] == 0 and b12['att']['chestopen'] and b12['att']['slots'] == [None, None, None, None] and b12['att']['claimed'] == [1, 2]
                and b12['att']['toast'] == '📅 2일차 출석 보상! 일반 상자 · 즉시 개봉!'
                and b12['finger'] == {'show': False, 'vis': False, 'guide': False})
        check('B12 회귀 0 — v1.29.03 도감 43세트 합계(스매시 12%·이속 8.6%·체력 13.8%·골드 14.4%)·1:1 공정 캡 +5%·상세 모달 · v1.29.02 출석 2일차 즉시 개봉(슬롯 그대로·🔑 차감 0) · 👆 가이드 잔상 0', ok12, b12)

        # ---------- B13 튜토리얼 완료 보상 = 일반 파편 8 (1회) ----------
        pg.evaluate(RESET_EV)
        b13 = pg.evaluate("""() => { const S = window.__SR; S.save.flags = S.save.flags || {}; S.save.flags.tutorialDone = false;
          S.ui.showTutEnd(true, { total: 4, rewards: { keys: 1, coins: 150, chest: 'wood', gradeShards: { n: 8 }, first: true } });
          const rw = document.getElementById('tutend-rewards'); const n = document.getElementById('tutend-note');
          return { rw: rw.textContent.replace(/\\s+/g, ' ').trim(), note: n.textContent }; }""")
        ok13 = ('일반 파편 +8' in b13['rw'] and '스킨 파편' not in b13['rw'] and '일반 파편으로 첫 파편 합성' in b13['note'])
        pg.evaluate("() => { window.__SR.ui.showTutEnd(false); }")
        check('B13 튜토리얼 완료 보상 표기 — "✨ 일반 파편 +8" · 안내 "✨ 일반 파편으로 첫 파편 합성도 바로 해 보고…" (구 스킨 파편 표기 0)', ok13, b13)
        check('B14 콘솔 오류 0 (%d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:4])
        ctx.close()

        # ---------- B15 320×568 ko/en 모달·결과 팝업 넘침 0 ----------
        ctx3, pg3 = mk(br, 320, 568, errs)
        pg3.evaluate("() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); }")
        oks15, det15 = [], []
        for lg in ('ko', 'en'):
            pg3.evaluate("""(lg) => { const S = window.__SR; window.I18N.setLang(lg); S.ui.closeCraftResult(); S.ui.closeEvolveSheet();
              S.save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; S.save.craftPity = {}; S.save.skins = { owned: [], pieces: [], equippedParts: {} };
              S.toMenu(); S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'owned'; S.ui.renderBag(); }""", lg)
            pg3.wait_for_timeout(450)
            pg3.evaluate("() => { const b = document.querySelector('#bag-shard-bar [data-evolve-open]'); if (b) b.click(); }")
            pg3.wait_for_timeout(450)
            q1 = pg3.evaluate("""() => { const ov = document.getElementById('evolve-modal'); const c = ov.querySelector('.ev-card'); const b = c.getBoundingClientRect(); const r = document.documentElement;
              const over = [...ov.querySelectorAll('.ev-row')].filter(x => x.scrollWidth > x.clientWidth + 1).map(x => x.dataset.ev);
              const btnOver = [...ov.querySelectorAll('.ev-btn')].filter(x => x.scrollWidth > x.clientWidth + 1).length;
              return { doc: [r.scrollWidth, r.clientWidth], card: { over: c.scrollWidth > c.clientWidth + 1, w: Math.round(b.width), x: Math.round(b.x), right: Math.round(b.right), bottom: Math.round(b.bottom) }, over, btnOver }; }""")
            pg3.evaluate("() => { const S = window.__SR; S.ui.evolveTap('n2a', { rng: () => 0 }); }")
            pg3.wait_for_function("() => window.__SR.evolveShard.result().open === true", timeout=15000)
            pg3.wait_for_timeout(300)
            q2 = pg3.evaluate("""() => { const ov = document.getElementById('craft-result'); const c = ov.querySelector('.crs-card'); const b = c.getBoundingClientRect(); const r = document.documentElement;
              const res = window.__SR.evolveShard.result(); const kor = []; const w = document.createTreeWalker(ov, NodeFilter.SHOW_TEXT); let n;
              while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (/[\\uac00-\\ud7a3]/.test(s)) kor.push(s.trim().slice(0, 40)); }
              return { doc: [r.scrollWidth, r.clientWidth], over: c.scrollWidth > c.clientWidth + 1, box: [Math.round(b.x), Math.round(b.right), Math.round(b.bottom)], kor: [...new Set(kor)], equipTxt: res.equipTxt, okTxt: res.okTxt }; }""")
            oks15.append(q1['doc'][0] <= q1['doc'][1] + 1 and not q1['card']['over'] and q1['card']['x'] >= 0 and q1['card']['right'] <= 321 and q1['card']['bottom'] <= 569
                         and q1['over'] == [] and q1['btnOver'] == 0
                         and q2['doc'][0] <= q2['doc'][1] + 1 and not q2['over'] and q2['box'][0] >= 0 and q2['box'][1] <= 321 and q2['box'][2] <= 569
                         and (lg == 'ko' or (q2['kor'] == [] and q2['equipTxt'] == 'Equip Now' and q2['okTxt'] == 'OK')))
            det15.append({'lg': lg, 'modal': q1, 'result': q2})
            pg3.evaluate("() => { window.__SR.ui.closeCraftResult(); window.__SR.ui.closeEvolveSheet(); }")
            pg3.wait_for_timeout(200)
        check('B15 320×568 ko/en — 파편 합성 모달·결과 팝업 가로 넘침 0 · 버튼/행 넘침 0 · EN 잔존 한국어 0 · 박스 화면 안', all(oks15), det15)
        pg3.evaluate("() => { window.I18N.setLang('ko'); }")
        check('B16 콘솔 오류 0 (320, %d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:4])
        ctx3.close()
        br.close()
except Exception:
    import traceback
    check('EX 예외 없이 전체 시나리오 완주', False, traceback.format_exc()[-900:])

caps = ['v12904-craft-modal-390.png', 'v12904-craft-fail-390.png', 'v12904-craft-success-390.png', 'v12904-craft-en-390.png']
capd = {c: os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0 for c in caps}
check('Z9 캡처 4장 저장(/workspace/downloads) — modal · fail · success · en (모두 >20KB)', all(v > 20000 for v in capd.values()), capd)

npass = sum(1 for r in res if r['ok'])
print('\n== v1.29.04 verify: %d/%d PASS ==' % (npass, len(res)), flush=True)
json.dump({'ver': VER, 'pass': npass, 'total': len(res), 'fails': fails, 'results': res}, open(os.path.join(SCR, 'verify-v12904.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
sys.exit(0 if not fails else 1)
