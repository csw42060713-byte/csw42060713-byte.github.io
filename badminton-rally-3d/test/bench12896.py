#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.96 — 초보/중수/고수 봇 × 6개 상대(D조·보스0~4) 실제 11점 단판 매치 승률 벤치.

  python3 bench12896.py --out downloads/v12896-before.json --matches 12
  python3 bench12896.py --out downloads/v12896-after.json  --matches 12 --pairs d:beginner,boss0:beginner,...

  · dist(court-smash-dist)를 로컬 서버로 띄우고, 실제 게임 엔진(stepGame 1/60)으로 11점 단판을 끝까지 플레이합니다.
  · 봇은 사람처럼 반응 지연·이동 속도 제한·위치 오차·미스 확률·구종 선택·조준을 가집니다(시드 고정 → 재현 가능).
"""
import argparse
import http.server
import json
import os
import socketserver
import sys
import threading
import time
import traceback

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ap = argparse.ArgumentParser()
ap.add_argument('--dist', default='/workspace/work/court-smash-dist')
ap.add_argument('--out', default='/workspace/downloads/v12896-bench.json')
ap.add_argument('--matches', type=int, default=12)
ap.add_argument('--pairs', default='d:beginner,boss0:beginner,boss1:beginner,boss1:mid,boss2:mid,boss2:pro,boss3:pro,boss4:pro')
ap.add_argument('--port', type=int, default=9611)
ap.add_argument('--tag', default='')
args = ap.parse_args()
DIST = args.dist
PORT = args.port
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


server = Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIST, **k))
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v=96bench&onboard=0&test=1' % PORT

# ------------------------------------------------------------
# 봇 플레이어 — 한 매치를 끝까지 실제 엔진으로 플레이
# ------------------------------------------------------------
PLAY = r"""(o) => {
  const S = window.__SR, G = S.G, P = S.P, b = S.body();
  const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
  let seed = (o.seed >>> 0) || 1;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const rSaved = Math.random;
  Math.random = rnd;
  /* 결정론: performance.now 를 게임 프레임 시계로 고정(AI basePosition 의 실시간 sin 흔들림 제거) */
  const _pnDesc = Object.getOwnPropertyDescriptor(performance, 'now');
  const _f0 = G.frames;
  try { Object.defineProperty(performance, 'now', { value: () => (G.frames - _f0) * 16.6667, configurable: true }); } catch (e) {}
  const BOTS = {
    beginner: { speed: 3.55, react: 0.36, see: 0.38, aim: 0.38, aimMag: 0.44, miss: 0.100, smash: 0.18, drop: 0.18, pw: 0.93, serveLong: 0.18 },
    mid:      { speed: 4.30, react: 0.26, see: 0.25, aim: 0.27, aimMag: 0.58, miss: 0.060, smash: 0.36, drop: 0.22, pw: 0.96, serveLong: 0.10 },
    pro:      { speed: 5.05, react: 0.18, see: 0.15, aim: 0.18, aimMag: 0.74, miss: 0.034, smash: 0.44, drop: 0.24, pw: 0.98, serveLong: 0.04 },
  };
  const B = BOTS[o.bot] || BOTS.beginner;
  const out = [];
  const MAXF = 110000;
  /* 모든 매치를 동일한 신규 계정(Lv.1 · 스탯 5 · 진화 0 · 전술 0)에서 시작 — 승리 보상/레벨업이 다음 매치 봇을 강하게 만드는 드리프트 차단 */
  if (!window.__BENCH_BASE_SAVE) {
    const sp = S.save;
    sp.profile.level = 1; sp.profile.exp = 0; sp.profile.totalExp = 0; sp.profile.streak = 0; sp.profile.bestStreak = 0;
    sp.stats = { stamina: 5, speed: 5, power: 5 }; sp.evo = 0; sp.tactics = { jumpSmash: 0, slideReach: 0, crossHairpin: 0 };
    sp.settings.diff = null; sp.settings.diffAutoOff = false; sp.settings.style = 'attacker'; sp.settings.mode = 11;
    window.__BENCH_BASE_SAVE = JSON.stringify(sp);
  }
  try {
    for (let mi = 0; mi < (o.matches || 1); mi++) {
      // ---------- 매치 세팅 ----------
      S.toMenu(); S.step(0.08);
      const save = S.save;
      { const base = JSON.parse(window.__BENCH_BASE_SAVE); for (const k of Object.keys(save)) delete save[k]; Object.assign(save, base); }
      save.settings.diffAutoOff = false; save.settings.diff = null;
      save.boss = save.boss || {}; save.boss.titles = save.boss.titles || [];
      save.settings.style = 'attacker';
      let oppName = '';
      if (o.opp === 'd') {
        save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; save.boss.retry = null;
        save.unlockedLeague = 0; save.trophy = (o.trophy != null ? o.trophy : 0);
        S.start({ view: '3p' });
        S.step(0.15);
        oppName = 'D조(' + (G.rival ? 'rival' : 'auto') + ')';
      } else {
        const slot = +o.opp.slice(4);
        save.boss.cleared = {}; save.boss.retry = (slot < 4) ? slot : null;
        save.trophy = slot === 4 ? 1800 : [0, 300, 700, 1200][slot];
        save.unlockedLeague = slot;
        S.boss.start();
        for (let i = 0; i < 3; i++) S.tick(1 / 60);
        S.boss.skipIntro(); S.tick(1 / 60); S.boss.skipIntro(); S.tick(1 / 60);
        if (G.pause) G.pause = false;
        for (let i = 0; i < 20; i++) S.tick(1 / 60);
        oppName = G.rival && G.rival.boss ? G.rival.boss.key : 'noboss';
      }
      const opp = S.opp();
      const oppInfo = { name: oppName, max: opp.maxStamina, style: opp.style && opp.style.key, diff: S.diffInfo && S.diffInfo() ? S.diffInfo().key : null,
        aiSpeed: S.diffInfo ? S.diffInfo().aiSpeed : null };
      // ---------- 봇 상태 ----------
      let bx = P.x, bz = P.z, tx = P.x, tz = P.z;
      let frame = 0, prevLast = G.lastHit, prevPhase = G.phase;
      let incoming = null;     // { at, errX, errZ, miss, T0, errAim }
      let prevGuideKey = '';
      let hits = 0, swings = 0, aiHits = 0, rallyMax = 0, points = [], prevLog = 0;
      let won = false;
      // 가이드 x,z 가 바뀌면 새 공으로 인식 (AI 가 쳤을 때)
      let lastGuideX = 1e9, lastGuideZ = 1e9;
      while (frame < MAXF) {
        frame++;
        const t = frame / 60;
        if (G.phase === 'over') break;
        // ----- 서브 -----
        if (G.phase === 'serve') {
          bx = P.x; bz = P.z; tx = bx; tz = bz; incoming = null;
          if (G.match && G.match.server === 'me' && !G.serveTaken) {
            S.serve(rnd() < B.serveLong ? 'long' : 'short');
          }
        }
        // ----- 새로 오는 공 감지(AI 타구) -----
        const gd = S.guide();
        if (G.phase === 'rally' && G.lastHit === 'ai' && gd && gd.on && gd.in !== false) {
          const kx = gd.x, kz = gd.z;
          if (!incoming || Math.abs(kx - lastGuideX) > 0.02 || Math.abs(kz - lastGuideZ) > 0.02) {
            lastGuideX = kx; lastGuideZ = kz; aiHits++;
            const ex = (rnd() * 2 - 1) * B.see;
            const ez = (rnd() * 2 - 1) * B.see * 0.85;
            incoming = { T0: t, reactAt: t + B.react * (0.8 + 0.4 * rnd()),
              tgtX: clamp(kx + ex, -2.9, 2.9), tgtZ: clamp(kz - 0.35 + ez, -6.2, -1.15),
              miss: rnd() < B.miss, swung: false };
          }
        }
        // ----- 이동 -----
        if (G.phase === 'rally' && incoming) {
          if (!incoming.swung && G.lastHit === 'ai') {
            if (t >= incoming.reactAt) { tx = incoming.tgtX; tz = incoming.tgtZ; }
            const dx = tx - bx, dz = tz - bz; const d = Math.hypot(dx, dz);
            if (d > 0.02) { const stp = Math.min(d, B.speed / 60); bx += dx / d * stp; bz += dz / d * stp; }
            S.pos(bx, bz);
          }
          // ----- 스윙 판단 -----
          const sh = G.sh;
          if (G.lastHit === 'ai' && sh && !sh.landed && !G.netFault && !incoming.swung && !incoming.miss) {
            const rr = S.reach();
            if (rr && rr.ok && !b.swingState && sh.y > 0.22 && sh.y < 3.2) {
              const cz = sh.z, hi = sh.y;
              let type, power, aimBase = B.aimMag;
              const sm = B.smash, dr = B.drop;
              const oSign = opp.x >= 0.15 ? -1 : (opp.x <= -0.15 ? 1 : (rnd() < 0.5 ? -1 : 1));
              if (cz > -2.0) {                    // 전위
                if (hi > 1.70) { const r = rnd(); type = r < sm + 0.12 ? 'kill' : (r < sm + 0.12 + dr + 0.25 ? 'drop' : 'push'); }
                else if (hi > 1.02) { const r = rnd(); type = r < dr + 0.30 ? 'hairpin' : 'push'; }
                else { type = 'lift'; }
                power = type === 'kill' ? 0.82 : (type === 'drop' ? 0.42 : (type === 'hairpin' ? 0.36 : (type === 'lift' ? 0.80 : 0.50)));
                aimBase *= 0.55;
              } else if (cz > -4.0) {             // 중위
                const r = rnd();
                if (hi > 1.95) { type = r < sm ? 'smash' : (r < sm + dr ? 'drop' : 'clear'); }
                else if (hi > 1.25) { type = r < 0.45 ? 'drive' : (r < 0.45 + dr ? 'drop' : 'clear'); }
                else { type = r < 0.6 ? 'lift' : 'clear'; }
                power = type === 'smash' ? 0.90 : (type === 'drop' ? 0.42 : (type === 'drive' ? 0.78 : (type === 'lift' ? 0.80 : 0.88)));
              } else {                            // 후위
                const r = rnd();
                if (hi > 2.0) { type = r < sm ? 'smash' : (r < sm + dr ? 'drop' : 'clear'); }
                else if (hi > 1.2) { type = r < 0.35 ? 'drop' : 'clear'; }
                else { type = r < 0.5 ? 'lift' : 'clear'; }
                power = type === 'smash' ? 0.92 : (type === 'drop' ? 0.42 : (type === 'lift' ? 0.82 : 0.88));
              }
              power = clamp(power * B.pw * (0.94 + 0.12 * rnd()), 0.3, 1);
              const aim = clamp(oSign * aimBase + (rnd() * 2 - 1) * B.aim, -1, 1);
              S.swing({ type: type, power: power, aim: aim });
              swings++; incoming.swung = true;
            }
          }
        }
        S.tick(1 / 60);
        if (G.lastHit === 'me' && prevLast !== 'me') hits++;
        prevLast = G.lastHit;
        if (G.rallyShots > rallyMax) rallyMax = G.rallyShots;
        // 점수 로그
        if (G.log && G.log.length > prevLog) {
          for (let i = prevLog; i < G.log.length; i++) {
            const e = G.log[i];
            points.push({ who: e.who, reason: e.reason || '', rally: e.rally || 0 });
          }
          prevLog = G.log.length;
        }
      }
      const m = G.match;
      won = !!(m && m.winner === 'me');
      const mePts = points.filter(p => p.who === 'me').length, aiPts = points.filter(p => p.who === 'ai').length;
      out.push({ opp: o.opp, bot: o.bot, oppName: oppInfo.name, oppStyle: oppInfo.style, prof: oppInfo,
        winner: won ? 'me' : 'ai', me: mePts, ai: aiPts,
        frames: frame, rallyMax: rallyMax, aiHits: aiHits, hits: hits, swings: swings,
        pointsN: points.length, meReasons: points.filter(p => p.who === 'ai').reduce((a, p) => { a[p.reason] = (a[p.reason] || 0) + 1; return a; }, {}),
        aiReasons: points.filter(p => p.who === 'me').reduce((a, p) => { a[p.reason] = (a[p.reason] || 0) + 1; return a; }, {}), avgRally: +(points.reduce((a, p) => a + (p.rally || 0), 0) / Math.max(1, points.length)).toFixed(1) });
    }
  } finally { Math.random = rSaved; try { if (_pnDesc) Object.defineProperty(performance, 'now', _pnDesc); } catch (e) {} }
  return out;
}"""

pairs = []
for tok in args.pairs.split(','):
    tok = tok.strip()
    if not tok:
        continue
    opp, bot = tok.split(':')
    pairs.append((opp, bot))

t0 = time.time()
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.evaluate("() => { try { window.__SR.toMenu(); window.__SR.step(0.1); } catch (e) {} }")
    table = {}
    # 시드: pair 별 고정 오프셋 → 전/후 측정이 같은 시드 집합
    for pi, (opp, bot) in enumerate(pairs):
        rows = []
        for k in range(args.matches):
            seed = 1000 + pi * 100 + k
            r = pg.evaluate(PLAY, {'opp': opp, 'bot': bot, 'matches': 1, 'seed': seed})
            rows.extend(r)
            x = r[0]
            print('  [%s vs %s] seed %d -> %s %d-%d (frames %d, rallyMax %d)' % (bot, opp, seed, x['winner'], x['me'], x['ai'], x['frames'], x['rallyMax']), flush=True)
        def _agg(rows_, key):
            o = {}
            for r_ in rows_:
                for k_, v_ in (r_.get(key) or {}).items():
                    o[k_] = o.get(k_, 0) + v_
            return o
        w = sum(1 for x in rows if x['winner'] == 'me')
        pm = sum(x['me'] for x in rows); pa = sum(x['ai'] for x in rows)
        ag = {'opp': opp, 'bot': bot, 'n': len(rows), 'wins': w, 'winRate': round(w / max(1, len(rows)), 3),
              'avgMe': round(pm / max(1, len(rows)), 2), 'avgAi': round(pa / max(1, len(rows)), 2),
              'scores': ['%d-%d' % (x['me'], x['ai']) for x in rows],
              'oppName': rows[0]['oppName'], 'prof': rows[0]['prof'],
              'avgRallyMax': round(sum(x['rallyMax'] for x in rows) / max(1, len(rows)), 1),
              'avgFrames': round(sum(x['frames'] for x in rows) / max(1, len(rows))),
              'meReasons': _agg(rows, 'meReasons'),
              'aiReasons': _agg(rows, 'aiReasons'),
              'avgRally': round(sum(x['avgRally'] for x in rows) / max(1, len(rows)), 1)}
        table['%s:%s' % (opp, bot)] = ag
        print('== %-8s %-8s  W %2d/%2d  %5.1f%%  avg %5.1f:%4.1f  rallyMax %5.1f  (%s) %s' % (
            opp, bot, w, len(rows), 100.0 * w / max(1, len(rows)), ag['avgMe'], ag['avgAi'], ag['avgRallyMax'],
            rows[0]['oppName'], ag['scores']), flush=True)
    print('ERRS', len(errs), errs[:3], flush=True)
    br.close()

os.makedirs(os.path.dirname(args.out), exist_ok=True)
json.dump({'ts': time.strftime('%Y-%m-%d %H:%M:%S'), 'tag': args.tag, 'dist': DIST, 'matches': args.matches,
           'table': table, 'errs': errs[:5], 'sec': round(time.time() - t0, 1)},
          open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', args.out, 'in %.0fs' % (time.time() - t0), flush=True)
server.shutdown()
