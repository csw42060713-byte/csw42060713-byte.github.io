"""프레임 비용 측정 — 게임 스텝(JS) / 렌더 각각 ms, 스파이크(최대·p95), 드로우콜

  python3 test/_perf1282.py
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9293
P.serve(PORT)
JS = """() => {
  const S = window.__SR, out = {};
  S.start({ diff: 'mid', view: '3p' });
  for (let i = 0; i < 120; i++) S.step(1 / 60);
  const stepMs = [];
  const t0 = performance.now();
  for (let i = 0; i < 600; i++) {
    const a = performance.now();
    S.step(1 / 60);
    stepMs.push(performance.now() - a);
    if (i === 300) { try { S.setupRally({ shots: 6, px: 0, pz: -2.2 }); } catch (e) {} }
  }
  const total = performance.now() - t0;
  stepMs.sort((a, b) => a - b);
  out.step = { avg: +(total / 600).toFixed(3), p50: +stepMs[300].toFixed(3), p95: +stepMs[570].toFixed(3), max: +stepMs[599].toFixed(3) };
  const renMs = [];
  for (let i = 0; i < 120; i++) {
    const a = performance.now();
    S.render();
    renMs.push(performance.now() - a);
  }
  renMs.sort((a, b) => a - b);
  out.render = { p50: +renMs[60].toFixed(2), p95: +renMs[114].toFixed(2), max: +renMs[119].toFixed(2) };
  out.info = S.perf ? S.perf() : null;
  out.pace = S.pace ? S.pace() : null;
  out.trail = { sh: S.fx ? null : null };
  return out;
}"""
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=perf1282' % PORT, w=390, h=844)
    r = pg.evaluate(JS)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    b.close()
