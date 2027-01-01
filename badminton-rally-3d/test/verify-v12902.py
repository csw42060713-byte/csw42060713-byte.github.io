# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.02 — 출석 보상 상자 즉시 개봉(대기 0초·열쇠 0개·슬롯 미사용) + NEW RECORD/승급전 BOSS 배지 겹침 마감 검증."""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9643
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12902'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12902=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.02'
res, fails = [], []
T0 = time.time()
def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok: fails.append(name[:60])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:600]), flush=True)
def ERG(errs): return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]
def read(p): return open(p, encoding='utf-8', errors='ignore').read()

# ================= Z static =================
src_main = read(os.path.join(SRC, 'js/main.js')); src_ui = read(os.path.join(SRC, 'js/ui.js'))
src_i18n = read(os.path.join(SRC, 'js/i18n.js')); src_css = read(os.path.join(SRC, 'css/style.css'))
src_store = read(os.path.join(SRC, 'js/store.js'))
z1 = all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'),
     os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'badminton-rally-3d/package.json'),
     os.path.join(REPO, 'badminton-rally-3d/sw.js'), os.path.join(REPO, 'badminton-rally-3d/index.html'), os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js')]) \
     and "APP_VER = '%s'" % VER in src_main and ('?v=' + VER) in src_main \
     and '1.29.01' not in src_main and '1.29.01' not in read(os.path.join(DIR, 'index.html')) and '1.29.01' not in read(os.path.join(DIR, 'js/app.min.js'))
check('Z1 버전 1.29.02 통일 — 소스 APP_VER/package/?v= · dist index/sw/app.min · 저장소 원본+court-smash', z1)

claim_fn = src_store[src_store.index('export function claimAttendance'):src_store.index('export function claimAttendance') + 2600]
ui_claim = src_ui[src_ui.index('  claimAttendanceTap(day, fromEl) {'):src_ui.index('  _ensureKeyInfo() {')]
z2 = {
 'store_direct': ('const rr = openChestDirect(rw.chest);' in claim_fn and 'placed: false, slot: -1' in claim_fn
                  and 'save.chests.slots[idx] = { type: rw.chest' not in claim_fn and "state: 'locked'" not in claim_fn),
 'store_lock_first': (claim_fn.index('a.claimDate = today;') < claim_fn.index('openChestDirect(rw.chest)')),
 'ui_toast_instant': ("toast('📅 ' + r.day + '일차 출석 보상! ' + r.text + (r.chest ? ' · 즉시 개봉!' : ''));" in ui_claim
                      and '상자 칸 가득 → 즉시 개봉' not in ui_claim and '상자 칸에 넣었어요' not in ui_claim and 'this.showChestReward(r.opened);' in ui_claim),
 'ui_sheet_hidden': ("const sheet0 = $('#keychest'); if (sheet0) sheet0.classList.add('hidden');" in ui_claim and 'this.showChestReward(r.opened);' in ui_claim),
 'ui_note_instant': ('출석 상자 보상은 대기 시간·열쇠 없이 수령 즉시 개봉돼요' in src_ui and '상자 4칸이 꽉 차 있으면' not in src_ui),
 'ui_toast_hides_hint': ("if (inGame) { const h0 = $('#hint'); if (h0 && h0.classList.contains('show')) h0.classList.remove('show'); }" in src_ui),
 'ui_hint_hides_toast': ("if (t0 && t0.classList.contains('show') && t0.classList.contains('in-game') && hud0 && !hud0.classList.contains('hidden')) t0.classList.remove('show');" in src_ui),
 'i18n_note': ('"! 출석 상자 보상은 대기 시간·열쇠 없이 수령 즉시 개봉돼요"' in src_i18n and '상자 4칸이 꽉 차 있으면' not in src_i18n),
 'i18n_rule': ('/^📅 (\\d+)일차 출석 보상! (.+?)( · 즉시 개봉!)?$/' in src_i18n and "' · opened instantly!'" in src_i18n and '상자 칸 가득' not in src_i18n),
 'i18n_chests': all(k in src_i18n for k in ['"에픽 상자 + 🔑 +1": "Epic Chest + 🔑 +#"', '"에픽 상자 + 💰 300 G": "Epic Chest + 💰 # G"', '"마스터 상자 + 🔑 +2 + 💰 500 G": "Master Chest + 🔑 +# + 💰 # G"']),
 'css_record_up': ('top: 34%; transform: translate(-50%, -50%) scale(.92);' in src_css and 'v1.29.02 — 38% → 34%' in src_css),
 'css_hint_z': ('.hint {' in src_css and 'z-index: 121;' in src_css),
 'ui_callout_timer': ("this._coT = setTimeout(() => { c.classList.remove('show'); }, dur || 900);" in src_ui and "clearTimeout(this._co);\n    this._co = setTimeout" not in src_ui),
}
check('Z2 v1.29.02 수정 마커 — 출석 즉시 개봉(openChestDirect·선 잠금) · 토스트/힌트 상호 숨김 · 문구 ko/en · NEW RECORD 34% · 힌트 z 121', all(z2.values()), {k: v for k, v in z2.items() if not v})
try:
    base = '63c7353'
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', base, '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html', 'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace('1.29.02', '1.29.01')
        old = subprocess.check_output(['git', '-C', REPO, 'show', base + ':' + f]).decode('utf-8', 'replace')
        if new != old: real.append(os.path.basename(f))
    expected = {'store.js', 'ui.js', 'i18n.js', 'style.css'}
    unexpected = [f for f in real if f not in expected]
    chd = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', base, '--', 'court-smash']).decode().split()
    chd = sorted(os.path.basename(f) for f in chd)
    check('Z3 회귀 0 — 기준 63c7353 대비 실제 변경(버전 문자열 제외) = %s (예상 밖 0: %s) · dist 변경 %s' % (', '.join(sorted(real)), unexpected, chd),
          not unexpected and set(real) == expected and chd == ['app.min.js', 'i18n.min.js', 'index.html', 'style.min.css', 'sw.js'], {'real': real, 'unexpected': unexpected, 'dist': chd})
