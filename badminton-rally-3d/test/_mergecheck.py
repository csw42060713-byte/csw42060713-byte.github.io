import json, sys
sys.path.insert(0,'/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9323)
errs=[]
with sync_playwright() as p:
    b=P.launch(p)
    pg=P.page(b,'http://127.0.0.1:9323/?test=1&nc=mrg',errs=errs,tag='M')
    st=pg.evaluate("() => window.__SR.sceneStats()")
    print('meshes',st['meshes'],'inst',st['inst'],'verts',st['verts'])
    print('perf', json.dumps(pg.evaluate("() => window.__SR.perf()")))
    print('court', json.dumps(pg.evaluate("() => window.__SR.courtVis()"), ensure_ascii=False))
    pg.screenshot(path=P.ROOT+'/downloads/v1282-merged-menu.png')
    pg.click('#start-btn'); pg.wait_for_timeout(500)
    pg.evaluate("() => { const S=window.__SR; for(let i=0;i<40;i++) S.step(1/60); S.render(); }")
    pg.screenshot(path=P.ROOT+'/downloads/v1282-merged-ingame.png')
    print('errors', errs[:5])
    b.close()
