# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.07 — 🦶 스텝 부드러움 전면 개선(연속 속도 모델 · 샤세 스텝 완만화 · 관성 감속) + 남은 EN 잔존 한국어 0 + 회귀 검증.

 ① main.js — 걸음 리듬 유지 + 루트 이동을 '연속 속도 적분'으로(v1.29.06 톱니 0): 입력 이동 · 홈 복귀 · 관성 감속.
 ② athlete.js — 샤세 리드/따라발: dur 0.085~0.150(속도 비례) · hold 0.86 · 사다리꼴(trap) 이징 · ahead 상한 0.38 · maxAhead 0.78.
 ③ i18n.js — 영문 모드에서 발굴한 잔존 한국어(로비 조 매칭 · 트로피 로드 · 상점/열쇠 안내 · 도전 시트 · 상점 열쇠 버튼) 사전 7번째 블록 + 규칙 4종.
 ④ 브라우저 실측 — 스텝 전(v1.29.06 oldsrc) → 후(v1.29.07 dist) 프레임별 속도·저크·정지·복귀·발 최대 이동량 · EN 잔존 한국어 0 ·
    기능(파편 합성 · 출석 2027-01-01 경계 · 오늘의 상점 가격/열쇠 전용) · 전 버전 회귀 · 390/320 넘침 0 · 콘솔 오류 0 · 캡처.
