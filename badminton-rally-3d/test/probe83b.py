# -*- coding: utf-8 -*-
"""v1.28.83 probe b — 좌표계/카메라/뼈 대응 실측"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9526
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=p83b' % PORT

JS = r"""() => {
  const S = window.__SR; const THREE_V = (b) => b.getWorldPosition(b.position.clone());
  const cam = S.camObj(); const b = S.body(); const V = S.vrm();
  const W = (bn) => { if (!bn) return null; const v = bn.position.clone(); bn.getWorldPosition(v); return v; };
  const proj = (v) => { const p = v.clone().project(cam); return [Math.round((p.x*0.5+0.5)*innerWidth), Math.round((-p.y*0.5+0.5)*innerHeight)]; };
  const out = { cam: cam.position.toArray().map(x=>+x.toFixed(2)), rootYaw: +b.root.rotation.y.toFixed(3), rootPos: b.root.position.toArray().map(x=>+x.toFixed(2)) };
  const names = ['rightHand','leftHand','head','rightUpperArm','leftUpperArm','rightFoot','leftFoot','hips'];
  out.bones = {};
  for (const n of names) { const v = W(V.bones[n]); out.bones[n] = { w: v.toArray().map(x=>+x.toFixed(3)), px: proj(v) }; }
  out.racket = V.racket ? proj(V.racketHead.getWorldPosition(V.racketHead.position.clone())) : null;
  /* 모델 로컬 정면 확인: head의 local +Z 방향이 월드 어디로 가는지 */
  const q = new (V.bones.head.getWorldQuaternion ? Object : Object)();
  return out;
}"""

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
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); S.ui.refreshMenu(); for (let i = 0; i < 70; i++) S.tick(1/60); S.render(); }")
    info = pg.evaluate(JS)
    print(json.dumps(info, indent=1))
    ctx.close(); br.close()
