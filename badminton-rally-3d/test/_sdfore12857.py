import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9471)
JS_H = """(c) => { const S = window.__SR;
  S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: 1 }, 120);
  const R = S.body().root;
  const v3 = (o) => { const m = o.matrixWorld.elements; return [m[12] - R.position.x, m[13], m[14] - R.position.z]; };
  const tgt = c.hand; let best = null; const rnd = (a,b) => a + Math.random()*(b-a);
  for (let i = 0; i < c.n; i++) {
    const sx = rnd(c.sx[0], c.sx[1]), sy = rnd(c.sy[0], c.sy[1]), sz = rnd(c.sz[0], c.sz[1]), ex = rnd(c.ex[0], c.ex[1]);
    S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: 1, armTestL: { sx: sx, sz: sz, sy: sy, ex: ex, wr: 0.2, roll: 2.0, yaw: -0.46 } }, 1);
    const b = S.body(); R.updateMatrixWorld(true); const h = v3(b.armL.hand);
    const d = Math.hypot(h[0]-tgt[0], h[1]-tgt[1], h[2]-tgt[2]);
    if (!best || d < best.d) best = { d:+d.toFixed(3), sx:+sx.toFixed(2), sz:+sz.toFixed(2), sy:+sy.toFixed(2), ex:+ex.toFixed(2), hand: h.map(v=>+v.toFixed(2)) };
  } return best; }"""
JS_W = """(c) => { const S = window.__SR;
  S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: 1 }, 120);
  const R = S.body().root;
  const v3 = (o) => { const m = o.matrixWorld.elements; return [m[12] - R.position.x, m[13], m[14] - R.position.z]; };
  const td = c.tdir; const tn = Math.hypot(...td); const tx=td[0]/tn, ty=td[1]/tn, tz=td[2]/tn;
  const tnor = c.tnor; const nn = Math.hypot(...tnor);
  let best = null;
  const rng = (a,b,st) => { const r=[]; for (let v=a; v<=b+1e-6; v+=st) r.push(+v.toFixed(3)); return r; };
  for (const wr of rng(-1.2, 1.6, 0.2)) for (const roll of rng(-3.0, 3.0, 0.25)) for (const yaw of rng(c.yaw-0.35, c.yaw+0.35, 0.15)) {
    S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: 1, armTestL: { sx: c.sx, sz: c.sz, sy: c.sy, ex: c.ex, wr: wr, roll: roll, yaw: yaw } }, 1);
    const b = S.body(); R.updateMatrixWorld(true); const hd = v3(b.armL.hand), rh = v3(b.racketHead);
    const d = [rh[0]-hd[0], rh[1]-hd[1], rh[2]-hd[2]]; const dn = Math.hypot(...d);
    const aDir = (d[0]*tx + d[1]*ty + d[2]*tz)/dn;
    const g = b.racketPivot.children[0]; g.updateWorldMatrix(true, false); const e = g.matrixWorld.elements; const n=[e[8],e[9],e[10]]; const ln=Math.hypot(...n);
    const aNor = (n[0]*tnor[0] + n[1]*tnor[1] + n[2]*tnor[2])/(ln*nn);
    const s = aDir*0.6 + aNor*0.4;
    if (!best || s > best.score) best = { score:+s.toFixed(3), wr, roll, yaw:+yaw.toFixed(2), aDir:+aDir.toFixed(2), aNor:+aNor.toFixed(2), hand: hd.map(v=>+v.toFixed(2)), head: rh.map(v=>+v.toFixed(2)) };
  } return best; }"""
with sync_playwright() as p:
    br = P.launch(p); errs=[]
    pg = P.page(br, 'http://127.0.0.1:9471/?test=1&nc=x', 390, 844, errs, tag='t')
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3); }")
    h = pg.evaluate(JS_H, {'hand': [-0.86, 0.70, 0.20], 'n': 1500, 'sx': [-1.8, 0.3], 'sy': [-1.0, 1.2], 'sz': [-1.0, 1.4], 'ex': [-1.2, 0.2]})
    print('fore hand', json.dumps(h))
    w = pg.evaluate(JS_W, {'sx': h['sx'], 'sz': h['sz'], 'sy': h['sy'], 'ex': h['ex'], 'tdir': [-0.42, 0.48, 0.62], 'tnor': [0, 0.45, 0.89], 'yaw': -0.46})
    print('fore wrist', json.dumps(w))
    br.close()
