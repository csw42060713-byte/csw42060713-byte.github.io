"""v1.28.8 — 반바지 통(legShort)과 허벅지(thigh) 메시 관통 실측.

샤세(좌·우 전 프레임) · 대각 런지(양쪽 전 프레임: 진입+복귀) · 주요 정지 자세에서
  - 축 정렬도(반바지 통 축 · 허벅지 축 내적)
  - 중심 어긋남(|반바지 통 원점 - 고관절 원점|)
  - 허벅지 꼭짓점 중 반바지 통 바깥으로 나온 것의 최대 깊이(관통, m)
를 기록합니다.

  python3 test/_shorts1288.py [--json out.json]
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9305

HELP_JS = r"""
  window.__shortsProbe = () => {
    const b = window.__SR.body();
    const out = {};
    const measure = (key) => {
      const leg = key === 'L' ? b.legL : b.legR;
      const hip = leg.hip, slv = leg.shortSleeve;
      const thigh = hip.children[0];
      const mesh = slv.children[0];
      b.root.updateWorldMatrix(true, true);
      // 반바지 통: y(로컬)별 최대 반지름
      const sg = mesh.geometry.attributes.position;
      const prof = new Map();
      let yMin = 1e9, yMax = -1e9;
      for (let i = 0; i < sg.count; i++) {
        const y = sg.getY(i), r = Math.hypot(sg.getX(i), sg.getZ(i));
        const k = Math.round(y * 200) / 200;
        if (!prof.has(k) || prof.get(k) < r) prof.set(k, r);
        if (y < yMin) yMin = y;
        if (y > yMax) yMax = y;
      }
      const ys = Array.from(prof.keys()).sort((a, c) => a - c);
      const rAt = (y) => {
        if (y < ys[0] || y > ys[ys.length - 1]) return -1;
        let best = 0, bd = 1e9;
        for (const k of ys) { const d = Math.abs(k - y); if (d < bd) { bd = d; best = prof.get(k); } }
        return best;
      };
      // 축 정렬: 각 그룹의 월드 +Y 축
      const ax = (o) => {
        const e = o.matrixWorld.elements;
        const x = e[4], y = e[5], z = e[6], l = Math.hypot(x, y, z);
        return [x / l, y / l, z / l];
      };
      const a1 = ax(hip), a2 = ax(slv);
      const dot = a1[0] * a2[0] + a1[1] * a2[1] + a1[2] * a2[2];
      // 원점 거리
      const p1 = hip.getWorldPosition(new hip.position.constructor());
      const p2 = slv.getWorldPosition(new hip.position.constructor());
      const off = Math.hypot(p1.x - p2.x, p1.y - p2.y, p1.z - p2.z);
      // 허벅지 꼭짓점을 반바지 통 로컬로 보내 관통 측정
      const tg = thigh.geometry.attributes.position;
      let pen = 0, outN = 0, insideN = 0;
      for (let i = 0; i < tg.count; i++) {
        const v = new hip.position.constructor(tg.getX(i), tg.getY(i), tg.getZ(i));
        thigh.localToWorld(v);
        slv.worldToLocal(v);
        const r = Math.hypot(v.x, v.z);
        const rs = rAt(v.y);
        if (rs < 0) continue;
        insideN++;
        if (r > rs + 0.0005) { outN++; if (r - rs > pen) pen = r - rs; }
      }
      out[key] = { dot: +dot.toFixed(4), off: +off.toFixed(4), pen: +pen.toFixed(4), outVerts: outN, inVerts: insideN };
    };
    measure('L'); measure('R');
    return out;
  };
