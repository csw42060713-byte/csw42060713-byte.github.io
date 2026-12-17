import json, sys
sys.path.insert(0,'/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9325)
OUT=P.ROOT+'/downloads'
with sync_playwright() as p:
    b=P.launch(p)
    shots={}
    for tag,q in (('merged',''),('nomerge','&nomerge=1')):
        pg=P.page(b,'http://127.0.0.1:9325/?test=1&nc=ab'+tag+q,w=390,h=844)
        pg.evaluate("() => { const S=window.__SR; S.start({diff:'mid',view:'3p'}); for(let i=0;i<40;i++) S.step(1/60); S.camAt(0, 2.4, -6.4, 0, 1.2, 1.0, 52); }")
        pg.evaluate("() => window.__SR.render()")
        f=OUT+'/v1282-ab-%s.png'%tag
        pg.screenshot(path=f); shots[tag]=f
        print(tag, json.dumps(pg.evaluate("() => window.__SR.perf()")))
        pg.context.close()
    b.close()
a=Image.open(shots['merged']).convert('RGB'); c=Image.open(shots['nomerge']).convert('RGB')
d=ImageChops.difference(a,c)
import numpy as np
arr=np.asarray(d).sum(2)
print('diff mean', arr.mean(), 'px>30', (arr>30).sum())
comp=Image.new('RGB',(a.width*2+10, a.height),(0,0,0)); comp.paste(a,(0,0)); comp.paste(c,(a.width+10,0)); comp.save(OUT+'/v1282-ab-compare.png')
d.save(OUT+'/v1282-ab-diff.png')
