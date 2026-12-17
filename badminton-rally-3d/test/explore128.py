"""v1.28.0 현재 빌드 실제 플레이 탐색 — 시작 화면 → 메뉴 → 설정(11점) → 인게임 → 서브 → 랠리 → 캡처"""
import json
import os
import sys
import time

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

OUT = os.path.join(P.ROOT, 'downloads')
PORT = 9210
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?nc=explore' % PORT

errs = []
shots = []
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, BASE, errs=errs, tag='X')
    drv = P.Driver(pg)

    def shot(name):
        path = os.path.join(OUT, name)
        pg.screenshot(path=path)
        shots.append(path)
        print('shot', path, flush=True)

    pg.wait_for_timeout(600)
    shot('explore-01-start.png')
    print('menu visible?', pg.evaluate("() => !document.getElementById('menu').classList.contains('hidden')"), flush=True)

    # 설정 → 11점 단판
    pg.click('#m-settings')
    pg.wait_for_timeout(400)
    shot('explore-02-setup.png')
    pg.click('#mode-group button[data-mode="11"]')
    pg.wait_for_timeout(200)
    pg.click('#setup-close')
    pg.wait_for_timeout(300)
    shot('explore-03-menu11.png')
    print('start-sub:', pg.text_content('#start-sub'), flush=True)

    pg.click('#start-btn')
    pg.wait_for_timeout(1200)
    st = drv.st()
    print('after start:', json.dumps(st, ensure_ascii=False)[:600], flush=True)
    shot('explore-04-serve.png')

    # 서브 (실제 버튼)
    if pg.evaluate("() => !document.getElementById('serve-ui').classList.contains('hidden')"):
        pg.click('#serve-short')
    pg.wait_for_timeout(700)
    shot('explore-05-served.png')
    st = drv.st()
    print('served:', json.dumps(st, ensure_ascii=False)[:400], flush=True)

    # 랠리: 가이드 쪽으로 조이스틱 이동 후 실제 스와이프
    for i in range(40):
        st = drv.st()
        if st['ph'] != 'rally':
            print(i, 'phase', st['ph'], 'pts', st['pts'], flush=True)
            break
        g = st['guide']
        if g and g['on']:
            drv.steer_to(g['x'], g['z'] - 0.5, budget_ms=260, tol=0.3)
        r = drv.reach()
        if r and r['ok']:
            sh = st['sh']
            # 후위/높은 공이면 아래로 세게(스매시·드라이브), 낮으면 위로
            if sh['y'] > 1.6:
                drv.swipe('downsteep', 0.85)
            elif sh['y'] > 0.9:
                drv.swipe('down', 0.7)
            else:
                drv.swipe('up', 0.7)
            pg.wait_for_timeout(250)
            shot('explore-06-hit-%02d.png' % i)
            break
        if i == 12:
            shot('explore-05b-wait.png')
        pg.wait_for_timeout(70)

    pg.wait_for_timeout(800)
    shot('explore-07-after.png')
    st = drv.st()
    print('after rally:', json.dumps({k: st[k] for k in ('ph', 'pts', 'rally', 'lastHit')}, ensure_ascii=False), flush=True)
    print('errors:', errs, flush=True)
    b.close()
print('SHOTS', json.dumps(shots, ensure_ascii=False))
