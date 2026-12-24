"""v1.28.29 — 전위 런지(헤어핀·언더) 자세를 3인칭 게임 카메라로 확인 캡처."""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9381
OUT = P.ROOT + '/downloads'
CASES = [
    ('hair-lunge-hit', dict(ready=1, crouch=0.5, lunge=1, swing=dict(type='hairpin', p=0.46 - (1 / 60) / 0.46), bh=False), 0.46 * 0.46),
    ('hair-lunge-back', dict(ready=1, crouch=0.5, lunge=1, swing=dict(type='hairpin', p=0.28 - (1 / 60) / 0.46), bh=False), 0.28 * 0.46),
    ('under-lunge-hit', dict(ready=1, crouch=0.55, lunge=1, swing=dict(type='under', p=0.58 - (1 / 60) / 0.46), bh=False), 0.58 * 0.46),
    ('bhund-lunge-hit', dict(ready=1, crouch=0.55, lunge=1, swing=dict(type='under', p=0.58 - (1 / 60) / 0.46), bh=True), 0.58 * 0.46),
    ('drv-lunge-hit', dict(ready=1, crouch=0.4, lunge=1, swing=dict(type='drive', p=0.52 - (1 / 60) / 0.46), bh=False), 0.52 * 0.46),
]
VIEWS = {
    'game3p': "S.camAt(P.x * 0.82 + 0.3, 3.05, P.z - 5.3, P.x * 0.9 + 0.05, 1.0, P.z + 6.6, 70);",
    'side': "S.camAt(P.x + 3.3, 1.30, P.z + 0.15, P.x, 1.02, P.z, 40);",
}

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 300, 'height': 360}, device_scale_factor=1.3, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=net29' % PORT, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
    for name, st, hold in CASES:
        st2 = dict(st); st2['scHold'] = hold
        pg.evaluate("(o) => { window.__SR.poseLab(o, 70); }", st2)
        for v, js in VIEWS.items():
            pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s }" % js)
            pg.screenshot(path=os.path.join(OUT, 'net12829-%s-%s.png' % (name, v)))
    print('captured', len(CASES), 'errs', errs[:3])
    b.close()