"""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
OLD = '/workspace/work/oldsrc12906'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9645
OLD_PORT = 9644
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12907'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


for _p, _d in ((PORT, DIR), (OLD_PORT, OLD)):
    threading.Thread(target=Srv(('127.0.0.1', _p), lambda *a, _d=_d, **k: Q(*a, directory=_d, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12907=%d&onboard=0&test=1' % (PORT, int(time.time()))
OLDBASE = 'http://127.0.0.1:%d/?v12906=%d&onboard=0&test=1' % (OLD_PORT, int(time.time()))
VER = '1.29.07'
PREV = '1.29.06'
BASE_COMMIT = '87eefdc'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:70])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1400]), flush=True)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


# ================= Z static =================
src_main = read(os.path.join(SRC, 'js/main.js')); src_ui = read(os.path.join(SRC, 'js/ui.js'))
src_i18n = read(os.path.join(SRC, 'js/i18n.js')); src_ath = read(os.path.join(SRC, 'js/athlete.js'))
appmin = read(os.path.join(DIR, 'js/app.min.js')); i18nmin = read(os.path.join(DIR, 'js/i18n.min.js'))

z1 = (all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'), os.path.join(SRC, 'privacy.html'),
                                   os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'court-smash/privacy.html'),
                                   os.path.join(REPO, 'badminton-rally-3d/package.json'), os.path.join(REPO, 'badminton-rally-3d/sw.js'), os.path.join(REPO, 'badminton-rally-3d/index.html'),
                                   os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js'), os.path.join(DIR, 'privacy.html')])
      and ("const APP_VER = '%s'" % VER) in src_main and ('?v=' + VER) in src_main
      and PREV not in src_main and PREV not in read(os.path.join(DIR, 'index.html')) and PREV not in appmin and PREV not in i18nmin
      and ("const VERSION = '%s'" % VER) in read(os.path.join(DIR, 'sw.js')) and ("const VERSION = '%s'" % VER) in read(os.path.join(REPO, 'badminton-rally-3d/sw.js'))
      and "const CACHE_PREFIX = 'court-smash-standalone-';" in read(os.path.join(DIR, 'sw.js'))
      and 'v1.29.07' in read(os.path.join(REPO, 'court-smash/privacy.html')) and '8fd7c85' not in read(os.path.join(REPO, 'court-smash/privacy.html')))
check('Z1 버전 1.29.07 통일 — 소스 APP_VER/package/?v=/privacy · dist index/sw/privacy/app.min/i18n.min · 저장소 원본+court-smash · 1.29.06 잔존 0 · standalone SW 캐시 접두사 유지', z1)

z2 = {
    'consts': all(s in src_main for s in ['const STEP_ACCEL_TAU = 0.048', 'const STEP_STOP_TAU = 0.034', 'const STEP_RECOV_SPD = 1.26', 'function stepCruise(stepLen, stepDur, dt)']),
    'cruise': 'P.stepCruise = stepCruise(stepLen, P.stepDur, dt);' in src_main,
    'input_integrate': ('const cruise = P.stepCruise || 3.4;' in src_main and 'const bl = 1 - Math.exp(-dt / STEP_ACCEL_TAU);' in src_main and 'P.x += (curVx + (ux * cruise - curVx) * bl) * dt;' in src_main),
    'inertia_stop': 'const dec = Math.exp(-dt / STEP_STOP_TAU);' in src_main and 'Math.hypot(dvx, dvz) < 0.08' in src_main,
    'recover_dist': 'P.recoverT = Math.max(0, (P.recoverT || 0) - Math.hypot(mvx, mvz) * dt * (0.030 / 0.32));' in src_main and 'P.stepCruise = STEP_RECOV_SPD;' in src_main,
    'foot_phase': 'P.footPhase = 1 - Math.max(0, P.stepT) / Math.max(0.01, P.stepDur);' in src_main,
}
check('Z2 main.js 정적 — 스텝 연속 속도 모델: STEP_ACCEL_TAU 0.048 · STEP_STOP_TAU 0.034 · STEP_RECOV_SPD 1.26 · stepCruise(v1.29.06 평균속도 재현) · 관성 감속 · 복귀 예산 거리 비례(홈까지 자동 복귀 유지)', all(z2.values()), {k: v for k, v in z2.items() if not v})

z3 = {
    'dur': 'const dur = Math.max(0.085, Math.min(0.150, 0.36 / Math.max(0.8, spdS)));' in src_ath,
    'trail': ('Math.max(0.080, dur * 0.90), 0.86,' in src_ath and "trailSide * 0.16, 'trap');" in src_ath),
    'lead': ('let ahead = Math.min(0.38, 0.16 + spdS * dur * 0.95 + catchUp * 0.50);' in src_ath and "Math.max(-0.62, Math.min(0.62, Math.atan2(ldx, ldz) * 0.48 + leadSide * 0.10)), 'trap');" in src_ath),
    'maxahead': 'const maxAhead = Math.max(0.18, 0.78 - trailBehindN);' in src_ath,
    'far_step': 'Math.max(0.080, dur * 0.90), 0.86' in src_ath or "'trap'" in src_ath,
}
check('Z3 athlete.js 정적 — 샤세 리드/따라발 완만화: dur 0.085~0.150(속도 비례) · 공중 0.90배 dur · hold 0.86 · ahead 상한 0.38 · maxAhead 0.78-따라발 · trap 이징', all(z3.values()), {k: v for k, v in z3.items() if not v})

z4 = {
    'dict': all(s in src_i18n for s in ['"미수령 보상 3개!": "Unclaimed rewards: #!"', '"받기!": "Claim!"', '"✓ 통과": "✓ Cleared"', '"도전하기": "Challenge"',
                                         '"15연승 달성 시마다 🔑 열쇠 +1!": "Every #-win streak: 🔑 Key +#!"', '"열쇠 0개로 열기 🔑": "Open with 🔑 ×#"',
                                         '"시합 시작": "Start Match"', '"C조 AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×1.4": "League C AI · # pts · single set (best of #) · ×# reward"',
                                         'Daily tactic challenge #/# (🔑+#)', 'Counts only in your league’s AI matches']),
    'rules': all(s in src_i18n for s in ['/^친선 도전 · 트로피 변동 0 · 승리 시 🪙 (\\d+)G$/', '/^(\\d+) ~ (\\d+) 🏆 · 친선 도전 · 트로피 변동 0 · 승리 시 🪙 (\\d+)G$/',
                                         '/^미수령 보상 (\\d+)개!$/', '/^(.+) · 🏆 ([\\d,]+) \\/ ([\\d,]+)$/']),
    'block': 'v1.29.07 DICT 추가' in src_i18n and 'v1.29.07' in src_i18n,
}
check('Z4 i18n.js 정적 — v1.29.07 ADD7(20항목: 시합 시작·조별 매칭·트로피 로드·받기!·상점/열쇠 안내·도전하기·열쇠로 열기) + RULES 4종(친선 도전·미수령 보상·🏆 N/5,000·C조 매치)', all(z4.values()), {k: v for k, v in z4.items() if not v})

z5 = ('Unclaimed rewards: #!' in i18nmin and 'Friendly challenge' in i18nmin and 'League C AI · ' in i18nmin and 'Open with 🔑 ×#' in i18nmin and 'single set (best of #)' in i18nmin
      and '.stepCruise' in appmin and '.085' in appmin and '1.29.07' in appmin)
check('Z5 dist 번들 반영 — i18n.min(Unclaimed rewards · Friendly challenge · League C AI · single set (best of #) · Open with 🔑 ×#) · app.min(.stepCruise · 샤세 .085 · 버전 1.29.07)', z5)

try:
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html',
                                  'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json', 'badminton-rally-3d/privacy.html']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace(VER, PREV)
        old = subprocess.check_output(['git', '-C', REPO, 'show', BASE_COMMIT + ':' + f]).decode('utf-8', 'replace')
        if new != old:
            real.append(os.path.basename(f))
    expected = {'athlete.js', 'i18n.js', 'main.js'}
    unexpected = [f for f in real if f not in expected]
    chd = sorted(os.path.basename(f) for f in subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'court-smash']).decode().split())
    hunks = []
    for line in subprocess.check_output(['git', '-C', REPO, 'diff', '-U0', BASE_COMMIT, '--', 'badminton-rally-3d/js/athlete.js']).decode().splitlines():
        m = re.match(r'^@@ -\d+(?:,\d+)? \+(\d+)', line)
        if m:
            hunks.append(int(m.group(1)))
    hunks_ok = bool(hunks) and all((2500 <= h <= 2775) or h <= 20 for h in hunks)
    check('Z6 회귀 0 — 기준 %s 대비 실제 변경 = %s (예상 밖 %s) · dist 변경 %s · athlete.js 변경 구간 %s(샤세 스텝 블록만 — 스윙 앞발·런지 규칙 무변경)' % (BASE_COMMIT, ', '.join(sorted(real)), unexpected, chd, hunks),
          not unexpected and set(real) == expected and chd == ['app.min.js', 'i18n.min.js', 'index.html', 'privacy.html', 'sw.js'] and hunks_ok,
          {'real': real, 'unexpected': unexpected, 'dist': chd, 'hunks': hunks})
except Exception as e:
    check('Z6 회귀 diff', False, str(e)[:200])


# ================= Browser =================
def mk(br, w=390, h=844, errs=None, dsf=1, url=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url or BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(500)
    return ctx, pg


# --- 스텝 프레임 프로브(전/후 동일 스크립트) ---
PROBE = r"""(o) => {
  const S = window.__SR, G = S.G, P = S.P, B = S.body(); const ik = B.ik;
  const MOVES = {
    lateral_long: (f) => [-1, 0],
    side_reverse: (f) => (f < 40 ? [-1, 0] : [1, 0]),
    side_stop: (f) => (f < 26 ? [-1, 0] : null),
    recover: (f) => null
  };
  const out = [];
  for (const sc of o.scenarios) {
    S.toMenu(); S.step(0.08);
    const save = S.save; save.settings.diff = null; save.settings.diffAutoOff = false; save.settings.mode = 11;
    save.boss = save.boss || {}; save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; save.boss.retry = null; save.boss.titles = save.boss.titles || [];
    save.unlockedLeague = 0; save.trophy = 0;
    S.start({ view: '3p' }); S.step(0.15);
    const rally = sc.hit ? { x: sc.px||0, y: 1.45, z: (sc.pz||-2.6)+0.45, vx: 0, vy: 0.1, vz: -0.2, px: sc.px||0, pz: sc.pz||-2.6, from: 'ai', shots: 3 } : { x: 0, y: 14, z: -3.0, vx: 0, vy: 0, vz: 0, px: sc.px||0, pz: sc.pz||-2.6, from: 'ai', shots: 3 };
    S.setupRally(rally); S.tick(1/60); S.step(0.35); S.setupRally(rally); S.tick(1/60);
    G.guide.on = false; if (G.pause) G.pause = false;
    const rows = []; let prev = null, swung = false;
    const snap = () => ({ x: P.x, z: P.z, yaw: G.bodyYaw||0, fLx: ik.L.x, fLz: ik.L.z, fRx: ik.R.x, fRz: ik.R.z, hL: ik.L.h||0, hR: ik.R.h||0 });
    prev = snap();
    for (let f = 0; f < sc.frames; f++) {
      const mv = (MOVES[sc.move] || (() => null))(f);
      S.input.move.x = mv ? mv[0] : 0; S.input.move.y = mv ? mv[1] : 0;
      if (sc.hit && !swung && G.lastHit === 'ai') { const rr = S.reach(); if (rr && rr.ok) { S.swing({ type: 'clear', power: 0.8, aim: 0 }); swung = true; } }
      S.tick(1/60);
      const cur = snap();
      rows.push({ f, x: +P.x.toFixed(4), z: +P.z.toFixed(4), sp: +P.speedNow.toFixed(3), recT: +(P.recoverT||0).toFixed(2),
        dx: +(P.x-prev.x).toFixed(4), dz: +(P.z-prev.z).toFixed(4), dYaw: +((G.bodyYaw||0)-prev.yaw).toFixed(4),
        dFL: +Math.hypot(cur.fLx-prev.fLx, cur.fLz-prev.fLz).toFixed(4), dFR: +Math.hypot(cur.fRx-prev.fRx, cur.fRz-prev.fRz).toFixed(4),
        hL: +cur.hL.toFixed(3), hR: +cur.hR.toFixed(3) });
      prev = cur;
    }
    S.input.move.x = 0; S.input.move.y = 0;
    out.push({ name: sc.name, rows });
  }
  return out;
}"""

SC = [
    {'name': 'lateral_long', 'move': 'lateral_long', 'px': 0, 'pz': -2.6, 'frames': 50},
    {'name': 'side_reverse', 'move': 'side_reverse', 'px': 0, 'pz': -2.6, 'frames': 88},
    {'name': 'side_stop', 'move': 'side_stop', 'px': 0, 'pz': -2.6, 'frames': 50},
    {'name': 'recover', 'move': 'recover', 'px': 2.0, 'pz': -4.4, 'frames': 80, 'hit': True},
]


def stepagg(data):
    d = {r['name']: r['rows'] for r in data}
    out = {}
    lat = d['lateral_long']
    moving = [r for r in lat if r['f'] >= 8]
    spds = [r['sp'] for r in moving]
    out['lat_vmax'] = max(spds)
    out['lat_zeros'] = sum(1 for r in moving if r['sp'] < 0.01)
    out['lat_jerk'] = max(abs(spds[i + 1] - spds[i]) for i in range(len(spds) - 1))
    out['lat_ramp'] = [round(r['sp'], 2) for r in lat[:8]]
    out['lat_footMax'] = max(max(r['dFL'], r['dFR']) for r in lat)
    out['lat_hMax'] = max(max(r['hL'], r['hR']) for r in lat)
    rv = d['side_reverse']
    sp_rv = [r['sp'] for r in rv[40:52]]
    out['rev_stall_frames'] = sum(1 for s in sp_rv if s < 0.05)
    out['rev_min_after_flip'] = min(sp_rv)
    out['rev_max_dyaw'] = max(abs(r['dYaw']) for r in rv)
    out['rev_jerk'] = max(abs(r['sp'] if False else (sp_rv[i + 1] - sp_rv[i])) for i in range(len(sp_rv) - 1))
    st = d['side_stop']
    rel = 26
    after = [r['sp'] for r in st[rel - 1:]]
    glide = 0
    for s in after:
        if s < 0.05: break
        glide += 1
    out['stop_glide_frames'] = glide
    out['stop_first_after_release'] = st[rel]['sp']
    out['stop_end_x'] = st[-1]['x']
    out['stop_jerk'] = max(abs(after[i + 1] - after[i]) for i in range(len(after) - 1))
    rc = d['recover']
    rec_rows = [r for r in rc if r['recT'] > 0]
    out['rec_frames'] = len(rec_rows)
    if rec_rows:
        sc_ = [r['sp'] for r in rec_rows[:30]]
        out['rec_spd'] = round(sum(sc_[8:26]) / max(1, len(sc_[8:26])), 3)
        out['rec_zeros_mid'] = sum(1 for x in sc_[4:26] if x < 0.01)
        out['rec_tail'] = [r['sp'] for r in rec_rows[28:36]]
        out['rec_steady'] = round(sum(out['rec_tail'][:6]) / 6.0, 3) if out['rec_tail'] else 0
    return out


try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs = []
        ctx, pg = mk(br, 390, 844, errs)
        after_raw = pg.evaluate(PROBE, {'scenarios': SC})
        ctx.close()
        errs_old = []
        ctxo, pgo = mk(br, 390, 844, errs_old, url=OLDBASE)
        before_raw = pgo.evaluate(PROBE, {'scenarios': SC})
        ctxo.close()
        A = stepagg(after_raw); B = stepagg(before_raw)
        json.dump({'before': B, 'after': A, 'before_raw': before_raw, 'after_raw': after_raw}, open(os.path.join(OUT, 'v12907-step-metrics.json'), 'w'), ensure_ascii=False)
        ok_b1 = (B['lat_zeros'] > 0 and A['lat_zeros'] == 0 and 4.15 <= A['lat_vmax'] <= 4.30 and A['lat_jerk'] < B['lat_jerk'] * 0.5
                 and A['lat_footMax'] <= 0.27 and A['lat_hMax'] <= 0.80 and B['lat_jerk'] > 3.0)
        check('B1 스텝 부드러움 실측(390 · 좌우 이동 50프레임, 전 v1.29.06 → 후 v1.29.07) — 걸음 경계 정지 프레임 %d → %d · 저크 %.2f → %.2f m/s/f · 정속 %.2f → %.2f · 초반 가속 %s → %s · 발 프레임 최대 이동 %.3f → %.3f m · 리치 h 최대 %.2f → %.2f'
              % (B['lat_zeros'], A['lat_zeros'], B['lat_jerk'], A['lat_jerk'], B['lat_vmax'], A['lat_vmax'], B['lat_ramp'][:5], A['lat_ramp'][:5], B['lat_footMax'], A['lat_footMax'], B['lat_hMax'], A['lat_hMax']),
              ok_b1, {'before': B, 'after': A})
        ok_b2 = (A['rev_stall_frames'] <= 1 and B['rev_stall_frames'] >= 2 and A['rev_min_after_flip'] >= 0.0 and A['rev_max_dyaw'] <= 0.13
                 and A['stop_glide_frames'] >= 4 and A['stop_first_after_release'] > 1.5 and A['stop_jerk'] < 1.7
                 and A['rec_frames'] >= 20 and 1.20 <= A['rec_steady'] <= 1.32 and A['rec_zeros_mid'] == 0 and B['rec_zeros_mid'] >= 1)
        check('B2 급전환·정지·복귀 실측 — 좌우 반전(40프레임): 정지 프레임 %d(전 %d) · 최저 속도 %.2f(전 %.2f) · 몸통 yaw 최대 %.3f rad/f | 정지: 감속 활주 %d프레임(전 %d) · 첫 프레임 속도 %.2f(전 %.2f) · 감속 저크 %.2f | 홈 복귀: %d프레임 등속 %.2f m/s(전 후반 %.2f) · 중간 정지 %d(전 %d)'
              % (A['rev_stall_frames'], B['rev_stall_frames'], A['rev_min_after_flip'], B['rev_min_after_flip'], A['rev_max_dyaw'], A['stop_glide_frames'], B['stop_glide_frames'], A['stop_first_after_release'], B['stop_first_after_release'], A['stop_jerk'], A['rec_frames'], A['rec_steady'], B.get('rec_steady', 0), A['rec_zeros_mid'], B['rec_zeros_mid']),
              ok_b2, {'before': B, 'after': A})

        # ---------- B3 EN 잔존 한국어 0 (로비·화면 3탭·모달 15종) ----------
        errs2 = []
        ctx2, pg2 = mk(br, 390, 844, errs2)
        SCAN = """(id) => { const el = id === 'body' ? document.body : document.getElementById(id); if (!el) return { miss: true }; const out = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = (n.nodeValue || '').trim(); if (!/[\\uac00-\\ud7a3]/.test(s)) continue; const e = n.parentElement; if (!e || e.closest('.hidden')) continue; const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue; const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue; if (s === '한국어') continue; out.push(s.slice(0, 60)); } return out; }"""
        pg2.evaluate("""() => { const S = window.__SR; S.G.pause = false; S.toMenu();
          const save = S.save; save.coins = 9000; save.keys = 12; save.trophy = 350; save.unlockedLeague = 1;
          save.gradeShards = { n: 9, a: 5, r: 4, e: 3, l: 2, h: 1 }; save.craftPity = {};
          save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = '';
          save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
          window.I18N.setLang('en'); }""")
        pg2.wait_for_timeout(250)
        en = {}
        en['lobby'] = pg2.evaluate(SCAN, 'body')
        for pane in ['play', 'grow', 'bag']:
            pg2.evaluate("(p) => window.__SR.ui.showPane(p)", pane); pg2.wait_for_timeout(320); en['pane:' + pane] = pg2.evaluate(SCAN, 'body')
        pg2.evaluate("() => window.__SR.ui.showPane('play')"); pg2.wait_for_timeout(120)
        seq = [('setup', 'S.ui.openSetup()', 'setup'), ('skills', 'S.ui.openSkills()', 'skills'), ('train', 'S.ui.openTrain()', 'train'), ('trophyroad', 'S.ui.openTrophyRoad()', 'trophyroad'),
               ('tutguide', 'S.ui.openTutGuide()', 'tut-guide-modal'), ('odds', 'S.ui.openOddsSheet()', 'odds-modal'), ('shopguide', 'S.ui.openShopGuide()', 'shop-guide'),
               ('keyinfo', 'S.ui.openKeyInfo()', 'key-info'), ('challenge', 'S.ui.openChallengeSheet()', 'challenge'), ('nickmodal', 'S.ui.openNickModal()', 'nickmodal'),
               ('keychest', 'S.ui.openKeyChest()', 'keychest'), ('benefit-attend', 'S.ui.openBenefit("attend")', 'benefit'), ('benefit-tactic', 'S.ui.setBenefitTab("tactic")', 'benefit'),
               ('evolve', 'S.ui.openEvolveSheet()', 'evolve-modal'), ('coll', 'S.ui.openCollectionSheet()', 'coll-modal')]
        for nm, call, elid in seq:
            pg2.evaluate("() => { const S = window.__SR; ['closeSetup','closeSkills','closeTrain','closeTrophyRoad','closeTutGuide','closeOddsSheet','closeShopGuide','closeKeyInfo','closeChallengeSheet','closeNickModal','closeKeyChest','closeBenefit','closeEvolveSheet','closeCollectionSheet'].forEach(f => { try { S.ui[f] && S.ui[f](); } catch(e){} }); }")
            pg2.wait_for_timeout(70)
            try:
                pg2.evaluate("() => { const S = window.__SR; " + call + "; }")
            except Exception as e:
                en['err:' + nm] = str(e)[:100]
            pg2.wait_for_timeout(240)
            en[nm] = pg2.evaluate(SCAN, elid)
        # setup 은 관리자(테스트 전용) 구역을 제외하고 확인
        en['setup'] = [s for s in en['setup'] if s not in ('인증됨 — 관리자 지급 버튼이 열려 있어요', '골드 지급', '🔑 +10개', '열쇠 지급', '🧩 전체 +5장', '스킬 조각 지급', '⚡ 전체 스킬 해금')]
        bad = {k: v for k, v in en.items() if isinstance(v, list) and v}
        ok_b3 = not bad
        check('B3 EN 잔존 한국어 0 — 로비 + 화면 3탭 + 모달 15종(설정·스킬·훈련·트로피 로드·튜토리얼 안내·확률표·상점 안내·열쇠 안내·도전 시트·닉네임·상점·출석/전술 혜택·파편 합성·도감 보유효과) · 한국어 버튼 라벨 제외', ok_b3, bad)

        # ---------- B4 EN 번역 문자열 스팟 ----------
        b4 = pg2.evaluate("""() => { const T = (s) => window.I18N.translateText(s); return {
          c: T('시합 시작 · C조 매치'), cai: T('C조 AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×1.4'), bai: T('B~A조 AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×1.85'),
          s: T('선수 AI 자동 매칭 · 11점 · 단 1세트 · 보상 ×2.35'), g: T('🥈 C조 · 🏆 350 / 5,000'), tr: T('미수령 보상 3개!'), cl: T('받기!'),
          fr: T('0 ~ 299 🏆 · 친선 도전 · 트로피 변동 0 · 승리 시 🪙 16G'), fr2: T('친선 도전 · 트로피 변동 0 · 승리 시 🪙 24G'), ps: T('✓ 통과'), go: T('도전하기'),
          ko: T('열쇠 1개로 열기 🔑'), ko2: T('열쇠 2개로 열기 🔑'), st: T('15연승 달성 시마다 🔑 열쇠 +1!'), sn: T('· 연승이 길수록 트로피 보너스도 커져요'),
          src: T('매일 전술 도전 3/3 (🔑+1) · 출석 5·15·25일 (🔑+1) · 출석 30일 (🔑+2) · 15연승 (🔑+1) · 레벨업 (5레벨마다 🔑+2) · 트로피 로드 · 튜토리얼'),
          fut: T('+ 출시 후 광고/인앱결제 예정 — 열쇠를 더 얻을 수 있는 방법을 준비 중이에요 · 열쇠는 골드(🪙)로 살 수 없어요'),
          sgr: T('내 트로피 조 AI 매치 · 승급 도전 · 1:1 온라인만 인정 (하위 조 친선·도장깨기 제외) · 15 · 30 · 45…연승마다 자동 지급') }; }""")
        ok_b4 = (b4['c'] == 'Start Match · League C match' and b4['cai'] == 'League C AI · 11 pts · single set (best of 1) · ×1.4 reward' and b4['bai'] == 'League B~A AI · 11 pts · single set (best of 1) · ×1.85 reward'
                 and b4['s'] == 'Pro AI · 11 pts · single set (best of 1) · ×2.35 reward' and b4['g'] == '🥈 League C · 🏆 350 / 5,000' and b4['tr'] == 'Unclaimed rewards: 3!' and b4['cl'] == 'Claim!'
                 and b4['fr'] == '0 ~ 299 🏆 · Friendly challenge · no trophy change · 🪙 +16G on win' and b4['fr2'] == 'Friendly challenge · no trophy change · 🪙 +24G on win'
                 and b4['ps'] == '✓ Cleared' and b4['go'] == 'Challenge' and b4['ko'] == 'Open with 🔑 ×1' and b4['ko2'] == 'Open with 🔑 ×2'
                 and b4['st'] == 'Every 15-win streak: 🔑 Key +1!' and b4['sn'] == '· longer streaks give bigger trophy bonuses'
                 and 'Daily tactic challenge 3/3 (🔑+1)' in b4['src'] and 'every 5 levels 🔑+2' in b4['src'] and b4['src'].count('#') == 0
                 and 'Ads / in-app purchases planned after launch' in b4['fut'] and 'Counts only in your league’s AI matches' in b4['sgr'] and '1:1 Online' in b4['sgr'] and 'every 15 · 30 · 45… win streak' in b4['sgr'])
        check('B4 EN 번역 스팟 — 시합 시작·조별 매칭(C/B~A/선수 ×보상) · 🥈 League C · 🏆 350 / 5,000 · Unclaimed rewards/Claim · Friendly challenge(0~299/16G·24G) · ✓ Cleared/Challenge · Open with 🔑 ×N · 연승/열쇠 안내 3종 (# 잔존 0)', ok_b4, b4)
        pg2.evaluate("() => window.I18N.setLang('ko')")
        ctx2.close()

        # ---------- B5 기능: 파편 합성 성공/실패 + 결과 팝업 · 도감 보유효과 · 가방 인라인 상세 (회귀) ----------
        errs3 = []
        ctx3, pg3 = mk(br, 390, 844, errs3)
        pg3.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu();
          const save = S.save; save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = '';
          save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; save.craftPity = {}; }""")
        b5 = pg3.evaluate("""() => { const S = window.__SR; const E = S.evolveShard;
          const rFail = E.try('n2a', () => 0.99); const afterFail = { pity: E.pity('n2a'), n: E.gradeShards().n };
          const rOk = E.try('n2a', () => 0.0); const afterOk = { pity: E.pity('n2a'), n: E.gradeShards().n, total: S.save.skins.pieces.length };
          const info = E.info(); const tiers = Array.isArray(info) ? info.length : 0;
          const shown = S.ui.openCraftResult(rOk); const res = E.result(); E.closeResult();
          return { failOk: rFail.ok, failRes: rFail.success, failPity: rFail.pity, afterFail: afterFail, okOk: rOk.ok, okRes: rOk.success, okPiece: !!(rOk.piece && rOk.piece.id), afterOk: afterOk, tiers: tiers, shown: !!shown, hasResult: !!(res && res.open), equipTxt: res ? res.equipTxt : '', okTxt: res ? res.okTxt : '', closed: !(E.result() || {}).open }; }""")
        ok_b5a = (b5['failOk'] and b5['failRes'] is False and b5['failPity'] == 1 and b5['afterFail']['pity'] == 1 and b5['afterFail']['n'] == 3
                  and b5['okOk'] and b5['okRes'] is True and b5['okPiece'] and b5['afterOk']['pity'] == 0 and b5['afterOk']['n'] == 1 and b5['afterOk']['total'] >= 1
                  and b5['tiers'] == 5 and b5['shown'] and b5['hasResult'] and b5['equipTxt'] == '바로 장착' and b5['okTxt'] == '확인' and b5['closed'])
        # 회귀: v1.29.05 가방 인라인 상세 · v1.29.04 합성 모달 · v1.29.03 도감 보유효과 바
        # 가방 인라인 상세 + 합성 모달 + 도감 바 (v1.29.05/04/03 회귀)
        reg = pg3.evaluate("""() => { const S = window.__SR; const save = S.save;
          save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = '';
          save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; save.craftPity = {};
          const ps = S.pieces.all().filter(p => p.skinId === 'thunderGold').slice(0, 3);
          S.save.skins.pieces = ps.map(p => p.id); S.save.skins.equippedParts = {};
          S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'codex'; S.ui.bagFilter = 'all'; S.ui.bagSelSkin = ''; S.ui.renderBag();
          const bar = document.querySelector('.coll-bar, #coll-bar, [data-coll-open], .bag-coll-bar');
          return { bar: bar ? bar.textContent.replace(/\\s+/g, ' ').trim().slice(0, 60) : '', sets: S.collection && S.collection.state ? S.collection.state().sets : null }; }""")
        pg3.wait_for_timeout(250)
        pg3.evaluate("() => { const c = document.querySelector('.bag-skins .bag-skin[data-skin=\\\"thunderGold\\\"]'); if (c) c.scrollIntoView({ block: 'center' }); }")
        pg3.wait_for_timeout(150)
        pg3.locator('.bag-skins .bag-skin[data-skin="thunderGold"]').click()
        pg3.wait_for_timeout(350)
        r1 = pg3.evaluate("""() => { const d = document.getElementById('bag-skin-detail'); if (!d) return { ok: false }; const r = d.getBoundingClientRect();
          return { ok: true, inVp: r.top >= 0 && r.bottom <= innerHeight, rows: d.querySelectorAll('.bag-piece-row').length, craft: !!d.querySelector('#bsd-craft-link'), close: !!d.querySelector('[data-skin-close]') }; }""")
        pg3.evaluate("() => { const b = document.querySelector('#bsd-craft-link'); if (b) b.click(); }")
        pg3.wait_for_timeout(450)
        r2 = pg3.evaluate("""() => { const m = document.getElementById('evolve-modal'); const vis = m && getComputedStyle(m).display !== 'none' && m.offsetHeight > 0;
          return { open: !!vis, rows: m ? m.querySelectorAll('.ev-row, [data-ev-tier], .ev-tier').length : 0, chips: m ? [...m.querySelectorAll('.ev-sum > *')].length : 0,
            ow: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
        pg3.evaluate("() => { window.__SR.ui.closeEvolveSheet && window.__SR.ui.closeEvolveSheet(); }")
        bar_txt = (reg.get('bar') or '').replace(' ', '')
        ok_b5b = (r1.get('ok') and r1['inVp'] and r1['rows'] == 4 and r1['craft'] and r1['close'] and r2['open'] and r2['rows'] >= 5 and r2['chips'] == 6 and r2['ow'] <= r2['cw'] + 1
                  and '✨도감보유효과' in bar_txt and '/43세트' in bar_txt)
        check('B5 회귀 0 — v1.29.04 파편 합성 실패(파편 −2 · 천장 1) → 성공(파편 5→1 · 천장 0 · 새 파츠 저장) + 결과 팝업/연출 · 가방 인라인 파츠 상세 4파츠·합성 바로가기·✕·뷰포트 안 · 합성 모달 5단계 행+6칩 · 도감 보유효과 바(%s)' % (reg.get('bar') or '')[:26],
              ok_b5a and ok_b5b, {'b5': b5, 'reg': reg, 'detail': r1, 'evolve': r2})

        # ---------- B6 출석 2027-01-01 경계 + 즉시 개봉 · 오늘의 상점 가격/열쇠 전용 ----------
        b6 = pg3.evaluate("""() => { const S = window.__SR, A = S.attendance, save = S.save;
          A.reset(); save.chests = save.chests || { slots: [null, null, null, null], opened: 0 }; save.chests.slots = [null, null, null, null];
          const t0 = new Date('2026-12-31T23:59:00+09:00').getTime();
          const t1 = new Date('2027-01-01T00:01:00+09:00').getTime();
          const t2 = new Date('2027-01-01T23:59:00+09:00').getTime();
          const tFeb = new Date('2027-02-01T00:10:00+09:00').getTime();
          A.tick(t0); const dec = A.claim(1, t0);                        /* 2026-12-31 수령(연말 경계) */
          const stDec = A.state(t0);
          const stJanBeforeTick = A.state(t1);                           /* 2027-01-01 00:01 — 새 달 리셋 직후(접속 tick 전) */
          A.tick(t1); const stJan = A.state(t1);
          const c1 = A.claim(1, t1); const stAfter = A.state(t1); const c2 = A.claim(1, t2);
          /* 다음 날(2027-01-02): 2일차 보상 = 일반 상자 → 즉시 개봉(placed false · slot −1) 검증 */
          const t3 = new Date('2027-01-02T09:00:00+09:00').getTime();
          A.tick(t3); const st3 = A.state(t3); const cDay2 = A.claim(2, t3);
          const usedSlots = save.chests.slots.filter(Boolean).length;
          A.tick(tFeb); const feb = A.state(tFeb);
          /* 오늘의 상점 — 날짜 시드 결정적: 같은 상태에서 offers(t1) 와 buy(i, t1) 가 같은 6칸을 봐야 함
           * (buy 가 소유 파츠를 바꾸면 다음 offers 순서가 달라지므로 칸 인덱스는 매기마다 새로 계산) */
          save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = '';
          save.coins = 9000; save.keys = 50;
          const day = S.shop.offers(t1); const offs = day.offers.map(o => ({ kind: o.kind, cur: o.currency, price: o.price, rarity: o.rarity }));
          const idxKey = day.offers.findIndex(o => o.kind === 'part' && o.currency === 'key');
          const keyOffer = day.offers[idxKey] || {};
          save.keys = 0; const buyKno = idxKey >= 0 ? S.shop.buy(idxKey, t1) : null; save.keys = 50;
          const keysBefore = save.keys; const buyK = idxKey >= 0 ? S.shop.buy(idxKey, t1) : null; const keysSpent = keysBefore - (save.keys || 0);
          const day2 = S.shop.offers(t1); const idxN = day2.offers.findIndex(o => o.kind === 'part' && o.currency === 'coin');
          const buyN = idxN >= 0 ? S.shop.buy(idxN, t1) : null;
          return { decOk: !!(dec && dec.ok), decDays: stDec.days, stJanBeforeTickCan: stJanBeforeTick.canClaimToday, janDays: stJan.days, janCan: stJan.canClaimToday,
            c1ok: !!(c1 && c1.ok), c2Can: st3.canClaimToday, c2ok: !!(cDay2 && cDay2.ok), c2Chest: cDay2 ? cDay2.chest : null, c2Direct: !!(cDay2 && cDay2.direct), c2Placed: cDay2 ? cDay2.placed : null, c2Slot: cDay2 ? cDay2.slot : null, c2Opened: !!(cDay2 && cDay2.opened),
            claimedTodayAfter: stAfter.claimedToday, canAfter: stAfter.canClaimToday, dup: c2 && (c2.ok === false), dupReason: c2 && c2.reason, slotsUsed: usedSlots,
            febDays: feb.days, febClaim: feb.canClaimToday, offers: offs, buyN: buyN && { ok: buyN.ok, cur: buyN.currency, price: buyN.price }, buyKno: buyKno && { ok: buyKno.ok, reason: buyKno.reason },
            keyOffer: { price: keyOffer.price, rarity: keyOffer.rarity }, buyK: buyK && { ok: buyK.ok, cur: buyK.currency, price: buyK.price }, keysSpent: keysBefore - (save.keys || 0) }; }""")
        offs = b6['offers']
        has_top_key = any(o['cur'] == 'key' and o['price'] in (15, 35) for o in offs)
        has_n_coin = any(o['cur'] == 'coin' and o['price'] == 500 for o in offs)
        packs = sorted(set(o['price'] for o in offs if o['kind'] == 'shards'))
        ok_b6 = (b6['decOk'] and b6['stJanBeforeTickCan'] is False and b6['janDays'] >= 1 and b6['janCan'] is True
                 and b6['c1ok'] and b6['c2Can'] is True and b6['c2ok'] and b6['c2Chest'] == 'wood' and b6['c2Direct'] and b6['c2Placed'] is False and b6['c2Slot'] == -1
                 and b6['claimedTodayAfter'] is True and b6['canAfter'] is False and b6['dup'] is True and b6['dupReason'] in ('today', 'claimed') and b6['slotsUsed'] == 0
                 and b6['febDays'] == 1 and b6['febClaim'] is True
                 and len(offs) == 6 and has_top_key and has_n_coin and packs == [3500, 6000] and b6['buyN'] and b6['buyN']['ok'] and b6['buyN']['cur'] == 'coin' and b6['buyN']['price'] == 500
                 and b6['buyKno'] and b6['buyKno']['ok'] is False
                 and b6['buyK'] and b6['buyK']['ok'] and b6['buyK']['cur'] == 'key' and b6['keysSpent'] == b6['keyOffer']['price'])
        check('B6 날짜 경계·상점 — 2026-12-31 23:59 수령 후 2027-01-01 00:01 새 달 리셋(tick 전 수령 불가 · tick 후 1일차 · 수령 가능) · 수령 직후 중복 차단(today) · 상자 4칸 미사용 즉시 개봉(placed false · slot −1 · opened) · 2027-02-01 리셋(days 1) | 오늘의 상점 6칸: 상위 파츠 🔑%s/%s 전용 · 일반 파츠 500G 구매 · 조각팩 %s · 열쇠 차감 %s · 열쇠 0개 구매 차단'
              % ('에픽' if b6['keyOffer']['rarity'] == 'e' else '전설', b6['keyOffer']['price'], packs, b6['keysSpent']), ok_b6, b6)

        # ---------- B7 그래픽 헬스(인게임 390) + 320/390 넘침 0 ----------
        ctx3.close()
        errs4 = []
        ctx4, pg4 = mk(br, 390, 844, errs4)
        pg4.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.08); const save = S.save;
          save.settings.diff = null; save.settings.diffAutoOff = false; save.settings.mode = 11;
          save.boss = save.boss || {}; save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; save.unlockedLeague = 0; save.trophy = 0;
          S.start({ view: '3p' }); S.step(0.4); }""")
        g = pg4.evaluate("""() => { const S = window.__SR, G = S.G; S.step(0.4); const inf = S.info(); const cv = document.querySelector('canvas'); const r = cv ? cv.getBoundingClientRect() : null;
          return { calls: inf.calls, tris: inf.tris, geoms: inf.geoms, textures: inf.textures, dpr: G.dpr,
            buf: cv ? [cv.width, cv.height] : null, css: r ? [Math.round(r.width), Math.round(r.height)] : null, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
        eff = (g['buf'][0] / max(1, g['css'][0])) if g['buf'] and g['css'] else 0
        ok_b7 = (g['dpr'] >= 1.0 and g['dpr'] <= 2.25 and 0.99 <= eff <= 2.26 and g['calls'] > 0 and g['tris'] > 1000 and g['doc'][0] <= g['doc'][1] + 1)
        check('B7 그래픽 헬스(390 인게임) — DPR %.2f · 실효 버퍼 배율 %.2f · 드로우콜 %d · 삼각형 %s · 지오메트리 %s · 텍스처 %s · 가로 넘침 %d'
              % (g['dpr'] or 0, eff, g['calls'] or 0, format(g['tris'] or 0, ','), g['geoms'], g['textures'], g['doc'][0] - g['doc'][1]), ok_b7, g)
        pg4.screenshot(path=os.path.join(OUT, 'v12907-ingame-390.png'))
        ctx4.close()

        # 320 넘침 (화면 3탭 + 모달)
        errs5 = []
        ctx5, pg5 = mk(br, 320, 568, errs5)
        ovs = pg5.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); const D = () => [document.documentElement.scrollWidth, document.documentElement.clientWidth];
          const out = {}; out.play = D(); S.ui.showPane('grow'); out.grow = D(); S.ui.showPane('bag'); S.ui.renderBag(); out.bag = D(); S.ui.showPane('play');
          const M = [['setup','openSetup','closeSetup'], ['skills','openSkills','closeSkills'], ['train','openTrain','closeTrain'], ['trophy','openTrophyRoad','closeTrophyRoad'],
            ['tut','openTutGuide','closeTutGuide'], ['odds','openOddsSheet','closeOddsSheet'], ['sg','openShopGuide','closeShopGuide'], ['ki','openKeyInfo','closeKeyInfo'],
            ['ch','openChallengeSheet','closeChallengeSheet'], ['kc','openKeyChest','closeKeyChest'], ['bn','openBenefit','closeBenefit'], ['ev','openEvolveSheet','closeEvolveSheet'],
            ['coll','openCollectionSheet','closeCollectionSheet']];
          for (const [k, op, cl] of M) { try { S.ui[op]((k === 'bn') ? 'attend' : undefined); out[k] = D(); S.ui[cl](); } catch (e) { out[k] = 'err'; } }
          S.ui.showPane('play'); return out; }""")
        ok_320 = all(isinstance(v, list) and v[0] <= v[1] + 1 for v in ovs.values())
        check('B8 320×568 가로 넘침 0 — 화면(play/grow/bag) + 모달 13종: %s' % json.dumps(ovs, ensure_ascii=False), ok_320, ovs)
        pg5.screenshot(path=os.path.join(OUT, 'v12907-320-lobby.png'))
        ctx5.close()

        e_all = ERG(errs) + ERG(errs2) + ERG(errs3) + ERG(errs4) + ERG(errs5)
        check('B9 콘솔/WebGL 오류 0 — 스텝 프로브 · EN 스캔 · 기능 · 인게임 · 320 합계 %d건' % len(e_all), not e_all, e_all[:4])

        # ---------- B10 캡처: 전/후 로비 + 스텝 근접 스트립(전/후) ----------
        ctxa, pga = mk(br, 390, 844, None)
        pga.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); }"); pga.wait_for_timeout(650)
        pga.screenshot(path=os.path.join(OUT, 'v12907-after-lobby-390.png'))
        ctxa.close()
        ctxb, pgb = mk(br, 390, 844, None, url=OLDBASE)
        pgb.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); }"); pgb.wait_for_timeout(650)
        pgb.screenshot(path=os.path.join(OUT, 'v12907-before-lobby-390.png'))
        ctxb.close()

        def strip(url, tag):
            c, g2 = mk(br, 390, 844, None, url=url)
            g2.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.08);
              const save = S.save; save.settings.diff = null; save.settings.diffAutoOff = false; save.settings.mode = 11;
              save.boss = save.boss || {}; save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; save.unlockedLeague = 0; save.trophy = 0;
              S.start({ view: '3p' }); S.step(0.15);
              const rally = { x: 0, y: 14, z: -3.0, vx: 0, vy: 0, vz: 0, px: 0, pz: -2.6, from: 'ai', shots: 3 };
              S.setupRally(rally); S.tick(1/60); S.step(0.35); S.setupRally(rally); S.tick(1/60);
              S.G.guide.on = false; if (S.G.pause) S.G.pause = false; }""")
            shots = []
            for i in range(8):
                g2.evaluate("""(o) => { const S = window.__SR; S.input.move.x = -1; S.input.move.y = 0; for (let k = 0; k < o.n; k++) S.tick(1/60); S.heroCloseup({ d: 2.5, side: 1.2, h: 1.25, ty: 0.95, front: true }); }""", {'n': 22 if i == 0 else 2})
                path = os.path.join(SCR, '%s-s%02d.png' % (tag, i))
                g2.screenshot(path=path); shots.append(path)
            c.close()
            return shots
        sb = strip(OLDBASE, 'before'); sa = strip(BASE, 'after')
        try:
            from PIL import Image
            for tag, files in (('before', sb), ('after', sa)):
                ims = [Image.open(f).crop((45, 150, 345, 780)) for f in files]
                w, h = ims[0].size
                st = Image.new('RGB', (w * len(ims), h))
                for i, im in enumerate(ims):
                    st.paste(im, (i * w, 0))
                st.save(os.path.join(OUT, 'v12907-step-%s-strip.png' % tag))
            have_strip = os.path.exists(os.path.join(OUT, 'v12907-step-before-strip.png')) and os.path.exists(os.path.join(OUT, 'v12907-step-after-strip.png'))
        except Exception:
            have_strip = False
        check('B10 캡처 저장 — v12907-before-lobby-390.png · v12907-after-lobby-390.png · v12907-ingame-390.png · v12907-320-lobby.png · 스텝 근접 스트립(전/후 8프레임)', have_strip)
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
          open(os.path.join(OUT, 'verify-v12907.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(0 if ok == len(res) else 1)
