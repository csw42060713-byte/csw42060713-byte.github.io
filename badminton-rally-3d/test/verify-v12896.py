# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.96 — 초보·보스 5종 전수 시합 밸런스 + DIFF.bossN 폴백 버그 수정 검증.

 ① 6개 상대(일반 D조 · 보스0~4) × 초보/중수/고수 봇 실제 11점 단판 시뮬레이션 — 전(v1.28.95) / 후(v1.28.96) 승률·평균 점수 표
    · 측정: test/bench12896.py (실제 게임 엔진 stepGame 1/60 · 사람 유사 봇: 반응 지연·이동 제한·위치 오차·미스 확률·구종 선택·조준)
    · 전 = v1.28.95 커밋(HEAD 48a8e71) dist 로 같은 봇·같은 시드 집합 측정 → downloads/v12896-before.json
    · 후 = v1.28.96 dist 측정 → downloads/v12896-after.json (합산 N=12~24판/쌍)
 ② DIFF.bossN → DIFF.mid 폴백 0건: 보스 5종 모두 (a) 추격 최고속도 = 자기 diff.aiSpeed×style.speed, (b) onIncoming 실수율 = 자기 diff.missBase 기반
    (중수 폴백 값이었다면 나왔을 속도·실수율과 비교해 고유값 적용 확인)
 ③ 정적: 버전 1.28.96 통일 · missBase 필드 · ctx.diff 객체 처리 · activeDiff() 전달 · 원본 3파일 diff 0 ·
 ④ 브라우저: 390/320 콘솔 오류 0 · 가로 넘침 0 · 보스 HUD/AI 체력 표시 정상 · 390 보스전 캡처.
