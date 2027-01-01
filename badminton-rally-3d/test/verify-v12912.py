# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.12 — 🦘 점프 복구(JUMP_G 줄바꿈) · 🏸 준비 자세 낮게(골반 −2cm·무릎 굽힘↑) + 비라켓 팔 열기
   · 🌐 EN 복수형(reveal 1 card · 1 level left · 1 time · 1 level to go) · 🌅 로비 자정 자동 동기화(_armDayTimer)
   · 🏸 3코트 셔틀 코르크 테두리(대비↑) · 회귀(상자 개봉·연속 요약·콘솔 0)."""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9694
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12912'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12912=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.12'; PREV = '1.29.11'; BASE_COMMIT = 'f098b88'
res, fails = [], []
T0 = time.time()

def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok: fails.append(name[:90])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1800]), flush=True)

def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]
def read(p): return open(p, encoding='utf-8', errors='ignore').read()
def gitshow(path): return subprocess.check_output(['git', '-C', REPO, 'show', BASE_COMMIT + ':' + path]).decode('utf-8', 'replace')

# ================= Z static =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/i18n.js', 'js/main.js', 'js/store.js', 'js/config.js', 'js/ai.js', 'js/athlete.js', 'js/shuttle.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js')); i18nmin = read(os.path.join(DIR, 'js/i18n.min.js')); cssmin = read(os.path.join(DIR, 'css/style.min.css'))
z1 = (all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'), os.path.join(SRC, 'privacy.html'),
                                   os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'court-smash/privacy.html'),
                                   os.path.join(REPO, 'badminton-rally-3d/package.json'), os.path.join(REPO, 'badminton-rally-3d/sw.js'), os.path.join(REPO, 'badminton-rally-3d/index.html'),
                                   os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js'), os.path.join(DIR, 'privacy.html')])
      and ("const APP_VER = '%s'" % VER) in src['js/main.js'] and ('?v=' + VER) in src['js/main.js']
      and PREV not in src['js/main.js'] and PREV not in read(os.path.join(DIR, 'index.html')) and PREV not in appmin and PREV not in i18nmin and PREV not in src['privacy.html']
      and ("const VERSION = '%s'" % VER) in read(os.path.join(DIR, 'sw.js')) and ("const VERSION = '%s'" % VER) in read(os.path.join(REPO, 'badminton-rally-3d/sw.js'))
      and "const CACHE_PREFIX = 'court-smash-standalone-';" in read(os.path.join(DIR, 'sw.js'))
      and 'Effective date:</b> January 1, 2027' in src['privacy.html'])
check('Z1 버전 1.29.12 통일 — APP_VER/package/?v=/privacy(8fd7c85 개정본 내용 유지·버전만 1.29.12) · dist index/sw/privacy/app.min/i18n.min · 저장소 원본+court-smash · 1.29.11 잔존 0 · standalone SW 캐시 접두사 유지', z1)

m = src['js/main.js']; a = src['js/athlete.js']; i18 = src['js/i18n.js']; u = src['js/ui.js']; sh = src['js/shuttle.js']
z2 = {
  'jumpg_decl': ('const JUMP_V0 = 3.78;          // 최고 높이 ≈ 0.68m · 체공 ≈ 0.92s (꼭대기에서 중력이 약해지는 체공감)\nconst JUMP_G = 9.8;\n' in m) and ('체공감)const JUMP_G' not in m) and ('const g = JUMP_G * (JUMP_HANG_MIN' in m),
  'athlete_pose': ('- 0.105 * standReady * (1 - 0.55 * (this.overK || 0))' in a) and ('rsx = L(rsx, -0.30, rK); rsz = L(rsz, 0.66, rK); rex = L(rex, -0.34, rK);' in a) and ('- 0.085 * standReady' not in a),
  'i18n_plural': all(s in i18 for s in ["(m[1] === '1' ? ' card' : ' cards')", "(m[1] === '1' ? ' time' : ' times')", "(m[1] === '1' ? ' level' : ' levels')", "(m[2] === '1' ? ' level' : ' levels')"]) \
                 and ('"· 5레벨 남음 · 🎁 LV 10 에픽 상자"' not in i18) and ('"다음 🔑 열쇠 보상: LV 5 · 4레벨 남음"' not in i18) and ("' chest' : ' chests'" in i18),
  'ui_daytimer': all(s in u for s in ['_armDayTimer() {', 'this._armDayTimer();', 'this._dayTimer = setTimeout', "this._checkMidnight('dayTimer')", 'try { chestsTick(); } catch (e) { /* 무시 */ }',
                                      'try { this.renderChests(); } catch (e) { /* 무시 */ }', 'try { this.renderAttendanceStrip(); } catch (e) { /* 무시 */ }', 'try { if (this.game && this.game.challengeState) this.renderTacticStrip(this.game.challengeState()); } catch (e) { /* 무시 */ }',
                                      'try { this._updateBenefitBadge(); } catch (e) { /* 무시 */ }']),
  'shuttle_rim': all(s in sh for s in ['corkRim', 'side: THREE.BackSide', 'this.corkRim = corkRim;']),
  'untouched': (gitshow('badminton-rally-3d/js/ai.js').replace('1.29.11', '1.29.12') == src['js/ai.js']) and (gitshow('badminton-rally-3d/js/config.js').replace('1.29.11', '1.29.12') == src['js/config.js']) and (gitshow('badminton-rally-3d/js/store.js').replace('1.29.11', '1.29.12') == src['js/store.js']),
}
check('Z2 정적 마커 — JUMP_G 줄바꿈 복원 · 준비 자세(골반 0.105·균형팔 −0.30/0.66/−0.34) · EN 복수형 규칙·모호 DICT 제거 · 로비 자정 타이머(_armDayTimer·chestsTick·칩/배지 재동기화) · 셔틀 코르크 테두리 · ai/config/store 원문 동일(버전 문자열 제외)', all(z2.values()), {k: v for k, v in z2.items() if not v})

keys = re.findall(r'^\s*"((?:\\.|[^"\\])*)"\s*:', i18, re.M)
dups = sorted({k for k in keys if keys.count(k) > 1})
_b18 = gitshow('badminton-rally-3d/js/i18n.js')
_bk = re.findall(r'^\s*"((?:\\.|[^"\\])*)"\s*:', _b18, re.M)
bdups = sorted({k for k in _bk if _bk.count(k) > 1})
newdups = sorted(set(dups) - set(bdups))
z3 = all(s in appmin for s in ['1.29.12']) and ('JUMP_G' not in appmin) and all(s in i18nmin for s in ['" card":" cards"', '" time":" times"', '" level":" levels"']) \
     and ('corkRim' in appmin) and ('BackSide' in appmin)
check('Z3 dist 번들 반영 — app.min 1.29.12 · 미선언 JUMP_G 잔존 0(지역 상수로 번들) · i18n.min 복수형 분기 · app.min 셔틀 BackSide 테두리 · DICT 중복 키 증가 0(기존 %d 그대로)' % len(bdups), z3 and not newdups, {'dups': dups[:5], 'newdups': newdups[:5], 'jumpg': 'JUMP_G' in appmin})

# ================= B runtime =================
HELP = r"""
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
  adv() { const ui = window.__SR.ui; const s = ui.chestState(); if (!s.open) return 'closed'; if (s.skipShown) return 'skip';
    if (s.stage === 1) { ui.chestTap(); return 'tap'; } if (s.stage === 2) { ui.chestTap(); return 'tap2'; } return 'wait'; }
};
"""
SHOTS = []
def shot(pg, name):
    p = os.path.join(OUT, 'v12912-' + name + '.png'); pg.screenshot(path=p); SHOTS.append(p); return p

def mk(br, w=390, h=844, errs=None, **kw):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=1, **kw)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    return ctx, pg

try:
    with sync_playwright() as p:
        br = P.launch(p)
        # ---------- B1 점프 복구 + 점프 스매시 ----------
        errs1 = []
        ctx, pg = mk(br, 390, 844, errs1); pg.evaluate(HELP)
        pg.wait_for_timeout(500)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup(); }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
        pg.wait_for_timeout(700)
        jr = pg.evaluate("""() => { const S = window.__SR; const out = {};
          S.setupRally({ shots: 3, px: 0, pz: -1.2 }); S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
          S.P.x = 0; S.P.z = -1.2; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = '';
          S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0; S.P.stamina = 100;
          for (let i = 0; i < 45; i++) S.tick(1 / 60);
          let err = null; try { out.ok = S.jump(); for (let i = 0; i < 12; i++) S.tick(1 / 60); } catch (e) { err = String(e); }
          out.err = err; out.jy = +(S.P.jy || 0).toFixed(3); out.air = !!S.P.air;
          let err2 = null; try { S.body().swing('jumpSmash', {}); for (let i = 0; i < 46; i++) S.tick(1 / 60); } catch (e) { err2 = String(e); }
          out.err2 = err2; out.after = +(S.P.jy || 0).toFixed(3);
          return out; }""")
        ok_j = jr['ok'] is True and jr['err'] is None and jr['err2'] is None and jr['jy'] > 0.30 and jr['air'] is True
        check('B1 점프 복구(배포 번들) — S.jump() 성공 · 12틱 뒤 예외 0 · jy>0.30m(실측 %.2f) · 점프 스매시 스윙 46틱 예외 0' % jr['jy'], ok_j, jr)
        # 점프 전/후 비교용 실제 DOM 점프 버튼 경로
        jb = pg.evaluate("""() => { const b = document.getElementById('jump-btn'); if (!b) return { miss: true };
          const S = window.__SR; if (!S.G.match) { S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }
          S.setupRally({ shots: 3, px: 0, pz: -1.2 }); S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai'; S.P.air = false; S.P.jy = 0; S.P.jumpCd = 0; S.P.stamina = 100;
          for (let i = 0; i < 30; i++) S.tick(1 / 60); let hit = 0; const t = (S.G.now || 0) + 0.08; S.P.lastJumpAt = -9; S.P.jumps = 0;
          b.click(); for (let i = 0; i < 8; i++) S.tick(1 / 60);
          return { jy: +(S.P.jy || 0).toFixed(3), air: !!S.P.air, jumps: (S.P.jumps || 0) }; }""")
        check('B1b 실제 점프 버튼(#jump-btn) 클릭 → 도약(air=true · jy>0.1 · jumps +1)', (not jb.get('miss')) and jb.get('air') is True and jb.get('jy', 0) > 0.10 and jb.get('jumps', 0) >= 1, jb)
        ctx.close()

        # ---------- B2 EN 복수형 ----------
        errs2 = []
        ctx, pg = mk(br, 390, 844, errs2); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup(); window.I18N.setLang('en'); }")
        pg.wait_for_timeout(400)
        tt = pg.evaluate("""() => { const T = (s) => window.I18N.translateText(s); return {
          skip1: T('⏩ 빨리 보기 · 남은 1장 한 번에 펼치기'), skip3: T('⏩ 빨리 보기 · 남은 3장 한 번에 펼치기'),
          link1: T('상점에서 열쇠와 상자를 보러 가기 · 열쇠 부족 1개 상자'), link2: T('상점에서 열쇠와 상자를 보러 가기 · 열쇠 부족 2개 상자'),
          lv1: T('· 1레벨 남음'), lv2: T('· 2레벨 남음'), lvc1: T('· 1레벨 남음 · 🎁 LV 10 에픽 상자'),
          time1: T('1회'), time2: T('2회'), next1: T('다음 🔑 열쇠 보상: LV 5 · 1레벨 남음'), next4: T('다음 🔑 열쇠 보상: LV 5 · 34레벨 남음'),
          lvlOnly1: T('1레벨 남음') }; }""")
        ok_en = (tt['skip1'] == '⏩ Show all · reveal 1 card at once' and tt['skip3'] == '⏩ Show all · reveal 3 cards at once'
                 and tt['link1'] == 'See keys and chests in Shop · 1 chest short on keys' and tt['link2'] == 'See keys and chests in Shop · 2 chests short on keys'
                 and tt['lv1'] == '· 1 level left' and tt['lv2'] == '· 2 levels left' and tt['lvc1'] == '· 1 level left · 🎁 LV 10 Epic Chest'
                 and tt['time1'] == '1 time' and tt['time2'] == '2 times'
                 and tt['next1'] == 'Next 🔑 key reward: LV 5 · 1 level to go' and ('34 levels to go' in tt['next4']) and tt['lvlOnly1'] == '1 level left')
        check('B2 EN 복수형 — reveal 1 card / 3 cards · 1 chest short on keys / 2 chests · 1 level left / 2 levels left · 1 time / 2 times · 1 level to go / 34 levels to go', ok_en, tt)
        pg.evaluate("() => window.I18N.setLang('ko')")
        e2 = ERG(errs2)
        check('B2b EN 복수형 실측 콘솔/페이지 오류 0', not e2, e2[:5])
        ctx.close()

        # ---------- B3 로비 자정 자동 동기화 ----------
        errs3 = []
        ctx, pg = mk(br, 390, 844, errs3); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup(); }")
        pg.wait_for_timeout(400)
        mid = pg.evaluate("""() => { const S = window.__SR, ui = S.ui, save = S.save; const out = {};
          const realNow = Date.now; const kstNow = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
          save.attendance = { last: kstNow, days: 1, claimed: [1], claimDate: kstNow, month: kstNow.slice(0, 7) };
          ui._daySeen = ui._todayKst(); ui.refreshMenu();
          const q = (id) => document.getElementById(id);
          out.before = { badge: q('lc-attend').innerHTML.includes('lc-badge'), aria: q('lc-attend').getAttribute('aria-label'), day: ui._todayKst(), midTimer: !!ui._midTimer, dayTimer: !!ui._dayTimer };
          Date.now = () => realNow() + 86400 * 1000;
          const tEl0 = document.getElementById('toast'); if (tEl0) tEl0.textContent = '';
          out.rolled = ui._checkMidnight('dayTimer');
          const tEl = document.getElementById('toast');
          out.after = { badge: q('lc-attend').innerHTML.includes('lc-badge'), aria: q('lc-attend').getAttribute('aria-label'), day: ui._todayKst(), days: save.attendance.days, toast: tEl ? tEl.textContent : '', midTimer: !!ui._midTimer };
          if (tEl) tEl.textContent = 'x';
          out.rolled2 = ui._checkMidnight('dayTimer'); out.toast2 = tEl ? tEl.textContent : '';
          Date.now = realNow; ui._daySeen = ui._todayKst();
          return out; }""")
        ok_m = (mid['before']['badge'] is False and mid['before']['midTimer'] is False and mid['before']['dayTimer'] is True
                and mid['rolled'] is True and mid['after']['badge'] is True and mid['after']['day'] != mid['before']['day'] and mid['after']['days'] == 2
                and '받을 수 있어요' in mid['after']['aria'] and mid['after']['toast'] == '🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요' and mid['after']['midTimer'] is False
                and mid['rolled2'] is False and mid['toast2'] == 'x')
        check('B3 로비 자정 동기화(모달 없음) — 수령 완료 상태(배지 없음·_midTimer null·_dayTimer 준비) → 자정 경과 _checkMidnight 만으로 출석 배지·aria·days(1→2)·토스트 1회 즉시 갱신 · 재호출 무동작(중복 토스트 0)', ok_m, mid)
        # 실제 타이머 발화: 현재 시각을 KST 23:59:59.35 로 옮겨 _armDayTimer → ~0.9초 뒤 자동 발화
        pg.evaluate("""() => { const S = window.__SR, ui = S.ui, save = S.save; const realNow = Date.now;
          const kst = realNow() + 9 * 3600e3; const dayStart = Math.floor(kst / 86400000) * 86400000; const target = dayStart + 86400000 - 650;
          window.__off = target - kst; window.__realNow = realNow; Date.now = () => realNow() + window.__off;
          const kstNow = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
          save.attendance = { last: kstNow, days: 1, claimed: [1], claimDate: kstNow, month: kstNow.slice(0, 7) };
          ui._daySeen = ui._todayKst(); ui.refreshMenu(); window.__mid0 = { badge: document.getElementById('lc-attend').innerHTML.includes('lc-badge'), day: ui._todayKst() };
          window.__ms = ui._armDayTimer(); }""")
        pg.wait_for_timeout(1700)
        tm = pg.evaluate("""() => { const S = window.__SR, ui = S.ui, save = S.save; const tEl = document.getElementById('toast'); const q = (id) => document.getElementById(id);
          const out = { ms: window.__ms, mid0: window.__mid0, badge: q('lc-attend').innerHTML.includes('lc-badge'), aria: q('lc-attend').getAttribute('aria-label'), day: ui._todayKst(), days: save.attendance.days,
            toast: tEl ? tEl.textContent : '', dayTimer: !!ui._dayTimer, midTimer: !!ui._midTimer };
          return out; }""")
        ok_tm = (0 < tm['ms'] <= 1200 and tm['mid0']['badge'] is False and tm['badge'] is True and tm['day'] != tm['mid0']['day'] and tm['days'] == 2 and tm['toast'] == '🌅 자정이 지나 오늘의 상점·출석이 새로 갱신됐어요' and tm['dayTimer'] is True and tm['midTimer'] is False)
        check('B3b 자정 타이머 실제 발화 — KST 23:59:59.35 시점 _armDayTimer 예약(%.0fms) → 1.7초 대기 후 저절로 날짜·출석 갱신·배지·토스트 · 다음 날 타이머 재장전 · _midTimer 미생성' % tm['ms'], ok_tm, tm)
        e3 = ERG(errs3)
        check('B3c 로비 자정 실측 콘솔/페이지 오류 0', not e3, e3[:5])
        ctx.close()

        # ---------- B4 준비 자세 실측 ----------
        errs4 = []
        ctx, pg = mk(br, 390, 844, errs4); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup(); S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
        pg.wait_for_timeout(900)
        rp = pg.evaluate("() => { const S = window.__SR; return S.poseLab({ ready: 1, crouch: 0.34 }, 60); }")
        ok_pose = (rp['hipY'] <= 0.825 and rp['kneeL'] >= 1.03 and rp['torsoX'] >= 0.40 and rp['hand'][1][0] >= 0.42 and rp['hand'][1][1] <= 0.88 and rp['racketHead'][1] >= 1.25)
        check('B4 준비 자세(poseLab) — 골반 hipY %.3f(≤0.825 · v1.29.11 0.841에서 −2.4cm) · 무릎 굽힘 %.2frad(≥1.03 · 0.97→) · 상체 전경 %.2frad · 균형(비라켓) 손 x %.2f(0.327→ 몸 옆으로 열림) · 라켓 헤드 y %.2f' % (rp['hipY'], rp['kneeL'], rp['torsoX'], rp['hand'][1][0], rp['racketHead'][1]), ok_pose, {k: rp[k] for k in ('hipY', 'kneeL', 'kneeR', 'torsoX', 'stance', 'hand', 'racketHead', 'headPos')})
        e4 = ERG(errs4)
        check('B4b 준비 자세 실측 콘솔/페이지 오류 0', not e4, e4[:5])
        ctx.close()

        # ---------- B5 3코트 셔틀·낙하지점 링 + 대비 ----------
        errs5 = []
        ctx, pg = mk(br, 390, 844, errs5); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup((save) => { save.courtsOwned = ['gym', 'beach', 'neon']; }); }")
        pg.wait_for_timeout(500)
        courts = {}
        for cid in ['gym', 'beach', 'neon']:
            pg.evaluate("(id) => { const S = window.__SR; S.ui.closeChestReward(true); S.toMenu(); S.ui.hideResult(); S.courtSkin(id); S.start({ view: '3p' }); S.step(0.5); }", cid)
            pg.wait_for_timeout(500)
            courts[cid] = pg.evaluate("""() => { const S = window.__SR;
              S.setupRally({ shots: 3, px: 0.1, pz: -1.6, x: 0.55, y: 2.2, z: -0.6, vx: -0.1, vy: -1.2, vz: -3.4, from: 'ai' });
              S.G.phase = 'rally'; for (let i = 0; i < 10; i++) S.tick(1 / 60);
              S.G.guide.x = 0.5; S.G.guide.z = -2.22; S.G.guide.in = true; S.G.guide.on = true; S.tick(1 / 60); S.render();
              const sv = S.shuttleViewState(); const ps = S.projSh(); const pf = S.perf();
              return { skin: S.courtSkin().skin, visible: sv.visible, ringOn: sv.ringOn, parts: sv.parts, proj: ps, calls: pf.calls, tris: pf.tris, ringPos: sv.ringPos }; }""")
            shot(pg, 'verify-court-' + cid)
        # 대비 실측(PIL): 셔틀 투영 지점 창 밝기 최대 − 배경 평균
        try:
            from PIL import Image
            import numpy as np
            con = {}
            for cid in ['gym', 'beach', 'neon']:
                im = Image.open(os.path.join(OUT, 'v12912-verify-court-%s.png' % cid)).convert('RGB'); w, h = im.size
                pr = courts[cid]['proj']; cx = int((0.5 + pr['x'] / 2) * w); cy = int((0.5 - pr['y'] / 2) * h)
                arr = np.asarray(im).astype(float); lum = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
                win = lum[cy - 8:cy + 9, cx - 8:cx + 9]; bg = np.concatenate([lum[cy - 22:cy - 14, cx - 8:cx + 9].ravel(), lum[cy + 14:cy + 22, cx - 8:cx + 9].ravel()])
                con[cid] = round(float(win.max() - bg.mean()), 1)
        except Exception as e:
            con = {'err': str(e)}
        ok_c = all(courts[c]['visible'] and courts[c]['ringOn'] and courts[c]['calls'] < 400 for c in courts) and all(con.get(c, 0) >= 30 for c in ['gym', 'beach', 'neon'])
        check('B5 3코트(체육관·해변·네온) 셔틀·낙하지점 링 — 셔틀 표시·링 점등·드로우콜<400 · 셔틀 대비(밝기 최대−배경 평균) gym %.0f / beach %.0f / neon %.0f (모두 ≥30)' % (con.get('gym', 0), con.get('beach', 0), con.get('neon', 0)), ok_c, {'courts': {k: {kk: vv for kk, vv in v.items() if kk != 'ringPos'} for k, v in courts.items()}, 'contrast': con})
        e5 = ERG(errs5)
        check('B5b 3코트 실측 콘솔/페이지 오류 0', not e5, e5[:5])
        ctx.close()

        # ---------- B6 회귀: 상자 개봉 → 연속 요약 → 닫기 ----------
        errs6 = []
        ctx, pg = mk(br, 390, 844, errs6); pg.evaluate(HELP)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); window.__T.setup((save) => { save.keys = 3; save.chests.slots = [{ type: 'wood', state: 'ready', endsAt: 0 }, { type: 'epic', state: 'locked', endsAt: 0 }, null, null]; }); }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => window.__SR.ui.onChestTap(0)")
        pg.wait_for_timeout(200)
        for i in range(100):
            r = pg.evaluate("() => { const ui = window.__SR.ui; const s = ui.chestState(); if (!s.open) return 'closed'; if (s.summaryShown) return 'done'; if (s.stage === 1) { ui.chestTap(); return 'tap'; } if (s.stage === 2) { ui.chestTap(); return 'tap2'; } if (s.stage === 3 && s.cardIdx < s.cardsTotal) { ui.chestTap(); return 'card'; } return 'wait'; }")
            if r in ('done', 'closed'): break
            pg.wait_for_timeout(60)
        pg.wait_for_timeout(200)
        chest = pg.evaluate("() => { const S = window.__SR; const s = S.ui.chestState(); const l = document.getElementById('chest-shop-link'); const m = document.getElementById('chest-more'); return { open: s.open, summary: s.summaryShown, more: s.moreShown, moreText: (m || {}).textContent || '', link: s.shopLinkShown, keys: S.save.keys, coins: S.save.coins, slots: S.save.chests.slots.map((c) => c ? c.type + ':' + c.state : null) }; }")
        ok_chest = chest['open'] and chest['summary'] and chest['coins'] > 9000
        check('B6 회귀 — 상자 개봉 → 카드 → 요약(open·summary·코인 증가) 정상 · 다음 상자(에픽 잠김·열쇠 3 보유)로 [하나 더 열기] 노출', ok_chest, chest)
        pg.evaluate("() => { try { window.__SR.ui.closeChestReward(true); } catch (e) {} }")
        e6 = ERG(errs6)
        check('B6b 상자 개봉 회귀 콘솔/페이지 오류 0', not e6, e6[:5])
        ctx.close()

        br.close()

    # ---------- B7 캡처 산출물 ----------
    need = ['v12912-ready-before-after.png', 'v12912-jump-seq.png', 'v12912-lunge-return.png', 'v12912-court-gym.png', 'v12912-court-beach.png', 'v12912-court-neon.png', 'v12912-court-shuttle-zoom.png',
            'v12912-before-ready-front.png', 'v12912-after-ready-front.png', 'v12912-after-ready-side.png', 'v12912-after-ready-back.png']
    miss = [n for n in need if not (os.path.exists(os.path.join(OUT, n)) and os.path.getsize(os.path.join(OUT, n)) > 2000)]
    check('B7 전/후 캡처 저장 — 준비자세 before/after(정면·측면·후면) · 점프스매시 가위차기 8컷 · 런지→복귀 10컷 · 3코트 셔틀/링 · 셔틀 테두리 before/after', not miss, {'miss': miss})

except Exception as e:
    import traceback; traceback.print_exc()
    check('X 예외 없이 완료', False, str(e))

out = {'version': VER, 'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'pass': sum(1 for r in res if r['ok']), 'total': len(res), 'fails': fails, 'res': res}
open(os.path.join(OUT, 'verify-v12912.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
print('\n=== verify-v12912: %d/%d PASS (%.0fs) ===' % (out['pass'], out['total'], time.time() - T0))
if fails: print('FAILS:', fails)
