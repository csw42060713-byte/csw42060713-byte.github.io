"""v1.28.38 — 점프 스매시·뒤 스매시 6단계 자세 실측 + 다방향 캡처.

  python3 test/_v12836_measure.py <tag>

  - 인게임 3인칭 뒷모습(기본 카메라) + 측면(라켓 쪽) + 대각선(3/4 뒤 라켓 쪽) 캡처
  - downloads/jsm12836-<tag>-<view>-<stage>.png
  - downloads/measure12836-<tag>.json (수치)
"""
import json
import math
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9411
OUT = P.ROOT + '/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'cur'

MEAS = r"""() => {
  const S = window.__SR, b = S.body(), R = b.root, P = S.P, G = S.G;
  const V = R.position.constructor;
  const wp = (o) => { const v = new V(); o.getWorldPosition(v); return [v.x - R.position.x, v.y, v.z - R.position.z]; };
  const wq = (o) => { const q = new V(); const Q = b.root.quaternion.constructor; const qq = new Q(); o.getWorldQuaternion(qq); return qq; };
  const add = (a, c, k) => [a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k, a[2] + (c[2] - a[2]) * k];
  const sub = (a, c) => [a[0] - c[0], a[1] - c[1], a[2] - c[2]];
  const norm = (a) => Math.hypot(a[0], a[1], a[2]);
  const deg = (r) => r * 180 / Math.PI;
  const shR = wp(b.armL.shoulder), elR = wp(b.armL.elbow), haR = wp(b.armL.hand);
  const shL = wp(b.armR.shoulder), elL = wp(b.armR.elbow), haL = wp(b.armR.hand);
  const rh = b.racketHead ? wp(b.racketHead) : [0, 0, 0];
  const ua = sub(elR, shR), fa = sub(haR, elR), sh2h = sub(haR, shR);
  const angFromVert = (v) => deg(Math.acos(Math.max(-1, Math.min(1, v[1] / Math.max(1e-6, norm(v))))));
  const angLatOut = (v) => deg(Math.atan2(Math.abs(v[0]), Math.max(1e-6, v[1])));  // 정면 평면에서 수직 대비 옆 벌어짐
  const angFwd = (v) => deg(Math.atan2(v[2], Math.max(1e-6, v[1])));                 // 위에서 앞(+z) 쪽 기울기
  const aL = wp(b.legL.ankle), aR = wp(b.legR.ankle);
  // 어깨선·골반선 월드 방위(라디안): 네트(+z) 정면 기준, + = 왼쪽(반시계... atan2(dx,dz))
  const sw2 = sub(shL, shR);  // 오른어깨→왼어깨
  const shYaw = deg(Math.atan2(sw2[0], sw2[2]));           // 어깨선이 향한 방위(정면 +z = 0)
  const hR = wp(b.legR.hip), hL = wp(b.legL.hip);
  const pw2 = sub(hL, hR);
  const pelYaw = deg(Math.atan2(pw2[0], pw2[2]));
  // 척추 기울기(몸통 up 벡터)
  const tq = wq(b.torso); const up = [2 * (tq.x * tq.y - tq.w * tq.z), 1 - 2 * (tq.x * tq.x + tq.z * tq.z), 2 * (tq.y * tq.z + tq.w * tq.x)];
  const spineFwd = deg(Math.atan2(up[2], up[1]));           // + = 앞으로 숙음, - = 뒤로 젖힘
  const spineSide = deg(Math.atan2(up[0], up[1]));
  const st = b.swingState;
  return {
    p: st ? +(st.t / st.dur).toFixed(3) : null, type: st ? st.type : null,
    jy: +P.jy.toFixed(3), scT: +b.scT.toFixed(3), scKick: b.scKick,
    shR: shR.map(v => +v.toFixed(3)), elR: elR.map(v => +v.toFixed(3)), haR: haR.map(v => +v.toFixed(3)),
    rh: rh.map(v => +v.toFixed(3)), shL: shL.map(v => +v.toFixed(3)), haL: haL.map(v => +v.toFixed(3)), elL: elL.map(v => +v.toFixed(3)),
    uaVert: +angFromVert(ua).toFixed(1), uaLat: +angLatOut(ua).toFixed(1), uaFwd: +angFwd(ua).toFixed(1),
    faVert: +angFromVert(fa).toFixed(1), faLat: +angLatOut(fa).toFixed(1), faFwd: +angFwd(fa).toFixed(1),
    sh2hVert: +angFromVert(sh2h).toFixed(1), sh2hLat: +angLatOut(sh2h).toFixed(1), sh2hFwd: +angFwd(sh2h).toFixed(1),
    elbowDy: +(elR[1] - shR[1]).toFixed(3), handDy: +(haR[1] - shR[1]).toFixed(3), elbowDx: +(elR[0] - shR[0]).toFixed(3), handDx: +(haR[0] - shR[0]).toFixed(3),
    rhRelHand: sub(rh, haR).map(v => +v.toFixed(3)),
    footR: aL.map(v => +v.toFixed(3)), footL: aR.map(v => +v.toFixed(3)),
    rZ: +(aL[2] - aR[2]).toFixed(3), footSpreadX: +(aL[0] - aR[0]).toFixed(3),
    kneeR: +deg(b.legL.knee.rotation.x).toFixed(1), kneeL: +deg(b.legR.knee.rotation.x).toFixed(1),
    hipRr: +deg(b.legL.hip.rotation.x).toFixed(1), hipRl: +deg(b.legR.hip.rotation.x).toFixed(1),
    soleL: +(b._soleLowL == null ? 0 : b._soleLowL).toFixed(3), soleR: +(b._soleLowR == null ? 0 : b._soleLowR).toFixed(3),
    shYaw: +shYaw.toFixed(1), pelYaw: +pelYaw.toFixed(1), xfac: +(shYaw - pelYaw).toFixed(1),
    spineFwd: +spineFwd.toFixed(1), spineSide: +spineSide.toFixed(1),
    rootYaw: +deg(R.rotation.y).toFixed(1), bodyZ: +b.body.position.z.toFixed(3), hipY: +b.hips.position.y.toFixed(3),
  };
}"""