"""


def summarize(frames, label):
    """frames: list of {shorts:{L:{dot,off,pen,outVerts},R:{...}}}"""
    m = {'frames': len(frames), 'dotMin': 1.0, 'offMax': 0.0, 'penMax': 0.0, 'framesPen': 0}
    for f in frames:
        for k in ('L', 'R'):
            s = f['shorts'][k]
            m['dotMin'] = min(m['dotMin'], s['dot'])
            m['offMax'] = max(m['offMax'], s['off'])
            m['penMax'] = max(m['penMax'], s['pen'])
        if max(f['shorts']['L']['pen'], f['shorts']['R']['pen']) > 0.0005:
            m['framesPen'] += 1
    for k in ('dotMin', 'offMax', 'penMax'):
        m[k] = round(m[k], 4)
    print(label, json.dumps(m, ensure_ascii=False))
    return m


CHASSE_JS = r"""([d, secs]) => {
  const S = window.__SR, b = S.body();
  S.input.move.x = d; S.input.move.y = 0;
  b.ik.dirX = -d; b.ik.dirZ = 0; b.ik.last = ''; b.ik.init = false; b.ik.spdS = 0;
  const out = [];
  const n = Math.round(secs * 60);
  for (let i = 0; i < n; i++) { S.tick(1 / 60); out.push({ i, shorts: window.__shortsProbe() }); }
  S.input.move.x = 0; S.input.move.y = 0;
  for (let j = 0; j < 42; j++) { S.tick(1 / 60); out.push({ i: n + j, shorts: window.__shortsProbe() }); }
  return out;
}"""

LUNGE_JS = r"""([mx, my, holdS, recS]) => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -1.45 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0;
  S.P.lunge = 0; S.P.stepKind = ''; S.P.smx = 0; S.P.smz = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0;
  S.input.move.x = mx; S.input.move.y = my;
  const out = [];
  const n1 = Math.round(holdS * 60), n2 = Math.round(recS * 60);
  for (let i = 0; i < n1; i++) { S.tick(1 / 60); out.push({ i, ph: 'go', shorts: window.__shortsProbe() }); }
  S.input.move.x = 0; S.input.move.y = 0;
  S.tick(1 / 60);
  S.P.lunge = Math.max(S.P.lunge || 0, 0.85); S.P.recoverT = 0.75;
  out.push({ i: n1, ph: 'hit', shorts: window.__shortsProbe() });
  for (let j = 1; j <= n2; j++) { S.tick(1 / 60); out.push({ i: n1 + j, ph: 'rec', shorts: window.__shortsProbe() }); }
  return out;
}"""

POSES_JS = r"""() => {
  const S = window.__SR, out = [];
  const shots = [
    ['ready', (seed) => seed({}), 70],
    ['defend', (seed) => seed({ defend: 1, crouch: 0.5 }), 70],
    ['recv', (seed) => seed({ recv: 1 }), 70],
    ['serve', (seed) => seed({ serveHold: true }), 70],
    ['lungePose', (seed) => seed({ lunge: 0.9, stepKind: 'lunge' }), 70],
    ['dropPose', (seed) => seed({ swing: { type: 'drop', p: 0.6 } }), 60],
    ['smashPose', (seed) => seed({ swing: { type: 'smash', p: 0.62 } }), 60],
    ['clearPose', (seed) => seed({ swing: { type: 'clear', p: 0.62 } }), 60],
    ['underPose', (seed) => seed({ swing: { type: 'under', p: 0.62 } }), 60],
  ];
  for (const [name, fn, n] of shots) {
    fn((st) => S.poseLab(st, n));
    out.push({ name, shorts: window.__shortsProbe() });
  }
  return out;
}"""


def main():
    outj = None
    if '--json' in sys.argv:
        outj = sys.argv[sys.argv.index('--json') + 1]
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=shorts1288' % PORT)
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        pg.evaluate("() => { " + HELP_JS.replace("window.__shortsProbe = ", "window.__shortsProbe = ") + " }")
        res = {}
        for name, d in (('chasseR', 1), ('chasseL', -1)):
            pg.evaluate("() => { const S = window.__SR; S.pos(0, -1.2); S.step(0.25); }")
            res[name] = summarize(pg.evaluate(CHASSE_JS, [d, 0.95]), name)
        for name, mx, my in (('lungeBH', -0.70, -0.70), ('lungeFH', 0.70, -0.70)):
            res[name] = summarize(pg.evaluate(LUNGE_JS, [mx, my, 0.32, 1.30]), name)
        poses = pg.evaluate(POSES_JS)
        for it in poses:
            s = it['shorts']
            print('pose', it['name'], 'dot', min(s['L']['dot'], s['R']['dot']), 'off', max(s['L']['off'], s['R']['off']),
                  'pen', max(s['L']['pen'], s['R']['pen']), 'outVerts', s['L']['outVerts'] + s['R']['outVerts'])
        print('errors', errs)
        if outj:
            json.dump({'summary': res, 'poses': poses}, open(outj, 'w'))
        b.close()


if __name__ == '__main__':
    main()
