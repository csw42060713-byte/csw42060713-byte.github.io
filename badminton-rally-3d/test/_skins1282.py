import json, sys
sys.path.insert(0,'/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9331)
OUT=P.ROOT+'/downloads'
with sync_playwright() as p:
    b=P.launch(p)
    pg=P.page(b,'http://127.0.0.1:9331/?test=1&nc=skins',w=390,h=620)
    files=[]
    for sk in ('gym','beach','neon'):
        pg.evaluate("(s)=>window.__SR.courtSkin(s)", sk)
        pg.evaluate("() => { const S=window.__SR; for(let i=0;i<10;i++) S.step(1/60); S.render(); }")
        pg.wait_for_timeout(120)
        f=OUT+'/v1282-skin-%s.png'%sk
        pg.screenshot(path=f); files.append(f)
        print(sk, json.dumps(pg.evaluate("() => window.__SR.perf()")))
    b.close()
ims=[Image.open(f).convert('RGB').resize((360,572)) for f in files]
sheet=Image.new('RGB',(360*3,572))
for i,im in enumerate(ims): sheet.paste(im,(i*360,0))
sheet.save(OUT+'/v1282-skins.png'); print('saved')
