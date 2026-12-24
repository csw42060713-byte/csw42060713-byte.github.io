"""뒷자세·자세 실측 — poseLab 고정 자세의 몸통 코일·어깨선·팔꿈치/손/라켓 위치(몸 기준)."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
from _stance12821 import CASES

PORT = 9366
M = r"""() => {
  const S = window.__SR, b = S.body(), T = b.root.position.constructor;
  const R = b.root;
  R.updateWorldMatrix(true, true);
  const wp = (o) => { const v = new T(); o.getWorldPosition(v); return [+(v.x - R.position.x).toFixed(2), +v.y.toFixed(2), +(v.z - R.position.z).toFixed(2)]; };
  const shL = wp(b.armL.shoulder), shR = wp(b.armR.shoulder);
  const dx = shL[0] - shR[0], dz = shL[2] - shR[2];
  const shYaw = Math.atan2(dx, dz) * 57.2958;   // +면 왼어깨가 앞(z+)으로 나옴
  return {
    torsoY: +(b.torso.rotation.y * 57.3).toFixed(1), hipsY: +(b.hips.rotation.y * 57.3).toFixed(1),
    coilDeg: +b.coil.toFixed(2) !== 0 ? +(b.coil * 57.3).toFixed(1) : 0,
    shYaw: +shYaw.toFixed(1), shW: +Math.hypot(dx, dz).toFixed(2),
    shL, shR,
    elR: wp(b.armR.elbow), haR: wp(b.armR.hand), elL: wp(b.armL.elbow), haL: wp(b.armL.hand),
    rh: b.racketHead ? wp(b.racketHead) : null,
    spineX: +(b.torso.rotation.x * 57.3).toFixed(1), torsoZ: +(b.torso.rotation.z * 57.3).toFixed(1),
    headY: +(b.head.rotation.y * 57.3).toFixed(1),
    yaw: +(R.rotation.y * 57.3).toFixed(1),
    armRsx: +(b.armL.shoulder.rotation.x).toFixed(2), armRsz: +(b.armL.shoulder.rotation.z).toFixed(2),
    armRsy: +(b.armL.shoulder.rotation.y).toFixed(2), armRex: +(b.armL.elbow.rotation.x).toFixed(2),
    armRwx: +(b.armL.hand.rotation.x).toFixed(2), armRwz: +(b.armL.hand.rotation.z).toFixed(2), armRwy: +(b.armL.hand.rotation.y).toFixed(2),
    armLsx: +(b.armR.shoulder.rotation.x).toFixed(2), armLsz: +(b.armR.shoulder.rotation.z).toFixed(2), armLex: +(b.armR.elbow.rotation.x).toFixed(2),
  };
}"""

with sync_playwright() as p:
    P.serve(PORT)
    br = P.launch(p)
    pg = P.page(br, 'http://127.0.0.1:%d/?test=1&nc=met12821' % PORT, w=390, h=560)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    out = {}
    for name, st in CASES:
        pg.evaluate("(o) => { window.__SR.poseLab(o, 70); }", st)
        out[name] = pg.evaluate(M)
    br.close()

keys = ['torsoY', 'hipsY', 'coilDeg', 'shYaw', 'shL', 'shR', 'elR', 'haR', 'rh', 'elL', 'haL', 'spineX', 'torsoZ', 'headY']
for nm in out:
    m = out[nm]
    print('%-12s torsoY %6.1f hipsY %6.1f coil %6.1f shYaw %6.1f | shR %s shL %s' % (nm, m['torsoY'], m['hipsY'], m['coilDeg'], m['shYaw'], m['shR'], m['shL']))
    print('             elR %s haR %s rh %s | elL %s haL %s | spineX %5.1f tZ %5.1f headY %5.1f' % (m['elR'], m['haR'], m['rh'], m['elL'], m['haL'], m['spineX'], m['torsoZ'], m['headY']))
json.dump(out, open('/workspace/downloads/v12821-met-before.json', 'w'), ensure_ascii=False, indent=1)
