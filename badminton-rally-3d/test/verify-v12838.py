# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.47 검증 — AI 빈 공간 공격 판단(난이도 read) · 전후 빈 공간 · 유저 치우침 패턴 대응.

  python3 test/verify-v12838.py [--live]
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = ROOT + '/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9438
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12838&test=1'
    TAG = 'v12838-live'
else:
    P.serve(PORT)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12838' % PORT
    TAG = 'v12838'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:340] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


# AI 반환 1회를 결정적 조건에서 발동: G.lastHit='me' · 셔틀 위치 고정 → opponent.onHit({quality:'good', kind}) → G.aiTarget
FIRE = """(o) => {
  const S = window.__SR, G = S.G;
  G.phase = 'rally'; G.lastHit = 'me';
  G.sh.serveHold = false; G.sh.landed = false; G.sh.caught = false; G.sh.net = false;
  G.sh.x = 0; G.sh.y = 2.2; G.sh.z = 1.5; G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 3;
  S.P.x = o.px; S.P.z = o.pz;
  S.opp().onHit({ quality: 'good', kind: o.kind });
  return S.aiTarget();
}"""

STATS = """(o) => {
  const S = window.__SR, G = S.G;
  S.start({ diff: o.diff, view: '3p' }); S.step(0.3);
  const rows = [];
  for (let i = 0; i < o.n; i++) {
    G.phase = 'rally'; G.lastHit = 'me';
    G.sh.serveHold = false; G.sh.landed = false; G.sh.caught = false; G.sh.net = false;
    G.sh.x = 0; G.sh.y = 2.2; G.sh.z = 1.5; G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 3;
    S.P.x = o.px; S.P.z = o.pz;
    if (o.resetPat) G.aiPattern = null;
    S.opp().onHit({ quality: 'good', kind: o.kind });
    rows.push(S.aiTarget());
  }
  const n = rows.length;
  const opp = rows.filter((r) => Math.sign(r.tx) === -Math.sign(o.px) && Math.abs(r.tx) > 0.4).length;
  const mean = (f) => +(rows.reduce((a, r) => a + f(r), 0) / n).toFixed(3);
  return { diff: o.diff, kind: o.kind, px: o.px, pz: o.pz, n, oppFrac: +(opp / n).toFixed(3),
    meanTx: +mean((r) => r.tx).toFixed(2), meanTz: +mean((r) => r.tz).toFixed(2),
    openW: +mean((r) => r.openW).toFixed(2), readK: +mean((r) => r.readK).toFixed(2), depthW: +mean((r) => r.depthW).toFixed(2) };
}"""

