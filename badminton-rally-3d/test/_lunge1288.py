"""v1.28.8 — 리시브 대각 런지 실측(실제 입력: 전방+측면 대각 → 손 놓고 중앙 복귀).

프레임별 무릎·발끝·뒤꿈치·비라켓 팔·중심 복귀를 기록합니다.

  python3 test/_lunge1286.py [--json out.json]
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9304

JS = r"""([mx, my, holdS, recS]) => {
  const S = window.__SR, b = S.body(), th = b.root.position.constructor;
  S.setupRally({ shots: 3, px: 0, pz: -1.45 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0;
  S.P.lunge = 0; S.P.stepKind = ''; S.P.smx = 0; S.P.smz = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0;
  const out = [];
  const snap = (i, phase) => {
    const R = b.root;
    const wp = (o) => { const v = new th(); o.getWorldPosition(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; };
    const aL = wp(b.legL.ankle), aR = wp(b.legR.ankle);
    out.push({
      i, ph: phase,
      x: +S.P.x.toFixed(3), z: +S.P.z.toFixed(3),
      spd: +Math.hypot(S.P.vx || 0, S.P.vz || 0).toFixed(2),
      step: S.P.stepKind || '', stepT: +(S.P.stepT || 0).toFixed(2),
      lunge: +S.P.lunge.toFixed(2), bl: +b.lunge.toFixed(2), w: +b.ik.w.toFixed(2),
      yaw: +b.root.rotation.y.toFixed(2),
      hipY: +b.hips.position.y.toFixed(3), hipX: +b.hips.position.x.toFixed(3), hipZ: +b.hips.position.z.toFixed(3),
      bodyZ: +b.body.position.z.toFixed(3), bodyX: +b.body.position.x.toFixed(3), bodyRotX: +b.body.rotation.x.toFixed(3), bodyRotZ: +b.body.rotation.z.toFixed(3),
      hL: +b.legL.hip.rotation.x.toFixed(2), hR: +b.legR.hip.rotation.x.toFixed(2),
      kL: +b.legL.knee.rotation.x.toFixed(2), kR: +b.legR.knee.rotation.x.toFixed(2),
      spL: +b.legL.hip.rotation.z.toFixed(2), spR: +b.legR.hip.rotation.z.toFixed(2),
      ankLx: +b.legL.ankle.rotation.x.toFixed(2), ankRx: +b.legR.ankle.rotation.x.toFixed(2),
      ankLy: +b.legL.ankle.rotation.y.toFixed(2), ankRy: +b.legR.ankle.rotation.y.toFixed(2),
      ankLz: +b.legL.ankle.rotation.z.toFixed(2), ankRz: +b.legR.ankle.rotation.z.toFixed(2),
      heelL: +b.heelL.toFixed(2), heelR: +b.heelR.toFixed(2),
      aL, aR,
      ikL: { x: +b.ik.L.x.toFixed(3), z: +b.ik.L.z.toFixed(3), sw: +b.ik.L.swing.toFixed(2) },
      ikR: { x: +b.ik.R.x.toFixed(3), z: +b.ik.R.z.toFixed(3), sw: +b.ik.R.swing.toFixed(2) },
      torsoX: +b.torso.rotation.x.toFixed(2), torsoY: +b.torso.rotation.y.toFixed(2), torsoZ: +b.torso.rotation.z.toFixed(2),
      armLsx: +b.armL.shoulder.rotation.x.toFixed(2), armLsz: +b.armL.shoulder.rotation.z.toFixed(2),
      armLex: +b.armL.elbow.rotation.x.toFixed(2), armLwr: +b.armL.hand.rotation.x.toFixed(2),
      armRsx: +b.armR.shoulder.rotation.x.toFixed(2), armRsz: +b.armR.shoulder.rotation.z.toFixed(2),
      armRex: +b.armR.elbow.rotation.x.toFixed(2),
      racket: b.racketHead ? wp(b.racketHead) : null,
      handR: wp(b.armR.hand),
    });
  };
  S.input.move.x = mx; S.input.move.y = my;
  const n1 = Math.round(holdS * 60), n2 = Math.round(recS * 60);
  for (let i = 0; i < n1; i++) { S.tick(1 / 60); snap(i, 'go'); }
  S.input.move.x = 0; S.input.move.y = 0;
  S.tick(1 / 60);
  // 임팩트(리프트 등) 연출 값 + 중앙 복귀 스텝
  S.P.lunge = Math.max(S.P.lunge || 0, 0.85); S.P.recoverT = 0.75;
  snap(n1, 'hit');
  for (let j = 1; j <= n2; j++) { S.tick(1 / 60); snap(n1 + j, 'rec'); }
  return out;
}"""


def summarize(fr):
    go = [f for f in fr if f['ph'] == 'go']
    rec = [f for f in fr if f['ph'] == 'rec']
    lunges = [f for f in go if f['step'] == 'lunge']
    first_lunge = next((f for f in go if f['step'] == 'lunge'), None)
    peak = max(go, key=lambda f: (f['lunge'], -f['spd'])) if go else None
    # 최대 런지 자세(손 놓은 뒤 lg 최대: bl)
    pk = max(fr, key=lambda f: f['bl'])
    return {
        'frames': len(fr), 'lunge_steps': len(lunges),
        'first_lunge_i': first_lunge['i'] if first_lunge else None,
        'peak_lunge_i': pk['i'], 'peak_bl': pk['bl'], 'peak_phase': pk['ph'],
        'peak': {k: pk[k] for k in ('x', 'z', 'spd', 'hipY', 'hipX', 'hipZ', 'bodyZ', 'bodyX', 'bodyRotX', 'bodyRotZ',
                                     'hL', 'hR', 'kL', 'kR', 'spL', 'spR', 'ankLx', 'ankRx', 'ankLy', 'ankRy',
                                     'heelL', 'heelR', 'aL', 'aR', 'ikL', 'ikR', 'torsoX', 'torsoY', 'torsoZ',
                                     'armLsx', 'armLsz', 'armLex', 'armLwr', 'armRsx', 'armRsz', 'armRex', 'racket', 'handR')},
        'max_bl': max(f['bl'] for f in fr),
        'end': {k: fr[-1][k] for k in ('x', 'z', 'spd', 'bl', 'hipY')},
        'rec_dist_from_home': round(((fr[-1]['x']) ** 2 + (fr[-1]['z'] + 2.6) ** 2) ** 0.5, 2),
        'max_armR_back': max(f['armRsx'] for f in fr), 'max_heelRoll_ankLx': min(f['ankLx'] for f in fr), 'armR_at_hit': fr[len(go)]['armRsx'],
        'hit_ankLx': fr[len(go)]['ankLx'],
        'lead_always_ahead_z': all(f['aL'][2] < f['aR'][2] for f in go if f['i'] >= 12),
        'lead_gap_z_min': round(min(f['aR'][2] - f['aL'][2] for f in go if f['i'] >= 12), 3),
        'max_step': max(f['step'] for f in go),
        'min_ank': round(min(min(f['aL'][1], f['aR'][1]) for f in fr), 3),
        'med_ank': round(sorted(min(f['aL'][1], f['aR'][1]) for f in fr)[len(fr) // 2], 3),
    }


def main():
    outj = None
    if '--json' in sys.argv:
        outj = sys.argv[sys.argv.index('--json') + 1]
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=lunge1288' % PORT)
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        res = {}
        for name, mx, my in (('diagFwdR', -0.70, -0.70), ('diagFwdL', 0.70, -0.70)):
            fr = pg.evaluate(JS, [mx, my, 0.32, 1.30])
            res[name] = fr
            print(name, json.dumps(summarize(fr), ensure_ascii=False))
        print('errors', errs)
        if outj:
            with open(outj, 'w') as f:
                json.dump(res, f)
        b.close()


if __name__ == '__main__':
    main()
