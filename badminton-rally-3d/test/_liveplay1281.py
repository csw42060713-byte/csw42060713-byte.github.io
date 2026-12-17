import json, os, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
OUT = P.ROOT + '/downloads'
BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1281&test=1'
errs = []
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE, errs=errs, tag='L')
    d = P.TickDriver(pg)
    print('version', pg.evaluate("() => (document.querySelector('.m-foot') || {}).textContent || ''"))
    pg.click('#m-settings'); d.tick(2); pg.wait_for_timeout(200)
    pg.click('#mode-group button[data-mode="11"]'); pg.wait_for_timeout(80)
    pg.click('#setup-close'); pg.wait_for_timeout(100)
    pg.click('#start-btn'); d.tick(20)
    cap = []
    stick = P.Stick(d)
    for i in range(400):
        st = pg.evaluate(P.READ)
        if st['ph'] == 'serve':
            stick.up()
            if st['serveUi']:
                pg.click('#serve-short'); d.tick(18)
            else:
                d.tick(8)
        elif st['ph'] == 'rally':
            sh = st['sh']
            if sh['z'] < -0.3 and not sh['landed']:
                tgt = (sh['x'], min(-1.25, sh['z'] - 0.05))
            elif st['guide'] and st['guide']['on']:
                tgt = (st['guide']['x'], st['guide']['z'] - 0.4)
            else:
                tgt = None
            if tgt:
                stick.push(tgt[0] - st['me']['x'], tgt[1] - st['me']['z'])
            d.tick(6)
            r = st['reach']
            if r and r['ok']:
                stick.up()
                P.swipe_power(pg, 'downsteep' if sh['y'] > 1.6 else 'up', 0.6)
                d.tick(8)
        else:
            stick.up(); d.tick(6)
        if i in (60, 90, 120):
            cap.append(d.shot(os.path.join(OUT, 'live1281-%d.png' % i)))
        if st['pts'] and sum(st['pts']) >= 3:
            break
    stick.up()
    st = pg.evaluate(P.READ)
    print('live state', json.dumps({k: st[k] for k in ('ph', 'pts', 'rally', 'result')}, ensure_ascii=False))
    cap.append(d.shot(os.path.join(OUT, 'live1281-play.png')))
    print('errs', errs[:3])
    print('caps', cap)
    b.close()
