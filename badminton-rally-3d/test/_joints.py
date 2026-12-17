import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9226
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=jp' % PORT

JS = """() => {
  const S = window.__SR, b = S.body(), R = b.root;
  const three = b.root.position.constructor;  // Vector3
  const wp = (o) => { const v = new three(); o.getWorldPosition(v); return [+(v.x - R.position.x).toFixed(2), +v.y.toFixed(2), +(v.z - R.position.z).toFixed(2)]; };
  const joints = {};
  const pick = [['hips', b.hips], ['torso', b.torso], ['head', b.head], ['hipsRoot', b.hips]]; 
  for (const [n, o] of pick) if (o && o.isObject3D) joints[n] = wp(o);
  const sub = {};
  for (const n of ['armL','armR','legL','legR']) {
    const o = b[n]; if (!o) continue;
    sub[n] = {};
    for (const k of Object.keys(o)) { const c = o[k]; if (c && c.isObject3D) sub[n][k] = wp(c); }
  }
  return { y: +R.position.y.toFixed(3), rot: [+R.rotation.x.toFixed(3), +R.rotation.y.toFixed(3), +R.rotation.z.toFixed(3)],
    bodyY: +b.body.position.y.toFixed(3), crouch: b.crouch, scT: b.scT, phase: b.phase,
    joints, sub, racketHead: b.racketHead ? wp(b.racketHead) : null,
    racketPivot: b.racketPivot ? wp(b.racketPivot) : null };
}"""

with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE)
    d = P.TickDriver(pg)
    pg.click('#start-btn'); d.tick(20)
    for case in ({'ready': 1, 'crouch': 0.12}, {'ready': 1, 'crouch': 0.3, 'recv': 1}, {'ready': 1, 'crouch': 0.5, 'defend': 1}):
        pg.evaluate("(o) => window.__SR.poseLab(o, 60)", case)
        print(json.dumps(case, ensure_ascii=False), json.dumps(pg.evaluate(JS), ensure_ascii=False))
    b.close()
