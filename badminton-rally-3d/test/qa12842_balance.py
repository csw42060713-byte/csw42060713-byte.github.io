# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.48 — 구종별 실전 밸런스 쏠림 QA.

가이드 봇이 한 가지 구종만(또는 상황에 맞게 섞어) 치며 AI 난이도별 11점 단 1세트 경기를 반복합니다.
· 승률·평균 랠리 타수·구종 분포·실점 사유(points reason)를 모아 '만능 샷' 이 있는지 점검합니다.

  python3 test/qa12842_balance.py [--matches 3]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ap = argparse.ArgumentParser()
ap.add_argument('--matches', type=int, default=3)
ap.add_argument('--diffs', default='rookie,mid,pro,elite')
ap.add_argument('--strats', default='smash,drop,hairpin,clear,drive,mixed')
ap.add_argument('--tag', default='')
args = ap.parse_args()
ROOT = P.ROOT
OUT = ROOT + '/downloads'
PORT = 9466

CELL = """(o) => {
  const S = window.__SR, G = S.G; const b = S.body();
  const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
  S.start({ diff: o.diff, view: '3p' });
  const done = [];                       // 경기별 결과
  let myShots = {}, aiShots = {}, points = [], logSeen = 0, curPts = { me: 0, ai: 0 };
  let prevAt = -1, prevLog = 0, frames = 0, lastAiT = null;
  const MAXF = 90000;
  while (done.length < o.matches && frames < MAXF) {
    frames++;
    if (G.phase === 'over') {
      const m = G.match;
      done.push({ me: curPts.me, ai: curPts.ai, winner: m.winner || (curPts.me > curPts.ai ? 'me' : 'ai') });
      curPts = { me: 0, ai: 0 };
      S.start({ diff: o.diff, view: '3p' });
      prevLog = 0;
      continue;
    }
    if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
    if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
      const gd = S.guide();
      if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
      const rr = S.reach();
      if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) {
        const cz = G.sh.z;                         // 내 코트에서의 타점 z (네트 0 · 뒤로 갈수록 음수)
        const hi = G.sh.y;
        let type = o.strat, power = 0.7, aim = 0.45;
        if (o.strat === 'smash') { type = 'smash'; power = 0.95; }
        else if (o.strat === 'drop') { type = 'drop'; power = 0.42; aim = 0.35; }
        else if (o.strat === 'hairpin') { type = 'hairpin'; power = 0.36; aim = 0.3; }
        else if (o.strat === 'clear') { type = 'clear'; power = 0.9; aim = 0.45; }
        else if (o.strat === 'drive') { type = 'drive'; power = 0.8; aim = 0.5; }
        else if (o.strat === 'mixed') {
          // 실제 선수처럼: 높은 공은 공격, 뒤에서는 클리어, 앞에서는 헤어핀/드롭
          if (cz > -2.0) { type = hi > 1.7 ? 'kill' : (hi > 1.05 ? 'hairpin' : 'lift'); power = hi > 1.7 ? 0.8 : 0.42; aim = 0.35; }
          else if (cz < -4.0) { type = hi > 2.2 ? 'smash' : (hi > 1.5 ? 'clear' : 'lift'); power = hi > 2.2 ? 0.9 : 0.85; aim = 0.45; }
          else { type = hi > 2.0 ? 'smash' : (hi > 1.5 ? 'drop' : 'drive'); power = hi > 2.0 ? 0.92 : 0.6; aim = 0.45; }
        }
        S.swing({ type, power, aim });
      }
    }
    S.tick(1 / 60);
    // 내 타구 구종 집계
    if (G.lastHit === 'me' && G.lastHitAt !== prevAt && G.lastShotType) {
      prevAt = G.lastHitAt;
      if (!G.sh.serve) myShots[G.lastShotType] = (myShots[G.lastShotType] || 0) + 1;
    }
    // v1.28.48 — AI 타구 구종 집계(클리어 연타 대응: 스매시·드롭 전환 확인용)
    if (G.aiTarget && G.aiTarget !== lastAiT) { lastAiT = G.aiTarget; aiShots[G.aiTarget.type] = (aiShots[G.aiTarget.type] || 0) + 1; }
    // 점수 로그
    if (G.log && G.log.length > prevLog) {
      for (let i = prevLog; i < G.log.length; i++) { const e = G.log[i]; points.push({ who: e.who, reason: e.reason, rally: e.rally || 0 }); curPts[e.who] = (curPts[e.who] || 0) + 1; }
      prevLog = G.log.length;
    }
  }
  if (o.strat === 'mixed' && !myShots) myShots = myShots || {};
  return { diff: o.diff, strat: o.strat, matches: done, points: points.length, pointsArr: points, myShots, aiShots, frames };
}"""

STRATS = args.strats.split(',')
DIFFS = args.diffs.split(',')

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    errs = []
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=bal42' % PORT, errs=errs)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.2); }")
    outfile = OUT + '/v12842-balance' + (('-' + args.tag) if args.tag else '') + '.json'
    table = []
    prev_rows = {}
    if os.path.exists(outfile):          # v1.28.48 — 난이도별로 나눠 돌려도 기존 표에 병합 누적
        try:
            for row in json.load(open(outfile, encoding='utf-8')).get('table', []):
                prev_rows[(row['diff'], row['strat'])] = row
        except Exception:
            prev_rows = {}
    def _save():
        keys = [(d, st) for d in ('rookie', 'mid', 'pro', 'elite') for st in ('smash', 'drop', 'hairpin', 'clear', 'drive', 'mixed')]
        seen = {}
        for k, v in prev_rows.items():
            seen[k] = v
        for v in table:
            seen[(v['diff'], v['strat'])] = v
        rows = [seen[k] for k in keys if k in seen] + [v for k, v in seen.items() if k not in keys]
        open(outfile, 'w').write(json.dumps({'matches': args.matches, 'table': rows, 'errs': errs[:3]}, ensure_ascii=False, indent=1))
    for diff in DIFFS:
        for st in STRATS:
            m = args.matches if diff != 'rookie' else max(2, args.matches - 1)
            r = pg.evaluate(CELL, {'diff': diff, 'strat': st, 'matches': m})
            wins = sum(1 for x in r['matches'] if x['winner'] == 'me')
            ptsMe = sum(x['me'] for x in r['matches'])
            ptsAi = sum(x['ai'] for x in r['matches'])
            rallies = [x['rally'] for x in r['pointsArr'] if x['rally'] > 0]
            reasons = {}
            for x in r['pointsArr']:
                if x['who'] == 'me': reasons[x['reason']] = reasons.get(x['reason'], 0) + 1
            row = {'diff': diff, 'strat': st, 'n': len(r['matches']), 'wins': wins, 'ptsMe': ptsMe, 'ptsAi': ptsAi,
                   'avgRally': round(sum(rallies) / max(1, len(rallies)), 2),
                   'scores': ['%d-%d' % (x['me'], x['ai']) for x in r['matches']],
                   'myShots': r['myShots'], 'aiShots': r['aiShots'], 'myPointReasons': reasons, 'frames': r['frames']}
            table.append(row)
            _save()
            print('%-7s %-8s W%d/%d pts %2d:%2d rally %.1f shots %s ai %s reasons %s' % (diff, st, wins, row['n'], ptsMe, ptsAi, row['avgRally'], json.dumps(r['myShots'], ensure_ascii=False), json.dumps(r['aiShots'], ensure_ascii=False), json.dumps(reasons, ensure_ascii=False)), flush=True)
    _save()
    print('ERRS', errs[:3])
    b.close()
