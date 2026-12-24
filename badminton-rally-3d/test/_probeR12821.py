"""비라켓 팔(armR) 후보값 직접 실측: 로컬 회전을 직접 넣고 월드 위치를 읽습니다.
  python3 test/_probeR12821.py sm|clr|drop
"""
import sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
import _armopt12821 as A

PORT = 9370
BASES = {'sm': A.mkbase('smash', 0.30), 'clr': A.mkbase('clear', 0.30), 'drop': A.mkbase('drop', 0.28)}
with sync_playwright() as p:
    P.serve(PORT); br = P.launch(p)
    pg = P.page(br, 'http://127.0.0.1:%d/?test=1&nc=probeR' % PORT, w=390, h=560)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    pg.evaluate(A.JS_SETPOSE + "\n;0")
    for nm in (sys.argv[1:] or ['sm', 'clr', 'drop']):
        base = BASES[nm]
        pg.evaluate("(o) => window.__setPose(o, null, 60)", base)
        for rx in (-3.14, -3.0, -2.8, -2.6, -2.4):
            for rz in (0.2, 0.5, 0.8, 1.1, 1.4):
                r = pg.evaluate("""([rx, rz]) => { const b = window.__SR.body(), T = b.root.position.constructor, R = b.root;
                  b.armR.shoulder.rotation.x = rx; b.armR.shoulder.rotation.z = rz; b.armR.elbow.rotation.x = -0.35;
                  R.updateWorldMatrix(true, true);
                  const wp = (o) => { const v = new T(); o.getWorldPosition(v); return [+(v.x-R.position.x).toFixed(2), +v.y.toFixed(2), +(v.z-R.position.z).toFixed(2)]; };
                  return {sh: wp(b.armR.shoulder), el: wp(b.armR.elbow), ha: wp(b.armR.hand)}; }""", [rx, rz])
                print('%s rx %5.2f rz %4.2f | sh %s el %s hand %s' % (nm, rx, rz, r['sh'], r['el'], r['ha']))
    br.close()
