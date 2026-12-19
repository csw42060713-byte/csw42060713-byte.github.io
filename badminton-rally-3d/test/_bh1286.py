"""v1.28.6 — 백핸드 드롭·스매시 자세 실측(poseLab).

  python3 test/_bh1286.py [--json out.json]
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9298

CASES = []
for shot in ('drop', 'smash'):
    for bh in (0, 1):
        for p in (0.30, 0.42, 0.55, 0.62, 0.72, 0.84, 0.94):
            CASES.append(('%s-%s-p%02d' % ('bh' if bh else 'fh', shot, round(p * 100)), shot, bh, p))

JS = """(o) => {
  const S = window.__SR;
  const r = S.poseLab({ ready: 1, crouch: 0.2, swing: { type: o.type, p: o.p, bh: !!o.bh }, scHold: o.p * (o.type === 'smash' ? 0.5 : 0.46) }, 70);
  const b = S.body();
  return Object.assign({}, r, {
    armYaw: +(b.armYaw || 0).toFixed(3), racketYaw: +(b.racketYaw || 0).toFixed(3),
    armLroll: +b.armL.hand.rotation.z.toFixed(3), armLyaw: +b.armL.hand.rotation.y.toFixed(3),
    elbowL: +b.armL.elbow.rotation.x.toFixed(3), shoulderLx: +b.armL.shoulder.rotation.x.toFixed(3),
    shoulderLz: +b.armL.shoulder.rotation.z.toFixed(3), shoulderLy: +b.armL.shoulder.rotation.y.toFixed(3),
    wristL: +b.armL.hand.rotation.x.toFixed(3),
  });
}"""


def main():
    outj = None
    if '--json' in sys.argv:
        outj = sys.argv[sys.argv.index('--json') + 1]
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=bh1286' % PORT)
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        out = {}
        for name, shot, bh, p in CASES:
            out[name] = pg.evaluate(JS, {'type': shot, 'bh': bh, 'p': p})
        print('errors', errs)
        if outj:
            with open(outj, 'w') as f:
                json.dump(out, f)
        for name in out:
            r = out[name]
            print(name, 'torsoY', r['torsoY'], 'pelvis', r['pelvis'],
                  'sh', [r['shoulderLx'], r['shoulderLz'], r['shoulderLy']], 'ex', r['elbowL'], 'wr', r['wristL'],
                  'roll', r['armLroll'], 'byw', r['armLyaw'],
                  'racket', r['racketHead'], 'hand', r['hand'][0] if isinstance(r['hand'], list) else r['hand'])
        b.close()


if __name__ == '__main__':
    main()
