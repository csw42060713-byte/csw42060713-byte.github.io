# -*- coding: utf-8 -*-
"""v1.28.83 probe e — idle 후보(라켓 세워 들기) 여러 조합 캡처"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9530
OUT = '/workspace/work/scratch83/tune'
os.makedirs(OUT, exist_ok=True)
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=p83e' % PORT

APPLY = r"""(p) => {
  const b = window.__SR.body();
  b._lobbyPose = function() { return Object.assign({}, p); };
  b._lobbyAct = function() { return null; };
  const S = window.__SR;
  for (let i = 0; i < 45; i++) S.tick(1/60);
  S.render();
  const V = S.vrm();
  const cl = (v) => { const q = v.clone(); b.root.worldToLocal(q); return q.toArray().map(x => +x.toFixed(3)); };
  const W = (bn) => { const v = bn.position.clone(); bn.getWorldPosition(v); return cl(v); };
  const rh = W(V.bones.rightHand), lh = W(V.bones.leftHand);
  const rk = cl(V.racketHead.getWorldPosition(V.racketHead.position.clone()));
  const d = [rk[0]-rh[0], rk[1]-rh[1], rk[2]-rh[2]]; const L = Math.hypot(d[0], d[1], d[2]) || 1;
  return { rh, rk, shaft: [ +(d[0]/L).toFixed(2), +(d[1]/L).toFixed(2), +(d[2]/L).toFixed(2) ] };
}"""

BASE_IDLE = {'lx': 0.05, 'ly': -0.30, 'lz': -0.30, 'le': -0.60, 'lw': -1.40, 'lroll': 0.0, 'sy': 0.0,
             'rx': 0.03, 'rsy': 0.0, 'rz': 0.2, 're': -0.35, 'rhand': 0,
             'head': -0.02, 'headZ': 0.05, 'torso': 0.01, 'torsoZ': -0.02, 'body': 0}

tests = [
    ('a_roll0', {}),
    ('b_roll+0.8', {'lroll': 0.8}),
    ('c_roll-0.8', {'lroll': -0.8}),
    ('d_roll+1.5', {'lroll': 1.5}),
    ('e_roll-1.5', {'lroll': -1.5}),
    ('f_out_lz-0.45_lw-1.3', {'lz': -0.45, 'lw': -1.30, 'ly': -0.38, 'lroll': 0.8}),
    ('g_fwd_lx-0.15', {'lx': -0.15, 'lw': -1.35, 'lroll': 0.8}),
]

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=60000)
    try: pg.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
    except Exception: pass
    pg.wait_for_function("() => window.__SR.vrmState().status === 'ready'", timeout=45000)
    pg.evaluate("() => { window.requestAnimationFrame = () => 0; }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); S.ui.refreshMenu(); }")
    for name, ch in tests:
        pose = dict(BASE_IDLE); pose.update(ch)
        r = pg.evaluate(APPLY, pose)
        print(name, json.dumps(r))
        pg.screenshot(path=os.path.join(OUT, 'e_%s.png' % name))
    ctx.close(); br.close()
