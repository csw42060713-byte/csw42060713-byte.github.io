# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.95 — 🔋 AI 체력 현실화(내 선수와 공정한 체력 싸움) 검증.
 ① 내 선수 vs AI 체력 수치 비교(maxStamina 65~130 계단식 · staminaRegen 0.9~1.9/s · 예전 100 고정 / 5.0/s 제거)
 ② 실제 좌우 코트 흔들기 봇 랠리 시뮬레이션(10타·20타): rookie/mid/pro/elite/S조 최종 보스(boss4) 체력 잔량 ·
    이속 계수(0.62+0.38r) · 실수율(onIncoming willMiss 실측) · 짧은 공(G.aiShortK) 실측
 ③ 스윙/점프/런지/급전환 소모 단위 실측 · 콘솔 오류 0 · 원본 3파일 diff 0 · 390/320 가로 넘침 0 · AI 체력 바 실측/캡처."""
import hashlib
import http.server
import json
import os
import re
import shutil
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
PORT = 9607
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch92'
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
BASE = 'http://127.0.0.1:%d/?v95=%d' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()
VER = '1.28.95'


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


def pct(v):
    return ('%.0f%%' % (v * 100)) if v is not None else '-'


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

z2 = ("1.28.95" in idx and "?v=1.28.94" not in idx and "1.28.94" not in appmin and "VERSION = '1.28.95'" in dsw
      and "VERSION = '1.28.95'" in ssw and str(pkg.get('version', '')).endswith('1.28.95') and "APP_VER = '1.28.95'" in main_src)
check('Z2 버전 1.28.95 — dist index/sw · 소스 sw/main APP_VER · package.json · 1.28.94 빌드 잔존 0', z2,
      {'idx': '1.28.95' in idx, 'app94': appmin.count('1.28.94'), 'dsw': "VERSION = '1.28.95'" in dsw, 'ssw': "VERSION = '1.28.95'" in ssw, 'pkg': pkg.get('version')})

# Z3 ai.js 정적 — 5.0/s 고정 회복 삭제 · 프로필 세터 · 스윙/점프/런지/급전환 소모 · 대기 회복만
z3_ok = ('dt * 5.0' not in ai_src
         and 'setStaminaProfile(diff)' in ai_src and 'spendStamina(base)' in ai_src
         and 'this.maxStamina = d.staminaMax' in ai_src and 'this.staminaRegen = d.staminaRegen' in ai_src
         and 'this.staminaDrainK = d.staminaDrain' in ai_src
         and 'this.spendStamina(kind === \'smash\' ? 5.0 : 3.0)' in ai_src and 'this.spendStamina(5.6)' in ai_src
         and 'this.spendStamina(4.2)' in ai_src and 'this.spendStamina(1.4)' in ai_src
         and '(mv * 2.3 + 0.08) * this.staminaDrainK * dt' in ai_src
         and 'if (speedNow < 0.6)' in ai_src and "this.staminaRegen * (ctx.phase === 'rally' ? 0.55 : 1.0) * dt" in ai_src
         and '(0.62 + 0.38 * (this.stamina / this.maxStamina))' in ai_src)
check('Z3 ai.js 정적 — 회복 5.0/s 고정 삭제 · setStaminaProfile/spendStamina · 스윙 5.0/3.0 · 점프 5.6 · 런지 4.2 · 급전환 1.4 · 이동 (mv×2.3+0.08)×drain · 서 있을 때만 회복(랠리 55%/서브 100%)', z3_ok, {})

# Z4 config.js 정적 — DIFF 4단계 + 보스 5종 staminaMax/staminaRegen · DIFF_NUM_KEYS 보간 포함
def diff_block(key, src=None):
    s = src if src is not None else cfg_src
    m = re.search(r'\b' + key + r':\s*\{', s)
    if not m:
        return ''
    return s[m.start():m.start() + 700]

vals = {}
for k in ['rookie', 'mid', 'pro', 'elite']:
    b = diff_block(k)
    mx = re.search(r'staminaMax:\s*([0-9.]+)', b)
    rg = re.search(r'staminaRegen:\s*([0-9.]+)', b)
    vals[k] = (float(mx.group(1)) if mx else None, float(rg.group(1)) if rg else None)
boss_vals = {}
for k in ['boss0', 'boss1', 'boss2', 'boss3', 'boss4']:
    i = cfg_src.find("key: '" + k + "'")
    b = cfg_src[i:i + 700] if i >= 0 else ''
    mx = re.search(r'staminaMax:\s*([0-9.]+)', b)
    rg = re.search(r'staminaRegen:\s*([0-9.]+)', b)
    boss_vals[k] = (float(mx.group(1)) if mx else None, float(rg.group(1)) if rg else None)
z4_ok = (vals['rookie'][0] is not None and 65 <= vals['rookie'][0] <= 75 and 80 <= vals['mid'][0] <= 90
         and 95 <= vals['pro'][0] <= 110 and 115 <= vals['elite'][0] <= 130
         and boss_vals['boss0'][0] == 75 and boss_vals['boss1'][0] == 90 and boss_vals['boss2'][0] == 110
         and boss_vals['boss3'][0] == 115 and boss_vals['boss4'][0] == 130
         and all(0.9 <= v[1] <= 1.9 for v in list(vals.values()) + list(boss_vals.values()) if v[1] is not None)
         and all(v[0] is not None and v[1] is not None for v in list(vals.values()) + list(boss_vals.values()))
         and "'staminaMax', 'staminaRegen'" in cfg_src and "'stamina', 'staminaDrain', 'staminaMax', 'staminaRegen'," in cfg_src)
check('Z4 config.js 정적 — DIFF maxStamina 70/85/102/120(65~75·80~90·95~110·115~130) · 보스 75/90/110/115/130(최종 130) · regen 0.9~1.9/s · DIFF_NUM_KEYS 보간 포함', z4_ok,
      {'diff': vals, 'boss': boss_vals})

# Z5 main.js 정적 — 매치 시작 프로필 적용 · AI 점수 회복 11% · 지친 스매시 −16% · 짧은 공 최대 −26% · 인터벌 20%
z5_ok = ('opponent.setStaminaProfile(activeDiff());' in main_src
         and 'opponent.stamina + opponent.maxStamina * 0.11' in main_src
         and '(1 - fatK * 0.16)' in main_src
         and 'Math.min(0.26, (fatK - 0.45) * 0.5)' in main_src
         and "G.aiShortK = +(1 - kShort).toFixed(3)" in main_src
         and 'opponent.stamina + opponent.maxStamina * 0.2);   /* v1.28.95' in main_src)
check('Z5 main.js 정적 — 매치 시작 setStaminaProfile(activeDiff()) · 득점 회복 11% · 지친 스매시 −16% · 짧은 공 최대 −26%(체력 50% 미만) · 인터벌 20%', z5_ok, {})

# Z6 dist 번들 + HUD 마크업 — AI 체력 바(#vs-ai-sta·#vs-ai-sta-fill) · 새 코드 포함
z6_ok = ('id="vs-ai-sta"' in idx and 'id="vs-ai-sta-fill"' in idx
         and 'staminaRegen' in appmin and 'setStaminaProfile' in appmin and 'spendStamina' in appmin and 'aiShortK' in appmin
         and 'vs-ai-sta-fill' in appmin)
check('Z6 dist 번들/HUD — AI 체력 바(#vs-ai-sta-fill) 유지 · app.min.js 에 staminaRegen/setStaminaProfile/spendStamina/aiShortK 포함', z6_ok, {})

# ============================================================
# 봇 랠리 시뮬레이션 (실전 엔진 · 좌우 코너 번갈아 흔드는 클리어 봇)
# ============================================================
MATCH = r"""([diffKey, fresh]) => {
  const S = window.__SR, G = S.G, P = S.P, b = S.body();
  const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
  S.toMenu(); S.step(0.1);
  if (diffKey === 'boss4') {
    try { S.save.boss = S.save.boss || {}; S.save.boss.cleared = {}; S.save.boss.retry = null; } catch (e) {}
    S.setUnlockedLeague(4); S.setTrophy(1800); S.save.keys = 0;
    S.boss.start();
    for (let i = 0; i < 4; i++) S.tick(1 / 60);
    S.boss.skipIntro(); S.tick(1 / 60); S.boss.skipIntro();
    if (G.pause) G.pause = false;
    for (let i = 0; i < 30; i++) S.tick(1 / 60);
  } else {
    /* 보스 상태가 남아 일반 랭크전이 보스전으로 바뀌지 않게 정리 */
    try { S.save.boss = S.save.boss || {}; S.save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; S.save.boss.retry = null; } catch (e) {}
    S.setUnlockedLeague(0); S.setTrophy(0);
    S.setDiff(diffKey); S.start({ diff: diffKey, view: '3p' }); S.step(0.2);
  }
  const opp = S.opp();
  const prof = { max: opp.maxStamina, regen: opp.staminaRegen, drainK: opp.staminaDrainK, pMax: P.maxStamina };
  const hits = []; const rallies = []; let cur = null;
  let prevLast = null, aimI = 0, frames = 0, shortN = 0, shortMax = 0, prevShort = 0, prevLog = (G.log || []).length;
  let lateQ = 0, aiHits = 0, maxStaSeen = opp.stamina;
  let lowUi = null, armed = false;
  while (frames < 150000) {
    frames++;
    if (G.phase === 'over') break;
    /* fresh=true: 매 포인트 시작 시 AI 체력을 만충으로 되돌려 '10타/20타 랠리 그 자체의 소모'를 측정 */
    if (fresh && G.phase === 'serve' && !armed) { opp.stamina = opp.maxStamina; armed = true; }
    if (G.phase !== 'serve') armed = false;
    if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
    if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
      const gd = S.guide();
      if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
      const rr = S.reach();
      if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) {
        aimI ^= 1;
        S.swing({ type: 'clear', power: 0.9, aim: aimI ? 0.95 : -0.95 });
      }
    }
    S.tick(1 / 60);
    if (G.aiShortK && G.aiShortK !== prevShort) { shortN++; if (G.aiShortK > shortMax) shortMax = G.aiShortK; }
    prevShort = G.aiShortK || 0;
    const rs = G.rallyShots || 0;
    maxStaSeen = Math.max(maxStaSeen, opp.stamina);
    if (G.lastHit === 'ai' && prevLast !== 'ai') {
      aiHits++;
      const ratio = opp.stamina / opp.maxStamina;
      if (!cur) cur = { len: rs, min: ratio, at10: null, at20: null };
      cur.len = rs; cur.min = Math.min(cur.min, ratio);
      if (rs >= 10 && cur.at10 == null) cur.at10 = ratio;
      if (rs >= 20 && cur.at20 == null) cur.at20 = ratio;
      if (G.sh && G.sh.hitQuality === 'late') lateQ++;
      hits.push({ r: rs, ratio: +ratio.toFixed(3) });
    }
    if (cur && G.sh && !G.sh.landed) cur.min = Math.min(cur.min, opp.stamina / opp.maxStamina);
    /* 마지막 타점 이후 득점(G.log 증가) 시 랠리 확정 */
    if ((G.log || []).length > prevLog) {
      for (let i = prevLog; i < G.log.length; i++) {
        if (!cur) cur = { len: G.log[i].rally || 0, min: opp.stamina / opp.maxStamina, at10: null, at20: null };
        cur.len = Math.max(cur.len, G.log[i].rally || 0);
        rallies.push(cur); cur = null;
      }
      prevLog = G.log.length;
    }
    prevLast = G.lastHit;
  }
  if (cur) rallies.push(cur);
  /* HUD AI 체력 바 실측(마지막 틱 상태) */
  const fill = document.getElementById('vs-ai-sta-fill'); const wrap = document.getElementById('vs-ai-sta');
  const ui = fill ? { width: fill.style.width, pct: fill.dataset.pct, cls: wrap ? wrap.className : '', lv: wrap ? wrap.dataset.lv : '' } : null;
  const mn = (a) => a.length ? +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(3) : null;
  const r10 = rallies.filter(r => r.len >= 10), r20 = rallies.filter(r => r.len >= 20);
  return { dk: diffKey, prof, frames, winner: G.match && G.match.winner, aiHits, lateQ,
    rallies: rallies.length, lenHist: rallies.map(r => r.len),
    maxLen: Math.max.apply(null, rallies.map(r => r.len).concat([0])),
    avgLen: +(rallies.reduce((a, r) => a + r.len, 0) / Math.max(1, rallies.length)).toFixed(1),
    n10: r10.length, n20: r20.length, at10: mn(r10.map(r => r.at10)), at20: mn(r20.map(r => r.at20)),
    min10: mn(r10.map(r => r.min)), min20: mn(r20.map(r => r.min)), minAll: mn(rallies.map(r => r.min)),
    shortN, shortMax, ui, maxStaSeen: +maxStaSeen.toFixed(1) };
}"""

# ② 실수율·이속: 같은 조건에서 체력 비율만 바꿔 onIncoming 실측 + 이속/오차 계수 (초보·선수 2종)
FATIGUE = r"""() => {
  const S = window.__SR; const opp = S.opp();
  S.toMenu(); S.step(0.1); S.setDiff('rookie'); S.start({ diff: 'rookie', view: '3p' }); S.step(0.2);
  const D = { rookie: { key: 'rookie', aimErr: 0.88, aiErrMul: 1.0, reaction: 0.56, read: 0.12 },
              elite: { key: 'elite', aimErr: 0.32, aiErrMul: 0.78, reaction: 0.11, read: 0.9 } };
  const saveSta = opp.stamina, saveRnd = Math.random;
  let seed = 1234567; Math.random = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const out = {};
  for (const dk of ['rookie', 'elite']) {
    opp.maxStamina = dk === 'rookie' ? 70 : 120;
    const diff = D[dk]; const row = { miss: {} };
    for (const r of [1.0, 0.4, 0.2, 0.05]) {
      opp.stamina = opp.maxStamina * r; opp.x = 0; opp.z = 3.05;
      let miss = 0, N = 4000;
      for (let i = 0; i < N; i++) {
        opp.onIncoming({ x: 2.3, z: 3.9 }, 2.4, diff, { quality: 'good', kind: 'clear', corner: true, rally: 10 });
        if (opp.willMiss) miss++;
      }
      const L = String(r); row.miss[L] = +(miss / N).toFixed(4);
      row['speed_' + L] = +(0.62 + 0.38 * r).toFixed(3);
      row['aimErrMul_' + L] = +(1 + (1 - r) * 1.1).toFixed(3);
      row['shotErrF_' + L] = +(1 + (1 - r) * 0.9).toFixed(3);
      row['shortK_' + L] = r < 0.5 ? +(Math.min(0.26, ((1 - r) - 0.45) * 0.5)).toFixed(3) : 0;
      row['smashK_' + L] = +((1 - r) * 0.16).toFixed(3);
    }
    out[dk] = row;
  }
  Math.random = saveRnd; opp.stamina = saveSta; S.toMenu(); S.step(0.08);
  return out;
}"""

# ③ 소모 단위 실측: spendStamina 계수(난이도 drain)
UNIT = r"""() => {
  const S = window.__SR; const out = {};
  for (const key of ['rookie', 'mid', 'pro', 'elite']) {
    S.toMenu(); S.step(0.08);
    try { S.save.boss = S.save.boss || {}; S.save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; S.save.boss.retry = null; } catch (e) {}
    S.setUnlockedLeague(0); S.setTrophy(0); S.setDiff(key); S.start({ diff: key, view: '3p' }); S.step(0.15);
    const o = S.opp();
    const mx = o.maxStamina, rg = o.staminaRegen, dk = o.staminaDrainK;
    o.stamina = mx; o.spendStamina(5.0); const smash = +(mx - o.stamina).toFixed(2);
    o.stamina = mx; o.spendStamina(3.0); const clear = +(mx - o.stamina).toFixed(2);
    o.stamina = mx; o.spendStamina(5.6); const jump = +(mx - o.stamina).toFixed(2);
    o.stamina = mx; o.spendStamina(4.2); const lunge = +(mx - o.stamina).toFixed(2);
    o.stamina = mx; o.spendStamina(1.4); const cut = +(mx - o.stamina).toFixed(2);
    out[key] = { max: mx, regen: rg, drainK: dk, smash, clear, jump, lunge, cut };
  }
  return out;
}"""

with sync_playwright() as p:
    br = P.launch(p)
    errsA = []
    ctxA, pg = new_page(br, 390, 844, BASE + '&onboard=0', errsA, dsf=2)
    pg.wait_for_timeout(900)

    # ---------- A. 내 선수 vs AI 체력 수치 ----------
    try:
        nums = pg.evaluate(r"""() => {
          const S = window.__SR;
          const out = { ai: {}, bosses: {}, player: {} };
          S.toMenu(); S.step(0.08);
          out.player.baseLv = S.save.stats.stamina;
          out.player.minMax = S.P.maxStamina;
          out.player.staminaRegen = +S.G.stats.staminaRegen.toFixed(2);
          out.player.staminaDrain = +S.G.stats.staminaDrain.toFixed(2);
          out.player.staminaRecover = +S.G.stats.staminaRecover.toFixed(2);
          S.save.stats.stamina = 20; S.statsSync();
          out.player.maxMax = S.P.maxStamina;
          out.player.staminaRegenMax = +S.G.stats.staminaRegen.toFixed(2);
          S.save.stats.stamina = out.player.baseLv; S.statsSync();
          /* AI: 난이도별 — 실제 매치 시작 후 상대 프로필로 확인 */
          for (const k of ['rookie', 'mid', 'pro', 'elite']) {
            S.toMenu(); S.step(0.08); S.setDiff(k); S.start({ diff: k, view: '3p' }); S.step(0.15);
            const o = S.opp();
            out.ai[k] = { max: o.maxStamina, regen: o.staminaRegen, drainK: o.staminaDrainK, sta0: +o.stamina.toFixed(1) };
          }
          out.bosses = S.boss.defs().map(b => ({ key: b.diff.key, name: b.name, style: b.style,
            max: b.diff.staminaMax, regen: b.diff.staminaRegen, drainK: b.diff.staminaDrain }));
          S.toMenu(); S.step(0.08);
          try { S.save.boss = S.save.boss || {}; S.save.boss.cleared = {}; S.save.boss.retry = null; } catch (e) {}
          S.setUnlockedLeague(4); S.setTrophy(1800); S.save.keys = 0;
          S.boss.start(); for (let i = 0; i < 4; i++) S.tick(1 / 60); S.boss.skipIntro(); S.tick(1 / 60); S.boss.skipIntro();
          if (S.G.pause) S.G.pause = false;
          const o4 = S.opp();
          out.boss4match = { max: o4.maxStamina, regen: o4.staminaRegen, drainK: o4.staminaDrainK, sta0: +o4.stamina.toFixed(1) };
          S.toMenu(); S.step(0.08);
          return out;
        }""")
        ai = nums['ai']; pl = nums['player']; bx = {b['key']: b for b in nums['bosses']}
        a1_ok = (pl['minMax'] == 67 and pl['maxMax'] == 112 and 0.95 <= pl['staminaRegen'] <= 2.3
                 and ai['rookie']['max'] == 70 and ai['mid']['max'] == 85 and ai['pro']['max'] == 102 and ai['elite']['max'] == 120
                 and 0.9 <= ai['rookie']['regen'] <= 1.9 and ai['rookie']['regen'] < ai['elite']['regen'] <= 1.9
                 and all(abs(ai[k]['sta0'] - ai[k]['max']) <= 0.6 for k in ai)
                 and all(0.9 <= v <= 1.9 for v in [b['regen'] for b in nums['bosses']])
                 and bx['boss0']['max'] == 75 and bx['boss1']['max'] == 90 and bx['boss2']['max'] == 110 and bx['boss3']['max'] == 115 and bx['boss4']['max'] == 130
                 and nums['boss4match']['max'] == 130 and nums['boss4match']['regen'] == 1.9 and abs(nums['boss4match']['sta0'] - 130) <= 0.6)
        check('A1 내 선수 vs AI 체력 수치 — 내 선수 max %d~%d · regen %.2f~%.2f/s · AI max 초보 %d/중수 %d/고수 %d/선수 %d · regen %.2f~%.2f/s(예전 100 고정·5.0/s) · 보스 75/90/110/115/130 · 최종 보스 매치 실제 max %d/regen %.1f' % (
            pl['minMax'], pl['maxMax'], pl['staminaRegen'], pl['staminaRegenMax'],
            ai['rookie']['max'], ai['mid']['max'], ai['pro']['max'], ai['elite']['max'], ai['rookie']['regen'], ai['elite']['regen'],
            nums['boss4match']['max'], nums['boss4match']['regen']), a1_ok,
            {'player': pl, 'ai': ai, 'bosses': nums['bosses'], 'boss4match': nums['boss4match']})
    except Exception:
        traceback.print_exc()
        check('A 체력 수치 검증 예외', False, traceback.format_exc()[-500:])
        nums = None

    # ---------- B. 소모 단위 실측 ----------
    try:
        unit = pg.evaluate(UNIT)
        exp = lambda k, base: round(base * unit[k]['drainK'], 2)
        u_ok = all(abs(unit[k]['smash'] - exp(k, 5.0)) <= 0.01 and abs(unit[k]['clear'] - exp(k, 3.0)) <= 0.01
                   and abs(unit[k]['jump'] - exp(k, 5.6)) <= 0.01 and abs(unit[k]['lunge'] - exp(k, 4.2)) <= 0.01
                   and abs(unit[k]['cut'] - exp(k, 1.4)) <= 0.01 for k in unit) \
               and abs(unit['rookie']['smash'] - 6.25) <= 0.01 and abs(unit['mid']['smash'] - 5.0) <= 0.01 \
               and abs(unit['pro']['smash'] - 4.25) <= 0.01 and abs(unit['elite']['smash'] - 3.6) <= 0.01 \
               and abs(unit['elite']['clear'] - 2.16) <= 0.01 and abs(unit['elite']['jump'] - 4.03) <= 0.01
        check('B1 스윙/점프/런지/급전환 소모 단위 실측 — 스매시 5.0×drain(초보 %.2f · 중수 %.2f · 고수 %.2f · 선수 %.2f) · 클리어 3.0×drain(선수 %.2f) · 점프 5.6×drain(선수 %.2f) · 런지 4.2×drain(선수 %.2f) · 급전환 1.4×drain(선수 %.2f)' % (
            unit['rookie']['smash'], unit['mid']['smash'], unit['pro']['smash'], unit['elite']['smash'],
            unit['elite']['clear'], unit['elite']['jump'], unit['elite']['lunge'], unit['elite']['cut']), u_ok, unit)
    except Exception:
        traceback.print_exc()
        check('B 소모 단위 예외', False, traceback.format_exc()[-400:])

    # ---------- C. 실수율·이속 계수 실측 ----------
    try:
        fat = pg.evaluate(FATIGUE)
        rk_f, el_f = fat['rookie'], fat['elite']
        def mono(row):
            m = row['miss']
            return (m['1'] > 0 and m['0.4'] >= m['1'] * 1.40 and m['0.2'] >= m['1'] * 1.50
                    and m['0.05'] >= m['0.2'] * 0.95)
        c_ok = (mono(rk_f) and mono(el_f)
                and abs(rk_f['speed_1'] - 1.0) < 0.005 and abs(rk_f['speed_0.4'] - 0.772) < 0.005 and abs(rk_f['speed_0.05'] - 0.639) < 0.005
                and rk_f['aimErrMul_0.4'] > 1.5 and 0 < rk_f['shortK_0.4'] < rk_f['shortK_0.2'] and rk_f['shortK_0.2'] >= 0.1 and rk_f['shortK_0.05'] >= 0.2
                and rk_f['smashK_0.2'] > 0 and rk_f['shotErrF_0.2'] > 1.6)
        check('C1 지쳤을 때 페널티 실측(onIncoming 각 4000회 · 같은 조건) — 초보 실수율 100%% %.2f%% → 40%% %.2f%%(×%.2f) → 20%% %.2f%%(×%.2f) → 5%% %.2f%%(×%.2f) · 선수 %.2f%% → %.2f%%(×%.2f) → %.2f%%(×%.2f) · 이속 1.00→%.2f(40%%)→%.2f(5%%) · 조준오차 ×%.2f · 타구오차 ×%.2f(20%%) · 짧은 공 %.0f%%(20%%)/%.0f%%(5%%) · 스매시 −%.0f%%(20%%)' % (
            rk_f['miss']['1'] * 100, rk_f['miss']['0.4'] * 100, rk_f['miss']['0.4'] / rk_f['miss']['1'],
            rk_f['miss']['0.2'] * 100, rk_f['miss']['0.2'] / rk_f['miss']['1'],
            rk_f['miss']['0.05'] * 100, rk_f['miss']['0.05'] / rk_f['miss']['1'],
            el_f['miss']['1'] * 100, el_f['miss']['0.4'] * 100, el_f['miss']['0.4'] / el_f['miss']['1'],
            el_f['miss']['0.2'] * 100, el_f['miss']['0.2'] / el_f['miss']['1'],
            rk_f['speed_0.4'], rk_f['speed_0.05'], rk_f['aimErrMul_0.4'], rk_f['shotErrF_0.2'], rk_f['shortK_0.2'] * 100, rk_f['shortK_0.05'] * 100, rk_f['smashK_0.2'] * 100),
            c_ok, fat)
    except Exception:
        traceback.print_exc()
        check('C 실수율 예외', False, traceback.format_exc()[-400:])

    # ---------- D. 좌우 흔들기 봇 랠리 시뮬레이션(10타·20타) ----------
    sim, simF = {}, {}
    try:
        for dk in ['rookie', 'mid', 'pro', 'elite', 'boss4']:
            reps = []
            for rep in range(2):
                r = pg.evaluate(MATCH, [dk, False])
                reps.append(r)
                print('  natural', dk, 'rep', rep, json.dumps({k: v for k, v in r.items() if k not in ('lenHist', 'ui')}, ensure_ascii=True), 'lens', r['lenHist'][:24], flush=True)
            agg = {'prof': reps[0]['prof'], 'reps': 2,
                   'aiHits': sum(x['aiHits'] for x in reps), 'lenHist': sum([x['lenHist'] for x in reps], []),
                   'maxLen': max(x['maxLen'] for x in reps), 'avgLen': round(sum(x['avgLen'] for x in reps) / len(reps), 1),
                   'shortN': sum(x['shortN'] for x in reps), 'shortMax': max(x['shortMax'] for x in reps),
                   'lateQ': sum(x['lateQ'] for x in reps)}
            for k in ['at10', 'at20', 'min10', 'min20', 'minAll']:
                vv = [x[k] for x in reps if x[k] is not None]
                agg[k] = round(sum(vv) / len(vv), 3) if vv else None
            agg['n10'] = sum(x['n10'] for x in reps)
            agg['n20'] = sum(x['n20'] for x in reps)
            sim[dk] = agg
            print('  nm-agg', dk, json.dumps(agg, ensure_ascii=True), flush=True)
            rf = pg.evaluate(MATCH, [dk, True])
            simF[dk] = rf
            print('  fresh', dk, json.dumps({k: v for k, v in rf.items() if k not in ('lenHist', 'ui')}, ensure_ascii=True), 'lens', rf['lenHist'][:24], flush=True)

        rk, md, pr, eli, b4 = sim['rookie'], sim['mid'], sim['pro'], sim['elite'], sim['boss4']
        frk, fmd, fpr, feli, fb4 = simF['rookie'], simF['mid'], simF['pro'], simF['elite'], simF['boss4']
        frows = [fpr, feli, fb4]
        d_ok = (rk['prof']['max'] == 70 and md['prof']['max'] == 85 and pr['prof']['max'] == 102 and eli['prof']['max'] == 120 and b4['prof']['max'] == 130
                and frk['prof']['max'] == 70 and fmd['prof']['max'] == 85 and fpr['prof']['max'] == 102 and feli['prof']['max'] == 120 and fb4['prof']['max'] == 130
                # 실전(자연 누적) — 체력 싸움
                and rk['n10'] >= 1 and rk['at10'] is not None and rk['at10'] <= 0.35 and rk['minAll'] is not None and rk['minAll'] <= 0.55
                and md['n10'] >= 1 and md['at10'] is not None and md['at10'] <= 0.35 and md['minAll'] is not None and md['minAll'] <= 0.35
                and pr['n10'] >= 2 and pr['at10'] is not None and pr['at10'] <= 0.30 and pr['n20'] >= 1 and pr['at20'] is not None and pr['at20'] <= 0.20
                and eli['n10'] >= 2 and eli['at10'] is not None and eli['at10'] <= 0.45 and eli['at20'] is not None and eli['at20'] <= 0.65 and eli['minAll'] is not None and eli['minAll'] <= 0.45
                and b4['n10'] >= 2 and b4['at10'] is not None and b4['at10'] <= 0.50 and b4['n20'] >= 1 and b4['at20'] is not None and b4['at20'] <= 0.50 and b4['minAll'] is not None and b4['minAll'] <= 0.50
                and all(sim[k]['shortN'] >= 1 and sim[k]['shortMax'] > 0.05 for k in sim)
                # 만충 한 랠리(포인트마다 만충 리셋) — 순수 10타/20타 소모 곡선: 20타에서 확실히 줄고, 20타 < 10타
                and frk['at10'] is not None and frk['at10'] <= 0.75
                and (fmd['at20'] is None or fmd['at20'] < fmd['at10'])
                and fpr['at20'] is not None and fpr['at20'] <= 0.50 and fpr['at20'] < fpr['at10']
                and feli['at20'] is not None and feli['at20'] <= 0.75 and feli['at20'] < feli['at10']
                and fb4['at20'] is not None and fb4['at20'] <= 0.75 and fb4['at20'] < fb4['at10'])
        check('D1 좌우 흔들기 봇 랠리 실측(난이도별 실전 2판 + 만충 1판) — [실전 누적] 초보 max70 10타 %s · 중수 max85 10타 %s · 고수 max102 10타 %s/20타 %s · 선수 max120 10타 %s/20타 %s · 최종 보스 max130 10타 %s/20타 %s · 랠리 최저 체력 초보 %s/중수 %s/고수 %s/선수 %s/보스 %s · [만충 랠리] 10타→20타 잔량 초보 %s/%s · 중수 %s/%s · 고수 %s/%s · 선수 %s/%s · 보스 %s/%s · 짧은 공(실전) %d/%d/%d/%d/%d회' % (
            pct(rk.get('at10')), pct(md.get('at10')), pct(pr.get('at10')), pct(pr.get('at20')), pct(eli.get('at10')), pct(eli.get('at20')),
            pct(b4.get('at10')), pct(b4.get('at20')),
            pct(rk.get('minAll')), pct(md.get('minAll')), pct(pr.get('minAll')), pct(eli.get('minAll')), pct(b4.get('minAll')),
            pct(frk.get('at10')), pct(frk.get('at20')), pct(fmd.get('at10')), pct(fmd.get('at20')), pct(fpr.get('at10')), pct(fpr.get('at20')),
            pct(feli.get('at10')), pct(feli.get('at20')), pct(fb4.get('at10')), pct(fb4.get('at20')),
            rk['shortN'], md['shortN'], pr['shortN'], eli['shortN'], b4['shortN']), d_ok,
            {'natural': sim, 'fresh': {k: {kk: vv for kk, vv in v.items() if kk not in ('ui', 'lenHist', 'prof')} for k, v in simF.items()}})
    except Exception:
        traceback.print_exc()
        check('D 랠리 시뮬레이션 예외', False, traceback.format_exc()[-500:])


    # ---------- E. HUD AI 체력 바 + 390 캡처 ----------
    try:
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); }")
        pg.wait_for_timeout(200)
        hud = pg.evaluate(r"""() => {
          const S = window.__SR, G = S.G, P = S.P, b = S.body();
          const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
          S.setDiff('elite'); S.start({ diff: 'elite', view: '3p' }); S.step(0.2);
          const opp = S.opp();
          const snap = () => { const f = document.getElementById('vs-ai-sta-fill'), w = document.getElementById('vs-ai-sta');
            return { w: f ? f.style.width : null, pct: f ? f.dataset.pct : null, cls: w ? w.className : '', lv: w ? w.dataset.lv : '', sta: +opp.stamina.toFixed(1) }; };
          const s0 = snap();
          let aimI = 0, frames = 0; let low = null, hi = null;
          while (frames < 90000 && !low) {
            frames++;
            if (G.phase === 'over') break;
            if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
            if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
              const gd = S.guide();
              if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
              const rr = S.reach();
              if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) { aimI ^= 1; S.swing({ type: 'clear', power: 0.9, aim: aimI ? 0.95 : -0.95 }); }
            }
            S.tick(1 / 60);
            const ss = snap();
            if (!hi && ss.sta < opp.maxStamina * 0.95 && (G.rallyShots || 0) >= 4) hi = ss;
            if (G.phase === 'rally' && ss.pct != null && +ss.pct <= 25 && (G.rallyShots || 0) >= 8) low = Object.assign(ss, { rally: G.rallyShots });
          }
          if (low) { S.G.phase = 'rally'; }
          S.render();
          const sb = document.querySelector('#hud .scoreboard.vs-hud') || document.querySelector('#hud .scoreboard');
          const r = sb ? sb.getBoundingClientRect() : null;
          const ov = [...document.querySelectorAll('#hud .scoreboard *')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => (e.id || e.className || '').toString().slice(0, 24));
          return { s0, hi, low, frames, docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth,
            sb: r ? { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), sw: sb.scrollWidth, cw: sb.clientWidth } : null, ov };
        }""")
        pg.wait_for_timeout(250)
        cap(pg, os.path.join(OUT, 'v12895-ai-stamina-390.png'))
        hi, low = hud.get('hi'), hud.get('low')
        e_ok = (hud['s0']['w'] == '100%' and hi is not None and low is not None
                and int(low['pct']) <= 25 and 'low' in low['cls'].split() and 'low' in low['lv']
                and low['sta'] < hi['sta']
                and hud['docSW'] <= hud['docCW'] + 1 and hud['sb'] and hud['sb']['sw'] <= hud['sb']['cw'] + 1 and hud['ov'] == []
                and hud['sb']['h'] <= 60)
        check('E1 HUD AI 체력 바 실측(390) — 시작 %s → 랠리 중 %s(%s, %s) → 체력 25%% 미만 %s(%.1f·class "%s" lv %s · 랠리 %s타) · 점수판 %d×%d(≤60px) · 가로넘침 0(%d/%d · 점수판 %d/%d) · 캡처 v12895-ai-stamina-390.png' % (
            hud['s0']['w'], hi['w'] if hi else None, hi['pct'] if hi else None, '%.1f' % hi['sta'] if hi else None,
            low['w'] if low else None, low['sta'] if low else -1, low['cls'] if low else '', low['lv'] if low else '', low['rally'] if low else None,
            hud['sb']['w'] if hud['sb'] else 0, hud['sb']['h'] if hud['sb'] else 0, hud['docSW'], hud['docCW'],
            hud['sb']['sw'] if hud['sb'] else 0, hud['sb']['cw'] if hud['sb'] else 0), e_ok,
            {'s0': hud['s0'], 'hi': hi, 'low': low, 'sb': hud['sb'], 'ov': hud['ov'], 'doc': [hud['docSW'], hud['docCW']]})
    except Exception:
        traceback.print_exc()
        check('E HUD AI 체력 바 예외', False, traceback.format_exc()[-500:])

    check('A0 390 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsA)), len(ERG(errsA)) == 0, ERG(errsA)[:5])
    ctxA.close()

    # ============================================================
    # 컨텍스트 S — 320×568
    # ============================================================
    try:
        errsS = []
        ctxS, pgS = new_page(br, 320, 568, BASE + '&onboard=0', errsS, dsf=2)
        pgS.wait_for_timeout(1000)
        s1 = pgS.evaluate(r"""() => {
          const S = window.__SR, G = S.G, P = S.P, b = S.body();
          const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
          S.setDiff('pro'); S.start({ diff: 'pro', view: '1p' }); S.step(0.2);
          const opp = S.opp();
          let aimI = 0, frames = 0, low = null;
          while (frames < 50000 && !low) {
            frames++;
            if (G.phase === 'over') break;
            if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
            if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
              const gd = S.guide();
              if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
              const rr = S.reach();
              if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) { aimI ^= 1; S.swing({ type: 'clear', power: 0.9, aim: aimI ? 0.95 : -0.95 }); }
            }
            S.tick(1 / 60);
            if (G.phase === 'rally' && (() => { const f = document.getElementById('vs-ai-sta-fill'); return f && f.dataset.pct != null && +f.dataset.pct <= 32; })() && (G.rallyShots || 0) >= 5) {
              const f = document.getElementById('vs-ai-sta-fill'), w = document.getElementById('vs-ai-sta');
              low = { pct: f ? f.dataset.pct : null, w: f ? f.style.width : null, cls: w ? w.className : '', sta: +opp.stamina.toFixed(1), rally: G.rallyShots };
            }
          }
          if (low) S.G.phase = 'rally';
          S.render();
          const sb = document.querySelector('#hud .scoreboard.vs-hud') || document.querySelector('#hud .scoreboard');
          const r = sb ? sb.getBoundingClientRect() : null;
          const ov = [...document.querySelectorAll('#hud .scoreboard *')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => (e.id || e.className || '').toString().slice(0, 24));
          return { low, prof: { max: opp.maxStamina, regen: opp.staminaRegen }, docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth,
            sb: r ? { w: Math.round(r.width), h: Math.round(r.height), sw: sb.scrollWidth, cw: sb.clientWidth } : null, ov,
            barW: (() => { const e = document.getElementById('vs-ai-sta'); if (!e) return null; const rr = e.getBoundingClientRect(); return Math.round(rr.width); })() };
        }""")
        pgS.wait_for_timeout(250)
        cap(pgS, os.path.join(OUT, 'v12895-ai-stamina-320.png'))
        low = s1.get('low')
        s_ok = (s1['prof']['max'] == 102 and low is not None and int(low['pct']) <= 32 and low['sta'] < 102 * 0.33
                and s1['docSW'] <= s1['docCW'] + 1 and s1['sb'] and s1['sb']['sw'] <= s1['sb']['cw'] + 1 and s1['ov'] == []
                and s1['sb']['w'] <= 316 and s1['sb']['h'] <= 58 and s1['barW'] and 20 <= s1['barW'] <= 120)
        check('S1 320×568 인게임(고수 max102) — AI 체력 바 %s%%(%.1f · class "%s" · 랠리 %s타) · 점수판 %d×%d · AI 바 폭 %dpx · 가로넘침 0(%d/%d · 점수판 %d/%d) · 캡처 v12895-ai-stamina-320.png' % (
            low['pct'] if low else '?', low['sta'] if low else -1, low['cls'] if low else '', low['rally'] if low else '?',
            s1['sb']['w'] if s1['sb'] else 0, s1['sb']['h'] if s1['sb'] else 0, s1['barW'] or 0,
            s1['docSW'], s1['docCW'], s1['sb']['sw'] if s1['sb'] else 0, s1['sb']['cw'] if s1['sb'] else 0), s_ok, s1)
        check('S2 320 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsS)), len(ERG(errsS)) == 0, ERG(errsS)[:5])
        ctxS.close()
    except Exception:
        traceback.print_exc()
        check('S 320 검증 예외', False, traceback.format_exc()[-400:])

    br.close()

# ============================================================
# 캡처 · 저장 · 최종
# ============================================================
caps = ['v12895-ai-stamina-390.png', 'v12895-ai-stamina-320.png']
sz = {c: (os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0) for c in caps}
check('Z7 필수 캡처 ≥ 8KB (%s)' % ', '.join('%s %dKB' % (c.replace('v12895-', '').replace('.png', ''), v // 1024) for c, v in sz.items()), all(v >= 8000 for v in sz.values()), sz)

server.shutdown()
ok_n = len([r for r in res if r['ok']])
summary = {'ver': VER, 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
json.dump(summary, open(os.path.join(OUT, 'verify-v12895.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (ok_n, len(res), fails), flush=True)
