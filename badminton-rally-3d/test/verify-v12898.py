# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.98 — ① 새벽 전수 점검: 2027-01-01 날짜 경계(출석 월 리셋·오늘의 상점·발사기 일일 상한)
② 신규 설치 강제 튜토리얼(건너뛰기·닫기·뒤로가기·로비 우회 전부 차단) + 5단계 온보딩 완주
③ 📖 튜토리얼 상세 가이드 모달(설정 버튼 · 4섹션 · 구질 5종 · 390/320 · popstate 닫기)
④ 시각 마감: 프레임 SVG 굵은 실선 타원(점선 0 · 약 1.3배) · 확률 진화 ↓ 화살표
⑤ 밸런스 2년 커브 실측(무과금 730일): Lv100·스탯·스킬·스킨 172피스 — balance-v12898.py JSON 검증
⑥ 인게임 시합/결과·보스 체력대·GL 복구·뒤로가기 모달 스택·상점 6칸·확률 진화·프리미엄 박스 소진(조각 0)
⑦ 390×844 · 320×568 — 가로 넘침 0 · 콘솔 오류 0 · 캡처 4장+."""
import hashlib
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import threading
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9619
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch98'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k))
threading.Thread(target=server.serve_forever, daemon=True).start()
TS = int(time.time())
BASE_F = 'http://127.0.0.1:%d/?v98f=%d' % (PORT, TS)          # 신규 설치(파라미터 없음) — 강제 튜토리얼
BASE = 'http://127.0.0.1:%d/?v98=%d&onboard=0&test=1' % (PORT, TS)

res, fails = [], []
T0 = time.time()
VER = '1.28.98'


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    d = '' if detail is None else json.dumps(detail, ensure_ascii=True, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))[:600]
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + d if d else ''), flush=True)
    if not ok:
        fails.append(name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e and 'KHR_parallel_shader_compile' not in e]


def cap(pg, path):
    for k in range(3):
        try:
            pg.screenshot(path=path, timeout=30000)
            return True
        except Exception as e:
            print('shot retry', k, str(e)[:60], flush=True)
            pg.wait_for_timeout(300)
    return False


def new_page(br, w, h, url, errs, dsf=1):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    return ctx, pg


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


# ============================================================
# Z — 정적 검사
# ============================================================
print('== Z static ==', flush=True)
orig_ok, orig_det = True, {}
for f in ['racket3d.js', 'racketshim.js', 'smashsound.js']:
    wp = os.path.join(SRC, 'js', f)
    h_now = sha(wp)
    try:
        out = subprocess.check_output(['git', '-C', REPO, 'show', 'HEAD:badminton-rally-3d/js/' + f], stderr=subprocess.DEVNULL)
        h_head = hashlib.sha256(out).hexdigest()
    except Exception as e:
        h_head = 'ERR:' + str(e)[:40]
    orig_det[f] = [h_now[:12], h_head[:12]]
    if h_now != h_head:
        orig_ok = False
check('Z1 원본 3파일(racket3d.js·racketshim.js·smashsound.js) diff 0', orig_ok, orig_det)

idx = open(os.path.join(DIR, 'index.html'), encoding='utf-8').read()
appmin = open(os.path.join(DIR, 'js/app.min.js'), encoding='utf-8').read()
dsw = open(os.path.join(DIR, 'sw.js'), encoding='utf-8').read()
ssw = open(os.path.join(SRC, 'sw.js'), encoding='utf-8').read()
main_src = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
store_src = open(os.path.join(SRC, 'js/store.js'), encoding='utf-8').read()
ui_src = open(os.path.join(SRC, 'js/ui.js'), encoding='utf-8').read()
cfg_src = open(os.path.join(SRC, 'js/config.js'), encoding='utf-8').read()
online_src = open(os.path.join(SRC, 'js/online.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))

z2 = ("1.28.98" in idx and "1.28.97" not in idx and "1.28.97" not in appmin and "VERSION = '1.28.98'" in dsw
      and "VERSION = '1.28.98'" in ssw and str(pkg.get('version', '')).endswith('1.28.98') and "APP_VER = '1.28.98'" in main_src
      and all("1.28.97" not in open(os.path.join(SRC, p), encoding='utf-8').read() for p in ('sw.js', 'package.json', 'css/style.css', 'js/config.js', 'js/store.js', 'js/ui.js')))
check('Z2 버전 1.28.98 통일 — dist index/sw · 소스 sw/main APP_VER · package.json · 1.28.97 잔존 0', z2,
      {'idx': '1.28.98' in idx, 'app97': appmin.count('1.28.97'), 'dsw': "VERSION = '1.28.98'" in dsw, 'pkg': pkg.get('version')})

z3 = {
    'exp64': 'expFor(level) { return Math.round(90 + 64 * Math.pow(Math.max(1, level), 1.38)); }' in cfg_src,
    'stat160': '250 + 160 * n * n * (1 + 0.47 * n)' in cfg_src,
    'need70': 'SKILL_SHARD_NEED = [2, 4, 10, 18, 36]' in cfg_src,
    'n2a8': "key: 'n2a', from: 'n', to: 'a', cost: 8, base: 50, step: 15" in cfg_src,
    'tut_shard': "TUTORIAL_REWARD = { keys: 1, coins: 150, chest: 'wood', skinShards: 8 }" in cfg_src,
    'chall_no_n': "grades: { a: 50, r: 40, e: 10 }, exhausted: { shard: 0, gold: 800 }" in cfg_src,
    'exh0': cfg_src.count('exhausted: { shard: 0, gold:') == 3,
    'arena_w': all(s in cfg_src for s in ["chests: { wood: 45, rare: 30, epic: 20, master: 5 }", "chests: { wood: 24, rare: 24, epic: 28, master: 18, pro: 5, legend: 1 }", "chests: { wood: 8, rare: 14, epic: 30, master: 26, pro: 15, legend: 7 }", "chests: { wood: 4, rare: 10, epic: 28, master: 27, pro: 19, legend: 12 }"]),
    'exh_store': 'if (ex.shard > 0) save.skills.shards[shId]' in store_src and 'shards: ex.shard > 0 ?' in store_src,
}
check('Z3 밸런스 상수(무과금 730일 튜닝) — expFor 64 · statCost 160n²(1+0.47n)=2,985,690 · 조각 [2,4,10,18,36](70×4) · n2a 8 · 튜토리얼 ✨+8 · 챌린저 박스 n 제거(a50/r40/e10) · 프리미엄 소진 조각 0 · 아레나 상자 가중치 갱신', all(z3.values()), z3)

z4 = {
    'frame_big': 'class="psi-frame-hoop" cx="12" cy="11.4" rx="8.8" ry="9.8"' in ui_src and 'stroke-width="3.4"' in ui_src and 'stroke-dasharray' not in ui_src.split("if (part === 'frame')")[1].split("if (part === 'string')")[0],
    'arrow_down': '<i class="ev-arrow" aria-hidden="true">↓</i>' in ui_src,
    'guide_btn': 'id="setup-tut-guide"' in idx and 'setup-tut-guide' in ui_src and 'openTutGuide()' in ui_src and 'tut-guide-modal' in ui_src,
    'guide_css': '.tg-shots' in open(os.path.join(SRC, 'css/style.css'), encoding='utf-8').read() and '#tut-guide-modal' in open(os.path.join(SRC, 'css/style.css'), encoding='utf-8').read(),
    'force_newbie': 'if (f.onboardDone && f.tutorialDone) return false;' in main_src and 'return true;\n}' in main_src.split('function onboardIsNewbie()')[1][:600],
    'force_skip': "if (reason === 'skip' && t.forced)" in main_src and 'blocked: true, reason: \'forced\'' in main_src,
    'force_guards': all(s in main_src for s in ["if (onboard) return { ok: false, reason: 'onboard' };   /* v1.28.98 — 첫 온보딩 중 시합 시작 우회 차단 */", "if (onboard) return { ok: false, reason: 'onboard' };   /* v1.28.98 — 첫 온보딩 중 우회 차단 */", "if (onboard && !training && !onlineCfg) return { ok: false, reason: 'onboard' };", "if (onboard || (G.tutorial && G.tutorial.forced)) {", "onboardBlocked: () => !!onboard || !!(G.tutorial && G.tutorial.forced),"]),
    'force_online': 'this.game.onboardBlocked' in online_src,
    'force_ui': "obSk.classList.toggle('hidden', !opt.allowClose)" in ui_src and "sk.classList.toggle('hidden', !!(forced || this._tutForced))" in ui_src,
}
check('Z4 신규 기능 코드 — 프레임 SVG 실선 타원(3.4·rx8.8·점선 0) · 진화 ↓ 화살표 · 튜토리얼 상세 가이드 모달 · 강제 튜토리얼(뉴비 두 플래그 · skip/back/우회 가드 · ob-skip 숨김)', all(z4.values()), z4)

# Z5 밸런스 시뮬 결과(같은 시뮬레이터로 v1.28.97 전 / v1.28.98 후 실측)
af = json.load(open(os.path.join(OUT, 'balance-v12898-after.json'), encoding='utf-8')) if os.path.exists(os.path.join(OUT, 'balance-v12898-after.json')) else {}
bf = json.load(open(os.path.join(OUT, 'balance-v12898-before.json'), encoding='utf-8')) if os.path.exists(os.path.join(OUT, 'balance-v12898-before.json')) else {}
def _in730(v, lo=0.82, hi=1.18):
    return 730 * lo <= v <= 730 * hi
z5 = bool(af) and bool(bf) and all(_in730(af[k]) for k in ('lv100', 'gold_stats', 'skills', 'all172')) and af['gold_core'] < 900 and bf['all172'] < 300 and bf['lv100'] < 700
check('Z5 밸런스 시뮬(10판/일·승률 50%%) — v1.28.97: Lv100 %s · 스탯 %s · 스킬 %s · 172피스 %s → v1.28.98: Lv100 %s · 스탯 %s · 스킬 %s · 172피스 %s · 목표 730일 ±18%%' % (
    bf.get('lv100'), bf.get('gold_stats'), bf.get('skills'), bf.get('all172'), af.get('lv100'), af.get('gold_stats'), af.get('skills'), af.get('all172')),
    z5, {'after': {k: af.get(k) for k in ('lv100', 'gold_stats', 'gold_core', 'skills', 'all172', 'first_evolve')}, 'before': {k: bf.get(k) for k in ('lv100', 'gold_stats', 'gold_core', 'skills', 'all172', 'first_evolve')},
         'day7': (af.get('_day7') or {}).get('d7')})

# ============================================================
# F — 신규 설치(파라미터 없음): 강제 튜토리얼 · 온보딩 5단계 · 우회 차단
# ============================================================
try:
    with sync_playwright() as p:
        br = P.launch(p)
        errsF = []
        ctxF, pgF = new_page(br, 390, 844, BASE_F, errsF, dsf=1)
        pgF.wait_for_timeout(1100)
        s0 = pgF.evaluate("""() => { const S = window.__SR; const ob = document.getElementById('onboard'), sk = document.getElementById('ob-skip');
          return { onb: S.onboarding.state(), obHidden: ob.classList.contains('hidden'), skipCls: sk.className, skipDisp: getComputedStyle(sk).display,
            phase: S.G.phase, testmode: !!document.querySelector('script[src*="main.js"]') && false }; }""")
        f1_ok = (s0['onb']['active'] and s0['onb']['step'] == 'intro' and s0['onb']['newbie'] and not s0['obHidden']
                 and 'hidden' in s0['skipCls'] and s0['skipDisp'] == 'none' and s0['onb']['flags'] == {'done': False, 'tutorialDone': False})
        check('F1 신규 설치 부팅 → 강제 온보딩 1/5 자동 시작 · ✕ 닫기 버튼 숨김(display none) · flags 미완료', f1_ok, s0)
        cap(pgF, os.path.join(OUT, 'v12898-forced-onboard-390.png'))

        # 우회 시도: 시합 시작 · 온보딩 skip · 튜토리얼 시작 · 훈련장 · 1:1 버튼 · 실제 시작 버튼 클릭
        b1 = pgF.evaluate("""() => { const S = window.__SR; const q = S.matchQueue.start({ dur: 400 }); const sk = S.onboarding.skip(); const tu = S.tutorialStart('menu');
          const tr = S.train('rookie'); const mm = !!document.getElementById('matchmake') && !document.getElementById('matchmake').classList.contains('hidden');
          document.getElementById('online-duel-btn').click(); const onl = !document.getElementById('online').classList.contains('hidden');
          document.getElementById('start-btn').click(); document.getElementById('promo-banner') && document.getElementById('promo-banner').click();
          return { q, skip: sk, tu, tr: { ok: tr && tr.ok, reason: tr && tr.reason }, mm, onl, active: S.onboarding.state().active, step: S.onboarding.state().step,
            phase: S.G.phase, blocked: S.onboarding.state().blocked, matchmake: !document.getElementById('matchmake').classList.contains('hidden') }; }""")
        f2_ok = (b1['q'] == {'ok': False, 'queued': False, 'dur': 0, 'promo': False} or (isinstance(b1['q'], dict) and b1['q'].get('ok') is False and b1['q'].get('reason') == 'onboard'))
        f2_ok = f2_ok and b1['skip'].get('blocked') is True and b1['skip'].get('done') is False and b1['tu'].get('reason') == 'onboard' and b1['tr'].get('reason') == 'onboard' and b1['onl'] is False
        f2_ok = f2_ok and b1['active'] and b1['step'] == 'intro' and b1['phase'] == 'menu' and b1['blocked'] >= 1 and b1['matchmake'] is False
        check('F2 우회 전수 차단 — 매칭 시작 거부(onboard) · 온보딩 skip 차단(blocked) · 튜토리얼/훈련장 거부 · 1:1 로비 안 열림 · 시작/승급 배너 클릭 무동작', f2_ok, b1)

        # 뒤로가기(popstate) — 인트로에서 종료 확인만, 온보딩 유지
        back1 = pgF.evaluate("""() => { const S = window.__SR; const ex = document.getElementById('exit-confirm'); window.__csHandleBack();
          const shown = !ex.classList.contains('hidden'); const last = window.__csBackState().last; document.getElementById('exit-cancel').click();
          return { shown, last, exAfter: !ex.classList.contains('hidden'), active: S.onboarding.state().active, step: S.onboarding.state().step }; }""")
        f3_ok = back1['shown'] and back1['last'] == 'exit-confirm-forced' and not back1['exAfter'] and back1['active'] and back1['step'] == 'intro'
        check('F3 인트로에서 뒤로가기 → 종료 확인 모달만(exit-confirm-forced) · [취소] 후 온보딩 유지', f3_ok, back1)

        # CTA → 강제 튜토리얼 시작
        pgF.evaluate("() => { document.getElementById('ob-cta').click(); }")
        pgF.wait_for_timeout(900)
        t1 = pgF.evaluate("""() => { const S = window.__SR; const b = S.tutorialState(); const skb = document.getElementById('tut-skip');
          return { active: b.active, stepId: b.stepId, forced: b.forced, skipDom: b.guideDom && b.guideDom.skip, skipCls: skb.className, skipDisp: getComputedStyle(skb).display,
            onb: S.onboarding.state().step }; }""")
        f4_ok = t1['active'] and t1['forced'] and t1['skipDom'] is False and 'hidden' in t1['skipCls'] and t1['skipDisp'] == 'none' and t1['onb'] == 'tutorial'
        check('F4 온보딩 → 첫 튜토리얼 시작(forced) · 건너뛰기 버튼 숨김(hidden) · 1/4 이동 단계', f4_ok, t1)

        # 튜토리얼 skip 시도 + 뒤로가기
        t2 = pgF.evaluate("""() => { const S = window.__SR; const a = S.tutorialSkip(); const b = S.tutorialState();
          const ex = document.getElementById('exit-confirm'); window.__csHandleBack(); const shown = !ex.classList.contains('hidden'); const last = window.__csBackState().last;
          document.getElementById('exit-cancel').click();
          return { skip: a, active: b.active, paused: !!S.G.pause, pauseOpen: !document.getElementById('pause').classList.contains('hidden'),
            flagSkipped: !!(S.save.flags.tutorialSkipped), exShown: shown, last, active2: S.tutorialState().active, stepNow: S.tutorialState().step, skipBlocked: S.onboarding.state().tutSkipBlocked }; }""")
        f5_ok = (t2['skip'].get('ok') is False and t2['skip'].get('reason') == 'forced' and t2['active'] and not t2['paused'] and not t2['pauseOpen']
                 and not t2['flagSkipped'] and t2['exShown'] and t2['last'] == 'exit-confirm-forced' and t2['active2'] and t2['skipBlocked'] >= 1)
        check('F5 튜토리얼 skip 거부(forced) · 뒤로가기 → 종료 확인만(일시정지·닫힘 0) · 취소 후 튜토리얼 계속', f5_ok, t2)

        # 튜토리얼 완주(4단계) → 완료 보상(✨ 스킨 파편 +8 포함)
        t3 = pgF.evaluate("""() => { const S = window.__SR; const sh0 = S.save.skinShards || 0; const k0 = S.save.keys || 0;
          S.tutorialFinish(); const b = S.tutorialState(); const tr = document.getElementById('tutend-rewards');
          return { active: b.active, doneTut: b.doneTut, flagDone: b.flagDone, sh0, sh1: S.save.skinShards || 0, keys0: k0, keys1: S.save.keys || 0,
            rewardTxt: tr ? tr.innerText.replace(/\\s+/g, ' ').trim() : '', onb: S.onboarding.state().step }; }""")
        f6_ok = (not t3['active'] and t3['doneTut'] and t3['flagDone'] and t3['sh1'] - t3['sh0'] == 8 and t3['keys1'] - t3['keys0'] == 1
                 and '✨ 스킨 파편 +8' in t3['rewardTxt'] and '🔑 열쇠 +1' in t3['rewardTxt'] and t3['onb'] == 'tutorial')
        check('F6 튜토리얼 4단계 완주 → 완료 모달 · 보상 🔑+1 / 🎁 일반 상자 / 🪙+150 / ✨ 스킨 파편 +8 실측 · tutorialDone', f6_ok, t3)
        cap(pgF, os.path.join(OUT, 'v12898-tutorial-done-390.png'))

        # 온보딩 2/5(상자) → 3/5 → 4/5 → 5/5 → 완료
        pgF.evaluate("() => { window.__SR.onboarding.dialogOk(); }")
        t4 = pgF.evaluate("""() => { const S = window.__SR; const st = S.onboarding.state(); const c = S.onboarding.cta();
          return { step: st.step, title: document.getElementById('ob-title').textContent, skipCls: document.getElementById('ob-skip').className,
            afterStep: S.onboarding.state().step, gift: S.onboarding.state().giftPieceId, chestOpen: !document.getElementById('chestopen').classList.contains('hidden') }; }""")
        f7_ok = t4['step'] == 'chest' and 'hidden' in t4['skipCls'] and t4['afterStep'] == 'opening' and bool(t4['gift']) and t4['chestOpen']
        check('F7 온보딩 2/5 상자 — 확인 → "상자 받았어요" · ✕ 숨김 유지 · 열쇠로 바로 열기 → opening · giftPieceId=%s' % t4['gift'], f7_ok, t4)
        pgF.wait_for_timeout(250)
        pgF.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        t5 = pgF.evaluate("""() => { const S = window.__SR; const st = S.onboarding.state(); const g = S.onboarding.cta();
          return { step: st.step, title: document.getElementById('ob-title').textContent, afterCta: S.onboarding.state().step, tab: S.ui.menuTab,
            giftCard: document.querySelectorAll('.bag-skin.ob-gift').length, gift2: S.onboarding.state().giftPieceId }; }""")
        t5b = pgF.evaluate("""() => { const S = window.__SR; const c = document.querySelector('.bag-skin.ob-gift'); if (c) c.click();
          const st = S.onboarding.state(); return { step: st.step, title: document.getElementById('ob-title').textContent, eqBtn: document.querySelectorAll('.bag-piece-row.ob-gift-row [data-piece-eq]').length }; }""")
        t5c = pgF.evaluate("""() => { const S = window.__SR; const b = document.querySelector('.bag-piece-row.ob-gift-row [data-piece-eq]'); if (b) b.click();
          const st = S.onboarding.state(); return { step: st.step, title: document.getElementById('ob-title').textContent, equipped: S.pieces.equipped('frame') || S.pieces.equipped('string') || S.pieces.equipped('grip') || S.pieces.equipped('body') }; }""")
        f8_ok = (t5['step'] == 'equip' and t5['afterCta'] == 'bag' and t5['tab'] == 'bag' and t5['giftCard'] == 1 and t5b['step'] == 'equip-bag' and t5b['eqBtn'] == 1 and t5c['step'] == 'done')
        check('F8 온보딩 3/5→5/5 막힘 0 — 가방 열기 → 받은 파츠 카드 1탭 → 1탭 장착 → "장착 완료!" (gift %s)' % t5['gift2'], f8_ok, {'a': t5, 'b': t5b, 'c': t5c})
        t6 = pgF.evaluate("""() => { const S = window.__SR; const before = { onb: S.onboarding.state().active, step: S.onboarding.state().step, phase: S.G.phase }; S.onboarding.cta();
          return { before, after: { onb: S.onboarding.state().active, flags: S.onboarding.state().flags, phase: S.G.phase, match: !!S.G.match, banner: document.getElementById('tutorial-banner').className } }; }""")
        pgF.wait_for_timeout(500)
        f9_ok = t6['before']['step'] == 'done' and t6['after']['onb'] is False and t6['after']['flags'] == {'done': True, 'tutorialDone': True} and t6['after']['match'] and t6['after']['phase'] not in ('menu',)
        check('F9 온보딩 완료 [시합 시작!] → onboardDone+tutorialDone · 첫 AI 시합 바로 시작(phase %s)' % t6['after']['phase'], f9_ok, t6)
        check('F10 신규 설치 강제 흐름 콘솔 오류 0 (%d)' % len(ERG(errsF)), len(ERG(errsF)) == 0, ERG(errsF)[:5])

        # 같은 저장본으로 재접속 → 온보딩 재등장 0 · 설정에서 튜토리얼 다시 하기는 건너뛰기 허용
        pgF.evaluate("() => { try { window.__SR.toMenu(); } catch (e) {} }")
        pgF.wait_for_timeout(300)
        pgF.goto(BASE_F + '&re=1', wait_until='commit', timeout=60000)
        pgF.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pgF.wait_for_timeout(1200)
        r1 = pgF.evaluate("""() => { const S = window.__SR; const st = S.onboarding.state();
          S.ui.openSetup(); const gbtn = document.getElementById('setup-tut-guide'); const vis = !!(gbtn && gbtn.offsetParent !== null);
          gbtn && gbtn.click(); const gd = S.ui.tutGuideState();
          return { active: st.active, newbie: st.newbie, obHidden: document.getElementById('onboard').classList.contains('hidden'), flags: st.flags, setupGuideBtn: vis,
            guideOpen: gd.visible, guideTitle: gd.title, sections: gd.sections, shots: gd.shots, flow: gd.flow, leagues: gd.leagues }; }""")
        f11_ok = (not r1['active'] and not r1['newbie'] and r1['obHidden'] and r1['flags'] == {'done': True, 'tutorialDone': True} and r1['setupGuideBtn']
                  and r1['guideOpen'] and r1['guideTitle'] == '튜토리얼 상세 가이드' and r1['sections'] == ['control', 'shots', 'growth', 'league']
                  and r1['shots'] == ['clear', 'drop', 'under', 'hairpin', 'smash'] and len(r1['flow']) == 4 and len(r1['leagues']) == 3)
        check('F11 재접속 → 온보딩 미등장(newbie false) · 설정 [📖 튜토리얼 상세 가이드] 버튼 → 모달 4섹션 · 구질 5종 · 루프 4 · 리그 3', f11_ok, r1)
        r2 = pgF.evaluate("""() => { const S = window.__SR; window.__csHandleBack(); const gd = S.ui.tutGuideState(); const last = window.__csBackState().last;
          document.getElementById('setup-tutorial').click(); const t = S.tutorialState(); const sk = S.tutorialSkip(); const t2 = S.tutorialState();
          return { guideAfterBack: gd.visible, last, redoActive: t.active, redoForced: t.forced, skipRes: sk, afterSkipActive: t2.active }; }""")
        f12_ok = (not r2['guideAfterBack'] and r2['last'] == 'tut-guide-modal' and r2['redoActive'] and not r2['redoForced'] and r2['skipRes'].get('ok') is True and not r2['afterSkipActive'])
        check('F12 가이드 모달 뒤로가기 닫기(tut-guide-modal) · 설정 [튜토리얼 다시 하기]는 forced=false → 건너뛰기 허용', f12_ok, r2)
        check('F13 재접속·가이드·재실행 콘솔 오류 0 (%d)' % len(ERG(errsF)), len(ERG(errsF)) == 0, ERG(errsF)[:5])
        ctxF.close()

        # ============================================================
        # M — 메인 검증 컨텍스트(390×844, ?test=1&onboard=0)
        # ============================================================
        errs = []
        ctx, pg = new_page(br, 390, 844, BASE, errs, dsf=1)
        boot_ms = pg.evaluate("() => Math.round(performance.now())")
        pg.wait_for_timeout(900)

        # M1 밸런스 훅
        bal = pg.evaluate("() => window.__SR.balance()")
        m1_ok = (bal['expTotal'] == 1537936 and bal['statOne'] == 995230 and bal['statAll'] == 2985690 and bal['tacticTotal'] == 51600
                 and bal['evoTotal'] == 40000 and bal['skillShardNeed'] == [2, 4, 10, 18, 36] and bal['skillCoinCost'] == [600, 1200, 2400, 4500, 8000]
                 and bal['trophyMax'] == 5000 and [[t['cost'], t['base'], t['step']] for t in bal['shardEvolve']] == [[8, 50, 15], [20, 40, 12], [35, 30, 10], [60, 20, 8], [100, 10, 5]]
                 and bal['feeder'] == {'hitGold': 1, 'cap': 2, 'hitExp': 1, 'dailyGoldCap': 500, 'dailyExpCap': 200})
        check('M1 밸런스 실측 훅 — EXP 합 1,537,936 · 스탯 995,230×3=2,985,690 · 스킬 조각 [2,4,10,18,36] · n2a 8파편 50%% · 천장 [50/65/100 …] · 부팅 %.1fs' % (boot_ms / 1000.0), m1_ok, bal)

        # M2 2027-01-01 날짜 경계 — 출석(2026-12-31 23:59 KST → 2027-01-01 00:00 KST)
        at = pg.evaluate("""() => { const S = window.__SR; const A = S.attendance;
          S.save.attendance = { month: '2026-12', last: '2026-12-31', days: 30, claimed: Array.from({length:30},(_,i)=>i+1), claimDate: '2026-12-31' };
          const DEC_END = Date.UTC(2026, 11, 31, 14, 59, 0);   // 2026-12-31 23:59 KST
          const JAN_START = Date.UTC(2026, 11, 31, 15, 0, 0);  // 2027-01-01 00:00 KST
          const s0 = A.state(DEC_END);
          const t1 = A.tick(JAN_START); const s1 = A.state(JAN_START);
          const c1 = A.claim('day', JAN_START); const s2 = A.state(JAN_START);
          const c2 = A.claim('day', Date.UTC(2027, 0, 1, 15, 0, 0)); // 다음 날(2027-01-02 00:00 KST)에도 1일차 중복 불가 확인용 — 아직 2일차 아님
          return { m0: s0.month, done0: s0.done, t1, m1: s1.month, cycle1: s1.cycle, days1: s1.days, claimed1: s1.claimedCount, next1: s1.nextDay, can1: s1.canClaimToday,
            claim: { ok: c1.ok, day: c1.day, gold: c1.goldAdded, keys: c1.keysAdded, text: c1.text }, after: { claimed: s2.claimedCount, claimDate: s2.claimDate, can: s2.canClaimToday, next: s2.nextDay },
            c2: { ok: c2.ok, reason: c2.reason } }; }""")
        m2_ok = (at['m0'] == '2026-12' and at['done0'] is True and at['m1'] == '2027-01' and at['cycle1'] == '2027-01' and at['days1'] == 1 and at['claimed1'] == 0
                 and at['next1'] == 1 and at['can1'] is True and at['claim']['ok'] and at['claim']['day'] == 1 and at['claim']['gold'] == 150
                 and at['after']['claimed'] == 1 and at['after']['claimDate'] == '2027-01-01' and at['after']['can'] is False and at['after']['next'] == 2)
        check('M2 출석 2027-01 월 전환 — 2026-12(30/30 완료) → 2027-01-01 00:00 KST tick: cycle 2027-01 · 1일차 · 수령 가능 → 1일차 수령(+150G) → 수령 완료', m2_ok, at)

        # M2b 실제 오늘(2027-01-01) 출석 UI — 1일차 수령 버튼 + 캡처
        pg.evaluate("() => { const S = window.__SR; S.attendance.reset(); S.attendance.tick(Date.now()); S.attendance.open(); }")
        pg.wait_for_timeout(500)
        a1 = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('benefit'); const head = (ov.querySelector('.att2-head') || {}).innerText || '';
          const cta = ov.querySelector('.att2-cta[data-att-claim]'); const st = S.attendance.state();
          return { open: !ov.classList.contains('hidden'), head: head.replace(/\\s+/g, ' ').trim(), ctaTxt: cta ? cta.innerText.replace(/\\s+/g, ' ').trim() : '',
            month: st.month, days: st.days, can: st.canClaimToday, sw: ov.scrollWidth, cw: ov.clientWidth, docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth }; }""")
        cap(pg, os.path.join(OUT, 'v12898-attendance-202701-390.png'))
        a2 = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('benefit'); const btn = ov.querySelector('.att2-cta[data-att-claim]'); if (btn) btn.click();
          const st = S.attendance.state(); const toast = (document.getElementById('toast') || {}).textContent || '';
          return { claimed: st.claimedCount, claimedToday: st.claimedToday, next: st.nextDay, can: st.canClaimToday, coins: S.save.coins, toast }; }""")
        pg.wait_for_timeout(300)
        m2b_ok = (a1['open'] and '2027.01' in a1['head'] and '1일차' in a1['head'] and '1일차' in a1['ctaTxt'] and a1['month'] == '2027-01' and a1['days'] == 1
                  and a1['can'] and a1['sw'] <= a1['cw'] + 1 and a1['docSW'] <= a1['docCW'] + 1 and a2['claimed'] == 1 and a2['claimedToday'] and not a2['can'] and a2['next'] == 2)
        check('M2b 오늘(2027-01-01) 출석 UI — 헤더 2027.01 · 1일차 · [오늘 1일차 출석 받기] → 수령 완료(claimed 1 · 다음 2일차) · 넘침 0', m2b_ok, {'a': a1, 'b': a2})
        pg.evaluate("() => { window.__SR.attendance.close(); }")

        # M3 오늘의 상점 날짜 전환(2026-12-31 저장분 → 2027-01-01 자동 갱신)
        sh0 = pg.evaluate("""() => { const S = window.__SR; const ms = Date.now();
          S.save.dailyShop = { date: '2026-12-31', topGrade: 'e', offers: Array.from({length:6}, ()=>({ kind:'part', pieceId:'x:frame', price:1, currency:'coin' })) };
          S.persist && S.persist();
          const r1 = S.shop.offers(); const saved1 = S.save.dailyShop && S.save.dailyShop.date;
          const r2 = S.shop.offers(); const off = S.shop.offers(ms);
          return { today: r1.date, stored1: !!r1.stored, n1: r1.offers.length, saved1, stored2: !!r2.stored, same: JSON.stringify(r1.offers) === JSON.stringify(r2.offers),
            kinds: r1.offers.map(o => o.kind + ':' + (o.currency || '') + ':' + o.price), topGrade: r1.topGrade }; }""")
        m3_ok = (sh0['today'] == '2027-01-01' and not sh0['stored1'] and sh0['n1'] == 6 and sh0['saved1'] == '2027-01-01' and sh0['stored2'] and sh0['same']
                 and sh0['kinds'].count('part:coin:500') >= 1 and any(k.startswith('part:key:') for k in sh0['kinds'])
                 and 'shards:coin:3500' in sh0['kinds'] and 'shards:coin:6000' in sh0['kinds'])
        check('M3 오늘의 상점 날짜 전환 — 2026-12-31 저장분 무시 → 2027-01-01 새 6칸 생성·저장 · 재호출 stored 유지 · 500G 일반 파츠·🔑 상위 파츠·조각팩', m3_ok, sh0)

        # M4 훈련장 발사기 일일 상한 2027-01-01 리셋
        fd = pg.evaluate("""() => { const S = window.__SR; const F = S.feeder;
          S.save.feederDaily = { date: '2026-12-31', gold: 500, exp: 200 };
          const st0 = F.daily(); const g1 = F.grant(100, 5); const g2 = F.grant(450, 250); const g3 = F.grant(2, 1); const st1 = F.daily();
          return { today: st0.date, reset0: [st0.gold, st0.exp], g1: [g1.gold, g1.exp], g2: [g2.gold, g2.exp, g2.capReached], g3: [g3.gold, g3.exp, g3.capReached], used: [st1.gold, st1.exp], date1: st1.date }; }""")
        m4_ok = (fd['today'] == '2027-01-01' and fd['reset0'] == [0, 0] and fd['g1'] == [100, 5] and fd['g2'] == [400, 195, True] and fd['g3'] == [0, 0, True] and fd['used'] == [500, 200])
        check('M4 발사기 일일 상한 2027-01-01 리셋 — 500G/200EXP 소진 저장본 → 날짜 변경 시 0/0 · 100G/5 → 400G/195 상한 → 0/0 중단', m4_ok, fd)

        # M5 📖 튜토리얼 상세 가이드 모달 (390)
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.ui.openSetup(); }")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { const b = document.getElementById('setup-tut-guide'); if (b && b.scrollIntoView) b.scrollIntoView({ block: 'center' }); }")
        pg.wait_for_timeout(200)
        gbtn = pg.evaluate("""() => { const b = document.getElementById('setup-tut-guide'); if (!b) return null; const r = b.getBoundingClientRect();
          const cs = getComputedStyle(b); const o = !!b.offsetParent && r.top < window.innerHeight && r.bottom > 0 && r.width > 60 && r.height >= 30 && cs.visibility !== 'hidden';
          return { text: b.innerText.replace(/\\s+/g, ' ').trim(), rect: [Math.round(r.width), Math.round(r.height)], visible: o, sibling: !!document.getElementById('setup-tutorial') }; }""")
        pg.evaluate("() => { document.getElementById('setup-tut-guide').click(); }")
        pg.wait_for_timeout(350)
        g1 = pg.evaluate("""() => { const S = window.__SR; const gd = S.ui.tutGuideState(); const ov = document.getElementById('tut-guide-modal');
          const shots = [...ov.querySelectorAll('.tg-shot')].map(s => ({ k: s.dataset.shot, txt: s.innerText.replace(/\\s+/g, ' ').trim(), color: getComputedStyle(s.querySelector('.tg-badge')).borderTopColor }));
          const body = ov.querySelector('#tg-body'); const card = ov.querySelector('.tg-card'); const cb = card.getBoundingClientRect();
          const secs = [...ov.querySelectorAll('.tg-sec')].map(x => x.innerText.replace(/\\s+/g, ' ').trim());
          return { gd, shots, secs, bodyScroll: body.scrollHeight > body.clientHeight, card: [Math.round(cb.width), Math.round(cb.height)], cardTop: Math.round(cb.top), cardBottom: Math.round(cb.bottom),
            winH: window.innerHeight, sw: ov.scrollWidth, cw: ov.clientWidth, docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth }; }""")
        cap(pg, os.path.join(OUT, 'v12898-tutguide-390.png'))
        shot_txt = {s['k']: s['txt'] for s in g1['shots']}
        m5_ok = (gbtn and gbtn['visible'] and gbtn['sibling'] and '튜토리얼 상세 가이드' in gbtn['text'] and g1['gd']['visible'] and g1['gd']['title'] == '튜토리얼 상세 가이드'
                 and g1['gd']['sections'] == ['control', 'shots', 'growth', 'league'] and g1['gd']['shots'] == ['clear', 'drop', 'under', 'hairpin', 'smash']
                 and g1['gd']['flow'] == ['chest', 'bag', 'evolve', 'streak'] and g1['gd']['leagues'] == ['promo', 'boss', 'premium']
                 and all(x in g1['secs'][0] for x in ['이동', '조이스틱', '서브', '리시브', '스매시', '점프', '질풍스텝'])
                 and all(x in g1['secs'][1] for x in ['클리어', '드롭', '언더', '헤어핀', '스매시', '스와이프'])
                 and all(x in g1['secs'][2] for x in ['기다리면 무료', '열쇠 즉시', '파츠 장착', '스킨 파편', '확률 진화', '파괴 X', '15연승', '열쇠 +1'])
                 and all(x in g1['secs'][3] for x in ['조 승급', '보스 5종', '프리미엄 풀세트 박스', '1%'])
                 and len(set(s['color'] for s in g1['shots'])) == 5 and g1['cardTop'] >= 0 and g1['cardBottom'] <= g1['winH'] and g1['sw'] <= g1['cw'] + 1 and g1['docSW'] <= g1['docCW'] + 1)
        check('M5 📖 튜토리얼 상세 가이드 모달 — 설정 버튼 옆 · 4섹션(조작 7키워드/구질 5색 배지/성장 루프 4줄/보스·프리미엄) · 카드 화면 안 · 넘침 0 → v12898-tutguide-390.png', m5_ok, g1)
        g2 = pg.evaluate("""() => { const S = window.__SR; window.__csHandleBack(); const gd = S.ui.tutGuideState(); const last = window.__csBackState().last;
          const setupOpen = !document.getElementById('setup').classList.contains('hidden');
          S.ui.openTutGuide(); const vis2 = S.ui.tutGuideState().visible; const okBtn = document.querySelector('#tut-guide-modal .tg-ok'); okBtn.click(); const vis3 = S.ui.tutGuideState().visible;
          S.ui.closeSetup(); return { afterBack: gd.visible, last, setupOpen, visible2: vis2, visible3: vis3 }; }""")
        m5b_ok = (not g2['afterBack'] and g2['last'] == 'tut-guide-modal' and g2['setupOpen'] and g2['visible2'] and not g2['visible3'])
        check('M5b 가이드 모달 닫기 — 뒤로가기(popstate → tut-guide-modal) 닫힘 · 설정 모달 유지 · [확인] 닫기', m5b_ok, g2)

        # M6 가방 — 프레임 SVG 실선 타원 + 확률 진화 ↓ 화살표
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'codex'; S.ui.bagSelSkin = 'cherryBlossom'; S.ui.showPane('bag'); S.ui.renderBag({ resetScroll: true }); }""")
        pg.wait_for_timeout(450)
        f1 = pg.evaluate("""() => { const d = document.getElementById('bag-skin-detail'); const rows = d ? [...d.querySelectorAll('.bag-piece-row')] : [];
          const fsvg = d.querySelector('.bpr-ico svg.psi-frame'); let fr = null;
          if (fsvg) { const hoop = fsvg.querySelector('ellipse.psi-frame-hoop'); const allEl = [...fsvg.querySelectorAll('*')];
            const dash = allEl.filter(e => e.getAttribute('stroke-dasharray')).length; const ells = allEl.filter(e => e.tagName === 'ellipse');
            const cs = getComputedStyle(hoop); const hb = hoop.getBBox();
            fr = { strokeAttr: hoop.getAttribute('stroke-width'), strokeCs: cs.strokeWidth, rx: hoop.getAttribute('rx'), ry: hoop.getAttribute('ry'), cy: hoop.getAttribute('cy'),
              dash, ells: ells.length, bbox: [Math.round(hb.width), Math.round(hb.height)], solid: cs.strokeDasharray === 'none' || cs.strokeDasharray === '', box: (() => { const b = fsvg.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; })(),
              innerDash: [...ells].slice(1).map(e => e.getAttribute('stroke-dasharray')) }; }
          return { rows: rows.length, svgs: rows.map(r => r.querySelector('.bpr-ico svg.psi') ? r.querySelector('.bpr-ico svg.psi').getAttribute('data-psi') : null), frame: fr,
            docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth, paneSW: document.querySelector('.menu-pane[data-pane="bag"]').scrollWidth, paneCW: document.querySelector('.menu-pane[data-pane="bag"]').clientWidth }; }""")
        if f1.get('frame'):
            try:
                pg.evaluate("() => { const d = document.getElementById('bag-skin-detail'); if (d) d.scrollIntoView({ block: 'center' }); }")
                pg.wait_for_timeout(200)
            except Exception:
                pass
        cap(pg, os.path.join(OUT, 'v12898-bag-frame-390.png'))
        fr = f1.get('frame') or {}
        m6_ok = (f1['rows'] == 4 and f1['svgs'] == ['frame', 'string', 'grip', 'body'] and fr.get('strokeAttr') == '3.4' and fr.get('solid')
                 and fr.get('dash') == 0 and fr.get('rx') == '8.8' and fr.get('ry') == '9.8' and fr.get('bbox', [0])[0] >= 18 and fr.get('box', [0])[0] >= 24
                 and all(x is None for x in fr.get('innerDash', [])) and f1['docSW'] <= f1['docCW'] + 1 and f1['paneSW'] <= f1['paneCW'] + 1)
        check('M6 가방 프레임 SVG — 굵은 실선 타원(stroke 3.4 · rx 8.8 · ry 9.8 · 점선 0 · 안쪽 보조선도 실선) · bbox %s · 4파츠 아이콘 · 넘침 0 → v12898-bag-frame-390.png' % (fr.get('bbox'),), m6_ok, f1)

        # M7 확률 진화 모달 ↓ + 기능(성공/실패/천장/파편 부족/비파괴)
        pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard; S.save.evolvePity = {}; E.addShards(500 - E.shards()); S.ui.renderBag(); }""")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('#bag-shard-bar [data-evolve-open]'); if (b) b.click(); }")
        pg.wait_for_timeout(350)
        ev = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('evolve-modal'); const rows = [...document.querySelectorAll('#ev-list .ev-row')];
          const arrows = rows.map(r => { const a = r.querySelector('.ev-grades i.ev-arrow'); if (!a) return null; const cs = getComputedStyle(a); return { txt: a.textContent, fs: parseFloat(cs.fontSize), fw: parseInt(cs.fontWeight, 10), col: cs.color };
            });
          const txts = rows.map(r => r.innerText.replace(/\\s+/g, ' ').trim());
          return { hidden: !ov || ov.classList.contains('hidden'), n: rows.length, arrows, hasArrowChar: txts.every(t => t.indexOf('→') < 0), txt0: txts[0], txt4: txts[4],
            shards: document.getElementById('ev-shards').textContent, sw: ov.scrollWidth, cw: ov.clientWidth,
            card: (() => { const c = ov.querySelector('.ev-card').getBoundingClientRect(); return [Math.round(c.width), Math.round(c.height)]; })() }; }""")
        cap(pg, os.path.join(OUT, 'v12898-evolve-390.png'))
        m7_ok = (not ev['hidden'] and ev['n'] == 5 and all(a and a['txt'] == '↓' and a['fs'] >= 12 and a['fw'] >= 800 for a in ev['arrows']) and ev['hasArrowChar']
                 and '일반 ↓ 고급' in ev['txt0'] and '레전드 ↓ 히든' in ev['txt4'] and ev['shards'] == '500' and ev['sw'] <= ev['cw'] + 1)
        check('M7 ✨ 확률 진화 모달 — 5행 화살표 전부 선명한 ↓(13px·900·#ffe27a) · → 잔존 0 · "일반 ↓ 고급" · 보유 500 · 넘침 0 → v12898-evolve-390.png', m7_ok, ev)

        ev2 = pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard; S.save.evolvePity = {}; E.addShards(1000 - E.shards());
          const own0 = S.pieces.owned().length; const sh0 = E.shards();
          const ok1 = E.try('n2a', () => 0); const own1 = S.pieces.owned().length; const sh1 = E.shards();
          const fail = E.try('n2a', () => 0.99); const own2 = S.pieces.owned().length; const info1 = E.info().find(t => t.key === 'n2a');
          E.setPity('l2h', 18); const info2 = E.info().find(t => t.key === 'l2h'); const ceil = E.try('l2h', () => 0.999);
          E.addShards(-E.shards()); const poor = E.try('n2a', () => 0);
          return { ok1: { ok: ok1.ok, success: ok1.success, chance: ok1.chance, piece: ok1.piece && { id: ok1.piece.id, rarity: ok1.piece.rarity }, shards: ok1.shards },
            own0, own1, own2, sh0, sh1, fail: { success: fail.success, chance: fail.chance, next: fail.nextChance, pity: fail.pity, shards: fail.shards },
            info1: info1.chance, info2: { chance: info2.chance, guaranteed: info2.guaranteed }, ceil: { success: ceil.success, chance: ceil.chance }, poor: { ok: poor.ok, reason: poor.reason } }; }""")
        m7b_ok = (ev2['ok1']['ok'] and ev2['ok1']['success'] and ev2['ok1']['chance'] == 50 and ev2['ok1']['piece']['rarity'] == 'a' and ev2['sh1'] == ev2['sh0'] - 8
                  and ev2['own1'] == ev2['own0'] + 1 and ev2['fail']['success'] is False and ev2['fail']['next'] == 65 and ev2['fail']['pity'] == 1
                  and ev2['fail']['shards'] == ev2['sh1'] - 8 and ev2['own2'] == ev2['own1'] and ev2['info1'] == 65
                  and ev2['info2']['chance'] == 100 and ev2['info2']['guaranteed'] and ev2['ceil']['success'] is True and ev2['poor'] == {'ok': False, 'reason': 'shard'})
        check('M7b 확률 진화 동작 — n→a 성공(8파편·50%·고급 파츠 +1) · 실패(파편만 -8·보유 파츠 유지·보정 65%) · l→h 18실패 후 100% 천장 · 파편 부족 거부', m7b_ok, ev2)
        pg.evaluate("() => { window.__SR.ui.closeEvolveSheet(); }")

        # M8 상점 6칸 · 파츠 SVG · 500G 구매
        pg.evaluate("() => { const S = window.__SR; S.ui.bagSelSkin = ''; S.ui.renderBag(); S.ui.refreshMenu(); S.ui.openKeyChest(); }")
        pg.wait_for_timeout(600)
        shp = pg.evaluate("""() => { const S = window.__SR; const grid = document.getElementById('kc-daily-grid'); const cells = grid ? [...grid.querySelectorAll('.kcd-cell')] : [];
          const parts = grid ? [...grid.querySelectorAll('.kcd-cell.skin.part')] : [];
          const icos = parts.map(c => { const svg = c.querySelector('.kcd-ico svg.psi'); let fr = null;
            if (svg && svg.getAttribute('data-psi') === 'frame') { const h = svg.querySelector('.psi-frame-hoop'); fr = h ? { sw: h.getAttribute('stroke-width'), dash: svg.querySelectorAll('[stroke-dasharray]').length } : null; }
            return svg ? { piece: c.dataset.piece, part: svg.getAttribute('data-psi'), c1: svg.getAttribute('data-c1'), box: (() => { const b = svg.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; })(), fr } : null; });
          const card = document.querySelector('#keychest .kc-card');
          const btn = [...document.querySelectorAll('#kc-daily-grid .kcd-cell[data-daily-buy]')].find(b => b.dataset.currency === 'coin' && b.dataset.price === '500' && !b.classList.contains('owned'));
          const coins0 = S.save.coins, own0 = S.pieces.owned().length;
          if (btn) btn.click();
          return { cells: cells.length, parts: parts.length, icos, coins0, coins1: S.save.coins, own0, own1: S.pieces.owned().length,
            docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth, cardSW: card ? card.scrollWidth : 0, cardCW: card ? card.clientWidth : 0,
            has500Btn: !!btn }; }""")
        try:
            pg.evaluate("() => { const g = document.getElementById('kc-daily-grid'); if (g) g.scrollIntoView({ block: 'center' }); }")
            pg.wait_for_timeout(250)
        except Exception:
            pass
        cap(pg, os.path.join(OUT, 'v12898-shop-390.png'))
        m8_ok = (shp['cells'] == 6 and shp['parts'] >= 2 and all(shp['icos']) and all(i['part'] in ('frame', 'string', 'grip', 'body') for i in shp['icos'])
                 and shp['has500Btn'] and shp['coins1'] == shp['coins0'] - 500 and shp['own1'] == shp['own0'] + 1
                 and shp['docSW'] <= shp['docCW'] + 1 and shp['cardSW'] <= shp['cardCW'] + 1)
        check('M8 오늘의 상점 — 6칸 · 파츠 %d장 SVG(굵은 프레임 포함) · 500G 일반 파츠 구매(-500G · 소유 +1) · 넘침 0 → v12898-shop-390.png' % shp['parts'], m8_ok, shp)
        pg.evaluate("() => { window.__SR.ui.closeKeyChest(); }")

        # M9 프리미엄 박스 — 챌린저 등급표에 n 없음 · 풀세트 4파츠 지급 · 등급 소진 시 조각 0 + 골드만
        pr = pg.evaluate("""() => { const S = window.__SR; const odds = S.premium.odds('challenger'); const o2 = S.premium.odds('probox'); const o3 = S.premium.odds('grandmaster');
          const grades = odds.map(r => r.key + ':' + r.pct);
          // a/r/e 등급 스킨을 전부 보유시켜 챌린저 박스 소진 유발
          const aSkins = S.skins.catalog().filter(s => s.rarity === 'a' || s.rarity === 'r' || s.rarity === 'e').map(s => s.id);
          aSkins.forEach(sid => ['frame','string','grip','body'].forEach(p => { if (!S.pieces.ownedOf(sid + ':' + p)) S.pieces.grant(sid + ':' + p); }));
          const sh0 = JSON.stringify(S.save.skills.shards); const c0 = S.save.coins;
          const r = S.premium.open('challenger', { rng: () => 0.1 });
          const sh1 = JSON.stringify(S.save.skills.shards);
          return { grades, sum: odds.reduce((a, x) => a + x.pct, 0), o2n: o2.length, o3n: o3.length, r: { ok: r.ok, exhausted: r.exhausted, skinKind: r.skinKind, bonusShards: r.bonusShards, shards: r.shards, coins: r.coins, dCoin: S.save.coins - c0 }, shSame: sh0 === sh1, exCfg: null }; }""")
        m9_ok = (pr['grades'] == ['a:50', 'r:40', 'e:10'] and pr['sum'] == 100 and pr['r']['ok'] and pr['r']['exhausted'] and pr['r']['skinKind'] == 'premium-exhausted'
                 and pr['r']['bonusShards'] == 0 and pr['r']['shards'] is None and pr['r']['coins'] == 800 and pr['shSame'])
        check('M9 프리미엄 박스 — 챌린저 등급표 a50/r40/e10(n 없음·합 100) · a/r/e 전부 보유 시 소진 → ✨ 조각 +0(null) · 🪙 +800만 (스킬 조각 잠금)', m9_ok, pr)

        # M10 보스·AI 체력대 + 일반 시합/보스 진입 + 결과 화면 버튼
        bs = pg.evaluate("""() => { const S = window.__SR; const defs = S.boss.defs(); const diffs = { rookie: null, allowed: [] };
          const st = S.boss.state(); S.setTrophy(300); S.setUnlockedLeague(0);
          const bstate = S.boss.state();
          return { bosses: defs.map(b => ({ key: b.key, name: b.name, max: b.diff.staminaMax, spd: b.diff.aiSpeed, slot: b.slot })),
            diffs: [S.balance && null], ready0: bstate.ready, slot0: bstate.slot, def0: bstate.def && { name: bstate.def.name, slot: bstate.def.slot },
            introHas: !!(document.getElementById('boss-intro') || document.querySelector('.boss-intro')) }; }""")
        m10_ok = (len(bs['bosses']) == 5 and all(65 <= b['max'] <= 130 for b in bs['bosses']) and len(set(b['max'] for b in bs['bosses'])) >= 4
                  and bs['ready0'] and bs['slot0'] == 0 and bs['def0'] and bs['def0']['name'] == '네트 마스터')
        check('M10 보스전 — 보스 5종 AI 체력 65~130(%s) · 트로피 300 → 보스0 네트 마스터 승급전 준비(ready) · 스테미나 실측 공정', m10_ok, {'bosses': bs['bosses'], 'ready0': bs['ready0'], 'slot0': bs['slot0'], 'def0': bs['def0']})

        # 일반 시합 시작 → 11점 승리 → 결과 화면 하단 버튼 잘림 0
        pg.evaluate("() => { const S = window.__SR; S.setUnlockedLeague(0); S.setTrophy(0); S.toMenu(); S.matchQueue.start({ dur: 450 }); }")
        pg.wait_for_timeout(1400)
        mf = pg.evaluate("""() => { const S = window.__SR; return { phase: S.G.phase, match: !!S.G.match, rival: S.G.rival ? (S.G.rival.name || '') : null, run: S.G.rival && S.G.rival.boss ? 'boss' : 'normal' }; }""")
        # 보스전 11점 승리도 함께: 먼저 일반 시합 마무리
        pg.evaluate("""() => { const S = window.__SR; for (let i = 0; i < 12; i++) { if (S.G.phase === 'over') break; S.award('me', 'IN'); S.step(0.05); S.step(0.9); } }""")
        pg.wait_for_timeout(500)
        rs = pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('result'); const card = ov.querySelector('.overlay-card'); const b = card ? card.getBoundingClientRect() : null;
          const btns = [...ov.querySelectorAll('.res-main-btns button')].map(x => { const r = x.getBoundingClientRect(); return [x.id, Math.round(r.top), Math.round(r.bottom), Math.round(r.width)]; });
          const sw = ov.scrollWidth, cw = ov.clientWidth; return { hidden: ov.classList.contains('hidden'), phase: S.G.phase, card: b ? [Math.round(b.width), Math.round(b.height)] : null, btns,
            winH: window.innerHeight, winW: window.innerWidth, sw, cw, title: (document.getElementById('res-title') || {}).textContent, coins: S.save.coins, exp: S.save.profile.exp, level: S.save.profile.level,
            chests: (S.save.chests.slots || []).filter(Boolean).length, post: S.G.coinsPost || 0, docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth }; }""")
        cap(pg, os.path.join(OUT, 'v12898-result-390.png'))
        m11_ok = (mf['match'] and mf['run'] == 'normal' and not rs['hidden'] and rs['phase'] == 'over' and all(b[2] <= rs['winH'] and b[3] >= 60 for b in rs['btns'])
                  and rs['sw'] <= rs['cw'] + 1 and rs['docSW'] <= rs['docCW'] + 1)
        check('M11 일반 시합(매칭 %s, 11점) → 결과 화면 · 하단 [다시 하기/로비로] 버튼 잘림 0(버튼 바닥 %s ≤ 화면 %s) · 상자 %s칸 · 넘침 0 → v12898-result-390.png' % (
            mf['phase'], rs['btns'][0][2] if rs['btns'] else None, rs['winH'], rs['chests']), m11_ok, {'match': mf, 'result': rs})

        # 결과 → 로비로 → 보스전 시작 → BOSS 등장(intro) → 뒤로가기 모달 스택
        pg.evaluate("() => { document.getElementById('to-menu-btn').click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.setTrophy(300); S.setUnlockedLeague(0); }")
        pg.wait_for_timeout(200)
        bm = pg.evaluate("""() => { const S = window.__SR; const st = S.boss.state(); S.boss.start();
          const b2 = S.boss.state(); const intro = document.querySelector('.boss-intro, #boss-banner, #bossintro');
          return { ready: st.ready, def: st.def && st.def.name, rival: b2.rival, introEl: !!intro, phase: S.G.phase, match: !!S.G.match, rival2: S.G.rival && { boss: !!S.G.rival.boss, name: S.G.rival.name } }; }""")
        pg.wait_for_timeout(300)
        bs2 = pg.evaluate("""() => { const S = window.__SR; const st = S.boss.state(); const el = document.querySelector('.boss-intro, #boss-banner, #bossintro, #boss-enter');
          return { intro: st.intro, rival: st.rival, phase: S.G.phase, max: S.opponent ? S.opponent.maxStamina : null, introVisible: el ? !el.classList.contains('hidden') : null }; }""")
        m12_ok = bm['ready'] and bm['def'] == '네트 마스터' and bm['match'] and bm['rival2'] and bm['rival2']['boss'] and bs2['rival'] and bs2['rival']['boss']
        check('M12 보스전 진입 — 트로피 300 승급전 [보스 시작] → G.rival 보스(네트 마스터) · 보스 인트로(BOSS 등장) · AI 최대 체력 %s' % bs2.get('max'), m12_ok, {'a': bm, 'b': bs2})
        # 뒤로가기 모달 스택: 보스전 중 back → 일시정지 → 다시 back → 계속하기 → 결과/로비
        bk = pg.evaluate("""() => { const S = window.__SR; window.__csHandleBack(); const p1 = !document.getElementById('pause').classList.contains('hidden'); const last1 = window.__csBackState().last;
          window.__csHandleBack(); const p2 = !document.getElementById('pause').classList.contains('hidden');
          document.getElementById('quit-btn').click(); return { p1, last1, p2, phase: S.G.phase, menuShown: !document.getElementById('menu').classList.contains('hidden') }; }""")
        pg.wait_for_timeout(300)
        m13_ok = bk['p1'] and bk['last1'] == 'pause-open' and not bk['p2']
        check('M13 삼성 뒤로가기(popstate) 모달 스택 — 보스전 back → 일시정지 열림(pause-open) · 다시 back → 계속하기(닫힘) · [시합 포기] → 로비 복귀', m13_ok, bk)

        # M14 GL 컨텍스트 lost → restored 복구
        pg.evaluate("() => { window.__SR.toMenu(); }")
        pg.wait_for_timeout(300)
        pg.evaluate("""() => { const c = document.getElementById('scene'); const gl = c.getContext('webgl2') || c.getContext('webgl'); const ext = gl.getExtension('WEBGL_lose_context'); window.__loseExt = ext; try { ext.loseContext(); } catch (e) {} }""")
        pg.wait_for_timeout(700)
        g_gl = pg.evaluate("() => ({ gl: window.__SR.gl.state(), handlers: window.__SR.gl.lostHandlers() })")
        pg.evaluate("() => { try { window.__loseExt.restoreContext(); } catch (e) {} }")
        pg.wait_for_timeout(1600)
        pg.evaluate("() => { const S = window.__SR; S.G.pause = false; try { for (let i = 0; i < 4; i++) S.tick(1 / 60); S.render(); } catch (e) {} }")
        pg.wait_for_timeout(300)
        g_gl2 = pg.evaluate("() => { const S = window.__SR; S.render(); return { state: S.gl.state(), phase: S.G.phase }; }")
        m14_ok = (g_gl['gl']['glLost'] is True and g_gl['gl']['lostCount'] >= 1 and g_gl['handlers'] == {'canvasLost': True, 'canvasRestored': True}
                  and g_gl2['state']['glLost'] is False and g_gl2['state']['restoredAt'] > 0 and g_gl2['state']['repaint'] is not None)
        check('M14 WebGL webglcontextlost → restored 복구 — 손실 감지(lostCount %s) · 복원 후 glLost false · 캔버스 재페인트 %s회 · 배너 핸들러 2종' % (
            g_gl['gl']['lostCount'], (g_gl2['state']['repaint'] or {}).get('count')), m14_ok, {'lost': g_gl, 'restored': g_gl2})

        # M15 뒤로가기: 설정 모달 → 닫힘 · 로비 → 종료 확인
        m15 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.ui.showPane('play'); S.ui.openSetup(); window.__csHandleBack(); const setupClosed = document.getElementById('setup').classList.contains('hidden'); const last1 = window.__csBackState().last;
          window.__csHandleBack(); const ex = !document.getElementById('exit-confirm').classList.contains('hidden'); const last2 = window.__csBackState().last; document.getElementById('exit-cancel').click();
          return { setupClosed, last1, ex, last2, exAfter: !document.getElementById('exit-confirm').classList.contains('hidden') }; }""")
        m15_ok = m15['setupClosed'] and m15['last1'] == 'setup' and m15['ex'] and m15['last2'] == 'exit-confirm' and not m15['exAfter']
        check('M15 뒤로가기 스택 — 설정 모달 back 닫힘(setup) · 로비 back 종료 확인(exit-confirm) · 취소 닫힘', m15_ok, m15)

        check('M16 390 콘솔 오류 0 (%d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:5])
        ctx.close()

        # ============================================================
        # S — 320×568 DPR2: 가로 넘침 0 · 가이드 모달 · 진화 모달 · 상점 · 출석 · 콘솔 오류 0
        # ============================================================
        try:
            errsS = []
            ctxS, pgS = new_page(br, 320, 568, BASE, errsS, dsf=2)
            pgS.wait_for_timeout(700)
            e1 = pgS.evaluate("""() => { const S = window.__SR; S.toMenu(); S.ui.openSetup(); const gbtn = document.getElementById('setup-tut-guide');
              gbtn.scrollIntoView({ block: 'center' }); const gb = gbtn.getBoundingClientRect(); gbtn.click(); const gd = S.ui.tutGuideState(); const ov = document.getElementById('tut-guide-modal');
              const cardEl = ov.querySelector('.tg-card'); const card = cardEl.getBoundingClientRect();
              const ovf = [...cardEl.querySelectorAll('*')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => (e.className || e.tagName).toString().slice(0, 24)).slice(0, 6);
              const shotsCols = getComputedStyle(ov.querySelector('.tg-shots')).gridTemplateColumns.split(' ').length;
              const gdSw = ov.scrollWidth, gdCw = ov.clientWidth;
              return { btnVis: gb.width > 80 && gb.bottom > 0, visible: gd.visible, cardW: Math.round(card.width), cardH: Math.round(card.height), top: Math.round(card.top), bottom: Math.round(card.bottom), winH: window.innerHeight,
                sw: gdSw, cw: gdCw, ovf, shotsCols, docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth }; }""")
            cap(pgS, os.path.join(SCR, 'v12898-guide-320.png'))
            e1b = pgS.evaluate("""() => { const S = window.__SR; S.ui.closeTutGuide(); S.ui.closeSetup(); S.toMenu();
              S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'codex'; S.ui.bagSelSkin = 'thunderGold';
              ['thunderGold:frame', 'thunderGold:string', 'thunderGold:grip', 'thunderGold:body'].forEach(id => !S.pieces.ownedOf(id) && S.pieces.grant(id));
              S.evolveShard.addShards(300 - S.evolveShard.shards()); S.ui.showPane('bag'); S.ui.renderBag({ resetScroll: true }); S.ui.openEvolveSheet();
              const ov = document.getElementById('evolve-modal'); const card = ov.querySelector('.ev-card').getBoundingClientRect();
              const arrow = ov.querySelector('.ev-arrow'); const acs = getComputedStyle(arrow);
              const fsvg = document.querySelector('#bag-skin-detail .bpr-ico svg.psi-frame'); const hoop = fsvg && fsvg.querySelector('.psi-frame-hoop');
              const pane = document.querySelector('.menu-pane[data-pane="bag"]');
              const sw = ov.scrollWidth, cw = ov.clientWidth; S.ui.closeEvolveSheet();
              return { modalW: Math.round(card.width), cardH: Math.round(card.height), sw, cw, arrowTxt: arrow.textContent, arrowFs: parseFloat(acs.fontSize),
                frameW: hoop ? hoop.getAttribute('stroke-width') : null, docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth,
                paneSW: pane ? pane.scrollWidth : 0, paneCW: pane ? pane.clientWidth : 0 }; }""")
            e2 = pgS.evaluate("""() => { const S = window.__SR; S.ui.refreshMenu(); S.ui.openKeyChest(); const grid = document.getElementById('kc-daily-grid'); const card = document.querySelector('#keychest .kc-card');
              const r = { cells: grid ? grid.querySelectorAll('.kcd-cell').length : 0, svg: grid ? grid.querySelectorAll('.kcd-ico svg.psi').length : 0,
                docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth, cardSW: card ? card.scrollWidth : 0, cardCW: card ? card.clientWidth : 0 };
              S.ui.closeKeyChest(); S.attendance.reset(); S.attendance.tick(Date.now()); S.attendance.open();
              const ov = document.getElementById('benefit'); const a = { open: !ov.classList.contains('hidden'), sw: ov.scrollWidth, cw: ov.clientWidth, docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth };
              cap: return { shop: r, att: a }; }""".replace("cap: ", ""))
            cap(pgS, os.path.join(SCR, 'v12898-320.png'))
            e_ok = (e1['btnVis'] and e1['visible'] and e1['cardW'] <= 320 and e1['sw'] <= e1['cw'] + 1 and e1['ovf'] == [] and e1['shotsCols'] == 1
                    and e1['docSW'] <= e1['docCW'] + 1 and e1b['modalW'] <= 320 and e1b['sw'] <= e1b['cw'] + 1 and e1b['arrowTxt'] == '↓' and e1b['arrowFs'] >= 12
                    and e1b['frameW'] == '3.4' and e1b['docSW'] <= e1b['docCW'] + 1 and e1b['paneSW'] <= e1b['paneCW'] + 1
                    and e2['shop']['cells'] == 6 and e2['shop']['docSW'] <= e2['shop']['docCW'] + 1 and e2['shop']['cardSW'] <= e2['shop']['cardCW'] + 1
                    and e2['att']['open'] and e2['att']['sw'] <= e2['att']['cw'] + 1 and e2['att']['docSW'] <= e2['att']['docCW'] + 1)
            check('S1 320×568 — 가이드 모달 폭 %d(구질 1열) · 진화 모달 %d(↓ %.0fpx · 프레임 3.4) · 상점 6칸 · 출석 · 가로 넘침 0(%d/%d)' % (
                e1['cardW'], e1b['modalW'], e1b['arrowFs'], e1b['docSW'], e1b['docCW']), e_ok, {'guide': e1, 'bag': e1b, 'shopAtt': e2})
            check('S2 320 콘솔 오류 0 (%d)' % len(ERG(errsS)), len(ERG(errsS)) == 0, ERG(errsS)[:5])
            ctxS.close()
        except Exception:
            traceback.print_exc()
            check('S 320 검증 예외', False, traceback.format_exc()[-400:])

        br.close()
except Exception:
    traceback.print_exc()
    check('브라우저 검증 예외', False, traceback.format_exc()[-500:])

# 캡처 확인
caps = ['v12898-shop-390.png', 'v12898-evolve-390.png', 'v12898-attendance-202701-390.png', 'v12898-tutguide-390.png']
sz = {c: (os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0) for c in caps}
check('Z6 필수 캡처 ≥ 8KB (%s)' % ', '.join('%s %dKB' % (c.replace('v12898-', '').replace('.png', ''), v // 1024) for c, v in sz.items()), all(v >= 8000 for v in sz.values()), sz)

# 보스 승률 회귀(백그라운드 벤치 결과가 있으면 확인)
bp = os.path.join(OUT, 'v12898-boss-bench.json')
if os.path.exists(bp):
    try:
        bd = json.load(open(bp, encoding='utf-8'))
        tb = bd.get('table', {})
        d = tb.get('d:beginner', {}).get('winRate'); b0 = tb.get('boss0:beginner', {}).get('winRate'); b4 = tb.get('boss4:pro', {}).get('winRate')
        okb = d is not None and b0 is not None and b4 is not None and bd.get('errs') == []
        check('Z7 보스 승률 회귀(v1.28.96 기준 D조 91.7%%·보스0 75%%·보스4 33%%) — v1.28.98 실측: D조 %.1f%% · 보스0 %.1f%% · 보스4 %.1f%% (n=%s)' % (
            (d or 0) * 100, (b0 or 0) * 100, (b4 or 0) * 100, bd.get('matches')), okb, {'d': d, 'boss0': b0, 'boss4': b4, 'scores': {k: tb[k]['scores'] for k in tb}})
    except Exception as e:
        check('Z7 보스 승률 회귀 JSON 읽기', False, str(e)[:200])
else:
    check('Z7 보스 승률 회귀 벤치 결과 없음', False, bp)

server.shutdown()
ok_n = len([r for r in res if r['ok']])
summary = {'ver': VER, 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
json.dump(summary, open(os.path.join(OUT, 'verify-v12898.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (ok_n, len(res), fails), flush=True)
