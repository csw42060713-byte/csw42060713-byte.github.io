import json, sys
sys.path.insert(0,'/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9311)
errs=[]
with sync_playwright() as p:
    b=P.launch(p)
    pg=P.page(b,'http://127.0.0.1:9311/?test=1&nc=boot1282',errs=errs,tag='B')
    pg.wait_for_timeout(400)
    print(json.dumps(pg.evaluate("""() => {
      const q=(s)=>{const e=document.querySelector(s); return e? e.textContent.trim():null;};
      const S=window.__SR;
      return {ver:q('.m-foot'), rmStage:q('#rm-stage'), rmLv:q('#rm-lv'), psGrowth:q('#ps-growth'),
              statCost:[5,6,10,19].map(l=>S.save? null:null),
              level:S.save.profile.level, skills:S.skillState()};
    }"""), ensure_ascii=False))
    print('errs', errs[:5])
    pg.screenshot(path=P.ROOT+'/downloads/v1282-menu.png')
    b.close()
