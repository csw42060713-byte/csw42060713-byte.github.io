"""v1.28.21 Round B — 전체 부드러움 진단(60Hz 연속 프레임 관절 각속도·저크·높이 점프).

  python3 test/_smooth12821.py [tag]

스윙(스매시·점프스매시·클리어·드롭·백핸드클리어) + 런지/복귀(정면·대각 R/L) 시나리오의
프레임별 관절 각도·월드 위치를 기록해 상위 스냅(°/프레임)을 요약합니다.
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
import verify_v12818_lib as L

PORT = 9372
OUT = '/workspace/downloads'

EXTRA = r"""
window.__SNAP_EXT = (o) => {
  const S = window.__SR, b = S.body(), T = b.root.position.constructor;
  b.root.updateWorldMatrix(true, true);
  const wp = (ob, dy) => { const v = new T(); ob.getWorldPosition(v); if (dy) v.y += dy; return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; };
  o.spX = +b.torso.rotation.x.toFixed(3);
  o.torY = +b.torso.rotation.y.toFixed(3);
  o.spZ = +b.torso.rotation.z.toFixed(3);
  o.headX = +b.head.rotation.x.toFixed(3); o.headY = +b.head.rotation.y.toFixed(3);
  o.rak = wp(b.racketHead);
  o.handL = wp(b.armL.hand); o.handR = wp(b.armR.hand);
  o.elbL = wp(b.armL.elbow); o.elbR = wp(b.armR.elbow);
  o.kneeL = wp(b.legL.knee); o.kneeR = wp(b.legR.knee);
  o.ankL = wp(b.legL.ankle); o.ankR = wp(b.legR.ankle);
  o.hd = wp(b.head);
  o.hipsW = wp(b.hips);
  o.bodyRotY = +b.root.rotation.y.toFixed(3);
  o.jumpYs = +(b.jumpY || 0).toFixed(3);
  o.spL = +b.legL.hip.rotation.z.toFixed(3); o.spR = +b.legR.hip.rotation.z.toFixed(3);
  o.hpL = +b.legL.hip.rotation.x.toFixed(3); o.hpR = +b.legR.hip.rotation.x.toFixed(3);
  o.recovK = +(b.recovK || 0).toFixed(3);
  return o;
};
"""


def js_stand(ty, dur_frames=96, bh=False):
    return r"""([ty, N, bh]) => {
      const S = window.__SR, b = S.body();
      S.input.move.x = 0; S.input.move.y = 0;
      S.setupRally({ shots: 3, px: 0, pz: -1.7 });
      S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
      S.P.x = 0; S.P.z = -1.7; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
      S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
      S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
      S.P.stamina = 100;
      b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
      for (let i = 0; i < 45; i++) S.tick(1 / 60);
      const out = [];
      b.swing(ty, { backhand: !!bh });
      let hitDone = false;
      for (let i = 0; i <= N; i++) {
        S.tick(1 / 60);
        if (!hitDone && b.swingState && (b.swingState.t / b.swingState.dur) >= 0.62) {
          S.P.lunge = Math.max(S.P.lunge || 0, 1); S.P.recoverT = 0.75; hitDone = true;
        }
        const f = window.__SNAP(); f.i = i; out.push(f);
      }
      return out;
    }"""


def js_jump(swing_frame=18, N=100):
    return r"""(N) => {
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
      const out = [];
      let hitDone = false;
      S.jump();
      for (let i = 0; i <= N; i++) {
        if (i === 18) b.swing('jumpSmash', {});
        S.tick(1 / 60);
        if (!hitDone && b.swingState && (b.swingState.t / b.swingState.dur) >= 0.62) {
          S.P.lunge = Math.max(S.P.lunge || 0, 1); S.P.recoverT = 0.75; hitDone = true;
        }
        const f = window.__SNAP(); f.i = i; out.push(f);
      }
      return out;
    }"""


def scen_js(name):
    if name == 'smash':
        return js_stand('smash', 96)
    if name == 'clear':
        return js_stand('clear', 96)
    if name == 'drop':
        return js_stand('drop', 96)
    if name == 'bclear':
        return js_stand('clear', 96, True)
    if name == 'jump':
        return js_jump(18, 100)
    return None


ANG = ['kL', 'kR', 'hpL', 'hpR', 'spL', 'spR', 'spX', 'torY', 'spZ', 'headX', 'headY',
       'armL_sx', 'armL_sz', 'armL_ex', 'armL_wr', 'armR_sx', 'armR_sz', 'armR_ex',
       'hipsYaw', 'bodyRX', 'ankLx', 'ankRx', 'heelL', 'heelR']
LIN = ['rak', 'handL', 'handR', 'elbL', 'elbR', 'kneeL', 'kneeR', 'ankL', 'ankR', 'hd', 'hipsW', 'jumpY', 'bodyY', 'hipY']


def analyze(fr):
    res = {}
    for j in ANG:
        tr = []
        for a, b in zip(fr, fr[1:]):
            tr.append((b['i'], abs(b[j] - a[j]) * 57.2958))
        if tr:
            top = sorted(tr, key=lambda x: -x[1])[:3]
            res[j] = [(i, round(v, 1)) for i, v in top]
    for j in LIN:
        tr = []
        for a, b in zip(fr, fr[1:]):
            va, vb = a[j], b[j]
            if isinstance(va, list):
                d = sum((x - y) ** 2 for x, y in zip(vb, va)) ** 0.5
            else:
                d = abs(vb - va)
            tr.append((b['i'], d))
        if tr:
            top = sorted(tr, key=lambda x: -x[1])[:3]
            res[j] = [(i, round(v, 3)) for i, v in top]
    return res


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'after'
    with sync_playwright() as p:
        P.serve(PORT)
        br = P.launch(p)
        pg = P.page(br, 'http://127.0.0.1:%d/?test=1&nc=sm12821%s' % (PORT, tag))
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        pg.evaluate(L.PROBE_JS)
        pg.evaluate("() => { window.__SNAP_BASE = " + L.SNAP_JS + "; }")
        pg.evaluate("() => { " + EXTRA + "; window.__SNAP = () => window.__SNAP_EXT(window.__SNAP_BASE()); }")
        scen = {}
        for nm in ('smash', 'clear', 'drop', 'bclear', 'jump'):
            if nm == 'jump':
                scen[nm] = pg.evaluate(scen_js(nm), 100)
            else:
                scen[nm] = pg.evaluate(scen_js(nm), [nm, 96, nm == 'bclear'])
        scen['frontLunge'] = pg.evaluate(L.JS_FRONT_LUNGE)
        scen['diagFwdR'] = pg.evaluate(L.JS_DIAG_LUNGE, [-0.70, -0.70])
        scen['diagFwdL'] = pg.evaluate(L.JS_DIAG_LUNGE, [0.70, -0.70])
        br.close()
    json.dump(scen, open(OUT + '/v12821-smooth-%s.json' % tag, 'w'))
    for nm, fr in scen.items():
        r = analyze(fr)
        # 상위 각속도 이벤트 합산
        ev = []
        for j in ANG:
            for (i, v) in r.get(j, []):
                ev.append((v, j, i))
        ev.sort(reverse=True)
        lin = []
        for j in LIN:
            for (i, v) in r.get(j, []):
                lin.append((v, j, i))
        lin.sort(reverse=True)
        print('\n== %s == (frames %d)' % (nm, len(fr)))
        print('  ang top:', ', '.join('%s@%df=%.1f' % (j, i, v) for v, j, i in ev[:8]))
        print('  lin top:', ', '.join('%s@%df=%.3f' % (j, i, v) for v, j, i in lin[:6]))
        # 주요 구간 스냅: 무릎 최대
        ktop = sorted([(max(abs(b['kL'] - a['kL']), abs(b['kR'] - a['kR'])) * 57.2958, b['i']) for a, b in zip(fr, fr[1:])], reverse=True)[:4]
        print('  knee top:', [(i, round(v, 1)) for v, i in ktop])


if __name__ == '__main__':
    main()
