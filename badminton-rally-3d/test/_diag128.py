import json, os, sys, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9214
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=diag2' % PORT
errs = []
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE, errs=errs)
    d = P.TickDriver(pg)
    pg.click('#m-settings'); d.tick(2); pg.wait_for_timeout(200)
    pg.click('#mode-group button[data-mode="11"]'); pg.wait_for_timeout(120)
    pg.click('#setup-close'); pg.wait_for_timeout(120)
    pg.click('#start-btn'); d.tick(20)

    print('phase', d.st()['ph'], 'server', d.st()['server'])
    # 조이스틱 이동 확인
    print('pos before', pg.evaluate("() => [window.__SR.P.x, window.__SR.P.z]"))
    d.steer_ticks(0.0, -2.0, frames=30)
    print('pos after steer', pg.evaluate("() => [window.__SR.P.x, window.__SR.P.z]"))
    print('move vector', pg.evaluate("() => ({x: window.__SR.input.move.x, y: window.__SR.input.move.y})"))
    # 스와이프 확인
    print('swing before', pg.evaluate("() => window.__SR.body().swingState || null"))
    d.swipe('down', 0.9)
    d.tick(1)
    print('lastStroke', json.dumps(pg.evaluate("() => window.__SR.input.lastStroke"), ensure_ascii=False))
    print('swing after', pg.evaluate("() => window.__SR.body().swingState || null"))
    print('pending', pg.evaluate("() => window.__SR.P.pending || null"))

    # 서브 대기 후 랠리 관찰
    for i in range(200):
        st = d.st()
        if st['ph'] == 'rally':
            break
        if st['serveUi']:
            pg.click('#serve-short')
        d.tick(5)
    print('rally start', json.dumps(d.st(), ensure_ascii=False)[:400])
    for i in range(120):
        st = d.st()
        if st['ph'] != 'rally':
            print('phase changed', st['ph'], st['pts'])
            break
        sh = st['sh']
        r = d.reach()
        print(i, 'sh', sh['x'], sh['y'], sh['z'], 'v', sh['vx'], sh['vy'], sh['vz'], 'me', st['me'], 'reach', r)
        # chase
        if sh['z'] < -0.4:
            d.steer_ticks(sh['x'], min(-1.25, sh['z'] - 0.15), frames=4, tol=0.2)
        else:
            d.tick(4)
        r = d.reach()
        if r and r['ok']:
            print('SWING at', i, r)
            d.swipe('downsteep', 0.9)
            d.tick(2)
            print('stroke', json.dumps(pg.evaluate("() => window.__SR.input.lastStroke"), ensure_ascii=False))
            print('gesture', json.dumps(pg.evaluate("() => window.__SR.input.lastGesture"), ensure_ascii=False))
            print('lastHit', d.st()['lastHit'], 'rally', d.st()['rally'])
            print('pending', pg.evaluate("() => window.__SR.P.pending || null"))
            print('hint', pg.text_content('#hint') if pg.query_selector('#hint') else None)
            for k in range(6):
                d.tick(6)
                print('  after', k, json.dumps(d.st()['sh']), 'lastHit', d.st()['lastHit'], 'rally', d.st()['rally'])
            break
    print('errs', errs[:5])
    b.close()
