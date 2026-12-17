import json, sys, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9220
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=cal' % PORT


def swipe_timed(pg, direction, length, dur_ms, start=(300, 580), steps=4):
    dx, dy = {'up': (0, -1), 'down': (0, 1), 'flat': (1, 0), 'downsteep': (0.12, 1), 'upsteep': (-0.12, -1)}[direction]
    sx, sy = start
    pg.mouse.move(sx, sy)
    pg.mouse.down()
    per = dur_ms / steps
    for i in range(1, steps + 1):
        pg.mouse.move(sx + dx * length * i / steps, sy + dy * length * i / steps, steps=1)
        if i < steps:
            pg.wait_for_timeout(per)
    pg.wait_for_timeout(10)
    pg.mouse.up()


with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE)
    d = P.TickDriver(pg)
    pg.click('#start-btn'); d.tick(20)
    for L, T, dr in [(190, 30, 'down'), (190, 40, 'down'), (190, 60, 'down'), (220, 40, 'down'),
                     (150, 40, 'up'), (190, 40, 'up'), (190, 80, 'up'), (150, 100, 'up'), (130, 160, 'up'),
                     (190, 40, 'downsteep'), (190, 40, 'upsteep')]:
        if True:
            swipe_timed(pg, dr, L, T)
            d.tick(1)
            g = pg.evaluate("() => window.__SR.input.lastGesture")
            print(L, T, json.dumps(g and {'power': round(g['power'], 2), 'dist': round(g['dist'], 1), 'speed': round(g['speed'], 2), 'type': g['type']}, ensure_ascii=False), flush=True)
    b.close()
