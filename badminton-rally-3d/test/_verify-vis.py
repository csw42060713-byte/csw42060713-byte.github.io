import json, os, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9243
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=ver' % PORT
OUT = P.ROOT + '/downloads'

with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
    d = P.TickDriver(pg)
    pg.click('#start-btn')
    for i in range(90):
        d.tick(4)
        if pg.evaluate("() => document.getElementById('hint').classList.contains('show')"):
            break
    print('hint', json.dumps(pg.evaluate("""() => { const e = document.getElementById('hint'); const r = e.getBoundingClientRect();
      return { txt: e.textContent, x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) }; }"""), ensure_ascii=False))
    d.shot(os.path.join(OUT, 'ver-hint.png'))
    # 서브 후 랠리에서 공이 네트 높이(1.4~1.7m) 근처일 때 2배 해상도 캡처
    for i in range(400):
        st = d.pg.evaluate(P.READ)
        if st['ph'] == 'rally':
            break
        if st['serveUi']:
            pg.click('#serve-short')
        d.tick(6)
    n = 0
    for i in range(240):
        st = d.pg.evaluate(P.READ)
        if st['ph'] != 'rally':
            break
        sh = st['sh']
        if 1.35 < sh['y'] < 1.75 and abs(sh['z']) < 2.2 and n < 3:
            pj = pg.evaluate("() => window.__SR.projSh()")
            print('sh', sh, 'proj', pj, flush=True)
            d.shot(os.path.join(OUT, 'ver-net-%d.png' % n))
            n += 1
        sh = st['sh']
        if sh['z'] < -0.3 and not sh['landed']:
            d.steer_ticks(sh['x'], min(-1.25, sh['z'] - 0.05), frames=3)
        elif st['guide'] and st['guide']['on']:
            d.steer_ticks(st['guide']['x'], st['guide']['z'] - 0.4, frames=4)
        else:
            d.tick(4)
        r = d.reach()
        if r and r['ok']:
            P.swipe_power(pg, 'downsteep' if st['sh']['y'] > 1.6 else 'up', 0.6)
            d.tick(6)
    b.close()
