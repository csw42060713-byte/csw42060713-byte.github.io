import json, sys
sys.path.insert(0,'/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9327)
with sync_playwright() as p:
    b=P.launch(p)
    for tag,q in (('merged',''),('nomerge','&nomerge=1')):
        pg=P.page(b,'http://127.0.0.1:9327/?test=1&nc=ab2'+tag+q,w=390,h=844)
        menus=pg.evaluate("() => window.__SR.perf()")
        pg.evaluate("() => { const S=window.__SR; S.start({diff:'mid',view:'3p'}); for(let i=0;i<40;i++) S.step(1/60); S.render(); }")
        ing=pg.evaluate("() => window.__SR.perf()")
        # 게임 스텝 CPU 시간 600프레임
        t=pg.evaluate("""() => { const S=window.__SR; const t0=performance.now();
          for(let i=0;i<600;i++) S.step(1/60); return +( (performance.now()-t0)/600 ).toFixed(3); }""")
        print(tag, 'menu', menus['calls'], 'ingame', ing['calls'], 'step_ms', t)
        pg.context.close()
    b.close()
