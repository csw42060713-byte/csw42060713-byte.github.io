"""v1.28.31 — 최종 3방향 인게임 비교용: 구질 8종 정타 컷 1장씩(3인칭 게임 카메라).

  ROOT_OVERRIDE=<버전 트리 경로> python3 test/_cmp12831.py <tag>

  tag: v12820 | v12828 | final31  → downloads/cmp31-<tag>-<shot>.png
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

if os.environ.get('ROOT_OVERRIDE'):
    P.ROOT = os.environ['ROOT_OVERRIDE']
OUT = '/workspace/work/badminton-rally-3d/badminton-rally-3d/downloads'
TAG = sys.argv[1]
PORT = 9398

SETUP = r"""(o) => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: o.x, pz: o.z });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = o.x; S.P.z = o.z; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
  S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 40; i++) S.tick(1 / 60);
  if (o.jump) { S.jump(); for (let i = 0; i < 18; i++) S.tick(1 / 60); }
  b.swing(o.type, o.bh ? { backhand: true } : {});
}"""

ADV = r"""(p) => {
  const S = window.__SR, b = S.body();
  let guard = 0;
  while (b.swingState && (b.swingState.t / b.swingState.dur) < p && guard < 150) { S.tick(1 / 60); guard++; }
  S.render();
}"""

SHOTS = [
    ('smash', dict(x=0.0, z=-1.5, type='smash', p=0.62)),
    ('jumpSmash', dict(x=0.0, z=-1.5, type='jumpSmash', p=0.62, jump=True)),
    ('clear', dict(x=0.0, z=-1.5, type='clear', p=0.62)),
    ('drop', dict(x=0.0, z=-1.2, type='drop', p=0.60)),
    ('backhand', dict(x=-0.7, z=-1.5, type='smash', bh=True, p=0.62)),
    ('under', dict(x=0.0, z=-1.5, type='under', p=0.58)),
    ('hairpin', dict(x=0.0, z=1.5, type='hairpin', p=0.46)),
    ('drive', dict(x=0.0, z=-1.2, type='drive', p=0.52)),
]

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2.0,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=cmp%s' % (PORT, TAG), wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
    for nm, o in SHOTS:
        pg.evaluate(SETUP, dict(o))
        pg.evaluate(ADV, o['p'])
        pg.screenshot(path=os.path.join(OUT, 'cmp31-%s-%s.png' % (TAG, nm)))
    print('captured', TAG, len(SHOTS), 'errs', errs[:3])
    b.close()
