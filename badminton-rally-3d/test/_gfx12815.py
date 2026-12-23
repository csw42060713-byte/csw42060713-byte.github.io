"""v1.28.15 — 그래픽 결함 전수 시각 점검 캡처 (메뉴 · 3인칭 게임 · 배경 근접).

  python3 test/_gfx12815.py <tag>     # 예: gfx-before / gfx-after
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9346
OUT = P.ROOT + '/downloads'

# 배경 근접 카메라 (camAt x,y,z → tx,ty,tz, fov)
CLOSE = {
    'crowd-stand': "S.camAt(-1.0, 2.6, 1.0, -7.0, 1.6, -3.0, 46);",
    'crowd-far': "S.camAt(0.0, 3.2, -6.5, 0.0, 2.6, 9.0, 52);",
    'net-post': "S.camAt(3.9, 1.55, 0.9, 3.05, 1.30, 0.0, 40);",
    'net-tape': "S.camAt(0.0, 1.75, -0.9, 0.0, 1.45, 0.0, 44);",
    'ad-board': "S.camAt(0.6, 1.0, -5.6, 0.0, 0.6, -8.4, 50);",
    'floor-lines': "S.camAt(-1.2, 1.6, -3.2, 0.4, 0.0, -4.2, 50);",
    'wall-top': "S.camAt(0.0, 2.2, 2.5, 0.0, 7.0, -13.4, 58);",
    'far-banner': "S.camAt(0.0, 3.0, 2.0, 0.0, 5.5, 13.4, 56);",
    'player-close': "S.camAt(P.x + 1.25, 1.35, P.z + 1.55, P.x, 1.05, P.z, 40);",
}


def main(tag='gfx'):
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        errs = []
        # 1) 메뉴 390 / 320
        for w, h in ((390, 844), (320, 640)):
            ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
            pg = ctx.new_page()
            pg.goto('http://127.0.0.1:%d/?test=1&nc=%s' % (PORT, tag), wait_until='load')
            pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(OUT, '%s-menu-%d.png' % (tag, w)))
            ctx.close()
        # 2) 3인칭 게임 + 배경 근접 (390)
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.goto('http://127.0.0.1:%d/?test=1&nc=%s' % (PORT, tag), wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        pg.screenshot(path=os.path.join(OUT, '%s-game-390.png' % tag))
        # 셔틀이 날아가는 랠리 중 화면
        pg.evaluate(GAME_JS)
        pg.evaluate("() => { const S = window.__SR; S.tick(1 / 60); S.render(); }")
        pg.screenshot(path=os.path.join(OUT, '%s-rally-390.png' % tag))
        pg.evaluate("() => { document.querySelectorAll('.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,#hud,.toast,#toast,.guide,.hint,#guide').forEach(e=>{ if(e) e.style.display='none'; }); }")
        for name, js in CLOSE.items():
            pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s S.render(); }" % js)
            pg.screenshot(path=os.path.join(OUT, '%s-%s.png' % (tag, name)))
        ctx.close()
        b.close()
    print('gfx captured', tag, 'errs', errs[:5])


GAME_JS = r"""() => {
  const S = window.__SR, b = S.body();
  S.input.move.x = 0; S.input.move.y = 0;
  S.setupRally({ shots: 3, px: 0, pz: -2.15 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -2.15; S.P.vx = 0; S.P.vz = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = '';
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
}"""

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'gfx')
