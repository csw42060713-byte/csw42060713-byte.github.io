import json, sys
sys.path.insert(0,'/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
q = sys.argv[1] if len(sys.argv)>1 else ''
P.serve(9329 if q else 9328)
with sync_playwright() as p:
    b=P.launch(p)
    pg=P.page(b,'http://127.0.0.1:%d/?test=1&nc=ab3%s'%((9329 if q else 9328),q),w=390,h=844)
    menus=pg.evaluate("() => window.__SR.perf()")
    pg.evaluate("() => { const S=window.__SR; S.start({diff:'mid',view:'3p'}); for(let i=0;i<40;i++) S.step(1/60); S.render(); }")
    ing=pg.evaluate("() => window.__SR.perf()")
    t=pg.evaluate("""() => { const S=window.__SR; const t0=performance.now();
      for(let i=0;i<600;i++) S.step(1/60); return +( (performance.now()-t0)/600 ).toFixed(3); }""")
    print(('nomerge' if q else 'merged'), 'menu_calls', menus['calls'], 'ingame_calls', ing['calls'], 'tris', ing['tris'], 'step_ms', t)
    b.close()