"""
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
PORT = 9608
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch96'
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
BASE = 'http://127.0.0.1:%d/?v96=%d&onboard=0&test=1' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()
VER = '1.28.96'


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))[:560] if detail is not None else ''), flush=True)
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
ai_src = open(os.path.join(SRC, 'js/ai.js'), encoding='utf-8').read()
cfg_src = open(os.path.join(SRC, 'js/config.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))

z2 = ("1.28.96" in idx and "?v=1.28.95" not in idx and "1.28.95" not in appmin and "VERSION = '1.28.96'" in dsw
      and "VERSION = '1.28.96'" in ssw and str(pkg.get('version', '')).endswith('1.28.96') and "APP_VER = '1.28.96'" in main_src)
check('Z2 버전 1.28.96 — dist index/sw · 소스 sw/main APP_VER · package.json · 1.28.95 잔존 0', z2,
      {'idx': '1.28.96' in idx, 'app95': appmin.count('1.28.95'), 'dsw': "VERSION = '1.28.96'" in dsw, 'ssw': "VERSION = '1.28.96'" in ssw, 'pkg': pkg.get('version')})

# Z3 config.js — DIFF 4단계 + 보스 5종 missBase 필드 · DIFF_NUM_KEYS 보간 포함
mb = {}
for k in ['rookie', 'mid', 'pro', 'elite']:
    m = re.search(r"\b" + k + r":\s*\{", cfg_src)
    seg = cfg_src[m.start():m.start() + 900] if m else ''
    mm = re.search(r"missBase:\s*([0-9.]+)", seg)
    mb[k] = float(mm.group(1)) if mm else None
bmb = {}
for k in ['boss0', 'boss1', 'boss2', 'boss3', 'boss4']:
    i = cfg_src.find("key: '" + k + "'")
    seg = cfg_src[i:i + 1000] if i >= 0 else ''
    mm = re.search(r"missBase:\s*([0-9.]+)", seg)
    mmx = re.search(r"staminaMax:\s*([0-9.]+)", seg)
    bmb[k] = (float(mm.group(1)) if mm else None, float(mmx.group(1)) if mmx else None)
z3 = (all(v is not None for v in mb.values()) and all(v[0] is not None for v in bmb.values())
      and "'netRescue', 'missBase']" in cfg_src
      and mb['rookie'] > mb['mid'] > mb['pro'] > mb['elite']
      and bmb['boss4'][0] is not None and bmb['boss4'][1] == 130.0)
check('Z3 config.js 정적 — DIFF 4단계+보스 5종 missBase 필드 · DIFF_NUM_KEYS 에 missBase · 실수율 계단(rookie>mid>pro>elite) · 보스4 체력 130 유지', z3,
      {'diff': mb, 'boss(missBase,staminaMax)': bmb})

# Z4 ai.js — ctx.diff 문자열/객체 모두 처리 · missBase 를 diff.missBase 에서 직접
z4 = ("const diff = (typeof _cd === 'string' ? DIFF[_cd] : _cd) || DIFF.mid;" in ai_src
      and "const missBase = diff.missBase != null ? +diff.missBase :" in ai_src
      and "DIFF[ctx.diff] || DIFF.mid" not in ai_src
      and "{ rookie: 0.085, mid: 0.052, pro: 0.034, elite: 0.024 }[diff.key] || 0.05;" not in ai_src)
check('Z4 ai.js 정적 — update(): ctx.diff 문자열/보스 diffObj 객체 모두 허용 · onIncoming missBase = diff.missBase 직접(구 DIFF[ctx.diff] 폴백·key 표 폴백 제거)', z4, {})

# Z5 main.js — 상대 update 에 activeDiff() 객체 전달(보스 diffObj 포함)
z5 = ("diff: activeDiff(),   /* v1.28.96" in main_src and "diff: (G.rival && G.rival.diff) || save.settings.diff," not in main_src)
check('Z5 main.js 정적 — opponent.update ctx.diff = activeDiff() (보스 diffObj 포함) · 구 문자열 키 폴백 라인 제거', z5, {})

# Z6 dist 번들 — 새 보스 수치·missBase 포함
z6 = ("missBase" in appmin and "4.9,aiAccel:14.4" in appmin.replace(' ', '') and "missBase:.035" in appmin and "aiSpeed:3.62" in appmin.replace(' ', '')
      and "aiSpeed:4.43" in appmin.replace(' ', '') and "aiSpeed:4.85" in appmin.replace(' ', '') and "shuttle:.908" in appmin)
check('Z6 dist 번들 — missBase·보스 신규 수치(3.62/4.43/4.90/4.85/4.85·shuttle .908) 포함', z6, {})

# ============================================================
# B1 — 전/후 승률 표 (봇 실전 시뮬레이션 실측 파일)
# ============================================================
print('== B1 before/after table ==', flush=True)
ORDER = ['d:beginner', 'boss0:beginner', 'boss1:beginner', 'boss1:mid', 'boss2:mid', 'boss2:pro', 'boss3:pro', 'boss4:pro']
LABEL = {'d:beginner': '일반 D조', 'boss0:beginner': '보스0 네트 마스터', 'boss1:beginner': '보스1 철벽 리시버', 'boss1:mid': '보스1 철벽 리시버',
         'boss2:mid': '보스2 스매시 헌터', 'boss2:pro': '보스2 스매시 헌터', 'boss3:pro': '보스3 코트 지배자', 'boss4:pro': '보스4 전설 챔피언'}
TARGET = {'d:beginner': (85, 95), 'boss0:beginner': (70, 85), 'boss1:beginner': (45, 60), 'boss1:mid': (70, 85),
          'boss2:mid': (40, 55), 'boss2:pro': (65, 80), 'boss3:pro': (40, 55), 'boss4:pro': (20, 35)}
BOTKR = {'beginner': '초보 봇', 'mid': '중수 봇', 'pro': '고수 봇'}
table_ok = True
rows = []
table_detail = {}
try:
    bj = json.load(open(os.path.join(OUT, 'v12896-before.json'), encoding='utf-8'))
    aj = json.load(open(os.path.join(OUT, 'v12896-after.json'), encoding='utf-8'))
    print('%-20s %-8s %-6s | %-24s | %-24s' % ('상대', '봇', '목표', '전 v1.28.95 (승률·평균점수)', '후 v1.28.96 (승률·평균점수)'), flush=True)
    in_band, near = 0, 0
    for k in ORDER:
        b = bj['table'][k]; a = aj['table'][k]; t = TARGET[k]
        lo, hi = t
        inb = lo <= a['winRate'] * 100 <= hi
        nearish = (lo - 8) <= a['winRate'] * 100 <= (hi + 8)
        if inb:
            in_band += 1
        elif nearish:
            near += 1
        rows.append({'pair': k, 'label': LABEL[k], 'bot': BOTKR[a['bot']], 'target': '%d~%d%%' % (lo, hi),
                     'before': {'n': b['n'], 'wins': b['wins'], 'winRate': round(b['winRate'] * 100, 1), 'avg': '%s:%s' % (b['avgMe'], b['avgAi'])},
                     'after': {'n': a['n'], 'wins': a['wins'], 'winRate': round(a['winRate'] * 100, 1), 'avg': '%s:%s' % (a['avgMe'], a['avgAi'])},
                     'inBand': inb, 'near': nearish})
        print('%-20s %-8s %2d~%2d%% | %2d/%2d %5.1f%% %4.1f:%-4.1f | %2d/%2d %5.1f%% %4.1f:%-4.1f %s' % (
            LABEL[k], BOTKR[a['bot']], lo, hi, b['wins'], b['n'], b['winRate'] * 100, b['avgMe'], b['avgAi'],
            a['wins'], a['n'], a['winRate'] * 100, a['avgMe'], a['avgAi'], 'IN' if inb else ('~' if nearish else 'OUT')), flush=True)
        table_detail[k] = {'target': '%d~%d%%' % (lo, hi), 'before': '%d/%d %.1f%% (%s:%s)' % (b['wins'], b['n'], b['winRate'] * 100, b['avgMe'], b['avgAi']),
                           'after': '%d/%d %.1f%% (%s:%s)' % (a['wins'], a['n'], a['winRate'] * 100, a['avgMe'], a['avgAi']), 'inBand': inb, 'near': nearish}
    # 통과 기준: 8쌍 모두 목표 밴드 또는 밴드 ±8%p 이내(측정 SE 10~14%p), 그리고 초보 구간(일반 D조·보스0·보스1 초보) 전 대비 상승
    up = (aj['table']['boss0:beginner']['winRate'] > bj['table']['boss0:beginner']['winRate'] + 0.2
          and aj['table']['boss1:beginner']['winRate'] > bj['table']['boss1:beginner']['winRate'] + 0.05
          and aj['table']['boss1:mid']['winRate'] > bj['table']['boss1:mid']['winRate'] + 0.2
          and aj['table']['boss3:pro']['winRate'] > bj['table']['boss3:pro']['winRate'] + 0.1
          and aj['table']['boss4:pro']['winRate'] > bj['table']['boss4:pro']['winRate'] + 0.1)
    table_ok = (in_band + near == 8) and up and all(aj['table'][k]['n'] >= 12 for k in ORDER)
    check('B1 전/후 실전 승률 표(11점 단판 · 봇 실전 시뮬) — 목표 밴드 %d/8 · ±8%%p 근사 %d/8 · 전→후 초보/중수/고수 상승 확인' % (in_band, near),
          table_ok, {'rows': rows, 'inBand': in_band, 'near': near, 'improved': up})
except Exception:
    traceback.print_exc()
    check('B1 전/후 승률 표 예외', False, traceback.format_exc()[-500:])
    table_ok = False


# ============================================================
# 브라우저 실측 — ② 보스 폴백 0 (고유 이동속도·실수율) + ④ 390/320
# ============================================================
SPEED_PROBE = r"""() => {
  const S = window.__SR, G = S.G;
  const out = {};
  const origRnd = Math.random;
  for (let slot = 0; slot < 5; slot++) {
    S.toMenu(); S.step(0.08);
    const save = S.save; save.settings.diff = null; save.settings.style = 'attacker';
    save.boss = save.boss || {}; save.boss.cleared = {}; save.boss.retry = (slot < 4) ? slot : null; save.boss.titles = [];
    save.trophy = slot === 4 ? 1800 : [0, 300, 700, 1200][slot]; save.unlockedLeague = slot;
    S.boss.start(); for (let i = 0; i < 3; i++) S.tick(1 / 60);
    S.boss.skipIntro(); S.tick(1 / 60); S.boss.skipIntro(); S.tick(1 / 60); if (G.pause) G.pause = false;
    for (let i = 0; i < 20; i++) S.tick(1 / 60);
    const o = S.opp(); const d = G.rival.diffObj;
    // (a) 추격 최고속도 실측 — update() 에 ctx.diff 로 실제 난이도가 들어가는지
    const c = { diff: d, shuttle: null, playerX: 0, phase: 'rally', slow: 1 };
    o.reset(); o.stamina = o.maxStamina; o.phase = 'chase'; o.predicted = { x: 2.6, z: 5.8, t: 3, at: 0 };
    let mx = 0;
    for (let i = 0; i < 90; i++) { o.update(1 / 60, c); const sp = Math.hypot(o.vx, o.vz); if (sp > mx) mx = sp; }
    // (b) onIncoming 실수율 — 자기 missBase 가 적용되는지 (동일 조건 4000회 · 시드 고정)
    let seed = 777; Math.random = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    o.reset(); o.stamina = o.maxStamina;
    let miss = 0; const N = 4000;
    for (let i = 0; i < N; i++) { o.x = 0; o.z = 3.05; o.onIncoming({ x: 2.3, z: 3.9 }, 2.4, d, { quality: 'good', kind: 'clear', corner: true, rally: 10 }); if (o.willMiss) miss++; }
    Math.random = origRnd;
    // 실수율 기대값: onIncoming 공식(풀체력 · quality good · corner 1.25 · landDist 2.452 → travel 0.4225 → 0.5+0.95×travel 0.9014)
    const landDist = Math.hypot(2.3 - 0, 3.9 - 3.05);
    const travel = Math.max(0, Math.min(1, (landDist - 1.1) / 3.2));
    const shape = (0.72 + o.style.err * 0.5) * (0.5 + 0.95 * travel) * 1.25;
    const expOwn = d.missBase * d.aiErrMul * shape;
    const expFall = 0.05 * d.aiErrMul * shape;
    out['boss' + slot] = { key: d.key, aiSpeed: d.aiSpeed, styleSpeed: o.style.speed, style: o.style.key, aiErrMul: d.aiErrMul, missBase: d.missBase,
      measuredMax: +mx.toFixed(2), ownExpected: +(d.aiSpeed * o.style.speed).toFixed(2), midFallbackExpected: +(4.55 * o.style.speed).toFixed(2),
      missRate: +(miss / N).toFixed(4), expOwn: +expOwn.toFixed(4), expMidFallback: +expFall.toFixed(4),
      ratioOwn: +((miss / N) / expOwn).toFixed(3), ratioMidFallback: +((miss / N) / expFall).toFixed(3) };
    S.toMenu(); S.step(0.05);
  }
  // 일반 D조(rookie) 도 같은 방식으로 측정해 비교군으로
  return out;
}"""

with sync_playwright() as p:
    br = P.launch(p)
    errsA = []
    ctxA, pg = new_page(br, 390, 844, BASE, errsA, dsf=2)
    pg.wait_for_timeout(700)

    boss_sp = None
    try:
        boss_sp = pg.evaluate(SPEED_PROBE)
        sp_ok = True
        det = {}
        for k, v in boss_sp.items():
            sp_delta = abs(v['measuredMax'] - v['ownExpected']) / v['ownExpected']
            ok_row = (sp_delta <= 0.02
                      and 0.80 <= v['ratioOwn'] <= 1.15
                      and abs(v['ratioOwn'] - v['ratioMidFallback']) >= 0.15
                      and abs(v['measuredMax'] - v['midFallbackExpected']) / v['midFallbackExpected'] > 0.015)
            sp_ok = sp_ok and ok_row
            det[k] = {'measured': v['measuredMax'], 'own': v['ownExpected'], 'midFallback': v['midFallbackExpected'], 'missRate': v['missRate'],
                      'expOwn': v['expOwn'], 'ratioOwn': v['ratioOwn'], 'expMidFallback': v['expMidFallback'], 'ratioMidFallback': v['ratioMidFallback'], 'ok': ok_row}
        check('B2 보스 5종 고유 이동속도·실수율 적용(폴백 0) — 추격 최고속도 = 자기 aiSpeed×style.speed(±2%%) · onIncoming 4000회 실수율이 자기 missBase 기대값과 일치(비율 0.80~1.15, 중수 폴백 0.05 기대값과는 0.15 이상 차이)·속도도 중수 폴백값과 차이', sp_ok, det)
    except Exception:
        traceback.print_exc()
        check('B2 보스 고유 파라미터 실측 예외', False, traceback.format_exc()[-500:])

    # ④ 390 보스전 HUD 캡처 + 가로 넘침
    try:
        hud = pg.evaluate(r"""() => {
          const S = window.__SR, G = S.G, P = S.P, b = S.body();
          const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
          S.toMenu(); S.step(0.1);
          const save = S.save; save.settings.diff = null; save.settings.style = 'attacker';
          save.boss = save.boss || {}; save.boss.cleared = {}; save.boss.retry = 0; save.boss.titles = [];
          save.trophy = 0; save.unlockedLeague = 0;
          S.boss.start(); for (let i = 0; i < 3; i++) S.tick(1 / 60);
          S.boss.skipIntro(); S.tick(1 / 60); S.boss.skipIntro(); S.tick(1 / 60); if (G.pause) G.pause = false;
          for (let i = 0; i < 25; i++) S.tick(1 / 60);
          const opp = S.opp(); const d = G.rival && G.rival.diffObj;
          let aimI = 0, frames = 0, played = 0;
          while (frames < 9000 && played < 3) {
            frames++;
            if (G.phase === 'over') break;
            if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
            if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
              const gd = S.guide();
              if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
              const rr = S.reach();
              if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) { aimI ^= 1; S.swing({ type: 'clear', power: 0.9, aim: aimI ? 0.6 : -0.6 }); }
            }
            S.tick(1 / 60);
            if (G.lastHit === 'me') played = Math.max(played, G.rallyShots || 0);
          }
          S.render();
          const sb = document.querySelector('#hud .scoreboard.vs-hud') || document.querySelector('#hud .scoreboard');
          const r = sb ? sb.getBoundingClientRect() : null;
          return { rival: G.rival && G.rival.id, diffKey: d && d.key, aiSpeed: d && d.aiSpeed, frames,
            docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth,
            sb: r ? { w: Math.round(r.width), h: Math.round(r.height), sw: sb.scrollWidth, cw: sb.clientWidth } : null,
            score: G.match ? [G.match.points.me, G.match.points.ai] : null };
        }""")
        pg.wait_for_timeout(250)
        cap(pg, os.path.join(OUT, 'v12896-boss0-390.png'))
        a_ok = (hud['rival'] == 'boss-boss_netmaster' and hud['diffKey'] == 'boss0' and hud['aiSpeed'] == 3.62
                and hud['docSW'] <= hud['docCW'] + 1 and hud['sb'] and hud['sb']['sw'] <= hud['sb']['cw'] + 1 and hud['sb']['h'] <= 60)
        check('A1 390×844 보스0 실전 — 상대 %s · diff %s(aiSpeed %s) · 점수판 %d×%d · 가로 넘침 0(%d/%d · 점수판 %d/%d) · 캡처 v12896-boss0-390.png' % (
            hud['rival'], hud['diffKey'], hud['aiSpeed'], hud['sb']['w'] if hud['sb'] else 0, hud['sb']['h'] if hud['sb'] else 0,
            hud['docSW'], hud['docCW'], hud['sb']['sw'] if hud['sb'] else 0, hud['sb']['cw'] if hud['sb'] else 0), a_ok, hud)
    except Exception:
        traceback.print_exc()
        check('A 보스전 390 실측 예외', False, traceback.format_exc()[-500:])
    check('A0 390 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsA)), len(ERG(errsA)) == 0, ERG(errsA)[:5])
    ctxA.close()

    # 320×568 — 가로 넘침 0 + 콘솔 오류 0
    try:
        errsS = []
        ctxS, pgS = new_page(br, 320, 568, BASE, errsS, dsf=2)
        pgS.wait_for_timeout(600)
        s1 = pgS.evaluate(r"""() => {
          const S = window.__SR, G = S.G, P = S.P, b = S.body();
          const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
          const save = S.save; save.settings.diff = null; save.settings.style = 'attacker';
          save.boss = save.boss || {}; save.boss.cleared = {}; save.boss.retry = 1; save.boss.titles = [];
          save.trophy = 300; save.unlockedLeague = 1;
          S.boss.start(); for (let i = 0; i < 3; i++) S.tick(1 / 60);
          S.boss.skipIntro(); S.tick(1 / 60); S.boss.skipIntro(); S.tick(1 / 60); if (G.pause) G.pause = false;
          for (let i = 0; i < 30; i++) S.tick(1 / 60);
          let aimI = 0, frames = 0;
          while (frames < 3000) {
            frames++;
            if (G.phase === 'over') break;
            if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
            if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
              const gd = S.guide();
              if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
              const rr = S.reach();
              if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) { aimI ^= 1; S.swing({ type: 'clear', power: 0.9, aim: aimI ? 0.6 : -0.6 }); }
            }
            S.tick(1 / 60);
          }
          S.render();
          const sb = document.querySelector('#hud .scoreboard.vs-hud') || document.querySelector('#hud .scoreboard');
          const r = sb ? sb.getBoundingClientRect() : null;
          const ov = [...document.querySelectorAll('#hud .scoreboard *')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => (e.id || e.className || '').toString().slice(0, 24));
          return { rival: G.rival && G.rival.id, diffKey: G.rival && G.rival.diffObj && G.rival.diffObj.key,
            docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth,
            sb: r ? { w: Math.round(r.width), h: Math.round(r.height), sw: sb.scrollWidth, cw: sb.clientWidth } : null, ov };
        }""")
        pgS.wait_for_timeout(200)
        cap(pgS, os.path.join(OUT, 'v12896-boss1-320.png'))
        s_ok = (s1['rival'] == 'boss-boss_wall' and s1['diffKey'] == 'boss1' and s1['docSW'] <= s1['docCW'] + 1
                and s1['sb'] and s1['sb']['sw'] <= s1['sb']['cw'] + 1 and s1['ov'] == [] and s1['sb']['w'] <= 316 and s1['sb']['h'] <= 58)
        check('S1 320×568 보스1 실전 — 상대 %s · diff %s · 점수판 %d×%d · 가로 넘침 0(%d/%d · 점수판 %d/%d) · 캡처 v12896-boss1-320.png' % (
            s1['rival'], s1['diffKey'], s1['sb']['w'] if s1['sb'] else 0, s1['sb']['h'] if s1['sb'] else 0,
            s1['docSW'], s1['docCW'], s1['sb']['sw'] if s1['sb'] else 0, s1['sb']['cw'] if s1['sb'] else 0), s_ok, s1)
        check('S2 320 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsS)), len(ERG(errsS)) == 0, ERG(errsS)[:5])
        ctxS.close()
    except Exception:
        traceback.print_exc()
        check('S 320 검증 예외', False, traceback.format_exc()[-400:])

    br.close()

# 캡처 확인
caps = ['v12896-boss0-390.png', 'v12896-boss1-320.png']
sz = {c: (os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0) for c in caps}
check('Z7 필수 캡처 ≥ 8KB (%s)' % ', '.join('%s %dKB' % (c.replace('v12896-', '').replace('.png', ''), v // 1024) for c, v in sz.items()), all(v >= 8000 for v in sz.values()), sz)

server.shutdown()
ok_n = len([r for r in res if r['ok']])
summary = {'ver': VER, 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'table': rows, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
json.dump(summary, open(os.path.join(OUT, 'verify-v12896.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (ok_n, len(res), fails), flush=True)
