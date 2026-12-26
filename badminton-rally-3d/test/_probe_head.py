import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9421
with sync_playwright() as p:
    P.serve(PORT); b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=head' % PORT)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.3); }")
    out = pg.evaluate("""() => {
      const S = window.__SR, b = S.body();
      const V = b.root.position.constructor;
      function headInfo(tag) {
        const q = b.head.getWorldQuaternion(new b.root.quaternion.constructor());
        const f = new V(0, 0, 1).applyQuaternion(q);
        return { tag, hrx: +b.head.rotation.x.toFixed(3), hry: +b.head.rotation.y.toFixed(3), fwdY: +f.y.toFixed(3), fwdZ: +f.z.toFixed(3), gazeP: +b.gazePitch.toFixed(3), torsoX: +b.torso.rotation.x.toFixed(3) };
      }
      const o = [];
      S.setupRally({ x: 0.0, y: 4.2, z: 0.5, vx: 0, vy: 0, vz: -1.0, from: 'ai', shots: 3, px: 0, pz: -1.7 });
      S.G.phase = 'rally'; S.G.sh.serveHold = true;
      for (let i = 0; i < 30; i++) { S.G.sh.y = 4.4; S.G.sh.vy = 0; S.G.sh.x = 0; S.G.sh.z = -0.6; S.tick(1 / 60); }
      o.push(headInfo('ball high idle'));
      for (let i = 0; i < 30; i++) { S.G.sh.y = 0.8; S.G.sh.vy = 0; S.G.sh.x = 0; S.G.sh.z = -1.3; S.tick(1 / 60); }
      o.push(headInfo('ball low idle'));
      return o;
    }""")
    print(json.dumps(out, ensure_ascii=False))
    b.close()
