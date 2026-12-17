import json, sys, os
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9228
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=shut' % PORT
OUT = P.ROOT + '/downloads'

with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
    d = P.TickDriver(pg)
    pg.click('#start-btn'); d.tick(20)
    # 서브 대기(AI) → 랠리 중 공이 화면 위쪽에 있을 때 캡처
    for i in range(400):
        st = d.pg.evaluate(P.READ)
        if st['ph'] == 'rally':
            break
        d.tick(5)
    for i in range(120):
        st = d.pg.evaluate(P.READ)
        sh = st['sh']
        pj = pg.evaluate("() => window.__SR.projSh()")
        if i in (6, 12, 18, 26, 34):
            print(i, 'sh', sh, 'proj', pj, 'hint', pg.evaluate("() => document.getElementById('hint').textContent + '|' + document.getElementById('hint').className"), flush=True)
            d.shot(os.path.join(OUT, 'shut-%02d.png' % i))
        d.tick(3)
        if st['ph'] != 'rally':
            break
    print('ind', json.dumps(pg.evaluate("() => window.__SR.ind()"), ensure_ascii=False))
    b.close()
