import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9469
P.serve(PORT)
with sync_playwright() as p:
    br = P.launch(p); errs=[]
    pg = P.page(br, 'http://127.0.0.1:9469/?test=1&nc=w', 390, 844, errs, tag='w')
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3); }")
    r = pg.evaluate("""(c) => {
      const S = window.__SR;
      S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: c.dir }, 120);
      const R = S.body().root;
      const v3 = (o) => { const m = o.matrixWorld.elements; return [m[12] - R.position.x, m[13], m[14] - R.position.z]; };
      const td = c.tdir; const tn = Math.hypot(...td); const tx = td[0]/tn, ty = td[1]/tn, tz = td[2]/tn;
      const tnor = c.tnor || [0,0.4,0.9]; const nn = Math.hypot(...tnor);
      let best = null;
      const rng = (a,b,st) => { const r=[]; for (let v=a; v<=b+1e-6; v+=st) r.push(+v.toFixed(3)); return r; };
      for (const wr of rng(-1.2, 1.6, 0.2)) for (const roll of rng(-3.0, 3.0, 0.25)) for (const yaw of rng(c.yaw-0.3, c.yaw+0.3, 0.15)) {
        S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: c.dir,
          armTestL: { sx: c.sx, sz: c.sz, sy: c.sy, ex: c.ex, wr: wr, roll: roll, yaw: yaw } }, 1);
        const b = S.body(); R.updateMatrixWorld(true);
        const hd = v3(b.armL.hand), rh = v3(b.racketHead);
        const d = [rh[0]-hd[0], rh[1]-hd[1], rh[2]-hd[2]]; const dn = Math.hypot(...d);
        const aDir = (d[0]*tx + d[1]*ty + d[2]*tz)/dn;
        const g = b.racketPivot.children[0]; g.updateWorldMatrix(true, false);
        const e = g.matrixWorld.elements; const n = [e[8], e[9], e[10]]; const ln = Math.hypot(...n);
        const aNor = (n[0]*tnor[0] + n[1]*tnor[1] + n[2]*tnor[2])/(ln*nn);
        const s = aDir*0.6 + aNor*0.4;
        if (!best || s > best.score) best = { score:+s.toFixed(3), wr, roll, yaw:+yaw.toFixed(2), aDir:+aDir.toFixed(2), aNor:+aNor.toFixed(2), hand: hd.map(v=>+v.toFixed(2)), head: rh.map(v=>+v.toFixed(2)) };
      }
      return best; }""", {'dir': -1, 'sx': -1.56, 'sz': -0.70, 'sy': 0.16, 'ex': -0.06, 'tdir': [0.49, 0.50, 0.74], 'tnor': [0, 0.45, 0.89], 'yaw': 0.04})
    print('back wrist', json.dumps(r))
    # forehand check (current values) for reference
    r2 = pg.evaluate("""(c) => { const S = window.__SR;
      S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: c.dir }, 120);
      const R = S.body().root; const v3 = (o) => { const m = o.matrixWorld.elements; return [+(m[12] - R.position.x).toFixed(2), +m[13].toFixed(2), +m[14].toFixed(2) - 0]; };
      const b = S.body(); R.updateMatrixWorld(true);
      const g = b.racketPivot.children[0]; g.updateWorldMatrix(true, false); const e = g.matrixWorld.elements; const n=[e[8],e[9],e[10]]; const ln=Math.hypot(...n);
      return { hand: v3(b.armL.hand), head: v3(b.racketHead), n: n.map(v=>+(v/ln).toFixed(2)) }; }""", {'dir': 1})
    print('fore cur', json.dumps(r2))
    r3 = pg.evaluate("""(c) => {
      const S = window.__SR;
      S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: c.dir }, 120);
      const R = S.body().root;
      const v3 = (o) => { const m = o.matrixWorld.elements; return [m[12] - R.position.x, m[13], m[14] - R.position.z]; };
      const td = c.tdir; const tn = Math.hypot(...td); const tx = td[0]/tn, ty = td[1]/tn, tz = td[2]/tn;
      const tnor = c.tnor; const nn = Math.hypot(...tnor);
      let best = null;
      const rng = (a,b,st) => { const r=[]; for (let v=a; v<=b+1e-6; v+=st) r.push(+v.toFixed(3)); return r; };
      for (const wr of rng(-1.2, 1.6, 0.2)) for (const roll of rng(-3.0, 3.0, 0.25)) for (const yaw of rng(c.yaw-0.3, c.yaw+0.3, 0.15)) {
        S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: c.dir,
          armTestL: { sx: c.sx, sz: c.sz, sy: c.sy, ex: c.ex, wr: wr, roll: roll, yaw: yaw } }, 1);
        const b = S.body(); R.updateMatrixWorld(true);
        const hd = v3(b.armL.hand), rh = v3(b.racketHead);
        const d = [rh[0]-hd[0], rh[1]-hd[1], rh[2]-hd[2]]; const dn = Math.hypot(...d);
        const aDir = (d[0]*tx + d[1]*ty + d[2]*tz)/dn;
        const g = b.racketPivot.children[0]; g.updateWorldMatrix(true, false);
        const e = g.matrixWorld.elements; const n = [e[8], e[9], e[10]]; const ln = Math.hypot(...n);
        const aNor = (n[0]*tnor[0] + n[1]*tnor[1] + n[2]*tnor[2])/(ln*nn);
        const s = aDir*0.6 + aNor*0.4;
        if (!best || s > best.score) best = { score:+s.toFixed(3), wr, roll, yaw:+yaw.toFixed(2), aDir:+aDir.toFixed(2), aNor:+aNor.toFixed(2), hand: hd.map(v=>+v.toFixed(2)), head: rh.map(v=>+v.toFixed(2)) };
      }
      return best; }""", {'dir': 1, 'sx': -0.94, 'sz': 0.56, 'sy': 0.38, 'ex': -0.18, 'tdir': [-0.49, 0.50, 0.74], 'tnor': [0, 0.45, 0.89], 'yaw': -0.16})
    print('fore wrist', json.dumps(r3))
    print('errs', errs[:3])
    br.close()