JSM_SETUP = r"""() => {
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

SM_SETUP = r"""() => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.7; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
  S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 40; i++) S.tick(1 / 60);
  b.swing('smash', {});
}"""

# 스윙 종료 뒤 착지·복귀 프레임 수(60Hz)
LAND_TICKS = 14

ADV = r"""(p) => {
  const S = window.__SR, b = S.body();
  let guard = 0;
  while (b.swingState && (b.swingState.t / b.swingState.dur) < p && guard < 200) { S.tick(1 / 60); guard++; }
  return guard;
}"""

AFTER = r"""(n) => {
  const S = window.__SR;
  for (let i = 0; i < n; i++) S.tick(1 / 60);
  return n;
}"""

VIEWS = {
    'game': None,
    # (a, d, h, lookY, fov) — a=π 뒤(3인칭), π-? 대각, π±1.5 측면
    'side': (math.pi + 1.52, 4.6, 1.30, 1.22, 44),
    'diag': (math.pi + 0.62, 4.3, 1.45, 1.12, 44),
    'backclose': (math.pi, 3.9, 1.42, 1.12, 46),
}
STAGES = [('load', 0.30), ('drop', 0.42), ('prehit', 0.53), ('hit', 0.62), ('follow', 0.74), ('recover', 1.0)]


def run_scenario(pg, setup, view, prefix, errs):
    pg.evaluate(setup)
    data = {}
    for nm, pp in STAGES:
        if pp < 1.0:
            pg.evaluate(ADV, pp)
        else:
            # 스윙이 끝난 뒤 착지·복귀: 남은 스윙 틱 + LAND_TICKS
            pg.evaluate("() => { const S = window.__SR, b = S.body(); let g = 0; while (b.swingState && g < 200) { S.tick(1/60); g++; } }")
            pg.evaluate(AFTER, 12)
        if view != 'game':
            a, d, h, ly, fov = VIEWS[view]
            pg.evaluate("(o) => { const S = window.__SR, P = S.P; S.orbit(null); S.camAt(P.x + Math.sin(o.a)*o.d, o.h, P.z + Math.cos(o.a)*o.d, P.x, o.ly, P.z, o.fov); }",
                        dict(a=a, d=d, h=h, ly=ly, fov=fov))
        else:
            pg.evaluate("() => { window.__SR.orbit(null); window.__SR.render(); }")
        pg.screenshot(path=os.path.join(OUT, '%s-%s-%s.png' % (prefix, view, nm)))
        data[nm] = pg.evaluate(MEAS)
    return data


with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=m%s' % (PORT, TAG), wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#serve-ui').forEach(e=>{ if(e) e.style.display='none'; }); }")

    out = {'tag': TAG, 'jumpSmash': {}, 'smash': {}}
    for view in ('game', 'side', 'diag', 'backclose'):
        out['jumpSmash'][view] = run_scenario(pg, JSM_SETUP, view, 'jsm12836-' + TAG, errs)
    for view in ('game', 'side', 'diag'):
        out['smash'][view] = run_scenario(pg, SM_SETUP, view, 'sm12836-' + TAG, errs)
    out['errs'] = errs[:6]
    with open(os.path.join(OUT, 'measure12836-%s.json' % TAG), 'w') as f:
        json.dump(out, f, ensure_ascii=False)
    # 요약 출력
    for key in ('jumpSmash', 'smash'):
        for view in ('game', 'side'):
            for nm, d in out[key][view].items():
                print('%s %s %-8s p=%s jy=%.2f | uaVert %5.1f uaLat %5.1f faVert %5.1f faLat %5.1f | sh2h %5.1f | elbowDy %+.2f handDy %+.2f | rZ %+.2f (rZ-lZ) footR.z %+.2f footL.z %+.2f | shYaw %+6.1f pelYaw %+6.1f | spineF %+5.1f | kneeR %5.1f kneeL %5.1f | sole %.3f/%.3f' % (
                    key, view, nm, d['p'], d['jy'], d['uaVert'], d['uaLat'], d['faVert'], d['faLat'], d['sh2hVert'], d['elbowDy'], d['handDy'], d['rZ'], d['footR'][2], d['footL'][2], d['shYaw'], d['pelYaw'], d['spineFwd'], d['kneeR'], d['kneeL'], d['soleL'], d['soleR']))
    print('errs', errs[:4])
    b.close()
