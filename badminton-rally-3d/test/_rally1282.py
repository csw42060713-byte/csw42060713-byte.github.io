"""v1.28.2 — 실제 플레이(조이스틱·스와이프)로 랠리하며 궤적·낙하지점 링·자세 캡처

  python3 test/_rally1282.py [tag]
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'v1282'
PORT = 9305
P.serve(PORT)
OUT = P.ROOT + '/downloads'
errs = []
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=rally1282' % PORT, errs=errs, tag='L')
    d = P.TickDriver(pg)
    pg.click('#m-settings'); d.tick(2); pg.wait_for_timeout(150)
    pg.click('#mode-group button[data-mode="11"]'); pg.wait_for_timeout(60)
    pg.click('#setup-close'); pg.wait_for_timeout(80)
    pg.click('#start-btn'); d.tick(20)
    shots = []
    stick = P.Stick(d)
    for i in range(500):
        st = pg.evaluate(P.READ)
        if st['ph'] == 'serve':
            stick.up()
            if st['serveUi']:
                pg.click('#serve-short'); d.tick(16)
            else:
                d.tick(6)
        elif st['ph'] == 'rally':
            sh = st['sh']
            if sh['z'] < -0.3 and not sh['landed']:
                tgt = (sh['x'], min(-1.2, sh['z'] - 0.05))
            elif st['guide'] and st['guide']['on']:
                tgt = (st['guide']['x'], st['guide']['z'] - 0.4)
            else:
                tgt = None
            if tgt:
                stick.push(tgt[0] - st['me']['x'], tgt[1] - st['me']['z'])
            d.tick(4)
            r = st['reach']
            if r and r['ok']:
                stick.up()
                P.swipe_power(pg, 'downsteep' if sh['y'] > 1.6 else 'up', 0.6)
                d.tick(6)
        else:
            stick.up(); d.tick(5)
        # 가이드 링이 떠 있고 셔틀이 내 코트 상공에 있을 때 캡처
        if (st.get('guide') and st['guide'].get('on') and st['sh'] and -2.6 < st['sh']['y'] < 3.0
                and st['sh']['z'] < 0.2 and len(shots) < 4 and i % 3 == 0):
            shots.append(d.shot(os.path.join(OUT, '%s-rally-%d.png' % (tag, len(shots)))))
        if st['pts'] and sum(st['pts']) >= 4:
            break
    stick.up()
    st = pg.evaluate(P.READ)
    print(json.dumps({k: st[k] for k in ('ph', 'pts', 'rally', 'result')}, ensure_ascii=False))
    print('errs', errs[:3])
    print('shots', shots)
    b.close()