except Exception as e:
    check('Z3 회귀 diff', False, str(e)[:200])
caps = ['v12902-attendance-instant-open-390.png', 'v12902-boss-clean-390.png', 'v12902-record-clean-390.png']
capd = {c: os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0 for c in caps}
check('Z4 캡처 3장 저장(/workspace/downloads) — 출석 즉시 개봉 · 승급전 BOSS 배지 깨끗 · NEW RECORD 위치', all(v > 20000 for v in capd.values()), capd)

def mk(br, w=390, h=844, errs=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(700)
    return ctx, pg

RECTS = r"""() => { const r = (id) => { const e = document.getElementById(id); if (!e) return null; const b = e.getBoundingClientRect(); const cs = getComputedStyle(e);
    return { txt: (e.textContent || '').trim().slice(0, 70), show: e.classList.contains('show'), op: +(+cs.opacity).toFixed(2), x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), z: cs.zIndex }; };
  const els = { toast: r('toast'), hint: r('hint'), tactic: r('tactic-hud') };
  const vis = Object.values(els).filter((e) => e && e.w > 0 && e.h > 0 && e.op > 0.05);
  const overlaps = [];
  for (let i = 0; i < vis.length; i++) for (let j = i + 1; j < vis.length; j++) { const a = vis[i], b = vis[j];
    const ix = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x), iy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
    if (ix > 0 && iy > 0) overlaps.push([a.txt.slice(0, 12), b.txt.slice(0, 12), ix, iy]); }
  return { els, overlaps, visibleN: vis.length }; }"""

try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs = []
        ctx, pg = mk(br, 390, 844, errs)

        # ---------------- W1 출석 상자 즉시 개봉(빈 슬롯) — 혜택 모달에서 클릭 → #chestopen 바로 ----------------
        w1 = pg.evaluate("""() => { const S = window.__SR; S.admin.unlock();
          S.ui.closeChestReward(true); S.ui.closeBenefit(); S.ui.closeKeyChest(); S.ui.closeKeyInfo();
          S.save.chests.slots = [null, null, null, null]; S.save.keys = 5; S.save.coins = 1000;
          S.save.attendance = { last: '2027-01-01', days: 10, claimed: [1], claimDate: '', month: '2027-01' };
          S.toMenu(); S.ui.openBenefit('attend');
          const b = document.querySelector('#bn-attend [data-att-claim]');
          const pre = { keys: S.save.keys, coins: S.save.coins, opened: S.save.chests.opened };
          const btnTxt = b ? b.textContent : null; if (b) b.click();
          const vis = (id) => { const e = document.getElementById(id); return !!e && !e.classList.contains('hidden'); };
          const st = S.ui.chestState(); const toastEl = document.getElementById('toast'); const ast = S.attendance.state();
          return { btnTxt, chestopen: vis('chestopen'), benefit: vis('benefit'), title: (document.getElementById('chest-title') || {}).textContent,
            prompt: (document.getElementById('co-prompt') || {}).textContent, toast: toastEl ? toastEl.textContent : '',
            keysDelta: S.save.keys - pre.keys, coinsDelta: S.save.coins - pre.coins,
            keySaved: S.save.keys, coins: S.save.coins,
            slots: S.save.chests.slots.map((c) => c ? c.type : null), openedDelta: S.save.chests.opened - pre.opened,
            stage: st.stage, chestOpen: st.open, claimed: S.save.attendance.claimed.slice(), claimDate: S.save.attendance.claimDate,
            claimedToday: ast.claimedToday, canClaimToday: ast.canClaimToday, nextDay: ast.nextDay }; }""")
        ok1 = (w1['chestopen'] and not w1['benefit'] and w1['title'] == '일반 상자' and '탭해서 상자를 까요' in (w1['prompt'] or '')
               and w1['toast'] == '📅 2일차 출석 보상! 일반 상자 · 즉시 개봉!' and w1['keysDelta'] == 0 and w1['keySaved'] == 5
               and w1['coinsDelta'] >= 6 and w1['coins'] == 1000 + w1['coinsDelta'] and w1['slots'] == [None, None, None, None]
               and w1['openedDelta'] == 1 and w1['stage'] == 1 and w1['chestOpen'] and w1['claimed'] == [1, 2]
               and w1['claimDate'] == '2027-01-01' and w1['claimedToday'] and not w1['canClaimToday'] and w1['nextDay'] == 3)
        check('W1 출석 상자(2일차 일반) 즉시 개봉 — 빈 슬롯 4칸 그대로(슬롯 미사용) · 🔑 차감 0 · 대기 0초 · #chestopen 바로 열림 · 토스트 즉시 개봉 · 수령 잠금', ok1, w1)
        # 상자 탭 → 실제 개봉 연출 진행
        w1b = pg.evaluate("""() => { const S = window.__SR; const s0 = S.ui.chestState().stage; S.ui.chestTap(); S.ui.chestTap(); const s1 = S.ui.chestState();
          return { s0, stage: s1.stage, tap: s1.tap, taps: s1.taps, hitstopMs: s1.hitstopMs }; }""")
        pg.wait_for_timeout(1100)
        w1c = pg.evaluate("""async () => { const S = window.__SR; const st = S.ui.chestState(); S.render();
          return { stage: st.stage, tap: st.tap, taps: st.taps, flow: st.flow, cards: st.cardsTotal }; }""")
        check('W1b 상자 탭 개봉 연출 이어짐 — 2탭(일반) 후 stage %s→%s(≥2) · 히트스톱 %sms · 5단계 흐름 · 보상 카드 %s장' % (w1b['s0'], w1b['stage'], w1b['hitstopMs'], w1c['cards']),
              w1b['s0'] == 1 and w1b['taps'] == 2 and w1b['stage'] >= 2 and w1b['hitstopMs'] == 150 and w1c['flow'] == 5 and w1c['cards'] >= 1, {'a': w1b, 'b': w1c})

        # ---------------- W2 4칸 만실 — 5일차 에픽(+🔑1) store 즉시 개봉 ----------------
        w2 = pg.evaluate("""() => { const S = window.__SR; S.ui.closeChestReward(true);
          S.save.chests.slots = [{type:'wood',state:'locked',endsAt:0},{type:'rare',state:'locked',endsAt:0},{type:'epic',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
          S.save.keys = 5; S.save.coins = 2000;
          S.save.attendance = { last: '2027-01-01', days: 10, claimed: [1,2,3,4], claimDate: '', month: '2027-01' };
          const k0 = S.save.keys, c0 = S.save.coins, op0 = S.save.chests.opened;
          const r = S.attendance.claim(5);
          const coinReward = r.opened ? ((r.opened.coins || 0) + (r.opened.bonusCoin || 0)) : -1;
          return { ok: r.ok, day: r.day, direct: r.direct, placed: r.placed, slot: r.slot, chest: r.chest, keysAdded: r.keysAdded, goldAdded: r.goldAdded,
            keysDelta: S.save.keys - k0, coinsDelta: S.save.coins - c0, coinReward,
            slots: S.save.chests.slots.map((c) => c ? (c.type + ':' + c.state + ':' + c.endsAt) : null),
            openedDelta: S.save.chests.opened - op0, rOpenOk: !!(r.opened && r.opened.ok), rOpenType: r.opened && r.opened.type,
            rOpenIndex: r.opened && r.opened.index, rOpenKeyUsed: r.opened && r.opened.keyUsed, rOpenDirect: r.opened && r.opened.direct,
            claimed: S.save.attendance.claimed.slice() }; }""")
        ok2 = (w2['ok'] and w2['day'] == 5 and w2['direct'] and w2['placed'] is False and w2['slot'] == -1 and w2['chest'] == 'epic'
               and w2['keysAdded'] == 1 and w2['keysDelta'] == 1 and w2['goldAdded'] == 0 and w2['coinsDelta'] == w2['coinReward'] and w2['coinReward'] >= 0
               and w2['slots'] == ['wood:locked:0', 'rare:locked:0', 'epic:locked:0', 'wood:locked:0']
               and w2['openedDelta'] == 1 and w2['rOpenOk'] and w2['rOpenType'] == 'epic' and w2['rOpenIndex'] == -1 and w2['rOpenKeyUsed'] == 0 and w2['rOpenDirect']
               and w2['claimed'] == [1, 2, 3, 4, 5])
        check('W2 출석 5일차(에픽+🔑1) — 4칸 만실에서도 슬롯 그대로 locked(타이머 시작 0) · 🔑 차감 0(+1 지급만) · immediate direct 개봉', ok2, w2)

        # ---------------- W2b 30일 완주 마스터 상자 — 상점 시트(#keychest) 안에서 클릭 → 시트 숨김+#chestopen → 닫으면 시트 복원 ----------------
        pg.evaluate("""() => { const S = window.__SR; S.ui.closeChestReward(true);
          S.save.chests.slots = [{type:'wood',state:'locked',endsAt:0},{type:'rare',state:'locked',endsAt:0},{type:'epic',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
          S.save.keys = 3; S.save.coins = 500;
          S.save.attendance = { last: '2027-01-01', days: 30, claimed: Array.from({ length: 29 }, (_, i) => i + 1), claimDate: '', month: '2027-01' };
          S.toMenu(); S.ui.openKeyChest(); }""")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { document.querySelector('#kc-attend [data-att-claim]').click(); }")
        pg.wait_for_timeout(400)
        w2b = pg.evaluate("""() => { const S = window.__SR; const vis = (id) => { const e = document.getElementById(id); return !!e && !e.classList.contains('hidden'); };
          const st = S.attendance.state();
          return { chestopen: vis('chestopen'), keychest: vis('keychest'), title: (document.getElementById('chest-title') || {}).textContent,
            toast: (document.getElementById('toast') || {}).textContent, keys: S.save.keys, coins: S.save.coins,
            slots: S.save.chests.slots.map((c) => c ? (c.type + ':' + c.state) : null), claimed30: S.save.attendance.claimed.indexOf(30) >= 0,
            done: st.done, nextDay: st.nextDay, stage: S.ui.chestState().stage }; }""")
        ok2b = (w2b['chestopen'] and not w2b['keychest'] and w2b['title'] == '마스터 상자'
                and w2b['toast'] == '📅 30일차 출석 보상! 마스터 상자 + 🔑 +2 + 💰 500 G · 즉시 개봉!'
                and w2b['keys'] == 5 and w2b['coins'] >= 1000 and w2b['slots'] == ['wood:locked', 'rare:locked', 'epic:locked', 'wood:locked']
                and w2b['claimed30'] and w2b['done'] and w2b['nextDay'] is None and w2b['stage'] == 1)
        check('W2b 30일 마스터 상자 — 상점 시트에서 수령 즉시 #chestopen(시트 숨김) · 🔑 3→5(+2)·💰 500→%d(+500+상자) · 슬롯 4칸 그대로 · 30/30 완주' % w2b['coins'], ok2b, w2b)
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        pg.wait_for_timeout(350)
        w2c = pg.evaluate("""() => { const S = window.__SR; const vis = (id) => { const e = document.getElementById(id); return !!e && !e.classList.contains('hidden'); };
          return { chestopen: vis('chestopen'), keychest: vis('keychest'), kcOpen: !!S.ui._kcOpen }; }""")
        check('W2c 상자 보상 닫기 → 상점 시트 복원(#keychest 표시 · #chestopen 숨김)', w2c['keychest'] and not w2c['chestopen'], w2c)

        # ---------------- W3 익스플로잇 가드 — 1일 1회 · 중복/순서/잠김 · 다음 날 · 월간 리셋 ----------------
        w3 = pg.evaluate("""() => { const S = window.__SR; S.ui.closeChestReward(true); S.ui.closeKeyChest(); S.ui.closeBenefit();
          const out = { today: S.attendance.state().today };
          S.save.chests.slots = [null, null, null, null]; S.save.keys = 5; S.save.coins = 1000;
          S.save.attendance = { last: '2027-01-01', days: 5, claimed: [1], claimDate: '', month: '2027-01' };
          const r0 = S.attendance.claim(2); out.r0 = { ok: r0.ok, day: r0.day, chest: r0.chest, direct: r0.direct };
          const k1 = S.save.keys, c1 = S.save.coins, op1 = S.save.chests.opened, cl1 = S.save.attendance.claimed.length;
          const r1 = S.attendance.claim(3); out.sameDay = { ok: r1.ok, reason: r1.reason };
          const r2 = S.attendance.claim(2); out.again = { ok: r2.ok, reason: r2.reason };
          out.noDouble = S.save.keys === k1 && S.save.coins === c1 && S.save.chests.opened === op1 && S.save.attendance.claimed.length === cl1;
          const st = S.attendance.state(); out.st = { claimedToday: st.claimedToday, canClaimToday: st.canClaimToday, nextDay: st.nextDay, claimed: st.claimed.slice() };
          const msJan2 = Date.parse('2027-01-02T03:00:00Z');
          const r3 = S.attendance.claim(3, msJan2); out.nextDay = { ok: r3.ok, day: r3.day, chest: r3.chest, direct: r3.direct, today: r3.today };
          const r4 = S.attendance.claim(4, msJan2); out.nextSame = { ok: r4.ok, reason: r4.reason };
          S.save.attendance = { last: '2027-01-01', days: 5, claimed: [], claimDate: '', month: '2027-01' };
          const ro = S.attendance.claim(2); out.order = { ok: ro.ok, reason: ro.reason };
          S.save.attendance = { last: '2027-01-01', days: 1, claimed: [1], claimDate: '', month: '2027-01' };
          const rl = S.attendance.claim(2); out.locked = { ok: rl.ok, reason: rl.reason, remain: rl.remain };
          const rcl = S.attendance.claim(1); out.claimedDay = { ok: rcl.ok, reason: rcl.reason };
          const rbad = S.attendance.claim(99); out.bad = { ok: rbad.ok, reason: rbad.reason };
          // 월간 리셋: 1월 30/30 완주 → 2월 1일(KST) 새 사이클
          S.save.attendance = { last: '2027-01-30', days: 30, claimed: Array.from({ length: 30 }, (_, i) => i + 1), claimDate: '2027-01-30', month: '2027-01' };
          const msJan31 = Date.parse('2027-01-31T03:00:00Z'); const stJan = S.attendance.state(msJan31);
          out.jan = { done: stJan.done, month: stJan.month, claimedCount: stJan.claimedCount };
          const msFeb = Date.parse('2027-01-31T15:30:00Z');
          const tk = S.attendance.tick(msFeb); const stF = S.attendance.state(msFeb);
          out.feb = { changed: tk.changed, days: stF.days, month: stF.month, claimed: stF.claimed.slice(), nextDay: stF.nextDay, canClaimToday: stF.canClaimToday };
          S.save.chests.slots = [null, null, null, null]; S.save.keys = 5; S.save.coins = 1000;
          const rf = S.attendance.claim(1, msFeb); out.febClaim = { ok: rf.ok, day: rf.day, chest: rf.chest, direct: rf.direct, openedOk: !!(rf.opened && rf.opened.ok) };
          return out; }""")
        ok3 = (w3['r0']['ok'] and w3['r0']['direct'] and w3['sameDay'] == {'ok': False, 'reason': 'today'} and w3['again'] == {'ok': False, 'reason': 'claimed'}
               and w3['noDouble'] and w3['st']['claimedToday'] and not w3['st']['canClaimToday'] and w3['st']['nextDay'] == 3 and w3['st']['claimed'] == [1, 2]
               and w3['nextDay']['ok'] and w3['nextDay']['day'] == 3 and w3['nextDay']['chest'] == 'rare' and w3['nextDay']['direct'] and w3['nextDay']['today'] == '2027-01-02'
               and w3['nextSame'] == {'ok': False, 'reason': 'today'}
               and w3['order'] == {'ok': False, 'reason': 'order'} and w3['locked']['ok'] is False and w3['locked']['reason'] == 'locked' and w3['locked']['remain'] == 1
               and w3['claimedDay']['reason'] == 'claimed' and w3['bad']['ok'] is False and w3['bad']['reason'] == 'day'
               and w3['jan']['done'] and w3['jan']['claimedCount'] == 30 and w3['feb']['changed'] and w3['feb']['days'] == 1 and w3['feb']['month'] == '2027-02'
               and w3['feb']['claimed'] == [] and w3['feb']['nextDay'] == 1 and w3['feb']['canClaimToday']
               and w3['febClaim']['ok'] and w3['febClaim']['day'] == 1 and w3['febClaim']['chest'] is None and w3['febClaim']['openedOk'] is False)
        check('W3 익스플로잇 가드 — 같은 날 재수령 today · 재수령 claimed · 순서 order · 잠김 locked · 잘못된 일차 day · 재화/개봉 중복 0 · 다음 날 허용 · 2월 월간 리셋(1일차부터)', ok3, w3)
        w3b_pre = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.ui.closeChestReward(true); S.ui.closeBenefit(); S.ui.closeKeyChest();
          S.save.chests.slots = [null, null, null, null]; S.save.keys = 5; S.save.coins = 1000;
          S.save.attendance = { last: '2027-01-01', days: 10, claimed: [1], claimDate: '', month: '2027-01' };
          const r = S.attendance.claim(2);   /* 수령으로 persist → 새로고침 뒤에도 기록 유지 확인 */
          return { ok: r.ok, direct: r.direct, claimed: S.save.attendance.claimed.slice() }; }""")
        pg.reload(wait_until='commit', timeout=60000)
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(700)
        w3r = pg.evaluate("""() => { const S = window.__SR; const pre = { keys: S.save.keys, coins: S.save.coins, opened: S.save.chests.opened };
          const r = S.attendance.claim(3); const st = S.attendance.state();
          return { ok: r.ok, reason: r.reason, claimed: S.save.attendance.claimed.slice(), claimDate: S.save.attendance.claimDate,
            claimedToday: st.claimedToday, noDouble: S.save.keys === pre.keys && S.save.coins === pre.coins && S.save.chests.opened === pre.opened }; }""")
        check('W3b 새로고침 후에도 수령 기록 유지 — claimed %s · 오늘 재수령 차단(%s) · 재화/개봉 중복 0' % (w3r['claimed'], w3r['reason']),
              w3b_pre['ok'] and w3b_pre['direct'] and w3b_pre['claimed'] == [1, 2] and (not w3r['ok']) and w3r['reason'] == 'today' and w3r['claimed'] == [1, 2] and w3r['claimDate'] == '2027-01-01' and w3r['claimedToday'] and w3r['noDouble'], {'pre': w3b_pre, 'post': w3r})

        # ---------------- W4 출석 상자 6종 모두 즉시 개봉 (4칸 만실에서도 슬롯/열쇠 무관) ----------------
        w4 = pg.evaluate("""() => { const S = window.__SR; S.ui.closeChestReward(true); S.ui.closeBenefit(); S.ui.closeKeyChest();
          const out = [];
          const full = () => [{type:'wood',state:'locked',endsAt:0},{type:'rare',state:'locked',endsAt:0},{type:'epic',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
          for (const d of [2, 3, 5, 10, 15, 30]) {
            S.save.chests.slots = full(); S.save.keys = 7; S.save.coins = 1000;
            S.save.attendance = { last: '2027-01-01', days: 30, claimed: Array.from({ length: d - 1 }, (_, i) => i + 1), claimDate: '', month: '2027-01' };
            const rw = S.attendance.rewardOf(d);
            const k0 = S.save.keys, c0 = S.save.coins, op0 = S.save.chests.opened;
            const r = S.attendance.claim(d);
            const coinReward = r.opened ? ((r.opened.coins || 0) + (r.opened.bonusCoin || 0)) : -1;
            out.push({ d, rwText: rw.text, chest: rw.chest, keys: rw.keys || 0, gold: rw.gold || 0, ok: r.ok, direct: r.direct, placed: r.placed,
              openedOk: !!(r.opened && r.opened.ok), openedType: r.opened && r.opened.type, rewardTypeOk: !!(r.opened && r.opened.type === rw.chest && r.opened.direct && r.opened.index === -1 && r.opened.keyUsed === 0),
              keysDelta: S.save.keys - k0, coinsDelta: S.save.coins - c0, coinReward,
              slots: S.save.chests.slots.map((c) => c ? (c.type + ':' + c.state + ':' + c.endsAt) : null),
              slotsOk: S.save.chests.slots.filter(Boolean).every((c) => c.state === 'locked' && c.endsAt === 0),
              openedDelta: S.save.chests.opened - op0 });
          }
          S.save.chests.slots = [null, null, null, null]; S.save.keys = 7; S.save.coins = 1000;
          S.save.attendance = { last: '2027-01-01', days: 10, claimed: [1], claimDate: '', month: '2027-01' };
          const re = S.attendance.claim(2);
          const emptySlots = S.save.chests.slots.map((c) => c ? c.type : null);
          return { rows: out, emptySlots, emptyOk: re.ok && re.direct && re.placed === false && !!(re.opened && re.opened.ok), emptyKeys: S.save.keys }; }""")
        ok4 = True; bad4 = []
        for row in w4['rows']:
            good = (row['ok'] and row['direct'] and row['placed'] is False and row['openedOk'] and row['rewardTypeOk'] and row['openedType'] == row['chest']
                    and row['keysDelta'] == row['keys'] and row['coinsDelta'] == row['gold'] + row['coinReward'] and row['coinReward'] >= 0
                    and row['slots'] == ['wood:locked:0', 'rare:locked:0', 'epic:locked:0', 'wood:locked:0'] and row['slotsOk'] and row['openedDelta'] == 1)
            if not good: ok4 = False; bad4.append(row)
        ok4 = ok4 and w4['emptyOk'] and w4['emptySlots'] == [None, None, None, None] and w4['emptyKeys'] == 7
        check('W4 출석 상자 6종(2·3·5·10·15·30일) 전부 즉시 개봉 — 4칸 만실에서 슬롯 locked 그대로 · 열쇠 순지급(차감 0) · 골드 정확 · 빈 슬롯도 안 씀', ok4, bad4 or w4)

        # ---------------- W5 승급전 BOSS 배지 vs 힌트 겹침 0 ----------------
        pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
        pg.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.setTrophy(300); S.setUnlockedLeague(0); S.toMenu(); S.boss.start(); }""")
        pg.wait_for_timeout(400)
        w5a = pg.evaluate("""() => { const S = window.__SR; const G = S.G; try { S.boss.skipIntro(); } catch (e) {}
          for (let i = 0; i < 40; i++) S.tick(1/60);
          if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('long');
          for (let i = 0; i < 86; i++) S.tick(1/60);
          const t = document.getElementById('toast'), h = document.getElementById('hint');
          return { now: +G.now.toFixed(2), phase: G.phase, rival: G.rival && G.rival.name, boss: !!(G.rival && G.rival.boss),
            toastCls: t ? t.className : null, toastTxt: t ? t.textContent : null, hintShow: h.classList.contains('show'), hintTxt: h.textContent }; }""")
        pg.wait_for_timeout(520)
        pg.evaluate("() => window.__SR.render()")
        w5b = pg.evaluate(RECTS)
        ok5a = (w5a['boss'] and w5a['rival'] == '네트 마스터' and w5a['toastTxt'] == '🔥 승급전 BOSS · 네트 마스터'
                and w5b['els']['toast']['show'] and w5b['els']['toast']['op'] >= 0.9 and not w5b['els']['hint']['show'] and w5b['els']['hint']['op'] <= 0.05
                and not w5b['overlaps'] and w5b['els']['toast']['z'] == '120' and w5b['els']['hint']['z'] == '121')
        check('W5a 승급전 BOSS 토스트 상태 — 앞서 뜬 힌트는 숨김(#hint show=%s · opacity %.2f) · "승급전 BOSS · 네트 마스터" 배지 단독(불투명 %.2f) · 겹침 0'
              % (w5b['els']['hint']['show'], w5b['els']['hint']['op'], w5b['els']['toast']['op']), ok5a, {'a': w5a, 'b': w5b})
        pg.evaluate("""() => { const S = window.__SR; for (let i = 0; i < 70; i++) S.tick(1/60); S.render(); }""")
        pg.wait_for_timeout(600)
        pg.evaluate("() => window.__SR.render()")
        w5c = pg.evaluate(RECTS)
        w5d = pg.evaluate("() => { const h = document.getElementById('hint'); return { hintShow: h.classList.contains('show'), hintTxt: h.textContent }; }")
        ok5b = (w5d['hintShow'] and w5d['hintTxt'] == '네트 앞을 지배한다… 짧은 공을 조심해!' and w5c['els']['hint']['show'] and w5c['els']['hint']['op'] >= 0.9
                and not w5c['els']['toast']['show'] and w5c['els']['toast']['op'] <= 0.05 and not w5c['overlaps'])
        check('W5b 힌트 전환 상태 — 힌트가 뜨면 배지 토스트 즉시 내림(show=%s · opacity %.2f) · 힌트 본문 "%s"(%.2f) · 겹침 0'
              % (w5c['els']['toast']['show'], w5c['els']['toast']['op'], w5c['els']['hint']['txt'][:24], w5c['els']['hint']['op']), ok5b, {'c': w5c, 'd': w5d})
        pg.evaluate("() => { const S = window.__SR; S.ui.hint(''); S.toMenu(); }")
        pg.wait_for_timeout(300)

        # ---------------- W6 NEW RECORD 스매시 배지 — 위로 34% 이동, 임팩트/힌트/전술 배지와 겹침 0 ----------------
        w6 = pg.evaluate(r"""() => { const S = window.__SR; const G = S.G, P = S.P, b = S.body();
          const clamp = (v,a,c) => Math.max(a, Math.min(c, v));
          S.toMenu(); S.setTrophy(0); S.setUnlockedLeague(0); S.G.pause = false;
          S.save.settings.diff = 'rookie'; S.save.settings.diffAutoOff = true; S.save.settings.style = 'attacker'; S.save.profile.level = 8;
          S.save.stats = { stamina: 5, speed: 5, power: 5 }; if (S.save.record) S.save.record.maxKmh = 0;
          S.start({ view: '3p' }); S.step(0.15);
          let bx = P.x, bz = P.z, tx = bx, tz = bz, frame = 0, prevLast = G.lastHit, inc = null, lastG = null;
          let smashAt = -1, recAt = -1, recTxt = '';
          while (frame < 20000) {
            frame++; const t = frame / 60;
            if (G.phase === 'over') break;
            if (G.phase === 'serve') { bx = P.x; bz = P.z; if (G.match.server === 'me' && !G.serveTaken) S.serve('long'); }
            const gd = S.guide();
            if (G.phase === 'rally' && G.lastHit === 'ai' && gd && gd.on && gd.in !== false) {
              if (!inc || Math.abs(gd.x - lastG.x) > 0.02 || Math.abs(gd.z - lastG.z) > 0.02) { lastG = { x: gd.x, z: gd.z }; inc = { reactAt: t + 0.2, tgtX: clamp(gd.x, -2.9, 2.9), tgtZ: clamp(gd.z - 0.35, -6.2, -1.15), swung: false }; }
            }
            if (G.phase === 'rally' && inc && G.lastHit === 'ai') {
              if (t >= inc.reactAt) { tx = inc.tgtX; tz = inc.tgtZ; }
              const dx = tx - bx, dz = tz - bz, d = Math.hypot(dx, dz);
              if (d > 0.02) { const st = Math.min(d, 4.6 / 60); bx += dx / d * st; bz += dz / d * st; }
              S.pos(bx, bz);
            }
            if (G.phase === 'rally' && inc && G.lastHit === 'ai' && G.sh && !G.sh.landed && !inc.swung && !b.swingState) {
              const rr = S.reach();
              if (rr && rr.ok && G.sh.y > 0.25 && G.sh.y < 3.2) {
                let type = 'clear', power = 0.85; const hi = G.sh.y, cz = G.sh.z;
                if (hi > 1.9) { type = 'smash'; power = 0.92; } else if (hi > 1.3) { type = 'clear'; power = 0.86; } else { type = 'lift'; power = 0.8; }
                S.swing({ type, power, aim: 0 }); inc.swung = true;
              }
            }
            S.tick(1 / 60);
            if (G.lastHit === 'me' && prevLast !== 'me') {
              if (G.lastShotType === 'smash' && smashAt < 0 && frame > 200) smashAt = frame;
              const sb = document.getElementById('speed-badge');
              if (recAt < 0 && sb && sb.classList.contains('show') && sb.classList.contains('record')) { recAt = frame; recTxt = sb.textContent.trim().replace(/\s+/g, ' '); }
            }
            prevLast = G.lastHit;
            if (smashAt > 0 && frame >= smashAt) { if (frame >= smashAt + 1) break; }
          }
          G.pause = true; S.render();
          const sb = document.getElementById('speed-badge'); const rec = document.getElementById('speed-rec');
          const rc = sb ? sb.getBoundingClientRect() : null; const cs = sb ? getComputedStyle(sb) : null;
          const r2 = (id) => { const e = document.getElementById(id); if (!e) return null; const bb = e.getBoundingClientRect(); const c2 = getComputedStyle(e); return { x: Math.round(bb.x), y: Math.round(bb.y), w: Math.round(bb.width), h: Math.round(bb.height), op: +(+c2.opacity).toFixed(2), show: e.classList.contains('show'), txt: (e.textContent || '').trim().slice(0, 50) }; };
          return { frame, smashAt, recAt, recTxt, phase: G.phase, vh: window.innerHeight, vw: window.innerWidth,
            badge: sb ? { show: sb.classList.contains('show'), record: sb.classList.contains('record'), x: Math.round(rc.x), y: Math.round(rc.y), w: Math.round(rc.width), h: Math.round(rc.height), top: cs.top, op: +(+cs.opacity).toFixed(2), recShown: rec ? getComputedStyle(rec).display !== 'none' : false } : null,
            hint: r2('hint'), tactic: r2('tactic-hud'), toast: r2('toast') }; }""")
        w6b = {}
        if w6['badge']:
            b6 = w6['badge']; cy = b6['y'] + b6['h'] / 2.0
            w6b = {'centerY': round(cy, 1), 'expect': round(0.34 * w6['vh'], 1), 'bottom': b6['y'] + b6['h'], 'hintBottom': (w6['hint']['y'] + w6['hint']['h']) if w6['hint'] and w6['hint']['show'] else None}
            ok6 = (w6['recAt'] > 0 and b6['show'] and b6['record'] and b6['recShown'] and 'NEW RECORD' in w6['recTxt'] and b6['op'] >= 0.9
                   and abs(cy - 0.34 * w6['vh']) <= 3.0 and (b6['y'] + b6['h']) <= 0.40 * w6['vh']
                   and (not (w6['hint'] and w6['hint']['show']) or b6['y'] >= w6['hint']['y'] + w6['hint']['h'])
                   and (not (w6['tactic'] and w6['tactic']['show'] and w6['tactic']['h'] > 0) or b6['y'] >= w6['tactic']['y'] + w6['tactic']['h']))
        else:
            ok6 = False
        check('W6 NEW RECORD 스매시 배지 — 34%% 위치(중심 %.1fpx ≈ %.1fpx) · 하단 %spx ≤ 40%%(337.6) · 힌트 박스 하단(%s)과 겹침 0 · %s'
              % (w6b.get('centerY', -1), w6b.get('expect', -1), w6b.get('bottom', -1), w6b.get('hintBottom'), w6.get('recTxt', '')), ok6, w6)
        # 콜아웃(인게임 기술/구질 콜아웃) 뒤에도 상자 모달 닫기 상태(this._co)가 깨지지 않는지
        w6c = pg.evaluate("""() => { const S = window.__SR; const out = {};
          S.ui.callout('테스트 콜아웃', '', 50); out.coIsNumber = typeof S.ui._co === 'number'; out.coT = typeof S.ui._coT;
          let threw = null; try { S.ui.closeChestReward(true); } catch (e) { threw = String(e); }
          out.threw = threw; out.chestOpen = !!S.ui.chestState().open; S.ui.callout('', '', 50);
          return out; }""")
        check('W6b 콜아웃 타이머(_coT) 분리 — 콜아웃 뒤 closeChestReward 예외 0 · 상자 개봉 상태(_co) 숫자 덮어쓰기 0',
              (not w6c['coIsNumber']) and w6c['coT'] == 'number' and w6c['threw'] is None and not w6c['chestOpen'], w6c)

        # ---------------- W7 ko/en 넘침 0 · 영문 번역 (390 + 320) ----------------
        pg.evaluate("""() => { const S = window.__SR; S.G.pause = false; try { S.toMenu(); } catch (e) {}
          S.admin.unlock(); S.save.chests.slots = [null, null, null, null]; S.save.keys = 5; S.save.coins = 1000;
          S.save.attendance = { last: '2027-01-01', days: 10, claimed: [1, 2, 3, 4], claimDate: '', month: '2027-01' };
          window.I18N.setLang('ko'); S.ui.closeChestReward(true); S.ui.openBenefit('attend'); }""")
        pg.wait_for_timeout(400)
        w7ko = pg.evaluate("""() => { const S = window.__SR; const note = document.querySelector('#bn-attend .att-note'); const card = document.querySelector('#benefit .benefit-card');
          const r = document.documentElement;
          return { note: note ? note.textContent : '', docW: [r.scrollWidth, r.clientWidth], cardW: card ? [card.scrollWidth, card.clientWidth] : null,
            over: document.querySelectorAll('#bn-attend *').length }; }""")
        ok7a = ('출석 상자 보상은 대기 시간·열쇠 없이 수령 즉시 개봉돼요' in w7ko['note'] and w7ko['docW'][0] <= w7ko['docW'][1] + 1
                and w7ko['cardW'][0] <= w7ko['cardW'][1] + 1)
        check('W7a 출석 달력 문구 — "출석 상자 보상은 대기 시간·열쇠 없이 수령 즉시 개봉돼요" · 390 가로 넘침 0(doc %s · card %s)' % (w7ko['docW'], w7ko['cardW']), ok7a, w7ko)
        pg.evaluate("() => { window.I18N.setLang('en'); window.__SR.ui.renderBenefit(); }")
        pg.wait_for_timeout(400)
        w7en = pg.evaluate("""() => { const b = document.getElementById('benefit'); const out = [];
          const w = document.createTreeWalker(b, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (!/[\\uac00-\\ud7a3]/.test(s)) continue; const e = n.parentElement; if (!e || e.closest('.hidden')) continue;
            const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue; const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue;
            const t = s.trim(); if (t && t !== '한국어') out.push(t.slice(0, 40)); }
          const note = document.querySelector('#bn-attend .att-note'); const card = document.querySelector('#benefit .benefit-card'); const r2 = document.documentElement;
          return { kor: [...new Set(out)], note: note ? note.textContent : '', docW: [r2.scrollWidth, r2.clientWidth], cardW: card ? [card.scrollWidth, card.clientWidth] : null }; }""")
        ok7b = (not w7en['kor']) and ('Attendance chest rewards open the moment you claim them' in w7en['note']) and w7en['docW'][0] <= w7en['docW'][1] + 1 and w7en['cardW'][0] <= w7en['cardW'][1] + 1
        check('W7b 영문 출석 달력 — 잔존 한국어 0 · 즉시 개봉 문구 번역 · 390 가로 넘침 0(doc %s · card %s)' % (w7en['docW'], w7en['cardW']), ok7b, w7en)
        # 영문 토스트 + 즉시 개봉 모달
        pg.evaluate("() => { document.querySelector('#bn-attend [data-att-claim]').click(); }")
        pg.wait_for_timeout(400)
        w7en2 = pg.evaluate("""() => { const S = window.__SR; const t = document.getElementById('toast'); const bb = t.getBoundingClientRect(); const co = document.getElementById('chestopen');
          const card = co.querySelector('.chest-card'); const cb = card ? card.getBoundingClientRect() : null;
          return { toast: t.textContent, toastRect: [Math.round(bb.x), Math.round(bb.right), Math.round(bb.y), Math.round(bb.height)],
            chestopen: !co.classList.contains('hidden'), title: (document.getElementById('chest-title') || {}).textContent,
            docW: [document.documentElement.scrollWidth, document.documentElement.clientWidth], claimed: S.save.attendance.claimed.slice() }; }""")
        ok7c = (w7en2['toast'] == '📅 Day 5 attendance reward! Epic Chest + 🔑 +1 · opened instantly!' and w7en2['chestopen'] and w7en2['title'] == 'Epic Chest'
                and w7en2['toastRect'][0] >= 0 and w7en2['toastRect'][1] <= 390 and w7en2['docW'][0] <= w7en2['docW'][1] + 1)
        check('W7c 영문 토스트/모달 — "%s" · Epic Chest 모달 즉시 열림 · 토스트 가로 범위 %s ⊆ 390' % (w7en2['toast'], w7en2['toastRect'][:2]), ok7c, w7en2)
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); window.I18N.setLang('ko'); window.__SR.toMenu(); }")
        pg.wait_for_timeout(250)

        # W8 320×568 ko/en — 출석 달력 + 즉시 개봉 모달 가로 넘침 0
        ctx3, pg3 = mk(br, 320, 568, errs)
        for lg in ('ko', 'en'):
            pg3.evaluate("(l) => window.I18N.setLang(l)", lg)
            pg3.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.save.chests.slots = [null, null, null, null]; S.save.keys = 5; S.save.coins = 1000;
              S.save.attendance = { last: '2027-01-01', days: 10, claimed: [1, 2, 3, 4], claimDate: '', month: '2027-01' };
              S.toMenu(); if (S.ui.closeChestReward) S.ui.closeChestReward(true); S.ui.openBenefit('attend'); }""")
            pg3.wait_for_timeout(350)
            o1 = pg3.evaluate("""() => { const r = document.documentElement; const c = document.querySelector('#benefit .benefit-card');
              return { doc: [r.scrollWidth, r.clientWidth], card: c ? [c.scrollWidth, c.clientWidth] : null }; }""")
            pg3.evaluate("() => { document.querySelector('#bn-attend [data-att-claim]').click(); }")
            pg3.wait_for_timeout(350)
            o2 = pg3.evaluate("""() => { const r = document.documentElement; const co = document.getElementById('chestopen');
              const cnt = co.querySelector('.chest-count') || co.querySelector('.co-card'); const cb = cnt ? cnt.getBoundingClientRect() : null;
              return { doc: [r.scrollWidth, r.clientWidth], open: !co.classList.contains('hidden'), card: cb ? [Math.round(cb.x), Math.round(cb.right), Math.round(cb.y), Math.round(cb.bottom)] : null,
                title: (document.getElementById('chest-title') || {}).textContent, toast: (document.getElementById('toast') || {}).textContent }; }""")
            ok8 = (o1['doc'][0] <= o1['doc'][1] + 1 and (o1['card'] is None or o1['card'][0] <= o1['card'][1] + 1)
                   and o2['doc'][0] <= o2['doc'][1] + 1 and o2['open'] and (o2['card'] is None or (o2['card'][0] >= -1 and o2['card'][1] <= 321)))
            check('W8 320×568 %s — 출석 달력·즉시 개봉 모달 가로 넘침 0 (달력 doc %s · 모달 doc %s · 카드 %s)' % (lg, o1['doc'], o2['doc'], o2['card']), ok8, {'o1': o1, 'o2': o2})
            pg3.evaluate("() => { window.__SR.ui.closeChestReward(true); window.I18N.setLang('ko'); }")
        ctx3.close()

        # ---------------- W9 상자 시스템 회귀 0 — 일반 슬롯 상자는 그대로 시간/열쇠 ----------------
        w9 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.ui.closeChestReward(true); S.ui.closeBenefit();
          S.save.chests.slots = [null, null, null, null]; S.save.keys = 10; S.save.coins = 0;
          S.save.attendance = { last: '2027-01-01', days: 1, claimed: [1], claimDate: '2027-01-01', month: '2027-01' };
          const g = S.chests.grant('wood'); const sl = S.save.chests.slots[0];
          const filled = S.save.chests.slots.filter(Boolean).length;
          const r = S.chests.open(0, true);   // 슬롯 상자 = 열쇠 1개 차감 후 개봉(기존 시스템 유지)
          return { gOk: !!g.ok, filled, slotType: sl ? sl.type : null, slotState: sl ? sl.state : null,
            openOk: !!(r && r.ok), keyUsed: r && r.keyUsed, keys: S.save.keys, slots: S.save.chests.slots.filter(Boolean).length }; }""")
        ok9 = w9['gOk'] and w9['filled'] == 1 and w9['slotType'] == 'wood' and w9['slotState'] == 'locked' and w9['openOk'] and w9['keyUsed'] == 1 and w9['keys'] == 9 and w9['slots'] == 0
        check('W9 상자 시스템 회귀 0 — 시합 승리 상자는 슬롯 locked 저장 유지 · 슬롯 상자 열기=🔑1 차감 후 개봉(10→9)', ok9, w9)

        check('W10 콘솔 오류 0 (%d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:4])
        ctx.close()
        br.close()
except Exception:
    import traceback
    check('EX 예외 없이 전체 시나리오 완주', False, traceback.format_exc()[-600:])

npass = sum(1 for r in res if r['ok'])
print('\n== v1.29.02 verify: %d/%d PASS ==' % (npass, len(res)), flush=True)
json.dump({'ver': VER, 'pass': npass, 'total': len(res), 'fails': fails, 'results': res}, open(os.path.join(SCR, 'verify-v12902.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
sys.exit(0 if not fails else 1)
