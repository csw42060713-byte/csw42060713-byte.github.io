# -*- coding: utf-8 -*-
"""v1.28.38 AI 빈 공간 공격 판단 프로브 — 난이도별로 상대가 치우쳤을 때 타깃 방향 통계."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9442

JS = """(o) => {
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
    const t = S.aiTarget();
    rows.push(t);
  }
  const n = rows.length;
  const opp = rows.filter((r) => Math.sign(r.tx) === -Math.sign(o.px) && Math.abs(r.tx) > 0.4).length;
  const meanTx = rows.reduce((a, r) => a + r.tx, 0) / n;
  const meanTz = rows.reduce((a, r) => a + r.tz, 0) / n;
  const meanOpenW = rows.reduce((a, r) => a + r.openW, 0) / n;
  const meanRead = rows.reduce((a, r) => a + (r.readK || 0), 0) / n;
  const meanDepthW = rows.reduce((a, r) => a + (r.depthW || 0), 0) / n;
  return { diff: o.diff, kind: o.kind, px: o.px, pz: o.pz, n, oppFrac: +(opp / n).toFixed(3), meanTx: +meanTx.toFixed(2), meanTz: +meanTz.toFixed(2),
    openW: +meanOpenW.toFixed(2), readK: +meanRead.toFixed(2), depthW: +meanDepthW.toFixed(2), sample: rows.slice(0, 3) };
}"""

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    errs = []
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=ai38' % PORT, errs=errs)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.3); }")
    for kind in ('clear', 'smash', 'drop'):
        for diff in ('rookie', 'mid', 'pro', 'elite'):
            r = pg.evaluate(JS, {'diff': diff, 'kind': kind, 'px': 2.2, 'pz': -2.6, 'n': 80, 'resetPat': True})
            print('SIDE', kind, json.dumps(r, ensure_ascii=False))
    for diff in ('rookie', 'pro'):
        r = pg.evaluate(JS, {'diff': diff, 'kind': 'clear', 'px': 0.0, 'pz': -2.6, 'n': 80, 'resetPat': True})
        print('CENTER', 'clear', json.dumps({k: r[k] for k in ('diff', 'oppFrac', 'meanTx', 'meanTz', 'openW')}, ensure_ascii=False))
    for diff in ('rookie', 'pro'):
        r = pg.evaluate(JS, {'diff': diff, 'kind': 'clear', 'px': 0.5, 'pz': -5.0, 'n': 80, 'resetPat': True})
        print('REAR', 'clear', json.dumps({k: r[k] for k in ('diff', 'meanTz', 'depthW')}, ensure_ascii=False))
        r2 = pg.evaluate(JS, {'diff': diff, 'kind': 'clear', 'px': 0.5, 'pz': -1.5, 'n': 80, 'resetPat': True})
        print('FRONT', 'clear', json.dumps({k: r2[k] for k in ('diff', 'meanTz', 'depthW')}, ensure_ascii=False))
    # 패턴(camp): 같은 쪽에 계속 서 있으면 반대를 더 노리는지
    for diff in ('pro',):
        r = pg.evaluate(JS, {'diff': diff, 'kind': 'clear', 'px': 1.6, 'pz': -2.6, 'n': 60, 'resetPat': False})
        print('CAMP-PRO', json.dumps({k: r[k] for k in ('diff', 'oppFrac', 'meanTx', 'openW')}, ensure_ascii=False))
        r = pg.evaluate(JS, {'diff': diff, 'kind': 'drop', 'px': 1.6, 'pz': -2.6, 'n': 60, 'resetPat': True})
        print('NOCAMP-PRO drop', json.dumps({k: r[k] for k in ('diff', 'oppFrac', 'meanTx', 'openW')}, ensure_ascii=False))
    print('ERRS', errs[:5])
    b.close()
