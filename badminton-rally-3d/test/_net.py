import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9224
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=net' % PORT
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE)
    d = P.TickDriver(pg)
    pg.click('#m-settings'); d.tick(2); pg.wait_for_timeout(120)
    pg.click('#mode-group button[data-mode="11"]'); pg.wait_for_timeout(80)
    pg.click('#setup-close'); pg.wait_for_timeout(80)
    pg.click('#start-btn'); d.tick(20)
    # 서브 대기 → AI 서브 후 랠리, 상대 위치 추적
    for i in range(600):
        st = d.st()
        if st['ph'] == 'rally':
            break
        d.tick(5)
    print('rally')
    for i in range(400):
        st = d.st()
        if st['ph'] != 'rally':
            print('end', st['ph'], st['pts']); break
        o = pg.evaluate("() => ({x: +window.__SR.opponent.x.toFixed(2), z: +window.__SR.opponent.z.toFixed(2), ph: window.__SR.opponent.anim ? window.__SR.opponent.anim.type : null})")
        sh = st['sh']
        if i % 8 == 0:
            print(i, 'opp', o, 'sh', sh['x'], sh['y'], sh['z'], 'me', st['me'], flush=True)
            if o['z'] < 0.6:
                d.shot(P.ROOT + '/downloads/net-opp-%02d.png' % i)
        # chase & hit
        sh = st['sh']
        if sh and sh.get('z', 0) < -0.3 and not sh.get('landed'):
            tgt = (sh['x'], min(-1.25, sh['z'] - 0.05))
            d.steer_ticks(tgt[0], tgt[1], frames=3, tol=0.2)
        else:
            d.tick(4)
        r = d.reach()
        if r and r['ok']:
            P.swipe_power(pg, 'downsteep' if st['sh']['y'] > 1.6 else 'up', 0.5)
            d.tick(6)
    b.close()
