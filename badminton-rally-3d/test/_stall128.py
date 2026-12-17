import json, os, sys, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

OUT = os.path.join(P.ROOT, 'downloads')
PORT = 9216
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=stall' % PORT
errs = []

DUMP = """() => { const S = window.__SR, G = S.G; return {
  ph: G.phase, rally: G.rallyShots, pts: G.match ? [G.match.points.me, G.match.points.ai] : null,
  sh: {x:+G.sh.x.toFixed(2), y:+G.sh.y.toFixed(2), z:+G.sh.z.toFixed(2), vx:+G.sh.vx.toFixed(2), vy:+G.sh.vy.toFixed(2), vz:+G.sh.vz.toFixed(2),
       landed: !!G.sh.landed, caught: !!G.sh.caught, hold: !!G.sh.serveHold},
  netFault: !!G.netFault, me: {x:+S.P.x.toFixed(2), z:+S.P.z.toFixed(2)},
  judge: G.judge || null, lastHit: G.lastHit || null, pause: !!G.pause,
  callout: (document.getElementById('callout')||{}).textContent||'',
  hint: (document.getElementById('hint')||{}).textContent||'',
}; }"""

with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE, errs=errs)
    d = P.TickDriver(pg)
    pg.click('#m-settings'); d.tick(2); pg.wait_for_timeout(150)
    pg.click('#mode-group button[data-mode="11"]'); pg.wait_for_timeout(80)
    pg.click('#setup-close'); pg.wait_for_timeout(80)
    pg.click('#start-btn'); d.tick(20)
    last_pts = None
    last_rally = 0
    stall_since = 0
    for i in range(4000):
        st = d.st()
        if st['result']:
            print('result', st['pts']); break
        if st['pts'] != last_pts:
            last_pts = st['pts']; print('point', st['pts'], 'rally', st['rally'], 'i', i, flush=True)
        if st['rally'] != last_rally:
            last_rally = st['rally']; stall_since = i
        if i - stall_since > 900 and i - stall_since < 901:
            print('STALL at i', i, json.dumps(pg.evaluate(DUMP), ensure_ascii=False), flush=True)
            d.shot(os.path.join(OUT, 'stall.png'))
            for k in range(10):
                d.tick(30)
                print('  +', k, json.dumps(pg.evaluate(DUMP), ensure_ascii=False), flush=True)
            break
        ph = st['ph']
        if ph == 'serve':
            if st['serveUi']:
                pg.click('#serve-short')
            d.tick(15); continue
        if ph != 'rally':
            d.tick(8); continue
        sh = st['sh']; g = st['guide']
        if sh and sh.get('z', 0) < -0.4 and not sh.get('landed'):
            tgt = (sh['x'], min(-1.25, sh['z'] - 0.08))
        elif g and g['on']:
            tgt = (g['x'], g['z'] - 0.42)
        else:
            tgt = None
        if tgt:
            me = st['me']
            dist = ((tgt[0]-me['x'])**2 + (tgt[1]-me['z'])**2) ** 0.5
            fr = 5 if dist > 1.5 else (2 if dist > 0.6 else 1)
            d.steer_ticks(tgt[0], tgt[1], frames=fr, tol=0.18)
        else:
            d.tick(5)
        st2 = d.st(); r = d.reach()
        if r and r['ok'] and st2['ph'] == 'rally' and not st2['sh'].get('landed'):
            d.swipe('downsteep' if st2['sh']['y'] > 1.6 else 'up', 0.85)
            d.tick(6)
    print('errs', errs[:5], flush=True)
    b.close()
