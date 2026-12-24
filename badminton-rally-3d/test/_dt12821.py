"""v1.28.22 — dt 가변성(30/60/120fps) 검사: 같은 스매시 시나리오를 다른 dt 로 돌려 초당 각속도 피크 비교."""
import sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9373
JS = r"""([dt, ty]) => {
  const S = window.__SR, b = S.body();
  S.input.move.x = 0; S.input.move.y = 0;
  S.setupRally({ shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.7; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
  S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  for (let i = 0; i < Math.round(0.75 / dt); i++) S.tick(dt);
  b.swing(ty, {});
  let prev = null, hitDone = false;
  const pk = { armL_sx: 0, armR_sx: 0, armR_ex: 0, knee: 0, twist: 0, hip: 0 };
  for (let i = 0; i < Math.round(1.6 / dt); i++) {
    S.tick(dt);
    if (!hitDone && b.swingState && (b.swingState.t / b.swingState.dur) >= 0.62) {
      S.P.lunge = Math.max(S.P.lunge || 0, 1); S.P.recoverT = 0.75; hitDone = true;
    }
    const cur = { armL_sx: b.armL.shoulder.rotation.x, armR_sx: b.armR.shoulder.rotation.x, armR_ex: b.armR.elbow.rotation.x,
      knee: b.legL.knee.rotation.x, twist: b.torso.rotation.y, hip: b.legL.hip.rotation.x };
    if (prev) for (const k in pk) pk[k] = Math.max(pk[k], Math.abs(cur[k] - prev[k]) / dt * 57.2958);
    prev = cur;
  }
  return { pk: Object.fromEntries(Object.entries(pk).map(([k, v]) => [k, +v.toFixed(0)])),
           end: { tw: +b.torso.rotation.y.toFixed(2), kL: +b.legL.knee.rotation.x.toFixed(2) } };
}"""

with sync_playwright() as p:
    P.serve(PORT)
    br = P.launch(p)
    pg = P.page(br, 'http://127.0.0.1:%d/?test=1&nc=dt12821' % PORT)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
    for ty in ('smash', 'clear'):
        for dt in (1 / 30, 1 / 60, 1 / 120):
            r = pg.evaluate(JS, [dt, ty])
            print('%s dt=%.4f (%.0ffps) peak deg/s %s end %s' % (ty, dt, 1 / dt, r['pk'], r['end']))
    br.close()
