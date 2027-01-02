#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.18 — 토요일 딥다이브(6. 테스트·운영) · '한 가지 샷만 반복' 만능 밸런스 감사.

  · bench12896.py 봇(반응·이동·오차·미스 확률·서브 정책)을 그대로 쓰고, 랠리에서 고르는 '구질'만
    하나로 고정합니다: mixed(기준선, 기존 bench 정책) / smash / drop / clear / hairpin / drive.
  · 상대: D조(autoDiff rookie) · rookie/mid/pro/elite(난이도 직접) · boss0~boss4(실제 보스전 경로).
  · 같은 시드 집합으로 전/후·정책 간 비교가 가능합니다. 실제 게임 엔진(stepGame 1/60)으로 11점 단판을 끝까지 플레이.

  python3 test/audit_shots_v12918.py --pairs d:beginner --policies mixed,smash --matches 2 --out out.json
"""
import argparse
import http.server
import json
import os
import socketserver
import sys
import threading
import time

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ap = argparse.ArgumentParser()
ap.add_argument('--dist', default='/workspace/work/court-smash-dist')
ap.add_argument('--out', default='/workspace/work/scratch12918/audit.json')
ap.add_argument('--matches', type=int, default=6)
ap.add_argument('--pairs', default='d:beginner')
ap.add_argument('--policies', default='mixed,smash,drop,clear,hairpin,drive')
ap.add_argument('--ports', default='9641')
ap.add_argument('--seedbase', type=int, default=None)
ap.add_argument('--tag', default='')
args = ap.parse_args()

DIST = args.dist
PORTS = [int(x) for x in args.ports.split(',')]
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


servers = []
for _pt in PORTS:
    s = Srv(('127.0.0.1', _pt), lambda *a, **k: Q(*a, directory=DIST, **k))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    servers.append(s)

PLAY = r"""(o) => {
  const S = window.__SR, G = S.G, P = S.P, b = S.body();
  const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
  const rSaved = Math.random;
  const BOTS = {
    beginner: { speed: 3.55, react: 0.36, see: 0.38, aim: 0.38, aimMag: 0.44, miss: 0.100, smash: 0.18, drop: 0.18, pw: 0.93, serveLong: 0.18 },
    mid:      { speed: 4.30, react: 0.26, see: 0.25, aim: 0.27, aimMag: 0.58, miss: 0.060, smash: 0.36, drop: 0.22, pw: 0.96, serveLong: 0.10 },
    pro:      { speed: 5.05, react: 0.18, see: 0.15, aim: 0.18, aimMag: 0.74, miss: 0.034, smash: 0.44, drop: 0.24, pw: 0.98, serveLong: 0.04 },
  };
  /* full = 풀스택(Lv.100 · 스탯 20/20/20) 고수 봇 */
  const bkey = (o.bot === 'full') ? 'pro' : o.bot;
  const B = BOTS[bkey] || BOTS.beginner;
  const out = [];
  const MAXF = 110000;
  const baseKey = (o.bot === 'full') ? 'full' : 'basic';
  window.__AUDIT_BASE = window.__AUDIT_BASE || {};
  if (!window.__AUDIT_BASE[baseKey]) {
    const sp = S.save;
    sp.profile.level = (baseKey === 'full') ? 100 : 1; sp.profile.exp = 0; sp.profile.totalExp = 0; sp.profile.streak = 0; sp.profile.bestStreak = 0;
    sp.stats = (baseKey === 'full') ? { stamina: 20, speed: 20, power: 20 } : { stamina: 5, speed: 5, power: 5 };
    sp.evo = 0; sp.tactics = { jumpSmash: 0, slideReach: 0, crossHairpin: 0 };
    sp.settings.diff = null; sp.settings.diffAutoOff = false; sp.settings.style = 'attacker'; sp.settings.mode = 11;
    window.__AUDIT_BASE[baseKey] = JSON.stringify(sp);
  }
  try {
    for (let mi = 0; mi < (o.matches || 1); mi++) {
      // ---------- 매치 세팅 ----------
      let seed = ((o.seed + mi) >>> 0) || 1;
      const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
      Math.random = rnd;
      const _pnDesc = Object.getOwnPropertyDescriptor(performance, 'now');
      const _f0 = G.frames;
      try { Object.defineProperty(performance, 'now', { value: () => (G.frames - _f0) * 16.6667, configurable: true }); } catch (e) {}
      try {
        S.toMenu(); S.step(0.08);
        const save = S.save;
        { const base = JSON.parse(window.__AUDIT_BASE[baseKey]); for (const k of Object.keys(save)) delete save[k]; Object.assign(save, base); }
        save.settings.diffAutoOff = false; save.settings.diff = null;
        save.boss = save.boss || {}; save.boss.titles = save.boss.titles || [];
        save.settings.style = 'attacker';
        let oppName = '';
        if (o.opp === 'd' || ['rookie', 'mid', 'pro', 'elite'].indexOf(o.opp) >= 0) {
          save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; save.boss.retry = null;
          save.unlockedLeague = 0; save.trophy = 0;
          if (o.opp !== 'd') save.settings.diff = o.opp;
          S.start({ view: '3p' });
          S.step(0.15);
          oppName = (o.opp === 'd') ? ('D조(' + (G.rival ? 'rival' : 'auto') + ')') : ('난이도:' + o.opp);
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
        /* 결정론 — 페이지 부팅 때 Math.random 으로 정해진 AI 미세 흔들림(idleSeed)·패턴/코너 기록을 매치마다 고정 */
        try { if (S.opponent) { S.opponent.idleSeed = 0; } G.aiPattern = null; if (S.aiCorner && S.aiCorner.reset) S.aiCorner.reset(); } catch (e) {}
        const opp = S.opp();
        const di = (S.diffInfo && S.diffInfo()) || {};
        const oppInfo = { name: oppName, max: opp.maxStamina, style: opp.style && opp.style.key,
          diffSet: save.settings.diff || null, boss: !!(G.rival && G.rival.boss), rival: G.rival ? (G.rival.name || null) : null };
        // ---------- 봇 상태 ----------
        let bx = P.x, bz = P.z, tx = P.x, tz = P.z;
        let frame = 0, prevLast = G.lastHit;
        let incoming = null;
        let hits = 0, swings = 0, aiHits = 0, rallyMax = 0, prevLog = 0, myPts = 0, aiPtsL = 0;
        let lastGuideX = 1e9, lastGuideZ = 1e9;
        const shotCnt = {}, myErr = {}, aiErr = {}, myWin = {}, aiWin = {}; const errPts = [];
        const bump = (m, k) => { m[k] = (m[k] || 0) + 1; };
        const FIXED = {
          smash:   ['smash', 0.90],
          drop:    ['drop', 0.42],
          clear:   ['clear', 0.88],
          hairpin: ['hairpin', 0.36],
          drive:   ['drive', 0.78],
        }[o.shot] || null;
        const ERR_MINE = ['OUT', 'NET', '자기 코트', '서브 폴트', '더블히트'];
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
                const oSign = opp.x >= 0.15 ? -1 : (opp.x <= -0.15 ? 1 : (rnd() < 0.5 ? -1 : 1));
                if (FIXED) {
                  /* 한 가지 샷만 반복 — 성립 조건은 엔진의 타점 보정(낮은 공→드라이브/리프트/네트)에 맡깁니다 */
                  type = FIXED[0]; power = FIXED[1];
                } else if (cz > -2.0) {                    // 전위 (기준선 mixed)
                  if (hi > 1.70) { const r = rnd(); type = r < B.smash + 0.12 ? 'kill' : (r < B.smash + 0.12 + B.drop + 0.25 ? 'drop' : 'push'); }
                  else if (hi > 1.02) { const r = rnd(); type = r < B.drop + 0.30 ? 'hairpin' : 'push'; }
                  else { type = 'lift'; }
                  power = type === 'kill' ? 0.82 : (type === 'drop' ? 0.42 : (type === 'hairpin' ? 0.36 : (type === 'lift' ? 0.80 : 0.50)));
                  aimBase *= 0.55;
                } else if (cz > -4.0) {             // 중위
                  const r = rnd();
                  if (hi > 1.95) { type = r < B.smash ? 'smash' : (r < B.smash + B.drop ? 'drop' : 'clear'); }
                  else if (hi > 1.25) { type = r < 0.45 ? 'drive' : (r < 0.45 + B.drop ? 'drop' : 'clear'); }
                  else { type = r < 0.6 ? 'lift' : 'clear'; }
                  power = type === 'smash' ? 0.90 : (type === 'drop' ? 0.42 : (type === 'drive' ? 0.78 : (type === 'lift' ? 0.80 : 0.88)));
                } else {                            // 후위
                  const r = rnd();
                  if (hi > 2.0) { type = r < B.smash ? 'smash' : (r < B.smash + B.drop ? 'drop' : 'clear'); }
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
          if (G.lastHit === 'me' && prevLast !== 'me') {
            hits++;
            const lt = (S.lastShot && S.lastShot()) || {};
            if (lt.type) bump(shotCnt, lt.type);
          }
          prevLast = G.lastHit;
          if (G.rallyShots > rallyMax) rallyMax = G.rallyShots;
          if (G.log && G.log.length > prevLog) {
            for (let i = prevLog; i < G.log.length; i++) {
              const e = G.log[i];
              if (e.who === 'ai') {
                aiPtsL++;
                if (ERR_MINE.indexOf(e.reason) >= 0) bump(myErr, e.reason + '|' + (e.shot || '-'));
                else bump(aiWin, e.reason + '|' + (e.shot || '-'));
              } else {
                myPts++;
                if (e.reason === 'OUT' || e.reason === 'NET' || e.reason === '자기 코트' || e.reason === '서브 폴트') { bump(aiErr, e.reason + '|' + (e.kind || '-')); if (errPts.length < 60) errPts.push([e.reason, e.kind, e.x, e.z, e.q, e.rally]); }
                else bump(myWin, e.reason + '|' + (e.shot || '-'));
              }
            }
            prevLog = G.log.length;
          }
        }
        const m = G.match;
        const mePts = myPts, aiPts = aiPtsL;
        const won = !!(m && m.winner === 'me') || (mePts >= 11 && mePts > aiPts);
        out.push({ opp: o.opp, bot: o.bot, shot: o.shot, seed: o.seed + mi, oppName: oppInfo.name, oppStyle: oppInfo.style, prof: oppInfo,
          winner: won ? 'me' : 'ai', me: mePts, ai: aiPts, frames: frame, rallyMax: rallyMax,
          aiHits: aiHits, hits: hits, swings: swings, shotCnt: shotCnt, myErr: myErr, aiErr: aiErr, myWin: myWin, aiWin: aiWin, errPts: errPts,
          oppHits: aiHits });
      } finally {
        try { if (_pnDesc) Object.defineProperty(performance, 'now', _pnDesc); } catch (e) {}
      }
    }
  } finally { Math.random = rSaved; }
  return out;
}"""

pairs = [tuple(t.strip().split(':')) for t in args.pairs.split(',') if t.strip()]
policies = [x.strip() for x in args.policies.split(',') if x.strip()]


def work(pairs_sub, port, out_rows):
    BASE = 'http://127.0.0.1:%d/?vaudit=%d&onboard=0&test=1' % (port, int(time.time()))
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
        for pi, (opp, bot) in enumerate(pairs_sub):
            base = args.seedbase if args.seedbase is not None else (
                1000 if opp == 'd' else 1100 if opp == 'boss0' else 1300 if opp == 'boss1' else
                3100 if opp in ('boss2', 'boss3', 'boss4') else
                2000 if opp == 'mid' else 2100 if opp == 'pro' else 2200)
            for pol in policies:
                for k in range(args.matches):
                    seed = base + k
                    r = pg.evaluate(PLAY, {'opp': opp, 'bot': bot, 'shot': pol, 'matches': 1, 'seed': seed})
                    out_rows.append(r[0])
                    try:
                        with open(args.out + '.jsonl', 'a', encoding='utf-8') as fh:
                            fh.write(json.dumps(r[0], ensure_ascii=False) + '\n')
                    except Exception:
                        pass
                    x = r[0]
                    print('  [%s|%s vs %s] seed %d -> %s %d-%d (hits %d, myErr %s)' % (bot, pol, opp, seed, x['winner'], x['me'], x['ai'], x['hits'], x['myErr']), flush=True)
        if errs:
            print('ERRS', len(errs), errs[:3], flush=True)
        br.close()
    return errs


t0 = time.time()
rows, errs = [], []
if len(PORTS) > 1 and len(pairs) > 1:
    # 페어를 포트 수만큼 나눠 병렬 실행
    chunks = [[] for _ in PORTS]
    for i, pr in enumerate(pairs):
        chunks[i % len(PORTS)].append(pr)
    ths, results = [], [None] * len(PORTS)
    import threading as _th

    def runner(ci):
        results[ci] = work(chunks[ci], PORTS[ci], rows)
    for ci in range(len(PORTS)):
        t = _th.Thread(target=runner, args=(ci,))
        t.start(); ths.append(t)
    for t in ths:
        t.join()
    errs = [e for rr in results if rr for e in rr]
else:
    errs = work(pairs, PORTS[0], rows)

os.makedirs(os.path.dirname(args.out), exist_ok=True)
json.dump({'ts': time.strftime('%Y-%m-%d %H:%M:%S'), 'tag': args.tag, 'matches': args.matches, 'policies': policies,
           'rows': rows, 'errs': errs[:5], 'sec': round(time.time() - t0, 1)}, open(args.out, 'w', encoding='utf-8'), ensure_ascii=False)
print('saved', args.out, 'rows', len(rows), 'in %.0fs' % (time.time() - t0), flush=True)
for s in servers:
    try:
        s.shutdown()
    except Exception:
        pass
