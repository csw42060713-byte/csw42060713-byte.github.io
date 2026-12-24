"""v1.28.21 — 라켓 팔(armTestL)/비라켓 팔(armTestR) 목표 자세 탐색 + 현재 자세 실측.

  python3 test/_armopt12821.py cur       # 현재 자세의 팔 위치(몸 기준) 표
  python3 test/_armopt12821.py opt       # 목표(elbow/hand/rh) 로 좌표 하강 → downloads/v12821-armopt.json
  python3 test/_armopt12821.py optL      # 라켓 팔만
  python3 test/_armopt12821.py optR      # 비라켓 팔만
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9367
OUT = '/workspace/downloads'


JS_SETPOSE = r"""
window.__setPose = function (base, extra, n) {
  const S = window.__SR, b = S.body();
  const s2 = Object.assign({ speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34, prep: 0 }, base, extra || {});
  let pTime = null;
  if (base.swing) { const sw = b.swing(base.swing.type, { backhand: !!base.swing.bh }); pTime = base.swing.p * sw.dur; sw.t = pTime; if (base.scHold != null) b.scT = base.scHold; }
  for (let i = 0; i < n; i++) {
    if (i === 0 && !base.swing) b.swingState = null;
    b.update(1 / 60, s2);
    if (pTime != null && b.swingState) b.swingState.t = pTime;
    if (base.scHold != null) b.scT = base.scHold;
  }
}
"""

JS_POS = r"""() => {
  const S = window.__SR, b = S.body(), T = b.root.position.constructor, R = b.root;
  R.updateWorldMatrix(true, true);
  const wp = (o) => { const v = new T(); o.getWorldPosition(v); return [+(v.x - R.position.x).toFixed(3), +v.y.toFixed(3), +(v.z - R.position.z).toFixed(3)]; };
  const shA = wp(b.armL.shoulder), shB = wp(b.armR.shoulder);
  const yaw = Math.atan2(shB[0] - shA[0], shB[2] - shA[2]) * 57.2958;
  return {
    elbow: wp(b.armL.elbow), hand: wp(b.armL.hand), rh: wp(b.racketHead),
    elbowN: wp(b.armR.elbow), handN: wp(b.armR.hand),
    shRacket: shA, shOther: shB, shWorld: +(yaw + 90).toFixed(1),
    torsoY: +(b.torso.rotation.y * 57.3).toFixed(1), hipsY: +(b.hips.rotation.y * 57.3).toFixed(1),
    spineX: +(b.torso.rotation.x * 57.3).toFixed(1),
    armRsx: +(b.armL.shoulder.rotation.x).toFixed(2), armRsz: +(b.armL.shoulder.rotation.z).toFixed(2),
    armRsy: +(b.armL.shoulder.rotation.y).toFixed(2), armRex: +(b.armL.elbow.rotation.x).toFixed(2),
    armRwx: +(b.armL.hand.rotation.x).toFixed(2), armRwz: +(b.armL.hand.rotation.z).toFixed(2), armRwy: +(b.armL.hand.rotation.y).toFixed(2),
    armLsx: +(b.armR.shoulder.rotation.x).toFixed(2), armLsz: +(b.armR.shoulder.rotation.z).toFixed(2), armLex: +(b.armR.elbow.rotation.x).toFixed(2),
  };
}"""

# 라켓 팔 좌표 하강: [sx, sz, ex, sy, wr, roll, yaw]  (armTestL 은 sz 를 그대로 씀: shoulder.rotation.z = -sz)
JS_OPTL = r"""(args) => {
  const base = args.base, tgt = args.tgt, wts = args.wts || {el: 0.55, hand: 1.0, rh: 1.0};
  const S = window.__SR, b = S.body(), T = b.root.position.constructor, R = b.root;
  const lim = { sx: [-3.14, 0.5], sz: [-1.6, 1.6], ex: [-2.6, 0.0], sy: [-1.5, 1.5], wr: [-0.6, 2.0], roll: [-2.1, 1.6], yaw: [-1.3, 1.3] };
  __setPose(base, null, 60);
  const wp = (o) => { const v = new T(); o.getWorldPosition(v); return [v.x - R.position.x, v.y, v.z - R.position.z]; };
  const evalP = (c) => {
    __setPose(base, { armTestL: { sx: c.sx, sz: c.sz, ex: c.ex, sy: c.sy, wr: c.wr, roll: c.roll, yaw: c.yaw } }, 1);
    R.updateWorldMatrix(true, true);
    const el = wp(b.armL.elbow), ha = wp(b.armL.hand), rh = wp(b.racketHead);
    let e = 0; const dims = ['elbow', 'hand', 'rh'], pts = [el, ha, rh], w = [wts.el, wts.hand, wts.rh];
    for (let k = 0; k < 3; k++) {
      if (!tgt[dims[k]]) continue;
      const t = tgt[dims[k]];
      e += w[k] * ((pts[k][0] - t[0]) ** 2 + (pts[k][1] - t[1]) ** 2 + (pts[k][2] - t[2]) ** 2);
    }
    for (const k in lim) { if (c[k] < lim[k][0]) e += (lim[k][0] - c[k]) ** 2 * 4; if (c[k] > lim[k][1]) e += (c[k] - lim[k][1]) ** 2 * 4; }
    return { e, el, ha, rh };
  };
  let best = null, be = 1e9;
  const keys = ['sx', 'sz', 'ex', 'sy', 'wr', 'roll', 'yaw'];
  const fixed = args.fixed || {};
  for (let rs = 0; rs < 6; rs++) {
    const c0 = rs === 0 ? Object.assign({ sx: -2.5, sz: 0.7, ex: -0.8, sy: 0.0, wr: 1.0, roll: 0.2, yaw: 0.0 }, args.start || {}, fixed)
      : Object.assign({ sx: -1.4 - Math.random() * 1.6, sz: -0.8 + Math.random() * 1.9, ex: -Math.random() * 2.4, sy: -0.8 + Math.random() * 1.6, wr: Math.random() * 1.8, roll: -1.5 + Math.random() * 2.5, yaw: -0.8 + Math.random() * 1.6 }, fixed);
    let c = c0, ce = evalP(c).e, step = [0.5, 0.35, 0.4, 0.35, 0.4, 0.4, 0.4];
    for (let it = 0; it < 70; it++) {
      let improved = false;
      for (let d = 0; d < 7; d++) {
        if (keys[d] in fixed) continue;
        for (const sgn of [1, -1]) {
          const cc = Object.assign({}, c); cc[keys[d]] += sgn * step[d];
          cc[keys[d]] = Math.max(lim[keys[d]][0], Math.min(lim[keys[d]][1], cc[keys[d]]));
          const r = evalP(cc);
          if (r.e < ce - 1e-6) { ce = r.e; c = cc; improved = true; }
        }
      }
      if (!improved) { step = step.map((s) => s * 0.55); if (step[0] < 0.004) break; }
    }
    if (ce < be) { be = ce; best = c; }
  }
  const f = evalP(best);
  return { best, e: +be.toFixed(5), el: f.el.map(v => +v.toFixed(3)), ha: f.ha.map(v => +v.toFixed(3)), rh: f.rh.map(v => +v.toFixed(3)) };
}"""

# 비라켓 팔: [rx, rz, re] (armTestR: shoulder.rotation.x=rx, shoulder.rotation.z=rz, elbow.rotation.x=re) — 스무딩 있음
JS_OPTR = r"""(args) => {
  const base = args.base, tgt = args.tgt, wts = args.wts || {el: 0.55, hand: 1.0};
  const S = window.__SR, b = S.body(), T = b.root.position.constructor, R = b.root;
  const lim = { rx: [-3.14, 3.14], rz: [-1.8, 1.8], re: [-2.6, 0.3] };
  const wp = (o) => { const v = new T(); o.getWorldPosition(v); return [v.x - R.position.x, v.y, v.z - R.position.z]; };
  __setPose(base, null, 60);
  const evalP = (c) => {
    __setPose(base, { armTestR: { rx: c.rx, rz: c.rz, re: c.re } }, 40);
    R.updateWorldMatrix(true, true);
    const el = wp(b.armR.elbow), ha = wp(b.armR.hand);
    let e = 0; const dims = ['elbow', 'hand'], pts = [el, ha], w = [wts.el, wts.hand];
    for (let k = 0; k < 2; k++) {
      if (!tgt[dims[k]]) continue;
      const t = tgt[dims[k]];
      e += w[k] * ((pts[k][0] - t[0]) ** 2 + (pts[k][1] - t[1]) ** 2 + (pts[k][2] - t[2]) ** 2);
    }
    for (const k in lim) { if (c[k] < lim[k][0]) e += (lim[k][0] - c[k]) ** 2 * 4; if (c[k] > lim[k][1]) e += (c[k] - lim[k][1]) ** 2 * 4; }
    return { e, el, ha };
  };
  let best = null, be = 1e9;
  const keys = ['rx', 'rz', 're'];
  for (let rs = 0; rs < 6; rs++) {
    const c0 = rs === 0 ? Object.assign({ rx: -2.2, rz: 0.5, re: -0.5 }, args.start || {})
      : { rx: -3.14 + Math.random() * 6.28, rz: -1.2 + Math.random() * 2.4, re: -Math.random() * 2.2 };
    let c = c0, ce = evalP(c).e, step = [0.5, 0.4, 0.4];
    for (let it = 0; it < 60; it++) {
      let improved = false;
      for (let d = 0; d < 3; d++) {
        for (const sgn of [1, -1]) {
          const cc = Object.assign({}, c); cc[keys[d]] += sgn * step[d];
          cc[keys[d]] = Math.max(lim[keys[d]][0], Math.min(lim[keys[d]][1], cc[keys[d]]));
          const r = evalP(cc);
          if (r.e < ce - 1e-6) { ce = r.e; c = cc; improved = true; }
        }
      }
      if (!improved) { step = step.map((s) => s * 0.55); if (step[0] < 0.004) break; }
    }
    if (ce < be) { be = ce; best = c; }
  }
  const f = evalP(best);
  return { best, e: +be.toFixed(5), el: f.el.map(v => +v.toFixed(3)), ha: f.ha.map(v => +v.toFixed(3)) };
}"""


def pin(p, dur):
    return round(p - (1.0 / 60.0) / dur, 5)


def mkbase(ty, p, dur=None, bh=False, jump=None):
    if dur is None:
        dur = 0.56 if ty == 'jumpSmash' else (0.50 if ty == 'smash' else 0.46)
    st = dict(ready=1, crouch=0.2, swing=dict(type=ty, p=pin(p, dur), bh=bh), scHold=round(p * dur, 4))
    if jump is not None:
        st['jump'] = jump[0]; st['jumpVy'] = jump[1]
    return st


TARGETS_L = {
    'smA': dict(base=mkbase('smash', 0.30), fixed=dict(yaw=0.30), tgt=dict(elbow=[-0.29, 1.31, -0.25], hand=[-0.29, 1.55, -0.32], rh=[-0.30, 1.95, -0.62])),
    'smD': dict(base=mkbase('smash', 0.42), fixed=dict(yaw=0.45), tgt=dict(elbow=[-0.20, 1.52, 0.10], hand=[-0.30, 1.52, -0.18], rh=[-0.28, 1.28, -0.66])),
    'smH': dict(base=mkbase('smash', 0.62), fixed=dict(yaw=-0.05), tgt=dict(elbow=[-0.28, 1.42, 0.42], hand=[-0.36, 1.64, 0.50], rh=[-0.48, 2.12, 0.66])),
    'smF': dict(base=mkbase('smash', 0.74), fixed=dict(yaw=-0.15), tgt=dict(elbow=[0.05, 0.92, 0.35], hand=[0.26, 0.86, 0.36], rh=[0.48, 0.78, 0.50])),
    'jsmA': dict(base=dict(mkbase('jumpSmash', 0.30), jump=0.42, jumpVy=0.4), tgt=dict(elbow=[-0.29, 1.71, -0.25], hand=[-0.29, 1.95, -0.32], rh=[-0.30, 2.35, -0.62])),
    'jsmH': dict(base=dict(mkbase('jumpSmash', 0.62), jump=0.62, jumpVy=-0.6), tgt=dict(elbow=[-0.20, 1.87, 0.42], hand=[-0.30, 2.12, 0.50], rh=[-0.42, 2.54, 0.62])),
    'clrA': dict(base=mkbase('clear', 0.30), fixed=dict(roll=0.7, yaw=0.30), tgt=dict(elbow=[-0.30, 1.34, -0.22], hand=[-0.34, 1.60, -0.30], rh=[-0.38, 1.96, -0.64])),
    'clrD': dict(base=mkbase('clear', 0.42), fixed=dict(yaw=0.45), tgt=dict(elbow=[-0.24, 1.50, 0.08], hand=[-0.31, 1.50, -0.16], rh=[-0.30, 1.30, -0.62])),
    'clrH': dict(base=mkbase('clear', 0.62), fixed=dict(roll=0.5, yaw=-0.05), tgt=dict(elbow=[-0.28, 1.46, 0.44], hand=[-0.35, 1.68, 0.52], rh=[-0.45, 2.20, 0.60])),
    'clrF': dict(base=mkbase('clear', 0.74), fixed=dict(yaw=-0.15), tgt=dict(elbow=[0.0, 1.06, 0.50], hand=[0.08, 1.10, 0.70], rh=[0.12, 1.55, 1.05])),
    'dropA': dict(base=mkbase('drop', 0.28), fixed=dict(yaw=0.30), tgt=dict(elbow=[-0.30, 1.32, -0.22], hand=[-0.34, 1.58, -0.30], rh=[-0.38, 1.94, -0.62])),
    'dropD': dict(base=mkbase('drop', 0.40), fixed=dict(yaw=0.45), tgt=dict(elbow=[-0.24, 1.48, 0.08], hand=[-0.31, 1.48, -0.16], rh=[-0.30, 1.30, -0.60])),
    'dropH': dict(base=mkbase('drop', 0.60), fixed=dict(yaw=-0.05), tgt=dict(elbow=[-0.27, 1.45, 0.46], hand=[-0.34, 1.67, 0.53], rh=[-0.46, 2.14, 0.68])),
    'dropF': dict(base=mkbase('drop', 0.74), fixed=dict(yaw=-0.15), tgt=dict(elbow=[-0.12, 1.02, 0.40], hand=[-0.05, 1.02, 0.58], rh=[0.0, 1.35, 0.92])),
    'bhclrA': dict(base=mkbase('clear', 0.30, bh=True), fixed=dict(yaw=-0.14), tgt=dict(elbow=[0.06, 1.42, 0.34], hand=[0.16, 1.62, 0.40], rh=[0.36, 1.92, 0.10])),
    'bhclrH': dict(base=mkbase('clear', 0.62, bh=True), fixed=dict(yaw=0.11), tgt=dict(elbow=[0.13, 1.49, 0.35], hand=[0.14, 1.74, 0.45], rh=[0.24, 2.24, 0.50])),
    'bhsmA': dict(base=mkbase('smash', 0.30, bh=True), fixed=dict(yaw=-0.14), tgt=dict(elbow=[0.06, 1.42, 0.34], hand=[0.16, 1.62, 0.40], rh=[0.36, 1.92, 0.10])),
    'bhsmH': dict(base=mkbase('smash', 0.62, bh=True), fixed=dict(yaw=0.11), tgt=dict(elbow=[0.15, 1.51, 0.35], hand=[0.17, 1.77, 0.45], rh=[0.28, 2.27, 0.50])),
}
TARGETS_R = {
    'smA_N': dict(base=mkbase('smash', 0.30), tgt=dict(elbow=[0.17, 1.43, 0.21], hand=[0.16, 1.66, 0.32])),
    'clrA_N': dict(base=mkbase('clear', 0.30), tgt=dict(elbow=[0.17, 1.43, 0.21], hand=[0.16, 1.66, 0.32])),
    'dropA_N': dict(base=mkbase('drop', 0.28), tgt=dict(elbow=[0.17, 1.43, 0.21], hand=[0.16, 1.66, 0.32])),
}

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'cur'
    with sync_playwright() as p:
        P.serve(PORT)
        br = P.launch(p)
        pg = P.page(br, 'http://127.0.0.1:%d/?test=1&nc=armopt' % PORT, w=390, h=560)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
        pg.evaluate(JS_SETPOSE + "\n;0")
        out = {}
        if mode == 'cur':
            for nm, tg in list(TARGETS_L.items()):
                pg.evaluate("(o) => window.__SR.poseLab(o, 70)", tg['base'])
                r = pg.evaluate(JS_POS)
                print('%-7s elbow %s hand %s rh %s' % (nm, r['elbow'], r['hand'], r['rh']))
                print('        elbowN %s handN %s | shWorld %.1f torsoY %.1f hipsY %.1f spineX %.1f' % (r['elbowN'], r['handN'], r['shWorld'], r['torsoY'], r['hipsY'], r['spineX']))
        else:
            only = sys.argv[2:] if len(sys.argv) > 2 else None
            if mode in ('opt', 'optL'):
                for nm, tg in TARGETS_L.items():
                    if only and nm not in only: continue
                    r = pg.evaluate(JS_OPTL, tg)
                    print('%-7s e=%.4f best=%s' % (nm, r['e'], {k: round(v, 2) for k, v in r['best'].items()}))
                    print('        -> elbow %s hand %s rh %s' % (r['el'], r['ha'], r['rh']))
                    out[nm] = r
            if mode in ('opt', 'optR'):
                for nm, tg in TARGETS_R.items():
                    if only and nm not in only: continue
                    r = pg.evaluate(JS_OPTL, tg)
                    print('%-8s e=%.4f best=%s' % (nm, r['e'], {k: round(v, 2) for k, v in r['best'].items()}))
                    print('        -> elbow %s hand %s' % (r['el'], r['ha']))
                    out[nm] = r
            json.dump(out, open(OUT + '/v12821-armopt.json', 'w'), indent=1)
        br.close()


if __name__ == '__main__':
    main()
