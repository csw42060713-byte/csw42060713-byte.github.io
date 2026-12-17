import json, sys, os
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9240
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=li' % PORT
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE)
    d = P.TickDriver(pg)
    pg.click('#start-btn'); d.tick(20)
    for i in range(300):
        st = d.pg.evaluate(P.READ)
        if st['ph'] == 'rally':
            break
        d.tick(5)
    found = 0
    for i in range(200):
        st = d.pg.evaluate(P.READ)
        if st['ph'] != 'rally':
            break
        ind = pg.evaluate("() => window.__SR.ind()")
        if ind['land']['show'] and found < 2:
            found += 1
            print('i', i, 'guide', st['guide'], 'sh', st['sh'])
            print('  projGuide', pg.evaluate("() => { const G = window.__SR.G; return window.__SR.proj(G.guide.x, 0.02, G.guide.z); }"))
            print('  land', json.dumps(ind['land'], ensure_ascii=False))
            d.shot(os.path.join(P.ROOT, 'downloads/li-%d.png' % i))
        g = st['guide']
        if g and g['on']:
            d.steer_ticks(g['x'], g['z'] - 0.4, frames=4)
        else:
            d.tick(4)
        r = d.reach()
        if r and r['ok']:
            P.swipe_power(pg, 'downsteep' if st['sh']['y'] > 1.6 else 'up', 0.6)
            d.tick(6)
    b.close()
