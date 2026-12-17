import json, os, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9218
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=probe' % PORT
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE)
    d = P.TickDriver(pg)
    pg.click('#start-btn'); d.tick(40)
    out = pg.evaluate("""() => {
      const S = window.__SR;
      const cands = { fx: S.fx, skid: S.skid, ind: S.ind, stick: S.stick, body: S.body(), rig: S.rig };
      const keys = {};
      for (const k of Object.keys(cands)) keys[k] = cands[k] ? Object.keys(cands[k]).slice(0, 30) : null;
      let scene = null;
      for (const k of Object.keys(cands)) { const o = cands[k]; if (o && o.scene && o.scene.isScene) { scene = o.scene; break; } }
      if (!scene && cands.body && cands.body.root) { let p = cands.body.root; while (p.parent) p = p.parent; if (p.isScene) scene = p; }
      const res = [];
      if (scene) {
        const THREE = scene.constructor;
        scene.traverse((o) => {
          const g = o.geometry;
          if (g && /Sphere/i.test(g.type || '')) {
            const c = o.material && o.material.color ? o.material.color.getHexString() : null;
            const wp = o.matrixWorld ? { x: o.matrixWorld.elements[12], y: o.matrixWorld.elements[13], z: o.matrixWorld.elements[14] } : null;
            res.push({ name: o.name || '', color: c, vis: o.visible, pos: wp && [+wp.x.toFixed(2), +wp.y.toFixed(2), +wp.z.toFixed(2)], r: g.parameters ? g.parameters.radius : null });
          }
        });
      }
      return { keys, hasScene: !!scene, spheres: res.slice(0, 40) };
    }""")
    print(out)
    print(pg.evaluate("() => Object.keys(window.__SR)"))
    b.close()