with sync_playwright() as p:
    b = P.launch(p)
    errs = []
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)

    # ---------- A. 버전 ----------
    if args.live:
        html = urllib.request.urlopen(BASE.split('?')[0] + '?nc=html12838').read().decode('utf-8')
        pkg = urllib.request.urlopen(BASE.split('?')[0] + 'package.json').read().decode('utf-8')
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12838' % PORT).read().decode('utf-8')
        pkg = open(os.path.join(ROOT, 'package.json'), encoding='utf-8').read()
    check('A1 index v1.28.47 + ?v=1.28.47', 'v1.28.47' in html and '?v=1.28.47' in html and 'v1.28.37' not in html, {'v': html.count('1.28.47')})
    check('A2 package.json 1.28.47', '"version": "1.28.47"' in pkg, None)

    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.3); }")

    # ---------- B. 난이도 read ----------
    rds = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.47');
      return ['rookie', 'mid', 'pro', 'elite'].map((k) => ({ k, read: C.DIFF[k].read })); }""")
    vals = [x['read'] for x in rds]
    check('B1 난이도별 빈 공간 읽기(read): rookie 0.12 < mid 0.42 < pro 0.72 < elite 0.9 (네 단계 모두 존재)',
          all(v is not None for v in vals) and vals == sorted(vals) and len(set(vals)) == 4 and vals[0] == 0.12 and vals[-1] == 0.9, rds)

    # ---------- C. 가로 빈 공간 ----------
    sm = {d: pg.evaluate(STATS, {'diff': d, 'kind': 'smash', 'px': 2.2, 'pz': -2.6, 'n': 120, 'resetPat': True}) for d in ('rookie', 'mid', 'pro', 'elite')}
    check('C1 스매시 타깃 열림 가중치(openW): rookie 0.10 < mid 0.36 < pro 0.62 < elite 0.77 (read×0.86) — 난이도 단조 증가',
          sm['rookie']['openW'] < sm['mid']['openW'] < sm['pro']['openW'] < sm['elite']['openW']
          and abs(sm['rookie']['openW'] - 0.10) <= 0.01 and abs(sm['elite']['openW'] - 0.77) <= 0.01,
          {d: {'openW': sm[d]['openW'], 'meanTx': sm[d]['meanTx'], 'oppFrac': sm[d]['oppFrac']} for d in sm})
    check('C2 스매시 빈 공간(상대가 +x 2.2m 치우침): elite|pro 는 반대쪽(-x)만 노림(oppFrac ≥ 0.9 · 평균 tx ≤ −1.4) · rookie 는 약함(평균 tx ≥ −1.1) · 열림 폭 차이 ≥ 0.6m',
          sm['elite']['oppFrac'] >= 0.9 and sm['pro']['oppFrac'] >= 0.9 and sm['elite']['meanTx'] <= -1.4
          and sm['rookie']['meanTx'] >= -1.1 and (sm['rookie']['meanTx'] - sm['elite']['meanTx']) >= 0.6,
          {d: {'oppFrac': sm[d]['oppFrac'], 'meanTx': sm[d]['meanTx']} for d in sm})

    dr = {d: pg.evaluate(STATS, {'diff': d, 'kind': 'drop', 'px': 2.2, 'pz': -2.6, 'n': 120, 'resetPat': True}) for d in ('rookie', 'pro', 'elite')}
    check('C3 드롭 빈 공간: v1.28.36까지는 늘 상대 쪽으로만(반대 0%) → rookie 반대 0% 유지 · elite 는 75%+ 반대(평균 tx < −0.3) · pro 중간',
          dr['rookie']['oppFrac'] <= 0.08 and dr['rookie']['meanTx'] > 0.3 and dr['elite']['oppFrac'] >= 0.75 and dr['elite']['meanTx'] <= -0.3,
          {d: {'oppFrac': dr[d]['oppFrac'], 'meanTx': dr[d]['meanTx'], 'openW': dr[d]['openW']} for d in dr})

    cen = {d: pg.evaluate(STATS, {'diff': d, 'kind': 'clear', 'px': 0.0, 'pz': -2.6, 'n': 80, 'resetPat': True}) for d in ('rookie', 'elite')}
    check('C4 가운데(px=0)면 열린 쪽을 만들지 않음: openW = 0 (rookie·elite 모두) · 기존 클리어 코너 번갈기 유지',
          cen['rookie']['openW'] == 0 and cen['elite']['openW'] == 0 and abs(cen['rookie']['meanTx'] - cen['elite']['meanTx']) <= 0.45,
          {d: {'openW': cen[d]['openW'], 'meanTx': cen[d]['meanTx'], 'meanTz': cen[d]['meanTz']} for d in cen})

    # ---------- D. 전후 빈 공간 ----------
    rear = {d: pg.evaluate(STATS, {'diff': d, 'kind': 'clear', 'px': 0.4, 'pz': -5.0, 'n': 100, 'resetPat': True}) for d in ('rookie', 'pro')}
    front = {d: pg.evaluate(STATS, {'diff': d, 'kind': 'clear', 'px': 0.4, 'pz': -1.5, 'n': 100, 'resetPat': True}) for d in ('rookie', 'pro')}
    check('D1 상대가 뒤(pz −5.0)에 있으면 고수는 앞으로 당김: pro 평균 tz −2.0± vs rookie −2.5± (0.2m 이상 차) · depthW pro ≥ 0.45 > rookie ≤ 0.15',
          rear['pro']['meanTz'] > rear['rookie']['meanTz'] + 0.2 and rear['pro']['depthW'] >= 0.45 and rear['rookie']['depthW'] <= 0.15,
          {'rear': {d: {'meanTz': rear[d]['meanTz'], 'depthW': rear[d]['depthW']} for d in rear}})
    check('D2 상대가 앞(pz −1.5)에 있으면 뒤로 깊게(클리어): pro·rookie 모두 평균 tz ≤ −5.2 · depthW pro ≥ 0.45',
          front['pro']['meanTz'] <= -5.2 and front['rookie']['meanTz'] <= -5.2 and front['pro']['depthW'] >= 0.45,
          {'front': {d: {'meanTz': front[d]['meanTz'], 'depthW': front[d]['depthW']} for d in front}})
    reardr = {d: pg.evaluate(STATS, {'diff': d, 'kind': 'drop', 'px': 0.4, 'pz': -5.0, 'n': 160, 'resetPat': True}) for d in ('rookie', 'pro')}
    check('D3 상대가 뒤에 있을 때 드롭은 더 짧게(네트 앞): pro 평균 tz > rookie + 0.12',
          reardr['pro']['meanTz'] > reardr['rookie']['meanTz'] + 0.12,
          {d: {'meanTz': reardr[d]['meanTz'], 'depthW': reardr[d]['depthW']} for d in reardr})

    # ---------- E. 유저 치우침 패턴 대응 ----------
    camp = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.start({ diff: 'pro', view: '3p' }); S.step(0.3);
      const fire = (px) => {
        G.phase = 'rally'; G.lastHit = 'me';
        G.sh.serveHold = false; G.sh.landed = false; G.sh.caught = false; G.sh.net = false;
        G.sh.x = 0; G.sh.y = 2.2; G.sh.z = 1.5; G.sh.vx = 0; G.sh.vy = 0; G.sh.vz = 3;
        S.P.x = px; S.P.z = -2.6;
        S.opp().onHit({ quality: 'good', kind: 'clear' });
        return S.aiTarget();
      };
      G.aiPattern = null;
      // (1) 가운데에 계속 서 있었던 유저 → 이제 한 번 1.6m 로 이동: pxEma ≈ 0.56 (camp 아님)
      for (let i = 0; i < 6; i++) fire(0);
      const fresh = fire(1.6);
      // (2) 1.6m 쪽에 계속 머무는 유저 → pxEma ≈ 1.6 (camp) → 반대를 더 확실히 노림
      for (let i = 0; i < 7; i++) fire(1.6);
      const camped = fire(1.6);
      return { fresh: { openW: fresh.openW, camp: fresh.camp, pxEma: fresh.pxEma, tx: fresh.tx }, camped: { openW: camped.openW, camp: camped.camp, pxEma: camped.pxEma, tx: camped.tx } };
    }""")
    check('E1 유저 치우침 패턴: 가운데에 있다가 처음 옆(1.6m)으로 갔을 때 openW 0.42 → 같은 쪽에 7타 연속 머물면 0.56 (campSide 보정 +0.22) · 두 경우 모두 반대쪽(-x) 타깃',
          abs(camp['fresh']['openW'] - 0.42) <= 0.03 and abs(camp['camped']['openW'] - 0.56) <= 0.03
          and camp['camped']['openW'] >= camp['fresh']['openW'] + 0.08 and camp['camped']['camp'] == 1 and camp['camped']['tx'] < 0 and camp['fresh']['tx'] < 0,
          camp)
    rst = pg.evaluate("""() => { const S = window.__SR; const before = S.G.aiPattern && S.G.aiPattern.pxEma; S.start({ diff: 'pro', view: '3p' }); S.step(0.2); return { before: before == null ? null : +before.toFixed(2), after: S.G.aiPattern }; }""")
    check('E2 새 경기 시작 시 AI 코트 운영 패턴 초기화(G.aiPattern = null)', rst['after'] is None, rst)

    # ---------- F. 실전 랠리에서 AI 빈 공간 사용 확인 ----------
    live = pg.evaluate("""() => {
      const S = window.__SR, G = S.G; const b = S.body();
      S.start({ diff: 'pro', view: '3p' });
      const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
      const seen = []; let lastT = null, frames = 0;
      for (let f = 0; f < 6000 && seen.length < 4; f++) {
        frames++;
        if (G.phase === 'over') S.start({ diff: 'pro', view: '3p' });
        if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
        if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
          const gd = S.guide();
          if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
          const rr = S.reach();
          if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) S.swing({ type: 'drive', power: 0.7, aim: 0.55 });
        }
        S.tick(1 / 60);
        const t = G.aiTarget;
        if (t && t !== lastT) { lastT = t; seen.push({ type: t.type, tx: t.tx, tz: t.tz, readK: t.readK, openW: t.openW, depthW: t.depthW, diff: t.diff }); }
      }
      return { frames, n: seen.length, seen };
    }""")
    types_seen = set(x['type'] for x in live['seen'])
    check('F1 실전 pro 랠리: AI 타구마다 빈 공간 판단값 기록(readK 0.62~0.72) · 여러 구질/타깃 · 랠리 진행',
          live['n'] >= 3 and all(0.62 - 0.01 <= x['readK'] <= 0.72 + 0.01 for x in live['seen']) and all(x['diff'] == 'pro' for x in live['seen'])
          and len(types_seen) >= 2,
          {'n': live['n'], 'types': sorted(types_seen), 'seen': live['seen']})

    check('F2 콘솔/페이지 예외 0', len(errs) == 0, errs[:3])
    b.close()

summary = {'version': 'v1.28.47', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
