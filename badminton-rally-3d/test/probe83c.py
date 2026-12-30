# -*- coding: utf-8 -*-
"""v1.28.83 probe c — VRM 휴식 팔 방향·리타게팅 실측"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9527
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=p83c' % PORT

JS = r"""() => {
  const S = window.__SR; const b = S.body(); const V = S.vrm();
  const out = {};
  /* 1) 휴식(T포즈) 팔 방향 모델 좌표: restWorld(부모뼈) * 자식 로컬 위치 */
  const rw = (o) => V.restWorld.get(o);
  const restDir = (parent, child) => {
    const q = rw(parent); const p = child.position.clone().applyQuaternion(q).normalize();
    return p.toArray().map(x=>+x.toFixed(3));
  };
  out.rest = {
    rUpper_to_lower: restDir(V.bones.rightUpperArm, V.bones.rightLowerArm),
    rLower_to_hand: restDir(V.bones.rightLowerArm, V.bones.rightHand),
    lUpper_to_lower: restDir(V.bones.leftUpperArm, V.bones.leftLowerArm),
    lLower_to_hand: restDir(V.bones.leftLowerArm, V.bones.leftHand),
    rUpper_restQ: rw(V.bones.rightUpperArm).toArray().map(x=>+x.toFixed(3)),
    rLower_restQ: rw(V.bones.rightLowerArm).toArray().map(x=>+x.toFixed(3)),
  };
  /* 2) 현재(로비 유휴) 캐릭터 로컬 좌표 */
  const cl = (bn) => { const v = bn.position.clone(); bn.getWorldPosition(v); b.root.worldToLocal(v); return v.toArray().map(x=>+x.toFixed(3)); };
  out.now = {
    rUpper: cl(V.bones.rightUpperArm), rLower: cl(V.bones.rightLowerArm), rHand: cl(V.bones.rightHand),
    lUpper: cl(V.bones.leftUpperArm), lLower: cl(V.bones.leftLowerArm), lHand: cl(V.bones.leftHand),
    spine: cl(V.bones.spine), chest: cl(V.bones.chest), head: cl(V.bones.head),
  };
  /* 3) Athlete 관절 회전값 */
  out.ath = {
    armLSh: b.armL.shoulder.rotation.toArray().slice(0,3).map(x=>+x.toFixed(3)),
    armLEl: +b.armL.elbow.rotation.x.toFixed(3), armLHand: b.armL.hand.rotation.toArray().slice(0,3).map(x=>+x.toFixed(3)),
    armRSh: b.armR.shoulder.rotation.toArray().slice(0,3).map(x=>+x.toFixed(3)),
    armREl: +b.armR.elbow.rotation.x.toFixed(3),
    torso: b.torso.rotation.toArray().slice(0,3).map(x=>+x.toFixed(3)),
    torsoQ: b.torso.quaternion.toArray().map(x=>+x.toFixed(3)),
    armLShQ: b.armL.shoulder.quaternion.toArray().map(x=>+x.toFixed(3)),
  };
  /* 4) aq (리타게팅 누적) */
  const aq = V.aq;
  out.aq = { rShoulder: aq.rShoulder.toArray().map(x=>+x.toFixed(3)), rElbow: aq.rElbow.toArray().map(x=>+x.toFixed(3)),
    lShoulder: aq.lShoulder.toArray().map(x=>+x.toFixed(3)), torso: aq.torso.toArray().map(x=>+x.toFixed(3)), hips: aq.hips.toArray().map(x=>+x.toFixed(3)) };
  /* 5) aq*(0,-1,0) 방향 */
  const T = V.aq.rShoulder.constructor; // Quaternion
  const v = { x: -V.aq.rShoulder.x, y: -V.aq.rShoulder.y, z: -V.aq.rShoulder.z, w: V.aq.rShoulder.w };
  /* rotate (0,-1,0) by q: use THREE via bone */
  V.bones.rightUpperArm.updateWorldMatrix(true, false);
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
