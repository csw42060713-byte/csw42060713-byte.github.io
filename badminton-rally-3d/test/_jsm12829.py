"""v1.28.29 — 점프 스매시를 실제 게임 틱·3인칭 카메라로 캡처(load/drop/hit/follow/land)."""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9382
OUT = P.ROOT + '/downloads'
SETUP = r"""() => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.7; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
  S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  S.jump();
  for (let i = 0; i < 18; i++) S.tick(1 / 60);
  b.swing('jumpSmash', {});
}"""
ADV = r"""(p) => {
  const S = window.__SR, b = S.body();
  let guard = 0;
  while (b.swingState && (b.swingState.t / b.swingState.dur) < p && guard < 150) { S.tick(1 / 60); guard++; }
  S.render();
  return { t: b.swingState ? +(b.swingState.t / b.swingState.dur).toFixed(2) : -1, jy: +(S.P.jy || 0).toFixed(2) };
}"""

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=jsm28' % PORT, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    pg.evaluate(SETUP)
    for nm, pp in (('load', 0.30), ('drop', 0.42), ('hit', 0.62), ('follow', 0.74)):
        st = pg.evaluate(ADV, pp)
        pg.screenshot(path=os.path.join(OUT, 'jsm12829-game-%s.png' % nm))
        print(nm, st)
    # 착지: 스윙 종료 후 14프레임
    st = pg.evaluate("""() => { const S = window.__SR; for (let i = 0; i < 16; i++) S.tick(1/60); S.render(); return { jy: +(S.P.jy||0).toFixed(2), scT: +(S.body().scT).toFixed(2) }; }""")
    pg.screenshot(path=os.path.join(OUT, 'jsm12829-game-land.png'))
    print('land', st, 'errs', errs[:3])
    b.close()
